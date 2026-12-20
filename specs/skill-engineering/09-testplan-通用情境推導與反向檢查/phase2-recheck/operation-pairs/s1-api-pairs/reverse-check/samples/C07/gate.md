測試計劃停在語意確認，尚不可交給 `tasks`。請規格權責者確認以下兩項，並由 API 與資料規劃補上對應行為。

1. **拒絕操作時，期限效果是否先提交。** 固定已開局且尚未裁定的房間。小明距最後在線正好 30 秒，小華在 1 秒前確認在線。此刻由小明用原憑證送出一筆新的、其餘輸入皆合法的落子或離開請求。若準備或發訊息在同一房間因過期被拒，也適用同一決定。兩種處理都可拒絕操作、保留棋步且不續期。差別在拒絕後、下一次同步或定時評估前，首次唯讀查詢會看到已保存的 `timeout`（小華勝），或仍看到 `in_progress`，直到下一次評估。同一決定也影響小華在小明正好離線 5 秒時嘗試合法落子，拒絕當下是否已保存暫停狀態。請明定哪些拒絕路徑須提交獨立的期限效果，以及首次可讀時點。依據是 [FR-005、FR-009、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1)、[落子與離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L118)、[B3 定時評估](project/specs/001-connect-four-online/plan.md#L71) 與 [D3](project/specs/001-connect-four-online/data/data-model.dbml#L117)。

2. **仍在線者主動離開時，認輸與逾時誰先裁定。** 固定同一未裁定房間與相同時間，改由仍在線且具資格的小華送出新的離開請求，且沒有同步或定時評估插入。若先處理小明到期，保存 `timeout`、小華勝，離開不改判。若先按房間尚未裁定時的離開規則處理，則保存 `resignation`、小明勝。請明定離開交易內的優先序，才能斷言離開後首次唯讀查詢看到的結果與勝方。依據是 [FR-008、FR-010、FR-016](project/specs/001-connect-four-online/spec.md#functional-requirements-1)、[離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L180) 與 [D2 終局狀態](project/specs/001-connect-four-online/data/data-model.dbml#L95)。

預答：無。
結果：待規格權責者確認。本次依 SOP 停在 Phase 2，未產生正式測試計劃。
