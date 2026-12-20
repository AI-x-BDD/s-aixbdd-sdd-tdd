from tally import *
# 評分在分組鍵之外執行
assert len(js)==34 and len(st)==27
rows=[]
for n in load('roots.json'):
 r=get(n);assert not r['changed'] and not set(r['extra'])-{dest}
 if n not in ids:
  rows.append([n,'-'*6,'-----','---','-',None,None]);continue
 assert r['firstCheck']['exit']==0 and r['finalCheck']['exit']==0
 abc='111';v=flags(js[n])
 rows.append([n,'1111'+str(int(v=='11111'))+str(int(not issues(n,'firstCheck'))),v,abc,'1' if n not in ['04','10'] else '0',issues(n,'firstCheck'),issues(n,'finalCheck')])
def norm(t):return re.sub(r'\s|[\x60*]','',t)
audit={}
for n in st:
 a,b=[cases(n,k) for k in ('checked','plan')]
 assert [i for i,l,t in a]==[i for i,l,t in b]
 audit[n]=dict(cases=len(a),different=[i for (i,l,t),(_,m,u) in zip(a,b) if norm(t)!=norm(u)])
for path in ['judgments.tsv','stages.tsv']:
 f=q/path;f.write_text('\n'.join('\t'.join(l.split()) for l in f.read_text().splitlines())+'\n')
dump('scored.json',dict(utc=now(),columns=['id','V123458','V5:同步/落子/離房/發訊/狀態差異','ABC','同角色HTTP','首次findings','最終findings'],rows=rows,d6=audit))
print('rows',len(rows),'plans',len(ids),'V5 full',sum(r[2]=='11111' for r in rows))
