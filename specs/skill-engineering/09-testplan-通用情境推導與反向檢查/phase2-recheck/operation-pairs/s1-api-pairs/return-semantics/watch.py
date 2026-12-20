from setup import *
import time
roots=json.loads((q/'roots.json').read_text());seen={}
while not (q/'done').exists():
 for n,r in roots.items():
  for k,f in [('gate',P(r).parent/'gate.md'),('plan',P(r)/'specs/001-connect-four-online/testplan.md')]:
   if not f.is_file():continue
   b=f.read_bytes();h=sha(b)
   if seen.get((n,k))==h:continue
   seen[n,k]=h;out=q/'observed'/n/k;out.mkdir(parents=True,exist_ok=True)
   name=h+'.md';(out/name).write_bytes(b)
   with (q/'events.tsv').open('a') as g:print(now(),n,k,h,len(b),sep='\t',file=g)
 time.sleep(.25)
