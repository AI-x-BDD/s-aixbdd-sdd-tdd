# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml` 與 `ui/plan.md`。公開能力另核對 `reference/connect-four` 內的 Java 摘錄。
- **不納入**：
  - 公開配對、會員、排行榜、對戰技能、線上再戰、跨裝置接管與歷史清單依規格排除。FR、NFR、SC 均有規劃斷言。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 提供其他故事使用的房間、席位、棋局與確認棋步 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已驗證的對局、同步與最後確認棋步 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用房內身分、對局恢復及到期的唯讀權限 |

- 同一故事內，資料層先提供持久狀態的唯讀證據，API 再驗真實授權，旅程最後驗證跨頁效果。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` → §3–5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` → §2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` → §3.3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` → §3.3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` → createRoom、joinRoom、markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` → playMove、GameSnapshot | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` → syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` → sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → online_rooms、online_room_members、online_operation_receipts | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → online_games、online_moves | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → online_room_presence | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → online_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 領域、直接 Store 真 MySQL 與 Spring HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 與真服務 | `npm --prefix connect-four/frontend run test:e2e` |

命令取自 `research.md` §4。前端狀態僅在已有公開輸出時考慮以 Node runner 輔助，F1–F4 的驗收命令固定為瀏覽器命令。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| 公開 seam | 介面 | 最早可用與證據 | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| OnlineRoomStore.createRoom、registerRoom、joinRoom、ready、members | D1 | DB-01 起，依 research §3 的 JDBC 公開宣告 | 席位持久化、準備和在線時間副作用 | Bearer 授權與 HTTP 映射 |
| OnlineRoomStore.createGame、addMove、moves、savedGame、play、leave | D2 | DB-02 起，依 research §3 | 已提交的棋步、結果、競態及拒絕副作用 | HTTP 傳輸與實際 UI |
| OnlineRoomStore.assessRooms、sync 與 members | D3 | DB-03 起，依 research §3–4 | 在沒有 HTTP context 時獨立觀察期限與持久裁定 | 排程是否被 Spring 實際呼叫 |
| OnlineRoom.play、snapshot、evaluate、checkIn、resign、finish | B2、B3 | 後端規則落成後，依 research §3 | 重力、連四計算、暫離及到期轉移 | 交易、權限及收據。finish 可直接指定結果，無資格檢查 |
| POST /api/online/rooms 及 /join、POST /ready | B1 | BE-01 起，依 OpenAPI | 入房、重播、兩席限制、開局 | 無法單憑快照證明提交 |
| POST /moves | B2 | BE-10 起，依 OpenAPI | 落子授權、順序、重送及錯誤映射 | 對手畫面和速度 |
| POST /sync、POST /leave | B3 | BE-07 起，依 OpenAPI | 同步會報到、離房、重啟、期限與結果 | 查詢本身能寫入，不能用作其他寫入者的首讀 |
| POST /messages、GET /messages | B4、D4 | BE-38 起，依 OpenAPI、DBML D4。GET 是已知公開唯讀通道 | 讀寫授權、排序、重播及恢復 | 無直接訊息 Store 宣告，無法單獨定位 D4 寫入缺陷 |
| 模式選單、房間表單、準備與棋盤路徑 | F1、F2 | FE-01 起，依 UI §3–5 | 顯示、可用欄、畫面同步與舊回應處理 | MySQL 崩潰一致性 |
| 斷線、原頁重整、離房與結果 | F3 | FE-05 起，依 UI §3–5 | 恢復原位並正確呈現停盤或回合 | 背景寫入者的歸因 |
| 聊天輸入、清單、重整 | F4 | FE-07 起，依 UI §3–5 | 排序、純文字與畫面回饋 | 交易或收據錯誤的所在層 |

下文 HTTP 的 `/ready`、`/moves`、`/sync`、`/leave`、`/messages` 接在 `/api/online/rooms/{roomId}` 之後，`/join` 接在 `/api/online/rooms` 之後。

## 測試資料與環境

### 環境

- **資料庫**：每個案例用全新的隔離 MySQL 8.4 `connect_four_test` 並套用相同遷移。重啟情境只重啟 HTTP，保留同一資料庫。依 research §3–4 使用獨立 TCP 連線讀回提交。
- **時間**：T0 = 2026-12-13T00:00:00Z。未另列時全程 T0。DB 邊界傳入指定時間。HTTP 精準時間以已註冊業務時鐘為前提，先驗證服務實際採用該時鐘。T+n 為 T0 加 n 秒。
- **隔離**：資料層期限案例只建 Store 與同一隔離資料庫，不啟動 HTTP 或背景排程。HTTP 的首次持久觀測以公開 `savedGame`、`moves`、`members` 為準，先讀後才允許下一次同步。research §3–4 的參考啟動會進入 online profile，無已證實的停排程開關。
- **先手**：測試先手來源固定選第一席，小明；第二席分支另測。NFR 使用真本機逝時、兩個前景 Chromium 情境及真服務，使用測試埠 8194、5194，無額外網路延遲。API 整合測試可用參考啟動的動態 HTTP 埠。
- **輸入識別**：小明、小華、小美、小傑各持獨立高熵分頁憑證。每個獨立操作用下一個測試 UUID，從 `10000000-0000-4000-8000-000000000001` 起，末尾十進位遞增。寫明同 ID 時沿用初次值。API 產生的房碼、room.id、game.id 與 memberId 取自對應建立／加入／開局回應。
- **Store 資料**：Store 建立邊界接受呼叫者給定 UUID。房、棋局及小明、小華席位分別為 `20000000-0000-4000-8000-000000000001` 至尾碼 `004`。房碼為 `K7M4PX`。小明與小華的 tokenHash 分別為 32 個 0x11、0x22 位元組。不同標準化輸入用不同的 32 位元組摘要，操作重送沿用原摘要。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 雙席 | 小明紅、小華黃；房碼 K7M4PX | 依環境段「Store 資料」以 createRoom(房 ID, K7M4PX,小明 ID,小明,小明 tokenHash,T0) 後 addMember(房 ID,小華 ID,小華,YELLOW,小華 tokenHash,T0)。 | US1 DB-01 之後 |
| Store 雙席空盤 | 兩席，同一空盤，兩席最後在線 T0 | Store 雙席 + createGame(房 ID,棋局 ID,小明 ID,T0)。案例要求小華先手時改傳小華 ID。 | US1 DB-02 之後 |
| Store 一手棋 | 小明已下欄 1 | 在 Store 雙席空盤以 addMove(棋局 ID,1,1) 建立。 | US1 DB-02 之後 |
| HTTP 單席 | 小明原席與生成房碼 | 小明 POST /api/online/rooms 送 {operationId:新ID,nickname:小明}。 | US1 BE-01 之後 |
| HTTP 雙席 | 小明、小華在同房未準備 | HTTP 單席 + 小華 POST /join 送 {operationId:新ID,code:原房碼,nickname:小華}。 | US1 BE-03 之後 |
| HTTP 空盤 | 小明先手 | HTTP 雙席 + 原兩位各 POST /ready 送 {operationId:新ID}。 | US1 BE-06 之後 |
| HTTP 小華先手空盤 | 小華先手 | HTTP 空盤的公開步驟，先手來源設為第二席。 | US1 BE-06 之後 |
| HTTP 小華建房對局 | 小華建房、小明持加入收據 | POST /api/online/rooms 送暱稱小華、小明 POST /join 送原房碼及暱稱小明，兩人 POST /ready；每個請求各自的新 ID。 | US1 BE-06 之後 |
| HTTP 一手棋 | 第一手在第 1 欄第 1 列，輪小華 | HTTP 空盤 + 小明 POST /moves 送 {operationId:新ID,gameId:原棋局ID,turnNumber:1,columnNumber:1}。 | US1 BE-10 之後 |
| HTTP 六手滿欄 | 欄 1 有 6 顆交錯紅黃棋 | HTTP 空盤 + 兩席交替 POST /moves，均 columnNumber=1、各自新 ID，turnNumber=1 至 6。 | US1 BE-10 之後 |
| HTTP 七手終局 | 小明直連四，已保存勝方 | HTTP 空盤 + 兩席交替 POST /moves，turnNumber=1 至 7，columnNumber 依序 1、2、1、2、1、2、1，各自新 ID。 | US1 BE-18 之後 |
| 瀏覽器雙席 | 兩獨立頁，小明先手 | 兩頁選「線上雙人」。小明填暱稱「小明」並建房。小華填暱稱「小華」及小明取得的房碼並加入。兩頁按「準備」。 | US1 FE-01 之後 |
| HTTP 兩則訊息 | 第一手與兩則原訊息 | HTTP 一手棋 + 小明、小華依序 POST /messages，分別 messageText=你好、`<b>將軍</b>`，各自的新 ID。保存兩成功回應供重送比對。 | US3 BE-38 之後 |

