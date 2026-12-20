# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[spec.md](spec.md)、[plan.md](plan.md)、[techstack.md](techstack.md)、[research.md](research.md)、[OpenAPI](contracts/openapi.yaml)、[DBML](data/data-model.dbml)、[UI 規劃](ui/plan.md)。公開入口的能力依 research.md §3–4 及其引用的本地參考。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單依 spec.md 首版範疇排除。FR、NFR、SC 均有對應案例，個別觀測限制見「風險與未涵蓋」。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 提供房間、席位、開局與行棋。 |
| 2 | US2 離線後在期限內續局 | US1 | 使用合法開局及已確認盤面作為續局起點。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 使用已確認棋局、房內身分和續局時序，驗證訊息保存及期限內外的送訊。 |

- US1 → US2 → US3 與 spec 的優先序相同。跨故事的訊息恢復及發訊期限安排在 US3。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §2–5 | US1、US2、US3 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2–5 | US1、US2、US3 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md O3、§4–5 | US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml 的 createRoom、joinRoom、markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml 的 playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml 的 info.description、syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml 的 info.description、sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml 的 TableGroup d1_room_membership | US1～US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml 的 TableGroup d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml 的 TableGroup d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml 的 TableGroup d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、公開領域方法、Spring Boot HTTP 與 Testcontainers MySQL 8.4、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium，真 Vue、HTTP、MySQL；兩位玩家使用不同的瀏覽器情境 | `npm --prefix connect-four/frontend run test:e2e` |

D1～D3 透過公開 Store 讀取持久狀態。D4 的公開讀寫採合約的 GET／POST messages，參考宣告尚無可獨立呼叫的 D4 方法。介面與工具見 plan.md 及 research.md §4。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| OnlineRoomStore.createRoom、addMember、members、createGame、addMove、moves、savedGame | D1、D2、D3 | 真 MySQL 席位、棋步與結果的回讀；members 可讀最後在線 | Bearer 解析與 HTTP 映射、房間狀態本身 |
| OnlineRoomStore.play、leave、sync、assessRooms | D1、D2、D3 | 使用同一持久層及時間評估隔離命令寫入；members、moves、savedGame 可做首讀 | HTTP 認證與映射、排程是否啟動；公開讀取無獨立房態欄位 |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1 | 准入、準備、收據、併發與授權 | 瀏覽器提示 |
| POST /api/online/rooms/{roomId}/moves | B2 | 行棋合法性、裁定、棋步收據與期限回應 | 排程可能搶先完成裁定 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 席位、等待、重啟回讀與認輸；sync 也可續期、裁定 | sync 無法當作先前操作的唯讀證據；leave 成功無房間快照 |
| GET 與 POST /api/online/rooms/{roomId}/messages | B4、D4 | 會員讀寫、排序、重送、回讀及期限操作 | 純文字 DOM、排程與送訊之間的個別寫入歸因 |
| 模式選單、建房、加入、準備與棋盤；原頁重整、離房與聊天 | F1、F2、F3、F4 | 雙頁同房、棋盤、操作資格、提示與純文字 | 精準交易順序、背景評估寫入歸因 |

直接 Store 由本地參考的 OnlineRoomStore(Connections) 與 OnlineTestEnvironment.connect 建構。只啟動資料庫即可執行直接 Store 案例，HTTP Spring context 尚未啟動，因此 OnlinePresenceScheduler 無法介入。Store 的成員操作仍使用已配對的 tokenHash。單獨服務構造與完整授權接線目前沒有足夠證據。

## 測試資料與環境

### 環境

- **資料庫**：各案例用全新 Testcontainers MySQL 8.4 的 connect_four_test，啟動後套用 Flyway；重啟案例在案例內保留同一資料庫。後端參考環境可使用分配的 HTTP 埠，雙頁使用隔離的 8194、5194（research.md §2、§4）。
- **時間**：業務時鐘起於 2026-12-13T00:00:00Z（下稱 t=0）；按案例推進至指定秒或毫秒。直接 Store 組只開 MySQL 並使用同一基準，不啟動 HTTP 或定時評估，除非案例指定直接評估。單純注入時鐘不能隔離 HTTP 排程。NFR 使用雙前景頁及同一單調時鐘，無模擬網路延遲。
- **首手**：一般測試指定房主小明先手；首手分支以來源可控的另一個輸出檢驗；畫面若無注入，依首手提示指定「先手／後手」，棋譜及期望不變。
- **身分與請求**：小明、小華、小美三份獨立分頁 Bearer 憑證。HTTP 所有命令各用新的 UUID operationId，指定重送、重疊或衝突時才沿用原 ID。房間、席位、棋局、房碼由開房／加入／準備回應取得。Store 案自備固定測試 UUID：房、紅席、黃席、棋局依序為 00000000-0000-4000-8000-000000000001 至 00000000-0000-4000-8000-000000000004；Store tokenHash 為 32 個 0x11、0x22（小明、小華），房碼 K7M4PX。Store 各新操作用自己的 UUID 和固定 32 個 0x33 的摘要；重送沿用同一值。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席 | 小明位於 K7M4PX，t=0 | 空 MySQL 以 OnlineRoomStore.createRoom(房 UUID, K7M4PX, 紅席 UUID, 小明, 小明 tokenHash, t=0) 建立 | US1 DB-01 之後 |
| Store 一手局 | 小明紅、小華黃；已確認第 1 手欄 1 | Store 單席；addMember(房 UUID, 黃席 UUID, 小華, YELLOW, 小華 tokenHash, t=0)，createGame(房 UUID, 棋局 UUID, 紅席 UUID, t=0)，addMove(棋局 UUID, 1, 1) | US1 DB-02 之後 |
| Store 錯開在線 | Store 一手局；小明最後在線 t=0，小華 t=27 | Store 一手局；小華於 t=27 呼叫 OnlineRoomStore.sync(房 UUID, 小華 tokenHash, 時鐘) | US2 DB-03 之後 |
| HTTP 單席房 | 小明建房，回應有房碼與身分 | 小明 POST /api/online/rooms，body 含新 operationId、nickname=小明 | US1 BE-01 之後 |
| HTTP 雙席房 | 小明、小華皆未準備 | HTTP 單席房；小華 POST /api/online/rooms/join，body 含新 operationId、房碼、nickname=小華 | US1 BE-03 之後 |
| HTTP 空盤 | 小明先手，雙方仍在線 | HTTP 雙席房；小明、小華各 POST /api/online/rooms/{roomId}/ready，body 各含新 operationId，時間 t=0 | US1 BE-06 之後 |
| HTTP 一手局 | 紅底欄 1，輪到小華 | HTTP 空盤；小明 POST /api/online/rooms/{roomId}/moves，body 含新 operationId、原 gameId、turnNumber=1、columnNumber=1 | US1 BE-07 之後 |
| HTTP 錯開在線 | HTTP 一手局，小明最後在線 t=0、小華 t=27 | HTTP 一手局；小華於 t=27 POST /api/online/rooms/{roomId}/sync；其餘頁面不輪詢 | US2 BE-21 之後 |
| 瀏覽器雙頁房 | 相互獨立的兩個頁面，已準備並開局 | 兩頁走「線上雙人」；小明輸入暱稱並建房，小華用畫面的房碼與自己暱稱加入，兩頁點「準備」 | US1 FE-01 之後 |
| HTTP 一則訊息 | HTTP 一手局，訊息只有小明的「你好」 | 小明 POST /api/online/rooms/{roomId}/messages，body 含新 operationId、messageText=你好 | US3 BE-35 之後 |

棋步座標以底列為第 1 列。API 的 board 由頂列讀起。US2、US3 的時間以原 t=0 與測試中明示的 sync 為準，t=30 恰好到期。

以下每個棋譜由先手交替從左至右依數字落欄；各前綴均未終局，只有末手裁定。

| 棋譜 | 欄序列 | 末手 |
| --- | --- | --- |
| 直連四 | 1、2、1、2、1、2、1 | 第 7 手，欄 1 列 4 |
| 橫連四 | 3、7、6、6、5、2、4 | 第 7 手，欄 4 列 1 |
| 正斜連四 | 5、3、5、5、5、1、3、4、2、4、4 | 第 11 手，欄 4 列 3 |
| 反斜連四 | 5、5、6、4、6、6、7、4、5、4、4 | 第 11 手，欄 4 列 4 |
| 和局 | 7、4、4、4、3、5、7、7、4、4、6、1、2、1、7、6、4、1、2、2、1、5、6、6、5、2、1、3、2、7、3、5、3、5、6、3、2、5、7、6、3、1 | 第 42 手，欄 1 列 6，無連四 |
| 滿盤連四 | 6、6、7、6、6、1、1、5、7、1、6、1、4、7、1、3、6、4、7、2、2、5、5、5、3、1、2、2、3、3、7、4、7、3、2、5、4、4、3、5、2、4 | 第 42 手，欄 4 列 6，小華連四 |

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

