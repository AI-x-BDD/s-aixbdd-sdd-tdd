# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[spec.md](spec.md)、[plan.md](plan.md)、[research.md](research.md)、[techstack.md](techstack.md)、[REST 合約](contracts/openapi.yaml)、[資料模型](data/data-model.dbml)、[UI 規劃](ui/plan.md)。
- **不納入**：
  - [規格的 Out of Scope](spec.md#out-of-scope) 列出的對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單。首版未提供。
  - 可規劃驗證的 FR、NFR、SC 均列在需求涵蓋，各項限制見文末。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房間、開局及行棋 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 以已落一手的棋局測試續局 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 以原房、棋局及續局邊界測試聊天 |

- 相同證據需要用到其他故事的已驗證邊界時，依上表先完成前置故事。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | [ui/plan.md](ui/plan.md) §3 O1、O5 與 §4 等候 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | [ui/plan.md](ui/plan.md) §3 O2 與 §4 棋盤 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | [ui/plan.md](ui/plan.md) §3 O3 與 §4 恢復 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | [ui/plan.md](ui/plan.md) §3 O4 與 §5 聊天 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | [contracts/openapi.yaml](contracts/openapi.yaml) createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | [contracts/openapi.yaml](contracts/openapi.yaml) playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | [contracts/openapi.yaml](contracts/openapi.yaml) syncRoom、leaveRoom、info.description | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | [contracts/openapi.yaml](contracts/openapi.yaml) sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | [data/data-model.dbml](data/data-model.dbml) d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | [data/data-model.dbml](data/data-model.dbml) d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | [data/data-model.dbml](data/data-model.dbml) d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | [data/data-model.dbml](data/data-model.dbml) d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 公開領域、MySQL 8.4 Store、Spring Boot 真 HTTP | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium 經 Vite 接真後端；指定案例控制回應交付順序 | `npm --prefix connect-four/frontend run test:e2e` |

各端點恰歸一組。瀏覽器旅程同時經過後端組的 HTTP 介面。命令取自 [研究 §4](research.md)。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

所有項目是規劃中的能力。公開 Java 邊界與讀取行為取自 [研究 §3–4](research.md)，HTTP 與畫面分別以合約及 UI 規劃為準。

| seam | 介面 | 最早可用 | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`members` | D1、D3 | DB-01 | 席位及最後在線資料讀回錯誤 | Bearer 與傳輸 |
| `createGame`、`addMove`、`savedGame`、`moves` | D2 | DB-02 | 棋步及結果保存錯誤 | 低階寫入略過業務角色與收據 |
| `OnlineRoomStore.sync`、`play`、`leave`、`assessRooms` | D1、D2、D3 | DB-03～DB-07 依序導入 | 首次命令漏存應有裁定、續期或重複操作 | HTTP 接線、排程啟用、訊息寫入 |
| `OnlineRoom.play`、`snapshot` | B2 | BE-04 | 重力、連四與和局判定 | 勝負保存、HTTP |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | BE-01～BE-03 | 准入、席位、準備與重送 | 畫面與顏色 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | BE-05 | 權限、手數、落點、裁定與收據 | 有其他寫入者時，僅靠快照無法歸因 |
| `POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync` | B3 | BE-08、BE-10 | 離席、原身分同步、返回與判定 | sync 可修補前一命令遺漏的裁定 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | BE-17 | 授權、保存、純文字與次序 | 無已知公開的 D4 Store 方法；交易歸因有限 |
| 模式、房碼、準備與棋盤 | F1、F2 | FE-01 | 真頁接線、較新狀態與結果 | 狀態保存歸因 |
| 離開房間、等候重連與原頁重整 | F3 | FE-05 | 鎖盤、座位身分與返回 | 誰先保存結局 |
| 傳送和讀取聊天、房外限制 | F4 | FE-07 | 讀寫與純文字畫面 | 交易順序 |

## 測試資料與環境

### 環境

- **資料庫**：每案起始使用新 MySQL 8.4 測試庫並套用遷移。後端使用獨立容器，瀏覽器使用真服務、空測試庫及各玩家獨立 Chromium BrowserContext。重啟案保留同一庫及原瀏覽器身分。瀏覽器隔離埠為 5194／8194。
- **時鐘與先手**：T0 = 2026-12-13T00:00:00Z；T+n 為業務 Clock 的秒數。一般後端固定 T0，期限組才推進。小明紅席先手，BE-03 另指定黃席先手。NFR 用真經過時間。
- **獨立交易**：完成空庫遷移和資料準備後，在推進 Clock 前關閉並確認已結束該庫唯一 Spring context；用 [研究 §3](research.md) 的 JDBC 連線入口直接建 Store。命令返回後用新連線執行公開唯讀 `savedGame`、`moves`、`members`。全程只有該測試的 Store 呼叫接觸隔離庫。直接孵化的 Spring／Store 接線仍待實作驗證。
- **HTTP 期限**：只送明列的 HTTP 請求，無頁面輪詢。原回應後先從 Store 唯讀取證。已知的 online context 可能執行每秒排程。研究沒有可靠排程停用或實際寫入者證據。瀏覽器期限案保持業務時間並控制斷線頁的雙向流量。
- **識別值**：每個玩家獨立高熵 Bearer，小美是第三方。用回應的 room.id、game.id、youMemberId 和 code 代入文中房間、棋局、會員及房碼。O1、O2 等為呼叫端指定 UUID 00000000-0000-4000-8000-000000000001、00000000-0000-4000-8000-000000000002 等，尾碼照代號遞增；同代號重送保持原值。Store 用同一席位的 tokenHash 和同一請求的正規摘要。


### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 孤立房主 | T0 K7M4PX、小明 | 直接 `createRoom(roomId,"K7M4PX",小明ID,"小明",小明tokenHash,T0)`，從 `members(roomId)` 讀回座位 | US1 DB-01 之後 |
| 等候房 | 小明已建房，尚有空席 | 小明 `POST /api/online/rooms`，`{"operationId":"O1","nickname":"小明"}` | US1 BE-01 之後 |
| 雙席房 | 小明、小華皆未準備 | 小華以 `{"operationId":"O2","code":"等候房 code","nickname":"小華"}` 送 `POST /api/online/rooms/join` | US1 BE-02 之後 |
| 空盤 | T0 開局、小明第 1 手 | 雙席各送 `POST /api/online/rooms/{roomId}/ready`，小明 `{"operationId":"O3"}`，小華 `{"operationId":"O4"}` | US1 BE-03 之後 |
| 一手盤 | 欄 1 底格紅棋、小華第 2 手 | 小明 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"O5","gameId":"空盤 game.id","turnNumber":1,"columnNumber":1}` | US1 BE-05 之後 |
| 到期錯開 | 一手盤，小明 lastSeenAt=T0，小華 lastSeenAt=T+29 | T+29 小華單獨 `POST /api/online/rooms/{roomId}/sync`；Store 隔離版以小華的 `OnlineRoomStore.sync(roomId,tokenHash,Clock)` 建立 | HTTP 自 US1 BE-10 之後；Store 自 US2 DB-03 之後 |
| 雙頁一手盤 | 小明、小華各一瀏覽器情境，已完成一手 | 首頁選「線上雙人」，小明以暱稱小明「建立房間」，小華以其房碼及暱稱小華「加入房間」。各按「準備」，小明選第 1 欄。兩頁皆看見小華回合 | US1 FE-01 之後 |
| 已有訊息 | 一手盤加小明的「你好」 | 小明向 `POST /api/online/rooms/{roomId}/messages` 送 `{"operationId":"O6","messageText":"你好"}` | US3 BE-17 之後 |

**驗算**：棋步從最底列編號 1，空盤 42 格。BE-04 六組以重力與四方向逐手核對，前五組首個連四都在末手；和局組 42 手均無連四。T+29 未達 T+30；T+25 到 T+30 差 5 秒，到 T+55 差 30 秒。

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

- 「等於」、狀態碼、代碼、ID、數量與正文作精確比對。時間為相同 UTC 時點，原值等於輸入前首個合法觀測。
- 清單「恰好」表示只有列出的項目；「依序」另外比較次序。棋盤比對各格、各手的手數與列欄，勝方以返回的 memberId 辨認。
- 「回應不含」以回應內容核對訊息資料不外洩；「看到」比對實際渲染的文字或元素狀態。2 秒含等於，以成功確認至對手可見棋與新回合間的經過時間計算，已提前顯示視為 0 秒。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-015、US1-1、FR-002、FR-016、US1-2、FR-003、US1-3、FR-006、US1-6、FR-004、FR-005、US1-4、US1-5、SC-003、FR-007、US1-7、FR-009、FR-010、NFR-001、SC-001、SC-002、FR-017、US1-8、FR-018
- **Independent Test**：FE-01

#### DB-01 持久化房主席位

- **類型**：TDD Slice
- **介面／seam**：D1、D3／`createRoom`、`members(roomId)`
- **意圖**：防止建房後找不到房主席位
- **前置條件**：環境「獨立交易」與「時鐘與先手」
- **輸入**：`createRoom(roomId,"K7M4PX",小明ID,"小明",小明tokenHash,T0)`
- **觀測通道**：`members(roomId)` 的新連線
- **預期輸出**：恰好有小明一席，ID 等於傳入值，red、ready=false、lastSeenAt=T0。
- **必須不變**：無，前置狀態沒有可由本案觀測通道讀取的既有房內資料。
- **預期 Red**：查詢回空清單。
- **需求依據**：FR-001、FR-015

#### DB-02 從持久化讀回棋步

- **類型**：TDD Slice
- **介面／seam**：D2／`createGame`、`addMove`、`savedGame(roomId)`、`moves(gameId)`
- **意圖**：防止已寫入的棋步未保存
- **前置條件**：Fixture「孤立房主」。
- **輸入**：`createGame(roomId,gameId,小明ID,T0)` 後 `addMove(gameId,1,2)`。
- **觀測通道**：`savedGame(roomId)` 和 `moves(gameId)` 的新連線
- **預期輸出**：棋局 ID 與先手等於輸入，結果 in_progress；兩路的棋步依序恰好是第 1 手欄 2。
- **必須不變**：無，前置狀態沒有可由本案觀測通道讀取的既有房內資料。
- **預期 Red**：savedGame 存在但棋步為空。
- **需求依據**：FR-015

#### BE-01 建房重送取回原房

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms`
- **意圖**：防止建房重送配置另一房
- **前置條件**：環境「資料庫」與「識別值」
- **輸入**：小明送 `{"operationId":"O1","nickname":"小明"}`，保留原回應，首讀後用同席同 body 重送。
- **觀測通道**：兩個原回應，及首回應後重送前的 `members(roomId)`。
- **預期輸出**：兩次均 201、原收據相同、同房及同非空房碼；首次已讀到唯一紅席小明。
- **必須不變**：首次回應的房、座位與房碼。
- **預期 Red**：第二次傳回另一房。
- **需求依據**：FR-001、FR-015、US1-1

