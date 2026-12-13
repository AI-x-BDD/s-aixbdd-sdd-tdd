---

description: "四子棋線上雙人對戰實作任務清單"
---

# Tasks: 四子棋線上雙人對戰 (Connect Four Online PvP)

**Input**: 設計文件取自 `/specs/006-connect-four-online-pvp/`（依下方 Reference Loading Contract 按任務載入）

**Tests**: 依 `testplan.md` 開發。User Story Phase 中，testplan.md 的每個 TDD Slice 與 Acceptance Journey 拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例、環境設定與文件標成 `[非 TDD]`，並寫出原因。線上模式新增獨立入口與測試檔。現有模式的名稱、落子行為與回應維持原合約。若實作後證實有既有測試依賴的行為變動，先修正規格，再在同一 Phase 排入明確的相依測試更新。Polish 重跑原套件作回歸。所有新測試名稱以案例編號開頭，程式註解採臺灣繁體中文。

**Organization**: User Story Phase 依 testplan.md「開發順序」排列（US1 → US2 → US3）。每個 Phase 內依 testplan.md 的案例順序分組：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證；組標題列出介面編號。每個任務下方以 Must Read／Optional 列出執行時要讀的文件部位。

## Reference Loading Contract

執行本檔的任務時，依下列規則載入 `/specs/006-connect-four-online-pvp/` 的文件：

1. 開工前只讀本檔，不預先讀 spec package 的其他文件。
2. 每個任務下方列出它的參考，分兩級：
   - **Must Read**：開始這個任務前一定要讀完的部位。
   - **Optional**：只在遇到該項 Why 描述的情況時才讀。
3. 每項參考寫成 `` `檔案` → 部位 — Why：理由 ``。Why 說明這個部位決定任務的哪一部分，讀的時候以它為重點。
4. 只讀列出的部位，不讀整份文件。部位以文件內可搜尋的識別字定位：
   - `testplan.md`：案例編號（例如 `BE-04`）、Fixture 名稱、「測試組」表的測試組名稱、「環境」段的項目名稱
   - `spec.md`：FR、NFR、SC、US 驗收情境。
   - `plan.md`：Source Code 與系統介面盤點。
   - `research.md`、`techstack.md`：技術決策的 § 編號與堆疊表。
   - `contracts/openapi.yaml`：operationId、schema。
   - `data/data-model.dbml`：Table、Enum、Ref、受約束的 table.column。
   - `ui/plan.md`：操作、狀態及錯誤回饋的 § 編號。
5. 部位內有 `$ref` 或引用其他部位時，順著讀到被引用的部位。
6. Must Read 與任務描述矛盾時，停下來回報，不自行決定。
7. 讀完 Must Read 與 Optional 仍缺資訊時，回報缺少什麼，不為了補資訊讀完整份文件。

## Format: `[ID] [P?] [Story] 步驟 Description`

- **[P]**: 任務修改不同檔案且彼此沒有相依關係時，可平行執行。
- **[Story]**: 標示任務所屬的使用者故事，例如 US1、US2、US3。
- **步驟**：每個任務恰好一個：
  - `/tdd 紅燈 <案例編號>`：只寫這個案例的測試，執行後確認失敗原因是行為尚不存在。不寫實作，只允許加入沒有行為的空殼。
  - `/tdd 綠燈 <案例編號>`：只寫讓這個案例通過的最少實作，全部測試通過。TDD Slice 在本步驟做意圖驗證；Acceptance Journey 在本步驟逐步推進。
  - `/tdd 重構 <案例編號>`：整理本案例紅燈與綠燈修改的程式與測試，不改變行為，全部測試保持通過。沒有東西要整理時，寫明「沒有修改」並打勾。
  - `[非 TDD]`：不呼叫 `tdd`。描述最後寫「原因：…」。
- 同一個案例的紅燈、綠燈、重構任務一定相鄰，依序執行，不標 [P]。
- 綠燈任務寫出要修改的實作檔。第一次需要共用程式（連線池、錯誤回應格式）的綠燈任務，在描述中寫出要一併建立的共用檔。
- 在任務說明中列出完整的檔案路徑。

## Path Conventions

- 技術環境與 API 依 `research.md` §1～§5。
- 產品碼限於 `connect-four/backend/` 和 `connect-four/frontend/`，所有路徑從 repo 根目錄算起。
- 原有 `Game`、`Board` 和同機、人機 API 是既有回歸基準。

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: 初始化專案並建立基本結構。

- [X] T001 [非 TDD] 在 `connect-four/backend/pom.xml` 配置 Spring JDBC、Flyway MySQL、MySQL Connector/J、Testcontainers MySQL 與 online-tests 整合測試執行設定；保留預設 Maven 測試及 JaCoCo（research §1、§3、§5）。原因：後端建置與測試設定
  - **Must Read**
    - `research.md` → §1、§3、§5 — Why：依既有版本配置線上相依、測試 profile 與覆蓋率

- [X] T002 [非 TDD] 在 `connect-four/compose.online.yml` 定義開發與 E2E 中可分開啟動的 MySQL 8.4，查驗 3308、3309 與兩個資料卷；在 `connect-four/.gitignore` 確認忽略資料與測試輸出（research §3、§5）。原因：資料庫執行環境設定
  - **Must Read**
    - `research.md` → §3、§5 — Why：MySQL 版本、專用埠和資料隔離

- [X] T003 [非 TDD] 設定 `connect-four/frontend/vite.config.js` 線上模式的 5193 與 5194 代理，建立 `connect-four/frontend/playwright.online.config.js` 使用 8194 與獨立資料庫；以 `connect-four/frontend/playwright.config.js` 明確排除 `connect-four/frontend/e2e/online/`，保持原有測試入口及命令（research §1、§5）。原因：前端建置與隔離的 E2E 環境設定
  - **Must Read**
    - `research.md` → §1、§5 — Why：埠、profile 及雙套瀏覽器設定

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 只放測試與執行環境。連線池、錯誤回應格式等共用程式不在這裡預先寫，由第一個需要它的綠燈任務建立。

**⚠️ CRITICAL**: 完成此階段後，才能開始任何使用者故事的實作。

