from inspect_cases import *
ids=[f.parent.name for f in sorted(q.glob('samples/*/plan.md'))]
def short(n,k,cond):
 hits=[]
 for id,line,t in cases(n,k):
  if not cond(id,t):continue
  hits.append(id+':'+t.splitlines()[0].split(id)[-1].strip()[:22])
 return hits
move=r'落子|play\b|下棋|下子|行棋|送棋|/moves|投子'
leave=r'離開|離房|認輸|leave|離席|離座'
msg=r'發訊|傳訊|傳送|送訊|聊天|訊息|message'
late=r'30|到期|逾時|過期|期限|timeout|屆期|失效|時限'
away=r'暫離|離線|暫停|未在線|等待|未回|未返回|未報到|away|剩餘|仍有期限|尚有期限|尚可|不在線|可返回|未續|未回來|維持原|paused'
timev=r'確認在線|報到|最後在線|last.?seen|在線時間|續期|刷新|更新在線|上線時間|最後確認|在線時刻|心跳|回報|重設|延長'
def has(p,t):return bool(re.search(p,t,re.I))
def unique(k,cond,ns=ids):
 memo={}
 for n in ns:
  if not (q/'samples'/n/(k+'.md')).exists():continue
  matches=' '.join(short(n,k,cond))
  if matches in memo:print(n,'=',memo[matches]);continue
  memo[matches]=n;print(n,matches)
def lines(n,k,ids,pattern='.*',limit=160):
 for id,line,t in cases(n,k):
  if id not in ids:continue
  print(n,k,id,line,' '.join(l.replace('**','')[:limit] for l in t.splitlines() if has(pattern,l)))
