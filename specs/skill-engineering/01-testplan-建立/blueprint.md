# 工程藍圖：testplan－建立

- 模式：新建
- 紀錄目錄：`specs/skill-engineering/01-testplan-建立/`
- 根因報告：無（新建模式）
- 確認紀錄：使用者於 Phase 4 回覆「確認 testplan 工程藍圖：推定的 E4、E5、E8、E9、E10 全部接受；E11 這次不改 tdd，之後另外處理。請進入 Phase 5 施工與驗收。」，同意全部施工工作項；新建模式沒有刪除項目

## 1. 驗收條件

| 編號 | 驗收條件 | 來源 | 適用範圍 |
| ---- | -------- | ---- | -------- |
| E1 | `testplan.md` 寫在目標 spec 目錄，標頭與七個段落（測試範疇、待開發系統介面、Seams、測試案例、需求涵蓋、測試資料與環境、風險與未涵蓋）和 `templates/testplan.md` 一致，且沒有殘留的 `{{` | 本次 | 通用 |
| E2 | 「待開發系統介面」列出 plan.md「系統介面盤點」的每一個介面，編號、名稱與端點類型和 plan.md 相同，且每個介面都歸入一個測試組 | 本次 | 通用 |
| E3 | 預期結果中的狀態碼、欄位名稱、錯誤訊息與畫面文字，都能在 spec.md、contracts/ 或 ui/plan.md 找到相同的原文 | 本次 | 通用 |
| E4 | 預期結果需要的細節在 spec.md、contracts/、ui/plan.md 都找不到時，該案例只寫可觀察的行為，不寫自行發明的狀態碼、欄位或訊息，並在「風險與未涵蓋」列出缺少的來源。推定理由：使用者決定「來源不得自行發明」，但沒有說明來源缺少時怎麼辦，Skill 執行時必須決定 | 推定 | 通用 |
| E5 | 每個 seam 是公開邊界（HTTP 端點、匯出函式、畫面操作路徑等），並寫出所屬介面、能抓到的問題與抓不到的問題。推定理由：`tdd` 會直接採用這份 seam 清單，所以 seam 必須符合 `tdd` 的 Seam 規則 | 推定 | 通用 |
| E6 | 每個測試案例一列，只驗證一個可觀察的行為；ID 為測試組前綴加連續兩位數；每列寫出介面、seam、具體的情境輸入、預期結果與需求依據；依編號開發時，每個案例只依賴編號更前的案例 | 本次 | 通用 |
| E7 | spec.md 的每個 FR、NFR、SC 編號，都出現在「需求涵蓋」並對應至少一個案例，或列在「測試範疇」的「不納入」並寫出理由；每個 User Story 的每個 Acceptance Scenario 至少被一個案例的需求依據引用 | 本次 | 通用 |
| E8 | 找不到目標 spec、目標 spec 目錄沒有 plan.md，或沒有 techstack.md 與 research.md 時，告知使用者要先執行的 Skill 並停止，不建立 `testplan.md`。推定理由：使用者決定輸入包含 plan.md 與 Planner 產出，缺少時 Skill 必須決定處理方式 | 推定 | 通用 |
| E9 | 目標 spec 目錄已有 `testplan.md` 且使用者沒有同意覆寫時，不修改它。推定理由：避免覆寫使用者已確認的計劃 | 推定 | 通用 |
| E10 | 寫入後向使用者展示計劃摘要並請求明確確認；整個執行過程只寫入 `testplan.md`，不修改 spec 目錄的其他檔案與程式碼。推定理由：`tdd` 不再另外確認 seam，所以確認要在本 Skill 完成 | 推定 | 通用 |
| E11 | `tdd` 改成先讀 `testplan.md`，直接採用其 Seams 與案例順序 | 本次 | 個案，不修改本 Skill；屬於 `tdd` 的修改，另開一次 `skill-engineering` 處理 |

## 2. To-Be SOP

