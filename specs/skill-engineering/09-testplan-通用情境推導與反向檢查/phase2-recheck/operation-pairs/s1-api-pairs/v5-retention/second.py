from lab import *
x=load('one-reveal.json')['chosen']
assert x in (None,1,2,3)
key={};mapping={}
for group in (['full','control'] if x else ['short']):
 i=0
 for row in load(group+'.json'):
  for arm in row:
   i+=1;n=arm[0]+'%02d'%i
   j=int(arm[1]);v=x if (j>=2 or arm=='C1') else 0
   key[n]=['F%d%d'%(v,j%2 if arm[0]=='B' else 0),None];mapping[n]=arm
prepare(key,'two');dump('twoarms.json',mapping)
dump('second-lock.json',dict(utc=now(),hashes={k:sha((q/k).read_bytes()) for k in ['twoarms.json','twoinitial.json','twokey.json','tworoots.json','one-reveal.json']}))
print(' '.join(key))
