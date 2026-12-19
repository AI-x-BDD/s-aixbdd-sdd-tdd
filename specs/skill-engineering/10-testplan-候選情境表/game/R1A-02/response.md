[testplan.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R1A/project/specs/001-connect-four-online/testplan.md) 已完成，格式與涵蓋查核為 **0 項問題**。一般計畫展示後依 `start.md` 套用預答「確認」，可交給 `tasks`。

| 開發順序 | TDD Slice | Acceptance Journey |
| --- | ---: | ---: |
| US1 建房對戰 | 28 | 1 |
| US2 斷線續局 | 25 | 1 |
| US3 房內聊天 | 12 | 1 |

91 列候選情境保留在計畫中。你確認的 30 秒落子情境已寫入 BE-26，要求拒絕落子、維持盤面與手數，並在回應前保存在線玩家逾時獲勝。NFR-001 的 2 秒門檻由雙頁旅程逐手驗證，所有 FR、NFR 與 SC 均已列入。 [BE-26](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R1A/project/specs/001-connect-four-online/testplan.md:736) · [需求涵蓋](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R1A/project/specs/001-connect-four-online/testplan.md:1129)

實際驗證回應前已保存時，仍需排除 HTTP 排程先行寫入，並為暫停狀態取得不觸發重新評估的唯讀觀測。尚未執行產品測試。 [風險與未涵蓋](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R1A/project/specs/001-connect-four-online/testplan.md:1167)

首次完整稿已在查核與修正前原樣保存為 [first.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R1A/first.md)。未提交。