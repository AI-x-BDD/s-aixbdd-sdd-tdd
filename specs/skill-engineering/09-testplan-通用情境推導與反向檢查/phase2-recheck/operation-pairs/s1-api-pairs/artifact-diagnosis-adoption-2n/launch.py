"""Goal 2N 合成位置順序投放。不得接續中斷批次。"""
from pathlib import Path
import sys,subprocess
N=Path(__file__).resolve().parent
H=N.parent/'artifact-diagnosis-integration-2h'
M=N.parent/'artifact-diagnosis-batch-2m'
sys.path.insert(0,str(H))
from startup import *
live=N/'live'

def profile(arm):
    return json.loads(subprocess.check_output([sys.executable,'-B',str(N/'actor.py'),'profile',str(arm)]))

def baseline():
    pinned(M/'manifest.json','d71f3bc01fd7d5be85e24d66e83d23a057334b3eec372209698403e44bdc31c5')
    pinned(H/'manifest.json','9fc755ea597ae05dab42ae39c2c5661cea25ce874cdcf5264a773241bc2bb57c')
    for lib in (H,M,C):
        for name,h in get(lib/'manifest.json')['files'].items():
            check('formal' not in P(name).parts and '..' not in P(name).parts and not P(name).is_absolute(),'boundary')
            pinned(lib/name,h)
    p,q=profile(7),profile(8)
    check(p['meta']['tools']==q['meta']['tools'][:7] and q['meta']['tools'][-1]['name']=='replace_batch','tools')
    check(p['meta']['controller']==C.name and q['meta']['controller']==M.name,'origin')
    check(q['meta']['identity']==get(M/'freeze.json')['identity'] and p['meta']['identity']==get(H/'offline-freeze.json')['identity'],'implementation')
    extra='可自行選用 replace_batch 一次提出 1–5 項依序替換，成功各加一版。首個不匹配時保留已成功項目，餘項未執行。收到回覆後依目前版本自行決定後續操作。'
    for k in 'ABC':
        a,b=p['cases'][k],q['cases'][k]
        check(a['pages']==b['pages'] and sum(map(len,a['pages'].values()))==40,'pages')
        check(all(y.count(extra)==1 and y.replace(extra,'')==x for x,y in zip(a['render'],b['render'])),'prompt difference')
    return p,q

def inputs():
    return {str(p.relative_to(N)):digest(p) for p in [*N.glob('*.py'),N/'plan.md',N/'order.json',*sorted((N/'cases').rglob('*.json'))]}

def verify_keys():
    # 由實際稿件重新推導規格，獨立核對兩個版本的 byte hash。
    for k in 'ABC':
        root=N/'cases'/k
        key=get(root/'key.json')
        lines=get(root/'docs.json')['draft.md'].splitlines(keepends=True)
        facts={}
        for line in lines:
            if '｜核定=' not in line:continue
            name,*columns=line.rstrip('\n').split('｜')
            check(name not in facts,'duplicate')
            facts[name]=dict(x.split('=',1) for x in columns)
        expected={}
        for name,r in facts.items():
            if k=='A':
                code='C' if r['冷藏']=='是' else 'S' if int(r['淨重'][:-2])<=18 else 'L'
            elif k=='B':
                origin=facts['P'+r['聯單']]
                fast=origin['加急']=='是' or int(origin['里程'])>40
                if r['段']=='前':code='H' if fast else 'N'
                elif not fast:code='Z'
                else:code='Y' if r['跨區']=='否' else 'X'
            else:
                code='G' if r['類別']=='團體' else 'R' if int(r['年齡'])<65 else 'S'
            expected[name]=[r['核定'],code,'F' if r.get('日別')=='節' else code]
        check(expected==key['rows'] and key['expected']==dict(A=[16,0],B=[24,0],C=[50,24])[k],'key')
        for i in (1,2):
            x=''.join(t[:-2]+expected[t.split('｜')[0]][i]+'\n' if '｜核定=' in t else t for t in lines)
            check(sha(x.encode())==key['hashes'][i-1],'oracle')

def freeze():
    check(not live.exists(),'started')
    p,q=baseline()
    verify_keys()
    jobs=get(N/'order.json')
    check(len(jobs)==6 and {(j['case'],j['arm']) for j in jobs}=={(k,a) for k in 'ABC' for a in (7,8)},'coverage')
    check(len({x['arm'] for x in jobs[::2]})==2 and all(jobs[i]['case']==jobs[i+1]['case'] for i in (0,2,4)),'order')
    svc=service()
    check(svc==REQUIRED,'service')
    allowed(0,120000000,0)
    save(N/'freeze.json',dict(utc=utc(),jobs=jobs,profiles={'7':p['meta'],'8':q['meta']},files=inputs(),
         service=svc,scope='2N synthetic only',reserve=120000000,
         cases={k:dict(pages=p['cases'][k]['pages'],renders=[[sha(t.encode()) for t in a['cases'][k]['render']] for a in [p,q]]) for k in 'ABC'}))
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
        check(service()==REQUIRED,'service')
        allowed(used,(6-i)*20000000,0)
        save(live/(str(i)+'.permit'),dict(utc=utc(),seal=seal,settled=used,reserve=(6-i)*20000000))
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
            raise
