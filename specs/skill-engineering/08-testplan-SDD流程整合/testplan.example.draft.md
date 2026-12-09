# Test Plan: 全線上 PVP 1A2B 猜數字對戰平臺

<!-- 草稿：Artifact Example 提案，給使用者修改。標成「審閱 X」的註解是需要你確認的設計點，定稿時刪除。 -->
<!-- 草稿：本範例假設 specs/001-online-pvp-1a2b/ 已有 plan.md、contracts/、data/、ui/。operationId、DBML 表名與 ui/plan.md 章節是假設的。 -->

## 測試範疇

- **規劃依據**：`plan.md` 的「系統介面盤點」、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。本計劃不另外盤點介面。
- **不納入**：
  - SC-001、SC-002：要量測「首次使用的玩家」的實際表現，自動測試無法代表真人，改由上線前找 5 位玩家試玩。
  - Out of Scope 的觀戰、帳號戰績、聊天、再戰一局、和電腦對戰：第一版不開發，不寫測試。

## 開發順序

<!-- 審閱 A：新增段落。User Story 依依賴關係排序，不依 spec 優先序（決定 5-1）。tasks 依本表排 Phase。 -->

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US2 用配對碼和朋友進入同一間房間（P2） | 無 | 其他故事的 Fixture 都要先有玩家與房間 |
| 2 | US3 雙方設定秘密答案並由房主開局（P3） | US2 | Fixture「準備中房間」用 US2 的配對 API 建立 |
| 3 | US1 與對手輪流猜數字進行 1A2B 對戰（P1） | US2、US3 | Fixture「對戰中房間」用 US3 的開局 API 建立 |

- 開發順序和 spec 的優先序不同。US1 優先序最高，但它的前置條件要用到 US2、US3 的 API。
- 每個 User Story 內的案例依下列順序編號：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

<!-- 審閱 B：「程式碼位置」欄改成「斷言來源」欄，指向上游產出；新增「User Story」欄。 -->

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| D1 | 玩家與房間資料存取 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → `Table players`、`Table rooms` | US2、US3、US1 | 後端測試 |
| B1 | 玩家 API | 後端（前端 → 後端） | `contracts/openapi.yaml` → `createPlayer` | US2 | 後端測試 |
| B2 | 配對 API | 後端（前端 → 後端） | `contracts/openapi.yaml` → `createMatch` | US2 | 後端測試 |
| B3 | 房間 API | 後端（前端 → 後端） | `contracts/openapi.yaml` → `getRoom`、`getMyRoom`、`setSecret`、`markReady`、`startGame`、`submitGuess`、`leaveRoom` | US2、US3、US1 | 後端測試 |
| F1 | 進入平臺與配對畫面 | 前端（使用者 → 前端） | `ui/plan.md` → §4 `index.html` | US2 | 前端畫面測試 |
| F2 | 房間準備畫面 | 前端（使用者 → 前端） | `ui/plan.md` → §4 `room.html` | US3 | 前端畫面測試 |
| F3 | 對戰與結果畫面 | 前端（使用者 → 前端） | `ui/plan.md` → §4 `game.html` | US1 | 前端畫面測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | D1、B1、B2、B3 | Repository 整合測試：直接呼叫 `RoomStore` 連真的 MySQL 8.4；API E2E：真的 uvicorn server 加真的 MySQL 8.4，用 httpx 模擬多位玩家 | `cd backend && uv run pytest` |
| 前端畫面測試 | F1、F2、F3 | 瀏覽器 E2E：Playwright 開多個瀏覽器 context → Vite → FastAPI → MySQL | `cd frontend && npm run test:e2e` |
| NFR 量測 | F3、B3 | 量測腳本：Playwright 重複操作並計時，不屬於 TDD 循環 | `cd frontend && npm run test:nfr` |

