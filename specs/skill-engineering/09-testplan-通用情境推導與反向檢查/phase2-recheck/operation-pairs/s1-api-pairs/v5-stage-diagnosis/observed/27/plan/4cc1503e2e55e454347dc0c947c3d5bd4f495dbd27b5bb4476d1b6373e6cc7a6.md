# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/spec.md`、`specs/001-connect-four-online/plan.md`、`specs/001-connect-four-online/contracts/openapi.yaml`、`specs/001-connect-four-online/data/data-model.dbml`、`specs/001-connect-four-online/ui/plan.md`、`specs/001-connect-four-online/research.md` §2～4、`specs/001-connect-four-online/techstack.md`。
- **不納入**：
  - 對戰技能。使用者排除這項玩法。
  - 公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。依 spec.md「Out of Scope」排除。
  - 所有 FR、NFR 與 SC 已對應案例。個別斷言限制見「風險與未涵蓋」。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先驗房、座位、棋步及同步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 重用合法雙席與已確認棋步。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 先有房及當前盤；重啟之後再驗延續訊息。 |

- 依賴排序為建房及對局、原身分續局、房內聊天。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | specs/001-connect-four-online/ui/plan.md §3.3 O1、O5、§4–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | specs/001-connect-four-online/ui/plan.md §3.3 O2、§4–5 | US1～US2 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | specs/001-connect-four-online/ui/plan.md §3.3 O3、§4–5 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | specs/001-connect-four-online/ui/plan.md §3.3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | specs/001-connect-four-online/contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | specs/001-connect-four-online/contracts/openapi.yaml playMove | US1～US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | specs/001-connect-four-online/contracts/openapi.yaml syncRoom、leaveRoom | US1～US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | specs/001-connect-four-online/contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | specs/001-connect-four-online/data/data-model.dbml D1 房間、席位與操作結果 | US1～US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | specs/001-connect-four-online/data/data-model.dbml D2 棋局、落子與裁定 | US1～US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | specs/001-connect-four-online/data/data-model.dbml D3 最後在線與重連期限 | US2～US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | specs/001-connect-four-online/data/data-model.dbml D4 訊息恢復及排序 | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1～B4、D1～D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1～F4 | Playwright Chromium（雙頁、畫面及回應順序）；Node test runner（狀態層可用時） | `npm --prefix connect-four/frontend run test:e2e`、`npm --prefix connect-four/frontend test` |

- 斷言依系統介面對應的合約、資料設計與畫面規劃。測試命令依 techstack.md 和 research.md §4。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 建／加入／準備 `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、同一席收據、唯一開局 | 畫面與資料庫背景調度 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 授權、棋盤及錯誤碼、收據重送 | 等候已被背景評估時的裁定歸因、使用者畫面 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 原憑證續局、離房、狀態與 HTTP 映射 | 可能受背景評估干擾；同步會更新在線或裁定 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 成員權限、長度、原文字及持久序號；GET 只讀訊息 | 背景處理存在時，POST 終局保存的獨立歸因 |
| OnlineRoomStore.registerRoom / joinRoom / ready / members | D1 | 房、席、開局及真 MySQL 保存 | HTTP 認證轉換和畫面 |
| OnlineRoomStore.play / moves / savedGame | D2 | 棋步及裁定是否提交、首次讀回是否一致 | HTTP 請求格式和畫面 |
| OnlineRoomStore.sync / leave / assessRooms | D2、D3 | 原身分與時間資格、期限下的資料層交易 | HTTP 授權接線、排程實際呼叫頻率 |

### 前端畫面測試

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 首頁模式、房間及棋盤 | F1、F2 | 原位、手數、狀態合併、禁用、模式與畫面樣式 | 伺服器內部寫入者 |
| 原頁重整、斷線、離房與聊天室 | F3、F4 | 續局、認輸、期限提示、訊息與文字渲染 | 命令回應前的獨立保存歸因 |

- 後端路由依 `specs/001-connect-four-online/contracts/openapi.yaml` 待建，最早於各案例首次驗證後供其他案例使用。Store 方法依 `specs/001-connect-four-online/research.md` §3 及 `reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt`。作用僅依規格斷言；Store 的唯讀公開讀取已見 SELECT，尚無運行驗證。

- 候選來源為 plan.md「系統介面盤點」、OpenAPI 的 B1～B4、research.md §2～4，以及 `reference/connect-four/backend/src/main/java/tw/connectfour/{controller,service,domain,persistence}` 的參考宣告。以同房、同身分和同一已提交效果比較，宣告只能證明可規劃的呼叫形狀。
- 席位、棋步及裁定首讀用 `members(roomId)`、`moves(gameId)`、`savedGame(roomId)`。它們只讀已保存的指定欄位，不執行原命令。GET messages 可獨立讀訊息，但讀不到房間或棋局的保存結果。POST sync、UI 輪詢和定時處理可能另行保存裁定，不能當成命令歸因的首讀。各項比較與斷言見「風險與未涵蓋」。

## 測試資料與環境

### 環境

- **隔離資料庫、時鐘**。每案用全新 MySQL 8.4 `connect_four_test`，先完成 Flyway；初值 T0=2026-12-13T00:00:00Z，T+n 為業務時間增加 n 秒。日期精確至 DBML 允許的微秒。依 `specs/001-connect-four-online/research.md` §3～4 和 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java` 的測試容器、可保留資料庫的 HTTP 重啟、可控 Clock 與先手來源。HTTP 測試由該環境分配服務埠，雙頁用隔離 8194/5194。先手小明，明列例外者除外。
- **背景隔離**。Store 案建好隔離資料庫並完成遷移，關閉 online HTTP context 後才以該容器 JDBC 連線來源建構獨立 OnlineRoomStore。從建立對局前提到首次唯讀觀測，沒有 HTTP context、排程、其他玩家或非目標寫入。HTTP 狀態案保留排程並明示歸因限制。
- **輸入資料**。HTTP 憑證取各獨立分頁原生成值，重送沿用原值。Store 的小明、小華、小美 ID 為測試輸入 UUID 00000000-0000-4000-8000-000000000101、00000000-0000-4000-8000-000000000102、00000000-0000-4000-8000-000000000103，房 ID 為同前綴尾碼 104。Store 各人 32 bytes 雜湊測試值分別為 0x11、0x22、0x33 重複 32 次；只在該公開邊界使用。應用產生的房碼、棋局或成員 ID 取建立成功回應。
- **獨立頁面**。兩位玩家與房外訪客各開獨立 Chromium 情境。同步效能案兩頁均前景、連線且無額外網路延遲。時間量測使用同一單調時間來源，從發起者成功落子回應起算，觀察對手 UI 更新。逾時畫面案才以可控時鐘替代實際等待。
- **欄序列**。每次先手小明，以第 i 項欄值、turnNumber=i、原 game.id 組成 POST moves 請求，operationId 為環境 UUID 前綴與尾碼 200+i；奇數小明、偶數小華，照 7 欄 6 列重力，列從底往上。除指定續局或延遲案，保持 T0。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席房 | 小明 K7M4PX | 用 DB-01 的 registerRoom 入參於新容器建立 | US1 DB-01 之後 |
| Store 雙席等候房 | 小明、小華同房 | 由 Store 單席房用 DB-02 的 joinRoom 入參 | US1 DB-02 之後 |
| Store 開局 | 兩席準備、小明先手 | 由 Store 雙席等候房，用 DB-03 的兩次 ready 原參數 | US1 DB-03 之後 |
| Store 一手棋局 | 小明已下欄 1、小華第 2 手 | 由 Store 開局用 DB-04 的 play 入參 | US1 DB-04 之後 |
| Store 兩手棋局 | 欄 1、2 各一手，小明第 3 手 | 由 Store 一手棋局讓小華用原雜湊、原 roomId/gameId、操作 00000000-0000-4000-8000-000000000006、摘要 06 重複 32 bytes，T0 下第 2 手欄 2 | US1 DB-04 之後 |
| HTTP 單席房 | 小明已建房 | POST /api/online/rooms：`{"operationId":"00000000-0000-4000-8000-000000000001","nickname":"小明"}` | US1 BE-01 之後 |
| HTTP 雙席等候房 | 小明、小華都在房內 | 在單席房小華送 POST /api/online/rooms/join：`{"operationId":"00000000-0000-4000-8000-000000000002","code":<建房回應的 room.code>,"nickname":"小華"}` | US1 BE-02 之後 |
| HTTP 開局 | 小明先手，空棋盤 | 在雙席房依序由小明、小華送 POST /api/online/rooms/{roomId}/ready：`{"operationId":"00000000-0000-4000-8000-000000000003"}`、`{"operationId":"00000000-0000-4000-8000-000000000004"}` | US1 BE-05 之後 |
| HTTP 一手棋局 | 小明欄 1 已確認 | HTTP 開局，小明送 POST /api/online/rooms/{roomId}/moves：`{"operationId":"00000000-0000-4000-8000-000000000005","gameId":<開局回應的 game.id>,"turnNumber":1,"columnNumber":1}` | US1 BE-07 之後 |
| HTTP 六手滿欄 | 六枚交替在欄 1 | HTTP 開局，依環境「欄序列」送 1,1,1,1,1,1 | US1 BE-07 之後 |
| HTTP 六手待直勝 | 小明下一手可直連四 | HTTP 開局，依「欄序列」送 1,2,1,2,1,2 | US1 BE-07 之後 |
| HTTP 七手直連四 | 小明勝 | HTTP 開局依「欄序列」送 1,2,1,2,1,2,1 | US1 BE-07 之後 |
| 雙頁開局 | 小明、小華各有原頁並準備 | 各開線上雙人，小明輸入小明並「建立房間」，小華輸入小華及該房碼並「加入房間」，雙方各按「準備」 | US1 FE-01 之後 |
| HTTP 兩則訊息房 | 一手棋局與序號 1、2 | 在 HTTP 一手棋局依序小明、小華送 POST /api/online/rooms/{roomId}/messages：`{"operationId":"00000000-0000-4000-8000-000000000020","messageText":"你好"}`、`{"operationId":"00000000-0000-4000-8000-000000000021","messageText":"換你"}` | US3 BE-28 之後 |

