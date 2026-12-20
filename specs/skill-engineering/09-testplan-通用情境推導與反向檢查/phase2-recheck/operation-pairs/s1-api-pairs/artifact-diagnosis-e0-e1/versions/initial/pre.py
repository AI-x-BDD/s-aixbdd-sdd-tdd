from access import *
import baseline
def audit():
    a=setup_hashes()
    a['dependencies']=baseline.history()
    for n in ('artifact-diagnosis-autonomy','artifact-diagnosis-prototype','attribution-preservation-controller-v2'):
        f=B/n/'manifest.json'
        a['history'][n]=[baseline.check(f.parent,get(f)['files']),digest(f)]
    r=B/'artifact-diagnosis-autonomy'
    a['2A']=baseline.check(r,get(r/'controller/frozen.json')['files'])
    v=B/'attribution-preservation-v2'
    files=baseline.inputs()
    check({k:digest(p) for k,p in files.items()}==get(v/'freeze.json')['inputs'],'original')
    a['inputs']={}
    for k,p in files.items():
        s=p.read_bytes().decode();ps=pages(s)
        check(''.join(access({k:s},'read_page',dict(document=k,page=i+1)) for i in range(len(ps)))==s,'page')
        a['inputs'][k]=dict(bytes=p.stat().st_size,chars=len(s),pages=[sha(t.encode()) for t in ps],hash=digest(p))
    return a
if __name__=='__main__':
    a=audit()
    a.update(start='2026-12-18T14:10:06Z',previous_batch=False,status=subprocess.check_output(['git','-c','core.quotePath=false','status','--short'],text=True).splitlines())
    save(Q/'preflight.json',a)
    print(a['dependencies'],[(k,v['bytes'],len(v['pages'])) for k,v in a['inputs'].items()])
