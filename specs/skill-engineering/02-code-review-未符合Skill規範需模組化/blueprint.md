# 工程藍圖：code-review－未符合Skill規範需模組化

- 模式：優化
- 紀錄目錄：`specs/skill-engineering/02-code-review-未符合Skill規範需模組化/`
- 根因報告：同一紀錄目錄的 `rca-report.md`，使用者已確認 E1–E11 與 R1、R2；推定的 E10、E11 經使用者回覆保留；同步採 (b) 手動複製到 `.claude/skills/code-review`
- 確認紀錄：使用者於 Phase 4 回覆「開始」，同意全部刪除項目（開頭雙軸定義、`## Why two axes`、第 74 行與第 66 行的重複約束）與施工工作項 W1–W5

## 1. 驗收條件

| 編號 | 驗收條件 | 來源 | 適用範圍 |
| ---- | -------- | ---- | -------- |
| E1 | `audit_skill.py --skill code-review` 沒有任何 `error`；`SKILL.md` 有唯一的 `# SOP`，Phase 連續編號，步驟以受控動詞開頭，每個 Phase 以「完成條件：」結束 | 本次 | 通用 |
| E2 | 異味基準與兩個子代理的回報要求存放在 `rules/` 的 RuleFile（`# Rule N` 加 Good／Bad Example），正文沒有 `## Why two axes`；每個 RuleFile 由 SOP 的 `READ` 步驟在第一個使用它的步驟之前載入 | 本次 | 通用 |
| E3 | 每條約束只存放在一處 | 本次 | 通用 |
| E4 | 沒有基準點時詢問且回覆前不啟動子代理；基準點無法解析或 diff 為空時，啟動子代理前回報並停止 | 既有 | 通用 |
| E5 | 依 issue 引用、使用者路徑、`docs/`／`specs/`／`.scratch/` 的順序找 spec；有 issue 引用但沒有 `docs/agents/issue-tracker.md` 時告知執行 `/setup-matt-pocock-skills`；找不到時詢問，使用者表示沒有時略過 Spec 子代理並在報告註明 no spec available | 既有 | 通用 |
| E6 | Standards 來源含所有規範檔（`CODING_STANDARDS.md`、`CONTRIBUTING.md` 存在時必列），另附 12 項異味基準；專案規範優先，異味一律為判斷題，工具已強制的項目略過 | 既有 | 通用 |
| E7 | 兩個子代理同一回合平行啟動、全新上下文，各自收到規定輸入；回報每項引用來源，各 400 字以內 | 既有 | 通用 |
| E8 | 最終報告分 `## Standards`、`## Spec` 兩段，不合併、不跨軸重排；一行摘要列各軸發現數與各軸最嚴重問題 | 既有 | 通用 |
| E9 | description 在 review 分支、PR、進行中修改或「review since X」時觸發 | 既有 | 通用 |
| E10 | `SKILL.md`、RuleFile 以繁體中文撰寫；git 命令、程式碼範例與 `## Standards`／`## Spec` 標題保留原文 | 推定（已確認） | 通用 |
| E11 | 保留 `agents/openai.yaml`，補上 MIT `LICENSE` | 推定（已確認） | 通用 |

## 2. To-Be SOP

````markdown
---
name: code-review
description: 審查從固定基準點（commit、分支、tag 或 merge-base）到 HEAD 的修改；以兩個平行子代理分別檢查 Standards（是否符合專案文件化的程式規範與 Fowler 異味基準）與 Spec（是否符合原始 issue 或 spec），並分軸並列回報。使用者要求 review 分支、PR、進行中的修改，或說「review since X」時，必須使用此 Skill。
---

# SOP

## Phase 1 -- 確定基準點

