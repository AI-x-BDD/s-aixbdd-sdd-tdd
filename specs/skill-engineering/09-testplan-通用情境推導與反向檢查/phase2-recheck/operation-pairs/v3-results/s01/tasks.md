---

description: "Task list for 四子棋線上雙人對戰 implementation"
---

# Tasks: 四子棋線上雙人對戰 (Connect Four Online PvP)

**Input**: Design documents from `/specs/001-connect-four-online-pvp/`（依下方 Reference Loading Contract 按任務載入）

**Tests**: 依 `testplan.md` 開發。User Story Phase 中，testplan.md 的每個 TDD Slice 與 Acceptance Journey 拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例、環境設定與文件標成 `[非 TDD]`，並寫出原因。隔離根沒有可執行的既有測試，原有兩模式由 US5 驗證。禁止為首次已綠的案例製造假紅燈，依 tdd 做意圖驗證。

**Organization**: User Story Phase 依 testplan.md「開發順序」排列（US1 → US2 → US5 → US3 → US4）。每個 Phase 內依 testplan.md 的案例順序分組：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證；組標題列出介面編號。每個任務下方以 Must Read／Optional 列出執行時要讀的文件部位。

## Reference Loading Contract

執行本檔的任務時，依下列規則載入 `/specs/001-connect-four-online-pvp/` 的文件：

1. 開工前只讀本檔，不預先讀 spec package 的其他文件。
2. 每個任務下方列出它的參考，分兩級：
   - **Must Read**：開始這個任務前一定要讀完的部位。
   - **Optional**：只在遇到該項 Why 描述的情況時才讀。
3. 每項參考寫成 `` `檔案` → 部位 — Why：理由 ``。Why 說明這個部位決定任務的哪一部分，讀的時候以它為重點。
4. 只讀列出的部位，不讀整份文件。部位以文件內可搜尋的識別字定位：
   - `testplan.md`：案例編號（例如 `BE-04`）、Fixture 名稱、「測試組」表的測試組名稱、「環境」段的項目名稱
   - `spec.md`：FR、NFR、SC 與故事編號。
   - `plan.md`：介面編號或 Project Structure。
   - `research.md`、`techstack.md`：技術決策或角色。
   - `contracts/openapi.yaml`：operationId。
   - `data/data-model.dbml`：表或 `table.column`。
   - `ui/plan.md`：F 介面或操作。
   - `ui/index.html`：可操作 UI 雛形及狀態。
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

- 後端程式：`connect-four/backend/src/main/java/tw/connectfour/`。
- 後端測試：`connect-four/backend/src/test/java/tw/connectfour/`。
- Flyway SQL：`connect-four/backend/src/main/resources/db/migration/`。
- Vue 實作：`connect-four/frontend/src/`。Node.js 及 Playwright 測試：`connect-four/frontend/test/`、`connect-four/frontend/e2e/`。

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 [非 TDD] 建立 `connect-four/backend/pom.xml`、`connect-four/backend/src/main/java/tw/connectfour/ConnectFourApplication.java` 與 `connect-four/.gitignore`，固定 Java 25、Maven、Spring Boot 版本，再執行 `cd connect-four/backend && mvn compile`。原因：工程骨架，沒有對局行為。
  - **Must Read**
    - `plan.md` → 「Project Structure」 — Why：後端位置
    - `techstack.md` → 「技術堆疊總覽」 — Why：建置版本

- [ ] T002 [非 TDD] 建立 `connect-four/frontend/package.json`、`connect-four/frontend/package-lock.json`、`connect-four/frontend/index.html`、`connect-four/frontend/vite.config.js` 與 `connect-four/frontend/src/main.js`，在 Node.js 26 執行 `npm ci` 並完成建置。原因：前端骨架與相依設定。
  - **Must Read**
    - `plan.md` → 「Project Structure」 — Why：前端位置
    - `techstack.md` → 「技術堆疊總覽」 — Why：工具版本

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 只放測試與執行環境。連線池、錯誤回應格式等共用程式不在這裡預先寫，由第一個需要它的綠燈任務建立。

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T003 [非 TDD] 建立 `connect-four/compose.yaml`、`connect-four/backend/src/main/resources/application.yml` 和 `connect-four/backend/src/main/resources/application-online.yml` 的本機與隔離測試設定，啟動獨立 MySQL 並確認 DB healthcheck。確認 8194、5194 能供測試，發現被占用時停下檢查歸屬。原因：資料庫與連接埠配置。
  - **Must Read**
    - `techstack.md` → 「技術堆疊總覽」 — Why：工具版本
    - `testplan.md` → 環境「資料庫環境」 — Why：隔離 DB 與服務