- [X] T004 [非 TDD] 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java` 建立共用試驗環境：真 MySQL、固定測試時鐘、固定先手、個別案例可取得的空白資料及真 HTTP 啟動方式；只提供測試環境（research §5）。原因：測試環境準備
  - **Must Read**
    - `testplan.md` → 環境「真 MySQL」、環境「真 HTTP」、環境「時間」、環境「固定先手」 — Why：隔離資料、服務與時鐘

- [X] T005 [非 TDD] 在 `connect-four/backend/pom.xml` 及 `connect-four/frontend/playwright.online.config.js` 檢驗測試進入點。確認 MySQL 可連線，Chromium 可經線上 Vite 讀既有健康探針；建房煙霧驗收在 BE-01 綠燈執行（research §5）。原因：測試環境煙霧驗證
  - **Must Read**
    - `testplan.md` → 環境「兩個瀏覽器情境」、環境「真 HTTP」 — Why：核對代理、容器、測試程序及稍後以真實房間驗證的範圍

**Checkpoint**: 測試環境就緒，可以開始第一個紅燈任務

---

## Phase 3: User Story 1 - 邀請朋友並完成一局線上對戰 (Priority: P1，開發順序 1) 🎯 MVP

**Goal**: 兩頁開局和完成一局直連四

**Independent Test**: 執行 testplan.md 的 FE-01。

### 資料庫（D1、D2、D3）

- [X] T006 [US1] /tdd 紅燈 DB-01 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 寫「房間座位容量由資料庫保護」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-002、FR-016、US1 驗收情境 2）
  - **Must Read**
    - `testplan.md` → DB-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T007 [US1] /tdd 綠燈 DB-01 在 `connect-four/backend/src/main/resources/db/migration/V1__online_rooms.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 建立房間、座位、共用操作收據、初始報到的遷移與公開儲存方法，保護最後一席的競爭寫入，依案例驗證綠燈（FR-002、FR-016、US1 驗收情境 2）
  - **Must Read**
    - `testplan.md` → DB-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `data/data-model.dbml` → Table online_rooms — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_room_members — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_operation_receipts — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → `online_rooms.status` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_room_members.nickname` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_room_members.active_seat` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_room_members.assigned_seat` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_room_members.left_at` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_room_members.ready` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → Table online_room_presence — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T008 [US1] /tdd 重構 DB-01 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 與 `connect-four/backend/src/main/resources/db/migration/V1__online_rooms.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 的本案變更，維持所有測試通過（FR-002、FR-016、US1 驗收情境 2）
  - **Must Read**
    - `testplan.md` → DB-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T009 [US1] /tdd 紅燈 DB-02 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 寫「同局手數具有唯一性」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-015、FR-016、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → DB-02 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T010 [US1] /tdd 綠燈 DB-02 在 `connect-four/backend/src/main/resources/db/migration/V2__online_games.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 建立棋局、棋步遷移及公開寫入方法，拒絕重複的同局手數，依案例驗證綠燈（FR-015、FR-016、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → DB-02 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `data/data-model.dbml` → Table online_games — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_moves — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → `online_games.result` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_games.winner_member_id` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_games.ended_at` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_moves.turn_number` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_moves.column_number` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T011 [US1] /tdd 重構 DB-02 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 與 `connect-four/backend/src/main/resources/db/migration/V2__online_games.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 的本案變更，維持所有測試通過（FR-015、FR-016、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → DB-02 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

### 後端（B1、B2、B3、B4、B5）

- [X] T012 [US1] /tdd 紅燈 BE-01 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「建立線上房間」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-001、US1 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `createOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T013 [US1] /tdd 綠燈 BE-01 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/resources/application-online.properties` 建立客戶端憑證的房間席位綁定、共享回覆與錯誤映射，成功回覆 201（POST /api/online/rooms `createOnlineRoom`），依案例驗證綠燈（FR-001、US1 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `createOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_rooms — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_room_members — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_operation_receipts — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入
    - `research.md` → §2 — Why：依身分、REST 回覆或同步次序實作

- [X] T014 [US1] /tdd 重構 BE-01 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/resources/application-online.properties` 的本案變更，維持所有測試通過（FR-001、US1 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T015 [US1] /tdd 紅燈 BE-02 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「用房碼加入朋友的房間」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-001、US1 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-02 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `joinOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T016 [US1] /tdd 綠燈 BE-02 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 以房碼查找並加入同一房間，回覆 ROOM_JOINED（POST /api/online/rooms/join `joinOnlineRoom`），依案例驗證綠燈（FR-001、US1 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-02 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `joinOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_rooms — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_room_members — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_operation_receipts — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T017 [US1] /tdd 重構 BE-02 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 的本案變更，維持所有測試通過（FR-001、US1 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-02 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T018 [US1] /tdd 紅燈 BE-03 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「查不到房碼時拒絕加入」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-002、US1 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-03 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `joinOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T019 [US1] /tdd 綠燈 BE-03 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 回覆 ROOM_NOT_FOUND，不新增房間（POST /api/online/rooms/join `joinOnlineRoom`），依案例驗證綠燈（FR-002、US1 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-03 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `joinOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T020 [US1] /tdd 重構 BE-03 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 的本案變更，維持所有測試通過（FR-002、US1 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-03 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T021 [US1] /tdd 紅燈 BE-04 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「最後一席只有一位訪客能加入」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-002、FR-016、US1 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-04 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `joinOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T022 [US1] /tdd 綠燈 BE-04 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 依房間鎖序列化最後空席競爭，敗方回覆 ROOM_FULL（POST /api/online/rooms/join `joinOnlineRoom`），依案例驗證綠燈（FR-002、FR-016、US1 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-04 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `joinOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_rooms — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_room_members — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_operation_receipts — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T023 [US1] /tdd 重構 BE-04 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 的本案變更，維持所有測試通過（FR-002、FR-016、US1 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-04 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T024 [US1] /tdd 紅燈 BE-05 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「單方準備保持等待」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-003、US1 驗收情境 3）
  - **Must Read**
    - `testplan.md` → BE-05 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `readyOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T025 [US1] /tdd 綠燈 BE-05 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 更新本席準備，另一席未就緒時維持 waiting（POST /api/online/rooms/{roomId}/ready `readyOnlineRoom`），依案例驗證綠燈（FR-003、US1 驗收情境 3）
  - **Must Read**
    - `testplan.md` → BE-05 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `readyOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_rooms — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_room_members — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_operation_receipts — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T026 [US1] /tdd 重構 BE-05 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 的本案變更，維持所有測試通過（FR-003、US1 驗收情境 3）
  - **Must Read**
    - `testplan.md` → BE-05 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T027 [US1] /tdd 紅燈 BE-06 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「雙方準備後只開一局」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-003、FR-016、US1 驗收情境 3）
  - **Must Read**
    - `testplan.md` → BE-06 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `readyOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T028 [US1] /tdd 綠燈 BE-06 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 兩席皆準備後確定單局、隨機先手及相同開局結果（POST /api/online/rooms/{roomId}/ready `readyOnlineRoom`），依案例驗證綠燈（FR-003、FR-016、US1 驗收情境 3）
  - **Must Read**
    - `testplan.md` → BE-06 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `readyOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_games — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_moves — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T029 [US1] /tdd 重構 BE-06 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 的本案變更，維持所有測試通過（FR-003、FR-016、US1 驗收情境 3）
  - **Must Read**
    - `testplan.md` → BE-06 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T030 [US1] /tdd 紅燈 BE-07 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「房外身分不能取得房間」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-016、US1 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-07 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T031 [US1] /tdd 綠燈 BE-07 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 依 Bearer 座位查驗權限，房外回覆 ROOM_NOT_FOUND（POST /api/online/rooms/{roomId}/sync `syncOnlineRoom`），依案例驗證綠燈（FR-016、US1 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-07 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `research.md` → §2 — Why：依身分、REST 回覆或同步次序實作

