from lab import *
import csv
tag=sys.argv[1]
rows=list(csv.reader((q/(tag+'.tsv')).open(),delimiter='\t'))[1:]
ids=[r[0] for r in rows]
assert sorted(ids)==sorted(load(tag+'roots.json'))
for r in rows:
 s=q/'samples'/r[0]
 assert (s/'run.json').exists()
 if tag=='one' and int(r[0])>5:
  for k in ['before','draft','merges','candidates']:assert (s/(k+'.md')).exists()
  assert len(r)==11
files=[q/(tag+'.tsv'),q/'protocol.md']+([q/'sources.md'] if tag=='one' else [])
dump(tag+'-lock.json',dict(utc=now(),hashes={k.name:sha(k.read_bytes()) for k in files},samples={n:stamp(q/'samples'/n) for n in ids}))
if tag=='one':
 key=load('onekey.json');groups={}
 for r in sorted(rows):
  n=r[0];k=key[n][0]
  if k=='S':continue
  groups.setdefault(k,[]).append(r)
 assert len(groups)==4 and all(len(g)==5 and any(int(r[3])<0 for r in g) for g in groups.values())
 result={k:dict(ids=[r[0] for r in g],first=sum(r[1]=='11111' for r in g),v5=sum(r[2]=='11111' for r in g),v3=sum(int(r[3])>0 for r in g),v4=sum(int(r[4])>0 for r in g)) for k,g in sorted(groups.items())}
 dump('one-reveal.json',dict(utc=now(),chosen=None,results=result));print(result)
else:
 arms=load('twoarms.json')
 dump('two-reveal.json',dict(utc=now(),groups={a:[r for r in sorted(rows) if arms[r[0]]==a] for a in sorted(set(arms.values()))}))
