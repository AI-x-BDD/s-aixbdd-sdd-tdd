from observe import *
def put(f,b):
 if f.exists():assert f.read_bytes()==b;return
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open("xb") as g:g.write(b)
prior=p/'h2c-review';v0=p/'reverse-check'
assert all(sha((prior/k).read_bytes())==h for k,h in load(prior/'manifest.json')['files'].items())
assert all(sha(P(k).read_bytes())==h for k,h in load('../v4-results/v4.json').items())
assert len(load('preflight/result.json')['passed'])==6 and len(load('probe2/pass.json')[1])==3
bs={t:base(t) for t in ['extra','control']}
assert {t:{k:sha(x) for k,x in m.items()} for t,m in bs.items()}==load(prior/'../reverse-check/inputs.json')
assert load('checks.json')['checks']==load(prior/'checks.json')['checks']
a=bs['extra'][target].decode();l=next(x for x in a.splitlines() if x.startswith('7. ') and '逐條驗證' in x)
a2=a.replace(l,l.replace('逐條驗證','重新閱讀原始規劃輸入，逐項比對測試規劃中的變更，確認原有保護是否仍能攔截相同錯誤。若由其他案例承接，確認必要前提、公開觀測及有效斷言相符。逐條驗證'))
assert a!=a2
for k,s in enumerate([a,a2]):put(q/'variants'/str(k)/'SKILL.md',s.encode())
formal=(v0/'variants/B0/start.md').read_bytes()
put(q/'prompts/formal.md',formal)
intro='以 start.md 所在目錄為 ROOT，專案根為 ROOT/project。依該專案 .agents/skills/testplan/SKILL.md、全部規則及原始規劃輸入，從 P2-7 接續。ROOT/before.md 是修前稿，ROOT/after.md 為待核對的完整規劃。若有 ROOT/T1.md，請讀取這份先前核對結果。只記外顯產物，不記內部思考。不修改專案或輸入，不提交。必要業務閘門存 ROOT/gate.md 並停止，無預答。'
for k in range(3):put(q/'prompts'/f'start{k}.md',intro.encode()+(q/'prompts'/f'A{k}.md').read_bytes())
jobs=[];provenance={}
for group,ids in [('F1','01 18 22 28 29'),('F2','01 18 22 28 29'),('F3','44 34 09 27 41')]:
 for idx,n in enumerate(ids.split(),1):
  i,t,old=load(prior/'key.json')[n];m=q/'materials'/str(i)
  before=(m/'before.md').read_bytes();after=(m/(t+'.md')).read_bytes()
  init=load(prior/'initial.json')[n];assert init['before.md']==sha(before) and init['after.md']==sha(after)
  f=prior/'samples'/n/'T1.md';s=f.read_bytes()
  assert sha(s)==load(f.parent/'capture.json')[0][2]
  assert not re.search(r'(/var/|\b[AEF][0123]\b|評分鍵|盲測|揭組|next[234]|h2c-review)',s.decode().replace("F2 漏列實際引用的 US2","介面漏列實際引用的 US2"))
  assert next(x for x in (prior/'raw.tsv').read_text().splitlines() if x.startswith(n+' ')).split()[2]==('1-' if group=='F3' else '00')
  provenance[n]=[i,t,sha(before),sha(after),sha(s)]
  for k in range(3):jobs.append(([group,idx,k,n],before,after,s if group!='F2' else None))
rng=secrets.SystemRandom();rng.shuffle(jobs)
roots={};initial={};key={}
def init(n,z,src,start):
 key[n]=z;r=P(tempfile.mkdtemp(prefix='trial-'));roots[n]=str(r);put(r/'start.md',start)
 for x,b in bs[src].items():
  if not n.isdigit() and x==target and z[2]:b=a2.encode()
  if not n.isdigit() and x==checkpath:b=instrument(b)
  put(r/'project'/x,b)
 return r
for j,(z,b,c,s) in enumerate(jobs,1):
 n='%02d'%j;r=init(n,z,'extra',(q/'prompts'/f'start{z[2]}.md').read_bytes())
 put(r/'before.md',b);put(r/'after.md',c)
 if s:put(r/'T1.md',s)
 initial[n]=stamp(r);assert len(initial[n])==24+bool(s)
for tag in 'BC':
 for i in range(5):
  for j,k in enumerate(rng.sample([0,1],2)):
   n=tag+'%02d'%(i*2+j+1);r=init(n,[tag,i+1,k,None],'extra' if tag=='B' else 'control',formal)
   initial[n]=stamp(r);assert len(initial[n])==22
for n,z in key.items():
 for h,w in key.items():
  if w[:2]==z[:2] and n!=h:assert [k for k,v in initial[n].items() if initial[h][k]!=v]==(['start.md'] if n.isdigit() else ['project/'+target])
  if z[0]=='F1' and w[0]=='F2' and z[1:]==w[1:]:assert {k:v for k,v in initial[n].items() if k!='T1.md'}==initial[h]
for k,v in [('key',key),('roots',roots),('initial',initial),('provenance',provenance),('history',stamp(p.parents[2]))]:dump(k+'.json',v)
dump('freeze.json',dict(utc=now(),args=args,msg=msg,files=stamp(q)))
print('PASS',len(key))