- [X] T032 [US1] /tdd 重構 BE-07 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 的本案變更，維持所有測試通過（FR-016、US1 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-07 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T033 [US1] /tdd 紅燈 BE-08 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「首手落到第 4 欄最低格」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-004、FR-005、US1 驗收情境 4）
  - **Must Read**
    - `testplan.md` → BE-08 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T034 [US1] /tdd 綠燈 BE-08 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 檢查棋局識別值與預期手數，透過 Game 寫入棋步與回傳盤面（POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-004、FR-005、US1 驗收情境 4）
  - **Must Read**
    - `testplan.md` → BE-08 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_games — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_moves — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T035 [US1] /tdd 重構 BE-08 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 的本案變更，維持所有測試通過（FR-004、FR-005、US1 驗收情境 4）
  - **Must Read**
    - `testplan.md` → BE-08 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T036 [US1] /tdd 紅燈 BE-09 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「非回合玩家被拒絕」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-005、FR-016、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-09 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T037 [US1] /tdd 綠燈 BE-09 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 阻止非當前席位提交，回覆 WRONG_TURN（POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-005、FR-016、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-09 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T038 [US1] /tdd 重構 BE-09 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 的本案變更，維持所有測試通過（FR-005、FR-016、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-09 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T039 [US1] /tdd 紅燈 BE-10 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「滿欄維持原回合」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-005、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-10 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T040 [US1] /tdd 綠燈 BE-10 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 轉譯現有的滿欄判定為 COLUMN_FULL（POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-005、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-10 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T041 [US1] /tdd 重構 BE-10 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 的本案變更，維持所有測試通過（FR-005、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-10 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T042 [US1] /tdd 紅燈 BE-11 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「越界欄位遭拒」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-005、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-11 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T043 [US1] /tdd 綠燈 BE-11 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 回覆 INVALID_COLUMN，不寫入落子（POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-005、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-11 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T044 [US1] /tdd 重構 BE-11 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 的本案變更，維持所有測試通過（FR-005、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-11 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T045 [US1] /tdd 紅燈 BE-12 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「同手競爭只增加一顆」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-005、FR-016、SC-003、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-12 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T046 [US1] /tdd 綠燈 BE-12 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 在房間交易中比對預期手數，保證只有一筆 MOVE_ACCEPTED（POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-005、FR-016、SC-003、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-12 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_games — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_moves — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T047 [US1] /tdd 重構 BE-12 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 的本案變更，維持所有測試通過（FR-005、FR-016、SC-003、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-12 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T048 [US1] /tdd 紅燈 BE-13 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「已提交落子可重送」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-015、FR-016、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-13 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T049 [US1] /tdd 綠燈 BE-13 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 用 operationId 讀取原落子收據，原樣回覆結果（POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-015、FR-016、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-13 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T050 [US1] /tdd 重構 BE-13 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 的本案變更，維持所有測試通過（FR-015、FR-016、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-13 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T051 [US1] /tdd 紅燈 BE-14 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「線上連四結算一致」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-006、US1 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-14 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T052 [US1] /tdd 綠燈 BE-14 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 以 Game 結算並同步 connect_four 結果（POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-006、US1 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-14 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_games — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_moves — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T053 [US1] /tdd 重構 BE-14 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 的本案變更，維持所有測試通過（FR-006、US1 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-14 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T054 [US1] /tdd 紅燈 BE-15 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「未連四的最後一格結束為和局」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-006、US1 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-15 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T055 [US1] /tdd 綠燈 BE-15 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 以 Game 結算 draw 並同步終局（POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-006、US1 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-15 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_games — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_moves — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T056 [US1] /tdd 重構 BE-15 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 的本案變更，維持所有測試通過（FR-006、US1 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-15 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T057 [US1] /tdd 紅燈 BE-16 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「最後一手連四先判勝」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-006、US1 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-16 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T058 [US1] /tdd 綠燈 BE-16 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 讓最後一格的連四優先於和局（POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-006、US1 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-16 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_games — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_moves — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T059 [US1] /tdd 重構 BE-16 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 的本案變更，維持所有測試通過（FR-006、US1 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-16 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T060 [US1] /tdd 紅燈 BE-17 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「終局後拒絕落子」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-005、FR-006、US1 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-17 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T061 [US1] /tdd 綠燈 BE-17 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 終局拒絕落子並回覆 GAME_UNAVAILABLE（POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-005、FR-006、US1 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-17 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T062 [US1] /tdd 重構 BE-17 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 的本案變更，維持所有測試通過（FR-005、FR-006、US1 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-17 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T063 [US1] /tdd 紅燈 BE-18 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「重送建房維持原房碼」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-001、FR-016、US1 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-18 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `createOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T064 [US1] /tdd 綠燈 BE-18 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 在建立房間前檢索重送收據，回覆原房與席位（POST /api/online/rooms `createOnlineRoom`），依案例驗證綠燈（FR-001、FR-016、US1 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-18 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `createOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_rooms — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_room_members — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_operation_receipts — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T065 [US1] /tdd 重構 BE-18 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 的本案變更，維持所有測試通過（FR-001、FR-016、US1 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-18 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T066 [US1] /tdd 紅燈 BE-19 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「相同操作識別值不得更改落子內容」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-005、FR-016、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-19 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T067 [US1] /tdd 綠燈 BE-19 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 同憑證與 operationId 搭配不同輸入時回覆 OPERATION_MISMATCH（POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-005、FR-016、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-19 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T068 [US1] /tdd 重構 BE-19 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 的本案變更，維持所有測試通過（FR-005、FR-016、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → BE-19 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

