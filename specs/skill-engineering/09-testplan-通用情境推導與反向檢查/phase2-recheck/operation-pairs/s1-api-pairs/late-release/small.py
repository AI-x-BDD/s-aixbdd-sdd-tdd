from read_cases import *
for arg in sys.argv[2:]:
 n,*ids=arg.split(':')
 for k in sys.argv[1].split(','):
  for i,t,d in rows(read(n,k)):
   if str(i) in ids:
    print(n,i,' '.join(d.get(j,'').replace('\n',' ')[-size:] for j,size in zip(['前置條件','輸入','預期輸出','必須不變'],[42,28,62,26])))
