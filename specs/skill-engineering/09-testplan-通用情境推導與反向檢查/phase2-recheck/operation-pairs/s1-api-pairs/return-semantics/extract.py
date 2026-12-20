from setup import *
import re,sys
for n in sys.argv[1:]:
 f=q/(n+'-full.md')
 if not f.exists():
  print(n,(q/(n+'-gate.md')).read_text()[:200]);continue
 print('===== '+n)
 a=f.read_text().splitlines();current=''
 for i,l in enumerate(a,1):
  if l.startswith('#### '):current=l[5:]
  if l.startswith(('## ','### ')):current=''
  if not current and re.search('返回|不續期|不更新|確認在線|僅同步|只有同步|不視為|未決|回返|非同步操作',l) and not l.startswith('| FR'):print(i,l[:160])
  if l.startswith('#### ') and re.search('到期|逾時|暫離|過期|更新在線|續期|返回|不延|重連|確認在線|刷新|暫停|在線|期滿|期限|離線|心跳',l):print(i,current)
