請確認這份[測試計畫](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-ffpbd0x6/project/specs/001-connect-four-online/testplan.md)。

- 開發順序為 US1 建房與對局 → US2 離線續局 → US3 房內聊天。
- US1 有 26 條 TDD Slice、1 條 Acceptance Journey、1 條 NFR 驗證。US2 有 23 條 TDD Slice、1 條 Acceptance Journey。US3 有 10 條 TDD Slice、1 條 Acceptance Journey。
- NFR-001 在本機雙前景頁面量測 20 次，要求每次對手均在落子確認後 2 秒內看到棋步及新回合。
- 全部 FR、NFR 和 SC 均納入。對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單依規格排除。
- 風險與未涵蓋包括聊天觸發逾時裁定的寫入歸因、實際排程接線與暫停狀態的單獨保存、交易中途故障回滾、人機策略相容性，以及晚到回應測試所需的時序控制。
- 格式查核結果為 `{"findings":[]}`。

預答「確認」

結果「測試計畫已可交給 `tasks` 拆成任務。」
