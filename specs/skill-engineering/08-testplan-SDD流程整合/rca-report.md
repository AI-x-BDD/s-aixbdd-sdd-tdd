# 根因報告：testplan、tasks、tdd、implement－SDD 流程整合

- 紀錄目錄：`specs/skill-engineering/08-testplan-SDD流程整合/`
- 確認紀錄：使用者回覆「驗收條件 E1～E25 正確完整，適用範圍都是通用；同意根因 R1～R8；推定的 E6、E9、E10、E15、E17、E19、E22、E25 全部保留；E24 選 (a)：implement 在每個 /tdd 任務以 tasks_state.py check 打勾之後 commit，一個 commit 包含本任務的程式或測試修改與 tasks.md 的打勾；[非 TDD] 任務不 commit」。E24 由推定改為本次
- 問題證據：本次對話上下文（使用者訊息「希望放進去之後，SDD 流程會長這樣：/s-specify → /technical-research → /system-analysis → /testplan → /tasks → /implement」與機制 1～4；Clarify Round 1、2 的回覆「1-1、2-1、3-1」「4-1、5-1、6-1」；對 Artifact Example 的回覆「同意」）；使用者同意的 Artifact Example `testplan.example.draft.md`、`tasks.example.draft.md`（本目錄，使用者沒有修改）；`.agents/skills/testplan/SKILL.md`、`rules/測試計劃-格式規範.md`、`templates/testplan.md`、`scripts/check_testplan.py`；`.agents/skills/tasks/SKILL.md`、`rules/任務清單-格式規範.md`、`scripts/check_tasks.py`；`.agents/skills/tdd/SKILL.md`、`rules/測試撰寫-格式規範.md`；`.agents/skills/implement/SKILL.md`、`rules/任務實作-格式規範.md`、`rules/任務驗證-格式規範.md`、`scripts/tasks_state.py`；`.agents/skills/notification-plan/SKILL.md`；使用者記憶 `tdd-commit-each-step`

## 1. 使用者回報的問題

使用者新建了 `testplan` 與 `tdd`，但兩者還沒有接進 SDD 流程。使用者要的流程是 `s-specify` → `technical-research` → `system-analysis` → `testplan` → `tasks` → `implement`，並要求：

1. `testplan` 不再自己做系統規劃，只依上游的系統分析結果制定測試計劃，以 User Story 為基本單位。
2. `tasks` 嚴格依 `testplan.md` 切分每個 User Story 的任務；每個開發任務都對應 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 其中一個步驟。
3. `implement` 遇到 `/tdd` 步驟的任務時，觸發 `tdd`，並明確告知要執行哪一個步驟。
4. `testplan` 除了 FR，也要充分考慮 NFR 的實現。

兩輪 clarify 的決定：每個案例拆紅燈、綠燈、重構三個任務（1-1）；Setup 與 Polish 標 `[非 TDD]`，Foundational 只放環境，共用程式由第一個需要它的綠燈任務建立（2-1）；每條 NFR 都有涵蓋方式，可斷言的寫成 TDD Slice，統計量測寫成 NFR 驗證案例，新增「NFR 涵蓋」表（3-1）；`tdd` 與 `implement` 一起改（4-1）；User Story 依依賴關係決定開發順序（5-1）；每個 User Story 恰好一條 Acceptance Journey，排在後端 Slice 之後、前端 Slice 之前（6-1）。Artifact Example 的審閱點 C、E、J、L、M、N 依草稿設計。

## 2. 驗收條件

