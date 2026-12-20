from access import *
def closed(r,t,required=()):
    rows=logrows(r/'public.jsonl')
    uid=get(r/'thread.json')['thread']
    log=logrows(r/'usage.jsonl') if (r/'usage.jsonl').exists() else []
    sent=logrows(r/'sent.jsonl') if (r/'sent.jsonl').exists() else []
    tail=[x for x in log if x['turn']==t]
    check(tail and all(x['thread']==uid for x in log),'missing_usage')
    events=sorted(rows+log,key=lambda x:x['mono'])
    done=set()
    active=None
    base=ZERO
    summaries=iter(logrows(r/'turns.jsonl'))
    prev=clock=0
    for row in events:
        seq=row['seq']
        check(type(seq) is int and seq>prev and row['mono']>clock,'late_usage')
        prev,clock=seq,row['mono']
        if 'usage' in row:
            check(active,'late_usage')
            check(row['turn']==active,'crossed')
            check(type(row.get('duplicate')) is bool,'usage')
            meter.count+=1
            meter.observe(row['usage'],seq,row['duplicate'])
            continue
        p=row['params']
        check(p['threadId']==uid,'crossed')
        if row['method']=='turn/started':
            check(active is None and p['turn']['id'] not in done,'turn_start')
            active=p['turn']['id']
            meter=Meter(base)
        elif row['method']=='turn/completed':
            check(active and active==p['turn']['id'] and p['turn']['status']=='completed','turn_failed')
            snapshot=next(summaries,None)
            check(snapshot and snapshot['index']==len(done) and all(enc(snapshot[k])==enc(v) for k,v in meter.summary(True).items()),'usage')
            done.add(active)
            active=None
            base=meter.latest
        else:
            check(active and p['turnId']==active,'crossed')
            meter.activity=seq
    check(t in done and not active and next(summaries,None) is None,'no_turn')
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
