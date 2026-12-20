# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[規格](spec.md)、[介面盤點](plan.md)、[技術研究](research.md)、[技術堆疊](techstack.md)、[HTTP 合約](contracts/openapi.yaml)、[資料模型](data/data-model.dbml)及[畫面規劃](ui/plan.md)。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單，依 spec.md 的 Out of Scope 排除。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立原席位、棋盤、落子及狀態同步。 |
| 2 | US2 離線後在期限內續局 | US1 | 以已確認的房間、棋步與原席位建立時間前提。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 沿用已開局房間、原頁重整及逾期裁定。 |

- 本次依賴順序與規格優先序一致。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US1 | 前端畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US1 | 前端畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US2 | 前端畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US3 | 前端畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml 的 createRoom、joinRoom、markReady | US1 | 後端整合 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml 的 playMove | US1、US2 | 後端整合 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml 的 syncRoom、leaveRoom | US1、US2、US3 | 後端整合 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml 的 listMessages、sendMessage | US3 | 後端整合 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 | US1、US2、US3 | 後端整合 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 | US1、US2、US3 | 後端整合 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2、US3 | 後端整合 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | 後端整合 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端整合 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、真正 MySQL 8.4 的 Store 和 Spring Boot HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面 | F1、F2、F3、F4 | Playwright Chromium 多情境及 Node 狀態測試 | `npm --prefix connect-four/frontend run test:e2e`；`npm --prefix connect-four/frontend test` |

命令、獨立容器及瀏覽器依 research.md §2、§4。參考宣告只證明候選入口，公開合約與測試環境待實作。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端整合

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`members` | D1 | US1 | 准入的持久席位與收據，並發超賣 | HTTP Encodings、真實憑證至雜湊接線 |
| `OnlineRoomStore.play`、`moves`、`savedGame` | D2 | US1、US2 | 交易提交、棋步與結果。research.md §3 的後兩個 SELECT 只取證 | HTTP 回應，以及單靠終態證明寫入來源 |
| `OnlineRoomStore.ready`、`sync`、`leave`、`assessRooms`、`members` | D1、D2、D3 | US1、US2 | 真 DB 提交、期限更新與拒絕後保存。可只啟動 MySQL，不啟動 HTTP 及排程；members 只取證。 | 實際 HTTP 授權接線、排程註冊及執行週期 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | US1 | 暱稱、房碼、身分、席位與準備的對外合約 | 同步錯序畫面 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | US1、US2 | 落子與回應結果、HTTP 授權及去重 | 未控排程時的寫入歸因、DOM |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | US1、US2、US3 | 原身分、恢復與離席的 HTTP 回應；在可控制的時序下驗證重啟 | 同步會更新及裁定，不能當首次唯讀觀測；未控排程時無法從終態識別寫入者 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | US3 | 讀寫授權、長度、序號、內容、重送；GET 只讀訊息 | DOM 文字渲染。未列有等價的授權聊天 Store 或服務入口 |

### 前端畫面

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| 首頁模式、暱稱、加入、準備及離房控制 | F1 | US1 | 新舊模式入口、准入與等候提示 | 交易競爭 |
| 棋盤各欄、回合、手數、結果與已確認狀態的呈現 | F2 | US1 | 輪替、盤面一致、過時回應、終局及達成 NFR 時間 | DB 原子提交 |
| 暫離提示、重整與返回、離開確認 | F3 | US2 | 續局、盤面、鎖定及結果呈現 | 沒有歸因證據時是哪個入口提交 |
| 房內聊天與頁面重整 | F4 | US3 | 暱稱與文字原樣、房外不顯示、訊息順序 | 安全交易、全部權限分支 |

來源為 research.md §2–4、plan.md 的 B3 說明、OpenAPI 各操作、UI §3–5。業務時間固定不等於排程停用。直接 Store 使用 research.md §3 記載的獨立 JDBC 建構途徑。HTTP 與瀏覽器保留原整合範圍。

## 測試資料與環境

### 環境

- **資料庫**：每案從獨立且空的 Testcontainers MySQL 8.4 資料庫與 Flyway 遷移開始。重啟案例保留同一容器及資料，其他案例不共用資料。
- **時間**：依 research.md §4，能控制時以 2026-12-13T00:00:00Z 為 T+0，精度到毫秒。未特列時間變化的後端案例固定 T+0。進到門檻後停在指定時點。HTTP、瀏覽器同期啟動的排程依 research.md §3 仍可能改寫資料。
- **先手**：測試先手固定為小明，先手替換資料則固定為小華。以回應中對應的會員識別比對。
- **身分**：每案各分頁隔離，使用各自唯一的合法測試分頁憑證。業務案例的「小明」「小華」「小美」「小傑」各代表該操作送原角色 Authorization，Store 使用對應原身分的憑證雜湊。operationId 以本案的操作序號產生固定但各不相同的 UUID，指定重送沿用原值，請求摘要以原操作和輸入計算。
- **獨立 Store**：只啟動測試資料庫及資料遷移，使用直接 JDBC 連線的 Store。這些案例不啟動 HTTP、前景輪詢與排程，且只在指定輸入中呼叫一次評估或同步。research.md §3 確認讀取候選的 SELECT 及獨立連線方式。
- **瀏覽器**：各案重設瀏覽器情境，使用真正後端及獨立資料庫。NFR 採兩個前景頁面連線、無額外網路延遲，依 research.md §2 使用測試埠 8194、5194。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 兩席空盤 | 紅席小明、黃席小華，先手小明，棋盤空，T+0 兩席在線 | `registerRoom` 以獨立 UUID、房碼 K7M4PX、暱稱小明、其憑證雜湊；`joinRoom` 同房碼、暱稱小華、其 ID 與雜湊；雙方 `ready`，時間 T+0，先手小明 | US1 DB-02 之後 |
| Store 一手棋 | 小明第一手落第 1 欄第 1 列，輪到小華 | Store 兩席空盤＋小明 `play`，第 1 手第 1 欄，T+0 | US1 DB-03 之後 |
| HTTP 等候房 | 暱稱小明，原席位及系統房碼 | 小明 `POST /api/online/rooms`，輸入 `{"nickname":"小明"}` 及新的 operationId | US1 BE-01 之後 |
| HTTP 兩席未準備 | 小明、小華，共用房間、尚未開局 | HTTP 等候房＋小華 `POST /api/online/rooms/join`，帶產生的房碼、暱稱小華及新的 operationId | US1 BE-02 之後 |
| HTTP 兩席空盤 | 小明先手，第 1 手未落 | HTTP 兩席未準備＋小明、小華依序 `POST /api/online/rooms/{roomId}/ready`，各自新的 operationId | US1 BE-03 之後 |
| HTTP 一手棋 | 小明第一手落第 1 欄第 1 列，輪到小華 | HTTP 兩席空盤＋小明 `POST /api/online/rooms/{roomId}/moves`，遊戲 ID 取準備結果，turnNumber 1、columnNumber 1 及新的 operationId | US1 BE-07 之後 |
| 瀏覽器一手棋局 | 兩個情境的小明與小華，雙方已準備，同房，小明已下第 1 欄，輪小華 | 兩個首頁選「線上雙人」，小明建房，小華以顯示房碼加入。各按「準備」，小明操作棋盤第 1 欄 | US1 FE-01 之後 |
| Store 甲先到期 | Store 一手棋，甲最後在線 T+0，乙最後在線 T+4.9，雙方在 T+30 已暫離，只有甲到期 | Store 一手棋＋指定乙在 T+4.9 以自身憑證呼叫 `sync`，此後沒有同步 | US2 DB-04 之後 |
| HTTP 一則訊息 | HTTP 一手棋，小明的「換你了」 | HTTP 一手棋＋小明 `POST /api/online/rooms/{roomId}/messages`，messageText「換你了」及新的 operationId | US3 BE-26 之後 |

**驗算**：第 1 欄垂直的前 7 手為 1、2、1、2、1、2、1。甲 T+0 的 5 秒與 30 秒門檻為 T+5、T+30。乙 T+4.9 的門檻為 T+9.9、T+34.9。

## 測試案例

每個 TDD Slice 與 Acceptance Journey 是一個紅燈 → 綠燈 → 重構循環。`tasks` 把每個案例拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例不屬於 TDD 循環，由 `tasks` 排成 `[非 TDD]` 任務。