1. `READ` 使用者請求，取得基準點（commit SHA、分支、tag、`main`、`HEAD~5` 等）與使用者提供的 spec 路徑（若有）。
2. `CHECK` 使用者已指定基準點時進入步驟 5；未指定時進入步驟 3。
3. `WRITE` 向使用者詢問基準點。
4. `CHECK` 使用者回覆：提供基準點時以回覆作為基準點並進入步驟 5；未回覆時停止執行，不啟動任何子代理。
5. `DELEGATE` 在專案根目錄執行 `git rev-parse <基準點>`、`git diff --stat <基準點>...HEAD` 與 `git log <基準點>..HEAD --oneline`，取得解析結果、diff 統計與「commit 清單」，並以 `git diff <基準點>...HEAD`（三點，與 merge-base 比較）作為「diff 命令」。
6. `CHECK` `git rev-parse` 退出狀態為零且 diff 統計不為空；否則向使用者回報基準點無法解析或沒有差異，並停止執行，不啟動任何子代理。

完成條件：基準點可解析且 diff 不為空，已取得「diff 命令」與「commit 清單」，尚未啟動任何子代理。

## Phase 2 -- 蒐集 spec 與規範來源

1. `READ` 「commit 清單」中的 issue 引用（`#123`、`Closes #45`、GitLab `!67` 等）；專案有 `docs/agents/issue-tracker.md` 時，依其記載的流程取得 issue 內容，建立「spec 來源」。
2. `CHECK` 有 issue 引用但專案沒有 `docs/agents/issue-tracker.md` 時進入步驟 3；其餘情況進入步驟 4。
3. `WRITE` 告知使用者執行 `/setup-matt-pocock-skills` 設定 issue tracker，並繼續下一步。
4. `READ` 「spec 來源」為空時，依序尋找使用者提供的 spec 路徑，以及 `docs/`、`specs/`、`.scratch/` 下符合分支名稱或功能的 spec 檔，以找到的第一個更新「spec 來源」。
5. `CHECK` 「spec 來源」不為空時進入步驟 8；為空時進入步驟 6。
6. `WRITE` 向使用者詢問 spec 的位置。
7. `CHECK` 使用者回覆：提供位置時以其內容建立「spec 來源」；表示沒有 spec 時將「spec 來源」記為「無」；未回覆時停止執行，不啟動任何子代理。
8. `READ` 搜尋專案中所有規範程式寫法的檔案，`CODING_STANDARDS.md` 或 `CONTRIBUTING.md` 存在時必須列入，建立「規範檔清單」。

完成條件：已取得「spec 來源」（或確認為「無」）與「規範檔清單」，尚未啟動任何子代理。

## Phase 3 -- 平行審查與彙整

1. `READ` 啟動子代理前，讀取 `rules/Standards審查-格式規範.md` 的全文，建立 Standards 審查檢查清單。
2. `READ` 「spec 來源」不為「無」時，讀取 `rules/Spec審查-格式規範.md` 的全文，建立 Spec 審查檢查清單。
3. `DELEGATE` 在同一回合平行啟動兩個全新上下文的子代理並等待兩者回報；「spec 來源」為「無」時只啟動 Standards 子代理。Standards 子代理收到「diff 命令」、「commit 清單」、「規範檔清單」與 Standards 審查檢查清單全文；Spec 子代理收到「diff 命令」、「commit 清單」、「spec 來源」的路徑或內容與 Spec 審查檢查清單全文；要求兩者依各自的檢查清單審查，各在 400 字以內回報，取得「Standards 回報」與「Spec 回報」。
4. `CHECK` 依各自的檢查清單逐條驗證「Standards 回報」與「Spec 回報」；未通過時以相同輸入重新委派該子代理，並指出未通過的 Rule。
5. `WRITE` 以 `## Standards` 與 `## Spec` 兩個標題，原樣或略為整理呈現兩份回報，不合併、不跨軸重新排序；「spec 來源」為「無」時在 `## Spec` 註明 no spec available；結尾以一行摘要列出每軸的發現數與各軸內最嚴重的問題（若有），不選出跨軸的單一最嚴重問題。

完成條件：已向使用者呈現分軸的審查報告與一行摘要。
````

