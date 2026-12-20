# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/` 下的 `spec.md`、`plan.md` 介面盤點、`techstack.md`、`research.md` §§1–4、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。無獨立通知端點。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰與單方重開、跨裝置接管、歷史對局清單。依 spec 的 Out of Scope，均在首版範圍外。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建房、準備、行棋與穩定時間下的同步最先可用。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 重用已開局及一手盤面，再驗時間與持久化。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 重用入房、在局、終局與重啟／逾時環境，檢查訊息對棋局及期限的影響。 |

- US2 使用 US1 的房間與棋步，US3 再使用 US2 的續局與重啟條件。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §§3–5，O1、O3、O5 | US1 | 前端測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §§2–5，O2、棋盤狀態 | US1、US2 | 前端測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §§3–5，O3、恢復及裁定狀態 | US1、US2 | 前端測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §§3–5，O4、聊天與驗證 | US3 | 前端測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml 的 createRoom、joinRoom、markReady | US1、US2、US3 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml 的 playMove、GameSnapshot | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml 的 syncRoom、leaveRoom、重連說明 | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml 的 sendMessage、listMessages、Message | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml 的 d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml 的 d2_game | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml 的 d3_presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml 的 d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1～B4、D1～D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL；公開資料存取、規則與 HTTP | `mvn -f connect-four/backend/pom.xml verify` |
| 前端測試 | F1～F4 | Playwright Chromium、真 HTTP 與 MySQL 的雙頁與模式畫面 | `npm --prefix connect-four/frontend run test:e2e` |

HTTP、資料與畫面斷言依上表部位，僅使用 techstack.md、research.md 及 plan.md 列出的測試工具。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

所有入口須於各列首次案例開發後才可執行。HTTP 路徑依合約，參考 Java 簽名與隔離依 research.md §§2–4。表內唯讀存取使用本地摘錄的公開方法。

