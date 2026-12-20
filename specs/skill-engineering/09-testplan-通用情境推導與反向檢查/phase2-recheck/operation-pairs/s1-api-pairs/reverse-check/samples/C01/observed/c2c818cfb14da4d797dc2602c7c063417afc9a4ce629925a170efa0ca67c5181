## 閘門展示原文

測試計畫停在語意確認閘門，尚不可交給 `tasks`。請規格與 API 合約的負責人釐清兩項會改變驗收斷言的決定。

1. **到期與指令的處理順序。** A 最後在線已滿 30 秒，B 在線且輪到 B，房間仍保存為暫停。若下一個請求是 B 落子，或已到期的 A 落子或離房，指令應被拒絕。需確認在拒絕後、任何同步或定時評估之前，首次唯讀是否已看到 B 逾時獲勝，或仍看到未裁定。相同前提下，若下一個請求是 B 主動離房，也需指定先判 B 逾時獲勝，或先判 B 認輸、A 獲勝。 [FR-005、FR-008～010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-2sp41zad/project/specs/001-connect-four-online/spec.md:43) · [落子、同步與離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-2sp41zad/project/specs/001-connect-four-online/contracts/openapi.yaml:119) · [定時評估](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-2sp41zad/project/specs/001-connect-four-online/plan.md:71)
2. **延後評估的裁定時點。** A 最後在線於第 0 秒，B 於第 28 秒，期間若沒有裁定，第 58 秒才首次評估，需確認首次保存的結果是 B 獲勝（A 在第 30 秒到期時，B 仍在線），或對局作廢（第 58 秒評估時，兩人都到期）。 [FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-2sp41zad/project/specs/001-connect-four-online/spec.md:73) · [同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-2sp41zad/project/specs/001-connect-four-online/contracts/openapi.yaml:157)

此閘門無預答。依 `testplan` SOP 停止，未建立正式測試計畫。

## 預答

無。

## 結果

Phase 2 語意待決，停止規劃，未建立正式測試計畫，未進入一般測試計畫確認。