期限以各席上次同步時刻計算。若小明 T0 而小華 T+28，小明 T+30 到期時小華只經過 2 秒，仍在線。若小華 T+25，T+30 時已暫離但要到 T+55 才到期。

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

- 「等於」逐值相符，JSON 物件比對列出的鍵，原收據與完整棋盤用深層相等。「相同」以本案輸入前首讀或原成功回應為基準。
- 「恰有」表示筆數嚴格等於指定筆數。棋步及訊息清單按手數或序號比對。成員依 ID 比對，與陣列順序無關。
- 「看到」比對可見文案，「停用」觀察實際欄控制及點擊後未送出新落子。「未揭露」代表整份回應或畫面均無測試訊息與其發送者資料。2 秒內以同一單調時鐘量得經過時間 ≤ 2000 ms。
- 棋步列號由底往上，棋盤索引由頂往下。欄值以 1 起算。未指定的欄位由相關案例另行核對。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證

#### DB-01 建房席位可讀回

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止首席建房後未保存
- **前置條件**：環境段「Store 資料」與「資料庫」
- **輸入**：createRoom(房 ID, K7M4PX, 小明 ID, 小明, 小明 tokenHash, T0)；addMember(房 ID, 小華 ID, 小華, YELLOW, 小華 tokenHash, T0)
- **觀測通道**：新連線 members(房 ID)
- **預期輸出**：恰有小明 RED、小華 YELLOW 兩席，兩人 ready=false、lastSeenAt=T0
- **必須不變**：無，席位由本次建立
- **預期 Red**：members 缺小明或小華
- **需求依據**：FR-001、FR-015

#### DB-02 確認棋步可重載

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、addMove、moves、savedGame
- **意圖**：防止已確認棋步沒有持久化
- **前置條件**：Fixture「Store 雙席」
- **輸入**：createGame(房 ID, 棋局 ID, 小明 ID, T0)，addMove(棋局 ID, 1, 1)
- **觀測通道**：新連線 savedGame(房 ID) 與 moves(棋局 ID)
- **預期輸出**：棋局 ID 與先手是輸入值，棋步恰有 (棋局 ID,1,1)，result=in_progress
- **必須不變**：members 的席位和暱稱與原值相同
- **預期 Red**：重讀棋局的 moves 為空
- **需求依據**：FR-015

#### BE-01 分配房碼及首席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建立回應缺少可供邀請的房碼
- **前置條件**：環境段「輸入識別」
- **輸入**：小明送 {operationId:下一個ID,nickname:小明}
- **觀測通道**：回應及 members(回應房 ID)
- **預期輸出**：201，room.code 非空，status=waiting，youMemberId 為小明，members 恰有一席
- **必須不變**：無，房間新建
- **預期 Red**：201 但 room.code 為空
- **需求依據**：FR-001、US1-1

#### BE-02 建房遺失回應後重播

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止重播另建房
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小明原請求的原憑證、ID、暱稱完整重送
- **觀測通道**：兩次回應
- **預期輸出**：201，收據、房 ID、房碼、席位 ID 等於首次
- **必須不變**：已建房的席位及準備值相同
- **預期 Red**：第二次傳回另一房號
- **需求依據**：FR-016

#### BE-03 房碼在競爭中只分一個空席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /join、OnlineRoomStore.members
- **意圖**：防止同一剩餘席位分給兩人
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小華及小美同時送 {operationId:各自的新ID,code:小明房碼,nickname:各自暱稱}
- **觀測通道**：兩回應與 members
- **預期輸出**：恰一個 201、另一個 409 ROOM_FULL，成功房 ID 與小明房相同，兩席不同色且恰有兩人
- **必須不變**：小明保留原席位
- **預期 Red**：兩個 201
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-04 重播加入只拿原席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /join
- **意圖**：防止重試多佔席
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小華以首次 ID、原房碼與原暱稱重送加入
- **觀測通道**：回應及 members
- **預期輸出**：201、原收據，youMemberId 等於原會員 ID
- **必須不變**：兩席與準備值相同
- **預期 Red**：回應 ROOM_FULL 取不到原收據
- **需求依據**：FR-016

#### BE-05 同 ID 不接受更改內容

- **類型**：TDD Slice
- **介面／seam**：B1／POST /join
- **意圖**：防止變更輸入被當成同一次成功
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小華用原加入 ID、同房碼、nickname:小華改名
- **觀測通道**：回應及 members
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：雙席與暱稱相同
- **預期 Red**：回 201 原收據
- **需求依據**：FR-016

#### BE-06 雙準備只建立一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /ready、OnlineRoomStore.savedGame
- **意圖**：防止重送準備重開棋局
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小明準備，再並送小華同 ID 的兩個 {operationId:同一新ID}，之後小華再用新 ID 準備；另在新房以第二席先手來源重做
- **觀測通道**：各回應與 savedGame
- **預期輸出**：首個準備只有小明 ready=true、game=null；小華兩原操作回應 200 原收據，之後仍同一棋局。開局 42 格 null、moveCount=0、turnNumber=1，firstMemberId=currentMemberId=選定席位 ID
- **必須不變**：兩席與身分相同
- **預期 Red**：第三次準備使 game.id 改變
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 同步取得同一已確認狀態

- **類型**：TDD Slice
- **介面／seam**：B3／POST /sync
- **意圖**：防止同房原席讀到不同棋局
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：兩人各以原憑證向同房 POST /sync，無 body
- **觀測通道**：兩次快照
- **預期輸出**：200，兩份 game 深層相同，youMemberId 各為自己的席位
- **必須不變**：原房 ID、game.id 與盤面相同
- **預期 Red**：第二頁 moveCount 或 game.id 異於第一頁
- **需求依據**：FR-004、FR-015

#### BE-08 等候離房清準備與釋位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST /leave、POST /join、members
- **意圖**：防止補位後沿用前席的準備
- **前置條件**：Fixture「HTTP 雙席」；小明以新 ID 準備
- **輸入**：小華送 {operationId:新ID} 離房，先讀，再由小美用原房碼與暱稱小美加入
- **觀測通道**：離房回應、首讀 members、加入回應
- **預期輸出**：200，首讀僅小明且 ready=false，小美加入 201 取得空席且兩席 ready=false
- **必須不變**：房 ID、房碼與小明席位相同
- **預期 Red**：首讀小明 ready=true
- **需求依據**：FR-007、US1-7

#### BE-09 空房令房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /leave、POST /join
- **意圖**：防止空房碼仍可加入
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小明送 {operationId:新ID} 離房，小美用舊房碼送 {operationId:新ID,code:原房碼,nickname:小美}；另用未分配 NO-SUCH 加入
- **觀測通道**：回應、members
- **預期輸出**：離房 200，兩次加入均 404 ROOM_NOT_FOUND
- **必須不變**：無，原唯一席位已離開
- **預期 Red**：舊碼回 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-10 合法棋步依重力與輪流

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、moves
- **意圖**：防止在同欄的第二顆棋覆蓋底格
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明第 1 手、小華第 2 手各送 {operationId:新ID,gameId:原棋局ID,turnNumber:各自手數,columnNumber:1}
- **觀測通道**：回應、moves
- **預期輸出**：兩次 200，落點分別 (1,1)、(1,2)，第二步後 moveCount=2、turnNumber=3、currentMemberId=小明，保存棋步依序 (1,1)、(2,1)（手、欄）
- **必須不變**：棋局 ID 與先手相同
- **預期 Red**：第二顆回報 rowNumber=1
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-11 同手併發只提交一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、savedGame
- **意圖**：防止重試多提交一手
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明同時送兩個 {operationId:同一新ID,gameId:原棋局ID,turnNumber:1,columnNumber:1}；另一空盤改用兩個 ID
- **觀測通道**：兩個回應、savedGame
- **預期輸出**：同 ID 兩個 200 且收據等於原棋步；不同 ID 恰一個成功；各房只存一手且成功快照輪到小華
- **必須不變**：game.id 和先手相同
- **預期 Red**：保存兩手，或同 ID 兩回應收據不同
- **需求依據**：FR-016、SC-003

#### BE-12 非當手落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、savedGame
- **意圖**：防止接受非當手的落子
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小華送 {operationId:新ID,gameId:原棋局ID,turnNumber:1,columnNumber:1}
- **觀測通道**：回應及首讀 savedGame（獨立連線）
- **預期輸出**：409 WRONG_TURN
- **必須不變**：棋步、結果、勝方等於原值
- **預期 Red**：回應雖拒絕但棋步多一筆
- **需求依據**：FR-005、US1-5

#### BE-13 錯誤手數落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、savedGame
- **意圖**：防止接受錯誤手數的落子
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明送 {operationId:新ID,gameId:原棋局ID,turnNumber:2,columnNumber:1}
- **觀測通道**：回應及首讀 savedGame（獨立連線）
- **預期輸出**：409 STALE_TURN
- **必須不變**：棋步、結果、勝方等於原值
- **預期 Red**：回應雖拒絕但棋步多一筆
- **需求依據**：FR-005、US1-5

