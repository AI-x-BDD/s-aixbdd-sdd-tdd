"""只核對本次已發生的公開事件、交付物及評分。沒有模型啟動入口。"""
from blind import *
from prepare import originals
from collections import Counter
from difflib import SequenceMatcher
def spans(first,last):return round((dt.datetime.fromisoformat(last)-dt.datetime.fromisoformat(first)).total_seconds(),3)
def verify_source():
    verified();originals()
    old=get(Q/'controller/baseline.json')
    check(setup_hashes()=={k:old[k] for k in ('head','history','version')},'history')
def proof(r):
    m=get(r/'thread.json')
    check(m['isolatedDynamicTools'] and m['ephemeral'] and m['network'] is False and m['roots']==m['sources']==0 and m['sandbox']=='readOnly' and m['model']==MODEL,'isolation')
    rows=logrows(r/'public.jsonl')
    names={x['name'] for x in m['tools']};calls={};turns=[]
    for e in rows:
        p=e.get('params',{});d=p.get('item',{})
        check(p.get('threadId',m['thread'])==m['thread'],'foreign_thread')
        if e['method']=='turn/started':turns.append(p['turn']['id'])
        if e['method']=='item/tool/call':
            check(p['tool'] in names and p['callId'] not in calls and p['turnId']==turns[-1],'unbound')
            calls[p['callId']]=dict(tool=p['tool'],args=p['arguments'],turn=p['turnId'],ns=e['mono'])
        if e['method']=='item/completed' and d.get('type')=='dynamicToolCall':
            c=calls[d['id']]
            check(d['success'] and c['args']==d['arguments'] and d['tool']==c['tool'] and p['turnId']==c['turn'],'mismatch')
            c['reply']=d['contentItems'][0]['text'];c['end']=e['mono']
    return m['thread'],turns,rows,calls
def coverage(d,calls,turn=None):
    seen=set()
    for c in calls.values():
        if c['tool']!='read_page' or (turn and c['turn']!=turn):continue
        name=c['args']['document'];n=c['args']['page']
        if name in d and 1<=n<=len(pages(d[name])):
            check(c['reply']==pages(d[name])[n-1],'input_read_drift')
            seen.add((name,n))
    requested={(k,i+1) for k,v in d.items() for i in range(len(pages(v)))}
    return dict(all=len(requested),read=len(seen),unread=sorted(requested-seen))
def actor():
    v=Q/'actor/vault';r=Q/'actor/rpc'
    tid,turns,events,calls=proof(r);journal=logrows(v/'timeline.jsonl')
    rec=get(Q/'actor/record.json');check(len(set(turns))==3 and turns==rec['turns'],'continuity')
    results=[];last=0;echo=set()
    for i,t in enumerate(turns):
        f=v/NAMES[i];receipt=get(v/(f.name+'.receipt'))
        actions=[e for e in journal if e['stage']==i]
        check([e['event'] for e in actions if e['event'] in ['release','attempt','sealed','close']]==['release','attempt','sealed','close'],'first')
        req=[c for c in calls.values() if c['turn']==t and c['tool']=='submit']
        check(len(req)==1 and req[0]==calls[receipt['call']] and receipt['thread']==tid and receipt['turn']==t,'identity')
        check(req[0]['args']['ticket']==actions[0]['ticket'],'release_ticket')
        echo.add(req[0]['args']['echo'])
        ts=[e['mono'] for e in events if e['method'] in ('turn/started','turn/completed') and e['params']['turn']['id']==t]
        check(len(ts)==2 and last<actions[0]['mono']<ts[0]<req[0]['ns']<actions[-2]['mono']<req[0]['end']<ts[1]<actions[-1]['mono'],'time')
        last=actions[-1]['mono']
        # 只在記憶體核對文字版本，從不執行樣本命令。
        current='待填' if i==0 else ((v/'original.md') if i==1 else (v/'review.md')).read_text()
        edits=0
        for a in actions:
            if a['event']!='draft':continue
            d=calls[a['call']]['args']
            check(current.count(d['before'])==1 and d['version']==edits,'edit_index')
            current=current.replace(d['before'],d['after']);edits+=1
            check(sha(current.encode())==a['hash'],'edit_hash')
        check(current.encode()==f.read_bytes() and sha(current.encode())==receipt['hash'] and edits==receipt['version'],'first_bytes')
        results.append(dict(file=f.name,size=len(current.encode()),seconds=round((ts[1]-ts[0])/1e9,3),counts=Counter(a['event'] for a in actions)))
    check(len(echo)==1,'echo')
    return dict(turns=results,first_input=coverage(sources(),calls,turns[0]),thread=tid)
def verify():
    verify_source()
    b=Q/'blind';d=actor();m=get(Q/'revealed.json');check(m['last']==chain(5) and m['utc']>get(b/'K-lock.json')['utc'],'chain')
    coverage_map={};ids={d['thread']}
    for s in ORDER:
        o=b/s;r=o/'rpc';tid,turns,events,calls=proof(r);check(tid not in ids and len(turns)==1,'judge_identity');ids.add(tid)
        materials=common(s);validate(materials,s)
        check({k:sha(v.encode()) for k,v in materials.items()}==stamp(o/'documents')==get(o/'release.json')['files'],'materials')
        coverage_map[s]=coverage(materials,calls)
        check(not coverage_map[s]['unread'],'missing_read')
        c=[x for x in calls.values() if x['tool']=='score']
        check(len(c)==1 and c[0]['args']==get(o/'first.json')['args'] and m['scores'][s]==c[0]['args']['codes'],'score')
    return dict(threads=len(ids),actor=d,judges=coverage_map,synthetic=True,locks=5)
def costs():
    rows={};total=Counter()
    for r in [Q/'actor/rpc']+[Q/'blind'/s/'rpc' for s in ORDER]:
        f=r/'usage.jsonl'
        if not f.exists():continue
        records=logrows(f)
        by={}
        for e in records:by[e['turn']]=e['usage']['total']
        prev=Counter();turns=[]
        for u in by.values():
            check(u['totalTokens']>=prev['totalTokens'],'noncumulative')
            turns.append(dict(Counter(u)-prev));prev=Counter(u)
        total.update(prev)
        events=logrows(r/'public.jsonl')
        rows[r.parent.name]=dict(usage=prev,turns=turns,seconds=spans(events[0]['utc'],get(r/'close.json')['when']),peak=max(e['usage']['last']['inputTokens'] for e in records))
    return dict(rows=rows,total=total)
if __name__=='__main__':
    result=verify();c=costs()
    if '--seal' in sys.argv:save(Q/'verified.json',result);save(Q/'usage.json',c)
    check(result==get(Q/'verified.json') and c==get(Q/'usage.json'),'result')
    if (Q/'manifest.json').exists():check({k:v for k,v in stamp(Q).items() if k!='manifest.json'}==get(Q/'manifest.json')['files'],'manifest')
    print(result,c['total'])