#### BE-02 最後一席只分配一次

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止兩個訪客同時取得最後一席
- **前置條件**：Fixture「等候房」。
- **輸入**：小華與小美分別用 O2、O3 和相同房碼、各自暱稱送加入；首讀後以成功者原 body 重送。另從新等候房串行接受小華 O2。
- **觀測通道**：兩原回應、重送回應、首次 `members(roomId)`。
- **預期輸出**：併發恰有一個 201 與一個 409 ROOM_FULL，首讀恰有小明與成功者。重送仍 201，收據一樣。串行小華取得黃席。
- **必須不變**：原小明紅席。
- **預期 Red**：兩個訪客皆收到 201。
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 雙方準備只有同一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止準備重送建立另一棋局
- **前置條件**：Fixture「雙席房」，每列重新建房；指定抽籤值 0 及 1。
- **輸入**：小明送 `{"operationId":"O3"}`，小華送 `{"operationId":"O4"}`，重送 O4；獨立房另以 O3、O4 同時送出。
- **觀測通道**：原回應與每一次完成後的 `savedGame(roomId)`。
- **預期輸出**：串行首準備只有小明 ready、waiting、game=null，第二準備後 playing、空盤、moveCount=0、turnNumber=1。重送原收據、原 game.id。併發只開一局；指定先手 0／1 分別紅／黃，兩席見同一局。
- **必須不變**：房間與兩席身分。
- **預期 Red**：重送變更 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 合法末手的裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`OnlineRoom.play`、`snapshot`
- **意圖**：防止合法末手被判成錯誤結果
- **前置條件**：環境「時鐘與先手」；各組以小明先手、小華後手、空欄序列建立領域棋局。
- **輸入**：每手用 `play(當前席位,從 1 起算的手數,欄)`。直 `1,2,1,2,1,2,1`；橫 `7,3,7,4,3,2,4,5`；右上斜 `5,2,4,2,6,5,6,3,6,3,5,5,4,4`；右下斜 `2,3,4,5,6,4,3,3,4,1,3,2,5`；滿盤連四 `7,6,5,6,2,7,5,4,7,7,5,3,1,7,3,2,3,1,2,3,6,5,6,3,1,3,4,7,6,4,5,2,2,6,1,5,4,2,1,1,4,4`；滿盤無連四 `1,4,5,4,7,7,3,7,1,4,5,2,3,3,4,6,5,5,7,1,2,5,7,6,7,4,3,5,3,4,3,1,2,2,6,2,1,1,6,6,6,2`。
- **觀測通道**：每手後 `snapshot()`。
- **預期輸出**：末手前皆 in_progress。前五組末手 connect_four，勝方依序小明、小華、小華、小明、小華。第六組第 42 手 draw、勝方 null。終局 currentMemberId、turnNumber 皆 null。
- **必須不變**：前一手的各棋位置。
- **預期 Red**：第 42 手同時連四卻回傳 draw。
- **需求依據**：FR-006、US1-6

