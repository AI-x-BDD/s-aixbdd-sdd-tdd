from resume import *
def verify():
 assert stamp(p.parents[2])==load('history.json')
 assert all(sha((q/k).read_bytes())==h for k,h in load('freeze.json')['hashes'].items())
 assert sha((q/'events.tsv').read_bytes())==load('pause-07/checkpoint.json')['events']
 assert all(sha(P(f).read_bytes())==h for f,h in json.loads((v/'v4.json').read_text()).items())
 roots=load('roots.json');initial=load('initial.json');feed=load('feed.json')
 observed={n:{} for n in roots}
 for row in events().splitlines():
  t,n,k,h,size,ns=row.split()
  b=(q/'observed'/n/k/(h+'.md')).read_bytes()
  assert sha(b)==h and len(b)==int(size)
  if int(size):observed[n].setdefault(k,[]).append((int(ns),h))
 for n,r in roots.items():
  root=P(r);s=observed[n]
  assert all(sha((root/k).read_bytes())==h for k,h in initial[n].items())
  if n in feed['na']:
   assert not s and stamp(root)==initial[n];continue
  if n in feed['hashes']:assert s['draft'][0][1]==feed['hashes'][n]==sha((root/'draft.md').read_bytes())
  assert 'gate' in s
  for k,entries in s.items():
   path=root/'project'/dest if k=='plan' else root/(k+'.md')
   assert sha(path.read_bytes())==entries[-1][1],(n,k)
  if 'draft' in s and 'plan' in s:
   assert all(k in s for k in ['draft','review','checked'])
  order=[s[k][0][0] for k in stage[:-2]+['plan'] if k in s]
  if sorted(order)!=order:print('timestamp check',n,order)
 dump('integrity.json',dict(utc=now(),files=len(load('history.json')),events=len(events().splitlines()),inputs=len(initial)*21,samples=observed))
 put(q/'all.tsv',events().encode())
if __name__=='__main__':verify()
