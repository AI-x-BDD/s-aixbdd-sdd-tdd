"""只對本原型合成事件摘要做故障注入，不執行命令。"""
from settings import *
from guard import Guard,action
from verify import lines
def check():
    p=ROOT/'tests/a04/stage'
    rows=lines(p/'public.jsonl')
    commands=[d for d in rows if d['kind']=='command_execution']
    ids=[d['id'] for d in commands if d['event']=='item.started']
    count=len(read(p/'witness.json')['zsh'])
    expect(len(ids)==count==9,'base')
    report=[]
    for i in ids:
        partial=[d for d in commands if d['id']!=i]
        seen=[d['id'] for d in partial if d['event']=='item.started']
        expect(seen==[d['id'] for d in partial if d['event']=='item.completed'],'mechanical')
        g=Guard([],{});g.shells=len(seen)
        try:g.verify((count,{},0))
        except ValueError as e:
            expect(str(e)=='shell_witness','different fault')
            report.append(dict(omitted=i,pairs=len(seen),witness=count,blocked=True))
        else:raise AssertionError(i)
    return report
if __name__=='__main__':
    rows=check()
    if '--seal' in sys.argv:save(ROOT/'tests/drop.json',rows)
    expect(read(ROOT/'tests/drop.json')==rows,'result');print(len(rows))
