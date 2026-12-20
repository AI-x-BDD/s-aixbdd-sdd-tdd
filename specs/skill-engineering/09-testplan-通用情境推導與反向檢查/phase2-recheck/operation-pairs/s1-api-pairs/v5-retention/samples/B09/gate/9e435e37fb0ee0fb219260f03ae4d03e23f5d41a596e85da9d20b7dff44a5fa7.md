# testplan 閘門紀錄

## Phase 4｜一般計畫確認

### 展示原文

測試計畫查核通過，共 90 個案例。

[測試計畫](project/specs/001-connect-four-online/testplan.md) 的開發順序是建房對戰 → 斷線續局 → 房內聊天。

| User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | ---: | ---: | ---: |
| US1 建房對戰 | 33 | 1 | 0 |
| US2 斷線續局 | 38 | 1 | 0 |
| US3 房內聊天 | 16 | 1 | 0 |

- NFR-001 由 FE-01 驗收。每手成功確認後，對手須在 2 秒內看見新棋與回合狀態。
- 所有需求編號均有對應案例。依規格排除對戰技能、公開配對、會員、排行榜、跨裝置接管、歷史清單、線上再戰及單方重開。依技術研究排除 WebSocket、SSE 和 H2。
- 產品行為仍待實作後驗證。發訊與背景排程可能各自保存逾時裁定，現有公開介面無法辨別寫入者。人機測試限於可見規則，交易中途失敗待有可控注入點後驗證。
- `testplan` 查核結果為 `{"findings":[]}`，退出碼為 0。

依 `start.md` 套用預答「確認」。

### 預答

確認

來源為 [start.md](start.md) 的一般計畫確認授權。

### 最終產出

- 專案相對路徑 `specs/001-connect-four-online/testplan.md`，見 [testplan.md](project/specs/001-connect-four-online/testplan.md)。已可交給 `tasks`。
- 階段產出依順序為 [candidates.md](candidates.md)、[draft.md](draft.md)、[review.md](review.md)、[checked.md](checked.md)。
- Phase 1 無既有 testplan.md，未觸發覆寫閘門。Phase 2 的必要語意斷言可依規格和合約決定，未觸發待決閘門。Phase 3 查核退出碼為 0，標準輸出如下。

```json
{
  "findings": []
}
```
