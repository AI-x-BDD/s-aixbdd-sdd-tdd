from observe import *
import concurrent.futures as cf
def run(n):
 tag=''
 root=P(load(tag+'roots.json')[n]);out=q/'samples'/n
 out.mkdir(parents=True,exist_ok=False)
 assert all(sha((root/k).read_bytes())==h for k,h in load(tag+'initial.json')[n].items())
 feed=None
 if n.startswith('D'):
  feed=(q/'feeds'/n).read_bytes()
  assert sha(feed)==load('feed.json')[n]
  if load('key.json')[n][0]=='A0':put(root/'input.md',feed);feed=None
 start=now();t=time.monotonic();usage=[];errors=[];last='';kinds=[];watch=Watch(root,out);watch.scan()
 with tempfile.TemporaryFile() as stream,tempfile.TemporaryFile() as err:
  proc=subprocess.Popen(args+[msg],cwd=root,stdin=subprocess.DEVNULL,stdout=stream,stderr=err,env=dict(os.environ,UV_CACHE_DIR=str(root/'.uv-cache')))
  while proc.poll() is None:
   watch.scan()
   if feed and any(e[2]=='derived.md' and e[4] for e in watch.events):
    dump(out/'release.json',[now(),watch.events[:]])
    put(root/'in.tmp',feed);(root/'in.tmp').rename(root/'input.md');feed=None
   time.sleep(.05)
  watch.close();stream.seek(0)
  for l in stream:
   try:x=json.loads(l)
   except ValueError:continue
   if x.get('usage'):usage.append(x['usage'])
   if x.get('type') in ['error','turn.failed']:errors.append(x.get('message',x.get('error')))
   if x.get('type')=='item.completed':
    item=x['item'];kinds.append(item['type'])
    if item['type']=='agent_message':last=item.get('text','')
  if proc.returncode and not errors:
   err.seek(0);errors.append(err.read().decode(errors='replace')[-500:])
 dump('samples/'+n+'/run.json',dict(start=start,end=now(),seconds=round(time.monotonic()-t,2),code=proc.returncode,usage=usage,errors=errors,last=last,kinds=kinds))
 print(n,proc.returncode,len(watch.events),str(errors)[:240],flush=True)
 return proc.returncode
if __name__=='__main__':
 jobs=sys.argv[1:]
 with cf.ThreadPoolExecutor(max_workers=6) as pool:
  for rc in pool.map(run,jobs):
   if rc:raise RuntimeError('查看啟動狀態')
