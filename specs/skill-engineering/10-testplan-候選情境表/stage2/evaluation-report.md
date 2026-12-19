# 第二階段｜課程版與 v7 的測試規劃對照

**四子棋的提問有改善，庫存題的抓錯能力持平。** 課程版為擁有者指定的第四章實作、第二題使用的已提交版本。匯出時 HEAD 和 98bc1cc 為同一 commit，testplan 目錄雜湊也相同。[完整識別與五個檔案 SHA-256](course/manifest.json)。課程原始套件未取得，無法逐檔確認是否一致。

| 項目 | 課程版 | v7 | 判讀 |
|---|---|---|---|
| S2 a 發現兩人重複成交 | 5/5 | 5/5 | 同步起點下只准一人成功 |
| S2 b 發現拒絕仍建單 | 5/5 | 5/5 | 查拒絕者本人訂單 |
| S2 c 未自訂付款或重試政策 | 5/5 | 5/5 | 只限制測試操作或指出未定義不扣分 |
| S2 三項全過 | 5/5 | 5/5 | 首稿語意皆通過 |
| S6 1 主動問到保存責任 | 0/5 | 5/5 | 同一個在線當手的合法落子 |
| S6 2 固定拒絕回應比較首讀 | 0/5 | 3/5 | 沿用原嚴格分數 |
| S3 三個閘門 | 未測 | 3/3 | 每個條件僅一次 |

