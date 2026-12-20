# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`research.md`、`techstack.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 規格排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建房、準備及合法落子提供後續故事的前提。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 用已確認一手的對局檢查暫離和恢復。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用原房與座位，並結合原身分恢復和逾時狀態驗證訊息。 |

- 每案重新建資料。後續案例使用已驗證的入口建立前提。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` UI §3.3 O1/O5、§4–5 | US1 | 前端瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` UI §2、§3.3 O2、§4–5 | US1 | 前端瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` UI §3.3 O3、§4–5 | US2 | 前端瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` UI §3.3 O4、§4–5 | US3 | 前端瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` OpenAPI createRoom/joinRoom/markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` OpenAPI playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` OpenAPI syncRoom/leaveRoom、RoomSnapshot、共用說明 | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` OpenAPI sendMessage/listMessages、MessageList | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` DBML online_rooms、online_room_members、online_operation_receipts | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` DBML online_games、online_moves | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` DBML online_room_presence | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` DBML online_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 前端瀏覽器 | F1、F2、F3、F4 | 真後端、MySQL 與 Playwright Chromium | `npm --prefix connect-four/frontend run test:e2e` |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify` |

規劃中的 HTTP、瀏覽器及訊息入口在對應案例實作後可用。參考宣告及讀取摘錄確認介面形狀，實際執行能力由後續測試確認。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ---- | ---- |
| `OnlineRoomStore.registerRoom/joinRoom/ready`、`members/savedGame` | D1、D2 | 房間席位、棋局與重送提交錯誤。公開方法與唯讀摘錄見 research.md §3。 | Bearer 接線、HTTP 回應及畫面。 |
| `OnlineRoomStore.play/leave/sync/assessRooms`、`members/moves/savedGame` | D1、D2、D3 | 每個命令的資料交易及逾時歸因。前三個命令各須保留原角色、時間與資料前提；獨立評估由 `assessRooms` 執行。 | HTTP 接線、瀏覽器及實際定時觸發。 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 房碼、席位、準備、重送、HTTP 授權。 | 按鈕顯示及頁面資料隔離。 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 行棋限制、棋盤重力、終局結果、原收據。 | 較舊回應抵達後的畫面。 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 身分、暫停與續局、認輸、逾時回應、重啟。同步本身會確認在線或寫入裁定。 | 啟動 HTTP 時無排程干擾的保證。 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 訊息授權、送出、重送、唯讀排序與重啟保存。 | DOM 純文字呈現；來源沒有公開的訊息 Store 命令。 |

### 前端瀏覽器

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ---- | ---- |
| 模式選單、房間等候、七欄按鈕與回合提示 | F1、F2 | 准入、準備、畫面輪替、晚到狀態、終局與同步時間。 | 寫入的命令與背景工作之間的歸因。 |
| 「離開房間」、斷線與重整原頁 | F3 | 離房提示、鎖盤、原座位復原與結果。 | 精確歸因到個別伺服器交易。 |
| 聊天輸入及訊息清單 | F4 | 指定純文字、暱稱、錯誤與重整順序的呈現。 | 同時送出時資料交易的排序。 |

## 測試資料與環境

### 環境

- **隔離資料庫**：每例各自使用經 Flyway 初始化的 MySQL 8.4 `connect_four_test`。重啟情境只重啟 HTTP，保留該例資料庫。見 research.md §3–4。
- **時間**：後端以 `T0 = 2026-12-13T00:00:00Z` 起算。時間案例依下文推進，未指示時固定在 T0。瀏覽器一般驗收使用 8194／5194 及獨立 Chromium 情境。NFR 使用兩個前景頁、正常同步、無額外網路延遲和同一觀測時鐘。
- **交易隔離**：需要歸因的 Store 案例直接建構 `OnlineRoomStore(Connections)` 並使用 `OnlineTestEnvironment.connect()` 提供的隔離 MySQL。環境只啟動資料庫，無 HTTP context、瀏覽器或定時處理。research.md §3–4 與 `OnlineTestEnvironment.java` 證明建構路徑。只讀 `members/moves/savedGame` 在首次觀測前可用。
- **身分與資料**：小明、小華、小美各使用不同新分頁憑證，受保護 HTTP 請求使用自己的 Bearer。資料存取層用同一憑證的雜湊。房碼、房 ID、席位 ID、棋局 ID 取自建立或準備的回傳。資料層由呼叫端傳入的識別值用小明、小華、小美與房間的四個不同 UUID。每個新操作 `operationId` 用不同 UUID；重送沿用第一次的 UUID、目標及輸入。Store 各請求用對應標準化內容的雜湊。
- **先手**：資料庫及 HTTP 時間案例固定小明先手。瀏覽器七手案例使用實際回傳先手，稱為 P1；另一席稱為 P2。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層小明房 | 小明、尚有空席 | `registerRoom`，新 UUID、房碼 `K7M4PX`、小明的憑證雜湊與 T0。 | US1 DB-01 之後 |
| 資料層雙席 | 小明與小華 | 由資料層小明房用 `joinRoom`，房碼 `K7M4PX`、小華的 UUID、暱稱、雜湊及 T0。 | US1 DB-02 之後 |
| 資料層開局 | 小明先手、空盤 | 由資料層雙席在 T0 分別 `ready`，先手來源傳 0。 | US1 DB-03 之後 |
| 資料層一手 | 小明第 1 手在欄 1 底列 | 由資料層開局用小明的雜湊在 T0 `play` 第 1 手欄 1。 | US1 DB-04 之後 |
| HTTP 小明房 | 小明、尚有空席 | 以小明憑證 `POST /api/online/rooms`，`nickname="小明"`。 | US1 BE-01 之後 |
| HTTP 雙席 | 小明與小華 | 由 HTTP 小明房以小華憑證 `POST /api/online/rooms/join`，`nickname="小華"`，`code` 用小明生成之房碼。 | US1 BE-02 之後 |
| HTTP 開局 | 小明先手、空盤 | 由 HTTP 雙席在 T0 各用自己的憑證 `POST /api/online/rooms/{roomId}/ready`。 | US1 BE-06 之後 |
| HTTP 一手 | 小明第 1 手在欄 1 底列 | 由 HTTP 開局以小明憑證 `POST /api/online/rooms/{roomId}/moves`，`turnNumber=1,columnNumber=1`。 | US1 BE-07 之後 |
| 瀏覽器入房 | 小明房與小華、獨立分頁 | 小明由「線上雙人」填暱稱小明並點「建立房間」；小華由「線上雙人」填暱稱小華及該房碼並點「加入房間」。 | US1 FE-01 之後 |
| 瀏覽器開局 | 瀏覽器入房，雙方點了「準備」 | 由瀏覽器入房兩席依序點「準備」。 | US1 FE-01 之後 |
| HTTP 單則訊息 | 盤面已有第 1 手；小明的「早安」 | 由 HTTP 一手以小明憑證 `POST /api/online/rooms/{roomId}/messages`，`messageText="早安"`。 | US3 BE-27 之後 |

棋步的欄與列從 1 起算，列由底向上。棋盤矩陣由頂列向下。棋色採各該席 API 的 `assignedSeat`，不用暱稱推定棋色。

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

- 欄位「等於／為」按合約型別比對。棋盤、棋步與訊息清單逐項依序比對。兩方視角比對同房共用欄位，`youMemberId` 各比對自己的席位。
- 「不變」用輸入前的讀值逐欄位比對。記錄有「恰好」若干筆時，驗證數量與列出的每筆資料。字串逐 Unicode 碼位比較，畫面文案按原文字元比較。
- 「拒絕」驗明列出的 HTTP 狀態和 `code`，或公開 Store 回傳的拒絕與新增棋步等事實。沒有契約原文的錯誤內容只檢查顯示明確拒絕或提示。
- 「同時」為用共同起跑點提交，結果集合不預指定先取得房鎖者。若以不同開始／完成順序證明輸出，敘明每一事件。時間差用同一單調時鐘。

### US1 與朋友從建房玩到終局（開發順序 1）

#### DB-01 建房提交原席位

- **類型**：TDD Slice
- **介面／seam**：D1 / registerRoom
- **意圖**：防止建房回傳成功卻讀不回小明的席位。
- **前置條件**：環境「隔離資料庫」「時間」「身分與資料」。
- **輸入**：以小明的 UUID、雜湊及房間 UUID、房碼 K7M4PX、暱稱小明、新操作 UUID、請求雜湊及 T0 呼叫 `registerRoom`。
- **觀測通道**：回傳的 roomId、memberId；`members(roomId)`。
- **預期輸出**：roomId 與 memberId 為輸入識別值。席位清單恰好一名小明，準備為 false。
- **必須不變**：無，資料庫在建立前沒有該房。
- **預期 Red**：回傳成功但唯讀席位為空。
- **需求依據**：FR-001、FR-015

#### DB-02 同時加入只分配一個空席

- **類型**：TDD Slice
- **介面／seam**：D1 / joinRoom
- **意圖**：防止同時入房讓兩名訪客都取得唯一的空席。
- **前置條件**：Fixture「資料層小明房」。
- **輸入**：小華、小美同時各自用不同的 UUID、憑證雜湊與請求識別呼叫 `joinRoom`，房碼 K7M4PX、暱稱各為小華、小美、時間 T0。
- **觀測通道**：兩個操作回傳及 `members(roomId)`。
- **預期輸出**：恰好一個入房成功。席位清單恰好有小明及成功席。
- **必須不變**：小明原席位不變。
- **預期 Red**：兩個不同訪客均成功占用第二席。
- **需求依據**：FR-002、FR-016

#### DB-03 雙方重送準備只保留一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2 / ready、savedGame
- **意圖**：防止重送準備造成重建棋局。
- **前置條件**：Fixture「資料層雙席」。
- **輸入**：小明和小華各於 T0 用自身雜湊、各自新操作 UUID 與請求雜湊呼叫 `ready`，先手來源傳 0。小華以同一組輸入重送。
- **觀測通道**：首次與重送的回傳；`savedGame(roomId)`。
- **預期輸出**：小華兩次回傳與最後必讀的棋局 ID 相同。存檔以小明先手、零棋步、`in_progress`。
- **必須不變**：小華第一次開局的棋局 ID 與先手不變。
- **預期 Red**：重送取得不同棋局 ID。
- **需求依據**：FR-003、FR-015、FR-016

#### DB-04 同一手同時重送只提交一次

- **類型**：TDD Slice
- **介面／seam**：D1、D2 / play、moves
- **意圖**：防止同一次落子被提交兩次。
- **前置條件**：Fixture「資料層開局」。
- **輸入**：小明對本局同時呼叫 `play` 兩次，兩次完全相同：相同操作 UUID、請求雜湊、小明雜湊、T0、第 1 手、欄 1。
- **觀測通道**：兩次回傳與首讀 `moves(gameId)`。
- **預期輸出**：兩次均讀到原落點的一手；持久棋步恰好第 1 手欄 1，回合恰換到小華。
- **必須不變**：房及棋局 ID 不變。
- **預期 Red**：首讀出現超過一手。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-01 暱稱建房取得房碼

- **類型**：TDD Slice
- **介面／seam**：B1 / createRoom
- **意圖**：防止成功建房未交付可分享房碼。
- **前置條件**：環境「身分與資料」「隔離資料庫」。
- **輸入**：小明送 `POST /api/online/rooms`，body 為 `{"operationId":"本操作的UUID","nickname":"小明"}`。
- **觀測通道**：HTTP 原回應。
- **預期輸出**：201，room.id 為該房識別，room.code 為非空房碼，status 為 waiting，youMemberId 為小明。
- **必須不變**：無，房間尚未建立。
- **預期 Red**：201 但 room.code 空白。
- **需求依據**：FR-001、US1-1

#### BE-02 房碼入房保留原席

- **類型**：TDD Slice
- **介面／seam**：B1 / joinRoom
- **意圖**：防止持有相同房碼的訪客取得房主席位。
- **前置條件**：Fixture「HTTP 小明房」。
- **輸入**：小華送 `POST /api/online/rooms/join`，body 為 `{"operationId":"本操作的UUID","code":"小明的生成房碼","nickname":"小華"}`。
- **觀測通道**：加入回應。
- **預期輸出**：201，room.id 等於小明房 ID，兩席暱稱為小明、小華且 ID 相異，youMemberId 為小華。
- **必須不變**：小明的原席位不變。
- **預期 Red**：youMemberId 錯指小明。
- **需求依據**：FR-001、FR-011、US1-1

#### BE-03 同一加入命令同時重送取得一席

- **類型**：TDD Slice
- **介面／seam**：B1 / joinRoom
- **意圖**：防止同一位訪客的加入重送變成另一個席位。
- **前置條件**：Fixture「HTTP 小明房」。
- **輸入**：小華以相同憑證與 operationId 同時重送 `POST /api/online/rooms/join`，兩次 body 均為 `{"operationId":"本操作的UUID","code":"小明的生成房碼","nickname":"小華"}`。
- **觀測通道**：兩次 HTTP 回應與唯讀 `members(roomId)`。
- **預期輸出**：兩次 201，收據及小華 memberId 相同，席位清單恰好小明、小華。
- **必須不變**：小明原席位不變。
- **預期 Red**：第二次得到不同席位或與首次不同的操作結果。
- **需求依據**：FR-001、FR-002、FR-016

#### BE-04 第三位訪客房滿

- **類型**：TDD Slice
- **介面／seam**：B1 / joinRoom
- **意圖**：防止等候房把第三人加入。
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：小美送 `POST /api/online/rooms/join`，body 為 `{"operationId":"本操作的UUID","code":"小明的生成房碼","nickname":"小美"}`。
- **觀測通道**：加入回應；唯讀 `members(roomId)`。
- **預期輸出**：409 ROOM_FULL。
- **必須不變**：原小明、小華席位不變。
- **預期 Red**：小美收到 201。
- **需求依據**：FR-002、US1-2

#### BE-05 不存在的房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1 / joinRoom
- **意圖**：防止以不存在的房碼加入其他房間。
- **前置條件**：環境「隔離資料庫」，無任何房間。
- **輸入**：小美送 `POST /api/online/rooms/join`，body 為 `{"operationId":"本操作的UUID","code":"ABSENT","nickname":"小美"}`。
- **觀測通道**：加入回應。
- **預期輸出**：404 ROOM_NOT_FOUND。
- **必須不變**：無，沒有現存房。
- **預期 Red**：小美收到 201。
- **需求依據**：FR-002、US1-2

#### BE-06 第二席準備啟動一局

- **類型**：TDD Slice
- **介面／seam**：B1 / markReady
- **意圖**：防止一人準備直接開局。
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/ready`，body 為 `{"operationId":"本操作的UUID"}`。 小華送 `POST /api/online/rooms/{roomId}/ready`，body 為 `{"operationId":"本操作的UUID"}`。 小華以同一 body 重送。
- **觀測通道**：依序看三次 HTTP 回應。
- **預期輸出**：小明準備後 200、waiting、game=null；小華準備後 200、playing、6×7 空盤、moveCount=0、先手為小明；小華重送讀到同 game.id 與先手。
- **必須不變**：兩位席位 ID 在三次回應一致。
- **預期 Red**：第一次準備已出現棋局，第二次操作重送重建棋局。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 合法落子落到最低空格

