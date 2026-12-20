from read_cases import *
fs=load('formal-lock.json')['scores'];ts={};us={}
for row in (q/'stages.tsv').read_text().splitlines():
 n,*parts=row.split();o=q/'samples'/n;seq=parts[:4]+[fs[n]['SMLFX']]
 stamps=[];hashes=[]
 for k,ref in zip(['candidates','draft','review','checked','plan'],parts[4:]+['1']):
  z=load(o/'paths.json')[k+'.md' if k!='plan' else 'project/'+dest]
  if k=='plan':z=[v for v in z if v[2]]
  else:assert len(z)==1
  h=sha(read(n,k).encode());assert z[0][1]==h and h
  assert max(map(int,ref.split('+')))<=len(read(n,k).splitlines())
  stamps.append(z[0][0]);hashes.append(h)
 assert all(x<y for x,y in zip(stamps,stamps[1:]))
 ts[n]=dict(states=seq,refs=parts[4:],mtime=stamps,sha=hashes)
assert len(ts)==10
for n,x in fs.items():
 s,m,l,f,r=x['SMLFX']
 us[n]=dict(U=''.join(['1' if s+m+l+f=='1111' else '0',str(int(n!='17')),l,'1','1',str(int(n not in ['10','11','16','18']))]),M=m*4,awayF=f)
z=dict(stages=ts,effects=us,reading=sha((q/'effects.md').read_bytes()))
if not (q/'trace-lock.json').exists():dump('trace-lock.json',dict(utc=now(),data=z))
assert load('trace-lock.json')['data']==z