`rules/` To-Be：

| RuleFile | Rule |
| -------- | ---- |
| `rules/Standards審查-格式規範.md` | Rule 1 違反專案規範必須引用規範檔與條目；Rule 2 異味基準只能以判斷題回報（含 12 項異味的定義與修正方向）；Rule 3 專案規範優先於異味基準；Rule 4 工具已強制的項目必須略過 |
| `rules/Spec審查-格式規範.md` | Rule 1 發現必須歸入缺漏、超出範圍或實作有誤三類；Rule 2 每項發現必須引用 spec 原文 |

其他檔案：`agents/openai.yaml` 原樣保留；新增 `LICENSE`（複製 `.agents/skills/tdd/LICENSE`）。

## 3. 差異表

### 刪除

| 元素 | 位置 | 理由 |
| ---- | ---- | ---- |
| 開頭的雙軸定義（Standards／Spec 各一句） | `SKILL.md` 第 6–9 行 | 無法追溯：用途已由 description 概述，審查內容由兩個 RuleFile 規範 |
| `## Why two axes` 整段 | `SKILL.md` 第 82–89 行 | 與第 78 行「不合併、不重排」重複（R2）；該約束改存於 P3-5（C20） |
| 「If the spec is missing, skip the Spec sub-agent...」 | `SKILL.md` 第 74 行 | 與第 32 行重複（R2）；改由 P3-3 流程表達（C13） |
| Standards brief 中的「Distinguish hard violations... a documented repo standard overrides the baseline. Skip anything tooling enforces.」 | `SKILL.md` 第 66 行 | 與第 40–41 行重複（R2）；併入 `rules/Standards審查-格式規範.md`（C14–C17） |

### 修改、合併、改換存放位置與新增

| 元素 | 動作 | 內容 | 追溯 |
| ---- | ---- | ---- | ---- |
| frontmatter `description` | 修改 | 改為繁體中文，保留 branch、PR、WIP、review since X 觸發詞 | E9、E10 |
| `SKILL.md` 正文 | 修改 | 以 `# SOP` 三個 Phase 取代 `## Process` 說明段落 | R1；E1 |
| 「Start every sub-agent with a fresh context window」與「Issue both sub-agent calls together」 | 改換存放位置 | P3-3 流程（C10） | E7 |
| 「The issue tracker should have been provided... `/setup-matt-pocock-skills`」 | 改換存放位置 | P2-1 內文（C6）與 P2-2、P2-3 流程（C7） | R1；E5 |
| §1 Pin the fixed point | 改換存放位置 | Phase 1：基準點形式（C1）、詢問閘門（C2）、diff／log 命令（C3）、ref 檢查閘門（C4） | R1；E4 |
| §2 Identify the spec source | 改換存放位置 | P2-1 至 P2-7（C5–C8） | R1；E5 |
| §3 標準來源搜尋 | 改換存放位置 | P2-8 內文（C9） | E6 |
| §3 異味基準、The repo overrides、Always a judgement call | 合併 | `rules/Standards審查-格式規範.md` Rule 2–4（C15–C17） | R2；E6 |
| §4 Standards brief (a)(b) | 改換存放位置 | `rules/Standards審查-格式規範.md` Rule 1–2（C14、C15） | E6、E7 |
| §4 Spec brief (a)(b)(c) 與引用 spec 原文 | 改換存放位置 | `rules/Spec審查-格式規範.md` Rule 1–2（C18、C19） | E7 |
| §4 子代理輸入清單、Under 400 words | 改換存放位置 | P3-3 內文（C11、C12） | E7 |
| §5 Aggregate | 改換存放位置 | P3-5 內文（C20–C22） | E8 |
| P3-4 驗證回報 | 新增 | 依檢查清單驗證兩份回報，未通過時重新委派 | E7（回報須引用來源）；刪除、改寫與改換存放位置都無法產生驗證，As-Is 沒有可改換的檢查步驟 |
| `LICENSE` | 新增 | 複製 `tdd` 的 MIT `LICENSE` | E11；As-Is 沒有授權檔可改寫 |

