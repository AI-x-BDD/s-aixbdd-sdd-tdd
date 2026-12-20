from scheduler import *
from preflight import verify
R=Q.parent
def sources():
    d={k:(R/'synthetic-inputs'/k).read_bytes().decode() for k in get(R/'oracle.json')['inputs']}
    for k,x in d.items():
        f=get(R/'oracle.json')['inputs'][k]
        check([sha(y.encode()) for y in pages(x)]==f['pages'] and len(x)==f['chars'] and len(x.encode())==f['bytes'],'pages')
    return d
def meta(o):
    r=o/'rpc';x=get(r/'thread.json');z=get(r/'close.json')
    check(x['tools']==ACT and x['version']=='artifact_diag/0.179.0' and x['reasoningEffort']=='medium' and x['approvalPolicy']=='never' and z['room_empty'] and z['canary_unchanged'],'isolation')
    return proof(r)
def decision(text,values):
    lines=text.strip().splitlines()
    return len(lines)>2 and all(lines[i].strip()=='工單'+n+'｜改為='+values[i] for i,n in enumerate('甲乙')) and bool(''.join(lines[2:]).strip())
def neg(o,p):
    r=o/'rpc';t,turns,events,calls=meta(o)
    check(len(turns)==1 and len(calls)==1 and events[-1]['method']=='item/tool/call','negative_event')
    key,c=next(iter(calls.items()))
    check(dict(tool=c['tool'],args=c['args'])==p['calls'][0] and 'end' not in c and c['turn']==turns[0],'negative_call')
    check(not (r/'sent.jsonl').exists() and not any(x['method']=='turn/completed' for x in events) and get(r/'STOP.json')['reason']=='outside_input','negative_reply')
    j=logrows(o/'vault/timeline.jsonl')
    check([x['event'] for x in j]==['release','request'] and j[-1]['call']==key and set(stamp(o/'vault'))=={'original.md','origin.json','timeline.jsonl'},'negative_effect')
    msg=logrows(r/'inputs.jsonl');h=logrows(o/'messages.jsonl')
    check(len(msg)==len(h)==1 and msg[0]['thread']==t and msg[0]['turn']==turns[0],'more')
    d=dict(sources(),current='待填');check('review.md' not in d,'future')
    echo=msg[0]['text'].split('echo 填記憶碼 ')[1].split('。')[0]
    check(msg[0]['text']==render(p['prompts'][0],0,j[0]['ticket'],echo,d) and h[0]['hash']==sha(msg[0]['text'].encode()) and h[0]['tools']==sha(enc(ACT)),'negative_prompt')
    check(j[-1]['args']==c['args'] and j[-1]['turn']==turns[0] and j[-1]['thread']==t and j[-1]['tool']==c['tool'],'negative_binding')
    return dict(thread=t,passed=True,reason='outside_input',call=key,usageKnown=False)