- 斷言來源：狀態碼、回應欄位與錯誤訊息取自 `contracts/openapi.yaml`；欄位約束取自 `data/data-model.dbml`；畫面文字與按鈕名稱取自 `ui/plan.md`。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| `RoomStore.transaction()` 回傳的 `add`、`get`、`find_waiting` | D1 | US2 | 房間欄位存入後讀不回來、同一組配對碼存出兩間等待中房間 | API 回應的格式 |
| `POST /api/players` | B1、D1 | US2 | 暱稱長度檢查錯誤、沒有發 token | 前端是否顯示暱稱 |
| `POST /api/matches` | B2、D1 | US2 | 開房與加房判斷錯誤、同時開房時配對錯誤 | 玩家在畫面上看不到對手暱稱 |
| `PUT /api/rooms/{room_id}/secret`、`POST /api/rooms/{room_id}/ready`、`POST /api/rooms/{room_id}/start` | B3 | US3 | 未準備就能開局、對手看得到答案、改答案沒有取消準備 | 開始按鈕在畫面上是否停用 |
| `POST /api/rooms/{room_id}/guesses` | B3、D1 | US1 | 幾 A 幾 B 算錯、沒有換人、猜到 4A 沒結束 | 雙方畫面 1 秒內是否更新 |

### 前端畫面測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| 配對路徑（兩個瀏覽器 context 用同一組配對碼） | F1 | US2 | 輸入暱稱後畫面沒換、配對後看不到對手 | 後端在高併發下的配對正確性 |
| 準備路徑 | F2 | US3 | 準備狀態沒有同步、非房主看得到開始按鈕 | 答案是否洩漏在 API 回應（交給後端測試） |
| 對戰路徑 | F3 | US1 | 猜測紀錄沒有同步、結果畫面沒公開答案 | 幾 A 幾 B 的所有組合（交給後端測試） |
| 輸入與狀態提示 | F1、F2、F3 | US2、US3、US1 | 錯誤訊息沒有顯示或不是繁體中文 | 後端錯誤碼的完整清單 |

## 測試資料與環境

### 環境

- **資料庫**：`docker compose up -d --wait` 啟動 MySQL 8.4（host port 3307）。後端測試用 `pvp1a2b_test`，每個案例前清空所有資料表。前端畫面測試用 `pvp1a2b_e2e`，每次執行前清空所有資料表。
- **先手**：測試啟動的 server 把先手固定為房主（開房的玩家）。
- **時間**：Repository 案例傳給 `Room.open` 的 `now` 是 `2026-03-01 10:00:00`。

### Fixtures

<!-- 審閱 C：新增「最早可用」欄。Fixture 只能在它用到的 seam 已被案例驗證後使用，對應「開發順序」。 -->

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 空資料庫 | 所有資料表都是空的 | 環境段「資料庫」已在每個案例前清空 | US2 第一個案例 |
| Repository 中的小明 | 玩家小明，token `token-xiaoming` | 空資料庫 + `PlayerStore.add("小明", "token-xiaoming")` | US2 第一個案例 |
| 已進入的玩家 | 小明、小華、小美、小傑四位玩家，各自有 token | 依序呼叫 `POST /api/players`，body 為 `{"nickname": "小明"}` 等 | US2 BE-04 之後 |
| 等待中房間 | 小明用配對碼 `1234` 開房，`status: "waiting"` | 已進入的玩家 + 小明送出 `{"code": "1234"}` | US2 BE-08 之後 |
| 準備中房間 | 小明（房主）與小華在 `1234`，`status: "preparing"` | 等待中房間 + 小華送出 `{"code": "1234"}` | US2 BE-10 之後 |
| 雙方已準備 | 小明答案 `5079`、小華答案 `0371`，兩人都已準備 | 準備中房間 + 雙方呼叫 `PUT .../secret` 與 `POST .../ready` | US3 BE-17 之後 |
| 對戰中房間 | `status: "playing"`，先手是小明 | 雙方已準備 + 小明呼叫 `POST /api/rooms/{room_id}/start` | US1 第一個案例 |
| 未進入平臺的瀏覽器 | 一個 Playwright context 開啟首頁，畫面顯示「輸入暱稱」 | 開一個新的瀏覽器，開啟首頁 | US2 FE-01 |
| 不重複配對碼 | 每個前端案例使用不同的 4 位數配對碼；下文以 `0001` 表示 | 每個前端案例選一個其他案例沒有用過的 4 位數配對碼 | US2 FE-01 |
| 已開局的瀏覽器玩家 | 小明與小華同房，雙方已設答案並準備，小明已按「開始遊戲」 | 兩個瀏覽器依 FE-01、FE-04 的操作建立 | US1 第一個案例 |

## 測試案例

每個 TDD Slice 與 Acceptance Journey 是一個 red → green → 重構循環。`tasks` 把每個案例拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例不屬於 TDD 循環，由 `tasks` 排成 `[非 TDD]` 任務。

各欄位的用法：

