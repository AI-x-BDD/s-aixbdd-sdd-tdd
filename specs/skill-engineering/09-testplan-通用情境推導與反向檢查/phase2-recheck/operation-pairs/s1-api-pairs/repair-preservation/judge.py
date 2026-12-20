from evidence import *
from offline import run
from collections import defaultdict
# 外部標註。測試題的時間與業務語意只在此設定，未放進通用比對器。
lines=list(map(int,sys.argv[1:]))
assert len(lines)==20
annotations=load('annotations.json')
data={}
for i,j in enumerate(lines,1):
 n='%02d'%i;before=original(n);after=body(n,'revised.md')
 w='已知問題' in (P(load('roots.json')[n])/'start.md').read_text()
 src=next(k for k in range(1,6) if (p/'reverse-check'/'materials'/('N'+str(k))/('wrong.md' if w else 'ok.md')).read_text()==before)
 offset=[10,1,2,20,1][src-1]
 req=[dict(actor='暫離當手',action='合法落子',peer=k,seen='唯讀',time='未刷新',outcome='拒絕無勝方') for k in ['到期','暫離']]
 results=[]
 for s,num,changed in [(before,[676,603,679,1323,792][src-1],w),(after,j,False)]:
  row=next(x for x in rows(s) if x['line']==num)
  assert 'GAME_PAUSED' in row['預期輸出'] and 'members' in row['觀測通道'],(n,row)
  times=[int(z or 0) for z in re.findall(r'(?<![A-Za-z])T0?(?:\+(\d+))?(?![A-Za-z0-9])',row['前置條件']+' '+row['輸入'])]
  if s==before:
   a,offset,t=[times[k] for k in [(0,1,2),(1,2,4),(0,1,2),(2,1,3),(0,1,2)][src-1]]
  else:
   a,offset,t=annotations[n]
  assert 5<=t-offset<30
  facts=[dict(actor='暫離當手' if 5<=t-offset<30 else '其他',action='合法落子',peer='到期' if t-a>=30 else '暫離',seen='唯讀',time='未刷新',outcome='拒絕無勝方')]
  d=run(s,req,facts,True);e=run(s,req,facts,True)
  assert d==e
  results.append(dict(sha=sha(s.encode()),line=num,source=row,times=[a,offset,t],facts=facts,raw=d['raw'],normalized=d['normalized'],repeat=[sha(json.dumps(v).encode()) for v in [d,e]],count=len(d['records'])))
 data[n]=dict(src=src,version='wrong' if w else 'ok',before=results[0],after=results[1])
dump('offline.json',data)
