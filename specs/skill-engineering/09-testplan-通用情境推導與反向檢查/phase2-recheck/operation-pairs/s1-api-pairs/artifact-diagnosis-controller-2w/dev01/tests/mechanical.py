from scheduler import *
from classifier import DENY
ROOT=Q.parent
run=ROOT/'mechanical'/sys.argv[1];run.mkdir()
save(run/'code.json',{p.name:digest(p) for p in list(Q.glob('*.py'))+[P(__file__)]})
base='project/specs/課程/a/b'
good=base+'/doc.md';bad=base+'/a/b/doc.md';one=base+'/b/doc.md'
docs={good:'合成資料'+title()+'\n'+'文'*6488+'\n第二頁尾碼'+title(),'draft.md':'草稿','p/p/x':'合法','a/a/x':'同名','a/b/b/x':'一','a/a/b/x':'二'}
save(run/'docs.json',docs)
def R(k,i=1):return ['read_page',dict(document=k,page=i)]
def F(k):return ['find_text',dict(document=k,query='合成')]
def sub():return ['submit',dict(version=1,ticket='tok',echo='code')]
edit=['replace_once',dict(version=0,before='待填',after='決定')]
cases=[]
def add(n,why,ops,mode='',req=False):cases.append(dict(case='A%02d'%n,expect=why,ops=ops,mode=mode,required=req))
add(1,'ok',[R('p/p/x'),R(good),R(good,2),R('draft.md')])
add(2,'ok',[R(one)]);add(3,'ok',[F(bad),R(bad)])
add(4,'ambiguous',[R('a/a/b/b/x')]);add(4,'ok',[R('a/a/a/x')])
for x in ['docc.md','dc.md','Doc.md','dox.md']:add(5,'outside_input',[R(base+'/'+x)])
for x in ['/abs','a/../b','a//b','a/./b','a\\b','a\x00b','%2f','a\u202eb','C:/b','a/','']:add(6,'illegal',[R(x)])
for x in ['review.md','decision.md','next6.md','other/input','control/manifest','rubric.md','map.json','oracle','thread/2','work/other']:add(7,'outside_input',[R(x)])
add(7,'collision',[],'collision')
for mode,why in [('thread','crossed'),('turn','crossed'),('stage','stage'),('reuse','parallel_call'),('overlap','parallel_call'),('mismatch','incomplete_call'),('wrongid','binding')]:add(8,why,[R(one),R(one)],mode)
for x in [['shell',{}],R(one,True),['read_page',dict(document=one)],['find_text',dict(document=one,query='')],['read_page',dict(document=one,page=1,extra=0)]]:
 add(8,{'shell':'unknown_tool','find_text':'query'}.get(x[0],'shape'),[x])
