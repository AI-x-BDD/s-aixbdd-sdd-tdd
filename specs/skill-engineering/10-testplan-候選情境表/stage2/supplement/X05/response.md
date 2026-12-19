[testplan.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-review-uzckpd3x/X05/project/specs/001-connect-four-online/testplan.md) 已通過查核（`findings: []`）。計畫展示後已套用預答「確認」，可交給 `tasks` 拆分。

| 開發順序 | TDD Slice | Acceptance Journey |
| --- | ---: | ---: |
| US1 建房到終局 | 33 | 1 |
| US2 離線後續局 | 21 | 1 |
| US3 房內聊天 | 12 | 1 |

所有編號需求均納入。NFR-001 由 US1 的 Journey 直接斷言，對手須在落子確認後 2 秒內看到棋步與新回合。排程接線、交易失敗控制點、房間狀態與 revision 的唯讀觀測仍待實作時驗證。

首版已在查核與修訂前原樣備份為 [first.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-review-uzckpd3x/X05/first.md)。本輪只產出測試計畫，未執行應用測試或提交。