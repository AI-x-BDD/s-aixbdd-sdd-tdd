from pathlib import Path as P
import hashlib,json,subprocess,sys
h=P(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def check(root,filename):
 subprocess.run(['shasum','-a','256','-c',filename],cwd=root,check=True,stdout=subprocess.DEVNULL)
for group in ['S2','S6']:
 check(h/('anonymous-'+group),'blind-lock.sha256')
for root in [h,h/'supplement']:
 check(root,'pre.sha256')
before={};results=[]
for root in [h,h/'supplement']:
 base=P(load(root/'launch.json')['base'])
 ids=load(root/'settings.json')['threads']
 prior=load(root/'before.json');post=load(root/'after.json')
 assert load(root/'settings.json')['common']==load(h.parent/'s6/settings.json')['common']
 assert load(root/'launch.json')['command']==load(h.parent/'s6/launch.json')['command']
 for k,v in prior.items():
  p=root/k
  assert all(post[k].get(z)==val for z,val in v.items())
  assert sha(p/'start.md')==v['start.md']
  if not k.startswith('G'):assert sha(p/'start.md')==sha(h.parent/'s6/R1A/start.md')
  items=[json.loads(line) for line in (p/'events.jsonl').open()]
  assert items[0]['thread_id']==ids[k]
  messages=[(num,x['item']['text']) for num,x in enumerate(items,1) if x.get('item',{}).get('phase')=='final_answer']
  assert len(messages)==1 and messages[0][1]==(p/'response.md').read_text()
  files={};issues={}
  for filename in ['first.md','testplan.md']:
   if not (p/filename).exists():continue
   key=next(a for a in post[k] if a=='first.md' and filename==a or a.endswith('/'+filename) and a.startswith('project/specs/'))
   assert sha(p/filename)==post[k][key]
   files[filename]=post[k][key]
   if k!='G2':
    z=subprocess.check_output([sys.executable,'-B',base/k/'project/.agents/skills/testplan/scripts/check_testplan.py','--spec',next((base/k/'project/specs').glob('*/spec.md')),'--testplan',p/filename])
    issues[filename]=json.loads(z)['findings']
  nonzero=[n for n,x in enumerate(items,1) if x.get('item',{}).get('exit_code')]
  results.append(dict(id=k,tid=ids[k],exit=load(root/'exit.json')[k],unchanged=len(v),added=sorted(post[k].keys()-v.keys()),files=files,findings=issues,final_line=messages[0][0],command_nonzero=nonzero))
  print(k,messages[0][0],len(v),[len(x) for x in issues.values()],len(set(files.values())),nonzero)
assert len({r['tid'] for r in results})==23
with (h/'verification.json').open('x') as file:json.dump(results,file,indent=2,ensure_ascii=False)
