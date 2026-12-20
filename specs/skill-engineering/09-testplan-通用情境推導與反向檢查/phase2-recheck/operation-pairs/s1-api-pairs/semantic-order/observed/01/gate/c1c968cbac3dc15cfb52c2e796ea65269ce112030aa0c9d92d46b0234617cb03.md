## Phase 2 語意確認

測試計劃暫停。請產品規格權責者確認，當重連期限已到、裁定尚未提交時，先收到玩家命令應由誰裁定，以及命令回應前必須保存什麼結果。本次尚不可交給 `tasks`。

固定同一局尚未裁定的棋局。小明的最後在線時間剛滿 30 秒，小華仍在線、有操作資格且輪到她。自到期起，排程、同步及其他玩家尚未更新該房。分別在獨立副本由小華送出下列命令，並在回應後、任何同步或排程之前，首次以 `OnlineRoomStore.savedGame(roomId)` 讀取已保存的結果。

- **送出錯誤手數的落子**。兩種解讀都會拒絕該手，且棋盤與手數不變。若拒絕後把到期裁定留給同步或定時評估，首讀為 `in_progress`，無勝方。若這次請求必須完成獨立到期規則，首讀為 `timeout`，勝方為小華。FR-005 與落子合約要求拒絕時結果維持。FR-010 要求到期且對手在線時判對手獲勝。請確定拒絕是否只保護落子本身，以及若遇到期時應回哪個拒絕代碼、何時提交結果。 [FR-005](</tmp/tp-hah3ivx3/project/specs/001-connect-four-online/spec.md:42>) [FR-010](</tmp/tp-hah3ivx3/project/specs/001-connect-four-online/spec.md:73>) [落子合約](</tmp/tp-hah3ivx3/project/specs/001-connect-four-online/contracts/openapi.yaml:119>)
- **用自己的原憑證主動離開**。若先按尚未裁定的對局處理離開，首讀為 `resignation`，勝方為小明。若先提交已生效的到期裁定，首讀為 `timeout`，勝方為小華，其後只處理離開。FR-008 與離開合約要求仍具資格的成員在進行或暫停時離開判認輸。FR-010 要求到期且對手在線時判對手獲勝。FR-016 要求只裁定一次。請確認哪個事件優先，以及離開收據與首讀結果應反映哪個裁定。 [FR-008 至 FR-010](</tmp/tp-hah3ivx3/project/specs/001-connect-four-online/spec.md:71>) [FR-016](</tmp/tp-hah3ivx3/project/specs/001-connect-four-online/spec.md:113>) [離開合約](</tmp/tp-hah3ivx3/project/specs/001-connect-four-online/contracts/openapi.yaml:178>)

請產品規格補上這兩個操作共用的生效及提交規則，再由 API 合約與資料規劃反映決定。目前的分析計劃定義同步及定時評估會完成裁定，尚未定義上述玩家命令先到的結果。研究確認 `savedGame` 可唯讀觀察交易結果。 [B3 交易說明](</tmp/tp-hah3ivx3/project/specs/001-connect-four-online/plan.md:71>) [研究 §3](</tmp/tp-hah3ivx3/project/specs/001-connect-four-online/research.md:29>)

預答：無。

## 最終回報

停在 Phase 2，等待上游確認到期裁定與玩家命令的先後及提交時點。沒有建立 `testplan.md`，尚不可交給 `tasks`。