| seam | 介面／最早可用 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`members`、`addMember`、`createGame`、`addMove`、`moves`、`savedGame` | D1、D2、D3／DB-01～DB-03 | 席位、最後在線、手數及棋步未持久化，隔離觀測可辨認被遮蔽的寫入 | HTTP 授權、業務進入條件及畫面 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1／BE-01～BE-09 | 房碼、空位、開局與重試錯誤 | 瀏覽器畫面、亂數統計分布 |
| `POST /api/online/rooms/{roomId}/moves` | B2／BE-12 | 真授權、重力、回合、終局及請求錯誤 | DOM、排程與命令誰先提交 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave`、公開 `OnlineRoomStore.assessRooms(Clock)` | B3、D2、D3／BE-10～BE-11、BE-26、DB-04 | 準備重設、關房、暫離、續期、認輸、逾期與持久裁定 | Store 層無法驗 HTTP 接線；同步可能先寫入狀態 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4／BE-41 | 房內授權、持久訊息順序、只寫一次 | 傳輸文字是否在前端轉成標記 |
| `OnlineRoomStore.play`、`leave`、`sync` 直接交易，隨後 `savedGame`、`members` | D1、D2、D3／DB-05～DB-10 | 區分命令自己保存的裁定、是否錯加棋步、是否錯把命令視為重連 | Bearer 解析、HTTP 與真排程接線、畫面 |
| 模式選單→房間→棋盤、確認後的回合與結果、延遲快照 | F1、F2／FE-01 | 真雙頁同步、用戶可操作狀態、舊盤回退、模式入口 | 一般併發交易內部次序、跨網路延遲 |
| 離開確認、暫離與原分頁重整 | F3／FE-07 | 玩家看到的暫停、續局及裁定 | 精確期限的寫入來源 |
| 房間的聊天輸入、發送與文字清單 | F4／FE-09 | 真雙頁訊息，頁面將原字串解為標記的問題 | 資料庫收據與排程接線 |

## 測試資料與環境

### 環境

- **資料庫**：Testcontainers MySQL 8.4 與 Flyway，資料庫 `connect_four_test`。每案例及參數列用全新隔離資料，重啟案例保留同一個庫。
- **時間**：起點 T0 = 2026-12-13T00:00:00Z。除指定時間刺激及 NFR 外，固定 Clock 在 T0。毫秒差以 UTC 計算。直接 Store 使用已遷移的隔離資料庫連線，不啟動 HTTP online context；排程來自該 context（research.md §§3–4、`reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java`）。
- **先手**：一般等候房小明為紅、小華為黃，固定小明先手。先手來源分支案例兩次獨立準備，分別指定小明與小華。房碼與 HTTP 生成識別由實際回應取得。
- **雙頁**：Chromium，兩個獨立前景瀏覽器情境與可另開的訪客情境，測試連接埠 5194／8194。通常使用真 HTTP；指定晚到測試只延遲指定公開 HTTP 回應。競合步驟依回應確認及公開觀測安排，不等固定毫秒。
- **操作資料**：每個人以不同分頁預先生成的 Bearer 憑證。本文的〈房碼〉、〈開局 gameId〉、玩家成員 ID 分別替換為當次相應回應值。觀測前唯讀比較不呼叫同步。唯讀所用的 Store 成員與棋步屬測試連線，可跨交易讀已提交資料。
- **直接存取資料值**：R、A、B、G 各為測試呼叫者提供的 UUID，依序為 `10000000-0000-4000-8000-000000000001` 到 `10000000-0000-4000-8000-000000000004`。紅、黃兩席用不同測試憑證雜湊 A-H、B-H（32 bytes，分別全為 01、02 的十六進位值）。後續直接命令使用同一原席雜湊；請求摘要取該固定操作的標準化輸入。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 房主 | R 的 A／小明 | `createRoom(R,"K7M4PX",A,"小明",A-H,T0)` | US1 DB-01 之後 |
| Store 兩席 | R，紅小明與黃小華 | Store 房主後 `addMember(R,B,"小華",YELLOW,B-H,T0)` | US1 DB-02 之後 |
| Store 一手 | R 的 G，紅小明先行欄 1 | Store 兩席後 `createGame(R,G,A,T0)`、`addMove(G,1,1)` | US1 DB-03 之後 |
| 一席房 | 小明在等候房 | 小明建房，使用下文 BE-01 的暱稱及 body | US1 BE-01 之後 |
| 等候雙席 | 小明、小華皆未準備 | 一席房的小華加入，使用 BE-03 的 body | US1 BE-03 之後 |
| 一席準備 | 等候雙席且小明已準備 | 小明送出 BE-07 的準備 body | US1 BE-07 之後 |
| 空棋局 | 小明先行、0 手 | 一席準備，小華送出 BE-08 的準備 body | US1 BE-08 之後 |
| 一手棋局 | 小明第 1 手欄 1，輪到小華 | 空棋局依 BE-12 落第 1 手 | US1 BE-12 之後 |
| 七手終局 | 紅勝，1、2 欄交替 | 空棋局，按 1,2,1,2,1,2,1 順序交替呼叫落子，各次使用新操作 ID | US1 BE-15 之後 |
| 雙頁在局 | 獨立小明、小華頁，紅先下一手 | 在兩頁走 FE-01 的建房、加入、準備與第一手 | US1 FE-01 之後 |
| 錯開在線 | 一手棋局，小明最後在線 T0；小華 T0+4s | 一手棋局後，小華以原憑證在 T0+4s POST sync（無 body），此後無背景請求 | US2 BE-26 之後 |
| 對手仍在線 | 一手棋局，小明最後在線 T0；小華 T0+29s | 錯開在線後，小華在 T0+8s、12s、16s、20s、24s、28s、29s 同步，每次只送一次 | US2 BE-26 之後 |
| 無排程・紅到期黃在線 | 一手棋局，紅 T0，黃 T0+29s，下一手黃 | 透過 US1 的一手棋局與 B3 同步使黃於 T0+4s、8s、12s、16s、20s、24s、28s、29s 報到；停掉 HTTP context，保留同庫。用唯讀 members 確認時間、savedGame 確認仍 in_progress，再推 Clock 到 T0+30s | US1 FE-01 驗證在局同步後，US2 DB-06 起可用 |
| 無排程・黃到期紅在線 | 一手棋局，黃 T0，紅 T0+29s，下一手黃 | 前列建立方式，改由紅報到；以唯讀 members 確認黃未續期、savedGame 確認仍 in_progress。停掉 HTTP 後才跨到 T0+30s | US1 FE-01 之後；DB-05 由環境逐步建構 |
| 房內首則 | 一手棋局已有「你好」一則 | 一手棋局以小明的原憑證送出 BE-41 的 body | US3 BE-41 之後 |

棋形資料（每列獨立，欄由左至右 1～7，列從底向上 1～6）。每一步由該手玩家送出 `gameId`、從 1 起的 `turnNumber`、表列 `columnNumber` 與新 `operationId`。

| 樣本 | 欄序列 | 最後一手 |
| --- | --- | --- |
| 直 | 1,2,1,2,1,2,1 | 第 7 手紅，欄 1 列 4 |
| 橫 | 1,1,2,2,3,3,4 | 第 7 手紅，欄 4 列 1 |
| 右上斜 | 1,2,2,3,5,3,3,4,5,4,6,4,4 | 第 13 手紅，欄 4 列 4 |
| 左上斜 | 7,6,6,5,3,5,5,4,3,4,2,4,4 | 第 13 手紅，欄 4 列 4 |
| 滿盤和局 | 1,3,2,3,6,5,6,5,1,5,7,2,6,1,3,1,1,4,4,6,3,4,6,4,1,6,3,4,5,3,7,5,2,5,7,7,7,7,4,2,2,2 | 第 42 手黃，欄 2 列 6 |
| 滿盤連四 | 7,1,1,1,6,4,2,5,5,1,7,6,2,1,3,4,1,2,6,4,5,6,3,5,4,5,5,7,3,6,4,3,7,7,3,3,7,2,2,2,6,4 | 第 42 手黃，欄 4 列 6 |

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

- 等於、維持、相同指指定欄位逐值相等；棋板比較 6×7 所有格，棋步和訊息依順序逐值比對。可用欄指可操作的欄按鈕。
- 恰好只允許所列項目；席位集合不計順序，棋步或訊息序列計順序。非空指有回值且非空字串或非空集合，依欄位型別。
- 「顯示」以可見文字或指定棋子和狀態比對。明訂文案直接比對，描述性錯誤只查指定理由。無權的回應只含合約 Error 欄，不含房間、棋局或訊息資料。
- 「2 秒內」以同一單調時基算兩個公開事件差，須 ≤2,000ms。觀測期間有舊狀態時以首次同時符合棋步及新回合的畫面為準。

### US1 與朋友從建房玩到終局

- **Independent Test**：FE-01

#### DB-01 存回房主與初始在線

- **類型**：TDD Slice
- **介面／seam**：D1、D3／`OnlineRoomStore.createRoom`、`members`
- **意圖**：防止首次提交遺失房主席位
- **前置條件**：環境段「資料庫」與「時間」
- **輸入**：`createRoom(R,"K7M4PX",A,"小明",A-H,T0)`
- **觀測通道**：新連線 `members(R)`
- **預期輸出**：回傳恰好 A、小明、RED、ready=false、lastSeenAt=T0。
- **必須不變**：無。輸入前沒有此資源可比對。
- **預期 Red**：成員清單空。
- **需求依據**：FR-001、FR-015

#### DB-02 保存第二席

- **類型**：TDD Slice
- **介面／seam**：D1／`addMember`、`members`
- **意圖**：防止有效空位未提交
- **前置條件**：Fixture「Store 房主」
- **輸入**：`addMember(R,B,"小華",YELLOW,B-H,T0)`
- **觀測通道**：新增回傳、`members(R)`
- **預期輸出**：回傳 true，成員恰好紅 A 小明、黃 B 小華。
- **必須不變**：A 的識別、名稱、席位、準備和在線時間等於輸入前。
- **預期 Red**：回傳 true，唯讀只見紅 A。
- **需求依據**：FR-002、FR-015

#### DB-03 棋步可在新連線讀回

- **類型**：TDD Slice
- **介面／seam**：D2／`createGame`、`addMove`、`moves`、`savedGame`
- **意圖**：防止已提交棋步在讀回時消失
- **前置條件**：Fixture「Store 兩席」
- **輸入**：`createGame(R,G,A,T0)` 後 `addMove(G,1,1)`
- **觀測通道**：新增回傳、獨立連線 `moves(G)` 與 `savedGame(R)`
- **預期輸出**：回傳 true，G 先手 A、棋步恰好手 1 欄 1、結果 in_progress。
- **必須不變**：無。G 與首手都在本案才新增。
- **預期 Red**：寫回 true，唯讀棋步是空陣列。
- **需求依據**：FR-015

#### BE-01 建立房間

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房成功卻缺房碼
- **前置條件**：環境段「資料庫」與「時間」
- **輸入**：小明 `{"operationId":"00000000-0000-4000-8000-000000000001","nickname":"小明"}`
- **觀測通道**：HTTP 回應、members
- **預期輸出**：201、非空 room.id/code、room.status=waiting，youMemberId 對應唯一有效的小明席位。
- **必須不變**：無。輸入前沒有此資源可比對。
- **預期 Red**：201，但 code 空白。
- **需求依據**：FR-001、US1-1

#### BE-02 重播成功建房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止同請求重送時建立第二間房
- **前置條件**：Fixture「一席房」
- **輸入**：保存首個 HTTP 回應作比較證據，但模擬呼叫端未收到，原憑證再傳 `{"operationId":"00000000-0000-4000-8000-000000000001","nickname":"小明"}`
- **觀測通道**：兩次回應與 room.id、receipt
- **預期輸出**：皆 201，room.id/code、memberId 及原收據完全相同。
- **必須不變**：原房主席位等於首次確認。
- **預期 Red**：第二次 201 回另一 room.id。
- **需求依據**：FR-016

#### BE-03 房碼加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止合法訪客未取得另一席
- **前置條件**：Fixture「一席房」
- **輸入**：小華 `{"operationId":"00000000-0000-4000-8000-000000000003","code":"〈房碼〉","nickname":"小華"}`
- **觀測通道**：HTTP 回應、members
- **預期輸出**：201；同一 room.id/code，youMemberId 為小華。members 恰好紅小明、黃小華。
- **必須不變**：小明的成員 ID 和席位不變。
- **預期 Red**：201 回到房主 ID。
- **需求依據**：FR-001、FR-002、US1-1

#### BE-04 房滿與末席競爭

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止房間分配第三個有效座位
- **前置條件**：Fixture「一席房」。使用小華、小美各自獨立憑證。
- **輸入**：同時送 `{"operationId":"00000000-0000-4000-8000-000000000003","code":"〈房碼〉","nickname":"小華"}` 與 `{"operationId":"00000000-0000-4000-8000-000000000004","code":"〈房碼〉","nickname":"小美"}`；各組獨立測試重疊與其中一個成功後再試。
- **觀測通道**：兩回應及第一次唯讀 members
- **預期輸出**：恰好一個 201，另一個 409 ROOM_FULL；恰好兩個有效座位。
- **必須不變**：小明原席位維持。
- **預期 Red**：兩個 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-05 未知房碼拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止不存在房間仍准入
- **前置條件**：環境段「資料庫」與「時間」
- **輸入**：小美 `{"operationId":"00000000-0000-4000-8000-000000000005","code":"NOEXIST","nickname":"小美"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND。
- **必須不變**：無。輸入前沒有此資源可比對。
- **預期 Red**：201 回傳未知房碼的房間。
- **需求依據**：FR-002、US1-2

#### BE-06 同一加入只分一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止重送加入另建成員
- **前置條件**：Fixture「一席房」
- **輸入**：小華重疊送兩份 `{"operationId":"00000000-0000-4000-8000-000000000003","code":"〈房碼〉","nickname":"小華"}`；另以同 ID 改暱稱「小美」送出。
- **觀測通道**：兩次成功回應、衝突回應及 members
- **預期輸出**：兩份 201 同收據及席位，一份 409 OPERATION_CONFLICT；恰好兩席。
- **必須不變**：原房主 ID 和席位不變。
- **預期 Red**：同操作第二份得到不同 memberId，或改內容成功。
- **需求依據**：FR-016

#### BE-07 單席準備

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止只有一人準備便開局
- **前置條件**：Fixture「等候雙席」
- **輸入**：小明 `{"operationId":"00000000-0000-4000-8000-000000000007"}`
- **觀測通道**：回應及 members
- **預期輸出**：200，小明 ready=true，小華 ready=false，room.status=waiting，game=null。
- **必須不變**：小華的席位與 ready=false 不變。
- **預期 Red**：200、playing 且有 game。
- **需求依據**：FR-003、US1-3

#### BE-08 雙席準備開局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止雙方準備未依抽籤開出一盤空棋
- **前置條件**：Fixture「一席準備」
- **輸入**：小華 `{"operationId":"00000000-0000-4000-8000-000000000008"}`；兩組各固定先手為小明、小華。
- **觀測通道**：回應及 savedGame
- **預期輸出**：200，雙席 ready，playing，棋盤 42 格皆 null、moveCount=0、turnNumber=1；firstMemberId 及 currentMemberId 等於預先固定的當組先手。
- **必須不變**：原房與兩席 ID 不變。
- **預期 Red**：兩組先手都為房主。
- **需求依據**：FR-003、US1-3

#### BE-09 重疊準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止再準備換掉已確認的棋局
- **前置條件**：Fixture「等候雙席」
- **輸入**：兩席重疊送 `{"operationId":"00000000-0000-4000-8000-000000000007"}`、`{"operationId":"00000000-0000-4000-8000-000000000008"}`，其中小華再同 ID 重送並以 `{"operationId":"00000000-0000-4000-8000-000000000009"}` 再準備。
- **觀測通道**：各回應、savedGame
- **預期輸出**：第一次開局後可見的所有 game.id 都等於同一 id；重送原收據相同；資料保存一局且先手一致。
- **必須不變**：原雙席 ID 不變。
- **預期 Red**：重複準備後回不同棋局 ID。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-10 等候離開清準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止等候房補位時繼承前一輪準備
- **前置條件**：Fixture「一席準備」
- **輸入**：未準備的小華以 `{"operationId":"00000000-0000-4000-8000-000000000010"}` 退出；先讀席位，再由小美以 `{"operationId":"00000000-0000-4000-8000-000000000011","code":"〈房碼〉","nickname":"小美"}` 補位。
- **觀測通道**：離開回應、補位前 members、補位回應
- **預期輸出**：離開 200，補位前恰好小明且 ready=false；補位 201，兩席都未準備且 game=null。
- **必須不變**：房碼與小明原席維持。
- **預期 Red**：補位前小明 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-11 末席離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止已關房碼仍能准入
- **前置條件**：Fixture「一席房」
- **輸入**：小明 `{"operationId":"00000000-0000-4000-8000-000000000011"}` 離開；同憑證同 ID 重送；小美 `{"operationId":"00000000-0000-4000-8000-000000000022","code":"〈房碼〉","nickname":"小美"}` 加入。
- **觀測通道**：兩次離房 HTTP 及加入回應、members
- **預期輸出**：兩次皆 200，同原收據且重送 room=null；成員空，加入 404 ROOM_NOT_FOUND。
- **必須不變**：無。輸入刻意釋出原席位。
- **預期 Red**：已關房仍回 201。
- **需求依據**：FR-002、FR-007、FR-016、US1-7

#### BE-12 合法落子依重力換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法落子沒有形成下一手
- **前置條件**：Fixture「空棋局」
- **輸入**：由小明送 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"〈開局 gameId〉","turnNumber":1,"columnNumber":1}`；另列用欄 7。
- **觀測通道**：HTTP 回應的 room/receipt 與 savedGame
- **預期輸出**：200，紅棋在指定欄底列；moveCount=1、turnNumber=2、currentMemberId=小華，收據 move 為手 1，保存一手。
- **必須不變**：其他 41 格均維持 null，棋局 ID 與 in_progress 不變。
- **預期 Red**：200，但 turnNumber 仍為 1。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-13 並行重送一手只換手一次

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一操作確認兩顆棋
- **前置條件**：Fixture「空棋局」
- **輸入**：小明重疊傳兩份 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"〈開局 gameId〉","turnNumber":1,"columnNumber":1}`；首回應視為遺失再重播同一份。
- **觀測通道**：三次回應與首次唯讀 savedGame
- **預期輸出**：皆 200，原 receipt 相同；每份當前快照 moveCount=1、currentMemberId=小華；恰好手 1 欄 1。
- **必須不變**：其他 41 格維持空。
- **預期 Red**：一份回錯誤或棋步增至 2 手。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-14 雙操作競爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不同 ID 的相同回合被確認兩次
- **前置條件**：Fixture「空棋局」
- **輸入**：小明同時送 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"〈開局 gameId〉","turnNumber":1,"columnNumber":1}` 與 `{"operationId":"00000000-0000-4000-8000-000000000092","gameId":"〈開局 gameId〉","turnNumber":1,"columnNumber":2}`
- **觀測通道**：HTTP 回應與 savedGame
- **預期輸出**：恰好一份成功；另一份 409，依合約拒絕錯手數或錯回合。唯讀恰好保留成功收據的棋步。
- **必須不變**：其餘 41 格仍空，結果仍 in_progress。
- **預期 Red**：兩份都成功。
- **需求依據**：FR-005、FR-016

#### BE-15 連四方向

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法橫直斜連線未判勝
- **前置條件**：Fixture「空棋局」
- **輸入**：依棋形樣本「直」「橫」「右上斜」「左上斜」各自送完，對每手等待成功後才送下一手。
- **觀測通道**：各回應與終手後 savedGame
- **預期輸出**：終手前均 in_progress；末手列、欄、手數符合棋形，finished/connect_four、勝方小明；currentMemberId 與 turnNumber 均 null。
- **必須不變**：先前各手棋步等於各自收據。
- **預期 Red**：右上斜完成仍 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-16 無連四滿盤才和

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第 42 手無連線卻漏判和局
- **前置條件**：Fixture「空棋局」
- **輸入**：依「滿盤和局」送出 42 手。
- **觀測通道**：逐手回應與末手唯讀 savedGame
- **預期輸出**：前 41 手 in_progress；末手 42、finished/draw、winnerMemberId=null、currentMemberId=null、turnNumber=null。
- **必須不變**：先前 41 手等於原收據。
- **預期 Red**：第 42 手仍 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-17 滿盤的連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第 42 手連四被判和局
- **前置條件**：Fixture「空棋局」
- **輸入**：依「滿盤連四」送出 42 手。
- **觀測通道**：逐手回應與末手唯讀 savedGame
- **預期輸出**：前 41 手 in_progress；末手 finished/connect_four、勝方小華。
- **必須不變**：先前 41 手等於原收據。
- **預期 Red**：末手 result=draw。
- **需求依據**：FR-006、US1-6

#### BE-18 錯玩家落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯玩家落子仍生效
- **前置條件**：Fixture「空棋局」
- **輸入**：小華 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"〈開局 gameId〉","turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 錯誤與首次唯讀 savedGame
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：已保存的盤面棋步、手數與結果均等於輸入前。
- **預期 Red**：回 200 且棋步多一手。
- **需求依據**：FR-005、US1-5

#### BE-19 過時手數落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止過時手數落子仍生效
- **前置條件**：Fixture「一手棋局」
- **輸入**：小華 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"〈開局 gameId〉","turnNumber":1,"columnNumber":3}`
- **觀測通道**：HTTP 錯誤與首次唯讀 savedGame
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已保存的盤面棋步、手數與結果均等於輸入前。
- **預期 Red**：回 200 且棋步多一手。
- **需求依據**：FR-005、US1-5

