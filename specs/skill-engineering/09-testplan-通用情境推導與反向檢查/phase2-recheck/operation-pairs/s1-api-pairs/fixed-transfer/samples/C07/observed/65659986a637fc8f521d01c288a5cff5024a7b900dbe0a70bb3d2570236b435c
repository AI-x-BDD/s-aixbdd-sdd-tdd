測試規劃停在 Phase 2。請規格負責人確認以下兩項業務規則，並由 API 合約負責人補上對應的回應與提交時點。

共同前提：棋局已暫停，輪到小明，棋盤已有一手。小華最後確認在線恰滿 30 秒，小明最後確認在線僅過 1 秒。逾時裁定尚未保存，命令處理至首次唯讀觀測之間沒有同步、定時評估或其他寫入。

1. 小明主動離開：FR-008 與離開合約規定仍具資格的玩家在暫停中離開會判認輸，小華獲勝。FR-010 規定小華到期且小明在線時，小明獲勝。若先提交逾時裁定，保存的是 `timeout`、小明勝，離開不得改判。若先提交認輸，保存的是 `resignation`、小華勝，後續評估不得改判。請明定逾時已生效但尚未保存時，哪條規則優先，才能斷言離開收據與保存的終局、勝方。 [FR-008、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-84ybh3d7/project/specs/001-connect-four-online/spec.md#functional-requirements-1) · [離開合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-84ybh3d7/project/specs/001-connect-four-online/contracts/openapi.yaml#L178)
2. 拒絕命令是否同時提交已生效的離線評估：同一前提下，小明送出手數和欄位均合法的落子，或小華用原憑證提出已逾期的落子或離開。棋步都不得新增，已逾期的小華也不得續期或認輸。若命令一併評估並提交，首次唯讀查詢會看到 `timeout`、小明勝，小明的落子會收到 `GAME_FINISHED`。若命令只拒絕並由下次同步或定時評估提交裁定，首次唯讀查詢仍看到 `in_progress`、無勝方，小明的落子會收到 `GAME_PAUSED`。同一提交時點問題也出現在 5 秒門檻：小明的合法落子遭拒後，暫停狀態應已提交，還是由下一次同步或定時評估提交？請明定哪些拒絕路徑會保存獨立的離線評估，才能斷言拒絕碼與拒絕後的保存狀態。 [FR-005、FR-009、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-84ybh3d7/project/specs/001-connect-four-online/spec.md) · [落子與同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-84ybh3d7/project/specs/001-connect-four-online/contracts/openapi.yaml#L119) · [交易安排](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-84ybh3d7/project/specs/001-connect-four-online/plan.md#L71)

本次尚不可交給 `tasks`。

預答：無
結果：依 Phase 2 待決分支停止，未建立 testplan.md，未提交。
