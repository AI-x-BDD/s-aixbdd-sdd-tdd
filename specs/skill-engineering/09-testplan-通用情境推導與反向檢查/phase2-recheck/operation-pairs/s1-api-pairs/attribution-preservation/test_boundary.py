from blind import *
from offline import audit
import copy
def reject(fn):
    try:fn()
    except (ValueError,KeyError,FileNotFoundError):return
    raise AssertionError('未阻擋')
def tests():
    inst=instructions()
    with tempfile.TemporaryDirectory() as folder:
        r=P(folder)/'src';o=P(folder)/'out';o.mkdir();r.mkdir()
        def send(k,cmd,out=''):
            d=dict(type='command_execution',command="/bin/zsh -lc '"+cmd+"'",id=str(k),aggregated_output=out,exit_code=0)
            w.take('item.started',d);w.take('item.completed',d)
        w=Boundary(r,o,{},inst)
        for i,f in enumerate(FILES):
            w.take('item.completed',dict(type='agent_message',text='測試'))
            send(i*3,'echo work'+str(i))
            put(r/f,f.encode());send(i*3+1,delivery(f))
            if i<2:send(i*3+2,reader(NEXT[i]),inst['later'][i])
        w.close();ev=w.events
        for s in STAGES:
            m,index=projection(o,s,inst)
            require(set(m)==set(ALLOW[s]+(['ops.json'] if s in 'TK' else [])),'白名單')
            if s in 'TK':
                ops=json.loads(m['ops.json'])
                require(len(ops)==2 and ops[0]['command']=='echo work'+str(1 if s=='T' else 2),'階段洩漏')
        for kind in ('start','end','release','deliver','read','close'):
            bad=copy.deepcopy(ev);bad.pop(next(i for i,e in enumerate(bad) if e['kind']==kind))
            for i,e in enumerate(bad):e['seq']=i
            reject(lambda:classify(bad))
        for kind,field,val in [('end','id','missing'),('start','ns',0),('read','hash','bad'),('release','phase',0),('end','phase',1),('start','command','x')]:
            bad=copy.deepcopy(ev);next(e for e in bad if e['kind']==kind)[field]=val
            reject(lambda:classify(bad))
        require(window(1,4,0,4)=='跨界' and window(1,5,2,6)=='跨界','時窗')
        require(clean(inst['extra']+'/Users/example/a',inst)=='[路徑]','遮蔽')
        reject(lambda:clean('next7.md',inst))
        for write in (True,False):
            with tempfile.TemporaryDirectory() as t:
                probe=P(t).resolve();put(probe/'ok',b'yes')
                res=subprocess.run(['codex','sandbox',*profile(write),'-P','sealed','--','/bin/sh','-c',
                  'test "$(cat ok)" = yes || exit 3; for f; do if cat "$f" >/dev/null 2>&1; then exit 4; fi; done; /opt/homebrew/bin/python3 -B -c "print(1)" || exit 5; touch probe 2>/dev/null','test',str(D/'T.json'),str(Q/'core.py'),str(r/'review.md')],cwd=probe,capture_output=True)
                require(res.returncode==(0 if write else 1) and res.stdout==b'1\n' and (probe/'probe').exists()==write,'沙箱隔離')
    return dict(roundtrip=True,stages=5,removed=6,mutations=6,sandbox=['工作區讀寫','評分唯讀'],redaction=True)
if __name__=='__main__':print(tests())
