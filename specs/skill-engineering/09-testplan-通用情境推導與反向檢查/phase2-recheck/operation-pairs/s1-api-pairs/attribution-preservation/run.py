from test_boundary import tests
from blind import *
from offline import audit
import signal, threading
def bootstrap():
    require(not (Q/'freeze.json').exists() and not (Q/'samples').exists(),'已有批次')
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    old=read(D/'freeze.json')
    require(head==old['head'] and subprocess.check_output(['codex','--version'],text=True).strip()==old['cli'],'基準改變')
    result=audit();trials=tests()
    inst=instructions();rng=secrets.SystemRandom()
    ids=rng.sample(['%02d'%i for i in range(1,11)],10)
    key={ids.pop():[i,g] for i in range(1,6) for g in rng.sample([0,1],2)}
    maps={s:{secrets.token_hex(5):v for v in rng.sample(sorted(key),10)} for s in STAGES}
    save(Q/'offline.json',result);save(Q/'test.json',trials)
    save(Q/'instructions.json',inst);save(Q/'key.json',key);save(Q/'maps.json',maps)
    put(Q/'rubric.md',(D/'rubric.md').read_bytes())
    save(Q/'freeze.json',dict(utc=utc(),head=head,cli=old['cli'],actor=args(True),grader=args(False),files=stamp(Q),
        inputs={k:hashfile(f) for k,f in inputs().items()},history=hashfile(D/'manifest.json')))
def frozen():
    z=read(Q/'freeze.json');check(Q,z['files'])
    require(hashfile(D/'manifest.json')==z['history'] and z['actor']==args(True) and z['grader']==args(False),'凍結失效')
    require(subprocess.check_output(['codex','--version'],text=True).strip()==z['cli'],'CLI 版本')
    return z
def env(r):
    return dict(os.environ,PATH='/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(r),UV_CACHE_DIR=str(r/'.uv-cache'))
def trial(n,group):
    z=frozen();o=Q/'samples'/n;o.mkdir(parents=True,exist_ok=False)
    r=P(tempfile.mkdtemp(prefix='unit-')).resolve();inst=read(Q/'instructions.json')
    for k,f in inputs().items():put(r/k,f.read_bytes())
    put(r/'start.md',inst['starts'][group].encode())
    ini=stamp(r);require(ini==dict(z['inputs'],**{'start.md':sha(inst['starts'][group].encode())}),'初態')
    w=Boundary(r,o,ini,inst);usage=[];errors=[];sessions=[];timed=threading.Event()
    start=time.monotonic();save(o/'started.json',dict(utc=utc(),root=str(r),initial=ini))
    with tempfile.TemporaryFile() as err:
        proc=subprocess.Popen(z['actor']+[inst['msg']],cwd=r,env=env(r),stdout=subprocess.PIPE,stderr=err,stdin=subprocess.DEVNULL,start_new_session=True)
        def terminate():
            if proc.poll() is None:
                try:os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:pass
        def timeout():
            timed.set();terminate()
        timer=threading.Timer(900,timeout);timer.start()
        try:
            for line in proc.stdout:
                x=json.loads(line);typ=x['type'];d=x.get('item',{})
                if typ=='thread.started':sessions.append(sha(x['thread_id'].encode()))
                if typ.startswith('item.'):
                    if d['type']=='reasoning' or (d['type']=='agent_message' and typ!='item.completed'):continue
                    w.take(typ,d)
                if x.get('usage'):usage.append(x['usage'])
                if typ in ['turn.failed','error']:errors.append(str(x.get('message',x.get('error',''))))
            code=proc.wait()
        finally:
            timer.cancel();terminate();proc.wait();err.seek(0);data=err.read()
            save(o/'run.json',dict(utc=utc(),seconds=round(time.monotonic()-start,3),exit=proc.returncode,timeout=timed.is_set(),
                usage=usage,errors=[sha(e.encode()) for e in errors],stderr=sha(data),sessions=sessions,phase=w.phase,gate=w.gate))
        if code and not w.events:
            print('啟動診斷',re.sub(r'(?i)(?:[a-z0-9_-]{24,}|/[^ ]+|[A-Za-z0-9_.-]+@[A-Za-z0-9_.-]+)','[遮蔽]',data.decode(errors='replace')[-400:]),flush=True)
        if (code and not w.events and not timed.is_set()) or re.search(rb'(?i)model.{0,70}(unsupported|not available|not supported|not found)|unauthorized|authentication|invalid model',data+str(errors).encode()):
            print('啟動或模型異常',re.findall(rb'(?i)invalid model|unsupported|not supported|not available|unauthorized|authentication|configuration|permission denied|rate limit|usage limit|not found',data+str(errors).encode())[:6],flush=True)
            raise ValueError('啟動或模型異常')
    require(len(sessions)==1,'工作階段不明')
    w.close();save(o/'boundary.json',classify(w.events))
    for s in STAGES:projection(o,s,inst)
    save(o/'receipt.json',dict(utc=utc(),files=stamp(o)))
    print(n,w.phase,code,round(time.monotonic()-start),flush=True)
def verify_samples():
    frozen();ids=set()
    for n in read(Q/'key.json'):
        o=Q/'samples'/n;check(o,read(o/'receipt.json')['files'])
        sid=read(o/'run.json')['sessions'][0];require(sid not in ids,'對話重用');ids.add(sid)
    require(history()==read(Q/'offline.json')['hashes'],'歷史異動')
def run():
    require(not (Q/'STOP.json').exists() and not (Q/'controller.json').exists(),'禁止重啟')
    save(Q/'controller.json',dict(pid=os.getpid(),utc=utc()))
    for n,(_,g) in read(Q/'key.json').items():
        print('啟動',n,utc(),flush=True);trial(n,g)
    verify_samples();save(Q/'collected.json',dict(utc=utc(),files=stamp(Q/'samples')))
if __name__=='__main__':
    if sys.argv[1]=='freeze':bootstrap()
    elif sys.argv[1]=='run':
        try:run()
        except BaseException as e:
            if not (Q/'STOP.json').exists():save(Q/'STOP.json',dict(utc=utc(),reason=str(e)[:120]))
            raise
