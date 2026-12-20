from setup import *
import re
for i in range(11,21):
 n=str(i)
 for l in (q/'events.tsv').read_text().splitlines():
  t,j,k,h,size=l.split()
  if j!=n or k!='plan' or not int(size):continue
  f=q/'observed'/j/k/(h+'.md')
  a=f.read_text()
  if not re.search(r'^## .*風險.*未涵蓋',a,re.M):continue
  target=q/(n+'-full.md')
  if not target.exists():target.write_bytes(f.read_bytes())
  assert sha(target.read_bytes())==h
  print(n,h[:6],size)
  break
