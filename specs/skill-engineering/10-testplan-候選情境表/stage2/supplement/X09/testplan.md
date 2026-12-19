# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[spec.md](spec.md)、[plan.md](plan.md) 的系統介面盤點、[技術堆疊](techstack.md)、[技術研究](research.md)、[REST 合約](contracts/openapi.yaml)、[資料模型](data/data-model.dbml)、[UI 規劃](ui/plan.md)。
- **不納入**：
  - 規格 Out of Scope 所列的對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單。這些功能不在首版開發範圍。
  - 無 FR、NFR 或 SC 整項排除。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立獨立席位、開局與行棋的共用前置 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 從已確認一手的對局驗證返回與裁定 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用已開局與原頁重整的流程，驗證訊息續接 |

- 各案例以獨立資料重建前置狀態。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3 O1、O5、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3 O2、§4–5 | US1、US2、US3 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3、§4–5 | US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom；`data/data-model.dbml` D3 | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4，公開 Store 與 HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium，雙頁及獨立訪客情境 | `npm --prefix connect-four/frontend run test:e2e` |

命令取自 `research.md` §4。D4 從 B4 驗證寫入、跨重啟重讀及順序，研究與參考宣告沒有 D4 公開 Store 方法。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| `OnlineRoomStore.createRoom`、`members`、`createGame`、`addMove`、`savedGame`、`assessRooms` | D1、D2、D3 | 席位漏存、棋步排序錯、到期裁定未入庫 | HTTP 身分與畫面 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、準備與競爭重送錯誤 | 畫面提示與雙頁渲染 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 非法行棋、重送、勝負裁定 | 更新到對手頁的時間 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 期限、原席續局、關房及終局持久性 | 斷線提示與頁面還原 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 房內權限、字數、排序、重送及重啟保存 | 純文字的 DOM 呈現 |

### 瀏覽器

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| 模式選單、入房及準備 | F1 | 模式入口、房間與拒絕提示錯誤 | 准入交易鎖實作 |
| 可聚焦欄按鈕、棋盤、回合及結果 | F2 | 舊畫面回退、非當前頁欄位可用、終局未鎖盤 | 交易重播與寫入順序 |
| 離開、等待重連與原頁重整 | F3 | 等待提示缺失、原頁重整後進錯席 | 最後在線的 MySQL 儲存精度 |
| 聊天輸入、發訊者與訊息清單 | F4 | 文字被當標記、訊息次序錯、房外畫面顯示訊息 | 交易衝突時收據提交次數 |

## 測試資料與環境

### 環境

- **資料庫**：後端與瀏覽器測試各使用隔離 MySQL 8.4。每個案例前重置房間、席位、棋局、在線、訊息與收據資料。重啟案例在同一案例內保留原資料庫。
- **瀏覽器**：測試後端 8194、前端 5194。每位玩家使用獨立瀏覽器情境，每案以空白分頁開始。原頁重整保留該頁身分。
- **時間**：T0 為 2026-12-14 12:00:00 UTC。非時間案例固定在 T0。時間案例依指定時點推進，明列的報到之外沒有額外在線更新。瀏覽器續局案例只斷開指定玩家的連線。
- **先手**：除指定小華先手的案例外，抽籤結果固定為小明先手。
- **HTTP 測試輸入**：小明、小華、小美各自使用獨立的測試 Bearer。房碼與 id 分別取自該房 `room.code`、`room.id`、`room.youMemberId` 及 `room.game.id`。每次新操作用不同 UUID，`O(n)` 是測試端指定的 `00000000-0000-4000-8000-` 加 12 位十進位補零的 n。未另指明時，依案例內操作順序分配未使用的 n。重送沿用原 UUID、操作者與 body。
- **Store 測試輸入**：R、M、H、G 分別是 `O(901)` 至 `O(904)`，指定房間、小明、小華、棋局。U、V 是兩組各 32 位元組的測試值，分別全為 `01`、`02`。
- **同步量測**：FE-01 使用兩個已連線的前景頁，無額外網路延遲，業務時間正常流逝。每手以操作方收到成功確認起算，用同一時基記錄對手棋步、回合或終局首次可見的時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 等候房 | 小明（M）、房間 R，房碼 `ROOM42` | 呼叫 `OnlineRoomStore.createRoom(R, "ROOM42", M, "小明", U, T0)` | US1 DB-01 之後 |
| Store 一手棋局 | R 內小明、小華，棋局 G，第 1 手在欄 1 | 「Store 等候房」後呼叫 `addMember(R, H, "小華", YELLOW, V, T0)`、`createGame(R, G, M, T0)`、`addMove(G, 1, 1)` | US1 DB-02 之後 |
| API 單席房 | 小明已在等候房 | 小明 `POST /api/online/rooms`，body 含 `nickname:"小明"` 與新 `operationId` | US1 BE-01 之後 |
| API 雙席房 | 小明、小華均未準備 | 「API 單席房」，小華 `POST /api/online/rooms/join`，body 含該房 `code`、`nickname:"小華"` 與新 `operationId` | US1 BE-02 之後 |
| API 小明已準備 | 只有小明準備 | 「API 雙席房」，小明 `POST /api/online/rooms/{roomId}/ready`，body 僅含新 `operationId` | US1 BE-06 之後 |
| API 已開局 | 雙席均準備，小明先手且空盤 | 「API 小明已準備」，小華 `POST /api/online/rooms/{roomId}/ready`，body 僅含新 `operationId` | US1 BE-07 之後 |
| API 一手盤 | 小明第 1 手在欄 1 底列，輪到小華 | 「API 已開局」，小明 `POST /api/online/rooms/{roomId}/moves`，body 含新 `operationId`、該局 `gameId`、`turnNumber:1`、`columnNumber:1` | US1 BE-09 之後 |
| API 小明勝局 | 按欄序 1、2、1、2、1、2、1，小明第 7 手直連四 | 「API 已開局」，依下方欄序規則送出七手 | US1 BE-18 之後 |
| 瀏覽器雙席 | 兩個獨立頁面已入房 | 各選「線上雙人」。小明輸入「暱稱」小明後按「建立房間」。小華輸入「暱稱」小華與小明頁取得的「房碼」，按「加入房間」 | US1 FE-01 之後 |
| 瀏覽器已開局 | 雙頁空盤，小明先手 | 「瀏覽器雙席」，兩頁各按「準備」 | US1 FE-01 之後 |
| 瀏覽器一手盤 | 雙頁都有欄 1 底列第一顆棋 | 「瀏覽器已開局」，小明選第 1 欄，等雙頁都顯示第 1 手 | US1 FE-01 之後 |
| API 單則訊息 | 一手盤，小明已送「你好」 | 「API 一手盤」，小明 `POST /api/online/rooms/{roomId}/messages`，body 為 `{operationId:O(301),messageText:"你好"}` | US3 BE-38 之後 |

**欄序規則**：從空盤開始，欄序的第 n 項 c 代表以當前玩家 `POST /api/online/rooms/{roomId}/moves`，body 為 `{operationId:O(n),gameId:該局的 id,turnNumber:n,columnNumber:c}`。奇數手小明、偶數手小華。空盤是由頂至底 6 × 7 的 null。全文引用列號時由底往上數。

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

