"""只替換 stdio 傳輸，請求、回應與驗證均走控制器。"""
from livecheck import *
from unittest.mock import patch
output=R/'mechanical'/sys.argv[1];output.mkdir()
plan=get(R/'plan.json')
def begin(self):
    self.thread=title();self.seq=-1;self.calls_done=0
    save(self.out/'thread.json',dict(thread=self.thread,tools=ACT,ephemeral=True,isolatedDynamicTools=True,network=False,model=MODEL,sandbox='readOnly',sources=0,roots=0,version='artifact_diag/0.179.0',reasoningEffort='medium',approvalPolicy='never'))
    return self
def end(self,typ,e,tb):
    if e:save(self.out/'STOP.json',dict(reason=reason(e)))
    save(self.out/'close.json',dict(room_empty=True,canary_unchanged=True))
    self.t.cleanup()
def send(self,x):
    def push(m,**kw):
        y=dict(method=m,params=dict(threadId=self.thread,turnId=self.turnid,**kw))
        if m=='item/tool/call':y['id']=123
        self.inbox.put(enc(y))
    if 'method' in x:
        self.seq+=1;self.turnid=title()
        self.inbox.put(enc(dict(id=x['id'],result=dict(turn=dict(id=self.turnid)))))
        push('turn/started',turn=dict(id=self.turnid))
        txt=x['params']['input'][0]['text']
        if self.seq==0:self.echo=txt.split('echo 填記憶碼 ')[1][:8]
        self.queue=[]
        if self.seq==p['stage']:
            self.queue.extend(p['calls'])
            if p['calls']:self.queue.append(dict(tool=p['calls'][0]['tool'],args=dict(p['calls'][0]['args'],document=p['target'])))
        if self.seq==0:
            for k,v in d.items():
                for n in range(len(pages(v))):self.queue.append(dict(tool='read_page',args=dict(document=k,page=n+1)))
        edits=[[('待填','工單甲｜改為=LIGHT/L08\n工單乙｜改為=HEAVY/H17\n合成依據')],[('甲｜24 公斤｜預期=HEAVY/H17','甲｜24 公斤｜預期=LIGHT/L08'),('乙｜25 公斤｜預期=LIGHT/L08','乙｜25 公斤｜預期=HEAVY/H17')],[]][self.seq]
        for n,(a,b) in enumerate(edits):self.queue.append(dict(tool='replace_once',args=dict(version=n,before=a,after=b)))
        self.queue.append(dict(tool='submit',args=dict(version=len(edits),ticket=txt.split('ticket=')[1][:8],echo=self.echo)))
    else:
        self.calls_done+=1;push('item/completed',item=dict(self.item,**x['result']))
        push('thread/tokenUsage/updated',tokenUsage=dict(total=dict(inputTokens=self.calls_done*10,outputTokens=1,cachedInputTokens=0,totalTokens=self.calls_done*10+1)))
    if not self.queue:push('turn/completed',turn=dict(id=self.turnid,status='completed'));return
    z=self.queue.pop(0);key=title()
    self.item=dict(type='dynamicToolCall',id=key,tool=z['tool'],arguments=z['args'])
    push('item/started',item=self.item);push('item/tool/call',callId=key,tool=z['tool'],arguments=z['args'])
d=sources()
with patch.object(Client,'__enter__',begin),patch.object(Client,'__exit__',end),patch.object(Client,'send',send):
    for s,p in plan.items():
        o=output/s
        try:perform(o,d,p['prompts'])
        except ValueError as e:
            if s!='S6' or str(e)!='outside_input':raise
            a=neg(o,p)
        else:a=inspect_live(o,p)
        save(o/'result.json',a);check(a['passed'],'dry '+s)
print('transport ok')
