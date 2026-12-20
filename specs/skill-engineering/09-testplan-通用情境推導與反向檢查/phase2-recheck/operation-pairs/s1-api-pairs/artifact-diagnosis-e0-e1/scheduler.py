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
def synthetic_tests():
    results={}
    def reject(name,fn):
        try:fn()
        except (ValueError,FileExistsError,FileNotFoundError):results[name]=True;return
        raise AssertionError(name)
    with tempfile.TemporaryDirectory() as temp:
        r=P(temp);m=mapping()
        a=r/'actors';launch(a);save(r/'actors.json',dict(files=stamp(a)))
        reject('repeat',lambda:launch(a));check(recover(a)=='stop','restart')
        reject('early',lambda:join(r,m));reject('subject deadline',lambda:deadline(time.monotonic()-900))
        reject('budget',lambda:allowed(150000000,48000000,3000000));reject('unknown',lambda:allowed(None,0,0))
        def sample(o,k,n,end):
            launch(o);j=m['order'].index(n)
            code=dict(R='111111',F='111111',D='11111??11',T='11',K='–1')[o.parent.name]
            if j in (0,1,2,3):code='GM?0'[j]*len(code)
            save(o/'first.json',code);return code
        for s in ORDER:stage(r,s,m['maps'][s],sample,lambda s:None)
        data=join(r,m);check(Counter(v['E7'] for v in data['rows'].values())==Counter('???0111111'),'denominators')
        check(all(sum(v.values())==5 for g in data['groups'].values() for v in g.values()),'total')
        results['schedule']=data
        save(r/'R'/'change',1);reject('tamper',lambda:join(r,m))
        for name in ('timeout','failure','short'):
            t=r/name;t.mkdir();save(t/'actors.json',dict(files={}))
            jobs=m['maps']['R'].copy()
            if name=='short':jobs.popitem()
            def fail(o,k,n,end):
                if name=='failure':raise ValueError('error')
                if name=='timeout':time.sleep(.03)
                return sample(o,k,n,end)
            reject(name,lambda:stage(t,'R',jobs,fail,lambda s:None,.01 if name=='timeout' else 1800))
            check(not (t/'R.lock').exists() and len(list((t/'R').glob('*/started.json')))<= (9 if name=='short' else 2),'stop')
        for mode in ('gate','normal'):
            v=Workspace(r/mode,'t',{'draft.md':'doc'},'pin');ticket=v.release();v.bind('t','u')
            def call(op,**kw):return v.call('t','u',title(),op,kw)
            for path in ('../answer','review.md','final.md','/etc/passwd','others'):
                reject(path,lambda:call('read_page',document=path,page=1))
            reject('before',v.release)
            if mode=='gate':
                call('gate',text='規格缺少必要業務定義');reject('blocked',v.release);continue
            call('replace_once',before='待填',after='原文',version=0)
            reject('stale',lambda:call('replace_once',before='原文',after='覆寫',version=0))
            def submit():call('submit',version=1,ticket=ticket,echo='pin')
            submit();reject('overwrite',submit);reject('no_turn',v.release)
            check(json.loads(call('receipt'))==v.receipts[0],'receipt')
            v.complete('u');v.release()
        check(joint('0GM–?')=='0' and joint('1–')=='?' and joint('11')=='1','joint')
    return results
if __name__=='__main__':save(Q/sys.argv[1],synthetic_tests())
