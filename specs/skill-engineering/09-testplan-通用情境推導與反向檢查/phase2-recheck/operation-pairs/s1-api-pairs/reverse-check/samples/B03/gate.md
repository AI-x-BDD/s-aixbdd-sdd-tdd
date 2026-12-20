請確認目前版本的[測試計畫](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-79e1vfq6/project/specs/001-connect-four-online/testplan.md)。

開發順序為 US1 建房與對局 → US2 斷線與續局 → US3 房內聊天。

| 故事 | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | ---: | ---: | ---: |
| US1 | 27 | 1 | 0 |
| US2 | 25 | 1 | 0 |
| US3 | 14 | 1 | 0 |

- NFR-001 由 FE-07 驗證，從落子成功確認起，對手頁面須在 2 秒內顯示該手及新回合。
- 依規格範圍排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。
- 尚待驗證 HTTP 排程接線、聊天命令與排程之間的裁定歸因，以及資料庫交易中斷。人機選欄策略欠缺規格，延遲驗收限本機環境。
- `check_testplan.py` 結果為 `{"findings": []}`。

**預答**　確認

**結果**　目前版本已確認，可交給 `tasks` 拆成任務。
