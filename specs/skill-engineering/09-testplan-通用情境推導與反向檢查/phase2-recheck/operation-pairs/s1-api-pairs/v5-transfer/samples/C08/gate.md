## 語意確認閘門

測試規劃已停在語意確認閘門，尚不能交給 `tasks`。請規格與 API 合約維護者確認，對手剛達 30 秒重連期限、裁定尚未保存時，房內命令是否必須先完成逾時裁定。

- **落子**。甲仍在線且輪到甲，乙恰好 30 秒未確認在線。甲提交過期手數，在同步或排程介入前立即用 `savedGame(roomId)` 唯讀查詢。兩種處理都會拒絕落子並保留棋盤和手數，但首次查詢可能已顯示甲逾時獲勝，也可能仍顯示棋局進行中，等下一次同步或定時評估才裁定。這決定了拒絕後應斷言的保存結果。 [FR-005、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-hv12oadj/project/specs/001-connect-four-online/spec.md:42) · [落子合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-hv12oadj/project/specs/001-connect-four-online/contracts/openapi.yaml:119) · [唯讀查詢依據](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-hv12oadj/project/specs/001-connect-four-online/research.md:34)
- **主動離開**。在相同時間與席位條件下，改由甲送出離開。先裁定逾時會保存甲勝，先處理離開則會保存乙因甲認輸而勝。這決定了唯一終局應保存的原因與勝方。 [FR-008 至 FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-hv12oadj/project/specs/001-connect-four-online/spec.md:71) · [離開合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-hv12oadj/project/specs/001-connect-four-online/contracts/openapi.yaml:178)

建議明定執行房內命令前先評估並保存已生效的逾時裁定，即使命令被拒絕也保留裁定。請將決定補入規格及受影響的 API 合約，供下次核對。現行計畫只明定同步與定時評估的交易行為。 [系統計畫](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-hv12oadj/project/specs/001-connect-four-online/plan.md:71)

**預答**：無。

**結果**：待規格與 API 合約維護者決定。依 Phase 2 停止，未建立正式測試計畫。
