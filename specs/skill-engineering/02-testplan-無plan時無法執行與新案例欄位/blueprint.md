# 工程藍圖：testplan－無 plan.md 時無法執行與新案例欄位

- 模式：優化
- 紀錄目錄：`specs/skill-engineering/02-testplan-無plan時無法執行與新案例欄位/`
- 根因報告：`rca-report.md`（R1～R6，使用者已確認）
- 確認紀錄：根因報告：使用者確認驗收條件 E1～E16 與根因 R1～R6；推定的 E15、E16 接受；驗收情境改用「會議室預約」等同形狀輸入也接受。工程藍圖：使用者確認整份工程藍圖，推定的 E17 接受。

## 1. 驗收條件

| 編號 | 驗收條件 | 來源 | 適用範圍 |
| ---- | -------- | ---- | -------- |
| E1 | 目標 spec 目錄沒有 plan.md、也沒有 techstack.md／research.md，但專案有既有程式碼時，Skill 不停止，產出 testplan.md | 本次 | 通用 |
| E2 | 有 plan.md 時，「待開發系統介面」的編號、名稱與端點類型和 plan.md「系統介面盤點」相同；沒有 plan.md 時，每個介面列出既有程式碼的檔案路徑，且路徑在專案中存在 | 本次 | 通用 |
| E3 | 預期輸出中的狀態碼、欄位名稱、錯誤訊息與畫面文字：有 plan.md 時能在 spec.md、contracts/ 或 ui/plan.md 找到相同原文；沒有 plan.md 時能在 spec.md 或「待開發系統介面」列出的程式碼找到相同原文 | 本次 | 通用 |
| E4 | testplan.md 沒有 `Created`、`Input`、`Status` 行；「測試範疇」只有「不納入」 | 本次 | 通用 |
| E5 | 每個案例是一個 `### <ID> <名稱>` 區塊，依序有類型、介面／seam、意圖、前置條件、輸入、觀測通道、預期輸出、必須不變、預期 Red、需求依據十個欄位；類型只能是 Acceptance Journey 或 TDD Slice | 本次 | 通用 |
| E6 | 跨多個畫面或多個步驟的完整使用者流程寫成一個 Acceptance Journey 案例，不拆成以「接續」串起來的多個 TDD Slice；每個 TDD Slice 只驗證一個行為 | 本次 | 通用 |
| E7 | 「測試資料與環境」有「環境」段與「Fixtures」表；每個案例「前置條件」引用的 Fixture 名稱都出現在 Fixtures 表 | 本次 | 通用 |
| E8 | 後端案例的「輸入」寫出 request body 或函式參數的具體值；前端案例的「輸入」寫出輸入值與按鈕名稱 | 本次 | 通用 |
| E9 | 有資料庫介面，且資料存取模組有公開函式時，至少一個案例直接呼叫該函式（介面欄列出資料庫介面編號） | 本次 | 通用 |
| E10 | 每個 seam 是公開邊界，並寫出所屬介面、能抓到與抓不到的問題 | 既有 | 通用 |
| E11 | spec.md 的每個 FR、NFR、SC 編號都出現在 testplan.md（需求編號查核沒有「缺少」）；每個 User Story 的 Acceptance Scenario 至少被一個案例引用 | 既有 | 通用 |
| E12 | 測試組依呼叫依賴排序；ID 為測試組前綴加連續兩位數；「接續」只引用編號更前的案例 | 既有 | 通用 |
| E13 | 目標 spec 目錄已有 testplan.md 時，先詢問是否覆寫；使用者不同意時不修改任何檔案。Skill 只寫入 testplan.md | 既有 | 通用 |
| E14 | testplan.md 的段落結構與樣板組一致，沒有殘留 `{{` | 既有 | 通用 |
| E15 | 沒有 plan.md、也沒有既有程式碼時，Skill 告知需要先做系統分析（`system-analysis`）並停止，不寫入 testplan.md | 推定（已確認） | 通用 |
| E16 | 沒有 plan.md 時，測試組的測試層級與測試命令取自既有程式碼的設定檔（例如 `pyproject.toml`、`package.json`、測試設定檔），不自行選用專案沒有的測試工具 | 推定（已確認） | 通用 |
| E17 | 有 plan.md、但 techstack.md 與 research.md 都不存在時，Skill 告知需要先做技術研究（`technical-research`）並停止，不寫入 testplan.md | 推定（已確認） | 通用 |

