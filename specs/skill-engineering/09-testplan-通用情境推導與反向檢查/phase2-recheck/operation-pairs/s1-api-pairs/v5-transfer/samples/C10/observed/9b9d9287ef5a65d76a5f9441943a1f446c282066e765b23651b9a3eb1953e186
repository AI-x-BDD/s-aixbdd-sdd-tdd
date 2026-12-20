## 規格釐清

測試計畫停在規格釐清。重連期限剛到、裁定尚未寫入時，落子與離房的處理順序會改變應保存的結果。本次未產出 `testplan.md`，尚不可交給 `tasks`。

固定同一前提，甲最後在線已滿 30 秒，乙仍在線，棋局正在等待重連。乙的請求先於下一次同步或定時評估完成。以請求結束後的首次唯讀結果為準。

- **乙送出過時手數。** 兩種處理都拒絕落子，盤面與手數都維持原值。若請求同時提交獨立的逾時裁定，首次讀取會看到乙逾時獲勝。若由下一次同步或定時評估提交，首次讀取仍是未裁定。[FR-005](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-o52k0t1h/project/specs/001-connect-four-online/spec.md:42)、[落子合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-o52k0t1h/project/specs/001-connect-four-online/contracts/openapi.yaml:127)、[定時評估](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-o52k0t1h/project/specs/001-connect-four-online/plan.md:71)
- **乙主動離房。** 若先提交逾時裁定，乙獲勝。若先依暫停中的棋局處理認輸，甲獲勝。FR-010 與離房合約各自指向不同勝方，終局只能確定一次。[FR-008 至 FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-o52k0t1h/project/specs/001-connect-four-online/spec.md:71)、[離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-o52k0t1h/project/specs/001-connect-four-online/contracts/openapi.yaml:186)、[FR-016](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-o52k0t1h/project/specs/001-connect-four-online/spec.md:113)

請規格負責人確認逾時裁定的優先順序與提交時點，並由 API 負責人同步更新落子與離房合約。建議先判定已到期的裁定，並明定拒絕落子時是否須在回應前提交該裁定。

**預答**：無。

**結果**：待決，依 SOP Phase 2 停止。
