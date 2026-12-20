# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：路徑以 project 為專案根。功能輸入均位於 `specs/001-connect-four-online/`，包括 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md；沒有獨立通知端點。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史清單屬 spec.md 的 Out of Scope，未列入首版。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先驗雙席進房、準備、合法棋步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用 US1 建立已確認棋步及雙席。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用 US1 入房與原棋步，沿用 US2 原身分、到期及續局控制。 |

- US1 驗證基礎同步，US2 驗證期限裁定，US3 使用相同狀態驗證訊息權限。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5 與 §4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml online_rooms、online_room_members、online_operation_receipts | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml online_games、online_moves | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml online_room_presence | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml online_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1～B4、D1～D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4 | mvn -f connect-four/backend/pom.xml verify |
| 前端畫面測試 | F1～F4 | Node test runner 狀態測試、Playwright Chromium 雙頁整合 | npm --prefix connect-four/frontend test；npm --prefix connect-four/frontend run test:e2e |

應用端點與測試規劃均待實作；依 research.md §1–4 選用公開宣告。D4 從 B4 契約跨重啟取證，沒有已宣告的公開訊息 Store 方法。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| OnlineRoomStore.createRoom、addMember、members | D1 | US1 | 會員或唯一有效席未保存 | HTTP 身分與錯誤回應 |
| OnlineRoomStore.createGame、addMove、savedGame、moves | D2 | US1、US2 | 已提交棋步與結果遺失 | 瀏覽器呈現 |
| OnlineRoomStore.sync、play、leave、assessRooms；members、savedGame、moves | D3、D2、D1 | US2 | 可隔離的期限處理、最後在線與提交結果錯誤 | HTTP 授權、排程接線 |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1 | US1、US2 | 准入、準備及收據錯誤 | 頁面入口 |
| POST /api/online/rooms/{roomId}/moves | B2 | US1、US2 | 重力、手數、行棋資格與唯一裁定錯誤 | 頁面何時顯示 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | US1、US2、US3 | 續期、認輸、釋位與恢復回應錯誤 | 排程是否先寫入 |
| POST 與 GET /api/online/rooms/{roomId}/messages | B4、D4 | US3 | 訊息順序、到期身份、收據與重啟資料錯誤 | DOM 是否用文字節點 |

### 前端畫面測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| 模式選單、線上房間與準備 | F1 | US1 | 入口、座位與樣式錯誤 | 交易競態 |
| 雙頁欄按鈕、手數與勝負畫面 | F2 | US1、US2 | 錯回合、延遲、舊版本覆蓋 | 哪一交易寫入保存值 |
| 離開、離線、重整原頁 | F3 | US2 | 暫停或原座位再開錯誤 | 精確判定寫入來源 |
| 聊天室、重整及訊息 DOM | F4 | US3 | 錯序、錯誤提示或將文字解成標記 | 資料庫索引及提交方式 |

公開讀寫能力依 research.md §3–4 與 reference/connect-four/backend 的 OnlineRoomStore、OnlineRoomService、OnlineRoom、OnlineTestEnvironment 及 OnlinePresenceScheduler。Store 的 members、moves、savedGame 讀取摘錄只做 SELECT，另用連線讀取已提交資料；POST sync 同時是報到，會改變時間及裁定。GET messages 依合約唯讀。排程每秒可能觸發 Store.assessRooms；精確歸因取決於用例的執行邊界。

## 測試資料與環境

### 環境

- **資料庫**：每案全新隔離 MySQL 8.4 `connect_four_test` 並套用 Flyway；重啟案例只重啟服務，保留該案資料。HTTP 邊界使用獨立測試埠，雙頁驗收埠為 8194、5194（research.md §2、§4）。Store 單寫入者案例在資料庫初始化後關閉 HTTP context 及其排程，保持 MySQL 存活，透過公開 JDBC 連線來源與 Store 建立前提及觀察。
- **時間**：T0=2026-12-13T00:00:00Z，T+n 為 T0 後 n 秒；非邊界整合固定 T0。已到期席最後在線 T0 的期限為 T+30s，小華 T+10s 的期限為 T+40s 且從 T+15s 暫離；若 T+27s 才最後在線，T+30s 仍在線。後端使用可控業務時鐘（research.md §3–4）。
- **先手**：一般固定小明紅席先下、小華黃席；BE-07 分別指定兩席抽籤結果。BrowserContext 每人獨立，原分頁重整保留身分。
- **雙頁量測**：同機兩前景頁保持連線且無外加網路延遲。用同一單調時鐘，成功確認回應到達送子頁時起算，對手畫面同時出現棋步及新回合時停止。每次驗 FE-01 的六次轉手及第七手終局。
- **資料層輸入**：R、G、A、B、C 分別為測試指定 UUID 00000000-0000-4000-8000-000000000101 至 00000000-0000-4000-8000-000000000105；HA、HB、HC 為分別由 32 個十六進位位元組 01、02、03 構成的獨立測試雜湊；H10、H20 為由 32 個 10、20 構成的固定請求雜湊，O10、O20 用同尾號的 operationId。所有符號只用於 Store 有對應參數的案例。
- **HTTP 請求**：小明、小華、小美使用各自生成的不同高熵 Bearer；roomId 及棋局 id 引用建立／開局回應，JSON 中〔…〕是替換指示。字串及欄序以原值輸入，重送保持原 body 和憑證。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 新分頁 | 小明、小華、小美，獨立身分 | 開各自的首頁，HTTP 由各席合法格式的 Bearer 發起。 | US1 BE-01 起，資料空白可直接準備 |
| 資料層單席 | R，房碼 H7K9Q2，小明 A | createRoom(R,H7K9Q2,A,小明,HA,T0)。 | US1 DB-01 之後 |
| 資料層一手 | R、G、小明 A、小華 B、第一手欄 1 | 資料層單席 + addMember(R,B,小華,YELLOW,HB,T0)、createGame(R,G,A,T0)、addMove(G,1,1)。 | US1 DB-03 之後 |
| 單席等候 | 小明與產生的房碼 | 小明 POST /api/online/rooms，operationId 尾號 000000000001，nickname=小明。 | US1 BE-01 之後 |
| 雙席等候 | 小明、小華、同房 | 單席等候 + 小華 POST /api/online/rooms/join，operationId 尾號 000000000002，nickname=小華，code 為生成房碼。 | US1 BE-02 之後 |
| 空棋局 | 小明先手的空盤 | 雙席等候 + 小明、小華分別 POST /api/online/rooms/{roomId}/ready，operationId 尾號 000000000004、000000000005。 | US1 BE-07 之後 |
| 棋局一手 | 第 1 欄底列紅棋，輪到小華 | 空棋局 + T0 小明 POST /api/online/rooms/{roomId}/moves，operationId 尾號 000000000006，gameId 取開局回應，turnNumber=1、columnNumber=1。 | US1 BE-09 之後 |
| 直連四終局 | 小明獲勝，7 手 | 空棋局 + 從小明開始交替 POST /api/online/rooms/{roomId}/moves，各手用不同鍵、正確手數、欄 1、2、1、2、1、2、1。 | US1 BE-17 之後 |
| 等候已離席 | 小明未準備、原小華席釋出 | 雙席等候 + 小明 POST /api/online/rooms/{roomId}/ready（鍵尾號 000000000004），小華 POST /api/online/rooms/{roomId}/leave（000000000010），保存原收據。 | US1 BE-23 之後 |
| 直連四頁面可重建 | 各自頁面已建房加入及準備的空盤 | 依 FE-01 操作至雙方按「準備」，開局後停在第一手之前。 | US1 FE-01 之後 |
| 期限分歧一手 | 原 T0 的一手棋局，只有指定席再確認在線 | 棋局一手 + 禁止額外玩家請求；用原席 POST /api/online/rooms/{roomId}/sync 無內容，於各案指定的 T+10s 或 T+27s 只確認仍有期限的一席。 | US1 BE-27 之後 |
| 逾期等待 | 一席已到期，小華仍有期限且暫離 | 期限分歧一手令小華最後在線 T+10s；T+30s 小明 POST /api/online/rooms/{roomId}/sync 讀到 paused。 | US2 BE-34 之後 |
| 聊天兩則 | 小明「你好」序 1、小華「輪到我」序 2 | 棋局一手 + T0 兩席依序 POST /api/online/rooms/{roomId}/messages，operationId 尾號 000000000031、000000000032，messageText 分別為「你好」與「輪到我」。 | US3 BE-45 之後 |

七手直連四的紅棋在欄 1 的第 1–4 列。棋步座標自底向上，board 陣列由頂向底。42 手才滿盤，BE-20 勝方為後手，BE-21 無連線。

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