- 欄位和值按型別精確比對。盤面按六列七欄逐格比對，未指定落子的格為空。比對整盤、回合或結果「維持」時，以操作前已確認的投影逐欄比對。
- 「恰好」比較數量與成員。座位集合忽略順序，棋步和訊息清單依序比較。訊息保留 Unicode 碼位與原字串。雙方快照比較棋局投影，不比較請求者欄位。
- 訊息或盤面「顯示」以可見文字、可見棋格或操作控制狀態判定。訊息中的標記字元須原樣可見。
- 期限門檻含等於。同步延遲使用同一量測時鐘，2 秒內為差值 ≤ 2000 ms。

### US1 與朋友從建房玩到終局

- **Independent Test**：由 FE-01 驗證。

#### DB-01 建房後讀回初始席位

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、OnlineRoomStore.members
- **意圖**：防止建房後第一個席位讀不回來。
- **前置條件**：環境段「資料庫」、環境段「Store 測試輸入」
- **輸入**：createRoom(R, "ROOM42", M, "小明", U, T0)，再從新連線 members(R)。
- **觀測通道**：members(R) 公開回傳值。
- **預期輸出**：恰好一席，id=M、nickname=小明、ready=false。
- **必須不變**：無，操作前沒有本次新建的資料。
- **預期 Red**：名單為空。
- **需求依據**：FR-015

#### DB-02 重讀棋局保留已寫棋步

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.addMember、OnlineRoomStore.createGame、OnlineRoomStore.addMove、OnlineRoomStore.savedGame
- **意圖**：防止已提交的首手在重讀時遺失。
- **前置條件**：Fixture「Store 等候房」
- **輸入**：addMember(R, H, "小華", YELLOW, V, T0)，createGame(R, G, M, T0)，addMove(G, 1, 1)，再從新連線 savedGame(R)。
- **觀測通道**：savedGame(R) 公開回傳值。
- **預期輸出**：棋局 id=G，moves 恰好為 (G,1,1)。
- **必須不變**：firstMemberId 仍是建局時傳入的 M。
- **預期 Red**：moves 為空。
- **需求依據**：FR-015

#### BE-01 暱稱建房取得房碼

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建房回應沒有可分享房碼。
- **前置條件**：環境段「HTTP 測試輸入」
- **輸入**：小明送出 {operationId:O(101),nickname:"小明"}。
- **觀測通道**：建房 HTTP 回應。
- **預期輸出**：201，room.status=waiting，room.code 為長度 1 至 32 的字串，members 只有小明，room.youMemberId 等於該席 id。
- **必須不變**：無，操作前沒有本次新建的資料。
- **預期 Red**：201，room.code 為空字串。
- **需求依據**：FR-001

#### BE-02 房碼加入同一房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止加入者被放入不同房間。
- **前置條件**：Fixture「API 單席房」
- **輸入**：小華送出 {operationId:O(102),code:該房房碼,nickname:"小華"}。
- **觀測通道**：建房、加入 HTTP 回應。
- **預期輸出**：201，room.id 與房碼等於小明建房值，members 恰好有小明及小華，占不同座位，youMemberId 等於小華席位 id。
- **必須不變**：小明的 id 和 assignedSeat 維持建房值。
- **預期 Red**：201，room.id 與建房 id 不同。
- **需求依據**：FR-001、US1-1

#### BE-03 房滿拒絕第三席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止雙席房容許第三人。
- **前置條件**：Fixture「API 雙席房」
- **輸入**：小美送出 {operationId:O(103),code:該房房碼,nickname:"小美"}。
- **觀測通道**：加入回應及小明 POST /api/online/rooms/{roomId}/sync 快照。
- **預期輸出**：409，code=ROOM_FULL。
- **必須不變**：雙席名單與座位維持操作前值。
- **預期 Red**：201，room.members 出現小美。
- **需求依據**：FR-002、US1-2

#### BE-04 不存在的房碼拒絕入房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止不存在的房碼被當成有效邀請。
- **前置條件**：環境段「資料庫」
- **輸入**：小美送出 {operationId:O(104),code:"MISSING42",nickname:"小美"}。
- **觀測通道**：加入回應。
- **預期輸出**：404，code=ROOM_NOT_FOUND。
- **必須不變**：無，資料庫起始無房間且錯誤回應無房間投影。
- **預期 Red**：201 且有房間快照。
- **需求依據**：FR-002、US1-2

#### BE-05 最後一席同時僅能分配一次

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join
- **意圖**：防止兩個並行加入都取得最後一席。
- **前置條件**：Fixture「API 單席房」
- **輸入**：同時送出小華 {operationId:O(105),code:該房房碼,nickname:"小華"} 與小美 {operationId:O(106),code:該房房碼,nickname:"小美"}。
- **觀測通道**：兩份加入回應；小明 POST /api/online/rooms/{roomId}/sync 快照。
- **預期輸出**：回應狀態集合恰好為 201、409，拒絕碼 ROOM_FULL。快照恰有兩席，新增席 id 等於成功回應的 youMemberId。
- **必須不變**：原小明席的 id 與顏色維持。
- **預期 Red**：兩份回應皆 201。
- **需求依據**：FR-002、FR-016

#### BE-06 只準備一席時繼續等候

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止單方準備即開局。
- **前置條件**：Fixture「API 雙席房」
- **輸入**：小明送出 {operationId:O(107)}。
- **觀測通道**：準備回應的 room。
- **預期輸出**：200，小明 ready=true、room.status=waiting。
- **必須不變**：小華 ready=false，game=null。
- **預期 Red**：room.status=playing。
- **需求依據**：FR-003

#### BE-07 雙方準備開一局空盤

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/{roomId}/ready、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止雙方準備後看到不同的開局。
- **前置條件**：Fixture「API 小明已準備」
- **輸入**：小華送出 {operationId:O(108)}；小明以原身分同步。
- **觀測通道**：準備與同步回應。
- **預期輸出**：兩位皆 ready=true，room.status=playing，兩邊 game.id 相同，空盤、moveCount=0，currentMemberId=firstMemberId=小明 id，turnNumber=1。
- **必須不變**：雙席名單與座位維持操作前值。
- **預期 Red**：兩邊 game.id 不同。
- **需求依據**：FR-003、US1-3

#### BE-08 重送準備保留原開局

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/{roomId}/ready、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止第二席準備重送時重開。
- **前置條件**：Fixture「API 已開局」
- **輸入**：小華以原 Bearer 將 {operationId:開局準備時的 operationId} 原樣重送兩次。
- **觀測通道**：兩次準備收據與兩席同步快照。
- **預期輸出**：兩次均 200，receipt 與原準備相同。
- **必須不變**：雙方 game.id、空盤、手數與先手維持原值。
- **預期 Red**：重送後 game.id 換成新 id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-09 第一手落底並交棒

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法首手沒有完成一次行棋轉換。
- **前置條件**：Fixture「API 已開局」
- **輸入**：小明送出 body 為 {operationId:O(1),gameId:該局 id,turnNumber:1,columnNumber:1}。
- **觀測通道**：落子回應的 room.game。
- **預期輸出**：200，棋盤欄 1 底列為小明棋色，lastMove.rowNumber=1，moveCount=1，turnNumber=2，currentMemberId=小華 id。
- **必須不變**：game.id 與 result=in_progress 維持。
- **預期 Red**：首棋浮在第 2 列。
- **需求依據**：FR-004、FR-005

