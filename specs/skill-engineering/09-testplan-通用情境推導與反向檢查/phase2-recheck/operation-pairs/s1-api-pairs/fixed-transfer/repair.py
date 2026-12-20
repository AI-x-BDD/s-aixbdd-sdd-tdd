from review import *
for n in sys.argv[1:]:
 code,t,s=source(n)
 print(n,t,end=' ')
 for k in ['T3','T4']:
  ss=body(n,k+'.md');ls=[]
  for x in rows(ss):
   d=str(x);pre=x.get('前置條件','')+x.get('輸入','');obs=x.get('觀測通道','');res=x.get('預期輸出','')+x.get('必須不變','')
   if not re.search('落子|moves|play\\(|行棋',x['title']+x.get('輸入','')) or not re.search('暫停|暫離|等待|未到期|GAME_PAUSED|續期|在線|離線',d):continue
   if not re.search('members|成員|席位',obs) or not re.search('在線|時戳|lastSeen|時間|原值',res):continue
   if re.search('GAME_PAUSED|暫停|仍可|暫離|被拒|拒絕|當前席|拒收|不續期|不更新',d) and not re.search('到期者|均到期|雙到期|錯誤手數|過期當前|在線對手|仍離線對手|對手在線|過期的當前|在線原席|到期原席|同到期',x['title']):
    ts=','.join(re.findall(r'(?<![\d.])(?:28\.5|29(?:\.\d+)?|30(?:\.\d+)?|31\.5)(?![\d.])',pre))
    ls.append(str(x['line'])+':'+ts[:19])
  print(k,' '.join(ls)[:92],end=' / ')
 print()