- `欄位=值`、等於、逐欄相同均作相同型別的精確值比對；先手、勝方及席位名稱用原席的 id 代入。
- 「不變」及「原」表示與輸入前已觀察或建立的資料深層相等。棋步序列省略棋局 id 時只比手數與欄。
- 「恰好」數量及集合完全相符；「有序」逐項同位置相符。「包含」搜尋指定項目；「無／不含」檢查指定資料不存在，受限列表 [] 檢查為空陣列。
- 畫面提示比對可見文字，樣式比對計算後的色值等價，停用表示使用者無法觸發操作。2 秒內是兩個指定時間點差值小於或等於 2000 毫秒。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證。

#### DB-01 建房提交後讀回原席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止保存建房時漏掉原席
- **前置條件**：環境「資料庫」、環境「時間」
- **輸入**：createRoom(R,H7K9Q2,A,小明,HA,T0)
- **觀測通道**：獨立連線 members(R)
- **預期輸出**：成員恰好為小明，id=A，seat=RED，ready=false，lastSeenAt=T0。
- **必須不變**：無。輸入前尚無受測房間。
- **預期 Red**：members(R) 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 同席競爭只保存一位

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.addMember、members
- **意圖**：防止同一有效席位容納兩人
- **前置條件**：Fixture「資料層單席」
- **輸入**：並行 addMember(R,B,小華,YELLOW,HB,T0) 與 addMember(R,C,小美,YELLOW,HC,T0)；等待兩操作返回
- **觀測通道**：兩回傳與獨立連線 members(R)
- **預期輸出**：恰好一次 true；恰好兩席，小明與唯一成功者。
- **必須不變**：小明的席位、準備及時間等於輸入前。
- **預期 Red**：兩次 true，查到兩筆 YELLOW。
- **需求依據**：FR-002、FR-016

#### DB-03 確認棋步按手數讀回

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、addMove、moves、savedGame
- **意圖**：防止重建棋局時漏讀已提交的棋步
- **前置條件**：Fixture「資料層單席」
- **輸入**：addMember(R,B,小華,YELLOW,HB,T0)；createGame(R,G,A,T0)；依序 addMove(G,1,1)、addMove(G,2,2)
- **觀測通道**：獨立連線唯讀 OnlineRoomStore.savedGame(R) 與 moves(G)
- **預期輸出**：savedGame(R) 的 id=G、firstMemberId=A、result=in_progress；moves 有序等於 [(G,1,1),(G,2,2)]。
- **必須不變**：無。輸入前尚無受測棋局及棋步。
- **預期 Red**：第二筆落子已提交，fresh read 只讀到第一手。
- **需求依據**：FR-015

#### BE-01 建房回傳可分享房碼

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建房未分配可用原席
- **前置條件**：Fixture「新分頁」
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000001","nickname":"小明"}
- **觀測通道**：HTTP 回應
- **預期輸出**：201；room.status=waiting，room.code 為非空，members 恰好一席，暱稱小明，youMemberId 等於該席 id。
- **必須不變**：無。輸入前尚無受測房間。
- **預期 Red**：201 但 members 為空。
- **需求依據**：FR-001

#### BE-02 朋友取得同房不同席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止加入誤建第二間房
- **前置條件**：Fixture「單席等候」
- **輸入**：小華 {"operationId":"00000000-0000-4000-8000-000000000002","code":"〔建房回應的 room.code〕","nickname":"小華"}
- **觀測通道**：HTTP 回應
- **預期輸出**：201；room.id 等於建房的 id，雙席為小明與小華，youMemberId 為小華且不同於小明。
- **必須不變**：小明原座位不變。
- **預期 Red**：201 但回傳另一個房間 id。
- **需求依據**：FR-001