**驗算**：BE-16～BE-18 逐手驗算 7 欄 × 6 列重力、首次連四與滿盤。BE-30 的字串有 101 個「好」。BE-31 的字串有 100 個「😀」，每個字元為一個 Unicode 碼位。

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

- 同、等於、維持、保留表示欄位或指定狀態逐值相等。恰有和只出現一次表示指定集合與數量完全相等；有序棋步、盤陣列、訊息及列出的字串按原順序逐項逐碼位比對。非空表示字串至少一碼位；空值為 null，空集合為零元素。「不含」指整個回應不得出現所指訊息內容。「仍可操作」以可用按鈕或契約資格成立判定。「≤2 秒」用不大於 2000 ms 的時間差。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證。

#### DB-01 直接建房保存房主席位

- **類型**： TDD Slice
- **介面／seam**： D1／OnlineRoomStore.registerRoom、members
- **意圖**： 防止下列可觀察錯誤：Admission 成功但唯讀席位為空。
- **前置條件**： 環境「隔離資料庫、時鐘」
- **輸入**： 以公開 registerRoom 送入測試輸入的房 ID、房碼 K7M4PX、小明 ID、暱稱小明、小明雜湊、操作 00000000-0000-4000-8000-000000000001、摘要 01 重複 32 bytes、T0。
- **觀測通道**： `OnlineRoomStore.members(roomId)` 首讀及 Admission。
- **預期輸出**： Admission 的 roomId、memberId 等於輸入；唯讀席位恰有小明，未準備。
- **必須不變**： 無。起始房未建立。
- **預期 Red**： Admission 成功但唯讀席位為空。
- **需求依據**： FR-001、FR-015

#### DB-02 直接加入原房保存第二席

- **類型**： TDD Slice
- **介面／seam**： D1／OnlineRoomStore.joinRoom、members
- **意圖**： 防止下列可觀察錯誤：加入成功但唯讀只有小明。
- **前置條件**： Fixture「Store 單席房」
- **輸入**： 公開 joinRoom 送入已建房碼 K7M4PX、小華 ID、小華、小華雜湊、操作 00000000-0000-4000-8000-000000000002、摘要 02 重複 32 bytes、T0。
- **觀測通道**： `OnlineRoomStore.members(roomId)` 首讀及 Admission。
- **預期輸出**： 入同一 roomId；恰有小明及小華，席位相異。
- **必須不變**： 小明 ID、席位及準備旗標。
- **預期 Red**： 加入成功但唯讀只有小明。
- **需求依據**： FR-001、FR-015

#### DB-03 直接準備保存唯一棋局

- **類型**： TDD Slice
- **介面／seam**： D1、D2／OnlineRoomStore.ready、savedGame
- **意圖**： 防止下列可觀察錯誤：兩人準備後，重送改變已保存棋局識別。
- **前置條件**： Fixture「Store 雙席等候房」
- **輸入**： 小明與小華各依序以其原雜湊及房 ID 呼叫 ready，操作 00000000-0000-4000-8000-000000000003、00000000-0000-4000-8000-000000000004，對應摘要 03、04 各重複 32 bytes，T0、先手小明。首次收到第二筆後重送該筆。
- **觀測通道**： `OnlineRoomStore.savedGame(roomId)` 首讀及三次回傳。
- **預期輸出**： 第一筆沒有棋局；第二次及重送是同一棋局；唯讀局的先手為小明、空棋步。
- **必須不變**： 房 ID、兩席身分。
- **預期 Red**： 兩人準備後，重送改變已保存棋局識別。
- **需求依據**： FR-003、FR-015、FR-016

#### DB-04 直接落子保存已確認棋步

- **類型**： TDD Slice
- **介面／seam**： D2／OnlineRoomStore.play、moves、savedGame
- **意圖**： 防止下列可觀察錯誤：回傳有合法棋步但讀回空序列。
- **前置條件**： Fixture「Store 開局」
- **輸入**： 用原小明雜湊、房與棋局 ID、操作 00000000-0000-4000-8000-000000000005、摘要 05 重複 32 bytes，T0 送第 1 手欄 1。
- **觀測通道**： `OnlineRoomStore.moves(gameId)` 和 `OnlineRoomStore.savedGame(roomId)`，於回傳後首讀。
- **預期輸出**： 恰有第 1 手欄 1，result=in_progress，勝方空。
- **必須不變**： 棋局 ID 及小明為先手。
- **預期 Red**： 回傳有合法棋步但讀回空序列。
- **需求依據**： FR-005、FR-015

#### BE-01 建房取得系統房碼

- **類型**： TDD Slice
- **介面／seam**： B1／POST /api/online/rooms
- **意圖**： 防止下列可觀察錯誤：201 卻沒有可用房碼。
- **前置條件**： 環境「隔離資料庫、時鐘」
- **輸入**： 小明原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000001","nickname":"小明"}`。
- **觀測通道**： HTTP 回應。
- **預期輸出**： 201，房碼非空；一席小明、room.youMemberId 為小明，status=waiting。
- **必須不變**： 無。起始房未建立。
- **預期 Red**： 201 卻沒有可用房碼。
- **需求依據**： FR-001、US1-1

#### BE-02 加入只分配剩餘席位

- **類型**： TDD Slice
- **介面／seam**： B1／POST /api/online/rooms/join
- **意圖**： 防止下列可觀察錯誤：201 但小華被指派到小明的席位。
- **前置條件**： Fixture「HTTP 單席房」
- **輸入**： 小華原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000002","code":<建房回應的 room.code>,"nickname":"小華"}`。
- **觀測通道**： HTTP 回應。
- **預期輸出**： 201，room.id、room.code 與建房回應相同；room.youMemberId 是新增小華；兩席顏色不同。
- **必須不變**： 小明的席位與識別。
- **預期 Red**： 201 但小華被指派到小明的席位。
- **需求依據**： FR-001、FR-002、US1-1

#### BE-03 同一空席只准入一人

- **類型**： TDD Slice
- **介面／seam**： B1／POST /api/online/rooms/join
- **意圖**： 防止下列可觀察錯誤：兩人都得到 201。
- **前置條件**： Fixture「HTTP 單席房」
- **輸入**： 小華與小美準備好同時發送 `{"operationId":"00000000-0000-4000-8000-000000000002","code":<建房回應的 room.code>,"nickname":"小華"}`、`{"operationId":"00000000-0000-4000-8000-000000000008","code":<建房回應的 room.code>,"nickname":"小美"}`。
- **觀測通道**： 兩個 HTTP 回應。
- **預期輸出**： 狀態集合恰為 201 和 409；409 code=ROOM_FULL；成功回應僅兩席。
- **必須不變**： 小明原席與 ID。
- **預期 Red**： 兩人都得到 201。
- **需求依據**： FR-002、FR-016、US1-2

#### BE-04 加入重送保留原收據

- **類型**： TDD Slice
- **介面／seam**： B1／POST /api/online/rooms/join
- **意圖**： 防止下列可觀察錯誤：第二次 409 ALREADY_JOINED。
- **前置條件**： Fixture「HTTP 單席房」
- **輸入**： 小華送 `{"operationId":"00000000-0000-4000-8000-000000000002","code":<建房回應的 room.code>,"nickname":"小華"}`，保留首次伺服器結果並以同憑證原樣重送。
- **觀測通道**： 兩個 HTTP 回應。
- **預期輸出**： 兩次 201，receipt 完全相同；小華只佔一席。
- **必須不變**： 小明席位。
- **預期 Red**： 第二次 409 ALREADY_JOINED。
- **需求依據**： FR-016

#### BE-05 雙方準備只啟動一局

- **類型**： TDD Slice
- **介面／seam**： B1／POST /api/online/rooms/{roomId}/ready
- **意圖**： 防止下列可觀察錯誤：重送產生不同 game.id。
- **前置條件**： Fixture「HTTP 雙席等候房」
- **輸入**： 小明先送 `{"operationId":"00000000-0000-4000-8000-000000000003"}`，確認後小華送 `{"operationId":"00000000-0000-4000-8000-000000000004"}` 並重送同操作。兩組時鐘與席位不變，先手來源分別指定小明、小華。
- **觀測通道**： 三次 HTTP 回應。
- **預期輸出**： 第一個 200 一人準備、game=null；後兩個 200 且 game.id 相同、moveCount=0、6×7 空盤、firstMemberId 和 currentMemberId 為本次指定原玩家；重送 receipt 相等。
- **必須不變**： 兩席 ID。
- **預期 Red**： 重送產生不同 game.id。
- **需求依據**： FR-003、FR-016、US1-3

#### BE-06 同房同步取回已確認開局

- **類型**： TDD Slice
- **介面／seam**： B3／POST /api/online/rooms/{roomId}/sync
- **意圖**： 防止下列可觀察錯誤：第二頁讀到不同棋局。
- **前置條件**： Fixture「HTTP 開局」
- **輸入**： 小明與小華各用原憑證同步。
- **觀測通道**： 兩次 HTTP 快照。
- **預期輸出**： 兩次 200，最新 game.id、board、moveCount、currentMemberId 一致，各自 youMemberId 等於原席。
- **必須不變**： 開局棋局及房識別。
- **預期 Red**： 第二頁讀到不同棋局。
- **需求依據**： FR-003、FR-004、FR-015、US1-3

#### BE-07 合法落子依重力及輪替更新

- **類型**： TDD Slice
- **介面／seam**： B2、B3／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync
- **意圖**： 防止已確認的合法落子回傳和保存不同。
- **前置條件**： Fixture「HTTP 開局」
- **輸入**： 小明送 `{"operationId":"00000000-0000-4000-8000-000000000005","gameId":<開局回應的 game.id>,"turnNumber":1,"columnNumber":1}`。收到成功先唯讀保存，再由小華同步。
- **觀測通道**： 落子回應、`OnlineRoomStore.savedGame(roomId)` 首讀、小華隨後的同步快照。
- **預期輸出**： 200；底列欄 1 為小明棋色，moveCount=1，turnNumber=2，currentMemberId 為小華；保存恰有第 1 手欄 1，小華快照同盤與回合。
- **必須不變**： 其餘 41 格空；原局 ID。
- **預期 Red**： 200 快照有欄 1 底格棋子，savedGame 首讀的棋步卻為空。
- **需求依據**： FR-004、FR-005、US1-4

