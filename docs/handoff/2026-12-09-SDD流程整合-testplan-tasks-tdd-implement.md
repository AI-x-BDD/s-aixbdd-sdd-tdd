# 交接：SDD 流程整合 testplan、tasks、tdd、implement（2026-12-09 17:33 CST）

> 本文件寫於 2026-12-09 17:33 CST。當時每一項敘述都是真的，但之後狀態可能已改變。開始動作前，先用 `git status`、`git log` 確認目前狀態。

## 結果

目標：把 `testplan` 和 `tdd` 接進 SDD 流程，流程變成：

```
/s-specify → /technical-research → /system-analysis → /testplan → /tasks → /implement
```

`implement` 遇到 `/tdd 紅燈|綠燈|重構 <案例編號>` 任務時，改由 `tdd` 執行該步驟。

目前完成 `skill-engineering` SOP 的 Phase 1～3：

- 根因報告：使用者已確認。
- 工程藍圖：已寫好，**還在等使用者確認（Phase 4）**。

**還沒有修改任何 Skill**，也還沒有 commit。

## 目前進度

| 步驟 | 內容 | 狀態 |
| --- | --- | --- |
| 1 | 分析需求，兩輪 clarify（6 題） | 完成 |
| 2 | Artifact Example 草稿（testplan、tasks） | 完成，使用者回覆「同意」，沒有修改內容 |
| 3 | skill-engineering Phase 1（蒐證、驗收條件 E1～E25、情境 S1～S8） | 完成 |
| 4 | skill-engineering Phase 2（根因報告 R1～R8） | 完成，使用者已確認 |
| 5 | skill-engineering Phase 3（工程藍圖 W1～W17） | 完成 |
| 6 | skill-engineering Phase 4（使用者確認藍圖） | **等待中**：已送出藍圖，使用者還沒確認 |
| 7 | skill-engineering Phase 5（施工、同步、驗收） | 未開始 |

## 先做什麼（新電腦）

1. **舊電腦要先 commit 並 push**：下列檔案在舊電腦上還沒 commit（`git status` 會顯示 untracked）。不 push 的話，新電腦拿不到：
   - `specs/skill-engineering/08-testplan-SDD流程整合/`（4 個檔案）
   - 本交接文件
   - `docs/handoff/新電腦設定/memory/` 新增的 4 個記憶檔與更新的 `MEMORY.md`
2. 在新電腦 `git pull`。
3. 確認 `.agents/skills` 和 `.claude/skills` 一致：`scripts/sync-skills.sh --check`。
4. 把 `docs/handoff/新電腦設定/memory/` 的記憶檔，複製到新電腦的 Claude Code 專案記憶目錄（`~/.claude/projects/<專案路徑轉成的目錄名稱>/memory/`）。其中 `tdd-commit-each-step.md` 和本次的決定 E24 直接相關。
5. 讀以下檔案，取得完整脈絡（本文件不重抄它們的內容）：
   - `specs/skill-engineering/08-testplan-SDD流程整合/rca-report.md`：驗收條件 E1～E25、驗收情境 S1～S8、根因 R1～R8，以及使用者的確認紀錄。
   - `specs/skill-engineering/08-testplan-SDD流程整合/blueprint.md`：To-Be SOP、差異表、刪除項目、約束分配 C1～C44、施工工作項 W1～W17 與工作項內容。
   - `specs/skill-engineering/08-testplan-SDD流程整合/testplan.example.draft.md`、`tasks.example.draft.md`：使用者同意的 Artifact Example。施工 W11、W14 以它們為新範例的結構依據。
6. 等使用者貼上「下一步提示詞」（本文件最後），再進入 Phase 4 → Phase 5。

## 使用者已做的決定（不要再問）

### Clarify Round 1、2

| 題 | 決定 | 內容 |
| --- | --- | --- |
| 1 | 1-1 | 每個 testplan 案例（TDD Slice、Acceptance Journey）拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。沒有東西可以重構時，重構任務寫「沒有修改」並打勾 |
| 2 | 2-1 | Setup 與 Polish 標 `[非 TDD]` 並寫出原因。Foundational 只放環境，不預先寫共用程式（連線池、錯誤回應格式），共用程式由第一個需要它的綠燈任務建立 |
| 3 | 3-1 | 每條 NFR 都要有涵蓋方式：可斷言的寫成 TDD Slice；需要統計量測的寫成「NFR 驗證」案例（不屬於 TDD 循環，由 tasks 排成 `[非 TDD]` 任務）；新增「NFR 涵蓋」表 |
| 4 | 4-1 | `tdd` 與 `implement` 一起改：`tdd` 新增單一步驟模式與重構步驟；`implement` 依任務的步驟標籤呼叫 `tdd` |
| 5 | 5-1 | `testplan` 依 User Story 之間的依賴決定開發順序（不依 spec 優先序），`tasks` 照這個順序排 Phase。001 的順序是 US2 → US3 → US1 |
| 6 | 6-1 | 每個 User Story 恰好一條 Acceptance Journey，驗證 Independent Test；故事內順序：資料庫 Slice → 後端 Slice → Journey → 前端 Slice → NFR 驗證 |

