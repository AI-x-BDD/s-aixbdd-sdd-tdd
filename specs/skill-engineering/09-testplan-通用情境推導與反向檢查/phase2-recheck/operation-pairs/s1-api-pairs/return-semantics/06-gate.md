## Phase 2 語意檢查閘門

**測試計畫暫停，尚不可交給 `tasks`。** 一方剛到重連期限時，規格未確定逾時裁定與其他房內操作的處理順序。

同一前提：小明最後一次確認在線已滿 30 秒。小華最後一次確認在線僅過 1 秒，仍具操作資格。棋局已暫停，逾時裁定尚未提交。此時小華使用原憑證離房，期間沒有新的同步或定時評估。FR-010 要求在線的小華獲勝。FR-008 和離房合約又要求仍具資格的玩家在暫停棋局離房時判認輸，小明因此獲勝。首次唯讀查詢可能得到 `timeout`、勝方小華，或 `resignation`、勝方小明。既有房鎖可以序列化交易，但來源未確定這個順序應由哪一條規則決定。依據見 [規格 FR-008 至 FR-010](/tmp/rs-f_nyoc12/project/specs/001-connect-four-online/spec.md:71)、[同步合約](/tmp/rs-f_nyoc12/project/specs/001-connect-four-online/contracts/openapi.yaml:164)、[離房合約](/tmp/rs-f_nyoc12/project/specs/001-connect-four-online/contracts/openapi.yaml:186)與[定時評估計畫](/tmp/rs-f_nyoc12/project/specs/001-connect-four-online/plan.md:71)。

請規格負責人先確定到期生效後的裁定優先順序，再由 API 與資料規劃反映寫入責任及可見時點。同一決定也要說明，若小華是當前玩家且改送合法欄位的落子，或改送合法訊息，是否必須在回應前提交逾時結果，抑或可由下一次同步或定時評估提交。前者可在首次唯讀查詢斷言已逾時。後者可先讀到 `in_progress`。兩者都不應因落子或傳訊而延長重連期限。這會影響落子拒絕原因、聊天回傳快照及首次讀回的棋局結果。依據見 [落子合約](/tmp/rs-f_nyoc12/project/specs/001-connect-four-online/contracts/openapi.yaml:127)、[聊天合約](/tmp/rs-f_nyoc12/project/specs/001-connect-four-online/contracts/openapi.yaml:218)與[唯讀查詢能力](/tmp/rs-f_nyoc12/project/specs/001-connect-four-online/research.md:34)。

## 預答

此閘門沒有預答。「確認」只供一般測試計畫展示使用。

## 最終回報

Phase 2 停在逾時裁定的語意閘門。未產出 `testplan.md`。待規格與合約明定裁定優先順序及寫入時點後，再從 Phase 1 重新核對輸入。
