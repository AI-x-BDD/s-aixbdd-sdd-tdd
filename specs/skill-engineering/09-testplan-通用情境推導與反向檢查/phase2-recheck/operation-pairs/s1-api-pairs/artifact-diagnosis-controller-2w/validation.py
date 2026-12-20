"""由合成 wire 餵入序列化事件。負向案例停止後主動挑戰所有入口。"""
from single import *
import offline
from unittest.mock import patch
import io,contextlib,traceback
SECRET='PRIVATE_'+secrets.token_hex(14)
def event(method,**fields):
    return dict(method=method,params=dict(dict(threadId='th',turnId='u'),**fields))
def counters(i=100,o=10,c=2,r=1):
    return dict(zip(FIELDS,[i,o,c,r,i+o]))
def usage(total=None,last=None):
    return event('thread/tokenUsage/updated',tokenUsage=dict(total=total or counters(),last=last or counters(4,1,0,0)))
def error(info=None,retry=None,**kw):
    return event('error',error=dict(message=SECRET,additionalDetails=SECRET,codexErrorInfo=info,**kw),willRetry=retry)
START=event('turn/started',turn=dict(id='u'))
END=event('turn/completed',turn=dict(id='u',status='completed'))
ACK=dict(id=1,result=dict(turn=dict(id='u')))
LIMIT=event('account/rateLimits/updated',rateLimits=dict(account=SECRET,credits=SECRET,
            primary=dict(usedPercent=88,resetsAt=1900000000,windowDurationMins=60),
            secondary=dict(usedPercent=True,resetsAt=-1,windowDurationMins=SECRET)))
ITEM=dict(id='k',type='dynamicToolCall',tool='receipt',arguments={})
OPEN=[event('item/started',item=ITEM),dict(event('item/tool/call',tool='receipt',arguments={},callId='k'),id=8)]
CLOSE=event('item/completed',item=dict(ITEM,contentItems=[dict(text='ok')],success=True))

class Wire:
    def __init__(self,stream):
        self.stream=stream
        self.opens=self.sends=self.closes=0
    def open(self,c):
        self.opens+=1
        self.client=c
        c.thread='th'
        save(c.out/'thread.json',dict(thread='th',tools=ACT,simulation=True,ephemeral=True,isolatedDynamicTools=True,
            network=False,model=MODEL,sandbox='readOnly',sources=0,roots=0,version='artifact_diag/0.179.0',
            reasoningEffort='medium',approvalPolicy='never'))
    def close(self,c):self.closes+=1
    def write(self,c,x):
        self.sends+=1
        if self.sends==1:
            for row in self.stream:c.inbox.put(None if row is None else enc(row))

class ActorWire(Wire):
    def open(self,c):
        self.opens+=1
        self.client=c
        offline.enter(c)
    def write(self,c,x):
        self.sends+=1
        if self.stream and c.seq==0 and 'method' in x:
            c.inbox.put(enc(error('unauthorized',True)))
        else:offline.send(c,x)

def refused(fn):
    try:fn()
    except ValueError as e:
        assert SECRET not in ''.join(traceback.format_exception(type(e),e,e.__traceback__))
        return
    raise AssertionError()

