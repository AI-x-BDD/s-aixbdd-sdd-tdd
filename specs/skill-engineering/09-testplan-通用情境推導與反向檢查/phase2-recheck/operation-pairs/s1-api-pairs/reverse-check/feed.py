from lab import *
from relation import extract
values={};inventory={}
for i,num in enumerate([34,24,32,34,42]):
 n='N'+str(i+1);s=q/'samples'/n
 a=(s/'draft.md').read_text();rows=extract(a);inventory[n]=rows
 token='BE-%02d'%num
 start=a.index('#### '+token+' ');end=a.index('#### ',start+5)
 block=a[start:end]
 assert 'GAME_PAUSED' in block and 'turnNumber' in block
 u,v=('A 最後同步 T0，','A 最後同步 T0+1 秒，') if i==2 else ('+30 ','+29 ')
 assert block.count(u)==1
 wrong=a[:start]+block.replace(u,v)+a[end:]
 lost=a[:start]+a[end:]
 assert all(l.startswith('|') for l in lost.splitlines() if token in l)
 lost=lost.replace(token+'、','').replace('、'+token,'')
 assert token not in lost
 lost=re.sub(r'BE-(\d\d)',lambda m:'BE-%02d'%(int(m[1])-(int(m[1])>num)),lost)
 if i==1:lost=re.sub(r'0000000000(6[5-9]|70)\b',lambda m:'0000000000'+str(int(m[1])-1),lost)
 for k,b in [('ok',a),('lost',lost),('wrong',wrong)]:
  ids=re.findall('^#### BE-(\\d+)',b,re.M)
  assert list(map(int,ids))==list(range(1,len(ids)+1))
  assert len(extract(b))==len(rows)-(k=='lost')
  values[i,k]=b.encode()
  put(q/'materials'/n/(k+'.md'),b.encode())
  if k!='ok':put(q/'materials'/n/(k+'.diff'),''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),n,k,n=0)).encode())
dump('inventory.json',inventory)
feeds={}
for n,(k,i,t) in load('key.json').items():
 if t:
  put(q/'feeds'/n,values[i,t]);feeds[n]=sha(values[i,t])
assert len(feeds)==30 and len(set(feeds.values()))==15
dump('feed.json',feeds);dump('feed-lock.json',dict(utc=now(),hashes=stamp(q)))
