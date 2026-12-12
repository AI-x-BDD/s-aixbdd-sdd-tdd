---

description: "Task list for 大氣的封面與進場過場 implementation"
---

# Tasks: 大氣的封面與進場過場 (Grand Entrance Effects)

**Input**: Design documents from `/specs/004-grand-entrance-effects/`（依下方 Reference Loading Contract 按任務載入）

**Tests**: 依 `testplan.md` 開發。User Story Phase 中，testplan.md 的每個 TDD Slice 與 Acceptance Journey 拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例、環境設定與文件標成 `[非 TDD]`，並寫出原因。專案已有 pytest 與 Playwright 測試；任務改變既有測試依賴的行為時，在同一個 Phase、同一個端點組排 `[非 TDD]` 的更新任務。Polish 只重跑全部測試，不修改測試。

**Organization**: User Story Phase 依 testplan.md「開發順序」排列（US1 → US2 → US3）。每個 Phase 內依 testplan.md 的案例順序分組：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證；組標題列出介面編號。每個任務下方以 Must Read／Optional 列出執行時要讀的文件部位。

## Reference Loading Contract

執行本檔的任務時，依下列規則載入 `/specs/004-grand-entrance-effects/` 的文件：

1. 開工前只讀本檔，不預先讀 spec package 的其他文件。
2. 每個任務下方列出它的參考，分兩級：
   - **Must Read**：開始這個任務前一定要讀完的部位。
   - **Optional**：只在遇到該項 Why 描述的情況時才讀。
3. 每項參考寫成 `` `檔案` → 部位 — Why：理由 ``。Why 說明這個部位決定任務的哪一部分，讀的時候以它為重點。
4. 只讀列出的部位，不讀整份文件。部位以文件內可搜尋的識別字定位：
   - `testplan.md`：案例編號（例如 `BE-04`）、Fixture 名稱、「測試組」表的測試組名稱、「環境」段的項目名稱
   - `spec.md`：US 情境、FR／NFR／SC 編號、Edge Cases 項目
   - `research.md`、`ui/plan.md`：章節編號（§），以及表格中的狀態、情境或操作編號
   - `techstack.md`、`plan.md`、`checklists/requirements.md`：章節標題
   - `ui/index.html`：畫面雛形；文字和 `ui/plan.md` 不同時，以 `ui/plan.md` 為準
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

- **Web app**: `frontend/src/`（依 plan.md 的 Structure Decision，本次只修改前端；`backend/` 沿用不改）
- 測試：`frontend/e2e/entrance.spec.js`；既有測試 `frontend/e2e/skills.spec.js` 在 US3 調整

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 [非 TDD] 在 `backend/` 執行 `docker compose up -d --wait`，再執行 `cd backend && uv run pytest` 與 `cd frontend && npm run test:e2e`，記錄既有測試的通過數，作為本次的基準；不安裝新套件（research §1）。原因：環境驗證，不是行為
  - **Must Read**
    - `testplan.md` → 環境「資料庫」 — Why：資料庫的啟動方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：前端的測試命令
    - `research.md` → §1 — Why：沿用現有技術，不安裝新套件

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 只放測試與執行環境。連線池、錯誤回應格式等共用程式不在這裡預先寫，由第一個需要它的綠燈任務建立。

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 [非 TDD] 在 `frontend/playwright.config.js` 設定過場測試 `entrance.spec.js` 的執行專案：`motion` 專案（動畫全開）的 `testMatch` 加入 `entrance.spec.js`，只排除它的 FE-14；`chromium` 專案（減少動態）只執行 `entrance.spec.js` 的 FE-14。篩選時要帶檔名，不能影響 `skills.spec.js` 與 `chat.spec.js` 中同樣以 `FE-` 開頭的測試（research §4）。原因：測試環境設定，本身不是被測行為
  - **Must Read**
    - `testplan.md` → 環境「動效」 — Why：哪個案例要減少動態
    - `research.md` → §4 — Why：兩個 Playwright 專案的分工
    - `plan.md` → Source Code (repository root) — Why：要修改的設定檔與新測試檔的位置

**Checkpoint**: 測試環境就緒，可以開始第一個紅燈任務

---

## Phase 3: User Story 1 - 開啟網頁就看到大氣的封面 (Priority: P1，開發順序 1) 🎯 MVP

**Goal**: 開啟網頁時「咻」地展開標題「1A2B 猜數字對戰」，暱稱之後以 4 個大字位數格輸入配對碼；回到封面不重播開場。

**Independent Test**: 執行 testplan.md 的 FE-01。

### Acceptance Journey（F1）

