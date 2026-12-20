請確認 [testplan.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6sw0stg7/project/specs/001-connect-four-online/testplan.md)。開發順序為 US1 線上對戰 → US2 斷線續局 → US3 房內聊天。

| User Story | 資料庫 TDD Slice | 後端 TDD Slice | 前端 TDD Slice | Acceptance Journey | 獨立 NFR 驗證 |
| --- | ---: | ---: | ---: | ---: | ---: |
| US1 | 2 | 23 | 5 | 1 | 0 |
| US2 | 22 | 24 | 1 | 1 | 0 |
| US3 | 0 | 17 | 1 | 1 | 0 |

NFR-001 由 FE-01 驗證對手在 2 秒內看見已確認落子與新回合。所有 FR、NFR、SC 均納入。依規格排除公開配對、會員、排行、對戰技能、線上再戰與單方重開、跨裝置接管及歷史清單。

查核結果為 `{"findings": []}`。尚待實測的重點是 HTTP 排程與命令的寫入歸因、聊天缺少可獨立執行的持久化入口，以及交易中斷注入。計畫也列明離席後在線時間、暫停狀態的唯讀觀測限制，以及既有人機策略細節的來源限制。

預答「確認」

結果：測試計畫已確認，可交給 `tasks` 拆成任務。
