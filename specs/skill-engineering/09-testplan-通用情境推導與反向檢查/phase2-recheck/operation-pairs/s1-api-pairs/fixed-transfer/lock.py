from lab import *
from collections import defaultdict
tag=sys.argv[1]
f=q/(tag+'.tsv');a=[l.split() for l in f.read_text().splitlines()[1:]]
assert len(a)==len(set(l[0] for l in a))==(45 if tag=='one' else 20)
assert all((q/'samples'/l[0]/'run.json').is_file() for l in a)
dump(tag+'-lock.json',dict(utc=now(),score=sha(f.read_bytes()),files={l[0]:stamp(q/'samples'/l[0]) for l in a}))
g=defaultdict(dict)
for l in a:
 n=l[0];t,i,k,prior=load('key.json')[n]
 if tag=='one':assert load('provenance.json')[prior][1]==l[1]
 g[t+str(k)][i]=l
for k,ls in sorted(g.items()):
 assert len(ls)==5
 print(k,','.join(z[0] for i,z in sorted(ls.items())),[sum(z[j]=='1' for z in ls.values()) for j in range(2 if tag=='one' else 1,9)])
dump(tag+'-reveal.json',dict(utc=now(),groups=g))
