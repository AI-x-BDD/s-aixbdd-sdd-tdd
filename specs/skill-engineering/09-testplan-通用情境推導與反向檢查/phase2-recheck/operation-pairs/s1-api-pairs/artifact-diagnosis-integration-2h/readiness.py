"""僅核公開輸入及既有封存檔，無任何批次啟動。"""
from bridge import *

def audit():
    hist={}
    f=BASE/'artifact-diagnosis-integration-2f'
    pinned(f/'manifest.json','3586cbf4bae91f849c13457c771224560a654330615936f97c4aeb6668735ae7')
    pinned(E/'readiness.md','90887e6eb625cbda87ce889871998fa3c1a984ce4080398f454399cc625d176e')
    hist['2E']={k:digest(E/k) for k in ('contract.md','readiness.md')}
    for parent in [C,D,f]:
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
    reference=get(D/'live/D1/result.json')['raw']
    sample=logrows(D/'live/D1/rpc/usage.jsonl')
    first=[row for row in sample if row['turn']==sample[0]['turn']][-1]['usage']['total']['totalTokens']
    check(first==2795692 and reference['first_input']['read']==36,'D1')
    history=logrows(BASE/'artifact-diagnosis-autonomy/actor/rpc/usage.jsonl')
    counts=list(Counter(row['turn'] for row in history).values())
    check(counts[1:]==[33,16],'prior')
    calibration={}
    for s in ORDER:
        names=[OLD/'cal03'/(s+str(n)) for n in range(2)]
        names.extend(OLD/('cal04' if s=='D' else 'cal05')/str(n) for n in range({'D':3,'K':2}.get(s,0)))
        calibration[s]=[len(get(z/'release.json')['pages']) for z in names]
        check(max(calibration[s])==BASE_PAGES[s],'calibration')
    from ledger import page_price
    growth=sum(page_price(reserve[s],s,BASE_PAGES[s]+1) for s in ORDER)
    secs=old['seconds']
    actor=secs['A']+6*(get(OLD/'synth01/verified.json')['turns'][0]['seconds']/34)+2*2
    return dict(utc=utc(),history=hist,identity=identity(),source=fingerprint(d),files=len(d),
        pages=sum(len(pages(v)) for v in d.values()),chars=sum(map(len,d.values())),render=hashes,
        insertBytes=len(EXTRA.encode()),offset=plans[1][0].encode().index(EXTRA.encode()),
        reserves=reserve,total=projected,remaining=remaining,base=old['total'],
        model=policy(),D1=first,priorUpdates=counts,calibration=calibration,
        actorCentral=sum(TURN_COST),central=projected-10*BUFFER,allPlusPage=10*(ACTOR_FLOOR+growth),
        extraSixPerActor=10*(sum(TURN_COST)+6*130000+sum(reserve[s] for s in ORDER)),
        extraSevenPerActor=projected+10*(7*130000-BUFFER),
        actorSeconds=actor,stageSeconds={s:secs[s] for s in ORDER},
        seconds=actor*10+sum(secs[s] for s in ORDER),formalCreated=(HERE/'formal').exists(),
        approvedCreated=(HERE/'approved.json').exists())

if __name__=='__main__':
    check(len(sys.argv)==2 and sys.argv[1].isalnum(),'name')
    save(HERE/'evidence'/(sys.argv[1]+'.json'),audit())
