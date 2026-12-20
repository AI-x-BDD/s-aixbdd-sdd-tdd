from package import *

class Budget:
    def __init__(self,cost,root):
        self.root=root
        self.lock=threading.RLock();self.cost=cost
        self.pending=Counter({k:10 for k in cost});self.running={};self.used=0;self.stop=False;self.alert=False
    def begin(self,o,k):
        with self.lock:
            check(not self.stop and self.pending[k]>0 and not o.exists(),'start')
            reserve=sum(self.running.values())
            total=sum(self.cost[s]*v for s,v in self.pending.items())
            record(self.root/'ledger.jsonl',dict(action='check',used=self.used,reserve=reserve,remaining=total,task=o.name,role=k))
            allowed(self.used,total,reserve)
            self.pending[k]-=1;self.running[o]=self.cost[k]
    def finish(self,o,u):
        with self.lock:
            self.used+=u['inputTokens']+u['outputTokens'];self.running.pop(o)
            record(self.root/'ledger.jsonl',dict(action='closed',task=o.name,used=self.used))
            if self.used>=150000000 and not self.alert:
                self.alert=True;save(self.root/'warning.json',dict(utc=utc(),used=self.used,left=dict(self.pending)))
            check(self.used<200000000,'budget_stop')
