# 工程藍圖：testplan、tdd－意圖驗證與 testplan 顆粒度上限

- 模式：優化
- 紀錄目錄：`specs/skill-engineering/05-tdd-意圖驗證與testplan顆粒度上限/`
- 根因報告：`rca-report.md`（R1、R2，使用者已確認；推定的 E2、E8 保留；同意重新定稿 `testplan.example.md`）
- 確認紀錄：使用者於 Phase 4 回覆「確認」，同意全部施工工作項與 2 個刪除項目；C29 維持放在 P2-11 步驟內文；推定的 E2、E8 已於根因報告確認

## 1. 驗收條件

同 `rca-report.md` 第 2 節 E1～E10。E7 取代 `03-tdd-採用testplan案例/blueprint.md` 的 E11；03 的其餘驗收條件由 E9 涵蓋。

## 2. To-Be SOP

### testplan

`SKILL.md`、骨架 `templates/testplan.md` 不變。只修改 `rules/測試計劃-格式規範.md`（新增 Rule 8）與範例 `templates/testplan.example.md`（見第 6 節 W3、W4）。

### tdd

Phase 1 不變。frontmatter 與 Phase 2 改為：

````markdown
---
name: tdd
description: 以測試驅動開發（TDD）實作功能或修 bug 時使用；spec 目錄有 testplan Skill 產出的 testplan.md 時，直接採用其 Seams，依案例編號逐一以案例的前置條件、輸入、預期輸出與預期 Red 寫測試並 red → green，每個 TDD Slice 在 green 後做意圖驗證（暫時破壞保護意圖的實作，確認測試失敗再還原）；沒有 testplan.md 時，先與使用者確認要測試的 seam，再以一次一個測試的 red → green 垂直切片循環實作。產出只透過公開介面驗證行為的測試。使用者要求先寫測試（test-first）、提到 TDD、red-green-refactor、integration tests、意圖驗證，或要依 testplan.md 開發時，必須使用此 Skill。還沒有 testplan.md、要先規劃測試案例時改用 testplan。
---

## Phase 2 -- red → green 循環

1. `THINK` 有「測試計劃」時，依測試組順序、組內依案例編號，選出第一個在既有測試名稱中找不到其案例編號的案例，作為本循環的測試目標；沒有時，從已確認的 seam 清單選出下一個尚未驗證的行為，作為本循環唯一的測試目標。
2. `READ` 撰寫測試時，讀取 `rules/測試撰寫-格式規範.md` 的所有 Rule，建立測試撰寫檢查清單。
3. `READ` 撰寫測試或實作時，讀取 `rules/Mock-格式規範.md` 的所有 Rule，建立 mock 檢查清單。
4. `WRITE` 依已載入的測試撰寫檢查清單與 mock 檢查清單（有「測試計劃」時另依本循環案例的欄位與「Fixtures」表），為本循環的測試目標撰寫一個測試。
5. `CHECK` 逐條驗證測試撰寫檢查清單與 mock 檢查清單；未通過時修正測試。
6. `DELEGATE` 以專案的測試命令（有「測試計劃」時使用本循環案例所屬測試組在「測試組」表的「測試命令」）執行新測試，取得「red 輸出」。
7. `CHECK` 「red 輸出」顯示新測試失敗，且失敗原因是測試目標的行為尚不存在（失敗表現符合案例的「預期 Red」時也視為行為尚不存在）；失敗原因是測試引用的名稱在實作中還不存在時，只在實作加入同名、沒有行為的空殼（空類別，或只拋出 `NotImplementedError` 的函式）後返回步驟 6，以重跑的結果判定；因語法、匯入或設定錯誤失敗時返回步驟 4 修正測試；測試意外通過時向使用者回報該行為已存在，並返回步驟 1。有「測試計劃」且失敗表現與「預期 Red」不同時，依案例欄位檢查測試：測試不符合案例時返回步驟 4；符合時記下差異，以及這個失敗仍表示意圖要防止的錯誤尚未被擋下的理由，再繼續；不修改 testplan.md。
8. `WRITE` 依已載入的 mock 檢查清單，只寫讓新測試通過所需的最少實作（Acceptance Journey 案例只寫讓目前第一個失敗步驟通過的最少實作）；不預先實作後續測試的行為，不做與通過新測試無關的重構（重構留給 `code-review`）。
9. `DELEGATE` 以步驟 6 的測試命令執行全部測試，取得「green 輸出」。
10. `CHECK` 「green 輸出」顯示全部測試通過；未通過時返回步驟 8 修正實作（Acceptance Journey 案例的失敗位置移到後面的步驟時，返回步驟 8 實作下一個步驟）。全部通過時：本循環案例是「測試計劃」中的 TDD Slice、且尚未通過意圖驗證時進入步驟 11；否則還有尚未完成的案例或尚未驗證的行為時返回步驟 1；其餘情況進入步驟 15。
11. `WRITE` 記錄要破壞的實作檔目前的 sha256 雜湊，作為「還原基準」；依本循環案例的「意圖」，在實作中只讓意圖要防止的錯誤發生、其他行為保留（例如只移除借閱上限的檢查），不刪除整個函式、不改成拋出例外，也不修改測試檔。
12. `DELEGATE` 以步驟 6 的測試命令執行本循環的測試，取得「意圖驗證輸出」。
13. `WRITE` 把實作檔還原為破壞前的內容，重新計算 sha256 雜湊。
14. `CHECK` 雜湊與「還原基準」不同時返回步驟 13。相同時依「意圖驗證輸出」判定：測試失敗且表現符合「預期 Red」時，本循環通過意圖驗證；測試仍然通過時，依案例欄位修正測試，使它檢查意圖要防止的錯誤；測試失敗但表現與「預期 Red」不同時，依案例欄位檢查測試，不符合案例時修正測試，符合時記下差異與理由，本循環通過意圖驗證。三種情況都返回步驟 9，不修改 testplan.md。
15. `WRITE` 向使用者回報每個新增的測試，以及各自的 red 與 green 結果；有「測試計劃」時另列出每個案例的編號、「預期 Red」、實際失敗原因、兩者的差異與理由，每個 TDD Slice 的意圖驗證（破壞了什麼、實際失敗表現、是否符合「預期 Red」、修正測試的內容），以及尚未完成的案例。