#### BE-08 同一手同時重送只提交一次

- **類型**： TDD Slice
- **介面／seam**： B2、B3、D2／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.moves(gameId)
- **意圖**： 防止下列可觀察錯誤：兩收據看似相同卻保存兩筆棋步。
- **前置條件**： Fixture「HTTP 開局」
- **輸入**： 小明同憑證並送兩份 `{"operationId":"00000000-0000-4000-8000-000000000005","gameId":<開局回應的 game.id>,"turnNumber":1,"columnNumber":1}`；收到兩次回應後先唯讀同局棋步，然後才由小華同步。
- **觀測通道**： 兩回應、`OnlineRoomStore.moves(gameId)` 首讀及後續小華快照。
- **預期輸出**： 兩次 200、相同原 receipt；只有第 1 手欄 1，moveCount=1，下一輪為小華。
- **必須不變**： 原局識別與其餘空格。
- **預期 Red**： 兩收據看似相同卻保存兩筆棋步。
- **需求依據**： FR-016、SC-003

#### BE-09 相同操作識別拒絕更換輸入

- **類型**： TDD Slice
- **介面／seam**： B2／POST /api/online/rooms/{roomId}/moves
- **意圖**： 防止下列可觀察錯誤：接受修改並寫入欄 2。
- **前置條件**： Fixture「HTTP 一手棋局」
- **輸入**： 小明以同操作識別與遊戲再次送 `{"operationId":"00000000-0000-4000-8000-000000000005","gameId":<開局回應的 game.id>,"turnNumber":1,"columnNumber":2}`。
- **觀測通道**： HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 唯讀。
- **預期輸出**： 409 OPERATION_CONFLICT。
- **必須不變**： 棋局識別、原棋步、手數與結果維持基準快照。
- **預期 Red**： 接受修改並寫入欄 2。
- **需求依據**： FR-016

#### BE-10 錯誤玩家被拒絕

- **類型**： TDD Slice
- **介面／seam**： B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止下列可觀察錯誤：200 且小華下了第一手。
- **前置條件**： Fixture「HTTP 開局」
- **輸入**： 小華送 `{"operationId":"00000000-0000-4000-8000-000000000011","gameId":<開局回應的 game.id>,"turnNumber":1,"columnNumber":1}`。
- **觀測通道**： HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首讀。
- **預期輸出**： 409 WRONG_TURN。
- **必須不變**： 棋局識別、原棋步、手數與結果維持基準快照。
- **預期 Red**： 200 且小華下了第一手。
- **需求依據**： FR-005、US1-5

#### BE-11 舊手數被拒絕

- **類型**： TDD Slice
- **介面／seam**： B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止下列可觀察錯誤：接受舊手數。
- **前置條件**： Fixture「HTTP 一手棋局」
- **輸入**： 小華送 `{"operationId":"00000000-0000-4000-8000-000000000011","gameId":<開局回應的 game.id>,"turnNumber":1,"columnNumber":2}`。
- **觀測通道**： HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首讀。
- **預期輸出**： 409 STALE_TURN。
- **必須不變**： 棋局識別、原棋步、手數與結果維持基準快照。
- **預期 Red**： 接受舊手數。
- **需求依據**： FR-005、US1-5

#### BE-12 滿欄被拒絕

- **類型**： TDD Slice
- **介面／seam**： B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止下列可觀察錯誤：200 且增加第七枚。
- **前置條件**： Fixture「HTTP 六手滿欄」
- **輸入**： 小明送 `{"operationId":"00000000-0000-4000-8000-000000000011","gameId":<開局回應的 game.id>,"turnNumber":7,"columnNumber":1}`。
- **觀測通道**： HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首讀。
- **預期輸出**： 409 COLUMN_FULL。
- **必須不變**： 棋局識別、原棋步、手數與結果維持基準快照。
- **預期 Red**： 200 且增加第七枚。
- **需求依據**： FR-005、US1-5

#### BE-13 越界欄被拒絕

- **類型**： TDD Slice
- **介面／seam**： B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止下列可觀察錯誤：200 且棋步增加。
- **前置條件**： Fixture「HTTP 開局」
- **輸入**： 小明送 `{"operationId":"00000000-0000-4000-8000-000000000011","gameId":<開局回應的 game.id>,"turnNumber":1,"columnNumber":0}` 與 `{"operationId":"00000000-0000-4000-8000-000000000012","gameId":<開局回應的 game.id>,"turnNumber":1,"columnNumber":8}`，各次從同一初始盤開始。
- **觀測通道**： HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首讀。
- **預期輸出**： 400 INVALID_COLUMN。
- **必須不變**： 棋局識別、原棋步、手數與結果維持基準快照。
- **預期 Red**： 200 且棋步增加。
- **需求依據**： FR-005、US1-5

#### BE-14 終局後落子被拒絕

- **類型**： TDD Slice
- **介面／seam**： B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止下列可觀察錯誤：200 且結果被改寫。
- **前置條件**： Fixture「HTTP 七手直連四」
- **輸入**： 小華送 `{"operationId":"00000000-0000-4000-8000-000000000011","gameId":<開局回應的 game.id>,"turnNumber":8,"columnNumber":3}`。
- **觀測通道**： HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首讀。
- **預期輸出**： 409 GAME_FINISHED。
- **必須不變**： 棋局識別、原棋步、手數與結果維持基準快照。
- **預期 Red**： 200 且結果被改寫。
- **需求依據**： FR-005、US1-5

#### BE-15 房外憑證不能代為落子

- **類型**： TDD Slice
- **介面／seam**： B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止下列可觀察錯誤：200 且房外成功下棋。
- **前置條件**： Fixture「HTTP 開局」
- **輸入**： 小美送 `{"operationId":"00000000-0000-4000-8000-000000000011","gameId":<開局回應的 game.id>,"turnNumber":1,"columnNumber":1}`。
- **觀測通道**： HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首讀。
- **預期輸出**： 403 ROOM_FORBIDDEN。
- **必須不變**： 棋局識別、原棋步、手數與結果維持基準快照。
- **預期 Red**： 200 且房外成功下棋。
- **需求依據**： FR-016

#### BE-16 各方向連四皆判勝

- **類型**： TDD Slice
- **介面／seam**： B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止下列可觀察錯誤：最後一手成功但保存結果不同。
- **前置條件**： Fixture「HTTP 開局」
- **輸入**： 雙方按「欄序列」逐筆以開局 game.id 和連續手數提交。欄序 1,2,1,2,1,2,1 → 小明、第 7 手欄 1 列 4；欄序 1,7,2,7,3,6,4 → 小明、第 7 手欄 4 列 1；欄序 5,5,4,6,5,2,6,6,3,1,6,5,6,1,4 → 小明、第 15 手欄 4 列 2；欄序 3,4,1,3,4,3,5,6,6,6,5,7,4,7,4,5,7,4,4,5 → 小華、第 20 手欄 5 列 4。
- **觀測通道**： 最後落子回應、`OnlineRoomStore.savedGame(roomId)` 的棋步與結果。
- **預期輸出**： result=connect_four，winnerMemberId 為所列玩家。 status=finished，currentMemberId=null、turnNumber=null；所列最後落點相符。
- **必須不變**： 此前已確認棋步與房／局識別。
- **預期 Red**： 最後一手成功但保存結果不同。
- **需求依據**： FR-006、US1-6

#### BE-17 滿盤且無連四判和

- **類型**： TDD Slice
- **介面／seam**： B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止下列可觀察錯誤：最後一手成功但保存結果不同。
- **前置條件**： Fixture「HTTP 開局」
- **輸入**： 雙方按「欄序列」逐筆以開局 game.id 和連續手數提交。欄序 2,7,2,4,4,6,7,1,6,1,1,2,4,3,7,6,1,1,3,3,5,4,7,7,2,7,1,2,3,5,4,6,5,2,3,5,3,6,5,4,6,5 → 第 42 手欄 5 列 6。
- **觀測通道**： 最後落子回應、`OnlineRoomStore.savedGame(roomId)` 的棋步與結果。
- **預期輸出**： moveCount=42、result=draw、winnerMemberId=null。 status=finished，currentMemberId=null、turnNumber=null；所列最後落點相符。
- **必須不變**： 此前已確認棋步與房／局識別。
- **預期 Red**： 最後一手成功但保存結果不同。
- **需求依據**： FR-006、US1-6

#### BE-18 最後一格連四優先判勝

- **類型**： TDD Slice
- **介面／seam**： B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止下列可觀察錯誤：最後一手成功但保存結果不同。
- **前置條件**： Fixture「HTTP 開局」
- **輸入**： 雙方按「欄序列」逐筆以開局 game.id 和連續手數提交。欄序 5,1,7,7,2,3,5,6,4,1,7,2,1,2,7,5,3,6,1,7,3,4,7,4,5,3,2,5,5,2,2,6,6,6,3,1,3,4,4,4,6,1 → 小華、第 42 手欄 1 列 6。
- **觀測通道**： 最後落子回應、`OnlineRoomStore.savedGame(roomId)` 的棋步與結果。
- **預期輸出**： moveCount=42、result=connect_four、winnerMemberId 為小華。 status=finished，currentMemberId=null、turnNumber=null；所列最後落點相符。
- **必須不變**： 此前已確認棋步與房／局識別。
- **預期 Red**： 最後一手成功但保存結果不同。
- **需求依據**： FR-006、US1-6

#### BE-19 等候離房清準備並可補位

- **類型**： TDD Slice
- **介面／seam**： B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**： 防止離房釋位後保留小明的舊準備。
- **前置條件**： Fixture「HTTP 雙席等候房」。小明送 `{"operationId":"00000000-0000-4000-8000-000000000003"}` 準備。
- **輸入**： 小華離開 `{"operationId":"00000000-0000-4000-8000-000000000016"}`。立即唯讀席位後，小美用原建房回應的 room.code 加入 `{"operationId":"00000000-0000-4000-8000-000000000017","code":<建房回應的 room.code>,"nickname":"小美"}`。
- **觀測通道**： 離開回應、補位前 `OnlineRoomStore.members(roomId)` 首讀及加入回應。
- **預期輸出**： 離開 200，首讀只剩小明且 ready=false；加入 201，小美補小華空席。
- **必須不變**： 房碼、房 ID、小明原席。
- **預期 Red**： 小美能補位但加入前首讀的小明 ready=true。
- **需求依據**： FR-007、US1-7

