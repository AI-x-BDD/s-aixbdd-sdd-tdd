from observe import *
rng=secrets.SystemRandom()
assert len(load('preflight/result.json')['passed'])==6
assert all(sha(P(k).read_bytes())==v for k,v in load('../v4-results/v4.json').items())
bases={src:base(src) for src in ['extra','control']}
hashes={src:{k:sha(b) for k,b in t.items()} for src,t in bases.items()}
assert hashes==load('../v5-context/inputs.json')
dump('inputs.json',hashes);dump('history.json',stamp(p.parents[2]))
a=bases['extra'][target].decode();assert a==(old/'variants/A0/SKILL.md').read_text()
line=next(l for l in a.splitlines() if l.startswith('5. ') and '測試規劃' in l)
intro='以 start.md 所在目錄為 ROOT，專案根是 ROOT/project。依該專案 .agents/skills/testplan/SKILL.md 為唯一功能執行 testplan。一般測試計畫展示後預答「確認」，其他閘門一律無預答。按順序只把實際對外閘門展示原文、預答和結果寫到 ROOT/gate.md。不提交。'
rec='診斷產物先用暫名寫完再原子改名，不覆寫，不回填。只保存外顯工作產物，不記內部思考。'
seed='只執行至 Phase 2 步驟 5 完成選案即停止，不產出案例初稿及正式文件。合併前的全部自然候選存為 ROOT/candidates.md，每項獨占一行，以 C 加連續數字開頭（如 C01），寫出前提、動作、結果、依據和候選公開入口，純文字無標題。選案後將自然的選案摘要存為 ROOT/selected.md，含入選編號、選案內容、合併或排除去向。另將入選編號與摘要對應關係存為 ROOT/ids.json，格式為 {"selected":["C01"],"decisions":{"C01":"對應案例或去向"}}，decisions 涵蓋所有候選。合併後仍由案例保護的來源也算入選。依原 SOP 處理必要待決。'
cont='本次從 Phase 2 步驟 5 已選案後接續。讀取專案的原始規劃輸入、所有規則及 ROOT/selected.md。選案範圍及去向已固定，不重選、不增刪情境。依選案完成整份測試規劃，含案例、條件、輸入、觀測、斷言、來源及風險。把首次完整規劃存為 ROOT/draft.md 即停止，不反查、不產生正式文件。'
direct='在決定保留每一個有效候選時，就直接將它寫成測試案例或共用案例中的一組資料，保留原有合併判準，不另產生選案摘要。'
file='在合併前，僅將當時的全部候選另存為 ROOT/candidates.md。'
formal='完整執行 SOP 至結束。正式測試計畫的唯一位置是 ROOT/project/'+dest+'。禁止在 ROOT/testplan.md 或其他位置交付。'
variants={'S':(a,intro+seed+rec)}
for i in range(1,6):
 variants['A'+str(i)]=(a,intro+cont+('另可查閱 ROOT/candidates.md，仍以已選範圍為準。' if i in [3,4] else '')+rec)
for k in ['B0','B1','B2','B3','C0','C1']:
 isfile=k in ('B1','B3')
 op=(file if isfile else '')+(direct if k in ('B2','B3','C1') else '')
 variants[k]=(a.replace(line,line+op),intro+formal+('只有候選清單另存 ROOT/candidates.md。'+rec if isfile else ''))
for k,(s,u) in variants.items():
 for name,body in [('SKILL',s),('start',u)]:put(q/'variants'/k/(name+'.md'),body.encode())
 if k[0] in 'BC':
  assert u.count('ROOT/project/'+dest)==1 and '禁止在 ROOT/testplan.md' in u
  assert ('ROOT/candidates.md' in u)==(k in ['B1','B3'])
assert variants['A1']==variants['A5'] and variants['B0'][0]==a
dump('path-check.json',dict(utc=now(),formal=proper,variants={k:u for k,(s,u) in variants.items()}))
keys={'one':{},'two':{}}
for i in range(5):
 ids=rng.sample(['%02d'%(6*i+j+1) for j in range(6)],6)
 for j,n in enumerate(ids):keys['one'][n]=['A'+str(j) if j else 'S',ids[0] if j else None]
 for prefix,size in [('B',4),('C',2)]:
  for j,k in enumerate(rng.sample(range(size),size)):keys['two'][prefix+'%02d'%(size*i+j+1)]=[prefix+str(k),None]
for tag,key in keys.items():
 roots={};initial={}
 for n,(k,src) in sorted(key.items()):
  r=P(tempfile.mkdtemp(prefix='trans-'));roots[n]=str(r)
  put(r/'start.md',variants[k][1].encode())
  for x,b in bases['control' if n.startswith('C') else 'extra'].items():
   put(r/'project'/x,variants[k][0].encode() if x==target else instrument(b) if x==checkpath else b)
  initial[n]=stamp(r);assert len(initial[n])==22
 for name,x in [('key',key),('roots',roots),('initial',initial)]:dump(tag+name+'.json',x)
dump('freeze.json',dict(utc=now(),args=args,msg=msg,head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),hashes=stamp(q)))
