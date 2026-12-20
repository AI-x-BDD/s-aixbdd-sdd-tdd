# 語意待決

## 展示原文

測試計畫停在語意檢查，尚未產出，也不能交給 `tasks`。

同一局中，小明已離線 30 秒，小華已離線 20 秒，棋局暫停且尚未裁定。小華用原憑證直接送出離房請求，送出前後都沒有同步。此時有兩個不同的必要斷言。

- FR-010 要求等待小華同步返回或到期，並明定離房不算返回。依此，離房回應後棋局仍在等待，沒有勝方。[規格 FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-yds_ii7k/project/specs/001-connect-four-online/spec.md:73)
- FR-008 與離房合約要求仍具資格的成員在暫停中離開時判認輸。依此，離房回應前應保存終局，判已到期的小明獲勝。[規格 FR-008](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-yds_ii7k/project/specs/001-connect-four-online/spec.md:71) · [離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-yds_ii7k/project/specs/001-connect-four-online/contracts/openapi.yaml:187)

請規格負責人確認離房後應保存等待或認輸終局，並同步更新離房合約。建議讓 FR-010 優先，維持等待，並明訂此時離房是否遭拒。

## 預答

無。

## 結果

停在 Phase 2。待規格與合約釐清；未產出正式測試計畫，未提交。
