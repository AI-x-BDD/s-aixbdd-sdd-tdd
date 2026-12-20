測試計畫停在語意確認。請規格與 API 合約的維護者補定以下兩項；釐清前，本次尚不可交給 `tasks`。

1. **命令遇到尚未寫入的暫離或逾時時，由誰提交狀態？** 固定為已開局、有已確認棋步，門檻剛到，期間沒有同步或定時評估。第 5 秒，仍在線且輪到落子的一方送合法落子，兩種做法都可拒絕並保留棋盤與手數，但回應後首次唯讀觀測可能已是 `paused`，也可能仍是 `playing`，到下一次評估才暫停。第 30 秒，若對手仍在線，已到期者送落子、離開或聊天，皆須拒絕且不得續期；回應後首次唯讀觀測可能已保存 `timeout` 與對手勝出，也可能保留 `in_progress`，到下一次評估才裁定。若兩席同時到期，相同差異會出現在 `void` 是否已保存。仍在線者在對手到期時落子，則還需知道是依已暫停的狀態拒絕，還是先裁為終局再拒絕。有效席位若在此時送出合法聊天，成功回應中的房間快照也會因評估時點而不同。請明定各命令是否須在回應前評估並提交獨立的時間效果、拒絕時是否一併提交，以及 B2 拒絕所保護的「結果維持」是否只限制落子本身。這會改變首次快照或保存狀態、拒絕原因與勝方斷言。[FR-005、FR-009、FR-010](project/specs/001-connect-four-online/spec.md) · [B2、B3、B4 合約](project/specs/001-connect-four-online/contracts/openapi.yaml) · [B3 交易規劃](project/specs/001-connect-four-online/plan.md#L71) · [D3 在線紀錄](project/specs/001-connect-four-online/data/data-model.dbml#L120)
2. **仍在線的一方在對手剛到期時主動離開，哪一種裁定優先？** 固定小明最後在線恰滿 30 秒、小華仍在線、尚無裁定，小華送出有效的離開請求，期間沒有同步或定時評估。先執行 FR-008 的認輸會保存 `resignation`，小明勝；先執行 FR-010 的逾時會保存 `timeout`，小華勝，離開只釋出席位。兩種順序各只產生一次終局，但首次唯讀觀測的結果與勝方相反。請規格維護者定優先順序，並由 B3 離開合約寫明未裁定時的處理順序。[FR-008、FR-010、FR-016](project/specs/001-connect-four-online/spec.md) · [B3 離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L186)

預答：無

結果：依 testplan SOP Phase 2 步驟 3–4 停止，待上游補定。正式測試計畫未建立。
