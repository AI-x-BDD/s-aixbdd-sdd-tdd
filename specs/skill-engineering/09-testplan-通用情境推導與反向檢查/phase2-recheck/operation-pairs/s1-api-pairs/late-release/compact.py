from read_cases import *
def report(n,k):
 s=read(n,k)
 def m(p,v):return re.search(p,v,re.I)
 flag=[]
 for i,t,d in rows(s):
  a=d.get('前置條件','');b=d.get('輸入','');c=d.get('預期輸出','');e=d.get('必須不變','')
  z=a+b+c+e;u=t+z
  if not m('到期|逾期|逾時|期限|重播|續期|重連|暫離|暫停|等待|最後在線|lastSeen|timeout|30|canAct|messages|GAME_PAUSED|離線|重取|報到',u):continue
  if m('^(FE|AJ|J[0-9])',t):continue
  f=''
  if m('play[（(]|落子|下棋|行棋|棋步|moves|送手',t+b) and m('到期|逾期|逾時|期限|暫離|暫停|timeout|GAME_PAUSED|等待|30',u):f+='M'
  if m('離開|離房|認輸|leave|離席',t+b) and m('認輸|resignation',c+t):f+='L'
  if m('訊息|聊天|發訊|傳訊|messages|送訊',t+b) and m('時間|續期|lastSeen|最後在線|在線不變',c+e):f+='F'
  if m('同步|sync|返回|續局',t+b) and m('更新|續期|lastSeen|時間|在線',c) and not m('只讀|不續期|不能|禁止',t):f+='S'
  if m('停機|延後|補算|補判|跨兩|歷史|晚評估|中斷|停服|補存|延遲評估|恢復評估|重啟.*(逾時|期限)|[56789][0-9] 秒',t+z):f+='D'
  if m('重播|原收據|重送|重取|expired|到期|逾期|過期',t) and m('收據|重播|重取|messages|訊息|聊天|canAct',c+t+e):f+='R'
  if f:flag.append(str(i)+f+t.split(' ',1)[-1][:10])
 print(n,k,' '.join(flag))
if __name__=='__main__':
 for n in sys.argv[2:]:
  for k in sys.argv[1].split(','):report(n,k)