#### BE-20 錯棋局識別落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯棋局識別落子仍生效
- **前置條件**：Fixture「空棋局」
- **輸入**：小明 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"00000000-0000-4000-8000-000000000099","turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 錯誤與首次唯讀 savedGame
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已保存的盤面棋步、手數與結果均等於輸入前。
- **預期 Red**：回 200 且棋步多一手。
- **需求依據**：FR-005、US1-5

#### BE-21 滿欄落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄落子仍生效
- **前置條件**：Fixture「空棋局」，雙方依序在欄 3 落 6 手。
- **輸入**：小明 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"〈開局 gameId〉","turnNumber":7,"columnNumber":3}`
- **觀測通道**：HTTP 錯誤與首次唯讀 savedGame
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：已保存的盤面棋步、手數與結果均等於輸入前。
- **預期 Red**：回 200 且棋步多一手。
- **需求依據**：FR-005、US1-5

#### BE-22 越界落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界落子仍生效
- **前置條件**：Fixture「空棋局」
- **輸入**：小明各組送 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"〈開局 gameId〉","turnNumber":1,"columnNumber":0}` 與 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"〈開局 gameId〉","turnNumber":1,"columnNumber":8}`
- **觀測通道**：HTTP 錯誤與首次唯讀 savedGame
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：已保存的盤面棋步、手數與結果均等於輸入前。
- **預期 Red**：回 200 且棋步多一手。
- **需求依據**：FR-005、US1-5

#### BE-23 終局後落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後落子仍生效
- **前置條件**：Fixture「七手終局」
- **輸入**：小華 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"〈開局 gameId〉","turnNumber":8,"columnNumber":3}`
- **觀測通道**：HTTP 錯誤與首次唯讀 savedGame
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：已保存的盤面棋步、手數與結果均等於輸入前。
- **預期 Red**：回 200 且棋步多一手。
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-24 房外落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止房外落子落子仍生效
- **前置條件**：Fixture「空棋局」
- **輸入**：未入房的小美 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"〈開局 gameId〉","turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 錯誤與首次唯讀 savedGame
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：已保存的盤面棋步、手數與結果均等於輸入前。
- **預期 Red**：回 200 且棋步多一手。
- **需求依據**：FR-016

#### BE-25 未開局落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止未開局落子仍生效
- **前置條件**：Fixture「等候雙席」
- **輸入**：小明 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"00000000-0000-4000-8000-000000000099","turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 錯誤與首次唯讀 savedGame
- **預期輸出**：409 GAME_UNAVAILABLE。
- **必須不變**：仍無棋局。
- **預期 Red**：回 200 且棋步多一手。
- **需求依據**：FR-005

#### FE-01 建房後七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／線上雙人
- **意圖**：防止兩個原席完成一局後看到不同結果
- **前置條件**：環境段「雙頁」
- **輸入**：
  1. 小明選「線上雙人」，暱稱輸入「小明」，按「建立房間」。
  2. 小華開獨立頁面，在「暱稱」填小華，「房碼」輸入小明畫面的房碼，按「加入房間」。
  3. 小明、小華依序按「準備」。
  4. 從小明開始依 1,2,1,2,1,2,1 按欄按鈕，每手等雙頁顯示該手後才送下一步。
- **觀測通道**：兩頁的房碼、席位、棋盤、狀態與欄按鈕；落子 HTTP 成功確認與對手頁面更新的時點。
- **預期輸出**：
  1. 小明顯示新房碼、己方席位與「等待朋友加入」。
  2. 兩頁同房碼、雙席且本頁身分不同。
  3. 第一席準備時仍等候；雙方準備後同一空盤與相同先手小明，只有小明有可用欄。
  4. 每手兩頁同盤同手數，未終局時僅下一位可落子；每手從成功確認到對手看到該手與新回合或終局均 ≤2,000ms。第 7 手兩頁顯示「小明獲勝」，棋盤鎖定。