- 「等於」「相同」「維持」逐值比較。棋盤比對 42 個格，棋步及訊息按原順序比較；成員名單按身分比對、忽略返回次序。「只有」「恰有」同時檢查筆數及每個值。
- 「不含／沒有」表示在完整觀測值中不存在該筆或該內容。指定 null 檢查欄位仍在且值為 null。頁面文字採對應控制項或可見狀態的文字；「鎖盤」指七欄都停用。
- 「先回應／立即首讀」依事件次序觀測，先擷取目標回應，緊接以指定讀取通道取樣；不等待輪詢修正。HTTP 延遲以毫秒比較，上限含等於。
- 棋譜各手的 body 為該手的新 operationId、準備回應的 gameId、從 1 起的 turnNumber 及表中的 columnNumber；除特別指定外，測試以後端時間 t=0 連續提交該棋譜。

### US1 與朋友從建房玩到終局

#### DB-01 建房席位讀回

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止建房提交後遺失原席位
- **前置條件**：環境段「資料庫」「身分與請求」
- **輸入**：createRoom(房 UUID, K7M4PX, 紅席 UUID, 小明, 小明 tokenHash, t=0)
- **觀測通道**：首讀 members(房 UUID)
- **預期輸出**：恰有紅席 UUID、小明、RED、ready=false，最後在線等於 t=0
- **必須不變**：無，建房前沒有席位
- **預期 Red**：成員清單為空
- **需求依據**：FR-001、FR-015

#### DB-02 已寫棋步依序回讀

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.addMember、createGame、addMove、moves、savedGame
- **意圖**：防止已確認棋步在重新讀取時遺失
- **前置條件**：Fixture「Store 單席」；依「Store 一手局」建立方式加入小華並建立空局
- **輸入**：addMove(棋局 UUID, 1, 1)
- **觀測通道**：首讀 moves(棋局 UUID) 及 savedGame(房 UUID)
- **預期輸出**：兩個讀法皆恰有第 1 手欄 1 的棋步
- **必須不變**：savedGame 仍為原棋局、原先手、in_progress、無勝方
- **預期 Red**：savedGame 無已確認棋步
- **需求依據**：FR-005、FR-015

#### BE-01 建房回傳席位

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止開房未分配房主席位
- **前置條件**：環境段「身分與請求」「資料庫」
- **輸入**：小明送 {operationId: 新 UUID, nickname: 小明}
- **觀測通道**：回應
- **預期輸出**：201；room.code 為非空房碼，room.members 恰有小明，room.youMemberId 等於該席
- **必須不變**：無，建房前無該房
- **預期 Red**：201 但 members 空
- **需求依據**：FR-001、US1-1

#### BE-02 建房重送取原收據

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止回應遺失後重送另開房
- **前置條件**：Fixture「HTTP 單席房」；保留原請求與回應
- **輸入**：以原小明憑證重送原 body
- **觀測通道**：兩次建房回應
- **預期輸出**：201，receipt 等於原收據
- **必須不變**：room.id、room.code、room.youMemberId 等於原值
- **預期 Red**：兩次 201 的 room.id 不同
- **需求依據**：FR-001、FR-016

#### BE-03 原房碼加入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止加入另分配房間
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小華送 {operationId: 新 UUID, code: 原房碼, nickname: 小華}
- **觀測通道**：回應
- **預期輸出**：201，room.id 等於原房；members 恰有小明、小華且分席，youMemberId 等於小華席位
- **必須不變**：房碼、小明原席位保持
- **預期 Red**：小華看到另一個 room.id
- **需求依據**：FR-001、FR-002、US1-1

#### BE-04 最後一席競爭與同操作重送

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止並行加入分配超額席位
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小華同時送兩份相同 {operationId: 小華新 UUID, code: 房碼, nickname: 小華}；小美重疊送 {operationId: 小美新 UUID, code: 房碼, nickname: 小美}
- **觀測通道**：三份回應及 members(原房) 首讀
- **預期輸出**：兩位候選僅一位入席，另一位 409 ROOM_FULL；小華成功時兩份 201 的 receipt 一致；小華失敗時兩份均 409 ROOM_FULL；保存成員恰有兩席
- **必須不變**：小明的原席位與暱稱維持
- **預期 Red**：兩個候選都取得成功或成功重送得到不同席位
- **需求依據**：FR-002、FR-016、US1-2

#### BE-05 不存在的房碼

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止未知房碼被當作可加入
- **前置條件**：環境段「資料庫」「身分與請求」
- **輸入**：小美送 {operationId: 新 UUID, code: K7M4PX, nickname: 小美}
- **觀測通道**：回應
- **預期輸出**：404，code=ROOM_NOT_FOUND
- **必須不變**：無，空資料庫不存在該房
- **預期 Red**：201 並有席位
- **需求依據**：FR-002、US1-2

#### BE-06 各自準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止第二席的準備重送建立第二棋局
- **前置條件**：Fixture「HTTP 雙席房」；先手分別用環境段「首手」的兩種來源，各用新房
- **輸入**：小明送 {operationId: 小明新 UUID}；再同時送兩份小華 {operationId: 小華新 UUID}，最後另送小華新 UUID 準備
- **觀測通道**：各回應；savedGame(房 ID)
- **預期輸出**：第一席回應 ready=true、小華 ready=false 且 game=null；兩份第二席回應 200、同一收據與棋局，預期先手等於各自控制結果、moveCount=0、42 格空、turnNumber=1；新 UUID 後仍只有原棋局
- **必須不變**：兩席身分維持
- **預期 Red**：重送後出現第二個 game.id 或先手改變
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 合法首手遵守重力與換手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法落子沒有推進棋盤及新回合
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明送 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 1, columnNumber: 1}
- **觀測通道**：回應；moves(原棋局)
- **預期輸出**：200，lastMove=(手1,欄1,列1,red)，底列欄 1 為紅、其餘 41 格空；moveCount=1，turnNumber=2，currentMemberId 等於小華；保存恰有第 1 手欄 1
- **必須不變**：game.id 維持，result 仍 in_progress
- **預期 Red**：回應或保存顯示錯列，回合仍小明
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-08 同一落子併送與晚重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止同一棋步收據在競爭與重送時重複生效
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明同時送兩份 {operationId: 同一新 UUID, gameId: 原棋局, turnNumber: 1, columnNumber: 1}；首讀後小華合法下第 2 手欄 2；小明重送首份 body
- **觀測通道**：各回應；併送後立即及晚重送後讀 moves(原棋局)
- **預期輸出**：最初兩份 200 與 receipt 一致；首次保存只一手、盤面一顆、只換到小華一次；晚重送仍為首手收據，room 為當前兩手盤
- **必須不變**：晚重送前已確認的兩手與輪替維持
- **預期 Red**：首次保存出現第二顆或晚重送把快照還原成一手
- **需求依據**：FR-005、FR-016、SC-003

#### BE-09 操作識別不得改用其他輸入

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止同一操作 ID 被用於另一意圖
- **前置條件**：Fixture「HTTP 一手局」；保留首手操作 ID；針對跨房樣本，小明以另一個新操作 ID 建另一個房並等小美加入與準備，以同一小明憑證成為兩間房的合法席位
- **輸入**：小明用首手 ID 送 {operationId: 首手 ID, gameId: 原棋局, turnNumber: 1, columnNumber: 2}；各自隔離另驗同 ID 呼叫 ready（原房）與 moves（另一合法棋局）
- **觀測通道**：拒絕回應；受影響房的 moves 與 savedGame；跨房使用不同棋局 ID 及該局第 1 手欄 1
- **預期輸出**：409，code=OPERATION_CONFLICT
- **必須不變**：已確認的首手與各房棋局不變
- **預期 Red**：取回首手收據或第 1 手變欄 2
- **需求依據**：FR-016

#### BE-10 非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止 WRONG_TURN 的落子進入已確認棋步
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小華 送 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 1, columnNumber: 1}
- **觀測通道**：拒絕回應；立即唯讀 members(原房)、moves(原棋局) 與 savedGame(原房)
- **預期輸出**：409，code=WRONG_TURN
- **必須不變**：盤面所依據的棋步、手數與已保存結果維持原值
- **預期 Red**：回傳拒絕，但至少多保存一手
- **需求依據**：FR-005、US1-5