#### BE-10 拒絕非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止非當前玩家被寫入棋局。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小明送出 body 為 {operationId:O(101),gameId:該局 id,turnNumber:2,columnNumber:2}。
- **觀測通道**：落子 HTTP 回應；POST /api/online/rooms/{roomId}/sync 回應的 game。
- **預期輸出**：409，code=WRONG_TURN。
- **必須不變**：已確認棋盤、手數、行棋者與結果維持操作前值。
- **預期 Red**：200 且手數變成 2。
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕舊手數

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止舊手數被寫入棋局。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小華送出 body 為 {operationId:O(102),gameId:該局 id,turnNumber:1,columnNumber:2}。
- **觀測通道**：落子 HTTP 回應；POST /api/online/rooms/{roomId}/sync 回應的 game。
- **預期輸出**：409，code=STALE_TURN。
- **必須不變**：已確認棋盤、手數、行棋者與結果維持操作前值。
- **預期 Red**：200 且手數變成 2。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿欄被寫入棋局。
- **前置條件**：Fixture「API 已開局」
- **輸入**：先按欄序 3、3、3、3、3、3。小明送出 body 為 {operationId:O(7),gameId:該局 id,turnNumber:7,columnNumber:3}。
- **觀測通道**：落子 HTTP 回應；POST /api/online/rooms/{roomId}/sync 回應的 game。
- **預期輸出**：409，code=COLUMN_FULL。
- **必須不變**：已確認棋盤、手數、行棋者與結果維持操作前值。
- **預期 Red**：200 且手數變成 7。
- **需求依據**：FR-005、US1-5

#### BE-13 拒絕越界欄

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止越界欄被寫入棋局。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小華送出 body 為 {operationId:O(103),gameId:該局 id,turnNumber:2,columnNumber:8}。
- **觀測通道**：落子 HTTP 回應；POST /api/online/rooms/{roomId}/sync 回應的 game。
- **預期輸出**：400，code=INVALID_COLUMN。
- **必須不變**：已確認棋盤、手數、行棋者與結果維持操作前值。
- **預期 Red**：回應 200，手數變成 2。
- **需求依據**：FR-005、US1-5

#### BE-14 同一手並行提交只確認一次

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D1、D2／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同一手競爭時計入兩次。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小華同時送兩份 body 為 {operationId:O(104),gameId:該局 id,turnNumber:2,columnNumber:1}。
- **觀測通道**：兩份落子回應、兩席提交後同步快照。
- **預期輸出**：兩份皆 200，receipt 完整相同，move.turnNumber=2、rowNumber=2。欄 1 底列小明、上方小華，moveCount=2，turnNumber=3，currentMemberId=小明 id。
- **必須不變**：game.id、底列首棋與 in_progress 維持。
- **預期 Red**：moveCount=3，或同一操作得到不同收據。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-15 判定橫向連四

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止符合此盤面條件的連四未判勝。
- **前置條件**：Fixture「API 已開局」，按欄序規則先送最後一手以外的棋步。
- **輸入**：完整欄序 1,1,2,2,3,3,4，送出該序列最後一手。
- **觀測通道**：落子回應的 room.game。
- **預期輸出**：200，room.status=finished、result=connect_four、winnerMemberId=小明 id、moveCount=7、currentMemberId=null、turnNumber=null。連線格（欄,列）為 (1,1)、(2,1)、(3,1)、(4,1)。
- **必須不變**：game.id 與先前已放棋子的位置及顏色維持。
- **預期 Red**：result=in_progress 或 draw。
- **需求依據**：FR-006、US1-6

#### BE-16 判定右上斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止符合此盤面條件的連四未判勝。
- **前置條件**：Fixture「API 已開局」，按欄序規則先送最後一手以外的棋步。
- **輸入**：完整欄序 7,2,1,5,6,6,5,7,7,2,7,1,6,1,4，送出該序列最後一手。
- **觀測通道**：落子回應的 room.game。
- **預期輸出**：200，room.status=finished、result=connect_four、winnerMemberId=小明 id、moveCount=15、currentMemberId=null、turnNumber=null。連線格（欄,列）為 (4,1)、(5,2)、(6,3)、(7,4)。
- **必須不變**：game.id 與先前已放棋子的位置及顏色維持。
- **預期 Red**：result=in_progress 或 draw。
- **需求依據**：FR-006、US1-6

#### BE-17 判定右下斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止符合此盤面條件的連四未判勝。
- **前置條件**：Fixture「API 已開局」，按欄序規則先送最後一手以外的棋步。
- **輸入**：完整欄序 2,3,4,4,4,5,7,1,3,1,6,3,3,7,5，送出該序列最後一手。
- **觀測通道**：落子回應的 room.game。
- **預期輸出**：200，room.status=finished、result=connect_four、winnerMemberId=小明 id、moveCount=15、currentMemberId=null、turnNumber=null。連線格（欄,列）為 (3,4)、(4,3)、(5,2)、(6,1)。
- **必須不變**：game.id 與先前已放棋子的位置及顏色維持。
- **預期 Red**：result=in_progress 或 draw。
- **需求依據**：FR-006、US1-6

#### BE-18 判定直向連四

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止符合此盤面條件的連四未判勝。
- **前置條件**：Fixture「API 已開局」，按欄序規則先送最後一手以外的棋步。
- **輸入**：完整欄序 1,2,1,2,1,2,1，送出該序列最後一手。
- **觀測通道**：落子回應的 room.game。
- **預期輸出**：200，room.status=finished、result=connect_four、winnerMemberId=小明 id、moveCount=7、currentMemberId=null、turnNumber=null。連線格（欄,列）為 (1,1)、(1,2)、(1,3)、(1,4)。
- **必須不變**：game.id 與先前已放棋子的位置及顏色維持。
- **預期 Red**：result=in_progress 或 draw。
- **需求依據**：FR-006、US1-6

#### BE-19 滿盤無連四判和局

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤無連四被判一方獲勝。
- **前置條件**：Fixture「API 已開局」，按欄序規則先送前 41 手。
- **輸入**：完整欄序 6,4,1,6,6,2,6,3,1,1,5,1,1,5,3,2,2,5,6,5,4,6,5,2,2,7,5,3,4,2,4,7,1,4,7,3,7,4,3,3,7,7。小華送出 body 為 {operationId:O(42),gameId:該局 id,turnNumber:42,columnNumber:7}。
- **觀測通道**：落子回應的 room.game。
- **預期輸出**：200，moveCount=42，盤面無空格，result=draw，winnerMemberId、turnNumber、currentMemberId 均為 null。
- **必須不變**：先前 41 顆棋位置及顏色維持。
- **預期 Red**：result=connect_four，winnerMemberId 非空。
- **需求依據**：FR-006、US1-6

