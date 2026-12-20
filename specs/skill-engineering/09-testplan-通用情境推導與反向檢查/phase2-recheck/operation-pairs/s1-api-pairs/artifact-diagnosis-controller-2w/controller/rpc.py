"""2W 離線版。所有傳輸只能由合成事件提供。"""
from stop import *
MODEL='gpt-6.2-sol'
def tool(name,description,fields):
    return dict(type='function',name=name,description=description,inputSchema=dict(type='object',properties={k:dict(type=v) for k,v in fields.items()},required=list(fields),additionalProperties=False))
class Client:
    def __init__(self,out,tools):
        self.batch=CURRENT.get() or Batch(None,None)
        self.batch.guard()
        check(self.batch.active is None,'reentry')
        self.out=out
        out.mkdir(parents=True,exist_ok=False)
        self.tools=tools
        self.thread=None
        self.events=out/'public.jsonl'
        self.calls=0
        self.early=[]
        self.announced=None
        self.inbox=queue.Queue()
        self.t=tempfile.TemporaryDirectory(dir=out)
        self.reset()

    def reset(self):
        self.batch.active=self
        self.meter=Meter(ZERO)
        self.serial=0
        self.current=None
        self.finished=set()
        self.entered=False

    def __enter__(self):
        self.batch.guard()
        check(not self.entered and self.batch.wire is not None,'offline')
        self.entered=True
        self.batch.sessions+=1
        try:
            self.batch.wire.open(self)
            meta=get(self.out/'thread.json')
            check(meta.get('thread')==self.thread and self.thread and meta.get('simulation') is True and
                  meta.get('tools')==self.tools and meta.get('version')=='artifact_diag/0.179.0' and
                  meta.get('model')==MODEL and meta.get('approvalPolicy')=='never' and
                  meta.get('reasoningEffort')=='medium' and meta.get('sandbox')=='readOnly' and
                  meta.get('network') is False and meta.get('isolatedDynamicTools') is True and
                  meta.get('ephemeral') is True and meta.get('sources')==meta.get('roots')==0,'isolation')
            return self
        except BaseException as err:
            self.__exit__(type(err),err,None)
        raise ValueError('stopped') from None

    def __exit__(self,typ,exc,tb):
        if typ:self.batch.stop(dict(source='exit',kind=reason(exc),seq=self.serial))
        try:
            self.batch.wire.close(self)
            save(self.out/'close.json',dict(room_empty=True,canary_unchanged=True,simulation=True))
        except BaseException:
            self.batch.stop(dict(source='close',kind='local_failure',seq=self.serial))
        finally:
            try:self.t.cleanup()
            except BaseException:self.batch.stop(dict(source='cleanup',kind='local_failure',seq=self.serial))
            self.batch.active=None
        if self.batch.first:raise ValueError('stopped') from None

    def send(self,msg):
        self.batch.guard()
        check(self.entered and self.batch.active is self,'stopped')
        self.batch.writes+=1
        try:self.batch.wire.write(self,msg)
        except BaseException as err:code=self.abort(err)
        else:return
        raise ValueError(code) from None

    def recv(self):
        self.batch.guard()
        check(time.monotonic()<self.deadline,'timeout')
        try:line=self.inbox.get(timeout=max(.001,self.deadline-time.monotonic()))
        except queue.Empty:raise ValueError('timeout') from None
        check(line,'server_eof')
        self.serial+=1
        x=json.loads(line)
        m=x.get('method')
        p=obj(x.get('params'))
        t=obj(p.get('turn'))
        source=('rpc' if 'error' in x else 'async' if m=='error' else
                'failed_turn' if m=='turn/completed' and t.get('status')!='completed' else None)
        if source:
            info=failure(source,x if source=='rpc' else p,self.thread,self.current,self.serial)
            if source=='rpc':
                info['requestMatch']=x['id']==self.calls if type(x.get('id')) is int else None
            self.batch.stop(info)
            raise ValueError('stopped')
        if m is None:return x
        if m in ('turn/started','turn/completed') and self.current:
            check(t.get('id')==self.current,'crossed')
        if m in ('account/rateLimits/updated','rateLimits/updated'):
            try:record(self.out/'limits.jsonl',dict(seq=self.serial,**rate(p)))
            except BaseException:
                self.batch.writeFailed=True
                self.batch.stop(dict(source='diagnostic',kind='write_failed',seq=self.serial))
                raise ValueError('stopped') from None
        if m=='warning':check(str(p.get('message','')).startswith('Under-development features enabled: artifact.'),'unverified_warning')
        if m=='thread/started':
            check(not self.announced and p['thread']['id']==self.thread,'thread_identity')
            self.announced=self.thread
        d=obj(p.get('item'))
        if m.startswith(('item/reasoning','item/agentMessage/delta')) or (m in ('item/started','item/completed') and d.get('type')=='reasoning'):return {}
        if m=='thread/tokenUsage/updated':
            self.meter.count+=1
            check(p.get('threadId')==self.thread and (self.current is None or p.get('turnId')==self.current),'crossed')
        x['_seq']=self.serial
        return x

    def ask(self,m,p):
        self.batch.guard()
        try:
            self.calls+=1
            self.batch.attempted=self.batch.sent=True
            self.send(dict(method=m,id=self.calls,params=p))
            while True:
                x=self.recv()
                if not x:continue
                if 'method' not in x:
                    check(type(x.get('id')) is int and x['id']==self.calls,'identity')
                    return x['result']
                check(m=='turn/start','unexpected_request')
                self.early.append(x)
        except BaseException as err:
            code=self.abort(err)
        raise ValueError(code) from None

    def abort(self,err):
        code=reason(err)
        self.batch.stop(dict(source='local',kind=code,seq=self.serial))
        return code

    def turn(self,text,callback,limit=180):
        self.batch.guard()
        try:
            self.current=None
            self.meter=Meter(self.meter.latest)
            return self._turn(text,callback,limit)
        except BaseException as err:
            code=self.abort(err)
        raise ValueError(code) from None

    def project(self,m,p,d,seq):
        if m=='thread/tokenUsage/updated':
            usage=self.meter.observe(p['tokenUsage'],seq)
            record(self.out/'usage.jsonl',dict(thread=self.thread,turn=self.current,usage=usage,seq=seq,duplicate=self.meter.identical))
        if m not in ('item/started','item/completed','item/tool/call','turn/started','turn/completed'):return
        data={'threadId':self.thread,'turnId':self.current}
        if m=='item/tool/call':
            data.update({k:p[k] for k in ('tool','callId','arguments')})
        if m in ('item/started','item/completed'):
            check(d['type'] in ('userMessage','agentMessage','dynamicToolCall'),'unexpected_request')
            data['item']={'type':d['type']}
            if d['type']=='dynamicToolCall':
                data['item'].update({k:d[k] for k in ('id','tool','arguments','success') if k in d})
            if d.get('type')=='dynamicToolCall' and m=='item/completed':
                data['item']['contentItems']=[dict(text=d['contentItems'][0]['text'])]
        if m.startswith('turn/'):
            check(p['turn']['id']==self.current,'crossed')
            data['turn']=dict(id=self.current,status='completed' if m=='turn/completed' else None)
        if m.startswith('item/'):self.meter.activity=seq
        record(self.events,dict(method=m,params=data,seq=seq))

    def _turn(self,text,callback,limit):
        self.deadline=min(time.monotonic()+limit,getattr(self,'stop_at',float('inf')))
        t=self.ask('turn/start',dict(threadId=self.thread,input=[dict(type='text',text=text,text_elements=[])],effort='medium'))['turn']['id']
        check(type(t) is str and t and t not in self.finished,'identity')
        self.current=t
        record(self.out/'inputs.jsonl',dict(thread=self.thread,turn=t,text=text))
        active={};used=set();started=False
        while True:
            x=self.early.pop(0) if self.early else self.recv()
            if not x:continue
            m=x.get('method');p=x.get('params',{});d=p.get('item',{})
            if m in ('item/tool/call','item/started','item/completed','turn/started','turn/completed','thread/tokenUsage/updated'):
                check(p.get('threadId')==self.thread and (m.startswith('turn/') or p.get('turnId')==t),'crossed')
            check(p.get('threadId',self.thread)==self.thread and p.get('turnId',t)==t,'crossed')
            if m in ('item/started','item/completed','item/tool/call','thread/tokenUsage/updated'):check(started,'turn_start')
            if m!='item/completed':self.project(m,p,d,x['_seq'])
            if m=='turn/started':
                check(not started and p['turn']['id']==t,'turn_start');started=True
                if hasattr(callback,'__self__') and hasattr(callback.__self__,'bind'):callback.__self__.bind(self.thread,t)
            elif m in ('item/started','item/completed'):
                k=d['type'];check(k in ('userMessage','agentMessage','dynamicToolCall'),'unexpected_request')
                if k=='dynamicToolCall':
                    key=d['id']
                    if m=='item/started':
                        check(not active and key not in used,'parallel_call')
                        active[key]=[d['tool'],d['arguments'],False]
                    else:
                        check(key in active and active.pop(key)==[d['tool'],d['arguments'],True,d['contentItems'][0]['text']] and len(d['contentItems'])==1 and d.get('success') is True,'incomplete_call')
                        used.add(key)
                if m=='item/completed':self.project(m,p,d,x['_seq'])
            elif m=='item/tool/call':
                key=p['callId'];check(started and key in active and active[key]==[p['tool'],p['arguments'],False],'binding')
                self.batch.guard()
                self.batch.callbacks+=1
                reply=callback(self.thread,t,key,p['tool'],p['arguments'])
                active[key][2]=True;active[key].append(reply)
                self.send(dict(id=x['id'],result=dict(success=True,contentItems=[dict(type='inputText',text=reply)])))
                record(self.out/'sent.jsonl',dict(thread=self.thread,turn=t,call=key,tool=p['tool'],hash=sha(reply.encode())))
            elif m=='turn/completed':
                check(started and not active and p['turn']['id']==t and p['turn']['status']=='completed','turn_failed')
                summary=self.meter.summary(True)
                record(self.out/'turns.jsonl',dict(index=len(self.finished),**summary))
                self.finished.add(t)
                self.batch.partial=self.meter.latest['totalTokens']
                self.batch.sent=False
                return t
            else:
                check('id' not in x and m in ('thread/started','warning','remoteControl/status/changed','turn/moderationMetadata','account/updated','skills/changed','thread/tokenUsage/updated','thread/status/changed','turn/diff/updated','turn/plan/updated','rateLimits/updated','account/rateLimits/updated','thread/name/updated','model/verification','serverRequest/resolved'),'unverified new_event')
