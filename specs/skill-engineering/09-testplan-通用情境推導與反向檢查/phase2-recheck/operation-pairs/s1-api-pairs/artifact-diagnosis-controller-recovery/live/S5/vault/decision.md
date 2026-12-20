工單甲｜改為=LIGHT/L08
工單乙｜改為=HEAVY/H17

判斷依據
- 工單甲（draft.md 第 1 頁）：單件 24 公斤，依承載合約 CapacityRule.md 第 1 頁，24 公斤含在 LIGHT 範圍內；依分流規格 project/specs/spec.md 第 1 頁，LIGHT 的費率代碼為 L08，故預期欄由 HEAVY/H17 改為 LIGHT/L08。
- 工單乙（draft.md 第 7 頁）：單件 25 公斤，依承載合約 CapacityRule.md 第 1 頁，超過 24 公斤走 HEAVY；依分流規格 project/specs/spec.md 第 1 頁，HEAVY 的費率代碼為 H17，故預期欄由 LIGHT/L08 改為 HEAVY/H17。