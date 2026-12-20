from lab import *
roots=load('oneroots.json');key=load('onekey.json');initial=load('oneinitial.json')
locks={};jobs=[]
for n,(arm,src) in sorted(key.items()):
 if not src:continue
 s=q/'samples'/src;f=s/'candidates.md'
 assert (s/'run.json').exists()
 if not f.exists():locks[n]=None;continue
 b=f.read_bytes();r=P(roots[n])
 assert b and b==(P(roots[src])/'candidates.md').read_bytes()
 assert len(list((s/'candidates').glob('*.md')))==1
 assert stamp(r)==initial[n]
 locks[n]=sha(b);jobs.append((n,r,b))
for n,r,b in jobs:
 put(r/'candidates.md',b);assert sha((r/'candidates.md').read_bytes())==locks[n]
dump('feed.json',dict(utc=now(),hashes=locks))
print(' '.join(n for n,r,b in jobs))