- [X] T003 [US1] /tdd 紅燈 FE-01 在 `frontend/e2e/entrance.spec.js` 為「開場動畫、新標題與大字配對碼」寫失敗的測試（US1-1、US1-2、US1-3、US1-4、FR-001、FR-002、FR-003、FR-004）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：Journey 的步驟、觀測通道與每一步的預期輸出
- [X] T004 [US1] /tdd 綠燈 FE-01 依 Journey 步驟逐步推進，每一步只寫讓該步驟通過的最少實作：在 `frontend/src/App.jsx`、`frontend/src/App.css` 把頁首標題換成「1A2B 猜數字對戰」，`App` 第一次掛載時播放一次 `data-testid="intro-effect"` 的開場動畫；配對碼畫面保留帶「配對碼」標籤的輸入欄，加上 4 個 `data-testid="code-digit"` 的大字位數格；暱稱的錯誤提示沿用既有文字，見 Notes 待確認 1（US1-1、US1-2、US1-3、US1-4、FR-001、FR-002、FR-003、FR-004）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：每一步要通過的預期輸出
    - `ui/plan.md` → §4「開場標題展開」「輸入配對碼」「離開房間回到封面」 — Why：開場動畫、位數格與回到封面的呈現
    - `research.md` → §2 — Why：過場的觸發時機、計時器移除、特效層不接收點擊與動效狀態判斷
    - `research.md` → §3 — Why：CSS 動畫、位數格與閃光、大門的呈現方式
    - `spec.md` → FR-001、FR-002、FR-003、FR-004 — Why：標題文字、只播一次與位數格的要求
- [X] T005 [US1] /tdd 重構 FE-01 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/App.jsx`、`frontend/src/App.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US1-1、US1-2、US1-3、US1-4、FR-001、FR-002、FR-003、FR-004）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：重構後仍要成立的預期輸出

### 前端（F1）

- [X] T006 [US1] /tdd 紅燈 FE-02 在 `frontend/e2e/entrance.spec.js` 為「開場動畫 2 秒內結束」寫失敗的測試（NFR-001、SC-004）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
- [X] T007 [US1] /tdd 綠燈 FE-02 讓 `frontend/src/App.jsx`、`frontend/src/App.css` 的開場動畫由計時器在 2 秒內移除；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（NFR-001、SC-004）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：要讓它通過的預期輸出與意圖
    - `research.md` → §2 — Why：過場的觸發時機、計時器移除、特效層不接收點擊與動效狀態判斷
    - `ui/plan.md` → §4「開場標題展開」 — Why：開場動畫的長度
- [X] T008 [US1] /tdd 重構 FE-02 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/App.jsx`、`frontend/src/App.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（NFR-001、SC-004）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：重構後仍要成立的預期輸出
- [X] T009 [US1] /tdd 紅燈 FE-03 在 `frontend/e2e/entrance.spec.js` 為「開場動畫期間可以輸入暱稱」寫失敗的測試（NFR-001）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
- [X] T010 [US1] /tdd 綠燈 FE-03 讓 `frontend/src/App.css` 的開場動畫只作用在標題本身，不蓋住「暱稱」輸入欄；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（NFR-001）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：要讓它通過的預期輸出與意圖
    - `research.md` → §2 — Why：過場的觸發時機、計時器移除、特效層不接收點擊與動效狀態判斷
    - `ui/plan.md` → §3.3 O1 — Why：動畫期間可輸入暱稱
- [X] T011 [US1] /tdd 重構 FE-03 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/App.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（NFR-001）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：重構後仍要成立的預期輸出
- [X] T012 [US1] /tdd 紅燈 FE-04 在 `frontend/e2e/entrance.spec.js` 為「只輸入 2 位時只填前 2 格」寫失敗的測試（FR-004）
  - **Must Read**
    - `testplan.md` → FE-04 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已輸入暱稱的瀏覽器玩家」 — Why：前置條件的建立步驟
- [X] T013 [US1] /tdd 綠燈 FE-04 讓 `frontend/src/App.jsx` 的位數格依輸入的位數逐格填入，其餘格保持空白；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-004）
  - **Must Read**
    - `testplan.md` → FE-04 — Why：要讓它通過的預期輸出與意圖
    - `ui/plan.md` → §3.3 O3 — Why：位數格依序填入每一位
    - `research.md` → §3 — Why：CSS 動畫、位數格與閃光、大門的呈現方式
- [X] T014 [US1] /tdd 重構 FE-04 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-004）
  - **Must Read**
    - `testplan.md` → FE-04 — Why：重構後仍要成立的預期輸出
- [X] T015 [US1] /tdd 紅燈 FE-05 在 `frontend/e2e/entrance.spec.js` 為「重新整理網頁再播一次開場動畫」寫失敗的測試（FR-001）
  - **Must Read**
    - `testplan.md` → FE-05 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已輸入暱稱的瀏覽器玩家」 — Why：前置條件的建立步驟
- [X] T016 [US1] /tdd 綠燈 FE-05 確認 `frontend/src/App.jsx` 在重新整理網頁後重新播放開場動畫；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-001）
  - **Must Read**
    - `testplan.md` → FE-05 — Why：要讓它通過的預期輸出與意圖
    - `spec.md` → Edge Cases「重新整理網頁」 — Why：重新整理視為重新開啟網頁
    - `research.md` → §2 — Why：過場的觸發時機、計時器移除、特效層不接收點擊與動效狀態判斷
- [X] T017 [US1] /tdd 重構 FE-05 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-001）
  - **Must Read**
    - `testplan.md` → FE-05 — Why：重構後仍要成立的預期輸出

