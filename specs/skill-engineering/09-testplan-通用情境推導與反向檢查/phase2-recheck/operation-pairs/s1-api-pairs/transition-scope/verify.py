from score import *
from collections import Counter
z=load('freeze.json');key=load('key.json');ini=load('initial.json');roots=load('roots.json')
assert len(set(roots.values()))==len(key)==10
def verify(r,files):
 for k,h in files.items():assert sha((r/k).read_bytes())==h,k
 return len(files)
counts={'freeze':verify(q,z['files']),'v4':verify(q.parents[6],load(v/'v4.json'))}
for f in ['late-release','rewrite-trace','rewrite-preservation','decision-scope']:counts[f]=verify(p/f,load(p/f/'manifest.json')['files'])
for i in range(5):check(i)
locks=[load(k+'-lock.json')['utc'] for k in stages];assert locks==sorted(set(locks))
cost=['# 受測用量','','|位置|組|秒|輸入|快取|輸出|含快取總計|命令|非零編號|','|---|---|---|---|---|---|---|---|---|']
ev=['位置\t對\t組\t五階段代號\tE1–8\tM1–4\tV1–4\t首修\t終稿\t決定\t命令\t核對'];scores={};tot=[Counter(),Counter()];last=z['utc'];cases=[0,0];seqs={}
for n,(s,g) in key.items():
 o=ss/n;r=P(roots[n]);run=load(o/'run.json');assert last<run['start'];last=run['end']
 verify(r,ini[n]);assert stamp(r/'project')=={k[8:]:h for k,h in ini[n].items() if k.startswith('project/')}
 assert (r/'start.md').read_text()==starts[g]
 cap=load(o/'capture.json');seqs[n]=cap['seq'];times={}
 for t,k,h,b,m in cap['events']:
  assert sha((o/'objects'/h).read_bytes())==h
  if k in cap['seq'] and k not in times:
   times[k]=t;assert sha((o/k).read_bytes())==h
 for i,rel in enumerate(cap['releases']):
  assert rel[2]==sha((o/rel[1]).read_bytes()) and rel[4]==sha(later[rel[1][:-3]].encode())
  assert times[rel[1]]<rel[0]
  if len(cap['seq'])>i+1:assert rel[0]<times[cap['seq'][i+1]]
 for i,k in enumerate(['review','final','decision']):
  if (o/(k+'.md')).exists():
   d=q/'blind'/original(i,n)
   assert (d/(k+'.md')).read_text()==(o/(k+'.md')).read_text().replace(extra,'[遮蔽]')
   if i<2:cases[i]+=len(load(d/'audit.json')['rows'])
 ops=[d for _,t,_,d in load(o/'operations.json') if t=='item.completed' and 'command' in d]
 a=Counter()
 for x in run['usage']:a.update(x)
 err=[d['id'] for d in ops if d['exit_code']]
 u=[run['seconds'],a['input_tokens'],a['cached_input_tokens'],a['output_tokens'],a['input_tokens']+a['output_tokens'],len(ops),len(err)]
 tot[g].update(dict(zip(['seconds','input','cached','output','total','commands','nonzero'],u)))
 cost.append('|'+ '|'.join(map(str,[n,'D'+str(g)]+u[:-1]+[','.join(err) or '–']))+'|')
 sc,k=allscores(n);scores[s,g]=n,sc+k
 ev.append('\t'.join(map(str,[n,s,'D'+str(g),','.join(original(i,n) for i in range(5)),sc[:8],sc[8:],k]+[str(load(stage+'.json')[original(i,n)][1:]) for i,stage in enumerate(stages)])))
assert last<locks[0]
pairs=['# 固定來源 03，E7 為主要效果','','|區組|D0|E1–8 M1–4 V1–4|D1|E1–8 M1–4 V1–4|E7|','|---|---|---|---|---|---|']
for s in range(1,6):
 a,x=scores[s,0];b,y=scores[s,1];assert [k for k in ini[a] if ini[a][k]!=ini[b][k]]==['start.md']
 pairs.append(f'|{s}|{a}|{x[:8]} {x[8:12]} {x[12:]}|{b}|{y[:8]} {y[8:12]} {y[12:]}|'+{'00':'同失','11':'同過','01':'改善','10':'退步'}.get(x[6]+y[6],'未定')+'|')
pairs+=['','|指標|D0 成功／失敗／未知／無機會／G／M|D1 同左|','|---|---|---|']
for j,k in enumerate([c+str(i+1) for c,m in zip('EMV',[8,4,4]) for i in range(m)]):
 pairs.append('|'+k+'|'+'|'.join('/'.join(str(sum(scores[s,g][1][j]==x for s in range(1,6))) for x in '10?–GM') for g in range(2))+'|')
counts.update(roots=10,deliveries=seqs,cases=cases,usage=tot,total=tot[0]+tot[1],end=last,locks=locks,checked=now())
for k,lines in [('cost.md',cost),('pairs.md',pairs),('evidence.tsv',ev)]:
 b=('\n'.join(lines)+'\n').encode()
 if (q/k).exists():assert (q/k).read_bytes()==b
 else:put(q/k,b)
if not (q/'verified.json').exists():dump('verified.json',counts)
print(counts)
