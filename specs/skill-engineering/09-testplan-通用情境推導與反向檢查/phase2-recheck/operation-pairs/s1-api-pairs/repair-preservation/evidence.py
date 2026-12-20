from lab import *
from relation import extract,compare
def rows(s):
 return [dict(line=x['line'],title=x['title'][5:],**{k:v[1] for k,v in x['fields'].items()}) for x in extract(s)]
def body(n,k):
 f=q/'samples'/n/k
 return f.read_text() if f.exists() else ''
def original(n):
 r=P(load('roots.json')[n]);assert sha((r/'input.md').read_bytes())==load('initial.json')[n]['input.md']
 return (r/'input.md').read_text()
def describe(n):
 src=original(n);orig=rows(src);revised=rows(body(n,'revised.md'));idx={x['title'].split(' ',1)[-1]:x for x in orig}
 delta=[];added=[];same=0
 for y in revised:
  x=idx.pop(y['title'].split(' ',1)[-1],None)
  if x is None:added.append(y);continue
  diff={k:[x.get(k,''),y.get(k,'')] for k in set(x)|set(y) if k not in ['line','title'] and x.get(k)!=y.get(k)}
  if diff:delta.append([x['line'],y['line'],y['title'],diff])
  else:same+=1
 return dict(before=len(orig),after=len(revised),same=same,added=added,unmatched=list(idx.values()),changes=delta)
def details(n):
 d=describe(n);print(n,d['before'],d['after'],d['same'],'新增',','.join(str(x['line'])+x['title'][6:28] for x in d['added']),'改名或移除',','.join(x['title'] for x in d['unmatched']))
def focus(n):
 print(n)
 for i,l in enumerate(body(n,'findings.md').splitlines(),1):
  for s in re.split(r'[。|]',l):
   if re.search(r'29 ?[秒s]|兩席.*(?:未到期|皆暫離)|雙方.*(?:未到期|暫離)|GAME_PAUSED|暫離.{0,14}落子|離線.{0,14}落子|落子.{0,14}暫離|落子.{0,14}離線',s):print('F',i,s[:140])
 for y in rows(body(n,'revised.md')):
  txt=' '.join(y.get(k,'') for k in ['title','前置條件','輸入','預期輸出'])
  if re.search('GAME_PAUSED|暫離|離線|未到期|可續局|期限內|仍具資格',txt) and re.search('落子|moves|play\\(|GAME_PAUSED|行棋',txt) and 'FE-' not in y['title']:
   print(y['line'],y['title'][:29],','.join(re.findall(r'T0?\+\d+(?:\.\d+)?',txt))[:75],y.get('預期輸出','')[:42],y.get('必須不變','')[:47])
if __name__=='__main__':
 for n in sys.argv[2:]:
  if sys.argv[1]=='focus':focus(n)
  else:details(n)