| 編號 | 驗收條件 | 來源 | 適用範圍 | 驗收情境 |
| ---- | -------- | ---- | -------- | -------- |
| E1 | 目標 spec 目錄沒有 `plan.md` 時，`testplan` 停止並請使用者先執行 `system-analysis`，不讀程式碼盤點介面；「待開發系統介面」只列 `plan.md`「系統介面盤點」的編號，每列的「斷言來源」指向 contracts、data、ui 或 notification 的部位 | 本次 | 通用 | S1、S4 |
| E2 | `testplan.md` 有「開發順序」段，列出每個 User Story 的順序、依賴的 User Story 與理由；排在後面的 User Story 才能依賴前面的 User Story | 本次 | 通用 | S1 |
| E3 | 「測試案例」段依「開發順序」為每個 User Story 寫一節，節首寫出涵蓋需求與驗證 Independent Test 的 Journey；每個案例恰好屬於一個 User Story 節；案例編號跨 User Story 連續 | 本次 | 通用 | S1 |
| E4 | 每個 User Story 節恰好有一個 Acceptance Journey；節內案例依序為資料庫 TDD Slice、後端 TDD Slice、Acceptance Journey、前端 TDD Slice、NFR 驗證（沒有的類別略過） | 本次 | 通用 | S1 |
| E5 | 「NFR 涵蓋」表列出 spec.md 的每條 NFR，每列寫出涵蓋方式與案例編號，或不納入的理由；可以寫成斷言的 NFR 至少被一個 TDD Slice 或 Journey 的預期輸出斷言；不能放進 red → green 的 NFR 寫成類型為「NFR 驗證」的案例，案例有量測步驟、觀測通道、以數值表示的通過門檻與執行時機 | 本次 | 通用 | S1 |
| E6 | 「Fixtures」表有「最早可用」欄；每個案例引用的 Fixture，最早可用的位置在該案例之前 | 推定 | 通用 | S1 |
| E7 | 案例欄位、seam、斷言來源、需求涵蓋、環境與 Fixture 的既有要求（測試計劃規則 Rule 3～8）在新格式下仍然成立，`check_testplan.py` 的 `findings` 為空 | 既有 | 通用 | S1 |
| E8 | 使用者明確確認 `testplan.md` 前，`testplan` 不回報可交給下一步；確認後回報下一步是 `tasks` | 既有 | 通用 | S1 |
| E9 | 目標 spec 目錄有 `notification/plan.md` 時，`testplan` 讀取它，通知介面的案例以它為斷言來源 | 推定 | 通用 | S1 |
| E10 | 目標 spec 目錄沒有 `testplan.md` 時，`tasks` 的產生模式停止並請使用者先執行 `testplan` | 推定 | 通用 | S6 |
| E11 | User Story Phase 依 `testplan.md`「開發順序」排列；Phase 標題保留 spec 的 Priority 並寫出開發順序；🎯 MVP 標在開發順序第 1 的 User Story | 本次 | 通用 | S2 |
| E12 | User Story Phase 中，`testplan.md` 的每個 TDD Slice 與 Acceptance Journey 恰好對應三個相鄰任務：`/tdd 紅燈 <案例編號>`、`/tdd 綠燈 <案例編號>`、`/tdd 重構 <案例編號>`，順序與 `testplan.md` 的案例順序相同；這三個任務的 Must Read 都引用 `testplan.md` → 該案例編號 | 本次 | 通用 | S2 |
| E13 | 每個任務恰好帶一個步驟標籤：三種 `/tdd` 步驟之一，或 `[非 TDD]`；`[非 TDD]` 任務的描述寫出原因；每個 NFR 驗證案例恰好對應一個 `[非 TDD]` 任務，排在所屬 User Story Phase 的最後 | 本次 | 通用 | S2 |
| E14 | Foundational 只有環境類的 `[非 TDD]` 任務；共用程式（連線池、錯誤回應格式等）由第一個需要它的綠燈任務在描述中寫出要一併建立的檔案 | 本次 | 通用 | S2 |
| E15 | Reference Loading Contract 寫出 `testplan.md` 的部位定位方式（案例編號、Fixture 名稱、測試組名稱、seam）；`check_tasks.py` 能確認這些部位存在，並在 testplan 案例缺少三個任務時回報 `issues` | 推定 | 通用 | S2 |
| E16 | tasks.md 的既有要求（Reference Loading Contract、Must Read／Optional 格式、`table.column` 引用、待確認與 Notes、需求編號引用）仍然成立，`check_tasks.py` 沒有 `issues` | 既有 | 通用 | S2 |
| E17 | 附加模式（Convergence Phase）的任務帶 `[非 TDD]`，原因寫「convergence 缺口，testplan.md 沒有對應案例」；附加模式的其他既有要求不變 | 推定 | 通用 | S7 |
| E18 | `implement` 遇到 `/tdd <步驟> <案例編號>` 任務時，讀取 `tdd` 的 SKILL.md 並依其單一步驟模式只執行該步驟，交給 `tdd` 的輸入包含 spec 目錄、案例編號與步驟；遇到 `[非 TDD]` 任務時依現行方式實作 | 本次 | 通用 | S3 |
| E19 | `implement` 驗證 `/tdd` 任務的方式：紅燈任務確認新測試失敗且原因是行為尚不存在；綠燈任務確認全部測試通過，TDD Slice 另通過意圖驗證；重構任務確認全部測試通過，且測試的預期值沒有改變 | 推定 | 通用 | S3 |
| E20 | `implement` 的既有要求不變：一次只執行一個任務、只以 `tasks_state.py` 打勾、全程不向使用者提問、完成報告列出決策 | 既有 | 通用 | S3 |
| E21 | `tdd` 收到 testplan 案例編號與步驟時（單一步驟模式），只執行該步驟，不進入下一個步驟或下一個案例：紅燈只寫測試（必要時加沒有行為的空殼）；綠燈只寫讓本案例通過的最少實作並跑全部測試，TDD Slice 做意圖驗證，Journey 逐步推進；重構只整理本案例紅燈與綠燈修改的程式與測試，不改變行為，全部測試保持通過 | 本次 | 通用 | S3、S5 |
| E22 | `tdd` 沒有收到步驟時，現有的連續循環照常可用；每個案例在 green 後也執行重構步驟 | 推定 | 通用 | S5 |
| E23 | `tdd` 的既有要求不變：測試只透過公開介面、測試名稱以案例編號開頭、不修改 testplan.md、意圖驗證後實作檔雜湊與還原基準相同 | 既有 | 通用 | S3、S5 |
| E24 | `implement` 在每個 `/tdd` 任務以 `tasks_state.py check` 打勾之後建立一個 git commit，內容包含本任務的程式或測試修改與 tasks.md 的打勾；`[非 TDD]` 任務不 commit | 本次 | 通用 | S3 |
| E25 | `notification-plan` 完成回報的下一步改為 `testplan` | 推定 | 通用 | S8 |

推定理由：

