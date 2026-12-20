"""僅核公開輸入及既有封存檔，無任何批次啟動。"""
from bridge import *

def audit():
    hist={}
    for parent in [C,D]:
        files=get(parent/'manifest.json')['files']
        check(stamp(parent)==dict(files,**{'manifest.json':digest(parent/'manifest.json')}),'history')
        hist[parent.name]=len(files)
    v4=get(BASE/'v4-results/v4.json')
    for name,h in v4.items():
        pinned(ROOT/name,h)
    hist['v4']=len(v4)
    d=materials()
    plans,hashes=prompts(d)
    for i,arm in enumerate(plans):
        check(all('逐字測試輸入' not in x and '承載界線' not in x for x in arm),'contamination')
    old=get(OLD/'estimate.json')
    verified=get(OLD/'synth01/verified.json')['first_input']
    check(verified['all']==verified['read']==34,'old base')
    reserve=estimate()
    projected=10*sum(reserve.values())
    remaining=200000000-projected
    secs=old['seconds']
    actor=secs['A']+6*(get(OLD/'synth01/verified.json')['turns'][0]['seconds']/34)+2*2
    return dict(utc=utc(),history=hist,identity=identity(),source=fingerprint(d),files=len(d),
        pages=sum(len(pages(v)) for v in d.values()),chars=sum(map(len,d.values())),render=hashes,
        insertBytes=len(EXTRA.encode()),offset=plans[1][0].encode().index(EXTRA.encode()),
        reserves=reserve,total=projected,remaining=remaining,base=old['total'],
        extraPer52=remaining//520,stress52=projected+520*5000,
        oneMorePerActor=projected+1300000,twoMorePerActor=projected+2600000,
        actorSeconds=actor,stageSeconds={s:secs[s] for s in ORDER},
        seconds=actor*10+sum(secs[s] for s in ORDER),formalCreated=(HERE/'formal').exists(),
        approvedCreated=(HERE/'approved.json').exists())

if __name__=='__main__':
    check(len(sys.argv)==2 and sys.argv[1].isalnum(),'name')
    save(HERE/'evidence'/(sys.argv[1]+'.json'),audit())
