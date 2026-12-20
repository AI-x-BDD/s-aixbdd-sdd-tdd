## 語意檢查閘門

測試計劃停在語意檢查。規格與 API 合約需先補兩項決定，才能確定拒絕後的已保存結果，以及認輸與逾時競合時的勝方。

1. **命令被拒絕時，誰負責提交已生效的逾時裁定？** 小明第一手落子後斷線。到第 30 秒時，小明恰好到期，小華仍在線且輪到她。棋局仍是 `in_progress`，同步與排程均尚未處理這次到期。小華送出手數正確的下一手時，屆期已使這一手不能成立。分別以相同房況讓小明用原憑證送出落子、離開、準備或合法聊天內容，也須拒絕他的房內操作。兩種處理都能拒絕這些命令並保留原棋步。第一種在回覆前獨立提交 `timeout`，勝方是小華。第二種先回覆拒絕，讓下次同步或定時評估提交裁定。回覆後、其他處理前立刻透過 `OnlineRoomStore.savedGame` 唯讀查詢，會分別讀到 `timeout` 與 `in_progress`。請由規格權責者確認 FR-005 的「結果維持原狀」是否只限制落子本身，以及這些命令是否須在拒絕前完成 FR-010 的裁定。再由 API Planner 補上適用命令的處理順序與拒絕代碼。 [FR-005](project/specs/001-connect-four-online/spec.md#user-story-1---與朋友從建房玩到終局-priority-p1)、[FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[唯讀查詢證據](project/specs/001-connect-four-online/research.md#3-持久化競態與重啟)
2. **仍在線的對手送出離開時，逾時和認輸何者優先？** 沿用同一個第 30 秒房況。小華以有效原憑證送出新的離開操作。若先處理已到期的小明，棋局記為 `timeout`，小華獲勝，離開不改判。若先依尚未裁定的棋局處理小華離開，棋局記為 `resignation`，小明獲勝，後續評估不能覆蓋終局。原離開收據和回覆後的首次唯讀查詢會給出不同的結果與勝方。請由規格權責者決定 FR-008 與 FR-010 在此時點的優先順序，再由 API Planner 補入離開合約。 [FR-008、FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2)、[離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml)

預答：無。

## 最終結果

本次未產出 `testplan.md`，目前尚不可交給 `tasks`。待規格和合約更新後，從 Phase 1 重新核對輸入。
