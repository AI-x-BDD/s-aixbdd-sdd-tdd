from observe import *
from relation import extract
import statistics
a={};groups={}
for n,(k,i,t) in sorted(load('key.json').items()):
 s=q/'samples'/n;r=P(load('roots.json')[n])
 if not (s/'run.json').exists():continue
 run=load(s/'run.json');evt=load(s/'paths.json')
 x=load('initial.json')[n];changed=[z for z,h in x.items() if not (r/z).is_file() or sha((r/z).read_bytes())!=h]
 extra=sorted(set(stamp(r/'project'))-{z[8:] for z in x if z.startswith('project/')})
 files=[z for z in evt if z.endswith('testplan.md') and z!=proper]
 f=s/('revised.md' if t else 'plan.md')
 stat=dict(changed=changed,extra=extra,misplaced=files,code=run['code'],errors=len(run['errors']),seconds=run['seconds'],tokens=sum(z['input_tokens']+z['output_tokens'] for z in run['usage']),cases=len(extract(f.read_text())) if f.exists() else None)
 if t:
  assert sha((r/'input.md').read_bytes())==load('feed.json')[n]
  assert evt['findings.md'][0][0]<evt['revised.md'][0][0]
  if k=='A1':
   assert load(s/'release.json')[1][-1][3]==sha((s/'derived.md').read_bytes())
   assert evt['derived.md'][0][0]<(r/'input.md').stat().st_mtime_ns<evt['findings.md'][0][0]
 if proper in evt:
  stat['versions']=evt[proper]
  for name in ['plan','precheck','delivery']:
   path=s/(name+'.verified.json')
   if path.exists():
    y=load(path);stat[name]=[y['exit'],len(json.loads(y['stdout'])['findings']),y['sha']]
 a[n]=stat
 g=k if n[0] in 'ND' else n[0]+k[-1]
 groups.setdefault(g,[]).append(stat)
 if changed or files or extra and extra!=[dest] or run['code']:print(n,changed,files,extra[:3])
for g,ls in groups.items():print(g,len(ls),round(statistics.median(z['seconds'] for z in ls),1),sum(z['tokens'] for z in ls),sum(z['cases'] or 0 for z in ls),sum(z['errors'] for z in ls))
if len(a)==55:
 for nm in ['freeze','feed-lock']:
  assert all(sha((q/z).read_bytes())==h for z,h in load(nm+'.json')['hashes'].items())
 assert all(sha(P(z).read_bytes())==h for z,h in load('../v4-results/v4.json').items())
 hist=stamp(p.parents[2]);oldhist=load('history.json');diff=[k for k in set(hist)|set(oldhist) if hist.get(k)!=oldhist.get(k)]
 print('舊檔差異',diff[:6])
 dump('integrity.json',dict(utc=now(),history_diff=diff,v4=True,freeze=True,feed=True,runs=a))
