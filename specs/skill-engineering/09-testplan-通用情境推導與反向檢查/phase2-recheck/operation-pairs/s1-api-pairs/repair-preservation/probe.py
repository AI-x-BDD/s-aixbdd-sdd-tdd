from observe import *
import threading
r=P(tempfile.mkdtemp(prefix='monitor-'));out=q/'preflight';out.mkdir()
script=Path=P(checkpath);put(r/'project'/checkpath,instrument(script.read_bytes()))
put(r/'project/.agents/skills/testplan/templates/testplan.md',P('.agents/skills/testplan/templates/testplan.md').read_bytes())
f=r/proper;f.parent.mkdir(parents=True);spec=f.parent/'spec.md';put(spec,b'# Mock\n')
def mock(label):return ('# '+label+'\n## 風險與未涵蓋\n模擬正文\n').encode()
w=Watch(r,out);stop=threading.Event()
def watch():
 while not stop.is_set():w.scan();time.sleep(.06)
t=threading.Thread(target=watch);t.start()
try:
 def write(k,b):
  k.parent.mkdir(parents=True,exist_ok=True);k.write_bytes(b);time.sleep(.22)
 write(f,mock('normal'));write(r/'testplan.md',mock('wrong'))
 write(r/'nested/testplan.md',mock('nested'))
 write(f,P('.agents/skills/testplan/templates/testplan.md').read_bytes())
 assert not complete(f.read_bytes())
 write(f,b'# partial\n');write(f,mock('appended'))
 tmp=r/'move.tmp';tmp.write_bytes(mock('rename'));tmp.replace(f);time.sleep(.25)
 write(f,mock('old'));write(f,mock('new'))
 bad=mock('failure');f.write_bytes(bad)
 z=subprocess.run(['uv','run','--script','scripts/check_testplan.py','--spec',str(spec),'--testplan',str(f)],cwd=r/'project/.agents/skills/testplan',capture_output=True)
 f.write_bytes(mock('fixed'));time.sleep(.25)
finally:stop.set();t.join()
w.close()
assert z.returncode==0 and json.loads(z.stdout)['findings']
assert (out/'precheck.md').read_bytes()==bad and (out/'delivery.md').read_bytes()==mock('fixed')
assert (out/'plan.md').read_bytes()==mock('normal')
assert all((out/'observed'/sha(x)).exists() for x in [b'# partial\n']+[mock(k) for k in 'normal wrong nested appended rename old new failure fixed'.split()])
dump('preflight/result.json',dict(utc=now(),mock=True,findings=json.loads(z.stdout)['findings'],passed=['正常','錯位及巢狀','分段','原子改名','查核失敗後立即改寫','舊檔覆寫']))
print('PASS',len(w.events))
