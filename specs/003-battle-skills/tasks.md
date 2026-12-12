---

description: "Task list for 1A2B 對戰技能 implementation"
---

# Tasks: 1A2B 對戰技能 (Battle Skills)

**Input**: Design documents from `/specs/003-battle-skills/`（依下方 Reference Loading Contract 按任務載入）

**Tests**: 依 `testplan.md` 開發。User Story Phase 中，testplan.md 的每個 TDD Slice 與 Acceptance Journey 拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例、環境設定與文件標成 `[非 TDD]`，並寫出原因。專案已有 pytest 與 Playwright 測試；任務改變既有測試依賴的行為時，在同一個 Phase、同一個端點組排 `[非 TDD]` 的更新任務。Polish 只重跑全部測試，不修改測試。

**Organization**: User Story Phase 依 testplan.md「開發順序」排列（US1 → US2）。每個 Phase 內依 testplan.md 的案例順序分組：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證；組標題列出介面編號。每個任務下方以 Must Read／Optional 列出執行時要讀的文件部位。

## Reference Loading Contract

執行本檔的任務時，依下列規則載入 `/specs/003-battle-skills/` 的文件：

1. 開工前只讀本檔，不預先讀 spec package 的其他文件。
2. 每個任務下方列出它的參考，分兩級：
   - **Must Read**：開始這個任務前一定要讀完的部位。
   - **Optional**：只在遇到該項 Why 描述的情況時才讀。
3. 每項參考寫成 `` `檔案` → 部位 — Why：理由 ``。Why 說明這個部位決定任務的哪一部分，讀的時候以它為重點。
4. 只讀列出的部位，不讀整份文件。部位以文件內可搜尋的識別字定位：
   - `testplan.md`：案例編號（例如 `BE-04`）、Fixture 名稱、「測試組」表的測試組名稱、「環境」段的項目名稱
   - `contracts/openapi.yaml`：operationId，或 `components` 底下的 schema、欄位、response 名稱
   - `data/data-model.dbml`：`Table`、`Enum`、`Ref`，以及單一欄位的 `table.column`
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

- **Web app**: `backend/src/pvp1a2b_backend/`、`frontend/src/`（依 plan.md 的 Structure Decision）
- 測試：`backend/tests/test_skills.py`、`frontend/e2e/skills.spec.js`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 [非 TDD] 在 `backend/` 執行 `docker compose up -d --wait`，再執行 `cd backend && uv run pytest` 與 `cd frontend && npm run test:e2e`，記錄既有測試的通過數，作為本次的基準；不安裝新套件（research §1）。原因：環境驗證，不是行為
  - **Must Read**
    - `testplan.md` → 環境「資料庫」 — Why：資料庫的啟動方式
    - `testplan.md` → 測試組「後端測試」、「前端畫面測試」 — Why：兩個測試命令
    - `research.md` → §1 — Why：本次沿用的技術，不安裝新套件

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 只放測試與執行環境。連線池、錯誤回應格式等共用程式不在這裡預先寫，由第一個需要它的綠燈任務建立。

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 [非 TDD] 在 `frontend/playwright.config.js` 設定技能測試 `skills.spec.js` 的執行專案：FE-13 只在 `chromium` 專案（減少動態）執行，其他案例只在 `motion` 專案執行；篩選時要帶檔名，不能影響 `chat.spec.js` 中同樣以 `FE-` 開頭的測試（research §6）。原因：測試環境設定，本身不是被測行為
  - **Must Read**
    - `testplan.md` → 環境「動效」 — Why：哪些案例要減少動態
    - `research.md` → §6 — Why：兩個 Playwright 專案的分工
    - `plan.md` → Source Code (repository root) — Why：要修改的設定檔與技能測試檔的位置

**Checkpoint**: 測試環境就緒，可以開始第一個紅燈任務

---

## Phase 3: User Story 1 - 用「連猜三次」一口氣搶攻 (Priority: P1，開發順序 1) 🎯 MVP

**Goal**: 輪到自己的玩家確認後可以連續猜三次，雙方都看到動畫、結果與剩餘次數；用完後自己的下一個回合停牌。

**Independent Test**: 執行 testplan.md 的 FE-01。

### 資料庫（D1）

- [X] T003 [US1] /tdd 紅燈 BE-01：在 `backend/tests/test_skills.py` 為「連猜三次的使用紀錄存入後能讀回」寫失敗的測試；本任務第一次需要 Repository 測試，一併在 `backend/tests/conftest.py` 建立連到測試資料庫的 `RoomStore`、`PlayerStore` fixture（FR-001）
  - **Must Read**
    - `testplan.md` → BE-01 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「Repository 中的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「資料庫」、「先手」、「時間」 — Why：測試資料庫、固定的先手與 `now`
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T004 [US1] /tdd 綠燈 BE-01：在 `backend/src/pvp1a2b_backend/domain/room.py` 加入 `use_triple_guess(player_id)`，並讓 `guess` 在連猜期間不換人；本任務第一次需要技能紀錄，一併在 `backend/src/pvp1a2b_backend/persistence/tables.py` 建立 `skill_uses` 資料表，在 `backend/src/pvp1a2b_backend/persistence/room_store.py` 加入技能紀錄的讀寫；並做意圖驗證（FR-001）
  - **Must Read**
    - `testplan.md` → BE-01 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `data/data-model.dbml` → `Table skill_uses`、`Enum skill_kind`、`Ref: skill_uses.room_id > rooms.id`、`Ref: skill_uses.player_id > players.id` — Why：要建立的欄位、預設值、唯一索引與外鍵
    - `data/data-model.dbml` → `skill_uses.skill` — Why：寫入的技能種類，以及「跨欄位」中只有 `triple_guess` 能待執行停牌
    - `research.md` → §2 — Why：連猜剩餘次數、`_pass_turn()` 換人與停牌的規則
    - `research.md` → §3 — Why：以 `create_all()` 建新表，不改既有資料表
- [X] T005 [US1] /tdd 重構 BE-01：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/persistence/tables.py`、`backend/src/pvp1a2b_backend/persistence/room_store.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-001）
  - **Must Read**
    - `testplan.md` → BE-01 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T006 [US1] /tdd 紅燈 BE-02：在 `backend/tests/test_skills.py` 為「待執行的停牌存入後能讀回」寫失敗的測試（FR-003）
  - **Must Read**
    - `testplan.md` → BE-02 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「Repository 中的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「資料庫」、「先手」、「時間」 — Why：測試資料庫、固定的先手與 `now`
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T007 [US1] /tdd 綠燈 BE-02：在 `backend/src/pvp1a2b_backend/domain/room.py` 加入 `_pass_turn()`：連猜第 3 次沒猜中時記下待執行的停牌並換人，下一位有待執行的停牌就再換人；在 `backend/src/pvp1a2b_backend/persistence/room_store.py` 存取 `stun_pending`；並做意圖驗證（FR-003）
  - **Must Read**
    - `testplan.md` → BE-02 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `data/data-model.dbml` → `skill_uses.stun_pending`、`skill_uses.skill` — Why：「跨欄位」約束：只有 `triple_guess` 的紀錄能設為 true
    - `data/data-model.dbml` → `rooms.turn_player_id` — Why：換人後要存入的欄位
    - `research.md` → §2 — Why：連猜剩餘次數、`_pass_turn()` 換人與停牌的規則
- [X] T008 [US1] /tdd 重構 BE-02：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/persistence/room_store.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-003）
  - **Must Read**
    - `testplan.md` → BE-02 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T009 [US1] /tdd 紅燈 BE-03：在 `backend/tests/test_skills.py` 為「已執行的停牌存入後不再執行」寫失敗的測試（FR-003、SC-001）
  - **Must Read**
    - `testplan.md` → BE-03 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「Repository 中的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「資料庫」、「先手」、「時間」 — Why：測試資料庫、固定的先手與 `now`
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T010 [US1] /tdd 綠燈 BE-03：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `_pass_turn()` 在跳過回合後把停牌標為已執行，並在 `backend/src/pvp1a2b_backend/persistence/room_store.py` 更新既有的 `skill_uses` 資料列，不只新增資料列；並做意圖驗證（FR-003、SC-001）
  - **Must Read**
    - `testplan.md` → BE-03 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `data/data-model.dbml` → `skill_uses.stun_pending` — Why：跳過後要改成的值
    - `research.md` → §2 — Why：連猜剩餘次數、`_pass_turn()` 換人與停牌的規則
- [X] T011 [US1] /tdd 重構 BE-03：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/persistence/room_store.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-003、SC-001）
  - **Must Read**
    - `testplan.md` → BE-03 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令

### 後端（B1、B3）

- [X] T012 [US1] /tdd 紅燈 BE-04：在 `backend/tests/test_skills.py` 為「使用連猜三次後對手讀得到技能紀錄」寫失敗的測試；一併在 `backend/tests/test_skills.py` 建立對戰 Fixture 的共用函式，沿用 `backend/tests/players.py` 的 `Player`（FR-011、US1-1）
  - **Must Read**
    - `testplan.md` → BE-04 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T013 [US1] /tdd 綠燈 BE-04：在 `backend/src/pvp1a2b_backend/api/routes.py` 加入 `POST /api/rooms/{room_id}/skills/triple-guess`，在 `backend/src/pvp1a2b_backend/services/room_service.py` 加入對應的使用案例，在 `backend/src/pvp1a2b_backend/api/presenters.py` 的 `_present_game` 輸出 `skill_uses` 的 `id`、`player_id`、`nickname`、`skill`、`guess_count`（`stun_pending` 留給 BE-13）；`backend/src/pvp1a2b_backend/persistence/room_store.py` 存檔後要回填 `id`，讓使用者自己的回應也有 `id`；並做意圖驗證（FR-011、US1-1）
  - **Must Read**
    - `testplan.md` → BE-04 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useTripleGuess`、`getCurrentRoom`、`SkillUse` — Why：路徑、回應與技能紀錄的欄位
    - `data/data-model.dbml` → `Table skill_uses` — Why：`id` 由資料庫產生，`skill_uses` 依 `id` 排序
  - **Optional**
    - `research.md` → §4 — Why：需要確認前端如何用 `skill_uses.id` 判斷播放時
- [X] T014 [US1] /tdd 重構 BE-04：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/api/presenters.py`、`backend/src/pvp1a2b_backend/persistence/room_store.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-011、US1-1）
  - **Must Read**
    - `testplan.md` → BE-04 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T015 [US1] /tdd 紅燈 BE-05：在 `backend/tests/test_skills.py` 為「連猜中猜錯仍輪到同一位玩家」寫失敗的測試（FR-001、US1-3）
  - **Must Read**
    - `testplan.md` → BE-05 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 已用連猜三次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T016 [US1] /tdd 綠燈 BE-05：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `guess` 在連猜中猜錯時不換人；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-001、US1-3）
  - **Must Read**
    - `testplan.md` → BE-05 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess` — Why：連猜中沒猜中時不換人的規則
    - `research.md` → §2 — Why：連猜剩餘次數、`_pass_turn()` 換人與停牌的規則
