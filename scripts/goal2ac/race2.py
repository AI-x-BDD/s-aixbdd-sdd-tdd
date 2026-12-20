import subprocess as sp,os,sys,json
from pathlib import Path
root=Path(sys.argv[1])
root.mkdir()
def call(op='write',slot='1'):
 return sp.Popen(['./guard2',op],stdout=-1,env=dict(os.environ,AC_BATCH=str(d.absolute()),AC_SLOT=slot))
def done(p):
 raw=p.communicate()[0]
 assert p.returncode==0 and raw in (b'true\n',b'false\n')
 return raw==b'true\n'
for k in ['race','late','follow','missing','other']:
 d=root/k
 d.mkdir()
 for name in ['lock','1.write','2.write']: (d/name).touch()
 if k=='race':
  ps=[call() for i in range(12)]
  values=list(map(done,ps))
  assert sum(values)==1 and (d/'stop').read_text().strip()=='denied'
 if k=='late':
  assert done(call()) and done(call('stop')) and not done(call(slot='2'))
  assert (d/'stop').read_text().strip()=='first'
 if k=='follow':
  assert done(call())
  (d/'1.follow').touch()
  assert done(call()) and not done(call())
 if k=='missing':
  (d/'lock').rename(d/'lost')
  assert not done(call())
 if k=='other':
  assert not done(call(slot='3'))
 print(k,sorted(p.name for p in d.iterdir()),flush=True)
