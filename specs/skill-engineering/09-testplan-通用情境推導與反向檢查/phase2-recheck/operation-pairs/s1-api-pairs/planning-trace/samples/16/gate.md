請確認 [四子棋線上雙人對戰測試計畫](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-q_jzhyxx/project/specs/001-connect-four-online/testplan.md)。

| 開發順序 | User Story | Acceptance Journey | TDD Slice | NFR 驗證 |
| --- | --- | ---: | ---: | ---: |
| 1 | US1 建房到終局 | 1 | 23 | 0 |
| 2 | US2 離線續局 | 1 | 15 | 0 |
| 3 | US3 房內聊天 | 1 | 10 | 0 |

- NFR-001 由 FE-03 斷言對手在 2 秒內看到已確認的落子和回合。
- 所有編號需求均納入。依規格範疇排除對戰技能、公開配對、會員與排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。
- 風險與未涵蓋包括 HTTP 排程可能替命令補寫裁定、聊天缺少可隔離寫入的入口、資料庫故障演練缺少控制點，以及既有人機策略缺少可執行基準。
- 計畫查核結果為 `{"findings":[]}`。查核略過另存副本的步驟。產品測試尚未執行。

預答「確認」

結果為目前版本已確認，可交給 `tasks` 拆成任務。