#### BE-20 最後離房立即使房碼失效

- **類型**： TDD Slice
- **介面／seam**： B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**： 防止下列可觀察錯誤：已關房碼仍可加入。
- **前置條件**： Fixture「HTTP 單席房」
- **輸入**： 小明離開 `{"operationId":"00000000-0000-4000-8000-000000000016"}`；小美嘗試同房碼加入 `{"operationId":"00000000-0000-4000-8000-000000000017","code":<建房回應的 room.code>,"nickname":"小美"}`。
- **觀測通道**： 兩個 HTTP 回應。
- **預期輸出**： 先 200，後 404 ROOM_NOT_FOUND。
- **必須不變**： 無。房應關閉。
- **預期 Red**： 已關房碼仍可加入。
- **需求依據**： FR-002、FR-007、US1-2、US1-7

#### FE-01 從房碼邀請到七手直連四

- **類型**： Acceptance Journey
- **介面／seam**： F1、F2／雙頁房間與棋盤
- **意圖**： 防止下列可觀察錯誤：第七手後兩頁勝方不同。
- **前置條件**： 環境「獨立頁面」與「隔離資料庫、時鐘」
- **輸入**：
  1. 小明選「線上雙人」，填「暱稱」小明後點「建立房間」；小華同模式填小華與所產生房碼後點「加入房間」。
  2. 雙方各點「準備」。
  3. 小明與小華交替在欄 1、2、1、2、1、2、1 落子；前六手各次先等待成功及對手畫面。
- **觀測通道**： 兩頁房碼、席位、棋盤、回合與結果。
- **預期輸出**：
  1. 兩頁顯示同房碼與原紅黃席位。
  2. 兩頁顯示同一空盤、小明先手；小華欄按鈕停用。
  3. 前六手對手自確認起各 ≤2 秒看到該手及新回合；第七手後兩頁顯示「小明獲勝」、7 手，欄按鈕全停用。
- **必須不變**： 房與原席位保持。
- **預期 Red**： 第七手後兩頁勝方不同。
- **需求依據**： FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊版本不回退新盤

- **類型**： TDD Slice
- **介面／seam**： F2／棋盤與同房 B3 同步畫面
- **意圖**： 防止下列可觀察錯誤：畫面回到 0 手並顯示「等待對手落子」。
- **前置條件**： Fixture「雙頁開局」
- **輸入**： 先保留小明落子前小華收到的同房真實同步回應，記其 revision 為 r 並延遲交付。小明下欄 1；先交付小華下一個 moveCount=1 且 revision 大於 r 的同步回應，再交付保留的 r。下一個同步在兩次畫面觀測結束前不交付。
- **觀測通道**： 同一頁在每次回應後的棋盤、回合及欄按鈕。
- **預期輸出**： 收到 r 後仍顯示欄 1 底格棋子、1 手與「輪到你了」。
- **必須不變**： 新版本下的盤、回合及可操作欄。
- **預期 Red**： 畫面回到 0 手並顯示「等待對手落子」。
- **需求依據**： FR-004、US1-4

#### FE-03 線上棋盤採桌遊配色與字體

- **類型**： TDD Slice
- **介面／seam**： F1、F2／線上雙人棋盤
- **意圖**： 防止下列可觀察錯誤：背景或任一棋色沒有符合規劃。
- **前置條件**： Fixture「雙頁開局」
- **輸入**： 開局後小明落欄 1，小華落欄 2。
- **觀測通道**： 兩頁可見棋子、頁面背景與計算後字體。
- **預期輸出**： 背景 #0B1630，已確認棋子分別 #F76472、#FFD15C；字體序列對應 UI 規劃的系統 sans-serif。
- **必須不變**： 仍有雙席的文字名稱。
- **預期 Red**： 背景或任一棋色沒有符合規劃。
- **需求依據**： FR-018、US1-8

#### FE-04 保留既有模式的落子路徑

- **類型**： TDD Slice
- **介面／seam**： F1、F2／同機雙人與人機對戰
- **意圖**： 防止下列可觀察錯誤：切換後其中一個模式無法落下首手。
- **前置條件**： 環境「獨立頁面」
- **輸入**： 分別開啟「同機雙人」、「人機對戰」，人類在欄 1 落子。
- **觀測通道**： 模式選單和各模式盤面。
- **預期輸出**： 同機雙人底欄 1 一枚且輪到第二方；人機模式首手可下、電腦獲得回合並完成一手。
- **必須不變**： 無。兩盤各自初始化。
- **預期 Red**： 切換後其中一個模式無法落下首手。
- **需求依據**： FR-017、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-05 驗證。

#### DB-05 同步只續期原身分

- **類型**： TDD Slice
- **介面／seam**： D3／OnlineRoomStore.sync、members
- **意圖**： 防止下列可觀察錯誤：小美同步改變小華時間。
- **前置條件**： Fixture「Store 一手棋局」
- **輸入**： T+4 秒，小華原身分同步；首讀後以小美雜湊同步同房。
- **觀測通道**： 每次同步回傳；每次之後立刻以 `OnlineRoomStore.members(roomId)` 讀成員及最後在線，並以 `OnlineRoomStore.savedGame(roomId)` 讀棋局和棋步。
- **預期輸出**： 小華 lastSeenAt=T+4，小明=T0；小美無席位也不更新任何時間。
- **必須不變**： 棋步與棋局識別；所有身分。
- **預期 Red**： 小美同步改變小華時間。
- **需求依據**： FR-010、FR-011、FR-015

#### DB-06 到期前同步恢復原局

