"""只容許 2Q 可見清冊進入受測控制器。"""
from pathlib import Path
import json,sys,hashlib
root=Path(__file__).resolve().parent.parent/'artifact-diagnosis-workload-2q'
SEAL='285c5a2966e0923b1949afae3f50981da1f53b3d1cc1238c1e7039cddea00e23'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(p):return json.loads(p.read_bytes())
def valid(b):
    if not b:raise ValueError('2Q drift')
def verify():
    valid(digest(root/'freeze.json')==SEAL and digest(root/'manifest.json')=='df9d65cde163b2ac94ff0eac8edf447a2ee18e551ee9f8bb646c28516224cab3')
    f=get(root/'freeze.json')
    for path,table in ((root,f['code']),(root/'candidate',f['candidate'])):
        for name,h in table.items():
            valid(not (path/name).is_symlink() and digest(path/name)==h)
    return f
verify()
sys.path.insert(0,str(root))
import checks
def sample(k):
    f=verify()
    folder=root/f['visible'][k]
    valid(folder==root/'candidate/data'/k/'visible' and not folder.is_symlink())
    d={p.name:p.read_bytes().decode() for p in sorted(folder.iterdir())}
    valid(len(d)==22 and list(d)==sorted(get(root/'candidate/audit'/k/'pages.json')['pages']))
    return d,get(root/'instructions.json')
def key(k):
    return get(root/'candidate/audit'/k/'derived.json')
def inspect_keys():
    for k in ['P1','P2','P3']:
        d,_=sample(k)
        y=checks.derive(d)
        valid(y==key(k))
        raw=d['draft.md']
        for s in ['review','final']:
            checks.document(y[s],raw,y[s])
            valid((root/'candidate/data'/k/'control'/(s+'.md')).read_bytes()==y[s].encode())
        valid(y['decisions']==get(root/'candidate/data'/k/'control/decisions.json'))
        try:checks.document(raw,raw,y['review'])
        except ValueError:pass
        else:raise ValueError('bad key')
        try:checks.decision('',y['decisions'])
        except ValueError:pass
        else:raise ValueError('empty')
def check_text(i,txt,raw,k):
    result=dict(chars=len(txt),passKey=False,hasCR='\r' in txt)
    if i==0:
        result.update(reasonSemantics='未知')
        try:result.update(checks.decision(txt,k['decisions']),passKey=True)
        except ValueError as e:result['failure']=str(e)
        return result
    expected=k[['review','final'][i-1]]
    result['bytesEqual']=txt.encode()==expected.encode()
    try:
        result['protectedBytes']=checks.protection(txt,raw)['bytes']
        result['protection']=True
    except ValueError as e:
        result.update(protection=False,protectionError=str(e))
    try:
        target=checks.sections(expected)[0]
        units=checks.sections(txt)[0]
        result['wrongSections']=sum(x not in units or units[x][2]!=v[2] for x,v in target.items())
    except ValueError:result['wrongSections']=None
    try:
        checks.document(txt,raw,expected)
        result['passKey']=True
    except ValueError as e:result['failure']=str(e)
    return result