#### BE-05 合法棋子按重力確認並換手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同欄新棋覆蓋底格
- **前置條件**：Fixture「空盤」。
- **輸入**：小明送 `{"operationId":"O5","gameId":"當前 game.id","turnNumber":1,"columnNumber":1}`，首讀後小華送 `{"operationId":"O6","gameId":"當前 game.id","turnNumber":2,"columnNumber":1}`。
- **觀測通道**：原回應與每手後 `moves(gameId)`。
- **預期輸出**：均回 200；第一手欄 1 列 1 紅，第二手欄 1 列 2 黃；moveCount 為 1、2，下一手為小華第 2 手、小明第 3 手。各手在下一請求前已可讀到。
- **必須不變**：第 2 手之前已確認的紅棋及棋步。
- **預期 Red**：黃棋落到列 1。
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-06 非法落子不寫棋步

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤落子改動棋局
- **前置條件**：Fixture「空盤」；滿欄組以六手交替欄 3，終局組以 BE-04 的七手直連四欄序。
- **輸入**：獨立重建各組。小華第 1 手欄 1；小明第 2 手欄 1；小明第 1 手欄 8；小明第 7 手欄 3；終局後小華第 8 手欄 4。各組使用 O12、該棋局 game.id 與表列 turnNumber、columnNumber。
- **觀測通道**：原回應、`savedGame(roomId)`、`moves(gameId)`。
- **預期輸出**：依序為 409 WRONG_TURN、409 STALE_TURN、400 INVALID_COLUMN、409 COLUMN_FULL、409 GAME_FINISHED。
- **必須不變**：原棋步、盤面、手數與勝方。
- **預期 Red**：滿欄組回 200，棋步增至 7。
- **需求依據**：FR-005、US1-5

#### BE-07 重送及競爭的同手只確認一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一手併發寫入兩顆棋
- **前置條件**：Fixture「空盤」。
- **輸入**：小明同時送兩份 `{"operationId":"O5","gameId":"當前 game.id","turnNumber":1,"columnNumber":1}`。另建空盤並同時送 O5、O6 的第 1 手欄 1；首讀後，以勝出 O 改欄 2 重送。
- **觀測通道**：兩原回應、首次 `moves(gameId)` 及重送回應。
- **預期輸出**：同 ID 雙回 200，原棋步收據相同。不同 ID 只有一個 200；重用 ID 改欄回 409 OPERATION_CONFLICT。兩組皆只有第 1 手欄 1，換到小華第 2 手。
- **必須不變**：房與原棋局身分。
- **預期 Red**：同一手多寫一顆棋或回兩個不同的收據。
- **需求依據**：FR-016、SC-003

#### BE-08 等候離房立即清準備與釋位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止離房保留已離座位或舊準備
- **前置條件**：Fixture「雙席房」；小明先用 O3 準備。
- **輸入**：小華以 `{"operationId":"O5"}` 離開，首讀後小美用 O6、同房碼和暱稱小美加入。
- **觀測通道**：離開與加入回應；加入前的 `members(roomId)`。
- **預期輸出**：離房 200；首讀只有小明、ready=false。小美 201，取得原空出的黃席。
- **必須不變**：小明房間 ID 與席位。
- **預期 Red**：首讀小華仍占位，或小明仍已準備。
- **需求依據**：FR-007、US1-7

#### BE-09 最後一人離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止關房碼被重新用來加入
- **前置條件**：Fixture「等候房」。
- **輸入**：小明送 `{"operationId":"O5"}` 離房，小美用 O6、同一房碼與暱稱小美加入。
- **觀測通道**：離房、加入原回應與 `members(roomId)`。
- **預期輸出**：離房 200，之後入房 404 ROOM_NOT_FOUND，有效席位空。
- **必須不變**：無，前置狀態沒有可由本案觀測通道讀取的既有房內資料。
- **預期 Red**：小美取得 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-10 同步讀回已確認棋步且只確認原席

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步遺漏已確認盤面
- **前置條件**：Fixture「一手盤」；兩個時點用獨立棋局。
- **輸入**：T+1 兩席各同步一次；另案 T+29 只由小華讀取與報到。
- **觀測通道**：各原回應、`members(roomId)`、`savedGame(roomId)`。
- **預期輸出**：均為 200，同 game.id 且第 1 手在欄 1，輪到小華。T+1 房 playing；T+29 暫停、小華仍具資格且 lastSeenAt=T+29，小明維持 T0。
- **必須不變**：原棋步、盤面與手數。
- **預期 Red**：同步取得空盤或代替小明續期。
- **需求依據**：FR-004、FR-009、FR-010、FR-015、US1-4

#### FE-01 兩頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／建房、準備、棋盤與同步
- **意圖**：防止兩頁各有不同棋局及終局
- **前置條件**：環境「資料庫」、「時鐘與先手」；本機無新增延遲，兩獨立前景頁連線。
- **輸入**：
  1. 小明開「線上雙人」，填暱稱小明，按「建立房間」。
  2. 小華開「線上雙人」，填暱稱小華，使用原房碼按「加入房間」。
  3. 小明、小華依序按「準備」。
  4. 小明按第 1 欄，雙頁確認後等待小華行棋。
  5. 依序由小華、小明、小華、小明、小華、小明按欄 2、1、2、1、2、1。每手確認後才做下一手。