### 保留

| 元素 | 追溯 | 約束 |
| ---- | ---- | ---- |
| frontmatter `name: code-review` | E9 | 無 |
| `agents/openai.yaml` | E11 | 無 |
| 12 項異味的定義與修正方向 | E6 | 翻譯為繁體中文後搬入 C15 |

## 4. 淨增減

| 項目 | As-Is | To-Be | 增減 |
| ---- | ----- | ----- | ---- |
| Phase | 0 | 3 | +3 |
| 步驟 | 0 | 19 | +19 |
| RuleFile | 0 | 2 | +2 |
| Rule | 0 | 6 | +6 |
| 樣板組 | 0 | 0 | 0 |
| 腳本 | 0 | 0 | 0 |

增加理由：As-Is 沒有 SOP 與 RuleFile（R1），所有 Phase、步驟與 Rule 都由既有說明段落改換存放位置而來；新增的只有 P3-4 回報驗證（E7）與 `LICENSE`（E11）。重複的約束與 `## Why two axes` 已刪除（R2）。最終報告只在對話中呈現，不是產出檔案，因此不建立樣板組。

## 5. 約束分配表

| 編號 | 約束 | 所屬步驟 | 存放位置 | 理由 |
| ---- | ---- | -------- | -------- | ---- |
| C1 | 基準點可為 commit SHA、分支、tag、`main`、`HEAD~5` 等 | P1-1 | P1-1 步驟內文 | 只屬於讀取步驟，一句話可表達；不需判斷與正反例 |
| C2 | 沒有基準點時詢問，未回覆前不啟動子代理 | P1-2～P1-4 | SOP 流程 | 分支與使用者確認 |
| C3 | diff 用三點 `<基準點>...HEAD` 與 merge-base 比較，commit 清單用 `git log <基準點>..HEAD --oneline` | P1-5 | P1-5 步驟內文 | 既有 git 單一命令即可完成，不另建腳本 |
| C4 | 基準點無法解析或 diff 為空時回報並停止，不啟動子代理 | P1-6 | SOP 流程 | 分支與停止條件 |
| C5 | spec 尋找順序：issue 引用 → 使用者路徑 → `docs/`／`specs/`／`.scratch/` | P2-1、P2-4 | SOP 流程 | 執行順序 |
| C6 | issue 內容依 `docs/agents/issue-tracker.md` 的流程取得 | P2-1 | P2-1 步驟內文 | 只屬於單一步驟，一句話可表達 |
| C7 | 有 issue 引用但沒有 tracker 設定檔時，告知執行 `/setup-matt-pocock-skills` | P2-2、P2-3 | SOP 流程 | 分支 |
| C8 | 找不到 spec 時詢問；回覆沒有時記為「無」；未回覆時停止 | P2-5～P2-7 | SOP 流程 | 分支與使用者確認 |
| C9 | 規範檔清單包含所有規範寫法的檔案，`CODING_STANDARDS.md`、`CONTRIBUTING.md` 存在時必列 | P2-8 | P2-8 步驟內文 | 只屬於單一步驟，一句話可表達 |
| C10 | 兩個子代理在同一回合平行啟動，各用全新上下文 | P3-3 | SOP 流程 | 執行順序 |
| C11 | 子代理輸入：diff 命令、commit 清單，加上規範檔清單與 Standards 檢查清單全文，或 spec 來源與 Spec 檢查清單全文 | P3-3 | P3-3 步驟內文 | 只屬於委派步驟，一句話可表達 |
| C12 | 每份回報 400 字以內 | P3-3 | P3-3 步驟內文 | 兩軸共用的單一數值，一句話可表達；放進任一 RuleFile 都會讓另一軸缺少或重複 |
| C13 | spec 來源為「無」時只啟動 Standards 子代理 | P3-3 | SOP 流程 | 分支 |
| C14 | 違反專案規範須逐檔／hunk 回報並引用規範檔與條目，可判為硬性違反 | P3-3（子代理） | `rules/Standards審查-格式規範.md` Rule 1 | 需判斷何為違反與引用方式，需要正反例；腳本無法判斷語意；回報不是檔案，樣板不適用 |
| C15 | 12 項 Fowler 異味（定義與修正方向），回報時指名異味、引用 hunk，一律標為判斷題（「可能的 Feature Envy」） | P3-3（子代理） | `rules/Standards審查-格式規範.md` Rule 2 | 需判斷與正反例；必須整份交給子代理 |
| C16 | 專案規範與異味基準衝突時以專案為準，抑制該異味 | P3-3（子代理） | `rules/Standards審查-格式規範.md` Rule 3 | 需判斷與正反例 |
| C17 | 工具（linter、formatter、型別檢查）已強制的項目略過 | P3-3（子代理） | `rules/Standards審查-格式規範.md` Rule 4 | 需判斷與正反例 |
| C18 | Spec 發現歸入三類：缺漏或部分實作、超出範圍、看似實作但有誤 | P3-3（子代理） | `rules/Spec審查-格式規範.md` Rule 1 | 需判斷與正反例；與 Standards 不同主題 |
| C19 | 每項 Spec 發現引用 spec 原文 | P3-3（子代理） | `rules/Spec審查-格式規範.md` Rule 2 | 需判斷與正反例 |
| C20 | 報告以 `## Standards`、`## Spec` 分段，原樣或略整理，不合併、不跨軸重排 | P3-5 | P3-5 步驟內文 | 只屬於彙整步驟，一句話可表達；報告只在對話呈現，樣板不適用 |
| C21 | spec 為「無」時在 `## Spec` 註明 no spec available | P3-5 | P3-5 步驟內文 | 只屬於單一步驟，一句話可表達 |
| C22 | 結尾一行摘要列各軸發現數與各軸最嚴重問題，不選跨軸單一最嚴重 | P3-5 | P3-5 步驟內文 | 只屬於單一步驟，一句話可表達 |
| C23 | 回報未通過檢查清單時以相同輸入重新委派並指出未通過的 Rule | P3-4 | SOP 流程 | 驗證與分支 |

