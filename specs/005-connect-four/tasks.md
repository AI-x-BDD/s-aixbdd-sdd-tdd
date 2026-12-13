---

description: "Task list for 四子棋 MVP implementation"
---

# Tasks: 四子棋 MVP (Connect Four)

**Input**: Design documents from `/specs/005-connect-four/`（依下方 Reference Loading Contract 按任務載入）

**Tests**: 依 `testplan.md` 開發。User Story Phase 中，testplan.md 的每個 TDD Slice 與 Acceptance Journey 拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例、環境設定與文件標成 `[非 TDD]`，並寫出原因。

**Organization**: User Story Phase 依 testplan.md「開發順序」排列（US2 → US1）。每個 Phase 內依 testplan.md 的案例順序分組：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證；組標題列出介面編號。每個任務下方以 Must Read／Optional 列出執行時要讀的文件部位。

## Reference Loading Contract

執行本檔的任務時，依下列規則載入 `/specs/005-connect-four/` 的文件：

1. 開工前只讀本檔，不預先讀 spec package 的其他文件。
2. 每個任務下方列出它的參考，分兩級：
   - **Must Read**：開始這個任務前一定要讀完的部位。
   - **Optional**：只在遇到該項 Why 描述的情況時才讀。
3. 每項參考寫成 `` `檔案` → 部位 — Why：理由 ``。Why 說明這個部位決定任務的哪一部分，讀的時候以它為重點。
4. 只讀列出的部位，不讀整份文件。部位以文件內可搜尋的識別字定位：
   - `testplan.md`：案例編號（例如 `BE-04`）、Fixture 名稱、「測試組」表的測試組名稱、「環境」段的項目名稱
   - `spec.md`：FR、SC 與 US 情境。
   - `research.md`：§1～§5 的選型、環境與測試。
   - `techstack.md`：技術堆疊總覽的分層及角色。
   - `plan.md`：Source Code、系統介面盤點與介面編號。
   - `contracts/openapi.yaml`：operationId（`createGame`、`getGame`、`playMove`）。
   - `ui/plan.md`：§2 視覺風格、§3.3 使用者操作、§4 狀態、§5 驗證與錯誤回饋。
5. 部位內有 `$ref` 或引用其他部位時，順著讀到被引用的部位。
6. Must Read 與任務描述矛盾時，停下來回報，不自行決定。
7. 讀完 Must Read 與 Optional 仍缺資訊時，回報缺少什麼，不為了補資訊讀完整份文件。

## Format: `[ID] [P?] [Story] 步驟 Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- **步驟**：每個任務恰好一個：
  - `/tdd 紅燈 <案例編號>`：只寫這個案例的測試，執行後確認失敗原因是行為尚不存在。不寫實作，只允許加入沒有行為的空殼。
  - `/tdd 綠燈 <案例編號>`：只寫讓這個案例通過的最少實作，全部測試通過。TDD Slice 在本步驟做意圖驗證；Acceptance Journey 在本步驟逐步推進。
  - `/tdd 重構 <案例編號>`：整理本案例紅燈與綠燈修改的程式與測試，不改變行為，全部測試保持通過。沒有東西要整理時，寫明「沒有修改」並打勾。
  - `[非 TDD]`：不呼叫 `tdd`。描述最後寫「原因：…」。
- 同一個案例的紅燈、綠燈、重構任務一定相鄰，依序執行，不標 [P]。
- 綠燈任務寫出要修改的實作檔。第一次需要共用程式（連線池、錯誤回應格式）的綠燈任務，在描述中寫出要一併建立的共用檔。
- Include exact file paths in descriptions

## Path Conventions

- 後端：`connect-four/backend/src/main/java/tw/connectfour/` 與 `connect-four/backend/src/test/java/tw/connectfour/`。
- 前端：`connect-four/frontend/src/` 與 `connect-four/frontend/e2e/`。
- 路徑都從 repo 根目錄算起。

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 [非 TDD] 在 `connect-four/backend/pom.xml` 設定 Java 25、Spring Boot 3.5.16、JUnit 5 及 JaCoCo 0.8.14，建立 `connect-four/backend/src/main/java/tw/connectfour/ConnectFourApplication.java` 與 `connect-four/backend/src/main/resources/application.properties`，設定本機 8191。確認 Maven 可解析依賴並編譯（research §1、§4、§5）。原因：後端專案初始化。
  - **Must Read**
    - `research.md` → §1 — Why：後端版本與分層
    - `research.md` → §4 — Why：開發後端綁定位置
    - `research.md` → §5 — Why：後端測試與覆蓋率配置

- [X] T002 [非 TDD] 在 `connect-four/frontend/package.json` 建立 Vue 3、Vite 7 與 Playwright 專案，產生 `connect-four/frontend/package-lock.json`，建立 `connect-four/frontend/index.html`、`connect-four/frontend/src/main.js`、`connect-four/frontend/src/App.vue` 與 `connect-four/frontend/vite.config.js` 的最小掛載和代理。執行 npm install 與 npm run build（research §2、§4、§5）。原因：前端專案初始化。
  - **Must Read**
    - `research.md` → §2 — Why：Vue 單頁與套件範圍
    - `research.md` → §4 — Why：開發與 E2E proxy 目標
    - `research.md` → §5 — Why：npm 命令

- [X] T003 [非 TDD] 建立 `connect-four/.gitignore`，排除 node_modules、target、dist、test-results、playwright-report 與產生的覆蓋率。使用 git status 核對只列可提交的專案檔（research §5）。原因：建置產物管理。
  - **Must Read**
    - `research.md` → §5 — Why：建置、測試及覆蓋率產物位置

