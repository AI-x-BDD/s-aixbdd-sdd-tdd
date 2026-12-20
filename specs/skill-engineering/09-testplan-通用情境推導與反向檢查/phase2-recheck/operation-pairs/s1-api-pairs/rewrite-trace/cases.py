from align import *
def targets(n,k):
 orig=[t.split(' ',1)[-1].strip() for i,t,d in selected(n,draft(n))]
 return [(i,t,d) for i,t,d in cases(read(n,k)) if t.split(' ',1)[-1].strip() in orig]
if __name__=='__main__':
 for n in sys.argv[1:]:
  for i,t,d in targets(n,'review'):
   print(n,i,t[:9],d.get('預期輸出','')[:90],d.get('必須不變','')[:69])