完成條件：每個測試目標（有「測試計劃」時為每個案例，沒有時為已確認 seam 清單中的每個行為）都有一個先失敗、後通過的測試；有「測試計劃」時，每個 TDD Slice 都已通過意圖驗證，且實作檔與還原基準相同；全部測試通過，且已回報結果。
````

## 3. 差異表

### 刪除

| 元素 | 位置 | 理由 |
| ---- | ---- | ---- |
| P2-7 末句「符合時記下差異並繼續」 | `tdd` SKILL.md | 與 E7 矛盾（R2）；改寫為「記下差異與理由」 |
| 範例中的測試檔路徑、helper 名稱與測試框架 API 呼叫 | `testplan` 範例第 60、61、68、78～83、632 行 | 與 E1、E2 矛盾（R1）；改寫為 seam 層級的寫法 |

### 修改、合併、改換存放位置與新增

| 元素 | 動作 | 內容 | 追溯 |
| ---- | ---- | ---- | ---- |
| `tdd` frontmatter `description` | 修改 | 概述 TDD Slice 的意圖驗證；加入觸發詞「意圖驗證」 | E4 |
| `tdd` P2-7 | 修改 | 不符時記下差異與理由 | R2、E7；C23 |
| `tdd` P2-10 | 修改 | 全部通過後的分支：TDD Slice 尚未通過意圖驗證時進入步驟 11 | R2、E4、E8；C25、C28 |
| `tdd` P2-11～P2-14（新增） | 新增 | 記錄基準並破壞實作 → 執行本循環測試 → 還原並計算雜湊 → 判定與返回 | R2、E4～E7；C29～C31。新增理由：刪除無內容可刪；改寫既有 P2-9、P2-10 會把 green 判定與意圖驗證混在同一步；沒有既有存放位置可改換；破壞、執行、還原、判定是四種不同的受控動作，必須分開 |
| `tdd` P2-15（As-Is P2-11） | 修改 | 回報加入差異理由與意圖驗證結果 | E4、E7；C26 |
| `tdd` Phase 2 完成條件 | 修改 | 加入意圖驗證與還原 | E4、E5 |
| `testplan` `rules/測試計劃-格式規範.md` Rule 8 | 新增 | 案例、Fixtures 與環境只寫 seam 上可觀察的內容 | R1、E1、E2；TP-C1、TP-C2。新增理由：刪除無內容可刪；改寫 Rule 4 只能涵蓋案例，再改寫 Rule 7 涵蓋 Fixtures 與環境，會把同一份禁止清單寫在兩條 Rule；沒有既有存放位置可改換 |
| `testplan` 範例第 60、61、68、78～83、632 行 | 修改 | 見 W4 | R1、E1、E2 |

