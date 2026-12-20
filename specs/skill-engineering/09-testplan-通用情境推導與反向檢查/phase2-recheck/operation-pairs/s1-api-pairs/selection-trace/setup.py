from lab import *
assert not (q/'freeze.json').exists()
assert all(sha(P(k).read_bytes())==h for k,h in load(v/'v4.json').items())
assert args==load('../planning-trace/freeze.json')['args']
b=base('extra')
assert len(b)==21
assert all(sha(z)==load('../fixed-context/freeze.json')['files']['project/'+k] for k,z in b.items())
roots={};initial={};key={}
for j,i in enumerate(secrets.SystemRandom().sample(range(1,6),5),1):
 n='%02d'%i;key[n]=j
 r=P(tempfile.mkdtemp(prefix='trial-'));roots[n]=str(r)
 put(r/'start.md',(q/'start.md').read_bytes())
 for k,z in b.items():put(r/'project'/k,z)
 initial[n]=stamp(r);assert len(initial[n])==22 and initial[n]==next(iter(initial.values()))
for k,d in [('roots',roots),('initial',initial),('key',key)]:dump(k+'.json',d)
dump('freeze.json',dict(utc=now(),args=args,msg=msg,cli=subprocess.check_output(['codex','--version'],text=True).strip(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=stamp(q)))
print(len(roots),len(load('freeze.json')['files']))
