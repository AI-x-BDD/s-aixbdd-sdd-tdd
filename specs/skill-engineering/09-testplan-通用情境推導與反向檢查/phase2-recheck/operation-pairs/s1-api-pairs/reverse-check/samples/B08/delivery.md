# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：spec.md FR-001～FR-018、NFR-001、SC-001～SC-005，plan.md 系統介面盤點，techstack.md、research.md §1–4，contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。
- **不納入**：
  - 依 spec.md 排除對戰技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管與歷史對局清單。首版無這些入口。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立席位、開局與行棋的公開入口。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用同一房間與已確認的一手棋，驗證離線、認輸及續局。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用同房棋局及原身分恢復，驗證訊息不影響行棋與恢復後排序。 |

- 各案例從自己的新資料建立前置條件。後續故事只依賴已驗證的公開入口。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §2、§3 O1/O3/O5、§4–5 | US1 | 前端測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4–5 | US1、US2、US3 | 前端測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US1、US2、US3 | 前端測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2、US3 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom 與 info.description | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 公開規則、Spring Boot Test HTTP、Testcontainers MySQL 8.4 整合，JaCoCo | mvn -f connect-four/backend/pom.xml verify |
| 前端測試 | F1、F2、F3、F4 | Playwright Chromium 雙頁與真服務，Node test runner 可獨立驗證狀態 | npm --prefix connect-four/frontend run test:e2e（本計畫前端案例）；npm --prefix connect-four/frontend test（狀態測試） |

測試命令見 research.md §4。下列案例與能力皆為待開發項目。D4 未有獨立的公開訊息資料存取宣告，透過 B4 的保存與恢復驗證。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| OnlineRoomStore.createRoom、addMember、members，DB-01 起 | D1 | 房間席位保存、獨立查詢讀不到席位或準備狀態 | HTTP 憑證解析、頁面 |
| OnlineRoomStore.createGame、addMove、savedGame、moves，DB-02 起 | D2 | 棋局與棋步讀回、命令回應與實際保存不一致 | HTTP 授權與畫面 |
| OnlineRoomStore.sync、play、leave、assessRooms，DB-03 起 | D2、D3 | 以原成員憑證雜湊及固定時間驗屆期交易、由唯讀查詢識別漏寫與續期 | HTTP 錯誤碼、應用注入的時鐘與排程接線 |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready，BE-01 起 | B1、D1、D2 | 准入、身分、競爭、收據與單次開局 | 真實使用者頁面 |
| POST /api/online/rooms/{roomId}/moves，BE-11 起 | B2、D2 | 伺服器行棋規則、操作收據、終局與拒絕 | 頁面狀態套用 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave，BE-05 起 | B3、D1、D2、D3 | 有狀態同步、房間事務、期限與認輸在 HTTP 的接線 | 只靠回應無法區分排程先寫或請求寫入 |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages，US3 首個後端案例起 | B4、D4 | 授權、訊息文字、單次保存、排序與持久恢復。GET 唯讀訊息 | 裁定與在線時間需 Store 觀測，GET 無這些欄位 |

### 前端測試

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 首頁模式選單、建房與準備，FE-01 起 | F1 | 房間操作接線、座位與按鈕、既有模式入口 | 競爭下資料庫唯一性 |
| 雙頁棋盤與回合，FE-01 起 | F2 | 真頁面同步、棋局呈現、晚到回應被丟棄 | 寫入歸因與資料庫約束 |
| 離房確認、原頁重整與斷線，FE-07 起 | F3 | 續局、鎖盤與裁定提示 | 單一命令寫入裁定的時序 |
| 聊天輸入、訊息清單，US3 旅程起 | F4 | 純文字、順序、重整恢復 | API 拒絕分支全組合 |

### 共同狀態的候選邊界

- 有狀態的同步由頁面輪詢、HTTP sync、OnlineRoomService.sync 與 OnlineRoomStore.sync 進入。它能續期及裁定。定時評估 assessRooms 只評估，不能代表任一席位返回。OnlineRoom.evaluate、checkIn、away、expired 只提供領域結果，無法證明保存。members 與 savedGame 是 research.md §3 證實的獨立唯讀觀測，先讀它們再開任何後續輪詢。GET messages 只能證明訊息，不能證明期限或裁定。
- 落子候選為欄按鈕、HTTP moves、OnlineRoomService.play、OnlineRoomStore.play、OnlineRoom.play、addMove。最後兩個各只驗領域或低階寫入。離房候選為畫面、HTTP leave、OnlineRoomService.leave、OnlineRoomStore.leave、OnlineRoom.resign／finish。領域方法不保存。Store 命令有原身分雜湊、操作識別與確切時鐘，因果案例以同庫直接 Store 排除 HTTP context 內的排程與輪詢。Store 交易作用及應用接線待建，HTTP 與瀏覽器仍保留。
- 聊天可由畫面與 B4 POST 送出，現有公開宣告沒有同效果的服務或 Store 方法。sync 會裁定但不送訊息，GET 只讀訊息。聊天室的首次裁定歸因依 HTTP 環境能否控制排程，見風險。到期命令的拒絕須保留棋步與期限，且必須完成當時應有的裁定。依合約 info.description 及 playMove 的明文例外，FR-005 的拒絕不阻止 FR-010 的獨立裁定。

## 測試資料與環境

### 環境

- **資料庫**：每案例使用全新或已完整重置的隔離 MySQL 8.4 connect_four_test，套用 Flyway。重啟案例僅重啟 HTTP，沿用該案例的 MySQL。未啟動 HTTP 的 Store 案例只開該隔離庫，同一案例的首次讀取使用公開唯讀查詢。
- **時間**：T0 為 2026-12-13 00:00:00 UTC。T+n 指業務時鐘設為 T0 後 n 秒，同一動作與首次觀測期間維持該時間。單一歸因案例沒有自動排程、頁面、其他請求，除非該案例明確將評估或同步指定為目標。HTTP 隔離能力尚待驗證。一般非期限 HTTP 案例停在 T0。
- **先手**：依 research.md §4，控制先手為小明，另一次準備測試指定小華。紅黃身分均從成員資料辨認。瀏覽器的受控時計與抽籤接線須在相應案例可用。
- **瀏覽器**：Chromium 獨立情境，同一玩家只在原分頁重整。隔離前端 5194、後端 8194，或隔離測試服務實際取得的埠。同步效能量測使用實時時計、兩個前景頁面、無額外網路延遲。
- **識別**：小明、小華、小美各持獨立高熵 Bearer 憑證。R、G、碼、成員識別取自建立／加入／準備回應。資料庫直接案例的 R、G、小明、小華 UUID 分別為 10000000-0000-4000-8000-000000000001 至 10000000-0000-4000-8000-000000000004，房碼 K7M4PX，雜湊分別為 32 個 0x11／0x22。op(n) 為 20000000-0000-4000-8000- 加上補零至 12 位的十進位 n。相同 n、身分、端點、輸入代表原操作重送。直接 Store 的原請求摘要以 32 個相同位元組表示，位元組取 n（直接資料案例均小於 256）。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層單席 | 小明在 K7M4PX 紅席 | createRoom(R, K7M4PX, 小明識別, 小明, 小明雜湊, T0) | US1 DB-01 之後 |
| 資料層一手 | 小明、小華兩席，G 已確認第 1 手欄 1 | 資料層單席；addMember(R, 小華識別, 小華, 黃席, 小華雜湊, T0)，createGame(R, G, 小明識別, T0)，addMove(G, 1, 1) | US1 DB-02 之後 |
| 單席等待房 | 小明、房碼及 R | 小明 POST /api/online/rooms，operationId=op(1)、nickname=小明 | US1 BE-01 之後 |
| 雙席等待房 | 小明、小華同房，尚未準備 | 單席等待房；小華 POST /api/online/rooms/join，operationId=op(2)、nickname=小華、code=碼 | US1 BE-02 之後 |
| 小明已準備 | 雙席，小明準備且無棋局 | 雙席等待房；小明 POST /api/online/rooms/{roomId}/ready，operationId=op(3) | US1 BE-06 之後 |
| 空盤對局 | G 空盤，小明先手 | 小明已準備；小華 POST /api/online/rooms/{roomId}/ready，operationId=op(4) | US1 BE-09 之後 |
| 已確認一手 | 小明第 1 手第 1 欄，小華下一手 | 空盤對局；小明 POST /api/online/rooms/{roomId}/moves，operationId=op(11)、gameId=G、turnNumber=1、columnNumber=1 | US1 BE-11 之後 |
| 直連四終局 | 小明獲勝，欄序 1,2,1,2,1,2,1 | 空盤對局；從小明起交替 POST /api/online/rooms/{roomId}/moves，gameId=G、turnNumber=n、operationId=op(20+n)、columnNumber 依欄序 | US1 BE-12 之後 |
| 雙頁空盤 | 小明、小華原頁同房並準備，空盤 | 兩頁選線上雙人，填暱稱。小明「建立房間」，小華填取得的房碼並「加入房間」，各按「準備」 | US1 FE-01 之後 |
| 雙頁一手 | 兩頁確認欄 1 一顆棋 | 雙頁空盤；小明按第 1 欄 | US1 FE-01 之後 |
| 一則已保存訊息 | 小明在已確認一手的房間送出「你好」 | 已確認一手；小明 POST /api/online/rooms/{roomId}/messages，operationId=op(51)、messageText=你好 | US3 BE-36 之後 |