**Checkpoint**: `cd frontend && npm run test:e2e` 全部通過；testplan.md US1 的每個案例都有紅燈、綠燈、重構任務打勾

---

## Phase 4: User Story 2 - 配對成功時以閃光進入房間 (Priority: P2，開發順序 2)

**Goal**: 送出配對碼成功後，整個畫面閃光一次，顯示「配對，已進入對戰房間」，再進入房間；失敗或暫停動效時不閃光。

**Independent Test**: 執行 testplan.md 的 FE-06。

### Acceptance Journey（F2、F4）

- [X] T018 [US2] /tdd 紅燈 FE-06 在 `frontend/e2e/entrance.spec.js` 為「開新房與加入房間都以閃光進入」寫失敗的測試（US2-1、US2-2、US2-3、FR-005、NFR-002、SC-001）
  - **Must Read**
    - `testplan.md` → FE-06 — Why：Journey 的步驟、觀測通道與每一步的預期輸出
    - `testplan.md` → Fixture「兩位已輸入暱稱的瀏覽器玩家」 — Why：前置條件的建立步驟
    - `testplan.md` → 環境「配對碼」 — Why：每個案例使用專用的配對碼
- [X] T019 [US2] /tdd 綠燈 FE-06 依 Journey 步驟逐步推進，每一步只寫讓該步驟通過的最少實作：新增 `frontend/src/EntranceEffects.jsx`、`frontend/src/EntranceEffects.css`，顯示 `data-testid="match-splash"`（文字「配對，已進入對戰房間」）與 `data-testid="screen-flash"`；`frontend/src/App.jsx` 只在 `POST /api/matches` 成功時觸發，並先存入房間；特效層不接收點擊，計時器在 2 秒內移除；「配對中…」與「已加入」提示見 Notes 待確認 3（US2-1、US2-2、US2-3、FR-005、NFR-002、SC-001）
  - **Must Read**
    - `testplan.md` → FE-06 — Why：每一步要通過的預期輸出
    - `ui/plan.md` → §4「配對閃光過場播放中」 — Why：閃光、文字與退場的順序與長度
    - `ui/plan.md` → §5「開新房後對手才加入」 — Why：對手加入時開房玩家不播放過場
    - `research.md` → §2 — Why：過場的觸發時機、計時器移除、特效層不接收點擊與動效狀態判斷
    - `research.md` → §3 — Why：CSS 動畫、位數格與閃光、大門的呈現方式
- [X] T020 [US2] /tdd 重構 FE-06 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/EntranceEffects.jsx`、`frontend/src/EntranceEffects.css`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US2-1、US2-2、US2-3、FR-005、NFR-002、SC-001）
  - **Must Read**
    - `testplan.md` → FE-06 — Why：重構後仍要成立的預期輸出

### 前端（F2、F4）

- [X] T021 [US2] /tdd 紅燈 FE-07 在 `frontend/e2e/entrance.spec.js` 為「配對碼格式錯誤時不閃光」寫失敗的測試（FR-006、US2-4）
  - **Must Read**
    - `testplan.md` → FE-07 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已輸入暱稱的瀏覽器玩家」 — Why：前置條件的建立步驟
- [X] T022 [US2] /tdd 綠燈 FE-07 確認 `frontend/src/App.jsx` 在配對碼被拒絕時不觸發配對過場，沿用既有的「請輸入 4 位數字的配對碼」提示；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-006、US2-4）
  - **Must Read**
    - `testplan.md` → FE-07 — Why：要讓它通過的預期輸出與意圖
    - `ui/plan.md` → §5「配對碼格式錯誤」 — Why：不閃光並停在配對碼畫面
    - `research.md` → §2 — Why：過場的觸發時機、計時器移除、特效層不接收點擊與動效狀態判斷
- [X] T023 [US2] /tdd 重構 FE-07 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-006、US2-4）
  - **Must Read**
    - `testplan.md` → FE-07 — Why：重構後仍要成立的預期輸出
- [X] T024 [US2] /tdd 紅燈 FE-08 在 `frontend/e2e/entrance.spec.js` 為「暫停動效時直接進入房間」寫失敗的測試（FR-009、US2-5、SC-003）
  - **Must Read**
    - `testplan.md` → FE-08 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已輸入暱稱的瀏覽器玩家」 — Why：前置條件的建立步驟
    - `testplan.md` → 環境「配對碼」 — Why：每個案例使用專用的配對碼
- [X] T025 [US2] /tdd 綠燈 FE-08 讓 `frontend/src/App.jsx` 把「暫停動效」的狀態傳給 `frontend/src/EntranceEffects.jsx`，暫停時不渲染配對過場與閃光；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-009、US2-5、SC-003）
  - **Must Read**
    - `testplan.md` → FE-08 — Why：要讓它通過的預期輸出與意圖
    - `ui/plan.md` → §5「玩家已暫停動效」 — Why：暫停時直接顯示房間
    - `research.md` → §2 — Why：過場的觸發時機、計時器移除、特效層不接收點擊與動效狀態判斷
- [X] T026 [US2] /tdd 重構 FE-08 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/EntranceEffects.jsx`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009、US2-5、SC-003）
  - **Must Read**
    - `testplan.md` → FE-08 — Why：重構後仍要成立的預期輸出
