---

description: "四子棋線上雙人對戰正式計畫任務對照"
---

# Tasks: 四子棋線上雙人對戰 (Connect Four Online PvP)

這是[正式計畫](testplan.md)的逐案任務對照表。所有方框保留空白，代表本表沒有重新執行紅綠循環。請勿整批重做已交付的功能。先查[實測與補強紀錄](../../docs/挑戰4/第三題-計畫對照/改善點.md)，只有缺少的行為才需要新任務。

- 查原開發紀錄時，搭配[原始任務](tasks-original.md)與[舊計畫](../../docs/挑戰4/第三題-計畫對照/舊計畫-HEAD.md)閱讀。兩版的任務號及案例號各自獨立。
- 從[逐案索引](../../docs/挑戰4/第三題-計畫對照/正式任務對照.md)查詢新舊對應。以現行規格為準，特別注意 BE-32 等待裁定後回傳原終局收據。
- 每案先核對既有測試的輸入、觀測時機及斷言。已覆蓋時記錄佐證，保留首次結果。缺口才補測，確認因預期行為缺失而失敗後才修正。每次重構後重跑，驗收旅程按步驟推進。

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

- [ ] T001 [非 TDD] 核對 `connect-four/backend/pom.xml`、`connect-four/frontend/package.json` 和線上 profile。原因：沿用基礎建置。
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

### 資料庫（D1、D2）

- [ ] T003 [US1] /tdd 紅燈 DB-01 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 核對「房間座位容量由資料庫保護」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → DB-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002、FR-016 — Why：確認適用需求

- [ ] T004 [US1] /tdd 綠燈 DB-01 依「房間座位容量由資料庫保護」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → DB-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002、FR-016 — Why：確認適用需求

- [ ] T005 [US1] /tdd 重構 DB-01 整理 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 與對應測試，重跑「房間座位容量由資料庫保護」及相關回歸。
  - **Must Read**
    - `testplan.md` → DB-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002、FR-016 — Why：確認適用需求

- [ ] T006 [US1] /tdd 紅燈 DB-02 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 核對「同局手數具有唯一性」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → DB-02 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-015、FR-016 — Why：確認適用需求

- [ ] T007 [US1] /tdd 綠燈 DB-02 依「同局手數具有唯一性」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → DB-02 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-015、FR-016 — Why：確認適用需求

- [ ] T008 [US1] /tdd 重構 DB-02 整理 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 與對應測試，重跑「同局手數具有唯一性」及相關回歸。
  - **Must Read**
    - `testplan.md` → DB-02 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-015、FR-016 — Why：確認適用需求

### 後端（B1、B2、B3、B4、B5、D1、D2）

- [ ] T009 [US1] /tdd 紅燈 BE-01 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「防止建房未分配房碼或第一席」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-001、FR-016 — Why：確認適用需求

- [ ] T010 [US1] /tdd 綠燈 BE-01 依「防止建房未分配房碼或第一席」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-001、FR-016 — Why：確認適用需求

- [ ] T011 [US1] /tdd 重構 BE-01 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「防止建房未分配房碼或第一席」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-001、FR-016 — Why：確認適用需求

- [ ] T012 [US1] /tdd 紅燈 BE-02 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「防止合法訪客未取得第二席」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-001、FR-002、FR-016 — Why：確認適用需求

- [ ] T013 [US1] /tdd 綠燈 BE-02 依「防止合法訪客未取得第二席」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-001、FR-002、FR-016 — Why：確認適用需求

- [ ] T014 [US1] /tdd 重構 BE-02 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「防止合法訪客未取得第二席」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-02 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-001、FR-002、FR-016 — Why：確認適用需求

- [ ] T015 [US1] /tdd 紅燈 BE-03 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「防止兩名訪客取得同一末席」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002、FR-016 — Why：確認適用需求

- [ ] T016 [US1] /tdd 綠燈 BE-03 依「防止兩名訪客取得同一末席」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002、FR-016 — Why：確認適用需求

- [ ] T017 [US1] /tdd 重構 BE-03 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「防止兩名訪客取得同一末席」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-03 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002、FR-016 — Why：確認適用需求

- [ ] T018 [US1] /tdd 紅燈 BE-04 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「防止不存在的房碼建立房間」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002 — Why：確認適用需求

- [ ] T019 [US1] /tdd 綠燈 BE-04 依「防止不存在的房碼建立房間」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002 — Why：確認適用需求

- [ ] T020 [US1] /tdd 重構 BE-04 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「防止不存在的房碼建立房間」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-04 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002 — Why：確認適用需求

- [ ] T021 [US1] /tdd 紅燈 BE-05 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「建房暱稱的長度與內容限制」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-001 — Why：確認適用需求

- [ ] T022 [US1] /tdd 綠燈 BE-05 依「建房暱稱的長度與內容限制」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-001 — Why：確認適用需求

