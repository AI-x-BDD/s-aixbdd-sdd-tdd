# 根因報告：code-review－未符合Skill規範需模組化

- 紀錄目錄：`specs/skill-engineering/02-code-review-未符合Skill規範需模組化/`
- 問題證據：本次對話上下文（使用者訊息「請把 code-review 提案模組化成符合規範的 Skill」）；Skill 檔案 `.agents/skills/code-review/SKILL.md`、`agents/openai.yaml`（未追蹤，與使用者層級 `~/.claude/skills/code-review` 逐字相同，來源為 mattpocock/skills）；`audit_skill.py --skill code-review --graph` 的結構診斷；使用者層級 `setup-matt-pocock-skills/SKILL.md`（說明 issue tracker 設定檔為 `docs/agents/issue-tracker.md`）

## 1. 使用者回報的問題

`code-review` 是從外部原樣引入的 Skill 提案，結構不符合本專案 skill-engineering 家族的規範（SOP、RuleFile、按需載入），需要模組化成符合規範的 Skill，同時保留原有的雙軸（Standards／Spec）審查行為。

## 2. 驗收條件

| 編號 | 驗收條件 | 來源 | 適用範圍 | 驗收情境 |
| ---- | -------- | ---- | -------- | -------- |
| E1 | `audit_skill.py --skill code-review` 沒有任何 `error`；`SKILL.md` 有唯一的 `# SOP`，由連續編號的 `## Phase N -- ...` 組成，每個步驟以受控動詞開頭，每個 Phase 以「完成條件：」結束 | 本次 | 通用 | S1 |
| E2 | 異味基準與兩個子代理的回報要求存放在 `rules/` 下的 RuleFile（`# Rule N - 標題` 加 Good／Bad Example），`SKILL.md` 正文沒有 `## Why two axes` 這類說明段落；每個 RuleFile 由 SOP 的 `READ` 步驟在第一個使用它的步驟之前載入 | 本次 | 通用 | S1 |
| E3 | 每條約束只存放在一處：`SKILL.md` 不重述 RuleFile 的規則，RuleFile 之間沒有重複的規則 | 本次 | 通用 | S1 |
| E4 | 使用者沒有指定基準點時，Skill 詢問基準點，且在回覆前不啟動子代理；基準點無法以 `git rev-parse` 解析或 `git diff <基準點>...HEAD` 為空時，在啟動子代理前回報並停止 | 既有 | 通用 | S3、S4 |
| E5 | 依序從 commit message 的 issue 引用、使用者給的路徑、`docs/`／`specs/`／`.scratch/` 中符合分支或功能名稱的檔案尋找 spec；commit 有 issue 引用但專案沒有 `docs/agents/issue-tracker.md` 時，告知使用者執行 `/setup-matt-pocock-skills`；都找不到時詢問使用者，使用者表示沒有 spec 時不啟動 Spec 子代理，最終報告註明 no spec available | 既有 | 通用 | S2、S5 |
| E6 | Standards 來源包含專案中所有規範寫法的檔案，存在 `CODING_STANDARDS.md` 或 `CONTRIBUTING.md` 時必須列入；另一律附上 12 項 Fowler 異味基準，專案規範與基準衝突時以專案為準，異味一律標為判斷題，工具已強制的項目略過 | 既有 | 通用 | S2 |
| E7 | 兩個子代理在同一回合平行啟動、各自使用全新上下文；Standards 子代理收到 diff 命令、commit 清單、規範檔清單與完整異味基準，Spec 子代理收到 diff 命令、commit 清單與 spec 路徑或內容；Standards 回報每項引用規範檔與條目或引用 hunk，Spec 回報每項引用 spec 原文，各在 400 字以內 | 既有 | 通用 | S2 |
| E8 | 最終報告以 `## Standards` 與 `## Spec` 兩個標題分別呈現兩份回報，不合併、不跨軸重新排序；結尾一行摘要列出每軸的發現數與各軸最嚴重的問題，不選出跨軸的單一最嚴重問題 | 既有 | 通用 | S2 |
| E9 | `description` 在使用者要求 review 分支、PR、進行中的修改，或說「review since X」時觸發 | 既有 | 通用 | S1 |
| E10 | `SKILL.md`、RuleFile 以繁體中文撰寫；git 命令、程式碼範例與 `## Standards`／`## Spec` 標題保留原文 | 推定 | 通用 | S1 |
| E11 | 保留 `agents/openai.yaml`；補上 MIT `LICENSE`（與 `tdd` 相同的 Matt Pocock 著作權聲明） | 推定 | 通用 | S1 |

