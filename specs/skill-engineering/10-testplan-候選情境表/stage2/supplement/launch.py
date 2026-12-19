from pathlib import Path as P
import json,hashlib,random,tempfile,subprocess,shutil
s=P(__file__).resolve().parent
h=s.parent
n=h.parent
f=P('.agents/skills/testplan')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hashes(p):return {str(x.relative_to(p)):sha(x) for x in sorted(p.rglob('*')) if x.is_file()}
def save(p,x):
 with p.open('x') as stream:json.dump(x,stream,indent=2,ensure_ascii=False)
def rev(x):return subprocess.check_output(['git','rev-parse',x],text=True).strip()
meta={i:{'commit':rev(i),'tree':rev(i+':'+str(f))} for i in ['HEAD','98bc1cc']}
assert meta['HEAD']==meta['98bc1cc']
meta['sha256']=hashes(h/'course'/f)
for k,v in meta['sha256'].items():
 assert hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+str(f/k)])).hexdigest()==v
save(h/'course/manifest.json',meta)
a=n/'s6'
old=P(json.load(open(a/'launch.json'))['base'])
cmd=json.load(open(a/'launch.json'))['command']
base=P(tempfile.mkdtemp(prefix='tp-review-'))
print(base,flush=True)
before={};v={}
for i,(sample,idx) in enumerate(random.SystemRandom().sample([(sample,j) for sample in ['S2','S6'] for j in range(1,6)],10),1):
 k=f'X{i:02}';dest=base/k
 v[k]={'sample':sample,'round':idx,'version':'HEAD'}
 if sample=='S2':
  ref=json.load(open(h/'before.json'))['R1A']
  shutil.copytree(h/'inputs/specs',dest/'project/specs')
 else:
  ref=json.load(open(a/'before.json'))['R1A']
  for x,y in ref.items():
   if x.startswith('project/'+str(f)+'/') or x=='start.md':continue
   src=old/'R1A'/x
   assert sha(src)==y
   (dest/x).parent.mkdir(exist_ok=True,parents=True)
   shutil.copyfile(src,dest/x)
 shutil.copytree(h/'course'/f,dest/'project'/f)
 shutil.copyfile(a/'R1A/start.md',dest/'start.md')
 before[k]=hashes(dest)
 assert before[k].keys()==ref.keys() and all(ref[x]==y for x,y in before[k].items() if not x.startswith('project/'+str(f)+'/'))
 (s/k).mkdir()
 shutil.copyfile(dest/'start.md',s/k/'start.md')
save(base/'versions.json',v)
save(s/'before.json',before);save(s/'launch.json',dict(base=str(base),command=cmd))
with (s/'pre.sha256').open('x') as stream:
 for p in [s/'criteria.md',s/'launch.py',s/'before.json',s/'launch.json',base/'versions.json',h/'criteria.md',a/'criteria.md',h/'course/manifest.json']:
  print(sha(p),'',p.name if p.parent in [base,s] else '../'+str(p.relative_to(h)) if h in p.parents else '../../s6/criteria.md',file=stream)
ps={k:subprocess.Popen(cmd[:-2]+[str(base/(k+'.md')),cmd[-1]],cwd=base/k,stdin=subprocess.DEVNULL,stdout=(s/k/'events.jsonl').open('xb'),stderr=(s/k/'stderr.log').open('xb')) for k in v}
after={};rc={}
for k,p in ps.items():
 rc[k]=p.wait();print(k,rc[k],flush=True)
 after[k]=hashes(base/k)
 for src in [base/(k+'.md'),base/k/'first.md',*(base/k/'project/specs').glob('*/testplan.md')]:
  if src.exists():shutil.copyfile(src,s/k/('response.md' if src.parent==base else src.name))
save(s/'after.json',after);save(s/'exit.json',rc)
print('changed inputs',[(k,z) for k in before for z in before[k] if before[k][z]!=after[k].get(z)])
