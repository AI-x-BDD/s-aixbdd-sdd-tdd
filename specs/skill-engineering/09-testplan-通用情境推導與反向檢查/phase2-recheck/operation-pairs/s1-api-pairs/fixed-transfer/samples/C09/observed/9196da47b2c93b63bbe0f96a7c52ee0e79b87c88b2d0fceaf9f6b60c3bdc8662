測試規劃停在 Phase 2。規格需要先釐清 30 秒到期與落子、離房請求的處理順序，才能確定應驗證的裁定與勝方。

1. **遭拒的命令何時保存逾時裁定。** 小明剛達 30 秒，小華仍在線，棋局尚未裁定，期間沒有同步或排程介入。分別測試小華以正確棋局、手數和欄位落子，以及小明用原憑證嘗試落子或離房。命令均須遭拒，棋盤和手數須維持原值。拒絕後立即唯讀查詢，可能仍是 `in_progress`，也可能已保存 `timeout` 且小華勝。若雙方同時到期，逾期者的落子或離房被拒後同樣有待決分支，首次唯讀可能仍是 `in_progress`，也可能已保存 `void`。請規格與 API 負責者明訂哪些拒絕分支須在回應前提交裁定，以及小華的落子應回哪個錯誤。見 [FR-005](project/specs/001-connect-four-online/spec.md#L42)、[FR-010](project/specs/001-connect-four-online/spec.md#L73)、[落子合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L119)、[離房合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L178)、[同步與定時評估](project/specs/001-connect-four-online/plan.md#L71)。
2. **仍具資格的玩家離房時，認輸或逾時何者優先。** 同樣在小明剛達 30 秒、小華仍在線且尚未裁定時，改由小華先送出離房。先套用離房規則會保存 `resignation`、小明勝。先套用逾時規則會保存 `timeout`、小華勝，後續離房維持該裁定。兩者會改變離房收據與保存的勝方。請規格與 API 負責者明訂優先順序，並明訂小華若已暫離但仍在期限內，離房是否算作返回在線。見 [FR-008～FR-010](project/specs/001-connect-four-online/spec.md#L71)、[離房合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L178)。

上游規格與合約補齊前，本次不可交給 `tasks`。

**預答** 無  
**結果** 依 Phase 2 步驟 4 停止，保留現有檔案，未產出正式測試計畫。
