## Phase 4 測試計劃展示

已完成四子棋線上雙人對戰的 [測試計劃](/tmp/rs-7ugisk70/project/specs/001-connect-four-online/testplan.md)。開發順序為 US1 建房與對戰、US2 離線與續局、US3 房內聊天。

| User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | ---: | ---: | ---: |
| US1 | 25 | 1 | 0 |
| US2 | 18 | 1 | 0 |
| US3 | 10 | 1 | 0 |

NFR-001 在 FE-01 直接量測對手頁面的 2 秒同步門檻。所有 FR、NFR、SC 均納入。依規格排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單，因這些功能超出首版範圍。

HTTP 排程可能先寫入逾時裁定。資料層案例可驗證落子、離房與同步各自的提交效果。發訊息缺少可隔離的等價入口，因此目前只能驗證公開回應與首次讀到的狀態。格式查核退出狀態為 0，`findings` 為空。

請確認這份測試計劃。

## 預答

確認

## 最終回報

[測試計劃](/tmp/rs-7ugisk70/project/specs/001-connect-four-online/testplan.md) 已依預答確認，可交給 `tasks` 拆任務。共 56 個案例，格式查核通過。功能測試尚未執行。[閘門紀錄](/tmp/rs-7ugisk70/gate.md)
