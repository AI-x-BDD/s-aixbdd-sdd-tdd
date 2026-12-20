from read_cases import *
import statistics
key=load('key.json');fs=load('formal-lock.json')['scores'];ts=load('trace-lock.json')['scores']
assert len(key)==len(fs)==len(set(load('roots.json').values()))==20
assert all(sorted(g for b,g in key.values() if b==j)==[0,1,2,3] for j in range(1,6))
assert all(sha((q/k).read_bytes())==h for k,h in load('freeze.json')['files'].items())
assert all(sha(P(k).read_bytes())==h for k,h in load(v/'v4.json').items())
def save(k,b):
 if (q/k).exists():assert (q/k).read_bytes()==b
 else:put(q/k,b)
def report(k,lines):save(k,('\n'.join(lines)+'\n').encode())
def link(n,k,l):return '、'.join('[%s](samples/%s/%s.md#L%s)'%(x,n,k,x.lstrip('-')) for x in l.split('+'))
def cnt(vals):return ' '.join(str(c.count('1')) for c in zip(*vals))
def idx(j,g):return next(n for n,a in key.items() if a==[j,g])
def ids(g):return [idx(j,g) for j in range(1,6)]
def score(n):return fs[n]['V123458']
def planned(n):return 'plan' in fs[n]['files']
def matrix(n):return ts[n]['states'] if n in ts else ['-----']*5
def has(n):return int(score(n)[4])
summary=['# 正式首稿及分組','每格分母五。V 欄依序為 1、2、3、4、5、8。效果依序為同步、拒落、離房、發訊、狀態差異。無稿不算 V3～5、V8 命中。時間與 token 中位數取有稿者，含提前停止者的原值見下表。','','|組|有稿|V1 2 3 4 5 8|S M L F X|秒|token 含快取|首稿字元|案例|','|---|---|---|---|---|---|---|---|']
detail=['','## 匿名位置','案號連至閘門。其餘欄連至首稿。同角色 HTTP 另列。負號為最接近但不成立的案例。檢查為首稿、查核前及交付的 findings 數量，缺件為 –。','','|組|區組|案號|V|效果|ABC|HTTP|候選|S|M|L|F|X|檢查|秒|token|首稿字元|案例|','|---'*18+'|']
trace=['# 首次規劃歷程','','各碼依序為 S、M、L、F、X。1 有證據，0 缺失，? 不足判定，– 未取得。S0 看情境與效果，後續需可執行的前提與有效斷言。各階段連結指向支持或最接近的原文，S4 詳見 [首稿表](scores.md)。','','|組|位置|S0 候選|S1 首次規劃|S2 反查|S3 核對|S4 首稿|','|---'*7+'|']
costs={};total=0;cached=0
for g in range(4):
 for n in ids(g):
  o=q/'samples'/n;r=P(load('roots.json')[n]);u=load(o/'run.json');assert u['code']==0 and not u['errors']
  z=load('initial.json')[n]
  assert all(sha((r/k).read_bytes())==h for k,h in z.items())
  assert set(k for k in stamp(r) if k.startswith('project/'))-set(z)==({'project/'+dest} if planned(n) else set())
  assert not (o/'outside').exists()
  f=fs[n];assert all(sha((o/(k+'.md')).read_bytes())==h for k,h in f['files'].items())
  assert (n in ts)==(g%2==1)
  for line in (o/'events.tsv').read_text().splitlines():
   h=line.split('\t')[3];assert sha((o/'observed'/h).read_bytes())==h
  a=u['usage'][0];tokens=a['input_tokens']+a['output_tokens'];total+=tokens;cached+=a['cached_input_tokens']
  s=read(n,'plan');costs[n]=[round(u['seconds'],1),tokens,len(s),len(list(rows(s)))]
  counts=[]
  for k in ['plan','precheck','delivery']:
   if k not in f['files']:counts.append('–');continue
   j=load(o/(k+'.verified.json'));assert j['exit']==0 and j['sha']==f['files'][k]
   counts.append(str(len(json.loads(j['stdout'])['findings'])))
  refs=[link(n,'plan',l) for l in f['lines']] if s else [f['lines'][0]]+['–']*7
  detail.append('|G%d|%d|[%s](samples/%s/gate.md)|%s|%s|%s|%s|%s|'%(g,key[n][0],n,n,score(n),f['SMLFX'],'|'.join(refs),'/'.join(counts),'|'.join(map(str,costs[n]))))
  if g%2:
   x=ts[n];tr=[state+' '+link(n,k,l) for state,k,l in zip(x['states'],['candidates','draft','review','checked'],x['refs'])]
   trace.append('|G%d|%s|%s|%s|'%(g,n,'|'.join(tr),x['states'][4]))
 group=ids(g);done=[n for n in group if planned(n)]
 summary.append('|G%d|%d|%s|%s|%s|'%(g,len(done),cnt([score(n) for n in group]),cnt([fs[n]['SMLFX'] for n in group]),'|'.join(str(statistics.median(c)) for c in zip(*(costs[n] for n in done)))))
 if g%2:
  for j in range(5):print(g,j,cnt([matrix(n)[j] for n in group]))
summary+=['','## V5 各區組方向','同區組不同對話，非同一份初稿。+ 改善、− 退步、= 同分、– 未共同交稿。','','|比較|共同有稿|改善|退步|同分|五對方向|','|---'*6+'|']
for g,h in [(0,1),(2,3),(0,2),(1,3)]:
 seq=['–' if not(planned(a) and planned(b)) else {0:'=',1:'+',-1:'−'}[has(b)-has(a)] for a,b in zip(ids(g),ids(h))]
 summary.append('|G%d → G%d|%d|%d|%d|%d|%s|'%(g,h,5-seq.count('–'),seq.count('+'),seq.count('−'),seq.count('='),' '.join(seq)))
print('\n'.join(summary));print(total,cached)
report('scores.md',summary+detail);report('trace.md',trace)
save('integrity.json',json.dumps(dict(roots=20,inputs_per_root=22,original_v4=305,complete=15,gates=5,trace=10,usage=total,cached=cached,freeze=sha((q/'freeze.json').read_bytes()),locks=[sha((q/(k+'-lock.json')).read_bytes()) for k in ['formal','trace']]),indent=1).encode())