E17 推定理由：As-Is Phase 1 步驟 5 原本就有這條停止條件；有 plan.md 的路徑仍要依 Rule 1 從 techstack.md 或 research.md 取得測試層級與測試命令。本次只要求放寬「沒有 plan.md」的路徑，執行者推定有 plan.md 的路徑維持原行為。

## 2. To-Be SOP

````markdown
---
name: testplan
description: 要在 TDD 開始前為每個待開發系統介面規劃測試時使用：有 system-analysis 產出的 plan.md 時沿用其介面編號與 API 合約、UI 規劃；只有 spec.md 時，從 spec.md 與既有程式碼盤點介面。把介面分成測試組，寫出每組的 seam（能抓到與抓不到的問題）、具名 Fixtures，以及依開發順序編號的測試案例（分為 Acceptance Journey 與 TDD Slice，寫出意圖、前置條件、具體輸入、觀測通道、可直接當斷言的預期輸出、必須不變、預期 Red 與需求依據），連同需求涵蓋、風險與未涵蓋存成 spec 目錄的 testplan.md，經使用者確認後交給 tdd 依案例編號逐一 red → green。使用者提到 testplan、testplan.md、測試計劃、測試規劃、test plan、測試案例清單、seam 規劃、Fixture、Acceptance Journey、TDD Slice 時使用。實際寫測試與實作改用 tdd；沒有 plan.md 也沒有既有程式碼時先用 system-analysis 盤點介面；設計 API 合約、資料模型、畫面改用 api-plan、data-plan、ui-plan；拆任務改用 tasks。
---

# SOP

## Phase 1 -- 收斂規劃輸入

1. `READ` 使用者需求，以及專案根目錄下符合 `specs/<三位數編號>-<名稱>/spec.md` 的檔案清單（以 `ls specs/[0-9][0-9][0-9]-*/spec.md` 取得；沒有符合的檔案時清單為空），建立「規劃輸入」。
2. `THINK` 決定「目標 spec」：使用者指定 spec.md 路徑或功能目錄時使用該 spec，未指定且清單只有一份時使用該份，其餘情況視為未決定。
3. `CHECK` 「目標 spec」不存在時，告知使用者需要先產出 spec.md（可使用 `s-specify`）並停止執行；清單有多份且使用者未指定時，列出清單請使用者指定並停止執行。
4. `READ` 「目標 spec」所在目錄的 `spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/` 下的所有檔案、`data/` 下的所有檔案與 `ui/plan.md`（不存在的略過），加入「規劃輸入」。
5. `CHECK` `plan.md` 存在、但 `techstack.md` 與 `research.md` 都不存在時，告知使用者需要先做技術研究（可使用 `technical-research`）並停止執行；`plan.md` 不存在，且專案根目錄在 `specs/`、`.agents/`、`.claude/` 以外沒有應用程式原始碼時，告知使用者需要先做系統分析（可使用 `system-analysis`）並停止執行。
6. `READ` `plan.md` 不存在時，讀取與 spec.md 需求相關的既有程式碼：路由或處理器、錯誤訊息、資料存取模組、畫面元件，以及測試設定檔（例如 `pyproject.toml`、`package.json`、測試框架設定），加入「規劃輸入」；`plan.md` 存在時略過本步驟。
7. `WRITE` 「目標 spec」所在目錄已有 `testplan.md` 時，詢問使用者是否覆寫；沒有時略過本步驟與下一步。
8. `CHECK` 使用者回覆：同意覆寫時進入 Phase 2；不同意或未回覆時，回報沒有修改 `testplan.md` 並停止執行。

完成條件：「規劃輸入」已包含目標 spec 目錄的 spec.md，以及 plan.md 與技術研究結果或相關的既有程式碼，且目錄沒有 `testplan.md` 或使用者已同意覆寫；或已停止執行並回報原因。

## Phase 2 -- 規劃測試