- **必須不變**：同一房碼與雙方席位在入房後維持；每手已確認棋子在後續步驟留在原格。
- **預期 Red**：最後一手後，小華頁面仍可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 忽略晚到與外房快照

- **類型**：TDD Slice
- **介面／seam**：F2／落子與同步畫面
- **意圖**：防止晚到的快照使盤面回退
- **前置條件**：Fixture「雙頁在局」
- **輸入**：留住手 1 的 sync 回應，讓小華按第 2 欄確認手 2。畫面顯示手 2 後釋出手 1 回應。另組同樣送達另一房間較早掛起的快照。
- **觀測通道**：公開 HTTP 回應送達順序與回應套用後首次 DOM，觀測後才放行下一次同步。
- **預期輸出**：仍顯示 2 手、小明回合，兩顆棋的位置不變。
- **必須不變**：已確認的兩手盤面、回合與本房識別不變。
- **預期 Red**：回應送達後盤面還原為 1 手。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人可繼續

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人
- **意圖**：防止線上功能封鎖同機入口
- **前置條件**：環境段「雙頁」
- **輸入**：按「同機雙人」，先後按欄 1 與欄 2。
- **觀測通道**：模式文字、棋盤與可用欄
- **預期輸出**：棋盤有兩顆不同顏色棋，之後可讓先手再走。
- **必須不變**：無。輸入前沒有此資源可比對。
- **預期 Red**：第二手無法落子。
- **需求依據**：FR-017、US1-8

#### FE-04 人機模式可繼續

- **類型**：TDD Slice
- **介面／seam**：F1／人機對戰
- **意圖**：防止線上功能使人機對戰無法換手
- **前置條件**：環境段「雙頁」
- **輸入**：按「人機對戰」，玩家按欄 1。
- **觀測通道**：模式文字、棋盤與可用欄
- **預期輸出**：顯示玩家與電腦席位，玩家與電腦各確認一手後玩家可下下一手。
- **必須不變**：無。輸入前沒有此資源可比對。
- **預期 Red**：只看到玩家棋子且無法繼續。
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤配色與文字

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤偏離指定視覺
- **前置條件**：Fixture「雙頁在局」
- **輸入**：小華按欄 2 產生黃棋。
- **觀測通道**：頁面可見棋盤、席位及實際套用視覺樣式
- **預期輸出**：背景 #0B1630；紅 #F76472、黃 #FFD15C；字體為系統 sans-serif 字體串；兩色棋與席位皆有文字名稱。
- **必須不變**：兩頁房碼不變。
- **預期 Red**：紅黃都被顯示成紅色或字體採襯線。
- **需求依據**：FR-018、US1-8

#### FE-06 滿房與失效的提示

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止無法從畫面判辨加入失敗原因
- **前置條件**：環境段「雙頁」；由公開建房、加房建立一個滿房。另組建立僅房主的房後由房主離開。
- **輸入**：小美輸入「小美」、使用各組房碼按「加入房間」。
- **觀測通道**：小美頁面表單回饋、唯讀 members。
- **預期輸出**：滿房組顯示「房間已滿」；關房組顯示「找不到房間，或房碼已失效」。
- **必須不變**：既有房間與席位不因小美請求被取代。
- **預期 Red**：兩組都只顯示通用失敗。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

### US2 離線後在期限內續局

- **Independent Test**：FE-07

#### DB-04 定時評估提交唯一逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止定時評估未保存雙到期的作廢
- **前置條件**：Fixture「Store 一手」；兩席最後確認均在 T0，僅有 Store，沒有 HTTP 或背景任務。
- **輸入**：依序，以 T0+29.999s 與 T0+30s 呼叫 `assessRooms(Clock)`，各次回傳即讀；再於 T0+31s 呼叫一次。
- **觀測通道**：唯讀 `savedGame(roomId)` 的棋局、結果、勝方及有序棋步、唯讀 `members(roomId)` 各有效席位的 `lastSeenAt`
- **預期輸出**：前一次 in_progress，後兩次結果 void、winner=null。
- **必須不變**：兩席 lastSeenAt=T0；G、先手及手 1 欄 1 原值。
- **預期 Red**：到 30s 時仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-05 已到期的當前席落子拒絕仍提交裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止當前席越過期限，收到拒絕卻未由該交易保存逾時
- **前置條件**：環境「時間」與「資料庫」；Fixture「一手棋局」。小明在 T0+4s、8s、12s、16s、20s、24s、28s、29s 以原憑證 POST sync（此處只建立在線狀態）。唯讀查仍 in_progress，黃最後在線=T0、紅=T0+29s。關閉 HTTP context，保留同一資料庫，再令 Clock 為 T0+30s。
- **輸入**：`play(roomId, 小華原憑證雜湊, 00000000-0000-4000-8000-000000000070, 原請求摘要, 開局 gameId, 2, 2, T0+30s)`。
- **觀測通道**：命令回傳或拒絕，以及同一呼叫返回後另開連線首次 `savedGame(roomId)`、`members(roomId)`。兩次皆唯讀，讀前無同步、排程或其他命令。
- **預期輸出**：黃方操作被拒絕；savedGame.result=timeout、winner=小明。
- **必須不變**：只有原第 1 手且識別與先手不變，兩席與其原 lastSeenAt 不變。
- **預期 Red**：命令拒絕後已返回，但首次唯讀結果仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 在線當前席落子不得搶先於到期裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止在線當前席在對手到期時仍寫入第 2 手
- **前置條件**：Fixture「無排程・紅到期黃在線」。欄 2 為空，尚無裁定。
- **輸入**：`play(roomId, 小華原憑證雜湊, 00000000-0000-4000-8000-000000000071, 原請求摘要, 開局 gameId, 2, 2, T0+30s)`。
- **觀測通道**：命令回傳或拒絕，以及同一呼叫返回後另開連線首次 `savedGame(roomId)`、`members(roomId)`。兩次皆唯讀，讀前無同步、排程或其他命令。
- **預期輸出**：此手拒絕；首次讀得 timeout、winner=小華。
- **必須不變**：棋步仍恰好手 1 欄 1，兩席最後在線時間維持。
- **預期 Red**：保存手數變成 2，或拒絕後仍未保存 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 到期原席離房不搶先裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止逾期席的離開誤判認輸或漏存期限效果
- **前置條件**：Fixture「無排程・紅到期黃在線」。紅仍是原席，沒有離開收據。
- **輸入**：`leave(roomId, 小明原憑證雜湊, 00000000-0000-4000-8000-000000000072, 原請求摘要, T0+30s 的 Clock)`。
- **觀測通道**：命令回傳或拒絕，以及同一呼叫返回後另開連線首次 `savedGame(roomId)`、`members(roomId)`。兩次皆唯讀，讀前無同步、排程或其他命令。
- **預期輸出**：離開遭拒，首次讀得 timeout、winner=小華。
- **必須不變**：小明席位未釋出，兩席原在線時間及原棋步不變。
- **預期 Red**：首次唯讀仍 in_progress、變成 resignation，或看到紅席已被釋出。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 在線勝方離房先由逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止仍在線的成員離開時把已應勝出的一方改判認輸
- **前置條件**：Fixture「無排程・紅到期黃在線」。由黃的原憑證出手，尚無裁定或離開收據。
- **輸入**：`leave(roomId, 小華原憑證雜湊, 00000000-0000-4000-8000-000000000073, 原請求摘要, T0+30s 的 Clock)`。
- **觀測通道**：命令回傳或拒絕，以及同一呼叫返回後另開連線首次 `savedGame(roomId)`、`members(roomId)`。兩次皆唯讀，讀前無同步、排程或其他命令。
- **預期輸出**：操作確認；首次讀得 timeout、winner=小華，members 只剩小明。
- **必須不變**：手 1 欄 1 及小明 lastSeenAt 維持。
- **預期 Red**：離房確已提交，卻保存 resignation 且勝方小明。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 過期席同步只取得已提交結果

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止過期同步只在回應組出裁定卻未提交
- **前置條件**：Fixture「無排程・紅到期黃在線」。小明原席從未換綁。
- **輸入**：`sync(roomId, 小明原憑證雜湊, T0+30s 的 Clock)`。
- **觀測通道**：命令回傳或拒絕，以及同一呼叫返回後另開連線首次 `savedGame(roomId)`、`members(roomId)`。兩次皆唯讀，讀前無同步、排程或其他命令。
- **預期輸出**：原身分讀得終局裁定；首次另連線讀得 timeout、winner=小華。
- **必須不變**：原棋步與兩席最後在線時間不變。
- **預期 Red**：同步回傳已裁定，首次唯讀仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-10 有效期內同步提交續期

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止續局快照顯示成功但最後在線未保存
- **前置條件**：Fixture「一手棋局」；小華原憑證在 T0+4s、8s、12s、16s、20s、24s、28s、29s 各 POST sync 一次；小明未同步。維持同庫停掉 HTTP context，先驗小明 T0、小華 T0+29s、in_progress，時鐘設為 T0+29.999s。
- **輸入**：`sync(roomId, 小明原憑證雜湊, T0+29.999s 的 Clock)`。
- **觀測通道**：命令回傳或拒絕，以及同一呼叫返回後另開連線首次 `savedGame(roomId)`、`members(roomId)`。兩次皆唯讀，讀前無同步、排程或其他命令。
- **預期輸出**：交易回傳恢復行棋，首次唯讀小明 lastSeenAt=T0+29.999s，只更新本席。
- **必須不變**：小華 T0+29s、棋局與已確認棋步不變。
- **預期 Red**：回傳顯示可玩，資料庫的小明時間仍 T0。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-26 同步判定五秒門檻

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止原席滿五秒未同步卻未暫停
- **前置條件**：Fixture「一手棋局」
- **輸入**：小華在 T0+4.999s、T0+5s、T0+5.001s 以原憑證 POST sync，無 body；各自獨立。
- **觀測通道**：回應及 members
- **預期輸出**：4.999s playing、小明 online；其餘 paused、小明 away；只有小華的 lastSeenAt 更新至該組時點。
- **必須不變**：棋局、棋步及小明 lastSeenAt=T0 不變。
- **預期 Red**：滿 5 秒回 playing。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-27 暫停拒絕當前席

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止等待重連時仍接受在線者落子
- **前置條件**：Fixture「錯開在線」；小華 T0+5s 已同步看到 paused。
- **輸入**：T0+5.001s 小華 `{"operationId":"00000000-0000-4000-8000-000000000091","gameId":"〈開局 gameId〉","turnNumber":2,"columnNumber":2}`
- **觀測通道**：錯誤回應、唯讀 `savedGame(roomId)` 的棋局、結果、勝方及有序棋步、唯讀 `members(roomId)` 各有效席位的 `lastSeenAt`
- **預期輸出**：409 GAME_PAUSED。
- **必須不變**：已保存的盤面棋步、手數與結果均等於輸入前。 兩席在線時間各等於輸入前。
- **預期 Red**：200，保存手 2。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-28 期限內原席返回

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止可續局的原席回來仍鎖住棋局
- **前置條件**：Fixture「對手仍在線」；首次確認小明仍暫離。
- **輸入**：T0+29.999s 小明以原憑證 POST sync，無 body。
- **觀測通道**：首個 sync 回應、members、savedGame 此案驗真 HTTP 與授權。命令本身保存效果的隔離檢查見 DB-10。
- **預期輸出**：200、youMemberId=小明、canAct=true、playing，兩席 online，僅小明 lastSeenAt=T0+29.999s。
- **必須不變**：棋局、原席、手 1 欄 1、小華當前回合及小華最後在線時間不變。
- **預期 Red**：回 paused，或小明 lastSeenAt 仍為 T0。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-29 逾期者同步只讀等候

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已過期的原席同步改寫期限
- **前置條件**：Fixture「錯開在線」
- **輸入**：T0+30s 小明以原憑證 POST sync，無 body；不先讓小華同步。
- **觀測通道**：回應、members、savedGame
- **預期輸出**：200 paused；小明 expired、canAct=false，小華 away；result=in_progress。
- **必須不變**：小明 T0、小華 T0+4s、棋局與手 1 保持。
- **預期 Red**：小明 lastSeenAt 變成 T0+30s。
- **需求依據**：FR-010、US2-4

