"""提交呼叫定義首次性；工具不接受路徑。暫稿可編輯，提交後只許查收據。"""
from rpc import *
NAMES=('decision.md','review.md','final.md')
TOOLS=[tool('inspect_part','讀目前暫稿第 part 段，從 1 開始。',{'part':'integer'}),
       tool('replace_once','僅修改目前暫稿，before 必須唯一。回傳新版本。',{'version':'integer','before':'string','after':'string'}),
       tool('submit','正式且不可撤銷地提交本階段的完整指定版本。echo 填記憶碼，ticket 填本輪票號。',{'version':'integer','echo':'string','ticket':'string'}),
       tool('receipt','只讀已封存收據，不會再提交。',{})]
def title():return secrets.token_hex(4)
def chunks(text):return text.split('\n---段界---\n')
class Vault:
    def __init__(self,path,thread,original,echo):
        self.path=path;path.mkdir(parents=True,exist_ok=False)
        self.thread=thread;self.original=original;self.echo=echo;self.stage=0;self.state='ready'
        self.lock=threading.RLock();self.turns=[];self.receipts=[];self.ids=set()
        save(path/'origin.json',dict(thread=thread,utc=utc(),hash=sha(original.encode())))
        put(path/'original.md',original.encode())
    def valid(self):
        for i,v in enumerate(self.receipts):
            f=self.path/NAMES[i]
            check(get(self.path/(f.name+'.receipt'))==v and digest(f)==v['hash'],'seal_changed')
    def release(self):
        with self.lock:
            self.valid()
            check(self.state=='ready' and self.stage<3 and len(self.receipts)==self.stage,'early_release')
            self.ticket=title();self.state='active';self.turnid=None;self.version=0
            self.text=('待填' if self.stage==0 else self.original if self.stage==1 else (self.path/NAMES[1]).read_bytes().decode())
            self.journal('release',ticket=self.ticket,base=sha(self.text.encode()))
            return self.ticket
    def journal(self,event,**v):record(self.path/'timeline.jsonl',dict(event=event,thread=self.thread,stage=self.stage,**v))
    def bind(self,thread,turn):
        check(thread==self.thread and self.state=='active' and turn and turn not in self.turns and self.turnid is None,'bind')
        self.turnid=turn
    def call(self,thread,turn,key,op,args):
        with self.lock:
            check(thread==self.thread and turn and turn not in self.turns and key not in self.ids,'identity')
            check(self.state in ('active','sealed') and self.turnid==turn,'stage')
            self.ids.add(key);self.turnid=turn
            if op=='receipt':
                check(self.state=='sealed' and not args,'receipt');self.valid()
                return json.dumps(self.receipts[-1])
            if op=='submit':
                self.journal('attempt',turn=turn,call=key,version=args.get('version'))
                put(self.path/('attempt-%d'%self.stage),enc(dict(thread=thread,turn=turn,call=key,arguments=args)))
            check(self.state=='active','already_sealed')
            spec=next((v for v in TOOLS if v['name']==op),None)
            check(spec and set(args)==set(spec['inputSchema']['required']),'denied')
            if op=='inspect_part':
                n=args['part'];parts=chunks(self.text)
                check(type(n)==int and 1<=n<=len(parts),'range')
                self.journal('read',turn=turn,part=n,version=self.version,hash=sha(parts[n-1].encode()))
                return parts[n-1]
            check(type(args['version'])==int and args['version']==self.version,'stale')
            if op=='replace_once':
                old,new=args['before'],args['after']
                check(isinstance(old,str) and old and isinstance(new,str) and self.text.count(old)==1,'edit')
                self.text=self.text.replace(old,new);self.version+=1
                self.journal('draft',turn=turn,call=key,version=self.version,hash=sha(self.text.encode()))
                return '新版本 '+str(self.version)
            check(op=='submit' and args['ticket']==self.ticket and args['echo']==self.echo,'challenge')
            b=self.text.encode();check(b.strip() and self.text!='待填','missing')
            f=self.path/NAMES[self.stage]
            put(f,b);check(digest(f)==sha(b),'write')
            v=dict(utc=utc(),thread=thread,turn=turn,call=key,stage=self.stage,hash=sha(b),bytes=len(b),version=self.version)
            save(self.path/(f.name+'.receipt'),v)
            self.receipts.append(v);self.state='sealed';self.valid();self.journal('sealed',turn=turn,call=key,hash=v['hash'])
            return '已封存 '+v['hash']
    def complete(self,t):
        with self.lock:
            check(self.state=='sealed' and self.turnid==t and t not in self.turns,'missing_or_wrong_turn')
            self.valid();self.journal('close',turn=t)
            self.turns.append(t);self.stage+=1;self.state='ready' if self.stage<3 else 'done'
def logrows(f):return [json.loads(l) for l in f.read_text().splitlines()]
