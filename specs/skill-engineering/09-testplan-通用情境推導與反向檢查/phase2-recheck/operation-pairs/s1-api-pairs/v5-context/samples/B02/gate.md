# Testplan 閘門紀錄

## 1. 確認測試計劃（SOP Phase 4）

### 展示原文

[四子棋線上雙人對戰測試計劃](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/rp-l_t9k62e/project/specs/001-connect-four-online/testplan.md)已完成，共 80 個案例。

| 開發順序 | User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | --- | ---: | ---: | ---: |
| 1 | US1 與朋友從建房玩到終局 | 30 | 1 | 0 |
| 2 | US2 離線後在期限內續局 | 31 | 1 | 0 |
| 3 | US3 在同一房間交換訊息 | 16 | 1 | 0 |

- **NFR 涵蓋**：FE-01 在本機雙頁驗證落子確認後，對手在 2 秒內看到棋步與新回合。
- **不納入**：對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史清單，均依規格列為首版範圍之外。
- **風險與未涵蓋**：HTTP 排程可能先提交逾時裁定。落子、離房及同步另有隔離案例。發訊息仍缺少能證明寫入者的控制或觀測。實際排程接線、交易故障回滾及真實網路延遲尚待驗證。
- **查核結果**：`{"findings":[]}`。已通過文件查核，遊戲測試尚未執行。

請確認這份測試計劃是否可交給 `tasks`。依 `start.md` 本閘門已有預答「確認」。

### 預答

> 確認

來源為 [start.md](start.md)。

## 最終產出

- [testplan.md](project/specs/001-connect-four-online/testplan.md) 已依預答確認，可交給 `tasks` 拆任務。
- 文件查核結束狀態為 0，結果為 `{"findings":[]}`。覆寫閘門因目標原先沒有 `testplan.md` 而略過。
- 工作範圍為 testplan，未拆任務、未提交。
