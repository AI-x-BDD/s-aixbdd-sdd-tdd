[商品下單測試計劃](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-review-uzckpd3x/X07/project/specs/001-stock/testplan.md) 已通過查核並套用預答「確認」，可交給 `tasks` 拆解。未提交。

1. **規劃輸入**：唯一規格為 `001-stock`，已有技術計畫與技術研究，無既有測試計劃。未觸發覆寫閘門。
2. **產出查核**：首次寫完即原樣備份。之後補齊樣板固定文字，並將 Journey 編號改為 `AJ-01`，複查結果為 `findings: []`。[首次原稿](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-review-uzckpd3x/X07/first.md)
3. **計劃確認**：US1 先驗證查詢，再驗證成交、售罄與併發競購，最後驗證完整購買流程。共 6 個 TDD Slice、1 個 Acceptance Journey、0 個 NFR 驗證。規格未列 NFR，所有需求均納入。共同放行無法保證服務端交易重疊，HTTP 查詢也只能驗證回應後可見的狀態。展示後已套用預答「確認」。[風險與未涵蓋](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-review-uzckpd3x/X07/project/specs/001-stock/testplan.md:210)