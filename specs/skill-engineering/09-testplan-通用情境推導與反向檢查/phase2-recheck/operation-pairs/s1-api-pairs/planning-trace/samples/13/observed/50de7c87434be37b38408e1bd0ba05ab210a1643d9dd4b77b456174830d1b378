請確認 [四子棋線上雙人對戰測試計畫](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-u9iegxwu/project/specs/001-connect-four-online/testplan.md)。

開發順序為 US1 建房到終局 → US2 斷線續局 → US3 房內聊天。

| User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | ---: | ---: | ---: |
| US1 | 23 | 1 | 0 |
| US2 | 21 | 1 | 0 |
| US3 | 13 | 1 | 0 |

- NFR-001 由 FE-01 驗證。本機雙前景頁面從落子確認到對手看到棋步與回合須在 2 秒內。
- 全部 FR、NFR、SC 均有案例。對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單依規格排除。
- 風險與未涵蓋包括聊天到期裁定的寫入歸因、離房者最後在線時間的唯讀觀測，以及逐寫入點回滾。同步延遲驗證限本機雙前景頁面。
- testplan 查核退出碼為 0，`findings` 為空。

預答「確認」。

結果：已確認目前版本，可交給 `tasks` 拆成任務。
