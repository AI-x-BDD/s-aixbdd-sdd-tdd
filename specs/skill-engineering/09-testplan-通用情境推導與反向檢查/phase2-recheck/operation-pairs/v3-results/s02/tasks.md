---

description: "Task list for 四子棋線上雙人對戰 implementation"
---

# Tasks: 四子棋線上雙人對戰 (Connect Four Online PvP)

**Input**: Design documents from `/specs/001-connect-four-online/`（依下方 Reference Loading Contract 按任務載入）

**Tests**: 依 `testplan.md` 開發。User Story Phase 中，testplan.md 的每個 TDD Slice 與 Acceptance Journey 拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例、環境設定與文件標成 `[非 TDD]`，並寫出原因。基準只有參考宣告，沒有可執行的既有測試。保留模式以 US1 的回歸案例固定公開行為。

**Organization**: User Story Phase 依 testplan.md「開發順序」排列（US1 → US2 → US3）。每個 Phase 內依 testplan.md 的案例順序分組：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證；組標題列出介面編號。每個任務下方以 Must Read／Optional 列出執行時要讀的文件部位。

## Reference Loading Contract

執行本檔的任務時，依下列規則載入 `/specs/001-connect-four-online/` 的文件：

1. 開工前只讀本檔，不預先讀 spec package 的其他文件。
2. 每個任務下方列出它的參考，分兩級：
   - **Must Read**：開始這個任務前一定要讀完的部位。
   - **Optional**：只在遇到該項 Why 描述的情況時才讀。
3. 每項參考寫成 `` `檔案` → 部位 — Why：理由 ``。Why 說明這個部位決定任務的哪一部分，讀的時候以它為重點。
4. 只讀列出的部位，不讀整份文件。部位以文件內可搜尋的識別字定位：
   - `testplan.md`：案例編號（例如 `BE-04`）、Fixture 名稱、「測試組」表的測試組名稱、「環境」段的項目名稱
   - `spec.md`：需求或驗收編號
   - `plan.md`：結構章節或介面 ID
   - `research.md`：決策標題
   - `contracts/openapi.yaml`：operationId 或 schema 名稱
   - `data/data-model.dbml`：Table 與 table.column
   - `ui/plan.md`：操作 ID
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

- `connect-four/backend/src/main` 和 `connect-four/backend/src/test`：後端及其測試。
- `connect-four/frontend/src` 和 `connect-four/frontend/tests`：Vue 畫面及其測試。
- MySQL 遷移在 `connect-four/backend/src/main/resources/db/migration`。

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 [非 TDD] 建立 `connect-four/backend/pom.xml`、`connect-four/backend/src/main/java/tw/connectfour/ConnectFourApplication.java`、`connect-four/frontend/package.json`、`connect-four/frontend/vite.config.js` 與 `connect-four/frontend/index.html`，設定 Java 25、Vue 3、Vite 7、Node 26 和選定依賴。執行 `npm install`、`npm run build` 與 `mvn -DskipTests package` 檢查基本入口。原因：工程骨架與依賴準備。
  - **Must Read**
    - `plan.md` → Source Code — Why：程式根與前後端入口位置
    - `research.md` → `## 1. 應用結構與原規則` — Why：受限版本與建置命令

- [ ] T002 [非 TDD] 建立 `connect-four/compose.yaml` 及 `connect-four/backend/src/main/resources/application-online.yml`，連接隔離或開發資料庫，採環境變數載入憑證，開發服務埠 8193、5193。先執行 Compose 設定檢查及健康確認。原因：啟動環境配置。
  - **Must Read**
    - `research.md` → `## 4. 測試、工具與隔離` — Why：設定、工具與初始化驗證命令
    - `testplan.md` → 環境「埠與頁面」 — Why：準備開發與隔離埠配置

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 只放測試與執行環境。連線池、錯誤回應格式等共用程式不在這裡預先寫，由第一個需要它的綠燈任務建立。

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T003 [非 TDD] 建立 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java` 與 `connect-four/frontend/playwright.config.js`，設定 MySQL Testcontainers、UTC 可控 Clock、固定先手以及 8194／5194 專用服務與獨立 context；核對 Java、Node 與 Chromium、測試資料庫健康與環境獨立啟停；確認前端 5194 與後端 8194 能提供 HTTP 回應。原因：驗證測試基礎設施。
  - **Must Read**
    - `testplan.md` → 環境「資料庫」、環境「埠與頁面」、環境「時間」、環境「先手」 — Why：建立隔離執行和可重現的邊界條件
    - `research.md` → `## 4. 測試、工具與隔離` — Why：設定 Testcontainers 與 Spring Boot 測試入口

**Checkpoint**: 測試環境就緒，可以開始第一個紅燈任務

---

## Phase 3: User Story 1 - 與朋友從建房玩到終局 (Priority: P1，開發順序 1) 🎯 MVP

**Goal**: 從入房到雙頁完成一局

**Independent Test**: 執行 testplan.md 的 FE-01。

### 資料庫（D1、D2）

- [ ] T004 [US1] /tdd 紅燈 DB-01：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 新增「保存房間和原席位」，以案例 ID 起頭確認可觀測的失敗（FR-001、FR-015）。
  - **Must Read**
    - `testplan.md` → DB-01 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「資料庫整合」 — Why：確定層級、測試入口及執行命令