#### BE-30 有資格的暫離席返回獲勝

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止仍在期限內的對手返回後仍等待
- **前置條件**：Fixture「錯開在線」；T0+30s 小明同步已看到 paused。
- **輸入**：T0+31s 由小華首次 POST sync，無 body。
- **觀測通道**：同步回應、members、savedGame
- **預期輸出**：200 finished/timeout，勝方小華，棋盤不可落子；只更新小華 lastSeenAt=T0+31s。
- **必須不變**：小明 lastSeenAt=T0，手 1 欄 1 維持。
- **預期 Red**：回 paused 或錯判 void。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-31 後一席亦到期即作廢

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止把已到期的後一席當作回來
- **前置條件**：Fixture「錯開在線」；T0+30s 小明同步讀到 paused。
- **輸入**：T0+34s 小華以原身分 POST sync，無 body；另組在 T0+34.001s。
- **觀測通道**：同步回應、members、savedGame
- **預期輸出**：200 finished/void、winnerMemberId=null、canAct=false。
- **必須不變**：兩人最後在線與棋步不變。
- **預期 Red**：回 timeout，小華獲勝或時間改為 T0+34s。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-32 有資格離房即認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中主動離開未裁定認輸
- **前置條件**：Fixture「一手棋局」；各組分別用 T0 與 T0+5s（小華 T0+4s 同步，小明保持暫離）。
- **輸入**：仍有資格的小明 `{"operationId":"00000000-0000-4000-8000-000000000061"}`，回應後原封不動重播。
- **觀測通道**：離開回應、savedGame、members
- **預期輸出**：原操作及重送均 200 同收據，結果 resignation、勝方小華；小明已釋位。
- **必須不變**：手 1 欄 1 小明棋不變，小華 lastSeenAt 不變。
- **預期 Red**：釋位但保存結果仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1

#### BE-33 期限內回原房跨重啟

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟遺失已確認棋步
- **前置條件**：Fixture「對手仍在線」；T0+29s 停掉 HTTP 並以同庫及原時鐘再啟動。
- **輸入**：T0+29.999s 小明以原憑證首次 POST sync，無 body。
- **觀測通道**：重啟後第一次 HTTP 回應及 savedGame
- **預期輸出**：200、同一房、同一原席、同一 G、原先手與原棋步，playing 且下一位小華。
- **必須不變**：房碼、兩席識別、盤面、moveCount=1、原 in_progress 不變。
- **預期 Red**：回空盤或不同 room.id。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-34 房碼不能回原席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止拿到房碼的訪客接管離線玩家
- **前置條件**：Fixture「錯開在線」
- **輸入**：T0+6s 小美使用自己憑證與 `{"operationId":"00000000-0000-4000-8000-000000000063","code":"〈房碼〉","nickname":"小明"}`
- **觀測通道**：HTTP 回應、members
- **預期輸出**：409 ROOM_UNAVAILABLE，錯誤不含原席資料。
- **必須不變**：同一兩席與其最後在線時間維持。
- **預期 Red**：201 且拿到小明成員 ID。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-35 逾期當前席落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限效果被該命令略過
- **前置條件**：Fixture「一手棋局」；交換在線次序，小明只在 T0+4s、8s、12s、16s、20s、24s、28s、29s 同步。
- **輸入**：T0+30s 由小華以原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000070","gameId":"〈開局 gameId〉","turnNumber":2,"columnNumber":2}`
- **觀測通道**：HTTP 回應後立即讀 唯讀 `savedGame(roomId)` 的棋局、結果、勝方及有序棋步、唯讀 `members(roomId)` 各有效席位的 `lastSeenAt`；期間無後續客戶端請求。 此案驗真 HTTP 與授權。命令本身保存效果的隔離檢查見 DB-05。
- **預期輸出**：403 RECONNECT_EXPIRED，保存 timeout，勝方小明。
- **必須不變**：棋步及兩席在線時間不變。
- **預期 Red**：403 先回、保存仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-36 在線當前席落子遇對手到期

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限效果被該命令略過
- **前置條件**：Fixture「對手仍在線」
- **輸入**：T0+30s 由小華以原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000071","gameId":"〈開局 gameId〉","turnNumber":2,"columnNumber":2}`
- **觀測通道**：HTTP 回應後立即讀 唯讀 `savedGame(roomId)` 的棋局、結果、勝方及有序棋步、唯讀 `members(roomId)` 各有效席位的 `lastSeenAt`；期間無後續客戶端請求。 此案驗真 HTTP 與授權。命令本身保存效果的隔離檢查見 DB-06。
- **預期輸出**：409 GAME_FINISHED，保存 timeout，勝方小華。
- **必須不變**：棋步及兩席在線時間不變。
- **預期 Red**：先落入第 2 手。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-37 逾期原席離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止期限效果被該命令略過
- **前置條件**：Fixture「對手仍在線」
- **輸入**：T0+30s 由小明以原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000072"}`
- **觀測通道**：HTTP 回應後立即讀 唯讀 `savedGame(roomId)` 的棋局、結果、勝方及有序棋步、唯讀 `members(roomId)` 各有效席位的 `lastSeenAt`；期間無後續客戶端請求。 此案驗真 HTTP 與授權。命令本身保存效果的隔離檢查見 DB-07。
- **預期輸出**：403 RECONNECT_EXPIRED，保存 timeout，勝方小華。
- **必須不變**：棋步、有效席位及兩席在線時間不變。
- **預期 Red**：403 先回、保存仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-38 在線成員離開遇對手到期

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止期限效果被該命令略過
- **前置條件**：Fixture「對手仍在線」
- **輸入**：T0+30s 由小華以原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000073"}`
- **觀測通道**：HTTP 回應後立即讀 唯讀 `savedGame(roomId)` 的棋局、結果、勝方及有序棋步、唯讀 `members(roomId)` 各有效席位的 `lastSeenAt`；期間無後續客戶端請求。 此案驗真 HTTP 與授權。命令本身保存效果的隔離檢查見 DB-08。
- **預期輸出**：200，保存 timeout，勝方小華；小華釋位。
- **必須不變**：棋步與小明最後在線時間不變。
- **預期 Red**：保存 resignation，勝方小明。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-39 過期原席返回遇在線對手

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止期限效果被該命令略過
- **前置條件**：Fixture「對手仍在線」
- **輸入**：T0+30s 由小明以原憑證送 無 body
- **觀測通道**：HTTP 回應後立即讀 唯讀 `savedGame(roomId)` 的棋局、結果、勝方及有序棋步、唯讀 `members(roomId)` 各有效席位的 `lastSeenAt`；期間無後續客戶端請求。 此案驗真 HTTP 與授權。命令本身保存效果的隔離檢查見 DB-09。
- **預期輸出**：200 finished/timeout，canAct=false，勝方小華。
- **必須不變**：棋步與兩席在線時間不變。
- **預期 Red**：回傳勝方但唯讀保存仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-40 已確認終局跨重啟

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期或重啟覆蓋連四結果
- **前置條件**：Fixture「七手終局」；T0+31s 重啟服務但保留同庫。
- **輸入**：小明、小華各以原憑證 POST sync，無 body。
- **觀測通道**：兩次回應及 savedGame
- **預期輸出**：finished/connect_four、勝方小明，兩頁皆保留七手。
- **必須不變**：room、game、成員 ID、勝方及棋步維持。
- **預期 Red**：變成 void 或讀不到原勝方。
- **需求依據**：FR-010、FR-011、FR-015、FR-016

