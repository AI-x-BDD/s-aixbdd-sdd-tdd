from package import *
from costs import usage
def trace(o):
    p=o/'rpc'
    if not (p/'thread.json').exists():return dict(started=(o/'start.json').exists())
    tid,t,events,calls=proof(p)
    return dict(thread=tid,turns=t,tools=dict(Counter(x['tool'] for x in calls.values())),completed=[e['params']['turn']['id'] for e in events if e['method']=='turn/completed'],receipts=[f.name for f in (o/'vault').glob('*.receipt')],attempts=len(list((o/'vault').glob('attempt-*'))),confirmed=(o/'lock.json').exists())
if __name__=='__main__':
    r=Q/'formal'
    f=get(Q/'freeze.json');baseline.check(Q,f['files'])
    a=[trace(x) for x in sorted((r/'actors').glob('*'))]
    b=[s for s in ORDER if (r/(s+'.lock')).exists()]
    if (r/'actors.json').exists():chain(r,len(b))
    save(Q/'verified.json',dict(utc=utc(),actors=a,judges=len(list(r.glob('?/*/rpc/thread.json'))),locks=b,freeze=digest(Q/'freeze.json'),files=len(f['files']),history=audit()=={k:v for k,v in get(Q/'preflight.json').items() if k not in ['start','previous_batch','status']},status=get(Q/'preflight.json')['status']==subprocess.check_output(['git','-c','core.quotePath=false','status','--short'],text=True).splitlines(),revealed=(r/'revealed.json').exists()))
