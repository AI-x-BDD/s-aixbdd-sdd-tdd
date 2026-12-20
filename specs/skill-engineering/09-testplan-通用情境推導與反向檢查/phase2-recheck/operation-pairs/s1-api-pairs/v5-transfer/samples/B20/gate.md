## 測試計畫確認

### 展示原文

[測試計畫](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-m6aivx41/project/specs/001-connect-four-online/testplan.md) 已完成，格式查核 `findings: []`。

| 開發順序 | 使用者故事 | TDD Slice | Acceptance Journey | 獨立 NFR 驗證 |
| --- | --- | ---: | ---: | ---: |
| 1 | US1 建房到終局 | 31 | 1 | 0 |
| 2 | US2 離線後續局 | 25 | 1 | 0 |
| 3 | US3 房內聊天 | 14 | 1 | 0 |

- FE-01 逐手驗證 NFR-001，對手自落子成功確認起須在 2 秒內看到棋子和新回合。
- 依首版規格排除線上對戰技能、公開配對、會員、排行榜、線上再戰與單方重開、跨裝置接管及歷史對局清單。
- HTTP 背景排程可能先寫入裁定。計畫以隔離的 Store 案例驗證可歸因的提交，並列出發訊息等 HTTP 路徑的取證限制。正式應用測試尚待實作。
- 查核在記憶體內略過腳本的額外存檔區塊，保留原有查核條件。

請確認這一版可交給 `tasks` 拆成任務。

### 預答

確認

### 結果

依 `start.md` 的預答完成確認。此版可交給 `tasks` 拆成任務。
