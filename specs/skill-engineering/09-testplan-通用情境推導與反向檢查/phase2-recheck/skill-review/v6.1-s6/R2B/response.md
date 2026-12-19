測試規劃停在語意確認閘門。請先確認逾時裁定與房內操作的先後順序，以及逾時後的聊天讀取權限。這兩項會改變驗收斷言。

1. **規劃輸入閘門通過。** 目錄內只有一份目標規格，已有系統分析、技術研究、API 合約、資料模型與 UI 規劃。目標目錄沒有既有測試計劃，無需覆寫確認。[目標規格](project/specs/001-connect-four-online/spec.md) · [系統分析](project/specs/001-connect-four-online/plan.md)
2. **語意確認閘門待決。**

   - **逾時與操作的先後。** 固定甲剛滿 30 秒、乙仍在線且輪到乙、房間仍保存為 `paused`，同步與排程尚未處理。乙此時送出合法落子，請確認應在回應前先保存逾時裁定並回 `GAME_FINISHED`，還是先回 `GAME_PAUSED`，等同步或排程裁定。若乙在同一前提下改送離房，也請明定優先順序。先裁定會由乙獲勝，先依暫停中的離房規則處理則會由甲獲勝。建議先依請求當下的時間保存逾時裁定，並由產品規格與 API 合約明定兩個端點的行為。[FR-008～FR-010](project/specs/001-connect-four-online/spec.md) · [落子、同步與離房合約](project/specs/001-connect-four-online/contracts/openapi.yaml) · [定時評估規劃](project/specs/001-connect-four-online/plan.md)
   - **逾時後的聊天讀取權限。** 固定甲已逾時、保有原憑證且未主動離房，房內已有訊息。請確認甲呼叫 `GET /messages` 時應回 `200` 和既有訊息，還是回 `403` 且不含訊息。同步合約只授予逾時者讀取等待狀態或裁定，聊天合約則以是否仍有會籍判斷。建議由產品規格明定逾時是否終止聊天讀取權，並在 GET 合約寫出預期回應。[FR-010、FR-012、FR-013](project/specs/001-connect-four-online/spec.md) · [同步與聊天讀取合約](project/specs/001-connect-four-online/contracts/openapi.yaml)

尚未到一般計畫展示閘門，因此未套用預答「確認」。未建立 `testplan.md` 或 `first.md`，未提交，尚不可交給 `tasks`。