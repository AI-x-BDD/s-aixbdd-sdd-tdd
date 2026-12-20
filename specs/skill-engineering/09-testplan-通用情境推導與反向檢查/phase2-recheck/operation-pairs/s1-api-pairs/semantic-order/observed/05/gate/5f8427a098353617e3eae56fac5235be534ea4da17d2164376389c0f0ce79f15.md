## Phase 2：必要斷言待確認

測試規劃停在 Phase 2。請先確認同一項業務規則：**30 秒期限已到、逾時裁定尚未保存時，落子或離房是否必須先結算逾時？**

共同前提是小華已暫離，房間已暫停，棋局仍記為 `in_progress`。小明用原席位憑證保持在線，輪到小明。小華自最後確認在線正好滿 30 秒。此時小明送出請求。觀察點是請求回應後第一次唯讀查看已保存的棋局，且期間沒有其他同步或定時評估提交。

- **B2 落子**：小明送出目前棋局、正確手數與未滿欄位。若本次請求先結算逾時，應拒絕落子，已保存結果為 `timeout`、小明獲勝。若本次只按已保存的暫停狀態拒絕，則回 `GAME_PAUSED`，首次唯讀仍見 `in_progress`，等同步或定時評估完成裁定。這會改變錯誤碼、首次可讀的終局與勝方斷言。 [FR-005、FR-009～FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements) · [落子合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L119)
- **B3 離房**：小明以同一身分送出離房。若先結算逾時，離房後仍是 `timeout`、小明獲勝。若按已保存的暫停狀態先接受認輸，離房後則是 `resignation`、小華獲勝。這會改變終局類型及勝方斷言。 [FR-008～FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) · [離房合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L178)

請由規格負責人補定到期與上述命令的生效順序，再由 API 合約負責人寫明落子拒絕的錯誤碼，以及拒絕回應前是否必須保存獨立的逾時結果。現有系統分析只明定同步與定時評估的保存責任。 [系統分析 §B3](project/specs/001-connect-four-online/plan.md#L71) · [技術研究 §3](project/specs/001-connect-four-online/research.md#L29)

## 預答

無。

## 最終回報

Phase 2 待確認。未建立 `testplan.md`，尚不可交給 `tasks`。收到上游決定後，由 Phase 1 重查輸入。
