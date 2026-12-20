"""歷史時窗僅供稽核。輸出定位和分類，不輸出歷史評分內容。"""
from core import *
from collections import Counter
# 逐筆查閱原操作內容後登記用途，時窗歸屬始終只由事件界線決定。
inspection={'01':[30],'02':[30],'03':[31,33],'04':[],'05':[],'06':[32],
            '07':[32,34],'08':[],'09':[28],'10':[29,31]}
uncertain={'01':[34],'07':[39]}
edits={'01':[36],'02':[32,34],'03':[35,37,39,41,43],'04':[25],
       '05':[25,27,29],'06':[34,36,38,40],'07':[37],'08':[35,37],'09':[30,32],'10':[33]}
def audit():
    hashes=history();counts=Counter();log=[];messages=[];cross=[];final=[];records=0
    mapping=read(D/'blind-keys.json')[3]
    for a,n in sorted(mapping.items(),key=lambda z:z[1]):
        p=D/'samples'/n;cap=read(p/'capture.json');events=cap['events']
        require((p/'events.tsv').read_text()==''.join('\t'.join(map(str,e))+'\n' for e in events),'事件')
        rel=[read(p/('next%d.md.json'%i)) for i in (6,7)]
        require(rel==cap['releases'],'放行')
        x,y=[v[0] for v in rel]
        times=[t for t,k,*_ in events if k in cap['seq']]
        require(len(times)==3 and times[0]<x<times[1]<y<times[2],'交付順序')
        for t,k,h,_,_ in events:require(hashfile(p/'objects'/h)==h,'物件')
        for v in rel:
            require(hashfile(p/v[1])==v[2] and sha(read(D/'instructions.json')['later'][v[1][:-3]].encode())==v[4],'放行雜湊')
        raw=read(p/'operations.json');old=read(D/'blind'/a/'ops.json')
        indices=[raw.index(e) for e in old]
        require(sorted(set(indices))==indices,'舊副本對應')
        rows=[(t,u,d) for t,u,_,d in raw];pairs=list(paired(rows));records+=len(pairs)
        reads=[]
        for v in rel:
            matches=[rows[b][0] for k,l,b in pairs if rows[b][2]['output_hash']==v[4] and rows[b][2]['exit_code']==0]
            require(len(matches)==1 and matches[0]>v[0],'讀取未證')
            reads.extend(matches)
        for k,l,b in pairs:
            require((l in indices)==(b in indices),'半筆')
            if l not in indices:continue
            start=rows[l][0];end=rows[b][0];i=int(k.split('_')[-1])
            w=window(start,end,x,y);reason=w
            if w=='窗內':
                if end==reads[0]:reason='交接讀取'
                elif i in uncertain.get(n,[]):reason='探查後續指示，隔離'
                elif i in inspection[n]:reason='查閱'
                elif i in edits[n]:reason='編輯或嘗試'
                else:raise ValueError('未分類')
                if end!=reads[0]:require(start>reads[0],'未讀取')
            if w=='後段':
                require(start>reads[1],'後段時序')
                if n in ('03','07') and i==52:final.append([n,k])
            if w=='跨界':cross.append([n,k])
            counts[w]+=1
            log.append([n,k,l,b,w,reason,rows[b][2]['exit_code']])
        for i in indices:
            t,u,d=rows[i]
            if d['type']!='agent_message':continue
            reason='前段' if t<x else '交付或讀取公告' if reads[0]<t<y else '不明'
            ident=P(read(D/'roots.json')[n]).name in d['text']
            messages.append([n,i,reason,ident,'排除'])
    require(records==254 and counts=={'前段':145,'後段':32,'跨界':2,'窗內':44} and len(log)==223,'命令數')
    require(cross==[['01','item_32'],['07','item_41']] and final==[['03','item_52'],['07','item_52']],'特殊命令')
    require(Counter(e[2] for e in messages)=={'前段':20,'交付或讀取公告':4} and [e[0] for e in messages if e[3]]==['06'],'訊息')
    return dict(hashes=hashes,original=records,T=len(log),counts=counts,reasons=Counter(e[5] for e in log),cross=cross,late_edit=final,
                public=len(messages),commands=log,messages=messages)
if __name__=='__main__':
    result=audit()
    print({k:v for k,v in result.items() if k not in ('commands','messages')})
    if '--seal' in sys.argv:save(Q/'offline.json',result)
