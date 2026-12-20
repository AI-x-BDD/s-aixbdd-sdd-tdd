from pathlib import Path as P
import json,hashlib,zipfile,tempfile,datetime,difflib,secrets,subprocess
q=P(__file__).resolve().parent;p=q.parent;v=p/'v4-results'
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(k,o):
 with (q/k).open('x') as f:json.dump(o,f,ensure_ascii=False,indent=1)
def stamp(r):return {str(k.relative_to(r)):sha(k.read_bytes()) for k in sorted(r.rglob('*')) if k.is_file() and q not in k.parents}
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
if __name__=='__main__':
 hist=stamp(p.parents[2]);dump('history.json',hist)
 b=json.loads((v/'v4.json').read_text())
 assert all(sha(P(f).read_bytes())==h for f,h in b.items())
 for f,h in json.loads((v/'freeze.json').read_text())['sha256'].items():assert sha((p/f).read_bytes())==h
 z=zipfile.ZipFile(p/'inputs.zip')
 files=json.loads((p/'inputs.json').read_text())
 sop='specs/001-connect-four-online/spec.md'
 a=z.read('extra/'+sop).decode()
 assert a==z.read('control/'+sop).decode() and a.count('- **FR-010**:')==1
 line=next(l for l in a.splitlines() if l.startswith('- **FR-010**:'))
 e=a.replace(line,line+' 對局期間，只有同步操作負責確認玩家在線及更新重連期限。落子、離房及發送訊息均不構成返回，也不更新最後確認在線時間。')
 assert a!=e
 (q/'one.diff').write_text(''.join(difflib.unified_diff(a.splitlines(True),e.splitlines(True),'v4','experiment')))
 key={};roots={};initial={}
 for i in range(1,21,2):
  arms=['v4','experiment'];secrets.SystemRandom().shuffle(arms)
  src='control' if i<=9 else 'extra'
  assert len(files[src])==21
  for j in (i,i+1):
   n='%02d'%j;key[n]=arms.pop()
   root=P(tempfile.mkdtemp(dir='/tmp',prefix='rs-'))/'project';roots[n]=str(root)
   for k,h in files[src].items():
    val=z.read(src+'/'+k);assert sha(val)==h
    if k.startswith('.agents/'):
     val=P(k).read_bytes()
    if k==sop and key[n]=='experiment':val=e.encode()
    f=root/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(val)
   initial[n]=stamp(root)
  assert [k for k in files[src] if initial[n][k]!=initial['%02d'%i][k]]==[sop]
 for k,o in [('initial',initial),('roots',roots),('key',key)]:dump(k+'.json',o)
 env={a:subprocess.check_output(a.split()).decode().strip() for a in ['uname -smr','uv --version','python3 --version','git rev-parse HEAD']}
 dump('freeze.json',dict(utc=now(),model='gpt-6.2-sol',reasoning='medium',env=env,sha256={f.name:sha(f.read_bytes()) for f in q.iterdir() if f.is_file()}))
 print(len(hist),list(roots.values()))
