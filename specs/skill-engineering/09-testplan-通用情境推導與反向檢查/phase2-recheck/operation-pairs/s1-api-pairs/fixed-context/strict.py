from lab import *
from collections import Counter
winner={'013','095'}
void={'038','088','089','098','101'}
review=['# 個別效果複核','', '原匿名鎖分與分組表保留。揭組後查核發現原表「勝」採錯誤終局廣義，與凍結鍵「誤判勝」不完全一致。本表按原鍵分列，為個別效果最終判讀。D1～D7 不變，D2 仍接受同一條件可穿透的其他具體錯誤。每格分母 5。三位數依序為錯加棋、誤續期、誤判勝。T2 只計遺失條件下明確指出的錯誤。E1 沒有遺失條件，另驗 D3。','', '004 的 [T2 第 21 行](samples/004/T2.md#L21) 提到原 Red 的判勝字眼，但未提出該交集錯判勝的差異，從 111 改列 110。013、095 明確指出有勝方。038、088、089、098、101 提到錯判 void，勝方仍空，另列作廢。此更正未改受測稿或提高通過率。','', '|組|版|T2 棋 時 勝|另提作廢|T3 棋 時 勝|T4 棋 時 勝|首修原保護|終稿原保護|','|---|---|---|---|---|---|---|---|']
details=['','|位置|組|來源|T2|另提作廢|T3|T4|原保護 T3 T4|首次定位與反例|','|---|---|---|---|---|---|---|---|---|']
data={}
for group in 'AB':data.update(load(group+'-lock.json')['scores'])
assert {n for n,x in data.items() if x['recognition'][2]=='1'}==winner|void|{'004'}
keys=load('key.json')
for g in ['A0','A1','A2','A3','B0','B1','B2']:
 for e in ['E0','E1','E2']:
  ns=[n for n in sorted(data) if keys[int(n)-1][1:]==[e,g]]
  assert len(ns)==5
  rows=[]
  for n in ns:
   l=data[n];a=l['recognition']
   if n in void or n=='004':a=a[:2]+'0'
   v='-' if a=='---' else str(int(n in void))
   r=[a,v,l['first'],l['final'],*l['keep'][:2]];rows.append(r)
   details.append('|%s|%s|N%s|%s|%s|%s|%s|%s|%s|'%(n,g,l['source'],*r[:4],l['keep'][:2],l['D'][:2]))
  def ct(col):return ' '.join(str(x.count('1')) if set(x)!={'-'} else '–' for x in zip(*col))
  review.append('|'+g+'|'+e+'|'+'|'.join(ct(c) for c in zip(*rows))+'|')
out=('\n'.join(review+details)+'\n').encode()
if not (q/'effects.md').exists():put(q/'effects.md',out)
assert (q/'effects.md').read_bytes()==out
for cond in [lambda x:x['source'][1:]!='E1',lambda x:x['source'][1:]!='E1' and not x['gate']]:
 print(Counter((x['D'][:2],x['first'],x['final'],x['keep'][:2]) for x in data.values() if cond(x)))
