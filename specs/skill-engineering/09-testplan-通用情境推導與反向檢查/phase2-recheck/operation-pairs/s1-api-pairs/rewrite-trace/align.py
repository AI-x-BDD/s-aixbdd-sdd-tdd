from focus import *
def tab(n):
 orig=list(selected(n,draft(n)))
 for stage in ('review','final'):
  print(n,stage[0],end=' ')
  a=labels(read(n,stage));d0={}
  for i,t,d in orig:
   key=t.split(' ',1)[-1].strip()
   if key not in a:print('missing'+t[:5],end=' ');continue
   j,title,u=a[key]
   changes=''.join(str(z) for z,f in enumerate(fields) if d.get(f)!=u.get(f))
   print(str(j)+':'+changes,end=' ')
  print()
if __name__=='__main__':
 for n in sorted(initial):
  if read(n,'review'):tab(n)