- [X] T004 [非 TDD] 在 `connect-four/backend/src/main/java/tw/connectfour/controller/HealthController.java` 增加 Setup 用的 GET /api/health。新增 `connect-four/backend/src/test/java/tw/connectfour/ApplicationSmokeTest.java`，測試名以 SETUP-01 開頭，透過真實 HTTP 驗證 200 及 status UP。跑 mvn test 並確認至少有 1 個測試通過（research §5）。原因：驗證環境能執行 Maven 測試與啟動 Spring Boot。
  - **Must Read**
    - `research.md` → §5 — Why：健康探針與真實 HTTP 測試命令
    - `testplan.md` → 環境「SETUP-01」 — Why：煙霧案例編號、呼叫與預期回應

- [X] T005 [非 TDD] 在 `connect-four/frontend/playwright.config.js` 綁定 5192、8192，並設定 Chromium 與兩個啟動程序。新增 `connect-four/frontend/e2e/smoke.spec.js` 測試名以 SETUP-02 開頭，經前端 /api/health 查證真的後端。執行 npx playwright install chromium 與 npx playwright test，確認煙霧案例至少 1 個通過（research §4、§5）。原因：首次安裝瀏覽器與端對端環境驗證。
  - **Must Read**
    - `research.md` → §4 — Why：隔離連接埠與 Vite proxy
    - `research.md` → §5 — Why：Playwright 啟動設定及健康回應
    - `testplan.md` → 環境「SETUP-02」 — Why：煙霧案例編號與真實代理檢查

**Checkpoint**: Maven 實測、npm 建置、Chromium 和經 Vite 到真實後端的煙霧測試皆通過。

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 只放測試與執行環境。共用的功能程式由第一個需要它的綠燈任務建立。

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T006 [非 TDD] 核對 `connect-four/backend/pom.xml` 與 `connect-four/frontend/playwright.config.js` 的測試分組。重跑 mvn clean verify 與 npx playwright test，確認 JaCoCo 產生 target/site/jacoco/index.html、測試伺服器沒有重用其他服務。用 lsof 檢查服務退出後釋放本次的埠（research §4、§5）。原因：TDD 前確認隔離時的測試與覆蓋率環境。
  - **Must Read**
    - `research.md` → §4 — Why：指定連接埠、綁定位址與 Vite 代理目標
    - `research.md` → §5 — Why：覆蓋率命令與 Playwright 伺服器隔離

**Checkpoint**: 測試環境就緒，可以開始第一個紅燈任務。

---

## Phase 3: User Story 2 - 同機雙人對戰 (Priority: P1，開發順序 1) 🎯 MVP

**Goal**: A、B 在同一頁輪流下，結算後能開新局。

**Independent Test**: 執行 testplan.md 的 FE-01。

### 後端（B1、B2、B3）

> 對局只用後端記憶體。沒有資料庫工作。

