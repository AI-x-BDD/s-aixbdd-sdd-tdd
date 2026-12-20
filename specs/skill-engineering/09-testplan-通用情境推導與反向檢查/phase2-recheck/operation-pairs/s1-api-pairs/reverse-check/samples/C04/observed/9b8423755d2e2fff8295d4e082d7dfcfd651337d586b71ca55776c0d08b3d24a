## Phase 2 業務語意待決

測試規劃停在 Phase 2。以下決定會改變必要斷言。請先補齊上游規格與合約，才能交給 `tasks`。

1. **拒絕操作是否同時保存時間裁定。** 棋局仍保存為進行中，輪到在線的甲，乙最後在線已達 5 秒或 30 秒。甲送出盤面上原本合法的一手，或在 30 秒由已到期的乙以原憑證送出離房。請求都應被拒絕，棋步與手數維持原值。收到拒絕後、下一次同步或定時評估前，唯讀觀測可能已看到暫停或甲逾時勝，也可能仍讀到原狀態和 `in_progress`。請規格與 B2／B3 合約補定拒絕回應前是否必須提交獨立的時間裁定，以及落子拒絕的對應錯誤。 [FR-005、FR-008～FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6238sjok/project/specs/001-connect-four-online/spec.md:71) · [落子及離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6238sjok/project/specs/001-connect-four-online/contracts/openapi.yaml:119) · [B3 評估與交易](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6238sjok/project/specs/001-connect-four-online/plan.md:71)
2. **到期與仍有資格玩家的主動離房何者優先。** 乙剛滿 30 秒，甲仍在線且有資格，棋局尚未寫入終局。甲此時主動離房。若先裁定到期，甲以 `timeout` 獲勝後離房。若先處理離房，乙以 `resignation` 獲勝。請規格與 B3 離房合約指定優先順序及應保存的結果與勝方。 [FR-008、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6238sjok/project/specs/001-connect-four-online/spec.md:71) · [離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6238sjok/project/specs/001-connect-four-online/contracts/openapi.yaml:185)
3. **哪些操作確認在線。** 甲在上次同步後第 4 秒成功落子，乙保持在線，甲在第 5 秒由乙同步觀察前沒有再同步。若落子會更新甲的最後在線時間，棋局仍可行棋。若只有同步更新，棋局此時必須暫停，兩種處理也會導致不同的 30 秒截止時間。請規格與合約列出哪些房內操作會更新最後在線時間。 [FR-009、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6238sjok/project/specs/001-connect-four-online/spec.md:72) · [同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6238sjok/project/specs/001-connect-four-online/contracts/openapi.yaml:156)
4. **已到期原席位的聊天讀權。** 終局房已有訊息，甲已到期且從未主動離房，以原憑證同步並讀取訊息。同步允許其讀取裁定，且快照有 `messages` 欄位。聊天讀取限「仍有會籍的原席位」，但未定義到期是否失去這項讀權。兩種結果是甲仍可讀到已保存的訊息，或甲只可讀裁定、快照不揭露訊息且聊天讀取被拒絕。請規格與 B3／B4 合約明定到期身分對兩條讀取路徑的權限。 [FR-012、FR-013](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6238sjok/project/specs/001-connect-four-online/spec.md:94) · [訊息讀取合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6238sjok/project/specs/001-connect-four-online/contracts/openapi.yaml:247) · [快照欄位](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-6238sjok/project/specs/001-connect-four-online/contracts/openapi.yaml:364)

依 `testplan` 技能的待決分支停止。未建立 `testplan.md`，未提交。

**預答**：無。

**結果**：規格與合約待補，停止本次規劃。
