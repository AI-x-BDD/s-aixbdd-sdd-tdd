from accounting import *
def audit_stop():
    root=Q/'formal';d=real_docs()
    check(digest(Q/'freeze.json')=='8edc121eecd2ecafb5c1274060718be08613d0ff5f4135a1664a148c1e75fc31','freeze')
    baseline.check(Q,get(Q/'freeze.json')['files'])
    check(summarize()==get(Q/'usage.json'),'usage')
    out=[];end=get(Q/'STOP.json')['utc']
    files=sorted((root/'actors').iterdir(),key=lambda p:get(p/'start.json')['utc'])
    check(len(files)==5 and len(logrows(root/'ledger.jsonl'))==9,'count')
    for i,o in enumerate(files):
        p=o/'rpc';t,turns,events,calls=proof(p)
        start=get(o/'start.json')['utc'];last=get(p/'close.json')['when']
        check((not out or out[-1]['end']<start) and start<last<end,'order')
        if i<4:
            check(enc(check_actor(o,d))==(root/'audit'/o.name).read_bytes() and get(root/'seals'/o.name)==digest(o/'lock.json'),'actor')
        r=get(o/'record.json') if i<4 else {}
        out.append(dict(n=i+1,folder=o.name,start=start,end=last,turns=len(turns),state=r.get('state','interrupted'),artifacts=[x['hash'] for x in r.get('receipts',[])],lastUsage=logrows(p/'usage.jsonl')[-1]['usage']['total']))
    check([z['state'] for z in out]==['done']*3+['gate','interrupted'],'states')
    g=get(files[3]/'vault/gate.json')
    check(proof(files[3]/'rpc')[3][g['call']]['tool']=='gate','gate')
    e=events[-1];args=e['params']['arguments'];f=args['document']
    k=next(k for k in d if k.endswith('/OnlinePresenceScheduler.java'))
    seg='backend/src/main/java/tw/connectfour/'
    check(e['method']=='item/tool/call' and f not in d and f.replace(seg+seg,seg)==k and d[k],'mismatch')
    check(k in logrows(p/'inputs.jsonl')[0]['text'] and f not in logrows(p/'inputs.jsonl')[0]['text'],'catalog')
    check(sum('end' in c for c in calls.values())==25 and len(calls)==26 and 'end' not in calls[e['params']['callId']],'open')
    u=logrows(p/'usage.jsonl')[-1]
    check(u['mono']<e['mono'] and not any(x['method']=='turn/completed' for x in events),'unknown')
    check(not list(root.glob('?.lock')) and not (root/'revealed.json').exists(),'no_reveal')
    return dict(rows=out,requested=f,approved=k,line=len(events),lastUsageUTC=u['utc'],callUTC=e['utc'],stopUTC=end,completeReads=25,unclosed=1)
if __name__=='__main__':
    r=audit_stop();save(Q/'stop-audit.json',r)
    print(len(r['rows']),r['line'])
