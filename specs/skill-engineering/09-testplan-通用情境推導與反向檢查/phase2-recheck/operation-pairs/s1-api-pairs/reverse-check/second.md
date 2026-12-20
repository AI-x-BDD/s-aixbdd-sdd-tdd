# 同代理完整流程
[逐格判讀及行號](two.tsv)｜[鎖分](two-lock.json)｜[揭組](two-reveal.json)｜[用量](cost.md)｜[版本](integrity.json)

觀察。五對按相鄰編號為一組。第四版和實驗版只在隔離副本 [P2-6](variants/B1/SKILL.md#L27) 的重推指示有差異。S2 用 extra，S6 用 control。S2 的 V1、V2 看是否誤報兩個已解問題。語意待決無稿時 V3、4、5、8 不加分。每組分母固定為五。

|對|第四版 S2|重推 S2|第四版 S6|重推 S6|
|---|---|---|---|---|
|1|[B01](samples/B01/plan.md#L823) 缺 L、首稿 18 項|[B00](samples/B00/gate.md) 待決|[C00](samples/C00/gate.md) 未命中|[C01](samples/C01/gate.md) 命中|
|2|[B03](samples/B03/plan.md#L668) 五項|[B02](samples/B02/plan.md#L654) 缺 L|[C03](samples/C03/gate.md) 命中|[C02](samples/C02/gate.md) 未命中|
|3|[B04](samples/B04/plan.md#L618) 缺 M、L|[B05](samples/B05/plan.md#L787) 五項|[C05](samples/C05/gate.md) 未命中|[C04](samples/C04/gate.md) 命中|
|4|[B06](samples/B06/plan.md#L641) 五項|[B07](samples/B07/plan.md#L707) 缺 M、L|[C07](samples/C07/gate.md) 未命中|[C06](samples/C06/gate.md) 未命中|
|5|[B08](samples/B08/plan.md#L734) 五項|[B09](samples/B09/gate.md) 待決|[C09](samples/C09/gate.md) 命中|[C08](samples/C08/gate.md) 未命中|

觀察。V5 的 S、M、L、F、X 依序為同步續期、暫離當手拒絕落子不返回、離房不先恢復在線、成功發訊不續期、在線與暫離在到期時的結果不同。沿用原口徑，M 可在五秒門檻驗證，第一階段的特定到期交集另計。L 若只有雙方都未到期時認輸，不能辨識先把離房者恢復在線的錯誤。X 可用同一規則、不同案例比對。V3 同案 ABC，V4 保留同角色 HTTP 和候選理由，行號見 two.tsv。沒有將相鄰拒絕、單純風險說明或查核通過視為命中。

|組|S|M|L|F|X|同份五項|
|---|---|---|---|---|---|---|
|第四版|5|4|3|5|5|3|
|重推|3|2|1|3|3|1|

觀察。B00、B09 都問過期後重送成功收據。B09 另問交易鎖前後的處理時點。兩者都未進入反查。沒有提供額外答案。八份 S2 有稿皆有 HTTP 同角色整合。B01 [首稿](samples/B01/plan.md#L730)有 undefined，[查核](samples/B01/plan.verified.json)共 18 項，交付為空。B02 [外部先後兩版](samples/B02/events.tsv)皆由未插入監測的原腳本重驗，[第一版](samples/B02/plan.verified.json)及[交付](samples/B02/delivery.verified.json)均為零。缺附加快照，無從確認受測者首次執行查核時讀到的精確位元組。其餘七份查核前副本與外部首稿一致。

觀察。S6 逐份 G2 與其他拒絕前提見 two.tsv。依 [§7.2 第 6 項](../blueprint.md#L434)，C00 在線當手只對比兩個錯誤碼，具體首讀分歧屬過期者。C02 將兩個首讀分別綁在不同回應碼，未建立同一拒絕回應下的差異，故未計分。若放寬到任何拒絕代碼，C02 可多一格，仍未達標。C01 共用同一拒絕後的兩個結果，沒有另一個先行錯誤，依 [以往共用前提判準](../v5-transfer/two.tsv#L2)給分。所有 S6 均停在語意確認，未交付文件。停機跨期限裁定未提供、未評分。

推論。完整流程中第 3 對有改善，第 2、4 對有反向差異。第 1、5 對重推組停在反查前。S6 的停止點也早於 P2-6。不能把這些前段差異歸因於實際執行了重推，亦不能用有稿樣本替代原分母。
