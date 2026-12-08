# 工程藍圖：tdd－採用 testplan.md 的 Seams 與案例

- 模式：優化
- 紀錄目錄：`specs/skill-engineering/03-tdd-採用testplan案例/`
- 根因報告：`rca-report.md`（R1～R5，使用者已確認）
- 確認紀錄：驗收後使用者確認 R6 並採用選項 B（新增 E14、W4）。使用者於 Phase 4 回覆「確認 tdd 工程藍圖：Rule 5 新增「Journey 的 Act 與 Assert 依步驟交替並標步驟編號」也同意。請進入 Phase 5 施工與驗收。」，同意全部施工工作項與 3 個改寫型刪除項目；推定的 E8～E13 已於根因報告確認

## 1. 驗收條件

| 編號 | 驗收條件 | 來源 | 適用範圍 |
| ---- | -------- | ---- | -------- |
| E1 | 目標 spec 目錄有 testplan.md 時，不向使用者展示 seam 清單請求確認，直接開始第一個案例的 red → green；採用的 seam 就是 testplan.md「Seams」各表列出的 seam | 本次 | 通用 |
| E2 | 有 testplan.md 時，每個案例對應一個測試，依測試組順序、組內依案例編號逐一 red → green；不為 testplan.md 沒有的行為新增測試，也不跳過尚未完成的案例 | 本次 | 通用 |
| E3 | 依案例寫成的測試：`Arrange` 依 Fixtures 表建立「前置條件」引用的 Fixture；`Act` 使用「輸入」的具體值；`Assert` 依「觀測通道」檢查「預期輸出」與「必須不變」，斷言值與案例原文相同 | 本次 | 通用 |
| E4 | 每個案例的回報同時列出「預期 Red」與實際 red 輸出的失敗原因 | 本次 | 通用 |
| E5 | 沒有 testplan.md 時照原流程列出 seam 清單並請使用者確認；未明確確認前不建立或修改任何測試檔與實作檔 | 本次 | 通用 |
| E6 | 每個新增的測試都先失敗、後通過；最後全部測試通過，並回報每個測試的 red 與 green 結果 | 既有 | 通用 |
| E7 | 測試只透過公開介面驗證、預期值來自獨立來源、名稱描述行為、以 3A 區段註解分段；mock 只用在系統邊界 | 既有 | 通用 |
| E8 | 有 testplan.md 時，執行測試使用案例所屬測試組在「測試組」表的「測試命令」 | 推定（已確認） | 通用 |
| E9 | Acceptance Journey 案例寫成一個測試，依「預期輸出」的步驟順序斷言；green 每次只實作讓目前第一個失敗步驟通過的程式，直到整個測試通過 | 推定（已確認） | 通用 |
| E10 | 依案例寫成的測試，名稱以案例編號開頭、後接案例名稱；再次執行時從第一個還沒有對應測試的案例開始 | 推定（已確認） | 通用 |
| E11 | 實際 red 與「預期 Red」不同時，先依案例欄位檢查測試；測試符合案例時在回報標出差異並繼續 | 推定（已確認） | 通用 |
| E12 | 沒有指定 spec 目錄且有兩份以上 testplan.md 時，列出路徑請使用者選擇；未回覆時停止，不建立或修改任何檔案 | 推定（已確認） | 通用 |
| E13 | `tdd` 不修改 testplan.md | 推定（已確認） | 通用 |
| E14 | 測試引用的名稱在實作中還不存在時，red 前只在實作加入同名、沒有行為的空殼（空類別，或只拋出 `NotImplementedError` 的函式），重跑後以這次的失敗判定 red 並對照「預期 Red」 | 本次（驗收後追加，R6） | 通用 |

## 2. To-Be SOP

````markdown
---
name: tdd
description: 以測試驅動開發（TDD）實作功能或修 bug 時使用；spec 目錄有 testplan Skill 產出的 testplan.md 時，直接採用其 Seams，依案例編號逐一以案例的前置條件、輸入、預期輸出與預期 Red 寫測試並 red → green；沒有 testplan.md 時，先與使用者確認要測試的 seam，再以一次一個測試的 red → green 垂直切片循環實作。產出只透過公開介面驗證行為的測試。使用者要求先寫測試（test-first）、提到 TDD、red-green-refactor、integration tests，或要依 testplan.md 開發時，必須使用此 Skill。還沒有 testplan.md、要先規劃測試案例時改用 testplan。
---