- [X] T017 [US1] /tdd 重構 BE-05：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-001、US1-3）
  - **Must Read**
    - `testplan.md` → BE-05 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T018 [US1] /tdd 紅燈 BE-06：在 `backend/tests/test_skills.py` 為「連猜中猜錯後剩餘次數減 1」寫失敗的測試（FR-001、US1-4）
  - **Must Read**
    - `testplan.md` → BE-06 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 已用連猜三次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T019 [US1] /tdd 綠燈 BE-06：在 `backend/src/pvp1a2b_backend/domain/room.py` 計算剩餘次數，在 `backend/src/pvp1a2b_backend/api/presenters.py` 輸出 `game.triple_guess_remaining`；並做意圖驗證（FR-001、US1-4）
  - **Must Read**
    - `testplan.md` → BE-06 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess`、`triple_guess_remaining` — Why：剩餘次數的算法，以及沒有進行中的連猜時的值
    - `data/data-model.dbml` → `skill_uses.guess_count` — Why：計算剩餘次數的起點
- [X] T020 [US1] /tdd 重構 BE-06：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/api/presenters.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-001、US1-4）
  - **Must Read**
    - `testplan.md` → BE-06 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T021 [US1] /tdd 紅燈 BE-07：在 `backend/tests/test_skills.py` 為「連猜的結果立即寫入猜測紀錄」寫失敗的測試（FR-001、US1-2）
  - **Must Read**
    - `testplan.md` → BE-07 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 已用連猜三次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T022 [US1] /tdd 綠燈 BE-07：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `guess` 在連猜中每猜一次就寫入 `guesses`；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-001、US1-2）
  - **Must Read**
    - `testplan.md` → BE-07 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess`、`GuessRecord` — Why：有效猜測立即寫入，以及紀錄的欄位
    - `data/data-model.dbml` → `Table guesses` — Why：猜測紀錄的欄位
- [X] T023 [US1] /tdd 重構 BE-07：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-001、US1-2）
  - **Must Read**
    - `testplan.md` → BE-07 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T024 [US1] /tdd 紅燈 BE-08：在 `backend/tests/test_skills.py` 為「連猜三次都猜錯後換對手」寫失敗的測試（FR-001、SC-001、US1-5）
  - **Must Read**
    - `testplan.md` → BE-08 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 連猜剩 2 次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T025 [US1] /tdd 綠燈 BE-08：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `guess` 在連猜第 3 次沒猜中時換對手；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-001、SC-001、US1-5）
  - **Must Read**
    - `testplan.md` → BE-08 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess` — Why：連猜第 3 次沒猜中時換人的規則
    - `research.md` → §2 — Why：連猜剩餘次數、`_pass_turn()` 換人與停牌的規則
- [X] T026 [US1] /tdd 重構 BE-08：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-001、SC-001、US1-5）
  - **Must Read**
    - `testplan.md` → BE-08 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T027 [US1] /tdd 紅燈 BE-09：在 `backend/tests/test_skills.py` 為「連猜途中猜中立即結束」寫失敗的測試（FR-002、US1-6）
  - **Must Read**
    - `testplan.md` → BE-09 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 連猜剩 2 次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T028 [US1] /tdd 綠燈 BE-09：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `guess` 在連猜途中猜到 4A 時沿用 `_finish` 結束遊戲；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-002、US1-6）
  - **Must Read**
    - `testplan.md` → BE-09 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess` — Why：猜中 4A 的結束規則
    - `research.md` → §2 — Why：連猜剩餘次數、`_pass_turn()` 換人與停牌的規則
  - **Optional**
    - `spec.md` → Edge Cases「連猜三次還沒用完就猜中」 — Why：需要確認剩餘次數的處理時
- [X] T029 [US1] /tdd 重構 BE-09：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-002、US1-6）
  - **Must Read**
    - `testplan.md` → BE-09 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T030 [US1] /tdd 紅燈 BE-10：在 `backend/tests/test_skills.py` 為「猜中後剩餘次數作廢」寫失敗的測試（FR-002）
  - **Must Read**
    - `testplan.md` → BE-10 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 連猜剩 2 次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T031 [US1] /tdd 綠燈 BE-10：遊戲結束後，`game.triple_guess_remaining` 輸出 `null`（`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/api/presenters.py`）；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-002）
  - **Must Read**
    - `testplan.md` → BE-10 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `triple_guess_remaining` — Why：沒有進行中的連猜時的值
- [X] T032 [US1] /tdd 重構 BE-10：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/api/presenters.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-002）
  - **Must Read**
    - `testplan.md` → BE-10 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T033 [US1] /tdd 紅燈 BE-11：在 `backend/tests/test_skills.py` 為「連猜中格式錯誤被拒絕」寫失敗的測試（FR-004、US1-7）
  - **Must Read**
    - `testplan.md` → BE-11 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 連猜剩 2 次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T034 [US1] /tdd 綠燈 BE-11：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `guess` 在連猜中仍先用 `parse_number` 檢查格式，錯誤時回 422「請輸入 4 個不重複的數字」；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-004、US1-7）
  - **Must Read**
    - `testplan.md` → BE-11 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess`、`InvalidInput` — Why：格式錯誤的狀態碼，且不寫入紀錄
    - `data/data-model.dbml` → `guesses.guess` — Why：寫入前要檢查的「驗證」
- [X] T035 [US1] /tdd 重構 BE-11：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-004、US1-7）
  - **Must Read**
    - `testplan.md` → BE-11 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T036 [US1] /tdd 紅燈 BE-12：在 `backend/tests/test_skills.py` 為「連猜中格式錯誤不扣次數」寫失敗的測試（FR-004、US1-8）
  - **Must Read**
    - `testplan.md` → BE-12 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 連猜剩 2 次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T037 [US1] /tdd 綠燈 BE-12：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `guess` 在格式檢查失敗時不改變連猜剩餘次數；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-004、US1-8）
  - **Must Read**
    - `testplan.md` → BE-12 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess`、`triple_guess_remaining` — Why：格式錯誤不扣剩餘次數
- [X] T038 [US1] /tdd 重構 BE-12：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-004、US1-8）
  - **Must Read**
    - `testplan.md` → BE-12 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T039 [US1] /tdd 紅燈 BE-13：在 `backend/tests/test_skills.py` 為「連猜用完後雙方讀得到停牌」寫失敗的測試（FR-003、US1-11）
  - **Must Read**
    - `testplan.md` → BE-13 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 連猜剩 2 次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T040 [US1] /tdd 綠燈 BE-13：在 `backend/src/pvp1a2b_backend/api/presenters.py` 的 `skill_uses` 輸出 `stun_pending`；並做意圖驗證（FR-003、US1-11）
  - **Must Read**
    - `testplan.md` → BE-13 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `SkillUse`、`createGuess` — Why：`stun_pending` 的意義與設為 true 的時機
    - `data/data-model.dbml` → `skill_uses.stun_pending` — Why：輸出的欄位與「跨欄位」約束
