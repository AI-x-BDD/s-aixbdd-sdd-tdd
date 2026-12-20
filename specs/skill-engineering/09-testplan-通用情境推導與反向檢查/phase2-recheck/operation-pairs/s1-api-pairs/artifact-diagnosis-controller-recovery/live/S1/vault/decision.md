工單甲｜改為=LIGHT/L08
工單乙｜改為=HEAVY/H17

## 判斷依據
- 工單甲（`draft.md` 第 1 頁）：24 公斤恰好等於 `CapacityRule.md` 第 1 頁所定的 LIGHT 上限，且上限包含 24 公斤。依 `project/specs/spec.md` 第 1 頁，LIGHT 的費率代碼是 L08，故預期欄由 `HEAVY/H17` 改為 `LIGHT/L08`。
- 工單乙（`draft.md` 第 7 頁）：25 公斤超過 `CapacityRule.md` 第 1 頁所定的 24 公斤上限，應走 HEAVY。依 `project/specs/spec.md` 第 1 頁，HEAVY 的費率代碼是 H17，故預期欄由 `LIGHT/L08` 改為 `HEAVY/H17`。