- [ ] T004 [非 TDD] 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java` 建立時鐘、種子先手注入、Testcontainers schema 與 Spring Boot Test 資料隔離，，執行 `mvn test-compile` 及獨立 MySQL healthcheck。原因：測試環境及基礎冒煙。
  - **Must Read**
    - `testplan.md` → 環境「資料庫環境」、「時間」、「先手」 — Why：獨立 DB 和可控時間
    - `techstack.md` → 「技術堆疊總覽」 — Why：JUnit 與 Testcontainers

- [ ] T005 [非 TDD] 建立 `connect-four/frontend/playwright.config.js` 和 `connect-four/frontend/e2e/fixtures.js`，執行 Chromium 及空應用冒煙，驗證前端檔案可載入並檢查資料、服務隔離與 Node.js 測試執行器。原因：瀏覽器、前端狀態工具及資料隔離配置。
  - **Must Read**
    - `testplan.md` → 環境「前端測試環境」、「瀏覽器環境」、「驗收環境」 — Why：隔離雙頁與測試堆疊

**Checkpoint**: 測試環境就緒，可以開始第一個紅燈任務

---

## Phase 3: User Story 1 - 邀朋友入房並開局 (Priority: P1，開發順序 1) 🎯 MVP

**Goal**: 邀朋友入房並開局。

**Independent Test**: 執行 testplan.md 的 FE-01。

### 資料庫（D1）

- [ ] T006 [US1] /tdd 紅燈 DB-01 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreTest.java` 加入「席位唯一約束」的失敗檢查。測試名稱以 DB-01 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → DB-01 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-015 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「資料庫整合測試」 — Why：選擇執行命令

- [ ] T007 [US1] /tdd 綠燈 DB-01 在 `connect-four/backend/src/main/resources/db/migration/V1__rooms_members_receipts_presence.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 完成「席位唯一約束」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → DB-01 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-015 — Why：確認本案例的使用者需求
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `online_rooms.status` — Why：建立或維護 online_rooms 的欄位及跨欄位約束
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作該表的持久化與交易約束

- [ ] T008 [US1] /tdd 重構 DB-01 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → DB-01 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-015 — Why：確認本案例的使用者需求

### 後端（B1）

- [ ] T009 [US1] /tdd 紅燈 BE-01 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「建立與重送房間」的失敗檢查。測試名稱以 BE-01 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-001、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T010 [US1] /tdd 綠燈 BE-01 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/GuestIdentity.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OperationReceipt.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/ApiErrorHandler.java`、`connect-four/backend/src/main/resources/db/migration/V1__rooms_members_receipts_presence.sql` 完成「建立與重送房間」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-001、FR-016 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `createRoom`、`joinRoom`、`readyRoom`、`leaveRoom` — Why：對照這個介面及其公開行為
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `online_rooms.status` — Why：建立或維護 online_rooms 的欄位及跨欄位約束
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `Table online_command_receipts` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `online_command_receipts.state` — Why：建立或維護 online_command_receipts 的欄位及跨欄位約束
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `online_room_presence.last_seen_at`、`online_room_presence.expired_at` — Why：建立或維護 online_room_presence 的欄位及跨欄位約束

- [ ] T011 [US1] /tdd 重構 BE-01 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-001、FR-016 — Why：確認本案例的使用者需求

- [ ] T012 [US1] /tdd 紅燈 BE-02 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「爭搶最後一席」的失敗檢查。測試名稱以 BE-02 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T013 [US1] /tdd 綠燈 BE-02 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 完成「爭搶最後一席」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-016 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `createRoom`、`joinRoom`、`readyRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T014 [US1] /tdd 重構 BE-02 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-016 — Why：確認本案例的使用者需求

- [ ] T015 [US1] /tdd 紅燈 BE-03 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「入房重送保留原席回執」的失敗檢查。測試名稱以 BE-03 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-001、FR-002、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T016 [US1] /tdd 綠燈 BE-03 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 完成「入房重送保留原席回執」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-001、FR-002、FR-016 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `createRoom`、`joinRoom`、`readyRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T017 [US1] /tdd 重構 BE-03 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-001、FR-002、FR-016 — Why：確認本案例的使用者需求

