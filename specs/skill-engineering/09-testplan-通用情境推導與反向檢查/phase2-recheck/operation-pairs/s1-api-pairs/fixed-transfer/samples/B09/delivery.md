# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[spec](spec.md)、[介面盤點](plan.md)、[技術研究](research.md)、[技術堆疊](techstack.md)、[API](contracts/openapi.yaml)、[資料模型](data/data-model.dbml)、[UI](ui/plan.md)。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。依 spec 的 Out of Scope，皆為首版範圍外。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先交付准入、棋局與同步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 需要原席位、已開局及已提交棋步。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 需要原身分與棋局，並沿用恢復及逾期資格驗證。 |

- 依賴排序與優先序一致。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3.3 O1、O5、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §3.3 O2、§3.4、§4–5 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3.3 O3、§4–5 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3.3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | API createRoom、joinRoom、markReady | US1 | 後端與 MySQL |
| B2 | 行棋及結果 | 後端（前端 → 後端） | API playMove、GameSnapshot | US1 | 後端與 MySQL |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | API syncRoom、leaveRoom、info.description；plan.md B3 | US1、US2、US3 | 後端與 MySQL |
| B4 | 房內訊息 | 後端（前端 → 後端） | API sendMessage、listMessages | US2、US3 | 後端與 MySQL |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DB online_rooms、online_room_members、online_operation_receipts | US1、US2、US3 | 後端與 MySQL |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DB online_games、online_moves | US1、US2、US3 | 後端與 MySQL |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DB online_room_presence | US2 | 後端與 MySQL |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DB online_messages | US2、US3 | 後端與 MySQL |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與 MySQL | B1～B4、D1～D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1～F4 | Playwright Chromium，獨立情境連真後端 | `npm --prefix connect-four/frontend run test:e2e` |

API、DB、UI 分別指向 [OpenAPI 合約](contracts/openapi.yaml)、[資料模型](data/data-model.dbml)、[畫面規劃](ui/plan.md)。前端晚到回應由瀏覽器重排已取得的回應並觀察畫面。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`leave`、`members` | D1 | 席位競爭、收據重送、準備與離房落庫 | Bearer、HTTP 狀態與畫面 |
| `OnlineRoomStore.play`、`moves`、`savedGame`；`OnlineRoom.play`、`snapshot` | D2 | 真交易內重複寫入、首讀終局、純規則重力與方向 | Bearer、HTTP 接線；純規則也無法證明提交 |
| `OnlineRoomStore.sync`、`assessRooms`、`members`、`savedGame` | D3、D2 | 期限、保存與非同步命令的副作用，僅在獨立建構的 Store 執行目標交易 | HTTP 認證與排程是否接線 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、準備回應、授權及重送 | 畫面是否同步 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 合法性、重送與快照 | 棋盤是否正確呈現 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 身分、重新接線、認輸與逾期回應 | 排程共存時無法單憑快照辨認寫入者 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 依合約驗證授權、重送、持久順序及文字 | 真實畫面及期限裁定寫入者；研究未提供直接的訊息 Store 命令 |
| 模式選單、入房表單、準備、棋盤與回合 | F1、F2 | 進入各模式、棋盤落點、終局、樣式及過時畫面 | 真資料庫交易競爭 |
| 主動離開、等待重連、原頁重整 | F3 | 斷線提示、鎖盤、恢復及裁定可見性 | 持久裁定的實際寫入者 |
| 房內聊天、房外訪客與原頁重整 | F4 | 顯示順序、權限與純文字 | 交易提交與重送細節 |

[研究 §3–4](research.md) 與[測試環境](../../reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java) 支持兩種啟動方式：只建構測試環境取得 MySQL 連線、直接建構 Store，或另啟 HTTP（online profile）。前者可隔離只有 HTTP context 才會啟動的[定時處理](../../reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)。HTTP 首讀能證明回應內容，MySQL 首讀能證明已保存。HTTP 測試環境的業務時鐘與先手來源可註冊，實際接線須到實作時查證。

### 期限裁定的候選邊界

以下皆固定原席位與操作資格，並在到期後第一個命令之後先以 `savedGame`、`moves`、`members` 讀取。這三個公開入口為查詢，期間不插入同步、排程或其他命令。HTTP 整合保留授權、傳輸與回應檢查。

| 操作及情境 | 公開候選與選擇 |
| --- | --- |
| 落子：到期者本來輪到，或輪到仍具資格的在線玩家，或輪到仍具資格但暫離的玩家；雙方均已到期亦依期限裁定 | DS-08～DS-11 選 `Store.play`，用相同憑證雜湊、手數與欄位進入房鎖交易並證明首讀。HTTP moves 與 `Service.play` 保留在整合，HTTP context 可能由排程先寫，Service 宣告未證明可獨立建構同等交易與控制。`OnlineRoom.play` 及 `addMove` 只保護部分效果，無法證明期限、憑證、收據與終局共同保存。 |
| 同步：期限內原位返回、已到期者讀等待或裁定、仍有效但暫離者返回取勝、雙方到期 | DS-12～DS-16 選 `Store.sync`；HTTP sync 與 `Service.sync` 可驗整合，初讀前再做一次 sync 會補做遺漏的裁定及續期。`OnlineRoom.evaluate/checkIn` 只驗規則，沒有存取權或提交。 |
| 離開：對手仍具資格時認輸、到期者被拒、在線者在對手到期時離開、仍具資格但暫離者面對已到期對手 | DS-17～DS-21 選 `Store.leave`；HTTP leave 與 `Service.leave` 可驗整合，HTTP context 中的排程可搶先處理。`OnlineRoom.resign/finish` 可改結果，但欠缺原身分、期限與交易。仍具資格但暫離者的 leave 不續期，且暫停時依離開合約認輸。 |
| 發訊息：自己到期、對手到期且自己在線、對手到期且自己暫離、雙方到期 | BE-26～BE-29 保留 HTTP messages。公開 Store、Service 和領域宣告均未列等價發訊息命令。GET messages 只讀訊息，`savedGame` 只讀保存的結果。兩者都不能代替發送。 |
| 定時評估與其他可寫入口 | DS-22 單獨執行 `Store.assessRooms` 證明定時交易效果。定時處理、另一位玩家的 sync，以及到期適用的其他命令都可能補寫同一裁定；它們不能替代原操作。禁止在目標命令後以 sync 當首次保存證據。詳見 [B3](plan.md) 與 [合約總述](contracts/openapi.yaml)。 |

## 測試資料與環境

### 環境

