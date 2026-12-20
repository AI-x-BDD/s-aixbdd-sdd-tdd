"""獨立合成文字，固定差異測試；不啟動服務。"""
from offline import *
from copy import deepcopy
import offline
import verify
import observation

def edit(old,new):
    return dict(before=old,after=new)

def matrix():
    plans={}
    for n in range(1,6):
        ops=[edit(str(j),str(j+1)) for j in range(n)]
        plans[f'L01-{n}']=ops
        for i in range(n):
            for label,x in [('zero','無'),('many','甲')]:
                plans[f'L03-{n}-{i+1}-{label}']=ops[:i]+[edit(x,'失敗')]+ops[i+1:]
    plans['L04-create']=[edit('0','ab'),edit('ab','abc'),edit('bc','尾')]
    plans['L04-overlap']=[edit('0甲','頭'),edit('0','無'),edit('尾','不得執行')]
    plans['L04-multiple']=[edit('0','尾'),edit('尾','無')]
    plans['L06-equal']=[edit('0','0'),edit('尾','')]
    plans['L06-unicode']=[edit('0','漢🧪\r\ne\u0301'),edit('\r\n','\n'),edit('é','不正規化')]
    plans['L06-delete']=[edit('0甲甲尾',''),edit('0','失敗')]
    return plans

def setup(folder):
    w=Workspace(folder,'thread',{'draft.md':'草稿'},'echo')
    w.release()
    w.bind('thread','turn')
    def call(key,op,args):
        return w.call('thread','turn',key,op,args)
    call('seed','replace_once',dict(version=0,before='待填',after='0甲甲尾'))
    return w,call

def compare(root,edits):
    ref,single=setup(root/'single')
    test,call=setup(root/'batch')
    reply=json.loads(call('one','replace_batch',dict(version=1,edits=edits)))
    log=logrows(test.path/'timeline.jsonl')
    rows=[e for e in log if e['event']=='batch_item']
    check(len(rows)==len(edits) and [e['event'] for e in log if e.get('call')=='one']==
          ['request']+['batch_item']*len(edits)+['result'],'single RPC')
    failure=None
    count=None
    for index,(x,row) in enumerate(zip(edits,rows),1):
        old=ref.text
        version=ref.version
        matches=None
        state='skipped'
        if failure is None:
            matches=old.count(x['before'])
            single(str(index),'replace_once',dict(version=version,**x))
            if ref.version==version:
                state='failed'
                failure=index
                count=matches
            else:
                state='applied'
        check(row['args']==x and row['call']=='one' and row['itemIndex']==index and
              row['versionBefore']==version and row['versionAfter']==ref.version and
              row['hashBefore']==sha(old.encode()) and row['hashAfter']==sha(ref.text.encode()) and
              row['contentChanged']==(old!=ref.text) and row['matchCount']==matches and row['status']==state,'trace')
    check(test.text.encode()==ref.text.encode() and test.version==ref.version,'bytes')
    check(reply==dict(status='success' if failure is None else 'failed' if failure==1 else 'partial',
                      applied=ref.version-1,currentVersion=ref.version,reason='match_count' if failure else None,
                      failedIndex=failure,matchCount=count,notExecuted=list(range(failure+1,len(edits)+1)) if failure else []),'summary')
    # 首次交付前同回合混用單筆、批次。由兩條路徑檢查相同呼叫。
    events=logrows(test.path/'timeline.jsonl')
    source={x['call']:x for x in events if x['event']=='request'}
    calls={k:dict(tool=x['tool'],args=x['args'],turn='turn',ns=x['mono']-1,
                  end=events[-1]['mono']+1,reply='新版本 1' if k=='seed' else json.dumps(reply,separators=(',',':')))
           for k,x in source.items()}
    from_journal=verify.replay_edits(events,calls,'thread','turn',0,'待填')
    from_rpc=observation.observe_batch('0甲甲尾',1,calls['one'],events,'one','thread','turn',0)
    check(from_journal==from_rpc[:2]==(ref.text,ref.version),'independent replay')
    return reply

