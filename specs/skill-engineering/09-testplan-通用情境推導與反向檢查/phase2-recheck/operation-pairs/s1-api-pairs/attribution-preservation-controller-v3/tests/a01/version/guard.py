"""只允許合成契約。無法證明的行為一律停止，沒有正式實驗入口。"""
from settings import *
import shlex
def command(text):
    a=shlex.split(text)
    expect(len(a)==3 and a[0]=='/bin/zsh' and a[1] in ('-lc','-c'),'shell_shape')
    return a[2]
class Guard:
    def __init__(self,plan,initial):
        self.plan=plan;self.i=0;self.open=None;self.seen=set();self.state='new';self.files=initial.copy()
        self.shells=0;self.changed=0;self.operations=[];self.closed=False
    def feed(self,t,d):
        if t=='thread.started':
            expect(self.state=='new','thread');self.state='thread';return
        if t=='turn.started':
            expect(self.state=='thread','turn');self.state='run';return
        expect(self.state=='run','turn_order')
        if t=='turn.completed':
            expect(not self.open and self.i==len(self.plan),'missing_events')
            self.state='done';return
        expect(t in ('item.started','item.completed'),'event_type')
        k=d.get('type');key=d.get('id')
        if k=='reasoning':return
        expect(key,'id')
        if k=='agent_message':
            expect(t=='item.completed' and key not in self.seen,'message_order');self.seen.add(key);return
        if k=='tool_call':
            raise ValueError('unbound_write_stdin' if d.get('tool')=='write_stdin' else 'unlisted_tool')
        expect(k in ('command_execution','file_change'),'unlisted_item')
        expect(self.i<len(self.plan),'unexpected_action')
        action=self.plan[self.i]
        expect(k==action['kind'],'action_kind')
        if k=='command_execution':
            expect(command(d['command'])==action['body'],'command_not_allowed')
        else:
            expect(len(d['changes'])==1 and d['changes'][0]['kind']=='add' and d['changes'][0]['path']==action['target'],'patch_target')
        if t=='item.started':
            expect(not self.open,'overlap');expect(key not in self.seen,'duplicate')
            expect(d['status']=='in_progress' and d.get('exit_code') is None,'start')
            self.seen.add(key);self.open=(key,k,d.get('command'));return
        expect(self.open==(key,k,d.get('command')),'pair')
        expect(d.get('status')==('failed' if action.get('exit',0) else 'completed'),'status')
        if k=='command_execution':
            expect(type(d.get('exit_code'))==int and d['exit_code']==action.get('exit',0),'exit')
            expect(d.get('aggregated_output')==action.get('output',''),'output')
            self.shells+=1
        self.open=None
        for f,value in action.get('changes',{}).items():
            if value is None:self.files.pop(f)
            else:self.files[f]=digest(value.encode())
        self.operations.append(action)
        self.i+=1
        return action
    def verify(self,obs,changed=False):
        shells,files,num=obs
        expect(shells==self.shells,'shell_witness')
        expect(files==self.files,'artifact_mismatch')
        expect(num>self.changed if changed else num==self.changed,'filesystem_witness')
        self.changed=num
    def finish(self,obs):
        expect(self.state=='done' and not self.open and self.i==len(self.plan),'incomplete')
        self.verify(obs);self.closed=True
def action(cmd,output='',changes=None,phase='test',**kwargs):
    return dict(kind='command_execution',body=cmd,output=output,changes=changes or {},phase=phase,**kwargs)
