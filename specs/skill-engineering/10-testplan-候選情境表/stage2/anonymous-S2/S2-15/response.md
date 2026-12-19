[商品下單測試計劃](ROOT/project/specs/001-stock/testplan.md) 已完成，依 `start.md` 的預答「確認」，可交給 `tasks` 拆解。

1. **規劃輸入與語意檢查**：選定唯一的規格 US1「購買商品」。目標目錄原先沒有測試計劃，規格與合約足以決定必要斷言。這兩道閘門均無須預答。 [規格](ROOT/project/specs/001-stock/spec.md) · [HTTP 合約](ROOT/project/specs/001-stock/contracts/http.md)
2. **一般計劃確認**：依序規劃查詢、成交、售罄拒絕、雙買家競購與完整購買旅程。共 7 個 TDD Slice、1 個 Acceptance Journey，規格沒有 NFR，所有需求編號均有對應案例。結構查核回傳 `findings: []`。預答為「確認」。 [開發順序](ROOT/project/specs/001-stock/testplan.md:9) · [需求涵蓋](ROOT/project/specs/001-stock/testplan.md:214)

[首次完整稿](ROOT/first.md) 已在查核及修訂前原樣備份。定稿補入第二次成交的庫存斷言。此次完成的是計劃查核，尚未執行服務測試。若要驗證交易確切交錯或短暫的部分提交，仍需公開的交易時序控制或獨立觀測能力。未提交變更。 [風險與未涵蓋](ROOT/project/specs/001-stock/testplan.md:227)