### Acceptance Journey（F1、F2、F3）

- [X] T069 [US1] /tdd 紅燈 FE-01 在 `connect-four/frontend/e2e/online/online-game.spec.js` 寫「兩頁從開房完成直連四」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-001、FR-003、FR-004、FR-006、SC-001、US1 驗收情境 1、3、4、6）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `ui/plan.md` → §3.3、§4、§5 — Why：使用操作名稱、狀態和回饋文字

- [X] T070 [US1] /tdd 綠燈 FE-01 在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/src/onlineGameApi.js` 新增「線上雙人」，依次接上「建立房間」「加入房間」「準備」、第一手同步與直連四結算。共用棋盤元件。暫只接正常順序的同步回覆，見 Notes 待確認 1，依案例驗證綠燈（FR-001、FR-003、FR-004、FR-006、SC-001、US1 驗收情境 1、3、4、6）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `ui/plan.md` → §3.3、§4、§5 — Why：使用操作名稱、狀態和回饋文字
    - `research.md` → §2 — Why：依身分、REST 回覆或同步次序實作
    - `plan.md` → Source Code — Why：確認線上 UI 與共用棋盤、既有模式的邊界

- [X] T071 [US1] /tdd 重構 FE-01 整理 `connect-four/frontend/e2e/online/online-game.spec.js` 與 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/src/onlineGameApi.js` 的本案變更，維持所有測試通過（FR-001、FR-003、FR-004、FR-006、SC-001、US1 驗收情境 1、3、4、6）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

### 前端（F3）

- [X] T072 [US1] /tdd 紅燈 FE-02 在 `connect-four/frontend/test/onlineRoomSnapshot.test.js` 寫「舊快照晚到不回退」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-004、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `ui/plan.md` → §3.3、§4、§5 — Why：使用操作名稱、狀態和回饋文字

- [X] T073 [US1] /tdd 綠燈 FE-02 在 `connect-four/frontend/src/onlineRoomSnapshot.js`、`connect-four/frontend/src/components/OnlineRoom.vue` 抽出並套用快照版本比較，拒絕「舊畫面晚到」，依案例驗證綠燈（FR-004、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `ui/plan.md` → §3.3、§4、§5 — Why：使用操作名稱、狀態和回饋文字
    - `research.md` → §2 — Why：依身分、REST 回覆或同步次序實作

- [X] T074 [US1] /tdd 重構 FE-02 整理 `connect-four/frontend/test/onlineRoomSnapshot.test.js` 與 `connect-four/frontend/src/onlineRoomSnapshot.js`、`connect-four/frontend/src/components/OnlineRoom.vue` 的本案變更，維持所有測試通過（FR-004、US1 驗收情境 5）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

### NFR 驗證（F3）

- [X] T075 [US1] [非 TDD] NF-01 在 `connect-four/frontend/e2e/online/online-game.spec.js` 用兩個頁面量測 10 次落子至對手更新，保存每筆耗時及是否全數達門檻（NFR-001、SC-002、US1 驗收情境 4）。原因：雙頁延遲量測
  - **Must Read**
    - `testplan.md` → NF-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `ui/plan.md` → §4 — Why：確認實際盤面和回合出現的時點

**Checkpoint**: 同房配對、回合同步、勝負、版本及競態檢查通過。

---

## Phase 4: User Story 2 - 離開、斷線或重新整理時取得一致結果 (Priority: P1，開發順序 2)

**Goal**: 重連恢復、認輸與逾時

**Independent Test**: 執行 testplan.md 的 FE-03。

### 資料庫（D2、D3）

