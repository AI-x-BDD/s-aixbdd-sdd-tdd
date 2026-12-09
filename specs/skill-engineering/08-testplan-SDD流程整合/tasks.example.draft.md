---

description: "Task list for 全線上 PVP 1A2B 猜數字對戰平臺 implementation"
---

<!-- 草稿：Artifact Example 提案，給使用者修改。標成「審閱 X」的註解是需要你確認的設計點，定稿時刪除。 -->
<!-- 草稿：本範例對應同目錄的 testplan.example.draft.md。標「略」的地方，正式範例會寫完整。 -->

# Tasks: 全線上 PVP 1A2B 猜數字對戰平臺 (Online PVP 1A2B)

**Input**: Design documents from `/specs/001-online-pvp-1a2b/`（依下方 Reference Loading Contract 按任務載入）

**Tests**: 依 `testplan.md` 開發。User Story Phase 中，testplan.md 的每個 TDD Slice 與 Acceptance Journey 拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例、環境設定與文件標成 `[非 TDD]`，並寫出原因。

<!-- 審閱 H：User Story Phase 依 testplan.md「開發順序」排列，不依 spec 優先序（決定 5-1）。 -->

**Organization**: User Story Phase 依 testplan.md「開發順序」排列（US2 → US3 → US1）。每個 Phase 內依 testplan.md 的案例順序分組：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證；組標題列出介面編號。每個任務下方以 Must Read／Optional 列出執行時要讀的文件部位。

## Reference Loading Contract

執行本檔的任務時，依下列規則載入 `/specs/001-online-pvp-1a2b/` 的文件：

1. 開工前只讀本檔，不預先讀 spec package 的其他文件。
2. 每個任務下方列出它的參考，分兩級：
   - **Must Read**：開始這個任務前一定要讀完的部位。
   - **Optional**：只在遇到該項 Why 描述的情況時才讀。
3. 每項參考寫成 `` `檔案` → 部位 — Why：理由 ``。Why 說明這個部位決定任務的哪一部分，讀的時候以它為重點。
4. 只讀列出的部位，不讀整份文件。部位以文件內可搜尋的識別字定位：
   - `testplan.md`：案例編號（例如 `BE-04`）、Fixture 名稱、「測試組」表的測試組名稱、「Seams」表的 seam <!-- 審閱 I：新增 testplan.md 的定位方式。 -->
   - `contracts/openapi.yaml`：operationId，或 `components` 底下的 schema、response 名稱
   - `data/data-model.dbml`：`Table`、`Enum`、`Ref`，以及單一欄位的 `table.column`
   - `spec.md`：US 情境、FR／NFR／SC 編號、Edge Cases 項目
   - `research.md`、`ui/plan.md`：章節編號（§），以及表格中的畫面、狀態或操作編號
   - `techstack.md`、`plan.md`：章節標題
5. 部位內有 `$ref` 或引用其他部位時，順著讀到被引用的部位。
6. Must Read 與任務描述矛盾時，停下來回報，不自行決定。
7. 讀完 Must Read 與 Optional 仍缺資訊時，回報缺少什麼，不為了補資訊讀完整份文件。

## Format: `[ID] [P?] [Story] 步驟 Description`

<!-- 審閱 J：新增「步驟」標籤。implement 依這個標籤決定是否呼叫 tdd，以及告訴 tdd 做哪一步。 -->

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- **步驟**：每個任務恰好一個：
  - `/tdd 紅燈 <案例編號>`：只寫這個案例的測試，執行後確認失敗原因是行為尚不存在。不寫實作，只允許加入沒有行為的空殼。
  - `/tdd 綠燈 <案例編號>`：只寫讓這個案例通過的最少實作，全部測試通過。TDD Slice 在本步驟做意圖驗證；Acceptance Journey 在本步驟逐步推進。
  - `/tdd 重構 <案例編號>`：整理本案例紅燈與綠燈修改的程式與測試，不改變行為，全部測試保持通過。沒有東西要整理時，寫明「沒有修改」並打勾。
  - `[非 TDD]`：不呼叫 `tdd`。描述最後寫「原因：…」。
