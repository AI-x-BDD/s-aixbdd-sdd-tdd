from access import *
def closed(r,t,required=()):
    rows=logrows(r/'public.jsonl')
    uid=get(r/'thread.json')['thread']
    log=logrows(r/'usage.jsonl') if (r/'usage.jsonl').exists() else []
    sent=logrows(r/'sent.jsonl') if (r/'sent.jsonl').exists() else []
    tail=[x for x in log if x['turn']==t]
    check(tail and all(x['thread']==uid for x in log),'missing_usage')
    prev=0
    for x in log:
        u=x['usage']['total']
        check(u['inputTokens']>=u['cachedInputTokens']>=0 and u['outputTokens']>0 and u['totalTokens']==u['inputTokens']+u['outputTokens'] and u['totalTokens']>=prev,'usage')
        prev=u['totalTokens']
    calls={};seen=set();last=0;end=None
    for e in rows:
        p=e.get('params',{});d=p.get('item',{});m=e['method']
        if p.get('turn',{}).get('id')==t and m=='turn/completed':
            check(not end and p['turn']['status']=='completed','turn_failed');end=e['mono']
        if p.get('turnId')!=t:continue
        check(p['threadId']==uid,'crossed')
        if m=='item/tool/call':
            key=p['callId'];check(key not in calls,'identity')
            calls[key]=(p,e['mono'])
        if m=='item/completed':
            last=e['mono']
            if d['type']!='dynamicToolCall':continue
            key=d['id'];check(key in calls,'unpaired')
            a,start=calls.pop(key);out=[z for z in sent if z['call']==key]
            check(len(out)==1 and out[0]['thread']==uid and out[0]['turn']==t and start<out[0]['mono']<last,'dispatch')
            reply=d['contentItems'][0]['text']
            check(a['tool']==d['tool'] and a['arguments']==d['arguments'] and d['success'] is True and sha(reply.encode())==out[0]['hash'],'response')
            if d['tool']=='read_page':
                arg=d['arguments'];k=arg['document'];i=arg['page']
                if k in required and 1<=i<=len(pages(required[k])):
                    check(reply==pages(required[k])[i-1],'content');seen.add((k,i))
    check(not calls,'open_call')
    check(end is not None,'no_turn')
    check(last<tail[-1]['mono']<end,'late_usage')
    check(all((k,n+1) in seen for k in required for n in range(len(pages(required[k])))),'required_pages')
    return tail[-1]['usage']['total']
def limit(used,remaining,reserve=0,cap=80000000,warning=50000000):
    check(used is not None and 0<=used<cap and used+remaining+reserve<=cap,'budget')
    return used>=warning