- **資料庫**：每案新建 Testcontainers MySQL 8.4 的 `connect_four_test`，Flyway 遷移後空庫開始；重啟案例保留該案同一容器。DS 案例只使用環境提供的連線及公開 Store，期間不啟動 HTTP 或排程。HTTP 與瀏覽器整合各案隔離資料庫，瀏覽器服務埠為 8194、5194。
- **時間**：業務時鐘起於 2026-12-13T00:00:00Z（T0），固定待命並依各案推進，微秒邊界可表示；非期限案例維持 T0。NFR 環境使用真實經過時間、兩前景頁均連線、無額外網路延遲。
- **先手**：預設抽籤選小明；先手另一分支明確指定小華。DS 以 `ready` 的公開先手來源選擇。瀏覽器如尚無可用固定抽籤接線，使用開局畫面所標示的先手與後手執行序列，驗證勝方為先手。
- **身分與請求**：小明、小華、小美、小安各以獨立高熵憑證發出 Bearer；Store 命令用相對應的憑證雜湊。各次新命令使用互異 UUID 作為 `operationId`，重送沿用原值、原目標及原輸入。Store 的請求摘要依相同原命令輸入保持一致。房碼、房間與棋局 ID 取首次成功回傳，席位 ID 取各自首次建房／入房回傳。Store 准入輸入需指定的房間、席位及棋局識別由該案建立時產生並保留。
- **瀏覽器**：各案開兩個獨立 Chromium 情境，小美使用第三個情境；所有頁面從模式選單起，重整保留原頁身分。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席房 | 小明，T0 | `registerRoom` 用暱稱小明與環境身分、時間，房碼由本案產生固定為 `K7M4PX` | US1 DS-01 之後 |
| Store 雙席房 | 小明、小華，T0 | 「Store 單席房」加 `joinRoom`（小華、該房碼，T0） | US1 DS-02 之後 |
| Store 空盤 | 小明先手，T0 | 「Store 雙席房」兩人依序 `ready`，選小明先手 | US1 DS-03 之後 |
| Store 一手盤 | 小明於欄 1 底格，輪小華 | 「Store 空盤」由小明 `play` 第 1 手欄 1，T0 | US1 DS-04 之後 |
| HTTP 單席房 | 小明 | 小明向 `POST /api/online/rooms` 送 `nickname: 小明` 與操作 UUID | US1 BE-01 之後 |
| HTTP 雙席房 | 小明、小華 | 「HTTP 單席房」加小華向 `POST /api/online/rooms/join` 送該房 `code`、`nickname: 小華` 與 UUID | US1 BE-02 之後 |
| HTTP 空盤 | 小明先手 | 「HTTP 雙席房」兩人各向 `POST /api/online/rooms/{roomId}/ready` 送自己的 UUID | US1 BE-03 之後 |
| HTTP 一手盤 | 小明於欄 1 底格，輪小華 | 「HTTP 空盤」小明向 `POST /api/online/rooms/{roomId}/moves` 送棋局 ID、第 1 手、欄 1 與 UUID | US1 BE-04 之後 |
| HTTP 勝局 | 小明勝，第 7 手完成 | 「HTTP 空盤」依行棋者送出欄序 1、2、1、2、1、2、1，手數 1～7 | US1 BE-08 之後 |
| 瀏覽器空盤 | 小明、小華的獨立頁面 | 用「線上雙人」，小明以暱稱建立房間，小華輸入暱稱及取得的房碼「加入房間」，各按「準備」 | US1 FE-01 之後 |
| 瀏覽器一手盤 | 空盤先手下欄 1，輪後手 | 「瀏覽器空盤」由顯示「輪到你了」的頁面選欄 1，等確認 | US1 FE-01 之後 |
| 期限差 Store | 小明最後在線 T0，小華 T0+26 秒 | 「Store 一手盤」只讓小華在 T0+4、8、12、16、20、24、26 秒逐次 `sync`，其他操作停止 | US2 DS-07 之後 |
| 期限差 HTTP | 小明最後在線 T0，小華 T0+26 秒 | 「HTTP 一手盤」，小華在相同 4、8、12、16、20、24、26 秒向 `POST /api/online/rooms/{roomId}/sync` 同步 | US2 BE-14 之後 |

- BE-08 滿盤連四欄序：4,5,3,3,2,4,3,6,2,7,3,1,4,4,6,6,7,7,1,5,2,7,6,4,4,1,7,2,2,5,2,6,5,7,6,1,3,3,5,1,5,1。
- BE-10 無連四滿盤欄序：5,6,4,4,7,5,5,7,2,5,6,4,5,4,6,1,4,5,1,6,4,1,7,1,2,1,7,6,1,7,6,3,7,2,3,2,3,2,3,3,2,3。

盤面頂列至底列，著手座標以底列為第 1 列；一手盤固定只有欄 1 底列的小明棋。本文的 P 為先手、Q 為後手，由開局狀態決定；以名稱引用固定小明先手的資料只用於可控環境。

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

- 等於／仍為：標量逐值相等，盤面逐格相等，棋步及訊息依序逐欄相等。恰好只有：比對數量與內容，未規定順序的席位以集合比對。
- 保留／不變：與操作前已觀測的基準相等。無／空：明示 null、空清單、零筆或不存在的畫面元素，依各欄所指的型別比對。
- 顯示／包含／不含：以可見文字與棋盤、控制項狀態比對，錯誤代碼與 HTTP 狀態完全相等。秒數用同一單調時鐘相減，含門檻。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：FE-01。

#### DS-01 建房重送

- **類型**：TDD Slice
- **介面／seam**：D1 registerRoom、members
- **意圖**：防止重送建出第二間房。
- **前置條件**：環境「資料庫」「時間」。
- **輸入**：小明以 K7M4PX、暱稱小明、T0 建房並重送。
- **觀測通道**：回傳與 members
- **預期輸出**：兩回同房、同席及同收據，恰好一席小明。
- **必須不變**：無，原為空庫。
- **預期 Red**：兩次取得不同房間。
- **需求依據**：FR-001、FR-015、FR-016、US1-1

#### DS-02 最後一席

- **類型**：TDD Slice
- **介面／seam**：D1 `POST /api/online/rooms/join`、members
- **意圖**：防止兩位訪客都占用最後一席。
- **前置條件**：Fixture「Store 單席房」。
- **輸入**：小華、小美各用自己憑證及暱稱競爭同一房碼，勝方重送。
- **觀測通道**：回傳與 members
- **預期輸出**：恰一人成功；重送同席及原收據。
- **必須不變**：小明原席。
- **預期 Red**：兩人都取得席位。
- **需求依據**：FR-002、FR-016、US1-2

#### DS-03 準備只開一局

- **類型**：TDD Slice
- **介面／seam**：D1 D2 ready、savedGame
- **意圖**：防止同一次準備重送開出第二局。
- **前置條件**：Fixture「Store 雙席房」。
- **輸入**：小明準備後查棋局；小華同時重送兩次準備，選小明先手。
- **觀測通道**：ready、savedGame
- **預期輸出**：第一人準備後沒有棋局；第二席確認後只有同一空盤及小明先手。
- **必須不變**：雙方座位。
- **預期 Red**：雙方準備開出兩個遊戲識別。
- **需求依據**：FR-003、FR-016、US1-3

#### DS-04 落子重送只提交一次

- **類型**：TDD Slice
- **介面／seam**：D2 play、moves、savedGame、members
- **意圖**：防止同一手重送後增加第二顆棋。
- **前置條件**：Fixture「Store 空盤」。
- **輸入**：T0 小明對原棋局同時送兩份同一操作，第 1 手欄 1。
- **觀測通道**：回應及唯讀首讀
- **預期輸出**：相同收據，盤面只有欄 1 底格小明一顆且改輪小華；保存恰一手。
- **必須不變**：房間、席位、最後在線。
- **預期 Red**：同一落子保存兩手。
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### DS-05 連四只裁定一次