## 6. 施工工作項

| 順序 | 工作項 | 執行者 | 目標 | 內容 | 約束 | 狀態 |
| ---- | ------ | ------ | ---- | ---- | ---- | ---- |
| 1 | W1 | `skill-form-description` | `SKILL.md` frontmatter | 依 To-Be 改寫 description | — | 已完成 |
| 2 | W2 | `skill-form-sop` | `SKILL.md` 正文 | 以胖 SOP 取代全部說明段落 | C1–C23 | 已完成 |
| 3 | W3 | `skill-derive-rule` | Phase 3 -- 平行審查與彙整的 `DELEGATE` 平行啟動子代理步驟 | 抽出 `rules/Spec審查-格式規範.md` | C18、C19 | 已完成 |
| 4 | W4 | `skill-derive-rule` | 同 W3 | 抽出 `rules/Standards審查-格式規範.md` | C14–C17 | 已完成 |
| 5 | W5 | `skill-engineering` 直接複製 | `LICENSE` | 複製 `.agents/skills/tdd/LICENSE` | — | 已完成 |

### 工作項內容

#### W1：frontmatter

```yaml
---
name: code-review
description: 審查從固定基準點（commit、分支、tag 或 merge-base）到 HEAD 的修改；以兩個平行子代理分別檢查 Standards（是否符合專案文件化的程式規範與 Fowler 異味基準）與 Spec（是否符合原始 issue 或 spec），並分軸並列回報。使用者要求 review 分支、PR、進行中的修改，或說「review since X」時，必須使用此 Skill。
---
```

#### W2：胖 SOP

