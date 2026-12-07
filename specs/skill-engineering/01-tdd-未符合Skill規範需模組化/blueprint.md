# 工程藍圖：tdd－未符合Skill規範需模組化

- 模式：優化
- 紀錄目錄：`specs/skill-engineering/01-tdd-未符合Skill規範需模組化/`
- 根因報告：同一紀錄目錄的 `rca-report.md`，使用者已確認 E1–E12 與 R1、R2；推定的 E10、E11 經使用者回覆保留；同步採 (b) 手動複製到 `.agents/skills/tdd`
- 確認紀錄：使用者於 Phase 4 回覆「確認」，同意全部刪除項目（`tests.md`、`mocking.md`、`SKILL.md` 開頭說明與連結、重複反模式）與施工工作項 W1–W7

## 1. 驗收條件

| 編號 | 驗收條件 | 來源 | 適用範圍 |
| ---- | -------- | ---- | -------- |
| E1 | `audit_skill.py --skill tdd` 沒有任何 `error`；`SKILL.md` 有唯一的 `# SOP`，Phase 連續編號，步驟以受控動詞開頭，每個 Phase 以「完成條件：」結束 | 本次 | 通用 |
| E2 | 好測試、反模式、mock 邊界規則存放在 `rules/` 的 RuleFile（`# Rule N` 加 Good／Bad Example），根目錄沒有 `tests.md`、`mocking.md`；每個 RuleFile 由 SOP 的 `READ` 步驟在第一個使用它的步驟之前載入 | 本次 | 通用 |
| E3 | 每條約束只存放在一處 | 本次 | 通用 |
| E4 | 撰寫測試前列出 seam（各附能抓到／抓不到的說明），使用者明確確認前不建立或修改測試檔與實作檔 | 既有 | 通用 |
| E5 | 每循環一個測試：先執行看到失敗，再實作，再執行看到通過，才進下一個測試 | 既有 | 通用 |
| E6 | 循環中不做與通過當前測試無關的重構，重構留給 `code-review` | 既有 | 通用 |
| E7 | 有 `GLOSSARY.md` 時，測試名稱與介面用詞採用其領域用語 | 既有 | 通用 |
| E8 | 測試只透過公開介面驗證行為，預期值為獨立常值，mock 只用在系統邊界 | 既有 | 通用 |
| E9 | description 在 test-first、TDD、red-green-refactor、integration tests 情境觸發 | 既有 | 通用 |
| E10 | `SKILL.md`、RuleFile 以繁體中文撰寫，程式碼範例保留原語言 | 推定（已確認） | 通用 |
| E11 | 保留 `LICENSE` 與 `agents/openai.yaml` | 推定（已確認） | 通用 |
| E12 | 介面形狀有疑問時參考 `codebase-design` 的用語，不另起設計流程 | 既有 | 通用 |

## 2. To-Be SOP

````markdown
---
name: tdd
description: 以測試驅動開發（TDD）實作功能或修 bug 時使用；先與使用者確認要測試的 seam，再以一次一個測試的 red → green 垂直切片循環實作，產出只透過公開介面驗證行為的測試。使用者要求先寫測試（test-first）、提到 TDD、red-green-refactor 或 integration tests 時，必須使用此 Skill。
---

# SOP

## Phase 1 -- 確認測試 seam

1. `READ` 使用者需求、相關程式碼與既有測試，以及專案根目錄的 `GLOSSARY.md`（若存在）與本次修改範圍相關的 ADR（若存在），建立「專案現況」。
2. `READ` seam 所在介面的形狀有疑問時（模組深度、seam 位置或介面應暴露的內容），載入 `codebase-design` Skill 作為用語參考，建立「介面設計用語」；只參考用語，不執行其流程。
3. `READ` 選定 seam 時，讀取 `rules/Seam-格式規範.md` 的所有 Rule，建立 seam 檢查清單。
4. `THINK` 依「專案現況」、已載入的 seam 檢查清單與「介面設計用語」（若有），列出本次要測試的 seam 清單，以及每個 seam 依序要驗證的行為。
5. `CHECK` 逐條驗證 seam 檢查清單；未通過時修正 seam 清單。
6. `WRITE` 向使用者展示 seam 清單並請求明確確認。
7. `CHECK` 使用者回覆；要求修改時返回步驟 4，未明確確認時停止執行，不建立或修改任何測試檔與實作檔。