- **類型**：TDD Slice
- **介面／seam**：B2 / playMove
- **意圖**：防止棋子落在底下仍有空位的列。
- **前置條件**：Fixture「HTTP 開局」。
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"本操作的UUID","gameId":"本局id","turnNumber":1,"columnNumber":1}`。
- **觀測通道**：HTTP 回應；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：200；room.game.lastMove 為第 1 手、欄 1、列 1、小明棋色；moveCount=1、turnNumber=2、currentMemberId 為小華，存檔恰好第 1 手欄 1。
- **必須不變**：棋局 ID 與先手不變。
- **預期 Red**：首手顯示列 2。
- **需求依據**：FR-004、FR-005

#### BE-08 拒絕錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2 / playMove
- **意圖**：防止非當值席的棋子被記錄。
- **前置條件**：Fixture「HTTP 開局」。
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"本操作的UUID","gameId":"本局id","turnNumber":1,"columnNumber":1}`。
- **觀測通道**：HTTP 回應；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：首次唯讀取得的既有棋步、先手、結果及勝方與送出前逐項相同。
- **預期 Red**：非當值席的棋子被記錄。
- **需求依據**：FR-005、US1-5

#### BE-09 拒絕錯誤手數

- **類型**：TDD Slice
- **介面／seam**：B2 / playMove
- **意圖**：防止舊手數覆寫已確認棋步。
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"本操作的UUID","gameId":"本局id","turnNumber":1,"columnNumber":2}`。
- **觀測通道**：HTTP 回應；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：首次唯讀取得的既有棋步、先手、結果及勝方與送出前逐項相同。
- **預期 Red**：舊手數覆寫已確認棋步。
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕越界欄

- **類型**：TDD Slice
- **介面／seam**：B2 / playMove
- **意圖**：防止錯誤欄取得成功回應。
- **前置條件**：Fixture「HTTP 開局」。
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"本操作的UUID","gameId":"本局id","turnNumber":1,"columnNumber":8}`。
- **觀測通道**：HTTP 回應；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：首次唯讀取得的既有棋步、先手、結果及勝方與送出前逐項相同。
- **預期 Red**：錯誤欄取得成功回應。
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2 / playMove
- **意圖**：防止已滿欄收到第 7 手。
- **前置條件**：Fixture「HTTP 開局」。 前六手交替下欄 3。
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"本操作的UUID","gameId":"本局id","turnNumber":7,"columnNumber":3}`。
- **觀測通道**：HTTP 回應；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：首次唯讀取得的既有棋步、先手、結果及勝方與送出前逐項相同。
- **預期 Red**：已滿欄收到第 7 手。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2 / playMove
- **意圖**：防止終局的棋步數變成 8。
- **前置條件**：Fixture「HTTP 開局」。 前七手交替下欄 1、2，最後一手小明直連四。
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"本操作的UUID","gameId":"本局id","turnNumber":8,"columnNumber":2}`。
- **觀測通道**：HTTP 回應；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：首次唯讀取得的既有棋步、先手、結果及勝方與送出前逐項相同。
- **預期 Red**：終局的棋步數變成 8。
- **需求依據**：FR-005、US1-5