- [ ] T023 [US1] /tdd 重構 BE-05 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「建房暱稱的長度與內容限制」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-05 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-001 — Why：確認適用需求

- [ ] T024 [US1] /tdd 紅燈 BE-06 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「入房碼格式限制」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002 — Why：確認適用需求

- [ ] T025 [US1] /tdd 綠燈 BE-06 依「入房碼格式限制」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002 — Why：確認適用需求

- [ ] T026 [US1] /tdd 重構 BE-06 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「入房碼格式限制」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-06 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002 — Why：確認適用需求

- [ ] T027 [US1] /tdd 紅燈 BE-07 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「防止準備操作提前或重複開局」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-003、FR-016 — Why：確認適用需求

- [ ] T028 [US1] /tdd 綠燈 BE-07 依「防止準備操作提前或重複開局」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-003、FR-016 — Why：確認適用需求

- [ ] T029 [US1] /tdd 重構 BE-07 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「防止準備操作提前或重複開局」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-07 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-003、FR-016 — Why：確認適用需求

- [ ] T030 [US1] /tdd 紅燈 BE-08 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「防止同步回傳錯誤座位或可見狀態」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-004、FR-011、FR-016 — Why：確認適用需求

- [ ] T031 [US1] /tdd 綠燈 BE-08 依「防止同步回傳錯誤座位或可見狀態」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-004、FR-011、FR-016 — Why：確認適用需求

- [ ] T032 [US1] /tdd 重構 BE-08 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「防止同步回傳錯誤座位或可見狀態」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-08 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-004、FR-011、FR-016 — Why：確認適用需求

- [ ] T033 [US1] /tdd 紅燈 BE-09 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「防止合法落子違反重力或換手」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-004、FR-005 — Why：確認適用需求

- [ ] T034 [US1] /tdd 綠燈 BE-09 依「防止合法落子違反重力或換手」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-004、FR-005 — Why：確認適用需求

- [ ] T035 [US1] /tdd 重構 BE-09 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「防止合法落子違反重力或換手」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-09 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-004、FR-005 — Why：確認適用需求

- [ ] T036 [US1] /tdd 紅燈 BE-10 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「防止不合法落子改動原局」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005 — Why：確認適用需求

- [ ] T037 [US1] /tdd 綠燈 BE-10 依「防止不合法落子改動原局」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005 — Why：確認適用需求

- [ ] T038 [US1] /tdd 重構 BE-10 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「防止不合法落子改動原局」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-10 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005 — Why：確認適用需求

- [ ] T039 [US1] /tdd 紅燈 BE-11 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「防止競爭的同一手生效兩次」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-016、SC-003 — Why：確認適用需求

- [ ] T040 [US1] /tdd 綠燈 BE-11 依「防止競爭的同一手生效兩次」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-016、SC-003 — Why：確認適用需求

- [ ] T041 [US1] /tdd 重構 BE-11 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「防止競爭的同一手生效兩次」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-11 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-016、SC-003 — Why：確認適用需求

- [ ] T042 [US1] /tdd 紅燈 BE-12 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「防止重送已確認落子新增棋子」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-015、FR-016 — Why：確認適用需求

- [ ] T043 [US1] /tdd 綠燈 BE-12 依「防止重送已確認落子新增棋子」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-015、FR-016 — Why：確認適用需求

- [ ] T044 [US1] /tdd 重構 BE-12 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「防止重送已確認落子新增棋子」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-12 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-015、FR-016 — Why：確認適用需求

- [ ] T045 [US1] /tdd 紅燈 BE-13 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「防止合法末手結算為錯誤結果」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-006、FR-015 — Why：確認適用需求

- [ ] T046 [US1] /tdd 綠燈 BE-13 依「防止合法末手結算為錯誤結果」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-006、FR-015 — Why：確認適用需求

- [ ] T047 [US1] /tdd 重構 BE-13 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「防止合法末手結算為錯誤結果」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-13 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-006、FR-015 — Why：確認適用需求

- [ ] T048 [US1] /tdd 紅燈 BE-14 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「防止終局後再接受落子」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-006 — Why：確認適用需求

- [ ] T049 [US1] /tdd 綠燈 BE-14 依「防止終局後再接受落子」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-006 — Why：確認適用需求

- [ ] T050 [US1] /tdd 重構 BE-14 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「防止終局後再接受落子」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-14 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-006 — Why：確認適用需求

### Acceptance Journey（F1、F2、F3）

- [ ] T051 [US1] /tdd 紅燈 FE-01 在 `connect-four/frontend/e2e/online/online-game.spec.js` 核對「雙頁無法用房碼完成同一場直連四」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002 — Why：確認適用需求

- [ ] T052 [US1] /tdd 綠燈 FE-01 依「雙頁無法用房碼完成同一場直連四」的預期輸出，在 `connect-four/frontend/src/components/OnlineRoom.vue` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002 — Why：確認適用需求

