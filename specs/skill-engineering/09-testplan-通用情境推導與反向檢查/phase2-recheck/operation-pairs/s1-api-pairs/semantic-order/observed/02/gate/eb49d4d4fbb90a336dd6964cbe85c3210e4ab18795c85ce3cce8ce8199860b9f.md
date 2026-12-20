## Phase 2 語意待決

測試規劃停在逾時裁定的語意確認。請規格與 API 合約的負責者確認以下兩項。這次沒有建立 `testplan.md`，尚不可交給 `tasks`。

1. **落子遭拒時，是否同時提交已生效的逾時裁定？** 固定小明恰好 30 秒未確認在線、小華仍在線且輪到小華、棋局尚未裁定，也沒有同步或排程先介入。小華以原憑證送出新操作，帶正確棋局與手數，但指定第 8 欄。兩種處理都拒絕落子並保留棋盤與手數。若命令同時提交獨立裁定，拒絕後的首次唯讀查詢會讀到 `timeout`、小華獲勝。若裁定只由下一次同步或排程提交，首次唯讀查詢仍是 `in_progress`。請規格負責者確認 FR-005 的結果不變是否只限制落子造成的變更，並請 API 與系統分析負責者指定 `moves` 是否須在拒絕回應前提交獨立裁定。這會決定首次持久化結果的斷言。 [FR-005](project/specs/001-connect-four-online/spec.md#L42) · [FR-010](project/specs/001-connect-four-online/spec.md#L73) · [`moves`](project/specs/001-connect-four-online/contracts/openapi.yaml#L119) · [B3 定時評估](project/specs/001-connect-four-online/plan.md#L71) · [房間交易](project/specs/001-connect-four-online/data/data-model.dbml#L7)
2. **合法離開和已生效的逾時同時待處理時，誰獲勝？** 沿用小明恰好到期、小華仍在線、尚未裁定且無其他請求介入的前提。改由小華以原憑證提交新的 `leave`。若先提交逾時裁定，再處理終局離開，首次讀到的結果是 `timeout`、小華獲勝。若先依未裁定棋局處理認輸，結果是 `resignation`、小明獲勝。兩條路徑都只會裁定一次，勝方卻不同。請規格負責者決定優先順序，並請 API 負責者明定首次離開收據與保存結果應反映哪個裁定。 [FR-008、FR-010](project/specs/001-connect-four-online/spec.md#L71) · [FR-016](project/specs/001-connect-four-online/spec.md#L113) · [`leave`](project/specs/001-connect-four-online/contracts/openapi.yaml#L178) · [逾時交易](project/specs/001-connect-four-online/research.md#L29)

預答：無。

## 最終回報

逾時裁定的提交時點與認輸競合的優先順序尚待確認。未建立 `testplan.md`，尚不可交給 `tasks`。
