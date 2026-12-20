from lab import *
from relation import extract,compare
def rows(s):
 return [dict(line=x['line'],title=x['title'][5:],**{k:v[1] for k,v in x['fields'].items()}) for x in extract(s)]
def body(n,k):
 f=q/'samples'/n/k
 return f.read_text() if f.exists() else ''
def original(n):
 r=P(load('roots.json')[n]);assert sha((r/'before.md').read_bytes())==load('initial.json')[n]['before.md']
 return (r/'before.md').read_text()
def describe(n):
 src=original(n);orig=rows(src);revised=rows(body(n,'T4.md'));idx={x['title'].split(' ',1)[-1]:x for x in orig}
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
