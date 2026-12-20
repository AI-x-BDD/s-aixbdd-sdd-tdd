"""臨時、無認證的本機模擬服務。只保存工具名稱與結構雜湊，無轉送。"""
from blind import *
from http.server import BaseHTTPRequestHandler,HTTPServer
def audit(folder):
    folder.mkdir(parents=True)
    catalog=next(m for m in get(P.home()/'.codex/models_cache.json')['models'] if m['slug']==MODEL)
    class Loopback(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            try:
                check(not self.headers.get('Authorization'),'auth')
                body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                declared=list(body.get('tools',[]))
                for elem in body.get('input',[]):
                    if elem['type']=='additional_tools':declared.extend(elem['tools'])
                flat=[]
                for group in declared:
                    if group['type']=='namespace' and group['name']=='functions':
                        print(sorted(group));flat.extend(group['tools'])
                    else:flat.append(group)
                seen.append(dict(path=self.path,keys=sorted(body),model=body.get('model'),tools=[dict(name=t.get('name'),type=t['type'],hash=sha(enc(t))) for t in flat]))
            finally:
                self.send_response(400);self.end_headers();self.wfile.write(b'{"error":{"message":"offline_capture_complete","type":"invalid_request_error"}}')
    with HTTPServer(('127.0.0.1',0),Loopback) as srv,tempfile.TemporaryDirectory() as t:
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        h=P(t).resolve();save(h/'catalog.json',{'models':[catalog]})
        os.environ.clear();os.environ.update(HOME=str(h),CODEX_HOME=str(h),PATH='/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin',TMPDIR=str(h))
        for role,tools in [('actor',TOOLS),('judge',JTOOLS)]:
            seen=[];c=Client(folder/role,tools)
            for val in ['model_provider="offline"','model_providers.offline={name="offline",base_url="http://127.0.0.1:%d/v1",wire_api="responses",requires_openai_auth=false,request_max_retries=0,stream_max_retries=0}'%srv.server_port,'model_catalog_json='+json.dumps(str(h/'catalog.json'))]:
                c.args+=['-c',val]
            err=''
            try:
                with c:c.turn('僅供本機合成工具清單擷取。',lambda *a:'no',30)
            except ValueError as e:err=str(e)
            save(folder/(role+'.json'),dict(requests=seen,error=err,expected=sorted(d['name'] for d in tools)))
            print(role,seen,err,flush=True)
            check(len(seen)==1 and sorted(d['name'] for d in seen[0]['tools'])==sorted(d['name'] for d in tools),'tool_mismatch')
        srv.shutdown()
if __name__=='__main__':audit(Q/'inventory'/sys.argv[1])
