from pathlib import Path as P
import re,collections
import access
for p in sorted(P('data').glob('P*')):
 d=[f.read_text() for f in sorted((p/'visible').glob('*'))]
 print(p,len(d),[len(access.pages(t)) for t in d],len(d[-1]),sum(map(len,d)))
 a,b,c=d[-1],(p/'control/review.md').read_text(),(p/'control/final.md').read_text()
 for x,y in [(a,b),(b,c)]:
  matches=lambda s:list(re.finditer(r'【處置起】\n(.*?)【處置止】',s,re.S))
  z=[(e.start(1),e.end(1),len(f[1])-len(e[1])) for e,f in zip(matches(x),matches(y)) if e[1]!=f[1]]
  gaps=[k[0]-i[1] for i,k in zip(z,z[1:])]
  print(len(z),len(y)-len(x),sorted(collections.Counter(i[0]*10//len(x) for i in z).items()),min(gaps),sum(g<=100 for g in gaps),sum(e[2]!=0 for e in z)/len(z))
