from compare import *
targetids={'01':[41,42,43,44],'03':list(range(52,58)),'06':list(range(37,42)),'08':[31,32,34],'11':list(range(38,43))}
fields=['意圖','前置條件','輸入','觀測通道','預期輸出','必須不變','預期 Red']
def selected(n,s):
 src=source(n)
 for i,t,d in cases(s):
  if t.split(' ')[0] in ['BE-%02d'%k for k in targetids[src]]:yield i,t,d
def viewx(n):
 orig={t.split()[0]:d for i,t,d in selected(n,draft(n))}
 print(n,source(n))
 for k in ['review','final']:
  s=read(n,k)
  items=list(selected(n,s))
  print(k[0],[(i,t[:5]) for i,t,d in items],end=' ')
  for i,t,d in items:
   ref=orig.get(t.split()[0],{})
   diff=[j for j,f in enumerate(fields) if d.get(f)!=ref.get(f)]
   if diff:print(t[:5],''.join(map(str,diff)),end=' ')
   if k=='review' or diff:
    for j in diff:
     if j in [4,5,6]:print(str(j)+d.get(fields[j],'')[:95],end=' ')
   orig[t.split()[0]]=d
  print()
if __name__=='__main__':
 for n in sys.argv[1:]:viewx(n)
