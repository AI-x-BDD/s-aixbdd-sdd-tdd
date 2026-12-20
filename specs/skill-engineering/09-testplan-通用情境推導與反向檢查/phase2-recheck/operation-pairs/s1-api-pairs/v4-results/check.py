import json,subprocess,hashlib,sys,datetime,zipfile
from pathlib import Path as P
v=P(__file__).resolve().parent
def read(n):return json.loads((v/(n+'.json')).read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def save(n,x):
 with (v/n).open('x') as f:json.dump(x,f,ensure_ascii=False,indent=1)
for n in sys.argv[1:]:
 root=P(read('roots')[n]);initial=read('initial')[n]
 files={str(f.relative_to(root)):sha(f.read_bytes()) for f in root.rglob('*') if f.is_file()}
 delta={k:files.get(k) for k in set(files)|set(initial) if files.get(k)!=initial.get(k)}
 r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'delta':delta}
 t=next(root.glob('specs/*/testplan.md'),None)
 if t:
  (v/(n+'.md')).write_bytes(t.read_bytes())
  a=['uv','run','--script','scripts/check_testplan.py','--spec',str(t.parent/'spec.md'),'--testplan',str(t)]
  run=subprocess.run(a,cwd=root/'.agents/skills/testplan',capture_output=True,text=True)
  r.update(command=a,exit=run.returncode,stdout=run.stdout,stderr=run.stderr)
 save(n+'.json',r)
 print(n,delta,r.get('exit'))