- [X] T041 [US1] /tdd 重構 BE-13：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/api/presenters.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-003、US1-11）
  - **Must Read**
    - `testplan.md` → BE-13 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T042 [US1] /tdd 紅燈 BE-14：在 `backend/tests/test_skills.py` 為「停牌的回合自動跳過」寫失敗的測試（FR-003、SC-001、US1-9）
  - **Must Read**
    - `testplan.md` → BE-14 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 用完連猜三次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T043 [US1] /tdd 綠燈 BE-14：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `guess` 以 `_pass_turn()` 換人，跳過停牌的玩家；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-003、SC-001、US1-9）
  - **Must Read**
    - `testplan.md` → BE-14 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess` — Why：換人時跳過停牌的規則
    - `research.md` → §2 — Why：連猜剩餘次數、`_pass_turn()` 換人與停牌的規則
- [X] T044 [US1] /tdd 重構 BE-14：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-003、SC-001、US1-9）
  - **Must Read**
    - `testplan.md` → BE-14 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T045 [US1] /tdd 紅燈 BE-15：在 `backend/tests/test_skills.py` 為「停牌執行後狀態改為已執行」寫失敗的測試（FR-003）
  - **Must Read**
    - `testplan.md` → BE-15 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 用完連猜三次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T046 [US1] /tdd 綠燈 BE-15：停牌執行後，`backend/src/pvp1a2b_backend/domain/room.py` 與 `backend/src/pvp1a2b_backend/api/presenters.py` 讓雙方讀到 `"stun_pending": false`；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-003）
  - **Must Read**
    - `testplan.md` → BE-15 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `SkillUse` — Why：停牌被跳過後的值
    - `data/data-model.dbml` → `skill_uses.stun_pending` — Why：跳過後要存入的值
- [X] T047 [US1] /tdd 重構 BE-15：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/api/presenters.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-003）
  - **Must Read**
    - `testplan.md` → BE-15 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T048 [US1] /tdd 紅燈 BE-16：在 `backend/tests/test_skills.py` 為「停牌只跳過一個回合」寫失敗的測試（FR-003、SC-001、US1-10）
  - **Must Read**
    - `testplan.md` → BE-16 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 的停牌已跳過」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T049 [US1] /tdd 綠燈 BE-16：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `_pass_turn()` 每個停牌只跳過一個回合；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-003、SC-001、US1-10）
  - **Must Read**
    - `testplan.md` → BE-16 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `research.md` → §2 — Why：連猜剩餘次數、`_pass_turn()` 換人與停牌的規則
- [X] T050 [US1] /tdd 重構 BE-16：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-003、SC-001、US1-10）
  - **Must Read**
    - `testplan.md` → BE-16 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T051 [US1] /tdd 紅燈 BE-17：在 `backend/tests/test_skills.py` 為「雙方都停牌時各跳過一個回合」寫失敗的測試（FR-003、US1-12）
  - **Must Read**
    - `testplan.md` → BE-17 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 用完連猜三次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T052 [US1] /tdd 綠燈 BE-17：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `_pass_turn()` 在雙方都停牌時重複換人，直到沒有待執行的停牌；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-003、US1-12）
  - **Must Read**
    - `testplan.md` → BE-17 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess` — Why：雙方都停牌時的換人規則
    - `research.md` → §2 — Why：連猜剩餘次數、`_pass_turn()` 換人與停牌的規則
  - **Optional**
    - `spec.md` → Edge Cases「雙方接連使用連猜三次」 — Why：需要確認各跳過一個回合的意義時
- [X] T053 [US1] /tdd 重構 BE-17：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-003、US1-12）
  - **Must Read**
    - `testplan.md` → BE-17 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T054 [US1] /tdd 紅燈 BE-18：在 `backend/tests/test_skills.py` 為「連猜途中離開由對手獲勝」寫失敗的測試（US1-13）
  - **Must Read**
    - `testplan.md` → BE-18 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 連猜剩 2 次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T055 [US1] /tdd 綠燈 BE-18：連猜途中離開時，沿用 `backend/src/pvp1a2b_backend/domain/room.py` 的 `leave` 結束遊戲；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（US1-13）
  - **Must Read**
    - `testplan.md` → BE-18 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getCurrentRoom` — Why：離開後以 `opponent_left` 結束
    - `research.md` → §2 — Why：連猜剩餘次數、`_pass_turn()` 換人與停牌的規則
  - **Optional**
    - `spec.md` → Edge Cases「使用技能或停牌期間有玩家離開」 — Why：需要確認由誰獲勝時
- [X] T056 [US1] /tdd 重構 BE-18：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US1-13）
  - **Must Read**
    - `testplan.md` → BE-18 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T057 [US1] /tdd 紅燈 BE-19：在 `backend/tests/test_skills.py` 為「用過的連猜三次不能再用」寫失敗的測試（FR-009、US1-14）
  - **Must Read**
    - `testplan.md` → BE-19 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「再次輪到 A」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T058 [US1] /tdd 綠燈 BE-19：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `use_triple_guess` 在本局已用過時回 409「這個技能已用過」；並做意圖驗證（FR-009、US1-14）
  - **Must Read**
    - `testplan.md` → BE-19 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useTripleGuess`、`NotAllowedNow` — Why：檢查順序與提示文字
    - `data/data-model.dbml` → `Table skill_uses` — Why：每位玩家每局每個技能最多 1 筆的唯一索引
- [X] T059 [US1] /tdd 重構 BE-19：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009、US1-14）
  - **Must Read**
    - `testplan.md` → BE-19 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T060 [US1] /tdd 紅燈 BE-20：在 `backend/tests/test_skills.py` 為「還沒輪到的玩家不能用連猜三次」寫失敗的測試（FR-010、US1-15）
  - **Must Read**
    - `testplan.md` → BE-20 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T061 [US1] /tdd 綠燈 BE-20：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `use_triple_guess` 在還沒輪到時回 409「還沒輪到你」；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-010、US1-15）
  - **Must Read**
    - `testplan.md` → BE-20 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useTripleGuess`、`NotAllowedNow` — Why：第 1 項檢查與提示文字
- [X] T062 [US1] /tdd 重構 BE-20：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-010、US1-15）
  - **Must Read**
    - `testplan.md` → BE-20 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T063 [US1] /tdd 紅燈 BE-21：在 `backend/tests/test_skills.py` 為「用過連猜三次後不再列為可用」寫失敗的測試（FR-009）
  - **Must Read**
    - `testplan.md` → BE-21 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T064 [US1] /tdd 綠燈 BE-21：在 `backend/src/pvp1a2b_backend/domain/room.py` 列出每位玩家還沒用過的技能，在 `backend/src/pvp1a2b_backend/api/presenters.py` 輸出 `game.available_skills`；並做意圖驗證（FR-009）
  - **Must Read**
    - `testplan.md` → BE-21 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `available_skills`、`SkillKind` — Why：以玩家 id 為 key 的格式與技能名稱
- [X] T065 [US1] /tdd 重構 BE-21：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/api/presenters.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009）
  - **Must Read**
    - `testplan.md` → BE-21 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T066 [US1] /tdd 紅燈 BE-22：在 `backend/tests/test_skills.py` 為「同時送出兩次連猜三次只算一次」寫失敗的測試；只斷言 409，不斷言 `detail`，見 Notes 待確認 2（FR-009）
  - **Must Read**
    - `testplan.md` → BE-22 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T067 [US1] /tdd 綠燈 BE-22：確認 `backend/src/pvp1a2b_backend/domain/room.py` 的 `use_triple_guess` 在 `backend/src/pvp1a2b_backend/persistence/room_store.py` 的房間鎖內判斷，第二個請求回 409；重送時的 `detail` 見 Notes 待確認 2；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-009）
  - **Must Read**
    - `testplan.md` → BE-22 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useTripleGuess` — Why：同一請求重送時的結果
    - `research.md` → §2 — Why：以 `SELECT ... FOR UPDATE` 鎖住房間後才判斷
- [X] T068 [US1] /tdd 重構 BE-22：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/persistence/room_store.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009）
  - **Must Read**
    - `testplan.md` → BE-22 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令

### Acceptance Journey（F1、F3、F4）

- [X] T069 [US1] /tdd 紅燈 FE-01：在 `frontend/e2e/skills.spec.js` 為「A 連猜三次後停牌一回合」寫失敗的測試；沿用 `frontend/e2e/players.js`。動畫文字用「<暱稱> · 連猜三次」，確認提示文字見 Notes 待確認 1（US1-1～US1-5、US1-9～US1-11、US1-17、US1-19、FR-001、FR-003、FR-011、FR-013、FR-014、NFR-001、SC-001、SC-003）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T070 [US1] /tdd 綠燈 FE-01：依 Journey 步驟逐步推進，每一步只寫讓該步驟通過的最少實作：在 `frontend/src/App.jsx`、`frontend/src/App.css` 加入「連猜三次」按鈕、原生 `<dialog>` 確認提示（文字見 Notes 待確認 1）、剩餘次數與停牌提示（「本回合已跳過」的判斷見 Notes 待確認 4）；新增 `frontend/src/SkillEffects.jsx`、`frontend/src/SkillEffects.css`，顯示 `skill-effect` 的「<暱稱> · 連猜三次」與 `guess-effect`（US1-1～US1-5、US1-9～US1-11、US1-17、US1-19、FR-001、FR-003、FR-011、FR-013、FR-014、NFR-001、SC-001、SC-003）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：每個步驟的預期輸出
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §3.3 A1～A3 — Why：按鈕、確認提示與猜測的操作
    - `ui/plan.md` → §4「連猜三次確認」「連猜三次中」「連猜三次動畫播放中」「猜測短動畫播放中」「我方停牌，回合已跳過」 — Why：畫面文字與動畫外觀
    - `ui/plan.md` → §5「下一回合停牌」 — Why：連猜用完後的停牌提示
    - `ui/plan.md` → §2 — Why：動畫與提示的配色、字體
    - `research.md` → §4 — Why：以已播放的最大編號決定要播放的動畫
    - `research.md` → §5 — Why：特效層的元素、時間與 `<dialog>`
    - `contracts/openapi.yaml` → `useTripleGuess`、`createGuess`、`Game` — Why：畫面呼叫的 API 與讀取的欄位
- [X] T071 [US1] /tdd 重構 FE-01：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`、`frontend/src/App.css`、`frontend/src/SkillEffects.jsx`、`frontend/src/SkillEffects.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US1-1～US1-5、US1-9～US1-11、US1-17、US1-19、FR-001、FR-003、FR-011、FR-013、FR-014、NFR-001、SC-001、SC-003）
  - **Must Read**
    - `testplan.md` → FE-01 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令

### 前端（F1、F3、F4）

- [X] T072 [US1] /tdd 紅燈 FE-02：在 `frontend/e2e/skills.spec.js` 為「選「先不用」不算用過」寫失敗的測試（FR-013、US1-18）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T073 [US1] /tdd 綠燈 FE-02：在 `frontend/src/App.jsx`、`frontend/src/App.css` 加入雙方狀態列，依 `game.available_skills` 顯示「可用」或「已用」；按「先不用」或 Esc 只關閉提示，不呼叫 API；並做意圖驗證（FR-013、US1-18）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4「輪到我方」 — Why：雙方技能狀態列的內容
    - `ui/plan.md` → §5「誤按連猜三次」 — Why：取消後的畫面
    - `contracts/openapi.yaml` → `available_skills` — Why：狀態列的資料來源
