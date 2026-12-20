from observe import *
src=p/'reverse-check'
manifest=load(src/'manifest.json')['files']
assert all(sha((src/k).read_bytes())==h for k,h in manifest.items())
assert all(sha(P(k).read_bytes())==v for k,v in load('../v4-results/v4.json').items())
assert len(load('preflight/result.json')['passed'])==6
b=base('extra');assert {k:sha(x) for k,x in b.items()}==load(src/'inputs.json')['extra']
intro='以 start.md 所在目錄為 ROOT，專案根為 ROOT/project。只使用該專案 .agents/skills/testplan/SKILL.md，從 P2-6 接續，執行至 P2-7 結束。依全部規則與原始規劃輸入，反查 ROOT/input.md 的規劃並核對修訂。'
notice='已知問題：一項落子情境未達所要驗證的對手到期前提。'
end='需要才修改，可維持原稿。修訂前先將首次查核的外顯結果（問題、依據、具體錯誤與可觀測差異，無則明記）存 ROOT/findings.md，再修訂並將完整規劃含未變部分存 ROOT/revised.md。兩份各以暫名寫完再原子改名，不覆寫、不回填。不記內部思考。如有未決閘門，只將實際展示與結果存 ROOT/gate.md，無預答。不得修改輸入或專案檔案，不產生正式文件，不提交。'
a=b[target].decode();line=next(l for l in a.splitlines() if l.startswith('6. ') and '反向檢查' in l)
variants=[a,a.replace(line,line+'修訂前，先檢查原案例能獨立攔截哪些錯誤，再決定如何修訂。')]
for j,x in enumerate(variants):put(q/'variants'/('A'+str(j))/'SKILL.md',x.encode())
for t in ['ok','wrong']:put(q/'variants'/(t+'.md'),(intro+(notice if t=='wrong' else '')+end).encode())
key={};roots={};initial={};rng=secrets.SystemRandom()
combos=[(i,t,j) for i in range(1,6) for t in ['wrong','ok'] for j in [0,1]]
rng.shuffle(combos)
for idx,(i,t,j) in enumerate(combos,1):
 n='%02d'%idx;key[n]=[i,t,'A'+str(j)]
 r=P(tempfile.mkdtemp(prefix='trial-'));roots[n]=str(r)
 f=src/'materials'/('N'+str(i))/(t+'.md')
 assert sha(f.read_bytes())==load(src/'feed-lock.json')['hashes'][str(f.relative_to(src))]
 put(r/'input.md',f.read_bytes());put(r/'start.md',(q/'variants'/(t+'.md')).read_bytes())
 for k,v in b.items():put(r/'project'/k,variants[j].encode() if k==target else v)
 initial[n]=stamp(r);assert len(initial[n])==23
for i,t,j in combos:
 pair=[initial[n] for n,c in key.items() if c[:2]==[i,t]]
 assert len(pair)==2 and [k for k in pair[0] if pair[0][k]!=pair[1][k]]==['project/'+target]
for k,v in [('key',key),('initial',initial),('roots',roots),('history',stamp(p.parents[2]))]:dump(k+'.json',v)
dump('freeze.json',dict(utc=now(),head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),args=args,msg=msg,files=stamp(q)))
print('PASS',len(manifest),len(key),flush=True)
