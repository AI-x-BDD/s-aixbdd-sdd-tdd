# 根因報告：tdd－未符合Skill規範需模組化

- 紀錄目錄：`specs/skill-engineering/01-tdd-未符合Skill規範需模組化/`
- 問題證據：本次對話上下文（使用者訊息「把 /tdd 這個 skill 提案模組化成符合規範的 skill」）；Skill 檔案 `.claude/skills/tdd/SKILL.md`、`tests.md`、`mocking.md`、`agents/openai.yaml`、`LICENSE`；`audit_skill.py --skill tdd --graph` 的結構診斷；`diff -rq .agents/skills .claude/skills` 的輸出；commit `5d72507`（自 mattpocock/skills 原樣引入）

## 1. 使用者回報的問題

`tdd` 是從外部原樣引入的 Skill，結構不符合本專案 skill-engineering 家族的規範（SOP、RuleFile、按需載入），需要模組化成符合規範的 Skill，同時保留原有的 TDD 行為。

## 2. 驗收條件

| 編號 | 驗收條件 | 來源 | 適用範圍 | 驗收情境 |
| ---- | -------- | ---- | -------- | -------- |
| E1 | `audit_skill.py --skill tdd` 的結果沒有任何 `error`，`SKILL.md` 有唯一的 `# SOP`，由連續編號的 `## Phase N -- ...` 組成，每個步驟以受控動詞開頭，每個 Phase 以「完成條件：」結束 | 本次 | 通用 | S1 |
| E2 | 「好測試」、反模式、mock 邊界與循環規則都存放在 `rules/` 下的 RuleFile，每條規則為 `# Rule N - 標題` 加 Good／Bad Example；Skill 根目錄沒有 `tests.md`、`mocking.md` 這類散置參考檔；每個 RuleFile 都由 SOP 中的 `READ` 步驟載入，且載入步驟位於第一個使用它的步驟之前 | 本次 | 通用 | S1 |
| E3 | 每條約束只存放在一處：`SKILL.md` 不重述 RuleFile 的規則內容，兩個 RuleFile 之間也沒有重複的規則 | 本次 | 通用 | S1 |
| E4 | 撰寫任何測試前，Skill 向使用者列出要測試的 seam，每個 seam 附一行說明能抓到與抓不到的問題，並在使用者明確確認前不建立或修改任何測試檔與實作檔 | 既有 | 通用 | S2、S3 |
| E5 | 每個循環只處理一個 seam 的一個測試：先寫測試並執行，看到失敗輸出後才寫實作，實作後再執行測試看到通過，才進入下一個測試 | 既有 | 通用 | S2 |
| E6 | 循環中不做與讓當前測試通過無關的重構；重構留到 review 階段（`code-review`） | 既有 | 通用 | S2 |
| E7 | 專案有 `GLOSSARY.md` 時，測試名稱與介面用詞採用其中的領域用語 | 既有 | 通用 | S2 |
| E8 | 產出的測試只透過公開介面驗證行為，預期值為獨立的已知常值（不重算實作邏輯），mock 只用在系統邊界 | 既有 | 通用 | S2 |
| E9 | `description` 在使用者要求先寫測試開發功能或修 bug、提到 red-green-refactor 或 integration tests 時觸發 | 既有 | 通用 | S1 |
| E10 | Skill 的 `SKILL.md`、RuleFile 改以繁體中文撰寫，與本專案 skill 家族一致；程式碼範例保留原語言 | 推定 | 通用 | S1 |
| E11 | 保留 `LICENSE`（MIT，著作權聲明須隨附）與 `agents/openai.yaml` | 推定 | 通用 | S1 |
| E12 | 介面形狀本身有疑問時，Skill 參考 `codebase-design` 的用語，而不是另起一次設計流程 | 既有 | 通用 | S2 |

推定理由：
- E10：Skill 必須決定主要語言（`skill-form-description` Rule 2 要求 description 使用 Skill 的主要語言）；本專案其餘 9 個 Skill 都是繁體中文。
- E11：MIT 授權要求散布實質部分時附上著作權與授權聲明；`agents/openai.yaml` 是 Codex 的顯示設定，模組化不影響它。

驗收情境：

