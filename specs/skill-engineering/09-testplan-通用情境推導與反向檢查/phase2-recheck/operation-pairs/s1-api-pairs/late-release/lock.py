from read_cases import *
fs={}
for l in (q/'formal.tsv').read_text().splitlines():
 n,v,b,*refs=l.split()
 assert n not in fs and len(refs)==12
 o=q/'samples'/n;files={}
 for k in ['plan','delivery','precheck','gate']:
  f=o/(k+'.md')
  if not f.exists():assert k=='precheck';continue
  files[k]=sha(f.read_bytes())
  if k=='gate':continue
  a=load(o/(k+'.verified.json'));assert a['sha']==files[k]
  if k=='plan':
   cnt=len(json.loads(a['stdout'])['findings']);ok=int(cnt==0 and a['exit']==0)
  if k=='delivery':assert not json.loads(a['stdout'])['findings'] and a['exit']==0
 s=read(n,'plan')
 assert all(int(i.lstrip('-'))<=len(s.splitlines()) for ref in refs for i in ref.split('+'))
 for _,h,x,typ in load(o/'paths.json')['project/'+dest]:
  if not x:assert s.encode().startswith((o/'observed'/h).read_bytes())
 fs[n]=dict(V123458=v+str(int(b=='11111'))+str(ok),SMLFX=b,refs=refs,findings=cnt,files=files,chars=len(s),cases=len(list(rows(s))))
assert len(fs)==20
if not (q/'formal-lock.json').exists():dump('formal-lock.json',dict(utc=now(),scores=fs))
assert fs==load('formal-lock.json')['scores']
print('V3 V4 V5 V8',[sum(int(a['V123458'][i]) for a in fs.values()) for i in range(2,6)])