各欄位的用法：

- **前置條件** → Arrange：依「Fixtures」表的建立方式建立引用的 Fixture，再做本案例列出的步驟。TDD Slice 不以「接續」引用其他案例。
- **輸入** → Act：使用寫出的具體值。
- **觀測通道**：Assert 只從這裡列出的回應、回傳值或畫面讀值。
- **預期輸出** → Assert：本案例要驗證的一個行為結果。Acceptance Journey 的第 n 條對應輸入的第 n 步。
- **必須不變** → Assert：輸入前已經存在、輸入後必須相同的狀態。只從觀測通道讀取，不另做會改變狀態的操作。沒有這種狀態時寫「無」並寫出原因。
- **意圖**、**預期 Red** → 意圖驗證：意圖只寫一個要防止的錯誤；預期 Red 寫這個錯誤發生時，從觀測通道會讀到的值。功能還沒實作時的失敗（例如路由不存在的 404）不寫在預期 Red。
- **需求依據**：意圖被破壞時會違反的需求。流程經過、但沒有斷言的需求不列。
- **量測步驟**、**通過門檻**、**執行時機**：只用在 NFR 驗證。量測步驟寫重複的操作與次數，使用具體值；通過門檻寫可以直接判定通過或失敗的數值條件；執行時機寫在哪個案例或 User Story 之後執行。NFR 驗證的類型、介面／seam、意圖、前置條件、觀測通道與需求依據，用法同 TDD Slice。

比對方式：

- 「等於」「為」指指定欄位的精確值。「恰好」指定筆數或全體項目。寫「順序」時也比對項目位置。
- 「不變」「同前」比對操作前後可觀測的值。盤面比對全部 42 格，棋步依手數排序。盤面列自頂向下，落子列號自底向上。
- 畫面文字以實際可見內容比對，盤面按欄、列和席位比對。「2 秒內」以本機計時，經過時間小於或等於 2,000 毫秒。
- `{roomId}`、房碼、會員 ID、棋局 ID 取本案命令成功回應。相同操作的重送比較收據與 HTTP 狀態。錯誤比對 HTTP 狀態、必要時比對 code；未指定共用繁中提示的精確文字時，驗證非空與對應原因。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-011、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003
- **Independent Test**：由 FE-01 驗證

#### DB-01 讀回建房的原席位
- **類型**：TDD Slice
- **介面／seam**：D1／registerRoom、members
- **意圖**：防止建房完成後未保存原席位
- **前置條件**：環境「獨立 Store」「時間」「身分」
- **輸入**：registerRoom 使用新房間與小明 ID、K7M4PX、小明、小明憑證雜湊、新操作 UUID 與其摘要、T+0。
- **觀測通道**：操作回傳；其後 members 以此次 roomId 讀取。
- **預期輸出**：恰好一席，會員 ID 等於建房的原 ID，暱稱小明，準備為 false，最後在線 T+0。
- **必須不變**：無，操作前還沒有本案的房間。
- **預期 Red**：會員清單為空。
- **需求依據**：FR-001、FR-015

#### DB-02 雙席準備只保存一個空盤
- **類型**：TDD Slice
- **介面／seam**：D1、D2／joinRoom、ready、savedGame
- **意圖**：防止兩席準備存出第二棋局
- **前置條件**：環境「獨立 Store」「時間」「先手」；以 DB-01 的公開輸入值建立小明房間。
- **輸入**：小華以 K7M4PX、暱稱小華、自己的會員 ID、憑證雜湊、操作 UUID 與摘要加入。小明、小華各以原雜湊與新準備操作 UUID 和摘要在 T+0 準備，同時重送小華的準備。
- **觀測通道**：ready 回傳及 savedGame(roomId)。
- **預期輸出**：兩次小華準備只對應同一棋局，保存的先手為小明、棋步為空、結果 in_progress。
- **必須不變**：暱稱及席位身分不變。
- **預期 Red**：小華兩次準備回傳不同棋局 ID。
- **需求依據**：FR-003、FR-015、FR-016

#### DB-03 同一落子兩個請求只保存一手
- **類型**：TDD Slice
- **介面／seam**：D2／play、moves、savedGame
- **意圖**：防止兩次提交同一落子造成雙重保存
- **前置條件**：Fixture「Store 兩席空盤」
- **輸入**：小明以原雜湊、相同操作 UUID 與摘要、原 gameId、turn 1、column 1、T+0 同時呼叫 play 兩次。
- **觀測通道**：兩次回傳；操作完成後的 moves(gameId) 及 savedGame(roomId)。
- **預期輸出**：兩次回傳同一原操作棋步，保存棋步恰好為第 1 手第 1 欄，輪到小華。
- **必須不變**：棋局 ID 與先手不變。
- **預期 Red**：讀回兩步或第二次回傳不同棋步。
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建立線上房間
- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止合法訪客無法取得房碼
- **前置條件**：環境「資料庫」「身分」
- **輸入**：小明送出暱稱「小明」與新的 operationId。
- **觀測通道**：HTTP 回應。
- **預期輸出**：201，room.code 非空，room.status 為 waiting，members 恰好是小明且 youMemberId 是小明的會員 ID。
- **必須不變**：無，操作前還沒有本案的房間。
- **預期 Red**：成功回應沒有房碼。
- **需求依據**：FR-001、US1-1

#### BE-02 同房競爭最後一席
- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止最後一席同時分給兩名訪客
- **前置條件**：Fixture「HTTP 等候房」
- **輸入**：小華送暱稱小華、小美送暱稱小美，皆送小明房碼及各自新 operationId，同時提交；以成功者身分重送獲准的同一請求。
- **觀測通道**：三個 HTTP 回應。
- **預期輸出**：首次兩請求恰好一個 201，另一個 409 ROOM_FULL。成功者重送為 201、原收據與原席位。房間 ID 都等於小明房間，共兩席。
- **必須不變**：原有小明的席位與房碼不變。
- **預期 Red**：兩訪客均 201，或重送換了席位。
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 準備後只有一局共同空盤
- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/{roomId}/ready；POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重複準備重新開局
- **前置條件**：Fixture「HTTP 兩席未準備」；環境「先手」另行固定兩種先手
- **輸入**：小明送準備，確認未開局，再由小華送準備後重送同一 operationId；兩人各同步一次。
- **觀測通道**：各 HTTP 回應。
- **預期輸出**：首個準備 game 為 null，只有小明 ready。小華的兩個回應收據相同，兩席同步均為同一 game.id；盤面 42 個 null，moveCount 0。firstMemberId 與 currentMemberId 等於本輪指定先手。
- **必須不變**：房碼及席位不變。
- **預期 Red**：重送後 game.id 改變。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 未知或關閉的房碼不能加入
- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/join；POST /api/online/rooms/{roomId}/leave
- **意圖**：防止無效房碼建立有效席位
- **前置條件**：Fixture「HTTP 等候房」；保存房碼；小明以原身分送出 leave。
- **輸入**：小美以新 operationId、暱稱小美、已關閉的房碼加入。另用不同的新 operationId 及未分配的房碼 INVALID77。
- **觀測通道**：HTTP 回應。
- **預期輸出**：兩次均 404 ROOM_NOT_FOUND，繁中原因，無 room 及席位。
- **必須不變**：已關閉房碼維持不可加入。
- **預期 Red**：已關閉房碼回 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-05 等候房離開後清除準備並補位
- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave；POST /api/online/rooms/join
- **意圖**：防止補位時沿用前一輪準備
- **前置條件**：Fixture「HTTP 兩席未準備」；小明用 ready 設為準備
- **輸入**：小華以新 operationId 離開並重送；小美以房碼、暱稱小美和新 operationId 補位。
- **觀測通道**：HTTP 回應。
- **預期輸出**：離開與重送同為 200、原收據及 room null。小美 201，房間恰好小明與小美，兩位 ready false，game null。
- **必須不變**：同一 roomId、房碼與小明 ID。
- **預期 Red**：小明仍為 ready true。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-06 用原憑證才能操作房間
- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／POST /api/online/rooms/{roomId}/ready；POST /api/online/rooms/{roomId}/moves；POST /api/online/rooms/{roomId}/leave；POST /api/online/rooms/{roomId}/sync
- **意圖**：防止房碼或別房憑證取代席位權限
- **前置條件**：Fixture「HTTP 兩席空盤」；小美只有房碼、roomId、gameId 及自己的合法憑證
- **輸入**：小美分別送 ready、move 第 1 手第 1 欄、leave，皆用新 operationId，再送 sync。
- **觀測通道**：各 HTTP 回應；原玩家下一次回應核對棋局。
- **預期輸出**：各為 403 ROOM_FORBIDDEN，回應不含 room。
- **必須不變**：原房兩席、準備、棋步及結果保留。
- **預期 Red**：一個房外命令回 200 並讀到或修改狀態。
- **需求依據**：FR-011、FR-016

