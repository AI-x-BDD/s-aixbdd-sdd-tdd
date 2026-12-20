# testplan 閘門紀錄

## Phase 4 步驟 1 展示原文

已完成 `specs/001-connect-four-online/testplan.md` 的四子棋線上雙人對戰測試計劃。請確認這個版本是否可以交給 `tasks`。

開發順序為 US1 建房至終局、US2 離線與續局、US3 房內聊天。US2 使用 US1 的對局與席位。US3 使用前兩個故事的對局與原身分續局。

| User Story | 資料庫 TDD Slice | 後端 TDD Slice | Acceptance Journey | 前端 TDD Slice | NFR 驗證 |
| --- | ---: | ---: | ---: | ---: | ---: |
| US1 建房至終局 | 2 | 24 | 1 | 3 | 0 |
| US2 離線與續局 | 20 | 8 | 1 | 1 | 0 |
| US3 房內聊天 | 0 | 13 | 1 | 2 | 0 |

- **NFR 涵蓋**。FE-01 直接檢查本機兩個前景頁面。落子確認起，對手在 2 秒內要看到該手與新回合或終局。
- **不納入**。依 `spec.md` 的 Out of Scope，排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史清單。
- **風險與未涵蓋**。獨立 Store 案能驗證落子、離房、同步和評估的保存效果。HTTP 首次讀回終局時，排程也可能是寫入者。聊天沒有證據支持等效的獨立寫入入口。另有少數只有唯讀棋局結果的案例無法讀取房間保存的暫停狀態。詳見計劃的「風險與未涵蓋」。
- **testplan 查核結果**。退出狀態為 0，標準輸出可解析，`findings` 為空。查核的是文件格式與涵蓋，應用案例尚待實作及執行。

## Phase 4 步驟 2 預答

確認

## 最終產出

`specs/001-connect-four-online/testplan.md` 已可交給 `tasks` 拆成任務。共 73 個 TDD Slice 與 3 個 Acceptance Journey。沒有執行 `tasks`，沒有提交。

階段產物 `review.md` 與 `checked.md` 保存於 `start.md` 同層。原始 `draft.md` 保留。
