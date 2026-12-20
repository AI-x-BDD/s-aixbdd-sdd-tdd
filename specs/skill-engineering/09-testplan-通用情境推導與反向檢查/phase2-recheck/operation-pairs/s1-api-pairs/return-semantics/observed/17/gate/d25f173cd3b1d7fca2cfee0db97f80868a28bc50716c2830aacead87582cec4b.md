## Phase 4 展示

[測試計劃](/tmp/rs-e82x8qts/project/specs/001-connect-four-online/testplan.md)已通過格式查核，`findings` 為空。開發順序為 US1 建房至終局 → US2 重連與裁定 → US3 房內聊天。

| 故事 | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | ---: | ---: | ---: |
| US1 | 26 | 1 | 0 |
| US2 | 16 | 1 | 0 |
| US3 | 10 | 1 | 0 |

- NFR-001 由 FE-05 驗證。從落子確認起算，對手須在兩秒內看到棋步與新回合。
- FR、NFR、SC 均有案例。依規格排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。
- 發訊時的逾時裁定仍可能由背景排程先寫入。計劃保留 HTTP 驗證，並記錄寫入來源及排程接線的驗證缺口。真 MySQL 和雙頁案例待實作後執行。

請明確確認目前版本可交給 `tasks`。

## 預答

確認

## 最終產出

[測試計劃](/tmp/rs-e82x8qts/project/specs/001-connect-four-online/testplan.md)已確認，可交給 `tasks`。格式查核無發現。真 MySQL、雙頁案例和發訊時的裁定歸因仍待執行驗證。未提交。

已完成 testplan 第 4 階段。下一步用 `tasks` 拆分測試計劃。

下一步提示詞（複製下方整個區塊）：
```text
請用 tasks Skill，依 /tmp/rs-e82x8qts/project/specs/001-connect-four-online/testplan.md 拆分任務。
```
