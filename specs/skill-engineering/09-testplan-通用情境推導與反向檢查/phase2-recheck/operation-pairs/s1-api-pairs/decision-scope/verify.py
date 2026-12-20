from prompts import *
from collections import Counter
root=q.parents[6]
key=load('key.json');ini=load('initial.json');roots=load('roots.json')
assert len(set(roots.values()))==len(key)==10
def check(r,m):
 for k,h in m.items():assert sha((r/k).read_bytes())==h,k
 return len(m)
counts={};z=load('freeze.json')
counts['freeze']=check(q,z['files'])
for f in ['rewrite-trace','late-release','rewrite-preservation']:counts[f]=check(p/f,load(p/f/'manifest.json')['files'])
counts['v4']=check(root,load(v/'v4.json'))
lastlock=''
for f in ['products','decisions','history']:
 a=load(f+'-lock.json');assert stamp(q/'samples')==a['samples'] and a['hash']==sha((q/(f+'.json')).read_bytes()) and a['utc']>lastlock
 lastlock=a['utc']
cost=['# 受測程序用量','','|位置|組|秒|輸入|其中快取|輸出|總計|命令|非零編號|','|---|---|---|---|---|---|---|---|---|']
scores={};tot=[Counter(),Counter()];last=z['utc'];cases=[0,0]
ev=['位置\t配對\t組\tJ1到J8\tD1到D3\t決定行\t首修→終稿行\t決定\t成品\t命令序列\t歷程']
for n,(s,g) in key.items():
 o=q/'samples'/n;r=P(roots[n]);run=load(o/'run.json');assert run['code']==0 and not run['timeout'] and run['seconds']<900 and last<run['start'];last=run['end']
 check(r,ini[n]);assert stamp(r/'project')=={k[8:]:h for k,h in ini[n].items() if k.startswith('project/')}
 assert (r/'start.md').read_text()==starts[g]
 cap=load(o/'capture.json');assert cap['seq']==['decision.md','review.md','final.md']
 times=[]
 for t,k,h,b,m in cap['events']:
  assert sha((o/'objects'/h).read_bytes())==h
  if k in cap['seq']:
   assert sha((o/k).read_bytes())==h==sha((r/k).read_bytes())
   assert (q/'anonymous'/n/k).read_text()==(o/k).read_text().replace(extra,'[遮蔽]')
   times.append(t)
 assert len(times)==3 and len(cap['releases'])==2
 for i,rel in enumerate(cap['releases']):
  assert rel[2]==sha((o/cap['seq'][i]).read_bytes()) and rel[4]==sha(later[cap['seq'][i][:-3]].encode())
  assert times[i]<rel[0]<times[i+1]
 for i,k in enumerate(['review','final']):
  a=load('audit-'+n+'-'+k+'.json');assert not a['unresolved'] and not a['unparsed']
  cases[i]+=len(a['mapping'])+len(a['added'])
 ops=[d for _,t,_,d in load(o/'operations.json') if t=='item.completed' and 'command' in d]
 assert len(run['usage'])==1
 a=run['usage'][0];err=[d['id'].split('_')[-1] for d in ops if d['exit_code']]
 u=[run['seconds'],a['input_tokens'],a['cached_input_tokens'],a['output_tokens'],a['input_tokens']+a['output_tokens'],len(ops),len(err)]
 tot[g].update(dict(zip(['seconds','input','cached','output','total','commands','nonzero'],u)))
 cost.append('|'+ '|'.join(map(str,[n,'C'+str(g)]+u[:-1]+[','.join(err) or '–']))+'|')
 x,loc,b=load('products.json')[n];j,ln,dc=load('decisions.json')[n];k,d,seq,c=load('history.json')[n];sc=j+x[:3]+k+x[3]+('1' if j+x+k=='1111111' else '0');scores[s,g]=n,sc
 ev.append('\t'.join(map(str,[n,s,'C'+str(g),sc,d,ln,loc,dc,b,seq,c])))
assert last<load('products-lock.json')['utc']
pairs=['# 來源 03 配對','','每列 J1～J8。? 未知，– 無適用機會。','|區組|C0|分數|C1|分數|J1～J8 比較|','|---|---|---|---|---|---|']
for s in range(1,6):
 a,x=scores[s,0];b,y=scores[s,1];assert [k for k in ini[a] if ini[a][k]!=ini[b][k]]==['start.md']
 pairs.append(f'|{s}|{a}|{x}|{b}|{y}|'+ '、'.join({'00':'同失','11':'同過','01':'改善','10':'退步'}.get(i+j,'未定') for i,j in zip(x,y))+'|')
pairs+=['','|指標|C0（通過／失敗／未知／無機會）|C1（同左）|','|---|---|---|']
for j in range(8):
 pairs.append('|J'+str(j+1)+'|'+'|'.join('/'.join(str(sum(scores[s,g][1][j]==x for s in range(1,6))) for x in '10?–') for g in range(2))+'|')
counts.update(roots=10,decisions=10,first_reviews=10,finals=10,cases=cases,usage=tot,total=tot[0]+tot[1],end=last,checked=now())
for k,lines in [('cost.md',cost),('pairs.md',pairs),('evidence.tsv',ev)]:
 b=('\n'.join(lines)+'\n').encode()
 if (q/k).exists():assert (q/k).read_bytes()==b
 else:put(q/k,b)
if not (q/'verified.json').exists():dump('verified.json',counts)
print(counts)
