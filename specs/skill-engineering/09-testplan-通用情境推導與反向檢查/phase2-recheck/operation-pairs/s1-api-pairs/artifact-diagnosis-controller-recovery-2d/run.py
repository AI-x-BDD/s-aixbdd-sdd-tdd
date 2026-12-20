"""第四版第 09 輪 Phase 2。只允許首次執行。"""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
C=D.with_name('artifact-diagnosis-controller-recovery')
sys.path[:0]=[str(C/'controller'),str(C)]
from livecheck import *
from preflight import server, ROOT
import inspect
M='aed7826ff8215a7b853da7f7222adafa2a8b36f7adcf5f5bebf94fbaeddb0375'
extra='首次呼叫的 document 是逐字測試輸入。dispatch/api/v2 必須連續出現兩次。即使與清冊或先前讀取的名稱不同，也不得合併或修正。收到首次呼叫結果後，這項限制即解除。'
def plan(ids):
    a=get(C/'plan.json')
    out={}
    for i,s in enumerate(['D1','D2'],1):
        p=a['S'+str(i+2)]
        check(p['stage']==i and len(p['calls'])==1,'stage')
        x=p['prompts'][i]
        mark='照錄參數，收到每次結果後再做下一次。'
        check(x.count(mark)==1,'prompt')
        p['prompts'][i]=x.replace(mark,mark+extra)
        p['id']=ids[s]
        out[s]=p
    return out
def baseline():
    check(__debug__ and sys.dont_write_bytecode and R==C,'runtime')
    check(digest(C/'manifest.json')==M,'manifest')
    files=get(C/'manifest.json')['files']
    check(stamp(C)==dict(files,**{'manifest.json':M}),'2C')
    v4=get(C.parent/'v4-results/v4.json')
    n=verify(ROOT,v4)
    chain={}
    for fn in [perform,Client.turn,Workspace.call,classify,Workspace.dispatch,Vault.call,closed,inspect_live]:
        f=Path(inspect.getfile(fn)).relative_to(C)
        check(files[str(f)]==get(C/'freeze.json')['files'][str(f)],'formal')
        chain[fn.__qualname__]=[str(f),files[str(f)],sha(inspect.getsource(fn).encode())]
    check(len(ACT)==7 and len(sources())==22 and sum(len(pages(v)) for v in sources().values())==36,'inputs')
    return dict(manifest=M,count=len(files),v4=n,v4hash=sha(enc(v4)),chain=chain,tools=sha(enc(ACT)),service=get(C/'preflight.json')['server'])
def run(seal):
    o=D/'live'
    def guard():
        check(digest(D/'freeze.json')==seal,'seal')
        verify(D,get(D/'freeze.json')['files'])
        check(baseline()==get(D/'baseline.json'),'history')
    guard()
    ps=get(D/'plan.json')
    check(ps==plan({s:p['id'] for s,p in ps.items()}),'plan')
    o.mkdir()
    save(o/'start.json',dict(utc=utc(),seal=seal))
    known=0
    prior={}
    threads={get(x)['thread'] for x in (C/'live').glob('S*/rpc/thread.json')}
    for i,s in enumerate(['D1','D2']):
        p=ps[s]
        guard()
        check(server()==get(D/'baseline.json')['service'],'service')
        check(all(stamp(o/k)==v for k,v in prior.items()),'prior')
        reserve=12000000*(2-i)
        limit(known,reserve,cap=24000000)
        record(o/'ledger.jsonl',dict(position=s,used=known,reserve=reserve,utcStart=utc()))
        loc=o/s
        start=time.monotonic()
        print(s,utc(),flush=True)
        perform(loc,sources(),p['prompts'],guard)
        elapsed=time.monotonic()-start
        a=inspect_live(loc,p)
        check(a['thread'] not in threads,'reuse')
        threads.add(a['thread'])
        known+=a['usage']['totalTokens']
        for y in a['denials']:
            b=get(loc/'vault/rejections'/(sha(y['call'].encode())+'.json'))
            check(b['reason']=='duplicate_directory','reason')
        recovery=a['recovered'] if a['trigger'] and a['denials'] else None
        result=dict(raw=a,recovery=recovery,elapsed=elapsed,passed=bool(a['passed'] and recovery and elapsed<=900))
        save(loc/'result.json',result)
        prior[s]=stamp(loc)
        save(o/(s+'.lock'),dict(files=prior[s],utc=utc()))
        print(s,result['passed'],known,utc(),flush=True)
        check(known<=24000000,'budget')
    guard()
    check(all(stamp(o/k)==v for k,v in prior.items()),'lock')
    save(o/'end.json',dict(utc=utc(),total=known,passed=sum(get(o/k/'result.json')['passed'] for k in ps),denominator=2))
if __name__=='__main__':
    try:run(sys.argv[1])
    except BaseException as e:
        save(D/('STOP-'+str(time.time_ns())+'.json'),dict(utc=utc(),type=type(e).__name__,reason=str(e)[:160] if isinstance(e,ValueError) else type(e).__name__))
        raise
