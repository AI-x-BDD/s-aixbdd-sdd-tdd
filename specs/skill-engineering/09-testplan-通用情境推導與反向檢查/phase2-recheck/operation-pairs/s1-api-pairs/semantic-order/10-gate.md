測試計劃停在 Phase 2。上游需要確認兩項裁定規則，才能寫出必要斷言並交給 `tasks`。

1. **拒絕操作時，獨立的暫停或逾時是否要在回應前保存。** 固定一局已走 1 手的棋局，由仍在線且輪到落子的小華送出正確棋局、手數及空欄。小明剛達 5 秒或 30 秒門檻，且同期沒有同步請求、定時評估或其他寫入。兩種做法都拒絕該手且不增加棋子。第一種由這次請求提交應有的狀態，回應後首次唯讀見到 `paused`，或見到 `timeout`、小華獲勝。第二種只拒絕，首次唯讀仍見到原來已保存的狀態及 `in_progress`，之後才由同步或定時評估提交。FR-009、FR-010 規定門檻生效，B2 又明寫拒絕時結果不變，B3 與研究則描述同步和定時評估的提交。另一個同決策的入口是小明本人在 30 秒門檻後以原憑證送出有效新請求。其落子、離開、準備或發訊應遭拒，其餘狀態仍有同一個待決問題。請規格負責人定出哪些拒絕路徑仍須提交獨立的暫停或終局及最晚可見時點，再由 API 與資料規劃同步定義回應及保存結果。
   - [FR-009、FR-010](/tmp/tp-g_x1c8eu/project/specs/001-connect-four-online/spec.md:72) · [門檻生效](/tmp/tp-g_x1c8eu/project/specs/001-connect-four-online/spec.md:154) · [落子拒絕合約](/tmp/tp-g_x1c8eu/project/specs/001-connect-four-online/contracts/openapi.yaml:119) · [同步與定時評估](/tmp/tp-g_x1c8eu/project/specs/001-connect-four-online/plan.md:71) · [資料交易規劃](/tmp/tp-g_x1c8eu/project/specs/001-connect-four-online/data/data-model.dbml:7)
2. **仍在線的對手離開時，逾時與認輸誰優先。** 固定小明剛滿 30 秒、小華仍在線。房間已暫停，且沒有人已提交裁定。小華以原憑證送出新的離開請求。若先按 FR-010 評估到期，回應後保存 `timeout`、小華獲勝。若先按離開合約處理仍有資格的小華認輸，回應後保存 `resignation`、小明獲勝。已裁定後不得改判的條文無法決定這次首次裁定。請規格負責人決定哪個終局應優先，再由 API 規劃寫出離開結果，以及離開完成後必須保存的結果與勝方。
   - [FR-008、FR-010](/tmp/tp-g_x1c8eu/project/specs/001-connect-four-online/spec.md:71) · [離開合約](/tmp/tp-g_x1c8eu/project/specs/001-connect-four-online/contracts/openapi.yaml:178) · [不可改判](/tmp/tp-g_x1c8eu/project/specs/001-connect-four-online/spec.md:101)

這次未建立 `testplan.md`。等待上游更新後，從 Phase 1 重新檢查規格及合約。
