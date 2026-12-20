from lab import *
tag=sys.argv[1];names=[l.split()[0] for l in (q/(tag+'.tsv')).read_text().splitlines()[1:]]
assert len(names)==len(set(names))==(10 if tag=='A' else 15)
dump(tag+'-lock.json',dict(utc=now(),score=sha((q/(tag+'.tsv')).read_bytes()),samples={n:stamp(q/'samples'/n) for n in names}))
d={n:load('key.json')[n] for n in names}
dump(tag+'-reveal.json',dict(utc=now(),groups=d));print(d)
