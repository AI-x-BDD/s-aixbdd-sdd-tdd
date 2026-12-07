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
