from read_cases import *
for n in sys.argv[1:]:
 for k in ['draft','review','checked']:
  s=read(n,k);out=[]
  for i,t,d in rows(s):
   a=d.get('前置條件','');b=d.get('輸入','');c=d.get('預期輸出','');e=d.get('必須不變','')
   z=t+' '+a+' '+b;h=c+' '+e
   if re.search('落子|行棋|play|move|棋步|當手|當前',t+b) and re.search('等待|in_progress|無勝方|未終局|暫停|GAME_PAUSED|沒有終局',c) and not re.search('重播|重送',t):out.append(str(i)+'M'+t.split(' ',1)[-1][:8])
   if re.search('離開|leave|離房|認輸',t+b) and re.search('認輸|resignation',c):out.append(str(i)+'L')
   if re.search('發訊|訊息|傳訊|聊天|messages|發言|送訊|chat',t+b) and re.search('不續期|最後在線|lastSeen|更新|時間|不延長|續期',h) and not re.search('重播|重送',t):out.append(str(i)+'F')
   if re.search('同步|sync|返回|續局',t+b) and re.search('lastSeen|續期|更新|在線時間',c) and not re.search('到期者|已到期|離開|過期|重播',t):out.append(str(i)+'S')
  print(n,k,len(list(rows(s))),' '.join(out)[:140])
