測試計畫停在語意確認關卡。請規格與 API 合約負責人釐清兩項會改變必要斷言的行為。依 `testplan` SOP，目前尚不可交給 `tasks`，正式測試計畫尚未產出。

1. **暫離者能否認輸給已逾期的對手？** A 最後同步於第 0 秒，B 於第 10 秒。第 30 秒 A 已逾期，B 暫離但仍具資格。B 持原憑證送出新的離房操作，期間沒有同步。FR-010 要求等待 B 返回或到期，離房不算返回。離房合約又要求仍具資格的暫停對局玩家離房時判認輸。請決定離房回應及回應後首次唯讀查到的狀態應為繼續等待，還是已保存 `resignation` 且 A 獲勝。 [FR-008、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6sd6ql4z/project/specs/001-connect-four-online/spec.md:71) · [離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6sd6ql4z/project/specs/001-connect-four-online/contracts/openapi.yaml:187)
2. **席位到期後能否重播成功收據？** A 先前已成功落子及發訊，之後在棋局尚未裁定、B 仍在線時恰好滿 30 秒。分別用 A 的原憑證和原 `operationId` 重送完全相同的落子或發訊請求。在兩個案例中都應在回應前保存 B 的逾時勝利，且不新增棋步或訊息。合約同時要求重播原回應狀態及收據，也對這兩種操作套用席位期限。請決定首次回應是原 `200` 與收據，還是 `403 RECONNECT_EXPIRED`，並明定期限檢查與收據重播的優先順序。 [共用合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6sd6ql4z/project/specs/001-connect-four-online/contracts/openapi.yaml:6) · [落子](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6sd6ql4z/project/specs/001-connect-four-online/contracts/openapi.yaml:128) · [發訊](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6sd6ql4z/project/specs/001-connect-four-online/contracts/openapi.yaml:219)

預答：無。

結果：待決。依 Phase 2 停止，未建立正式測試計畫。
