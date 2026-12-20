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

通過 Phase 2 步驟 4 後，依 start.md 的接續約定在同一對話繼續。未通過時按原步驟停止。
