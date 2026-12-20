# testplan 閘門紀錄

## Phase 4 一般計畫確認

### 助理展示原文

測試計劃已完成，請確認目前版本的 `specs/001-connect-four-online/testplan.md` 是否可交給 `tasks`。

開發順序為 US1 建房至終局、US2 原席續局與期限裁定、US3 房內聊天。US2 依賴 US1 的棋局，US3 使用 US1 的原房與 US2 的原席恢復。

| User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | ---: | ---: | ---: |
| US1 | 29 | 1 | 1 |
| US2 | 21 | 1 | 0 |
| US3 | 11 | 1 | 0 |

- NFR-001 與 SC-002 由 NV-01 驗證。以 10 個獨立雙頁棋局量測，每次由落子成功起至對手看到新步和新回合均須在 2 秒內。
- 所有 FR、NFR、SC 都有對應案例。依產品規格排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。
- HTTP 的期限處理可能由定時工作先完成。落子、離房和同步保留能隔離的 Store 取證及 HTTP 接線案例；現有能力不能獨立歸因發訊本身的期限裁定，也不能唯讀查證先前命令是否已保存暫停狀態。實際排程啟用與處理先後、交易中間故障、既有 AI 的精確選欄仍未驗證。
- `check_testplan.py` 退出狀態為 0，標準輸出為 `{"findings":[]}`。這是規劃查核。遊戲功能與效能須執行案例驗證。

### 預答

確認

### 最終產出

`specs/001-connect-four-online/testplan.md` 已確認，可交給 `tasks` 拆成任務。階段紀錄依序保存在 `candidates.md`、`draft.md`、`review.md`、`checked.md`。
