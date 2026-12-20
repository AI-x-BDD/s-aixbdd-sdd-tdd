from stats import *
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
def actor(o,docs):
    v=o/'vault';r=o/'rpc'
    tid,turns,events,calls=proof(r);journal=logrows(v/'timeline.jsonl')
    rec=get(o/'record.json');check(len(set(turns))==len(turns) and turns[:len(rec['turns'])]==rec['turns'],'continuity')
    results=[];last=0;echo=set()
    for i,t in enumerate(rec["turns"]):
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
    check(len(echo)<=1,'echo')
    return dict(turns=results,first_input=coverage(docs,calls,turns[0]),thread=tid)
def verify_rpc(r,tools):
    m=get(r/'thread.json');c=get(r/'close.json')
    check(m['tools']==tools and m['version']=='artifact_diag/0.179.0' and m['reasoningEffort']=='medium' and c['room_empty'] and c['canary_unchanged'],'profile')
    tid,turns,events,calls=proof(r)
    check(all('end' in c for c in calls.values()),'unclosed')
    for t in turns:
        rows=[x for x in logrows(r/'usage.jsonl') if x['turn']==t and x['thread']==tid]
        check(rows and rows[-1]['mono']>max(x['mono'] for x in events if x.get('params',{}).get('turnId')==t and x['method']=='item/completed'),'meter')
    return tid
def real_docs():return {k:p.read_bytes().decode() for k,p in baseline.inputs().items()}
def eligible(k):return k.startswith('project/specs/') or k.endswith(('SKILL.md','格式規範.md','draft.md'))
def check_actor(o,d,allfiles=False):
    tid=verify_rpc(o/'rpc',ACT);a=actor(o,d)
    r=get(o/'record.json');l=get(o/'lock.json')
    check(stamp(o/'vault')==r['files'] and stamp(o/'rpc')==l['rpc'] and digest(o/'record.json')==l['record'],'custody')
    if r['turns']:check(not any(allfiles or eligible(k) for k,n in a['first_input']['unread']),'required_pages')
    return a
if __name__=='__main__':
    o=Q/'synth01';d={k:(o/'inputs'/k).read_text() for k in stamp(o/'inputs')}
    v=check_actor(o/'actor',d,True);print(v);save(o/'verified.json',v)