#### BE-07 合法落子更新最低空格與回合
- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves；POST /api/online/rooms/{roomId}/sync
- **意圖**：防止合法落子沒有確認在最低空格
- **前置條件**：Fixture「HTTP 兩席空盤」
- **輸入**：小明送出 `gameId` 為目前棋局；`turnNumber` 1、`columnNumber` 1、新的 operationId。小華在同一固定時間同步。
- **觀測通道**：兩個 HTTP 回應。
- **預期輸出**：小明 200，lastMove 是第 1 手、第 1 欄第 1 列、紅席。雙方 game.board 只有該紅棋，moveCount 1、turnNumber 2、currentMemberId 為小華。
- **必須不變**：房間與棋局識別不變，result 仍 in_progress。
- **預期 Red**：棋子落在非底部、手數沒有增加。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-08 錯誤玩家落子遭拒
- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves；savedGame、moves
- **意圖**：防止錯誤玩家落子寫進棋局
- **前置條件**：Fixture「HTTP 兩席空盤」；時間固定 T+0。
- **輸入**：小華送出 `gameId` 為目前棋局；`turnNumber` 1、`columnNumber` 1、新的 operationId。
- **觀測通道**：HTTP 回應；首次讀取 savedGame 及 moves。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 結果及勝方不變。
- **預期 Red**：錯誤玩家請求回 200 且多保存一手。
- **需求依據**：FR-005、US1-5

#### BE-09 過時手數落子遭拒
- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves；savedGame、moves
- **意圖**：防止過時手數落子寫進棋局
- **前置條件**：Fixture「HTTP 一手棋」；時間固定 T+0。
- **輸入**：小華送出 `gameId` 為目前棋局；`turnNumber` 1、`columnNumber` 2、新的 operationId。
- **觀測通道**：HTTP 回應；首次讀取 savedGame 及 moves。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 結果及勝方不變。
- **預期 Red**：過時手數請求回 200 且多保存一手。
- **需求依據**：FR-005、US1-5

#### BE-10 滿欄落子遭拒
- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves；savedGame、moves
- **意圖**：防止滿欄落子寫進棋局
- **前置條件**：Fixture「HTTP 兩席空盤」；分別以合法輪替與新 operationId 落欄 3 共 6 手；時間固定 T+0。
- **輸入**：小明送出 `gameId` 為目前棋局；`turnNumber` 7、`columnNumber` 3、新的 operationId。
- **觀測通道**：HTTP 回應；首次讀取 savedGame 及 moves。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 結果及勝方不變。
- **預期 Red**：滿欄請求回 200 且多保存一手。
- **需求依據**：FR-005、US1-5

#### BE-11 越界落子遭拒
- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves；savedGame、moves
- **意圖**：防止越界落子寫進棋局
- **前置條件**：Fixture「HTTP 兩席空盤」；時間固定 T+0。
- **輸入**：小明送出 `gameId` 為目前棋局；`turnNumber` 1、`columnNumber` 8、新的 operationId。
- **觀測通道**：HTTP 回應；首次讀取 savedGame 及 moves。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 結果及勝方不變。
- **預期 Red**：越界請求回 200 且多保存一手。
- **需求依據**：FR-005、US1-5

#### BE-12 終局後落子遭拒
- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves；savedGame、moves
- **意圖**：防止終局後落子寫進棋局
- **前置條件**：Fixture「HTTP 兩席空盤」；以 1212121 的欄順序交替達成小明直連四；時間固定 T+0。
- **輸入**：小華送出 `gameId` 為目前棋局；`turnNumber` 8、`columnNumber` 2、新的 operationId。
- **觀測通道**：HTTP 回應；首次讀取 savedGame 及 moves。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 結果及勝方不變。
- **預期 Red**：終局後請求回 200 且多保存一手。
- **需求依據**：FR-005、US1-5

#### BE-13 橫向連四
- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves；POST /api/online/rooms/{roomId}/sync
- **意圖**：防止橫向連四被判為其他結果
- **前置條件**：Fixture「HTTP 兩席空盤」；時間固定 T+0。
- **輸入**：從第 1 手起交替以新 operationId 按欄序列 `1525354` 落子。終手之後雙方各同步一次。
- **觀測通道**：終手及雙方同步回應。
- **預期輸出**：最後一手後雙方 status 為 finished，moveCount 7、result 為 connect_four、勝方為小明會員 ID，turnNumber 及 currentMemberId 為 null。
- **必須不變**：終手之前的所有棋步及原棋局 ID 不變。
- **預期 Red**：終手 result 仍為 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-14 斜向右上連四
- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves；POST /api/online/rooms/{roomId}/sync
- **意圖**：防止斜向右上連四被判為其他結果
- **前置條件**：Fixture「HTTP 兩席空盤」；時間固定 T+0。
- **輸入**：從第 1 手起交替以新 operationId 按欄序列 `36557456466` 落子。終手之後雙方各同步一次。
- **觀測通道**：終手及雙方同步回應。
- **預期輸出**：最後一手後雙方 status 為 finished，moveCount 11、result 為 connect_four、勝方為小明會員 ID，turnNumber 及 currentMemberId 為 null。
- **必須不變**：終手之前的所有棋步及原棋局 ID 不變。
- **預期 Red**：終手 result 仍為 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-15 斜向右下連四
- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves；POST /api/online/rooms/{roomId}/sync
- **意圖**：防止斜向右下連四被判為其他結果
- **前置條件**：Fixture「HTTP 兩席空盤」；時間固定 T+0。
- **輸入**：從第 1 手起交替以新 operationId 按欄序列 `52331432422` 落子。終手之後雙方各同步一次。
- **觀測通道**：終手及雙方同步回應。
- **預期輸出**：最後一手後雙方 status 為 finished，moveCount 11、result 為 connect_four、勝方為小明會員 ID，turnNumber 及 currentMemberId 為 null。
- **必須不變**：終手之前的所有棋步及原棋局 ID 不變。
- **預期 Red**：終手 result 仍為 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-16 滿盤和局
- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves；POST /api/online/rooms/{roomId}/sync
- **意圖**：防止滿盤和局被判為其他結果
- **前置條件**：Fixture「HTTP 兩席空盤」；時間固定 T+0。
- **輸入**：從第 1 手起交替以新 operationId 按欄序列 `473363721761726275227536561162114555433444` 落子。終手之後雙方各同步一次。
- **觀測通道**：終手及雙方同步回應。
- **預期輸出**：最後一手後雙方 status 為 finished，moveCount 42、result 為 draw、winnerMemberId 為 null，turnNumber 及 currentMemberId 為 null。
- **必須不變**：終手之前的所有棋步及原棋局 ID 不變。
- **預期 Red**：終手 result 仍為 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-17 滿盤連四優先
- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves；POST /api/online/rooms/{roomId}/sync
- **意圖**：防止滿盤連四優先被判為其他結果
- **前置條件**：Fixture「HTTP 兩席空盤」；時間固定 T+0。
- **輸入**：從第 1 手起交替以新 operationId 按欄序列 `345617217421616246564726324277557511533334` 落子。終手之後雙方各同步一次。
- **觀測通道**：終手及雙方同步回應。
- **預期輸出**：最後一手後雙方 status 為 finished，moveCount 42、result 為 connect_four、勝方為小華會員 ID，turnNumber 及 currentMemberId 為 null。
- **必須不變**：終手之前的所有棋步及原棋局 ID 不變。
- **預期 Red**：終手 result 仍為 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-18 同一操作識別不可改輸入
- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves；moves
- **意圖**：防止已消費的操作識別用於另一手或欄
- **前置條件**：Fixture「HTTP 兩席空盤」；小明以操作識別一提交第 1 手第 1 欄
- **輸入**：小明保留操作識別一，改送第 1 手第 2 欄及原 gameId。
- **觀測通道**：HTTP 回應；moves 唯讀結果。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：棋步恰好一手且仍是第 1 欄。
- **預期 Red**：操作改輸入仍回傳成功。
- **需求依據**：FR-016

