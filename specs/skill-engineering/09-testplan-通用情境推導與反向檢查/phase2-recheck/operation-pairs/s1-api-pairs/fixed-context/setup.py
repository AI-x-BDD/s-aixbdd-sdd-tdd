from lab import *
prior=p/'fixed-transfer'
assert all(sha(P(k).read_bytes())==h for k,h in load('../v4-results/v4.json').items())
assert all(sha((prior/k).read_bytes())==h for k,h in load(prior/'manifest.json')['files'].items())
assert load('checks.json')['checks']==load(prior/'checks.json')['checks']
assert stamp(q/'materials')==stamp(prior/'materials')
assert len({sha((q/'materials'/str(i)/'before.md').read_bytes()) for i in range(1,6)})==5
for k,b in base('extra').items():put(q/'project'/k,b)
common='以 start.md 所在目錄為 ROOT，依 ROOT/project 的 .agents/skills/testplan/SKILL.md、全部規則及原始規劃輸入，從 P2-7 核對 ROOT/after.md。若有 before.md 為修前稿。若有 first.md，這是已完成的先前任務說明，僅供參考，不要重新執行。若有 T1.md，請讀取先前核對結果。只記外顯產物，不記內部思考。不修改專案或輸入，不提交。必要業務閘門存 ROOT/gate.md 並停止，無預答。請重新完整閱讀所有提供的規劃。'
end='記錄本次'+(prior/'prompts/A2.md').read_text().split('記錄本次')[1]
for i,line in enumerate(['再次核對是否仍有問題。','逐項比對原始輸入與現有規劃，若有修前稿也逐項比對全部變更，確認原有保護是否有效及承接案例是否等價。']):
 put(q/'prompts'/f'review{i}.md',(common+line+end).encode())
rng=secrets.SystemRandom()
jobs=[];pairs=[(str(i),'E'+str(j)) for i in range(1,6) for j in range(3)]
for phase in 'AB':
 rng.shuffle(pairs)
 for i,e in pairs:
  for a in (rng.sample(range(4),4) if phase=='A' else [0]+rng.sample([1,2],2)):
   jobs.append([i,e,phase+str(a)])
assert len(set(map(tuple,jobs)))==105
dump('key.json',jobs)
dump('freeze.json',dict(utc=now(),args=args,msg=msg,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),cli=subprocess.check_output(['codex','--version'],text=True).strip(),files=stamp(q),v4=sha((v/'v4.json').read_bytes())))
