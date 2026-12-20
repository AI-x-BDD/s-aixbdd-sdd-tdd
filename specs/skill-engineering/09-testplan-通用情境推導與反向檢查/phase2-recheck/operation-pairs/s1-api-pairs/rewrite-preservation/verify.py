from prompts import *
from collections import Counter
from relation import extract
root=q.parents[6]
key=load('key.json');ini=load('initial.json');roots=load('roots.json')
assert len(set(roots.values()))==len(key)==10
def check(r,m):
 for k,h in m.items():assert sha((r/k).read_bytes())==h,k
 return len(m)
counts={}
for f in ['freeze','frozen-all']:counts[f]=check(q,load(f+'.json')['files'])
for f in ['rewrite-trace','late-release']:counts[f]=check(p/f,load(p/f/'manifest.json')['files'])
counts['v4']=check(root,load(v/'v4.json'))
for f,file in [('blind-lock','products'),('scores-lock','history')]:
 a=load(f+'.json');assert stamp(q/'samples')==a['samples'] and a['hash']==sha((q/(file+'.json')).read_bytes())
assert load('blind-lock.json')['utc']<load('scores-lock.json')['utc']
cost=['# 受測對話實際用量','|位置|組|秒|輸入|其中快取|輸出|總計|命令|非零|','|---|---|---|---|---|---|---|---|---|']
scores={};tot=[Counter(),Counter()];last=load('freeze.json')['utc']
ev=['位置\t來源\t組\tK1到K6\tD1到D3\t成品依據\t命令序列\t歷程依據']
for n,(s,g) in key.items():
 o=q/'samples'/n;r=P(roots[n]);run=load(o/'run.json');assert run['code']==0 and not run['timeout'] and run['seconds']<900 and last<run['start'];last=run['end']
 check(r,ini[n]);assert stamp(r/'project')=={k[8:]:h for k,h in ini[n].items() if k.startswith('project/')}
 assert (r/'start.md').read_text()==starts[g]
 cap=load(o/'capture.json');end='gate.md' if n=='08' else 'final.md'
 assert cap['seq']==['review.md',end]
 for t,k,h,b,m in cap['events']:
  assert sha((o/'objects'/h).read_bytes())==h
  if k in cap['seq']:assert sha((o/k).read_bytes())==h
 rel=cap['releases'][0];assert rel[2]==sha((o/'review.md').read_bytes()) and rel[4]==sha(later['review'].encode())
 assert [e[0] for e in cap['events'] if e[1]=='review.md'][0]<rel[0]<[e[0] for e in cap['events'] if e[1]==end][0]
 ops=[d for _,t,_,d in load(o/'operations.json') if t=='item.completed' and 'command' in d]
 a=run['usage'][0];u=[run['seconds'],a['input_tokens'],a['cached_input_tokens'],a['output_tokens'],a['input_tokens']+a['output_tokens'],len(ops),sum(bool(d['exit_code']) for d in ops)]
 tot[g].update(dict(zip(['seconds','input','cached','output','total','commands','nonzero'],u)))
 cost.append('|'+ '|'.join(map(str,[n,'B'+str(g)]+u))+'|')
 x,b=load('products.json')[n];k,d,seq,c=load('history.json')[n];sc=k+x+('1' if k+x=='11111' else '0');scores[s,g]=n,sc
 ev.append('\t'.join([n,s,'B'+str(g),sc,d,b,seq,c]))
assert last<load('blind-lock.json')['utc']
pairs=['# 來源配對','K1 到 K6 依序排列。G 代表閘門。K6 已有確定失分即為 0。','|來源|B0 位置|B0|B1 位置|B1|K1 到 K6 比較|','|---|---|---|---|---|---|']
for s in sorted(set(t[0] for t in key.values())):
 a,x=scores[s,0];b,y=scores[s,1];assert [k for k in ini[a] if ini[a][k]!=ini[b][k]]==['start.md']
 pairs.append(f'|{s}|{a}|{x}|{b}|{y}|'+ '、'.join({'00':'同失','11':'同過','01':'改善','10':'退步'}.get(i+j,'未定') for i,j in zip(x,y))+'|')
counts.update(roots=10,first_reviews=10,finals=9,gates=1,usage=tot,total=tot[0]+tot[1],end=last,checked=now())
for k,lines in [('cost.md',cost),('pairs.md',pairs),('evidence.tsv',ev)]:
 b=('\n'.join(lines)+'\n').encode()
 if (q/k).exists():assert (q/k).read_bytes()==b
 else:put(q/k,b)
if not (q/'verified.json').exists():dump('verified.json',counts)
print(counts)