````markdown
---
name: testplan
description: 已有 spec.md、system-analysis 產出的 plan.md 與技術研究結果，要在 TDD 開始前為每個待開發系統介面規劃測試時使用：沿用 plan.md 的介面編號把介面分成測試組，寫出每組的 seam（能抓到與抓不到的問題）、依開發順序編號的測試案例（具體情境、可直接當斷言的預期結果與需求依據）、需求涵蓋、測試資料與環境、風險與未涵蓋，存成 spec 目錄的 testplan.md，經使用者確認後交給 tdd 依案例編號逐一 red → green。使用者提到 testplan、testplan.md、測試計劃、測試規劃、test plan、測試案例清單、seam 規劃時使用。實際寫測試與實作改用 tdd；盤點介面改用 system-analysis；設計 API 合約、資料模型、畫面改用 api-plan、data-plan、ui-plan；拆任務改用 tasks。
---

# SOP

## Phase 1 -- 收斂規劃輸入

1. `READ` 使用者需求，以及專案根目錄下符合 `specs/<三位數編號>-<名稱>/spec.md` 的檔案清單（以 `ls specs/[0-9][0-9][0-9]-*/spec.md` 取得；沒有符合的檔案時清單為空），建立「規劃輸入」。
2. `THINK` 決定「目標 spec」：使用者指定 spec.md 路徑或功能目錄時使用該 spec，未指定且清單只有一份時使用該份，其餘情況視為未決定。
3. `CHECK` 「目標 spec」不存在時，告知使用者需要先產出 spec.md（可使用 `s-specify`）並停止執行；清單有多份且使用者未指定時，列出清單請使用者指定並停止執行。
4. `READ` 「目標 spec」所在目錄的 `spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/` 下的所有檔案、`data/` 下的所有檔案與 `ui/plan.md`（不存在的略過），加入「規劃輸入」。
5. `CHECK` `plan.md` 不存在時，告知使用者需要先做系統分析（可使用 `system-analysis`）並停止執行；`techstack.md` 與 `research.md` 都不存在時，告知使用者需要先做技術研究（可使用 `technical-research`）並停止執行。
6. `WRITE` 「目標 spec」所在目錄已有 `testplan.md` 時，詢問使用者是否覆寫；沒有時略過本步驟與下一步。
7. `CHECK` 使用者回覆：同意覆寫時進入 Phase 2；不同意或未回覆時，回報沒有修改 `testplan.md` 並停止執行。

完成條件：「規劃輸入」已包含目標 spec 目錄的 spec.md、plan.md 與技術研究結果，且目錄沒有 `testplan.md` 或使用者已同意覆寫；或已停止執行並回報原因。

## Phase 2 -- 規劃測試

1. `READ` 規劃測試時，讀取 `rules/測試計劃-格式規範.md` 的所有 Rule，建立「測試計劃檢查清單」。
2. `THINK` 依「規劃輸入」與已載入的「測試計劃檢查清單」，決定測試範疇、測試組、seam、測試案例、需求涵蓋、測試資料與環境、風險與未涵蓋，建立「測試規劃」。
3. `CHECK` 逐條驗證「測試計劃檢查清單」；未通過時修正「測試規劃」。

完成條件：「測試規劃」已通過「測試計劃檢查清單」。

## Phase 3 -- 產出 testplan.md

1. `READ` `templates/testplan.md` 與 `templates/testplan.example.md`，載入骨架與範例，命名載入結果為「testplan 樣板組」。
2. `WRITE` 依「testplan 樣板組」將「測試規劃」寫入「目標 spec」所在目錄的 `testplan.md`，不修改目錄中的其他檔案：`Created` 填執行當日日期，`Input` 列出 Phase 1 實際讀到的檔案。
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
| 無（新建模式） | — | — |

### 修改、合併、改換存放位置與新增

