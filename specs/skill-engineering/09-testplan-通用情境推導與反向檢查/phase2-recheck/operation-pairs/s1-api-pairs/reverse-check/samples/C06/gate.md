## 測試計畫語意待決

### 展示原文

測試計畫停在語意閘門。30 秒到期與落子、離房重疊時，規格尚未確定首次可見的裁定。正式 `testplan.md` 尚未產出，目前不可交給 `tasks`。

固定同一局已有一手棋、輪到小華。小明在第 30 秒剛到期，小華最後一次在線是第 29 秒，房間仍保存等待重連。請求先於任何同步或定時評估處理，回應後立即唯讀查詢裁定。

- **拒絕後何時保存逾時結果**。小華送出舊手數的落子，或小明用原憑證送出新的離房請求。兩者都應拒絕，棋步不變，小明也不得續期。首次查詢可能已讀到小華逾時獲勝（`timeout`），也可能仍讀到未裁定（`in_progress`），直到下一次同步或定時評估。FR-005 要求拒絕落子時保留原結果，FR-010 要求到期時由在線對手獲勝。現有合約只明定同步與定時評估如何處理到期。[FR-005](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-q7801bk8/project/specs/001-connect-four-online/spec.md:42) · [FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-q7801bk8/project/specs/001-connect-four-online/spec.md:73) · [同步與定時評估](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-q7801bk8/project/specs/001-connect-four-online/plan.md:71)
- **仍有資格者離房時哪個裁定優先**。改由小華用原憑證送出離房請求。若先完成到期裁定，小華逾時獲勝（`timeout`）。若先按仍暫停的房間處理認輸，小明獲勝（`resignation`）。兩種順序會改變離房收據與保存的勝方。[FR-008～FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-q7801bk8/project/specs/001-connect-four-online/spec.md:71) · [離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-q7801bk8/project/specs/001-connect-four-online/contracts/openapi.yaml:186)

請產品規格負責人確認到期裁定的優先順序，以及命令遭拒時最晚何時須保存該裁定，再由 API 合約寫明錯誤回應及離房收據。建議先評估已生效的到期規則，並在命令回應前保存獨立裁定。

### 預答

無。

### 結果

待規格與合約釐清，依 Phase 2 停止。未產出 testplan.md，未進入一般測試計畫確認，未提交。
