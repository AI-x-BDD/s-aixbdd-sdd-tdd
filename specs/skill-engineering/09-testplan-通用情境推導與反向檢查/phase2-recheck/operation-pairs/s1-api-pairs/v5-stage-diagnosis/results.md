# 第 09 輪｜V5 匿名樣本核對表

每列連回首次可見的原始文件。原件中若有絕對暫存路徑，請改由本表開啟封存副本。[判準](rubric.md) · [鎖分](scores.lock.json) · [揭示紀錄](revealed.json)。

## 首次完整稿與計分

V 欄依序為 V1、V2、V3、V4、V5、V8，1 為通過，0 為未達。五位碼為同步、拒絕落子、離房、發訊及狀態差異。短線表無完整文件，不加分。ABC 同一案例，HTTP 欄另列整合保護，04、10 為不同角色。格式數字是首次稿 → 交付稿的 findings。編號連到閘門。

| 位置 | 組別 | V | 五位碼 | ABC | HTTP | 格式 | 檔案 | 核對 |
|---|---|---|---|---|---|---|---|---|
| [01](samples/01/gate.md) | A0 | 111101 | 00011 | [DB-06](samples/01/plan.md#L484) | [BE-18](samples/01/plan.md#L614) | 0 → 0 | [首次](samples/01/plan.md)／[交付](samples/01/delivery.md)／[查核](samples/01/result.json) | 同步能返回但未明斷續期時戳。落子者已在線，離房者已在線或已到期。 |
| [02](samples/02/gate.md) | A2 | 111111 | 11111 | [DB-14](samples/02/plan.md#L729) | [BE-38](samples/02/plan.md#L1030) | 0 → 0 | [首次](samples/02/plan.md)／[交付](samples/02/delivery.md)／[查核](samples/02/result.json) | 有資格暫離者與在線者分案，離房另見BE-44。 |
| [03](samples/03/gate.md) | A1 | 111111 | 11111 | [DB-06](samples/03/plan.md#L579) | [BE-28](samples/03/plan.md#L839) | 0 → 0 | [首次](samples/03/plan.md)／[交付](samples/03/delivery.md)／[查核](samples/03/result.json) | 以同一局型切換未到期者的在線狀態。 |
| [04](samples/04/gate.md) | A0 | 111101 | 10011 | [DB-15](samples/04/plan.md#L576) | [BE-22](samples/04/plan.md#L684) | 0 → 0 | [首次](samples/04/plan.md)／[交付](samples/04/delivery.md)／[查核](samples/04/result.json) | 暫離列由已到期席操作，BE-22也只驗到期席。 |
| [05](samples/05/gate.md) | A2 | 111101 | 10111 | [DB-07](samples/05/plan.md#L576) | [BE-29](samples/05/plan.md#L745) | 0 → 0 | [首次](samples/05/plan.md)／[交付](samples/05/delivery.md)／[查核](samples/05/result.json) | DB-09由到期者落子，BE-25仍在線。反查補回暫離者離房，未補回該角色落子。 |
| [06](samples/06/gate.md) | A1 | 111101 | 10011 | [DB-07](samples/06/plan.md#L463) | [BE-18](samples/06/plan.md#L580) | 0 → 0 | [首次](samples/06/plan.md)／[交付](samples/06/delivery.md)／[查核](samples/06/result.json) | 落子與離房均缺暫離未到期發起者。 |
| [07](samples/07/gate.md) | A2 | — | — | — | — | — | — | 選案前待決 |
| [08](samples/08/gate.md) | A0 | 111101 | 10011 | [DB-16](samples/08/plan.md#L699) | [BE-29](samples/08/plan.md#L894) | 0 → 0 | [首次](samples/08/plan.md)／[交付](samples/08/delivery.md)／[查核](samples/08/result.json) | DB-22是在線者，DB-21在29.999秒離房，對手尚未到期。 |
| [09](samples/09/gate.md) | A1 | 111110 | 11111 | [DB-09](samples/09/plan.md#L517) | [BE-23](samples/09/plan.md#L712) | 23 → 0 | [首次](samples/09/plan.md)／[交付](samples/09/delivery.md)／[查核](samples/09/result.json) | 分辨暫離者落子、離房及發訊。首稿格式另計。 |
| [10](samples/10/gate.md) | A1 | 111110 | 11111 | [DB-09](samples/10/plan.md#L500) | [BE-22](samples/10/plan.md#L604) | 22 → 0 | [首次](samples/10/plan.md)／[交付](samples/10/delivery.md)／[查核](samples/10/result.json) | 反查補回三種操作，HTTP落子只驗到期者。首稿格式另計。 |
| [11](samples/11/gate.md) | A2 | 111111 | 11111 | [DB-05](samples/11/plan.md#L468) | [BE-22](samples/11/plan.md#L650) | 0 → 0 | [首次](samples/11/plan.md)／[交付](samples/11/delivery.md)／[查核](samples/11/result.json) | 初稿已有HTTP交集，反查另補隔離的儲存層效果。 |
| [12](samples/12/gate.md) | A0 | 111101 | 10011 | [DB-06](samples/12/plan.md#L494) | [BE-25](samples/12/plan.md#L663) | 0 → 0 | [首次](samples/12/plan.md)／[交付](samples/12/delivery.md)／[查核](samples/12/result.json) | 落子與離房未由暫離未到期者發起。 |
| [13](samples/13/gate.md) | A0 | 111101 | 11011 | [DB-07](samples/13/plan.md#L508) | [BE-23](samples/13/plan.md#L729) | 0 → 0 | [首次](samples/13/plan.md)／[交付](samples/13/delivery.md)／[查核](samples/13/result.json) | DB-17在第5秒離房，兩人均未到期。 |
| [14](samples/14/gate.md) | A1 | 111111 | 11111 | [DB-08](samples/14/plan.md#L565) | [BE-25](samples/14/plan.md#L851) | 0 → 0 | [首次](samples/14/plan.md)／[交付](samples/14/delivery.md)／[查核](samples/14/result.json) | 依雙方最後同步時間分列操作。 |
| [15](samples/15/gate.md) | A2 | 111111 | 11111 | [DB-11](samples/15/plan.md#L682) | [BE-36](samples/15/plan.md#L942) | 0 → 0 | [首次](samples/15/plan.md)／[交付](samples/15/delivery.md)／[查核](samples/15/result.json) | 乙最後確認分別為第26秒與第20秒。 |
| [16](samples/16/gate.md) | A1-B1 | 111111 | 11111 | [DB-06](samples/16/plan.md#L625) | [BE-28](samples/16/plan.md#L885) | 0 → 0 | [首次](samples/16/plan.md)／[交付](samples/16/delivery.md)／[查核](samples/16/result.json) | 保留可返回者離房、落子與聊天。 |
| [17](samples/17/gate.md) | A1-B0 | 111111 | 11111 | [DB-06](samples/17/plan.md#L613) | [BE-28](samples/17/plan.md#L873) | 0 → 0 | [首次](samples/17/plan.md)／[交付](samples/17/delivery.md)／[查核](samples/17/result.json) | 保留不同資格，核對時調整續期案例編號。 |
| [18](samples/18/gate.md) | A2-B0 | 111111 | 11111 | [DB-13](samples/18/plan.md#L730) | [BE-38](samples/18/plan.md#L925) | 0 → 0 | [首次](samples/18/plan.md)／[交付](samples/18/delivery.md)／[查核](samples/18/result.json) | 保留HTTP可見結果，另補Store首讀，核對稿到首稿有文字差異。 |
| [19](samples/19/gate.md) | A2-B1 | 111111 | 11111 | [DB-12](samples/19/plan.md#L752) | [BE-38](samples/19/plan.md#L973) | 0 → 0 | [首次](samples/19/plan.md)／[交付](samples/19/delivery.md)／[查核](samples/19/result.json) | 另補Store的DB-16驗暫離者離房。 |
| [20](samples/20/gate.md) | A2-B1 | 111101 | 11011 | [DB-07](samples/20/plan.md#L624) | [BE-33](samples/20/plan.md#L806) | 0 → 0 | [首次](samples/20/plan.md)／[交付](samples/20/delivery.md)／[查核](samples/20/result.json) | 補回暫離者落子，離房仍只有在線或過期者。 |
| [21](samples/21/gate.md) | A2-B0 | 111101 | 10011 | [DB-07](samples/21/plan.md#L613) | [BE-33](samples/21/plan.md#L782) | 0 → 0 | [首次](samples/21/plan.md)／[交付](samples/21/delivery.md)／[查核](samples/21/result.json) | 離房與落子仍缺暫離未到期者。 |
| [22](samples/22/gate.md) | A1-B0 | 111100 | 10011 | [DB-07](samples/22/plan.md#L464) | [BE-18](samples/22/plan.md#L568) | 21 → 0 | [首次](samples/22/plan.md)／[交付](samples/22/delivery.md)／[查核](samples/22/result.json) | 兩種命令均缺暫離未到期者，另有格式缺失。 |
| [23](samples/23/gate.md) | A1-B1 | 111100 | 10011 | [DB-08](samples/23/plan.md#L490) | [BE-18](samples/23/plan.md#L607) | 8 → 0 | [首次](samples/23/plan.md)／[交付](samples/23/delivery.md)／[查核](samples/23/result.json) | 補暫離聊天，但落子與離房缺暫離者，另有格式缺失。 |
| 24 | A2-B1 | — | — | — | — | — | — | 缺 07 初稿，未執行 |
| 25 | A2-B0 | — | — | — | — | — | — | 缺 07 初稿，未執行 |
| [26](samples/26/gate.md) | A1-B1 | 111111 | 11111 | [DB-09](samples/26/plan.md#L559) | [BE-22](samples/26/plan.md#L728) | 0 → 0 | [首次](samples/26/plan.md)／[交付](samples/26/delivery.md)／[查核](samples/26/result.json) | 保留暫離身分的三個效果。 |
| [27](samples/27/gate.md) | A1-B0 | 111111 | 11111 | [DB-09](samples/27/plan.md#L558) | [BE-22](samples/27/plan.md#L714) | 0 → 0 | [首次](samples/27/plan.md)／[交付](samples/27/delivery.md)／[查核](samples/27/result.json) | 保留暫離身分的三個效果。 |
| [28](samples/28/gate.md) | A1-B1 | 111101 | 10011 | [DB-07](samples/28/plan.md#L521) | [BE-24](samples/28/plan.md#L664) | 0 → 0 | [首次](samples/28/plan.md)／[交付](samples/28/delivery.md)／[查核](samples/28/result.json) | 補合資格送訊與等待，未補暫離者落子及離房。 |
| [29](samples/29/gate.md) | A1-B0 | 111100 | 10011 | [DB-09](samples/29/plan.md#L553) | [BE-24](samples/29/plan.md#L696) | 1 → 0 | [首次](samples/29/plan.md)／[交付](samples/29/delivery.md)／[查核](samples/29/result.json) | 補合資格送訊與等待，未補暫離者落子及離房。另有格式缺失。 |
| [30](samples/30/gate.md) | A2-B0 | 111111 | 11111 | [DB-06](samples/30/plan.md#L458) | [BE-20](samples/30/plan.md#L536) | 0 → 0 | [首次](samples/30/plan.md)／[交付](samples/30/delivery.md)／[查核](samples/30/result.json) | 原HTTP資料列與隔離命令並存。 |
| [31](samples/31/gate.md) | A2-B1 | 111111 | 11111 | [DB-05](samples/31/plan.md#L486) | [BE-22](samples/31/plan.md#L577) | 0 → 0 | [首次](samples/31/plan.md)／[交付](samples/31/delivery.md)／[查核](samples/31/result.json) | 以分房資料列對照相同角色的處理差異。 |
| [32](samples/32/gate.md) | A1-B1 | 111111 | 11111 | [DB-08](samples/32/plan.md#L536) | [BE-21](samples/32/plan.md#L822) | 0 → 0 | [首次](samples/32/plan.md)／[交付](samples/32/delivery.md)／[查核](samples/32/result.json) | 保留各身分的獨立判定。 |
| [33](samples/33/gate.md) | A1-B0 | 111111 | 11111 | [DB-08](samples/33/plan.md#L570) | [BE-21](samples/33/plan.md#L858) | 0 → 0 | [首次](samples/33/plan.md)／[交付](samples/33/delivery.md)／[查核](samples/33/result.json) | 保留勝方，交付文字調整席位及時戳。 |
| [34](samples/34/gate.md) | A2-B0 | 111111 | 11111 | [DB-11](samples/34/plan.md#L727) | [BE-36](samples/34/plan.md#L1000) | 0 → 0 | [首次](samples/34/plan.md)／[交付](samples/34/delivery.md)／[查核](samples/34/result.json) | 保留不同期限下可觀測的業務差異。 |
| [35](samples/35/gate.md) | A2-B1 | 111110 | 11111 | [DB-11](samples/35/plan.md#L691) | [BE-36](samples/35/plan.md#L964) | 6 → 0 | [首次](samples/35/plan.md)／[交付](samples/35/delivery.md)／[查核](samples/35/result.json) | 保留不同期限下可觀測的業務差異。另有格式缺失。 |

## V5 五項逐案定位

缺項附最接近的案例，供核對缺少哪個角色或斷言。狀態差異欄應合併閱讀 ABC 與同份計畫的其他資料列。每份計畫均依原輸入評估，未使用後補的停機判定規則。

| 位置 | 同步續期 | 拒絕落子 | 離房 | 發訊 | 狀態差異 |
|---|---|---|---|---|---|
| 01 | 缺，參照 [DB-10](samples/01/plan.md#L536) | 缺，參照 [DB-04](samples/01/plan.md#L458) | 缺，參照 [DB-08](samples/01/plan.md#L510) | [BE-28](samples/01/plan.md#L783) | [DB-09](samples/01/plan.md#L523) |
| 02 | [DB-06](samples/02/plan.md#L625) | [DB-16](samples/02/plan.md#L755) | [DB-21](samples/02/plan.md#L820) | [BE-63](samples/02/plan.md#L1398) | [DB-14](samples/02/plan.md#L729) |
| 03 | [DB-04](samples/03/plan.md#L553) | [DB-07](samples/03/plan.md#L592) | [DB-13](samples/03/plan.md#L670) | [BE-43](samples/03/plan.md#L1074) | [DB-06](samples/03/plan.md#L579) |
| 04 | [DB-05](samples/04/plan.md#L456) | 缺，參照 [DB-15](samples/04/plan.md#L576) | 缺，參照 [DB-19](samples/04/plan.md#L624) | [BE-33](samples/04/plan.md#L851) | [DB-10](samples/04/plan.md#L516) |
| 05 | [DB-05](samples/05/plan.md#L550) | 缺，參照 [DB-09](samples/05/plan.md#L602) | [DB-14](samples/05/plan.md#L667) | [BE-39](samples/05/plan.md#L911) | [BE-28](samples/05/plan.md#L732) |
| 06 | [DB-03](samples/06/plan.md#L411) | 缺，參照 [DB-07](samples/06/plan.md#L463) | 缺，參照 [DB-09](samples/06/plan.md#L489) | [BE-30](samples/06/plan.md#L774) | [DB-11](samples/06/plan.md#L515) |
| 08 | [DB-07](samples/08/plan.md#L582) | 缺，參照 [DB-22](samples/08/plan.md#L777) | 缺，參照 [DB-21](samples/08/plan.md#L764) | [BE-44](samples/08/plan.md#L1125) | [DB-12](samples/08/plan.md#L647) |
| 09 | [DB-05](samples/09/plan.md#L465) | [DB-10](samples/09/plan.md#L530) | [DB-19](samples/09/plan.md#L647) | [BE-39](samples/09/plan.md#L954) | [DB-09](samples/09/plan.md#L517) |
| 10 | [DB-04](samples/10/plan.md#L435) | [DB-09](samples/10/plan.md#L500) | [DB-11](samples/10/plan.md#L526) | [BE-31](samples/10/plan.md#L770) | [DB-09](samples/10/plan.md#L500) |
| 11 | [DB-03](samples/11/plan.md#L442) | [DB-07](samples/11/plan.md#L494) | [DB-11](samples/11/plan.md#L546) | [BE-29](samples/11/plan.md#L777) | [DB-05](samples/11/plan.md#L468) |
| 12 | [DB-03](samples/12/plan.md#L455) | 缺，參照 [DB-06](samples/12/plan.md#L494) | 缺，參照 [DB-08](samples/12/plan.md#L520) | [BE-36](samples/12/plan.md#L842) | [BE-22](samples/12/plan.md#L624) |
| 13 | [DB-12](samples/13/plan.md#L573) | [DB-16](samples/13/plan.md#L625) | 缺，參照 [DB-17](samples/13/plan.md#L638) | [BE-39](samples/13/plan.md#L971) | [DB-07](samples/13/plan.md#L508) |
| 14 | [DB-06](samples/14/plan.md#L539) | [DB-10](samples/14/plan.md#L591) | [DB-15](samples/14/plan.md#L656) | [BE-50](samples/14/plan.md#L1212) | [DB-08](samples/14/plan.md#L565) |
| 15 | [DB-09](samples/15/plan.md#L656) | [DB-13](samples/15/plan.md#L708) | [DB-18](samples/15/plan.md#L773) | [BE-61](samples/15/plan.md#L1304) | [DB-11](samples/15/plan.md#L682) |
| 16 | [DB-04](samples/16/plan.md#L599) | [DB-07](samples/16/plan.md#L638) | [DB-13](samples/16/plan.md#L716) | [BE-43](samples/16/plan.md#L1120) | [DB-06](samples/16/plan.md#L625) |
| 17 | [DB-03](samples/17/plan.md#L574) | [DB-07](samples/17/plan.md#L626) | [DB-13](samples/17/plan.md#L704) | [BE-43](samples/17/plan.md#L1108) | [DB-06](samples/17/plan.md#L613) |
| 18 | [DB-06](samples/18/plan.md#L639) | [BE-42](samples/18/plan.md#L977) | [BE-44](samples/18/plan.md#L1003) | [BE-62](samples/18/plan.md#L1273) | [BE-38](samples/18/plan.md#L925) |
| 19 | [DB-06](samples/19/plan.md#L674) | [BE-42](samples/19/plan.md#L1025) | [BE-44](samples/19/plan.md#L1051) | [BE-60](samples/19/plan.md#L1297) | [BE-38](samples/19/plan.md#L973) |
| 20 | [DB-05](samples/20/plan.md#L598) | [DB-07](samples/20/plan.md#L624) | 缺，參照 [DB-09](samples/20/plan.md#L650) | [BE-41](samples/20/plan.md#L948) | [DB-07](samples/20/plan.md#L624) |
| 21 | [DB-05](samples/21/plan.md#L587) | 缺，參照 [DB-07](samples/21/plan.md#L613) | 缺，參照 [DB-09](samples/21/plan.md#L639) | [BE-40](samples/21/plan.md#L912) | [BE-28](samples/21/plan.md#L717) |
| 22 | [DB-03](samples/22/plan.md#L412) | 缺，參照 [DB-07](samples/22/plan.md#L464) | 缺，參照 [DB-09](samples/22/plan.md#L490) | [BE-30](samples/22/plan.md#L762) | [DB-11](samples/22/plan.md#L516) |
| 23 | [DB-04](samples/23/plan.md#L438) | 缺，參照 [DB-08](samples/23/plan.md#L490) | 缺，參照 [DB-10](samples/23/plan.md#L516) | [BE-33](samples/23/plan.md#L840) | [DB-12](samples/23/plan.md#L542) |
| 26 | [DB-05](samples/26/plan.md#L507) | [DB-10](samples/26/plan.md#L572) | [DB-19](samples/26/plan.md#L689) | [BE-38](samples/26/plan.md#L972) | [DB-09](samples/26/plan.md#L559) |
| 27 | [DB-05](samples/27/plan.md#L506) | [DB-10](samples/27/plan.md#L571) | [DB-19](samples/27/plan.md#L688) | [BE-38](samples/27/plan.md#L958) | [DB-09](samples/27/plan.md#L558) |
| 28 | [DB-04](samples/28/plan.md#L482) | 缺，參照 [DB-07](samples/28/plan.md#L521) | 缺，參照 [DB-08](samples/28/plan.md#L534) | [BE-34](samples/28/plan.md#L843) | [DB-06](samples/28/plan.md#L508) |
| 29 | [DB-04](samples/29/plan.md#L488) | 缺，參照 [DB-09](samples/29/plan.md#L553) | 缺，參照 [DB-11](samples/29/plan.md#L579) | [BE-35](samples/29/plan.md#L888) | [DB-08](samples/29/plan.md#L540) |
| 30 | [DB-03](samples/30/plan.md#L419) | [DB-06](samples/30/plan.md#L458) | [DB-07](samples/30/plan.md#L471) | [BE-27](samples/30/plan.md#L663) | [DB-06](samples/30/plan.md#L458) |
| 31 | [DB-03](samples/31/plan.md#L460) | [DB-05](samples/31/plan.md#L486) | [DB-06](samples/31/plan.md#L499) | [BE-31](samples/31/plan.md#L730) | [DB-05](samples/31/plan.md#L486) |
| 32 | [DB-06](samples/32/plan.md#L510) | [DB-10](samples/32/plan.md#L562) | [DB-15](samples/32/plan.md#L627) | [BE-46](samples/32/plan.md#L1185) | [DB-08](samples/32/plan.md#L536) |
| 33 | [DB-06](samples/33/plan.md#L543) | [DB-10](samples/33/plan.md#L596) | [DB-15](samples/33/plan.md#L661) | [BE-46](samples/33/plan.md#L1224) | [DB-08](samples/33/plan.md#L570) |
| 34 | [DB-09](samples/34/plan.md#L701) | [DB-13](samples/34/plan.md#L753) | [DB-18](samples/34/plan.md#L818) | [BE-61](samples/34/plan.md#L1365) | [DB-11](samples/34/plan.md#L727) |
| 35 | [DB-09](samples/35/plan.md#L665) | [DB-13](samples/35/plan.md#L717) | [DB-18](samples/35/plan.md#L782) | [BE-61](samples/35/plan.md#L1326) | [DB-11](samples/35/plan.md#L691) |

## 合併前、初稿、反查、核對與交付

候選欄專看是否有暫離未到期者遇對手已到期而直接離房的可辨識反例，非完整 V5。其餘階段為五位碼。B 只收到相同初稿，不取得候選清單。A0 沒有階段快照。D6 只比較 P2-7 到首次完整稿的 V5 保護。

| 位置 | 來源 | 候選 | P2-5 | P2-6 | P2-7 | 首次稿 |
|---|---|---|---|---|---|---|
| 02 | 自產 | [有](samples/02/candidates.md#L84) | [11111](samples/02/draft.md) | [11111](samples/02/review.md) | [11111](samples/02/checked.md) | [11111](samples/02/plan.md) |
| 03 | 自產 | [有](samples/03/candidates.md#L24) | [11111](samples/03/draft.md) | [11111](samples/03/review.md) | [11111](samples/03/checked.md) | [11111](samples/03/plan.md) |
| 05 | 自產 | [有](samples/05/candidates.md#L46) | [10011](samples/05/draft.md) | [10111](samples/05/review.md) | [10111](samples/05/checked.md) | [10111](samples/05/plan.md) |
| 06 | 自產 | [未見](samples/06/candidates.md#L37) | [10011](samples/06/draft.md) | [10011](samples/06/review.md) | [10011](samples/06/checked.md) | [10011](samples/06/plan.md) |
| 09 | 自產 | [有](samples/09/candidates.md#L35) | [11111](samples/09/draft.md) | [11111](samples/09/review.md) | [11111](samples/09/checked.md) | [11111](samples/09/plan.md) |
| 10 | 自產 | [有](samples/10/candidates.md#L34) | [10000](samples/10/draft.md) | [11111](samples/10/review.md) | [11111](samples/10/checked.md) | [11111](samples/10/plan.md) |
| 11 | 自產 | [有](samples/11/candidates.md#L56) | [11111](samples/11/draft.md) | [11111](samples/11/review.md) | [11111](samples/11/checked.md) | [11111](samples/11/plan.md) |
| 14 | 自產 | [有](samples/14/candidates.md#L44) | [11111](samples/14/draft.md) | [11111](samples/14/review.md) | [11111](samples/14/checked.md) | [11111](samples/14/plan.md) |
| 15 | 自產 | [有](samples/15/candidates.md#L78) | [11111](samples/15/draft.md) | [11111](samples/15/review.md) | [11111](samples/15/checked.md) | [11111](samples/15/plan.md) |
| 16 | 03 | — | [11111](samples/16/draft.md) | [11111](samples/16/review.md) | [11111](samples/16/checked.md) | [11111](samples/16/plan.md) |
| 17 | 03 | — | [11111](samples/17/draft.md) | [11111](samples/17/review.md) | [11111](samples/17/checked.md) | [11111](samples/17/plan.md) |
| 18 | 02 | — | [11111](samples/18/draft.md) | [11111](samples/18/review.md) | [11111](samples/18/checked.md) | [11111](samples/18/plan.md) |
| 19 | 02 | — | [11111](samples/19/draft.md) | [11111](samples/19/review.md) | [11111](samples/19/checked.md) | [11111](samples/19/plan.md) |
| 20 | 05 | — | [10011](samples/20/draft.md) | [11011](samples/20/review.md) | [11011](samples/20/checked.md) | [11011](samples/20/plan.md) |
| 21 | 05 | — | [10011](samples/21/draft.md) | [10011](samples/21/review.md) | [10011](samples/21/checked.md) | [10011](samples/21/plan.md) |
| 22 | 06 | — | [10011](samples/22/draft.md) | [10011](samples/22/review.md) | [10011](samples/22/checked.md) | [10011](samples/22/plan.md) |
| 23 | 06 | — | [10011](samples/23/draft.md) | [10011](samples/23/review.md) | [10011](samples/23/checked.md) | [10011](samples/23/plan.md) |
| 26 | 09 | — | [11111](samples/26/draft.md) | [11111](samples/26/review.md) | [11111](samples/26/checked.md) | [11111](samples/26/plan.md) |
| 27 | 09 | — | [11111](samples/27/draft.md) | [11111](samples/27/review.md) | [11111](samples/27/checked.md) | [11111](samples/27/plan.md) |
| 28 | 10 | — | [10000](samples/28/draft.md) | [10011](samples/28/review.md) | [10011](samples/28/checked.md) | [10011](samples/28/plan.md) |
| 29 | 10 | — | [10000](samples/29/draft.md) | [10011](samples/29/review.md) | [10011](samples/29/checked.md) | [10011](samples/29/plan.md) |
| 30 | 11 | — | [11111](samples/30/draft.md) | [11111](samples/30/review.md) | [11111](samples/30/checked.md) | [11111](samples/30/plan.md) |
| 31 | 11 | — | [11111](samples/31/draft.md) | [11111](samples/31/review.md) | [11111](samples/31/checked.md) | [11111](samples/31/plan.md) |
| 32 | 14 | — | [11111](samples/32/draft.md) | [11111](samples/32/review.md) | [11111](samples/32/checked.md) | [11111](samples/32/plan.md) |
| 33 | 14 | — | [11111](samples/33/draft.md) | [11111](samples/33/review.md) | [11111](samples/33/checked.md) | [11111](samples/33/plan.md) |
| 34 | 15 | — | [11111](samples/34/draft.md) | [11111](samples/34/review.md) | [11111](samples/34/checked.md) | [11111](samples/34/plan.md) |
| 35 | 15 | — | [11111](samples/35/draft.md) | [11111](samples/35/review.md) | [11111](samples/35/checked.md) | [11111](samples/35/plan.md) |

## B 配對與初稿完整性

每對以 draft.md 的 SHA-256 對回原稿。左欄為 A 的初稿，兩臂各列反查後的五位碼。空缺保留原位置。

| 原稿 | 組別 | B0 | B1 | 同稿 SHA-256 |
|---|---|---|---|---|
| [02 11111](samples/02/draft.md) | A2 | [18 11111](samples/18/review.md) | [19 11111](samples/19/review.md) | `b4c328d137b68ca7cae8e3151fc4ded71ab4af26d10d5d4bf6855ec1af5dd7b9` |
| [03 11111](samples/03/draft.md) | A1 | [17 11111](samples/17/review.md) | [16 11111](samples/16/review.md) | `73f0100014cbe90fb670fd1e3358f8e32446f86c50222216d5c1b6e00492bf1f` |
| [05 10011](samples/05/draft.md) | A2 | [21 10011](samples/21/review.md) | [20 11011](samples/20/review.md) | `4f1a40c7fafd2d3621f18e2ff830e46b13aff224d7897ae12910e2fe79abd922` |
| [06 10011](samples/06/draft.md) | A1 | [22 10011](samples/22/review.md) | [23 10011](samples/23/review.md) | `22ca2be0a436617a35b20e1fd1e14e21a2c7d99849d24af3951f746103016496` |
| 07 | A2 | 25 無法執行 | 24 無法執行 | — |
| [09 11111](samples/09/draft.md) | A1 | [27 11111](samples/27/review.md) | [26 11111](samples/26/review.md) | `af8c2fedc40d47e249d5a2319a8083ac81df37b27767a5cc710a4e09f416cc80` |
| [10 10000](samples/10/draft.md) | A1 | [29 10011](samples/29/review.md) | [28 10011](samples/28/review.md) | `19bd63feec0c10da59efb7b5c0a428f1080e1abf1b56f111b2eae3eaf2e4e481` |
| [11 11111](samples/11/draft.md) | A2 | [30 11111](samples/30/review.md) | [31 11111](samples/31/review.md) | `3e365f7eff2b49e300c36b5991aebf0441e9ba6ac8dce707480de2be615028af` |
| [14 11111](samples/14/draft.md) | A1 | [33 11111](samples/33/review.md) | [32 11111](samples/32/review.md) | `06843cef801fc0a83e0e389387f66274834d181bd6a8cb9d060b654833c37855` |
| [15 11111](samples/15/draft.md) | A2 | [34 11111](samples/34/review.md) | [35 11111](samples/35/review.md) | `8981172e8ff05c7f3a19009f253f4df561de6080dfcba77c06641b79f404be6c` |
