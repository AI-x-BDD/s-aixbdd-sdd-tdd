# 四子棋 goal 長版提示詞（Codex 與 Claude Code 通用）

依序貼這四段。每段貼之前，先開新對話（Codex 輸入 `/clear`；Claude Code 先切到 auto mode）。每段做完，看完「做完要看」再貼下一段。

為什麼用長版：完成條件直接寫在提示詞裡。Claude Code 判斷「做完了沒有」時只看提示詞與對話、不會讀檔，所以完成條件一定要寫在這一行；Codex 也能用同一份。

來源：`goal-模式方案.md` 第 4 節（兩份內容相同，改其中一份時要同步另一份）。規則：`goal-規則.md`。

## 1. Goal 1：規劃（Step 0～5a）

**做什麼**：寫文件：憲法、規格、技術選型、系統分析與畫面雛形、測試計畫、任務清單、一致性檢查，最後 commit 規格。

**狀態**：已完成（2026-12-13）

```
/goal 依 docs/四子棋/goal-規則.md 第 8 節的做法，實際執行 docs/四子棋/workflow-提示詞-v1.md 的 Step 0 到 Step 5a（實際建立並查核文件，不只是提出計畫）。testplan 依規則第 3 節代理確認。完成條件，全部要有證據：(1) .agents/constitution/shared.md 與 .agents/constitution/skills/implement/code.md 存在且內容符合 Step 0；(2) specs/005-connect-four/ 有 spec.md、checklists/requirements.md、research.md、techstack.md、plan.md、contracts/openapi.yaml、ui/plan.md、ui/index.html、testplan.md、tasks.md、analysis.md；(3) 已操作 ui/index.html 並和 docs/四子棋/對局示意圖.png 比對；(4) 規則第 6 節的 check_testplan.py 的 findings 為空、check_tasks.py 的 issues 為空且 tasks 大於 0；(5) analysis.md 沒有 CRITICAL；(6) 規格已逐檔 commit，review_base 已記進 docs/四子棋/goal-進度.md；(7) 自動決策紀錄.md 列出每次代答；(8) 起始狀態已記進 goal-進度.md。停止條件依規則第 4 節。不推送。
```

**做完要看**：`docs/四子棋/自動決策紀錄.md`、打開 `specs/005-connect-four/ui/index.html` 和示意圖比對、`specs/005-connect-four/testplan.md`

## 2. Goal 2：實作（Step 6）

**做什麼**：寫程式：照 tasks.md 建立 connect-four/ 前後端，逐任務紅燈、綠燈、重構。

**狀態**：未執行

```
/goal 依 docs/四子棋/goal-規則.md 第 8 節的做法，從 docs/四子棋/goal-進度.md 接續，實際執行 docs/四子棋/workflow-提示詞-v1.md 的 Step 6，依 specs/005-connect-four/tasks.md 逐 Phase 完成全部任務。完成條件，全部要有證據：(1) 規則第 6 節的 tasks_state.py status 顯示 format_issues 為空、done 等於 total、scope.remaining 為空，完成報告的受阻數為 0；(2) 每個 Phase 的 Checkpoint 結果與 commit 可對照；(3) connect-four/backend 完整測試、connect-four/frontend 建置與 Playwright 完整測試都通過且測試數大於 0；(4) git status --short -uall 沒有建置輸出或快取；(5) goal-進度.md 已更新。停止條件依規則第 4 節。不推送。
```

**做完要看**：兩端測試是否全部通過、有沒有受阻的任務（看 `docs/四子棋/goal-進度.md`）

## 3. Goal 3：品質迴圈（Step 7 自動部分、Step 8～10）

**做什麼**：檢查品質：自動試玩與截圖、補測試資料、收斂檢查、程式碼審查，反覆修到通過。

**狀態**：未執行

```
/goal 依 docs/四子棋/goal-規則.md 第 8 節的做法，從 docs/四子棋/goal-進度.md 接續，實際執行 docs/四子棋/workflow-提示詞-v1.md 的 Step 7（改成 Playwright：機器人模式玩家點 4、6、5、7 欄，驗證機器人回 4、4、3 且玩家獲勝；雙人模式點 1、2、1、2、1、2、1 欄，驗證 A 獲勝；另驗滿欄、重新開始、再玩一局、和局、滿盤又連四判勝；兩種模式各截一張本次結束畫面存到 docs/四子棋/qa/）、Step 8、Step 9、Step 10（審查起點用 goal-進度.md 的 review_base）。完成條件，全部要有證據：(1) 上述 E2E 斷言通過，兩張截圖是本次產生；(2) JaCoCo 報告中規則、機器人、API 的未覆蓋分支都已補在既有案例，或在自動決策紀錄寫明不補或待決的理由；(3) convergence.md 最新一輪是「已收斂」；(4) 最後一輪 code-review 沒有未解的規範硬性違反、spec 缺漏、超出範圍或實作錯誤；(5) 以最後版本驗證：已重跑 /converge 與受影響的 E2E、截圖是最新的；兩端完整測試與後端覆蓋率命令都成功，兩端測試數各大於 0、失敗與錯誤數為 0、必要案例沒有略過，未通過不得宣告完成；(6) goal-進度.md 已更新。停止條件依規則第 4 節。不推送。
```

**做完要看**：`docs/四子棋/qa/` 的兩張截圖、`自動決策紀錄.md` 的「未解決」與「待決」

## 4. Goal 4：文件（Step 11，只 commit）

**做什麼**：寫 README 與測試結果，只 commit，不推送。

**狀態**：未執行

```
/goal 依 docs/四子棋/goal-規則.md 第 8 節的做法，從 docs/四子棋/goal-進度.md 接續，實際執行 docs/四子棋/workflow-提示詞-v1.md 的 Step 11，只 commit 不推送。完成條件，全部要有證據：(1) 以最後版本依新的 connect-four/README.md 實際跑過啟動、兩端完整測試與後端覆蓋率，全部成功、兩端測試數各大於 0、失敗與錯誤數為 0、必要案例沒有略過（未通過不得宣告完成），README 記錄日期、通過／失敗／略過數與覆蓋率；(2) 根目錄 README.md「道館 4 各題的作品」寫出第二題的程式、spec、testplan、tasks 路徑與執行方式，官方區塊不變；(3) 先更新 goal-進度.md（把人工 QA 與推送列為使用者待辦），再逐檔 commit 本次應提交的產物（README、進度、決策紀錄、QA 截圖等），對照起始狀態確認沒有遺漏、也沒有加入不該提交的檔案，列出 git log --oneline -5。停止條件依規則第 4 節。
```

**做完要看**：照 `connect-four/README.md` 啟動，自己玩兩種模式各一局；沒問題再自己推送

## 全部做完後

1. 看 `docs/四子棋/自動決策紀錄.md`。
2. 親自玩兩種模式各一局。
3. 推送：`git push origin main`、`git push wsa main`。