- [ ] T005 [US1] /tdd 綠燈 DB-01：在 `connect-four/backend/src/main/resources/db/migration/V1__online_membership.sql`、`connect-four/backend/src/main/resources/db/migration/V2__online_presence.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「保存房間和原席位」，以案例的預期輸出及下列介面規格限定變更（FR-001、FR-015）。
  - **Must Read**
    - `testplan.md` → DB-01 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `data/data-model.dbml` → `Table online_rooms` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `Table online_room_members` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `online_rooms.status` — Why：定義房間初始和終態合法轉換；交易重播保持原結果
    - `data/data-model.dbml` → `online_room_members.active_seat` — Why：原色席位和有效席位一致，釋出後可再次分配
    - `data/data-model.dbml` → `online_room_members.assigned_seat` — Why：保留原色供棋局與訊息恢復
    - `data/data-model.dbml` → `Table online_room_presence` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `research.md` → `## 3. 持久化、競態與重啟` — Why：選擇同房列鎖、收據與原交易邊界

- [ ] T006 [US1] /tdd 重構 DB-01：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 與 `connect-four/backend/src/main/resources/db/migration/V1__online_membership.sql`、`connect-four/backend/src/main/resources/db/migration/V2__online_presence.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（FR-001、FR-015）。
  - **Must Read**
    - `testplan.md` → DB-01 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T007 [US1] /tdd 紅燈 DB-02：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 新增「兩個同時加入只取得一個座位」，以案例 ID 起頭確認可觀測的失敗（FR-002、FR-016）。
  - **Must Read**
    - `testplan.md` → DB-02 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「資料庫整合」 — Why：確定層級、測試入口及執行命令

- [ ] T008 [US1] /tdd 綠燈 DB-02：在 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「兩個同時加入只取得一個座位」，以案例的預期輸出及下列介面規格限定變更（FR-002、FR-016）。
  - **Must Read**
    - `testplan.md` → DB-02 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `data/data-model.dbml` → `Table online_rooms` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `Table online_room_members` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `online_rooms.status` — Why：定義房間初始和終態合法轉換；交易重播保持原結果
    - `data/data-model.dbml` → `online_room_members.active_seat` — Why：原色席位和有效席位一致，釋出後可再次分配
    - `data/data-model.dbml` → `online_room_members.assigned_seat` — Why：保留原色供棋局與訊息恢復
    - `research.md` → `## 3. 持久化、競態與重啟` — Why：選擇同房列鎖、收據與原交易邊界

- [ ] T009 [US1] /tdd 重構 DB-02：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（FR-002、FR-016）。
  - **Must Read**
    - `testplan.md` → DB-02 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T010 [US1] /tdd 紅燈 DB-03：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 新增「同一手同時送出只寫一筆」，以案例 ID 起頭確認可觀測的失敗（FR-005、FR-015、FR-016、SC-003）。
  - **Must Read**
    - `testplan.md` → DB-03 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「資料庫整合」 — Why：確定層級、測試入口及執行命令

- [ ] T011 [US1] /tdd 綠燈 DB-03：在 `connect-four/backend/src/main/resources/db/migration/V3__online_game.sql`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「同一手同時送出只寫一筆」，以案例的預期輸出及下列介面規格限定變更（FR-005、FR-015、FR-016、SC-003）。
  - **Must Read**
    - `testplan.md` → DB-03 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `data/data-model.dbml` → `Table online_games` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `Table online_moves` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `online_games.result` — Why：定義棋局終態與須具勝方的組合
    - `data/data-model.dbml` → `online_games.winner_member_id` — Why：在有勝方和無勝方的終態檢查成員綁定
    - `data/data-model.dbml` → `online_moves.turn_number` — Why：以連續手數與複合唯一性限制棋步
    - `data/data-model.dbml` → `online_moves.column_number` — Why：只允許棋盤實際存在的七欄
    - `data/data-model.dbml` → `Table online_rooms` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `Table online_room_members` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `online_rooms.status` — Why：定義房間初始和終態合法轉換；交易重播保持原結果
    - `data/data-model.dbml` → `online_room_members.active_seat` — Why：原色席位和有效席位一致，釋出後可再次分配
    - `data/data-model.dbml` → `online_room_members.assigned_seat` — Why：保留原色供棋局與訊息恢復
    - `research.md` → `## 3. 持久化、競態與重啟` — Why：選擇同房列鎖、收據與原交易邊界

- [ ] T012 [US1] /tdd 重構 DB-03：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 與 `connect-four/backend/src/main/resources/db/migration/V3__online_game.sql`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（FR-005、FR-015、FR-016、SC-003）。
  - **Must Read**
    - `testplan.md` → DB-03 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

### 後端（B1、B2、B3）

