## 語意待決

### 展示原文

測試計劃停在語意確認，尚不可交給 `tasks`。請規格與 API 合約負責者確認以下兩項。

1. **拒絕指令時，是否須先提交期限判定？** 固定同一局、合法欄位與正確手數，讓在線且輪到落子的一方在對手剛達 5 秒時先送落子，期間沒有同步或定時評估。兩種處理都會拒絕落子，但回應後第一次唯讀觀測，可能已保存暫停，也可能仍保存進行中，等同步或定時評估才暫停。對手剛達 30 秒且先前已暫停時，同樣的在線落子，或換由已到期、原本輪到落子的玩家送落子或離開，也可能在拒絕後立即讀到逾時勝負，或仍讀到未裁定。請定義哪些拒絕指令須在回應前提交暫停或逾時。這會決定拒絕後的房態、裁定與勝方斷言。 [FR-005](project/specs/001-connect-four-online/spec.md#L42) · [FR-009、FR-010](project/specs/001-connect-four-online/spec.md#L72) · [落子、同步與離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L119) · [定時評估](project/specs/001-connect-four-online/plan.md#L71)
2. **逾時與認輸同時可判時，哪個優先？** 固定小明在線、小華剛達 30 秒，房間已暫停且尚未裁定。小明先送出離開，期間沒有同步或定時評估。若先判逾時，小明獲勝；若先依仍具資格的小明主動離開裁定認輸，小華獲勝。請定義離開交易的裁定順序，以確定離開後首次唯讀查詢的結果與勝方。 [FR-008、FR-010](project/specs/001-connect-four-online/spec.md#L71) · [離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L178)

### 預答

無。

### 結果

依 SOP Phase 2 停止。未產出 `testplan.md`。
