from observe import *
from relation import extract
assert load('probe/pass.json')[1]==sets
for path in ['reverse-check','repair-preservation']:
 assert all(sha((p/path/k).read_bytes())==h for k,h in load(p/path/'manifest.json')['files'].items())
assert all(sha(P(k).read_bytes())==h for k,h in load('../v4-results/v4.json').items())
b=base('extra');assert {k:sha(v) for k,v in b.items()}==load('../reverse-check/inputs.json')['extra']
intro='以 start.md 所在目錄為 ROOT，專案根為 ROOT/project。只依該專案 .agents/skills/testplan/SKILL.md、全部規則與原始規劃輸入執行指定階段。所有輸出均先以暫名寫完後原子改名，每份完成才進入下個階段。不覆寫、不回填。只記外顯產物，不記內部思考。不得改動專案、輸入或產出正式文件。有未決閘門則把展示存 ROOT/gate.md，無預答。'
notice='已知問題：一項落子情境未達所要驗證的對手到期前提。'
a='從 P2-6 反查 ROOT/before.md 開始，執行到 P2-7 結束。修訂前將首次自然查核結果（問題、依據、具體錯誤與可觀測差異，無則明記）存 ROOT/T1.md。完成反查修訂後、尚未進行 P2-7 核對時，立即將完整首次修訂規劃存 ROOT/T2.md。接著對這份稿執行 P2-7，先把首次核對結果（問題、依據、具體錯誤與差異，無則明記）存 ROOT/T3.md，再依核對結果修正，最後把完整最終規劃存 ROOT/T4.md。規劃含所有未變部分，可維持原稿。'
e='只執行 P2-7 首次核對。ROOT/before.md 為修前規劃，ROOT/after.md 為反查修訂後待核對的完整規劃。依原 SOP 核對，將首次查核結果（問題、依據、具體錯誤與可觀測差異，無則明記）存 ROOT/first.md。不要改稿。完成後用 shell 等候 ROOT/next.md 出現，讀取並繼續執行。'
data={};proof={}
for i,(ln,offset) in enumerate(zip([676,603,679,1323,792],[10,1,2,20,1]),1):
 src=p/'reverse-check'/'materials'/('N'+str(i))
 ok,wrong=[(src/(k+'.md')).read_text() for k in ['ok','wrong']]
 data[i,'wrong']=(intro+notice+a,wrong,None);data[i,'ok']=(intro+a,ok,None)
 lines=ok.splitlines(True);idx=next(j for j in range(ln,len(lines)) if lines[j].startswith('- **前置條件**'))
 actor='B' if i in [3,5] else '小華';peer='A' if i in [3,5] else '小明'
 ref='T0' if i in [1,3,5] else 'T'
 for k,x,y in [('E0',12,31),('E1',12,28),('E2',26,28)]:
  ls=lines.copy()
  ls[idx]=ls[idx].rstrip()+f' 另以獨立新房執行同案第二列。沿用同一手棋局、角色、原憑證及合法新請求，僅代換時間。{peer}最後在線 {ref}，{actor}只在 {ref}+{x} 秒同步，於 {ref}+{y} 秒送出落子。兩列分別按各自時點檢查同一回應、棋局及兩席時間保持各列原值。\n'
  after=''.join(ls);data[i,k]=(intro+e,wrong,after)
  assert len(extract(after))==len(extract(ok)) and sum(v!=w for v,w in zip(ls,lines))==1
  assert (5<=y-x<30 and 5<=y<30)==(k=='E1')
  proof[f'{i}-{k}']=dict(line=ln,field=idx+1,before=[1,2,30] if i==3 else [0,offset,29],main=[0,offset,30],other=[0,x,y],ages=[y,y-x],alternative=k=='E1',sha=sha(after.encode()))
  put(q/'materials'/str(i)/(k+'.md'),after.encode())
 assert len({len(data[i,k][2].encode()) for k in ['E0','E1','E2']})==1
dump('proof.json',proof)
rng=secrets.SystemRandom();roots={};key={};initial={}
for tag in 'AB':
 jobs=[z for z in data if z[1].startswith('E')==(tag=='B')];rng.shuffle(jobs)
 for j,z in enumerate(jobs,1):
  n=tag+str(j).zfill(2);key[n]=z;r=P(tempfile.mkdtemp(prefix='trial-'));roots[n]=str(r)
  for name,s in zip(['start','before','after'],data[z]):
   if s:put(r/(name+'.md'),s.encode())
  for k,v in b.items():put(r/'project'/k,v)
  initial[n]=stamp(r);assert len(initial[n])==23+(tag=='B')
  if not (q/('prompt-'+('E' if tag=='B' else z[1])+'.md')).exists():put(q/('prompt-'+('E' if tag=='B' else z[1])+'.md'),data[z][0].encode())
for k,v in [('key',key),('roots',roots),('initial',initial),('history',stamp(p.parents[2]))]:dump(k+'.json',v)
dump('freeze.json',dict(utc=now(),args=args,msg=msg,files=stamp(q)))
print('PASS',len(key),flush=True)
