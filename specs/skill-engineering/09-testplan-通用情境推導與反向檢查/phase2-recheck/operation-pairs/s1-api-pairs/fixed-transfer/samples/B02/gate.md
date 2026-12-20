測試規劃停在語意檢查，尚不可交給 `tasks`。

請規格與 API 合約的負責人確認逾期與收據重播的優先順序。雙方已有一手合法落子和一則合法訊息。小明最後一次同步恰滿 30 秒，小華仍在線，定時處理尚未寫入裁定。小明以原憑證和原 `operationId` 原樣重送已成功的落子或訊息。

重播條款要求回 `200` 和原收據，逾期條款則可解讀為回 `403 RECONNECT_EXPIRED`。兩種解讀都應在回應前保存小華逾時獲勝，且棋步與訊息各維持一筆。請明定這兩個端點應回哪一種結果，並將優先順序寫入合約。這會決定 FR-010、FR-016 的 HTTP 狀態與收據斷言。 [規格](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-gwdv2ydg/project/specs/001-connect-four-online/spec.md:73) [API 合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-gwdv2ydg/project/specs/001-connect-four-online/contracts/openapi.yaml:7)

預答：無。

結果：依 testplan SOP Phase 2 停止，待上游釐清。未產出 `testplan.md`，尚不可交給 `tasks`。
