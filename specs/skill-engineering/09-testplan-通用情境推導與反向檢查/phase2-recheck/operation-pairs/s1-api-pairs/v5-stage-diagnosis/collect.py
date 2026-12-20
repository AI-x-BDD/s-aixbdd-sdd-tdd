from lab import *
import collections
def cmd(n,root,plan):
 a=['uv','run','--script','scripts/check_testplan.py','--spec',str((root/dest).parent/'spec.md'),'--testplan',str(plan)]
 r=subprocess.run(a,cwd=root/'.agents/skills/testplan',capture_output=True,text=True)
 return dict(cmd=a,exit=r.returncode,stdout=r.stdout,stderr=r.stderr)
def imported(n,k):
 for l in rows:
  t,j,a,h,size,ns=l.split()
  if n==j and k==a and int(size):
   b=(q/'observed'/n/k/(h+'.md')).read_bytes()
   assert sha(b)==h and len(b)==int(size)
   yield b
if __name__=='__main__':
 roots=load('roots.json');initial=load('initial.json')
 rows=(q/'events.tsv').read_text().splitlines()
 for n,r in roots.items():
  root=P(r);f=q/'samples'/n;f.mkdir(parents=True,exist_ok=True)
  result={}
  for k in stage:
   versions=list(imported(n,k))
   if not versions:continue
   a=versions[0]
   if k=='plan':
    a=next((b for b in versions if re.search(r'^## .*風險.*未涵蓋.*?\n\s*\S',b.decode(errors='replace'),re.M)),versions[-1])
   path=f/(k+'.md')
   if not path.exists():put(path,a)
   assert path.read_bytes()==a
   result[k]=[sha(a),sha(versions[-1]),len(versions)]
   if k=='plan':
    actual=root/'project'/dest
    assert versions[-1]==actual.read_bytes()
    if not (f/'delivery.md').exists():put(f/'delivery.md',versions[-1])
    result['firstCheck']=cmd(n,root/'project',path)
    result['finalCheck']=cmd(n,root/'project',actual)
  result['changed']=[k for k,h in initial[n].items() if not (root/k).is_file() or sha((root/k).read_bytes())!=h]
  result['extra']=sorted(set(stamp(root/'project'))-{k[8:] for k in initial[n] if k.startswith('project/')})
  result['observed']=sorted(k for k in result if k in stage)
  (f/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=1))
  print(n,','.join(result['observed']),result['changed'],[k for k in result['extra'] if k!=dest],*[len(json.loads(result[k]['stdout'])['findings']) if result[k]['stdout'].startswith('{') else 'error' for k in ('firstCheck','finalCheck') if k in result])
