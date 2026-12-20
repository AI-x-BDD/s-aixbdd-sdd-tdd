from read_cases import *
for a in sys.argv[1:]:
 n,*ids=a.split(':');s=read(n,'plan')
 print(n)
 for i,t,d in rows(s):
  if str(i) in ids or not ids and re.search('發訊|訊息|messages|聊天',t+str(d)) and re.search('時間|續期|lastSeen|最後在線',str(d)) and not t.startswith('FE'):
   print(i,t[:14],d.get('前置條件','')[-47:],d.get('預期輸出','')[-70:],d.get('必須不變','')[-39:])