- [X] T007 [US2] /tdd 紅燈 BE-01 在 `connect-four/backend/src/test/java/tw/connectfour/BoardTest.java` 加入「空盤落到最底格」的失敗測試，依案例觀測通道確認失敗原因（FR-004、US2-2）。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T008 [US2] /tdd 綠燈 BE-01 在 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java` 使「空盤落到最底格」通過。落點等於列 6、欄 4，棋子為 A。執行案例與回歸（FR-004、US2-2）。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：Spring 無關的棋盤領域
    - `spec.md` → FR-004 — Why：棋盤尺寸與重力落點
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T009 [US2] /tdd 重構 BE-01 檢視 `connect-four/backend/src/test/java/tw/connectfour/BoardTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java` 本循環改動。去除此循環確實新增的重複，維持「空盤落到最底格」可觀察行為，重跑測試（FR-004、US2-2）。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T010 [US2] /tdd 紅燈 BE-02 在 `connect-four/backend/src/test/java/tw/connectfour/BoardTest.java` 加入「同欄第二顆疊在上方」的失敗測試，依案例觀測通道確認失敗原因（FR-004、US2-2）。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T011 [US2] /tdd 綠燈 BE-02 在 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java` 使「同欄第二顆疊在上方」通過。落點等於列 5、欄 4，棋子為 B。執行案例與回歸（FR-004、US2-2）。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：Spring 無關的棋盤領域
    - `spec.md` → FR-004 — Why：棋盤尺寸與重力落點
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T012 [US2] /tdd 重構 BE-02 檢視 `connect-four/backend/src/test/java/tw/connectfour/BoardTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java` 本循環改動。去除此循環確實新增的重複，維持「同欄第二顆疊在上方」可觀察行為，重跑測試（FR-004、US2-2）。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T013 [US2] /tdd 紅燈 BE-03 在 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 加入「合法落子後換手」的失敗測試，依案例觀測通道確認失敗原因（FR-003、US2-1）。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T014 [US2] /tdd 綠燈 BE-03 在 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 使「合法落子後換手」通過。下一位等於 B，下一手為第 2 手。執行案例與回歸（FR-003、US2-1）。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：Spring 無關的規則分層
    - `spec.md` → FR-003 — Why：重力、輪替和終局的領域規則
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T015 [US2] /tdd 重構 BE-03 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 本循環改動。去除此循環確實新增的重複，維持「合法落子後換手」可觀察行為，重跑測試（FR-003、US2-1）。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T016 [US2] /tdd 紅燈 BE-04 在 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 加入「滿欄拒絕落子」的失敗測試，依案例觀測通道確認失敗原因（FR-004、US2-3）。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T017 [US2] /tdd 綠燈 BE-04 在 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 使「滿欄拒絕落子」通過。落子被拒絕。執行案例與回歸（FR-004、US2-3）。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：Spring 無關的規則分層
    - `spec.md` → FR-004 — Why：重力、輪替和終局的領域規則
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T018 [US2] /tdd 重構 BE-04 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 本循環改動。去除此循環確實新增的重複，維持「滿欄拒絕落子」可觀察行為，重跑測試（FR-004、US2-3）。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T019 [US2] /tdd 紅燈 BE-05 在 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 加入「橫連四」的失敗測試，依案例觀測通道確認失敗原因（FR-005、US2-4）。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T020 [US2] /tdd 綠燈 BE-05 在 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 使「橫連四」通過。WIN，winner = FIRST，底列第 1～4 欄連四。執行案例與回歸（FR-005、US2-4）。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：Spring 無關的規則分層
    - `spec.md` → FR-005 — Why：重力、輪替和終局的領域規則
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T021 [US2] /tdd 重構 BE-05 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 本循環改動。去除此循環確實新增的重複，維持「橫連四」可觀察行為，重跑測試（FR-005、US2-4）。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T022 [US2] /tdd 紅燈 BE-06 在 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 加入「直連四」的失敗測試，依案例觀測通道確認失敗原因（FR-005、US2-5）。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T023 [US2] /tdd 綠燈 BE-06 在 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 使「直連四」通過。WIN，winner = FIRST，第 1 欄列 3～6 連四。執行案例與回歸（FR-005、US2-5）。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：Spring 無關的規則分層
    - `spec.md` → FR-005 — Why：重力、輪替和終局的領域規則
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T024 [US2] /tdd 重構 BE-06 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 本循環改動。去除此循環確實新增的重複，維持「直連四」可觀察行為，重跑測試（FR-005、US2-5）。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T025 [US2] /tdd 紅燈 BE-07 在 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 加入「左下到右上斜連四」的失敗測試，依案例觀測通道確認失敗原因（FR-005、US2-6）。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T026 [US2] /tdd 綠燈 BE-07 在 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 使「左下到右上斜連四」通過。WIN，winner = FIRST，連線端點為（列 6，欄 1）與（列 3，欄 4）。執行案例與回歸（FR-005、US2-6）。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：Spring 無關的規則分層
    - `spec.md` → FR-005 — Why：重力、輪替和終局的領域規則
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T027 [US2] /tdd 重構 BE-07 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 本循環改動。去除此循環確實新增的重複，維持「左下到右上斜連四」可觀察行為，重跑測試（FR-005、US2-6）。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T028 [US2] /tdd 紅燈 BE-08 在 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 加入「左上到右下斜連四」的失敗測試，依案例觀測通道確認失敗原因（FR-005、US2-7）。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T029 [US2] /tdd 綠燈 BE-08 在 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 使「左上到右下斜連四」通過。WIN，winner = FIRST，連線端點為（列 3，欄 4）與（列 6，欄 7）。執行案例與回歸（FR-005、US2-7）。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：Spring 無關的規則分層
    - `spec.md` → FR-005 — Why：重力、輪替和終局的領域規則
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T030 [US2] /tdd 重構 BE-08 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 本循環改動。去除此循環確實新增的重複，維持「左上到右下斜連四」可觀察行為，重跑測試（FR-005、US2-7）。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T031 [US2] /tdd 紅燈 BE-09 在 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 加入「滿盤無連四判和局」的失敗測試，依案例觀測通道確認失敗原因（FR-005、US2-8）。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T032 [US2] /tdd 綠燈 BE-09 在 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 使「滿盤無連四判和局」通過。DRAW，winner 為空，42 格皆有棋子。執行案例與回歸（FR-005、US2-8）。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：Spring 無關的規則分層
    - `spec.md` → FR-005 — Why：重力、輪替和終局的領域規則
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T033 [US2] /tdd 重構 BE-09 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 本循環改動。去除此循環確實新增的重複，維持「滿盤無連四判和局」可觀察行為，重跑測試（FR-005、US2-8）。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T034 [US2] /tdd 紅燈 BE-10 在 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 加入「滿盤連四先判勝」的失敗測試，依案例觀測通道確認失敗原因（FR-005、US2-9）。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T035 [US2] /tdd 綠燈 BE-10 在 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 使「滿盤連四先判勝」通過。WIN，winner = SECOND，第 1 列第 4～7 欄連四，42 格皆有棋子。執行案例與回歸（FR-005、US2-9）。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：Spring 無關的規則分層
    - `spec.md` → FR-005 — Why：重力、輪替和終局的領域規則
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T036 [US2] /tdd 重構 BE-10 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/Board.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` 本循環改動。去除此循環確實新增的重複，維持「滿盤連四先判勝」可觀察行為，重跑測試（FR-005、US2-9）。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T037 [US2] /tdd 紅燈 BE-11 在 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 加入「以 HTTP 建立雙人空局」的失敗測試，依案例觀測通道確認失敗原因（FR-003、FR-004、US2-1）。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T038 [US2] /tdd 綠燈 BE-11 在 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 使「以 HTTP 建立雙人空局」通過。createGame（POST /api/games） → 201。Location 尾段等於回應的 gameId。mode = LOCAL，turnNumber = 1，nextParticipant = FIRST，board 為 6 列 × 7 欄且全為 null。建立共用的錯誤回應與程序記憶體查找，遵循合約的 INVALID_REQUEST 與 GAME_NOT_FOUND。執行案例與回歸（FR-003、FR-004、US2-1）。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `contracts/openapi.yaml` → `createGame` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `research.md` → §3 — Why：對局儲存、序列化和手數檢查
    - `research.md` → §4 — Why：HTTP 請求與回傳邊界
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T039 [US2] /tdd 重構 BE-11 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 本循環改動。去除此循環確實新增的重複，維持「以 HTTP 建立雙人空局」可觀察行為，重跑測試（FR-003、FR-004、US2-1）。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T040 [US2] /tdd 紅燈 BE-12 在 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 加入「依 ID 讀回相同快照」的失敗測試，依案例觀測通道確認失敗原因（FR-003、US2-1）。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T041 [US2] /tdd 綠燈 BE-12 在 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 使「依 ID 讀回相同快照」通過。getGame（GET /api/games/{gameId}） → 200，回傳快照與雙人局建立時相同。執行案例與回歸（FR-003、US2-1）。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `contracts/openapi.yaml` → `getGame` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `research.md` → §3 — Why：對局儲存、序列化和手數檢查
    - `research.md` → §4 — Why：HTTP 請求與回傳邊界
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T042 [US2] /tdd 重構 BE-12 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 本循環改動。去除此循環確實新增的重複，維持「依 ID 讀回相同快照」可觀察行為，重跑測試（FR-003、US2-1）。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T043 [US2] /tdd 紅燈 BE-13 在 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 加入「雙人落子回傳落點與快照」的失敗測試，依案例觀測通道確認失敗原因（FR-003、FR-004、US2-1、US2-2）。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T044 [US2] /tdd 綠燈 BE-13 在 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 使「雙人落子回傳落點與快照」通過。playMove（POST /api/games/{gameId}/moves） → 200，moves 恰有一手，為 FIRST 第 1 手、列 6、欄 4。game.board 該格為 FIRST，game.nextParticipant = SECOND，game.turnNumber = 2。執行案例與回歸（FR-003、FR-004、US2-1、US2-2）。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `contracts/openapi.yaml` → `playMove` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `research.md` → §3 — Why：對局儲存、序列化和手數檢查
    - `research.md` → §4 — Why：HTTP 請求與回傳邊界
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T045 [US2] /tdd 重構 BE-13 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 本循環改動。去除此循環確實新增的重複，維持「雙人落子回傳落點與快照」可觀察行為，重跑測試（FR-003、FR-004、US2-1、US2-2）。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T046 [US2] /tdd 紅燈 BE-14 在 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 加入「HTTP 拒絕滿欄並保留狀態」的失敗測試，依案例觀測通道確認失敗原因（FR-004、US2-3）。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T047 [US2] /tdd 綠燈 BE-14 在 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 使「HTTP 拒絕滿欄並保留狀態」通過。playMove（POST /api/games/{gameId}/moves）、getGame（GET /api/games/{gameId}） → 409，code = COLUMN_FULL。執行案例與回歸（FR-004、US2-3）。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `contracts/openapi.yaml` → `playMove` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `contracts/openapi.yaml` → `getGame` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `research.md` → §3 — Why：對局儲存、序列化和手數檢查
    - `research.md` → §4 — Why：HTTP 請求與回傳邊界
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T048 [US2] /tdd 重構 BE-14 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 本循環改動。去除此循環確實新增的重複，維持「HTTP 拒絕滿欄並保留狀態」可觀察行為，重跑測試（FR-004、US2-3）。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T049 [US2] /tdd 紅燈 BE-15 在 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 加入「HTTP 拒絕已送過的手數」的失敗測試，依案例觀測通道確認失敗原因（FR-003、FR-004、US2-1、US2-2）。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T050 [US2] /tdd 綠燈 BE-15 在 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 使「HTTP 拒絕已送過的手數」通過。playMove（POST /api/games/{gameId}/moves）、getGame（GET /api/games/{gameId}） → 409，code = STALE_TURN。執行案例與回歸（FR-003、FR-004、US2-1、US2-2）。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `contracts/openapi.yaml` → `playMove` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `contracts/openapi.yaml` → `getGame` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `research.md` → §3 — Why：對局儲存、序列化和手數檢查
    - `research.md` → §4 — Why：HTTP 請求與回傳邊界
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T051 [US2] /tdd 重構 BE-15 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 本循環改動。去除此循環確實新增的重複，維持「HTTP 拒絕已送過的手數」可觀察行為，重跑測試（FR-003、FR-004、US2-1、US2-2）。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T052 [US2] /tdd 紅燈 BE-16 在 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 加入「HTTP 拒絕結束後落子」的失敗測試，依案例觀測通道確認失敗原因（FR-008、US2-12）。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T053 [US2] /tdd 綠燈 BE-16 在 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 使「HTTP 拒絕結束後落子」通過。playMove（POST /api/games/{gameId}/moves）、getGame（GET /api/games/{gameId}） → 409，code = GAME_FINISHED。執行案例與回歸（FR-008、US2-12）。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `contracts/openapi.yaml` → `playMove` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `contracts/openapi.yaml` → `getGame` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `research.md` → §3 — Why：對局儲存、序列化和手數檢查
    - `research.md` → §4 — Why：HTTP 請求與回傳邊界
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T054 [US2] /tdd 重構 BE-16 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 本循環改動。去除此循環確實新增的重複，維持「HTTP 拒絕結束後落子」可觀察行為，重跑測試（FR-008、US2-12）。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

### Acceptance Journey（F1、F2、F3）

- [X] T055 [US2] /tdd 紅燈 FE-01 在 `connect-four/frontend/e2e/game.spec.js` 加入「雙人完整對局並再玩」的失敗測試，依案例觀測通道確認失敗原因（FR-003、FR-004、FR-005、FR-006、FR-008、FR-009、SC-002、SC-003、US2-1、US2-5、US2-12）。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T056 [US2] /tdd 綠燈 FE-01 在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/gameApi.js`、`connect-four/frontend/src/components/GameBoard.vue` 使「雙人完整對局並再玩」通過。串接「雙人對戰」、交替落子、顯示「玩家 A 獲勝」、同模式「再玩一局」。只建立本 Journey 所需的基本控制項及結果。預覽、進行中重開、關頁隔離及和局畫面留給後續 Slice。執行案例與回歸（FR-003、FR-004、FR-005、FR-006、FR-008、FR-009、SC-002、SC-003、US2-1、US2-5、US2-12）。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `ui/plan.md` → §3.3 — Why：選單、欄選取與再玩等操作
    - `ui/plan.md` → §4 — Why：對局中及結束時的畫面狀態
    - `ui/plan.md` → §5 — Why：驗證回饋與錯誤狀態
    - `research.md` → §2 — Why：Vue 顯示與頁面本地狀態
    - `research.md` → §4 — Why：瀏覽器經 Vite proxy 呼叫 API
    - `contracts/openapi.yaml` → `createGame` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `contracts/openapi.yaml` → `playMove` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T057 [US2] /tdd 重構 FE-01 檢視 `connect-four/frontend/e2e/game.spec.js` 與 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/gameApi.js`、`connect-four/frontend/src/components/GameBoard.vue` 本循環改動。去除此循環確實新增的重複，維持「雙人完整對局並再玩」可觀察行為，重跑測試（FR-003、FR-004、FR-005、FR-006、FR-008、FR-009、SC-002、SC-003、US2-1、US2-5、US2-12）。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

### 前端（F1、F2、F3）

- [X] T058 [US2] /tdd 紅燈 FE-02 在 `connect-four/frontend/e2e/game.spec.js` 加入「選欄預覽並垂直落子」的失敗測試，依案例觀測通道確認失敗原因（FR-007、US2-10）。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T059 [US2] /tdd 綠燈 FE-02 在 `connect-four/frontend/src/components/GameBoard.vue`、`connect-four/frontend/src/App.vue` 使「選欄預覽並垂直落子」通過。移入與鍵盤聚焦時都標示第 4 欄：上方有 A 棋，列 6、欄 4 有虛線圈。按 Enter 後 A 棋沿同一欄由上往下到列 6，B 的玩家卡顯示第 2 手；在前兩個操作中格子未填入棋子。執行案例與回歸（FR-007、US2-10）。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `ui/plan.md` → §3.3 — Why：選單、欄選取與再玩等操作
    - `ui/plan.md` → §4 — Why：對局中及結束時的畫面狀態
    - `ui/plan.md` → §5 — Why：驗證回饋與錯誤狀態
    - `research.md` → §2 — Why：Vue 顯示與頁面本地狀態
    - `research.md` → §4 — Why：瀏覽器經 Vite proxy 呼叫 API
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T060 [US2] /tdd 重構 FE-02 檢視 `connect-four/frontend/e2e/game.spec.js` 與 `connect-four/frontend/src/components/GameBoard.vue`、`connect-four/frontend/src/App.vue` 本循環改動。去除此循環確實新增的重複，維持「選欄預覽並垂直落子」可觀察行為，重跑測試（FR-007、US2-10）。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T061 [US2] /tdd 紅燈 FE-03 在 `connect-four/frontend/e2e/game.spec.js` 加入「進行中重新開始」的失敗測試，依案例觀測通道確認失敗原因（FR-009、SC-003、US2-11）。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T062 [US2] /tdd 綠燈 FE-03 在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/gameApi.js` 使「進行中重新開始」通過。仍在雙人對局，42 格空白、玩家 A 顯示第 1 手。執行案例與回歸（FR-009、SC-003、US2-11）。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `ui/plan.md` → §3.3 — Why：選單、欄選取與再玩等操作
    - `ui/plan.md` → §4 — Why：對局中及結束時的畫面狀態
    - `ui/plan.md` → §5 — Why：驗證回饋與錯誤狀態
    - `research.md` → §2 — Why：Vue 顯示與頁面本地狀態
    - `research.md` → §4 — Why：瀏覽器經 Vite proxy 呼叫 API
    - `contracts/openapi.yaml` → `createGame` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T063 [US2] /tdd 重構 FE-03 檢視 `connect-four/frontend/e2e/game.spec.js` 與 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/gameApi.js` 本循環改動。去除此循環確實新增的重複，維持「進行中重新開始」可觀察行為，重跑測試（FR-009、SC-003、US2-11）。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T064 [US2] /tdd 紅燈 FE-04 在 `connect-four/frontend/e2e/game.spec.js` 加入「關頁後從選單重新進入」的失敗測試，依案例觀測通道確認失敗原因（FR-010、US2-13）。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T065 [US2] /tdd 綠燈 FE-04 在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/gameApi.js` 使「關頁後從選單重新進入」通過。看見兩個模式按鈕，畫面沒有舊局棋盤。執行案例與回歸（FR-010、US2-13）。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `ui/plan.md` → §3.3 — Why：選單、欄選取與再玩等操作
    - `ui/plan.md` → §4 — Why：對局中及結束時的畫面狀態
    - `ui/plan.md` → §5 — Why：驗證回饋與錯誤狀態
    - `research.md` → §2 — Why：Vue 顯示與頁面本地狀態
    - `research.md` → §4 — Why：瀏覽器經 Vite proxy 呼叫 API
    - `contracts/openapi.yaml` → `createGame` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T066 [US2] /tdd 重構 FE-04 檢視 `connect-four/frontend/e2e/game.spec.js` 與 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/gameApi.js` 本循環改動。去除此循環確實新增的重複，維持「關頁後從選單重新進入」可觀察行為，重跑測試（FR-010、US2-13）。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T067 [US2] /tdd 紅燈 FE-05 在 `connect-four/frontend/e2e/game.spec.js` 加入「滿盤無連四時顯示和局」的失敗測試，依案例觀測通道確認失敗原因（FR-008、US2-8）。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T068 [US2] /tdd 綠燈 FE-05 在 `connect-four/frontend/src/App.vue` 使「滿盤無連四時顯示和局」通過。42 格有棋子，明示「和局」。執行案例與回歸（FR-008、US2-8）。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `ui/plan.md` → §3.3 — Why：選單、欄選取與再玩等操作
    - `ui/plan.md` → §4 — Why：對局中及結束時的畫面狀態
    - `ui/plan.md` → §5 — Why：驗證回饋與錯誤狀態
    - `research.md` → §2 — Why：Vue 顯示與頁面本地狀態
    - `research.md` → §4 — Why：瀏覽器經 Vite proxy 呼叫 API
    - `contracts/openapi.yaml` → `playMove` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T069 [US2] /tdd 重構 FE-05 檢視 `connect-four/frontend/e2e/game.spec.js` 與 `connect-four/frontend/src/App.vue` 本循環改動。去除此循環確實新增的重複，維持「滿盤無連四時顯示和局」可觀察行為，重跑測試（FR-008、US2-8）。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「雙人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

**Checkpoint**: FE-01 與本階段各 Slice 通過。

---

## Phase 4: User Story 1 - 與機器人對戰 (Priority: P1，開發順序 2)

**Goal**: 訪客先手，機器人自動回手，完成指定七手並可再玩。

**Independent Test**: 執行 testplan.md 的 FE-06。

### 後端（B1、B3）

- [X] T070 [US1] /tdd 紅燈 BE-17 在 `connect-four/backend/src/test/java/tw/connectfour/RobotStrategyTest.java` 加入「有勝著優先獲勝」的失敗測試，依案例觀測通道確認失敗原因（FR-002、US1-2）。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T071 [US1] /tdd 綠燈 BE-17 在 `connect-four/backend/src/main/java/tw/connectfour/domain/RobotStrategy.java` 使「有勝著優先獲勝」通過。只回傳一個欄位。預期欄：7。執行案例與回歸（FR-002、US1-2）。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：機器人須為純 Java 類別
    - `spec.md` → FR-002 — Why：選欄的三層優先與固定欄序
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T072 [US1] /tdd 重構 BE-17 檢視 `connect-four/backend/src/test/java/tw/connectfour/RobotStrategyTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/RobotStrategy.java` 本循環改動。去除此循環確實新增的重複，維持「有勝著優先獲勝」可觀察行為，重跑測試（FR-002、US1-2）。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T073 [US1] /tdd 紅燈 BE-18 在 `connect-four/backend/src/test/java/tw/connectfour/RobotStrategyTest.java` 加入「唯一威脅優先堵住」的失敗測試，依案例觀測通道確認失敗原因（FR-002、US1-3）。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T074 [US1] /tdd 綠燈 BE-18 在 `connect-four/backend/src/main/java/tw/connectfour/domain/RobotStrategy.java` 使「唯一威脅優先堵住」通過。只回傳一個欄位。預期欄：1。執行案例與回歸（FR-002、US1-3）。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：機器人須為純 Java 類別
    - `spec.md` → FR-002 — Why：選欄的三層優先與固定欄序
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T075 [US1] /tdd 重構 BE-18 檢視 `connect-four/backend/src/test/java/tw/connectfour/RobotStrategyTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/RobotStrategy.java` 本循環改動。去除此循環確實新增的重複，維持「唯一威脅優先堵住」可觀察行為，重跑測試（FR-002、US1-3）。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T076 [US1] /tdd 紅燈 BE-19 在 `connect-four/backend/src/test/java/tw/connectfour/RobotStrategyTest.java` 加入「依靠中間順序挑合法欄」的失敗測試，依案例觀測通道確認失敗原因（FR-002、US1-4）。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T077 [US1] /tdd 綠燈 BE-19 在 `connect-four/backend/src/main/java/tw/connectfour/domain/RobotStrategy.java` 使「依靠中間順序挑合法欄」通過。只回傳一個欄位。預期欄：子案例 A～G 依序為 4、3、5、2、6、1、7。執行案例與回歸（FR-002、US1-4）。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：機器人須為純 Java 類別
    - `spec.md` → FR-002 — Why：選欄的三層優先與固定欄序
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T078 [US1] /tdd 重構 BE-19 檢視 `connect-four/backend/src/test/java/tw/connectfour/RobotStrategyTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/RobotStrategy.java` 本循環改動。去除此循環確實新增的重複，維持「依靠中間順序挑合法欄」可觀察行為，重跑測試（FR-002、US1-4）。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T079 [US1] /tdd 紅燈 BE-20 在 `connect-four/backend/src/test/java/tw/connectfour/RobotStrategyTest.java` 加入「雙重威脅只堵優先欄」的失敗測試，依案例觀測通道確認失敗原因（FR-002、US1-5）。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T080 [US1] /tdd 綠燈 BE-20 在 `connect-four/backend/src/main/java/tw/connectfour/domain/RobotStrategy.java` 使「雙重威脅只堵優先欄」通過。只回傳一個欄位。預期欄：3。執行案例與回歸（FR-002、US1-5）。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `research.md` → §1 — Why：機器人須為純 Java 類別
    - `spec.md` → FR-002 — Why：選欄的三層優先與固定欄序
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T081 [US1] /tdd 重構 BE-20 檢視 `connect-four/backend/src/test/java/tw/connectfour/RobotStrategyTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/RobotStrategy.java` 本循環改動。去除此循環確實新增的重複，維持「雙重威脅只堵優先欄」可觀察行為，重跑測試（FR-002、US1-5）。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T082 [US1] /tdd 紅燈 BE-21 在 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 加入「機器人模式同一回應含兩手」的失敗測試，依案例觀測通道確認失敗原因（FR-001、FR-002、FR-004、US1-1、US1-4、US1-6）。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T083 [US1] /tdd 綠燈 BE-21 在 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 使「機器人模式同一回應含兩手」通過。createGame（POST /api/games）、playMove（POST /api/games/{gameId}/moves） → 200，moves 恰為 FIRST（列 6、欄 4、第 1 手）、SECOND（列 5、欄 4、第 2 手），game.board 在兩個落點更新。game.nextParticipant = FIRST，game.turnNumber = 3。執行案例與回歸（FR-001、FR-002、FR-004、US1-1、US1-4、US1-6）。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `contracts/openapi.yaml` → `createGame` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `contracts/openapi.yaml` → `playMove` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `research.md` → §3 — Why：對局儲存、序列化和手數檢查
    - `research.md` → §4 — Why：HTTP 請求與回傳邊界
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T084 [US1] /tdd 重構 BE-21 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 本循環改動。去除此循環確實新增的重複，維持「機器人模式同一回應含兩手」可觀察行為，重跑測試（FR-001、FR-002、FR-004、US1-1、US1-4、US1-6）。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T085 [US1] /tdd 紅燈 BE-22 在 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 加入「機器人對局玩家勝利後不加手」的失敗測試，依案例觀測通道確認失敗原因（FR-002、FR-008、US1-6）。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「機器人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T086 [US1] /tdd 綠燈 BE-22 在 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 使「機器人對局玩家勝利後不加手」通過。playMove（POST /api/games/{gameId}/moves） → 200，moves 恰為 FIRST（列 6、欄 7、第 7 手），game.result = WIN，game.winner = FIRST，game.nextParticipant 與 game.turnNumber 都是 null。執行案例與回歸（FR-002、FR-008、US1-6）。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「機器人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `contracts/openapi.yaml` → `playMove` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `research.md` → §3 — Why：對局儲存、序列化和手數檢查
    - `research.md` → §4 — Why：HTTP 請求與回傳邊界
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

- [X] T087 [US1] /tdd 重構 BE-22 檢視 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/GameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GameService.java` 本循環改動。去除此循環確實新增的重複，維持「機器人對局玩家勝利後不加手」可觀察行為，重跑測試（FR-002、FR-008、US1-6）。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「機器人 HTTP 空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例與同端點回歸的命令