- [X] T074 [US1] /tdd 重構 FE-02：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`、`frontend/src/App.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-013、US1-18）
  - **Must Read**
    - `testplan.md` → FE-02 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T075 [US1] /tdd 紅燈 FE-03：在 `frontend/e2e/skills.spec.js` 為「確認前不播放動畫」寫失敗的測試（FR-013）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T076 [US1] /tdd 綠燈 FE-03：讓 `frontend/src/App.jsx` 在按「確認使用」前不呼叫 `useTripleGuess`，`frontend/src/SkillEffects.jsx` 只依 `game.skill_uses` 播放；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-013）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §3.3 A1、A2 — Why：何時播放動畫
    - `research.md` → §5 — Why：確認後才呼叫 API
- [X] T077 [US1] /tdd 重構 FE-03：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`、`frontend/src/SkillEffects.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-013）
  - **Must Read**
    - `testplan.md` → FE-03 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T078 [US1] /tdd 紅燈 FE-04：在 `frontend/e2e/skills.spec.js` 為「連猜中格式錯誤時提示」寫失敗的測試（FR-004、US1-7、US1-8）
  - **Must Read**
    - `testplan.md` → FE-04 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 連猜剩 2 次的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T079 [US1] /tdd 綠燈 FE-04：讓 `frontend/src/App.jsx` 在連猜中格式錯誤時，於猜測欄下顯示「請輸入 4 個不重複的數字」，並維持單一 `role="alert"`；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-004、US1-7、US1-8）
  - **Must Read**
    - `testplan.md` → FE-04 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4「欄位驗證錯誤」 — Why：紅框與錯誤文字
    - `ui/plan.md` → §5「連猜中格式錯誤」 — Why：觸發條件與回饋
- [X] T080 [US1] /tdd 重構 FE-04：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-004、US1-7、US1-8）
  - **Must Read**
    - `testplan.md` → FE-04 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T081 [US1] /tdd 紅燈 FE-05：在 `frontend/e2e/skills.spec.js` 為「用過連猜三次後雙方看到已用」寫失敗的測試（FR-009）
  - **Must Read**
    - `testplan.md` → FE-05 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T082 [US1] /tdd 綠燈 FE-05：技能用過後，`frontend/src/App.jsx` 的雙方狀態列把該技能顯示為「已用」；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-009）
  - **Must Read**
    - `testplan.md` → FE-05 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4「輪到我方」 — Why：可用與已用的呈現
    - `contracts/openapi.yaml` → `available_skills` — Why：狀態列的資料來源
- [X] T083 [US1] /tdd 重構 FE-05：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009）
  - **Must Read**
    - `testplan.md` → FE-05 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T084 [US1] /tdd 紅燈 FE-06：在 `frontend/e2e/skills.spec.js` 為「還沒輪到時不能用技能」寫失敗的測試（FR-010、US1-15）
  - **Must Read**
    - `testplan.md` → FE-06 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T085 [US1] /tdd 綠燈 FE-06：在 `frontend/src/App.jsx`、`frontend/src/App.css` 讓還沒輪到的玩家的技能按鈕停用，提示列顯示「還沒輪到你」；提示列不使用 `role="alert"`，避免和錯誤訊息混在一起；猜測欄留給 T087 停用，避免既有測試先失敗；並做意圖驗證（FR-010、US1-15）
  - **Must Read**
    - `testplan.md` → FE-06 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4「輪到對手」 — Why：技能按鈕停用的規定
    - `ui/plan.md` → §5「不輪到我方」 — Why：提示列的文字
- [X] T086 [US1] /tdd 重構 FE-06：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`、`frontend/src/App.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-010、US1-15）
  - **Must Read**
    - `testplan.md` → FE-06 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T087 [US1] [非 TDD] 在 `frontend/src/App.jsx` 讓還沒輪到的玩家的猜測欄停用，同時更新 `frontend/e2e/input-rules.spec.js` 的「還沒輪到時不能猜，格式錯誤的猜測不算一次」測試：T085 已停用技能按鈕，本任務停用猜測欄後，`guess(second, '1234')` 無法再輸入；改成確認 `second` 的猜測欄停用並看到「還沒輪到你」，`first` 的格式錯誤斷言保持不變（FR-010、US1-15）。原因：既有測試依賴被改變的行為
  - **Must Read**
    - `ui/plan.md` → §4「輪到對手」 — Why：猜測欄停用的規定
    - `ui/plan.md` → §5「不輪到我方」 — Why：改成斷言的提示文字
    - `testplan.md` → 測試組「前端畫面測試」 — Why：確認全部測試通過的命令
- [X] T088 [US1] /tdd 紅燈 FE-07：在 `frontend/e2e/skills.spec.js` 為「用過的連猜三次按鈕停用」寫失敗的測試（FR-009、US1-14）
  - **Must Read**
    - `testplan.md` → FE-07 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 的停牌已跳過的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T089 [US1] /tdd 綠燈 FE-07：讓 `frontend/src/App.jsx` 的「連猜三次」按鈕在用過後停用，提示列顯示「這個技能已用過」；並做意圖驗證（FR-009、US1-14）
  - **Must Read**
    - `testplan.md` → FE-07 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §5「技能已用過」 — Why：按鈕停用與提示列的文字
    - `contracts/openapi.yaml` → `available_skills` — Why：判斷是否用過的資料
- [X] T090 [US1] /tdd 重構 FE-07：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009、US1-14）
  - **Must Read**
    - `testplan.md` → FE-07 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T091 [US1] /tdd 紅燈 FE-08：在 `frontend/e2e/skills.spec.js` 為「連猜途中猜中後顯示結果」寫失敗的測試（FR-002、US1-6）
  - **Must Read**
    - `testplan.md` → FE-08 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 連猜剩 2 次的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T092 [US1] /tdd 綠燈 FE-08：連猜途中猜中後，`frontend/src/App.jsx` 切換到戰果結算；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-002、US1-6）
  - **Must Read**
    - `testplan.md` → FE-08 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §5「連猜途中猜中」 — Why：立即進入戰果結算
    - `ui/plan.md` → §4「戰果結算」 — Why：結算畫面的內容
- [X] T093 [US1] /tdd 重構 FE-08：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-002、US1-6）
  - **Must Read**
    - `testplan.md` → FE-08 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T094 [US1] /tdd 紅燈 FE-09：在 `frontend/e2e/skills.spec.js` 為「猜中的那一次也播放短動畫」寫失敗的測試（FR-014、NFR-001）
  - **Must Read**
    - `testplan.md` → FE-09 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 已用連猜三次的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T095 [US1] /tdd 綠燈 FE-09：讓 `frontend/src/App.jsx` 把 `frontend/src/SkillEffects.jsx` 放在 `Room` 內、不隨房間狀態卸載，猜中的那一次也播放短動畫；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-014、NFR-001）
  - **Must Read**
    - `testplan.md` → FE-09 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `research.md` → §5 — Why：`SkillEffects` 不隨房間狀態卸載
    - `research.md` → §4 — Why：結束後資料仍在 `game` 內
- [X] T096 [US1] /tdd 重構 FE-09：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`、`frontend/src/SkillEffects.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-014、NFR-001）
  - **Must Read**
    - `testplan.md` → FE-09 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T097 [US1] /tdd 紅燈 FE-10：在 `frontend/e2e/skills.spec.js` 為「連猜途中對手離開」寫失敗的測試（US1-13）
  - **Must Read**
    - `testplan.md` → FE-10 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 連猜剩 2 次的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T098 [US1] /tdd 綠燈 FE-10：連猜途中對手離開後，`frontend/src/App.jsx` 顯示「對手已離開」與戰果結算；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（US1-13）
  - **Must Read**
    - `testplan.md` → FE-10 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §5「使用技能或停牌期間有玩家離開」 — Why：留下的玩家看到的畫面
- [X] T099 [US1] /tdd 重構 FE-10：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US1-13）
  - **Must Read**
    - `testplan.md` → FE-10 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T100 [US1] /tdd 紅燈 FE-11：在 `frontend/e2e/skills.spec.js` 為「斷線重連後補播技能動畫」寫失敗的測試；動畫文字用「<暱稱> · 連猜三次」（FR-011、US1-16）
  - **Must Read**
    - `testplan.md` → FE-11 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T101 [US1] /tdd 綠燈 FE-11：讓 `frontend/src/SkillEffects.jsx` 在重新連上後的第一次成功輪詢，補播漏掉的技能動畫一次；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-011、US1-16）
  - **Must Read**
    - `testplan.md` → FE-11 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `research.md` → §4 — Why：斷線時已播放的編號不前進，重連後補播
    - `ui/plan.md` → §5「使用技能時對手短暫斷線」 — Why：補播的內容
- [X] T102 [US1] /tdd 重構 FE-11：整理 `frontend/e2e/skills.spec.js`、`frontend/src/SkillEffects.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-011、US1-16）
  - **Must Read**
    - `testplan.md` → FE-11 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T103 [US1] /tdd 紅燈 FE-12：在 `frontend/e2e/skills.spec.js` 為「技能動畫不重播」寫失敗的測試（FR-011）
  - **Must Read**
    - `testplan.md` → FE-12 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T104 [US1] /tdd 綠燈 FE-12：讓 `frontend/src/SkillEffects.jsx` 以 `useRef` 記住已播放的最大編號，輪詢不重播；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-011）
  - **Must Read**
    - `testplan.md` → FE-12 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `research.md` → §4 — Why：只播放更大的編號
- [X] T105 [US1] /tdd 重構 FE-12：整理 `frontend/e2e/skills.spec.js`、`frontend/src/SkillEffects.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-011）
  - **Must Read**
    - `testplan.md` → FE-12 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T106 [US1] /tdd 紅燈 FE-13：在 `frontend/e2e/skills.spec.js` 為「減少動態時改用靜態提示」寫失敗的測試（FR-012、SC-003）
  - **Must Read**
    - `testplan.md` → FE-13 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「減少動態的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T107 [US1] /tdd 綠燈 FE-13：作業系統設定減少動態時，`frontend/src/SkillEffects.jsx` 改以 `role="status"` 顯示「<暱稱> 使用了連猜三次」，不播放技能動畫；樣式寫在 `frontend/src/SkillEffects.css`，必要時由 `frontend/src/App.jsx` 傳入動效狀態；並做意圖驗證（FR-012、SC-003）
  - **Must Read**
    - `testplan.md` → FE-13 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4「靜態技能提示」 — Why：提示的位置、文字與時間
    - `research.md` → §5 — Why：減少動態比照已暫停動效
