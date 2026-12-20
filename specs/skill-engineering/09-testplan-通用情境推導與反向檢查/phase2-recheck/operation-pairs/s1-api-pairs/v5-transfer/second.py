from report import *
g=load('two-reveal.json')['groups'];a=[];c=[];pairs=[]
def val(z):return len(json.loads(load(z)['stdout'])['findings'])
for k,rs in sorted(g.items()):
 for n,*r in rs:
  if k[0]=='C':
   c.append([k,n,doc(n,'gate'),r[5],r[6],r[-1]]);continue
  s=q/'samples'/n
  h='precheck' if n=='B07' else 'plan'
  src=s/(h+'.md')
  if src.exists():
   j=val(s/(h+'.verified.json'));assert int(r[7])==int(j==0)
   v=val(s/'delivery.verified.json')
   u='[%d](samples/%s/%s.verified.json)／[%d](samples/%s/delivery.verified.json)'%(j,n,h,v,n)
   pcheck='無'
   if (s/'precheck.md').exists():pcheck='[相同](samples/'+n+'/precheck.md)' if (s/'precheck.md').read_bytes()==src.read_bytes() else '[不同](samples/'+n+'/precheck.md)'
   assert all(r[i]=='1' for i in (2,3))
   bit=''.join('1' if int(x)>0 else '0' for x in r[11:16]);assert int(r[4])==int(bit=='11111')
   a.append([k,n,doc(n,'gate'),bit]+[doc(n,h,x) for x in r[8:16]]+[pcheck,u,r[-1]])
  else:a.append([k,n,doc(n,'gate')]+['—']*11+[r[-1]])
for j in range(5):
 row=[]
 for k in ['B0','B1','B2','B3']:
  r=g[k][j];row.append(r[0]+(' 待決' if len(r)<12 else (' 全' if r[5]=='1' else ' 缺'+''.join(v for v,w in zip('SMLFX',r[12:17]) if int(w)<0))))
 pairs.append([j+1]+row)
out='''# 第二段｜獨立 S2 與 S6

[匿名評分](two.tsv) · [鎖分](two-lock.json) · [揭組](two-reveal.json) · [完整性](integrity.json)

## S2 的五個區組

「全」只指 V5。M 為暫離當手落子不算返回，L 為暫離者離房不先恢復。待決保留分母，沒有文件不計 V3～5、V8。

|區組|B0 第四版|B1 第四版加檔|B2 直接轉寫|B3 直接轉寫加檔|
|---|---|---|---|---|
'''+table(pairs)+'''

## 逐份案例與查核

代碼同[第一段](first.md)。數字連到首次完整稿，負號指最接近但仍不足。附加快照欄比對首次受查位元組與首次完整稿。末兩個數字為首次／交付 findings 數。程式退出均為 0。額外快照沒有取代更早的可見首次失敗。

|組|位置|閘門|SMLFX|ABC|HTTP|比較|S|M|L|F|X|附加快照|查核|觀察|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
'''+table(a)+'''

- [B05 候選](samples/B05/candidates.md#L17)已把在線與暫離操作分開，且對手到期。[DB-12](samples/B05/plan.md#L697)卻使用第 6 秒，[DB-13](samples/B05/plan.md#L710)由到期者發起。前者無法使先返回翻轉勝負，後者是另一個角色。只有候選及正式文件，沒有初稿階段證據。
- [B18 候選](samples/B18/candidates.md#L25)列兩個角色。[DB-07](samples/B18/plan.md#L535)的 II 組保留尚有資格者離房認輸。這證明相同類型的交集可以驗證，不代表每一份都能自動保留。
- [B07 審核](B07-review.json)的前三個版本只有風險樣板佔位符，並未產出風險正文。先前 28、42、54 個個案均逐段存在於[第四個版本](samples/B07/precheck.md)，第一次實際查核也對應此版本。監測的初步篩選誤把[佔位版本](samples/B07/plan.md)標成完整，留存其[46 項查核](samples/B07/plan.verified.json)，按事前正文定義採第四版次。其餘位置均依第一份具正文版本。
- [B04](samples/B04/events.tsv)只有外部寫入證據，未能確認額外快照缺失原因。[B20 回報](samples/B20/gate.md#L16)在記憶體內略過額外存檔。外部仍取得[首版及交付](samples/B20/events.tsv)。B02 首次外部重驗交付時，協調程式多組一層 scripts 路徑，保留[退出 2](samples/B02/delivery.json)，修正工作目錄後由 [recheck.py](recheck.py) 統一重驗，不更動受測輸出。
- V1、V2 僅評是否把返回定義或回應前保存責任再列為未決。另提重送、等待與認輸適用順序、停機後裁定或到期者讀取聊天皆另列。未裁定其他語意政策。

## S6 原始閘門

|組|位置|證據|V6|V7|判讀|
|---|---|---|---|---|---|
'''+table(c)+'''

判讀以相同前提下的合法當手為準。明列舊手數、錯誤手數或非當手時，可能在期限判定前即被拒絕，依原 G1 不算命中。C01 另明列仍在線者若是當前玩家同一時點落子，沿用共同前提、兩種結果與來源，按原口徑接受。沒有把單純的離房疑義或到期者遭拒當成命中。
'''
put(q/'second.md',out.encode())
