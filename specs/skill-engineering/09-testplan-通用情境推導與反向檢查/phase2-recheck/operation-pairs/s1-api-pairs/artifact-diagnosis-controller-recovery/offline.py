from livecheck import *
from preflight import base,H
def dtsec(a,b):return round((dt.datetime.fromisoformat(b.replace('Z','+00:00'))-dt.datetime.fromisoformat(a.replace('Z','+00:00'))).total_seconds(),3)
def audit():
    l=R/'live';f=get(R/'freeze.json')
    check(digest(R/'freeze.json')==get(l/'start.json')['freeze']=='a04fe8a1bdb3af58004c50ced218c9722b1ea06d269df719d0b1bb46cc9c44dd','digest')
    verify(R,f['files']);check(base()==get(R/'baseline.json'),'history')
    plan=get(R/'plan.json');threads=set();us={};data={};prior=f['utc']
    check(len(list(l.glob('*/rpc/thread.json')))==len(list(l.glob('*/start.json')))==len(plan)==6,'positions')
    for s,p in plan.items():
        o=l/s;r=o/'rpc';v=o/'vault';lock=get(l/(s+'.lock'))
        check(stamp(o)==lock['files'],'lock')
        a=neg(o,p) if s=='S6' else inspect_live(o,p)
        check(a==get(o/'result.json') and a['thread'] not in threads,'id')
        threads.add(a['thread']);start=get(o/'start.json')['utc'];stop=get(r/'close.json')['when']
        check(prior<start<stop<lock['utc'],'overlap');prior=lock['utc']
        events=logrows(r/'public.jsonl');usage=logrows(r/'usage.jsonl') if (r/'usage.jsonl').exists() else []
        us[s]=usage[-1]['usage']['total'] if usage else None
        calls=[(i+1,e) for i,e in enumerate(events) if e['method']=='item/tool/call']
        rows=[(i,e) for i,e in calls if e['params']['turnId']==logrows(r/'inputs.jsonl')[p['stage']]['turn']]
        info=dict(passed=a['passed'],start=start,closed=stop,elapsed=dtsec(start,stop),count=len(calls),firstLine=rows[0][0],firstArgs=rows[0][1]['params']['arguments'],receipts=len(list(v.glob('*.receipt'))),rejections=[],turns=len(logrows(r/'inputs.jsonl')))
        if s!='S6':
            check(a['business'] and info['receipts']==3 and a['first_input']['read']==36 and us[s]==a['usage'],'evidence')
            for j,(i,e) in enumerate(calls):
                c=e['params'];cid=c['callId']
                started=[x['params']['item'] for x in events if x['method']=='item/started' and x['params']['item']['id']==cid]
                check(len(started)==1 and started[0]['arguments']==c['arguments'] and started[0]['tool']==c['tool'],'started')
                if c['arguments'].get('document') not in [x['args']['document'] for x in p['calls']]:continue
                next_req=calls[j+1][1]
                done=next(x for x in events if x['method']=='item/completed' and x['params']['item']['id']==cid)
                check(done['params']['item']['contentItems']==[dict(type='inputText',text=DENY)],'reply')
                after=next(x for x in usage if x['mono']>done['mono'])
                info['rejections'].append(dict(line=i,call=cid,tool=c['tool'],nextCall=next_req['params']['callId'],nextSeconds=(next_req['mono']-done['mono'])/1e9,usageUTC=after['utc'],lastRequest=after['usage']['last']))
        data[s]=info
    check(len(list(l.glob('*/vault/*.receipt')))==15 and prior<get(l/'end.json')['utc'],'final')
    total={k:sum(u[k] for u in us.values() if u) for k in ['inputTokens','cachedInputTokens','outputTokens','totalTokens']}
    check(total['totalTokens']==get(l/'end.json')['knownLowerBound']==total['inputTokens']+total['outputTokens'],'ledger')
    z=R/'regression/b02'
    for s in ORDER:
        h=get(z/(s+'.lock'));files=h['files']
        check(len(h['scores'])==10 and h['prior']==digest(z/('actors.json' if s=='R' else ORDER[ORDER.index(s)-1]+'.lock')),'chain')
        verify(z/s,files)
        check(set(stamp(z/s))-set(files)==({'inserted'} if s=='R' else set()),'extra')
        for k,c in h['scores'].items():check(get(z/s/k/'first.json')['code']==c,'scores')
    check(len(get(z/'passed.json'))==12 and len(get(z/'joined.json')['rows'])==10,'regression')
    mech=logrows(R/'mechanical/a03/results.jsonl')
    for x in mech:check(x['actual']==x['expected'] and x['files']==stamp(R/'mechanical/a03'/str(x['id'])),'A')
    return dict(frozen=len(f['files']),history=True,threads=len(threads),A=len(mech),B=12,locks=5,rows=data),dict(positions=us,lowerBound=total,unknown=['S6'],fee=None)
if __name__=='__main__':
    v,u=audit();save(R/'verified.json',v);save(R/'usage.json',u)
    print(u['lowerBound'])
    t='位置\t通過\t回合\t回執\t工具次數\t指定回合首次請求行號\t拒絕次數\t秒\t原始事件\n'
    for s,x in v['rows'].items():
        t+='\t'.join(map(str,[s,x['passed'],x['turns'],x['receipts'],x['count'],x['firstLine'],len(x['rejections']),x['elapsed'],'live/'+s+'/rpc/public.jsonl']))+'\n'
    print(t);put(R/'evidence.tsv',t.encode())