欄與列從 1 起算，列由下而上。未特別註明時，棋序均為小明起、兩席交替，gameId=G，turnNumber 為棋步序號 n，每步使用 op(100+n)。同欄落點列等於該欄落子後的顆數。各終局序列以前綴逐手檢查無提前連四，滿盤序列各欄 6 顆。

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

- 狀態碼、布林、識別、欄位值、字串與枚舉逐值相等。歸還原收據以欄位值比對，當前房間快照另判。
- 盤面以 6×7 同座標逐格比對，未列出的初始格為空。保存棋步依手數、訊息依序號逐筆比對，筆數須相同。成員依識別配對。時間以 UTC 精確比對，2 秒門檻含等於。
- 維持原值以動作前基線比對。無資料表示公開查詢結果或陣列為空。畫面文字可見，鎖盤指全部七個欄控制不可用。單一欄位置依棋盤列欄比對。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證

#### DB-01 保存初始席位

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止建房後無法讀回房主席位
- **前置條件**：環境段「資料庫」「時間」「識別」
- **輸入**：createRoom(R, K7M4PX, 小明識別, 小明, 小明雜湊, T0)，接著 members(R)
- **觀測通道**：首次唯讀 OnlineRoomStore.members(R) 回傳
- **預期輸出**：成員恰為小明，識別等於輸入、紅席、ready=false、lastSeenAt=T0
- **必須不變**：無，輸入前無房間
- **預期 Red**：成員清單為空
- **需求依據**：FR-001、FR-015

#### DB-02 保存一手棋

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.addMember、createGame、addMove、savedGame、moves
- **意圖**：防止已確認棋步無法從新查詢讀回
- **前置條件**：Fixture「資料層單席」
- **輸入**：addMember(R, 小華識別, 小華, 黃席, 小華雜湊, T0)。createGame(R, G, 小明識別, T0)。addMove(G, 1, 1)
- **觀測通道**：首次唯讀 OnlineRoomStore.savedGame(R) 回傳及 moves(G)、members(R)
- **預期輸出**：棋局 id=G，firstMemberId 為小明，moves 恰為 (G,1,1)，result=in_progress、winner 為空。小華為黃席
- **必須不變**：小明保持原識別及紅席
- **預期 Red**：savedGame 有棋局但 moves 無棋步
- **需求依據**：FR-005、FR-015

#### BE-01 建房取得房碼

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止成功建房後沒有可分享的房碼
- **前置條件**：環境段「資料庫」「時間」「識別」
- **輸入**：小明送 operationId=op(1)、nickname=小明
- **觀測通道**：HTTP 回應
- **預期輸出**：201、room.code 為非空、room.status=waiting、room.members 只有小明且 youMemberId 為本人
- **必須不變**：無，輸入前無房間
- **預期 Red**：201 但房碼空白
- **需求依據**：FR-001

#### BE-02 第二位加入原房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止合法房碼加入到不同房
- **前置條件**：Fixture「單席等待房」
- **輸入**：小華送 operationId=op(2)、code=碼、nickname=小華
- **觀測通道**：HTTP 回應
- **預期輸出**：201、room.id=R、兩席不同且恰為小明與小華
- **必須不變**：房碼與小明座位保持原值
- **預期 Red**：201 但 room.id 與建房回應不同
- **需求依據**：FR-001、US1-1

#### BE-03 同一入房操作只取得一席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join、members
- **意圖**：防止同憑證同識別重送另分席位
- **前置條件**：Fixture「單席等待房」
- **輸入**：小華並行送兩份 operationId=op(2)、code=碼、nickname=小華
- **觀測通道**：兩回應及唯讀 members(R)
- **預期輸出**：兩次均 201、receipt 逐欄相同，且只有小明、小華兩席
- **必須不變**：小明識別與席位保持
- **預期 Red**：兩回應 receipt.memberId 不同
- **需求依據**：FR-016

#### BE-04 同搶唯一空席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join、members
- **意圖**：防止兩個訪客同時取得最後一席
- **前置條件**：Fixture「單席等待房」
- **輸入**：小華送 operationId=op(2)、code=碼、nickname=小華，小美送 operationId=op(5)、code=碼、nickname=小美，兩請求重疊
- **觀測通道**：兩回應和唯讀 members(R)
- **預期輸出**：恰一個 201，另一個 409 ROOM_FULL，唯讀清單恰兩席且新席識別等於 201 的成員
- **必須不變**：小明原席保持
- **預期 Red**：兩個請求皆 201
- **需求依據**：FR-002、FR-016、US1-2

#### BE-05 原成員同步快照

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止已入房的原身分同步取得其他房
- **前置條件**：Fixture「雙席等待房」
- **輸入**：小明、小華各提交無本文的同步
- **觀測通道**：兩份回應
- **預期輸出**：均 200、id=R、code 相同、兩份 members 相同且 youMemberId 各自正確
- **必須不變**：兩席及準備值與加入回應一致
- **預期 Red**：小華同步拿到不同 id
- **需求依據**：FR-001、FR-015

#### BE-06 只有一人準備時不開局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止單方按準備就開局
- **前置條件**：Fixture「雙席等待房」
- **輸入**：小明送 operationId=op(3)
- **觀測通道**：HTTP 回應與唯讀 savedGame(R)
- **預期輸出**：200、room.game=null、只有小明 ready=true，savedGame 空
- **必須不變**：小華仍未準備
- **預期 Red**：room.game 有值
- **需求依據**：FR-003、US1-3

#### BE-07 等待房釋位並清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST /api/online/rooms/{roomId}/leave、members
- **意圖**：防止離房後留下不可重新準備的房間
- **前置條件**：Fixture「小明已準備」
- **輸入**：小華送 operationId=op(6)。首次唯讀後小美以 operationId=op(5)、code=碼、nickname=小美 加入
- **觀測通道**：離開回應、唯讀 members(R)、加入回應
- **預期輸出**：離開 200，唯讀只有小明且 ready=false，小美加入 201 並取得原空出的席色
- **必須不變**：小明仍在原座位
- **預期 Red**：小明仍 ready=true 或第三席無法補入
- **需求依據**：FR-007、US1-7