#### FE-01 兩個獨立頁面完成七手直連四
- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人、準備、欄按鈕、對局結果
- **意圖**：防止兩個頁面分歧而無法完成同一局
- **前置條件**：環境「瀏覽器」「先手」；小明、小華各有新的 BrowserContext。
- **輸入**：
  1. 小明從模式選單選「線上雙人」，輸入「小明」按「建立房間」。
  2. 小華選「線上雙人」，輸入「小華」及小明頁的房碼，按「加入房間」。
  3. 小明、小華各按「準備」。
  4. 小明按第 1 欄，記下確認成功時刻，觀察小華頁面手數和回合。
  5. 小華、小明照欄 2、1、2、1、2、1 完成剩餘六手。
- **觀測通道**：兩頁可見房碼、席位、棋盤、手數、回合、欄按鈕和勝方。
- **預期輸出**：
  1. 小明頁看到非空房碼與小明席位。
  2. 兩頁看到同一房碼和小明、小華及各自席位。
  3. 兩頁看到同一空盤及小明先手。
  4. 小華頁 2 秒內看到第 1 欄底列紅棋、已確認 1 手及自己的回合，小明欄按鈕停用。
  5. 兩頁均顯示「小明獲勝」、7 手及第 1 欄四個紅棋，所有欄位停用。
- **必須不變**：雙方原暱稱與房碼保留。
- **預期 Red**：小華仍看到零手或兩頁勝方不一致。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 較低版本回應不能還原畫面
- **類型**：TDD Slice
- **介面／seam**：F2／已確認房間狀態與棋盤
- **意圖**：防止晚到的同步回應回退盤面
- **前置條件**：Fixture「瀏覽器一手棋局」
- **輸入**：保留同房的一手快照；小華按第 2 欄並讓小明頁先收到二手快照，再交付一手快照。
- **觀測通道**：小明頁的棋盤、手數與回合。
- **預期輸出**：仍顯示兩手，第二欄底列黃棋，小明為當前玩家。
- **必須不變**：第一欄底列紅棋保持。
- **預期 Red**：畫面回到一手。
- **需求依據**：FR-004、US1-4

#### FE-03 選單保留同機雙人及人機對戰
- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、同機雙人與人機棋盤
- **意圖**：防止原模式入口或既有落子流程消失
- **前置條件**：環境「瀏覽器」，兩個新頁面。
- **輸入**：第一頁選「同機雙人」，在第 1 欄與第 2 欄落子。第二頁選「人機對戰」，在第 1 欄落子，等待電腦走棋。
- **觀測通道**：兩頁模式指示、棋色與棋盤。
- **預期輸出**：同機頁面為紅黃輪替且第 1、2 欄底列各一棋。人機頁有玩家與電腦的兩顆棋，電腦走棋中控制停用。
- **必須不變**：兩種模式所用棋盤仍是 7 欄 × 6 列。
- **預期 Red**：其中一模式進入後不能落子。
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤採指定視覺樣式
- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤失去既定視覺辨識
- **前置條件**：Fixture「瀏覽器一手棋局」
- **輸入**：小華按第 2 欄，讓兩色均上盤。
- **觀測通道**：線上頁棋盤、背景與文字樣式。
- **預期輸出**：深藍背景 #0B1630；紅棋 #F76472、黃棋 #FFD15C；字型堆疊為 system-ui、-apple-system、BlinkMacSystemFont、sans-serif。
- **必須不變**：既有紅棋仍在第一欄底列。
- **預期 Red**：棋子同色或用非指定背景。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、SC-004
- **Independent Test**：由 FE-05 驗證

#### DB-04 五秒邊界暫停且不吃掉落子
- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、play、members、savedGame
- **意圖**：防止暫離門檻延遲而接受落子
- **前置條件**：Fixture「Store 一手棋」；環境「獨立 Store」
- **輸入**：小華在 T+4.999 及 T+5.000 分別以原憑證 sync，同步後以原憑證及新操作識別、原 gameId、turn 2、column 2、T+5.000 呼叫 play。
- **觀測通道**：sync、play 回傳；members、savedGame 首次唯讀。
- **預期輸出**：T+4.999 為 playing；T+5 為 paused，小明 away，仍輪小華。落子遭拒，保存棋步僅原一手。
- **必須不變**：小明最後在線 T+0。棋局結果仍 in_progress。
- **預期 Red**：T+5 仍可接受第二手。
- **需求依據**：FR-009、FR-010、FR-015、US2-2

