# 四子棋線上雙人對戰｜測試規劃待決

Phase 2 語意閘門。逾時終局的必要斷言仍待確認，本次尚不可交給 `tasks`。

## 服務中斷跨過兩席期限，首次同步採哪個時點裁定？

- **來源**　[spec.md FR-010、FR-011](project/specs/001-connect-four-online/spec.md#L73) 規定到期時若對手在線，對手獲勝，雙方均到期則作廢。 [OpenAPI 共通規則](project/specs/001-connect-four-online/contracts/openapi.yaml#L11) 規定期限到達即生效，受影響操作須在回應前完成並保存應有裁定。 [同步合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L165) 又要求以同步前的最後確認時間判斷，兩席皆到期時作廢，且到期原身分仍可讀取裁定。 [D3 資料規劃](project/specs/001-connect-four-online/data/data-model.dbml#L117) 保存最後在線時間，已確認的終局不可改寫。
- **相同前提與觀測**　兩位原席位已開局且已確認一手。甲最後確認在線於 t=0，乙持續同步至 t=29 秒。服務在 t=29.5 秒停止，使用原資料庫於 t=59 秒恢復。在兩席期限跨過期間沒有請求或定時處理，也沒有已保存終局。甲以原憑證送出首次 `POST /api/online/rooms/{roomId}/sync`。比較該回應與回應後的保存結果，棋步與兩席最後確認時間在兩種結果中均相同。
- **兩種具體結果**　依甲實際到期的 t=30 秒判定，當時乙仍在線，首次同步須回傳並保存 `timeout`，`winnerMemberId` 為乙。依恢復後首次處理所見的兩席時間判定，t=59 秒兩席均已到期，首次同步須回傳並保存 `void`，`winnerMemberId` 為空。若重啟後的定時評估先處理，同一業務決定也適用。
- **必要決定與責任來源**　請 FR-010 的規格權責者確認，在尚未保存裁定且中斷跨過兩席期限時，是否須追溯先到期一席當下的在線狀態。請將決定同步到 B3 的同步與定時評估規則，讓首次回應及持久化的 `result`、`winnerMemberId` 有一致的斷言。
