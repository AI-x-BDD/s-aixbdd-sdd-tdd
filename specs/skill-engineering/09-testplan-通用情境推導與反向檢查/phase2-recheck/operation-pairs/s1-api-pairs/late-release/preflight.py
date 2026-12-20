from inputs import *
from control import Control,Watch,proper,stages
def prepare(r):
 for k,z in shared.items():put(r/k,z)
tests=[]
for g in range(4):
 assert ''.join(lines(vs[g])[:25])==''.join(lines(a)[:25])
 assert tails[g].startswith('## Phase 2（續）\n'+''.join(lines(vs[g])[25:]))
 assert ('逐項比對測試規劃中的變更' in tails[g])==(g>=2)
 assert ('candidates.md' in tails[g])==bool(g%2)
 with tempfile.TemporaryDirectory() as t:
  r=P(t)/'trial';o=P(t)/'observer';o.mkdir();prepare(r)
  ctl=Control(r,o,tails[g].encode(),stamp(r));ctl.poll();assert not (r/'next.md').exists()
  put(r/'ready',b'PASS\n');ctl.poll();ctl.poll()
  assert (r/'next.md').read_bytes()==tails[g].encode()
  if g%2:
   for k in ['candidates','draft','review','checked']:put(r/(k+'.md'),k.encode())
  w=Watch(r,o);put(r/proper,b'# Title');w.scan()
  data='## 風險與未涵蓋\n首次失敗保留'.encode()
  (r/proper).write_bytes(data);w.scan()
  (r/proper).write_text('## 風險與未涵蓋\n後續修訂版本');w.close()
  assert (o/'plan.md').read_bytes()==data and (o/'delivery.md').read_bytes()!=data
  assert (o/'checked.md').is_file()==bool(g%2)
  put(r/'gate.md',b'pending');ctl.poll()
  tests.append('R%d hidden/release once/trace/partial/first/revision/recheck'%g)
for typ in ['gate','invalid','early','tamper','exposed']:
 with tempfile.TemporaryDirectory() as t:
  r=P(t)/'trial';o=P(t)/'observer';o.mkdir();prepare(r)
  ctl=Control(r,o,b'NEXT',stamp(r))
  if typ=='gate':
   put(r/'gate.md',b'pending');ctl.poll();assert ctl.blocked and not ctl.released
  else:
   put(r/'ready',b'FAIL' if typ=='invalid' else b'PASS')
   if typ=='early':put(r/proper,b'early')
   if typ=='tamper':(r/'start.md').write_bytes(b'changed')
   if typ=='exposed':put(r/'next.md',b'other')
   try:ctl.poll()
   except AssertionError:pass
   else:raise AssertionError(typ)
   assert not ctl.released
  tests.append(typ)
for phrase in [off,leave,retry,chat,room]:
 assert all(phrase in b[prefix+k].decode() for k in ['spec.md','contracts/openapi.yaml'])
assert len(shared)==22 and len(b)==21
assert all(sha((p/'selection-trace'/k).read_bytes())==h for k,h in load('../selection-trace/manifest.json')['files'].items())
print(tests)
