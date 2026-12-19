# 一致性分析報告：四子棋線上雙人對戰

- **Spec 目錄**：`specs/001-connect-four-online`
- **分析日期**：2026-12-14
- **已分析文件**：`spec.md`、`research.md`、`techstack.md`、`plan.md`、`testplan.md`、`tasks.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`、`ui/index.html`
- **已讀取的憲法檔**：`.agents/constitution/shared.md`、`.agents/constitution/skills/implement/code.md`
- **說明**：本報告不修改任何上游文件。

## 1. 問題清單

| ID | 類別 | 嚴重度 | 位置 | 摘要 | 建議 | 處理 Skill |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | 無未處理問題 | — | — |

超過 50 筆的部分：無

## 2. 需求涵蓋

| 需求編號 | 計入涵蓋率 | 有任務 | 任務 ID | 備註 |
| --- | --- | --- | --- | --- |
| FR-001 | 是 | 是 | T004、T005、T006、T013、T014、T015、T070、T071、T072 | — |
| FR-002 | 是 | 是 | T007、T008、T009、T016、T017、T018、T019、T020、T021、T064、T065、T066 | — |
| FR-003 | 是 | 是 | T022、T023、T024、T070、T071、T072 | — |
| FR-004 | 是 | 是 | T025、T026、T027、T070、T071、T072、T073、T074、T075 | — |
| FR-005 | 是 | 是 | T010、T011、T012、T025、T026、T027、T028、T029、T030、T031、T032、T033、T034、T035、T036、T037、T038、T039、T040、T041、T042 | — |
| FR-006 | 是 | 是 | T043、T044、T045、T046、T047、T048、T049、T050、T051、T052、T053、T054、T055、T056、T057、T058、T059、T060、T070、T071、T072 | — |
| FR-007 | 是 | 是 | T061、T062、T063、T064、T065、T066 | — |
| FR-017 | 是 | 是 | T076、T077、T078 | — |
| FR-018 | 是 | 是 | T079、T080、T081 | — |
| NFR-001 | 是 | 是 | T082 | — |
| FR-008 | 是 | 是 | T086、T087、T088 | — |
| FR-009 | 是 | 是 | T083、T084、T085、T089、T090、T091、T104、T105、T106、T107、T108、T109 | — |
| FR-010 | 是 | 是 | T092、T093、T094、T095、T096、T097、T098、T099、T100、T101、T102、T103、T104、T105、T106 | — |
| FR-011 | 是 | 是 | T083、T084、T085、T092、T093、T094、T104、T105、T106、T119、T120、T121 | — |
| FR-012 | 是 | 是 | T110、T111、T112、T119、T120、T121、T122、T123、T124 | — |
| FR-013 | 是 | 是 | T113、T114、T115、T116、T117、T118、T128、T129、T130 | — |
| FR-014 | 是 | 是 | T125、T126、T127 | — |
| FR-015 | 是 | 是 | T004、T005、T006、T010、T011、T012、T083、T084、T085、T092、T093、T094、T104、T105、T106、T110、T111、T112、T119、T120、T121、T122、T123、T124 | — |
| FR-016 | 是 | 是 | T007、T008、T009、T010、T011、T012、T016、T017、T018、T022、T023、T024、T061、T062、T063、T067、T068、T069、T086、T087、T088、T095、T096、T097、T101、T102、T103、T110、T111、T112、T113、T114、T115 | — |
| SC-001 | 是 | 是 | T070、T071、T072 | — |
| SC-002 | 是 | 是 | T082 | — |
| SC-003 | 是 | 是 | T010、T011、T012 | — |
| SC-004 | 是 | 是 | T119、T120、T121、T122、T123、T124 | — |
| SC-005 | 是 | 是 | T113、T114、T115、T122、T123、T124 | — |

## 3. 介面涵蓋