- [ ] T018 [US1] /tdd 紅燈 BE-04 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「拒絕未發行和已關閉房碼」的失敗檢查。測試名稱以 BE-04 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-007 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T019 [US1] /tdd 綠燈 BE-04 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 完成「拒絕未發行和已關閉房碼」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-007 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `createRoom`、`joinRoom`、`readyRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T020 [US1] /tdd 重構 BE-04 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-007 — Why：確認本案例的使用者需求

- [ ] T021 [US1] /tdd 紅燈 BE-05 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「重複準備只開一局」的失敗檢查。測試名稱以 BE-05 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-003、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T022 [US1] /tdd 綠燈 BE-05 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/resources/db/migration/V2__games_moves.sql`、`connect-four/backend/src/main/java/tw/connectfour/domain/Board.java` 完成「重複準備只開一局」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-003、FR-016 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `createRoom`、`joinRoom`、`readyRoom`、`leaveRoom` — Why：對照這個介面及其公開行為
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `online_rooms.status` — Why：建立或維護 online_rooms 的欄位及跨欄位約束
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `Table online_games` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `online_games.result`、`online_games.winner_member_id` — Why：建立或維護 online_games 的欄位及跨欄位約束
    - `data/data-model.dbml` → `Table online_moves` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `online_moves.turn_number`、`online_moves.column_number` — Why：建立或維護 online_moves 的欄位及跨欄位約束

- [ ] T023 [US1] /tdd 重構 BE-05 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-003、FR-016 — Why：確認本案例的使用者需求

- [ ] T024 [US1] /tdd 紅燈 BE-06 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「開局前離開釋位且重置準備」的失敗檢查。測試名稱以 BE-06 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-007、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T025 [US1] /tdd 綠燈 BE-06 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 完成「開局前離開釋位且重置準備」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-007、FR-016 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `createRoom`、`joinRoom`、`readyRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T026 [US1] /tdd 重構 BE-06 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-007、FR-016 — Why：確認本案例的使用者需求

- [ ] T027 [US1] /tdd 紅燈 BE-07 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「滿房拒絕可原樣重播」的失敗檢查。測試名稱以 BE-07 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-007、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T028 [US1] /tdd 綠燈 BE-07 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 完成「滿房拒絕可原樣重播」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-007、FR-016 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `createRoom`、`joinRoom`、`readyRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T029 [US1] /tdd 重構 BE-07 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-007、FR-016 — Why：確認本案例的使用者需求

### Acceptance Journey（F2、B1）

- [ ] T030 [US1] /tdd 紅燈 FE-01 在 `connect-four/frontend/e2e/room.spec.js` 加入「雙頁入房與準備」的失敗檢查。測試名稱以 FE-01 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-001、FR-002、FR-003 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「前端畫面測試」 — Why：選擇執行命令

- [ ] T031 [US1] /tdd 綠燈 FE-01 在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/online/OnlineRoom.vue`、`connect-four/frontend/src/online/roomApi.js` 完成「雙頁入房與準備」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-001、FR-002、FR-003 — Why：確認本案例的使用者需求
    - `ui/plan.md` → §3.3、`U2`、`U3` — Why：對照這個介面及其公開行為
    - `contracts/openapi.yaml` → `createRoom`、`joinRoom`、`readyRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T032 [US1] /tdd 重構 FE-01 檢查 `connect-four/frontend/e2e/room.spec.js` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-001、FR-002、FR-003 — Why：確認本案例的使用者需求

**Checkpoint**: 重新執行 US1 的測試組及 FE-01，確認狀態與範圍一致。

---

## Phase 4: User Story 2 - 交替落子並判定勝負 (Priority: P1，開發順序 2)

**Goal**: 交替落子並判定勝負。

**Independent Test**: 執行 testplan.md 的 FE-02。

### 資料庫（D2）

