請確認 [testplan.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-vlmh0i2g/project/specs/001-connect-four-online/testplan.md)。

| 開發順序 | User Story | TDD Slice | Acceptance Journey | NFR 驗證案例 |
| --- | --- | ---: | ---: | ---: |
| 1 | US1 與朋友從建房玩到終局 | 31 | 1 | 0 |
| 2 | US2 離線後在期限內續局 | 30 | 1 | 0 |
| 3 | US3 在同一房間交換訊息 | 16 | 1 | 0 |

- **NFR 涵蓋**　FE-01 逐手檢查前六手，從服務確認起 2 秒內，對手頁面須看到新棋與回合。
- **不納入**　對戰技能、公開配對、會員、排行榜、跨裝置接管、歷史清單、線上再戰與單方重開，均依規格排除。所有 FR、NFR、SC 均列入。
- **風險與未涵蓋**　背景排程可能先寫入裁定。落子、同步及離房另有隔離的 Store 案例取證，發訊息的 HTTP 案例只能驗證回應與保存結果。部分資料寫入失敗的回滾、排程接線及完整既有人機規則仍待驗證。
- **查核結果**　退出碼 0，`{"findings":[]}`。

**預答**　確認

**結果**　依預答確認目前版本，testplan.md 已可交給 tasks 拆成任務。
