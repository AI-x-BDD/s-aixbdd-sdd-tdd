測試規劃停在語意確認，尚不可交給 `tasks`。請由規格負責人確認逾期後重送成功操作的回應，並同步更新 API 合約。

固定情境為小明在期限內成功落子或發訊息，小華持續在線。小明最後確認在線滿 30 秒時，定時處理尚未執行，小明以原憑證、同一 `operationId` 和相同內容重送。首次回應前須保存小華逾時獲勝，原棋步或訊息只生效一次，小明的期限維持原值。待決的是這次重送應回原 HTTP 200 與原收據，還是回 HTTP 403 `RECONNECT_EXPIRED`。若保留原收據，也請明定 `room` 應帶當前裁定快照或為 `null`。

合約同時要求相同請求回原狀態與收據，並將落子及發訊息納入期限規則。到期後僅可讀等待或裁定的條文也未交代原收據是否仍可讀。 [FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-udnaf3jx/project/specs/001-connect-four-online/spec.md:73) · [API 合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-udnaf3jx/project/specs/001-connect-four-online/contracts/openapi.yaml:7)

預答：無
結果：停在 Phase 2，待規格負責人澄清，未建立 testplan.md。