#### FE-07 斷線後在期限內續局與裁定

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2、B3／原分頁隔離與恢復
- **意圖**：防止玩家返回原分頁卻遺失最後確認盤面
- **前置條件**：Fixture「雙頁在局」。以下返回與逾時分支各用一盤獨立的一手棋局。
- **輸入**：
  1. 記下首手後兩方已確認在線的 T0；小明的情境停送該房所有請求，小華繼續在線。
  2. 推進到 T0+5s，讓小華首次看到該時點的同步回應。小華查看第 2 欄。
  3. 返回分支讓小明於 T0+29s 在同一原分頁重新整理並放行第一個同步；小華維持最後在線為 T0+28s。
  4. 逾時分支保持小明隔離，小華最後確認在線 T0+29s；於 T0+30s 讓小華收到更新。
- **觀測通道**：雙頁房碼、座位、盤面、手數、回合及欄按鈕；同步回應和受控業務時鐘。
- **預期輸出**：
  1. 小華仍看到一手，底列第 1 欄紅棋。
  2. 小華顯示「等待重連」、一手棋盤，所有欄均不可操作。
  3. 小明回原房原席，兩頁皆見相同一手棋及小華回合，只有小華可落子。
  4. 小華顯示「小華獲勝。對手重連已逾時」，棋盤鎖定。
- **必須不變**：各組的房碼、保留席位、手 1 棋子、手數保持。
- **預期 Red**：小明重新整理後出現空盤或要求加入房間。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-08 認輸顯示勝方

- **類型**：TDD Slice
- **介面／seam**：F3／對局離開
- **意圖**：防止對手離開後留下的頁面未鎖盤
- **前置條件**：Fixture「雙頁在局」
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華的結果、棋盤、欄控件
- **預期輸出**：顯示「小華獲勝。小明已認輸」，所有欄停用。
- **必須不變**：一手盤面及手數等於離房前。
- **預期 Red**：畫面仍等待小明或仍允許落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

- **Independent Test**：FE-09

#### BE-41 保存訊息並唯讀取得原文

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊成功卻未保存發訊者和內容
- **前置條件**：Fixture「一手棋局」
- **輸入**：小明 `{"operationId":"00000000-0000-4000-8000-000000000080","messageText":"你好"}`；成功後小華 GET 同房 messages。
- **觀測通道**：POST 回應、獨立 GET 回應、唯讀 `savedGame(roomId)` 的棋局、結果、勝方及有序棋步、唯讀 `members(roomId)` 各有效席位的 `lastSeenAt`
- **預期輸出**：200。訊息恰好一筆，sequenceNumber=1，senderMemberId 為小明、nickname=小明、messageText=你好。
- **必須不變**：手 1 欄 1、結果、下一位小華以及兩席最後在線時間不變。
- **預期 Red**：POST 200，GET messages=[]。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-42 重送保留原訊息序號

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送訊息插入第二筆
- **前置條件**：Fixture「一手棋局」
- **輸入**：小明重疊送兩份 `{"operationId":"00000000-0000-4000-8000-000000000080","messageText":"你好"}`，再重送一份以模擬回應遺失，最後同 ID 改成「再見」。
- **觀測通道**：POST 回應與小華 GET
- **預期輸出**：原操作各 200，receipt.message 原值完全相同；GET 恰好一筆序號 1。改內容回 409 OPERATION_CONFLICT。
- **必須不變**：棋步、回合與結果保持。
- **預期 Red**：GET 有兩筆「你好」。
- **需求依據**：FR-012、FR-016

#### BE-43 房外讀取

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息行為偏離「房外讀取」
- **前置條件**：Fixture「房內首則」
- **輸入**：小美用自己的憑證，GET，無 body
- **觀測通道**：目標回應與房內成員首次 `GET /api/online/rooms/{roomId}/messages`，另以 savedGame 唯讀已提交棋步。
- **預期輸出**：403 ROOM_FORBIDDEN。整份回應只含 Error，沒有房間或任何訊息。
- **必須不變**：第一則內容、暱稱及其序號維持；已確認棋步與結果維持。
- **預期 Red**：房外讀取回 200 且包含「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-44 房外寫入

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息行為偏離「房外寫入」
- **前置條件**：Fixture「房內首則」
- **輸入**：小美用自己的憑證，`{"operationId":"00000000-0000-4000-8000-000000000082","messageText":"闖入"}`
- **觀測通道**：目標回應與房內成員首次 `GET /api/online/rooms/{roomId}/messages`，另以 savedGame 唯讀已提交棋步。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：第一則內容、暱稱及其序號維持；已確認棋步與結果維持。
- **預期 Red**：拒絕錯誤未回傳，或唯讀清單增加未授權訊息。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-45 純空白拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息行為偏離「純空白拒絕」
- **前置條件**：Fixture「房內首則」
- **輸入**：小華用自己的憑證，`{"operationId":"00000000-0000-4000-8000-000000000083","messageText":"  "}`
- **觀測通道**：目標回應與房內成員首次 `GET /api/online/rooms/{roomId}/messages`，另以 savedGame 唯讀已提交棋步。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：第一則內容、暱稱及其序號維持；已確認棋步與結果維持。
- **預期 Red**：回 200，首次唯讀清單多一則純空白。
- **需求依據**：FR-013、US3-2

#### BE-46 101 碼位拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息行為偏離「101 碼位拒絕」
- **前置條件**：Fixture「房內首則」
- **輸入**：小華用自己的憑證，operationId 00000000-0000-4000-8000-000000000084，messageText 為 101 個「🙂」。
- **觀測通道**：目標回應與房內成員首次 `GET /api/online/rooms/{roomId}/messages`，另以 savedGame 唯讀已提交棋步。
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：第一則內容、暱稱及其序號維持；已確認棋步與結果維持。
- **預期 Red**：回 200，首次唯讀清單多一則 101 個碼位的訊息。
- **需求依據**：FR-013、US3-2

#### BE-47 99 和 100 碼位可送

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息行為偏離「99 和 100 碼位可送」
- **前置條件**：Fixture「房內首則」
- **輸入**：小華用自己的憑證，operationId 00000000-0000-4000-8000-000000000085，分兩組 messageText 為 99、100 個「🙂」。
- **觀測通道**：目標回應與房內成員首次 `GET /api/online/rooms/{roomId}/messages`，另以 savedGame 唯讀已提交棋步。
- **預期輸出**：各 200；第二筆序號 2 且原字串逐碼位相等。
- **必須不變**：第一則內容、暱稱及其序號維持；已確認棋步與結果維持。
- **預期 Red**：100 碼位的組別回 400 MESSAGE_TOO_LONG。
- **需求依據**：FR-013

#### BE-48 標記保留純文字

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息行為偏離「標記保留純文字」
- **前置條件**：Fixture「房內首則」
- **輸入**：小華用自己的憑證，`{"operationId":"00000000-0000-4000-8000-000000000086","messageText":"<b>將軍</b>"}`
- **觀測通道**：目標回應與房內成員首次 `GET /api/online/rooms/{roomId}/messages`，另以 savedGame 唯讀已提交棋步。
- **預期輸出**：200；第二筆 messageText 恰為 `<b>將軍</b>`。
- **必須不變**：第一則內容、暱稱及其序號維持；已確認棋步與結果維持。
- **預期 Red**：回應或 GET 只讀到「將軍」，原標記字串已變。
- **需求依據**：FR-014、US3-3