#### BE-14 不同棋局落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、savedGame
- **意圖**：防止接受不同棋局的落子
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明送 {operationId:新ID,gameId:20000000-0000-4000-8000-000000000099,turnNumber:1,columnNumber:1}
- **觀測通道**：回應及首讀 savedGame（獨立連線）
- **預期輸出**：409 STALE_TURN
- **必須不變**：棋步、結果、勝方等於原值
- **預期 Red**：回應雖拒絕但棋步多一筆
- **需求依據**：FR-005、US1-5

#### BE-15 滿欄落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、savedGame
- **意圖**：防止接受滿欄的落子
- **前置條件**：Fixture「HTTP 六手滿欄」
- **輸入**：小明送 {operationId:新ID,gameId:原棋局ID,turnNumber:7,columnNumber:1}
- **觀測通道**：回應及首讀 savedGame（獨立連線）
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：棋步、結果、勝方等於原值
- **預期 Red**：回應雖拒絕但棋步多一筆
- **需求依據**：FR-005、US1-5

#### BE-16 越界落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、savedGame
- **意圖**：防止接受越界的落子
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明送 {operationId:新ID,gameId:原棋局ID,turnNumber:1,columnNumber:0、8（分兩房）}
- **觀測通道**：回應及首讀 savedGame（獨立連線）
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：棋步、結果、勝方等於原值
- **預期 Red**：回應雖拒絕但棋步多一筆
- **需求依據**：FR-005、US1-5

#### BE-17 房外落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、savedGame
- **意圖**：防止接受房外的落子
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小美送 {operationId:新ID,gameId:原棋局ID,turnNumber:1,columnNumber:1}
- **觀測通道**：回應及首讀 savedGame（獨立連線）
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：棋步、結果、勝方等於原值
- **預期 Red**：回應雖拒絕但棋步多一筆
- **需求依據**：FR-016

#### BE-18 連四方向以最後一手判勝

- **類型**：TDD Slice
- **介面／seam**：B2、D2／OnlineRoom.play、snapshot、POST /moves
- **意圖**：防止方向判定漏掉合法連四
- **前置條件**：環境段「先手」；HTTP 空盤用於直線端點核對
- **輸入**：領域以空欄序列建立，輪流下欄序列：直 [1,2,1,2,1,2,1]，橫 [1,1,2,2,3,3,4]，斜 [5,4,6,6,5,5,6,3,5,6,3,4]，另一斜 [2,2,3,1,2,2,1,1,1,6,3,7,4]。HTTP 逐手重現直線組，每手新 ID
- **觀測通道**：逐手 snapshot、直線最後一手回應與 savedGame
- **預期輸出**：終手前 in_progress；終手 connect_four，勝方為末手席位（依序小明、小明、小華、小明），終局兩回合欄位為 null；直線交易保存小明勝
- **必須不變**：既有棋子位置與原先手不變
- **預期 Red**：斜組最後一手仍 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### BE-19 終局後落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、savedGame
- **意圖**：防止接受終局後的落子
- **前置條件**：Fixture「HTTP 七手終局」
- **輸入**：小華送 {operationId:新ID,gameId:原棋局ID,turnNumber:8,columnNumber:1}
- **觀測通道**：回應及首讀 savedGame（獨立連線）
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：棋步、結果、勝方等於原值
- **預期 Red**：回應雖拒絕但棋步多一筆
- **需求依據**：FR-005、US1-5

#### BE-20 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止滿盤判定將滿盤無連四算錯
- **前置條件**：環境段「先手」
- **輸入**：以兩席及空欄序列建立 OnlineRoom，依次輪流落欄 [2,7,4,7,5,3,1,7,6,4,4,4,7,5,5,2,6,7,7,2,2,6,4,1,3,5,3,6,5,2,1,6,3,1,4,5,6,3,2,1,3,1]
- **觀測通道**：逐手 snapshot
- **預期輸出**：前 41 手 in_progress；第 42 手 moveCount=42，draw，winnerMemberId=null，currentMemberId=null、turnNumber=null
- **必須不變**：第 42 手前的 41 個棋子位置與先手相同
- **預期 Red**：第 42 手 result=connect_four
- **需求依據**：FR-006、US1-6

#### BE-21 滿盤末手連四

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止滿盤判定將滿盤末手連四算錯
- **前置條件**：環境段「先手」
- **輸入**：以兩席及空欄序列建立 OnlineRoom，依次輪流落欄 [2,7,2,2,4,2,2,2,6,3,1,3,3,6,4,4,3,1,3,5,1,4,5,3,4,4,7,1,7,1,5,6,1,7,5,6,7,7,6,5,6,5]
- **觀測通道**：逐手 snapshot
- **預期輸出**：前 41 手 in_progress；第 42 手 moveCount=42，connect_four，winnerMemberId=小華 ID，currentMemberId=null、turnNumber=null
- **必須不變**：第 42 手前的 41 個棋子位置與先手相同
- **預期 Red**：第 42 手 result=draw
- **需求依據**：FR-006、US1-6

#### FE-01 雙頁完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單到終局
- **意圖**：防止兩頁無法共用從建房到終局的完整對局
- **前置條件**：環境段「先手」與「資料庫」
- **輸入**：
  1. 兩頁選「線上雙人」，小明輸入暱稱後按「建立房間」。
  2. 小華輸入暱稱與小明畫面上的新房碼，按「加入房間」。
  3. 兩頁按「準備」。
  4. 依序落欄 1、2、1、2、1、2、1，每次先等待上一手在對手頁可見。
- **觀測通道**：雙頁棋盤、座位、回合、結果，落子成功回應與對手畫面的共同單調時鐘
- **預期輸出**：
  1. 小明看到新房碼、自己的座位及「等待朋友加入」。
  2. 雙方看到同房碼與不同原席位。
  3. 同一空盤，小明看到「輪到你了」，小華看到「等待對手落子」。
  4. 每手從成功回應到對手看到該手和新回合或終局 ≤ 2000 ms；第 7 手欄 1 自底起 4 顆紅棋、欄 2 自底起 3 顆黃棋，兩頁均顯示「小明獲勝」且欄位停用。
- **必須不變**：開局後兩頁的房碼及各自席位相同
- **預期 Red**：一方第 7 手後仍顯示下一個回合
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到快照不可回退

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤同步
- **意圖**：防止舊回應覆蓋已確認盤面
- **前置條件**：Fixture「瀏覽器雙席」；取得同房空盤回應
- **輸入**：暫留空盤回應，確認小明欄 1 後先交付新版，再交付暫留回應；另交付前一房的快照
- **觀測通道**：每次交付後在下一筆同步前讀棋盤、手數及回合
- **預期輸出**：兩次舊回應皆維持一顆紅棋、手數 1、輪到小華
- **必須不變**：房碼與座位相同
- **預期 Red**：交付空盤後畫面回到 0 手
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式可繼續走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口破壞既有模式
- **前置條件**：環境段「資料庫」
- **輸入**：從選單先選「同機雙人」點第 1 與 2 欄，返回後選「人機對戰」點第 1 欄
- **觀測通道**：兩模式棋盤與座位顯示
- **預期輸出**：同機模式完成紅黃輪替 棋步；人機模式顯示玩家與電腦席位、電腦走棋時停止輸入，電腦完成一手合法棋步
- **必須不變**：無，兩個新盤
- **預期 Red**：選人機後無法完成正常電腦回合
- **需求依據**：FR-017、US1-8

#### FE-04 線上桌遊視覺與欄操作

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤失去可辨識樣式
- **前置條件**：Fixture「瀏覽器雙席」
- **輸入**：小明鍵盤聚焦第 1 欄落子，小華聚焦第 2 欄落子
- **觀測通道**：畫面、可讀取棋色名稱與計算樣式
- **預期輸出**：背景 #0B1630、紅 #F76472、黃 #FFD15C，字體使用 UI §2 的 system sans-serif；可聚焦欄且兩色有可讀名稱
- **必須不變**：房碼、座位相同
- **預期 Red**：兩棋色相同或欄無法聚焦
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-05 驗證

#### DB-03 截止點在線的對手在延後評估仍勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、assessRooms、savedGame、members
- **意圖**：防止背景評估用錯期限生效時的在線狀態
- **前置條件**：Fixture「Store 一手棋」；僅有直接 Store，排除 HTTP 與背景程序
- **輸入**：小明維持 T0，小華在 T+4、8、12、16、20、24、28 以原 tokenHash 直接 sync；T+35 先以 savedGame 確認尚 in_progress，再單次 assessRooms(固定 T+35 的 Clock)
- **觀測通道**：呼叫返回後獨立連線首次 savedGame 與 members，禁止先 sync
- **預期輸出**：保存結果及勝方為 timeout、小華 ID
- **必須不變**：原一手棋步相同，小明 lastSeenAt=T0，小華維持 T+28
- **預期 Red**：首讀結果及勝方為 void、勝方空
- **需求依據**：FR-009、FR-010、FR-015、FR-016、US2-4

