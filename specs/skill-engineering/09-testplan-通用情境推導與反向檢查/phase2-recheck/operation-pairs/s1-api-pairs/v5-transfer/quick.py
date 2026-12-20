from score import *
for n in sys.argv[1:]:
 a=doc(n)
 if not a:continue
 print(n)
 for i,b in cases(n):
  if not re.search('timeout|resignation|in_progress|逾時勝|認輸|未裁定|暫離|仍等|無勝方|期限|逾期|過期|到期',b):continue
  t=a[i-1].strip('#| *')
  if re.match(r'^(?:FR-|NFR-|US[123] |SC-)',t):continue
  title=re.sub(r'^([A-Z0-9_-]+[ .·／]+)+','',t)
  if not re.search('play|落子|行棋|走棋|原手|手數|moves|離開|離房|離席|認輸|leave|送訊|訊息|發訊|傳訊|聊天|message|期限|命令|出棋',b[:200],re.I):continue
  if not re.search('timeout|resignation|in_progress|逾時勝|未裁定|暫離|等待|無勝方|逾期|過期|到期',b[:720]):continue
  if re.search('空白|覆寫|畫面|重送|空欄|碼位|排序|續局旅程|房外|重啟|同步|定時',title[:16]) and not re.search('落子|離房|發訊',title):continue
  if len(t)>65:continue
  print(str(i)+title[:11],end=' ')
 print()