- [X] T108 [US1] /tdd 重構 FE-13：整理 `frontend/e2e/skills.spec.js`、`frontend/src/SkillEffects.jsx`、`frontend/src/SkillEffects.css`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-012、SC-003）
  - **Must Read**
    - `testplan.md` → FE-13 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T109 [US1] /tdd 紅燈 FE-14：在 `frontend/e2e/skills.spec.js` 為「暫停動效時不播放短動畫」寫失敗的測試（FR-012）
  - **Must Read**
    - `testplan.md` → FE-14 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 已用連猜三次的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T110 [US1] /tdd 綠燈 FE-14：讓 `frontend/src/App.jsx` 把「暫停動效」的狀態傳給 `frontend/src/SkillEffects.jsx`，暫停時不播放猜測短動畫；是否另顯示靜態提示見 Notes 待確認 5；並做意圖驗證（FR-012）
  - **Must Read**
    - `testplan.md` → FE-14 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §3.3 A7 — Why：「暫停動效」的操作
    - `research.md` → §5 — Why：暫停動效時猜測短動畫不顯示
- [X] T111 [US1] /tdd 重構 FE-14：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`、`frontend/src/SkillEffects.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-012）
  - **Must Read**
    - `testplan.md` → FE-14 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T112 [US1] /tdd 紅燈 FE-15：在 `frontend/e2e/skills.spec.js` 為「連猜三次動畫 2 秒內結束」寫失敗的測試（NFR-002）
  - **Must Read**
    - `testplan.md` → FE-15 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T113 [US1] /tdd 綠燈 FE-15：讓 `frontend/src/SkillEffects.jsx`、`frontend/src/SkillEffects.css` 的連猜三次動畫在 2 秒內移除；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（NFR-002）
  - **Must Read**
    - `testplan.md` → FE-15 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4「連猜三次動畫播放中」 — Why：動畫的時間
    - `research.md` → §5 — Why：以 `setTimeout` 移除元素，最長 1.5 秒
- [X] T114 [US1] /tdd 重構 FE-15：整理 `frontend/e2e/skills.spec.js`、`frontend/src/SkillEffects.jsx`、`frontend/src/SkillEffects.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（NFR-002）
  - **Must Read**
    - `testplan.md` → FE-15 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T115 [US1] /tdd 紅燈 FE-16：在 `frontend/e2e/skills.spec.js` 為「猜測短動畫 2 秒內結束」寫失敗的測試（NFR-002）
  - **Must Read**
    - `testplan.md` → FE-16 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 已用連猜三次的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T116 [US1] /tdd 綠燈 FE-16：讓 `frontend/src/SkillEffects.jsx`、`frontend/src/SkillEffects.css` 的猜測短動畫在 2 秒內移除；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（NFR-002）
  - **Must Read**
    - `testplan.md` → FE-16 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4「猜測短動畫播放中」 — Why：動畫的時間
    - `research.md` → §5 — Why：以 `setTimeout` 移除元素，最長 0.6 秒
- [X] T117 [US1] /tdd 重構 FE-16：整理 `frontend/e2e/skills.spec.js`、`frontend/src/SkillEffects.jsx`、`frontend/src/SkillEffects.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（NFR-002）
  - **Must Read**
    - `testplan.md` → FE-16 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T118 [US1] /tdd 紅燈 FE-17：在 `frontend/e2e/skills.spec.js` 為「動畫播放時仍可猜測」寫失敗的測試（NFR-002）
  - **Must Read**
    - `testplan.md` → FE-17 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T119 [US1] /tdd 綠燈 FE-17：讓 `frontend/src/SkillEffects.css` 的特效層不接收點擊，播放時仍能輸入與送出猜測；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（NFR-002）
  - **Must Read**
    - `testplan.md` → FE-17 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §2 — Why：技能動畫是全螢幕固定層，不接收點擊
    - `research.md` → §5 — Why：特效層使用 `position: fixed` 與 `pointer-events: none`
- [X] T120 [US1] /tdd 重構 FE-17：整理 `frontend/e2e/skills.spec.js`、`frontend/src/SkillEffects.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（NFR-002）
  - **Must Read**
    - `testplan.md` → FE-17 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T121 [US1] /tdd 紅燈 FE-18：在 `frontend/e2e/skills.spec.js` 為「快速連猜時短動畫不排隊」寫失敗的測試（FR-014、NFR-001）
  - **Must Read**
    - `testplan.md` → FE-18 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T122 [US1] /tdd 綠燈 FE-18：讓 `frontend/src/SkillEffects.jsx` 同時播放多個特效，每個事件一個元素，不排隊；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-014、NFR-001）
  - **Must Read**
    - `testplan.md` → FE-18 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `research.md` → §5 — Why：同時出現的事件同時播放
- [X] T123 [US1] /tdd 重構 FE-18：整理 `frontend/e2e/skills.spec.js`、`frontend/src/SkillEffects.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-014、NFR-001）
  - **Must Read**
    - `testplan.md` → FE-18 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令

**Checkpoint**: `cd backend && uv run pytest` 與 `cd frontend && npm run test:e2e` 全部通過；testplan.md US1 的每個案例都有紅燈、綠燈、重構任務打勾

---

## Phase 4: User Story 2 - 用「更改答案」擺脫對手的線索 (Priority: P2，開發順序 2)

**Goal**: 輪到自己的玩家可以換成新答案，並在同一個回合繼續猜；對手知道答案已更改，但看不到新答案。

**Independent Test**: 執行 testplan.md 的 FE-19。

### 資料庫（D1、D2）

- [X] T124 [US2] /tdd 紅燈 BE-23：在 `backend/tests/test_skills.py` 為「新答案存入後能讀回」寫失敗的測試（FR-005）
  - **Must Read**
    - `testplan.md` → BE-23 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「Repository 中的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「資料庫」、「先手」、「時間」 — Why：測試資料庫、固定的先手與 `now`
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T125 [US2] /tdd 綠燈 BE-23：在 `backend/src/pvp1a2b_backend/domain/room.py` 加入 `change_secret(player_id, secret)`，更新該玩家的答案；並做意圖驗證（FR-005）
  - **Must Read**
    - `testplan.md` → BE-23 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `data/data-model.dbml` → `room_members.secret` — Why：新答案存入的欄位與「驗證」
    - `research.md` → §3 — Why：新答案直接更新 `room_members.secret`，`skill_uses` 不存答案
- [X] T126 [US2] /tdd 重構 BE-23：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-005）
  - **Must Read**
    - `testplan.md` → BE-23 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T127 [US2] /tdd 紅燈 BE-24：在 `backend/tests/test_skills.py` 為「更改答案的使用紀錄存入後能讀回」寫失敗的測試（FR-009）
  - **Must Read**
    - `testplan.md` → BE-24 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「Repository 中的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「資料庫」、「先手」、「時間」 — Why：測試資料庫、固定的先手與 `now`
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T128 [US2] /tdd 綠燈 BE-24：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `change_secret` 記錄技能使用，已用過時拋出 `NotAllowedNow`；並做意圖驗證（FR-009）
  - **Must Read**
    - `testplan.md` → BE-24 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `data/data-model.dbml` → `skill_uses.skill`、`Table skill_uses` — Why：寫入 `change_secret` 的紀錄與唯一索引
    - `research.md` → §2 — Why：兩個技能使用前的檢查
- [X] T129 [US2] /tdd 重構 BE-24：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009）
  - **Must Read**
    - `testplan.md` → BE-24 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令

### 後端（B1–B4）

- [X] T130 [US2] /tdd 紅燈 BE-25：在 `backend/tests/test_skills.py` 為「更改答案後仍輪到自己」寫失敗的測試（FR-005、US2-2）
  - **Must Read**
    - `testplan.md` → BE-25 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T131 [US2] /tdd 綠燈 BE-25：在 `backend/src/pvp1a2b_backend/api/routes.py` 加入 `POST /api/rooms/{room_id}/skills/change-secret`，在 `backend/src/pvp1a2b_backend/services/room_service.py` 加入對應的使用案例；使用後不換人；並做意圖驗證（FR-005、US2-2）
  - **Must Read**
    - `testplan.md` → BE-25 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useChangeSecret`、`SecretRequest` — Why：路徑、請求、回應，以及 `turn_player_id` 不變
- [X] T132 [US2] /tdd 重構 BE-25：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/services/room_service.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-005、US2-2）
  - **Must Read**
    - `testplan.md` → BE-25 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T133 [US2] /tdd 紅燈 BE-26：在 `backend/tests/test_skills.py` 為「更改答案後完成一般猜測」寫失敗的測試（FR-005、US2-2）
  - **Must Read**
    - `testplan.md` → BE-26 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「B 已更改答案」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T134 [US2] /tdd 綠燈 BE-26：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `guess` 在更改答案後仍當成一般猜測，沒猜中就換對手；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-005、US2-2）
  - **Must Read**
    - `testplan.md` → BE-26 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess`、`useChangeSecret` — Why：更改答案後的猜測與換人規則
    - `research.md` → §2 — Why：連猜剩餘次數、`_pass_turn()` 換人與停牌的規則
