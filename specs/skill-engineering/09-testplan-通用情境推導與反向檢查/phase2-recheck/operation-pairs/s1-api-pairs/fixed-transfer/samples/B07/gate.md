# 語意確認

測試計畫停在語意確認。尚未建立 `testplan.md`，本次不能交給 `tasks`。

小明最後在線已滿 30 秒，小華已暫離 20 秒、仍在重連期限內。棋局正在等待重連，尚無終局。小華用原席位憑證送出新的離房請求，期間兩人都沒有同步，也沒有其他操作。離房回應後的首次唯讀查詢應看到哪個結果？

- 依 FR-008 與離房合約，仍具資格的小華離開即認輸，應保存 `resignation`，由小明獲勝。 [FR-008](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-x33omgmj/project/specs/001-connect-four-online/spec.md:71) · [離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-x33omgmj/project/specs/001-connect-four-online/contracts/openapi.yaml:187)
- 依 FR-010 與合約的重連期限規則，小華的離房不算返回，應繼續等待小華同步返回或到期。此時仍為 `paused`，沒有勝方。 [FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-x33omgmj/project/specs/001-connect-four-online/spec.md:73) · [重連期限規則](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-x33omgmj/project/specs/001-connect-four-online/contracts/openapi.yaml:11)

請由規格負責者確認此時離房是否生效、應回什麼結果，以及回應前必須保存的房間與棋局狀態，再由 API 合約反映這項決定。

**預答** 無。

**結果** 待上游決定，依 Phase 2 停止。未建立正式測試計畫，未提交。
