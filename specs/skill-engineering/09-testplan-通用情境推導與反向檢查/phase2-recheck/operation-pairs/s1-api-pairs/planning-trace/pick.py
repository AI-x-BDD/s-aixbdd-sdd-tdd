from timeline import *
for a in sys.argv[1:]:
 n,k,*ids=a.split(':')
 print(n,k)
 for i,t,d in rows(content(n,k)):
  if str(i) in ids:print(i,' '.join(d.get(u,'')[-l:] for u,l in [('前置條件',55),('輸入',48),('預期輸出',76),('必須不變',51)]))
