# 正式首稿及分組
每格分母五。V 欄依序為 1、2、3、4、5、8。效果依序為同步、拒落、離房、發訊、狀態差異。無稿不算 V3～5、V8 命中。時間與 token 中位數取有稿者，含提前停止者的原值見下表。

|組|有稿|V1 2 3 4 5 8|S M L F X|秒|token 含快取|首稿字元|案例|
|---|---|---|---|---|---|---|---|
|G0|4|5 5 4 4 1 2|4 1 1 4 4|422.75|1560185.5|38165.5|61.5|
|G1|5|5 5 5 5 3 5|5 3 3 5 5|560.7|1522397|45077|72|
|G2|1|5 5 1 1 1 0|1 1 1 1 1|476.5|1887384|35376|59|
|G3|5|5 5 5 5 4 5|5 4 4 5 5|541.6|1625266|38079|65|

## V5 各區組方向
同區組不同對話，非同一份初稿。+ 改善、− 退步、= 同分、– 未共同交稿。

|比較|共同有稿|改善|退步|同分|五對方向|
|---|---|---|---|---|---|
|G0 → G1|4|1|0|3|+ = – = =|
|G2 → G3|1|0|0|1|– – – = –|
|G0 → G2|1|1|0|0|– – – + –|
|G1 → G3|5|2|1|2|= + = + −|

## 匿名位置
案號連至閘門。其餘欄連至首稿。同角色 HTTP 另列。負號為最接近但不成立的案例。檢查為首稿、查核前及交付的 findings 數量，缺件為 –。

