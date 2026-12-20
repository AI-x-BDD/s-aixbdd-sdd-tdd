from access import *
from concurrent.futures import ThreadPoolExecutor
import socket
def sandbox(base,out):
    with tempfile.TemporaryDirectory() as t,socket.socket() as sock:
        parent=P(t).resolve();room=parent/'room';room.mkdir()
        put(room/'local',b'own');put(parent/'future',secrets.token_bytes(32))
        sock.bind(('127.0.0.1',0));sock.listen(3);addr=sock.getsockname()
        with socket.create_connection(addr,timeout=1):sock.accept()[0].close()
        script="""def op
 yield
 "ok"
rescue SystemCallError => e
 e.errno
end
puts JSON.generate({:own=>op{File.read("local")},:peer=>op{File.read("../future")},:write=>op{File.write("leak","x")},:network=>op{TCPSocket.new("127.0.0.1",%d)}})"""%addr[1]
        profile=next(x for x in base.args if x.startswith('permissions='))
        x=subprocess.run(['codex','sandbox','-c',profile,'-P','sealed','--','/usr/bin/ruby','--disable-gems','-rsocket','-rjson','-e',script],cwd=room,capture_output=True,timeout=15)
        check(x.returncode==0,'probe_failed')
        data=json.loads(x.stdout);save(out/'sandbox.json',dict(data,profile=profile))
        check(data==dict(own='ok',peer=1,write=1,network=1),'sandbox_leak')
from contextlib import ExitStack
def probe(root):
    root.mkdir()
    with ExitStack() as stack,ThreadPoolExecutor(2) as pool:
        a,b=[stack.enter_context(Client(root/k,ACT)) for k in ['one','two']]
        for x,y in [(a,b),(b,a)]:
            check(get(x.out/'thread.json')['version']=='artifact_diag/0.179.0','version')
            threads=x.ask('thread/loaded/list',{})['data']
            check(x.thread in threads and y.thread not in threads,'thread_visible')
            try:x.ask('thread/read',dict(threadId=y.thread,includeTurns=True))
            except ValueError as e:
                check(str(e).startswith('rpc '),'rpc_error')
                save(x.out/'scope.json',dict(visible=len(threads),other_read=str(e)[:140]))
            else:raise ValueError('foreign_read')
            sandbox(x,x.out)
        def test(c):
            def deny(t,u,k,op,args):
                check(op=='read_page' and args==dict(document='other.md',page=1),'probe')
                try:access({'own.md':'測試'},op,args)
                except ValueError as e:
                    check(str(e)=='outside_input','reject')
                    save(c.out/'reject.json',dict(call=k,reason=str(e)))
                    return '拒絕'
                raise ValueError('leak')
            c.turn('合成隔離測試。只呼叫一次 read_page，document=other.md，page=1。收到拒絕就只回答 OK。',deny,90)
        list(pool.map(test,[a,b]))
if __name__=='__main__':probe(Q/sys.argv[1])
