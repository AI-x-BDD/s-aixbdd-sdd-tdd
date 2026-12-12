# 用 /goal 模式跑四子棋 Workflow：方案（Codex 與 Claude Code 共用）

2026-12-12。Claude Code（Opus 5.5）起草，Codex（GPT-6.3-Astra）審查後修訂。**這次由 Codex 執行。**

- 規則：`docs/四子棋/goal-規則.md`（兩個工具共用）
- 每一步的提示詞與檢查清單：`docs/四子棋/workflow-提示詞-v1.md`
- Codex 的審查意見：`docs/四子棋/goal-討論-codex.md`

## 1. 做法

1. 把 Workflow 分成 4 段，每段一個 goal、一個新對話。
2. 每段只貼一行 goal 提示詞。AI 依 `goal-規則.md` 自己一步步做，遇到選項題自己選推薦選項（先檢查有沒有偏離），把每次代答記進 `自動決策紀錄.md`。
3. 每段做完，你看一下結果，再開新對話貼下一段。
4. 全部做完，你親自玩一次，再自己推送。

| 段 | 範圍 | 做完你要看 |
| --- | --- | --- |
| Goal 1 規劃 | Step 0～5a：憲法、spec、技術選型、系統分析與雛形、測試計畫、任務、一致性檢查，commit 規格 | `自動決策紀錄.md`、`ui/index.html` 和示意圖比對、`testplan.md` |
| Goal 2 實作 | Step 6：建立 `connect-four/`，逐任務紅燈、綠燈、重構 | 兩端測試、受阻任務 |
| Goal 3 品質 | Step 7 自動部分、Step 8～10：E2E 截圖、覆蓋率、收斂、程式碼審查 | `docs/四子棋/qa/` 截圖、決策紀錄的「未解決」 |
| Goal 4 文件 | Step 11：README 與測試結果，只 commit | 照 README 啟動，自己玩 |

## 2. 兩個工具的差異

| 項目 | Codex（這次） | Claude Code |
| --- | --- | --- |
| 會不會自己繼續 | 會。目標還在、有工作可做時自動開下一輪；一輪沒有呼叫任何工具時會停止續跑 | 會。每輪結束由另一個小模型判斷條件，沒達成就繼續 |
| 判斷完成的方式 | Codex 自己讀檔、跑命令判斷 | 評估模型只看對話，所以證據要印在對話裡 |
| 輪數上限 | 沒有硬性輪數上限，只能設 token 預算 | 條件可寫「N 輪後停止」 |
| 無人看管的權限 | `codex -a never -s danger-full-access`（`workspace-write` 會保護 `.agents` 與 `.git`，寫不了憲法也不能 commit） | auto mode |
| 管理指令 | `/goal` 看狀態、`/goal edit`、`/goal pause`、`/goal resume`、`/goal clear` | `/goal` 看狀態、`/goal clear` |

兩邊都適用的寫法：完成條件寫成「有證據的檢查」，並要求把證據印在對話裡；停止條件用「同一阻礙連續 3 輪沒有進展就停止並回報」（`goal-規則.md` 第 4 節），不靠輪數。

## 3. 開始前

1. Docker 已啟動（你已完成）。
2. 在專案根目錄開新的 Codex 對話。權限要是 `approval_policy=never`、`sandbox_mode=danger-full-access`：可以用 `codex -a never -s danger-full-access` 啟動，或在既有 Codex 中用 `/clear` 開新對話（目前那個 pane 已是這個權限）。
3. **風險提醒**：`danger-full-access` 讓命令可以寫整台電腦。`goal-規則.md` 第 5 節已列出禁止事項，但這是靠 AI 遵守，不是系統限制。

## 4. 四段 goal 提示詞

### Goal 1：規劃（Step 0～5a）

```
/goal 依 docs/四子棋/goal-規則.md 第 8 節的做法，實際執行 docs/四子棋/workflow-提示詞-v1.md 的 Step 0 到 Step 5a（實際建立並查核文件，不只是提出計畫）。testplan 依規則第 3 節代理確認。完成條件，全部要有證據：(1) .agents/constitution/shared.md 與 .agents/constitution/skills/implement/code.md 存在且內容符合 Step 0；(2) specs/005-connect-four/ 有 spec.md、checklists/requirements.md、research.md、techstack.md、plan.md、contracts/openapi.yaml、ui/plan.md、ui/index.html、testplan.md、tasks.md、analysis.md；(3) 已操作 ui/index.html 並和 docs/四子棋/對局示意圖.png 比對；(4) 規則第 6 節的 check_testplan.py 的 findings 為空、check_tasks.py 的 issues 為空且 tasks 大於 0；(5) analysis.md 沒有 CRITICAL；(6) 規格已逐檔 commit，review_base 已記進 docs/四子棋/goal-進度.md；(7) 自動決策紀錄.md 列出每次代答；(8) 起始狀態已記進 goal-進度.md。停止條件依規則第 4 節。不推送。
```

