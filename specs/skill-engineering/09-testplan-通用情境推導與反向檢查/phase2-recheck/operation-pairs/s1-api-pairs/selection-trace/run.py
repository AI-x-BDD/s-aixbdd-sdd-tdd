from lab import *
import concurrent.futures as cf,os
lock=load('freeze.json')
assert all(sha((q/k).read_bytes())==v for k,v in lock['files'].items())
assert args==lock['args'] and msg==lock['msg'] and not (q/'samples').exists()
roots=load('roots.json');assert len(roots)==len(set(roots.values()))==5
assert all(stamp(P(r))==load('initial.json')[n] for n,r in roots.items())
def run(n):
 r=P(roots[n]);o=q/'samples'/n;o.mkdir(exist_ok=False,parents=True)
 events=[];seen={}
 def scan():
  for k in ['candidates','selected','decisions','draft','gate']:
   f=r/(k+'.md')
   try:
    if f.is_symlink() or not f.is_file():continue
    b=f.read_bytes();ts=f.stat().st_mtime_ns
   except FileNotFoundError:continue
   h=sha(b)
   if not b.strip() or seen.get(k)==h:continue
   dest=o/(h if k in seen else f.name)
   if not dest.exists():put(dest,b)
   seen[k]=h;events.append([now(),k,ts,h,len(b)])
   with (o/'events.tsv').open('a') as g:print(*events[-1],sep='\t',file=g)
 start=now();t=time.monotonic()
 with tempfile.TemporaryFile() as out:
  proc=subprocess.Popen(args+[msg],cwd=r,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.DEVNULL,env=dict(os.environ,UV_CACHE_DIR=str(r/'.uv-cache')))
  while proc.poll() is None:scan();time.sleep(.05)
  scan();out.seek(0);info=[]
  for l in out:
   try:x=json.loads(l)
   except ValueError:continue
   if x.get('usage') or x.get('type') in ['turn.failed','error']:info.append(x)
  ok=all(sha((r/k).read_bytes())==v for k,v in load('initial.json')[n].items())
  dump(o/'run.json',dict(code=proc.returncode,start=start,end=now(),seconds=round(time.monotonic()-t,2),events=events,info=info,intact=ok))
  print(n,proc.returncode,ok,list(seen),flush=True)
with cf.ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(run,roots))
