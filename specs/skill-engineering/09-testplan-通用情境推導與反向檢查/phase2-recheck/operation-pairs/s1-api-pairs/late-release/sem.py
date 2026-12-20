from read_cases import *
for n in sys.argv[1:]:
 print(n,end=' ')
 for i,t,d in rows(read(n,'plan')):
  if re.search('停機|中斷|停止服務|跨.*期限|兩個期限|停服|離線.*重啟|重新啟動|到期.*重送|重送.*到期|原收據|重播|失去.*資格|受限|messages.*(空|\\[\\])|過期.*(訊息|傳訊|發訊)|到期.*(聊天|讀取|訊息)|重取|補判|停擺|跨過',t+str(d)):
   print(str(i)+t[:21],end=';')
 print()
