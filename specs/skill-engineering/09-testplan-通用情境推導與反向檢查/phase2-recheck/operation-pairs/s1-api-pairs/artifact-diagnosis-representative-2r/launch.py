"""Goal 2R 合成位置順序投放。不得接續中斷批次。"""
from pathlib import Path
import sys,subprocess
N=Path(__file__).resolve().parent
H=N.parent/'artifact-diagnosis-integration-2h'
M=N.parent/'artifact-diagnosis-batch-2m'
sys.path.insert(0,str(H))
from startup import *
import keys
live=N/'live'

def profile(arm):
    return json.loads(subprocess.check_output([sys.executable,'-B',str(N/'actor.py'),'profile',str(arm)]))

def baseline():
    pinned(M/'manifest.json','d71f3bc01fd7d5be85e24d66e83d23a057334b3eec372209698403e44bdc31c5')
    pinned(H/'manifest.json','9fc755ea597ae05dab42ae39c2c5661cea25ce874cdcf5264a773241bc2bb57c')
    for lib in (H,M,C):
        for name,h in get(lib/'manifest.json')['files'].items():
            check('formal' not in P(name).parts and '..' not in P(name).parts and not P(name).is_absolute(),'boundary')
            if name.endswith('.py') or name in ('freeze.json','offline-freeze.json'):pinned(lib/name,h)
    p,q=profile(7),profile(8)
    check(p['meta']['tools']==q['meta']['tools'][:7] and q['meta']['tools'][-1]['name']=='replace_batch','tools')
    check(p['meta']['controller']==C.name and q['meta']['controller']==M.name,'origin')
    check(q['meta']['identity']==get(M/'freeze.json')['identity'] and p['meta']['identity']==get(H/'offline-freeze.json')['identity'],'implementation')
    extra='可自行選用 replace_batch 一次提出 1–5 項依序替換，成功各加一版。首個不匹配時保留已成功項目，餘項未執行。收到回覆後依目前版本自行決定後續操作。'
    for k in ['P1','P2','P3']:
        a,b=p['cases'][k],q['cases'][k]
        check(a['pages']==get(keys.root/'candidate/audit'/k/'pages.json')['pages'],'2Q pagination')
        check(a['pages']==b['pages'] and sum(map(len,a['pages'].values()))==40,'pages')
        check(all(y.count(extra)==1 and y.replace(extra,'')==x for x,y in zip(a['render'],b['render'])),'prompt difference')
    return p,q

def inputs():
    return {str(p.relative_to(N)):digest(p) for p in [*N.glob('*.py'),N/'plan.md',N/'order.json']}

def freeze():
    check(not live.exists(),'started')
    p,q=baseline()
    keys.inspect_keys()
    jobs=get(N/'order.json')
    check(len(jobs)==6 and {(j['case'],j['arm']) for j in jobs}=={(k,a) for k in ['P1','P2','P3'] for a in (7,8)},'coverage')
    check(len({x['arm'] for x in jobs[::2]})==2 and all(jobs[i]['case']==jobs[i+1]['case'] for i in (0,2,4)),'order')
    svc=service()
    check(svc==REQUIRED,'service')
    allowed(0,120000000,0)
    save(N/'freeze.json',dict(utc=utc(),jobs=jobs,profiles={'7':p['meta'],'8':q['meta']},files=inputs(),
         source=keys.SEAL,service=svc,scope='2R synthetic only',reserve=120000000,
         cases={k:dict(pages=p['cases'][k]['pages'],renders=[[sha(t.encode()) for t in a['cases'][k]['render']] for a in [p,q]]) for k in ['P1','P2','P3']}))
    print(digest(N/'freeze.json'))

def run(seal):
    check(digest(N/'freeze.json')==seal,'seal')
    f=get(N/'freeze.json')
    check(inputs()==f['files'] and not live.exists(),'reentry')
    live.mkdir()
    used=0
    previous={}
    threads=set()
    save(live/'start.json',dict(utc=utc(),seal=seal))
    for i,j in enumerate(f['jobs']):
        check(inputs()==f['files'] and digest(N/'freeze.json')==seal and all(stamp(live/k)==v for k,v in previous.items()),'drift')
        keys.verify()
        check(not (N/'STOP.json').exists() and service()==REQUIRED,'service')
        allowed(used,(6-i)*20000000,0)
        save(live/(str(i)+'.permit'),dict(utc=utc(),seal=seal,index=i,job=j,settled=used,reserve=(6-i)*20000000))
        print('START',i,j,utc(),flush=True)
        o=live/str(i)
        check(not o.exists(),'occupied')
        rc=subprocess.run([sys.executable,'-B',str(N/'actor.py'),'one',str(j['arm']),str(i),seal]).returncode
        check(rc==0,'actor stopped')
        z=get(o/'result.json')
        tid=z['info']['thread']
        check(tid not in threads,'reuse')
        threads.add(tid)
        used+=z['info']['observation']['usage']['totalTokens']
        previous[str(i)]=stamp(o)
        save(live/(str(i)+'.lock'),dict(files=previous[str(i)],used=used,utc=utc()))
        print('CLOSED',i,used,utc(),flush=True)
        if used>=150000000 and not (live/'warning.json').exists():save(live/'warning.json',dict(utc=utc(),used=used))
        allowed(used,(5-i)*20000000,0)
    check(all(stamp(live/k)==v for k,v in previous.items()) and digest(N/'freeze.json')==seal and inputs()==f['files'],'final drift')
    save(live/'end.json',dict(utc=utc(),positions=len(threads),used=used))

if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    elif sys.argv[1]=='run':
        check(not live.exists(),'previous start')
        claim=N/'claim.json'
        save(claim,dict(utc=utc(),seal=sys.argv[2]))
        try:run(sys.argv[2])
        except BaseException as e:
            save(N/'STOP.json',dict(utc=utc(),reason=str(e)[:100] if isinstance(e,ValueError) else type(e).__name__))
            totals=[]
            for i in range(6):
                o=live/str(i)
                if not o.exists():continue
                try:
                    r=o/'rpc'
                    ts=logrows(r/'inputs.jsonl')
                    check(len(ts)==len(logrows(o/'messages.jsonl')) and logrows(r/'public.jsonl')[-1]['method']=='turn/completed','open')
                    amount=closed(r,ts[-1]['turn'])['totalTokens']
                    totals.append(dict(index=i,known=amount,unknown=False))
                except Exception:
                    previous=logrows(o/'budget.jsonl') if (o/'budget.jsonl').exists() else []
                    totals.append(dict(index=i,known=previous[-1]['actual'] if previous else 0,unknown=True))
            save(N/'settlement.json',dict(positions=totals,notStarted=6-len(totals),lowerBound=sum(x['known'] for x in totals)))
            raise
