from read_cases import *
def content(n,k):
 o=q/'samples'/n
 if (n,k) in [('15','draft'),('18','checked')]:
  return (o/'observed'/load(o/'paths.json')[k+'.md'][-1][1]).read_text()
 return read(n,k)
if __name__=='__main__':
 for n in sys.argv[1:]:
  for k in ['draft','review','checked']:
   t=content(n,k)
   print(n,k,len(list(rows(t))),end=' ')
   for i,name,d in rows(t):
    if re.search('暫離|待續|離線|暫停|離房|認輸|到期|發訊|聊天|續期|離開|逾時|返回|截止',name) and not re.search('到期者|已到期|逾期|逾時原|重啟|終局|在線者|雙到期|雙方到期|進入|等候房|畫面|FE-|同步|純文字|訊息長|顯示|聊天輸入|到期.*在線',name):
     print(str(i)+name.split(' ',1)[-1][:10],end=' ')
   print()
