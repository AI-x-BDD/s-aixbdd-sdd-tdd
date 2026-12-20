"""第 09 輪 Phase 2。只載入白名單來源，禁止混入舊批次模組。"""
import hashlib, importlib.util, inspect, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'controller'))
from budget import *
import synthetic_pages as J
OLD=HERE
EXTRA='若無法確認誰造成結果，請明列在原操作前提下仍能驗證的結果。'

def identity():
    modules={}
    for path in (HERE/'controller').glob('*.py'):
        check(P(sys.modules[path.stem].__file__).resolve()==path,'origin')
        modules[path.name]=digest(path)
    check(len(ACT)==8 and ACT[-1]['name']=='replace_batch','tools')
    return dict(modules=modules,legacyTools=sha(enc([ACT[:7],J.JT])),tools=sha(enc([ACT,J.JT])))

def layout(d):
    check(len(d)==22 and sum(len(pages(x)) for x in d.values())==40,'40 pages')
    namespace(d,set(NAMES)|{'current','gate.md','next6.md','next7.md'})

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
    costs=dict(D=912959,F=1643345,K=2831347,R=1643507,T=1759952)
    costs['A']=max(ACTOR_FLOOR,sum(TURN_COST))
    check(BUFFER==614671 and sum(costs.values())*10==197414730,'estimate')
    return costs

def policy():
    return dict(turns=list(TURN_COST),buffer=BUFFER,basePages=BASE_PAGES,
                floor=ACTOR_FLOOR,exponent=2,warning=WARNING,stop=CAP)
def pinned(path, expected):
    if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('hash '+path.name)

