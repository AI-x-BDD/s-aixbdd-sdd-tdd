from verify import *
def usage(root):
    records={};unknown=[]
    for f in sorted(root.rglob('thread.json')):
        if 'inventory' in f.relative_to(root).parts:continue
        r=f.parent;key=str(r.relative_to(root))
        try:
            t=logrows(r/'inputs.jsonl')[-1]['turn']
            u=meter(r,t)
            rows=logrows(r/'public.jsonl')
            check(any(x['method']=='turn/completed' and x['params']['turn']['id']==t for x in rows),'end')
            records[key]=u
        except Exception:
            unknown.append(key)
            if (r/'usage.jsonl').exists():records[key]=logrows(r/'usage.jsonl')[-1]['usage']['total']
    return dict(rows=records,unknown=unknown,known={k:sum(u[k] for u in records.values()) for k in ['inputTokens','cachedInputTokens','outputTokens','totalTokens']})
def estimate():
    a=get(Q/'synth01/actor/record.json')
    rows={s:[get(Q/'cal03'/(s+str(j))/'checked.json') for j in range(2)] for s in ORDER}
    for s,folder,n in [('D','cal04',3),('K','cal05',2)]:
        rows[s]+=[get(Q/folder/str(i)/'checked.json') for i in range(n)]
    prior=get(B/'artifact-diagnosis-autonomy/usage.json')['rows']
    peak={s:max(x['usage']['totalTokens'] for x in rr) for s,rr in rows.items()}
    peak['A']=a['usage']['totalTokens']
    # 合成全檔讀取加上先前同類自主修改的 52 次後續呼叫，預留 11 萬輸入及版本增長。
    reserve={'A':int((get(Q/'synth01/actor/record.json')['usage']['totalTokens']+52*110000)*1.1)}
    for s in ORDER:reserve[s]=int(max(peak[s]*1.65,prior[s]['usage']['totalTokens']*.75))
    times={s:5*max(max(x['seconds'] for x in rows[s])*2,prior[s]['seconds']*1.25)+60 for s in ORDER}
    times['A']=a['seconds']+prior['actor']['seconds']*1.25
    return dict(peak=peak,reserves=reserve,total=10*sum(reserve.values()),seconds=times,warning=150000000,stop=200000000)