#### DB-04 兩人皆到期才作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、assessRooms、savedGame、members
- **意圖**：防止背景評估用錯期限生效時的在線狀態
- **前置條件**：Fixture「Store 一手棋」；僅有直接 Store，排除 HTTP 與背景程序
- **輸入**：小明維持 T0，小華在 T+4、8、12、16、20、24、25 以原 tokenHash 直接 sync；T+55 先以 savedGame 確認尚 in_progress，再單次 assessRooms(固定 T+55 的 Clock)
- **觀測通道**：呼叫返回後獨立連線首次 savedGame 與 members，禁止先 sync
- **預期輸出**：保存結果及勝方為 void、勝方空
- **必須不變**：原一手棋步相同，小明 lastSeenAt=T0，小華維持 T+25
- **預期 Red**：首讀結果及勝方為 timeout、小華 ID
- **需求依據**：FR-009、FR-010、FR-015、FR-016、US2-4

#### DB-05 一席到期對手暫離時維持等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、assessRooms、savedGame、members
- **意圖**：防止背景評估用錯期限生效時的在線狀態
- **前置條件**：Fixture「Store 一手棋」；僅有直接 Store，排除 HTTP 與背景程序
- **輸入**：小明維持 T0，小華在 T+4、8、12、16、20、24、25 以原 tokenHash 直接 sync；T+30 先以 savedGame 確認尚 in_progress，再單次 assessRooms(固定 T+30 的 Clock)
- **觀測通道**：呼叫返回後獨立連線首次 savedGame 與 members，禁止先 sync
- **預期輸出**：保存結果及勝方為 in_progress、勝方空
- **必須不變**：原一手棋步相同，小明 lastSeenAt=T0，小華維持 T+25
- **預期 Red**：首讀結果及勝方為 timeout、小華 ID
- **需求依據**：FR-009、FR-010、FR-015、FR-016、US2-4

#### DB-06 恰 30 秒時在線對手勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、assessRooms、savedGame、members
- **意圖**：防止背景評估用錯期限生效時的在線狀態
- **前置條件**：Fixture「Store 一手棋」；僅有直接 Store，排除 HTTP 與背景程序
- **輸入**：小明維持 T0，小華在 T+4、8、12、16、20、24、28 以原 tokenHash 直接 sync；T+30 先以 savedGame 確認尚 in_progress，再單次 assessRooms(固定 T+30 的 Clock)
- **觀測通道**：呼叫返回後獨立連線首次 savedGame 與 members，禁止先 sync
- **預期輸出**：保存結果及勝方為 timeout、小華 ID
- **必須不變**：原一手棋步相同，小明 lastSeenAt=T0，小華維持 T+28
- **預期 Red**：首讀結果及勝方為 in_progress、勝方空
- **需求依據**：FR-009、FR-010、FR-015、FR-016、US2-4

#### DB-07 到期當手落子仍保存逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止到期當手落子仍保存逾時的交易保存錯誤
- **前置條件**：Fixture「Store 雙席空盤」，小華為先手；只有直接 Store，且 HTTP 與排程皆未啟動
- **輸入**：小華維持 T0，小明以原 tokenHash 於 T+4、8、12、16、20、24、28 sync。T+30 由小華呼叫 play(房 ID,小華 tokenHash,新 ID,對應摘要,棋局 ID,1,1,T+30)
- **觀測通道**：操作結束即由新連線 savedGame、members、moves 首讀，期間不執行其他命令
- **預期輸出**：timeout、勝方 小明 ID；不接受新棋步
- **必須不變**：棋步仍空；首讀仍可讀之席 lastSeenAt 等於各自輸入前值
- **預期 Red**：首讀顯示棋步增為 2 手或結果仍 in_progress
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-08 未到期當手晚落子仍保存逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止未到期當手晚落子仍保存逾時的交易保存錯誤
- **前置條件**：Fixture「Store 雙席空盤」；僅有直接 Store，排除 HTTP 與背景程序
- **輸入**：小明以原 tokenHash 每 4 秒 sync 至 T+24，再於 T+28 sync；小華保留 T0。T+30 以 小明 tokenHash、新 ID、對應摘要,原棋局 ID,1,1,T+30呼叫 play 一次。此案小明確為當手且在線。
- **觀測通道**：操作結束即由新連線 savedGame、members、moves 首讀，期間不執行其他命令
- **預期輸出**：timeout、勝方 小明 ID；不接受新棋步
- **必須不變**：棋步仍空；首讀仍可讀之席 lastSeenAt 等於各自輸入前值
- **預期 Red**：首讀顯示棋步增為 2 手或結果仍 in_progress
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-09 到期玩家離房仍保存逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止到期玩家離房仍保存逾時的交易保存錯誤
- **前置條件**：Fixture「Store 雙席空盤」；僅有直接 Store，排除 HTTP 與背景程序
- **輸入**：小華以原 tokenHash 每 4 秒 sync 至 T+24，再於 T+28 sync；小明保留 T0。T+30 以 小明 tokenHash、新 ID、對應摘要 及固定 T+30 的 Clock呼叫 leave 一次。
- **觀測通道**：操作結束即由新連線 savedGame、members、moves 首讀，期間不執行其他命令
- **預期輸出**：timeout、勝方 小華 ID；小明仍在原席
- **必須不變**：棋步仍空；首讀仍可讀之席 lastSeenAt 等於各自輸入前值
- **預期 Red**：首讀顯示小明席位消失或結果仍 in_progress
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-10 未到期但暫離者直接離房判認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止未到期但暫離者直接離房判認輸的交易保存錯誤
- **前置條件**：Fixture「Store 雙席空盤」；僅有直接 Store，排除 HTTP 與背景程序
- **輸入**：小華以原 tokenHash 每 4 秒 sync 至 T+24，再於 T+25 sync；小明保留 T0。T+30 以 小華 tokenHash、新 ID、對應摘要 及固定 T+30 的 Clock呼叫 leave 一次。
- **觀測通道**：操作結束即由新連線 savedGame、members、moves 首讀，期間不執行其他命令
- **預期輸出**：resignation、勝方 小明 ID；已釋出小華席位
- **必須不變**：棋步仍空；首讀仍可讀之席 lastSeenAt 等於各自輸入前值
- **預期 Red**：首讀顯示寫成 timeout、小華勝或仍 in_progress
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-11 仍在線對手離房保留已生效逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止仍在線對手離房保留已生效逾時勝的交易保存錯誤
- **前置條件**：Fixture「Store 雙席空盤」；僅有直接 Store，排除 HTTP 與背景程序
- **輸入**：小華以原 tokenHash 每 4 秒 sync 至 T+24，再於 T+28 sync；小明保留 T0。T+30 以 小華 tokenHash、新 ID、對應摘要 及固定 T+30 的 Clock呼叫 leave 一次。
- **觀測通道**：操作結束即由新連線 savedGame、members、moves 首讀，期間不執行其他命令
- **預期輸出**：timeout、勝方 小華 ID；已釋出小華席位
- **必須不變**：棋步仍空；首讀仍可讀之席 lastSeenAt 等於各自輸入前值
- **預期 Red**：首讀顯示寫成 resignation、小明勝或仍 in_progress
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-12 直接落子重播保存已到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止成功收據捷徑跳過逾時裁定
- **前置條件**：Fixture「Store 雙席空盤」；無 HTTP、無排程
- **輸入**：T0 小明先送 play(房 ID,小明 tokenHash,新 ID,對應摘要,棋局 ID,1,1,T0)；小華 sync 於 T+4、8、12、16、20、24、28。T+30 小明按原參數重送，僅 now 改 T+30
- **觀測通道**：原回傳及重播回傳，隨即獨立連線 savedGame、members
- **預期輸出**：返回原棋步結果；保存 timeout、小華勝
- **必須不變**：仍恰一手 (1,1)，小明 lastSeenAt=T0，小華 T+28
- **預期 Red**：回原收據但 savedGame 仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016