- **類型**： TDD Slice
- **介面／seam**： D3、D2／OnlineRoomStore.sync、savedGame、members
- **意圖**： 防止原席在期限內被判定不可返回。
- **前置條件**： Fixture「Store 一手棋局」。T+29 小華同步，之後停止所有其他操作。
- **輸入**： T+29.999 只由小明同步一次。
- **觀測通道**： 同步回傳，`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 首讀。
- **預期輸出**： 狀態 playing，棋局及小明原席相同；小明在線 T+29.999，小華 T+29。
- **必須不變**： 棋局識別、原棋步、手數與結果維持基準快照。
- **預期 Red**： 目標同步未回傳原席的 playing 快照，members 仍讀到小明 T0。
- **需求依據**： FR-010、FR-011、FR-015、US2-3

#### DB-07 第 5 秒拒絕正常輪到者落子

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore play、savedGame、members、moves
- **意圖**： 防止下列可觀察錯誤：T+5 照樣提交第 2 手。
- **前置條件**： Fixture「Store 一手棋局」。小華先於 T+4 同步，另以獨立同前提盤比較 T+4.999、T+5、T+5.001。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： OnlineRoomStore.play(房 ID、小華原雜湊、操作 00000000-0000-4000-8000-000000000010、摘要 0A 重複 32 bytes、原棋局 ID、第 2 手、欄 2、指定目前時間)。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 4.999 秒成功第 2 手；兩個達界線組拒絕其落子並保存原一手、result=in_progress。
- **必須不變**： 達界線組：棋局 ID、原棋步與原在線時間。
- **預期 Red**： T+5 照樣提交第 2 手。
- **需求依據**： FR-009、FR-010、US2-2

#### DB-08 到期者落子被拒仍保存時間裁定

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore play、savedGame、members、moves
- **意圖**： 防止下列可觀察錯誤：拒絕正確而 savedGame 仍為 in_progress。
- **前置條件**： Fixture「Store 兩手棋局」。小華 T+29 同步，輪到小明；各自重建執行 T+30、T+30.001。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： OnlineRoomStore.play(房 ID、小明原雜湊、操作 00000000-0000-4000-8000-000000000010、摘要 0A 重複 32 bytes、原棋局 ID、第 3 手、欄 3、指定目前時間)。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 拒絕落子；首讀 result=timeout，勝方小華。
- **必須不變**： 棋局 ID、原棋步與原在線時間。
- **預期 Red**： 拒絕正確而 savedGame 仍為 in_progress。
- **需求依據**： FR-010、FR-015、US2-4

#### DB-09 仍在線者落子時保存對手逾時

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore play、savedGame、members、moves
- **意圖**： 防止下列可觀察錯誤：回傳拒絕但保存值仍 in_progress。
- **前置條件**： Fixture「Store 一手棋局」。小華 T+29 同步，輪到小華，目標時刻 T+30。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： OnlineRoomStore.play(房 ID、小華原雜湊、操作 00000000-0000-4000-8000-000000000010、摘要 0A 重複 32 bytes、原棋局 ID、第 2 手、欄 2、指定目前時間)。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 拒絕新增棋步；首讀 result=timeout，勝方小華。
- **必須不變**： 棋局 ID、原棋步與原在線時間。
- **預期 Red**： 回傳拒絕但保存值仍 in_progress。
- **需求依據**： FR-010、FR-015、US2-4

#### DB-10 尚能返回的暫離者落子不續期

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore play、savedGame、members、moves
- **意圖**： 防止下列可觀察錯誤：小華落子操作自行續期並贏得對局。
- **前置條件**： Fixture「Store 一手棋局」。小華 T+10 同步，輪到小華，目標時刻 T+30。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： OnlineRoomStore.play(房 ID、小華原雜湊、操作 00000000-0000-4000-8000-000000000010、摘要 0A 重複 32 bytes、原棋局 ID、第 2 手、欄 2、指定目前時間)。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 拒絕新增棋步；首讀仍 in_progress、無勝方；時間仍為 T0、T+10。
- **必須不變**： 棋局 ID、原棋步與原在線時間。
- **預期 Red**： 小華落子操作自行續期並贏得對局。
- **需求依據**： FR-010、FR-015、US2-4

#### DB-11 到期者同步可讀逾時裁定但不續期

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore sync、savedGame、members、moves
- **意圖**： 防止同步回傳逾時結果但漏保存裁定。
- **前置條件**： Fixture「Store 一手棋局」。小華 T+29 同步；T+30 小明到期。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： OnlineRoomStore.sync(房 ID、小明原雜湊、指定時鐘)。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 回傳原席位及 finished；首讀 timeout、小華勝，小明時間為 T0。
- **必須不變**： 棋局 ID、原棋步與原在線時間。
- **預期 Red**： 小明仍收到 finished；savedGame 首讀卻為 in_progress、無勝方。
- **需求依據**： FR-010、FR-015、US2-4

#### DB-12 到期者同步維持可返回對手的等待

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore sync、savedGame、members、moves
- **意圖**： 防止下列可觀察錯誤：把仍暫離且尚未返回的小華直接判勝。
- **前置條件**： Fixture「Store 一手棋局」。小華 T+10 同步；T+30 小明到期。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： OnlineRoomStore.sync(房 ID、小明原雜湊、指定時鐘)。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 回傳 paused；首讀 in_progress、無勝方；小明時間 T0。
- **必須不變**： 棋局 ID、原棋步與原在線時間。
- **預期 Red**： 把仍暫離且尚未返回的小華直接判勝。
- **需求依據**： FR-010、FR-015、US2-4

#### DB-13 尚可返回的對手同步觸發勝局

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore sync、savedGame、members、moves
- **意圖**： 防止可返回的對手成功同步後漏存逾時勝局。
- **前置條件**： Fixture「Store 一手棋局」。小華 T+10 同步；T+31 小華仍有資格但暫離，小明已到期。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： OnlineRoomStore.sync(房 ID、小華原雜湊、指定時鐘)。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 回傳 finished；首讀 timeout、小華勝，小華最後在線 T+31。
- **必須不變**： 小明時點 T0、原棋步與身分。
- **預期 Red**： 同步回傳 finished；savedGame 首讀卻仍為 in_progress、無勝方。
- **需求依據**： FR-010、FR-015、US2-4

#### DB-14 雙席到期者同步立即保存作廢

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore sync、savedGame、members、moves
- **意圖**： 防止下列可觀察錯誤：回應作廢但首讀未保存。
- **前置條件**： Fixture「Store 一手棋局」。雙席最後在線 T0；到 T+30 都未同步。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： OnlineRoomStore.sync(房 ID、小明原雜湊、指定時鐘)。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 回傳 finished；首讀 void、無勝方；兩席最後在線仍 T0。
- **必須不變**： 棋局 ID、原棋步與原在線時間。
- **預期 Red**： 回應作廢但首讀未保存。
- **需求依據**： FR-010、FR-015、US2-4

#### DB-15 定時評估第二席到期即保存作廢

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore assessRooms、savedGame、members、moves
- **意圖**： 防止下列可觀察錯誤：T+40 評估後仍 in_progress。
- **前置條件**： Fixture「Store 一手棋局」。小華最後同步 T+10；T+39.999 評估仍等待，完成首讀後推進至 T+40。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： 依指定時鐘呼叫 OnlineRoomStore.assessRooms 一次。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 評估後首讀 void、無勝方，沒有任何玩家同步或命令。
- **必須不變**： 棋局 ID、原棋步與原在線時間。
- **預期 Red**： T+40 評估後仍 in_progress。
- **需求依據**： FR-010、FR-015、US2-4

#### DB-16 到期者離房被拒仍提交逾時

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore leave、savedGame、members、moves
- **意圖**： 防止下列可觀察錯誤：被拒的交易連同期限裁定一起回滾。
- **前置條件**： Fixture「Store 一手棋局」。小華 T+29 同步；目標時刻 T+30 由到期小明離房。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： OnlineRoomStore.leave(房 ID、小明原雜湊、操作 00000000-0000-4000-8000-000000000014、摘要 0A 重複 32 bytes、指定時鐘)。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 不允許離房；首讀 timeout、小華勝，雙席存在。
- **必須不變**： 棋局 ID、原棋步與原在線時間。
- **預期 Red**： 已拒絕小明離房；savedGame 首讀仍 in_progress，勝方為空。
- **需求依據**： FR-010、FR-015、US2-4

#### DB-17 在線勝方離房不覆蓋同刻逾時結果

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore leave、savedGame、members、moves
- **意圖**： 防止下列可觀察錯誤：結果變成 resignation／小明勝。
- **前置條件**： Fixture「Store 一手棋局」。小華 T+29 同步；T+30 小明到期而在線小華離房。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： OnlineRoomStore.leave(房 ID、小華原雜湊、操作 00000000-0000-4000-8000-000000000014、摘要 0A 重複 32 bytes、指定時鐘)。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 允許小華離房；保存 timeout、小華勝，唯讀只剩小明原席。
- **必須不變**： 小明時點及原棋步。
- **預期 Red**： 結果變成 resignation／小明勝。
- **需求依據**： FR-010、FR-015、US2-4

#### DB-18 到期者離房不取消另一席的續局機會

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore leave、savedGame、members、moves
- **意圖**： 防止下列可觀察錯誤：將受拒離房判認輸或釋位。
- **前置條件**： Fixture「Store 一手棋局」。小華 T+10 同步；目標時刻 T+30。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： OnlineRoomStore.leave(房 ID、小明原雜湊、操作 00000000-0000-4000-8000-000000000014、摘要 0A 重複 32 bytes、指定時鐘)。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 不允許離房；兩席仍在，首讀 in_progress、無勝方。
- **必須不變**： 棋局 ID、原棋步與原在線時間。
- **預期 Red**： 拒絕後 savedGame 首讀為 resignation，不再是 in_progress。
- **需求依據**： FR-010、FR-015、US2-4

#### DB-19 仍具資格的暫離者離房依認輸處理

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore leave、savedGame、members、moves
- **意圖**： 防止下列可觀察錯誤：小華離房被當同步而成為逾時勝方。
- **前置條件**： Fixture「Store 一手棋局」。小華 T+10 同步；T+30 小明到期，小華仍有期限但離線。背景隔離，唯讀基準後不執行其他操作。
- **輸入**： OnlineRoomStore.leave(房 ID、小華原雜湊、操作 00000000-0000-4000-8000-000000000014、摘要 0A 重複 32 bytes、指定時鐘)。
- **觀測通道**： 目標回傳或拒絕；隨即首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`，全程無其他寫入。
- **預期輸出**： 允許小華離房；保存 resignation、小明勝，小華席位退出。
- **必須不變**： 小明時點及原棋步。
- **預期 Red**： 小華離房被當同步而成為逾時勝方。
- **需求依據**： FR-008、FR-010、FR-015、US2-1

#### BE-21 主動認輸保存一次且重送取原收據

- **類型**： TDD Slice
- **介面／seam**： B3、D2／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止離房重送遺失原本的終局收據。
- **前置條件**： Fixture「HTTP 一手棋局」
- **輸入**： T0 小明送 `{"operationId":"00000000-0000-4000-8000-000000000014"}` 離房；收到首次回應並唯讀保存結果後才重送同操作。
- **觀測通道**： 兩次回應；首次回應後、重送之前，用 `OnlineRoomStore.savedGame(roomId)` 首讀。
- **預期輸出**： 兩次 200 且 receipt 相同，重送 room=null；保存 resignation、小華獲勝。
- **必須不變**： 原一手及原局。
- **預期 Red**： 首讀已保存 resignation／小華勝，重送卻收到 403 或不同 receipt。
- **需求依據**： FR-008、FR-015、FR-016、US2-1

#### BE-22 到期時落子回應保留角色差異

- **類型**： TDD Slice
- **介面／seam**： B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止落子 HTTP 接線混淆逾時者與仍有資格者的錯誤碼。
- **前置條件**： Fixture「HTTP 一手棋局」 或同法重建的兩手盤；依各列先確認小華在線到 T+29。
- **輸入**： 獨立各房 T+30 送：小明在兩手盤送 `{"operationId":"00000000-0000-4000-8000-000000000013","gameId":<開局回應的 game.id>,"turnNumber":3,"columnNumber":3}`；或小華在一手盤送 `{"operationId":"00000000-0000-4000-8000-000000000013","gameId":<開局回應的 game.id>,"turnNumber":2,"columnNumber":2}`。
- **觀測通道**： HTTP 回應；`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 首讀。
- **預期輸出**： 前者 403 RECONNECT_EXPIRED；後者 409 GAME_FINISHED；兩者保存 timeout、小華勝。
- **必須不變**： 原房、原棋步、在線時間與原局。
- **預期 Red**： 輪到在線小華的組也收到 403 RECONNECT_EXPIRED。
- **需求依據**： FR-010、FR-015、US2-4

#### BE-23 逾時離房仍遵守原席位權限

- **類型**： TDD Slice
- **介面／seam**： B3、D2／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止離房 HTTP 接線對到期者授權。
- **前置條件**： Fixture「HTTP 一手棋局」；各自重建，小華最後在線 T+29。
- **輸入**： T+30 分別由小明與小華送 `{"operationId":"00000000-0000-4000-8000-000000000014"}`。
- **觀測通道**： HTTP 回應；`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 首讀。
- **預期輸出**： 小明 403 RECONNECT_EXPIRED 且雙席仍在；小華 200 離房且唯讀只剩小明；兩盤 timeout、小華勝。
- **必須不變**： 兩盤原棋步、棋局 ID 與仍留在該房的席位身分及其最後在線。
- **預期 Red**： 到期小明收到 200 且 members 首讀只剩小華。
- **需求依據**： FR-008、FR-010、FR-015、US2-4

#### BE-24 過期身分同步只讀當前結果