- [ ] T053 [US1] /tdd 重構 FE-01 整理 `connect-four/frontend/src/components/OnlineRoom.vue` 與對應測試，重跑「雙頁無法用房碼完成同一場直連四」及相關回歸。
  - **Must Read**
    - `testplan.md` → FE-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002 — Why：確認適用需求

### 前端（F1、F2、F3）

- [ ] T054 [US1] /tdd 紅燈 FE-02 在 `connect-four/frontend/e2e/online/lobby.spec.js` 核對「入房表單隱去失效與房滿原因」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002 — Why：確認適用需求

- [ ] T055 [US1] /tdd 綠燈 FE-02 依「入房表單隱去失效與房滿原因」的預期輸出，在 `connect-four/frontend/src/components/OnlineRoom.vue` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002 — Why：確認適用需求

- [ ] T056 [US1] /tdd 重構 FE-02 整理 `connect-four/frontend/src/components/OnlineRoom.vue` 與對應測試，重跑「入房表單隱去失效與房滿原因」及相關回歸。
  - **Must Read**
    - `testplan.md` → FE-02 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002 — Why：確認適用需求

- [ ] T057 [US1] /tdd 紅燈 FE-03 在 `connect-four/frontend/e2e/online/online-game.spec.js` 核對「舊回覆逆轉已確認盤面」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-004、FR-005 — Why：確認適用需求

- [ ] T058 [US1] /tdd 綠燈 FE-03 依「舊回覆逆轉已確認盤面」的預期輸出，在 `connect-four/frontend/src/onlineRoomSnapshot.js` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-004、FR-005 — Why：確認適用需求

- [ ] T059 [US1] /tdd 重構 FE-03 整理 `connect-four/frontend/src/onlineRoomSnapshot.js` 與對應測試，重跑「舊回覆逆轉已確認盤面」及相關回歸。
  - **Must Read**
    - `testplan.md` → FE-03 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-004、FR-005 — Why：確認適用需求

### NFR 驗證（F3）

- [ ] T060 [US1] [非 TDD] NF-01 在 `connect-four/frontend/e2e/online/online-game.spec.js` 量測十手雙頁同步，逐筆確認不超過 2 秒。原因：屬效能驗收。
  - **Must Read**
    - `testplan.md` → NF-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → NFR-001、SC-002 — Why：確認適用需求

**Checkpoint**: 逐案核對行為與證據，分開記錄已驗證與未執行範圍。

## Phase 4: User Story 2 - 離開、斷線或重新整理時取得一致結果 (Priority: P1，開發順序 2)

**Goal**: 離開、斷線或重新整理時取得一致結果

**Independent Test**: FE-04

### 資料庫（D2、D3）

- [ ] T061 [US2] /tdd 紅燈 DB-03 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 核對「重啟後保留已提交的落子」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → DB-03 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-011、FR-015、SC-004 — Why：確認適用需求

- [ ] T062 [US2] /tdd 綠燈 DB-03 依「重啟後保留已提交的落子」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → DB-03 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-011、FR-015、SC-004 — Why：確認適用需求

- [ ] T063 [US2] /tdd 重構 DB-03 整理 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 與對應測試，重跑「重啟後保留已提交的落子」及相關回歸。
  - **Must Read**
    - `testplan.md` → DB-03 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-011、FR-015、SC-004 — Why：確認適用需求

### 後端（B2、B3、B4、B5、B6、D1、D2、D3）

- [ ] T064 [US2] /tdd 紅燈 DO-01 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomTest.java` 核對「線上房間用可控制時鐘判定暫離」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → DO-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009 — Why：確認適用需求

- [ ] T065 [US2] /tdd 綠燈 DO-01 依「線上房間用可控制時鐘判定暫離」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → DO-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009 — Why：確認適用需求

- [ ] T066 [US2] /tdd 重構 DO-01 整理 `connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 與對應測試，重跑「線上房間用可控制時鐘判定暫離」及相關回歸。
  - **Must Read**
    - `testplan.md` → DO-01 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009 — Why：確認適用需求

