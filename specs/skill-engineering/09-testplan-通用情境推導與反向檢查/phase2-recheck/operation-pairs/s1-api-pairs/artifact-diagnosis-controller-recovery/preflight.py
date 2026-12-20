from pathlib import Path as P
import json,hashlib,subprocess,tempfile,datetime,time,os
Q=P(__file__).resolve().parent;B=Q.parent;H=B/'artifact-diagnosis-e0-e1';ROOT=Q.parents[6]
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(p):return json.loads(p.read_bytes())
def hashfile(f):
 assert f.is_file() and not f.is_symlink() and '.spec-kit' not in f.parts
 return hashlib.sha256(f.read_bytes()).hexdigest()
def write(f,x):
 with f.open('x') as g:json.dump(x,g,ensure_ascii=False,indent=1)
def verify(d,m):
 for k,h in m.items():
  assert not P(k).is_absolute() and '..' not in P(k).parts and hashfile(d/k)==h,k
 return len(m)
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),'-c','core.quotePath=false',*args],text=True).strip()
def base():
 a={}
 for d in ['artifact-diagnosis-prototype','artifact-diagnosis-autonomy','artifact-diagnosis-e0-e1','attribution-preservation','attribution-preservation-v2','attribution-preservation-controller-v2','attribution-preservation-controller-v3','late-release','rewrite-trace','rewrite-preservation','decision-scope','transition-scope']:
  for name in ['manifest.json','freeze.json','controller/frozen.json']:
   f=B/d/name
   if f.exists():
    v=read(f);a[d+'/'+name]=[hashfile(f),verify(B/d,v.get('files',v))]
 for n,h in zip(['prototype/manifest','autonomy/manifest','e0-e1/freeze','e0-e1/manifest'],['701beda30fb8ab9ff0c720fafb7773e5d534153473072d490eee1aef490e56fc','d501cafa10bef635ad679c380e394bfefe1b9c7d025f5d017137fae780357949','8edc121eecd2ecafb5c1274060718be08613d0ff5f4135a1664a148c1e75fc31','93ef4c4637217ce96cc66af941a87b5bed6634ea7b8f2fa2834dd328b09f2ecf']):
  assert a['artifact-diagnosis-'+n+'.json'][0]==h
 assert [a['artifact-diagnosis-e0-e1/'+n+'.json'][1] for n in ['freeze','manifest']]==[741,853]
 assert git('rev-parse','HEAD')=='98bc1cc87565007b7586e1e344a9a735e592b156'
 status=git('status','--short').splitlines()
 return dict(head=git('rev-parse','HEAD'),status=status,tracked={p:hashfile(ROOT/p) for p in git('diff','HEAD','--name-only').splitlines()},history=a,v4=verify(ROOT,read(B/'v4-results/v4.json')),priorStarts=len(list(H.glob('formal/actors/*/start.json'))))
def server():
 with tempfile.TemporaryDirectory() as t:
  p=subprocess.Popen(['codex','app-server','--stdio','--log-dir',t,'-c','sqlite_home='+json.dumps(t)],cwd=t,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
  def ask(i,m,args):
   p.stdin.write(json.dumps(dict(id=i,method=m,params=args)).encode()+b'\n');p.stdin.flush()
   while True:
    x=json.loads(p.stdout.readline())
    if x.get('id')==i:return x['result']
  try:
   init=ask(1,'initialize',dict(clientInfo=dict(name='artifact_diag',version='0.1'),capabilities=dict(experimentalApi=True)))
   p.stdin.write(b'{"method":"initialized"}\n')
   user=ask(2,'account/read',{'refreshToken':False})
   models=ask(3,'model/list',{'includeHidden':True})
   return dict(version=init['userAgent'].split()[0],authenticated=bool(user.get('account')),model=any(m['model']=='gpt-6.2-sol' for m in models['data']),cli=subprocess.check_output(['codex','--version'],text=True).strip())
  finally:p.stdin.close();p.wait(timeout=10)
if __name__=='__main__':
 a=base();print(a['v4'],a['priorStarts']);write(Q/'baseline.json',a)
 h=read(H/'stop-audit.json');p=H/'formal/actors'/h['rows'][-1]['folder'];v=p/'rpc'
 def rows(f):return [json.loads(x) for x in f.read_text().splitlines()]
 e=rows(v/'public.jsonl');assert e[-1]['params']['arguments']['document']==h['requested'] and len(e)==161 and rows(v/'usage.jsonl')[-1]['mono']<e[-1]['mono']
 assert read(v/'STOP.json')['reason']==read(H/'STOP.json')['reason']=='outside_input'
 assert h['approved'] in read(H/'preflight.json')['inputs']
 for k in ['one','two']:
  r=rows(H/'probe01'/k/'public.jsonl')
  assert r[-1]['method']=='turn/completed' and any(x.get('params',{}).get('item',{}).get('contentItems')==[dict(type='inputText',text='拒絕')] for x in r)
 z=server();print(z);write(Q/'preflight.json',dict(start='2026-12-18T18:19:07Z',checked=now(),server=z,previous=False,priorCall=e[-1],priorStart=read(p/'start.json'),probes=2))