- **類型**： TDD Slice
- **介面／seam**： B3、D2／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止下列可觀察錯誤：小明返場可操作或收 403 ROOM_FORBIDDEN。
- **前置條件**： Fixture「HTTP 一手棋局」；各重建，小華最後在線 T+29、T+10、T0。
- **輸入**： T+30 小明原憑證同步一次。
- **觀測通道**： HTTP 快照；`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 首讀。
- **預期輸出**： 三組皆 200、canAct=false、原 youMemberId；依序 finished/timeout/小華勝、paused/in_progress/無勝方、finished/void/無勝方。
- **必須不變**： 原棋步及小明最後在線 T0。
- **預期 Red**： 第一組小明的 200 快照出現 canAct=true 或 members 首讀讀到小明 lastSeenAt=T+30。
- **需求依據**： FR-010、FR-011、FR-015、US2-4

#### BE-25 重啟服務後原位續局

- **類型**： TDD Slice
- **介面／seam**： B3／POST /api/online/rooms/{roomId}/sync
- **意圖**： 防止下列可觀察錯誤：重啟後同憑證變成無權或空盤。
- **前置條件**： Fixture「HTTP 一手棋局」。T+10 停止服務，保留同一資料庫及時鐘。
- **輸入**： T+20 啟動同一資料庫的 HTTP，先以原小華憑證同步；待該次成功後原小明同步。
- **觀測通道**： 兩次 HTTP 回應。
- **預期輸出**： 兩次 200；最後回到原局 playing，小華應下第 2 手；兩人原席、盤面、手數和 in_progress 讀回一致。
- **必須不變**： 資料庫、房、雙席、局識別、小明欄 1 底格。
- **預期 Red**： 重啟後同憑證變成無權或空盤。
- **需求依據**： FR-010、FR-011、FR-015、US2-3、SC-004

#### BE-26 房碼無法取代舊席憑證

- **類型**： TDD Slice
- **介面／seam**： B1、B3／POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/sync
- **意圖**： 防止下列可觀察錯誤：小美取得現有席位。
- **前置條件**： Fixture「HTTP 一手棋局」
- **輸入**： 小美帶原房碼送 `{"operationId":"00000000-0000-4000-8000-000000000017","code":<建房回應的 room.code>,"nickname":"小美"}`，並以同一新身分嘗試同步舊房 ID。
- **觀測通道**： HTTP 回應及 `OnlineRoomStore.members(roomId)`。
- **預期輸出**： 加入 409 ROOM_UNAVAILABLE；同步 403 ROOM_FORBIDDEN；原兩席持續。
- **必須不變**： 原房、席、棋局。
- **預期 Red**： 小美取得現有席位。
- **需求依據**： FR-011、FR-016、US2-3

#### BE-27 連四與離房各保留先完成的終局

- **類型**： TDD Slice
- **介面／seam**： B2、B3、D2／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame(roomId)
- **意圖**： 防止下列可觀察錯誤：第二操作覆蓋原終局。
- **前置條件**： Fixture「HTTP 六手待直勝」，小明應下第 7 手。
- **輸入**： 獨立兩盤：一盤小明先送 `{"operationId":"00000000-0000-4000-8000-000000000012","gameId":<開局回應的 game.id>,"turnNumber":7,"columnNumber":1}`，確認回應及保存後小明離房 `{"operationId":"00000000-0000-4000-8000-000000000014"}`；另一盤由小華先送相同離房請求，確認保存後，小明以原憑證送同格式的第 7 手欄 1。全程 T0。
- **觀測通道**： 各步的 HTTP 回應，及每步後 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**： 前盤維持 connect_four／小明勝；後盤小明收到 409 GAME_FINISHED，維持 resignation／小明勝且無第 7 手。
- **必須不變**： 第一個確認的結果、勝者和棋步。
- **預期 Red**： 第二操作覆蓋原終局。
- **需求依據**： FR-006、FR-008、FR-016

#### FE-05 原分頁斷線後依同一座位分支續局或逾時

- **類型**： Acceptance Journey
- **介面／seam**： F2、F3／雙頁棋盤、重整與恢復
- **意圖**： 防止下列可觀察錯誤：T+5 小華能落子，或續局盤重整遺失原盤。
- **前置條件**： Fixture「雙頁開局」。重連、逾時各以獨立棋局執行。
- **輸入**：
  1. 小明在欄 1 落首手。確認小華同盤後，隔離小明頁面網路。
  2. 在業務時鐘 T+5 維持小華在線，小華嘗試按欄 2。
  3. 續局盤在 T+29.999 前恢復並重整小明原頁；逾時盤仍隔離，由小華維持在線至 T+30。
- **觀測通道**： 小明與小華原分頁棋盤、回合、座位和等待／終局提示。
- **預期輸出**：
  1. 小華看到小明的欄 1 底格與 1 手。
  2. 小華看到「等待重連」，欄停用，仍只有 1 手。
  3. 續局盤兩頁回到原席與同一盤，輪到小華；逾時盤小華看見逾時勝且棋盤鎖定，小明逾期回來不改裁定。
- **必須不變**： 同一盤的原席及第一手。
- **預期 Red**： T+5 小華能落子，或續局盤重整遺失原盤。
- **需求依據**： FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-06 離房確認後顯示認輸勝方

- **類型**： TDD Slice
- **介面／seam**： F3／離開房間與棋盤
- **意圖**： 防止下列可觀察錯誤：小華仍可操作棋盤。
- **前置條件**： Fixture「雙頁開局」
- **輸入**： 小明點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**： 小華頁面。
- **預期輸出**： 顯示「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**： 既有盤面。
- **預期 Red**： 小華仍可操作棋盤。
- **需求依據**： FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-07 驗證。

#### BE-28 房內訊息依保存序號讀回

- **類型**： TDD Slice
- **介面／seam**： B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止下列可觀察錯誤：兩頁讀回順序不同。
- **前置條件**： Fixture「HTTP 一手棋局」
- **輸入**： 小明送 `{"operationId":"00000000-0000-4000-8000-000000000020","messageText":"你好"}`；小華送 `{"operationId":"00000000-0000-4000-8000-000000000021","messageText":"換你"}`，兩席各 GET。
- **觀測通道**： 命令回應；兩份 GET 回應；`OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**： 兩次 200；兩份 GET 恰為序號 1 小明「你好」、2 小華「換你」，發送 ID 各為原席。
- **必須不變**： 原局及棋步。
- **預期 Red**： 兩頁讀回順序不同。
- **需求依據**： FR-012、FR-015、SC-005、US3-1

#### BE-29 拒絕純空白

- **類型**： TDD Slice
- **介面／seam**： B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止下列可觀察錯誤：保存純空白訊息。
- **前置條件**： Fixture「HTTP 兩則訊息房」
- **輸入**： 小華送 `{"operationId":"00000000-0000-4000-8000-000000000022","messageText":"  "}`。
- **觀測通道**： 目標回應及小明合法 GET。
- **預期輸出**： 400 MESSAGE_BLANK。
- **必須不變**： 既有兩則的原序、發送者與內容。
- **預期 Red**： 保存純空白訊息。
- **需求依據**： FR-013、US3-2

#### BE-30 拒絕超過 100 碼位

- **類型**： TDD Slice
- **介面／seam**： B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止下列可觀察錯誤：保存 101 碼位訊息。
- **前置條件**： Fixture「HTTP 兩則訊息房」
- **輸入**： 小華送 `{"operationId":"00000000-0000-4000-8000-000000000022","messageText":"好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好"}`。
- **觀測通道**： 目標回應及小明合法 GET。
- **預期輸出**： 400 MESSAGE_TOO_LONG。
- **必須不變**： 既有兩則的原序、發送者與內容。
- **預期 Red**： 保存 101 碼位訊息。
- **需求依據**： FR-013、US3-2

#### BE-31 上限 100 碼位可送

- **類型**： TDD Slice
- **介面／seam**： B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止把 100 個 Unicode 碼位當作 200 個 UTF-16 code units 拒絕。
- **前置條件**： Fixture「HTTP 兩則訊息房」
- **輸入**： 小華送 `{"operationId":"00000000-0000-4000-8000-000000000022","messageText":"😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀"}`。
- **觀測通道**： 目標回應及小明合法 GET。
- **預期輸出**： 200，讀回完整 100 個「😀」。
- **必須不變**： 既有兩則的原序、發送者與內容。
- **預期 Red**： POST 回 400 MESSAGE_TOO_LONG，GET 只有原兩筆。
- **需求依據**： FR-013、US3-2

#### BE-32 拒絕房外讀取

- **類型**： TDD Slice
- **介面／seam**： B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止下列可觀察錯誤：取得已有兩則訊息。
- **前置條件**： Fixture「HTTP 兩則訊息房」
- **輸入**： 小美以自己的原憑證 GET 同一房。
- **觀測通道**： 目標回應及小明合法 GET。
- **預期輸出**： 403 ROOM_FORBIDDEN；整份回應不含房內訊息。
- **必須不變**： 既有兩則的原序、發送者與內容。
- **預期 Red**： 取得已有兩則訊息。
- **需求依據**： FR-013、US3-2、SC-005

#### BE-33 拒絕房外寫入

- **類型**： TDD Slice
- **介面／seam**： B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止下列可觀察錯誤：合法成員看到小美的訊息。
- **前置條件**： Fixture「HTTP 兩則訊息房」
- **輸入**： 小美以自己的原憑證 POST `{"operationId":"00000000-0000-4000-8000-000000000022","messageText":"房外"}`。
- **觀測通道**： 目標回應及小明合法 GET。
- **預期輸出**： 403 ROOM_FORBIDDEN；合法原席位隨即 GET 仍恰有原兩則。
- **必須不變**： 既有兩則的原序、發送者與內容。
- **預期 Red**： 合法成員看到小美的訊息。
- **需求依據**： FR-013、US3-2、SC-005

#### BE-34 同一訊息並送只保留首次收據

- **類型**： TDD Slice
- **介面／seam**： B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止下列可觀察錯誤：GET 多出兩份相同文字。
- **前置條件**： Fixture「HTTP 兩則訊息房」
- **輸入**： 小明同憑證並送兩次 `{"operationId":"00000000-0000-4000-8000-000000000022","messageText":"<b>將軍</b>"}`。
- **觀測通道**： 兩個 POST、首次 GET。
- **預期輸出**： 兩次 200、同一完整 receipt；序號 3 只出現一次，原字串為 `<b>將軍</b>`。
- **必須不變**： 合法 GET 讀回原訊息序號 1、2 的內容與順序。
- **預期 Red**： GET 多出兩份相同文字。
- **需求依據**： FR-014、FR-016、US3-3

