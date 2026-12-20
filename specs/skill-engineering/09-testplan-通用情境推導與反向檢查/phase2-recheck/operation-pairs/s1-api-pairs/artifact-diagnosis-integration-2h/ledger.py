"""核對已結算、在途與未派送預留。僅處理金額以外的 token 用量。"""
from bridge import *

def page_price(base,role,count):
    check(type(count) is int and count>0,'pages')
    divisor=BASE_PAGES[role]**2
    return max(base,(base*count**2+divisor-1)//divisor)

class Ledger(Budget):
    def __init__(self,cost,root):
        super().__init__(cost,root)
        self.started=set()
        self.partial={}
        self.prices=None
        self.views={}
        self.turns={}
        self.roles={}

    def remaining(self):
        if self.prices is None:
            return sum(self.cost[k]*n for k,n in self.pending.items())
        check(self.pending['A']==0 and sum(self.pending.values())==len(self.prices),'pending')
        return sum(self.prices.values())

    def snapshot(self):
        return dict(used=self.used,remaining=self.remaining(),reserve=sum(self.running.values()))

    def enforce(self):
        actual=self.used+sum(self.partial.values())
        if actual>=WARNING and not self.alert:
            self.alert=True
            save(self.root/'warning.json',dict(utc=utc(),used=actual,settled=self.used,left=dict(self.pending)))
        check(actual<CAP,'budget_stop')
        allowed(self.used,self.remaining(),sum(self.running.values()))

    def checkpoint(self,o,completed,cumulative):
        with self.lock:
            try:
                check(not self.stop and self.roles[o]=='A' and o in self.started and
                      o in self.running and completed==self.turns.get(o,0) and 0<=completed<3,'turn order')
                previous=self.partial.get(o,0)
                check(type(cumulative) is int and (cumulative>=previous and cumulative>0 if completed else cumulative==0),'cumulative')
                outstanding=sum(TURN_COST[completed:])+BUFFER
                self.partial[o]=cumulative
                self.running[o]=max(self.cost['A'],cumulative+outstanding)
                self.turns[o]=completed+1
                record(self.root/'turns.jsonl',dict(position=o.name,turn=completed+1,
                    cumulative=cumulative,delta=cumulative-previous,future=outstanding,
                    current=self.running[o],**self.snapshot()))
                self.enforce()
            except BaseException as err:
                self.halt(err)
                raise

    def price_all(self,m,project):
        with self.lock:
            try:
                check(not self.stop and not self.running and self.pending['A']==0 and self.prices is None,'pricing phase')
                self.prices={}
                rows=[]
                for role in ORDER:
                    for key,n in m['maps'][role].items():
                        docs=project(role,n)
                        count=len(J.batches(docs,1))
                        price=page_price(self.cost[role],role,count)
                        path=self.root/role/key
                        self.views[path]=fingerprint(docs)
                        self.prices[path]=price
                        rows.append(dict(role=role,anonymous=key,pages=count,
                            base=self.cost[role],price=price,hash=self.views[path]))
                check(len(self.prices)==50,'pricing coverage')
                save(self.root/'pricing.json',dict(utc=utc(),jobs=rows,**self.snapshot()))
                self.enforce()
            except BaseException as err:
                self.halt(err)
                raise

    def begin(self,o,k):
        with self.lock:
            check(not self.stop and self.pending[k]>0 and not o.exists() and o not in self.roles,'start')
            if self.prices is not None:
                check(o.parent==self.root/k and o in self.prices,'pricing key')
            else:
                check(k=='A','pricing missing')
            record(self.root/'ledger.jsonl',dict(action='check',task=o.name,role=k,**self.snapshot()))
            self.enforce()
            self.pending[k]-=1
            self.roles[o]=k
            self.running[o]=self.cost[k] if self.prices is None else self.prices.pop(o)

    def dispatch(self,o,docs=None):
        with self.lock:
            try:
                check(not self.stop and o in self.running and o not in self.started,'stopped')
                if o in self.views:
                    check(fingerprint(docs)==self.views[o],'projection drift')
                self.enforce()
                self.started.add(o)
            except BaseException as err:
                self.halt(err)
                raise

    def halt(self,err):
        with self.lock:
            self.stop=True
            if not (self.root/'STOP.json').exists():
                save(self.root/'STOP.json',dict(utc=utc(),error=str(err)[:120] if isinstance(err,ValueError) else type(err).__name__))

    def task(self,o,s,work):
        try:
            with self.lock:
                try:
                    self.begin(o,s)
                except BaseException as err:
                    self.halt(err)
                    raise
            result,usage=work()
            with self.lock:
                try:
                    check(o in self.started,'dispatch')
                    total=usage['inputTokens']+usage['outputTokens']
                    check(total>=self.partial.get(o,0) and usage.get('totalTokens',total)==total,'final usage')
                    self.partial.pop(o,None)
                    self.finish(o,usage)
                    self.enforce()
                except BaseException as err:
                    self.halt(err)
                    raise
                check(not self.stop,'stopped')
            return result
        except BaseException as err:
            self.halt(err)
            raise

    def settle(self):
        # 部分累計只作未知尾端的下限，已結算位置不在 running 內。
        tail={}
        unsent=[]
        minima={}
        for o in self.running:
            if o not in self.started:
                unsent.append(o.name)
                continue
            r=o/'rpc'
            minima[o.name]=self.partial.get(o,0)
            try:
                _,ts,events,calls=proof(r)
                check(ts and events[-1]['method']=='turn/completed' and
                      len(ts)==len(logrows(r/'inputs.jsonl')) and all('end' in c for c in calls.values()),'unknown')
                if self.roles[o]=='A':
                    check(len(logrows(o/'messages.jsonl'))==len(ts),'unknown tail')
                amount=closed(r,ts[-1])['totalTokens']
                check(amount>=minima[o.name],'rollback')
                minima[o.name]=amount
                tail[o.name]=amount
            except Exception:
                tail[o.name]=None
        lower=self.used+sum(minima.values())
        save(self.root/'settlement.json',dict(used=self.used,inFlight=tail,notDispatched=unsent,
             confirmed=minima,lowerBound=lower,unknown=[k for k,v in tail.items() if v is None]))
        if lower>=WARNING and not self.alert:
            save(self.root/'warning.json',dict(utc=utc(),used=lower,settled=self.used,left=dict(self.pending)))
