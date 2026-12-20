"""全新批次入口。正式執行需要另案核准的凍結檔及外部指定的摘要。"""
from observation import *

class Ledger(Budget):
    def __init__(self,cost,root):
        super().__init__(cost,root)
        self.started=set()
    def dispatch(self,o):
        # 與停止及結算共用同一把鎖，通過後才視為在途。
        with self.lock:
            check(not self.stop and o in self.running and o not in self.started,'stopped')
            allowed(self.used,self.remaining(),sum(self.running.values()))
            self.started.add(o)
    def remaining(self):
        return sum(self.cost[k]*n for k,n in self.pending.items())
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
                    self.finish(o,usage)
                    allowed(self.used,self.remaining(),sum(self.running.values()))
                except BaseException as err:
                    self.halt(err)
                    raise
                check(not self.stop,'stopped')
            return result
        except BaseException as err:
            self.halt(err)
            raise
    def settle(self):
        # 只對已送出且未結算的工作取最後閉合證據。
        tail={}
        unsent=[]
        for o in self.running:
            if o not in self.started:
                unsent.append(o.name)
                continue
            r=o/'rpc'
            try:
                _,ts,events,calls=proof(r)
                check(ts and events[-1]['method']=='turn/completed' and
                      len(ts)==len(logrows(r/'inputs.jsonl')) and all('end' in c for c in calls.values()),'unknown')
                tail[o.name]=closed(r,ts[-1])['totalTokens']
            except Exception:
                tail[o.name]=None
        save(self.root/'settlement.json',dict(used=self.used,inFlight=tail,notDispatched=unsent,
             lowerBound=self.used+sum(x for x in tail.values() if x is not None)))

def validate(m):
    names=set(m['order'])
    check(len(names)==len(m['order'])==10 and len(m['pairs'])==5 and
          all(len(p)==2 and set(p)==set(m['order'][2*j:2*j+2]) for j,p in enumerate(m['pairs'])),'pairs')
    check(set(m['maps'])==set(ORDER) and all(len(mp)==10 and set(mp.values())==names for mp in m['maps'].values())
          and len(set().union(*(set(mp) for mp in m['maps'].values()))-names)==50,'anonymous')

