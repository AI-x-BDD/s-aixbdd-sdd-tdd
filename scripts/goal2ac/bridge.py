"""只核對控制器交付的本機許可。網路收件另由服務記錄。"""
import os,fcntl,json
from controller import Batch
from contextlib import contextmanager

@contextmanager
def guard(d):
 with (d/'lock').open('r+') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  yield

class Permits:
 errors=frozenset(['transport','deadline','exit','protocol'])
 def __init__(self,d,http):
  self.d=d
  self.http=http
  self.sent=[]
 def enter(self,event):
  i,kind,turn=event
  with guard(self.d):
   if (self.d/'stop').exists(): return 'transport'
   name={'handshake':'connect','warmup':'disabled','inference':'follow' if turn==2 else ('http' if self.http else 'write')}[kind]
   with (self.d/f'{i+1}.{name}').open('x') as f:
    json.dump(event,f)
    f.flush()
    os.fsync(f.fileno())
   self.sent.append(event)
 def receipts(self):
  return [tuple(json.loads(p.read_text())) for p in sorted(
   (p for p in self.d.glob('1.*') if p.suffix in ('.connect','.disabled','.write','.http','.follow')),
   key=lambda p: ['.connect','.disabled','.write','.http','.follow'].index(p.suffix))]
 def fragment(self,event): return None

def start(d,case,http):
 plan=dict(size=2,tools=['synthetic_probe'] if case in ('ws_tool','ws_failtool') else [],fault=case,http=http)
 (d/'plan').write_text(json.dumps(plan))
 batch=Batch(d/'batch',plan,Permits(d,http))
 def notify():
  with guard(d):
   if not (d/'stop').exists():
    with (d/'stop').open('x') as f:
     f.write(batch.first)
     f.flush()
     os.fsync(f.fileno())
  (d/'notice').touch(exist_ok=False)
 batch.notify=notify
 if not batch.dispatch(0) or not batch.send(batch.ticket(0)): raise RuntimeError('dispatch')
 return batch
