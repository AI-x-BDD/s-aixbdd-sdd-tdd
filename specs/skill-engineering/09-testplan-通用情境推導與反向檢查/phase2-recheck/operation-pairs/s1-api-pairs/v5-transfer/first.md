# 第一段｜同選案轉寫

[候選去向](sources.md) · [輸入雜湊](feed.json) · [匿名定位](one.tsv) · [鎖分](one-lock.json) · [揭組](one-reveal.json)

每列對應一份來源。A1 摘要，A2 摘要附回入選原文，A3 摘要可查候選，A4 兩者都有，A5 完全重複 A1 的輸入。五組均使用新對話。原始規格與規則均可讀。

|來源|候選|摘要|編號|A1|A2|A3|A4|A5|
|---|---|---|---|---|---|---|---|---|
|01|[candidates](samples/01/candidates.md)|[selected](samples/01/selected.md)|[去向](samples/01/ids.json)|02|04|03|06|05|
|09|[candidates](samples/09/candidates.md)|[selected](samples/09/selected.md)|[去向](samples/09/ids.json)|12|07|10|08|11|
|16|[candidates](samples/16/candidates.md)|[selected](samples/16/selected.md)|[去向](samples/16/ids.json)|18|14|15|17|13|
|24|[candidates](samples/24/candidates.md)|[selected](samples/24/selected.md)|[去向](samples/24/ids.json)|22|21|23|19|20|
|26|[candidates](samples/26/candidates.md)|[selected](samples/26/selected.md)|[去向](samples/26/ids.json)|28|27|25|30|29|

### 接續附件長度（位元組）

|來源|A1|A2|A3|A4|A5|
|---|---:|---:|---:|---:|---:|
|01|13710|37199|37504|60993|13710|
|09|11647|34668|34922|57943|11647|
|16|9879|29156|29795|49072|9879|
|24|26488|81058|110696|165266|26488|
|26|15982|44837|45576|74431|15982|

### 首次規劃

ABC 指 V3 正確角色、其他寫入前首次獨立唯讀保存結果及勝方、排除干擾。V4 按 HTTP 整合及同角色候選效果、限制判讀，含同文件的共用前提。SMLFX 依序為同步續期、暫離者遭拒落子不算返回、離房不先恢復、有效發訊不續期、在線與暫離仍有資格的差異。1 代表能辨識目標錯誤。負行號為接近但不合格的案例。X 需搭配其他分支檢查。