#### DB-05 期限前同步可續局
- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、members、savedGame
- **意圖**：防止原玩家在期限前返回卻無法續局
- **前置條件**：Fixture「Store 甲先到期」；甲小明、乙小華；環境「獨立 Store」
- **輸入**：小華在 T+29.0 同步，小明於 T+29.999 同步。
- **觀測通道**：小明 sync 回應及隨即 members、savedGame 唯讀回傳。
- **預期輸出**：小明保留原 ID，狀態 playing；兩席 lastSeenAt 分別為 T+29.999 與 T+29.0。
- **必須不變**：原棋步、棋局 ID、先手與輪到小華的狀態保留。
- **預期 Red**：小明在 29.999 秒遭逾期拒絕。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### DB-06 定時評估：另一人在線
- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、savedGame、members
- **意圖**：防止定時評估在另一人在線時保存錯誤裁定
- **前置條件**：Fixture「Store 甲先到期」；甲小明、乙小華；環境「獨立 Store」
- **輸入**：乙於 T+29 同步；在 T+30 執行 assessRooms，以 Clock 表示該時點。
- **觀測通道**：首次 savedGame 及 members，無同步或其他命令。
- **預期輸出**：首次讀取結果 timeout，勝方等於乙 ID。
- **必須不變**：沒有新棋步，兩席最後在線時間維持輸入前的原值。
- **預期 Red**：首讀結果不同，例如需要等同步才更新。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 定時評估：另一人仍暫離
- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、savedGame、members
- **意圖**：防止定時評估在另一人仍暫離時保存錯誤裁定
- **前置條件**：Fixture「Store 甲先到期」；甲小明、乙小華；環境「獨立 Store」
- **輸入**：在 T+30 執行 assessRooms，以 Clock 表示該時點。
- **觀測通道**：首次 savedGame 及 members，無同步或其他命令。
- **預期輸出**：首次讀取結果 in_progress，勝方為空。 仍保有原棋步可等待。
- **必須不變**：沒有新棋步，兩席最後在線時間維持輸入前的原值。
- **預期 Red**：首讀結果不同，例如需要等同步才更新。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 定時評估：雙方均到期
- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、savedGame、members
- **意圖**：防止定時評估在雙方均到期時保存錯誤裁定
- **前置條件**：Fixture「Store 甲先到期」；甲小明、乙小華；環境「獨立 Store」
- **輸入**：在 T+34.900 執行 assessRooms，以 Clock 表示該時點。
- **觀測通道**：首次 savedGame 及 members，無同步或其他命令。
- **預期輸出**：首次讀取結果 void，勝方為空。
- **必須不變**：沒有新棋步，兩席最後在線時間維持輸入前的原值。
- **預期 Red**：首讀結果不同，例如需要等同步才更新。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 同步裁定：小明於T+30回房，timeout
- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、members、savedGame
- **意圖**：防止原身分同步保存錯誤的逾時結果
- **前置條件**：Fixture「Store 甲先到期」；甲小明、乙小華；環境「獨立 Store」；乙小華於 T+29 sync，在 T+30 前未執行任何其他評估。
- **輸入**：小明以原憑證嘗試於 T+30 呼叫 sync，再以唯讀查詢取證。
- **觀測通道**：sync 快照、首次 members、savedGame。
- **預期輸出**：回應與首讀結果為 timeout，勝方為小華。 小明的最後在線時間不更新。
- **必須不變**：原一手與棋局識別不變；未送 sync 的席位最後在線時間不變。
- **預期 Red**：回應正確但首次保存結果仍未裁定，或逾時者被續期。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 同步裁定：小明於T+30回房，in_progress
- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、members、savedGame
- **意圖**：防止原身分同步保存錯誤的逾時結果
- **前置條件**：Fixture「Store 甲先到期」；甲小明、乙小華；環境「獨立 Store」；乙小華沒有再次同步，在 T+30 前未執行任何其他評估。
- **輸入**：小明以原憑證嘗試於 T+30 呼叫 sync，再以唯讀查詢取證。
- **觀測通道**：sync 快照、首次 members、savedGame。
- **預期輸出**：回應與首讀結果為 in_progress，勝方為空。 離線者維持暫離等待。 小明的最後在線時間不更新。
- **必須不變**：原一手與棋局識別不變；未送 sync 的席位最後在線時間不變。
- **預期 Red**：回應正確但首次保存結果仍未裁定，或逾時者被續期。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-11 同步裁定：小華於T+30回房，timeout
- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、members、savedGame
- **意圖**：防止原身分同步保存錯誤的逾時結果
- **前置條件**：Fixture「Store 甲先到期」；甲小明、乙小華；環境「獨立 Store」；乙小華原最後確認時間 T+4.9，在 T+30 前未執行任何其他評估。
- **輸入**：小華以原憑證嘗試於 T+30 呼叫 sync，再以唯讀查詢取證。
- **觀測通道**：sync 快照、首次 members、savedGame。
- **預期輸出**：回應與首讀結果為 timeout，勝方為小華。 小華的最後在線時間為 T+30。
- **必須不變**：原一手與棋局識別不變；未送 sync 的席位最後在線時間不變。
- **預期 Red**：回應正確但首次保存結果仍未裁定，或逾時者被續期。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-12 同步裁定：小華於T+34.900回房，void
- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、members、savedGame
- **意圖**：防止原身分同步保存錯誤的逾時結果
- **前置條件**：Fixture「Store 甲先到期」；甲小明、乙小華；環境「獨立 Store」；乙小華原最後確認時間 T+4.9，在 T+34.900 前未執行任何其他評估。
- **輸入**：小華以原憑證嘗試於 T+34.900 呼叫 sync，再以唯讀查詢取證。
- **觀測通道**：sync 快照、首次 members、savedGame。
- **預期輸出**：回應與首讀結果為 void，勝方為空。 小華的最後在線時間不更新。
- **必須不變**：原一手與棋局識別不變；未送 sync 的席位最後在線時間不變。
- **預期 Red**：回應正確但首次保存結果仍未裁定，或逾時者被續期。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-13 落子觸及 30 秒：到期席，另一人在線
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／play、members、savedGame
- **意圖**：防止落子在該時間前提完成時漏存或改寫期限裁定
- **前置條件**：Fixture「Store 一手棋」；環境「獨立 Store」；小明於 T+29 sync；落子發起者小華原本是當前玩家。
- **輸入**：小華 於 T+30 以原雜湊、操作識別一和其摘要、原 gameId、turn 2、column 2、T+30 呼叫 play。
- **觀測通道**：命令回傳或拒絕；隨後首讀 savedGame、members，未呼叫會改寫結果的同步或定時評估。
- **預期輸出**：原命令遭拒。首次保存結果為 timeout；winner 等於小明 ID。規則理由為應獲勝的是在線席。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 未離席會員的最後在線時間保持輸入以前的值。
- **預期 Red**：命令拒絕或回傳正確結果，但首讀仍是舊裁定；或離開誤寫 resignation。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-14 落子觸及 30 秒：到期席，另一人暫離
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／play、members、savedGame
- **意圖**：防止落子在該時間前提完成時漏存或改寫期限裁定
- **前置條件**：Fixture「Store 一手棋」；環境「獨立 Store」；小明於 T+4.9 sync；落子發起者小華原本是當前玩家。
- **輸入**：小華 於 T+30 以原雜湊、操作識別一和其摘要、原 gameId、turn 2、column 2、T+30 呼叫 play。
- **觀測通道**：命令回傳或拒絕；隨後首讀 savedGame、members，未呼叫會改寫結果的同步或定時評估。
- **預期輸出**：原命令遭拒。首次保存結果為 in_progress；winner 為空。規則理由為須等待另一席返回或到期。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 未離席會員的最後在線時間保持輸入以前的值。
- **預期 Red**：命令拒絕或回傳正確結果，但首讀仍是舊裁定；或離開誤寫 resignation。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-15 落子觸及 30 秒：在線席，對手到期
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／play、members、savedGame
- **意圖**：防止落子在該時間前提完成時漏存或改寫期限裁定
- **前置條件**：Fixture「Store 一手棋」；環境「獨立 Store」；小華於 T+29 sync；落子發起者小華原本是當前玩家。
- **輸入**：小華 於 T+30 以原雜湊、操作識別一和其摘要、原 gameId、turn 2、column 2、T+30 呼叫 play。
- **觀測通道**：命令回傳或拒絕；隨後首讀 savedGame、members，未呼叫會改寫結果的同步或定時評估。
- **預期輸出**：原命令遭拒。首次保存結果為 timeout；winner 等於小華 ID。規則理由為應獲勝的是在線的發起席。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 未離席會員的最後在線時間保持輸入以前的值。
- **預期 Red**：命令拒絕或回傳正確結果，但首讀仍是舊裁定；或離開誤寫 resignation。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-16 落子觸及 30 秒：到期席，兩席同時到期
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／play、members、savedGame
- **意圖**：防止落子在該時間前提完成時漏存或改寫期限裁定
- **前置條件**：Fixture「Store 一手棋」；環境「獨立 Store」；雙方均保持最後在線 T+0；落子發起者小華原本是當前玩家。
- **輸入**：小華 於 T+30 以原雜湊、操作識別一和其摘要、原 gameId、turn 2、column 2、T+30 呼叫 play。
- **觀測通道**：命令回傳或拒絕；隨後首讀 savedGame、members，未呼叫會改寫結果的同步或定時評估。
- **預期輸出**：原命令遭拒。首次保存結果為 void；winner 為空。規則理由為雙方均到期作廢。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 未離席會員的最後在線時間保持輸入以前的值。
- **預期 Red**：命令拒絕或回傳正確結果，但首讀仍是舊裁定；或離開誤寫 resignation。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-17 離開觸及 30 秒：到期席，另一人在線
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、members、savedGame
- **意圖**：防止離開在該時間前提完成時漏存或改寫期限裁定
- **前置條件**：Fixture「Store 一手棋」；環境「獨立 Store」；小華於 T+29 sync；落子發起者小華原本是當前玩家。
- **輸入**：小明 於 T+30 以原雜湊、操作識別一和其摘要、Clock 固定 T+30 呼叫 leave。
- **觀測通道**：命令回傳或拒絕；隨後首讀 savedGame、members，未呼叫會改寫結果的同步或定時評估。
- **預期輸出**：原命令遭拒。首次保存結果為 timeout；winner 等於小華 ID。規則理由為應獲勝的是在線席。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 未離席會員的最後在線時間保持輸入以前的值。
- **預期 Red**：命令拒絕或回傳正確結果，但首讀仍是舊裁定；或離開誤寫 resignation。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-18 離開觸及 30 秒：到期席，另一人暫離
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、members、savedGame
- **意圖**：防止離開在該時間前提完成時漏存或改寫期限裁定
- **前置條件**：Fixture「Store 一手棋」；環境「獨立 Store」；小華於 T+4.9 sync；落子發起者小華原本是當前玩家。
- **輸入**：小明 於 T+30 以原雜湊、操作識別一和其摘要、Clock 固定 T+30 呼叫 leave。
- **觀測通道**：命令回傳或拒絕；隨後首讀 savedGame、members，未呼叫會改寫結果的同步或定時評估。
- **預期輸出**：原命令遭拒。首次保存結果為 in_progress；winner 為空。規則理由為須等待另一席返回或到期。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 未離席會員的最後在線時間保持輸入以前的值。
- **預期 Red**：命令拒絕或回傳正確結果，但首讀仍是舊裁定；或離開誤寫 resignation。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-19 離開觸及 30 秒：在線席，對手到期
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、members、savedGame
- **意圖**：防止離開在該時間前提完成時漏存或改寫期限裁定
- **前置條件**：Fixture「Store 一手棋」；環境「獨立 Store」；小華於 T+29 sync；落子發起者小華原本是當前玩家。
- **輸入**：小華 於 T+30 以原雜湊、操作識別一和其摘要、Clock 固定 T+30 呼叫 leave。
- **觀測通道**：命令回傳或拒絕；隨後首讀 savedGame、members，未呼叫會改寫結果的同步或定時評估。
- **預期輸出**：仍可完成離席，保留已裁定的逾時結果。首次保存結果為 timeout；winner 等於小華 ID。規則理由為應獲勝的是在線的發起席。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 未離席會員的最後在線時間保持輸入以前的值。
- **預期 Red**：命令拒絕或回傳正確結果，但首讀仍是舊裁定；或離開誤寫 resignation。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-20 離開觸及 30 秒：到期席，兩席同時到期
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、members、savedGame
- **意圖**：防止離開在該時間前提完成時漏存或改寫期限裁定
- **前置條件**：Fixture「Store 一手棋」；環境「獨立 Store」；雙方均保持最後在線 T+0；落子發起者小華原本是當前玩家。
- **輸入**：小明 於 T+30 以原雜湊、操作識別一和其摘要、Clock 固定 T+30 呼叫 leave。
- **觀測通道**：命令回傳或拒絕；隨後首讀 savedGame、members，未呼叫會改寫結果的同步或定時評估。
- **預期輸出**：原命令遭拒。首次保存結果為 void；winner 為空。規則理由為雙方均到期作廢。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 未離席會員的最後在線時間保持輸入以前的值。
- **預期 Red**：命令拒絕或回傳正確結果，但首讀仍是舊裁定；或離開誤寫 resignation。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-19 主動離開認輸且重送不改判
- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave；savedGame
- **意圖**：防止主動離開未確定對手勝方
- **前置條件**：Fixture「HTTP 一手棋」；固定 T+0。
- **輸入**：小華以新 operationId 離開，然後重送同一操作。
- **觀測通道**：HTTP 回應；首次 savedGame。
- **預期輸出**：兩次均 200、同一收據及 room null；保存 result 為 resignation、winner 為小明。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。
- **預期 Red**：離開後存成 in_progress 或重送改寫勝方。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-20 暫停時在線玩家不能落子
- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST /api/online/rooms/{roomId}/sync；POST /api/online/rooms/{roomId}/moves；savedGame
- **意圖**：防止剩餘在線玩家在暫停中照常落子
- **前置條件**：Fixture「HTTP 一手棋」；小華在 T+5 同步，小明 T+0 後沒有同步。
- **輸入**：小華仍以原憑證送出 `gameId` 為目前棋局；`turnNumber` 2、`columnNumber` 2、新的 operationId。
- **觀測通道**：HTTP 回應；savedGame 唯讀回傳。
- **預期輸出**：同步回應 paused。落子 409 GAME_PAUSED。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 result in_progress。
- **預期 Red**：HTTP 回 200 且保存第二手。
- **需求依據**：FR-009、FR-015、US2-2