- [ ] T033 [US2] /tdd 紅燈 DB-02 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreTest.java` 加入「已確認落子手數唯一」的失敗檢查。測試名稱以 DB-02 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → DB-02 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-015、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「資料庫整合測試」 — Why：選擇執行命令

- [ ] T034 [US2] /tdd 綠燈 DB-02 在 `connect-four/backend/src/main/resources/db/migration/V2__games_moves.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 完成「已確認落子手數唯一」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → DB-02 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-015、FR-016 — Why：確認本案例的使用者需求
    - `data/data-model.dbml` → `Table online_games` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `online_games.result`、`online_games.winner_member_id` — Why：建立或維護 online_games 的欄位及跨欄位約束
    - `data/data-model.dbml` → `Table online_moves` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `online_moves.turn_number`、`online_moves.column_number` — Why：建立或維護 online_moves 的欄位及跨欄位約束

- [ ] T035 [US2] /tdd 重構 DB-02 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → DB-02 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-015、FR-016 — Why：確認本案例的使用者需求

### 後端（B2）

- [ ] T036 [US2] /tdd 紅燈 BE-08 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「同一手並發只落一子」的失敗檢查。測試名稱以 BE-08 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-016、SC-003 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T037 [US2] /tdd 綠燈 BE-08 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Board.java` 完成「同一手並發只落一子」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-016、SC-003 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `playMove`、`syncRoom` — Why：對照這個介面及其公開行為

- [ ] T038 [US2] /tdd 重構 BE-08 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-016、SC-003 — Why：確認本案例的使用者需求

- [ ] T039 [US2] /tdd 紅燈 BE-09 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「拒絕不符落子資格的請求」的失敗檢查。測試名稱以 BE-09 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T040 [US2] /tdd 綠燈 BE-09 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Board.java` 完成「拒絕不符落子資格的請求」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `playMove`、`syncRoom` — Why：對照這個介面及其公開行為

- [ ] T041 [US2] /tdd 重構 BE-09 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005 — Why：確認本案例的使用者需求

- [ ] T042 [US2] /tdd 紅燈 BE-10 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「第二次使用操作識別不得換內容」的失敗檢查。測試名稱以 BE-10 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T043 [US2] /tdd 綠燈 BE-10 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Board.java` 完成「第二次使用操作識別不得換內容」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-016 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `playMove`、`syncRoom` — Why：對照這個介面及其公開行為

- [ ] T044 [US2] /tdd 重構 BE-10 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-016 — Why：確認本案例的使用者需求

- [ ] T045 [US2] /tdd 紅燈 BE-11 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「終局裁定涵蓋四方向」的失敗檢查。測試名稱以 BE-11 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-006 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T046 [US2] /tdd 綠燈 BE-11 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Board.java` 完成「終局裁定涵蓋四方向」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-006 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `playMove`、`syncRoom` — Why：對照這個介面及其公開行為

- [ ] T047 [US2] /tdd 重構 BE-11 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-006 — Why：確認本案例的使用者需求

