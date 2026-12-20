# 語意釐清閘門

測試計畫暫停，請規格與 API 合約負責人確認兩項 30 秒邊界規則。這兩項會改變必要斷言，目前尚不可交給 `tasks`。

1. **對手到期後，仍可重連的離線玩家主動離房。** 小明滿 30 秒，小華已離線 20 秒。對局暫停且尚未裁定，小華未先同步，直接用原憑證送出新的離房請求。FR-010 要求等待小華返回或到期，且離房不算返回。FR-008 與離房 API 則要求暫停中仍具資格的玩家離房即認輸。請確認離房回應後首次唯讀查詢應看到繼續等待且無勝方，或已保存 `resignation` 且勝方為小明。請在規格寫明哪條規則優先，並在合約補上離房回應。 [規格 FR-008～FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-lm6tywty/project/specs/001-connect-four-online/spec.md:71) · [離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-lm6tywty/project/specs/001-connect-four-online/contracts/openapi.yaml:187)
2. **玩家到期後重送先前已成功的操作。** 小明滿 30 秒，小華在線，逾時裁定尚未保存。小明用原憑證及相同操作識別重送一筆先前成功的落子或訊息。合約一方面承諾回原收據與原 HTTP 狀態，另一方面限制到期身分的操作並列出 `403 RECONNECT_EXPIRED`。請在合約寫明首個重送回應應是原 `200` 與收據，或 `403 RECONNECT_EXPIRED`。兩種回應都須在回應前保存小華逾時獲勝，且不得新增棋步或訊息。 [重送與逾時通則](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-lm6tywty/project/specs/001-connect-four-online/contracts/openapi.yaml:7) · [落子回應](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-lm6tywty/project/specs/001-connect-four-online/contracts/openapi.yaml:141) · [訊息回應](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-lm6tywty/project/specs/001-connect-four-online/contracts/openapi.yaml:235)

**預答**　無。

**結果**　待規格與 API 合約釐清。依 testplan SOP Phase 2 步驟 4 停止。未產出 `testplan.md`，尚不可交給 `tasks`。