| 元素 | 動作 | 內容 | 追溯 |
| ---- | ---- | ---- | ---- |
| frontmatter | 新增 | `name: testplan` 與 To-Be 的 `description` | 觸發與分流；E1 |
| Phase 1 收斂規劃輸入（7 步驟） | 新增 | 決定目標 spec、讀取輸入、缺少前置產出時停止、覆寫確認 | E8、E9；C1–C4 |
| Phase 2 規劃測試（3 步驟） | 新增 | 載入測試計劃檢查清單、建立「測試規劃」、逐條驗證 | E2–E7；C6–C12 |
| Phase 3 產出 testplan.md（4 步驟） | 新增 | 載入樣板組、寫入、需求編號查核、結構檢查 | E1、E7、E10；C5、C13、C14 |
| Phase 4 確認測試計劃（2 步驟） | 新增 | 展示摘要、確認閘門 | E10；C15 |
| `rules/測試計劃-格式規範.md`（7 條 Rule） | 新增 | 見工作項 W4 | E2–E7；C6–C12 |
| 樣板組 `templates/testplan.md`、`templates/testplan.example.md` | 新增載入步驟 | 樣板組已由 `artifact-to-skill-engineering` 定稿建立，只新增 Phase 3 的載入步驟，不修改樣板內容 | E1；C5 |

### 保留

| 元素 | 追溯 | 約束 |
| ---- | ---- | ---- |
| 無（新建模式） | — | — |

## 4. 淨增減

| 項目 | As-Is | To-Be | 增減 |
| ---- | ----- | ----- | ---- |
| Phase | 0 | 4 | +4 |
| 步驟 | 0 | 16 | +16 |
| RuleFile | 0 | 1 | +1 |
| Rule | 0 | 7 | +7 |
| 樣板組 | 1 | 1 | 0 |
| 腳本 | 0 | 0 | 0 |

- 新建模式，Phase、步驟、RuleFile 與 Rule 都是新增：Phase 1 對應 E8、E9；Phase 2 與 RuleFile 對應 E2–E7；Phase 3 對應 E1、E7、E10；Phase 4 對應 E10。
- 樣板組在本次施工前已存在（使用者定稿），數量不變。
- 不建立腳本：需求編號查核用既有的 `grep` 單一命令即可完成，依約束分配 Rule 2 寫在步驟內文。

## 5. 約束分配表

