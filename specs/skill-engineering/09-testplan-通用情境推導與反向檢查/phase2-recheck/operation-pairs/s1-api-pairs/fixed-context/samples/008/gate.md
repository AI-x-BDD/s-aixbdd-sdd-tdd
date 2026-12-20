# 業務閘門：已到期原席重送已確認命令

**待決。** 同一個已確認請求跨過重連期限才重送時，原席能否取回原收據及原 HTTP 狀態？這會改變 FR-010 與 FR-016 交會情境的必要 HTTP 斷言，目前無法交給 `tasks`。

- **依據**：[`spec.md` FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) 規定滿 30 秒到期且不得續期。[`spec.md` FR-016](project/specs/001-connect-four-online/spec.md#global-requirements) 要求重送結果一致且操作最多生效一次。[`openapi.yaml` 第 7–11 行](project/specs/001-connect-four-online/contracts/openapi.yaml#L7) 同時要求重送回原收據及原 HTTP 狀態，以及落子、發訊受期限約束。[`moves`](project/specs/001-connect-four-online/contracts/openapi.yaml#L128) 與 [`messages`](project/specs/001-connect-four-online/contracts/openapi.yaml#L219) 均承諾原收據，也各列 403 `RECONNECT_EXPIRED`。[`sync`](project/specs/001-connect-four-online/contracts/openapi.yaml#L165) 規定到期身分僅可讀當前等待或裁定，未交代其與命令收據重播的關係。
- **固定前提**：A、B 以原席進入對局。兩席起始在線時間為 T0。A 於 T0 合法下第 1 手並已提交，呼叫端未取得成功回應。B 最後一次同步為 T0+2 秒。A 在 T0+30 秒以原憑證、原操作識別與完全相同的內容重送。B 已暫離但尚未到期，無其他請求介入。聊天使用獨立同況樣本，改為 A 在 T0 已提交一則合法訊息後重送。
- **可觀測差異**：若相同請求可取回舊收據，重送回原 200 與原棋步或訊息序號。若到期資格先限制收據讀取，重送回 403 `RECONNECT_EXPIRED`。兩種結果均不新增棋步或訊息、不更新最後在線時間，棋局維持等待且無勝方。首次重送的 HTTP 回應可區分兩者。
- **核對位置**：[`after.md` BE-11](after.md#L275) 與 [BE-41](after.md#L834) 的重送均在到期前。[BE-30](after.md#L653)、[BE-48](after.md#L925) 以新操作識別測試到期後的首次命令，無法決定上述同一操作重送的斷言。
- **待權責者決定**：由 FR-010／FR-016 規格權責者確定到期席是否保有原命令收據的讀取資格，並由 API 合約明訂相同請求的 HTTP 狀態、收據及可附帶的房間快照範圍。落子與發訊若適用不同政策，請分別明訂。
