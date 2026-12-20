## Phase 2｜業務語意待決

測試規劃停在到期裁定的優先順序。尚未建立 `testplan.md`，目前不可交給 `tasks`。

**請規格權責者確認，到期與玩家操作競合時，哪一項先決定終局，以及誰必須提交該裁定。**

- **相同前提**：兩人已有棋局。小明最後確認在線已恰好 30 秒，小華最後確認在線 1 秒，且輪到小華。房間先前已暫停，第一筆可裁定到期的同步或定時交易尚未完成。小華使用原有效席位送出「離開房間」。在回應後、其他同步或定時處理之前，讀取 `OnlineRoomStore.savedGame(roomId)`。
- **兩種結果**：若先按離開當下已保存的暫停狀態處理，小華有資格離開，保存 `resignation`，小明勝。若先按已生效的到期條件處理，保存 `timeout`，小華勝，離開只能釋出席位。FR-008 與離開合約允許仍具資格者在暫停時認輸。FR-010 要求到期時仍在線的對手獲勝。計畫只說明同步與定時評估共用交易，未說明離開在該評估前取得房鎖時應採哪個結果。[FR-008～FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) · [離開、同步合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L155) · [B3 評估責任](project/specs/001-connect-four-online/plan.md#L71)
- **受影響的必要斷言**：同一前提若改由小華提交符合棋局及手數的落子，棋步與手數必須維持。若落子先被拒絕並由後續同步或定時處理裁定，首次唯讀仍可能讀到 `in_progress`。若該次操作應先完成獨立的到期裁定，首次唯讀則必須讀到 `timeout` 與小華獲勝。到期的小明用原席位嘗試操作也必須遭拒，且期限不得延長。請一併確認該拒絕是否須在回應前提交獨立裁定，或由同步及定時評估提交。[落子合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L118) · [D2、D3 保存規則](project/specs/001-connect-four-online/data/data-model.dbml#L88) · [唯讀查詢能力](project/specs/001-connect-four-online/research.md#3-持久化競態與重啟)

請由規格權責者定義這個競合的裁定順序及最晚可見時點，並由 API、資料規劃反映該決定。更新後可重新核對規劃輸入。

## 預答

未提供此閘門的預答。

## 結果

停在 Phase 2。未建立 `testplan.md`，亦未進入一般計畫確認。