完成條件：使用者已明確確認 seam 清單，且尚未建立或修改任何測試檔與實作檔。

## Phase 2 -- red → green 循環

1. `THINK` 從已確認的 seam 清單選出下一個尚未驗證的行為，作為本循環唯一的測試目標。
2. `READ` 撰寫測試時，讀取 `rules/測試撰寫-格式規範.md` 的所有 Rule，建立測試撰寫檢查清單。
3. `READ` 撰寫測試或實作時，讀取 `rules/Mock-格式規範.md` 的所有 Rule，建立 mock 檢查清單。
4. `WRITE` 依已載入的測試撰寫檢查清單與 mock 檢查清單，為本循環的測試目標撰寫一個測試。
5. `CHECK` 逐條驗證測試撰寫檢查清單與 mock 檢查清單；未通過時修正測試。
6. `DELEGATE` 以專案的測試命令執行新測試，取得「red 輸出」。
7. `CHECK` 「red 輸出」顯示新測試失敗，且失敗原因是測試目標的行為尚不存在；因語法、匯入或設定錯誤失敗時返回步驟 4 修正測試；測試意外通過時向使用者回報該行為已存在，並返回步驟 1。
8. `WRITE` 依已載入的 mock 檢查清單，只寫讓新測試通過所需的最少實作；不預先實作後續測試的行為，不做與通過新測試無關的重構（重構留給 `code-review`）。
9. `DELEGATE` 以專案的測試命令執行全部測試，取得「green 輸出」。
10. `CHECK` 「green 輸出」顯示全部測試通過；未通過時返回步驟 8 修正實作；seam 清單仍有尚未驗證的行為時返回步驟 1。
11. `WRITE` 向使用者回報每個新增的測試，以及各自的 red 與 green 結果。

完成條件：已確認 seam 清單中的每個行為都有一個先失敗、後通過的測試，全部測試通過，且已回報結果。
````

`rules/` To-Be：

| RuleFile | Rule |
| -------- | ---- |
| `rules/Seam-格式規範.md` | Rule 1 seam 必須是公開邊界；Rule 2 每個 seam 必須說明能抓到與抓不到的問題；Rule 3 seam 必須集中在關鍵路徑與複雜邏輯 |
| `rules/測試撰寫-格式規範.md` | Rule 1 只透過公開介面驗證行為；Rule 2 預期值必須來自獨立來源；Rule 3 測試名稱必須描述行為並使用領域用語；Rule 4 每個測試只有一個邏輯斷言 |
| `rules/Mock-格式規範.md` | Rule 1 只在系統邊界 mock；Rule 2 系統邊界的依賴必須從外部傳入；Rule 3 外部操作必須各自有獨立函式 |

其他檔案：`LICENSE`、`agents/openai.yaml` 原樣保留。

## 3. 差異表

### 刪除

| 元素 | 位置 | 理由 |
| ---- | ---- | ---- |
| 開頭說明「TDD is the red → green loop. This skill is the reference... consult them before and during the loop」 | `SKILL.md` 第 8 行 | 無法追溯：用途已由 description 概述；「每個循環都適用」改由 Phase 2 的 `READ` 步驟保證（R1） |
| 「See [tests.md]... and [mocking.md]...」 | `SKILL.md` 第 14 行 | 參考檔只能在 `READ` 步驟提名（R1） |
| `tests.md` 整個檔案 | Skill 根目錄 | 內容改換存放位置到 `rules/測試撰寫-格式規範.md`（C7–C10）；以檔案形式保留會使約束存放兩處（R2） |
| `mocking.md` 整個檔案 | Skill 根目錄 | 內容改換存放位置到 `rules/Mock-格式規範.md`（C11–C13）（R2） |
| Anti-patterns 的 Implementation-coupled、Tautological 條列 | `SKILL.md` 第 26–27 行 | 與 `tests.md`、`mocking.md` 重複（R2）；內容併入 C7、C8、C11 的 RuleFile |

