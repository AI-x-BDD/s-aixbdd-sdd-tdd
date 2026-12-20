from verify import *
from concurrent.futures import as_completed
import random
def mapping():
    pairs=[[secrets.token_hex(12) for j in range(2)] for i in range(5)]
    rng=random.SystemRandom()
    order=[n for p in pairs for n in rng.sample(p,2)]
    maps={s:{secrets.token_hex(10):n for n in rng.sample(order,10)} for s in ORDER}
    check(len(set(order))==10 and len({tuple(v.values()) for v in maps.values()})==5,'random')
    return dict(batch=secrets.token_hex(16),pairs=pairs,order=order,maps=maps)
def deadline(end):
    check(time.monotonic()<end,'timeout')
def launch(root):
    root.mkdir();save(root/'started.json',dict(utc=utc()))
def recover(root):
    if not root.exists():return 'unused'
    if not (root/'lock.json').exists():return 'stop'
    l=get(root/'lock.json')
    check(l['rpc']==stamp(root/'rpc') and l['record']==digest(root/'record.json') and get(root/'record.json')['files']==stamp(root/'vault'),'rebuild')
    return 'finished'
def chain(r,i):
    p=r/'actors.json';a=get(p)
    check(a['files']==stamp(r/'actors'),'actor_changed')
    for s in ORDER[:i]:
        f=r/(s+'.lock');l=get(f)
        check(l['prior']==digest(p) and l['files']==stamp(r/s) and len(l['scores'])==10,'chain')
        p=f
    return digest(p)
def stage(r,s,jobs,fn,inspect,limit=1800):
    start=time.monotonic();end=start+limit
    i=ORDER.index(s);prior=chain(r,i)
    o=r/s;launch(o);scores={}
    with ThreadPoolExecutor(2) as pool:
        for j in range(0,10,2):
            deadline(end)
            futures={pool.submit(fn,o/k,k,n,end):k for k,n in list(jobs.items())[j:j+2]}
            for f in as_completed(futures):
                scores[futures[f]]=f.result()
            deadline(end)
    check(len(scores)==10 and set(scores)==set(jobs),'missing')
    inspect(s);check(prior==chain(r,i),'prior')
    deadline(end)
    save(r/(s+'.lock'),dict(utc=utc(),scores=scores,prior=prior,files=stamp(o),seconds=time.monotonic()-start))
    inspect(s);chain(r,i+1);deadline(end)
def join(r,m):
    h=chain(r,5);raw={n:{} for n in m['order']}
    for s,mp in m['maps'].items():
        for k,n in mp.items():raw[n][s]=get(r/(s+'.lock'))['scores'][k]
    return dict(utc=utc(),last=h,raw=raw,**report(m['pairs'],raw))
def allowed(used,remaining,reserve):
    check(used is not None and used<200000000 and used+remaining+reserve<=200000000,'budget')