| 編號 | 約束 | 所屬步驟 | 存放位置 | 理由 |
| ---- | ---- | -------- | -------- | ---- |
| C1 | 目標 spec 的決定方式：使用者指定、清單只有一份，或請使用者指定 | Phase 1 步驟 2、3 | SOP 流程 | 屬於分支與停止條件，必須留在 SOP |
| C2 | 沒有 plan.md、或沒有 techstack.md 與 research.md 時，指名前置 Skill 並停止 | Phase 1 步驟 5 | SOP 流程 | 屬於分支與停止條件 |
| C3 | 已有 testplan.md 時詢問覆寫，未同意不修改 | Phase 1 步驟 6、7 | SOP 流程 | 屬於使用者確認 |
| C4 | 要讀取的輸入檔案清單 | Phase 1 步驟 4 | 步驟內文 | 只屬於單一步驟、一句話即可表達；不是產出檔案結構，不需要正反例 |
| C5 | testplan.md 的標頭、七個段落、表頭與固定句子 | Phase 3 步驟 2 | testplan 樣板組 | 約束的是一份產出檔案的整體結構；腳本無法產生內容，所以不選腳本 |
| C6 | 介面編號、名稱、端點類型沿用 plan.md 系統介面盤點，所有介面都列出，每個介面恰屬一個測試組；測試組的測試層級與測試命令取自 techstack.md、research.md 或 plan.md 的 Source Code | Phase 2 步驟 2 | `rules/測試計劃-格式規範.md` Rule 1 | 分組需要判斷技術與測試層級，需要正反例；腳本無法判斷分組；樣板只固定表頭，無法保證每列內容 |
| C7 | 測試組依呼叫依賴排序，被呼叫的先開發；組內每個案例只依賴編號更前的案例 | Phase 2 步驟 2 | `rules/測試計劃-格式規範.md` Rule 2 | 排序需要理解依賴，需要正反例 |
| C8 | seam 是公開邊界，寫出所屬介面、能抓到與抓不到的問題，集中在關鍵路徑與複雜邏輯 | Phase 2 步驟 2 | `rules/測試計劃-格式規範.md` Rule 3 | 判斷公開邊界與風險需要正反例；樣板只固定欄位 |
| C9 | 每列一個可觀察行為，ID 為測試組前綴加連續兩位數，情境寫具體輸入值，標出介面、seam 與需求依據 | Phase 2 步驟 2 | `rules/測試計劃-格式規範.md` Rule 4 | 判斷「一個行為」與「具體」需要正反例 |
| C10 | 預期結果的狀態碼、欄位、錯誤訊息、畫面文字必須能在 spec.md、contracts/、ui/plan.md 找到原文；找不到時只寫可觀察行為並在風險列出缺少的來源；計算出的值必須驗算 | Phase 2 步驟 2 | `rules/測試計劃-格式規範.md` Rule 5 | 比對來源需要判斷，需要正反例；腳本無法判斷哪些字是斷言細節 |
| C11 | spec 每個 FR、NFR、SC 都在需求涵蓋對應案例或列在不納入並附理由；每個 Acceptance Scenario 至少被一個案例引用；只有一個測試組能測的需求寫出原因 | Phase 2 步驟 2 | `rules/測試計劃-格式規範.md` Rule 6 | 判斷涵蓋是否成立需要理解需求；編號出現與否另由 C13 的命令查核 |
| C12 | 測試資料與環境列出共用的固定資料與驗算結果、資料重置方式、隨機與時間的處理；案例使用的資料與此段一致 | Phase 2 步驟 2 | `rules/測試計劃-格式規範.md` Rule 7 | 需要判斷一致性，需要正反例 |
| C13 | 以 grep 查核 spec.md 的每個 FR、NFR、SC 編號都出現在 testplan.md | Phase 3 步驟 3 | 步驟內文 | 既有工具的單一命令即可完成，依約束分配 Rule 2 寫在步驟內文，不另建腳本 |
| C14 | 只寫入 testplan.md，不修改 spec 目錄其他檔案；Created 填當日日期，Input 列實際讀到的檔案 | Phase 3 步驟 2 | 步驟內文 | 只屬於單一步驟，一句話即可表達 |
| C15 | 展示摘要並取得明確確認；要求修改時回到 Phase 3 | Phase 4 | SOP 流程 | 屬於使用者確認與 Phase 轉移 |

## 6. 施工工作項

| 順序 | 工作項 | 執行者 | 目標 | 內容 | 約束 | 狀態 |
| ---- | ------ | ------ | ---- | ---- | ---- | ---- |
| 1 | W1 | `skill-form-description` | `.agents/skills/testplan/SKILL.md` frontmatter | 建立 name 與 description | — | 已完成 |
| 2 | W2 | `skill-form-sop` | `.agents/skills/testplan/SKILL.md` SOP | 寫入胖 SOP | C1–C4、C13–C15，以及待抽取的 C5–C12 | 已完成 |
| 3 | W3 | `skill-derive-template` | Phase 3「寫入目標 spec 所在目錄的 testplan.md」步驟 | 為既有樣板組建立載入步驟 | C5 | 已完成 |
| 4 | W4 | `skill-derive-rule` | Phase 2「決定測試範疇、測試組、seam、測試案例」步驟 | 抽取 `rules/測試計劃-格式規範.md` | C6–C12 | 已完成 |

### 工作項內容

**W1**：以 `skill-form-description` 建立 `testplan` 的 frontmatter，內容為 To-Be SOP 的 `name` 與 `description`。

**W2**：以 `skill-form-sop` 寫入胖 SOP。內容與 To-Be SOP 相同，但有以下兩處差異：