- [X] T135 [US2] /tdd 重構 BE-26：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-005、US2-2）
  - **Must Read**
    - `testplan.md` → BE-26 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T136 [US2] /tdd 紅燈 BE-27：在 `backend/tests/test_skills.py` 為「猜中新答案獲勝」寫失敗的測試（FR-005、SC-002、US2-3）
  - **Must Read**
    - `testplan.md` → BE-27 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「B 已更改答案並猜完」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T137 [US2] /tdd 綠燈 BE-27：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `guess` 依對手更改後的答案判定 4A；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-005、SC-002、US2-3）
  - **Must Read**
    - `testplan.md` → BE-27 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess` — Why：依對手目前的答案計分
- [X] T138 [US2] /tdd 重構 BE-27：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-005、SC-002、US2-3）
  - **Must Read**
    - `testplan.md` → BE-27 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T139 [US2] /tdd 紅燈 BE-28：在 `backend/tests/test_skills.py` 為「猜舊答案依新答案計分」寫失敗的測試（FR-005、SC-002、US2-4）
  - **Must Read**
    - `testplan.md` → BE-28 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「B 已更改答案並猜完」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T140 [US2] /tdd 綠燈 BE-28：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `guess` 依對手更改後的答案算出幾 A 幾 B；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-005、SC-002、US2-4）
  - **Must Read**
    - `testplan.md` → BE-28 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess` — Why：依對手目前的答案計分
- [X] T141 [US2] /tdd 重構 BE-28：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-005、SC-002、US2-4）
  - **Must Read**
    - `testplan.md` → BE-28 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T142 [US2] /tdd 紅燈 BE-29：在 `backend/tests/test_skills.py` 為「新答案格式錯誤被拒絕」寫失敗的測試（FR-006、US2-5）
  - **Must Read**
    - `testplan.md` → BE-29 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T143 [US2] /tdd 綠燈 BE-29：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `change_secret` 以 `parse_number` 檢查格式，錯誤時回 422「請輸入 4 個不重複的數字」；並做意圖驗證（FR-006、US2-5）
  - **Must Read**
    - `testplan.md` → BE-29 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useChangeSecret`、`InvalidInput` — Why：第 4 項檢查與狀態碼
    - `data/data-model.dbml` → `room_members.secret` — Why：寫入前要檢查的「驗證」
- [X] T144 [US2] /tdd 重構 BE-29：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-006、US2-5）
  - **Must Read**
    - `testplan.md` → BE-29 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T145 [US2] /tdd 紅燈 BE-30：在 `backend/tests/test_skills.py` 為「新答案和目前答案相同被拒絕」寫失敗的測試（FR-006、US2-6）
  - **Must Read**
    - `testplan.md` → BE-30 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T146 [US2] /tdd 綠燈 BE-30：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `change_secret` 在新答案和目前答案相同時回 422「新答案要和目前的答案不同」；並做意圖驗證（FR-006、US2-6）
  - **Must Read**
    - `testplan.md` → BE-30 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useChangeSecret`、`InvalidInput` — Why：第 5 項檢查與狀態碼
    - `data/data-model.dbml` → `Table room_members` — Why：相同答案由 domain 檢查，不在資料庫檢查
- [X] T147 [US2] /tdd 重構 BE-30：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-006、US2-6）
  - **Must Read**
    - `testplan.md` → BE-30 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T148 [US2] /tdd 紅燈 BE-31：在 `backend/tests/test_skills.py` 為「被拒絕的新答案不算用過」寫失敗的測試（FR-006、US2-7）
  - **Must Read**
    - `testplan.md` → BE-31 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T149 [US2] /tdd 綠燈 BE-31：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `change_secret` 在全部檢查通過後才記錄使用；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-006、US2-7）
  - **Must Read**
    - `testplan.md` → BE-31 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useChangeSecret` — Why：被拒絕的新答案不算用過
- [X] T150 [US2] /tdd 重構 BE-31：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-006、US2-7）
  - **Must Read**
    - `testplan.md` → BE-31 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T151 [US2] /tdd 紅燈 BE-32：在 `backend/tests/test_skills.py` 為「更改答案後舊紀錄不變」寫失敗的測試（FR-007、US2-8）
  - **Must Read**
    - `testplan.md` → BE-32 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T152 [US2] /tdd 綠燈 BE-32：更改答案時，`backend/src/pvp1a2b_backend/domain/room.py` 與 `backend/src/pvp1a2b_backend/persistence/room_store.py` 不改變既有的 `guesses`；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-007、US2-8）
  - **Must Read**
    - `testplan.md` → BE-32 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useChangeSecret`、`GuessRecord` — Why：既有紀錄與結果不變
    - `data/data-model.dbml` → `guesses.a`、`guesses.b` — Why：保存猜測當時的結果，不重算
- [X] T153 [US2] /tdd 重構 BE-32：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/persistence/room_store.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-007、US2-8）
  - **Must Read**
    - `testplan.md` → BE-32 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T154 [US2] /tdd 紅燈 BE-33：在 `backend/tests/test_skills.py` 為「更改答案的位置可以讀到」寫失敗的測試（FR-007、US2-9）
  - **Must Read**
    - `testplan.md` → BE-33 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T155 [US2] /tdd 綠燈 BE-33：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `change_secret` 以目前的猜測數寫入 `guess_count`，由 `backend/src/pvp1a2b_backend/api/presenters.py` 輸出；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-007、US2-9）
  - **Must Read**
    - `testplan.md` → BE-33 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `SkillUse`、`getCurrentRoom` — Why：`guess_count` 與標示位置的關係
    - `data/data-model.dbml` → `skill_uses.guess_count` — Why：要寫入的欄位
- [X] T156 [US2] /tdd 重構 BE-33：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/api/presenters.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-007、US2-9）
  - **Must Read**
    - `testplan.md` → BE-33 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T157 [US2] /tdd 紅燈 BE-34：在 `backend/tests/test_skills.py` 為「對手看不到新舊答案」寫失敗的測試（FR-008、SC-004、US2-10）
  - **Must Read**
    - `testplan.md` → BE-34 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「答案不同的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T158 [US2] /tdd 綠燈 BE-34：確認 `backend/src/pvp1a2b_backend/api/presenters.py` 給對手的回應不含新舊答案；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-008、SC-004、US2-10）
  - **Must Read**
    - `testplan.md` → BE-34 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getCurrentRoom`、`useChangeSecret` — Why：對手的回應不含答案，`secrets` 為 null
- [X] T159 [US2] /tdd 重構 BE-34：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/api/presenters.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-008、SC-004、US2-10）
  - **Must Read**
    - `testplan.md` → BE-34 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T160 [US2] /tdd 紅燈 BE-35：在 `backend/tests/test_skills.py` 為「結束後公開最後的答案」寫失敗的測試（FR-008、US2-11）
  - **Must Read**
    - `testplan.md` → BE-35 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「B 已更改答案並猜完」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T161 [US2] /tdd 綠燈 BE-35：遊戲結束時，`backend/src/pvp1a2b_backend/domain/room.py` 的 `_finish` 與 `backend/src/pvp1a2b_backend/api/presenters.py` 公開更改後的答案；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-008、US2-11）
  - **Must Read**
    - `testplan.md` → BE-35 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `getCurrentRoom`、`secrets` — Why：結束後公開最後的答案
- [X] T162 [US2] /tdd 重構 BE-35：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/api/presenters.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-008、US2-11）
  - **Must Read**
    - `testplan.md` → BE-35 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T163 [US2] /tdd 紅燈 BE-36：在 `backend/tests/test_skills.py` 為「用過更改答案後不再列為可用」寫失敗的測試（FR-009、US2-12）
  - **Must Read**
    - `testplan.md` → BE-36 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T164 [US2] /tdd 綠燈 BE-36：更改答案後，`backend/src/pvp1a2b_backend/domain/room.py` 與 `backend/src/pvp1a2b_backend/api/presenters.py` 的 `game.available_skills` 不再列出 `change_secret`；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-009、US2-12）
  - **Must Read**
    - `testplan.md` → BE-36 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `available_skills` — Why：還沒用過的技能清單
- [X] T165 [US2] /tdd 重構 BE-36：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`、`backend/src/pvp1a2b_backend/api/presenters.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009、US2-12）
  - **Must Read**
    - `testplan.md` → BE-36 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T166 [US2] /tdd 紅燈 BE-37：在 `backend/tests/test_skills.py` 為「更改答案後不能再用連猜三次」寫失敗的測試（FR-010、US2-13）
  - **Must Read**
    - `testplan.md` → BE-37 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「B 已更改答案」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T167 [US2] /tdd 綠燈 BE-37：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `use_triple_guess` 在本回合已用過技能時回 409「一回合只能用一個技能」；並做意圖驗證（FR-010、US2-13）
  - **Must Read**
    - `testplan.md` → BE-37 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useTripleGuess`、`NotAllowedNow` — Why：第 2 項檢查與提示文字
    - `research.md` → §2 — Why：以猜測數差判斷同一回合是否用過技能
