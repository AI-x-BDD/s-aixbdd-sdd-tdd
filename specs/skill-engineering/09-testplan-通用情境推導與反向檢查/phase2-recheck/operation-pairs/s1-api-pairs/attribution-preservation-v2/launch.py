from summary import *
def prepare():
    require(not any((Q/k).exists() for k in ['controller.json','freeze.json','seal.json','samples','STOP.json','key.json']),'已有批次')
    a=read(Q/'acceptance.json')
    require(a['accepted'] and a['history']==baseline() and a['code']=={p.name:hashfile(p) for p in Q.glob('*.py')},'驗收失效')
    require(a['evidence']==stamp(Q/'acceptance/a01'),'驗收紀錄')
    require((Q/'acceptance-report.md').is_file(),'尚未驗收')
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    require(head==read(D/'freeze.json')['head'],'HEAD')
    make_plan(Q,5)
    save(Q/'preflight.json',dict(utc=utc(),head=head,cli=VERSION,checked=a['history'],actor=args(True),grader=args(False),
            old=hashfile(OLD/'manifest.json'),controller=hashfile(V/'manifest.json'),source=hashfile(D/'manifest.json'),
            hash=hashfile(Q/'instructions.json'),positions=10,rounds=1))
    save(Q/'freeze.json',dict(utc=utc(),inputs={k:hashfile(f) for k,f in inputs().items()},baseline=baseline(),files=stamp(Q)))
    save(Q/'seal.json',dict(freeze=hashfile(Q/'freeze.json'),utc=utc()))
def status():
    print('控制器',read(Q/'controller.json') if (Q/'controller.json').exists() else None)
    for o in sorted((Q/'samples').glob('*')):
        print(o.name,[f.name for f in o.iterdir() if f.suffix=='.md' or f.name in ('STOP.json','run.json','receipt.json')])
    print('鎖',[s for s in STAGES if (Q/(s+'-lock.json')).exists()],'停止',(Q/'STOP.json').exists())
def main():
    frozen(Q);claim(Q)
    step='投放'
    try:
        collect(Q)
        for s in STAGES:
            step='盲評 '+s;grader(Q,s)
        step='揭組';reveal(Q)
        save(Q/'complete.json',dict(utc=utc(),lock=check_chain(Q,5)))
    except BaseException as exc:
        locs=[p for k in ('samples','scores') for p in (Q/k).rglob('STOP.json')]
        save(Q/'STOP.json',dict(utc=utc(),stage=step,error=type(exc).__name__,reason=str(exc)[:80] if isinstance(exc,(ValueError,Rejected)) else '未能安全完成',evidence=[str(p.relative_to(Q)) for p in locs]))
        raise
if __name__=='__main__':
    {'prepare':prepare,'run':main,'status':status}[sys.argv[1]]()
