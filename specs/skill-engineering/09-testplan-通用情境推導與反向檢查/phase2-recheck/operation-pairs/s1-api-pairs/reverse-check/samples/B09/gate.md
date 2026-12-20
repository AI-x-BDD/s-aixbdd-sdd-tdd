## 語意確認

### 展示原文

測試規劃停在語意確認。以下兩項會改變必要斷言，請規格與 API 合約維護者確認。尚未產出 `testplan.md`，本次不可交給 `tasks`。

1. **到期後重送原收據。** 同一玩家先前的落子或訊息已成功，但回應遺失。該玩家在滿 30 秒時以原憑證、原 `operationId` 和原輸入重送，對手仍在線，定時評估尚未執行。合約的重送規則要求回傳原 `200` 與原收據，期限規則則可能要求回傳 `403 RECONNECT_EXPIRED`。兩者都可在回應前保存對手逾時獲勝，且只保留原有的一筆棋步或訊息。請在合約明定同一請求的收據重播是否適用到期拒絕。 [重送與期限規則](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-e5h7b3w9/project/specs/001-connect-four-online/contracts/openapi.yaml:5)
2. **請求跨越到期界線。** 同一原席位在第 29.999 秒送達同步請求，等房間交易鎖後於第 30.001 秒才首次評估。對手在線，且尚無裁定。以送達時點判定會續期並恢復原席位。以交易內評估時點判定會保留原在線時間，並裁定對手獲勝。請在 FR-010 與同步合約明定決定重連資格的時點。 [FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-e5h7b3w9/project/specs/001-connect-four-online/spec.md:73) [同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-e5h7b3w9/project/specs/001-connect-four-online/contracts/openapi.yaml:165)

閘門紀錄見 [gate.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-e5h7b3w9/gate.md)。

### 預答

無。

### 結果

待決。依 Phase 2 停止，未產出 `testplan.md`，未進入一般測試計畫確認。