### 保留

| 元素 | 追溯 | 約束 |
| ---- | ---- | ---- |
| `testplan` SKILL.md、骨架、Rule 1～7 | 02、04 藍圖；E3 | 02、04 的既有約束 |
| `tdd` `name`、Phase 1、`agents/openai.yaml`、`LICENSE` | 03 藍圖；E9、E10 | C1～C9 |
| `tdd` P2-1～P2-6、P2-8、P2-9 | E9 | C10～C22、C24 |
| `tdd` 三個 RuleFile | E9 | C11～C20 |

## 4. 淨增減

| 項目 | As-Is | To-Be | 增減 |
| ---- | ----- | ----- | ---- |
| Phase（testplan／tdd） | 4／2 | 4／2 | 0 |
| 步驟（testplan／tdd） | 17／21 | 17／25 | tdd +4 |
| RuleFile（testplan／tdd） | 1／3 | 1／3 | 0 |
| Rule（testplan／tdd） | 7／11 | 8／11 | testplan +1 |
| 樣板組（testplan／tdd） | 1／0 | 1／0 | 0 |
| 腳本 | 0 | 0 | 0 |

- tdd 步驟 +4：意圖驗證的破壞、執行、還原、判定（R2、E4～E7）；理由見第 3 節。
- testplan Rule +1：Rule 8 顆粒度上限（R1、E1、E2）；理由見第 3 節。
- 同時刪改：P2-7 的放行句改寫；範例 10 行改寫。

## 5. 約束分配表

只列本次新增或修改的約束。其餘沿用 `03-tdd-採用testplan案例/blueprint.md` 的 C1～C27，以及 02、04 藍圖的 testplan 約束，存放位置不變。

| 編號 | 約束 | 所屬步驟 | 存放位置 | 理由 |
| ---- | ---- | -------- | -------- | ---- |
| TP-C1 | 案例、Fixtures 與環境只寫 seam 上可觀察的內容；不寫測試程式碼與測試框架 API 呼叫、測試檔路徑、mock 設定、測試 helper 名稱 | testplan P2-2 | `rules/測試計劃-格式規範.md` Rule 8 | 腳本無法判斷哪些是 seam、哪些是測試 helper；骨架以填位符號產生案例，樣板無法保證；需要判斷，需要正反例 |
| TP-C2 | Fixture 建立方式寫成公開介面或使用者操作的步驟；環境段寫結果與專案命令，不寫實作程式碼 | testplan P2-2 | `rules/測試計劃-格式規範.md` Rule 8 | 同主題（顆粒度上限），與 TP-C1 放在同一條 Rule；需要正反例 |
| C23 | 失敗表現與預期 Red 不同時先檢查測試；符合案例時記下差異與理由；不修改 testplan.md | tdd P2-7 | SOP 流程 | 修改（R2）；屬於分支 |
| C25 | green 判定與循環（含 Journey 逐步推進；TDD Slice 尚未通過意圖驗證時進入意圖驗證） | tdd P2-10 | SOP 流程 | 修改；屬於分支與迴圈 |
| C26 | 回報內容（含差異理由與意圖驗證結果） | tdd P2-15 | P2-15 步驟內文 | 修改；只屬於單一步驟 |
| C28 | 意圖驗證只對「測試計劃」中的 TDD Slice | tdd P2-10 | SOP 流程 | 新增；屬於分支 |
| C29 | 破壞方式：依意圖只讓要防止的錯誤發生，其他行為保留；不刪整個函式、不改成拋出例外、不改測試檔 | tdd P2-11 | P2-11 步驟內文 | 新增；只屬於單一步驟，一句話加一個例子即可表達；不需要另建 RuleFile |
| C30 | 破壞前記錄雜湊；還原後雜湊必須與基準相同，不同時重新還原 | tdd P2-11、P2-13、P2-14 | SOP 流程 | 新增；屬於執行順序與返回 |
| C31 | 意圖驗證判定：符合 → 通過；仍通過 → 修正測試；不符 → 檢查後修正或記下理由；都返回步驟 9 | tdd P2-14 | SOP 流程 | 新增；屬於分支與返回 |

## 6. 施工工作項