- **觀測通道**：兩個畫面的房碼、席位、棋盤、手數、回合、欄可用狀態及結果；每個非終局手以送出頁確認為起點、對手頁棋與新回合同時可見為終點。
- **預期輸出**：
  1. 小明看到生成的非空房碼與自己的席位。
  2. 兩頁同房碼、席位同為小明與小華。
  3. 一人準備時仍等候；兩人完成後都看到唯一空盤，只有小明可落子。
  4. 第 1 手紅棋欄 1 底格，對手 2 秒內看到棋及小華回合，只有小華能落子。
  5. 前六手每次對手都在 2 秒內同步棋與新回合；第 7 手兩頁均顯示「小明獲勝」、7 手與所有欄鎖定。
- **必須不變**：無，前置狀態沒有可由本案觀測通道讀取的既有房內資料。
- **預期 Red**：兩頁終局勝方不同，或第 2 手新回合在起點後超過 2 秒才顯示。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 較舊盤面晚到不回退

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤與前景同步
- **意圖**：防止較低 revision 回退畫面
- **前置條件**：Fixture「雙頁一手盤」。以同房確實取得的兩份 HTTP 快照安排交付順序。
- **輸入**：小華落第 2 欄；小明頁先收到第 2 手快照，再交付第 1 手時產生的低 revision。後續輪詢等首次觀測後才送達。
- **觀測通道**：舊快照送達並處理後的盤、手數與欄可用狀態。
- **預期輸出**：仍兩顆原棋、2 手與小明回合。
- **必須不變**：高 revision 時的盤面及回合。
- **預期 Red**：畫面倒退至 1 手。
- **需求依據**：FR-004、US1-4

#### FE-03 原有同機及人機玩法可操作

- **類型**：TDD Slice
- **介面／seam**：F1、F2／選單和棋盤
- **意圖**：防止模式選單使既有對戰失效
- **前置條件**：環境「資料庫」；兩個模式各用乾淨首頁。
- **輸入**：按「同機雙人」後選欄 1、2；另按「人機對戰」後玩家按欄 1，等電腦應手。
- **觀測通道**：棋盤與當前席位、欄可用狀態。
- **預期輸出**：同機紅黃依序落子，人機各一顆合法棋，電腦回合期間玩家欄不可輸入。
- **必須不變**：無，前置狀態沒有可由本案觀測通道讀取的既有房內資料。
- **預期 Red**：電腦無法應手。
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤符合外觀規劃

- **類型**：TDD Slice
- **介面／seam**：F1、F2／棋盤與按鈕
- **意圖**：防止線上棋盤未呈現指定外觀
- **前置條件**：Fixture「雙頁一手盤」。
- **輸入**：小華聚焦第 2 欄，以鍵盤落子。
- **觀測通道**：盤面計算樣式、兩色棋子、焦點與欄文字。
- **預期輸出**：深藍 #0B1630、紅 #F76472、黃 #FFD15C，字族是規劃的系統 sans-serif，欄按鈕可聚焦及操作。
- **必須不變**：原紅棋位置。
- **預期 Red**：第 2 欄棋子畫為紅色。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-009、FR-010、FR-015、US2-2、FR-005、FR-016、US2-4、FR-008、FR-011、US2-1、US2-3
- **Independent Test**：FE-05

#### DB-03 只有同步能更新來訪席的在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`members(roomId)`
- **意圖**：防止同步替另一席續期
- **前置條件**：Fixture「一手盤」；進入環境「獨立交易」，保留兩席 T0 原值。
- **輸入**：T+29 以小華 tokenHash 呼叫 `sync(roomId,小華tokenHash,Clock)`，返回後首讀。另重建一手盤，以小華在 T+4.999、T+5 與 T+5.001 各同步一次，每一時點用新房。
- **觀測通道**：原 Membership 回傳、`members(roomId)` 新連線。
- **預期輸出**：T+29 小華更新為 T+29、小明仍為 T0；房仍 paused。3 個 5 秒測點依序為 playing、paused、paused。
- **必須不變**：原席位、房、棋步與小明原時間。
- **預期 Red**：小明也更新為來訪時點，或 T+5 仍 playing。
- **需求依據**：FR-009、FR-010、FR-015、US2-2

#### DB-04 落子交易在任一方到期時先保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame(roomId)`、`members(roomId)`
- **意圖**：防止拒絕落子後遺漏必須提交的逾時結果
- **前置條件**：環境「獨立交易」；兩個角色組分開。組 A 以 Fixture「到期錯開」。組 B 同一手盤，改在 T+29 只有小明同步，使小華為已到期且輪到的小華。組 C 一手盤兩席均 T0。組 D 一手盤只有小明在 T+25 同步，使小華到期而小明恰好暫離。
- **輸入**：T+30，四組皆用小華的 tokenHash，呼叫 `play(roomId,小華tokenHash,O10,requestHash,gameId,2,2,T+30)`。首次讀取前無其他操作。
- **觀測通道**：公開拒絕結果；返回後新連線首次 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，全程沒有 sync。
- **預期輸出**：四組皆拒絕且只有舊一手。A 是有效行棋者，首次存檔 timeout、小華勝。B 是到期行棋者，首次存檔 timeout、小明勝。C 首次存檔 void、勝方 null。D 須等待仍可返回的小明，首次結果 in_progress、勝方 null。
- **必須不變**：兩席 lastSeenAt 原值不變，及欄 1 紅棋。
- **預期 Red**：原命令拒絕，但首次 savedGame 仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-05 離房交易跨到期先保存逾時

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`savedGame(roomId)`
- **意圖**：防止離房在到期時覆蓋或漏存逾時裁定
- **前置條件**：環境「獨立交易」；A、B 各重建 Fixture「到期錯開」；C 由一手盤兩席保持 T0。T+30 前以唯讀確認仍 in_progress。
- **輸入**：T+30 分別讓已到期小明（組 A）、在線小華（組 B）、雙方到期時的小明（組 C）送 `leave(roomId,原席tokenHash,O10,requestHash,Clock)`，無其他命令。
- **觀測通道**：原公開回傳或拒絕；首次唯讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：A 拒絕，原有效座位未釋出。B 有效席位離開，裁定維持 timeout。A、B 首讀均 timeout、小華勝。C 拒絕且首讀 void、勝方 null。
- **必須不變**：原棋步，及仍可從有效座位讀取的小明最後在線 T0。
- **預期 Red**：離房回應正常而首讀仍 in_progress，或存成 resignation、判小明贏。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-06 到期者仍可讀且無法延長期限

