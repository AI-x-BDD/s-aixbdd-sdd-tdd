---

description: "Task list for 四子棋線上雙人對戰 implementation"
---

# Tasks: 四子棋線上雙人對戰 (Connect Four Online PvP)

**Input**: Design documents from `/specs/006-connect-four-online-pvp/`（依下方 Reference Loading Contract 按任務載入）

**Tests**: 本檔為隔離的 v7 對照任務表，僅授權新增情境的後端紅燈，既有案例比對後沿用。綠燈、重構、前端與產品修改均未授權，保留為相依規劃。 依 `testplan.md` 開發。User Story Phase 中，testplan.md 的每個 TDD Slice 與 Acceptance Journey 拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例、環境設定與文件標成 `[非 TDD]`，並寫出原因。線上模式新增獨立入口與測試檔。現有模式的名稱、落子行為與回應維持原合約。若實作後證實有既有測試依賴的行為變動，先修正規格，再在同一 Phase 排入明確的相依測試更新。Polish 重跑原套件作回歸。所有新測試名稱以案例編號開頭，程式註解採臺灣繁體中文。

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

- 技術環境與 API 依 `research.md` §1～§5。
- 產品碼限於 `connect-four/backend/` 和 `connect-four/frontend/`，所有路徑從 repo 根目錄算起。
- 原有 `Game`、`Board` 和同機、人機 API 是既有回歸基準。

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: 核對既有後端及前端路徑。

- [ ] T001 [非 TDD] 核對 `connect-four/backend/pom.xml` 和線上 profile。原因：沿用基礎建置。
  - **Must Read**
    - `plan.md` → Source Code — Why：核對現有專案目錄

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 核對隔離資料、時鐘與獨立連線。