- 同一個案例的紅燈、綠燈、重構任務一定相鄰，依序執行，不標 [P]。
- 綠燈任務寫出要修改的實作檔。第一次需要共用程式（連線池、錯誤回應格式）的綠燈任務，在描述中寫出要一併建立的共用檔。

## Path Conventions

- **Web app**: `backend/src/pvp1a2b_backend/`、`frontend/src/`（依 plan.md 的 Structure Decision）
- 測試：`backend/tests/`、`frontend/tests/e2e/`、`frontend/tests/nfr/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 [非 TDD] 依 plan.md 的 Source Code 建立 `backend/` 與 `frontend/` 目錄結構（含 `backend/tests/`、`frontend/tests/e2e/`、`frontend/tests/nfr/`）。原因：目錄結構不是行為，沒有測試可以先失敗
  - **Must Read**
    - `plan.md` → Source Code (repository root) — Why：前後端的目錄與檔案配置
- [ ] T002 [非 TDD] 在 `backend/pyproject.toml` 初始化後端專案：相依 FastAPI、uvicorn、MySQL 驅動；開發相依 pytest、httpx。原因：安裝套件不是行為
  - **Must Read**
    - `techstack.md` → 技術堆疊總覽 — Why：後端各套件採用的版本
- [ ] T003 [P] [非 TDD] 在 `frontend/package.json` 初始化前端專案，加入 Playwright，並建立 `test:e2e`、`test:nfr` 兩個 script。原因：安裝套件不是行為
  - **Must Read**
    - `techstack.md` → 技術堆疊總覽 — Why：前端各套件採用的版本
    - `testplan.md` → 測試組「前端畫面測試」、「NFR 量測」 — Why：兩個測試命令
- [ ] T004 [P] [非 TDD] 在 `docker-compose.yml` 建立 MySQL 8.4 容器（host port 3307），並建立 `pvp1a2b_test`、`pvp1a2b_e2e` 兩個資料庫。原因：測試環境設定，本身不是被測行為
  - **Must Read**
    - `testplan.md` → 環境「資料庫」 — Why：容器版本、port 與兩個資料庫名稱

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 只放測試環境。連線池、錯誤回應格式等共用程式不在這裡預先寫，由第一個需要它的綠燈任務建立。

<!-- 審閱 K：Foundational 只剩環境類任務（決定 2-1）。 -->

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T005 [非 TDD] 在 `backend/tests/conftest.py` 建立每個案例前清空 `pvp1a2b_test` 所有資料表的 fixture。原因：測試基礎設施，本身不是被測行為
  - **Must Read**
    - `testplan.md` → 環境「資料庫」 — Why：每個案例前清空的範圍
- [ ] T006 [非 TDD] 執行 `docker compose up -d --wait` 與 `cd backend && uv run pytest`，確認資料庫可連線、pytest 可以執行（0 個測試）。原因：環境驗證
  - **Must Read**
    - `testplan.md` → 測試組「後端測試」 — Why：測試命令

**Checkpoint**: 測試環境就緒，可以開始第一個紅燈任務

---

## Phase 3: User Story 2 - 用配對碼和朋友進入同一間房間 (Priority: P2，開發順序 1) 🎯 MVP

<!-- 審閱 L：Phase 標題保留 spec 優先序，另外寫出開發順序。🎯 MVP 標在開發順序 1 的故事。 -->

**Goal**: 玩家輸入暱稱與配對碼後，和朋友進入同一間房間，看到對方的暱稱。

**Independent Test**: 執行 testplan.md 的 FE-01。

### 資料庫（D1）

- [ ] T007 [US2] /tdd 紅燈 BE-01：在 `backend/tests/test_room_store.py` 為「房間存入後能完整讀回」寫失敗的測試
  - **Must Read**
    - `testplan.md` → BE-01 — Why：前置條件、輸入、觀測通道與預期輸出
    - `testplan.md` → Fixture「Repository 中的小明」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：測試命令
- [ ] T008 [US2] /tdd 綠燈 BE-01：在 `backend/src/pvp1a2b_backend/persistence/room_store.py` 實作 `RoomStore.transaction()` 的 `add`、`get`；本任務第一次需要資料庫連線，一併建立 `persistence/db.py` 的連線設定，以及 `players`、`rooms` 資料表
  - **Must Read**
    - `testplan.md` → BE-01 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `data/data-model.dbml` → `Table players`、`Table rooms` — Why：欄位、型別與約束
    - `research.md` → §3 — Why：資料庫存取方式
- [ ] T009 [US2] /tdd 重構 BE-01：整理 `room_store.py`、`db.py` 與 `test_room_store.py`，全部測試保持通過
  - **Must Read**
    - `testplan.md` → BE-01 — Why：重構後的測試仍要檢查同一個意圖
- （BE-02、BE-03 同樣拆成紅燈、綠燈、重構三個任務，略：T010～T015）

### 後端（B1、B2、B3）

- [ ] T016 [US2] /tdd 紅燈 BE-04：在 `backend/tests/test_players_api.py` 為「輸入暱稱進入平臺」寫失敗的測試；本任務第一次需要 API server，一併在 `conftest.py` 建立啟動 uvicorn 的 fixture
  - **Must Read**
    - `testplan.md` → BE-04 — Why：前置條件、輸入、觀測通道與預期輸出
    - `testplan.md` → 環境「先手」 — Why：測試 server 的啟動設定
- [ ] T017 [US2] /tdd 綠燈 BE-04：在 `api/routes.py` 實作 `POST /api/players`，在 `services/player_service.py` 與 `persistence/player_store.py` 建立玩家並發 token
  - **Must Read**
    - `testplan.md` → BE-04 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `contracts/openapi.yaml` → `createPlayer` — Why：請求、回應與狀態碼
    - `data/data-model.dbml` → `players.token` — Why：token 的約束
- [ ] T018 [US2] /tdd 重構 BE-04：整理 `routes.py`、`player_service.py`、`player_store.py` 與測試，全部測試保持通過
  - **Must Read**
    - `testplan.md` → BE-04 — Why：重構後的測試仍要檢查同一個意圖
- [ ] T019 [US2] /tdd 紅燈 BE-05：在 `backend/tests/test_players_api.py` 為「空暱稱被拒絕，錯誤訊息說明正確輸入方式」寫失敗的測試
  - **Must Read**
    - `testplan.md` → BE-05 — Why：前置條件、輸入、觀測通道與預期輸出
- [ ] T020 [US2] /tdd 綠燈 BE-05：在 `services/player_service.py` 加入暱稱長度檢查；本任務第一次需要錯誤回應，一併建立 `api/errors.py` 的錯誤回應格式（NFR-002）
  - **Must Read**
    - `testplan.md` → BE-05 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `contracts/openapi.yaml` → `createPlayer` 的 `422`、`components.schemas.Error` — Why：錯誤回應格式與訊息
    - `spec.md` → NFR-002 — Why：錯誤訊息要說明正確的輸入方式
- [ ] T021 [US2] /tdd 重構 BE-05：整理 `player_service.py`、`errors.py` 與測試，全部測試保持通過
  - **Must Read**
    - `testplan.md` → BE-05 — Why：重構後的測試仍要檢查同一個意圖
- （BE-06～BE-14 同樣拆成紅燈、綠燈、重構三個任務，略：T022～T048）

### Acceptance Journey（F1）

- [ ] T049 [US2] /tdd 紅燈 FE-01：在 `frontend/tests/e2e/us2-matching.spec.ts` 為「兩位玩家用同一組配對碼進入同一間房」寫失敗的測試
  - **Must Read**
    - `testplan.md` → FE-01 — Why：每個步驟的輸入與預期輸出
    - `testplan.md` → Fixture「未進入平臺的瀏覽器」、「不重複配對碼」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：測試命令
- [ ] T050 [US2] /tdd 綠燈 FE-01：在 `frontend/src/App.jsx` 實作 `NicknameForm`、`CodeForm` 與等待畫面，依 Journey 步驟逐步推進
  - **Must Read**
    - `testplan.md` → FE-01 — Why：每個步驟的預期輸出
    - `ui/plan.md` → §4 `index.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `createPlayer`、`createMatch`、`getRoom` — Why：畫面呼叫的 API
  - **Optional**
    - `ui/index.html` → 雛形狀態「等待對手加入」 — Why：需要對照畫面配置時
