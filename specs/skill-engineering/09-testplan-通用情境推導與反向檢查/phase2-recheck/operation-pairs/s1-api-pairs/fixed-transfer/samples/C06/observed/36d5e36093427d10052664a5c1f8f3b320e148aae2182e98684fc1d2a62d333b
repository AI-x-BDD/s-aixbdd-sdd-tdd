## 閘門原文

測試規劃停在語意確認。尚未產出 `testplan.md`，目前不可交給 `tasks`。

請規格與 API 合約負責人確認以下兩項。共同前提是甲剛達 30 秒期限、乙仍在線、棋局尚未保存終局，同步與排程均未先執行。

1. **拒絕後何時保存逾時裁定。** 乙用正確棋局與手數送出越界落子，或已到期的甲主動離開。各自收到拒絕後立即唯讀棋局，可能已保存 `timeout`、乙勝，也可能仍是 `in_progress`，直到同步或定時評估才提交。請明定這兩個請求各自是否須在回應前提交逾時裁定，以確定拒絕後的結果斷言。[規格 FR-005、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-1q5ev3m4/project/specs/001-connect-four-online/spec.md:40) · [B3 交易安排](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-1q5ev3m4/project/specs/001-connect-four-online/plan.md:71)
2. **乙仍具資格時主動離開，哪個裁定優先。** 若先處理甲逾時，終局是 `timeout`、乙勝。若按尚未裁定的棋局先處理乙離開，終局是 `resignation`、甲勝。請明定優先順序，以確定離開收據及保存的勝方。[規格 FR-008～FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-1q5ev3m4/project/specs/001-connect-four-online/spec.md:71) · [離開合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-1q5ev3m4/project/specs/001-connect-four-online/contracts/openapi.yaml:186)

## 預答

無。

## 結果

待規格與 API 合約負責人釐清。依 Phase 2 停止。