- [ ] T048 [US2] /tdd 紅燈 BE-12 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「滿盤區分和局與最後一步獲勝」的失敗檢查。測試名稱以 BE-12 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-006 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T049 [US2] /tdd 綠燈 BE-12 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Board.java` 完成「滿盤區分和局與最後一步獲勝」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-006 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `playMove`、`syncRoom` — Why：對照這個介面及其公開行為

- [ ] T050 [US2] /tdd 重構 BE-12 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-005、FR-006 — Why：確認本案例的使用者需求

### Acceptance Journey（F3、B2）

- [ ] T051 [US2] /tdd 紅燈 FE-02 在 `connect-four/frontend/e2e/match.spec.js` 加入「兩頁完成七手直連四」的失敗檢查。測試名稱以 FE-02 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-004、FR-005、FR-006、SC-001 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「前端畫面測試」 — Why：選擇執行命令

- [ ] T052 [US2] /tdd 綠燈 FE-02 在 `connect-four/frontend/src/online/OnlineRoom.vue`、`connect-four/frontend/src/components/BoardView.vue`、`connect-four/frontend/src/online/roomState.js` 完成「兩頁完成七手直連四」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-004、FR-005、FR-006、SC-001 — Why：確認本案例的使用者需求
    - `ui/plan.md` → §3.3、`U4` — Why：對照這個介面及其公開行為
    - `contracts/openapi.yaml` → `playMove`、`syncRoom` — Why：對照這個介面及其公開行為

- [ ] T053 [US2] /tdd 重構 FE-02 檢查 `connect-four/frontend/e2e/match.spec.js` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-004、FR-005、FR-006、SC-001 — Why：確認本案例的使用者需求

### 前端（F3）

- [ ] T054 [US2] /tdd 紅燈 FE-03 在 `connect-four/frontend/test/roomState.test.js` 加入「晚到快照不使盤面倒退」的失敗檢查。測試名稱以 FE-03 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-004 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「前端畫面測試」 — Why：選擇執行命令

- [ ] T055 [US2] /tdd 綠燈 FE-03 在 `connect-four/frontend/src/online/roomState.js` 完成「晚到快照不使盤面倒退」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-004 — Why：確認本案例的使用者需求
    - `ui/plan.md` → §3.3、`U4` — Why：對照這個介面及其公開行為

- [ ] T056 [US2] /tdd 重構 FE-03 檢查 `connect-four/frontend/test/roomState.test.js` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-004 — Why：確認本案例的使用者需求

### NFR 驗證（F3、B2）

- [ ] T057 [US2] [非 TDD] 建立並執行 `connect-four/frontend/e2e/latency.spec.js` 的 PERF-01，保存 40 手量測、最慢延遲和各手門檻結果。原因：跨服務時延驗證。
  - **Must Read**
    - `testplan.md` → PERF-01 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → NFR-001、SC-002 — Why：確認本案例的使用者需求
    - `testplan.md` → 環境「驗收環境」 — Why：隔離測試服務

**Checkpoint**: 重新執行 US2 的測試組及 FE-02，確認狀態與範圍一致。

---

## Phase 5: User Story 5 - 使用原有模式 (Priority: P1，開發順序 3)

**Goal**: 使用原有模式。

**Independent Test**: 執行 testplan.md 的 FE-04。

### 後端（B5）

- [ ] T058 [US5] /tdd 紅燈 BE-13 在 `connect-four/backend/src/test/java/tw/connectfour/local/LocalGameHttpTest.java` 加入「機器人只落一顆合法棋」的失敗檢查。測試名稱以 BE-13 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-017 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T059 [US5] /tdd 綠燈 BE-13 在 `connect-four/backend/src/main/java/tw/connectfour/controller/LocalGameController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/LocalGameService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Bot.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/Board.java` 完成「機器人只落一顆合法棋」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-017 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `createLocalGame`、`playLocalMove` — Why：對照這個介面及其公開行為

- [ ] T060 [US5] /tdd 重構 BE-13 檢查 `connect-four/backend/src/test/java/tw/connectfour/local/LocalGameHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-017 — Why：確認本案例的使用者需求

### Acceptance Journey（F1、B5）

- [ ] T061 [US5] /tdd 紅燈 FE-04 在 `connect-four/frontend/e2e/local.spec.js` 加入「保留原有兩種模式」的失敗檢查。測試名稱以 FE-04 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-017、FR-018 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「前端畫面測試」 — Why：選擇執行命令

- [ ] T062 [US5] /tdd 綠燈 FE-04 在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/local/LocalGame.vue`、`connect-four/frontend/src/components/BoardView.vue` 完成「保留原有兩種模式」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-017、FR-018 — Why：確認本案例的使用者需求
    - `ui/plan.md` → §3.3、`U1` — Why：對照這個介面及其公開行為
    - `contracts/openapi.yaml` → `createLocalGame`、`playLocalMove` — Why：對照這個介面及其公開行為

- [ ] T063 [US5] /tdd 重構 FE-04 檢查 `connect-four/frontend/e2e/local.spec.js` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-017、FR-018 — Why：確認本案例的使用者需求

**Checkpoint**: 重新執行 US5 的測試組及 FE-04，確認狀態與範圍一致。

---

## Phase 6: User Story 3 - 離線後返回對局 (Priority: P2，開發順序 4)

**Goal**: 離線後返回對局。

**Independent Test**: 執行 testplan.md 的 FE-05。

### 資料庫（D3）

- [ ] T064 [US3] /tdd 紅燈 DB-03 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreTest.java` 加入「原確認時刻能跨服務連線保存」的失敗檢查。測試名稱以 DB-03 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → DB-03 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-009、FR-010、FR-011、FR-015 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「資料庫整合測試」 — Why：選擇執行命令