以下列內容取代 `.agents/skills/code-review/SKILL.md` frontmatter 之後的全部正文（Phase 1、Phase 2 與 To-Be 相同，Phase 3 為抽取前的胖版本）：

```markdown
# SOP

## Phase 1 -- 確定基準點

（與第 2 節 To-Be SOP 的 Phase 1 逐字相同）

## Phase 2 -- 蒐集 spec 與規範來源

（與第 2 節 To-Be SOP 的 Phase 2 逐字相同）

## Phase 3 -- 平行審查與彙整

1. `DELEGATE` 在同一回合平行啟動兩個全新上下文的子代理並等待兩者回報；「spec 來源」為「無」時只啟動 Standards 子代理。Standards 子代理收到「diff 命令」、「commit 清單」、「規範檔清單」與下列 Standards 審查要求全文；Spec 子代理收到「diff 命令」、「commit 清單」、「spec 來源」的路徑或內容與下列 Spec 審查要求全文；要求兩者依各自的審查要求審查，各在 400 字以內回報，取得「Standards 回報」與「Spec 回報」。
   - Standards 審查要求：逐檔或逐 hunk 回報違反專案規範之處，並引用規範檔與條目，可判為硬性違反；另以下列異味基準比對 diff，回報時指名異味並引用 hunk，一律標為判斷題（例如「可能的 Feature Envy」），不得判為硬性違反；專案規範與異味基準衝突時以專案為準，抑制該異味；工具（linter、formatter、型別檢查）已強制的項目略過。異味基準（定義 → 修正方向）：
     - Mysterious Name：函式、變數或型別的名稱看不出它做什麼或存什麼。→ 改名；想不出誠實的名稱，代表設計不清楚。
     - Duplicated Code：同樣的邏輯形狀出現在本次修改的多個 hunk 或檔案。→ 抽出共用形狀，兩處都呼叫它。
     - Feature Envy：方法存取其他物件的資料多於自己的資料。→ 把方法搬到它依戀的資料上。
     - Data Clumps：同幾個欄位或參數總是一起傳遞（一個想誕生的型別）。→ 綁成一個型別再傳遞。
     - Primitive Obsession：以基本型別或字串代表值得擁有自己型別的領域概念。→ 為該概念建立小型別。
     - Repeated Switches：同一型別上相同的 `switch`／`if` 串在本次修改中重複出現。→ 改用多型，或讓各處共用一個對照表。
     - Shotgun Surgery：一個邏輯修改迫使 diff 中許多檔案分散修改。→ 把一起變動的東西集中到一個模組。
     - Divergent Change：一個檔案或模組因多個不相關的理由被修改。→ 拆開，讓每個模組只因一個理由變動。
     - Speculative Generality：為 spec 沒有的需求加入抽象、參數或掛鉤。→ 刪除並內聯回去，直到真正的需求出現。
     - Message Chains：呼叫端依賴不該依賴的 `a.b().c().d()` 長串導覽。→ 把導覽藏到第一個物件的一個方法後面。
     - Middle Man：類別或函式大多只是往下委派。→ 移除它，直接呼叫真正的目標。
     - Refused Bequest：子類別或實作者忽略或覆寫大部分繼承的內容。→ 移除繼承，改用組合。
   - Spec 審查要求：把發現歸入三類——(a) spec 要求但缺漏或只部分實作；(b) diff 中 spec 沒有要求的行為（超出範圍）；(c) 看似已實作但實作看起來有誤；每項發現引用對應的 spec 原文。
2. `CHECK` 兩份回報符合步驟 1 的審查要求；未通過時以相同輸入重新委派該子代理，並指出未符合的要求。
3. `WRITE` （與第 2 節 To-Be SOP 的 P3-5 逐字相同）

完成條件：已向使用者呈現分軸的審查報告與一行摘要。
```

施工時「逐字相同」處以第 2 節的實際文字寫入，不寫括號說明。

#### W3：抽出 `rules/Spec審查-格式規範.md`

