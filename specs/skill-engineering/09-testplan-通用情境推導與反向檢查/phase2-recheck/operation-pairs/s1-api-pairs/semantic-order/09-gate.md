## Phase 2 · 語意閘門

《四子棋線上雙人對戰》的測試規劃停在語意閘門。兩項規格決定會改變必要斷言。在規格與 API 合約對齊前，尚不可交給 `tasks`。

1. **被拒的落子何時反映逾時裁定。** 小明持原席位憑證、仍在線，且輪到他落子。小華最後在線恰滿 30 秒。棋局已暫停，尚未寫入終局。小明以本局識別、正確手數送出一手，在其他同步或定時評估之前讀取已保存結果。這一手必須拒絕，盤面與手數維持原值。FR-005 與 `POST /moves` 要求拒絕時維持原結果。FR-010 要求對手到期且本人在線時判本人獲勝。`POST /sync` 和定時評估都有明文可以提交裁定，`POST /moves` 則未說明裁定是否必須先提交。因此首次唯讀可能看到 `in_progress`，等下一次評估才裁定，也可能立即看到 `timeout`、小明獲勝。請規格權責者確認拒絕落子時，獨立逾時裁定是否必須一併提交，並由 API 合約寫明結果不變的範圍與拒絕回應。[FR-005](project/specs/001-connect-four-online/spec.md#L42) · [FR-009／FR-010](project/specs/001-connect-four-online/spec.md#L72) · [落子合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L119) · [同步合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L156) · [定時評估](project/specs/001-connect-four-online/plan.md#L71)
2. **仍具資格的玩家離開時，認輸或逾時哪個先裁定。** 沿用同一到期前提。仍在線、持原席位憑證的小明，在小華已滿 30 秒且尚無終局時送出 `POST /leave`。若先處理離開，FR-008 與離開合約要求判 `resignation`、小華獲勝。若先處理已生效的到期條件，FR-010 要求判 `timeout`、小明獲勝，後續離開不得改判。請規格權責者確認同一請求內的裁定優先順序，並由 API 合約明定離開收據應反映的結果與勝方。已過期的小華發起離開會先遇到資格限制，無法代替此情境。[FR-008／FR-010](project/specs/001-connect-four-online/spec.md#L71) · [離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L178)

本次未產出 `testplan.md`。本閘門無預答，未進入一般計畫確認。