- [X] T076 [US2] /tdd 紅燈 DB-03 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 寫「重啟後保留已提交的落子」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-011、FR-015、SC-004、US2 驗收情境 5）
  - **Must Read**
    - `testplan.md` → DB-03 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T077 [US2] /tdd 綠燈 DB-03 在 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 以同一持久資料來源的公開查詢還原有效席位與棋局，保留重啟後的原報到時間，依案例驗證綠燈（FR-011、FR-015、SC-004、US2 驗收情境 5）
  - **Must Read**
    - `testplan.md` → DB-03 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `data/data-model.dbml` → Table online_games — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_moves — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → `online_games.result` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_games.winner_member_id` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_games.ended_at` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_moves.turn_number` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → `online_moves.column_number` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `data/data-model.dbml` → Table online_room_presence — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T078 [US2] /tdd 重構 DB-03 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 的本案變更，維持所有測試通過（FR-011、FR-015、SC-004、US2 驗收情境 5）
  - **Must Read**
    - `testplan.md` → DB-03 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

### 後端（B2、B3、B5、B6、D2）

- [X] T079 [US2] /tdd 紅燈 BE-20 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「開局前離開釋出座位」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-007、US2 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-20 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `leaveOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T080 [US2] /tdd 綠燈 BE-20 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 經 leaveOnlineRoom 釋出開局前的席位，清除準備狀態（POST /api/online/rooms/{roomId}/leave `leaveOnlineRoom`），依案例驗證綠燈（FR-007、US2 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-20 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `leaveOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_rooms — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_room_members — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_operation_receipts — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T081 [US2] /tdd 重構 BE-20 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 的本案變更，維持所有測試通過（FR-007、US2 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-20 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T082 [US2] /tdd 紅燈 BE-21 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「對戰中離開判認輸」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-008、FR-016、US2 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-21 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `leaveOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T083 [US2] /tdd 綠燈 BE-21 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 寫入 resignation 終局並停止接受後續落子（POST /api/online/rooms/{roomId}/leave `leaveOnlineRoom`），依案例驗證綠燈（FR-008、FR-016、US2 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-21 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `leaveOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_games — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_moves — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T084 [US2] /tdd 重構 BE-21 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 的本案變更，維持所有測試通過（FR-008、FR-016、US2 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-21 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T085 [US2] /tdd 紅燈 DO-01 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomTest.java` 寫「線上房間用可控制時鐘判定暫離」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-009、US2 驗收情境 3）
  - **Must Read**
    - `testplan.md` → DO-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T086 [US2] /tdd 綠燈 DO-01 在 `connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 以明確時間輸入判定暫離邊界，不直接讀取機器時鐘（POST /api/online/rooms/{roomId}/sync `syncOnlineRoom`），依案例驗證綠燈（FR-009、US2 驗收情境 3）
  - **Must Read**
    - `testplan.md` → DO-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `research.md` → §4 — Why：依時鐘與交易內的裁定順序處理報到和終局

- [X] T087 [US2] /tdd 重構 DO-01 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 的本案變更，維持所有測試通過（FR-009、US2 驗收情境 3）
  - **Must Read**
    - `testplan.md` → DO-01 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T088 [US2] /tdd 紅燈 DO-02 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomTest.java` 寫「線上房間用可控制時鐘裁定雙方逾時」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-010、US2 驗收情境 4、6）
  - **Must Read**
    - `testplan.md` → DO-02 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T089 [US2] /tdd 綠燈 DO-02 在 `connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 兩席均逾時時先確定 voided，不讓遲到的報到重設期限（POST /api/online/rooms/{roomId}/sync `syncOnlineRoom`），依案例驗證綠燈（FR-010、US2 驗收情境 4、6）
  - **Must Read**
    - `testplan.md` → DO-02 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `research.md` → §4 — Why：依時鐘與交易內的裁定順序處理報到和終局

- [X] T090 [US2] /tdd 重構 DO-02 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomTest.java` 與 `connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 的本案變更，維持所有測試通過（FR-010、US2 驗收情境 4、6）
  - **Must Read**
    - `testplan.md` → DO-02 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T091 [US2] /tdd 紅燈 BE-22 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「暫離後禁止落子」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-009、US2 驗收情境 3）
  - **Must Read**
    - `testplan.md` → BE-22 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T092 [US2] /tdd 綠燈 BE-22 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 將報到時間、暫停狀態與落子拒絕接上房間交易，回覆 GAME_PAUSED（POST /api/online/rooms/{roomId}/sync `syncOnlineRoom`、POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-009、US2 驗收情境 3）
  - **Must Read**
    - `testplan.md` → BE-22 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_room_presence — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入
    - `research.md` → §4 — Why：依時鐘與交易內的裁定順序處理報到和終局

- [X] T093 [US2] /tdd 重構 BE-22 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 的本案變更，維持所有測試通過（FR-009、US2 驗收情境 3）
  - **Must Read**
    - `testplan.md` → BE-22 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T094 [US2] /tdd 紅燈 BE-23 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「到期前返回原席並可繼續」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-010、FR-011、SC-004、US2 驗收情境 3、5）
  - **Must Read**
    - `testplan.md` → BE-23 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T095 [US2] /tdd 綠燈 BE-23 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 以原憑證在期限內回到原房並解除暫停（POST /api/online/rooms/{roomId}/sync `syncOnlineRoom`），依案例驗證綠燈（FR-010、FR-011、SC-004、US2 驗收情境 3、5）
  - **Must Read**
    - `testplan.md` → BE-23 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_room_presence — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入
    - `research.md` → §4 — Why：依時鐘與交易內的裁定順序處理報到和終局

- [X] T096 [US2] /tdd 重構 BE-23 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 的本案變更，維持所有測試通過（FR-010、FR-011、SC-004、US2 驗收情境 3、5）
  - **Must Read**
    - `testplan.md` → BE-23 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T097 [US2] /tdd 紅燈 BE-24 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「恰好 30 秒返回已逾時」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-010、US2 驗收情境 4、6）
  - **Must Read**
    - `testplan.md` → BE-24 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T098 [US2] /tdd 綠燈 BE-24 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 依原報到時間裁定 timeout，再處理來晚的報到（POST /api/online/rooms/{roomId}/sync `syncOnlineRoom`），依案例驗證綠燈（FR-010、US2 驗收情境 4、6）
  - **Must Read**
    - `testplan.md` → BE-24 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_room_presence — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入
    - `research.md` → §4 — Why：依時鐘與交易內的裁定順序處理報到和終局

- [X] T099 [US2] /tdd 重構 BE-24 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 的本案變更，維持所有測試通過（FR-010、US2 驗收情境 4、6）
  - **Must Read**
    - `testplan.md` → BE-24 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T100 [US2] /tdd 紅燈 BE-25 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「兩個期限都滿時作廢」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-010、US2 驗收情境 4）
  - **Must Read**
    - `testplan.md` → BE-25 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T101 [US2] /tdd 綠燈 BE-25 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 在房間排程和同步路徑裁定雙方逾時作廢（POST /api/online/rooms/{roomId}/sync `syncOnlineRoom`），依案例驗證綠燈（FR-010、US2 驗收情境 4）
  - **Must Read**
    - `testplan.md` → BE-25 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_games — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_moves — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_room_presence — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入
    - `research.md` → §4 — Why：依時鐘與交易內的裁定順序處理報到和終局

- [X] T102 [US2] /tdd 重構 BE-25 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 的本案變更，維持所有測試通過（FR-010、US2 驗收情境 4）
  - **Must Read**
    - `testplan.md` → BE-25 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T103 [US2] /tdd 紅燈 BE-26 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「先到期而對手短暫離線時等待」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-010、US2 驗收情境 4）
  - **Must Read**
    - `testplan.md` → BE-26 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T104 [US2] /tdd 綠燈 BE-26 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 一方逾時且另一方仍可回來時保留等待狀態（POST /api/online/rooms/{roomId}/sync `syncOnlineRoom`），依案例驗證綠燈（FR-010、US2 驗收情境 4）
  - **Must Read**
    - `testplan.md` → BE-26 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_room_presence — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入
    - `research.md` → §4 — Why：依時鐘與交易內的裁定順序處理報到和終局

- [X] T105 [US2] /tdd 重構 BE-26 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 的本案變更，維持所有測試通過（FR-010、US2 驗收情境 4）
  - **Must Read**
    - `testplan.md` → BE-26 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T106 [US2] /tdd 紅燈 BE-27 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「終局與認輸競爭只確定一次」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-008、FR-016、US2 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-27 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意
    - `contracts/openapi.yaml` → `leaveOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T107 [US2] /tdd 綠燈 BE-27 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 把終局與認輸置於同房交易，同局只能確定一個結果（POST /api/online/rooms/{roomId}/moves `playOnlineMove`、POST /api/online/rooms/{roomId}/leave `leaveOnlineRoom`），依案例驗證綠燈（FR-008、FR-016、US2 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-27 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意
    - `contracts/openapi.yaml` → `leaveOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_games — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_moves — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T108 [US2] /tdd 重構 BE-27 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 的本案變更，維持所有測試通過（FR-008、FR-016、US2 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-27 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T109 [US2] /tdd 紅燈 BE-28 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「最後一手撞上逾時仍只有單一結局」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-010、FR-016、US2 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-28 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意

- [X] T110 [US2] /tdd 綠燈 BE-28 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 以同一房間鎖處理到期裁定與落子結算，保留先確定的終局（POST /api/online/rooms/{roomId}/sync `syncOnlineRoom`、POST /api/online/rooms/{roomId}/moves `playOnlineMove`），依案例驗證綠燈（FR-010、FR-016、US2 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-28 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `contracts/openapi.yaml` → `playOnlineMove` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_games — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_moves — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入
    - `research.md` → §4 — Why：依時鐘與交易內的裁定順序處理報到和終局

- [X] T111 [US2] /tdd 重構 BE-28 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 的本案變更，維持所有測試通過（FR-010、FR-016、US2 驗收情境 6）
  - **Must Read**
    - `testplan.md` → BE-28 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T112 [US2] /tdd 紅燈 BE-29 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「最後一人離房使房碼失效」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-002、FR-007、US2 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-29 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `leaveOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `contracts/openapi.yaml` → `joinOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意

- [X] T113 [US2] /tdd 綠燈 BE-29 在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 最後一人離房時將房間改為 closed（POST /api/online/rooms/{roomId}/leave `leaveOnlineRoom`、POST /api/online/rooms/join `joinOnlineRoom`），依案例驗證綠燈（FR-002、FR-007、US2 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-29 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `leaveOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `contracts/openapi.yaml` → `joinOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_rooms — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_room_members — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → Table online_operation_receipts — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T114 [US2] /tdd 重構 BE-29 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 的本案變更，維持所有測試通過（FR-002、FR-007、US2 驗收情境 1）
  - **Must Read**
    - `testplan.md` → BE-29 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

### Acceptance Journey（F4）

- [X] T115 [US2] /tdd 紅燈 FE-03 在 `connect-four/frontend/e2e/online/online-game.spec.js` 寫「同一棋局經短暫斷線恢復後可認輸」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-008、FR-009、FR-010、FR-011、FR-015、SC-004、US2 驗收情境 2、3、5）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `ui/plan.md` → §3.3、§4、§5 — Why：使用操作名稱、狀態和回饋文字

- [X] T116 [US2] /tdd 綠燈 FE-03 在 `connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/src/onlineGameApi.js`、`connect-four/frontend/src/App.vue` 接上「等待對手重連」「重新連線中」，以及「離開對局」的確認和結算，見 Notes 待確認 1，依案例驗證綠燈（FR-008、FR-009、FR-010、FR-011、FR-015、SC-004、US2 驗收情境 2、3、5）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `ui/plan.md` → §3.3、§4、§5 — Why：使用操作名稱、狀態和回饋文字
    - `research.md` → §2 — Why：依身分、REST 回覆或同步次序實作

- [X] T117 [US2] /tdd 重構 FE-03 整理 `connect-four/frontend/e2e/online/online-game.spec.js` 與 `connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/src/onlineGameApi.js`、`connect-four/frontend/src/App.vue` 的本案變更，維持所有測試通過（FR-008、FR-009、FR-010、FR-011、FR-015、SC-004、US2 驗收情境 2、3、5）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

**Checkpoint**: 獨立重啟與兩頁重連確認同一局，終局只確定一次。

---

## Phase 5: User Story 3 - 在同一間房聊天 (Priority: P2，開發順序 3)

**Goal**: 房內純文字聊天

**Independent Test**: 執行 testplan.md 的 FE-04。

### 資料庫（D4）

- [X] T118 [US3] /tdd 紅燈 DB-04 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 寫「訊息同操作重送只寫一次」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-015、FR-016、US3 驗收情境 1、3）
  - **Must Read**
    - `testplan.md` → DB-04 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T119 [US3] /tdd 綠燈 DB-04 在 `connect-four/backend/src/main/resources/db/migration/V3__online_messages.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 建立房內訊息遷移與公開儲存方法，透過操作收據防止同一操作追加兩則，依案例驗證綠燈（FR-015、FR-016、US3 驗收情境 1、3）
  - **Must Read**
    - `testplan.md` → DB-04 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `data/data-model.dbml` → Table online_messages — Why：依表用途、關聯與索引處理資料
    - `data/data-model.dbml` → `online_messages.body` — Why：在遷移或寫入實作欄位驗證及狀態約束
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T120 [US3] /tdd 重構 DB-04 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 與 `connect-four/backend/src/main/resources/db/migration/V3__online_messages.sql`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 的本案變更，維持所有測試通過（FR-015、FR-016、US3 驗收情境 1、3）
  - **Must Read**
    - `testplan.md` → DB-04 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