- [ ] T002 [非 TDD] 核對 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java` 的時鐘、先手、真 MySQL 與房間鍵。原因：共用測試環境。
  - **Must Read**
    - `testplan.md` → 環境「資料庫」、環境「邊界時間」 — Why：確定隔離條件
    - `data/data-model.dbml` → `online_rooms.status`、`online_room_members.nickname`、`online_room_members.active_seat`、`online_room_members.assigned_seat`、`online_room_members.left_at`、`online_room_members.ready`、`online_games.result`、`online_games.winner_member_id`、`online_games.ended_at`、`online_moves.turn_number`、`online_moves.column_number`、`online_messages.body` — Why：確認約束與資料前提

**Checkpoint**: 環境與輸入核對完成後才可跑案例。

## Phase 3: User Story 1 - 邀請朋友並完成一局線上對戰 (Priority: P1，開發順序 1)

**Goal**: 邀請朋友並完成一局線上對戰

**Independent Test**: FE-01

### 後端（B1、B2、B3、B4、B5、D1、D2）

- [ ] T003 [US1] /tdd 紅燈 BE-01 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「防止建房未分配房碼或第一席」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-001、FR-016 — Why：判斷需求依據

- [ ] T004 [US1] /tdd 綠燈 BE-01 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「防止建房未分配房碼或第一席」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-001、FR-016 — Why：判斷需求依據

- [ ] T005 [US1] /tdd 重構 BE-01 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「防止建房未分配房碼或第一席」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-001、FR-016 — Why：判斷需求依據

- [ ] T006 [US1] /tdd 紅燈 BE-02 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「防止合法訪客未取得第二席」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-001、FR-002、FR-016 — Why：判斷需求依據

- [ ] T007 [US1] /tdd 綠燈 BE-02 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「防止合法訪客未取得第二席」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-001、FR-002、FR-016 — Why：判斷需求依據

- [ ] T008 [US1] /tdd 重構 BE-02 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「防止合法訪客未取得第二席」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-001、FR-002、FR-016 — Why：判斷需求依據

- [ ] T009 [US1] /tdd 紅燈 BE-03 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「防止兩名訪客取得同一末席」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002、FR-016 — Why：判斷需求依據

- [ ] T010 [US1] /tdd 綠燈 BE-03 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「防止兩名訪客取得同一末席」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002、FR-016 — Why：判斷需求依據

- [ ] T011 [US1] /tdd 重構 BE-03 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「防止兩名訪客取得同一末席」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002、FR-016 — Why：判斷需求依據

- [ ] T012 [US1] /tdd 紅燈 BE-04 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「防止不存在的房碼建立房間」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002 — Why：判斷需求依據

- [ ] T013 [US1] /tdd 綠燈 BE-04 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「防止不存在的房碼建立房間」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002 — Why：判斷需求依據

- [ ] T014 [US1] /tdd 重構 BE-04 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「防止不存在的房碼建立房間」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002 — Why：判斷需求依據

- [ ] T015 [US1] /tdd 紅燈 BE-05 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「建房暱稱的長度與內容限制」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-001 — Why：判斷需求依據

- [ ] T016 [US1] /tdd 綠燈 BE-05 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「建房暱稱的長度與內容限制」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-001 — Why：判斷需求依據

- [ ] T017 [US1] /tdd 重構 BE-05 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「建房暱稱的長度與內容限制」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-001 — Why：判斷需求依據

- [ ] T018 [US1] /tdd 紅燈 BE-06 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「入房碼格式限制」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002 — Why：判斷需求依據

- [ ] T019 [US1] /tdd 綠燈 BE-06 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「入房碼格式限制」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002 — Why：判斷需求依據

- [ ] T020 [US1] /tdd 重構 BE-06 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「入房碼格式限制」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002 — Why：判斷需求依據

- [ ] T021 [US1] /tdd 紅燈 BE-07 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「防止準備操作提前或重複開局」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-003、FR-016 — Why：判斷需求依據

- [ ] T022 [US1] /tdd 綠燈 BE-07 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「防止準備操作提前或重複開局」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-003、FR-016 — Why：判斷需求依據

- [ ] T023 [US1] /tdd 重構 BE-07 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「防止準備操作提前或重複開局」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-003、FR-016 — Why：判斷需求依據

- [ ] T024 [US1] /tdd 紅燈 BE-08 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「防止同步回傳錯誤座位或可見狀態」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-004、FR-011、FR-016 — Why：判斷需求依據

- [ ] T025 [US1] /tdd 綠燈 BE-08 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「防止同步回傳錯誤座位或可見狀態」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-004、FR-011、FR-016 — Why：判斷需求依據

- [ ] T026 [US1] /tdd 重構 BE-08 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「防止同步回傳錯誤座位或可見狀態」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-004、FR-011、FR-016 — Why：判斷需求依據

- [ ] T027 [US1] /tdd 紅燈 BE-09 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「防止合法落子違反重力或換手」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-004、FR-005 — Why：判斷需求依據

- [ ] T028 [US1] /tdd 綠燈 BE-09 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「防止合法落子違反重力或換手」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-004、FR-005 — Why：判斷需求依據

- [ ] T029 [US1] /tdd 重構 BE-09 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「防止合法落子違反重力或換手」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-004、FR-005 — Why：判斷需求依據

- [ ] T030 [US1] /tdd 紅燈 BE-10 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「防止不合法落子改動原局」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005 — Why：判斷需求依據

- [ ] T031 [US1] /tdd 綠燈 BE-10 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「防止不合法落子改動原局」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005 — Why：判斷需求依據

- [ ] T032 [US1] /tdd 重構 BE-10 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「防止不合法落子改動原局」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005 — Why：判斷需求依據

- [ ] T033 [US1] /tdd 紅燈 BE-11 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「防止競爭的同一手生效兩次」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-016、SC-003 — Why：判斷需求依據

- [ ] T034 [US1] /tdd 綠燈 BE-11 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「防止競爭的同一手生效兩次」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-016、SC-003 — Why：判斷需求依據

- [ ] T035 [US1] /tdd 重構 BE-11 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「防止競爭的同一手生效兩次」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-016、SC-003 — Why：判斷需求依據

- [ ] T036 [US1] /tdd 紅燈 BE-12 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「防止重送已確認落子新增棋子」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-015、FR-016 — Why：判斷需求依據

- [ ] T037 [US1] /tdd 綠燈 BE-12 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「防止重送已確認落子新增棋子」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-015、FR-016 — Why：判斷需求依據

- [ ] T038 [US1] /tdd 重構 BE-12 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「防止重送已確認落子新增棋子」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-015、FR-016 — Why：判斷需求依據

- [ ] T039 [US1] /tdd 紅燈 BE-13 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「防止合法末手結算為錯誤結果」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-006、FR-015 — Why：判斷需求依據

- [ ] T040 [US1] /tdd 綠燈 BE-13 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「防止合法末手結算為錯誤結果」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-006、FR-015 — Why：判斷需求依據

- [ ] T041 [US1] /tdd 重構 BE-13 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「防止合法末手結算為錯誤結果」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-006、FR-015 — Why：判斷需求依據

- [ ] T042 [US1] /tdd 紅燈 BE-14 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「防止終局後再接受落子」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-006 — Why：判斷需求依據

- [ ] T043 [US1] /tdd 綠燈 BE-14 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「防止終局後再接受落子」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-006 — Why：判斷需求依據

- [ ] T044 [US1] /tdd 重構 BE-14 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「防止終局後再接受落子」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-006 — Why：判斷需求依據

### Acceptance Journey（F1、F2、F3）

- [ ] T045 [US1] /tdd 紅燈 FE-01 在 `connect-four/frontend` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「雙頁無法用房碼完成同一場直連四」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002 — Why：判斷需求依據

- [ ] T046 [US1] /tdd 綠燈 FE-01 若確認紅燈後另獲授權，才在 `connect-four/frontend/src` 實作「雙頁無法用房碼完成同一場直連四」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002 — Why：判斷需求依據

- [ ] T047 [US1] /tdd 重構 FE-01 另獲授權後才整理 `connect-four/frontend/src` 與對應測試，保持「雙頁無法用房碼完成同一場直連四」的既有斷言。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002 — Why：判斷需求依據

### 前端（F1、F2、F3）

- [ ] T048 [US1] /tdd 紅燈 FE-02 在 `connect-four/frontend` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「入房表單隱去失效與房滿原因」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002 — Why：判斷需求依據

- [ ] T049 [US1] /tdd 綠燈 FE-02 若確認紅燈後另獲授權，才在 `connect-four/frontend/src` 實作「入房表單隱去失效與房滿原因」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002 — Why：判斷需求依據

- [ ] T050 [US1] /tdd 重構 FE-02 另獲授權後才整理 `connect-four/frontend/src` 與對應測試，保持「入房表單隱去失效與房滿原因」的既有斷言。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002 — Why：判斷需求依據

- [ ] T051 [US1] /tdd 紅燈 FE-03 在 `connect-four/frontend` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「舊回覆逆轉已確認盤面」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-004、FR-005 — Why：判斷需求依據

- [ ] T052 [US1] /tdd 綠燈 FE-03 若確認紅燈後另獲授權，才在 `connect-four/frontend/src` 實作「舊回覆逆轉已確認盤面」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-004、FR-005 — Why：判斷需求依據

- [ ] T053 [US1] /tdd 重構 FE-03 另獲授權後才整理 `connect-four/frontend/src` 與對應測試，保持「舊回覆逆轉已確認盤面」的既有斷言。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-004、FR-005 — Why：判斷需求依據

**Checkpoint**: 所有案例有實測證據後才判定故事完成。

## Phase 4: User Story 2 - 離開、斷線或重新整理時取得一致結果 (Priority: P1，開發順序 2)

**Goal**: 離開、斷線或重新整理時取得一致結果

**Independent Test**: FE-04

### 後端（B2、B3、B4、B5、B6、D1、D2、D3）

- [ ] T054 [US2] /tdd 紅燈 BE-15 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「開局前離房後座位未釋出」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-007、FR-016 — Why：判斷需求依據

- [ ] T055 [US2] /tdd 綠燈 BE-15 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「開局前離房後座位未釋出」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-007、FR-016 — Why：判斷需求依據

- [ ] T056 [US2] /tdd 重構 BE-15 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「開局前離房後座位未釋出」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-007、FR-016 — Why：判斷需求依據

- [ ] T057 [US2] /tdd 紅燈 BE-16 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「最後一人離房後房碼仍可用」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002、FR-007 — Why：判斷需求依據

- [ ] T058 [US2] /tdd 綠燈 BE-16 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「最後一人離房後房碼仍可用」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002、FR-007 — Why：判斷需求依據

- [ ] T059 [US2] /tdd 重構 BE-16 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「最後一人離房後房碼仍可用」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-002、FR-007 — Why：判斷需求依據

- [ ] T060 [US2] /tdd 紅燈 BE-17 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「對戰中離房未保存認輸終局」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-008、FR-015、FR-016 — Why：判斷需求依據

- [ ] T061 [US2] /tdd 綠燈 BE-17 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「對戰中離房未保存認輸終局」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-008、FR-015、FR-016 — Why：判斷需求依據

- [ ] T062 [US2] /tdd 重構 BE-17 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「對戰中離房未保存認輸終局」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-008、FR-015、FR-016 — Why：判斷需求依據

- [ ] T063 [US2] /tdd 紅燈 BE-18 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「報到在暫離界線轉換錯誤」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010 — Why：判斷需求依據

- [ ] T064 [US2] /tdd 綠燈 BE-18 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「報到在暫離界線轉換錯誤」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010 — Why：判斷需求依據

- [ ] T065 [US2] /tdd 重構 BE-18 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「報到在暫離界線轉換錯誤」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010 — Why：判斷需求依據

- [ ] T066 [US2] /tdd 紅燈 BE-19 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「未滿 30 秒報到未回原席與原局」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：判斷需求依據

- [ ] T067 [US2] /tdd 綠燈 BE-19 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「未滿 30 秒報到未回原席與原局」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：判斷需求依據

- [ ] T068 [US2] /tdd 重構 BE-19 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「未滿 30 秒報到未回原席與原局」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：判斷需求依據

- [ ] T069 [US2] /tdd 紅燈 BE-20 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「到期報到仍可續期」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-011 — Why：判斷需求依據

- [ ] T070 [US2] /tdd 綠燈 BE-20 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「到期報到仍可續期」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-011 — Why：判斷需求依據

- [ ] T071 [US2] /tdd 重構 BE-20 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「到期報到仍可續期」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-011 — Why：判斷需求依據

- [ ] T072 [US2] /tdd 紅燈 BE-21 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「同步過早判定雙離線的勝負」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010 — Why：判斷需求依據

- [ ] T073 [US2] /tdd 綠燈 BE-21 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「同步過早判定雙離線的勝負」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010 — Why：判斷需求依據

- [ ] T074 [US2] /tdd 重構 BE-21 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「同步過早判定雙離線的勝負」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010 — Why：判斷需求依據

- [ ] T075 [US2] /tdd 紅燈 BE-22 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「重啟後遺失原席或重設期限」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：判斷需求依據

- [ ] T076 [US2] /tdd 綠燈 BE-22 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「重啟後遺失原席或重設期限」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：判斷需求依據

- [ ] T077 [US2] /tdd 重構 BE-22 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「重啟後遺失原席或重設期限」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：判斷需求依據

- [ ] T078 [US2] /tdd 紅燈 BE-23 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「對手剛暫離時原合法落子未拒絕」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-23 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-009、FR-015 — Why：判斷需求依據

- [ ] T079 [US2] /tdd 綠燈 BE-23 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「對手剛暫離時原合法落子未拒絕」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-23 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-009、FR-015 — Why：判斷需求依據

- [ ] T080 [US2] /tdd 重構 BE-23 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「對手剛暫離時原合法落子未拒絕」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-23 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-009、FR-015 — Why：判斷需求依據

- [ ] T081 [US2] /tdd 紅燈 BE-24 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「期限內的當前席落子未計為返回」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-24 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-009、FR-010 — Why：判斷需求依據

- [ ] T082 [US2] /tdd 綠燈 BE-24 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「期限內的當前席落子未計為返回」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-24 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-009、FR-010 — Why：判斷需求依據

- [ ] T083 [US2] /tdd 重構 BE-24 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「期限內的當前席落子未計為返回」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-24 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-009、FR-010 — Why：判斷需求依據

- [ ] T084 [US2] /tdd 紅燈 BE-25 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「返回被落子資格拒絕一併取消」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-25 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-009、FR-010 — Why：判斷需求依據

- [ ] T085 [US2] /tdd 綠燈 BE-25 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「返回被落子資格拒絕一併取消」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-25 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-009、FR-010 — Why：判斷需求依據

- [ ] T086 [US2] /tdd 重構 BE-25 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「返回被落子資格拒絕一併取消」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-25 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-009、FR-010 — Why：判斷需求依據

- [ ] T087 [US2] /tdd 紅燈 BE-26 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineDeadlineV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「對手剛到期時合法落子未先完成逾時裁定」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-26 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-005 — Why：判斷需求依據

- [ ] T088 [US2] /tdd 綠燈 BE-26 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「對手剛到期時合法落子未先完成逾時裁定」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-26 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-005 — Why：判斷需求依據

- [ ] T089 [US2] /tdd 重構 BE-26 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「對手剛到期時合法落子未先完成逾時裁定」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-26 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-005 — Why：判斷需求依據

- [ ] T090 [US2] /tdd 紅燈 BE-27 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「期限內離房未先承認返回」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-27 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008、FR-010、FR-015 — Why：判斷需求依據

- [ ] T091 [US2] /tdd 綠燈 BE-27 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「期限內離房未先承認返回」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-27 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008、FR-010、FR-015 — Why：判斷需求依據

- [ ] T092 [US2] /tdd 重構 BE-27 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「期限內離房未先承認返回」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-27 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008、FR-010、FR-015 — Why：判斷需求依據

- [ ] T093 [US2] /tdd 紅燈 BE-28 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「對手到期時離房錯判成認輸」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-28 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008、FR-010、FR-015 — Why：判斷需求依據

- [ ] T094 [US2] /tdd 綠燈 BE-28 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「對手到期時離房錯判成認輸」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-28 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008、FR-010、FR-015 — Why：判斷需求依據

- [ ] T095 [US2] /tdd 重構 BE-28 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「對手到期時離房錯判成認輸」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-28 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008、FR-010、FR-015 — Why：判斷需求依據

- [ ] T096 [US2] /tdd 紅燈 BE-29 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「暫離玩家離房時漏計返回並錯過逾時勝」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-29 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008、FR-010、FR-015 — Why：判斷需求依據

- [ ] T097 [US2] /tdd 綠燈 BE-29 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「暫離玩家離房時漏計返回並錯過逾時勝」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-29 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008、FR-010、FR-015 — Why：判斷需求依據

- [ ] T098 [US2] /tdd 重構 BE-29 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「暫離玩家離房時漏計返回並錯過逾時勝」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-29 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008、FR-010、FR-015 — Why：判斷需求依據

- [ ] T099 [US2] /tdd 紅燈 BE-30 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「離房覆寫已保存的終局」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-30 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-006、FR-008、FR-016 — Why：判斷需求依據

- [ ] T100 [US2] /tdd 綠燈 BE-30 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「離房覆寫已保存的終局」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-30 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-006、FR-008、FR-016 — Why：判斷需求依據

- [ ] T101 [US2] /tdd 重構 BE-30 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「離房覆寫已保存的終局」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-30 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-006、FR-008、FR-016 — Why：判斷需求依據

- [ ] T102 [US2] /tdd 紅燈 BE-31 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「到期者落子遭拒時遺漏依對手狀態保存裁定」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-31 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-005 — Why：判斷需求依據

- [ ] T103 [US2] /tdd 綠燈 BE-31 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「到期者落子遭拒時遺漏依對手狀態保存裁定」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-31 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-005 — Why：判斷需求依據

- [ ] T104 [US2] /tdd 重構 BE-31 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「到期者落子遭拒時遺漏依對手狀態保存裁定」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-31 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-005 — Why：判斷需求依據

- [ ] T105 [US2] /tdd 紅燈 BE-32 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「到期者離房遭拒時遺漏依對手狀態保存裁定」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-32 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-008 — Why：判斷需求依據

- [ ] T106 [US2] /tdd 綠燈 BE-32 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「到期者離房遭拒時遺漏依對手狀態保存裁定」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-32 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-008 — Why：判斷需求依據

- [ ] T107 [US2] /tdd 重構 BE-32 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「到期者離房遭拒時遺漏依對手狀態保存裁定」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-32 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-008 — Why：判斷需求依據

- [ ] T108 [US2] /tdd 紅燈 BE-33 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「到期者再次準備遭拒時遺漏依對手狀態保存裁定」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-33 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-003 — Why：判斷需求依據

- [ ] T109 [US2] /tdd 綠燈 BE-33 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「到期者再次準備遭拒時遺漏依對手狀態保存裁定」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-33 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-003 — Why：判斷需求依據

- [ ] T110 [US2] /tdd 重構 BE-33 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「到期者再次準備遭拒時遺漏依對手狀態保存裁定」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-33 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-003 — Why：判斷需求依據

- [ ] T111 [US2] /tdd 紅燈 BE-34 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「期限內的再次準備未先承認返回」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-34 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-015、FR-003、FR-016 — Why：判斷需求依據

- [ ] T112 [US2] /tdd 綠燈 BE-34 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「期限內的再次準備未先承認返回」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-34 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-015、FR-003、FR-016 — Why：判斷需求依據

- [ ] T113 [US2] /tdd 重構 BE-34 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「期限內的再次準備未先承認返回」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-34 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-015、FR-003、FR-016 — Why：判斷需求依據

- [ ] T114 [US2] /tdd 紅燈 BE-35 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「在線者再次準備回應未帶原局逾時勝」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-35 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-003、FR-010、FR-015、FR-016 — Why：判斷需求依據

- [ ] T115 [US2] /tdd 綠燈 BE-35 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「在線者再次準備回應未帶原局逾時勝」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-35 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-003、FR-010、FR-015、FR-016 — Why：判斷需求依據

- [ ] T116 [US2] /tdd 重構 BE-35 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「在線者再次準備回應未帶原局逾時勝」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-35 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-003、FR-010、FR-015、FR-016 — Why：判斷需求依據

- [ ] T117 [US2] /tdd 紅燈 BE-36 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「裁定順序讓末手和離房各自確定終局」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-36 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-006、FR-008、FR-016 — Why：判斷需求依據

- [ ] T118 [US2] /tdd 綠燈 BE-36 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「裁定順序讓末手和離房各自確定終局」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-36 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-006、FR-008、FR-016 — Why：判斷需求依據

- [ ] T119 [US2] /tdd 重構 BE-36 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「裁定順序讓末手和離房各自確定終局」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-36 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-006、FR-008、FR-016 — Why：判斷需求依據

- [ ] T120 [US2] /tdd 紅燈 BE-37 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineDeadlineV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「逾時與制勝落子讓棋局出現第二終局」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-37 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-006、FR-010、FR-016 — Why：判斷需求依據

- [ ] T121 [US2] /tdd 綠燈 BE-37 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「逾時與制勝落子讓棋局出現第二終局」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-37 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-006、FR-010、FR-016 — Why：判斷需求依據

- [ ] T122 [US2] /tdd 重構 BE-37 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「逾時與制勝落子讓棋局出現第二終局」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-37 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-005、FR-006、FR-010、FR-016 — Why：判斷需求依據

- [ ] T123 [US2] /tdd 紅燈 BE-38 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「再次準備更新後的期限可跨過原期限」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-38 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-015 — Why：判斷需求依據

- [ ] T124 [US2] /tdd 綠燈 BE-38 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「再次準備更新後的期限可跨過原期限」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-38 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-015 — Why：判斷需求依據

- [ ] T125 [US2] /tdd 重構 BE-38 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「再次準備更新後的期限可跨過原期限」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-38 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-015 — Why：判斷需求依據

### Acceptance Journey（F2、F3、F4）

- [ ] T126 [US2] /tdd 紅燈 FE-04 在 `connect-four/frontend` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「暫離、返回和重啟後兩頁未取得一致結果」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008、FR-009、FR-010、FR-011、FR-015、SC-004 — Why：判斷需求依據

- [ ] T127 [US2] /tdd 綠燈 FE-04 若確認紅燈後另獲授權，才在 `connect-four/frontend/src` 實作「暫離、返回和重啟後兩頁未取得一致結果」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008、FR-009、FR-010、FR-011、FR-015、SC-004 — Why：判斷需求依據

- [ ] T128 [US2] /tdd 重構 FE-04 另獲授權後才整理 `connect-four/frontend/src` 與對應測試，保持「暫離、返回和重啟後兩頁未取得一致結果」的既有斷言。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008、FR-009、FR-010、FR-011、FR-015、SC-004 — Why：判斷需求依據

### 前端（F2、F3、F4）

- [ ] T129 [US2] /tdd 紅燈 FE-05 在 `connect-four/frontend` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「開局前退出後留下者沒有回到候客」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-007 — Why：判斷需求依據

- [ ] T130 [US2] /tdd 綠燈 FE-05 若確認紅燈後另獲授權，才在 `connect-four/frontend/src` 實作「開局前退出後留下者沒有回到候客」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-007 — Why：判斷需求依據

- [ ] T131 [US2] /tdd 重構 FE-05 另獲授權後才整理 `connect-four/frontend/src` 與對應測試，保持「開局前退出後留下者沒有回到候客」的既有斷言。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-007 — Why：判斷需求依據

- [ ] T132 [US2] /tdd 紅燈 FE-06 在 `connect-four/frontend` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「離開確認的取消仍觸發認輸」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008 — Why：判斷需求依據

- [ ] T133 [US2] /tdd 綠燈 FE-06 若確認紅燈後另獲授權，才在 `connect-four/frontend/src` 實作「離開確認的取消仍觸發認輸」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008 — Why：判斷需求依據

- [ ] T134 [US2] /tdd 重構 FE-06 另獲授權後才整理 `connect-four/frontend/src` 與對應測試，保持「離開確認的取消仍觸發認輸」的既有斷言。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-008 — Why：判斷需求依據

**Checkpoint**: 所有案例有實測證據後才判定故事完成。

## Phase 5: User Story 3 - 在同一間房聊天 (Priority: P2，開發順序 3)

**Goal**: 在同一間房聊天

**Independent Test**: FE-07

### 後端（B3、B7、D4）

- [ ] T135 [US3] /tdd 紅燈 BE-39 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「未輪到的原席無法合法聊天」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-39 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-012、FR-013、FR-015 — Why：判斷需求依據

- [ ] T136 [US3] /tdd 綠燈 BE-39 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「未輪到的原席無法合法聊天」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-39 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-012、FR-013、FR-015 — Why：判斷需求依據

- [ ] T137 [US3] /tdd 重構 BE-39 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「未輪到的原席無法合法聊天」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-39 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-012、FR-013、FR-015 — Why：判斷需求依據

- [ ] T138 [US3] /tdd 紅燈 BE-40 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「房外訪客取得或寫入聊天」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-40 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-013、FR-016 — Why：判斷需求依據

- [ ] T139 [US3] /tdd 綠燈 BE-40 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「房外訪客取得或寫入聊天」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-40 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-013、FR-016 — Why：判斷需求依據

- [ ] T140 [US3] /tdd 重構 BE-40 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「房外訪客取得或寫入聊天」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-40 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-013、FR-016 — Why：判斷需求依據

- [ ] T141 [US3] /tdd 紅燈 BE-41 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「無效文字仍進入聊天紀錄」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-41 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-013 — Why：判斷需求依據

- [ ] T142 [US3] /tdd 綠燈 BE-41 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「無效文字仍進入聊天紀錄」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-41 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-013 — Why：判斷需求依據

- [ ] T143 [US3] /tdd 重構 BE-41 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「無效文字仍進入聊天紀錄」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-41 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-013 — Why：判斷需求依據

- [ ] T144 [US3] /tdd 紅燈 BE-42 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「發訊失去回應或重啟後重送造成重複訊息」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-42 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-012、FR-015、FR-016 — Why：判斷需求依據

- [ ] T145 [US3] /tdd 綠燈 BE-42 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「發訊失去回應或重啟後重送造成重複訊息」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-42 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-012、FR-015、FR-016 — Why：判斷需求依據

- [ ] T146 [US3] /tdd 重構 BE-42 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「發訊失去回應或重啟後重送造成重複訊息」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-42 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-012、FR-015、FR-016 — Why：判斷需求依據

- [ ] T147 [US3] /tdd 紅燈 BE-43 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「期限內的發訊未先承認返回」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-43 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-015、FR-012 — Why：判斷需求依據

- [ ] T148 [US3] /tdd 綠燈 BE-43 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「期限內的發訊未先承認返回」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-43 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-015、FR-012 — Why：判斷需求依據

- [ ] T149 [US3] /tdd 重構 BE-43 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「期限內的發訊未先承認返回」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-43 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-015、FR-012 — Why：判斷需求依據

- [ ] T150 [US3] /tdd 紅燈 BE-44 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「到期者發訊遭拒時遺漏依對手狀態保存裁定」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-44 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-012 — Why：判斷需求依據

- [ ] T151 [US3] /tdd 綠燈 BE-44 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「到期者發訊遭拒時遺漏依對手狀態保存裁定」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-44 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-012 — Why：判斷需求依據

- [ ] T152 [US3] /tdd 重構 BE-44 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「到期者發訊遭拒時遺漏依對手狀態保存裁定」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-44 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-012 — Why：判斷需求依據

- [ ] T153 [US3] /tdd 紅燈 BE-45 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「在線者發訊時漏掉剛到期的裁定」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-45 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-012、FR-015 — Why：判斷需求依據

- [ ] T154 [US3] /tdd 綠燈 BE-45 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「在線者發訊時漏掉剛到期的裁定」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-45 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-012、FR-015 — Why：判斷需求依據

- [ ] T155 [US3] /tdd 重構 BE-45 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「在線者發訊時漏掉剛到期的裁定」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-45 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-012、FR-015 — Why：判斷需求依據

- [ ] T156 [US3] /tdd 紅燈 BE-46 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「發訊更新後的期限可跨過原期限」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-46 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-015 — Why：判斷需求依據

- [ ] T157 [US3] /tdd 綠燈 BE-46 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「發訊更新後的期限可跨過原期限」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-46 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-015 — Why：判斷需求依據

- [ ] T158 [US3] /tdd 重構 BE-46 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「發訊更新後的期限可跨過原期限」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-46 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-010、FR-015 — Why：判斷需求依據

- [ ] T159 [US3] /tdd 紅燈 BE-47 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「同時發訊的房內順序一致」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → BE-47 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-012、FR-015、FR-016 — Why：判斷需求依據

- [ ] T160 [US3] /tdd 綠燈 BE-47 若確認紅燈後另獲授權，才在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 實作「同時發訊的房內順序一致」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → BE-47 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-012、FR-015、FR-016 — Why：判斷需求依據

- [ ] T161 [US3] /tdd 重構 BE-47 另獲授權後才整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，保持「同時發訊的房內順序一致」的既有斷言。
  - **Must Read**
    - `testplan.md` → BE-47 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-012、FR-015、FR-016 — Why：判斷需求依據

### Acceptance Journey（F3、F5）

- [ ] T162 [US3] /tdd 紅燈 FE-07 在 `connect-four/frontend` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「房內聊天無法跨頁保存或洩漏到外房」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-012、FR-013、FR-014、FR-015、SC-004、SC-005 — Why：判斷需求依據

- [ ] T163 [US3] /tdd 綠燈 FE-07 若確認紅燈後另獲授權，才在 `connect-four/frontend/src` 實作「房內聊天無法跨頁保存或洩漏到外房」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-012、FR-013、FR-014、FR-015、SC-004、SC-005 — Why：判斷需求依據

- [ ] T164 [US3] /tdd 重構 FE-07 另獲授權後才整理 `connect-four/frontend/src` 與對應測試，保持「房內聊天無法跨頁保存或洩漏到外房」的既有斷言。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-012、FR-013、FR-014、FR-015、SC-004、SC-005 — Why：判斷需求依據

### 前端（F3、F5）

- [ ] T165 [US3] /tdd 紅燈 FE-08 在 `connect-four/frontend` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「舊快照抹去聊天訊息」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → FE-08 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-004、FR-012、FR-015 — Why：判斷需求依據

- [ ] T166 [US3] /tdd 綠燈 FE-08 若確認紅燈後另獲授權，才在 `connect-four/frontend/src` 實作「舊快照抹去聊天訊息」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → FE-08 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-004、FR-012、FR-015 — Why：判斷需求依據

- [ ] T167 [US3] /tdd 重構 FE-08 另獲授權後才整理 `connect-four/frontend/src` 與對應測試，保持「舊快照抹去聊天訊息」的既有斷言。
  - **Must Read**
    - `testplan.md` → FE-08 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-004、FR-012、FR-015 — Why：判斷需求依據

- [ ] T168 [US3] /tdd 紅燈 FE-09 在 `connect-four/frontend` 核對既有覆蓋，缺少時依原輸入與必要斷言驗證「無效聊天缺少可理解的提示」，保留首次執行結果。
  - **Must Read**
    - `testplan.md` → FE-09 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-013 — Why：判斷需求依據

- [ ] T169 [US3] /tdd 綠燈 FE-09 若確認紅燈後另獲授權，才在 `connect-four/frontend/src` 實作「無效聊天缺少可理解的提示」的最小修正與意圖驗證。
  - **Must Read**
    - `testplan.md` → FE-09 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-013 — Why：判斷需求依據

- [ ] T170 [US3] /tdd 重構 FE-09 另獲授權後才整理 `connect-four/frontend/src` 與對應測試，保持「無效聊天缺少可理解的提示」的既有斷言。
  - **Must Read**
    - `testplan.md` → FE-09 — Why：依案例前提、輸入、觀測時點與必須不變逐組核對
    - `spec.md` → FR-013 — Why：判斷需求依據

**Checkpoint**: 所有案例有實測證據後才判定故事完成。

## Phase 6: Polish & Cross-Cutting Concerns

- [ ] T171 [非 TDD] 核對 `connect-four/backend` 的回歸報告及舊案對照。原因：跨故事查驗，禁止以未執行項當成已通過。
  - **Must Read**
    - `plan.md` → 系統介面盤點 — Why：逐介面比對

## Dependencies & Execution Order

Setup → Foundational → US1 → US2 → US3 → Polish。每案先比對現有測試再做紅燈。

## Notes

核准限本次新增的後端回歸測試。檔案保留規劃時狀態，實際進度以改善點與執行紀錄為準。