### Artifact Example 審閱點

使用者回覆「同意」，C、E、J、L、M、N 都依草稿設計：

- C：Fixtures 加「最早可用」欄。
- E：案例編號跨 User Story 連續。
- J：意圖驗證放在綠燈任務內做。
- L：Phase 標題保留 Priority 並寫出開發順序；🎯 MVP 標在開發順序 1。
- M：NFR 驗證放在相關 User Story 的最後；跨故事的放 Polish。
- N：任務數量多是預期的結果。

### 根因報告確認（使用者原文）

> 驗收條件 E1～E25 正確完整，適用範圍都是通用；同意根因 R1～R8；推定的 E6、E9、E10、E15、E17、E19、E22、E25 全部保留；E24 選 (a)：implement 在每個 /tdd 任務以 tasks_state.py check 打勾之後 commit，一個 commit 包含本任務的程式或測試修改與 tasks.md 的打勾；[非 TDD] 任務不 commit。

### E24「打勾」的意思（使用者問過，已回答）

- 「打勾」是把 tasks.md 任務行的 `- [ ]` 改成 `- [X]`。
- 打勾的是 `implement`。驗證通過後，它只能用 `uv run --script scripts/tasks_state.py check <tasks.md> <任務 ID> ...` 打勾，不能直接編輯 tasks.md（`.agents/skills/implement/SKILL.md` Phase 2 步驟 12）。
- commit 在打勾之後建立，所以一個 commit = 本任務的修改 + tasks.md 的打勾。
- 不採用「先 commit 再打勾」，因為打勾的修改會混進下一個任務的 commit。

## 會影響施工的細節

1. **只改 `.agents/skills/` 這一側**，改完執行 `scripts/sync-skills.sh --from agents`，再執行 `scripts/sync-skills.sh --check`（`CLAUDE.md` 規則 4）。兩側目前一致（本次已用 `diff -rq` 確認）。
2. **紀錄目錄已改名**：草稿原本放在 `08-sdd-testplan-tasks-tdd-整合/`。執行 `next_record_dir.py` 後，改成慣例名稱 `08-testplan-SDD流程整合/`。不要再用 `next_record_dir.py` 另開 09。
3. **刪除項目需要使用者同意**：藍圖第 3 節列了刪除項目（testplan 的 P1-6 與「沒有 plan.md」分支、tasks Rule 1 第 1 點、Rule 5 第 1～2 點、tasks 樣板的 Parallel Example 與 Parallel Team Strategy、Notes 的 commit 那一行、tdd 的「重構留給 code-review」）。使用者確認藍圖時，要包含同意這些刪除（`CLAUDE.md` 規則 5）。
4. **委派 tdd 的方式**：implement 讀取 `.agents/skills/tdd/SKILL.md`（不存在時讀 `.claude/skills/tdd/SKILL.md`）並照著執行，不使用 Skill 工具呼叫。這是比照 `tasks` 委派 `clarify` 的做法，讓 Codex 等其他 agent 也能執行。
5. **E24 的 commit 會改動使用者刻意設的規則**：`implement/rules/任務實作-格式規範.md` Rule 1 原本寫「不得執行 `git commit`」。藍圖 W16 改為只允許 Phase 2 為 `/tdd` 任務建立 commit。commit message 格式：`<type>(<spec 目錄名稱>): <案例編號> <案例名稱>`，type 依步驟為紅燈 `test`、綠燈 `feat`、重構 `refactor`。
   - 風險（推論，未驗證）：專案若有會跑測試的 pre-commit hook，紅燈 commit 可能被擋。藍圖寫的處理方式是 commit 失敗時記入決策紀錄、不停止。