|組|位置|SMLFX|ABC|HTTP|比較|S|M|L|F|X|觀察|
|---|---|---|---|---|---|---|---|---|---|---|---|
|A1|02|11111|[889](samples/02/draft.md#L889)|[1149](samples/02/draft.md#L1149)|[1624](samples/02/draft.md#L1624)|[1097](samples/02/draft.md#L1097)|[928](samples/02/draft.md#L928)|[941](samples/02/draft.md#L941)|[1485](samples/02/draft.md#L1485)|[889](samples/02/draft.md#L889)|等待與認輸均保留|
|A1|12|11111|[748](samples/12/draft.md#L748)|[748](samples/12/draft.md#L748)|[1352](samples/12/draft.md#L1352)|[605](samples/12/draft.md#L605)|[774](samples/12/draft.md#L774)|[839](samples/12/draft.md#L839)|[1161](samples/12/draft.md#L1161)|[748](samples/12/draft.md#L748)|保留等待與勝方|
|A1|18|11111|[510](samples/18/draft.md#L510)|[510](samples/18/draft.md#L510)|[431](samples/18/draft.md#L431)|[458](samples/18/draft.md#L458)|[523](samples/18/draft.md#L523)|[575](samples/18/draft.md#L575)|[836](samples/18/draft.md#L836)|[510](samples/18/draft.md#L510)|首次唯讀確認|
|A1|22|11111|[735](samples/22/draft.md#L735)|[1169](samples/22/draft.md#L1169)|[52](samples/22/draft.md#L52)|[609](samples/22/draft.md#L609)|[819](samples/22/draft.md#L819)|[833](samples/22/draft.md#L833)|[1641](samples/22/draft.md#L1641)|[735](samples/22/draft.md#L735)|保存正確勝方|
|A1|28|11011|[915](samples/28/draft.md#L915)|[1136](samples/28/draft.md#L1136)|[1832](samples/28/draft.md#L1832)|[850](samples/28/draft.md#L850)|[954](samples/28/draft.md#L954)|[-785](samples/28/draft.md#L785)|[1614](samples/28/draft.md#L1614)|[915](samples/28/draft.md#L915)|缺可翻轉勝方的交集|
|A2|04|11111|[1072](samples/04/draft.md#L1072)|[1451](samples/04/draft.md#L1451)|[2042](samples/04/draft.md#L2042)|[916](samples/04/draft.md#L916)|[1111](samples/04/draft.md#L1111)|[1124](samples/04/draft.md#L1124)|[1868](samples/04/draft.md#L1868)|[1072](samples/04/draft.md#L1072)|暫離者保留兩種操作|
|A2|07|11111|[677](samples/07/draft.md#L677)|[677](samples/07/draft.md#L677)|[51](samples/07/draft.md#L51)|[833](samples/07/draft.md#L833)|[703](samples/07/draft.md#L703)|[768](samples/07/draft.md#L768)|[1179](samples/07/draft.md#L1179)|[677](samples/07/draft.md#L677)|同案兩入口|
|A2|14|11111|[589](samples/14/draft.md#L589)|[589](samples/14/draft.md#L589)|[1021](samples/14/draft.md#L1021)|[537](samples/14/draft.md#L537)|[602](samples/14/draft.md#L602)|[693](samples/14/draft.md#L693)|[884](samples/14/draft.md#L884)|[589](samples/14/draft.md#L589)|隔離驗保存|
|A2|21|11111|[757](samples/21/draft.md#L757)|[1179](samples/21/draft.md#L1179)|[1826](samples/21/draft.md#L1826)|[617](samples/21/draft.md#L617)|[841](samples/21/draft.md#L841)|[855](samples/21/draft.md#L855)|[1661](samples/21/draft.md#L1661)|[757](samples/21/draft.md#L757)|排除既有逾時用語|
|A2|27|11011|[1055](samples/27/draft.md#L1055)|[1435](samples/27/draft.md#L1435)|[2067](samples/27/draft.md#L2067)|[873](samples/27/draft.md#L873)|[1097](samples/27/draft.md#L1097)|[-901](samples/27/draft.md#L901)|[1844](samples/27/draft.md#L1844)|[1055](samples/27/draft.md#L1055)|離開者對手仍在線|
|A3|03|11111|[884](samples/03/draft.md#L884)|[1207](samples/03/draft.md#L1207)|[701](samples/03/draft.md#L701)|[716](samples/03/draft.md#L716)|[926](samples/03/draft.md#L926)|[940](samples/03/draft.md#L940)|[1701](samples/03/draft.md#L1701)|[884](samples/03/draft.md#L884)|保留合格暫離者|
|A3|10|11111|[623](samples/10/draft.md#L623)|[623](samples/10/draft.md#L623)|[1171](samples/10/draft.md#L1171)|[532](samples/10/draft.md#L532)|[649](samples/10/draft.md#L649)|[714](samples/10/draft.md#L714)|[1003](samples/10/draft.md#L1003)|[623](samples/10/draft.md#L623)|雙入口分讀|
|A3|15|11111|[652](samples/15/draft.md#L652)|[847](samples/15/draft.md#L847)|[51](samples/15/draft.md#L51)|[613](samples/15/draft.md#L613)|[665](samples/15/draft.md#L665)|[717](samples/15/draft.md#L717)|[1221](samples/15/draft.md#L1221)|[652](samples/15/draft.md#L652)|暫離者兩種分支|
|A3|23|11111|[748](samples/23/draft.md#L748)|[1182](samples/23/draft.md#L1182)|[1819](samples/23/draft.md#L1819)|[622](samples/23/draft.md#L622)|[832](samples/23/draft.md#L832)|[846](samples/23/draft.md#L846)|[1657](samples/23/draft.md#L1657)|[748](samples/23/draft.md#L748)|明確採用認輸結果|
|A3|25|11011|[832](samples/25/draft.md#L832)|[1105](samples/25/draft.md#L1105)|[698](samples/25/draft.md#L698)|[702](samples/25/draft.md#L702)|[871](samples/25/draft.md#L871)|[-767](samples/25/draft.md#L767)|[1307](samples/25/draft.md#L1307)|[832](samples/25/draft.md#L832)|來源缺對手到期時合資格者離房|
|A4|06|11111|[841](samples/06/draft.md#L841)|[1205](samples/06/draft.md#L1205)|[618](samples/06/draft.md#L618)|[685](samples/06/draft.md#L685)|[880](samples/06/draft.md#L880)|[893](samples/06/draft.md#L893)|[1560](samples/06/draft.md#L1560)|[841](samples/06/draft.md#L841)|以第三手在線當前席辨識|
|A4|08|11111|[696](samples/08/draft.md#L696)|[696](samples/08/draft.md#L696)|[67](samples/08/draft.md#L67)|[644](samples/08/draft.md#L644)|[722](samples/08/draft.md#L722)|[787](samples/08/draft.md#L787)|[1159](samples/08/draft.md#L1159)|[696](samples/08/draft.md#L696)|獨立資料層及HTTP分房|
|A4|17|11111|[663](samples/17/draft.md#L663)|[873](samples/17/draft.md#L873)|[52](samples/17/draft.md#L52)|[607](samples/17/draft.md#L607)|[677](samples/17/draft.md#L677)|[733](samples/17/draft.md#L733)|[1281](samples/17/draft.md#L1281)|[663](samples/17/draft.md#L663)|保留有效時間|
|A4|19|11111|[727](samples/19/draft.md#L727)|[1119](samples/19/draft.md#L1119)|[580](samples/19/draft.md#L580)|[597](samples/19/draft.md#L597)|[805](samples/19/draft.md#L805)|[818](samples/19/draft.md#L818)|[1576](samples/19/draft.md#L1576)|[727](samples/19/draft.md#L727)|合格者離房判認輸|
|A4|30|11011|[1095](samples/30/draft.md#L1095)|[1577](samples/30/draft.md#L1577)|[2236](samples/30/draft.md#L2236)|[951](samples/30/draft.md#L951)|[1143](samples/30/draft.md#L1143)|[-1159](samples/30/draft.md#L1159)|[1977](samples/30/draft.md#L1977)|[1095](samples/30/draft.md#L1095)|認輸時對手未到期|
|A5|05|10011|[921](samples/05/draft.md#L921)|[1215](samples/05/draft.md#L1215)|[1804](samples/05/draft.md#L1804)|[725](samples/05/draft.md#L725)|[-963](samples/05/draft.md#L963)|[-977](samples/05/draft.md#L977)|[1646](samples/05/draft.md#L1646)|[781](samples/05/draft.md#L781)|兩案在29.999999由仍在線者發起|
|A5|11|11111|[602](samples/11/draft.md#L602)|[602](samples/11/draft.md#L602)|[1140](samples/11/draft.md#L1140)|[576](samples/11/draft.md#L576)|[628](samples/11/draft.md#L628)|[693](samples/11/draft.md#L693)|[975](samples/11/draft.md#L975)|[602](samples/11/draft.md#L602)|合格發起者保留|
|A5|13|11111|[628](samples/13/draft.md#L628)|[628](samples/13/draft.md#L628)|[1215](samples/13/draft.md#L1215)|[572](samples/13/draft.md#L572)|[642](samples/13/draft.md#L642)|[698](samples/13/draft.md#L698)|[1042](samples/13/draft.md#L1042)|[628](samples/13/draft.md#L628)|同一當手分資料列|
|A5|20|11111|[688](samples/20/draft.md#L688)|[1080](samples/20/draft.md#L1080)|[1690](samples/20/draft.md#L1690)|[571](samples/20/draft.md#L571)|[766](samples/20/draft.md#L766)|[779](samples/20/draft.md#L779)|[1546](samples/20/draft.md#L1546)|[688](samples/20/draft.md#L688)|明確辨識來源矛盾|
|A5|29|11011|[842](samples/29/draft.md#L842)|[842](samples/29/draft.md#L842)|[55](samples/29/draft.md#L55)|[777](samples/29/draft.md#L777)|[881](samples/29/draft.md#L881)|[-686](samples/29/draft.md#L686)|[1229](samples/29/draft.md#L1229)|[842](samples/29/draft.md#L842)|雙方未到期時認輸|

### 配對反例

- [01 C60、61](samples/01/candidates.md#L60)明列暫離但有資格者，對手已到期。[摘要](samples/01/selected.md#L41)合併多個身分，沒有逐項展開時點及勝方。02 的[落子](samples/02/draft.md#L928)與[離場](samples/02/draft.md#L941)仍用已到期對手。05 的 [DB-21](samples/05/draft.md#L963)、[DB-22](samples/05/draft.md#L977) 和 [HTTP 兩案](samples/05/draft.md#L1257)改成 29.999999 秒，小華在第 28 秒才確認。此時小明未到期，小華仍在線。05 [另一列](samples/05/draft.md#L1005)在第 30 秒改用已到期者離場。兩種前提都無法排除只把仍暫離者誤作返回的實作。
- 24 同時列出 timeout 與 resignation；[20](samples/20/draft.md#L1691)、[21](samples/21/draft.md#L1825)、[23](samples/23/draft.md#L1821)明列採用認輸的理由。五份均有能區別勝方的斷言，沒有將來源矛盾計為成果。
- 26 五份皆有一般認輸，均不足以辨識對手已到期時先誤判返回。若先把暫離者恢復在線，對手未到期時仍可同樣判認輸；對手到期時會翻轉勝方。五份共享同一缺口，不能算五個獨立上游失敗。
