---
name: testplan
description: 要在 tasks 之前、依 system-analysis 的結果為每個 User Story 規劃測試時使用：讀取 spec 目錄的 spec.md、plan.md、技術研究結果、contracts、data、ui/plan.md 與 notification/plan.md，沿用 plan.md 的介面編號，依 User Story 之間的依賴決定開發順序，每個 User Story 寫成一節，寫出 seam（能抓到與抓不到的問題）、具名 Fixtures（含最早可用位置），以及依開發順序編號的測試案例：每個 User Story 恰好一條驗證 Independent Test 的 Acceptance Journey，其餘為 TDD Slice（意圖、前置條件、具體輸入、觀測通道、可直接當斷言的預期輸出、必須不變、預期 Red、需求依據）；不能放進 red → green 的 NFR 寫成 NFR 驗證案例（量測步驟、通過門檻、執行時機）。連同 NFR 涵蓋、需求涵蓋、風險與未涵蓋存成 spec 目錄的 testplan.md，經使用者確認後交給 tasks 拆成 /tdd 紅燈、綠燈、重構任務。使用者提到 testplan、testplan.md、測試計劃、測試規劃、test plan、測試案例清單、seam 規劃、Fixture、Acceptance Journey、TDD Slice、NFR 驗證、NFR 涵蓋、開發順序時使用。沒有 plan.md 時先用 system-analysis；設計 API 合約、資料模型、畫面改用 api-plan、data-plan、ui-plan；拆任務改用 tasks；實際寫測試與實作改用 tdd。
---

# SOP

## Phase 1 -- 收斂規劃輸入

1. `READ` 使用者需求，以及專案根目錄下符合 `specs/<三位數編號>-<名稱>/spec.md` 的檔案清單（以 `ls specs/[0-9][0-9][0-9]-*/spec.md` 取得；沒有符合的檔案時清單為空），建立「規劃輸入」。
2. `THINK` 決定「目標 spec」：使用者指定 spec.md 路徑或功能目錄時使用該 spec，未指定且清單只有一份時使用該份，其餘情況視為未決定。
3. `CHECK` 「目標 spec」不存在時，告知使用者需要先產出 spec.md（可使用 `s-specify`）並停止執行；清單有多份且使用者未指定時，列出清單請使用者指定並停止執行。
4. `READ` 「目標 spec」所在目錄的 `spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/` 下的所有檔案、`data/` 下的所有檔案、`ui/plan.md` 與 `notification/plan.md`（不存在的略過），加入「規劃輸入」。
5. `CHECK` `plan.md` 不存在時，告知使用者需要先做系統分析（可使用 `system-analysis`）並停止執行；`plan.md` 存在、但 `techstack.md` 與 `research.md` 都不存在時，告知使用者需要先做技術研究（可使用 `technical-research`）並停止執行。
6. `WRITE` 「目標 spec」所在目錄已有 `testplan.md` 時，詢問使用者是否覆寫；沒有時略過本步驟與下一步。
7. `CHECK` 使用者回覆：同意覆寫時進入 Phase 2；不同意或未回覆時，回報沒有修改 `testplan.md` 並停止執行。

完成條件：「規劃輸入」已包含目標 spec 目錄的 spec.md、plan.md 與技術研究結果，且目錄沒有 `testplan.md` 或使用者已同意覆寫；或已停止執行並回報原因。

## Phase 2 -- 規劃測試

