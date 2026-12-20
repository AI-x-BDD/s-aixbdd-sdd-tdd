## Phase 4｜一般測試計劃確認

測試計劃已寫入 [testplan.md](/tmp/tp-fyqvov2j/project/specs/001-connect-four-online/testplan.md)。開發順序為 US1 建房到終局 → US2 離線後續局 → US3 房內聊天。

| User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | ---: | ---: | ---: |
| US1 與朋友從建房玩到終局 | 23 | 1 | 1 |
| US2 離線後在期限內續局 | 20 | 1 | 0 |
| US3 在同一房間交換訊息 | 10 | 1 | 0 |

- NFR-001 由 NV-01 在本機雙前景頁面量測 18 手。每手從成功確認到對手看見棋步及新回合，皆須在 2 秒內。
- FR、NFR 與 SC 都有規劃案例。規格排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單。
- 到期裁定保留真 HTTP 和雙頁驗收。直接 Store 案例可隔離落子、同步、離開和定時評估的持久效果。發訊尚缺可確認的等價入口或排程控制，首次唯讀只能確認可見結果，無法單獨判定由哪個入口寫入。隔離專案尚無可執行應用，正式接線與 NFR 尚待驗證。
- `check_testplan.py` 退出碼為 0，JSON `findings` 為空。

請確認這版測試計劃。

## 預答

確認

## 最終回報

已依本次預答確認 [testplan.md](/tmp/tp-fyqvov2j/project/specs/001-connect-four-online/testplan.md)。計劃有 53 個 TDD Slice、3 條 Acceptance Journey、1 個 NFR 驗證案例。格式查核通過，可交給 `tasks`。應用行為尚待實作後驗證。
