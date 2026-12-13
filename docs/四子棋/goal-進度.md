# 四子棋 Goal 進度

目前進度見 [006 線上雙人續行](#006-線上雙人續行)。006 已完成 Step 11 本機驗證。

## 005 原模式歷史摘要

- 工作目錄：`/Volumes/data/Projects-practice/wsa-tdd`
- 目前：Step 0～11 已完成。最終實作為 `a71fc2f`，Step 11 重跑啟動、測試與覆蓋率。
- 使用者待辦：按 [Step 7](workflow-提示詞-v1.md#step-7人工-qa) 做人工 QA，並自行推送到 `origin` 與 `wsa`。
- 未解決問題：4 個未覆蓋分支依 Step 8 規則列待決。最後一輪無硬性違反或規格問題。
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


## Step 6

工作目錄：`/Volumes/data/Projects-practice/wsa-tdd`。

| Phase | Checkpoint commit | 實測結果 |
| --- | --- | --- |
| 1 Setup | `39c22c05663c81bda8cf943bf046e7f1d5094a80` | `mvn -B test`、`npm ci`、`npm run build`、`npx playwright install chromium`、`npx playwright test` 均退出 0。SETUP-01 與 SETUP-02 各通過 1 項，略過 0。 |
| 2 Foundational | `41c0795` | T006 的 `mvn -B clean verify`、Checkpoint 的 `mvn -B test`，以及兩次 `npx playwright test` 均退出 0，每套各通過 1 項。JaCoCo 產生 `connect-four/backend/target/site/jacoco/index.html`。Playwright 未重用服務，`lsof` 確認結束後 5192、8192 均釋放。 |
| 3 同機雙人對戰 | `24d153ce2bdcd829f07fbb199169ba62e60b7dbb` | `mvn -B clean verify`、`npm run build`、`node --check`（API client、E2E）、`npx playwright test` 均退出 0。後端 17 項、Playwright 6 項通過，略過 0。真實 HTTP 模擬 A、B 下 7 手，確認 A 直連四、查詢原快照與再玩得到新 ID 和空盤。Chromium 完整跑過 FE-01～FE-05。Phase 3 有 21 組 test／feat／refactor 提交，報告 63／63，受阻 0。 |
| 4 機器人對戰 | `6526de1b81844fe0f49df8ea56fafafe84ee8416` | `mvn -B test`、`npm run build`、`node --check` 與 `npx playwright test` 均退出 0。後端 29 項、Playwright 9 項通過，略過 0。真實 HTTP 走完欄序 4、4、6、4、5、3、7，玩家獲勝、拒絕第 8 手、再玩取得新 ID 與同模式空盤。Phase 4 有 9 組 test／feat／refactor 提交，報告 27／27，受阻 0。 |
| 5 兩模式完整回歸 | `e03a386f931e8dc99f70ba0e6148c2c58c3bcf78` | T097 執行 `mvn -B test`、`mvn -B clean verify`、`npm run build`、`npx playwright test`，均退出 0。在最後提交另重跑這些命令及 `node --check`，均退出 0。後端 29 項、Playwright 9 項通過，略過 0。JaCoCo 行覆蓋率 155／165（93.94%），分支覆蓋率 70／80（87.50%）。 |

- 兩個 Checkpoint 的 `git status --short -uall` 都無輸出。各 Phase 的 `tasks_state.py report` 受阻數均為 0。未推送。
- Phase 1 首次從前端目錄開啟登入 shell 時，PATH 選到舊版 x86 Node。重跑改用 `/opt/homebrew/bin` 的 ARM64 Node 26.8.2，Checkpoint 通過。未修改全域設定。
- 日誌位於 `/tmp/wsa-cf-phase1-maven.log`、`/tmp/wsa-cf-phase1-npm.log`、`/tmp/wsa-cf-phase2-maven.log`、`/tmp/wsa-cf-phase2-playwright.log` 與 `/tmp/wsa-cf-phase2-checkpoint-*.log`。

### Phase 3 執行決策

- T034～T036（BE-10）：判勝優先順序由前序實作自然滿足。首次執行即通過。唯讀 Advisor 建議沿用專案 `tdd` 首次通過分支。以暫存副本交換判定順序，觀察到實際為 DRAW。產品碼保持原版。對應提交 `afed1b1`、`3ab0e88`、`74dbcdb`。
- T047、T050、T053：任務描述並列 POST 與 GET。依優先的 OpenAPI，409 只由 POST 回傳，GET 驗證原快照與 200。對應提交 `518e80d`、`8e4ab3a`、`a6e74a0`。
- T055～T057（FE-01）：步驟 1 到 4 依序因缺模式選單、落子控制、勝利訊息、再玩按鈕而失敗。綠燈依序補上這四項。完整瀏覽器流程通過。對應提交 `b5bd88a`、`3956ff4`、`86a0321`。
- T064～T066（FE-04）：既有 Vue 頁面記憶體自然滿足 FR-010。首次執行即通過。暫時跨頁保存快照造成舊盤重新出現，測試失敗。還原實作後回歸通過。對應提交 `f3fefa5`、`3f265d1`、`990a8e0`。

- Phase 3 日誌位於 `/tmp/wsa-cf-phase3-*.log`。檢查時只有進度檔的修改及外部新增的 `goal-長版提示詞.md`、`如何下提示詞-需求與goal轉換.md`；Git 未列出建置產物。

### Phase 4 執行決策

- T079～T081（BE-20）：首次執行即通過。既有固定欄序先選第 3 欄。暫將第 7 欄移到前面時，案例觀察到誤選第 7 欄。還原後完整回歸通過。提交 `c85960b`、`a5dfac8`、`cdbfa44`。
- T083（BE-21）：任務描述並列開局與落子的 200。依 OpenAPI，開局用 201，落子用 200。機器人讀取由公開格位建立的棋盤副本，服務在同一同步區段完成雙方落子。提交 `b8fa83e`。
- T085～T087（BE-22）：首次執行即通過。BE-21 依 FR-002 在終局前確定是否回手。暫在回應追加 SECOND 第 8 手，案例如預期失敗。還原後完整回歸通過。提交 `6f51cdb`、`6883106`、`2b74b84`。
- T088～T090（FE-06）：步驟 1 因模式入口未啟用而失敗，步驟 2 缺「思考中…」，步驟 5 的「你獲勝」文案待對齊。步驟 3、4 沿用共用落子，步驟 6 沿用再玩，這三步未先失敗。Chromium 實際驗證欄序 4、4、6、4、5、3、7。提交 `760e8eb`、`3368924`、`7544884`。


### Step 6 最終查核

- `check_testplan.py` 退出 0，`findings=[]`。`check_tasks.py` 退出 0，`tasks=97`、`issues=[]`、`warnings=[]`。
- `tasks_state.py status` 退出 0，`format_issues=[]`、`done=total=97`、`scope.remaining=[]`。查核時未加 `--reset`。`tasks_state.py report --must-pass yes` 退出 0，受阻數 0。
- 逐筆讀取 97 個本機提交的 tasks.md 差異，確認 T001～T097 各自勾選一次。核對 5 個 Phase 的最後提交與上表相同。使用 Surefire XML、測試函式的案例名稱與 Playwright 實際輸出對照，確認 BE-01～BE-22、FE-01～FE-08、SETUP-01、SETUP-02 全部有執行。BE-19 七個子案例全部通過。
- 最後 HEAD 為 `e03a386f931e8dc99f70ba0e6148c2c58c3bcf78`。`git status --short -uall` 退出 0，只列此進度檔修改與兩份外部新增的提示詞文件。未列建置輸出、測試報告或快取。測試後 8191、5191、8192、5192 均無監聽程序。未推送。
- 初次核對工作樹時讀取了超過 T001 綁定範圍的規格段落。正式執行時以 `tasks_state.py next` 取出每個任務及其 Must Read，依序查證、勾選與提交。
- 最終日誌位於 `/tmp/wsa-cf-phase5-*.log`。查核 JSON 位於 `/tmp/wsa-cf-final-*.json`。涵蓋清單見 `/tmp/wsa-cf-final-test-audit.log`。覆蓋率 HTML 位於 [JaCoCo 報告](../../connect-four/backend/target/site/jacoco/index.html)。
- 本機啟動：在 `connect-four/backend` 執行 `mvn spring-boot:run`。在 `connect-four/frontend` 執行 `npm run dev`，開啟 `http://127.0.0.1:5191`。若登入 shell 選到舊 Node，先將 `/opt/homebrew/bin` 放到 PATH 前面。

## Step 7：Playwright QA

- 工作目錄 `/Volumes/data/Projects-practice/wsa-tdd/connect-four/frontend`。Playwright 啟動本次的 Vite（5192）和 Spring Boot（8192）。使用 ARM64 Node。設定 `CONNECT_FOUR_QA_SCREENSHOTS="$PWD/../../docs/四子棋/qa"` 後執行 `npx playwright test`。
- 第一次退出 1。11 項通過。第 42 手案例在第 41 手的畫面更新前查詢單一空格，定位到 2 格。改成先等第 42 手和只剩一格，再讀取其位置。原斷言保留。`npx playwright test -g '第 42 手'` 退出 0，1 項通過。完整重跑退出 0，12 項通過，失敗、錯誤與略過皆為 0。日誌為 `/tmp/wsa-cf-step7-playwright.log`、`/tmp/wsa-cf-step7-last-cell.log`、`/tmp/wsa-cf-step7-rerun.log`。
- [E2E](../../connect-four/frontend/e2e/game.spec.js) 驗證人類 4、6、5、7 與機器人 4、4、3，底列 4～7 連四且無第 8 手。雙人 1、2、1、2、1、2、1 後 A 勝。兩模式均測滿欄保留六顆棋與第 7 手、可另選合法欄、重新開始和再玩。同機實下 42 手驗證和局，另實下 42 手確認 B 橫連四判勝。FE-08 驗證機器人能自己贏。
- 檢視 [機器人勝局](qa/robot-win.png) 與 [雙人勝局](qa/local-win.png)。和 [對局示意圖](對局示意圖.png) 比對，實作保留米白背景、霧面棋盤、珊瑚橘與奶油棋、七欄欄號及右側玩家卡。結算畫面顯示勝方與再玩按鈕。盤面比示意圖高，欄號位於板下。玩法及落點提示缺少，交給 Step 9。
- Step 7 測試本機提交為 `607e310`。當時工作樹包含進度、兩張截圖、Step 8 的 `GameHttpTest.java` 變更，以及原有兩份未追蹤的提示詞文件。未推送。

## Step 8：覆蓋率迴圈

- 在 `connect-four/backend` 先執行 `mvn -B clean verify`，退出 0。基準分支 70／80，行 155／165。逐行核對 JaCoCo XML 與程式，盤點 10 個未覆蓋分支。[自動決策紀錄](自動決策紀錄.md#step-8-覆蓋率決策) 記錄每個分支的來源、需求與處理。
- 在既有 BE-21 加入中間欄填滿後機器人改欄的資料。第一次 `mvn -B -Dtest=GameHttpTest#returnsPlayerAndRobotMovesInOneResponse test` 退出 0，1 項通過。完整 `mvn -B test` 和 `mvn -B clean verify` 均退出 0，各 29 項，失敗、錯誤與略過均為 0。分支 71／80（88.75%），行 155／165（93.94%）。[JaCoCo 報告](../../connect-four/backend/target/site/jacoco/index.html)。
- 在 `connect-four/frontend` 執行 `npm run build` 及 `npx playwright test`，均退出 0。12 項通過，失敗、錯誤與略過均為 0。兩端日誌為 `/tmp/wsa-cf-step8-{baseline,be21,test,verify,build,playwright}.log`。
- Step 8 本機提交為 `45f0a6a`。未提交的是進度、兩張截圖與原有兩份未追蹤的提示詞文件。未推送。

## Step 9：收斂

- 在 repo 根目錄按專案版 converge 執行。第一輪檢查 97 個任務、10 條功能需求、3 個成功標準、21 個驗收情境、4 個邊界情境、6 個介面、5 筆技術決定與 5 條憲法規則。發現 G1 滿欄仍會反白及 G2 對局畫面缺少提示。[收斂紀錄](../../specs/005-connect-four/convergence.md)。
- 在 `.agents/skills/tasks` 執行 `pending_gaps.py` 並依 [tasks.md](../../specs/005-connect-four/tasks.md) 加入 Phase 6 的 T098、T099。檢查原 97 條與其他既有內容的位元組不變。`check_tasks.py` 退出 0，99 個任務、345 個引用，`issues=[]`、`warnings=[]`。
- T098 的 Playwright 新斷言先在兩模式觀察到滿欄反白。修正後 `npm run build` 與 `npx playwright test -g '拒絕滿欄|選欄預覽'` 退出 0，3 項通過。T099 的兩條旅程先因提示元素不存在而失敗。補上玩法、落點及回合提示後，建置與 `npx playwright test -g '完整對局並再玩'` 退出 0，2 項通過。紅燈日誌退出 1，綠燈略過 0。日誌為 `/tmp/wsa-cf-t098-{red,green,build}.log` 及 `/tmp/wsa-cf-t099-{red,green,build}.log`。
- 由 `tasks_state.py check` 回寫 T098、T099。兩筆提交為 `589b751`、`db3a329`。第二輪對照 99 個任務，G1、G2 皆有程式與斷言證據。結果為「已收斂」。比對僅更新輪次並在檔尾追加第二輪，第一輪內容保留。
- Phase 6 回歸採 `db3a329`。兩端完整測試、建置與覆蓋率均成功，見下方最終驗證。Phase 6 `tasks_state.py report --scope phase:6 --must-pass yes` 退出 0，2／2 通過、受阻 0。第二輪評估時，工作樹有收斂紀錄、進度、QA 截圖和原有兩份提示詞文件。未推送。

## Step 10：程式碼審查

- 在 `/Volumes/data/Projects-practice/wsa-tdd` 使用專案版 code-review。每輪先提交程式與測試，再以兩個獨立子代理平行審查 Standards、Spec。基準固定為 `aa93dcb25a8a3f76a813261a5111a062149cfd6e`。`git rev-parse`、`git diff --stat <基準>...<目標>`、`git log <基準>..<目標> --oneline` 均退出 0。

| 輪次及審查版本 | Standards | Spec | 修正與證據 |
| --- | --- | --- | --- |
| 1，`db3a329` | 2 項硬性違反。HTTP controller 自定棋盤尺寸，service 重建機器人棋盤。另有 2 項判斷題，重力重複和先手機器人的分支。 | 2 項實作錯誤。鍵盤焦點與指標預覽會指向不同欄。落子 API 拒絕小數部分為零的 JSON 整數。 | `3f50a83` 將尺寸、重力和機器人選欄集中在領域層。重構全套回歸退出 0，後端 29、前端 12。BE-13 原先收 400，`b377bb3` 後如期收 200，仍拒絕小數、溢位及越界。FE-02 原先找不到焦點欄預覽，`e56b6ed` 後通過 Enter、空白鍵、滑鼠選欄及滿欄的相關測試。第三輪 converge 已收斂。 |
| 2，`e56b6ed` | 0 項硬性違反，2 項判斷題。 | 2 項實作錯誤。合法物件後有額外內容時 API 仍接受；按住焦點欄後拖出放開會清掉預覽焦點。 | BE-11、BE-13 先分別觀察到 201、200，`729e53f` 後皆如期回 400。FE-02 先觀察到焦點仍在而預覽消失，`5f62483` 後拖出再放開保留焦點預覽。第四輪 converge 已收斂。 |
| 3，`5f62483` | 0 項硬性違反，2 項判斷題。 | 1 項實作錯誤。從鍵盤改用滑鼠移至另一欄，預覽仍指向鍵盤原欄。 | FE-02 先確認第 5 欄缺少虛線圈。`a71fc2f` 後，指標移動在棋盤內同步原生焦點與預覽。滑鼠點第 5 欄和空白鍵按第 7 欄均落在當下預覽的欄。拖出取消與棋盤外焦點也通過。第五輪 converge 已收斂。 |
| 4，`a71fc2f` | 0 項硬性違反，2 項判斷題。 | 缺漏 0，超出範圍 0，實作有誤 0。 | 兩軸對相同基準和目標進行唯讀審查。兩端完整測試另在同一目標執行。 |

- 第一次諮詢 Advisor 採用精確小數解析與整數判定處理 B3。OpenAPI 3.1.2 的同系列勘誤確認 `1.0` 屬整數。[OpenAPI 3.1.2 的資料型別](https://spec.openapis.org/oas/v3.1.2.html#data-types)
- 三輪審查逐步修正跨輸入選欄。原先指標按下時清除焦點，拖出取消會使預覽消失。僅保留既有焦點則漏掉改用滑鼠的預覽。第二次諮詢 Advisor 建議以最後一次選欄為準，但只在焦點已位於棋盤欄按鈕時才同步。採用此做法，並將 FE-02 上輪對鍵盤固定優先的假設改成核對 FR-007 的當下選欄。保留原始鍵盤第 4 欄及垂直動畫斷言。
- 必要紅燈各退出 1，修正後同組綠燈均退出 0。日誌為 `/tmp/wsa-cf-review-{api,preview,trailing,drag}-{red,green}.log` 與 `/tmp/wsa-cf-review-refactor-{verify,playwright}.log`。
- 第三輪新增的混合輸入重現退出 1，實作後 3 項 E2E 通過，退出 0。日誌為 `/tmp/wsa-cf-review-hover-{red,green}.log`。
- 最後一輪的兩項判斷題是 [棋盤欄數重複](../../connect-four/frontend/src/components/GameBoard.vue#L78)與 [FE-02 的預覽斷言形狀重複](../../connect-four/frontend/e2e/game.spec.js#L191)。代理將兩項視為維護性建議。首版規格固定七欄，測試保留各操作的明確預期，沒有再擴大重構範圍。

## 最終驗證

目標程式 commit 為 `a71fc2fc17a3462e468d6b133ccde9d5092b9b23`。所有命令均退出 0。

| 工作目錄 | 命令 | 結果與證據 |
| --- | --- | --- |
| `connect-four/backend` | `mvn -B test` | 29 項通過，失敗 0、錯誤 0、略過 0。 |
| `connect-four/backend` | `mvn -B clean verify` | 29 項通過，失敗 0、錯誤 0、略過 0。Surefire XML 與原始碼核對 SETUP-01、BE-01～22 齊全，BE-19 七組資料均有執行。[JaCoCo](../../connect-four/backend/target/site/jacoco/index.html) 分支 66／70（94.29%），行 148／156（94.87%）。 |
| `connect-four/frontend` | `npm run build`、`npx playwright test` | 建置成功。12 項實際執行且全數通過，失敗 0、錯誤 0、略過 0。SETUP-02、FE-01～08 全數在輸出中。 |
| 各專案 Skill 目錄 | `check_testplan.py`、`check_tasks.py`、`tasks_state.py status`、`check_contracts.py` | testplan findings 空，tasks issues 和 warnings 空，99／99，format_issues 和 remaining 空。B1～B3 各一個 operation，issues 空。 |
| Repo 根目錄 | 依 converge 技能重做靜態對照 | [第 5 輪](../../specs/005-connect-four/convergence.md#第-5-輪)評估 `a71fc2f`，結果「已收斂」，附加任務及上游缺口均為 0。 |

- 最後完整 E2E 以 Playwright 啟動同次的 Vite 和 Spring Boot。兩條指定勝局、兩模式滿欄與重開、再玩、和局、滿盤第 42 手判勝均通過。設定 `CONNECT_FOUR_QA_SCREENSHOTS` 重新產生 [雙人結算](qa/local-win.png)（09:01:11 +0800）與 [機器人模式結算](qa/robot-win.png)（09:01:55 +0800）。新檔案的時間均晚於本次驗證啟動，SHA-256 分別是 `0ec1b4512ec58fbd69f1f09eadbaec83edd7bc072684627af51adcddc5e9a0ce`、`f9d1bbd948a03a72dfa136e972cfcc6bae0ea6b4a34d4f307df1179c855afb3a`，像素與本輪前已檢視的勝局一致。最後 8191、5191、8192、5192 無程序監聽。
- 日誌為 `/tmp/wsa-cf-verified-{mvn-test,mvn-verify,build,playwright}.log`，檢查 JSON 為 `/tmp/wsa-cf-verified-{testplan,tasks,implement,api-plan}.json`。API 查核曾因預設 PATH 選到舊 x86 Node 而退出 1，改用 `/opt/homebrew/bin` 後退出 0。
- JaCoCo 最終未覆蓋 4 個分支。各分支的類別、方法、行號、需求與待決理由均在 [自動決策紀錄](自動決策紀錄.md#step-10-重測後的覆蓋率決策)。沒有未分類分支。最後一次測試與審查均以相同的程式版本執行。沒有推送。

## Step 11：文件、測試結果與本機提交

驗證日期為 2026-12-13（臺灣時間）。工作目錄為 `/Volumes/data/Projects-practice/wsa-tdd`。起始 HEAD 為 `5d4622052d7beda700f0bcc0e508e719526adeef`。四子棋程式和測試與 `a71fc2f` 相同。起始索引與追蹤檔無變更。僅有下列兩份既有未追蹤檔。

```text
?? docs/四子棋/goal-長版提示詞.md
?? docs/四子棋/如何下提示詞-需求與goal轉換.md
```

| 工作目錄 | 命令 | 退出碼與證據 |
| --- | --- | --- |
| `connect-four/backend` | `mvn -B spring-boot:run` | 健康檢查 `8191/api/health` 回傳 HTTP 200 及 `{"status":"UP"}`。Ctrl+C 結束退出 0。`backend-start.log`。 |
| `connect-four/frontend` | `npm ci`、`npm run dev` | 安裝退出 0。`5191/` 回傳 HTTP 200 且含 Vue 掛載點。Vite 經 Ctrl+C 停止。`npm-ci.log`、`frontend-start.log`。 |
| Repo 根目錄 | `curl --fail --silent --show-error http://127.0.0.1:5191/api/health` | 退出 0，經 Vite 代理取得 `{"status":"UP"}`。`curl-health.log`。 |
| `connect-four/backend` | `mvn -B test`、`mvn -B clean verify` | 各退出 0，各 29 項通過，失敗、錯誤、略過皆為 0。核對 Surefire XML 與 `@DisplayName`，SETUP-01、BE-01～22 齊全，BE-19 七組皆執行。`mvn-test.log`、`mvn-verify.log`、[Surefire XML](../../connect-four/backend/target/surefire-reports/)。 |
| `connect-four/backend` | `mvn -B clean verify` | JaCoCo 行 148／156（94.87%），分支 66／70（94.29%）。[HTML](../../connect-four/backend/target/site/jacoco/index.html)、[XML](../../connect-four/backend/target/site/jacoco/jacoco.xml)。 |
| `connect-four/frontend` | `npm run build`、`npx playwright install chromium`、`npx playwright test` | 均退出 0。E2E 12 項通過，失敗、錯誤、略過皆為 0。SETUP-02、FE-01～08 均出現在通過清單。`build.log`、`chromium-install.log`、`playwright.log`。 |
| 第 6 節指定的三個 Skill 目錄 | `check_testplan.py`、`check_tasks.py`、`tasks_state.py status` | 均退出 0。`findings`、`issues`、`warnings`、`format_issues` 與 `scope.remaining` 皆空，任務完成 99／99，引用 345。`testplan.json`、`tasks.json`、`implement.json`。 |

執行日誌與查核 JSON 位於 `/tmp/wsa-cf-step11.1Ou6Xj/`。測試後確認開發埠 8191、5191 及 E2E 埠 8192、5192 都已釋放。

本輪 Playwright 透過 `CONNECT_FOUR_QA_SCREENSHOTS` 重新產生 [雙人勝局](qa/local-win.png)（09:23:08）與 [人機對局勝局](qa/robot-win.png)（09:23:52）。兩個檔案都與 `5d46220` 的版本逐位元組相同。截圖取捨見[自動決策紀錄](自動決策紀錄.md#step-11-提交範圍)。

比對本檔「起始狀態」的六個未追蹤路徑，六項均已在 Step 11 起始 HEAD 追蹤。這一步的提交檔案為 `connect-four/README.md`、根目錄 `README.md`、本進度檔與自動決策紀錄。根目錄 README 的差異限於「道館 4 各題的作品」。本次僅在本機提交。

## 006 線上雙人續行

2026-12-13 14:36（臺灣）。本節接續 006，前文為 005 歷史。工作目錄 `/Volumes/data/Projects-practice/wsa-tdd`，review_base `03a197cfb31cfa2e6b1a39627505fadba8912cde`。開始時 HEAD `a8e4cc9`，未提交的檔案為自動決策紀錄、006/tasks.md 與 006/convergence.md。Step 7 的 QA-01～04 均經使用者確認，Step 8 分支覆蓋率 328/423。

Step 9 已採用 G3、G7、G8 的決定。UI 規劃與雛形涵蓋 F1～F5，沿用米白桌遊風格、系統字體與淡橘色提示。使用 Chromium 逐一切換 27 個狀態，無頁面錯誤，另驗建房稍後處理後重試。check_ui、check_testplan、check_tasks 均退出 0，無查核問題。接續收斂與附加任務。

### 006 Step 9 完成

- 第二輪確認 G3 已修正，G7、G8 已有設計，G14～25 依序對應 T132～143。第三輪在 `8160275` 對照全部 143 項任務，無剩餘缺口。check_ui、check_tasks、check_testplan、tasks_state.py status 與 report 均退出 0，無受阻及剩餘項。
- 先測得失席重送準備和聊天為 404，滿房重送意外入座為 200，逾時判定前仍回 playing。修正後真 HTTP 測試通過，原操作只取回執，滿房重送維持 409，準備及聊天在房鎖內裁定。前端先驗證重試、三類拒絕、草稿、座位、欄位及落子錯誤的失敗，再補實作。BE-03 為驗證隔離，首次通過。
- `connect-four/backend` 執行 `mvn -B -Ponline-tests clean verify` 退出 0，31 + 48 項通過。前端執行 `npm run build`、`node --test test/*.test.js`、Playwright 原模式與 online 設定皆退出 0，單元 1、原模式 14、線上 15 項通過。報告見 [JaCoCo](../../connect-four/backend/target/site/jacoco/index.html)、[收斂紀錄](../../specs/006-connect-four-online-pvp/convergence.md#L123)。
- 代理自查，未經使用者驗證。下一步 Step 10，基準沿用 006 的 `03a197cfb31cfa2e6b1a39627505fadba8912cde`。

### 006 Step 10 完成

基準 `03a197cfb31cfa2e6b1a39627505fadba8912cde` 到 `c3f144d`。逐輪以 `git diff <review_base>...HEAD`、`git log <review_base>..HEAD --oneline` 審查已提交版本。第五輪工作樹乾淨，兩個審查軸均無必修問題。每次程式修改後均重新量測、跑兩端測試、擷取原模式勝局並重查收斂。

#### Standards

- 第一輪指出欄位與手數範圍、開局及在線狀態判定分層。採用 Advisor 對分層的建議，保留 HTTP 格式解析和 JDBC 交易，將規則集中到純 Java domain。第二至五輪均無硬性違反。
- 第五輪判斷題 2 項。可能的 Data Clumps，OnlineRoomStore.java 的 readReceipt 和 saveReceipt 可沿用 CommandKey。可能的 Duplicated Code，OnlineRoom.vue 聊天與落子的失敗分流可共用。保留為後續重構選項。

#### Spec

- 第一輪 `fb2c40c`：重現未來手數遭拒後重送成功、已逾時玩家離房搶先判認輸、聊天已存但回覆 502 再送新增第二則。以 `8d9070e`、`dc4ec0b` 修正。
- 第二輪 `bdbd00c`：巢狀 template 丟失內文。修正於 `89470b1`。
- 第三輪 `60d01fd`：同一入房操作因房滿而改變原拒絕原因，另驗證房外拒絕及同鍵併發。修正於 `ef8b07b`。依合約第 7、198 行，非法空白輸入在失席後優先拒絕房外存取。
- 第四輪 `ef314c6`：同步無回應造成舊回合提示持續。以 `5a6af02` 修正，加入 FE-03 請求逾時及恢復測試。
- 第五輪 `c3f144d`：0 項未解。第七輪 converge 已收斂。後端完整 verify 通過 86 項，前端建置成功，單元 1 項、原模式 14 項、線上 18 項通過，退出碼均為 0。下一步為 Step 11。

### 006 Step 11 最終驗證與本機提交

2026-12-13 臺灣時間。檢查版本 `c3f144d`，工作目錄為 repo 根目錄下的 `connect-four/backend`、`connect-four/frontend`。最後一筆程式修改為 `5a6af02`。已整合起始時的 G3、G7、G8 和第一輪報告。以下命令均退出 0。

| 驗證 | 結果 |
|---|---|
| `mvn -B test`、`mvn -B -Ponline-tests clean verify` | [預設](../../connect-four/backend/target/surefire-reports/) 31、[整合](../../connect-four/backend/target/failsafe-reports/) 55，合計 86。兩批失敗、錯誤及略過皆為 0 |
| [JaCoCo](../../connect-four/backend/target/site/jacoco/index.html) | 行 922/1001（92.11%），分支 386/484（79.75%） |
| `npm ci --offline --no-audit --no-fund`、`npm run build`、`node --test test/*.test.js` | 依賴從本機快取安裝，建置成功，單元測試 1 項通過 |
| `npx playwright test`、`npx playwright test --config playwright.online.config.js` | 使用已安裝的 Chromium。原模式 14、線上 18，全部通過，無略過。原模式以 CONNECT_FOUR_QA_SCREENSHOTS 指向本目錄下的 qa，測試輸出分別置於 /tmp/wsa11-local 及 /tmp/wsa11-online |
| NF-01 | 10 手為 709、710、708、206、706、707、706、706、708、709 毫秒，均在 2 秒內 |
| 服務 | 保留既有原模式服務。依 README 重啟線上後端，兩個開發首頁回 200，5191、5193、8191、8193 的 /api/health 均為 UP。測試後停止 mysql-e2e |
| 文件查核 | check_ui、check_testplan、check_tasks、tasks_state.py status 均通過，143/143、無剩餘、無受阻。第七輪已收斂。第五輪審查無必修 |

**人工驗收**：QA-01～04 已由使用者確認。G7、G8 設計已核准，實作由代理測試，待使用者體驗。線上截圖取自本機正式 Vue 頁面，使用 Playwright 模擬斷線與明確拒絕。所有變更僅本機提交，推送由使用者決定。

| 本輪截圖 | SHA-256 |
|---|---|
| [local-win](qa/local-win.png) | `66ea1f75294b01ee99c0ddb39e8efb3941ce7ed5e207cf51e517d987b9daec89` |
| [online-bound](qa/online-bound.png) | `f29a5ecb4379cac2bab3c83c97e51b0469cd738f43058762b117b8b9a0a5c93f` |
| [online-conflict](qa/online-conflict.png) | `d1d63ac4db37d131946ad34ea519e92ea9041261b80d5fd160222a8352818d54` |
| [online-identity](qa/online-identity.png) | `43c3ed923e24ad67715f4e584c1470fe2eaeeb7cfee53b03090a4669b5aadecd` |
| [online-retry](qa/online-retry.png) | `219555f45959513a77c7ed39cc7349b27e322f8070424025400c8b3cd8278749` |
| [robot-win](qa/robot-win.png) | `6142bfbd7095cf2546a7bd077d83b9d4954c0752e5f5ed3bb0ecda4753eba52b` |
