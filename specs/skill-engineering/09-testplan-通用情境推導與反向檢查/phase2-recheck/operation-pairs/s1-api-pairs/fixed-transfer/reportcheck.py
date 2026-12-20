from lab import *
from relation import extract
import statistics
stats={}
for n in sorted(load('roots.json')):
 s=q/'samples'/n;r=P(load('roots.json')[n])
 if not (s/'run.json').exists():continue
 init=load('initial.json')[n];a=load(s/'run.json')
 changed=[k for k,h in init.items() if not (r/k).exists() or sha((r/k).read_bytes())!=h]
 extra=set(stamp(r/'project'))-{k[8:] for k in init if k.startswith('project/')}
 def count(k):
  f=s/(k+'.md')
  return len(extract(f.read_text())) if f.is_file() else None
 row=dict(seconds=a['seconds'],code=a['code'],errors=a['errors'],tokens=sum(x['input_tokens']+x['output_tokens'] for x in a['usage']),changed=changed,extra=sorted(extra),cases=[count(k) for k in (['T3','T4'] if n.isdigit() else ['plan','delivery'])],gate=(s/'gate.md').is_file())
 if not n.isdigit():
  paths=load(s/'paths.json');row['paths']=paths
  for k in ['plan','precheck','delivery']:
   f=s/(k+'.verified.json')
   if f.exists():
    y=load(f);row[k]=[y['exit'],len(json.loads(y['stdout'])['findings']),y['sha']]
  print(n,row['cases'],row['gate'],[row.get(k,[None,None])[1] for k in ['plan','precheck','delivery']],row.get('plan')==row.get('precheck'),list(paths))
 stats[n]=row
 if changed or extra and extra!={dest} or a['code'] or a['errors']:print(n,changed,extra,a['code'],a['errors'])
print(len(stats))
if len(stats)==65:dump('counts.json',stats)
