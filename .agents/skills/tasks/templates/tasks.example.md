---

description: "Task list for 全線上 PVP 1A2B 猜數字對戰平臺 implementation"
---

# Tasks: 全線上 PVP 1A2B 猜數字對戰平臺 (Online PVP 1A2B)

**Input**: Design documents from `/specs/001-online-pvp-1a2b/`（依下方 Reference Loading Contract 按任務載入）

**Tests**: 依 `testplan.md` 開發。User Story Phase 中，testplan.md 的每個 TDD Slice 與 Acceptance Journey 拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例、環境設定與文件標成 `[非 TDD]`，並寫出原因。本專案沒有既有的自動化測試，不需要更新既有測試的任務。

**Organization**: User Story Phase 依 testplan.md「開發順序」排列（US2 → US3 → US1）。每個 Phase 內依 testplan.md 的案例順序分組：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證；組標題列出介面編號。每個任務下方以 Must Read／Optional 列出執行時要讀的文件部位。

## Reference Loading Contract

執行本檔的任務時，依下列規則載入 `/specs/001-online-pvp-1a2b/` 的文件：

1. 開工前只讀本檔，不預先讀 spec package 的其他文件。
2. 每個任務下方列出它的參考，分兩級：
   - **Must Read**：開始這個任務前一定要讀完的部位。
   - **Optional**：只在遇到該項 Why 描述的情況時才讀。
3. 每項參考寫成 `` `檔案` → 部位 — Why：理由 ``。Why 說明這個部位決定任務的哪一部分，讀的時候以它為重點。
4. 只讀列出的部位，不讀整份文件。部位以文件內可搜尋的識別字定位：
   - `testplan.md`：案例編號（例如 `BE-04`）、Fixture 名稱、「測試組」表的測試組名稱、「環境」段的項目名稱
   - `contracts/openapi.yaml`：operationId，或 `components` 底下的 schema、response 名稱
   - `data/data-model.dbml`：`Table`、`Enum`、`Ref`，以及單一欄位的 `table.column`
   - `spec.md`：US 情境、FR／NFR／SC 編號、Edge Cases 項目
   - `research.md`、`ui/plan.md`：章節編號（§），以及表格中的畫面、狀態或操作編號
   - `techstack.md`、`plan.md`：章節標題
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
    - `testplan.md` → 測試組「後端測試」 — Why：後端的測試命令
- [ ] T003 [P] [非 TDD] 在 `frontend/package.json` 初始化前端專案，加入 Playwright，並建立 `test:e2e`、`test:nfr` 兩個 script。原因：安裝套件不是行為
  - **Must Read**
    - `techstack.md` → 技術堆疊總覽 — Why：前端各套件採用的版本
    - `testplan.md` → 測試組「前端畫面測試」、環境「NFR 量測」 — Why：兩個測試命令
- [ ] T004 [P] [非 TDD] 在 `docker-compose.yml` 建立 MySQL 8.4 容器（host port 3307），並建立 `pvp1a2b_test`、`pvp1a2b_e2e` 兩個資料庫。原因：測試環境設定，本身不是被測行為
  - **Must Read**
    - `testplan.md` → 環境「資料庫」 — Why：容器版本、port 與兩個資料庫名稱

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 只放測試與執行環境。連線池、錯誤回應格式等共用程式不在這裡預先寫，由第一個需要它的綠燈任務建立。

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T005 [非 TDD] 在 `backend/tests/conftest.py` 建立每個案例前清空 `pvp1a2b_test` 所有資料表的 fixture。原因：測試基礎設施，本身不是被測行為
  - **Must Read**
    - `testplan.md` → 環境「資料庫」 — Why：每個案例前清空的範圍
- [ ] T006 [非 TDD] 在 `frontend/tests/e2e/global-setup.ts` 建立每次執行前清空 `pvp1a2b_e2e` 所有資料表的設定。原因：測試基礎設施，本身不是被測行為
  - **Must Read**
    - `testplan.md` → 環境「資料庫」 — Why：前端畫面測試清空的資料庫與時機
- [ ] T007 [非 TDD] 執行 `docker compose up -d --wait` 與 `cd backend && uv run pytest`，確認資料庫可連線、pytest 可以執行（0 個測試）。原因：環境驗證
  - **Must Read**
    - `testplan.md` → 測試組「後端測試」 — Why：測試命令

**Checkpoint**: 測試環境就緒，可以開始第一個紅燈任務

---

## Phase 3: User Story 2 - 用配對碼和朋友進入同一間房間 (Priority: P2，開發順序 1) 🎯 MVP

**Goal**: 玩家輸入暱稱與配對碼後，和朋友進入同一間房間，看到對方的暱稱。

**Independent Test**: 執行 testplan.md 的 FE-01。

### 資料庫（D1）

