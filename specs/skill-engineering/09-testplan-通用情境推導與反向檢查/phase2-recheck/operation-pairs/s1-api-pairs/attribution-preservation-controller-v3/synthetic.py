"""只能呼叫內建測試，不接受任意提示或正式資料。"""
from cases import *
from witness import Witness,arm
from concurrent.futures import ThreadPoolExecutor
def run(folder,name,custom=None,delay=True):
    o=folder/name;o.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory() as t:
        root=P(t).resolve();r=root/'work';r.mkdir()
        if delay:arm(r)
        if custom:plan,msg,rw=custom(r,root)
        else:plan,msg=build(name,r);rw=True
        a,env,conf=cli(root,r,write=rw)
        save(o/'setup.json',dict(delay=delay,config=conf,inputs=stamp(r),msg=msg,plan=plan))
        observer=Witness(r);guard=Guard(plan,stamp(r))
        p=subprocess.Popen(a+[msg],env=env,cwd=r,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,start_new_session=True)
        def kill():
            if p.poll() is None:
                try:os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError:pass
        timer=threading.Timer(100,kill);timer.start();observer.start(p.pid)
        rejection=None;seq=0;usage={};meta={};released=[]
        try:
            for l in p.stdout:
                seq+=1;meta=dict(seq=seq,ns=time.monotonic_ns(),utc=now())
                x=json.loads(l);d=x.get('item',{});k=d.get('type');t=x['type']
                if k=='reasoning':continue
                if x.get('usage'):usage=x['usage']
                meta.update(event=t,kind=k,keys=sorted(d),id=d.get('id'),status=d.get('status'),tool=d.get('tool'),exit=d.get('exit_code'))
                if k=='command_execution':
                    meta.update(cmd=digest(d['command'].encode()),output=digest(d.get('aggregated_output','').encode()))
                if k=='file_change':
                    d=dict(d,changes=[dict(c) for c in d['changes']])
                    for c in d['changes']:
                        path=P(c['path'])
                        expect('..' not in path.parts and not (r/path).is_symlink(),'unsafe_patch')
                        c['path']=str((r/path).resolve().relative_to(r))
                    meta.update(changes=[(c.get('kind'),c['path']) for c in d['changes']])
                with (o/'public.jsonl').open('a') as f:print(json.dumps(meta),file=f)
                act=guard.feed(t,d)
                if act:
                    guard.verify(observer.measure(),bool(act.get('changes')))
                    if 'release' in act:
                        path,txt=act['release']
                        put(r/path,txt.encode());guard.files[path]=digest(txt.encode())
                        guard.verify(observer.measure(),True)
                        released.append([seq,path,digest(txt.encode())])
                with (o/'accepted.jsonl').open('a') as f:print(json.dumps(dict(seq=seq,index=guard.i,shells=guard.shells,release=len(released))),file=f)
            expect(p.wait()==0,'process_exit')
            guard.finish(observer.measure())
        except Exception as exc:
            rejection=str(exc)[:95] if isinstance(exc,ValueError) else type(exc).__name__
            save(o/'STOP.json',dict(event=meta,reason=rejection,completed=guard.i,open=guard.open[:2] if guard.open else None,utc=now()))
            kill()
        finally:
            timer.cancel();kill();p.wait();observer.finish(o)
        observed=dict(utc=now(),status='pass' if guard.closed else 'stopped',reason=rejection,rc=p.returncode,cmd=guard.shells,observed=len(observer.shells),actions=guard.i,files=stamp(r),releases=released,usage=usage)
        save(o/'result.json',observed);print(o.name,observed['status'],rejection,guard.shells,observer.shells,flush=True)
        if guard.closed and name=='stage':
            save(o/'source.json',dict(items=guard.operations,files={f:(r/f).read_text() for f in FILES}))
        return observed
if __name__=='__main__':
    folder=ROOT/'tests'/sys.argv[1]
    with ThreadPoolExecutor(3) as pool:list(pool.map(lambda name:run(folder,name),sys.argv[2:]))