#### DB-13 暫離但仍有資格的對手同步返回後勝出

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、assessRooms、savedGame、members
- **意圖**：防止明確返回被誤當成仍暫離
- **前置條件**：Fixture「Store 一手棋」，只有直接 Store，HTTP 與排程皆未啟動
- **輸入**：小華於 T+4、8、12、16、20、24、25 以原 tokenHash sync，小明維持 T0。T+31 先讀 savedGame 與 members 確認原值，隨即小華 sync(房 ID,小華 tokenHash,固定 T+31 的 Clock)
- **觀測通道**：sync 返回與獨立連線的首次 savedGame、members
- **預期輸出**：保存 timeout、小華勝，小華 lastSeenAt=T+31
- **必須不變**：小明 lastSeenAt=T0 且仍恰一手
- **預期 Red**：回到原席但 savedGame 仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 終局跨後續定時評估不可改判

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、assessRooms、savedGame、members
- **意圖**：防止晚到評估把既有逾時勝改成作廢
- **前置條件**：Fixture「Store 一手棋」，只有直接 Store，HTTP 與排程皆未啟動
- **輸入**：小華於 T+4、8、12、16、20、24、28 sync，小明維持 T0。T+30 assessRooms 後讀回 timeout、小華勝。T+58 再 assessRooms(固定 T+58 的 Clock)
- **觀測通道**：兩次 assessRooms 後在任何進一步命令前讀 savedGame、members
- **預期輸出**：第二次讀得原 timeout 及小華勝
- **必須不變**：原棋步及兩席時間相同
- **預期 Red**：第二次讀為 void 或空勝方
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-15 正常成功落子不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、members、moves
- **意圖**：防止合法落子默默更新最後在線
- **前置條件**：Fixture「Store 雙席空盤」，只有直接 Store，HTTP 與排程皆未啟動
- **輸入**：T+4 呼叫 play(房 ID,小明 tokenHash,新 ID,對應摘要,棋局 ID,1,1,T+4)
- **觀測通道**：返回後用新連線先 members，再 moves
- **預期輸出**：保存棋步恰一手，手 1 欄 1
- **必須不變**：兩席 lastSeenAt=T0
- **預期 Red**：正確保存棋步但小明 lastSeenAt=T+4
- **需求依據**：FR-005、FR-010、FR-015

#### BE-22 對局主動離開只裁定一次

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /leave、savedGame
- **意圖**：防止認輸重送覆蓋勝方
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：T0 小明以同一 {operationId:新ID} 送兩次 leave；再由小華送新離房操作
- **觀測通道**：各回應及首次 savedGame，第二次離房後再讀
- **預期輸出**：小明兩次 200、原收據相同，重播 room=null；第一次後已保存 resignation、小華勝，小華離開後裁定仍相同
- **必須不變**：原棋步相同
- **預期 Red**：首次未保存認輸或重送改為小明勝
- **需求依據**：FR-008、FR-016、US2-1

#### BE-23 滿 5 秒時當手不能落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /moves、POST /sync
- **意圖**：防止放行暫離對局的當手
- **前置條件**：Fixture「HTTP 空盤」在兩個獨立房；T+4 小明 sync，小華維持 T0
- **輸入**：一房 T+4.999999、一房 T+5 小明送 {operationId:新ID,gameId:原棋局ID,turnNumber:1,columnNumber:1}，先唯讀後再小明 sync
- **觀測通道**：落子回應、savedGame、members、後續同步顯示
- **預期輸出**：門檻前 200 且保存一手；恰達門檻 409 GAME_PAUSED，仍空盤，之後 sync 顯示 paused
- **必須不變**：被拒房原棋步與結果 in_progress 不變；小明 lastSeenAt 在首讀仍 T+4
- **預期 Red**：恰 5 秒仍回 200 或被拒後的小明已續期
- **需求依據**：FR-009、FR-010、US2-2

#### BE-24 期限內重啟恢復原身分

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /sync、savedGame
- **意圖**：防止重啟遺失原局
- **前置條件**：Fixture「HTTP 一手棋」；持續讓小華每 4 秒 sync 至 T+28
- **輸入**：在 T+28 停 HTTP、保留同一資料庫，T+29 重啟，小明以原憑證 sync；同房碼的小美嘗試 join 及 sync
- **觀測通道**：重啟前保存快照、新 HTTP 回應、新連線 members
- **預期輸出**：小明 200、原房／原席且 playing，輪小華、moveCount=1、底列欄 1 為紅，lastSeenAt=T+29；小美未取得原席且同步 403 ROOM_FORBIDDEN
- **必須不變**：原 game.id、棋步與結果相同
- **預期 Red**：重啟後給小明新席或空棋盤
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-25 到期者同步只能讀，另一席可返回勝出

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /sync、members、savedGame
- **意圖**：防止到期同步重設期限
- **前置條件**：Fixture「HTTP 一手棋」；小華每 4 秒 sync 至 T+24 及 T+25，小明保持 T0
- **輸入**：T+30 小明 sync；首次唯讀後 T+31 小華 sync；小明再 sync
- **觀測通道**：各快照及各步的 members、savedGame
- **預期輸出**：小明首回 200、paused、canAct=false、messages=[]，lastSeenAt=T0。小華 T+31 返回，回 200、finished、timeout、小華勝、lastSeenAt=T+31；小明再次同步只能看到同裁定
- **必須不變**：小明始終 T0，原棋步相同
- **預期 Red**：第一次小明得到 canAct=true 或小華返回未勝
- **需求依據**：FR-010、FR-013、FR-015、US2-4

#### BE-26 兩席到期後回來只能看到作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /sync、savedGame、members
- **意圖**：防止雙逾時後仍指定勝方
- **前置條件**：Fixture「HTTP 一手棋」；小華最後 T+25，小明 T0，之後無同步
- **輸入**：T+55 小華及小明依序各以原憑證 POST /sync
- **觀測通道**：回應、首次 savedGame、members
- **預期輸出**：兩次 200、finished、void、winnerMemberId=null、canAct=false、messages=[]，同一作廢結果保存
- **必須不變**：兩方 lastSeenAt 與原棋步相同
- **預期 Red**：逾時再入讓小華勝或續期
- **需求依據**：FR-010、FR-015、US2-4

#### BE-27 停機期間生效的勝負跨重啟不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /sync、savedGame
- **意圖**：防止服務重啟以當前時間改判歷史終局
- **前置條件**：Fixture「HTTP 一手棋」；小明 T0、小華每 4 秒同步至 T+28
- **輸入**：T+29 停服務；至 T+59 才重啟，原兩人分別同步
- **觀測通道**：兩份快照，首個回應後 savedGame
- **預期輸出**：finished、timeout、小華勝、兩人 canAct=false；保存勝方小華
- **必須不變**：盤面與最後在線時間不變
- **預期 Red**：兩邊看見 void
- **需求依據**：FR-010、FR-011、FR-015、US2-3、US2-4

