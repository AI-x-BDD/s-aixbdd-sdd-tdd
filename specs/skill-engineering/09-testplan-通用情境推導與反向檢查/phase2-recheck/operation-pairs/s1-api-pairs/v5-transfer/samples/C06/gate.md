## 規格釐清閘門

測試計畫停在規格釐清閘門。尚未產出 `testplan.md`，目前不可交給 `tasks`。

以同一盤尚未裁定的棋局為例。小明最後在線剛滿 30 秒，小華仍在線，期間沒有同步或定時評估先提交裁定。請規格負責人確認兩項規則，並由 API 合約補上對應行為。

1. **拒絕操作時，何時保存逾時裁定？** 小明用原身分送出落子或離開，操作因到期遭拒。小華在輪到自己時送出正確手數與欄位，該手也不得生效。對每個操作，回應後立刻用唯讀查詢讀回的結果可能已是 `timeout`、小華勝，也可能仍是 `in_progress`、無勝方，等下一次同步或定時評估才提交。建議規定命令評估出的裁定在回應前提交，棋步與到期者的最後在線時間維持原值。[落子合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-e2ocjtf7/project/specs/001-connect-four-online/contracts/openapi.yaml:127) · [同步與定時評估](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-e2ocjtf7/project/specs/001-connect-four-online/plan.md:71) · [期限資料規則](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-e2ocjtf7/project/specs/001-connect-four-online/data/data-model.dbml:118)
2. **仍有資格的玩家此時離開，哪個裁定優先？** 同樣前提下，小華主動離開。期限規則要求小華逾時獲勝，離開合約則要求仍具資格者在未裁定的對局中離開時判認輸，結果會是小明獲勝。建議先依最後在線時間裁定 `timeout`、小華勝，再處理離房。請在規格與離開合約明定優先順序及回應中的裁定。[FR-008～FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-e2ocjtf7/project/specs/001-connect-four-online/spec.md:71) · [離開合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-e2ocjtf7/project/specs/001-connect-four-online/contracts/openapi.yaml:186)

閘門結果已記錄於 [gate.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-e2ocjtf7/gate.md)。

**預答**　無

**結果**　待規格及合約補足決定，依 SOP Phase 2 停止。未產出正式測試計畫。
