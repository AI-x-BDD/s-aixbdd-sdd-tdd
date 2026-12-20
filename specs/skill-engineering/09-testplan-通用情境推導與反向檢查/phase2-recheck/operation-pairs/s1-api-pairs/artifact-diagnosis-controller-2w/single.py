"""2W 單臂離線入口。僅接收合成事件，無服務啟動或重試。"""
from observation import *
from statistics import median
import gate

def metrics(o):
    rows=logrows(o/'vault/timeline.jsonl')
    meters=logrows(o/'rpc/usage.jsonl') if (o/'rpc/usage.jsonl').exists() else []
    events=logrows(o/'rpc/public.jsonl')
    turns=[x['params']['turn']['id'] for x in events if x['method']=='turn/started']
    ends={x['params']['turn']['id'] for x in events if x['method']=='turn/completed' and x['params']['turn']['status']=='completed'}
    summaries=logrows(o/"rpc/turns.jsonl")
    result=[]
    for stage,turn in enumerate(turns):
        part=[x for x in rows if x['stage']==stage]
        requests=[x for x in part if x['event']=='request']
        items=[x for x in part if x['event']=='batch_item']
        u=[x['usage'] for x in meters if x['turn']==turn]
        check(u and part and turn in ends,'missing_usage')
        closed(o/'rpc',turn)
        summary=summaries[stage]
        cost=summary['cost']
        inputs=[x['last']['inputTokens'] for x in u if 'last' in x]
        edits=[];sizes=[]
        for x in requests:
            if x['tool']=='replace_batch':
                sizes.append(len(x['args']['edits']))
                edits.extend((x['call'],y['args'],y['status'],y['contentChanged']) for y in items if y['call']==x['call'])
            if x['tool']=='replace_once':
                a=x['args']
                status=next((e['event'] for e in part if e.get('call')==x['call'] and e['event'] in ('no_change','draft')),None)
                edits.append((x['call'],a,{'draft':'applied','no_change':'failed'}.get(status,'unknown'),status=='draft' and a['before']!=a['after']))
        retry=[]
        for i,(cid,a,state,changed) in enumerate(edits):
            if state!='failed':continue
            later=[e for e in edits[i+1:] if e[0]!=cid and e[2] in ('applied','failed')]
            exact=next(([k,s] for k,z,s,_ in later if (a['before'],a['after'])==(z['before'],z['after'])),None)
            retry.append(dict(id=cid,follow=later[0][0] if later else None,exact=exact))
        result.append(dict(turn=stage+1,completed=turn in ends,updates=len(u),tokensObserved=cost['totalTokens'],cost=cost,sameTotal=summary['sameTotal'],duplicates=summary['duplicates'],
            secondsToLastEvent=(part[-1]['mono']-part[0]['mono'])/1e9,tools=Counter(x['tool'] for x in requests),
            inputSeries=inputs,medianInput=median(inputs) if inputs else None,output=cost['outputTokens'],
            reasoning=cost['reasoningOutputTokens'],batchSizes=sizes,
            batchItems=Counter(x['status'] for x in items),batchChanged=sum(x['contentChanged'] for x in items),
            edits=Counter(x[2] for x in edits),changed=sum(x[3] for x in edits),retry=retry,
            beforeChars=sum(len(x[1]['before']) for x in edits),afterChars=sum(len(x[1]['after']) for x in edits)))
    return result

def execute_single(batch,fixture):
    budget=gate.Budget()
    identities=set()
    def work():
        for name in gate.CASES:
            batch.guard()
            batch.attempted=False
            folder=batch.root/name
            docs,prompts=fixture(name)
            layout(docs)
            def log(row):record(batch.root/'ledger.jsonl',dict(case=name,**row))
            log(budget.start(name))
            def tick(path,index,amount):
                batch.guard()
                check(path==folder and get(path/'rpc/thread.json')['thread'] not in identities,'identity')
                log(budget.before(name,index,amount))
            info=run_actor(folder,docs,prompts,batch.guard,tick)
            batch.guard()
            check(info['thread'] not in identities and info['first_input']['read']==40,'identity')
            identities.add(info['thread'])
            details=metrics(folder)
            total=info['observation']['usage']['totalTokens']
            check(sum(x['tokensObserved'] for x in details)==total==batch.partial,'usage')
            check(gate.adoption(info['thread'],logrows(folder/'rpc/public.jsonl'))==bool(info['observation']['batches']),'binding')
            log(budget.settle(name,total,True))
            save(folder/'details.json',details)
            batch.closed.append(total)
            batch.partial=0
        save(batch.root/'settlement.json',dict(done=batch.closed,unknownTail=False,lowerBound=sum(batch.closed)))
    batch.run(work)