- [ ] T013 [US1] /tdd 紅燈 BE-01：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「建房與加入可取得房碼和各自席位」，以案例 ID 起頭確認可觀測的失敗（US1-1、FR-001）。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T014 [US1] /tdd 綠燈 BE-01：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「建房與加入可取得房碼和各自席位」，以案例的預期輸出及下列介面規格限定變更（US1-1、FR-001）。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `createRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `contracts/openapi.yaml` → `joinRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T015 [US1] /tdd 重構 BE-01：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-1、FR-001）。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T016 [US1] /tdd 紅燈 BE-02：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「同一加入操作重送保留同一席位」，以案例 ID 起頭確認可觀測的失敗（FR-002、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T017 [US1] /tdd 綠燈 BE-02：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「同一加入操作重送保留同一席位」，以案例的預期輸出及下列介面規格限定變更（FR-002、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `joinRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T018 [US1] /tdd 重構 BE-02：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（FR-002、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T019 [US1] /tdd 紅燈 BE-03：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「不存在和滿房各回可辨識錯誤」，以案例 ID 起頭確認可觀測的失敗（US1-2、FR-002）。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T020 [US1] /tdd 綠燈 BE-03：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「不存在和滿房各回可辨識錯誤」，以案例的預期輸出及下列介面規格限定變更（US1-2、FR-002）。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `joinRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T021 [US1] /tdd 重構 BE-03：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-2、FR-002）。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T022 [US1] /tdd 紅燈 BE-04：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「兩人準備只建立一局且接受兩種先手抽籤」，以案例 ID 起頭確認可觀測的失敗（US1-3、FR-003、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T023 [US1] /tdd 綠燈 BE-04：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「兩人準備只建立一局且接受兩種先手抽籤」，以案例的預期輸出及下列介面規格限定變更（US1-3、FR-003、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `markReady` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T024 [US1] /tdd 重構 BE-04：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-3、FR-003、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T025 [US1] /tdd 紅燈 BE-05：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「合法落子落到底格並換手」，以案例 ID 起頭確認可觀測的失敗（US1-4、FR-004、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T026 [US1] /tdd 綠燈 BE-05：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「合法落子落到底格並換手」，以案例的預期輸出及下列介面規格限定變更（US1-4、FR-004、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T027 [US1] /tdd 重構 BE-05：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-4、FR-004、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T028 [US1] /tdd 紅燈 BE-06：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「錯誤玩家必須拒絕落子」，以案例 ID 起頭確認可觀測的失敗（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T029 [US1] /tdd 綠燈 BE-06：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「錯誤玩家必須拒絕落子」，以案例的預期輸出及下列介面規格限定變更（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T030 [US1] /tdd 重構 BE-06：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T031 [US1] /tdd 紅燈 BE-07：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「錯誤手數必須拒絕落子」，以案例 ID 起頭確認可觀測的失敗（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T032 [US1] /tdd 綠燈 BE-07：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「錯誤手數必須拒絕落子」，以案例的預期輸出及下列介面規格限定變更（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T033 [US1] /tdd 重構 BE-07：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T034 [US1] /tdd 紅燈 BE-08：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「滿欄必須拒絕落子」，以案例 ID 起頭確認可觀測的失敗（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T035 [US1] /tdd 綠燈 BE-08：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「滿欄必須拒絕落子」，以案例的預期輸出及下列介面規格限定變更（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T036 [US1] /tdd 重構 BE-08：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T037 [US1] /tdd 紅燈 BE-09：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「越界必須拒絕落子」，以案例 ID 起頭確認可觀測的失敗（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T038 [US1] /tdd 綠燈 BE-09：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「越界必須拒絕落子」，以案例的預期輸出及下列介面規格限定變更（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T039 [US1] /tdd 重構 BE-09：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T040 [US1] /tdd 紅燈 BE-10：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「終局後必須拒絕落子」，以案例 ID 起頭確認可觀測的失敗（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T041 [US1] /tdd 綠燈 BE-10：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「終局後必須拒絕落子」，以案例的預期輸出及下列介面規格限定變更（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T042 [US1] /tdd 重構 BE-10：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-5、FR-005）。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T043 [US1] /tdd 紅燈 BE-11：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「直連判勝」，以案例 ID 起頭確認可觀測的失敗（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T044 [US1] /tdd 綠燈 BE-11：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「直連判勝」，以案例的預期輸出及下列介面規格限定變更（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T045 [US1] /tdd 重構 BE-11：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T046 [US1] /tdd 紅燈 BE-12：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「橫連判勝」，以案例 ID 起頭確認可觀測的失敗（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T047 [US1] /tdd 綠燈 BE-12：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「橫連判勝」，以案例的預期輸出及下列介面規格限定變更（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T048 [US1] /tdd 重構 BE-12：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T049 [US1] /tdd 紅燈 BE-13：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「斜向左低右高判勝」，以案例 ID 起頭確認可觀測的失敗（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T050 [US1] /tdd 綠燈 BE-13：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「斜向左低右高判勝」，以案例的預期輸出及下列介面規格限定變更（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T051 [US1] /tdd 重構 BE-13：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T052 [US1] /tdd 紅燈 BE-14：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「斜向左高右低判勝」，以案例 ID 起頭確認可觀測的失敗（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T053 [US1] /tdd 綠燈 BE-14：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「斜向左高右低判勝」，以案例的預期輸出及下列介面規格限定變更（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T054 [US1] /tdd 重構 BE-14：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T055 [US1] /tdd 紅燈 BE-15：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「滿盤無連四判和」，以案例 ID 起頭確認可觀測的失敗（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T056 [US1] /tdd 綠燈 BE-15：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「滿盤無連四判和」，以案例的預期輸出及下列介面規格限定變更（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T057 [US1] /tdd 重構 BE-15：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T058 [US1] /tdd 紅燈 BE-16：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「最後一格同時連四仍判勝」，以案例 ID 起頭確認可觀測的失敗（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T059 [US1] /tdd 綠燈 BE-16：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「最後一格同時連四仍判勝」，以案例的預期輸出及下列介面規格限定變更（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T060 [US1] /tdd 重構 BE-16：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-6、FR-006）。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T061 [US1] /tdd 紅燈 BE-17：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「等候房離開清除準備並可補位」，以案例 ID 起頭確認可觀測的失敗（US1-7、FR-007、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T062 [US1] /tdd 綠燈 BE-17：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「等候房離開清除準備並可補位」，以案例的預期輸出及下列介面規格限定變更（US1-7、FR-007、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `leaveRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `contracts/openapi.yaml` → `joinRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T063 [US1] /tdd 重構 BE-17：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-7、FR-007、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T064 [US1] /tdd 紅燈 BE-18：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「最後一人離開後舊房碼失效」，以案例 ID 起頭確認可觀測的失敗（US1-2、US1-7、FR-002、FR-007）。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T065 [US1] /tdd 綠燈 BE-18：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「最後一人離開後舊房碼失效」，以案例的預期輸出及下列介面規格限定變更（US1-2、US1-7、FR-002、FR-007）。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `leaveRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `contracts/openapi.yaml` → `joinRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T066 [US1] /tdd 重構 BE-18：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-2、US1-7、FR-002、FR-007）。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T067 [US1] /tdd 紅燈 BE-19：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 新增「拒絕跨房身份與收據錯用」，以案例 ID 起頭確認可觀測的失敗（FR-016）。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T068 [US1] /tdd 綠燈 BE-19：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「拒絕跨房身份與收據錯用」，以案例的預期輸出及下列介面規格限定變更（FR-016）。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `markReady` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `contracts/openapi.yaml` → `leaveRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T069 [US1] /tdd 重構 BE-19：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（FR-016）。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

### Acceptance Journey（F1、F2）

- [ ] T070 [US1] /tdd 紅燈 FE-01：在 `connect-four/frontend/tests/e2e/online-game.spec.js` 新增「雙頁邀請並下完七手直連」，以案例 ID 起頭確認可觀測的失敗（US1-1、US1-3、US1-4、US1-6、FR-001、FR-003、FR-004、FR-006、SC-001）。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「前端畫面」 — Why：確定層級、測試入口及執行命令

- [ ] T071 [US1] /tdd 綠燈 FE-01：在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/online/roomState.js`、`connect-four/frontend/src/online/roomClient.js` 實作「雙頁邀請並下完七手直連」，以案例的預期輸出及下列介面規格限定變更（US1-1、US1-3、US1-4、US1-6、FR-001、FR-003、FR-004、FR-006、SC-001）。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `ui/plan.md` → `O1` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `ui/plan.md` → `O2` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `research.md` → `## 2. 房間同步與授權` — Why：以同房版本維持畫面、分頁憑證和同步行為

