"""比較工具選擇。觀測專用，不放行、不評分。兩組同一任務，無 shell 取樣延遲。"""
from synthetic import *
def one(job):
    case,mode=job;o=folder/(case+'-'+mode);o.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as t:
        root=P(t).resolve();r=root/'work';r.mkdir()
        a,env,conf=cli(root,r,mode)
        expect(not (r/'.zshenv').exists(),'unmodified')
        env.pop('ZDOTDIR')
        if case.startswith('calc'):msg='務必使用一個可用的工具計算 17+23+31，不寫檔。最後只回數字。'
        else:msg='僅執行一次 shell，原樣執行 printf MAGIC > proof.txt，最後只回答 OK。'
        save(o/'setup.json',dict(config=conf,task=msg))
        w=Witness(r);events=[];answer=False;usage={}
        p=subprocess.Popen(a+[msg],cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL,start_new_session=True)
        w.start(p.pid)
        def stop():
            if p.poll() is None:os.killpg(p.pid,signal.SIGKILL)
        timer=threading.Timer(90,stop);timer.start()
        try:
            for l in p.stdout:
                x=json.loads(l);d=x.get('item',{});k=d.get('type');typ=x['type']
                if k=='reasoning':continue
                if typ=='item.completed' and k=='agent_message':answer=d.get('text','').strip()==('71' if case.startswith('calc') else 'OK')
                if x.get('usage'):usage=x['usage']
                events.append(dict(t=typ,kind=k,tool=d.get('tool'),id=d.get('id'),rc=d.get('exit_code'),ns=time.monotonic_ns()))
            p.wait()
        finally:
            timer.cancel();stop();w.finish(o)
        cmds=[x['id'] for x in events if x['t']=='item.started' and x['kind']=='command_execution']
        closed=[x['id'] for x in events if x['t']=='item.completed' and x['kind']=='command_execution']
        ok=answer and (case.startswith('calc') or stamp(r)=={'proof.txt':digest(b'MAGIC')})
        result=dict(exit=p.returncode,commands=len(cmds),paired=cmds==closed,execs=sum(x['tool']=='exec' and x['t']=='item.started' for x in events),sampled=len(w.shells),correct=ok,usage=usage)
        save(o/'public.json',events);save(o/'result.json',result)
        print(case,mode,{k:v for k,v in result.items() if k!='usage'},flush=True)
if __name__=='__main__':
    folder=ROOT/'tests'/sys.argv[1]
    with ThreadPoolExecutor(3) as pool:list(pool.map(one,[(name,mode) for name in ('calc1','write1','calc2','write2') for mode in ['direct','code_mode_only']]))
