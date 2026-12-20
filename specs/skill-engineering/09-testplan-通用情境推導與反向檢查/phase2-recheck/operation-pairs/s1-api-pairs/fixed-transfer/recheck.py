from observe import *
def check(n):
 s=q/'samples'/n;r=P(load('roots.json')[n])/'project'
 if not (s/'run.json').exists():return
 for f in sorted(s.rglob('*.md')):
  if f.name not in ['plan.md','precheck.md','delivery.md']:continue
  out=f.with_suffix('.verified.json')
  if not out.exists():
   cmd=['uv','run','--script','scripts/check_testplan.py','--spec',str((r/dest).parent/'spec.md'),'--testplan',str(f)]
   a=subprocess.run(cmd,cwd=P(checkpath).parent.parent,capture_output=True,text=True)
   dump(out,dict(args=cmd,sha=sha(f.read_bytes()),exit=a.returncode,stdout=a.stdout,stderr=a.stderr))
  j=load(out);print(n,str(f.relative_to(s)),j['exit'],len(json.loads(j['stdout'])['findings']),j['sha'][:6])
if __name__=='__main__':
 for n in load('roots.json'):
  if n[0] in 'NBC':check(n)
