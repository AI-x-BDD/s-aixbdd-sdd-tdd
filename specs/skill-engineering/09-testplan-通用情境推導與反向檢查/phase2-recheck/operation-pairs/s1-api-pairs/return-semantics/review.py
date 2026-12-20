from setup import *
import re,sys
for n in sys.argv[1:]:
 print('---',n)
 last=set()
 for l in (q/'events.tsv').read_text().splitlines():
  t,i,k,h,size=l.split()
  if i!=n or k!='plan' or not int(size):continue
  a=(q/'observed'/i/k/(h+'.md')).read_text()
  print(t[11:19],h[:6],size,len(re.findall(r'^#### ',a,re.M)),a.strip().splitlines()[-1][:14])
  items=re.split(r'(?=^#### )',a,flags=re.M)
  for c in items[1:]:
   c=c.split('\n## ')[0].split('\n### ')[0]
   if re.search('落子|下棋|棋步|play\\b|moves',c) and re.search('30[. 秒s]|逾時|到期|失效|timeout|過期',c) and c not in last:
    last.add(c);print(c[:95].splitlines()[0])
