請確認 [測試計畫](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-jzrpi23x/project/specs/001-connect-four-online/testplan.md)。

| 開發順序 | User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | --- | ---: | ---: | ---: |
| 1 | 建房到終局 | 22 | 1 | 0 |
| 2 | 離線後續局 | 20 | 1 | 0 |
| 3 | 房內聊天 | 14 | 1 | 0 |

- NFR-001 由 FE-05 驗證，在本機前景雙頁確認對手於 2 秒內看到落子及新回合。
- 首版範疇外的技能、配對、會員、排行榜、再戰、單方重開、跨裝置接管及歷史清單未納入。同步門檻只適用規格指定的本機環境。
- 發訊與定時評估的裁定寫入來源、房鎖競爭的實際先後、故障回滾及既有人機策略仍有驗證限制。應用測試尚未執行。
- 格式查核通過，`findings` 為空。

更正確認展示中的案例編號。NFR-001 對應 FE-06。

**預答**　確認

**結果**　已確認本版測試計畫，可交給 `tasks` 拆成任務。