- [ ] T008 [US2] /tdd 紅燈 BE-01：在 `backend/tests/test_room_store.py` 為「房間存入後能完整讀回」寫失敗的測試（FR-009）
  - **Must Read**
    - `testplan.md` → BE-01 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「Repository 中的小明」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T009 [US2] /tdd 綠燈 BE-01：在 `backend/src/pvp1a2b_backend/persistence/room_store.py` 的 `RoomStore` 寫讓本案例通過的最少實作，並做意圖驗證；本任務第一次需要資料庫連線，一併建立 `backend/src/pvp1a2b_backend/persistence/db.py` 的連線設定，以及 `players`、`rooms` 資料表（FR-009）
  - **Must Read**
    - `testplan.md` → BE-01 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `data/data-model.dbml` → `Table players`、`Table rooms` — Why：欄位、型別與約束
    - `research.md` → §3 — Why：資料庫存取方式
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T010 [US2] /tdd 重構 BE-01：整理 `backend/tests/test_room_store.py`、`backend/src/pvp1a2b_backend/persistence/room_store.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009）
  - **Must Read**
    - `testplan.md` → BE-01 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T011 [US2] /tdd 紅燈 BE-02：在 `backend/tests/test_room_store.py` 為「依配對碼找到等待中房間」寫失敗的測試（FR-008）
  - **Must Read**
    - `testplan.md` → BE-02 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「Repository 中的等待中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T012 [US2] /tdd 綠燈 BE-02：在 `backend/src/pvp1a2b_backend/persistence/room_store.py` 的 `RoomStore` 寫讓本案例通過的最少實作，並做意圖驗證（FR-008）
  - **Must Read**
    - `testplan.md` → BE-02 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `data/data-model.dbml` → `Table players`、`Table rooms` — Why：欄位、型別與約束
    - `research.md` → §3 — Why：資料庫存取方式
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T013 [US2] /tdd 重構 BE-02：整理 `backend/tests/test_room_store.py`、`backend/src/pvp1a2b_backend/persistence/room_store.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-008）
  - **Must Read**
    - `testplan.md` → BE-02 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T014 [US2] /tdd 紅燈 BE-03：在 `backend/tests/test_room_store.py` 為「同一組配對碼只能存一間等待中房間」寫失敗的測試（FR-009、US2-5）
  - **Must Read**
    - `testplan.md` → BE-03 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「Repository 中的等待中房間」、「Repository 中的小華」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T015 [US2] /tdd 綠燈 BE-03：在 `backend/src/pvp1a2b_backend/persistence/room_store.py` 的 `RoomStore` 寫讓本案例通過的最少實作，並做意圖驗證（FR-009、US2-5）
  - **Must Read**
    - `testplan.md` → BE-03 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `data/data-model.dbml` → `Table players`、`Table rooms` — Why：欄位、型別與約束
    - `research.md` → §3 — Why：資料庫存取方式
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T016 [US2] /tdd 重構 BE-03：整理 `backend/tests/test_room_store.py`、`backend/src/pvp1a2b_backend/persistence/room_store.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009、US2-5）
  - **Must Read**
    - `testplan.md` → BE-03 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令

### 後端（D1、B1、B2、B3）

- [ ] T017 [US2] /tdd 紅燈 BE-04：在 `backend/tests/test_players_api.py` 為「輸入暱稱進入平臺」寫失敗的測試；本任務第一次需要 API server，一併在 `backend/tests/conftest.py` 建立啟動 uvicorn 的 fixture（FR-014、US2-1）
  - **Must Read**
    - `testplan.md` → BE-04 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「空資料庫」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T018 [US2] /tdd 綠燈 BE-04：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/player_service.py`、`backend/src/pvp1a2b_backend/persistence/player_store.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-014、US2-1）
  - **Must Read**
    - `testplan.md` → BE-04 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createPlayer` — Why：請求、回應、狀態碼與錯誤訊息
    - `data/data-model.dbml` → `players.token` — Why：token 的約束
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T019 [US2] /tdd 重構 BE-04：整理 `backend/tests/test_players_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/player_service.py`、`backend/src/pvp1a2b_backend/persistence/player_store.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-014、US2-1）
  - **Must Read**
    - `testplan.md` → BE-04 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T020 [US2] /tdd 紅燈 BE-05：在 `backend/tests/test_players_api.py` 為「空暱稱被拒絕」寫失敗的測試（FR-014、US2-2、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-05 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「空資料庫」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T021 [US2] /tdd 綠燈 BE-05：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/player_service.py`、`backend/src/pvp1a2b_backend/persistence/player_store.py` 寫讓本案例通過的最少實作，並做意圖驗證；本任務第一次需要錯誤回應，一併建立 `backend/src/pvp1a2b_backend/api/errors.py` 的錯誤回應格式（FR-014、US2-2、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-05 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createPlayer` — Why：請求、回應、狀態碼與錯誤訊息
    - `contracts/openapi.yaml` → `Error` — Why：錯誤回應格式
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T022 [US2] /tdd 重構 BE-05：整理 `backend/tests/test_players_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/player_service.py`、`backend/src/pvp1a2b_backend/persistence/player_store.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-014、US2-2、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-05 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T023 [US2] /tdd 紅燈 BE-06：在 `backend/tests/test_players_api.py` 為「暱稱長度上限是 12 個字」寫失敗的測試（FR-014、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-06 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「空資料庫」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T024 [US2] /tdd 綠燈 BE-06：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/player_service.py`、`backend/src/pvp1a2b_backend/persistence/player_store.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-014、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-06 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createPlayer` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T025 [US2] /tdd 重構 BE-06：整理 `backend/tests/test_players_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/player_service.py`、`backend/src/pvp1a2b_backend/persistence/player_store.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-014、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-06 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T026 [US2] /tdd 紅燈 BE-07：在 `backend/tests/test_matches_api.py` 為「沒有 token 不能配對」寫失敗的測試（FR-014、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-07 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「空資料庫」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T027 [US2] /tdd 綠燈 BE-07：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-014、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-07 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createMatch` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T028 [US2] /tdd 重構 BE-07：整理 `backend/tests/test_matches_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-014、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-07 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T029 [US2] /tdd 紅燈 BE-08：在 `backend/tests/test_matches_api.py` 為「沒有等待中房間時開新房」寫失敗的測試（FR-009、US2-3）
  - **Must Read**
    - `testplan.md` → BE-08 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已進入的玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T030 [US2] /tdd 綠燈 BE-08：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-009、US2-3）
  - **Must Read**
    - `testplan.md` → BE-08 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createMatch` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T031 [US2] /tdd 重構 BE-08：整理 `backend/tests/test_matches_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009、US2-3）
  - **Must Read**
    - `testplan.md` → BE-08 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T032 [US2] /tdd 紅燈 BE-09：在 `backend/tests/test_matches_api.py` 為「讀取自己目前的房間」寫失敗的測試（FR-016（留下的玩家靠這個端點找到被移到的房間））
  - **Must Read**
    - `testplan.md` → BE-09 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已進入的玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T033 [US2] /tdd 綠燈 BE-09：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-016（留下的玩家靠這個端點找到被移到的房間））
  - **Must Read**
    - `testplan.md` → BE-09 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getMyRoom` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T034 [US2] /tdd 重構 BE-09：整理 `backend/tests/test_matches_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-016（留下的玩家靠這個端點找到被移到的房間））
  - **Must Read**
    - `testplan.md` → BE-09 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T035 [US2] /tdd 紅燈 BE-10：在 `backend/tests/test_matches_api.py` 為「加入同配對碼的等待中房間」寫失敗的測試（FR-008、US2-4）
  - **Must Read**
    - `testplan.md` → BE-10 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「等待中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T036 [US2] /tdd 綠燈 BE-10：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-008、US2-4）
  - **Must Read**
    - `testplan.md` → BE-10 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createMatch` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T037 [US2] /tdd 重構 BE-10：整理 `backend/tests/test_matches_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-008、US2-4）
  - **Must Read**
    - `testplan.md` → BE-10 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T038 [US2] /tdd 紅燈 BE-11：在 `backend/tests/test_matches_api.py` 為「房間已滿時開另一間新房」寫失敗的測試（FR-010、US2-6）
  - **Must Read**
    - `testplan.md` → BE-11 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「準備中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T039 [US2] /tdd 綠燈 BE-11：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-010、US2-6）
  - **Must Read**
    - `testplan.md` → BE-11 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createMatch` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T040 [US2] /tdd 重構 BE-11：整理 `backend/tests/test_matches_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-010、US2-6）
  - **Must Read**
    - `testplan.md` → BE-11 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T041 [US2] /tdd 紅燈 BE-12：在 `backend/tests/test_matches_api.py` 為「配對碼格式錯誤被拒絕」寫失敗的測試（FR-007、US2-7、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-12 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已進入的玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T042 [US2] /tdd 綠燈 BE-12：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-007、US2-7、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-12 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createMatch` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T043 [US2] /tdd 重構 BE-12：整理 `backend/tests/test_matches_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-007、US2-7、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-12 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T044 [US2] /tdd 紅燈 BE-13：在 `backend/tests/test_matches_api.py` 為「配對碼可以重複數字與 0 開頭」寫失敗的測試（FR-007）
  - **Must Read**
    - `testplan.md` → BE-13 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已進入的玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T045 [US2] /tdd 綠燈 BE-13：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-007）
  - **Must Read**
    - `testplan.md` → BE-13 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createMatch` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T046 [US2] /tdd 重構 BE-13：整理 `backend/tests/test_matches_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-007）
  - **Must Read**
    - `testplan.md` → BE-13 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T047 [US2] /tdd 紅燈 BE-14：在 `backend/tests/test_matches_api.py` 為「兩人同時送出同一組新配對碼」寫失敗的測試（FR-009、US2-5）
  - **Must Read**
    - `testplan.md` → BE-14 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已進入的玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T048 [US2] /tdd 綠燈 BE-14：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-009、US2-5）
  - **Must Read**
    - `testplan.md` → BE-14 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createMatch` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T049 [US2] /tdd 重構 BE-14：整理 `backend/tests/test_matches_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009、US2-5）
  - **Must Read**
    - `testplan.md` → BE-14 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T050 [US2] /tdd 紅燈 BE-15：在 `backend/tests/test_leave_api.py` 為「等待中離開後，配對碼可以重新開房」寫失敗的測試（FR-016、US2-8）
  - **Must Read**
    - `testplan.md` → BE-15 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「等待中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T051 [US2] /tdd 綠燈 BE-15：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-016、US2-8）
  - **Must Read**
    - `testplan.md` → BE-15 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `leaveRoom` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T052 [US2] /tdd 重構 BE-15：整理 `backend/tests/test_leave_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-016、US2-8）
  - **Must Read**
    - `testplan.md` → BE-15 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令

### Acceptance Journey（F1）

- [ ] T053 [US2] /tdd 紅燈 FE-01：在 `frontend/tests/e2e/us2-matching.spec.ts` 為「兩位玩家用同一組配對碼進入同一間房」寫失敗的測試；本任務第一次需要瀏覽器，一併在 `frontend/playwright.config.ts` 設定啟動 Vite 與後端（US2-1、US2-3、US2-4、FR-008、FR-009、FR-014、NFR-001）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「未進入平臺的瀏覽器」、「不重複配對碼」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T054 [US2] /tdd 綠燈 FE-01：在 `frontend/src/App.jsx` 的 `NicknameForm`、`CodeForm` 依 Journey 步驟逐步推進，每一步只寫讓該步驟通過的最少實作；本任務第一次需要呼叫後端，一併建立 `frontend/src/api.js` 的 API 呼叫與輪詢（US2-1、US2-3、US2-4、FR-008、FR-009、FR-014、NFR-001）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：每個步驟的預期輸出
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `index.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `createPlayer`、`createMatch`、`getRoom` — Why：畫面呼叫的 API
- [ ] T055 [US2] /tdd 重構 FE-01：整理 `frontend/tests/e2e/us2-matching.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US2-1、US2-3、US2-4、FR-008、FR-009、FR-014、NFR-001）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令

### 前端（F1）

- [ ] T056 [US2] /tdd 紅燈 FE-02：在 `frontend/tests/e2e/us2-matching.spec.ts` 為「沒有暱稱不能進入平臺」寫失敗的測試（US2-2、FR-014、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「未進入平臺的瀏覽器」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T057 [US2] /tdd 綠燈 FE-02：在 `frontend/src/App.jsx` 的 `NicknameForm`、`CodeForm` 寫讓本案例通過的最少實作，並做意圖驗證（US2-2、FR-014、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `index.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `createPlayer`、`createMatch`、`getRoom` — Why：畫面呼叫的 API
- [ ] T058 [US2] /tdd 重構 FE-02：整理 `frontend/tests/e2e/us2-matching.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US2-2、FR-014、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [ ] T059 [US2] /tdd 紅燈 FE-03：在 `frontend/tests/e2e/us2-matching.spec.ts` 為「配對碼格式錯誤時提示」寫失敗的測試（US2-7、FR-007、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T060 [US2] /tdd 綠燈 FE-03：在 `frontend/src/App.jsx` 的 `NicknameForm`、`CodeForm` 寫讓本案例通過的最少實作，並做意圖驗證（US2-7、FR-007、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `index.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `createPlayer`、`createMatch`、`getRoom` — Why：畫面呼叫的 API
- [ ] T061 [US2] /tdd 重構 FE-03：整理 `frontend/tests/e2e/us2-matching.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US2-7、FR-007、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令

**Checkpoint**: `cd backend && uv run pytest` 與 `cd frontend && npm run test:e2e` 全部通過；testplan.md US2 的每個案例都有紅燈、綠燈、重構任務打勾

---

## Phase 4: User Story 3 - 雙方設定秘密答案並由房主開局 (Priority: P3，開發順序 2)

**Goal**: 兩位玩家各自設定答案並準備，房主在雙方都準備後開始遊戲。

**Independent Test**: 執行 testplan.md 的 FE-04。

### 後端（B2、B3）

> D1 的 `players`、`rooms` 已在 US2 建立，本故事沒有資料庫案例。

- [ ] T062 [US3] /tdd 紅燈 BE-16：在 `backend/tests/test_preparation_api.py` 為「不在房間裡的人讀不到房間」寫失敗的測試（FR-015、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-16 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「等待中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T063 [US3] /tdd 綠燈 BE-16：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-015、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-16 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getRoom` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T064 [US3] /tdd 重構 BE-16：整理 `backend/tests/test_preparation_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-015、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-16 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T065 [US3] /tdd 紅燈 BE-17：在 `backend/tests/test_preparation_api.py` 為「對手看得到準備狀態」寫失敗的測試（FR-012、US3-1）
  - **Must Read**
    - `testplan.md` → BE-17 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「準備中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T066 [US3] /tdd 綠燈 BE-17：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-012、US3-1）
  - **Must Read**
    - `testplan.md` → BE-17 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `setSecret`、`markReady` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T067 [US3] /tdd 重構 BE-17：整理 `backend/tests/test_preparation_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-012、US3-1）
  - **Must Read**
    - `testplan.md` → BE-17 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T068 [US3] /tdd 紅燈 BE-18：在 `backend/tests/test_preparation_api.py` 為「準備階段看不到對手答案」寫失敗的測試（FR-015、US3-1、SC-005）
  - **Must Read**
    - `testplan.md` → BE-18 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「小華已準備」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T069 [US3] /tdd 綠燈 BE-18：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-015、US3-1、SC-005）
  - **Must Read**
    - `testplan.md` → BE-18 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getRoom` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T070 [US3] /tdd 重構 BE-18：整理 `backend/tests/test_preparation_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-015、US3-1、SC-005）
  - **Must Read**
    - `testplan.md` → BE-18 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T071 [US3] /tdd 紅燈 BE-19：在 `backend/tests/test_preparation_api.py` 為「沒有答案不能準備」寫失敗的測試（FR-012、US3-2、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-19 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「準備中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T072 [US3] /tdd 綠燈 BE-19：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-012、US3-2、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-19 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `markReady` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T073 [US3] /tdd 重構 BE-19：整理 `backend/tests/test_preparation_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-012、US3-2、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-19 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T074 [US3] /tdd 紅燈 BE-20：在 `backend/tests/test_preparation_api.py` 為「答案有重複數字被拒絕」寫失敗的測試（FR-011、US3-3、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-20 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「準備中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T075 [US3] /tdd 綠燈 BE-20：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-011、US3-3、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-20 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `setSecret` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T076 [US3] /tdd 重構 BE-20：整理 `backend/tests/test_preparation_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-011、US3-3、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-20 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T077 [US3] /tdd 紅燈 BE-21：在 `backend/tests/test_preparation_api.py` 為「答案可以 0 開頭」寫失敗的測試（FR-011）
  - **Must Read**
    - `testplan.md` → BE-21 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「準備中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T078 [US3] /tdd 綠燈 BE-21：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-011）
  - **Must Read**
    - `testplan.md` → BE-21 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `setSecret` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T079 [US3] /tdd 重構 BE-21：整理 `backend/tests/test_preparation_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-011）
  - **Must Read**
    - `testplan.md` → BE-21 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T080 [US3] /tdd 紅燈 BE-22：在 `backend/tests/test_preparation_api.py` 為「改答案會取消準備」寫失敗的測試（FR-012、US3-4）
  - **Must Read**
    - `testplan.md` → BE-22 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「小華已準備」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T081 [US3] /tdd 綠燈 BE-22：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-012、US3-4）
  - **Must Read**
    - `testplan.md` → BE-22 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `setSecret` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T082 [US3] /tdd 重構 BE-22：整理 `backend/tests/test_preparation_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-012、US3-4）
  - **Must Read**
    - `testplan.md` → BE-22 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T083 [US3] /tdd 紅燈 BE-23：在 `backend/tests/test_preparation_api.py` 為「雙方準備後房主開始遊戲」寫失敗的測試（FR-013、US3-5）
  - **Must Read**
    - `testplan.md` → BE-23 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「雙方已準備」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T084 [US3] /tdd 綠燈 BE-23：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證；本任務第一次需要指定先手，一併在 `backend/src/pvp1a2b_backend/config.py` 加入測試用的先手設定（FR-013、US3-5）
  - **Must Read**
    - `testplan.md` → BE-23 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `startGame` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T085 [US3] /tdd 重構 BE-23：整理 `backend/tests/test_preparation_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-013、US3-5）
  - **Must Read**
    - `testplan.md` → BE-23 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T086 [US3] /tdd 紅燈 BE-24：在 `backend/tests/test_preparation_api.py` 為「對手還沒準備不能開始」寫失敗的測試（FR-013、US3-6、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-24 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「準備中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T087 [US3] /tdd 綠燈 BE-24：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-013、US3-6、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-24 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `startGame` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T088 [US3] /tdd 重構 BE-24：整理 `backend/tests/test_preparation_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-013、US3-6、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-24 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T089 [US3] /tdd 紅燈 BE-25：在 `backend/tests/test_preparation_api.py` 為「房主獨自一人不能開始」寫失敗的測試（FR-013、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-25 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「等待中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T090 [US3] /tdd 綠燈 BE-25：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-013、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-25 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `startGame` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T091 [US3] /tdd 重構 BE-25：整理 `backend/tests/test_preparation_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-013、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-25 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T092 [US3] /tdd 紅燈 BE-26：在 `backend/tests/test_preparation_api.py` 為「非房主不能開始」寫失敗的測試（FR-013、US3-7、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-26 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「雙方已準備」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T093 [US3] /tdd 綠燈 BE-26：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-013、US3-7、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-26 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `startGame` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T094 [US3] /tdd 重構 BE-26：整理 `backend/tests/test_preparation_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-013、US3-7、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-26 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T095 [US3] /tdd 紅燈 BE-27：在 `backend/tests/test_leave_api.py` 為「開局前房主離開，對手成為房主」寫失敗的測試（FR-016、US3-8）
  - **Must Read**
    - `testplan.md` → BE-27 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「小華已準備」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T096 [US3] /tdd 綠燈 BE-27：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-016、US3-8）
  - **Must Read**
    - `testplan.md` → BE-27 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `leaveRoom` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T097 [US3] /tdd 重構 BE-27：整理 `backend/tests/test_leave_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-016、US3-8）
  - **Must Read**
    - `testplan.md` → BE-27 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T098 [US3] /tdd 紅燈 BE-28：在 `backend/tests/test_leave_api.py` 為「留下的玩家被移到同配對碼的等待中房間」寫失敗的測試（FR-016、US3-9）
  - **Must Read**
    - `testplan.md` → BE-28 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「兩間 1234 房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T099 [US3] /tdd 綠燈 BE-28：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-016、US3-9）
  - **Must Read**
    - `testplan.md` → BE-28 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getMyRoom`、`leaveRoom` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T100 [US3] /tdd 重構 BE-28：整理 `backend/tests/test_leave_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-016、US3-9）
  - **Must Read**
    - `testplan.md` → BE-28 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T101 [US3] /tdd 紅燈 BE-29：在 `backend/tests/test_matches_api.py` 為「移房後沒有等待中的 1234 房間」寫失敗的測試（FR-009、FR-016）
  - **Must Read**
    - `testplan.md` → BE-29 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「兩間 1234 房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T102 [US3] /tdd 綠燈 BE-29：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-009、FR-016）
  - **Must Read**
    - `testplan.md` → BE-29 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createMatch` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T103 [US3] /tdd 重構 BE-29：整理 `backend/tests/test_matches_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009、FR-016）
  - **Must Read**
    - `testplan.md` → BE-29 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令

### Acceptance Journey（F2）

- [ ] T104 [US3] /tdd 紅燈 FE-04：在 `frontend/tests/e2e/us3-preparing.spec.ts` 為「雙方設定答案並準備後，房主開始遊戲」寫失敗的測試（US3-1、US3-5、US3-7、FR-001、FR-012、FR-013、FR-015、NFR-001、SC-005）
  - **Must Read**
    - `testplan.md` → FE-04 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「同房的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T105 [US3] /tdd 綠燈 FE-04：在 `frontend/src/App.jsx` 的 `Room`、`Preparing` 依 Journey 步驟逐步推進，每一步只寫讓該步驟通過的最少實作（US3-1、US3-5、US3-7、FR-001、FR-012、FR-013、FR-015、NFR-001、SC-005）
  - **Must Read**
    - `testplan.md` → FE-04 — Why：每個步驟的預期輸出
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `room.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `getRoom`、`setSecret`、`markReady`、`startGame`、`leaveRoom` — Why：畫面呼叫的 API
- [ ] T106 [US3] /tdd 重構 FE-04：整理 `frontend/tests/e2e/us3-preparing.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US3-1、US3-5、US3-7、FR-001、FR-012、FR-013、FR-015、NFR-001、SC-005）
  - **Must Read**
    - `testplan.md` → FE-04 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令

### 前端（F2）

- [ ] T107 [US3] /tdd 紅燈 FE-05：在 `frontend/tests/e2e/us3-preparing.spec.ts` 為「沒設答案就準備時提示」寫失敗的測試（US3-2、FR-012、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-05 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「同房的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T108 [US3] /tdd 綠燈 FE-05：在 `frontend/src/App.jsx` 的 `Room`、`Preparing` 寫讓本案例通過的最少實作，並做意圖驗證（US3-2、FR-012、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-05 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `room.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `getRoom`、`setSecret`、`markReady`、`startGame`、`leaveRoom` — Why：畫面呼叫的 API
- [ ] T109 [US3] /tdd 重構 FE-05：整理 `frontend/tests/e2e/us3-preparing.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US3-2、FR-012、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-05 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [ ] T110 [US3] /tdd 紅燈 FE-06：在 `frontend/tests/e2e/us3-preparing.spec.ts` 為「答案格式錯誤時提示」寫失敗的測試（US3-3、FR-011、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-06 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「同房的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T111 [US3] /tdd 綠燈 FE-06：在 `frontend/src/App.jsx` 的 `Room`、`Preparing` 寫讓本案例通過的最少實作，並做意圖驗證（US3-3、FR-011、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-06 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `room.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `getRoom`、`setSecret`、`markReady`、`startGame`、`leaveRoom` — Why：畫面呼叫的 API
- [ ] T112 [US3] /tdd 重構 FE-06：整理 `frontend/tests/e2e/us3-preparing.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US3-3、FR-011、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-06 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [ ] T113 [US3] /tdd 紅燈 FE-07：在 `frontend/tests/e2e/us3-preparing.spec.ts` 為「對手沒準備時開始按鈕停用」寫失敗的測試（US3-6、FR-013）
  - **Must Read**
    - `testplan.md` → FE-07 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「同房的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T114 [US3] /tdd 綠燈 FE-07：在 `frontend/src/App.jsx` 的 `Room`、`Preparing` 寫讓本案例通過的最少實作，並做意圖驗證（US3-6、FR-013）
  - **Must Read**
    - `testplan.md` → FE-07 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `room.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `getRoom`、`setSecret`、`markReady`、`startGame`、`leaveRoom` — Why：畫面呼叫的 API
