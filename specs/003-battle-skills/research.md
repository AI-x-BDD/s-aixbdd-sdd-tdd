# 技術研究與決策紀錄 (Research): 1A2B 對戰技能 (Battle Skills)

**Feature Branch**: `003-battle-skills`  
**Date**: 2026-12-11  
**Spec**: [spec.md](./spec.md)

## 1. 系統架構與技術堆疊

- **Decision**: 沿用現有專案。前端採用 **React 19** 與 **Vite**；後端採用 **Python 3.11 以上**與 **FastAPI**，以 **Uvicorn** 執行，維持 `api → services → domain`、`services → persistence` 的三層結構；資料存放在 **MySQL 8.4**，以 **SQLAlchemy** 與 **PyMySQL** 存取，本機以 **Docker Compose** 啟動。本次不安裝任何新套件。
- **Rationale**:
  - spec 的 Assumptions 把「現有的線上對戰」與「現有的暫停動效操作」列為依賴，技能必須建立在同一套對戰流程上。
  - 技能規則（FR-001～FR-010）都是回合規則，現有 `domain/room.py` 的 `Room` 已集中所有對戰規則；動畫（FR-011、FR-012、FR-014）用瀏覽器內建能力就能完成（見 §5）。
- **Alternatives considered**:
  - **把對戰邏輯移到前端**：對手的答案必須送到瀏覽器才能計分，會讓對手有機會看到答案，違反 FR-008。

---

## 2. 技能與回合規則的執行

- **Decision**: 在 `domain/room.py` 的 `Room` 新增 `use_triple_guess(player_id)` 與 `change_secret(player_id, secret)`，由 `POST /api/rooms/{room_id}/skills/triple-guess` 與 `POST /api/rooms/{room_id}/skills/change-secret` 呼叫；猜測沿用 `POST /api/rooms/{room_id}/guesses`。規則如下：
  - 兩個技能都先檢查是否輪到該玩家、這一回合是否已用過技能、該技能本局是否已用過；`change_secret` 再檢查新答案的格式與是否和目前答案相同，全部通過才記錄使用。
  - 連猜期間 `turn_player_id` 不變，剩餘次數為 `3 − 使用後已送出的猜測數`；猜到 4A 時沿用現有的結束流程。
  - 換人集中到 `_pass_turn()`：下一位玩家有待執行的停牌時，把停牌標為已執行並再換下一位，重複到沒有待執行的停牌為止。
  - 現有的 `Room.set_secret` 改為只在等待對手與準備中可用，對戰中與結束後拒絕。
  - 每個操作沿用 `RoomStore.transaction()` 的 `SELECT ... FOR UPDATE` 鎖住房間後才判斷。
- **Rationale**:
  - 現有的 `Room.set_secret` 沒有檢查房間狀態，對戰中呼叫 `PUT /api/rooms/{room_id}/secret` 就能不用技能改答案，違反 FR-005、FR-009、FR-010，因此必須一起限制。
  - 以「目前猜測數 − 使用時的猜測數」判斷同一回合是否用過技能：差為 0，或技能是連猜三次且差小於 3，就是用過。回合在猜測後才會換人，連猜三次的回合在三次猜測後才換人，所以不需要另外記錄回合編號；連猜三次猜了 1 次後再嘗試更改答案，也會依 FR-010 拒絕。
  - 雙方接連使用連猜三次時，`_pass_turn()` 依序執行 A、B 的停牌後輪到 A，符合 FR-003 的「各跳過一個回合」；每個停牌只執行一次，迴圈最多跑 2 次，不會卡住。
  - 連按兩次確認、或猜測與技能同時送達時，房間列鎖讓請求依序判斷，後到的請求依 FR-009、FR-010 拒絕。
  - 受影響的必須規則：FR-001～FR-010、FR-013；比對的其他操作：一般猜測（既有操作）、設定答案（既有操作）、離開房間（既有操作）、斷線判定（既有操作）、輪詢與聊天（既有操作）、更改答案、連猜三次、停牌。離開與斷線會直接結束遊戲，不經過 `_pass_turn()`；輪詢與聊天不改變回合。
- **Alternatives considered**:
  - **用一個端點一次送出三個猜測**：玩家無法在每次猜測後看到結果再決定下一次，違反 FR-001。
  - **停牌時由前端自動送出「跳過」**：被停牌的玩家斷線時對局會卡住，違反 FR-003「不需任何人操作」。
  - **由前端判斷能否使用技能**：玩家可以直接呼叫後端繞過限制，違反 FR-009、FR-010。