- [ ] T067 [US2] /tdd 紅燈 DO-02 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomTest.java` 核對「線上房間用可控制時鐘裁定雙方逾時」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → DO-02 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010 — Why：確認適用需求

- [ ] T068 [US2] /tdd 綠燈 DO-02 依「線上房間用可控制時鐘裁定雙方逾時」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → DO-02 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010 — Why：確認適用需求

- [ ] T069 [US2] /tdd 重構 DO-02 整理 `connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java` 與對應測試，重跑「線上房間用可控制時鐘裁定雙方逾時」及相關回歸。
  - **Must Read**
    - `testplan.md` → DO-02 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010 — Why：確認適用需求

- [ ] T070 [US2] /tdd 紅燈 BE-15 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「開局前離房後座位未釋出」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-007、FR-016 — Why：確認適用需求

- [ ] T071 [US2] /tdd 綠燈 BE-15 依「開局前離房後座位未釋出」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-007、FR-016 — Why：確認適用需求

- [ ] T072 [US2] /tdd 重構 BE-15 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「開局前離房後座位未釋出」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-15 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-007、FR-016 — Why：確認適用需求

- [ ] T073 [US2] /tdd 紅燈 BE-16 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「最後一人離房後房碼仍可用」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002、FR-007 — Why：確認適用需求

- [ ] T074 [US2] /tdd 綠燈 BE-16 依「最後一人離房後房碼仍可用」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002、FR-007 — Why：確認適用需求

- [ ] T075 [US2] /tdd 重構 BE-16 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「最後一人離房後房碼仍可用」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-16 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-002、FR-007 — Why：確認適用需求

- [ ] T076 [US2] /tdd 紅燈 BE-17 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「對戰中離房未保存認輸終局」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-008、FR-015、FR-016 — Why：確認適用需求

- [ ] T077 [US2] /tdd 綠燈 BE-17 依「對戰中離房未保存認輸終局」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-008、FR-015、FR-016 — Why：確認適用需求

- [ ] T078 [US2] /tdd 重構 BE-17 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「對戰中離房未保存認輸終局」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-17 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-008、FR-015、FR-016 — Why：確認適用需求

- [ ] T079 [US2] /tdd 紅燈 BE-18 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「報到在暫離界線轉換錯誤」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010 — Why：確認適用需求

- [ ] T080 [US2] /tdd 綠燈 BE-18 依「報到在暫離界線轉換錯誤」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010 — Why：確認適用需求

- [ ] T081 [US2] /tdd 重構 BE-18 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「報到在暫離界線轉換錯誤」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-18 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010 — Why：確認適用需求

- [ ] T082 [US2] /tdd 紅燈 BE-19 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「未滿 30 秒報到未回原席與原局」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：確認適用需求

- [ ] T083 [US2] /tdd 綠燈 BE-19 依「未滿 30 秒報到未回原席與原局」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：確認適用需求

- [ ] T084 [US2] /tdd 重構 BE-19 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「未滿 30 秒報到未回原席與原局」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-19 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：確認適用需求

- [ ] T085 [US2] /tdd 紅燈 BE-20 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「到期報到仍可續期」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-011 — Why：確認適用需求

- [ ] T086 [US2] /tdd 綠燈 BE-20 依「到期報到仍可續期」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-011 — Why：確認適用需求

- [ ] T087 [US2] /tdd 重構 BE-20 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「到期報到仍可續期」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-20 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-011 — Why：確認適用需求

- [ ] T088 [US2] /tdd 紅燈 BE-21 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「同步過早判定雙離線的勝負」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010 — Why：確認適用需求

- [ ] T089 [US2] /tdd 綠燈 BE-21 依「同步過早判定雙離線的勝負」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010 — Why：確認適用需求

- [ ] T090 [US2] /tdd 重構 BE-21 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「同步過早判定雙離線的勝負」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-21 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010 — Why：確認適用需求

- [ ] T091 [US2] /tdd 紅燈 BE-22 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「重啟後遺失原席或重設期限」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：確認適用需求

- [ ] T092 [US2] /tdd 綠燈 BE-22 依「重啟後遺失原席或重設期限」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：確認適用需求

- [ ] T093 [US2] /tdd 重構 BE-22 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「重啟後遺失原席或重設期限」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-22 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-011、FR-015、SC-004 — Why：確認適用需求

- [ ] T094 [US2] /tdd 紅燈 BE-23 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「對手剛暫離時原合法落子未拒絕」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-23 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-009、FR-015 — Why：確認適用需求

- [ ] T095 [US2] /tdd 綠燈 BE-23 依「對手剛暫離時原合法落子未拒絕」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-23 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-009、FR-015 — Why：確認適用需求

- [ ] T096 [US2] /tdd 重構 BE-23 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「對手剛暫離時原合法落子未拒絕」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-23 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-009、FR-015 — Why：確認適用需求

- [ ] T097 [US2] /tdd 紅燈 BE-24 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「期限內的當前席落子未計為返回」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-24 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-009、FR-010 — Why：確認適用需求

- [ ] T098 [US2] /tdd 綠燈 BE-24 依「期限內的當前席落子未計為返回」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-24 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-009、FR-010 — Why：確認適用需求

- [ ] T099 [US2] /tdd 重構 BE-24 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「期限內的當前席落子未計為返回」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-24 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-009、FR-010 — Why：確認適用需求

- [ ] T100 [US2] /tdd 紅燈 BE-25 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「返回被落子資格拒絕一併取消」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-25 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-009、FR-010 — Why：確認適用需求

- [ ] T101 [US2] /tdd 綠燈 BE-25 依「返回被落子資格拒絕一併取消」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-25 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-009、FR-010 — Why：確認適用需求

- [ ] T102 [US2] /tdd 重構 BE-25 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「返回被落子資格拒絕一併取消」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-25 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-009、FR-010 — Why：確認適用需求

- [ ] T103 [US2] /tdd 紅燈 BE-26 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineDeadlineV7IT.java` 核對「對手剛到期時合法落子未先完成逾時裁定」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-26 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-005 — Why：確認適用需求

