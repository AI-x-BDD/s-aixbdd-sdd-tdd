from lab import *
from prompts import *
import os
class Watch:
 def __init__(self,r,o,initial):
  self.r=r;self.o=o;self.initial=initial;self.snap={};self.events=[];self.seq=[];self.tools=[];self.sent=[]
 def verify(self):
  assert all(not (self.r/k).is_symlink() and sha((self.r/k).read_bytes())==h for k,h in self.initial.items())
 def scan(self):
  r=self.r;delta=[]
  for f in sorted(r.iterdir()):
   if f.name in self.initial or f.is_dir() or f.is_symlink() or f.name in ['next6.md','next7.md']:continue
   try:
    if not f.is_file():continue
    st=f.stat();b=f.read_bytes()
   except FileNotFoundError:continue
   h=sha(b)
   if self.snap.get(f.name)==h:continue
   self.snap[f.name]=h
   if not (self.o/'objects'/h).exists():put(self.o/'objects'/h,b)
   e=[now(),f.name,h,len(b),st.st_mtime_ns];self.events.append(e);delta.append(e)
   with (self.o/'events.tsv').open('a') as a:print(*e,sep='\t',file=a)
  for t,k,h,l,m in delta:
   if k not in ['decision.md','review.md','final.md','gate.md'] or not l:continue
   if (self.o/k).exists():continue
   b=(self.o/'objects'/h).read_bytes()
   if not b.strip():continue
   put(self.o/k,b);assert sha((self.o/k).read_bytes())==h
   self.seq.append(k)
   if k[:-3] not in later or 'gate.md' in self.seq:continue
   self.verify()
   nxt='next6.md' if k=='decision.md' else 'next7.md'
   data=later[k[:-3]].encode();assert not (r/nxt).exists()
   x=r/'.release';put(x,data);x.rename(r/nxt)
   self.sent.append([now(),k,h,nxt,sha(data),(r/nxt).stat().st_mtime_ns])
   dump(self.o/(nxt+'.json'),self.sent[-1])
 def tool(self,x):
  typ=x.get('type','');item=x.get('item',{})
  if typ not in ['item.started','item.completed','item.updated']:return
  k=item.get('type')
  if k in ['command_execution','file_change','dynamic_tool_call','mcp_tool_call']:
   a={f:item[f] for f in ['id','type','status','command','exit_code','changes','tool','arguments','success'] if f in item}
   if 'aggregated_output' in item:a['output_hash']=sha(item['aggregated_output'].encode())
   self.tools.append([now(),typ,len(self.events),a])
  if k=='agent_message' and typ=='item.completed':
   self.tools.append([now(),typ,len(self.events),dict(type=k,text=item.get('text',''))])
 def close(self):
  self.scan();self.verify()
  for _,_,_,name,h,_ in self.sent:assert sha((self.r/name).read_bytes())==h
  dump(self.o/'operations.json',self.tools)
  dump(self.o/'capture.json',dict(events=self.events,seq=self.seq,releases=self.sent))
def transfer(src,r,expected):
 b=src.read_bytes();assert b.strip() and sha(b)==expected
 put(r/'decision.md',b)
 assert sha((r/'decision.md').read_bytes())==expected
