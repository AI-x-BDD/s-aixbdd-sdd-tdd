## 語意確認閘門

### 展示原文

測試規劃停在語意確認，尚不能交給 `tasks`。請規格負責人決定以下兩項，並在 API 合約中寫明裁定順序與提交時點。

- **拒絕落子是否同時提交逾時裁定**。小明剛好離線 30 秒，小華仍在線且輪到她。房間仍為暫停，尚未裁定。小華用正確棋局、手數及欄位送出落子。若拒絕交易須保留原結果，回應後首次唯讀查詢會看到 `in_progress`。若該交易須先完成獨立的逾時裁定，落子仍不生效，首次查詢會看到 `timeout`、小華獲勝。請決定哪些拒絕回應必須反映已提交的到期裁定，包括逾期席位送出落子、準備、離開或聊天而被拒絕時。兩種結果的棋盤與手數都應相同。 [規格 FR-005、FR-010](project/specs/001-connect-four-online/spec.md) · [落子與同步合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L117) · [交易規劃](project/specs/001-connect-four-online/data/data-model.dbml#L7)
- **主動離開與逾時競合時，誰獲勝**。同一前提下，小華送出離開。若先處理仍有資格的小華離開，收據與保存結果會是 `resignation`、小明獲勝。若先提交到期裁定，保存結果會是 `timeout`、小華獲勝，離開依終局規則處理。若小華也暫離但未到期，FR-010 要求繼續等待，離開合約則要求判她認輸。請決定這兩種在線狀態下的離開結果，讓收據、勝方與首次唯讀查詢有一致的預期。 [規格 FR-008、FR-010、FR-016](project/specs/001-connect-four-online/spec.md) · [離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L176)

上述首次觀測以寫入回應後、同步或排程介入前的唯讀棋局查詢為準。正式 `testplan.md` 未建立，閘門結果已記於 [gate.md](gate.md)。 [唯讀查詢依據](project/specs/001-connect-four-online/research.md#L27)

### 預答

無。

### 結果

Phase 2 停止，待上游釐清。未建立正式 testplan.md，未進入一般測試計畫確認閘門，未提交。
