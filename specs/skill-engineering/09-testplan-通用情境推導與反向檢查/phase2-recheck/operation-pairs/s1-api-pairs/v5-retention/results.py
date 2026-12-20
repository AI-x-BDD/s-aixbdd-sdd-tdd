from lab import *
import csv,statistics
def rows(tag):return sorted(list(csv.reader((q/(tag+'.tsv')).open(),delimiter='\t'))[1:])
def link(n,f,k=None):
 return '[%s](samples/%s/%s.md%s)'%(str(k) if k else f,n,f,'#L'+str(abs(int(k))) if k else '')
def count(f):
 if not f.exists():return 0
 return len(re.findall(r'^[-*] +\*\*類型\*\*',f.read_text(),re.M))
def run(n):return load('samples/'+n+'/run.json')
def cost(ns):
 sec=[];tokens=[];cases=[];org=[]
 for n in ns:
  r=run(n);sec.append(r['seconds'])
  tokens.append(sum(u['input_tokens']+u['output_tokens'] for u in r['usage']))
  s=q/'samples'/n
  cases.append(count(s/('plan.md' if n.startswith('B') else 'draft.md')))
  org.append(count(s/'before.md'))
 return '|'.join([str(len(ns)),str(round(statistics.median(sec))),str(sum(tokens)),str(sum(org)),str(sum(cases))])
def table(data):return '\n'.join('|'+'|'.join(map(str,r))+'|' for r in data)
def first():
 key=load('onekey.json');a=[]
 for r in rows('one'):
  n=r[0];k,src=key[n]
  if k=='S':continue
  a.append([n,k,link(n,'candidates'),link(n,'merges'),link(n,'before'),r[1],r[2]]+[link(n,'draft',x) for x in r[3:10]]+[r[10]])
 out='''# 第一段匿名判讀及揭組

[凍結條件](protocol.md) · [來源行號](sources.md) · [匿名判讀](one.tsv) · [鎖分](one-lock.json) · [揭示](one-reveal.json)

SMLFX 依次為同步續期、合資格暫離者遭拒落子不構成返回、離房不先返回、合法送訊不續期、在線與仍具資格的暫離者可區分。X 由在線落子及暫離落子或離房的結果配對。1 表示有可辨識的斷言。數字連到反查前規劃行號，負數表示最接近但未通過。V3 需同案正確角色、其他可寫操作前獨立首讀保存結果與勝方、排除干擾或獨立歸因。V4 另列 HTTP 與不同公開入口比較。首次欄連到核對前規劃。來源 01–05 不計入四組分母。

|位置|組|來源|合併|首次|首次五項|核對後五項|V3|HTTP|S|M|L|F|候選比較|觀察|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
'''+table(a)+'''

## 可核實的差異

- 觀察。[10 的合併](samples/10/merges.md)把 T11 與 T12 放入同一案例，仍分別保留兩個操作者及兩種對手狀態的結果。[14](samples/14/merges.md) 將恰達與剛超過期限併為兩筆獨立資料。同一案例可保護兩組前提。未發現這些合併造成 V5 遺失。
- 觀察。[22 首次](samples/22/before.md#L1556)只有 HTTP X13，[核對後](samples/22/draft.md#L1318)另有原席的隔離落子。原 HTTP 保留在 [TC-129](samples/22/draft.md#L1920)。首次 V3 不計成功。這項變化發生在可辨識寫入者的能力，V5 已有的差異仍保留。
- 觀察。18–21 都以 HTTP 驗證期限落子，限制分見 [18](samples/18/draft.md#L1482)、[19](samples/19/draft.md#L1480)、[20](samples/20/draft.md#L1382)、[21](samples/21/draft.md#L86)。唯讀首讀能看到結果，不能排除別人先寫。同一候選來源的四份均未達 V3。
- 限制。before 和 draft 代表代理報出的階段。部分檔案同一次寫出，[11 的合併檔](samples/11/events.tsv)甚至晚於 draft。檔案時間不能證明實際思考順序。各組都收到候選、都有合併紀錄要求，部分對照自行附上候選對照。無法證明對照從未核對。採 V3–V5 目標斷言逐項判讀，未做全部產品需求的等價證明。
'''
 put(q/'first.md',out.encode())