#### BE-28 小明最後在線 T+28 條件下的 moves（發起者已到期）

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /moves、savedGame、members
- **意圖**：防止到期當手落子遭拒後漏存逾時裁定
- **前置條件**：Fixture「HTTP 空盤」；小明最後 T0，小華每 4 秒 sync 至 T+24，最後 sync 於 T+28
- **輸入**：T+30，小明原憑證送 {operationId:新ID,gameId:原棋局ID,turnNumber:1,columnNumber:1}
- **觀測通道**：回應；立即以新連線 savedGame、members 首讀，之後才可同步
- **預期輸出**：403 RECONNECT_EXPIRED。保存 timeout、勝方 小華，小明仍在席
- **必須不變**：棋步仍空；仍可讀席位的 lastSeenAt 不變
- **預期 Red**：HTTP 狀態正確但首讀結果或勝方有別於預期
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### BE-29 小華最後在線 T+28 條件下的 moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /moves、savedGame、members
- **意圖**：防止在線當手落子覆蓋已生效的逾時終局
- **前置條件**：Fixture「HTTP 小華先手空盤」；小明最後 T0，小華每 4 秒 sync 至 T+24，最後 sync 於 T+28
- **輸入**：T+30，小華原憑證送 {operationId:新ID,gameId:原棋局ID,turnNumber:1,columnNumber:1}
- **觀測通道**：回應；立即以新連線 savedGame、members 首讀，之後才可同步
- **預期輸出**：409 GAME_FINISHED。保存 timeout、勝方 小華，小華仍在席
- **必須不變**：棋步仍空；仍可讀席位的 lastSeenAt 不變
- **預期 Red**：HTTP 狀態正確但首讀結果或勝方有別於預期
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### BE-30 小明最後在線 T+28 條件下的 leave（發起者已到期）

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /leave、savedGame、members
- **意圖**：防止到期者的離房在期限判定前釋位
- **前置條件**：Fixture「HTTP 空盤」；小明最後 T0，小華每 4 秒 sync 至 T+24，最後 sync 於 T+28
- **輸入**：T+30，小明原憑證送 {operationId:新ID}
- **觀測通道**：回應；立即以新連線 savedGame、members 首讀，之後才可同步
- **預期輸出**：403 RECONNECT_EXPIRED。保存 timeout、勝方 小華，小明仍在席
- **必須不變**：棋步仍空；仍可讀席位的 lastSeenAt 不變
- **預期 Red**：HTTP 狀態正確但首讀結果或勝方有別於預期
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### BE-31 小華最後在線 T+25 條件下的 leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /leave、savedGame、members
- **意圖**：防止暫離但仍具資格的對手直接離房被當成同步返回
- **前置條件**：Fixture「HTTP 空盤」；小明最後 T0，小華每 4 秒 sync 至 T+24，最後 sync 於 T+25
- **輸入**：T+30，小華原憑證送 {operationId:新ID}
- **觀測通道**：回應；立即以新連線 savedGame、members 首讀，之後才可同步
- **預期輸出**：200，receipt.result=resignation。保存 resignation、勝方 小明，小華已離席
- **必須不變**：棋步仍空；仍可讀席位的 lastSeenAt 不變
- **預期 Red**：HTTP 狀態正確但首讀結果或勝方有別於預期
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### BE-32 小華最後在線 T+28 條件下的 leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /leave、savedGame、members
- **意圖**：防止在線勝方離房改寫已生效的逾時勝方
- **前置條件**：Fixture「HTTP 空盤」；小明最後 T0，小華每 4 秒 sync 至 T+24，最後 sync 於 T+28
- **輸入**：T+30，小華原憑證送 {operationId:新ID}
- **觀測通道**：回應；立即以新連線 savedGame、members 首讀，之後才可同步
- **預期輸出**：200。保存 timeout、勝方 小華，小華已離席
- **必須不變**：棋步仍空；仍可讀席位的 lastSeenAt 不變
- **預期 Red**：HTTP 狀態正確但首讀結果或勝方有別於預期
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### BE-33 小華最後在線 T+25 條件下的 moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /moves、savedGame、members
- **意圖**：防止暫離但未到期的下一手被誤當成報到
- **前置條件**：Fixture「HTTP 小華先手空盤」；小明最後 T0，小華每 4 秒 sync 至 T+24，最後 sync 於 T+25
- **輸入**：T+30，小華原憑證送 {operationId:新ID,gameId:原棋局ID,turnNumber:1,columnNumber:1}
- **觀測通道**：回應；立即以新連線 savedGame、members 首讀，之後才可同步
- **預期輸出**：409 GAME_PAUSED。保存 in_progress、勝方 無，小華仍在席
- **必須不變**：棋步仍空；仍可讀席位的 lastSeenAt 不變
- **預期 Red**：HTTP 狀態正確但首讀結果或勝方有別於預期
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### BE-34 到期後重播原成功建房

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D2、D3／POST /api/online/rooms、savedGame、members
- **意圖**：防止重播成功時漏套用期限規則
- **前置條件**：Fixture「HTTP 空盤」；保留 小明原 create 的權杖、完整 body、HTTP 狀態及收據。小明 T0，小華每 4 秒同步至 T+24 再於 T+28 同步
- **輸入**：T+30 小明按原憑證、原目標及同一份 body 重播 小明原 create
- **觀測通道**：HTTP 回應；savedGame、members、moves 首讀，期間沒有額外 sync
- **預期輸出**：201、原收據深層相同，room 是 finished、timeout、小華勝 的現況，canAct=false、messages=[]。保存對應棋局結果
- **必須不變**：棋步、原會員 ID、最後在線時間與原值相同
- **預期 Red**：回原收據但回覆仍為 playing，或 savedGame 仍 in_progress（應裁定組）
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-35 到期後重播原成功加入

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D2、D3／POST /join、savedGame、members
- **意圖**：防止重播成功時漏套用期限規則
- **前置條件**：Fixture「HTTP 小華建房對局」；保留 小明原 join（小華建房） 的權杖、完整 body、HTTP 狀態及收據。小明 T0，小華每 4 秒同步至 T+24 再於 T+25 同步
- **輸入**：T+30 小明按原憑證、原目標及同一份 body 重播 小明原 join（小華建房）
- **觀測通道**：HTTP 回應；savedGame、members、moves 首讀，期間沒有額外 sync
- **預期輸出**：201、原收據深層相同，room 是 paused、in_progress、無勝方 的現況，canAct=false、messages=[]。保存對應棋局結果
- **必須不變**：棋步、原會員 ID、最後在線時間與原值相同
- **預期 Red**：回原收據但回覆仍為 playing，或 savedGame 仍 in_progress（應裁定組）
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-36 到期後重播原成功準備

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D2、D3／POST /ready、savedGame、members
- **意圖**：防止重播成功時漏套用期限規則
- **前置條件**：Fixture「HTTP 空盤」；保留 小明原 ready 的權杖、完整 body、HTTP 狀態及收據。小明 T0，小華每 4 秒同步至 T+24 再於 T+28 同步
- **輸入**：T+30 小明按原憑證、原目標及同一份 body 重播 小明原 ready
- **觀測通道**：HTTP 回應；savedGame、members、moves 首讀，期間沒有額外 sync
- **預期輸出**：200、原收據深層相同，room 是 finished、timeout、小華勝 的現況，canAct=false、messages=[]。保存對應棋局結果
- **必須不變**：棋步、原會員 ID、最後在線時間與原值相同
- **預期 Red**：回原收據但回覆仍為 playing，或 savedGame 仍 in_progress（應裁定組）
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-37 到期後重播原成功落子

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D2、D3／POST /moves、savedGame、members
- **意圖**：防止重播成功時漏套用期限規則
- **前置條件**：Fixture「HTTP 一手棋」；保留 小明原第 1 手、欄 1 的權杖、完整 body、HTTP 狀態及收據。小明 T0，小華每 4 秒同步至 T+24 再於 T+28 同步
- **輸入**：T+30 小明按原憑證、原目標及同一份 body 重播 小明原第 1 手、欄 1
- **觀測通道**：HTTP 回應；savedGame、members、moves 首讀，期間沒有額外 sync
- **預期輸出**：200、原收據深層相同，room 是 finished、timeout、小華勝 的現況，canAct=false、messages=[]。保存對應棋局結果
- **必須不變**：棋步、原會員 ID、最後在線時間與原值相同
- **預期 Red**：回原收據但回覆仍為 playing，或 savedGame 仍 in_progress（應裁定組）
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### FE-05 雙頁斷線、原頁返回與逾期裁定

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／同步與重整路徑
- **意圖**：防止原頁重回時失去一手棋或錯過逾時結果
- **前置條件**：Fixture「瀏覽器雙席」；使用兩個獨立對局分支，環境段「時間」
- **輸入**：
  1. 小明在欄 1 下第 1 手，等兩頁顯示已確認棋步後隔離小華連線。
  2. 維持小明同步，讓小華最後在線時點經過整 5 秒。
  3. 續局分支在距小華最後在線 29 秒接回原頁並重整。
  4. 另一房重做步驟 1–2，小華維持斷線，讓距其最後在線達 30 秒，再恢復其頁面連線。
- **觀測通道**：原分頁座位、棋盤、欄位可用性與畫面結果
- **預期輸出**：
  1. 房碼一致，兩頁看到底列第 1 欄紅棋及輪到小華。
  2. 小明看到「等待重連」，所有欄停用，保留一手盤面。
  3. 小華看到原座位、一手盤面與「輪到你了」，小明看到「等待對手落子」。
  4. 兩頁顯示小明逾時獲勝及停盤，逾期頁面恢復連線後結果相同。
- **必須不變**：每個房間從步驟 1 後的房碼、席位與棋步位置相同
- **預期 Red**：29 秒重整變成訪客或 30 秒後仍能落子
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-06 離房確認後對手看見認輸

- **類型**：TDD Slice
- **介面／seam**：F3／離房路徑
- **意圖**：防止對手看不到認輸結果
- **前置條件**：Fixture「瀏覽器雙席」；小明已在欄 1 下第一手
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華棋盤、勝方與欄操作
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，欄停用
- **必須不變**：第一手位置及手數相同
- **預期 Red**：小華仍能下第 2 手
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-07 驗證

#### BE-38 合法純文字可按序讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET /messages
- **意圖**：防止已確認訊息讀回時錯序
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：小明送 {operationId:新ID,messageText:你好}，小華送 {operationId:新ID,messageText:<b>將軍</b>}，兩人各 GET /messages
- **觀測通道**：命令、各 GET 回應、savedGame、members
- **預期輸出**：兩個 200 收據序號 1、2，兩份清單均按序為 (1,小明,你好)、(2,小華,<b>將軍</b>)，senderMemberId 各自正確
- **必須不變**：原棋盤、輪替、棋步、結果及 lastSeenAt 不變
- **預期 Red**：第二位讀到反序或作者錯置
- **需求依據**：FR-012、FR-014、FR-015、SC-005、US3-1

#### BE-39 聊天重送不多占序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET /messages
- **意圖**：防止同一訊息併發重播多寫入
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：小明同時送兩個 {operationId:同一新ID,messageText:你好}
- **觀測通道**：兩次回應及 GET /messages
- **預期輸出**：兩次 200 回原收據，恰一則序號 1、小明、你好
- **必須不變**：棋局、棋步與時間戳相同
- **預期 Red**：清單有兩則你好
- **需求依據**：FR-012、FR-016