#### BE-08 最後離開使舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止空房仍可由舊碼加入
- **前置條件**：Fixture「單席等待房」
- **輸入**：小明送 operationId=op(7)。小美再以 operationId=op(5)、code=碼、nickname=小美 加入
- **觀測通道**：兩個 HTTP 回應與唯讀 members(R)
- **預期輸出**：離開 200，加入 404 ROOM_NOT_FOUND，active 成員為空
- **必須不變**：無，唯一席位會釋出
- **預期 Red**：小美使用舊碼取得 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-09 另一席準備建立唯一空盤

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready、savedGame
- **意圖**：防止兩席準備後未形成一局共同空盤
- **前置條件**：Fixture「小明已準備」
- **輸入**：小華送 operationId=op(4)。以同一請求重送，再送 operationId=op(9)。獨立新房再做一次並控制小華為先手
- **觀測通道**：三份回應、savedGame(R) 及兩位原身分同步回應
- **預期輸出**：首開 200，room.status=playing、moveCount=0、42 格空，預設先手小明、另房小華。每房三次回應的 game.id 及兩席同步所見先手一致。同操作重送回原收據
- **必須不變**：席位識別及分配保持
- **預期 Red**：重送時 game.id 改變，或抽籤選小華卻仍由小明先手
- **需求依據**：FR-003、FR-016、US1-3

#### BE-10 房外不能準備

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/{roomId}/ready、members
- **意圖**：防止房外憑證替原席準備
- **前置條件**：Fixture「雙席等待房」
- **輸入**：小美送 operationId=op(3)
- **觀測通道**：HTTP 回應與唯讀 members(R)
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：兩席皆 ready=false
- **預期 Red**：200 且有席位變成 ready=true
- **需求依據**：FR-016

#### BE-11 合法落子遵守重力

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、moves
- **意圖**：防止第一手落在非最低空列
- **前置條件**：Fixture「空盤對局」
- **輸入**：小明送 operationId=op(11)、gameId=G、turnNumber=1、columnNumber=1
- **觀測通道**：回應、savedGame(R)、moves(G)
- **預期輸出**：200、receipt.move 為 (1,1,1,小明席色)，盤面只有底列欄 1 有棋，moveCount=1，下一手為小華 turnNumber=2。保存棋步恰為 (G,1,1)
- **必須不變**：棋局識別及首手身分保持
- **預期 Red**：receipt.move.rowNumber=2 或底列欄 1 為空
- **需求依據**：FR-004、FR-005、FR-015

#### BE-12 直連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止直連四時保存錯誤的終局結果
- **前置條件**：Fixture「空盤對局」
- **輸入**：依環境與棋序約定交替出手，欄序 1,2,1,2,1,2,1
- **觀測通道**：逐步 HTTP 回應與最後的唯讀 savedGame(R)。兩席同步回應
- **預期輸出**：前 6 手均為 in_progress，末手成功且 moveCount=7、room.status=finished、result=connect_four、勝方=小明，currentMemberId、turnNumber 都為 null。唯讀保存及兩席結果一致
- **必須不變**：末手之前的棋步完全相同
- **預期 Red**：第 7 手後 result=in_progress
- **需求依據**：FR-006、US1-6

#### BE-13 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止橫連四時保存錯誤的終局結果
- **前置條件**：Fixture「空盤對局」
- **輸入**：依環境與棋序約定交替出手，欄序 4,3,2,2,4,5,6,3,5,3,4,7,7,1,6
- **觀測通道**：逐步 HTTP 回應與最後的唯讀 savedGame(R)。兩席同步回應
- **預期輸出**：前 14 手均為 in_progress，末手成功且 moveCount=15、room.status=finished、result=connect_four、勝方=小明，currentMemberId、turnNumber 都為 null。唯讀保存及兩席結果一致
- **必須不變**：末手之前的棋步完全相同
- **預期 Red**：第 15 手後 result=in_progress
- **需求依據**：FR-006、US1-6

#### BE-14 左低右高斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止左低右高斜連四時保存錯誤的終局結果
- **前置條件**：Fixture「空盤對局」
- **輸入**：依環境與棋序約定交替出手，欄序 4,3,2,2,4,5,6,3,5,3,4,7,7,1,2,4
- **觀測通道**：逐步 HTTP 回應與最後的唯讀 savedGame(R)。兩席同步回應
- **預期輸出**：前 15 手均為 in_progress，末手成功且 moveCount=16、room.status=finished、result=connect_four、勝方=小華，currentMemberId、turnNumber 都為 null。唯讀保存及兩席結果一致
- **必須不變**：末手之前的棋步完全相同
- **預期 Red**：第 16 手後 result=in_progress
- **需求依據**：FR-006、US1-6

#### BE-15 左高右低斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止左高右低斜連四時保存錯誤的終局結果
- **前置條件**：Fixture「空盤對局」
- **輸入**：依環境與棋序約定交替出手，欄序 4,3,2,2,4,5,6,3,5,3,4,7,3
- **觀測通道**：逐步 HTTP 回應與最後的唯讀 savedGame(R)。兩席同步回應
- **預期輸出**：前 12 手均為 in_progress，末手成功且 moveCount=13、room.status=finished、result=connect_four、勝方=小明，currentMemberId、turnNumber 都為 null。唯讀保存及兩席結果一致
- **必須不變**：末手之前的棋步完全相同
- **預期 Red**：第 13 手後 result=in_progress
- **需求依據**：FR-006、US1-6

#### BE-16 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止滿盤無連四時保存錯誤的終局結果
- **前置條件**：Fixture「空盤對局」
- **輸入**：依環境與棋序約定交替出手，欄序 1,4,5,6,1,2,7,1,4,4,3,1,4,4,5,4,1,3,6,1,6,7,3,5,7,3,6,2,3,6,2,6,3,2,2,7,5,5,5,2,7,7
- **觀測通道**：逐步 HTTP 回應與最後的唯讀 savedGame(R)。兩席同步回應
- **預期輸出**：前 41 手均為 in_progress，末手成功且 moveCount=42、room.status=finished、result=draw、勝方=無，currentMemberId、turnNumber 都為 null。唯讀保存及兩席結果一致
- **必須不變**：末手之前的棋步完全相同
- **預期 Red**：第 42 手後 result=in_progress
- **需求依據**：FR-006、US1-6

#### BE-17 滿盤同時連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止滿盤同時連四時保存錯誤的終局結果
- **前置條件**：Fixture「空盤對局」
- **輸入**：依環境與棋序約定交替出手，欄序 2,7,5,3,6,6,1,1,2,4,5,5,2,4,3,3,6,3,7,5,6,2,3,5,3,4,5,2,7,1,1,7,7,7,4,4,6,4,2,6,1,1
- **觀測通道**：逐步 HTTP 回應與最後的唯讀 savedGame(R)。兩席同步回應
- **預期輸出**：前 41 手均為 in_progress，末手成功且 moveCount=42、room.status=finished、result=connect_four、勝方=小華，currentMemberId、turnNumber 都為 null。唯讀保存及兩席結果一致
- **必須不變**：末手之前的棋步完全相同
- **預期 Red**：第 42 手後 result=draw
- **需求依據**：FR-006、US1-6

#### BE-18 輪錯人被拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止輪錯人時寫入棋步
- **前置條件**：Fixture「空盤對局」
- **輸入**：小華送 operationId=op(30)、gameId=G、turnNumber=1、columnNumber=1
- **觀測通道**：錯誤回應及前後的唯讀 savedGame(R)
- **預期輸出**：HTTP 409，code=WRONG_TURN
- **必須不變**：已確認棋步及其順序維持動作前的基線，勝方與 result 保持原值
- **預期 Red**：回應拒絕但 savedGame 仍增加一手
- **需求依據**：FR-005、US1-5

#### BE-19 錯手數被拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止錯手數時寫入棋步
- **前置條件**：Fixture「已確認一手」
- **輸入**：小華送 operationId=op(30)、gameId=G、turnNumber=1、columnNumber=2
- **觀測通道**：錯誤回應及前後的唯讀 savedGame(R)
- **預期輸出**：HTTP 409，code=STALE_TURN
- **必須不變**：已確認棋步及其順序維持動作前的基線，勝方與 result 保持原值
- **預期 Red**：回應拒絕但 savedGame 仍增加一手
- **需求依據**：FR-005、US1-5

