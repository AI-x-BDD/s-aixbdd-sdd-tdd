# 四子棋 Goal 1 進度

- 工作目錄：`/Volumes/data/Projects-practice/wsa-tdd`
- 目前：Step 0～5a 已完成。
- 下一段：Step 6，Phase 1 Setup。
- 未解決問題：無阻擋項目。一項低優先測試缺口見 Step 5a。
- `review_base`：`aa93dcb25a8a3f76a813261a5111a062149cfd6e`。

## 起始狀態

`git rev-parse HEAD`，退出碼 0：
ef04c598e924fd438ad4983f30a762be8caadce3

`git -c core.quotePath=false status --short -uall`，退出碼 0：

```text
?? docs/四子棋/goal-模式方案.md
?? docs/四子棋/goal-規則.md
?? docs/四子棋/goal-討論-codex.md
?? docs/四子棋/workflow-提示詞-v1.md
?? docs/四子棋/對局示意圖.png
?? docs/四子棋/需求與設計資料.md
```

## Step 0 和 Step 1

- Step 0：`rg -n '^# Rule|^## (Good|Bad) Example' .agents/constitution` 退出碼 0。共 5 條規則，各有 Good／Bad Example。共用語言規則在 `.agents/constitution/shared.md`，Java 分層、Vue、測試名稱與註解在 `.agents/constitution/skills/implement/code.md`。新規則保留 Skills 的固定欄名與編號。
- Step 1：在 `.agents/skills/s-specify` 執行 `uv run --script scripts/create_spec_dir.py --project-root /Volumes/data/Projects-practice/wsa-tdd --short-name connect-four`，退出碼 0。建立 005，編號重複數 0。需求審查 12/12 通過，2 個故事、10 條 FR。以固定欄序處理多個自身勝點，對局中可返回模式選單，兩項推定均列入 spec。
- 兩步驟的 HEAD 同起始狀態。未提交檔案為原始輸入、進度檔、兩份憲法、spec.md 與 requirements.md。
- 下一步：Step 5a 實作前一致性檢查。未解決問題：無。

## Step 2

- `java -version`、`mvn -v`、`node -v`、`npm -v` 退出碼 0。Java 25.0.4、Maven 3.9.11、Node 26.8.2、npm 11.19.1。
- Maven Central 的 Spring Boot 3.5.16 POM 回應 HTTP 200。逐一用 `lsof -nP -iTCP:<port> -sTCP:LISTEN` 檢查 5191、8191、5192、8192，當時皆無 listener。
- `research.md` 有 5 筆決策。`techstack.md` 列測試、覆蓋率和對應命令。HEAD 同起始狀態。未提交檔案增加這兩份。
- 下一步：Step 3，系統分析與兩個 Planner。未解決問題：無。

## Step 3

- 使用 `system-analysis` 委派同一 Wave 的 `api-plan`（B1～B3）與 `ui-plan`（F1～F3）。兩個 Planner 均回報完成。
- 在 repo 根目錄以手冊指定的兩個 `grep` 查核 plan 需求引用。13 個需求及成功標準編號、2 個故事皆找到，退出碼 0。介面盤點只有前端與後端，沒有 `data/data-model.dbml`。
- 在 `.agents/skills/api-plan` 執行 `uv run --script scripts/check_contracts.py --spec /Volumes/data/Projects-practice/wsa-tdd/specs/005-connect-four/spec.md --interfaces B1,B2,B3 /Volumes/data/Projects-practice/wsa-tdd/specs/005-connect-four/contracts/openapi.yaml`。退出碼 0，B1、B2、B3 各 1 個 operation，`issues=[]`。
- 在 `.agents/skills/ui-plan` 執行 `PATH=/opt/homebrew/bin:$PATH uv run --script scripts/check_ui.py --spec /Volumes/data/Projects-practice/wsa-tdd/specs/005-connect-four/spec.md --interfaces F1,F2,F3 /Volumes/data/Projects-practice/wsa-tdd/specs/005-connect-four/ui`。退出碼 0，F1～F3、1 頁與 18 個狀態，`issues=[]`、`warnings=[]`。
- 在 repo 根目錄以 `node /tmp/wsa-connect-four-ui-check.cjs` 用 Chrome 開啟實際 `ui/index.html`。退出碼 0，操作 18 個狀態，JavaScript 錯誤 0。實下機器人 4、4、6、4、5、3、7 與雙人 1、2、1、2、1、2、1。確認兩種結算、滑鼠與鍵盤預覽、重開、再玩、滿欄拒絕、和局及滿盤判勝。此處驗證靜態雛形。
- 實際打開本次產生的並排截圖 `/tmp/wsa-connect-four-comparison.png` 檢查。左側雛形以 1280 × 930 開啟 `?fixture=reference`，右側為 `docs/四子棋/對局示意圖.png`。比對米白背景、霧綠棋盤、珊瑚橘及奶油棋、欄號 1～7、右側玩家卡與第 7 手、第 4 欄的反白與虛線落點、重新開始按鈕。雛形多了規格要求的「選擇模式」，圖說只有參考圖保留。
- HEAD 同起始狀態。未提交檔案增加 plan.md、contracts/openapi.yaml、ui/plan.md、ui/index.html。
- 下一步：Step 4，測試計畫。未解決問題：無。

