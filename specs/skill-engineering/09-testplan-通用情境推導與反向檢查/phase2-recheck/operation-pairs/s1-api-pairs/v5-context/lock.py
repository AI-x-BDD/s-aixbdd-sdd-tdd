from lab import *
tag=sys.argv[1];rows=[l.split() for l in (q/(tag+'.tsv')).read_text().splitlines()[1:]]
roots=load(tag+'roots.json')
assert sorted(roots)==sorted(r[0] for r in rows)
for n,*values in rows:
 s=q/'samples'/n;assert (s/'run.json').exists()
 if tag=='one':
  assert len(values)==11
  for i,num in enumerate(values[:10]):
   f=s/('draft.md' if i<8 else 'selected.md')
   assert abs(int(num))<=len(f.read_text().splitlines()),(n,num)
dump(tag+'-lock.json',dict(utc=now(),scores=sha((q/(tag+'.tsv')).read_bytes()),samples={n:stamp(q/'samples'/n) for n in roots}))
key=load(tag+'key.json') if tag=='one' else load('twoarms.json')
g={}
for r in sorted(rows):g.setdefault(key[r[0]][0] if tag=='one' else key[r[0]],[]).append(r)
assert all(len(x)==5 for x in g.values())
if tag=='one':
 def ok(r):return all(int(i)>0 for i in r[1:9])
 scores={k:[sum(int(r[1])>0 for r in rs),sum(min(map(int,r[2:4]))>0 for r in rs),sum(min(map(int,r[4:9]))>0 for r in rs)] for k,rs in sorted(g.items())}
 print(scores)
 assert all(ok(x) for x in g['A1']) or all(not all(ok(x) for x in g[k]) for k in ['A2','A4']),'inspect qualifying comparisons'
 dump('one-reveal.json',dict(utc=now(),groups=g,scores=scores,chosen=None))
else:dump('two-reveal.json',dict(utc=now(),groups=g))
print({k:[r[0] for r in rs] for k,rs in g.items()})
