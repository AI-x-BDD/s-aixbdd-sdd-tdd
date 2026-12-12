# 一致性分析報告：四子棋 MVP

- **Spec 目錄**：`specs/005-connect-four`
- **分析日期**：2026-12-13
- **已分析文件**：`spec.md`、`checklists/requirements.md`、`research.md`、`techstack.md`、`plan.md`、`contracts/openapi.yaml`、`ui/plan.md`、`ui/index.html`、`testplan.md`、`tasks.md`。
- **已讀取的憲法檔**：`.agents/constitution/shared.md`、`.agents/constitution/skills/implement/code.md`。
- **說明**：本報告不修改任何上游文件。

## 1. 問題清單

| ID | 類別 | 嚴重度 | 位置 | 摘要 | 建議 | 處理 Skill |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | 不足 | LOW | `research.md` → 對局狀態與生命週期、`testplan.md` → 真實 HTTP、`contracts/openapi.yaml` → GameNotFound | 已定義 30 分鐘的回收期限和查無對局回應。測試計畫只有使用固定時鐘的正常流程。尚未規劃專門驗證期限恰好到達的案例。 | 若要獨立驗證回收邊界，在 testplan.md 的真實 HTTP 環境加入固定時鐘的逾期查詢案例。 | testplan |

超過 50 筆的部分：無。

## 2. 需求涵蓋

| 需求編號 | 計入涵蓋率 | 有任務 | 任務 ID | 備註 |
| --- | --- | --- | --- | --- |
| FR-001 | 是 | 是 | T082～T084、T088～T090 | |
| FR-002 | 是 | 是 | T070～T090 | |
| FR-003 | 是 | 是 | T013～T015、T037～T045、T049～T051、T055～T057 | |
| FR-004 | 是 | 是 | T007～T012、T016～T018、T037～T039、T043～T051、T055～T057、T082～T084、T088～T090 | |
| FR-005 | 是 | 是 | T019～T036、T055～T057 | |
| FR-006 | 是 | 是 | T055～T057、T088～T093 | |
| FR-007 | 是 | 是 | T058～T060 | |
| FR-008 | 是 | 是 | T052～T057、T067～T069、T085～T090、T094～T096 | |
| FR-009 | 是 | 是 | T055～T057、T061～T063、T088～T090 | |
| FR-010 | 是 | 是 | T064～T066 | |
| SC-001 | 是 | 是 | T088～T090、T097 | |
| SC-002 | 是 | 是 | T055～T057、T097 | |
| SC-003 | 是 | 是 | T055～T057、T061～T063、T088～T090、T097 | |

## 3. 介面涵蓋

| 介面 | 端點類型 | Planner 產出 | 任務 | 備註 |
| --- | --- | --- | --- | --- |
| F1 模式選單與開局 | 前端（使用者 → 前端） | `ui/plan.md` → §3.3 A1、A5 | T055～T069、T088～T096 | |
| F2 棋盤、落點預覽及玩家狀態 | 前端（使用者 → 前端） | `ui/plan.md` → §3.3 A2～A3 | T055～T069、T088～T096 | |
| F3 對局結果、重新開始與再玩 | 前端（使用者 → 前端） | `ui/plan.md` → §3.3 A4、§4 | T055～T069、T088～T096 | |
| B1 建立同模式或不同模式的空局 | 後端（前端 → 後端） | `contracts/openapi.yaml` → `createGame` | T007～T054、T070～T087 | |
| B2 查詢目前對局快照 | 後端（前端 → 後端） | `contracts/openapi.yaml` → `getGame` | T007～T054 | |
| B3 落子、機器人回手與結算 | 後端（前端 → 後端） | `contracts/openapi.yaml` → `playMove` | T007～T054、T070～T087 | |

## 4. 欄位涵蓋

| 欄位 | 資料模型位置 | 規則 | 實作任務 | 備註 |
| --- | --- | --- | --- | --- |

| — | — | — | — | 不適用：本功能使用程序記憶體，沒有資料模型欄位。 |

## 5. 憲法遵循

| 憲法檔 | Rule | 適用產出物 | 結果 | 問題 ID |
| --- | --- | --- | --- | --- |
| `shared.md` | Rule 1 SDD 文件使用臺灣繁體中文 | spec、品質清單、research、techstack、plan、OpenAPI、UI、testplan、tasks、analysis | 通過 | — |
| `skills/implement/code.md` | Rule 1 Java 依 Spring Boot 慣例分層 | 程式碼 | 不適用 | — |
| `skills/implement/code.md` | Rule 2 Vue 使用 Composition API 與 script setup | 程式碼 | 不適用 | — |
| `skills/implement/code.md` | Rule 3 測試名稱以案例編號開頭 | 程式碼 | 不適用 | — |
| `skills/implement/code.md` | Rule 4 程式碼註解使用繁體中文 | 程式碼 | 不適用 | — |

## 6. 沒有對應需求的任務

- T001（Phase 1）：後端初始化。
- T002（Phase 1）：前端初始化。
- T003（Phase 1）：排除建置與測試產物。
- T004（Phase 1）：直接 HTTP 環境煙霧測試。
- T005（Phase 1）：Chromium 經 Vite proxy 煙霧測試。
- T006（Phase 2）：測試環境隔離與覆蓋率驗證。

## 7. 統計

| 項目 | 數字 |
| --- | --- |
| 需求總數 | 13 |
| 不計入涵蓋率的 SC | 0 |
| 計入涵蓋率的需求數 | 13 |
| 有任務的需求數 | 13 |
| 涵蓋率 | 100% |
| 任務總數 | 97 |
| 介面總數 | 6 |
| 沒有 Planner 產出的介面數 | 0 |
| 沒有任務的介面數 | 0 |
| 受約束欄位數 | 0 |
| 沒有 Must Read 引用的受約束欄位數 | 0 |
| 找不到的欄位引用數 | 0 |
| 問題數（依類別） | A 0、B 0、C 1、D 0、E 0、F 0 |
| 問題數（依嚴重度） | 最高級 0、HIGH 0、MEDIUM 0、LOW 1 |

## 8. 下一步

本次核對模式、棋盤維度、座標方向、固定先手、落子序列、和局及勝負優先、重開與頁面狀態。合約的五種拒絕條件在 UI 規劃 §5 都有對應，新局與逾期處理一致。Journey 與 Slice 的循環相鄰，依 US2 → US1 排列。測試覆蓋率需等程式完成後實測。

分析期間已依原產出 Skill 對齊兩處：補上 Setup 煙霧測試使用的案例編號，對齊技術研究與合約的閒置起算及查詢行為。未更動 30 個產品案例或 97 個任務的編號。

- 可進入 Step 6 的 Phase 1 Setup。
- C1 可在補強後端覆蓋率時處理。現有四子棋規則與兩條 Journey 的任務已可執行。
