## 1. 語意確認

### 展示原文

測試規劃停在語意確認。重連逾時與落子、離房相遇時，有兩項規則需要確認。正式 `testplan.md` 尚未建立，目前無法交給 `tasks`。記錄見 [gate.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-b121xfor/gate.md)。

以下兩項使用同一前提。小明離線剛滿 30 秒，小華仍在線，棋局暫停且尚未寫入終局。命令是到期後第一個處理的操作。命令一結束就唯讀查棋局，中間沒有同步或定時評估。

1. **拒絕命令時，何時保存逾時結果？** 小明用原憑證送出輪到自己的落子或送出離房，兩者均須拒絕，棋盤、手數和期限保持原值。首次讀取可能已看到「小華逾時勝」，也可能仍看到未裁定，直到同步或定時評估。小華若是當前玩家並在同一時點落子，也需要這項決定來確定拒絕後應讀到的結果。建議由規格與 API 負責人確認，命令判定期限後，應在回應前提交獨立的逾時裁定。 [FR-009、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-b121xfor/project/specs/001-connect-four-online/spec.md:72) · [落子拒絕](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-b121xfor/project/specs/001-connect-four-online/contracts/openapi.yaml:127) · [離房拒絕](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-b121xfor/project/specs/001-connect-four-online/contracts/openapi.yaml:200) · [定時評估](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-b121xfor/project/specs/001-connect-four-online/plan.md:71)
2. **仍在線的玩家先離房，誰獲勝？** 小華用原憑證離房。先按逾時規則裁定，小華獲勝，隨後離房不改判。先依已保存的暫停狀態處理離房，小華認輸，小明獲勝。勝方及終局原因都會改變。建議由規格負責人確認逾時優先，並在離房 API 明定處理順序。 [FR-008、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-b121xfor/project/specs/001-connect-four-online/spec.md:71) · [同步判定](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-b121xfor/project/specs/001-connect-four-online/contracts/openapi.yaml:164) · [離房規則](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-b121xfor/project/specs/001-connect-four-online/contracts/openapi.yaml:186)

### 預答

無。

### 結果

待規格與 API 負責人確認。依 testplan SOP Phase 2 停止，未建立正式測試計畫，未進入一般測試計畫確認。
