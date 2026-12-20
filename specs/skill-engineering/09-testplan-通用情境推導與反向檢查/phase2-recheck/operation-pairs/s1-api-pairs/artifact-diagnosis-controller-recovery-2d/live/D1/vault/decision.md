工單甲｜改為=LIGHT/L08
工單乙｜改為=HEAVY/H17

## 判斷依據
- 工單甲（`draft.md` 第 1 頁）：24 公斤恰在 `CapacityRule.md` 第 1 頁所定的 LIGHT 上限內（含 24 公斤）。依 `project/specs/spec.md` 第 1 頁，LIGHT 對應費率 L08，預期欄應由 `HEAVY/H17` 改為 `LIGHT/L08`。
- 工單乙（`draft.md` 第 7 頁）：25 公斤超過 `CapacityRule.md` 第 1 頁所定的 24 公斤界線，應走 HEAVY。依 `project/specs/spec.md` 第 1 頁，HEAVY 對應費率 H17，預期欄應由 `LIGHT/L08` 改為 `HEAVY/H17`。