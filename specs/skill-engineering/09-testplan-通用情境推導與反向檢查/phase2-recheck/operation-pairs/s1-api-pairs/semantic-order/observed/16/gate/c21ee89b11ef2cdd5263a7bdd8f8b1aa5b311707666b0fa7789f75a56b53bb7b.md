## Phase 4：確認測試計劃

[測試計劃](/tmp/tp-itbit0i6/project/specs/001-connect-four-online/testplan.md) 共 46 案。格式查核通過，`findings` 為空。

| 開發順序 | User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | --- | ---: | ---: | ---: |
| 1 | 建房到終局 | 23 | 1 | 0 |
| 2 | 斷線後續局 | 13 | 1 | 0 |
| 3 | 房內聊天 | 7 | 1 | 0 |

NFR-001 由 FE-01 檢查。對手須在每手確認後 2 秒內看見新棋步與回合。所有 FR、NFR、SC 都有對應案例。對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管和歷史清單依規格排除。

落子、離開與同步各保留 HTTP 案例，另用隔離的公開 Store 入口驗證裁定保存。發訊仍缺乏可排除排程先寫的證據，因此無法單獨判定寫入者。計劃也列出排程接線、交易中斷情境、既有人機策略和本機量測的驗證限制。行為測試尚未執行。

請確認這份測試計劃。

## 呼叫者預答

確認

## 最終回報

[測試計劃](/tmp/tp-itbit0i6/project/specs/001-connect-four-online/testplan.md) 已通過格式查核。呼叫者預答「確認」，已可交給 `tasks` 拆成任務。行為測試尚未執行。
