from batch import *
from costs import usage,estimate
def checks():
    d=real_docs()
    check(audit()=={k:v for k,v in get(Q/'preflight.json').items() if k not in ['start','previous_batch','status']},'preflight')
    check(len(d)==22 and all(''.join(pages(x))==x and max(map(len,pages(x)))<=6500 for x in d.values()),'pages')
    old=get(Q/'original.json');v=B/'attribution-preservation-v2'
    for f,k in [('instructions.json','original.json'),('rubric.md','rubric.md')]:check(digest(Q/k)==digest(v/f),'basis')
    p=get(Q/'instructions.json')
    check(p['tools']==[ACT,JT] and p['starts'][1].encode().replace(old['extra'].encode(),b'')==p['starts'][0].encode(),'delta')
    for role,tools in [('actor',ACT),('judge',JT)]:
        z=get(Q/'inventory/first'/(role+'.json'))
        check(sorted(t['name'] for t in z['requests'][0]['tools'])==sorted(t['name'] for t in tools),'inventory')
    previous=[]
    for f in Q.rglob('thread.json'):
        if 'inventory' in f.parts:continue
        x=get(f);check(x['thread'] not in previous,'identity');previous.append(x['thread'])
        verify_rpc(f.parent,ACT if x['tools']==ACT else JT)
    c=Q/'cal03'
    for s in ORDER:
        base={'D':Q/'cal04','K':Q/'cal05'}.get(s,c)
        for i in range(3 if s=='D' else 2):
            o=base/((s if base==c else '')+str(i));r=get(o/'result.json')
            check((r['tails'] if base==c else True) and (r['actual']==r['expected']),'calibration '+s)
            a=get(o/'first.json')['args']
            m={k:(o/'docs'/k).read_text() for k in get(o/'release.json')['docs']}
            opportunity(m,s,a)
            check(parse(m,s,a)==get(o/'checked.json')['refs'],'support')
            check(len(get(o/'release.json')['pages'])==len(batches(m,1)),'single')
            check(a['codes']==r['actual']==get(o/'checked.json')['codes'],'raw')
            check(stamp(o/'docs')==get(o/'release.json')['docs'],'docs')
        check(max(get(base/((s if base==c else '')+str(i))/'release.json')['utc'] for i in range(2))<min(get(base/((s if base==c else '')+str(i))/'checked.json')['utc'] for i in range(2)),'overlap')
    check(get(Q/'extra01/D/checked.json')['codes']=='?????????' and get(Q/'extra01/status/results.json')==['GGGGGG','MMMMMM'],'extra')
    check(get(Q/'synth01/verified.json')['first_input']['unread']==[] and recover(Q/'synth01/actor')=='finished' and recover(Q/'smoke01')=='finished','actor')
    for k in ['one','two']:
        r=Q/'probe01'/k
        check(get(r/'scope.json')['visible']==1 and {k:v for k,v in get(r/'sandbox.json').items() if k!='profile'}==dict(own='ok',peer=1,write=1,network=1) and get(r/'reject.json')['reason']=='outside_input','denied')
    z=synthetic_tests()
    check(len(z['schedule']['rows'])==10,'simulation')
    t=usage(Q);check(not t['unknown'],'usage')
    e=estimate();allowed(0,e['total'],0)
    check(all(v<(900 if k=='A' else 1800) for k,v in e['seconds'].items()),'timing')
    return dict(utc=utc(),threads=len(previous),checks=list(z),usage=t,estimate=e)
if __name__=='__main__':
    results=checks();save(Q/'acceptance.json',results);save(Q/'estimate.json',results['estimate']);print(results['estimate'])
