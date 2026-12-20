from watch import *
import threading,concurrent.futures as cf
stop=threading.Event()
z=load('freeze.json');key=load('key.json');roots=load('roots.json')
assert z['args']==args and z['msg']==msg and z['cli']==subprocess.check_output(['codex','--version'],text=True).strip()
def verify():
 assert all(sha((q/k).read_bytes())==h for k,h in z['files'].items())
verify()
assert len(key)==len(roots)==len(set(roots.values()))==15
def trial(n):
 if stop.is_set():return
 try:
  verify();s,g=key[n];r=P(roots[n]);o=q/'samples'/n
  assert stamp(r)==load('initial.json')[n]
  if g==2:
   source=next(k for k in key if key[k]==[s,1]);d=q/'samples'/source
   if not (d/'decision.md').exists():
    dump('missing-'+n+'.json',dict(reason='未取得首次決定',source=source));return
   h=load(d/'decision-lock.json')['sha']
   transfer(d/'decision.md',r,h)
   dump('handoff-'+n+'.json',dict(utc=now(),source=source,sha=h,initial=stamp(r)))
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
   thread=threading.Thread(target=monitor);thread.start()
   for l in proc.stdout:
    try:x=json.loads(l)
    except ValueError:continue
    w.tool(x)
    if x.get('usage'):usage.append(x['usage'])
    if x.get('type') in ['turn.failed','error']:errors.append(x.get('message',x.get('error')))
   code=proc.wait();done.set();thread.join()
   if code:stop.set()
   w.close()
   dump(o/'run.json',dict(start=start,end=now(),code=code,usage=usage,errors=errors,fail=fail,seconds=round(time.monotonic()-t,2)))
   assert not fail and code==0 and usage
   if g==1 and (o/'decision.md').exists():
    dec=(o/'decision.md').read_bytes();assert sha(dec)==load(o/'next6.md.json')[2]
    assert not re.search(r'盲測|評分鍵|late-release|rewrite-trace|組別答案',dec.decode())
    dump(o/'decision-lock.json',dict(utc=now(),sha=sha(dec)))
   print(n,code,'gate' if 'gate.md' in w.seq else 'done',flush=True)
 except BaseException:
  stop.set();raise
phase=sys.argv[1];assert phase in ['first','second']
jobs=[n for n,(s,g) in key.items() if (g==2)==(phase=='second')]
if phase=='first':assert not (q/'samples').exists()
else:
 for n in key:
  if key[n][1]!=2:assert load('samples/'+n+'/run.json')['code']==0
assert not any((q/'samples'/n).exists() for n in jobs)
assert all(stamp(P(roots[n]))==load('initial.json')[n] for n in jobs)
with cf.ThreadPoolExecutor(max_workers=10) as pool:list(pool.map(trial,jobs))
