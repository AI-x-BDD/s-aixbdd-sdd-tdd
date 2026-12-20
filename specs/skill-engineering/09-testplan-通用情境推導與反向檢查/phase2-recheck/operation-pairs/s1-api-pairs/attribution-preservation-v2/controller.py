"""Codex CLI JSONL 控制器。工具、命令分別配對，唯有命令可進入評分材料。"""
from boundary import Boundary, classify, body, delivery, reader, FILES, NEXT, args
from core import *
import signal, threading

def tag(value):
    if value is None:return None
    if isinstance(value,str) and re.fullmatch('[a-z][a-z0-9_]*(?:[.][a-z_]+)?',value) and len(value)<=48:
        return value
    return 'redacted'

class Rejected(Exception): pass

class Stream:
    def __init__(self,out,boundary=None):
        self.out=out
        self.w=boundary
        self.calls={};self.commands={};self.seen=set()
        self.stage='new';self.seq=0;self.pending=None
        self.usage=[];self.session=None;self.reason='initial';self.failed=False
        self.replies=[];self.activity=0;self.completed=[]
        require(not (out/'stream.jsonl').exists() and not (out/'STOP.json').exists(),'不可重用')
    def expect(self,ok,reason):
        self.reason=reason
        if not ok:raise Rejected(reason)
    def audit(self,meta,result):
        row=dict(meta,result=result,phase=self.w.phase if self.w else 'grader',
                 waiting=self.w.waiting if self.w else False,tools=len(self.calls),commands=len(self.commands))
        with (self.out/'stream.jsonl').open('a') as f:
            print(json.dumps(row,ensure_ascii=False),file=f,flush=True)
            os.fsync(f.fileno())
        return row
    def feed(self,line):
        if self.failed:raise Rejected('stopped')
        self.seq+=1
        m=dict(seq=self.seq,utc=utc(),ns=time.monotonic_ns(),event='eof' if line is None else 'invalid')
        try:
            if line is None:
                self.expect(self.stage=='done','incomplete_turn')
                if self.w:
                    self.reason='boundary_close'
                    self.w.close();classify(self.w.events)
                self.stage='closed'
            else:
                self.reason='invalid_json'
                x=json.loads(line)
                self.expect(isinstance(x,dict),'invalid_object')
                typ=x.get('type');m['event']=tag(typ)
                d=x.get('item',{})
                self.expect(isinstance(d,dict),'invalid_item')
                m.update(item=tag(d.get('type')),status=tag(d.get('status')),tool=tag(d.get('tool')))
                if isinstance(d.get('id'),str):m['id_hash']=sha(d['id'].encode())[:16]
                self.dispatch(typ,x,d)
            self.audit(m,'accepted')
        except Exception as error:
            self.failed=True
            m.update(reason=self.reason,exception=type(error).__name__,state=self.stage)
            if self.reason.startswith('boundary') and isinstance(error,ValueError) and re.fullmatch('[\u4e00-\u9fff]+',str(error)):
                m['detail']=str(error)
            row=self.audit(m,'rejected')
            save(self.out/'STOP.json',row)
            raise Rejected(self.reason) from None
    def dispatch(self,typ,x,d):
        if typ=='thread.started':
            self.expect(self.stage=='new' and isinstance(x.get('thread_id'),str) and x['thread_id'],'thread_order')
            self.session=sha(x['thread_id'].encode());self.stage='thread';return
        if typ=='turn.started':
            self.expect(self.stage=='thread','turn_order');self.stage='running';return
        self.expect(self.stage=='running','outside_turn')
        if typ=='turn.completed':
            self.expect(not self.calls and not self.commands and not self.pending,'unpaired_events')
            if self.w:self.expect(not self.w.waiting and not self.w.active,'missing_read')
            if x.get('usage'):self.usage.append(x['usage'])
            self.stage='done';return
        self.expect(typ in ('item.started','item.completed'),'unsupported_event')
        k=d.get('type');i=d.get('id');start=typ=='item.started'
        if k=='reasoning':return
        self.expect(isinstance(i,str) and i,'invalid_id')
        if start or k=='agent_message':
            self.expect(i not in self.seen,'duplicate_id');self.seen.add(i)
        if k=='agent_message':
            self.expect(not start and isinstance(d.get('text'),str) and not self.pending,'public_order')
            if self.w:self.w.take(typ,d)
            else:
                self.replies.append(d['text'])
                save(self.out/('message-%04d.json'%len(self.replies)),dict(text=d['text'],phase=d.get('phase')))
            return
        if k=='tool_call':
            self.expect(d.get('tool') in ('exec','wait'),'unsupported_tool')
            if start:
                self.expect(not self.pending,'overlap_handoff')
                self.calls[i]=(d['tool'],self.activity)
            else:
                self.expect(i in self.calls and self.calls[i][0]==d['tool'],'tool_pair')
                tool,before=self.calls.pop(i)
                self.expect(self.activity>before or self.commands,'empty_tool')
                if self.pending and not self.calls:
                    self.reason='boundary_transition'
                    self.w.take('item.completed',self.pending);self.pending=None
            return
        self.expect(k=='command_execution','unsupported_item')
        self.expect(not self.pending,'overlap_handoff')
        self.expect(isinstance(d.get('command'),str) and d['command'],'command_shape')
        if start:
            self.expect(self.calls and d.get('status')=='in_progress' and d.get('exit_code') is None,'command_start')
            self.commands[i]=d['command']
        else:
            self.expect(i in self.commands and self.commands.pop(i)==d['command'],'command_pair')
            code=d.get('exit_code')
            self.expect(type(code)==int and d.get('status')==('completed' if code==0 else 'failed') and isinstance(d.get('aggregated_output'),str),'command_status')
        if not start:self.completed.append((sha(d['command'].encode()),code,sha(d['aggregated_output'].encode())))
        self.activity+=1
        if self.w:
            self.reason='boundary_start' if start else 'boundary_end'
            # 不將工具外殼當成命令。交接命令及其外殼都結束才可放行。
            if not start and self.w.active[i][1]!='work' and self.calls:
                self.expect(len(self.calls)==1 and not self.commands,'overlap_handoff')
                self.pending=d
            else:self.w.take(typ,d)

