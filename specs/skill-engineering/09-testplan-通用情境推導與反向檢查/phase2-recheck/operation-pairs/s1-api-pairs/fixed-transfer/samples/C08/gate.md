測試規劃停在語意檢查。請規格權責者確認下列兩項裁定，並同步更新 API 合約。目前尚不可交給 `tasks`。

1. **拒絕操作時何時提交逾時裁定？** 固定一局尚未裁定的棋局，甲恰滿 30 秒未確認在線，乙仍在線。甲用原憑證提交原本輪到自己的合法欄位落子，或在相同前提下送出離開。兩者都須拒絕，且不能續期、落子或判認輸。若期間沒有同步或定時評估，回應後首次唯讀查詢可能仍讀到 `in_progress`，也可能已讀到 `timeout`、乙勝。若兩人同時屆期，後者則是 `void`。請確認拒絕的請求是否須在回應前獨立提交逾時裁定，以及落子拒絕的結果不變條款是否涵蓋該裁定。[FR-005](project/specs/001-connect-four-online/spec.md#functional-requirements) · [FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2) · [落子、同步與離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L119)
2. **仍在線的玩家離開時，哪個裁定優先？** 沿用甲恰滿 30 秒、乙仍在線、棋局尚未裁定的前提，改由乙用原憑證送出離開。若先處理逾時，應保留 `timeout`、乙勝。若先處理合約允許的離開，應保存 `resignation`、甲勝。請確認離開收據及回應後首次唯讀查詢應對應哪個終局。[FR-008、FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2) · [離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L178)

- 預答：無。
- 結果：待規格權責者補定，依 testplan SOP Phase 2 停止。