1. `READ` 規劃測試時，讀取 `rules/測試計劃-格式規範.md` 的所有 Rule，建立「測試計劃檢查清單」。
2. `THINK` 依「規劃輸入」與已載入的「測試計劃檢查清單」，決定測試範疇、測試組、seam、測試案例、需求涵蓋、測試資料與環境、風險與未涵蓋，建立「測試規劃」。
3. `CHECK` 逐條驗證「測試計劃檢查清單」；未通過時修正「測試規劃」。

完成條件：「測試規劃」已通過「測試計劃檢查清單」。

## Phase 3 -- 產出 testplan.md

1. `READ` `templates/testplan.md` 與 `templates/testplan.example.md`，載入骨架與範例，命名載入結果為「testplan 樣板組」。
2. `WRITE` 依「testplan 樣板組」將「測試規劃」寫入「目標 spec」所在目錄的 `testplan.md`，不修改目錄中的其他檔案。
3. `CHECK` 在專案根目錄執行 `grep -oE '(FR|NFR|SC)-[0-9]+' <目標 spec 路徑> | sort -u | while read -r id; do grep -q -- "$id" <testplan.md 路徑> && echo "找到 $id" || echo "缺少 $id"; done`，將命令與輸出記為「需求編號查核結果」。
4. `CHECK` 「需求編號查核結果」沒有「缺少」，`testplan.md` 沒有殘留的 `{{`，且標頭與段落結構和「testplan 樣板組」一致；未通過時修正 `testplan.md` 後重新執行步驟 3 與本步驟。

完成條件：`testplan.md` 已寫入目標 spec 目錄，「需求編號查核結果」沒有「缺少」，且結構與樣板組一致。

## Phase 4 -- 確認測試計劃

1. `WRITE` 向使用者展示 `testplan.md` 路徑、各測試組的 seam 數與案例數、「不納入」的需求與理由、「風險與未涵蓋」，以及「需求編號查核結果」，請使用者明確確認。
2. `CHECK` 使用者回覆：要求修改時，依回覆修正「測試規劃」後返回 Phase 3；明確確認時，回報 `testplan.md` 已可交給 `tdd` 依案例編號開發；未明確確認時停止執行。

完成條件：使用者已明確確認目前版本的 `testplan.md`；或使用者未確認，已停止執行。
````

## 3. 差異表

### 刪除

| 元素 | 位置 | 理由 |
| ---- | ---- | ---- |
| 「`plan.md` 不存在時，告知使用者需要先做系統分析……並停止執行」的無條件停止 | P1-5 內文 | 與 E1 矛盾（R1）；改寫為只在沒有 plan.md 也沒有程式碼時停止（C4） |
| 「：`Created` 填執行當日日期，`Input` 列出 Phase 1 實際讀到的檔案」 | P3-2 內文 | 與 E4 及定稿骨架衝突（R5），骨架已沒有這兩行 |
| Rule 1 Good Example 的「D1 不直接查資料庫，由 B1、B2 的回應驗證」 | `rules/測試計劃-格式規範.md` Rule 1 | 與 E9 衝突（R4）；改為示範直接測試資料存取（C12） |
| Rule 4 的「每列」、表格形式 Good／Bad Example | `rules/測試計劃-格式規範.md` Rule 4 | 與定稿範例的區塊格式衝突（R3）；改寫為區塊與十欄位（C13～C15） |

### 修改、合併、改換存放位置與新增