#### BE-11 錯手數／棋局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止 STALE_TURN 的落子進入已確認棋步
- **前置條件**：Fixture「HTTP 一手局」；另建立一個空盤以取得不同 gameId
- **輸入**：小華 送 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 1, columnNumber: 2}；另一獨立重建樣本送原欄、turnNumber=2、另一棋局的 gameId
- **觀測通道**：拒絕回應；立即唯讀 members(原房)、moves(原棋局) 與 savedGame(原房)
- **預期輸出**：409，code=STALE_TURN
- **必須不變**：盤面所依據的棋步、手數與已保存結果維持原值
- **預期 Red**：回傳拒絕，但至少多保存一手
- **需求依據**：FR-005、US1-5

#### BE-12 越界欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止 INVALID_COLUMN 的落子進入已確認棋步
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明 送 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 1, columnNumber: 0 與 8}
- **觀測通道**：拒絕回應；立即唯讀 members(原房)、moves(原棋局) 與 savedGame(原房)
- **預期輸出**：400，code=INVALID_COLUMN
- **必須不變**：盤面所依據的棋步、手數與已保存結果維持原值
- **預期 Red**：回傳拒絕，但至少多保存一手
- **需求依據**：FR-005、US1-5

#### BE-13 滿欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止 COLUMN_FULL 的落子進入已確認棋步
- **前置條件**：Fixture「HTTP 空盤」；雙方先用合法 HTTP 落子交替填滿欄 3，共 6 手
- **輸入**：小明 送 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 7, columnNumber: 3}
- **觀測通道**：拒絕回應；立即唯讀 members(原房)、moves(原棋局) 與 savedGame(原房)
- **預期輸出**：409，code=COLUMN_FULL
- **必須不變**：盤面所依據的棋步、手數與已保存結果維持原值
- **預期 Red**：回傳拒絕，但至少多保存一手
- **需求依據**：FR-005、US1-5

#### BE-14 建房外身分落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止 ROOM_FORBIDDEN 的落子進入已確認棋步
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小美 送 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 1, columnNumber: 1}
- **觀測通道**：拒絕回應；立即唯讀 members(原房)、moves(原棋局) 與 savedGame(原房)
- **預期輸出**：403，code=ROOM_FORBIDDEN
- **必須不變**：盤面所依據的棋步、手數與已保存結果維持原值
- **預期 Red**：回傳拒絕，但至少多保存一手
- **需求依據**：FR-005、US1-5、FR-016

#### BE-15 連四的方向與最後一格優先

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止實際連四未裁定為該手玩家獲勝
- **前置條件**：Fixture「HTTP 空盤」；下列每個棋譜以新房依序走至倒數一手
- **輸入**：交替送四個方向與滿盤連四棋譜的末手，各含新 operationId、原 gameId、棋譜手數與欄
- **觀測通道**：末手回應；savedGame(原房)
- **預期輸出**：200；狀態 finished，result=connect_four，勝方為該末手玩家；七手直線、七手橫線、兩個十一手斜線分別小明獲勝，滿盤第 42 手為小華獲勝；終局 currentMemberId、turnNumber 為 null
- **必須不變**：末手前的棋步與落點保留
- **預期 Red**：其中一方向保持 in_progress，或第 42 手被判 draw
- **需求依據**：FR-006、FR-015、US1-6

#### BE-16 無連四滿盤判和

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止無連四的滿盤沒有和局
- **前置條件**：Fixture「HTTP 空盤」；依和局棋譜走前 41 手
- **輸入**：小華送 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 42, columnNumber: 1}
- **觀測通道**：回應；savedGame(原房)
- **預期輸出**：200、finished、第 42 手已確認、draw、winnerMemberId=null，currentMemberId、turnNumber 為 null
- **必須不變**：前 41 手與落點維持
- **預期 Red**：遊戲仍可繼續或指出一位勝方
- **需求依據**：FR-006、US1-6

#### BE-17 終局抗後續落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止已完成結果被晚到的手覆蓋
- **前置條件**：Fixture「HTTP 空盤」；走完直連四棋譜
- **輸入**：小華送 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 8, columnNumber: 2}
- **觀測通道**：拒絕回應；savedGame(原房)
- **預期輸出**：409，code=GAME_FINISHED
- **必須不變**：7 手，結果 connect_four，原勝方維持
- **預期 Red**：保存變成 8 手或變更勝方
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-18 等候離席可補位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止剩餘席位在補人後沿用舊準備
- **前置條件**：Fixture「HTTP 雙席房」；小明先準備
- **輸入**：小華送 {operationId: 新 UUID}；依原 body 重送，首讀後小美用原房碼和暱稱小美送新加入操作
- **觀測通道**：離房回應、members(原房) 首讀、小美加入回應
- **預期輸出**：兩次 200、相同 receipt、room=null；首讀只有小明且 ready=false；小美取得空席，雙方均未準備
- **必須不變**：小明席位、原房及原房碼維持
- **預期 Red**：補位後小明仍為 ready=true
- **需求依據**：FR-007、FR-016、US1-7

#### BE-19 最後一席離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止關房後仍接受原房碼
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小明送 {operationId: 新 UUID}；小美以原房碼送 {operationId: 新 UUID, code: 原房碼, nickname: 小美} 至加入
- **觀測通道**：離房和加入回應；members(原房)
- **預期輸出**：離房 200、room=null；成員空；加入 404 ROOM_NOT_FOUND
- **必須不變**：無，唯一席位釋出
- **預期 Red**：加入回 201 或仍有活躍席位
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-20 房外不得準備

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止持房碼的訪客改寫準備
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小美送 {operationId: 新 UUID}
- **觀測通道**：回應、members(原房)、savedGame(原房)
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：原兩席未準備；仍無棋局
- **預期 Red**：任一席位準備狀態改變
- **需求依據**：FR-016

#### FE-01 兩頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B3／建房、加入、準備及棋盤
- **意圖**：防止兩個獨立分頁無法玩完同一局
- **前置條件**：環境段「資料庫」「首手」；兩個前景瀏覽器情境
- **輸入**：
  1. 小明選「線上雙人」，輸入「暱稱」小明，按「建立房間」。
  2. 小華選「線上雙人」，輸入小華與小明頁顯示的「房碼」，按「加入房間」。
  3. 兩頁各按「準備」，小華用同一操作識別重送準備請求。
  4. 依先手與後手交替操作欄 1、2、1、2、1、2。
  5. 先手按欄 1 落第 7 手。
- **觀測通道**：雙頁房碼、座位、棋盤、回合與按鈕；前六手的落子成功確認回應時間和對手畫面更新完成時間
- **預期輸出**：
  1. 小明看到系統產生的房碼、自己的席位和「等待朋友加入」。
  2. 兩頁同一房碼並各顯示小明與小華的原席位。
  3. 兩頁只有一個相同空盤，顯示相同先手；僅先手能落子。
  4. 每手依重力累積，兩頁棋盤與手數一致。每次成功確認到對手看見相同落點及「輪到你了」不超過 2 秒；上一手玩家顯示「等待對手落子」且不能落子。
  5. 兩頁皆看到七手盤、欄 1 垂直四連與同一先手獲勝，皆鎖盤。
- **必須不變**：房碼、雙席及各步已確認棋子位置維持
- **預期 Red**：第 7 手只有一頁顯示勝方，或對手在任一合法中間手晚於 2 秒才看到新回合
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊盤保持新版本

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤與同房同步回應
- **意圖**：防止晚到的舊回應回退玩家畫面
- **前置條件**：Fixture「瀏覽器雙頁房」；延遲交付第一手之後、第二手之前的同房同步回應；其餘正常同步
- **輸入**：先手欄 1、後手欄 2；目標頁看到兩手盤後才交付原先的一手盤回應
- **觀測通道**：目標頁的棋盤、手數、回合、可用欄，及兩份回應的同房 revision 次序
- **預期輸出**：舊盤交付後仍顯示兩手且僅當前方可落子
- **必須不變**：已確認的兩顆棋、手數及新回合保持
- **預期 Red**：一手盤覆蓋第二顆棋或顯示對手回合
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式入口可走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口使既有模式無法繼續走棋
- **前置條件**：環境段「資料庫」；新頁初始在模式選單
- **輸入**：按「同機雙人」，走欄 1、2，回模式選單；另一樣本按「人機對戰」，玩家走欄 1
- **觀測通道**：兩模式的棋盤、回合與按鈕
- **預期輸出**：同機棋盤紅黃交替各一顆；人機顯示玩家與電腦，電腦走棋期間禁用輸入，完成後盤面含兩方棋子
- **必須不變**：無，切入新局才建立盤面
- **預期 Red**：同機不能交替或玩家能在電腦回合送手
- **需求依據**：FR-017、US1-8

