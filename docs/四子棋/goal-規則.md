# /goal 執行規則（四子棋 MVP，Codex 與 Claude Code 共用）

2026-12-12 由 Claude Code（Opus 5.5）起草，Codex（GPT-6.3-Astra）審查後修訂（審查內容見 `goal-討論-codex.md`）。這次由 Codex 執行。

`/goal` 的條件最多 4,000 字，所以細節寫在這裡。執行的 AI 每一輪開始前都要遵守本檔。

## 1. 依據

- 步驟與提示詞：`docs/四子棋/workflow-提示詞-v1.md`，依 Step 順序執行。斜線指令（例如 `/testplan`）是步驟標籤，執行方式見第 2 節。
- 需求：`docs/四子棋/需求與設計資料.md`、`docs/四子棋/對局示意圖.png`。
- 範圍（使用者 2026-12-12 確認全部照建議）：同機雙人、對局狀態放後端記憶體、簡單的垂直落下動畫、沒有「玩法」按鈕、前端只有 Playwright E2E、覆蓋率只量後端、程式放在 `connect-four/backend` 與 `connect-four/frontend`。需求資料中標為「待決定」的項目以這裡為準，不再問。
- spec 目錄：`specs/005-connect-four/`。開始前先查 `specs/`：005 不存在或已屬本功能就使用；被別的功能占用時停止並回報衝突。

## 2. 怎麼執行 Skill

1. 從 repo 根目錄讀取專案的 `.agents/skills/<名稱>/SKILL.md`，依它的 SOP 讀取 rules、templates、scripts 並執行。不要使用家目錄（`~/.claude/skills/`、`~/.agents/skills/`）的同名 Skill：`implement`、`tdd`、`code-review` 有同名的全域版。
2. 使用者授權依流程使用 `s-specify` 與 `clarify`。這兩支設定為只能手動觸發，所以用讀取 `SKILL.md` 的方式執行。
3. 腳本從該 Skill 目錄執行，參數用絕對路徑。
4. `system-analysis` 會委派 Planner，`code-review` 會平行啟動兩個審查子代理。委派時傳入相同的專案路徑、本檔的禁止事項與責任範圍。無法委派時記為未完成，不得跳過。

## 3. 使用者不在場時怎麼回答提問

使用者授權 AI 代為回答下列提問：`clarify` 的選項題、覆寫詢問、`testplan.md` 的確認。每一次代答都要註明「代理決定，未經使用者驗證」。

1. **先檢查推薦選項有沒有偏離**。下列情況視為偏離：
   - 和第 1 節的範圍或需求資料矛盾。
   - 擴大範圍，例如線上對戰、資料庫、帳號登入、多難度、「玩法」按鈕、前端單元測試。
   - 會修改第 5 節禁止修改的檔案。
2. **沒有偏離**：採用推薦選項。
3. **有偏離**：改選符合第 1 節的選項；沒有時選範圍最小、最容易改回來的選項。所有選項都違反需求時，記為「待決」，不選違規選項，先做不依賴它的工作。
4. **沒有推薦選項**：選範圍最小、最容易改回來的選項。
5. **覆寫詢問**：只在重做本次產生、尚未被下游引用的同一步驟檔案時同意覆寫，覆寫前先比對差異。實作開始後，不得覆寫 `testplan.md`、`tasks.md`；保留案例編號、任務 ID 與勾選狀態。
6. **testplan 確認**：依 `workflow-提示詞-v1.md` Step 4 的審查清單逐項自查並保存證據。全部通過才回覆「確認 testplan.md」；不通過就回覆修改內容。3 輪仍不通過就停止相依工作並回報。
7. **實作開始後的上游修訂**：在既定需求內局部修訂 `testplan.md` 或其他規劃文件（例如 Step 9 的上游缺口），沿用代理自查，改完重跑第 6 節兩份查核。會改變需求、驗收預期或既有案例編號、任務 ID 的修訂，列為「待決」，不自己決定，先做不依賴它的工作。
8. **紀錄**：每次代答寫進 `docs/四子棋/自動決策紀錄.md`，一題一列：時間、Step、問題、選項、推薦選項、實際選擇、理由、依據、決策者（代理）。

## 4. 測試失敗與 bug

