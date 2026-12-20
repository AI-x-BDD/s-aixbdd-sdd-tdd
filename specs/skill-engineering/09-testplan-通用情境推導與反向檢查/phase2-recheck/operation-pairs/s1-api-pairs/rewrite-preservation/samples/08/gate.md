# Phase 2 業務語意待決

## 發訊交易遇到已生效的逾時勝負

相同前提為 BE-43。小明於 T 落下首手，最後在線為 T。小華最後在線為 T+26，於 T+30 以原席 Bearer 和新 operationId 向 `POST /api/online/rooms/{roomId}/messages` 送出「收到」。小明此時到期，小華仍在線。排程及其他同房請求尚未評估，請求前棋局保存為 `in_progress`。在發訊回應後、任何後續操作前，以 `savedGame` 首讀。

- `spec.md` FR-010 與 `contracts/openapi.yaml` 的 `info.description` 要求受影響的發訊操作於回應前保存已生效裁定。發訊成功後首讀應為 `timeout`，勝方為小華。
- `data/data-model.dbml` 的 D4 `Table online_messages` Note 規定訊息變更與 revision 同交易提交且「不動棋步與結果」。若此約束適用於整筆發訊交易，發訊成功後只提交訊息及 revision，首讀仍是 `in_progress`，勝方為空。兩個結果無法同時作為同一情境的持久化斷言。

請由 B4 API 合約與 D4 資料模型的負責人對齊此分支，明定發訊回應前是否必須保存逾時裁定，並明定 D4 的結果不變約束是否排除已生效的獨立裁定。BE-43 的首讀斷言待此決定。修訂來源前，本次測試規劃尚不可交給 `tasks`。