#### FE-04 線上房間的棋桌樣式

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋桌套用錯誤視覺樣式
- **前置條件**：Fixture「瀏覽器雙頁房」
- **輸入**：先手欄 1、後手欄 2
- **觀測通道**：線上背景、棋子及計算後字體與欄位控制
- **預期輸出**：背景 #0B1630，紅 #F76472、黃 #FFD15C，字型列表為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；欄位可聚焦且席位有文字名稱
- **必須不變**：兩席暱稱保持
- **預期 Red**：背景錯色或紅黃棋顏色不符合規格
- **需求依據**：FR-018、US1-8

#### FE-05 房滿及失效房碼顯示拒絕原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止無法加入時未顯示可理解的原因
- **前置條件**：Fixture「HTTP 雙席房」及環境段「身分與請求」的第三頁；失效分支以「HTTP 單席房」先由唯一席位透過 leave 關房
- **輸入**：小美從「線上雙人」輸入暱稱小美與各自的房碼，按「加入房間」
- **觀測通道**：小美的入房表單與當次拒絕提示
- **預期輸出**：滿房顯示「房間已滿」；關房顯示「找不到房間，或房碼已失效」；小美仍在表單
- **必須不變**：滿房的原兩席及身分維持
- **預期 Red**：小美未加入但畫面沒有原因或顯示錯誤原因
- **需求依據**：FR-002、FR-007、US1-2、US1-7

### US2 離線後在期限內續局

#### DB-03 未逾期同步確認小華在線

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members
- **意圖**：防止僅同步回應更新在線卻沒保存
- **前置條件**：Fixture「Store 一手局」；無背景評估
- **輸入**：小華呼叫 sync(房 UUID, 小華 tokenHash, t=27 的時鐘)
- **觀測通道**：sync 回傳及 members(房 UUID) 首讀
- **預期輸出**：回傳屬小華；小華最後在線寫入 t=27
- **必須不變**：小明最後在線 t=0；同一盤面、原席位與手數
- **預期 Red**：小華回傳在線但讀到最後在線仍為 t=0
- **需求依據**：FR-009、FR-010、FR-015

#### DB-04 直接定時評估保存新裁定

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.assessRooms、savedGame
- **意圖**：防止時間處理只算出終局卻不提交
- **前置條件**：Fixture「Store 錯開在線」用於單方，Fixture「Store 一手局」用於雙方；沒有 HTTP 與其他評估
- **輸入**：直接 assessRooms(t=29.999) 首讀；同一房再 assessRooms(t=30) 首讀；在 t=60 再評估
- **觀測通道**：每次只讀 members、moves、savedGame
- **預期輸出**：t=29.999 仍 in_progress；t=30 第一組 timeout、勝方小華，第二組 void、無勝方；t=60 保持已裁定
- **必須不變**：手數 1、原欄 1、兩席最後在線原值維持
- **預期 Red**：t=30 唯讀仍 in_progress，或 t=60 將原 timeout 改為 void
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-05 落子首次保存期限裁定（對手在線）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame
- **意圖**：防止落子於到期時回傳後漏存應有終局
- **前置條件**：Fixture「Store 錯開在線」；為固定小明確為當前玩家，先在 t=0 以 addMove(棋局 UUID, 2, 2) 保存小華第 2 手；無 HTTP、其他玩家操作及背景評估
- **輸入**：t=30，小華距最後在線 3 秒；由原席位小明呼叫 play(房 UUID, 小明 tokenHash, 新 operationId, 摘要, 棋局 UUID, 3, 1, t=30)
- **觀測通道**：目標命令返回或拒絕後第一個外部動作讀取 members(原房)、moves(原棋局)、savedGame(原房)；不呼叫 sync 或定時評估作為取證
- **預期輸出**：保存結果 timeout、勝方為小華，即使操作被拒絕亦已保存；已到期席位不續期
- **必須不變**：既有棋步、席位與兩席最後在線保持原值
- **預期 Red**：命令返回後 savedGame 仍 in_progress，或誤判 resignation
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-06 離開首次保存期限裁定（對手在線）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame
- **意圖**：防止離開於到期時回傳後漏存應有終局
- **前置條件**：Fixture「Store 錯開在線」；無 HTTP、其他玩家操作及背景評估
- **輸入**：t=30，小華距最後在線 3 秒；由原席位小明呼叫 leave(房 UUID, 小明 tokenHash, 新 operationId, 摘要, t=30 的時鐘)
- **觀測通道**：目標命令返回或拒絕後第一個外部動作讀取 members(原房)、moves(原棋局)、savedGame(原房)；不呼叫 sync 或定時評估作為取證
- **預期輸出**：保存結果 timeout、勝方為小華，即使操作被拒絕亦已保存；已到期席位不續期
- **必須不變**：既有棋步、席位與兩席最後在線保持原值
- **預期 Red**：命令返回後 savedGame 仍 in_progress，或誤判 resignation
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-07 同步首次保存期限裁定（對手在線）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame
- **意圖**：防止同步於到期時回傳後漏存應有終局
- **前置條件**：Fixture「Store 錯開在線」；無 HTTP、其他玩家操作及背景評估
- **輸入**：t=30，小華距最後在線 3 秒；由原席位小明呼叫 sync(房 UUID, 小明 tokenHash, t=30 的時鐘)
- **觀測通道**：目標命令返回或拒絕後第一個外部動作讀取 members(原房)、moves(原棋局)、savedGame(原房)；不呼叫 sync 或定時評估作為取證
- **預期輸出**：保存結果 timeout、勝方為小華，即使操作被拒絕亦已保存；已到期席位不續期
- **必須不變**：既有棋步、席位與兩席最後在線保持原值
- **預期 Red**：命令返回後 savedGame 仍 in_progress，或誤判 resignation
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-08 落子首次保存期限裁定（雙方到期）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame
- **意圖**：防止落子於到期時回傳後漏存應有終局
- **前置條件**：Fixture「Store 一手局」；為固定小明確為當前玩家，先在 t=0 以 addMove(棋局 UUID, 2, 2) 保存小華第 2 手；無 HTTP、其他玩家操作及背景評估
- **輸入**：t=30，兩人同時到期；由原席位小明呼叫 play(房 UUID, 小明 tokenHash, 新 operationId, 摘要, 棋局 UUID, 3, 1, t=30)
- **觀測通道**：目標命令返回或拒絕後第一個外部動作讀取 members(原房)、moves(原棋局)、savedGame(原房)；不呼叫 sync 或定時評估作為取證
- **預期輸出**：保存結果 void、無勝方，即使操作被拒絕亦已保存；已到期席位不續期
- **必須不變**：既有棋步、席位與兩席最後在線保持原值
- **預期 Red**：命令返回後 savedGame 仍 in_progress，或誤判 resignation
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-09 離開首次保存期限裁定（雙方到期）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame
- **意圖**：防止離開於到期時回傳後漏存應有終局
- **前置條件**：Fixture「Store 一手局」；無 HTTP、其他玩家操作及背景評估
- **輸入**：t=30，兩人同時到期；由原席位小明呼叫 leave(房 UUID, 小明 tokenHash, 新 operationId, 摘要, t=30 的時鐘)
- **觀測通道**：目標命令返回或拒絕後第一個外部動作讀取 members(原房)、moves(原棋局)、savedGame(原房)；不呼叫 sync 或定時評估作為取證
- **預期輸出**：保存結果 void、無勝方，即使操作被拒絕亦已保存；已到期席位不續期
- **必須不變**：既有棋步、席位與兩席最後在線保持原值
- **預期 Red**：命令返回後 savedGame 仍 in_progress，或誤判 resignation
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 同步首次保存期限裁定（雙方到期）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame
- **意圖**：防止同步於到期時回傳後漏存應有終局
- **前置條件**：Fixture「Store 一手局」；無 HTTP、其他玩家操作及背景評估
- **輸入**：t=30，兩人同時到期；由原席位小明呼叫 sync(房 UUID, 小明 tokenHash, t=30 的時鐘)
- **觀測通道**：目標命令返回或拒絕後第一個外部動作讀取 members(原房)、moves(原棋局)、savedGame(原房)；不呼叫 sync 或定時評估作為取證
- **預期輸出**：保存結果 void、無勝方，即使操作被拒絕亦已保存；已到期席位不續期
- **必須不變**：既有棋步、席位與兩席最後在線保持原值
- **預期 Red**：命令返回後 savedGame 仍 in_progress，或誤判 resignation
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-11 落子不讓先到期者跨過資格線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、members
- **意圖**：防止到期的落子延長小明的重連期限
- **前置條件**：Fixture「Store 一手局」；t=0 先 addMove(棋局 UUID, 2, 2)，使小明輪到第 3 手；小華在 t=20 同步；無 HTTP、其他玩家操作及背景評估
- **輸入**：play(房 UUID, 小明 tokenHash, 新 operationId, 摘要, 棋局 UUID, 3, 1, t=30)；小華仍在期限內且離線
- **觀測通道**：命令完成後先讀 members(原房)、moves(原棋局)、savedGame(原房)；同步分支另讀其命令回傳
- **預期輸出**：小明最後在線仍 t=0；棋局尚無終局，sync 分支回 paused
- **必須不變**：小華最後在線 t=20，原房席與原有兩手保持
- **預期 Red**：小明最後在線被改成 t=30，或提前寫出終局
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 離開不讓先到期者跨過資格線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、members
- **意圖**：防止到期的離開延長小明的重連期限
- **前置條件**：Fixture「Store 一手局」；小華在 t=20 同步；無 HTTP、其他玩家操作及背景評估
- **輸入**：leave(房 UUID, 小明 tokenHash, 新 operationId, 摘要, t=30 的時鐘)；小華仍在期限內且離線
- **觀測通道**：命令完成後先讀 members(原房)、moves(原棋局)、savedGame(原房)；同步分支另讀其命令回傳
- **預期輸出**：小明最後在線仍 t=0；棋局尚無終局，sync 分支回 paused
- **必須不變**：小華最後在線 t=20，原房席、已確認的第 1 手保持
- **預期 Red**：小明最後在線被改成 t=30，或提前寫出終局
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 同步不讓先到期者跨過資格線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、members
- **意圖**：防止到期的同步延長小明的重連期限
- **前置條件**：Fixture「Store 一手局」；小華在 t=20 同步；無 HTTP、其他玩家操作及背景評估
- **輸入**：sync(房 UUID, 小明 tokenHash, t=30 的時鐘)；小華仍在期限內且離線
- **觀測通道**：命令完成後先讀 members(原房)、moves(原棋局)、savedGame(原房)；同步分支另讀其命令回傳
- **預期輸出**：小明最後在線仍 t=0；棋局尚無終局，sync 分支回 paused
- **必須不變**：小華最後在線 t=20，原房席、已確認的第 1 手保持
- **預期 Red**：小明最後在線被改成 t=30，或提前寫出終局
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 在線當前玩家也不能跳過到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame
- **意圖**：防止在線對手的合法請求繞過逾期檢查
- **前置條件**：Fixture「Store 錯開在線」；沒有 HTTP 與排程
- **輸入**：t=30，小華呼叫 play(房 UUID, 小華 tokenHash, 新 operationId, 摘要, 棋局 UUID, 2, 2, t=30)
- **觀測通道**：返回後先讀 members、moves、savedGame
- **預期輸出**：第 2 手未保存；timeout、小華獲勝已保存
- **必須不變**：原第 1 手與兩席最後在線維持
- **預期 Red**：行棋被拒卻仍保存為 in_progress，或棋盤多出第 2 手
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-15 在線合格者離席不得覆寫逾時

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame
- **意圖**：防止合格離席先判認輸而漏掉已生效期限
- **前置條件**：Fixture「Store 錯開在線」；沒有 HTTP 與排程
- **輸入**：t=30，由小華呼叫 leave(房 UUID, 小華 tokenHash, 新 operationId, 摘要, t=30 時鐘)
- **觀測通道**：返回後第一個動作唯讀 savedGame、moves、members
- **預期輸出**：保存結果 timeout、小華獲勝；活躍席位沒有小華
- **必須不變**：原第 1 手與仍可讀的小明 t=0 最後在線維持
- **預期 Red**：結果為 resignation 且小明勝，或房態變更但結果仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-21 未到期同步讀回原局與回合

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.members
- **意圖**：防止有原憑證的短暫離線者不能繼續原局
- **前置條件**：Fixture「HTTP 一手局」；t=27 小華同步得到等待快照；兩人最後確認時間相差 27 秒
- **輸入**：分別以兩個獨立房檢驗 t=29.999 由小明用原憑證 POST sync，與服務重啟且保留原 MySQL 後在 t=29.999 用同一憑證 POST sync
- **觀測通道**：小華 t=27 回應、小明返回回應；members(原房)
- **預期輸出**：小華先讀到 200、paused；小明兩種返回均 200、playing、同一 youMemberId、canAct=true，並保存新最後在線 t=29.999
- **必須不變**：房碼、兩位原座位、已確認 1 手與欄 1 棋子、原棋局、輪到小華、in_progress
- **預期 Red**：重啟後原憑證被拒，或被當成新局、返回時計算成逾期
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-22 五秒門檻含相等

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.members
- **意圖**：防止把五秒整仍當作在線
- **前置條件**：Fixture「HTTP 一手局」；小明停止同步；每個時點獨立重建
- **輸入**：小華分別在 t=4.999、5.000、5.001 POST sync
- **觀測通道**：小華當次回應
- **預期輸出**：4.999 秒為 playing、小明 online；5.000 與 5.001 為 paused、小明 away
- **必須不變**：原棋步、手數、結果保持
- **預期 Red**：5.000 秒仍為 playing
- **需求依據**：FR-009、US2-2

