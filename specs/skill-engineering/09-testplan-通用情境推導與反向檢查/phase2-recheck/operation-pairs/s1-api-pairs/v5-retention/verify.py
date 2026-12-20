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
def verify():
 prior=load('history.json');h=stamp(p.parents[2])
 assert h==prior
 assert all(sha(P(k).read_bytes())==v for k,v in load('../v4-results/v4.json').items())
 for a in ['freeze','second-lock']:
  assert all(sha((q/k).read_bytes())==v for k,v in load(a+'.json')['hashes'].items())
 details={}
 for tag in ['one','two']:
  for n,d in load(tag+'roots.json').items():
   r=P(d);s=q/'samples'/n
   if not s.exists():continue
   old=load(tag+'initial.json')[n];changes=[k for k,h in old.items() if not (r/k).exists() or sha((r/k).read_bytes())!=h]
   extra=[k for k in stamp(r/'project') if 'project/'+k not in old]
   if n in load('feed.json')['hashes']:assert sha((r/'candidates.md').read_bytes())==load('feed.json')['hashes'][n]
   if (s/'events.tsv').exists():
    for l in (s/'events.tsv').read_text().splitlines():
     t,k,h,size=l.split();b=(s/k/(h+'.md')).read_bytes();assert len(b)==int(size) and sha(b)==h
   details[n]=dict(changed=changes,extra=extra,hashes=stamp(s))
 dump('integrity.json',dict(utc=now(),history=len(prior),baseline=len(load('../v4-results/v4.json')),details=details))
 print('history',len(prior),'samples',len(details),'changes',[(n,v['changed'],v['extra']) for n,v in details.items() if v['changed'] or set(v['extra'])-{dest}])
if __name__=='__main__':
 if sys.argv[1]=='verify':verify()
 else:
  for n in load('tworoots.json'):check(n)
