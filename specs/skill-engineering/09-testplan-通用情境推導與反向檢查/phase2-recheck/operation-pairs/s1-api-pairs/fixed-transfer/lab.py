from pathlib import Path as P
import json,hashlib,zipfile,tempfile,datetime,difflib,secrets,subprocess
q=P(__file__).resolve().parent;p=q.parent;v=p/'v4-results'
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(k,o):
 with (q/k).open('x') as f:json.dump(o,f,ensure_ascii=False,indent=1)
def stamp(r):return {str(k.relative_to(r)):sha(k.read_bytes()) for k in sorted(r.rglob('*')) if k.is_file() and (r==q or q not in k.parents)}
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
import sys,time,re
prev=p/'return-semantics'
def load(name):return json.loads((q/name).read_text())
def put(f,b):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('xb') as out:out.write(b)
target='.agents/skills/testplan/SKILL.md'
dest='specs/001-connect-four-online/testplan.md'
old=p/'v5-stage-diagnosis'
msg='只在目前工作目錄內工作。讀取 start.md 並依其指示執行。不要使用其他代理、外部資料或其他專案。完成或停止時簡短回報。'
args=['codex','exec','--ephemeral','--skip-git-repo-check','--json','-s','workspace-write','-m','gpt-6.2-sol','-c','model_reasoning_effort="medium"','-c','memories.use_memories=false']
def base(src):
 z=zipfile.ZipFile(p/'inputs.zip');out={}
 for k,h in load('../inputs.json')[src].items():
  b=z.read(src+'/'+k);assert sha(b)==h
  if k.startswith('.agents/'):b=P(k).read_bytes()
  if src=='extra' and k.endswith('/spec.md'):
   line=next(l for l in (prev/'one.diff').read_text().splitlines() if l.startswith('+- **FR-010**'))[1:]
   b=re.sub(rb'^- \*\*FR-010\*\*:.*$',line.encode(),b,flags=re.M)
  out[k]=b
 if src=='extra':assert {k:sha(b) for k,b in out.items()}==load('../return-semantics/initial.json')['12']
 return out
args+=['--ignore-user-config','-c','features.memories=false']
