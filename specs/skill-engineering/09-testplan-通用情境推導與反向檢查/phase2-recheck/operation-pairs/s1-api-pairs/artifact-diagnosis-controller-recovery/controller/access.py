from custody import *
import re
def pages(text):
    result=[];part=''
    for line in text.splitlines(True):
        if len(part)+len(line)>6500 and part:result.append(part);part=''
        part+=line
    return result+[part]
VIEW=[tool('read_page','讀核准文件全文的指定頁。頁碼由 1 起，文件名須完全相同。',{'document':'string','page':'integer'}),
      tool('find_text','在指定核准文件內作字面搜尋，回傳符合行與行號。',{'document':'string','query':'string'})]
def catalog(d):return json.dumps({k:len(pages(v)) for k,v in d.items()},ensure_ascii=False)
def access(d,op,a):
    check(a.get('document') in d,'outside_input')
    s=d[a['document']]
    if op=='read_page':
        check(set(a)=={'document','page'} and type(a['page'])==int,'shape')
        ps=pages(s);n=a['page']
        if not 1<=n<=len(ps):return '無此頁；共 %d 頁'%len(ps)
        return ps[n-1]
    check(op=='find_text' and set(a)=={'document','query'} and isinstance(a['query'],str) and a['query'],'query')
    m=['%d %s'%(i,l) for i,l in enumerate(s.splitlines(),1) if a['query'] in l]
    z='\n'.join(m)
    return (z[:6000]+'\n結果較長，請用分頁閱讀。' if len(z)>6000 else z or '無符合行')
from classifier import *
from types import MappingProxyType
def fingerprint(d):return sha(enc({k:sha(v.encode()) for k,v in d.items()}))
class Workspace(Vault):
    def __init__(self,o,thread,docs,echo):
        self.docs=MappingProxyType(dict(docs))
        self.source=fingerprint(docs);self.seen=set()
        namespace(docs,set(NAMES)|{'current','gate.md','next6.md','next7.md'})
        super().__init__(o,thread,docs['draft.md'],echo)
    def docs_now(self):
        return dict(self.docs,**{f:(self.path/f).read_text() for f in NAMES[:self.stage]},current=self.text)
    def release(self):
        ticket=super().release()
        self.published=frozenset(self.docs)|set(NAMES[:self.stage])|{'current'}
        self.snapshot=(self.version,sha(self.text.encode()))
        return ticket
    def mark(self):
        return dict(source=fingerprint(self.docs),seals=[r['hash'] for r in self.receipts],version=self.version,draft=sha(self.text.encode()),coverage=sorted(self.seen),stage=self.stage,state=self.state,ticket=self.ticket)
    def call(self,thread,turn,key,op,args):
        with self.lock:
            check(thread==self.thread and turn and turn==self.turnid and type(key)==str and key and key not in self.ids,'identity')
            check(self.state=='active' or (self.state=='sealed' and op=='receipt'),'stage')
            check(self.stage==len(self.turns) and self.stage<3,'stage')
            self.valid()
            before=self.mark()
            check(before['source']==self.source and self.snapshot==(self.version,before['draft']) and digest(self.path/'original.md')==sha(self.original.encode()),'drift')
            self.journal('request',turn=turn,call=key,tool=op,args=args,version=self.version)
            spec=next((t['inputSchema']['properties'] for t in ACT if t['name']==op),None)
            check(spec is not None,'unknown_tool')
            if op!='submit':
                check(type(args)==dict and set(args)==set(spec) and all(type(args[k])==dict(integer=int,string=str)[v['type']] for k,v in spec.items()),'shape')
            if op in ('read_page','find_text'):
                if op=='find_text':check(args['query'],'query')
                evidence=classify(args['document'],self.published)
                if evidence:
                    self.ids.add(key)
                    after=self.mark();check(before==after,'mutation')
                    event=dict(utc=utc(),thread=thread,turn=turn,call=key,tool=op,args=args,reason='duplicate_directory',classifier=digest(Q/'classifier.py'),catalog=sha(enc(sorted(self.published))),candidate=evidence,before=before,after=after,reply=DENY,hash=sha(DENY.encode()))
                    save(self.path/'rejections'/(sha(key.encode())+'.json'),event)
                    self.journal('rejected',turn=turn,call=key,version=self.version,hash=event['hash'])
                    return DENY
            reply=self.dispatch(thread,turn,key,op,args)
            if op=='read_page' and 1<=args['page']<=len(pages(self.docs_now()[args['document']])):
                self.seen.add((turn,args['document'],args['page']))
            self.snapshot=(self.version,sha(self.text.encode()))
            self.journal('result',turn=turn,call=key,tool=op,version=self.version,hash=sha(reply.encode()))
            return reply
    def dispatch(self,thread,turn,key,op,args):
        with self.lock:
            if op in ('read_page','find_text','inspect_part','gate','replace_once'):
                check(thread==self.thread and turn==self.turnid and turn and self.state=='active' and key not in self.ids,'identity')
                if op in ('read_page','find_text','inspect_part'):
                    self.ids.add(key)
                    if op=='inspect_part':op='read_page';args=dict(document='current',page=args['part'])
                    text=access(self.docs_now(),op,args)
                    self.journal(op,turn=turn,call=key,args=args,version=self.version,hash=sha(text.encode()))
                    return text
                if op=='gate':
                    check(set(args)=={'text'} and args['text'].strip(),'gate')
                    self.ids.add(key);self.state='gate'
                    save(self.path/'gate.json',dict(utc=utc(),thread=thread,turn=turn,call=key,text=args['text']))
                    return '已記錄待決，停止。'
                if op=='replace_once' and args.get('version')==self.version and isinstance(args.get('before'),str):
                    count=self.text.count(args['before'])
                    if count!=1:
                        self.ids.add(key);self.journal('no_change',turn=turn,call=key,count=count,version=self.version)
                        return '字面匹配 %d 處，未異動，版本 %d。'%(count,self.version)
            return super().call(thread,turn,key,op,args)
ACT=TOOLS+VIEW+[tool('gate','僅遇原規則定義的業務待決時提交原文並停止。',dict(text='string'))]
