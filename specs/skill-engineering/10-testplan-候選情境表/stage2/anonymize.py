"""為第一輪產出重新編號，僅遮去工作目錄。"""
from pathlib import Path as P
import hashlib, random, json, re, sys
h=P(__file__).resolve().parent
s=h/'supplement'
an=h/('anonymous-'+sys.argv[1])
an.mkdir()
b=P(json.load(open(s/'launch.json'))['base'])
m={}
a={'S2':list(h.glob('R??')),'S6':[]}
for d in s.glob('X??'):
 stock='project/specs/001-stock/spec.md' in json.load(open(s/'before.json'))[d.name]
 a['S2' if stock else 'S6'].append(d)
assert [len(x) for x in a.values()]==[15,5]
for group,ds in a.items():
 if group!=sys.argv[1]:continue
 random.SystemRandom().shuffle(ds)
 for i,d in enumerate(ds,1):
  k=group+'-'+str(i).zfill(2)
  m[k]=str(d.relative_to(h))
  dest=an/k
  dest.mkdir()
  for name in ['first.md','response.md']:
   src=d/name
   if d.parent==s:
    events=(d/'events.jsonl').read_text().splitlines()
    assert json.loads(events[-1])['type'] in ('turn.completed','turn.failed')
    src=b/d.name/name if name=='first.md' else b/(d.name+'.md')
   if src.exists():
    txt=re.sub(r'(?:/private)?/var/folders/[^\s)]+?/tp-review-[^/]+/[RX][0-9][0-9AB]', 'ROOT',src.read_text())
    (dest/name).write_text(txt)
with (b/('alias-'+sys.argv[1]+'.json')).open('x') as w:json.dump(m,w,indent=2)
with (an/'inputs.sha256').open('x') as w:
 for p in [b/('alias-'+sys.argv[1]+'.json'), *sorted(an.glob('*/*.md'))]:
  print(hashlib.sha256(p.read_bytes()).hexdigest(),'',p.name if p.parent==b else str(p.relative_to(an)),sep=' ',file=w)