# SOP

## Phase 1 -- 確認測試 seam

1. `READ` 使用者需求、相關程式碼與既有測試，以及專案根目錄的 `GLOSSARY.md`（若存在）與本次修改範圍相關的 ADR（若存在），建立「專案現況」；使用者指定 spec 目錄時讀取該目錄的 `testplan.md`（若存在），沒有指定時以 `ls specs/*/testplan.md` 列出專案中的 testplan.md，只有一份時讀取該份，建立「測試計劃」。
2. `CHECK` 有「測試計劃」時，以其「Seams」各表列出的 seam 作為 seam 清單，不向使用者確認，進入 Phase 2；沒有指定 spec 目錄且列出兩份以上 testplan.md 時進入步驟 3；沒有 testplan.md 時進入步驟 5。
3. `WRITE` 列出這些 testplan.md 的路徑，請使用者選擇要採用的一份。
4. `CHECK` 使用者回覆：選定時讀取該份 testplan.md 建立「測試計劃」並返回步驟 2；未回覆時停止執行，不建立或修改任何測試檔與實作檔。
5. `READ` seam 所在介面的形狀有疑問時（模組深度、seam 位置或介面應暴露的內容），載入 `codebase-design` Skill 作為用語參考，建立「介面設計用語」；只參考用語，不執行其流程。
6. `READ` 選定 seam 時，讀取 `rules/Seam-格式規範.md` 的所有 Rule，建立 seam 檢查清單。
7. `THINK` 依「專案現況」、已載入的 seam 檢查清單與「介面設計用語」（若有），列出本次要測試的 seam 清單，以及每個 seam 依序要驗證的行為。
8. `CHECK` 逐條驗證 seam 檢查清單；未通過時修正 seam 清單。
9. `WRITE` 向使用者展示 seam 清單並請求明確確認。
10. `CHECK` 使用者回覆；要求修改時返回步驟 7，未明確確認時停止執行，不建立或修改任何測試檔與實作檔。

完成條件：有「測試計劃」時已採用其 Seams 作為 seam 清單，沒有時使用者已明確確認 seam 清單；兩種情況都尚未建立或修改任何測試檔與實作檔。

## Phase 2 -- red → green 循環

1. `THINK` 有「測試計劃」時，依測試組順序、組內依案例編號，選出第一個在既有測試名稱中找不到其案例編號的案例，作為本循環的測試目標；沒有時，從已確認的 seam 清單選出下一個尚未驗證的行為，作為本循環唯一的測試目標。
2. `READ` 撰寫測試時，讀取 `rules/測試撰寫-格式規範.md` 的所有 Rule，建立測試撰寫檢查清單。
3. `READ` 撰寫測試或實作時，讀取 `rules/Mock-格式規範.md` 的所有 Rule，建立 mock 檢查清單。
4. `WRITE` 依已載入的測試撰寫檢查清單與 mock 檢查清單（有「測試計劃」時另依本循環案例的欄位與「Fixtures」表），為本循環的測試目標撰寫一個測試。
5. `CHECK` 逐條驗證測試撰寫檢查清單與 mock 檢查清單；未通過時修正測試。
6. `DELEGATE` 以專案的測試命令（有「測試計劃」時使用本循環案例所屬測試組在「測試組」表的「測試命令」）執行新測試，取得「red 輸出」。
7. `CHECK` 「red 輸出」顯示新測試失敗，且失敗原因是測試目標的行為尚不存在（失敗表現符合案例的「預期 Red」時也視為行為尚不存在）；失敗原因是測試引用的名稱在實作中還不存在時，只在實作加入同名、沒有行為的空殼（空類別，或只拋出 `NotImplementedError` 的函式）後返回步驟 6，以重跑的結果判定；因語法、匯入或設定錯誤失敗時返回步驟 4 修正測試；測試意外通過時向使用者回報該行為已存在，並返回步驟 1。有「測試計劃」且失敗表現與「預期 Red」不同時，依案例欄位檢查測試：測試不符合案例時返回步驟 4，符合時記下差異並繼續，不修改 testplan.md。
8. `WRITE` 依已載入的 mock 檢查清單，只寫讓新測試通過所需的最少實作（Acceptance Journey 案例只寫讓目前第一個失敗步驟通過的最少實作）；不預先實作後續測試的行為，不做與通過新測試無關的重構（重構留給 `code-review`）。
9. `DELEGATE` 以步驟 6 的測試命令執行全部測試，取得「green 輸出」。
10. `CHECK` 「green 輸出」顯示全部測試通過；未通過時返回步驟 8 修正實作（Acceptance Journey 案例的失敗位置移到後面的步驟時，返回步驟 8 實作下一個步驟）；還有尚未完成的案例或尚未驗證的行為時返回步驟 1。
11. `WRITE` 向使用者回報每個新增的測試，以及各自的 red 與 green 結果；有「測試計劃」時另列出每個案例的編號、「預期 Red」、實際失敗原因與兩者的差異，以及尚未完成的案例。

