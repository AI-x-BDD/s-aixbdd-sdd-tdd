from cases import *
from ops import ops
import ast
s=draft('14');sent=next(c for i,rc,c,j in ops('14') if i=='item_34' and rc==0).splitlines()
text='收到回應時已保存結果、原收據、權限或訊息與預期不同。'
assert s.count(text)==6
r=s
for l in sent[42:48]:
 x=ast.literal_eval(l.rstrip(','))
 assert type(x)==str
 r=r.replace(text,x,1)
def fields11(s):
 return {t[:5]:d for i,t,d in selected('14',s)}
a=fields11(s)
out={}
for n in ['06','14','03']:
 for k in ('review','final'):
  b=fields11(read(n,k));assert set(a)==set(b)
  assert all(a[y]['必須不變']==d['必須不變'] and a[y]['預期 Red']!=d['預期 Red'] for y,d in b.items())
  out[n+k]={y:[z for z in d if a[y][z]!=d[z]] for y,d in b.items()}
assert fields11(r)==fields11(read('14','review'))
out['offline']='only six ordered literal substitutions on a copy in memory, compared BE-38 to BE-42'
for n in sorted(initial):
 for k in ('review','final'):
  ds=targets(n,k)
  assert len(ds)==len(list(selected(n,draft(n))))
  for i,t,d in ds:
   assert all(d.get(f,'').strip() for f in fields)
if not (q/'replay.json').exists():dump('replay.json',out)
assert load('replay.json')==out
print(out)
