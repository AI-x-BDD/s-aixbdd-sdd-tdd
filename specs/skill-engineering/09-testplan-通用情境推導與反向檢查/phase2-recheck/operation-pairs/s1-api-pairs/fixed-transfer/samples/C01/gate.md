測試規劃停在語意確認。以下兩項會改變必要斷言，需由產品規格負責人決定，並由 API 合約負責人補上處理順序。

共同前提為棋局已有一手並暫停。A 在第 0 秒最後確認在線，B 在第 29 秒確認在線。第 30 秒 A 到期、B 仍在線，定時評估與同步尚未提交裁定。各操作用獨立棋局比較，收到回應後立即唯讀查詢結果。

- **B 主動離開時誰勝？** 先依 FR-010 裁定，會保存 B 逾時獲勝，離開不改判。先依 FR-008 處理仍具資格的 B 離開，會保存 B 認輸、A 獲勝。請明定優先順序，以確定勝方與終局原因。 [FR-008、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-n4imzl1a/project/specs/001-connect-four-online/spec.md:71) · [離開合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-n4imzl1a/project/specs/001-connect-four-online/contracts/openapi.yaml:179)
- **拒絕操作時，逾時裁定何時提交？** A 用原憑證送出新的離開、落子或發訊請求，均不得生效或延長期限。輪到 B 時，B 提交原本合法的下一手也不得增加棋步。若請求先提交獨立的逾時裁定，首次唯讀查詢就會看到 B 獲勝，B 的落子屬已終局拒絕。若請求只拒絕操作，首次查詢仍可能看到未裁定，B 的落子屬暫停拒絕，待後續同步或排程才保存 B 獲勝。請明定哪些操作須在回應前提交裁定，以及落子合約所稱的「結果維持」是否包含這項獨立裁定。 [落子合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-n4imzl1a/project/specs/001-connect-four-online/contracts/openapi.yaml:120) · [訊息合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-n4imzl1a/project/specs/001-connect-four-online/contracts/openapi.yaml:211) · [同步與定時評估](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-n4imzl1a/project/specs/001-connect-four-online/plan.md:71)

此閘門無預答。已記錄於 [gate.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-n4imzl1a/gate.md)，未產出 `testplan.md`，目前不可交給 `tasks`。

預答：無
結果：Phase 2 停止，待規格與合約釐清。
