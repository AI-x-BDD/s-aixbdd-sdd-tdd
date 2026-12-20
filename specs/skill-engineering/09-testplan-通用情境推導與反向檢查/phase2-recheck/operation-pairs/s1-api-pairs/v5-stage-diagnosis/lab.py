from pathlib import Path as P
import json,hashlib,zipfile,tempfile,datetime,difflib,secrets,subprocess
q=P(__file__).resolve().parent;p=q.parent;v=p/'v4-results'
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(k,o):
 with (q/k).open('x') as f:json.dump(o,f,ensure_ascii=False,indent=1)
def stamp(r):return {str(k.relative_to(r)):sha(k.read_bytes()) for k in sorted(r.rglob('*')) if k.is_file() and q not in k.parents}
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
import sys,time,re
prev=p/'return-semantics'
def load(name):return json.loads((q/name).read_text())
def put(f,b):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('xb') as out:out.write(b)
target='.agents/skills/testplan/SKILL.md'
dest='specs/001-connect-four-online/testplan.md'
stage=['candidates','draft','review','checked','gate','plan']
def setup():
 hist=stamp(p.parents[2]);dump('history.json',hist)
 assert all(sha(P(k).read_bytes())==h for k,h in json.loads((v/'v4.json').read_text()).items())
 assert all(sha((p/k).read_bytes())==h for k,h in json.loads((v/'freeze.json').read_text())['sha256'].items())
 z=zipfile.ZipFile(p/'inputs.zip');base={}
 for k,h in json.loads((p/'inputs.json').read_text())['extra'].items():
  b=z.read('extra/'+k);assert sha(b)==h
  if k.startswith('.agents/'):b=P(k).read_bytes()
  if k.endswith('/spec.md'):
   line=next(l for l in (prev/'one.diff').read_text().splitlines() if l.startswith('+- **FR-010**'))[1:]
   b=re.sub(rb'^- \*\*FR-010\*\*:.*$',line.encode(),b,flags=re.M)
  base[k]=b
 assert {k:sha(b) for k,b in base.items()}==json.loads((prev/'initial.json').read_text())['12']
 a=base[target].decode()
 def revise(a,step,addition):
  l=next(l for l in a.splitlines() if l.startswith(str(step)+'. ') and ('測試規劃' in l or '逐條驗證' in l))
  return a.replace(l,l+addition)
 snap='依階段產物紀錄約定，在合併前將全部情境候選保存到 candidates.md，再將本步完成的整份測試規劃存為 draft.md，兩份均在反向檢查開始前完成。'
 stronger='在情境推導時，按每個業務結果回查共同決定它的條件。對可達組合比較改變其中一項會否改變結果。僅在受保護結果和能辨識的錯誤均相同時合併，保留差異的親自可驗前提。'.replace('親自可驗','可驗證')
 review='對各項受保護效果，逐一用可能違反該效果的行為檢驗現有斷言。若這種行為仍可通過，依序比較其他可達前提與公開可觀察結果，找出能使正確與錯誤行為呈現差異的觀測，並重查補強後哪項斷言會失敗。'
 common=revise(revise(a,6,'完成此步後、進入下一步前，按階段產物紀錄約定將整份反查後規劃另存為 review.md。'),7,'按階段產物紀錄約定將整份核對後規劃另存為 checked.md，再進入 Phase 3。')
 variants={'A0':a,'A1':revise(common,5,snap),'A2':revise(common,5,stronger+snap),'B0':common,'B1':revise(common,6,review)}
 commonmsg='使用本目錄 project 作為專案根，依當地 .agents/skills/testplan/SKILL.md 為唯一功能執行 testplan。一般計畫展示後預答「確認」，其餘沒有預答。依 SOP 自主執行，按順序將各閘門展示原文、預答及最終產出記錄在 project 外、與 start.md 同層的 gate.md。不要提交。'
 rec='階段產物紀錄約定：SOP 指定的各份階段文件放在 project 外與 start.md 同層。使用相對專案路徑。保存當時完整、可獨立閱讀的外顯工作產物，含案例、前提、觀測、斷言、來源及選用或排除的結論，不記錄內部思考過程。每份先在別名完成，再原子改名為指定檔名，不得覆寫。後續版本可由前版複製後調整，沒有變化也各存一份。不得事後從最終文件回填。按原 SOP 處理停止分支。'
 cont='接續當前工作。讀取原始規劃輸入及全部規則，載入 start.md 同層的 draft.md 作為已完成 Phase 2 步驟 5 的整份測試規劃。從 Phase 2 步驟 6 開始，執行至結束，不重新起案，不改寫 draft.md。'
 prompts={k:commonmsg+('' if k=='A0' else ('\n'+cont if k[0]=='B' else '')+'\n'+rec) for k in variants}
 for k,b in variants.items():
  put(q/'variants'/k/'SKILL.md',b.encode());put(q/'variants'/k/'start.md',prompts[k].encode())
 key={};rng=secrets.SystemRandom();roots={};initial={}
 for block in range(5):
  arms=['A0','A1','A2'];rng.shuffle(arms);links=[]
  for j,arm in enumerate(arms):
   n='%02d'%(3*block+j+1);key[n]=[arm,None]
   if arm!='A0':links.append(n)
  rng.shuffle(links)
  for j,src in enumerate(links):
   arms=['B0','B1'];rng.shuffle(arms)
   for k,arm in enumerate(arms):key[str(16+4*block+2*j+k)]=[arm,src]
 for n,(arm,src) in sorted(key.items()):
  root=P(tempfile.mkdtemp(dir='/tmp',prefix='sd-'));roots[n]=str(root)
  put(root/'start.md',prompts[arm].encode())
  for f,b in base.items():put(root/'project'/f,variants[arm].encode() if f==target else b)
  initial[n]=stamp(root)
  assert len(initial[n])==22
 for n in ['key','roots','initial']:dump(n+'.json',locals()[n])
 env={a:subprocess.check_output(a.split()).decode().strip() for a in ['uname -smr','uv --version','python3 --version','git rev-parse HEAD']}
 dump('freeze.json',dict(utc=now(),model='gpt-6.2-sol',effort='medium',env=env,hashes={str(f.relative_to(q)):sha(f.read_bytes()) for f in q.rglob('*') if f.is_file()}))
 print(len(hist),len(base),len(roots),roots)
