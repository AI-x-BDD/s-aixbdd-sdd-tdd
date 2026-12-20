from lab import *
for arg in sys.argv[1:]:
 n,*nums=arg.split(',');f=q/'samples'/n/'draft.md';s=f.read_text().splitlines();print(n)
 if not nums:
  for i,l in enumerate(s):
   if re.match('^#+ ',l) and re.search('到期|暫離|逾時|續期|期限|返回|離線|超時|重連|離房|認輸|發訊|送訊',l):print(str(i+1)+l.strip('# ')[:24],end=' ')
  print();continue
 for i,v in enumerate(nums):
  a=int(v)-1;print(v,end=' ')
  for line in s[a+1:a+14]:
   if line.startswith('#'):break
   if re.search('預期輸出|必須不變|預期結果|^[-*] .*輸入|前置條件|觀測通道',line) and (i==0 or '預期輸出' in line or '必須不變' in line and i==4):print(line.split('：',1)[-1][:105],end=' ')
  print()