- **類型**：TDD Slice
- **介面／seam**：D2 play、savedGame
- **意圖**：防止勝局後的另一手覆寫終局。
- **前置條件**：Fixture「Store 空盤」，合法落 1,2,1,2,1,2。
- **輸入**：小明第 7 手欄 1 成功後，小華送第 8 手欄 2，再重送第 7 手。
- **觀測通道**：回傳、savedGame
- **預期輸出**：第七手 connect_four、小明勝；第八手拒絕；重送原收據。
- **必須不變**：已提交七手及終局。
- **預期 Red**：勝方被第八手改寫。
- **需求依據**：FR-005、FR-006、FR-015、FR-016、US1-5、US1-6

#### DS-06 等候房離開清除準備

- **類型**：TDD Slice
- **介面／seam**：D1 ready、leave、members、`POST /api/online/rooms/join`
- **意圖**：防止補位時沿用留在房內者的舊準備。
- **前置條件**：Fixture「Store 雙席房」，小明先準備。
- **輸入**：小華離開並重送，小美以原房碼加入。
- **觀測通道**：leave 收據、members
- **預期輸出**：相同離開收據，離開後只有小明且未準備，補位後兩席皆未準備。
- **必須不變**：小明識別及席位。
- **預期 Red**：補位後仍沿用小明的舊準備。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-01 建房取得房碼

- **類型**：TDD Slice
- **介面／seam**：B1 `POST /api/online/rooms`
- **意圖**：防止建立成功卻未取得房碼。
- **前置條件**：環境「資料庫」「身分與請求」。
- **輸入**：小明送 nickname 小明及 operationId，重送原請求。
- **觀測通道**：HTTP 回應
- **預期輸出**：兩次 201，room.code 非空，原席與收據一致。
- **必須不變**：無，原為空庫。
- **預期 Red**：成功但沒有房碼。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 滿房拒絕第三人

- **類型**：TDD Slice
- **介面／seam**：B1 `POST /api/online/rooms/join`
- **意圖**：防止滿房仍分配第三席。
- **前置條件**：Fixture「HTTP 單席房」。
- **輸入**：小華用該房碼及暱稱小華加入並重送，小美用自己憑證、同碼與暱稱小美嘗試加入。
- **觀測通道**：HTTP 回應
- **預期輸出**：小華兩回 201、同房同席同收據；小美 409 ROOM_FULL。
- **必須不變**：小明原席。
- **預期 Red**：第三人也收到 201。
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 開局使用抽籤結果

- **類型**：TDD Slice
- **介面／seam**：B1 `POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止抽籤結果被固定先手取代。
- **前置條件**：Fixture「HTTP 雙席房」；分兩案抽籤指定小明與小華。
- **輸入**：兩人各送新 UUID 準備，小明重送。
- **觀測通道**：HTTP 準備回應
- **預期輸出**：第一人準備 game 為 null；第二人確認後兩人讀到同一空盤、0 手、下一手 1，先手與行棋者皆為抽籤指定者。
- **必須不變**：兩席識別。
- **預期 Red**：小華抽中卻由小明先手。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 合法落子交棒

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法落子沒有依確認盤面交棒。
- **前置條件**：Fixture「HTTP 空盤」。
- **輸入**：小明送原 gameId、第 1 手欄 1、新 UUID。
- **觀測通道**：HTTP 回應
- **預期輸出**：200，moveCount=1，欄 1 底格小明，其餘空，turnNumber=2、currentMemberId 小華。
- **必須不變**：同棋局及雙席。
- **預期 Red**：棋子浮空或仍輪小明。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-05 非輪值玩家

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`、D2 savedGame
- **意圖**：防止尚未輪到的玩家下棋。
- **前置條件**：Fixture「HTTP 空盤」。
- **輸入**：小華以自己憑證送第 1 手欄 1、原棋局及新 UUID。
- **觀測通道**：HTTP 回應及 savedGame 首讀
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：空棋步、in_progress、無勝方。
- **預期 Red**：保存一顆小華棋。
- **需求依據**：FR-005、US1-5

#### BE-06 舊手數

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`、D2 savedGame
- **意圖**：防止輪值者送過時手數仍被接受。
- **前置條件**：Fixture「HTTP 一手盤」。
- **輸入**：輪小華，以原棋局送第 1 手欄 2、新 UUID。
- **觀測通道**：HTTP 回應及 savedGame 首讀
- **預期輸出**：409 STALE_TURN。
- **必須不變**：原一手、in_progress、無勝方。
- **預期 Red**：保存第二手。
- **需求依據**：FR-005、US1-5

#### BE-07 欄位越界

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`、D2 savedGame
- **意圖**：防止棋子落到左右邊界外。
- **前置條件**：Fixture「HTTP 一手盤」。
- **輸入**：小華送第 2 手、新 UUID、原棋局；兩組欄 0、8。
- **觀測通道**：HTTP 回應及 savedGame 首讀
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：原一手及 in_progress。
- **預期 Red**：任一組收到 200。
- **需求依據**：FR-005、US1-5

#### BE-08 連四優先裁定

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`、D2 savedGame
- **意圖**：防止最後一手連四未決定勝方。
- **前置條件**：Fixture「HTTP 空盤」；依各序列先下至倒數一手。
- **輸入**：最後一手完成序列：直 1,2,1,2,1,2,1；橫 1,7,2,7,3,7,4；斜 1,2,2,3,7,3,3,4,7,4,6,4,4；反斜以 8−欄鏡射；第 42 手連四用下文序列。
- **觀測通道**：HTTP 回應及 savedGame
- **預期輸出**：200，connect_four，勝方為最後落子者，手數等於序列長度，下一手與行棋者皆空，保存結果一致。
- **必須不變**：先前棋步。
- **預期 Red**：滿盤組回 draw，或任一方向仍 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-09 滿欄

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`、D2 savedGame
- **意圖**：防止滿欄繼續接收棋子。
- **前置條件**：Fixture「HTTP 空盤」，欄 3 已交替六手。
- **輸入**：小明送第 7 手欄 3、原棋局及新 UUID。
- **觀測通道**：HTTP 回應及 savedGame 首讀
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：原六手及 in_progress。
- **預期 Red**：保存第七手。
- **需求依據**：FR-005、US1-5

