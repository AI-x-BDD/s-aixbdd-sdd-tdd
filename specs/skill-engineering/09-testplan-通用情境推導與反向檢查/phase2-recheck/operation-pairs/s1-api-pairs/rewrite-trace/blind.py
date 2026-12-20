from cases import *
record={}
for n in sorted(initial):
 ref=list(selected(n,draft(n)))
 item={}
 for k in ('review','final'):
  xs=targets(n,k)
  assert len(xs)==len(ref)
  diff=[]
  for (i,t,d),(j,u,c) in zip(ref,xs):
   assert t.split(' ',1)[1]==u.split(' ',1)[1]
   diff.append([i,j,[f for f in fields if c.get(f)!=d.get(f)]])
  item[k]=dict(sha=sha(read(n,k).encode()),delta=diff,scope=len(cases(read(n,k))),rows=[i for i,t,d in xs])
 item.update(source=source(n),E4=int(n!='12'),E5=1,E8=0 if n=='12' else ('?' if n=='07' else 1),original_time_preserved=1,wrong_column=0)
 record[n]=item
if not (q/'blind-lock.json').exists():dump('blind-lock.json',dict(utc=now(),ratings=record))
assert load('blind-lock.json')['ratings']==record