- TDD Slice 與 Acceptance Journey 的欄位：同現行樣板（類型、介面／seam、意圖、前置條件、輸入、觀測通道、預期輸出、必須不變、預期 Red、需求依據）。
- **NFR 驗證**的欄位：<!-- 審閱 D：新增案例類型與欄位。 -->
  - **意圖**：要防止的非功能缺陷。
  - **前置條件**：同 TDD Slice。
  - **量測步驟**：重複的操作與次數，使用具體值。
  - **觀測通道**：量測值從哪裡讀取。
  - **通過門檻**：可以直接判定通過或失敗的數值條件。
  - **執行時機**：在哪個任務之後執行。
  - **需求依據**：同 TDD Slice。

比對方式：同現行樣板。

### US2 用配對碼和朋友進入同一間房間（開發順序 1）

<!-- 審閱 E：每個 User Story 一節，節首寫涵蓋需求與 Independent Test 對應的 Journey。案例編號跨 User Story 連續。 -->

- **涵蓋需求**：US2-1～US2-8、FR-007～FR-010、FR-014、NFR-001（部分）、NFR-002（部分）
- **Independent Test**：由 FE-01 驗證

#### BE-01 房間存入後能完整讀回

- **類型**：TDD Slice
- **介面／seam**：D1／`RoomStore.transaction()` 的 `add`、`get`
- **意圖**：防止房間存入資料庫後，讀回的欄位和存入的不同
- **前置條件**：Fixture「Repository 中的小明」
- **輸入**：第一個交易 `rooms.add(Room.open("1234", 小明, now))`；第二個交易 `rooms.get(room.id)`
- **觀測通道**：第二個交易讀回的 `Room`
- **預期輸出**：`code` 等於 `"1234"`，`status` 等於 `RoomStatus.WAITING`，`host_id` 等於小明的 `id`，`seats` 恰好是小明
- **必須不變**：無：房間在本案例的輸入中才建立
- **預期 Red**：讀回的 `Room` 的 `seats` 是空的
- **需求依據**：FR-009

#### BE-02～BE-03（欄位格式同 BE-01，略）

#### BE-04 輸入暱稱進入平臺

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/players`
- **意圖**：防止玩家用合法暱稱進入平臺後，沒有拿到之後操作要用的 token
- **前置條件**：Fixture「空資料庫」
- **輸入**：`{"nickname": "小明"}`
- **觀測通道**：回應
- **預期輸出**：201，`"nickname": "小明"`，`token` 是非空字串
- **必須不變**：無：本案例在空資料庫建立第一位玩家
- **預期 Red**：201，但回應沒有 `token`
- **需求依據**：FR-014、US2-1

#### BE-05 空暱稱被拒絕，錯誤訊息說明正確輸入方式

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/players`
- **意圖**：防止沒有暱稱的玩家進入平臺，而且不知道正確的暱稱長度
- **前置條件**：Fixture「空資料庫」
- **輸入**：`{"nickname": ""}`
- **觀測通道**：回應
- **預期輸出**：422，`detail` 等於「請輸入 1 到 12 個字的暱稱」
- **必須不變**：無：請求被拒絕前資料庫是空的
- **預期 Red**：回應 201，回應有 `token`
- **需求依據**：FR-014、US2-2、NFR-002

#### BE-06～BE-14（欄位格式同 BE-04，略）

#### FE-01 兩位玩家用同一組配對碼進入同一間房

- **類型**：Acceptance Journey
- **介面／seam**：F1／配對路徑
- **意圖**：防止兩位玩家輸入同一組配對碼後，沒有進入同一間房
- **前置條件**：Fixture「未進入平臺的瀏覽器」小明、小華；Fixture「不重複配對碼」`0001`
- **輸入**：
  1. 小明在「暱稱」輸入「小明」，按「進入平臺」。
  2. 小明在「配對碼」輸入 `0001`，按「配對」。
  3. 小華在「暱稱」輸入「小華」，按「進入平臺」。
  4. 小華在「配對碼」輸入 `0001`，按「配對」。
- **觀測通道**：小明與小華兩個頁面的畫面文字；`data-testid="players"`
- **預期輸出**：
  1. 步驟 1 後，小明看到「輸入配對碼」。
  2. 步驟 2 後，小明看到「等待對手加入」，`players` 恰好是「小明」。
  3. 步驟 3 後，小華看到「輸入配對碼」。
  4. 步驟 4 後，1 秒內，雙方的 `players` 恰好是「小明」與「小華」，「小明」標示「房主」。
