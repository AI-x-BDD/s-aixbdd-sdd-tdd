from lab import *
import os
seq=['T1','T2','T3','T4']
class Watch:
 def __init__(self,r,out):
  self.r=r;self.out=out;self.events=[];self.seen={};self.releases=[]
 def scan(self):
  for i,k in enumerate(seq+['gate']):
   f=self.r/(k+'.md')
   if not f.is_file() or f.is_symlink():continue
   b=f.read_bytes();h=sha(b)
   if not b.strip() or self.seen.get(k)==h:continue
   self.seen[k]=h;self.events.append([now(),k,h,len(b),f.stat().st_mtime_ns])
   with (self.out/'events.tsv').open('a') as g:print(*self.events[-1],sep='\t',file=g)
   dst=self.out/f.name
   if dst.exists():
    if not (self.out/h).exists():put(self.out/h,b)
    continue
   put(dst,b)
   assert sha(dst.read_bytes())==h
   if i<3:
    name=load('key.json')[self.out.name][2] if i==0 and self.out.parent.name=='samples' else 'A0' if i==0 else 'step'+str(i+2)
    doc=(q/'prompts'/(name+'.md')).read_bytes();nxt=self.r/('next%d.md'%(i+2))
    put(self.r/'tmpnext',doc);(self.r/'tmpnext').rename(nxt)
    self.releases.append([now(),k,h,nxt.stat().st_mtime_ns,sha(doc)])
    dump(self.out/(k+'.release.json'),self.releases[-1])
 def close(self):
  self.scan();dump(self.out/'capture.json',self.events)
