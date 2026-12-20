## Phase 2 語意確認閘門

測試規劃暫停。現有文件必須先定義暫離玩家的哪些請求算作「返回」，才能決定逾時裁定。本次尚不可交給 `tasks`。

- 固定同一棋局與事件順序。小明最後確認在線於第 0 秒，小華於第 20 秒。房間已暫停，輪到小華。第 30 秒，小明剛到期，小華暫離 10 秒，仍可在期限內返回。小華用原憑證送出一筆新操作。在操作回應後立即讀取已保存裁定，期間沒有其他同步或定時處理寫入。FR-009、FR-010 分別定義 5 秒暫離與 30 秒到期。共用 HTTP 合約要求落子、同步、離開和發訊息在回應前保存應有裁定。同步明文可續期，讀訊息明文不續期。落子、離開和發訊息各自的條文沒有定義這些操作會不會確認暫離者已返回。[規格 FR-008～FR-011](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2) · [API 合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L11) · [技術研究 §2–3](project/specs/001-connect-four-online/research.md#2-房間同步與授權)
- 若將小華的命令視為返回，操作回應前須保存小明逾時、小華獲勝。此時落子因終局遭拒，離房保留逾時裁定。若這些命令只核對既有身分，落子仍因暫停遭拒。發訊息本身不會使小華返回，裁定仍待定。離房若按「仍具資格成員在暫停對局離開即認輸」處理，則會讓小明獲勝。相同前提會改變拒絕原因、是否已保存終局及勝方。[落子](project/specs/001-connect-four-online/contracts/openapi.yaml#L128) · [同步](project/specs/001-connect-four-online/contracts/openapi.yaml#L165) · [離開](project/specs/001-connect-four-online/contracts/openapi.yaml#L187) · [發訊息與讀取](project/specs/001-connect-four-online/contracts/openapi.yaml#L219)
- 請規格負責人決定這三種命令是否各自構成返回。若會，請決定在線確認發生在期限判定及命令效果的哪個時點，並由 API 合約補明。這會決定 US2 的逾時與認輸結果，以及 US3 的發訊息回應是否仍帶有待定棋局。

**預答**　無。

## 最終回報

已依 testplan Skill 停在 Phase 2。未建立 `testplan.md`，也未執行格式查核。待規格負責人確認返回與裁定順序後，從 Phase 1 重新核對輸入。
