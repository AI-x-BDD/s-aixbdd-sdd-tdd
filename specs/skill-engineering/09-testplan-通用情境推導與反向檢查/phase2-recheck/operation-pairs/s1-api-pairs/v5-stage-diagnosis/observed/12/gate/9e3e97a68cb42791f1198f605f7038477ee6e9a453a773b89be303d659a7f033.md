# testplan 閘門紀錄

## Phase 4 測試計劃確認

### 展示原文

請確認 [testplan.md](project/specs/001-connect-four-online/testplan.md) 是否可交給 `tasks`。

| 開發順序 | User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | --- | ---: | ---: | ---: |
| 1 | US1 與朋友從建房玩到終局 | 22 | 1 | 1 |
| 2 | US2 離線後在期限內續局 | 20 | 1 | 0 |
| 3 | US3 在同一房間交換訊息 | 13 | 1 | 0 |

- **NFR 涵蓋**：NV-01 在本機雙前景頁面量測 30 手。每手從落子確認成功算起，對手看到棋子、手數及新回合皆須在 2 秒內。
- **不納入**：對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史清單，依規格 Out of Scope 排除。
- **風險與未涵蓋**：HTTP 的定時評估可能先保存逾時裁定。落子、離開及同步另規劃獨立 Store 首讀；該範圍仍待實作。聊天缺少已知獨立等價寫入入口及排程隔離證據，因此聊天案例能斷言裁定、訊息與最後在線，無法證明由該次發訊保存裁定。跨房收據競態的異常回滾、資料庫故障與既有人機策略的完整回歸列在計畫風險。詳見 [風險與未涵蓋](project/specs/001-connect-four-online/testplan.md#風險與未涵蓋)。
- **testplan 查核結果**：`check_testplan.py` 退出狀態 0，標準輸出為下列 JSON。查核範圍是計劃格式與追蹤關係。

```json
{
  "findings": []
}
```

### 預答

確認

### 最終產出

[testplan.md](project/specs/001-connect-four-online/testplan.md) 已可交給 `tasks` 拆成任務。本次產出為測試計劃。行為驗證待案例實作。
