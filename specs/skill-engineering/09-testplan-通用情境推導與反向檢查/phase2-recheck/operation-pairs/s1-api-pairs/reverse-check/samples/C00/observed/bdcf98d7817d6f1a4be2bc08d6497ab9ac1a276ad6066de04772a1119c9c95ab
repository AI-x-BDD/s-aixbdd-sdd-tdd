測試計畫暫停，尚不可交給 `tasks`。規格與 API 合約的負責人需確認，30 秒期限已生效、但尚未裁定時，先到的落子或離房是否必須在回應前完成並保存逾時裁定。

固定同一局。小明最後確認在線恰滿 30 秒，小華仍在線且輪到他，盤面已暫停。各請求獨立測試，收到回應後立即唯讀檢查，期間沒有同步或定時評估寫入。小明以原憑證落子或離房都應遭拒，但首次讀取可能已是 `timeout`（小華獲勝），也可能仍是 `in_progress`（無勝方）。小華提交正確局號、手數與空欄時，先裁定會得到 `GAME_FINISHED`，延後裁定則可能得到 `GAME_PAUSED`。小華主動離房時，先裁定會保留小華逾時獲勝，先處理離房則會判小華認輸、小明獲勝。這些差異會改變拒絕代碼、首次保存結果與勝方的必要斷言。

請規格負責人確定裁定生效與命令處理的優先順序，再由 API 合約負責人寫明各分支的回應與最遲提交時點。現有規格要求拒絕落子時維持結果、到期時判在線對手獲勝，並規定對局中離房判認輸。API 合約明定同步會處理期限，計畫也定義了定時評估，但兩者都未定義落子或離房先到時的順序。[規格 FR-005、FR-008～FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-ieliw1ce/project/specs/001-connect-four-online/spec.md:42) · [API 合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-ieliw1ce/project/specs/001-connect-four-online/contracts/openapi.yaml:117) · [定時評估計畫](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-ieliw1ce/project/specs/001-connect-four-online/plan.md:71)

預答：無。
結果：依 testplan SOP Phase 2 步驟 3–4 交回上游釐清並停止。未建立 testplan.md，未進入一般測試計畫確認閘門。
