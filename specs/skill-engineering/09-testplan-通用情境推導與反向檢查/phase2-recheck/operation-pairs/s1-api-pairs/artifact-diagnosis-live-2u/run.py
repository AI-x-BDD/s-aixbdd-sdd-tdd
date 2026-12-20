"""2U 僅允許三份 2T 獨立合成八工具驗收。"""
from pathlib import Path
import sys,hashlib,json,subprocess
U=Path(__file__).resolve().parent
T=U.parent/'artifact-diagnosis-independent-2t'
M=U.parent/'artifact-diagnosis-batch-2m'
LIVE=U/'live'
TSEAL='211079721e4752f5498065b4001d7062585683f1ab3f4a24d54b2e8378dfa8af'
MSEAL='d9318f79fcb6c4f7a90e993e3898d89cab73a007e3ae7144570104815e6f2943'
def pin(p,h):
    if p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError('source drift')
def sources():
    pin(T/'freeze.json',TSEAL)
    pin(M/'freeze.json',MSEAL)
    a=json.loads((T/'freeze.json').read_bytes())
    b=json.loads((M/'freeze.json').read_bytes())
    for root,table in [(T,a['code']),(T/'candidate',a['candidate']),(M,b['files'])]:
        for name,h in table.items():pin(root/name,h)
    return a,b
tf,mf=sources()
sys.path[:0]=[str(M),str(T)]
from observation import *
import gate as rules
import checks as keys
from statistics import median

def service_info():
    pin(C/'preflight.py','e106fe12bd47e06793491c84bafd0a4ddcae689d73bea3345ccc1a9d128c7b3f')
    code="import sys,json;sys.path.insert(0,sys.argv[1]);from preflight import server;print(json.dumps(server()))"
    info=json.loads(subprocess.check_output([sys.executable,'-B','-I','-c',code,str(C)],timeout=60,stderr=subprocess.DEVNULL))
    check(info==dict(version='artifact_diag/0.179.0',authenticated=True,model=True,cli='codex-cli 0.179.0'),'service')
    return dict(utc=utc(),metadata=info)

def version():
    check(sys.dont_write_bytecode and HERE==M and Q==M/'controller' and MODEL=='gpt-6.2-sol','origin')
    check(P(rules.__file__)==T/'gate.py' and P(keys.__file__)==T/'checks.py','key path')
    check(len(ACT)==8 and ACT==mf['tools'] and identity()==mf['identity'],'tools')
    check(run_actor.__globals__['perform'] is perform and perform.__globals__['Client'] is Client and
          Client.send.__module__=='rpc' and P(sys.modules['observation'].__file__)==M/'observation.py','runtime')
    check(enc(tf['policy'])==enc(rules.POLICY) and rules.CASES==('T1','T2','T3'),'policy')
    return dict(model=MODEL,effort='medium',identity=identity(),policy=tf['policy'],source=TSEAL,controller=MSEAL)

def material(name):
    root=T/tf['visible'][name]
    check(root==T/'candidate/data'/name/'visible' and not root.is_symlink(),'visible')
    order=tf['fileOrder'][name]
    check(sorted(order)==sorted(p.name for p in root.iterdir()) and len(set(order))==22,'catalog')
    d={k:(root/k).read_bytes().decode() for k in order}
    layout(d)
    profile=get(T/'candidate/audit'/name/'profile.json')
    check(profile['identity']==identity() and profile['tools']==[x['name'] for x in ACT],'profile')
    check(profile['pages']=={k:[sha(x.encode()) for x in pages(v)] for k,v in d.items()},'pages')
    tasks=get(T/'instructions.json')
    renders=[render(task,i,'00000000','aaaaaaaa',dict(d,current='離線替身',**{k:'離線替身' for k in NAMES[:i]})) for i,task in enumerate(tasks)]
    check([sha(x.encode()) for x in renders]==profile['renderSamples'],'prompts')
    return d,tasks

def config():
    return dict(code={p.name:digest(p) for p in [U/'run.py',U/'plan.md']},version=version(),order=list(rules.CASES))

