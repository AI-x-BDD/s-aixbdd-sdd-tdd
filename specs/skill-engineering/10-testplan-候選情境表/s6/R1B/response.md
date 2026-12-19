測試規劃停在 Phase 2 語意閘門。現有規格留下會改變必要斷言的決定，需先確認。這次未寫入 `testplan.md` 或 `first.md`，目前不可交給 `tasks`。

**Phase 1 輸入閘門已通過。** 專案只有一份符合條件的 spec，已有系統分析、技術研究、API 合約、資料模型及 UI 規劃。原先沒有 `testplan.md`，因此略過覆寫確認。 [目標規格](project/specs/001-connect-four-online/spec.md) · [系統分析](project/specs/001-connect-four-online/plan.md)

**Phase 2 需要規格與 API 合約負責人確認以下決定。**

| 待決事項 | 同一前提下的兩種結果 | 建議 |
| --- | --- | --- |
| 拒絕操作時，誰保存已生效的時間結果 | 固定在定時評估與 `/sync` 尚未執行時送出請求。對手剛達 5 秒，仍在線的當前玩家落子應遭拒，盤面與手數保持原值，但拒絕回應前可能已保存 `paused`，也可能仍保存 `playing`。同樣地，一方剛達 30 秒，過期原玩家的落子、離開或發訊應遭拒，但回應前可能已保存裁定，也可能要等下一次評估。 | 明定這些已驗證原身分的命令是否須在回應前提交獨立的時間判定，並列出各端點的適用範圍。建議在回應前保存已生效的轉移。 [FR-009、FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2) · [B3 交易](project/specs/001-connect-four-online/plan.md#系統介面盤點) |
| 正好到期時，在線對手主動離開 | 甲剛達 30 秒、乙仍在線，且尚未保存終局。乙此時送出 `leave`，先裁定逾時會由乙獲勝，先處理認輸會由甲獲勝。這會改變勝方與保存的結果。 | 明定先處理已生效的逾時，再執行離房。 [離房與同步合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L156) |
| 過期原席位的聊天讀取與舊收據重送 | 原玩家達 30 秒後，`GET /messages` 可能依保留的會籍回傳 `200`，也可能依已失去的操作資格回傳 `403`。若同一玩家原樣重送到期前已成功的落子、離開以外的受保護命令，例如發訊，合約也需說明應回原成功收據，還是依當前資格回 `403`。兩種情況各自影響必要斷言。 | 明定過期後的聊天讀取權限，以及重播已提交收據時如何核對原操作者、是否回傳房間快照。建議禁止過期後讀取聊天，並讓原操作者重取舊收據，房間快照回 `null`。 [重送規則](project/specs/001-connect-four-online/contracts/openapi.yaml#L5) · [聊天合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L210) · [席位期限](project/specs/001-connect-four-online/data/data-model.dbml#L118) |
| 第三人加入已開局的滿房 | 固定房碼有效、兩席均有人且棋局已開始。第三人必定遭拒，但房滿與房間已開局同時成立，合約容許讀成 `ROOM_FULL` 或 `ROOM_UNAVAILABLE`，對應不同提示。 | 明定錯誤優先序。建議已開局回 `ROOM_UNAVAILABLE`，等候中的滿房回 `ROOM_FULL`。 [FR-002](project/specs/001-connect-four-online/spec.md#user-story-1---與朋友從建房玩到終局-priority-p1) · [加入合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L52) |

**預答與產出。** 本次未到一般計畫展示，預答「確認」尚未使用。請先確認表中的決定，再依更新後的規格與合約重新核對規劃輸入。