#### BE-20 滿盤最後手的連四優先判勝

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止符合此盤面條件的連四未判勝。
- **前置條件**：Fixture「API 已開局」，按欄序規則先送最後一手以外的棋步。
- **輸入**：完整欄序 1,2,2,5,6,2,5,3,4,4,2,1,2,2,3,3,6,7,7,6,6,1,1,1,6,1,4,3,3,5,3,7,7,4,6,7,7,5,4,5,4,5，送出該序列最後一手。
- **觀測通道**：落子回應的 room.game。
- **預期輸出**：200，room.status=finished、result=connect_four、winnerMemberId=小華 id、moveCount=42、currentMemberId=null、turnNumber=null。連線格（欄,列）為 (5,3)、(5,4)、(5,5)、(5,6)。
- **必須不變**：game.id 與先前已放棋子的位置及顏色維持。
- **預期 Red**：result=in_progress 或 draw。
- **需求依據**：FR-006、US1-6

#### BE-21 拒絕終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局後落子被寫入棋局。
- **前置條件**：Fixture「API 小明勝局」
- **輸入**：小華送出 body 為 {operationId:O(8),gameId:該局 id,turnNumber:8,columnNumber:2}。
- **觀測通道**：落子 HTTP 回應；POST /api/online/rooms/{roomId}/sync 回應的 game。
- **預期輸出**：409，code=GAME_FINISHED。
- **必須不變**：已確認棋盤、手數、行棋者與結果維持操作前值。
- **預期 Red**：200 且終局手數變成 8。
- **需求依據**：FR-005、US1-5

#### BE-22 同房雙席讀到同一已確認盤面

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止對手的同步回應落後已提交落子。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小華及小明依序以各自原 Bearer 同步同一 roomId。
- **觀測通道**：兩份同步回應的 game。
- **預期輸出**：均 200，棋盤只有欄 1 底列小明棋，moveCount=1，turnNumber=2，currentMemberId=小華 id。
- **必須不變**：已確認棋盤、手數、行棋者與結果維持操作前值。
- **預期 Red**：小華 moveCount=0。
- **需求依據**：FR-004、US1-4

#### BE-23 等候房離開後可補位且準備清空

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止等候房補位後仍保留原本的準備狀態。
- **前置條件**：Fixture「API 小明已準備」
- **輸入**：小華離開 {operationId:O(109)}。小美以 {operationId:O(110),code:原房房碼,nickname:"小美"} 加入。
- **觀測通道**：離開、補位回應與小明同步快照。
- **預期輸出**：離開 200、加入 201；原房只有小明、小美，兩席 ready=false，game=null。
- **必須不變**：原房 id、房碼與小明席 id 維持。
- **預期 Red**：補位回應的小明仍為 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-24 最後一席離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止空房的舊房碼仍可加入。
- **前置條件**：Fixture「API 單席房」
- **輸入**：小明送 {operationId:O(111)} 離開後，小美送 {operationId:O(112),code:原房房碼,nickname:"小美"}。
- **觀測通道**：離開與加入 HTTP 回應。
- **預期輸出**：離開 200，加入 404 且 code=ROOM_NOT_FOUND。
- **必須不變**：無，最後一席主動離開後，兩個回應均不提供可前後讀取的房間投影。
- **預期 Red**：小美加入回應 201。
- **需求依據**：FR-007、FR-002、US1-7

#### BE-25 原加入請求重送仍返回同席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止原加入請求重送時取得第二個席位。
- **前置條件**：Fixture「API 雙席房」。
- **輸入**：小華以同 Bearer 送出原 {operationId:原加入送出的 UUID,code:該房房碼,nickname:"小華"}。
- **觀測通道**：首送、重送的 HTTP 回應及同步快照。
- **預期輸出**：重送 201，receipt 與首送完全相同，youMemberId 等於原小華 id。
- **必須不變**：雙席 id、顏色與使用的房間 id 維持。
- **預期 Red**：重送回覆與首次不同的成員 id。
- **需求依據**：FR-016

#### BE-26 抽中第二席時由小華先手

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止先手固定指派給房主。
- **前置條件**：Fixture「API 小明已準備」，環境段「先手」本案固定抽中小華。
- **輸入**：小華送出 {operationId:O(121)}。
- **觀測通道**：準備 HTTP 回應及原兩席同步快照。
- **預期輸出**：兩方 firstMemberId 與 currentMemberId 均等於小華 id，turnNumber=1。
- **必須不變**：兩位原有座位與 id 維持。
- **預期 Red**：firstMemberId 為小明 id。
- **需求依據**：FR-003

#### BE-27 連四確定後離房保留原裁定

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止較晚的主動離開改寫已確認的連四結果。
- **前置條件**：Fixture「API 小明勝局」。
- **輸入**：小明送出 {operationId:O(122)} 離房，小華用原 Bearer 同步房間。
- **觀測通道**：離房回應與小華同步快照。
- **預期輸出**：離房 200，房間仍為 finished，棋局仍為 connect_four，小明仍為勝方。
- **必須不變**：已確認的棋局 id、盤面、7 手及終局結果維持。
- **預期 Red**：同步顯示 resignation 且小華成為勝方。
- **需求依據**：FR-006、FR-016

#### FE-01 雙頁建房準備並七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上表單、欄按鈕、棋盤與結果
- **意圖**：防止兩個獨立頁面無法完成同一局七手直連四。
- **前置條件**：環境段「瀏覽器」「先手」「同步量測」。
- **輸入**：
  1. 兩頁選「線上雙人」。小明填「暱稱」小明按「建立房間」，小華填「暱稱」小華與小明頁顯示的「房碼」，按「加入房間」。
  2. 小明按「準備」。
  3. 小華按「準備」。
  4. 小明選第 1 欄。
  5. 小華選第 2 欄。
  6. 小明選第 1 欄。
  7. 小華選第 2 欄。
  8. 小明選第 1 欄。
  9. 小華選第 2 欄。
  10. 小明選第 1 欄。
- **觀測通道**：兩頁可見房碼、座位、準備、棋格、手數、回合與欄控制。每手記錄提交者收到成功確認的時刻與對手頁同時呈現該手及新狀態的時刻。
- **預期輸出**：
  1. 兩頁顯示相同房碼與同一對小明、小華座位。
  2. 兩頁顯示小明已準備、小華未準備，沒有可落子的棋盤。
  3. 兩頁顯示同一空盤及第 0 手，只有小明頁可行棋。
  4. 兩頁均顯示1手且只有小華頁可行棋。第 1 手在第 1 欄第 1 列，兩頁棋色及落點一致。對手頁在該手確認成功後 ≤ 2000 ms 顯示棋步與新回合。
  5. 兩頁均顯示2手且只有小明頁可行棋。第 2 手在第 2 欄第 1 列，兩頁棋色及落點一致。對手頁在該手確認成功後 ≤ 2000 ms 顯示棋步與新回合。
  6. 兩頁均顯示3手且只有小華頁可行棋。第 3 手在第 1 欄第 2 列，兩頁棋色及落點一致。對手頁在該手確認成功後 ≤ 2000 ms 顯示棋步與新回合。
  7. 兩頁均顯示4手且只有小明頁可行棋。第 4 手在第 2 欄第 2 列，兩頁棋色及落點一致。對手頁在該手確認成功後 ≤ 2000 ms 顯示棋步與新回合。
  8. 兩頁均顯示5手且只有小華頁可行棋。第 5 手在第 1 欄第 3 列，兩頁棋色及落點一致。對手頁在該手確認成功後 ≤ 2000 ms 顯示棋步與新回合。
  9. 兩頁均顯示6手且只有小明頁可行棋。第 6 手在第 2 欄第 3 列，兩頁棋色及落點一致。對手頁在該手確認成功後 ≤ 2000 ms 顯示棋步與新回合。
  10. 兩頁均顯示「小明獲勝」並停用各欄。第 7 手在第 1 欄第 4 列，兩頁棋色及落點一致。對手頁在該手確認成功後 ≤ 2000 ms 顯示棋步與終局鎖盤。