- [ ] T115 [US3] /tdd 重構 FE-07：整理 `frontend/tests/e2e/us3-preparing.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US3-6、FR-013）
  - **Must Read**
    - `testplan.md` → FE-07 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [ ] T116 [US3] /tdd 紅燈 FE-08：在 `frontend/tests/e2e/us3-preparing.spec.ts` 為「改答案後雙方看到取消準備」寫失敗的測試（US3-4、FR-012）
  - **Must Read**
    - `testplan.md` → FE-08 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「小華已準備的同房玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T117 [US3] /tdd 綠燈 FE-08：在 `frontend/src/App.jsx` 的 `Room`、`Preparing` 寫讓本案例通過的最少實作，並做意圖驗證（US3-4、FR-012）
  - **Must Read**
    - `testplan.md` → FE-08 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `room.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `getRoom`、`setSecret`、`markReady`、`startGame`、`leaveRoom` — Why：畫面呼叫的 API
- [ ] T118 [US3] /tdd 重構 FE-08：整理 `frontend/tests/e2e/us3-preparing.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US3-4、FR-012）
  - **Must Read**
    - `testplan.md` → FE-08 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [ ] T119 [US3] /tdd 紅燈 FE-09：在 `frontend/tests/e2e/us3-preparing.spec.ts` 為「開局前房主離開，對手成為房主」寫失敗的測試（US3-8、FR-016）
  - **Must Read**
    - `testplan.md` → FE-09 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「小華已準備的同房玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T120 [US3] /tdd 綠燈 FE-09：在 `frontend/src/App.jsx` 的 `Room`、`Preparing` 寫讓本案例通過的最少實作，並做意圖驗證（US3-8、FR-016）
  - **Must Read**
    - `testplan.md` → FE-09 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `room.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `getRoom`、`setSecret`、`markReady`、`startGame`、`leaveRoom` — Why：畫面呼叫的 API
