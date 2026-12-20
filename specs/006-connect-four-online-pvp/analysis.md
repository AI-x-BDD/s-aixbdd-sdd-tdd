# 一致性分析報告：四子棋線上雙人對戰

> 歷史紀錄。以下任務號與行號對應[原始任務](tasks-original.md)和[舊計畫](../../docs/挑戰4/第三題-計畫對照/舊計畫-HEAD.md)。現行版本請看[正式任務對照](../../docs/挑戰4/第三題-計畫對照/正式任務對照.md)。

- **Spec 目錄**：`specs/006-connect-four-online-pvp`
- **分析日期**：2026-12-13
- **已分析文件**：`spec.md`、`research.md`、`techstack.md`、`plan.md`、`testplan.md`、`tasks.md`、`data/data-model.dbml`、`contracts/openapi.yaml`、`ui/plan.md`、`ui/index.html`。
- **已讀取的憲法檔**：`.agents/constitution/shared.md`、`.agents/constitution/skills/implement/code.md`。
- **說明**：本報告不修改任何上游文件。

## 1. 問題清單

| ID | 類別 | 嚴重度 | 位置 | 摘要 | 建議 | 處理 Skill |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | F 不一致 | HIGH | `testplan.md` → BE-14、BE-15、BE-16；`tasks.md` → T057、T058；`connect-four/backend/src/main/java/tw/connectfour/domain/Game.java` → snapshot() | BE-14 與 BE-15 接上既有 Game 結果後，Game 已先判連四再判滿盤。BE-16 的線上整合案例可能首次執行就通過。 | 到 T057 先實跑。若首次通過，保留案例證據並回到 testplan／tasks，把已具備的行為安排為明確的回歸驗證，避免為取得紅燈改壞 Game。 | testplan、tasks |
| F2 | F 不一致 | MEDIUM | `contracts/openapi.yaml` → MISSING_CREDENTIAL、OPERATION_MISMATCH、SEAT_ALREADY_BOUND；`ui/plan.md` → 5. 驗證與錯誤回饋 | 已記錄：tasks.md 待確認 1。合約有三種身分與操作衝突的拒絕。畫面規劃未定義個別回饋及回退。 | 在 ui/plan.md §5 補房間表單與重連中的提示及可採取的動作。補齊前暫用合約的繁體中文訊息。 | ui-plan |
| F3 | F 不一致 | MEDIUM | `contracts/openapi.yaml` → winnerMemberId、turnNumber；`data/data-model.dbml` → online_games.winner_member_id、online_moves.turn_number | API 以 camelCase 命名勝方及手數，資料模型以 snake_case 命名對應欄位。欄位可一一對應。 | 在 playOnlineMove 的回覆映射註明 winner_member_id 對應 winnerMemberId，棋步 turn_number 對應該棋步的 turnNumber。棋局下一手由 Game 快照取得。 | api-plan |

超過 50 筆的部分：無。

## 2. 需求涵蓋

