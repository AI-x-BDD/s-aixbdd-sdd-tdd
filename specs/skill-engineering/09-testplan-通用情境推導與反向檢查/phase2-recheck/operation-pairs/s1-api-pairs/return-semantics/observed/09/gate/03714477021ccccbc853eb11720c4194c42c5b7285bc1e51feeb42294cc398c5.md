## Phase 2｜待釐清

測試規劃先停在 Phase 2。逾時裁定有兩個待決，會改變必要斷言。確認前，這份規劃尚不可交給 `tasks`。

1. **到期後，誰須在回應前保存裁定？** A 在第 0 秒最後在線，B 在第 28 秒同步成功。第 30 秒時，棋局已保存為暫停，落子與裁定尚未變更。沒有其他同步或定時評估。A 用原身分送出落子或離開，兩者都應以到期拒絕。回應後以 `savedGame` 立即唯讀，可能已讀到 `timeout`、B 勝，也可能仍讀到 `in_progress`，直到下一次同步或定時評估。另在同一前提由 B 送出「離開房間」，若逾時優先，B 已勝，離開只釋位。若先依尚未裁定的暫停狀態認輸，A 會獲勝。請由規格權責者決定逾時與這兩種操作的優先順序，以及首次唯讀應看見的狀態。請由 API 合約負責者補上落子與離開遇到該情境時的回應及裁定提交時點。 [FR-008 至 FR-010](</tmp/rs-szzm8jdb/project/specs/001-connect-four-online/spec.md:71>) [落子合約](</tmp/rs-szzm8jdb/project/specs/001-connect-four-online/contracts/openapi.yaml:127>) [離開合約](</tmp/rs-szzm8jdb/project/specs/001-connect-four-online/contracts/openapi.yaml:186>) [定時評估](</tmp/rs-szzm8jdb/project/specs/001-connect-four-online/plan.md:71>)
2. **服務停機跨過兩個期限時，裁定依哪個時間？** 同樣固定 A 在第 0 秒、B 在第 28 秒最後在線。服務中斷，原身分 A 到第 58 秒才觸發首次評估。按 FR-010 的「到期時」，A 第 30 秒到期，B 仍在線，結果為 `timeout`、B 勝。若按同步合約首次評估時兩席皆已到期，結果為 `void`、無勝方。請由規格權責者決定首次評估是否須補算較早已生效的裁定，再由 API 合約負責者明訂重啟後首次同步應回報哪個結果。 [FR-010、FR-011](</tmp/rs-szzm8jdb/project/specs/001-connect-four-online/spec.md:73>) [同步合約](</tmp/rs-szzm8jdb/project/specs/001-connect-four-online/contracts/openapi.yaml:164>)

## 預答

此閘門未提供預答。

## 最終產出

`testplan` 停在 Phase 2，未建立 `testplan.md`。待規格權責者決定逾時裁定的提交時點與重啟後的判定時間，再從 Phase 1 核對更新後的輸入。
