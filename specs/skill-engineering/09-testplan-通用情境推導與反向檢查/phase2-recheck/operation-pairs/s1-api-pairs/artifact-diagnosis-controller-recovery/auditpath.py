from livecheck import *
from preflight import H
import inspect,difflib
def candidate(name):
    f=R/name;f.mkdir()
    code={k.__qualname__:[P(inspect.getfile(k)).name,inspect.getsourcelines(k)[1],sha(inspect.getsource(k).encode())] for k in (perform,Client.turn,Client.__enter__,Workspace.call,classify,Vault.call,Vault.complete,closed,inspect_live,verify_rpc)}
    save(f/'functions.json',code)
    diff=''
    for k in sorted(list(Q.glob('*.py'))+list(R.glob('*.py'))+list((R/'tests').glob('*.py'))):
        prev=H/k.name if k.parent==Q else None
        old=prev.read_text() if prev and prev.exists() else ''
        diff+=''.join(difflib.unified_diff(old.splitlines(True),k.read_text().splitlines(True),fromfile='2B/'+k.name if old else '/dev/null',tofile=str(k.relative_to(R))))
    put(f/'delta.diff',diff.encode())
    check(ACT==get(H/'probe01/one/thread.json')['tools'],'tools')
    old=(H/'rpc.py').read_text()
    check(all(inspect.getsource(k) in old for k in (Client.__init__,Client.__enter__)),'entry')
    check(len(get(R/'regression/b01/passed.json'))==12 and len(get(R/'classification-tests.json')['counts'])==12,'controls')
    save(f/'candidate.json',dict(utc=utc(),files=stamp(R),toolhash=sha(enc(ACT))))
if __name__=='__main__':candidate(sys.argv[1])
