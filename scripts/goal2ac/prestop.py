import sys,os,subprocess,json,threading,time
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
root=Path(sys.argv[1]).resolve()
binary=Path(sys.argv[2]).resolve()
class Service(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_POST(self):
  body=self.rfile.read(int(self.headers['Content-Length']))
  with (d/'receipts').open('a') as f:
   print(json.dumps(dict(wall=time.time_ns(),method='POST',private=b'private match' in body,source=self.path=='/v1/responses')),file=f,flush=True)
  self.send_response(status if self.path=='/v1/responses' else 400)
  self.send_header('Location','http://127.0.0.1:39562/sink')
  self.end_headers()
server=HTTPServer(('127.0.0.1',39562),Service)
threading.Thread(target=server.serve_forever,daemon=True).start()
for status in [307,308]:
 d=root/str(status)
 d.mkdir()
 for name in ['lock','1.http']: (d/name).touch()
 (d/'stop').write_text('prior')
 r=subprocess.run([binary,'--exact','responses_retry_keeps_tool_results_and_redirect_omits_them'],env=dict(os.environ,HOME=str(d),AC_BATCH=str(d),AC_SLOT='1',AC_PRESTOP='yes'),cwd=d,timeout=12,capture_output=True)
 rx=[json.loads(s) for s in (d/'receipts').read_text().splitlines()] if (d/'receipts').exists() else []
 ok=r.returncode==0 and b'1 passed' in r.stdout and not rx and (d/'stop').read_text()=='prior'
 print(status,r.returncode,len(rx),ok)
 (d/'host').write_text(json.dumps(dict(exitcode=r.returncode,passed=ok)))
server.shutdown()