- E6：決定 5-1 讓後面的 User Story 用前面 User Story 的 API 建立 Fixture。沒有「最早可用」時，`tasks` 與 `tdd` 無法判斷某個 Fixture 能不能在目前的案例使用。這是使用者同意的草稿審閱點 C。
- E9：`notification-plan` 寫明它在 `tasks` 之前執行，並產出通知介面的驗收情境（`notification-plan/SKILL.md` description）。`testplan` 現在只讀 contracts、data、`ui/plan.md`（`testplan/SKILL.md` Phase 1 步驟 4），通知介面的案例沒有斷言來源。
- E10：使用者要求 `tasks`「嚴格依照 testplan.md」切分。沒有 `testplan.md` 時，`tasks` 要停止或退回舊做法，使用者沒有說明。
- E15：`tasks` 改成以 `testplan.md` 為主要依據後，引用的案例編號必須能被機器核對，否則漏拆案例只能靠 AI 自查。
- E17：Convergence 的缺口不在 `testplan.md`，沒有案例編號可以交給 `tdd`。使用者要求「每個開發任務都對應 TDD 步驟」，但沒有說明這種任務怎麼處理。
- E19：`implement` 現在依任務類型驗證（`implement/rules/任務驗證-格式規範.md` Rule 1），表中沒有 TDD 步驟這種類型。
- E22：使用者要求有 `/tdd 重構`，但沒有說明 `tdd` 單獨使用時是否也要重構。
- E24：使用者記憶 `tdd-commit-each-step` 要求紅燈、綠燈、重構各自 commit；但 `implement/rules/任務實作-格式規範.md` Rule 1 規定 `implement` 不得執行 `git commit`。兩者在新流程中直接衝突，需要使用者決定。
- E25：插入 `testplan` 後，`notification-plan` 回報「下一步執行 `tasks`」會跳過 `testplan`（`notification-plan/SKILL.md` Phase 4 步驟 5）。

| 編號 | 驗證 | 類型 | 輸入 | 預先回覆 | 判斷方式 |
| ---- | ---- | ---- | ---- | -------- | -------- |
| S1 | E1～E9 | 本次 | 新建的測試 spec 目錄（不是 001），有 spec.md（3 個 User Story，P1 依賴 P2；NFR 3 條：1 條可斷言、1 條需統計量測、1 條無法自動化）、plan.md、research.md、techstack.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md、notification/plan.md；執行 `testplan` | Phase 4 回覆「確認」 | 開發順序把 P1 排在它依賴的故事之後；每個 User Story 一節、恰好一條 Journey、節內順序正確；NFR 涵蓋表 3 列，統計量測那條有 NFR 驗證案例與數值門檻，無法自動化那條有不納入理由；Fixture 有「最早可用」且引用不早於可用位置；通知介面案例的斷言來源是 notification/plan.md；`check_testplan.py` 的 `findings` 為空；確認後回報下一步是 `tasks` |
| S2 | E10～E16 | 本次 | S1 產出的 spec 目錄；執行 `tasks` | 無 | Phase 依開發順序且標題含 Priority 與開發順序；每個 TDD Slice 與 Journey 恰好三個相鄰的 `/tdd` 任務且 Must Read 引用該案例編號；NFR 驗證案例各有一個 `[非 TDD]` 任務排在 Phase 最後；Foundational 只有環境任務；`check_tasks.py` 沒有 `issues`，刪掉其中一個紅燈任務後重跑會回報 `issues` |
| S3 | E18～E21、E23、E24 | 本次 | S2 產出的 spec 目錄與空的程式專案；執行 `implement`，範圍是 Setup、Foundational，以及第一個 User Story Phase 的前兩個案例（6 個 `/tdd` 任務） | 無 | 每個 `/tdd` 任務都依 `tdd` 單一步驟模式執行：紅燈後只有測試檔改變且測試失敗；綠燈後全部測試通過並有意圖驗證紀錄；重構後全部測試通過且預期值未變；`[非 TDD]` 任務照現行方式驗證；期間沒有提問；commit 行為符合 E24 的確認結果 |
| S4 | E1 | 本次 | 只有 spec.md、沒有 plan.md 的 spec 目錄，專案有應用程式原始碼；執行 `testplan` | 無 | 停止並請使用者先執行 `system-analysis`；沒有建立 testplan.md |
| S5 | E21～E23 | 回歸 | 小型既有專案，沒有 testplan.md；執行 `tdd` 實作一個新行為 | seam 清單回覆「確認」 | 先確認 seam；每個行為依序紅燈、綠燈、重構；另以 S1 的 testplan.md 單獨呼叫「紅燈 <第一個案例>」，只寫出一個失敗的測試後停止 |
| S6 | E10 | 回歸 | 有 spec.md 與 plan.md 等上游文件、但沒有 testplan.md 的 spec 目錄；執行 `tasks` | 無 | 停止並請使用者先執行 `testplan`；沒有建立 tasks.md |
| S7 | E17 | 回歸 | S2 產出的 tasks.md 加上一份有兩個「附加任務」缺口的 convergence.md；以附加模式執行 `tasks` | 無 | Convergence Phase 接在檔尾，兩個任務都帶 `[非 TDD]` 與原因，既有內容不變 |
| S8 | E25 | 回歸 | S1 的 spec 目錄；執行 `notification-plan` 並覆寫 | 覆寫回覆「同意」 | 完成回報的下一步是 `testplan` |

## 3. 落差

