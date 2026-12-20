from observe import *
def verify():
 assert stamp(p.parents[2])==load('history.json')
 v4=load('../v4-results/v4.json')
 assert all(sha(P(k).read_bytes())==v for k,v in v4.items())
 assert all(sha((q/k).read_bytes())==v for k,v in load('freeze.json')['hashes'].items())
 result={};initial=0;new={};bad=[];other=[]
 for tag in ['one','two']:
  lock=load(tag+'-lock.json')
  assert sha((q/(tag+'.tsv')).read_bytes())==lock['scores']
  for n,root in load(tag+'roots.json').items():
   r=P(root);s=q/'samples'/n;init=load(tag+'initial.json')[n];initial+=len(init)
   assert stamp(s)==lock['samples'][n]
   changes=[k for k,h in init.items() if not (r/k).is_file() or sha((r/k).read_bytes())!=h]
   if changes:bad.append((n,changes))
   extra=sorted(k for k in stamp(r/'project') if 'project/'+k not in init)
   if extra:new[n]=extra
   run=load(s/'run.json')
   item=result[n]=dict(code=run['code'],errors=run['errors'],paths=[])
   if n.isdigit():
    for k,h in load('feed.json')['jobs'].get(n,{}).items():
     assert sha((r/k).read_bytes())==h==sha((s/k).read_bytes())
   for l in (s/'events.tsv').read_text().splitlines():
    t,typ,k,h,size,ok,ts,src=l.split('\t')
    assert sha((s/'observed'/h).read_bytes())==h and int(size)==(s/'observed'/h).stat().st_size
    if k.endswith('testplan.md') and k!=proper:other.append((n,k))
   for k,events in load(s/'paths.json').items():
    item['paths'].append(k);f=r/k
    if f.exists():assert sha(f.read_bytes())==events[-1][1],(n,k)
   if (s/'delivery.md').is_file():
    assert (s/'delivery.md').read_bytes()==(r/proper).read_bytes()
    for x in ['plan','precheck','delivery']:
     f=s/(x+'.md')
     if not f.exists():continue
     z=load(s/(x+'.verified.json'));assert z['sha']==sha(f.read_bytes())
     item[x]=[z['sha'],z['exit'],len(json.loads(z['stdout'])['findings'])]
   if n.startswith('C'):assert not extra and not (s/'draft.md').exists()
 for j in range(5):
  a,b=[next(r[0] for r in load('one-reveal.json')['groups'][k] if (int(r[0])-1)//6==j) for k in ['A1','A5']]
  assert load('feed.json')['jobs'][a]==load('feed.json')['jobs'][b] and load('oneinitial.json')[a]==load('oneinitial.json')[b]
 print(len(result),initial,'changed',bad,'added',new,'outside',other)
 dump('integrity.json',dict(utc=now(),history=len(load('history.json')),baseline=len(v4),initial=initial,changes=bad,new=new,outside=other,samples=result))
if __name__=='__main__':verify()
