import os,json,time,threading,subprocess,sys,hashlib,socket,queue
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
_,label,binary,*cases=sys.argv
binary=str(Path(binary).resolve())
root=Path(label).resolve()
port=39562
url=f'http://127.0.0.1:{port}/v1'
def record(file,**data):
 with open(file,'a') as f:
  print(json.dumps(dict(ns=time.monotonic_ns(),**data)),file=f,flush=True)
  os.fsync(f.fileno())
class Service(BaseHTTPRequestHandler):
 def log_message(self,*a): pass
 def do_GET(self):
  record('receipts',method='GET',route=self.path.split('?')[0][:80],upgrade=bool(self.headers.get('Upgrade')))
  self.send_error(426 if self.headers.get('Upgrade') else 404)
 def do_POST(self):
  body=self.rfile.read(int(self.headers.get('Content-Length',0)))
  record('receipts',method='POST',route=self.path.split('?')[0][:80],size=len(body),digest=hashlib.sha256(body).hexdigest(),fake=self.headers.get('Authorization')=='Bearer sk-synthetic')
  if self.path!='/v1/responses': return self.send_error(404)
  if case=='disconnect': return
  if case.isdigit():
   self.send_response(int(case))
   if case in ('307','308'): self.send_header('Location',url+'/sink')
   self.end_headers()
   self.wfile.write(b'{"error":{"message":"synthetic"}}')
   return
  self.send_response(200)
  self.send_header('Content-Type','text/event-stream')
  self.end_headers()
  def event(kind,**data):
   self.wfile.write(('event: '+kind+'\ndata: '+json.dumps(dict(type=kind,**data))+'\n\n').encode())
  event('response.created',response=dict(id='r1'))
  if case=='stream': return event('error',code='server_error',message='synthetic')
  if case=='no_end': return
  event('response.output_item.done',item=dict(type='message',id='m1',role='assistant',content=[dict(type='output_text',text='SYNTHETIC')]))
  if case=='partial': return
  event('response.completed',response=dict(id='r1',usage=dict(input_tokens=1,output_tokens=1,total_tokens=2)))
class Server(HTTPServer):
 def handle_error(self,*args): record('receipts',fault='socket')
server=Server(('127.0.0.1',port),Service)
threading.Thread(target=server.serve_forever,daemon=True).start()
for case in cases:
 d=root/case
 d.mkdir()
 os.chdir(d)
 (d/'lock').touch()
 (d/'1.http').touch()
 (d/'1.connect').touch()
 (d/'1.write').touch()
 (d/'auth.json').write_text(json.dumps(dict(OPENAI_API_KEY='sk-synthetic')))
 (d/'config.toml').write_text(f'''model="gpt-6.2-sol"
model_provider="openai"
model_reasoning_effort="medium"
openai_base_url="{url}"
cli_auth_credentials_store="file"
approval_policy="never"
sandbox_mode="read-only"
[analytics]
enabled=false
[feedback]
enabled=false
''')
 env=dict(os.environ,HOME=str(d),CODEX_HOME=str(d),AC_BATCH=str(d),AC_SLOT='1',TMPDIR=str(d)+'/')
 p=subprocess.Popen([binary,'app-server','--listen','stdio://'],env=env,stdin=-1,stdout=-1,stderr=-3,text=True,start_new_session=True)
 q=queue.Queue()
 def read(p,q):
  for line in p.stdout: q.put(json.loads(line))
  q.put({})
 threading.Thread(target=read,args=(p,q),daemon=True).start()
 def send(method,params,i=None):
  msg=dict(method=method,params=params)
  if i: msg.update(id=i)
  p.stdin.write(json.dumps(msg)+'\n')
  p.stdin.flush()
  record('host',sent=method)
 try:
  send('initialize',dict(clientInfo=dict(name='synthetic',version='1')),1)
  deadline=time.monotonic()+25
  while True:
   msg=q.get(timeout=max(0,deadline-time.monotonic()))
   if not msg: record('host',fault='exit');break
   i=msg.get('id')
   m=msg.get('method')
   record('host',event=m,id=i if isinstance(i,int) else None,error=msg.get('error',{}).get('code'))
   if 'error' in msg: break
   if i==1:
    send('initialized',{})
    send('thread/start',dict(cwd=str(d),ephemeral=True),2)
   if i==2: send('turn/start',dict(threadId=msg['result']['thread']['id'],input=[dict(type='text',text='SYNTHETIC')]),3)
   if m=='turn/completed':
    record('host',status=msg['params']['turn']['status'])
    break
 except queue.Empty: record('host',fault='deadline')
 finally:
  if p.poll() is None: os.killpg(p.pid,15)
  p.wait()
 print(case,Path('host').read_text().splitlines()[-1],len(Path('receipts').read_text().splitlines()) if Path('receipts').exists() else 0,flush=True)
server.shutdown()