- [ ] T104 [US2] /tdd 綠燈 BE-26 依「對手剛到期時合法落子未先完成逾時裁定」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-26 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-005 — Why：確認適用需求

- [ ] T105 [US2] /tdd 重構 BE-26 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「對手剛到期時合法落子未先完成逾時裁定」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-26 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-005 — Why：確認適用需求

- [ ] T106 [US2] /tdd 紅燈 BE-27 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「期限內離房未先承認返回」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-27 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008、FR-010、FR-015 — Why：確認適用需求

- [ ] T107 [US2] /tdd 綠燈 BE-27 依「期限內離房未先承認返回」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-27 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008、FR-010、FR-015 — Why：確認適用需求

- [ ] T108 [US2] /tdd 重構 BE-27 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「期限內離房未先承認返回」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-27 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008、FR-010、FR-015 — Why：確認適用需求

- [ ] T109 [US2] /tdd 紅燈 BE-28 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「對手到期時離房錯判成認輸」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-28 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008、FR-010、FR-015 — Why：確認適用需求

- [ ] T110 [US2] /tdd 綠燈 BE-28 依「對手到期時離房錯判成認輸」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-28 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008、FR-010、FR-015 — Why：確認適用需求

- [ ] T111 [US2] /tdd 重構 BE-28 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「對手到期時離房錯判成認輸」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-28 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008、FR-010、FR-015 — Why：確認適用需求

- [ ] T112 [US2] /tdd 紅燈 BE-29 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「暫離玩家離房時漏計返回並錯過逾時勝」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-29 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008、FR-010、FR-015 — Why：確認適用需求

- [ ] T113 [US2] /tdd 綠燈 BE-29 依「暫離玩家離房時漏計返回並錯過逾時勝」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-29 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008、FR-010、FR-015 — Why：確認適用需求

- [ ] T114 [US2] /tdd 重構 BE-29 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「暫離玩家離房時漏計返回並錯過逾時勝」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-29 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008、FR-010、FR-015 — Why：確認適用需求

- [ ] T115 [US2] /tdd 紅燈 BE-30 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「離房覆寫已保存的終局」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-30 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-006、FR-008、FR-016 — Why：確認適用需求

- [ ] T116 [US2] /tdd 綠燈 BE-30 依「離房覆寫已保存的終局」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-30 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-006、FR-008、FR-016 — Why：確認適用需求

- [ ] T117 [US2] /tdd 重構 BE-30 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「離房覆寫已保存的終局」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-30 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-006、FR-008、FR-016 — Why：確認適用需求

- [ ] T118 [US2] /tdd 紅燈 BE-31 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「到期者落子遭拒時遺漏依對手狀態保存裁定」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-31 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-005 — Why：確認適用需求

- [ ] T119 [US2] /tdd 綠燈 BE-31 依「到期者落子遭拒時遺漏依對手狀態保存裁定」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-31 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-005 — Why：確認適用需求

- [ ] T120 [US2] /tdd 重構 BE-31 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「到期者落子遭拒時遺漏依對手狀態保存裁定」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-31 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-005 — Why：確認適用需求

- [ ] T121 [US2] /tdd 紅燈 BE-32 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「到期者離房等待裁定並重送原終局收據」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-32 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-008 — Why：確認適用需求

- [ ] T122 [US2] /tdd 綠燈 BE-32 依「到期者離房等待裁定並重送原終局收據」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-32 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-008 — Why：確認適用需求

- [ ] T123 [US2] /tdd 重構 BE-32 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「到期者離房等待裁定並重送原終局收據」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-32 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-008 — Why：確認適用需求

- [ ] T124 [US2] /tdd 紅燈 BE-33 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「到期者再次準備遭拒時遺漏依對手狀態保存裁定」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-33 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-003 — Why：確認適用需求

- [ ] T125 [US2] /tdd 綠燈 BE-33 依「到期者再次準備遭拒時遺漏依對手狀態保存裁定」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-33 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-003 — Why：確認適用需求

- [ ] T126 [US2] /tdd 重構 BE-33 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「到期者再次準備遭拒時遺漏依對手狀態保存裁定」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-33 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-003 — Why：確認適用需求

- [ ] T127 [US2] /tdd 紅燈 BE-34 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「期限內的再次準備未先承認返回」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-34 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-015、FR-003、FR-016 — Why：確認適用需求

- [ ] T128 [US2] /tdd 綠燈 BE-34 依「期限內的再次準備未先承認返回」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-34 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-015、FR-003、FR-016 — Why：確認適用需求

