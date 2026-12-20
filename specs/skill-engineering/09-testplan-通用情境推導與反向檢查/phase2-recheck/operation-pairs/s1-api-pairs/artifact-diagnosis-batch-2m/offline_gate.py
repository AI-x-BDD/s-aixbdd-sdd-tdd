"""只在離線執行。使用每輪全新輸出目錄並核對凍結。"""
import sys,runpy,difflib
from pathlib import Path
def no_external(event,args):
    if event in ('subprocess.Popen','os.system','os.posix_spawn','socket.connect','socket.getaddrinfo'):
        raise RuntimeError('offline')
sys.addaudithook(no_external)
from bridge import *
from offline import DATA
H=BASE/'artifact-diagnosis-integration-2h'
inputs=['acceptance-plan.md','plan.json','oracle.json','changes.diff']
jobs={'mechanical':['tests/mechanical.py','a01'],'regress':['tests/regress.py','b01'],
      'transport':['tests/transport.py','sim01'],'cut':['tests/checkpoints.py','cut01','sim01'],
      'decision':['tests/correctness.py'],'batch':['batch_checks.py','batch'],
      'fault':['negatives.py','fault'],'stress':['stress.py','stress'],'final':['offline.py','final']}

def history():
    pinned(H/'manifest.json','9fc755ea597ae05dab42ae39c2c5661cea25ce874cdcf5264a773241bc2bb57c')
    totals={}
    for path in (H,C,D,BASE/'artifact-diagnosis-integration-2f'):
        if path.name.endswith('2f'):
            pinned(path/'manifest.json','3586cbf4bae91f849c13457c771224560a654330615936f97c4aeb6668735ae7')
        files=get(path/'manifest.json')['files']
        for name,h in files.items():
            check('formal' not in P(name).parts and '..' not in P(name).parts and not P(name).is_absolute(),'scope')
            pinned(path/name,h)
        totals[path.name]=len(files)
    pinned(E/'readiness.md','90887e6eb625cbda87ce889871998fa3c1a984ce4080398f454399cc625d176e')
    pinned(H/'approved.json','6ec02553e8af77240446a7f38930f53414f2c608c51fe2405ffc8c89a5083a92')
    v4=get(BASE/'v4-results/v4.json')
    for k,h in v4.items():pinned(ROOT/k,h)
    totals['v4']=len(v4)
    j=BASE/'artifact-diagnosis-formal-2j'
    for line in (j/'SHA256SUMS').read_text().splitlines():
        h,name=line.split()
        check(name in ('report.md','summary.json'),'public only')
        pinned(j/name,h)
        totals[name]=h
    return totals

def code():
    paths=[*HERE.glob('*.py'),*(HERE/'controller').glob('*.py'),*(HERE/'tests').glob('*.py'),
           *(HERE/k for k in inputs),*(p for p in (HERE/'synthetic-inputs').rglob('*') if p.is_file())]
    return {str(p.relative_to(HERE)):digest(p) for p in paths}

def freeze():
    hist=history()
    diff=[]
    for key in sorted(set(code_paths())):
        parent=C if key.startswith(('controller/','tests/')) or key=='livecheck.py' else H
        source=parent/key
        old=source.read_text().splitlines(True) if source.exists() else []
        diff.extend(difflib.unified_diff(old,(HERE/key).read_text().splitlines(True),
                    fromfile=parent.name+'/'+key if old else '/dev/null',tofile='2M/'+key))
    put(HERE/'changes.diff',''.join(diff).encode())
    layout(DATA)
    _,renders=prompts(DATA)
    save(HERE/'freeze.json',dict(scope='offline-2m',utc=utc(),files=code(),jobs=jobs,identity=identity(),
         history=hist,tools=ACT,syntheticRender=renders,policy=policy(),cost=estimate()))

def code_paths():
    for path in [*HERE.glob('*.py'),*(HERE/'controller').glob('*.py'),*(HERE/'tests').glob('*.py')]:
        yield str(path.relative_to(HERE))

def guard():
    pinned(HERE/'freeze.json',sys.argv[2])
    f=get(HERE/'freeze.json')
    check(f['scope']=='offline-2m' and f['files']==code() and f['identity']==identity()
          and f['jobs']==jobs and f['tools']==ACT and f['policy']==policy(),'drift')

if __name__=='__main__':
    check(sys.dont_write_bytecode,'use -B')
    key=sys.argv[1]
    if key=='freeze':
        freeze()
        print(digest(HERE/'freeze.json'))
    else:
        guard()
        claim=HERE/'evidence'/('run-'+key)
        claim.mkdir()
        save(claim/'start.json',dict(utc=utc(),seal=sys.argv[2]))
        argv=jobs[key]
        old=sys.argv
        try:
            sys.argv=argv.copy()
            runpy.run_path(str(HERE/argv[0]),run_name='__main__')
        except BaseException as err:
            save(claim/'STOP.json',dict(utc=utc(),error=type(err).__name__))
            raise
        finally:
            sys.argv=old
        guard()
        save(claim/'done.json',dict(utc=utc()))