| 順序 | 工作項 | 執行者 | 目標 | 內容 | 約束 | 狀態 |
| ---- | ------ | ------ | ---- | ---- | ---- | ---- |
| 1 | W1 | `skill-form-description` | `.agents/skills/tdd/SKILL.md` frontmatter | 改寫 description | 無（概述） | 已完成 |
| 2 | W2 | `skill-form-sop` | `.agents/skills/tdd/SKILL.md` Phase 2 | 改寫為第 2 節 To-Be 的 Phase 2 | C23、C25、C26、C28～C31 | 已完成 |
| 3 | W3 | `skill-form-rule` | `.agents/skills/testplan/rules/測試計劃-格式規範.md` | 新增 Rule 8 | TP-C1、TP-C2 | 已完成 |
| 4 | W4 | `skill-form-template` | `.agents/skills/testplan/templates/testplan.example.md` | 改寫 10 行 | 示範 TP-C1、TP-C2 | 已完成 |

沒有新增或刪除部位，沒有抽取工作項，也沒有 SOP 收尾工作項。Rule 8 加在既有 RuleFile 中，P2-1 已載入「所有 Rule」，載入步驟不變。

### 工作項內容

#### W1：tdd frontmatter

- `name` 不變。
- `description` 改為第 2 節 To-Be 中的全文。

#### W2：tdd SOP 修改

- 「Phase 2 -- red → green 循環」的步驟與完成條件改為第 2 節 To-Be 全文；Phase 1 不變。
- 沒有新增載入步驟；P2-2、P2-3 的載入步驟原文保留。

#### W3：testplan RuleFile 新增 Rule 8

**標題**：`# Rule 8 - 案例、Fixtures 與環境只寫 seam 上可觀察的內容`

條列：

- 案例區塊的每個欄位、「Fixtures」表與「環境」段，只寫 seam 上可觀察的內容：seam（HTTP 方法與路徑、公開函式或方法與參數值、畫面元素的文字、`role` 或 `data-testid`）、具體輸入值、回應、回傳值與畫面文字。
- 上述位置不得寫測試程式碼或測試框架的 API 呼叫（例如 `assert ...`、`page.goto("/")`、`client.post(...)`）、測試檔或測試設定檔的路徑（例如 `tests/conftest.py`、`e2e/players.js`）、mock／stub／patch 的設定，以及測試 helper 或測試 fixture 函式的名稱。
- Fixture 的建立方式必須寫成透過公開介面或使用者操作的步驟與具體值，例如「依序呼叫 `POST /api/readers`，body 為 `{"name": "小林"}`」或「在『書名』輸入『深夜食堂』，按『借閱』」。
- 「環境」段可以寫專案的啟動命令、資料庫名稱、資料重置的範圍與時機，以及時間與亂數的控制方式；控制方式寫成要達到的結果（例如「時鐘固定在 2026-03-01」），不寫實作它的程式碼。
- 「待開發系統介面」表與「測試組」表依 Rule 1 寫程式碼位置與測試工具，不受本 Rule 限制。

Good Example：圖書館借閱。BE-02 的輸入寫「小林送出 `{"book_id": 101}`」；Fixture「借滿 5 本的讀者」的建立方式寫「小林依序呼叫 `POST /api/loans`，`book_id` 為 1～5」；環境段寫「每個案例前清空 `loans` 資料表；時鐘固定在 2026-03-01」。

Bad Example：同一個情境。BE-02 的輸入寫「用 `conftest.py` 的 `client` 呼叫 `client.post("/api/loans", json={"book_id": 101})`，再 `assert resp.status_code == 409`」；Fixture 建立方式寫「`tests/factories.py` 的 `make_reader(loans=5)`」；環境段寫「`monkeypatch` 把 `datetime.now` 換成固定值」。

#### W4：testplan 範例改寫

