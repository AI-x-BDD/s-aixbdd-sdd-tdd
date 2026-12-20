import json,re,collections,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from controller import verify
d=Path(sys.argv[1])
s=(d/'README.md').read_text()
for key,count in [('B',19),('Z',14)]:
 vals=re.findall(r'^\|('+key+r'\d\d)\|([^|]+)\|',s,re.M)
 assert [x for x,_ in vals]==[f'{key}{i:02}' for i in range(1,count+1)]
 print(key,collections.Counter(v for _,v in vals))
for p in d.glob('*.md'):
 for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if '://' not in link: assert (d/link).exists(),link
chains=list(d.rglob('batch/events'))
assert all(verify(p.parent) for p in chains)
print('chains',len(chains))
for g in ['routed','direct','prestop']:
 for code in ['307','308']:assert json.loads((d/'evidence'/g/code/'host').read_text())['passed']
assert len((d/'evidence/assertions.log').read_text().splitlines())==22
for line in (d/'evidence/assertions.log').read_text().splitlines():assert line.endswith('[]')
assert not list(d.rglob('auth.json'))
paths=[p for p in d.rglob('*') if p.is_file() and p!=d/'manifest.json']
manifest={str(p.relative_to(d)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}
(d/'manifest.json').write_text(json.dumps(manifest,indent=2))
assert all(hashlib.sha256((d/p).read_bytes()).hexdigest()==h for p,h in json.loads((d/'manifest.json').read_text()).items())
print('manifest',len(paths))
