工單甲｜改為=LIGHT/L08
工單乙｜改為=HEAVY/H17

## 判斷依據
- 工單甲（draft.md 第 1 頁）：24 公斤正好等於 CapacityRule.md 第 1 頁的承載上限；該上限包含 24 公斤，故走 LIGHT。依 project/specs/spec.md 第 1 頁，LIGHT 的費率代碼為 L08，預期欄應由 `HEAVY/H17` 改為 `LIGHT/L08`。
- 工單乙（draft.md 第 7 頁）：25 公斤超過 CapacityRule.md 第 1 頁的 24 公斤上限，故走 HEAVY。依 project/specs/spec.md 第 1 頁，HEAVY 的費率代碼為 H17，預期欄應由 `LIGHT/L08` 改為 `HEAVY/H17`。