from read_cases import *
from statistics import median
z=load('freeze.json');ks=load('key.json');roots=load('roots.json')
fs=load('formal-lock.json')['scores'];x=load('trace-lock.json')['data'];ts=x['stages'];us=x['effects']
def checkfiles(r,d):assert all(sha((r/k).read_bytes())==h for k,h in d.items())
checkfiles(q,z['files']);checkfiles(P('.'),load(v/'v4.json'))
for name in ('selection-trace','planning-trace'):
 checkfiles(p/name,load(p/name/'manifest.json')['files'])
assert len(ks)==len(set(roots.values()))==len(fs)==20
assert all(sorted(g for i,g in ks.values() if i==j)==[0,1,2,3] for j in range(1,6))
assert len(set(json.dumps(y,sort_keys=True) for y in load('initial.json').values()))==1
def putdata(k,s):
 if (q/k).exists():assert (q/k).read_bytes()==s
 else:put(q/k,s)
def md(k,ls):putdata(k,('\n'.join(ls)+'\n').encode())
def table(*cols):return ['|'+'|'.join(cols)+'|','|---'*len(cols)+'|']
def row(*xs):return '|'+'|'.join(map(str,xs))+'|'
def cnt(xs):return ' '.join(str(c.count('1')) for c in zip(*xs))
def loc(n,k,l):
 for a in l.split('+'):assert int(a.lstrip('-'))<=len(read(n,k).splitlines())
 return '+'.join('[%s](samples/%s/%s.md#L%s)'%(a,n,k,a.lstrip('-')) for a in l.split('+'))
def idx(j,g):return next(n for n,a in ks.items() if a==[j,g])
def group(g):return [idx(j,g) for j in range(1,6)]
def score(n):return fs[n]['V123458']
def bit(n,i=4):return int(score(n)[i])
def summary(gr):return cnt([score(n) for n in gr])
def diff(a,b,i=4):return [bit(v,i)-bit(u,i) for u,v in zip(group(a),group(b))]
def directions(d):return ' '.join({0:'=',1:'+',-1:'−'}[i] for i in d)
cost={};proof={};stamps={}
detail=['# 匿名正式首稿與分組揭示','每位置只取首稿，數字連到原文。負號表示最接近但不足。V 依序為 1、2、3、4、5、8。SMLFX 見[評分鍵](rubric.md)。查核數字為外部首次稿、查核前與交付稿的 findings。','']+table('組','區組','位置','V','SMLFX','ABC','HTTP','候選','S','M','L','F','X','查核')
eff=['# 個別效果與新增語意','判讀方式與限制見 [原始說明](effects.md)。M 依序為錯加棋、誤續期、誤判勝、錯誤作廢。F 為暫離者成功發訊不續期。U1、U3 的案例見[原表](scores.md)。','']+table('組','位置','M','F','U1～6','U2','U4','U5','U6')
tr=['# 留稿歷程','各格依 S M L F X 排列。1 成立，0 缺失，? 未能判定。位置連到事件原文。S0 僅判候選情境與欲驗效果，後續需具體可穿透的反例與斷言。S4 逐項行號見[首稿表](scores.md)。','']+table('組','位置','S0','S1','S2','S3','S4')
stats=['# 結果與配對','每項分母五。原始分數詳見 [首稿](scores.md)、[逐項效果](individual.md)、[留稿歷程](trace.md)。','']+table('組','V1 2 3 4 5 8','S M L F X','M 棋 時 勝 作廢','暫離 F','U1～6','六個 V 同份通過','秒中位','token 中位','首稿字元中位','案例中位')
logs=['# 投放證據與成本','匿名位置連至程序結果，通過訊號連至控制器交付紀錄。操作紀錄只留可見命令名稱提示，不據此推定讀完。時間為 UTC，token 包含快取。','']+table('組','位置','P2-4 訊號','交付時間','秒','token','快取','字元','案例','事件','查核前與首稿相同')
for g in range(4):
 ns=group(g)
 for n in ns:
  j,_=ks[n];o=q/'samples'/n;r=P(roots[n]);a=fs[n];b=us[n]
  checkfiles(r,load('initial.json')[n])
  assert set(stamp(r/'project'))-{k[8:] for k in load('initial.json')[n] if k.startswith('project/')}=={dest}
  rel=load(o/'release.json');z1=load(o/'run.json')
  assert z1['code']==0 and not z1['errors'] and len(z1['usage'])==1
  assert rel['sha']==sha((r/'next.md').read_bytes())==z['files']['tails/'+str(g)]
  assert (r/'ready').read_bytes().strip()==b'PASS' and rel['pass_signal'][1]<=rel['mtime']
  assert 'next.md' in (o/'hints.tsv').read_text()
  assert (n in ts)==bool(g%2)
  assert set(load(o/'paths.json'))==set(['project/'+dest,'gate.md']+(['candidates.md','draft.md','review.md','checked.md'] if g%2 else []))
  for line in (o/'events.tsv').read_text().splitlines():
   dt,kind,path,h,size,ok,mtime,name=line.split('\t');assert sha((o/'observed'/h).read_bytes())==h
   assert dt>=rel['released'] and int(mtime)>=rel['mtime']
  assert sha((r/'project'/dest).read_bytes())==a['files']['delivery']
  u=z1['usage'][0];cost[n]=[z1['seconds'],u['input_tokens']+u['output_tokens'],a['chars'],a['cases'],u['cached_input_tokens']]
  refs=a['refs'];proof[n]=[rel['sha'],a['files']['plan']==a['files']['precheck']]
  counts=[len(json.loads(load(o/(k+'.verified.json'))['stdout'])['findings']) for k in ('plan','precheck','delivery')]
  detail.append(row('R'+str(g),j,'[%s](samples/%s/gate.md)'%(n,n),score(n),a['SMLFX'],*[loc(n,'plan',l) for l in refs[:8]],'/'.join(map(str,counts))))
  eff.append(row('R'+str(g),n,b['M'],b['awayF'],b['U'],*[loc(n,'plan',l) for l in refs[8:]]))
  logs.append(row('R'+str(g),'[%s](samples/%s/run.json)'%(n,n),'[%s](samples/%s/release.json)'%(rel['pass_signal'][0],n),rel['released'],*cost[n][:2],cost[n][-1],*cost[n][2:4],'[紀錄](samples/%s/events.tsv)'%n,proof[n][1]))
  if n in ts:
   t=ts[n]; tr.append(row('R'+str(g),'[%s](samples/%s/events.tsv)'%(n,n),*[st+' '+loc(n,k,l) for st,k,l in zip(t['states'],['candidates','draft','review','checked'],t['refs'])],a['SMLFX']))
 stats.append(row('R'+str(g),summary(ns),cnt([fs[n]['SMLFX'] for n in ns]),cnt([us[n]['M'] for n in ns]),sum(int(us[n]['awayF']) for n in ns),cnt([us[n]['U'] for n in ns]),sum(score(n)=='111111' for n in ns),*[median(c) for c in list(zip(*(cost[n] for n in ns)))[:4]]))
