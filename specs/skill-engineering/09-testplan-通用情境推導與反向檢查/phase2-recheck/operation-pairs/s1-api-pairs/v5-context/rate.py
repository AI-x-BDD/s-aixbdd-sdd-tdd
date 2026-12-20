from lab import *
def points(n):
 s=q/'samples'/n;f=s/('plan.md' if n.startswith('B') else 'draft.md')
 if not f.exists():return
 a=f.read_text().splitlines()
 heads=[i for i,l in enumerate(a) if re.match('^#{3,6} +',l)]
 if len(heads)<20:heads=[i for i,l in enumerate(a) if l.strip()]
 print(n,len(a))
 for i,j in zip(heads,heads[1:]+[len(a)]):
  b=' '.join(a[i:min(i+14,j)]);t=a[i].strip('#| *')
  if not re.search('逾期|暫離|離線|等待|暫停|到期|逾時|續期|timeout|30s|30 秒|T30|\+30|恢復|未過期',b):continue
  if not re.search(r'^[A-Za-z0-9一二三四五六七八九十]',t) or re.search('^FR-|^NFR|^SC-|^US[123] ',t):continue
  if not re.search('play|落子|行棋|moves|正確手|下棋|期限|裁定|離房|離開|認輸|送訊|聊天|發訊|訊息|送出|同步|返回|回來|sync|leave|發送|傳訊|續期|原席|當前|當手|棋手|命令',t[:45],re.I):continue
  print(str(i+1)+t[:14],end=' ')
 print()
 print('cmp',[(i+1) for i,l in enumerate(a) if re.search('service|候選入口|替代.*(play|落子)|較小邊界',l,re.I)][:4])
 if (s/'selected.md').is_file():
  print('sel',end=' ')
  for i,l in enumerate((s/'selected.md').read_text().splitlines()):
   if re.search('C60|C53|C59|C54|C36|C42|C35|C39|C52|C56|C58|C48|C45|C37|C43|C47|C65',l) and re.search('落子|行棋|離開|離房|認輸|暫離|合法手|送棋|當前|C60|C59|C65',l):print(str(i+1)+l[:11],end=' ')
  print()
for n in sys.argv[1:]:points(n)