### 後端（B3、B7）

- [X] T121 [US3] /tdd 紅燈 BE-30 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「第三人無法讀寫房內訊息」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-013、FR-016、SC-005、US3 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-30 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `contracts/openapi.yaml` → `sendOnlineMessage` — Why：採用該操作的請求、結果與拒絕語意

- [X] T122 [US3] /tdd 綠燈 BE-30 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 房外讀取或送出房內訊息時回覆 ROOM_NOT_FOUND（POST /api/online/rooms/{roomId}/sync `syncOnlineRoom`、POST /api/online/rooms/{roomId}/messages `sendOnlineMessage`），依案例驗證綠燈（FR-013、FR-016、SC-005、US3 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-30 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `syncOnlineRoom` — Why：採用該操作的請求、結果與拒絕語意
    - `contracts/openapi.yaml` → `sendOnlineMessage` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_messages — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T123 [US3] /tdd 重構 BE-30 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 的本案變更，維持所有測試通過（FR-013、FR-016、SC-005、US3 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-30 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

- [X] T124 [US3] /tdd 紅燈 BE-31 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 寫「空白與超長訊息遭拒」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-013、US3 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-31 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `sendOnlineMessage` — Why：採用該操作的請求、結果與拒絕語意

- [X] T125 [US3] /tdd 綠燈 BE-31 在 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 拒絕空白或超限的文字並回覆 INVALID_MESSAGE（POST /api/online/rooms/{roomId}/messages `sendOnlineMessage`），依案例驗證綠燈（FR-013、US3 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-31 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `contracts/openapi.yaml` → `sendOnlineMessage` — Why：採用該操作的請求、結果與拒絕語意
    - `data/data-model.dbml` → Table online_messages — Why：依表用途、關聯與索引處理資料
    - `research.md` → §3 — Why：依同房鎖與操作收據交易設計寫入

- [X] T126 [US3] /tdd 重構 BE-31 整理 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 與 `connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomController.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java` 的本案變更，維持所有測試通過（FR-013、US3 驗收情境 2）
  - **Must Read**
    - `testplan.md` → BE-31 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

