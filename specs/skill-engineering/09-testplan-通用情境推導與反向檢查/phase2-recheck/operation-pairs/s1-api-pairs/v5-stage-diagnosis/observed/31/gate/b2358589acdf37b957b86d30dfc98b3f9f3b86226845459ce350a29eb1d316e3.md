# testplan 閘門紀錄

本次從 Phase 2 步驟 6 接續。原始規劃是 `draft.md`。下列專案路徑由 `project` 根目錄起算；階段檔案位於 `start.md` 同層。

| 順序 | 階段 | 紀錄 |
| --- | --- | --- |
| 1 | Phase 2 步驟 6 | `review.md`，保存完整反向檢查後的規劃、公開候選與首次觀測。 |
| 2 | Phase 2 步驟 7 | `checked.md`，保存按 Rule 1～8 核對後的完整規劃。沒有新發現會阻礙必要斷言的語意待決。 |
| 3 | Phase 3 | 以本地樣板寫入 `specs/001-connect-four-online/testplan.md`。`check_testplan.py` 退出狀態為 0，標準輸出為可解析 JSON。 |

## Phase 4 步驟 1 展示原文

[testplan.md](project/specs/001-connect-four-online/testplan.md) 已寫入，格式查核通過。開發順序是 US1 建房至終局 → US2 離線續局 → US3 房內聊天。

| User Story | 資料庫 TDD Slice | 後端 TDD Slice | Acceptance Journey | 前端 TDD Slice | NFR 驗證 |
| --- | ---: | ---: | ---: | ---: | ---: |
| US1 | 2 | 17 | 1 | 3 | 0 |
| US2 | 5 | 7 | 1 | 1 | 0 |
| US3 | 0 | 8 | 1 | 0 | 0 |

- NFR-001 由 FE-01 逐手確認。兩個前景頁在本機、無附加延遲時，對手須於落子確認後 2 秒內看見新棋步與回合狀態。
- 無整條 FR、NFR、SC 排除。依規格排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。
- 風險與未涵蓋包括 HTTP 時鐘與排程接線，聊天 POST 是否自行保存逾時裁定，單獨讀取保存的 paused 房況，已離開者的時戳、交易中途失敗及跨房收據交錯、過期會員的聊天室讀取範圍，以及舊人機規則的細節。詳見 testplan.md「風險與未涵蓋」。
- 查核結果為 `{"findings":[]}`。目前驗證的是文件，尚未執行產品案例。

請明確確認這版測試計劃是否可交給 `tasks`。

## Phase 4 步驟 2 預答

確認

## 最終產出及回報

測試計劃已確認，包含 46 個案例，可交給 `tasks`。本次未提交版本控制，也未執行產品案例。

- 專案產出 `specs/001-connect-four-online/testplan.md`
- SHA-256 `e18d494aec4c0a4be4a53878c31e91c8ee5b316e482aa8908b3d9ac0638d3427`
- 階段產物 `review.md`、`checked.md`
