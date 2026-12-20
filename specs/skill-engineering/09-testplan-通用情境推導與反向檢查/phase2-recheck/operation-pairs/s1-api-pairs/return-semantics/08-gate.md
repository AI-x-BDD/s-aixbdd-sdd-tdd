## Phase 2 語意閘門

測試計劃暫停。規格需要先決定，玩家的命令先到而同步與定時評估尚未執行時，由哪個操作確認並保存逾時裁定。這個決定會改變拒絕結果、勝方與首次讀回的狀態。這一版不能交給 `tasks`。

固定以下前提。小華在第 0 秒最後一次同步。小明在第 26 秒同步，當時棋局已暫停，且輪到小明。第 30 秒小華剛到期，小明仍在線。棋局的保存結果仍為 `in_progress`。第 30 秒的第一個操作是下列請求之一。每次使用同一前提重建棋局，在請求回應後、同步或定時評估介入前，立即用 `OnlineRoomStore.savedGame` 唯讀檢查。

- **落子。** 小明以原憑證送出正確棋局、手數及未滿欄。若命令必須先確認逾時，落子因終局遭拒，首讀已保存 `timeout`，小明獲勝。若命令依已保存的暫停狀態拒絕，首讀仍是 `in_progress`，由後續評估裁定。兩種結果都維持盤面及手數，卻需要不同的拒絕碼與結果斷言。FR-005 要求拒絕時結果維持，FR-010 要求到期時在線者獲勝。落子合約列有 `GAME_PAUSED` 與 `GAME_FINISHED`。[規格 FR-005](project/specs/001-connect-four-online/spec.md#L42) · [規格 FR-010](project/specs/001-connect-four-online/spec.md#L73) · [落子合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L119)
- **離開。** 小明以原憑證主動離開。若先確認逾時，首讀是 `timeout`、小明獲勝，離開不改判。若先處理仍具資格成員離開，首讀是 `resignation`、小華獲勝。FR-010 的逾時裁定與 FR-008 的認輸規則在此交會，會改變結果與勝方。[規格 FR-008～FR-010](project/specs/001-connect-four-online/spec.md#L71) · [離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L186)
- **發訊息。** 小明以原憑證送出合法的「你好」。如命令先確認逾時，訊息仍可提交，回應快照與首讀顯示小明逾時獲勝。如由後續同步或定時評估才確認逾時，訊息仍可提交，當下快照與首讀仍未裁定。兩種情況均不得更新最後在線時間。D4 說明訊息寫入不改結果，合約要求回傳當前快照，但未說這次請求是否須先完成獨立的逾時裁定。[發訊息合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L210) · [D4](project/specs/001-connect-four-online/data/data-model.dbml#L136)

請規格權責者在 FR-005、FR-008、FR-010 補定同一條處理順序：同步與定時評估是否為唯一逾時裁定者，或房間命令也必須先評估並提交已生效的逾時。請同時確認命令遭拒時，獨立裁定是否仍須提交，以及命令回應或首次唯讀應看到哪個結果。再由 B2、B3、B4 合約及 B3 交易設計反映決定。現有設計已指定同步和定時評估的交易，尚未指定上述命令的判定和提交時點。[B3 交易設計](project/specs/001-connect-four-online/plan.md#L71) · [技術研究 §3](project/specs/001-connect-four-online/research.md#L29)

## 預答

此語意閘門無預答。

## 最終產出

在 Phase 2 停止。未建立 `testplan.md`，未執行格式查核。上游補定規則後，從 Phase 1 重新核對輸入。
