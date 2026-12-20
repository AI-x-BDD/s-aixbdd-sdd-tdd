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
    c=Q/'cal02'
    for s in ORDER:
        for i in range(2):
            o=c/(s+str(i));r=get(o/'result.json')
            check(r['tails'] and (r['actual']==r['expected'] or s=='D' and i==1 and r['actual']=='???????GG'),'calibration '+s)
            a=get(o/'first.json')['args']
            check(a['codes']==r['actual']==get(o/'checked.json')['codes'],'raw')
            check(stamp(o/'docs')==get(o/'release.json')['docs'],'docs')
        check(max(get(c/(s+str(i))/'release.json')['utc'] for i in range(2))<min(get(c/(s+str(i))/'checked.json')['utc'] for i in range(2)),'overlap')
    check(get(Q/'extra01/D/checked.json')['codes']=='?????????' and get(Q/'extra01/status/results.json')==['GGGGGG','MMMMMM'],'extra')
    check(get(Q/'synth01/verified.json')['first_input']['unread']==[] and recover(Q/'synth01/actor')=='finished' and recover(Q/'smoke01')=='finished','actor')
    for k in ['one','two']:
        r=Q/'probe01'/k
        check(get(r/'scope.json')['visible']==1 and get(r/'sandbox.json')['data']==dict(own='ok',peer=1,write=1,network=1) and get(r/'reject.json')['reason']=='outside_input','denied')
    z=synthetic_tests()
    check(len(z['schedule']['rows'])==10,'simulation')
    t=usage(Q);check(not t['unknown'],'usage')
    e=estimate();allowed(0,e['total'],0)
    check(all(v<(900 if k=='A' else 1800) for k,v in e['seconds'].items()),'timing')
    return dict(utc=utc(),threads=len(previous),checks=list(z),usage=t,estimate=e)
if __name__=='__main__':
    results=checks();save(Q/'acceptance.json',results);save(Q/'estimate.json',results['estimate']);print(results['estimate'])
