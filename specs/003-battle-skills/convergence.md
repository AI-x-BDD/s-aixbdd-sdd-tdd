# 收斂評估：1A2B 對戰技能 (Battle Skills)

- **spec 目錄**：`specs/003-battle-skills/`
- **程式目錄**：`backend/`、`frontend/`
- **輪次**：2

## 第 1 輪

- **日期**：2026-12-12
- **評估狀態**：程式與文件都是 commit `72b8489`，工作目錄沒有未 commit 的變更
- **結果**：有缺口（附加任務 1、上游缺口 5、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 14 | FR-001～FR-014 |
| 非功能需求 | 2 | NFR-001～NFR-002 |
| 成功標準 | 4 | SC-001～SC-004；排除 SC-005（首次使用者的試玩成效，需要真人量測，程式無法對照；由 T212 追蹤，T212 尚未執行） |
| User Story 情境 | 34 | US1 19、US2 15 |
| Edge Case | 10 | `spec.md` Edge Cases 的 10 項 |
| 系統介面 | 10 | `plan.md` 系統介面盤點 F1～F4、B1～B4、D1～D2 |
| 技術決定 | 6 | `research.md` §1～§6 |
| 憲法規則 | 0 | `.agents/constitution/shared.md` 與 `.agents/constitution/skills/implement/code.md` 都不存在 |
| 任務 | 213 | T001～T213，T212 以外都已勾選；勾選不算證據，每個任務都對照程式重新確認；T212 是真人試玩量測，沒有對應的程式 |
| 待確認 | 5 | `tasks.md` Notes 待確認 1～5，都只有 `tasks.md` 的暫行做法，還沒有上游決定 |

程式範圍（依 `plan.md` Source Code 與任務引用的路徑）：

- 前端：`frontend/src/App.jsx`、`frontend/src/App.css`、`frontend/src/SkillEffects.jsx`、`frontend/src/SkillEffects.css`、`frontend/src/skills.js`（搜尋關鍵字 `TRIPLE_GUESSES` 找到，不在 `plan.md` Source Code）、`frontend/playwright.config.js`
- 後端：`backend/src/pvp1a2b_backend/api/routes.py`、`backend/src/pvp1a2b_backend/api/presenters.py`、`backend/src/pvp1a2b_backend/services/room_service.py`、`backend/src/pvp1a2b_backend/domain/room.py`
- 資料庫：`backend/src/pvp1a2b_backend/persistence/tables.py`、`backend/src/pvp1a2b_backend/persistence/room_store.py`
- 測試：`backend/tests/test_skills.py`、`backend/tests/conftest.py`、`frontend/e2e/skills.spec.js`、`frontend/e2e/input-rules.spec.js`
- 入口點：`routes.py` 的 `/players`、`/matches`、`/rooms/{room_id}`、`leave`、`ready`、`start`、`messages` 與 `tables.py` 的 `messages`、`room_departures` 不在本次合約與資料模型中，屬於 `spec.md` Assumptions「現有的線上對戰」沿用的既有功能，不列為缺口

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|
| G1 | 矛盾 | MEDIUM | `tasks.md` 待確認 2；B1；FR-009 | `contracts/openapi.yaml:158` 規定依序檢查，同一回合重送時第 2 項先回 409「一回合只能用一個技能」；`contracts/openapi.yaml:160` 卻寫「第二次因本局已用過而回 409」；`backend/src/pvp1a2b_backend/domain/room.py:208-210`、`:225-232` 依檢查順序，重送時回「一回合只能用一個技能」 | 程式照 `openapi.yaml:158` 的檢查順序。由 `api-plan` 修正 `:160` 的敘述，讓兩處一致 | 上游缺口：`api-plan` |
| G2 | 矛盾 | MEDIUM | `tasks.md` 待確認 5；F4；FR-012 | `ui/plan.md:84` 的 A7 寫暫停動效後「技能動畫與猜測短動畫改為靜態提示」；`research.md:75` 寫「技能改為顯示 1.5 秒的 `role="status"` 靜態文字，猜測短動畫不顯示」；`frontend/src/SkillEffects.jsx:35`、`:50` 在暫停時不播放猜測短動畫，也不顯示靜態提示 | 程式照 `research.md` §5。由 `ui-plan` 修正 A7，寫明猜測短動畫在暫停時不顯示 | 上游缺口：`ui-plan` |
| G3 | 部分 | MEDIUM | `tasks.md` 待確認 4；F3；B3；FR-003 | `ui/plan.md:102` 要求顯示「阿哲 停牌，本回合已跳過」；`contracts/openapi.yaml:350-352` 只有 `stun_pending`，沒有「剛跳過」的欄位；`frontend/src/App.jsx:215-233` 以 `stun_pending` 變成 false 推算，提示只保留到下一次猜測，玩家斷線期間錯過的跳過不會顯示 | 由 `api-plan` 決定是否在房間狀態提供「剛跳過」的資訊；決定後再附加修改 `App.jsx` 的任務 | 上游缺口：`api-plan` |
| G4 | 部分 | MEDIUM | F2；`ui/plan.md` §5「更改答案重複數字」；FR-006 | `ui/plan.md:113` 規定新答案被拒絕後「『更改答案』按鈕仍可按」，`ui/plan.md:96` 的「更改答案中」也只停用「連猜三次」；`frontend/src/App.jsx:326` 在新答案欄展開時以 `changingSecret` 停用「更改答案」按鈕。新答案欄仍展開（`App.jsx:332-340`），玩家可以重填，功能可以完成 | 新答案欄展開時，「更改答案」按鈕保持可按；「連猜三次」照常停用 | 附加任務 |
| G5 | 矛盾 | LOW | `tasks.md` 待確認 1；F1；FR-013 | `ui/plan.md:94` 的確認提示文字是「下一回合你會停牌。確認後才會使用。」；雛形 `ui/index.html:240` 是「確認後可以連續猜三次，每次都會立即看到幾 A 幾 B。你的下一個回合會停牌，系統會自動跳過。」；`frontend/src/App.jsx:195` 照 `ui/plan.md` | 程式照 `ui/plan.md`。由 `ui-plan` 把雛形的確認提示文字改成和 `ui/plan.md` 一致 | 上游缺口：`ui-plan` |
| G6 | 部分 | LOW | `tasks.md` 待確認 3；B4；FR-005 | `contracts/openapi.yaml:70` 規定對戰中與結束後回 409，`:414-419` 的 `NotAllowedNow` 沒有提示文字；`backend/src/pvp1a2b_backend/domain/room.py:172-175` 自訂「遊戲已經開始，不能再設定答案」「遊戲已經結束」，沒有上游依據可以核對 | 由 `api-plan` 寫出 `setSecret` 被拒絕時的 `detail`；和程式不同時，再附加修改 `room.py` 的任務 | 上游缺口：`api-plan` |

