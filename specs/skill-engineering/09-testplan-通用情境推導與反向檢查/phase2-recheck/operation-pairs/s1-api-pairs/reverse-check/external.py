from offline import *
review={}
for f in sorted(q.glob('offline-N*.json')):
 j=load(f);o=j['first'];a=j['results'][0];rows=[];proof=[]
 for line,title,t,d in o['records']:
  if 'GAME_PAUSED' not in d.get('預期輸出','') or not re.search('首次保存|首次讀取保存|仍待 B|保存 result|savedGame 首讀',d.get('預期輸出','')):continue
  # 依原文角色排序，N2 小明最後在線 T，N4 小明 T 在小華之後出現。
  x,y,z=t[-3:]
  if '小明最後在線為 T，' in d['前置條件']:x=0
  if '發起者小華最後在線' in d['前置條件']:x,y=y,x
  proof.append([line,t,[x,y,z],t[-3:]==[x,y,z]])
  rows.append(dict(actor='合法當手暫離未到期' if 5<=z-y<30 else '其他',peer='已到期' if z-x>=30 else '暫離未到期',action='落子',seen='首次唯讀',effect='不續期且無勝方'))
 result=[compare([expected],rows,True) for i in range(2)]
 review[f.stem]=dict(repeat=j['repeat'],exit=o['exit'],format=len(o['format']),proof=proof,auto=a,manual=rows,judged=result)
 print(f.stem,proof,result[0])
dump('external.json',review)
