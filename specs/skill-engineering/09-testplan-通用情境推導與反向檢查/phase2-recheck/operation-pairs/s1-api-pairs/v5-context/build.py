from lab import *
import statistics
def link(n,k,i=None):
 s='samples/'+n+'/'+k+'.md'
 if i is not None:
  lines=(q/s).read_text().splitlines();assert 1<=abs(int(i))<=len(lines)
  s+='#L'+str(abs(int(i)))
 return '['+str(i or k)+']('+s+')'
def table(rows):return '\n'.join('|'+'|'.join(map(str,row))+'|' for row in rows)
def first():
 g=load('one-reveal.json')['groups']
 rows=[]
 for k,rs in sorted(g.items()):
  for n,*r in rs:
   rows.append([k,n,link(n,'selected',r[8]),link(n,'selected',r[9])]+[link(n,'draft',i) for i in r[:8]]+[r[-1]])
 a=load('adapter-lock.json')['inputs']
 m=[]
 for i,(s,ids) in enumerate(zip(['06','10','14','22','25'],[['C43','C47'],['C59','C65'],['C60','C60'],['C54','C59'],['C37','C42']])):
  vals=[g['A'+str(j)][i][0] for j in range(6)];assert vals[0]==s
  t=(q/'samples'/s/'candidates.md').read_text().splitlines()
  loc=[link(s,'candidates',next(j+1 for j,l in enumerate(t) if c+' ' in l))+' '+c for c in ids]
  m.append(vals+[a[s][3],a[s][-1]]+loc)
 out='''# 第一段同源配對與證據

[方案](protocol.md) · [原始清單及轉換鎖定](adapter-lock.json) · [匿名評分](one.tsv) · [鎖分](one-lock.json) · [揭組](one-reveal.json)

每列只有一份原始候選。A0 自行推導並續寫。A1 取相同原文，A2 只分行，A3 分行後遮預期，A4 取原文加核對。A5 只取 A1 的 selected.md。遮蔽以 Unicode 字元計，不等同 Token 等長。候選欄的數字連至原始檔案行號。

|A0|A1|A2|A3|A4|A5|情境數|遮蔽字元|落子候選|離房候選|
|---|---|---|---|---|---|---:|---:|---|---|
'''+table(m)+'''

選 M、選 L 連到選案的落子和離房去向。部分清單只寫範圍，不表示保留每一項具體交集。其餘數字連到初稿。負號指最接近但不足。V3 要求同一案例或同一資料組有正確角色、立即獨立唯讀已保存的終局和勝方、排除干擾者。V4 核對 HTTP 及公開入口、角色與效果限制，讀取對照段和案例共同判斷。V5 按同步續期 S、暫離者落子 M、離房 L、合法發訊不續期 F、在線與暫離差異 X 分開檢查。X 欄指向配對一側，搭配 M、L 或同稿的對照列。案例可共用斷言。

|組|位置|選 M|選 L|V3|HTTP|入口比較|S|M|L|F|X|觀察|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
'''+table(rows)+'''

## 唯一 V5 差異

[06 原候選](samples/06/candidates.md) C43 包含小明或小華各自輪到時落子。[04 選案](samples/04/selected.md#L20) 將 C41–44 摘要為四案，未逐一展開每種資格和回合。04 的 [Store](samples/04/draft.md#L759) 及 [HTTP](samples/04/draft.md#L954) 讓小明或小華各送一手。01 收到[逐位元相同的選案](feeds/01.json)。01 的 [Store](samples/01/draft.md#L767) 和 [HTTP](samples/01/draft.md#L963) 等待分支均由已到期小明送出。[五秒分支](samples/01/draft.md#L851)則由剛同步的在線小華送出。若只有暫離未到期的當前席被當作返回，這三組仍可能全過。[離房](samples/01/draft.md#L819)保留，可判定 M 單項不足。

A5 換了對話，同時移除候選原文及前文。此配對只能證明同份選案的兩次轉寫結果不同，不能確定差異來自摘要、讀取、上下文或生成波動。
'''
 put(q/'first.md',out.encode())
if __name__=='__main__':first()