#### BE-03 第三人不能擠入雙席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止第三人替換已占用席位
- **前置條件**：Fixture「雙席等候」
- **輸入**：小美 {"operationId":"00000000-0000-4000-8000-000000000003","code":"〔建房回應的 room.code〕","nickname":"小美"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：409 ROOM_FULL；仍只有原兩席。
- **必須不變**：小明與小華的席位和在線時間等於輸入前。
- **預期 Red**：201，小美取代小華。
- **需求依據**：FR-002、US1-2

#### BE-04 未知房碼遭拒

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止未配置的房碼建立出席位
- **前置條件**：Fixture「新分頁」與環境「資料庫」
- **輸入**：小美 {"operationId":"00000000-0000-4000-8000-000000000003","code":"MISSING1","nickname":"小美"}
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND。
- **必須不變**：無。輸入前尚無受測房間。
- **預期 Red**：201 回傳新席位。
- **需求依據**：FR-002

#### BE-05 准入同鍵重送

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms、POST /api/online/rooms/join
- **意圖**：防止准入的同一操作得到不同收據
- **前置條件**：Fixture「雙席等候」
- **輸入**：各自在原 actor 下重送原始建房 {"operationId":"00000000-0000-4000-8000-000000000001","nickname":"小明"}、加入 {"operationId":"00000000-0000-4000-8000-000000000002","code":"〔建房回應的 room.code〕","nickname":"小華"}（兩組獨立資料）
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：兩組均 201，各 receipt 逐欄等於自己的首次成功收據。
- **必須不變**：席位識別、數量與時間等於輸入前。
- **預期 Red**：重送 join 回 ALREADY_JOINED。
- **需求依據**：FR-016

#### BE-06 操作識別改內容拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止相同身分與操作鍵改內容仍被接受
- **前置條件**：Fixture「雙席等候」
- **輸入**：小華 {"operationId":"00000000-0000-4000-8000-000000000002","code":"〔建房回應的 room.code〕","nickname":"小花"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：原兩席資料等於輸入前。
- **預期 Red**：201 且暱稱改為小花。
- **需求依據**：FR-016

#### BE-07 雙方準備開一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止第一人準備就開局
- **前置條件**：Fixture「雙席等候」；環境先手資料列分別固定小明與小華
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000004"}；小華 {"operationId":"00000000-0000-4000-8000-000000000005"}。同一資料列不改抽籤結果。
- **觀測通道**：每次 HTTP 回應與唯讀 savedGame(roomId)
- **預期輸出**：首回應 200，只有小明 ready=true，game=null 且 savedGame 為空；第二回應 200，兩人 ready=true，playing，6×7 全 null，moveCount=0，turnNumber=1，firstMemberId 與 currentMemberId 等於環境指定席。
- **必須不變**：兩席的 id、暱稱與席色等於輸入前。
- **預期 Red**：小明一準備即讀到已保存棋局。
- **需求依據**：FR-003

#### BE-08 重送準備保留唯一棋局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止重送最後準備打開第二局
- **前置條件**：Fixture「空棋局」
- **輸入**：小華並行重送兩次 {"operationId":"00000000-0000-4000-8000-000000000005"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：200，receipt 等於首次；savedGame.id 與首次相同。
- **必須不變**：棋局識別、先手及既有棋步等於輸入前。
- **預期 Red**：兩次 200 但回新 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-09 落子提交一次向下落並換手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法落子沒有依最低空格及輪流順序確認
- **前置條件**：Fixture「空棋局」
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000006","gameId":"〔開局回應的 game.id〕","turnNumber":1,"columnNumber":1}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：200，move=(1,1,1,red)，board 底列首格 red，moveCount=1，turnNumber=2，currentMemberId=小華，moves 為 [(1,1)]。
- **必須不變**：game.id、先手與 in_progress 結果等於輸入前。
- **預期 Red**：棋子出現在頂列，獨立回讀有第一手。
- **需求依據**：FR-004、FR-005、FR-015

#### BE-10 同一手並行重播只生效一次

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止相同操作並行時重複提交棋步
- **前置條件**：Fixture「空棋局」
- **輸入**：小明同時送兩次 {"operationId":"00000000-0000-4000-8000-000000000006","gameId":"〔開局回應的 game.id〕","turnNumber":1,"columnNumber":1}；等待兩個回應
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：兩份 200 及相同 receipt；moves 恰好 [(1,1)]，兩回應的 currentMemberId=小華。
- **必須不變**：棋局識別及先手等於輸入前。
- **預期 Red**：兩回應 200，但 moves 有兩筆。
- **需求依據**：FR-016、SC-003

#### BE-11 不同操作鍵競爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止不同操作鍵接受第二次同手
- **前置條件**：Fixture「空棋局」
- **輸入**：小明同時送 {"operationId":"00000000-0000-4000-8000-000000000006","gameId":"〔開局回應的 game.id〕","turnNumber":1,"columnNumber":1} 與 {"operationId":"00000000-0000-4000-8000-000000000008","gameId":"〔開局回應的 game.id〕","turnNumber":1,"columnNumber":2}，兩次回應後立刻讀取
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：恰好一份 200 與一份 409；已存 moves 恰好一筆，欄與成功收據一致。
- **必須不變**：棋局識別與先手等於輸入前。
- **預期 Red**：兩次 200 且保存兩筆棋步。
- **需求依據**：FR-005、FR-016

#### BE-12 非輪值落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止接受非輪值落子
- **前置條件**：Fixture「空棋局」
- **輸入**：小華 {"operationId":"00000000-0000-4000-8000-000000000020","gameId":"〔開局回應的 game.id〕","turnNumber":1,"columnNumber":1}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：棋步、盤面、手數與勝方保存值等於輸入前。
- **預期 Red**：200，並回傳確認棋步。
- **需求依據**：FR-005、US1-5

#### BE-13 錯手數落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止接受錯手數落子
- **前置條件**：Fixture「空棋局」
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000020","gameId":"〔開局回應的 game.id〕","turnNumber":2,"columnNumber":1}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：409 STALE_TURN。
- **必須不變**：棋步、盤面、手數與勝方保存值等於輸入前。
- **預期 Red**：200，並回傳確認棋步。
- **需求依據**：FR-005、US1-5

#### BE-14 滿欄落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止接受滿欄落子
- **前置條件**：Fixture「空棋局」；第 1～6 手雙方交替落第 3 欄
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000020","gameId":"〔開局回應的 game.id〕","turnNumber":7,"columnNumber":3}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：棋步、盤面、手數與勝方保存值等於輸入前。
- **預期 Red**：200，並回傳確認棋步。
- **需求依據**：FR-005、US1-5

#### BE-15 越界落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止接受越界落子
- **前置條件**：Fixture「空棋局」
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000020","gameId":"〔開局回應的 game.id〕","turnNumber":1,"columnNumber":8}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：棋步、盤面、手數與勝方保存值等於輸入前。
- **預期 Red**：200，並回傳確認棋步。
- **需求依據**：FR-005、US1-5

#### BE-16 橫向連四

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止未正確裁定橫向連四
- **前置條件**：Fixture「空棋局」；以每手獨立操作鍵、正確席及手數依序落欄 1、1、2、2、3、3，確認前綴仍 in_progress
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000090","gameId":"〔開局回應的 game.id〕","turnNumber":7,"columnNumber":4}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：200，finished；game.result=connect_four，winnerMemberId=小明，moveCount=7，currentMemberId=null，turnNumber=null；保存裁定及勝者一致。
- **必須不變**：輸入前的棋步前綴與先手等於輸入前。
- **預期 Red**：成功收據後 result 仍 in_progress 或錯判終局。
- **需求依據**：FR-006、US1-6

#### BE-17 直向連四

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止未正確裁定直向連四
- **前置條件**：Fixture「空棋局」；以每手獨立操作鍵、正確席及手數依序落欄 1、2、1、2、1、2，確認前綴仍 in_progress
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000090","gameId":"〔開局回應的 game.id〕","turnNumber":7,"columnNumber":1}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：200，finished；game.result=connect_four，winnerMemberId=小明，moveCount=7，currentMemberId=null，turnNumber=null；保存裁定及勝者一致。 底部第 1 欄第 1 至 4 列均為 red。
- **必須不變**：輸入前的棋步前綴與先手等於輸入前。
- **預期 Red**：成功收據後 result 仍 in_progress 或錯判終局。
- **需求依據**：FR-006、US1-6

#### BE-18 右升斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止未正確裁定右升斜向連四
- **前置條件**：Fixture「空棋局」；以每手獨立操作鍵、正確席及手數依序落欄 7、7、1、3、3、2、3、4、6、4、6、3、4、6、4、7，確認前綴仍 in_progress
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000090","gameId":"〔開局回應的 game.id〕","turnNumber":17,"columnNumber":2}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：200，finished；game.result=connect_four，winnerMemberId=小明，moveCount=17，currentMemberId=null，turnNumber=null；保存裁定及勝者一致。
- **必須不變**：輸入前的棋步前綴與先手等於輸入前。
- **預期 Red**：成功收據後 result 仍 in_progress 或錯判終局。
- **需求依據**：FR-006、US1-6

#### BE-19 右降斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止未正確裁定右降斜向連四
- **前置條件**：Fixture「空棋局」；以每手獨立操作鍵、正確席及手數依序落欄 1、7、1、1、7、2、1、7、2、3、2、1、7、2、4、2，確認前綴仍 in_progress
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000090","gameId":"〔開局回應的 game.id〕","turnNumber":17,"columnNumber":3}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：200，finished；game.result=connect_four，winnerMemberId=小明，moveCount=17，currentMemberId=null，turnNumber=null；保存裁定及勝者一致。
- **必須不變**：輸入前的棋步前綴與先手等於輸入前。
- **預期 Red**：成功收據後 result 仍 in_progress 或錯判終局。
- **需求依據**：FR-006、US1-6

#### BE-20 滿盤連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止未正確裁定滿盤連四優先
- **前置條件**：Fixture「空棋局」；以每手獨立操作鍵、正確席及手數依序落欄 7、6、5、3、4、6、1、2、5、4、6、7、2、2、5、5、1、2、3、1、7、7、1、1、6、2、7、1、7、6、2、5、3、4、5、6、3、3、3、4、4，確認前綴仍 in_progress
- **輸入**：小華 {"operationId":"00000000-0000-4000-8000-000000000090","gameId":"〔開局回應的 game.id〕","turnNumber":42,"columnNumber":4}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：200，finished；game.result=connect_four，winnerMemberId=小華，moveCount=42，currentMemberId=null，turnNumber=null；保存裁定及勝者一致。
- **必須不變**：輸入前的棋步前綴與先手等於輸入前。
- **預期 Red**：成功收據後 result 仍 in_progress 或錯判終局。
- **需求依據**：FR-006、US1-6

#### BE-21 滿盤無連四作和

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止未正確裁定滿盤無連四作和
- **前置條件**：Fixture「空棋局」；以每手獨立操作鍵、正確席及手數依序落欄 4、5、6、6、5、2、3、5、1、4、5、6、7、5、5、4、1、4、3、1、4、7、1、1、4、2、3、2、1、3、3、6、2、2、3、2、6、6、7、7、7，確認前綴仍 in_progress
- **輸入**：小華 {"operationId":"00000000-0000-4000-8000-000000000090","gameId":"〔開局回應的 game.id〕","turnNumber":42,"columnNumber":7}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：200，finished；game.result=draw，winnerMemberId=null，moveCount=42，currentMemberId=null，turnNumber=null；保存裁定及勝者一致。
- **必須不變**：輸入前的棋步前綴與先手等於輸入前。
- **預期 Red**：成功收據後 result 仍 in_progress 或錯判終局。
- **需求依據**：FR-006、US1-6

#### BE-22 終局後拒絕新落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局後仍接受新落子
- **前置條件**：Fixture「直連四終局」
- **輸入**：小華 {"operationId":"00000000-0000-4000-8000-000000000099","gameId":"〔開局回應的 game.id〕","turnNumber":8,"columnNumber":2}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：棋步、盤面、手數與勝方保存值等於輸入前。
- **預期 Red**：出現第 8 手。
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-23 等候離席清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止等候房釋位後保留他人已準備狀態
- **前置條件**：Fixture「雙席等候」；小明送準備 {"operationId":"00000000-0000-4000-8000-000000000004"}
- **輸入**：小華 {"operationId":"00000000-0000-4000-8000-000000000010"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：200；僅小明有效，ready=false。
- **必須不變**：小明的 id、席色、在線時間等於輸入前。
- **預期 Red**：只剩小明但 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-24 離席同鍵重播原收據

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止離席重播無法取回原收據
- **前置條件**：Fixture「等候已離席」
- **輸入**：小華重送 {"operationId":"00000000-0000-4000-8000-000000000010"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：200，receipt 等於首次，room=null。
- **必須不變**：小明席位與 ready=false 等於輸入前。
- **預期 Red**：回 403 且無原收據。
- **需求依據**：FR-016

#### BE-25 釋出座位可補位

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止已釋出席位不可由新人補位
- **前置條件**：Fixture「等候已離席」
- **輸入**：小美 {"operationId":"00000000-0000-4000-8000-000000000011","code":"〔建房回應的 room.code〕","nickname":"小美"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：201，與原 room.id 相同；成員恰好是小明與小美，game=null。
- **必須不變**：小明 id、席色、ready=false 等於輸入前。
- **預期 Red**：因先前小華占位而拒絕。
- **需求依據**：FR-007、US1-7

#### BE-26 最後離席讓房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止空房的房碼仍可准入
- **前置條件**：Fixture「單席等候」
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000010"}；200 回應後，小美以原房碼加入 {"operationId":"00000000-0000-4000-8000-000000000011","code":"〔建房回應的 room.code〕","nickname":"小美"}
- **觀測通道**：HTTP 回應
- **預期輸出**：小美收到 404 ROOM_NOT_FOUND。
- **必須不變**：無。所有席位均依輸入離開。
- **預期 Red**：小美收到 201 並取得原房席位。
- **需求依據**：FR-002、FR-007、US1-7

#### BE-27 同步讀回已確認同房棋步

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同房兩席同步得到不同棋盤
- **前置條件**：Fixture「棋局一手」
- **輸入**：T0 下小明與小華各以原憑證 POST sync，無請求內容
- **觀測通道**：兩份 HTTP 回應
- **預期輸出**：均 200，同 room.id、game.id、board、moveCount=1、currentMemberId=小華；youMemberId 分別是各自原席。
- **必須不變**：已確認棋步、手數及裁定等於輸入前。
- **預期 Red**：小華取得空盤。
- **需求依據**：FR-004、FR-015

#### BE-28 最後空席競爭只准一人

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止房碼最後一席競爭接受兩人
- **前置條件**：Fixture「單席等候」
- **輸入**：小華與小美並行送 {"operationId":"00000000-0000-4000-8000-000000000002","code":"〔建房回應的 room.code〕","nickname":"小華"} 與 {"operationId":"00000000-0000-4000-8000-000000000003","code":"〔建房回應的 room.code〕","nickname":"小美"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：恰好一份 201、一份 409 ROOM_FULL；有效席恰好小明加成功回應者。
- **必須不變**：小明席位與準備等於輸入前。
- **預期 Red**：兩份皆 201。
- **需求依據**：FR-002、FR-016

#### FE-01 雙頁從建房到七手終局

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B3／模式、準備、棋盤與同步
- **意圖**：防止雙頁無法完成同一場直連四
- **前置條件**：Fixture「新分頁」與環境「雙頁量測」
- **輸入**：
  1. 小明選「線上雙人」，輸入「小明」，按「建立房間」。
  2. 小華選「線上雙人」，輸入「小華」與房碼，按「加入房間」。
  3. 兩人各按「準備」。
  4. 依序按第 1、2、1、2、1、2、1 欄，由小明先下；每一手等雙方呈現確認盤面才下一手。
- **觀測通道**：兩頁座位與棋盤、各手確認的 HTTP 成功回應及對手 DOM 到達時間
- **預期輸出**：
  1. 小明看到房碼、原座位及「等待朋友加入」。
  2. 兩頁顯示同一房碼及小明、小華的不同座位。
  3. 兩頁同一局空盤、小明先手，只有小明可落子。
  4. 前六手每次對手於成功確認後 2 秒內顯示棋步、手數與新回合；第七手在確認後 2 秒內兩頁底部第 1 欄直連四、7 手與「小明獲勝」，各欄停用。
- **必須不變**：雙方入房後的房碼和雙席身份在對局期間保持相同。
- **預期 Red**：小明顯示獲勝，小華仍看到可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1

#### FE-02 晚到舊盤不回退

- **類型**：TDD Slice
- **介面／seam**：F2／對局棋盤與同步
- **意圖**：防止較舊回應覆蓋當前盤面
- **前置條件**：Fixture「直連四頁面可重建」
- **輸入**：在一手局延後一份實際較低 revision 的空盤同步回應，先交付含第一手的同房較高 revision 回應，再交付該舊回應；於下一回應前讀取。
- **觀測通道**：兩頁中收件頁的手數、棋子、回合與欄按鈕
- **預期輸出**：較低版本到達後仍顯示底列第 1 欄紅棋、1 手及小華回合；小華可按空欄。
- **必須不變**：已確認盤面、回合及手數等於較高版本交付後。
- **預期 Red**：顯示 0 手且回到小明回合。
- **需求依據**：FR-004、US1-4

#### FE-03 兩種既有模式仍可走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止既有模式入口開啟後無法對戰
- **前置條件**：Fixture「新分頁」
- **輸入**：兩個獨立頁面分別點「同機雙人」與「人機對戰」，各按第 1 欄
- **觀測通道**：棋盤與回合／電腦席位
- **預期輸出**：同機第 1 欄落紅棋且輪到黃；人機盤顯示玩家第 1 欄棋、電腦完成一手並把操作權交回玩家。
- **必須不變**：無。輸入才建立棋盤。
- **預期 Red**：人機盤始終無棋步或輸入無法恢復。
- **需求依據**：FR-017、US1-8

#### FE-04 線上畫面呈現指定桌遊風格

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止指定棋子和字體無法辨識
- **前置條件**：Fixture「直連四頁面可重建」
- **輸入**：小明按第 1 欄，小華按第 2 欄，確認兩手
- **觀測通道**：畫面計算樣式、棋盤及可聚焦欄按鈕
- **預期輸出**：背景 #0B1630，兩棋為 #F76472 與 #FFD15C，字型堆疊含 system-ui 及 sans-serif；兩色座位有文字名稱，可聚焦各可落棋欄。
- **必須不變**：兩席身分及房碼等於輸入前。
- **預期 Red**：兩棋都呈同一顏色。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-05 驗證。

#### DB-04 唯讀可見期限裁定

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止定時評估離線時漏存應生效的裁定
- **前置條件**：Fixture「資料層一手」；唯一執行者，T+27s 由 B 經 Store.sync 報到
- **輸入**：以 T+30s 的時鐘呼叫 assessRooms 一次；返回即以新的連線讀取
- **觀測通道**：獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)；獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：result=timeout，winner=B。
- **必須不變**：棋步等於 [(1,1)]，A 最後在線 T0，B 最後在線 T+27s。
- **預期 Red**：回傳後 savedGame 還是 in_progress。
- **需求依據**：FR-010、FR-015

#### DB-05 延後評估依期限當時在線

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.assessRooms、savedGame
- **意圖**：防止延後評估把已生效的逾時勝誤改成作廢
- **前置條件**：Fixture「資料層一手」；唯一執行者；B 在 T+27s 呼叫 Store.sync，服務停止評估至 T+60s
- **輸入**：以 T+60s 的時鐘呼叫 assessRooms 一次；返回後立即唯讀
- **觀測通道**：獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)；獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：result=timeout，winner=B，因 A 的期限 T+30s 時 B 只離最後確認 3 秒。
- **必須不變**：棋步等於 [(1,1)]，A、B 最後在線仍為 T0、T+27s。
- **預期 Red**：result=void，因只比較 T+60s 的兩席狀態。
- **需求依據**：FR-010、FR-015、FR-016

#### DB-06 到期落子拒絕仍提交裁定

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.play、savedGame、members
- **意圖**：防止拒絕到期落子時一併回滾逾時勝
- **前置條件**：Fixture「資料層一手」；B 於 T+27s 經 Store.sync 報到，A 曾下第 1 手，B 在 T+29s 合法下第 2 手，A 為下一手
- **輸入**：T+30s 對原 A 雜湊呼叫 play(R,HA,O20,H20,G,3,1,T+30s)；待拒絕返回後即首次獨立讀
- **觀測通道**：獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)；獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt；Store.play 結果
- **預期輸出**：不接受第 3 手；savedGame.result=timeout、winner=B。
- **必須不變**：第 1、2 手與兩席的 lastSeenAt 等於輸入前。
- **預期 Red**：落子遭拒但 savedGame 仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016

#### DB-07 另一席暫離時主動離開保存認輸

- **類型**：TDD Slice
- **介面／seam**：D3、D2、D1／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止未到期的暫離者離房被當成同步返回
- **前置條件**：Fixture「資料層一手」；B 於 T+10s 經 Store.sync 報到；T+30s A 剛到期，B 暫離仍有期限；無其他寫入者
- **輸入**：B 呼叫 leave(R,HB,O10,H10,時鐘 T+30s)，返回即首次獨立讀
- **觀測通道**：獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)；獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt；leave 回傳收據
- **預期輸出**：result=resignation、winner=A；B 自有效席清除。
- **必須不變**：A 最後在線 T0；原棋步等於 [(1,1)]。
- **預期 Red**：result=timeout、winner=B，表示把離開當作報到。
- **需求依據**：FR-008、FR-010

#### DB-08 合法落子不續期

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.play、members、savedGame
- **意圖**：防止落子成功後更新最後在線時間
- **前置條件**：Fixture「資料層一手」；A、B 最後在線均 T0，B 是下一手；沒有 HTTP context 或排程
- **輸入**：T+4s 呼叫 play(R,HB,O20,H20,G,2,2,T+4s)，完成後無同步，以新連線立刻讀
- **觀測通道**：獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)；獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：第二手欄 2 已提交。
- **必須不變**：兩席 lastSeenAt 均仍 T0，第一手不變。
- **預期 Red**：第二手正確，但 B 的 lastSeenAt=T+4s。
- **需求依據**：FR-005、FR-010

#### DB-09 有效席離房保留已生效逾時勝

- **類型**：TDD Slice
- **介面／seam**：D3、D2、D1／OnlineRoomStore.leave、members、savedGame
- **意圖**：防止到期邊界有效席離房覆寫應生效的逾時勝
- **前置條件**：Fixture「資料層一手」；B 於 T+27s 經 Store.sync 報到；確認無其他寫入，A 最後在線仍 T0
- **輸入**：以同一原 B 雜湊於 T+30s 呼叫 leave(R,HB,O10,H10,時鐘 T+30s)，操作結束立刻用新連線首讀
- **觀測通道**：獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)；獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt；leave 原收據
- **預期輸出**：B 已離席；保存 timeout、winner=B。
- **必須不變**：A 最後在線 T0，既有棋步等於 [(1,1)]。
- **預期 Red**：B 已離席但保存 resignation、winner=A。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-10 到期席新離房遭拒仍裁定

- **類型**：TDD Slice
- **介面／seam**：D3、D2、D1／OnlineRoomStore.leave、members、savedGame
- **意圖**：防止到期席離房拒絕時回滾獨立裁定
- **前置條件**：Fixture「資料層一手」；B 於 T+27s 經 Store.sync 報到，A 最後在線 T0，無 HTTP context 或排程
- **輸入**：A 在 T+30s 呼叫 leave(R,HA,O10,H10,時鐘 T+30s)；命令返回後不做其他操作，首次獨立讀
- **觀測通道**：獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)；獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt；leave 回傳結果
- **預期輸出**：拒絕離房，保存 timeout、winner=B。
- **必須不變**：A 原席仍有效；A 與 B 最後在線及棋步維持輸入前。
- **預期 Red**：拒絕原 A 離房但保存的 result 仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-11 到期原落子重播提交逾時勝

