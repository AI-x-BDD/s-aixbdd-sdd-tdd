from custody import *
from concurrent.futures import ThreadPoolExecutor
def run(mode):
    root=Q/'interrupt'/sys.argv[1]/mode
    try:
        with Client(root/'rpc',TOOLS) as c:
            v=Vault(root/'vault',c.thread,'合成','abc');v.release()
            if mode=='kill':
                c.p.kill();c.p.wait()
                c.deadline=time.monotonic()+3
                while True:c.recv()
            else:c.turn('只回 OK，不操作工具。',v.call,0)
    except ValueError as e:
        check(str(e)==dict(kill='server_eof',timeout='timeout')[mode],'unexpected '+str(e))
        check(not v.receipts and v.stage==0,'leaked')
        save(root/'checked.json',dict(reason=str(e),next=False,received=0))
    else:raise ValueError('unexpected_success')
with ThreadPoolExecutor(2) as p:list(p.map(run,['kill','timeout']))