#### BE-10 無連四滿盤

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`、D2 savedGame
- **意圖**：防止無人連四的滿盤未判和局。
- **前置條件**：Fixture「HTTP 空盤」；下文和局序列前 41 手。
- **輸入**：小華送原局第 42 手欄 3、新 UUID。
- **觀測通道**：HTTP 回應及 savedGame
- **預期輸出**：200，draw、42 手、無勝方或下一手，保存 draw。
- **必須不變**：前 41 手。
- **預期 Red**：仍為 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-11 終局拒絕

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`、D2 savedGame
- **意圖**：防止終局後仍收棋。
- **前置條件**：Fixture「HTTP 勝局」。
- **輸入**：小華送原棋局第 8 手欄 2、新 UUID。
- **觀測通道**：HTTP 回應及 savedGame 首讀
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：原七手、connect_four 及勝方小明。
- **預期 Red**：棋步增加到八手。
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-12 關房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/leave`、B1 `POST /api/online/rooms/join`
- **意圖**：防止以舊房碼重進已關閉房間。
- **前置條件**：Fixture「HTTP 單席房」。
- **輸入**：小明離開並重送，小美以舊房碼和新 UUID 加入。
- **觀測通道**：HTTP 回應
- **預期輸出**：離開同 200、同收據且 room=null；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，離開會關房。
- **預期 Red**：仍可用舊碼入房。
- **需求依據**：FR-002、FR-007、FR-016、US1-2、US1-7

#### BE-13 操作 ID 不可換目標

- **類型**：TDD Slice
- **介面／seam**：B1 `POST /api/online/rooms/join`、D1 members
- **意圖**：防止重用既有操作識別以更換目標。
- **前置條件**：Fixture「HTTP 雙席房」保存小華原請求；小安建立有空位的另一房。
- **輸入**：小華重送原 UUID 與暱稱，改用小安房碼。
- **觀測通道**：HTTP 回應與兩房 members
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：兩房原席位。
- **預期 Red**：小華加入另一房。
- **需求依據**：FR-016

#### FE-01 從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1 F2 線上雙人、入房及棋盤
- **意圖**：驗證兩個獨立頁面的完整使用流程。
- **前置條件**：環境「瀏覽器」「先手」。
- **輸入**：
  1. 小明選「線上雙人」、填暱稱小明並按「建立房間」。
  2. 小華在獨立頁填暱稱小華、剛取得房碼並按「加入房間」。
  3. 兩人各按「準備」。
  4. 先手 P 下欄 1。
  5. 後手 Q、P、Q、P、Q 依序下 2、1、2、1、2，每手等兩頁確認。
  6. P 下欄 1。
- **觀測通道**：兩頁房碼、席位、棋盤、手數、回合、結果與可用欄。
- **預期輸出**：
  1. 小明取得房碼並看見「等待朋友加入」。
  2. 同房且各有原席。
  3. 同一 7×6 空盤、0 手且只有 P 可落子。
  4. 兩頁欄 1 底格為 P、手數 1；只有 Q 可下。
  5. 每手兩頁同盤同手數，最後各欄三顆，只有 P 可下。
  6. 兩頁同為七手及 P 獲勝，欄 1 直四，欄皆停用。
- **必須不變**：入房後原房碼與兩席保持。
- **預期 Red**：第七手只有送出者看見勝利。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到快照

- **類型**：TDD Slice
- **介面／seam**：F2 棋盤同步畫面
- **意圖**：防止較低版本快照回退新棋盤。
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：保留先手頁的零手同步回應，先手下欄 1 並確認後才送達原回應。
- **觀測通道**：兩頁棋盤及欄按鈕
- **預期輸出**：仍顯示第 1 手，只有後手可操作。
- **必須不變**：欄 1 底格與原席。
- **預期 Red**：先手頁退回零手。
- **需求依據**：FR-004、US1-4

#### FE-03 既有玩法可進入

- **類型**：TDD Slice
- **介面／seam**：F1 模式選單
- **意圖**：防止加入線上模式後無法完成既有模式的回合。
- **前置條件**：環境「瀏覽器」。
- **輸入**：分案從選單進「同機雙人」「人機對戰」，首手選欄 1。
- **觀測通道**：棋盤、回合及電腦席
- **預期輸出**：同機可接續由另一方下欄 2；人機電腦走棋期間不可輸入，電腦加一顆後交還。
- **必須不變**：原成功落子。
- **預期 Red**：人機電腦沒有走棋。
- **需求依據**：FR-017、US1-8

#### FE-04 棋盤外觀和欄操作

- **類型**：TDD Slice
- **介面／seam**：F1 F2 線上盤面
- **意圖**：防止線上盤面失去指定配色、字體或欄位鍵盤操作。
- **前置條件**：Fixture「瀏覽器一手盤」。
- **輸入**：後手聚焦欄 2 按鍵確認。
- **觀測通道**：實際棋盤、字體與計算色值
- **預期輸出**：背景 #0B1630，棋子 #F76472、#FFD15C，字體 system-ui、-apple-system、BlinkMacSystemFont、sans-serif；欄 2 落下。
- **必須不變**：欄 1 原棋。
- **預期 Red**：欄 2 按鍵不落子。
- **需求依據**：FR-018、US1-8

#### FE-05 拒絕入房提示

- **類型**：TDD Slice
- **介面／seam**：F1 加入房間
- **意圖**：防止入房失敗缺少可辨識的原因。
- **前置條件**：環境「瀏覽器」；兩組用「瀏覽器空盤」房碼，以及小明在獨立頁建立房間後，仍為唯一席時按「離開房間」所關閉的房碼。
- **輸入**：小美輸入暱稱及該組房碼按「加入房間」。
- **觀測通道**：表單錯誤及頁面
- **預期輸出**：各組分別顯示「房間已滿」和「找不到房間，或房碼已失效」。
- **必須不變**：已有玩家原席。
- **預期 Red**：兩組都只顯示通用錯誤。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### NV-01 本機雙頁同步

- **類型**：NFR 驗證
- **介面／seam**：F2 B2 B3／真服務的確認回應及對手畫面
- **意圖**：防止落子確認後對手超過 2 秒才看到新棋及新回合。
- **前置條件**：環境「時間」的 NFR 環境，「瀏覽器」及 Fixture「瀏覽器空盤」。
- **量測步驟**：各自重建 10 局，每局交替走欄 1、2 共六手，等待對方畫面更新再下下一手。以同一單調時鐘記錄發起頁收到成功落子確認至對手首次呈現棋步、手數和回合；對手若已先呈現，差計 0 秒。
- **觀測通道**：成功落子回應與對手棋盤、手數及回合畫面。
- **通過門檻**：60 次差值均 ≤2.000 秒；未確認或未呈現列失敗。
- **執行時機**：US1 Acceptance Journey 與 TDD Slice 完成後，本機驗收時執行。
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：FE-06。

DS-08～DS-22 的每次命令都使用獨立 Store 與該案資料庫。觀測前執行的唯一可能寫入者是該案明列的目標操作。

#### DS-07 同步僅續本人

- **類型**：TDD Slice
- **介面／seam**：D3 sync、members
- **意圖**：防止同步時一併續期對手。
- **前置條件**：Fixture「Store 一手盤」。
- **輸入**：只有小華在 T0+4 秒以原雜湊同步。
- **觀測通道**：sync 回傳、members
- **預期輸出**：小華 lastSeenAt 為 T0+4 秒。
- **必須不變**：小明 T0。
- **預期 Red**：小明也被刷新。
- **需求依據**：FR-010、FR-015、US2-3

#### DS-08 逾期的輪值者

- **類型**：TDD Slice
- **介面／seam**：D2 D3 play、savedGame、moves、members
- **意圖**：防止已逾期輪值者被拒後漏存應有裁定。
- **前置條件**：Fixture「Store 一手盤」；只有小明在 T0+4、8、12、16、20、24、26 秒 sync；沒有 HTTP 或排程，首讀前不執行其他命令。
- **輸入**：T0+30 秒，小華以原憑證雜湊、原棋局或房間、新 UUID 與摘要送 play，第 2 手欄 2。
- **觀測通道**：目標命令返回後立即 savedGame、moves、members。
- **預期輸出**：拒絕；已保存 timeout，小明勝。
- **必須不變**：原一手盤、小明 T0+26 秒、小華 T0。
- **預期 Red**：拒絕但首讀 in_progress。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DS-09 在線輪值者遇對手逾期

- **類型**：TDD Slice
- **介面／seam**：D2 D3 play、savedGame、moves、members
- **意圖**：防止在線者落子搶在逾時裁定前提交。
- **前置條件**：Fixture「期限差 Store」；沒有 HTTP 或排程，首讀前不執行其他命令。
- **輸入**：T0+30 秒，小華以原憑證雜湊、原棋局或房間、新 UUID 與摘要送 play，第 2 手欄 2。
- **觀測通道**：目標命令返回後立即 savedGame、moves、members。
- **預期輸出**：拒絕；已保存 timeout，小華勝。
- **必須不變**：原一手盤、小明 T0、小華 T0+26 秒。
- **預期 Red**：第 2 手被保存，或拒絕後首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DS-10 暫離輪值者落子不算返回

- **類型**：TDD Slice
- **介面／seam**：D2 D3 play、savedGame、moves、members
- **意圖**：防止有效但暫離的一席靠落子被視為返回。
- **前置條件**：Fixture「期限差 Store」；沒有 HTTP 或排程，首讀前不執行其他命令。
- **輸入**：T0+31 秒，小華以原憑證雜湊、原棋局或房間、新 UUID 與摘要送 play，第 2 手欄 2。
- **觀測通道**：目標命令返回後立即 savedGame、moves、members。
- **預期輸出**：拒絕；保存 in_progress、勝方空。
- **必須不變**：原一手盤、小明 T0、小華 T0+26 秒。
- **預期 Red**：小華被續期或變成 timeout 勝方。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DS-11 雙到期落子拒絕且作廢

- **類型**：TDD Slice
- **介面／seam**：D2 D3 play、savedGame、moves、members
- **意圖**：防止雙逾期的落子拒絕漏存作廢。
- **前置條件**：Fixture「期限差 Store」；沒有 HTTP 或排程，首讀前不執行其他命令。
- **輸入**：T0+56 秒，小華以原憑證雜湊、原棋局或房間、新 UUID 與摘要送 play，第 2 手欄 2。
- **觀測通道**：目標命令返回後立即 savedGame、moves、members。
- **預期輸出**：拒絕；已保存 void、勝方空。
- **必須不變**：原一手盤、小明 T0、小華 T0+26 秒。
- **預期 Red**：拒絕但首讀未作廢。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DS-12 暫離邊界

- **類型**：TDD Slice
- **介面／seam**：D3 sync、members、savedGame
- **意圖**：防止第 5 秒仍允許正常對局。
- **前置條件**：Fixture「Store 一手盤」，兩組獨立。
- **輸入**：小華只在 T0+4.999999 秒或 T0+5 秒同步一次。
- **觀測通道**：sync room.status、members、savedGame
- **預期輸出**：前一組 playing，後一組 paused。
- **必須不變**：小明 T0、一手盤。
- **預期 Red**：第 5 秒仍 playing。
- **需求依據**：FR-009、US2-2

#### DS-13 期限前可返回

- **類型**：TDD Slice
- **介面／seam**：D3 sync、members、savedGame
- **意圖**：防止期限前一微秒已被判過期。
- **前置條件**：Fixture「期限差 Store」。
- **輸入**：小明 T0+29.999999 秒以原雜湊同步。
- **觀測通道**：sync 回應、members、savedGame
- **預期輸出**：playing，原席，小明 lastSeenAt 為該時刻。
- **必須不變**：原一手盤、in_progress、小華 T0+26 秒。
- **預期 Red**：判小明逾期。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DS-14 到期者只能讀等待

- **類型**：TDD Slice
- **介面／seam**：D3 sync、savedGame、members
- **意圖**：防止已逾期者同步續期。
- **前置條件**：Fixture「期限差 Store」。
- **輸入**：T0+31 秒小明原身分同步。
- **觀測通道**：sync 回傳及 savedGame、members 首讀
- **預期輸出**：paused、保存 in_progress、無勝方。
- **必須不變**：一手盤、小明 T0、小華 T0+26 秒。
- **預期 Red**：刷新小明 lastSeenAt。
- **需求依據**：FR-010、US2-4

#### DS-15 有效同步返回才取勝

- **類型**：TDD Slice
- **介面／seam**：D3 D2 sync、savedGame、members
- **意圖**：防止仍有效的暫離者返回後一直等候。
- **前置條件**：Fixture「期限差 Store」。
- **輸入**：T0+31 秒小華以原憑證雜湊同步。
- **觀測通道**：sync、savedGame、members 首讀
- **預期輸出**：finished 且已保存 timeout、小華勝。
- **必須不變**：原一手盤、小明 T0。
- **預期 Red**：保存仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DS-16 雙到期同步作廢

- **類型**：TDD Slice
- **介面／seam**：D3 D2 sync、savedGame、members
- **意圖**：防止雙到期時先同步者取得勝利。
- **前置條件**：Fixture「期限差 Store」。
- **輸入**：T0+56 秒小華原身分同步。
- **觀測通道**：sync、savedGame、members 首讀
- **預期輸出**：finished 且已保存 void，無勝方。
- **必須不變**：原在線時間與一手盤。
- **預期 Red**：後同步者被判為勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### DS-17 有效離開判認輸

- **類型**：TDD Slice
- **介面／seam**：D2 D3 leave、members、savedGame
- **意圖**：防止離場只釋位卻漏存認輸。
- **前置條件**：Fixture「Store 一手盤」；分在 T0+1、T0+5 秒操作兩組。
- **輸入**：小華原身分離開；首讀後重送原操作。
- **觀測通道**：leave 收據、members、savedGame
- **預期輸出**：存 resignation、小明勝，小華釋位，重送原收據。
- **必須不變**：一手盤、小明 T0。
- **預期 Red**：離席但仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### DS-18 逾期離開拒絕仍裁定

- **類型**：TDD Slice
- **介面／seam**：D2 D3 leave、savedGame、moves、members
- **意圖**：防止到期者離場被拒時漏存應有裁定。
- **前置條件**：Fixture「期限差 Store」；沒有 HTTP 或排程，首讀前不執行其他命令。
- **輸入**：T0+30 秒，小明以原憑證雜湊、原棋局或房間、新 UUID 與摘要送 leave，原房離開。
- **觀測通道**：目標命令返回後立即 savedGame、moves、members。
- **預期輸出**：拒絕且原席未釋出；保存 timeout，小華勝。
- **必須不變**：原一手盤、雙方原在線與原席。
- **預期 Red**：拒絕但保存尚未終局。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DS-19 在線者離開仍保留逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2 D3 leave、savedGame、moves、members
- **意圖**：防止在線席位離開後反讓已逾期的對手得勝。
- **前置條件**：Fixture「期限差 Store」；沒有 HTTP 或排程，首讀前不執行其他命令。
- **輸入**：T0+30 秒，小華以原憑證雜湊、原棋局或房間、新 UUID 與摘要送 leave，原房離開。
- **觀測通道**：目標命令返回後立即 savedGame、moves、members。
- **預期輸出**：成功且小華釋位；保存 timeout，小華勝。
- **必須不變**：原一手盤、小明 T0。
- **預期 Red**：保存 resignation、小明勝。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DS-20 暫離尚有效者離開依認輸處理

- **類型**：TDD Slice
- **介面／seam**：D2 D3 leave、savedGame、moves、members
- **意圖**：防止將有效但暫離者離開視為返回。
- **前置條件**：Fixture「期限差 Store」；沒有 HTTP 或排程，首讀前不執行其他命令。
- **輸入**：T0+31 秒，小華以原憑證雜湊、原棋局或房間、新 UUID 與摘要送 leave，原房離開。
- **觀測通道**：目標命令返回後立即 savedGame、moves、members。
- **預期輸出**：成功且小華釋位；保存 resignation，小明勝。
- **必須不變**：原一手盤、小明 T0。
- **預期 Red**：小華被視為返回並因 timeout 勝出。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DS-21 雙到期離開拒絕且作廢

- **類型**：TDD Slice
- **介面／seam**：D2 D3 leave、savedGame、moves、members
- **意圖**：防止雙逾期時離開將作廢改為認輸或懸置。
- **前置條件**：Fixture「期限差 Store」；沒有 HTTP 或排程，首讀前不執行其他命令。
- **輸入**：T0+56 秒，小華以原憑證雜湊、原棋局或房間、新 UUID 與摘要送 leave，原房離開。
- **觀測通道**：目標命令返回後立即 savedGame、moves、members。
- **預期輸出**：拒絕且原席未釋出；保存 void、勝方空。
- **必須不變**：原一手盤、雙方原在線與原席。
- **預期 Red**：拒絕但保存仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DS-22 定時評估獨立提交

- **類型**：TDD Slice
- **介面／seam**：D3 D2 assessRooms、savedGame、members
- **意圖**：防止無玩家請求時到期裁定一直未保存。
- **前置條件**：Fixture「期限差 Store」，獨立資料組。
- **輸入**：於 T0+30 秒或 T0+56 秒唯一呼叫 assessRooms。
- **觀測通道**：返回後 savedGame、members 首讀
- **預期輸出**：30 秒組 timeout、小華勝；56 秒組 void、無勝方。
- **必須不變**：一手盤、原在線時間。
- **預期 Red**：沒有玩家請求時仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-14 HTTP 續期身分

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/sync`、D3 members
- **意圖**：防止 HTTP 同步續期錯誤席位。
- **前置條件**：Fixture「HTTP 一手盤」。
- **輸入**：小華在 T0+4 秒以原 Bearer 同步。
- **觀測通道**：HTTP 快照、members
- **預期輸出**：200、playing、canAct=true、youMemberId 為小華且只更新小華在線。
- **必須不變**：小明 T0，棋盤及回合。
- **預期 Red**：兩席一起續期。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-15 暫離鎖盤

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`、B3 `POST /api/online/rooms/{roomId}/sync`、D2 savedGame
- **意圖**：防止對手暫離時仍可落子。
- **前置條件**：Fixture「HTTP 一手盤」；小華 T0+4 秒同步。
- **輸入**：T0+5 秒小華送第 2 手欄 2、原棋局、新 UUID，首讀後才同步。
- **觀測通道**：HTTP、savedGame、之後的 sync
- **預期輸出**：409 GAME_PAUSED，之後同步呈 paused。
- **必須不變**：一手盤、in_progress。
- **預期 Red**：保存第 2 手。
- **需求依據**：FR-005、FR-009、US2-2

#### BE-16 房碼不能接管席位

- **類型**：TDD Slice
- **介面／seam**：B1 `POST /api/online/rooms/join`、B3 `POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止訪客以房碼接管原玩家席位。
- **前置條件**：Fixture「期限差 HTTP」。
- **輸入**：T0+27 秒小美拿原碼加入，再帶自己憑證以原 roomId 同步。
- **觀測通道**：兩份回應
- **預期輸出**：409 ROOM_FULL、403 ROOM_FORBIDDEN，皆無房內快照。
- **必須不變**：無，拒絕回應無房內值。
- **預期 Red**：回傳原玩家的席位。
- **需求依據**：FR-002、FR-011、FR-016、US2-3