| 需求編號 | 計入涵蓋率 | 有任務 | 任務 ID | 備註 |
| --- | --- | --- | --- | --- |
| FR-001 | 是 | 是 | T012、T013、T014、T015、T016、T017、T063、T064、T065、T069、T070、T071 | 設計與任務涵蓋 |
| FR-002 | 是 | 是 | T006、T007、T008、T018、T019、T020、T021、T022、T023、T112、T113、T114 | 設計與任務涵蓋 |
| FR-003 | 是 | 是 | T024、T025、T026、T027、T028、T029、T069、T070、T071 | 設計與任務涵蓋 |
| FR-004 | 是 | 是 | T033、T034、T035、T069、T070、T071、T072、T073、T074 | 設計與任務涵蓋 |
| FR-005 | 是 | 是 | T033、T034、T035、T036、T037、T038、T039、T040、T041、T042、T043、T044、T045、T046、T047、T060、T061、T062、T066、T067、T068 | 設計與任務涵蓋 |
| FR-006 | 是 | 是 | T051、T052、T053、T054、T055、T056、T057、T058、T059、T060、T061、T062、T069、T070、T071 | 設計與任務涵蓋 |
| NFR-001 | 是 | 是 | T075 | 設計與任務涵蓋 |
| FR-007 | 是 | 是 | T079、T080、T081、T112、T113、T114 | 設計與任務涵蓋 |
| FR-008 | 是 | 是 | T082、T083、T084、T106、T107、T108、T115、T116、T117 | 設計與任務涵蓋 |
| FR-009 | 是 | 是 | T085、T086、T087、T091、T092、T093、T115、T116、T117 | 設計與任務涵蓋 |
| FR-010 | 是 | 是 | T088、T089、T090、T094、T095、T096、T097、T098、T099、T100、T101、T102、T103、T104、T105、T109、T110、T111、T115、T116、T117 | 設計與任務涵蓋 |
| FR-011 | 是 | 是 | T076、T077、T078、T094、T095、T096、T115、T116、T117 | 設計與任務涵蓋 |
| FR-012 | 是 | 是 | T127、T128、T129 | 設計與任務涵蓋 |
| FR-013 | 是 | 是 | T121、T122、T123、T124、T125、T126、T127、T128、T129 | 設計與任務涵蓋 |
| FR-014 | 是 | 是 | T127、T128、T129 | 設計與任務涵蓋 |
| FR-015 | 是 | 是 | T009、T010、T011、T048、T049、T050、T076、T077、T078、T115、T116、T117、T118、T119、T120、T127、T128、T129 | 設計與任務涵蓋 |
| FR-016 | 是 | 是 | T006、T007、T008、T009、T010、T011、T021、T022、T023、T027、T028、T029、T030、T031、T032、T036、T037、T038、T045、T046、T047、T048、T049、T050、T063、T064、T065、T066、T067、T068、T082、T083、T084、T106、T107、T108、T109、T110、T111、T118、T119、T120、T121、T122、T123 | 設計與任務涵蓋 |
| SC-001 | 是 | 是 | T069、T070、T071 | 設計與任務涵蓋 |
| SC-002 | 是 | 是 | T075 | 設計與任務涵蓋 |
| SC-003 | 是 | 是 | T045、T046、T047 | 設計與任務涵蓋 |
| SC-004 | 是 | 是 | T076、T077、T078、T094、T095、T096、T115、T116、T117 | 設計與任務涵蓋 |
| SC-005 | 是 | 是 | T121、T122、T123、T127、T128、T129 | 設計與任務涵蓋 |

## 3. 介面涵蓋

| 介面 | 端點類型 | Planner 產出 | 任務 | 備註 |
| --- | --- | --- | --- | --- |
| D1 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → Table online_rooms、`data/data-model.dbml` → Table online_room_members、`data/data-model.dbml` → Table online_operation_receipts | 6 | 已有 Planner 產出及任務 |
| D2 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → Table online_games、`data/data-model.dbml` → Table online_moves | 45 | 已有 Planner 產出及任務 |
| D3 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → Table online_room_presence | 9 | 已有 Planner 產出及任務 |
| D4 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → Table online_messages | 3 | 已有 Planner 產出及任務 |
| B1 | 後端（前端 → 後端） | `contracts/openapi.yaml` → createOnlineRoom | 57 | 已有 Planner 產出及任務 |
| B2 | 後端（前端 → 後端） | `contracts/openapi.yaml` → joinOnlineRoom | 93 | 已有 Planner 產出及任務 |
| B3 | 後端（前端 → 後端） | `contracts/openapi.yaml` → syncOnlineRoom | 99 | 已有 Planner 產出及任務 |
| B4 | 後端（前端 → 後端） | `contracts/openapi.yaml` → readyOnlineRoom | 57 | 已有 Planner 產出及任務 |
| B5 | 後端（前端 → 後端） | `contracts/openapi.yaml` → playOnlineMove | 93 | 已有 Planner 產出及任務 |
| B6 | 後端（前端 → 後端） | `contracts/openapi.yaml` → leaveOnlineRoom | 36 | 已有 Planner 產出及任務 |
| B7 | 後端（前端 → 後端） | `contracts/openapi.yaml` → sendOnlineMessage | 6 | 已有 Planner 產出及任務 |
| F1 | 前端（玩家 → 前端） | `ui/plan.md` §1、§3.1；`ui/index.html` | 3 | 已有 Planner 產出及任務 |
| F2 | 前端（玩家 → 前端） | `ui/plan.md` §1、§3.1；`ui/index.html` | 3 | 已有 Planner 產出及任務 |
| F3 | 前端（玩家 → 前端） | `ui/plan.md` §1、§3.1；`ui/index.html` | 7 | 已有 Planner 產出及任務 |
| F4 | 前端（玩家 → 前端） | `ui/plan.md` §1、§3.1；`ui/index.html` | 3 | 已有 Planner 產出及任務 |
| F5 | 前端（玩家 → 前端） | `ui/plan.md` §1、§3.1；`ui/index.html` | 3 | 已有 Planner 產出及任務 |

