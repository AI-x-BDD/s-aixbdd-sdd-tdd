from lab import *
import collections
def cases(n,k='draft'):
 s=(q/'samples'/n/(k+'.md')).read_text().splitlines()
 heads=[i for i,l in enumerate(s) if re.match(r'^#{3,6} +',l)]
 if len(heads)<20:heads=[i for i,l in enumerate(s) if l.strip() and not l.startswith('#')]
 for i,j in zip(heads,heads[1:]+[len(s)]):yield i+1,' '.join(s[i:min(i+16,j)])
def short(n,k):
 print(n,end=' ')
 for i,b in cases(n,k):
  if len(b)>1400:b=b[:1300]
  if not re.search('認輸|resignation|逾時勝|timeout|到期|過期|等待重連|暫離|續期|不更新|不刷新|暫停|返回|離線|未逾期',b):continue
  t=b.strip('#| *').split(' - **')[0]
  if re.search('FR-|NFR-|^風險|^US[1-3] |^SC-|^\[',t[:7]):continue
  print(str(i)+':'+t[:18],end=' ')
 print()
if __name__=='__main__':
 for n in sys.argv[1:]:short(n,'plan' if n.startswith('B') else 'draft')