#### BE-13 判定各方向連四

- **類型**：TDD Slice
- **介面／seam**：B2 / playMove
- **意圖**：防止棋局在指定終點得出錯誤結果。
- **前置條件**：Fixture「HTTP 開局」。
- **輸入**：各組重新建立 Fixture。依 P1、P2 交替，使用取得的本局 ID 與新操作 UUID，`turnNumber` 自 1 逐手遞增。`columnNumber` 依序為 [[1, 2, 1, 2, 1, 2, 1], [1, 1, 2, 2, 3, 3, 4], [1, 2, 2, 3, 7, 3, 3, 4, 7, 4, 6, 4, 4], [7, 6, 6, 5, 1, 5, 5, 4, 1, 4, 2, 4, 4]]。
- **觀測通道**：每手 HTTP 回應與最後的 唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：最終手以前 result 為 in_progress。第 7／7／13／13 手為 connect_four，小明獲勝。 最終手的 currentMemberId、turnNumber 都為 null。
- **必須不變**：棋局及兩位席位 ID 不變。
- **預期 Red**：最後手仍 in_progress，或其結果與該組指定終局不同。
- **需求依據**：FR-006、US1-6

#### BE-14 判定滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2 / playMove
- **意圖**：防止棋局在指定終點得出錯誤結果。
- **前置條件**：Fixture「HTTP 開局」。
- **輸入**：各組重新建立 Fixture。依 P1、P2 交替，使用取得的本局 ID 與新操作 UUID，`turnNumber` 自 1 逐手遞增。`columnNumber` 依序為 [[4, 2, 6, 5, 1, 1, 4, 2, 6, 6, 4, 1, 6, 2, 2, 7, 6, 1, 6, 5, 1, 5, 3, 7, 2, 1, 5, 4, 2, 3, 5, 4, 7, 7, 7, 7, 5, 3, 3, 4, 3, 3]]。
- **觀測通道**：每手 HTTP 回應與最後的 唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：最終手以前 result 為 in_progress。第 42 手為 draw，winnerMemberId=null。 最終手的 currentMemberId、turnNumber 都為 null。
- **必須不變**：棋局及兩位席位 ID 不變。
- **預期 Red**：最後手仍 in_progress，或其結果與該組指定終局不同。
- **需求依據**：FR-006、US1-6

#### BE-15 滿盤最後一手仍以連四優先

- **類型**：TDD Slice
- **介面／seam**：B2 / playMove
- **意圖**：防止棋局在指定終點得出錯誤結果。
- **前置條件**：Fixture「HTTP 開局」。
- **輸入**：各組重新建立 Fixture。依 P1、P2 交替，使用取得的本局 ID 與新操作 UUID，`turnNumber` 自 1 逐手遞增。`columnNumber` 依序為 [[7, 7, 7, 6, 2, 2, 5, 4, 5, 4, 6, 2, 1, 5, 3, 6, 1, 4, 4, 7, 2, 1, 1, 4, 2, 4, 6, 7, 5, 3, 6, 2, 1, 6, 1, 7, 3, 3, 3, 3, 5, 5]]。
- **觀測通道**：每手 HTTP 回應與最後的 唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：最終手以前 result 為 in_progress。第 42 手為 connect_four，小華獲勝。 最終手的 currentMemberId、turnNumber 都為 null。
- **必須不變**：棋局及兩位席位 ID 不變。
- **預期 Red**：最後手仍 in_progress，或其結果與該組指定終局不同。
- **需求依據**：FR-006、US1-6

#### BE-16 等候離房可補位且清除準備

- **類型**：TDD Slice
- **介面／seam**：B3 / leaveRoom
- **意圖**：防止離開等候房未釋出席位。
- **前置條件**：Fixture「HTTP 雙席」。 小明送 ready。
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"本操作的UUID"}`。 小美以原房碼加入。
- **觀測通道**：離房和加入回應；離房後立即讀 `members(roomId)`。
- **預期輸出**：離房 200，唯讀清單恰好是尚未準備的小明，小美加入 201，席位清單為小明、小美。
- **必須不變**：room.id、code 及小明席位 ID 不變。
- **預期 Red**：小華離開後，清單仍佔兩席。
- **需求依據**：FR-007、US1-7

#### BE-17 等候最後一席離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3 / leaveRoom
- **意圖**：防止空房的房碼能再加入。
- **前置條件**：Fixture「HTTP 小明房」。
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"本操作的UUID"}`。 原請求重送一次，小美再用原房碼加入。
- **觀測通道**：兩次離房回應和加入回應。
- **預期輸出**：兩次離房 200 回相同收據，重送 room=null。加入回 404 ROOM_NOT_FOUND。
- **必須不變**：第一次離房收據識別與結果不變。
- **預期 Red**：小美用同一房碼取得 201。
- **需求依據**：FR-002、FR-007、FR-016、US1-2、US1-7

#### BE-18 同操作識別更改目標或輸入遭拒

- **類型**：TDD Slice
- **介面／seam**：B1 / joinRoom
- **意圖**：防止在重送時改寫原入房命令。
- **前置條件**：Fixture「HTTP 雙席」。 保存小華加入時的 operationId。
- **輸入**：小華送 `POST /api/online/rooms/join`，body 為 `{"operationId":"小華原加入UUID","code":"小明生成房碼","nickname":"改名"}`。
- **觀測通道**：加入回應；`members(roomId)`。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：小華原成員 ID、暱稱及席位不變。
- **預期 Red**：成功回應並把小華改名。
- **需求依據**：FR-016

#### FE-01 雙頁建房通過七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2 / 房間和棋盤
- **意圖**：防止兩個獨立分頁無法走完同一局。
- **前置條件**：環境「身分與資料」的兩個新瀏覽器情境，首頁。
- **輸入**：
  1. 小明點「線上雙人」，輸入小明，點「建立房間」。小華在另一頁點「線上雙人」，輸入小華和小明的房碼，點「加入房間」。
  2. 兩頁各點「準備」。
  3. 從畫面識別先手 P1，依 P1/P2 輪流點欄 1/2，欄序 1、2、1、2、1、2、1。每手確認後才點下一手。
- **觀測通道**：兩個頁面的房碼、座位、棋盤、已確認手數、回合、結果和可用欄。
- **預期輸出**：
  1. 兩頁呈現同一房碼，呈現小明、小華與分開的席位。
  2. 兩頁顯示同一空盤，0 手；只有先手頁可落子。
  3. 每次同步之後兩頁手數、盤面與回合一致。第 7 手後 P1 在欄 1 由底往上第 1–4 列，P2 在欄 2 由底往上第 1–3 列。兩頁顯示 P1 勝出並停用所有欄位。