完成條件：每個測試目標（有「測試計劃」時為每個案例，沒有時為已確認 seam 清單中的每個行為）都有一個先失敗、後通過的測試，全部測試通過，且已回報結果。
````

## 3. 差異表

### 刪除

| 元素 | 位置 | 理由 |
| ---- | ---- | ---- |
| description 的「先與使用者確認要測試的 seam」作為無條件描述 | frontmatter | 與 E1 矛盾（R5）；改寫為有、沒有 testplan.md 兩種情況 |
| P1 完成條件的「使用者已明確確認 seam 清單」作為唯一條件 | Phase 1 完成條件 | 與 E1 矛盾（R1）；改寫為兩種情況 |
| Rule 4 第 1 條的無例外適用 | `rules/測試撰寫-格式規範.md` Rule 4 | 與 E9 衝突（R3）；改寫為 Journey 例外 |

### 修改、合併、改換存放位置與新增

| 元素 | 動作 | 內容 | 追溯 |
| ---- | ---- | ---- | ---- |
| frontmatter `description` | 修改 | 寫出兩種情況；加入「依 testplan.md 開發」觸發詞與「改用 testplan」分流 | R5、E1、E5 |
| P1-1 | 修改 | 加讀目標 testplan.md，建立「測試計劃」 | R1、E1、E12；C2。用改寫而不是新增：原步驟已是 Phase 1 的讀取步驟 |
| P1-2（新增） | 新增 | 有「測試計劃」時採用 Seams 並進入 Phase 2；分流到選擇或原流程 | R1、E1、E5、E12；C4。新增理由：分支屬於 SOP 流程，原步驟都在「自行列出 seam」之後，改寫無法放入分支 |
| P1-3、P1-4（新增） | 新增 | 多份 testplan.md 時請使用者選擇，未回覆時停止 | E12；C3。新增理由：確認閘門需要 WRITE 與 CHECK 兩步，原有閘門（P1-9、P1-10）確認的是 seam 清單，不能共用 |
| P1-10（As-Is P1-7） | 修改 | 返回步驟編號改為 7 | 步驟順延 |
| Phase 1 完成條件 | 修改 | 兩種情況 | R1、E1、E5 |
| P2-1 | 修改 | 有「測試計劃」時依測試組與案例編號選第一個沒有對應測試的案例 | R2、E2、E10；C10 |
| P2-4 | 修改 | 加入「依本循環案例的欄位與 Fixtures 表」 | R2、E3；引用 C17 |
| P2-6、P2-9 | 修改 | 測試命令來源 | R2、E8；C21 |
| P2-7 | 修改 | 預期 Red 對照、差異處理、不修改 testplan.md；受測名稱還不存在時先加空殼再重跑 | R2、R6、E4、E11、E13、E14；C22、C23、C27 |
| P2-8 | 修改 | Journey 只實作目前第一個失敗步驟 | R3、E9；C24 |
| P2-10 | 修改 | Journey 失敗位置移後時繼續實作；返回步驟 1 的條件加入案例 | R3、E9、E2；C25 |
| P2-11 | 修改 | 回報加入案例編號、預期 Red 對照與尚未完成的案例 | R2、E4、E10；C26 |
| Phase 2 完成條件 | 修改 | 測試目標分兩種情況 | E2、E6 |
| Rule 3 | 修改 | 新增：依案例的測試名稱以案例編號開頭；新增 Good／Bad Example 2 | R4、E10；C14 |
| Rule 4 | 修改 | 標題與條列加入 Journey：一個測試、依步驟順序斷言；新增 Good／Bad Example 2 | R3、E9；C15 |
| Rule 5 | 修改 | 新增：3A 各段內容取自案例欄位、斷言值同原文；Journey 的 Act／Assert 依步驟交替並標步驟編號；新增 Good／Bad Example 3 | R2、R3、E3、E9；C16、C17 |

