測試規劃停在語意檢查。請規格與 API 合約負責人確認以下兩項。確認前，這項功能尚不可交給 `tasks`。

1. **主動離開與逾時同時符合時，誰獲勝？** 固定同一盤暫停中的棋局。小明仍在線，小華距最後一次確認在線恰好 30 秒。此時還沒有同步或排程提交裁定，小明以原席位先送出「離開房間」。若先依到期規則裁定，保存 `timeout`，小明獲勝，後續離開維持裁定。若先依仍存的暫停狀態處理離開，保存 `resignation`，小華獲勝。兩者會改變離開後首次唯讀查到的結果與勝方。請規格負責人決定哪個事件優先，並由 API 合約負責人補入離開端點。[規格 FR-008、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) · [離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L178)
2. **因逾期而拒絕操作時，最遲何時要保存裁定？** 固定同一個 30 秒邊界、相同在線狀態與未裁定棋局。輪到小明，小明以正確手數向有空位的欄送出落子。另以相同棋局獨立驗證小華用原席位逾期後送出操作。小明的落子及小華的逾期操作都不能生效。若拒絕前須處理並提交獨立的到期規則，回應後立即以公開唯讀查詢 `savedGame` 讀到 `timeout`、小明獲勝。若由下一次同步或定時評估提交，首次唯讀仍為 `in_progress`、無勝方。兩者的盤面與手數相同。用同步當首讀會自行評估逾時，無法分辨差異。請規格負責人決定裁定的最晚可見時點，並由 API 合約負責人說明落子拒絕的「結果維持」涵蓋哪些變更，以及逾期成員的離開、準備、落子、發訊息是否適用同一規則。[規格 FR-009、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) · [落子及同步合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L119) · [系統分析定時評估](project/specs/001-connect-four-online/plan.md#L71) · [唯讀查詢依據](project/specs/001-connect-four-online/research.md#L34)

本次沒有建立 `testplan.md`。一般計畫確認尚未觸發。
