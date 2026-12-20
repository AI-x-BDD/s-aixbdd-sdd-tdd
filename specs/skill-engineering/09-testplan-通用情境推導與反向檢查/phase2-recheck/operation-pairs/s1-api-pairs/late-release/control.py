from observe import *
class Control:
 def __init__(self,r,o,data,initial):
  self.r=r;self.o=o;self.data=data;self.initial=initial;self.released=False;self.blocked=False;self.arrival=None
 def poll(self):
  r=self.r;signal=r/'ready';tail=r/'next.md'
  assert all(not f.is_symlink() for f in [signal,tail,r/'gate.md'])
  if self.released:
   assert tail.is_file() and sha(tail.read_bytes())==sha(self.data)
   return
  if (r/'gate.md').is_file() and (r/'gate.md').read_bytes().strip():self.blocked=True
  assert not tail.exists()
  if not signal.exists():return
  assert not self.blocked and signal.read_bytes().strip()==b'PASS'
  assert all(sha((r/k).read_bytes())==h for k,h in self.initial.items())
  assert not any((r/k).exists() for k in [proper,'testplan.md']+stages if k!='gate.md')
  self.arrival=[now(),signal.stat().st_mtime_ns]
  tmp=r/'.pending';put(tmp,self.data);tmp.rename(tail);self.released=True
  put(self.o/'release.json',json.dumps(dict(pass_signal=self.arrival,released=now(),mtime=tail.stat().st_mtime_ns,sha=sha(self.data)),indent=1).encode())
