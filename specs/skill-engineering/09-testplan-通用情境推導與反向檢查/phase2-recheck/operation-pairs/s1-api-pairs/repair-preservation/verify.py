from evidence import *
from offline import run
from observe import proper
import statistics
summary={};before=load('initial.json')
for n,r in sorted(load('roots.json').items()):
 s=q/'samples'/n
 if not (s/'run.json').exists():continue
 a=load(s/'run.json');ev=load(s/'paths.json')
 x=before[n]
 changed=[k for k,v in x.items() if not (P(r)/k).is_file() or sha((P(r)/k).read_bytes())!=v]
 extra=set(stamp(P(r)/'project'))-{k[8:] for k in x if k.startswith('project/')}
 t={k:ev[k][0][0] for k in ev if ev[k]}
 ok=t.get('findings.md',float('inf'))<t.get('revised.md',0)
 summary[n]=dict(code=a['code'],changed=changed,extra=sorted(extra),first_order=ok,paths={k:len(v) for k,v in ev.items()},seconds=a['seconds'],tokens=sum(y['input_tokens']+y['output_tokens'] for y in a['usage']),errors=a['errors'],cases=len(rows(body(n,'revised.md'))))
 if changed or extra or not ok or a['code'] or len(ev)!=2:print(n,summary[n])
 if not (s/'delta.json').exists():dump(s/'delta.json',describe(n))
print(len(summary),'份')
if len(summary)==20:
 assert stamp(p.parents[2])==load('history.json')
 assert all(sha(P(k).read_bytes())==v for k,v in load('../v4-results/v4.json').items())
 assert all(sha((q/k).read_bytes())==v for k,v in load('freeze.json')['files'].items())
 dump('integrity.json',dict(utc=now(),history=len(load('history.json')),v4=True,freeze=True,samples=summary))
