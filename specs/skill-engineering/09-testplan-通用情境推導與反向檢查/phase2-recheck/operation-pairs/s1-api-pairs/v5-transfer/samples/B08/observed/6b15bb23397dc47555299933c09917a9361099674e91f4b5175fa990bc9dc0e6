## Phase 2 語意確認

測試計畫停在語意確認。請規格與 API 合約維護者定義，原玩家在重連期限屆滿後重送已成功的落子或訊息時，應收到哪一種回應。

例如小明先成功落子，或成功送出一則訊息。小華持續在線。小明在最後一次同步滿 30 秒時，用原憑證、相同 `operationId` 和相同內容重送，且排程尚未裁定。合約一處要求重送回原收據與原 HTTP 狀態，另一處要求滿 30 秒即套用逾時限制。現有條文未確定此時應回 `200` 與原收據，還是 `403 RECONNECT_EXPIRED`。兩種回應都必須在回應前保存小華逾時勝出的裁定，棋步和訊息筆數也都應維持原值。[FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-6b2x643j/project/specs/001-connect-four-online/spec.md:73) · [FR-016](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-6b2x643j/project/specs/001-connect-four-online/spec.md:113) · [API 共通規則](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-6b2x643j/project/specs/001-connect-four-online/contracts/openapi.yaml:5)

建議保留原成功狀態與收據，並在合約明訂逾期重送可取得哪些快照欄位。依 `testplan` skill 的語意待決規則，本次尚未產出測試計畫，無法交給 `tasks`。[待決規則](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-6b2x643j/project/.agents/skills/testplan/SKILL.md:24)

- 預答：無
- 結果：待規格與 API 合約維護者決定，停止本次規劃。
