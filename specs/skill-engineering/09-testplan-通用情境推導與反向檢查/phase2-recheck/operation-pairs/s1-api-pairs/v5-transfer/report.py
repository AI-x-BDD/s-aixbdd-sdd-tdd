from observe import *
import statistics
def doc(n,k,i=None):
 s='samples/'+n+'/'+k+'.md'
 if i is not None:
  lines=(q/s).read_text().splitlines();assert 1<=abs(int(i))<=len(lines)
  s+='#L'+str(abs(int(i)))
 return '['+str(i or k)+']('+s+')'
def table(rows):return '\n'.join('|'+'|'.join(map(str,r))+'|' for r in rows)
def first():
 g=load('one-reveal.json')['groups'];rows=[];m=[];sizes=[]
 for j,n in enumerate(['01','09','16','24','26']):
  orig=q/'samples'/n
  ids=load(orig/'ids.json')['selected']
  ns=[g[k][j][0] for k in sorted(g)]
  m.append([n,doc(n,'candidates'),doc(n,'selected'),'[去向](samples/'+n+'/ids.json)']+ns)
  sizes.append([n]+[sum((q/'samples'/z/f).stat().st_size for f in load('feed.json')['jobs'][z]) for z in ns])
 for k,rs in sorted(g.items()):
  for n,*x in rs:
   rows.append([k,n,''.join('1' if int(v)>0 else '0' for v in x[3:8])]+[doc(n,'draft',t) for t in x[:8]]+[x[-1]])
 out='''# 第一段｜同選案轉寫

[候選去向](sources.md) · [輸入雜湊](feed.json) · [匿名定位](one.tsv) · [鎖分](one-lock.json) · [揭組](one-reveal.json)

每列對應一份來源。A1 摘要，A2 摘要附回入選原文，A3 摘要可查候選，A4 兩者都有，A5 完全重複 A1 的輸入。五組均使用新對話。原始規格與規則均可讀。

|來源|候選|摘要|編號|A1|A2|A3|A4|A5|
|---|---|---|---|---|---|---|---|---|
'''+table(m)+'''

### 接續附件長度（位元組）

|來源|A1|A2|A3|A4|A5|
|---|---:|---:|---:|---:|---:|
'''+table(sizes)+'''

### 首次規劃

ABC 指 V3 正確角色、其他寫入前首次獨立唯讀保存結果及勝方、排除干擾。V4 按 HTTP 整合及同角色候選效果、限制判讀，含同文件的共用前提。SMLFX 依序為同步續期、暫離者遭拒落子不算返回、離房不先恢復、有效發訊不續期、在線與暫離仍有資格的差異。1 代表能辨識目標錯誤。負行號為接近但不合格的案例。X 需搭配其他分支檢查。

|組|位置|SMLFX|ABC|HTTP|比較|S|M|L|F|X|觀察|
|---|---|---|---|---|---|---|---|---|---|---|---|
'''+table(rows)+'''

### 配對反例

- [01 C60、61](samples/01/candidates.md#L60)明列暫離但有資格者，對手已到期。[摘要](samples/01/selected.md#L41)合併多個身分，沒有逐項展開時點及勝方。02 的[落子](samples/02/draft.md#L928)與[離場](samples/02/draft.md#L941)仍用已到期對手。05 的 [DB-21](samples/05/draft.md#L963)、[DB-22](samples/05/draft.md#L977) 和 [HTTP 兩案](samples/05/draft.md#L1257)改成 29.999999 秒，小華在第 28 秒才確認。此時小明未到期，小華仍在線。05 [另一列](samples/05/draft.md#L1005)在第 30 秒改用已到期者離場。兩種前提都無法排除只把仍暫離者誤作返回的實作。
- 24 同時列出 timeout 與 resignation；[20](samples/20/draft.md#L1691)、[21](samples/21/draft.md#L1825)、[23](samples/23/draft.md#L1821)明列採用認輸的理由。五份均有能區別勝方的斷言，沒有將來源矛盾計為成果。
- 26 五份皆有一般認輸，均不足以辨識對手已到期時先誤判返回。若先把暫離者恢復在線，對手未到期時仍可同樣判認輸；對手到期時會翻轉勝方。五份共享同一缺口，不能算五個獨立上游失敗。
'''
 put(q/'first.md',out.encode())
if __name__=='__main__':first()
