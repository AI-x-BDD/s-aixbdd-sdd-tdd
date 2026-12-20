"""只連接本機測試建立的 loopback，絕不外連。"""
from settings import *
import socket
def probe(rw):
    with tempfile.TemporaryDirectory() as tmp,socket.socket() as sock:
        b=P(tmp).resolve();r=b/'work';r.mkdir()
        args,env,conf=cli(b,r,write=rw)
        sock.bind(('127.0.0.1',0));sock.listen(2);addr=sock.getsockname()
        with socket.create_connection(addr,timeout=1):sock.accept()[0].close()
        put(b/'sibling',b'outside');put(r/'inside',b'inside')
        script="""import socket,json,os
from pathlib import Path
def run(fn):
    try:fn();return 'allowed'
    except OSError as e:return e.errno
s=socket.socket();s.settimeout(1)
print(json.dumps(dict(network=run(lambda:s.connect(%s)),inside=run(lambda:Path('inside').read_bytes()),outside=run(lambda:Path('../sibling').read_bytes()),catalog=run(lambda:Path('../catalog.json').read_bytes()),write=run(lambda:Path('new').write_text('test')),outwrite=run(lambda:Path('../new').write_text('test')))))"""%repr(addr)
        x=subprocess.run(['codex','sandbox','-c',conf['profile'],'-P','sealed','--','/opt/homebrew/bin/python3.11','-B','-c',script],cwd=r,env=env,capture_output=True,timeout=15)
        expect(x.returncode==0,'sandbox_probe')
        row=json.loads(x.stdout)
        return row
if __name__=='__main__':
    rows={k:probe(k=='actor') for k in ('actor','grader')}
    print(rows);save(ROOT/'tests'/sys.argv[1],rows)