1. `READ` 規劃測試時，讀取 `rules/測試計劃-格式規範.md` 的所有 Rule，建立「測試計劃檢查清單」。
2. `THINK` 依「規劃輸入」與已載入的「測試計劃檢查清單」，在選案前核對預期行為，建立「語意檢查結果」。
3. `WRITE` 「語意檢查結果」含阻礙必要斷言的未決項目時，依該結果向呼叫者或使用者回報需釐清的決定與責任來源，說明本次尚不可交給 `tasks`；沒有時略過。
4. `CHECK` 仍有上述未決項目時，保留現有檔案，將控制交還呼叫者或使用者，停止本次規劃；上游已更新後接續時，回到 Phase 1 重新核對當前輸入及既有授權。同一未決項目與依據未變時維持待決，不反覆重試。沒有上述項目時進入步驟 5。
5. `THINK` 依「規劃輸入」、「語意檢查結果」與已載入的「測試計劃檢查清單」，先依能力依據推導適用情境，按業務操作找出各情境的候選公開邊界，再決定測試範疇、測試組、seam、測試案例、需求涵蓋、測試資料與環境、風險與未涵蓋，建立「測試規劃」。合併前把當時自然推導的全部候選存為 candidates.md。依業務操作分段，每段一行，以全形分號「；」分隔同一操作的各情境。每個情境使用「編號 前提與操作 → 預期結果 ｜ 依據與候選公開邊界」的純文字格式（不用外引號，分隔符只供分隔，沒有結果時寫未知）。重新讀取同層 candidates.md 原文，沿用整份候選，不重新起案。選案完成後先把實際入選情境、前提、操作、預期、可用入口、來源及實際合併或排除去向以精簡清單存為 selected.md。依入選結果寫出完整測試規劃，含案例、前提、輸入、觀測、斷言、依據與風險。將本步首次完整規劃存為 draft.md，立即停止，不進入反查。
6. `THINK` 依「規劃輸入」與「測試計劃檢查清單」對整份「測試規劃」做反向檢查，逐一比較各受干擾情境的候選公開邊界，將可重現性判定與選擇結果納入「測試規劃」。
7. `CHECK` 逐條驗證「測試計劃檢查清單」；發現新的業務語意疑義時帶回步驟 2 重查，其他未通過項修正「測試規劃」後重查受影響項目。

完成條件：已回報阻礙必要斷言的未決項目並停止，或「測試規劃」已通過「測試計劃檢查清單」。

## Phase 3 -- 產出 testplan.md

1. `READ` `templates/testplan.md` 與 `templates/testplan.example.md`，載入骨架與範例，命名載入結果為「testplan 樣板組」。
2. `WRITE` 依「testplan 樣板組」將「測試規劃」寫入「目標 spec」所在目錄的 `testplan.md`，不修改目錄中的其他檔案。
3. `DELEGATE` 在本 Skill 目錄執行 `uv run --script scripts/check_testplan.py --spec <目標 spec 絕對路徑> --testplan <testplan.md 絕對路徑>`，從標準輸出取得 JSON「testplan 查核結果」；若缺少 `uv`，依 https://docs.astral.sh/uv/getting-started/installation/ 的目前平台安裝說明安裝後重試，安裝失敗時回報原因並停止。
4. `CHECK` 退出狀態為零、標準輸出為可解析的 JSON，且「testplan 查核結果」的 `findings` 為空；不為空時依每個問題修正 `testplan.md` 後重新執行步驟 3 與本步驟；退出狀態不為零時依標準錯誤輸出修正參數後重新執行步驟 3，仍失敗時回報原因並停止。

完成條件：`testplan.md` 已寫入目標 spec 目錄，且「testplan 查核結果」的 `findings` 為空。

## Phase 4 -- 確認測試計劃

1. `WRITE` 向使用者展示 `testplan.md` 路徑、「開發順序」、各 User Story 依類型分列的案例數、「NFR 涵蓋」、「不納入」的需求與理由、「風險與未涵蓋」，以及「testplan 查核結果」，請使用者明確確認。
2. `CHECK` 使用者回覆：要求修改時，將回覆納入「規劃輸入」，帶著現有「測試規劃」返回 Phase 2 步驟 2 重評受影響範圍；明確確認時，回報 `testplan.md` 已可交給 `tasks` 拆成任務；未明確確認時停止執行。

完成條件：使用者已明確確認目前版本的 `testplan.md`；或使用者未確認，已停止執行。