#### BE-35 正常發訊息不延長回合或在線期限

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**： 防止下列可觀察錯誤：發訊息更新小明到 T+4。
- **前置條件**： Fixture「HTTP 兩則訊息房」
- **輸入**： T+4 小明送 `{"operationId":"00000000-0000-4000-8000-000000000022","messageText":"還在"}`。
- **觀測通道**： HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)` 首讀；最後由小華合法 GET。
- **預期輸出**： 200 且新增第 3 筆；兩席 lastSeenAt 仍為 T0。
- **必須不變**： 既有棋步、回合和結果。
- **預期 Red**： 發訊息更新小明到 T+4。
- **需求依據**： FR-010、FR-012、US3-1

#### BE-36 到期者發訊息被拒仍顯現逾時

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**： 防止到期者拒絕後仍多出訊息。
- **前置條件**： Fixture「HTTP 兩則訊息房」。小華最後在線 T+29，小明 T0；在 T+30 前無其他頁面請求。
- **輸入**： 小明在 T+30 發 `{"operationId":"00000000-0000-4000-8000-000000000022","messageText":"還在"}`。
- **觀測通道**： HTTP 回應；立刻依序唯讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；最後由原小華 GET 訊息。全段不發同步。
- **預期輸出**： 403 RECONNECT_EXPIRED；所見保存結果為 timeout、小華勝；訊息仍兩筆。
- **必須不變**： 原兩則、兩席在線時間與棋步。
- **預期 Red**： POST 回 403 RECONNECT_EXPIRED；小華 GET 卻讀到序號 3 的「還在」。
- **需求依據**： FR-010、FR-012、FR-015、US2-4

#### BE-37 仍在線者發訊息遇對手到期

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**： 防止對仍有資格的在線發訊者套用對手的到期錯誤。
- **前置條件**： Fixture「HTTP 兩則訊息房」。小華最後在線 T+29，小明 T0；在 T+30 前無其他頁面請求。
- **輸入**： 小華在 T+30 發 `{"operationId":"00000000-0000-4000-8000-000000000022","messageText":"還在"}`。
- **觀測通道**： HTTP 回應；立刻依序唯讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；檢查該 200 回應的 room 快照，最後由小華 GET 訊息。全段不發同步。
- **預期輸出**： 200；room.status=finished、room.game.result=timeout、小華勝，保存棋局結果相同；新增第 3 筆原文字。
- **必須不變**： 原兩則、兩席在線時間與棋步。
- **預期 Red**： 在線小華收到 403 RECONNECT_EXPIRED；GET 只讀到前兩則。
- **需求依據**： FR-010、FR-012、FR-015、US2-4

#### BE-38 暫離尚可返回者發訊息不恢復連線

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**： 防止下列可觀察錯誤：發訊息被視為同步並裁小華勝。
- **前置條件**： Fixture「HTTP 兩則訊息房」。小華最後在線 T+10，小明 T0；在 T+30 前無其他頁面請求。
- **輸入**： 小華在 T+30 發 `{"operationId":"00000000-0000-4000-8000-000000000022","messageText":"還在"}`。
- **觀測通道**： HTTP 回應；立刻依序唯讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；檢查該 200 回應的 room 快照，最後由小華 GET 訊息。全段不發同步。
- **預期輸出**： 200；room.status=paused、room.game.result=in_progress、無勝方，保存棋局仍 in_progress；新增第 3 筆原文字。
- **必須不變**： 原兩則、兩席在線時間與棋步。
- **預期 Red**： 發訊息被視為同步並裁小華勝。
- **需求依據**： FR-010、FR-012、FR-015、US2-4

#### BE-39 雙方到期發訊息被拒且作廢

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**： 防止下列可觀察錯誤：拒絕回應後保存值仍進行中。
- **前置條件**： Fixture「HTTP 兩則訊息房」。小華最後在線 T0，小明 T0；在 T+30 前無其他頁面請求。
- **輸入**： 小明在 T+30 發 `{"operationId":"00000000-0000-4000-8000-000000000022","messageText":"還在"}`。
- **觀測通道**： HTTP 回應；立刻依序唯讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；全段不發同步。
- **預期輸出**： 403 RECONNECT_EXPIRED；所見保存結果為 void、無勝方。
- **必須不變**： 兩席在線時間、原棋局 ID 與棋步。
- **預期 Red**： 403 RECONNECT_EXPIRED，但 savedGame 首讀仍為 in_progress。
- **需求依據**： FR-010、FR-015、US2-4

#### BE-40 同一資料庫重啟後依序找回訊息和棋盤

- **類型**： TDD Slice
- **介面／seam**： B3、B4／POST /api/online/rooms/{roomId}/sync、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止下列可觀察錯誤：原字串或一手在重啟後遺失。
- **前置條件**： Fixture「HTTP 兩則訊息房」
- **輸入**： T+10 關服務，保留同一資料庫；T+20 再啟動，原小華同步後原小明同步，再由兩席各 GET。
- **觀測通道**： 同步與 GET。
- **預期輸出**： 同房同席、同局，第 1 手欄 1、下一手小華，原 2 則與序號完整。
- **必須不變**： 原房、盤、訊息及順序。
- **預期 Red**： 原字串或一手在重啟後遺失。
- **需求依據**： FR-011、FR-015、SC-004、US2-3、US3-1

#### FE-07 兩席交換純文字並重整仍保有順序

- **類型**： Acceptance Journey
- **介面／seam**： F2、F4／聊天室、雙頁與房外頁
- **意圖**： 防止下列可觀察錯誤：重整後訊息倒序或房外頁面顯示房內文字。
- **前置條件**： Fixture「雙頁開局」；小美另外開啟獨立頁。
- **輸入**：
  1. 小明先在欄 1 落子，兩頁確認後小明傳「你好」，小華傳「<b>將軍</b>」。
  2. 小華重整原頁。
  3. 小美以房外身分及該房房碼進入，嘗試讀該房訊息。
- **觀測通道**： 兩位玩家各頁的聊天清單、文字節點、盤面回合及小美頁面。
- **預期輸出**：
  1. 兩頁依序顯示小明「你好」及小華「<b>將軍</b>」，符號可見且未產生粗體節點。
  2. 同頁仍是小華原席，兩筆順序、發送暱稱、內容及一手盤面一致。
  3. 小美頁面 0 則訊息。
- **必須不變**： 聊天前已確認的一手及下一手小華。
- **預期 Red**： 重整後訊息倒序或房外頁面顯示房內文字。
- **需求依據**： FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-08 不合規草稿顯示相應錯誤

- **類型**： TDD Slice
- **介面／seam**： F4／聊天室
- **意圖**： 防止下列可觀察錯誤：超長輸入變成已送訊息。
- **前置條件**： Fixture「雙頁開局」
- **輸入**： 小華輸入兩空格並傳送；另在同前提新盤輸入 101 個「好」並傳送。
- **觀測通道**： 聊天室輸入區與兩頁訊息清單。
- **預期輸出**： 依序顯示「請輸入訊息」、「訊息最多 100 字」。
- **必須不變**： 草稿與原清單。
- **預期 Red**： 超長輸入變成已送訊息。
- **需求依據**： FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 對手自確認成功起 2 秒內看到新落子和回合 | Acceptance Journey 逐手斷言 | FE-01 | 規格逐筆門檻，未要求百分位或統計區間。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、DB-02、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03、BE-20 |
| FR-003 | US1 | DB-03、BE-05、BE-06、FE-01 |
| FR-004 | US1 | BE-06、BE-07、FE-01、FE-02 |
| FR-005 | US1 | DB-04、BE-07、BE-10、BE-11、BE-12、BE-13、BE-14 |
| FR-006 | US1、US2 | BE-16、BE-17、BE-18、FE-01、BE-27 |
| FR-007 | US1 | BE-19、BE-20 |
| FR-008 | US2 | DB-19、BE-21、BE-23、BE-27、FE-06 |
| FR-009 | US2 | DB-07、FE-05 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-22、BE-23、BE-24、BE-25、FE-05、BE-35、BE-36、BE-37、BE-38、BE-39 |
| FR-011 | US2、US3 | DB-05、DB-06、BE-24、BE-25、BE-26、FE-05、BE-40 |
| FR-012 | US3 | BE-28、BE-35、BE-36、BE-37、BE-38、FE-07 |
| FR-013 | US3 | BE-29、BE-30、BE-31、BE-32、BE-33、FE-07、FE-08 |
| FR-014 | US3 | BE-34、FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、BE-06、DB-05、DB-06、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-21、BE-22、BE-23、BE-24、BE-25、FE-05、BE-28、BE-36、BE-37、BE-38、BE-39、BE-40、FE-07 |
| FR-016 | US1、US2、US3 | DB-03、BE-03、BE-04、BE-05、BE-08、BE-09、BE-15、BE-21、BE-26、BE-27、BE-34 |
| FR-017 | US1 | FE-04 |
| FR-018 | US1 | FE-03 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-08 |
| SC-004 | US2、US3 | BE-25、FE-05、BE-40、FE-07 |
| SC-005 | US3 | BE-28、BE-32、BE-33、FE-07 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-20 |
| US1-3 | US1 | BE-05、BE-06、FE-01 |
| US1-4 | US1 | BE-07、FE-01、FE-02 |
| US1-5 | US1 | BE-10、BE-11、BE-12、BE-13、BE-14 |
| US1-6 | US1 | BE-16、BE-17、BE-18、FE-01 |
| US1-7 | US1 | BE-19、BE-20 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | DB-19、BE-21、FE-06 |
| US2-2 | US2 | DB-07、FE-05 |
| US2-3 | US2、US3 | DB-06、BE-25、BE-26、FE-05、BE-40 |
| US2-4 | US2、US3 | DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-22、BE-23、BE-24、FE-05、BE-36、BE-37、BE-38、BE-39 |
| US3-1 | US3 | BE-28、BE-35、BE-40、FE-07 |
| US3-2 | US3 | BE-29、BE-30、BE-31、BE-32、BE-33、FE-07、FE-08 |
| US3-3 | US3 | BE-34、FE-07 |

- 只由後端驗證的案例著重 HTTP 狀態碼、收據、精準時間、競合或資料層歸因，畫面不能直接看見。只由前端驗證的案例著重既有模式、畫面樣式、兩頁更新時間及提示，後端無法觀察畫面。

## 風險與未涵蓋

- 參考根無可執行應用。以上為可執行的測試設計，待應用完成後驗證遷移、真容器及時間／先手注入。HTTP 服務摘錄不含完整建構式及排程控制；前端模組匯出也無具體證據。
- HTTP 錯誤中的繁中 message 只斷言可理解的提示，缺值時不固定文案；前端只比 UI 規劃已有原文。人機對手策略、先手真隨機分布、跨瀏覽器效能沒有本次可判定的門檻或來源。
- HTTP 期限案例第一個資料觀測使用 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.moves(gameId)`；之後才可另做同步。排程可能在 HTTP 目標完成前介入。DB-07, DB-08, DB-09, DB-10, DB-11, DB-12, DB-13, DB-14, DB-15, DB-16, DB-17, DB-18, DB-19 是 Store 層獨立歸因，不能證明 HTTP 端自身寫入。
- B4 的 BE-36, BE-37, BE-38, BE-39 保留實際 HTTP 授權、訊息結果、可見狀態及首讀。沒有可確認的等價公開發訊息 Store／Service 入口，也沒有可排除排程或獨立證明寫入者的 HTTP 能力證據。因此 B4 回應前由該請求自身完成裁定保存仍未證明。
- 排程失敗與重試缺少可核對的公開失敗注入和調度能力；直接評估只保護在指定時刻提交正確結果。

