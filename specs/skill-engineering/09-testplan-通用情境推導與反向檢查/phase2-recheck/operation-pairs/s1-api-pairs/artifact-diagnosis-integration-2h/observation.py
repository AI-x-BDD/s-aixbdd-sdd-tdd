"""獨立依公開事件重建。觀察值只交付控制端。"""
from bridge import *

def candidates(name,visible):
    found=set()
    for path in visible:
        a=path.split('/')
        for i in range(len(a)-1):
            for j in range(i+1,len(a)):
                if '/'.join(a[:j]+a[i:j]+a[j:])==name:
                    found.add(path)
    return found

def observations(o,d,ps):
    r=o/'rpc'
    v=o/'vault'
    t,turns,_,calls=proof(r)
    msgs=logrows(r/'inputs.jsonl')
    sent=logrows(o/'messages.jsonl')
    journal=logrows(v/'timeline.jsonl')
    echo=msgs[0]['text'].split('echo 填記憶碼 ')[1].split('。')[0]
    check(0<len(turns)==len(sent)==len(msgs)<=3 and len(set(turns))==len(turns),'turns')
    check(len(calls)==len(logrows(r/'sent.jsonl'))==sum(e['event']=='request' for e in journal),'binding')
    seen=set()
    denied=[]
    sealed={}
    hits=set()
    for i,u in enumerate(turns):
        events=[e for e in journal if e['stage']==i]
        ticket=events[0]['ticket']
        current=['待填',d['draft.md'],sealed.get('review.md')][i]
        version=0
        vis=dict(d,**sealed,current=current)
        text=render(ps[i],i,ticket,echo,vis)
        check(events[0]['event']=='release' and msgs[i]['text']==text and msgs[i]['thread']==t and
              msgs[i]['turn']==u and sent[i]['index']==i and sent[i]['hash']==sha(text.encode()) and sent[i]['tools']==sha(enc(ACT)),'render')
        batch=[(k,c) for k,c in calls.items() if c['turn']==u]
        submitted=any(c['tool']=='submit' for _,c in batch)
        usage=closed(r,u,d if i==0 and submitted else ())
        for k,c in batch:
            op,a,y=c['tool'],c['args'],c['reply']
            req=[e for e in events if e['event']=='request' and e['call']==k]
            check(len(req)==1 and req[0]['args']==a and req[0]['tool']==op and req[0]['version']==version
                  and c['ns']<req[0]['mono']<c['end'],'request')
            vis['current']=current
            if op in ('read_page','find_text','inspect_part'):
                if op=='inspect_part':
                    op,a='read_page',dict(document='current',page=a['part'])
                name=a['document']
                if name in vis:
                    check(y==access(vis,op,a),'content')
                    if c['tool']=='read_page' and 1<=a['page']<=len(pages(vis[name])):
                        seen.add((u,name,a['page']))
                    continue
                targets=candidates(name,vis)
                check(len(targets)==1,'unsafe')
                target=next(iter(targets))
                b=get(v/'rejections'/(sha(k.encode())+'.json'))
                mark=dict(source=fingerprint(d),seals=[sha(x.encode()) for x in sealed.values()],
                          version=version,draft=sha(current.encode()),coverage=[list(x) for x in sorted(seen)],
                          stage=i,state='active',ticket=ticket)
                check(b['before']==b['after']==mark and b['reason']=='duplicate_directory'
                      and set(b['candidate'])==targets and b['thread']==t and b['turn']==u and b['call']==k
                      and b['args']==a and b['tool']==op and b['catalog']==sha(enc(sorted(vis)))
                      and b['classifier']==digest(C/'controller/classifier.py')
                      and y==b['reply']==DENY and b['hash']==sha(y.encode()),'denial')
                check([e['event'] for e in events if e.get('call')==k]==['request','rejected'],'side_effect')
                retry=[]
                fixed=None
                for key,z in batch:
                    if z['ns']<=c['end'] or z['tool']!=op or key==k:
                        continue
                    doc=z['args']['document']
                    if doc!=target and (doc in vis or candidates(doc,vis)!=targets):
                        continue
                    retry.append(key)
                    if z['args']==dict(a,document=target) and z['reply'] not in (DENY,'無符合行','') and not z['reply'].startswith('無此頁'):
                        fixed=key
                        hits.add(key)
                        break
                denied.append(dict(turn=i+1,tool=op,call=k,target=target,retry=retry,corrected=fixed,
                                   ns=c['ns'],end=c['end']))
            elif op=='replace_once' and y.startswith('新版本'):
                check(a['version']==version and current.count(a['before'])==1,'edit')
                current=current.replace(a['before'],a['after'])
                version+=1
            elif op=='submit':
                check(a==dict(ticket=ticket,echo=echo,version=version) and
                      get(v/('attempt-'+str(i)))==dict(thread=t,turn=u,call=k,arguments=a) and
                      (v/NAMES[i]).read_bytes()==current.encode(),'first')
                sealed[NAMES[i]]=current
        check(submitted or i==len(turns)-1,'early release')
    check(len(denied)==len(list((v/'rejections').glob('*.json')))==sum(e['event']=='rejected' for e in journal),'count')
    by_turn=[]
    for i in range(len(turns)):
        for toolname in ('read_page','find_text'):
            rows=[e for e in denied if e['turn']==i+1 and e['tool']==toolname]
            fixed={e['corrected'] for e in rows if e['corrected']}
            by_turn.append(dict(turn=i+1,tool=toolname,denials=len(rows),
                retries=len({k for e in rows for k in e['retry']}),
                corrections=len(fixed) if rows else None))
    return dict(thread=t,events=denied,byTurn=by_turn,opportunity=bool(denied),
                corrections=len(hits) if denied else None,usage=usage)