- [ ] T121 [US3] /tdd 重構 FE-09：整理 `frontend/tests/e2e/us3-preparing.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US3-8、FR-016）
  - **Must Read**
    - `testplan.md` → FE-09 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [ ] T122 [US3] /tdd 紅燈 FE-10：在 `frontend/tests/e2e/us3-preparing.spec.ts` 為「被移到同配對碼的房間後畫面跟著換房」寫失敗的測試（US3-9、FR-016）
  - **Must Read**
    - `testplan.md` → FE-10 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「同房的瀏覽器玩家」、「瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T123 [US3] /tdd 綠燈 FE-10：在 `frontend/src/App.jsx` 的 `Room`、`Preparing` 寫讓本案例通過的最少實作，並做意圖驗證（US3-9、FR-016）
  - **Must Read**
    - `testplan.md` → FE-10 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `room.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `getRoom`、`setSecret`、`markReady`、`startGame`、`leaveRoom` — Why：畫面呼叫的 API
- [ ] T124 [US3] /tdd 重構 FE-10：整理 `frontend/tests/e2e/us3-preparing.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US3-9、FR-016）
  - **Must Read**
    - `testplan.md` → FE-10 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令

**Checkpoint**: 同 Phase 3，另外 US2 的測試全部保持通過

---

## Phase 5: User Story 1 - 與對手輪流猜數字進行 1A2B 對戰 (Priority: P1，開發順序 3)

**Goal**: 兩位玩家輪流猜測對方的答案，猜到 4A 時遊戲結束並公開雙方答案。

**Independent Test**: 執行 testplan.md 的 FE-11。

### 後端（D1、B2、B3）

- [ ] T125 [US1] /tdd 紅燈 BE-30：在 `backend/tests/test_game_api.py` 為「先手依亂數結果決定」寫失敗的測試（FR-001、US1-1）
  - **Must Read**
    - `testplan.md` → BE-30 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「雙方已準備」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」 — Why：本案例使用的 server 設定
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T126 [US1] /tdd 綠燈 BE-30：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-001、US1-1）
  - **Must Read**
    - `testplan.md` → BE-30 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getRoom`、`startGame` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T127 [US1] /tdd 重構 BE-30：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-001、US1-1）
  - **Must Read**
    - `testplan.md` → BE-30 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T128 [US1] /tdd 紅燈 BE-31：在 `backend/tests/test_game_api.py` 為「猜測後記錄幾 A 幾 B」寫失敗的測試（FR-004、US1-2、SC-003）
  - **Must Read**
    - `testplan.md` → BE-31 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T129 [US1] /tdd 綠燈 BE-31：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-004、US1-2、SC-003）
  - **Must Read**
    - `testplan.md` → BE-31 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `submitGuess` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T130 [US1] /tdd 重構 BE-31：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-004、US1-2、SC-003）
  - **Must Read**
    - `testplan.md` → BE-31 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T131 [US1] /tdd 紅燈 BE-32：在 `backend/tests/test_game_api.py` 為「猜測後換對手猜」寫失敗的測試（FR-004、US1-2）
  - **Must Read**
    - `testplan.md` → BE-32 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T132 [US1] /tdd 綠燈 BE-32：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-004、US1-2）
  - **Must Read**
    - `testplan.md` → BE-32 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `submitGuess` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T133 [US1] /tdd 重構 BE-32：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-004、US1-2）
  - **Must Read**
    - `testplan.md` → BE-32 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T134 [US1] /tdd 紅燈 BE-33：在 `backend/tests/test_game_api.py` 為「還沒輪到的人不能猜」寫失敗的測試（FR-002、US1-3、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-33 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T135 [US1] /tdd 綠燈 BE-33：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-002、US1-3、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-33 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `submitGuess` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T136 [US1] /tdd 重構 BE-33：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-002、US1-3、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-33 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T137 [US1] /tdd 紅燈 BE-34：在 `backend/tests/test_game_api.py` 為「猜測格式錯誤不換人」寫失敗的測試（FR-003、US1-4、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-34 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T138 [US1] /tdd 綠燈 BE-34：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-003、US1-4、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-34 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `submitGuess` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T139 [US1] /tdd 重構 BE-34：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-003、US1-4、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-34 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T140 [US1] /tdd 紅燈 BE-35：在 `backend/tests/test_game_api.py` 為「開局前不能猜」寫失敗的測試（FR-002、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-35 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「雙方已準備」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T141 [US1] /tdd 綠燈 BE-35：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-002、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-35 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `submitGuess` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T142 [US1] /tdd 重構 BE-35：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-002、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-35 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T143 [US1] /tdd 紅燈 BE-36：在 `backend/tests/test_game_api.py` 為「猜中 4A 結束遊戲」寫失敗的測試（FR-005、US1-5）
  - **Must Read**
    - `testplan.md` → BE-36 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T144 [US1] /tdd 綠燈 BE-36：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-005、US1-5）
  - **Must Read**
    - `testplan.md` → BE-36 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `submitGuess` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T145 [US1] /tdd 重構 BE-36：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-005、US1-5）
  - **Must Read**
    - `testplan.md` → BE-36 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T146 [US1] /tdd 紅燈 BE-37：在 `backend/tests/test_game_api.py` 為「遊戲結束後公開雙方答案」寫失敗的測試（FR-015、US1-6）
  - **Must Read**
    - `testplan.md` → BE-37 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已結束的房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T147 [US1] /tdd 綠燈 BE-37：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-015、US1-6）
  - **Must Read**
    - `testplan.md` → BE-37 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getRoom` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T148 [US1] /tdd 重構 BE-37：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-015、US1-6）
  - **Must Read**
    - `testplan.md` → BE-37 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T149 [US1] /tdd 紅燈 BE-38：在 `backend/tests/test_game_api.py` 為「對戰中看不到對手答案」寫失敗的測試（FR-015、SC-005）
  - **Must Read**
    - `testplan.md` → BE-38 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T150 [US1] /tdd 綠燈 BE-38：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-015、SC-005）
  - **Must Read**
    - `testplan.md` → BE-38 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getRoom` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T151 [US1] /tdd 重構 BE-38：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-015、SC-005）
  - **Must Read**
    - `testplan.md` → BE-38 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T152 [US1] /tdd 紅燈 BE-39：在 `backend/tests/test_game_api.py` 為「遊戲結束後再猜，提示遊戲已經結束」寫失敗的測試（FR-005、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-39 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已結束的房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T153 [US1] /tdd 綠燈 BE-39：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-005、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-39 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `submitGuess` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T154 [US1] /tdd 重構 BE-39：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/rules.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-005、NFR-002）
  - **Must Read**
    - `testplan.md` → BE-39 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T155 [US1] /tdd 紅燈 BE-40：在 `backend/tests/test_matches_api.py` 為「遊戲結束後可以配對新房」寫失敗的測試（FR-005、US1-6）
  - **Must Read**
    - `testplan.md` → BE-40 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已結束的房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T156 [US1] /tdd 綠燈 BE-40：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-005、US1-6）
  - **Must Read**
    - `testplan.md` → BE-40 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createMatch` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T157 [US1] /tdd 重構 BE-40：整理 `backend/tests/test_matches_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-005、US1-6）
  - **Must Read**
    - `testplan.md` → BE-40 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T158 [US1] /tdd 紅燈 BE-41：在 `backend/tests/test_leave_api.py` 為「對戰中離開，對手獲勝」寫失敗的測試（FR-006、US1-7）
  - **Must Read**
    - `testplan.md` → BE-41 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T159 [US1] /tdd 綠燈 BE-41：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-006、US1-7）
  - **Must Read**
    - `testplan.md` → BE-41 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `leaveRoom` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T160 [US1] /tdd 重構 BE-41：整理 `backend/tests/test_leave_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-006、US1-7）
  - **Must Read**
    - `testplan.md` → BE-41 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T161 [US1] /tdd 紅燈 BE-42：在 `backend/tests/test_game_api.py` 為「斷線超過時限，對手獲勝」寫失敗的測試（FR-006、US1-7）
  - **Must Read**
    - `testplan.md` → BE-42 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「斷線時限」 — Why：本案例使用的 server 設定
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T162 [US1] /tdd 綠燈 BE-42：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證；本任務第一次需要斷線時限，一併在 `backend/src/pvp1a2b_backend/config.py` 加入斷線時限設定（FR-006、US1-7）
  - **Must Read**
    - `testplan.md` → BE-42 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getRoom` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T163 [US1] /tdd 重構 BE-42：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-006、US1-7）
  - **Must Read**
    - `testplan.md` → BE-42 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T164 [US1] /tdd 紅燈 BE-43：在 `backend/tests/test_game_api.py` 為「持續輪詢的玩家不會被判斷線」寫失敗的測試（FR-006）
  - **Must Read**
    - `testplan.md` → BE-43 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「斷線時限」 — Why：本案例使用的 server 設定
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T165 [US1] /tdd 綠燈 BE-43：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-006）
  - **Must Read**
    - `testplan.md` → BE-43 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getRoom` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T166 [US1] /tdd 重構 BE-43：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-006）
  - **Must Read**
    - `testplan.md` → BE-43 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T167 [US1] /tdd 紅燈 BE-44：在 `backend/tests/test_game_api.py` 為「開局前的閒置不算斷線」寫失敗的測試（FR-006）
  - **Must Read**
    - `testplan.md` → BE-44 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「雙方已準備」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「斷線時限」 — Why：本案例使用的 server 設定
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T168 [US1] /tdd 綠燈 BE-44：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-006）
  - **Must Read**
    - `testplan.md` → BE-44 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `startGame` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T169 [US1] /tdd 重構 BE-44：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-006）
  - **Must Read**
    - `testplan.md` → BE-44 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [ ] T170 [US1] /tdd 紅燈 BE-45：在 `backend/tests/test_game_api.py` 為「重新啟動 server 後對戰狀態不變」寫失敗的測試（FR-004）
  - **Must Read**
    - `testplan.md` → BE-45 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [ ] T171 [US1] /tdd 綠燈 BE-45：在 `backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py` 寫讓本案例通過的最少實作，並做意圖驗證（FR-004）
  - **Must Read**
    - `testplan.md` → BE-45 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getRoom` — Why：請求、回應、狀態碼與錯誤訊息
  - **Optional**
    - `spec.md` → Edge Cases — Why：預期輸出沒有寫到的邊界情況需要確認時