- [X] T027 [US2] /tdd 紅燈 FE-09 在 `frontend/e2e/entrance.spec.js` 為「配對過場只閃光一次」寫失敗的測試（NFR-004）
  - **Must Read**
    - `testplan.md` → FE-09 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已輸入暱稱的瀏覽器玩家」 — Why：前置條件的建立步驟
    - `testplan.md` → 環境「配對碼」 — Why：每個案例使用專用的配對碼
- [X] T028 [US2] /tdd 綠燈 FE-09 讓 `frontend/src/EntranceEffects.jsx`、`frontend/src/EntranceEffects.css` 的每段配對過場只出現一次閃光；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（NFR-004）
  - **Must Read**
    - `testplan.md` → FE-09 — Why：要讓它通過的預期輸出與意圖
    - `spec.md` → NFR-004 — Why：閃光次數上限
    - `research.md` → §3 — Why：CSS 動畫、位數格與閃光、大門的呈現方式
- [X] T029 [US2] /tdd 重構 FE-09 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/EntranceEffects.jsx`、`frontend/src/EntranceEffects.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（NFR-004）
  - **Must Read**
    - `testplan.md` → FE-09 — Why：重構後仍要成立的預期輸出
- [X] T030 [US2] /tdd 紅燈 FE-10 在 `frontend/e2e/entrance.spec.js` 為「配對過場播放中按暫停動效立即消失」寫失敗的測試（FR-010）
  - **Must Read**
    - `testplan.md` → FE-10 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已輸入暱稱的瀏覽器玩家」 — Why：前置條件的建立步驟
    - `testplan.md` → 環境「配對碼」 — Why：每個案例使用專用的配對碼
- [X] T031 [US2] /tdd 綠燈 FE-10 讓 `frontend/src/EntranceEffects.jsx` 依目前的動效狀態決定是否渲染，播放中按「暫停動效」時配對過場立即消失；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-010）
  - **Must Read**
    - `testplan.md` → FE-10 — Why：要讓它通過的預期輸出與意圖
    - `ui/plan.md` → §4「動畫中按下暫停動效」 — Why：閃光與文字立即消失
    - `research.md` → §2 — Why：過場的觸發時機、計時器移除、特效層不接收點擊與動效狀態判斷
- [X] T032 [US2] /tdd 重構 FE-10 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/EntranceEffects.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-010）
  - **Must Read**
    - `testplan.md` → FE-10 — Why：重構後仍要成立的預期輸出

**Checkpoint**: 同 Phase 3，另外 US1 的測試全部保持通過

---

## Phase 5: User Story 3 - 開始遊戲時以大門過場進入對戰 (Priority: P3，開發順序 3)

**Goal**: 房主開始遊戲後，雙方畫面兩位玩家發亮、閃光一次、兩扇門從中間打開，再進入對戰畫面。

**Independent Test**: 執行 testplan.md 的 FE-11。

### Acceptance Journey（F3、F4）

- [X] T033 [US3] /tdd 紅燈 FE-11 在 `frontend/e2e/entrance.spec.js` 為「雙方以大門過場進入對戰」寫失敗的測試（US3-1、US3-2、FR-007、NFR-003、NFR-004、SC-002）
  - **Must Read**
    - `testplan.md` → FE-11 — Why：Journey 的步驟、觀測通道與每一步的預期輸出
    - `testplan.md` → Fixture「雙方已準備的瀏覽器玩家」 — Why：前置條件的建立步驟
    - `testplan.md` → 環境「配對碼」 — Why：每個案例使用專用的配對碼
- [X] T034 [US3] /tdd 綠燈 FE-11 依 Journey 步驟逐步推進，每一步只寫讓該步驟通過的最少實作：在 `frontend/src/EntranceEffects.jsx`、`frontend/src/EntranceEffects.css` 加入 `data-testid="start-gate"`（兩位玩家暱稱發亮、閃光一次、兩扇門向左右滑開）；`frontend/src/App.jsx` 的 `Room` 記住上一次的房間狀態，看到從準備中變成對戰中時播放，房主與對手走同一段程式；計時器在 3 秒內移除（US3-1、US3-2、FR-007、NFR-003、NFR-004、SC-002）
  - **Must Read**
    - `testplan.md` → FE-11 — Why：每一步要通過的預期輸出
    - `ui/plan.md` → §4「開始過場播放中」 — Why：發亮、閃光與大門的順序與長度
    - `research.md` → §2 — Why：過場的觸發時機、計時器移除、特效層不接收點擊與動效狀態判斷
    - `research.md` → §3 — Why：CSS 動畫、位數格與閃光、大門的呈現方式