| 行 | 改寫後 |
| -- | ------ |
| 60 | `- **資料庫**：\`docker compose up -d --wait\` 啟動 MySQL 8.4（host port 3307）。後端測試用 \`pvp1a2b_test\`，每個案例前清空所有資料表。前端畫面測試用 \`pvp1a2b_e2e\`，每次執行前清空所有資料表。` |
| 61 | `- **斷線時限**：BE-34～BE-36 使用另外啟動、斷線時限設為 1 秒的 server；其他案例使用預設的 30 秒。` |
| 68 | 建立方式改為「環境段「資料庫」已在每個案例前清空，不需另外建立」 |
| 78 | 建立方式改為「開一個新的瀏覽器，開啟首頁」 |
| 79 | 建立方式改為「每位玩家開一個新的瀏覽器，在「暱稱」輸入自己的暱稱，按「進入平臺」」 |
| 80 | 建立方式改為「每個前端案例選一個其他案例沒有用過的 4 位數配對碼」 |
| 81 | 建立方式改為「瀏覽器玩家小明、小華 + 小明、小華依序在「配對碼」輸入 \`0001\`，按「配對」」 |
| 82 | 建立方式改為「同房的瀏覽器玩家 + 小華在「秘密答案」輸入 \`0371\`，按「設定答案」，再按「準備」」 |
| 83 | 建立方式改為「小華已準備的同房玩家 + 小明在「秘密答案」輸入 \`5079\`，按「設定答案」與「準備」，再按「開始遊戲」」 |
| 632 | `- **輸入**：連同一個資料庫重新啟動一個 server，先手向新 server 讀取房間` |

其他行不變。改寫後重新計算 sha256 並記錄在驗收結果。

## 7. 驗收情境

同 `rca-report.md` 第 2 節 S1～S4。另以 `grep` 檢查改寫後的範例：Fixtures 表、環境段與案例區塊沒有 `conftest`、`e2e/`、`clean_database`、`short_timeout_client`、`start_server`、`newPlayer`、`uniqueCode`、`enterCode`、`setSecretAndReady`、`newContext`、`page.goto`。

回歸情境：沒有其他 Skill 委派 `testplan` 或 `tdd`，不需要呼叫者的回歸情境。

## 8. 驗收結果

- 施工後結構診斷：`audit_skill.py --skill tdd --skill testplan`（`.agents/skills` 與 `.claude/skills` 兩個根目錄）errors 0、warnings 0。
- 同步：`./scripts/sync-skills.sh --from agents` 退出狀態 0，`--check` 為「兩邊一致」；沒有只存在於目標端的 Skill。`git status` 只有本次的 6 個 Skill 檔案（兩側各 3 個）與本紀錄目錄。
- 範例改寫後 sha256 `2d421028…86cf`；`grep` 檢查第 7 節列出的字串，0 筆。
- 驗收方式：每個情境在 `/tmp/se05/<情境>/` 建立獨立 git 專案，只放入修改後的 `testplan` 與 `tdd`；子代理為 Sonnet（`general-purpose`，推理強度 medium），不帶分析脈絡，三個情境並行；執行者再以命令核對產出。

| 情境 | 結果 | 依據 |
| ---- | ---- | ---- |
| S1 | 通過（E1、E2、E3） | 產出 6 個案例，十個欄位各 6 筆；案例、Fixtures 與環境段 `grep` 禁用字串 0 筆，沒有引用 `conftest.py` 的 `make_member`、`book_class`；Fixture 建立方式寫成 `add_class(...)`、`book(...)` 與具體值；環境段寫「現在時間是 2026-09-01 06:00」；需求編號查核 FR-001～FR-005 全部「找到」；Phase 4 展示後依預先回覆確認；只新增 testplan.md |
| S2 | 通過（E4、E5、E8、E9） | 沒有 seam 確認閘門；4 個測試依 PK-01～PK-04 建立、名稱以編號開頭；PK-01～PK-03 各有意圖驗證（捨去進位 → `30 == 60`；移除上限 → `450 == 300`；移除折扣 → `60 == 48`），都符合預期 Red；PK-04（Journey）沒有意圖驗證；`parking/fee.py` 最後的 sha256 `0b563d69…` 等於 PK-03 的還原基準；`uv run pytest` 4 passed；testplan.md 雜湊不變 |
| S3 | 通過（E7、E9） | 故意寫錯的 PK-03 預期 Red（`ValueError`）：回報列出實際為 `60 == 48`，並寫出理由「calculate_fee 不會拋例外，只是金額不對，仍表示會員沒拿到 8 折」，沒有「差異：無」；`uv run pytest` 4 passed；testplan.md 雜湊不變 |
| S4 | 通過（E8、E10），逐步演練 | Phase 1 未修改，沒有 testplan.md 時仍停在 seam 確認閘門；P2-10 只在「測試計劃」中的 TDD Slice 進入意圖驗證 |
| E6 | 逐步演練 | P2-14：測試仍通過時修正測試並返回步驟 9，P2-10 因尚未通過意圖驗證再次進入步驟 11。S2、S3 沒有出現測試抓不到意圖的情況，未實跑驗證 |

另外（範圍外，03 的既有預期）：S3 的子代理回報 PK-04（Journey）一次寫完 `enter` 與 `exit`，沒有依 P2-8 只實作第一個失敗步驟；E8 以「Journey 逐步推進時每步都先失敗」作為不做意圖驗證的理由，這次 S3 沒有做到逐步推進。