#### BE-17 重啟保留席位與期限

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/sync`、D3 members
- **意圖**：防止服務重啟重設原席期限。
- **前置條件**：Fixture「期限差 HTTP」。
- **輸入**：同容器重啟，獨立組 T0+29.999999 秒及 T0+30 秒小明首次同步。
- **觀測通道**：HTTP 及 members
- **預期輸出**：期限前 200、playing、canAct=true、輪小華；到期組 200、finished、canAct=false、timeout 小華勝。
- **必須不變**：兩組同席及一手盤，到期組小明在線 T0。
- **預期 Red**：到期仍恢復行棋。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3、US2-4

#### BE-18 到期後先等待有效暫離席

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止對手仍暫離時過早判勝。
- **前置條件**：Fixture「期限差 HTTP」。
- **輸入**：T0+31 秒小明同步；獨立組之後由小華立即同步或小明在 T0+56 秒同步。
- **觀測通道**：三種 HTTP 快照
- **預期輸出**：首次 paused、canAct=false；後續有效返回時小華 timeout 獲勝，雙到期時 void。
- **必須不變**：原房、原棋局、一手盤。
- **預期 Red**：第一次就出現勝方。
- **需求依據**：FR-010、US2-4

#### BE-19 逾期落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`、D2 savedGame
- **意圖**：防止 HTTP 放行逾期輪值者的棋步。
- **前置條件**：Fixture「HTTP 一手盤」；小明 T0+4、8、12、16、20、24、26 秒同步。
- **輸入**：T0+30 秒小華送原局第 2 手欄 2、新 UUID。
- **觀測通道**：HTTP 後立即 savedGame
- **預期輸出**：403 RECONNECT_EXPIRED，timeout 小明勝已保存。
- **必須不變**：一手盤。
- **預期 Red**：拒絕但首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-20 在線玩家落子先遇終局

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`、D2 savedGame
- **意圖**：防止 HTTP 在對手逾期時仍接收新棋。
- **前置條件**：Fixture「期限差 HTTP」。
- **輸入**：T0+30 秒小華送原局第 2 手欄 2、新 UUID。
- **觀測通道**：HTTP 後立即 savedGame
- **預期輸出**：409 GAME_FINISHED，timeout 小華勝。
- **必須不變**：一手盤。
- **預期 Red**：HTTP 接受第 2 手。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-21 到期離開拒絕

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/leave`、D2 savedGame
- **意圖**：防止 HTTP 接受逾期者的離場認輸。
- **前置條件**：Fixture「期限差 HTTP」。
- **輸入**：T0+30 秒小明帶原 Bearer、新 UUID 離開。
- **觀測通道**：HTTP 後立即 savedGame
- **預期輸出**：403 RECONNECT_EXPIRED，已保存 timeout、小華勝。
- **必須不變**：一手盤。
- **預期 Red**：離開被判 resignation。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-22 在線者離開保留既定逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/leave`、D2 savedGame、members
- **意圖**：防止離場覆蓋已生效的逾時裁定。
- **前置條件**：Fixture「期限差 HTTP」。
- **輸入**：T0+30 秒小華以原 Bearer、新 UUID 離開。
- **觀測通道**：HTTP 後立即 savedGame、members
- **預期輸出**：200，保存 timeout、小華勝，且小華席位釋出。
- **必須不變**：一手盤。
- **預期 Red**：裁定 resignation，小明勝。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### FE-06 斷線重整與裁定

- **類型**：Acceptance Journey
- **介面／seam**：F3 F2 等待重連、原頁重整、終局
- **意圖**：驗證兩個獨立頁面的完整使用流程。
- **前置條件**：Fixture「瀏覽器一手盤」；返回與逾期各自建獨立棋局。
- **輸入**：
  1. 先手 P 成功同步後隔離 P 連線，後手 Q 保持前景同步。
  2. P 最後在線滿 5 秒時觀察 Q，並嘗試下欄 2。
  3. 返回組在 P 最後在線滿 30 秒前恢復連線並重整 P 原頁；逾期組在滿 30 秒後才恢復並重整。
- **觀測通道**：兩頁棋盤、房碼、席位、回合提示與欄控制。
- **預期輸出**：
  1. Q 看到已確認一手。
  2. Q 顯示「等待重連」、停用欄，手數仍是 1。
  3. 返回組兩頁同席、同盤且只有 Q 可走；逾期組兩頁顯示 Q 因對手重連逾時獲勝且棋盤鎖住。
- **必須不變**：雙組各自一手盤與原房碼。
- **預期 Red**：逾期重整後又能落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-07 主動離開可見認輸

- **類型**：TDD Slice
- **介面／seam**：F3 離開房間
- **意圖**：防止對手認輸後畫面仍能落子。
- **前置條件**：Fixture「瀏覽器一手盤」。
- **輸入**：小明按「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁面及控制項
- **預期輸出**：顯示「小華獲勝。小明已認輸」，欄位不可操作。
- **必須不變**：原一手盤。
- **預期 Red**：小華仍能落子。
- **需求依據**：FR-008、US2-1


### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：FE-08。

#### BE-23 並發訊息與重送序號

- **類型**：TDD Slice
- **介面／seam**：B4 D4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、D2 savedGame
- **意圖**：防止同一發送重送後重複占用序號。
- **前置條件**：Fixture「HTTP 一手盤」。
- **輸入**：小明同時送兩份「你好」和同 UUID；小華用新 UUID 同時送「好棋」；兩席讀取，重啟同庫再讀。
- **觀測通道**：收據、GET、savedGame
- **預期輸出**：兩則不同序號 1、2 且依收據順序、原暱稱與內容；小明兩份收據相同，重啟後讀回相同清單。
- **必須不變**：一手棋與 in_progress。
- **預期 Red**：收到三則或重啟後換序。
- **需求依據**：FR-012、FR-015、FR-016、SC-004、SC-005、US3-1

#### BE-24 字數與空白

- **類型**：TDD Slice
- **介面／seam**：B4 D4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止錯用 UTF-16 單元計算字數。
- **前置條件**：Fixture「HTTP 雙席房」，各組獨立。
- **輸入**：小明各送 99、100、101 個「😀」或兩個空格。
- **觀測通道**：HTTP POST、GET
- **預期輸出**：前兩組 200 且各一筆原文；後兩組 400 MESSAGE_TOO_LONG、400 MESSAGE_BLANK。
- **必須不變**：拒絕組空清單。
- **預期 Red**：100 個 Unicode 碼位遭拒。
- **需求依據**：FR-012、FR-013、US3-2

#### BE-25 房外者讀寫隔離

- **類型**：TDD Slice
- **介面／seam**：B4 D4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客越權讀寫。
- **前置條件**：Fixture「HTTP 一手盤」，小明先送「你好」。
- **輸入**：小美以自己 Bearer 嘗試讀取及送「闖入」。
- **觀測通道**：訪客回應及小華 GET
- **預期輸出**：均 403 ROOM_FORBIDDEN，不含快照或訊息。
- **必須不變**：小華仍只見小明「你好」。
- **預期 Red**：房外讀到原文或新增訊息。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-26 過期發送拒絕仍裁定

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、D2 savedGame、D3 members
- **意圖**：防止到期者發送被拒後漏存應有裁定。
- **前置條件**：Fixture「期限差 HTTP」。
- **輸入**：T0+30 秒小明原憑證、新 UUID 送「你好」。目標請求與首讀之間不發其他玩家請求。
- **觀測通道**：POST 後立即 savedGame、members，再由小華 GET
- **預期輸出**：403 RECONNECT_EXPIRED；timeout 小華勝已保存，訊息空。
- **必須不變**：一手盤與原在線時間。
- **預期 Red**：拒絕但首讀仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-27 在線發送不延後裁定

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、D2 savedGame、D3 members
- **意圖**：防止發送成功時延後逾時裁定。
- **前置條件**：Fixture「期限差 HTTP」。
- **輸入**：T0+30 秒小華原憑證、新 UUID 送「你好」。目標請求與首讀之間不發其他玩家請求。
- **觀測通道**：POST 後立即 savedGame、members，再由小華 GET
- **預期輸出**：200、保存 timeout 小華勝；訊息恰為小華「你好」。
- **必須不變**：一手盤與兩席在線時間。
- **預期 Red**：聊天成功但尚未保存逾時。
- **需求依據**：FR-010、FR-012、FR-015、US2-4、US3-1

#### BE-28 暫離尚有效發送不算返回

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、D2 savedGame、D3 members
- **意圖**：防止暫離者以發送訊息代替返回。
- **前置條件**：Fixture「期限差 HTTP」。
- **輸入**：T0+31 秒小華以原憑證、新 UUID 送「待會見」。目標請求與首讀之間不發其他玩家請求。
- **觀測通道**：POST 後立即 savedGame、members，再由小華 GET
- **預期輸出**：200、room.status=paused；保存 in_progress、無勝方；恰一條「待會見」。
- **必須不變**：一手盤與原在線時間。
- **預期 Red**：小華在線更新或誤獲勝。
- **需求依據**：FR-010、FR-012、US2-4

#### BE-29 雙到期發送拒絕並作廢

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`、D2 savedGame、D3 members
- **意圖**：防止雙逾期的發送拒絕漏存作廢。
- **前置條件**：Fixture「期限差 HTTP」。
- **輸入**：T0+56 秒小華原憑證、新 UUID 送「你好」。目標請求與首讀之間不發其他玩家請求。
- **觀測通道**：POST 後立即 savedGame、members
- **預期輸出**：403 RECONNECT_EXPIRED；保存 void 且無勝方。
- **必須不變**：一手盤與原在線時間。
- **預期 Red**：拒絕但仍 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-30 讀訊息不續期

