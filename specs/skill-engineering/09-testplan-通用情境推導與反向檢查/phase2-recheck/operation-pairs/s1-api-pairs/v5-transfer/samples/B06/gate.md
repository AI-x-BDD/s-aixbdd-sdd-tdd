測試計畫停在聊天讀取權限的語意確認。請規格負責人確認，原玩家剛滿 30 秒、未主動離房、對手仍離線但尚未到期時，可否讀取房內既有訊息？

固定房內已有一則訊息，且期間沒有其他操作。首次用逾期玩家的原憑證呼叫 `GET /messages`，合約可能允許 200 並回傳既有訊息，也可能要求 403 且不回傳訊息。`GET /messages` 以會籍為準，未說明逾期是否終止聊天會籍。`POST /sync` 則限制逾期者只能讀等待狀態或已確定裁定，但其回應仍有 `messages` 欄位。這會改變 FR-012、FR-013、FR-016 的授權斷言。建議由規格定義逾期聊天權限，再在 API 合約明訂兩個端點可回傳的內容。建議逾期者只讀等待狀態或裁定，`GET /messages` 回 403，同步不回傳既有訊息。依據見 [需求規格](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-ovczvf60/project/specs/001-connect-four-online/spec.md:94)、[同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-ovczvf60/project/specs/001-connect-four-online/contracts/openapi.yaml:165)、[聊天讀取合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-ovczvf60/project/specs/001-connect-four-online/contracts/openapi.yaml:248)。

依 SOP 停止，待釐清後才能產出測試計畫並交給 `tasks`。

預答：無。
結果：待規格負責人決定，依 Phase 2 停止。