#### BE-20 滿欄被拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止滿欄時寫入棋步
- **前置條件**：Fixture「空盤對局」。先按棋序約定交替六手，每手均在第 3 欄，六列已滿
- **輸入**：小明送 operationId=op(30)、gameId=G、turnNumber=7、columnNumber=3
- **觀測通道**：錯誤回應及前後的唯讀 savedGame(R)
- **預期輸出**：HTTP 409，code=COLUMN_FULL
- **必須不變**：已確認棋步及其順序維持動作前的基線，勝方與 result 保持原值
- **預期 Red**：回應拒絕但 savedGame 仍增加一手
- **需求依據**：FR-005、US1-5

#### BE-21 越界被拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止越界時寫入棋步
- **前置條件**：Fixture「空盤對局」
- **輸入**：小明送 operationId=op(30)、gameId=G、turnNumber=1、columnNumber=8
- **觀測通道**：錯誤回應及前後的唯讀 savedGame(R)
- **預期輸出**：HTTP 400，code=INVALID_COLUMN
- **必須不變**：已確認棋步及其順序維持動作前的基線，勝方與 result 保持原值
- **預期 Red**：回應拒絕但 savedGame 仍增加一手
- **需求依據**：FR-005、US1-5

#### BE-22 終局再落子被拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止終局再落子時寫入棋步
- **前置條件**：Fixture「直連四終局」
- **輸入**：小華送 operationId=op(30)、gameId=G、turnNumber=8、columnNumber=3
- **觀測通道**：錯誤回應及前後的唯讀 savedGame(R)
- **預期輸出**：HTTP 409，code=GAME_FINISHED
- **必須不變**：已確認棋步及其順序維持動作前的基線，勝方與 result 保持原值
- **預期 Red**：回應拒絕但 savedGame 仍增加一手
- **需求依據**：FR-005、US1-5

#### BE-23 房外落子被拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止房外落子時寫入棋步
- **前置條件**：Fixture「空盤對局」
- **輸入**：小美送 operationId=op(30)、gameId=G、turnNumber=1、columnNumber=1
- **觀測通道**：錯誤回應及前後的唯讀 savedGame(R)
- **預期輸出**：HTTP 403，code=ROOM_FORBIDDEN
- **必須不變**：已確認棋步及其順序維持動作前的基線，勝方與 result 保持原值
- **預期 Red**：回應拒絕但 savedGame 仍增加一手
- **需求依據**：FR-016

#### BE-24 同手並行只落一顆

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止同一手的兩個請求各寫入一次
- **前置條件**：Fixture「空盤對局」
- **輸入**：小明並行送兩份 operationId=op(11)、gameId=G、turnNumber=1、columnNumber=1
- **觀測通道**：兩回應、savedGame(R) 及兩席同步
- **預期輸出**：兩個 200 且 receipt.move 相同，僅一個 (G,1,1)，moveCount=1，下一手只換到小華 turnNumber=2
- **必須不變**：棋局識別與先手保持
- **預期 Red**：相同收據但保存有兩手或下一手仍為小明
- **需求依據**：FR-016、SC-003

#### BE-25 操作識別更換輸入被拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止操作識別被用來提交另一筆輸入
- **前置條件**：Fixture「已確認一手」
- **輸入**：小明以原 op(11) 送 gameId=G、turnNumber=1、columnNumber=2
- **觀測通道**：HTTP 回應及唯讀 savedGame(R)
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：已確認棋步及其順序維持動作前的基線
- **預期 Red**：回傳原成功收據或另寫欄 2
- **需求依據**：FR-016

#### FE-01 兩頁從建房完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、房間與棋盤
- **意圖**：防止雙方無法透過正式畫面完成同一局
- **前置條件**：環境段「瀏覽器」「先手」
- **輸入**：
  1. 小明在「線上雙人」填「暱稱」小明，按「建立房間」。
  2. 小華在獨立頁面選「線上雙人」，填「暱稱」小華與小明頁面的「房碼」，按「加入房間」。
  3. 兩頁各按一次「準備」。
  4. 小明按第 1 欄，小華按第 2 欄，交替欄序 1,2,1,2,1,2,1。每步在雙方確認當前盤面後才按下一欄。
- **觀測通道**：兩頁房碼、成員席位、盤面、手數、回合標示與欄位控制
- **預期輸出**：
  1. 小明得到房碼，畫面顯示「等待朋友加入」。
  2. 兩頁同碼、同兩名玩家及紅黃席，各自為原席。
  3. 兩頁顯示一局空盤，手數 0，小明看到「輪到你了」，小華各欄停用。
  4. 第 1～6 手均各增加一顆棋與一手且只開放下一位落子。第 7 手小明在第 1 欄四顆直連，兩頁均看到「小明獲勝」並鎖盤。
- **必須不變**：雙方分配的席位在整個對局中保持
- **預期 Red**：第 7 手後兩頁勝方不同，或仍能落子
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到快照不能倒退棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／同房棋盤
- **意圖**：防止新畫面被同房舊版本覆蓋
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：在回應已由服務產生後，暫留小華的一份空盤同步回應。小明按第 1 欄，小華先收到新 revision 的同步且顯示第 1 手，才交付暫留回應。
- **觀測通道**：實際到達順序與小華的棋盤、手數、回合文字
- **預期輸出**：舊 revision 交付後仍是 1 手、欄 1 底列有棋且小華看到「輪到你了」
- **必須不變**：已顯示的新版本棋盤保持
- **預期 Red**：延遲回應使手數回到 0
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式仍可由選單遊玩

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單與畫面
- **意圖**：防止既有對戰模式無法由選單繼續遊玩
- **前置條件**：環境段「瀏覽器」
- **輸入**：自模式選單依次進入「同機雙人」「人機對戰」，各在第 1 欄落子後回選單
- **觀測通道**：首頁及各模式棋盤
- **預期輸出**：同機兩席維持紅黃輪替。人機顯示電腦席，電腦走棋時禁止輸入且會回一手
- **必須不變**：無，各段開啟新盤
- **預期 Red**：人機不回棋
- **需求依據**：FR-017、US1-8

#### FE-04 線上對戰採用指定外觀

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤使用錯誤外觀
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小華按第 2 欄
- **觀測通道**：兩頁可見樣式
- **預期輸出**：背景 #0B1630，兩棋色 #F76472 與 #FFD15C，字體序列 system-ui, -apple-system, BlinkMacSystemFont, sans-serif
- **必須不變**：小明已確認的第 1 顆仍為原棋色
- **預期 Red**：兩席棋色相同
- **需求依據**：FR-018、US1-8

#### FE-05 對手兩秒內看到新回合

- **類型**：TDD Slice
- **介面／seam**：F2／雙頁棋盤
- **意圖**：防止本機正常連線的已確認落子逾兩秒才出現在對手頁
- **前置條件**：Fixture「雙頁空盤」。環境段「瀏覽器」的實時量測設定
- **輸入**：小明按第 1 欄，從發起頁接到成功確認的時刻開始計時
- **觀測通道**：小明成功確認與小華棋盤、手數、回合文字的首個符合時點，使用同一經過時間基準
- **預期輸出**：兩秒內小華顯示第 1 手欄 1 底列與「輪到你了」
- **必須不變**：雙方席位不變
- **預期 Red**：超過 2 秒仍未同時顯示棋步與新回合
- **需求依據**：NFR-001、SC-002

#### FE-06 加入被拒時顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、入房表單
- **意圖**：防止加入失敗時畫面無法讓訪客辨認原因。
- **前置條件**：Fixture「雙頁空盤」用其建房及加入步驟停在雙席等候狀態。另由獨立頁面中的小美建立單席等候房，記錄該房碼並按「離開房間」關房。各資料列均另開房外訪客頁面。
- **輸入**：在「線上雙人」填「暱稱」為小傑，再分別用雙席房碼及已關房碼填「房碼」，按「加入房間」。
- **觀測通道**：訪客入房表單、房內兩名成員畫面。
- **預期輸出**：雙席房顯示「房間已滿」。已關房顯示「找不到房間，或房碼已失效」。
- **必須不變**：雙席房房內頁面維持小明、小華與其原席。
- **預期 Red**：房滿或失效時沒有對應提示，且訪客頁顯示加入成功。
- **需求依據**：FR-002、FR-007、US1-2

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-07 驗證

