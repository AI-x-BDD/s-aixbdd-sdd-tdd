"""故障只作用於獨立離線資料，禁止重用任何真實位置。"""
from offline import *
import shutil
import entry

def tests(out):
    out.mkdir()
    save(out/'plan.json',dict(scope='synthetic only',code={p.name:digest(p) for p in HERE.glob('*.py')}))
    def reject(name,reason,fn):
        try:
            fn()
        except ValueError as e:
            check(str(e)==reason,name+': '+str(e))
            record(out/'cases.jsonl',dict(name=name,expected=reason,actual=str(e)))
            return
        raise AssertionError(name)
    arms,_=prompts(DATA)
    wrong='project/站點/班次/站點/班次/時刻.md'
    target='project/站點/班次/時刻.md'
    check(candidates(wrong,DATA)=={target},'reverse')
    reject('outside','outside_input',lambda:classify('hidden.md',DATA))
    reject('ambiguous','ambiguous',lambda:classify('a/a/b/b/f',{'a/b/b/f','a/a/b/f'}))
    reject('expired','timeout',lambda:deadline(time.monotonic()-1))
    reject('budget','budget',lambda:allowed(1,199999999,1))
    reject('unknown usage','budget',lambda:allowed(None,0,0))
    folder=out/'leak'
    folder.mkdir()
    put(folder/'review.md',b'test-secret')
    reject('secret','leak',lambda:package(DATA,'R',folder,False,['test-secret'],'test'))
    reject('false success','missing_status',lambda:opportunity({'status.md':'M'},'F',{'codes':'111111'}))
    reject('bad refs','reference',lambda:J.parse({'review.md':'test'},'R',dict(report='test',codes='111111',
        refs=json.dumps([['E1','review.md','absent','why']]))))
    bad=synthetic()
    bad['order'][0]=bad['order'][1]
    reject('reuse','pairs',lambda:validate(bad))
    def tamper(key,value):
        global_script=actor_script
        def script(self,text):
            tasks=global_script(self,text)
            if self.seq==0:
                if key=='omit':
                    tasks.pop(0)
                elif key=='outside':
                    tasks.insert(0,('read_page',dict(document='hidden.md',page=1)))
            return tasks
        with patch('offline.actor_script',script):
            run_actor(out/key,DATA,arms[0],lambda:None)
    reject('missing page','required_pages',lambda:tamper('omit',0))
    reject('unapproved','outside_input',lambda:tamper('outside',0))
    o=out/'a3'
    run_actor(o,DATA,arms[0],lambda:None)
    f=next((o/'vault/rejections').glob('*.json'))
    # 只變更獨立副本。
    copy=out/'tamper'
    shutil.copytree(o,copy)
    f=copy/f.relative_to(o)
    z=get(f)
    z['after']['version']+=1
    f.chmod(0o600)
    f.write_bytes(enc(z))
    reject('state drift','denial',lambda:observations(copy,DATA,arms[0]))
    reject('seal drift','rebuild',lambda:recover(copy))
    reject('unexpected prompt','render',lambda:observations(o,DATA,arms[1]))
    r=out/'lock'
    (r/'actors').mkdir(parents=True)
    save(r/'actors.json',dict(files={}))
    # 尚未產生第一鎖。
    try:
        chain(r,5)
    except FileNotFoundError:
        record(out/'cases.jsonl',dict(name='no early reveal',expected='missing lock',actual='missing lock'))
    else:
        raise AssertionError('chain')
    # 模擬同波兩件。一件失敗，另一件已送出且已閉合。
    stop=out/'stop'
    (stop/'actors').mkdir(parents=True)
    save(stop/'actors.json',dict(files={}))
    budget=Ledger(estimate(),stop)
    ready=threading.Barrier(2,timeout=5)
    def work(o,k,n,end):
        def callback():
            ready.wait()
            if k=='mock-R0':
                raise ValueError('injected')
            with_failure.wait(5)
            return '111111',dict(inputTokens=100,outputTokens=1)
        try:
            return budget.task(o,'R',callback)
        except BaseException:
            with_failure.set()
            raise
    with_failure=threading.Event()
    reject('wave','injected',lambda:stage(stop,'R',synthetic()['maps']['R'],work,lambda s:None))
    budget.settle()
    z=get(stop/'settlement.json')
    check(z['used']==101 and z['inFlight']=={'mock-R0':None} and get(stop/'STOP.json')['error']=='injected'
        and not (stop/'R.lock').exists() and sum(x['action']=='check' for x in logrows(stop/'ledger.jsonl'))==2,'propagation')
    reject('halted','start',lambda:budget.begin(stop/'new','R'))
    low=out/'reserve'
    low.mkdir()
    b=Ledger(estimate(),low)
    reject('post usage','budget',lambda:b.task(low/'job','A',lambda:(None,dict(inputTokens=14000000,outputTokens=1))))
    check(b.stop and b.used==14000001,'over')
    save(out/'passed.json',dict(cases=len(logrows(out/'cases.jsonl')),settlement=z,utc=utc()))

if __name__=='__main__':
    check(len(sys.argv)==2 and sys.argv[1].isalnum(),'name')
    with isolated():
        tests(HERE/'evidence'/sys.argv[1])
