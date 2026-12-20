## Phase 2 語意確認

測試計畫停在語意確認。以下兩項會改變必要斷言，本次未產出 `testplan.md`，目前尚不可交給 `tasks`。閘門已記錄於 [gate.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-c0sq4ok5/gate.md)。

1. **落子遭拒時，離線狀態或逾時裁定何時提交？** 對手剛達 5 秒或 30 秒，定時評估與同步都還沒處理。此時仍在線、輪到落子的原玩家送出過時手數，並在收到拒絕後立即唯讀查驗。棋步應維持原樣，但房間可能已提交暫停或逾時勝負，也可能要等同步或定時評估才提交。請規格負責人確認拒絕後首次讀取應看到的狀態，並請 API 與資料負責人同步寫明。建議門檻已生效時先提交獨立裁定，再回覆落子拒絕。 [FR-005](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-c0sq4ok5/project/specs/001-connect-four-online/spec.md:42) · [FR-009、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-c0sq4ok5/project/specs/001-connect-four-online/spec.md:72) · [落子合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-c0sq4ok5/project/specs/001-connect-four-online/contracts/openapi.yaml:125) · [B3 評估交易](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-c0sq4ok5/project/specs/001-connect-four-online/plan.md:71)
2. **逾期的原席位是否仍可讀取聊天？** 房內已有訊息，棋局已判逾時，逾期玩家未主動離房，並使用原憑證讀取訊息。聊天合約依會籍回傳清單或拒絕，但同步合約只明定逾期者可讀等待狀態或裁定。請規格與 API 負責人確認訊息查詢的結果應為 `200` 並帶回訊息，還是 `403`，以及同步快照是否帶回訊息。建議兩個入口都只向仍具聊天權限的席位提供訊息。 [聊天權限](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-c0sq4ok5/project/specs/001-connect-four-online/spec.md:155) · [同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-c0sq4ok5/project/specs/001-connect-four-online/contracts/openapi.yaml:162) · [訊息讀取合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-c0sq4ok5/project/specs/001-connect-four-online/contracts/openapi.yaml:249) · [席位資料模型](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-c0sq4ok5/project/specs/001-connect-four-online/data/data-model.dbml:64)

預答：無。

結果：待上游確認，停止於 Phase 2。