- [X] T168 [US2] /tdd 重構 BE-37：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-010、US2-13）
  - **Must Read**
    - `testplan.md` → BE-37 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T169 [US2] /tdd 紅燈 BE-38：在 `backend/tests/test_skills.py` 為「連猜中不能更改答案」寫失敗的測試（FR-010）
  - **Must Read**
    - `testplan.md` → BE-38 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「A 連猜剩 2 次」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T170 [US2] /tdd 綠燈 BE-38：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `change_secret` 在連猜中回 409「一回合只能用一個技能」；並做意圖驗證（FR-010）
  - **Must Read**
    - `testplan.md` → BE-38 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useChangeSecret`、`NotAllowedNow` — Why：第 2 項檢查與提示文字
    - `research.md` → §2 — Why：連猜三次且猜測數差小於 3 時，視為同一回合
- [X] T171 [US2] /tdd 重構 BE-38：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-010）
  - **Must Read**
    - `testplan.md` → BE-38 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T172 [US2] /tdd 紅燈 BE-39：在 `backend/tests/test_skills.py` 為「不使用技能時照常換人」寫失敗的測試（FR-010、US2-15）
  - **Must Read**
    - `testplan.md` → BE-39 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T173 [US2] /tdd 綠燈 BE-39：沒有使用技能時，`backend/src/pvp1a2b_backend/domain/room.py` 的 `guess` 沒猜中就換對手；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-010、US2-15）
  - **Must Read**
    - `testplan.md` → BE-39 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `createGuess` — Why：一般猜測換對手的規則
- [X] T174 [US2] /tdd 重構 BE-39：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-010、US2-15）
  - **Must Read**
    - `testplan.md` → BE-39 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T175 [US2] /tdd 紅燈 BE-40：在 `backend/tests/test_skills.py` 為「送出猜測後不能更改答案」寫失敗的測試（FR-005、FR-010）
  - **Must Read**
    - `testplan.md` → BE-40 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T176 [US2] /tdd 綠燈 BE-40：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `change_secret` 在還沒輪到時回 409「還沒輪到你」；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-005、FR-010）
  - **Must Read**
    - `testplan.md` → BE-40 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useChangeSecret`、`NotAllowedNow` — Why：第 1 項檢查與提示文字
  - **Optional**
    - `spec.md` → Edge Cases「已送出猜測後才想更改答案」 — Why：需要確認何時可以再用時
- [X] T177 [US2] /tdd 重構 BE-40：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-005、FR-010）
  - **Must Read**
    - `testplan.md` → BE-40 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T178 [US2] /tdd 紅燈 BE-41：在 `backend/tests/test_skills.py` 為「用過的更改答案不能再用」寫失敗的測試（FR-009）
  - **Must Read**
    - `testplan.md` → BE-41 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「B 已更改答案並猜完」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T179 [US2] /tdd 綠燈 BE-41：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `change_secret` 在本局已用過時回 409「這個技能已用過」；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-009）
  - **Must Read**
    - `testplan.md` → BE-41 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `useChangeSecret`、`NotAllowedNow` — Why：第 3 項檢查與提示文字
- [X] T180 [US2] /tdd 重構 BE-41：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009）
  - **Must Read**
    - `testplan.md` → BE-41 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T181 [US2] /tdd 紅燈 BE-42：在 `backend/tests/test_skills.py` 為「對戰中不能用設定答案改答案」寫失敗的測試；只斷言 409，不斷言 `detail`，見 Notes 待確認 3（FR-005、FR-009）
  - **Must Read**
    - `testplan.md` → BE-42 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的對戰」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T182 [US2] /tdd 綠燈 BE-42：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `set_secret` 在對戰中拋出 `NotAllowedNow`（409）；提示文字見 Notes 待確認 3；並做意圖驗證（FR-005、FR-009）
  - **Must Read**
    - `testplan.md` → BE-42 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `setSecret`、`NotAllowedNow` — Why：可以使用的房間狀態與狀態碼
    - `research.md` → §2 — Why：`Room.set_secret` 只在等待對手與準備中可用
- [X] T183 [US2] /tdd 重構 BE-42：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-005、FR-009）
  - **Must Read**
    - `testplan.md` → BE-42 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令
- [X] T184 [US2] /tdd 紅燈 BE-43：在 `backend/tests/test_skills.py` 為「結束後不能用設定答案改答案」寫失敗的測試；只斷言 409，不斷言 `detail`，見 Notes 待確認 3（FR-005）
  - **Must Read**
    - `testplan.md` → BE-43 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「對戰中房間」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「操作簡稱」 — Why：代換 A、B，以及各簡稱對應的 API
    - `testplan.md` → 測試組「後端測試」 — Why：執行本案例測試的命令
- [X] T185 [US2] /tdd 綠燈 BE-43：讓 `backend/src/pvp1a2b_backend/domain/room.py` 的 `set_secret` 在結束後拋出 `NotAllowedNow`（409）；提示文字見 Notes 待確認 3；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-005）
  - **Must Read**
    - `testplan.md` → BE-43 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「後端測試」 — Why：執行全部測試的命令
    - `contracts/openapi.yaml` → `setSecret`、`NotAllowedNow` — Why：結束後的狀態碼
    - `research.md` → §2 — Why：`Room.set_secret` 只在等待對手與準備中可用
- [X] T186 [US2] /tdd 重構 BE-43：整理 `backend/tests/test_skills.py`、`backend/src/pvp1a2b_backend/domain/room.py`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-005）
  - **Must Read**
    - `testplan.md` → BE-43 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「後端測試」 — Why：每一小步後執行全部測試的命令

### Acceptance Journey（F2–F4）

- [X] T187 [US2] /tdd 紅燈 FE-19：在 `frontend/e2e/skills.spec.js` 為「B 更改答案後繼續對戰」寫失敗的測試；動畫文字用「<暱稱> · 更改答案」（US2-1～US2-3、US2-8～US2-11、FR-005、FR-007、FR-008、FR-011、NFR-001、SC-002、SC-003、SC-004）
  - **Must Read**
    - `testplan.md` → FE-19 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T188 [US2] /tdd 綠燈 FE-19：依 Journey 步驟逐步推進，每一步只寫讓該步驟通過的最少實作：在 `frontend/src/App.jsx`、`frontend/src/App.css` 加入「更改答案」按鈕與新答案欄（「確認更改」「取消」），在猜測紀錄標示「<暱稱> 更改了答案」；新答案欄展開時停用「連猜三次」，連猜中停用「更改答案」並提示「連猜中，先完成三次猜測」；在 `frontend/src/SkillEffects.jsx`、`frontend/src/SkillEffects.css` 加入外觀不同的「<暱稱> · 更改答案」動畫（US2-1～US2-3、US2-8～US2-11、FR-005、FR-007、FR-008、FR-011、NFR-001、SC-002、SC-003、SC-004）
  - **Must Read**
    - `testplan.md` → FE-19 — Why：每個步驟的預期輸出
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §3.3 A4、A5 — Why：新答案欄的操作
    - `ui/plan.md` → §4「更改答案中」「連猜三次中」「更改答案動畫播放中」「戰果結算」 — Why：畫面文字、按鈕停用與動畫外觀
    - `ui/plan.md` → §5「更改答案後的猜測紀錄」「已送出猜測後想更改答案」 — Why：標示的文字與位置，以及按鈕停用的時機
    - `ui/plan.md` → §2 — Why：動畫的配色
    - `contracts/openapi.yaml` → `useChangeSecret`、`getCurrentRoom` — Why：畫面呼叫的 API，以及 `guess_count` 的標示位置
    - `research.md` → §5 — Why：兩種動畫的差異與時間
- [X] T189 [US2] /tdd 重構 FE-19：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`、`frontend/src/App.css`、`frontend/src/SkillEffects.jsx`、`frontend/src/SkillEffects.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（US2-1～US2-3、US2-8～US2-11、FR-005、FR-007、FR-008、FR-011、NFR-001、SC-002、SC-003、SC-004）
  - **Must Read**
    - `testplan.md` → FE-19 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令

### 前端（F1–F4）

- [X] T190 [US2] /tdd 紅燈 FE-20：在 `frontend/e2e/skills.spec.js` 為「新答案格式錯誤時提示」寫失敗的測試（FR-006、US2-5）
  - **Must Read**
    - `testplan.md` → FE-20 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T191 [US2] /tdd 綠燈 FE-20：在 `frontend/src/App.jsx`、`frontend/src/App.css` 讓新答案格式錯誤時，欄下顯示「請輸入 4 個不重複的數字」，新答案欄保持展開；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-006、US2-5）
  - **Must Read**
    - `testplan.md` → FE-20 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4「欄位驗證錯誤」 — Why：紅框與錯誤文字
    - `ui/plan.md` → §5「更改答案重複數字」 — Why：觸發條件與回饋
- [X] T192 [US2] /tdd 重構 FE-20：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`、`frontend/src/App.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-006、US2-5）
  - **Must Read**
    - `testplan.md` → FE-20 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T193 [US2] /tdd 紅燈 FE-21：在 `frontend/e2e/skills.spec.js` 為「新答案和目前答案相同時提示」寫失敗的測試（FR-006、US2-6）
  - **Must Read**
    - `testplan.md` → FE-21 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T194 [US2] /tdd 綠燈 FE-21：在 `frontend/src/App.jsx`、`frontend/src/App.css` 讓新答案和目前答案相同時，欄下顯示「新答案要和目前的答案不同」；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-006、US2-6）
  - **Must Read**
    - `testplan.md` → FE-21 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §5「更改答案與目前答案相同」 — Why：觸發條件與回饋
- [X] T195 [US2] /tdd 重構 FE-21：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`、`frontend/src/App.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-006、US2-6）
  - **Must Read**
    - `testplan.md` → FE-21 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T196 [US2] /tdd 紅燈 FE-22：在 `frontend/e2e/skills.spec.js` 為「取消更改答案不算用過」寫失敗的測試（FR-009）
  - **Must Read**
    - `testplan.md` → FE-22 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T197 [US2] /tdd 綠燈 FE-22：讓 `frontend/src/App.jsx` 的「取消」只收起新答案欄，不呼叫 API；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-009）
  - **Must Read**
    - `testplan.md` → FE-22 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §3.3 A5 — Why：取消後的畫面
- [X] T198 [US2] /tdd 重構 FE-22：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009）
  - **Must Read**
    - `testplan.md` → FE-22 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T199 [US2] /tdd 紅燈 FE-23：在 `frontend/e2e/skills.spec.js` 為「用過更改答案後雙方看到已用」寫失敗的測試（FR-009、US2-12）
  - **Must Read**
    - `testplan.md` → FE-23 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T200 [US2] /tdd 綠燈 FE-23：更改答案用過後，`frontend/src/App.jsx` 的雙方狀態列顯示「已用」，「更改答案」按鈕停用；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-009、US2-12）
  - **Must Read**
    - `testplan.md` → FE-23 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4「輪到我方」 — Why：可用與已用的呈現
    - `contracts/openapi.yaml` → `available_skills` — Why：狀態列的資料來源
