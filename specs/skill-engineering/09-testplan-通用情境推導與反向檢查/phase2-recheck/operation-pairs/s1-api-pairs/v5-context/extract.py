from inspect_docs import *
def extract(n):
 k='plan' if n.startswith('B') else 'draft'
 f=q/'samples'/n/(k+'.md')
 if not f.exists():return
 print(n)
 for i,b in cases(n,k):
  if re.search('(^FR-|^NFR-|需求涵蓋|案例編號|SC-00|^\| FR-|^\| US[1-3]-|^\| C[0-9])',b[:40]):continue
  b=b[:1150]
  if not re.search('到期|逾期|過期|續期|暫離|暫停|timeout|逾時|離線|返回|30 秒|30s|T30|\+30',b):continue
  if not re.search('落子|拒絕|行棋|離開|離房|認輸|送訊|聊天|訊息|發訊|同步|play|leave|sync|moves|messages|返回|續期|棋步',b[:270],re.I):continue
  if len(b)<40:continue
  print(str(i)+b.strip('#| *').split(' - **')[0][:15],end=' ')
 print()
for n in sys.argv[1:]:extract(n)