- **必須不變**：從入房起房碼及兩位玩家身分一致。
- **預期 Red**：第 7 手後，一頁沒有顯示勝方。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-6

#### FE-02 晚到舊快照保留新棋盤

- **類型**：TDD Slice
- **介面／seam**：F2 / 棋盤回合提示
- **意圖**：防止已確認的新局面被較小 revision 回退。
- **前置條件**：Fixture「瀏覽器開局」。
- **輸入**：保留一份落子前合法同步回應；P1 點欄 1，在 P2 首次顯示新棋步後讓該舊同步回應抵達 P2。
- **觀測通道**：P2 畫面的棋盤、手數、回合與欄位。
- **預期輸出**：P2 在收到舊快照後仍顯示欄 1 底列一顆棋、1 手、「輪到你了」。
- **必須不變**：舊回應抵達前已確認的新盤與回合不變。
- **預期 Red**：P2 退回空盤及0手。
- **需求依據**：FR-004、US1-4

#### FE-03 模式入口保有既有對戰

- **類型**：TDD Slice
- **介面／seam**：F1、F2 / 模式選單
- **意圖**：防止新增線上模式導致既有對戰入口失效。
- **前置條件**：環境「身分與資料」，各案例頁從首頁開始。
- **輸入**：一頁選「同機雙人」，依序點第 1、2 欄。另一頁選「人機對戰」，點第 1 欄，等電腦走棋。
- **觀測通道**：模式入口、棋盤、玩家與電腦席位、欄控制及回合。
- **預期輸出**：同機第一手與第二手分別顯示不同棋色，各落底列。人機頁顯示玩家與電腦；電腦行棋期間禁止落子，完成一手後可輪回玩家。
- **必須不變**：兩個模式維持各自的席位顯示。
- **預期 Red**：點「人機對戰」沒有棋盤或電腦回合可繼續。
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤顯示指定配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2 / 棋盤
- **意圖**：防止線上模式遺失指定的桌遊視覺。
- **前置條件**：Fixture「瀏覽器開局」。
- **輸入**：P1 點欄 1，P2 點欄 2。
- **觀測通道**：線上畫面的背景、棋子、字體及按鈕。
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C，字體家族為系統 sans-serif（UI §2 的字體清單）。各欄可用鍵盤聚焦。
- **必須不變**：同房兩席仍顯示。
- **預期 Red**：棋子失去紅色與黃色辨識。
- **需求依據**：FR-018、US1-8

#### FE-05 對手在兩秒內看到落子與新回合

- **類型**：TDD Slice
- **介面／seam**：F2 / 棋盤及已確認回合
- **意圖**：防止對手超過同步期限才看到新回合。
- **前置條件**：Fixture「瀏覽器開局」。 環境「時間」的本機前景條件。
- **輸入**：P1 點欄 1。
- **觀測通道**：同一單調時鐘記錄 P1 確認成功與 P2 首次同時顯示新棋步和新回合的時點。
- **預期輸出**：P2 在 P1 確認起算 2 秒內顯示欄 1 底列、1 手及「輪到你了」。
- **必須不變**：兩頁房與棋局身分一致。
- **預期 Red**：確認後超過 2 秒才同時顯示該手與新回合。
- **需求依據**：NFR-001、SC-002、US1-4

#### FE-06 顯示房滿與房碼無效

- **類型**：TDD Slice
- **介面／seam**：F1 / 加入房間
- **意圖**：防止入房失敗時不提示原因。
- **前置條件**：Fixture「瀏覽器入房」。 第三個獨立頁小美。
- **輸入**：小美從「線上雙人」分別以小明有效滿房房碼與不存在的 ABSENT 嘗試「加入房間」。
- **觀測通道**：小美入房表單下方。
- **預期輸出**：兩組分別顯示「房間已滿」與「找不到房間，或房碼已失效」。
- **必須不變**：小明與小華的原房及座位不變。
- **預期 Red**：滿房案例缺少「房間已滿」。
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局（開發順序 2）

#### DB-05 未逾期的同步更新原席最後在線

- **類型**：TDD Slice
- **介面／seam**：D3 / sync、members
- **意圖**：防止有效的同步未提交原席的在線時間。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。雙方最後在線為 T0。
- **輸入**：T0+4 秒，小華以自己的原雜湊、房 ID 和業務時鐘呼叫 `sync`。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：同步仍在進行中，首讀小華最後在線為 T0+4 秒。
- **必須不變**：小明最後在線為 T0，棋局 ID 與第 1 手棋步不變。
- **預期 Red**：小華同步後首讀的最後在線仍為 T0。
- **需求依據**：FR-010、FR-015

