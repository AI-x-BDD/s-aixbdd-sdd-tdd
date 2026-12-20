from livecheck import *
from preflight import base,server
from auditpath import candidate
check(base()==get(R/'baseline.json') and server()==get(R/'preflight.json')['server'],'baseline')
check(not list((R/'live').iterdir()),'already')
check(sum(get(R/'mechanical/a03/passed.json')['counts'].values())==64 and len(get(R/'regression/b02/passed.json'))==12,'test')
check(get(R/'regression/cut03/passed.json')['postlock']=='verified','recover')
for k,p in get(R/'plan.json').items():
 o=R/'mechanical/sim02'/k
 check((neg(o,p) if k=='S6' else inspect_live(o,p))['passed'],'simulation')
c=R/'candidate02/candidate.json';verify(R,get(c)['files'])
save(R/'freeze.json',dict(utc=utc(),files=stamp(R),candidate=digest(c)))
print(digest(R/'freeze.json'))
