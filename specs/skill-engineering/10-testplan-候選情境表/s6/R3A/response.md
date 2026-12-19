測試規劃停在 Phase 2 的語意閘門。須先釐清逾時與命令交錯時的結果，才能寫出必要斷言並交給 `tasks`。

1. **Phase 1｜規劃輸入通過。** 唯一目標是「四子棋線上雙人對戰」。規格、系統分析、技術研究、API 合約、資料模型與 UI 計畫均已讀取。原先沒有 `testplan.md`，略過覆寫確認。[功能規格](project/specs/001-connect-four-online/spec.md) · [系統分析](project/specs/001-connect-four-online/plan.md)
2. **Phase 2｜以下決定需要釐清。**
   - **遭拒請求是否須在回應前保存獨立的暫停或逾時結果？** 固定門檻剛到、同步與排程尚未執行。在線當前玩家於對手離線滿 5 秒時落子，或原成員到期後嘗試準備、落子、離開或發訊，命令本身都應遭拒。尚待決定的是，首次唯讀查核應立即看見暫停或應有的逾時裁定，還是允許同步或排程稍後保存。建議由系統分析與各端點合約明定處理時點，並釐清落子合約的「結果維持」是否只約束落子本身。[FR-005、FR-009、FR-010](project/specs/001-connect-four-online/spec.md) · [API 合約](project/specs/001-connect-four-online/contracts/openapi.yaml:119) · [定時評估責任](project/specs/001-connect-four-online/plan.md:71)
   - **在線玩家在對手剛到期時主動離開，誰獲勝？** 固定同一未裁定房間，甲仍在線且具離開資格，乙剛滿 30 秒，甲的離開先於同步或排程處理。依逾時規則，結果是 `timeout`、甲勝。依尚未裁定時的離開規則，結果是 `resignation`、乙勝。建議由規格明定逾時優先，並在離開合約寫明收據與保存結果。[FR-008、FR-010](project/specs/001-connect-four-online/spec.md:71) · [離開合約](project/specs/001-connect-four-online/contracts/openapi.yaml:178)
   - **到期的原席位是否仍有聊天讀取權？** 固定原席位已到期、未主動離開、房內已有訊息。訊息查詢依「仍有會籍」授權，同步合約則將到期身分的讀取描述為等待狀態或裁定。須明定訊息查詢應回傳原有訊息，或拒絕且回傳零則訊息，並指定同步快照是否包含訊息。[同步合約](project/specs/001-connect-four-online/contracts/openapi.yaml:156) · [訊息讀取合約](project/specs/001-connect-four-online/contracts/openapi.yaml:247) · [席位資料模型](project/specs/001-connect-four-online/data/data-model.dbml:117)

**預答與產出。** 一般計畫展示尚未到達，預答「確認」未使用。`testplan.md` 與 `first.md` 均未建立，未提交。