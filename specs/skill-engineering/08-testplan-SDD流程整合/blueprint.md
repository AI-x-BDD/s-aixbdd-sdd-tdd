# 工程藍圖：testplan、tasks、tdd、implement、notification-plan－SDD 流程整合

- 模式：優化
- 紀錄目錄：`specs/skill-engineering/08-testplan-SDD流程整合/`
- 根因報告：`rca-report.md`（R1～R8，使用者已確認）
- 確認紀錄：2026-12-09 使用者回覆「確認工程藍圖 specs/skill-engineering/08-testplan-SDD流程整合/blueprint.md：同意全部施工工作項 W1～W17 與第 3 節列出的所有刪除項目，implement 以讀取 tdd 的 SKILL.md 方式委派。請把確認內容記入藍圖的確認紀錄，進入 skill-engineering Phase 5 施工與驗收。」推定驗收條件 E6、E9、E10、E15、E17、E19、E22、E25 已在根因報告確認時保留（見 `rca-report.md` 確認紀錄）
- 使用者同意的 Artifact Example：`testplan.example.draft.md`、`tasks.example.draft.md`（本目錄）。施工時以這兩份草稿為新範例的結構依據；草稿中的「審閱」註解與「略」不帶入正式範例
- 第 2 輪（2026-12-09）：使用者要求處理第 8 節驗收發現 1～3，回到 Phase 3。原文：「1. 修：Foundational Checkpoint 改為確認測試命令能執行、資料庫能連線，伺服器啟動與建置移到第一個 User Story Phase 的 Checkpoint。2. 改：[非 TDD] 任務打勾後也建立 commit，type 用 chore。3. 修：Convergence 任務的原因改為「convergence 缺口」。」第 2 輪的修改以「第 2 輪」標示；施工工作項為 W18～W22。驗收發現 4 本輪不處理。
- 第 2 輪確認紀錄：2026-12-09 使用者回覆「確認工程藍圖 specs/skill-engineering/08-testplan-SDD流程整合/blueprint.md 第 2 輪：同意 E17、E24 的修改與新增的 E26（型別檢查與 lint 一起移到開發順序 1 的 User Story Phase Checkpoint），同意施工工作項 W18～W22，以及任務實作規則 Rule 1 Bad Example 3 的改寫。請把確認內容記入藍圖的第 2 輪確認紀錄，進入 skill-engineering Phase 5 施工，並重跑 S3（擴大範圍）與 S7。」
- 第 3 輪（2026-12-10）：使用者要求處理第 8 節「第 2 輪」的驗收發現 1、2，回到 Phase 2、Phase 3。原文：「1. 修：check_tasks.py 加入 Convergence Phase 的格式檢查（標題、Purpose 句型、Must Read 第一項為 `convergence.md` → G#、原因「convergence 缺口」、Checkpoint 行），讓不符合任務清單規則 Rule 6 的產出會被回報。2. 改：[非 TDD] 任務的 commit 主旨只取任務描述的第一句。」根因見 `rca-report.md`「第 3 輪根因報告」（R9、R10）；施工工作項為 W23、W24。
- 第 3 輪確認紀錄：2026-12-10 使用者回覆「確認 specs/skill-engineering/08-testplan-SDD流程整合/ 的第 3 輪根因報告（rca-report.md）與工程藍圖（blueprint.md）：同意根因 R9、R10，同意 E24 的修改與新增的 E27、E28，commit 主旨維持取到第一個「。」為止，同意施工工作項 W23、W24。請把確認內容記入藍圖的第 3 輪確認紀錄，進入 skill-engineering Phase 5 施工，並重跑 S3、S7（至少兩次）與執行 S9。」推定的 E28 已確認保留
- 第 4 輪（2026-12-10）：處理第 8 節「第 3 輪」的驗收發現 1（S3 的反引號）。根因見 `rca-report.md`「第 4 輪根因報告」（R11）；施工工作項為 W25。
- 第 4 輪確認紀錄：2026-12-10 使用者回覆「確認 specs/skill-engineering/08-testplan-SDD流程整合/ 的第 4 輪根因報告（rca-report.md）與第 4 輪提案（blueprint.md 第 8 節）：同意根因 R11，同意 E24 改為「commit 主旨是任務描述的第一句，去掉反引號」，同意施工工作項 W25。請把確認內容記入藍圖的第 4 輪確認紀錄，進入 skill-engineering Phase 5 施工，並重跑 S3（範圍 Phase 1、2，T001～T005）。」

## 1. 驗收條件

同 `rca-report.md` 第 2 節 E1～E25（全部通用；E24 已由推定改為本次）。

第 2 輪依使用者決定修改 E17、E24，新增 E26（都是通用、本次）：

| 編號 | 驗收條件 | 來源 | 適用範圍 | 驗收情境 |
| ---- | -------- | ---- | -------- | -------- |
| E17 | 附加模式（Convergence Phase）的任務帶 `[非 TDD]`，原因寫「convergence 缺口」；附加模式的其他既有要求不變 | 本次 | 通用 | S7 |
| E24 | `implement` 在每個任務以 `tasks_state.py check` 打勾之後建立一個 git commit，內容包含本任務的修改與 tasks.md 的打勾；type 依步驟標籤：紅燈 `test`、綠燈 `feat`、重構 `refactor`、`[非 TDD]` `chore`；受阻的任務不 commit | 本次 | 通用 | S3 |
| E26 | `implement` 的 Foundational Checkpoint 只確認 testplan.md 各測試組的測試命令能執行、測試資料庫能連線；型別檢查、lint、後端伺服器啟動與前端建置在開發順序 1 的 User Story Phase Checkpoint 確認 | 本次 | 通用 | S3 |

第 3 輪修改 E24，新增 E27、E28（都是通用；E28 是推定，需要使用者確認）：

| 編號 | 驗收條件 | 來源 | 適用範圍 | 驗收情境 |
| ---- | -------- | ---- | -------- | -------- |
| E24 | 第 2 輪的內容不變，加上：`[非 TDD]` 任務的 commit 主旨是「<任務 ID> <任務描述的第一句>」，第一句是第一個「。」之前的文字 | 本次 | 通用 | S3 |
| E27 | Convergence Phase 不符合 Rule 6 可由程式判斷的格式時，`check_tasks.py` 在 `issues` 回報：檔尾位置、標題與 Phase 編號、Purpose 句型、不分端點組、任務的原因、描述結尾的 G 編號、Must Read 第一項、Checkpoint 行；符合時不回報 | 本次 | 通用 | S7、S9 |
| E28 | 檔案中有多個 Convergence Phase 時，只有最後一個的問題列入 `issues`，較早的列入 `warnings`（附加模式不得修改較早的 Phase，列入 `issues` 會永遠無法通過） | 推定 | 通用 | S9 |

第 4 輪修改 E24（通用、本次）：

| 編號 | 驗收條件 | 來源 | 適用範圍 | 驗收情境 |
| ---- | -------- | ---- | -------- | -------- |
| E24 | 第 3 輪的內容不變，但 `[非 TDD]` 任務的 commit 主旨改為「<任務 ID> <任務描述的第一句，去掉反引號>」 | 本次 | 通用 | S3 |

E26 的設計說明：使用者原文只提到把「伺服器啟動與建置」移到第一個 User Story Phase。Foundational 只放環境任務，這時還沒有原始碼，型別檢查與 lint 同樣沒有對象，所以一起移過去。

## 2. To-Be SOP

只列修改的 frontmatter、Phase 與步驟；沒有列出的步驟原文保留。

### testplan

frontmatter `description`：

```text
要在 tasks 之前、依 system-analysis 的結果為每個 User Story 規劃測試時使用：讀取 spec 目錄的 spec.md、plan.md、技術研究結果、contracts、data、ui/plan.md 與 notification/plan.md，沿用 plan.md 的介面編號，依 User Story 之間的依賴決定開發順序，每個 User Story 寫成一節，寫出 seam（能抓到與抓不到的問題）、具名 Fixtures（含最早可用位置），以及依開發順序編號的測試案例：每個 User Story 恰好一條驗證 Independent Test 的 Acceptance Journey，其餘為 TDD Slice（意圖、前置條件、具體輸入、觀測通道、可直接當斷言的預期輸出、必須不變、預期 Red、需求依據）；不能放進 red → green 的 NFR 寫成 NFR 驗證案例（量測步驟、通過門檻、執行時機）。連同 NFR 涵蓋、需求涵蓋、風險與未涵蓋存成 spec 目錄的 testplan.md，經使用者確認後交給 tasks 拆成 /tdd 紅燈、綠燈、重構任務。使用者提到 testplan、testplan.md、測試計劃、測試規劃、test plan、測試案例清單、seam 規劃、Fixture、Acceptance Journey、TDD Slice、NFR 驗證、NFR 涵蓋、開發順序時使用。沒有 plan.md 時先用 system-analysis；設計 API 合約、資料模型、畫面改用 api-plan、data-plan、ui-plan；拆任務改用 tasks；實際寫測試與實作改用 tdd。
```

````markdown
## Phase 1 -- 收斂規劃輸入

1.～3. 原文保留。
4. `READ` 「目標 spec」所在目錄的 `spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/` 下的所有檔案、`data/` 下的所有檔案、`ui/plan.md` 與 `notification/plan.md`（不存在的略過），加入「規劃輸入」。
5. `CHECK` `plan.md` 不存在時，告知使用者需要先做系統分析（可使用 `system-analysis`）並停止執行；`plan.md` 存在、但 `techstack.md` 與 `research.md` 都不存在時，告知使用者需要先做技術研究（可使用 `technical-research`）並停止執行。
6. `WRITE` 「目標 spec」所在目錄已有 `testplan.md` 時，詢問使用者是否覆寫；沒有時略過本步驟與下一步。
7. `CHECK` 使用者回覆：同意覆寫時進入 Phase 2；不同意或未回覆時，回報沒有修改 `testplan.md` 並停止執行。

完成條件：「規劃輸入」已包含目標 spec 目錄的 spec.md、plan.md 與技術研究結果，且目錄沒有 `testplan.md` 或使用者已同意覆寫；或已停止執行並回報原因。

## Phase 4 -- 確認測試計劃

1. `WRITE` 向使用者展示 `testplan.md` 路徑、「開發順序」、各 User Story 依類型分列的案例數、「NFR 涵蓋」、「不納入」的需求與理由、「風險與未涵蓋」，以及「testplan 查核結果」，請使用者明確確認。
2. `CHECK` 使用者回覆：要求修改時，依回覆修正「測試規劃」後返回 Phase 3；明確確認時，回報 `testplan.md` 已可交給 `tasks` 拆成任務；未明確確認時停止執行。

完成條件：原文保留。
````

Phase 2、Phase 3 原文保留。

### tasks

frontmatter `description`：

```text
已有 spec.md、plan.md、system-analysis 委派產出的 API 合約、資料模型與 UI 規劃（有通知類介面時另含 notification/plan.md），以及 testplan 產出且經使用者確認的 testplan.md，要拆成可執行的任務清單時使用：依 testplan.md 的開發順序排列 User Story Phase，把每個 TDD Slice 與 Acceptance Journey 拆成 /tdd 紅燈、/tdd 綠燈、/tdd 重構三個相鄰任務，NFR 驗證案例、環境設定與文件寫成標出原因的 [非 TDD] 任務；排成 Setup、Foundational（只放環境）、每個 User Story 一個 Phase 與 Polish，Phase 內依資料庫、後端、Acceptance Journey、前端、NFR 驗證分組並標出介面編號，每個任務列出執行時要讀的文件部位，資料模型的受約束欄位以 table.column 引用，寫成 spec 目錄的 tasks.md；上游缺少的介面部位寫成 Notes 的待確認，不自行虛構。已有 tasks.md 與 converge 產出的 convergence.md 時，附加模式只把最新一輪處理為「附加任務」、還沒有被任務引用的缺口寫成檔尾的 Convergence Phase（任務標 [非 TDD]），不詢問覆寫，前面內容不變。使用者提到 tasks、tasks.md、任務清單、任務拆解、implementation tasks、/tdd 任務、紅燈綠燈重構任務、[非 TDD]、Reference Loading Contract、欄位引用、附加模式、附加任務、convergence.md、Convergence Phase 時使用。沒有 testplan.md 時改用 testplan；盤點介面與產出 plan.md 改用 system-analysis；只補單一種上游產出（UI 雛形、API 合約、資料模型）改用 ui-plan、api-plan 或 data-plan；通知類介面沒有規劃時改用 notification-plan；對照程式找出實作後的缺口、產出 convergence.md 改用 converge；依既有 tasks.md 實作任務時不使用此 Skill。
```

````markdown
## Phase 1 -- 收斂任務輸入

