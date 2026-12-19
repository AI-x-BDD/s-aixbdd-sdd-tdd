# 一致性分析報告：四子棋線上雙人對戰

- **Spec 目錄**：`specs/001-connect-four-online-pvp`
- **分析日期**：2026-12-14
- **已分析文件**：`spec.md`、`plan.md`、`research.md`、`techstack.md`、`testplan.md`、`tasks.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`、`ui/index.html`
- **已讀取的憲法檔**：`.agents/constitution/shared.md`、`.agents/constitution/skills/implement/code.md`
- **說明**：本報告不修改任何上游文件。

## 1. 問題清單

| ID | 類別 | 嚴重度 | 位置 | 摘要 | 建議 | 處理 Skill |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | 無阻礙實作的一致性問題。原有兩模式驗收範圍依規格和參考證據列管。 | — | — |

超過 50 筆的部分：0

## 2. 需求涵蓋

| 需求編號 | 計入涵蓋率 | 有任務 | 任務 ID | 備註 |
| --- | --- | --- | --- | --- |
| FR-001 | 是 | 是 | T009、T010、T011、T015、T016、T017、T030、T031、T032 | 依測試計畫的案例建立 |
| FR-002 | 是 | 是 | T006、T007、T008、T012、T013、T014、T015、T016、T017、T018、T019、T020、T027、T028、T029、T030、T031、T032、T085、T086、T087 | 依測試計畫的案例建立 |
| FR-003 | 是 | 是 | T021、T022、T023、T030、T031、T032 | 依測試計畫的案例建立 |
| FR-007 | 是 | 是 | T018、T019、T020、T024、T025、T026、T027、T028、T029 | 依測試計畫的案例建立 |
| FR-004 | 是 | 是 | T051、T052、T053、T054、T055、T056、T088、T089、T090 | 依測試計畫的案例建立 |
| FR-005 | 是 | 是 | T033、T034、T035、T036、T037、T038、T039、T040、T041、T042、T043、T044、T045、T046、T047、T048、T049、T050、T051、T052、T053 | 依測試計畫的案例建立 |
| FR-006 | 是 | 是 | T045、T046、T047、T048、T049、T050、T051、T052、T053 | 依測試計畫的案例建立 |
| NFR-001 | 是 | 是 | T057 | 依測試計畫的案例建立 |
| FR-008 | 是 | 是 | T082、T083、T084 | 依測試計畫的案例建立 |
| FR-009 | 是 | 是 | T064、T065、T066、T067、T068、T069、T088、T089、T090、T091、T092、T093 | 依測試計畫的案例建立 |
| FR-010 | 是 | 是 | T064、T065、T066、T070、T071、T072、T073、T074、T075、T076、T077、T078、T079、T080、T081、T088、T089、T090 | 依測試計畫的案例建立 |
| FR-011 | 是 | 是 | T064、T065、T066、T070、T071、T072、T073、T074、T075、T079、T080、T081、T085、T086、T087、T088、T089、T090、T106、T107、T108 | 依測試計畫的案例建立 |
| FR-012 | 是 | 是 | T094、T095、T096、T097、T098、T099、T103、T104、T105、T106、T107、T108 | 依測試計畫的案例建立 |
| FR-013 | 是 | 是 | T100、T101、T102、T103、T104、T105、T106、T107、T108 | 依測試計畫的案例建立 |
| FR-014 | 是 | 是 | T106、T107、T108 | 依測試計畫的案例建立 |
| FR-017 | 是 | 是 | T058、T059、T060、T061、T062、T063 | 依測試計畫的案例建立 |
| FR-015 | 是 | 是 | T006、T007、T008、T033、T034、T035、T064、T065、T066、T070、T071、T072、T076、T077、T078、T079、T080、T081、T088、T089、T090、T094、T095、T096、T097、T098、T099、T106、T107、T108 | 依測試計畫的案例建立 |
| FR-016 | 是 | 是 | T009、T010、T011、T012、T013、T014、T015、T016、T017、T021、T022、T023、T024、T025、T026、T027、T028、T029、T033、T034、T035、T036、T037、T038、T042、T043、T044、T073、T074、T075、T076、T077、T078、T079、T080、T081、T082、T083、T084、T085、T086、T087、T097、T098、T099、T103、T104、T105 | 依測試計畫的案例建立 |
| FR-018 | 是 | 是 | T061、T062、T063 | 依測試計畫的案例建立 |
| SC-001 | 是 | 是 | T051、T052、T053 | 依測試計畫的案例建立 |
| SC-002 | 是 | 是 | T057 | 依測試計畫的案例建立 |
| SC-003 | 是 | 是 | T036、T037、T038 | 依測試計畫的案例建立 |
| SC-004 | 是 | 是 | T106、T107、T108 | 依測試計畫的案例建立 |
| SC-005 | 是 | 是 | T106、T107、T108 | 依測試計畫的案例建立 |

