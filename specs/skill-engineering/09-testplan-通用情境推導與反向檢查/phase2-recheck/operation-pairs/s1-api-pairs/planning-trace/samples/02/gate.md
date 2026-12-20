## 展示原文

請確認[四子棋線上雙人對戰測試計畫](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-5xfz4jn5/project/specs/001-connect-four-online/testplan.md)。

- 開發順序為 US1 建房與對戰 → US2 斷線與續局 → US3 房內聊天。
- US1 有 1 條 Acceptance Journey、28 個 TDD Slice。US2 有 1 條 Acceptance Journey、30 個 TDD Slice。US3 有 1 條 Acceptance Journey、14 個 TDD Slice。
- NFR-001 由 US1 的旅程逐手斷言。七手各自須在確認落子後 2 秒內同步到對手頁面。
- 首版排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。所有具編號需求均有案例。
- HTTP 排程可能先完成逾時裁定，發訊息也缺少可獨立驗證提交的公開入口。計畫列出無法判定寫入來源或直接觀測保存狀態的情境。
- 計畫查核結果為 `{"findings":[]}`。尚未執行產品測試。

請回覆「確認」或列出要修改的項目。

## 預答

確認

## 結果

已確認此版本的 `testplan.md`，可交給 `tasks` 拆成任務。