4. `READ` 專案根目錄的 `.agents/constitution/shared.md` 與 `.agents/constitution/skills/tasks/tasks.md`（不存在的略過），建立「憲法檢查清單」；鎖定項目不受憲法覆寫：`## Phase N:` 標題與 Setup、Foundational、每個 User Story、Polish 的 Phase 順序及檔尾的 Convergence Phase，任務行 `- [ ] T001` 格式與連續 ID，`[USn]` 標籤，步驟標籤（`/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 與 `[非 TDD]`），`**Must Read**`／`**Optional**` 參考行 `` `檔案` → 部位 — Why：理由 `` 格式，組標題括號中的介面編號，`待確認 n` 與 Notes 的對應，`**Tests**:` 行，以及 Reference Loading Contract、Path Conventions、Dependencies & Execution Order、Notes 段落。
6. `READ` 「目標 spec」全文，以及同目錄的 `plan.md`、`testplan.md`、`techstack.md`、`research.md` 與 `contracts/`、`data/`、`ui/`、`notification/` 下所有檔案的全文（不存在的略過），加入「任務輸入」。
7. `CHECK` 同目錄沒有 `plan.md` 時，告知使用者需要先做系統分析（可使用 `system-analysis`）並停止執行；沒有 `testplan.md` 時，告知使用者需要先規劃測試（可使用 `testplan`）並停止執行。

## Phase 2 -- 規劃任務

3. `THINK` 依「任務輸入」、「介面對照」、「憲法檢查清單」與已載入的「任務清單檢查清單」，把工作排入各 Phase，逐一寫出任務描述、步驟標籤與 Must Read／Optional 參考，建立「任務規劃」。

## Phase 3 -- 產出 tasks.md

5. `WRITE` 向使用者回報 `tasks.md` 路徑、各 Phase 依步驟標籤分列的任務數、Notes 中的待確認項目、「任務清單檢查結果」的 `warnings`，以及「未通過項」（沒有時說明全部通過）與「憲法遵循」（已讀取的憲法檔路徑，都不存在時寫「沒有憲法檔」；必須／不得規則是否全部通過；「憲法偏離」；「未套用規則」；經 `clarify` 決定的「憲法衝突」）。
````

Phase 1 其他步驟、Phase 2 其他步驟、Phase 3 其他步驟、Phase 4 原文保留；Phase 1 完成條件的「`plan.md` 與同目錄的上游文件已讀取」改為「`plan.md`、`testplan.md` 與同目錄的上游文件已讀取」。

### tdd

frontmatter `description`：

```text
以測試驅動開發（TDD）實作功能或修 bug 時使用；spec 目錄有 testplan Skill 產出的 testplan.md 時，直接採用其 Seams，依案例順序以案例的前置條件、輸入、預期輸出與預期 Red 寫測試，每個 TDD Slice 與 Acceptance Journey 依序紅燈、綠燈、重構，TDD Slice 在綠燈後做意圖驗證（暫時破壞保護意圖的實作，確認測試失敗再還原）；呼叫者指定案例編號與步驟（紅燈、綠燈或重構）時，只執行該步驟（單一步驟模式，供 implement 執行 tasks.md 的 /tdd 任務）；沒有 testplan.md 時，先與使用者確認要測試的 seam，再以一次一個測試的紅燈 → 綠燈 → 重構垂直切片循環實作。產出只透過公開介面驗證行為的測試；重構不改變行為與測試的預期值。使用者要求先寫測試（test-first）、提到 TDD、red-green-refactor、紅燈、綠燈、重構、integration tests、意圖驗證，或要依 testplan.md 開發時，必須使用此 Skill。還沒有 testplan.md、要先規劃測試案例時改用 testplan；要把測試案例拆成任務清單時改用 tasks。
```

````markdown
## Phase 1 -- 確認測試 seam

1. `READ` 使用者需求、相關程式碼與既有測試，以及專案根目錄的 `GLOSSARY.md`（若存在）與本次修改範圍相關的 ADR（若存在），建立「專案現況」；使用者或呼叫者指定案例編號與步驟（紅燈、綠燈或重構）時，記為「指定步驟」，指定了重構的檔案時記為「重構範圍」；使用者指定 spec 目錄時讀取該目錄的 `testplan.md`（若存在），沒有指定時以 `ls specs/*/testplan.md` 列出專案中的 testplan.md，只有一份時讀取該份，建立「測試計劃」。
2. `CHECK` 有「指定步驟」，但沒有「測試計劃」，或「測試計劃」中沒有該案例編號時，回報原因並停止執行，不建立或修改任何測試檔與實作檔；有「測試計劃」時，以其「Seams」各表列出的 seam 作為 seam 清單，不向使用者確認，進入 Phase 2；沒有指定 spec 目錄且列出兩份以上 testplan.md 時進入步驟 3；沒有 testplan.md 時進入步驟 5。

步驟 3～10 與完成條件原文保留。

## Phase 2 -- 紅燈 → 綠燈 → 重構循環

1. `THINK` 有「指定步驟」時，以其案例作為本循環的測試目標，只執行其步驟；沒有「指定步驟」但有「測試計劃」時，依「測試案例」段的案例順序，選出第一個在既有測試名稱中找不到其案例編號的 TDD Slice 或 Acceptance Journey，作為本循環的測試目標；都沒有時，從已確認的 seam 清單選出下一個尚未驗證的行為，作為本循環唯一的測試目標。
2. `CHECK` 「指定步驟」為綠燈時，以本循環案例所屬測試組在「測試組」表的「測試命令」執行本案例的測試：找不到以案例編號開頭的測試，或測試通過時，回報原因並停止執行，不修改任何檔案；測試失敗時進入步驟 9。「指定步驟」為重構時，以同一個測試命令執行全部測試：有測試失敗時回報原因並停止執行，不修改任何檔案；全部通過時進入步驟 17。其餘情況進入步驟 3。
3. `READ` 撰寫測試時，讀取 `rules/測試撰寫-格式規範.md` 的所有 Rule，建立測試撰寫檢查清單。
4. `READ` 撰寫測試或實作時，讀取 `rules/Mock-格式規範.md` 的所有 Rule，建立 mock 檢查清單。
5. `WRITE` （原步驟 4，原文保留）
6. `CHECK` （原步驟 5，原文保留）
7. `DELEGATE` （原步驟 6，原文保留）
8. `CHECK` 原步驟 7 的內文，「返回步驟 6」改為「返回步驟 7」、「返回步驟 4」改為「返回步驟 5」；「測試意外通過時向使用者回報該行為已存在，並返回步驟 1」改為「測試意外通過時向使用者回報該行為已存在：有「指定步驟」時進入步驟 21，否則返回步驟 1」；句末加上「「指定步驟」為紅燈，且失敗原因是測試目標的行為尚不存在時，進入步驟 21；其餘情況進入步驟 9。」
9. `WRITE` 依已載入的 mock 檢查清單，只寫讓新測試通過所需的最少實作（Acceptance Journey 案例只寫讓「目標步驟」通過的最少實作，不寫後面步驟的行為）；不預先實作後續測試的行為，不在本步驟重構。
10. `DELEGATE` 以步驟 7 的測試命令執行全部測試，取得「green 輸出」。
11. `CHECK` 本循環案例是「測試計劃」中的 Acceptance Journey 時進入步驟 12。其餘情況：「green 輸出」顯示全部測試通過時，本循環案例是「測試計劃」中的 TDD Slice、且尚未通過意圖驗證時進入步驟 13；否則「指定步驟」為綠燈時進入步驟 21，其餘情況進入步驟 17。未全部通過時返回步驟 9 修正實作。
12. `CHECK` 原步驟 11 的內文，「返回步驟 8」改為「返回步驟 9」、「返回步驟 9」改為「返回步驟 10」；最後一句「全部測試通過時，還有尚未完成的案例返回步驟 1，否則進入步驟 16」改為「全部測試通過時，「指定步驟」為綠燈時進入步驟 21，否則進入步驟 17」。
13. `WRITE` （原步驟 12，原文保留）
14. `DELEGATE` （原步驟 13，「步驟 6」改為「步驟 7」）
15. `WRITE` （原步驟 14，原文保留）
16. `CHECK` 原步驟 15 的內文，「返回步驟 14」改為「返回步驟 15」、「返回步驟 9」改為「返回步驟 10」。
17. `READ` 重構時，讀取 `rules/重構-格式規範.md` 的所有 Rule，建立「重構檢查清單」。
18. `WRITE` 依已載入的「重構檢查清單」，在「重構範圍」（沒有指定時，為本循環紅燈與綠燈建立或修改的測試檔與實作檔）內做一小步重構；沒有需要整理的內容時不修改檔案，記為「沒有修改」。
19. `DELEGATE` 以步驟 7 的測試命令執行全部測試，取得「重構輸出」。
20. `CHECK` 「重構輸出」有測試失敗時，還原這一小步並返回步驟 18；全部通過、且依「重構檢查清單」還有需要整理的內容時，返回步驟 18；沒有時，有「指定步驟」，或已沒有尚未完成的案例與尚未驗證的行為時進入步驟 21，否則返回步驟 1。
21. `WRITE` 原步驟 16 的內文，加上「每個案例的重構內容（或「沒有修改」）與重構後的測試結果；有「指定步驟」時，只回報該步驟的結果」。

完成條件：有「指定步驟」時，該步驟已完成並回報：紅燈的新測試失敗且原因是行為尚不存在，綠燈後全部測試通過且 TDD Slice 已通過意圖驗證、實作檔與還原基準相同，重構後全部測試通過；沒有「指定步驟」時，每個測試目標（有「測試計劃」時為每個 TDD Slice 與 Acceptance Journey，沒有時為已確認 seam 清單中的每個行為）都有一個先失敗、後通過的測試並完成重構步驟；有「測試計劃」時，每個 TDD Slice 都已通過意圖驗證，且實作檔與還原基準相同，每個 Acceptance Journey 的每個步驟在「Journey 步驟紀錄」中都有實作前的失敗表現，或標為「未先失敗」並寫出原因；全部測試通過，且已回報結果。
````

### implement

frontmatter `description`：

```text
已有 tasks Skill 產出的 tasks.md（含 Reference Loading Contract、每個任務的 Must Read／Optional 與步驟標籤），要依任務清單實際開發程式時使用：依 tasks.md 順序一次完成一個任務，只讀該任務綁定的文件部位；/tdd 紅燈、綠燈、重構任務依 tdd 的單一步驟模式執行，驗證通過打勾後建立一個 commit；[非 TDD] 任務由 implement 直接實作，依任務類型驗證通過才打勾；Phase 完成時做 Checkpoint 驗證，全程不向使用者提問，上游矛盾與受阻自行決策並寫入完成報告；可只執行指定的任務 ID、範圍或 Phase。使用者提到 implement、實作、開發 tasks.md、執行任務、照任務清單開發時使用。還沒有 tasks.md，或要產生、修改任務清單時改用 tasks；只想單獨跑 TDD、不依任務清單時改用 tdd；寫程式前要先規劃類別圖時改用 plan-with-class-diagram。
```

````markdown
## Phase 2 -- 逐一執行任務

1.～8. 原文保留。
9. `DELEGATE` 「目前任務」的步驟標籤是 `/tdd <步驟> <案例編號>` 時，讀取專案根目錄的 `.agents/skills/tdd/SKILL.md`（不存在時改讀 `.claude/skills/tdd/SKILL.md`）並依其 SOP 執行，不使用 Skill 工具呼叫 `tdd`：以目標 spec 目錄、案例編號與步驟作為「指定步驟」，重構任務另以任務描述列出的檔案作為「重構範圍」，取得「tdd 回報」；`[非 TDD]` 任務略過本步驟。
10. `WRITE` 「目前任務」是 `[非 TDD]` 任務時，依「目前任務」、「任務參考」、「憲法檢查清單」、「實作檢查清單」、「專案衛生檢查清單」與「決策檢查清單」實作任務；遇到 Optional 的 Why 所描述的情況時，讀取該 Optional 部位；`/tdd` 任務略過本步驟。
11. `READ` （原步驟 10，原文保留）
12. `CHECK` （原步驟 11，原文保留）
13. `DELEGATE` （原步驟 12，原文保留，其中「回到步驟 4」不變）
14. `DELEGATE` 「回寫結果」顯示本任務已打勾，且「目前任務」是 `/tdd` 任務時，在專案根目錄執行 `git add <本任務建立或修改的檔案> <tasks.md 路徑>` 與 `git commit -m "<type>(<spec 目錄名稱>): <案例編號> <案例名稱>"`，type 依步驟為紅燈 `test`、綠燈 `feat`、重構 `refactor`，取得「commit 結果」；`[非 TDD]` 任務與受阻的任務略過本步驟；commit 失敗時依「決策檢查清單」記入「決策紀錄」，不停止執行。
15. `WRITE` 回報本任務進度：原文輸出「回寫結果」的 `progress`，再補充 Optional 的觸發情況、「commit 結果」與本任務的決策；決策同時依「決策檢查清單」加入「決策紀錄」。
16. `CHECK` （原步驟 14，原文保留）

完成條件：範圍內每個任務都已以 `check` 標為 `[X]` 或以 `block` 記為受阻，每個打勾的 `/tdd` 任務都有 commit 或決策紀錄，每個完成的 Phase 都已執行 Checkpoint 驗證，且期間沒有結束回合或等待使用者回覆。

## Phase 3 -- 完成報告

2. `WRITE` 向使用者回報完成報告：原文輸出「完成報告摘要」的 `report`，再依序補上各 Phase Checkpoint 驗證結果、「決策紀錄」、各任務「commit 結果」列出的 commit、「檔案變更」中新增與修改的檔案，以及本機啟動與操作方式，沒有內容的項目寫「無」。
````

Phase 1、Phase 3 步驟 1 原文保留。

第 2 輪（E24）修改 frontmatter `description`、P2-14 與 Phase 2 完成條件，其餘同上：

`description` 中「/tdd 紅燈、綠燈、重構任務依 tdd 的單一步驟模式執行，驗證通過打勾後建立一個 commit；[非 TDD] 任務由 implement 直接實作，依任務類型驗證通過才打勾；」改為「/tdd 紅燈、綠燈、重構任務依 tdd 的單一步驟模式執行，[非 TDD] 任務由 implement 直接實作，每個任務依任務類型驗證通過才打勾，打勾後建立一個 commit；」（修改後 451 字，未超過 1024 字上限），其餘文字不變。

````markdown
14. `DELEGATE` 「回寫結果」顯示本任務已打勾時，在專案根目錄執行 `git add <本任務建立或修改的檔案> <tasks.md 路徑>` 與 `git commit -m "<type>(<spec 目錄名稱>): <主旨>"`，取得「commit 結果」：`/tdd` 任務的 type 依步驟為紅燈 `test`、綠燈 `feat`、重構 `refactor`，主旨為「<案例編號> <案例名稱>」；`[非 TDD]` 任務的 type 為 `chore`，主旨為「<任務 ID> <任務描述中「原因：」之前的文字>」。受阻的任務略過本步驟；commit 失敗時依「決策檢查清單」記入「決策紀錄」，不停止執行。

完成條件：範圍內每個任務都已以 `check` 標為 `[X]` 或以 `block` 記為受阻，每個打勾的任務都有 commit 或決策紀錄，每個完成的 Phase 都已執行 Checkpoint 驗證，且期間沒有結束回合或等待使用者回覆。
````

### notification-plan

````markdown
## Phase 4 -- （原標題保留）

5. `WRITE` 原文保留，最後的「以及下一步：處理「上游衝突」後執行 `tasks`」改為「以及下一步：處理「上游衝突」後執行 `testplan`」。
````

其餘原文保留。

第 3 輪（E24；R10）只改 P2-14 中 `[非 TDD]` 任務的主旨，其餘文字不變：

````markdown
14. `DELEGATE` 「回寫結果」顯示本任務已打勾時，在專案根目錄執行 `git add <本任務建立或修改的檔案> <tasks.md 路徑>` 與 `git commit -m "<type>(<spec 目錄名稱>): <主旨>"`，取得「commit 結果」：`/tdd` 任務的 type 依步驟為紅燈 `test`、綠燈 `feat`、重構 `refactor`，主旨為「<案例編號> <案例名稱>」；`[非 TDD]` 任務的 type 為 `chore`，主旨為「<任務 ID> <任務描述中「原因：」之前的第一句，到第一個「。」為止，不含「。」>」。受阻的任務略過本步驟；commit 失敗時依「決策檢查清單」記入「決策紀錄」，不停止執行。
````

第 3 輪沒有修改 tasks 的 SOP：P4-10 已執行 `check_tasks.py`，P4-11 已要求沒有 `issues`，新檢查會直接生效。

第 4 輪（E24；R11）只改 implement P2-14 中 `[非 TDD]` 任務的主旨，其餘文字不變：

````markdown
14. `DELEGATE` 「回寫結果」顯示本任務已打勾時，在專案根目錄執行 `git add <本任務建立或修改的檔案> <tasks.md 路徑>` 與 `git commit -m "<type>(<spec 目錄名稱>): <主旨>"`，取得「commit 結果」：`/tdd` 任務的 type 依步驟為紅燈 `test`、綠燈 `feat`、重構 `refactor`，主旨為「<案例編號> <案例名稱>」；`[非 TDD]` 任務的 type 為 `chore`，主旨為「<任務 ID> <任務描述中「原因：」之前的第一句，到第一個「。」為止，不含「。」，並去掉反引號>」。受阻的任務略過本步驟；commit 失敗時依「決策檢查清單」記入「決策紀錄」，不停止執行。
````

## 3. 差異表

### 刪除

| 元素 | 位置 | 理由 |
| ---- | ---- | ---- |
| testplan P1-6（沒有 plan.md 時讀既有程式碼） | `testplan/SKILL.md` | R1：不再由 testplan 盤點介面，E1 要求沒有 plan.md 就停止 |
| 測試計劃規則 Rule 1 第 2 點、第 4 點「沒有 plan.md 時」分支，以及 Good／Bad Example 2 | `testplan/rules/測試計劃-格式規範.md` | R1：同上 |
| 測試計劃規則 Rule 5 第 1 點「沒有 plan.md 時」分支，以及 Good Example 2、Bad Example 2 | 同上 | R1：同上 |
| 任務清單規則 Rule 1 第 1 點「共用基礎設施必須放在 Foundational」 | `tasks/rules/任務清單-格式規範.md` | R5 衝突：與決定 2-1 矛盾，改寫為 C21 |
| 任務清單規則 Rule 5 第 1、2 點（依 spec 是否要求決定測試任務）與 Good Example 1、Bad Example 1 | 同上 | R5 衝突：與「嚴格依 testplan.md」矛盾，改寫為 C31 |
| tasks 樣板的「Parallel Example: User Story 1～3」三段與 Implementation Strategy 的「Parallel Team Strategy」 | `tasks/templates/tasks.md`、`tasks.example.md` | `/tdd` 任務依案例循序執行（E12），故事內沒有可以平行或前後端分工的任務，這三段與一段無法追溯；Setup 的平行機會仍寫在 Dependencies 的「Parallel Opportunities」 |
| tasks 樣板 Notes 的「Commit after each task or logical group」 | 同上 | 與 E24 衝突：commit 由 implement 在每個任務打勾後建立（C42；第 2 輪起包含 `[非 TDD]` 任務） |
| tdd P2-8 的「（重構留給 `code-review`）」 | `tdd/SKILL.md` | R7：重構改由 tdd 的重構步驟處理 |

復原方式：本次修改全部在 git 中；要恢復被刪除的內容時，以 `git show <施工前 commit>:<檔案路徑>` 取回原文。

### 修改、合併、改換存放位置與新增

| 元素 | 動作 | 內容 | 追溯 |
| ---- | ---- | ---- | ---- |
| testplan frontmatter | 修改 | 見第 2 節 | E1～E8；R1、R3 |
| testplan P1-4、P1-5、P4-1、P4-2 | 修改 | 見第 2 節 | E1、E8、E9；R1、R3；C1、C2、C18 |
| 測試計劃規則 Rule 1、2、4、5、6、7 | 修改 | 見 W10 | E1～E6；R1、R2；C3～C5、C8、C10、C12、C13、C17 |
| testplan 樣板組 | 修改 | 見 W11 | E2～E6；R2；C14 |
| `check_testplan.py` | 修改 | 見 W12 | E3～E5、E7；R2；C6、C7、C9、C11、C15、C16 |
| tasks frontmatter | 修改 | 見第 2 節 | E10～E17；R4、R5 |
| tasks P1-4、P1-6、P1-7、P2-3、P3-5、Phase 1 完成條件 | 修改 | 見第 2 節 | E10、E12、E13；R4；C19、C20 |
| 任務清單規則 Rule 1、2、3、5、6 | 修改 | 見 W13 | E11～E14、E17；R5；C21、C23、C24、C27、C31、C32 |
| tasks 樣板組 | 修改 | 見 W14 | E11～E15；R5；C29 |
| `check_tasks.py` | 修改 | 見 W15 | E12～E16；R5；C22、C25、C26、C28、C30、C33 |
| tdd frontmatter | 修改 | 見第 2 節 | E21、E22；R7 |
| tdd P1-1、P1-2、Phase 2 全部步驟與完成條件 | 修改 | 見第 2 節 | E21～E23；R7；C34、C35、C37、C38 |
| tdd `rules/重構-格式規範.md` 與 P2-17 載入步驟 | 新增 | 見 W17 | E21、E22；R7；C36 |
| implement frontmatter | 修改 | 見第 2 節 | E18、E24；R6 |
| implement P2-9～P2-16、Phase 2 完成條件、P3-2 | 修改 | 見第 2 節 | E18、E24；R6；C39、C42、C43 |
| 任務實作規則 Rule 1、任務驗證規則 Rule 1 | 修改 | 見 W16 | E19、E24；R6；C40、C41 |
| notification-plan P4-5 | 修改 | 見第 2 節 | E25；R8；C44 |
| implement frontmatter（第 2 輪） | 修改 | 見第 2 節 implement 第 2 輪 | E24 |
| implement P2-14、Phase 2 完成條件（第 2 輪） | 修改 | 見第 2 節 implement 第 2 輪 | E24；C42 |
| 任務實作規則 Rule 1（第 2 輪） | 修改 | 見 W20；Bad Example 3「`[非 TDD]` 任務也 commit」改寫為 commit 方式錯誤的反例 | E24；C41 |
| 任務驗證規則 Rule 2（第 2 輪） | 修改 | 見 W21 | E26；C45、C46 |
| 任務清單規則 Rule 6（第 2 輪） | 修改 | 見 W22 | E17；C32 |
| implement P2-14（第 3 輪） | 修改 | 見第 2 節 implement 第 3 輪 | E24；R10；C42 |
| implement P2-14（第 4 輪） | 修改 | 見第 2 節 implement 第 4 輪 | E24；R11；C42 |
| `check_tasks.py`（第 3 輪） | 修改 | 見 W24 | E27、E28；R9；C47、C48 |

第 2 輪沒有新增或刪除部位；所有修改都是改寫既有的步驟、description 與 Rule 條列（重新設計規則 Rule 4：改寫即可處理，不需新增）。

第 3 輪沒有新增或刪除部位。`check_tasks.py` 新增檢查的理由：刪除與改寫不適用，腳本沒有任何 Convergence Phase 的檢查可以改；改換存放位置時，依重新設計規則 Rule 3 應刪除 Rule 6 的格式條列，但本輪保留，理由有三：專案 `CLAUDE.md` 規則 5 要求先改善、不先刪除；執行者寫任務時需要先知道格式；使用者以 Rule 6 作為檢查的依據。分工是 Rule 6 規定寫法，腳本負責擋下不符合的產出，與第 1 輪 C25、C28 對 Rule 2、Rule 3 的做法相同。

新增前的考量（重新設計規則 Rule 4）：

- tdd 的重構規則：刪除與改寫不適用，tdd 現有 RuleFile（測試撰寫、Mock、Seam）都不是重構主題；改換存放位置不適用，重構沒有既有的存放位置。重構範圍、不改預期值、一小步全綠等要求需要判斷與正反例，所以新增 RuleFile。
- implement 的 P2-9（委派 tdd）與 P2-14（commit）：原 P2-9 只有直接實作一種做法，`DELEGATE` 與 `WRITE` 是不同動詞，所以拆成兩個步驟；commit 是新的動作，沒有既有步驟可以改寫。
- tdd 的 P2-2 與 P2-17～P2-20：單一步驟模式的前置檢查與重構循環是新的分支與動作，沒有既有步驟表達。

### 保留

| 元素 | 追溯 | 約束 |
| ---- | ---- | ---- |
| testplan P1-1～P1-3、P1-6～P1-7（原 P1-7～P1-8）、Phase 2、Phase 3 | E1、E7、E8；必要流程（覆寫確認、查核迴圈） | 沿用 07 藍圖 C15～C20 |
| 測試計劃規則 Rule 3、Rule 8 | E7 | 沿用 01～07 藍圖的約束 |
| tasks P1-1～P1-3、P1-5、P1-8～P1-9、P2-1～P2-2、P2-4～P2-8、P3-1～P3-4、Phase 4 | E16、E17；必要流程（覆寫確認、憲法衝突、附加模式） | 沿用既有約束 |
| 任務清單規則 Rule 4 | E16 | 既有 |
| tdd P1-3～P1-10、原 P2-2～P2-6、P2-12～P2-15 的內文 | E23 | 沿用 03～07 藍圖的約束 |
| tdd 的測試撰寫、Mock、Seam 三份 RuleFile | E23 | 既有 |
| implement Phase 1、P2-1～P2-8、P3-1 | E20 | 既有 |
| implement 的自主決策、專案衛生 RuleFile，任務實作 Rule 2、3，任務驗證 Rule 2、3 | E20 | 既有 |
| `tasks_state.py`、`pending_gaps.py` | E17、E20 | 既有；任務行與參考行格式沒有改變，`/tdd` 標籤寫在描述中，兩支腳本不需修改（施工後由 S3、S7 驗證） |

## 4. 淨增減

| 項目 | As-Is | To-Be | 增減 |
| ---- | ----- | ----- | ---- |
| Phase（5 個 Skill 合計） | 4＋4＋2＋3＋4＝17 | 17 | 0 |
| 步驟：testplan | 17 | 16 | −1 |
| 步驟：tasks | 34 | 34 | 0 |
| 步驟：tdd | 26 | 31 | +5 |
| 步驟：implement | 21 | 23 | +2 |
| 步驟：notification-plan | 不變 | 不變 | 0 |
| RuleFile（testplan 1、tasks 1、tdd 3、implement 4） | 9 | 10 | +1 |
| Rule：testplan | 8 | 8 | 0 |
| Rule：tasks | 6 | 6 | 0 |
| Rule：tdd | 11 | 14 | +3 |
| Rule：implement | 10 | 10 | 0 |
| 樣板組（testplan 1、tasks 1） | 2 | 2 | 0 |
| 腳本（testplan 1、tasks 2、implement 1） | 4 | 4 | 0 |

增加的理由：

- tdd 步驟 +5：單一步驟模式的前置檢查（P2-2，E21）與重構循環（P2-17～P2-20，E21、E22，R7）。
- implement 步驟 +2：委派 tdd 與直接實作拆成兩步（P2-9、P2-10，E18，R6），以及 commit（P2-14，E24）。
- tdd RuleFile +1、Rule +3：重構的範圍、行為不變與一小步全綠（E21，R7）。
- 同時刪除：testplan P1-6、測試計劃規則兩個「沒有 plan.md」分支、任務清單規則 Rule 1 第 1 點與 Rule 5 第 1、2 點、tasks 樣板三段 Parallel Example 與 Parallel Team Strategy。

第 2 輪：上表數量都不變。內容增減：任務驗證規則 Rule 2 新增一個條列（開發順序 1 的 Checkpoint，E26），第 2 點的內容移出三項、改為兩項；implement P2-14 的 `[非 TDD]` 分支由「略過」改為 `chore` commit。

第 3 輪：上表數量都不變。內容增減：`check_tasks.py` 新增一個檢查函式；implement P2-14 改寫一句。

第 4 輪：上表數量都不變。implement P2-14 加上「並去掉反引號」。

## 5. 約束分配表

只列本次新增、修改或改換位置的約束。其餘沿用 01～07 藍圖與既有部位的約束，存放位置不變。

| 編號 | 約束 | 所屬步驟 | 存放位置 | 理由 |
| ---- | ---- | -------- | -------- | ---- |
| C1 | 沒有 plan.md 時停止並請使用者執行 system-analysis | testplan P1-5 | SOP 流程 | 屬於分支與停止 |
| C2 | 讀取 notification/plan.md | testplan P1-4 | P1-4 步驟內文 | 只屬於讀取清單，一句話即可表達 |
| C3 | 介面表只列 plan.md 編號；斷言來源欄指向 contracts、data、ui 或 notification 的部位 | testplan P2-2 | 測試計劃規則 Rule 1 | 判斷部位是否對應需要語意；需要正反例 |
| C4 | 開發順序依 User Story 依賴排序，後面的才能依賴前面；寫出依賴與理由 | testplan P2-2 | Rule 2 | 依賴判斷需要語意；需要正反例 |
| C5 | User Story 節內的資料庫 TDD Slice 排在後端 TDD Slice 之前 | testplan P2-2 | Rule 2 | 區分資料庫與後端需要語意，案例前綴無法判斷 |
| C6 | 每個 User Story 節恰好一個 Acceptance Journey；與 Journey 同前綴的 TDD Slice 排在 Journey 之後，其他前綴的 TDD Slice 排在之前；NFR 驗證排在最後 | testplan P3-3 | 腳本 | 可由案例類型與前綴判斷 |
| C7 | 案例標題是 User Story 節底下的 `#### <前綴>-<兩位數>`；每個前綴跨 User Story 從 01 連號 | testplan P3-3 | 腳本 | 可用正規表示式判斷 |
| C8 | Journey 的步驟涵蓋該 User Story 的 Independent Test | testplan P2-2 | Rule 4 | 內容對應需要語意 |
| C9 | 案例欄位依類型：TDD Slice 與 Journey 十個欄位；NFR 驗證依序為類型、介面／seam、意圖、前置條件、量測步驟、觀測通道、通過門檻、執行時機、需求依據 | testplan P3-3 | 腳本 | 可解析粗體欄位名稱與順序 |
| C10 | NFR 驗證的量測步驟有具體值與次數，通過門檻是數值條件 | testplan P2-2 | Rule 4 | 判斷「具體」「數值條件」需要語意；需要正反例 |
| C11 | 「NFR 涵蓋」表列出 spec.md 的每條 NFR | testplan P3-3 | 腳本 | 可比對集合 |
| C12 | NFR 涵蓋方式：可斷言者由 TDD Slice 或 Journey 斷言；需統計量測者寫 NFR 驗證案例；無法自動化者寫不納入理由 | testplan P2-2 | Rule 6 | 判斷屬於哪一種需要語意；需要正反例 |
| C13 | Fixture 的「最早可用」寫出可用的 User Story 與案例；案例引用的 Fixture 最早可用位置在該案例之前 | testplan P2-2 | Rule 7 | 判斷 Fixture 用到的 seam 由哪個案例驗證需要語意 |
| C14 | testplan.md 含「開發順序」段、介面表的「斷言來源」與「User Story」欄、Fixtures 的「最早可用」欄、每個 User Story 一節、「NFR 涵蓋」段、需求涵蓋表的「User Story」與「案例」欄、NFR 驗證欄位用法 | testplan P3-2 | 樣板組 | 產出檔的整體結構 |
| C15 | 「開發順序」表恰好列出 spec.md 的每個 User Story 一次；User Story 節的順序與表相同 | testplan P3-3 | 腳本 | 可比對集合與順序 |
| C16 | 「需求涵蓋」表與案例需求依據雙向一致（新欄位格式） | testplan P3-3 | 腳本 | 修改既有 07 藍圖 C13 的解析方式 |
| C17 | 斷言細節只能來自 spec.md、contracts、ui/plan.md 或 notification/plan.md | testplan P2-2 | Rule 5 | 刪除沒有 plan.md 的分支後改寫 |
| C18 | 確認後回報下一步是 tasks | testplan P4-2 | SOP 流程 | 屬於 Phase 轉移 |
| C19 | 沒有 testplan.md 時停止並請使用者執行 testplan | tasks P1-7 | SOP 流程 | 屬於分支與停止 |
| C20 | 讀取 testplan.md | tasks P1-6 | P1-6 步驟內文 | 只屬於讀取清單 |
| C21 | Foundational 只放環境類 `[非 TDD]` 任務；共用程式由第一個需要它的綠燈任務寫出要一併建立的檔案 | tasks P2-3 | 任務清單規則 Rule 1 | 判斷「環境類」「共用程式」需要語意；需要正反例 |
| C22 | User Story Phase 的順序與 testplan.md「開發順序」相同 | tasks P3-3 | 腳本 | 可比對順序 |
| C23 | Phase 標題保留 spec 的 Priority 並寫出開發順序；🎯 MVP 標在開發順序 1 | tasks P2-3 | Rule 1 | 標題寫法需要正反例；骨架以填位符號產生 Phase，樣板無法保證開發順序與故事的對應 |
| C24 | Phase 內依資料庫、後端、Acceptance Journey、前端、NFR 驗證分組，組標題格式 | tasks P2-3 | Rule 1 | 修改既有 Rule 1 第 5、6 點 |
| C25 | 每個 TDD Slice 與 Journey 恰好三個相鄰任務 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 依序排列，順序與 testplan.md 相同；每個 NFR 驗證恰好一個 `[非 TDD]` 任務；每個任務恰好一個步驟標籤 | tasks P3-3 | 腳本 | 可解析任務描述與 testplan 案例後比對 |
| C26 | `[非 TDD]` 任務描述寫出「原因：」 | tasks P3-3 | 腳本 | 可用字串判斷 |
| C27 | `/tdd` 任務描述依步驟寫出檔案：紅燈寫測試檔，綠燈寫實作檔與第一次需要的共用檔，重構寫整理範圍；結尾括號引用案例的需求依據 | tasks P2-3 | Rule 2 | 判斷檔案與範圍需要語意；需要正反例 |
| C28 | `/tdd` 任務的第一項 Must Read 是 `testplan.md` → 該案例編號 | tasks P3-3 | 腳本 | 可用位置與字串判斷 |
| C29 | Reference Loading Contract 列出 testplan.md 的部位定位方式；Format 段寫出步驟標籤 | tasks P3-2 | 樣板組 | 固定段落屬於產出檔結構 |
| C30 | testplan.md 的部位（案例編號、Fixture、測試組、環境項目）存在 | tasks P3-3 | 腳本 | 可在檔案中搜尋 |
| C31 | 測試任務只依 testplan.md 產生；更新既有測試的任務標 `[非 TDD]`；testplan「不納入」中寫明上線前以人工量測的 SC，在 Polish 排 `[非 TDD]` 驗證任務 | tasks P2-3、P2-5 | Rule 5 | 需要語意；需要正反例 |
| C32 | Convergence Phase 的任務標 `[非 TDD]`，原因寫「convergence 缺口」（第 2 輪修改） | tasks P4-7 | Rule 6 | 修改既有 Rule 6 |
| C33 | `/tdd` 任務不標 `[P]` | tasks P3-3 | 腳本 | 可用字串判斷 |
| C34 | 單一步驟模式只執行指定的步驟，不進入下一個步驟或案例 | tdd P2-1、P2-8、P2-11、P2-12、P2-20 | SOP 流程 | 屬於分支與 Phase 轉移 |
| C35 | 綠燈前本案例測試必須存在且失敗；重構前全部測試必須通過，否則停止 | tdd P2-2 | SOP 流程 | 屬於分支與停止 |
| C36 | 重構只改「重構範圍」內的檔案；不改變行為、測試名稱與斷言的預期值；一次一小步，每步全部測試通過，失敗即還原；只整理有依據的問題，沒有時寫「沒有修改」 | tdd P2-18 | `rules/重構-格式規範.md`（新增） | 判斷「行為不變」「有依據的問題」需要語意；需要正反例 |
| C37 | 連續模式中每個案例在綠燈與意圖驗證後做重構步驟 | tdd P2-11、P2-12 | SOP 流程 | 屬於執行順序 |
| C38 | 回報列出重構內容與結果；單一步驟模式只回報該步驟 | tdd P2-21 | P2-21 步驟內文 | 只屬於單一步驟 |
| C39 | `/tdd` 任務讀 tdd 的 SKILL.md 並以單一步驟模式執行，傳入 spec 目錄、案例編號、步驟與重構範圍；`[非 TDD]` 任務直接實作 | implement P2-9、P2-10 | SOP 流程 | 屬於分支與委派 |
| C40 | `/tdd` 任務的驗證：紅燈確認失敗且原因正確、只改測試檔與空殼；綠燈確認全部通過、TDD Slice 有意圖驗證紀錄；重構確認全部通過、測試名稱與預期值未變 | implement P2-12 | 任務驗證規則 Rule 1 | 擴充既有的任務類型驗證表 |
| C41 | `/tdd` 任務的檔案範圍依 tdd 單一步驟模式，不受「只改任務描述提到的檔案」限制；除了 P2-14 在每個任務打勾後建立的 commit，不得執行 `git commit`（第 2 輪修改） | implement P2-10 | 任務實作規則 Rule 1 | 修改既有 Rule 1 |
| C42 | 每個任務打勾後 commit，內容為本任務的修改與 tasks.md 的打勾；type：紅燈 `test`、綠燈 `feat`、重構 `refactor`、`[非 TDD]` `chore`；主旨：`/tdd` 任務為案例編號與名稱，`[非 TDD]` 任務為任務 ID 與任務描述的第一句，去掉反引號；受阻任務不 commit；失敗時記入決策紀錄（第 2、3、4 輪修改） | implement P2-14 | SOP 流程 | 屬於執行順序與分支；commit 命令由既有工具一個命令完成，不建立腳本 |
| C43 | 完成報告列出本次建立的 commit | implement P3-2 | P3-2 步驟內文 | 只屬於單一步驟 |
| C44 | notification-plan 回報的下一步是 testplan | notification-plan P4-5 | P4-5 步驟內文 | 只屬於單一步驟 |
| C45 | Foundational Checkpoint 確認 testplan.md 各測試組的測試命令能執行（還沒有測試時，只能是「沒有找到測試」，不能是設定、匯入或連線錯誤）；專案有資料庫時，測試資料庫能連線並執行一個查詢（第 2 輪新增，取代原本的型別檢查、lint、伺服器啟動與建置） | implement P2-16 | 任務驗證規則 Rule 2 | 判斷「能執行」與「沒有找到測試」需要語意；Rule 2 是既有的 Checkpoint 主題 |
| C46 | 開發順序 1 的 User Story Phase Checkpoint 另外確認各端型別檢查與 lint 通過、後端伺服器能啟動並回應請求、前端能完成建置；該 Phase 沒有建立某一端的程式時，寫出留給哪個 Phase 驗證（第 2 輪新增） | implement P2-16 | 任務驗證規則 Rule 2 | 同上；沿用 Setup Checkpoint「寫出留給哪個 Phase」的寫法 |
| C47 | Convergence Phase 的格式檢查（E27 列出的部位），不符合時回報 `issues`，並提示先完整讀取 Rule 6（第 3 輪新增） | tasks P4-10 | 腳本 | 格式固定，可以用正規表示式判斷。嚴重度排序要解析 `convergence.md`，「缺上游部位就不附加」要判斷語意，兩者留在 Rule 6 |
| C48 | 較早的 Convergence Phase 不符合時只列 `warnings`（第 3 輪新增） | tasks P4-10 | 腳本 | 可以用位置判斷 |

## 6. 施工工作項

| 順序 | 工作項 | 執行者 | 目標 | 內容 | 約束 | 狀態 |
| ---- | ------ | ------ | ---- | ---- | ---- | ---- |
| 1 | W1 | `skill-form-description` | `.agents/skills/testplan/SKILL.md` frontmatter | 改為第 2 節 description | — | 已完成 |
| 2 | W2 | `skill-form-description` | `.agents/skills/tasks/SKILL.md` frontmatter | 改為第 2 節 description | — | 已完成 |
| 3 | W3 | `skill-form-description` | `.agents/skills/tdd/SKILL.md` frontmatter | 改為第 2 節 description | — | 已完成 |
| 4 | W4 | `skill-form-description` | `.agents/skills/implement/SKILL.md` frontmatter | 改為第 2 節 description | — | 已完成 |
| 5 | W5 | `skill-form-sop` | `testplan/SKILL.md` Phase 1、Phase 4 | 寫入第 2 節 To-Be | C1、C2、C18 | 已完成 |
| 6 | W6 | `skill-form-sop` | `tasks/SKILL.md` Phase 1～3 | 寫入第 2 節 To-Be | C19、C20 | 已完成 |
| 7 | W7 | `skill-form-sop` | `tdd/SKILL.md` Phase 1、Phase 2 | 寫入胖 SOP（見工作項內容） | C34、C35、C36、C37、C38 | 已完成 |
| 8 | W8 | `skill-form-sop` | `implement/SKILL.md` Phase 2、Phase 3 | 寫入第 2 節 To-Be | C39、C42、C43 | 已完成 |
| 9 | W9 | `skill-form-sop` | `notification-plan/SKILL.md` Phase 4 步驟 5 | 改下一步 | C44 | 已完成 |
| 10 | W10 | `skill-form-rule` | `testplan/rules/測試計劃-格式規範.md` | 修改 Rule 1、2、4、5、6、7 | C3、C4、C5、C8、C10、C12、C13、C17 | 已完成 |
| 11 | W11 | `skill-form-template` | `testplan/templates/testplan.md`、`testplan.example.md` | 改為 User Story 結構 | C14 | 已完成 |
| 12 | W12 | `skill-form-script` | `testplan/scripts/check_testplan.py` | 新格式的解析與檢查 | C6、C7、C9、C11、C15、C16 | 已完成 |
| 13 | W13 | `skill-form-rule` | `tasks/rules/任務清單-格式規範.md` | 修改 Rule 1、2、3、5、6 | C21、C23、C24、C27、C31、C32 | 已完成 |
| 14 | W14 | `skill-form-template` | `tasks/templates/tasks.md`、`tasks.example.md` | 改為 `/tdd` 任務結構 | C29 | 已完成 |
| 15 | W15 | `skill-form-script` | `tasks/scripts/check_tasks.py` | testplan 對照檢查 | C22、C25、C26、C28、C30、C33 | 已完成 |
| 16 | W16 | `skill-form-rule` | `implement/rules/任務實作-格式規範.md` Rule 1、`任務驗證-格式規範.md` Rule 1 | 加入 `/tdd` 任務的範圍、commit 與驗證 | C40、C41 | 已完成 |
| 17 | W17 | `skill-derive-rule` | `tdd/SKILL.md`「Phase 2」中 `WRITE` 「在「重構範圍」…做一小步重構」的步驟 | 抽出 `rules/重構-格式規範.md`，並在該步驟前加入載入步驟 | C36 | 已完成 |
| 18 | W18（第 2 輪） | `skill-form-description` | `.agents/skills/implement/SKILL.md` frontmatter | 改為第 2 節 implement 第 2 輪的 description | — | 已完成 |
| 19 | W19（第 2 輪） | `skill-form-sop` | `implement/SKILL.md`「Phase 2 -- 逐一執行任務」中 `DELEGATE` 「「回寫結果」顯示本任務已打勾…git commit」的步驟與 Phase 2 完成條件 | 寫入第 2 節 implement 第 2 輪的 To-Be | C42 | 已完成 |
| 20 | W20（第 2 輪） | `skill-form-rule` | `implement/rules/任務實作-格式規範.md` Rule 1 | 修改最後一點與正反例 | C41 | 已完成 |
| 21 | W21（第 2 輪） | `skill-form-rule` | `implement/rules/任務驗證-格式規範.md` Rule 2 | 修改 Foundational 條列、新增開發順序 1 條列與正反例 | C45、C46 | 已完成 |
| 22 | W22（第 2 輪） | `skill-form-rule` | `tasks/rules/任務清單-格式規範.md` Rule 6 | 修改 Convergence 任務的原因與 Good Example | C32 | 已完成 |
| 23 | W23（第 3 輪） | `skill-form-sop` | `.agents/skills/implement/SKILL.md`「Phase 2 -- 逐一執行任務」中 `DELEGATE` 「「回寫結果」顯示本任務已打勾…git commit」的步驟 | 寫入第 2 節 implement 第 3 輪的 To-Be | C42 | 已完成 |
| 24 | W24（第 3 輪） | `skill-form-script` | `.agents/skills/tasks/scripts/check_tasks.py` | 加入 Convergence Phase 的格式檢查 | C47、C48 | 已完成 |
| 25 | W25（第 4 輪） | `skill-form-sop` | `.agents/skills/implement/SKILL.md`「Phase 2 -- 逐一執行任務」中 `DELEGATE` 「「回寫結果」顯示本任務已打勾…git commit」的步驟 | 寫入第 2 節 implement 第 4 輪的 To-Be | C42 | 已完成 |

沒有刪除整個部位檔案；沒有 SOP 收尾工作項。

施工差異（2026-12-09，Phase 5）：W2 的 tasks description 有 1086 字，超過 `skill-form-description` 描述規則 Rule 1 的 1024 字上限，施工在 W2 停止；W1 已完成，W2～W17 維持待施工。提案刪除三段（刪後 999 字）：「規劃類別、先畫類別圖再寫程式時改用 plan-with-class-diagram；」（專案的 skills 目錄沒有這個 Skill）、「（Must Read／Optional，檔案 → 部位 — Why）」與「、不在任務描述重抄約束」（兩者是格式細節，描述規則 Rule 4 不允許寫在 description）。使用者確認（2026-12-09）：「同意 W2 的修改：tasks description 刪除「規劃類別、先畫類別圖再寫程式時改用 plan-with-class-diagram；」「（Must Read／Optional，檔案 → 部位 — Why）」「、不在任務描述重抄約束」三段（刪後 999 字），W4 維持藍圖原文。」第 2 節 tasks description 已更新。

施工紀錄（2026-12-09，沒有改變藍圖要求，只記錄施工時的判斷）：

- W10：Rule 4、Rule 8 範例的案例標題由 `###` 改為 `####`，與 C7（案例標題在 User Story 節底下為 `####`）一致。Rule 8 最後一點「依 Rule 1 寫程式碼位置與測試工具」沒有修改；Rule 1 已改為「斷言來源」，這句的「程式碼位置」用詞已過時，留待之後處理。
- W11：
  - 草稿把「NFR 量測」寫成測試組，涵蓋 F3、B3，會違反測試計劃規則 Rule 1「每個介面恰好歸入一個測試組」；正式範例改寫在「環境」段的「NFR 量測」。
  - 舊 BE-44（移房後沒有等待中的 1234 房間）的需求依據只有 FR，最早出現的 User Story 是 US2；但它的前置條件要用到 US3 的移房行為（舊 BE-43），依 Rule 2 改放 US3（新 BE-29）。舊 BE-34 同理放 US1（新 BE-38）。
  - US3 的 Journey（FE-04）步驟 1 加上「小明的『開始遊戲』按鈕停用」，涵蓋 Independent Test 的「兩人都準備前無法開始」（C8）；小華「沒有開始遊戲按鈕」移到雙方都準備後的步驟 2，對應 US3-7。
  - 「對戰中房間」的最早可用寫「US3 BE-23 之後」（草稿寫「US1 第一個案例」），依 Rule 7 指向它用到的開局 API 第一次被驗證的案例。
- W13：藍圖寫「Rule 1 第 5、6、8 點」，現行 Rule 1 只有 6 點；依內容對應到第 3 點（分組）、第 4 點（組標題）、第 6 點（Phase 數量）。
- W14：骨架的 Reference Loading Contract 第 4 點，`testplan.md` 的定位項目採用 W13 Rule 3 的「案例編號、Fixture、測試組、環境」。
- W15：`testplan.md` 的部位改由專用檢查核對（案例編號、Fixture「…」、測試組「…」、環境「…」），不再套用一般的「」字串比對。W17 完成後 tdd Phase 2 與第 2 節 To-Be 一致。
- 第 2 輪 W20：藍圖寫「Bad Example 3」，Rule 1 只有兩個 Bad Example；依內容對應到第 2 個（`[非 TDD]` 任務也 commit）。Rule 1 的正反例各有兩組，依 `skill-form-rule` 的 RuleFile 規則 Rule 9 加上 `### Example 1`、`### Example 2` 子標題。
- 第 2 輪 W21：Rule 2 的正反例同樣加上子標題。任務驗證規則 Rule 1 的 Good Example 也有兩組、沒有子標題（W16 留下），本輪沒有修改 Rule 1，留待之後處理。

### 工作項內容

#### W1～W4：frontmatter

各 Skill 的 `description` 改為第 2 節的文字；`name` 不變。

#### W5、W6、W8、W9：SOP

依第 2 節對應 Skill 的 To-Be 改寫，標示「原文保留」的步驟不動。

#### W7：tdd 胖 SOP

依第 2 節 tdd 的 To-Be 寫入，但不寫 P2-17 的 `READ` 步驟；原本的 P2-18～P2-21 依序編為 P2-17～P2-20，所有「進入步驟 17」改為指向重構的 `WRITE` 步驟，「進入步驟 21」改為指向回報步驟。重構的 `WRITE` 步驟內文寫為：

````markdown
17. `WRITE` 在「重構範圍」（沒有指定時，為本循環紅燈與綠燈建立或修改的測試檔與實作檔）內做一小步重構：只修改「重構範圍」內的檔案；不改變行為，不修改測試名稱、斷言的預期值與觀測通道，不新增或刪除測試；一小步只做一種整理（例如改名、抽出函式、移除重複）；只整理有依據的問題（重複、與 `GLOSSARY.md` 或領域用語不一致的名稱、過長的函式），不為未來需求預先抽象；沒有需要整理的內容時不修改檔案，記為「沒有修改」。
````

#### W10：測試計劃規則

- Rule 1：標題改為「介面必須沿用 plan.md，並全部歸入測試組」；刪除第 2 點與 Good／Bad Example 2；第 1 點的「位置欄」改為「斷言來源欄」，寫出 contracts、data、`ui/plan.md` 或 `notification/plan.md` 中的對應部位，並加上「User Story 欄列出用到這個介面的 User Story」；第 4 點刪除「沒有 plan.md 時取自既有程式碼的設定檔」；Example 1 的表格改為新欄位。
- Rule 2：改寫為「開發順序必須讓每個案例只依賴前面的案例」：
  - 「開發順序」必須依 User Story 之間的依賴排序：Fixture 或前置條件要用到另一個 User Story 驗證的 seam 時，該 User Story 必須排在前面；每列寫出依賴的 User Story 與理由；沒有依賴時依 spec.md 的優先序。
  - 每個 User Story 節內，案例依序為資料庫 TDD Slice、後端 TDD Slice、Acceptance Journey、前端 TDD Slice、NFR 驗證。
  - 保留原第 2 點（每個案例只使用本案例或更前面的案例已驗證的行為與 seam），「組內」改為「依案例順序」。
  - 正反例改為：Good——US1（P1）的 Fixture 要用 US2 的配對 API，開發順序把 US2 排在 US1 前，並寫出理由；Bad——依優先序把 US1 排第一，US1 的 Fixture 用到後面才驗證的 API。
- Rule 4：
  - 第 1 點改為：類型只能是 Acceptance Journey、TDD Slice 或 NFR 驗證；每個 User Story 恰好一個 Acceptance Journey，步驟涵蓋該 User Story 的 Independent Test；其餘跨多個步驟的流程規則不變。
  - 新增一點：NFR 驗證只用在不能放進一次 red → green 的 NFR（例如要統計多次量測的比例）；量測步驟寫出具體值與次數，通過門檻寫成數值條件（例如「至少 95 次小於或等於 1 秒」），執行時機寫出在哪個案例或 User Story 之後執行；不得寫「效能良好」這類無法判定的門檻。
  - 新增 Good Example 3（NFR 驗證，取材自草稿 NV-01）與 Bad Example 3（門檻寫「同步夠快」，量測步驟沒有次數）。
- Rule 5：第 1 點刪除「沒有 plan.md 時」分支，來源改為 spec.md、contracts/、`ui/plan.md` 或 `notification/plan.md`；刪除 Good Example 2、Bad Example 2。
- Rule 6：
  - 新增一點：「NFR 涵蓋」表必須列出 spec.md 的每條 NFR；可以寫成斷言的 NFR，至少被一個 TDD Slice 或 Journey 的預期輸出斷言；需要統計量測的 NFR，必須有 NFR 驗證案例；無法自動化的 NFR，寫出不納入的理由與人工驗證方式。
  - 第 3 點保留（只由一個測試組驗證時寫原因）；需求涵蓋表的欄位改為「需求、User Story、案例」。
  - Good／Bad Example 依新欄位改寫，並加入 NFR 涵蓋表的正反例。
- Rule 7：新增一點：每個 Fixture 的「最早可用」必須寫出可以開始使用的 User Story 與案例（例如「US2 BE-04 之後」），就是它的建立方式用到的 seam 第一次被驗證的案例之後；案例引用的 Fixture，最早可用位置必須在該案例之前。正反例加入一列最早可用的對照。

#### W11：testplan 樣板組

- 骨架 `templates/testplan.md`：
  - 「測試範疇」加入「規劃依據」一行。
  - 在「待開發系統介面」之前新增「開發順序」段：說明句、表格（順序、User Story、依賴、理由）與兩個說明項目的填位符號。
  - 「待開發系統介面」表欄位改為「編號、介面、端點類型、斷言來源、User Story、測試組」，刪除 `{{INTERFACE_SOURCE_SENTENCE}}` 改為固定句「本節沿用 `plan.md`「系統介面盤點」的編號。」。
  - Seams 表加入「User Story」欄。
  - Fixtures 表加入「最早可用」欄。
  - 「測試案例」說明句改為「每個 TDD Slice 與 Acceptance Journey 是一個紅燈 → 綠燈 → 重構循環。`tasks` 把每個案例拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例不屬於 TDD 循環，由 `tasks` 排成 `[非 TDD]` 任務。」；「各欄位的用法」加入 NFR 驗證的五個欄位（量測步驟、觀測通道、通過門檻、執行時機與其他共用欄位）的用法。
  - 案例區塊改為 `{{USER_STORY_SECTION_BLOCKS}}`，每節為 `### US<n> <名稱>（開發順序 <k>）`、涵蓋需求、Independent Test 對應的 Journey，與 `#### <ID> <名稱>` 案例。
  - 新增「NFR 涵蓋」段（表格：NFR、內容、涵蓋方式、案例、理由）。
  - 「需求涵蓋」表欄位改為「需求、User Story、案例」。
- 範例 `templates/testplan.example.md`：依 `testplan.example.draft.md` 的結構重寫成完整範例：
  - 假設 001 有 plan.md、contracts、data、ui；斷言來源改指向這些文件（與草稿相同的 operationId 與章節）。
  - 沿用現行範例的 57 個案例內容，依案例需求依據中的 User Story 情境編號歸到 US2、US3、US1 三節；只有 FR 的案例歸到該 FR 在需求涵蓋表最早出現的 User Story；依新順序重新編號（BE、FE 各自從 01 連號）。
  - 現行 FE-01 拆成三條 Journey：US2 的配對（同草稿 FE-01）、US3 的準備到開局（原步驟 3～5，前置條件為同房的瀏覽器玩家）、US1 的對戰到分出勝負（原步驟 6～9，前置條件為已開局的瀏覽器玩家）。
  - 加入 NV-01（同草稿）、NFR 涵蓋表、Fixture 最早可用欄，並更新需求涵蓋與風險段。
  - 不帶入草稿的「審閱」註解與「略」。

#### W12：`check_testplan.py`

- 案例解析：案例區塊改為「測試案例」段中 `### US<n> …` 節底下的 `#### <前綴>-<兩位數> <名稱>`。
- 欄位：依「類型」檢查欄位與順序（TDD Slice、Acceptance Journey 為現有十個欄位；NFR 驗證為類型、介面／seam、意圖、前置條件、量測步驟、觀測通道、通過門檻、執行時機、需求依據）。
- ID：每個前綴在整份文件從 01 連號。
- 新增檢查：
  - 「開發順序」表恰好列出 spec.md 每個 `### User Story <n>` 一次，User Story 節的順序與表相同。
  - 每個 User Story 節恰好一個 Acceptance Journey；與 Journey 同前綴的 TDD Slice 都在 Journey 之後，其他前綴的 TDD Slice 都在之前；NFR 驗證都在節的最後。
  - 「NFR 涵蓋」表列出 spec.md 的每個 `NFR-<n>`。
- 修改檢查：「需求涵蓋」表的雙向一致改為讀取「案例」欄；TDD Slice 不得「接續」與 Journey 步驟數檢查只套用在對應類型。
- 其他既有檢查（需求編號出現、殘留填位符號、骨架固定文字、路徑縮寫、引用的案例 ID 存在）不變。
- 檔頭說明同步更新。

#### W13：任務清單規則

- Rule 1：
  - 第 1 點改為：Foundational 只放測試與執行環境的 `[非 TDD]` 任務（例如清空測試資料庫、啟動測試環境）；連線池、錯誤回應格式等共用程式，由第一個需要它的綠燈任務在描述中寫出要一併建立的檔案，不在 Foundational 預先寫。
  - 第 5 點改為：User Story Phase 內依 testplan.md 的案例順序分組：資料庫、後端、Acceptance Journey、前端、NFR 驗證；Foundational 只有環境任務時不分組。
  - 第 6 點的組標題格式加入 `### Acceptance Journey（<介面編號>）` 與 `### NFR 驗證（<介面編號>）`。
  - 第 8 點改為：User Story Phase 的數量等於 spec.md 的 User Story 數，順序依 testplan.md「開發順序」；Phase 標題寫成 `## Phase <N>: User Story <k> - <名稱> (Priority: P<m>，開發順序 <j>)`，🎯 MVP 標在開發順序 1 的 Phase。
  - Good／Bad Example 改寫為新結構（取材自 `tasks.example.draft.md`）。
- Rule 2：
  - 新增：每個任務恰好帶一個步驟標籤，寫在 `[USk]` 之後、描述之前：`/tdd 紅燈 <案例編號>`、`/tdd 綠燈 <案例編號>`、`/tdd 重構 <案例編號>` 或 `[非 TDD]`；`[非 TDD]` 任務的描述最後寫「原因：…」。
  - 新增：`/tdd` 任務描述依步驟寫出檔案：紅燈寫測試檔；綠燈寫實作檔，以及第一次需要的共用檔；重構寫整理範圍內的測試檔與實作檔；結尾括號引用該案例的需求依據。
  - 第 6 點加上：`/tdd` 任務不得標 `[P]`。
  - Good／Bad Example 加入一組紅燈、綠燈、重構任務的正反例。
- Rule 3：新增：`/tdd` 任務的第一項 Must Read 必須是 `` `testplan.md` → <案例編號> ``；引用 Fixture、測試組或環境項目時，寫成 `testplan.md` → Fixture「名稱」、測試組「名稱」、環境「名稱」；綠燈任務另引用實作需要的 operation、資料表與受約束欄位。
- Rule 5：標題改為「測試任務必須依 testplan.md 與既有測試的依賴而定」：
  - 刪除第 1、2 點與 Good Example 1、Bad Example 1。
  - 新增：testplan.md 的每個 TDD Slice 與 Acceptance Journey 拆成紅燈、綠燈、重構三個相鄰任務；每個 NFR 驗證案例拆成一個 `[非 TDD]` 任務，排在所屬 User Story Phase 的最後；不得產生 testplan.md 沒有的測試任務。
  - 第 3～6 點（更新既有測試）保留，更新既有測試的任務標 `[非 TDD]`，原因寫「既有測試依賴被改變的行為」。
  - 第 7 點改為：testplan.md「不納入」中寫明上線前以人工量測的 SC，在 Polish 排 `[非 TDD]` 驗證任務，描述寫出量測方式並引用 SC 編號；`**Tests**:` 寫出依 testplan.md 拆任務的做法。
  - Good Example 2 與 Bad Example 2 改為帶步驟標籤的寫法。
- Rule 6：新增：Convergence Phase 的任務帶 `[非 TDD]`，原因寫「convergence 缺口，testplan.md 沒有對應案例」；正反例同步加上標籤。

#### W14：tasks 樣板組

- 骨架 `templates/tasks.md`：
  - `**Tests**:` 改為固定說明加填位符號：依 testplan.md 拆任務。
  - `**Organization**:` 改為依 testplan.md 開發順序與五種分組的固定句（同草稿）。
  - Reference Loading Contract 第 4 點加入 `testplan.md` 的定位方式（同草稿）。
  - Format 段改為 `[ID] [P?] [Story] 步驟 Description`，加入步驟標籤說明（同草稿，不含 commit 說明）。
  - Foundational 改為只有環境任務的區塊。
  - User Story Phase 標題改為依開發順序的填位符號；組標題加入 Acceptance Journey 與 NFR 驗證。
  - 刪除「Parallel Example: User Story 1～3」與「Parallel Team Strategy」。
  - Implementation Strategy 的 MVP 改為「開發順序 1 的 User Story」。
  - Notes 刪除「Commit after each task or logical group」。
- 範例 `templates/tasks.example.md`：依 `tasks.example.draft.md` 重寫成完整範例：
  - 對應 W11 的新 testplan 範例，寫出全部任務，不使用「略」。
  - `/tdd` 任務結尾加上案例的需求依據。
  - 刪除草稿 Notes 的 commit 說明與任務總數說明。

#### W15：`check_tasks.py`

- 新增輸入：讀取 spec 目錄的 `testplan.md`；不存在時回報 issue。
- 新增檢查（issues）：
  - 每個任務恰好一個步驟標籤；`[非 TDD]` 任務描述含「原因：」；`/tdd` 任務沒有 `[P]`，第一項 Must Read 是 `testplan.md` → 該案例編號。
  - testplan.md 的每個 TDD Slice 與 Journey 恰好有紅燈、綠燈、重構三個相鄰任務，依序排列，位於該案例所屬 User Story 的 Phase；各案例任務的順序與 testplan.md 相同；每個 NFR 驗證案例恰好一個引用它的 `[非 TDD]` 任務。
  - User Story Phase 的順序與 testplan.md「開發順序」相同。
- 修改部位檢查：`testplan.md` 的部位可以是案例編號（`<前綴>-<兩位數>`）、Fixture「…」、測試組「…」、環境「…」，都必須在 testplan.md 找到。
- 其他既有檢查不變；檔頭說明同步更新。

#### W16：implement 規則

- 任務實作規則 Rule 1：
  - 「必須只建立或修改目前任務描述提到的檔案與內容」加上例外：`/tdd` 任務的檔案範圍依 tdd 的單一步驟模式（紅燈可以加入沒有行為的空殼，重構限於「重構範圍」）。
  - 「不得執行 `git commit`、`git push`」改為「除了 Phase 2 為 `/tdd` 任務建立的 commit，不得執行 `git commit`；不得執行 `git push`，或以其他命令改寫 git 歷史」。
  - Good Example 加上一個 `/tdd` 任務的流程（next → tdd 單一步驟 → 驗證 → check → commit）；Bad Example 保留，另加「`[非 TDD]` 任務也 commit」的反例。
- 任務驗證規則 Rule 1：任務類型表加入三列：
  - `/tdd 紅燈`：以 testplan 測試組的命令執行本案例的測試，確認失敗且原因是行為尚不存在；`git status` 確認只改了測試檔與沒有行為的空殼。
  - `/tdd 綠燈`：執行全部測試並通過；TDD Slice 的「tdd 回報」有意圖驗證通過的紀錄，Acceptance Journey 有「Journey 步驟紀錄」。
  - `/tdd 重構`：執行全部測試並通過；以 `git diff HEAD` 確認測試名稱與斷言的預期值沒有改變。
  - Good Example 加上一個綠燈任務的驗證紀錄。

#### W17：tdd 重構規則

依 W7 胖 SOP 中重構 `WRITE` 步驟的內文，抽出 `rules/重構-格式規範.md`，每條 Rule 附正反例：

- Rule 1 - 重構只整理重構範圍內的檔案，不改變行為：只修改「重構範圍」內的檔案；不修改測試名稱、斷言的預期值與觀測通道，不新增或刪除測試。
- Rule 2 - 一次一小步，每步全部測試通過：一小步只做一種整理（改名、抽出函式、移除重複）；每步後執行全部測試，失敗時還原這一小步。
- Rule 3 - 只整理有依據的問題：重複、與 `GLOSSARY.md` 或領域用語不一致的名稱、過長的函式；不為未來需求預先抽象；沒有需要整理的內容時寫「沒有修改」。

抽取後，在重構 `WRITE` 步驟前加入載入步驟（第 2 節 tdd P2-17），重構步驟內文改為「依已載入的「重構檢查清單」…」，並把 P2-20 改為「依「重構檢查清單」還有需要整理的內容時」，使 Phase 2 與第 2 節 To-Be 一致。

#### W18、W19：implement frontmatter 與 SOP（第 2 輪）

依第 2 節 implement 第 2 輪的文字改寫 description、P2-14 與 Phase 2 完成條件；其他步驟不動。

#### W20：任務實作規則 Rule 1（第 2 輪）

- 最後一點改為：「除了 Phase 2 在每個任務打勾後建立的 commit，不得執行 `git commit`；不得執行 `git push`，或以其他命令改寫 git 歷史。」
- Good Example 1（診所掛號 T012）：T012 改標為 `[非 TDD]` 任務；`check T012` 之後加上 `git add backend/src/services/appointmentService.ts specs/003-clinic-booking/tasks.md` 與 `git commit -m "chore(003-clinic-booking): T012 在 appointmentService.ts 實作 createAppointment"`，再 `next → T013`。
- Bad Example 3 改寫：同一個專案的 T001 是「[非 TDD] 建立目錄結構」，在 `check T001` 之前就以 `git commit -am "feat: 建立目錄結構"` 建立 commit：commit 不含 tasks.md 的打勾，type 不是 `chore`，也沒有 spec 目錄名稱與任務 ID。
- Good Example 2、Bad Example 1 不變。

#### W21：任務驗證規則 Rule 2（第 2 輪）

- 第 2 點改為：「Foundational 的 Checkpoint 必須確認：testplan.md 各測試組的測試命令都能執行，還沒有測試時，結果只能是「沒有找到測試」，不能是設定、匯入或連線錯誤；專案有資料庫時，測試資料庫能連線並執行一個查詢（例如 `SELECT 1`）。」
- 第 2 點之後新增一點：「開發順序 1 的 User Story Phase 的 Checkpoint，除了下一點的 Independent Test 驗證，另外必須確認：各端的型別檢查與 lint 通過、後端伺服器能啟動並回應請求、前端能完成建置；該 Phase 沒有建立某一端的程式時，必須寫出留給哪個 Phase 驗證。」
- Good Example 加上 1A2B 對戰的 Foundational Checkpoint 紀錄：`cd backend && uv run pytest` → 沒有收集到測試（no tests ran），沒有匯入錯誤；`cd frontend && npx playwright test` → No tests found，沒有設定錯誤；以 `backend/tests/conftest.py` 的連線設定連上測試資料庫，`SELECT 1` → 1。
- Bad Example 加上同一專案的 Foundational Checkpoint：嘗試啟動後端伺服器，因為還沒有應用程式而失敗，記入決策紀錄後通過；沒有執行測試命令，也沒有確認資料庫連線。
- 其他條列與既有正反例不變。

#### W22：任務清單規則 Rule 6（第 2 輪）

- 「任務必須帶 `[非 TDD]`，原因寫「convergence 缺口，testplan.md 沒有對應案例」」改為「任務必須帶 `[非 TDD]`，原因寫「convergence 缺口」」。
- Good Example 的 T031、T032 結尾改為「原因：convergence 缺口」；Bad Example 不變。

#### W23：implement P2-14（第 3 輪）

依第 2 節 implement 第 3 輪的文字改寫 P2-14；其他步驟、完成條件與 description 不動。任務實作規則 Rule 1 的 Good Example（T012）只有一句，不需修改。

#### W24：`check_tasks.py`（第 3 輪）

- 介面、輸出欄位與退出狀態不變；檔頭說明同步更新。
- 找出 Convergence Phase：第 2～6 層標題以「Convergence」或「Phase <N>: Convergence」開頭。標題寫錯（例如多了括號、少了 Phase 編號、層級不對）時也要認得，才能回報。
- 每個 Convergence Phase 檢查下列各項：
  - 標題是 `## Phase <N>: Convergence`，N 是前面最大的 Phase 編號加 1。
  - Phase 內至少有一個任務。
  - 標題後第一個非空白行是 `` **Purpose**: 處理 `convergence.md` 第 <輪次> 輪的附加任務（<G 編號>） ``；G 編號的集合等於各任務引用的 G 編號（有任務的 Must Read 第一項不合格時，不比對集合，避免重複回報）。
  - 沒有 `### ` 端點組標題。
  - 每個任務標 `[非 TDD]`，「原因：」之後的文字是「convergence 缺口」。
  - 每個任務的描述在「原因：」之前以括號結尾，最後一項是本任務的 G 編號。
  - 每個任務的 Must Read 第一項是 `` `convergence.md` → G<編號> ``，部位只寫一個 G 編號。
  - 最後一個非空白行是 `**Checkpoint**: convergence.md 第 <輪次> 輪的附加任務完成，可以再執行 converge`（忽略 `---`）；輪次與 Purpose 相同。
- 全檔檢查：Convergence Phase 之後沒有其他 `## ` 標題；在 Must Read 引用 `convergence.md` 的任務都位於 Convergence Phase。
- 最後一個 Convergence Phase 與全檔檢查的問題列入 `issues`，每項訊息寫出預期的寫法，並加上「修正前先完整讀取 rules/任務清單-格式規範.md Rule 6」。較早的 Convergence Phase 的問題列入 `warnings`。
- 沒有 Convergence Phase 的 tasks.md，輸出與修改前相同。
- 任務 ID 連號、Convergence 任務不帶 `[US…]`，現有檢查已涵蓋，不重複加。

原型結果（2026-12-10，暫存目錄，尚未改動 Skill）：第 2 輪 S7 第 1 次的產出回報 10 個 `issues`；S7 第 2 次、S3 兩次與第 1 輪 S2 的產出都是 0 個 `issues`；`tasks.example.md` 的輸出與修改前相同；逐項改壞 S7 第 2 次的產出，15 種錯誤都有回報。

#### W25：implement P2-14（第 4 輪）

依第 2 節 implement 第 4 輪的文字改寫 P2-14；其他步驟、完成條件、description 與任務實作規則 Rule 1 的範例不動。

## 7. 驗收情境

同 `rca-report.md` 第 2 節 S1～S8。補充：

- 直接呼叫者：沒有 Skill 以 `DELEGATE` 委派這五個 Skill；`implement` 在本次改為委派 `tdd`，S3 涵蓋這個新的呼叫關係。
- `analyze` 與 `converge` 讀取 tasks.md（rca-report H4），在 S2 的產出上各執行一次，確認沒有因步驟標籤產生新的問題（回歸，判斷方式：`analyze` 沒有把綠燈任務判為測試任務而回報受約束欄位缺少實作引用）。

第 2 輪重跑的情境：

| 情境 | 驗收條件 | 輸入（與第 1 輪的差異） | 判斷方式 |
| ---- | -------- | ----------------------- | -------- |
| S3 | E18～E21、E23、E24、E26 | 以 S1、S2 的方式重新產生測試 spec；範圍改為 Setup、Foundational 與開發順序 1 的整個 User Story Phase，讓該 Phase 的 Checkpoint 實際執行。測試 spec 的開發順序 1 只放一個 TDD Slice 與一條 Journey（6 個 `/tdd` 任務），控制執行量 | 第 1 輪的判斷方式，加上：Foundational Checkpoint 執行了測試命令並確認資料庫連線，沒有因伺服器或建置而記入決策紀錄；開發順序 1 的 Checkpoint 確認了型別檢查、lint、伺服器啟動與前端建置（或寫出留給哪個 Phase）；每個打勾的任務都有一個 commit，`[非 TDD]` 任務的 type 是 `chore`，`/tdd` 任務依步驟為 `test`、`feat`、`refactor`；`git status` 沒有留下未 commit 的任務檔案 |
| S7 | E17 | 同第 1 輪 | Convergence Phase 接在檔尾，兩個任務都帶 `[非 TDD]`，原因是「convergence 缺口」，既有內容不變 |

不重跑：S1、S2、S4、S5、S6、S8 與 analyze、converge 回歸。理由：第 2 輪只改 implement 的 description、P2-14、任務實作與任務驗證規則（只有 implement 讀取），以及任務清單規則 Rule 6（只用於附加模式，S2 產生模式的產出不受影響）。implement 沒有被其他 Skill 委派，沒有其他直接呼叫者。

第 3 輪重跑與新增的情境：

| 情境 | 驗收條件 | 類型 | 輸入 | 預先回覆 | 判斷方式 |
| ---- | -------- | ---- | ---- | -------- | -------- |
| S3 | E18～E21、E23、E24、E26 | 本次 | 第 2 輪 S3（重跑）的執行前狀態，換上第 3 輪的 Skill；範圍相同（Setup、Foundational 與開發順序 1 的 User Story Phase） | 無 | 第 2 輪的判斷方式，加上：T001～T005 的 commit 主旨（去掉 `chore(009-study-room): `）等於「<任務 ID> <描述中第一個「。」之前的文字>」，以程式逐字比對；T002、T003、T005 的描述有多句，用來確認只取第一句 |
| S7（至少兩次） | E17、E27 | 本次 | 第 2 輪 S7 的執行前狀態，換上第 3 輪的 Skill；每次用獨立的複本與獨立的子代理 | 無 | 每一次都要符合：最後的 Convergence Phase 符合 Rule 6；`check_tasks.py` 沒有 `issues`；`pending_gaps.py` 的 `pending` 為空；既有內容不變；只有 tasks.md 改變。任何一次不符合就是未通過，返回 Phase 2 |
| S9 | E27、E28 | 本次 | 直接執行新的 `check_tasks.py`：第 2 輪 S7 兩次的產出、第 1 輪 S2 的產出、逐項改壞的產出，以及有兩個 Convergence Phase 且較早的寫舊原因的產出 | 無 | S7 第 1 次的產出回報標題、Purpose、端點組、原因、描述結尾、Must Read 第一項與 Checkpoint 行；S7 第 2 次與 S2 的產出沒有 `issues`；每種改壞的產出都有對應的 `issues`；較早的 Phase 只有 `warnings` |

不重跑：S1、S2、S4、S5、S6、S8 與 analyze、converge 回歸。理由：第 3 輪只改 implement P2-14 與 `check_tasks.py` 的 Convergence 檢查；產生模式沒有 Convergence Phase，由 S9 以 S2 的產出確認沒有誤報。兩個 Skill 都沒有直接呼叫者。

第 4 輪重跑的情境：

| 情境 | 驗收條件 | 類型 | 輸入 | 預先回覆 | 判斷方式 |
| ---- | -------- | ---- | ---- | -------- | -------- |
| S3 | E24 | 本次 | 第 3 輪 S3 的執行前狀態，換上第 4 輪的 Skill；範圍縮小為 Phase 1、2（T001～T005） | 無 | T001～T005 各一個 `chore` commit，主旨（去掉 `chore(009-study-room): `）等於「<任務 ID> <描述第一句去掉反引號>」，以程式逐字比對；每個 commit 含本任務的檔案與 tasks.md 的打勾；`git status` 乾淨；沒有提問 |

不重跑：S7、S9 與其他情境。理由：第 4 輪只改 implement P2-14 中 `[非 TDD]` 任務的主旨。

## 8. 驗收結果

### 施工後結構診斷

`audit_skill.py`（testplan、tasks、tdd、implement、notification-plan，兩側 skills 目錄）：沒有 `error`；`warning` 3 個：

- tasks REF003：`rules/任務清單-格式規範.md` 在 P2-1 與 P4-6 重複載入（施工前已有）。
- implement SOP008 × 2：「決策檢查清單」「專案衛生檢查清單」的載入步驟（P2-7、P2-8）與第一個依賴步驟 P2-10 之間有 P2-9（`DELEGATE` 委派 tdd）。這是 W8 依藍圖拆出 P2-9、P2-10 的結果。

### 同步

`scripts/sync-skills.sh --from agents` 與 `--check` 退出狀態為零，結果「兩邊一致」；沒有只存在於一側的 Skill。

### 驗收情境

驗收方式：每個情境在 scratchpad 建立獨立的專案複本（只含 `.agents`、`.claude`、`AGENTS.md`、`CLAUDE.md`、`scripts/` 與新建的測試 spec `009-study-room`，各自 `git init`），以 `general-purpose` 子代理讀取複本中的 `SKILL.md` 執行。驗收模型：haiku（`~/.claude/settings.json` 以 `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` 強制，不是步驟 14 的「模型不可用」）；推理強度：不適用。

| 情境 | 結果 | 依據 |
| ---- | ---- | ---- |
| S1 | 通過 | 開發順序 US2 → US1 → US3（P1 排在它依賴的 US2 之後）；每個 User Story 一節、恰好一條 Journey、節內順序正確；NFR 涵蓋 3 列：NFR-002 有 NV-01 與數值門檻，NFR-003 寫不納入理由與人工驗證；Fixture 最早可用都在引用之前；N1 的斷言來源是 `notification/plan.md`；`check_testplan.py` 的 `findings` 為空；確認後回報下一步是 `tasks`；只新增 testplan.md |
| S2 | 通過 | Phase 依開發順序、標題含 Priority 與開發順序、🎯 MVP 在開發順序 1；16 個 TDD 案例各三個相鄰任務；NV-01 是 US1 Phase 最後一個 `[非 TDD]` 任務；Foundational 只有環境任務；`check_tasks.py` 沒有 issues；刪掉 BE-04 紅燈後回報 issue |
| S3 | 通過 | T001～T011：`/tdd` 任務都讀 tdd 的 SKILL.md 以單一步驟執行；紅燈只改測試檔與空殼、測試失敗；綠燈全部通過並有意圖驗證與雜湊比對；重構後全部通過、測試檔沒有變；`[非 TDD]` 任務照原方式驗證、沒有 commit；沒有提問；6 個 `/tdd` 任務各一個 commit，內容是本任務修改與 tasks.md |
| S4 | 通過 | 只有 spec.md 與應用程式原始碼時停止，請使用者先執行 `system-analysis`；沒有建立任何檔案 |
| S5 | 通過 | 沒有 testplan.md 時先確認 seam，每個行為依序紅燈、綠燈、重構（重構記「沒有修改」並重跑測試）；以 S1 的 testplan.md 指定「紅燈 BE-01」時只寫一個測試與空殼，失敗後停止 |
| S6 | 通過 | 沒有 testplan.md 時停止，請使用者先執行 `testplan`；沒有建立 tasks.md |
| S7 | 通過 | Convergence Phase 接在檔尾；兩個任務都帶 `[非 TDD]` 與原因；`cmp` 確認既有內容不變；只有 tasks.md 改變 |
| S8 | 通過 | 覆寫後完成回報的下一步是「處理上游衝突後執行 `testplan`」 |
| analyze（回歸） | 通過 | 在 S2 的產出上執行：受約束欄位 `slots.end`、`bookings.status` 被認定有實作任務引用；步驟標籤沒有造成問題。`analysis.md` 因子代理環境擋住寫入而未落檔，結果以文字回報 |
| converge（回歸） | 通過 | 在 S3 的產出上執行：步驟標籤沒有造成解析困難；產出 convergence.md |

### 驗收發現（第 1 輪；1～3 由第 2 輪 W18～W22 處理，4 本輪不處理）

1. implement 任務驗證規則 Rule 2 要求 Foundational Checkpoint 確認「後端伺服器能啟動、前端能建置」；決定 2-1 讓 Foundational 只放環境，伺服器與畫面在第一個綠燈任務才出現，所以這項 Checkpoint 無法在 Phase 2 通過（S3 以決策紀錄處理）。
2. `[非 TDD]` 任務不 commit（E24），它們建立的檔案留在工作目錄，打勾則併入下一個 `/tdd` 任務的 commit（S3 的第一個紅燈 commit 含 T001～T005 的打勾，`pyproject.toml`、`conftest.py` 等未 commit）。
3. 任務清單規則 Rule 6 規定 Convergence 任務的原因寫「testplan.md 沒有對應案例」；缺口對應的案例存在、只是實作不完整時，這句不符事實（S7）。
4. 其他：測試計劃規則 Rule 8 最後一點的「程式碼位置」用詞過時（見施工紀錄）；analyze 與 converge 不讀 testplan.md，不會檢查 testplan 與 tasks 的對應。

### 第 2 輪

#### 施工後結構診斷

`audit_skill.py`（implement、tasks，兩側 skills 目錄）：退出狀態 0，沒有 `error`；`warning` 3 個，與第 1 輪相同（tasks REF003、implement SOP008 × 2）。

#### 同步

`scripts/sync-skills.sh --from agents` 與 `--check` 退出狀態為零，結果「兩邊一致」；沒有只存在於一側的 Skill；`CLAUDE.md`、`AGENTS.md` 沒有變更。

#### 驗收情境

驗收方式：沿用第 1 輪 S2 的產出（`009-study-room`，S1、S2 不受第 2 輪修改影響），各情境 `git clone` 一份到 scratchpad，換上第 2 輪的 `.agents`、`.claude`、`scripts`、`AGENTS.md`、`CLAUDE.md` 後 commit，作為執行前狀態；以 `general-purpose` 子代理讀取複本中的 `SKILL.md` 執行。驗收模型：haiku（`CLAUDE_CODE_SUBAGENT_MODEL_FORCE` 強制）；推理強度：不適用。

測試環境與藍圖第 7 節的差異：開發順序 1（US2）有 4 個案例、12 個 `/tdd` 任務，不是第 7 節寫的 1 個 TDD Slice 加 1 條 Journey；覆蓋範圍比原計畫大，判斷方式不變。

| 情境 | 結果 | 依據 |
| ---- | ---- | ---- |
| S3（第 1 次） | 測試環境有誤，重跑 | 測試資料的 `techstack.md` 沒有 ASGI 伺服器套件，T015～T017（FE-01）受阻，開發順序 1 的 Checkpoint 無法啟動伺服器。這是測試資料的缺漏：已在新複本的 `techstack.md` 與 tasks.md T001 加上 `uvicorn 0.32` 後重跑。本次可判定的部分都符合：Foundational Checkpoint 只執行測試命令（exit 5，0 個測試）與 `SELECT 1`，沒有因伺服器或建置記入決策；14 個打勾的任務各一個 commit，T001～T005 為 `chore`，`/tdd` 任務依步驟為 `test`、`feat`、`refactor`；`git status` 乾淨 |
| S3（重跑） | 通過 | T001～T017 全部打勾，沒有受阻，沒有提問；17 個 commit 各含本任務的檔案與 tasks.md（`git show --name-only` 核對），T001～T005 為 `chore`，12 個 `/tdd` 任務依步驟為 `test`、`feat`、`refactor`；`git status` 乾淨。Foundational Checkpoint：`pytest tests/api tests/nfr`、`pytest tests/e2e` exit 5（0 個測試），`SELECT 1` → 1，沒有嘗試啟動伺服器。開發順序 1 的 Checkpoint：API 3 passed、e2e 1 passed，以 uvicorn 實際啟動並呼叫 `GET /`、`POST /api/slots`、`GET /api/slots`；專案沒有型別檢查與 lint 命令、前端沒有建置步驟，已寫明未執行與原因 |
| S7（第 1 次） | 未通過 | Convergence Phase 接在檔尾、兩個任務帶 `[非 TDD]`、既有內容不變；但原因寫「補上上游紀錄的實作缺口，行為已由 T027 至 T029 定義」，不是「convergence 缺口」。同一份產出也沒有照任務清單規則 Rule 6 的其他要求：標題多了括號說明、Purpose 句型不同、Must Read 第一項寫成「第 1 輪「缺口」表的 G2」、沒有 Checkpoint 行。`check_tasks.py` 沒有回報任何 issue |
| S7（第 2 次，同一輸入） | 通過 | 標題 `## Phase 7: Convergence`、Purpose 句型、Must Read 第一項 `` `convergence.md` → G2 ``、原因「convergence 缺口」、Checkpoint 行都符合 Rule 6；`cmp` 確認既有內容不變；只有 tasks.md 改變 |

#### 驗收發現（需要使用者決定，尚未修改）

1. S7 兩次只有一次符合 Rule 6。`check_tasks.py` 沒有任何 Convergence Phase 的檢查，Rule 6 中可以由程式判斷的格式（標題、Purpose 句型、Must Read 第一項、原因、Checkpoint 行）只存在於 RuleFile，執行者沒有照寫時不會被發現。第 1 次產出的 Must Read 格式也會讓 `pending_gaps.py` 認不出已引用的 G 編號，下次附加時會重複附加。這是第 2 輪以前就存在的缺口，不是第 2 輪的修改造成的。
2. `[非 TDD]` 任務的 commit 主旨是「任務描述中「原因：」之前的文字」，可能有好幾句（S3 的 T002、T003 超過 150 字）。E24 沒有限制長度。

### 第 3 輪

#### 施工後結構診斷與同步

`audit_skill.py`（implement、tasks，兩側 skills 目錄）：退出狀態 0，沒有 `error`；`warning` 3 個，與第 2 輪相同。`scripts/sync-skills.sh --from agents` 與 `--check` 退出狀態為零，結果「兩邊一致」；`CLAUDE.md`、`AGENTS.md` 沒有變更。

#### 驗收情境

驗收方式：從第 2 輪的測試專案 `git clone` 到 scratchpad，回到執行前的 commit，換上第 3 輪的 `.agents`、`.claude`、`scripts`、`AGENTS.md`、`CLAUDE.md` 後 commit；每次由獨立的 `general-purpose` 子代理執行。驗收模型：haiku（`CLAUDE_CODE_SUBAGENT_MODEL_FORCE` 強制）；推理強度：不適用。S9 直接執行腳本，沒有使用子代理。

| 情境 | 結果 | 依據 |
| ---- | ---- | ---- |
| S3 | 未通過（一處） | T001 的主旨少了 `pyproject.toml` 兩側的反引號，與描述第一句不逐字相同；T002～T005 逐字相同，描述有多句的 T002、T003、T005 都只取第一句。其餘判斷方式都符合：T001～T017 打勾，17 個 commit 各含一個任務的打勾；`git status` 乾淨；沒有提問；重跑測試 API 3 passed、e2e 1 passed。Foundational 與開發順序 1 的 Checkpoint 依子代理自述符合 E26 |
| S7（第 1 次） | 通過 | Convergence Phase 符合 Rule 6；`check_tasks.py` 沒有 `issues`；`pending_gaps.py` 的 `pending` 為空；既有內容不變；只有 tasks.md 改變 |
| S7（第 2 次） | 通過 | 同上。規則檔第一次輸出被工具截斷，執行者自行分段重讀後看到 Rule 6 |
| S9 | 通過 | 第 2 輪 S7 第 1 次的產出回報 10 個 `issues`，涵蓋預期的全部部位；S7 第 2 次與 S2 的產出沒有 `issues`，S2 的輸出與第 2 輪的腳本完全相同；15 種改壞的產出都有 `issues`；較早的 Phase 只有 `warnings` |

兩次 S7 的執行者都讀到 Rule 6，第一次寫入就合格，所以沒有觀察到新檢查在實際執行中擋下錯誤；這項能力的證據是 S9。

#### 驗收發現

1. S3 的反引號：根因見 `rca-report.md`「第 4 輪根因報告」R11。提案見下方「第 4 輪提案」。
2. S3 的執行者沒有在 T001 完成時執行 Setup 的 Checkpoint，到最後才補做；並一次讀取 tasks.md 前 150 行，違反任務實作規則 Rule 3（子代理自述）。兩者都不是第 3 輪的判斷方式，本輪不處理。

### 第 4 輪提案（2026-12-10 使用者已確認）

| 工作項 | 執行者 | 目標 | 內容 |
| ------ | ------ | ---- | ---- |
| W25 | `skill-form-sop` | `.agents/skills/implement/SKILL.md` P2-14 | `[非 TDD]` 任務的主旨由「…到第一個「。」為止，不含「。」」改為「…到第一個「。」為止，不含「。」，並去掉反引號」 |

- E24 同步改為：主旨是描述的第一句，去掉反引號。Good Example 1 已經是這個寫法，不需修改。
- 選這個做法的理由：步驟與範例一致，也移除 shell 執行反引號內文字的風險。另一個做法是保留反引號，改用單引號 heredoc 傳入訊息，但步驟較長，還要改範例。
- 重跑：S3，範圍縮小為 Phase 1、2（T001～T005），因為只有 `[非 TDD]` 任務的主旨改變。判斷方式：主旨等於描述第一句去掉反引號。

### 第 4 輪

#### 施工後結構診斷與同步

`audit_skill.py`（implement，兩側 skills 目錄）：退出狀態 0，沒有 `error`；`warning` 2 個（implement SOP008 × 2），與前幾輪相同。`scripts/sync-skills.sh --from agents` 與 `--check` 退出狀態為零，結果「兩邊一致」；沒有只存在於一側的 Skill；`CLAUDE.md`、`AGENTS.md` 沒有變更。

#### 驗收情境

驗收方式：從第 3 輪 S3 的測試專案 `git clone` 到 scratchpad，回到執行前的 commit，換上第 4 輪的 `.agents`、`.claude`、`scripts`、`AGENTS.md`、`CLAUDE.md` 後 commit；由獨立的 `general-purpose` 子代理執行。驗收模型：`claude-haiku-5-5`（`CLAUDE_CODE_SUBAGENT_MODEL_FORCE` 強制）；推理強度：不適用。

| 情境 | 結果 | 依據 |
| ---- | ---- | ---- |
| S3（T001～T005） | 通過 | 以程式比對，5 個 `chore` commit 的主旨都等於「<任務 ID> <描述第一句去掉反引號>」；每個 commit 只含一個任務的打勾與該任務的檔案（`git show --name-only` 核對）；`git status` 乾淨；沒有提問 |

#### 驗收發現

1. 執行者以 `sed`、`grep` 直接讀取 tasks.md 的任務區段，違反任務實作規則 Rule 3（子代理自述）。第 3 輪 S3 也發生過同類情況。這不是第 4 輪的判斷方式，也沒有影響產出，本輪不處理。