def execute(root,d,rubric,m,guard,cost,mode):
    root.mkdir()
    budget=Ledger(cost,root)
    try:
        guard()
        validate(m)
        layout(d)
        ps,delta=prompts(d)
        save(root/'start.json',dict(mode=mode,utc=utc(),delta=delta,source=fingerprint(d),cost=cost,
                                   identity=identity(),assignment=sha(enc(m)),rubric=sha(rubric.encode())))
        start_hash=digest(root/'start.json')
        actors=root/'actors'
        actors.mkdir()
        ids=set()
        secrets_used=set(m['order'])|{m['batch']}
        for mp in m['maps'].values():
            secrets_used.update(mp)
        locks={}
        observations_by_id={}
        def original():
            guard()
            check(digest(root/'start.json')==start_hash and sha(enc(m))==get(root/'start.json')['assignment'],'assignment')
            for n,h in locks.items():
                check(digest(actors/n/'lock.json')==h and recover(actors/n)=='finished','actor drift')
        for n in m['order']:
            original()
            o=actors/n
            idx=next(p.index(n) for p in m['pairs'] if n in p)
            def actor_job():
                budget.dispatch(o)
                info=run_actor(o,d,ps[idx],guard)
                return info,info['observation']['usage']
            info=budget.task(o,'A',actor_job)
            check(info['thread'] not in ids,'reuse')
            ids.add(info['thread'])
            secret=logrows(o/'rpc/inputs.jsonl')[0]['text'].split('echo 填記憶碼 ')[1].split('。')[0]
            secrets_used.add(secret)
            secrets_used.update(x['ticket'] for x in logrows(o/'vault/timeline.jsonl') if x['event']=='release')
            observations_by_id[n]=info['observation']
            locks[n]=digest(o/'lock.json')
            save(root/'audit'/n,info)
        original()
        check(stamp(root/'audit')=={k:digest(root/'audit'/k) for k in observations_by_id}
              and all(get(root/'audit'/k)['observation']==a for k,a in observations_by_id.items()),'observations')
        report_rows=list(observations_by_id.values())
        save(root/'natural.json',dict(positions=len(report_rows),affected=sum(a['opportunity'] for a in report_rows),
            events=sum(len(a['events']) for a in report_rows),correctedCalls=sum(a['corrections'] or 0 for a in report_rows),
            mode=mode))
        save(root/'actors.json',dict(files=stamp(actors),prior=start_hash,natural=digest(root/'natural.json'),audit=stamp(root/'audit')))
        actors_hash=digest(root/'actors.json')
        def project(s,n):
            v=actors/n/'vault'
            return package(d,s,v,(v/'gate.json').exists(),list(ids|secrets_used),rubric)
        anchors={}
        def integrity():
            guard()
            check(sha(enc(m))==get(root/'start.json')['assignment'] and digest(root/'actors.json')==actors_hash
                  and digest(root/'start.json')==get(root/'actors.json')['prior']
                  and digest(root/'natural.json')==get(root/'actors.json')['natural']
                  and stamp(root/'audit')==get(root/'actors.json')['audit'],'anchor')
            for k,h in anchors.items():
                check(digest(root/(k+'.lock'))==h,'prior lock')
        for s in ORDER:
            integrity()
            mp=m['maps'][s]
            seen={}
            def job(o,k,n,end):
                def work():
                    integrity()
                    chain(root,ORDER.index(s))
                    data=project(s,n)
                    deadline(end)
                    budget.dispatch(o)
                    J.grade(o,s,data,1,exception(data,s),end)
                    tid,z=judge_check(o,s,data)
                    with budget.lock:
                        check(tid not in ids and tid not in seen.values(),'reuse')
                        seen[k]=tid
                    return z['codes'],z['usage']
                return budget.task(o,s,work)
            def audit(stage_name):
                integrity()
                check(set(seen)==set(mp),'missing')
                scores={}
                for k,n in mp.items():
                    tid,z=judge_check(root/s/k,s,project(s,n))
                    check(seen[k]==tid,'judge changed')
                    scores[k]=z['codes']
                path=root/(s+'.lock')
                if path.exists():
                    check(get(path)['scores']==scores,'score drift')
            stage(root,s,mp,job,audit)
            anchors[s]=digest(root/(s+'.lock'))
            ids.update(seen.values())
        integrity()
        check(len(ids)==60 and len(anchors)==5 and not budget.running and budget.remaining()==0,'incomplete')
        result=join(root,m)
        check(all(sum(counts.values())==5 for group in result['groups'].values() for counts in group.values()),'denominator')
        integrity()
        save(root/'revealed.json',dict(**result,mode=mode,usage=budget.used,anchors=anchors))
        return observations_by_id
    except BaseException as err:
        budget.halt(err)
        budget.settle()
        raise

def verify_config(path,seal,source):
    pinned(path,seal)
    cfg=get(path)
    check(cfg['scope']=='approved-new-e0-e1' and cfg['identity']==identity() and
          cfg['code']=={p.name:digest(p) for p in HERE.glob('*.py')} and
          cfg['cost']==estimate() and cfg['source']==fingerprint(source),'freeze')

def formal(seal):
    # 本階段不建立正式凍結檔、配置或位置。
    path=HERE/'approved.json'
    def guard():
        verify_config(path,seal,materials())
    guard()
    check(sys.dont_write_bytecode and Client.send.__module__=='rpc','runtime')
    root=HERE/'formal'
    root.mkdir()
    m=mapping()
    save(root/'assignment.json',m)
    def verify():
        guard()
        check(m==get(root/'assignment.json'),'assignment')
    execute(root/'batch',materials(),(OLD/'rubric.md').read_text(),m,verify,estimate(),'formal')

if __name__=='__main__':
    check(len(sys.argv)==3 and sys.argv[1]=='--approved-seal','not authorized')
    formal(sys.argv[2])
