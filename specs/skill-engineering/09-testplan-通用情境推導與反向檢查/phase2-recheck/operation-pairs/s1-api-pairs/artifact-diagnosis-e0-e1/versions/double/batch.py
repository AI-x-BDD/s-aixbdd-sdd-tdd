from package import *
R=Q/'formal'
class Budget:
    def __init__(self,cost):
        self.lock=threading.RLock();self.cost=cost
        self.pending=Counter({k:10 for k in cost});self.running={};self.used=0;self.stop=False;self.alert=False
    def begin(self,o,k):
        with self.lock:
            check(not self.stop and self.pending[k]>0 and not o.exists(),'start')
            reserve=sum(self.running.values())
            total=sum(self.cost[s]*v for s,v in self.pending.items())
            record(R/'ledger.jsonl',dict(action='check',used=self.used,reserve=reserve,remaining=total,task=o.name,role=k))
            allowed(self.used,total,reserve)
            self.pending[k]-=1;self.running[o]=self.cost[k]
    def finish(self,o,u):
        with self.lock:
            self.used+=u['inputTokens']+u['outputTokens'];self.running.pop(o)
            record(R/'ledger.jsonl',dict(action='closed',task=o.name,used=self.used))
            if self.used>=150000000 and not self.alert:
                self.alert=True;save(R/'warning.json',dict(utc=utc(),used=self.used,left=dict(self.pending)))
            check(self.used<200000000,'budget_stop')
def guard():
    f=Q/'freeze.json';check(digest(f)==SEAL,'freeze_changed')
    baseline.check(Q,get(f)['files'])
def run():
    global SEAL
    SEAL=sys.argv[1];guard()
    check(not (Q/'STOP.json').exists() and not R.exists(),'already_started')
    check(audit()=={k:v for k,v in get(Q/'preflight.json').items() if k not in ['start','previous_batch','status']},'preflight')
    launch(R);a=R/'actors';a.mkdir()
    m=get(Q/'random.json');d=real_docs();p=get(Q/'instructions.json')
    budget=Budget(get(Q/'estimate.json')['reserves']);ids=set()
    def original():
        guard();check(real_docs()==d,'source')
    for i,n in enumerate(m['order']):
        original();o=a/n
        for prev in m['order'][:i]:
            check(recover(a/prev)=='finished' and digest(a/prev/'lock.json')==get(R/'seals'/prev),'actor_changed')
        check(recover(o)=='unused','restart')
        budget.begin(o,'A')
        perform(o,d,[p['starts'][next(pair.index(n) for pair in m['pairs'] if n in pair)],*p['later']],original,True)
        budget.finish(o,get(o/'record.json')['usage'])
        info=check_actor(o,d)
        check(info['thread'] not in ids,'shared');ids.add(info['thread'])
        save(R/'seals'/n,digest(o/'lock.json'));save(R/'audit'/n,info)
        print('A',i+1,budget.used,utc(),flush=True)
    save(R/'actors.json',dict(utc=utc(),files=stamp(a),prior=SEAL))
    def docs(s,n):
        v=a/n/'vault';tokens=[x['ticket'] for x in logrows(v/'timeline.jsonl') if x['event']=='release']
        return package(d,s,v,(v/'gate.json').exists(),list(ids)+m['order']+tokens)
    for s in ORDER:
        mp=m['maps'][s];original()
        def job(o,k,n,end):
            try:
                original();check(chain(R,ORDER.index(s)),'prior')
                data=docs(s,n)
                budget.begin(o,s)
                ans=grade(o,s,data,2,exception(data,s),end)
                budget.finish(o,get(o/'checked.json')['usage'])
                opportunity(data,s,ans)
                return ans['codes']
            except BaseException:
                budget.stop=True;raise
        def inspect(s):
            original();seen=set()
            for k,n in mp.items():
                o=R/s/k;data=docs(s,n)
                check(stamp(o/'docs')=={f:sha(v.encode()) for f,v in data.items()}==get(o/'release.json')['docs'],'materials')
                tid=verify_rpc(o/'rpc',JT)
                check(tid not in ids|seen,'shared');seen.add(tid)
                ans=get(o/'first.json')['args'];opportunity(data,s,ans)
                check(parse(data,s,ans)==get(o/'checked.json')['refs'],'refs')
                check(get(o/'release.json')['prompt']==prompt(s,data,2,exception(data,s)),'prompt')
            check(len(seen)==10,'incomplete')
        stage(R,s,mp,job,inspect)
        ids.update(get(R/s/k/'rpc/thread.json')['thread'] for k in mp)
        print(s,utc(),budget.used,flush=True)
    original();check(len(ids)==60,'identities');save(R/'revealed.json',join(R,m))
if __name__=='__main__':
    try:run()
    except BaseException as e:
        if not (Q/'STOP.json').exists():save(Q/'STOP.json',dict(utc=utc(),type=type(e).__name__,reason=str(e)[:100] if isinstance(e,ValueError) else type(e).__name__))
        raise
