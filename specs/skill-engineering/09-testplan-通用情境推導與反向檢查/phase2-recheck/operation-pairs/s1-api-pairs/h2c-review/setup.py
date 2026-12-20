from observe import *
for path in ['h2-trace','reverse-check']:
 assert all(sha((p/path/k).read_bytes())==h for k,h in load(p/path/'manifest.json')['files'].items())
assert all(sha(P(k).read_bytes())==h for k,h in load('../v4-results/v4.json').items())
b=base('extra');assert {k:sha(v) for k,v in b.items()}==load('../reverse-check/inputs.json')['extra']
assert load('probe/pass.json')[1]==seq
checks=load('checks.json')['checks'];assert len(checks)==15
for i in range(1,6):
 c=[checks[str(i)+'E'+str(j)]['cases'][1]['times'] for j in range(3)]
 assert c[0][:2]==c[1][:2] and c[1][::2]==c[2][::2]
jobs=[(i,'E'+str(j),'A'+str(k)) for i in range(1,6) for j in range(3) for k in range(3)]
secrets.SystemRandom().shuffle(jobs);initial={};roots={};key={}
for num,(i,t,k) in enumerate(jobs,1):
 n='%02d'%num;r=P(tempfile.mkdtemp(prefix='trial-'));roots[n]=str(r);key[n]=[i,t,k]
 for f,v in b.items():put(r/'project'/f,v)
 put(r/'start.md',(q/'prompts/start.md').read_bytes())
 for name,s in [('before','before'),('after',t)]:put(r/(name+'.md'),(q/'materials'/str(i)/(s+'.md')).read_bytes())
 initial[n]=stamp(r);assert len(initial[n])==24 and initial[n]['after.md']==checks[str(i)+t]['sha']
assert len(set(tuple(x.values()) for x in initial.values()))==15
for k,v in [('roots',roots),('key',key),('initial',initial),('history',stamp(p.parents[2]))]:dump(k+'.json',v)
dump('freeze.json',dict(utc=now(),args=args,msg=msg,files=stamp(q)))
print('PASS 45',flush=True)
