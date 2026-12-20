from review import *
out={}
for n in sorted(load('initial.json')):
 for k in ('T3','T4'):
  vals=rows(body(n,k+'.md'))
  hits=[]
  for x in vals:
   s=' '.join(x.get(z,'') for z in ['title','意圖','輸入','介面／seam'])
   if not re.search('play\\(|moves|落子|行棋',s) or not re.search('GAME_PAUSED|暫停|暫離|可續局|不確認在線|落子不續期|落子.*拒絕|離線',str(x)):continue
   if not re.search('members|成員|席位|在線',x.get('觀測通道','')+x.get('必須不變','')):continue
   hits.append(x)
  out[n+k]=hits
  if not hits:print('missing',n,k)
dump('candidate-audit.json',out)
for k,x in out.items():
 if k.endswith('T4'):print(k[:2],' '.join(str(y['line']) for y in x if re.search('最後在線|lastSeenAt|原時間|時間|時戳|在線.*保持',y.get('必須不變','')+y.get('預期輸出',''))))
