## 語意確認

測試規劃停在語意確認。請規格與合約負責人釐清兩項驗收結果，釐清後才能交給 `tasks`。

- **已開局且兩席皆滿時加入。** 第三名訪客用有效房碼送出 `POST /api/online/rooms/join`。FR-002 要求回報房滿，合約也列出已開局的拒絕原因。同一請求會影響錯誤碼和畫面提示。建議明定 `ROOM_FULL` 優先，並同步合約與 UI。 [FR-002](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-ocivncq0/project/specs/001-connect-four-online/spec.md:39) · [加入合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-ocivncq0/project/specs/001-connect-four-online/contracts/openapi.yaml:83)
- **原玩家逾期後讀取聊天。** 房內已有訊息，甲剛達 30 秒且未主動離房，乙仍離線但可續局。甲持原憑證讀取時，B3 只明定逾期者可讀等待狀態或裁定，B4 則依是否仍具會籍決定是否回傳聊天。請明定 `GET /messages` 應回 `200` 與訊息或 `403`，以及 `POST /sync` 的 `messages` 是否包含歷史。建議逾期者僅讀對局狀態，並在兩個端點明訂同一授權規則。 [同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-ocivncq0/project/specs/001-connect-four-online/contracts/openapi.yaml:165) · [讀取訊息合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-ocivncq0/project/specs/001-connect-four-online/contracts/openapi.yaml:248)

**預答**　無。

**結果**　待決。依 testplan SOP Phase 2 步驟 4 停止，未產出 testplan.md，未交給 tasks。