- [ ] T051 [US2] /tdd 重構 FE-01：整理 `App.jsx` 與 `us2-matching.spec.ts`，全部測試保持通過
  - **Must Read**
    - `testplan.md` → FE-01 — Why：重構後的測試仍要檢查同一個意圖

### 前端（F1）

- （FE-02、FE-03 同樣拆成紅燈、綠燈、重構三個任務，略：T052～T057）

**Checkpoint**: `cd backend && uv run pytest` 與 `cd frontend && npm run test:e2e` 全部通過；testplan.md US2 的每個案例都有紅燈、綠燈、重構任務打勾

---

## Phase 4: User Story 3 - 雙方設定秘密答案並由房主開局 (Priority: P3，開發順序 2)

**Goal**: 兩位玩家各自設定答案並準備，房主在雙方都準備後開始遊戲。

**Independent Test**: 執行 testplan.md 的 FE-04。

- （BE-15～BE-25、FE-04、FE-05～FE-07 依 Phase 3 的格式分組並拆成三個任務，略：T058～T102）

**Checkpoint**: 同 Phase 3，另外 US2 的測試全部保持通過

---

## Phase 5: User Story 1 - 與對手輪流猜數字進行 1A2B 對戰 (Priority: P1，開發順序 3)

**Goal**: 兩位玩家輪流猜測對方的答案，猜到 4A 時遊戲結束並公開雙方答案。

