from observe import *
f=p/'fixed-transfer';vold=p/'v5-retention'
assert all(sha(P(k).read_bytes())==h for k,h in load(v/'v4.json').items())
b=base('extra')
assert len(b)==21 and args==load(f/'freeze.json')['args']
def read(pr,fn):
 z=(pr/fn).read_bytes()
 assert sha(z)==load(pr/'freeze.json')['hashes' if pr==vold else 'files'][fn],fn
 return z.decode()
a=read(f,'variants/0/SKILL.md');alt=read(f,'variants/1/SKILL.md')
assert a==b[target].decode()==read(vold,'variants/F00/SKILL.md')
ss=read(vold,'variants/F01/SKILL.md')
p0=read(f,'prompts/formal.md')
extra=read(vold,'variants/F01/start.md').splitlines()[-1]
def lines(s):return s.splitlines(True)
def diff(x,y):
 assert len(lines(x))==len(lines(y))
 return [i for i,(aa,bb) in enumerate(zip(lines(x),lines(y)),1) if aa!=bb]
assert diff(a,ss)==[26,27,28] and diff(a,alt)==[28]
assert all(lines(ss)[i].startswith(lines(a)[i].rstrip('\n')) for i in [25,26,27])
s3=ss.replace(lines(a)[27].rstrip('\n'),lines(alt)[27].rstrip('\n'))
assert diff(ss,s3)==[28] and diff(alt,s3)==[26,27,28]
vs=[a,ss,alt,s3]
b[checkpath]=instrument(b[checkpath])
rng=secrets.SystemRandom();key={};initial={};roots={}
for j in range(5):
 for i,g in enumerate(rng.sample(range(4),4)):
  n='%02d'%(j*4+i+1);key[n]=[j+1,g]
  r=P(tempfile.mkdtemp(prefix='trial-'));roots[n]=str(r)
  put(r/'start.md',(p0+('\n'+extra if g%2 else '')).encode())
  for k,z in b.items():put(r/'project'/k,vs[g].encode() if k==target else z)
  initial[n]=stamp(r)
  assert len(initial[n])==22
deltas={}
for n,(_,g) in key.items():
 for m,(_,h) in key.items():
  diffset=sorted(k for k,z in initial[n].items() if initial[m][k]!=z)
  assert diffset==sorted((['project/'+target] if g!=h else [])+(['start.md'] if g%2!=h%2 else []))
  if g<h:deltas[str(g)+str(h)]=[diffset,diff(vs[g],vs[h])]
for k,z in [('roots',roots),('initial',initial),('key',key),('factors',deltas)]:dump(k+'.json',z)
dump('freeze.json',dict(utc=now(),args=args,msg=msg,cli=subprocess.check_output(['codex','--version'],text=True).strip(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=stamp(q)))
print(deltas,len(key))