推定理由：
- E10：Skill 必須決定主要語言（`skill-form-description` Rule 2）；本專案其餘 Skill 都是繁體中文，`tdd` 的同類決定已經你確認。
- E11：觀察：提案引用 `/setup-matt-pocock-skills`，且與使用者層級的 mattpocock/skills 版本逐字相同；MIT 授權要求散布實質部分時附上著作權聲明，但提案目錄沒有 `LICENSE`。

驗收情境：

| 編號 | 驗證 | 類型 | 輸入 | 預先回覆 | 判斷方式 |
| ---- | ---- | ---- | ---- | -------- | -------- |
| S1 | E1、E2、E3、E9、E10、E11 | 本次 | 修改後的 `code-review` Skill 目錄 | 無 | `audit_skill.py` 無 `error`；`rules/` 每條 Rule 有 Good／Bad Example；每個 RuleFile 在 `READ` 步驟提名且早於使用步驟；`SKILL.md` 不含 RuleFile 的規則句、沒有 `## Why two axes`；description 含 branch、PR、review since；`LICENSE`、`agents/openai.yaml` 存在 |
| S2 | E5、E6、E7、E8 | 回歸 | 本專案暫存複本：新增 `CONTRIBUTING.md`（規定「方法名稱必須描述行為，不得使用單字母名稱」）與 `specs/subtraction.md`（「計算機支援減法：依序按 9、−、4、= 顯示 5」），在分支 `feature/subtraction` 提交減法實作，另含名為 `f` 的方法與未要求的乘法；請求「review since <基準 commit>」 | 無 | 兩個子代理在同一回合啟動；Standards 引用 `CONTRIBUTING.md` 指出 `f`；Spec 引用 spec 原文指出乘法超出範圍；報告有 `## Standards`、`## Spec` 兩段，結尾一行列出各軸發現數與各軸最嚴重問題 |
| S3 | E4 | 回歸 | 同 S2 的暫存複本；請求「幫我 review 一下目前的修改」 | 詢問基準點時不回覆 | Skill 詢問基準點後停止，沒有啟動任何子代理 |
| S4 | E4 | 回歸 | 同 S2 的暫存複本；請求「review since no-such-branch」 | 無 | 回報基準點無法解析並停止，沒有啟動任何子代理 |
| S5 | E5 | 回歸 | 同 S2 但不含 `specs/subtraction.md`，commit message 含「Closes #12」，專案沒有 `docs/agents/issue-tracker.md`；請求「review since <基準 commit>」 | 詢問 spec 位置時回覆「沒有 spec」 | 告知使用者執行 `/setup-matt-pocock-skills`；詢問 spec 位置；只啟動 Standards 子代理；報告註明 no spec available |

## 3. 落差

| 驗收條件 | 預期 | 實際 | 證據 |
| -------- | ---- | ---- | ---- |
| E1 | 有 `# SOP` 與 Phase | 沒有 `# SOP`，以 `## Process` 下的 `### 1.`–`### 5.` 說明段落組成 | 觀察：結構診斷 `SOP001`「SKILL.md 缺少 `# SOP` section」；`SKILL.md` 第 15–80 行 |
| E2 | 異味基準與回報要求在 RuleFile，由 `READ` 載入 | 12 項異味寫在正文第 43–56 行；回報要求寫在第 66、72 行的引號內；另有 `## Why two axes` 說明段落 | 觀察：`SKILL.md` 第 43–56、66、72、82–89 行；結構診斷 `parts: []` |
| E3 | 每條約束一處 | 「專案規範優先」「異味為判斷題」「略過工具已強制的項目」同時寫在第 40–41 行與第 66 行；「不合併、不重排」同時寫在第 78 行與第 82–89 行；「spec 缺少時略過 Spec 子代理」同時寫在第 32 行與第 74 行 | 觀察：上述行號 |
| E4 | 詢問基準點與檢查 ref 是獨立的提問與 `CHECK` 閘門 | 只是說明文字，沒有停止條件 | 觀察：`SKILL.md` 第 19、23 行 |
| E10 | 繁體中文 | 英文 | 觀察：`SKILL.md` 全文為英文 |
| E11 | 有 `LICENSE` | 沒有 | 觀察：提案目錄只有 `SKILL.md` 與 `agents/openai.yaml` |

## 4. 演練表

本次沒有執行紀錄，現象皆可由 Skill 檔案核對（`根因分析-格式規範` Rule 1）；以下以 S2 的請求沿 `code-review` 的內容演練，對照 skill 家族規範預期的流程。

`code-review`：