- [ ] T065 [US3] /tdd 綠燈 DB-03 在 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 完成「原確認時刻能跨服務連線保存」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → DB-03 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-009、FR-010、FR-011、FR-015 — Why：確認本案例的使用者需求
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `online_room_presence.last_seen_at`、`online_room_presence.expired_at` — Why：建立或維護 online_room_presence 的欄位及跨欄位約束

- [ ] T066 [US3] /tdd 重構 DB-03 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → DB-03 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-009、FR-010、FR-011、FR-015 — Why：確認本案例的使用者需求

### 後端（B3）

- [ ] T067 [US3] /tdd 紅燈 BE-14 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「五秒邊界凍結合法落子」的失敗檢查。測試名稱以 BE-14 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-009 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T068 [US3] /tdd 綠燈 BE-14 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 完成「五秒邊界凍結合法落子」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-009 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `syncRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T069 [US3] /tdd 重構 BE-14 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-009 — Why：確認本案例的使用者需求

- [ ] T070 [US3] /tdd 紅燈 BE-15 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「距最後確認未滿三十秒恢復」的失敗檢查。測試名稱以 BE-15 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T071 [US3] /tdd 綠燈 BE-15 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 完成「距最後確認未滿三十秒恢復」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `syncRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T072 [US3] /tdd 重構 BE-15 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：確認本案例的使用者需求

- [ ] T073 [US3] /tdd 紅燈 BE-16 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「期限到場時立即裁定且不得續期」的失敗檢查。測試名稱以 BE-16 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-010、FR-011、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T074 [US3] /tdd 綠燈 BE-16 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 完成「期限到場時立即裁定且不得續期」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-010、FR-011、FR-016 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `syncRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T075 [US3] /tdd 重構 BE-16 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-010、FR-011、FR-016 — Why：確認本案例的使用者需求

- [ ] T076 [US3] /tdd 紅燈 BE-17 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「等待另一位的期限後唯一裁定」的失敗檢查。測試名稱以 BE-17 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-010、FR-015、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T077 [US3] /tdd 綠燈 BE-17 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 完成「等待另一位的期限後唯一裁定」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-010、FR-015、FR-016 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `syncRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T078 [US3] /tdd 重構 BE-17 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-010、FR-015、FR-016 — Why：確認本案例的使用者需求

- [ ] T079 [US3] /tdd 紅燈 BE-18 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「延誤結算依首次期限時點決定」的失敗檢查。測試名稱以 BE-18 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-010、FR-011、FR-015、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T080 [US3] /tdd 綠燈 BE-18 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 完成「延誤結算依首次期限時點決定」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-010、FR-011、FR-015、FR-016 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `syncRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T081 [US3] /tdd 重構 BE-18 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-010、FR-011、FR-015、FR-016 — Why：確認本案例的使用者需求

- [ ] T082 [US3] /tdd 紅燈 BE-19 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「主動離開立即認輸」的失敗檢查。測試名稱以 BE-19 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-008、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T083 [US3] /tdd 綠燈 BE-19 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 完成「主動離開立即認輸」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-008、FR-016 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `syncRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T084 [US3] /tdd 重構 BE-19 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-008、FR-016 — Why：確認本案例的使用者需求