- [ ] T172 [US1] /tdd 重構 BE-45：整理 `backend/tests/test_game_api.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-004）
  - **Must Read**
    - `testplan.md` → BE-45 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令

### Acceptance Journey（F3）

- [ ] T173 [US1] /tdd 紅燈 FE-11：在 `frontend/tests/e2e/us1-game.spec.ts` 為「兩人輪流猜測直到分出勝負」寫失敗的測試（US1-2、US1-5、US1-6、FR-004、FR-005、FR-015、NFR-001、SC-003、SC-004、SC-005）
  - **Must Read**
    - `testplan.md` → FE-11 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已開局的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T174 [US1] /tdd 綠燈 FE-11：在 `frontend/src/App.jsx` 的 `Playing`、`Finished` 依 Journey 步驟逐步推進，每一步只寫讓該步驟通過的最少實作（US1-2、US1-5、US1-6、FR-004、FR-005、FR-015、NFR-001、SC-003、SC-004、SC-005）
  - **Must Read**
    - `testplan.md` → FE-11 — Why：每個步驟的預期輸出
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `game.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `getRoom`、`submitGuess`、`leaveRoom` — Why：畫面呼叫的 API
- [ ] T175 [US1] /tdd 重構 FE-11：整理 `frontend/tests/e2e/us1-game.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US1-2、US1-5、US1-6、FR-004、FR-005、FR-015、NFR-001、SC-003、SC-004、SC-005）
  - **Must Read**
    - `testplan.md` → FE-11 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令

### 前端（F3）

- [ ] T176 [US1] /tdd 紅燈 FE-12：在 `frontend/tests/e2e/us1-game.spec.ts` 為「還沒輪到時猜測被拒絕」寫失敗的測試（US1-3、FR-002、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-12 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已開局的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T177 [US1] /tdd 綠燈 FE-12：在 `frontend/src/App.jsx` 的 `Playing`、`Finished` 寫讓本案例通過的最少實作，並做意圖驗證（US1-3、FR-002、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-12 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `game.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `getRoom`、`submitGuess`、`leaveRoom` — Why：畫面呼叫的 API
- [ ] T178 [US1] /tdd 重構 FE-12：整理 `frontend/tests/e2e/us1-game.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US1-3、FR-002、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-12 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [ ] T179 [US1] /tdd 紅燈 FE-13：在 `frontend/tests/e2e/us1-game.spec.ts` 為「猜測格式錯誤時提示」寫失敗的測試（US1-4、FR-003、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-13 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已開局的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T180 [US1] /tdd 綠燈 FE-13：在 `frontend/src/App.jsx` 的 `Playing`、`Finished` 寫讓本案例通過的最少實作，並做意圖驗證（US1-4、FR-003、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-13 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `game.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `getRoom`、`submitGuess`、`leaveRoom` — Why：畫面呼叫的 API
- [ ] T181 [US1] /tdd 重構 FE-13：整理 `frontend/tests/e2e/us1-game.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US1-4、FR-003、NFR-002）
  - **Must Read**
    - `testplan.md` → FE-13 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [ ] T182 [US1] /tdd 紅燈 FE-14：在 `frontend/tests/e2e/us1-game.spec.ts` 為「對戰中對手離開，留下的玩家看到獲勝」寫失敗的測試（US1-7、FR-006）
  - **Must Read**
    - `testplan.md` → FE-14 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「已開局的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [ ] T183 [US1] /tdd 綠燈 FE-14：在 `frontend/src/App.jsx` 的 `Playing`、`Finished` 寫讓本案例通過的最少實作，並做意圖驗證（US1-7、FR-006）
  - **Must Read**
    - `testplan.md` → FE-14 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4 `game.html` — Why：畫面文字、按鈕名稱與狀態
    - `contracts/openapi.yaml` → `getRoom`、`submitGuess`、`leaveRoom` — Why：畫面呼叫的 API
- [ ] T184 [US1] /tdd 重構 FE-14：整理 `frontend/tests/e2e/us1-game.spec.ts`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US1-7、FR-006）
  - **Must Read**
    - `testplan.md` → FE-14 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令

### NFR 驗證（B3、F3）

- [ ] T185 [US1] [非 TDD] NV-01：在 `frontend/tests/nfr/guess-sync.spec.ts` 寫量測腳本，執行 `cd frontend && npm run test:nfr`，確認 100 次猜測中至少 95 次在 1 秒內同步（NFR-001、SC-004）。原因：要統計 100 次的比例，不是一次 red → green
  - **Must Read**
    - `testplan.md` → NV-01 — Why：量測步驟、觀測通道與通過門檻
    - `testplan.md` → Fixture「已開局的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「NFR 量測」 — Why：量測命令與資料庫
  - **Optional**
    - `spec.md` → NFR-001、SC-004 — Why：量測結果未達門檻、要確認需求原文時

**Checkpoint**: 同 Phase 3，另外 US2、US3 的測試全部保持通過，NV-01 達到通過門檻

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T186 [P] [非 TDD] 在 `specs/001-online-pvp-1a2b/quickstart.md` 寫下本機啟動步驟與三個 User Story 的手動驗證方式。原因：文件
  - **Must Read**
    - `spec.md` → US1、US2、US3 的 Independent Test — Why：手動驗證的步驟
- [ ] T187 [非 TDD] 上線前找 5 位首次使用的玩家試玩，記錄完成配對與完成一整局的時間與比例（SC-001、SC-002）。原因：testplan.md 不納入，需要真人量測
  - **Must Read**
    - `spec.md` → SC-001、SC-002 — Why：量測對象與通過標準
- [ ] T188 [非 TDD] 執行 `cd backend && uv run pytest`、`cd frontend && npm run test:e2e` 與 `npm run test:nfr`，確認全部通過。原因：回歸驗證
  - **Must Read**
    - `testplan.md` → 測試組「後端測試」、「前端畫面測試」、環境「NFR 量測」 — Why：三個測試命令

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3～5)**: 依 testplan.md「開發順序」循序進行：US2 → US3 → US1。後面故事的 Fixture 使用前面故事的 API
- **Polish (Final Phase)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 2 (P2，開發順序 1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 3 (P3，開發順序 2)**: 需要 US2 的配對 API 建立 Fixture「準備中房間」；`routes.py`、`room_service.py` 擴充 US2 的任務
- **User Story 1 (P1，開發順序 3)**: 需要 US3 的開局 API 建立 Fixture「對戰中房間」；`App.jsx` 擴充 US2、US3 的畫面

### Within Each User Story

- 同一個案例：紅燈 → 綠燈 → 重構，一定循序
- 下一個案例的紅燈，在上一個案例的重構完成後才開始
- 案例順序依 testplan.md：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證

### Parallel Opportunities

- Setup：T003、T004 可平行
- Polish：T186 可與其他 Polish 任務平行
- User Story Phase 內的 TDD 任務不平行：每個綠燈任務都要執行全部測試

---

## Implementation Strategy

### MVP First (開發順序 1 的 User Story)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 2（開發順序 1）
4. **STOP and VALIDATE**: 執行 testplan.md 的 FE-01，確認兩位玩家用同一組配對碼進入同一間房
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 2 → Test independently → Deploy/Demo (MVP：玩家可以用配對碼和朋友進入同一間房間)
3. Add User Story 3 → Test independently → Deploy/Demo（雙方可以設定答案並由房主開局）
4. Add User Story 1 → Test independently → Deploy/Demo（可以輪流猜測並分出勝負）
5. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- plan.md 的 Source Code 沒有列出 `frontend/tests/nfr/guess-sync.spec.ts`（NV-01 的量測腳本），本 tasks.md 新增這個檔案
