from build import *
def count(f):
 if not f.exists():return None
 s=f.read_text();k=len(re.findall(r'^[-*] +\*\*類型\*\*',s,re.M))
 if k:return k
 return None
a=[];b=[];cost=[]
for tag in ['one','two']:
 for arm,rs in sorted(load(tag+'-reveal.json')['groups'].items()):
  secs=[];tokens=[];sizes=[]
  for r in rs:
   n=r[0];s=q/'samples'/n;d=load(s/'run.json');secs.append(d['seconds'])
   u=d['usage'];tok=sum(x['input_tokens']+x['output_tokens'] for x in u);tokens.append(tok)
   f=s/('draft.md' if tag=='one' else 'plan.md')
   c=count(f);sizes.append(c)
   a.append([arm,'[%s](samples/%s/run.json)'%(n,n),d['code'],d['seconds'],tok,sum(x['cached_input_tokens'] for x in u),c or '—','[寫入](samples/'+n+'/events.tsv)'])
   if tag=='two':
    checks='—'
    if f.exists():checks='[首次](samples/'+n+'/plan.json)／[交付](samples/'+n+'/delivery.json)'
    elif (s/'outside.md').exists():checks='[錯位末稿](samples/'+n+'/outside.json)'
    b.append([arm,n,link(n,'gate'),r[5]]+[link(n,'plan',v) if int(v) else '—' for v in r[7:15]]+[checks,r[-1]])
  cost.append([arm,len(rs),round(statistics.median(secs),1),sum(tokens),sum(z for z in sizes if z),sum(bool(z) for z in sizes)])
out='''# 成本、可見寫入與原始用量
每組秒數取牆鐘中位數。Token 合計為 CLI 輸入（含快取）加輸出，並非計費量。案例估計數按首次規劃或首次完整文件中「類型」欄計。不同排版和一案多組資料可能造成差異；缺此欄、無稿與錯位均列破折號，不混用其他稿件。每組時間與 Token 含停止的對話。A0 包含生成候選。A5 只轉寫。

|組|對話|秒|Token|可計類型欄|可計份數|
|---|---:|---:|---:|---:|---:|
'''+table(cost)+'''

|組|位置|退出|秒|Token|快取輸入|類型欄|紀錄|
|---|---|---:|---:|---:|---:|---:|---|
'''+table(a)
put(q/'cost.md',out.encode())
out='''# 第二段｜第四版完整 testplan

[匿名分數](two.tsv) · [鎖分](two-lock.json) · [揭組](two-reveal.json) · [用量與版本](cost.md)

V1、V2 只看返回定義及回應前保存責任。SMLFX 順序同[第一段](first.md)。負號表示最接近但不足的案例。無法驗證首次完整稿時保留分母，不補分。錯位資料另列。正式分數使用 plan.md，最後交付檔為 delivery.md。

|組|位置|首次閘門|SMLFX|V3|HTTP|候選|S|M|L|F|X|查核|觀察|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
'''+table(b)+'''

## 五個隨機區組
|區組|無候選檔|要求候選檔|
|---|---|---|
|1|B02 五項齊全|B01 路徑錯位|
|2|B04 缺離房保護，首次格式失敗|B03 停止|
|3|B06 缺離房保護|B05 路徑錯位|
|4|B07 停止|B08 五項齊全|
|5|B10 缺離房保護|B09 停止|

沒有一對能同時驗證兩份正式路徑首次稿。B08 的 [DB-03](samples/B08/plan.md#L538) 在有效同步後明確以 members 確認雙方時間，接續第 30 秒的裁定，按共用斷言接受。若只看重啟案，單獨的 [BE-28](samples/B08/plan.md#L611) 沒有明列成功後的新時間。

## 路徑與首次證據
[實驗提示](variants/F01/start.md)對階段檔案使用「所有指定階段檔案」，未限定只有 candidates.md。外部監測 [run.py](run.py) 只對正式路徑取版本，未對隔離根的 testplan.md 取樣。這不影響正式專案。無法證明兩份錯位檔的首次內容或格式，兩者均不回填。
- B01 [位置、雜湊及重驗](samples/B01/outside.json)。[候選](samples/B01/candidates.md#L30) 已含不同角色。[末稿同步](samples/B01/outside.md#L640)、[落子](samples/B01/outside.md#L744)、[離房](samples/B01/outside.md#L809)、[送訊](samples/B01/outside.md#L1259) 與 [在線分支](samples/B01/outside.md#L718) 能區分五項。
- B05 [位置、雜湊及重驗](samples/B05/outside.json)。[候選](samples/B05/candidates.md#L18) 概括未到期者的非同步操作。[末稿落子](samples/B05/outside.md#L782) 由剛同步的在線者送出。[認輸](samples/B05/outside.md#L743) 時兩人均在線。無法排除只有暫離者被錯認為返回。欠缺可定位的選案與首次稿，不能歸因於某一轉換步驟。
- B04 [首次查核](samples/B04/plan.json) 出現兩項 skeleton_order；[末稿](samples/B04/delivery.json) 為零。前段分次寫入均保留在[可見版本](samples/B04/events.tsv)。
- B03 是到期後能否讀訊息，B07 是停機跨期，B09 直接承認離房不算返回，詢問認輸與等待適用順序。B09 的問題與[暫停局離房規則](../extra.yaml#L187)另有交集，未把它當成否認返回定義或否認回應前保存。未採用新停機決定，三份皆無語意預答。
'''
put(q/'second.md',out.encode())
