# testplan 閘門紀錄

目標 spec 為 `specs/001-connect-four-online/spec.md`。依 `start.md`，一般計畫展示的預答為「確認」。本次停在選案前的語意檢查，該預答未觸發。

## Phase 2 語意檢查展示原文

測試計劃暫停，尚不可交給 `tasks`。請規格與 API 合約的維護者確認，已正常終局且仍在房內的玩家，是否會在最後一次同步滿 30 秒時失去操作資格。

- **相同前提**。小明與小華最後確認在線為 12:00:00 UTC。小明在 12:00:01 合法落下第七手直連四。兩人都未離房，期間無其他同步或狀態變更。12:00:30，小明以原憑證和新操作識別送出「再見」。以該次回應和首次唯讀訊息查詢判定結果。
- **兩種結果**。若重連資格在終局時固定，小明仍能發訊息，回應 200，訊息清單新增一筆「再見」。若終局後原期限繼續生效，回應 403 `RECONNECT_EXPIRED`，訊息清單保持原值。兩種結果都保留已確認的七手與勝方。
- **受影響的必要斷言**。FR-010、FR-012、FR-015 的終局操作資格與訊息是否保存。同一決定也影響原身分的同步快照 `canAct`，以及仍在房內的原席能否主動離房。規格允許終局聊天，合約規定對局中的操作受 30 秒期限約束，並限制逾期身分的操作。文件須明定終局先於到期時是否仍會喪失資格。
- **責任來源與建議**。建議在 `specs/001-connect-four-online/spec.md` 的 FR-010、FR-012 或入房前提明定，終局時仍有資格的原席在離房前保有聊天與離房權限，並在 `specs/001-connect-four-online/contracts/openapi.yaml` 的 `info.description`、`syncRoom`、`leaveRoom`、`sendMessage` 對齊。相關畫面與資料依據為 `specs/001-connect-four-online/ui/plan.md` §3.4、`specs/001-connect-four-online/data/data-model.dbml` 的 D1、D3。

## 預答與最終產出

- 此語意決定無預答。
- 依 SOP Phase 2 第 4 步停止，`gate.md` 為本次產出。`candidates.md`、`draft.md`、`review.md`、`checked.md` 與專案內的 `testplan.md` 尚未進入產出階段，專案檔案維持原狀。規格及合約補齊後，從 Phase 1 重新核對。
