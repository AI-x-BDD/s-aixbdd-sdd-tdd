from observe import *
from control import Control
import concurrent.futures as cf
def run(n):
 tag=''
 root=P(load(tag+'roots.json')[n]);out=q/'samples'/n
 out.mkdir(parents=True,exist_ok=False)
 assert all(sha((root/k).read_bytes())==h for k,h in load(tag+'initial.json')[n].items())
 start=now();t=time.monotonic();usage=[];errors=[];last='';kinds=[];watch=Watch(root,out);watch.scan()
 g=load('key.json')[n][1];version='tails/'+str(g)
 data=(q/version).read_bytes();assert sha(data)==lock['files'][version]
 control=Control(root,out,data,load('initial.json')[n])
 with tempfile.TemporaryFile() as stream,tempfile.TemporaryFile() as err:
  proc=subprocess.Popen(args+[msg],cwd=root,stdin=subprocess.DEVNULL,stdout=stream,stderr=err,env=dict(os.environ,UV_CACHE_DIR=str(root/'.uv-cache')))
  while proc.poll() is None:
   try:
    control.poll()
    watch.scan()
   except BaseException:
    halt.set()
    proc.terminate()
    raise
   time.sleep(.05)
  control.poll();watch.close();stream.seek(0)
  for l in stream:
   try:x=json.loads(l)
   except ValueError:continue
   if x.get('usage'):usage.append(x['usage'])
   if x.get('type') in ['error','turn.failed']:errors.append(x.get('message',x.get('error')))
   if x.get('type')=='item.completed':
    item=x['item'];kinds.append(item['type'])
    if item['type']=='command_execution':
     command=item.get('command','')
     hints=[k for k in ['next.md','ready','P2-7','candidates.md','draft.md','review.md','checked.md','check_testplan.py'] if k in command]
     if hints:
      with (out/'hints.tsv').open('a') as a:print(len(kinds),item.get('exit_code'),','.join(hints),file=a)
    if item['type']=='agent_message':last=item.get('text','')
  if proc.returncode and not errors:
   err.seek(0);errors.append(err.read().decode(errors='replace')[-500:])
 dump('samples/'+n+'/run.json',dict(start=start,end=now(),seconds=round(time.monotonic()-t,2),code=proc.returncode,usage=usage,errors=errors,last=last,kinds=kinds))
 print(n,proc.returncode,len(watch.events),str(errors)[:240],flush=True)
 return proc.returncode
if __name__=='__main__':
 import threading
 halt=threading.Event()
 def trial(n):
  if halt.is_set():return
  try:
   r=P(load('roots.json')[n])
   assert stamp(r)==load('initial.json')[n]
   assert run(n)==0
   assert not load('samples/'+n+'/run.json')['errors'] or load('samples/'+n+'/run.json')['usage']
   assert all(sha((r/k).read_bytes())==v for k,v in load('initial.json')[n].items())
  except BaseException:
   halt.set()
   raise
 lock=load('freeze.json')
 assert lock['args']==args and lock['msg']==msg
 assert all(sha((q/k).read_bytes())==v for k,v in lock['files'].items())
 assert len(load('roots.json'))==20 and not (q/'samples').exists()
 with cf.ThreadPoolExecutor(max_workers=10) as pool:list(pool.map(trial,load('roots.json')))