### Acceptance Journey（F5）

- [X] T127 [US3] /tdd 紅燈 FE-04 在 `connect-four/frontend/e2e/online/online-game.spec.js` 寫「等待回合時仍可聊天並重讀」測試，依案例撰寫可觀察斷言並驗證紅燈（FR-012、FR-013、FR-014、FR-015、SC-005、US3 驗收情境 1、2、3）
  - **Must Read**
    - `testplan.md` → FE-04 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `ui/plan.md` → §3.3、§4、§5 — Why：使用操作名稱、狀態和回饋文字

- [X] T128 [US3] /tdd 綠燈 FE-04 在 `connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/src/onlineGameApi.js`、`connect-four/frontend/src/components/OnlineChat.vue` 以純文字呈現房內訊息，接上「訊息」「傳送」及重新整理後的讀回，見 Notes 待確認 1，依案例驗證綠燈（FR-012、FR-013、FR-014、FR-015、SC-005、US3 驗收情境 1、2、3）
  - **Must Read**
    - `testplan.md` → FE-04 — Why：以意圖、輸入、斷言及預期 Red 界定本案例
    - `ui/plan.md` → §3.3、§4、§5 — Why：使用操作名稱、狀態和回饋文字
    - `research.md` → §2 — Why：依身分、REST 回覆或同步次序實作

- [X] T129 [US3] /tdd 重構 FE-04 整理 `connect-four/frontend/e2e/online/online-game.spec.js` 與 `connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/src/onlineGameApi.js`、`connect-four/frontend/src/components/OnlineChat.vue` 的本案變更，維持所有測試通過（FR-012、FR-013、FR-014、FR-015、SC-005、US3 驗收情境 1、2、3）
  - **Must Read**
    - `testplan.md` → FE-04 — Why：以意圖、輸入、斷言及預期 Red 界定本案例

**Checkpoint**: 等待時可傳訊息，房外被拒且重讀不重複。

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: 執行涉及多個使用者故事的改善工作。

- [X] T130 [非 TDD] 實際依 `connect-four/README.md` 的既有指令跑 `connect-four/backend/pom.xml` 預設測試及 `connect-four/frontend/e2e/game.spec.js`、`connect-four/frontend/e2e/smoke.spec.js` 的完整原模式回歸，記錄試驗數量與狀態（research §5）。原因：既有模式完整回歸
  - **Must Read**
    - `testplan.md` → 測試組「後端測試」、測試組「前端畫面測試」 — Why：對照原模式的實際回歸與執行範圍

- [X] T131 [非 TDD] 更新 `connect-four/README.md`，記錄線上模式啟動、獨立 MySQL 設定、真 HTTP 與雙頁測試命令，執行含線上模式的完整測試及 JaCoCo，記錄實際結果（research §1、§5）。原因：執行指南與整體驗收紀錄
  - **Must Read**
    - `research.md` → §1、§5 — Why：文件命令與試驗環境
    - `testplan.md` → NF-01 — Why：對照兩頁同步驗證結果

---

## Dependencies & Execution Order

### 各階段的相依關係

- **Setup (Phase 1)**: 無前置任務，可立即開始。
- **Foundational (Phase 2)**: 須先完成 Setup。所有使用者故事都須等此階段完成後才能開始。
- **User Stories (Phase 3～5)**: 依 testplan.md「開發順序」循序進行：US1 → US2 → US3。先完成雙頁的第一手再沿同條旅程完成直連四，接著驗證恢復與聊天。
- **Polish (Final Phase)**: 須先完成所有使用者故事。

### 使用者故事之間的相依關係

- **User Story 1 (P1，開發順序 1)**: 無。
- **User Story 2 (P1，開發順序 2)**: 依賴 US1 的線上房間與棋局。
- **User Story 3 (P2，開發順序 3)**: 依賴 US1 房間和 US2 重新整理恢復。

### 各使用者故事的執行順序

- 同一個案例：紅燈 → 綠燈 → 重構，一定循序
- 下一個案例的紅燈，在上一個案例的重構完成後才開始
- 案例順序依 testplan.md：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證

### 可平行執行的任務

- 依 Phase 和案例順序執行。本清單不使用 [P]。

---

## 實作策略

### 優先完成 MVP（開發順序 1 的使用者故事）

1. 完成 Phase 1 的 Setup。
2. 完成 Phase 2 的 Foundational。這是所有使用者故事的必要前置條件。
3. 完成 Phase 3 的 User Story 1（開發順序 1）。
4. **暫停並驗證**： 執行 testplan.md 的 FE-01、FE-02、NF-01，先觀察第一手同步，再驗證完整直連四與量測。
5. 準備就緒後即可部署或展示。

### 增量交付

1. 完成 Setup 與 Foundational，備妥基礎環境。
2. 實作 User Story 1 → 獨立測試 → 部署或展示（MVP：兩個頁面完成同一局）。
3. 實作 User Story 2 → 獨立測試 → 部署或展示（棋局恢復及結算）。
4. 實作 User Story 3 → 獨立測試 → 部署或展示（房內聊天）。
5. 每個使用者故事都應增加產品價值，並維持先前故事的功能。

---

## Notes

- [P] 表示各任務修改不同檔案，且彼此沒有相依關係。
- [Story] 標籤用於追溯任務所屬的使用者故事。
- 每個使用者故事都應能獨立完成及測試。
- 可在任何檢查點暫停，獨立驗證該使用者故事。
- 避免任務描述含糊、修改同一檔案造成衝突，以及妨礙各故事獨立完成的跨故事相依關係。
- 補具體檔名的理由：plan 的 Source Code 以目錄列出檔案責任。線上 HTTP 控制器、服務、資料儲存、領域、排程及 UI 元件依該結構命名。獨立 SQL 遷移、Java 測試環境、線上 E2E 與快照單元檔各自置於對應目錄。
- 為隔離開發與 E2E 的 MySQL，依 research §5 新增 `connect-four/compose.online.yml` 與 `connect-four/frontend/playwright.online.config.js`。同一應用沿用 `pom.xml`、`vite.config.js`、`application-online.properties`、`.gitignore`、`README.md` 與既有測試入口。
- 讀過既有 `connect-four/frontend/e2e/game.spec.js` 的 FE-01、FE-02、FE-04、FE-06 與既有 `connect-four/backend/src/test/java/tw/connectfour/GameHttpTest.java` 的 BE-11～BE-16、BE-21～BE-22。它們以原有按鈕與 API 斷言行為，線上入口不改這些行為。