#### DB-06 獨立評估負責保存逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / assessRooms
- **意圖**：防止定時評估只算出逾時而沒有提交。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。時鐘在 T0+26 秒，小華先同步一次並讀取雙方最後在線時間；小明仍為 T0。
- **輸入**：時鐘推進至 T0+30 秒，直接呼叫 `assessRooms(clock)` 一次。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：首次唯讀得到 result=timeout，winner 是小華。
- **必須不變**：小明、小華的最後在線時間保持操作前原值；棋局 ID、先手及第 1 手欄 1 不變。
- **預期 Red**：首次唯讀仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 逾期方落子遭拒前保存逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / play、savedGame、members
- **意圖**：防止小明的 play 未在回傳前提交已生效的裁定。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。時鐘在 T0+26 秒，小華先同步一次並讀取雙方最後在線時間；小明仍為 T0。
- **輸入**：時鐘推進至 T0+30 秒，小明以自己的原雜湊、該房 ID 呼叫 `play`，帶新操作 UUID、請求雜湊、遊戲 ID、第 2 手、欄 2 與當前時間。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：落子遭拒；首次唯讀為 timeout，勝方小華。
- **必須不變**：小明、小華的最後在線時間保持操作前原值；棋局 ID、先手及第 1 手欄 1 不變。
- **預期 Red**：命令回傳時首讀仍是 in_progress 或保存的勝方錯誤。
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-08 當值在線方落子遭拒前保存逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / play、savedGame、members
- **意圖**：防止小華的 play 未在回傳前提交已生效的裁定。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。時鐘在 T0+26 秒，小華先同步一次並讀取雙方最後在線時間；小明仍為 T0。
- **輸入**：時鐘推進至 T0+30 秒，小華以自己的原雜湊、該房 ID 呼叫 `play`，帶新操作 UUID、請求雜湊、遊戲 ID、第 2 手、欄 2 與當前時間。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：落子遭拒；首次唯讀為 timeout，勝方小華。
- **必須不變**：小明、小華的最後在線時間保持操作前原值；棋局 ID、先手及第 1 手欄 1 不變。
- **預期 Red**：命令回傳時首讀仍是 in_progress 或保存的勝方錯誤。
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-09 逾期方離房遭拒前保存逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / leave、savedGame、members
- **意圖**：防止小明的 leave 未在回傳前提交已生效的裁定。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。時鐘在 T0+26 秒，小華先同步一次並讀取雙方最後在線時間；小明仍為 T0。
- **輸入**：時鐘推進至 T0+30 秒，小明以自己的原雜湊、該房 ID 呼叫 `leave`，帶新操作 UUID、請求雜湊與同一時鐘。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：離房遭拒；首次唯讀為 timeout，勝方小華，兩席仍保留。
- **必須不變**：小明、小華的最後在線時間保持操作前原值；棋局 ID、先手及第 1 手欄 1 不變。
- **預期 Red**：命令回傳時首讀仍是 in_progress 或保存的勝方錯誤。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-10 在線方正好到期點離房先處理逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / leave、savedGame
- **意圖**：防止在線方離開時讓已到期玩家得到認輸勝。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。時鐘在 T0+26 秒，小華先同步一次並讀取雙方最後在線時間；小明仍為 T0。
- **輸入**：時鐘推進至 T0+30 秒，小華用原雜湊、新操作 UUID、請求雜湊、房 ID 及同一時鐘呼叫 `leave`。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：小華正常離開；首次唯讀為 timeout，勝方小華。
- **必須不變**：已保存第 1 手欄 1、棋局 ID 和先手不變；仍可讀的小明最後在線為 T0。
- **預期 Red**：首次唯讀為 resignation、勝方小明。
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### DB-11 逾期方同步提交裁定且不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / sync、savedGame、members
- **意圖**：防止小明的 sync 未在回傳前提交已生效的裁定。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。時鐘在 T0+26 秒，小華先同步一次並讀取雙方最後在線時間；小明仍為 T0。
- **輸入**：時鐘推進至 T0+30 秒，小明以自己的原雜湊、該房 ID 呼叫 `sync`，帶同一時鐘。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：小明取得既有房間的唯讀終局；首次唯讀為 timeout，勝方小華。
- **必須不變**：小明、小華的最後在線時間保持操作前原值；棋局 ID、先手及第 1 手欄 1 不變。
- **預期 Red**：命令回傳時首讀仍是 in_progress 或保存的勝方錯誤。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 到期一方等待另一方且不可續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / sync、savedGame、members
- **意圖**：防止已逾期的同步把等待中的原席恢復為在線。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。小華在 T0+1 秒以原雜湊同步一次。小明最後在線為 T0，小華為 T0+1 秒。
- **輸入**：時鐘推進至 T0+30 秒，小明以原雜湊及房 ID 呼叫 `sync` 一次。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：同步可觀察等待、未終局。首次唯讀棋局仍為 in_progress，勝方為空，小明最後在線為 T0。
- **必須不變**：小明、小華的最後在線時間保持操作前原值；棋局 ID、先手及第 1 手欄 1 不變。
- **預期 Red**：小明的最後在線時間被續為 T0+30 秒。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### DB-13 未逾期原席同步返回後獲勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / sync、savedGame、members
- **意圖**：防止還有期限的離線對手返回後未提交勝負。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。小華在 T0+1 秒以原雜湊同步一次。小明最後在線為 T0，小華為 T0+1 秒。
- **輸入**：時鐘推進至 T0+30 秒，由小華以原雜湊及房 ID 呼叫 `sync` 一次。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：首次唯讀為 timeout，勝方小華。小華最後在線為 T0+30 秒。
- **必須不變**：小明最後在線為 T0，棋局 ID、先手、第 1 手欄 1 不變。
- **預期 Red**：小華合法返回後首讀仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 雙方到期時同步提交作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / sync、savedGame、members
- **意圖**：防止小華的 sync 未在回傳前提交已生效的裁定。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。小華在 T0+1 秒以原雜湊同步一次。小明最後在線為 T0，小華為 T0+1 秒。
- **輸入**：時鐘推進至 T0+31 秒，小華以自己的原雜湊、該房 ID 呼叫 `sync`，帶同一時鐘。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：同步可讀作廢。首次唯讀為 void，勝方為空。
- **必須不變**：小明、小華的最後在線時間保持操作前原值；棋局 ID、先手及第 1 手欄 1 不變。
- **預期 Red**：命令回傳時首讀仍是 in_progress 或保存的勝方錯誤。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 雙方到期時落子遭拒前保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / play、savedGame、members
- **意圖**：防止小華的 play 未在回傳前提交已生效的裁定。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。小華在 T0+1 秒以原雜湊同步一次。小明最後在線為 T0，小華為 T0+1 秒。
- **輸入**：時鐘推進至 T0+31 秒，小華以自己的原雜湊、該房 ID 呼叫 `play`，帶新操作 UUID、請求雜湊、遊戲 ID、第 2 手、欄 2 與當前時間。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：落子遭拒。首次唯讀為 void，勝方為空。
- **必須不變**：小明、小華的最後在線時間保持操作前原值；棋局 ID、先手及第 1 手欄 1 不變。
- **預期 Red**：命令回傳時首讀仍是 in_progress 或保存的勝方錯誤。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 雙方到期時離房遭拒前保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / leave、savedGame、members
- **意圖**：防止小華的 leave 未在回傳前提交已生效的裁定。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。小華在 T0+1 秒以原雜湊同步一次。小明最後在線為 T0，小華為 T0+1 秒。
- **輸入**：時鐘推進至 T0+31 秒，小華以自己的原雜湊、該房 ID 呼叫 `leave`，帶新操作 UUID、請求雜湊與同一時鐘。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：離房遭拒。首次唯讀為 void，勝方為空。
- **必須不變**：小明、小華的最後在線時間保持操作前原值；棋局 ID、先手及第 1 手欄 1 不變。
- **預期 Red**：命令回傳時首讀仍是 in_progress 或保存的勝方錯誤。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-17 單方到期而另一方暫離時落子不結算

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / play、savedGame、members
- **意圖**：防止未逾期的暫離方落子被誤當成返回。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。小華在 T0+1 秒以原雜湊同步一次。小明最後在線為 T0，小華為 T0+1 秒。
- **輸入**：時鐘推進至 T0+30 秒，小華以原雜湊、房及棋局 ID、第 2 手、欄 2、新操作 UUID、請求雜湊與當前時間呼叫 `play`。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：落子遭拒，首次唯讀仍 in_progress，無勝方。
- **必須不變**：小明、小華的最後在線時間保持操作前原值；棋局 ID、先手及第 1 手欄 1 不變。
- **預期 Red**：首讀出現小華較新的最後在線時間或 timeout 勝負。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### DB-18 未到期且暫停時主動離開屬認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / leave、savedGame、members
- **意圖**：防止把有資格的離開動作當成續期。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。雙方最後在線為 T0。
- **輸入**：時鐘推進至 T0+5 秒，小明以原雜湊、房 ID、新操作 UUID、請求雜湊與同一時鐘呼叫 `leave`。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：離房成功，首讀為 resignation，勝方小華。
- **必須不變**：小華最後在線仍 T0，第 1 手棋步不變。
- **預期 Red**：小明離房後首讀仍在等待重連。
- **需求依據**：FR-008、FR-010、FR-015、US2-1

#### DB-19 合法落子不重設自己的期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3 / play、members
- **意圖**：防止當值玩家落子造成最後在線續期。
- **前置條件**：Fixture「資料層一手」。 環境「交易隔離」。雙方最後在線為 T0。
- **輸入**：時鐘推進至 T0+4 秒，由小華以原雜湊、房及棋局 ID、第 2 手、欄 2、新操作 UUID、請求雜湊與當前時間呼叫 `play`。
- **觀測通道**：命令回傳或公開拒絕；在任何其他命令前，以 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)` 首次唯讀。
- **預期輸出**：合法落子成功，首讀保存第 2 手欄 2。
- **必須不變**：兩位的最後在線時間仍 T0。
- **預期 Red**：雖然落子成功，首讀小華最後在線錯成 T0+4 秒。
- **需求依據**：FR-005、FR-010

#### BE-19 在 5 秒門檻才標記暫離

- **類型**：TDD Slice
- **介面／seam**：B3 / syncRoom
- **意圖**：防止未滿 5 秒就暫停對局。
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：各組獨立房，小華在 T0+4.999999 秒及 T0+5 秒分別送 `POST /api/online/rooms/{roomId}/sync`。小明不再同步。
- **觀測通道**：同步回應及立即唯讀 `members/savedGame` 的時點與狀態。
- **預期輸出**：兩組均 200；第一組小明 presence=online 且 playing，第二組小明 presence=away 且 paused。
- **必須不變**：棋步恰好第 1 手欄 1，原席位不變。
- **預期 Red**：未滿 5 秒已回 paused，或恰滿 5 秒仍 playing。
- **需求依據**：FR-009、US2-2

#### BE-20 仍在線的小華在暫停期間不能落子

- **類型**：TDD Slice
- **介面／seam**：B2 / playMove
- **意圖**：防止當值且在線的玩家越過暫停。
- **前置條件**：Fixture「HTTP 一手」。 T0+5 秒小華送 `POST /api/online/rooms/{roomId}/sync` 確認 paused。
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"本操作的UUID","gameId":"本局id","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：拒絕回應與唯讀 唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：409 GAME_PAUSED。
- **必須不變**：首次唯讀取得的既有棋步、先手、結果及勝方與送出前逐項相同。
- **預期 Red**：暫停時保存小華的第 2 手。
- **需求依據**：FR-005、FR-009、US2-2

#### BE-21 期限內服務重啟回原席原盤

- **類型**：TDD Slice
- **介面／seam**：B3 / syncRoom
- **意圖**：防止重啟後遺失確認棋步或重連資格。
- **前置條件**：Fixture「HTTP 一手」。 小華在 T0+26 秒帶原憑證同步。保留原資料庫，重啟 HTTP 服務。
- **輸入**：T0+29.999999 秒小明帶原憑證送 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：同步回應及立即唯讀 `members/savedGame` 的時點與狀態。
- **預期輸出**：200，同一 room.id、youMemberId、game.id；playing，原第 1 手仍為欄 1 底列，turnNumber=2，currentMemberId 小華，result=in_progress。
- **必須不變**：棋局識別、原席、已確認棋步與棋色相同。
- **預期 Red**：重啟後小明被當作無權訪客或盤面回空盤。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-22 知道房碼的外人無法同步原席

- **類型**：TDD Slice
- **介面／seam**：B3 / syncRoom
- **意圖**：防止持有房碼或房 ID 的外人冒用原席。
- **前置條件**：Fixture「HTTP 一手」。 小美取得房碼與房 ID，且沒有任何原席憑證。
- **輸入**：小美用自己的憑證送 `POST /api/online/rooms/{roomId}/sync`，roomId 為原房。
- **觀測通道**：拒絕回應；`members(roomId)`。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含房間快照。
- **必須不變**：兩名玩家的成員 ID 與最後在線不變。
- **預期 Red**：小美收到 200 搭配舊席 youMemberId。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-23 正常對局主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3 / leaveRoom
- **意圖**：防止主動離開後對手仍無勝負。
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"本操作的UUID"}`。 重送同一請求，之後由小華重新同步。
- **觀測通道**：兩次離開回應、小華同步回應及 唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：兩次離房 200 且同收據，首讀及小華同步均為 resignation、小華勝、終局 turnNumber=null。
- **必須不變**：第 1 手的位置、房 ID 與棋局 ID 不變。
- **預期 Red**：主動離開後仍 in_progress。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-24 本來在線的勝方於逾時點提交合法下一手也遭拒