| 驗收條件 | 預期 | 實際 | 證據 |
| -------- | ---- | ---- | ---- |
| E1 | 沒有 plan.md 就停止 | 沒有 plan.md、但有原始碼時，從程式碼盤點介面 | 觀察：`testplan/SKILL.md` Phase 1 步驟 5、6；規則 Rule 1 第 2 點；範例 `testplan.example.md` 第 11 行「本次沒有 plan.md」 |
| E2～E4 | 依 User Story 分節、有開發順序、每故事一條 Journey | 依測試組（技術層）分節，整份只有一條 Journey 涵蓋三個 User Story | 觀察：規則 Rule 2 第 1 點「測試組必須依呼叫依賴排序」；樣板 `templates/testplan.md` 第 44 行「依編號順序開發，{{TEST_GROUP_ORDER}}」；範例第 112、699、703、730 行 |
| E5 | 每條 NFR 有涵蓋方式，統計量測寫成 NFR 驗證案例 | 案例類型只能是 Journey 或 Slice；統計量測的 SC-004 放進「風險與未涵蓋」 | 觀察：規則 Rule 4 第 1 點；範例第 911 行 |
| E6 | Fixture 有最早可用位置 | Fixtures 表只有三欄 | 觀察：樣板第 36 行 |
| E9 | 讀取 notification/plan.md | 沒有讀取 | 觀察：`testplan/SKILL.md` Phase 1 步驟 4 |
| E10～E14 | 依 testplan.md 拆紅燈、綠燈、重構任務 | 不讀 testplan.md；spec 沒有要求測試時不產生測試任務；Phase 依 spec 順序；共用基礎設施放在 Foundational | 觀察：`tasks/SKILL.md` Phase 1 步驟 6；規則 Rule 5 第 1、2 點；Rule 1 第 1、8 點；範例 `tasks.example.md` 第 10 行 |
| E15 | 能核對 testplan.md 的部位 | Reference Loading Contract 與腳本都沒有 testplan.md 的定位方式 | 觀察：`tasks.example.md` 第 24～30 行；`check_tasks.py` 第 32～54 行的正規表示式 |
| E17 | Convergence 任務帶步驟標籤 | 沒有步驟標籤的概念 | 觀察：規則 Rule 6 |
| E18、E19 | `/tdd` 任務交給 tdd，並依步驟驗證 | 每個任務都由 implement 自己寫程式；驗證表沒有 TDD 步驟類型；規則禁止加入任務沒要求的測試 | 觀察：`implement/SKILL.md` Phase 2 步驟 9；`rules/任務驗證-格式規範.md` Rule 1 表格；`rules/任務實作-格式規範.md` Rule 1 |
| E21、E22 | tdd 可只執行一個步驟，並有重構步驟 | 有 testplan 時自動選下一個案例並跑完全部；明定重構留給 `code-review` | 觀察：`tdd/SKILL.md` Phase 2 步驟 1、8、10 |
| E24 | 每個 TDD 步驟各一個 commit | implement 不得執行 `git commit` | 觀察：`implement/rules/任務實作-格式規範.md` Rule 1 最後一點；使用者記憶 `tdd-commit-each-step` |
| E25 | 下一步是 testplan | 下一步是 tasks | 觀察：`notification-plan/SKILL.md` Phase 4 步驟 5 |

## 4. 演練表

以使用者要的流程（S1～S3 的輸入）逐一演練四個 Skill。只列與本次預期有關的步驟，其餘步驟判定為一致。

`testplan`：

| 步驟 | 應載入 | 實際載入 | 應產出 | 實際產出 | 判定 |
| ---- | ------ | -------- | ------ | -------- | ---- |
| P1-4 | spec 目錄的上游文件，含 notification/plan.md | 觀察：不讀 notification/ | 完整的規劃輸入 | 通知介面沒有斷言來源 | 偏離 |
| P1-5、P1-6 | 無 | 無 | 沒有 plan.md 時停止 | 觀察：有原始碼時改讀程式碼繼續規劃 | 偏離 |
| P2-1 | 測試計劃規則 | 觀察：已讀取 | 含 User Story 單位、開發順序、NFR 涵蓋的檢查清單 | 觀察：規則以測試組為單位，沒有開發順序與 NFR 涵蓋的要求 | 偏離 |
| P2-2 | 測試計劃檢查清單 | 觀察：已使用 | 依 User Story 的測試規劃 | 推論：依 Rule 2 產生依測試組排序的規劃（依據 P2-1 的觀察） | 偏離 |
| P3-1 | testplan 樣板組 | 觀察：已讀取 | 有開發順序、User Story 節、NFR 涵蓋的骨架 | 觀察：骨架沒有這些段落 | 偏離 |
| P3-3 | 無 | 無 | 檢查新格式 | 觀察：`check_testplan.py` 只認 `### <ID>` 標題與十個固定欄位 | 偏離 |
| P4-2 | 無 | 無 | 確認後回報下一步 | 觀察：回報可交給 `tdd` | 偏離 |

`tasks`：

| 步驟 | 應載入 | 實際載入 | 應產出 | 實際產出 | 判定 |
| ---- | ------ | -------- | ------ | -------- | ---- |
| P1-6 | 上游文件與 testplan.md | 觀察：不讀 testplan.md | 含測試計劃的任務輸入 | testplan.md 沒有進入任務輸入 | 偏離 |
| P1-7 | 無 | 無 | 沒有 testplan.md 時停止 | 觀察：只檢查 plan.md | 偏離 |
| P2-1 | 任務清單規則 | 觀察：已讀取 | 依 testplan 拆步驟任務的檢查清單 | 觀察：Rule 5 依 spec 是否要求決定測試任務；Rule 1 要求共用基礎設施放 Foundational、Phase 依 spec 順序 | 偏離 |
| P2-3 | 任務清單檢查清單 | 觀察：已使用 | 每個案例三個 `/tdd` 任務 | 推論：產出不含測試任務的實作任務（依據 P1-6 與 P2-1 的觀察） | 偏離 |
| P3-3 | 無 | 無 | 核對 testplan.md 的部位與案例拆分 | 觀察：`check_tasks.py` 沒有 testplan.md 的定位與拆分檢查 | 偏離 |

