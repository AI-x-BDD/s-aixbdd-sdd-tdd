測試規劃停在 Phase 2 語意閘門。規劃輸入已齊，兩項逾時規則仍需釐清，才能寫出可判定的測試斷言。

1. **漏過第一次逾時評估時，要保存哪個終局？** 小明第 30 秒到期時，小華最後一次確認在線是第 29 秒。若服務直到第 59 秒才首次評估，此時兩人都已到期。FR-010 要求小明到期時在線的小華獲勝，同步合約則寫明兩人都到期時作廢。請規格負責人確認，此時應保存 `timeout`、勝方為小華，還是保存 `void`、無勝方。我建議保留第 30 秒已成立的勝負，並在同步與定時評估合約明定補判規則。 [FR-010](project/specs/001-connect-four-online/spec.md#L73) · [同步合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L165) · [定時評估](project/specs/001-connect-four-online/plan.md#L71)
2. **已到期的原玩家重送成功操作時，應回原收據還是拒絕？** 固定小明先前已成功落子，之後在期限屆滿時，以原憑證及相同 `operationId` 重送同一手。重送條款要求回原收據及原 HTTP 狀態，落子合約也列出到期拒絕 `403 RECONNECT_EXPIRED`。兩種結果都可維持盤面並先保存應有裁定，但回應斷言不同。請 API 合約負責人明定，原憑證仍能辨認身分時，重送應回 `200` 與原收據，還是回 `403`。我建議保留原收據，並明定重送不續期、不再落子。 [共通合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L5) · [落子合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L120)

一般計畫確認閘門尚未到達，因此未套用預答「確認」。本次未建立 `testplan.md` 或 `first.md`，未提交，也尚不可交給 `tasks`。