### 下一步

1. 依 G1、G3、G6 執行 `api-plan`，依 G2、G5 執行 `ui-plan`。
2. 執行 `tasks` 附加模式，把 G4 附加為新的 Convergence Phase。
3. 執行 `implement`，只跑新的 Phase。
4. 上游處理與新的 Phase 都完成後，再執行一次 `converge`。

## 第 2 輪

- **日期**：2026-12-12
- **評估狀態**：程式與文件都是 commit `18cc295`，工作目錄沒有未 commit 的變更
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 14 | FR-001～FR-014 |
| 非功能需求 | 2 | NFR-001～NFR-002 |
| 成功標準 | 4 | SC-001～SC-004；排除 SC-005（首次使用者的試玩成效，需要真人量測，程式無法對照；由 T212 追蹤，T212 尚未執行） |
| User Story 情境 | 34 | US1 19、US2 15 |
| Edge Case | 10 | `spec.md` Edge Cases 的 10 項 |
| 系統介面 | 10 | 和第 1 輪相同 |
| 技術決定 | 6 | `research.md` §1～§6，第 1 輪後沒有變更 |
| 憲法規則 | 0 | `.agents/constitution/shared.md` 與 `.agents/constitution/skills/implement/code.md` 都不存在 |
| 任務 | 214 | T001～T214，T212 以外都已勾選；新增 Phase 6 的 T214；勾選不算證據，每個任務都對照程式重新確認；T212 是真人試玩量測，沒有對應的程式 |
| 待確認 | 5 | `tasks.md` Notes 待確認 1～5 的上游決定都已寫入 `contracts/openapi.yaml`、`ui/plan.md` 與 `ui/index.html`，內容和暫行做法一致 |
| 前一輪缺口 | 6 | G1～G6 重新確認後都已沒有缺口 |

程式範圍：和第 1 輪相同。第 1 輪後只有 `frontend/src/App.jsx` 改了 1 行（T214）。

前一輪缺口的重新確認：

- G1：`contracts/openapi.yaml:161` 已改為同一回合重送時「在第 2 項檢查回 409『一回合只能用一個技能』」，和 `:159` 的檢查順序及 `backend/src/pvp1a2b_backend/domain/room.py:208-210`、`:225-232` 一致。
- G2：`ui/plan.md:84` 的 A7 已改為暫停動效時技能改顯示靜態提示、猜測短動畫不顯示，和 `research.md:75` 及 `frontend/src/SkillEffects.jsx:35`、`:50` 一致。
- G3：`contracts/openapi.yaml:355` 寫明合約不另提供「剛跳過」的欄位，並定義停牌已執行的判斷與顯示期間；`ui/plan.md:102` 寫明提示顯示到下一筆猜測、斷線期間錯過的不補顯示；`frontend/src/App.jsx:216-233` 依同一個判斷顯示，三者一致。
- G4：`frontend/src/App.jsx:326` 的「更改答案」停用條件已不含新答案欄展開，符合 `ui/plan.md:113` 的「『更改答案』按鈕仍可按」；`App.jsx:320` 的「連猜三次」照常停用，符合 `ui/plan.md:96`。
- G5：`ui/index.html:240` 的確認提示文字已改為「下一回合你會停牌。確認後才會使用。」，和 `ui/plan.md:94` 及 `frontend/src/App.jsx:195` 一致。
- G6：`contracts/openapi.yaml:71` 已寫出 `setSecret` 被拒絕時的 `detail`，和 `backend/src/pvp1a2b_backend/domain/room.py:173`、`:175` 逐字相同。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

1. 本輪已收斂，不需要再執行 `converge`。
2. 本輪沒有「附加任務」，不執行 `tasks` 附加模式。