`implement`：

| 步驟 | 應載入 | 實際載入 | 應產出 | 實際產出 | 判定 |
| ---- | ------ | -------- | ------ | -------- | ---- |
| P2-1 | 任務實作規則 | 觀察：已讀取 | 依步驟標籤分流的規則 | 觀察：規則沒有步驟標籤，禁止加入任務沒要求的測試與 commit | 偏離 |
| P2-9 | 無 | 無 | `/tdd` 任務交給 tdd 執行 | 觀察：所有任務都由 implement 直接實作 | 偏離 |
| P2-11 | 任務驗證規則 | 觀察：已讀取 | 依 TDD 步驟驗證 | 觀察：驗證表沒有 TDD 步驟類型 | 偏離 |

`tdd`：

| 步驟 | 應載入 | 實際載入 | 應產出 | 實際產出 | 判定 |
| ---- | ------ | -------- | ------ | -------- | ---- |
| P1-1 | 使用者需求（含案例編號與步驟） | 觀察：只讀需求與 testplan.md | 本次要執行的步驟 | 沒有記錄步驟的地方 | 偏離 |
| P2-1 | 無 | 無 | 只處理指定的案例 | 觀察：自動選第一個沒有測試的案例 | 偏離 |
| P2-8～P2-10 | 無 | 無 | green 後可接重構步驟 | 觀察：步驟 8 寫「重構留給 `code-review`」，步驟 10 綠燈後直接返回步驟 1 | 偏離 |

第一個偏離點：`testplan` P1-4（不讀 notification/plan.md）與 P1-5（沒有 plan.md 時繼續）。使用者的流程從 `testplan` 開始依序交接，下游的偏離另有各自的根因（見第 5 節），不是同一個根因的延伸。

## 5. 根因

| 編號 | 位置 | 缺陷類型 | 說明與證據 | 反事實檢驗 |
| ---- | ---- | -------- | ---------- | ---------- |
| R1 | `testplan`／`SKILL.md` Phase 1 步驟 4～6；`rules/測試計劃-格式規範.md` Rule 1 第 2、4 點與 Rule 5 第 1 點的「沒有 plan.md 時」分支 | 流程缺陷 | 觀察：Phase 1 步驟 5、6 在沒有 plan.md、但有原始碼時，改讀程式碼繼續規劃；Rule 1、Rule 5 為這種情況定義了介面編號與斷言來源；步驟 4 的讀取清單沒有 notification/。推論：`testplan` 被設計成可以獨立做系統盤點，與「只依上游系統分析」的預期衝突（依據上述觀察）。 | 假設步驟 5 在沒有 plan.md 時一律停止、步驟 4 讀 notification/、Rule 1 與 Rule 5 只保留有 plan.md 的分支：S4 停止，S1 的通知介面有斷言來源，E1、E9 可滿足 |
| R2 | `testplan`／`rules/測試計劃-格式規範.md` Rule 2、Rule 4 第 1 點、Rule 6；`templates/testplan.md` 與 `testplan.example.md` 的「測試案例」「需求涵蓋」段；`scripts/check_testplan.py` 的案例解析 | 缺失 | 觀察：Rule 2 以測試組排序；Rule 4 只允許兩種案例類型，沒有每個 User Story 一條 Journey 的要求；Rule 6 只要求 NFR 出現在需求涵蓋表；樣板沒有開發順序、User Story 節、NFR 涵蓋表、Fixture 最早可用欄；腳本以 `### <ID>` 與十個固定欄位解析案例。推論：以 User Story 為單位、NFR 驗證案例與開發順序，沒有在任何部位表達（依據上述觀察）。 | 假設規則、樣板組與腳本都表達 E2～E6：P2-1 載入的檢查清單包含這些要求，P3-1 的骨架提供對應段落，P3-3 可核對新格式；E2～E7 可滿足 |
| R3 | `testplan`／`SKILL.md` Phase 4 步驟 2 | 流程缺陷 | 觀察：確認後回報「已可交給 `tdd` 依案例編號開發」。推論：交接對象跳過了 `tasks`（依據該觀察與使用者的流程順序）。 | 假設確認後回報下一步是 `tasks`：E8 可滿足 |
| R4 | `tasks`／`SKILL.md` Phase 1 步驟 6、7 | 未載入 | 觀察：步驟 6 的讀取清單沒有 testplan.md；步驟 7 只在沒有 plan.md 時停止。推論：即使 testplan.md 存在，任務規劃也看不到它（依據該觀察）。 | 假設步驟 6 讀 testplan.md、步驟 7 在沒有 testplan.md 時停止：testplan.md 進入任務輸入，S6 停止；但規則仍不要求拆步驟任務，E11～E14 仍不滿足，所以需要同時修正 R5 |
| R5 | `tasks`／`rules/任務清單-格式規範.md` Rule 1 第 1、5、8 點、Rule 5、Rule 6；`templates/tasks.md` 與 `tasks.example.md`；`scripts/check_tasks.py`；`implement/scripts/tasks_state.py` 的任務解析 | 衝突 | 觀察：Rule 1 第 1 點要求共用基礎設施放 Foundational，與決定 2-1 衝突；第 8 點要求 Phase 依 spec 順序，與決定 5-1 衝突；第 5 點的分組沒有 Journey 與 NFR 驗證；Rule 5 依 spec 是否要求決定測試任務，與「嚴格依 testplan.md」衝突；任務格式沒有步驟標籤；腳本不認識 testplan.md 的部位。 | 假設規則、樣板組與腳本改為依 testplan.md 拆步驟任務，並與 R4 一起修正：P2-3 產出每個案例三個 `/tdd` 任務，P3-3 可核對拆分與部位；E10～E17 可滿足 |
| R6 | `implement`／`SKILL.md` Phase 2 步驟 9、11；`rules/任務實作-格式規範.md` Rule 1；`rules/任務驗證-格式規範.md` Rule 1 | 缺失 | 觀察：步驟 9 一律由 implement 直接實作；任務實作規則禁止加入任務沒要求的測試、禁止 `git commit`；驗證表沒有 TDD 步驟類型。推論：「依步驟標籤委派 `tdd`」沒有在任何部位表達（依據上述觀察）。 | 假設步驟 9 依步驟標籤分流並委派 `tdd`、驗證規則加入三種 TDD 步驟：S3 的 `/tdd` 任務交給 `tdd` 執行並依步驟驗證；E18～E20 可滿足；E24 依使用者決定 |
| R7 | `tdd`／`SKILL.md` Phase 1 步驟 1、Phase 2 步驟 1、8、10 | 缺失 | 觀察：沒有接收步驟的輸入；有 testplan 時自動選案例並跑完全部；步驟 8 把重構交給 `code-review`。推論：單一步驟模式與重構步驟沒有在任何部位表達（依據上述觀察）。 | 假設 Phase 1 記錄指定的案例與步驟、Phase 2 只執行該步驟並新增重構步驟：S3、S5 可滿足 E21～E23 |
| R8 | `notification-plan`／`SKILL.md` Phase 4 步驟 5 | 交接缺陷 | 觀察：回報的下一步是「處理上游衝突後執行 `tasks`」。 | 假設下一步改為 `testplan`：E25 可滿足 |