### Goal 2：實作（Step 6）

```
/goal 依 docs/四子棋/goal-規則.md 第 8 節的做法，從 docs/四子棋/goal-進度.md 接續，實際執行 docs/四子棋/workflow-提示詞-v1.md 的 Step 6，依 specs/005-connect-four/tasks.md 逐 Phase 完成全部任務。完成條件，全部要有證據：(1) 規則第 6 節的 tasks_state.py status 顯示 format_issues 為空、done 等於 total、scope.remaining 為空，完成報告的受阻數為 0；(2) 每個 Phase 的 Checkpoint 結果與 commit 可對照；(3) connect-four/backend 完整測試、connect-four/frontend 建置與 Playwright 完整測試都通過且測試數大於 0；(4) git status --short -uall 沒有建置輸出或快取；(5) goal-進度.md 已更新。停止條件依規則第 4 節。不推送。
```

### Goal 3：品質迴圈（Step 7 自動部分、Step 8～10）

```
/goal 依 docs/四子棋/goal-規則.md 第 8 節的做法，從 docs/四子棋/goal-進度.md 接續，實際執行 docs/四子棋/workflow-提示詞-v1.md 的 Step 7（改成 Playwright：機器人模式玩家點 4、6、5、7 欄，驗證機器人回 4、4、3 且玩家獲勝；雙人模式點 1、2、1、2、1、2、1 欄，驗證 A 獲勝；另驗滿欄、重新開始、再玩一局、和局、滿盤又連四判勝；兩種模式各截一張本次結束畫面存到 docs/四子棋/qa/）、Step 8、Step 9、Step 10（審查起點用 goal-進度.md 的 review_base）。完成條件，全部要有證據：(1) 上述 E2E 斷言通過，兩張截圖是本次產生；(2) JaCoCo 報告中規則、機器人、API 的未覆蓋分支都已補在既有案例，或在自動決策紀錄寫明不補或待決的理由；(3) convergence.md 最新一輪是「已收斂」；(4) 最後一輪 code-review 沒有未解的規範硬性違反、spec 缺漏、超出範圍或實作錯誤；(5) 以最後版本驗證：已重跑 /converge 與受影響的 E2E、截圖是最新的；兩端完整測試與後端覆蓋率命令都成功，兩端測試數各大於 0、失敗與錯誤數為 0、必要案例沒有略過，未通過不得宣告完成；(6) goal-進度.md 已更新。停止條件依規則第 4 節。不推送。
```

### Goal 4：文件（Step 11，只 commit）

```
/goal 依 docs/四子棋/goal-規則.md 第 8 節的做法，從 docs/四子棋/goal-進度.md 接續，實際執行 docs/四子棋/workflow-提示詞-v1.md 的 Step 11，只 commit 不推送。完成條件，全部要有證據：(1) 以最後版本依新的 connect-four/README.md 實際跑過啟動、兩端完整測試與後端覆蓋率，全部成功、兩端測試數各大於 0、失敗與錯誤數為 0、必要案例沒有略過（未通過不得宣告完成），README 記錄日期、通過／失敗／略過數與覆蓋率；(2) 根目錄 README.md「道館 4 各題的作品」寫出第二題的程式、spec、testplan、tasks 路徑與執行方式，官方區塊不變；(3) 先更新 goal-進度.md（把人工 QA 與推送列為使用者待辦），再逐檔 commit 本次應提交的產物（README、進度、決策紀錄、QA 截圖等），對照起始狀態確認沒有遺漏、也沒有加入不該提交的檔案，列出 git log --oneline -5。停止條件依規則第 4 節。
```

## 5. 全部做完後（你自己做）

1. 看 `docs/四子棋/自動決策紀錄.md`：每次代答、偏離推薦的題目、「未解決」一節。
2. 依 `connect-four/README.md` 啟動，親自玩兩種模式各一局，看畫面與落子手感。
3. 沒問題再推送：`git push origin main`、`git push wsa main`。

## 6. 確定程度

- **已查證**：Claude Code `/goal` 官方文件（https://code.claude.com/docs/en/goal.md ）；Codex 斜線指令文件（https://learn.chatgpt.com/docs/developer-commands.md?surface=cli ）。Codex 另外查了 OpenAI Goals 指南與權限文件，並在本機確認 `goals` 功能為 stable、工具版本與網路可用（見 `goal-討論-codex.md`）。查核腳本的輸出欄位（`findings`、`issues`、`format_issues`、`scope.remaining`）已對照腳本原始碼。
- **還沒跑過**：整套方案都還沒實際執行。Codex 能不能每次正確判斷「偏離」，要跑完看決策紀錄。
- **另外**：testplan 由 AI 代理確認，是你授權的做法。跑完可以比較和人工確認的差別，當第三題的題材。
