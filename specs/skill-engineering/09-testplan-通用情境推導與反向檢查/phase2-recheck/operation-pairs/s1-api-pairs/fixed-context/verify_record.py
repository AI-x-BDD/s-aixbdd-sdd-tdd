from lab import *
from collections import Counter
def verify():
 counts=Counter();roots=set();k=load('key.json')
 for j in range(1,106):
  n='%03d'%j;o=q/'samples'/n;z=load(o/'result.json')
  assert z['code']==0 and z['intact']
  start,r=load(o/'start.json');assert r not in roots;roots.add(r)
  a=load(o/'initial.json')
  assert all(sha((P(r)/x).read_bytes())==h for x,h in a.items())
  assert all(sha((o/f).read_bytes())==h for f,h in load(k[j-1][2][0]+'-lock.json')['scores'][n]['evidence'].items())
  assert [t for _,t,h in z['events']]==(['gate'] if j in [8,36] else (['T1'] if k[j-1][2]=='B0' else [])+['T2','T3','T4'])
  assert start<=z['events'][0][0]<=z['events'][-1][0]<=z['end']
  for _,t,h in z['events']:counts[t]+=1
  for ev in z['info']:
   counts[ev['type']]+=1
   if 'usage' in ev:counts.update(ev['usage'])
 for i in range(1,61,4):
  data={k[j-1][2]:load('samples/%03d/initial.json'%j) for j in range(i,i+4)}
  for a,b,f in [('A0','A1','before.md'),('A2','A3','before.md'),('A0','A2','start.md'),('A1','A3','start.md')]:
   assert [x for x in data[b] if data[b][x]!=data[a].get(x)]==[f]
 for i in range(61,106,3):
  data={k[j-1][2]:load('samples/%03d/initial.json'%j) for j in range(i,i+3)}
  assert data['B1'].pop('T1.md')==sha((q/('samples/%03d/T1.md'%i)).read_bytes())
  assert data['B1']==data['B2']
  assert data['B1'].pop('first.md')==data['B0'].pop('start.md')
  assert data['B1'].pop('start.md')==sha((q/'prompts/review1.md').read_bytes())
  assert data['B1']==data['B0']
 assert all(sha((q/f).read_bytes())==h for f,h in load('freeze.json')['files'].items())
 assert all(sha(P(f).read_bytes())==h for f,h in load('../v4-results/v4.json').items())
 return dict(counts=counts,roots=len(roots),frozen=len(load('freeze.json')['files']),groups=21,positions=105,gate=[8,36])
a=verify();assert a==verify();print(a)
if not (q/'verify.json').exists():dump('verify.json',a)
else:assert load('verify.json')==a