def tests(out):
    out.mkdir()
    plan=matrix()
    save(out/'plan.json',dict(cases=plan,tools=ACT,identity=identity()))
    def ok(name,**kw):
        record(out/'results.jsonl',dict(name=name,passed=True,**kw))
    def reject(name,reason,f):
        try:
            f()
        except ValueError as exc:
            check(str(exc)==reason,name+': '+str(exc))
            ok(name,reason=reason)
            return
        raise AssertionError(name)
    for name,ops in plan.items():
        ok(name,reply=compare(out/name,ops))
    signature=identity()
    check(signature['tools']==sha(enc([ACT,J.JT])) and signature['legacyTools']!=signature['tools'],'tool fingerprint')
    with patch.dict(ACT[-1]['inputSchema']['properties']['edits'],maxItems=6):
        check(identity()['tools']!=signature['tools'],'schema drift')
    ok('L02-schema')
    good=edit('0','新')
    op='replace_batch'
    def batch(*edits,version=1):
        return dict(version=version,edits=list(edits))
    invalid=[({},'shape'),(batch(),'batch size'),(batch(*([good]*6)),'batch size'),
             (batch(good,version=True),'shape'),(batch(good,version=1.0),'shape'),
             (dict(batch(good),other=1),'shape'),(dict(version=1,edits='a'),'shape')]
    invalid.extend((batch(good,x),'batch shape') for x in
                   [None,'',{},dict(before='新'),dict(good,other=1),edit('','a'),edit(True,'x'),edit('1',0)])
    for i,(args,reason) in enumerate(invalid):
        name=f'L02-{i}'
        w,f=setup(out/name)
        prior=w.mark()
        reject(name,reason,lambda:f('bad',op,args))
        check(w.mark()==prior and not any(x['event']=='batch_item' for x in logrows(w.path/'timeline.jsonl')),'no mutation')
    w,f=setup(out/'retry')
    args=batch(good,edit('無','壞'),edit('新','錯'))
    f('a',op,args)
    check(w.version==2 and w.text=='新甲甲尾','prefix')
    reply=json.loads(f('b',op,batch(edit('新','續'),version=2)))
    check(reply['applied']==1 and w.version==3 and w.text=='續甲甲尾','retry')
    ok('L05-new-id')
    reject('L07-stale','stale',lambda:f('c',op,args))
    reject('L07-duplicate','identity',lambda:f('a',op,batch(good,version=3)))
    for field,u,t in [('turn','thread','other'),('thread','other','turn')]:
        reject('L07-'+field,'identity',lambda:w.call(u,t,'d',op,args))
    reject('L07-direct','identity',lambda:w.dispatch('other','turn','outside',op,batch(edit('續','異動'),version=3)))
    reject('L07-scope','shape',lambda:f('path',op,dict(args,document='other')))
    check(w.version==3 and w.text=='續甲甲尾','after invalid')
    f('submit','submit',dict(ticket=w.ticket,echo='echo',version=3))
    receipt=json.loads(f('receipt','receipt',{}))
    check(receipt==get(w.path/'decision.md.receipt') and receipt['version']==3 and
          receipt['hash']==sha(w.text.encode()) and receipt['call']=='submit','receipt')
    reject('L09-late','stage',lambda:f('later',op,args))
    reject('L09-repeat','stage',lambda:f('repeat','submit',{}))
    ok('L09-first')
    w,f=setup(out/'write-error')
    original=w.journal
    def interrupt(event,**kw):
        if event=='batch_item' and kw['itemIndex']==2:
            raise OSError('simulated')
        original(event,**kw)
    with patch.object(w,'journal',interrupt):
        try:
            f('write',op,batch(good,edit('新','中'),edit('中','末')))
        except OSError:
            check(w.text=='中甲甲尾' and not w.receipts and recover(w.path)=='stop','interrupt')
            ok('L08-write')
        else:
            raise AssertionError('write')
    # 獨立合成批次：回文已產生但 RPC 中斷，不得再派送或封存。
    original_send=offline.send
    def broken(client,x):
        if 'result' in x and client.item['tool']==op:
            raise ValueError('batch disconnect')
        original_send(client,x)
    def first(client,msg):
        return [(op,batch(edit('待填','合成'),version=0))]
    loss=out/'disconnect'
    with patch.object(Client,'send',broken),patch('offline.actor_script',first):
        reject('L08-open','batch disconnect',lambda:execute(loss,DATA,'合成',synthetic(),lambda:None,estimate(),'offline'))
    check(get(loss/'STOP.json')['error']=='batch disconnect' and get(loss/'settlement.json')['unknown']==['a0']
          and not (loss/'actors/a0/vault/attempt-0').exists() and len(list((loss/'actors').iterdir()))==1,'stop propagation')
    # 對同一原始呼叫，兩條獨立重建路徑均須拒絕錯誤證據。
    folder=out/'a3'
    ps=prompts(DATA)[0][0]
    info=run_actor(folder,DATA,ps,lambda:None)
    check(len(info['observation']['batches'])==4 and len(info['observation']['events'])==2,'batch observation')
    ok('L11-after-denial')
    timeline=folder/'vault/timeline.jsonl'
    journal=logrows(timeline)
    target=next(i for i,row in enumerate(journal) if row['event']=='batch_item')
    for label,offset,field,value in [
            ('result-tool',3,'tool','replace_once'),('result-bool',3,'version',True),
            ('request-bool',-1,'version',False),('item-bool',0,'versionBefore',False),
            ('index',0,'itemIndex',2),('version',0,'versionAfter',9),('hash',0,'hashAfter','bad'),
            ('status',1,'status','applied'),('skip',2,'matchCount',0),('drop',2,None,None),
            ('before',0,'args',good),('reply',3,'hash','wrong')]:
        mutated=deepcopy(journal)
        if field is None:
            mutated.pop(target+offset)
        else:
            mutated[target+offset][field]=value
        for module,fn in [(verify,lambda:verify.actor(folder,DATA)),(observation,lambda:observations(folder,DATA,ps))]:
            def read(path):
                return mutated if path==timeline else logrows(path)
            with patch.object(module,'logrows',read):
                try:
                    fn()
                except ValueError as exc:
                    ok('L10-'+label+'-'+module.__name__,reason=str(exc))
                else:
                    raise AssertionError(label+' '+module.__name__)
    def crlf(client,text):
        tasks=actor_script(client,text)
        if client.seq==1:
            tasks.insert(-1,(op,batch(edit('共同說明\n','共同說明\r\n'),version=0)))
            tasks[-1][1]['version']=1
        return tasks
    cr=out/'crlf'
    with patch('offline.actor_script',crlf):
        run_actor(cr,DATA,ps,lambda:None)
    review=(cr/'vault/review.md').read_bytes()
    check(b'\r\n' in review and review==(cr/'vault/final.md').read_bytes(),'newline')
    ok('L06-CRLF-preserved')
    save(out/'passed.json',dict(count=len(logrows(out/'results.jsonl')),equivalence=len(plan),utc=utc()))

if __name__=='__main__':
    check(len(sys.argv)==2 and sys.argv[1].isalnum(),'name')
    with isolated():
        tests(HERE/'evidence'/sys.argv[1])