- [ ] T072 [US1] /tdd 重構 FE-01：整理 `connect-four/frontend/tests/e2e/online-game.spec.js` 與 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/online/roomState.js`、`connect-four/frontend/src/online/roomClient.js` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-1、US1-3、US1-4、US1-6、FR-001、FR-003、FR-004、FR-006、SC-001）。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

### 前端（F1、F2）

- [ ] T073 [US1] /tdd 紅燈 FE-02：在 `connect-four/frontend/tests/unit/online-room-state.test.js` 新增「拒絕晚到舊盤」，以案例 ID 起頭確認可觀測的失敗（US1-4、FR-004）。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「前端狀態」 — Why：確定層級、測試入口及執行命令

- [ ] T074 [US1] /tdd 綠燈 FE-02：在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/online/roomState.js`、`connect-four/frontend/src/online/roomClient.js` 實作「拒絕晚到舊盤」，以案例的預期輸出及下列介面規格限定變更（US1-4、FR-004）。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `ui/plan.md` → `O2` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `research.md` → `## 2. 房間同步與授權` — Why：以同房版本維持畫面、分頁憑證和同步行為

- [ ] T075 [US1] /tdd 重構 FE-02：整理 `connect-four/frontend/tests/unit/online-room-state.test.js` 與 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/online/roomState.js`、`connect-four/frontend/src/online/roomClient.js` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-4、FR-004）。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T076 [US1] /tdd 紅燈 FE-03：在 `connect-four/frontend/tests/e2e/online-game.spec.js` 新增「保留同機雙人與人機入口」，以案例 ID 起頭確認可觀測的失敗（US1-8、FR-017）。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「前端畫面」 — Why：確定層級、測試入口及執行命令

- [ ] T077 [US1] /tdd 綠燈 FE-03：在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/views/LocalGameView.vue`、`connect-four/backend/src/main/java/tw/connectfour/domain/ConnectFour.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/ConnectFourBot.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/LocalGameController.java` 實作「保留同機雙人與人機入口」，以案例的預期輸出及下列介面規格限定變更（US1-8、FR-017）。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `ui/plan.md` → `O1` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `research.md` → `## 2. 房間同步與授權` — Why：以同房版本維持畫面、分頁憑證和同步行為
    - `ui/plan.md` → `O5` — Why：決定同機及人機開始與棋盤行為