## 4. 欄位涵蓋

| 欄位 | 資料模型位置 | 規則 | 實作任務 | 備註 |
| --- | --- | --- | --- | --- |
| `online_rooms.status` | `data/data-model.dbml:48` | 轉換 | T007 | 已在綠燈任務引用 |
| `online_room_members.nickname` | `data/data-model.dbml:62` | 驗證 | T007 | 已在綠燈任務引用 |
| `online_room_members.assigned_seat` | `data/data-model.dbml:64` | 跨欄位 | T007 | 已在綠燈任務引用 |
| `online_room_members.active_seat` | `data/data-model.dbml:65` | 跨欄位 | T007 | 已在綠燈任務引用 |
| `online_room_members.ready` | `data/data-model.dbml:66` | 跨欄位 | T007 | 已在綠燈任務引用 |
| `online_room_members.left_at` | `data/data-model.dbml:68` | 跨欄位 | T007 | 已在綠燈任務引用 |
| `online_games.winner_member_id` | `data/data-model.dbml:101` | 跨欄位 | T010、T077 | 已在綠燈任務引用 |
| `online_games.result` | `data/data-model.dbml:102` | 跨欄位 | T010、T077 | 已在綠燈任務引用 |
| `online_games.ended_at` | `data/data-model.dbml:104` | 跨欄位 | T010、T077 | 已在綠燈任務引用 |
| `online_moves.turn_number` | `data/data-model.dbml:111` | 驗證 | T010、T077 | 已在綠燈任務引用 |
| `online_moves.column_number` | `data/data-model.dbml:112` | 驗證 | T010、T077 | 已在綠燈任務引用 |
| `online_messages.body` | `data/data-model.dbml:134` | 驗證 | T119 | 已在綠燈任務引用 |

## 5. 憲法遵循

| 憲法檔 | Rule | 適用產出物 | 結果 | 問題 ID |
| --- | --- | --- | --- | --- |
| `.agents/constitution/shared.md` | Rule 1 | 本次 SDD 文件 | 通過 | — |
| `.agents/constitution/skills/implement/code.md` | Rule 1 | Step 6 程式與測試 | 不適用 | — |
| `.agents/constitution/skills/implement/code.md` | Rule 2 | Step 6 程式與測試 | 不適用 | — |
| `.agents/constitution/skills/implement/code.md` | Rule 3 | Step 6 程式與測試 | 不適用 | — |
| `.agents/constitution/skills/implement/code.md` | Rule 4 | Step 6 程式與測試 | 不適用 | — |

## 6. 沒有對應需求的任務

- T001～T005、T130、T131。分別屬於環境設定、既有回歸、執行指南及整體驗證，已引用技術決策。

## 7. 統計

| 項目 | 數字 |
| --- | --- |
| 需求總數 | 22 |
| 不計入涵蓋率的 SC | 0 |
| 計入涵蓋率的需求數 | 22 |
| 有任務的需求數 | 22 |
| 涵蓋率 | 100% |
| 任務總數 | 131 |
| 介面總數 | 16 |
| 沒有 Planner 產出的介面數 | 0 |
| 沒有任務的介面數 | 0 |
| 受約束欄位數 | 12 |
| 沒有 Must Read 引用的受約束欄位數 | 0 |
| 找不到的欄位引用數 | 0 |
| 問題數（依類別） | F 3；其餘 0 |
| 問題數（依嚴重度） | CRITICAL 0、HIGH 1、MEDIUM 2、LOW 0 |

## 8. 下一步

可進入 `implement` 的 Phase 1 和 Phase 2，先建立線上專用環境。到 T057 時依 F1 檢查是否已有行為證據。開始畫面實作前建議補齊 F2。F3 可在串接出入格式時明確映射。

Step 5 已把 DO-01、DO-02 移到使用斷線規則的真 HTTP 案例之前，並在測試組明列 FE-02 的 Node.js 命令。案例 ID、輸入與驗收結果均維持原稿。重新執行 `check_testplan.py` 得到 `findings=[]`，`check_tasks.py` 得到 `issues=[]`、`warnings=[]`。本步的 100% 為文件到任務的涵蓋率，產品測試需在 Step 6 實作後執行。