## Step 4

- 在 `.agents/skills/testplan` 執行 `uv run --script scripts/check_testplan.py --spec /Volumes/data/Projects-practice/wsa-tdd/specs/005-connect-four/spec.md --testplan /Volumes/data/Projects-practice/wsa-tdd/specs/005-connect-four/testplan.md`。退出碼 0，`findings=[]`。
- 自查 1：US2 和 US1 各恰好一條 Journey（FE-01 與 FE-06）。FE-06 的預期欄序是 4、4、6、4、5、3、7。
- 自查 2：BE-01、02、04～10 逐項驗證重力、堆疊、滿欄、橫、直、兩種斜向、和局與滿盤判勝。使用獨立模擬重算兩條斜連四與兩個滿盤盤面。
- 自查 3：BE-17～20 分別測機器人先贏、堵單一勝點、完整固定欄序、堵雙重威脅的優先欄。固定欄序的 7 個子案例逐一驗算。
- 自查 4：棋盤及機器人測公開 Java 領域類別，HTTP 與前端另有案例。共 30 個案例、2 條 Journey、28 個 Slice，引用 21 個規格驗收情境。
- 自查 5：逐案有具體輸入與預期輸出。程式查核各案例欄位、13 個規則 Slice 的分層、2 條 Journey 和 21 個情境引用，退出碼 0。
- 自查 6：比對研究與 testplan 的 `mvn test`、`mvn clean verify`、`npx playwright install chromium`、`npx playwright test`，4 個命令相符。
- 確認 testplan.md。代理決定，未經使用者驗證。已寫入自動決策紀錄。
- HEAD 同起始狀態。未提交檔案增加 testplan.md 與自動決策紀錄.md。
- 下一步：Step 5，從已確認版本拆任務並本機 commit。未解決問題：無。

## Step 5

- 在 `.agents/skills/tasks` 執行 `uv run --script scripts/check_tasks.py --spec-dir /Volumes/data/Projects-practice/wsa-tdd/specs/005-connect-four /Volumes/data/Projects-practice/wsa-tdd/specs/005-connect-four/tasks.md`。退出碼 0，97 個任務、335 個參考，`issues=[]`、`warnings=[]`。
- Phase 1～5 分別為 5、1、63、27、1 個任務。Phase 1 包含兩端初始化與真實 HTTP、Playwright proxy 煙霧驗證。
- 2 條 Journey、28 個 Slice 各自對應 3 個連續任務。規則計算先測領域 Java，HTTP 測資料交換，Journey 測完整頁面串接，後續畫面 Slice 驗證預覽、進行中重開、重開頁面、和局、模式切換及機器人勝利。
- 在 `.agents/skills/implement` 執行 `uv run --script scripts/tasks_state.py status /Volumes/data/Projects-practice/wsa-tdd/specs/005-connect-four/tasks.md`。退出碼 0，`format_issues=[]`，已完成 0／97。此段在實作前，97 個任務皆待 Step 6。
- 提交前 HEAD 為起始值。未提交檔案增加 tasks.md。規格包依手冊逐檔列名提交，提交後由下一筆紀錄保存 commit。
- 下一步：Step 5a，檢查文件一致性。未解決問題：無。

## Step 5a

- Step 5 本機 commit 為 `0c1c8e606bd25968d91b7e803c6eb8fb284c692c`。20 個檔案以個別路徑暫存。commit 退出碼 0，提交後 `git status --short -uall` 無輸出。
- 在 `.agents/skills/analyze` 執行 `uv run --script scripts/collect_coverage.py --spec-dir /Volumes/data/Projects-practice/wsa-tdd/specs/005-connect-four`。退出碼 0。13／13 項需求與成功標準有任務。6／6 介面有 Planner 產出與任務。缺失引用與佔位符皆為 0。
- [一致性分析](../../specs/005-connect-four/analysis.md) 沒有最高級、HIGH 或 MEDIUM 問題。LOW 1 項是 30 分鐘逾期的邊界尚無獨立案例。它不影響進入 Setup。
- 補上 Setup 煙霧案例編號，並對齊閒置期限。兩次「確認 testplan.md」均為代理決定，未經使用者驗證。重跑 `check_testplan.py`、`check_tasks.py` 及 `check_contracts.py` 均退出 0。結果為 `findings=[]`、`tasks=97`、`issues=[]`、`warnings=[]`，API 介面仍全數對應。共 337 個任務文件參考。
- Step 5a 的規格提交後，以 `git rev-parse HEAD`（退出碼 0）取得本檔頂端的 `review_base`。取得時工作樹乾淨。下一筆提交只保存本進度紀錄。
- 下一段：Step 6，Phase 1 Setup。這一段只驗證規劃產出與 HTML 雛形。Maven、Vue 及兩端的實際產品測試均屬後續實作。
- 未執行任何推送。
