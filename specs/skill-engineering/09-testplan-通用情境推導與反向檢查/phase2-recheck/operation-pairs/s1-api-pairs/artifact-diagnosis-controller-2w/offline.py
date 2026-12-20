"""純合成事件。禁止建立子程序或連線。"""
from contextlib import ExitStack
from unittest.mock import patch
from entry import *

def fixture():
    d={name:'共同說明\n' for name in ['draft.md','spec.md','openapi.yaml','research.md','測試計劃-格式規範.md']}
    d['project/站點/班次/時刻.md']='到站時間\n'
    d.update({'合成/站台%d.md'%i:'無障礙\n' for i in range(16)})
    for k in list(d)[:18]:
        d[k]+='甲'*6499+'\n'
    layout(d)
    return d

def enter(self):
    self.thread=title()
    self.seq=-1
    self.count=0
    save(self.out/'thread.json',dict(thread=self.thread,tools=self.tools,ephemeral=True,isolatedDynamicTools=True,
        network=False,model=MODEL,sandbox='readOnly',sources=0,roots=0,version='artifact_diag/0.179.0',
        reasoningEffort='medium',approvalPolicy='never',simulation=True))
    return self

def leave(self,*args):
    save(self.out/'close.json',dict(room_empty=True,canary_unchanged=True,simulation=True))
    self.t.cleanup()

def actor_script(self,text):
    pos=self.out.parent.name
    i=self.seq
    tasks=[]
    target='project/站點/班次/時刻.md'
    wrong='project/站點/班次/站點/班次/時刻.md'
    if i==0:
        self.echo=text.split('echo 填記憶碼 ')[1][:8]
        for k,v in DATA.items():
            for n in range(len(pages(v))):
                tasks.append(('read_page',dict(document=k,page=n+1)))
    if (pos,i) in [('a1',1),('a2',2),('a3',1),('a4',0),('a7',1)]:
        toolname='find_text' if i==1 else 'read_page'
        arg={'query':'到站'} if i==1 else {'page':1}
        tasks.append((toolname,dict(arg,document=wrong)))
        if pos=='a3':
            tasks.insert(0,('inspect_part',dict(part=1)))
            tasks.append((toolname,dict(arg,document=wrong)))
        if pos!='a4':
            tasks.append((toolname,dict(arg,document=target)))
    version=int(i==0)
    if pos in ('a1','a2','a3','a5','a6','a8') and i in (1,2):
        # 狀態連續性：已完成一項後遇到拒絕，未匹配的餘項不得執行。
        first='共同說明' if i==1 else '新說明'
        tasks.insert(0,('replace_batch',dict(version=0,edits=[
            dict(before=first,after='中繼'),dict(before='不存在',after='失敗'),
            dict(before='中繼',after='不得執行')])))
        tasks.append(('replace_batch',dict(version=1,edits=[
            dict(before='中繼',after='新說明'),dict(before='新說明',after='新說明')])))
        version=3
    if pos=='a5' and i==1:
        return tasks+[('gate',dict(text='合成待決'))]
    if pos=='a6' and i==2:
        return tasks+[('read_page',dict(document=target,page=1))]
    if i==0:
        tasks.append(('replace_once',dict(version=0,before='待填',after='合成決定')))
    tasks.append(('submit',dict(version=version,ticket=text.split('ticket=')[1][:8],echo=self.echo)))
    return tasks

def judge_script(self):
    o=self.out.parent
    s=o.parent.name
    rel=get(o/'release.json')
    tasks=[('read_pages',dict(index=i+1)) for i in range(len(rel['pages']))]
    cols=J.FIELDS[s].split()
    docs=[k for k in rel['docs'] if k in NAMES or k=='status.md']
    refs=[[c,k,(o/'docs'/k).read_text()[:4],'合成引用'] for c in cols for k in docs]
    code='1' if 'status.md' not in docs else (o/'docs/status.md').read_text()[0]
    return tasks+[('score',dict(codes=code*len(cols),report='合成事件，無語意評分',refs=json.dumps(refs)))]

def simulated_input(client):
    return client.count*20

