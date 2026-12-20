from observe import *
rng=secrets.SystemRandom()
assert len(load('preflight/result.json')['passed'])==6
assert all(sha(P(k).read_bytes())==v for k,v in load('../v4-results/v4.json').items())
bases={src:base(src) for src in ['extra','control']}
hashes={src:{k:sha(b) for k,b in t.items()} for src,t in bases.items()}
assert hashes==load('../v5-context/inputs.json')
dump('inputs.json',hashes);dump('history.json',stamp(p.parents[2]))
a=bases['extra'][target].decode();assert a==(old/'variants/A0/SKILL.md').read_text()
intro='以 start.md 所在目錄為 ROOT，專案根是 ROOT/project。依該專案 .agents/skills/testplan/SKILL.md 為唯一功能執行 testplan。一般測試計畫展示後預答「確認」，其他閘門一律無預答。按順序只把實際對外閘門展示原文、預答和結果寫到 ROOT/gate.md。不提交。'
formal='完整執行 SOP 至結束。正式測試計畫的唯一位置是 ROOT/project/'+dest+'。禁止在 ROOT/testplan.md 或其他位置交付。'
rec='診斷產物逐份先用暫名寫完再原子改名，不覆寫，不回填。只保存外顯工作產物，不記內部思考。'
seed='P2-5 合併前另存全部自然候選於 ROOT/candidates.md，合併後反查前首次完整規劃存 ROOT/draft.md，P2-6 後完整規劃存 ROOT/reverse.md，P2-7 後完整規劃存 ROOT/checked.md。各階段完整列出所有案例的前提、動作、預期、觀測與斷言等規劃內容，不省略未變項。'
derive='先只依原始規劃輸入和規則，獨立重推受保護結果、改變各結果的條件、可能錯誤與公開觀測。'
review='本次僅執行 P2-6、P2-7。依原始輸入和全部規則反查 ROOT/input.md 的完整規劃。修訂前將首次辨識的問題及依據、可穿過斷言的具體錯誤及可觀測差異（無則明記）存為 ROOT/findings.md，之後才修訂。將核對後完整規劃存 ROOT/revised.md，保留未變項，不產生正式文件。'
line=next(l for l in a.splitlines() if l.startswith('6. ') and '反向檢查' in l)
variants={'N':(a,intro+formal+seed+rec),'A0':(a,intro+review+rec),'A1':(a,intro+derive+'將完整結論存 ROOT/derived.md 後，等候 ROOT/input.md 出現（外部收到結論後才投放，可用 shell 等候）。再使用該結論。'+review+rec),'B0':(a,intro+formal),'B1':(a.replace(line,line.replace('依「規劃輸入」',derive+'再逐項與案例比對。依「規劃輸入」')),intro+formal)}
assert variants['B1'][0]!=a
for k,(s,u) in variants.items():
 for name,body in [('SKILL',s),('start',u)]:put(q/'variants'/k/(name+'.md'),body.encode())
 assert (u.count('ROOT/'+proper)==1)==(k[0]!='A')
key={};roots={};initial={}
for i in range(5):
 key['N'+str(i+1)]=['N',i,None]
 for j,x in enumerate(rng.sample([(a1,t) for a1 in ['A0','A1'] for t in ['ok','lost','wrong']],6)):key['D%02d'%(6*i+j+1)]=[x[0],i,x[1]]
 for label in 'BC':
  for j,k in enumerate(rng.sample(['B0','B1'],2)):key[label+str(2*i+j).zfill(2)]=[k,i,None]
for n,(k,i,t) in key.items():
 r=P(tempfile.mkdtemp(prefix='trial-'));roots[n]=str(r)
 put(r/'start.md',variants[k][1].encode())
 for x,b in bases['control' if n.startswith('C') else 'extra'].items():put(r/'project'/x,variants[k][0].encode() if x==target else instrument(b) if x==checkpath else b)
 initial[n]=stamp(r);assert len(initial[n])==22
for name,x in [('key',key),('roots',roots),('initial',initial)]:dump(name+'.json',x)
dump('freeze.json',dict(utc=now(),args=args,msg=msg,head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),hashes=stamp(q)))