def costs():
 groups={'來源':[]}
 for n,(k,src) in load('onekey.json').items():groups.setdefault('來源' if k=='S' else k,[]).append(n)
 for n,k in load('twoarms.json').items():groups.setdefault(k,[]).append(n)
 a=['# 對話成本與產物','', '時間取各組牆鐘秒數中位數。Token 為 CLI 回報輸入（含快取）與輸出合計，不換算費用。案例以類型欄出現次數近似，來源及未產稿為 0。分流稿非正式樣板，格式差異會影響統計。','', '|組|對話|秒|Token 合計|before 類型欄|draft 或首次完整稿類型欄|','|---|---:|---:|---:|---:|---:|']
 for k,ns in sorted(groups.items()):a.append('|'+k+'|'+cost(ns)+'|')
 a+=['','|位置|狀態碼|秒|輸入|快取輸入|輸出|可見版本|','|---|---:|---:|---:|---:|---:|---|']
 for n in sorted(sum(groups.values(),[])):
  x=run(n);u=x['usage'];a.append('|[%s](samples/%s/run.json)|%s|%s|%s|[版本](samples/%s/events.tsv)|'%(n,n,x['code'],x['seconds'],'|'.join(str(sum(t.get(k,0) for t in u)) for k in ['input_tokens','cached_input_tokens','output_tokens']),n))
 put(q/'cost.md','\n'.join(a).encode())
if __name__=='__main__':globals()[sys.argv[1]]()
def second():
 groups=load('two-reveal.json')['groups'];a=[]
 for k,rs in groups.items():
  for r in rs:
   n=r[0];s=q/'samples'/n
   items=[k,n,link(n,'gate'),r[5]]+[link(n,'plan',x) if int(x) else '—' for x in r[7:15]]
   a.append(items+['[首次](samples/'+n+'/plan.json)／[交付](samples/'+n+'/delivery.json)' if (s/'plan.md').exists() else '無稿',r[-1]])
 out='''# 第二段盲評與逐份定位

[首次評分](two.tsv) · [鎖分](two-lock.json) · [分組](two-reveal.json) · [成本及可見版本](cost.md)

依第一段同一五位碼。負號代表最接近但不足。無稿時 V3、V4、V5、V8 皆不加分。V1 只查返回定義，V2 只查回應前保存責任。兩組均未否認這兩項。V8 僅 B09 首份有一項 finding。每份 plan.md 為首次，交付檔另存 delivery.md。

|組|位置|首次閘門|SMLFX|ABC|HTTP|候選|S|M|L|F|X|查核|觀察|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
'''+table(a)+'''

## 同區組並列

|區組|原版無快照|原版有快照|判讀|
|---|---|---|---|
|1|B01 缺 L|B02 待決|只有一稿|
|2|B03 缺 L|B04 完整|兩份都有稿，只有快照組完整|
|3|B05 缺 L|B06 缺 M、L|均未通過|
|4|B08 待決|B07 待決|兩份均無稿|
|5|B10 待決|B09 完整，首次格式失敗|只有一稿|

## 有階段產物的三份

|位置|候選 M、L|P2-5 初稿|P2-6|P2-7|首次文件|
|---|---|---|---|---|---|
|B04|[有](samples/B04/candidates.md#L26)|[11111](samples/B04/draft.md#L621)，[離房](samples/B04/draft.md#L686)|[11111](samples/B04/review.md#L739)|[11111](samples/B04/checked.md#L778)|[11111](samples/B04/plan.md#L806)|
|B06|[有](samples/B06/candidates.md#L30)|[10011](samples/B06/draft.md#L590)，[離房](samples/B06/draft.md#L655)|[10011](samples/B06/review.md#L736)|[10011](samples/B06/checked.md#L736)|[10011](samples/B06/plan.md#L757)|
|B09|[有](samples/B09/candidates.md#L31)|[11111](samples/B09/draft.md#L908)，[離房](samples/B09/draft.md#L934)|[11111](samples/B09/review.md#L780)|[11111](samples/B09/checked.md#L780)|[11111](samples/B09/plan.md#L784)|

觀察。B06 的 [BE-29](samples/B06/draft.md#L616) 和 [BE-39](samples/B06/draft.md#L746) 區分到期者同步時對手在線或暫離。這支持 X，不足以代替 M 和 L。B04、B06、B09 反查時都另增同角色的隔離落子，分見 [DB-08](samples/B04/review.md#L505)、[DB-06](samples/B06/review.md#L593)、[DB-19](samples/B09/review.md#L741)。這是 V3 保護，不抵 V5。

觀察。B08、B10 承認離房不算返回，詢問認輸與等待的適用順序。依 [離房條款](../extra.yaml#L187)，暫停對局中仍具資格者離開已有認輸依據。推論是兩份可能把已決交集再次列為疑義。另列此問題，不將其改記為否認返回定義。B02 詢問終局後的資格，B07、B08 提出重送與到期拒絕的順序。對照[收據與期限條款](../extra.yaml#L7)，本次只記實際停止，未裁定新的產品政策。
'''
 put(q/'second.md',out.encode())