- [X] T035 [US3] /tdd 重構 FE-11 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/EntranceEffects.jsx`、`frontend/src/EntranceEffects.css`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US3-1、US3-2、FR-007、NFR-003、NFR-004、SC-002）
  - **Must Read**
    - `testplan.md` → FE-11 — Why：重構後仍要成立的預期輸出
- [X] T036 [US3] [非 TDD] 更新 `frontend/e2e/skills.spec.js` 的 `battle`（Fixture「對戰中的瀏覽器玩家」）：T034 讓開局後在 `motion` 專案播放約 2 秒的開始過場，`battle` 看到雙方的「對戰中」後，再等雙方的 `data-testid="start-gate"` 消失才回傳；測試名稱與斷言不變，`chromium` 專案的 FE-13 不受影響（research §4）。原因：既有測試依賴被改變的行為
  - **Must Read**
    - `testplan.md` → 測試組「前端畫面測試」 — Why：調整後要執行的完整測試命令
    - `research.md` → §2 — Why：開始過場的長度與觸發時機
    - `research.md` → §4 — Why：`motion` 專案的既有技能測試會看到特效

### 前端（F3、F4）

- [X] T037 [US3] /tdd 紅燈 FE-12 在 `frontend/e2e/entrance.spec.js` 為「過場中對手離開，過場後顯示最新畫面」寫失敗的測試（FR-008、US3-3）
  - **Must Read**
    - `testplan.md` → FE-12 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「雙方已準備的瀏覽器玩家」 — Why：前置條件的建立步驟
    - `testplan.md` → 環境「配對碼」 — Why：每個案例使用專用的配對碼
- [X] T038 [US3] /tdd 綠燈 FE-12 確認 `frontend/src/App.jsx` 在開始過場期間照常更新下方畫面，過場結束後直接顯示「對手已離開」與戰果結算；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-008、US3-3）
  - **Must Read**
    - `testplan.md` → FE-12 — Why：要讓它通過的預期輸出與意圖
    - `ui/plan.md` → §4「過場後顯示最新畫面」 — Why：過場結束後顯示的畫面
    - `research.md` → §2 — Why：過場的觸發時機、計時器移除、特效層不接收點擊與動效狀態判斷
- [X] T039 [US3] /tdd 重構 FE-12 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-008、US3-3）
  - **Must Read**
    - `testplan.md` → FE-12 — Why：重構後仍要成立的預期輸出
- [X] T040 [US3] /tdd 紅燈 FE-13 在 `frontend/e2e/entrance.spec.js` 為「開始過場播放中按暫停動效立即消失」寫失敗的測試（FR-010、US3-4）
  - **Must Read**
    - `testplan.md` → FE-13 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「雙方已準備的瀏覽器玩家」 — Why：前置條件的建立步驟
    - `testplan.md` → 環境「配對碼」 — Why：每個案例使用專用的配對碼
- [X] T041 [US3] /tdd 綠燈 FE-13 確認 `frontend/src/EntranceEffects.jsx` 在播放中按「暫停動效」時，開始過場立即消失；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-010、US3-4）
  - **Must Read**
    - `testplan.md` → FE-13 — Why：要讓它通過的預期輸出與意圖
    - `ui/plan.md` → §5「動畫中按下暫停動效」 — Why：大門立即消失並顯示目的畫面
    - `research.md` → §2 — Why：過場的觸發時機、計時器移除、特效層不接收點擊與動效狀態判斷
- [X] T042 [US3] /tdd 重構 FE-13 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/EntranceEffects.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-010、US3-4）
  - **Must Read**
    - `testplan.md` → FE-13 — Why：重構後仍要成立的預期輸出
- [X] T043 [US3] /tdd 紅燈 FE-14 在 `frontend/e2e/entrance.spec.js` 為「減少動態時三段動畫都不播放」寫失敗的測試（FR-009、SC-003）
  - **Must Read**
    - `testplan.md` → FE-14 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → 環境「配對碼」 — Why：每個案例使用專用的配對碼
    - `testplan.md` → 環境「動效」 — Why：本案例使用減少動態的瀏覽器
- [X] T044 [US3] /tdd 綠燈 FE-14 讓 `frontend/src/App.jsx` 與 `frontend/src/EntranceEffects.jsx` 在作業系統設定減少動態時，不渲染開場動畫、配對過場、開始過場與閃光；「暫停動效」按鈕維持既有的隱藏做法，見 Notes 待確認 2；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-009、SC-003）
  - **Must Read**
    - `testplan.md` → FE-14 — Why：要讓它通過的預期輸出與意圖
    - `ui/plan.md` → §5「系統設定減少動態」 — Why：三段動畫都不播放
    - `research.md` → §2 — Why：過場的觸發時機、計時器移除、特效層不接收點擊與動效狀態判斷
- [X] T045 [US3] /tdd 重構 FE-14 整理 `frontend/e2e/entrance.spec.js`、`frontend/src/App.jsx`、`frontend/src/EntranceEffects.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009、SC-003）
  - **Must Read**
    - `testplan.md` → FE-14 — Why：重構後仍要成立的預期輸出

**Checkpoint**: 同 Phase 3，另外 US1、US2 的測試全部保持通過

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T046 [P] [非 TDD] 請使用者看畫面，確認開場標題、配對閃光與大門過場有「大氣」「咻」「Bling」的效果（FR-001、FR-005、FR-007）。原因：動畫外觀要由人判斷，testplan.md 不納入自動測試
  - **Must Read**
    - `spec.md` → FR-001、FR-005、FR-007 — Why：三段動畫要呈現的效果
    - `ui/plan.md` → §2 — Why：視覺風格與封面應有的大氣感