- 依 TDD 修正：先有會失敗的測試，再改實作。不得修改測試的預期值來讓測試通過，不製造假紅燈或空 commit。
- 同一個問題修 2 次仍失敗：先諮詢 advisor（有的話）。
- 程式錯誤第 3 次仍失敗：記錄問題，**改用其他方法繼續修這個任務**，不要跳過。只有環境限制、憲法衝突與它們的相依任務，才依 `implement` 的 SOP 標為受阻。
- 不屬於 `/implement` 任務的問題（例如 Step 8～10 的修正）第 3 次仍失敗：保留失敗的測試，把問題、試過的做法、錯誤訊息寫進 `自動決策紀錄.md` 的「未解決」一節，改做不依賴它的工作。
- 停止本段 goal 的條件：同一個阻礙連續 3 個 goal 回合都沒有進展、已經沒有其他可做的工作、而且需要使用者處理或外部變更才能推進。這時回報失敗證據、已試做法與解除條件。修 3 次失敗不等於 3 個回合。

## 5. 禁止事項

- 不修改 1A2B 的程式（`backend/`、`frontend/`）與 `specs/001`～`004`。
- 不修改 `.agents/skills/`、`.claude/skills/`。
- 不刪除既有檔案，不改寫 git 歷史，不 force push。
- **不推送到任何 remote**。手冊中「推送到 origin 與 wsa」只做本機 commit。
- commit 時逐檔列出要提交的檔案，不要整個目錄加入；排除建置輸出、快取與測試輸出（`node_modules/`、`target/`、`dist/`、`test-results/`、`playwright-report/`、覆蓋率報告）。
- 根目錄 `README.md` 只改「道館 4 各題的作品」一節，保留文末官方區塊、`VERSION` 與 `AGENTS.md` 規定的結構。
- 不跨段：只做本段 goal 指定的 Step。

## 6. 證據、通過標準與進度

每完成一個 Step，在對話中列出：工作目錄、執行的命令、退出碼、關鍵數值、報告路徑、當時的 HEAD 與未提交的變更。零項測試、必要案例被略過、舊截圖都不算通過。

**查核命令**（從 repo 根目錄執行）：

```sh
spec_dir="$PWD/specs/005-connect-four"
(cd .agents/skills/testplan && uv run --script scripts/check_testplan.py --spec "$spec_dir/spec.md" --testplan "$spec_dir/testplan.md")
(cd .agents/skills/tasks && uv run --script scripts/check_tasks.py --spec-dir "$spec_dir" "$spec_dir/tasks.md")
(cd .agents/skills/implement && uv run --script scripts/tasks_state.py status "$spec_dir/tasks.md")
```

- `check_testplan.py`：退出碼 0，JSON 的 `findings` 為空。
- `check_tasks.py`：退出碼 0，JSON 的 `issues` 為空、`tasks` 大於 0；`warnings` 另外列出。
- `tasks_state.py status`：`format_issues` 為空、`done` 等於 `total` 且大於 0、`scope.remaining` 為空。驗收時不要加 `--reset`（它會清除受阻紀錄）。另看 `/implement` 完成報告的受阻數為 0。

**起始狀態**：Goal 1 開始時，把 `git status --short -uall` 與 HEAD 記進進度檔，之後的段落用它核對有沒有遺漏或多出的變更。

**進度檔** `docs/四子棋/goal-進度.md`：每個 Step 結束時更新，寫目前完成到哪個 Step、下一步、未解決的問題、`review_base`（見 Step 5a）。新對話開始時先讀這個檔，並核對檔案與 git 狀態。

## 7. 環境

- 首版不用資料庫。只有選定的建置或測試命令需要容器時才用 Docker（使用者已啟動）。
- Setup 要實際驗證：Maven 能下載依賴並跑測試、npm 能安裝與建置、Playwright Chromium 已安裝、經 Vite proxy 打到真的後端的煙霧測試能通過。
- 不使用 1A2B 的連接埠：8000、5173、3307、8010、5180。使用前先確認選定的埠可用。只停止本次啟動的服務。

## 8. 每段 goal 的共同做法

讀取本檔、Workflow 手冊、本段完成條件與既有進度。先核對工作目錄與上次證據，再實際執行本段第一個還沒通過的項目，驗證後接著做下一項。仍有可做的工作就繼續，不等待使用者說「繼續」。遇到阻礙先做不依賴它的項目。所有完成條件都有證據才宣告本段完成。