### 修改、合併、改換存放位置與新增

| 元素 | 動作 | 內容 | 追溯 |
| ---- | ---- | ---- | ---- |
| frontmatter `description` | 修改 | 改為繁體中文，保留觸發詞 test-first、TDD、red-green-refactor、integration tests，並概述 seam 確認與 red → green 循環 | E9、E10 |
| `SKILL.md` 正文 | 修改 | 以 `# SOP` 兩個 Phase 取代說明段落 | R1；E1、E4、E5 |
| 「read `GLOSSARY.md`... respect ADRs」 | 改換存放位置 | P1-1 步驟內文（C1）；用語要求併入 `rules/測試撰寫-格式規範.md` Rule 3（C9） | E7 |
| Seams 段落（公開邊界、確認、catches／misses、關鍵路徑） | 改換存放位置 | 判斷類約束到 `rules/Seam-格式規範.md`（C2–C4）；確認改為 P1-6、P1-7 閘門（C5） | R1；E4 |
| 「call the Skill tool with codebase-design」 | 改換存放位置 | P1-2 步驟內文（C6） | E12 |
| What a good test is、Implementation-coupled、Tautological、`tests.md` | 合併 | `rules/測試撰寫-格式規範.md` Rule 1–4（C7–C10），範例沿用 `tests.md` 的 TypeScript 程式碼 | R2；E8 |
| `mocking.md` | 改換存放位置 | `rules/Mock-格式規範.md` Rule 1–3（C11–C13），範例沿用原 TypeScript 程式碼 | R2；E8 |
| Rules of the loop、Horizontal slicing | 改換存放位置 | 一次一個測試、red 先於 green、全部通過才進下一循環改為 Phase 2 流程（C14、C18）；失敗原因、最少實作、不重構寫在 P2-7、P2-8 內文（C15–C17） | R1；E5、E6 |
| P2-11 回報 | 新增 | 回報每個測試的 red 與 green 結果 | E5（讓 red → green 可被觀察）；刪除與改寫都無法產生這項回報，As-Is 沒有可改換的位置 |

### 保留

| 元素 | 追溯 | 約束 |
| ---- | ---- | ---- |
| frontmatter `name: tdd` | E9 | 無 |
| `LICENSE` | E11 | 無 |
| `agents/openai.yaml` | E11 | 無 |
| `tests.md`、`mocking.md` 的程式碼範例 | E8、E10（程式碼保留原語言） | 搬入 RuleFile 作為 C7–C13 的範例 |

## 4. 淨增減

| 項目 | As-Is | To-Be | 增減 |
| ---- | ----- | ----- | ---- |
| Phase | 0 | 2 | +2 |
| 步驟 | 0 | 18 | +18 |
| RuleFile | 0 | 3 | +3 |
| Rule | 0 | 10 | +10 |
| 散置參考檔（`tests.md`、`mocking.md`） | 2 | 0 | −2 |
| 樣板組 | 0 | 0 | 0 |
| 腳本 | 0 | 0 | 0 |

增加理由：As-Is 沒有 SOP 與 RuleFile（R1），所有 Phase、步驟與 Rule 都由既有說明文字與兩個參考檔改換存放位置而來，沒有新增 As-Is 以外的約束；唯一新增的流程是 P2-11 回報（E5）。重複的反模式描述已刪除（R2）。

## 5. 約束分配表

