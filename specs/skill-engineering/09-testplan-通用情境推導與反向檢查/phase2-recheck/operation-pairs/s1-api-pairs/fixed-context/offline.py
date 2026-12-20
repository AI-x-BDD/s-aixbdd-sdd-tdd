"""通用欄位與時間擷取。不推斷時點角色、跨列關係或缺項。"""
from relation import extract,compare
import re,json
def parse(s):
 out=[]
 for item in extract(s):
  vals={k:v[1] for k,v in item['fields'].items()}
  markers={}
  for key,v in vals.items():
   hits=re.findall(r'(?<![A-Za-z0-9])T0?(?:\+([0-9]+(?:\.[0-9]+)?))?(?![A-Za-z0-9])',v)
   if hits:markers[key]=[float(x or 0) for x in hits]
  out.append(dict(line=item['line'],heading=item['title'],fields=vals,times=markers))
 return out
def run(s,requirements,normalized,closed):
 items=parse(s)
 return dict(records=items,raw=compare(requirements,[x['fields'] for x in items],False),normalized=compare(requirements,normalized,closed))
