## Phase 2｜必要業務斷言待釐清

測試規劃停在語意確認。以下決定會改變 API 回應或首次可讀到的保存結果。請由規格權責者確認，再由 API 與資料規劃同步補上適用規則。本次尚不可交給 `tasks`。

1. **跨過 5 秒或 30 秒後，哪個請求必須保存狀態。** 固定同一對局、兩位原玩家與業務時鐘。在門檻剛生效、同步與排程尚未處理時，讓指定玩家先發出一個請求。以請求回應及其後第一次唯讀結果為準。
   - **5 秒。** A 最後在線恰滿 5 秒。仍在線且正輪到的 B 用正確棋局與手數，在有空位的欄送出落子。依 FR-009，B 的落子應被拒絕。合約未說拒絕完成時，房間已保存為 `paused`，或仍是 `playing` 並由下一次同步或排程保存暫停。棋步及手數在兩種結果中都應不變。
   - **30 秒。** A 恰好到期，B 最後在線距今 4 秒。上一筆保存狀態為 `paused`。若 A 先送出資料正確的落子、離開、準備或聊天，各自使用新操作 ID，A 應因逾期被拒，原期限不延長。若改由輪到行棋的 B 先送出正確落子，也不應多下一手。即使請求被拒，尚有兩種保存結果。第一種是請求結束時已保存 `timeout`，B 勝。第二種是仍保存 `in_progress`，由下一次同步或排程完成裁定。對 B 的落子，先完成裁定或維持暫停也會改變 `GAME_FINISHED` 與 `GAME_PAUSED` 的斷言。若 B 先送合規訊息，也需確認這次成功寫入是否同時保存裁定，以及回傳的房間快照顯示何種狀態。
   - **其他到期組合。** 若 B 尚未到期且已離線，應等待 B 返回或到期。若 B 也恰好到期，需判 `void`，勝方為空。對後一組，仍需決定到期者的首個受保護寫入請求遭拒後，當下已保存 `void`，或由同步或排程保存。請明訂哪些操作必須先評估、拒絕後哪些期限效果必須提交，以及首次讀取可見的狀態。落子拒絕條款也應明訂「結果維持」對獨立期限裁定的適用範圍。[FR-005](project/specs/001-connect-four-online/spec.md#user-story-1---與朋友從建房玩到終局-priority-p1) · [FR-009、FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2) · [OpenAPI moves、sync、leave、messages](project/specs/001-connect-four-online/contracts/openapi.yaml#L119) · [B3 交易規劃](project/specs/001-connect-four-online/plan.md#L71)

2. **尚具資格的一方先離開時，逾時與認輸哪個先裁定。** 同一個 `paused` 棋局，A 恰好到期，B 最後在線距今 4 秒。B 用原憑證先送出 `leave`，前後都沒有其他會寫入的操作，再讀第一次保存結果。若先處理 FR-010，則 `timeout`、B 勝，B 的離開只釋出席位。若先套用 `leave` 對尚未裁定對局中仍具資格成員的規則，則 `resignation`、A 勝。若 B 最後在線距今 6 秒、仍在期限內，先評估會進入等待 B 返回或到期的分支。此時也請明訂這次具有資格的 `leave` 如何結束等待。請確認同一交易的先後順序、離開收據與唯一勝方。A 已到期後自行離開的拒絕分支由上一項處理。[FR-008、FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2) · [OpenAPI leave](project/specs/001-connect-four-online/contracts/openapi.yaml#L178) · [D3](project/specs/001-connect-four-online/data/data-model.dbml#L117)

3. **到期原席位能否讀取聊天記錄。** A 已到期且未主動離開，房內已有一則訊息，棋局已因此裁定 B 勝。A 用原憑證分別發出 `GET /messages` 與 `POST /sync`。若到期只取消寫入或續期資格，GET 可回 200 及原訊息，sync 可含同一則訊息。若到期同時取消聊天讀權，GET 應拒絕，sync 仍可顯示裁定，但不能揭露該則訊息。合約一處以「仍有會籍」控制 GET，另一處寫逾期原席僅可讀等待或裁定，而 sync 的 `RoomSnapshot` 必須有 `messages`。請明訂逾期是否保留聊天讀權，以及兩個回應的具體結果。[FR-012、FR-013 與 Assumptions](project/specs/001-connect-four-online/spec.md#user-story-3---在同一房間交換訊息-priority-p3) · [OpenAPI sync](project/specs/001-connect-four-online/contracts/openapi.yaml#L156) · [OpenAPI GET messages](project/specs/001-connect-four-online/contracts/openapi.yaml#L247) · [RoomSnapshot](project/specs/001-connect-four-online/contracts/openapi.yaml#L364)

## 預答

此語意閘門沒有預答。一般測試計劃的「確認」尚未觸發。

## 最終產出

已保留現有規劃輸入。本次未建立 `testplan.md`。請先更新上述規格與合約，再從 testplan Phase 1 重新核對。
