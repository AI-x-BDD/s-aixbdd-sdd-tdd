## Phase 2｜必要斷言待決

測試規劃停在語意檢查。請規格權責者確認兩項逾時裁定規則，再由 B2、B3 合約與資料設計記下決定。目前無法交給 `tasks`。

1. **到期後，誰先提交裁定。** 固定一場已暫停的對局。小明剛達 30 秒，小華仍在線且具原席位操作資格。兩人的憑證正確，棋局尚未保存裁定，同步與定時評估都未執行。
   - 小華先送出新離開請求時，依 FR-010 先確認到期會保存 `timeout`，勝方為小華。依離開合約先按已保存的暫停狀態處理，則保存 `resignation`，勝方為小明。兩者都只判一次，勝方不同。
   - 在同一前提另測小華先送出一手有效格式但非其回合的落子。兩種處理都拒絕且棋盤、手數不變。若請求須先提交逾時，回應後、下一次同步或定時評估前的首次唯讀查詢會讀到 `timeout`。若裁定留給同步或排程，則會讀到 `in_progress`。請規格權責者確認到期條件生效後，離開與拒絕落子的交易必須如何處理獨立的逾時裁定，以及回應後必須已保存哪個結果。  
   [FR-005 與 US1-5](project/specs/001-connect-four-online/spec.md#user-story-1---與朋友從建房玩到終局-priority-p1) · [FR-008～FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2) · [落子、同步與離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml) · [B3 同步與定時評估](project/specs/001-connect-four-online/plan.md#系統介面盤點)

2. **首次評估延後時，判定用哪個時間。** 小明最後確認在線於第 0 秒，小華於第 27 秒。服務從第 29 秒起停機，期間沒有提交終局。第 58 秒恢復後，小明用原憑證發出第一個同步。依小明第 30 秒到期當時的在線資料，小華仍在線，結果應為 `timeout`、勝方為小華。依首次同步的第 58 秒判定，兩人都已到期，結果為 `void`、無勝方。首次同步回應與提交後的結果不同。請規格權責者確認要回溯最早可裁定時點，或只採首次評估當時的在線狀態，再讓 B3 同步及定時評估遵循同一規則。  
   [FR-010、FR-011 與 US2-4](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2) · [同步合約](project/specs/001-connect-four-online/contracts/openapi.yaml) · [B3 定時評估](project/specs/001-connect-four-online/plan.md#系統介面盤點) · [D3 最後在線資料](project/specs/001-connect-four-online/data/data-model.dbml)

## 結果

尚未取得上述決定。沒有建立 `testplan.md`，因此未到一般計畫確認閘門。