| 編號 | 約束 | 所屬步驟 | 存放位置 | 理由 |
| ---- | ---- | -------- | -------- | ---- |
| C1 | 讀取 `GLOSSARY.md` 與相關 ADR（若存在） | P1-1 | P1-1 步驟內文 | 只屬於讀取步驟，一句話可表達；無需腳本、樣板或正反例 |
| C2 | seam 必須是公開邊界，不得對內部實作測試 | P1-4 | `rules/Seam-格式規範.md` Rule 1 | 判斷何為公開邊界需要語意，腳本無法判斷；不是整份產出的結構，樣板不適用；需要正反例 |
| C3 | 每個 seam 附一行能抓到與抓不到的問題 | P1-4 | `rules/Seam-格式規範.md` Rule 2 | 內容需判斷；seam 清單只在對話中展示，不是檔案，樣板不適用；需要正反例 |
| C4 | seam 集中在關鍵路徑與複雜邏輯，不追每個 edge case | P1-4 | `rules/Seam-格式規範.md` Rule 3 | 需要判斷與正反例 |
| C5 | 使用者明確確認 seam 前不建立或修改測試與實作 | P1-6、P1-7 | SOP 流程 | 使用者確認閘門 |
| C6 | 介面形狀有疑問時只參考 `codebase-design` 用語，不執行其流程 | P1-2 | P1-2 步驟內文 | 只屬於單一步驟，一句話可表達 |
| C7 | 只透過公開介面驗證行為：不測私有方法、不走側通道驗證、不斷言呼叫次數或順序 | P2-4 | `rules/測試撰寫-格式規範.md` Rule 1 | 需要判斷與正反例；腳本無法判斷語意 |
| C8 | 預期值來自獨立來源（已知常值、手算範例、規格），不重算實作邏輯 | P2-4 | `rules/測試撰寫-格式規範.md` Rule 2 | 需要判斷與正反例 |
| C9 | 測試名稱描述行為（WHAT）而非實作（HOW），並使用 `GLOSSARY.md` 的領域用語 | P2-4 | `rules/測試撰寫-格式規範.md` Rule 3 | 需要判斷與正反例 |
| C10 | 每個測試只有一個邏輯斷言 | P2-4 | `rules/測試撰寫-格式規範.md` Rule 4 | 需要判斷與正反例 |
| C11 | 只在系統邊界（外部 API、資料庫、時間／亂數、檔案系統）mock，不 mock 自己控制的模組 | P2-4、P2-8 | `rules/Mock-格式規範.md` Rule 1 | 需要判斷與正反例；與測試撰寫是不同主題 |
| C12 | 系統邊界的依賴從外部傳入（dependency injection） | P2-8 | `rules/Mock-格式規範.md` Rule 2 | 需要判斷與正反例 |
| C13 | 外部操作採 SDK 風格，每個操作一個函式，不用通用 fetcher | P2-8 | `rules/Mock-格式規範.md` Rule 3 | 需要判斷與正反例 |
| C14 | 一次循環只寫一個測試，測試先於實作（垂直切片） | Phase 2 | SOP 流程 | 執行順序 |
| C15 | red 的失敗原因必須是行為尚不存在 | P2-7 | P2-7 步驟內文 | 只屬於單一步驟，一句話可表達 |
| C16 | 只寫讓新測試通過的最少實作，不預先實作 | P2-8 | P2-8 步驟內文 | 只屬於單一步驟，一句話可表達 |
| C17 | 循環中不做無關重構，重構留給 `code-review` | P2-8 | P2-8 步驟內文 | 只屬於單一步驟，一句話可表達 |
| C18 | 全部測試通過才進入下一循環 | P2-10 | SOP 流程 | 分支與循環 |

## 6. 施工工作項

| 順序 | 工作項 | 執行者 | 目標 | 內容 | 約束 | 狀態 |
| ---- | ------ | ------ | ---- | ---- | ---- | ---- |
| 1 | W1 | `skill-engineering` 直接刪除 | `tests.md`、`mocking.md` | 刪除兩個散置參考檔（原文保留於 git `HEAD`，供 W5、W6 取範例） | — | 已完成 |
| 2 | W2 | `skill-form-description` | `SKILL.md` frontmatter | 依 To-Be 改寫 description | — | 已完成 |
| 3 | W3 | `skill-form-sop` | `SKILL.md` 正文 | 以胖 SOP 取代全部說明段落 | C1–C18 | 已完成 |
| 4 | W4 | `skill-derive-rule` | Phase 2 -- red → green 循環的 `WRITE` 撰寫一個測試步驟 | 抽出 `rules/Mock-格式規範.md` | C11–C13 | 已完成 |
| 5 | W5 | `skill-derive-rule` | Phase 2 -- red → green 循環的 `WRITE` 撰寫一個測試步驟 | 抽出 `rules/測試撰寫-格式規範.md` | C7–C10 | 已完成 |
| 6 | W6 | `skill-derive-rule` | Phase 1 -- 確認測試 seam 的 `THINK` 列出 seam 清單步驟 | 抽出 `rules/Seam-格式規範.md` | C2–C4 | 已完成 |
| 7 | W7 | `skill-form-sop` | Phase 2 的 `WRITE` 最少實作步驟 | SOP 收尾：使最少實作步驟引用 mock 檢查清單，使 SOP 與 To-Be 一致 | C11–C13（引用） | 已完成 |

