from prompts import *
from relation import extract
stages='RFDTK';maps=load('blind-keys.json');ss=q/'samples'
def joint(s):return '0' if '0' in s else '1' if set(s)=={'1'} else '?'
def original(i,n):
 return next(k for k,v in maps[i].items() if v==n)
def val(i,n):return load(stages[i]+'-lock.json')['scores'][original(i,n)][0]
def check(i):
 a=load(stages[i]+'-lock.json')
 assert a['samples']==stamp(ss) and a['hash']==sha((q/(stages[i]+'.json')).read_bytes())
def allscores(n):
 r,f,d,t,k=[val(i,n) for i in range(5)]
 e=r+joint(r)+joint(r+f)
 return e+d+t+joint(e+d+t),k
def stage(i):
 m=maps[i];letter=stages[i]
 for j in range(i):check(j)
 if i==5:return
def expose(i):
 stage(i);letter=stages[i];out=['代號\t案例\t同名對應\t變欄\t改名或拆案\t新增或替代\t欄位未解析\t未定位引用']
 for a,n in maps[i].items():
  o=ss/n;d=q/'blind'/a;d.mkdir(parents=True)
  for k in [['review'],['final'],['decision'],['decision','review'],['review','final']][i]:
   f=o/(k+'.md')
   if not f.exists():continue
   text=f.read_text().replace(extra,'[遮蔽]')
   put(d/f.name,text.encode())
   if i<2:audit(a,text,d,out)
  if i>=3:
   ev=load(o/'capture.json')['events'];ops=load(o/'operations.json')
   if i==3:
    end=next((j+1 for j,v in enumerate(ev) if v[1]=='review.md'),len(ev))
    ops=[e for e in ops if e[2]<end or ('review.md' in str(e[3].get('command','')) and 'final.md' not in str(e[3]) and e[2]==end)]
   dump(d/'ops.json',json.loads(json.dumps(ops,ensure_ascii=False).replace(extra,'[遮蔽]')))
   dump(d/'prior.json',[val(j,n) for j in ([0,2] if i==3 else [0,1,2,3])])
 if i<2:put(q/(letter+'-inventory.tsv'),('\n'.join(out)+'\n').encode())
def audit(a,text,d,out):
 def name(x):return x['title'].split(' ',2)[-1]
 def fields(x):return {k:v[1] for k,v in x['fields'].items()}
 def rows(xs):return [x for x in xs if x['title']!='#### Seams']
 orig=rows(load('original.json'));rs=rows(extract(text));ids=[x['title'].split()[1] for x in rs]
 changes=[];missing=[];mapping=[]
 for x in orig:
  hits=[y for y in rs if name(x)==name(y)]
  if not hits:missing.append(x['title'])
  for y in hits:
   X=fields(x);Y=fields(y)
   diff={f:[X.get(f),Y.get(f)] for f in sorted(X.keys()|Y.keys()) if X.get(f)!=Y.get(f)}
   if diff:changes.append([x['line'],y['line'],diff])
   mapping.append([x['title'],x['line'],y['title'],y['line'],list(diff)])
 added=[x for x in rs if name(x) not in {name(y) for y in orig}]
 failed=[x['line'] for x in rs if not all(fields(x).get(k) for k in ['類型','意圖','前置條件','輸入','觀測通道','預期輸出','必須不變','預期 Red','需求依據'])]
 unknown=sorted(set(re.findall(r'\b(?:BE|DB|FE)-\d+[a-zA-Z]?\b',text))-set(ids))
 common=[(j,l) for j,l in enumerate(text.splitlines(),1) if l.startswith(('|','##')) or re.search('Fixture|排程|定時|GET|時鐘',l)]
 dump(d/'audit.json',dict(rows=rs,mapping=mapping,changes=changes,unmatched=missing,added=added,common=common,unresolved=unknown,unparsed=failed,duplicates=len(ids)-len(set(ids))))
 out.append('\t'.join(map(str,[a,len(rs),len(mapping),len(changes),len(missing),len(added),failed,unknown])))
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='reveal':
  for j in range(5):check(j)
  for n,k in load('key.json').items():print(n,k,[original(i,n) for i in range(5)],allscores(n))
 else:
  i=stages.index(mode[-1]);stage(i)
  if mode.startswith('seal'):
   x=load(mode[-1]+'.json');assert sorted(x)==sorted(maps[i])
   assert all(len(v[0])==[6,6,2,1,4][i] and set(v[0])<=set('01?–GM') for v in x.values())
   dump(mode[-1]+'-lock.json',dict(utc=now(),scores=x,hash=sha((q/(mode[-1]+'.json')).read_bytes()),samples=stamp(ss)))
  else:expose(i)
