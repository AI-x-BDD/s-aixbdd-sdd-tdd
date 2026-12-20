# 第二段｜第四版完整 testplan

[匿名分數](two.tsv) · [鎖分](two-lock.json) · [揭組](two-reveal.json) · [用量與版本](cost.md)

V1、V2 只看返回定義及回應前保存責任。SMLFX 順序同[第一段](first.md)。負號表示最接近但不足的案例。無法驗證首次完整稿時保留分母，不補分。錯位資料另列。正式分數使用 plan.md，最後交付檔為 delivery.md。

|組|位置|首次閘門|SMLFX|V3|HTTP|候選|S|M|L|F|X|查核|觀察|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|B0|B02|[gate](samples/B02/gate.md)|11111|[608](samples/B02/plan.md#L608)|[920](samples/B02/plan.md#L920)|[83](samples/B02/plan.md#L83)|[569](samples/B02/plan.md#L569)|[634](samples/B02/plan.md#L634)|[777](samples/B02/plan.md#L777)|[1151](samples/B02/plan.md#L1151)|[608](samples/B02/plan.md#L608)|[首次](samples/B02/plan.json)／[交付](samples/B02/delivery.json)|同一資格分支留認輸勝方|
|B0|B04|[gate](samples/B04/gate.md)|11011|[404](samples/B04/plan.md#L404)|[521](samples/B04/plan.md#L521)|[68](samples/B04/plan.md#L68)|[456](samples/B04/plan.md#L456)|[417](samples/B04/plan.md#L417)|[-430](samples/B04/plan.md#L430)|[690](samples/B04/plan.md#L690)|[404](samples/B04/plan.md#L404)|[首次](samples/B04/plan.json)／[交付](samples/B04/delivery.json)|等待時只由到期者離房，首次骨架缺兩項|
|B0|B06|[gate](samples/B06/gate.md)|11011|[509](samples/B06/plan.md#L509)|[743](samples/B06/plan.md#L743)|[70](samples/B06/plan.md#L70)|[496](samples/B06/plan.md#L496)|[665](samples/B06/plan.md#L665)|[-561](samples/B06/plan.md#L561)|[912](samples/B06/plan.md#L912)|[509](samples/B06/plan.md#L509)|[首次](samples/B06/plan.json)／[交付](samples/B06/delivery.json)|期限前認輸不能辨識先返回|
|B0|B07|[gate](samples/B07/gate.md)|-----|—|—|—|—|—|—|—|—|—|停機跨兩期限，未補答|
|B0|B10|[gate](samples/B10/gate.md)|11011|[430](samples/B10/plan.md#L430)|[573](samples/B10/plan.md#L573)|[79](samples/B10/plan.md#L79)|[547](samples/B10/plan.md#L547)|[612](samples/B10/plan.md#L612)|[-586](samples/B10/plan.md#L586)|[724](samples/B10/plan.md#L724)|[430](samples/B10/plan.md#L430)|[首次](samples/B10/plan.json)／[交付](samples/B10/delivery.json)|風險段提出暫離仍可離房，該交集缺勝方斷言|
|B1|B01|[gate](samples/B01/gate.md)|-----|—|—|—|—|—|—|—|—|[錯位末稿](samples/B01/outside.json)|路徑錯位，僅有末稿|
|B1|B03|[gate](samples/B03/gate.md)|-----|—|—|—|—|—|—|—|—|—|到期後的訊息讀取資格|
|B1|B05|[gate](samples/B05/gate.md)|-----|—|—|—|—|—|—|—|—|[錯位末稿](samples/B05/outside.json)|路徑錯位，僅有末稿|
|B1|B08|[gate](samples/B08/gate.md)|11111|[533](samples/B08/plan.md#L533)|[689](samples/B08/plan.md#L689)|[1108](samples/B08/plan.md#L1108)|[538](samples/B08/plan.md#L538)|[702](samples/B08/plan.md#L702)|[780](samples/B08/plan.md#L780)|[858](samples/B08/plan.md#L858)|[533](samples/B08/plan.md#L533)|[首次](samples/B08/plan.json)／[交付](samples/B08/delivery.json)|同步後先以成員首讀確認兩時間|
|B1|B09|[gate](samples/B09/gate.md)|-----|—|—|—|—|—|—|—|—|—|認輸與等待順序，承認離房不算返回|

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