#### DB-03 同步續期可獨立讀回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止同步續期可獨立讀回時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境
- **輸入**：小明 OnlineRoomStore.sync(R, 小明雜湊, Clock=T+4)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：小明 lastSeenAt=T+4，小華仍為 T0
- **必須不變**：已確認棋步及其順序維持動作前的基線
- **預期 Red**：回應成功但小明仍為 T0
- **需求依據**：FR-010、FR-015

#### DB-04 剛低於暫離界線可落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止剛低於暫離界線可落子時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境
- **輸入**：小華 OnlineRoomStore.play(R, 小華雜湊, op(40), 32 個 0x28, G, 2, 2, T+4.999999)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：成功，保存 (G,1,1)、(G,2,2)，result=in_progress
- **必須不變**：雙方 lastSeenAt=T0
- **預期 Red**：第 2 手未保存
- **需求依據**：FR-005、FR-009、FR-010

#### DB-05 在線者遇對手達 5 秒不可落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止在線者遇對手達 5 秒不可落子時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小華 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+4)
- **輸入**：小華 OnlineRoomStore.play(R, 小華雜湊, op(40), 32 個 0x28, G, 2, 2, T+5)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：落子被拒，result=in_progress
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：第 2 手仍保存
- **需求依據**：FR-009、FR-010、US2-2

#### DB-06 暫離的當前席不能靠落子返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止暫離的當前席不能靠落子返回時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小明 OnlineRoomStore.sync(R, 小明雜湊, Clock=T+4)
- **輸入**：小華 OnlineRoomStore.play(R, 小華雜湊, op(40), 32 個 0x28, G, 2, 2, T+5)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：落子被拒，小華 lastSeenAt=T0
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：小華 lastSeenAt=T+5
- **需求依據**：FR-009、FR-010

#### DB-07 獨立定時評估保存逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止獨立定時評估保存逾時時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小華 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+28)
- **輸入**：OnlineRoomStore.assessRooms(Clock=T+30)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：result=timeout、勝方小華
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：仍是 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 過期席同步時對手在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止過期席同步時對手在線時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小華 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+28)
- **輸入**：小明 OnlineRoomStore.sync(R, 小明雜湊, Clock=T+30)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：本人可讀終局，result=timeout、勝方小華，小明 lastSeenAt=T0
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：仍為 in_progress 或小明期限已重設
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 過期席同步時對手暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止過期席同步時對手暫離時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小華 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+20)
- **輸入**：小明 OnlineRoomStore.sync(R, 小明雜湊, Clock=T+30)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：等待小華，result=in_progress、勝方空，小明 lastSeenAt=T0
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：小明 lastSeenAt=T+30 或誤判勝方
- **需求依據**：FR-010、FR-015、US2-4

#### DB-10 未到期對手在等候時同步返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止未到期對手在等候時同步返回時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小華 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+20)。OnlineRoomStore.assessRooms(Clock=T+30) 並確認仍未裁定
- **輸入**：小華 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+31)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：result=timeout、勝方小華，小華 lastSeenAt=T+31
- **必須不變**：已確認棋步及其順序維持動作前的基線，小明仍 T0
- **預期 Red**：回傳可見勝方但唯讀仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 兩席同達 30 秒時同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止兩席同達 30 秒時同步時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境
- **輸入**：小明 OnlineRoomStore.sync(R, 小明雜湊, Clock=T+30)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：result=void、勝方空，雙方維持 T0
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：仍 in_progress 或小明續期
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 過期當前玩家送出合法欄

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止過期當前玩家送出合法欄時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小明 OnlineRoomStore.sync(R, 小明雜湊, Clock=T+28)
- **輸入**：小華 OnlineRoomStore.play(R, 小華雜湊, op(40), 32 個 0x28, G, 2, 2, T+30)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：第 2 手被拒，保存 result=timeout、勝方小明
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：拒絕後首讀仍為 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 在線當前玩家在對手到期時送棋

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止在線當前玩家在對手到期時送棋時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小華 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+28)
- **輸入**：小華 OnlineRoomStore.play(R, 小華雜湊, op(40), 32 個 0x28, G, 2, 2, T+30)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：第 2 手被拒，保存 result=timeout、勝方小華
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：回絕了落子卻沒有保存裁定
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 錯誤手數與逾時同時生效

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止錯誤手數與逾時同時生效時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小華 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+28)
- **輸入**：小華 OnlineRoomStore.play(R, 小華雜湊, op(40), 32 個 0x28, G, 1, 2, T+30)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：錯手數遭拒，仍保存 result=timeout、勝方小華
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：提前拒絕使 result=in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 輪錯人與逾時同時生效

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止輪錯人與逾時同時生效時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小明 OnlineRoomStore.sync(R, 小明雜湊, Clock=T+28)
- **輸入**：小明 OnlineRoomStore.play(R, 小明雜湊, op(40), 32 個 0x28, G, 2, 2, T+30)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：輪錯人遭拒，仍保存 result=timeout、勝方小明
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：提前拒絕使 result=in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 過期席離開且對手在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止過期席離開且對手在線時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小華 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+28)
- **輸入**：小明 OnlineRoomStore.leave(R, 小明雜湊, op(40), 32 個 0x28, Clock=T+30)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：操作遭拒，小明原席仍可讀，保存 result=timeout、勝方小華
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：錯記 resignation 或仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-17 在線席離開且對手到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止在線席離開且對手到期時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小華 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+28)
- **輸入**：小華 OnlineRoomStore.leave(R, 小華雜湊, op(40), 32 個 0x28, Clock=T+30)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：先保存 result=timeout、勝方小華，再完成合格原席離房
- **必須不變**：已確認棋步及其順序維持動作前的基線，小明 lastSeenAt=T0
- **預期 Red**：錯記 resignation、勝方小明
- **需求依據**：FR-010、FR-015、US2-4

#### DB-18 過期席離開且對手暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止過期席離開且對手暫離時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小華 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+20)
- **輸入**：小明 OnlineRoomStore.leave(R, 小明雜湊, op(40), 32 個 0x28, Clock=T+30)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：操作遭拒，等待小華，result=in_progress、勝方空，原兩席仍可讀
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：結果變成 resignation
- **需求依據**：FR-010、FR-015、US2-4

#### DB-19 兩席皆過期時離開

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止兩席皆過期時離開時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境
- **輸入**：小明 OnlineRoomStore.leave(R, 小明雜湊, op(40), 32 個 0x28, Clock=T+30)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：操作遭拒且保存 result=void、勝方空
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：拒絕但仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-20 可返回的暫離席主動離開

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止可返回的暫離席主動離開時發生錯誤的保存結果
- **前置條件**：Fixture「資料層一手」，使用環境段「資料庫」「時間」的無 HTTP、無排程環境。小華 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+20)。OnlineRoomStore.assessRooms(Clock=T+30) 並確認仍在等待
- **輸入**：小華 OnlineRoomStore.leave(R, 小華雜湊, op(40), 32 個 0x28, Clock=T+31)
- **觀測通道**：命令回傳，隨即首次唯讀 savedGame(R)、members(R)，此時尚未執行其他命令或評估
- **預期輸出**：保存 result=resignation、勝方小明，小華釋位
- **必須不變**：已確認棋步及其順序維持動作前的基線，小明 lastSeenAt=T0
- **預期 Red**：離房卻仍等待
- **需求依據**：FR-008、FR-010

