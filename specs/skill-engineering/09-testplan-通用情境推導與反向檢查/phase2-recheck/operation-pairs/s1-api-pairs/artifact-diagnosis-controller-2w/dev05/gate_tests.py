"""僅測算術、證據邊界與固定資料。"""
from gate import *
from copy import deepcopy
def events(thread,batch):
    tool='replace_batch' if batch else 'replace_once'
    args=dict(version=0,edits=[dict(before='甲',after='乙')]) if batch else dict(version=0,before='甲',after='乙')
    return [dict(method='item/tool/call',params=dict(threadId=thread,turnId='mock',callId='sample',tool=tool,arguments=args)),
            dict(method='item/completed',params=dict(threadId=thread,turnId='mock',item=dict(
                type='dynamicToolCall',id='sample',success=True,tool=tool,arguments=args)))]

from common import save as store
def test(folder):
    evidence=[]
    def ok(name,result):
        verify(result,name)
        evidence.append(name)
    def reject(name,why,action):
        try:action()
        except ValueError as e:
            ok(name,str(e)==why)
        else:raise AssertionError(name)
    b=Budget()
    ok('初始預留',b.start('T1')['projection']==60000000)
    b.before('T1',0,0)
    ok('在途上調',b.before('T1',1,5000000)['projection']==61000000)
    ok('閉合置換',b.before('T1',2,14000000)['projection']==61000000)
    ok('單次入帳',b.settle('T1',15000000,True)['projection']==55000000)
    reject('不得重入','禁止重入或並行',lambda:b.start('T1'))
    reject('停止後禁止續投','禁止重入或並行',lambda:b.start('T2'))
    normal=b.log
    def opened():
        v=Budget()
        v.start('T2')
        v.before('T2',0,0)
        return v
    reject('未知尾端','尾端未知',lambda:opened().settle('T2',0,False))
    reject('未知用量','用量未知或倒退',lambda:opened().before('T2',1,None))
    reject('錯序','回合錯序',lambda:opened().before('T2',2,9))
    v=opened();v.before('T2',1,100)
    reject('累計倒退','用量未知或倒退',lambda:v.before('T2',2,99))
    reject('超過預留','預留不足',lambda:opened().before('T2',1,144000001))
    ok('預估剛好兩億',opened().before('T2',1,144000000)['projection']==CAP)
    ok('警戒',opened().settle('T2',ALERT,True)['warning'])
    reject('實耗停止','已達停止線',lambda:opened().settle('T2',CAP,True))
    rows=[]
    for name in CASES:
        # 只構造單臂 gate 需要的欄位，不執行材料評分。
        n=dict(T1=48,T2=64,T3=72)[name]
        doc=dict(passed=True,protected=True,exact=True,wrongSections=0,
                 fields={i:dict.fromkeys('判定 作業 覆核 保留 結案 行數'.split(),True) for i in range(n)})
        grades=dict(decision=dict(passed=True,structure=True,records=n),review=doc,final=deepcopy(doc))
        rows.append(dict(case=name,arm=8,closed=True,isolated=True,pages=40,files=22,first=True,grades=grades,
                        seconds=810 if name=='T3' else 900,tokens=10000000,thread=name,events=events(name,name!='T2')))
    ok('三份邊界',gate(rows)['usable'] and gate(rows)['timeTarget'])
    for field,x in [('seconds',901),('tokens',10000001),('events',events('T1',False))]:
        ok(field+' 單項未達',not gate([dict(rows[0],**{field:x}),*rows[1:]])['usable'])
    z=gate([*rows[:2],dict(rows[2],seconds=810.1)])
    ok('工程目標獨立列示',z['usable'] and not z['timeTarget'])
    reject('保留三份分母','原分母',lambda:gate(rows[:2]))
    reject('拒絕七工具','必要證據不足',lambda:gate([dict(rows[0],arm=7),*rows[1:]]))
    reject('拒絕未閉合','必要證據不足',lambda:gate([dict(rows[0],closed=False),*rows[1:]]))
    missing=deepcopy(rows)
    missing[2]['grades']['final']=None
    ok('T3 缺件不剔除',not gate(missing)['usable'] and not gate(missing)['timeTarget'] and gate(missing)['within810'])
    for field,value in [('exact',False),('wrongSections',1)]:
        temp=deepcopy(rows)
        temp[0]['grades']['review'][field]=value
        ok('不一致摘要 '+field,not gate(temp)['usable'])
    reject('重複身分','身分重複',lambda:gate([dict(rows[0],thread='T2'),*rows[1:]]))
    reject('跨工作階段','RPC 身分',lambda:adoption('other',rows[0]['events']))
    reject('缺回覆','RPC 缺件',lambda:adoption('T1',rows[0]['events'][:1]))
    reject('重複呼叫','RPC 身分',lambda:adoption('T1',rows[0]['events']*2))
    store(folder/'gate-tests.json',dict(scope='synthetic predicates only',count=len(evidence),passed=evidence,ledger=normal))
