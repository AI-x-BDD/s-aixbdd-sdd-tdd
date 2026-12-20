## 閘門展示原文

**測試計畫停在 Phase 2，尚不可交給 `tasks`。** 請規格負責人確認下列行為，再由 API 與資料設計反映決定。

1. **拒絕操作時，誰提交已生效的暫停或裁定？** 固定小明最後在線為第 0 秒，小華仍在線且輪到他落子。當小華在第 5 秒送出落子，且同步與排程都尚未處理門檻時，這手必須被拒絕。首次唯讀查詢可能已看到 `paused`，也可能仍看到 `playing`，直到同步或排程提交。另開一局，小華在第 28 秒同步並仍在線，到第 30 秒才送出落子。若逾時先提交，回應可為 `GAME_FINISHED`，首讀是小華逾時獲勝。若落子按已暫停狀態拒絕，則可回 `GAME_PAUSED`，首讀仍未裁定。若改由已到期的小明持原憑證送出落子或離開，操作仍須被拒絕且不得續期，但同樣需決定拒絕回應前是否已提交對小華的逾時裁定。請明定哪些命令觸發評估、拒絕前是否須提交獨立狀態變更，以及相應錯誤碼。這決定能否斷言首讀的房態和終局。依據為 [FR-005](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-kvemi5nl/project/specs/001-connect-four-online/spec.md:42)、[FR-009／FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-kvemi5nl/project/specs/001-connect-four-online/spec.md:72)、[落子與同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-kvemi5nl/project/specs/001-connect-four-online/contracts/openapi.yaml:119)、[離開合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-kvemi5nl/project/specs/001-connect-four-online/contracts/openapi.yaml:178)、[交易規劃](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-kvemi5nl/project/specs/001-connect-four-online/plan.md:71)。
2. **尚未寫入逾時裁定時，仍在線的一方主動離開要判誰勝？** 小明最後在線為第 0 秒，小華第 28 秒同步後仍在線。第 30 秒由小華先送出離開，沒有其他同步或排程先行裁定。依逾時規則先裁定，小華以 `timeout` 獲勝，離開只釋出席位。依暫停中仍有資格者離開的規則先處理，小明以 `resignation` 獲勝。請明定同一交易內的優先順序，供斷言離開收據及保存的唯一結果與勝方。依據為 [FR-008／FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-kvemi5nl/project/specs/001-connect-four-online/spec.md:71)、[離開合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-kvemi5nl/project/specs/001-connect-four-online/contracts/openapi.yaml:186)、[唯一終局約束](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-kvemi5nl/project/specs/001-connect-four-online/data/data-model.dbml:99)。
3. **服務重啟後第一次評估，要按期限當下還是評估當下裁定？** 小明最後在線為第 0 秒，小華為第 28 秒。此後服務停機，到第 58 秒才首次評估，期間無確認在線或終局寫入。按小明到期當時的在線狀態，小華在第 30 秒仍在線，應以 `timeout` 獲勝。按首次評估當時的狀態，兩人都已到期，應為 `void`。請明定需要補算的時點，供斷言重啟後第一份終局快照及保存的結果。依據為 [FR-010／FR-011](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-kvemi5nl/project/specs/001-connect-four-online/spec.md:73)、[同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-kvemi5nl/project/specs/001-connect-four-online/contracts/openapi.yaml:164)、[定時評估規劃](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-kvemi5nl/project/specs/001-connect-four-online/plan.md:71)。

閘門紀錄見 [gate.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-kvemi5nl/gate.md)。

## 預答

無。

## 結果

依 testplan SOP Phase 2 步驟 3–4 停止，待上游決定。未建立正式測試計畫，未提交。