- 待確認 1：`contracts/openapi.yaml` 的 Error.code 包含 MISSING_CREDENTIAL、OPERATION_MISMATCH、SEAT_ALREADY_BOUND 等狀態。`ui/plan.md` §5 目前主要描述房碼、棋步、訊息及重連結果，未逐一描述這些錯誤。影響 T070、T116、T128。補齊 UI 回饋前，保留目前已確認的操作與回退路徑，服務拒絕時使用合約的繁體中文訊息，暫不自行定義重試或清除身分的行為。

---

## Phase 7: Convergence

**Purpose**: 處理 `convergence.md` 第 2 輪的附加任務（G14、G15、G16、G17、G18、G19、G20、G21、G22、G23、G24、G25）

- [X] T132 [非 TDD] 依模式標示版面測試案例編號。修改 `connect-four/frontend/e2e/game.spec.js`（FR-004、G14）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G14 — Why：game.spec.js 的處理位置與剩餘工作，依模式標示版面測試案例編號
    - `ui/plan.md` → §2 — Why：核對該項上游規則與驗收範圍
    - `spec.md` → FR-004 — Why：確認適用行為
- [X] T133 [非 TDD] 補齊線上測試的繁中情境註解。修改 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java`、`connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java`、`connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomTest.java`、`connect-four/frontend/e2e/online/online-game.spec.js`（FR-016、G15）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G15 — Why：OnlineRoomHttpIT.java 的處理位置與剩餘工作，補齊線上測試的繁中情境註解
    - `testplan.md` → BE-20、DB-03、DO-01、FE-03 — Why：核對該項上游規則與驗收範圍
    - `spec.md` → FR-016 — Why：確認適用行為
- [X] T134 [非 TDD] 失席後只回放原準備回執。修改 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java`（FR-007、FR-016、G16）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G16 — Why：OnlineRoomStore.java 的處理位置與剩餘工作，失席後只回放原準備回執
    - `contracts/openapi.yaml` → readyOnlineRoom — Why：核對該項上游規則與驗收範圍
    - `spec.md` → FR-007、FR-016 — Why：確認適用行為
- [X] T135 [非 TDD] 失席後只回放原聊天回執。修改 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java`（FR-012、FR-013、FR-015、FR-016、G17）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G17 — Why：OnlineRoomStore.java 的處理位置與剩餘工作，失席後只回放原聊天回執
    - `contracts/openapi.yaml` → sendOnlineMessage — Why：核對該項上游規則與驗收範圍
    - `spec.md` → FR-012、FR-013、FR-015、FR-016 — Why：確認適用行為
- [X] T136 [非 TDD] 房滿拒絕後重送維持原結果。修改 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java`（FR-002、FR-016、G18）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G18 — Why：OnlineRoomStore.java 的處理位置與剩餘工作，房滿拒絕後重送維持原結果
    - `contracts/openapi.yaml` → joinOnlineRoom — Why：核對該項上游規則與驗收範圍
    - `spec.md` → FR-002、FR-016 — Why：確認適用行為
- [X] T137 [非 TDD] 建房與加入結果未明時沿用原操作並支援稍後處理。修改 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/src/onlineGameApi.js`、`connect-four/frontend/e2e/online/online-game.spec.js`（FR-001、FR-016、G19）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G19 — Why：App.vue 的處理位置與剩餘工作，建房與加入結果未明時沿用原操作並支援稍後處理
    - `ui/plan.md` → §3.3、§4、§5 — Why：核對該項上游規則與驗收範圍
    - `spec.md` → FR-001、FR-016 — Why：確認適用行為
- [X] T138 [非 TDD] 依明確拒絕原因保留輸入並提供恢復操作。修改 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/src/onlineGameApi.js`、`connect-four/frontend/src/components/OnlineChat.vue`、`connect-four/frontend/e2e/online/online-game.spec.js`（FR-011、FR-016、G20）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G20 — Why：App.vue 的處理位置與剩餘工作，依明確拒絕原因保留輸入並提供恢復操作
    - `ui/plan.md` → §3.3、§4、§5 — Why：核對該項上游規則與驗收範圍
    - `spec.md` → FR-011、FR-016 — Why：確認適用行為
- [X] T139 [非 TDD] 標示雙席身分、準備狀態與先後手。修改 `connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/e2e/online/online-game.spec.js`（FR-003、FR-004、G21）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G21 — Why：OnlineRoom.vue 的處理位置與剩餘工作，標示雙席身分、準備狀態與先後手
    - `ui/plan.md` → §4 — Why：核對該項上游規則與驗收範圍
    - `spec.md` → FR-003、FR-004 — Why：確認適用行為
- [ ] T140 [非 TDD] 暱稱及房碼錯誤在欄下回饋。修改 `connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/e2e/online/online-game.spec.js`（FR-001、FR-002、G22）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G22 — Why：OnlineRoom.vue 的處理位置與剩餘工作，暱稱及房碼錯誤在欄下回饋
    - `ui/plan.md` → §5 — Why：核對該項上游規則與驗收範圍
    - `spec.md` → FR-001、FR-002 — Why：確認適用行為
- [ ] T141 [非 TDD] 發訊及再次準備先在鎖內裁定原期限。修改 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java`（FR-009、FR-010、G23）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G23 — Why：OnlineRoomStore.java 的處理位置與剩餘工作，發訊及再次準備先在鎖內裁定原期限
    - `research.md` → §4 — Why：核對該項上游規則與驗收範圍
    - `spec.md` → FR-009、FR-010 — Why：確認適用行為
- [ ] T142 [非 TDD] 將落子錯誤顯示於棋盤上方。修改 `connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/e2e/online/online-game.spec.js`（FR-004、FR-005、G24）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G24 — Why：OnlineRoom.vue 的處理位置與剩餘工作，將落子錯誤顯示於棋盤上方
    - `ui/plan.md` → §5 — Why：核對該項上游規則與驗收範圍
    - `spec.md` → FR-004、FR-005 — Why：確認適用行為
- [ ] T143 [非 TDD] 隔離無效房碼情境並核對房間與席位數。修改 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java`、`connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java`（FR-002、G25）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G25 — Why：OnlineRoomHttpIT.java 的處理位置與剩餘工作，隔離無效房碼情境並核對房間與席位數
    - `testplan.md` → BE-03 — Why：核對該項上游規則與驗收範圍
    - `spec.md` → FR-002 — Why：確認適用行為

**Checkpoint**: convergence.md 第 2 輪的附加任務完成，可以再執行 converge
