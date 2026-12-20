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
            check(d['success'] and enc(c['args'])==enc(d['arguments']) and d['tool']==c['tool'] and p['turnId']==c['turn'],'mismatch')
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
    check(all(e.get('call') in calls and calls[e['call']]['tool']=='replace_batch' and
              e['stage'] in range(len(turns)) and e['turn']==turns[e['stage']]
              for e in journal if e['event']=='batch_item'),'orphan item')
    for i,t in enumerate(turns):
        actions=[e for e in journal if e['stage']==i]
        initial='待填' if i==0 else (v/('original.md' if i==1 else 'review.md')).read_bytes().decode()
        current,edits=replay_edits(actions,calls,tid,t,i,initial)
        if i>=len(rec['turns']):
            check(i==len(turns)-1 and not any(a['event']=='sealed' for a in actions),'unfinished')
            continue
        f=v/NAMES[i];receipt=get(v/(f.name+'.receipt'))
        check([e['event'] for e in actions if e['event'] in ['release','attempt','sealed','close']]==['release','attempt','sealed','close'],'first')
        req=[c for c in calls.values() if c['turn']==t and c['tool']=='submit']
        check(len(req)==1 and req[0]==calls[receipt['call']] and receipt['thread']==tid and receipt['turn']==t,'identity')
        check(req[0]['args']['ticket']==actions[0]['ticket'],'release_ticket')
        echo.add(req[0]['args']['echo'])
        ts=[e['mono'] for e in events if e['method'] in ('turn/started','turn/completed') and e['params']['turn']['id']==t]
        check(len(ts)==2 and last<actions[0]['mono']<ts[0]<req[0]['ns']<next(a['mono'] for a in actions if a['event']=='sealed')<req[0]['end']<ts[1]<actions[-1]['mono'],'time')
        last=actions[-1]['mono']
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
        closed(r,t)
        rows=[x for x in logrows(r/'usage.jsonl') if x['turn']==t and x['thread']==tid]
        check(rows and rows[-1]['mono']>max(x['mono'] for x in events if x.get('params',{}).get('turnId')==t and x['method']=='item/completed'),'meter')
    return tid
def eligible(k):return k.startswith('project/specs/') or k.endswith(('SKILL.md','格式規範.md','draft.md'))
def check_actor(o,d,allfiles=False):
    tid=verify_rpc(o/'rpc',ACT);a=actor(o,d)
    r=get(o/'record.json');l=get(o/'lock.json')
    check(stamp(o/'vault')==r['files'] and stamp(o/'rpc')==l['rpc'] and digest(o/'record.json')==l['record'],'custody')
    if r['turns']:check(not any(allfiles or eligible(k) for k,n in a['first_input']['unread']),'required_pages')
    return a

def replay_edits(actions,calls,thread,turn,stage_index,initial):
    """依工具順序由原始參數重演。即使回合未交付也驗證已執行的修改。"""
    text=initial
    version=0
    local={k:c for k,c in calls.items() if c['turn']==turn}
    check([a['call'] for a in actions if a['event']=='request']==list(local),'request order')
    for key,c in local.items():
        recs=[a for a in actions if a.get('call')==key]
        check(recs and recs[0]['event']=='request' and type(recs[0]['version']) is int and recs[0]['version']==version,'request version')
        op=c['tool']
        d=c['args']
        check(enc(recs[0]['args'])==enc(d) and recs[0]['tool']==op,'request args')
        if op!='replace_batch':
            check(all(a['event']!='batch_item' for a in recs),'orphan item')
            if op=='replace_once':
                check(d['version']==version,'edit_index')
                if text.count(d['before'])==1:
                    text=text.replace(d['before'],d['after'])
                    version+=1
                    check(recs[1]['event']=='draft' and recs[1]['version']==version and
                          sha(text.encode())==recs[1]['hash'],'edit_hash')
                else:
                    check(recs[1]['event']=='no_change','match count')
            continue
        check(type(d) is dict and set(d)=={'version','edits'} and type(d['version']) is int and
              d['version']==version and type(d['edits']) is list and 1<=len(d['edits'])<=5,'batch request')
        items=d['edits']
        check([a['event'] for a in recs]==['request']+['batch_item']*len(items)+['result'],'batch sequence')
        prev=c['ns']
        for row in recs:
            check(row['thread']==thread and row['turn']==turn and row['stage']==stage_index and
                  prev<row['mono']<c['end'],'batch binding')
            prev=row['mono']
        failure=None
        failed_count=None
        for idx,(item,row) in enumerate(zip(items,recs[1:-1]),1):
            check(type(item) is dict and set(item)=={'before','after'} and type(item['before']) is str
                  and item['before'] and type(item['after']) is str,'batch edit')
            prior=text
            old_version=version
            count=None
            state='skipped'
            if failure is None:
                count=text.count(item['before'])
                if count!=1:
                    failure=idx
                    failed_count=count
                    state='failed'
                else:
                    left,_,right=text.partition(item['before'])
                    text=left+item['after']+right
                    version+=1
                    state='applied'
            expected=dict(itemIndex=idx,args=item,versionBefore=old_version,versionAfter=version,
                          hashBefore=sha(prior.encode()),hashAfter=sha(text.encode()),
                          contentChanged=prior!=text,status=state,matchCount=count)
            check(enc({k:row.get(k,'missing') for k in expected})==enc(expected),'batch item')
        n=version-d['version']
        expected=dict(applied=n,status='success' if n==len(items) else 'failed' if n==0 else 'partial',
                      currentVersion=version,failedIndex=failure,matchCount=failed_count,
                      reason=None if failure is None else 'match_count',
                      notExecuted=list(range(n+2,len(items)+1)))
        check(enc(json.loads(c['reply']))==enc(expected) and recs[-1]['tool']==op and
              type(recs[-1]['version']) is int and recs[-1]['version']==version and
              recs[-1]['hash']==sha(c['reply'].encode()),'batch response')
    return text,version
