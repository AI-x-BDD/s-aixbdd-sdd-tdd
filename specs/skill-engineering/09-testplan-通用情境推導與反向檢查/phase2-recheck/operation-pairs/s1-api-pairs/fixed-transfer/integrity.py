from review import *
from diag import seq
def check(n):
 s=q/'samples'/n;r=P(load('roots.json')[n])
 ev=load(s/'capture.json');a=load(s/'run.json')
 init=load('initial.json')[n]
 changed=[k for k,h in init.items() if not (r/k).exists() or sha((r/k).read_bytes())!=h]
 more=set(stamp(r/'project'))-{k[8:] for k in init if k.startswith('project/')}
 ok=[e[1] for e in ev]==seq
 if ok:
  for i,e in enumerate(ev):
   assert sha((s/(e[1]+'.md')).read_bytes())==e[2]
   if i<2:
    _,_,h,t,hs=load(s/(e[1]+'.release.json'))
    ok &= e[2]==h and e[4]<=t<=ev[i+1][4] and hs==sha((r/('next%d.md'%(i+3))).read_bytes())
 d=dict(code=a['code'],order=ok,changed=changed,extra=sorted(more),seconds=a['seconds'],errors=a['errors'],tokens=sum(x['input_tokens']+x['output_tokens'] for x in a['usage']),cases=[len(rows(body(n,k+'.md'))) for k in seq[1:]])
 if not ok or changed or more or a['code'] or a['errors']:print(n,d)
 if body(n,'T4.md') and not (s/'delta.json').exists():dump(s/'delta.json',describe(n))
 return d
d={f.parent.name:check(f.parent.name) for f in q.glob('samples/[0-9]*/run.json')}
print(len(d),sum(z['tokens'] for z in d.values()))
if len(d)==45 and not (q/'integrity.json').exists():dump('integrity.json',d)