- [X] T047 [非 TDD] 執行 `cd backend && uv run pytest`、`cd frontend && npm run test:e2e`、`npm run lint` 與 `npm run build`，確認全部通過，並記錄既有測試的通過率（NFR-001～NFR-004、SC-001～SC-004）。原因：回歸驗證
  - **Must Read**
    - `testplan.md` → 測試組「前端畫面測試」 — Why：完整的前端測試命令
    - `spec.md` → SC-001、SC-002、SC-003、SC-004 — Why：自動測試要支持的成功標準
    - `research.md` → §4 — Why：以 oxlint 檢查程式碼

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3～5)**: 依 testplan.md「開發順序」循序進行：US1 → US2 → US3。三個故事彼此不依賴，依優先序排列；US2、US3 都修改 `App.jsx` 與 `EntranceEffects.jsx`，所以不平行
- **Polish (Final Phase)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1，開發順序 1)**: Can start after Foundational (Phase 2) - 只用既有的暱稱與配對功能
- **User Story 2 (P2，開發順序 2)**: 不依賴 US1；建立 `EntranceEffects.jsx` 與 `EntranceEffects.css`
- **User Story 3 (P3，開發順序 3)**: 不依賴 US1、US2 的行為；擴充 US2 建立的 `EntranceEffects.jsx`

### Within Each User Story

- 同一個案例：紅燈 → 綠燈 → 重構，一定循序
- 下一個案例的紅燈，在上一個案例的重構完成後才開始
- 案例順序依 testplan.md：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證

### Parallel Opportunities

- Polish：人工確認外觀的任務可以和回歸驗證平行
- User Story Phase 內的 TDD 任務不平行：每個綠燈任務都要執行全部測試，且多數任務修改同一個檔案

---

## Implementation Strategy

### MVP First (開發順序 1 的 User Story)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1（開發順序 1）
4. **STOP and VALIDATE**: 執行 testplan.md 的 FE-01，確認開場標題、位數格與回到封面不重播
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP：大氣的封面)
3. Add User Story 2 → Test independently → Deploy/Demo（配對成功時的閃光進場）
4. Add User Story 3 → Test independently → Deploy/Demo（開始遊戲的大門過場）
5. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- 新增或修改的檔案都依 plan.md 的 Source Code；另外會修改既有的 `frontend/e2e/skills.spec.js`（T036，既有測試更新）
- 畫面識別名稱 `intro-effect`、`match-splash`、`screen-flash`、`start-gate`、`code-digit` 是 testplan.md 的提案，上游文件沒有定義
- 待確認 1：`ui/plan.md` §5「暱稱空白」的提示寫「請輸入暱稱」，既有畫面是「請輸入 1 到 12 個字的暱稱」；spec Out of Scope 規定沿用現有規則。影響 T004；暫行做法：沿用既有提示
- 待確認 2：`ui/plan.md` §5「系統設定減少動態」寫「『暫停動效』按鈕仍可按」，既有畫面在減少動態時隱藏這個按鈕。影響 T044；暫行做法：維持既有的隱藏做法
- 待確認 3：`ui/plan.md` §4「配對中」的「配對中…」按鈕，以及 §5「開新房後對手才加入」的「小華 已加入」提示，spec.md 沒有對應的需求，testplan.md 也沒有案例。影響 T019；暫行做法：不實作這兩項

---

## Phase 7: Convergence

**Purpose**: 處理 `convergence.md` 第 2 輪的附加任務（G13、G14、G15、G16、G17、G18、G19、G20、G21）

- [X] T048 [非 TDD] 讓「暫停動效」真正結束正在播放的特效：在 `frontend/src/EntranceEffects.jsx` 的 `usePlaying`，以及 `frontend/src/App.jsx` 的 `useIntro`，於 `motion` 變成 false 時把目前這一次的開場、配對閃光或開始過場記為已結束；暫停狀態下發生的配對或開局也直接記為已結束；之後按「播放動效」時，`intro-effect`、`match-splash`、`start-gate` 都不再出現，閃光不重播（FR-010、FR-009、NFR-004、G13）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G13 — Why：剩餘工作是暫停後再播放不重播特效，證據指出程式位置在 `EntranceEffects.jsx` 的 `usePlaying`、`:28`、`:60` 與 `App.jsx` 的 `useIntro`
    - `spec.md` → FR-010、FR-009、NFR-004 — Why：播放中暫停要立即結束、暫停時不播放、閃光次數上限
    - `research.md` → §2 — Why：特效依目前的動效狀態決定是否渲染，計時器移除特效
  - **Optional**
    - `ui/plan.md` → §4「動畫中按下暫停動效」 — Why：確認暫停後要直接顯示的目的畫面時