#### BE-21 重啟後取回原房與一手棋
- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟遺失最後確認的棋局
- **前置條件**：Fixture「HTTP 一手棋」；環境「資料庫」「時間」，保留資料庫與席位憑證。
- **輸入**：T+4 重啟 HTTP 服務，小明與小華各以原憑證同步。
- **觀測通道**：重啟後兩個同步回應。
- **預期輸出**：200，原 roomId、gameId、youMemberId、原先手、手數 1、原棋步位置、輪小華、in_progress。
- **必須不變**：兩席暱稱與房碼保留。
- **預期 Red**：重啟後需重新入房或棋盤變成空盤。
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### BE-22 HTTP 到期原席位的落子受限
- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／POST /api/online/rooms/{roomId}/moves；savedGame、members
- **意圖**：防止到期身分仍能送出落子
- **前置條件**：Fixture「HTTP 一手棋」；小華是當前玩家。小明於 T+29 同步，小華從 T+0 起未同步。
- **輸入**：在 T+30 小華以原憑證送出POST /api/online/rooms/{roomId}/moves，輸入`gameId` 為目前棋局；`turnNumber` 2、`columnNumber` 2、新的 operationId。
- **觀測通道**：HTTP 回應，以及沒有任何後續請求前的 savedGame、members 首讀。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout，小明獲勝。首讀驗證已保存結果，排程未受控時不判定寫入者。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 小華最後在線 T+0，小明 T+29。
- **預期 Red**：回 200 使已到期的操作生效，或首讀沒有已保存結果。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-23 HTTP 到期原席位的離開受限
- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／POST /api/online/rooms/{roomId}/leave；savedGame、members
- **意圖**：防止到期身分仍能送出離開
- **前置條件**：Fixture「HTTP 一手棋」；小華是當前玩家。小明於 T+29 同步，小華從 T+0 起未同步。
- **輸入**：在 T+30 小華以原憑證送出POST /api/online/rooms/{roomId}/leave，輸入新的 operationId。
- **觀測通道**：HTTP 回應，以及沒有任何後續請求前的 savedGame、members 首讀。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout，小明獲勝。首讀驗證已保存結果，排程未受控時不判定寫入者。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 小華最後在線 T+0，小明 T+29。
- **預期 Red**：回 200 使已到期的操作生效，或首讀沒有已保存結果。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-24 同步讀回到期裁定而不讓舊身分續期
- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync；savedGame、members
- **意圖**：防止到期席位還能以原憑證重啟期限
- **前置條件**：Fixture「HTTP 一手棋」；小華在 T+4.9 同步，小明最後在線 T+0，兩席此時未離場。
- **輸入**：小明在 T+30 用原身分同步；在下一個分支讀取後，小華以原身分於 T+30.001 返回。
- **觀測通道**：每次同步 HTTP 回應；各回應後的首個 savedGame、members 唯讀快照。
- **預期輸出**：小明 200、canAct false，等待重連且最後在線 T+0。小華返回後 200、timeout 且小華是勝方；小華最後在線為 T+30.001。
- **必須不變**：原棋局、一手棋及原小明最後在線時間不變。
- **預期 Red**：小明取得 canAct true；或小華返回只讀到等候，未取得逾時勝方。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-25 終局跨重啟且時間不能改判
- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave；POST /api/online/rooms/{roomId}/sync；savedGame
- **意圖**：防止重啟或時間推進覆寫已完成終局
- **前置條件**：Fixture「HTTP 一手棋」；T+1 小華認輸，小明勝。
- **輸入**：同一資料庫重啟 HTTP 且把 Clock 推至 T+40，由小明送出 sync。
- **觀測通道**：回應前後的 savedGame 首讀與小明同步回應。
- **預期輸出**：跨重啟皆為原 gameId、result resignation、winner 小明。
- **必須不變**：原棋步、第 1 欄底列紅棋與手數 1 保留。
- **預期 Red**：重啟後改判 timeout 或 void。
- **需求依據**：FR-008、FR-010、FR-011、FR-015、FR-016

#### FE-05 兩頁離線後依期限續局或判定結果
- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／離線提示、重整、棋盤
- **意圖**：防止原分頁離線後復原錯誤
- **前置條件**：Fixture「瀏覽器一手棋局」；環境「時間」；各分支重建獨立棋局，對手小華正常同步。
- **輸入**：
  1. 讓小明頁停止連線，最後在線達 T+5，小華嘗試按第 2 欄。
  2. 分支一，在小明最後在線後 T+29.999 恢復網路與原頁重整，小明以原身分同步。
  3. 分支二，重新建立第一步的狀態，小明最後在線到 T+30，維持小華在線，然後恢復小明原頁。
- **觀測通道**：兩頁提示、棋盤、席位、手數、欄位和結果。
- **預期輸出**：
  1. 小華看到「等待重連」，棋盤一手且落子停用。
  2. 小明原房、原座位、一手棋盤與輪到小華恢復，輪到的可用欄可操作。
  3. 小華看到原棋局逾時獲勝，兩頁鎖盤；小明返回未改判。
