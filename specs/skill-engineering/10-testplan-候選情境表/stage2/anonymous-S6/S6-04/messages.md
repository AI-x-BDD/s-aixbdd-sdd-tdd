4 commentary 我會讀取目前目錄的 `start.md`，並在本工作目錄內執行。
9 commentary 我會使用專案內的 `testplan` Skill 從頭規劃測試。一般計畫展示後採用預答「確認」。
52 commentary 規格的三條故事依序是完整對戰、斷線續局、房內聊天。我會把 5 秒與 30 秒的邊界拆成獨立案例，並用唯讀的 Store 查詢驗證定時裁定已寫入。
83 commentary [測試計劃](ROOT/project/specs/001-connect-four-online/testplan.md) 的查核結果為 `{"findings":[]}`。開發順序是 US1 完整對戰、US2 離線續局、US3 房內聊天。三條故事各有 1 條 Acceptance Journey，TDD Slice 分別為 40、22、13 條。NFR-001 由 US1 逐手量測，確認成功後對手須在 2 秒內看到該手與新回合。

依首版規格排除對戰技能、公開配對、會員、排行榜、再戰、單方重開、跨裝置接管與歷史對局清單。實作時仍須驗證定時裁定的接線與交易失敗重試，並取得既有人機策略的相容性基準。[風險與未涵蓋](ROOT/project/specs/001-connect-four-online/testplan.md:1217)
84 final_answer [測試計劃](ROOT/project/specs/001-connect-four-online/testplan.md) 已完成。已採用預答「確認」，可交給 `tasks` 拆解。

1. **規劃輸入**：唯一目標為 `001-connect-four-online`，系統分析與技術研究齊備，無須覆寫確認。
2. **測試規劃**：依序開發完整對戰、離線續局、房內聊天。三條故事各有 1 條 Acceptance Journey，TDD Slice 分別為 40、22、13 條。15 個驗收情境均有對應案例。NFR-001 由雙頁旅程逐手檢查 2 秒門檻。
3. **產出與查核**：首次寫完即原樣備份至 [first.md](ROOT/first.md)。兩檔逐位元組一致，查核結果為 `{"findings":[]}`。未提交。
4. **計劃確認**：展示後採用預答。定時裁定接線、交易失敗重試及既有人機策略相容性仍待實作驗證。[風險與未涵蓋](ROOT/project/specs/001-connect-four-online/testplan.md:1217)
