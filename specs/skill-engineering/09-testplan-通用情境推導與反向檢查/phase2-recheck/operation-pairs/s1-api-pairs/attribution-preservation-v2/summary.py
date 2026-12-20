from batch import *
def joint(v):return '0' if '0' in v else '1' if set(v)=={'1'} else '?'
def compare(a,b):return {'00':'同失','01':'改善','10':'退步','11':'同過'}.get(a+b,'未知')
def reveal(root):
    last=check_chain(root,5)
    key=read(root/'key.json');maps=read(root/'maps.json');rows={};groups=[];counter=[Counter(),Counter()]
    ev=['位置\t區組\t組\t五階段代號\tE1–8\t終稿\tM1–4\tV1–4\t首修依據\t終稿依據\t決定依據\t轉寫依據\t核對依據']
    lines=['# E7 逐對結果','','|區組|E0 位置|E／M／V|E1 位置|E／M／V|判定|','|---|---|---|---|---|---|']
    for n,(block,g) in key.items():
        ids=[next(a for a,v in maps[s].items() if v==n) for s in STAGES]
        ratings=[read(root/'scores'/s/'scores.json')[a] for s,a in zip(STAGES,ids)]
        r,f,d,t,k=[v[0] for v in ratings]
        e=r+joint(r)+joint(r+f);m=d+t+joint(e+d+t)
        rows[block,g]=n,e,m,k
        counter[g].update(enumerate(e+m+k))
        ev.append('\t'.join([n,str(block),'E'+str(g),','.join(ids),e,f,m,k]+[json.dumps(v[1],ensure_ascii=False) for v in ratings]))
    for i in range(1,len(key)//2+1):
        a,e,m,k=rows[i,0];b,y,w,z=rows[i,1]
        name=compare(e[6],y[6]);groups.append(name)
        lines.append(f'|{i}|{a}|{e} {m} {k}|{b}|{y} {w} {z}|{name}|')
    lines+=['','|指標|E0 成功／失敗／未知／無機會／待決／缺件|E1 同左|各組原分母|','|---|---|---|---|']
    for i,name in enumerate([c+str(j+1) for c,l in zip('EMV',[8,4,4]) for j in range(l)]):
        totals=[[v[i,k] for k in '10?–GM'] for v in counter]
        require(all(sum(l)==len(key)//2 for l in totals),'分母')
        lines.append('|'+name+'|'+'|'.join('/'.join(map(str,l)) for l in totals)+'|'+str(len(key)//2)+'|')
    if root!=Q:
        require(groups==['改善'] and all(r[1:]==(str(g)*8,str(g)*4,str(g)*4) for (_,g),r in rows.items()),'合成統計')
    put(root/'pairs.md',('\n'.join(lines)+'\n').encode());put(root/'evidence.tsv',('\n'.join(ev)+'\n').encode())
    save(root/'revealed.json',dict(utc=utc(),last=last,groups=groups,success=[v[6,'1'] for v in counter]))
def costs(root):
    lines=['# 工作階段用量','','輸入已含快取。未回傳 usage 時以未知表示，總計僅列可確認部分。無帳單單價。','','|工作階段|秒|輸入|快取|輸出|','|---|---:|---:|---:|---:|']
    total=Counter();missing=0
    for path in sorted(root.rglob('run.json')):
        r=read(path);start=read(path.with_name('started.json'))['utc']
        sec=(datetime.datetime.fromisoformat(r['utc'])-datetime.datetime.fromisoformat(start)).total_seconds()
        usage=Counter()
        for u in r['usage']:usage.update(u)
        total.update(usage);missing+=not bool(usage)
        lines.append('|'+str(path.parent.relative_to(root))+'|%.2f|'%sec+'|'.join(str(usage.get(k,'未知')) for k in ['input_tokens','cached_input_tokens','output_tokens'])+'|')
    lines+=['','未提供用量的工作階段數 '+str(missing),'',str(dict(total))]
    put(root/'cost.md',('\n'.join(lines)+'\n').encode())
    return dict(total=total,unknown=missing)