- [ ] T078 [US1] /tdd 重構 FE-03：整理 `connect-four/frontend/tests/e2e/online-game.spec.js` 與 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/views/LocalGameView.vue`、`connect-four/backend/src/main/java/tw/connectfour/domain/ConnectFour.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/ConnectFourBot.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/LocalGameController.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-8、FR-017）。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T079 [US1] /tdd 紅燈 FE-04：在 `connect-four/frontend/tests/e2e/online-game.spec.js` 新增「線上棋面呈現指定視覺」，以案例 ID 起頭確認可觀測的失敗（US1-8、FR-018）。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「前端畫面」 — Why：確定層級、測試入口及執行命令

- [ ] T080 [US1] /tdd 綠燈 FE-04：在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/online/roomState.js`、`connect-four/frontend/src/online/roomClient.js` 實作「線上棋面呈現指定視覺」，以案例的預期輸出及下列介面規格限定變更（US1-8、FR-018）。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `ui/plan.md` → `O1` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `ui/plan.md` → `O2` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `research.md` → `## 2. 房間同步與授權` — Why：以同房版本維持畫面、分頁憑證和同步行為

- [ ] T081 [US1] /tdd 重構 FE-04：整理 `connect-four/frontend/tests/e2e/online-game.spec.js` 與 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/online/roomState.js`、`connect-four/frontend/src/online/roomClient.js` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US1-8、FR-018）。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

### NFR 驗證（B3、F2）

- [ ] T082 [US1] [非 TDD] NV-01 在 `connect-four/frontend/tests/e2e/online-sync.nfr.spec.js` 以實際雙前景頁面量測 HTTP 回應至對手落子及回合更新，保存 10 輪數值（NFR-001、SC-002）。原因：在真前景頁面量端到端延遲。
  - **Must Read**
    - `testplan.md` → NV-01 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 環境「同步量測」 — Why：執行環境、重複次數與單調計時

**Checkpoint**: 兩模式回歸通過、雙頁同盤完成、同步量測每輪符合 2 秒。

---

## Phase 4: User Story 2 - 離線後在期限內續局 (Priority: P2，開發順序 2)

**Goal**: 用原席位續局與確定逾時結果

**Independent Test**: 執行 testplan.md 的 FE-05。

### 資料庫（D3）

- [ ] T083 [US2] /tdd 紅燈 DB-04：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceStoreIT.java` 新增「最後在線時間可跨連線讀回」，以案例 ID 起頭確認可觀測的失敗（FR-009、FR-011、FR-015）。
  - **Must Read**
    - `testplan.md` → DB-04 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「資料庫整合」 — Why：確定層級、測試入口及執行命令

- [ ] T084 [US2] /tdd 綠燈 DB-04：在 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「最後在線時間可跨連線讀回」，以案例的預期輸出及下列介面規格限定變更（FR-009、FR-011、FR-015）。
  - **Must Read**
    - `testplan.md` → DB-04 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `data/data-model.dbml` → `Table online_room_presence` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `research.md` → `## 3. 持久化、競態與重啟` — Why：選擇同房列鎖、收據與原交易邊界

- [ ] T085 [US2] /tdd 重構 DB-04：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceStoreIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（FR-009、FR-011、FR-015）。
  - **Must Read**
    - `testplan.md` → DB-04 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

### 後端（B2、B3）

- [ ] T086 [US2] /tdd 紅燈 BE-20：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceHttpIT.java` 新增「主動離開立即判對手勝且終局只一次」，以案例 ID 起頭確認可觀測的失敗（US2-1、FR-008、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T087 [US2] /tdd 綠燈 BE-20：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 實作「主動離開立即判對手勝且終局只一次」，以案例的預期輸出及下列介面規格限定變更（US2-1、FR-008、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `leaveRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T088 [US2] /tdd 重構 BE-20：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US2-1、FR-008、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T089 [US2] /tdd 紅燈 BE-21：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceHttpIT.java` 新增「5 秒邊界暫停並拒絕落子」，以案例 ID 起頭確認可觀測的失敗（US2-2、FR-009）。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T090 [US2] /tdd 綠燈 BE-21：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 實作「5 秒邊界暫停並拒絕落子」，以案例的預期輸出及下列介面規格限定變更（US2-2、FR-009）。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `syncRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `contracts/openapi.yaml` → `playMove` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T091 [US2] /tdd 重構 BE-21：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US2-2、FR-009）。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T092 [US2] /tdd 紅燈 BE-22：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceHttpIT.java` 新增「未滿 30 秒以原身分重啟續局」，以案例 ID 起頭確認可觀測的失敗（US2-3、FR-010、FR-011、FR-015）。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T093 [US2] /tdd 綠燈 BE-22：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 實作「未滿 30 秒以原身分重啟續局」，以案例的預期輸出及下列介面規格限定變更（US2-3、FR-010、FR-011、FR-015）。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `syncRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T094 [US2] /tdd 重構 BE-22：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US2-3、FR-010、FR-011、FR-015）。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T095 [US2] /tdd 紅燈 BE-23：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceHttpIT.java` 新增「逾期但對手仍在線時判對手勝」，以案例 ID 起頭確認可觀測的失敗（US2-4、FR-010、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-23 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T096 [US2] /tdd 綠燈 BE-23：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 實作「逾期但對手仍在線時判對手勝」，以案例的預期輸出及下列介面規格限定變更（US2-4、FR-010、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-23 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `syncRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T097 [US2] /tdd 重構 BE-23：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US2-4、FR-010、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-23 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T098 [US2] /tdd 紅燈 BE-24：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceHttpIT.java` 新增「一人過期但另一人未返仍等候」，以案例 ID 起頭確認可觀測的失敗（US2-4、FR-010）。
  - **Must Read**
    - `testplan.md` → BE-24 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T099 [US2] /tdd 綠燈 BE-24：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 實作「一人過期但另一人未返仍等候」，以案例的預期輸出及下列介面規格限定變更（US2-4、FR-010）。
  - **Must Read**
    - `testplan.md` → BE-24 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `syncRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T100 [US2] /tdd 重構 BE-24：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US2-4、FR-010）。
  - **Must Read**
    - `testplan.md` → BE-24 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T101 [US2] /tdd 紅燈 BE-25：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceHttpIT.java` 新增「兩位逾期則作廢」，以案例 ID 起頭確認可觀測的失敗（US2-4、FR-010、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-25 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T102 [US2] /tdd 綠燈 BE-25：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 實作「兩位逾期則作廢」，以案例的預期輸出及下列介面規格限定變更（US2-4、FR-010、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-25 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `syncRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T103 [US2] /tdd 重構 BE-25：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlinePresenceHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US2-4、FR-010、FR-016）。
  - **Must Read**
    - `testplan.md` → BE-25 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

