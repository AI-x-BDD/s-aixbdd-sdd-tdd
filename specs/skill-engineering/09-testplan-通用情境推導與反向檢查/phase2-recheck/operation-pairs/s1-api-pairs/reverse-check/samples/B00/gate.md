## 閘門展示

測試規劃停在 Phase 2。請規格與 API 合約的維護者確認，原玩家到期後重送已成功的落子或聊天，應回傳原成功收據，還是回傳 `403 RECONNECT_EXPIRED`。目前不可交給 `tasks`。

固定同一情境。小明在有效期限內送出請求並已保存，但未收到回應。他在最後確認在線滿 30 秒時，用原憑證及原 `operationId` 重送。此時小華已離線 20 秒，棋局仍在等待。兩種回應都能避免操作再次生效，差別是重送當下的 HTTP 狀態和回應內容。合約同時要求原樣重播，並限制到期玩家的操作。建議保留原收據，並明訂可回傳的房間快照範圍及期限不續期。 [FR-010、FR-016](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-h9ugvtk1/project/specs/001-connect-four-online/spec.md:73) · [重送與到期規則](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-h9ugvtk1/project/specs/001-connect-four-online/contracts/openapi.yaml:7) · [落子回應](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-h9ugvtk1/project/specs/001-connect-four-online/contracts/openapi.yaml:147) · [聊天回應](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-h9ugvtk1/project/specs/001-connect-four-online/contracts/openapi.yaml:238)

## 預答

無。

## 結果

待規格與 API 合約維護者決定。依 Phase 2 停止，未產出 testplan.md，未交給 tasks。