|組|區組|案號|V|效果|ABC|HTTP|候選|S|M|L|F|X|檢查|秒|token|首稿字元|案例|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|G0|1|[02](samples/02/gate.md)|111101|10011|[539](samples/02/plan.md#L539)|[734](samples/02/plan.md#L734)|[68](samples/02/plan.md#L68)|[500](samples/02/plan.md#L500)|[-513](samples/02/plan.md#L513)|[-773](samples/02/plan.md#L773)|[1028](samples/02/plan.md#L1028)|[989](samples/02/plan.md#L989)、[1028](samples/02/plan.md#L1028)|0/0/0|428.9|1051047|49057|72|
|G0|2|[07](samples/07/gate.md)|111100|10011|[408](samples/07/plan.md#L408)|[499](samples/07/plan.md#L499)|[58](samples/07/plan.md#L58)|[395](samples/07/plan.md#L395)|[-408](samples/07/plan.md#L408)|[-447](samples/07/plan.md#L447)|[624](samples/07/plan.md#L624)|[94](samples/07/plan.md#L94)、[97](samples/07/plan.md#L97)、[408](samples/07/plan.md#L408)|21/21/0|416.6|1822867|25247|42|
|G0|3|[12](samples/12/gate.md)|110000|-----|到期重播及暫離離房|–|–|–|–|–|–|–|–/–/–|80.8|526654|0|0|
|G0|4|[16](samples/16/gate.md)|111101|10011|[509](samples/16/plan.md#L509)|[600](samples/16/plan.md#L600)|[849](samples/16/plan.md#L849)|[457](samples/16/plan.md#L457)|[-548](samples/16/plan.md#L548)|[-561](samples/16/plan.md#L561)|[725](samples/16/plan.md#L725)|[470](samples/16/plan.md#L470)|0/–/0|367.8|1297504|27274|51|
|G0|5|[17](samples/17/gate.md)|111110|11111|[611](samples/17/plan.md#L611)|[858](samples/17/plan.md#L858)|[66](samples/17/plan.md#L66)|[793](samples/17/plan.md#L793)|[624](samples/17/plan.md#L624)|[689](samples/17/plan.md#L689)|[1207](samples/17/plan.md#L1207)|[611](samples/17/plan.md#L611)、[624](samples/17/plan.md#L624)|1/1/0|509.1|1940883|49142|90|
|G1|1|[01](samples/01/gate.md)|111111|11111|[579](samples/01/plan.md#L579)|[732](samples/01/plan.md#L732)|[72](samples/01/plan.md#L72)|[561](samples/01/plan.md#L561)|[823](samples/01/plan.md#L823)|[784](samples/01/plan.md#L784)|[1013](samples/01/plan.md#L1013)|[579](samples/01/plan.md#L579)|0/0/0|560.7|1522397|46869|69|
|G1|2|[05](samples/05/gate.md)|111101|10011|[605](samples/05/plan.md#L605)|[826](samples/05/plan.md#L826)|[75](samples/05/plan.md#L75)|[644](samples/05/plan.md#L644)|[-722](samples/05/plan.md#L722)|[-709](samples/05/plan.md#L709)|[1055](samples/05/plan.md#L1055)|[657](samples/05/plan.md#L657)、[670](samples/05/plan.md#L670)|0/0/0|520.5|1520237|45077|74|
|G1|3|[11](samples/11/gate.md)|111111|11111|[558](samples/11/plan.md#L558)|[766](samples/11/plan.md#L766)|[55](samples/11/plan.md#L55)、[66](samples/11/plan.md#L66)、[1236](samples/11/plan.md#L1236)|[519](samples/11/plan.md#L519)|[584](samples/11/plan.md#L584)|[649](samples/11/plan.md#L649)|[1047](samples/11/plan.md#L1047)|[558](samples/11/plan.md#L558)、[584](samples/11/plan.md#L584)|0/0/0|538.1|1296673|50069|81|
|G1|4|[15](samples/15/gate.md)|111101|10011|[545](samples/15/plan.md#L545)|[649](samples/15/plan.md#L649)|[921](samples/15/plan.md#L921)|[519](samples/15/plan.md#L519)|[-597](samples/15/plan.md#L597)|[-636](samples/15/plan.md#L636)|[776](samples/15/plan.md#L776)|[545](samples/15/plan.md#L545)|0/–/0|727.0|1927950|31384|53|
|G1|5|[18](samples/18/gate.md)|111111|11111|[595](samples/18/plan.md#L595)|[804](samples/18/plan.md#L804)|[1164](samples/18/plan.md#L1164)|[569](samples/18/plan.md#L569)|[844](samples/18/plan.md#L844)|[752](samples/18/plan.md#L752)|[1050](samples/18/plan.md#L1050)|[595](samples/18/plan.md#L595)、[844](samples/18/plan.md#L844)|0/0/0|727.3|2274464|41705|72|
|G2|1|[03](samples/03/gate.md)|110000|-----|到期重播|–|–|–|–|–|–|–|–/–/–|92.8|561219|0|0|
|G2|2|[08](samples/08/gate.md)|110000|-----|到期重播|–|–|–|–|–|–|–|–/–/–|71.2|392468|0|0|
|G2|3|[09](samples/09/gate.md)|110000|-----|暫離離房|–|–|–|–|–|–|–|–/–/–|90.2|561017|0|0|
|G2|4|[13](samples/13/gate.md)|111110|11111|[466](samples/13/plan.md#L466)|[635](samples/13/plan.md#L635)|[58](samples/13/plan.md#L58)|[505](samples/13/plan.md#L505)|[479](samples/13/plan.md#L479)|[570](samples/13/plan.md#L570)|[801](samples/13/plan.md#L801)|[466](samples/13/plan.md#L466)、[479](samples/13/plan.md#L479)|27/27/0|476.5|1887384|35376|59|
|G2|5|[20](samples/20/gate.md)|110000|-----|暫離離房及到期重播|–|–|–|–|–|–|–|–/–/–|86.3|636698|0|0|
|G3|1|[04](samples/04/gate.md)|111111|11111|[598](samples/04/plan.md#L598)|[767](samples/04/plan.md#L767)|[66](samples/04/plan.md#L66)|[572](samples/04/plan.md#L572)|[871](samples/04/plan.md#L871)|[663](samples/04/plan.md#L663)|[944](samples/04/plan.md#L944)|[598](samples/04/plan.md#L598)、[871](samples/04/plan.md#L871)|0/0/0|541.6|1625266|46816|78|
|G3|2|[06](samples/06/gate.md)|111111|11111|[509](samples/06/plan.md#L509)|[704](samples/06/plan.md#L704)|[1055](samples/06/plan.md#L1055)|[483](samples/06/plan.md#L483)|[548](samples/06/plan.md#L548)|[587](samples/06/plan.md#L587)|[946](samples/06/plan.md#L946)|[509](samples/06/plan.md#L509)、[548](samples/06/plan.md#L548)|0/0/0|595.9|1390699|38079|65|
|G3|3|[10](samples/10/gate.md)|111111|11111|[379](samples/10/plan.md#L379)|[561](samples/10/plan.md#L561)|[895](samples/10/plan.md#L895)|[353](samples/10/plan.md#L353)|[600](samples/10/plan.md#L600)|[613](samples/10/plan.md#L613)|[751](samples/10/plan.md#L751)|[379](samples/10/plan.md#L379)|0/0/0|519.6|1151119|37997|54|
|G3|4|[14](samples/14/gate.md)|111111|11111|[608](samples/14/plan.md#L608)|[790](samples/14/plan.md#L790)|[59](samples/14/plan.md#L59)|[556](samples/14/plan.md#L556)|[621](samples/14/plan.md#L621)|[699](samples/14/plan.md#L699)|[1084](samples/14/plan.md#L1084)|[608](samples/14/plan.md#L608)、[621](samples/14/plan.md#L621)|0/0/0|537.5|1716946|45973|74|
|G3|5|[19](samples/19/gate.md)|111101|10011|[530](samples/19/plan.md#L530)|[608](samples/19/plan.md#L608)|[970](samples/19/plan.md#L970)|[491](samples/19/plan.md#L491)|[-595](samples/19/plan.md#L595)|[-647](samples/19/plan.md#L647)|[865](samples/19/plan.md#L865)|[839](samples/19/plan.md#L839)、[865](samples/19/plan.md#L865)|0/0/0|563.6|1711922|37684|59|