- **類型**：TDD Slice
- **介面／seam**：D3、D2、D1／OnlineRoomStore.play、members、savedGame
- **意圖**：防止收據命中時只重播原落子而漏存應生效裁定
- **前置條件**：Fixture「資料層單席」；addMember(R,B,小華,YELLOW,HB,T0)、createGame(R,G,A,T0)、play(R,HA,O20,H20,G,1,1,T0)，保留成功收據；B 於 T+27s Store.sync 報到，無其他寫入者。
- **輸入**：T+30s 呼叫 play(R,HA,O20,H20,G,1,1,T+30s)，同鍵同雜湊同棋步；返回後立即新連線首讀
- **觀測通道**：獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)；獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt；Store.play 的回傳收據
- **預期輸出**：收據等於首次，保存 timeout、winner=B。
- **必須不變**：原先一手與兩席的 lastSeenAt 等於輸入前。
- **預期 Red**：原收據正確而保存值仍 in_progress。
- **需求依據**：FR-010、FR-016

#### DB-12 未到期輪值落子不得越過已生效終局

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.play、savedGame、members
- **意圖**：防止到期對手的既有逾時勝被下一手蓋過
- **前置條件**：Fixture「資料層一手」；B 於 T+27s 經 Store.sync 報到且為下一手，A 最後確認 T0；無 HTTP context 或排程
- **輸入**：B 在 T+30s 發出 play(R,HB,O20,H20,G,2,2,T+30s)，返回即獨立首讀
- **觀測通道**：獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)；獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt；Store.play 結果
- **預期輸出**：拒絕第二手，已保存 timeout、winner=B。
- **必須不變**：既有一手與兩席 lastSeenAt 等於輸入前。
- **預期 Red**：拒絕正確，但保存 in_progress；或棋步新增。
- **需求依據**：FR-005、FR-010、FR-016