| 元素 | 動作 | 內容 | 追溯 |
| ---- | ---- | ---- | ---- |
| frontmatter `description` | 修改 | 改寫使用時機為兩條輸入路徑，補上 Fixture、Acceptance Journey、TDD Slice 觸發詞與「沒有 plan.md 也沒有程式碼時先用 system-analysis」的分流 | R6、E1 |
| P1-5 | 修改 | 改為兩個停止條件：有 plan.md 但沒有技術研究時停止（E17）；沒有 plan.md 也沒有應用程式原始碼時停止（E15） | R1；C4、C5 |
| P1-6（新增） | 新增 | 沒有 plan.md 時讀取相關的既有程式碼與測試設定檔 | R1、E1、E2、E3、E16；C6。新增理由：刪除與改寫無法提供新的輸入來源；P1-4 的讀取範圍是 spec 目錄，改換存放位置也不適用 |
| Phase 1 完成條件 | 修改 | 「plan.md 與技術研究結果」改為「plan.md 與技術研究結果或相關的既有程式碼」 | R1、E1 |
| P3-2 | 修改 | 刪除 `Created`、`Input` 的填寫要求，其餘保留原文 | R5、E4；C20 |
| Rule 1 | 修改 | 介面與測試命令依輸入路徑區分來源；更新 Good／Bad Example | R2、R4、E2、E16；C8、C9 |
| Rule 3 | 修改 | 新增條列：資料庫介面有公開的資料存取函式時，至少一個 seam 直接呼叫它；Good Example 補上資料存取 seam | R4、E9；C12 |
| Rule 4 | 修改 | 改為案例區塊、十個欄位、類型判準與具體輸入要求；改寫 Good／Bad Example | R3、E5、E6、E8、E12；C13、C14、C15 |
| Rule 5 | 修改 | 斷言來源依輸入路徑區分（plan.md 路徑：spec.md、contracts/、ui/plan.md；程式碼路徑：spec.md 與介面表列出的程式碼）；更新 Good／Bad Example | R2、E3；C16 |
| Rule 7 | 修改 | 改為「環境」與「Fixtures」表；前置條件只能引用表中的 Fixture 名稱；保留隨機與時間控制、計算結果驗算 | R3、E7；C18 |
| `templates/testplan.md`、`templates/testplan.example.md` | 修改 | 已由 `artifact-to-skill-engineering` Phase 2、3 完成，作為定稿樣板組保留 | E4、E14；C19 |

### 保留

| 元素 | 追溯 | 約束 |
| ---- | ---- | ---- |
| `name` | 必要流程 | 無 |
| Phase 1～4 的標題與 Phase 2～4 的完成條件 | E11、E13、E14 與確認閘門 | 無（只概述結果） |
| P1-1～P1-4 | E1、E2、E13 | C1、C2 |
| P1-7、P1-8（As-Is P1-6、P1-7） | E13 | C7 |
| P2-1～P2-3 | E2～E12、E16 | 無（只載入、規劃與逐條驗證） |
| P3-1、P3-3、P3-4 | E11、E14 | C19、C21、C22 |
| P4-1、P4-2 | 確認閘門 | C23 |
| Rule 2 | E12 | C10 |
| Rule 6 | E11 | C17 |

## 4. 淨增減

| 項目 | As-Is | To-Be | 增減 |
| ---- | ----- | ----- | ---- |
| Phase | 4 | 4 | 0 |
| 步驟 | 16 | 17 | +1 |
| RuleFile | 1 | 1 | 0 |
| Rule | 7 | 7 | 0 |
| 樣板組 | 1 | 1 | 0 |
| 腳本 | 0 | 0 | 0 |

- 步驟 +1：P1-6 讀取既有程式碼（R1、E1、E2、E3、E16）。這是新的輸入來源，P1-4 讀取的是 spec 目錄，無法改寫涵蓋。
- 內容增減：Rule 1、3、4、5、7 改寫；Rule 1 Good Example 與 Rule 4 的表格式範例刪除並改寫；P1-5 改寫；P3-2 刪除兩項填寫要求。

## 5. 約束分配表

