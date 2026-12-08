
# Context7

凡是需要查詢 library／framework／SDK／API／CLI 工具的文件、設定步驟、版本遷移說明，**無須使用者另行要求，直接以 Context7 MCP** (`mcp__context7__resolve-library-id` → `mcp__context7__query-docs`) 取得最新文件後再動作。即使是熟悉的套件（Vue、Vite、Pinia、Element Plus、Tailwind、Nuxt 等）也應優先查詢——訓練資料可能未反映最新變動。不適用情境：重構、從頭撰寫腳本、除錯業務邏輯、code review、通用程式概念。

# graphify
- **graphify** (`~/.claude/skills/graphify/SKILL.md`) - any input to knowledge graph. Trigger: `/graphify`
When the user types `/graphify`, invoke the Skill tool with `skill: "graphify"` before doing anything else.

# 回覆方式

- 問「有沒有做完」「哪裡不一樣」這類核對問題時，直接說出差異或沒做完的那一項，其他一句話帶過；全部一致時只說「都做完了」。不要把每一項列成表格、用符號標記，再讓使用者自己找差異；使用者要求完整清單時才列表。
- 只要求「確認下一步」時，只回答下一步是什麼（可附依據），不要順勢丟出實作階段才需要決定的設計選項或待回覆的問題；設計點留到使用者說要開始實作時再提。
- 問「整體要改什麼」時，先盤點完所有影響，再一次給出完整、分區的變更清單（例如範例、樣板、rules、SOP、不改的部分、驗收）；不要先答一部分，再用「還有一個……」分批補充。

# 讀外部網頁

找資料、看文章、查已登入的網站或第三方後台時，先用 `browser-harness`（接我真實的 Chrome）。不要用 `agent-browser`、`defuddle`、WebFetch、`curl` 這類容易被反爬擋下的方式。這條只管讀外部網頁；開發與測試自己的專案照原本做法，不受影響。

# Herdr
使用者要求用 Herdr（開 pane、啟動 Codex／Claude 等 agent、傳話給 agent、多個 session 協作）時，先跑 `herdr --skill` 讀使用說明，再照說明操作；指令語法以 `herdr --help`、`herdr agent` 等輸出為準。說明書要求先確認 `HERDR_ENV=1`（在 Herdr pane 內），不在就停下並告知使用者。