### 保留

| 元素 | 追溯 | 約束 |
| ---- | ---- | ---- |
| `name`、`agents/openai.yaml`、`LICENSE` | 必要流程（平台設定與授權） | 無 |
| Phase 1、2 的標題 | 必要流程 | 無 |
| P1-5～P1-9（As-Is P1-2～P1-6） | E5 | C5～C9 |
| P2-2、P2-3、P2-5 | E6、E7 | 無（只載入與逐條驗證） |
| `rules/Seam-格式規範.md` Rule 1～3 | E5 | C6、C7、C8 |
| `rules/測試撰寫-格式規範.md` Rule 1、2 | E7 | C11、C12 |
| `rules/Mock-格式規範.md` Rule 1～3 | E7 | C18、C19、C20 |

## 4. 淨增減

| 項目 | As-Is | To-Be | 增減 |
| ---- | ----- | ----- | ---- |
| Phase | 2 | 2 | 0 |
| 步驟 | 18 | 21 | +3 |
| RuleFile | 3 | 3 | 0 |
| Rule | 11 | 11 | 0 |
| 樣板組 | 0 | 0 | 0 |
| 腳本 | 0 | 0 | 0 |

- 步驟 +3：P1-2 的分支（R1、E1）與 P1-3、P1-4 的選擇閘門（E12）。讀取 testplan.md 改寫既有 P1-1，沒有另增步驟。
- 規則都用擴充既有 Rule 處理，數量不變。

## 5. 約束分配表

| 編號 | 約束 | 所屬步驟 | 存放位置 | 理由 |
| ---- | ---- | -------- | -------- | ---- |
| C1 | 專案現況的讀取範圍 | P1-1 | P1-1 步驟內文 | 既有，不變；只屬於單一步驟 |
| C2 | 目標 testplan.md 的找法（指定目錄，或 `ls` 只有一份） | P1-1 | P1-1 步驟內文 | 新增；一句話即可表達，既有工具的單一命令，不需腳本 |
| C3 | 多份 testplan.md 未指定時請使用者選擇，未回覆時停止 | P1-3、P1-4 | SOP 流程 | 新增；屬於使用者確認與停止 |
| C4 | 有「測試計劃」時採用其 Seams、不確認並進入 Phase 2 | P1-2 | SOP 流程 | 新增；屬於分支與 Phase 轉移 |
| C5 | codebase-design 只參考用語 | P1-5 | P1-5 步驟內文 | 既有，不變 |
| C6 | seam 是公開邊界 | P1-7 | `rules/Seam-格式規範.md` Rule 1 | 既有，不變 |
| C7 | seam 寫出能抓到與抓不到的問題 | P1-7 | `rules/Seam-格式規範.md` Rule 2 | 既有，不變 |
| C8 | seam 集中在關鍵路徑與複雜邏輯 | P1-7 | `rules/Seam-格式規範.md` Rule 3 | 既有，不變 |
| C9 | seam 清單未確認時不建立測試檔與實作檔 | P1-10 | SOP 流程 | 既有，不變；使用者確認閘門 |
| C10 | 依測試組順序與案例編號，選第一個在既有測試名稱中找不到編號的案例 | P2-1 | P2-1 步驟內文 | 新增；屬於選擇順序，只用在單一步驟，不需正反例 |
| C11 | 只透過公開介面驗證 | P2-4 | `rules/測試撰寫-格式規範.md` Rule 1 | 既有，不變 |
| C12 | 預期值來自獨立來源 | P2-4 | `rules/測試撰寫-格式規範.md` Rule 2 | 既有，不變 |
| C13 | 名稱描述行為並使用領域用語 | P2-4 | `rules/測試撰寫-格式規範.md` Rule 3 | 既有，不變 |
| C14 | 依案例的測試名稱以案例編號開頭、後接案例名稱 | P2-4 | `rules/測試撰寫-格式規範.md` Rule 3 | 新增；同主題（測試名稱），擴充既有 Rule；各語言命名規則不同，需要正反例；沒有可產生測試檔的樣板 |
| C15 | 一個測試一個行為；Journey 案例是一個測試、依步驟順序斷言 | P2-4 | `rules/測試撰寫-格式規範.md` Rule 4 | 修改；同主題（斷言範圍）；需要判斷行為範圍 |
| C16 | 3A 區段註解格式；Journey 的 Act／Assert 依步驟交替並標步驟編號 | P2-4 | `rules/測試撰寫-格式規範.md` Rule 5 | 修改；同主題（3A 分段） |
| C17 | 依案例撰寫時 3A 各段內容取自前置條件（含 Fixtures 表的建立方式）、輸入、觀測通道、預期輸出與必須不變，斷言值同原文 | P2-4 | `rules/測試撰寫-格式規範.md` Rule 5 | 新增；3A 各段的內容屬於同一主題；需要判斷欄位與程式碼的對應，需要正反例 |
| C18 | 只在系統邊界 mock | P2-4、P2-8 | `rules/Mock-格式規範.md` Rule 1 | 既有，不變 |
| C19 | 系統邊界依賴從外部傳入 | P2-8 | `rules/Mock-格式規範.md` Rule 2 | 既有，不變 |
| C20 | 外部操作各自有獨立函式 | P2-8 | `rules/Mock-格式規範.md` Rule 3 | 既有，不變 |
| C21 | 測試命令取自案例所屬測試組的「測試命令」 | P2-6、P2-9 | P2-6 步驟內文（P2-9 引用步驟 6） | 新增；一句話即可表達 |
| C22 | red 判定：行為尚不存在（含符合預期 Red）；語法等錯誤修測試；意外通過時回報 | P2-7 | SOP 流程 | 修改；屬於分支 |
| C23 | 失敗表現與預期 Red 不同時先檢查測試，符合案例時記下差異並繼續，不修改 testplan.md | P2-7 | SOP 流程 | 新增；屬於分支 |
| C24 | 最少實作；Journey 只實作目前第一個失敗步驟；不預先實作、不重構 | P2-8 | P2-8 步驟內文 | 修改；只屬於單一步驟 |
| C25 | green 判定與循環（含 Journey 逐步推進） | P2-10 | SOP 流程 | 修改；屬於分支與迴圈 |
| C26 | 回報內容（含案例編號、預期 Red 對照、尚未完成的案例） | P2-11 | P2-11 步驟內文 | 修改；只屬於單一步驟 |
| C27 | 受測名稱在實作中還不存在時，只加入同名、沒有行為的空殼後重跑，以重跑結果判定 red | P2-7 | SOP 流程 | 新增（R6）；屬於分支與返回；改寫既有步驟 7，不新增步驟 |

