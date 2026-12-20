## Phase 2 語意釐清

### 展示原文

測試規劃停在 Phase 2。以下三項會改變必要斷言，請規格與 API 合約負責人補定。本次尚不可交給 `tasks`。

1. **哪些命令確認在線。** 固定小明最後一次同步在第 0 秒，小華持續在線。小明在第 4 秒合法落子或成功送訊，第 5 秒由小華同步。若該命令確認小明在線，首次同步應顯示 `playing`；若只由同步確認在線，則應顯示 `paused`。請定義落子與送訊是否更新最後在線時間，以及哪些成功或拒絕結果適用。 [FR-009、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) · [OpenAPI B2～B4](project/specs/001-connect-four-online/contracts/openapi.yaml#L119)
2. **拒絕命令後，逾時裁定何時保存。** 小明正好 30 秒未確認在線，小華仍在線，排程尚未評估。小明以原憑證送出原本輪到他的合法落子，兩種處理都拒絕落子且不續期。拒絕後、同步或排程介入前唯讀查棋局，可能已保存小華勝、結果為 `timeout`，也可能仍是 `in_progress`。請定義帶期限資格檢查的準備、落子、離開及送訊，在因逾期遭拒時是否也必須在回應前提交獨立裁定。 [FR-009、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) · [B3 計畫](project/specs/001-connect-four-online/plan.md#系統介面盤點) · [OpenAPI B1～B4](project/specs/001-connect-four-online/contracts/openapi.yaml#L87)
3. **主動離開與到期裁定的優先序。** 同樣在小明正好到期、排程尚未評估時，仍在線且具資格的小華先送出離開。若先結算到期，離開完成後保存的是小華勝、結果為 `timeout`；若先依尚未裁定的對局處理認輸，保存的是小明勝、結果為 `resignation`。請定義離開交易以期限生效或已保存的終局為準，並明定首次離開完成後的裁定。 [FR-008、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) · [OpenAPI 離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L178)

### 預答

無。

### 結果

待釐清。依 SOP 停在 Phase 2，正式測試計畫尚未產出。