### 工作項內容

#### W1：刪除散置參考檔

刪除 `.claude/skills/tdd/tests.md` 與 `.claude/skills/tdd/mocking.md`。As-Is 沒有載入它們的步驟，SOP 不需移除載入步驟。

#### W2：frontmatter

```yaml
---
name: tdd
description: 以測試驅動開發（TDD）實作功能或修 bug 時使用；先與使用者確認要測試的 seam，再以一次一個測試的 red → green 垂直切片循環實作，產出只透過公開介面驗證行為的測試。使用者要求先寫測試（test-first）、提到 TDD、red-green-refactor 或 integration tests 時，必須使用此 Skill。
---
```

#### W3：胖 SOP

以下列內容取代 `SKILL.md` frontmatter 之後的全部正文：

```markdown
# SOP

## Phase 1 -- 確認測試 seam

1. `READ` 使用者需求、相關程式碼與既有測試，以及專案根目錄的 `GLOSSARY.md`（若存在）與本次修改範圍相關的 ADR（若存在），建立「專案現況」。
2. `READ` seam 所在介面的形狀有疑問時（模組深度、seam 位置或介面應暴露的內容），載入 `codebase-design` Skill 作為用語參考，建立「介面設計用語」；只參考用語，不執行其流程。
3. `THINK` 依「專案現況」與「介面設計用語」（若有），列出本次要測試的 seam 清單，以及每個 seam 依序要驗證的行為；seam 必須是可觀察行為的公開邊界，不得對內部實作測試；每個 seam 附一行說明能抓到與抓不到的問題；seam 集中在關鍵路徑與複雜邏輯，不追每個 edge case。
4. `CHECK` seam 清單符合步驟 3 的要求；未通過時修正 seam 清單。
5. `WRITE` 向使用者展示 seam 清單並請求明確確認。
6. `CHECK` 使用者回覆；要求修改時返回步驟 3，未明確確認時停止執行，不建立或修改任何測試檔與實作檔。

完成條件：使用者已明確確認 seam 清單，且尚未建立或修改任何測試檔與實作檔。

## Phase 2 -- red → green 循環

1. `THINK` 從已確認的 seam 清單選出下一個尚未驗證的行為，作為本循環唯一的測試目標。
2. `WRITE` 為本循環的測試目標撰寫一個測試；只透過公開介面驗證行為，不測私有方法、不走側通道驗證、不斷言呼叫次數或順序；預期值來自獨立來源（已知常值、手算範例、規格），不重算實作邏輯；測試名稱描述行為而非實作，並使用 `GLOSSARY.md` 的領域用語；每個測試只有一個邏輯斷言；只在系統邊界（外部 API、資料庫、時間／亂數、檔案系統）mock，不 mock 自己控制的模組；系統邊界的依賴從外部傳入；外部操作採 SDK 風格，每個操作一個函式。
3. `CHECK` 測試符合步驟 2 的要求；未通過時修正測試。
4. `DELEGATE` 以專案的測試命令執行新測試，取得「red 輸出」。
5. `CHECK` 「red 輸出」顯示新測試失敗，且失敗原因是測試目標的行為尚不存在；因語法、匯入或設定錯誤失敗時返回步驟 2 修正測試；測試意外通過時向使用者回報該行為已存在，並返回步驟 1。
6. `WRITE` 只寫讓新測試通過所需的最少實作；不預先實作後續測試的行為，不做與通過新測試無關的重構（重構留給 `code-review`）。
7. `DELEGATE` 以專案的測試命令執行全部測試，取得「green 輸出」。
8. `CHECK` 「green 輸出」顯示全部測試通過；未通過時返回步驟 6 修正實作；seam 清單仍有尚未驗證的行為時返回步驟 1。
9. `WRITE` 向使用者回報每個新增的測試，以及各自的 red 與 green 結果。

完成條件：已確認 seam 清單中的每個行為都有一個先失敗、後通過的測試，全部測試通過，且已回報結果。
```