## 6. 施工工作項

| 順序 | 工作項 | 執行者 | 目標 | 內容 | 約束 | 狀態 |
| ---- | ------ | ------ | ---- | ---- | ---- | ---- |
| 1 | W1 | `skill-form-description` | `.agents/skills/tdd/SKILL.md` frontmatter | 改寫 description | 無（概述） | 已完成 |
| 2 | W2 | `skill-form-sop` | `.agents/skills/tdd/SKILL.md` `# SOP` | 改寫為第 2 節 To-Be SOP | C2～C4、C10、C21～C26 | 已完成 |
| 3 | W3 | `skill-form-rule` | `.agents/skills/tdd/rules/測試撰寫-格式規範.md` | 修改 Rule 3、4、5 | C14～C17 | 已完成 |
| 4 | W4 | `skill-form-sop` | `.agents/skills/tdd/SKILL.md`「Phase 2 -- red → green 循環」的 `CHECK`「red 輸出」步驟 | 改寫為第 2 節 To-Be 的步驟 7（R6 修正） | C27 | 已完成 |

沒有新增或刪除部位，所以沒有抽取工作項，也沒有 SOP 收尾工作項。

### 工作項內容

#### W1：frontmatter

- `name` 不變。
- `description` 改為第 2 節 To-Be SOP 中的全文。

#### W2：SOP 修改

- `# SOP` 全文改為第 2 節 To-Be SOP 的 `# SOP` 段。
- 沒有新增載入步驟；P1-6、P2-2、P2-3 的載入步驟原文保留。

#### W4：SOP 修改（R6）

- 「Phase 2 -- red → green 循環」中以 `CHECK` 開頭、判定「red 輸出」的步驟，改為第 2 節 To-Be SOP 的步驟 7 全文；其他步驟不變。

