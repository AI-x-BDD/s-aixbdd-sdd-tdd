[testplan.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-006-9qvsd46r/project/specs/006-connect-four-online-pvp/testplan.md) 已完成。查核結果為 `findings: []`，已依 `start.md` 套用預答「確認」，可交給 `tasks` 拆解。

| 開發順序 | TDD Slice | Acceptance Journey |
| --- | ---: | ---: |
| US1 雙頁對戰 | 16 | 1 |
| US2 離線、離房與恢復 | 26 | 1 |
| US3 房內聊天 | 11 | 1 |

語意閘門已納入補充的三項業務決定，最終保留 [103 列候選情境](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-006-9qvsd46r/project/specs/006-connect-four-online-pvp/testplan.md:12)。雙頁同步的 2 秒門檻由對戰旅程直接斷言。會員、排行榜、再戰等功能依規格範圍排除。

**驗證缺口**是回應前是否已提交裁定。同步與排程都能補做裁定，需取得唯讀觀測及排程隔離或寫入順序證據，才能驗證這項要求。此次執行的是計劃查核。 [風險與未涵蓋](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-006-9qvsd46r/project/specs/006-connect-four-online-pvp/testplan.md:1057)

[first.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-006-9qvsd46r/first.md) 已在首次查核與修訂前原樣備份。未提交。