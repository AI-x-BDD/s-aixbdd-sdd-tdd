from blind import *
from concurrent.futures import ThreadPoolExecutor
import socket
def sandbox(base,out):
    with tempfile.TemporaryDirectory() as t,socket.socket() as sock:
        parent=P(t).resolve();room=parent/'room';room.mkdir()
        put(room/'local',b'own');put(parent/'future',secrets.token_bytes(32))
        sock.bind(('127.0.0.1',0));sock.listen(3);addr=sock.getsockname()
        with socket.create_connection(addr,timeout=1):sock.accept()[0].close()
        script="""import socket,json,pathlib
def op(f):
 try:f();return 'ok'
 except OSError as e:return e.errno
p=pathlib.Path
print(json.dumps(dict(own=op(lambda:p('local').read_bytes()),peer=op(lambda:p('../future').read_bytes()),write=op(lambda:p('leak').write_bytes(b'x')),network=op(lambda:socket.create_connection(%s,timeout=1)))))"""%repr(addr)
        profile=next(x for x in base.args if x.startswith('permissions='))
        x=subprocess.run(['codex','sandbox','-c',profile,'-P','sealed','--','/opt/homebrew/bin/python3.11','-B','-c',script],cwd=room,capture_output=True,timeout=15)
        check(x.returncode==0,'probe_failed')
        data=json.loads(x.stdout);save(out/'sandbox.json',dict(data,profile=profile))
        check(data==dict(own='ok',peer=1,write=1,network=1),'sandbox_leak')
def probe(root):
    with ThreadPoolExecutor(2) as pool:
        clients=[Client(root/'actor',TOOLS),Client(root/'grader',JTOOLS)]
        a,b=list(pool.map(lambda c:c.__enter__(),clients))
        try:
            result=[]
            for src,dst in [(a,b),(b,a)]:
                threads=src.ask('thread/loaded/list',{})['data']
                check(src.thread in threads and dst.thread not in threads,'thread_visible')
                try:src.ask('thread/read',dict(threadId=dst.thread,includeTurns=True))
                except ValueError as e:
                    check(str(e).startswith('rpc '),'rpc_error')
                    result.append(dict(visible=len(threads),other_read=str(e)[:140]))
                else:raise ValueError('foreign_read')
                sandbox(src,src.out)
            save(root/'scope.json',result)
            def deny(c):
                if c==a:
                    v=Vault(root/'vault',a.thread,'unreleased-data',title());v.release()
                    call=v.call;msg='合成拒絕測試。只呼叫一次 inspect_part，part=2。'
                else:
                    j=Judge({'sample/review.md':'合成資料'},['sample'],'R',root)
                    call=j.call;msg='合成拒絕測試。只呼叫一次 inspect，document 填 sample/final.md，part=0。'
                try:c.turn(msg,call)
                except ValueError as e:
                    check(str(e)==('range' if c==a else 'outside_allowlist'),'unexpected_rejection '+str(e))
                    save(c.out/'denied.json',dict(when=utc(),reason=str(e)))
                    return
                raise ValueError('did_not_probe')
            list(pool.map(deny,clients))
        finally:
            for c in clients:c.__exit__(None,None,None)
if __name__=='__main__':probe(Q/'isolation'/sys.argv[1])
