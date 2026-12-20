from watch import *
from relation import extract
root=q.parents[6];h=p/'rewrite-trace';l=p/'late-release'
assert not (q/'freeze.json').exists()
def check(r,z):
 for k,d in z.items():assert sha((r/k).read_bytes())==d,k
 return len(z)
counts={k:check(p/k,load(p/k/'manifest.json')['files']) for k in ['late-release','rewrite-trace','rewrite-preservation']}
counts['v4']=check(root,load(v/'v4.json'))
z=load(h/'freeze.json')
assert z['args']==args and z['msg']==msg and z['cli']==subprocess.check_output(['codex','--version'],text=True).strip()
assert starts[1].count(extra)==1 and starts[1].replace(extra,'')==base0
ref=load(h/'initial.json')['08']
draft=(l/'samples/03/draft.md').read_bytes()
assert sha(draft)==load(l/'samples/03/paths.json')['draft.md'][0][1]==ref['draft.md']
project={k:((root if k.startswith('.agents/') else l/'common/project')/k).read_bytes() for k in load(h/'preflight.json')['project']}
assert len(project)==21
with tempfile.TemporaryDirectory() as tmp:
 r=P(tmp);o=r/'output';o.mkdir();w=Watch(r,o,{})
 for name in ['decision','review','final']:
  put(r/(name+'.md'),name.encode());w.scan()
  if name in later:assert (r/('next6.md' if name=='decision' else 'next7.md')).read_text()==later[name]
 w.close();assert len(w.sent)==2
rng=secrets.SystemRandom();nums=rng.sample(range(1,11),10);keys={};roots={};ini={}
for pair in range(1,6):
 for g in rng.sample([0,1],2):
  n='%02d'%nums.pop();keys[n]=[pair,g];r=P(tempfile.mkdtemp(prefix='trial-'));roots[n]=str(r)
  for k,data in project.items():put(r/'project'/k,data)
  put(r/'draft.md',draft);put(r/'start.md',starts[g].encode())
  ini[n]=stamp(r);assert ini[n]==dict(ref,**{'start.md':sha(starts[g].encode())})
cases=extract(draft.decode())
for k,val in [('instructions',dict(starts=starts,later=later,msg=msg)),('key',keys),('roots',roots),('initial',ini),('original',cases),('preflight',dict(pairs=5,positions=10,sole_difference=extra,release_test=True,checked=counts,source=sha(draft),cases=len(cases)))]:dump(k+'.json',val)
dump('freeze.json',dict(utc=now(),args=args,msg=msg,cli=z['cli'],head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=stamp(q)))
print(load('preflight.json'))