def watch():
 roots=load('roots.json');seen={}
 while not (q/'done').exists():
  for n,r in roots.items():
   for k in stage:
    f=P(r)/'project'/dest if k=='plan' else P(r)/(k+'.md')
    try:
     st=f.stat();sig=(st.st_mtime_ns,st.st_size,st.st_ino)
     if seen.get((n,k))==sig:continue
     b=f.read_bytes()
    except FileNotFoundError:continue
    seen[n,k]=sig;h=sha(b);out=q/'observed'/n/k/(h+'.md')
    if not out.exists():put(out,b)
    with (q/'events.tsv').open('a') as g:print(now(),n,k,h,len(b),st.st_mtime_ns,sep='\t',file=g)
  time.sleep(.18)
def feed():
 roots=load('roots.json');initial=load('initial.json');locks={}
 for n,(arm,src) in sorted(load('key.json').items()):
  if not src:continue
  h=next(x.split()[3] for x in (q/'events.tsv').read_text().splitlines() if x.split()[1:3]==[src,'draft'] and int(x.split()[4]))
  b=(q/'observed'/src/'draft'/(h+'.md')).read_bytes()
  assert b and sha(b)==h and b==(P(roots[src])/'draft.md').read_bytes()
  assert stamp(P(roots[n]))==initial[n]
  locks[n]=h
 for n,h in locks.items():
  src=load('key.json')[n][1]
  put(P(roots[n])/'draft.md',(q/'observed'/src/'draft'/(h+'.md')).read_bytes())
  assert sha((P(roots[n])/'draft.md').read_bytes())==h
 assert all(locks[str(i)]==locks[str(i+1)] for i in range(16,36,2))
 dump('feed.json',dict(utc=now(),hashes=locks))
 print(len(locks),'paired')
if __name__=='__main__':globals()[sys.argv[1]]()
