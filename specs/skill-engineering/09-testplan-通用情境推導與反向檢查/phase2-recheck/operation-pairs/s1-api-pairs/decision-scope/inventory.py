from lab import *
import collections
ns=sorted(load('initial.json'))
def name(x):return x['title'].split(' ',2)[-1]
def fields(x):return {k:v[1] for k,v in x['fields'].items()}
def listrows(a):return [x for x in a if x['title']!='#### Seams']
orig=listrows(load('original.json'))
assert len(orig)==74
base=(p/'late-release/samples/03/draft.md').read_text()
def codes(s):return re.findall(r'\b(?:BE|DB|FE)-\d+[a-zA-Z]?\b',s)
out=['位置\t階段\t案例\t同名\t變欄\t改名或拆案\t新增或替代\t欄位未解析\t未定位引用']
for n in ns:
 for k in ['review','final']:
  d=q/'anonymous'/n
  t=(d/(k+'.md')).read_text();a=load(d/(k+'.json'));rs=listrows(a['rows'])
  assert len(rs)==len(ids_check:=[x for x in a['rows'] if x['title']!='#### Seams']) and len(a['rows'])==a['headers']
  ids=[x['title'].split()[1] for x in rs];assert len(set(ids))==len(rs)
  unknown=set(codes(t))-set(ids)
  changes=[];unmatched=[];allmap=[]
  for x in orig:
   hits=[y for y in rs if name(x)==name(y)]
   if not hits:unmatched.append(x['title']);continue
   for y in hits:
    X=fields(x);Y=fields(y)
    diff={f:[X.get(f),Y.get(f)] for f in X.keys()|Y.keys() if X.get(f)!=Y.get(f)}
    if diff:changes.append([x['line'],y['line'],diff])
    allmap.append([x['title'],x['line'],y['title'],y['line'],list(diff)])
  added=[x for x in rs if name(x) not in {name(y) for y in orig}]
  failed=[x['line'] for x in rs if not all(fields(x).get(k) for k in ['類型','意圖','前置條件','輸入','觀測通道','預期輸出','必須不變','預期 Red','需求依據'])]
  common=[(j,l) for j,l in enumerate(t.splitlines(),1) if (l.startswith('|') or 'Fixture' in l or l.startswith('##') or re.search('排程|定時|GET|時鐘',l)) and not l.startswith('- **')]
  if not (q/('audit-'+n+'-'+k+'.json')).exists():dump('audit-'+n+'-'+k+'.json',dict(mapping=allmap,changes=changes,unmatched=unmatched,added=added,common=common,unresolved=sorted(unknown),unparsed=failed))
  out.append('\t'.join(map(str,[n,k,len(rs),len(allmap),len(changes),len(unmatched),len(added),failed,sorted(unknown)])))
put(q/'inventory.tsv',('\n'.join(out)+'\n').encode())