### Acceptance Journey（F1、F2、F3）

- [X] T088 [US1] /tdd 紅燈 FE-06 在 `connect-four/frontend/e2e/game.spec.js` 加入「機器人完整對局並再玩」的失敗測試，依案例觀測通道確認失敗原因（FR-001、FR-002、FR-004、FR-006、FR-008、FR-009、SC-001、SC-003、US1-1、US1-5、US1-6、US1-7）。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T089 [US1] /tdd 綠燈 FE-06 在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/gameApi.js`、`connect-four/frontend/src/components/GameBoard.vue` 使「機器人完整對局並再玩」通過。串接「與機器人對戰」與 ROBOT 回應。依 moves 順序套用雙方落點，呈現「你獲勝」及同模式「再玩一局」。返回模式與另一方獲勝的分支交給後續 Slice。執行案例與回歸（FR-001、FR-002、FR-004、FR-006、FR-008、FR-009、SC-001、SC-003、US1-1、US1-5、US1-6、US1-7）。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `ui/plan.md` → §3.3 — Why：選單、欄選取與再玩等操作
    - `ui/plan.md` → §4 — Why：對局中及結束時的畫面狀態
    - `ui/plan.md` → §5 — Why：驗證回饋與錯誤狀態
    - `research.md` → §2 — Why：Vue 顯示與頁面本地狀態
    - `research.md` → §4 — Why：瀏覽器經 Vite proxy 呼叫 API
    - `contracts/openapi.yaml` → `createGame` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `contracts/openapi.yaml` → `playMove` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T090 [US1] /tdd 重構 FE-06 檢視 `connect-four/frontend/e2e/game.spec.js` 與 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/gameApi.js`、`connect-four/frontend/src/components/GameBoard.vue` 本循環改動。去除此循環確實新增的重複，維持「機器人完整對局並再玩」可觀察行為，重跑測試（FR-001、FR-002、FR-004、FR-006、FR-008、FR-009、SC-001、SC-003、US1-1、US1-5、US1-6、US1-7）。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

