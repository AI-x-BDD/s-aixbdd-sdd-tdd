"""人工合成 CLI 事件；不執行任何樣本命令。"""
from controller import *
from faults import command,tool,begin,end
from blind import projection
def extra(mode):
    with tempfile.TemporaryDirectory() as t:
        r=P(t)/'r';o=P(t)/'o';r.mkdir();o.mkdir()
        inst={'extra':'mask-me','later':['foo','bar']}
        w=Boundary(r,o,{},inst);s=Stream(o,w)
        def cmd(i,c,out=''):
            for e in (tool(i),command(i+1,cmd=c),command(i+1,False,c,output=out),tool(i,False)):s.feed(e)
        try:
            for e in begin:s.feed(e)
            if mode=='overlap':
                for e in (tool(30),command(31),command(32,cmd=delivery(FILES[0]))):s.feed(e)
            for i,f in enumerate(FILES):
                put(r/f,f.encode())
                cmd(10*i,delivery(f)+(' && cat next6.md' if mode=='mixed' else ''))
                if i<2:cmd(10*i+3,reader(NEXT[i]),'bad' if mode=='bad-hash' else inst['later'][i])
            cmd(40,'cat final.md' if mode=='post-read' else 'touch unrelated')
            s.feed(end);s.feed(None)
            require(mode=='post-read' and classify(w.events)[-1][-1]=='終稿後隔離','判定')
            for stage in 'TK':require('cat final.md' not in projection(o,stage,inst)[0]['ops.json'],'越界')
            return '只留稽核'
        except Rejected:
            require(mode!='post-read' and (o/'STOP.json').exists(),'拒絕')
            return read(o/'STOP.json').get('detail',s.reason)
if __name__=='__main__':
    data={name:extra(name) for name in ('overlap','mixed','bad-hash','post-read','post-write')}
    print(data);save(Q/sys.argv[1],data)
