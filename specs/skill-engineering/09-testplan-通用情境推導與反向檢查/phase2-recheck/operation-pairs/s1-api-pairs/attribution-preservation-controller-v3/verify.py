"""只讀既有合成證據，不載入歷史命令。--seal 僅供第一次結案。"""
from settings import *
from isolation import material,ALLOW
from guard import Guard
def lines(p):return [json.loads(l) for l in p.read_text().splitlines()]
def history():
    refs={'attribution-preservation-v2':'7772cd23583504613f7b9721b0a0bf44d051c292e7efb71857d15aaed85ceeea',
          'attribution-preservation':'45231ecf0102afd21c8766d602afae4116910e02e3dc5865fbd196738d117a1b',
          'attribution-preservation-controller-v2':'ef70399faa6b3883f520b6353d736b9675ff7815dca37f84a1805646ab9f97f1'}
    counts={}
    for name,h in refs.items():
        r=BASE/name
        expect(digest((r/'manifest.json').read_bytes())==h,'manifest')
        expected=read(r/'manifest.json')['files']
        expect(stamp(r)==dict(expected,**{'manifest.json':h}),'historical_change')
        counts[name]=len(expected)
    return counts
def verify():
    tests=ROOT/'tests';base=tests/'a04';result=dict(history=history(),recommend_restart=False)
    for name in ['stage','patch','python','overwrite','exit']+['rooms/'+k for k in [*ALLOW,'actor']]:
        p=base/name;d=read(p/'result.json');c=read(p/'setup.json')['config']
        expect((c['ver'],c['model'],c['mode'],c['web_search'])==('codex-cli 0.178.0',MODEL,'direct','disabled'),'config')
        expect(d['status']=='pass' and d['cmd']==d['observed'] and d['rc']==0,'session')
        w=read(p/'witness.json')
        expect(w['final']==d['files'] and w['fault'] is None,'witness')
        rows=lines(p/'public.jsonl')
        expect(not any(x['kind']=='tool_call' for x in rows),'wrapper')
        for k in ('command_execution','file_change'):
            ids=[[e['id'] for e in rows if e['event']==t and e['kind']==k] for t in ['item.started','item.completed']]
            expect(ids[0]==ids[1] and len(ids[0])==len(set(ids[0])),'pair')
    source=read(base/'stage/source.json')
    expect(len(read(base/'stage/result.json')['releases'])==2 and len(source['items'])==9,'handoff')
    for s in ALLOW:
        m=material(source,s)
        expect(read(base/'rooms'/s/'setup.json')['inputs']=={'.zshenv':read(base/'stage/setup.json')['inputs']['.zshenv'],**{k:digest(v.encode()) for k,v in m.items()}},'stage')
    result['rooms']=read(base/'rooms/isolation.json')
    net=read(tests/'sandbox01.json')
    for role,d in net.items():
        expect(d['inside']=='allowed' and d['write']==('allowed' if role=='actor' else 1) and all(d[k]==1 for k in ['network','catalog','outside','outwrite']),'rights')
    result['sandbox']=net
    for case in ['natural','long']:
        p=base/case;d=read(p/'result.json')
        expect(d['status']=='stopped' and read(p/'STOP.json')['reason']==d['reason'],'stop')
        result[case]=[d['reason'],d['cmd'],d['observed']]
    for case in ('basic','metadata'):
        rows=read(ROOT/'probes'/case/'observed.json')['events']
        expect([x[4] for x in rows if x[2]=='write_stdin']==[['id','tool','type']],'stdin')
    result['faults']=len(read(tests/'fault01/results.json'))
    expect(result['faults']==21,'faults')
    for case in ['unexpected','wrong_read','readonly_patch']:
        o=tests/'reject01'/case;d=read(o/'result.json')
        expect(d['status']=='stopped' and 'next7.md' not in d['files'],'reject')
        result[case]=dict(reason=d['reason'],files=sorted(d['files']))
    expect('unlisted.txt' in result['unexpected']['files'],'detection')
    expect('sample.txt' not in result['readonly_patch']['files'],'readonly')
    comp=tests/'compare01'
    result['behavior']={}
    for mode in ['direct','code_mode_only']:
        rows=[]
        for case in ['calc1','calc2','write1','write2']:
            d=read(comp/(case+'-'+mode)/'result.json')
            expect(d['correct'] and d['paired'] and d['exit']==0,'behavior')
            expect(read(comp/(case+'-direct')/'setup.json')['task']==read(comp/(case+'-code_mode_only')/'setup.json')['task'],'condition')
            rows.append([case,d['commands'],d['sampled']])
        result['behavior'][mode]=rows
    return result
if __name__=='__main__':
    result=verify()
    if '--seal' in sys.argv:save(ROOT/'verified.json',result)
    expect(read(ROOT/'verified.json')==result,'verified')
    if (ROOT/'manifest.json').exists():
        files=read(ROOT/'manifest.json')
        expect({k:v for k,v in stamp(ROOT).items() if k!='manifest.json'}==files,'v3 drift')
    print(result)
