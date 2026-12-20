from lab import *
key=load('onekey.json');roots=load('oneroots.json');jobs={};missing={};data={}
for n,(k,src) in sorted(key.items()):
 if src:continue
 s=q/'samples'/n
 if not all((s/f).exists() for f in ['candidates.md','selected.md','ids.json']):
  missing[n]='缺來源';continue
 c=(s/'candidates.md').read_bytes();a=(s/'selected.md').read_bytes();m=load(s/'ids.json')
 assert all((P(roots[n])/f).read_bytes()==(s/f).read_bytes() for f in ['candidates.md','selected.md','ids.json'])
 t=[(re.match(r'^\s*(C\d+)\b',l),l) for l in c.decode().splitlines() if l.strip()]
 if not all(x for x,l in t):missing[n]='行首不可對應';continue
 d={x[1]:l for x,l in t};ids=m['selected']
 if len(d)!=len(t) or not ids or set(d)!=set(m['decisions']) or not set(ids)<=set(d):missing[n]='範圍不明';continue
 b=a+b'\n\n'+('\n'.join(l for i,l in d.items() if i in ids)+'\n').encode()
 data[n]=(a,b,c)
for n,(k,src) in sorted(key.items()):
 if not src or src not in data:continue
 a,b,c=data[src];files={'selected.md':b if k in ['A2','A4'] else a}
 if k in ['A3','A4']:files['candidates.md']=c
 jobs[n]={f:sha(x) for f,x in files.items()}
for i in range(5):
 ids=[n for n in jobs if (int(n)-1)//6==i and key[n][0] in ('A1','A5')]
 if ids:assert len(ids)==2 and jobs[ids[0]]==jobs[ids[1]] and load('oneinitial.json')[ids[0]]==load('oneinitial.json')[ids[1]]
print('可投放',len(jobs),missing)
if sys.argv[1]=='send':
 for n in jobs:
  k,src=key[n];a,b,c=data[src]
  for f,h in jobs[n].items():
   x=c if f=='candidates.md' else b if k in ['A2','A4'] else a
   assert sha(x)==h;put(P(roots[n])/f,x)
 dump('feed.json',dict(utc=now(),jobs=jobs,missing=missing))