- [ ] T129 [US2] /tdd 重構 BE-34 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「期限內的再次準備未先承認返回」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-34 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-015、FR-003、FR-016 — Why：確認適用需求

- [ ] T130 [US2] /tdd 紅燈 BE-35 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「在線者再次準備回應未帶原局逾時勝」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-35 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-003、FR-010、FR-015、FR-016 — Why：確認適用需求

- [ ] T131 [US2] /tdd 綠燈 BE-35 依「在線者再次準備回應未帶原局逾時勝」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-35 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-003、FR-010、FR-015、FR-016 — Why：確認適用需求

- [ ] T132 [US2] /tdd 重構 BE-35 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「在線者再次準備回應未帶原局逾時勝」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-35 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-003、FR-010、FR-015、FR-016 — Why：確認適用需求

- [ ] T133 [US2] /tdd 紅燈 BE-36 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「裁定順序讓末手和離房各自確定終局」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-36 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-006、FR-008、FR-016 — Why：確認適用需求

- [ ] T134 [US2] /tdd 綠燈 BE-36 依「裁定順序讓末手和離房各自確定終局」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-36 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-006、FR-008、FR-016 — Why：確認適用需求

- [ ] T135 [US2] /tdd 重構 BE-36 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「裁定順序讓末手和離房各自確定終局」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-36 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-006、FR-008、FR-016 — Why：確認適用需求

- [ ] T136 [US2] /tdd 紅燈 BE-37 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineDeadlineV7IT.java` 核對「逾時與制勝落子讓棋局出現第二終局」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-37 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-006、FR-010、FR-016 — Why：確認適用需求

- [ ] T137 [US2] /tdd 綠燈 BE-37 依「逾時與制勝落子讓棋局出現第二終局」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-37 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-006、FR-010、FR-016 — Why：確認適用需求

- [ ] T138 [US2] /tdd 重構 BE-37 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「逾時與制勝落子讓棋局出現第二終局」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-37 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-005、FR-006、FR-010、FR-016 — Why：確認適用需求

- [ ] T139 [US2] /tdd 紅燈 BE-38 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「再次準備更新後的期限可跨過原期限」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-38 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-015 — Why：確認適用需求

- [ ] T140 [US2] /tdd 綠燈 BE-38 依「再次準備更新後的期限可跨過原期限」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-38 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-015 — Why：確認適用需求

- [ ] T141 [US2] /tdd 重構 BE-38 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「再次準備更新後的期限可跨過原期限」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-38 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-015 — Why：確認適用需求

### Acceptance Journey（F2、F3、F4）

- [ ] T142 [US2] /tdd 紅燈 FE-04 在 `connect-four/frontend/e2e/online/online-game.spec.js` 核對「暫離、返回和重啟後兩頁未取得一致結果」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008、FR-009、FR-010、FR-011、FR-015、SC-004 — Why：確認適用需求

- [ ] T143 [US2] /tdd 綠燈 FE-04 依「暫離、返回和重啟後兩頁未取得一致結果」的預期輸出，在 `connect-four/frontend/src/components/OnlineRoom.vue` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008、FR-009、FR-010、FR-011、FR-015、SC-004 — Why：確認適用需求

- [ ] T144 [US2] /tdd 重構 FE-04 整理 `connect-four/frontend/src/components/OnlineRoom.vue` 與對應測試，重跑「暫離、返回和重啟後兩頁未取得一致結果」及相關回歸。
  - **Must Read**
    - `testplan.md` → FE-04 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008、FR-009、FR-010、FR-011、FR-015、SC-004 — Why：確認適用需求

### 前端（F2、F3、F4）

- [ ] T145 [US2] /tdd 紅燈 FE-05 在 `connect-four/frontend/e2e/online/lobby.spec.js` 核對「開局前退出後留下者沒有回到候客」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-007 — Why：確認適用需求

- [ ] T146 [US2] /tdd 綠燈 FE-05 依「開局前退出後留下者沒有回到候客」的預期輸出，在 `connect-four/frontend/src/components/OnlineRoom.vue` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-007 — Why：確認適用需求

- [ ] T147 [US2] /tdd 重構 FE-05 整理 `connect-four/frontend/src/components/OnlineRoom.vue` 與對應測試，重跑「開局前退出後留下者沒有回到候客」及相關回歸。
  - **Must Read**
    - `testplan.md` → FE-05 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-007 — Why：確認適用需求

- [ ] T148 [US2] /tdd 紅燈 FE-06 在 `connect-four/frontend/e2e/online/online-game.spec.js` 核對「離開確認的取消仍觸發認輸」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008 — Why：確認適用需求

- [ ] T149 [US2] /tdd 綠燈 FE-06 依「離開確認的取消仍觸發認輸」的預期輸出，在 `connect-four/frontend/src/components/OnlineRoom.vue` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008 — Why：確認適用需求

- [ ] T150 [US2] /tdd 重構 FE-06 整理 `connect-four/frontend/src/components/OnlineRoom.vue` 與對應測試，重跑「離開確認的取消仍觸發認輸」及相關回歸。
  - **Must Read**
    - `testplan.md` → FE-06 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-008 — Why：確認適用需求

**Checkpoint**: 逐案核對行為與證據，分開記錄已驗證與未執行範圍。

## Phase 5: User Story 3 - 在同一間房聊天 (Priority: P2，開發順序 3)

**Goal**: 在同一間房聊天

**Independent Test**: FE-07

### 資料庫（D4）

- [ ] T151 [US3] /tdd 紅燈 DB-04 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java` 核對「訊息同操作重送只寫一次」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → DB-04 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-015、FR-016 — Why：確認適用需求

