# 四子棋線上雙人對戰測試計劃閘門紀錄

## 測試計劃確認

### 展示原文

請確認 `project/specs/001-connect-four-online/testplan.md`。格式查核已通過，`findings` 為 `[]`。

| 開發順序 | User Story | TDD Slice | Acceptance Journey | NFR 驗證案例 |
| --- | --- | ---: | ---: | ---: |
| 1 | US1 建房到終局 | 26 | 1 | 0 |
| 2 | US2 離線續局 | 18 | 1 | 0 |
| 3 | US3 房內聊天 | 13 | 1 | 0 |

NFR-001 由 FE-05 直接斷言本機雙頁同步須在 2 秒內完成。所有 FR、NFR、SC 均有案例對應。依規格範疇排除對戰技能、公開配對、會員、排行榜、再戰、單方重開、跨裝置接管及歷史清單。

未涵蓋的證據包括 HTTP 裁定由請求或排程寫入、離房後的歷史在線值、定時暫離的寫入者、交易中斷、併行提交順序，以及完整的人機相容性。較舊回應的交付順序仍須在實作後驗證。

### 預答

確認

預答取自 [start.md](./start.md)。本次只經過上述確認閘門。

## 最終產出

- [testplan.md](./project/specs/001-connect-four-online/testplan.md)
- `check_testplan.py` 退出狀態 0，標準輸出為 `{"findings":[]}`。
- 依預答確認目前版本，可交給 `tasks` 拆解；執行在 testplan 完成條件停止。未提交。

### 回報原文

已完成 [testplan.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/rp-6_qdt301/project/specs/001-connect-four-online/testplan.md)，共 60 個案例，格式查核通過。依 [gate.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/rp-6_qdt301/gate.md) 記錄的預答「確認」，可交給 `tasks` 拆解。

案例尚待實作後執行。HTTP 逾時裁定的寫入來源仍需隔離排程或取得寫入者證據。