### Acceptance Journey（F2、F3）

- [ ] T104 [US2] /tdd 紅燈 FE-05：在 `connect-four/frontend/tests/e2e/online-reconnect.spec.js` 新增「網路中斷後原頁面續局」，以案例 ID 起頭確認可觀測的失敗（US2-2、US2-3、FR-009、FR-010、FR-011、FR-015）。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「前端畫面」 — Why：確定層級、測試入口及執行命令

- [ ] T105 [US2] /tdd 綠燈 FE-05：在 `connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/online/roomState.js`、`connect-four/frontend/src/online/roomClient.js` 實作「網路中斷後原頁面續局」，以案例的預期輸出及下列介面規格限定變更（US2-2、US2-3、FR-009、FR-010、FR-011、FR-015）。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `ui/plan.md` → `O3` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `ui/plan.md` → `O2` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `research.md` → `## 2. 房間同步與授權` — Why：以同房版本維持畫面、分頁憑證和同步行為

- [ ] T106 [US2] /tdd 重構 FE-05：整理 `connect-four/frontend/tests/e2e/online-reconnect.spec.js` 與 `connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/online/roomState.js`、`connect-four/frontend/src/online/roomClient.js` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US2-2、US2-3、FR-009、FR-010、FR-011、FR-015）。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

### 前端（F2、F3）

- [ ] T107 [US2] /tdd 紅燈 FE-06：在 `connect-four/frontend/tests/unit/online-room-state.test.js` 新增「離線狀態停用欄位」，以案例 ID 起頭確認可觀測的失敗（US2-2、FR-009）。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「前端狀態」 — Why：確定層級、測試入口及執行命令

- [ ] T108 [US2] /tdd 綠燈 FE-06：在 `connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/online/roomState.js`、`connect-four/frontend/src/online/roomClient.js` 實作「離線狀態停用欄位」，以案例的預期輸出及下列介面規格限定變更（US2-2、FR-009）。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `ui/plan.md` → `O3` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `ui/plan.md` → `O2` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `research.md` → `## 2. 房間同步與授權` — Why：以同房版本維持畫面、分頁憑證和同步行為

- [ ] T109 [US2] /tdd 重構 FE-06：整理 `connect-four/frontend/tests/unit/online-room-state.test.js` 與 `connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/online/roomState.js`、`connect-four/frontend/src/online/roomClient.js` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US2-2、FR-009）。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

**Checkpoint**: 暫離、重啟續局及到期裁定均通過。

---

## Phase 5: User Story 3 - 在同一房間交換訊息 (Priority: P3，開發順序 3)

**Goal**: 在同房交換並恢復有序純文字

**Independent Test**: 執行 testplan.md 的 FE-07。

### 資料庫（D1、D4）

- [ ] T110 [US3] /tdd 紅燈 DB-05：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineMessageStoreIT.java` 新增「訊息依序保存且相同操作只新增一次」，以案例 ID 起頭確認可觀測的失敗（FR-012、FR-015、FR-016）。
  - **Must Read**
    - `testplan.md` → DB-05 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「資料庫整合」 — Why：確定層級、測試入口及執行命令

- [ ] T111 [US3] /tdd 綠燈 DB-05：在 `connect-four/backend/src/main/resources/db/migration/V4__online_messages.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「訊息依序保存且相同操作只新增一次」，以案例的預期輸出及下列介面規格限定變更（FR-012、FR-015、FR-016）。
  - **Must Read**
    - `testplan.md` → DB-05 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `data/data-model.dbml` → `Table online_messages` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `online_messages.message_text` — Why：保留純文字並限制非空白及 100 個碼位
    - `data/data-model.dbml` → `Table online_rooms` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `Table online_room_members` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：遷移與交易寫入使用實際欄位、索引、外鍵與預設
    - `data/data-model.dbml` → `online_rooms.status` — Why：定義房間初始和終態合法轉換；交易重播保持原結果
    - `data/data-model.dbml` → `online_room_members.active_seat` — Why：原色席位和有效席位一致，釋出後可再次分配
    - `data/data-model.dbml` → `online_room_members.assigned_seat` — Why：保留原色供棋局與訊息恢復
    - `research.md` → `## 3. 持久化、競態與重啟` — Why：選擇同房列鎖、收據與原交易邊界