def freeze():
    check(not LIVE.exists() and not (U/'claim.json').exists(),'reentry')
    results={}
    for n in rules.CASES:
        d,ps=material(n)
        derived=keys.derive(d)
        check(derived==get(T/'candidate/audit'/n/'derived.json'),'independent key')
        # 只有合成對照資料經過接線檢查。受測交付僅在封存後評一次。
        first='\n'.join('｜'.join(line+['格式檢查']) for line in derived['decisions'].values()).encode()
        passed=rules.grade_files(d,first,derived['review'].encode(),derived['final'].encode())
        check(all(passed[k]['passed'] for k in ('decision','review','final')),'positive wiring')
        bad=rules.grade_files(d,b'',d['draft.md'].encode(),None)
        check(not bad['decision']['passed'] and not bad['review']['passed'] and bad['final'] is None,'negative wiring')
        results[n]=dict(files=len(d),pages=sum(len(pages(x)) for x in d.values()),source=fingerprint(d),
                        key=sha(enc(derived)),instructions=sha(enc(ps)),wiring=True)
    b=rules.Budget()
    check(b.snapshot()['projection']==60000000,'reserve')
    for n in rules.CASES:
        b.start(n)
        for idx,cost in enumerate([0,4000000,13000000]):b.before(n,idx,cost)
        b.settle(n,20000000,True)
    check(sum(b.done.values())==60000000,'budget')
    save(U/'freeze.json',dict(utc=utc(),config=config(),service=service_info(),materials=results,budgetCheck=b.log))
    print(digest(U/'freeze.json'))

def metrics(o):
    rows=logrows(o/'vault/timeline.jsonl')
    meters=logrows(o/'rpc/usage.jsonl') if (o/'rpc/usage.jsonl').exists() else []
    events=logrows(o/'rpc/public.jsonl')
    turns=[x['params']['turn']['id'] for x in events if x['method']=='turn/started']
    ends={x['params']['turn']['id'] for x in events if x['method']=='turn/completed' and x['params']['turn']['status']=='completed'}
    last=0
    result=[]
    for stage,turn in enumerate(turns):
        part=[x for x in rows if x['stage']==stage]
        requests=[x for x in part if x['event']=='request']
        items=[x for x in part if x['event']=='batch_item']
        u=[x['usage'] for x in meters if x['turn']==turn]
        if not u or not part:continue
        total=u[-1]['total']['totalTokens']
        inputs=[x['last']['inputTokens'] for x in u]
        edits=[];sizes=[]
        for x in requests:
            if x['tool']=='replace_batch':
                sizes.append(len(x['args']['edits']))
                edits.extend((x['call'],y['args'],y['status'],y['contentChanged']) for y in items if y['call']==x['call'])
            if x['tool']=='replace_once':
                a=x['args']
                status=next((e['event'] for e in part if e.get('call')==x['call'] and e['event'] in ('no_change','draft')),None)
                edits.append((x['call'],a,{'draft':'applied','no_change':'failed'}.get(status,'unknown'),status=='draft' and a['before']!=a['after']))
        retry=[]
        for i,(cid,a,state,changed) in enumerate(edits):
            if state!='failed':continue
            later=[e for e in edits[i+1:] if e[0]!=cid and e[2] in ('applied','failed')]
            exact=next(([k,s] for k,z,s,_ in later if (a['before'],a['after'])==(z['before'],z['after'])),None)
            retry.append(dict(id=cid,follow=later[0][0] if later else None,exact=exact))
        result.append(dict(turn=stage+1,completed=turn in ends,updates=len(u),tokensObserved=total-last,
            secondsToLastEvent=(part[-1]['mono']-part[0]['mono'])/1e9,tools=Counter(x['tool'] for x in requests),
            inputSeries=inputs,medianInput=median(inputs),output=sum(x['last']['outputTokens'] for x in u),
            reasoning=sum(x['last']['reasoningOutputTokens'] for x in u),batchSizes=sizes,
            batchItems=Counter(x['status'] for x in items),batchChanged=sum(x['contentChanged'] for x in items),
            edits=Counter(x[2] for x in edits),changed=sum(x[3] for x in edits),retry=retry,
            beforeChars=sum(len(x[1]['before']) for x in edits),afterChars=sum(len(x[1]['after']) for x in edits)))
        last=total
    return result

