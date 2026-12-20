from timeline import *
fs=load('formal-lock.json')['scores']
ls={}
for line in (q/'stages.tsv').read_text().splitlines():
 n,*parts=line.split();r=parts[:4]+[fs[n]['SMLFX']];refs=parts[4:]
 assert all(len(x)==5 for x in r)
 o=q/'samples'/n
 times=[];ev=[]
 for k,l in zip(['candidates','draft','review','checked','plan'],refs+['1']):
  z=load(o/'paths.json')[k+'.md' if k!='plan' else 'project/'+dest]
  if k=='plan':z=[a for a in z if a[2]]
  times.append(z[0][0])
  assert sha(read(n,k).encode())==z[0][1]
  assert max(map(int,l.split('+')))<=len(read(n,k).splitlines())
  ev.append(z[0][1])
 assert all(a<b for a,b in zip(times,times[1:]))
 ls[n]=dict(states=r,refs=refs,mtime=times,sha=ev)
assert len(ls)==10
if not (q/'trace-lock.json').exists():dump('trace-lock.json',dict(utc=now(),scores=ls))
assert load('trace-lock.json')['scores']==ls
