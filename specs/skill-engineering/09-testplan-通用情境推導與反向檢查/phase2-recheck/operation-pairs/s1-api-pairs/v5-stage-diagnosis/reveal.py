from tally import *
lock=load('scores.lock.json')
assert all(sha((q/k).read_bytes())==h for k,h in lock['hashes'].items())
assert sha((q/'key.json').read_bytes())==load('freeze.json')['hashes']['key.json']
key=load('key.json');sc=load('scored.json');groups={}
for n,row in key.items():
 arm,src=row
 g=arm if not src else key[src][0]+'-'+arm
 groups.setdefault(g,[]).append(n)
 if src and n in st:assert get(n)['draft'][0]==get(src)['draft'][0]
for g,ns in sorted(groups.items()):
 print(g,ns, [sum(sc['rows'][int(n)-1][1][i]=='1' for n in ns) for i in range(6)])
 for n in ns:
  if n in st:print(n,key[n][1],*st[n][:3],end=' / ')
 print()
if not (q/'revealed.json').exists():dump('revealed.json',dict(utc=now(),lock=sha((q/'scores.lock.json').read_bytes()),groups=groups))
