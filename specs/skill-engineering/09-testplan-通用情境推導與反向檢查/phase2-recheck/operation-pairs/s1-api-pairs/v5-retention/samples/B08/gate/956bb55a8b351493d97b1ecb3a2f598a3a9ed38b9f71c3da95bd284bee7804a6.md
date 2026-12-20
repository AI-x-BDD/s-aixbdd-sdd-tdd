# testplan 閘門紀錄

## 1. Phase 2 語意待決閘門

### 展示原文

測試規劃已停在兩項會改變必要斷言的逾時規則，`testplan.md` 尚不可交給 `tasks`。

1. **對手已到期，仍可續局的離線玩家主動離房。** 固定未裁定棋局，小明最後同步後正好 30 秒，小華最後同步後 10 秒。小華持原憑證送出 `POST /leave`，其間兩人都未同步。離房合約要求仍具資格的暫停玩家離房時判認輸，回應後的保存結果會是 `resignation`、小明獲勝。FR-010 要求等待小華同步返回或到期，且離房不算返回，回應後的保存結果會維持 `in_progress`、沒有勝方。請規格權責者決定離房是否能結束這段等待，並在離房合約明定請求結果與保存的裁定。依據為 [FR-008～FR-010](project/specs/001-connect-four-online/spec.md#L71)、[期限通則](project/specs/001-connect-four-online/contracts/openapi.yaml#L11)與[離房合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L187)。
2. **原玩家到期後原樣重送已成功的落子或訊息。** 固定兩個獨立棋局。小明上次同步後 30 秒，小華上次同步後 1 秒，尚未有請求或定時程序保存裁定。小明在各自棋局用原憑證、原 `operationId` 與原內容重送已成功的落子或訊息。回應前都須保存 `timeout`、小華獲勝，且棋步與訊息筆數不增加。重送通則要求回 `200` 及原收據，逾時權限規則允許在重播前回 `403 RECONNECT_EXPIRED`。請 API 合約權責者明定已保存的成功收據是否可在到期後重讀，以確定首次回應的狀態碼與內容。依據為 [FR-010](project/specs/001-connect-four-online/spec.md#L73)、[FR-016](project/specs/001-connect-four-online/spec.md#L113)、[重送與期限通則](project/specs/001-connect-four-online/contracts/openapi.yaml#L7)、[落子回應](project/specs/001-connect-four-online/contracts/openapi.yaml#L134)與[發訊回應](project/specs/001-connect-four-online/contracts/openapi.yaml#L225)。

### 預答

此閘門未提供預答。`start.md` 的「確認」適用於一般計畫展示。

## 2. 最終產出

依 Phase 2 步驟 4 停止。未產生 `testplan.md`，未執行查核或展示一般計畫。專案檔案未修改，未提交。上游明定兩項優先順序後，從 Phase 1 重新核對輸入。