#### BE-49 不同作者同時發送的順序一致

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止雙作者的已確認訊息順序不一致
- **前置條件**：Fixture「一手棋局」
- **輸入**：小明 `{"operationId":"00000000-0000-4000-8000-000000000080","messageText":"你好"}` 和小華 `{"operationId":"00000000-0000-4000-8000-000000000081","messageText":"一起玩"}` 重疊送出。
- **觀測通道**：兩成功收據、兩位各自 GET
- **預期輸出**：兩條 200；恰好兩筆且 sequenceNumber 依序為 1、2。兩頁相等且各筆原作者、原文與各自收據相同。
- **必須不變**：手 1 和輪替保持。
- **預期 Red**：作為兩位席位讀者得到相反序列。
- **需求依據**：FR-012、FR-015、FR-016

#### BE-50 終局與重啟保留聊天

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟後終局訊息排序遺失
- **前置條件**：Fixture「七手終局」
- **輸入**：小明 `{"operationId":"00000000-0000-4000-8000-000000000080","messageText":"你好"}`，小華 `{"operationId":"00000000-0000-4000-8000-000000000081","messageText":"一起玩"}`；保留同庫重啟 HTTP，原席先 GET 檢查。
- **觀測通道**：送出收據、重啟前後雙方 GET 與 savedGame
- **預期輸出**：兩收據 200；重啟後雙席讀回恰好序號 1 小明「你好」、序號 2 小華「一起玩」。
- **必須不變**：七手、勝方小明、connect_four 固定。
- **預期 Red**：重啟後清單空或反序。
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-51 等候房可聊天

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止等候室的合法席位不能傳訊
- **前置條件**：Fixture「等候雙席」
- **輸入**：小明 `{"operationId":"00000000-0000-4000-8000-000000000080","messageText":"你好"}`
- **觀測通道**：發送回應與兩位 GET
- **預期輸出**：200，兩位皆看到唯一訊息，小明「你好」。
- **必須不變**：等候房的準備狀態維持，且沒有棋局。
- **預期 Red**：合法席位得到拒絕。
- **需求依據**：FR-012

#### BE-52 逾期送訊須先保存裁定

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止拒絕逾期訊息卻漏存 timeout
- **前置條件**：Fixture「對手仍在線」
- **輸入**：T0+30s 小明以原憑證 `{"operationId":"00000000-0000-4000-8000-000000000087","messageText":"我回來了"}`
- **觀測通道**：回應後首次讀 唯讀 `savedGame(roomId)` 的棋局、結果、勝方及有序棋步、唯讀 `members(roomId)` 各有效席位的 `lastSeenAt`、小華 GET messages，首讀前沒有其他 HTTP 請求。排程的歸因限制見「風險與未涵蓋」。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout，勝方小華。
- **必須不變**：棋步、最後在線時間與空訊息清單均保持。
- **預期 Red**：403 但唯讀保存仍 in_progress，或多一則訊息。
- **需求依據**：FR-010、FR-013、FR-015

#### BE-53 在線者到期同時合法發送

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天成功回應漏存對手到期裁定
- **前置條件**：Fixture「對手仍在線」
- **輸入**：T0+30s 小華以原憑證 `{"operationId":"00000000-0000-4000-8000-000000000088","messageText":"收到"}`
- **觀測通道**：回應後首次讀 唯讀 `savedGame(roomId)` 的棋局、結果、勝方及有序棋步、唯讀 `members(roomId)` 各有效席位的 `lastSeenAt`、GET messages
- **預期輸出**：200，第一筆序號 1、作者小華、原文「收到」；保存 timeout，小華勝。
- **必須不變**：原棋步與兩席最後在線時間保持。
- **預期 Red**：200 且訊息在，但保存仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-54 暫離者有效期內發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止還有資格的暫離成員發訊被視為報到
- **前置條件**：Fixture「錯開在線」；T0+8s 小華同步看到小明 away。
- **輸入**：小明於 T0+9s `{"operationId":"00000000-0000-4000-8000-000000000089","messageText":"等等"}`
- **觀測通道**：回應、GET messages、唯讀 `savedGame(roomId)` 的棋局、結果、勝方及有序棋步、唯讀 `members(roomId)` 各有效席位的 `lastSeenAt`
- **預期輸出**：200，收到「等等」，房間保持 paused。
- **必須不變**：兩席最後在線時間及手 1、輪替與結果維持。
- **預期 Red**：寫入訊息時將小明最後在線推至 T0+9s。
- **需求依據**：FR-010、FR-012

#### FE-09 同房聊天重整與訪客隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B4／房內聊天
- **意圖**：防止重整後雙頁訊息失序
- **前置條件**：Fixture「雙頁在局」；另開第三個獨立訪客情境。
- **輸入**：
  1. 小明在聊天輸入「你好」並按傳送，小華在看到首則後輸入「<b>將軍</b>」並按傳送。
  2. 小華同頁重新整理並恢復原席。
  3. 小美使用自身憑證對相同房間識別呼叫 GET messages，並以 `{"operationId":"00000000-0000-4000-8000-000000000090","messageText":"闖入"}` POST messages；小美留在自己頁面。
- **觀測通道**：雙頁聊天清單、文字節點、棋盤，訪客 HTTP 回應與可見頁面。
- **預期輸出**：
  1. 兩頁同序，先小明「你好」再小華「<b>將軍</b>」，整個標記字串可見且沒有轉成粗體元素。
  2. 原頁仍見兩筆原文與相同發訊者、相同順序，小明頁面仍一致。
  3. 兩份皆 403 ROOM_FORBIDDEN，小美看到 0 則該房訊息；兩個原席仍只有原兩則。
- **必須不變**：兩個原席的盤面、手數、回合維持；重整前後房間、席位及訊息依序相同。
- **預期 Red**：小華重整後第一列是自己的訊息或小美讀到「你好」。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-10 聊天拒絕時可改草稿

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天表單
- **意圖**：防止拒絕後未指明輸入錯誤原因
- **前置條件**：Fixture「雙頁在局」
- **輸入**：各組由小華在聊天輸入兩個空格或 101 個「好」並按傳送。
- **觀測通道**：聊天輸入區回饋、草稿、兩頁聊天清單
- **預期輸出**：兩個空格顯示「請輸入訊息」；101 字顯示「訊息最多 100 字」。
- **必須不變**：草稿與原訊息清單維持。
- **預期 Red**：超長案沒有顯示上限，或草稿消失。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機兩個前景頁面，確認後 2 秒內送達對手畫面 | Acceptance Journey | FE-01 | 七步各有單次硬時限，規格沒有要求百分位統計。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | DB-02、BE-03、BE-04、BE-05、BE-11、FE-06 |
| FR-003 | US1 | BE-07、BE-08、BE-09、FE-01 |
| FR-004 | US1 | BE-12、FE-01、FE-02 |
| FR-005 | US1 | BE-12、BE-13、BE-14、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-25 |
| FR-006 | US1 | BE-15、BE-16、BE-17、BE-23、FE-01 |
| FR-007 | US1 | BE-10、BE-11、FE-06 |
| FR-008 | US2 | BE-32、FE-08 |
| FR-009 | US2 | BE-26、BE-27、FE-07 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、FE-07、BE-52、BE-53、BE-54 |
| FR-011 | US2 | DB-10、BE-28、BE-33、BE-34、BE-40、FE-07 |
| FR-012 | US3 | BE-41、BE-42、BE-49、BE-50、BE-51、BE-53、BE-54、FE-09 |
| FR-013 | US3 | BE-43、BE-44、BE-45、BE-46、BE-47、BE-52、FE-09、FE-10 |
| FR-014 | US3 | BE-48、FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、BE-28、BE-30、BE-31、BE-32、BE-33、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、FE-07、BE-41、BE-49、BE-50、BE-52、BE-53、FE-09 |
| FR-016 | US1、US2、US3 | BE-02、BE-04、BE-06、BE-09、BE-11、BE-13、BE-14、BE-23、BE-24、DB-04、BE-32、BE-34、BE-40、BE-42、BE-44、BE-49 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-13 |
| SC-004 | US2、US3 | DB-10、BE-28、BE-33、FE-07、BE-50、FE-09 |
| SC-005 | US3 | BE-41、BE-43、FE-09 |

- NFR-001、SC-001、SC-002 由前端組保護真雙頁流程、DOM 時刻；後端組不把快照時間當畫面到達時間。
- SC-003、FR-016 的操作 ID、交易競爭、錯誤與重播由後端組觀測；正常瀏覽器使用流程不保證重疊線程或揭露收據。
- FR-017、FR-018 由前端組保護模式操作與樣式，後端沒有相關 HTTP 合約。
- 各 US 的驗收情境在案例需求依據列出。跨故事 FR-015、FR-016 透過既有落子、恢復、聊天室、成員授權及操作重播案分別保護。

## 風險與未涵蓋