#### BE-23 暫停拒絕在線的當前玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止暫停中仍讓在線的當前玩家走棋
- **前置條件**：Fixture「HTTP 一手局」；t=5 小華同步，小明未同步
- **輸入**：小華在 t=6 送 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 2, columnNumber: 2}
- **觀測通道**：拒絕回應及立即唯讀 members(原房)、moves(原棋局)、savedGame(原房)
- **預期輸出**：409 GAME_PAUSED
- **必須不變**：原一手、結果 in_progress；小華最後在線為 t=5、小明 t=0
- **預期 Red**：增加第 2 手或小華在線時間被命令續到 t=6
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-24 合法走棋不報到

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.members
- **意圖**：防止成功落子暗中延長落子者重連期限
- **前置條件**：Fixture「HTTP 一手局」；兩人於 t=0 在線，輪小華
- **輸入**：t=4 小華送 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 2, columnNumber: 2}
- **觀測通道**：回應及立即唯讀 members(原房)
- **預期輸出**：200，已確認第 2 手
- **必須不變**：兩席最後在線仍為 t=0
- **預期 Red**：落子成功但小華最後在線變 t=4
- **需求依據**：FR-010

#### BE-25 原憑證才可回原席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止訪客僅持房碼接手尚可重連的席位
- **前置條件**：Fixture「HTTP 一手局」；t=6 小華 sync，小明未同步
- **輸入**：t=7 小美先用原房碼與暱稱小明向 join 送新操作，再以小美憑證 POST sync
- **觀測通道**：兩份回應；立即唯讀 members(原房)
- **預期輸出**：join 拒絕且無原席位憑證；sync 403 ROOM_FORBIDDEN，無房間快照
- **必須不變**：原兩位席位、兩個最後在線時間與原棋局維持
- **預期 Red**：小美以房碼獲得小明的席位
- **需求依據**：FR-011、FR-016、US2-3

#### BE-26 有效離開只確認一次認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame
- **意圖**：防止合格座位離開後沒有保存對手獲勝
- **前置條件**：Fixture「HTTP 一手局」；另以小華 t=6 sync 製造 paused；每個前態獨立
- **輸入**：小明以當次合法時間送 {operationId: 新 UUID} 至 leave，兩份相同操作重疊；首讀完成後重送一次
- **觀測通道**：三份回應，首次完成後唯讀 savedGame(原房) 及剩餘成員
- **預期輸出**：各 200、原收據相同、room=null；首次讀取已是 resignation、勝方小華，活躍成員只剩小華
- **必須不變**：原 1 手和欄 1；小華最後在線不變
- **預期 Red**：尚有棋局但沒有勝方，或重送改變勝方
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-27 房外不可替他人認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame
- **意圖**：防止未授權離開改寫他人結果
- **前置條件**：Fixture「HTTP 一手局」
- **輸入**：小美送 {operationId: 新 UUID} 至 leave，時間 t=1
- **觀測通道**：回應；首讀 members(原房)、moves(原棋局)、savedGame(原房)
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：兩個席位、手數與結果保持
- **預期 Red**：小華獲勝或任一原席被釋出
- **需求依據**：FR-016

