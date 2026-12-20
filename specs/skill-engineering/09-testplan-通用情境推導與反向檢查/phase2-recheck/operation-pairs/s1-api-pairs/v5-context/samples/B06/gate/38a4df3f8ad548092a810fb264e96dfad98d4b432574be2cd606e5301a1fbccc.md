# testplan 閘門紀錄

## Phase 4 確認測試計劃

### 展示原文

`project/specs/001-connect-four-online/testplan.md` 已寫入，格式查核結果為 `{"findings":[]}`。

| 開發順序 | User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
|---|---|---:|---:|---:|
| 1 | US1 與朋友從建房玩到終局 | 26 | 1 | 0 |
| 2 | US2 離線後在期限內續局 | 23 | 1 | 0 |
| 3 | US3 在同一房間交換訊息 | 12 | 1 | 0 |

NFR-001 由 FE-01 在七手旅程中逐手斷言，從落子確認起算，對手須在 2 秒內看到該手及新狀態。

依首版規格排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。

現有資料無法確認 HTTP 到期裁定是否由請求或定時排程先寫入，也缺少以唯讀方式確認等待狀態已保存、讀取離席者歷史在線值，以及可靠控制交易中途失敗與鎖內時序的能力。應用與測試環境待實作，這次已完成計劃格式查核及棋步資料驗算。

請確認這版測試計劃是否可交給 `tasks`。依 `start.md` 採用本閘門預答「確認」。

### 預答

「確認」，依 [start.md](./start.md) 授權。

### 最終產出

[testplan.md](./project/specs/001-connect-four-online/testplan.md) 已完成並依預答確認，可交給 `tasks`。共 64 案，含 61 個 TDD Slice 與 3 個 Acceptance Journey。查核退出狀態為 0，`findings` 為空。沒有執行應用測試或建立提交。