---

## 3. 技能紀錄的儲存

- **Decision**: 以 **SQLAlchemy** 在 **MySQL 8.4** 新增一張獨立資料表 `skill_uses`，欄位為 `id`、`room_id`、`player_id`、`skill`（`triple_guess` 或 `change_secret`）、`guess_count`（使用時本局已有的猜測數）、`stun_pending`（停牌是否待執行）；以 `UNIQUE (room_id, player_id, skill)` 保證每位玩家每局每個技能最多一筆。由現有的 `Base.metadata.create_all()` 建表，不修改任何現有資料表。更改後的答案直接更新現有的 `room_members.secret`，`skill_uses` 不存答案。
- **Rationale**:
  - SQLAlchemy 官方文件說明 `create_all()` 會略過已存在的資料表、不會補欄位（https://docs.sqlalchemy.org/en/21/core/metadata.html ）；新增獨立資料表就能讓現有資料庫直接升級，和現有 `room_departures` 的做法相同。
  - `guess_count` 同時提供三項資訊：「更改了答案」標示在猜測紀錄中的位置（FR-007）、連猜三次的剩餘次數（FR-001）、同一回合是否用過技能（FR-010）。
  - 現有的 `guesses` 資料列保存當時算好的幾 A 幾 B，改答案後不會重算，符合 FR-007「保留所有舊的猜測紀錄與結果」。
  - 遊戲結束時公開的答案取自 `room_members.secret`，正好是最後的答案，符合 FR-008；`skill_uses` 沒有答案，回傳給對手也不會洩漏。
  - 受影響的必須規則：FR-001、FR-003、FR-007～FR-010；比對的其他操作：一般猜測（既有操作）、遊戲結束公開答案（既有操作）、使用技能。
- **Alternatives considered**:
  - **Alembic 遷移後在 `rooms`、`room_members` 加欄位**：要多裝一個套件並改變現有的啟動流程；新增獨立資料表就能滿足 FR-009，不需要改動現有資料表。
  - **在 `rooms` 加一個 JSON 欄位**：`create_all()` 不會替現有資料表加欄位，現有資料庫會在讀取房間時失敗。
  - **只放在程式記憶體**：現有服務每次操作都從資料庫重建 `Room`，技能狀態會在下一個請求消失，違反 FR-009。

---

## 4. 雙方畫面同步與動畫觸發

- **Decision**: 沿用前端每 500 毫秒輪詢 `GET /api/players/me/room`。房間回應的 `game` 新增 `skill_uses`（依 `id` 排序，含使用者、技能與 `guess_count`，不含答案）、每位玩家可用的技能、停牌提示與連猜剩餘次數。前端以 `useRef` 記住已播放的最大 `skill_uses.id` 與最大猜測序號，只播放更大的項目；猜測序號落在某次連猜三次的 `guess_count + 1` 到 `guess_count + 3` 時播放猜測短動畫。頁面進入房間時就開始記錄，使用者自己的操作也走同一條路徑。
- **Rationale**:
  - NFR-001 與 SC-003 要求 1 秒內開始；輪詢最多等 500 毫秒，加上一次本機請求預估 `< 100 毫秒`，合計約 `600 毫秒`。
  - 斷線時輪詢失敗，已播放的編號不會前進；重新連上後第一次成功的輪詢就會帶回漏掉的項目並補播一次，符合 FR-011。
  - 輪詢回應可能晚於操作回應抵達並帶著舊資料；只播放更大的編號，舊回應不會造成重播，符合 FR-011「各播放一次」。
  - 連猜三次的最後一次猜中時房間會變成已結束，同步資料仍在 `game` 內，雙方仍能看到 FR-014 的短動畫。
  - 受影響的必須規則：FR-007～FR-009、FR-011、FR-014、NFR-001、SC-003、SC-004；比對的其他操作：輪詢（既有操作）、斷線後重連（既有操作）、遊戲結束（既有操作）、使用技能、連猜三次的猜測。
- **Alternatives considered**:
  - **Socket.IO**：能縮短延遲，但現有輪詢已符合 NFR-001 的 1 秒；改用它要新增前後端套件、改寫同步，並重做現有的斷線判定。
  - **後端記錄每位玩家是否看過動畫**：要多一張表與一個回報端點；前端記住編號就能滿足 FR-011，因為重新整理頁面後現有系統本來就不保留玩家身分。