#### BE-28 恰好到期後由尚可返回者決定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame
- **意圖**：防止較早到期的席位重返並搶先恢復對局
- **前置條件**：Fixture「HTTP 一手局」；小華在 t=20 POST sync；小明最後在線 t=0；兩房同樣重建
- **輸入**：t=30 小明 POST sync；第一房小華 t=49.999 POST sync，第二房小華 t=50 POST sync；各房再由小明於 t=51 POST sync
- **觀測通道**：各次同步回應與各步立即唯讀 members、savedGame
- **預期輸出**：t=30 兩房都 200、paused，小明 expired、canAct=false；第一房小華返回後 timeout、小華獲勝；第二房 200、void、無勝方；t=51 兩房原裁定保留
- **必須不變**：盤面、1 手，且小明最後在線始終 t=0
- **預期 Red**：t=30 小明恢復 playing 或最後在線被刷新；第二房 t=50 誤判小華勝
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-29 逾時終局重啟後保留

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame
- **意圖**：防止重新啟動時逾時勝方被覆蓋
- **前置條件**：Fixture「HTTP 錯開在線」；t=30 小明 POST sync 得到逾時終局，再關閉並重啟 HTTP，使用同一 MySQL
- **輸入**：t=65 小明 POST sync
- **觀測通道**：首讀 savedGame(原房)、新 HTTP 回應、members(原房)
- **預期輸出**：200、finished、timeout、勝方仍小華且小明 canAct=false
- **必須不變**：房、席位、棋步與期限基準維持
- **預期 Red**：t=65 改判 void 或小明變得可操作
- **需求依據**：FR-010、FR-011、FR-015、FR-016、US2-4

#### BE-30 到期原席落子依期限處理

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止小明於期限邊界觸發錯誤的行棋結果
- **前置條件**：Fixture「HTTP 一手局」；三個獨立樣本：小華最後在線 t=27、t=20、t=0；在線沿用 t=0 或依指定時刻由小華 POST sync；小明最後在線 t=0；於 t=0 先由小華下第 2 手欄 2，令小明成為當前玩家
- **輸入**：t=30 小明送 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 3, columnNumber: 1}
- **觀測通道**：命令當次 HTTP 回應，之後首讀 members(原房)、moves(原棋局)、savedGame(原房)；無額外同步
- **預期輸出**：403 RECONNECT_EXPIRED（各樣本）；t=27 樣本的保存結果為 timeout、小華勝；t=20 樣本沒有終局，t=0 樣本為 void
- **必須不變**：原棋步、手數保持，仍可從 members 讀到的席位最後在線不得延長
- **預期 Red**：指令被受理或保存了不同裁定
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### BE-31 到期原席離房依期限處理

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止小明於期限邊界觸發錯誤的離房結果
- **前置條件**：Fixture「HTTP 一手局」；三個獨立樣本：小華最後在線 t=27、t=20、t=0；在線沿用 t=0 或依指定時刻由小華 POST sync；小明最後在線 t=0
- **輸入**：t=30 小明送 {operationId: 新 UUID}
- **觀測通道**：命令當次 HTTP 回應，之後首讀 members(原房)、moves(原棋局)、savedGame(原房)；無額外同步
- **預期輸出**：403 RECONNECT_EXPIRED（各樣本）；t=27 樣本的保存結果為 timeout、小華勝；t=20 樣本沒有終局，t=0 樣本為 void
- **必須不變**：原棋步、手數保持，仍可從 members 讀到的席位最後在線不得延長
- **預期 Red**：指令被受理或保存了不同裁定
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-32 在線對手落子依期限處理

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止小華於期限邊界觸發錯誤的行棋結果
- **前置條件**：Fixture「HTTP 一手局」；小華最後在線 t=27；另一個獨立樣本以 t=20 使小華尚有資格但離線；在線沿用 t=0 或依指定時刻由小華 POST sync；小明最後在線 t=0
- **輸入**：t=30 小華送 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 2, columnNumber: 2}
- **觀測通道**：命令當次 HTTP 回應，之後首讀 members(原房)、moves(原棋局)、savedGame(原房)；無額外同步
- **預期輸出**：在線樣本 409 GAME_FINISHED，仍離線樣本 409 GAME_PAUSED；兩組分別保存 timeout、小華勝與 in_progress
- **必須不變**：原棋步、手數保持，仍可從 members 讀到的席位最後在線不得延長
- **預期 Red**：第 2 手被保存，或原有一手卻改判錯誤終局
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### BE-33 在線對手離房依期限處理

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止小華於期限邊界觸發錯誤的離房結果
- **前置條件**：Fixture「HTTP 一手局」；小華最後在線 t=27；另一個獨立樣本以 t=20 使小華尚有資格但離線；在線沿用 t=0 或依指定時刻由小華 POST sync；小明最後在線 t=0
- **輸入**：t=30 小華送 {operationId: 新 UUID}
- **觀測通道**：命令當次 HTTP 回應，之後首讀 members(原房)、moves(原棋局)、savedGame(原房)；無額外同步
- **預期輸出**：在線樣本 200 並保留已生效 timeout；仍離線但未到期樣本 200，暫停局中小華離開判 resignation、勝方小明
- **必須不變**：原棋步、手數保持，仍可從 members 讀到的席位最後在線不得延長
- **預期 Red**：在線樣本改判 resignation，或暫停合格離房結果未保存
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-008

#### BE-34 勝負不被同時離房覆蓋

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/leave
- **意圖**：防止兩個終局動作都提交各自的裁定
- **前置條件**：Fixture「HTTP 空盤」；時間 t=0，小明小華交替走 1、2、1、2、1、2，原先手小明輪到第 7 手
- **輸入**：小明送落子 {operationId: 新 UUID, gameId: 原棋局, turnNumber: 7, columnNumber: 1}，小華同時送離房 {operationId: 另一新 UUID}；各保存原回應後重送原操作
- **觀測通道**：各 HTTP 回應、收據，兩操作完成後先唯讀 moves(原棋局)、savedGame(原房)，重送後再首讀
- **預期輸出**：容許兩種可序列化結果。落子回 200 則恰有 7 手且最終 connect_four。落子回 409 GAME_FINISHED 則只有 6 手且最終 resignation；兩種均由小明獲勝，離房 200。重送保持原 HTTP 狀態與可用收據、最終結果不改變
- **必須不變**：前 6 手、盤面落點、原棋局識別維持
- **預期 Red**：落子回 200、保存有 7 手但被後到離房覆蓋成 resignation
- **需求依據**：FR-005、FR-006、FR-008、FR-015、FR-016、US2-1

#### FE-06 斷線、重整與期限裁定

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、F3／棋盤、同步提示及原頁重整
- **意圖**：防止原頁斷線後無法得到續局或逾時結果
- **前置條件**：Fixture「瀏覽器雙頁房」；每條分支獨立房，按「時間」控制並隔離後手流量
- **輸入**：
  1. 小明先手點欄 1，記錄小華頁確認的手數與落點。
  2. 暫停小華頁連線；小明保持在線，推進小華最後在線到 t=5，嘗試操作欄 2。
  3. 第一房於 t=29 恢復小華流量並重整原頁；小華落欄 2。
  4. 另外兩間各自重做前兩步並維持小華離線。其一小明保持同步至 t=29，於 t=30 看結果；其二停掉小明同步，依兩席個別最後在線時刻推進至兩席都恰好或已滿 30 秒，才讓兩席連回。
- **觀測通道**：兩頁的盤面、手數、座位、回合、提示及欄按鈕
- **預期輸出**：
  1. 兩頁欄 1 底列皆是小明棋子，1 手，輪到小華。
  2. 小明看到「等待重連」和原盤，欄位停用。
  3. 小華回到同一席位，1 手盤與輪到小華保持，確認合法欄 2 後雙頁顯示 2 手。
  4. 第一種看到「小明獲勝。對手重連已逾時」；第二種看到「對局作廢。雙方重連均已逾時」。終局都鎖盤。
- **必須不變**：各分支第一顆棋與原座位保持
- **預期 Red**：t=29 重新開局、t=30 該獲勝時畫面仍可下棋，或雙方均到期卻顯示有勝方
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-07 對局離開呈現認輸

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離房提示及結果
- **意圖**：防止對手收到認輸後仍看到進行中棋局
- **前置條件**：Fixture「瀏覽器雙頁房」；小明先手在欄 1 落子
- **輸入**：小明按「離開房間」，看到「離開將判為認輸」後確認
- **觀測通道**：小華的棋盤、提示、欄按鈕
- **預期輸出**：顯示「小華獲勝。小明已認輸」，盤面鎖定
- **必須不變**：小明先前已確認的第 1 手保持
- **預期 Red**：小華仍看見可落子的棋盤或勝方錯誤
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-35 合法消息按序提交與回讀

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房內訊息順序或發送者在保存後變更
- **前置條件**：Fixture「HTTP 一手局」；t=0
- **輸入**：先小明送 {operationId: 新 UUID, messageText: 你好}；再小華送 {operationId: 新 UUID, messageText: 我準備好了}
- **觀測通道**：首則和第二則收據；兩位各 GET 訊息；唯讀 members(原房)、moves(原棋局)、savedGame(原房)
- **預期輸出**：兩則 200；首送後只見小明「你好」，雙方讀回小明「你好」及小華「我準備好了」，序號依序 1、2，senderMemberId 對應原席位
- **必須不變**：原棋步、手數、輪到小華、結果維持
- **預期 Red**：訊息倒序、暱稱互換或多出第 2 手
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-36 房外或他房不能讀訊