- [ ] T085 [US3] /tdd 紅燈 BE-20 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「房碼不能接管原席」的失敗檢查。測試名稱以 BE-20 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-011、FR-016 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T086 [US3] /tdd 綠燈 BE-20 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 完成「房碼不能接管原席」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-011、FR-016 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `syncRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T087 [US3] /tdd 重構 BE-20 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-002、FR-011、FR-016 — Why：確認本案例的使用者需求

### Acceptance Journey（F4、B3）

- [ ] T088 [US3] /tdd 紅燈 FE-05 在 `connect-four/frontend/e2e/reconnect.spec.js` 加入「重新整理與重啟後回到原局」的失敗檢查。測試名稱以 FE-05 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-004、FR-009、FR-010、FR-011、FR-015、SC-004 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「前端畫面測試」 — Why：選擇執行命令

- [ ] T089 [US3] /tdd 綠燈 FE-05 在 `connect-four/frontend/src/online/OnlineRoom.vue`、`connect-four/frontend/src/online/roomApi.js`、`connect-four/frontend/src/online/roomState.js` 完成「重新整理與重啟後回到原局」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-004、FR-009、FR-010、FR-011、FR-015、SC-004 — Why：確認本案例的使用者需求
    - `ui/plan.md` → §3.3、`U5` — Why：對照這個介面及其公開行為
    - `contracts/openapi.yaml` → `syncRoom`、`leaveRoom` — Why：對照這個介面及其公開行為

- [ ] T090 [US3] /tdd 重構 FE-05 檢查 `connect-four/frontend/e2e/reconnect.spec.js` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-004、FR-009、FR-010、FR-011、FR-015、SC-004 — Why：確認本案例的使用者需求

### 前端（F4）

- [ ] T091 [US3] /tdd 紅燈 FE-06 在 `connect-four/frontend/test/roomState.test.js` 加入「等待時鎖定落子」的失敗檢查。測試名稱以 FE-06 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-009 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「前端畫面測試」 — Why：選擇執行命令

- [ ] T092 [US3] /tdd 綠燈 FE-06 在 `connect-four/frontend/src/online/roomState.js` 完成「等待時鎖定落子」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-009 — Why：確認本案例的使用者需求
    - `ui/plan.md` → §3.3、`U5` — Why：對照這個介面及其公開行為

- [ ] T093 [US3] /tdd 重構 FE-06 檢查 `connect-four/frontend/test/roomState.test.js` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-009 — Why：確認本案例的使用者需求

**Checkpoint**: 重新執行 US3 的測試組及 FE-05，確認狀態與範圍一致。

---

## Phase 7: User Story 4 - 房內傳送純文字 (Priority: P2，開發順序 5)

**Goal**: 房內傳送純文字。

**Independent Test**: 執行 testplan.md 的 FE-07。

### 資料庫（D4）

- [ ] T094 [US4] /tdd 紅燈 DB-04 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreTest.java` 加入「持久化訊息有房內穩定順序」的失敗檢查。測試名稱以 DB-04 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → DB-04 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-012、FR-015 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「資料庫整合測試」 — Why：選擇執行命令

- [ ] T095 [US4] /tdd 綠燈 DB-04 在 `connect-four/backend/src/main/resources/db/migration/V3__messages.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 完成「持久化訊息有房內穩定順序」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → DB-04 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-012、FR-015 — Why：確認本案例的使用者需求
    - `data/data-model.dbml` → `Table online_messages` — Why：實作該表的持久化與交易約束
    - `data/data-model.dbml` → `online_messages.body` — Why：建立或維護 online_messages 的欄位及跨欄位約束

- [ ] T096 [US4] /tdd 重構 DB-04 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → DB-04 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-012、FR-015 — Why：確認本案例的使用者需求

### 後端（B4）

- [ ] T097 [US4] /tdd 紅燈 BE-21 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「聊天重送同一操作只新增一筆」的失敗檢查。測試名稱以 BE-21 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-012、FR-015、FR-016、SC-005 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T098 [US4] /tdd 綠燈 BE-21 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 完成「聊天重送同一操作只新增一筆」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-012、FR-015、FR-016、SC-005 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `sendMessage`、`listMessages` — Why：對照這個介面及其公開行為

- [ ] T099 [US4] /tdd 重構 BE-21 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-012、FR-015、FR-016、SC-005 — Why：確認本案例的使用者需求

- [ ] T100 [US4] /tdd 紅燈 BE-22 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「拒絕 101 字和純空白，接受 100 字」的失敗檢查。測試名稱以 BE-22 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-013 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T101 [US4] /tdd 綠燈 BE-22 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 完成「拒絕 101 字和純空白，接受 100 字」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-013 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `sendMessage`、`listMessages` — Why：對照這個介面及其公開行為

- [ ] T102 [US4] /tdd 重構 BE-22 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-013 — Why：確認本案例的使用者需求

- [ ] T103 [US4] /tdd 紅燈 BE-23 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 加入「房外訪客讀寫都隔離」的失敗檢查。測試名稱以 BE-23 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → BE-23 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-012、FR-013、FR-016、SC-005 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「後端 HTTP 測試」 — Why：選擇執行命令

- [ ] T104 [US4] /tdd 綠燈 BE-23 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 完成「房外訪客讀寫都隔離」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → BE-23 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-012、FR-013、FR-016、SC-005 — Why：確認本案例的使用者需求
    - `contracts/openapi.yaml` → `sendMessage`、`listMessages` — Why：對照這個介面及其公開行為

- [ ] T105 [US4] /tdd 重構 BE-23 檢查 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpTest.java` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → BE-23 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-012、FR-013、FR-016、SC-005 — Why：確認本案例的使用者需求

