from read_cases import *
for arg in sys.argv[1:]:
 n,*ids=arg.split(':');s=read(n,'plan')
 print(n)
 for i,t,d in rows(s):
  if str(i) in ids:
   print(i,' '.join(d.get(k,'').replace('\n',' ')[:a] for k,a in [('前置條件',100),('輸入',65),('觀測通道',52),('預期輸出',127),('必須不變',60)]))
  elif not ids and re.search('訊息|聊天|發訊',t) and re.search('時間|lastSeen|續期|最後在線',str(d)):print(i,t[:16],end=';')
 print()
