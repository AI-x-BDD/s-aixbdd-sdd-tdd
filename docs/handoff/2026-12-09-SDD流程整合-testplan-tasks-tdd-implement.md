# 交接：SDD 流程整合 testplan、tasks、tdd、implement（2026-12-10 更新）

> 本文件寫於 2026-12-09，2026-12-10 改寫成完成狀態。之後狀態可能已改變，開始動作前先用 `git status`、`git log` 確認。

## 結果

`testplan` 和 `tdd` 已接進 SDD 流程。四輪施工與驗收全部完成，已 push 到 `origin/main`（commit `266f908`）。沒有等待確認的事項，也沒有剩下的施工步驟。

```
/s-specify → /technical-research → /system-analysis → /testplan → /tasks → /implement
```

`implement` 遇到 `/tdd 紅燈|綠燈|重構 <案例編號>` 任務時，讀取 `tdd` 的 SKILL.md，只執行該步驟。

| 輪次 | 內容 | 工作項 | 驗收 |
| --- | --- | --- | --- |
| 1 | 五個 Skill 的流程整合 | W1～W17 | S1～S8 與 analyze、converge 回歸通過 |
| 2 | Checkpoint 範圍、`[非 TDD]` 任務也 commit、Convergence 任務的原因 | W18～W22 | S3 通過；S7 兩次中一次未通過，由第 3 輪處理 |
| 3 | `check_tasks.py` 檢查 Convergence Phase、`[非 TDD]` 的 commit 主旨只取第一句 | W23、W24 | S7、S9 通過；S3 有一處未通過（反引號），由第 4 輪處理 |
| 4 | commit 主旨去掉反引號 | W25 | S3（T001～T005）通過 |

完整紀錄在 `specs/skill-engineering/08-testplan-SDD流程整合/`：

- `rca-report.md`：驗收條件、根因 R1～R11、使用者的確認紀錄。
- `blueprint.md`：To-Be SOP、差異表、約束分配、工作項、每一輪的驗收結果。
- `testplan.example.draft.md`、`tasks.example.draft.md`：使用者同意的 Artifact Example 草稿。正式範例在兩個 Skill 的 `templates/`。

## 未處理的發現

下列項目都不影響目前的流程。要處理時，用 `skill-engineering` 開新的一輪。

### 規則與 Skill 內容

1. 測試計劃規則 Rule 8 最後一點仍寫「程式碼位置」，但 Rule 1 已改為「斷言來源」。位置：`.agents/skills/testplan/rules/測試計劃-格式規範.md:332`。
2. `analyze` 與 `converge` 不讀 testplan.md，所以不會檢查 testplan 與 tasks 的對應。產生 tasks.md 時由 `check_tasks.py` 檢查。
3. 任務驗證規則 Rule 1 的 Good Example 有兩組範例，沒有 `### Example` 子標題。位置：`.agents/skills/implement/rules/任務驗證-格式規範.md`。
4. 結構診斷有 3 個 `warning`，沒有 `error`：
   - tasks REF003：任務清單規則在兩個步驟重複載入。
   - implement SOP008 × 2：「決策檢查清單」「專案衛生檢查清單」的載入步驟沒有緊接第一個使用它的步驟。

### 驗收時觀察到的執行行為（驗收模型是 haiku）

5. 執行者直接讀取 tasks.md 的內容，違反任務實作規則 Rule 3。第 3、4 輪的 S3 各發生一次。
6. 執行者沒有在 T001 完成時執行 Setup 的 Checkpoint，到最後才補做。只有第 3 輪的 S3 發生。

### 還沒有證據的部分

7. `check_tasks.py` 的 Convergence 檢查只由 S9 證明有效。S7 的執行者第一次就寫對，所以還沒有看過它在實際執行中擋下錯誤。
8. 專案若有會跑測試的 pre-commit hook，紅燈 commit 可能被擋。`implement` 的處理方式是記入決策紀錄、不停止。這是推論，沒有測試過。

## 使用者已做的決定（不要再問）

| 主題 | 決定 |
| --- | --- |
| 任務拆法 | 每個 testplan 案例拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。沒有東西可以重構時，寫「沒有修改」並打勾 |
| 非 TDD 任務 | Setup 與 Polish 標 `[非 TDD]` 並寫出原因。Foundational 只放環境，共用程式由第一個需要它的綠燈任務建立 |
| NFR | 每條都要有涵蓋方式：可斷言的寫成 TDD Slice，需要統計量測的寫成 NFR 驗證案例 |
| 開發順序 | `testplan` 依 User Story 之間的依賴決定，不依 spec 優先序；`tasks` 照這個順序排 Phase |
| Journey | 每個 User Story 恰好一條。故事內順序：資料庫 Slice → 後端 Slice → Journey → 前端 Slice → NFR 驗證 |
| 打勾 | 由 `implement` 在驗證通過後，用 `tasks_state.py check` 打勾，不直接編輯 tasks.md |
| commit | 每個任務打勾後建立一個 commit，內容是本任務的修改加 tasks.md 的打勾。受阻的任務不 commit |
| commit type | 紅燈 `test`、綠燈 `feat`、重構 `refactor`、`[非 TDD]` `chore` |
| commit 主旨 | `/tdd` 任務用「<案例編號> <案例名稱>」。`[非 TDD]` 任務用「<任務 ID> <任務描述的第一句，去掉反引號>」 |
| Checkpoint | Foundational 只確認測試命令能執行、資料庫能連線。型別檢查、lint、伺服器啟動與前端建置，在開發順序 1 的 User Story Phase 確認 |

## 之後修改這些 Skill 時

1. 用 `skill-engineering` 主導，沿用紀錄目錄 `specs/skill-engineering/08-testplan-SDD流程整合/`。
2. 只改 `.agents/skills/` 這一側，再執行 `scripts/sync-skills.sh --from agents` 與 `scripts/sync-skills.sh --check`。
3. 驗收子代理用 `general-purpose`。使用者的 `settings.json` 把子代理模型強制為 haiku。
4. 這五個 Skill 不屬於 skill-engineering 家族，不需要執行 `sync-family`。
5. 換電腦時，把 `docs/handoff/新電腦設定/memory/` 的記憶檔複製到新電腦的專案記憶目錄（`~/.claude/projects/<專案路徑轉成的目錄名稱>/memory/`）。
