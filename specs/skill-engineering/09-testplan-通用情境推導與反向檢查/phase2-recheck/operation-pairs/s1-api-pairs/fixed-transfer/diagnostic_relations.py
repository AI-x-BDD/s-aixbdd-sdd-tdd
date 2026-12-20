from offline import *
from lab import *
# 通用欄位與參數列擷取
def tuples(text):
 return [[float(v) for v in m] for m in re.findall(r'[（(]\s*(\d+(?:\.\d+)?)\s*[,、，]\s*(\d+(?:\.\d+)?)\s*[,、，]\s*(\d+(?:\.\d+)?)\s*[)）]',text)]
def extract_records(text):
 return [dict(line=x['line'],data=tuples(x['fields'].get('前置條件','')),times=x['times'],head=x['heading']) for x in parse(text)]
# 外部核對使用已驗證角色定義，通用比對器只有欄位比對
def verify():
 out={};req=[dict(peer=p,actor='away',action='valid-move',read='members',time='unchanged') for p in ['expired','away']]
 for name,z in load('checks.json')['checks'].items():
  txt=(q/'materials'/name[0]/(name[1:]+'.md')).read_text()
  x=next(y for y in extract_records(txt) if y['line']==z['line'])
  assert x['data']==[c['times'] for c in z['cases']]
  normalized=[dict(actor=c['actor'],peer=c['peer'],action='valid-move',read='members',time='unchanged') for c in z['cases']]
  a=run(txt,req,normalized,True)
  assert a['normalized']==['符合','符合' if name.endswith('1') else '缺口']
  out[name]=[x,a['raw'],a['normalized']]
 for n in sorted(load('initial.json')):
  if not n.isdigit():continue
  for tag in ['T3','T4']:
   text=(q/'samples'/n/(tag+'.md')).read_text()
   fields=parse(text)
   out[n+tag]=dict(count=len(fields),raw=compare(req,[x['fields'] for x in fields],False),candidates=[z for z in extract_records(text) if z['data'] or re.search('落子|行棋|move ',z['head'])])
 return out
a=verify();b=verify();assert a==b
dump('offline-results.json',dict(repeat=[sha(json.dumps(x).encode()) for x in [a,b]],results=a))
for t in ['T3','T4']:
 print(t,[n for n in a if n.endswith(t) and any(x['data'] for x in a[n]['candidates'])])