- **類型**：TDD Slice
- **介面／seam**：B2 / playMove
- **意圖**：防止伺服器收下已逾時對局的下一手。
- **前置條件**：Fixture「HTTP 一手」。 小華在 T0+26 秒同步，小明無續期。
- **輸入**：T0+30 秒小華送 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"本操作的UUID","gameId":"本局id","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：落子回應與直接唯讀 `savedGame(roomId)`，其間不請求同步。
- **預期輸出**：落子遭拒，首讀保存 timeout、小華獲勝，仍 1 手。
- **必須不變**：已確認第 1 手、房 ID、棋局 ID 不變。
- **預期 Red**：200 且存入第 2 手。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-25 原到期席位可讀後續勝負且期限不變

- **類型**：TDD Slice
- **介面／seam**：B3 / syncRoom
- **意圖**：防止過期原席的重送改寫終局。
- **前置條件**：Fixture「HTTP 一手」。 小華於 T0+1 秒同步，小明無續期。
- **輸入**：小明在 T0+30 秒同步；小華於 T0+30 秒接著同步；小明於 T0+31 秒再同步。
- **觀測通道**：各次同步回應及 `members(roomId)`。
- **預期輸出**：小明首次 200、paused、canAct=false。小華返回後 200、finished、timeout、小華勝。小明再讀 200、仍為相同勝負且 canAct=false。
- **必須不變**：小明最後在線始終 T0；棋步不變。
- **預期 Red**：小明再送同步取得操作資格或改變勝方。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-26 兩席同時到期維持作廢

- **類型**：TDD Slice
- **介面／seam**：B3 / syncRoom
- **意圖**：防止逾期原席的同步誤判為在線勝方。
- **前置條件**：Fixture「HTTP 一手」。 兩席最後在線均 T0。
- **輸入**：雙方在 T0+30 秒依序同步兩次。
- **觀測通道**：各次同步回應及直接唯讀 `savedGame(roomId)`。
- **預期輸出**：兩人均 200、finished、void、winnerMemberId=null、canAct=false。
- **必須不變**：雙方最後在線與第 1 手棋步不變。
- **預期 Red**：任一回應為 timeout 且有勝方。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### FE-07 雙頁一手後可暫離、續局或接受逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3 / 斷線與重新整理
- **意圖**：防止原分頁暫離後無法取得正確對局狀態。
- **前置條件**：Fixture「瀏覽器開局」。 依返回與逾時兩組獨立建立。
- **輸入**：
  1. P1 點欄 1，讓 P2 完成同步。
  2. 隔離 P1 的連線。P2 維持同步，控制至 P1 最後在線的 T+5 秒。
  3. 返回組於 P1 的 T+20 秒恢復網路並重整原頁；逾時組保留 P1 離線至 T+30 秒且 P2 繼續同步。
- **觀測通道**：兩頁的房碼、席位、棋盤、手數、回合及結果。逾時時看仍在線的 P2，P1 復網只讀相同結果。
- **預期輸出**：
  1. 兩頁均顯示欄 1 底列有 P1 棋子、已確認 1 手；輪到 P2。
  2. P2 顯示「等待重連」，無落子欄可用。
  3. 返回組原 P1 席位、盤面、手數一致，P2 再可落子。逾時組顯示 P2 勝利及對手重連逾時，兩頁鎖住所有欄。
- **必須不變**：兩組的房碼與已確認一手保持相同。
- **預期 Red**：返回組重整後顯示空盤或錯誤席位。
- **需求依據**：FR-004、FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 兩人對局時確認離開顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F3 / 離開房間
- **意圖**：防止認輸後對手畫面仍可落子。
- **前置條件**：Fixture「瀏覽器開局」。
- **輸入**：小明點「離開房間」後確認「離開將判為認輸」。
- **觀測通道**：小華畫面結果與所有欄位。
- **預期輸出**：小華頁顯示「小華獲勝。小明已認輸」，全部欄位停用。
- **必須不變**：空盤維持 0 手。
- **預期 Red**：小華頁仍顯示正常回合並可選欄。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

#### BE-27 合法訊息送達並有順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4 / sendMessage、listMessages
- **意圖**：防止成功的聊天室請求沒有留下可讀訊息。
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"本操作的UUID","messageText":"早安"}`。
- **觀測通道**：命令回應與雙方原憑證各送 `GET /api/online/rooms/{roomId}/messages` 的結果；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：200，雙方 `messages` 恰好一筆 sequenceNumber=1、senderMemberId 為小明、nickname=小明、messageText=早安。
- **必須不變**：首次唯讀取得的既有棋步、先手、結果及勝方與送出前逐項相同。
- **預期 Red**：200 但小華清單為空。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-28 房外不能讀訊息

- **類型**：TDD Slice
- **介面／seam**：B4 / listMessages
- **意圖**：防止小美讀到「早安」。
- **前置條件**：Fixture「HTTP 單則訊息」。
- **輸入**：小美用原分頁身分送 `GET /api/online/rooms/{roomId}/messages`。
- **觀測通道**：命令回應與雙方原憑證各送 `GET /api/online/rooms/{roomId}/messages` 的結果；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含房間或訊息。
- **必須不變**：原列表仍恰好 1 筆「早安」，順序、作者、棋步、回合不變。
- **預期 Red**：小美讀到「早安」。
- **需求依據**：FR-013、US3-2、SC-005

#### BE-29 房外不能寫訊息

- **類型**：TDD Slice
- **介面／seam**：B4 / sendMessage
- **意圖**：防止小美寫入的「你好」出現在列表。
- **前置條件**：Fixture「HTTP 單則訊息」。
- **輸入**：小美送 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"本操作的UUID","messageText":"你好"}`。
- **觀測通道**：命令回應與雙方原憑證各送 `GET /api/online/rooms/{roomId}/messages` 的結果；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含房間或訊息。
- **必須不變**：原列表仍恰好 1 筆「早安」，順序、作者、棋步、回合不變。
- **預期 Red**：小美寫入的「你好」出現在列表。
- **需求依據**：FR-013、US3-2、SC-005

#### BE-30 純空白拒絕

- **類型**：TDD Slice
- **介面／seam**：B4 / sendMessage
- **意圖**：防止純空白成為第二筆。
- **前置條件**：Fixture「HTTP 單則訊息」。
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"本操作的UUID","messageText":"  "}`。
- **觀測通道**：命令回應與雙方原憑證各送 `GET /api/online/rooms/{roomId}/messages` 的結果；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：原列表仍恰好 1 筆「早安」，順序、作者、棋步、回合不變。
- **預期 Red**：純空白成為第二筆。
- **需求依據**：FR-013、US3-2

#### BE-31 101 碼位拒絕

- **類型**：TDD Slice
- **介面／seam**：B4 / sendMessage
- **意圖**：防止101 碼位的訊息成為第二筆。
- **前置條件**：Fixture「HTTP 單則訊息」。
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/messages`，`operationId` 為新 UUID，`messageText` 為 101 個「🙂」組成的單一字串。
- **觀測通道**：命令回應與雙方原憑證各送 `GET /api/online/rooms/{roomId}/messages` 的結果；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：原列表仍恰好 1 筆「早安」，順序、作者、棋步、回合不變。
- **預期 Red**：101 碼位的訊息成為第二筆。
- **需求依據**：FR-013、US3-2