1. Phase 2 沒有 `READ rules/測試計劃-格式規範.md` 的載入步驟，也沒有逐條驗證檢查清單的 `CHECK`。Phase 2 只有一個步驟：

   ```markdown
   1. `THINK` 依「規劃輸入」決定測試範疇、測試組、seam、測試案例、需求涵蓋、測試資料與環境、風險與未涵蓋，建立「測試規劃」：介面編號、名稱、端點類型沿用 plan.md 系統介面盤點並列出所有介面，每個介面恰屬一個測試組，測試組的測試層級與測試命令取自 techstack.md、research.md 或 plan.md 的 Source Code；測試組依呼叫依賴排序，被呼叫的先開發，組內每個案例只依賴編號更前的案例；seam 是公開邊界，寫出所屬介面、能抓到與抓不到的問題，集中在關鍵路徑與複雜邏輯；每個案例一列只驗證一個可觀察的行為，ID 為測試組前綴加連續兩位數，情境寫具體輸入值，標出介面、seam 與需求依據；預期結果的狀態碼、欄位、錯誤訊息、畫面文字必須能在 spec.md、contracts/、ui/plan.md 找到原文，找不到時只寫可觀察行為並在風險列出缺少的來源，計算出的值必須驗算；spec 每個 FR、NFR、SC 都在需求涵蓋對應案例或列在不納入並附理由，每個 Acceptance Scenario 至少被一個案例引用，只有一個測試組能測的需求寫出原因；測試資料與環境列出共用的固定資料與驗算結果、資料重置方式、隨機與時間的處理，案例使用的資料與此段一致。
   ```

2. Phase 3 沒有載入樣板組的 `READ` 步驟。寫入步驟為：

   ```markdown
   1. `WRITE` 將「測試規劃」寫入「目標 spec」所在目錄的 `testplan.md`，不修改目錄中的其他檔案：依序包含標頭（Spec 與 Plan 連結、Created、Input、Status）與測試範疇、待開發系統介面、Seams、測試案例、需求涵蓋、測試資料與環境、風險與未涵蓋七個段落；`Created` 填執行當日日期，`Input` 列出 Phase 1 實際讀到的檔案。
   ```

   其後的查核步驟與 To-Be 相同，結構檢查改為「標頭與七個段落齊全」。

**W3**：以 `skill-derive-template` 為 Phase 3「將『測試規劃』寫入目標 spec 所在目錄的 testplan.md」步驟建立樣板組載入步驟。樣板組 `templates/testplan.md` 與 `templates/testplan.example.md` 已存在且經使用者定稿，不得修改；需要修改樣板才能完成時回報而不修改。After：Phase 3 變成 To-Be 的四個步驟（`READ` 樣板組、依樣板組 `WRITE`、需求編號查核、結構檢查改為和「testplan 樣板組」一致並確認沒有殘留的 `{{`），寫入步驟中原本列出的段落順序刪除。

**W4**：以 `skill-derive-rule` 從 Phase 2「決定測試範疇、測試組、seam、測試案例」步驟抽取 `rules/測試計劃-格式規範.md`，包含 7 條 Rule，每條附 Good Example 與 Bad Example，範例內容不得與樣板範例 `templates/testplan.example.md` 矛盾：

1. Rule 1 介面與測試組：C6。
2. Rule 2 開發順序：C7。
3. Rule 3 Seam：C8。
4. Rule 4 測試案例：C9。
5. Rule 5 預期結果來源：C10。
6. Rule 6 需求涵蓋：C11。
7. Rule 7 測試資料與環境：C12。

After：Phase 2 變成 To-Be 的三個步驟（`READ` RuleFile 建立「測試計劃檢查清單」、依檢查清單 `THINK`、逐條驗證的 `CHECK`），原本步驟內文中的約束刪除；Phase 2 完成條件改為「『測試規劃』已通過『測試計劃檢查清單』」。

## 7. 驗收情境

測試環境使用另一個功能「會議室預約」（`specs/002-meeting-room-booking/`），不使用樣板範例的 1A2B 情境。