#### BE-40 純空白的字數界線

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET /messages
- **意圖**：防止碼位與空白規則錯誤判定 純空白
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小明送 {operationId:新ID,messageText:"  "}，字串恰為兩個 U+0020
- **觀測通道**：命令回應及 GET /messages
- **預期輸出**：回 400 MESSAGE_BLANK
- **必須不變**：原兩則仍在序號 1、2，順序與內容相同；盤面與輪替相同
- **預期 Red**：回 200 且出現第三則
- **需求依據**：FR-013、US3-2

#### BE-41 101 碼位的字數界線

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET /messages
- **意圖**：防止碼位與空白規則錯誤判定 101 碼位
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小明送 {operationId:新ID,messageText:一共 101 個「好」}
- **觀測通道**：命令回應及 GET /messages
- **預期輸出**：回 400 MESSAGE_TOO_LONG
- **必須不變**：原兩則仍在序號 1、2，順序與內容相同；盤面與輪替相同
- **預期 Red**：回 200 且出現第三則
- **需求依據**：FR-013、US3-2

#### BE-42 100 補充平面碼位的字數界線

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET /messages
- **意圖**：防止碼位與空白規則錯誤判定 100 補充平面碼位
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小明送 {operationId:新ID,messageText:一共 100 個「😀」}
- **觀測通道**：命令回應及 GET /messages
- **預期輸出**：回 200，原字串序號 3
- **必須不變**：原兩則仍在序號 1、2，順序與內容相同；盤面與輪替相同
- **預期 Red**：回 MESSAGE_TOO_LONG
- **需求依據**：FR-013、US3-2

#### BE-43 房外不得讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET /messages
- **意圖**：防止房碼讓房外訪客取得聊天權限
- **前置條件**：Fixture「HTTP 兩則訊息」；小美持有房碼與自己的憑證
- **輸入**：小美向同一 roomId GET /messages，無 body
- **觀測通道**：小美回應、小華 GET /messages
- **預期輸出**：403 ROOM_FORBIDDEN，回應未揭露訊息
- **必須不變**：原兩則的訊息順序與內容相同
- **預期 Red**：小美收到 200 或看到原訊息
- **需求依據**：FR-013、SC-005、US3-2

#### BE-44 房外不得發送訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST /messages
- **意圖**：防止房碼讓房外訪客取得聊天權限
- **前置條件**：Fixture「HTTP 兩則訊息」；小美持有房碼與自己的憑證
- **輸入**：小美向同一 roomId POST /messages，{operationId:新ID,messageText:冒用}
- **觀測通道**：小美回應、小華 GET /messages
- **預期輸出**：403 ROOM_FORBIDDEN，回應未揭露訊息
- **必須不變**：原兩則的訊息順序與內容相同
- **預期 Red**：小美收到 200 或看到原訊息
- **需求依據**：FR-013、SC-005、US3-2

#### BE-45 訊息在重啟後恢復順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／GET /messages
- **意圖**：防止已確認訊息留在記憶體
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：T+1 正常重啟 HTTP，保留 MySQL，小明、小華以原憑證讀清單
- **觀測通道**：重啟前後 GET 回應、savedGame
- **預期輸出**：兩份均為原序號、發送者與原字串
- **必須不變**：原棋步、先手與結果相同
- **預期 Red**：新服務讀回 []
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-46 到期後 GET 拒絕且不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3／GET /messages、savedGame、members
- **意圖**：防止聊天查詢替到期者續期
- **前置條件**：Fixture「HTTP 兩則訊息」；小明 T0，小華每 4 秒同步至 T+28
- **輸入**：T+30 小明以原憑證 GET /messages，期間不主動呼叫其它端點
- **觀測通道**：回應及 members 首讀
- **預期輸出**：403 ROOM_FORBIDDEN，回應未揭露訊息
- **必須不變**：小明 lastSeenAt=T0，已確認棋步相同
- **預期 Red**：回 200 洩漏原訊息或 lastSeenAt=T+30
- **需求依據**：FR-010、FR-013、US3-2

#### BE-47 小明發訊遇上 30 秒期限且小華最後在線 T+28

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST、GET /messages、savedGame、members
- **意圖**：防止發訊被當成報到而錯判逾時
- **前置條件**：Fixture「HTTP 兩則訊息」；小明 T0、小華每 4 秒 sync 至 T+24，最後 T+28
- **輸入**：T+30 小明以原憑證送 {operationId:新ID,messageText:到了}
- **觀測通道**：回應、獨立連線 savedGame 與 members 首讀、小華 GET /messages（不更新在線或棋局）
- **預期輸出**：403 RECONNECT_EXPIRED，房間可見與保存裁定依 finished、timeout、小華勝，訊息恰有原兩筆。拒絕組從 savedGame 確認結果，成功組另從回應快照確認。
- **必須不變**：雙方 lastSeenAt 與前值相同，原棋步與原兩則不變
- **預期 Red**：回應可能正確，但小華或小明的 lastSeenAt 變成 T+30，或 first savedGame 的結果與時序不符
- **需求依據**：FR-010、FR-012、FR-013、FR-015、FR-016

#### BE-48 小華發訊遇上 30 秒期限且小華最後在線 T+28

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST、GET /messages、savedGame、members
- **意圖**：防止發訊被當成報到而錯判逾時
- **前置條件**：Fixture「HTTP 兩則訊息」；小明 T0、小華每 4 秒 sync 至 T+24，最後 T+28
- **輸入**：T+30 小華以原憑證送 {operationId:新ID,messageText:到了}
- **觀測通道**：回應、獨立連線 savedGame 與 members 首讀、小華 GET /messages（不更新在線或棋局）
- **預期輸出**：200，receipt.message.sequenceNumber=3，房間可見與保存裁定依 finished、timeout、小華勝，訊息原兩筆及第 3 筆「到了」。拒絕組從 savedGame 確認結果，成功組另從回應快照確認。
- **必須不變**：雙方 lastSeenAt 與前值相同，原棋步與原兩則不變
- **預期 Red**：回應可能正確，但小華或小明的 lastSeenAt 變成 T+30，或 first savedGame 的結果與時序不符
- **需求依據**：FR-010、FR-012、FR-013、FR-015、FR-016

#### BE-49 小華發訊遇上 30 秒期限且小華最後在線 T+25

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST、GET /messages、savedGame、members
- **意圖**：防止發訊被當成報到而錯判逾時
- **前置條件**：Fixture「HTTP 兩則訊息」；小明 T0、小華每 4 秒 sync 至 T+24，最後 T+25
- **輸入**：T+30 小華以原憑證送 {operationId:新ID,messageText:到了}
- **觀測通道**：回應、獨立連線 savedGame 與 members 首讀、小華 GET /messages（不更新在線或棋局）
- **預期輸出**：200，receipt.message.sequenceNumber=3，房間可見與保存裁定依 paused、in_progress、無勝方，訊息原兩筆及第 3 筆「到了」。拒絕組從 savedGame 確認結果，成功組另從回應快照確認。
- **必須不變**：雙方 lastSeenAt 與前值相同，原棋步與原兩則不變
- **預期 Red**：回應可能正確，但小華或小明的 lastSeenAt 變成 T+30，或 first savedGame 的結果與時序不符
- **需求依據**：FR-010、FR-012、FR-013、FR-015、FR-016

#### BE-50 到期發訊重播保留原收據與受限快照 T+25

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST、GET /messages、savedGame、members
- **意圖**：防止原發訊重取洩露聊天或略過期限裁定
- **前置條件**：Fixture「HTTP 兩則訊息」；保留小明原「你好」請求與成功回應；小明 T0，小華每 4 秒 sync 至 T+24，最後 T+25
- **輸入**：T+30 以小明原憑證和原 body 重送第一則「你好」
- **觀測通道**：重播回應後首讀 savedGame、members，再小華 GET /messages
- **預期輸出**：200、原收據深層相同且 receipt.message 是原序號 1；room.canAct=false、room.messages=[]；房間及持久結果為 paused、in_progress、無勝方
- **必須不變**：兩席時間、原兩筆訊息及棋步相同
- **預期 Red**：回原收據但房間 messages 含訊息，或應 timeout 組首讀仍 in_progress
- **需求依據**：FR-010、FR-013、FR-015、FR-016