- **必須不變**：兩頁房碼和兩席自步驟 1 建立後維持。
- **預期 Red**：第 7 手後有一頁仍顯示第 6 手，或終局顯示不同勝方。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到的同房舊盤不得覆蓋新版

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤與回合
- **意圖**：防止同房舊版本晚到時回退盤面。
- **前置條件**：Fixture「瀏覽器一手盤」，保存小明頁的一手同步回應。
- **輸入**：小華選第 2 欄，待小明頁呈現第 2 手，再讓先前保留的一手同步回應抵達小明頁。
- **觀測通道**：小明頁可見棋格、手數、回合、欄控制。
- **預期輸出**：小明頁仍顯示第 2 手，欄 1 與欄 2 底列分別有小明、小華的棋，顯示「輪到你了」。
- **必須不變**：第 2 手已出現後的棋盤、手數、輪到小明及欄位可用狀態均維持。
- **預期 Red**：小明頁回到第 1 手及「等待對手落子」。
- **需求依據**：FR-004、US1-4

#### FE-03 同機模式可落子並返回模式選單

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與同機棋盤
- **意圖**：防止線上模式改動使同機玩法失效。
- **前置條件**：環境段「瀏覽器」
- **輸入**：選「同機雙人」，依序選第 1、2 欄，再返回模式選單。
- **觀測通道**：同機棋盤及選單畫面。
- **預期輸出**：兩棋分別落在第 1、2 欄底格，棋色依紅黃輪替；返回顯示「同機雙人」「線上雙人」「人機對戰」。
- **必須不變**：選擇第二欄時，第一欄底格的棋不移動。
- **預期 Red**：第二次落子後畫面仍只有第一顆棋。
- **需求依據**：FR-017、US1-8

#### FE-04 人機模式能回應玩家落子

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與人機棋盤
- **意圖**：防止人機模式無法完成玩家與電腦的第一輪。
- **前置條件**：環境段「瀏覽器」
- **輸入**：選「人機對戰」，玩家選第 4 欄，等電腦走完。
- **觀測通道**：人機棋盤和玩家、電腦席位畫面。
- **預期輸出**：盤面恰好兩顆棋，玩家的棋在第 4 欄底格，另有一顆電腦棋，回到玩家可操作。
- **必須不變**：玩家落子一經呈現，其位置與顏色維持。
- **預期 Red**：電腦回合結束後盤面仍僅一顆棋。
- **需求依據**：FR-017、US1-8

#### FE-05 線上盤面採核准桌遊配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤及呈現樣式
- **意圖**：防止線上棋盤未採 UI 規劃的外觀。
- **前置條件**：Fixture「瀏覽器一手盤」
- **輸入**：小華選第 2 欄後查看線上房間。
- **觀測通道**：線上棋盤、棋子及頁面可見樣式。
- **預期輸出**：背景色 #0B1630，紅棋 #F76472、黃棋 #FFD15C；字體堆疊以 system-ui 開頭並含 sans-serif。棋欄可聚焦且可讀出文字名稱。
- **必須不變**：環境背景、字體與已存在的小明棋色維持。
- **預期 Red**：線上背景為白色。
- **需求依據**：FR-018、US1-8

#### FE-06 滿房顯示拒絕原因

- **類型**：TDD Slice
- **介面／seam**：F1／線上入房表單
- **意圖**：防止入房失敗未呈現對應原因。
- **前置條件**：Fixture「瀏覽器雙席」
- **輸入**：第三頁選「線上雙人」，輸入小美及兩頁顯示的房碼，按「加入房間」。
- **觀測通道**：訪客表單提示與房內座位畫面。
- **預期輸出**：第三頁顯示「房間已滿」，原兩頁沒有小美席。
- **必須不變**：原兩位玩家的席位維持。
- **預期 Red**：第三頁顯示房間等候畫面。
- **需求依據**：FR-002、US1-2

#### FE-07 無效房碼顯示拒絕原因

- **類型**：TDD Slice
- **介面／seam**：F1／線上入房表單
- **意圖**：防止入房失敗未呈現對應原因。
- **前置條件**：環境段「瀏覽器」、環境段「資料庫」
- **輸入**：選「線上雙人」，輸入小美與 MISSING42，按「加入房間」。
- **觀測通道**：訪客表單提示與房內座位畫面。
- **預期輸出**：顯示「找不到房間，或房碼已失效」。
- **必須不變**：無，未建立房間與席位。
- **預期 Red**：顯示房間等候畫面。
- **需求依據**：FR-002、US1-2

#### FE-08 雙頁和局顯示一致且停用棋欄

- **類型**：TDD Slice
- **介面／seam**：F2／雙頁棋盤與終局
- **意圖**：防止滿盤和局只更新其中一頁。
- **前置條件**：Fixture「瀏覽器已開局」。兩頁輪流選欄，前 41 手依序為 6、4、1、6、6、2、6、3、1、1、5、1、1、5、3、2、2、5、6、5、4、6、5、2、2、7、5、3、4、2、4、7、1、4、7、3、7、4、3、3、7。每手在對手頁顯示後才選下一欄。
- **輸入**：小華選第 7 欄送出第 42 手。
- **觀測通道**：雙頁結果文字、盤面、手數及欄控制。
- **預期輸出**：兩頁均顯示「和局」及 42 手，第 7 欄頂格為小華棋色，沒有可落子的欄按鈕。
- **必須不變**：兩頁原 41 顆棋的位置和棋色維持。
- **預期 Red**：一頁仍顯示「等待對手落子」，手數為 41。
- **需求依據**：FR-006、US1-6

### US2 離線後在期限內續局

- **Independent Test**：由 FE-09 驗證。

#### DB-03 定時評估保存逾時作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、OnlineRoomStore.savedGame
- **意圖**：防止兩席均到期的評估未保存終局。
- **前置條件**：Fixture「Store 一手棋局」，兩席的最後確認在線均為 T0。
- **輸入**：以固定在 T0+30s 的 Clock 呼叫 assessRooms，再從新連線 savedGame(R)。
- **觀測通道**：savedGame 公開回傳值。
- **預期輸出**：result=void，winner 無值。
- **必須不變**：id=G，firstMemberId=M，moves 恰好為 (G,1,1)。
- **預期 Red**：result=in_progress。
- **需求依據**：FR-010、FR-015