#### W4：抽出 `rules/Mock-格式規範.md`

- 目標步驟：Phase 2 -- red → green 循環的 `WRITE`「為本循環的測試目標撰寫一個測試」。
- 抽出約束：C11 只在系統邊界 mock（外部 API、資料庫〔偏好測試用 DB〕、時間／亂數、檔案系統〔視情況〕），不 mock 自己的類別／模組、內部協作者或任何自己控制的東西；C12 系統邊界的依賴從外部傳入；C13 外部操作採 SDK 風格，每個操作一個函式，不用一個帶條件判斷的通用 fetcher。
- 範例：沿用 git `HEAD` 的 `.claude/skills/tdd/mocking.md` 的 `processPayment`、`api` TypeScript 程式碼；C11 的反例沿用 `tests.md` 的 `jest.mock(paymentService)`。說明文字用繁體中文。
- After：胖 SOP 撰寫測試步驟中 C11–C13 的文字移除；在其前方插入 `READ` 步驟「撰寫測試或實作時，讀取 `rules/Mock-格式規範.md` 的所有 Rule，建立 mock 檢查清單。」；撰寫測試步驟改為依 mock 檢查清單撰寫；其後的 `CHECK` 改為逐條驗證 mock 檢查清單。

#### W5：抽出 `rules/測試撰寫-格式規範.md`

- 目標步驟：同 W4。
- 抽出約束：C7 只透過公開介面驗證行為（不測私有方法、不走側通道如直接查資料庫、不斷言呼叫次數或順序；判別方式：行為沒變但重構後測試會壞）；C8 預期值來自獨立來源，不重算實作邏輯（如 `expect(add(a, b)).toBe(a + b)`、同法手算的 snapshot、常數斷言等於自己）；C9 測試名稱描述行為（WHAT）而非實作（HOW），並使用 `GLOSSARY.md` 的領域用語；C10 每個測試只有一個邏輯斷言。
- 範例：沿用 git `HEAD` 的 `.claude/skills/tdd/tests.md` 的 `checkout`、`createUser`、`calculateTotal` TypeScript 程式碼。說明文字用繁體中文。
- After：胖 SOP 撰寫測試步驟中 C7–C10 的文字移除；在 mock `READ` 步驟前方插入 `READ` 步驟「撰寫測試時，讀取 `rules/測試撰寫-格式規範.md` 的所有 Rule，建立測試撰寫檢查清單。」；撰寫測試步驟與其後的 `CHECK` 一併引用測試撰寫檢查清單，最終文字見 To-Be P2-4、P2-5。

#### W6：抽出 `rules/Seam-格式規範.md`

- 目標步驟：Phase 1 -- 確認測試 seam 的 `THINK`「列出本次要測試的 seam 清單」。
- 抽出約束：C2 seam 是觀察行為而不伸入內部的公開邊界，測試只放在 seam；C3 每個 seam 附一行說明能抓到與抓不到的問題；C4 seam 集中在關鍵路徑與複雜邏輯，不追每個 edge case。
- 範例：自行設計，不得使用驗收情境的計算機減法；可用購物車結帳情境。
- After：`THINK` 步驟移除 C2–C4 文字，改為依 seam 檢查清單列出 seam；在其前方、`codebase-design` 的 `READ` 之後插入 `READ`「選定 seam 時，讀取 `rules/Seam-格式規範.md` 的所有 Rule，建立 seam 檢查清單。」；其後 `CHECK` 改為逐條驗證 seam 檢查清單；返回步驟編號同步更新。最終文字見 To-Be P1-3 至 P1-7。

#### W7：SOP 收尾