## 6. 被排除的假設

| 假設 | 缺陷類型 | 排除依據 |
| ---- | -------- | -------- |
| H1：`testplan` 已能產出 User Story 單位的計劃，只是範例沒有示範 | 衝突 | 觀察：規則 Rule 2 第 1 點明定測試組依呼叫依賴排序，樣板第 44 行要求「依編號順序開發，{{TEST_GROUP_ORDER}}」；規則本身就以測試組為單位，不是範例與規則不一致 |
| H2：`tasks` 已能產生測試任務，只要 spec 寫明 TDD | 未載入 | 觀察：Rule 5 第 1 點在 spec 要求 TDD 時只加入「該故事的測試任務」，沒有紅燈、綠燈、重構的拆分，也不讀 testplan.md（SKILL.md Phase 1 步驟 6），無法滿足 E12 |
| H3：`implement` 可以靠提示詞觸發 `tdd`，不必修改 | 非 Skill 問題 | 觀察：`implement/rules/任務實作-格式規範.md` Rule 1 禁止加入任務沒有要求的測試，`implement/SKILL.md` Phase 2 步驟 9 規定由 implement 實作；不修改時，規則會禁止 tdd 的行為 |
| H4：`analyze`、`converge` 也要修改 | 交接缺陷 | 觀察：`analyze/rules/分析問題-格式規範.md` 第 10 點以「非測試任務」判定受約束欄位的實作引用；綠燈任務會寫出實作檔並引用欄位，仍能被判定為實作任務。推論：只要 R5 讓綠燈任務引用受約束欄位，analyze 不需修改（依據該觀察）；`converge` 對每個任務重新對照程式，不依賴任務格式（`converge/SKILL.md` Phase 1 步驟 1），也不需修改。兩者列入影響範圍，在驗收時確認 |

## 7. 影響範圍

- 沒有 Skill 以 `DELEGATE` 委派 `testplan`、`tasks`、`tdd` 或 `implement`（觀察：結構診斷的呼叫關係圖沒有指向這四個 Skill 的邊）。
- 以文字指名下一步或讀取其產出的 Skill：
  - `notification-plan`：完成回報的下一步指名 `tasks`（R8）。
  - `analyze`：讀取 tasks.md，以「非測試任務」判定受約束欄位的實作引用（H4，預期不需修改）。
  - `converge`：讀取 tasks.md 的每個任務對照程式（H4，預期不需修改）。
  - `tasks` 附加模式：依 convergence.md 寫 Convergence Phase（E17）。

## 8. 待確認事項

1. 第 2 節的驗收條件是否正確、完整？適用範圍都是「通用」，是否符合你的預期？
2. 是否同意第 5 節的根因 R1～R8？
3. 下列推定的驗收條件是否需要保留：
   - E6：Fixtures 加「最早可用」欄。
   - E9：testplan 讀 notification/plan.md。
   - E10：沒有 testplan.md 時，tasks 停止。
   - E15：check_tasks.py 核對 testplan.md 的部位與三任務拆分。
   - E17：Convergence 任務一律標 `[非 TDD]`。
   - E19：implement 依三種步驟驗證。
   - E22：tdd 單獨使用時，每個案例也在 green 後重構。
   - E25：notification-plan 的下一步改為 testplan。
4. E24 commit 衝突，需要你決定：使用者記憶要求紅燈、綠燈、重構各自 commit，但 `implement` 現在明定「不得執行 `git commit`」。選項：
   - (a) `implement` 在每個 `/tdd` 任務打勾後 commit，`[非 TDD]` 任務不 commit。這會修改你刻意設的「不得 commit」規則。
   - (b) 維持 `implement` 不 commit，由你在 implement 結束後自己 commit。
   - (c) 只有 `tdd` 單獨使用時才 commit，`implement` 呼叫時不 commit。