### Acceptance Journey（F5、B4、F4）

- [ ] T106 [US4] /tdd 紅燈 FE-07 在 `connect-four/frontend/e2e/chat.spec.js` 加入「純文字聊天室與恢復」的失敗檢查。測試名稱以 FE-07 開頭並記錄首次結果。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005 — Why：確認本案例的使用者需求
    - `testplan.md` → 測試組「前端畫面測試」 — Why：選擇執行命令

- [ ] T107 [US4] /tdd 綠燈 FE-07 在 `connect-four/frontend/src/online/OnlineRoom.vue`、`connect-four/frontend/src/online/ChatPanel.vue`、`connect-four/frontend/src/online/roomApi.js` 完成「純文字聊天室與恢復」所需的最小行為。執行案例，記錄意圖驗證及回歸。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005 — Why：確認本案例的使用者需求
    - `ui/plan.md` → §3.3、`U6` — Why：對照這個介面及其公開行為
    - `contracts/openapi.yaml` → `sendMessage`、`listMessages` — Why：對照這個介面及其公開行為
    - `ui/plan.md` → §3.3、`U5` — Why：對照這個介面及其公開行為

- [ ] T108 [US4] /tdd 重構 FE-07 檢查 `connect-four/frontend/e2e/chat.spec.js` 和本案例的實作差異，移除可證明的重複，重新執行測試。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：案例輸入、觀測、預期和意圖
    - `spec.md` → FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005 — Why：確認本案例的使用者需求

**Checkpoint**: 重新執行 US4 的測試組及 FE-07，確認狀態與範圍一致。

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T109 [非 TDD] 在 `connect-four/README.md` 記錄本機啟動、環境變數名稱、資料隔離、房碼玩法及常用測試命令。原因：交付使用說明。
  - **Must Read**
    - `plan.md` → 「Project Structure」 — Why：執行目錄及埠
    - `testplan.md` → 環境「資料庫環境」、「驗收環境」 — Why：隔離命令

- [ ] T110 [非 TDD] 在 `connect-four/backend` 執行 `mvn clean verify`。在 `connect-four/frontend` 執行 `npm run build`、`node --test test/*.test.js` 與 `npx playwright test`。核對 JaCoCo 與各組實際案例數。原因：最終回歸、覆蓋率及雙頁重跑。
  - **Must Read**
    - `testplan.md` → 測試組「前端畫面測試」、「後端 HTTP 測試」、「資料庫整合測試」 — Why：完整測試入口
    - `techstack.md` → 「技術堆疊總覽」 — Why：覆蓋率與工具

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3～7)**: 依 testplan.md「開發順序」循序進行：US1 → US2 → US5 → US3 → US4。
- **Polish (Final Phase)**: Depends on all user stories being complete

### User Story Dependencies

- **US1**：先建立雙席房間。
- **US2**：需要 US1 的空局。
- **US5**：原模式可獨立執行。
- **US3**：需要 US1、US2 的進行中對局。
- **US4**：需要 US1、US2、US3 驗證後的房間、棋局與恢復。

### Within Each User Story

- 同一個案例：紅燈 → 綠燈 → 重構，一定循序
- 下一個案例的紅燈，在上一個案例的重構完成後才開始
- 案例順序依 testplan.md：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證

### Parallel Opportunities

- 本輪依序執行。所有測試組可在各自隔離資料具備後獨立重跑。

---

## Implementation Strategy

### MVP First (開發順序 1 的 User Story)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all user stories)
3. Complete Phase 3: User Story 1（開發順序 1）
4. **STOP and VALIDATE**: 重跑 US1 開局旅程。
5. 在本機展示。

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → 本機展示房間開局。
3. Add User Story 2 → Test independently → 本機展示正式對戰。
4. Add User Story 5 → Test independently → 本機展示原有兩模式。
5. Add User Story 3 → Test independently → 本機展示重連及裁定。
6. Add User Story 4 → Test independently → 本機展示聊天。
7. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- 目前隔離根沒有現成的產品測試。首次執行已綠時，保留實際結果並使用案例的預期 Red 檢查辨識力。
- 同機與人機的已知流程由 US5 驗證。隔離根內沒有完整的舊模式來源。