- [ ] T152 [US3] /tdd 綠燈 DB-04 依「訊息同操作重送只寫一次」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → DB-04 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-015、FR-016 — Why：確認適用需求

- [ ] T153 [US3] /tdd 重構 DB-04 整理 `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java` 與對應測試，重跑「訊息同操作重送只寫一次」及相關回歸。
  - **Must Read**
    - `testplan.md` → DB-04 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-015、FR-016 — Why：確認適用需求

### 後端（B3、B7、D4）

- [ ] T154 [US3] /tdd 紅燈 BE-39 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「未輪到的原席無法合法聊天」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-39 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-012、FR-013、FR-015 — Why：確認適用需求

- [ ] T155 [US3] /tdd 綠燈 BE-39 依「未輪到的原席無法合法聊天」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-39 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-012、FR-013、FR-015 — Why：確認適用需求

- [ ] T156 [US3] /tdd 重構 BE-39 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「未輪到的原席無法合法聊天」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-39 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-012、FR-013、FR-015 — Why：確認適用需求

- [ ] T157 [US3] /tdd 紅燈 BE-40 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java` 核對「房外訪客取得或寫入聊天」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-40 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-013、FR-016 — Why：確認適用需求

- [ ] T158 [US3] /tdd 綠燈 BE-40 依「房外訪客取得或寫入聊天」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-40 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-013、FR-016 — Why：確認適用需求

- [ ] T159 [US3] /tdd 重構 BE-40 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「房外訪客取得或寫入聊天」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-40 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-013、FR-016 — Why：確認適用需求

- [ ] T160 [US3] /tdd 紅燈 BE-41 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「無效文字仍進入聊天紀錄」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-41 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-013 — Why：確認適用需求

- [ ] T161 [US3] /tdd 綠燈 BE-41 依「無效文字仍進入聊天紀錄」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-41 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-013 — Why：確認適用需求

- [ ] T162 [US3] /tdd 重構 BE-41 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「無效文字仍進入聊天紀錄」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-41 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-013 — Why：確認適用需求

- [ ] T163 [US3] /tdd 紅燈 BE-42 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「發訊失去回應或重啟後重送造成重複訊息」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-42 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-012、FR-015、FR-016 — Why：確認適用需求

- [ ] T164 [US3] /tdd 綠燈 BE-42 依「發訊失去回應或重啟後重送造成重複訊息」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-42 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-012、FR-015、FR-016 — Why：確認適用需求

- [ ] T165 [US3] /tdd 重構 BE-42 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「發訊失去回應或重啟後重送造成重複訊息」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-42 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-012、FR-015、FR-016 — Why：確認適用需求

- [ ] T166 [US3] /tdd 紅燈 BE-43 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「期限內的發訊未先承認返回」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-43 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-015、FR-012 — Why：確認適用需求

- [ ] T167 [US3] /tdd 綠燈 BE-43 依「期限內的發訊未先承認返回」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-43 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-015、FR-012 — Why：確認適用需求

- [ ] T168 [US3] /tdd 重構 BE-43 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「期限內的發訊未先承認返回」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-43 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-015、FR-012 — Why：確認適用需求

- [ ] T169 [US3] /tdd 紅燈 BE-44 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「到期者發訊遭拒時遺漏依對手狀態保存裁定」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-44 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-012 — Why：確認適用需求

- [ ] T170 [US3] /tdd 綠燈 BE-44 依「到期者發訊遭拒時遺漏依對手狀態保存裁定」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-44 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-012 — Why：確認適用需求

- [ ] T171 [US3] /tdd 重構 BE-44 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「到期者發訊遭拒時遺漏依對手狀態保存裁定」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-44 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-009、FR-010、FR-015、FR-016、FR-012 — Why：確認適用需求

- [ ] T172 [US3] /tdd 紅燈 BE-45 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「在線者發訊時漏掉剛到期的裁定」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-45 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-012、FR-015 — Why：確認適用需求

- [ ] T173 [US3] /tdd 綠燈 BE-45 依「在線者發訊時漏掉剛到期的裁定」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-45 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-012、FR-015 — Why：確認適用需求

- [ ] T174 [US3] /tdd 重構 BE-45 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「在線者發訊時漏掉剛到期的裁定」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-45 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-012、FR-015 — Why：確認適用需求

- [ ] T175 [US3] /tdd 紅燈 BE-46 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「發訊更新後的期限可跨過原期限」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-46 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-015 — Why：確認適用需求

- [ ] T176 [US3] /tdd 綠燈 BE-46 依「發訊更新後的期限可跨過原期限」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-46 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-015 — Why：確認適用需求

- [ ] T177 [US3] /tdd 重構 BE-46 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「發訊更新後的期限可跨過原期限」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-46 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-010、FR-015 — Why：確認適用需求

- [ ] T178 [US3] /tdd 紅燈 BE-47 在 `connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomV7IT.java` 核對「同時發訊的房內順序一致」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → BE-47 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-012、FR-015、FR-016 — Why：確認適用需求

- [ ] T179 [US3] /tdd 綠燈 BE-47 依「同時發訊的房內順序一致」的預期輸出，在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → BE-47 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-012、FR-015、FR-016 — Why：確認適用需求

- [ ] T180 [US3] /tdd 重構 BE-47 整理 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java` 與對應測試，重跑「同時發訊的房內順序一致」及相關回歸。
  - **Must Read**
    - `testplan.md` → BE-47 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-012、FR-015、FR-016 — Why：確認適用需求