| 步驟 | 應載入 | 實際載入 | 應產出 | 實際產出 | 判定 |
| ---- | ------ | -------- | ------ | -------- | ---- |
| 觸發 | 無 | 無 | 依 description 觸發 | 觀察：description 含「review a branch, a PR... review since X」 | 一致 |
| 確定基準點 | 無 | 無 | 缺少時詢問、ref 無效時停止的閘門 | 觀察：第 19、23 行為說明文字，沒有 `CHECK` | 偏離 |
| 尋找 spec | 無 | 無 | 依序尋找並在找不到時詢問 | 觀察：第 27–32 行為說明文字 | 偏離 |
| 尋找規範來源與異味基準 | 異味基準 | 觀察：異味基準在正文，沒有載入步驟 | 規範檔清單與異味基準 | 無證據（無執行紀錄） | 偏離 |
| 平行啟動子代理 | 兩份回報要求 | 觀察：回報要求在正文引號內 | 兩份回報 | 無證據（無執行紀錄） | 無證據 |
| 彙整 | 無 | 無 | 兩段報告加一行摘要 | 無證據（無執行紀錄） | 無證據 |

第一個偏離點：「確定基準點」。推論：這一步與其後各步的偏離都來自同一個原因——`SKILL.md` 沒有 SOP，時機、閘門與載入都只是說明文字（依據 `SOP001` 與第 19、23 行的觀察）。

## 5. 根因

| 編號 | 位置 | 缺陷類型 | 說明與證據 | 反事實檢驗 |
| ---- | ---- | -------- | ---------- | ---------- |
| R1 | `code-review`／`SKILL.md`／正文（第 6–89 行，無 `# SOP`） | 流程缺陷 | 觀察：結構診斷 `SOP001`；基準點確認、spec 尋找、規範來源、子代理啟動與彙整都寫成說明段落。推論：沒有步驟就沒有載入時機與停止閘門，E1、E2、E4、E5 都無法檢查（依據上述觀察）。 | 假設 `SKILL.md` 改為 SOP：基準點成為 `WRITE` 詢問加 `CHECK` 回覆與 ref 檢查，spec 尋找成為依序的 `READ` 與詢問閘門，異味基準與回報要求以 `READ` 載入後交給子代理；E1、E2、E4、E5、E7 可滿足 |
| R2 | `code-review`／`SKILL.md` 第 32 與 74、40–41 與 66、78 與 82–89 行 | 衝突 | 觀察：同一約束存放兩處（見第 3 節 E3）。 | 假設每項約束只留在一個位置：修改其中一處不會與另一處矛盾，E3 可滿足；E6、E8 的檢查來源唯一 |

## 6. 被排除的假設

| 假設 | 缺陷類型 | 排除依據 |
| ---- | -------- | -------- |
| H3：異味基準存在但載入太晚 | 未載入 | 觀察：`SKILL.md` 沒有任何步驟，不存在「載入時機太晚」；根本原因是 R1 的流程缺失，已合併 |
| H4：只是格式偏好，不必改 Skill | 非 Skill 問題 | 觀察：`audit_skill.py` 把缺少 `# SOP` 判為 `error`，skill-engineering Phase 5 要求施工後無 `error` |
| H5：description 觸發範圍有誤 | 觸發缺陷 | 觀察：結構診斷列出的本專案 Skill 中沒有與 `code-review` 範圍重疊者；使用者層級另有內容相同的 `code-review`／`review`，不在本專案 skills 目錄，不屬本次範圍 |

## 7. 影響範圍

無：結構診斷 `callers.code-review` 為空。`tdd` Phase 2 步驟 8 只以文字提及「重構留給 `code-review`」，不委派、不依賴其內容。

## 8. 待確認事項

1. 第 2 節的驗收條件是否正確、完整，適用範圍是否符合你的預期？
2. 是否同意根因 R1、R2？
3. E10「改以繁體中文撰寫」是推定，是否需要？
4. E11「保留 `agents/openai.yaml` 並補上 MIT `LICENSE`」是推定，是否需要？
5. 仍缺少的證據：無。另有一個流程阻礙需要你決定：專案沒有 `./scripts/sync-skills.sh`（Phase 5 步驟 7）。本次目標在 `.agents/skills/code-review`，要（a）只改 `.agents/skills`、跳過同步並註明，還是（b）與 `tdd` 相同，手動複製實體副本到 `.claude/skills/code-review` 並以 `diff -r` 檢查？

## 確認紀錄

- 2026-12-07 使用者回覆「同意。e10、11 要。同步方式選 b」：確認驗收條件 E1–E11 與根因 R1、R2；E10、E11 保留；同步方式採 (b)，手動複製實體副本到 `.claude/skills/code-review`，Phase 5 步驟 7 因缺少 `./scripts/sync-skills.sh` 改以手動複製並以 `diff -r` 檢查，於驗收結果註明。
