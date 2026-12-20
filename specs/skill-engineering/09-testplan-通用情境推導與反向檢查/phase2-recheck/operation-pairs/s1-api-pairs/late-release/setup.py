from preflight import *
assert not (q/'freeze.json').exists()
for k,z in shared.items():put(q/'common'/k,z)
for i,s in enumerate(tails):put(q/'tails'/str(i),s.encode())
put(q/'semantic.diff',delta.encode())
rng=secrets.SystemRandom();key={};roots={};initial={}
for j in range(5):
 for i,g in enumerate(rng.sample(range(4),4)):
  n='%02d'%(j*4+i+1)
  key[n]=[j+1,g]
  r=P(tempfile.mkdtemp(prefix='trial-'));prepare(r);roots[n]=str(r)
  assert stamp(r)==stamp(q/'common')
  initial[n]=stamp(r)
for x,y in [(0,1),(2,3)]:
 assert diff(vs[x],vs[y])==[26,27,28]
 for i in range(25,28):
  assert lines(vs[y])[i][len(lines(vs[x])[i].rstrip('\n')):]==lines(ss)[i][len(lines(a)[i].rstrip('\n')):]
for x,y in [(0,2),(1,3)]:assert tails[x].replace(lines(a)[27].rstrip('\n'),lines(alt)[27].rstrip('\n'))==tails[y]
for k,z in [('roots',roots),('initial',initial),('key',key),('preflight',dict(tests=tests,common_files=len(shared),versions=[sha(x.encode()) for x in tails],diffs={'01/23':'26-28 + record instructions','02/13':'28 only'},product_changes=changes))]:dump(k+'.json',z)
dump('freeze.json',dict(utc=now(),args=args,msg=msg,cli=subprocess.check_output(['codex','--version'],text=True).strip(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=stamp(q)))
print('PASS',len(roots),len(load('freeze.json')['files']))