**Independent Test**: 執行 testplan.md 的 FE-08。

- （BE-26～BE-45、FE-08、FE-09～FE-12 依 Phase 3 的格式分組並拆成三個任務，略：T103～T177）

### NFR 驗證（F3、B3）

<!-- 審閱 M：NFR 驗證案例放在相關 User Story 的最後，標成 [非 TDD]。跨多個故事的 NFR 驗證放在 Polish。 -->

- [ ] T178 [US1] [非 TDD] NV-01：在 `frontend/tests/nfr/guess-sync.spec.ts` 寫量測腳本，執行 `cd frontend && npm run test:nfr`，確認 100 次猜測中至少 95 次在 1 秒內同步。原因：要統計 100 次的比例，不是一次 red → green
  - **Must Read**
    - `testplan.md` → NV-01 — Why：量測步驟、觀測通道與通過門檻
    - `testplan.md` → Fixture「已開局的瀏覽器玩家」 — Why：前置條件的建立方式
  - **Optional**
    - `spec.md` → NFR-001、SC-004 — Why：量測結果未達門檻、要確認需求原文時

**Checkpoint**: 同 Phase 3，另外 US2、US3 的測試全部保持通過，NV-01 達到通過門檻

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T179 [P] [非 TDD] 在 `specs/001-online-pvp-1a2b/quickstart.md` 寫下本機啟動步驟與三個 User Story 的手動驗證方式。原因：文件
  - **Must Read**
    - `spec.md` → US1、US2、US3 的 Independent Test — Why：手動驗證的步驟
- [ ] T180 [非 TDD] 執行 `cd backend && uv run pytest`、`cd frontend && npm run test:e2e` 與 `npm run test:nfr`，確認全部通過。原因：回歸驗證
  - **Must Read**
    - `testplan.md` → 「測試組」表 — Why：三個測試命令

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3～5)**: 依 testplan.md「開發順序」循序進行：US2 → US3 → US1。後面故事的 Fixture 使用前面故事的 API
- **Polish (Final Phase)**: Depends on all user stories being complete

### Within Each User Story

- 同一個案例：紅燈 → 綠燈 → 重構，一定循序
- 下一個案例的紅燈，在上一個案例的重構完成後才開始
- 案例順序依 testplan.md 的編號：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證

### Parallel Opportunities

- Setup：T003、T004 可平行
- User Story Phase 內的 TDD 任務不平行：每個綠燈任務都要執行全部測試

---

## Notes

- [Story] label maps task to specific user story for traceability
- 每個 `/tdd` 任務完成後 commit 一次（紅燈、綠燈、重構各自一個 commit）
- 任務總數：TDD 案例 57 個 × 3 = 171 個任務（T007～T177），加上 `[非 TDD]` 任務 9 個 <!-- 審閱 N：數量提醒。 -->