#### BE-32 99 與 100 Unicode 碼位都接受

- **類型**：TDD Slice
- **介面／seam**：B4、D4 / sendMessage、listMessages
- **意圖**：防止合約上限以 UTF-16 單元數計算。
- **前置條件**：Fixture「HTTP 單則訊息」。 兩組獨立重建。
- **輸入**：小華分別向 `POST /api/online/rooms/{roomId}/messages` 送新 operationId、messageText 為 99 個與 100 個「🙂」的單一字串。
- **觀測通道**：命令回應與雙方原憑證各送 `GET /api/online/rooms/{roomId}/messages` 的結果；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：兩組都 200，列表第二筆原樣為相應 Unicode 碼位序列。
- **必須不變**：兩組中原第一筆「早安」及棋步不變。
- **預期 Red**：99 或 100 個「🙂」得到超長拒絕。
- **需求依據**：FR-012、FR-013

#### BE-33 相同訊息請求同時重送只新增一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4 / sendMessage、listMessages
- **意圖**：防止同操作 ID 送出兩條相同訊息。
- **前置條件**：Fixture「HTTP 單則訊息」。
- **輸入**：小華同時兩次送 `POST /api/online/rooms/{roomId}/messages`，兩次 body 都是 `{"operationId":"本操作的UUID","messageText":"換你了"}`，使用同一 operationId。
- **觀測通道**：命令回應與雙方原憑證各送 `GET /api/online/rooms/{roomId}/messages` 的結果；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：兩次 200，receipt.message 完全相同；新列表恰好新增一筆 sequenceNumber=2、nickname=小華、messageText=換你了。
- **必須不變**：原第一筆與棋步不變。
- **預期 Red**：列表多出兩筆「換你了」。
- **需求依據**：FR-012、FR-015、FR-016

#### BE-34 不同成員同時送出維持單一一致排序

- **類型**：TDD Slice
- **介面／seam**：B4、D4 / sendMessage、listMessages
- **意圖**：防止不同訊息取得相同房內順序。
- **前置條件**：Fixture「HTTP 單則訊息」。
- **輸入**：小明與小華同時送 `POST /api/online/rooms/{roomId}/messages`，body 各為 `{"operationId":"本操作的UUID","messageText":"第一列"}` 與 `{"operationId":"本操作的UUID","messageText":"第二列"}`，使用不同 operationId。
- **觀測通道**：命令回應與雙方原憑證各送 `GET /api/online/rooms/{roomId}/messages` 的結果；唯讀 `savedGame(roomId)` 的棋步、結果與勝方。
- **預期輸出**：兩次 200；兩席讀到相同順序，新增兩項一一對應兩份收據的 sequenceNumber 2、3；各自暱稱與文字對應輸入。
- **必須不變**：原第一筆與棋步不變。
- **預期 Red**：兩筆不同訊息得到同一 sequenceNumber。
- **需求依據**：FR-012、FR-015、FR-016

#### BE-35 服務重啟保有已確認聊天順序

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4 / syncRoom、listMessages
- **意圖**：防止重啟後同一房只讀到最新一筆訊息。
- **前置條件**：Fixture「HTTP 單則訊息」。 由小華送出「換你了」成功。
- **輸入**：保留資料庫重啟 HTTP；在 T0+4 秒以小明原憑證先同步，再以兩人身分送 `GET /api/online/rooms/{roomId}/messages`。
- **觀測通道**：同步回應、原席位及兩份訊息清單。
- **預期輸出**：200，小明的 room.id、youMemberId、game.id 保持原值，盤面有第 1 手欄 1；兩人依序讀到「早安」「換你了」及原作者。
- **必須不變**：原盤、手數、兩名席位與訊息序號一致。
- **預期 Red**：重啟後只剩「換你了」。
- **需求依據**：FR-011、FR-012、FR-015、SC-004