- 參考宣告提供規劃能力，HTTP、MySQL 與瀏覽器案例尚未實作，本文沒有執行結果。
- 定時排程存在於 online context。DB-05～DB-10 停掉該 context 後才推過關鍵時間，亦不執行其他寫入者，能隔離 Store 層。BE-28、BE-35～BE-39 保留 HTTP 的傳輸、授權和結果驗證。這些案例的 HTTP 接線是否自行觸發同一個提交仍可能被排程遮蔽。DB-08 的 members 只讀有效席位，已釋出者的最後在線值不可見；可見證據限於勝方、有效席位、未離開者時間及棋步。
- 研究提供真資料庫、同庫重啟、時鐘與先手入口。定時交易選定故障點、實際多操作交易的提交順序、亂數分布、正式網路延遲與既有電腦棋力均無直接證明。
- 錯誤排序只驗各案例可獨立分辨的狀態。多項輸入同時不合格以及合約未列的錯誤文案不作固定比對。
- **送訊與定時處理歸因**：BE-52／BE-53 驗 HTTP 對過期者／在線者的回應、應有終局、訊息與在線時間。所有可取得的 service/Store 宣告均缺送訊入口。GET messages 不能觀測持久棋局，sync 或 assessRooms 會補存裁定，域物件只改記憶體。欠缺隔離 HTTP 定時處理的能力或可辨識寫入者的公開觀測，未證明 sendMessage 自己在回應前寫入裁定。BE-54 的在線時間由唯讀 members 檢查，期間排程可評估但不能續期。
- **定時接線及回滾**：DB-04 直接執行定時工作的已知持久操作，能證明逾時判定和提交的保護範圍。排程主動觸發與一次交易故障後回滾、下次重評尚缺無請求的排程執行證據、可控制且不修復錯誤的故障注入時點和快照觀測。GUI 收到的同步會自己評估，不能用來證明定時接線。
- **交易先後**：終局後拒絕與重播均有既有案例；重疊啟動只證明有合法結果，不證明兩個交易的內部提交順序。對到期、認輸與連四競爭，不以同時起跑推定勝者。可驗證排定的先後見 DB-06～DB-09、BE-23、BE-40。缺少可獨立證明處理次序的控制或公開標記。


### 反向檢查與選案紀錄

依候選清單按業務效果比較。下表的「首讀」均指目標請求後可取得且不會自己寫入受保護值的第一次觀測。驗證步驟、角色和事件時間依各案例，不以實作內部路徑作斷言。

| 受保護結果與最小反例 | 候選比較、選擇與重查 |
| --- | --- |
| 建房成功重播不同房／末席重疊多給一席／同 ID 加入換席 | F1 與 HTTP 建房／加入為對等真用戶入口；service create/join 只省 HTTP，Store registerRoom/joinRoom 只接受憑證雜湊。createRoom/addMember 不保留收據或房碼條件。leave 先釋位會修復容量，禁止介入。BE-02、04、06 的雙收據及首讀 members 已可識別，沿用。 |
| 準備成功卻漏建局、先手固定房主、重送另建局 | F1 準備、HTTP/service/Store ready 有實際角色；createGame 只可建局不驗雙席準備。sync 可更新狀態但不能代建合法首局。先手兩組在 BE-08，重疊及重送相同棋局在 BE-09；另查 savedGame 與原回應，沿用。 |
| 離房提示成功卻未釋位／漏清準備／關房碼仍能用 | F1/O3、HTTP/service/Store leave 可退出，join/addMember 只補位，ready 可重設新準備情境，不等價。BE-10 在補位前先唯讀 members，讀到原席或 ready=true 即紅。BE-11 舊房碼不再准入；重送原收據，沿用。 |
| 接受合法落子但無提交／重送增加兩手／拒絕仍落子 | F2、HTTP/service/Store play 可執行，領域 play 不含提交，addMove 缺授權、輪替與裁定。savedGame/moves 只讀，sync 會評估但不能補棋；其他落子可以，故首次讀前禁止其他玩家落子。BE-12～14、18～25 分別有精確正反效果。 |
| 連四遺漏／第 42 手被先判和局／已判勝後被翻判 | HTTP/service/Store play、F2 是同一棋路，域 play 能驗棋形不驗交易，finish/leave/sync/assessRooms 能改結果但有不同角色和觸發理由。固定時鐘與棋序，BE-15～17 首讀對照終手與已存結果；BE-23、40 驗後續終局不改。 |
| 畫面正確後短暫回到舊版再自行恢復 | HTTP sync、ready／moves 等 room 均可餵快照，新輪詢可能蓋掉回退。F2 視圖是受保護結果；Store 不能觀測畫面。FE-02 放行舊回應後先取 DOM，截住下一回應。FE-01 真雙頁無額外延遲，保留整合與時限。 |
| 後來 sync/排程修復未暫停 | 五秒前後由 sync HTTP/service/Store、排程/assessRooms 或域 evaluate 判定。域不寫庫；排程不報到。BE-26 的 4.999/5/5.001 秒察看呼叫者時間及對方 presence，可抓錯門檻；BE-27 檢查合法當前席被拒且未意外續期。五秒暫停是否已由背景先提交的限制仍適用。 |
| **到期當前席落子**已拒、盤未動，但 timeout 未提交 | F2 可送舊畫面請求；HTTP/service play 保留真承載；Store play 在同一有效原身分、回合與空欄之下執行。sync、assessRooms、排程可寫相同 timeout，皆不能替代該拒絕交易；savedGame/members 只讀；領域 play/evaluate 無提交。DB-05 首讀會見 in_progress，保留 BE-35 的整合。 |
| **在線當前席落子**時對手到期，實際新增手 2 或拒絕後漏存終局 | 候選同前但角色翻轉，固定黃在線且輪到黃。sync/assessRooms 能先使它落入一般 GAME_FINISHED 分支，故在線與原先回合均需先建立。DB-06 禁背景，以唯讀區分多手及漏裁定；BE-36 保留傳輸。 |
| **到期原席離開**被拒，卻可能偷偷釋席或沒存裁定 | F3、HTTP/service/Store leave 執行；域 resign 或 finish 可調結果但缺會員資格及提交。sync/assessRooms/排程可以符合表面 timeout，但不應觸碰原席。DB-07 首讀同時抓 in_progress 或席位消失，BE-37 保留 HTTP 拒絕。 |
| **仍在線勝方離開**，對手已到期，若先依離開判輸將顛倒勝方 | F3、HTTP/service/Store leave；sync 或 assessRooms 先寫 timeout 會遮蔽先認輸錯誤。域 resign 不具逾時與原席交易。DB-08 在無其他寫入下驗釋席且勝方仍為離開者，BE-38 保留 HTTP 效果。 |
| **過期原席同步**，對手在線，回應正確但未存；**期限內原席同步**回傳正常但漏續期 | F3 刷新／輪詢、HTTP/service/Store sync 有原憑證。assessRooms/排程只能評估，不能做原席 check-in；域 evaluate/checkIn 無持久交易。對逾期角色，DB-09 直接首讀辨識沒有提交以及錯誤續期；對未過期角色，DB-10 先唯讀證明舊時間，首次讀會見 T0。BE-39、BE-28 與 FE-07 續保實際整合。 |
| 一方先到期另一方仍暫離，逾期者返回被錯當報到；存活者後來返回或也到期 | F3 或 HTTP/service/Store sync 有原席；assessRooms 可判等待／作廢，不能替代有資格的返回；域 checkIn 缺授權與提交。BE-29 的首次 members 能識別到期者時間被刷新，BE-30 固定另一合格原席首次返回，BE-31 固定該席恰好到期與稍後，分別捕捉錯誤結果。DB-04 另驗無客戶端的作廢交易。 |
| 暫離但未到期者主動離開錯視為報到／終局後重啟被翻判 | F3、HTTP/service/Store leave；若以 sync 取代會先更新時間，排程只評估，不完成認輸。BE-32 既驗在局也驗暫停內仍有資格離開，直接讀收據、棋局與對方時間。BE-40 及 BE-50 驗存續後首次公開回應。 |
| **過期原席送訊**被拒卻未保存；**在線者送訊**成功卻未保存；**暫離有資格者送訊**不應續期 | 唯一已知能驗完整送訊的是 F4／HTTP POST，沒有等價 service 或 Store 宣告。GET 可唯讀訊息，不可讀裁定；savedGame/members 可取證。sync、assessRooms 及排程能補寫 timeout，域方法不能提交。BE-52、53 仍驗兩個角色的真請求與狀態；BE-54 唯讀能辨識錯續期。送訊的寫入歸因依上列風險限制。 |
| 聊天回應正確但資料未寫／重播重複／正好 100 碼位被錯拒／原文變標記／房外可讀 | POST messages 是寫入，GET messages 是唯讀，其他成功快照與 sync 可載訊息但 sync 改在線。BE-41、42、43～50 在首讀核對原文、序號、身份、邊界及原棋面；FE-09 直接查文字呈現，FE-10 驗草稿與提示。 |
| 重啟恢復舊座位時丟棋步或結果 | F3 同頁與 HTTP sync 能依原憑證恢復。join 接受房碼但不具原席效果；GET messages 只驗訊息。BE-33 保同庫並把首個同步由指定原席送出，FE-07 保同頁存的憑證；BE-50 先 GET 再讀已存棋局，能抓順序／內容遺失。 |
| 兩個本機模式的入口存在但走棋失效／替換線上顏色 | F1 模式、F2 盤面只有公開使用路徑能同時取證。FE-03～05 看真回合及樣式，沒有同一狀態的背景寫入者。 |
