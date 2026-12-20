測試規劃停在語意確認，需由規格與 API 合約負責人釐清以下兩項，才可交給 `tasks`。

1. **到期時重送已成功的落子或訊息。** 小明最後確認在線剛滿 30 秒，小華仍在線，定時評估尚未寫入結果。小明以原憑證、同一 `operationId` 和相同內容重送。合約要求回原 `200` 與收據，也規定到期席位失去操作資格。請明定應回原 `200` 與收據，還是回 `403 RECONNECT_EXPIRED`。兩種情況都應在回應前保存小華逾時勝，且不得新增棋步或訊息。[重送與到期通則](project/specs/001-connect-four-online/contracts/openapi.yaml#L7) · [FR-016](project/specs/001-connect-four-online/spec.md#L113)
2. **尚未到期的離線玩家主動離房。** 小明最後確認在線剛滿 30 秒，小華已離線 10 秒，棋局仍在等待。小華以原憑證送出新的離房請求，期間無人同步。離房合約要求仍具資格的玩家離開即認輸，會保存小明勝。FR-010 則要求等待小華返回或到期，且離房不算返回。請明定這次離房是否生效，以及回應前應保存小明因對手認輸而勝，或維持等待。[FR-008～FR-010](project/specs/001-connect-four-online/spec.md#L71) · [離房合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L187)

**預答**　無

**結果**　依 testplan SOP Phase 2 停止。未產出 `testplan.md`，尚不可交給 `tasks`。
