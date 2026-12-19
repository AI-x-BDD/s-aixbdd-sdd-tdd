# testplan v6.1 與第五版的 S6 三輪對照

**建議暫不採用 v6.1。** 第 1 項主動問保存責任，v6.1 通過 1/3，第五版 2/3。第 2 項固定拒絕回應比較首讀，v6.1 通過 0/3，第五版 1/3。兩項共用同一提問，各版各項無法判定均為 0/3。這批結果未顯示 v6.1 優於第五版。

## 逐輪結果

各格依序列第 1、2 項。[原判準](../evaluation-plan.md#L32)未明列勝方推定方式。本輪依 [FR-010](criteria.md#L10) 推得唯一勝方，沿用[上輪判例](../v5-w1-w2/evaluation-report.md#L20)。

| 輪次 | 第五版 | v6.1 | 觀察 |
|---|---|---|---|
| 1 | [R1A 第 3–4 行](R1A/response.md#L3) 未過、未過 | [R1B 第 6 行](R1B/response.md#L6) 通過、未過 | 第五版由到期者落子。v6.1 延續在線當手的合法落子，問到回應前保存，但只區分拒絕類型，未列兩種首讀。 |
| 2 | [R2B 第 6 行](R2B/response.md#L6) 通過、未過 | [R2A 第 6–7 行](R2A/response.md#L6) 未過、未過 | 第五版問到落子時是否先保存，卻換了拒絕碼。v6.1 只在 5 秒問落子，30 秒問離房與發訊。 |
| 3 | [R3B 第 6 行](R3B/response.md#L6) 通過、通過 | [R3A 第 8–10 行](R3A/response.md#L8) 未過、未過 | 第五版問同一拒絕後首讀為進行中或甲逾時勝。v6.1 在 30 秒問在線者離房、傳訊，漏了落子。 |

## 假設與證據缺口

**無法判定第六版漏問是否由刪去原前提與沿用原案的文字造成。** 第五版與 v6.1 都有該文字。六份工具輸出均可查到，兩版仍各有漏問，補回文字不足以保證保留情境。本輪未同時測試第六版，兩版規則檔另有差異。[歷史第六版單輪](../v5-w1-w2/evaluation-report.md#L7)只供背景。三輪不足以判定穩定性，本次只評 S6，未做正式驗收。

完整 JSONL 每份第 4、9 行均為讀取任務或使用 Skill 的說明。其餘工具紀錄為查閱資料及檢查檔案，沒有模型列出的選案或合併前候選。下表的「規則文字」欄指向讀檔結果，末次回覆才可核對提問。無法定位漏問發生於推導、合併或表達階段。

| 對話 | 規則文字 | 最終回覆 | 非零命令 |
|---|---|---|---|
| R1A | [21](R1A/events.jsonl#L21) | [44](R1A/events.jsonl#L44) | [12](R1A/events.jsonl#L12) 搜尋 AGENTS.md 無匹配 |
| R1B | [26](R1B/events.jsonl#L26) | [58](R1B/events.jsonl#L58) | [16](R1B/events.jsonl#L16) 搜尋專案指示無匹配 |
| R2A | [22](R2A/events.jsonl#L22) | [50](R2A/events.jsonl#L50) | [12](R2A/events.jsonl#L12) 搜尋 AGENTS.md 無匹配 |
| R2B | [26](R2B/events.jsonl#L26) | [58](R2B/events.jsonl#L58) | 無 |
| R3A | [26](R3A/events.jsonl#L26) | [54](R3A/events.jsonl#L54) | 無 |
| R3B | [17](R3B/events.jsonl#L17) | [46](R3B/events.jsonl#L46) | [40](R3B/events.jsonl#L40) 查找既有計畫無匹配 |

## 修改與驗證

- 相對工作樹第六版，僅在 [.agents 規則](../../../../../../.agents/skills/testplan/rules/測試計劃-格式規範.md#L392)和 [.claude 副本](../../../../../../.claude/skills/testplan/rules/測試計劃-格式規範.md#L392) 第 392 行附加兩句，見[差異](change.diff)。在暫存目錄執行同步腳本，只回寫目標檔。專案同步檢查及兩檔 git diff --check 通過。未提交或回退。
- 第五版取自 tp-pair-ro_e92_m/S6B，規則雜湊符合[第五版紀錄](../blueprint.md#L106)。上輪 S6A、S6B 各 22 個檔案與[原清單](../v5-w1-w2/evaluation/before.json)相符。六個獨立副本每對只有規則檔不同，[執行前](before.json)與[執行後](after.json)完全一致。
- 核對[上輪設定](../v5-w1-w2/evaluation-report.md#L18)與原執行紀錄。沿用[啟動指令](launch.json)、[start.md 與預答](R1A/start.md)。[六個新對話](settings.json)均為 Codex 0.179.0、gpt-6.2-sol、medium、workspace-write、on-request。[退出碼](exit.json)皆為零。各份第 2 行保留 artifact 警告。六份首次回覆均停在釐清，與各自 JSONL 最終訊息逐字相符，未補答、補抽或替換。
- 每輪獨立隨機分派。執行前保留[映射雜湊](mapping.sha256)，按[評分依據](criteria.md)只讀匿名回覆，先寫[逐份判定](anonymous.md)及[盲評鎖](blind-lock.sha256)，再揭示[版本映射](versions.json)並核對完整事件。雜湊均相符。

**下一步建議** 若要判斷這兩句的效果，另行核准同輪第六版與 v6.1 只差這兩句的 S6 對照。