## 3. 介面涵蓋

| 介面 | 端點類型 | Planner 產出 | 任務 | 備註 |
| --- | --- | --- | --- | --- |
| F1 | 前端（玩家 → Vue） | `ui/plan.md` → UI 規劃：四子棋線上雙人對戰、`ui/plan.md` → 1. 畫面範疇、`ui/plan.md` → 3.1 頁面清單 | T061、T062、T063 | 有對應實作與檢查 |
| F2 | 前端（玩家 → Vue） | `ui/plan.md` → UI 規劃：四子棋線上雙人對戰、`ui/plan.md` → 1. 畫面範疇、`ui/plan.md` → 3.1 頁面清單 | T030、T031、T032 | 有對應實作與檢查 |
| F3 | 前端（玩家 → Vue） | `ui/plan.md` → UI 規劃：四子棋線上雙人對戰、`ui/plan.md` → 1. 畫面範疇、`ui/plan.md` → 3.1 頁面清單 | T051、T052、T053、T054、T055、T056、T057 | 有對應實作與檢查 |
| F4 | 前端（玩家 → Vue） | `ui/plan.md` → UI 規劃：四子棋線上雙人對戰、`ui/plan.md` → 1. 畫面範疇、`ui/plan.md` → 3.1 頁面清單 | T088、T089、T090、T091、T092、T093、T106、T107、T108 | 有對應實作與檢查 |
| F5 | 前端（玩家 → Vue） | `ui/plan.md` → UI 規劃：四子棋線上雙人對戰、`ui/plan.md` → 1. 畫面範疇、`ui/plan.md` → 3.1 頁面清單 | T106、T107、T108 | 有對應實作與檢查 |
| D1 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → Table online_rooms、`data/data-model.dbml` → Table online_room_members、`data/data-model.dbml` → Table online_command_receipts | T006、T007、T008 | 有對應實作與檢查 |
| D2 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → Table online_games、`data/data-model.dbml` → Table online_moves | T033、T034、T035 | 有對應實作與檢查 |
| D3 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → Table online_room_presence | T064、T065、T066 | 有對應實作與檢查 |
| D4 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → Table online_messages | T094、T095、T096 | 有對應實作與檢查 |
| B1 | 後端（Vue → Spring Boot） | `contracts/openapi.yaml` → createRoom、`contracts/openapi.yaml` → joinRoom、`contracts/openapi.yaml` → readyRoom、`contracts/openapi.yaml` → leaveRoom | T009、T010、T011、T012、T013、T014、T015、T016、T017、T018、T019、T020、T021、T022、T023、T024、T025、T026、T027、T028、T029、T030、T031、T032 | 有對應實作與檢查 |
| B2 | 後端（Vue → Spring Boot） | `contracts/openapi.yaml` → playMove | T036、T037、T038、T039、T040、T041、T042、T043、T044、T045、T046、T047、T048、T049、T050、T051、T052、T053、T057 | 有對應實作與檢查 |
| B3 | 後端（Vue → Spring Boot） | `contracts/openapi.yaml` → syncRoom | T067、T068、T069、T070、T071、T072、T073、T074、T075、T076、T077、T078、T079、T080、T081、T082、T083、T084、T085、T086、T087、T088、T089、T090 | 有對應實作與檢查 |
| B4 | 後端（Vue → Spring Boot） | `contracts/openapi.yaml` → sendMessage、`contracts/openapi.yaml` → listMessages | T097、T098、T099、T100、T101、T102、T103、T104、T105、T106、T107、T108 | 有對應實作與檢查 |
| B5 | 後端（Vue → Spring Boot） | `contracts/openapi.yaml` → createLocalGame、`contracts/openapi.yaml` → playLocalMove | T058、T059、T060、T061、T062、T063 | 有對應實作與檢查 |

