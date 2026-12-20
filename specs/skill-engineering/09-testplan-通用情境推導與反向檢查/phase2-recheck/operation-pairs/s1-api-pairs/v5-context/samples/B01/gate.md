# 四子棋測試計畫閘門

規劃目標為專案相對路徑 `specs/001-connect-four-online/spec.md`。先完成輸入檢查。目標功能目錄及輸出目錄沒有既有測試計畫，SOP 略過覆寫確認。期限裁定以既有合約的回應前保存規則為依據。裁定歸因與唯讀觀測的限制見 [測試計畫](testplan.md) 的「風險與未涵蓋」。合併前候選已存為 [candidates.md](candidates.md)。

## 測試計畫確認

### 展示原文

`testplan.md` 已完成，格式查核結果為 `{"findings":[]}`。開發順序為 US1 → US2 → US3。US1 有 34 個 TDD Slice，US2 有 42 個，US3 有 16 個，各有 1 個 Acceptance Journey。NFR-001 由 US1 旅程逐手驗證本機雙頁在 2 秒內同步。

計畫依規格排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史清單。主要驗證限制是定時排程可能先完成裁定，現有證據不足以證明發訊請求本身寫入裁定。格式查核已通過，產品案例仍待實作後執行。

此閘門確認的是目前這一版測試計畫。

### 預答

確認

來源為 [start.md](start.md) 的一般計畫展示預答。

### 最終產出

- [testplan.md](testplan.md) 已確認，可交給 `tasks`。
- [candidates.md](candidates.md) 保留合併前候選及公開邊界。
- 技能的格式查核退出狀態為 0，JSON 為 `{"findings":[]}`。另驗算六組棋譜並核對具名 Fixture 的可用順序。
- 兩份成果存於 `start.md` 同層。未提交。
