from review import *
from offline import run
from collections import Counter,defaultdict
import statistics
s=[l.split() for l in (q/'raw.tsv').read_text().splitlines()[1:]]
assert len(s)==len(set(z[0] for z in s))==45
for n,t,*_ in s:assert source(n)[1]==t
dump('lock.json',dict(utc=now(),files=stamp(q)))
g=defaultdict(dict);counts=load('integrity.json');key=load('key.json')
for n,t,f,h,r,u,v,w,*rest in s:
 i,typ,k=key[n];assert t==typ
 assert sha((q/'prompts'/(k+'.md')).read_bytes())==load('samples/'+n+'/T1.release.json')[-1]
 g[k+t][i]=[n,f,h,r,u,v,w]
dump('reveal.json',dict(utc=now(),groups=g))
for k,ls in sorted(g.items()):
 a=[ls[i] for i in range(1,6)]
 print(k,' '.join(n+':'+f+'/'+h+'/'+r+u for n,f,h,r,u,v,w in a))
for k in ['A0','A1','A2']:
 a=[counts[n] for n in key if key[n][2]==k];print(k,sum(z['tokens'] for z in a),statistics.median(z['seconds'] for z in a),[sum(z['cases'][i] for z in a) for i in [0,1]])
