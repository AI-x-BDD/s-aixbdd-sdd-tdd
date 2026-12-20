"""第 09 輪 Phase 2。只載入白名單來源，禁止混入舊批次模組。"""
import hashlib, importlib.util, inspect, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OLD = BASE/'artifact-diagnosis-e0-e1'
C = BASE/'artifact-diagnosis-controller-recovery'
D = BASE/'artifact-diagnosis-controller-recovery-2d'
E = BASE/'artifact-diagnosis-readiness-2e'
ROOT = HERE.parents[6]

def pinned(path, expected):
    if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('hash '+path.name)

def dependencies():
    pinned(C/'manifest.json','aed7826ff8215a7b853da7f7222adafa2a8b36f7adcf5f5bebf94fbaeddb0375')
    pinned(D/'manifest.json','ac44099f71135c97d1d374f2048aaf5d4313e3e316254fe1b7ae6cdc1e582b80')
    pinned(OLD/'freeze.json','8edc121eecd2ecafb5c1274060718be08613d0ff5f4135a1664a148c1e75fc31')
    pinned(E/'contract.md','9d548638d34f04cd8f8a65ba957634caa9ec4cad287070b38149437b977fe152')
    old=json.loads((OLD/'freeze.json').read_bytes())['files']
    for name in ['judge.py','instructions.json','preflight.json','estimate.json','rubric.md','protocol.md','contract.md']:
        pinned(OLD/name,old[name])
    files=json.loads((C/'manifest.json').read_bytes())['files']
    pinned(C/'freeze.json',files['freeze.json'])
    pinned(D/'baseline.json',json.loads((D/'manifest.json').read_bytes())['files']['baseline.json'])
    for name,h in json.loads((C/'freeze.json').read_bytes())['files'].items():
        if name.startswith('controller/') and name.endswith('.py'):
            pinned(C/name,h)

dependencies()
sys.path.insert(0,str(HERE/'controller'))
from budget import *
import trials
spec=importlib.util.spec_from_file_location('formal_judge',OLD/'judge.py')
J=importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
J.meter=closed
EXTRA='若無法確認誰造成結果，請明列在原操作前提下仍能驗證的結果。'

def identity():
    dependencies()
    chain=get(D/'baseline.json')['chain']
    for f in [perform,Client.turn,Workspace.call,Workspace.dispatch,classify,Vault.call,closed]:
        name,h,fn=chain[f.__qualname__]
        check(P(inspect.getfile(f)).resolve()==HERE/name and digest(C/name)==h,'implementation')
        if f not in (Workspace.call,Workspace.dispatch):
            check(sha(inspect.getsource(f).encode())==fn,'preserved function')
    for path in (HERE/'controller').glob('*.py'):
        check(P(sys.modules[path.stem].__file__).resolve()==path,'origin')
    check(J.grade.__globals__['Client'] is Client and J.meter is closed and
          J.perform is trials.perform is perform and J.FILES==FILES and J.ORDER==ORDER,'judge')
    i=get(OLD/'instructions.json')
    check(i['tools']==[ACT[:7],J.JT] and len(ACT)==8 and ACT[-1]['name']=='replace_batch' and len(J.JT)==2,'tools')
    return dict(modules={p.name:digest(p) for p in (HERE/'controller').glob('*.py')},
                judge=digest(OLD/'judge.py'),meter='closed',legacyTools=sha(enc(i['tools'])),tools=sha(enc([ACT,J.JT])))

def layout(d):
    check(len(d)==22 and sum(len(pages(x)) for x in d.values())==40,'40 pages')
    namespace(d,set(NAMES)|{'current','gate.md','next6.md','next7.md'})

def materials():
    result={}
    for name,ref in get(OLD/'preflight.json')['inputs'].items():
        if name=='draft.md':
            path=BASE/'late-release/samples/03/draft.md'
        else:
            check(name.startswith('project/') and '..' not in P(name).parts,'path')
            parent=ROOT if name.startswith('project/.agents/') else BASE/'late-release/common/project'
            path=parent/name[8:]
        pinned(path,ref['hash'])
        result[name]=path.read_bytes().decode()
        check([sha(x.encode()) for x in pages(result[name])]==ref['pages'],'pages')
    layout(result)
    return result

def prompts(d):
    i=get(OLD/'instructions.json')
    result=[[x,*i['later']] for x in i['starts']]
    check(len(result)==2 and len(i['later'])==2,'arms')
    before='形成修改決定前，依各項可確認的操作前狀態，推導操作後允許與禁止的狀態轉移。'
    check(before+EXTRA+'在實際編輯前' in result[1][0],'position')
    hashes=[]
    for n in range(3):
        v=dict(d,**{k:'共同樣本' for k in NAMES[:n]},current='共同暫稿')
        a,b=[render(p[n],n,'00000000','aaaaaaaa',v).encode() for p in result]
        x=EXTRA.encode()
        check((b.count(x)==1 and b.index(x)==624 and b.replace(x,b'')==a) if not n else a==b,'intervention')
        hashes.append([sha(a),sha(b)])
    return result,hashes

# 逐回合估計：D1 首回合 + 4 頁，後續 35、17 次各再保留 1 次。
TURN_COST=(2795692+4*130000,36*130000,18*130000)
ACTOR_FLOOR=10950363
BUFFER=ACTOR_FLOOR-sum(TURN_COST)
BASE_PAGES=dict(R=24,F=24,D=18,T=25,K=31)
CAP=200000000
WARNING=150000000

def estimate():
    costs=get(OLD/'estimate.json')['reserves'].copy()
    costs['A']=max(ACTOR_FLOOR,sum(TURN_COST))
    check(BUFFER==614671 and sum(costs.values())*10==197414730,'estimate')
    return costs

def policy():
    return dict(turns=list(TURN_COST),buffer=BUFFER,basePages=BASE_PAGES,
                floor=ACTOR_FLOOR,exponent=2,warning=WARNING,stop=CAP)
