"""合成不完整與矛盾事件，拒絕之後不得再接收。"""
from controller import *
def item(i,kind='tool_call',start=True,**kw):
    return encode(dict(type='item.started' if start else 'item.completed',item=dict(type=kind,id='item_'+str(i),**kw)))
def tool(i,start=True):return item(i,start=start,tool='exec')
def command(i,start=True,cmd='echo normal',code=0,output=''):
    return item(i,'command_execution',start,command=cmd,status='in_progress' if start else ('completed' if not code else 'failed'),
                exit_code=None if start else code,aggregated_output=output)
begin=[encode({'type':'thread.started','thread_id':'fake'}),encode({'type':'turn.started'})]
end=encode({'type':'turn.completed'})
def tests(out):
    cases={
        'unknown':([item(0,'unknown',payload='SECRET_CONTENT')],'unsupported_item'),
        'bad_tool':([item(0,tool='not_supported')],'unsupported_tool'),
        'bad_json':([b'{SECRET_CONTENT'],'invalid_json'),
        'duplicate':([tool(1),tool(1)],'duplicate_id'),
        'unpaired_tool':([tool(3,False)],'tool_pair'),
        'missing_close':([tool(1),command(2),command(2,False),end],'unpaired_events'),
        'missing_start':([tool(1),command(2,False)],'command_pair'),
        'missing_end':([tool(1),command(2),tool(1,False),end],'unpaired_events'),
        'command_changed':([tool(1),command(2),command(2,False,cmd='SECRET_CONTENT')],'command_pair'),
        'invalid_status':([tool(1),command(2),item(2,'command_execution',False,command='echo normal',status='invalid',exit_code=0)],'command_status'),
        'unexpected_update':([encode({'type':'item.updated','item':{'type':'tool_call'}})],'unsupported_event'),
        'premature_eof':([tool(1),None],'incomplete_turn'),
        'empty_call':([tool(1),tool(1,False)],'empty_tool'),
        'overlap':([tool(1),command(2,cmd=delivery(FILES[0])),command(2,False,delivery(FILES[0])),tool(3)],'overlap_handoff'),
    }
    result={}
    for name,(frames,expected) in cases.items():
        with tempfile.TemporaryDirectory() as t:
            r=P(t)/'r';o=P(t)/'o';o.mkdir();r.mkdir()
            stream=Stream(o,Boundary(r,o,{},{}))
            try:
                for line in begin+frames:stream.feed(line)
            except Rejected:
                record=read(o/'STOP.json')
                require(record['reason']==expected and record['seq']==len(begin+frames),name)
                require('SECRET_CONTENT' not in (o/'stream.jsonl').read_text()+str(record),'敏感內容外洩')
                snap=stamp(o)
                try:stream.feed(end)
                except Rejected:pass
                else:raise AssertionError(name)
                require(snap==stamp(o) and not list(r.iterdir()),'停止後異動')
                result[name]=record['reason']
            else:raise AssertionError(name)
    with tempfile.TemporaryDirectory() as t:
        s=Stream(P(t))
        for line in begin+[tool(1),command(2),tool(1,False),tool(3),command(2,False,code=1),tool(3,False),end,None]:s.feed(line)
        require(len(s.completed)==1 and s.stage=='closed','長命令')
    save(out,dict(rejected=result,long_failed_command='accepted_once'))
if __name__=='__main__':tests(Q/sys.argv[1])