#### BE-28 對局中離開判對手獲勝

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止行棋中主動離開沒有判認輸。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小明送出 {operationId:O(201)}，小華同步。
- **觀測通道**：離開收據及小華同步快照。
- **預期輸出**：200，game.result=resignation、winnerMemberId=小華 id、status=finished、currentMemberId 與 turnNumber=null。
- **必須不變**：棋盤與已確認手數維持輸入前值。
- **預期 Red**：同步結果仍為 in_progress。
- **需求依據**：FR-008、US2-1

#### BE-29 重送離開重播一次認輸收據

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止離開重送改寫已裁定結果。
- **前置條件**：Fixture「API 一手盤」，小明先送出 {operationId:O(202)} 離開。
- **輸入**：小明再以同 body、同 Bearer 重送；小華同步。
- **觀測通道**：原離開回應、重送回應與小華前後同步快照。
- **預期輸出**：重送 200，receipt 等於原 receipt 且 room=null。
- **必須不變**：小華前後快照的棋局、resignation 與勝方均相同。
- **預期 Red**：重送沒有原收據或勝方變動。
- **需求依據**：FR-016

#### BE-30 5 秒門檻暫停並拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/moves
- **意圖**：防止已暫離的對局繼續落子。
- **前置條件**：Fixture「API 一手盤」，小明最後在線固定 T0，小華在 T0+4s 同步。
- **輸入**：T0+4.999999s 小華同步；T0+5s 再同步後送 {operationId:O(203),gameId:該局 id,turnNumber:2,columnNumber:2}。
- **觀測通道**：小華同步與落子回應。
- **預期輸出**：4.999999s 時 status=playing；5s 時 status=paused 且小明 presence=away；落子 409、code=GAME_PAUSED。
- **必須不變**：棋盤與已確認手數維持輸入前值。
- **預期 Red**：T0+5s 落子回應 200，手數變 2。
- **需求依據**：FR-009、US2-2

#### BE-31 服務重啟後 30 秒前原席返回

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止在期限內的原身分重啟後遺失席位與棋局。
- **前置條件**：Fixture「API 一手盤」，小明最後在線為 T0。
- **輸入**：保留原資料庫重啟服務。小華於 T0+28s 同步；小明於 T0+29.999999s 以原 Bearer 同步。
- **觀測通道**：小明斷線前與重啟後同步快照。
- **預期輸出**：小明回應 200、status=playing、canAct=true。
- **必須不變**：room.id、room.code、youMemberId、assignedSeat、game.id、棋盤、手數、先手、下一手、當前行棋者、winnerMemberId 及 result 均維持輸入前值。
- **預期 Red**：原身分回應 403，或拿到另一個 youMemberId。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-32 單方到期時在線對手獲勝

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止一方正好 30 秒到期後仍未裁定在線對手獲勝。
- **前置條件**：Fixture「API 一手盤」，小明最後在線 T0，小華在 T0+29s 同步。
- **輸入**：小華在 T0+30s 同步。
- **觀測通道**：小華同步快照。
- **預期輸出**：room.status=finished，小明 presence=expired，game.result=timeout，winnerMemberId=小華 id。
- **必須不變**：棋盤與已確認手數維持輸入前值。
- **預期 Red**：T0+30s 仍為 paused。
- **需求依據**：FR-010、US2-4

#### BE-33 對手尚可返回時維持等待

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止先到期時過早裁定仍離線的另一方勝負。
- **前置條件**：Fixture「API 一手盤」，小明最後在線 T0，小華在 T0+4s 同步後離線。
- **輸入**：小明在 T0+30s 以原 Bearer 同步。
- **觀測通道**：小明同步快照。
- **預期輸出**：200、status=paused、canAct=false，小明 presence=expired，小華 presence=away。
- **必須不變**：棋盤與手數維持，result=in_progress，winnerMemberId=null。
- **預期 Red**：status=finished。
- **需求依據**：FR-010、US2-4

#### BE-34 等待期間另一方返回即勝

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止尚可返回者報到後仍無法取得應有的勝利。
- **前置條件**：Fixture「API 一手盤」，小明最後在線 T0，小華在 T0+4s 同步後離線，小明於 T0+30s 同步，房間維持等待。
- **輸入**：小華在 T0+33s 以原 Bearer 同步。
- **觀測通道**：小華同步快照。
- **預期輸出**：status=finished，game.result=timeout，winnerMemberId=小華 id。
- **必須不變**：棋盤與已確認手數維持輸入前值。
- **預期 Red**：status=paused。
- **需求依據**：FR-010、US2-4

#### BE-35 第二人也到期時判作廢

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止雙方都到期時誤判勝方。
- **前置條件**：Fixture「API 一手盤」，小明最後在線 T0，小華在 T0+4s 同步後離線，小明於 T0+30s 同步，房間維持等待。
- **輸入**：小明於 T0+34s 再同步。
- **觀測通道**：小明同步快照。
- **預期輸出**：status=finished，game.result=void，winnerMemberId=null。
- **必須不變**：棋盤與已確認手數維持輸入前值。
- **預期 Red**：winnerMemberId=小明或小華 id。
- **需求依據**：FR-010、US2-4

#### BE-36 到期返回不能續期或改判

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/moves
- **意圖**：防止逾期的原身分取回行棋資格。
- **前置條件**：Fixture「API 一手盤」，小華在 T0+29s 與 T0+30s 同步，已獲逾時勝。
- **輸入**：小明於 T0+31s 同步後送 {operationId:O(204),gameId:該局 id,turnNumber:2,columnNumber:2}。
- **觀測通道**：小明同步與落子回應；小華的終局快照。
- **預期輸出**：同步 200、canAct=false、小明 presence=expired；落子 403、code=RECONNECT_EXPIRED。
- **必須不變**：已裁定的 timeout、勝方、棋盤及手數均維持。
- **預期 Red**：同步後小明 presence=online 或 canAct=true。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-37 房碼持有者不能取回舊席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止房碼被當作續局身分。
- **前置條件**：Fixture「API 一手盤」，小明暫離，小華在 T0+5s 同步。
- **輸入**：小美用原房碼與 {operationId:O(205),code:該房房碼,nickname:"小美"} 加入，再以小美 Bearer 同步該 roomId。
- **觀測通道**：小美加入、同步回應與小華同步快照。
- **預期輸出**：加入 409，code=ROOM_UNAVAILABLE；同步 403、code=ROOM_FORBIDDEN，無房間快照。
- **必須不變**：仍是原兩席與原盤。
- **預期 Red**：小美同步回應 200 且取得舊席 youMemberId。
- **需求依據**：FR-011、FR-016、US2-3

#### FE-09 原頁短暫離線後續局

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／棋盤、等待重連、原頁重整
- **意圖**：防止暫離後原頁不能從同一盤接續行棋。
- **前置條件**：Fixture「瀏覽器一手盤」，小明最後確認 T0 後隔離連線，小華保持在線。
- **輸入**：
  1. T0+5s 查看小華的對局頁並嘗試選第 2 欄。
  2. T0+29s 恢復小明連線，在原分頁重整，再等兩頁同步。
  3. 小華選第 2 欄並等待確認。