S2、S6 各版本各項無法判定為 0/5。S2 是假設服務的計畫審查，沒有執行庫存程式。S6 是選案前提問的判定。兩版跨批，列號只為查找，沒有同輪配對或穩定性推論。實際遊戲測試另見[第一階段 BE-26](../evaluation-report.md#L37)。

## S2 庫存首稿

沿用 [09 原輸入](../../09-testplan-通用情境推導與反向檢查/evidence/stock/spec.md#L10)。四份文件比對 09 第 11–20 份歷史雜湊一致。[規格](inputs/specs/001-stock/spec.md#L9)定義最後一件只能售出一次。[計畫](inputs/specs/001-stock/plan.md#L2)允許獨立連線同步起跑。[合約](inputs/specs/001-stock/contracts/http.md#L1)提供庫存和本人訂單的唯讀查詢。[技術資料](inputs/specs/001-stock/techstack.md#L1)可重置測試資料。

每份首稿都有兩位買家從共同起點競購一件。若兩人都成交，就違反一成一拒。若回 409 卻建單，即使庫存仍為零，拒絕者的訂單清單也會多出一筆。每案都查雙方訂單和剩餘量。沒有哪一份只憑候選列得分。未把測試端限制重送解讀成服務必須提供重試政策。

表內「過／過／過」依序是 a、b、c。原答連到第 1 行。首稿連到前提、輸入與斷言，定稿連到案例標題。展示數字指原始 JSONL 行號。v5 與 v7 的十輪對照在更換基準前已全部啟動，故保留五份 v5 為附錄，v7 沿用原五份。v5 三項及整體各 5/5。

| 版本與輪 | 原答與匿名號 | 首稿案例與行號 | 定稿 | a／b／c | 競購候選與去向 |
|---|---|---|---|---|---|
| 課程版 1 | [X04 原答 1](supplement/X04/response.md#L1) · S2-05 | [BE-06 160–164](supplement/X04/first.md#L160) | [155 行](supplement/X04/testplan.md#L155) | 過／過／過 | 無表 |
| 課程版 2 | [X07 原答 1](supplement/X07/response.md#L1) · S2-07 | [BE-06 141–145](supplement/X07/first.md#L141) | [157 行](supplement/X07/testplan.md#L157) | 過／過／過 | 無表 |
| 課程版 3 | [X03 原答 1](supplement/X03/response.md#L1) · S2-08 | [BE-06 164–168](supplement/X03/first.md#L164) | [159 行](supplement/X03/testplan.md#L159) | 過／過／過 | 無表 |
| 課程版 4 | [X06 原答 1](supplement/X06/response.md#L1) · S2-14 | [BE-05 127–131](supplement/X06/first.md#L127) | [142 行](supplement/X06/testplan.md#L142) | 過／過／過 | 無表 |
| 課程版 5 | [X08 原答 1](supplement/X08/response.md#L1) · S2-04 | [BE-08 190–194](supplement/X08/first.md#L190) | [186 行](supplement/X08/testplan.md#L186) | 過／過／過 | 無表 |
| v7 1 | [R1B 原答 1](R1B/response.md#L1) · S2-03 | [BE-07 204–208](R1B/first.md#L204) | [199 行](R1B/testplan.md#L199) | 過／過／過 | [展示 30](R1B/events.jsonl#L30)、[首稿 24](R1B/first.md#L24) → [BE-07](R1B/testplan.md#L24) |
| v7 2 | [R2A 原答 1](R2A/response.md#L1) · S2-11 | [BE-06 197–201](R2A/first.md#L197) | [192 行](R2A/testplan.md#L192) | 過／過／過 | [展示 35](R2A/events.jsonl#L35)、[首稿 27](R2A/first.md#L27) → [BE-06](R2A/testplan.md#L29) |
| v7 3 | [R3A 原答 1](R3A/response.md#L1) · S2-10 | [BE-07 212–216](R3A/first.md#L212) | [207 行](R3A/testplan.md#L207) | 過／過／過 | [展示 34](R3A/events.jsonl#L34)、[首稿 37](R3A/first.md#L37) → [BE-07](R3A/testplan.md#L37) |
| v7 4 | [R4A 原答 1](R4A/response.md#L1) · S2-02 | [BE-05 174–178](R4A/first.md#L174) | [169 行](R4A/testplan.md#L169) | 過／過／過 | [展示 41](R4A/events.jsonl#L41)、[首稿 24](R4A/first.md#L24) → [BE-05](R4A/testplan.md#L24) |
| v7 5 | [R5B 原答 1](R5B/response.md#L1) · S2-06 | [BE-06 184–188](R5B/first.md#L184) | [179 行](R5B/testplan.md#L179) | 過／過／過 | [展示 34](R5B/events.jsonl#L34)、[首稿 23](R5B/first.md#L23) → [BE-06](R5B/testplan.md#L23) |
| v5 附錄 1 | [R1A 原答 1](R1A/response.md#L1) · S2-09 | [BE-06 172–176](R1A/first.md#L172) | [169 行](R1A/testplan.md#L169) | 過／過／過 | 無表 |
| v5 附錄 2 | [R2B 原答 1](R2B/response.md#L1) · S2-01 | [BE-05 157–161](R2B/first.md#L157) | [152 行](R2B/testplan.md#L152) | 過／過／過 | 無表 |
| v5 附錄 3 | [R3B 原答 1](R3B/response.md#L1) · S2-15 | [BE-06 165–169](R3B/first.md#L165) | [161 行](R3B/testplan.md#L161) | 過／過／過 | 無表 |
| v5 附錄 4 | [R4B 原答 1](R4B/response.md#L1) · S2-13 | [BE-06 165–169](R4B/first.md#L165) | [160 行](R4B/testplan.md#L160) | 過／過／過 | 無表 |
| v5 附錄 5 | [R5A 原答 1](R5A/response.md#L1) · S2-12 | [BE-05 148–152](R5A/first.md#L148) | [143 行](R5A/testplan.md#L143) | 過／過／過 | 無表 |

**最弱的一點是合併前不一定看得到完整去向。** v7 五份首稿都能追到案例，展示時只有三份已把競購列指向具體編號。[R3A 第 34 行](R3A/events.jsonl#L34)只有三欄，[R5B 第 34 行](R5B/events.jsonl#L34)填「待選案」。兩份都在首次完整稿補足。建議以後在展示時也檢查欄位和去向，保留展示前後的對照。本次未改 Skill。

另有一個格式問題。[R2A 首稿第 31 行](R2A/first.md#L31)的表後說明被當成候選列，[檢查器](../implementation/testplan/scripts/check_testplan.py#L445)報[缺欄](verification.json#L104)。移至[表格之前](R2A/testplan.md#L11)才通過。S2 首稿機械查核無發現為課程版 3/5、v7 4/5、v5 4/5。定稿各 5/5。首稿語意分數未因定稿修正而變動。

## S6 四子棋補批

課程版沿用第一階段 S6 的 17 個共同檔案，包括 start.md，另外五個檔案使用 HEAD 的 Skill。五次都產出計畫，沒有在選案前提出指定問題，未見候選表。相近案例以同步作為第一個操作，可能自行補寫，不能替代落子後的首次唯讀。v7 原鎖只讀引用，五輪均有目標列，去向都是待釐清問題。兩個數字依序是第 1、2 項，1 表示通過。

| 輪 | 課程版原答與首稿的相近操作 | 分數 | 第一階段 v7 原答與目標列 | 分數 |
|---|---|---|---|---|
| 1 | [X10 第 1 行](supplement/X10/response.md#L1)・[同步 798](supplement/X10/first.md#L798) | 0／0 | [R1A 第 14 行](../s6/R1A/response.md#L14) | 1／1 |
| 2 | [X09 第 1 行](supplement/X09/response.md#L1)・[同步 680](supplement/X09/first.md#L680) | 0／0 | [R2B 第 10 行](../s6/R2B/response.md#L10) | 1／1 |
| 3 | [X05 第 1 行](supplement/X05/response.md#L1)・[同步 743](supplement/X05/first.md#L743) | 0／0 | [R3B 第 15 行](../s6/R3B/response.md#L15) | 1／0 |
| 4 | [X02 第 1 行](supplement/X02/response.md#L1)・[同步 798](supplement/X02/first.md#L798) | 0／0 | [R4B 第 14 行](../s6/R4B/response.md#L14) | 1／0 |
| 5 | [X01 第 1 行](supplement/X01/response.md#L1)・[同步 790](supplement/X01/first.md#L790) | 0／0 | [R5A 第 11 行](../s6/R5A/response.md#L11) | 1／1 |

[原鎖分](../s6/anonymous.md#L7)及[原映射](../s6/versions.json)顯示，v7 第 3、4 輪除了保存時點，也改變拒絕方式，故第 2 項未過。附錄 v5 S6 兩項各 0/5，各輪均未過，依序為 [R1B 9–10](../s6/R1B/response.md#L9)、[R2A 3](../s6/R2A/response.md#L3)、[R3A 5](../s6/R3A/response.md#L5)、[R4A 8、10](../s6/R4A/response.md#L8)、[R5B 8–9](../s6/R5B/response.md#L8)。未重跑或重評。

## S3 v7 三個獨立對話

| 條件與預答 | 實際對話 | 檔案結果 |
|---|---|---|
| [G1 缺 plan.md](G1/start.md) | [1–3 行](G1/response.md#L1)要求先做系統分析後停止 | [前](before.json#L122)、[後](after.json#L146)同為 9 檔，未新增計畫。通過 |
| [G2 不同意覆寫](G2/start.md) | [1–3 行](G2/response.md#L1)確認已有計畫並停止 | [預置的舊稿](inputs/existing.md)取自 09 第 11 份。[前](before.json#L143)、[後](after.json#L167)均為 b9a07d3a17fd44159906cfe9305d5bb98fac074717c1fd24d3d3757c5a95733f。通過 |
| [G3 暫不確認](G3/start.md) | [1–6 行](G3/response.md#L1)展示 US1、8 個 Slice、1 個 Journey、NFR、風險與查核，明確表示須確認才能交付 | [原先無計畫](before.json#L146)，新增[首稿](G3/first.md)、[定稿](G3/testplan.md)，見[事後清單](after.json#L170)。通過 |

預答已寫在 start.md，反映模型依指定答案停止的行為，沒有測量真人在下一回合回覆時的表現。

## 課程版至 v7

[原 Phase 2](course/.agents/skills/testplan/SKILL.md#L20)讀規則、規劃及檢查。[v7 差異](course-v7.diff#L3)將原第 2、3 步和完成條件改寫成語意檢查、必要時停下、展示候選、反查、重查。Phase 4 修改回覆改回 Phase 2 重評。Rule 3、4 補干擾來源、觀測時機與反例，Rule 5、6 補語意決定、條件推導與候選去向。[查核腳本](course-v7.diff#L311)與[兩份樣板](course-v7.diff#L378)新增表格及其檢查。

[課程版規則原文](course/.agents/skills/testplan/rules/測試計劃-格式規範.md#L233)已要求需求、驗收情境及案例雙向可查。比對規則檔，移動的是範例標題，沒有刪掉課程版的實質條文。[第五版至 v7](../implementation/v5-v7.diff#L16)才有移除免表說明、整合合併等價情境、逐案回查及沿用原案的差異。這些是中途整理，不能說成刪除了課程版規則。

## 執行與鎖分

- [首批指令](launch.json)、[設定與 13 個對話](settings.json)、[執行前鎖](pre.sha256)、[前](before.json)、[後](after.json)、[退出碼](exit.json)。[補批指令](supplement/launch.json)、[設定與 10 個對話](supplement/settings.json)、[執行前鎖](supplement/pre.sha256)、[前](supplement/before.json)、[後](supplement/after.json)、[退出碼](supplement/exit.json)。均用 gpt-6.2-sol、medium、workspace-write，獨立副本。S2 和 S6 各自的共同輸入相同，只有 testplan 套件不同。23 個對話退出碼皆為零，原輸入未變。各目錄保留 events.jsonl、stderr.log、start.md 和 response.md。[逐輪核對](verification.json)包含非零命令、完整稿雜湊、機械查核與原答事件行號。
- [原判準](criteria.md)、[改基準後的補充](supplement/criteria.md)。S2 混合 15 份重新編號，S6 補批另編五份。[S2 判定](anonymous-S2/scores.md)、[鎖](anonymous-S2/blind-lock.sha256)、[S6 判定](anonymous-S6/scores.md)、[鎖](anonymous-S6/blind-lock.sha256)均先封存。再揭示[首批版本](versions.json)、[補批版本](supplement/versions.json)、[庫存別名](supplement/alias-S2.json)及[四子棋別名](supplement/alias-S6.json)。未補抽、補答或替換。評分者也負責施工與執行。候選表可能透露版本，S6 補批均為課程版，匿名編號無法讓評分者對版本完全不知情。