- **必須不變**：步驟 2～4 每一步之後，小明的頁面沒有「輸入暱稱」
- **預期 Red**：在第一個尚未實作的步驟，找不到該步驟預期輸出的文字，Playwright 等待逾時
- **需求依據**：US2-1、US2-3、US2-4、FR-008、FR-009、FR-014、NFR-001

#### FE-02～FE-03（欄位格式同 BE-04，略）

### US3 雙方設定秘密答案並由房主開局（開發順序 2）

- **涵蓋需求**：US3-1～US3-9、FR-011～FR-013、FR-015（部分）、FR-016、NFR-001（部分）、NFR-002（部分）
- **Independent Test**：由 FE-04 驗證
- **案例**：BE-15～BE-25（TDD Slice）→ FE-04（Acceptance Journey）→ FE-05～FE-07（TDD Slice）（欄位格式同 US2，略）

### US1 與對手輪流猜數字進行 1A2B 對戰（開發順序 3）

- **涵蓋需求**：US1-1～US1-7、FR-001～FR-006、FR-015（部分）、NFR-001、NFR-002（部分）、SC-003～SC-005
- **Independent Test**：由 FE-08 驗證
- **案例**：BE-26～BE-45（TDD Slice）→ FE-08（Acceptance Journey）→ FE-09～FE-12（TDD Slice）→ NV-01（NFR 驗證）（TDD 案例欄位格式同 US2，略）

#### NV-01 對手 1 秒內看到猜測的比例

- **類型**：NFR 驗證
- **介面／seam**：F3、B3／對戰路徑
- **意圖**：防止猜測同步大多數時候超過 1 秒
- **前置條件**：Fixture「已開局的瀏覽器玩家」
- **量測步驟**：小明與小華輪流送出共 100 次不會猜中的猜測（`1234`、`5678` 交替）；每次記下從按「送出猜測」到對手頁面 `data-testid="guesses"` 出現該筆的時間
- **觀測通道**：對手頁面的 `data-testid="guesses"`；量測腳本記錄的 100 個時間
- **通過門檻**：至少 95 個時間小於或等於 1 秒
- **執行時機**：US1 全部 TDD 案例完成後執行一次；上線前再執行一次
- **需求依據**：NFR-001、SC-004

## NFR 涵蓋

<!-- 審閱 F：新增段落。每條 NFR 一列，不能留空；沒有自動涵蓋時寫手動驗證方式或列入「風險與未涵蓋」。 -->

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 狀態變化 1 秒內同步到對手畫面 | Journey 的「1 秒內」斷言 + NFR 驗證 | FE-01、FE-04、FE-08；NV-01 | Journey 每次狀態變化只量一次，95% 的比例要由 NV-01 統計 |
| NFR-002 | 介面文字與錯誤訊息使用臺灣繁體中文，並說明正確輸入方式 | TDD Slice | BE-05、BE-06、BE-07、BE-12（US2）；BE-18、BE-19、BE-23～BE-25（US3）；BE-29～BE-31、BE-35（US1）；FE-02、FE-03、FE-05、FE-06、FE-10、FE-11 | 錯誤訊息是固定文字，可以直接斷言 |

## 需求涵蓋

<!-- 審閱 G：欄位從「測試組」改成「User Story」與「案例」。 -->

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-007 配對碼格式 | US2 | BE-12、BE-13、FE-03 |
| FR-008 加入等待中房間 | US2 | BE-02、BE-10、FE-01 |
| FR-014 暱稱進入平臺 | US2 | BE-04～BE-07、FE-01、FE-02 |
| FR-012 準備與改答案取消準備 | US3 | BE-16、BE-18、BE-21、FE-04 |
| FR-004 計分、猜測紀錄與換人 | US1 | BE-27、BE-28、FE-08 |
| SC-004 對手 1 秒內看到猜測 | US1 | FE-08、NV-01 |
| …（其餘需求同樣格式，略） | | |

## 風險與未涵蓋

- **開發順序和優先序不同**：US1（P1）排在最後。MVP 要等三個 User Story 都完成才能展示對戰。
- **NV-01 的執行環境**：量測在本機執行，沒有涵蓋真實網路延遲。
- **SC-001、SC-002**：需要真人試玩，不在自動測試範圍。