### 前端（F1、F2、F3）

- [X] T091 [US1] /tdd 紅燈 FE-07 在 `connect-four/frontend/e2e/game.spec.js` 加入「由機器人模式切到雙人」的失敗測試，依案例觀測通道確認失敗原因（FR-006、US2-14）。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「機器人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T092 [US1] /tdd 綠燈 FE-07 在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/gameApi.js` 使「由機器人模式切到雙人」通過。看見「雙人對局」及 A、B 兩張卡，42 格空位，A 由第 1 手開始。執行案例與回歸（FR-006、US2-14）。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「機器人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `ui/plan.md` → §3.3 — Why：選單、欄選取與再玩等操作
    - `ui/plan.md` → §4 — Why：對局中及結束時的畫面狀態
    - `ui/plan.md` → §5 — Why：驗證回饋與錯誤狀態
    - `research.md` → §2 — Why：Vue 顯示與頁面本地狀態
    - `research.md` → §4 — Why：瀏覽器經 Vite proxy 呼叫 API
    - `contracts/openapi.yaml` → `createGame` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T093 [US1] /tdd 重構 FE-07 檢視 `connect-four/frontend/e2e/game.spec.js` 與 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/gameApi.js` 本循環改動。去除此循環確實新增的重複，維持「由機器人模式切到雙人」可觀察行為，重跑測試（FR-006、US2-14）。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「機器人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T094 [US1] /tdd 紅燈 FE-08 在 `connect-four/frontend/e2e/game.spec.js` 加入「機器人先連四時顯示機器人獲勝」的失敗測試，依案例觀測通道確認失敗原因（FR-008、US1-2）。
  - **Must Read**
    - `testplan.md` → FE-08 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「機器人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T095 [US1] /tdd 綠燈 FE-08 在 `connect-four/frontend/src/App.vue` 使「機器人先連四時顯示機器人獲勝」通過。機器人的四顆棋位在第 4 欄，顯示「機器人獲勝」。執行案例與回歸（FR-008、US1-2）。
  - **Must Read**
    - `testplan.md` → FE-08 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「機器人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `ui/plan.md` → §3.3 — Why：選單、欄選取與再玩等操作
    - `ui/plan.md` → §4 — Why：對局中及結束時的畫面狀態
    - `ui/plan.md` → §5 — Why：驗證回饋與錯誤狀態
    - `research.md` → §2 — Why：Vue 顯示與頁面本地狀態
    - `research.md` → §4 — Why：瀏覽器經 Vite proxy 呼叫 API
    - `contracts/openapi.yaml` → `playMove` — Why：請求結構、快照與可觀察的成功和拒絕回應
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

