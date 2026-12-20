from inspect_docs import *
for arg in sys.argv[1:]:
 n,*ids=arg.split(',');s=q/'samples'/n;f=s/('outside.md' if (s/'outside.md').exists() else 'plan.md' if n.startswith('B') else 'draft.md')
 if not f.exists():continue
 print(n,end=' ')
 a=f.read_text().splitlines()
 for ii in ids:
  i=int(ii);lines=a[i-1:i+11]
  b=' '.join(l.split('**')[-1].strip('　： ') for l in lines if '預期輸出' in l or '必須不變' in l)
  print(ii,(b or lines[0])[:72],end=' / ')
 print()
 if not ids:
  for i,b in cases(n,'plan' if n.startswith('B') else 'draft'):
   t=b.strip('#| *').split(' - **')[0][:35]
   if re.search('到期|逾時|暫離|期限|截止|續期|等待|離線|30 秒|30s|T30|\+30|逾期|未過期',b) and re.search('發訊|傳訊|聊天|送訊|訊息|發送|送出|落子|行棋|C57|C65|C85|離房|離開|認輸|棋手|原席返回',t):print(str(i)+t[:12],end=' ')
  print()
 print('cmp',[(i+1) for i,l in enumerate(a) if re.search('service|候選入口|替代.*(play|落子)|較小邊界',l,re.I)][:4],'sel',[(i+1) for i,l in enumerate((s/'selected.md').read_text().splitlines()) if re.search('C4[135]|C57|C65|C56|C62|C53|C59|C36|C42',l)][:10] if (s/'selected.md').exists() else [])
