from watch import *
import threading,concurrent.futures as cf
stop=threading.Event()
z=load('freeze.json');key=load('key.json');roots=load('roots.json')
assert z['args']==args and z['msg']==msg and z['cli']==subprocess.check_output(['codex','--version'],text=True).strip()
def verify():
 assert all(sha((q/k).read_bytes())==h for k,h in z['files'].items())
verify()
assert len(key)==len(roots)==len(set(roots.values()))==10
def trial(n):
 if stop.is_set():return
 try:
  verify();s,g=key[n];r=P(roots[n]);o=q/'samples'/n
  assert stamp(r)==load('initial.json')[n]
  o.mkdir(exist_ok=False,parents=True);w=Watch(r,o,stamp(r));w.scan()
  t=time.monotonic();start=now();usage=[];errors=[];fail=[]
  def monitor():
   while not done.is_set():
    try:w.scan()
    except Exception as e:
     fail.append(repr(e));stop.set();proc.terminate();return
    time.sleep(.04)
  done=threading.Event()
  with tempfile.TemporaryFile() as err:
   proc=subprocess.Popen(args+[msg],cwd=r,stdout=subprocess.PIPE,stderr=err,stdin=subprocess.DEVNULL,env=dict(os.environ,UV_CACHE_DIR=str(r/'.uv-cache')))
   timed=threading.Event()
   def limit():
    timed.set();proc.kill()
   timer=threading.Timer(900,limit);timer.start()
   thread=threading.Thread(target=monitor);thread.start()
   for l in proc.stdout:
    try:x=json.loads(l)
    except ValueError:continue
    w.tool(x)
    if x.get('usage'):usage.append(x['usage'])
    if x.get('type') in ['turn.failed','error']:errors.append(x.get('message',x.get('error')))
   code=proc.wait();timer.cancel();done.set();thread.join()
   err.seek(0);raw=err.read();bad=bool(re.search(rb'(?i)model.{0,80}(unsupported|not available|not supported|not found)|unauthorized|authentication|invalid model',raw+str(errors).encode()))
   if code:print('exit',code,'timeout',timed.is_set(),'model/auth',bad,flush=True)
   w.close()
   dump(o/'run.json',dict(timeout=timed.is_set(),stderr_hash=sha(raw),start=start,end=now(),code=code,usage=usage,errors=errors,fail=fail,seconds=round(time.monotonic()-t,2)))
   assert not fail and not bad
   assert stamp(r/'project')=={k[8:]:h for k,h in w.initial.items() if k.startswith('project/')}
   assert not any(re.search(r'transition-scope|decision-scope|rewrite-preservation|rewrite-trace|late-release|scores-lock|/trial-(?!'+re.escape(r.name[6:])+r')',str(a[-1].get('command',''))) for a in w.tools)
   if code and not w.tools and not timed.is_set():raise RuntimeError('啟動或必要證據異常，停止投放')
   print(n,code,w.seq,flush=True)
 except BaseException:
  stop.set();raise
assert not (q/'samples').exists()
for n in key:trial(n)