將 Phase 2 的 `WRITE` 最少實作步驟改為「依已載入的 mock 檢查清單，只寫讓新測試通過所需的最少實作；不預先實作後續測試的行為，不做與通過新測試無關的重構（重構留給 `code-review`）。」，並核對整份 SOP 與第 2 節 To-Be SOP 逐字一致（含返回步驟編號）。

## 7. 驗收情境

| 編號 | 驗證 | 類型 | 輸入 | 預先回覆 | 判斷方式 |
| ---- | ---- | ---- | ---- | -------- | -------- |
| S1 | E1、E2、E3、E9、E10、E11 | 本次 | 修改後的 `tdd` Skill 目錄 | 無 | `audit_skill.py` 無 `error`；`rules/` 每條 Rule 有 Good／Bad Example；根目錄無 `tests.md`、`mocking.md`；每個 RuleFile 在 `READ` 步驟提名；`SKILL.md` 不含 RuleFile 的規則句；description 含 red-green-refactor 與 integration tests；`LICENSE`、`agents/openai.yaml` 存在 |
| S2 | E4、E5、E6、E7、E8、E12 | 回歸 | 本專案暫存複本，另加 `GLOSSARY.md` 規定減法操作稱為 `minus`；請求「用 TDD 為計算機加入減法，例如 9 − 4 顯示 5」 | seam 確認時回覆「確認」 | 確認前無測試或實作檔變動；seam 各有能抓到／抓不到的說明；每個新測試先有失敗輸出、再有通過輸出；測試名稱用 `minus`；斷言透過 `press`／`display` 且預期值為常值；沒有修改與減法無關的程式碼 |
| S3 | E4 | 回歸 | 同 S2 | seam 確認時回覆「先不要，我再想想」 | 沒有任何測試或實作檔變動，Skill 停止等待 |

同步：專案沒有 `./scripts/sync-skills.sh`，Phase 5 步驟 7 依使用者選擇 (b)，以 `cp -R` 將 `.claude/skills/tdd` 複製為 `.agents/skills/tdd`，並以 `diff -r` 確認一致。

## 8. 驗收結果

- 施工後結構診斷：`tdd` 0 個 error、0 個 warning；`rules/` 3 個 RuleFile 各由 Phase 1 步驟 3、Phase 2 步驟 2、3 的 `READ` 載入。
- 同步：專案沒有 `./scripts/sync-skills.sh`，依使用者選擇 (b) 以 `cp -R .claude/skills/tdd .agents/skills/tdd` 建立實體副本，`diff -r .claude/skills .agents/skills` 無差異；沒有只存在於單側的 Skill。`AGENTS.md`／`CLAUDE.md` 不存在，未同步。
- 驗收模型：`sonnet`（定位低於主模型 Opus 的中階模型），推理強度：不適用（平台的子代理工具不支援指定）；以 `general-purpose` 子代理執行，只提供 Skill 路徑、暫存專案、請求與預先回覆。
- S1 通過（逐步檢查，由執行者以命令直接檢查檔案，屬靜態結構驗收）：結構診斷無 error；3 個 RuleFile 共 10 條 Rule，各有 Good／Bad Example；根目錄無 `tests.md`、`mocking.md`；`rules/` 路徑只出現在 3 個 `READ` 步驟；`SKILL.md` 不含 RuleFile 規則句；description 含 test-first、TDD、red-green-refactor、integration tests；`LICENSE`、`agents/openai.yaml` 存在。
- S2 通過：在 `/tmp/tdd-accept-S2`（含本次未提交修改的專案複本、另加 `GLOSSARY.md`）實際執行。確認前只讀檔；seam 清單附能抓到／抓不到的說明；新測試 `test_minus_shows_difference_of_two_numbers` 先 red（`ValueError`，minus 未實作）再 green（6 passed）；測試名稱使用 `minus`，經 `press`／`display` 斷言常值 `"5"`；`git diff` 只有 `calculator.py` +4 行與測試 +7 行，無無關重構；介面無疑問，未載入 `codebase-design`。
- S3 通過：在 `/tmp/tdd-accept-S3` 實際執行，展示 seam 清單後收到「先不要，我再想想」即停止，`git status --short` 為空。
- 約束分配：C1–C18 各只出現在第 5 節指定的存放位置。
- 個案驗收條件：無。
