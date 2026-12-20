from lab import *
import concurrent.futures as cf,os
def run(n):
 tag='one' if n.isdigit() else 'two'
 root=P(load(tag+'roots.json')[n]);out=q/'samples'/n
 out.mkdir(parents=True,exist_ok=False)
 assert all(sha((root/k).read_bytes())==h for k,h in load(tag+'initial.json')[n].items())
 start=now();t=time.monotonic();seen={};events=[];usage=[];errors=[];last='';kinds=[]
 def scan():
  for k in ('candidates','selected','before','draft','review','checked','gate','plan'):
   f=root/'project'/dest if k=='plan' else root/(k+'.md')
   try:
    st=f.stat();sig=st.st_size,st.st_mtime_ns
    if seen.get(k)==sig:continue
    b=f.read_bytes()
   except FileNotFoundError:continue
   seen[k]=sig;h=sha(b);file=out/k/(h+'.md')
   if not file.exists():put(file,b)
   events.append([now(),k,h,len(b)])
   with (out/'events.tsv').open('a') as g:print(*events[-1],sep='\t',file=g)
 with tempfile.TemporaryFile() as stream,tempfile.TemporaryFile() as err:
  proc=subprocess.Popen(args+[msg],cwd=root,stdin=subprocess.DEVNULL,stdout=stream,stderr=err,env=dict(os.environ,UV_CACHE_DIR=str(root/'.uv-cache')))
  while proc.poll() is None:scan();time.sleep(.12)
  scan();stream.seek(0)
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
 for k in seen:
  versions=[e for e in events if e[1]==k and e[3]]
  if not versions:continue
  for _,_,h,_ in versions:
   b=(out/k/(h+'.md')).read_bytes()
   if k!='plan' or re.search(r'^## .*風險.*未涵蓋.*?\n\s*\S',b.decode(errors='replace'),re.M):put(out/(k+'.md'),b);break
  if k=='plan':put(out/'delivery.md',(root/'project'/dest).read_bytes())
 dump('samples/'+n+'/run.json',dict(start=start,end=now(),seconds=round(time.monotonic()-t,2),code=proc.returncode,usage=usage,errors=errors,last=last,kinds=kinds))
 print(n,proc.returncode,len(events),list(seen),str(errors)[:240],flush=True)
 return proc.returncode
if __name__=='__main__':
 with cf.ThreadPoolExecutor(max_workers=6) as pool:
  for code in pool.map(run,sys.argv[1:]):
   if code:break
