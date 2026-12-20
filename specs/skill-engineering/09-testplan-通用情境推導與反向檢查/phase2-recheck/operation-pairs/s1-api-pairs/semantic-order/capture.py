from setup import *
roots=json.loads((q/'roots.json').read_text())
for n,r in roots.items():
 for t in ['gate','plan']:
  hashes=[x.split()[3] for x in (q/'events.tsv').read_text().splitlines() if x.split()[1:3]==[n,t] and int(x.split()[4])]
  if not hashes:continue
  first=q/'observed'/n/t/(hashes[0]+'.md')
  dst=q/(n+'-'+t+'.md')
  if not dst.exists():dst.write_bytes(first.read_bytes())
  assert sha(dst.read_bytes())==hashes[0]
  if len(hashes)>1:print(n,t,len(hashes))
