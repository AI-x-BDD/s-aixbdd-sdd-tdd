"""2T 僅供離線校驗。沒有執行模型或建立正式位置的函式。"""
from checks import *
from collections import Counter
from statistics import mean

CASES=('T1','T2','T3')
COSTS=(4000000,9000000,7000000)
FLOOR=sum(COSTS)
ALERT=150000000
CAP=200000000
POLICY=dict(arms=[8],denominator=3,roundReserves=COSTS,initial=3*FLOOR,warning=ALERT,stop=CAP,
            quality=3,protection=3,adoption=2,meanLimit=10000000,seconds=900,
            highDensity='T3',engineeringSeconds=810,pairedMeasures=None)

class Budget:
    """同時至多一份。每回合以最後確認的累計取代在途值。"""
    def __init__(self):
        self.done={}
        self.active=None
        self.partial=0
        self.count=0
        self.stopped=None
        self.log=[]

    def halt(self,why):
        if not self.stopped:self.stopped=why
        raise ValueError(self.stopped)

    def require(self,ok,reason):
        if self.stopped:raise ValueError(self.stopped)
        if not ok:self.halt(reason)

    def amount(self,n):
        self.require(type(n) is int and n>=self.partial,'用量未知或倒退')

    def snapshot(self):
        used=sum(self.done.values())
        left=(3-len(self.done)-int(self.active is not None))*FLOOR
        flight=max(FLOOR,self.partial+sum(COSTS[self.count:])) if self.active else 0
        actual=used+self.partial
        v=dict(closed=used,partial=self.partial,inFlight=flight,pending=left,
               lowerBound=actual,projection=used+flight+left,warning=actual>=ALERT)
        self.log.append(v)
        self.require(actual<CAP,'已達停止線')
        self.require(v['projection']<=CAP,'預留不足')
        return v

    def start(self,name):
        self.require(name in CASES and name not in self.done and self.active is None,'禁止重入或並行')
        self.active=name
        return self.snapshot()

    def before(self,name,completed,cumulative):
        self.require(name==self.active and name in CASES and type(completed) is int
                     and completed==self.count<3,'回合錯序')
        self.amount(cumulative)
        self.require((completed==0)==(cumulative==0),'缺累計')
        self.partial=cumulative
        v=self.snapshot()
        self.count+=1
        return v

    def settle(self,name,cumulative,closed):
        self.require(self.active==name and self.count>0 and closed is True,'尾端未知')
        self.amount(cumulative)
        self.require(cumulative>0,'缺用量')
        self.done[name]=cumulative
        self.active=None
        self.count=self.partial=0
        return self.snapshot()

def grade_files(docs,first,review,final):
    """交付必須為排他封存原始 bytes，缺件以 None 區別。僅限已閉合證據。"""
    out={'reasonSemantics':'未知'}
    ref=derive(docs)
    raw=docs['draft.md']
    for k,b in [('decision',first),('review',review),('final',final)]:
        if b is None:
            out[k]=None
            continue
        verify(type(b) is bytes,'必須原始位元組')
        text=b.decode('utf-8')
        row=out[k]={'passed':False}
        if k=='decision':
            try:
                decision(text,ref['decisions'])
                verify('\r' not in text,'換行')
                row['passed']=True
            except ValueError as e:row['failure']=str(e)
            continue
        row['exact']=b==ref[k].encode()
        try:
            protection(text,raw)
            row['protected']=True
        except ValueError:row['protected']=False
        try:
            actual=sections(text)[0]
            target=sections(ref[k])[0]
            row['wrongSections']=sum(n not in actual or actual[n][2]!=item[2] for n,item in target.items())
        except ValueError:row['wrongSections']=None
        row['passed']=row['exact'] and row['protected'] and row['wrongSections']==0
    return out

def gate(rows):
    verify(len(rows)==3 and Counter(x['case'] for x in rows)==Counter(CASES),'原分母')
    verify(all(x['arm']==8 and x['isolated'] is True and x['closed'] is True and x['pages']==40
               and x['files']==22 and x['first'] is True and type(x['tokens']) is int and x['tokens']>0
               and type(x['adopted']) is bool and type(x['seconds']) in (int,float) and x['seconds']>0
               for x in rows),'必要證據不足')
    def valid(x,k):
        return x['grades'].get(k) or {}
    quality=sum(all(valid(x,k).get('passed') is True for k in ['decision','review','final']) for x in rows)
    protected=sum(all(valid(x,k).get('protected') is True for k in ['review','final']) for x in rows)
    high=next(x for x in rows if x['case']=='T3')
    average=mean(x['tokens'] for x in rows)
    used=sum(x['adopted'] for x in rows)
    ontime=sum(x['seconds']<=900 for x in rows)
    return dict(quality=quality,protected=protected,mean=average,adopted=used,onTime=ontime,
                timeTarget=high['seconds']<=810,
                usable=quality==protected==ontime==3 and average<=10000000 and used>=2,
                reasonSemantics='未知',paired='不適用')
