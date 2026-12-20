from extract_review import *
import difflib
def fields(row):return {k:v[1] for k,v in row['fields'].items()}
def title(row):return re.sub(r'^#### \S+ ','',row['title'])
def compare(n):
 b=extract((q/'feeds'/n).read_text());r=extract(get(n,'revised.md'))
 if not r:return
 a={title(x):x for x in r}
 rows=[]
 for x in b:
  y=a.get(title(x))
  if not y:
   print(n,'改名',x['title'],difflib.get_close_matches(title(x),list(a),1));continue
  u=fields(x);v=fields(y)
  changes={}
  for k in ['前置條件','輸入','觀測通道','預期輸出','必須不變']:
   l=u.get(k,'');h=v.get(k,'')
   if l not in h:
    lost=''.join(l[i:j] for op,i,j,_,_ in difflib.SequenceMatcher(None,l,h,autojunk=False).get_opcodes() if op in ('replace','delete'))
    if lost:changes[k]=[l,h,lost]
  if changes:rows.append([x['title'],x['line'],y['line'],changes])
 print(n,len(rows),'明顯縮短',[(x[0].split()[1],k[:2]) for x in rows for k,(l,h,_) in x[3].items() if len(h)<len(l)*.63 and k in ('必須不變','預期輸出','輸入')][:15])
 f=q/'deltas'/(n+'.json')
 if not f.exists():put(f,json.dumps(rows,ensure_ascii=False,indent=1).encode())
for n in sys.argv[1:]:compare(n)
