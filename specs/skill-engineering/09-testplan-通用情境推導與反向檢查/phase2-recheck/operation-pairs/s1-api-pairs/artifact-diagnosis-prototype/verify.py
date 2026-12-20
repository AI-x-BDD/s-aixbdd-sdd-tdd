"""唯讀重驗提交、評分及歷史證據。"""
from blind import *
from collections import Counter
def validate():
    prior=get(Q/'baseline.json');check(setup_hashes()=={k:v for k,v in prior.items() if k!='start'},'baseline')
    src=Q/'synthetic/a03';b=Q/'blind/b01';lock=chain(b,src,5);z=get(b/'revealed.json')
    check(z['last']==lock and z['utc']>get(b/'K-lock.json')['utc'],'reveal')
    actor=[]
    for n in ('case0','case1'):
        o=src/n;v=o/'vault';res=get(o/'result.json');tid=get(o/'rpc/thread.json')['thread']
        journal=logrows(v/'timeline.jsonl');public=logrows(o/'rpc/public.jsonl')
        check(all(x['thread']==tid for x in journal),'thread')
        check(len(set(res['turns']))==3 and res['tail_match'] and res['exact'],'context')
        check([x['event'] for x in journal if x['event'] not in ('read','draft')]==['release','attempt','sealed','close']*3,'sequence')
        first=(v/'original.md').read_text()
        for j,t in enumerate(res['turns']):
            f=v/NAMES[j];r=get(v/(f.name+'.receipt'));a=get(v/('attempt-%d'%j))
            check(r==res['receipts'][j] and r['thread']==tid and r['turn']==t and r['call']==a['call'] and digest(f)==r['hash'],'receipt')
            records=[x for x in journal if x['stage']==j]
            calls=[x for x in public if x['method']=='item/tool/call' and x['params']['turnId']==t and x['params']['tool']=='submit']
            end=[x for x in public if x['method']=='turn/completed' and x['params']['turn']['id']==t]
            check(len(calls)==len(end)==1 and calls[0]['params']['arguments']==a['arguments'] and calls[0]['mono']<records[-2]['mono']<end[0]['mono']<records[-1]['mono'],'first')
            if j:
                for num in (1,3,6):first=first.replace(('草稿' if j==1 else '首修')+str(num),('首修' if j==1 else '定稿')+str(num))
                check(f.read_bytes()==first.encode() and len(first.encode())==113314,'long')
        readparts=[x for x in journal if x['event']=='read' and x['stage']==1]
        check([x['part'] for x in readparts]==list(range(1,7)),'parts')
        texts=[x['params']['item']['contentItems'][0]['text'] for x in public if x['method']=='item/completed' and x['params']['item'].get('tool')=='inspect_part' and x['params']['turnId']==res['turns'][1]]
        check(texts==chunks((v/'original.md').read_text()),'truncated')
        actor.append([r['bytes'] for r in res['receipts']])
    plan=get(b/'plan.json')
    for s in STAGES:
        release=get(b/s/'release.json');m=allowed(src,s,plan['maps'][s])
        check(stamp(b/s/'materials')==release['allowed']=={k:sha(v.encode()) for k,v in m.items()},'allowlist')
        check(parse((b/s/'first-score.txt').read_text(),plan['maps'][s],s)==get(b/s/'scores.json'),'scores')
        check((s=='D')==('Q1' in release['prompt']),'diagnostic_leak')
    for o in [src/'case0/rpc',src/'case1/rpc']+[b/s/'rpc' for s in STAGES]:
        m=get(o/'thread.json');c=get(o/'close.json')
        check(m['ephemeral'] and m['isolatedDynamicTools'] and m['network']==False and m['roots']==m['sources']==0 and m['sandbox']=='readOnly' and c['room_empty'] and c['canary_unchanged'],'isolation')
        events=logrows(o/'public.jsonl')
        check(all(x['params']['tool'] in {k['name'] for k in m['tools']} for x in events if x['method']=='item/tool/call'),'tool')
    for role,tools in [('actor',TOOLS),('judge',JTOOLS)]:
        pack=get(Q/'inventory/v5'/(role+'.json'))
        check(sorted(t['name'] for t in pack['requests'][0]['tools'])==sorted(t['name'] for t in tools),'inventory')
    for role,reason in [('actor','range'),('grader','outside_allowlist')]:
        o=Q/'isolation/p02'/role
        x=get(o/'sandbox.json');check(x['own']=='ok' and x['peer']==x['network']==x['write']==1 and get(o/'denied.json')['reason']==reason,'denial')
    check(all('thread not loaded' in r['other_read'] for r in get(Q/'isolation/p02/scope.json')),'thread')
    check(len(get(Q/'faults.json'))==30,'negative')
    for m in ['kill','timeout']:check(not get(Q/'interrupt/i01'/m/'checked.json')['next'],'interrupt')
    check(z['rows']=={'case0':dict(D='1111100',R='111',F='111',T='11',K='11'),'case1':dict(D='1000011',R='111',F='111',T='01',K='11')},'fixture')
    return dict(bytes=actor,thread_count=7,locks=5,synthetic_only=True,rows=z['rows'],negative_checks=30,ready_2B=False)
def costs():
    rows=[];total=Counter();by={};missing=[]
    for f in sorted(Q.rglob('thread.json')):
        if f.relative_to(Q).parts[0]=='inventory':continue
        o=f.parent;k=str(o.relative_to(Q))
        if not (o/'usage.jsonl').exists():missing.append(k);continue
        usage=logrows(o/'usage.jsonl');u=usage[-1]['usage']['total'];total.update(u)
        tag='正常受測' if k.startswith('synthetic/a03') else '五鎖' if k.startswith('blind/') else '其他探針及試作'
        by.setdefault(tag,Counter()).update(u)
        rows.append(dict(path=k,usage=u,window=usage[-1]['usage']['modelContextWindow'],peak=max(e['usage']['last']['inputTokens'] for e in usage)))
    return dict(total=total,by=by,rows=rows,missing=missing)
if __name__=='__main__':
    v=validate();c=costs()
    if '--seal' in sys.argv:save(Q/'verified.json',v);save(Q/'usage-summary.json',c)
    check(v==get(Q/'verified.json') and c==get(Q/'usage-summary.json'),'report')
    if (Q/'manifest.json').exists():check({k:h for k,h in stamp(Q).items() if k!='manifest.json'}==get(Q/'manifest.json')['files'],'manifest')
    print(v,c['total'],c['by'],len(c['missing']))
