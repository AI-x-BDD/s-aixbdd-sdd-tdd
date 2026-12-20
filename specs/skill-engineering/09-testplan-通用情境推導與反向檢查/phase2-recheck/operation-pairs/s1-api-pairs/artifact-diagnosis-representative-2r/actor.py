"""獨立載入單一受測版本。只執行凍結的合成位置。"""
import sys,inspect
from pathlib import Path
N=Path(__file__).resolve().parent
arm=int(sys.argv[2])
lib=N.parent/{7:'artifact-diagnosis-integration-2h',8:'artifact-diagnosis-batch-2m'}[arm]
sys.path.insert(0,str(lib))
from observation import *
import keys

def profile():
    meta=identity()
    check(HERE==lib and len(ACT)==arm and Client.send.__module__=='rpc' and sys.dont_write_bytecode,'live')
    check(run_actor.__globals__['perform'] is perform and perform.__globals__['Client'] is Client,'path')
    for file in ['observation','bridge']:
        check(P(sys.modules[file].__file__).resolve()==lib/(file+'.py'),'import')
    files={f.name:digest(f) for f in [lib/'bridge.py',lib/'observation.py']}
    return dict(arm=arm,identity=meta,tools=ACT,outer=files,root=lib.name,
                controller=Q.parent.name,model=MODEL)

def sample(name):
    d,ps=keys.sample(name)
    layout(d)
    return d,ps

def probe():
    cases={}
    for name in ['P1','P2','P3']:
        d,ps=sample(name)
        rendered=[render(x,i,'00000000','aaaaaaaa',dict(d,current='合成',**{k:'佔位' for k in NAMES[:i]})) for i,x in enumerate(ps)]
        cases[name]=dict(pages={k:[sha(t.encode()) for t in pages(v)] for k,v in d.items()},render=rendered)
    print(json.dumps(dict(meta=profile(),cases=cases),ensure_ascii=False))

def score(o,d,k,info):
    v=o/'vault'
    return [keys.check_text(i,(v/name).read_bytes().decode(),d['draft.md'],k)
            if (v/name).exists() else None for i,name in enumerate(NAMES)]

def analyze(o,d,key,info):
    tid,turns,events,calls=proof(o/'rpc')
    timeline=logrows(o/'vault/timeline.jsonl')
    meters=logrows(o/'rpc/usage.jsonl')
    prior=0
    details=[]
    for i,t in enumerate(turns):
        rows=[e for e in timeline if e['stage']==i]
        us=[r['usage'] for r in meters if r['turn']==t]
        amount=us[-1]['total']['totalTokens']
        items=[e for e in rows if e['event']=='batch_item']
        ops=[(cid,c) for cid,c in calls.items() if c['turn']==t]
        editcalls=[(cid,c) for cid,c in ops if c['tool'] in ('replace_once','replace_batch')]
        retry=[]
        for index,(cid,c) in enumerate(editcalls):
            failed=next((z for z in rows if z.get('call')==cid and (z['event']=='no_change' or z.get('status')=='failed')),None)
            if failed:
                arg=failed.get('args',c['args'])
                later=editcalls[index+1:]
                exact=None
                for nextid,nextop in later:
                    for sub,x in enumerate(nextop['args'].get('edits',[nextop['args']]),1):
                        if (x['before'],x['after'])!=(arg['before'],arg['after']):continue
                        if nextop['tool']=='replace_batch':
                            outcome=next(e['status'] for e in items if e['call']==nextid and e['itemIndex']==sub)
                            if outcome=='skipped':continue
                        else:outcome='applied' if nextop['reply'].startswith('新版本') else 'failed'
                        exact=dict(call=nextid,outcome=outcome)
                        break
                    if exact:break
                retry.append(dict(call=cid,following=later[0][0] if later else None,exact=exact))
        contexts=[u['last']['inputTokens'] for u in us]
        singles=[c['args'] for _,c in ops if c['tool']=='replace_once' and c['reply'].startswith('新版本')]
        details.append(dict(singleChanged=sum(y['before']!=y['after'] for y in singles),singleSuccess=sum(x['event']=='draft' for x in rows),
             inputs=contexts,peak=max(contexts),output=sum(u['last']['outputTokens'] for u in us),turn=i+1,tokens=amount-prior,updates=len(us),seconds=(rows[-1]['mono']-rows[0]['mono'])/1e9,
             tools=Counter(c['tool'] for _,c in ops),calls=len(ops),batchItems=Counter(e['status'] for e in items),
             changed=sum(e['contentChanged'] for e in items),retry=retry))
        prior=amount
    res=score(o,d,key,info)
    check(sum(x['tokens'] for x in details)==info['observation']['usage']['totalTokens'],'accounting')
    check(not info['first_input']['unread'] and info['first_input']['read']==40,'required_pages')
    return dict(info=info,details=details,checks=res,quality=len(info['turns'])==3 and all(x and x['passKey'] for x in res),
                onTime=not info['closedTimeout'],adopted=any(t['tools']['replace_batch'] for t in details))

def one(idx,seal):
    live=N/'live'
    o=live/str(idx)
    check(not o.exists() and (live/(str(idx)+'.permit')).is_file(),'reentry')
    permit=get(live/(str(idx)+'.permit'))
    f=get(N/'freeze.json')
    job=f['jobs'][idx]
    check(not (N/'STOP.json').exists() and job['arm']==arm and permit['seal']==seal and not (live/'STOP.json').exists(),'assignment')
    check(permit['index']==idx and permit['job']==job and permit['reserve']==(6-idx)*20000000 and
          permit['settled']==(get(live/(str(idx-1)+'.lock'))['used'] if idx else 0),'permit')
    d,ps=sample(job['case'])
    def guard():
        check(digest(N/'freeze.json')==seal and all(digest(N/k)==h for k,h in f['files'].items()),'drift')
        keys.verify()
        check(not (N/'STOP.json').exists() and permit==get(live/(str(idx)+'.permit')),'permit drift')
        check(profile()==f['profiles'][str(arm)] and not (live/'STOP.json').exists(),'profile')
    def tick(folder,count,amount):
        committed=permit['settled']+amount
        active=max(20000000,amount+sum([4000000,9000000,7000000][count:]))
        remaining=(5-idx)*20000000
        record(folder/'budget.jsonl',dict(turn=count+1,used=permit['settled'],actual=amount,inFlight=active,remaining=remaining))
        if committed>=150000000 and not (live/'warning.json').exists():save(live/'warning.json',dict(utc=utc(),used=committed))
        check(committed<200000000,'budget_stop')
        allowed(permit['settled'],remaining,active)
    guard()
    info=run_actor(o,d,ps,guard,tick)
    guard()
    save(o/'result.json',analyze(o,d,keys.key(job['case']),info))

if __name__=='__main__':
    if sys.argv[1]=='profile':probe()
    elif sys.argv[1]=='one':one(int(sys.argv[3]),sys.argv[4])
    else:raise ValueError('mode')