#### DB-21 暫離對手直至自己的期限才作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止先到期的一席使仍可返回的對手提前作廢
- **前置條件**：Fixture「資料層一手」，環境段「資料庫」「時間」的無 HTTP、無排程環境。小華在 T+20 以 OnlineRoomStore.sync(R, 小華雜湊, Clock=T+20) 報到一次。
- **輸入**：分別在 T+30、T+49.999999、T+50 直接呼叫 OnlineRoomStore.assessRooms，時鐘各固定於該時點。
- **觀測通道**：每次評估後，下一次評估前各從唯讀 savedGame(R)、members(R) 讀取。
- **預期輸出**：前兩次仍為 in_progress、勝方空。第三次恰於小華滿 30 秒時保存 void、勝方空。
- **必須不變**：各次棋步、兩席與 lastSeenAt 仍為原值，小明 T0、小華 T+20。
- **預期 Red**：第一次評估時就讀到 void，或 T+50 仍讀到 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-26 認輸與重送保留同一終局

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave、savedGame
- **意圖**：防止重送認輸改寫原勝方
- **前置條件**：Fixture「已確認一手」
- **輸入**：小明送 operationId=op(41)，首次唯讀後重送原請求，小華其後同步
- **觀測通道**：兩個回應、各次後 savedGame(R) 與小華同步
- **預期輸出**：兩次 200，重送 room=null、receipt 相同。首讀與重送後均是 result=resignation、winner 為小華。同步 finished，下一手與當前玩家為 null
- **必須不變**：已確認棋步及其順序維持動作前的基線
- **預期 Red**：重送後勝方改變
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-27 在線對手在 5 秒被暫停

- **類型**：TDD Slice
- **介面／seam**：B3、B2／POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/moves
- **意圖**：防止 HTTP 允許暫停中的落子
- **前置條件**：Fixture「已確認一手」。小華在 T+4 同步，小明保持 T0
- **輸入**：T+5 小華同步並送 operationId=op(42)、gameId=G、turnNumber=2、columnNumber=2
- **觀測通道**：同步、落子回應及首次唯讀 savedGame(R)、members(R)
- **預期輸出**：200 同步為 paused、小明 away。落子 409 GAME_PAUSED
- **必須不變**：已確認棋步及其順序維持動作前的基線，送棋前後的最後在線時間維持 T0 與 T+5
- **預期 Red**：同步為 playing 或拒絕後盤多一手
- **需求依據**：FR-009、FR-010、US2-2

#### BE-28 重啟後未到期的原身分恢復

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟後丟失已確認盤面
- **前置條件**：Fixture「已確認一手」。小華保持 T0，小明 T+28 同步
- **輸入**：同資料庫重啟 HTTP，T+29.999999 小華原憑證同步
- **觀測通道**：重啟前唯讀 savedGame(R)、members(R)，重啟後 HTTP
- **預期輸出**：200、id=R、youMemberId 為小華，status=playing、moveCount=1、欄 1 底列為小明、下一手小華、result=in_progress
- **必須不變**：原席、房碼、G 及落點均維持
- **預期 Red**：有效原憑證取得 403 或空盤
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-29 房碼不能接管離線席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止他人以房碼取得離線玩家席位
- **前置條件**：Fixture「已確認一手」。小明 T+4 同步，小華保持 T0
- **輸入**：T+5 小美送 operationId=op(43)、code=碼、nickname=小華 嘗試加入，再用同憑證無本文同步
- **觀測通道**：兩個 HTTP 回應與前後唯讀 members(R)
- **預期輸出**：加入 409 ROOM_UNAVAILABLE，sync 403 ROOM_FORBIDDEN
- **必須不變**：兩個原席及 lastSeenAt 維持
- **預期 Red**：小美得到小華的原席
- **需求依據**：FR-011、FR-016、US2-3

#### BE-30 過期落子拒絕且裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止 HTTP 命令回應及保存的期限結果不符
- **前置條件**：Fixture「已確認一手」。小明 T+28 同步，未報到者保持 T0
- **輸入**：T+30 小華 送 operationId=op(44)、gameId=G、turnNumber=2、columnNumber=2
- **觀測通道**：HTTP 回應，其後在任何同步前立刻唯讀 savedGame(R)、members(R)
- **預期輸出**：403 RECONNECT_EXPIRED。保存結果為 timeout，小明勝
- **必須不變**：已確認棋步及其順序維持動作前的基線。留下席位的最後在線時間維持
- **預期 Red**：回應符合但首讀仍是 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-31 在線落子遇對手到期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止 HTTP 命令回應及保存的期限結果不符
- **前置條件**：Fixture「已確認一手」。小華 T+28 同步，未報到者保持 T0
- **輸入**：T+30 小華 送 operationId=op(44)、gameId=G、turnNumber=2、columnNumber=2
- **觀測通道**：HTTP 回應，其後在任何同步前立刻唯讀 savedGame(R)、members(R)
- **預期輸出**：落子遭拒。保存結果為 timeout，小華勝
- **必須不變**：已確認棋步及其順序維持動作前的基線。留下席位的最後在線時間維持
- **預期 Red**：回應符合但首讀仍是 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-32 過期離房拒絕且裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止 HTTP 命令回應及保存的期限結果不符
- **前置條件**：Fixture「已確認一手」。小華 T+28 同步，未報到者保持 T0
- **輸入**：T+30 小明 送 operationId=op(45)
- **觀測通道**：HTTP 回應，其後在任何同步前立刻唯讀 savedGame(R)、members(R)
- **預期輸出**：403 RECONNECT_EXPIRED。保存結果為 timeout，小華勝
- **必須不變**：已確認棋步及其順序維持動作前的基線。留下席位的最後在線時間維持
- **預期 Red**：回應符合但首讀仍是 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-33 在線離房保留到期勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止 HTTP 命令回應及保存的期限結果不符
- **前置條件**：Fixture「已確認一手」。小華 T+28 同步，未報到者保持 T0
- **輸入**：T+30 小華 送 operationId=op(45)
- **觀測通道**：HTTP 回應，其後在任何同步前立刻唯讀 savedGame(R)、members(R)
- **預期輸出**：200。保存結果為 timeout，小華勝
- **必須不變**：已確認棋步及其順序維持動作前的基線。留下席位的最後在線時間維持
- **預期 Red**：回應符合但首讀仍是 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-34 兩席到期同步作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止 HTTP 命令回應及保存的期限結果不符
- **前置條件**：Fixture「已確認一手」。雙方維持 T0，未報到者保持 T0
- **輸入**：T+30 小明 送 無本文
- **觀測通道**：HTTP 回應，其後在任何同步前立刻唯讀 savedGame(R)、members(R)
- **預期輸出**：200，status=finished、canAct=false。保存結果為 void，無勝方
- **必須不變**：已確認棋步及其順序維持動作前的基線。留下席位的最後在線時間維持
- **預期 Red**：回應符合但首讀仍是 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-35 跨過期限不覆寫連四終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/moves
- **意圖**：防止重連覆寫原終局
- **前置條件**：Fixture「直連四終局」
- **輸入**：T+30 小華以原身分同步，首次唯讀後小明重送 operationId=op(27)、gameId=G、turnNumber=7、columnNumber=1
- **觀測通道**：同步與重送回應，以及各次之後的唯讀 savedGame(R)
- **預期輸出**：兩次均保存 connect_four、小明勝。第 7 手重送 200 且棋步收據一致
- **必須不變**：已確認棋步及其順序維持動作前的基線
- **預期 Red**：連四變成 timeout 或 void
- **需求依據**：FR-010、FR-015、FR-016

#### FE-07 原頁重連與逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／隔離、重整與棋盤
- **意圖**：防止斷線後兩頁無法續局或看到同一裁定
- **前置條件**：Fixture「雙頁一手」。每個分支使用新房，環境段「時間」
- **輸入**：
  1. 自 T0 隔離小華，小明持續同步並於 T+5 取得快照。
  2. 第一房由小明 T+28 同步，小華在 T+29 解除隔離並重整原頁。
  3. 第二房重做步驟 1，由小明保持前景同步，於 T+28、T+30 取得快照，再由小華解除隔離重整原頁。
- **觀測通道**：兩頁盤面、手數、回合、座位、鎖盤和結果文字
- **預期輸出**：
  1. 小明看到「等待重連」，盤面保留 1 手，各欄停用。
  2. 小華恢復原房原座位與欄 1 底列的一手，兩頁保留 1 手，輪到小華。
  3. 兩頁看到「小明獲勝。對手重連已逾時」，各欄停用。小華返回後結果一致。
- **必須不變**：各房步驟 1 的盤面與手數維持
- **預期 Red**：重整後盤面清空或逾期後仍可落子
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 留下的玩家看到認輸結果

