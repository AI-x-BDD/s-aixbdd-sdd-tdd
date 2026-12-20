from setup import *
import re
roots=json.loads((q/'roots.json').read_text())
for f,h in json.loads((q/'freeze.json').read_text())['sha256'].items():assert sha((q/f).read_bytes())==h
before=json.loads((q/'history.json').read_text())
assert stamp(p.parents[2])==before
v4=json.loads((v/'v4.json').read_text())
assert all(sha(P(f).read_bytes())==h for f,h in v4.items())
rows=(q/'events.tsv').read_text().splitlines()
for l in rows:
 t,i,k,h,size=l.split()
 b=(q/'observed'/i/k/(h+'.md')).read_bytes()
 assert len(b)==int(size) and sha(b)==h
initial=json.loads((q/'initial.json').read_text())
results={}
for n,r in roots.items():
 assert len(initial[n])==21
 check=json.loads((q/(n+'.json')).read_text())
 assert stamp(P(r))=={**initial[n],**check['delta']}
 assert sha((P(r).parent/'gate.md').read_bytes())==[l.split()[3] for l in rows if l.split()[1:3]==[n,'gate']][-1]
 assert (q/(n+'-gate.md')).stat().st_size>0
 if check['delta']:
  assert list(check['delta'])==['specs/001-connect-four-online/testplan.md']
  assert check['exit']==0 and json.loads(check['stdout'])['findings']==[]
  assert (q/(n+'.md')).read_bytes()==(P(r)/next(iter(check['delta']))).read_bytes()
  first=q/(n+'-full.md')
  a=['uv','run','--script','scripts/check_testplan.py','--spec',r+'/specs/001-connect-four-online/spec.md','--testplan',str(first)]
  out=subprocess.run(a,cwd=P(r)/'.agents/skills/testplan',capture_output=True,text=True)
  results[n]=dict(command=a,exit=out.returncode,stdout=out.stdout,stderr=out.stderr)
  print(n,out.returncode,out.stdout[:100])
dump('verified.json',dict(history=len(before),v4=len(v4),original_inputs=len(roots)*21,events=len(rows),utc=now(),firstChecks=results))
