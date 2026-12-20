"""只計算實際觀測。不得以缺少事件代替零次。"""
import sys,json,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from controller import verify

def rows(p):
 return [json.loads(l) for l in p.read_text().splitlines()] if p.is_file() else []
def diff(a,b,p=''):
 if type(a)!=type(b): return [p]
 if isinstance(a,dict):
  return sum(([p+'/'+k] if k not in a or k not in b else diff(a[k],b[k],p+'/'+k) for k in sorted(set(a)|set(b))),[])
 if isinstance(a,list):
  if len(a)!=len(b):return [p+'/length']
  return sum((diff(x,y,p+'/'+str(i)) for i,(x,y) in enumerate(zip(a,b))),[])
 return [] if a==b else [p]
def observed(d):
 return dict(request=[x['body'] for x in rows(d/'fields')],
             host=[{k:v for k,v in x.items() if k not in ('ns','wall')} for x in rows(d/'host')],
             service=[{k:v for k,v in x.items() if k not in ('ns','wall','size','digest')} for x in rows(d/'receipts')])
def check(d):
 host=rows(d/'host')
 rx=rows(d/'receipts')
 tx=[l.split() for l in (d/'sender').read_text().splitlines()] if (d/'sender').exists() else []
 kinds=collections.Counter(x[-1] for x in tx)
 counts=collections.Counter(x['method'] for x in rx if 'method' in x)
 stops=[int(x[0]) for x in tx if x[-1]=='stop']
 post=[x[-1] for x in tx if stops and int(x[0])>stops[0]]
 expected={'GET':kinds['connect'],'create':kinds['flushed'],'POST':kinds['http']}
 return dict(chain=verify(d/'batch'),status=host[-1] if host else None,
    rx=counts,tx=kinds,stop=(d/'stop').read_text().strip() if (d/'stop').exists() else None,
    notice=(d/'notice').exists(),refusal=rows(d/'host_check'),
    equal_counts=bool(tx and counts and counts==collections.Counter({k:v for k,v in expected.items() if v})),
    post_stop=post if stops else None,
    before_notice=bool(stops and (d/'notice').exists() and stops[0]<=(d/'notice').stat().st_mtime_ns))
output={}
for name in sys.argv[1:]:
 data={d.name:check(d) for d in Path(name).iterdir() if d.is_dir()}
 for case in ['ws_ok','ws_tool']:
  d=Path(name)/case
  if d.exists():
   data[case]['diff']=diff(observed(Path('control')/case),observed(d))
 output[name]=data
print(json.dumps(output,indent=2))