- [X] T096 [US1] /tdd 重構 FE-08 檢視 `connect-four/frontend/e2e/game.spec.js` 與 `connect-four/frontend/src/App.vue` 本循環改動。去除此循環確實新增的重複，維持「機器人先連四時顯示機器人獲勝」可觀察行為，重跑測試（FR-008、US1-2）。
  - **Must Read**
    - `testplan.md` → FE-08 — Why：本循環的輸入、斷言、前置條件與預期紅燈
    - `testplan.md` → Fixture「機器人瀏覽器空局」 — Why：依公開邊界建立本案例的獨立資料
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例與同端點回歸的命令

**Checkpoint**: FE-06 與本階段各 Slice 通過。

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T097 [非 TDD] 在 `connect-four/backend/pom.xml` 與 `connect-four/frontend/package.json` 對應的專案目錄執行 mvn test、mvn clean verify、npm run build 與 npx playwright test。確認兩條 Acceptance Journey、煙霧測試和規則測試皆有執行，記錄覆蓋率報告與測試摘要（SC-001、SC-002、SC-003、research §5）。原因：兩模式完整回歸及後端覆蓋率查核。
  - **Must Read**
    - `research.md` → §5 — Why：兩端回歸與 JaCoCo 命令
    - `testplan.md` → FE-01、FE-06 — Why：核對兩條 Journey 已納入本次回歸

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3～4)**: 依 testplan.md「開發順序」循序進行：US2 → US1。先建立純 Java 規則、雙人 HTTP 與共用畫面，再接入機器人。
- **Polish (Final Phase)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 2 (P1，開發順序 1)**: 依賴 Setup 與 Foundational。
- **User Story 1 (P1，開發順序 2)**: 使用 US2 的棋盤、對局 API 與選單。機器人規則本身仍以純 Java 驗證。

