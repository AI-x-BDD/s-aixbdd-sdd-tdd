## Phase 2 語意待決

### 展示原文

測試計畫停在 Phase 2。30 秒重連期限與玩家操作競合時，規格與合約還需明定何時保存裁定。正式測試計畫尚未產出，也尚不可交給 `tasks`。

固定紅方最後在線剛滿 30 秒、黃方仍在線、棋局仍保存為暫停，且同步與定時評估尚未處理這次到期。

- 紅方以原憑證送出離開請求，應收到 `403 RECONNECT_EXPIRED`。回應後立即唯讀查棋局，可能已保存黃方逾時勝，也可能仍是進行中，直到同步或定時評估才寫入。這會改變拒絕後首次讀取的斷言。
- 同一前提下，若改由仍具資格的黃方先送出離開請求，先裁定逾時會讓黃方獲勝。若先按已保存的暫停狀態判認輸，則紅方獲勝。這會改變唯一終局的原因與勝方。

請規格與 API 合約負責人明定到期與離開的處理順序，以及已拒絕的請求是否須在回應前提交逾時裁定。建議先評估已生效的期限，再處理離開，並明訂裁定的提交時點。依據見 [FR-008 至 FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-pkz8j6r_/project/specs/001-connect-four-online/spec.md:71)、[離開合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-pkz8j6r_/project/specs/001-connect-four-online/contracts/openapi.yaml:178)及[同步與定時評估](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-pkz8j6r_/project/specs/001-connect-four-online/plan.md:71)。

### 預答

無。

### 結果

必要斷言待上游決定，依 SOP Phase 2 停止。未產出正式測試計畫，未進入一般測試計畫確認。