def timeout_end(stream,rc,trigger,deadline):
    require(stream.w and trigger>=deadline and rc==-signal.SIGKILL and stream.stage=='running','逾時來源不明')
    require(not (stream.calls or stream.commands or stream.pending or stream.w.active or stream.w.waiting),'逾時尚有事件')
    stream.w.close()
    classify(stream.w.events)
    stream.stage='timeout'

def execute(r,out,msg,env,inst=None,timeout=120):
    """一個全新的暫時工作階段。每次只允許空白輸出目錄。"""
    out.mkdir(parents=True,exist_ok=False)
    w=Boundary(r,out,stamp(r),inst) if inst is not None else None
    stream=Stream(out,w);timed=threading.Event()
    save(out/'started.json',dict(utc=utc(),initial=stamp(r),mode='actor' if w else 'grader'))
    with tempfile.TemporaryFile() as err:
        child=subprocess.Popen(args(w is not None)+[msg],cwd=r,env=env,stdout=subprocess.PIPE,
            stdin=subprocess.DEVNULL,stderr=err,start_new_session=True)
        save(out/'child.json',dict(pid=child.pid,utc=utc()))
        def stop():
            if child.poll() is None:
                try:os.killpg(child.pid,signal.SIGKILL)
                except ProcessLookupError:pass
        trigger=[];deadline=time.monotonic_ns()+int(timeout*1e9)
        def expire():
            if child.poll() is None:
                trigger.append(time.monotonic_ns());timed.set();stop()
        timer=threading.Timer(timeout,expire);timer.start()
        try:
            for line in child.stdout:stream.feed(line)
            rc=child.wait()
            if timed.is_set():
                save(out/'timeout.json',dict(deadline=deadline,trigger=trigger,exit=rc,eof=time.monotonic_ns(),last=stream.seq))
                timeout_end(stream,rc,trigger[0],deadline)
            else:
                stream.feed(None)
                require(rc==0,'程序退出異常')
            save(out/'command-hashes.json',stream.completed)
            if w:save(out/'index.json',classify(w.events))
            else:require(stamp(r)==read(out/'started.json')['initial'],'唯讀工作區改變')
        except BaseException as exc:
            if not (out/'STOP.json').exists():
                save(out/'STOP.json',dict(seq=stream.seq,utc=utc(),state=stream.stage,reason='process_failure',exception=type(exc).__name__))
            raise
        finally:
            timer.cancel();stop();child.wait();err.seek(0)
            save(out/'run.json',dict(utc=utc(),session=stream.session,exit=child.returncode,
                timeout=timed.is_set(),usage=stream.usage,stderr=sha(err.read()),state=stream.stage))
    return stream
