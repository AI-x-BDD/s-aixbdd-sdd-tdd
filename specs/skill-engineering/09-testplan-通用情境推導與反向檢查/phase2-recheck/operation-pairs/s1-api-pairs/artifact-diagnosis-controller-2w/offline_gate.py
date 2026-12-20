"""只接受預先凍結的合成測試。各輸出目錄只可使用一次。"""
import sys,io,contextlib,difflib

def isolated(event,args):
    if event.startswith(('socket.','subprocess.','os.system','os.exec','os.posix_spawn','os.fork')):
        raise RuntimeError('offline')
sys.addaudithook(isolated)
if not sys.dont_write_bytecode or not __debug__:raise SystemExit('python3 -B')
from bridge import *
import history,validation,single,gate,livecheck
M=HERE.parent/'artifact-diagnosis-batch-2m'
T=HERE.parent/'artifact-diagnosis-independent-2t'
U=HERE.parent/'artifact-diagnosis-live-2u'
E=HERE/'evidence'
EXPECTED=dict(zip(['V%02d'%n for n in range(1,13)],[3,9,3,6,4,3,14,4,5,4,1,1]))
def files():
    paths=[*HERE.glob('*.py'),*(HERE/'controller').glob('*.py'),*(HERE/'tests').glob('*.py'),
           *(HERE/k for k in ['instructions.json','plan.json','oracle.json','acceptance-plan.md','plan.sha256','dev.sh']),
           *(p for p in (HERE/'synthetic-inputs').rglob('*') if p.is_file())]
    return {str(p.relative_to(HERE)):digest(p) for p in sorted(paths)}
def source():
    pinned(U/'manifest.json','bb8983e6365668169fe243b8a21360df01d8df9dacc9195133b3cb8aa85bf0e0')
    pinned(M/'freeze.json','d9318f79fcb6c4f7a90e993e3898d89cab73a007e3ae7144570104815e6f2943')
    base=get(M/'freeze.json')
    check(ACT==base['tools'] and estimate()==base['cost'] and policy()==base['policy'],'base')
    pins={}
    diff=[]
    for key in files():
        if key in base['files'] and key!='acceptance-plan.md':
            path=M/key
            pinned(path,base['files'][key])
            if not key.endswith('.py'):pinned(HERE/key,digest(path))
        elif key in ('gate.py','gate_tests.py'):path=T/key
        elif key=='single.py':path=U/'run.py'
        else:path=None
        if path:pins[str(path.relative_to(HERE.parent))]=digest(path)
        if key.endswith('.py'):
            diff.extend(difflib.unified_diff(path.read_text().splitlines(True) if path else [],
                    (HERE/key).read_text().splitlines(True),str(path.relative_to(HERE.parent)) if path else '/dev/null','2W/'+key))
    for old,names in [('controller-recovery',['tests/'+p.name for p in (HERE/'tests').glob('*.py')]),
                      ('integration-2h',['ledger.py','negatives.py','stress.py'])]:
        for key in names:
            path=HERE.parent/('artifact-diagnosis-'+old)/key
            pinned(path,digest(M/key))
            pins[str(path.relative_to(HERE.parent))]=digest(path)
    return pins,''.join(diff).encode()
def origins():
    result={}
    for name,module in list(sys.modules.items()):
        if not getattr(module,'__file__',None):continue
        path=P(module.__file__).resolve()
        if HERE.parent in path.parents:
            check(path.parent in (HERE,HERE/'controller'),'origin')
            result[name]=str(path.relative_to(HERE))
    check(single.run_actor is validation.run_actor and perform.__globals__['Client'] is Client and
          Client.turn.__globals__['Meter'] is Meter and single.closed is closed,'chain')
    return result
def config():
    pins,diff=source()
    pinned(HERE/'changes.diff',sha(diff))
    pinned(HERE/'acceptance-plan.md',(HERE/'plan.sha256').read_text().split()[0])
    return dict(files=files(),baseline=pins,diff=sha(diff),identity=identity(),paths=origins(),
                scope='2W-offline',liveAuthorized=False,tools=ACT,policy=gate.POLICY,
                expected=EXPECTED,jobs=history.jobs)
def freeze():
    put(HERE/'changes.diff',source()[1])
    save(HERE/'freeze.json',dict(utc=utc(),config=config()))
    print(digest(HERE/'freeze.json'))
def guard(seal):
    pinned(HERE/'freeze.json',seal)
    check(enc(config())==enc(get(HERE/'freeze.json')['config']),'drift')
def summary():
    v=get(E/'validation/passed.json')
    assert v['canaryAbsent'] and v['counts']==EXPECTED
    assert len(logrows(E/'validation/results.jsonl'))==sum(EXPECTED.values())
    counts=dict(mechanical=len(logrows(HERE/'mechanical/a01/results.jsonl')),
                regression=len(get(HERE/'regression/b01/passed.json')),
                transport=sum(get(HERE/f'mechanical/sim01/S{i}/result.json')['passed'] for i in range(1,7)),
                batch=len(logrows(E/'batch/results.jsonl')),equivalent=len(get(E/'batch/plan.json')['cases']),
                fault=len(logrows(E/'fault/cases.jsonl')),stress=len(logrows(E/'stress/checks.jsonl')),
                single=get(E/'gate-tests.json')['count'])
    assert counts==dict(mechanical=64,regression=12,transport=6,batch=95,equivalent=41,fault=25,stress=37,single=29)
    assert get(HERE/'regression/cut01/passed.json')['tamper']=='stop'
    assert get(E/'final/passed.json')['modelCalls']==0
    return counts
def run(seal):
    guard(seal)
    save(E/'claim.json',dict(utc=utc(),seal=seal))
    capture=io.StringIO()
    try:
        with contextlib.redirect_stdout(capture),contextlib.redirect_stderr(capture):
            validation.test(E/'validation')
            history.run()
        assert validation.SECRET not in capture.getvalue()
        guard(seal)
        save(E/'passed.json',dict(utc=utc(),seal=seal,paths=origins(),checks=summary(),
             cases=EXPECTED,modelCalls=0,outputCanaryAbsent=True))
    except BaseException as err:
        frames=[]
        tb=err.__traceback__
        while tb:
            p=P(tb.tb_frame.f_code.co_filename)
            if HERE in p.parents:frames.append([p.name,tb.tb_lineno])
            tb=tb.tb_next
        save(E/'STOP.json',dict(utc=utc(),frames=frames))
        raise SystemExit('STOP') from None
if __name__=='__main__':
    if sys.argv[1:] == ['freeze']:freeze()
    elif sys.argv[1]=='run':run(sys.argv[2])
    elif sys.argv[1]=='verify':
        guard(sys.argv[2])
        assert summary()==get(E/'passed.json')['checks'] and not (E/'STOP.json').exists()
        print('verified')
    else:raise SystemExit('offline')