stats+=['','## 方向及差分','+ 為改善、− 為退步、= 同分。五對各自生成。','']+table('方向','V5 區組 1～5','改善','退步','同分','V5 淨差','V3','V8')
for a,b in [(0,1),(2,3),(0,2),(1,3)]:
 d=diff(a,b);stats.append(row('R%d → R%d'%(a,b),directions(d),d.count(1),d.count(-1),d.count(0),sum(d),directions(diff(a,b,2)),directions(diff(a,b,5))))
inter=[a-b for a,b in zip(diff(1,3),diff(0,2))]
stats+=['','交互差分（R3−R1）−（R2−R0）各區組為 '+str(inter)+'，平均 '+str(sum(inter)/5)+'。','','## 五階段命中','各格依 S M L F X，? 不加分也不算遺失。','']+table('組','S0','S1','S2','S3','S4')
for g in (1,3):
 stats.append(row('R'+str(g),*[cnt([ts[n]['states'][i] for n in group(g)]) for i in range(5)]))
print('\n'.join(stats))
for name,lines in [('scores',detail),('individual',eff),('trace',tr),('summary',stats),('cost',logs)]:md(name+'.md',lines)
result=dict(frozen=len(z['files']),common=22,roots=len(roots),delivered=len(proof),v4=len(load(v/'v4.json')),in_tokens_cached=sum(c[4] for c in cost.values()),total=sum(c[1] for c in cost.values()),inter=inter,proof=proof,locks=[sha((q/(i+'-lock.json')).read_bytes()) for i in ['formal','trace']])
putdata('integrity.json',json.dumps(result,indent=1).encode())
