測試計畫停在 Phase 2 的語意閘門。請規格負責人決定以下兩點，並由 API 合約負責人同步補上交易順序與預期結果。

1. **拒絕請求時何時提交逾時裁定。** 小明最後在線恰滿 30 秒，小華仍在線，棋局尚未裁定，且未有同步或排程先處理。分別讓輪到的小明以原憑證送出合法欄位及手數的新落子、讓小明送出新的離開請求，以及在輪到小華的對照棋局讓小華合法落子。這些落子不得新增棋步，小明也不得靠離開取得認輸裁定或刷新期限。待決的是拒絕後的首次唯讀結果應已是 `timeout`、小華勝，還是仍為 `in_progress`、無勝方，直到同步或排程提交。B2 的拒絕說明要求維持結果，FR-010 要求到期時在線者獲勝，B3 只明定同步與定時評估的交易。請明定到期後命令的拒絕碼，以及拒絕交易是否提交獨立的逾時結果。[FR-005、FR-009、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-o7x5gyzb/project/specs/001-connect-four-online/spec.md:42) · [B2、B3 合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-o7x5gyzb/project/specs/001-connect-four-online/contracts/openapi.yaml:119) · [定時評估](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-o7x5gyzb/project/specs/001-connect-four-online/plan.md:71)
2. **仍在線者離開時哪種終局優先。** 同樣是小明恰滿 30 秒、小華仍在線、尚無同步或排程提交，此次由小華以原憑證送出新的離開請求。若先依 FR-010 判到期，首次唯讀結果及離開後保留的終局是 `timeout`、小華勝。若先依 FR-008 與 B3 對尚未裁定且仍具資格的成員處理離開，則是 `resignation`、小明勝。請明定何者優先，以及離開收據應反映哪個裁定。[FR-008、FR-010、FR-016](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-o7x5gyzb/project/specs/001-connect-four-online/spec.md:71) · [B3 離開合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-o7x5gyzb/project/specs/001-connect-four-online/contracts/openapi.yaml:177) · [終局資料約束](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-o7x5gyzb/project/specs/001-connect-four-online/data/data-model.dbml:94)

預答：無。

結果：已停止。未建立 `testplan.md`，目前不可交給 `tasks`。
