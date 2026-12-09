---

description: "Task list for {{FEATURE_TITLE}} implementation"
---

# Tasks: {{FEATURE_TITLE}} ({{FEATURE_TITLE_EN}})

**Input**: Design documents from `/specs/{{FEATURE_DIR}}/`（依下方 Reference Loading Contract 按任務載入）

**Tests**: 依 `testplan.md` 開發。User Story Phase 中，testplan.md 的每個 TDD Slice 與 Acceptance Journey 拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例、環境設定與文件標成 `[非 TDD]`，並寫出原因。{{EXISTING_TESTS_POLICY}}

**Organization**: User Story Phase 依 testplan.md「開發順序」排列（{{DEVELOPMENT_ORDER}}）。每個 Phase 內依 testplan.md 的案例順序分組：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證；組標題列出介面編號。每個任務下方以 Must Read／Optional 列出執行時要讀的文件部位。

## Reference Loading Contract

執行本檔的任務時，依下列規則載入 `/specs/{{FEATURE_DIR}}/` 的文件：

1. 開工前只讀本檔，不預先讀 spec package 的其他文件。
2. 每個任務下方列出它的參考，分兩級：
   - **Must Read**：開始這個任務前一定要讀完的部位。
   - **Optional**：只在遇到該項 Why 描述的情況時才讀。
3. 每項參考寫成 `` `檔案` → 部位 — Why：理由 ``。Why 說明這個部位決定任務的哪一部分，讀的時候以它為重點。
4. 只讀列出的部位，不讀整份文件。部位以文件內可搜尋的識別字定位：
   - `testplan.md`：案例編號（例如 `BE-04`）、Fixture 名稱、「測試組」表的測試組名稱、「環境」段的項目名稱
{{REFERENCE_LOCATOR_ITEMS}}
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

{{PATH_CONVENTION_ITEMS}}

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

{{SETUP_TASKS}}

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 只放測試與執行環境。連線池、錯誤回應格式等共用程式不在這裡預先寫，由第一個需要它的綠燈任務建立。

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

{{FOUNDATIONAL_TASKS}}

**Checkpoint**: 測試環境就緒，可以開始第一個紅燈任務

---

## Phase 3: User Story {{ORDER1_STORY_NUMBER}} - {{ORDER1_TITLE}} (Priority: {{ORDER1_PRIORITY}}，開發順序 1) 🎯 MVP

**Goal**: {{ORDER1_GOAL}}

**Independent Test**: 執行 testplan.md 的 {{ORDER1_JOURNEY_ID}}。

### 資料庫（{{ORDER1_DATABASE_INTERFACES}}）

{{ORDER1_DATABASE_TASKS}}

### 後端（{{ORDER1_BACKEND_INTERFACES}}）

{{ORDER1_BACKEND_TASKS}}

### Acceptance Journey（{{ORDER1_JOURNEY_INTERFACES}}）

{{ORDER1_JOURNEY_TASKS}}

### 前端（{{ORDER1_FRONTEND_INTERFACES}}）

{{ORDER1_FRONTEND_TASKS}}

**Checkpoint**: {{ORDER1_CHECKPOINT}}

---

## Phase 4: User Story {{ORDER2_STORY_NUMBER}} - {{ORDER2_TITLE}} (Priority: {{ORDER2_PRIORITY}}，開發順序 2)

**Goal**: {{ORDER2_GOAL}}

**Independent Test**: 執行 testplan.md 的 {{ORDER2_JOURNEY_ID}}。

### 後端（{{ORDER2_BACKEND_INTERFACES}}）

> {{ORDER2_NO_DATABASE_NOTE}}

{{ORDER2_BACKEND_TASKS}}

### Acceptance Journey（{{ORDER2_JOURNEY_INTERFACES}}）

{{ORDER2_JOURNEY_TASKS}}

### 前端（{{ORDER2_FRONTEND_INTERFACES}}）

{{ORDER2_FRONTEND_TASKS}}

**Checkpoint**: {{ORDER2_CHECKPOINT}}

---

## Phase 5: User Story {{ORDER3_STORY_NUMBER}} - {{ORDER3_TITLE}} (Priority: {{ORDER3_PRIORITY}}，開發順序 3)

**Goal**: {{ORDER3_GOAL}}

**Independent Test**: 執行 testplan.md 的 {{ORDER3_JOURNEY_ID}}。

### 後端（{{ORDER3_BACKEND_INTERFACES}}）

{{ORDER3_BACKEND_TASKS}}

### Acceptance Journey（{{ORDER3_JOURNEY_INTERFACES}}）

{{ORDER3_JOURNEY_TASKS}}

### 前端（{{ORDER3_FRONTEND_INTERFACES}}）

{{ORDER3_FRONTEND_TASKS}}

### NFR 驗證（{{ORDER3_NFR_INTERFACES}}）

{{ORDER3_NFR_TASKS}}

**Checkpoint**: {{ORDER3_CHECKPOINT}}

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

{{POLISH_TASKS}}

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3～5)**: 依 testplan.md「開發順序」循序進行：{{DEVELOPMENT_ORDER}}。{{STORY_ORDER_REASON}}
- **Polish (Final Phase)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story {{ORDER1_STORY_NUMBER}} ({{ORDER1_PRIORITY}}，開發順序 1)**: {{ORDER1_DEPENDENCIES}}
- **User Story {{ORDER2_STORY_NUMBER}} ({{ORDER2_PRIORITY}}，開發順序 2)**: {{ORDER2_DEPENDENCIES}}
- **User Story {{ORDER3_STORY_NUMBER}} ({{ORDER3_PRIORITY}}，開發順序 3)**: {{ORDER3_DEPENDENCIES}}

### Within Each User Story

- 同一個案例：紅燈 → 綠燈 → 重構，一定循序
- 下一個案例的紅燈，在上一個案例的重構完成後才開始
- 案例順序依 testplan.md：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證

### Parallel Opportunities

{{PARALLEL_OPPORTUNITY_ITEMS}}

---

## Implementation Strategy

### MVP First (開發順序 1 的 User Story)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story {{ORDER1_STORY_NUMBER}}（開發順序 1）
4. **STOP and VALIDATE**: {{MVP_VALIDATION}}
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story {{ORDER1_STORY_NUMBER}} → Test independently → Deploy/Demo (MVP：{{ORDER1_DELIVERED_VALUE}})
3. Add User Story {{ORDER2_STORY_NUMBER}} → Test independently → Deploy/Demo（{{ORDER2_DELIVERED_VALUE}}）
4. Add User Story {{ORDER3_STORY_NUMBER}} → Test independently → Deploy/Demo（{{ORDER3_DELIVERED_VALUE}}）
5. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
{{PLAN_DEVIATION_NOTES}}
{{PENDING_CONFIRMATION_NOTES}}
