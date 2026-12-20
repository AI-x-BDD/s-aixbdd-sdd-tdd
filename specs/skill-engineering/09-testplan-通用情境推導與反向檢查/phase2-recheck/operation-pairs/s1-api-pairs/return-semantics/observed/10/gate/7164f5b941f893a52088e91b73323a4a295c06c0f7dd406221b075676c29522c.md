## 語意待決回報

測試規劃停在必要斷言的確認。請產品規格負責人決定以下兩項，再由介面與資料規劃反映決定。本次尚不可交給 `tasks`。

1. **遭拒的操作是否須在回應前提交已到期的裁定。** 小華持原席位憑證，輪到小華落第 2 手。小華最後同步在第 0 秒，小明在第 29 秒同步。小華在第 30 秒首次送出原本符合回合與欄位的落子、離房或合法訊息。各操作分別在相同前提下測試，期間沒有任何同步或定時評估。在三種操作的拒絕回應之後，立即以唯讀方式讀取已保存棋局。兩種處理都會拒絕原操作，並保留已確認棋步、成員在線時間與訊息。第一種處理已提交單次逾時裁定，小明獲勝。第二種處理仍讀到未裁定，等下一次同步或定時評估才提交逾時裁定。FR-010 規定到期即失去資格，也規定何時應判勝。B2 的拒絕描述另要求保持原結果。B3、B4 列出 `RECONNECT_EXPIRED`，系統分析只明定同步與定時評估的提交責任。請規格負責人確認拒絕回應前是否必須已提交裁定，再由 B2、B3、B4 合約及 D2、D3 釐清寫入者與提交邊界。這會決定第一筆唯讀結果應為 `timeout` 或 `in_progress`。同一規則也應交代第 5 秒時，仍在線且輪到落子的玩家收到拒絕前，是否須已提交暫停狀態。 [FR-005](project/specs/001-connect-four-online/spec.md#functional-requirements) · [FR-009、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) · [B2、B3、B4 合約](project/specs/001-connect-four-online/contracts/openapi.yaml) · [定時評估](project/specs/001-connect-four-online/plan.md#系統介面盤點) · [D2、D3](project/specs/001-connect-four-online/data/data-model.dbml)
2. **仍在線玩家在對手到期時離房，哪個裁定先成立。** 沿用相同的第 30 秒前提，改由仍在線的小明用原席位送出合法離房。離房開始前尚未提交裁定，期間沒有同步或定時評估。若先依 FR-010 提交小華逾時，首次唯讀結果為 `timeout`，小明獲勝。若依 FR-008 及離房合約先處理仍具資格的小明在暫停中的離房，首次唯讀結果為 `resignation`，勝方為小華。請規格負責人確認兩條規則的先後，再由 B3 合約明定。這會決定首次已保存結果與勝方的必要斷言。 [FR-008、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) · [離房合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L178)

## 最終回報

未產出 `testplan.md`。請先決定拒絕操作是否須先提交逾時裁定，以及仍在線玩家恰在對手到期時離房的裁定順序。規格與合約更新後，從 Phase 1 重新核對。本次未進入一般計畫確認閘門，沒有套用「確認」預答。
