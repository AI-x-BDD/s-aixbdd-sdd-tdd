from read_cases import *
def compact(n,k):
 s=read(n,k);print(n,k,len(s))
 if not s:
  print(read(n,'gate')[:110]);return
 def test(p,x):return re.search(p,x,re.I)
 def cut(x):return x.replace('\n',' ')[:23]
 for i,t,d in rows(s):
  if test('^FE-|^AJ-|^J[0-9]',t):continue
  a=d.get('前置條件','');b=d.get('輸入','');c=d.get('預期輸出','');e=d.get('必須不變','')
  p=a+b+c+e;v=t+str(d)
  if not test('期限|逾時|等待重連|暫離|離線|到期|過期|逾期|續期|timeout|GAME_PAUSED|lastSeen|暫停|最後在線|受限|原收據|重播|停機|重送',v):continue
  if not test('30|到期|逾期|過期|重連|暫離|期限|離線|逾時|續期|timeout|GAME_PAUSED|停機|lastSeen|受限|[報確]認在線|暫停',t+p):continue
  print(str(i)+t[:19],end=';')
 print()
def pick(n,k,ids):
 print(n,k)
 for i,t,d in rows(read(n,k)):
  if i not in ids:continue
  def short(key,l):return d.get(key,'').replace('\n',' ')[-l:]
  print(i,short('前置條件',49),short('輸入',38),short('預期輸出',73),short('必須不變',38))
if __name__=='__main__':
 for a in sys.argv[2:]:
  n,*ids=a.split(':')
  for k in sys.argv[1].split(','):
   if ids:pick(n,k,list(map(int,ids)))
   else:compact(n,k)