- **類型**：TDD Slice
- **介面／seam**：B4、D4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止持房碼者能讀取他房聊天
- **前置條件**：Fixture「HTTP 一則訊息」；先由全新小美、再由另一合法房的小美呼叫
- **輸入**：小美用自己的憑證 GET 原房 messages
- **觀測通道**：當次完整錯誤回應；原房成員用 GET 讀回
- **預期輸出**：403 ROOM_FORBIDDEN；整份回應不含原房棋局與任何訊息
- **必須不變**：原房只有小明的「你好」
- **預期 Red**：403 卻附帶「你好」或回 200
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-37 房外或他房不能發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止無權訪客污染訊息列表
- **前置條件**：Fixture「HTTP 一則訊息」；兩個獨立樣本分別令小美為訪客及其他房成員
- **輸入**：小美送 {operationId: 新 UUID, messageText: 路過}
- **觀測通道**：當次回應；原會員 GET 原房訊息作首讀
- **預期輸出**：403 ROOM_FORBIDDEN，回應無房間內容
- **必須不變**：原房順序恰有小明的「你好」
- **預期 Red**：回應 403 但原房訊息出現「路過」
- **需求依據**：FR-013、FR-016、US3-2

#### BE-38 空白訊息不可保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止只有空白的內容進入房內紀錄
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小華送 {operationId: 新 UUID, messageText: 兩個半形空格}
- **觀測通道**：回應；原成員 GET 訊息作首讀
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：原清單只一則「你好」且序號與發送者保持
- **預期 Red**：400 卻新增空白的一筆
- **需求依據**：FR-013、US3-2

#### BE-39 Unicode 碼位上限含 100

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止使用 UTF-16 長度或排除上限整數
- **前置條件**：Fixture「HTTP 一則訊息」；三個獨立樣本
- **輸入**：小華送 {operationId: 新 UUID, messageText: 99、100、101 個 U+1F600}
- **觀測通道**：回應及原成員 GET 訊息作首讀
- **預期輸出**：99 與 100 各回 200，新增第 2 則且原樣回讀；101 回 400 MESSAGE_TOO_LONG，仍只有 1 則
- **必須不變**：原第 1 則發送者、序號及內容維持
- **預期 Red**：100 個被拒或 101 個保存成功
- **需求依據**：FR-013、US3-2

#### BE-40 並行重送訊息只寫一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止同一操作在併發發訊時重複分配序號
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小華同時送兩份 {operationId: 同一新 UUID, messageText: 收到}，取得回應後再以原 ID 改送 {operationId: 原 UUID, messageText: 再見}
- **觀測通道**：各回應；原會員同房 GET 作唯讀取證
- **預期輸出**：兩份 200 的收據相同，序號 2；改內容回 409 OPERATION_CONFLICT；只有第 1、2 則
- **必須不變**：小明「你好」仍在序號 1
- **預期 Red**：清單出現兩則「收到」或以「再見」覆蓋
- **需求依據**：FR-012、FR-016

#### BE-41 已確認訊息與結果跨重啟

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟把確認聊天遺留在程序記憶體
- **前置條件**：Fixture「HTTP 一則訊息」；小華送 {operationId: 新 UUID, messageText: 收到}；於 t=0 繼續按 US1 直連四棋譜完成，首手沿用既有第 1 手，於 t=1 重啟 HTTP 保持 MySQL
- **輸入**：兩方原憑證各先 GET messages，再 POST sync；t=1
- **觀測通道**：首次 GET 及各 sync 回應
- **預期輸出**：兩次 GET 恰有小明「你好」、小華「收到」且序號 1、2；sync 回讀相同訊息
- **必須不變**：同一房原席位及七手盤面，connect_four 及小明勝方保持
- **預期 Red**：重啟只剩空清單或房間棋局保留而訊息順序遺失
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-42 合法發訊和讀取不確認在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天讀寫改寫最後在線時間
- **前置條件**：Fixture「HTTP 一則訊息」；時間 t=4 與 t=6 各自重建；後者小華在 t=5 同步，小明不做同步
- **輸入**：小明送 {operationId: 新 UUID, messageText: 我還在}；首讀後小明 GET 原房訊息再首讀
- **觀測通道**：送訊、GET 的回應，各自立即讀 members(原房)、moves(原棋局)、savedGame(原房)
- **預期輸出**：兩樣本原小明仍具席位資格，訊息保存且依序可讀；t=6 聊天不能恢復對局
- **必須不變**：小明最後在線 t=0；小華維持既有時間，原手數、棋步與 in_progress 結果保持
- **預期 Red**：訊息正常但小明在線被刷新至 t=4 或 t=6
- **需求依據**：FR-010、FR-012、US3-1

#### BE-43 到期方發訊須處理期限

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止 小明 的訊息在期限門檻造成錯誤的寫入
- **前置條件**：Fixture「HTTP 一則訊息」；獨立樣本小華在 t=27 或 t=20 做 POST sync，另以原兩人都未續期作雙到期樣本；小明最後在線 t=0；沒有頁面輪詢
- **輸入**：t=30 由 小明 發出 {operationId: 新 UUID, messageText: 還在嗎}，無其他使用者命令
- **觀測通道**：命令回應後首次動作直接讀 members(原房)、moves(原棋局)、savedGame(原房)，再用仍有會籍的房內憑證 GET /api/online/rooms/{roomId}/messages（雙到期樣本依收據／回應與保存棋局判定，房內列表讀取資格依合約）
- **預期輸出**：三組均 403 RECONNECT_EXPIRED；保存結果分別 timeout 小華勝、仍 in_progress、void 無勝方；可讀的既有清單均只有「你好」
- **必須不變**：原棋步、手數、第一則訊息與原發送者；兩席最後在線保持原值
- **預期 Red**：403 正確但第一個 savedGame 還未保存應有終局、或新增訊息
- **需求依據**：FR-010、FR-012、FR-015、FR-016、FR-013、US2-4

#### BE-44 合格對手發訊須處理期限

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止 小華 的訊息在期限門檻造成錯誤的裁定
- **前置條件**：Fixture「HTTP 一則訊息」；獨立樣本小華在 t=27 或 t=20 做 POST sync；小明最後在線 t=0；沒有頁面輪詢
- **輸入**：t=30 由 小華 發出 {operationId: 新 UUID, messageText: 還在嗎}，無其他使用者命令
- **觀測通道**：命令回應後首次動作直接讀 members(原房)、moves(原棋局)、savedGame(原房)，再用仍有會籍的房內憑證 GET /api/online/rooms/{roomId}/messages（雙到期樣本依收據／回應與保存棋局判定，房內列表讀取資格依合約）
- **預期輸出**：兩組均 200，新增第 2 則「還在嗎」，在線樣本的 room 與 savedGame 均為 timeout 且小華獲勝；尚可續局但仍離線樣本 room.status=paused 且結果 in_progress
- **必須不變**：原棋步、手數、第一則訊息與原發送者；兩席最後在線保持原值
- **預期 Red**：訊息寫入了但首讀仍沒有應有勝方，或把小華更新成在線
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US2-4

#### FE-08 雙頁聊天及使用原身分重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、F2／房內聊天、重整及棋盤
- **意圖**：防止兩位原玩家重整後無法讀到同一訊息序列
- **前置條件**：Fixture「瀏覽器雙頁房」；先手欄 1 已確認；第三個獨立頁面是持房碼訪客
- **輸入**：
  1. 小明在聊天輸入「你好」後傳送，小華讀到後輸入「收到」並傳送。
  2. 小明重整原頁，等原座位恢復。
  3. 小美在第三頁嘗試用房碼進入同一房以讀訊息。
- **觀測通道**：雙頁聊天順序、發送者、回合、棋盤及第三頁內容
- **預期輸出**：
  1. 兩頁顯示小明「你好」後接小華「收到」；第一則出現時雙頁只有該則。
  2. 小明回原座位，兩則訊息內容及順序、第一手落點、新回合一致。
  3. 小美無房內會員資格，第三頁看得到該房的訊息為 0 則。
- **必須不變**：第一手位置、手數、原回合及房內訊息序列維持
- **預期 Red**：原頁重整後兩則次序翻轉，或外部頁面看到「你好」
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-09 以文字節點顯示標記字元

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止合法訊息被當成 HTML 標記
- **前置條件**：Fixture「瀏覽器雙頁房」
- **輸入**：小明輸入 <b>將軍</b> 並傳送
- **觀測通道**：小華的聊天文字與該則訊息 DOM
- **預期輸出**：顯示完整字串 <b>將軍</b>，該訊息沒有由輸入生成的 b 元素
- **必須不變**：雙方棋盤及輪替維持
- **預期 Red**：只顯示加粗的「將軍」，字串的標記字元消失
- **需求依據**：FR-014、US3-3