- **類型**：TDD Slice
- **介面／seam**：F3／離房確認
- **意圖**：防止對手認輸後畫面沒有顯示勝方
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小明按「離開房間」，看到「離開將判為認輸」後確認
- **觀測通道**：小華頁面結果及欄控制
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，各欄停用
- **必須不變**：仍為 1 手且原棋在欄 1 底列
- **預期 Red**：小華仍能點欄落子
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-09 驗證

#### BE-36 合法發訊成功保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止送出成功但沒有保存訊息
- **前置條件**：Fixture「已確認一手」
- **輸入**：小明送 operationId=op(51)、messageText=你好
- **觀測通道**：POST、兩席 GET 與唯讀 savedGame(R)
- **預期輸出**：200，唯一訊息與原收據相同，sequenceNumber=1、nickname=小明、發訊者為小明、messageText=你好
- **必須不變**：已確認棋步及其順序維持動作前的基線，回合仍為小華，結果未變
- **預期 Red**：200 但小華 GET 空清單
- **需求依據**：FR-012、FR-015、US3-1

#### BE-37 同一訊息操作重送一次生效

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止兩個並行同識別請求保存兩則
- **前置條件**：Fixture「一則已保存訊息」
- **輸入**：小華並行送兩份 operationId=op(52)、messageText=換你了，再重送原請求
- **觀測通道**：各 POST 及原席 GET
- **預期輸出**：三份 200 收據相同、sequenceNumber=2。GET 恰為 [小明 你好, 小華 換你了]
- **必須不變**：序號 1 及其文字保持
- **預期 Red**：清單中出現兩筆「換你了」
- **需求依據**：FR-012、FR-016

#### BE-38 並行不同訊息各自按序保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止不同訊息佔用同一序號
- **前置條件**：Fixture「一則已保存訊息」
- **輸入**：小明送 operationId=op(53)、messageText=左，與小華送 operationId=op(54)、messageText=右 重疊
- **觀測通道**：兩份 POST 收據及兩席 GET
- **預期輸出**：兩次 200，序號集合恰為 {2,3}。兩份 GET 均依序號排列且與收據一一對應
- **必須不變**：第一筆序號、發訊者與文字保持
- **預期 Red**：兩次序號都為 2 或 GET 遺漏其中一筆
- **需求依據**：FR-012、FR-016

#### BE-39 房外讀訊息被拒

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房外憑證讀私有房內訊息
- **前置條件**：Fixture「一則已保存訊息」
- **輸入**：小美帶本人 Bearer 送 無本文 GET
- **觀測通道**：小美回應，隨後小明 GET
- **預期輸出**：403 ROOM_FORBIDDEN，回應無房內訊息或「你好」
- **必須不變**：小明 GET 恰有原序號 1 的「你好」
- **預期 Red**：小美得到 200 或原訊息出現在房外回應
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-40 房外寫訊息被拒

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止房外憑證寫私有房內訊息
- **前置條件**：Fixture「一則已保存訊息」
- **輸入**：小美帶本人 Bearer 送 operationId=op(55)、messageText=房外
- **觀測通道**：小美回應，隨後小明 GET
- **預期輸出**：403 ROOM_FORBIDDEN，回應無房內訊息或「你好」
- **必須不變**：小明 GET 恰有原序號 1 的「你好」
- **預期 Red**：小美得到 200 或原訊息出現在房外回應
- **需求依據**：FR-013、FR-016、US3-2

#### BE-41 純空白的訊息邊界

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止純空白字數邊界錯判
- **前置條件**：Fixture「一則已保存訊息」
- **輸入**：小明送 operationId=op(56)、messageText=兩個 ASCII 空格
- **觀測通道**：HTTP 回應及小明 GET
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：序號 1、文字、發訊者保持，清單仍只有 1 筆
- **預期 Red**：200 且清單增加空白訊息
- **需求依據**：FR-013、US3-2

#### BE-42 101 碼位的訊息邊界

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止101 碼位字數邊界錯判
- **前置條件**：Fixture「一則已保存訊息」
- **輸入**：小明送 operationId=op(56)、messageText=101 個「好」
- **觀測通道**：HTTP 回應及小明 GET
- **預期輸出**：400 MESSAGE_TOO_LONG
- **必須不變**：序號 1、文字、發訊者保持，清單仍只有 1 筆
- **預期 Red**：200 且清單增加過長訊息
- **需求依據**：FR-013、US3-2

#### BE-43 100 碼位的訊息邊界

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止100 碼位字數邊界錯判
- **前置條件**：Fixture「一則已保存訊息」
- **輸入**：小明送 operationId=op(56)、messageText=99 個「好」接一個「😀」
- **觀測通道**：HTTP 回應及小明 GET
- **預期輸出**：200，GET 序號 2 原字串逐碼位相等
- **必須不變**：序號 1、文字、發訊者保持
- **預期 Red**：400 MESSAGE_TOO_LONG
- **需求依據**：FR-013、US3-2

#### BE-44 重啟仍保留已確認訊息

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D4／GET /api/online/rooms/{roomId}/messages、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止訊息重啟後消失
- **前置條件**：Fixture「一則已保存訊息」
- **輸入**：小華送 operationId=op(52)、messageText=換你了 並確認成功。保留同庫重啟 HTTP，T+4 小華同步原席，再 GET
- **觀測通道**：兩次 GET 與重啟後同步快照
- **預期輸出**：兩筆依序為小明「你好」、小華「換你了」，原房原席與欄 1 底列仍為已確認一手
- **必須不變**：確認過的訊息順序與棋步保持
- **預期 Red**：重啟後訊息為空或反序
- **需求依據**：FR-011、FR-015、SC-004、US3-1

#### BE-45 讀訊息不確認在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3／GET /api/online/rooms/{roomId}/messages、members
- **意圖**：防止唯讀聊天動作延長時限
- **前置條件**：Fixture「一則已保存訊息」
- **輸入**：T+4 小華 GET
- **觀測通道**：HTTP 回應後立即唯讀 members(R)、savedGame(R)
- **預期輸出**：200 並讀到序號 1「你好」
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：小華 lastSeenAt=T+4
- **需求依據**：FR-010、FR-012

#### BE-46 暫離但未到期可發訊且不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST /api/online/rooms/{roomId}/messages、members
- **意圖**：防止聊天把暫離玩家更新成在線
- **前置條件**：Fixture「已確認一手」。小華 T+4 同步，小明保持 T0
- **輸入**：T+5 小明送 operationId=op(57)、messageText=我稍後回來
- **觀測通道**：POST、兩席 GET 與首次唯讀 members(R)、savedGame(R)
- **預期輸出**：200 且訊息保存，合格原席仍為暫離
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：保存訊息同時把小明 lastSeenAt 延到 T+5
- **需求依據**：FR-010、FR-012

#### BE-47 過期發訊且對手在線

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止發訊掩蓋獨立的期限效果
- **前置條件**：Fixture「一則已保存訊息」。小華 T+28 同步，未報到者維持 T0
- **輸入**：T+30 小明送 operationId=op(58)、messageText=仍在這裡
- **觀測通道**：HTTP 後立即唯讀 savedGame(R)、members(R)，之後小華 GET 觀察訊息。
- **預期輸出**：403 RECONNECT_EXPIRED。保存結果 timeout、小華勝。原清單 1 筆
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：拒絕符合預期，但首讀 result 仍為 in_progress
- **需求依據**：FR-010、FR-012、FR-015

#### BE-48 在線發訊且對手到期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止發訊掩蓋獨立的期限效果
- **前置條件**：Fixture「一則已保存訊息」。小華 T+28 同步，未報到者維持 T0
- **輸入**：T+30 小華送 operationId=op(58)、messageText=仍在這裡
- **觀測通道**：HTTP 後立即唯讀 savedGame(R)、members(R)，之後小華 GET 觀察訊息。
- **預期輸出**：200。保存結果 timeout、小華勝。序號 2 為小華「仍在這裡」
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：訊息已保存，但首讀 result 仍為 in_progress
- **需求依據**：FR-010、FR-012、FR-015

