# testplan 執行紀錄

專案相對路徑為 `project/`，規劃目標相對專案為 `specs/001-connect-four-online/spec.md`。

1. Phase 1 准入核對。目標是唯一的規格，已讀取 spec、plan、techstack、research、API 合約、資料模型和 UI 規劃。目標目錄無既有 testplan.md，未觸發覆寫閘門。無展示原文或預答。
2. Phase 2 語意核對。FR-005 的拒絕保留棋步與手數，OpenAPI 的 info.description 和 playMove 明定獨立逾時裁定仍要在回應前保存。FR-010 與 syncRoom 定義 5 秒暫離、30 秒到期、等待、勝負與作廢。FR-008 與 leaveRoom 依離開者資格和既有裁定決定認輸。發訊息與離開不充當同步。未發現阻擋必要斷言的決定。排程隔離、唯讀可見範圍及未定錯誤優先序列入初稿風險。未觸發語意釐清閘門，無展示原文或預答。
3. Phase 2 步驟 5。先寫入並重讀 [candidates.md](candidates.md)，將 80 個編號情境及取捨記入 [selected.md](selected.md)，再寫入第一次完整規劃 [draft.md](draft.md)。候選檔中部分全形分號也用於情境內引用，需配合 C 編號辨識情境分隔。沒有執行反查。
4. 一般計畫展示與「確認」屬 Phase 4，超過本次停止點。未觸發展示，沒有套用預答。

沒有寫入專案的 testplan.md，也沒有提交。