| 編號 | 驗證 | 類型 | 輸入 | 預先回覆 | 判斷方式 |
| ---- | ---- | ---- | ---- | -------- | -------- |
| S1 | E1、E2、E3、E5、E6、E7、E10 | 本次 | 「依 specs/002-meeting-room-booking 產出 testplan.md」；目錄有 spec.md（2 個 User Story、FR-001～FR-006、NFR-001、SC-001～SC-002）、plan.md（F1、B1、B2、D1）、techstack.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md | Phase 4 回覆「確認」 | testplan.md 存在且七段標題與樣板一致、沒有 `{{`；待開發系統介面有 F1、B1、B2、D1 且各有測試組；需求編號查核沒有「缺少」，每個 Acceptance Scenario 編號都被引用；抽查預期結果中的每個狀態碼與錯誤訊息都能在 openapi.yaml 或 ui/plan.md 找到；每個 seam 列都有介面、能抓到與抓不到；案例 ID 連續；Phase 4 有展示摘要並請求確認；`git status` 只多出 testplan.md |
| S2 | E4、E10 | 本次 | 同 S1，但目錄沒有 contracts/ | Phase 4 回覆「確認」 | B1、B2 案例的預期結果沒有出現 spec.md 與 ui/plan.md 都沒有的 HTTP 狀態碼或欄位名稱；「風險與未涵蓋」提到缺少 API 合約 |
| S3 | E8 | 本次 | 同 S1，但目錄沒有 plan.md | 無 | Skill 告知需要先執行 `system-analysis` 並停止；目錄沒有 testplan.md |
| S4 | E9 | 本次 | 同 S1，目錄已有一份 testplan.md | Phase 1 回覆「不覆寫」 | 既有 testplan.md 的 SHA-256 雜湊值和執行前相同 |

## 8. 驗收結果

- **施工**：W1～W4 全部已完成。樣板組未修改，範例雜湊仍為 `ff7de2ba…6421`。施工後 `SKILL.md` 與 To-Be SOP 逐字一致。
- **施工後結構診斷**：`audit_skill.py`（`.agents/skills` 與 `.claude/skills` 兩個 root）退出狀態 0，errors 0、warnings 0。
- **同步**：`sync-skills.sh --from agents` 同步 testplan 與 AGENTS.md → CLAUDE.md；`--check` 回報「兩邊一致」。沒有只存在於目標端、未被刪除的 Skill。
- **驗收方式**：每個情境在 `/tmp/testplan-accept/S1`～`S4` 各建立一份專案複本（git 基準 commit），以不帶本次分析脈絡的 `general-purpose` 子代理執行；驗收模型 Sonnet，推理強度 medium。判斷方式由執行者在子代理結束後以命令重新檢查。

| 情境 | 結果 | 證據 |
| ---- | ---- | ---- |
| S1 | 通過 | testplan.md 七段標題齊全、沒有 `{{`；F1、B1、B2、D1 各歸入測試組；需求編號查核 9 個全部「找到」；US1-1～US1-4、US2-1～US2-2 都被引用；後端案例的狀態碼 200、201、204、403、409、422 都在 openapi.yaml；案例中的 12 段引號文字都能在 spec.md、openapi.yaml 或 ui/plan.md 找到；seam 表每列 4 欄；BE-01～BE-18、FE-01～FE-09 連續；Phase 4 有展示摘要並請求確認；`git status` 只多出 testplan.md |
| S2 | 通過 | 後端案例沒有任何 HTTP 狀態碼與反引號欄位名稱；「風險與未涵蓋」第一項寫明缺少 contracts/、受影響案例 BE-01～BE-21；`git status` 只多出 testplan.md |
| S3 | 通過 | 在 Phase 1 步驟 5 停止並指名 `system-analysis`；目錄沒有 testplan.md，`git status` 為空 |
| S4 | 通過 | 覆寫閘門出現，回覆「不覆寫」後停止；testplan.md 雜湊 `ac250727…a2c2` 與執行前相同，`git status` 為空 |

- **個案驗收條件**：E11（`tdd` 改成先讀 testplan.md）不修改本 Skill，建議另開一次 `skill-engineering` 優化 `tdd`。
