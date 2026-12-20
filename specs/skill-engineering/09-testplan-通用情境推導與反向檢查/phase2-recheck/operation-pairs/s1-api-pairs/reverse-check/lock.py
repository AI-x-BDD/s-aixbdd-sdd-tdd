from lab import *
tag=sys.argv[1]
f=q/(tag+'.tsv');lines=f.read_text().splitlines()[1:]
assert len(lines)==(30 if tag=='one' else 20)
assert len(set(l.split()[0] for l in lines))==len(lines)
dump(tag+'-lock.json',dict(time=now(),scores=sha(f.read_bytes()),samples={l.split()[0]:stamp(q/'samples'/l.split()[0]) for l in lines}))
groups={}
for l in lines:
 n,t,*v=l.split();k,i,m=load('key.json')[n]
 if tag=='one':assert t==m
 g=(k+'-'+m) if m else n[0]+k[-1]
 groups.setdefault(g,[]).append(l)
for k,ls in sorted(groups.items()):
 assert len(ls)==5
 print(k,[l.split()[0] for l in ls],[sum(l.split()[i]=='1' for l in ls) for i in (range(2,7) if tag=='one' else range(1,9))])
dump(tag+'-reveal.json',dict(time=now(),groups=groups))