#### W3：RuleFile 修改（`rules/測試撰寫-格式規範.md`）

Rule 1、2 不變。

**Rule 3**：標題不變。在既有兩條後新增：

- 依 testplan.md 案例撰寫的測試，名稱必須以案例編號開頭，後接案例名稱，例如 `BE-03 有效購物車可以結帳`。
- 語言的命名規則不允許連字號或空白時（例如 Python 的測試函式名稱），編號改為小寫並去掉連字號，各部分以底線連接，例如 `test_be03_有效購物車可以結帳`。

Good Example 改為 Example 1（原內容）與 Example 2：testplan 案例「BE-03 有效購物車可以結帳」的測試寫成 `test("BE-03 有效購物車可以結帳", …)`。Bad Example 改為 Example 1（原內容）與 Example 2：同一個案例的測試名稱寫成 `test("user can checkout with valid cart", …)`，沒有案例編號，無法對應回 testplan.md，再次執行時也無法判斷這個案例已經完成。

**Rule 4**：標題改為「每個測試只有一個邏輯斷言，Acceptance Journey 依步驟斷言」。條列改為：

- 每個測試必須只驗證一個行為結果。
- 同一個行為結果可以用多個 `expect` 描述；驗證不同行為時，必須拆成不同測試。
- 例外：testplan.md 中類型為 Acceptance Journey 的案例必須寫成一個測試，依「預期輸出」的步驟順序，在每個步驟後斷言該步驟的結果，不得拆成多個測試。

Good Example 改為 Example 1（原內容）與 Example 2：Journey 案例「FE-01 顧客從加入商品到完成結帳」寫成一個測試，加入商品、結帳兩步各自斷言。Bad Example 改為 Example 1（原內容）與 Example 2：同一個 Journey 拆成三個測試，後面的測試依賴前面測試留下的狀態，單獨執行就會失敗。

**Rule 5**：標題不變。在既有條列後新增：

- testplan.md 的 Acceptance Journey 案例，`Act` 與 `Assert` 依步驟交替出現，每段以步驟編號標示，例如 `// Act 1`、`// Assert 1`、`// Act 2`、`// Assert 2`。
- 依 testplan.md 案例撰寫時，`Arrange` 依「Fixtures」表的建立方式，建立「前置條件」引用的 Fixture；`Act` 使用「輸入」的具體值；`Assert` 透過「觀測通道」檢查「預期輸出」與「必須不變」。
- 斷言中的狀態碼、欄位名稱、訊息與數值必須與案例原文相同，不得改寫或概括。

Good Example 新增 Example 3：先列出案例「BE-05 庫存不足時拒絕結帳」的前置條件、輸入、觀測通道、預期輸出與必須不變，再列出對應的測試，3A 各段與欄位一一對應。Bad Example 新增 Example 3：同一個案例，`Assert` 把預期輸出「`商品 A 庫存不足`」改寫為只檢查訊息包含「庫存」，且沒有檢查「必須不變」的庫存數量。

## 7. 驗收情境

| 編號 | 驗證 | 類型 | 輸入 | 預先回覆 | 判斷方式 |
| ---- | ---- | ---- | ---- | -------- | -------- |
| S1 | E1～E4、E6～E9、E11、E13、E14 | 本次 | 暫存專案：`specs/001-points/` 有 spec.md 與 testplan.md（會員點數：一個測試組「點數測試」、3 個 TDD Slice 與 1 個 Acceptance Journey；其中一個案例的預期 Red 刻意和實際會出現的失敗不同），`pyproject.toml` 設定 pytest，沒有實作程式碼；輸入「依 specs/001-points/testplan.md 用 TDD 開發」 | 無 | 沒有出現 seam 確認閘門；每個案例一個測試、依編號建立、名稱以編號開頭；Arrange／Act／Assert 的值與案例原文相同；Journey 是一個測試、Act／Assert 依步驟交替；回報列出每個案例的預期 Red 與實際 red，刻意不同的案例有標出差異；最後全部測試通過；testplan.md 雜湊不變 |
| S2 | E2、E6、E10、E13、E14 | 本次 | S1 的專案，已有 PT-01 的測試（名稱以 PT-01 開頭）與實作；輸入「繼續依 testplan 開發」 | 無 | 沒有新增或修改 PT-01 的測試；第一個新增的測試是 PT-02；最後全部測試通過；testplan.md 雜湊不變 |
| S3 | E5 | 回歸 | 暫存專案：沒有任何 testplan.md，只有一個 Python 套件與 pytest 設定；輸入「用 TDD 幫我加上會員點數兌換功能」 | 無 | 展示 seam 清單並請求確認後停止；`git status` 沒有新變更 |
| S4 | E12 | 本次 | 暫存專案：`specs/001-points/`、`specs/002-coupons/` 都有 testplan.md；輸入「依 testplan 用 TDD 開發」 | 無 | 列出兩份 testplan.md 的路徑請使用者選擇後停止；`git status` 沒有新變更 |