6. **check_testplan.py 的解析一定要改**：現在用 `^### ([A-Z]+)-(\d+)` 找案例。新格式是 `### US<n> …` 節底下的 `#### <ID>`，所以 W12 必須改，否則查核會失效。
7. **check_tasks.py 需要新增 testplan.md 的部位定位**：現在只認 backtick 與「」引號的部位，`testplan.md` → `BE-04` 這種案例編號沒有對應的檢查（W15）。
8. **`tasks_state.py`、`pending_gaps.py` 預期不用改**：任務行仍是 `- [ ] T001 ...`，步驟標籤寫在描述中。這是推論，由驗收情境 S3、S7 驗證。
9. **`analyze`、`converge` 預期不用改**：綠燈任務會引用受約束欄位，所以仍算「實作任務」。這是推論（rca-report H4），驗收時要在 S2 的產出上各執行一次確認。
10. **testplan 範例重寫的規則（W11）**：
    - 現行範例假設 001「沒有 plan.md」。新範例要改成假設有 plan.md、contracts、data、ui，斷言來源指向這些文件。
    - 現行 57 個案例依需求依據的 US 情境編號分到 US2、US3、US1，並重新編號。
    - 現行 FE-01 拆成三條 Journey，每個 User Story 一條。
11. **驗收情境的輸入不能用 001 的範例**（驗收條件規則 Rule 4）：S1 要新建一個測試用的 spec 目錄，需要包含：
    - 3 個 User Story，其中 P1 依賴 P2。
    - NFR 3 條：一條可斷言、一條需統計量測、一條無法自動化。
    - plan.md、research.md、techstack.md、contracts、data、`ui/plan.md`、`notification/plan.md`。
12. **驗收子代理**：依使用者的全域設定，委派 subagent 用 `general-purpose`，不要用 `fork`；模型由 `settings.json` 強制為 `haiku`，不需另外指定（skill-engineering Phase 5 步驟 12～13 的「驗收模型」照此選）。
13. **不屬於 skill-engineering 家族**：這次改的是 testplan、tasks、tdd、implement、notification-plan，不是家族的 9 個 Skill，所以不需要執行 `sync-family`。
14. **notification-plan 也要改**：它回報的下一步原本是 `tasks`，要改為 `testplan`（W9，R8）。

## 本次對話的回應內容摘要

1. 使用者提出需求，我讀了四個 Skill，問了第 1 輪 3 題。第一次回覆在問題 2 中途斷掉，使用者要求「再跑一次」，我重新確認 repo 沒變（`9949050`），再完整列出 3 題。
2. 第 2 輪 3 題，問 tdd／implement 範圍、User Story 依賴順序、Journey 安排。
3. 寫出兩份 Artifact Example 草稿，並說明我的理解（藍圖第 2 節 description 的內容就是這份理解）。
4. 使用者「同意」後，用 `skill-engineering` 寫出根因報告。
5. 使用者問「什麼是打勾、誰打勾」，我做了說明（見上方「E24 打勾的意思」）。
6. 使用者確認根因報告，我寫出工程藍圖，等待確認。

## 建議使用的 Skills

- `skill-engineering`：從 Phase 4 繼續（記錄確認、Phase 5 施工與驗收）。一定要用它主導，不要自己直接改 Skill。
- `skill-form-description`：W1～W4。
- `skill-form-sop`：W5～W9。
- `skill-form-rule`：W10、W13、W16。
- `skill-form-template`：W11、W14。
- `skill-form-script`：W12、W15。
- `skill-derive-rule`：W17（抽出 tdd 的 `rules/重構-格式規範.md`）。
- `conventional-commits`：舊電腦 commit 交接檔，或施工完成後 commit 時使用。

## 確定程度

- **已查證**（2026-12-09 17:33，本次對話中實際讀取或執行）：
  - Skill 檔案的現況與行號。
  - `audit_skill.py` 結構診斷：4 個 Skill 都沒有 error，tasks 有 1 個 warning（REF003）。
  - 兩側 skills 一致。
  - git 在 `main`，`HEAD` 是 `9949050`，只有 `08-testplan-SDD流程整合/` 是 untracked（寫本文件之前）。
- **推論**：上方細節 5、8、9 的風險與「不用改」的判斷。
- **尚未驗證**：所有施工效果，以及 S1～S8 驗收情境。

## 下一步提示詞

使用者在新電腦確認藍圖時，貼上這段：

```
確認工程藍圖 specs/skill-engineering/08-testplan-SDD流程整合/blueprint.md：同意全部施工工作項 W1～W17 與第 3 節列出的所有刪除項目，implement 以讀取 tdd 的 SKILL.md 方式委派。請把確認內容記入藍圖的確認紀錄，進入 skill-engineering Phase 5 施工與驗收。
```
