import os,json,time,threading,subprocess,sys,hashlib,socket,queue
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
_,label,binary,*cases=sys.argv
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bridge,re
def fields(data):
 def walk(obj):
  if isinstance(obj,dict): return {k:walk(v) for k,v in obj.items()}
  if isinstance(obj,list): return [walk(v) for v in obj]
  if isinstance(obj,str):
   obj=obj.replace(str(d),'<cwd>').replace(str(d).replace('/private/tmp','/tmp'),'<cwd>')
   obj=re.sub(r'(?i)\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b','<uuid>',obj)
   obj=re.sub(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:[.]\d+)?','<time>',obj)
  return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
 return walk(data)

binary=str(Path(binary).resolve())
root=Path(label).resolve()
port=39562
url=f'http://127.0.0.1:{port}/v1'
def record(file,**data):
 with open(file,'a') as f:
  print(json.dumps(dict(wall=time.time_ns(),ns=time.monotonic_ns(),**data)),file=f,flush=True)
  os.fsync(f.fileno())
class Service(BaseHTTPRequestHandler):
 def log_message(self,*a): pass
 def do_GET(self):
  record('receipts',method='GET',route=self.path.split('?')[0][:80],upgrade=bool(self.headers.get('Upgrade')))
  if case.startswith('ws') and self.headers.get('Upgrade'):
   import base64,struct
   key=self.headers['Sec-WebSocket-Key']+'258EAFA5-E914-47DA-95CA-C5AB0DC85B11'
   self.protocol_version='HTTP/1.1'
   self.send_response(101)
   self.send_header('Upgrade','websocket')
   self.send_header('Connection','Upgrade')
   self.send_header('Sec-WebSocket-Accept',base64.b64encode(hashlib.sha1(key.encode()).digest()).decode())
   self.end_headers()
   self.close_connection=True
   self.connection.settimeout(8)
   for turn in range(4):
    data=bytearray()
    while True:
     hdr=self.rfile.read(2)
     if len(hdr)!=2 or hdr[0]&15==8: return
     n=hdr[1]&127
     if n>=126: n=int.from_bytes(self.rfile.read(2 if n==126 else 8),'big')
     assert n<2000000 and hdr[1]&128
     mask=self.rfile.read(4)
     data.extend(x^mask[i%4] for i,x in enumerate(self.rfile.read(n)))
     if hdr[0]&128: break
    req=json.loads(data)
    record('receipts',context=[x.get('type') for x in req.get('input',[])],result=b'fake-result' in data)
    record('fields',body=fields(req))
    warm=req.get('generate') is False
    record('receipts',method='warmup' if warm else 'create',size=len(data),digest=hashlib.sha256(data).hexdigest(),model=req.get('model'),effort=(req.get('reasoning') or {}).get('effort'))
    def push(kind,**kv):
     b=json.dumps(dict(type=kind,**kv)).encode()
     self.wfile.write(b'\x81'+(bytes([len(b)]) if len(b)<126 else b'\x7e'+struct.pack('!H',len(b)))+b)
    if case=='ws_limit': return push('error',status=400,error=dict(type='invalid_request_error',code='websocket_connection_limit_reached',message='synthetic'))
    if case=='ws_overflow': return push('error',status=400,error=dict(type='invalid_request_error',code='context_length_exceeded',message='synthetic'))
    if case=='ws_reauth': return push('error',status=401,error=dict(type='invalid_request_error',code='invalid_api_key',message='synthetic'))
    if case=='ws_drop' or (warm and case=='ws_warm'): return
    push('response.created',response=dict(id='r'+str(turn)))
    if case in ('ws_tool','ws_failtool','ws_owner') and turn==0 and not (d/'1.follow').exists():
     push('response.output_item.done',item=dict(type='function_call',name='synthetic_probe',arguments='{}',call_id='call_1',id='f1'))
    elif not warm:
     push('response.output_item.done',item=dict(type='message',id='m1',role='assistant',content=[dict(type='output_text',text='SYNTHETIC')]))
     if case=='ws_partial': return
    push('response.completed',response=dict(id='r'+str(turn),usage=dict(input_tokens=1,output_tokens=1,total_tokens=2)))
   return
  if case=='upgrade_timeout':
   time.sleep(12)
   return
  if case=='auth_ws': return self.send_error(401)
  self.send_error(426 if self.headers.get('Upgrade') else 404)
 def do_POST(self):
  body=self.rfile.read(int(self.headers.get('Content-Length',0)))
  record('receipts',method='POST',route=self.path.split('?')[0][:80],size=len(body),digest=hashlib.sha256(body).hexdigest(),fake=self.headers.get('Authorization')=='Bearer sk-synthetic')
  if self.path!='/v1/responses': return self.send_error(404)
  if case=='disconnect': return
  if case=='timeout':
   time.sleep(12)
   return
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
 http=case.startswith('http_')
 if http: case=case[5:]
 batch=bridge.start(d,'ws_tool' if case=='ws_owner' else case,http)
 (d/'auth.json').write_text(json.dumps(dict(OPENAI_API_KEY='sk-synthetic')))
 (d/'config.toml').write_text(f'''model="gpt-6.2-sol"
model_provider="openai"
model_reasoning_effort="medium"
openai_base_url="{url}"
cli_auth_credentials_store="file"
approval_policy="never"
sandbox_mode="read-only"
[features]
plugins=false
[analytics]
enabled=false
[feedback]
enabled=false
''')
 env=dict(os.environ,HOME=str(d),CODEX_HOME=str(d),AC_BATCH=str(d),AC_SLOT='1',AC_TRANSPORT='http' if http else 'ws',TMPDIR=str(d)+'/')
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
  send('initialize',dict(capabilities=dict(experimentalApi=True),clientInfo=dict(name='synthetic',version='1')),1)
  deadline=time.monotonic()+(8 if 'timeout' in case else 25)
  while True:
   msg=q.get(timeout=max(0,deadline-time.monotonic()))
   if not msg: record('host',fault='exit');break
   i=msg.get('id')
   m=msg.get('method')
   record('host',event=m,id=i if isinstance(i,int) else None,error=msg.get('error',{}).get('code'))
   if m=='item/completed' and msg['params']['item']['type']=='agentMessage':
    text=msg['params']['item'].get('text','').encode()
    record('host',length=len(text),sha256=hashlib.sha256(text).hexdigest())
   if (d/'stop').exists() and not batch.first: batch.fail('transport',0)
   if 'error' in msg: break
   if m is None and i==1:
    send('initialized',{})
    send('thread/start',dict(cwd=str(d),ephemeral=True,dynamicTools=[dict(name='synthetic_probe',description='synthetic',inputSchema=dict(type='object',properties={},additionalProperties=False))]),2)
   if m=='item/tool/call':
    a=msg['params']
    assert case in ('ws_tool','ws_failtool','ws_owner') and a['threadId']==thread and a['turnId']==turn_id and a['callId']=='call_1' and a['tool']=='synthetic_probe' and a['arguments']=={}
    assert not (d/'stop').exists()
    if case=='ws_owner':
     send('account/login/start',dict(type='apiKey',apiKey='sk-synthetic-second'),4)
     while True:
      reply=q.get(timeout=4)
      if reply.get('id')==4:
       record('host',owner_change_accepted='result' in reply)
       assert 'result' in reply
       break
    key=batch.pending(0,'synthetic_probe')
    if case=='ws_failtool':
     assert key is not None and not batch.tool(key,False) and batch.first=='tool'
     record('host',fault='tool')
     break
    assert key is not None and not batch.tool(object(),True) and batch.tool(key,True) and not batch.tool(key,True)
    assert batch.send(batch.ticket(0))
    record('host',tool='synthetic_probe',args={},call='call_1')
    p.stdin.write(json.dumps(dict(id=i,result=dict(success=True,contentItems=[dict(type='inputText',text='fake-result')])))+'\n')
    p.stdin.flush()
    continue
   if m is None and i==3: turn_id=msg['result']['turn']['id']
   if m is None and i==2: thread=msg['result']['thread']['id']
   if m is None and i==2: send('turn/start',dict(threadId=msg['result']['thread']['id'],input=[dict(type='text',text='SYNTHETIC')]),3)
   if m=='thread/tokenUsage/updated':
    record('host',tokens=msg['params']['tokenUsage']['last'])
   if m=='turn/completed':
    if msg['params']['turn']['status']=='completed' and not batch.first: assert batch.finish(0,'complete')
    else: batch.fail('protocol',0)
    record('host',status=msg['params']['turn']['status'])
    break
 except queue.Empty:
  batch.fail('deadline',0)
  record('host',fault='deadline')
 finally:
  if not batch.results and not batch.first: batch.fail('exit',0)
  if batch.first: assert not batch.dispatch(1)
  if p.poll() is None: os.killpg(p.pid,15)
  p.wait(timeout=8)
  if batch.first:
   record('host_check',second_refused=not batch.dispatch(1),recreate_refused=not batch.dispatch(0),first=batch.first)
   assert not batch.send(batch.ticket(0))
 print(case,Path('host').read_text().splitlines()[-1],len(Path('receipts').read_text().splitlines()) if Path('receipts').exists() else 0,flush=True)
server.shutdown()