- [ ] T112 [US3] /tdd 重構 DB-05：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineMessageStoreIT.java` 與 `connect-four/backend/src/main/resources/db/migration/V4__online_messages.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（FR-012、FR-015、FR-016）。
  - **Must Read**
    - `testplan.md` → DB-05 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

### 後端（B3、B4）

- [ ] T113 [US3] /tdd 紅燈 BE-26：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineMessageHttpIT.java` 新增「拒絕房外讀取與傳送」，以案例 ID 起頭確認可觀測的失敗（US3-2、FR-013、FR-016、SC-005）。
  - **Must Read**
    - `testplan.md` → BE-26 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T114 [US3] /tdd 綠燈 BE-26：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「拒絕房外讀取與傳送」，以案例的預期輸出及下列介面規格限定變更（US3-2、FR-013、FR-016、SC-005）。
  - **Must Read**
    - `testplan.md` → BE-26 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `sendMessage` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `contracts/openapi.yaml` → `listMessages` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `contracts/openapi.yaml` → `syncRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_messages` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T115 [US3] /tdd 重構 BE-26：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineMessageHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US3-2、FR-013、FR-016、SC-005）。
  - **Must Read**
    - `testplan.md` → BE-26 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T116 [US3] /tdd 紅燈 BE-27：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineMessageHttpIT.java` 新增「拒絕空白和 101 字並接受 100 字」，以案例 ID 起頭確認可觀測的失敗（US3-2、FR-013）。
  - **Must Read**
    - `testplan.md` → BE-27 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T117 [US3] /tdd 綠燈 BE-27：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「拒絕空白和 101 字並接受 100 字」，以案例的預期輸出及下列介面規格限定變更（US3-2、FR-013）。
  - **Must Read**
    - `testplan.md` → BE-27 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `sendMessage` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_messages` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T118 [US3] /tdd 重構 BE-27：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineMessageHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US3-2、FR-013）。
  - **Must Read**
    - `testplan.md` → BE-27 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T119 [US3] /tdd 紅燈 BE-28：在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineMessageHttpIT.java` 新增「同房訊息與棋局在服務重啟後一起恢復」，以案例 ID 起頭確認可觀測的失敗（US3-1、FR-011、FR-012、FR-015、SC-004）。
  - **Must Read**
    - `testplan.md` → BE-28 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「後端 HTTP」 — Why：確定層級、測試入口及執行命令

- [ ] T120 [US3] /tdd 綠燈 BE-28：在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 實作「同房訊息與棋局在服務重啟後一起恢復」，以案例的預期輸出及下列介面規格限定變更（US3-1、FR-011、FR-012、FR-015、SC-004）。
  - **Must Read**
    - `testplan.md` → BE-28 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `contracts/openapi.yaml` → `sendMessage` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `contracts/openapi.yaml` → `listMessages` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `contracts/openapi.yaml` → `syncRoom` — Why：定義 HTTP 方法、憑證、回應欄位與拒絕結果
    - `data/data-model.dbml` → `Table online_messages` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_rooms` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_members` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_operation_receipts` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_room_presence` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_games` — Why：實作交易、持久資料與權限來源
    - `data/data-model.dbml` → `Table online_moves` — Why：實作交易、持久資料與權限來源
    - `research.md` → `## 2. 房間同步與授權` — Why：決定線上同步的節奏、分頁憑證及版本控制

- [ ] T121 [US3] /tdd 重構 BE-28：整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineMessageHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US3-1、FR-011、FR-012、FR-015、SC-004）。
  - **Must Read**
    - `testplan.md` → BE-28 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

### Acceptance Journey（F3、F4）

- [ ] T122 [US3] /tdd 紅燈 FE-07：在 `connect-four/frontend/tests/e2e/online-chat.spec.js` 新增「雙頁聊天與原分頁恢復」，以案例 ID 起頭確認可觀測的失敗（US3-1、FR-012、FR-015、SC-004、SC-005）。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「前端畫面」 — Why：確定層級、測試入口及執行命令

- [ ] T123 [US3] /tdd 綠燈 FE-07：在 `connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/components/OnlineChat.vue`、`connect-four/frontend/src/online/roomClient.js` 實作「雙頁聊天與原分頁恢復」，以案例的預期輸出及下列介面規格限定變更（US3-1、FR-012、FR-015、SC-004、SC-005）。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `ui/plan.md` → `O4` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `ui/plan.md` → `O3` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `research.md` → `## 2. 房間同步與授權` — Why：以同房版本維持畫面、分頁憑證和同步行為

- [ ] T124 [US3] /tdd 重構 FE-07：整理 `connect-four/frontend/tests/e2e/online-chat.spec.js` 與 `connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/components/OnlineChat.vue`、`connect-four/frontend/src/online/roomClient.js` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US3-1、FR-012、FR-015、SC-004、SC-005）。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

### 前端（F4）