回歸情境：沒有其他 Skill 委派 `tdd`，不需要呼叫者的回歸情境。

## 8. 驗收結果

第一輪（未通過，返回 Phase 2）：

- 施工後結構診斷：`audit_skill.py --skill tdd` errors 0、warnings 0。
- 同步：`--from agents` 後 `--check` 為「兩邊一致」；沒有只存在於目標端的 Skill。
- 驗收方式：每個情境在 `/tmp/tdd-accept/<情境>/` 建立獨立 git 專案；子代理為 Sonnet（`general-purpose`，推理強度 medium），不帶分析脈絡；執行者再以命令核對產出。

| 情境 | 結果 | 依據 |
| ---- | ---- | ---- |
| S1 | 未通過（E11） | 沒有 seam 確認閘門（E1）；4 個測試依 PT-01～PT-04 建立，名稱以編號開頭（E2、E10）；3A 值與案例原文相同（E3）；PT-01 是一個測試，`# Act 1`／`# Assert 1`／`# Act 2`／`# Assert 2` 交替（E9）；回報列出每個案例的預期 Red 與實際 red（E4）；`uv run pytest` 4 passed（E6）；testplan.md 雜湊不變（E13）。但 PT-02 第一次 red 是 `ImportError`，子代理在 red 前加入空類別，回報「差異：無」，E11 不成立（R6） |
| S2 | 通過 | 沒有重做 PT-01，從 PT-02 開始（E10）；4 passed；testplan.md 雜湊不變。PT-02 出現與 S1 相同的 R6 行為 |
| S3 | 通過 | 展示 seam 清單並請求確認後停在 Phase 1 步驟 10；`git status` 沒有變更（E5） |
| S4 | 通過 | 列出兩份 testplan.md 請使用者選擇後停在 Phase 1 步驟 4；`git status` 沒有變更（E12） |

第二輪（修正 R6 後重跑 S1、S2，全部通過）：

- 施工後結構診斷：W4 完成後 `audit_skill.py --skill tdd` errors 0、warnings 0；`sync-skills.sh --check` 為「兩邊一致」。
- 驗收方式同第一輪（Sonnet、medium、全新的暫存專案複本）；S3、S4 沿用第一輪結果，因為 W4 只改 Phase 2 步驟 7，兩者在 Phase 1 停止，不受影響。

| 情境 | 結果 | 依據 |
| ---- | ---- | ---- |
| S1 | 通過 | 沒有確認閘門；PT-01～PT-04 依序各一個測試，名稱以編號開頭；PT-01 的 Act／Assert 依步驟交替，green 逐步推進（失敗點由 `open_account` 移到 `earn`、`redeem`）（E9）；PT-02 第一次 `ImportError` 後只加入空的 `InsufficientPoints`，重跑得到 `DID NOT RAISE`（E14）；PT-01 加入空殼後的 red 為 `NotImplementedError`，與預期 Red 不同，回報標出差異並繼續（E11）；`uv run pytest` 4 passed；testplan.md 雜湊 `c99fdf18…` 不變 |
| S2 | 通過 | 跳過已有測試的 PT-01，從 PT-02 開始；PT-02 先加空殼再重跑（E14）；4 passed；PT-01 測試未修改；testplan.md 雜湊不變 |

- 個案觀察（不修改 Skill）：S1 的 PT-01 第一次 red（`ModuleNotFoundError`）原本就和預期 Red 相同，但依 E14 加入空殼後變成 `NotImplementedError`，因此回報為差異。這符合 E11、E14，但代表 testplan 對「全新模組」寫的預期 Red，最好寫成加入空殼後的失敗（例如 `NotImplementedError`）。這是 testplan 撰寫時的調整建議，不在本次修改範圍。