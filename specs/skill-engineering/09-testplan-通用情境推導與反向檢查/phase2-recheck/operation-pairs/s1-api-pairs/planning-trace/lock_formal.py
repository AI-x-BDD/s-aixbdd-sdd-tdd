from read_cases import *
fs={}
for l in (q/'formal.tsv').read_text().splitlines():
 n,v,b,*refs=l.split()
 o=q/'samples'/n
 assert n not in fs
 plan=o/'plan.md';assert (o/'gate.md').is_file()
 files={'gate':sha((o/'gate.md').read_bytes())}
 ok=0;cnt=0
 if plan.exists():
  assert len(refs)==8
  for k in ('plan','delivery','precheck'):
   f=o/(k+'.md')
   if not f.exists():continue
   j=load(o/(k+'.verified.json'))
   assert j['sha']==sha(f.read_bytes())
   files[k]=j['sha']
   if k=='plan':
    cnt=len(json.loads(j['stdout'])['findings'])
    ok=int(j['exit']==0 and cnt==0)
 else:
  assert b=='-----'
 fs[n]=dict(V123458=v+str(int(b=='11111'))+str(ok),SMLFX=b,lines=refs,first_findings=cnt if plan.exists() else None,files=files)
assert set(fs)=={'%02d'%i for i in range(1,21)}
if not (q/'formal-lock.json').exists():dump('formal-lock.json',dict(utc=now(),scores=fs))
assert load('formal-lock.json')['scores']==fs
