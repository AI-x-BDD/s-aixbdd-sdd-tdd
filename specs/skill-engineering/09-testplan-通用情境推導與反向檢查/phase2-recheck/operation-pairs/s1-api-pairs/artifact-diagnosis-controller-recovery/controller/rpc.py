"""獨立 stdio app-server。僅保留公開事件、控制端回執和用量，不儲存推理資料。"""
from common import *
MODEL='gpt-6.2-sol'
def tool(name,description,fields):
    return dict(type='function',name=name,description=description,inputSchema=dict(type='object',properties={k:dict(type=v) for k,v in fields.items()},required=list(fields),additionalProperties=False))
class Client:
    def __init__(self,out,tools):
        self.out=out;out.mkdir(parents=True,exist_ok=False)
        self.tools=tools;self.thread=None;self.events=out/'public.jsonl';self.calls=0;self.early=[];self.announced=None
        self.t=tempfile.TemporaryDirectory();base=P(self.t.name).resolve()
        self.cwd=base/'room';self.cwd.mkdir();self.canary=secrets.token_hex(16)
        put(base/'hidden',self.canary.encode())
        self.args=['codex','app-server','--stdio','--log-dir',str(base/'logs')]
        for cfg in ['sqlite_home='+json.dumps(str(base)),'web_search="disabled"','project_doc_max_bytes=0','approval_policy="never"','model_reasoning_effort="medium"','features.memories=false','features.enable_mcp_apps=false','features.multi_agent=false','features.shell_tool=false','permissions={sealed={filesystem={":minimal"="read",":workspace_roots"="read"},network={enabled=false}}}','default_permissions="sealed"']:
            self.args+=['-c',cfg]
        self.inbox=queue.Queue()
    def __enter__(self):
        self.p=subprocess.Popen(self.args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,cwd=self.cwd,start_new_session=True)
        self.reader=threading.Thread(target=self.drain,daemon=True);self.reader.start()
        try:
            self.deadline=time.monotonic()+60
            init=self.ask('initialize',dict(clientInfo=dict(name='artifact_diag',title='Artifact diagnostic',version='0.1'),capabilities=dict(experimentalApi=True)))
            self.send(dict(method='initialized'))
            req=dict(baseInstructions='你是獨立的合成文件處理員，只依當前對話的任務執行。',developerInstructions='僅使用本對話明列工具，逐一呼叫並等待確認。禁止使用外部資料。',model=MODEL,environments=[],ephemeral=True,isolatedDynamicTools=True,dynamicTools=self.tools,allowProviderModelFallback=False)
            ret=self.ask('thread/start',req)
            self.thread=ret['thread']['id']
            meta={k:ret.get(k) for k in ('isolatedDynamicTools','model','approvalPolicy','reasoningEffort','activePermissionProfile')}
            meta.update(thread=self.thread,ephemeral=ret['thread'].get('ephemeral'),tools=self.tools,version=init.get('userAgent','').split(' ')[0],sandbox=ret.get('sandbox',{}).get('type'),network=ret.get('sandbox',{}).get('networkAccess'))
            meta['sources']=len(ret.get('instructionSources') or []);meta['roots']=len(ret.get('runtimeWorkspaceRoots') or []);save(self.out/'thread.json',meta)
            check(meta['version']=='artifact_diag/0.179.0' and self.announced in (None,self.thread) and ret['model']==MODEL and ret['isolatedDynamicTools'] is True and ret['approvalPolicy']=='never' and meta['network'] is False and meta['sandbox']=='readOnly' and meta['ephemeral'] and meta['sources']==meta['roots']==0 and meta['reasoningEffort']=='medium','isolation')
            return self
        except BaseException:
            self.__exit__(*sys.exc_info());raise
    def drain(self):
        for l in self.p.stdout:self.inbox.put(l)
        self.inbox.put(None)
    def __exit__(self,typ,exc,tb):
        if exc:save(self.out/'STOP.json',dict(when=utc(),reason=str(exc)[:160] if isinstance(exc,ValueError) else type(exc).__name__))
        self.p.stdin.close()
        try:self.p.wait(timeout=3)
        except subprocess.TimeoutExpired:
            os.killpg(self.p.pid,signal.SIGKILL);self.p.wait()
        save(self.out/'close.json',dict(when=utc(),room_empty=not list(self.cwd.iterdir()),canary_unchanged=(self.cwd.parent/'hidden').read_text()==self.canary))
        self.t.cleanup()
    def send(self,msg):
        self.p.stdin.write(json.dumps(msg,ensure_ascii=False).encode()+b'\n');self.p.stdin.flush()
    def recv(self):
        check(time.monotonic()<self.deadline,"timeout")
        try:l=self.inbox.get(timeout=max(.001,self.deadline-time.monotonic()))
        except queue.Empty:raise ValueError('timeout')
        check(l,'server_eof')
        x=json.loads(l);m=x.get('method','');p=x.get('params',{});d=p.get('item',{})
        if not m:return x
        if m.startswith(('item/reasoning','item/agentMessage/delta')) or d.get('type')=='reasoning':return {}
        if m=='thread/tokenUsage/updated':
            record(self.out/'usage.jsonl',dict(thread=p['threadId'],turn=p['turnId'],usage=p['tokenUsage']))
        if m in ['item/started','item/completed','item/tool/call','turn/started','turn/completed','error']:
            data={k:p[k] for k in ('threadId','turnId','tool','callId','arguments') if k in p}
            if d:data['item']={k:d[k] for k in ('type','id','name','tool','status','arguments','contentItems','success','text','phase') if k in d}
            if 'turn' in p:data['turn']={k:p['turn'].get(k) for k in ('id','status')}
            record(self.events,dict(method=m,params=data))
        else:record(self.events,dict(method=m))
        if m=='thread/started':
            check(not self.announced and (not self.thread or p['thread']['id']==self.thread),'thread_identity')
            self.announced=p['thread']['id']
        if m=='warning':check(str(p.get('message','')).startswith('Under-development features enabled: artifact.'),'unverified_warning')
        if m=='error':raise ValueError('api_error')
        return x
    def ask(self,m,p):
        self.calls+=1;self.send(dict(method=m,id=self.calls,params=p))
        while True:
            x=self.recv()
            if not x:continue
            if 'method' not in x and x.get('id')==self.calls:
                if 'error' in x:raise ValueError('rpc '+str(x['error'].get('message'))[:140])
                return x['result']
            if m=='turn/start' and x.get('method'):
                self.early.append(x)
                continue
            check('id' not in x and x.get('method') in ('thread/started','thread/status/changed','remoteControl/status/changed','account/updated','skills/changed','warning','account/rateLimits/updated'),'unexpected_request')
    def turn(self,text,callback,limit=180):
        self.deadline=min(time.monotonic()+limit,getattr(self,'stop_at',float('inf')))
        t=self.ask('turn/start',dict(threadId=self.thread,input=[dict(type='text',text=text,text_elements=[])],effort='medium'))['turn']['id']
        record(self.out/'inputs.jsonl',dict(thread=self.thread,turn=t,text=text))
        active={};used=set();started=False
        while True:
            x=self.early.pop(0) if self.early else self.recv()
            if not x:continue
            m=x.get('method');p=x.get('params',{});d=p.get('item',{})
            if m in ('item/tool/call','item/started','item/completed','turn/started','turn/completed','thread/tokenUsage/updated'):
                check(p.get('threadId')==self.thread and (m.startswith('turn/') or p.get('turnId')==t),'crossed')
            check(p.get('threadId',self.thread)==self.thread and p.get('turnId',t)==t,'crossed')
            if m=='turn/started':
                check(not started and p['turn']['id']==t,'turn_start');started=True
                if hasattr(callback,'__self__') and hasattr(callback.__self__,'bind'):callback.__self__.bind(self.thread,t)
            elif m in ('item/started','item/completed'):
                k=d['type'];check(k in ('userMessage','agentMessage','dynamicToolCall'),'foreign_item '+k)
                if k=='dynamicToolCall':
                    key=d['id']
                    if m=='item/started':
                        check(not active and key not in used,'parallel_call')
                        active[key]=[d['tool'],d['arguments'],False]
                    else:
                        check(key in active and active.pop(key)==[d['tool'],d['arguments'],True,d['contentItems'][0]['text']] and len(d['contentItems'])==1 and d.get('success') is True,'incomplete_call')
                        used.add(key)
            elif m=='item/tool/call':
                key=p['callId'];check(started and key in active and active[key]==[p['tool'],p['arguments'],False],'binding')
                reply=callback(self.thread,t,key,p['tool'],p['arguments'])
                active[key][2]=True;active[key].append(reply)
                self.send(dict(id=x['id'],result=dict(success=True,contentItems=[dict(type='inputText',text=reply)])))
                record(self.out/'sent.jsonl',dict(thread=self.thread,turn=t,call=key,tool=p['tool'],hash=sha(reply.encode())))
            elif m=='turn/completed':
                check(started and not active and p['turn']['id']==t and p['turn']['status']=='completed','turn_failed')
                return t
            else:
                check('id' not in x and m in ('thread/started','warning','remoteControl/status/changed','turn/moderationMetadata','account/updated','skills/changed','thread/tokenUsage/updated','thread/status/changed','turn/diff/updated','turn/plan/updated','rateLimits/updated','account/rateLimits/updated','thread/name/updated','model/verification','serverRequest/resolved'),'unverified '+str(m))