### Acceptance Journey（F3、F5）

- [ ] T181 [US3] /tdd 紅燈 FE-07 在 `connect-four/frontend/e2e/online/online-game.spec.js` 核對「房內聊天無法跨頁保存或洩漏到外房」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-012、FR-013、FR-014、FR-015、SC-004、SC-005 — Why：確認適用需求

- [ ] T182 [US3] /tdd 綠燈 FE-07 依「房內聊天無法跨頁保存或洩漏到外房」的預期輸出，在 `connect-four/frontend/src/components/OnlineRoom.vue` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-012、FR-013、FR-014、FR-015、SC-004、SC-005 — Why：確認適用需求

- [ ] T183 [US3] /tdd 重構 FE-07 整理 `connect-four/frontend/src/components/OnlineRoom.vue` 與對應測試，重跑「房內聊天無法跨頁保存或洩漏到外房」及相關回歸。
  - **Must Read**
    - `testplan.md` → FE-07 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-012、FR-013、FR-014、FR-015、SC-004、SC-005 — Why：確認適用需求

### 前端（F3、F5）

- [ ] T184 [US3] /tdd 紅燈 FE-08 在 `connect-four/frontend/e2e/online/online-game.spec.js` 核對「舊快照抹去聊天訊息」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → FE-08 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-004、FR-012、FR-015 — Why：確認適用需求

- [ ] T185 [US3] /tdd 綠燈 FE-08 依「舊快照抹去聊天訊息」的預期輸出，在 `connect-four/frontend/src/onlineRoomSnapshot.js` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → FE-08 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-004、FR-012、FR-015 — Why：確認適用需求

- [ ] T186 [US3] /tdd 重構 FE-08 整理 `connect-four/frontend/src/onlineRoomSnapshot.js` 與對應測試，重跑「舊快照抹去聊天訊息」及相關回歸。
  - **Must Read**
    - `testplan.md` → FE-08 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-004、FR-012、FR-015 — Why：確認適用需求

- [ ] T187 [US3] /tdd 紅燈 FE-09 在 `connect-four/frontend/e2e/online/online-game.spec.js` 核對「無效聊天缺少可理解的提示」，補測缺口並保留首跑結果。
  - **Must Read**
    - `testplan.md` → FE-09 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-013 — Why：確認適用需求

- [ ] T188 [US3] /tdd 綠燈 FE-09 依「無效聊天缺少可理解的提示」的預期輸出，在 `connect-four/frontend/src/components/OnlineRoom.vue` 做最小修正，驗證斷言能抓錯。
  - **Must Read**
    - `testplan.md` → FE-09 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-013 — Why：確認適用需求

- [ ] T189 [US3] /tdd 重構 FE-09 整理 `connect-four/frontend/src/components/OnlineRoom.vue` 與對應測試，重跑「無效聊天缺少可理解的提示」及相關回歸。
  - **Must Read**
    - `testplan.md` → FE-09 — Why：核對操作、觀測時點與預期結果
    - `spec.md` → FR-013 — Why：確認適用需求

**Checkpoint**: 逐案核對行為與證據，分開記錄已驗證與未執行範圍。

## Phase 6: Polish & Cross-Cutting Concerns

- [ ] T190 [非 TDD] 核對 `connect-four/backend`、`connect-four/frontend` 的回歸報告及舊案對照。原因：跨故事查驗，禁止以未執行項當成已通過。
  - **Must Read**
    - `plan.md` → 系統介面盤點 — Why：逐介面比對

## Dependencies & Execution Order

Setup → Foundational → US1 → US2 → US3 → Polish。每案先比對現有測試再做紅燈。
