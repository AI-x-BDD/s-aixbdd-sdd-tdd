# testplan 閘門紀錄

專案路徑相對於 `project/`。本次僅進入計畫確認閘門。唯一規格具備 plan 和技術研究，目標目錄原先沒有 testplan，語意檢查未留下阻礙必要斷言的待決事項。

## Phase 4 計畫確認

### 展示原文

`specs/001-connect-four-online/testplan.md` 已完成，格式查核零項問題。開發順序為 US1 建房至終局、US2 斷線續局、US3 房內聊天。

- US1：33 個 TDD Slice、1 個 Acceptance Journey。
- US2：23 個 TDD Slice、1 個 Acceptance Journey。
- US3：15 個 TDD Slice、1 個 Acceptance Journey。
- NFR-001 由 US1 的旅程逐手檢查。落子確認後，對手頁面須在 2 秒內顯示棋步與新回合或終局。
- 首版排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單。
- HTTP 接線仍可能被排程先行裁定掩蓋，送訊缺少可隔離的公開入口。排程觸發、故障回滾與競合提交次序仍待驗證。

依 `start.md` 的預答，本版以「確認」核可。

### 預答

確認

### 最終產出

測試計畫已確認，可交給 `tasks` 拆成任務。格式查核零項問題，尚未執行功能測試。

- 專案成果：[testplan.md](project/specs/001-connect-four-online/testplan.md)
- 依序留存：[情境候選](candidates.md)、[測試規劃](draft.md)、[反向檢查](review.md)、[核對結果](checked.md)。
- 查核退出狀態為 0，標準輸出為 `{"findings":[]}`。