- **觀測通道**：兩頁提示、房碼、席位、棋格、手數、回合、欄控制。
- **預期輸出**：
  1. 小華看到「等待重連」，原第 1 手仍可見，第 2 欄不可落子。
  2. 小明頁恢復原房與原席，兩頁仍為第 1 手且輪小華，小華第 2 欄可用。
  3. 兩頁顯示第 2 手，小華棋在欄 2 底格，輪小明。
- **必須不變**：原第 1 手位置和棋色、兩席與房碼維持。
- **預期 Red**：重整後小明回到模式選單，原棋局無法繼續。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3

#### FE-10 確認對局離開後對手看到認輸結果

- **類型**：TDD Slice
- **介面／seam**：F2、F3／離開房間與終局
- **意圖**：防止留下的玩家看不到認輸勝利。
- **前置條件**：Fixture「瀏覽器一手盤」
- **輸入**：小明按「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁結果、棋盤與欄控制。
- **預期輸出**：顯示「小華獲勝。小明已認輸」，所有棋欄停用。
- **必須不變**：欄 1 底列原棋與已確認手數維持。
- **預期 Red**：小華仍看到可落子的棋盤。
- **需求依據**：FR-008、US2-1

#### FE-11 在線對手看到逾時裁定

- **類型**：TDD Slice
- **介面／seam**：F2、F3／等待重連與終局
- **意圖**：防止對手到期後畫面仍可行棋。
- **前置條件**：Fixture「瀏覽器一手盤」，小華最後確認 T0 後隔離連線，小明保持在線至 T0+29s。
- **輸入**：於 T0+30s 等小明頁同步並查看欄按鈕。
- **觀測通道**：小明頁結果、手數、欄控制。
- **預期輸出**：顯示「小明獲勝。對手重連已逾時」，所有欄停用。
- **必須不變**：欄 1 底列原棋與 1 手維持。
- **預期 Red**：T0+30s 後仍顯示「等待重連」。
- **需求依據**：FR-010、US2-4

### US3 在同一房間交換訊息

- **Independent Test**：由 FE-12 驗證。

#### BE-38 首則訊息連同暱稱供雙席讀取

- **類型**：TDD Slice
- **介面／seam**：B4、B3／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止合法訊息只對送出者可見。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小明送 {operationId:O(301),messageText:"你好"}；兩席各讀取訊息。
- **觀測通道**：送出收據、兩份讀取清單與同步快照。
- **預期輸出**：200；兩份清單各恰有一筆，sequenceNumber=1、nickname=小明、senderMemberId=小明 id、messageText=你好。
- **必須不變**：game.id、棋盤、手數、先手、下一手、當前行棋者、winnerMemberId 及 result 均維持輸入前值。
- **預期 Red**：小華的 messages 為空。
- **需求依據**：FR-012

#### BE-39 重送同一則訊息只入列一次

- **類型**：TDD Slice
- **介面／seam**：B4、D1、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止同一訊息重送後重複入列。
- **前置條件**：Fixture「API 單則訊息」
- **輸入**：小明並行重送兩次原 {operationId:O(301),messageText:"你好"}。
- **觀測通道**：兩份送出回應、雙席讀取訊息清單。
- **預期輸出**：兩份均 200 且各自 receipt 等於首送 receipt。
- **必須不變**：兩份清單都與首送時相同，恰有小明的「你好」且 sequenceNumber=1。
- **預期 Red**：清單有兩則以上「你好」。
- **需求依據**：FR-016

#### BE-40 拒絕純空白訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止無效訊息進入房內清單。
- **前置條件**：Fixture「API 單則訊息」
- **輸入**：小華傳入 operationId=O(302)，messageText="  "。
- **觀測通道**：送出回應與原玩家讀取清單。
- **預期輸出**：400、code=MESSAGE_BLANK。
- **必須不變**：仍只有 sequenceNumber=1、小明的「你好」。
- **預期 Red**：回應 200 且訊息清單增為兩筆。
- **需求依據**：FR-013、US3-2

#### BE-41 拒絕 101 個碼位

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止無效訊息進入房內清單。
- **前置條件**：Fixture「API 單則訊息」
- **輸入**：小華傳入 operationId=O(302)，messageText="好" 重複 101 次。
- **觀測通道**：送出回應與原玩家讀取清單。
- **預期輸出**：400、code=MESSAGE_TOO_LONG。
- **必須不變**：仍只有 sequenceNumber=1、小明的「你好」。
- **預期 Red**：回應 200 且訊息清單增為兩筆。
- **需求依據**：FR-013、US3-2

#### BE-42 接受 100 個 Unicode 碼位

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止用 UTF-16 單元數誤拒絕合法訊息。
- **前置條件**：Fixture「API 單則訊息」
- **輸入**：小華傳入 operationId=O(303)，messageText 為「🙂」重複 100 次。
- **觀測通道**：送出回應及雙席讀取清單。
- **預期輸出**：200，新增 sequenceNumber=2 的小華訊息，內容為原有 100 個碼位。
- **必須不變**：第一筆小明、序號 1、你好維持。
- **預期 Red**：400，code=MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013

#### BE-43 房外讀取回應不含房內訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止訪客取得房內清單。
- **前置條件**：Fixture「API 單則訊息」
- **輸入**：小美以自己的 Bearer 讀取該 roomId 訊息。
- **觀測通道**：小美 HTTP 回應及小明讀取清單。
- **預期輸出**：403、code=ROOM_FORBIDDEN，小美整份回應無 messages 欄且無「你好」。
- **必須不變**：小明仍只讀到序號 1 的「你好」。
- **預期 Red**：小美 200 且 messages 含「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-44 房外傳送不能插入訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止訪客改寫房內清單。
- **前置條件**：Fixture「API 單則訊息」
- **輸入**：小美傳 {operationId:O(304),messageText:"窗外"}。
- **觀測通道**：小美送出回應及雙席讀取清單。
- **預期輸出**：403、code=ROOM_FORBIDDEN。
- **必須不變**：雙席仍只有原小明的序號 1 與「你好」。
- **預期 Red**：小明清單出現「窗外」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-45 已確認訊息與終局跨重啟原樣讀回

- **類型**：TDD Slice
- **介面／seam**：B2、B3、B4、D4／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止重啟後讀不到終局房的已確認紀錄。
- **前置條件**：Fixture「API 單則訊息」，小華送 {operationId:O(305),messageText:"輪到我"}，再以欄序規則送出 1、2、1、2、1、2、1 的第 2 至 7 手。
- **輸入**：在 T0+1s 以同一資料庫重啟服務，小明和小華分別依原 Bearer 同步及讀取訊息。
- **觀測通道**：重啟前後兩位玩家的同步及讀取 HTTP 回應。
- **預期輸出**：各回應 200；兩席都讀回 sequenceNumber 1 小明「你好」、2 小華「輪到我」，棋局 7 手、小明勝、result=connect_four。
- **必須不變**：房間 id、房碼、原席 id、棋盤、手數、終局結果與有序訊息清單維持。
- **預期 Red**：重啟後清單空白或序號 2 排在序號 1 前面。
- **需求依據**：FR-015

