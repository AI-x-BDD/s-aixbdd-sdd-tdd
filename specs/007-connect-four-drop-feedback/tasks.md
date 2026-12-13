---

description: "Task list for 落子手感 implementation"
---

# Tasks: 落子手感 (Drop Feedback)

**Input**: Design documents from `/specs/007-connect-four-drop-feedback/`（依下方 Reference Loading Contract 按任務載入）

**Tests**: 依 `testplan.md` 開發。User Story Phase 中，testplan.md 的每個 TDD Slice 與 Acceptance Journey 拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例、環境設定與文件標成 `[非 TDD]`，並寫出原因。保留舊回歸，新增案例以編號開頭。

**Organization**: User Story Phase 依 testplan.md「開發順序」排列（US1 → US2）。每個 Phase 內依 testplan.md 的案例順序分組：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證；組標題列出介面編號。每個任務下方以 Must Read／Optional 列出執行時要讀的文件部位。

## Reference Loading Contract

執行本檔的任務時，依下列規則載入 `/specs/007-connect-four-drop-feedback/` 的文件：

1. 開工前只讀本檔，不預先讀 spec package 的其他文件。
2. 每個任務下方列出它的參考，分兩級：
   - **Must Read**：開始這個任務前一定要讀完的部位。
   - **Optional**：只在遇到該項 Why 描述的情況時才讀。
3. 每項參考寫成 `` `檔案` → 部位 — Why：理由 ``。Why 說明這個部位決定任務的哪一部分，讀的時候以它為重點。
4. 只讀列出的部位，不讀整份文件。部位以文件內可搜尋的識別字定位：
   - `testplan.md`：案例編號（例如 `BE-04`）、Fixture 名稱、「測試組」表的測試組名稱、「環境」段的項目名稱
   - ui/plan.md：操作編號。research.md：章節。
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

- 以 repo 根目錄為準。前端測試命令在 connect-four/frontend 執行。

---

## Phase 1: Setup (Shared Infrastructure)

沿用現有 Vite 與 Vue，無新增依賴。

## Phase 2: Foundational (Blocking Prerequisites)

沿用既有測試環境。以 Step 0 隔離埠檢查與 mysql-e2e 健康狀態為啟動前提。

## Phase 3: User Story 1 - 看見棋子撞擊 (Priority: P1，開發順序 1)

**Goal**: 看見棋子撞擊

**Independent Test**: 執行 testplan.md 的 FE-01。

### Acceptance Journey（F1）

- [X] T001 [US1] /tdd 紅燈 FE-01 在 `connect-four/frontend/e2e/online/online-game.spec.js` 驗證固定提示、落下與回彈、雙頁新手播放一次，確認行為缺口（FR-001、FR-002、FR-003、SC-001、SC-002）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：依具體步驟和輸出驗證
    - `ui/plan.md` → §3.3、§4、§5 — Why：沿用操作與狀態文字

- [X] T002 [US1] /tdd 綠燈 FE-01 在 `connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/src/components/GameBoard.vue`、`connect-four/frontend/src/onlineRoomSnapshot.js` 實作固定提示、落下與回彈、雙頁新手播放一次，跑測試組並查核意圖（FR-001、FR-002、FR-003、SC-001、SC-002）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：依具體步驟和輸出驗證
    - `ui/plan.md` → §3.3、§4、§5 — Why：沿用操作與狀態文字

- [X] T003 [US1] /tdd 重構 FE-01 檢查 `connect-four/frontend/src/components/OnlineRoom.vue`、`connect-four/frontend/src/components/GameBoard.vue`、`connect-four/frontend/src/onlineRoomSnapshot.js` 與 `connect-four/frontend/e2e/online/online-game.spec.js` 的重複邏輯，保持測試通過（FR-001、FR-002、FR-003、SC-001、SC-002）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：依具體步驟和輸出驗證
    - `ui/plan.md` → §3.3、§4、§5 — Why：沿用操作與狀態文字

**Checkpoint**: 線上雙頁位移與回彈檢查通過。

## Phase 4: User Story 2 - 聽見落點並控制音效 (Priority: P1，開發順序 2)

**Goal**: 聽見落點並控制音效

**Independent Test**: 執行 testplan.md 的 FE-02。

### Acceptance Journey（F2）

- [X] T004 [US2] /tdd 紅燈 FE-02 在 `connect-four/frontend/e2e/feedback.spec.js` 驗證滑音、碰撞音與可記憶鍵盤靜音，確認行為缺口（FR-004、FR-005、SC-003）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：依具體步驟和輸出驗證
    - `ui/plan.md` → §3.3、§4、§5 — Why：沿用操作與狀態文字

- [X] T005 [US2] /tdd 綠燈 FE-02 在 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/components/GameBoard.vue`、`connect-four/frontend/src/dropAudio.js` 實作滑音、碰撞音與可記憶鍵盤靜音，跑測試組並查核意圖（FR-004、FR-005、SC-003）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：依具體步驟和輸出驗證
    - `ui/plan.md` → §3.3、§4、§5 — Why：沿用操作與狀態文字

- [X] T006 [US2] /tdd 重構 FE-02 檢查 `connect-four/frontend/src/App.vue`、`connect-four/frontend/src/components/GameBoard.vue`、`connect-four/frontend/src/dropAudio.js` 與 `connect-four/frontend/e2e/feedback.spec.js` 的重複邏輯，保持測試通過（FR-004、FR-005、SC-003）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：依具體步驟和輸出驗證
    - `ui/plan.md` → §3.3、§4、§5 — Why：沿用操作與狀態文字

### 前端（F2）

- [X] T007 [US2] /tdd 紅燈 FE-03 在 `connect-four/frontend/e2e/feedback.spec.js` 驗證處理裝置拒絕播放，確認行為缺口（FR-005）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：依具體步驟和輸出驗證
    - `ui/plan.md` → §3.3、§4、§5 — Why：沿用操作與狀態文字

- [X] T008 [US2] /tdd 綠燈 FE-03 在 `connect-four/frontend/src/dropAudio.js` 實作處理裝置拒絕播放，跑測試組並查核意圖（FR-005）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：依具體步驟和輸出驗證
    - `ui/plan.md` → §3.3、§4、§5 — Why：沿用操作與狀態文字

- [X] T009 [US2] /tdd 重構 FE-03 檢查 `connect-four/frontend/src/dropAudio.js` 與 `connect-four/frontend/e2e/feedback.spec.js` 的重複邏輯，保持測試通過（FR-005）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：依具體步驟和輸出驗證
    - `ui/plan.md` → §3.3、§4、§5 — Why：沿用操作與狀態文字

### NFR 驗證（F2）

- [X] T010 [US2] [非 TDD] 在 `connect-four/frontend/e2e/feedback.spec.js` 量測 NF-01 兩次時差（NFR-001、SC-003）。原因：效能量測
  - **Must Read**
    - `testplan.md` → NF-01 — Why：依時差門檻驗收

**Checkpoint**: 靜音、輸出與時差檢查通過。

## Phase 5: Polish & Cross-Cutting Concerns

V2 Step 7～11 執行跨模式回歸、審查與交付。

## Dependencies & Execution Order

依 US1 → US2。每例紅燈、綠燈、重構循序完成，最後量測。

## Implementation Strategy

先完成棋盤動作，再連動聲音。每個 Phase 驗證全部相依行為。

## Notes

依 V2 記錄首次通過的項目。只做本機提交。
