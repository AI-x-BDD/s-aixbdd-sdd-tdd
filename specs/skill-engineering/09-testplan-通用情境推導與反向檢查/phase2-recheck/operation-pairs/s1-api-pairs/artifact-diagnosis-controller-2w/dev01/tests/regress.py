from budget import *
from classifier import DENY
r=Q.parent/'regression'/sys.argv[1];r.mkdir()
m=mapping();save(r/'plan.json',m)
def ok(n,**v):record(r/'checks.jsonl',dict(case=n,**v))
def fail(reason,f):
    try:f()
    except (ValueError,FileExistsError,FileNotFoundError) as e:
        check((str(e) if isinstance(e,ValueError) else type(e).__name__)==reason,'wrong_error '+str(e));record(r/'negative.jsonl',dict(reason=reason));return
    raise AssertionError(reason)
a=r/'actors';a.mkdir();states={}
check(len(set(m['order']))==10 and all(set(m['order'][i*2:i*2+2])==set(p) for i,p in enumerate(m['pairs'])),'order')
for i,n in enumerate(m['order']):
    o=a/n;launch(o);fail('FileExistsError',lambda:launch(o))
    src={'draft.md':'file'+title(),'p/f':'測試'}
    w=Workspace(o/'vault',title(),src,'code')
    for j in range(3):
        tick=w.release();u=title();w.bind(w.thread,u)
        def call(op,**kw):return w.call(w.thread,u,title(),op,kw)
        fail('early_release',w.release)
        before=w.mark();check(call('read_page',document='p/p/f',page=1)==DENY and w.mark()==before,'mutated')
        check(call('read_page',document='p/f',page=1)=='測試','read')
        if j==1 and i<3:
            if i==0:call('gate',text='業務未決')
            states[n]=['G','M','timeout_closed'][i];break
        if j==0:
            fail('stale',lambda:call('replace_once',version=8,before='待填',after='z'))
            call('replace_once',version=0,before='待填',after=title())
        call('submit',version=w.version,echo='code',ticket=tick)
        fail('stage',lambda:call('submit',version=w.version,echo='code',ticket=tick))
        check(json.loads(call('receipt'))==w.receipts[-1],'receipt')
        fail('missing_or_wrong_turn',lambda:w.complete('other'))
        w.complete(u)
    states.setdefault(n,w.state)
ok('B01',positions=10);ok('B02',receipts=len(list(a.rglob('*.receipt'))));ok('B03',denials=len(list(a.glob('*/vault/rejections/*'))));ok('B04',states=states)
save(r/'actors.json',dict(files=stamp(a)))
fail('FileNotFoundError',lambda:join(r,m))
d={k:title() for k in ['draft.md','spec.md','openapi.yaml','research.md','測試計劃-格式規範.md']}
mutex=threading.Lock();active=set();peak=0
def job(o,k,n,end):
    global peak
    with mutex:
        active.add(k);peak=max(peak,len(active));check(peak<=2,'parallel')
    launch(o);s=o.parent.name
    z=package(d,s,a/n/'vault',states[n]=='G',[DENY,'p/p/f','rejected','candidate','callId'],'合成鍵')
    check(set(z)&set(NAMES)=={NAMES[i] for i in FILES[s] if (a/n/'vault'/NAMES[i]).exists()},'projection')
    code=dict(R='111111',F='111111',D='111110011',T='11',K='–1')[s]
    if 'status.md' in z:code=z['status.md'][0]*len(code)
    elif s=='R':code={3:'?11111',4:'0?1111'}.get(m['order'].index(n),code)
    save(o/'docs.json',z);save(o/'first.json',dict(alias=k,code=code,reason='合成固定事件',source=digest(o/'docs.json')))
    with mutex:active.remove(k)
    return code
def inspect(s):
    for k in m['maps'][s]:
        o=r/s/k;v=get(o/'first.json');check(v['source']==digest(o/'docs.json') and v['alias']==k and v['reason'],'materials')
for s in ORDER:stage(r,s,m['maps'][s],job,inspect)
z=join(r,m);save(r/'joined.json',z)
ok('B05',peak=peak,jobs=len(list(r.glob('?/*/first.json'))));ok('B06',whitelist=FILES)
f=next(r.glob('R/*/first.json'));fail('FileExistsError',lambda:save(f,{}))
save(r/'R/inserted',1);fail('chain',lambda:chain(r,5))
ok('B07',locks=len(list(r.glob('?.lock'))))
check(all(sum(v.values())==5 for g in z['groups'].values() for v in g.values()) and [joint(x) for x in ['0?GM–','11','1?','1G','1–','1M']]==list('01????'),'joint')
check([z['rows'][n]['E7'] for n in m['order'][:5]]==list('????0'),'denominator')
ok('B08',groups=z['groups'])
for seconds in [900,1800]:
    origin=time.monotonic()-seconds;fail('timeout',lambda:deadline(origin+seconds))
ok('B09',limits=[900,1800])
b=Budget({'R':100},r);b.begin(r/'i','R');b.begin(r/'j','R')
b.finish(r/'i',dict(inputTokens=60,cachedInputTokens=40,outputTokens=2));check(b.used==62 and sum(b.running.values())==100,'reserve')
for x in [None,80000000,79999999]:fail('budget',lambda:limit(x,2))
check(limit(50000000,0) and not limit(49999999,0),'warning')
fail('budget',lambda:allowed(199999990,9,2))
b.finish(r/'j',dict(inputTokens=150000000,outputTokens=10));check(b.alert,'alert')
ok('B10',usage=b.used,hardLimitPerRequest=False)
for name in ['before','after','received','before_send','sent','sealed','receipt','turn','prelock','postlock']:
    o=r/name;check(recover(o)=='unused','initial');o.mkdir()
    if name!='before':save(o/'started.json',{})
    if name!='before' and name!='after':save(o/'checkpoint.json',name)
    check(recover(o)=='stop','unsafe');fail('FileExistsError',lambda:launch(o))
ok('B11',uncertain='stop',stages=10)
for fault in ['leak','unknown','digest','crossed','stale','open_call','unsafe','missing_usage','isolation','lock','timeout','short']:
    t=r/fault;t.mkdir();save(t/'actors.json',dict(files={}))
    def broken(o,k,n,end):
        launch(o)
        if fault=='timeout':time.sleep(.04);return '1'
        if fault=='short':return '1'
        raise ValueError(fault)
    jobs=m['maps']['R'].copy()
    if fault=='short':jobs.popitem()
    fail('missing' if fault=='short' else fault,lambda:stage(t,'R',jobs,broken,lambda s:None,.02 if fault=='timeout' else 1800))
    check(not (t/'R.lock').exists() and len(list(t.glob('R/*/started.json')))<=(9 if fault=='short' else 2),'continued')
ok('B12',injections=12)
save(r/'passed.json',logrows(r/'checks.jsonl'));print('passed',len(get(r/'passed.json')))