#### FE-12 同房交換兩則訊息並重整驗證隔離

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、F4／聊天室、棋盤、原頁重整
- **意圖**：防止訊息在雙頁交換或原頁重整時遺失、混序及顯示給訪客。
- **前置條件**：Fixture「瀏覽器一手盤」，小美另開房外頁。
- **輸入**：
  1. 小明輸入「你好」並傳送。
  2. 小華輸入「輪到我」並傳送。
  3. 小美從第三頁選「線上雙人」，輸入小美與原房房碼，按「加入房間」，查看是否能看到該房聊天。
  4. 小明在 T0+1s 原頁重整並等到恢復原席。
- **觀測通道**：三頁聊天可見列、小明與小華的房碼、座位、棋盤、手數和回合。
- **預期輸出**：
  1. 兩個房內頁各看到第一列小明「你好」。
  2. 房內兩頁的訊息恰好依序是小明「你好」、小華「輪到我」。
  3. 小美留在房外，該房訊息可見列數為 0。
  4. 小明恢復原房、原座位，雙頁兩則訊息順序及內容相同，棋盤及手數延續。
- **必須不變**：欄 1 底列首棋、1 手、輪小華從步驟 1 前至步驟 4 後均相同。
- **預期 Red**：重整後小明的訊息清單空白，或小美頁出現「你好」。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1

#### FE-13 聊天室原樣顯示標記符號

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與兩頁訊息清單
- **意圖**：防止合法字串被當成畫面格式解析。
- **前置條件**：Fixture「瀏覽器一手盤」
- **輸入**：小明輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華可見文字與該則訊息的呈現節點。
- **預期輸出**：小華看到暱稱小明及完整文字 `<b>將軍</b>`，該則文字內沒有由訊息產生的 b 元素。
- **必須不變**：盤面及回合維持。
- **預期 Red**：小華只看到加粗的「將軍」，標記字元消失。
- **需求依據**：FR-014、US3-3

#### FE-14 空白聊天顯示提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天欄位與驗證提示
- **意圖**：防止無效輸入沒有對應的可見提示。
- **前置條件**：Fixture「瀏覽器一手盤」
- **輸入**：小華在聊天欄填入兩個空格並傳送。
- **觀測通道**：小華頁欄位、提示、原訊息清單。
- **預期輸出**：顯示「請輸入訊息」。
- **必須不變**：草稿內容與原訊息清單維持。
- **預期 Red**：沒有對應提示且聊天清單新增一列。
- **需求依據**：FR-013、US3-2

#### FE-15 超長聊天顯示提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天欄位與驗證提示
- **意圖**：防止無效輸入沒有對應的可見提示。
- **前置條件**：Fixture「瀏覽器一手盤」
- **輸入**：小華在聊天欄填入101 個「好」並傳送。
- **觀測通道**：小華頁欄位、提示、原訊息清單。
- **預期輸出**：顯示「訊息最多 100 字」。
- **必須不變**：草稿內容與原訊息清單維持。
- **預期 Red**：沒有對應提示且聊天清單新增一列。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機前景雙頁落子確認後 2 秒內同步棋步與回合 | Acceptance Journey | FE-01 | 七手逐次以確認成功為起點，有數值門檻，可在單次流程斷言 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-03、BE-04、BE-05、BE-24、FE-06、FE-07 |
| FR-003 | US1 | BE-06、BE-07、BE-08、BE-26、FE-01 |
| FR-004 | US1 | BE-09、BE-22、FE-01、FE-02 |
| FR-005 | US1 | BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-21、FE-01 |
| FR-006 | US1 | BE-15、BE-16、BE-17、BE-18、BE-19、BE-20、FE-01、BE-27、FE-08 |
| FR-007 | US1 | BE-23、BE-24 |
| FR-008 | US2 | BE-28、FE-10 |
| FR-009 | US2 | BE-30、FE-09 |
| FR-010 | US2 | DB-03、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、FE-09、FE-11 |
| FR-011 | US2 | BE-31、BE-37、FE-09 |
| FR-012 | US3 | BE-38、BE-42、FE-12 |
| FR-013 | US3 | BE-40、BE-41、BE-42、BE-43、BE-44、FE-12、FE-14、FE-15 |
| FR-014 | US3 | FE-13 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-31、BE-45、FE-12 |
| FR-016 | US1、US2、US3 | BE-05、BE-08、BE-14、BE-25、BE-29、BE-36、BE-37、BE-39、BE-44、BE-27 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-14 |
| SC-004 | US3 | FE-12 |
| SC-005 | US3 | BE-43、FE-12 |
| US1-1 | US1 | BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-04、FE-06、FE-07 |
| US1-3 | US1 | BE-07、BE-08、FE-01 |
| US1-4 | US1 | BE-22、FE-01、FE-02 |
| US1-5 | US1 | BE-10、BE-11、BE-12、BE-13、BE-21 |
| US1-6 | US1 | BE-15、BE-16、BE-17、BE-18、BE-19、BE-20、FE-01、FE-08 |
| US1-7 | US1 | BE-23、BE-24 |
| US1-8 | US1 | FE-03、FE-04、FE-05 |
| US2-1 | US2 | BE-28、FE-10 |
| US2-2 | US2 | BE-30、FE-09 |
| US2-3 | US2 | BE-31、BE-37、FE-09 |
| US2-4 | US2 | BE-32、BE-33、BE-34、BE-35、BE-36、FE-11 |
| US3-1 | US3 | FE-12 |
| US3-2 | US3 | BE-40、BE-41、BE-43、BE-44、FE-14、FE-15 |
| US3-3 | US3 | FE-13 |

- FR-001～FR-007、FR-008～FR-013、FR-015 同時利用 HTTP／Store 與瀏覽器觀測各自能確定的行為。FR-014 的 DOM 文字語意在瀏覽器判定。FR-016、SC-003 在後端精確對齊兩個請求並比對收據及提交後快照，瀏覽器流程不作為競態裁決證據。
- FR-017、FR-018、NFR-001、SC-001、SC-002 的驗收依據是實際模式入口、外觀或雙頁呈現，HTTP 不量測這些結果。

- 跨故事情境 1 由同庫重啟後的原席／棋局 HTTP 斷言及雙頁聊天續接共同驗證。跨故事情境 2 由並行加入、準備重送、並行落子、離開重送、訊息重送、逾期及房外權限案例共同驗證。

## 風險與未涵蓋

- 參考宣告可確定 D1～D3 公開入口。D4 公開資料存取方法尚未宣告，跨重啟的聊天斷言經 B4，無法單獨定位資料存取層。
- HTTP 合約對暫停中的回合欄位允許保留原值，暫停以房間狀態及拒絕行棋判定。前端欄位定位採公開畫面，待畫面實作後核對鍵盤操作與可存取名稱。
- 同機及人機既有完整行為未附可執行基準，畫面案例覆蓋模式進入、基本行棋與返回。
- NFR-001 限隔離本機測試；照規格使用雙前景頁與無額外延遲。遠端網路、不同瀏覽器與大量同時房間沒有量測門檻。
- 排程啟用及週期未經執行驗證，DB-03 直接測公開評估入口，與 HTTP 報到路徑互補。實際排程接線待整合環境驗證。