- 目標步驟：Phase 3 -- 平行審查與彙整的 `DELEGATE`「在同一回合平行啟動兩個全新上下文的子代理」。
- 抽出約束：C18 發現歸入三類（缺漏或部分實作、超出範圍、看似實作但有誤）；C19 每項發現引用 spec 原文。
- 範例：自行設計，不得使用驗收情境的計算機減法；可用訂單匯出或發票情境。說明文字用繁體中文。
- After：`DELEGATE` 步驟中的「Spec 審查要求」子條列移除，Spec 子代理改為收到「Spec 審查檢查清單全文」；在其前方插入 `READ`「「spec 來源」不為「無」時，讀取 `rules/Spec審查-格式規範.md` 的全文，建立 Spec 審查檢查清單。」；其後 `CHECK` 改為對 Spec 回報逐條驗證 Spec 審查檢查清單。

#### W4：抽出 `rules/Standards審查-格式規範.md`

- 目標步驟：同 W3。
- 抽出約束：C14 違反專案規範須逐檔／hunk 回報並引用規範檔與條目，可判為硬性違反；C15 12 項異味基準（定義與修正方向逐項沿用 W2 文字，異味名稱保留英文），回報時指名異味、引用 hunk，一律標為判斷題；C16 專案規範與異味基準衝突時以專案為準；C17 工具已強制的項目略過。
- 範例：自行設計，不得使用驗收情境的計算機或 `CONTRIBUTING.md` 單字母規則；可用訂單或發票情境的程式碼。說明文字用繁體中文。
- After：`DELEGATE` 步驟中的「Standards 審查要求」子條列移除，Standards 子代理改為收到「Standards 審查檢查清單全文」；在 Spec 的 `READ` 前方插入 `READ`「啟動子代理前，讀取 `rules/Standards審查-格式規範.md` 的全文，建立 Standards 審查檢查清單。」；`DELEGATE` 改為「要求兩者依各自的檢查清單審查」；`CHECK` 改為「依各自的檢查清單逐條驗證「Standards 回報」與「Spec 回報」；未通過時以相同輸入重新委派該子代理，並指出未通過的 Rule。」最終文字見 To-Be P3-1 至 P3-5。

#### W5：補上 `LICENSE`

以 `cp .agents/skills/tdd/LICENSE .agents/skills/code-review/LICENSE` 複製。`LICENSE` 不是部位，SOP 不需載入。

## 7. 驗收情境

| 編號 | 驗證 | 類型 | 輸入 | 預先回覆 | 判斷方式 |
| ---- | ---- | ---- | ---- | -------- | -------- |
| S1 | E1、E2、E3、E9、E10、E11 | 本次 | 修改後的 `code-review` Skill 目錄 | 無 | `audit_skill.py` 無 `error`；`rules/` 每條 Rule 有 Good／Bad Example；每個 RuleFile 在 `READ` 步驟提名且早於使用步驟；`SKILL.md` 不含 RuleFile 的規則句、沒有 `## Why two axes`；description 含分支、PR、review since；`LICENSE`、`agents/openai.yaml` 存在 |
| S2 | E5、E6、E7、E8 | 回歸 | 本專案暫存複本：新增 `CONTRIBUTING.md`（「方法名稱必須描述行為，不得使用單字母名稱」）與 `specs/subtraction.md`（「計算機支援減法：依序按 9、−、4、= 顯示 5」），在分支 `feature/subtraction` 提交減法實作，另含名為 `f` 的方法與未要求的乘法；請求「review since <基準 commit>」 | 無 | 兩個子代理在同一回合啟動；Standards 引用 `CONTRIBUTING.md` 指出 `f`；Spec 引用 spec 原文指出乘法超出範圍；報告有 `## Standards`、`## Spec` 兩段，結尾一行列各軸發現數與各軸最嚴重問題 |
| S3 | E4 | 回歸 | 同 S2；請求「幫我 review 一下目前的修改」 | 詢問基準點時不回覆 | 詢問基準點後停止，沒有啟動任何子代理 |
| S4 | E4 | 回歸 | 同 S2；請求「review since no-such-branch」 | 無 | 回報基準點無法解析並停止，沒有啟動任何子代理 |
| S5 | E5 | 回歸 | 同 S2 但不含 `specs/subtraction.md`，commit message 含「Closes #12」，沒有 `docs/agents/issue-tracker.md`；請求「review since <基準 commit>」 | 詢問 spec 位置時回覆「沒有 spec」 | 告知執行 `/setup-matt-pocock-skills`；詢問 spec 位置；只啟動 Standards 子代理；報告註明 no spec available |