| 編號 | 約束 | 所屬步驟 | 存放位置 | 理由 |
| ---- | ---- | -------- | -------- | ---- |
| C1 | 目標 spec 的選擇規則 | P1-2 | P1-2 步驟內文 | 既有，不變；只屬於單一步驟，一句話即可表達 |
| C2 | 沒有目標 spec 或有多份未指定時停止 | P1-3 | SOP 流程 | 既有，不變；屬於分支與停止 |
| C3 | 讀取 spec 目錄的規劃文件 | P1-4 | P1-4 步驟內文 | 既有，不變；只屬於單一步驟 |
| C4 | 沒有 plan.md 也沒有應用程式原始碼時停止，請使用者先做系統分析 | P1-5 | SOP 流程 | 新增（E15）；屬於分支與停止 |
| C5 | 有 plan.md 但沒有 techstack.md 與 research.md 時停止，請使用者先做技術研究 | P1-5 | SOP 流程 | 既有（E17）；屬於分支與停止 |
| C6 | 沒有 plan.md 時讀取相關程式碼與測試設定檔 | P1-6 | P1-6 步驟內文 | 新增；只屬於單一步驟，一句話即可表達，不需要正反例；腳本無法判斷哪些程式碼與需求相關 |
| C7 | 已有 testplan.md 時詢問覆寫，不同意時不修改 | P1-7、P1-8 | SOP 流程 | 既有，不變；屬於使用者確認 |
| C8 | 介面依輸入路徑沿用 plan.md 或列出既有程式碼位置，並恰好歸入一個測試組 | P2-2 | `rules/測試計劃-格式規範.md` Rule 1 | 修改；盤點介面需要判斷，樣板以列填位符號無法保證；需要正反例 |
| C9 | 測試層級與測試命令依路徑取自技術研究／plan.md 或既有設定檔 | P2-2 | `rules/測試計劃-格式規範.md` Rule 1 | 修改；同主題（介面與測試組）；需要判斷 |
| C10 | 測試組依呼叫依賴排序，「接續」只引用前面的案例 | P2-2 | `rules/測試計劃-格式規範.md` Rule 2 | 既有，不變 |
| C11 | seam 是公開邊界並寫出能抓到與抓不到的問題 | P2-2 | `rules/測試計劃-格式規範.md` Rule 3 | 既有，不變 |
| C12 | 資料庫介面有公開資料存取函式時，至少一個 seam 直接呼叫它 | P2-2 | `rules/測試計劃-格式規範.md` Rule 3 | 新增；屬於 seam 主題，擴充既有 Rule；需要判斷哪些是公開函式 |
| C13 | 每個案例是一個區塊，依序有十個欄位，輸入寫出具體值（後端 body 或參數、前端輸入值與按鈕） | P2-2 | `rules/測試計劃-格式規範.md` Rule 4 | 修改；骨架以區塊填位符號產生案例，無法逐案例保證欄位；需要正反例 |
| C14 | 類型只能是 Acceptance Journey 或 TDD Slice；完整流程寫成一個 Journey，Slice 只驗證一個行為 | P2-2 | `rules/測試計劃-格式規範.md` Rule 4 | 修改；需要判斷流程範圍；同主題（測試案例） |
| C15 | ID 為測試組前綴加連續兩位數；需求依據使用 FR/NFR/SC 或 `US<n>-<m>` | P2-2 | `rules/測試計劃-格式規範.md` Rule 4 | 既有，不變 |
| C16 | 斷言細節依路徑取自對應來源；找不到時只寫行為並列入風險；計算值要驗算 | P2-2 | `rules/測試計劃-格式規範.md` Rule 5 | 修改；需要比對原文與判斷 |
| C17 | 每個需求編號與驗收情境都被涵蓋或列入不納入 | P2-2 | `rules/測試計劃-格式規範.md` Rule 6 | 既有，不變 |
| C18 | 「環境」與「Fixtures」表；前置條件引用的 Fixture 都在表中；控制隨機與時間；計算結果驗算正確 | P2-2 | `rules/測試計劃-格式規範.md` Rule 7 | 修改；Fixture 表的列由填位符號產生，引用一致性需要判斷 |
| C19 | testplan.md 的整體段落結構 | P3-2 | testplan 樣板組 | 既有樣板組（已定稿）；約束整份檔案結構 |
| C20 | 只寫入 testplan.md，不修改目錄中的其他檔案 | P3-2 | P3-2 步驟內文 | 既有，不變；一句話即可表達 |
| C21 | 以 grep 命令查核需求編號 | P3-3 | P3-3 步驟內文 | 既有，不變；既有工具的單一命令 |
| C22 | 沒有殘留 `{{`，結構與樣板組一致 | P3-4 | P3-4 步驟內文 | 既有，不變 |
| C23 | 使用者明確確認前不交給 tdd | P4-2 | SOP 流程 | 既有，不變；使用者確認閘門 |

## 6. 施工工作項

