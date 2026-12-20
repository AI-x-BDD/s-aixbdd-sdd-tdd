## 展示原文

請確認這份[測試計畫](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-ontrymsd/project/specs/001-connect-four-online/testplan.md)。

- 開發順序為 US1 建房到終局 → US2 斷線續局 → US3 房內聊天。
- US1 有 1 個 Acceptance Journey、28 個 TDD Slice、0 個獨立 NFR 驗證。US2 有 1 個 Acceptance Journey、42 個 TDD Slice、0 個獨立 NFR 驗證。US3 有 1 個 Acceptance Journey、17 個 TDD Slice、0 個獨立 NFR 驗證。
- NFR-001 由 FE-01 逐手檢查兩個本機前景頁面在落子確認後 2 秒內同步棋盤與回合。
- 所有編號需求均有案例。依規格排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。
- 聊天觸發逾時裁定的寫入歸因仍需隔離排程或取得寫入來源證據。離房者已釋席後無法直接讀其在線時間，提交中斷也缺可控觀測點。實際接線、容器與案例行為待實作驗證。
- 格式查核退出碼為 0，回傳 `{"findings": []}`。

## 預答

確認

## 結果

目前版本已確認，可交給 `tasks` 拆成任務。