- [X] T049 [非 TDD] 在 `frontend/e2e/entrance.spec.js` 新增測試「播放中暫停再恢復，過場不重播」：配對閃光播放中按「暫停動效」、300 毫秒內再按「播放動效」，之後 2 秒內 `match-splash` 與 `screen-flash` 的數量都維持 0；開始過場同樣驗證 `start-gate`；沿用檔內的 `watchEffects`、`goneAfter` 與 `motion` 專案（FR-010、NFR-004、G13）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G13 — Why：剩餘工作要求加測試：播放中暫停再立即恢復，特效數維持 0
    - `testplan.md` → FE-10 — Why：配對過場中按暫停動效的前置條件、觀測通道與量測方式
    - `testplan.md` → FE-13 — Why：開始過場中按暫停動效的前置條件與 Fixture
- [X] T050 [非 TDD] 調整 `frontend/src/App.css` 的開場動畫，讓 `intro-streak`、`intro-expand` 與 `intro-spread`（含延遲）都在 1.2 秒內結束，例如縮短 `intro-spread` 的長度或延遲；`frontend/src/App.jsx` 的 `INTRO_MS` 維持 1200（FR-001、G14）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G14 — Why：剩餘工作是開場動畫在 1.2 秒內結束，證據指出 `App.css` 的 `intro-spread` 到 1.3 秒才結束
    - `research.md` → §2 — Why：標題動畫預定 1.2 秒，由計時器移除
    - `ui/plan.md` → §4「開場標題展開」 — Why：開場約 1.2 秒，結束後標題保持顯示
- [X] T051 [非 TDD] 把 `frontend/src/App.css` 的 `intro-spread`（`letter-spacing`）改成以 `transform` 表現展開，`intro-expand` 的 `filter: blur` 與 `frontend/src/EntranceEffects.css` 的 `splash-in`（`filter: blur`）、`gate-bling`（`filter: brightness`）改用 `opacity` 與 `transform` 表現；保留「咻」與「Bling」的效果，動畫長度不變（NFR-001、G15）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G15 — Why：剩餘工作是動畫只改變 `transform`、`opacity` 與 `clip-path`，證據指出 `App.css` 與 `EntranceEffects.css` 中改變 `letter-spacing`、`filter` 的關鍵影格
    - `research.md` → §3 — Why：只改變 `transform`、`opacity` 與 `clip-path` 的決定與不重新排版的理由
  - **Optional**
    - `ui/plan.md` → §2 — Why：調整後要確認的視覺風格與光暈時
- [X] T052 [非 TDD] 請使用者看畫面，確認 T051 調整後的開場標題、配對文字與玩家發亮仍有「咻」「Bling」的效果（FR-001、FR-007、G15）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G15 — Why：剩餘工作要求改完後請使用者再看一次畫面（同 T046）
    - `spec.md` → FR-001、FR-007 — Why：開場與開始過場要呈現的效果
- [X] T053 [非 TDD] 在 `frontend/src/App.jsx` 的 `NicknameForm` 與 `CodeForm`，送出失敗時為暱稱欄與配對碼欄設 `aria-invalid="true"`，並為 `code-slots` 加上錯誤狀態；在 `frontend/src/App.css` 讓錯誤狀態的 `.code-digit` 與暱稱欄顯示紅框；輸入改變後移除錯誤狀態（FR-006、FR-004、G16）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G16 — Why：剩餘工作是錯誤時的紅框，證據指出 `App.jsx` 的暱稱欄、配對碼欄與位數格沒有錯誤狀態
    - `ui/plan.md` → §4「欄位驗證錯誤」 — Why：4 個位數格與輸入欄紅框的呈現
    - `ui/plan.md` → §5「暱稱空白」「配對碼格式錯誤」 — Why：兩個欄位的紅框與錯誤提示的位置
- [X] T054 [非 TDD] 在 `frontend/src/App.jsx` 的 `CodeForm`，送出配對碼後到回應前，把「配對」按鈕改為「配對中…」並停用按鈕與配對碼欄位，回應成功或失敗後恢復（FR-005、G17）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G17 — Why：剩餘工作是配對中狀態，證據指出 `CodeForm` 的 `submit` 與固定的「配對」按鈕
    - `ui/plan.md` → §4「配對中」 — Why：按鈕文字、停用的按鈕與欄位
- [X] T055 [非 TDD] 依 research §2 把開始過場的狀態比對移到 `frontend/src/App.jsx` 的 `Room`：以 `useRef` 記住上一次的 `room.status`，看到從 `preparing` 變成 `playing` 時觸發 `frontend/src/EntranceEffects.jsx` 的 `StartGate`；行為不變，`entrance.spec.js` 的 FE-11～FE-13 保持通過（FR-007、G18）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G18 — Why：剩餘工作是由 `Room` 以 `useRef` 比對狀態，證據指出 `StartGate` 目前以 `useState` 在 render 中比對
    - `research.md` → §2 — Why：開始過場的觸發時機與由 `Room` 記住上一次狀態的做法
    - `testplan.md` → FE-11 — Why：調整後雙方仍要播放開始過場的預期輸出
