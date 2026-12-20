from lab import *
def check(n):
 s=q/'samples'/n;r=P(load('tworoots.json')[n])/'project'
 for name in ['plan','delivery']:
  f=s/(name+'.md')
  if not f.exists():continue
  out=s/(name+'.json')
  if not out.exists():
   args=['uv','run','--script','scripts/check_testplan.py','--spec',str((r/dest).parent/'spec.md'),'--testplan',str(f)]
   a=subprocess.run(args,cwd=r/'.agents/skills/testplan',capture_output=True,text=True)
   dump(out,dict(args=args,exit=a.returncode,stdout=a.stdout,stderr=a.stderr))
  j=load(out);print(n,name,j['exit'],len(json.loads(j['stdout'])['findings']))
if __name__=='__main__':
 for n in load('tworoots.json'):check(n)
