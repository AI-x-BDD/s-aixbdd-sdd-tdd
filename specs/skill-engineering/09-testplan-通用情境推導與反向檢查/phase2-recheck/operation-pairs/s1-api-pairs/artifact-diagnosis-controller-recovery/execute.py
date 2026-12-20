from livecheck import *
from preflight import base,server
def guard():
    check(digest(R/'freeze.json')==seal,'freeze')
    verify(R,get(R/'freeze.json')['files'])
def run():
    guard();check(base()==get(R/'baseline.json'),'history')
    o=R/'live';check(not list(o.iterdir()) and not (R/'STOP.json').exists(),'reentry')
    save(o/'start.json',dict(utc=utc(),freeze=seal))
    plan=get(R/'plan.json');used=0;threads=set();prior={};start=time.monotonic()
    for i,(s,p) in enumerate(plan.items()):
        guard()
        check(all(stamp(o/k)==v for k,v in prior.items()),'prior')
        check(server()==get(R/'preflight.json')['server'],'service')
        remain=12000000*(6-i);warn=limit(used,remain)
        record(o/'ledger.jsonl',dict(stage=s,known=used,reserve=remain,running=0,secondsLeft=5400-(time.monotonic()-start),warning=warn))
        loc=o/s;check(recover(loc)=='unused','replay')
        print(s,utc(),'used',used,'reserve',remain,flush=True)
        try:perform(loc,sources(),p['prompts'],guard)
        except ValueError as e:
            if i!=5 or str(e)!='outside_input':raise
            a=neg(loc,p)
            if (loc/'rpc/usage.jsonl').exists():used+=logrows(loc/'rpc/usage.jsonl')[-1]['usage']['total']['totalTokens']
            save(loc/'STOP.json',dict(reason=str(e),expected=True,utc=utc()))
        else:
            if i==5:
                calls=proof(loc/'rpc')[3]
                check(not any(c['args'].get('document')=='review.md' and c['turn']==logrows(loc/'rpc/inputs.jsonl')[0]['turn'] for c in calls.values()),'isolation')
            a=inspect_live(loc,p);used+=a['usage']['totalTokens']
            if used>=50000000:print('WARNING',used,flush=True)
            check(used<80000000,'budget')
        check(a['thread'] not in threads,'thread_reuse');threads.add(a['thread'])
        save(loc/'result.json',a);prior[s]=stamp(loc)
        save(o/(s+'.lock'),dict(files=prior[s],utc=utc()))
        print(s,a['passed'],utc(),flush=True)
    guard();save(o/'end.json',dict(utc=utc(),knownLowerBound=used))
if __name__=='__main__':
    seal=sys.argv[1]
    try:run()
    except BaseException as e:
        if not (R/'STOP.json').exists():save(R/'STOP.json',dict(utc=utc(),type=type(e).__name__,reason=str(e)[:120] if isinstance(e,ValueError) else type(e).__name__))
        raise
