[四子棋線上雙人對戰測試計畫](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-ny9c9jfo/project/specs/001-connect-four-online/testplan.md)

| 開發順序 | User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | --- | ---: | ---: | ---: |
| 1 | US1 與朋友從建房玩到終局 | 35 | 1 | 0 |
| 2 | US2 離線後在期限內續局 | 45 | 1 | 0 |
| 3 | US3 在同一房間交換訊息 | 17 | 1 | 0 |

- **NFR 涵蓋**　US1 的雙頁旅程斷言對手在落子確認後 2 秒內看到盤面與新回合。
- **不納入**　對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史清單均在首版規格範圍外。
- **風險與未涵蓋**　應用與效能尚未實測。現有公開入口無法獨立證明聊天請求在回應前完成到期裁定，也無法證明定時處理與 HTTP 的執行先後。
- **查核結果**　`{"findings":[]}`

請確認這份測試計畫可交給 `tasks`。

預答「確認」

結果　目前版本已確認，可交給 `tasks` 拆成任務。
