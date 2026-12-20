from lab import *
import os
sets=[['T1','T2','T3','T4'],['first','second']]
class Watch:
 def __init__(self,r,out):
  self.r=r;self.out=out;self.events=[];self.seen={};self.seq=sets[int((r/'after.md').exists())]
 def scan(self):
  for k in self.seq+['gate']:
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
   if k=='first':
    assert sha(dst.read_bytes())==h
    put(self.r/'next.tmp',(q/'follow.md').read_bytes());(self.r/'next.tmp').rename(self.r/'next.md')
    dump(self.out/'release.json',[now(),h,(self.r/'next.md').stat().st_mtime_ns])
 def close(self):
  self.scan();dump(self.out/'capture.json',self.events)
