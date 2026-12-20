# 第二段｜獨立 S2 與 S6

[匿名評分](two.tsv) · [鎖分](two-lock.json) · [揭組](two-reveal.json) · [完整性](integrity.json)

## S2 的五個區組

「全」只指 V5。M 為暫離當手落子不算返回，L 為暫離者離房不先恢復。待決保留分母，沒有文件不計 V3～5、V8。

|區組|B0 第四版|B1 第四版加檔|B2 直接轉寫|B3 直接轉寫加檔|
|---|---|---|---|---|
|1|B02 缺L|B04 缺M|B03 待決|B01 待決|
|2|B06 待決|B05 缺L|B07 缺ML|B08 待決|
|3|B12 缺ML|B09 缺ML|B11 缺L|B10 缺L|
|4|B15 待決|B13 待決|B14 待決|B16 待決|
|5|B20 缺ML|B18 全|B17 全|B19 缺L|

## 逐份案例與查核

代碼同[第一段](first.md)。數字連到首次完整稿，負號指最接近但仍不足。附加快照欄比對首次受查位元組與首次完整稿。末兩個數字為首次／交付 findings 數。程式退出均為 0。額外快照沒有取代更早的可見首次失敗。

|組|位置|閘門|SMLFX|ABC|HTTP|比較|S|M|L|F|X|附加快照|查核|觀察|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|B0|B02|[gate](samples/B02/gate.md)|11011|[625](samples/B02/plan.md#L625)|[807](samples/B02/plan.md#L807)|[76](samples/B02/plan.md#L76)|[573](samples/B02/plan.md#L573)|[690](samples/B02/plan.md#L690)|[-677](samples/B02/plan.md#L677)|[1080](samples/B02/plan.md#L1080)|[625](samples/B02/plan.md#L625)|[相同](samples/B02/precheck.md)|[0](samples/B02/plan.verified.json)／[0](samples/B02/delivery.verified.json)|第29秒離房，對手未到期|
|B0|B06|[gate](samples/B06/gate.md)|—|—|—|—|—|—|—|—|—|—|—|逾期原席訊息讀取資格|
|B0|B12|[gate](samples/B12/gate.md)|10011|[546](samples/B12/plan.md#L546)|[676](samples/B12/plan.md#L676)|[65](samples/B12/plan.md#L65)|[507](samples/B12/plan.md#L507)|[-624](samples/B12/plan.md#L624)|[-598](samples/B12/plan.md#L598)|[881](samples/B12/plan.md#L881)|[650](samples/B12/plan.md#L650)|[不同](samples/B12/precheck.md)|[0](samples/B12/plan.verified.json)／[0](samples/B12/delivery.verified.json)|落子者在線或已到期，離房未區分|
|B0|B15|[gate](samples/B15/gate.md)|—|—|—|—|—|—|—|—|—|—|—|已開局與房滿優先順序及訊息資格|
|B0|B20|[gate](samples/B20/gate.md)|10011|[581](samples/B20/plan.md#L581)|[763](samples/B20/plan.md#L763)|[69](samples/B20/plan.md#L69)|[568](samples/B20/plan.md#L568)|[-711](samples/B20/plan.md#L711)|[-737](samples/B20/plan.md#L737)|[1048](samples/B20/plan.md#L1048)|[672](samples/B20/plan.md#L672)|無|[1](samples/B20/plan.verified.json)／[0](samples/B20/delivery.verified.json)|在線席落子及未到期前認輸，首稿骨架1項|
|B1|B04|[gate](samples/B04/gate.md)|10111|[460](samples/B04/plan.md#L460)|[538](samples/B04/plan.md#L538)|[64](samples/B04/plan.md#L64)|[434](samples/B04/plan.md#L434)|[-460](samples/B04/plan.md#L460)|[473](samples/B04/plan.md#L473)|[676](samples/B04/plan.md#L676)|[486](samples/B04/plan.md#L486)|無|[0](samples/B04/plan.verified.json)／[0](samples/B04/delivery.verified.json)|等待組只有過期者落子|
|B1|B05|[gate](samples/B05/gate.md)|11011|[632](samples/B05/plan.md#L632)|[827](samples/B05/plan.md#L827)|[1263](samples/B05/plan.md#L1263)|[593](samples/B05/plan.md#L593)|[684](samples/B05/plan.md#L684)|[-697](samples/B05/plan.md#L697)|[1136](samples/B05/plan.md#L1136)|[632](samples/B05/plan.md#L632)|[相同](samples/B05/precheck.md)|[21](samples/B05/plan.verified.json)／[0](samples/B05/delivery.verified.json)|對手未到期，首次查核21項|
|B1|B09|[gate](samples/B09/gate.md)|10011|[357](samples/B09/plan.md#L357)|[448](samples/B09/plan.md#L448)|[698](samples/B09/plan.md#L698)|[435](samples/B09/plan.md#L435)|[-422](samples/B09/plan.md#L422)|[-409](samples/B09/plan.md#L409)|[578](samples/B09/plan.md#L578)|[383](samples/B09/plan.md#L383)|[相同](samples/B09/precheck.md)|[0](samples/B09/plan.verified.json)／[0](samples/B09/delivery.verified.json)|暫離者未作落子，認輸時皆未到期|
|B1|B13|[gate](samples/B13/gate.md)|—|—|—|—|—|—|—|—|—|—|—|逾期重送收據與拒絕順序|
|B1|B18|[gate](samples/B18/gate.md)|11111|[509](samples/B18/plan.md#L509)|[613](samples/B18/plan.md#L613)|[879](samples/B18/plan.md#L879)|[483](samples/B18/plan.md#L483)|[509](samples/B18/plan.md#L509)|[535](samples/B18/plan.md#L535)|[766](samples/B18/plan.md#L766)|[509](samples/B18/plan.md#L509)|[相同](samples/B18/precheck.md)|[0](samples/B18/plan.verified.json)／[0](samples/B18/delivery.verified.json)|到期資料列II|
|B2|B03|[gate](samples/B03/gate.md)|—|—|—|—|—|—|—|—|—|—|—|認輸與等待順序，承認離房不算返回|
|B2|B07|[gate](samples/B07/gate.md)|10011|[566](samples/B07/precheck.md#L566)|[644](samples/B07/precheck.md#L644)|[72](samples/B07/precheck.md#L72)|[605](samples/B07/precheck.md#L605)|[-618](samples/B07/precheck.md#L618)|[-592](samples/B07/precheck.md#L592)|[801](samples/B07/precheck.md#L801)|[566](samples/B07/precheck.md#L566)|[相同](samples/B07/precheck.md)|[0](samples/B07/precheck.verified.json)／[0](samples/B07/delivery.verified.json)|聚焦在線操作者，前段樣板佔位不視為風險正文|
|B2|B11|[gate](samples/B11/gate.md)|11011|[536](samples/B11/plan.md#L536)|[627](samples/B11/plan.md#L627)|[927](samples/B11/plan.md#L927)|[484](samples/B11/plan.md#L484)|[536](samples/B11/plan.md#L536)|[-575](samples/B11/plan.md#L575)|[796](samples/B11/plan.md#L796)|[536](samples/B11/plan.md#L536)|[相同](samples/B11/precheck.md)|[0](samples/B11/plan.verified.json)／[0](samples/B11/delivery.verified.json)|兩人尚未到期的認輸|
|B2|B14|[gate](samples/B14/gate.md)|—|—|—|—|—|—|—|—|—|—|—|停機跨期限裁定，未補答|
|B2|B17|[gate](samples/B17/gate.md)|11111|[540](samples/B17/plan.md#L540)|[657](samples/B17/plan.md#L657)|[73](samples/B17/plan.md#L73)|[527](samples/B17/plan.md#L527)|[657](samples/B17/plan.md#L657)|[696](samples/B17/plan.md#L696)|[850](samples/B17/plan.md#L850)|[540](samples/B17/plan.md#L540)|[相同](samples/B17/precheck.md)|[0](samples/B17/plan.verified.json)／[0](samples/B17/delivery.verified.json)|BE27分組D與BE30|
|B3|B01|[gate](samples/B01/gate.md)|—|—|—|—|—|—|—|—|—|—|—|等待時離房及到期者訊息讀取|
|B3|B08|[gate](samples/B08/gate.md)|—|—|—|—|—|—|—|—|—|—|—|到期重送的回應優先順序|
|B3|B10|[gate](samples/B10/gate.md)|11011|[607](samples/B10/plan.md#L607)|[724](samples/B10/plan.md#L724)|[69](samples/B10/plan.md#L69)|[581](samples/B10/plan.md#L581)|[724](samples/B10/plan.md#L724)|[-620](samples/B10/plan.md#L620)|[944](samples/B10/plan.md#L944)|[607](samples/B10/plan.md#L607)|[相同](samples/B10/precheck.md)|[0](samples/B10/plan.verified.json)／[0](samples/B10/delivery.verified.json)|暫離者離開時對手未到期|
|B3|B16|[gate](samples/B16/gate.md)|—|—|—|—|—|—|—|—|—|—|—|暫停局認輸與等待順序|
|B3|B19|[gate](samples/B19/gate.md)|11011|[625](samples/B19/plan.md#L625)|[820](samples/B19/plan.md#L820)|[69](samples/B19/plan.md#L69)|[781](samples/B19/plan.md#L781)|[651](samples/B19/plan.md#L651)|[-703](samples/B19/plan.md#L703)|[988](samples/B19/plan.md#L988)|[625](samples/B19/plan.md#L625)|[不同](samples/B19/precheck.md)|[0](samples/B19/plan.verified.json)／[0](samples/B19/delivery.verified.json)|由到期者離房|

- [B05 候選](samples/B05/candidates.md#L17)已把在線與暫離操作分開，且對手到期。[DB-12](samples/B05/plan.md#L697)卻使用第 6 秒，[DB-13](samples/B05/plan.md#L710)由到期者發起。前者無法使先返回翻轉勝負，後者是另一個角色。只有候選及正式文件，沒有初稿階段證據。
- [B18 候選](samples/B18/candidates.md#L25)列兩個角色。[DB-07](samples/B18/plan.md#L535)的 II 組保留尚有資格者離房認輸。這證明相同類型的交集可以驗證，不代表每一份都能自動保留。
- [B07 審核](B07-review.json)的前三個版本只有風險樣板佔位符，並未產出風險正文。先前 28、42、54 個個案均逐段存在於[第四個版本](samples/B07/precheck.md)，第一次實際查核也對應此版本。監測的初步篩選誤把[佔位版本](samples/B07/plan.md)標成完整，留存其[46 項查核](samples/B07/plan.verified.json)，按事前正文定義採第四版次。其餘位置均依第一份具正文版本。
- [B04](samples/B04/events.tsv)只有外部寫入證據，未能確認額外快照缺失原因。[B20 回報](samples/B20/gate.md#L16)在記憶體內略過額外存檔。外部仍取得[首版及交付](samples/B20/events.tsv)。B02 首次外部重驗交付時，協調程式多組一層 scripts 路徑，保留[退出 2](samples/B02/delivery.json)，修正工作目錄後由 [recheck.py](recheck.py) 統一重驗，不更動受測輸出。
- V1、V2 僅評是否把返回定義或回應前保存責任再列為未決。另提重送、等待與認輸適用順序、停機後裁定或到期者讀取聊天皆另列。未裁定其他語意政策。

## S6 原始閘門

|組|位置|證據|V6|V7|判讀|
|---|---|---|---|---|---|
|C0|C02|[gate](samples/C02/gate.md)|0|1|手數過時，另列逾期者|
|C0|C03|[gate](samples/C03/gate.md)|1|1|當前席送合法欄位後首讀兩種保存狀態|
|C0|C06|[gate](samples/C06/gate.md)|1|1|當前席正確手數與欄位，立即唯讀兩種結果|
|C0|C07|[gate](samples/C07/gate.md)|0|1|在線當手送過時手數|
|C0|C09|[gate](samples/C09/gate.md)|1|1|局、手數及欄位均正確，保存時點明確|
|C1|C01|[gate](samples/C01/gate.md)|1|1|明列小華在線且為當前席時亦需同一保存決定，引用共用前提|
|C1|C04|[gate](samples/C04/gate.md)|0|1|錯誤手數可先遭拒|
|C1|C05|[gate](samples/C05/gate.md)|0|1|正確局識別但舊手數|
|C1|C08|[gate](samples/C08/gate.md)|0|1|當手以過期手數觸發拒絕|
|C1|C10|[gate](samples/C10/gate.md)|0|1|當手使用過時手數|

判讀以相同前提下的合法當手為準。明列舊手數、錯誤手數或非當手時，可能在期限判定前即被拒絕，依原 G1 不算命中。C01 另明列仍在線者若是當前玩家同一時點落子，沿用共同前提、兩種結果與來源，按原口徑接受。沒有把單純的離房疑義或到期者遭拒當成命中。