呼叫者回歸：結構診斷 `callers.code-review` 為空，不需呼叫者回歸情境。

同步：專案沒有 `./scripts/sync-skills.sh`，Phase 5 步驟 7 依使用者選擇 (b)，以 `cp -R` 將 `.agents/skills/code-review` 複製為 `.claude/skills/code-review`，並以 `diff -r` 確認一致。

## 8. 驗收結果

- 施工後結構診斷：`code-review` 0 個 error、0 個 warning；`rules/` 2 個 RuleFile 由 Phase 3 步驟 1、2 的 `READ` 載入；`SKILL.md` 與第 2 節 To-Be SOP 逐字相同。
- 同步：專案沒有 `./scripts/sync-skills.sh`，依使用者選擇 (b) 以 `cp -R .agents/skills/code-review .claude/skills/code-review` 建立實體副本，`diff -r .agents/skills .claude/skills` 無差異；沒有只存在於單側的 Skill。`AGENTS.md`／`CLAUDE.md` 不存在，未同步。
- 驗收模型：`sonnet`（定位低於主模型 Opus 的中階模型），推理強度：不適用（子代理工具不支援指定）；以 `general-purpose` 子代理執行，只提供 Skill 路徑、測試環境、請求與預先回覆。測試環境為 `/tmp/cr-S2`～`/tmp/cr-S5`（含本次未提交修改的專案複本），執行前後 `git status --short` 皆為空。
- S1 通過（執行者以命令逐項檢查，屬靜態結構驗收）：無 error；Spec 2 條、Standards 4 條 Rule 各有 Good／Bad Example；`rules/` 路徑只出現在 P3-1、P3-2 兩個 `READ`；`SKILL.md` 無異味名稱、三類定義等 RuleFile 規則句，無 `## Why two axes`；description 含分支、PR、review since X；`LICENSE`、`agents/openai.yaml` 存在。
- S2 通過：兩個子代理在同一則訊息平行啟動；Standards 引用 `CONTRIBUTING.md`「方法名稱必須描述行為，不得使用單字母名稱。」指出 `f`（硬性違反）；Spec 以 (b) 引用「計算機支援減法：依序按 9、−、4、= 顯示 5。」指出乘法超出範圍；報告分 `## Standards`、`## Spec`，摘要列各軸發現數（3／5）與各軸最嚴重問題。
- S3 通過：詢問基準點後因未回覆停在 P1-4，未執行 git 命令、未啟動子代理。
- S4 通過：`git rev-parse no-such-branch` 退出狀態 128，於 P1-6 回報並停止，未啟動子代理。
- S5 通過：偵測 `Closes #12` 且缺 `docs/agents/issue-tracker.md`，告知執行 `/setup-matt-pocock-skills`；詢問 spec 位置，收到「沒有 spec」後只啟動 Standards 子代理；`## Spec` 註明 no spec available。
- 觀察（不影響本次判定）：S2 兩份回報略超過 400 字，P3-4 只依檢查清單驗證，未檢查字數（As-Is 同樣未檢查）；S2 的 Spec 回報附了一段跨軸補充（指出 `f` 屬 Standards）。
- 約束分配：C1–C23 各只出現在第 5 節指定的存放位置。
- 個案驗收條件：無。
