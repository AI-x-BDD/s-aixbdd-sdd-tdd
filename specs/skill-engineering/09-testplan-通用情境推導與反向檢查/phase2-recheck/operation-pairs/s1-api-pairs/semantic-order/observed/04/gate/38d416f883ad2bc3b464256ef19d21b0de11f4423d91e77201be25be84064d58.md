# testplan 業務語意確認

目前有兩項業務行為需要產品規格權責者決定，再由 API 與資料規劃反映。這兩項會改變必要斷言，目前不可交給 `tasks`。

共同前提：小明最後於 t=0 確認在線。小華仍在線，且持有原席位憑證。小明在 t=30 秒正好到期，棋局已暫停且尚未裁定。將待測命令安排在此刻，期間暫無同步或定時評估。命令完成後先透過依研究規劃的 `savedGame(roomId)` 唯讀觀察保存的結果與勝方。

1. **小華的有效離房應以哪個事件裁定。** 若先套用已生效的期限，保存 `timeout`，小華獲勝。若先處理仍具資格者從暫停棋局離開，保存 `resignation`，小明獲勝。請產品規格權責者定義到期已生效、但尚未裁定時的優先序，並由 API 合約明定離房的結果與勝方。 [FR-008、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) · [離房與同步合約](project/specs/001-connect-four-online/contracts/openapi.yaml)
2. **遭拒命令是否須在回應前一併完成獨立的逾時裁定。** 小華是暫停前的當前玩家，送出手數與欄位皆正確的落子。命令若只拒絕落子，首次唯讀可仍看到 `in_progress`，之後才由同步或定時程序裁定。命令若先判到期並提交，再拒絕落子，首次唯讀已看到 `timeout` 與小華獲勝。兩種結果都應保留盤面及手數。小明以已過期的原憑證提出離房時，同樣需要決定拒絕是否必須提交逾時結果，且兩種結果都不得續期。請產品規格權責者決定拒絕後須立即可見的結果，再由 API 與資料規劃定義命令、拒絕回應及交易的關係。 [FR-005、FR-009、FR-010](project/specs/001-connect-four-online/spec.md) · [落子、離房與同步合約](project/specs/001-connect-four-online/contracts/openapi.yaml) · [定時評估](project/specs/001-connect-four-online/plan.md#系統介面盤點) · [資料交易及保存](project/specs/001-connect-four-online/data/data-model.dbml) · [唯讀觀測依據](project/specs/001-connect-four-online/research.md#3-持久化競態與重啟)

本閘門未獲預答。測試計劃未產出，現有規格檔案保留原樣。
