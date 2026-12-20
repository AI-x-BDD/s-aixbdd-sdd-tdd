from summary import *
import shutil
from controller import Stream,timeout_end
from boundary import Boundary
from faults import tool,command,begin
A=Q/'acceptance/a01'
def validate(a):
    validate_hist=baseline()
    require(audit()==read(A/'offline.json'),'歷史回歸')
    require(len(read(A/'faults.json')['rejected'])==14,'異常套件')
    wrong=read(A/'wrong/STOP.json')
    require(wrong['detail']=='非獨立讀取' and wrong['utc']<read(A/'wrong/run.json')['utc'] and not (A/'wrong/index.json').exists(),'拒絕')
    log=[json.loads(l) for l in (A/'long/stream.jsonl').read_text().splitlines()]
    require(any(e.get('item')=='tool_call' and e['event']=='item.completed' and e['commands'] for e in log),'長命令')
    require([l[1] for l in read(A/'long/command-hashes.json')]==[0,1],'非零')
    readers=read(A/'readers02/passed.json')
    require(all(readers[k]==5 for k in ('unique','read_own','denied_peer','denied_write')),'隔離')
    root=a/'pipeline';result=[]
    def fail(name,fn):
        try:fn()
        except (ValueError,FileExistsError,FileNotFoundError) as e:result.append([name,str(e)[:56]]);return
        raise AssertionError(name)
    check_chain(root,5)
    if not (root/'revealed.json').exists():reveal(root)
    require(read(root/'revealed.json')['groups']==['改善'],'結果')
    require('|E7|0/1/0/0/0/0|1/0/0/0/0/0|1|' in (root/'pairs.md').read_text(),'總表')
    if not (root/'cost.md').exists():costs(root)
    fail('缺件',lambda:parse('{}',['a'],'T'))
    fail('重複',lambda:parse('{"a":["1","x"],"a":["0","y"]}',['a'],'T'))
    fail('格式',lambda:parse('{"a":["x","x"]}',['a'],'T'))
    for mode in ('篡改材料','篡改分數','提前揭組','重複啟動'):
        with tempfile.TemporaryDirectory() as t:
            r=P(t)/'test'
            if mode=='重複啟動':
                claim(r);fail(mode,lambda:claim(r));continue
            shutil.copytree(root,r)
            if mode=='提前揭組':
                (r/'K-lock.json').rename(r/'not-sealed')
                fail(mode,lambda:reveal(r));continue
            p=r/'scores/R'/('materials/rubric.md' if mode=='篡改材料' else 'scores.json')
            with p.open('ab') as f:f.write(b'!')
            fail(mode,lambda:check_chain(r,5))
    with tempfile.TemporaryDirectory() as t:
        o=P(t)/'out';r=P(t)/'root';r.mkdir();o.mkdir()
        stream=Stream(o,Boundary(r,o,{},{}))
        for line in begin:stream.feed(line)
        timeout_end(stream,-9,2,1)
        require(stream.stage=='timeout','逾時閉合')
    for name,frames in [('逾時未閉合',[tool(1),command(2)]),('逾時未讀',[])]:
        with tempfile.TemporaryDirectory() as t:
            o=P(t)/'out';r=P(t)/'root';r.mkdir();o.mkdir()
            stream=Stream(o,Boundary(r,o,{},{}))
            for line in begin+frames:stream.feed(line)
            if not frames:stream.w.waiting=True
            fail(name,lambda:timeout_end(stream,-9,2,1))
    for s in STAGES:
        files,index=package(root,s)
        release=read(root/'scores'/s/'release.json')
        require(release['allowed']=={k:sha(v) for k,v in files.items()} and release['index']==index,'白名單')
        require(not any(n in str(files) for n in read(root/'key.json')),'代號')
    for x in ['item_99','transition-scope','next7.md','組別：E1','2026-12-18T11:11:11.123456+00:00']:
        fail('洩漏 '+x,lambda:clean(x,instructions()))
    require(clean(instructions()['extra']+'/Users/test/test',instructions())=='[路徑]','介入遮蔽')
    return dict(utc=utc(),history=validate_hist,counts=read(A/'offline.json')['reasons'],faults=14,additional=result,
        normal=2,locks=5,readers=readers,long=True,wrong_read=wrong,timeout_closed=True,synthetic='01',accepted=True,
        code={p.name:hashfile(p) for p in Q.glob('*.py')},evidence=stamp(A))
if __name__=='__main__':
    out=validate(Q/'acceptance/a02');save(Q/'acceptance.json',out);print(out['additional'])