#### DB-13 到期席同步提交裁定且不續期

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止到期同步只回裁定但漏寫持久狀態
- **前置條件**：Fixture「資料層一手」；B 於 T+27s 經 Store.sync 報到，A 最後確認 T0；無 HTTP context 或排程
- **輸入**：A 在 T+30s 發出 sync(R,HA,時鐘 T+30s)，返回即獨立首讀
- **觀測通道**：獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)；獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt；Store.sync 回應
- **預期輸出**：資料已保存 timeout、winner=B。
- **必須不變**：A 的 lastSeenAt=T0，B 為 T+27s，棋步仍只有一手。
- **預期 Red**：回傳逾時勝但首次保存值仍 in_progress。
- **需求依據**：FR-010、FR-015、FR-016

#### BE-29 在局中離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止主動離房未決定對手獲勝
- **前置條件**：Fixture「棋局一手」
- **輸入**：T0 小明送 {"operationId":"00000000-0000-4000-8000-000000000010"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：200，receipt.result=resignation 且 winnerMemberId=小華；已保存同一裁定。
- **必須不變**：已確認第 1 手等於輸入前。
- **預期 Red**：200 後 savedGame 還是 in_progress。
- **需求依據**：FR-008、US2-1

#### BE-30 五秒含等於即暫停

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止五秒界線仍顯示可行棋
- **前置條件**：Fixture「棋局一手」；只有小明停止同步，小華的原身分仍合法；各資料列新房
- **輸入**：小華在 T+4.999s 或 T+5.000s 第一次 POST sync，無內容
- **觀測通道**：HTTP 回應
- **預期輸出**：T+4.999s 為 200 playing；T+5.000s 為 200 paused 且小明 presence=away。
- **必須不變**：兩組的盤面、手數、棋局 id、結果均等於輸入前。
- **預期 Red**：在 T+5.000s 仍 playing。
- **需求依據**：FR-009、US2-2

#### BE-31 暫停拒絕當前席落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止等待重連時仍接受當前席的合法欄
- **前置條件**：Fixture「棋局一手」；T+5s 小華同步，小明 away、小華為下一手
- **輸入**：小華立即 {"operationId":"00000000-0000-4000-8000-000000000012","gameId":"〔開局回應的 game.id〕","turnNumber":2,"columnNumber":2}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：409 GAME_PAUSED，只有第 1 手。
- **必須不變**：棋步、盤面、手數與勝方保存值等於輸入前。
- **預期 Red**：200 成功落下第 2 手。
- **需求依據**：FR-009、US2-2

#### BE-32 期限前以原席返回

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止仍有資格的原席無法接回已確認局
- **前置條件**：Fixture「期限分歧一手」；T+27s 小華已確認在線
- **輸入**：小明於 T+29.999s POST sync，無內容
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：200 playing，youMemberId=小明，canAct=true，小明 lastSeenAt=T+29.999s，與輸入前同 room.id 與 game.id。
- **必須不變**：小華最後在線 T+27s，盤面一手且輪到小華。
- **預期 Red**：200 paused 且小明最後在線仍 T0。
- **需求依據**：FR-010、FR-011、SC-004

#### BE-33 期限整點的原席只能讀結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止到期返回重設時間並恢復行棋
- **前置條件**：Fixture「期限分歧一手」；T+27s 小華已確認在線
- **輸入**：小明於 T+30.000s POST sync，無內容
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt 命令回應後即首讀，期間沒有其他玩家請求；排程限制見風險。 交易層歸因由 DB-13 驗證。
- **預期輸出**：200 finished，canAct=false，game.result=timeout，winnerMemberId=小華，messages=[]；資料庫已存 timeout。
- **必須不變**：A 最後在線仍 T0，棋步與小華最後在線等於輸入前。
- **預期 Red**：200 playing 且 A 最後在線變 T+30s。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-34 一席到期而對手仍暫離先等待

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止把未到期但暫離者立即宣告獲勝
- **前置條件**：Fixture「期限分歧一手」；小華最末同步 T+10s
- **輸入**：小明於 T+30s POST sync，無內容
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：200 paused，canAct=false，game.result=in_progress、winnerMemberId=null。
- **必須不變**：兩席最後在線與棋步等於輸入前。
- **預期 Red**：提前回 timeout、小華獲勝。
- **需求依據**：FR-010、US2-4

#### BE-35 暫離而未到期的對手返回得勝

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止仍有期限的對手報到後未完成逾時勝
- **前置條件**：Fixture「逾期等待」
- **輸入**：小華於 T+39.999s POST sync，無內容
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：200 finished，game.result=timeout、winnerMemberId=小華；已保存同裁定。
- **必須不變**：小明最後在線 T0，原棋步等於輸入前。
- **預期 Red**：小華報到後仍 paused。
- **需求依據**：FR-010、US2-4

#### BE-36 雙席先後到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止最後一位也到期時仍可返回並獲勝
- **前置條件**：Fixture「逾期等待」
- **輸入**：小華於 T+40.000s POST sync，無內容
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：200 finished，canAct=false，game.result=void、winnerMemberId=null，已保存同裁定。
- **必須不變**：兩席最後在線 T0、T+10s，棋步等於輸入前。
- **預期 Red**：顯示 timeout、小華勝或其在線時間變 T+40s。
- **需求依據**：FR-010、US2-4

#### BE-37 雙方同時到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同截止時間誤指定其中一席為勝方
- **前置條件**：Fixture「棋局一手」
- **輸入**：雙方最後確認 T0；小明於 T+30s POST sync，無內容
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：200 finished，game.result=void，winnerMemberId=null，已保存 void。
- **必須不變**：原棋步等於輸入前。
- **預期 Red**：savedGame 為 timeout 且有勝方。
- **需求依據**：FR-010、US2-4

#### BE-38 到期席落子仍持久化逾時勝

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止拒絕本身漏存應有裁定
- **前置條件**：Fixture「期限分歧一手」；小華 T+27s 同步；用同案資料由小華於 T+29s 下第 2 手；小明是下一手
- **輸入**：小明 於 T+30s 送 {"operationId":"00000000-0000-4000-8000-000000000020","gameId":"〔開局回應的 game.id〕","turnNumber":3,"columnNumber":1}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt 回應後即首讀；交易層歸因由 DB-06 驗證。
- **預期輸出**：403 RECONNECT_EXPIRED，已保存 timeout、小華勝。
- **必須不變**：兩席最後在線時間與既有棋步等於輸入前。
- **預期 Red**：403 但 savedGame 仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016

#### BE-39 有效席落子不得越過已生效終局

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止仍有資格的輪值者蓋過已生效裁定
- **前置條件**：Fixture「期限分歧一手」；小華 T+27s 同步；維持小華為下一手
- **輸入**：小華 於 T+30s 送 {"operationId":"00000000-0000-4000-8000-000000000020","gameId":"〔開局回應的 game.id〕","turnNumber":2,"columnNumber":2}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt 命令回應後即首讀，期間沒有其他玩家請求；排程限制見風險。 交易層歸因由 DB-12 驗證。
- **預期輸出**：409 GAME_FINISHED，已保存 timeout、小華勝。
- **必須不變**：兩席最後在線時間與既有棋步等於輸入前。
- **預期 Red**：200 且添加原本合法的下一手。
- **需求依據**：FR-005、FR-010、FR-016

#### BE-40 到期席離房仍保存逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止拒絕到期席離房時漏存裁定
- **前置條件**：Fixture「期限分歧一手」；小華 T+27s 同步
- **輸入**：小明於 T+30s 送 {"operationId":"00000000-0000-4000-8000-000000000020"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt 回應後即首讀；交易層歸因由 DB-10 驗證。
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 timeout，小華勝。
- **必須不變**：小明仍是原席，兩席 lastSeenAt 與棋步等於輸入前。
- **預期 Red**：403 且首次保存值仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-41 有效席離開不覆寫逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止後離席的勝者被錯判認輸
- **前置條件**：Fixture「期限分歧一手」；小華 T+27s 同步
- **輸入**：小華於 T+30s 送 {"operationId":"00000000-0000-4000-8000-000000000020"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt 回應後即首讀；交易層歸因由 DB-09 驗證。
- **預期輸出**：200；小華釋出席位，savedGame.result=timeout、winner=小華。
- **必須不變**：原棋步與小明最後在線 T0 等於輸入前。
- **預期 Red**：回 200，保存 resignation、小明勝。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-42 仍有期限的暫離者直接認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止主動離開被誤當作暫離者報到
- **前置條件**：Fixture「期限分歧一手」；小華最後同步 T+10s
- **輸入**：小華於 T+30s 直接送 {"operationId":"00000000-0000-4000-8000-000000000020"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt 回應後即首讀；交易層歸因由 DB-07 驗證。
- **預期輸出**：200；receipt.result=resignation；已存 resignation、小明勝，僅小明仍占有效席。
- **必須不變**：小明最後在線 T0 及原棋步等於輸入前。
- **預期 Red**：錯存 timeout 小華勝。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-43 原成功操作到期重播仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：B1、B2／POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready、POST /api/online/rooms/{roomId}/moves
- **意圖**：防止到期重播早退而漏存已生效裁定
- **前置條件**：Fixture「棋局一手」；每個資料列重建獨立對局。輪流令原操作人最後在線 T0、對手在 T+27s 以原席 POST /api/online/rooms/{roomId}/sync。原操作人取小明建房／小華加入／小明準備／小明第 1 手。
- **輸入**：T+30s 使用原憑證及原 body 重送建房 {"operationId":"00000000-0000-4000-8000-000000000001","nickname":"小明"}、加入 {"operationId":"00000000-0000-4000-8000-000000000002","code":"〔建房回應的 room.code〕","nickname":"小華"}、準備 {"operationId":"00000000-0000-4000-8000-000000000004"}、落子 {"operationId":"00000000-0000-4000-8000-000000000006","gameId":"〔開局回應的 game.id〕","turnNumber":1,"columnNumber":1}，每列只送該項
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt 回應後先讀保存值再允許其他請求；落子重播另由 DB-11 歸因。
- **預期輸出**：201、201、200、200，各 receipt 逐欄等於原收據；canAct=false，room.status=finished，messages=[]，保存 timeout、對手勝。
- **必須不變**：兩席最後在線、棋步與棋局識別等於輸入前。
- **預期 Red**：正確回原收據和受限快照，但保存值還是 in_progress。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-44 房碼無法接管原座位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/join
- **意圖**：防止訪客用房碼得到已確認棋局
- **前置條件**：Fixture「棋局一手」
- **輸入**：小美以原房碼送 {"operationId":"00000000-0000-4000-8000-000000000009","code":"〔建房回應的 room.code〕","nickname":"小美"}；另以小美自己的憑證 POST sync，無內容
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：join 拒絕；sync 403 ROOM_FORBIDDEN；兩回應不含房間快照。
- **必須不變**：兩席的身分、席色及在線時間等於輸入前。
- **預期 Red**：sync 200，youMemberId 指原玩家。
- **需求依據**：FR-011、FR-016、US2-3

#### FE-05 原頁隔離、返回與到期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／雙頁棋盤、重新整理與同步
- **意圖**：防止斷線後無法維持原局並按期限裁定
- **前置條件**：Fixture「新分頁」，用兩間獨立房重跑時序；環境「時間」
- **輸入**：
  1. 兩房均由小明建房、小華輸入房碼加入、雙方按「準備」，小明按第 1 欄。
  2. 隔離小明所在頁面，令最後確認在線 T0，小華在 T+5s 同步。
  3. 第一房小華在 T+27s 同步，T+29s 保留資料並重啟 HTTP，小明解除隔離並於 T+29.999s 重整原頁。
  4. 第二房小華在 T+27s 同步，小明維持隔離，至 T+30s 由小華頁面確認裁定，再解除小明隔離並重整。
- **觀測通道**：雙頁座位、盤面、回合、提示及已確認的同步回應
- **預期輸出**：
  1. 兩房各有自己的一手棋局，小華為下一手。
  2. 小華看到「等待重連」且棋盤鎖住，原盤仍見。
  3. 返回原房及小明座位，保留第 1 欄紅棋與小華回合，雙頁恢復該局。
  4. 兩頁顯示小華因逾時獲勝；小明返回後棋盤仍鎖定。
- **必須不變**：每房先前確認的一手及各自入房身分保持相同。
- **預期 Red**：未到期重整後空盤，或逾期頁面重整後可落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-06 驗證。

#### BE-45 訊息按確認順序持久化

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止重啟後訊息讀取順序錯置
- **前置條件**：Fixture「棋局一手」
- **輸入**：T0 小明送 {"operationId":"00000000-0000-4000-8000-000000000031","messageText":"你好"}、小華送 {"operationId":"00000000-0000-4000-8000-000000000032","messageText":"輪到我"}；保留資料庫重啟 HTTP；兩席各讀 GET /api/online/rooms/{roomId}/messages
- **觀測通道**：HTTP 回應 與 獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId)
- **預期輸出**：兩次送出和兩次清單均 200；兩份 messages 有序等於 [(1,小明,你好),(2,小華,輪到我)]，senderMemberId 為各原席。
- **必須不變**：盤面一手、手數與小華回合及原席等於輸入前。
- **預期 Red**：重啟後少一則或順序倒置。
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-46 同鍵發訊只確認一次

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止兩份同鍵請求新增兩則訊息
- **前置條件**：Fixture「棋局一手」
- **輸入**：小明並行送兩次 {"operationId":"00000000-0000-4000-8000-000000000031","messageText":"你好"}；兩回應後 GET
- **觀測通道**：HTTP 回應
- **預期輸出**：POST 均 200、原 receipt 相等；清單只一則序 1 的「你好」。
- **必須不變**：原棋步與回合等於輸入前，從回應快照讀取。
- **預期 Red**：兩份 200，GET 讀到兩則。
- **需求依據**：FR-012、FR-016

#### BE-47 拒絕房外發訊

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止仍接受房外發訊
- **前置條件**：Fixture「聊天兩則」
- **輸入**：小美 {"operationId":"00000000-0000-4000-8000-000000000033","messageText":"你好"}；小華唯讀 GET
- **觀測通道**：HTTP 回應
- **預期輸出**：403 ROOM_FORBIDDEN，拒絕回應無訊息清單。
- **必須不變**：既有訊息內容、作者與順序等於輸入前。
- **預期 Red**：POST 成功且出現在既有清單後。
- **需求依據**：FR-013、US3-2

#### BE-48 拒絕純空白

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止仍接受純空白
- **前置條件**：Fixture「聊天兩則」
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000033","messageText":"  "}；小華唯讀 GET
- **觀測通道**：HTTP 回應
- **預期輸出**：400 MESSAGE_BLANK，拒絕回應無訊息清單。
- **必須不變**：既有訊息內容、作者與順序等於輸入前。
- **預期 Red**：POST 成功且出現在既有清單後。
- **需求依據**：FR-013、US3-2

#### BE-49 拒絕 101 碼位

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止仍接受 101 碼位
- **前置條件**：Fixture「聊天兩則」
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000033","messageText":"好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好"}；小華唯讀 GET
- **觀測通道**：HTTP 回應
- **預期輸出**：400 MESSAGE_TOO_LONG，拒絕回應無訊息清單。
- **必須不變**：既有訊息內容、作者與順序等於輸入前。
- **預期 Red**：POST 成功且出現在既有清單後。
- **需求依據**：FR-013、US3-2

#### BE-50 房外清單不揭露任何訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼持有者取得房內訊息
- **前置條件**：Fixture「聊天兩則」
- **輸入**：小美以自己的 Bearer 並持已知房碼 GET，無內容
- **觀測通道**：HTTP 回應
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含任一原文或 messages。
- **必須不變**：無。小美沒有可讀的房內狀態。
- **預期 Red**：GET 200 且看到「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-51 100 個補充平面碼位合法

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止以字元代理對的單位錯誤拒絕 100 碼位
- **前置條件**：Fixture「聊天兩則」
- **輸入**：小明 {"operationId":"00000000-0000-4000-8000-000000000033","messageText":"😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀"}；小華 GET
- **觀測通道**：HTTP 回應
- **預期輸出**：200，收據與清單第 3 筆文字均等於 100 個 😀。
- **必須不變**：前兩筆內容及順序等於輸入前。
- **預期 Red**：400 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013

#### BE-52 有權暫離席聊天不續期

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止發訊把仍有資格的暫離者標成返回
- **前置條件**：Fixture「期限分歧一手」；T+10s 小華最後同步；T+30s 小明到期，小華仍暫離
- **輸入**：小華 T+30s 送 {"operationId":"00000000-0000-4000-8000-000000000031","messageText":"我在這裡"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt 命令回應後即首讀，期間沒有其他玩家請求；排程限制見風險。
- **預期輸出**：200，訊息收據序 1；room.status=paused、game.result=in_progress。
- **必須不變**：小華最後在線 T+10s、小明 T0、棋盤與手數等於輸入前。
- **預期 Red**：寫入訊息並回房間 finished、timeout 小華勝。
- **需求依據**：FR-010、FR-012

#### BE-53 到期席新發訊遭拒並保存應有裁定

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止拒絕發訊早退而漏存逾時勝
- **前置條件**：Fixture「聊天兩則」；小華 T+27s 同步
- **輸入**：小明 T+30s 送 {"operationId":"00000000-0000-4000-8000-000000000033","messageText":"還在嗎"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt，再由仍有權小華唯讀 GET messages 命令回應後即首讀，期間沒有其他玩家請求；排程限制見風險。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、小華勝。
- **必須不變**：兩席在線時間、棋步、訊息清單等於輸入前。
- **預期 Red**：回 403 但首次唯讀仍 in_progress。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-54 仍有效的勝方可在逾時終局發訊

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止合法聊天蓋過已生效的逾時勝
- **前置條件**：Fixture「聊天兩則」；小華 T+27s 同步
- **輸入**：小華 T+30s 送 {"operationId":"00000000-0000-4000-8000-000000000033","messageText":"下次見"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt 命令回應後即首讀，期間沒有其他玩家請求；排程限制見風險。
- **預期輸出**：200，原樣訊息序 3；保存 timeout、小華勝；room.status=finished。
- **必須不變**：原棋步、原清單前兩筆與雙方最後在線等於輸入前。
- **預期 Red**：訊息成功但房仍為 playing。
- **需求依據**：FR-010、FR-012、FR-016

#### BE-55 到期後聊天清單拒讀

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止到期但仍占席的原憑證可讀聊天
- **前置條件**：Fixture「聊天兩則」；小華 T+27s 同步；小明最後在線 T0
- **輸入**：小明 T+30s GET，無內容
- **觀測通道**：先唯讀 獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt；收到 HTTP 回應後，以同樣唯讀方法首次重讀。
- **預期輸出**：403 ROOM_FORBIDDEN，沒有 messages 且未提供任一原訊息。
- **必須不變**：兩席最後在線、棋步及輸入前持久裁定等於輸入前。
- **預期 Red**：200 並回傳「你好」。
- **需求依據**：FR-010、FR-013

#### BE-56 到期快照遮蔽聊天

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止到期快照仍帶出既有訊息
- **前置條件**：Fixture「聊天兩則」；小華最後同步 T+10s 或 T+27s，分房
- **輸入**：小明 T+30s POST sync，無內容
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt
- **預期輸出**：兩資料列均 200、canAct=false、messages=[]；T+10s 列 paused，T+27s 列 finished。
- **必須不變**：小明最後在線 T0。
- **預期 Red**：任一快照包含「你好」。
- **需求依據**：FR-010、FR-013

#### BE-57 到期重播本人發訊只回原收據

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止到期重播原成功發訊時漏保存應生效的裁定
- **前置條件**：Fixture「聊天兩則」；小華 T+27s 同步
- **輸入**：小明 T+30s 重送 {"operationId":"00000000-0000-4000-8000-000000000031","messageText":"你好"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.savedGame(roomId) 與 moves(gameId) 與 獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt，再由小華 GET messages 命令回應後即首讀，期間沒有其他玩家請求；排程限制見風險。
- **預期輸出**：200、receipt 逐欄與小明原收據相同，room.canAct=false、room.messages=[]、room.status=finished，保存 timeout、小華勝。
- **必須不變**：原兩筆訊息、兩席最後在線時間及原棋步等於輸入前。
- **預期 Red**：回原收據及受限快照但首次保存值仍 in_progress。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-58 到期發訊重播不洩露聊天

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止到期重播把同房既有聊天一併放入快照
- **前置條件**：Fixture「聊天兩則」；小華 T+10s 同步 無其他頁面請求。
- **輸入**：小明 T+30s 重送 {"operationId":"00000000-0000-4000-8000-000000000031","messageText":"你好"}
- **觀測通道**：HTTP 回應，首次讀取獨立連線唯讀 OnlineRoomStore.members(roomId) 的 lastSeenAt，以小華原憑證唯讀 GET messages
- **預期輸出**：200，原 receipt 相同；room.status=paused、canAct=false、messages=[]；有權清單仍只見原兩則。
- **必須不變**：原兩筆訊息及兩席最後在線等於輸入前。
- **預期 Red**：能取回原收據但快照夾帶小華的「輪到我」。
- **需求依據**：FR-010、FR-013、FR-016

#### FE-06 雙頁訊息、外部訪客與重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4、B3／聊天室與原頁恢復
- **意圖**：防止聊天在重整後不同序或對訪客可見
- **前置條件**：Fixture「直連四頁面可重建」；按第 1 欄完成第 1 手；新增獨立訪客小美
- **輸入**：
  1. 小明在聊天輸入「你好」按「傳送」，兩頁看到後由小華輸入「輪到我」按「傳送」。
  2. 小美在房外訪客頁使用自己的憑證 GET 該房 messages。
  3. 在兩席仍有資格時重整原小明頁。
- **觀測通道**：兩房內頁聊天室、外部回應與棋盤
- **預期輸出**：
  1. 兩頁依序顯示小明「你好」與小華「輪到我」。
  2. 403 ROOM_FORBIDDEN，訪客看到 0 則該房訊息。
  3. 小明取回同一房及原席，兩頁訊息及順序與重整前相同，盤面一手、輪到小華。
- **必須不變**：第 1 手、原席及輪值等於輸入前。
- **預期 Red**：重整回來順序倒置。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-07 含標記訊息以文字節點呈現

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止聊天文字被當成 HTML
- **前置條件**：Fixture「直連四頁面可重建」
- **輸入**：小明輸入「<b>將軍</b>」並按「傳送」
- **觀測通道**：小華頁的聊天室文字與 DOM
- **預期輸出**：看到整段原字串 <b>將軍</b>，訊息內容為文字節點，無 b 元素。
- **必須不變**：對局盤面與輪值等於輸入前。
- **預期 Red**：只顯示「將軍」且有 b 元素。
- **需求依據**：FR-014、US3-3

#### FE-08 無效文字提示保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止無效訊息被加入清單
- **前置條件**：Fixture「直連四頁面可重建」
- **輸入**：小明分別輸入兩個空格與 101 個「好」，按「傳送」（分頁重建各資料列）
- **觀測通道**：小明輸入、錯誤提示與兩頁聊天室
- **預期輸出**：各列顯示「請輸入訊息」與「訊息最多 100 字」，沒有新增訊息。
- **必須不變**：草稿內容和既有清單等於送出前。
- **預期 Red**：101 字被追加到兩頁。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 雙前景頁，成功確認後對手 2 秒內看到棋步與回合 | Acceptance Journey | FE-01 | 七次皆可逐手用 2000 毫秒上限直接斷言，規格未定義統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-03、BE-04、BE-26、BE-28 |
| FR-003 | US1 | BE-07、BE-08、FE-01 |
| FR-004 | US1 | BE-09、BE-27、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-09、BE-11、BE-12、BE-13、BE-14、BE-15、BE-22、DB-06、DB-08、DB-12、BE-38、BE-39 |
| FR-006 | US1 | BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01 |
| FR-007 | US1 | BE-23、BE-25、BE-26 |
| FR-008 | US2 | DB-07、DB-09、DB-10、BE-29、BE-40、BE-41、BE-42 |
| FR-009 | US2 | BE-30、BE-31、FE-05 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、FE-05、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58 |
| FR-011 | US2 | BE-32、BE-44、FE-05 |
| FR-012 | US3 | BE-45、BE-46、BE-51、BE-52、BE-54、FE-06 |
| FR-013 | US2、US3 | BE-43、BE-47、BE-48、BE-49、BE-50、BE-51、BE-53、BE-55、BE-56、BE-57、BE-58、FE-06、FE-08 |
| FR-014 | US3 | FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、BE-09、BE-27、DB-04、DB-05、DB-13、FE-05、BE-45、FE-06 |
| FR-016 | US1、US2、US3 | DB-02、BE-05、BE-06、BE-08、BE-10、BE-11、BE-22、BE-24、BE-28、DB-05、DB-06、DB-09、DB-10、DB-11、DB-12、DB-13、BE-33、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-46、BE-53、BE-54、BE-57、BE-58 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-10 |
| SC-004 | US2、US3 | BE-32、FE-05、BE-45、FE-06 |
| SC-005 | US3 | BE-50、FE-06 |

FR-002、FR-005、FR-007、FR-008、FR-016 與 SC-003 的精確拒絕及重播由後端組觀測，畫面沒有獨立收據和提交讀取。FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 所需的文字節點、原模式操作、樣式、測量或完整雙頁旅程只能從前端確認。跨故事 FR-015、FR-016 由表內恢復、唯一收據、提交及重送案例覆蓋。

## 風險與未涵蓋

- **首次觀測及隔離。** research.md §3–4 和 OnlineTestEnvironment、OnlinePresenceScheduler 證實可推進時鐘、重啟 HTTP 並保留 MySQL；未提供 HTTP context 內暫停排程、屏障或寫入者追蹤。Store 案例先關閉 HTTP context，直接以相同 MySQL／原憑證雜湊呼叫單一命令，首次讀獨立連線的 members、moves、savedGame。這些公開讀取只執行 SELECT。拒絕或原收據的 HTTP 回應可以正確，而排程先寫／補寫後使保存值看似正確。下列逐項限制命令歸因。
  - **暫離、續期與作廢。** BE-30～BE-37、FE-05 保留原席 HTTP、同步回應與畫面。另一頁同步可能讓棋局恢復，排程、落子、離房及發訊皆可先評估。關鍵資料列停用其他頁面的請求，先讀命令回應與保存值。到期裁定的寫入者仍可能是排程。DB-13 保留原到期操作者的 Store.sync，首讀驗證逾時勝已提交與未續期；它與 BE-33 相互補足。DB-04、DB-05 單呼叫 assessRooms，證明該入口持久裁定與延後評估按實效時點取值。Store.sync 可進行原雜湊報到，但 assessRooms 沒有操作者及續期，OnlineRoom.checkIn/evaluate 只處理領域狀態。無法憑這兩案聲稱 HTTP sync 或定時接線首先寫入。讀取 GET messages 也無法發起報到。
  - **落子。** BE-38 固定到期者本來是輪值，排除先因換手失敗。DB-06 保留同一輪值和到期棋步資格，隔離後先讀已提交裁定，能抓「拒絕正確但仍 in_progress」。BE-39 改成未到期且已在線的輪值對手，保留 HTTP 回應及首讀，另由 DB-12 保留相同合法角色、原雜湊、手數與到期時點，隔離辨識漏存或多一手。DB-06 無法替代此角色。DB-08 以成功的原輪值落子觀測不續期。Store.addMove 不評估資格；OnlineRoom.play、evaluate 無原操作者授權、持久化或重播；Service.play 宣告有 Authorization，但缺可獨立無排程組裝的能力證據。其他命令／定時評估可改寫裁定，唯讀取證從不用 sync。
  - **離開。** BE-40／DB-10 固定到期失格席，BE-41／DB-09 固定仍在線勝方，BE-42／DB-07 固定未到期但暫離且尚無終局的另一席，分別辨識拒絕卻漏裁定、覆寫既定逾時勝、誤將離席當返回。Service.leave 有授權參數但無已證明的獨立組裝；OnlineRoom.resign/finish 無席位交易與期限比對。Store.leave 有原身分雜湊及時鐘，隔離後可驗保存結果；members 只能讀有效席，不能證明離席者歷史 lastSeenAt 是否被改，缺少對已離席成員的唯讀觀測。其他頁同步可能把暫離者報到，會改變同一 deadline 的結果。
  - **重播。** BE-43 保留各 HTTP 原主體、請求、狀態與快照；DB-11 在完全相同的棋步鍵、請求摘要及原席雜湊上驗原收據與首讀提交。建房／加入／準備仍以原 HTTP 比較；Store.registerRoom、joinRoom、ready 有收據參數，但宣告不足以確認對到期棋局的完整判定路徑，裸 createRoom、addMember、createGame 只提供資料寫入。重播原 leave 時操作者早已離席，BE-24 可驗收據和 room=null，和到期仍占席不同。排程、同步、落子、離房及發訊可先裁定；資料層隔離結論只用於原落子重播。
  - **聊天。** BE-52～BE-58 固定同一原席，分別驗仍合法但暫離的發訊、到期者新發、在線勝方新發、GET 到期拒讀、到期 sync 限讀及本人重播。只有 POST messages 是發訊入口；GET messages、Store 讀取只能取證，sync 會另行確認在線／裁定，其他會評估的命令或排程可代寫終局。沒有等價的公開 Service／Store 發訊與聊天重播宣告，不能由 DB-06、DB-10、DB-11 推論發訊或發訊重播的獨立保存。遇到排程可介入時，BE-53、BE-54、BE-57 保存斷言僅證明首讀時已保存，無法歸因；缺少排程隔離或寫入來源。BE-58 比對仍等待時的受限房間快照與可讀者完整清單，以守住與既有終局不同的分支。
  - **准入與棋盤。** BE-28 並行只比較兩個回應及首讀席，不假定勝方；DB-02 只保護公開 Store 的席位併發。BE-08、BE-10、BE-11 分別比對棋局 id／收據／首讀棋步；只看終局畫面會漏掉重複寫入，後續準備、加人、落子或重送不先執行。BE-23 先唯讀查準備再由 BE-25 在獨立房驗補位，避免補位修正漏清。FE-02 在後續同步前先讀 DOM，前端回應順序控制仍待瀏覽器接線驗證。
- **運行證據。** 參考摘錄無完整應用。Store 的命令行為、Clock 接線、MySQL 遷移及 HTTP／瀏覽器尚待執行驗證。未提供可穩定於交易中途注入儲存失敗的公開能力，收據與資料的部分失敗復原仍待驗；不可由重送成功或格式檢查推論。
- 人機既有演算法未提供，FE-03 只驗模式能正常落子與交回操作。UI 未定義的辨識文案依可觀測行為比對。
- 合約未定義並行或多條件失敗的完整錯誤優先序與通用成功 outcomeCode 值，固定單一拒絕原因時才比對具名碼，多條件確認拒絕及保存結果。