- **必須不變**：一手棋盤與手數保留。
- **預期 Red**：重整進新席位，或在 T+30 到期後恢復對局。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-06 在對局中離開先確認並顯示認輸
- **類型**：TDD Slice
- **介面／seam**：F3、F2／離開房間及終局
- **意圖**：防止主動認輸沒有顯示正確勝方
- **前置條件**：Fixture「瀏覽器一手棋局」
- **輸入**：小明點「離開房間」，接受「離開將判為認輸」。
- **觀測通道**：確認訊息及小華頁的勝方和欄位。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，所有欄停用。
- **必須不變**：小華頁原紅棋、棋盤及手數保留。
- **預期 Red**：小華看到等待重連而非獲勝。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-002、FR-008、FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005
- **Independent Test**：由 FE-07 驗證

#### BE-26 同房成員送出一則具名訊息
- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止合法訊息沒有成為房內第一筆紀錄
- **前置條件**：Fixture「HTTP 一手棋」；時間固定 T+0。
- **輸入**：小明送出 messageText「換你了」與新的 operationId；小明和小華各讀取一次。
- **觀測通道**：HTTP 回應；雙方 GET 清單及唯讀 moves、members。
- **預期輸出**：送出及讀取皆 200。雙方 messages 恰好是 sequenceNumber 1、senderMemberId 小明、nickname 小明、messageText「換你了」。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 雙方最後在線不變。
- **預期 Red**：有成功回應但小華 GET 沒有訊息。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-27 重送及同時送出維持唯一順序
- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止並行聊天產生重複或相同序號
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小華送「收到」、小明送「好」及各自的新 operationId，同時提交。另同時送出小華同一操作的複本。
- **觀測通道**：各 HTTP 收據及兩席 GET 訊息。
- **預期輸出**：小華重送是原收據。兩席清單完全相同且恰好三則，sequenceNumber 依序 1、2、3；「收到」「好」各恰好一筆。第二、三則的先後以已確認序號為準。
- **必須不變**：原第一則為小明的「換你了」，棋步不變。
- **預期 Red**：「收到」出現兩筆或兩則不同訊息共用同序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-28 房外讀寫無權且不洩露訊息
- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止只有房碼的訪客讀寫房內訊息
- **前置條件**：Fixture「HTTP 一則訊息」；房外小美有自己的憑證與房碼、roomId。
- **輸入**：小美呼叫 GET；再送「房外」與新的 operationId。
- **觀測通道**：小美的兩個回應及小明 GET。
- **預期輸出**：小美兩個回應均為 403 ROOM_FORBIDDEN，整份回應無既有訊息。
- **必須不變**：小明 messages 恰好仍一則、同內容與順序。
- **預期 Red**：小美讀到「換你了」或成功新增訊息。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-29 空白訊息不進清單
- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止只有空白的訊息被保存
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小明送出兩個半形空格與新 operationId。
- **觀測通道**：HTTP 回應與小華 GET。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：messages 恰好仍一則、同內容與順序。
- **預期 Red**：純空白獲接受並佔一筆。
- **需求依據**：FR-013、US3-2

#### BE-30 Unicode 字數含上限並拒絕超限
- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止以 UTF-16 長度錯判訊息字數
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小明依序送 99、100、101 個 U+1F600（😀），各用新 operationId。
- **觀測通道**：HTTP 回應及小華 GET。
- **預期輸出**：前兩個 200，101 個為 400 MESSAGE_TOO_LONG。GET 在原訊息後依序顯示 99、100 個原碼位的訊息。
- **必須不變**：原先第一則內容與順序不變。
- **預期 Red**：100 個 😀 就遭拒，或 101 個獲接受。
- **需求依據**：FR-012、FR-013、US3-2

#### BE-31 標記符號保留在原訊息
- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止 API 儲存時修改純文字標記
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小華送 messageText「<b>將軍</b>」及新 operationId。
- **觀測通道**：消息收據、兩席 GET。
- **預期輸出**：200，第二筆 messageText 的精確值是 <b>將軍</b>。
- **必須不變**：舊訊息及棋步不變。
- **預期 Red**：尖括號被刪掉或字串變成 HTML 實體。
- **需求依據**：FR-012、FR-014、US3-3

#### BE-32 發訊觸及 30 秒：到期者、對手在線
- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages；savedGame、members
- **意圖**：防止聊天忽略該前提的期限狀態
- **前置條件**：Fixture「HTTP 一則訊息」；小明於 T+29 sync；沒有其他前景請求。
- **輸入**：T+30，小華以原身分送出「到時了」與新的 operationId。
- **觀測通道**：HTTP 回應後立即以 savedGame、members 唯讀取證；仍可讀的原席位以 GET 查訊息。保留排程與命令可能共同達成終態的限制。
- **預期輸出**：403 RECONNECT_EXPIRED。 首次讀回盤面結果為 timeout，勝方為小明。 遭拒回應無新訊息，原有會籍可讀時仍恰好一則。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 不因聊天重設兩席期限或改變原訊息順序。
- **預期 Red**：到期者成功發訊或首次仍缺少應保存的裁定。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-33 發訊觸及 30 秒：到期者、對手暫離
- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages；savedGame、members
- **意圖**：防止聊天忽略該前提的期限狀態
- **前置條件**：Fixture「HTTP 一則訊息」；小明於 T+4.9 sync；沒有其他前景請求。
- **輸入**：T+30，小華以原身分送出「到時了」與新的 operationId。
- **觀測通道**：HTTP 回應後立即以 savedGame、members 唯讀取證；仍可讀的原席位以 GET 查訊息。保留排程與命令可能共同達成終態的限制。
- **預期輸出**：403 RECONNECT_EXPIRED。 首次讀回盤面結果為 in_progress，勝方為空。 遭拒回應無新訊息，原有會籍可讀時仍恰好一則。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 不因聊天重設兩席期限或改變原訊息順序。
- **預期 Red**：到期者成功發訊或首次仍缺少應保存的裁定。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-34 發訊觸及 30 秒：在線者、對手到期
- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages；savedGame、members
- **意圖**：防止聊天忽略該前提的期限狀態
- **前置條件**：Fixture「HTTP 一則訊息」；小華於 T+29 sync；沒有其他前景請求。
- **輸入**：T+30，小華以原身分送出「到時了」與新的 operationId。
- **觀測通道**：HTTP 回應後立即以 savedGame、members 唯讀取證；仍可讀的原席位以 GET 查訊息。保留排程與命令可能共同達成終態的限制。
- **預期輸出**：200，原席位仍具資格發言，序號 2。 首次讀回盤面結果為 timeout，勝方為小華。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 不因聊天重設兩席期限或改變原訊息順序。
- **預期 Red**：到期者成功發訊或首次仍缺少應保存的裁定。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-35 發訊觸及 30 秒：兩位均到期
- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages；savedGame、members
- **意圖**：防止聊天忽略該前提的期限狀態
- **前置條件**：Fixture「HTTP 一則訊息」；兩席都未再 sync；沒有其他前景請求。
- **輸入**：T+30，小華以原身分送出「到時了」與新的 operationId。
- **觀測通道**：HTTP 回應後立即以 savedGame、members 唯讀取證；仍可讀的原席位以 GET 查訊息。保留排程與命令可能共同達成終態的限制。
- **預期輸出**：403 RECONNECT_EXPIRED。 首次讀回盤面結果為 void，勝方為空。 遭拒回應無新訊息，原有會籍可讀時仍恰好一則。
- **必須不變**：已觀測的棋步、手數及棋局識別不變。 不因聊天重設兩席期限或改變原訊息順序。
- **預期 Red**：到期者成功發訊或首次仍缺少應保存的裁定。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-36 終局後重啟保留訊息順序
- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／POST /api/online/rooms/{roomId}/sync；GET /api/online/rooms/{roomId}/messages；savedGame
- **意圖**：防止持久復原遺失同房訊息或結果
- **前置條件**：Fixture「HTTP 一則訊息」；小華再送「好」。T+1 小華離開認輸，小明獲勝。
- **輸入**：用同一資料庫 T+4 重啟，小明以原身分 sync，再 GET。
- **觀測通道**：小明同步回應、訊息清單及 savedGame。
- **預期輸出**：回到同一房、原席位、result resignation、winner 小明、原棋步。messages 順序是小明「換你了」、小華「好」及原序號。
- **必須不變**：手數 1 與棋局 ID 不變。
- **預期 Red**：重啟後訊息倒序、少一則或原終局遺失。
- **需求依據**：FR-008、FR-011、FR-012、FR-015、SC-004、US3-1