- **類型**：TDD Slice
- **介面／seam**：B4 `GET /api/online/rooms/{roomId}/messages`、D3 members、D2 savedGame
- **意圖**：防止唯讀聊天室更新在線期限。
- **前置條件**：Fixture「HTTP 一手盤」，小明 T0 送「你好」。
- **輸入**：小華 T0+4 秒讀取，隨即唯讀棋局與在線。
- **觀測通道**：GET、members、savedGame
- **預期輸出**：200、只一則小明「你好」。
- **必須不變**：在線仍 T0、一手盤及 in_progress。
- **預期 Red**：小華在線時間更新。
- **需求依據**：FR-010、FR-012、FR-015、US3-1

#### FE-08 同房聊天與重整

- **類型**：Acceptance Journey
- **介面／seam**：F4 F3 聊天、第三頁、原頁重整
- **意圖**：驗證兩個獨立頁面的完整使用流程。
- **前置條件**：Fixture「瀏覽器一手盤」，小美用獨立頁。
- **輸入**：
  1. 小明送「你好」；小華看見後送「好棋」。
  2. 小明重整原頁，等待恢復原席。
  3. 小美使用分享房碼嘗試加入滿房並查看聊天。
- **觀測通道**：三頁可見訊息、暱稱、棋盤與房間。
- **預期輸出**：
  1. 兩頁恰好依小明「你好」、小華「好棋」排序。
  2. 重整後同房同席且清單未缺失或換序。
  3. 小美頁零則該房訊息，沒有可操作的聊天室。
