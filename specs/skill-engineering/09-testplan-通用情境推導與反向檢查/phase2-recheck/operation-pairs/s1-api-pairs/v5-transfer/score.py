from lab import *
def doc(n):
 s=q/'samples'/n;f=s/('draft.md' if n.isdigit() else 'plan.md')
 if not f.exists():return []
 return f.read_text().splitlines()
def cases(n):
 a=doc(n)
 inds=[i for i,l in enumerate(a) if re.match('^#{3,6} +',l)]
 if len(inds)<25:inds=[i for i,l in enumerate(a) if l.strip()]
 for i,j in zip(inds,inds[1:]+[len(a)]):
  yield i+1,' '.join(a[i:min(i+15,j)])
def brief(n):
 a=doc(n);print(n,len(a),end=' ')
 if not a:return
 for i,b in cases(n):
  t=b.strip('#| *').split(' - **')[0][:42]
  if not re.search('到期|逾期|暫離|離線|等待|暫停|逾時|續期|timeout|30s|30 秒|T30|\+30|恢復|未過期|期限|截止|resignation|重連|過期',b):continue
  if not re.search(r'^[A-Za-z0-9一二三四五六七八九十]',t) or re.search('^FR-|^NFR|^SC-|^US[123] ',t):continue
  if not re.search('play|落子|行棋|moves|正確手|下棋|期限|裁定|離房|離開|離席|認輸|送訊|聊天|發訊|訊息|送出|同步|返回|回來|sync|leave|發送|傳訊|續期|原席|當前|當手|棋手|命令|等待',t,re.I):continue
  print(str(i)+t[:14],end=' ')
 print()
def peek(arg):
 n,*ids=arg.split(',');a=doc(n);print(n,end=' ')
 for x in ids:
  i=int(x)
  if i<0:print(a[-i-1][:190],end=' / ');continue
  b=' '.join(l.split('**')[-1].strip('　： ') for l in a[i-1:i+11] if '預期輸出' in l or '必須不變' in l)
  print(i,(b or a[i-1])[:81],end=' / ')
 print()
def rank(n):
 a=doc(n)
 if not a:return
 print(n,len(a),end=' ')
 patterns=['timeout|逾時勝|逾時.*獲勝','in_progress|暫停|等待|未裁定|paused','認輸|resignation','送訊|發訊|訊息|聊天|傳訊|發送','lastSeen|時間.*(變為|更新|改為)|續期|更新.*時間|原席.*返回','HTTP|POST|B2']
 pool=list(cases(n))
 for m,p in enumerate(patterns):
  rows=[]
  for i,b in pool:
   b=b[:1400];t=b.strip('#| *').split(' - **')[0][:58]
   if re.match('FR-|NFR|^US[123] |SC-|^風險',t):continue
   def R(x,s=b):return int(bool(re.search(x,s,re.I)))
   if not R(p):continue
   move='落子|行棋|走棋|play\b|moves|下棋|當手|當前|棋手'
   act=[move,move,'離房|離開|離席|認輸|leave',p,'同步|sync|返回',move][m]
   if not R(act):continue
   score=3*R(act,t)+2*R(p,t)+R('到期|暫離|期限|逾期|30s|T30|\+30|30 秒|等待')+R('預期輸出')+R('原時間|不變|時間|lastSeen|續期')
   if m in (0,5):score+=3*R('在線|尚有資格|仍具資格|當前|當手',t)+2*R('timeout|逾時勝')-2*R('自己到期|到期者|逾期者|已到期',t)
   if m in (1,2,3):score+=3*R('暫離|暫停|未到期|仍有資格|仍具資格|離線|等待|尚可|未逾期|away',t)+2*R('in_progress|暫離|等待|暫停|尚可|未到期|未逾期|away|paused')
   if m==2:score+=R('到期|30 秒|30s|T30|\+30')*2
   if m==4:score+=2*R('更新|續期|最後在線|lastSeen',t)+2*R('29.999|更新為|更新到|更新至|續至|變成')-2*R('不續期|不可續|不更新|逾期者',t)
   if m==5:score+=4*R('HTTP|POST|B2|BE-',b[:140])
   if m in (0,1,2):score+=2*R('DB|Store|D2|資料層',b[:150])
   rows.append((score,-i))
  print('AMLFSH'[m]+','.join(str(-i) for _,i in sorted(rows,reverse=True)[:4]),end=' ')
 print('V',[(i+1) for i,l in enumerate(a) if re.search('Service.play|service.*store|store.*service|排程.*歸因',l,re.I)][:4])
if __name__=='__main__':
 for arg in sys.argv[1:]:
  if ',' in arg:peek(arg)
  elif arg.startswith('+'):brief(arg[1:])
  else:rank(arg)
