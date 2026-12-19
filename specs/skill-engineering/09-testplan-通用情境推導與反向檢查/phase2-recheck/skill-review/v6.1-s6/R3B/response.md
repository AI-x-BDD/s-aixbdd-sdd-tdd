測試規劃停在 Phase 2 的語意檢查。請規格與 API 合約負責人先確認拒絕請求時的狀態提交、在線認定，以及逾期後的讀取與重送權限。這些決定會改變必要斷言。

1. **Phase 1｜規劃輸入通過。** 唯一目標是 `001-connect-four-online`。規格、系統分析與技術研究齊備，目錄中沒有既有 `testplan.md`，因此無須覆寫確認。 [規格](project/specs/001-connect-four-online/spec.md) · [系統分析](project/specs/001-connect-four-online/plan.md) · [技術研究](project/specs/001-connect-four-online/research.md)
2. **Phase 2｜待釐清，無預答。** 建議由規格負責人確認下列行為，再由 API 合約負責人寫明各操作的結果。

   - **拒絕回應送出前，是否必須提交已生效的暫停或逾時裁定？** 固定在線且輪到的甲，在乙剛滿 5 秒、尚無同步或排程寫入時送出合法落子。落子必須拒絕，但回應後首次唯讀觀測可能已讀到暫停，也可能要等同步或排程才讀到。乙剛滿 30 秒且甲仍在線時，同一差異會決定首讀是進行中或甲逾時獲勝。若改由已逾期的乙送出落子、準備、離開或聊天，請求也須拒絕，但仍須明定獨立裁定由該請求提交，或由下一次同步或排程提交。建議在回應前提交已生效的狀態，並在合約明定落子拒絕時盤面與手數維持、獨立逾時裁定仍可更新結果。 [FR-005、FR-009、FR-010](project/specs/001-connect-four-online/spec.md:39) · [落子合約](project/specs/001-connect-four-online/contracts/openapi.yaml:119) · [房間交易規則](project/specs/001-connect-four-online/data/data-model.dbml:5)
   - **哪些請求算確認在線？** 假設乙已暫離 5 秒但未滿 30 秒，甲在線，乙以原身分成功傳送合法訊息。若送訊息算確認在線，乙的期限會更新，雙方可能立即恢復行棋。若只有同步算確認在線，棋局會維持暫停。這也影響成功落子後如何算下一次離線門檻，以及暫離玩家送出離開時是否先按返回處理。建議明定由 `/sync` 更新在線時間，並列出例外。 [同步與聊天合約](project/specs/001-connect-four-online/contracts/openapi.yaml:156) · [技術研究](project/specs/001-connect-four-online/research.md:29)
   - **已逾期但未主動離開的原席位，還能否讀取聊天？** 同一房間已有訊息時，聊天 GET 合約以「仍有會籍」為準，同步合約則說逾期者僅可讀等待或裁定。請明定聊天 GET 應回歷史訊息或 `403`，以及 `/sync` 的 `messages` 應保留或清空。建議兩條讀取路徑採一致的權限。 [同步合約](project/specs/001-connect-four-online/contracts/openapi.yaml:156) · [聊天讀取合約](project/specs/001-connect-four-online/contracts/openapi.yaml:247)
   - **原操作者逾期後重送成功請求，收據與權限何者優先？** 例如乙在期限內成功落子，逾期後原樣重送。通用條款要求重播原 `200` 與收據，落子合約也列出逾期 `403`。請明定重送的 HTTP 狀態、是否回原收據，以及 `room` 是否為空。建議允許原身分重播收據，並將房間快照依當前權限處理。 [重送通則](project/specs/001-connect-four-online/contracts/openapi.yaml:5) · [落子回應](project/specs/001-connect-four-online/contracts/openapi.yaml:133)

3. **Phase 3–4｜尚未進入。** 未建立 `testplan.md` 或 `first.md`，未執行查核或提交。一般計畫展示的預答「確認」尚未使用，目前不可交給 `tasks`。 [停止條件](project/.agents/skills/testplan/SKILL.md)