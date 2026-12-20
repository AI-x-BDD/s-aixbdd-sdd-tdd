from lab import *
tag=sys.argv[1]
rs=[l.split() for l in (q/(tag+'.tsv')).read_text().splitlines()[1:]]
roots=load(tag+'roots.json')
assert len(rs)==len(set(x[0] for x in rs))
if tag=='one':
 assert sorted(r[0] for r in rs)==sorted(load('feed.json')['jobs'])
 for n,*x in rs:
  assert len(x)==9
  for y in x[:8]:assert 0<abs(int(y))<=len((q/'samples'/n/'draft.md').read_text().splitlines())
else:assert sorted(r[0] for r in rs)==sorted(roots)
assert all((q/'samples'/n/'run.json').exists() for n in roots)
dump(tag+'-lock.json',dict(utc=now(),scores=sha((q/(tag+'.tsv')).read_bytes()),samples={n:stamp(q/'samples'/n) for n in roots}))
g={};key=load(tag+'key.json')
for r in sorted(rs):g.setdefault(key[r[0]][0],[]).append(r)
sc={}
for k,rows in sorted(g.items()):
 if tag=='one':
  sc[k]=[sum(int(r[1])>0 for r in rows),sum(min(map(int,r[2:4]))>0 for r in rows),sum(min(map(int,r[4:9]))>0 for r in rows)]
 else:sc[k]=[sum(v=='1' for v in col) for col in list(zip(*rows))[1:9]]
 print(k,sc[k],[r[0] for r in rows])
dump(tag+'-reveal.json',dict(utc=now(),groups=g,scores=sc))
