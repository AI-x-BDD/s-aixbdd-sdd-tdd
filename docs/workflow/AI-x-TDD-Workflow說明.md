# AI x TDD Workflow 說明

這份文件說明本專案的 AI x TDD Workflow：要依什麼順序使用哪些 Skill、每一步讀什麼、產出什麼，以及測試驅動開發與完整驗收在哪一步發生。

對應道館 4 第一題的繳交證據 1：「完整 Skill packages 與 Skills 使用順序」。Skill 都放在 `.agents/skills/`，`.claude/skills/` 內容相同。

## 1. 一眼看懂

```
/s-specify（需求規格）
→ /technical-research（技術研究）
→ /system-analysis（系統分析）
   ├─ /api-plan（API 合約）
   ├─ /data-plan（資料模型）
   └─ /ui-plan（畫面規劃）
→ /testplan（測試計畫）          ← 使用者確認後才往下
→ /tasks（任務拆解）
→ /implement（依任務實作）
   └─ /tdd（測試驅動開發）：紅燈 → 綠燈 → 重構
```

- 每一大步由使用者輸入指令啟動。前一步的產出檔，就是下一步的輸入。
- `/system-analysis` 會自動委派三支 Planner，使用者不必分別輸入。
- `/implement` 會依序做完全部任務，遇到紅燈、綠燈、重構任務時自動使用 `/tdd`，全程不問使用者。

題目寫的 `/specify`，在本專案是 `/s-specify`。

## 2. 每一步的輸入與產出

所有產出都放在同一個 spec 目錄，例如 `specs/004-grand-entrance-effects/`。

| 順序 | 使用者輸入 | 讀取 | 產出 | 會停下來問使用者嗎 |
| --- | --- | --- | --- | --- |
| 1 | `/s-specify <功能描述>` | 使用者的功能描述 | `spec.md`（User Story、FR／NFR、成功標準）、`checklists/requirements.md`（規格品質清單） | 需求有重大缺口時，用 `clarify` 提問 |
| 2 | `/technical-research` | `spec.md`、使用者的技術限制 | `research.md`（每個技術決策與被捨棄的方案）、`techstack.md`（技術堆疊總覽，含測試框架） | 技術限制互相衝突時提問 |
| 3 | `/system-analysis` | `spec.md`、`research.md` | `plan.md`（系統介面盤點、介面編號、Wave、專案結構），再委派下面三支 | 不會 |
| 3a | （自動委派）`api-plan` | `plan.md` 的後端介面 | `contracts/openapi.yaml`（HTTP）或 AsyncAPI（事件） | 不會 |
| 3b | （自動委派）`data-plan` | `plan.md` 的資料庫介面 | `data/data-model.dbml`（資料表、約束、狀態轉換） | 不會 |
| 3c | （自動委派）`ui-plan` | `plan.md` 的前端介面 | `ui/plan.md`（畫面、狀態、錯誤回饋）、`ui/index.html`（可互動雛形） | 會先問視覺風格 |
| 4 | `/testplan` | `spec.md`、`plan.md`、`research.md`、`contracts/`、`data/`、`ui/plan.md` | `testplan.md`（見第 3 節） | **會。使用者明確確認後，才交給 `/tasks`** |
| 5 | `/tasks` | 上面全部，以 `testplan.md` 為主 | `tasks.md`（見第 3 節） | 不會 |
| 6 | `/implement` | `tasks.md`，每個任務只讀它列出的文件部位 | 程式碼、測試、每個任務一個 commit、完成報告 | 不會 |

## 3. 測試計畫如何變成 TDD 開發

### 3.1 `/testplan`：把需求轉成測試案例

`testplan.md` 以 User Story 為單位，每個 User Story 一節：

- **開發順序**：依 User Story 之間的依賴排序，不依優先序。
- **Seams**：每個測試組從哪裡測、能抓到什麼問題、抓不到什麼問題。
- **Fixtures**：具名的前置資料。
- **測試案例**，分三種：
  - **Acceptance Journey**：每個 User Story 恰好一條，驗證這個故事從頭到尾能完成。
  - **TDD Slice**：小的測試案例。每個寫出意圖、前置條件、具體輸入、觀測通道、預期輸出、必須不變的事、預期 Red、需求依據。
  - **NFR 驗證案例**：無法放進紅燈 → 綠燈的非功能需求，寫出量測步驟、通過門檻、執行時機。

寫完後，`scripts/check_testplan.py` 會檢查格式。使用者確認後才往下。

### 3.2 `/tasks`：每個案例拆成三個任務

| testplan.md 的案例 | tasks.md 的任務 |
| --- | --- |
| TDD Slice、Acceptance Journey | `/tdd 紅燈 <案例編號>`、`/tdd 綠燈 <案例編號>`、`/tdd 重構 <案例編號>` 三個相鄰任務 |
| NFR 驗證案例 | 一個 `[非 TDD]` 任務，排在該 User Story Phase 的最後 |
| 環境設定、文件、回歸驗證 | `[非 TDD]` 任務，寫出原因 |

