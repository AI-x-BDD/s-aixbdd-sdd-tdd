# testplan 閘門紀錄

## Phase 4 確認測試計劃

### 展示原文

請確認 [testplan.md](project/specs/001-connect-four-online/testplan.md)。開發順序為 US1 建房對戰 → US2 斷線續局 → US3 房內聊天。

| 故事 | TDD Slice | Acceptance Journey | 獨立 NFR 案例 |
| --- | ---: | ---: | ---: |
| US1 | 19 | 1 | 0 |
| US2 | 18 | 1 | 0 |
| US3 | 11 | 1 | 0 |

- **NFR 涵蓋**：FE-01 逐手驗證對手在 2 秒內看見落子和新回合。
- **範圍排除**：依首版規格排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。
- **驗證限制**：HTTP 與背景排程可能寫入同一裁定。需隔離排程或取得交易順序，才能確認是哪一方寫入。
- **文件查核**：`{"findings":[]}`。

### 預答

確認

### 最終產出

[testplan.md](project/specs/001-connect-four-online/testplan.md) 已依 [start.md](start.md) 的預答確認，可交給 `tasks` 拆成任務。共 51 案，文件查核結束碼為 0，`findings` 為空。產品行為仍待實作後執行驗證。未提交。
