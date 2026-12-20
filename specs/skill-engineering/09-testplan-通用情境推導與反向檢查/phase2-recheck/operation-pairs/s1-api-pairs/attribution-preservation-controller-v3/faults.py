"""隔離的合成事件，不執行命令字串。"""
from guard import *
from witness import audit_names
def start(i):return ('item.started',dict(id=str(i),type='command_execution',command='/bin/zsh -c true',status='in_progress',exit_code=None))
def done(i):return ('item.completed',dict(id=str(i),type='command_execution',command='/bin/zsh -c true',status='completed',exit_code=0,aggregated_output=''))
def wrapper(name):return ('item.completed',dict(type='tool_call',tool=name,id='other'))
def test(folder):
    folder.mkdir(parents=True)
    turn=('turn.completed',{})
    scenarios={
        'lost_pair':([turn],'missing_events'),
        'lost_start':([done(1)],'pair'),
        'lost_end':([start(1),turn],'missing_events'),
        'interleaved':([start(1),start(2),done(1),done(2)],'overlap'),
        'duplicate':([start(1),done(1),start(1)],'duplicate'),
        'waiting_unbound':([start(1),wrapper('write_stdin')],'unbound_write_stdin'),
        'waiting_after':([start(1),done(1),wrapper('write_stdin')],'unbound_write_stdin'),
        'waiting_no_command':([wrapper('write_stdin')],'unbound_write_stdin'),
        'js':([wrapper('exec')],'unlisted_tool'),
        'mcp':([('item.started',dict(type='mcp_tool_call',id='m'))],'unlisted_item'),
        'unlisted':([('item.started',dict(start(1)[1],command='/bin/zsh -c pwd'))],'command_not_allowed'),
        'same_count_lost_pair':([start(1),done(1),turn],'shell_witness'),
        'missing_file_event':([start(1),done(1),turn],'artifact_mismatch'),
        'reverted_write':([start(1),done(1),turn],'filesystem_witness'),
        'missed_short_proc':([start(1),done(1),turn],'shell_witness'),
        'unknown_process':([start(1),done(1),turn],'unlisted_process'),
        'tampered_id':([start(1),done(2)],'pair'),
        'early_release':([start(1),('item.completed',dict(done(1)[1],aggregated_output='different'))],'output'),
        'missing_stream_end':([start(1),done(1)],'incomplete'),
        'bad_phase':([('item.updated',{})],'event_type'),
        'read_only_patch':([('item.started',dict(type='file_change',id='f'))],'action_kind'),
    }
    summary={}
    for name,(events,reason) in scenarios.items():
        g=Guard([action('true')]*(2 if name=='duplicate' else 1),{})
        g.feed('thread.started',{});g.feed('turn.started',{})
        try:
            for i,(t,d) in enumerate(events):g.feed(t,d)
            if name=='unknown_process':audit_names([{'process':'other'}])
            n={'same_count_lost_pair':2,'missed_short_proc':0}.get(name,1)
            g.finish((n,{'x':'y'} if name=='missing_file_event' else {},int(name=='reverted_write')))
        except ValueError as e:
            expect(str(e)==reason and not g.closed,name)
            summary[name]=dict(last=i,reason=str(e),release=False);continue
        raise AssertionError(name)
    save(folder/'results.json',summary)
    print(len(summary))
if __name__=='__main__':test(ROOT/'tests'/sys.argv[1])
