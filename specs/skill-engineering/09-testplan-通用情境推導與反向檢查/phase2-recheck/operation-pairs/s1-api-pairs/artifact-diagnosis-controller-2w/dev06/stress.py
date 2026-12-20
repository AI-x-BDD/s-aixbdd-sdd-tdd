"""2H 合成故障及邊界檢查。"""
from offline import *
from startup import REQUIRED
from ledger import page_price

def stress(out):
    out.mkdir()
    save(out/'plan.json',dict(code={p.name:digest(p) for p in HERE.glob('*.py')},policy=policy()))
    def case(label,**kw):
        record(out/'checks.jsonl',dict(name=label,**kw))
    def reject(label,reason,fn):
        try:
            fn()
        except ValueError as err:
            check(str(err)==reason,label+':'+str(err))
            case(label,reason=reason)
            return
        raise AssertionError(label)
    def fresh(name):
        root=out/name
        root.mkdir()
        return Ledger(estimate(),root)
    def actor(name):
        b=fresh(name)
        o=b.root/'actor'
        b.begin(o,'A')
        b.dispatch(o)
        b.checkpoint(o,0,0)
        return b,o
    b,o=actor('replace')
    b.checkpoint(o,1,4000000)
    check(b.running[o]==11634671 and b.used==0,'replacement')
    b.checkpoint(o,2,9000000)
    check(b.running[o]==11954671 and b.used==0,'delta')
    case('replace-once')
    reject('repeat','turn order',lambda:b.checkpoint(o,2,9000000))
    b,o=actor('down')
    b.checkpoint(o,1,3000000)
    reject('rollback','cumulative',lambda:b.checkpoint(o,2,2999999))
    b,o=actor('warning')
    b.pending=Counter()
    b.used=148000000
    b.checkpoint(o,1,2000000)
    check(get(b.root/'warning.json')['used']==WARNING,'warning')
    case('warning-at-boundary')
    b,o=actor('exact')
    b.checkpoint(o,1,5900962)
    check(sum(b.snapshot().values())==CAP,'exact cap')
    case('exact-projected')
    b,o=actor('oneover')
    reject('over-by-one','budget',lambda:b.checkpoint(o,1,5900963))
    for i,usage in [(1,[6000000]),(2,[3000000,11000000])]:
        root=out/('guard'+str(i))
        def charge(client):
            return usage[client.seq]-1-len(client.pending)
        with patch('offline.simulated_input',charge):
            reject('stop-before-'+str(i+1),'budget',lambda:execute(root,DATA,'合成',synthetic(),lambda:None,estimate(),'offline'))
        checkpoint=get(root/'settlement.json')
        check(checkpoint['used']==0 and checkpoint['lowerBound']==usage[-1] and
              checkpoint['inFlight']=={'a0':usage[-1]} and not (root/'actors/a0/record.json').exists()
              and len(logrows(root/'actors/a0/rpc/inputs.jsonl'))==i and not (root/'R').exists(),'guard stop')
        case('settled-'+str(i),amount=usage[-1])
    # 模擬下一回合請求送出、開始回覆尚未到達。
    import offline
    base_send=offline.send
    def drop(client,msg):
        if msg.get('method')=='turn/start' and client.seq==0:
            raise ValueError('no reply')
        return base_send(client,msg)
    lost=out/'lost'
    with patch.object(Client,'send',drop):
        reject('unacknowledged','no reply',lambda:execute(lost,DATA,'合成',synthetic(),lambda:None,estimate(),'offline'))
    z=get(lost/'settlement.json')
    check(z['unknown']==['a0'] and z['lowerBound']==841 and z['used']==0,'lost tail')
    case('prior-closed-only',lower=z['lowerBound'])
    b,o=actor('unknown')
    b.checkpoint(o,1,2000000)
    b.halt(ValueError('interrupt'))
    b.settle()
    z=get(b.root/'settlement.json')
    check(z['lowerBound']==2000000 and z['unknown']==['actor'],'partial lower')
    case('unknown-tail')
    b=fresh('unpriced')
    reject('no-grade-before-price','pricing missing',lambda:b.begin(b.root/'R'/'x','R'))
    m=synthetic()
    def docs(s,n):
        count=BASE_PAGES[s]+(1 if n=='a0' else 0)
        return {'合成.md':('甲'*6499+'\n')*count}
    b=fresh('growth')
    b.pending['A']=0
    b.price_all(m,docs)
    table=get(b.root/'pricing.json')['jobs']
    check(len(table)==50 and sum(x['price']>x['base'] for x in table)==5,'growth')
    for row in table:
        s=row['role']
        n=row['pages']
        q=BASE_PAGES[s]
        check((row['price']-1)*q*q<row['base']*n*n<=row['price']*q*q,'ceil')
    prior=b.remaining()
    o=b.root/'R'/'mock-R0'
    b.begin(o,'R')
    check(b.remaining()+b.running[o]==prior and b.running[o]>b.cost['R'],'transfer')
    case('per-job-rounding-and-transfer',total=prior)
    reject('changed-view','projection drift',lambda:b.dispatch(o,{'合成.md':'竄改'}))
    b=fresh('growth-stop')
    b.pending['A']=0
    b.used=109503630
    reject('projection-over','budget',lambda:b.price_all(m,lambda s,n:docs(s,'a0')))
    check(b.stop and not b.started and not (b.root/'R').exists(),'before grading')
    b=fresh('concurrent')
    b.pending['A']=0
    b.used=109503630
    b.price_all(m,lambda s,n:docs(s,"a1"))
    sync=threading.Barrier(2,timeout=5)
    def settle(i):
        p=b.root/'R'/('mock-R'+str(i))
        def work():
            b.dispatch(p,docs("R","a1"))
            sync.wait()
            return None,dict(inputTokens=3100000,outputTokens=1)
        try:
            b.task(p,'R',work)
        except ValueError as err:
            return str(err)
        return 'done'
    with ThreadPoolExecutor(2) as pool:
        states=sorted(pool.map(settle,[0,1]))
    check(states==['budget','done'] and b.stop and not b.running and b.used==115703632,'parallel')
    case('concurrent-excess',states=states)
    reject('no-next-wave','start',lambda:b.begin(b.root/'R'/'mock-R2','R'))
    def fail():
        raise ValueError('injected')
    def no_call(*args):
        raise AssertionError('not allowed')
    for key in REQUIRED:
        lock=out/('probe-'+key)
        root=out/('unused-'+key)
        bad=dict(REQUIRED,**{key:False})
        def attempt():
            startup(lock,root,lambda:None,lambda:bad,no_call,no_call)
        reject(key,'service',attempt)
        check(not root.exists() and get(lock/'STOP.json')['phase']=='service','preflight')
        before=stamp(lock)
        reject('reentry-'+key,'reentry',attempt)
        check(before==stamp(lock),'stop overwritten')
    for step in ['service','assignment','batch']:
        lock=out/('lock-'+step)
        root=out/('scratch-'+step)
        def attempt():
            startup(lock,root,lambda:None,fail if step=='service' else lambda:REQUIRED,
                    fail if step=='assignment' else synthetic,lambda *args:fail())
        reject('interrupt-'+step,'injected',attempt)
        check(get(lock/'STOP.json')['phase']==step,'wrong phase')
        reject('unsafe-'+step,'reentry',attempt)
    for missing in ['service.json','lock','batch-stop']:
        lock=out/('tamper-'+missing)
        root=out/('test-'+missing)
        def changed(batch,m,guard):
            if missing=='lock':
                lock.rename(out/'moved-lock')
            elif missing=='batch-stop':
                save(batch/'STOP.json',dict(error='test'))
            else:
                (lock/missing).rename(lock/'moved')
            guard()
        try:
            startup(lock,root,lambda:None,lambda:REQUIRED,synthetic,changed)
        except (FileNotFoundError,ValueError):
            path=lock/'STOP.json' if lock.is_dir() else lock.with_suffix('.STOP.json')
            check(get(path)['phase']=='batch','missing stop')
            case('tamper-'+missing)
        else:
            raise AssertionError('drift')
    lock=out/'race' 
    def compete(i):
        try:
            startup(lock,out/'race-root',lambda:None,lambda:REQUIRED,synthetic,lambda *args:'ok')
            return True
        except (FileExistsError,ValueError):
            return False
    with ThreadPoolExecutor(2) as pool:
        check(sum(pool.map(compete,[0,1]))==1 and (lock/'complete.json').exists(),'exclusive')
    case('exclusive')
    save(out/'passed.json',dict(cases=len(logrows(out/'checks.jsonl')),utc=utc()))
if __name__=='__main__':
    check(len(sys.argv)==2 and sys.argv[1].isalnum(),'name')
    with isolated():
        stress(HERE/'evidence'/sys.argv[1])