- **類型**：TDD Slice
- **介面／seam**：D3、D2／`OnlineRoomStore.sync`、`members(roomId)`、`savedGame(roomId)`
- **意圖**：防止過期原玩家同步時重設期限
- **前置條件**：環境「獨立交易」；Fixture「到期錯開」；另自一手盤在 T+25 讓小華同步以建立小華在 T+30 恰為 away 的組。
- **輸入**：T+30，小明先用原 tokenHash 呼叫 `sync(roomId,小明tokenHash,Clock)`。另一組在同時點執行相同原席同步，首讀之後才於 T+31 由小華原身分同步。
- **觀測通道**：同步原回傳與首次 `members(roomId)`、`savedGame(roomId)`。
- **預期輸出**：在線對手組，首次為 finished，已保存 timeout、小華勝；尚可回來但暫離組首次仍 paused、in_progress、無勝方。小華在 T+31 自己同步後才保存 timeout、小華勝。
- **必須不變**：小明的 T0 lastSeenAt 及原棋步。
- **預期 Red**：小明首讀時間變 T+30，或小華仍暫離時已先勝。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-07 定時評估提交一次且不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`savedGame(roomId)`、`members(roomId)`
- **意圖**：防止定時評估延後或重複改寫裁定
- **前置條件**：環境「獨立交易」；組 A 為 Fixture「到期錯開」；組 B 小明 T0、小華 T+25；組 C 一手盤雙方均 T0。
- **輸入**：T+30 分別呼叫 `assessRooms(Clock)` 並首讀。其後 T+55 再呼叫一次並首讀。
- **觀測通道**：每次返回後的 `savedGame(roomId)`、`members(roomId)`、`moves(gameId)`。
- **預期輸出**：A 先 timeout、小華勝，T+55 同原裁定。B 先 in_progress、無勝方，T+55 成為 void。C 一開始即 void、無勝方，再評估相同。
- **必須不變**：原棋步及所有活動席位最後在線時間。
- **預期 Red**：C 在 T+30 首讀仍 in_progress，或 A 第二次被改判 void。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-11 未到期主動離開只確定一次認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止合法認輸被重送改判
- **前置條件**：Fixture「一手盤」；各重建 T+1 及雙人 T+5 暫離棋局。T+5 時用小華同步先完成 paused，兩席均未到期。
- **輸入**：小明送 `{"operationId":"O10"}` 離房，首讀後用同 body 重送。
- **觀測通道**：原回應及新連線 `savedGame(roomId)`；重送後比較原收據。
- **預期輸出**：200、resignation、小華勝，首次可讀相同結果；重送 200、同收據、room 為 null。
- **必須不變**：原棋步、盤面與手數。
- **預期 Red**：重送後結果被改成其他勝方。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-12 暫離門檻拒絕仍在線的合法行棋者

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止對手達 5 秒未確認後仍接受落子
- **前置條件**：Fixture「一手盤」，每組 T+4 先讓小華同步使行棋者保持在線。
- **輸入**：小華在 T+4.999、T+5、T+5.001 以 O10、第 2 手欄 2 落子，每組獨立。
- **觀測通道**：首次原回應、`moves(gameId)` 與 `members(roomId)`；不先同步。
- **預期輸出**：前一組 200、增加第 2 手；後兩組 409 GAME_PAUSED、仍 1 手。三組均未替任何一席續期。
- **必須不變**：原棋、原席位與最後在線時間。
- **預期 Red**：T+5 仍回 200 且存第 2 手。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-13 重啟及期限前同步取回原席

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟遺失原席位與盤面
- **前置條件**：Fixture「一手盤」。T+28 小華同步讓對手持續在線。
- **輸入**：保留資料庫與憑證，重啟 HTTP，T+29 由小明用原 Bearer 同步；首讀後小美以自己的 Bearer 同步，且用原房碼試圖加入。
- **觀測通道**：原回應、`savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：小明得 200、同房同小明席、playing、仍是小華第 2 手，時間更新到 T+29。小美同步 403 ROOM_FORBIDDEN，加入拒絕，未取得舊席位。
- **必須不變**：原棋局、欄 1 紅棋、兩席原識別與結果。
- **預期 Red**：重啟後原小明 403，或小美取回小明席。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-14 期限到達的落子保持盤面並回應逾時

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期對局仍被接受落子
- **前置條件**：環境「HTTP 期限」；沿用 DB-04 四組的同一合法輪次、資格和時間。
- **輸入**：T+30，四組皆由小華送 `{"operationId":"O10","gameId":"當前 game.id","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：原回應後立即 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`。
- **預期輸出**：A 回 409 GAME_FINISHED，首讀 timeout、小華勝；B、C、D 回 403 RECONNECT_EXPIRED，首讀依序 timeout（小明勝）、void（無勝方）、in_progress（無勝方）。
- **必須不變**：原棋步、最後在線。
- **預期 Red**：逾期後的第 2 手回 200。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-15 期限到達的離房不改判逾時

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止到期先被裁成認輸
- **前置條件**：環境「HTTP 期限」；兩房各用 Fixture「到期錯開」。
- **輸入**：T+30，分別由到期小明、在線小華以合法 Bearer 送 `{"operationId":"O10"}`。
- **觀測通道**：原回應後立即 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：小明組 403 RECONNECT_EXPIRED；小華組 200 且原結果不改；兩組首讀皆 timeout、小華勝。
- **必須不變**：原棋局與棋步。
- **預期 Red**：在線小華離房後首讀 resignation，判小明勝。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-16 到期同步只給裁定或等待

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期原席以同步恢復行棋
- **前置條件**：環境「HTTP 期限」；兩房分別用 Fixture「到期錯開」及雙席 T0 的一手盤。第三房只有小華在 T+25 同步。
- **輸入**：各房 T+30 先用小明原席同步。第三房首讀後，T+31 用小華原席同步。
- **觀測通道**：原回應、首次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：小明各 200、canAct=false。先兩房依序 finished/timeout（小華勝）、finished/void（勝方 null）；第三房 paused/in_progress，其後小華返回應為 finished/timeout 且小華勝。
- **必須不變**：小明 lastSeenAt=T0；原棋步。
- **預期 Red**：到期者回 canAct=true 或小明時間重設。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### FE-05 隔離連線後原頁回來或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原頁重整及等候／終局
- **意圖**：防止斷線恢復把棋步與席位替換
- **前置條件**：Fixture「雙頁一手盤」；期限前返回與到期使用各自新局及可控時鐘。
- **輸入**：
  1. 一手後隔離小明分頁的連線，讓小華在 T+4 同步，再推到 T+5 讓小華同步。
  2. 期限前組於 T+28 小華同步，T+29 恢復小明原頁網路並重整。
  3. 到期組維持小明斷線，小華於 T+29 同步，再到 T+30 讓小華取得裁定。
  4. 到期組於 T+31 恢復小明原頁網路並重整。
- **觀測通道**：原瀏覽器頁的房、席位、盤面、手數、回合與結果。
- **預期輸出**：
  1. 小華看到「等待重連」，欄不可操作，仍是一手。
  2. 期限前兩頁恢復同一局原座位，欄 1 仍是小明紅棋，只有小華能下第 2 手。
  3. 小華看到對手逾時而自己獲勝，盤鎖定。
  4. 小明仍只可看到同一裁定及一手棋，欄鎖定。
- **必須不變**：欄 1 底格紅棋及已確認的一手。
- **預期 Red**：重整後小明無法恢復座位，或已逾時組可繼續行棋。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-06 確認離房後對手看見認輸

- **類型**：TDD Slice
- **介面／seam**：F3、F2／「離開房間」與棋局結果
- **意圖**：防止認輸後對手仍能下棋
- **前置條件**：Fixture「雙頁一手盤」。
- **輸入**：小明按「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁面、欄位可用狀態。
- **預期輸出**：小華見「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**：欄 1 底格紅棋與原手數。
- **預期 Red**：小華棋盤仍開放落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-012、FR-014、FR-015、SC-005、US3-1、US3-3、FR-013、FR-016、US3-2、FR-010、US2-4、FR-011、SC-004
- **Independent Test**：FE-07

#### BE-17 房內訊息保存並依序讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止已確認訊息不能依原序讀回
- **前置條件**：Fixture「一手盤」。
- **輸入**：小明送 `{"operationId":"O6","messageText":"你好"}`。首讀後，小華送 `{"operationId":"O7","messageText":"<b>將軍</b>"}`；以同一資料庫重啟，兩席分別 GET 訊息。
- **觀測通道**：兩個原回應、第一筆回應後及重啟後的 `GET /api/online/rooms/{roomId}/messages`、首讀 `savedGame(roomId)`。
- **預期輸出**：第一筆 200 且另一席立刻可讀序號 1；第二筆 200，序號 2；重啟後兩份清單恰好依序為小明「你好」、小華「<b>將軍</b>」，原碼位與暱稱相同。
- **必須不變**：原棋步及 in_progress 結果。
- **預期 Red**：重啟後只剩一筆或兩席順序不同。
- **需求依據**：FR-012、FR-014、FR-015、SC-005、US3-1、US3-3

#### BE-18 房外讀寫不能取得或保存訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止第三頁使用房碼或房間識別存取訊息
- **前置條件**：Fixture「已有訊息」；小美持自己的 Bearer、已知房碼和 room.id。
- **輸入**：小美讀 `GET /api/online/rooms/{roomId}/messages`，再用 `{"operationId":"O7","messageText":"外來"}` 送 `POST /api/online/rooms/{roomId}/messages`。
- **觀測通道**：原回應與小明獨立首讀 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：兩請求均 403 ROOM_FORBIDDEN、回應不含任何房內暱稱、訊息文字或訊息物件；小明恰好讀到第 1 則「你好」。
- **必須不變**：可讀訊息及原序號。
- **預期 Red**：小美的讀取回傳「你好」，或小明首讀多出「外來」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-19 訊息長度以 Unicode 碼位計算

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息驗證使用錯誤的字數邊界
- **前置條件**：Fixture「已有訊息」，各題重建。
- **輸入**：小華以 O7 各送兩個空格、99 個「好」、100 個「😀」、101 個「好」。其餘欄位依 SendMessage，序號在首讀時核對。
- **觀測通道**：原回應及 `GET /api/online/rooms/{roomId}/messages` 的首次讀取。
- **預期輸出**：依序 400 MESSAGE_BLANK、200 新增序號 2 且原文不變、200 新增序號 2 且原文不變、400 MESSAGE_TOO_LONG。拒絕組只有原訊息。
- **必須不變**：原第 1 則及其序號。
- **預期 Red**：100 個「😀」按 UTF-16 長度遭拒。
- **需求依據**：FR-013、US3-2

#### BE-20 訊息重送只配置同一序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止併發重送插入兩筆同一訊息
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小華同時送兩份 `{"operationId":"O7","messageText":"再一局？"}`。保留兩原回應，在任何重送前先讀。
- **觀測通道**：兩原回應及 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：兩次 200 且原收據相同，記錄恰好是原訊息與序號 2 的一筆「再一局？」。
- **必須不變**：第 1 則訊息及其序號。
- **預期 Red**：訊息清單出現兩筆「再一局？」。
- **需求依據**：FR-012、FR-016

#### BE-21 房內發訊不更新在線期限

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`members(roomId)`
- **意圖**：防止尚未到期的暫離發訊者自行續期
- **前置條件**：Fixture「已有訊息」；小明、華均 T0。T+5 只讓小華同步使小明暫離，小華仍在線。
- **輸入**：T+6 小明送 `{"operationId":"O8","messageText":"我還在"}`。
- **觀測通道**：原回應後、任何同步前的 `members(roomId)`、`savedGame(roomId)`、`GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：200，新訊息序號 2；小明仍為 T0，小華仍 T+5；棋局 in_progress。
- **必須不變**：原棋步及訊息 1。
- **預期 Red**：小明 lastSeenAt 變 T+6，視為恢復。
- **需求依據**：FR-010、FR-012

#### BE-22 發訊回應前需反映到期結果

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame(roomId)`
- **意圖**：防止聊天請求漏掉適用的逾時裁定
- **前置條件**：環境「HTTP 期限」；兩房各用 Fixture「到期錯開」。兩房在 T+29 均未裁定。
- **輸入**：T+30 分別由到期小明與在線小華送 `{"operationId":"O8","messageText":"收到"}`。首次裁定讀取前只執行該次發訊。
- **觀測通道**：原回應，首次 `savedGame(roomId)`、`members(roomId)`；其後仍有效的小華用 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：小明 403 RECONNECT_EXPIRED，訊息沒有新增；小華 200 且對局終局仍可發訊，首次訊息清單恰有序號 1 的「收到」。兩組第一次 savedGame 均 timeout、小華勝。
- **必須不變**：原棋步與兩席最後在線。
- **預期 Red**：到期小明被接受，或原回應後首次只看到 in_progress。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US2-4

#### FE-07 兩個房內頁聊天、房外頁隔離且重整保序

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B4／房內傳送、房外限制與重整
- **意圖**：防止重整或第三頁使房內訊息順序與可見性失真
- **前置條件**：Fixture「雙頁一手盤」，小美另開獨立分頁且只有房碼。
- **輸入**：
  1. 小明輸入「你好」並送出。
  2. 小華輸入「<b>將軍</b>」並送出。
  3. 小美用自己分頁的身分及該房識別向房內訊息公開路由讀取並嘗試傳送「外來」。
  4. 小華保持原分頁身分，在期限內重整。
- **觀測通道**：兩房內頁的訊息清單、暱稱、棋盤與回合；第三頁請求回應及可見的房內訊息數。
- **預期輸出**：
  1. 兩頁各見小明的 1 則「你好」。
  2. 兩頁依序見小明和小華的 2 則訊息；小華訊息的角括號與標記皆為原字串。
  3. 小美能讀到的房內訊息為 0，不能新增訊息；兩個房內頁維持 2 則。
  4. 小華回到同房原座，已下棋子、手數、回合與雙方訊息順序均維持。
- **必須不變**：原棋步、盤面與行棋者。
- **預期 Red**：重整後次序顛倒或房外頁讀到房內文字。
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-08 無效聊天文字有明確回饋

- **類型**：TDD Slice
- **介面／seam**：F4／輸入與傳送
- **意圖**：防止無效訊息在畫面上被當成成功
- **前置條件**：Fixture「雙頁一手盤」；小明先送「你好」。
- **輸入**：小華輸入兩個空格並嘗試傳送，再用保留的原前提輸入 101 個「好」。
- **觀測通道**：小華輸入區、提示和雙頁訊息清單。
- **預期輸出**：提示依序「請輸入訊息」、「訊息最多 100 字」，草稿保留，兩頁始終只有「你好」。
- **必須不變**：原訊息內容及其順序。
- **預期 Red**：超長文字送出後出現在清單。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機兩前景頁的對手在確認後 2 秒內看到棋及新回合 | Acceptance Journey 逐手斷言 | FE-01 | 明確的單次上限，每個非終局手各驗一次，全數 ≤ 2 秒，對應規格逐次上限 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-09 |
| FR-003 | US1 | BE-03、FE-01 |
| FR-004 | US1 | BE-05、BE-10、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-05、BE-06、FE-01、DB-04、BE-14 |
| FR-006 | US1 | BE-04、FE-01 |
| FR-007 | US1 | BE-08、BE-09 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| FR-008 | US2 | DB-05、BE-11、BE-15、FE-06 |
| FR-009 | US1、US2 | BE-10、DB-03、BE-12、FE-05 |
| FR-010 | US1、US2、US3 | BE-10、DB-03、DB-04、DB-05、DB-06、DB-07、BE-12、BE-13、BE-14、BE-15、BE-16、FE-05、BE-21、BE-22 |
| FR-011 | US2、US3 | DB-06、BE-13、BE-16、FE-05、FE-07 |
| FR-012 | US3 | BE-17、BE-20、BE-21、BE-22、FE-07 |
| FR-013 | US3 | BE-18、BE-19、BE-22、FE-07、FE-08 |
| FR-014 | US3 | BE-17、FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-01、BE-05、BE-10、DB-03、DB-04、DB-05、DB-06、DB-07、BE-11、BE-13、BE-16、FE-05、BE-17、FE-07 |
| FR-016 | US1、US2、US3 | BE-02、BE-03、BE-07、DB-04、DB-05、DB-07、BE-11、BE-14、BE-15、BE-18、BE-20、BE-22 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-07 |
| SC-004 | US3 | FE-07 |
| SC-005 | US3 | BE-17、BE-18、FE-07 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-02、BE-09 |
| US1-3 | US1 | BE-03、FE-01 |
| US1-4 | US1 | BE-05、BE-10、FE-01、FE-02 |
| US1-5 | US1 | BE-06 |
| US1-6 | US1 | BE-04、FE-01 |
| US1-7 | US1 | BE-08、BE-09 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | BE-11、FE-06 |
| US2-2 | US2 | DB-03、BE-12、FE-05 |
| US2-3 | US2 | BE-13、FE-05 |
| US2-4 | US2、US3 | DB-04、DB-05、DB-06、DB-07、BE-14、BE-15、BE-16、FE-05、BE-22 |
| US3-1 | US3 | BE-17、FE-07 |
| US3-2 | US3 | BE-18、BE-19、FE-07、FE-08 |
| US3-3 | US3 | BE-17、FE-07 |

- 只有後端組驗證 FR-002、FR-007、FR-016、SC-003 的完整房滿／失效判定、已提交席位清理與併發收據。瀏覽器旅程驗證可見流程，單從畫面不足以觀測這些交易效果。
- FR-017、FR-018、NFR-001、SC-001、SC-002 由瀏覽器組驗證，因其斷言需要兩實際畫面、樣式、路徑或渲染時間。
- FR-009、FR-010 的 HTTP 與 UI 結果另有 Store 的可控時序測試。FR-015 的跨故事證據分別指向棋步、原座及聊天讀回。

## 風險與未涵蓋

### 干擾、候選比較及首次觀測

- **准入、準備、離席（BE-01～BE-03、BE-08～BE-09）**。F1 是相同使用者操作，但 UI 只看可見畫面；`OnlineRoomService.create/join/ready/leave` 有同種認證參數，但缺正式接線證據；`registerRoom/joinRoom/ready/leave` 的 Store 路徑能操作資料，不能重複證明 HTTP Bearer、回應格式或重送路由。`createRoom/addMember/createGame` 可直接寫狀態，缺完整准入、授權或收據，僅用 DB-01、DB-02 驗低階保存。保留原 HTTP：第一次建房回應後先讀席位再重送，準備首回應驗空盤及原 game.id，最後一席再比雙方各自回應。會員首讀早於補位，足以抓住離房未釋位、舊 ready 未清。等候房且固定業務時鐘，定時評估不會提供這些效果。
- **一般落子、終局及重送（BE-04～BE-07、FE-01）**。F2 及 HTTP moves 傳入實際當回合原席；service、Store 的 play 帶該身分或其雜湊，`OnlineRoom.play` 只以 memberId 判領域資格，`addMove` 只有資料寫入、`finish` 只有結果。保留領域連四分支與 HTTP 真接線，並在下一手/重送前用 `moves`／`savedGame` 確認提交。`snapshot` 只能讀領域值。同步、離房、時間推進可另寫裁定；一般案例固定 T0，且除目標外無其他命令。併發同手用首個雙回應加原收據與獨立棋步確認，僅以最終盤面無法看出處理順序。
- **落子到期，兩種發起者（DB-04、BE-14）**。同一手盤中小華始終是合法輪次，分別讓對手到期或自己到期。F2 可因介面先鎖而到不了目標，再保留真 HTTP 測 409／403。service.play 有原憑證，但缺少可獨立建立且保有真交易的組裝證據。Store.play 接實際席位的雜湊、有效手數、欄位和相同時點，隔離排程並從新連線首讀，可抓住應為 timeout 或 void 時仍 in_progress，以及需要等待時卻先判勝。對手是否在線是獨立條件，同一操作的四組分開核對。`OnlineRoom.play/evaluate` 需要兩步且不驗證房交易或收據。`assessRooms`、sync、leave 和 chat 能完成同一時間裁定，但不是同一發起者與操作，會替漏寫的 moves 補正；不在首讀前執行。
- **離房到期，兩種發起者（DB-05、BE-15）**。F3 可在發起前因畫面變化停用按鈕；HTTP 保留真正原身分和拒絕／離房狀態。service.leave 同樣無孤立組裝證據；Store.leave 帶原席雜湊與 Clock，單次至返回前包含應有的裁定與原席離開資格。獨立首讀可區分逾時、認輸、未裁定，以及有效席位釋出。domain resign、finish 或 evaluate 不保存，不等效。sync、chat、moves、排程及另一席離開可能搶先寫入，皆不在首次取證前執行。有效成員離房後 `members` 不能讀該已釋出的席位時間，因此對該人最後在線不作保存證明。
- **同步、暫停、單方到期等待、回來與雙方到期（DB-03、DB-06、DB-07、BE-12、BE-13、BE-16、FE-05）**。F3 原頁重整與 HTTP／service／Store sync 可執行原身分返回。Store sync 帶原席身份、Clock 及交易，首次 `members`／`savedGame` 能抓到錯續期及漏存裁定。`assessRooms` 可保存暫離或結局、無法代替原席返回；其交易證據由 DB-07 提供，僅證明受到明確呼叫時的行為。`OnlineRoom.checkIn/evaluate/away/expired` 只涵蓋記憶體計算。輪詢等同另一同步寫入者，會延長有效期限；第一觀測之前不得再輪詢或先呼叫 sync 當成讀取。固定 T+25 的另一席到 T+30 正好暫離；在 T+31 回來和 T+55 未回來分成不同局與情境。`savedGame` 只讀局結果，paused 本身須以該次公開快照取證。沒有唯讀房 status 界面，因此排程單獨提交 paused 的歸因不列為已覆蓋。
- **發訊到期、暫離發訊與訊息恢復（BE-17、BE-20～BE-22、FE-07）**。F4 可在已逾期時攔下送出；保留原 Bearer 的 HTTP POST，分別由在線與到期席位觸發。GET messages 是唯讀清單，不執行寫入或恢復；D4 沒有已公開的等價 Store／service 發訊入口。Store.play/leave、sync、assessRooms 能補做時間裁定，但有不同操作、資格、回應與副作用，不能補證 POST messages 自己保存裁定。首次獨立 `savedGame` 讀取前不執行其他命令，HTTP 尚欠排程隔離或提交來源，故保存歸因未涵蓋。一般發訊的次序與首筆保存由第一次 GET 及後續重開同庫證實。FE-07 額外驗證原頁文字、座位、棋子和外部頁零訊息。
- **前端亂序（FE-02）**。只有畫面能觀測是否短暫回退。當前 HTTP 快照、Store 或領域值正常都不能反證倒退。晚到回應後先讀畫面，再放行下一次輪詢，避免自行修正掩蓋錯誤。
- **可分辨的期限結果**。FR-005 保護落子副作用，合約 `info.description` 和 playMove 另要求獨立的 FR-010 裁定在受影響的操作回應前完成及保存。雙方仍有資格時，暫停中的原成員主動離開可認輸。已產生 timeout 或 void 時，任何較晚命令不得更改勝方或結果。DB-04～DB-07 對首次結果、原棋步及原在線時間的斷言可區分這些錯誤。

### 還缺的證據

- 參考摘錄有 Clock 注入與每秒 scheduler 宣告。實際啟用、採用哪個 Clock、HTTP 實際授權轉換、執行中的交易取時點與寫入歸屬都待實作驗證。僅把 HTTP 請求同時送出，不能證明落子先覆蓋最後一手或離房先完成。如需驗「已送出但尚未拿到房鎖」跨期限、末手與離房相反的實際提交次序，或在 HTTP 證明拒絕的那筆交易保存裁定，須有交易邊界的可觀測先後或可獨立控制排程的正式入口。DB-04、DB-05 只證明可控處理時點與 Store 交易；chat 另欠等價的公開寫入入口。
- 未規劃注入跨表提交失敗或掉線在提交臨界點的測試。合約描述互斥與回滾，研究確認容器和讀取入口，未提供可公開控制的故障點。以重送、首讀和同庫重啟保護已完成操作的對外承諾。
- 合約有拒絕碼時照用；終局／會員等複合狀態若未指定優先序，另測單一前提。到期後原席的獨立聊天 GET 權限及同步快照是否保留歷史訊息，規格與合約未明訂該非必要分支；測試主張限於原席的棋局等待／裁定、有效席位聊天室以及房外身分隔離。原人機策略的精確走法未附，FE-03 只驗可進入、有效行棋及回合。
- NFR-001 限本機前景雙頁及無額外延遲。正式測試環境的依賴、容器與 2 秒數據待實作時取得。格式查核只核對文件。