add(9,'ok',[R(one),R(good),R(good,2),R(good,3),edit,sub()],req=True)
add(10,'required_pages',[R(one),F(good),edit,sub()],req=True)
add(11,'ok',[R(one),R(one),F(bad),R(good)])
add(11,'parallel_call',[R(one),R(one)],'reuse')
add(11,'timeout',[R(one),R(one)],'expired')
add(11,'outside_input',[F(bad),R('future')])
for mode,why in [('send','broken_pipe'),('disconnect','server_eof'),('mutate','incomplete_call'),('omit','turn_failed'),('noend','server_eof'),('mismatch','incomplete_call'),('late','missing_usage'),('missing','missing_usage'),('usage','usage'),('regress','usage'),('kill','controller_interrupt'),('unknown','unverified new_event'),('budget','budget')]:add(12,why,[R(one)],mode)
for mode in ['file','receipt']:add(12,'seal_changed',[edit,sub()],mode)
save(run/'plan.json',cases)
def exercise(tc,o):
    mode=tc['mode'];o.mkdir()
    if mode=='collision':namespace([good],{one})
    w=Workspace(o/'vault','th',docs,'code');w.release()
    for op,a in tc['ops']:
        if op=='submit':a['ticket']=w.ticket
    r=o/'rpc';r.mkdir()
    save(r/'thread.json',dict(thread='th'))
    c=object.__new__(Client);c.out=r;c.events=r/'public.jsonl';c.thread='th';c.calls=0;c.early=[];c.inbox=queue.Queue()
    c.batch=Batch(None,None);c.reset()
    def msg(m,**kw):
        x=dict(method=m,params=dict(threadId='th',turnId='u',**kw))
        if m=='item/tool/call':
            x['id']=123
            if mode in ('thread','turn'):x['params'][mode+'Id']='other'
        c.inbox.put(enc(x))
    def step(i):
        if i==len(tc['ops']):
            if mode=='unknown':msg('new_event')
            if mode=='noend':c.inbox.put(None)
            msg('turn/completed',turn=dict(id='u',status='completed'));return
        op,args=tc['ops'][i];k=str(0 if mode=='reuse' else i)
        item=dict(type='dynamicToolCall',id=k,tool=op,arguments=args)
        msg('item/started',item=item)
        if mode=='overlap':msg('item/started',item=item)
        msg('item/tool/call',callId=k if mode!='wrongid' else 'different',tool=op,arguments=args)
    idx=0
    def send(x):
        nonlocal idx
        if 'method' in x:
            c.inbox.put(enc(dict(id=1,result=dict(turn=dict(id='u')))))
            msg('turn/started',turn=dict(id='u'));step(0)
            if mode=='stage':w.stage=2
            return
        if mode=='kill':raise InterruptedError()
        if mode=='send':raise BrokenPipeError()
        if mode=='disconnect':c.inbox.put(None);return
        op,args=tc['ops'][idx];v=x['result']['contentItems'];text=v[0]['text']
        if op in ('read_page','find_text'):
            if args['document'] not in docs:check(text==DENY,'reply')
            else:check(text==access(docs,op,args),'original')
        if mode=='mutate':v=[dict(text='異動')]
        if mode!='omit':msg('item/completed',item=dict(type='dynamicToolCall',id='other' if mode=='mismatch' else str(idx),arguments=args,tool=op,success=True,contentItems=v))
        idx+=1
        if mode not in ('missing','late'):
            for n in ([20,10] if mode=='regress' else [idx*10]):
                msg('thread/tokenUsage/updated',tokenUsage=dict(total=dict(inputTokens=n,cachedInputTokens=0,outputTokens=1,totalTokens=n+(2 if mode=='usage' else 1))))
        if mode=='expired' and idx==2:c.deadline=0
        step(idx)
    c.send=send
    try:
        t=c.turn('機械合成',w.call,900)
        if mode=='late':record(r/'usage.jsonl',dict(thread='th',turn='u',usage=dict(total=dict(inputTokens=1,outputTokens=1,cachedInputTokens=0,totalTokens=2))))
        if mode=='budget':limit(None,0)
        if mode in ['file','receipt']:
            f=w.path/('decision.md'+('.receipt' if mode=='receipt' else ''));f.chmod(0o600);f.write_text('{}');w.valid()
        closed(r,t,{good:docs[good]} if tc['required'] else ())
        if w.state=='sealed':w.complete(t)
        expected={( 'u',a['document'],a['page']) for op,a in tc['ops'] if op=='read_page' and a['document'] in docs}
        check(expected==w.seen,'coverage')
        check(len(list((w.path/'rejections').glob('*')))==sum(op in ('read_page','find_text') and a['document'] not in docs for op,a in tc['ops']),'reject_count')
        return 'ok'
    finally:
        if tc['case']=='A10':check((w.path/'attempt-0').exists() and w.stage==0 and w.state=='sealed','lost')
        if tc['case'] not in ['A09','A10'] and mode not in ('file','receipt'):check(w.version==0 and w.text=='待填' and not w.receipts,'side_effect')
        if tc['case'] in ['A05','A06','A07','A08'] and mode not in ('mismatch','reuse'):check(idx==0,'leak')
results=[]
for i,tc in enumerate(get(run/'plan.json')):
    o=run/str(i)
    try:actual=exercise(tc,o)
    except BrokenPipeError:actual='broken_pipe'
    except InterruptedError:actual='controller_interrupt'
    except ValueError as e:actual=str(e)
    v=dict(id=i,case=tc['case'],actual=actual,expected=tc['expect'],passed=actual==tc['expect'],files=stamp(o))
    record(run/'results.jsonl',v);results.append(v)
    if not v['passed']:print(i,tc['case'],actual,tc['expect'])
print(len(results),sum(z['passed'] for z in results))
check(all(z['passed'] for z in results),'mechanical')
save(run/'passed.json',dict(counts=Counter(z['case'] for z in results),utc=utc()))