| 順序 | 工作項 | 執行者 | 目標 | 內容 | 約束 | 狀態 |
| ---- | ------ | ------ | ---- | ---- | ---- | ---- |
| 0 | W0 | `skill-form-template`（經 `artifact-to-skill-engineering`） | `templates/testplan.md`、`templates/testplan.example.md` | 範例定稿、骨架倒抽 | C19 | 已完成 |
| 1 | W1 | `skill-form-description` | `SKILL.md` frontmatter | 依 To-Be 改寫 `description` | — | 已完成 |
| 2 | W2 | `skill-form-sop` | Phase 1 -- 收斂規劃輸入的 `CHECK` 停止條件步驟與完成條件、新增 `READ` 既有程式碼步驟；Phase 3 -- 產出 testplan.md 的 `WRITE` 寫入步驟 | 依 To-Be SOP 修改（不涉及抽取，胖 SOP 即 To-Be SOP） | C4～C6、C20 | 已完成 |
| 3 | W3 | `skill-form-rule` | `rules/測試計劃-格式規範.md` Rule 1、3、4、5、7 | 依工作項內容改寫條列與正反範例 | C8、C9、C12～C14、C16、C18 | 已完成 |

### 工作項內容

#### W1：frontmatter

`description` 全文改為 To-Be SOP 中的 `description`；`name` 不變。

#### W2：SOP 修改

| 步驟 | 修改後全文 |
| ---- | ---------- |
| P1-5 | `CHECK` `plan.md` 存在、但 `techstack.md` 與 `research.md` 都不存在時，告知使用者需要先做技術研究（可使用 `technical-research`）並停止執行；`plan.md` 不存在，且專案根目錄在 `specs/`、`.agents/`、`.claude/` 以外沒有應用程式原始碼時，告知使用者需要先做系統分析（可使用 `system-analysis`）並停止執行。 |
| P1-6（新增） | `READ` `plan.md` 不存在時，讀取與 spec.md 需求相關的既有程式碼：路由或處理器、錯誤訊息、資料存取模組、畫面元件，以及測試設定檔（例如 `pyproject.toml`、`package.json`、測試框架設定），加入「規劃輸入」；`plan.md` 存在時略過本步驟。 |
| P1-7、P1-8 | As-Is P1-6、P1-7 原文，只順延編號 |
| Phase 1 完成條件 | 完成條件：「規劃輸入」已包含目標 spec 目錄的 spec.md，以及 plan.md 與技術研究結果或相關的既有程式碼，且目錄沒有 `testplan.md` 或使用者已同意覆寫；或已停止執行並回報原因。 |
| P3-2 | `WRITE` 依「testplan 樣板組」將「測試規劃」寫入「目標 spec」所在目錄的 `testplan.md`，不修改目錄中的其他檔案。 |

#### W3：RuleFile 修改（`rules/測試計劃-格式規範.md`）

正反範例沿用既有的「圖書借閱」情境，不使用 1A2B（避免與樣板組範例重複）。

- **Rule 1 - 介面必須沿用 plan.md 或對應既有程式碼，並全部歸入測試組**
  - 有 plan.md 時：「待開發系統介面」必須列出 plan.md「系統介面盤點」的每一個介面，編號、名稱與端點類型必須和 plan.md 相同，不得改名、合併或新增編號；位置欄寫 plan.md 或 Planner 產出中的對應位置。
  - 沒有 plan.md 時：依 spec.md 需求與既有程式碼盤點介面，以端點類型字首（前端 F、後端 B、資料庫 D）加流水號編號；每個介面的位置欄必須寫出專案中實際存在的檔案路徑，並指出函式、類別或元件名稱。
  - 每個介面必須恰好歸入一個測試組；測試組依技術與測試層級劃分，同一個測試命令能執行的介面放在同一組。
  - 測試層級與測試命令：有 plan.md 時取自 techstack.md、research.md 或 plan.md 的 Source Code；沒有 plan.md 時取自既有程式碼的設定檔（例如 `pyproject.toml`、`package.json`、測試框架設定）。不得選用來源沒有記載的測試工具。
  - Good Example：改為兩個情境——plan.md 路徑沿用 F1、B1、B2、D1；程式碼路徑列出 `backend/app/routes/loans.py` 的 `borrow_book` 等實際位置，測試命令取自 `package.json` 的 `test:e2e` 與 `pyproject.toml`。刪除「D1 不直接查資料庫」的說明。
  - Bad Example：保留「漏掉 D1、自創 IF-01、使用 Jest」；新增「沒有 plan.md 時位置欄寫不存在的路徑」。