- [ ] T125 [US3] /tdd 紅燈 FE-08：在 `connect-four/frontend/tests/e2e/online-chat.spec.js` 新增「把訊息保留成純文字」，以案例 ID 起頭確認可觀測的失敗（US3-3、FR-014）。
  - **Must Read**
    - `testplan.md` → FE-08 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「前端畫面」 — Why：確定層級、測試入口及執行命令

- [ ] T126 [US3] /tdd 綠燈 FE-08：在 `connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/components/OnlineChat.vue`、`connect-four/frontend/src/online/roomClient.js` 實作「把訊息保留成純文字」，以案例的預期輸出及下列介面規格限定變更（US3-3、FR-014）。
  - **Must Read**
    - `testplan.md` → FE-08 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `ui/plan.md` → `O4` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `research.md` → `## 2. 房間同步與授權` — Why：以同房版本維持畫面、分頁憑證和同步行為

- [ ] T127 [US3] /tdd 重構 FE-08：整理 `connect-four/frontend/tests/e2e/online-chat.spec.js` 與 `connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/components/OnlineChat.vue`、`connect-four/frontend/src/online/roomClient.js` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US3-3、FR-014）。
  - **Must Read**
    - `testplan.md` → FE-08 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

- [ ] T128 [US3] /tdd 紅燈 FE-09：在 `connect-four/frontend/tests/e2e/online-chat.spec.js` 新增「聊天錯誤保留原內容與可理解提示」，以案例 ID 起頭確認可觀測的失敗（US3-2、FR-013）。
  - **Must Read**
    - `testplan.md` → FE-09 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `testplan.md` → 測試組「前端畫面」 — Why：確定層級、測試入口及執行命令

- [ ] T129 [US3] /tdd 綠燈 FE-09：在 `connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/components/OnlineChat.vue`、`connect-four/frontend/src/online/roomClient.js` 實作「聊天錯誤保留原內容與可理解提示」，以案例的預期輸出及下列介面規格限定變更（US3-2、FR-013）。
  - **Must Read**
    - `testplan.md` → FE-09 — Why：執行此案例的 seam、前置、獨立斷言與辨識力
    - `ui/plan.md` → `O4` — Why：定義對應畫面狀態、可操作控制與錯誤回饋
    - `research.md` → `## 2. 房間同步與授權` — Why：以同房版本維持畫面、分頁憑證和同步行為

- [ ] T130 [US3] /tdd 重構 FE-09：整理 `connect-four/frontend/tests/e2e/online-chat.spec.js` 與 `connect-four/frontend/src/views/OnlineRoomView.vue`、`connect-four/frontend/src/components/OnlineChat.vue`、`connect-four/frontend/src/online/roomClient.js` 中本案例修改的部分，回跑同層測試，保留其觀測與斷言（US3-2、FR-013）。
  - **Must Read**
    - `testplan.md` → FE-09 — Why：執行此案例的 seam、前置、獨立斷言與辨識力

**Checkpoint**: 兩房授權隔離、重送與順序驗證均通過。

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T131 [非 TDD] 在 `connect-four/backend` 回跑 Maven verify 與檢查 JaCoCo，於 `connect-four/frontend` 回跑建置、Node 測試、Playwright 與雙頁量測，核對所有測試數及本機服務隔離。原因：跨故事回歸與證據蒐集。
  - **Must Read**
    - `testplan.md` → 測試組「後端 HTTP」、測試組「資料庫整合」、測試組「前端畫面」、測試組「前端狀態」 — Why：列出被驗證的入口與執行命令
    - `testplan.md` → 環境「同步量測」 — Why：確定本機 NFR 執行條件

- [ ] T132 [非 TDD] 整理 `connect-four/README.md` 的本機啟動、雙頁邀請、測試及版本指令。原因：提供可重現交接。
  - **Must Read**
    - `research.md` → `## 1. 應用結構與原規則` — Why：核對工具版本及應用路徑
    - `testplan.md` → 環境「埠與頁面」 — Why：列出開發、測試埠與資料隔離

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3～5)**: 依 testplan.md「開發順序」循序進行：US1 → US2 → US3。完成根會提供可獨立重建的後續夾具。
- **Polish (Final Phase)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1，開發順序 1)**: 建立房與棋局。
- **User Story 2 (P2，開發順序 2)**: 使用 US1 的已確認行為。建立有已確認棋步的對局。
- **User Story 3 (P3，開發順序 3)**: 使用 US1 的已確認行為。建立已授權的房間和棋局。

### Within Each User Story

- 同一個案例：紅燈 → 綠燈 → 重構，一定循序
- 下一個案例的紅燈，在上一個案例的重構完成後才開始
- 案例順序依 testplan.md：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證

### Parallel Opportunities

- 本輪任務保持文件內順序。每一案例的重構完成後再進入下一案例。

---

## Implementation Strategy

### MVP First (開發順序 1 的 User Story)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1（開發順序 1）
4. **STOP and VALIDATE**: 兩頁建立同一房並完成 7 手直連四。
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP：從入房到雙頁完成一局)
3. Add User Story 2 → Test independently → Deploy/Demo（用原席位續局與確定逾時結果）
4. Add User Story 3 → Test independently → Deploy/Demo（在同房交換並恢復有序純文字）
5. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Demo 只在本機。Workflow 限制適用於各 Phase，驗證後記錄本機證據。
- 本次規劃沒有待確認的上游介面。