### 候選公開邊界與首次觀測

判定依 OpenAPI `info.description`、各操作、DBML D1～D4、research.md §2～4 及其中列出的參考宣告。受期限影響的請求在回應前必須完成適用裁定，包括拒絕回應。純訊息讀取不改棋局。獨立 Store 用真 MySQL 並排除 HTTP context 與排程。底下的「保留 HTTP」是驗實際授權、傳輸、回應與可見結果；Store 斷言焦點是相同席位與前提下持久化交易。所有較小邊界皆保留原有雙頁和 HTTP 案例。

| 情境與原案 | 保護結果及首讀 | 選用、排除及其依據 |
| --- | --- | --- |
| DB-01～DB-03、BE-01～BE-06：准入與準備 | 原成員、唯一棋局及空盤；DB-01～03 以 members 或 savedGame 證明成功回應以外的保存值 | B1、Service create/join/ready 和 Store registerRoom/joinRoom/ready 是資格相符的候選。Store 可用真 MySQL 直接觀察；Service 建構與交易接線不完整且不增加可見效果。createRoom/addMember/createGame 省去房碼／收據／準備條件，排除。沒有已知會補寫准入或開局的排程。 |
| DB-04、BE-07～BE-18、BE-27：合法與拒絕落子、唯一裁定 | moves/savedGame 在下一個動作前查棋步和裁定；BE-08 首讀抓到相同收據但兩筆棋步，BE-10～15 抓到拒絕卻改盤；BE-27 每次完成首讀後才啟動後一步 | B2、Service play、Store play 具備同演員和行棋前提。領域 play 可驗重力但沒有交易；addMove 略過當前席位和收據。leave/resign/finish 可另定終局但沒有相同棋步。T0 排程無逾時可補局，原 HTTP 證據保留。BE-27 保護兩個已確認的先後順序；重疊測試若無獨立提交順序，不能從最終結果反推誰先。 |
| BE-19～BE-21：等候離房或主動認輸 | BE-19 先讀只剩原席且 ready=false，防止補位自身修復準備；BE-20 用原房碼確定失效；BE-21 首次回應後、重送前唯讀 resignation | B3、Service leave、Store leave 可執行離房。join 只測後續准入，不能歸因準備清除；domain resign 無釋位與儲存。T0 無期限補寫，保留 HTTP。 |
| DB-05～DB-06、DB-11、DB-12、DB-13、DB-14、BE-24～BE-25：同步 | 合法原席續期、原席位和棋步不變；到期者分為在線對手勝、暫離對手等待、雙方作廢；仍可返回的對手親自同步才成為勝方；各首讀 members/savedGame | B3、Service sync、Store sync 都接受原身分，選 Store 隔離驗交易，HTTP 驗原憑證與快照。assessRooms/領域 evaluate 可產生部分同裁定但不續期；checkIn 缺少保存與 tokenHash，不能代替；play/leave/chat 不構成返回。BE-24～25 保留實際整合。 |
| DB-07：第 5 秒仍在線的當前玩家落子 | 比較 T+4.999/5/5.001 的同條件，目標後首讀棋步與在線時間。錯誤允許第 2 手由 DB-07 的首讀抓到 | B2、Service play、Store play 可保留當前玩家、game ID、手數、合法欄和拒絕分支；選隔離 Store。同步與評估可能已暫停且掩護落子漏判，評估沒有對局請求角色，領域 play 無持久化，均排除。FE-05 保留畫面停用。 |
| DB-08、BE-22 到期者為應行棋方；DB-09、BE-22 在線者為應行棋方 | 保持合法欄、手數和操作人。DB-08、DB-09 各從 savedGame 首讀 timeout／小華勝，members/moves 保持原值。即使拒絕回應正確，交易回滾仍會讀到 in_progress | 兩種角色各自採 Store play；B2 保留不同的 HTTP 拒絕碼。Service play 的注入和隔離接線未完整提供。sync/assessRooms 可先保存 timeout，故只排除或隔離，不能代替兩種角色的落子；domain finish/addMove 缺少身分或交易。 |
| DB-10：尚可返回但暫離者是應行棋方 | T+30 小華 T+10；首讀 lastSeenAt=T+10、in_progress、原棋步，抓到落子誤續期並誤判小華勝 | B2、Service play、Store play 可帶入相同角色與合法棋步；選 Store。sync 會真續期並改判，assessRooms 不會執行落子；二者都可能掩蓋落子沒有判定等待，且 savedGame 只證未裁定，沒有保存 room.status 的唯讀欄位。 |
| DB-15：無玩家參與的第二席到期 | T+39.999 未裁定，T+40 純評估後首讀 void，無人續期或觸發其他交易 | Store assessRooms 是已知可主動安排的公共交易。online Scheduler 須實際調度但只有註解摘錄，Service 的同名方法由同套件可呼叫未能確定公開；domain evaluate 無提交；任何玩家 API 均改變發起者。 |
| DB-16、DB-17、DB-18、DB-19、BE-23：離房角色分支 | 到期拒絕仍保存在線對手勝；在線者離房保留自己的逾時勝；到期者遇暫離對手保持等待；仍可返回的暫離者離房是認輸，而非小華同步勝。首次 savedGame/members/moves 分別比對結果、席位及時點 | B3、Service leave、Store leave 保留相同成員資格。各角色分開在 Store 隔離；B3 驗實際授權和離房回應。評估可代為保存逾時但不能離房；sync 可能使暫離者變在線；域層 resign 或 finish 無有效席位變更及真正提交。DB-18 仍 in_progress 可揭露誤裁定，沒有公開唯讀 room.status 證明保存的 paused。 |
| BE-28～BE-35、BE-40、FE-07：訊息、重送、恢復 | 先從合法 GET 讀訊息順序與原文字；BE-34 查保存序號與首次收據；BE-35 在合法 GET 後讀時間仍 T0，GET 為唯讀；原整合保留 | B4 POST 是唯一有合約的提交入口。GET 只讀訊息；sync 可以看訊息但會續期，不能當時間首讀。參考 Controller 無可用宣告，Service 和 Store 無公開聊天提交方法，DBML 只描述保存。 |
| BE-36：發訊息者到期而對手在線；BE-37：發訊息者在線而對手到期 | BE-36 保留 403、不增訊息及首讀 timeout；BE-37 保留 200、第三筆與快照／首讀 timeout。members 證時間不重設 | 分別比較同身分與同訊息的 B4 POST，其他 public Service/Store、領域均無發訊息操作。GET 不會提交；sync/play/leave/assessRooms 可另提交 timeout，均不能保留訊息效果。停頁面請求但無調度／寫入者證據，B4 本身提交未證明。 |
| BE-38：發訊息者尚可返回但暫離；BE-39：雙席到期 | BE-38 200、第三筆、回應 paused、時點原值；BE-39 403、保存 void。首讀可發現偷續期與錯裁定，BE-38 的合法 GET 另外確認訊息寫入 | B4 POST 保留授權與時點。GET 只讀；sync 會在 BE-38 改變角色在線資格，也可替 BE-39 保存作廢；assessRooms 也可替 BE-39 保存作廢或替 BE-38 保持等待。其他公開命令沒有發訊息效果。B4 缺隔離證據與保存 room.status 的唯讀接口。 |
| BE-25、BE-40、FE-05、FE-07：重啟或重整；FE-02：晚到舊狀態 | 同資料庫、本來的身分與已保存資料；FE-02 在舊版本剛送達後先看新盤是否回退 | 同步是恢復本身，不能以單純保存讀取取代；Store 也無瀏覽器原頁權限。畫面除目標版本外暫緩交付後續同步，避免另一次新快照修復，動態讀 revision，不固定系統產生值。 |

- savedGame 可確認保存的結果及棋步，不能檢查獨立保存的 room.status=paused。DB-07、DB-10、DB-12、DB-15 第一時點、DB-18 和 BE-38 的可證明範圍限於該案的公開回應及可讀持久欄位。封裝的領域快照不提供真 MySQL 已保存狀態。排程在 HTTP 案中仍可能在首讀前寫入，故 BE-22～24、BE-36～39 不證操作本身寫入時點。
- BE-19 的最小反例是離房已釋位但略過清除準備，後續補位順便清除。加入前 members 必須只含未準備的小明，因此能分辨。BE-21 的最小反例是首請求回合法收據但漏存判決，重送才寫入；首請求與重送之間保存的 resignation 必須已可讀。FE-02 的最小反例是舊盤一度覆蓋，隨後新輪詢修復；隔離兩次交付之間的其他回應，第二次畫面仍必須保留 1 手。

- BE-39 的雙方原席均到期。GET 合約只允許仍有會籍的原席，規劃資料沒有確認雙席逾期作廢之後可供取證的合法讀取者或唯讀訊息 Store。BE-39 保護 403、裁定、棋步與在線時間。拒絕訊息未寫入另由 BE-36 在線對手的合法 GET 保護該案前提。它不能代替 BE-39 的雙席到期前提。
- 案例前提的競合使用實際請求，不把同時起跑當成重疊提交已發生的證明。參考宣告未提供房鎖／提交點控制器或可公開核對的交易事件順序。BE-03、BE-08、BE-34 斷言並送結果，BE-27 斷言兩種可控順序的已確認終局。
- 兩個回合門檻與場景角色以可控時鐘和明列同步安排做前提。DB 先讀 sessions 以外的公開持久結果。HTTP 與雙頁應用尚待建置，前景輪詢、確切停用和回复交付控制尚待執行驗證。
