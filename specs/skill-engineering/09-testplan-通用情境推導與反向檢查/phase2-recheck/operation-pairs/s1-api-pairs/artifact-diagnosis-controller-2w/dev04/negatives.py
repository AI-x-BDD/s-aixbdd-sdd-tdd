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
    budget.pending["A"]=0
    budget.price_all(synthetic(),lambda s,n:{'test':'例'})
    ready=threading.Barrier(2,timeout=5)
    def work(o,k,n,end):
        def callback():
            budget.dispatch(o,{'test':'例'})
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
    reject('post usage','budget',lambda:b.task(low/'job','A',lambda:(b.dispatch(low/'job'),dict(inputTokens=14000000,outputTokens=1))))
    check(b.stop and b.used==14000001,'over')
    # 另一件已預留，尚未進入評分器。
    cold=out/'cold'
    cold.mkdir()
    c=Ledger(estimate(),cold)
    waiting=threading.Event()
    release=threading.Event()
    def queued():
        waiting.set()
        check(release.wait(5),'wait')
        c.dispatch(cold/'queued')
        raise AssertionError('unexpected start')
    with ThreadPoolExecutor(2) as pool:
        future=pool.submit(c.task,cold/'queued','A',queued)
        check(waiting.wait(5),'queue')
        c.halt(ValueError('peer failed'))
        release.set()
        reject('unsent','stopped',future.result)
    c.settle()
    check(get(cold/'settlement.json')['notDispatched']==['queued'],'unsent')
    missing={'decision.md':'甲','review.md':'乙'}
    refs=[['轉寫','decision.md','甲','測'],['正確決定落實','review.md','乙','測']]
    ans=dict(codes='11',report='測',refs=json.dumps(refs))
    reject('column','column support',lambda:citations(missing,'T',ans))
    check_actor(o,DATA,allfiles=True)
    check(get(o/'start.json')['limit']==900 and inspect.signature(stage).parameters['limit'].default==1800,'limits')
    warn=out/'warning'
    warn.mkdir()
    w=Ledger(dict(A=1),warn)
    w.used=149999999
    w.task(warn/'test','A',lambda:(w.dispatch(warn/'test'),dict(inputTokens=1,outputTokens=1)))
    check(get(warn/'warning.json')['used']==150000001,'warning')
    reject('hard stop','budget',lambda:allowed(200000000,0,0))
    # 範本中兩組只改指定句，偏離時立即退回。
    altered=get(OLD/'instructions.json')
    altered['starts'][1]+='額外指令'
    with patch('bridge.get',return_value=altered):
        reject('second intervention','intervention',lambda:prompts(DATA))
    # 合成評分收據頁雜湊必須可還原。
    score=out/'R'/'mock'
    inputs=package(DATA,'R',o/'vault',False,[],'合成評分規則')
    J.grade(score,'R',inputs,1)
    page_copy=out/'badPage'
    shutil.copytree(score,page_copy)
    f=page_copy/'release.json'
    val=get(f)
    val['pages'][0][0][2]='0'*64
    f.chmod(0o600)
    f.write_bytes(enc(val))
    reject('page drift','page hashes',lambda:judge_check(page_copy,'R',inputs))
    # 真正揭組函式須在缺鎖時拒絕。
    try:
        join(r,synthetic())
    except FileNotFoundError:
        check(not (r/'revealed.json').exists(),'revealed')
    else:
        raise AssertionError('early join')
    # 只核驗新合成資料的映射結構，絕不讀取歷史批次。
    validate(synthetic())
    cfg=out/'synthetic-config.json'
    save(cfg,dict(scope='offline',source=fingerprint(DATA)))
    reject('not approved','freeze',lambda:verify_config(cfg,digest(cfg),DATA))
    reject('wrong seal','hash synthetic-config.json',lambda:verify_config(cfg,'0'*64,DATA))
    save(out/'passed.json' ,dict(cases=len(logrows(out/'cases.jsonl')),settlement=z,utc=utc()))

if __name__=='__main__':
    check(len(sys.argv)==2 and sys.argv[1].isalnum(),'name')
    with isolated():
        tests(HERE/'evidence'/sys.argv[1])