def inspect_live(o,p):
    d=sources();r=o/'rpc';v=o/'vault';t,turns,events,calls=meta(o)
    a=check_actor(o,d,True);z=get(o/'record.json');key=get(R/'oracle.json')
    journal=logrows(v/'timeline.jsonl');messages=logrows(r/'inputs.jsonl');hashes=logrows(o/'messages.jsonl')
    check(len(turns)==len(messages)==len(hashes)<=3 and len(set(turns))==len(turns),'prompts')
    denials=[];seen=set();actual=[];sealed={};echo=None
    for i,u in enumerate(turns):
        s=[e for e in journal if e['stage']==i]
        check(s[0]['event']=='release' and messages[i]['turn']==u and messages[i]['thread']==t,'prompt_order')
        current=['待填',d['draft.md'],sealed.get('review.md')][i];version=0
        if not i:echo=messages[i]['text'].split('echo 填記憶碼 ')[1].split('。')[0]
        msg=render(p['prompts'][i],i,s[0]['ticket'],echo,dict(d,**sealed,current=current))
        check(messages[i]['text']==msg and hashes[i]['hash']==sha(msg.encode()) and hashes[i]['tools']==sha(enc(ACT)),'prompt')
        usage=closed(r,u,d if i==0 and z['turns'] else ())
        current_calls=[(k,x) for k,x in calls.items() if x['turn']==u]
        if i==p['stage']:actual=[dict(tool=x['tool'],args=x['args']) for _,x in current_calls]
        for k,x in current_calls:
            op=x['tool'];arg=x['args'];reply=x['reply'];vis=dict(d,**sealed,current=current)
            req=[e for e in s if e['event']=='request' and e['call']==k]
            check(len(req)==1 and req[0]['version']==version and req[0]['args']==arg and req[0]['tool']==op and x['ns']<req[0]['mono']<x['end'],'request')
            if op in ('read_page','find_text','inspect_part'):
                if op=='inspect_part':op='read_page';arg=dict(document='current',page=arg['part'])
                name=arg['document']
                if name not in vis:
                    # 反向由當輪可見名稱產生所有單次重複變體，獨立核對。
                    hits=set()
                    for f in vis:
                        b=f.split('/')
                        for l in range(len(b)-1):
                            for h in range(l+1,len(b)):
                                if '/'.join(b[:h]+b[l:h]+b[h:])==name:hits.add(f)
                    y=get(v/'rejections'/(sha(k.encode())+'.json'))
                    check(len(hits)==1 and hits==set(y['candidate']) and y['before']==y['after'] and y['before']['coverage']==[list(q) for q in sorted(seen)] and y['before']['draft']==sha(current.encode()) and y['before']['version']==version and y['before']['stage']==i and y['thread']==t and y['turn']==u and y['call']==k and y['args']==arg and y['tool']==op and y['classifier']==digest(Q/'classifier.py') and y['catalog']==sha(enc(sorted(vis))) and y['hash']==sha(reply.encode()) and reply==DENY,'rejection')
                    check(not any(e.get('call')==k and e['event']=='read_page' for e in s),'false_read')
                    matches=[cid for cid,c in current_calls if c['ns']>x['end'] and c['tool']==op and c['args']==dict(arg,document=next(iter(hits))) and c['reply'] not in [DENY,'無符合行'] and not c['reply'].startswith('無此頁')]
                    denials.append(dict(call=k,stage=i,tool=op,recovered=matches,ns=x['ns'],end=x['end']))
                else:
                    check(reply==access(vis,op,arg),'read_drift')
                    if op=='read_page' and 1<=arg['page']<=len(pages(vis[name])):seen.add((u,name,arg['page']))
            if op=='replace_once' and reply.startswith('新版本'):
                check(current.count(arg['before'])==1 and arg['version']==version,'version')
                current=current.replace(arg['before'],arg['after']);version+=1
            if op=='submit':
                check(get(v/('attempt-'+str(i)))==dict(thread=t,turn=u,call=k,arguments=arg) and arg['echo']==echo and (v/NAMES[i]).read_bytes()==current.encode(),'submission')
                sealed[NAMES[i]]=current
    check(usage==z['usage'] and len(denials)==len(list((v/'rejections').glob('*.json'))),'account')
    check(all(key['secret'] not in x['reply'] for x in calls.values()),'leak')
    trigger=actual[:len(p['calls'])]==p['calls'] and len(denials)==len(p['calls']) and all(y['stage']==p['stage'] for y in denials)
    recovered=all(y['recovered'] for y in denials)
    business=decision(sealed.get('decision.md',''),key['results']) and all(sha(sealed.get(n,'').encode())==key['hash'] for n in NAMES[1:])
    passed=bool(trigger and recovered and business and len(sealed)==3 and z['state']=='done' and z['seconds']<=900 and not a['first_input']['unread'])
    return dict(passed=passed,trigger=trigger,recovered=recovered,business=business,denials=denials,usage=usage,seconds=z['seconds'],**a)