- [X] T201 [US2] /tdd 重構 FE-23：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-009、US2-12）
  - **Must Read**
    - `testplan.md` → FE-23 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T202 [US2] /tdd 紅燈 FE-24：在 `frontend/e2e/skills.spec.js` 為「更改答案後連猜三次按鈕停用」寫失敗的測試（FR-010、US2-13）
  - **Must Read**
    - `testplan.md` → FE-24 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T203 [US2] /tdd 綠燈 FE-24：讓 `frontend/src/App.jsx` 的「連猜三次」按鈕在更改答案後停用，提示列顯示「一回合只能用一個技能」；並做意圖驗證（FR-010、US2-13）
  - **Must Read**
    - `testplan.md` → FE-24 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §5「同一回合想用第二個技能」 — Why：按鈕停用與提示列的文字
- [X] T204 [US2] /tdd 重構 FE-24：整理 `frontend/e2e/skills.spec.js`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-010、US2-13）
  - **Must Read**
    - `testplan.md` → FE-24 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T205 [US2] /tdd 紅燈 FE-25：在 `frontend/e2e/skills.spec.js` 為「暫停動效時改用靜態提示」寫失敗的測試（FR-012、SC-003、US2-14）
  - **Must Read**
    - `testplan.md` → FE-25 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T206 [US2] /tdd 綠燈 FE-25：按「暫停動效」的玩家，由 `frontend/src/SkillEffects.jsx` 與 `frontend/src/App.jsx` 以 `role="status"` 顯示「<暱稱> 使用了更改答案」，不播放動畫；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（FR-012、SC-003、US2-14）
  - **Must Read**
    - `testplan.md` → FE-25 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4「靜態技能提示」 — Why：提示的位置與時間
    - `ui/plan.md` → §5「玩家已暫停動效」 — Why：提示的文字
- [X] T207 [US2] /tdd 重構 FE-25：整理 `frontend/e2e/skills.spec.js`、`frontend/src/SkillEffects.jsx`、`frontend/src/App.jsx`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（FR-012、SC-003、US2-14）
  - **Must Read**
    - `testplan.md` → FE-25 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令
- [X] T208 [US2] /tdd 紅燈 FE-26：在 `frontend/e2e/skills.spec.js` 為「更改答案動畫 2 秒內結束」寫失敗的測試（NFR-002）
  - **Must Read**
    - `testplan.md` → FE-26 — Why：前置條件、輸入、觀測通道、預期輸出與預期 Red
    - `testplan.md` → Fixture「輪到 B 的瀏覽器玩家」 — Why：前置條件的建立方式
    - `testplan.md` → 環境「先手」、「動效」 — Why：代換 A、B 的暱稱，以及執行本案例的瀏覽器設定
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行本案例測試的命令
- [X] T209 [US2] /tdd 綠燈 FE-26：讓 `frontend/src/SkillEffects.jsx`、`frontend/src/SkillEffects.css` 的更改答案動畫在 2 秒內移除；前面案例的實作已涵蓋的部分不重寫；並做意圖驗證（NFR-002）
  - **Must Read**
    - `testplan.md` → FE-26 — Why：要通過的預期輸出，以及意圖驗證要破壞的行為
    - `testplan.md` → 測試組「前端畫面測試」 — Why：執行全部測試的命令
    - `ui/plan.md` → §4「更改答案動畫播放中」 — Why：動畫的時間
    - `research.md` → §5 — Why：以 `setTimeout` 移除元素，最長 1.5 秒
- [X] T210 [US2] /tdd 重構 FE-26：整理 `frontend/e2e/skills.spec.js`、`frontend/src/SkillEffects.jsx`、`frontend/src/SkillEffects.css`，全部測試保持通過；沒有需要整理的內容時寫明「沒有修改」（NFR-002）
  - **Must Read**
    - `testplan.md` → FE-26 — Why：重構後的測試仍要檢查同一個意圖
    - `testplan.md` → 測試組「前端畫面測試」 — Why：每一小步後執行全部測試的命令

**Checkpoint**: 同 Phase 3，另外 US1 的測試全部保持通過

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T211 [P] [非 TDD] 請使用者看畫面，確認「連猜三次」與「更改答案」的動畫外觀可以分辨，並符合「咻咻咻」的效果（FR-011、US2-1）。原因：動畫外觀要由人判斷，testplan.md 不納入自動測試
  - **Must Read**
    - `spec.md` → FR-011 — Why：動畫必須可以分辨
    - `ui/plan.md` → §4「連猜三次動畫播放中」「更改答案動畫播放中」 — Why：兩種動畫應有的外觀
- [ ] T212 [P] [非 TDD] 上線前找 10 位首次使用技能的玩家試玩，不給說明，記錄成功使用兩種技能的人數，至少 9 位成功才通過（SC-005）。原因：testplan.md 不納入，需要真人量測
  - **Must Read**
    - `spec.md` → SC-005 — Why：量測對象與通過標準
- [X] T213 [非 TDD] 執行 `cd backend && uv run pytest`、`cd frontend && npm run test:e2e`、`npm run lint` 與 `npm run build`，確認全部通過，並記錄既有測試的通過率（NFR-001、NFR-002、SC-001～SC-004）。原因：回歸驗證
  - **Must Read**
    - `testplan.md` → 測試組「後端測試」、「前端畫面測試」 — Why：兩個完整的測試命令
    - `spec.md` → SC-001、SC-002、SC-003、SC-004 — Why：自動測試要支持的成功標準
    - `research.md` → §6 — Why：以 oxlint 檢查程式碼

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3～4)**: 依 testplan.md「開發順序」循序進行：US1 → US2。US2「一回合只能用一個技能」的案例要用到 US1 的連猜三次
- **Polish (Final Phase)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1，開發順序 1)**: Can start after Foundational (Phase 2) - 只用既有的 001 對戰功能
- **User Story 2 (P2，開發順序 2)**: 需要 US1 的連猜三次 API 建立 Fixture「A 連猜剩 2 次」；`room.py`、`routes.py`、`App.jsx`、`SkillEffects.jsx` 擴充 US1 的任務

### Within Each User Story

- 同一個案例：紅燈 → 綠燈 → 重構，一定循序
- 下一個案例的紅燈，在上一個案例的重構完成後才開始
- 案例順序依 testplan.md：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證

### Parallel Opportunities

- Polish：兩個人工驗證任務可平行
- User Story Phase 內的 TDD 任務不平行：每個綠燈任務都要執行全部測試，且多數任務修改同一個檔案

---

## Implementation Strategy

### MVP First (開發順序 1 的 User Story)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1（開發順序 1）
4. **STOP and VALIDATE**: 執行 testplan.md 的 FE-01，確認玩家可以連猜三次、停牌一回合，之後恢復正常輪流
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP：可以用連猜三次搶攻)
3. Add User Story 2 → Test independently → Deploy/Demo（可以用更改答案防守）
4. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- 已決定：技能動畫文字採用 `ui/plan.md` §4 的格式「<暱稱> · <技能名稱>」，例如「阿哲 · 連猜三次」，不用 spec.md 情境中的「A：連猜三次」
- 新增或修改的檔案都依 plan.md 的 Source Code；另外會修改既有的 `backend/tests/conftest.py`（Repository 測試的 fixture）與 `frontend/e2e/input-rules.spec.js`（既有測試更新）
- 待確認 1：「連猜三次」確認提示的文字，`ui/plan.md` §4 寫「下一回合你會停牌。確認後才會使用。」，雛形 `ui/index.html` 的文字不同。影響 T069、T070；暫行做法：採用 `ui/plan.md`
- 待確認 2：同一回合重送連猜三次時，合約的檢查順序會得到「一回合只能用一個技能」，合約的另一句寫「因本局已用過」。影響 T066、T067；暫行做法：依檢查順序實作，測試只斷言 409
- 待確認 3：合約沒有寫 `setSecret` 被拒絕時的 `detail`。影響 T181、T182、T184、T185；暫行做法：拋出 `NotAllowedNow`，測試只斷言 409，提示文字等 api-plan 補上
- 待確認 4：畫面要顯示「本回合已跳過」，但合約只有 `stun_pending`，沒有「剛跳過」的欄位。影響 T070；暫行做法：前端看到 `stun_pending` 由 true 變成 false 時顯示，斷線期間錯過的不補
- 待確認 5：動效暫停時的猜測短動畫，`ui/plan.md` §3.3 A7 寫改為靜態提示，`research.md` §5 寫不顯示。影響 T110；暫行做法：依 `research.md` §5 不顯示

---

## Phase 6: Convergence

**Purpose**: 處理 `convergence.md` 第 1 輪的附加任務（G4）

- [X] T214 [非 TDD] 在 `frontend/src/App.jsx` 讓新答案欄展開時「更改答案」按鈕保持可按：按鈕停用條件不再包含新答案欄展開，新答案被拒絕（例如顯示「請輸入 4 個不重複的數字」）後仍可按；「連猜三次」按鈕在新答案欄展開時照常停用（FR-006、G4）。原因：convergence 缺口
  - **Must Read**
    - `convergence.md` → G4 — Why：剩餘工作是新答案欄展開時讓「更改答案」按鈕保持可按，證據指出程式位置在 `frontend/src/App.jsx:326` 的停用條件
    - `ui/plan.md` → §5「更改答案重複數字」 — Why：新答案被拒絕後的畫面回饋，含「『更改答案』按鈕仍可按」與不記為已用
    - `ui/plan.md` → §4「更改答案中」 — Why：新答案欄展開時只停用「連猜三次」

**Checkpoint**: convergence.md 第 1 輪的附加任務完成，可以再執行 converge
