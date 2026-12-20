測試計畫停在語意檢查，尚未產出 `testplan.md`，也不能交給 `tasks`。

共同前提是小華離線剛滿 30 秒，小明仍在線且輪到他。棋局尚未保存終局，期間沒有同步或定時評估。以下都以請求完成後、任何其他操作前的首次唯讀查詢為準。

1. **拒絕請求時何時保存逾時結果？** 小明送出棋局、手數與欄位均正確的落子，或由已到期的小華送出離房。請求均應拒絕，棋盤與手數維持原值。首次讀取可能仍是 `in_progress`，等同步或定時評估才裁定，也可能已是 `timeout`、小明獲勝。FR-010 規定到期結果，落子合約要求拒絕時原結果維持，B3 則指定同步與定時評估會提交裁定。建議由規格負責人確認這兩種拒絕是否須在回應前提交逾時裁定，並同步更新 API 合約。 [規格 FR-009～FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-n_8pitzo/project/specs/001-connect-four-online/spec.md:72) · [落子合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-n_8pitzo/project/specs/001-connect-four-online/contracts/openapi.yaml:127) · [離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-n_8pitzo/project/specs/001-connect-four-online/contracts/openapi.yaml:186) · [B3 交易責任](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-n_8pitzo/project/specs/001-connect-four-online/plan.md:71)
2. **仍在線的小明先送出離房時，誰獲勝？** 若先套用 FR-010，保存 `timeout`，小明獲勝，離房只釋出席位。若先依離房合約處理仍具資格的成員，保存 `resignation`，小華獲勝。建議由規格負責人明定這個時序的優先規則，採到期先裁定，再由離房合約明定回應與保存結果。 [規格 FR-008～FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-n_8pitzo/project/specs/001-connect-four-online/spec.md:71) · [離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-n_8pitzo/project/specs/001-connect-four-online/contracts/openapi.yaml:186)

**預答**　無。
**結果**　依 testplan SOP Phase 2 停止，待規格與 API 合約明定上述結果。
