from lab import *
from relation import extract
def read(n,k):
 f=q/'samples'/n/(k+'.md')
 return f.read_text() if f.is_file() else ''
def rows(s):
 for row in extract(s):
  name=row['title'][5:]
  yield row['line'],name,{k:v[1] for k,v in row['fields'].items()}
def view(n,k,pat):
 s=read(n,k)
 print(n,k,len(s))
 if not s:print(read(n,'gate')[:145]);return
 if pat=='list':
  a=next(((i,x) for i,x in enumerate(s.splitlines(),1) if re.search('候選|公開邊界|Service.*Store|Store.*Service',x)),None)
  if a: print(a[0],a[1][:92])
  print(' '.join(str(i)+t[:24] for i,t,d in rows(s) if not t.startswith('FE') and re.search('FR-010|GAME_PAUSED|到期|逾時|最後在線|lastSeen|續期|暫離|離線|timeout',t+str(d))))
 elif pat.startswith('/'):
  for i,l in enumerate(s.splitlines(),1):
   if re.search(pat[1:],l):print(i,l[:270])
 else:
  for i,t,d in rows(s):
   if not re.search(pat,str(i)+' '+t):continue
   print(i,t[:26],*[str(d.get(x,''))[:175] for x in ['前置條件','輸入','觀測通道','預期輸出','必須不變']])
if __name__=='__main__':
 for n in sys.argv[3:]:
  for k in sys.argv[1].split(','):view(n,k,sys.argv[2])