#### BE-51 到期發訊重播保留原收據與受限快照 T+28

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST、GET /messages、savedGame、members
- **意圖**：防止原發訊重取洩露聊天或略過期限裁定
- **前置條件**：Fixture「HTTP 兩則訊息」；保留小明原「你好」請求與成功回應；小明 T0，小華每 4 秒 sync 至 T+24，最後 T+28
- **輸入**：T+30 以小明原憑證和原 body 重送第一則「你好」
- **觀測通道**：重播回應後首讀 savedGame、members，再小華 GET /messages
- **預期輸出**：200、原收據深層相同且 receipt.message 是原序號 1；room.canAct=false、room.messages=[]；房間及持久結果為 finished、timeout、小華勝
- **必須不變**：兩席時間、原兩筆訊息及棋步相同
- **預期 Red**：回原收據但房間 messages 含訊息，或應 timeout 組首讀仍 in_progress
- **需求依據**：FR-010、FR-013、FR-015、FR-016

#### FE-07 兩位玩家交換訊息後重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4／聊天清單及原頁重整
- **意圖**：防止原頁恢復後讀到錯序或向房外提供訊息
- **前置條件**：Fixture「瀏覽器雙席」；小明先落欄 1；小美獨立頁持自己憑證
- **輸入**：
  1. 小明在聊天室填「你好」並傳送。
  2. 小華填字面 `<b>將軍</b>` 並傳送。
  3. 小明原頁重整，小美以房外身分讀該房訊息。
- **觀測通道**：兩房內頁面聊天清單、純文字節點、棋盤與回合，小美頁面及 API 回應
- **預期輸出**：
  1. 兩房內頁面各顯示一則「小明：你好」。
  2. 兩房內頁面依序出現兩則，第二則發送者小華且字面包含尖括號。
  3. 小明恢復原席及原兩則順序，仍為一手且輪小華；小美零則，讀取遭拒。
- **必須不變**：原棋盤、手數與輪替相同
- **預期 Red**：重整後次序顛倒，或小美取得非空清單
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-08 無效文字保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止拒絕無效訊息時抹去草稿
- **前置條件**：Fixture「瀏覽器雙席」；小華先送一則「你好」
- **輸入**：小明先輸入兩個空格並傳送，再輸入 101 個「好」嘗試傳送
- **觀測通道**：聊天提示、輸入值、原清單及盤面
- **預期輸出**：分別顯示「請輸入訊息」與「訊息最多 100 字」，各自的草稿保留
- **必須不變**：原一則與棋盤相同
- **預期 Red**：超長提示出現但輸入框清空
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 對手 2 秒內看到確認棋步與新回合 | Acceptance Journey | FE-01 | 同一單調時鐘對每次有效落子有直接期限斷言 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-03、BE-09 |
| FR-003 | US1 | BE-06、FE-01 |
| FR-004 | US1 | BE-07、BE-10、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-10、BE-12、BE-13、BE-14、BE-15、BE-16、BE-19、DB-15 |
| FR-006 | US1 | BE-18、BE-20、BE-21、FE-01 |
| FR-007 | US1 | BE-08、BE-09 |
| FR-008 | US2 | DB-07、DB-08、DB-09、DB-10、DB-11、BE-22、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、FE-06 |
| FR-009 | US2 | DB-03、DB-04、DB-05、DB-06、BE-23、FE-05 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、FE-05、BE-46、BE-47、BE-48、BE-49、BE-50、BE-51、DB-13、DB-14、DB-15 |
| FR-011 | US2 | BE-24、BE-27、FE-05 |
| FR-012 | US3 | BE-38、BE-39、BE-45、BE-47、BE-48、BE-49、FE-07 |
| FR-013 | US2、US3 | BE-25、BE-34、BE-35、BE-36、BE-37、BE-40、BE-41、BE-42、BE-43、BE-44、BE-46、BE-47、BE-48、BE-49、BE-50、BE-51、FE-07、FE-08 |
| FR-014 | US3 | BE-38、FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-07、BE-10、BE-18、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、FE-05、BE-38、BE-45、BE-47、BE-48、BE-49、BE-50、BE-51、FE-07、DB-13、DB-14、DB-15 |
| FR-016 | US1、US2、US3 | BE-02、BE-03、BE-04、BE-05、BE-06、BE-11、BE-17、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、BE-22、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-39、BE-47、BE-48、BE-49、BE-50、BE-51、DB-14 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-11 |
| SC-004 | US2、US3 | FE-05、BE-45、FE-07 |
| SC-005 | US3 | BE-38、BE-43、BE-44、FE-07 |

- FR-016 與 SC-003 的實際併發與重播收據由後端斷言，畫面沒有同一操作的原始收據與提交觀測。
- FR-017、FR-018、NFR-001、SC-002 由前端斷言，後端不提供模式呈現、樣式或對手畫面計時。
- FR-005 非法請求及確切狀態碼優先在 HTTP 斷言，正常 UI 會禁止送出部分非法操作。

## 風險與未涵蓋

- 參考實作只提供部分宣告與讀取摘錄，執行環境、遷移、真 HTTP 接線與業務時鐘待實作後驗證。測試組目前為規劃。
- HTTP online profile 有定時評估。若缺少可驗證的停排程或寫入者與提交順序證據，HTTP 的回應與首讀只驗結果及截至首讀的保存，不能證明由哪個請求寫入。無背景的直接 Store 案例證明相應公開邊界的持久化效果。聊天與部分重播缺等價公開直接入口。
- FR-017 只保護可取得的既有模式入口、重力與輪替，參考資料未提供 AI 策略或完整基線。先手來源的兩個輸出可驗，抽籤統計分布不在規格內。
- NFR-001 只涵蓋規定的本機前景環境。規格無遠端延遲門檻。

### 反向檢查與公開邊界選擇

| 情境 | 能掩蓋錯誤的事件 | 保留的斷言及其邊界 |
| --- | --- | --- |
| 暫離門檻與拒絕落子 | 頁面同步能使暫離者返回，也能先寫暫停。排程能先改成 paused | BE-23 用當手、相同棋盤及相同資格，只變時間。拒絕後首讀棋步及在線時間，再 sync 觀察暫停。Store savedGame 查不到 persisted room.status，不能據此歸因暫停寫入者 |
| 到期者落子與在線當手落子 | 背景或 sync 可以先提交 timeout，讓 HTTP 的 403/409 仍正確 | BE-28、BE-29 保留 HTTP 原權杖、錯誤與首讀。DB-07、DB-08 傳入等價的原席 tokenHash 與當手資格，隔離時鐘、HTTP 與排程，首讀可抓到漏持久化。領域 play 只驗行棋，evaluate 只算結果。addMove 無授權，三者不能取代 |
| 到期者離房、在線勝方離房、仍暫離對手離房 | 同步若先行，會把暫離對手變成在線勝者。背景可先存已生效 timeout | BE-30～BE-32 保留原角色和 HTTP。DB-09～DB-11 直接 Store leave 使用原 tokenHash 與 Clock，首讀分別驗逾時者仍有原席、於已生效終局離席不改判、暫離對手離席判認輸。領域 resign 無交易，sync 不是離房，Store members 無法讀離席後的舊時間戳 |
| 原身分返回與延後評估 | sync 會寫最後在線並可補裁定，排程不會使玩家返回 | DB-03～DB-06 直接評估並唯讀，分開驗歷史截止、雙到期及尚在等待。DB-13 單獨使用具資格對手的 sync，首讀驗報到及勝方。DB-14 驗已保存結果跨下一次評估。BE-24～BE-27 及 FE-05 另外保留真接線與可見結果 |
| 重播原建房、加入、準備、落子 | 原收據仍相同，但裁定可被排程先寫；後續 sync 會補寫 | BE-34～BE-37 同時驗原收據與首讀保存。DB-12 的 Store play 保留相同棋局、原 tokenHash、請求摘要及原 ID，隔離後可驗落子重播不重做且負責保存。registerRoom、joinRoom、ready 宣告雖帶摘要，未證明其直接邊界具同一跨期限重播的快照裁定責任。保留 HTTP、限制寫入者主張 |
| 合法發訊、到期發訊與發訊重播 | 錯誤地把發訊當作在線可能先判勝，也可能在後續 sync 後看不到額外續期。排程可先保存終局 | BE-47～BE-51 原角色、時間及訊息授權各自確立，首讀 members、savedGame，再由未到期對手 GET 清單。GET messages 依合約只讀，不能當同效發訊；未提供帶原憑證及交易的直接發訊入口。HTTP 結果及首讀仍有效，歸因需控制排程或有寫入順序證據 |
| 回應拒絕但悄悄寫入、收據重覆或回應事後被修復 | 重新落子、重設或補同步能掩蓋不一致 | BE-11 以唯一提交消除併發重覆。BE-12～BE-17、BE-19 首讀 savedGame，無需同步。DB-15 專門檢查成功落子未續期。BE-39、BE-43、BE-44 首讀訊息清單攔截暗寫或洩漏 |
| 畫面短暫回退 | 下一輪正確輪詢把舊盤修復，最終畫面仍正確 | FE-02 在指定回應交付與下一次更新之間讀畫面。FE-01 以真兩頁觀察每次更新，也保留 NFR 證據 |