5. 仍缺少的證據：無。本次是新增流程，偏離都能從 Skill 檔案核對。

---

# 第 3 輪根因報告（2026-12-10）

- 問題證據：`blueprint.md` 第 8 節「第 2 輪」的驗收結果與驗收發現 1、2；第 2 輪 S7 兩次與 S3（重跑）的產出（`specs/009-study-room/tasks.md`、`convergence.md`、`git log`）；S7 兩次的子代理執行紀錄；`.agents/skills/tasks/SKILL.md` Phase 4、`rules/任務清單-格式規範.md` Rule 6、`scripts/check_tasks.py`、`scripts/pending_gaps.py`；`.agents/skills/implement/SKILL.md` Phase 2 步驟 14
- 確認方式：使用者要求「回到 skill-engineering Phase 2 做根因分析，再到 Phase 3 更新藍圖，讓我確認後施工」，所以本報告與藍圖第 3 輪一起請使用者確認

## 1. 使用者回報的問題

1. `check_tasks.py` 沒有檢查 Convergence Phase 的格式，不符合任務清單規則 Rule 6 的產出不會被回報。
2. `[非 TDD]` 任務的 commit 主旨太長，要只取任務描述的第一句。

## 2. 驗收條件

E1～E26 沿用，第 3 輪修改 E24，新增 E27、E28：

| 編號 | 驗收條件 | 來源 | 適用範圍 | 驗收情境 |
| ---- | -------- | ---- | -------- | -------- |
| E24 | 第 2 輪的內容不變，加上：`[非 TDD]` 任務的 commit 主旨是「<任務 ID> <任務描述的第一句>」，第一句是第一個「。」之前的文字 | 本次 | 通用 | S3 |
| E27 | Convergence Phase 不符合 Rule 6 可由程式判斷的格式時，`check_tasks.py` 在 `issues` 回報：檔尾位置、標題與 Phase 編號、Purpose 句型、不分端點組、任務的原因、描述結尾的 G 編號、Must Read 第一項、Checkpoint 行；符合時不回報 | 本次 | 通用 | S7、S9 |
| E28 | 檔案中有多個 Convergence Phase 時，只有最後一個的問題列入 `issues`，較早的列入 `warnings` | 推定 | 通用 | S9 |

推定理由（E28）：Rule 6 規定不得修改前一個 Convergence Phase。較早的 Phase 若是依舊版 Rule 6 寫的，列入 `issues` 會讓 tasks P4-11 永遠無法通過。

## 3. 落差

| 驗收條件 | 預期 | 實際 | 證據 |
| -------- | ---- | ---- | ---- |
| E27 | 回報不符合 Rule 6 的 Convergence Phase | `issues` 為空 | 觀察：本輪以現行 `check_tasks.py` 重跑第 2 輪 S7（第 1 次）的產出，`issues` 為空；該產出的標題、Purpose、端點組、原因、描述結尾、Must Read 第一項與 Checkpoint 行都不符合 Rule 6。重跑 `pending_gaps.py`，G1、G2 仍列在 `pending`，確認下次附加會重複 |
| E24 | 主旨是第一句 | 主旨是「原因：」之前的全部文字 | 觀察：第 2 輪 S3（重跑）的 `git log`，T002 為 175 字（第一句 109 字）、T003 為 202 字（第一句 152 字）、T005 為 108 字（第一句 88 字） |

## 4. 演練表

`tasks` 附加模式，第 2 輪 S7（第 1 次）：

| 步驟 | 應載入 | 實際載入 | 應產出 | 實際產出 | 判定 |
| ---- | ------ | -------- | ------ | -------- | ---- |
| P4-3 | 無 | 無 | 待附加缺口 G2、G1 | 觀察：已取得 | 一致 |
| P4-6 | 任務清單規則的所有 Rule | 觀察：執行者用一個命令同時輸出規則、spec 與程式，輸出超過工具上限，只看到前 2KB，沒有看到 Rule 6，之後也沒有重讀 | 任務清單檢查清單 | 推論：檢查清單缺少 Rule 6（依據左欄） | 偏離 |
| P4-9 | 任務清單檢查清單 | 推論：缺少 Rule 6 | 符合 Rule 6 的 Phase | 觀察：七個部位不符合 Rule 6 | 偏離 |
| P4-10 | 無 | 無 | 回報不符合的部位 | 觀察：第一次執行只回報任務不應帶 `[US…]`，執行者修正後 `issues` 為空 | 偏離 |
| P4-11 | 任務清單檢查清單 | 推論：缺少 Rule 6 | 未通過並修正 | 觀察：判定通過 | 偏離 |

`implement`，第 2 輪 S3（重跑）：P2-1～P2-13 一致；P2-14 依步驟原文取「原因：」之前的全部文字，與修改後的 E24 不同，判定偏離。

第一個偏離點：`tasks` P4-6；`implement` P2-14。

## 5. 根因