---

## 5. 技能動畫與操作介面

- **Decision**: 在 **React 19** 新增 `SkillEffects` 元件，放在 `Room` 內、不隨房間狀態卸載；以 CSS `@keyframes` 只改變 `transform` 與 `opacity`，做出「連猜三次」「更改答案」兩種不同的速度線與光刃動畫，以及猜測短動畫。具體做法：
  - 特效層使用 `position: fixed` 與 `pointer-events: none`，每個事件各用一個以編號為 `key` 的元素，同時出現的事件同時播放，不排隊。
  - 技能動畫最長 1.5 秒、猜測短動畫最長 0.6 秒；由 `setTimeout` 在時間到時移除元素。
  - 玩家按了「暫停動效」，或作業系統設定減少動態時，技能改為顯示 1.5 秒的 `role="status"` 靜態文字，猜測短動畫不顯示。
  - 「連猜三次」的確認提示使用原生 `<dialog>`，確認後才呼叫 §2 的端點。
- **Rationale**:
  - 1.5 秒與 0.6 秒都低於 NFR-002 的 2 秒；MDN 說明 `pointer-events: none` 會讓點擊穿過元素（https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/pointer-events ），所以播放時不擋輸入，符合 NFR-002。
  - 快速連猜時若排隊播放，後面的動畫會等前面 1.5 秒才開始，違反 NFR-001；同時播放就不會。
  - MDN 說明動畫被中斷時只會觸發 `animationcancel`（https://developer.mozilla.org/en-US/docs/Web/API/Element/animationcancel_event ），減少動態時也沒有動畫可結束，因此改用計時器移除元素。
  - 經 `clarify` 採用推薦選項：玩家的作業系統設定了減少動態時，比照 FR-012 的「已暫停動效」，不播放動畫、改顯示靜態提示。現有畫面在該設定下也會停掉所有動畫並隱藏「暫停動效」按鈕。
  - 確認提示只在玩家自己的畫面、呼叫後端之前出現，取消時後端沒有任何紀錄，符合 FR-013。
  - 受影響的必須規則：FR-011～FR-014、NFR-001、NFR-002；比對的其他操作：送出猜測（既有操作）、暫停動效（既有操作）、遊戲結束（既有操作）、聊天（既有操作）、連續使用技能。
- **Alternatives considered**:
  - **Motion**：官方文件標示完整元件無法低於約 43 KB、延遲載入版也要約 5 KB（https://motion.dev/docs/react-reduce-bundle-size ）；本次只需要進場與退場的單向動畫，CSS 就能達到 NFR-002。
  - **Canvas 粒子動畫**：要自行撰寫繪圖迴圈，且畫布內容無法直接提供 FR-011 要求的使用者暱稱與技能名稱文字給螢幕報讀軟體。
  - **等 `animationend` 事件再移除**：減少動態或動畫中斷時事件不會觸發，特效會留在畫面上，違反 NFR-002。

---

## 6. 測試方式

- **Decision**: 沿用現有測試工具。後端以 **pytest** 與 **httpx** 對真的 Uvicorn 與 **MySQL 8.4** 測試技能規則；前端以 **Playwright** 用兩個瀏覽器頁面測試雙方畫面，並以 **oxlint** 檢查程式碼。新的技能測試檔同時加入現有的 `motion` 專案，預設的 `chromium` 專案（減少動態）驗證靜態提示，`motion` 專案驗證動畫。斷線沿用現有聊天測試的 `context.setOffline()` 模擬。
- **Rationale**:
  - FR-001～FR-010 的回合規則可以直接從 API 回應觀察；FR-011～FR-014 與 NFR-001、NFR-002 必須在兩個真的瀏覽器畫面上觀察。
  - 現有 `playwright.config.js` 已有減少動態與動畫全開兩個專案，正好對應 FR-012 與 FR-011 的兩種行為。
  - 現有 `frontend/e2e/chat.spec.js` 已用 `context.setOffline()` 驗證斷線後重新連上且頁面不重新載入，同樣的做法可以驗證 FR-011 的補播。
- **Alternatives considered**:
  - **以 `page.route()` 中斷 `/api` 請求**：只攔截指定的請求，不會像 `context.setOffline()` 一樣讓整個頁面離線，和 FR-011 的斷線情境差距較大。
  - **只用後端測試**：無法觀察雙方畫面的動畫與靜態提示，FR-011、FR-012、FR-014 沒有驗證。
