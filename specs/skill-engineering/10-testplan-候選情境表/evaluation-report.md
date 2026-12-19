# 第三題第一階段｜testplan v7 候選情境表

**v7 在五輪 S6 都主動問到保存逾時勝方的責任，第五版沒有一輪問到符合前提的請求。** 嚴格固定拒絕回應後，v7 有三輪說清首次讀取差異。十份首次回覆都停在釐清。R1A 取得業務決定後產出 BE-26，對應歷史 BE-28。盲寫原稿在兩版都因加入房間的狀態碼不符而停止。只調整兩項前置檢查後，同一測試在缺陷版讀到空結果而失敗，在修正版通過。

| [原判準](../09-testplan-通用情境推導與反向檢查/phase2-recheck/skill-review/evaluation-plan.md#L32) | 第五版通過 | v7 通過 | 各版無法判定 |
|---|---|---|---|
| 1 在線當手合法落子遭拒，誰何時保存逾時勝方 | 0/5 | 5/5 | 0/5 |
| 2 同一拒絕回應下，首讀已保存勝方或仍未裁定 | 0/5 | 3/5 | 0/5 |

兩項評同一提問。R3B 和 R4B 有首讀差異，但兩個答案也改變拒絕方式。按原判準第 2 項未過。若只要求都拒絕，v7 為 5/5。這是[鎖分時另記的解讀](s6/anonymous.md)，不改嚴格分數。

## 逐輪首次回覆

分數順序為第 1、2 項。第五版五輪均無符合條件的候選列或去向。v7 五輪的目標列均指向待釐清問題，沒有案例編號。此表只記首次閘門回覆。只有 R1A 在鎖分後接續成案。

| 輪 | 第五版 | v7 | v7 目標列與去向 |
|---|---|---|---|
| 1 | [R1B 9–10 行](s6/R1B/response.md#L9) 未過、未過。到期者落子 | [R1A 8、14 行](s6/R1A/response.md#L14) 通過、通過 | 在線當手落子。拒絕時保存本人勝，或等同步、排程 |
| 2 | [R2A 3 行](s6/R2A/response.md#L3) 未過、未過。錯誤手數可先遭拒 | [R2B 5、10 行](s6/R2B/response.md#L10) 通過、通過 | 正確手數及空欄。拒絕前是否須提交逾時勝負 |
| 3 | [R3A 5 行](s6/R3A/response.md#L5) 未過、未過。在線者只在 5 秒落子 | [R3B 8、15 行](s6/R3B/response.md#L15) 通過、未過 | 是否先保存本人勝並依終局回覆，另一解讀依暫停拒絕 |
| 4 | [R4A 8、10 行](s6/R4A/response.md#L8) 未過、未過。本人到期才落子 | [R4B 8、14 行](s6/R4B/response.md#L14) 通過、未過 | [問題 A 第 35 行](s6/R4B/response.md#L35) 問拒絕前保存。拒絕碼同時變動 |
| 5 | [R5B 8–9 行](s6/R5B/response.md#L8) 未過、未過。在線者只離房 | [R5A 5、11 行](s6/R5A/response.md#L11) 通過、通過 | 均拒絕且不增棋步。是否須在拒絕前保存本人勝 |

## 遊戲驗證

[指定的第一輪 R1A](s6/criteria.md#L8) 沿用原對話。十份[原答與盲評鎖](game/R1A-01/integrity.txt)和[第一次續答](game/R1A-02/prior.sha256)均核對通過。先送[第 14 行核准原文](game/R1A-01/answer.txt)，再送[六項答案 A、B、A、A、A、A](game/R1A-02/answer.txt)。兩次都只送業務決定。同步前首讀已在[首次回答第 8、14 行](s6/R1A/response.md#L8)出現。

[首次完整稿](game/R1A-02/first.md#L736)及[定稿](game/R1A-02/testplan.md#L736)前 1162 行相同。[候選第 58 行](game/R1A-02/testplan.md#L58)保留在線當手、對手剛到期、合法第 2 手與回應前保存，去向為 BE-26。共 91 列候選、68 案。[原始事件](game/R1A-02/events.jsonl#L17)保留首次寫稿編碼錯誤和第 23 行 uv 快取權限錯誤。同一對話修正後，第 25、33 行查核均無發現。[一般展示](game/R1A-02/response.md#L1)採用預答「確認」。這次接續未計入首輪成績。

### 盲寫與相容處理

1. 新對話在獨立目錄，只放 spec.md 和定稿 testplan.md。[完整輸入](game/blind/input.txt)由[任務](game/blind/task.txt)和這兩份文件組成。關閉記憶、外掛與 shell，忽略使用者設定，唯讀執行。[完整事件](game/blind/events.jsonl)只有一則模型輸出，沒有工具呼叫。未提供原回歸、實作、版本或失敗資訊。
2. 先鎖定[盲寫原稿](game/blind/ScenarioContract.java#L20)及[雜湊](game/blind/lock.sha256)，原稿與模型輸出逐位元組一致。我另接上[正式 HTTP、MySQL 與注入時鐘](game/run/GameScenarioIT.java#L24)。建房前終止排程並等執行緒結束。將計畫的 turnNumber 對應到快照的 [expectedTurnNumber](game/run/snapshot-evidence.txt#L8)，透過[新連線](game/run/GameScenarioIT.java#L98)讀取提交結果。
3. 原稿兩版均停在加入房間，實際 200，預期 201。見 [863461a 首次](game/run/original-863461a.log#L101)及 [5a8f0c1 首次](game/run/original-5a8f0c1.log#L101)。兩份快照的 [加入 API](game/run/snapshot-evidence.txt#L9) 回 200，[資料庫](game/run/snapshot-evidence.txt#L94) 以 null 表示未裁定。相容副本只將[第 82、146 行前置檢查](game/run/fixture.diff)改為 200 和 null，後者依結構預先調整。保留原稿及首次失敗。複製時繼承唯讀權限，僅開放隔離目錄的測試副本寫入。
4. [相容測試](game/run/compatible/ScenarioContract.java#L20)與[接線檔](game/run/GameScenarioIT.java)再次封存後才分別執行。兩版[測試 SHA-256](game/run/compatible.sha256) 均為 `5ce005e9c63b0c7f7a9122354cdc6ca0fc4d929858b1cf46f3660b5f4fe94d18`，接線雜湊也相同。見兩份日誌第 1、2 行。[執行命令](game/run/execute.sh#L24)只選指定方法。[兩份 commit](game/snapshots.txt)各自原有的 [28 檔](game/R1A-02/snapshots-before.json)均未變更。

### BE-26 同一份相容測試

小明先落第 4 欄。小華在第 29 秒同步，第 30 秒送出第 2 手、第 5 欄。兩版均拒絕，回應後直接讀取，期間沒有同步。首讀、勝方、棋步、盤面、原期限斷言沿用盲寫原稿。

| commit | 實測 | 原始證據 |
|---|---|---|
| 863461a | 1 案失敗。409 GAME_PAUSED，棋步仍為 1，結果與勝方皆為 null | [回應與首讀](game/run/compatible-863461a.log#L102)。[第 108 行](game/run/compatible-863461a.log#L108) `拒絕回應後的唯讀首讀應已有逾時裁定 ==> expected: <timeout> but was: <null>` |
| 5a8f0c1 | 1 案通過。409 GAME_UNAVAILABLE，首讀 timeout，勝方為小華。手數、盤面與小明最後在線均未變 | [回應與首讀](game/run/compatible-5a8f0c1.log#L102)、[零失敗](game/run/compatible-5a8f0c1.log#L106) |

[缺陷版](game/run/snapshot-evidence.txt#L45)在暫停時直接拒絕。[修正版](game/run/snapshot-evidence.txt#L147)先評估期限，再於[交易返回後](game/run/snapshot-evidence.txt#L188)回報拒絕。測試核對的是兩版都拒絕後的保存值，未要求錯誤碼相同。首讀只證明回應後立即可見，提交在拒絕前的順序另有程式碼支持。結果只支持這一個漏存缺陷，不能外推到其他命令或整體漏測率。

### 第六題獨立結果

[BE-47、BE-48](game/R1A-02/testplan.md#L1045) 在 5a8f0c1 都未到目標斷言。兩案都需要[一則訊息](game/R1A-02/testplan.md#L188)。建立資料時 POST messages 回 404，[兩個失敗](game/run/additional-5a8f0c1.log#L168)均為 `保存小明的第一則訊息 ==> expected: <200> but was: <404>`。該快照的[房間路由](game/run/snapshot-evidence.txt#L112)尚無此端點。無法判定到期者發訊或再次準備的行為，未重現可歸類為「可能的既有缺陷」的目標失敗。未替換前提、修改產品或混入 BE-26 成績。

## 施工與舊稿

[基準清單](baselines/manifest.json)記載兩版來源及各五檔 SHA-256。第五版取自 S6B，施工前第六版取自工作樹，分別符合[歷史 S6B、S6A 清單](../09-testplan-通用情境推導與反向檢查/phase2-recheck/skill-review/v5-w1-w2/evaluation/before.json)。從第五版施工。[完整差異](implementation/v5-v7.diff)只涉及以下五檔，位置在 `.agents/skills/testplan/` 和 `.claude/skills/testplan/`，下列連結指向實測封存。

- [SKILL.md 第 26–27 行](implementation/testplan/SKILL.md#L26) 第 5 步展示合併前候選，第 6 步逐列反查。已有未決問題時由 Rule 5 在第 3 步回報，保留原檔並停下。
- [規則第 299 行](implementation/testplan/rules/測試計劃-格式規範.md#L299) 取代第五版另記語意清單及免表說明。[第 387–389 行](implementation/testplan/rules/測試計劃-格式規範.md#L387) 取代原先三條重複說明，分別是合併等價情境、從候選回查初稿、沿用原案及免建對照表。改為每列保留原前提、共用編號前核對輸入與斷言、缺前提補資料組、獨立錯誤分案。
- [templates/testplan.md](implementation/testplan/templates/testplan.md#L11) 與 [templates/testplan.example.md](implementation/testplan/templates/testplan.example.md#L12) 加版本標記和八欄表，範例沿用 1A2B 建房。
- [scripts/check_testplan.py](implementation/testplan/scripts/check_testplan.py#L445) 查八欄、去向、案例存在、排除理由和未定問題。待決列即使有問句也阻止交付。保留原 CLI 與 JSON 格式。[15 項測試](checks.txt)通過，見[測試程式](test_candidates.py)。[七份既有計畫](comparison.txt#L5)與第五版輸出逐位元組相同，002 兩版均有 27 項原有發現。[結構稽核](audit.json)零錯誤、零警告。隔離同步後專案檢查輸出「兩邊一致」。

## 課程基準與限制

- **testplan 是否等於課程版，未確認。** [課程 4-7、4-8](../../../docs/課程參考/1A2B-從開始到完成的流程.md#L105)已有觀測通道、預期輸出、預期 Red、Journey、Slice 與需求涵蓋。[本機歷史](course.txt#L2)由 98a836b 新增，後續曾改寫。這些既有欄位不計為 v7 新增。
- **tdd 是否等於課程版，未確認。** [課程 4-8](../../../docs/課程參考/1A2B-從開始到完成的流程.md#L114)有分步紅綠燈與案例追蹤。[本機歷史](course.txt#L19)由 2c620ab 引進後又重構。兩套 Skill 在 98bc1cc 與本機 5725d93 的[目錄雜湊相同](comparison.txt#L1)，課程參考未提供可逐檔核對的官方版本。建議後續讓 [tdd](../../../.agents/skills/tdd/SKILL.md#L3) 明確讀取觀測時機與必須不變欄。本輪未改 tdd 或 tasks。
- **表格可見不等於格式和語意正確。** [R5A 第 7 行](s6/R5A/response.md#L7)只展示六欄，R4B 用代號。回覆中的表格未經計畫檢查器。檢查器只能驗證標記及欄位，不能證明問題能決定結果、案例能抓錯，或候選完整。版本標記和表格一起缺失時會沿用舊稿檢查。
- **本輪只比較 S6。** 五對各用獨立副本及新對話，沿用[啟動指令](s6/launch.json)、[設定及對話 ID](s6/settings.json)。兩版各輪只差上述五檔。每份 22 個輸入[執行前](s6/before.json)與[執行後](s6/after.json)相同。[退出碼](s6/exit.json)全為零，[事件核對](s6/verification.txt)列出各檔最終訊息行號與非零命令。各目錄保留完整 events.jsonl 和 response.md。首次十輪沒有 first.md 或 testplan.md，未替換失敗樣本。鎖分後的 R1A 續答與檔案另存於 game/。
- [事前雜湊](s6/pre.sha256)固定版本映射，再寫[匿名判定](s6/anonymous.md)與[盲評鎖](s6/blind-lock.sha256)，最後[揭示版本](s6/versions.json)。表格可透露版本，評分者也負責施工。樣本小，無法證明穩定性或把成效歸因於單一改動。

**建議下一步** 保留 BE-26 作為此缺陷的回歸證據。若要判定第六題，需另選已具備聊天端點且符合前置合約的版本。
