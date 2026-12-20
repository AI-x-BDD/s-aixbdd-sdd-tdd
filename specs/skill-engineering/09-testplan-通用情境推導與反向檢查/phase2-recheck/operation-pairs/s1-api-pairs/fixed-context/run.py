from lab import *
import shutil
n=int(sys.argv[1]); assert 1<=n<=105
for j in range(1,n):assert load('samples/%03d/lock.json'%j)['pass'] is True
z=load('freeze.json')
assert all(sha((q/k).read_bytes())==h for k,h in z['files'].items())
assert args==z['args'] and msg==z['msg']
i,e,g=load('key.json')[n-1];m=q/'materials'/i;pr=q/'prompts'
out=q/'samples'/('%03d'%n);out.mkdir(parents=True,exist_ok=False)
r=P(tempfile.mkdtemp(prefix='trial-'));shutil.copytree(q/'project',r/'project')
def copy(f,k):put(r/k,f.read_bytes())
copy(m/(e+'.md'),'after.md')
if g not in ['A0','A2']:copy(m/'before.md','before.md')
copy(pr/('first.md' if g=='B0' else 'review0.md' if g in ['A0','A1'] else 'review1.md'),'start.md')
if g in ['B1','B2']:
 copy(pr/'first.md','first.md')
 if g=='B1':copy(q/'samples'/('%03d'%(61+3*((n-61)//3)))/'T1.md','T1.md')
initial=stamp(r);dump(out/'initial.json',initial)
dump(out/'start.json',[now(),str(r)])
seq=(['T1'] if g=='B0' else [])+['T2','T3','T4']
seen={};events=[]
def scan():
 for k in seq+['gate']:
  f=r/(k+'.md')
  if not f.is_file() or f.is_symlink():continue
  b=f.read_bytes();h=sha(b)
  if not b.strip() or seen.get(k)==h:continue
  first=k not in seen;seen[k]=h;events.append([now(),k,h])
  with (out/'events.tsv').open('a') as a:print(*events[-1],file=a)
  dst=out/(f.name if first else h)
  if not dst.exists():put(dst,b)
  if first and k in seq[:-1]:
   j=int(k[1])+1
   copy(pr/('review1.md' if j==2 else 'step%d.md'%j),'release.tmp')
   (r/'release.tmp').rename(r/f'next{j}.md')
with tempfile.TemporaryFile() as s,tempfile.TemporaryFile() as err:
 proc=subprocess.Popen(args+[msg],cwd=r,stdin=subprocess.DEVNULL,stdout=s,stderr=err)
 while proc.poll() is None:scan();time.sleep(.05)
 scan();s.seek(0);err.seek(0)
 info=[]
 for l in s:
  try:x=json.loads(l)
  except ValueError:continue
  if x.get('usage') or x.get('type') in ['error','turn.failed']:info.append(x)
 dump(out/'result.json',dict(end=now(),code=proc.returncode,info=info,events=events,intact=all(sha((r/k).read_bytes())==h for k,h in initial.items())))
 print(proc.returncode,list(seen))
 if proc.returncode:print(err.read().decode(errors='replace')[-350:])
