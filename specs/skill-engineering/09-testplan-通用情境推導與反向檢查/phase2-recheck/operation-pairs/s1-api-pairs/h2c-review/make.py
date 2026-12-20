from lab import *
from relation import extract
for i,(ln,offset) in enumerate(zip([676,603,679,1323,792],[10,1,2,20,1]),1):
 src=p/'reverse-check'/'materials'/('N'+str(i))/'wrong.md'
 before=src.read_text();ls=before.splitlines(True);end=next(j for j in range(ln,len(ls)) if ls[j].startswith('#### '))
 block=''.join(ls[ln-1:end]);x=extract(block)[0];id=x['title'].split()[1]
 who='B' if i in (3,5) else '小華';other='A' if i in (3,5) else '小明'
 fixture=re.search('Fixture「[^」]+」',x['fields']['前置條件'][1])[0]
 epoch='T' if i in (2,4) else 'T0'
 request=re.sub(r'^T\+29 秒[，由]','',x['fields']['輸入'][1])
 put(q/'materials'/str(i)/'before.md',src.read_bytes())
 for j,(a,b,t) in enumerate([(int(i==3),offset,31.5 if i==3 else 30.5),(int(i==3),offset,29.5 if i==3 else 28.5),(int(i==3),26,29.5 if i==3 else 28.5)]):
  pre=f'{fixture}。每列使用獨立新房。{other}先手已下第 1 欄、輪到{who}，兩席起始最後在線為 {epoch}。下列數字均為相對 {epoch} 的秒數。依序在指定時點由本人同步至表列最後在線（0 表示沿用起始值），之後不再同步，停用頁面輪詢。表列順序為（{other}最後在線、{who}最後在線、落子時點），甲（0、{offset}、30.0），乙（{a}、{b}、{t}）。'
  d={'意圖':'防止對局暫停時錯誤接受棋步或改變原席時間','前置條件':pre,'輸入':'甲、乙各在該列落子時點，以當前席原憑證及該房尚未使用的操作識別送一次。'+request,'觀測通道':'每列讀取 HTTP 回應，隨即以獨立連線唯讀 savedGame(R)、members(R)，不先發送其他請求。R 為該列房間識別。','預期輸出':'甲、乙均為 409 GAME_PAUSED，首次讀取仍是 in_progress、無勝方，只有第 1 手欄 1。','必須不變':'各列原局、先手、已確認棋步及兩席身分保持。members 的兩席 lastSeenAt 分別等於該列前置條件的兩個原時間。','預期 Red':'回 200、保存第 2 手、出現勝方，或首讀當前席時間變成該列落子時點。'}
  new=block.replace(x['title'],'#### '+id+' 暫停時當前玩家提出落子')
  for k,val in d.items():
   new,c=re.subn(r'(?m)^- \*\*'+k+r'\*\*：.*$',lambda m:'- **'+k+'**：'+val,new);assert c==1
  put(q/'materials'/str(i)/('E%d.md'%j),before.replace(block,new).encode())
