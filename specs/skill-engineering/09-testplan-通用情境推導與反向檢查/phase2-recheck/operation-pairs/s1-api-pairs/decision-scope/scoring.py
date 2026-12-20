from prompts import *
from relation import extract
stage=sys.argv[1];ns=sorted(load('initial.json'));ss=q/'samples'
def seal(name):
 val=load(name+'.json');assert sorted(val)==ns
 dump(name+'-lock.json',dict(utc=now(),scores=val,hash=sha((q/(name+'.json')).read_bytes()),samples=stamp(ss)))
def check(name):
 v=load(name+'-lock.json');assert v['samples']==stamp(ss) and v['hash']==sha((q/(name+'.json')).read_bytes())
def copy(n,k):
 src=ss/n/(k+'.md')
 if not src.exists():return
 s=src.read_text().replace(extra,'[遮蔽]')
 put(q/'anonymous'/n/(k+'.md'),s.encode())
 if k=='decision':return
 a=extract(s);orig=load('original.json');diff=[]
 for x in orig:
  title=x['title'].split(' ',2)[-1]
  hits=[y for y in a if y['title'].split(' ',2)[-1]==title]
  diff.append([x['line'],title,[[y['line'],[f for f in set(x['fields'])|set(y['fields']) if x['fields'].get(f,[0,''])[1]!=y['fields'].get(f,[0,''])[1]]] for y in hits]])
 dump('anonymous/'+n+'/'+k+'.json',dict(rows=a,delta=diff,headers=len(re.findall('^#### ',s,re.M)),unmatched=[y['line'] for y in a if y['title'].split(' ',2)[-1] not in [x[1] for x in diff]]))
if stage=='products':
 for n in ns:
  for k in ['review','final']:copy(n,k)
elif stage=='seal-products':seal('products')
else:
 check('products')
 if stage=='decisions':
  for n in ns:copy(n,'decision')
 elif stage=='seal-decisions':seal('decisions')
 else:
  check('decisions')
  if stage=='trace':
   for n in ns:put(q/'anonymous'/n/'ops.json',(ss/n/'operations.json').read_text().replace(extra,'[遮蔽]').encode())
  elif stage=='seal-history':seal('history')
  elif stage=='reveal':
   check('history');print(load('key.json'))