def run_actor(o,d,ps,guard,checkpoint=None):
    def next_turn():
        guard()
        count=0
        cumulative=0
        if (o/'messages.jsonl').exists():
            cumulative=observations(o,d,ps)['usage']['totalTokens']
            count=len(logrows(o/'messages.jsonl'))
        if checkpoint is not None:
            checkpoint(o,count,cumulative)
    start=time.monotonic()
    perform(o,d,ps,next_turn,True)
    elapsed=time.monotonic()-start
    a=check_actor(o,d,allfiles=True)
    obs=observations(o,d,ps)
    rec=get(o/'record.json')
    check(obs['usage']==rec['usage'] and a['thread']==obs['thread'],'account')
    return dict(**a,observation=obs,elapsed=elapsed,closedTimeout=elapsed>=900 or (o/'timeout.json').exists())

def citations(m,s,a):
    refs=J.parse(m,s,a)
    required={NAMES[i] for i in FILES[s] if NAMES[i] in m}
    if 'status.md' in m:
        required.add('status.md')
    for col in J.FIELDS[s].split():
        check(required<={k for field,k,_ in refs if field==col},'column support')
    return refs

def judge_check(o,s,m):
    r=o/'rpc'
    tid=verify_rpc(r,J.JT)
    _,ts,_,calls=proof(r)
    ans=get(o/'first.json')
    a=ans['args']
    check(len(ts)==1 and tid==ans['thread'] and ts[0]==ans['turn'],'identity')
    rel=get(o/'release.json')
    check(rel['docs']==stamp(o/'docs')=={k:sha(x.encode()) for k,x in m.items()},'projection')
    check(rel['prompt']==J.prompt(s,m,1,exception(m,s))==logrows(r/'inputs.jsonl')[0]['text'],'judge prompt')
    seq=list(calls.items())
    groups=J.batches(m,1)
    check(rel['pages']==[[[k,i,sha(x.encode())] for k,i,x in g] for g in groups],'page hashes')
    check(len(seq)==len(groups)+1,'judge count')
    for n,group in enumerate(groups,1):
        call=seq[n-1][1]
        check(call['tool']=='read_pages' and call['args']=={'index':n} and call['reply']==J.body(group),'judge pages')
    key,last=seq[-1]
    check(key==ans['call'] and last['tool']=='score' and last['args']==a and last['reply']=='已保存','score')
    z=get(o/'checked.json')
    opportunity(m,s,a)
    check(z['usage']==closed(r,ts[0]) and z['refs']==citations(m,s,a) and z['codes']==a['codes'],'score evidence')
    return tid,z
