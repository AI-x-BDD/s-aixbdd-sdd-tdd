from lab import *
a=load('offline.json');s=(q/'score.tsv').read_text().splitlines()[1:]
assert len(s)==len(a)==20 and set(l.split()[0] for l in s)==set(a)
for l in s:
 n,t,*v=l.split()
 assert a[n]['version']==t and a[n]['after']['line']==int(v[6])
 assert a[n]['before']['normalized']==(['缺口','符合'] if t=='wrong' else ['符合','缺口'])
 assert a[n]['after']['normalized']==['符合','缺口']
dump('lock.json',dict(utc=now(),files=stamp(q)))
g={}
for l in s:
 n,t,*v=l.split();i,m,k=load('key.json')[n];assert m==t
 g.setdefault(k+'-'+m,{})[i]=n
for k,v in sorted(g.items()):print(k,sorted(v.items()))
dump('reveal.json',dict(utc=now(),groups=g))
