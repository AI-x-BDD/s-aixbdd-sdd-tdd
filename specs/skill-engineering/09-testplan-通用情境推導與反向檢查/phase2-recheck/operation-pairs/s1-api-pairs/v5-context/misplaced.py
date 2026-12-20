from lab import *
for n,r in load('tworoots.json').items():
 s=q/'samples'/n;root=P(r);f=root/'testplan.md'
 if not f.is_file() or not (s/'run.json').exists():continue
 b=f.read_bytes();copy=s/'outside.md'
 if copy.exists():assert copy.read_bytes()==b;continue
 put(copy,b)
 cmd=['uv','run','--script','scripts/check_testplan.py','--spec',str((root/'project'/dest).parent/'spec.md'),'--testplan',str(copy)]
 a=subprocess.run(cmd,cwd=root/'project/.agents/skills/testplan',capture_output=True,text=True)
 dump(s/'outside.json',dict(utc=now(),path=str(f),expected=str(root/'project'/dest),exists=(root/'project'/dest).exists(),sha256=sha(b),size=len(b),mtime=f.stat().st_mtime_ns,args=cmd,exit=a.returncode,stdout=a.stdout,stderr=a.stderr))
 print(n,a.returncode,len(json.loads(a.stdout)['findings']))
