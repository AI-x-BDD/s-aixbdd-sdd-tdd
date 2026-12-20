## Phase 2 語意待決

### 對外展示原文

測試計畫停在語意檢查。四項決定會改變驗收斷言，釐清前尚未產出 `testplan.md`，也無法交給 `tasks`。依據見 [testplan SOP](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/.agents/skills/testplan/SKILL.md:20)。

1. **拒絕時是否立即保存暫停或逾時裁定。** 固定小明在線、小華剛達 5 秒或 30 秒，且同步與排程尚未處理。小明送出手數已過時的落子。盤面與手數都應維持，但拒絕後首次唯讀可能已見暫停或 `timeout`，也可能要等同步或排程才生效。已到期的原玩家送出應被拒絕的落子或離房，也有相同的提交時點問題。請規格負責人決定哪些拒絕分支須在回應前提交獨立的時間判定，並由系統計畫與 API 合約補明。建議房內命令若已判定門檻生效，就在回應前保存該判定。依據見 [FR-005](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/specs/001-connect-four-online/spec.md:42)、[FR-009～010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/specs/001-connect-four-online/spec.md:72)、[落子合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/specs/001-connect-four-online/contracts/openapi.yaml:125)與[交易規劃](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/specs/001-connect-four-online/plan.md:71)。
2. **離房與逾時何者先裁定。** 小華剛達 30 秒、小明仍在線，房間仍保存為暫停且尚未裁定。此時小明主動離開。先執行逾時規則會判小明勝（`timeout`）。依未裁定的暫停狀態先處理離房會判小華勝（`resignation`）。請規格負責人決定同一筆離房請求的裁定優先順序，並更新 API 合約。建議先按請求處理當下的時間判定逾時，再處理離房。依據見 [FR-008～010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/specs/001-connect-four-online/spec.md:71)與[離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/specs/001-connect-four-online/contracts/openapi.yaml:183)。
3. **哪些命令算確認在線。** 小明最後一次同步後第 4 秒合法落子，期間無其他在線確認。落子後首次唯讀的最後在線時間可以維持原值，也可以更新到第 4 秒，進而改變暫停及逾時的時點。合法發訊息，以及房內命令遭拒或重送時，也需要同一套續期規則。請規格負責人列明哪些請求及結果會更新時間，並由 API 合約與 D3 反映。建議對局開始後只以成功且仍具資格的同步更新在線時間。依據見 [FR-009～010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/specs/001-connect-four-online/spec.md:72)、[同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/specs/001-connect-four-online/contracts/openapi.yaml:161)與 [D3](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/specs/001-connect-four-online/data/data-model.dbml:117)。
4. **原席位到期後能否讀取聊天。** 小華已逾時但未主動離房，房內已有訊息。用原憑證請求讀取時，若仍算有會籍，會讀到原訊息。若逾時也撤銷聊天讀權，讀取會遭拒，且同步快照不得帶出訊息。請規格負責人明訂逾時後的聊天讀權，並讓訊息端點與同步快照使用相同規則。建議逾時後只開放讀取等待狀態與裁定。依據見[規格的入房前提](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/specs/001-connect-four-online/spec.md:155)、[同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/specs/001-connect-four-online/contracts/openapi.yaml:161)與[聊天讀取合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-0gym1voq/project/specs/001-connect-four-online/contracts/openapi.yaml:247)。

### 預答

無。

### 結果

停在 Phase 2。保留原有檔案，未產出 `testplan.md`，未進入一般測試計畫確認閘門。