### Within Each User Story

- 同一個案例：紅燈 → 綠燈 → 重構，一定循序。
- 下一個案例的紅燈，在上一個案例的重構完成後才開始。
- 案例順序依 testplan.md：後端 → Acceptance Journey → 前端。

### Parallel Opportunities

- 本清單依 Setup 關係與共用檔案修改順序執行。沒有標記 [P] 的任務。

---

## Implementation Strategy

### MVP First (開發順序 1 的 User Story)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 2（開發順序 1）
4. **STOP and VALIDATE**: FE-01 與雙人 Slice 通過。
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 2 → Test independently → Deploy/Demo（MVP：雙人連四並再玩）
3. Add User Story 1 → Test independently → Deploy/Demo（機器人七手驗收）
4. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- 四子棋程式路徑獨立於 1A2B。設定與測試限定 `connect-four/`。
- `ui/index.html` 是規劃雛形。依本檔作 TDD 時，功能使用 Vue 與後端合約。

## Phase 6: Convergence

**Purpose**: 處理 `convergence.md` 第 1 輪的附加任務（G1、G2）

- [X] T098 [非 TDD] 在 `connect-four/frontend/src/components/GameBoard.vue` 只反白有空位的欄，維持滿欄按鈕可用與拒絕落子的原行為。在 `connect-four/frontend/e2e/game.spec.js` 驗證滑入滿欄沒有預覽、滿欄回饋仍出現，且空欄預覽保留（FR-004、FR-007、G1）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G1 — Why：`GameBoard.vue` 已計算滿欄沒有落點，反白也需依落點計算
    - `spec.md` → FR-004 — Why：滿欄需拒絕落子，保留目前盤面和回合
    - `spec.md` → FR-007 — Why：預覽只適用有空位的欄
    - `ui/plan.md` → §3.3 使用者操作、§4 滿欄 — Why：預覽標示和滿欄訊息
- [X] T099 [非 TDD] 在 `connect-four/frontend/src/App.vue` 補玩法與落點說明，並在機器人模式的當前訪客卡顯示「輪到你下」。在 `connect-four/frontend/e2e/game.spec.js` 驗證兩種模式的玩法與落點說明，以及機器人堵第 3 欄後的訪客卡提示（FR-002、FR-007、G2）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G2 — Why：缺少的提示位於 `App.vue` 的對局區及玩家卡
    - `spec.md` → Out of Scope — Why：首版只顯示一句玩法提示
    - `ui/plan.md` → §2 視覺風格、§5 雙重威脅 — Why：玩法與落點說明的位置，以及回合提示文字
    - `ui/index.html` → 「選一欄落子，連成四顆就贏。」「棋子會落在該欄最下方的空格。」 — Why：依雛形使用既有玩法及落點說明文案

**Checkpoint**: convergence.md 第 1 輪的附加任務完成，可以再執行 converge
