## 展示原文

請確認 [testplan.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-lrfi0n79/project/specs/001-connect-four-online/testplan.md)。

- 開發順序為 US1 建房至終局 → US2 斷線續局 → US3 房內聊天。
- US1 有 1 條 Acceptance Journey、23 條 TDD Slice、1 條 NFR 驗證。US2 有 1 條 Acceptance Journey、26 條 TDD Slice。US3 有 1 條 Acceptance Journey、10 條 TDD Slice。
- NFR-001 由 NV-01 驗證。本機兩個前景頁共量測 60 手，每手從落子確認至對手看到新棋及回合須在 2 秒內。
- 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單依規格排除，皆在首版範圍外。
- HTTP 排程可能先完成逾時裁定，發訊息也缺少可獨立歸因的公開交易入口。等待狀態的持久化缺少唯讀邊界。完整接線、交易故障、人機選欄、先手機率及本機以外的網路條件仍有驗證限制。
- 查核結果為 `{"findings": []}`。

## 預答

確認

## 結果

依預答確認目前版本，可交給 `tasks` 拆成任務。
