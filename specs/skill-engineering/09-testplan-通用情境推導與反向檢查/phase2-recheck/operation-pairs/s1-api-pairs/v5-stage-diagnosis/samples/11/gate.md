# testplan 閘門紀錄

工作目標為 `specs/001-connect-four-online/spec.md`。Phase 1 僅有一份規格，plan 與技術研究俱全，原先沒有 testplan.md。Phase 2 的語意檢查未發現阻礙必要斷言的未決決策。先後保留 `candidates.md`、`draft.md`、`review.md`、`checked.md`。Phase 3 格式查核退出碼為 0。

## Phase 4 計劃確認

### 展示原文

已建立 [testplan.md](project/specs/001-connect-four-online/testplan.md)。開發順序為 US1「與朋友從建房玩到終局」、US2「離線後在期限內續局」、US3「在同一房間交換訊息」。

| User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | ---: | ---: | ---: |
| US1 | 22 | 1 | 0 |
| US2 | 20 | 1 | 0 |
| US3 | 9 | 1 | 0 |

- **NFR 涵蓋**：FE-01 逐手驗證本機雙前景頁從落子確認成功到對手看見該手與新回合，須在 2 秒內。
- **不納入**：依 spec 排除對戰技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管及歷史清單。全部編號需求均有案例。
- **風險與未涵蓋**：HTTP 尚無已證實的排程隔離方式。落子、離房和同步以公開 Store 與唯讀首讀補足裁定歸因。發訊只有已知 HTTP 入口，仍需可隔離的發訊交易入口或寫入順序證據。無公開中途故障控制可精準驗證指定回滾交錯。格式查核只驗文件。
- **testplan 查核結果**：`{"findings":[]}`。

請明確確認這份測試計劃，確認後可交給 `tasks`。

### 預答

確認

### 最終產出

`specs/001-connect-four-online/testplan.md` 已依預答確認，可交給 `tasks` 拆成任務。共 54 案，含 51 個 TDD Slice 與 3 條 Acceptance Journey。格式查核零項發現。