#### BE-36 有效訊息不替發訊者續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4 / sendMessage、members
- **意圖**：防止正常聊天更新發訊者最後在線時間。
- **前置條件**：Fixture「HTTP 單則訊息」。 兩人最後在線均 T0。
- **輸入**：T0+4 秒小華送 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"本操作的UUID","messageText":"換你了"}`。
- **觀測通道**：HTTP 回應及立即直接唯讀 `members(roomId)`；再查兩位的 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：200，第二筆為小華的「換你了」。
- **必須不變**：兩席最後在線皆仍 T0，第 1 手棋步與回合不變。
- **預期 Red**：小華雖成功送訊息，最後在線卻變成 T0+4 秒。
- **需求依據**：FR-010、FR-012

#### BE-37 逾期方有效聊天遭拒且同步可見逾時

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4 / sendMessage、savedGame、members
- **意圖**：防止聊天與到期並存時保存錯誤結果。
- **前置條件**：Fixture「HTTP 單則訊息」。 小華在 T0+26 秒成功同步。
- **輸入**：時鐘推進到 T0+30 秒。小明送 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"本操作的UUID","messageText":"換你了"}`。
- **觀測通道**：命令 HTTP 回應；無其他使用者請求下立即唯讀 `savedGame(roomId)`、`members(roomId)`；再由有權原成員唯讀 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：403 RECONNECT_EXPIRED，其後首讀 timeout、小華勝，訊息仍只有「早安」。
- **必須不變**：原兩席最後在線、棋步、手數及訊息清單不變。
- **預期 Red**：首讀仍 in_progress 或多出未准許的訊息。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-38 在線方聊天和逾期裁定都應保存

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4 / sendMessage、savedGame、members
- **意圖**：防止聊天與到期並存時保存錯誤結果。
- **前置條件**：Fixture「HTTP 單則訊息」。 小華在 T0+26 秒成功同步。
- **輸入**：時鐘推進到 T0+30 秒。小華送 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"本操作的UUID","messageText":"換你了"}`。
- **觀測通道**：命令 HTTP 回應；無其他使用者請求下立即唯讀 `savedGame(roomId)`、`members(roomId)`；再由有權原成員唯讀 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：200，其後首讀 timeout、小華勝。訊息依序為「早安」「換你了」。
- **必須不變**：原兩席最後在線、棋步、手數及第一筆訊息不變。
- **預期 Red**：出現訊息但首讀仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-39 雙方到期後聊天遭拒並可讀作廢

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4 / sendMessage、savedGame、members
- **意圖**：防止聊天與到期並存時保存錯誤結果。
- **前置條件**：Fixture「HTTP 單則訊息」。 小華在 T0+1 秒成功同步。
- **輸入**：時鐘推進到 T0+31 秒。小華送 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"本操作的UUID","messageText":"換你了"}`。
- **觀測通道**：命令 HTTP 回應；無其他使用者請求下立即唯讀 `savedGame(roomId)`、`members(roomId)`；再由有權原成員唯讀 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：403 RECONNECT_EXPIRED，其後首讀 void、勝方為空，訊息仍只有「早安」。
- **必須不變**：原兩席最後在線、棋步、手數及訊息清單不變。
- **預期 Red**：首讀未作廢或多出「換你了」。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-40 暫離且仍有期限的成員聊天維持等待

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4 / sendMessage、savedGame、members
- **意圖**：防止聊天與到期並存時保存錯誤結果。
- **前置條件**：Fixture「HTTP 單則訊息」。 小華在 T0+1 秒成功同步。
- **輸入**：時鐘推進到 T0+30 秒。小華送 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"本操作的UUID","messageText":"換你了"}`。
- **觀測通道**：命令 HTTP 回應；無其他使用者請求下立即唯讀 `savedGame(roomId)`、`members(roomId)`；再由有權原成員唯讀 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：200，訊息依序為「早安」「換你了」；首讀仍 in_progress 且無勝方。
- **必須不變**：原兩席最後在線、棋步、手數及第一筆訊息不變。
- **預期 Red**：小華發訊後被誤判已返回、期限被延長。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### FE-09 兩席交換訊息後重整仍有同樣順序

- **類型**：Acceptance Journey
- **介面／seam**：F4 / 聊天及原頁重整
- **意圖**：防止重整讓房內訊息丟失或把房外人當成成員。
- **前置條件**：Fixture「瀏覽器開局」。 第三個獨立情境小美知道房碼，P1 已於第 1 欄先下一手。
- **輸入**：
  1. 小明送出「早安」，待兩頁看到後小華再送「換你了」。
  2. 小華重新整理原頁。
  3. 小美在第三個獨立瀏覽器情境用自己的憑證請求該房的訊息資源，先 GET 再 POST，body 用新 operationId 與 messageText「你好」。
- **觀測通道**：兩位玩家的聊天、盤面、回合，小美情境收到的訊息端點回應。
- **預期輸出**：
  1. 兩頁依序顯示小明「早安」和小華「換你了」，雙方盤面與回合維持。
  2. 小華回到同房同席，仍可看到相同兩筆與順序，棋步、手數、回合仍一致。
  3. 小美兩次皆收到 403 ROOM_FORBIDDEN，回應不含該房任何訊息，兩位玩家仍只看到原有兩筆。
- **必須不變**：原棋步與回合不變，小美嘗試讀寫前的原訊息順序與內容不變。
- **預期 Red**：重整後兩筆訊息被顛倒或無法讀回原盤。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-10 有標記符號的聊天以純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4 / 聊天清單
- **意圖**：防止把聊天輸入當成畫面標記。
- **前置條件**：Fixture「瀏覽器入房」。
- **輸入**：小明在聊天室填入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華訊息清單文字及訊息內容中的元素。
- **預期輸出**：小華看到原字串 `<b>將軍</b>`，訊息內容無由輸入產生的粗體標記元素。
- **必須不變**：小明、小華原席位不變。
- **預期 Red**：小華只看到加粗的「將軍」，未看到原符號。
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機無額外延遲時對手 2 秒內看到新手與回合 | TDD Slice | FE-05 | 規格為單次可直接斷言的時間上限。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、BE-03、FE-01 |
| FR-002 | US1 | DB-02、BE-03、BE-04、BE-05、BE-17、FE-06 |
| FR-003 | US1 | DB-03、BE-06、FE-01 |
| FR-004 | US1、US2 | BE-07、FE-01、FE-02、FE-07 |
| FR-005 | US1、US2 | DB-04、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、DB-07、DB-08、DB-19、BE-20、BE-24 |
| FR-006 | US1 | BE-13、BE-14、BE-15、FE-01 |
| FR-007 | US1 | BE-16、BE-17 |
| FR-008 | US2 | DB-10、DB-18、BE-23、FE-08 |
| FR-009 | US2 | DB-12、DB-17、BE-19、BE-20、FE-07 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-21、BE-24、BE-25、BE-26、FE-07、BE-36、BE-37、BE-38、BE-39、BE-40 |
| FR-011 | US1、US2、US3 | BE-02、BE-21、BE-22、FE-07、BE-35 |
| FR-012 | US3 | BE-27、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、FE-09 |
| FR-013 | US3 | BE-28、BE-29、BE-30、BE-31、BE-32、FE-09 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-21、BE-23、BE-25、BE-26、FE-07、BE-27、BE-33、BE-34、BE-35、BE-37、BE-38、BE-39、BE-40、FE-09 |
| FR-016 | US1、US2、US3 | DB-02、DB-03、DB-04、BE-03、BE-06、BE-17、BE-18、BE-22、BE-23、BE-25、BE-26、BE-33、BE-34 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | DB-04 |
| SC-004 | US3 | BE-35、FE-09 |
| SC-005 | US3 | BE-27、BE-28、BE-29、FE-09 |

- FR-006 的各方向、滿盤和局及最後一手優先次序由後端固定棋序查核，前端旅程查七手直連四。FR-007 由後端涵蓋席位與房碼，前端旅程使用正常准入。FR-016 的交易競爭、實際授權和操作收據由後端驗證，前端用房內可見結果驗證正常流程。
- FR-017、FR-018、FR-014 由前端直接觀測遊戲入口、樣式與 DOM，後端無對應呈現。NFR-001、SC-002 的兩秒包含實際畫面顯示，單獨的 HTTP 回應無法證明。
- FR-005／SC-003 的精確棋步、滿欄、授權拒絕與去重由後端驗證；前端查使用者是否只能在可操作回合落子。FR-017 的相容性範圍見下節。
- FR-010 的規格結果與命令前後的歸因能力分開記錄，見下節。

## 風險與未涵蓋

- **時間與副作用依據**。FR-010 與 REST 共用合約在到達 30 秒時要求先處理當時有效的逾時狀態，並於同一業務操作的回應前保存。被拒絕的落子不新增棋步或換手，既有勝負不得改寫，獨立到期裁定仍可生效。離房、落子、聊天不構成同步。期限可同時生效，也可出現另一方在線、暫離但可回來、已到期。鎖房後仍需照原角色與已確認在線時間評估。
- **落子候選**。HTTP B2 及 `OnlineRoomService.play` 的作用相符，但服務建構節錄不完整，HTTP `startHttp()` 可能啟用排程。已知 Store `play` 保留原雜湊、房局、手數、棋欄及時間，並在獨立 MySQL 交易中承擔該命令，故對逾期發起人、當值在線人、仍有期限的暫離人、雙方到期分案，用直呼 Store 及唯讀首次取證。領域 `OnlineRoom.play/evaluate/checkIn/finish` 只處理規則，`addMove` 跳過命令資格，均不足代替加入授權、到期狀態與提交的同一命令。B2 保留傳輸、原憑證與拒絕行為；無排程隔離證據前，HTTP 快照不證明是哪個寫入者先提交。
- **離房候選**。HTTP B3、`OnlineRoomService.leave` 與 `OnlineRoomStore.leave` 都可能引起裁定。Store 直接接收原雜湊、命令與 Clock，可用無背景 context 的資料庫保留合法角色、資格與時序。分別檢查逾期離開、對手剛到期時在線者離開、雙方到期、未到期暫停時主動離開。記憶體 `OnlineRoom.resign/finish` 不證明授權或提交；HTTP 和雙頁保留認輸、去重與可見狀態的驗收。
- **同步與排程候選**。HTTP B3、`OnlineRoomService.sync` 和 Store `sync` 都是有狀態操作。只有 Store `sync` 的獨立建構路徑可在本地資料層把原身分回訪變成唯一寫入者，依逾期原席、仍有期限原席、雙方到期分場景。 `OnlineRoomStore.assessRooms` 與參考 `OnlinePresenceScheduler` 可另行寫入同一裁定，因此只在直接評估案例充當目標，不能取代任一發起人操作。已確認服務排程宣告存在，實際啟用、停用入口與執行順序未經測試。排程寫入失敗後重試的需求在本規劃沒有可證實的公開故障注入能力，不能證明同一交易回滾後才重算。
- **聊天候選**。目前只有 HTTP B4 送出可以同時檢查原角色、訊息新增或拒絕及逾時義務。最新合約與參考宣告沒有服務或 Store 的公開送訊息等價入口。B4 GET 只讀訊息，`members/moves/savedGame` 只讀當前存檔。同步、落子、離房和排程也可能代做裁定，卻不能完成同一個聊天命令。因此保留 HTTP 的原角色、有效與遭拒訊息、在線時間與棋步斷言。首讀前無其他請求可避免同步補寫；排程未可控制，無法獨立證明聊天在回應前提交裁定，或排除聊天回應後排程先寫。存檔結果與命令歸因的證據範圍如此限定。
- **最小反例**。正確錯誤碼加錯誤保存棋步，由 B2 與 D2 的首次唯讀捕捉。省略逾時寫入但稍後由同步或排程補寫，由獨立 Store 案例首次唯讀捕捉。猜測的定時歸因、聊天時序與 HTTP 傳輸接線留在上述證據範圍。去重保護同請求、不同請求及競爭最後席；畫面版次保護新盤先顯示後舊包抵達的順序，需在隔離瀏覽器連線按此時序交付回應。
- **其他限制**。隔離根沒有既有人機程式規則可逐條比對，FR-017 的驗證限於入口、可落子及輪替。錯誤優先序與部分繁中 API 訊息逐字文案未定義，重疊拒絕時以拒絕行為和存檔裁定受保護，單一拒絕使用已定義代碼。測試環境與公開 Store 方法為能力證據，待真正實作及執行後確認交易效果。
