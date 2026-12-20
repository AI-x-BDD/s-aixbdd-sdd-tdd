## 語意確認

測試計畫停在語意確認。API 合約需先明定逾期重送的回應，才能交給 `tasks`。本次未建立 `testplan.md` 或 `candidates.md`。

原席位已成功落子或發訊，但未收到回應。當該席位距最後確認在線剛滿 30 秒、對手仍在線、逾時裁定尚未寫入時，原席位以同一憑證和 `operationId` 原樣重送。合約的重送條款指向原 `200` 與原收據，期限條款則容許 `403 RECONNECT_EXPIRED`。兩種回應都須在返回前保存對手逾時獲勝，且不得新增棋步、訊息或更新在線時間。待決的是首次回應的 HTTP 狀態與是否附原收據。 [重送與期限條款](project/specs/001-connect-four-online/contracts/openapi.yaml#L5-L11) · [落子回應](project/specs/001-connect-four-online/contracts/openapi.yaml#L120-L153) · [發訊回應](project/specs/001-connect-four-online/contracts/openapi.yaml#L211-L244)

請規格與 API 合約的負責人確認此優先順序並更新合約。建議先完成並保存逾時裁定，再回原 `200` 與收據，讓原操作者能確認先前已生效的操作。

預答：無

結果：待上游釐清，依 Phase 2 停止。