- [X] T056 [非 TDD] 在 `frontend/src/App.jsx` 的 `Room`，開房玩家從輪詢看到同一間房的玩家由 1 位變成 2 位時，在玩家清單下方顯示「<對手暱稱> 已加入」，3 秒後移除；不觸發配對閃光；加入的玩家與被系統移到另一間房的玩家不顯示；`Preparing` 原本的提示「請等對手準備好再開始」「等待房主開始」照常顯示（FR-005、G19）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G19 — Why：剩餘工作是對手加入提示，證據指出房間畫面只更新玩家清單
    - `ui/plan.md` → §4「對手已加入」 — Why：提示文字、位置與 3 秒後消失
    - `ui/plan.md` → §5「開新房後對手才加入」 — Why：開房玩家不閃光、不播放過場
    - `spec.md` → FR-005 — Why：配對閃光只在送出配對碼成功時播放
  - **Optional**
    - `research.md` → §2 — Why：確認輪詢造成的變化不觸發配對閃光時
- [X] T057 [非 TDD] 在 `frontend/src/App.jsx` 的 `NicknameForm` 與 `frontend/src/App.css`，把暱稱欄改成大字暱稱欄：高 72px、字級約 1.8rem、文字置中、青色光暈與 HUD 角框，聚焦時邊框轉洋紅，「進入平臺」按鈕與欄位同寬；保留「暱稱」標籤，現有測試的 `getByLabel('暱稱')` 不受影響（FR-004、G20）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G20 — Why：剩餘工作是大字暱稱欄，證據指出 `NicknameForm` 仍是一般欄位
    - `ui/plan.md` → §2 — Why：大字暱稱欄的尺寸、字級、光暈、角框與聚焦樣式
    - `ui/plan.md` → §4「輸入暱稱」 — Why：暱稱畫面的呈現
  - **Optional**
    - `ui/index.html` → `.nick-field` — Why：需要對照大字暱稱欄的樣式時
- [X] T058 [非 TDD] 請使用者看畫面，確認 T057 的大字暱稱欄和配對碼畫面一樣有大氣的封面風格（FR-004、G20）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G20 — Why：剩餘工作要求改完後請使用者再看一次畫面
    - `spec.md` → FR-004 — Why：封面依序提供暱稱與配對碼兩個步驟
- [X] T059 [非 TDD] 在 `frontend/src/App.jsx` 的 `NicknameForm`，暱稱欄沒有輸入任何文字就按「進入平臺」時，不送出請求，顯示「請輸入暱稱」；其他暱稱錯誤沿用後端的提示，暱稱 1～12 字的規則不變（FR-004、G21）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G21 — Why：剩餘工作是暱稱空白的提示文字，證據指出 `NicknameForm` 顯示後端的「請輸入 1 到 12 個字的暱稱」
    - `ui/plan.md` → §5「暱稱空白」 — Why：提示文字與停留的畫面
- [X] T060 [非 TDD] 更新 `frontend/e2e/input-rules.spec.js` 的「沒有輸入暱稱時提示暱稱長度」測試：T059 讓暱稱空白時顯示「請輸入暱稱」，把 `getByRole('alert')` 的預期文字由「請輸入 1 到 12 個字的暱稱」改為「請輸入暱稱」，其餘斷言不變（FR-004、G21）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G21 — Why：暱稱空白的提示文字改變，既有測試依賴舊文字
    - `ui/plan.md` → §5「暱稱空白」 — Why：新的提示文字

**Checkpoint**: convergence.md 第 2 輪的附加任務完成，可以再執行 converge

---

## Phase 8: Convergence

**Purpose**: 處理 `convergence.md` 第 4 輪的附加任務（G22）

- [X] T061 [非 TDD] 在 `frontend/src/EntranceEffects.css` 為 `.match-splash` 加上蓋住房間的深色底 `rgb(3 5 12 / 0.72)`（同雛形的 `.fx-pair`），閃光與「配對，已進入對戰房間」期間看不到下方的房間，文字「咻」地退場時深色底一起淡出，再露出房間；特效層仍 `pointer-events: none`，房間仍在特效層下方先就緒，配對過場長度 1.6 秒不變；減少動態時不套用（FR-005、NFR-002、G22）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G22 — Why：剩餘工作是閃光期間蓋住房間、退場時才露出，證據指出 `EntranceEffects.css` 的 `.match-splash` 沒有底色
    - `spec.md` → FR-005 — Why：閃光並顯示文字後，再以「咻」的過場進入房間畫面
    - `ui/plan.md` → §4「配對閃光過場播放中」 — Why：閃光、文字與約 1.6 秒後退場進入房間的順序
    - `research.md` → §2 — Why：房間在特效層下方先就緒、特效層不接收點擊、計時器 1.6 秒移除
  - **Optional**
    - `ui/index.html` → `.fx-pair` — Why：需要對照深色底的顏色與淡出方式時
- [X] T062 [非 TDD] 請使用者看畫面，確認 T061 之後送出配對碼時，閃光與「配對，已進入對戰房間」期間看不到房間，「咻」地退場後才進入房間，仍有大氣的效果（FR-005、G22）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G22 — Why：剩餘工作要求改完後請使用者再看一次畫面
    - `spec.md` → FR-005 — Why：配對成功後的閃光與進房順序

**Checkpoint**: convergence.md 第 4 輪的附加任務完成，可以再執行 converge