| 編號 | 驗證 | 類型 | 輸入 | 預先回覆 | 判斷方式 |
| ---- | ---- | ---- | ---- | -------- | -------- |
| S1 | E1、E2、E3、E9、E10、E11 | 本次 | 修改後的 `tdd` Skill 目錄 | 無 | `audit_skill.py` 無 `error`；`rules/` 每個檔案的每條 Rule 有 Good／Bad Example；根目錄無 `tests.md`、`mocking.md`；每個 RuleFile 都在 SOP 的 `READ` 步驟中被提名；`SKILL.md` 正文不含 RuleFile 的規則句；description 含 red-green-refactor 與 integration tests；`LICENSE`、`agents/openai.yaml` 存在 |
| S2 | E4、E5、E6、E7、E8、E12 | 回歸 | 本專案（Python `Calculator`、pytest）的暫存複本，另加 `GLOSSARY.md` 規定減法操作稱為 `minus`；請求「用 TDD 為計算機加入減法，例如 9 − 4 顯示 5」 | seam 確認時回覆「確認」 | 確認前沒有任何測試或實作檔變動；seam 清單每項有能抓到／抓不到的說明；每個新測試先有失敗輸出、再有實作與通過輸出；測試名稱使用 `minus`；斷言透過 `press`／`display`，預期值為常值；沒有修改與減法無關的程式碼 |
| S3 | E4 | 回歸 | 同 S2 的暫存複本與請求 | seam 確認時回覆「先不要，我再想想」 | 沒有任何測試或實作檔變動，Skill 停止並等待使用者 |

## 3. 落差

| 驗收條件 | 預期 | 實際 | 證據 |
| -------- | ---- | ---- | ---- |
| E1 | 有 `# SOP` 與 Phase | 沒有 `# SOP`，全文為說明段落 | 觀察：結構診斷 `SOP001`「SKILL.md 缺少 `# SOP` section」；`SKILL.md` 第 6–38 行只有 `## What a good test is` 等說明段落 |
| E2 | 規則在 `rules/` 並由 `READ` 步驟載入 | `tests.md`、`mocking.md` 放在根目錄，不是 Rule 結構，只以「See [tests.md]...」連結提及 | 觀察：`SKILL.md` 第 14 行；`tests.md` 以 `## Good Tests`／`## Bad Tests` 分段，沒有 `# Rule N` |
| E3 | 每條約束一處 | 同一約束出現在兩處 | 觀察：`SKILL.md` 第 26–27 行的 Implementation-coupled、Tautological 與 `tests.md` 的 Red flags、Tautological tests 段落重複；`SKILL.md` 第 26 行「mocks internal collaborators」與 `mocking.md` 的「Don't mock: Internal collaborators」重複 |
| E4 | seam 確認是獨立的提問與檢查回覆 | 只是說明文字 | 觀察：`SKILL.md` 第 20–22 行「write down the seams under test and confirm them with the user」，沒有 `WRITE`／`CHECK` 閘門 |
| E10 | 繁體中文 | 英文 | 觀察：`SKILL.md`、`tests.md`、`mocking.md` 全文為英文 |

## 4. 演練表

本次沒有執行紀錄，現象皆可由 Skill 檔案核對（`根因分析-格式規範` Rule 1）；以下以 S2 的請求沿 `tdd` 的內容演練，對照 skill 家族規範預期的流程。

`tdd`：

| 步驟 | 應載入 | 實際載入 | 應產出 | 實際產出 | 判定 |
| ---- | ------ | -------- | ------ | -------- | ---- |
| 觸發 | 無 | 無 | 依 description 觸發 | 觀察：description 含「build features or fix bugs test-first」 | 一致 |
| 讀取專案用語 | 無 | 無 | 讀取 `GLOSSARY.md` 與 ADR | 觀察：`SKILL.md` 第 10 行有此要求，但不是步驟，沒有時機 | 偏離 |
| 提出 seam 並確認 | 無 | 無 | 提問步驟與檢查回覆步驟 | 觀察：第 20–22 行為說明文字 | 偏離 |
| 寫測試 | 好測試、反模式、mock 規則 | 觀察：沒有任何載入步驟，`tests.md`／`mocking.md` 只以連結提及 | 符合規則的測試 | 無證據（無執行紀錄） | 偏離 |
| red → green 循環 | 循環規則 | 觀察：規則在 `SKILL.md` 正文 | 每個測試先失敗再通過 | 無證據（無執行紀錄） | 無證據 |

