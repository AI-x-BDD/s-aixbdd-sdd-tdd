## 語意待決

### 展示原文

測試計畫停在語意核對。請規格與 API 合約負責人確認，原玩家在重連期限屆滿後重送已成功的落子或訊息時，應回原收據，還是拒絕重送。

同一前提是小明已成功落子或發訊息，成功回應在傳輸途中遺失。小明最後一次同步滿 30 秒，小華仍在線，房間尚未保存逾時裁定。小明使用原憑證、原 `operationId` 及相同內容重送。合約的重送條款要求回原 HTTP 200 與收據，期限及操作權限條款則可解讀為回 HTTP 403 `RECONNECT_EXPIRED`。兩種解讀都必須在回應前保存小華逾時獲勝，並保持棋步、訊息和最後在線時間原值。待確認的是 FR-010 與 FR-016 交會時的 HTTP 狀態與回應內容。建議保留原收據供原操作者確認已生效的操作，並在合約明訂這項期限例外及 `room` 應回傳的內容。 [功能規格](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-fqoezfdw/project/specs/001-connect-four-online/spec.md:73) · [API 合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-fqoezfdw/project/specs/001-connect-four-online/contracts/openapi.yaml:7)

依 `testplan` 技能的語意待決流程停止。本次未產出正式測試計畫，尚不可交給 `tasks`。 [閘門紀錄](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-fqoezfdw/gate.md)

### 預答

無。

### 結果

待規格與 API 合約負責人補定；依 Phase 2 步驟 4 停止。
