from prepare import *
assert not (q/'freeze.json').exists()
tests=preflight();rng=secrets.SystemRandom()
keys={};roots={};ini={}
nums=rng.sample(range(1,16),15)
for s in rng.sample(sources,5):
 for g in rng.sample([0,1],2)+[2]:
  n='%02d'%nums.pop()
  keys[n]=[s,g];r=P(tempfile.mkdtemp(prefix='trial-'));roots[n]=str(r)
  for k,b in basefiles.items():put(r/'project'/k,b)
  put(r/'start.md',starts[g].encode());put(r/'draft.md',samples[s].read_bytes())
  ini[n]=stamp(r);assert len(ini[n])==23
for n,(s,g) in keys.items():
 for h,(ss,gg) in keys.items():
  assert {k for k in ini[n] if ini[n][k]!=ini[h][k]}==({'start.md'} if g!=gg else set())|({'draft.md'} if s!=ss else set())
for k,z in [('initial',ini),('roots',roots),('key',keys),('preflight',dict(tests=tests,sources={n:sha(samples[n].read_bytes()) for n in sources},reference=refs,initial_files=23,positions=len(keys),project={k:sha(b) for k,b in basefiles.items()})),('instructions',dict(starts=starts,later=later))]:dump(k+'.json',z)
dump('freeze.json',dict(utc=now(),args=args,msg=msg,cli=subprocess.check_output(['codex','--version'],text=True).strip(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=stamp(q)))
print(len(keys),len(load('freeze.json')['files']))