def send(self,x):
    def push(m,**kw):
        y=dict(method=m,params=dict(threadId=self.thread,turnId=self.tid,**kw))
        if m=='item/tool/call':
            y['id']=self.count+1
        self.inbox.put(enc(y))
    if 'method' in x:
        self.seq+=1
        self.tid=title()
        self.inbox.put(enc(dict(id=x['id'],result=dict(turn=dict(id=self.tid)))))
        push('turn/started',turn=dict(id=self.tid))
        self.pending=actor_script(self,x['params']['input'][0]['text']) if self.tools==ACT else judge_script(self)
    else:
        self.count+=1
        if '站點/班次/站點/班次' in self.item['arguments'].get('document',''):
            check(x['result']['contentItems'][0]['text']==DENY,'unexpected denial response')
        push('item/completed',item=dict(self.item,**x['result']))
        tokens=simulated_input(self)
        push('thread/tokenUsage/updated',tokenUsage=dict(total=dict(inputTokens=tokens,outputTokens=1,
             cachedInputTokens=0,totalTokens=tokens+1)))
    if not self.pending:
        push('turn/completed',turn=dict(id=self.tid,status='completed'))
        return
    op,args=self.pending.pop(0)
    key=title()
    self.item=dict(type='dynamicToolCall',id=key,tool=op,arguments=args)
    push('item/started',item=self.item)
    push('item/tool/call',callId=key,tool=op,arguments=args)

def isolated():
    stack=ExitStack()
    stack.enter_context(patch.object(subprocess,'Popen',side_effect=AssertionError('no process')))
    for k,f in [('__enter__',enter),('__exit__',leave),('send',send)]:
        stack.enter_context(patch.object(Client,k,f))
    return stack

def synthetic():
    names=['a'+str(i) for i in range(10)]
    # 固定且只供合成驗收，識別碼加前綴以免撞到原文。
    return dict(order=names,pairs=[names[i:i+2] for i in range(0,10,2)],
        maps={s:{'mock-'+s+str(i):names[(i+j)%10] for i in range(10)} for j,s in enumerate(ORDER)},batch='synthetic-only')

DATA=fixture()
def offline(out):
    out.mkdir()
    m=synthetic()
    root=out/'simulation'/'batch'
    freeze=dict(code={p.name:digest(p) for p in HERE.glob('*.py')},identity=identity(),source=fingerprint(DATA),
                scope='offline',expected=dict(actors=10,jobs=50,locks=5,pages=40,denials=6,corrections=4))
    save(out/'plan.json',freeze)
    def guard():
        check(freeze['code']=={p.name:digest(p) for p in HERE.glob('*.py')} and fingerprint(DATA)==freeze['source'],'offline drift')
    with isolated():
        from startup import REQUIRED
        def run(batch,assignment,guard):
            return execute(batch,DATA,'合成評分規則',assignment,guard,estimate(),'offline')
        obs=startup(out/'init',root.parent,guard,lambda:REQUIRED.copy(),synthetic,run)
    result=get(root/'revealed.json')
    r=logrows(root/'turns.jsonl')
    check(len(r)==29 and all(x['current']==ACTOR_FLOOR for x in r),'turn floor')
    check(sum(v['usage']['totalTokens'] for v in obs.values())==get(root/'pricing.json')['used'],'single count')
    check(all(sum(x['delta'] for x in r if x['position']==n)==
              max(x['cumulative'] for x in r if x['position']==n) for n in m['order']),'delta')
    fees=get(root/'pricing.json')
    check(len(fees['jobs'])==50 and fees['remaining']==87911100 and not fees['reserve'],'projection')
    
    check(get(root/'natural.json')==dict(mode='offline',events=6,positions=10,affected=5,correctedCalls=4),'natural')
    check(all(get(root/'audit'/n)['first_input']['read']==40 for n in m['order']),'all pages')
    check(all(len(get(root/(k+'.lock'))['scores'])==10 for k in ORDER),'five locks')
    check(len({get(p)['thread'] for p in root.rglob('thread.json')})==60,'identity')
    live=peak=0
    for row in logrows(root/'ledger.jsonl'):
        live+=1 if row['action']=='check' else -1
        peak=max(peak,live)
    check(live==0 and peak<=2,'parallel')
    
    check(len(result['anchors'])==5 and len(result['raw'])==10 and
          len(logrows(root/'ledger.jsonl'))==120,'completion')
    check(obs['a0']['corrections'] is None and obs['a4']['corrections']==0 and
          len(obs['a3']['events'])==2 and obs['a3']['corrections']==1 and
          sum(len(a['events']) for a in obs.values())==6 and sum(a['corrections'] or 0 for a in obs.values())==4,'observations')
    check(result['raw']['a5']['R']=='G'*6 and result['raw']['a6']['F']=='M'*6,'missing')
    calls=[x for z in obs.values() for x in z['batches']]
    check(len(calls)==22 and sum(x['status']=='partial' for x in calls)==11,'batch exposure')
    save(out/'passed.json',dict(utc=utc(),batchCalls=len(calls),observations=obs,locks=result['anchors'],counts=freeze['expected'],
          turnChecks=len(r),priced=len(fees["jobs"]),peak=peak,simulatedUsage=result['usage'],labels=result['labels'],modelCalls=0))

if __name__=='__main__':
    check(len(sys.argv)==2 and sys.argv[1].isalnum(),'name')
    offline(HERE/'evidence'/sys.argv[1])