Phase 的順序：Setup → Foundational（只放環境）→ 每個 User Story 一個 Phase（依開發順序）→ Polish。

每個 User Story Phase 內的順序：資料庫 → 後端 → Acceptance Journey → 前端 → NFR 驗證。

每個任務列出執行時要讀的文件部位（Must Read／Optional）。寫完後，`scripts/check_tasks.py` 會檢查格式。

### 3.3 `/implement` 怎麼使用 `/tdd`

`/implement` 依 `tasks.md` 順序一次做一個任務：

1. 任務是 `/tdd <步驟> <案例編號>` 時，`implement` 讀取 `.agents/skills/tdd/SKILL.md`，用「單一步驟模式」只做這一步：
   - **紅燈**：依案例寫測試，執行後確認它失敗，而且失敗原因是功能還不存在。
   - **綠燈**：只寫讓測試通過的最少程式，再執行全部測試。TDD Slice 還要做「意圖驗證」：暫時破壞實作，確認測試會失敗，再還原。Acceptance Journey 依步驟逐一先失敗、再通過。
   - **重構**：一小步一小步整理程式，每一步都重跑全部測試，不改變行為與測試的預期值。
2. 任務是 `[非 TDD]` 時，`implement` 直接實作。
3. 任務驗證通過後，`implement` 用 `scripts/tasks_state.py` 打勾，再建立一個 commit：紅燈 `test`、綠燈 `feat`、重構 `refactor`、`[非 TDD]` `chore`。

## 4. 完整驗收在哪裡執行

| 驗收 | 在哪一步 | 做什麼 |
| --- | --- | --- |
| 每個任務 | `/implement` 的任務驗證 | 綠燈、重構任務都要執行全部測試並通過 |
| Acceptance Journey | User Story Phase 中的紅燈、綠燈、重構任務 | 驗證這個 User Story 從頭到尾能完成 |
| NFR 驗證 | User Story Phase 最後的 `[非 TDD]` 任務 | 依 testplan.md 的量測步驟與門檻量測 |
| Phase Checkpoint | 每個 Phase 的最後一個任務完成時 | 依 Phase 類型驗證，失敗時修正，最多 3 輪 |
| Polish 回歸 | Polish Phase 的 `[非 TDD]` 任務與 Checkpoint | 重跑各端完整的測試與檢查命令（型別檢查、lint、建置），以及上線前的人工量測 |

依據：`.agents/skills/tasks/rules/任務清單-格式規範.md`、`.agents/skills/implement/rules/任務驗證-格式規範.md`、`.agents/skills/implement/SKILL.md`。

## 5. 選用的檢查步驟

| Skill | 放在哪裡 | 用途 |
| --- | --- | --- |
| `clarify-over-specs` | `/s-specify` 之後 | 對整份 `spec.md` 做多面向澄清 |
| `notification-plan` | `/system-analysis` 之後、`/testplan` 之前 | 有外部通知介面（排程、Webhook、通知服務）時，規劃通知的可靠性 |
| `analyze` | `/tasks` 之後、`/implement` 之前 | 檢查 spec、plan、Planner 產出與 tasks 是否一致 |
| `converge` | `/implement` 之後 | 對照程式與所有文件，找出還沒做到的地方，寫成 `convergence.md`；再用 `/tasks` 的附加模式補任務 |

## 6. 28 支 Skill 分類

### 流程主幹（10 支）

`s-specify`、`technical-research`、`system-analysis`、`api-plan`、`data-plan`、`ui-plan`、`testplan`、`tasks`、`implement`、`tdd`

### 條件式步驟（2 支）

`notification-plan`（有外部通知介面才用）、`clarify-over-specs`（選用）

### 輔助與品質檢查（5 支）

| Skill | 用途 |
| --- | --- |
| `analyze` | 實作前檢查文件一致性 |
| `converge` | 實作後找出程式與文件的落差 |
| `code-review` | 依程式規範與規格審查變更 |
| `clarify` | 向使用者提問釐清需求，被其他 Skill 委派 |
| `constitution` | 新增或修改專案憲法規則 |

### 製作 Skill 的工具（11 支）

不是 TDD Workflow 的步驟，用來建立或改進上面的 Skill。

`skill-engineering`、`artifact-to-skill-engineering`、`skill-form-description`、`skill-form-sop`、`skill-form-rule`、`skill-form-template`、`skill-form-script`、`skill-derive-rule`、`skill-derive-template`、`skill-derive-script`、`user-verify-skill`

## 7. 專案憲法

本專案的 Skill 會讀取 `.agents/constitution/` 的規則；目錄不存在時略過，流程照常執行。專案憲法在開發新作品時才建立，不從其他專案複製。