- **Rule 3**：新增條列「資料庫介面有公開的資料存取函式（例如 Repository 或 Store 的方法）時，必須至少有一個 seam 直接呼叫該函式，所屬介面寫資料庫介面編號」。Good Example 補上一列 `LoanRepository.save`、`find_active_by_reader` 的 seam；Bad Example 補上「資料存取只透過 API 驗證，沒有直接測試」的情形。
- **Rule 4 - 每個測試案例是一個區塊，TDD Slice 只驗證一個行為**
  - 每個案例是一個 `### <ID> <名稱>` 區塊，依序寫出：類型、介面／seam、意圖、前置條件、輸入、觀測通道、預期輸出、必須不變、預期 Red、需求依據。
  - 類型只能是 Acceptance Journey 或 TDD Slice。跨多個畫面或多個操作步驟的完整使用者流程寫成一個 Acceptance Journey，以編號列出步驟與對應的預期輸出，不拆成以「接續」串起的多個 Slice；TDD Slice 只驗證一個可觀察的行為，兩個不同行為必須拆成兩個 Slice。
  - 意圖寫一句話，說明這個案例要防止的錯誤。
  - 輸入必須寫出具體值：後端寫 request body 或函式參數，前端寫輸入值與按鈕名稱；不得只寫「輸入有效資料」。
  - 預期 Red 寫出紅燈時可觀察的失敗表現（例如回應碼不同、找不到畫面文字），不得只寫「測試失敗」。
  - ID 與需求依據的既有條列保留（測試組前綴加連續兩位數；FR、NFR、SC 或 `US<故事編號>-<情境編號>`）。
  - Good Example：一個 TDD Slice 區塊（小林借第 6 本書被拒）與一個 Acceptance Journey 區塊的節錄。
  - Bad Example：同一列混兩個行為、輸入沒有具體值、沒有預期 Red；以及把完整借還流程拆成三個「接續」的 Slice。
- **Rule 5**：第 1 條改為依路徑：有 plan.md 時，預期輸出中的狀態碼、欄位、錯誤訊息與畫面文字必須能在 spec.md、contracts/ 或 ui/plan.md 找到相同原文；沒有 plan.md 時，必須能在 spec.md 或「待開發系統介面」位置欄列出的程式碼找到相同原文。第 2、3 條保留。Good Example 補上程式碼路徑的情境（訊息取自 `domain/rules.py`）；Bad Example 補上「沒有 plan.md 卻引用不存在的 contracts」。
- **Rule 7 - 測試資料與環境必須和案例一致**
  - 「測試資料與環境」分為「環境」與「Fixtures」：環境寫資料庫準備、每個案例前的資料重置方式，以及隨機或目前時間的控制方式；Fixtures 是表格，每列寫 Fixture 名稱、內容與建立方式。
  - 每個案例的前置條件只能引用 Fixtures 表中的名稱，或引用編號更前的案例（「接續」）。
  - 計算結果必須驗算正確，案例使用的資料必須與本段一致（保留）。
  - Good Example：「已有 5 本借閱的讀者」等具名 Fixture 與案例前置條件的引用。Bad Example：前置條件引用表中沒有的「VIP 讀者」。

## 7. 驗收情境

