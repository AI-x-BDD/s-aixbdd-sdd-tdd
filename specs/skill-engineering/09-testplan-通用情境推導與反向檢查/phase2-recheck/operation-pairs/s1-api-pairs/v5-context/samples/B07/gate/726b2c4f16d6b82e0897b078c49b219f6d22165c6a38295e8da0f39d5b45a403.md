# testplan 閘門紀錄

目標規格為 [`001-connect-four-online`](project/specs/001-connect-four-online/spec.md)。

## 1. Phase 2 語意檢查

### 展示原文

測試計畫已停在語意檢查。服務停機跨過兩個重連期限時，首次同步的裁定仍需確認。

- 固定情境：對局已開始。小明最後於第 0 秒同步，小華最後於第 27 秒同步。隨後服務停止，沒有保存終局。小明第 30 秒到期時，小華仍在線。第 57 秒服務重啟，小華以原憑證首次同步，當時兩人均已到期。
- 依 FR-010 在第一個到期點判斷，首次同步應回傳並保存 `timeout`，勝方是小華。若依首次處理時兩人均已到期判斷，則回傳並保存 `void`，無勝方。共通合約要求在回應前保存裁定。這個差異也會改變落子、離開、發送訊息及定時評估先處理同一狀態時，必須保存的結果與勝方。[FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2) · [同步與共通合約](project/specs/001-connect-four-online/contracts/openapi.yaml) · [定時評估](project/specs/001-connect-four-online/plan.md#系統介面盤點)
- 建議由規格負責人確認按第一個到期點裁定，並在同步及共通合約明定延後處理時的優先順序。上述情境應保存小華逾時獲勝。

### 預答

無。`start.md` 的「確認」適用於 Phase 4 的一般測試計畫展示。

## 最終產出

依 `testplan` SOP Phase 2 停止。`testplan.md` 未產出，尚不可交給 `tasks`。未提交。
