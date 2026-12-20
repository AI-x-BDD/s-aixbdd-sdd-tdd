"""兩個隔離 App Server 共用一批，第二個收到的 POST 延到 stop 後才回覆。"""
import json,sys,time,threading,subprocess,os,queue
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
sys.path.insert(0,str(Path(__file__).parent))
from bridge import Permits,guard
from controller import Batch
root=Path(sys.argv[1]).resolve()
binary=str(Path(sys.argv[2]).resolve())
os.chdir(root)
Path('lock').touch()
events=threading.Lock()
def record(name,**fields):
 with events,open(name,'a') as f:
  print(json.dumps(dict(wall=time.time_ns(),**fields)),file=f,flush=True)
  os.fsync(f.fileno())
class Both(Permits):
 def receipts(self):
  return [tuple(json.loads(p.read_text())) for p in sorted(root.glob('[12].*'),key=lambda x:x.name) if p.suffix in ('.connect','.disabled','.http')]
plan=dict(size=2,tools=[],fault='parallel')
Path('plan').write_text(json.dumps(plan))
batch=Batch(root/'batch',plan,Both(root,True))
batch.notify=lambda:record('notice',first=batch.first)
for i in range(2):
 assert batch.dispatch(i) and batch.send(batch.ticket(i))
barrier=threading.Barrier(2,timeout=18)
class Server(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_POST(self):
  body=self.rfile.read(int(self.headers['Content-Length']))
  assert self.path=='/v1/responses'
  record('receipts',method='POST',size=len(body))
  first=barrier.wait()==0
  if first:
   record('service',fault=503)
   self.send_error(503)
   return
  for _ in range(500):
   if Path('notice').exists() and Path('stop').exists():break
   time.sleep(.01)
  assert Path('notice').exists() and Path('stop').exists()
  record('service',late=True)
  self.send_response(200)
  self.send_header('Content-Type','text/event-stream')
  self.end_headers()
  self.wfile.write(b'event: response.completed\ndata: {"type":"response.completed","response":{"id":"r2"}}\n\n')
server=ThreadingHTTPServer(('127.0.0.1',39562),Server)
threading.Thread(target=server.serve_forever,daemon=True).start()
def client(i):
 d=root/str(i+1)
 d.mkdir()
 (d/'auth.json').write_text(json.dumps(dict(OPENAI_API_KEY='sk-synthetic')))
 (d/'config.toml').write_text((root.parent/'native_http/http_normal/config.toml').read_text())
 env=dict(os.environ,AC_BATCH=str(root),AC_SLOT=str(i+1),AC_TRANSPORT='http',CODEX_HOME=str(d),HOME=str(d),TMPDIR=str(d)+'/')
 p=subprocess.Popen([binary,'app-server','--listen','stdio://'],cwd=d,env=env,stdin=-1,stdout=-1,stderr=-3,text=True,start_new_session=True)
 q=queue.Queue()
 def read():
  for line in p.stdout:q.put(json.loads(line))
 threading.Thread(target=read,daemon=True).start()
 def send(m,params,id=None):
  msg=dict(method=m,params=params)
  if id:msg['id']=id
  p.stdin.write(json.dumps(msg)+'\n')
  p.stdin.flush()
 try:
  send('initialize',dict(clientInfo=dict(name='synthetic',version='1')),1)
  while True:
   msg=q.get(timeout=25)
   if msg.get('id')==1:
    send('initialized',{})
    send('thread/start',dict(cwd=str(d),ephemeral=True),2)
   if msg.get('id')==2:send('turn/start',dict(threadId=msg['result']['thread']['id'],input=[dict(type='text',text='SYNTHETIC')]),3)
   if Path('stop').exists() and not batch.first: batch.fail('transport',i)
   if msg.get('method')=='turn/completed':
    record('host',slot=i+1,status=msg['params']['turn']['status'])
    if batch.first:batch.fail('protocol',i)
    return
 finally:
  if p.poll() is None:os.killpg(p.pid,15)
  p.wait()
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as pool:list(pool.map(client,range(2)))
server.shutdown()
tx=Path('sender').read_text().splitlines()
assert [x.split()[-1] for x in tx]==['http','http','stop']
assert len(Path('notice').read_text().splitlines())==1 and len(Path('receipts').read_text().splitlines())==2
assert 'late' in Path('service').read_text() and not batch.dispatch(0) and not batch.dispatch(1)