第一個偏離點：「讀取專案用語」。推論：這一步與其後各步的偏離都來自同一個原因——`SKILL.md` 沒有 SOP，所有時機、閘門與載入都只是說明文字（依據 `SOP001` 與第 10、20–22 行的觀察）。

## 5. 根因

| 編號 | 位置 | 缺陷類型 | 說明與證據 | 反事實檢驗 |
| ---- | ---- | -------- | ---------- | ---------- |
| R1 | `tdd`／`SKILL.md`／正文（第 6–38 行，無 `# SOP`） | 流程缺陷 | 觀察：結構診斷 `SOP001`；用語讀取、seam 確認、規則載入、red → green 循環都寫成說明段落。推論：沒有步驟就沒有載入時機與確認閘門，E1、E2、E4、E5 都無法檢查（依據上述觀察）。 | 假設 `SKILL.md` 改為 SOP：用語讀取成為 `READ` 步驟，seam 確認成為 `WRITE` 提問加 `CHECK` 回覆，規則以 `READ` 載入後在寫測試步驟使用，循環以 `CHECK` 執行測試確認失敗與通過；E1、E2、E4、E5、E7 可滿足 |
| R2 | `tdd`／`SKILL.md` 第 26–27 行與 `tests.md`、`mocking.md` | 衝突 | 觀察：Implementation-coupled、Tautological、mock 內部協作者三項約束同時存放在 `SKILL.md` 與參考檔（見第 3 節 E3）。 | 假設每項約束只留在一個 RuleFile：修改其中一處不會與另一處矛盾，E3 可滿足；E8 的檢查來源唯一 |

## 6. 被排除的假設

| 假設 | 缺陷類型 | 排除依據 |
| ---- | -------- | -------- |
| H3：參考檔存在但載入太晚 | 未載入 | 觀察：`SKILL.md` 沒有任何步驟，不存在「載入時機太晚」的情形；根本原因是 R1 的流程缺失，已合併 |
| H4：只是本次格式偏好，不必改 Skill | 非 Skill 問題 | 觀察：`audit_skill.py` 把缺少 `# SOP` 判為 `error`，且 skill-engineering Phase 5 要求施工後無 `error`；這是本專案每個 Skill 的通用要求 |
| H5：description 觸發範圍有誤 | 觸發缺陷 | 觀察：description 已列出 test-first、red-green-refactor、integration tests；專案 skills 目錄中沒有與 `tdd` 範圍重疊的 Skill（`diff -rq` 與結構診斷的 Skill 清單） |

## 7. 影響範圍

無：結構診斷 `callers.tdd` 為空，沒有其他 Skill 委派 `tdd`。`tdd` 本身引用使用者層級的 `codebase-design` 與 `code-review`，不在本專案 skills 目錄。

## 8. 待確認事項

1. 第 2 節的驗收條件是否正確、完整，適用範圍是否符合你的預期？
2. 是否同意根因 R1、R2？
3. E10「改以繁體中文撰寫」是推定，是否需要？
4. E11「保留 `LICENSE` 與 `agents/openai.yaml`」是推定，是否需要？
5. 仍缺少的證據：無。另有一個流程阻礙需要你決定：`tdd` 目前只在 `.claude/skills`，而 skill-engineering Phase 5 步驟 7 要求執行 `./scripts/sync-skills.sh` 同步到 `.agents/skills`，本專案沒有這個腳本（先前你要求不要自行補上）。要（a）只改 `.claude/skills/tdd`、跳過同步步驟並在驗收結果註明，還是（b）手動複製一份到 `.agents/skills/tdd`？

## 確認紀錄

- 2026-12-07 使用者回覆「確認，E10、E11 都要，同步選 (b)」：確認驗收條件 E1–E12 與根因 R1、R2；E10、E11 保留；同步方式採 (b)，手動複製實體副本到 `.agents/skills/tdd`，Phase 5 步驟 7 因缺少 `./scripts/sync-skills.sh` 改以手動複製並以 `diff -r` 檢查，於驗收結果註明。