| 介面 | 端點類型 | Planner 產出 | 任務 | 備註 |
| --- | --- | --- | --- | --- |
| F1 | 前端（使用者 → 前端） | `ui/plan.md` → UI 規劃：四子棋線上雙人對戰、`ui/plan.md` → 1. 畫面範疇、`ui/plan.md` → 3.1 頁面清單 | T070、T071、T072、T073、T074、T075、T076、T077、T078、T079、T080、T081 | — |
| F2 | 前端（使用者 → 前端） | `ui/plan.md` → UI 規劃：四子棋線上雙人對戰、`ui/plan.md` → 1. 畫面範疇、`ui/plan.md` → 3.1 頁面清單 | T070、T071、T072、T073、T074、T075、T076、T077、T078、T079、T080、T081、T082、T104、T105、T106、T107、T108、T109 | — |
| F3 | 前端（使用者 → 前端） | `ui/plan.md` → UI 規劃：四子棋線上雙人對戰、`ui/plan.md` → 1. 畫面範疇、`ui/plan.md` → 3.1 頁面清單 | T104、T105、T106、T107、T108、T109、T122、T123、T124 | — |
| F4 | 前端（使用者 → 前端） | `ui/plan.md` → UI 規劃：四子棋線上雙人對戰、`ui/plan.md` → 1. 畫面範疇、`ui/plan.md` → 3.1 頁面清單 | T122、T123、T124、T125、T126、T127、T128、T129、T130 | — |
| B1 | 後端（前端 → 後端） | `contracts/openapi.yaml` → createRoom、`contracts/openapi.yaml` → joinRoom、`contracts/openapi.yaml` → markReady | T013、T014、T015、T016、T017、T018、T019、T020、T021、T022、T023、T024、T025、T026、T027、T028、T029、T030、T031、T032、T033、T034、T035、T036、T037、T038、T039、T040、T041、T042、T043、T044、T045、T046、T047、T048、T049、T050、T051、T052、T053、T054、T055、T056、T057、T058、T059、T060、T061、T062、T063、T064、T065、T066、T067、T068、T069 | — |
| B2 | 後端（前端 → 後端） | `contracts/openapi.yaml` → playMove | T013、T014、T015、T016、T017、T018、T019、T020、T021、T022、T023、T024、T025、T026、T027、T028、T029、T030、T031、T032、T033、T034、T035、T036、T037、T038、T039、T040、T041、T042、T043、T044、T045、T046、T047、T048、T049、T050、T051、T052、T053、T054、T055、T056、T057、T058、T059、T060、T061、T062、T063、T064、T065、T066、T067、T068、T069、T086、T087、T088、T089、T090、T091、T092、T093、T094、T095、T096、T097、T098、T099、T100、T101、T102、T103 | — |
| B3 | 後端（前端 → 後端） | `contracts/openapi.yaml` → syncRoom、`contracts/openapi.yaml` → leaveRoom | T013、T014、T015、T016、T017、T018、T019、T020、T021、T022、T023、T024、T025、T026、T027、T028、T029、T030、T031、T032、T033、T034、T035、T036、T037、T038、T039、T040、T041、T042、T043、T044、T045、T046、T047、T048、T049、T050、T051、T052、T053、T054、T055、T056、T057、T058、T059、T060、T061、T062、T063、T064、T065、T066、T067、T068、T069、T082、T086、T087、T088、T089、T090、T091、T092、T093、T094、T095、T096、T097、T098、T099、T100、T101、T102、T103、T113、T114、T115、T116、T117、T118、T119、T120、T121 | — |
| B4 | 後端（前端 → 後端） | `contracts/openapi.yaml` → sendMessage、`contracts/openapi.yaml` → listMessages | T113、T114、T115、T116、T117、T118、T119、T120、T121 | — |
| D1 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → Table online_rooms、`data/data-model.dbml` → Table online_room_members、`data/data-model.dbml` → Table online_operation_receipts | T004、T005、T006、T007、T008、T009、T010、T011、T012、T110、T111、T112 | — |
| D2 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → Table online_games、`data/data-model.dbml` → Table online_moves | T004、T005、T006、T007、T008、T009、T010、T011、T012 | — |
| D3 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → Table online_room_presence | T083、T084、T085 | — |
| D4 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → Table online_messages | T110、T111、T112 | — |

## 4. 欄位涵蓋

| 欄位 | 資料模型位置 | 規則 | 實作任務 | 備註 |
| --- | --- | --- | --- | --- |
| `online_rooms.status` | `data/data-model.dbml` 第 50 行 | 轉換 | T005、T008、T011、T111 | 綠燈任務 |
| `online_room_members.assigned_seat` | `data/data-model.dbml` 第 63 行 | 跨欄位 | T005、T008、T011、T111 | 綠燈任務 |
| `online_room_members.active_seat` | `data/data-model.dbml` 第 64 行 | 跨欄位 | T005、T008、T011、T111 | 綠燈任務 |
| `online_games.result` | `data/data-model.dbml` 第 99 行 | 轉換、跨欄位 | T011 | 綠燈任務 |
| `online_games.winner_member_id` | `data/data-model.dbml` 第 100 行 | 跨欄位 | T011 | 綠燈任務 |
| `online_moves.turn_number` | `data/data-model.dbml` 第 107 行 | 驗證 | T011 | 綠燈任務 |
| `online_moves.column_number` | `data/data-model.dbml` 第 108 行 | 驗證 | T011 | 綠燈任務 |
| `online_messages.message_text` | `data/data-model.dbml` 第 130 行 | 驗證 | T111 | 綠燈任務 |

## 5. 憲法遵循

| 憲法檔 | Rule | 適用產出物 | 結果 | 問題 ID |
| --- | --- | --- | --- | --- |
| `.agents/constitution/shared.md` | Rule 1 | SDD 說明使用臺灣繁體中文 | 通過 | — |
| `.agents/constitution/skills/implement/code.md` | Rule 1 | Java 分層與領域類別 | 不適用 | — |
| `.agents/constitution/skills/implement/code.md` | Rule 2 | Vue Composition API、script setup | 不適用 | — |
| `.agents/constitution/skills/implement/code.md` | Rule 3 | 測試名稱以案例 ID 起頭 | 不適用 | — |
| `.agents/constitution/skills/implement/code.md` | Rule 4 | 程式註解語言 | 不適用 | — |

## 6. 沒有對應需求的任務

- T001、T002、T003、T131、T132。設定、隔離測試環境、跨故事回歸和交接文件，皆由各 Phase 目標定義。

## 7. 統計

| 項目 | 數字 |
| --- | --- |
| 需求總數 | 24 |
| 不計入涵蓋率的 SC | 0 |
| 計入涵蓋率的需求數 | 24 |
| 有任務的需求數 | 24 |
| 涵蓋率 | 24/24，100% |
| 任務總數 | 132 |
| 介面總數 | 12 |
| 沒有 Planner 產出的介面數 | 0 |
| 沒有任務的介面數 | 0 |
| 受約束欄位數 | 8 |
| 沒有 Must Read 引用的受約束欄位數 | 0 |
| 找不到的欄位引用數 | 0 |
| 問題數（依類別） | 0 |
| 問題數（依嚴重度） | CRITICAL 0，HIGH 0，MEDIUM 0，LOW 0 |

## 8. 下一步

- 文件逐項檢查房間版本、手數、席位、UTC 微秒時間、聊天室排序及 API／UI 回饋，並核對環境先於程式功能，資料庫先於 HTTP，雙頁先於前端補測。
- 所有 SC 均可在本機透過公開介面驗證，均計入涵蓋率。
- Step 5a 後暫停。實作接續依第一批任務與進度檔的 review_base。