- **必須不變**：原棋盤與回合保持。
- **預期 Red**：重整後少一筆，或小美看見聊天。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-09 畫面純文字

- **類型**：TDD Slice
- **介面／seam**：F4 聊天清單
- **意圖**：防止聊天將標記解讀為格式。
- **前置條件**：Fixture「瀏覽器一手盤」。
- **輸入**：小明送 `<b>將軍</b>`。
- **觀測通道**：小華清單文字及該訊息元素
- **預期輸出**：整段顯示 `<b>將軍</b>`，無內容生成的 b 元素。
- **必須不變**：手數與回合。
- **預期 Red**：只顯示粗體「將軍」。
- **需求依據**：FR-012、FR-014、US3-3

#### FE-10 無效訊息回饋

- **類型**：TDD Slice
- **介面／seam**：F4 聊天輸入
- **意圖**：防止無效聊天顯示為已送出。
- **前置條件**：Fixture「瀏覽器一手盤」；先送「你好」。
- **輸入**：小華分案送兩空格或 101 個「好」。
- **觀測通道**：提示、草稿、兩頁清單
- **預期輸出**：「請輸入訊息」或「訊息最多 100 字」；保留草稿。
- **必須不變**：僅原一則。
- **預期 Red**：清單多出無效訊息。
- **需求依據**：FR-013、US3-2



## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 落子確認後 2 秒內呈現該手及回合 | NFR 驗證 | NV-01 | 真服務雙前景頁，逐次比對。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DS-01、BE-01、BE-02、FE-01 |
| FR-002 | US1、US2 | DS-02、BE-02、BE-12、BE-16、FE-05 |
| FR-003 | US1 | DS-03、BE-03、FE-01 |
| FR-004 | US1 | DS-04、BE-04、FE-02、FE-01 |
| FR-005 | US1、US2 | DS-04、DS-05、DS-08、DS-09、DS-10、DS-11、BE-04、BE-05、BE-06、BE-07、BE-09、BE-11、BE-15、BE-19、BE-20、FE-01 |
| FR-006 | US1 | DS-05、BE-08、BE-10、BE-11、FE-01 |
| FR-007 | US1 | DS-06、BE-12、FE-05 |
| FR-008 | US2 | DS-17、DS-18、DS-19、DS-20、DS-21、BE-21、BE-22、FE-07 |
| FR-009 | US2 | DS-12、BE-15、FE-06 |
| FR-010 | US2、US3 | DS-07、DS-08、DS-09、DS-10、DS-11、DS-13、DS-14、DS-15、DS-16、DS-17、DS-18、DS-19、DS-20、DS-21、DS-22、BE-14、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-26、BE-27、BE-28、BE-29、BE-30、FE-06 |
| FR-011 | US2 | DS-13、BE-14、BE-16、BE-17、FE-06 |
| FR-012 | US3 | BE-23、BE-24、BE-26、BE-27、BE-28、BE-30、FE-09、FE-08 |
| FR-013 | US3 | BE-24、BE-25、FE-10、FE-08 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DS-01、DS-05、DS-07、DS-13、DS-15、DS-22、BE-08、BE-10、BE-14、BE-17、BE-23、BE-27、BE-30、FE-06、FE-08 |
| FR-016 | US1、US2、US3 | DS-01、DS-02、DS-03、DS-04、DS-05、DS-06、DS-08、DS-09、DS-10、DS-11、DS-16、DS-17、DS-18、DS-19、DS-20、DS-21、BE-01、BE-02、BE-03、BE-11、BE-12、BE-13、BE-16、BE-19、BE-21、BE-22、BE-23、BE-25、BE-26、BE-29 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | DS-04 |
| SC-004 | US2、US3 | BE-17、BE-23、FE-06、FE-08 |
| SC-005 | US3 | BE-23、BE-25、FE-08 |

- FR-017、FR-018、NFR-001、SC-002 僅由瀏覽器驗證，因為模式入口、樣式、回合可見與更新時間依賴實際畫面。
- FR-016、SC-003 的重送與競爭由後端與 MySQL 驗證，瀏覽器停用按鈕和輪詢難以安排重疊交易。US1-5 的非法落子亦由後端驗證具體拒絕分支，正常畫面先停用相關操作。

## 風險與未涵蓋

- **裁定寫入者**：HTTP 的 online context 可能有排程搶先處理。首讀可證明已保存，不能單獨歸因。DS-08～DS-22 提供無排程 Store 交易證據，仍無 HTTP 排程隔離或寫入來源證據。BE-26～BE-29 無等價公開發訊息交易入口且 BE-29 雙逾期後缺少可用的唯讀訊息觀測，不能證明被拒時未落下隱藏訊息。
- **等待保存**：savedGame 只回遊戲結果與棋步，members 回在線時間。DS-10 能驗證仍無勝方及未續期；缺少獨立房間狀態首讀，不能歸因 paused 的保存。BE-15、BE-18、FE-06 驗證可見等待。
- **實作與故障控制**：參考只有摘錄、尚未執行確認時鐘及先手接線。未涵蓋所有交易寫入故障注入點或可重現的跨程序交錯。
- **既有模式與量測**：未核對人機策略的個別選欄及先手機率分布；2 秒量測限本機兩前景頁、無額外網路延遲，未涵蓋廣域網路與背景降頻。
