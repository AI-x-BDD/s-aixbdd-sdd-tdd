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
 line=next(l for l in a.splitlines() if l.startswith('5. ') and '測試規劃' in l)
 fmt='合併前把當時自然推導的全部候選存為 candidates.md。依業務操作分段，每段一行，以全形分號「；」分隔同一操作的各情境。每個情境使用「編號 前提與操作 → 預期結果 ｜ 依據與候選公開邊界」的純文字格式（不用外引號，分隔符只供分隔，沒有結果時寫未知）。'
 after='重新讀取同層 candidates.md 原文，沿用整份候選，不重新起案。選案完成後先把實際入選情境、前提、操作、預期、可用入口、來源及實際合併或排除去向以精簡清單存為 selected.md。'
 write='依入選結果寫出完整測試規劃，含案例、前提、輸入、觀測、斷言、依據與風險。將本步首次完整規劃存為 draft.md，立即停止，不進入反查。'
 chk='在選案後轉入案例時，逐項核對有效候選與案例的對應，確認斷言能辨識原情境的錯誤，或有成立的排除依據，補齊遺漏。'
 split='將同一操作下各個不同的候選情境分行呈現，再選案。'
 variants={}
 for i in range(6):
  text=(fmt if not i else '')+after+(chk if i==4 else '')+write
  pre='本次只執行至 Phase 2 步驟 5 結束。'
  if i:pre+='接續已完成的合併前候選。先讀原始規劃輸入及全部規則，從步驟 5 的選案開始。'
  if i==5:
   pre='接續已選案的 Phase 2 步驟 5，先讀原始規劃輸入及全部規則，從轉寫案例開始。'
   text='讀取同層 selected.md，沿用已凍結的選案結果，不重新推導、增刪或改選情境。'+write
  variants['A'+str(i)]=(a.replace(line,line+text),common+pre+rec)
 for i,op in enumerate(['',split,chk]):
  for j in range(2):
   snap='在合併前將全部情境候選存為 candidates.md。' if j else ''
   variants['F%d%d'%(i,j)]=(a.replace(line,line+snap+op),common+(rec if j else ''))
 for k,(s,u) in variants.items():
  for name,body in [('SKILL',s),('start',u)]:put(q/'variants'/k/(name+'.md'),body.encode())
 dump('history.json',stamp(p.parents[2]))
 dump('inputs.json',{src:{k:sha(x) for k,x in data.items()} for src,data in [('extra',b),('control',c)]})
 assert load('inputs.json')==load('../v5-retention/inputs.json')
 key={};rng=secrets.SystemRandom()
 for i in range(5):
  ids=rng.sample(['%02d'%(6*i+j+1) for j in range(6)],6)
  for j,n in enumerate(ids):key[n]=['A'+str(j),ids[1] if j==5 else ids[0] if j else None]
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