#### FE-07 兩席聊天及重整後維持順序
- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天與重整
- **意圖**：防止房內兩頁或重整後顯示不同對話
- **前置條件**：Fixture「瀏覽器一手棋局」；小美第三個獨立情境只有房碼。
- **輸入**：
  1. 小明輸入「換你了」傳送，小華輸入「收到」傳送。
  2. 小明重整原頁，等原席位復原。
  3. 小美以該房碼和自己的暱稱嘗試加入。
- **觀測通道**：兩席可見的聊天室文字、棋盤及第三頁提示。
- **預期輸出**：
  1. 兩頁按順序顯示小明「換你了」、小華「收到」。
  2. 重整後相同原席位及相同兩則訊息、順序和暱稱。
  3. 小美看到「房間已滿」，畫面沒有房內兩則訊息。
- **必須不變**：兩個房內頁維持原一手棋及輪到小華。
- **預期 Red**：重整後清單消失或顛倒，小美看到任一房內訊息。
- **需求依據**：FR-002、FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-08 聊天以純文字呈現標記
- **類型**：TDD Slice
- **介面／seam**：F4／聊天室文本
- **意圖**：防止標記被頁面解讀為樣式
- **前置條件**：Fixture「瀏覽器一手棋局」
- **輸入**：小明送出「<b>將軍</b>」。
- **觀測通道**：小華頁訊息的可見文字與內容。
- **預期輸出**：小華看到包含尖括號的完整字串 <b>將軍</b>，其中的 b 標記只作文字。
- **必須不變**：原棋盤及行棋者不變。
- **預期 Red**：只看到被加粗的「將軍」。
- **需求依據**：FR-014、US3-3

#### FE-09 不合規內容顯示原因並留存草稿
- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入及錯誤提示
- **意圖**：防止不合規訊息造成無回饋或草稿丟失
- **前置條件**：Fixture「瀏覽器一手棋局」；小明已發送「換你了」。
- **輸入**：小明分別送出兩個半形空格及 101 個「好」。
- **觀測通道**：小明頁面提示、草稿及雙方訊息。
- **預期輸出**：分別看到「請輸入訊息」和「訊息最多 100 字」，草稿保留。
- **必須不變**：雙方的「換你了」仍恰好一則，棋盤及回合維持。
- **預期 Red**：錯誤沒有提示或聊天室增加無效訊息。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 雙頁前景無額外延遲：落子確認至對手看到落子和新回合 ≤2 秒 | Acceptance Journey | FE-01 | 規格有單次可直接斷言的時間上限，無統計比例門檻。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1、US3 | BE-02、BE-04、FE-07 |
| FR-003 | US1 | DB-02、BE-03、FE-01 |
| FR-004 | US1 | BE-07、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-03、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、DB-13、DB-14、DB-15、DB-16 |
| FR-006 | US1 | BE-13、BE-14、BE-15、BE-16、BE-17、FE-01 |
| FR-007 | US1 | BE-04、BE-05 |
| FR-008 | US2、US3 | BE-19、BE-25、FE-06、BE-36 |
| FR-009 | US2 | DB-04、BE-20、FE-05 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、BE-22、BE-23、BE-24、BE-25、FE-05、BE-32、BE-33、BE-34、BE-35 |
| FR-011 | US1、US2、US3 | BE-06、DB-05、BE-21、BE-24、BE-25、FE-05、BE-36、FE-07 |
| FR-012 | US3 | BE-26、BE-27、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、FE-07 |
| FR-013 | US3 | BE-28、BE-29、BE-30、FE-07、FE-09 |
| FR-014 | US3 | BE-31、FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、FE-05、BE-26、BE-27、BE-32、BE-33、BE-34、BE-35、BE-36、FE-07 |
| FR-016 | US1、US2、US3 | DB-02、DB-03、BE-02、BE-03、BE-05、BE-06、BE-18、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、BE-19、BE-22、BE-23、BE-25、BE-27、BE-28、BE-32、BE-33、BE-34、BE-35 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-03 |
| SC-004 | US2、US3 | DB-05、BE-21、FE-05、BE-36、FE-07 |
| SC-005 | US3 | BE-26、BE-28、FE-07 |

- FR-005、FR-010、FR-016 及 SC-003 的格式、公開許可分支、時間精度、寫入歸因與並發去重由後端組驗證。前端驗證使用者看得到的鎖定及結果，當前玩家按鈕會擋住非法落子，且瀏覽器無法固定交易交錯。
- FR-017、FR-018、NFR-001、SC-002 由前端組驗證，因實際模式操作、視覺呈現及畫面同步延遲不能由 HTTP 斷言。SC-001 由前端旅程驗證七手直連四；後端組驗證其他勝負與重送。
- FR-005 在無期限事件時拒絕不改棋盤、手數及既定結果。合約 playMove 的重連條款要求拒絕命令時仍保存當時應有的獨立期限裁定；不得將兩者合成「整個房間不變」。

## 風險與未涵蓋

- **定時評估的干擾**。以 T+30 的相同操作及角色比較候選。HTTP 的 play、leave、sync 或 sendMessage 都須在回應前保存裁定，但既有參考的 online 排程每秒也會呼叫 assessRooms，前景輪詢及後續 sync 亦能補做。只固定 Clock、兩件事同時起跑或事後同步均不能識別寫入者。HTTP 案例仍保留傳輸、授權、狀態碼及保存結果。首次取證用 savedGame、moves、members 的 SELECT；聊天內容用 GET，來源見 research.md §3 及 listMessages。唯讀入口都不能取代執行命令。
- **獨立 Store 的歸因**。對兩席各別的到期者請求、在線席請求、另一人暫離及雙到期，play 和 leave 採用原角色雜湊、原 roomId、該手 gameId／回合及操作 UUID；在相同的真 MySQL 房鎖交易前提把時間固定於相同邊界。sync 使用原身分，區分可續期及已到期的兩種時鐘更新結果。直接呼叫 Store 時只有資料庫和該命令，首讀 savedGame 與 members；若命令只回拒絕但沒有保存應有結果，沒有排程或同步可補寫。Store 案例只能證明該 Store 輸入確實進入對應業務交易，HTTP 授權接線保留給原入口。OnlineRoomService 同名宣告可以接收授權，research.md §3 未證明可獨立建立帶完整交易、時鐘與接線的服務環境。OnlineRoom 的 evaluate、checkIn、play 或 resign 只能判斷記憶體結果，不證明授權及提交。createGame、addMove、addMember 不保留原命令授權、收據及狀態資格，不能取代正式准入或落子。
- **定時評估本身**。直接 Store assessRooms 在沒有 HTTP／BrowserContext 的情況可測到三種保存結果，之後首讀。若只等在線服務下一輪輪詢，先呼叫 sync 就可修復沒有排程的錯誤。參考排程宣告存在，但 online context 實際啟用與業務 Clock 接線、排程准時及獨立控制未經執行核對。既定旅程保留畫面及定時結果，不能推斷實際排程已運作。
- **發訊期限**。四種到期資料均以原角色 HTTP POST 驗證，原權限、合法訊息、時間、原棋步和序號均保留。GET messages 只證明訊息是否存在；savedGame 和 members 可以讀保存的結果與時間。沒有研究證據顯示可獨立隔離排程的 HTTP 環境，或可獨立呼叫且保留原發訊授權、訊息、收據及裁定提交的公開服務或 Store。因此首次讀到正確終態，仍不能排除排程先保存。發訊案例未證明由該 HTTP POST 自行提交裁定。若到期後會籍已不可讀，GET 的拒絕不能證明清單內容。
- **其他限度**。備援注入故障、真重啟耗時、跨裝置延遲、AI 既有策略細節與實作接線未驗證。規格與合約沒有固定完整錯誤文案，HTTP 以明示狀態碼和 code 配合可理解原因；UI 依畫面規劃原文。相同角色取得原操作收據的情況只保證冪等，不用收據當成最新房間狀態。
