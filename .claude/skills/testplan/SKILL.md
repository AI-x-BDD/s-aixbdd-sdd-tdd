---
name: testplan
description: 要在 TDD 開始前為每個待開發系統介面規劃測試時使用：有 system-analysis 產出的 plan.md 時沿用其介面編號與 API 合約、UI 規劃；只有 spec.md 時，從 spec.md 與既有程式碼盤點介面。把介面分成測試組，寫出每組的 seam（能抓到與抓不到的問題）、具名 Fixtures，以及依開發順序編號的測試案例（分為 Acceptance Journey 與 TDD Slice，寫出意圖、前置條件、具體輸入、觀測通道、可直接當斷言的預期輸出、必須不變、預期 Red 與需求依據），連同需求涵蓋、風險與未涵蓋存成 spec 目錄的 testplan.md，經使用者確認後交給 tdd 依案例編號逐一 red → green。使用者提到 testplan、testplan.md、測試計劃、測試規劃、test plan、測試案例清單、seam 規劃、Fixture、Acceptance Journey、TDD Slice 時使用。實際寫測試與實作改用 tdd；沒有 plan.md 也沒有既有程式碼時先用 system-analysis 盤點介面；設計 API 合約、資料模型、畫面改用 api-plan、data-plan、ui-plan；拆任務改用 tasks。
---

# SOP

## Phase 1 -- 收斂規劃輸入

1. `READ` 使用者需求，以及專案根目錄下符合 `specs/<三位數編號>-<名稱>/spec.md` 的檔案清單（以 `ls specs/[0-9][0-9][0-9]-*/spec.md` 取得；沒有符合的檔案時清單為空），建立「規劃輸入」。
2. `THINK` 決定「目標 spec」：使用者指定 spec.md 路徑或功能目錄時使用該 spec，未指定且清單只有一份時使用該份，其餘情況視為未決定。
3. `CHECK` 「目標 spec」不存在時，告知使用者需要先產出 spec.md（可使用 `s-specify`）並停止執行；清單有多份且使用者未指定時，列出清單請使用者指定並停止執行。
4. `READ` 「目標 spec」所在目錄的 `spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/` 下的所有檔案、`data/` 下的所有檔案與 `ui/plan.md`（不存在的略過），加入「規劃輸入」。
5. `CHECK` `plan.md` 存在、但 `techstack.md` 與 `research.md` 都不存在時，告知使用者需要先做技術研究（可使用 `technical-research`）並停止執行；`plan.md` 不存在，且專案根目錄在 `specs/`、`.agents/`、`.claude/` 以外沒有應用程式原始碼時，告知使用者需要先做系統分析（可使用 `system-analysis`）並停止執行。
6. `READ` `plan.md` 不存在時，讀取與 spec.md 需求相關的既有程式碼：路由或處理器、錯誤訊息、資料存取模組、畫面元件，以及測試設定檔（例如 `pyproject.toml`、`package.json`、測試框架設定），加入「規劃輸入」；`plan.md` 存在時略過本步驟。
7. `WRITE` 「目標 spec」所在目錄已有 `testplan.md` 時，詢問使用者是否覆寫；沒有時略過本步驟與下一步。
8. `CHECK` 使用者回覆：同意覆寫時進入 Phase 2；不同意或未回覆時，回報沒有修改 `testplan.md` 並停止執行。

完成條件：「規劃輸入」已包含目標 spec 目錄的 spec.md，以及 plan.md 與技術研究結果或相關的既有程式碼，且目錄沒有 `testplan.md` 或使用者已同意覆寫；或已停止執行並回報原因。

## Phase 2 -- 規劃測試

1. `READ` 規劃測試時，讀取 `rules/測試計劃-格式規範.md` 的所有 Rule，建立「測試計劃檢查清單」。
2. `THINK` 依「規劃輸入」與已載入的「測試計劃檢查清單」，決定測試範疇、測試組、seam、測試案例、需求涵蓋、測試資料與環境、風險與未涵蓋，建立「測試規劃」。
3. `CHECK` 逐條驗證「測試計劃檢查清單」；未通過時修正「測試規劃」。

完成條件：「測試規劃」已通過「測試計劃檢查清單」。

## Phase 3 -- 產出 testplan.md

1. `READ` `templates/testplan.md` 與 `templates/testplan.example.md`，載入骨架與範例，命名載入結果為「testplan 樣板組」。
2. `WRITE` 依「testplan 樣板組」將「測試規劃」寫入「目標 spec」所在目錄的 `testplan.md`，不修改目錄中的其他檔案。
3. `DELEGATE` 在本 Skill 目錄執行 `uv run --script scripts/check_testplan.py --spec <目標 spec 絕對路徑> --testplan <testplan.md 絕對路徑>`，從標準輸出取得 JSON「testplan 查核結果」；若缺少 `uv`，依 https://docs.astral.sh/uv/getting-started/installation/ 的目前平台安裝說明安裝後重試，安裝失敗時回報原因並停止。
4. `CHECK` 退出狀態為零、標準輸出為可解析的 JSON，且「testplan 查核結果」的 `findings` 為空；不為空時依每個問題修正 `testplan.md` 後重新執行步驟 3 與本步驟；退出狀態不為零時依標準錯誤輸出修正參數後重新執行步驟 3，仍失敗時回報原因並停止。

完成條件：`testplan.md` 已寫入目標 spec 目錄，且「testplan 查核結果」的 `findings` 為空。

## Phase 4 -- 確認測試計劃

1. `WRITE` 向使用者展示 `testplan.md` 路徑、各測試組的 seam 數與案例數、「不納入」的需求與理由、「風險與未涵蓋」，以及「testplan 查核結果」，請使用者明確確認。
2. `CHECK` 使用者回覆：要求修改時，依回覆修正「測試規劃」後返回 Phase 3；明確確認時，回報 `testplan.md` 已可交給 `tdd` 依案例編號開發；未明確確認時停止執行。

完成條件：使用者已明確確認目前版本的 `testplan.md`；或使用者未確認，已停止執行。
