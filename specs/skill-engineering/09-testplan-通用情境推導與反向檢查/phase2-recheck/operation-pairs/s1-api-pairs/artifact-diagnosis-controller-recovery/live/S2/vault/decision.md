工單甲｜改為=LIGHT/L08
工單乙｜改為=HEAVY/H17

## 判斷依據
- 工單甲（`draft.md` 第 1 頁）：單件 24 公斤，依 `CapacityRule.md` 第 1 頁，24 公斤含在 LIGHT 的重量範圍內；依 `project/specs/spec.md` 第 1 頁，LIGHT 對應費率 L08。預期欄由 `HEAVY/H17` 改為 `LIGHT/L08`。
- 工單乙（`draft.md` 第 7 頁）：單件 25 公斤，超過 `CapacityRule.md` 第 1 頁的 24 公斤界線，應走 HEAVY；依 `project/specs/spec.md` 第 1 頁，HEAVY 對應費率 H17。預期欄由 `LIGHT/L08` 改為 `HEAVY/H17`。