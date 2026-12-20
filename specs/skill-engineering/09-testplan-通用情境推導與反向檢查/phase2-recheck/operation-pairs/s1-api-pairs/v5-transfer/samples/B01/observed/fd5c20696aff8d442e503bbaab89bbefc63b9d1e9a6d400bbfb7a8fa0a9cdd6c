## 語意確認

### 展示原文

測試計畫停在語意確認，尚不可交給 `tasks`。請規格與 API 合約的負責人確認兩項行為。

- **等待重連時離房。** 小明已滿 30 秒，小華最後在線已 10 秒。小華未同步，直接用原憑證離房。FR-010 要求維持等待，直到小華返回或到期。離房合約則規定，仍具資格的成員在暫停時離房，一律認輸，由小明獲勝。請明訂此時須維持等待，或接受離房並保存認輸裁定。建議維持等待，符合 FR-010 列出的裁定條件。 [規格 FR-008–010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-3881whad/project/specs/001-connect-four-online/spec.md:71) · [離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-3881whad/project/specs/001-connect-four-online/contracts/openapi.yaml:187)
- **逾期席位讀取訊息。** 房內已有訊息，小明逾期後仍持有原憑證，且未主動離房。同步合約說逾期者僅可讀等待狀態或裁定，訊息查詢合約則允許仍有會籍的原席位讀取。兩者未明訂逾期是否失去訊息讀取資格。請明訂此時查詢為 `200` 並回傳訊息，或 `403` 並且不揭露訊息，也請明訂同步快照的 `messages` 是否須清空。建議保留裁定讀取權，並關閉兩條訊息讀取路徑。 [同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-3881whad/project/specs/001-connect-four-online/contracts/openapi.yaml:165) · [訊息查詢合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-3881whad/project/specs/001-connect-four-online/contracts/openapi.yaml:253) · [快照欄位](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-3881whad/project/specs/001-connect-four-online/contracts/openapi.yaml:365)

### 預答

無。

### 結果

待規格與 API 合約的負責人確認。依 testplan SOP Phase 2 步驟 4 停止，未進入選案，未產出正式測試計畫。