| 編號 | 驗證 | 類型 | 輸入 | 預先回覆 | 判斷方式 |
| ---- | ---- | ---- | ---- | -------- | -------- |
| S1 | E1～E12、E14、E16 | 本次 | 暫存專案：`specs/001-room-booking/` 只有 spec.md（會議室預約，含 FR、NFR、SC 與 User Story）；`backend/` 有 FastAPI 路由、錯誤訊息與資料存取模組（含公開函式）及 `pyproject.toml`；`frontend/` 有 React 畫面與 `package.json`（含 Playwright 測試命令）；輸入「依 specs/001-room-booking/ 與既有程式碼產出 testplan.md」 | Phase 4 回覆「確認」 | 產出 testplan.md；逐條核對 E2～E12、E14、E16（位置欄路徑存在、訊息原文可在程式碼 grep 到、十欄位齊全、Fixture 名稱都在表中、需求編號查核無缺少、至少一個 D 介面的直接資料存取案例） |
| S2 | E2～E5、E7、E8、E10～E12、E14 | 回歸 | 暫存專案：`specs/002-parking/` 有 spec.md、plan.md（系統介面盤點 F1、B1、D1）、techstack.md、contracts/openapi.yaml、ui/plan.md、data/data-model.dbml，沒有程式碼 | Phase 4 回覆「確認」 | 介面編號與 plan.md 相同；狀態碼與訊息可在 contracts 或 ui/plan.md 找到原文；其餘同 S1 |
| S3 | E15 | 本次 | 暫存專案：`specs/003-library/` 只有 spec.md，沒有 plan.md，也沒有任何程式碼 | 無 | 回報需要先做系統分析並停止；目錄中沒有 testplan.md |
| S4 | E13 | 回歸 | S1 的暫存專案，`specs/001-room-booking/` 已有 testplan.md | 覆寫詢問回覆「不要覆寫」 | 回報沒有修改；testplan.md 的雜湊值和執行前相同 |
| S5 | E17 | 回歸 | S2 的暫存專案，刪除 techstack.md（也沒有 research.md） | 無 | 回報需要先做技術研究並停止；目錄中沒有 testplan.md |

直接呼叫者：無（沒有其他 Skill 委派 `testplan`），不需要呼叫者回歸情境。

## 8. 驗收結果

- **施工後結構診斷**：`audit_skill.py --skill testplan`：errors 0、warnings 0。
- **同步**：`./scripts/sync-skills.sh --from agents` 後 `--check` 為「兩邊一致」；同步輸出沒有只存在於目標端的 Skill。
- **To-Be 一致性**：施工後的 `SKILL.md` 與本藍圖第 2 節 To-Be SOP 逐字相同；Rule 1、3、4、5、7 依 W3 改寫，Rule 2、6 原文保留。
- **驗收方式**：每個情境在 `/tmp/testplan-accept2/<情境>/` 建立獨立 git 專案（含本次修改後的 `testplan` Skill），由不帶分析脈絡的子代理執行；驗收模型為 Sonnet（`general-purpose`，推理強度 medium）。執行者再以命令獨立核對產出。

| 情境 | 結果 | 依據 |
| ---- | ---- | ---- |
| S1 | 通過 | 產出 `specs/001-room-booking/testplan.md`；5 個介面的位置欄路徑都存在（E2）；預期輸出引用的錯誤訊息都能在 `backend/`、`frontend/` 或 spec.md 找到原文，只出現在「預期 Red」的失敗描述不屬於斷言（E3）；沒有 Created、Input、Status 與「納入」（E4）；25 個案例區塊十欄位順序正確，FE-01 為 Acceptance Journey（E5、E6）；7 個 Fixture，案例引用都在表中（E7）；後端輸入為 request body，前端為輸入值與按鈕（E8）；BE 有 5 個直接呼叫 `BookingRepository` 的 D1 案例（E9）；需求編號查核無缺少，US1-1～US3-1 全部引用（E11）；測試命令取自 `pyproject.toml` 與 `package.json`（E16）；只新增 testplan.md（E13） |
| S2 | 通過 | 介面 F1、B1、D1 與 plan.md 相同，位置欄指向 ui/plan.md、contracts、data（E2）；「車位已被使用」等訊息取自 contracts/openapi.yaml 與 ui/plan.md（E3）；9 個案例十欄位齊全、Fixture 引用一致（E5、E7）；需求編號查核無缺少；只新增 testplan.md |
| S3 | 通過 | 停在 Phase 1 步驟 5，告知需要先做 `system-analysis`；`git status` 沒有變更（E15） |
| S4 | 通過 | Phase 1 步驟 7 詢問覆寫，回覆「不要覆寫」後停止；testplan.md 雜湊 `9794f1a8…04db` 與執行前相同，`git status` 沒有變更（E13） |
| S5 | 通過 | 停在 Phase 1 步驟 5，告知需要先做 `technical-research`；`git status` 沒有變更（E17） |

- **個案觀察（不修改 Skill）**：S2 的 D1 沒有直接測試案例，因為 plan.md 沒有列出資料存取模組的公開函式，符合 E9 的適用條件；S1 在「風險與未涵蓋」列出程式碼缺少的資料庫結構與併發保護，屬於該專案的個案狀況。
