from lab import *
z=load('freeze.json')
assert all(sha((q/k).read_bytes())==h for k,h in z['files'].items())
assert all(sha(P(k).read_bytes())==h for k,h in load(v/'v4.json').items())
assert all(sha((p/'planning-trace'/k).read_bytes())==h for k,h in load('../planning-trace/manifest.json')['files'].items())
s={'01':None,'02':'11111','03':None,'04':'10011','05':'10111'}
lock=dict(scores=sha((q/'scores.md').read_bytes()),SMLFX=s,V345={n:('---' if a is None else '11'+str(int(a=='11111'))) for n,a in s.items()},evidence=stamp(q/'samples'))
if not (q/'lock.json').exists():dump('lock.json',dict(utc=now(),data=lock))
assert load('lock.json')['data']==lock
key=load('key.json');initial=load('initial.json');roots=load('roots.json')
assert sorted(key.values())==[1,2,3,4,5] and set(key)==set(s)==set(roots)==set(initial) and len(set(roots.values()))==5
bs=base('extra')
assert len(bs)==21
counts={};extra={}
for n in s:
 r=P(roots[n]);o=q/'samples'/n
 assert stamp(r/'project')=={k:sha(b) for k,b in bs.items()}
 assert initial[n]==initial['01'] and len(initial[n])==22
 assert all(sha((r/k).read_bytes())==h for k,h in initial[n].items())
 u=load(o/'run.json');assert u['code']==0 and u['intact'] and len(u['info'])==1
 ev=u['events'];expected=['gate'] if not s[n] else ['candidates','selected','decisions','draft']
 assert [x[1] for x in ev]==expected
 assert all(sha((o/(k+'.md')).read_bytes())==h==sha((r/(k+'.md')).read_bytes()) for _,k,t,h,l in ev)
 assert not s[n] or ev[0][2]<min(ev[1][2],ev[2][2])<=max(ev[1][2],ev[2][2])<ev[3][2]
 a=u['info'][0]['usage'];counts[n]=[u['seconds'],a['input_tokens']+a['output_tokens'],a['cached_input_tokens']]
 extra[n]=[k for k in stamp(r) if k not in initial[n] and k not in [t+'.md' for t in expected]]
check=dict(frozen=len(z['files']),v4=len(load(v/'v4.json')),prior=len(load('../planning-trace/manifest.json')['files']),position=key,cost=counts,extra=extra,total=sum(x[1] for x in counts.values()))
if not (q/'verified.json').exists():dump('verified.json',check)
assert load('verified.json')==check
print(check)
