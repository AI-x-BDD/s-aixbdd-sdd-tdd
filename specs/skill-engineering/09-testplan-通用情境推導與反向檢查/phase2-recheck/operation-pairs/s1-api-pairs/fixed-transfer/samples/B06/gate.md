## 展示原文

請確認 [測試計畫](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-g0cr70t_/project/specs/001-connect-four-online/testplan.md)。

- 開發順序為 US1 建房對戰 → US2 斷線續局 → US3 房內聊天。
- US1 有 23 個 TDD Slice，US2 有 22 個，US3 有 10 個。每個故事各有 1 個 Acceptance Journey，獨立 NFR 驗證案例共 0 個。
- NFR-001 由 US1 的雙頁旅程驗證。從落子確認起，對手須在 2 秒內看到棋步與新回合。
- 依規格排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單，這些功能不在首版範圍。
- HTTP 排程可能先保存逾時裁定。行棋、離開及同步以隔離的 Store 案例驗證命令自身的保存行為。聊天缺少等價的獨立入口，仍無法確認由發訊請求自行保存裁定。既有人機策略、故障時的交易交錯和實際網路延遲也未涵蓋。
- `check_testplan.py` 正常結束，回傳 `{"findings":[]}`。這是測試計畫的格式查核結果。

請明確回覆「確認」或指出要修改的內容。

## 預答

確認

## 結果

已確認目前的測試計畫，可交給 `tasks` 拆成任務。