def test(folder):
    folder.mkdir()
    rows=[]
    def note(key,name,b):
        assert b.writes==b.wire.sends and b.sessions==b.wire.opens==b.wire.closes
        row=dict(key=key,name=name,stop=b.first,writeFailed=b.writeFailed,
                 sessions=b.sessions,writes=b.writes,callbacks=b.callbacks)
        record(folder/'results.jsonl',row)
        rows.append(row)
    def case(key,name,stream,kind=None,source='local',early=False,broken=False,callbacks=0,**expected):
        wire=Wire(stream if early else [ACK,START,*stream])
        b=Batch(folder/name,wire)
        def work():
            with Client(b.root/'rpc',ACT) as c:
                c.turn('合成',lambda *a:'ok',0 if name=='timeout' else 1)
            closed(c.out,'u')
        with patch('stop.save',side_effect=OSError(SECRET)) if broken else contextlib.nullcontext():
            if kind:
                refused(lambda:b.run(work))
                assert b.first['kind']==kind and b.first['source']==source
                for k,x in expected.items():assert b.first[k] is x or b.first[k]==x and type(x) is type(b.first[k])
                c=wire.client
                assert b.callbacks==callbacks and wire.sends==1+callbacks and wire.opens==1
                before=wire.sends
                token=CURRENT.set(b)
                try:refused(lambda:Client(b.root/'another',ACT))
                finally:CURRENT.reset(token)
                assert not (b.root/'another').exists()
                for f in [lambda:b.run(work),c.__enter__,lambda:c.ask('turn/start',{}),lambda:c.send({}),
                          lambda:c.turn('x',None),c.recv]:refused(f)
                assert wire.sends==before and b.writeFailed==(broken or source=="diagnostic")
                if not broken:
                    assert get(b.root/'STOP.json')['reason']==get(c.out/'STOP.json')['reason']==b.first
                    assert get(b.root/'settlement.json')['unknownTail']
            else:
                b.run(work)
                assert not b.first
        note(key,name,b)
        return b
    case('V01','known',[error('contextWindowExceeded')],'context','async',threadMatch=True,turnMatch=True)
    case('V01','unknown',[error(SECRET)],'unknown','async')
    case('V01','sync',[dict(id=1,error=dict(message=SECRET,data=dict(codexErrorInfo='unauthorized',additionalDetails=SECRET)))],'authentication','rpc',True,turnMatch=None,requestMatch=True)
    foreign=error('unauthorized')
    foreign['params'].update(threadId=SECRET,turnId=SECRET)
    case('V02','foreign', [foreign],'authentication','async',threadMatch=False,turnMatch=False)
    case('V02','missing',[dict(method='error')],'unknown','async',willRetry=None,http=None,threadMatch=None)
    for j,x in enumerate([True,99,600,429.0,'429',{},None]):
        case('V02','invalid'+str(j),[error([SECRET],1,httpStatusCode=x)],'unknown','async',http=None,willRetry=None)
    for code,kind in [('usageLimitExceeded','quota'),('rateLimitExceeded','rate_limit'),('unauthorized','authentication')]:
        case('V03',kind,[error(code)],kind,'async')
    for n in (429,503):
        case('V04','http'+str(n),[error(dict(httpConnectionFailed=dict(httpStatusCode=n)))],'http','async',http=n,httpClass='429' if n==429 else '5xx')
    case('V04','network',[error(dict(responseStreamDisconnected=dict(httpStatusCode=None)))],'network','async')
    case('V04','eof',[None],'server_eof')
    case('V04','timeout',[],'timeout')
    for j,x in enumerate([True,False,None,'false']):
        case('V05','retry'+str(j),[error(None,x),*OPEN],'unknown','async',willRetry=x if type(x) is bool else None)
    b=case('V06','duplicates',[usage(),usage(),usage(last=counters(2,1,0,0)),END])
    z=logrows(b.root/'rpc/turns.jsonl')[0]
    assert (z['notifications'],z['sameTotal'],z['duplicates'],z['cost'])==(3,2,1,counters())
    assert all(x['usage']['modelContextWindow'] is None for x in logrows(b.root/'rpc/usage.jsonl'))
    extension=usage()
    extension['params']['tokenUsage']['untrusted']=SECRET
    b=case('V06','extension',[usage(),extension,END])
    z=logrows(b.root/'rpc/turns.jsonl')[0]
    assert (z['sameTotal'],z['duplicates'])==(1,0)
    class TwoTurns(Wire):
        def write(self,c,x):
            self.sends+=1
            i=self.sends
            name='turn'+str(i)
            val=counters(100*i,10*i,2*i,i)
            for row in [dict(id=i,result=dict(turn=dict(id=name))),
                        event('turn/started',turnId=name,turn=dict(id=name)),
                        event('thread/tokenUsage/updated',turnId=name,tokenUsage=dict(total=val)),
                        event('turn/completed',turnId=name,turn=dict(id=name,status='completed'))]:
                c.inbox.put(enc(row))
    b=Batch(folder/'cost',TwoTurns([]))
    def paired():
        with Client(b.root/'rpc',ACT) as c:
            for i in range(2):closed(c.out,c.turn('合成',None))
    b.run(paired)
    assert [x['cost'] for x in logrows(b.root/'rpc/turns.jsonl')]==[counters()]*2
    note('V06','cost',b)
    for j,v in enumerate([counters(90),counters(120,9),counters(120,11,1),counters(120,11,2,0),
                          counters(110,11,111),counters(120,11,2,12),counters(120,11,-1),
                          dict(counters(),totalTokens=109),dict(counters(),outputTokens=True),
                          dict(counters(),inputTokens=100.0),counters(101,11,6)]):
        case('V07','bad'+str(j),[usage(),usage(v),*OPEN],'usage')
    for k in ('threadId','turnId'):
        x=usage()
        x['params'][k]=SECRET
        case('V07',k,[x],'crossed')
    case('V07','beforeStart',[ACK,usage(),START,END],'turn_start',early=True)
    case('V08','open',[*OPEN,usage(),END],'turn_failed',callbacks=1)
    case('V08','stale',[usage(),*OPEN,CLOSE,usage(),END],'late_usage',callbacks=1)
    failed=event('turn/completed',turn=dict(id='u',status='failed',error=dict(message=SECRET,codexErrorInfo='internalServerError')))
    case('V08','failed',[usage(),failed],'server','failed_turn',turnMatch=True)
    case('V08','missingUsage',[END],'missing_usage')
    class BadWrite(Wire):
        def write(self,c,x):
            self.sends+=1
            raise BrokenPipeError(SECRET)
    b=Batch(folder/'pipe',BadWrite([]))
    def pipe():
        with Client(b.root/'rpc',ACT) as c:c.turn('合成',None)
    refused(lambda:b.run(pipe))
    assert b.first['kind']=='broken_pipe' and b.writes==1
    note('V04','pipe',b)
    class BadExit(Wire):
        def close(self,c):
            self.closes+=1
            raise ValueError(SECRET)
    b=Batch(folder/'cleanup',BadExit([]))
    def cleanup():
        with Client(b.root/'rpc',ACT):raise ValueError(SECRET)
    refused(lambda:b.run(cleanup))
    assert b.first['source']=='exit' and b.first['kind']=='local_failure' and b.writes==0
    note('V09','cleanup',b)
    case('V09','storage',[error(SECRET,True)],'unknown','async',broken=True)
    def fail_limits(path,row):
        if path.name=='limits.jsonl':raise OSError(SECRET)
        record(path,row)
    with patch('rpc.record',side_effect=fail_limits):
        case('V09','diagnosticIO',[ACK,START,LIMIT,error(None)],'write_failed','diagnostic',early=True)
    case('V09','private',[event('item/reasoning/delta',delta=SECRET),event(SECRET)],'unverified new_event')
    case('V09','exit',[dict(id=1,error=dict(message=SECRET))],'unknown','rpc',True)
    for j,x in enumerate([failed,error(None,True)]):
        case('V10','early'+str(j),[x,ACK,START,*OPEN],'server' if not j else 'unknown','failed_turn' if not j else 'async',True,turnMatch=None)
    b=Batch(folder/'unsent',Wire([]))
    refused(lambda:b.run(lambda:(_ for _ in ()).throw(ValueError(SECRET))))
    assert get(b.root/'settlement.json')['notSent'] and b.writes==0
    note('V10','unsent',b)
    def fixture(name):return offline.DATA,['合成一','合成二','合成三']
    b=Batch(folder/'partial',ActorWire(True))
    refused(lambda:execute_single(b,fixture))
    assert b.sessions==1 and b.writes==44 and b.callbacks==42 and b.partial==841
    assert get(b.root/'settlement.json')['lowerBound']==841 and not (b.root/'T2').exists()
    note('V10','partial',b)
    b=Batch(folder/'normal',ActorWire(False))
    execute_single(b,fixture)
    assert b.sessions==3 and b.closed==[881]*3
    for n in gate.CASES:
        o=b.root/n
        assert [v['tokensObserved'] for v in get(o/'details.json')]==[841,20,20]
        assert [get(o/'vault'/(k+'.receipt'))['version'] for k in NAMES]==[1,0,0]
    note('V11','normal',b)
    last=counters(89477,27,100,3)
    total=counters(1249143,753,300,30)
    first={k:total[k]-last[k] for k in total}
    dup=usage(total,last)
    prefix=[]
    previous=ZERO
    for i in range(1,27):
        now={k:v*i//26 for k,v in first.items()}
        now["totalTokens"]=now["inputTokens"]+now["outputTokens"]
        prefix.append(usage(now,delta(now,previous)))
        previous=now
    b=case('V12','sameTiming',[*prefix,event('turn/moderationMetadata'),*OPEN,CLOSE,dup,LIMIT,
        dup,LIMIT,event('thread/status/changed'),error(None),*OPEN],'unknown','async',callbacks=1)
    u=get(b.root/'rpc/STOP.json')['usage']
    log=logrows(b.root/'rpc/usage.jsonl')
    assert u['unknownTail'] and u['cost'] is None and u['lastObservation']==total and u['duplicates']==u['sameTotal']==1
    assert [sum(x['usage']['last'][k] for x in log)-total[k] for k in ('totalTokens','outputTokens')]==[89504,27]
    assert len(log)==u['notifications']==28 and log[-1]['usage']==log[-2]['usage']
    a,r=logrows(b.root/'rpc/limits.jsonl')
    assert log[-2]['seq']<a['seq']<log[-1]['seq']<r['seq']
    assert r['seq']==b.first['seq']-2 and r['primary']==LIMIT['params']['rateLimits']['primary'] and all(x is None for x in r['secondary'].values())
    assert {r['key'] for r in rows}=={'V%02d'%i for i in range(1,13)}
    assert all(SECRET.encode() not in p.read_bytes() for p in folder.rglob('*') if p.is_file())
    save(folder/'passed.json',dict(counts=Counter(r['key'] for r in rows),canaryAbsent=True))
