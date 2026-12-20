from materials import *
import datetime
assert not (v/'freeze.json').exists()
before=json.loads((v/'v3.json').read_text())
after={k:sha(P(k).read_bytes()) for k in before}
diff=[k for k in before if before[k]!=after[k]]
print(diff);assert len(diff)==8 and not any('technical-research' in k for k in diff)
dump('v4.json',after)
with zipfile.ZipFile(v/'changes.zip','x',8) as out:
 for f in diff:
  if f.startswith('.agents/'):out.write(f)
env={}
for a in ['uname -smr','uv --version','git --version','python3 --version','mvn --version','node --version','docker version --format {{.Server.Version}}','docker image inspect mysql:8.4 --format {{.Id}}']:
 r=subprocess.run(a.split(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 env[a]=[r.returncode,r.stdout.decode()[:500]]
for ref in ['6be1fa4','863461a','5a8f0c1']:
 env[ref]=[cmd('git','rev-parse',ref).decode().strip(),sha(cmd('git','archive',ref,'connect-four'))]
dump('environment.json',env)
key={};dirs={};runs={}
for group,src in [('S6','control'),('S2','extra'),('S3a','a01'),('S3b','b01'),('S1','s01')]:
 for i in range(1,11,2):
  pair=['v3','v4'];secrets.SystemRandom().shuffle(pair)
  for j in (i,i+1):
   n=group+'-'+str(j).zfill(2);arm=key[n]=pair.pop()
   root=P(tempfile.mkdtemp(prefix='lab-',dir='/tmp'))
   dirs[n]=str(root)
   for f,b in data[src].items():
    path=root/f;path.parent.mkdir(exist_ok=True,parents=True);path.write_bytes(b)
   for f in base.namelist():
    if not f.startswith('.agents/'):continue
    if group in ['S6','S2'] and not f.startswith('.agents/skills/testplan/'):continue
    if group.startswith('S3') and not f.startswith('.agents/skills/'):continue
    path=root/f;path.parent.mkdir(exist_ok=True,parents=True);path.write_bytes(base.read(f) if arm=='v3' else P(f).read_bytes())
   runs[n]={str(f.relative_to(root)):sha(f.read_bytes()) for f in root.rglob('*') if f.is_file()}
   if group in ['S6','S2']:assert len(runs[n])==21
   if j==i+1:
    other=runs[group+'-'+str(i).zfill(2)]
    assert runs[n].keys()==other.keys() and {f for f,h in runs[n].items() if h!=other[f]}==set(diff)&runs[n].keys()
dump('key.json',key);dump('roots.json',dirs);dump('initial.json',runs)
dump('freeze.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':{str(f.relative_to(p)):sha(f.read_bytes()) for f in [p/'criteria.md',p/'inputs.zip',p/'inputs.json',*v.glob('*')] if f.is_file()},'archive':sha((p.parent/'v3-results/evidence.zip').read_bytes())})
print(list(dirs.items())[:2])
