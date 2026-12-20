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
def setup():
 assert all(sha(P(k).read_bytes())==h for k,h in load('../v4-results/v4.json').items())
 b=base('extra');c=base('control');a=b[target].decode()
 assert a==(old/'variants/A0/SKILL.md').read_text()
 common=(old/'variants/A0/start.md').read_text()
 rec='所有指定階段檔案均放在 start.md 同層，用相對專案路徑。完整寫入暫存檔後再原子改名，禁止覆寫或事後回填。只保留可核實的工作產物，不記內部思考。'
 seed=common+'本次僅執行到 Phase 2 步驟 5 合併之前，將當時全部情境候選、依據、前提、操作、可觀察結果及候選公開邊界存為 candidates.md 即停止。若先遇停止分支，只依原 SOP 回報。'+rec
 cont=common+'本次接續 Phase 2 步驟 5。讀取原規劃輸入、所有規則及同層已完成的 candidates.md，沿用整份候選，不重新推導。只完成步驟 5，不進入步驟 6。'+rec
 merge='只有保留案例能揭露被合併情境要防止的錯誤才可合併，否則分開保留。'
 check='逐項核對每個有效候選是否已有對應案例及能識別該錯誤的斷言，或有成立的排除依據，補齊遺漏。'
 variants={'S':(a,seed)}
 line=next(l for l in a.splitlines() if l.startswith('5. ') and '測試規劃' in l)
 for i in range(4):
  m=merge if i&1 else '';t=check if i&2 else ''
  add=m+'僅記實際發生的合併來源、去向及依據到 merges.md，沒有則寫無，不填逐項表。完成選案並形成完整測試規劃時先存整份為 before.md。'+t+'本步結束時將整份規劃存為 draft.md，若無變化直接複製。兩份都需包含案例、前提、輸入、公開觀測、斷言、依據、風險與選擇結論。'
  variants['A'+str(i)]=(a.replace(line,line+add),cont)
  for j in range(2):
   r=old/'variants'/('A'+str(j));s=(r/'SKILL.md').read_text()
   variants['F%d%d'%(i,j)]=(s.replace(line,line+m+t),(r/'start.md').read_text())
 for k,(s,u) in variants.items():
  for name,body in [('SKILL',s),('start',u)]:put(q/'variants'/k/(name+'.md'),body.encode())
 dump('history.json',stamp(p.parents[2]))
 dump('inputs.json',{src:{k:sha(x) for k,x in data.items()} for src,data in [('extra',b),('control',c)]})
 key={};rng=secrets.SystemRandom()
 for i in range(5):
  key['%02d'%(i+1)]=['S',None]
  for j,k in enumerate(rng.sample(range(4),4)):key['%02d'%(6+i*4+j)]=['A'+str(k),'%02d'%(i+1)]
 for mode,arms in [('full','B0 B1 B2 B3'),('short','B0 B1'),('control','C0 C1')]:
  dump(mode+'.json',[rng.sample(arms.split(),len(arms.split())) for i in range(5)])
 prepare(key,'one')
 dump('freeze.json',dict(utc=now(),args=args,msg=msg,head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),hashes=stamp(q)))
def prepare(key,tag):
 roots={};initial={}
 for n,(k,src) in sorted(key.items()):
  r=P(tempfile.mkdtemp(prefix='rp-'));roots[n]=str(r)
  u=q/'variants'/k;put(r/'start.md',(u/'start.md').read_bytes())
  for f,b in base('control' if n.startswith('C') else 'extra').items():put(r/'project'/f,(u/'SKILL.md').read_bytes() if f==target else b)
  initial[n]=stamp(r);assert len(initial[n])==22
 for name,x in [('key',key),('roots',roots),('initial',initial)]:dump(tag+name+'.json',x)
