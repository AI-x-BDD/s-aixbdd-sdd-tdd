## Phase 2 語意確認

四子棋測試計畫停在語意確認，尚不可交給 `tasks`。請規格與 API 合約維護者確認以下三項。

1. **拒絕操作時何時保存暫停或逾時裁定？** 小明仍在線且輪到他，小華剛達 5 秒或 30 秒，尚無同步或定時評估。小明送出欄、棋局與手數皆正確的落子。兩種處理都拒絕落子並保留盤面與手數。拒絕回應送出時，房間可能已保存 `paused` 或 `timeout`，也可能保留原狀，等下次同步或定時評估才保存。同一決定也影響已逾時原玩家的落子、準備、離開及發訊遭拒時是否須先保存裁定。請明定哪些拒絕路徑須在回應前提交獨立的時間判定，以及落子的拒絕碼應依哪個狀態判定。 [FR-005、FR-009、FR-010](project/specs/001-connect-four-online/spec.md) · [B3 定時評估](project/specs/001-connect-four-online/plan.md#系統介面盤點) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)
2. **主動離開與未保存的逾時裁定何者優先？** 小明仍在線且有資格，小華剛達 30 秒，房間仍在等待且尚未裁定。此時只收到小明的離開請求。若先裁定逾時，首次保存的終局是 `timeout`、小明勝。若先處理仍具資格者離開，首次保存的終局是 `resignation`、小華勝。請明定離開交易的優先順序，讓離開收據及保存的結果、勝方有明確斷言。 [FR-008、FR-010、FR-016](project/specs/001-connect-four-online/spec.md) · [OpenAPI `leaveRoom`、`syncRoom`](project/specs/001-connect-four-online/contracts/openapi.yaml)
3. **哪些命令算確認在線？** 小明上次同步後第 4 秒成功發訊，期間未再同步。到原同步時間第 5 秒時，小華仍在線並同步。若成功發訊更新在線時間，棋局仍可繼續。若只有同步更新在線時間，棋局此時暫停。這也改變 30 秒重連期限的起算點。請明定成功或遭拒的落子、準備及發訊是否更新最後在線時間。 [FR-009、FR-010、FR-012](project/specs/001-connect-four-online/spec.md) · [OpenAPI `syncRoom`、`sendMessage`、`listMessages`](project/specs/001-connect-four-online/contracts/openapi.yaml)

閘門已記錄於 [gate.md](gate.md)。

預答：無

結果：語意待決，依 Phase 2 步驟 4 停止。未產出正式測試計畫，未提交。