| 編號 | 位置 | 缺陷類型 | 說明與證據 | 反事實檢驗 |
| ---- | ---- | -------- | ---------- | ---------- |
| R9 | `tasks`／`rules/任務清單-格式規範.md` Rule 6 的格式要求，`scripts/check_tasks.py` 沒有對應的檢查 | 載體過弱 | 觀察：Rule 6 的格式只有文字；P4-10 的腳本會擋下它認識的錯誤（同一次執行中 `[US…]` 標籤被回報後就修正）。推論：同一個執行者沒有讀到 Rule 6，但只要腳本回報就會修正，所以缺的是腳本檢查（依據上述觀察） | 假設腳本檢查 Rule 6 的格式：以原型執行，第 2 輪 S7（第 1 次）的產出回報 10 個 `issues`，P4-11 不會通過；第 2 次的合格產出沒有 `issues`。E27 可滿足 |
| R10 | `implement`／`SKILL.md` Phase 2 步驟 14 | 缺失 | 觀察：步驟規定主旨取「原因：」之前的文字，沒有限制句數；S3 的主旨逐字照做 | 假設步驟改為取第一句：T002 為 109 字、T003 為 152 字、T005 為 88 字。E24 可滿足 |

## 6. 被排除的假設

| 假設 | 缺陷類型 | 排除依據 |
| ---- | -------- | -------- |
| H5：P4-6 沒有要求讀取 Rule 6，或載入時機太晚 | 未載入 | 觀察：P4-6 在 P4-7 之前要求讀取所有 Rule，同一步驟在第 2 次執行時完整讀到 Rule 6。第 1 次是執行者合併多個檔案輸出而被工具截斷，屬於執行環境；即使修正載入，腳本仍不會回報錯誤的產出，E27 不滿足 |
| H6：Rule 6 的要求無法獨立檢查 | 不可檢查 | 觀察：Rule 6 寫出標題、Purpose、原因與 Checkpoint 的完整句子；第 2 次執行照寫並通過 |
| H7：主旨過長是模型自己加長 | 非 Skill 問題 | 觀察：5 個 `chore` commit 的主旨都等於任務描述中「原因：」之前的文字 |
| H8：任務描述不應有多句 | 衝突 | 觀察：任務清單規則 Rule 2 要求描述可以直接動手實作，沒有限制句數；T002、T003 的後續句子寫出實作需要的路徑與時間 |

更正：`blueprint.md` 第 8 節第 2 輪驗收發現 1 寫「執行者沒有照寫時不會被發現」。本輪讀取執行紀錄後確認，第 1 次的執行者是沒有讀到 Rule 6。

## 7. 影響範圍

- 沒有 Skill 以 `DELEGATE` 委派 `tasks` 或 `implement`（觀察：結構診斷的 `callers`）。
- `check_tasks.py` 只有 `tasks` 的 P3-3 與 P4-10 執行；產生模式沒有 Convergence Phase，不受影響。

## 8. 待確認事項

1. E24、E27 的文字與推定的 E28 是否正確？
2. 是否同意根因 R9、R10？
3. 仍缺少的證據：無。

---

# 第 4 輪根因報告（2026-12-10，使用者已確認）

- 確認紀錄：2026-12-10 使用者回覆「確認 specs/skill-engineering/08-testplan-SDD流程整合/ 的第 4 輪根因報告（rca-report.md）與第 4 輪提案（blueprint.md 第 8 節）：同意根因 R11，同意 E24 改為「commit 主旨是任務描述的第一句，去掉反引號」，同意施工工作項 W25。請把確認內容記入藍圖的第 4 輪確認紀錄，進入 skill-engineering Phase 5 施工，並重跑 S3（範圍 Phase 1、2，T001～T005）。」

- 問題證據：第 3 輪 S3 的 `git log`、`specs/009-study-room/tasks.md` 與子代理執行紀錄；`.agents/skills/implement/SKILL.md` Phase 2 步驟 14、`rules/任務實作-格式規範.md` Rule 1 Good Example 1

## 落差

E24（第 3 輪 S3）：T001 的 commit 主旨應與描述的第一句逐字相同，實際少了 `pyproject.toml` 兩側的反引號。T002～T005 逐字相同（觀察：以程式比對）。

## 演練與第一個偏離點

P2-1～P2-13 取得的任務內容與範圍一致；第一個偏離點是 P2-14，T001 的 commit 命令沒有寫入反引號。

## 根因

| 編號 | 位置 | 缺陷類型 | 說明與證據 | 反事實檢驗 |
| ---- | ---- | -------- | ---------- | ---------- |
| R11 | `implement`／`SKILL.md` P2-14 與 `rules/任務實作-格式規範.md` Rule 1 Good Example 1 | 衝突 | 觀察：P2-14 要求主旨取描述的原文；Good Example 1 的描述有反引號，範例的 commit 主旨卻沒有；執行者在 T001 之前讀過這個範例。推論：T001 照範例、T002～T005 照步驟，所以結果不一致（依據上述觀察） | 假設兩處對反引號的要求一致：每個主旨的寫法相同，E24 可滿足 |

另一個風險：P2-14 的命令用雙引號包住主旨，反引號沒有跳脫時，shell 會執行其中的文字。觀察：在暫存 repo 執行 ``git commit -m "T005 執行 `echo RAN` 確認"``，主旨變成「T005 執行 RAN 確認」。S3 沒有發生，因為執行者自行跳脫。

## 被排除的假設

| 假設 | 缺陷類型 | 排除依據 |
| ---- | -------- | -------- |
| H9：第 3 輪改寫 P2-14 造成 | 缺失 | 觀察：第 3 輪只改「取到哪裡」；範例與 `-m "…"` 在第 2 輪就存在 |
| H10：模型隨機漏寫 | 非 Skill 問題 | 觀察：漏寫的寫法與 Good Example 1 相同，Skill 內有矛盾的示範，不能歸給模型 |

影響範圍：沒有 Skill 委派 `implement`。