## 4. 欄位涵蓋

| 欄位 | 資料模型位置 | 規則 | 實作任務 | 備註 |
| --- | --- | --- | --- | --- |
| `online_rooms.status` | `data/data-model.dbml` 第 56 行 | 轉換 | T007、T010、T022 | 在實作任務引用 |
| `online_command_receipts.state` | `data/data-model.dbml` 第 87 行 | 轉換 | T010 | 在實作任務引用 |
| `online_games.result` | `data/data-model.dbml` 第 104 行 | 轉換、跨欄位 | T022、T034 | 在實作任務引用 |
| `online_games.winner_member_id` | `data/data-model.dbml` 第 105 行 | 跨欄位 | T022、T034 | 在實作任務引用 |
| `online_moves.turn_number` | `data/data-model.dbml` 第 112 行 | 驗證 | T022、T034 | 在實作任務引用 |
| `online_moves.column_number` | `data/data-model.dbml` 第 113 行 | 驗證 | T022、T034 | 在實作任務引用 |
| `online_room_presence.last_seen_at` | `data/data-model.dbml` 第 125 行 | 驗證、跨欄位 | T010、T065 | 在實作任務引用 |
| `online_room_presence.expired_at` | `data/data-model.dbml` 第 126 行 | 跨欄位 | T010、T065 | 在實作任務引用 |
| `online_messages.body` | `data/data-model.dbml` 第 140 行 | 驗證 | T095 | 在實作任務引用 |

## 5. 憲法遵循

| 憲法檔 | Rule | 適用產出物 | 結果 | 問題 ID |
| --- | --- | --- | --- | --- |
| `.agents/constitution/shared.md` | Rule 1 | 所有 SDD 文件 | 通過 | — |
| `.agents/constitution/skills/implement/code.md` | Rule 1 | 程式碼 | 不適用 | — |
| `.agents/constitution/skills/implement/code.md` | Rule 2 | 程式碼 | 不適用 | — |
| `.agents/constitution/skills/implement/code.md` | Rule 3 | 程式碼 | 不適用 | — |
| `.agents/constitution/skills/implement/code.md` | Rule 4 | 程式碼 | 不適用 | — |

## 6. 沒有對應需求的任務

以下任務屬工程骨架、工具環境、文件或總回歸：T001、T002、T003、T004、T005、T109、T110。

## 7. 統計

| 項目 | 數字 |
| --- | --- |
| 需求總數 | 24 |
| 不計入涵蓋率的 SC | 0 |
| 計入涵蓋率的需求數 | 24 |
| 有任務的需求數 | 24 |
| 涵蓋率 | 100.0% |
| 任務總數 | 110 |
| 介面總數 | 14 |
| 沒有 Planner 產出的介面數 | 0 |
| 沒有任務的介面數 | 0 |
| 受約束欄位數 | 9 |
| 沒有 Must Read 引用的受約束欄位數 | 0 |
| 找不到的欄位引用數 | 0 |
| 問題數（依類別） | 0 |
| 問題數（依嚴重度） | CRITICAL 0、HIGH 0、MEDIUM 0、LOW 0 |

## 8. 下一步

交由 Step 6 的 implement Skill 自 Setup 開始。先讀工作進度與保留的版本，再依 `tasks_state.py` 取下一個任務。產品行為需實作後再執行採用的 HTTP、真資料庫、瀏覽器和覆蓋率門檻。

交叉檢查涵蓋三條關鍵時序。入房先依身分與操作識別鎖定回執，再鎖同房席位。落子以已確認手數作請求條件，成功存入下一手。重連與排程在同一交易判斷資格，使用獨立唯讀資料觀測，避免同步請求幫排程完成裁定。前端的欄號 1～7 和 API 0～6 應於邊界轉換，並以已驗證的房間和 revision 更新畫面。