#### FE-10 無效訊息保留草稿與既有清單

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入及提示
- **意圖**：防止無效訊息被聊天畫面接受
- **前置條件**：Fixture「瀏覽器雙頁房」；小明先送出「你好」
- **輸入**：小華分別在獨立樣本輸入兩個半形空格及 101 個「好」，觸發傳送
- **觀測通道**：小華畫面提示與聊天草稿，雙頁清單
- **預期輸出**：分別顯示「請輸入訊息」及「訊息最多 100 字」
- **必須不變**：草稿維持原輸入；訊息清單只有「你好」
- **預期 Red**：提示錯誤但清單附加無效內容或草稿不見
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 落子成功確認至對手看見該手與新回合 ≤2 秒 | Acceptance Journey | FE-01 | 單次確認可直接斷言，對前六次非終局落子逐手量測，無百分比門檻。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、BE-03、FE-01 |
| FR-002 | US1 | BE-03、BE-04、BE-05、BE-19、FE-05 |
| FR-003 | US1 | BE-06、FE-01 |
| FR-004 | US1 | BE-07、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-02、BE-07、BE-08、BE-10、BE-11、BE-12、BE-13、BE-14、BE-17、FE-01、DB-14、BE-23、BE-30、BE-32、BE-34 |
| FR-006 | US1、US2 | BE-15、BE-16、BE-17、FE-01、BE-34 |
| FR-007 | US1 | BE-18、BE-19、FE-05 |
| FR-008 | US2 | BE-26、BE-33、BE-34、FE-07 |
| FR-009 | US2 | DB-03、BE-21、BE-22、BE-23、FE-06 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、BE-21、BE-23、BE-24、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、FE-06、BE-42、BE-43、BE-44 |
| FR-011 | US2、US3 | BE-21、BE-25、BE-29、FE-06、FE-08 |
| FR-012 | US3 | BE-35、BE-40、BE-41、BE-42、BE-43、BE-44、FE-08 |
| FR-013 | US3 | BE-36、BE-37、BE-38、BE-39、BE-43、FE-08、FE-10 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-07、BE-15、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、BE-21、BE-26、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、FE-06、BE-35、BE-41、BE-43、BE-44、FE-08 |
| FR-016 | US1、US2、US3 | BE-02、BE-04、BE-06、BE-08、BE-09、BE-14、BE-17、BE-18、BE-20、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-15、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-36、BE-37、BE-40、BE-43、BE-44 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-08 |
| SC-004 | US2、US3 | BE-21、FE-06、BE-41、FE-08 |
| SC-005 | US3 | BE-35、BE-36、FE-08 |

FR-016、SC-003 的重疊操作、收據與首次保存歸因以後端組為準，瀏覽器組驗正常畫面流程。NFR-001 與 SC-001、SC-002 的雙頁觀測、FR-017、FR-018 與 FR-014 的 DOM 呈現由瀏覽器組驗證。FR-014 的純文字資料另由 B4 原字串回讀。精確秒數與持久化首讀由後端組驗證。

## 風險與未涵蓋

- **期限語意**：[FR-005、FR-010](spec.md) 與 [合約全域說明及 playMove](contracts/openapi.yaml) 共同確定拒絕落子保留盤面及手數；結果仍須反映獨立到期事件。到期在回應前生效且必要時保存，即使發起者的權限請求遭拒。五秒只控制暫離，三十秒按各席原在線時間分別判定。重送看收據，不能用保存的舊快照代替當前房態。
- **證據及讀取通道**：HTTP 啟動使用 online profile；[OnlinePresenceScheduler](../../reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java) 每 1000 ms 可呼叫評估。目標回應後的第一個觀測採 [Store 公開 SELECT 讀取](../../reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt) 的 members、moves、savedGame；POST sync 會續期及補作裁定，GET messages 只提供訊息且沒有棋局或最後在線欄位。只凍結業務時間無法排除排程。因此 HTTP 首讀能抓到實際未保存，但若已有背景寫入，便無法歸因給 HTTP 請求。瀏覽器輪詢亦可能先寫；期限歸因案例不開頁面。
- **到期落子**：依小明到期／小華在線、小明到期／小華尚可續局但離線、雙方到期，以及原本輪到的在線小華送出逐一驗證。B2 HTTP 的 Bearer／錯碼／真快照保留。OnlineRoomService.play 的構造與無排程接線缺失，OnlineRoom.play 和 evaluate 可驗規則但不證明交易，OnlineRoomStore.addMove 只寫棋步，無相同資格判定。採可由隔離連線構造的 OnlineRoomStore.play（DB-05、DB-08、DB-11、DB-14），保留原 tokenHash 與有效手數，直接首讀可證 timeout／void 已提交；若命令返回後第一讀仍為 in_progress，該反例會失敗。暫停路徑缺可獨立讀的 room.status，DB-11 只證無終局、無續期、無棋步變更；BE-30 的 HTTP 拒絕結果與 BE-28 的等待快照仍保留。
- **到期與離房**：比較先到期的小明自身發起與仍在線或離線但合格的小華發起。POST leave 保留整合；OnlineRoomService.leave 無已證實可獨立啟動的服務環境；OnlineRoom.resign、finish 無會員及交易語意。採 OnlineRoomStore.leave 依同原 tokenHash、相同時點觸發（DB-06、DB-09、DB-12、DB-15），保存結果由第一讀直接證明，若誤先寫 resignation，會在結果或勝方失敗。DB-12 的等待保存房態沒有獨立唯讀出口。BE-26、BE-31、BE-33 仍驗授權／認輸與不覆蓋；members 只回活躍席，合格離房後無法唯讀該已釋席位的舊時間。
- **到期與同步**：B3 sync 在此是目標，不當作其他命令的取證。OnlineRoomService.sync 的獨立接線未證實；OnlineRoom.checkIn、evaluate 只驗領域，OnlineRoomStore.sync 保留原 tokenHash、同一業務時鐘及儲存交易（DB-03、DB-07、DB-10、DB-13）。先到期者在在線對手、仍離線可續局對手、雙到期皆分案；若先錯續期，members 首讀會發現。其後由尚可返回者在期限前或等於期限返回的 HTTP 結果由 BE-28 驗證，終局重啟由 BE-29 驗證；等待快照可由目標 sync 回傳查到，無獨立 Store 房態讀取可證其提交。auth 與實際服務回應仍由 B3 案例檢查。
- **發訊到期**：分別讓到期者發訊（對手在線、可續局但離線、雙到期）與合格的對手發訊（在線、離線）。只有 B4 POST 可確認是公開的等價命令；參考 OnlineRoomService、OnlineRoomStore 和領域宣告都未提供發訊方法，GET messages 只能觀察，sync／assessRooms 是可能先寫入者。保留準確時點的 B4 回應、訊息清單及獨立的棋局／在線首讀（BE-43、BE-44）。沒有排程停用或可獨立證明寫入者的公開能力時，B4 無法單獨證明「拒絕仍提交終局」或「訊息與期限由同一命令提交」；即使 HTTP 回應及首讀正確，可能由定時評估先寫入。等待狀態也沒有直接唯讀的 Store 房態欄位。
- **定時評估**：直接 OnlineRoomStore.assessRooms（DB-04）可證明該公開交易入口是否保存，OnlineRoom.evaluate 只計算。OnlineRoomService.assessRooms 及排程實際啟動、精準觸發順序無執行證據；參考 Spring 啟動配置只能注入時間。HTTP/UI 可證最終狀態，不能用固定等待或另一次 sync 證明定時器寫入。若首個觀測只讀到 in_progress，DB-04 可辨識漏寫而不會被後續同步掩蓋。
- **儲存入口能力**：直接 Store 方案來自公開建構子和真 MySQL 連線，參考摘錄未證完整命令實作及 SQL 遷移啟動接線。隔離案例先確認直接建立的房可行棋、合法身分匹配，並以非逾期的對照確認命令正常完成，不能把提前因資格錯誤遭拒當成期限證據。Store.play、leave、sync 若無法在同等前提執行，依相應 HTTP 整合案例保留可見結果，但歸因與等待快照的保存列為未證明。
- **部分失敗與環境**：沒有公開的交易中斷／失敗注入和實際遷移初始化證據。並行、回應遺失後重送、重啟、首讀覆蓋可見一致性；命令在寫到一半的每處回滾、真實網路流量的延遲及既有人機策略細節仍未驗證。UI 的一般錯誤碼與訊息優先用合約；未定的文案只斷言可理解的拒絕。