#### BE-49 過期發訊且對手暫離

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止發訊掩蓋獨立的期限效果
- **前置條件**：Fixture「一則已保存訊息」。小華 T+20 同步，未報到者維持 T0
- **輸入**：T+30 小明送 operationId=op(58)、messageText=仍在這裡
- **觀測通道**：HTTP 後立即唯讀 savedGame(R)、members(R)，其後小明以原席同步觀察等待狀態與原訊息。
- **預期輸出**：403 RECONNECT_EXPIRED。保存結果 in_progress、無勝方，等待小華。原清單 1 筆
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：回應拒絕，但小明 lastSeenAt=T+30，或等待狀態變成 finished
- **需求依據**：FR-010、FR-012、FR-015

#### BE-50 兩席均過期後發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止發訊掩蓋獨立的期限效果
- **前置條件**：Fixture「一則已保存訊息」。雙方保持 T0，未報到者維持 T0
- **輸入**：T+30 小明送 operationId=op(58)、messageText=仍在這裡
- **觀測通道**：HTTP 後立即唯讀 savedGame(R)、members(R)，其後以原席同步快照讀訊息。
- **預期輸出**：403 RECONNECT_EXPIRED。保存結果 void、無勝方。原清單 1 筆
- **必須不變**：已確認棋步及其順序維持動作前的基線，雙方最後在線時間維持
- **預期 Red**：回應拒絕，但首讀 result 仍為 in_progress
- **需求依據**：FR-010、FR-012、FR-015

#### FE-09 雙頁聊天、原頁重整及房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B4／聊天與重整
- **意圖**：防止重整或房外身分破壞訊息順序與隔離
- **前置條件**：Fixture「雙頁一手」，另開小美房外訪客頁面
- **輸入**：
  1. 小明輸入「你好」傳送，兩頁看見後由小華輸入「換你了」傳送。
  2. T+4 前重整小華原頁。
  3. 小美用房外頁及獨立憑證向該房查詢訊息，未加入房間。
- **觀測通道**：兩個房內頁及房外頁的訊息和座位，房外 HTTP 回應
- **預期輸出**：
  1. 兩頁依序顯示小明「你好」、小華「換你了」。
  2. 恢復同房原位，兩則文字、發訊者及順序保持。
  3. 小美獲 403 ROOM_FORBIDDEN、看到 0 則，房內仍看到原兩筆。
- **必須不變**：盤面欄 1 底列、手數 1 與輪到小華維持
- **預期 Red**：重整後反序或房外頁得到「你好」
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-10 標記文字原樣呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天顯示
- **意圖**：防止把聊天標記解析成 HTML
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小明在聊天輸入 <b>將軍</b> 並傳送
- **觀測通道**：小華的聊天可見文字及該訊息的呈現
- **預期輸出**：顯示完整字串 <b>將軍</b>。訊息內無由文字生成的 b 元素
- **必須不變**：原盤及回合維持
- **預期 Red**：只出現「將軍」而標記被解析
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁面，對手在確認後 2 秒內看到棋步及新回合 | 前端 TDD Slice | FE-05 | 單次量測可判定固定門檻，規格未另要求統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、BE-05、FE-01 |
| FR-002 | US1 | BE-04、BE-08、FE-06 |
| FR-003 | US1 | BE-06、BE-09、FE-01 |
| FR-004 | US1 | BE-11、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-02、BE-11、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01、DB-04 |
| FR-006 | US1 | BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、FE-01 |
| FR-007 | US1 | BE-07、BE-08、FE-06 |
| FR-008 | US2 | DB-20、BE-26、FE-08 |
| FR-009 | US2 | DB-04、DB-05、DB-06、BE-27、FE-07 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、BE-27、BE-28、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、FE-07、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50、DB-21 |
| FR-011 | US2、US3 | BE-28、BE-29、FE-07、BE-44 |
| FR-012 | US3 | BE-36、BE-37、BE-38、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50、FE-09 |
| FR-013 | US3 | BE-39、BE-40、BE-41、BE-42、BE-43、FE-09 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-05、BE-11、DB-03、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-26、BE-28、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、FE-07、BE-36、BE-44、BE-47、BE-48、BE-49、BE-50、FE-09、DB-21 |
| FR-016 | US1、US2、US3 | BE-03、BE-04、BE-09、BE-10、BE-23、BE-24、BE-25、BE-26、BE-29、BE-35、BE-37、BE-38、BE-39、BE-40 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | BE-24 |
| SC-004 | US3 | BE-44、FE-09 |
| SC-005 | US3 | BE-39、FE-09 |
| US1-1 | US1 | BE-02、FE-01 |
| US1-2 | US1 | BE-04、BE-08、FE-06 |
| US1-3 | US1 | BE-06、BE-09、FE-01 |
| US1-4 | US1 | FE-01、FE-02 |
| US1-5 | US1 | BE-18、BE-19、BE-20、BE-21、BE-22 |
| US1-6 | US1 | BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、FE-01 |
| US1-7 | US1 | BE-07、BE-08 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | BE-26、FE-08 |
| US2-2 | US2 | DB-05、BE-27、FE-07 |
| US2-3 | US2 | BE-28、BE-29、FE-07 |
| US2-4 | US2 | DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-30、BE-31、BE-32、BE-33、BE-34、FE-07、DB-21 |
| US3-1 | US3 | BE-36、BE-44、FE-09 |
| US3-2 | US3 | BE-39、BE-40、BE-41、BE-42、BE-43、FE-09 |
| US3-3 | US3 | FE-10 |

- FR-002 的競爭與 FR-016 的收據、交易、SC-003 的同時重送由後端直接比對，頁面忙碌時限制重複操作，無法可靠製造相同入站時序。
- NFR-001、SC-001、SC-002、FR-017 與 FR-018 由前端驗證，雙頁終局與計時、既有模式入口及實際樣式均需要瀏覽器。FR-014 用瀏覽器檢查解讀結果。
- FR-015 的跨故事驗收由獨立 Store 首讀、同庫服務重啟及 US3 原頁重整合併檢驗。FR-016 的准入、準備、落子、離開及發訊有重送或競爭驗證，終局另比對後到操作。

## 風險與未涵蓋

- **到期首讀**：DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19 各保留角色、授權、輪次與時間，直接跑公開 Store。若命令只回拒絕，首次 savedGame 仍可見 in_progress。若結果本來應等待，members 的原時限與席位可識別誤續期、釋位。定時評估、其他席位 sync 或事後讀取型 sync 可能補寫同一裁定，均排除至首讀完成。OnlineRoom.evaluate、checkIn、resign、finish 只給領域結果，不能代替保存。
- **返回及定時評估**：DB-07～DB-11、DB-21 分別涵蓋各寫入者與門檻。定時評估不能替玩家續期。同步可以補做定時評估，故排程取證時禁止其他請求。資料層測試不驗證應用排程接線與 HTTP 授權和傳輸，後者保留在 HTTP 和雙頁旅程。
- **HTTP 歸因**：BE-30、BE-31、BE-32、BE-33、BE-34、BE-47、BE-48、BE-49、BE-50 驗傳輸、授權及可見結果。research.md §3–4 證明有業務時鐘入口，沒有確認 HTTP context 可隔離排程或記錄獨立寫入者。排程在首讀前補寫時可掩蓋命令漏存，單純凍結時間不能排除。聊天室沒有已知的等價公開 Store 命令，缺少隔離前提時不能證明發訊完成裁定，只驗期限結果、落子、訊息、lastSeenAt。GET messages 只觀測訊息，無法證明裁定歸因。
- **競爭與錯誤格式**：並行案例比對真正可見的席位、收據、棋步及訊息。現有輸入沒有確定性的交易中斷點，未強制涵蓋所有跨房收據競爭和回滾。多個拒絕條件同時適用時，沒有通用的錯誤碼優先序。固定該前提的可判定拒絕及保存結果。UI 文案依 ui/plan.md。
- **模式及效能**：可驗既有模式進入與基本玩法，研究只給宣告，無法逐步驗證既有電腦選棋策略。NFR-001 只在本機無額外延遲下量測。抽籤兩分支不代表分布抽樣。