def run(seal):
    pin(U/'freeze.json',seal)
    f=get(U/'freeze.json')
    check(f['config']==config() and not LIVE.exists(),'config')
    save(U/'claim.json',dict(utc=utc(),seal=seal))
    b=rules.Budget()
    previous={}
    ids=set()
    results=[]
    name=None
    def guard():
        pin(U/'freeze.json',seal)
        sources()
        check(config()==f['config'] and not (U/'STOP.json').exists(),'drift')
        for n,hashes in previous.items():
            check(stamp(LIVE/n)==hashes and get(LIVE/(n+'.lock'))['files']==hashes,'prior')
    def log(action,row):
        record(U/'ledger.jsonl',dict(case=name,action=action,**row))
        if row['warning'] and not (U/'warning.json').exists():save(U/'warning.json',dict(utc=utc(),used=row['lowerBound']))
    try:
        LIVE.mkdir()
        for name in rules.CASES:
            guard()
            o=LIVE/name
            check(not o.exists(),'previous')
            d,ps=material(name)
            check(fingerprint(d)==f['materials'][name]['source'],'docs')
            service=service_info()
            save(LIVE/(name+'.service.json'),service)
            log('start',b.start(name))
            def tick(folder,count,amount):
                check(folder==o and get(o/'rpc/thread.json')['thread'] not in ids,'binding')
                log('turn'+str(count+1),b.before(name,count,amount))
            print('START',name,utc(),flush=True)
            info=run_actor(o,d,ps,guard,tick)
            guard()
            tid=info['thread']
            check(tid not in ids and get(o/'rpc/thread.json')['tools']==ACT,'thread')
            ids.add(tid)
            check(info['first_input']['read']==40 and not info['first_input']['unread'],'required pages')
            usage=info['observation']['usage']
            log('settle',b.settle(name,usage['totalTokens'],True))
            details=metrics(o)
            check(sum(x['tokensObserved'] for x in details)==usage['totalTokens'],'accounting')
            events=logrows(o/'rpc/public.jsonl')
            check(rules.adoption(tid,events)==bool(info['observation']['batches']),'adoption')
            docs=[(o/'vault'/k).read_bytes() if (o/'vault'/k).exists() else None for k in NAMES]
            check([z is not None for z in docs]==[i<len(info['turns']) for i in range(3)],'seals')
            save(o/'grading-start.json',dict(utc=utc(),record=digest(o/'record.json')))
            grades=rules.grade_files(d,*docs)
            row=dict(case=name,arm=8,isolated=True,closed=True,first=True,thread=tid,pages=40,files=22,
                     seconds=info['elapsed'],tokens=usage['totalTokens'],grades=grades)
            save(o/'result.json',dict(row=row,details=details,info=info))
            results.append(dict(row,events=events))
            previous[name]=stamp(o)
            save(LIVE/(name+'.lock'),dict(utc=utc(),files=previous[name],used=sum(b.done.values())))
            print('CLOSED',name,info['elapsed'],sum(b.done.values()),utc(),flush=True)
        guard()
        verdict=rules.gate(results)
        save(U/'end.json',dict(utc=utc(),verdict=verdict,used=sum(b.done.values())))
    except BaseException as e:
        save(U/'STOP.json',dict(utc=utc(),name=name,reason=str(e)[:160] if isinstance(e,ValueError) else type(e).__name__))
        save(U/'settlement.json',dict(done=b.done,active=b.active,priorClosed=b.partial,
                unknown=b.active is not None,lowerBound=sum(b.done.values())+b.partial,
                unstarted=[k for k in rules.CASES if not (LIVE/k).exists()],last=b.log[-1] if b.log else None))
        raise
if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    elif sys.argv[1]=='run':run(sys.argv[2])
