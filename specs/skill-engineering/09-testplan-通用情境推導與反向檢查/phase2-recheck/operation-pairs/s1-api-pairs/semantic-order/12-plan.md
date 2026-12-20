# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md` 及研究引用的參考宣告和讀取實作。
- **不納入**：
  - 四子棋技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單，依 spec.md Out of Scope 排除。
  - FR、NFR、SC 全數規劃案例。能力限制見「風險與未涵蓋」。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 供後續故事建立原身分及合法棋局。 |
| 2 | US2 離線後在期限內續局 | US1 | 沿用可復原原盤、雙頁與身分。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 沿用房內權限、原頁重整和到期時序。 |

- 依開房與開局、原席位續局、訊息復原的可用性排序。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3 O1、O5 | US1 | 瀏覽器與前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3 O2、§4 | US1 | 瀏覽器與前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3、§4 | US2 | 瀏覽器與前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4、§4～§5 | US3 | 瀏覽器與前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1 | 後端整合 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1、US2 | 後端整合 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom 及 info.description | US1、US2、US3 | 後端整合 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages、Message | US3 | 後端整合 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端整合 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2、US3 | 後端整合 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2、US3 | 後端整合 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端整合 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端整合 | B1～B4、D1～D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL；直接 Store 與 HTTP | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器與前端 | F1～F4 | Playwright Chromium 雙頁／三頁；Node 狀態與合成快照 | `npm --prefix connect-four/frontend run test:e2e`、`npm --prefix connect-four/frontend test` |

- D4 的資料保存與排序從 B4 查回。參考 Store 沒有聊天公開資料存取方法，規劃以最新合約的 GET 觀察。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端整合

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`members` | D1、D3 | 會員或最後在線沒有持久化 | Bearer 解析、HTTP 狀態 |
| `OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame` | D2 | 棋步、結果讀回錯誤 | 行棋授權、畫面 |
| `OnlineRoomStore.play`、`leave`、`sync`、`assessRooms` | D1、D2、D3 | 只有目標寫入者時，保存及先後錯誤 | HTTP 接線及原憑證的雜湊轉換 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、準備、房滿、重送與授權 | 顯示文字 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 回合、拒絕、結果及收據 | 前端舊盤防護 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 恢復、期限、認輸、房碼失效及回應 | 同步前的 DB 原狀，須用獨立唯讀方法 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 聊天授權、保存與排序 | 瀏覽器是否以純文字顯示 |

### 瀏覽器與前端

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 模式選單、等候座位、準備 | F1 | 模式退化、同房身份和準備顯示 | 競爭入房的交易細節 |
| 盤面、回合、結果和晚到同步回應 | F2 | 雙頁同步、輪流與畫面回退 | 個別資料層寫入來源 |
| 暫離、原頁重整、離開 | F3 | 鎖盤、恢復與裁定在頁面可見 | 定時處理與個別命令的歸因 |
| 房內發訊與訊息清單 | F4 | 暱稱、純文字、順序及房外隔離 | 寫入交易的提交順序 |

### 到期裁定的觀測與選擇

- 到期後，目標請求可能肩負兩項效果。合法落子或發訊要依自身資格與棋局狀態判定。獨立的到期結果必須在回應前保存，即使受影響操作遭拒。離開在一方到期前後的結果，由合約總則、leaveRoom 及 FR-008、FR-010 決定。拒絕不可推論成結果不變。
- 首次讀取用研究 §3 已確認為 SELECT 的 `savedGame`、`members`、`moves`。同步會續期及裁定，定時評估也能寫結果；原位重整、對手同步、落子、離開、發訊、排程均可能在首次有效觀測前造成寫入。GET 訊息依合約唯讀，只能佐證訊息，不能辨識持久勝方。禁止以同步替代首次讀取。
- 同步：HTTP 同步和服務 `sync(authorization,roomId)` 同樣代表原席位返回，但參考未證明服務可在無背景排程的接線中建立。直接 `Store.sync(roomId,tokenHash,Clock)` 可保留原席位雜湊與確定時序，分開驗已過期的返回者及仍可返回的對手。單獨 `assessRooms` 無返回者，不能取代。領域 `checkIn/evaluate/snapshot` 及 Store 的純讀方法不證明持久交易。
- 落子：兩個身分組的輸入都令原操作者處在合法回合，分別驗已到期的本人及仍在線的對手。HTTP 與服務 `play(authorization,…)` 仍受既有背景排程影響。Store `play(tokenHash,…,now)` 是帶原身份且可隔離的持久命令。Store `addMove` 與領域 `play` 缺完整的原身份裁定／交易，不能取代。首次唯讀須看拒絕後的持久結果，防止一樣拒絕但忘記提交。
- 離開：在線對手於到期後離開與逾時者離開是不同角色資格，均保留原憑證的 HTTP 案例，另用 Store `leave(tokenHash,…,Clock)` 隔離持久效果。服務 `leave(authorization,…)` 尚無排除排程的接線證據，領域 `resign/finish` 不具公開授權與資料提交。先確認勝著或先確認離開的競合依指定等待回應建立順序，不用同時起跑猜誰先。
- 發訊：前端發訊及 B4 POST 是同一送出路徑。沒有可確認的 Store 或 Service 發訊公開入口。GET、`sync`、`assessRooms` 或領域操作都不能以相同角色保存訊息。保留 B4 真 HTTP、原角色、訊息不變與首次唯讀裁定，歸因能力列入風險。
- 定時評估：參考排程將工作交給服務 assessRooms，已知 Store 提供同效果的 `assessRooms(Clock)`，可在不啟動 HTTP 時檢查一方在線和雙方到期的兩個持久結果。Store 案例不主張排程接線已驗證；真 HTTP 與雙頁案例保留實際授權、傳輸及顯示。

## 測試資料與環境

### 環境

- **資料庫**：依 research §3～4，以 Testcontainers 啟動 MySQL 8.4，每個案例使用全新空的隔離資料庫並完成遷移。重啟案例在同一個案例內保留資料庫，再重新啟動服務。
- **直接資料交易**：依 research §3 的公開 Store(Connections) 及測試環境 JDBC 連線入口，僅建立 Store，沒有 HTTP 服務、排程或瀏覽器。觀測使用獨立連線，等命令完成即第一次唯讀。這是可規劃的隔離路徑，應用目前未提供可執行接線。
- **HTTP**：使用真 Spring Boot 及原 Bearer 身分。定時評估可每秒執行，測試先停其他玩家的流量；尚未證明能停用排程或確認誰先寫入。
- **雙頁**：Playwright Chromium，每位玩家新建獨立 BrowserContext；本機驗收埠 8194、5194。隔離案例只隔離指定頁面的房間請求，以回應和畫面事件同步；不得以固定等待認定生效順序。
- **時間**：T0 = 2026-12-13T00:00:00Z。以注入業務時鐘安排各門檻；沒有寫明推進時間的功能案例保持 T0。延遲測量用同一單調時間基準。研究未證明各正式元件已使用注入時鐘。
- **先手**：除測試兩種先手或特定角色另指定外，固定小明先手。環境參考提供可控來源，正式接線待驗證。
- **測試身分**：小明、小華、小美、小傑各用不同預先產生、可辨識的高熵測試憑證。房碼、會員、房間、棋局 UUID 一律取建立回應。直接 Store 測試用自備 UUID 與相應憑證雜湊。OPn 為 UUID `00000000-0000-4000-8000-NNNNNNNNNNNN`，尾段是 n 的十二位十進制數，請求摘要按原操作輸入依合約產生。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層等候房 | 小明，房碼 K7M4PX | 依 DB-01 的公開建房參數建立。 | US1 DB-01 之後 |
| HTTP 單席等候房 | 小明持房主憑證與系統回傳房碼 | 由小明用 OP1、暱稱「小明」送 `POST /api/online/rooms`，記下回傳識別。 | US1 BE-01 之後 |
| HTTP 雙席等候房 | 小明、小華各一席 | 在「HTTP 單席等候房」讓小華用 OP2、暱稱「小華」及該房碼送 `POST /api/online/rooms/join`。 | US1 BE-02 之後 |
| HTTP 雙席開局 | 小明先手、空盤 | 「HTTP 雙席等候房」的小明、小華分別用 OP5、OP6 送 `POST /api/online/rooms/{roomId}/ready`。 | US1 BE-07 之後 |
| HTTP 已落一手 | 第 3 欄底列有小明棋，輪小華 | 「HTTP 雙席開局」中的小明用 OP9、原棋局 UUID、手數 1、第 3 欄送 `POST /api/online/rooms/{roomId}/moves`。 | US1 BE-10 之後 |
| HTTP 棋步重播 | 空盤、可重放具名欄序 | 依「HTTP 雙席開局」；依案例給的欄序用 `POST /api/online/rooms/{roomId}/moves` 交替提交，操作識別依第 n 手取 OP(8+n)，最後目標操作依案例指定。 | US1 BE-10 之後 |
| HTTP 七手直連四 | 既有終局，小明勝 | 以「HTTP 棋步重播」送 1,2,1,2,1,2,1。 | US1 BE-15 之後 |
| 瀏覽器空棋局 | 小明和小華在雙頁同房開局 | 小明由「線上雙人」輸入暱稱建房；小華輸入暱稱與房碼加入；兩人按「準備」。 | US1 FE-01 之後 |
| 資料層時序棋局 | 命令層個別控制最後在線；原盤 1 手 | 以「資料層等候房」呼叫 addMember 加入黃席小華，傳 T0、小華測試會員 UUID、原暱稱與憑證雜湊。以 createGame 建空盤、addMove 寫第 1 手第 3 欄，先手依角色所需設定。將欲較晚在線的小華只在指定的 T0+2 或 T0+28 秒以原 tokenHash 呼叫 sync，再唯讀確認兩席時間及尚無終局。 | US2 DB-03 之後；DB-03 以環境與 DB-01、DB-02 的已知入口安排首組 |
| HTTP 到期競合 | 小明最後在線 T0，小華 T0+28 秒；原盤 1 手 | 「HTTP 已落一手」或以相同開局流程固定小華為先手並在第 3 欄下第 1 手。在 T0+28 秒僅小華發 `POST /api/online/rooms/{roomId}/sync`；T0+30 秒前保持兩席無流量。 | US2 BE-19 之後 |
| HTTP 有一則訊息 | 第 1 手與序號 1 的小明「你好」 | 「HTTP 已落一手」由小明以 OP21 與 `messageText=你好` 送 `POST /api/online/rooms/{roomId}/messages`。 | US3 聊天按房內序號案例之後 |

**驗算**：欄從左起算，列從底算。標準直連四欄序 1,2,1,2,1,2,1，小明第 7 手贏。橫向 1,1,2,2,3,3,4，小明第 7 手贏。右上斜向 5,1,5,4,1,1,5,2,3,3,1,4,6,4,3,5，小華第 16 手贏。右下斜向 7,6,5,4,6,1,7,3,4,5,2,7,6,6,6,1,5,5,5,7,1,3,2,2,5,2,1,3,3,4,4，小明第 31 手贏。和局欄序 5,6,4,4,7,5,5,7,2,5,6,4,5,4,6,1,4,5,1,6,4,1,7,1,2,1,7,6,1,7,6,3,7,2,3,2,3,2,3,3,2,3，小華第 42 手下第 3 欄後滿盤；各手均無連線。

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

- 等於與不變，比對相同欄位的值；棋盤逐列逐欄，棋步與訊息按手數或序號逐項比對。
- 恰好與只有，指定數量及內容；有順序時依列出的順序比對。無房間或訊息資料，整份回應沒有任一被保護的值。
- 即時表示目標操作結束後的首個唯讀觀測；何時生效以測試時鐘表示。拒絕以合約的 HTTP 狀態和 code 判定。
- 可操作表示欄按鈕可使用且對手的控制停用；原席位以原會員 UUID 比對。可見與顯示以雙頁的棋盤、文字或計算樣式確認。

### US1 與朋友從建房玩到終局

#### DB-01 建立房間後持久讀回房主席位

- **類型**：TDD Slice
- **介面／seam**：D1／`createRoom`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止建立房間未保存房主席位。
- **前置條件**：環境「資料庫」「時間」「測試身分」。
- **輸入**：以小明為房主，呼叫 `OnlineRoomStore.createRoom`，傳入測試指定的房間及會員 UUID、房碼 `K7M4PX`、暱稱「小明」、小明憑證雜湊與 T0。
- **觀測通道**：`OnlineRoomStore.members(roomId)`，另開連線。
- **預期輸出**：恰好一名成員，會員 UUID 與暱稱等於輸入，未準備。
- **必須不變**：無，輸入前沒有相應結果。
- **預期 Red**：讀回零席。
- **需求依據**：FR-001、FR-015

#### DB-02 保存已確認棋步供重建

- **類型**：TDD Slice
- **介面／seam**：D2／`createGame`、`addMove`、`OnlineRoomStore.moves(gameId)`
- **意圖**：防止已確認棋步重新讀取時消失。
- **前置條件**：Fixture「資料層等候房」；以該房及小明會員 UUID、測試指定棋局 UUID、T0 呼叫 `OnlineRoomStore.createGame`。
- **輸入**：呼叫 `OnlineRoomStore.addMove(gameId, 1, 3)`。
- **觀測通道**：`OnlineRoomStore.moves(gameId)`，另開連線。
- **預期輸出**：棋步清單恰好一項，棋局識別如輸入，第 1 手第 3 欄。
- **必須不變**：棋局 UUID 等於建立時的值。
- **預期 Red**：讀回空棋步清單。
- **需求依據**：FR-005、FR-015

#### BE-01 取得新房碼與房主席位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建立房間未取得可分享房碼。
- **前置條件**：環境「HTTP」「測試身分」。
- **輸入**：小明送出 `{"operationId": OP1, "nickname": "小明"}`。
- **觀測通道**：建立回應。
- **預期輸出**：201，`room.code` 為非空，`room.status=waiting`；`room.members` 恰好有暱稱「小明」的一席，`youMemberId` 等於該席 id。
- **必須不變**：無，輸入前沒有相應結果。
- **預期 Red**：收到 201 但房碼為空。
- **需求依據**：FR-001、US1-1

#### BE-02 房碼加入分給不同空席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加入者取代房主席位。
- **前置條件**：Fixture「HTTP 單席等候房」。
- **輸入**：小華送 `{"operationId":OP2,"code":房碼,"nickname":"小華"}`。
- **觀測通道**：加入回應；`OnlineRoomStore.members(roomId)`。
- **預期輸出**：201，同一房間 UUID。席位恰有小明、小華且會員 UUID 及座位彼此不同。
- **必須不變**：小明的會員 UUID、暱稱及座位。
- **預期 Red**：新會員佔用小明原座位。
- **需求依據**：FR-001、FR-011、US1-1

#### BE-03 不存在或關閉房碼不可入房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止已失效的邀請碼分配席位。
- **前置條件**：環境「HTTP」的空資料庫。
- **輸入**：小美用 OP3 及暱稱「小美」送 `{"operationId":OP3,"code":"MISSING","nickname":"小美"}`。已關閉房碼的資料組見清空等候房案例。
- **觀測通道**：加入回應。
- **預期輸出**：404，`code=ROOM_NOT_FOUND` 且無房間資料。
- **必須不變**：無，輸入前沒有相應結果。
- **預期 Red**：收到 201 及房間快照。
- **需求依據**：FR-002、US1-2

#### BE-04 最後一席只能給一名加入者

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止同一空席被兩人同時取得。
- **前置條件**：Fixture「HTTP 單席等候房」。
- **輸入**：小華用 OP2、小美用 OP3，對同一房碼分別提交自己的暱稱與憑證，重疊發送；再由小傑用 OP4 加同房。
- **觀測通道**：三份加入回應；`OnlineRoomStore.members(roomId)`。
- **預期輸出**：頭兩份回應恰好一份 201，其餘兩次均為 409、`ROOM_FULL`；公開讀回恰有房主及該成功者。
- **必須不變**：房主原身分與座位。
- **預期 Red**：兩個競爭者均收到 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-05 重送加入沿用原收據

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止重送加入建立第二席位紀錄。
- **前置條件**：Fixture「HTTP 雙席等候房」。
- **輸入**：小華使用原憑證及原 OP2，重送原房碼與暱稱「小華」。
- **觀測通道**：首次與重送的回應；`OnlineRoomStore.members(roomId)`。
- **預期輸出**：兩份均為 201，同一 `receipt`（含原會員及房間識別）。
- **必須不變**：兩個會員 UUID、座位及暱稱不變，席數仍為 2。
- **預期 Red**：重送回另一會員 UUID。
- **需求依據**：FR-016

#### BE-06 同一操作識別不可改用另項操作

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止同一操作識別接受不同輸入。
- **前置條件**：Fixture「HTTP 單席等候房」。
- **輸入**：小明重用 OP1，暱稱改為「小傑」。
- **觀測通道**：建立回應；`OnlineRoomStore.members(roomId)`。
- **預期輸出**：409，`code=OPERATION_CONFLICT`。
- **必須不變**：原房成員與暱稱仍為小明。
- **預期 Red**：回 201 配給新房碼。
- **需求依據**：FR-016

#### BE-07 雙方準備只建立一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止重複準備改掉已啟動的棋局。
- **前置條件**：Fixture「HTTP 雙席等候房」。
- **輸入**：小明用 OP5 準備，接著小華同時兩次用 OP6 準備，最後小華用新 OP7 再準備。
- **觀測通道**：各回應與 `OnlineRoomStore.savedGame(roomId)`，首要讀取在小明確認後及小華提交完成後。
- **預期輸出**：小明確認後仍為 waiting，只有他 ready 且未保存棋局。小華兩個 OP6 均 200 且收據相同，只保存同一棋局，空盤、手數 0。對首手控制分別指定小明、小華，各資料組兩席讀到同一指定先手。
- **必須不變**：OP6 首次建立的棋局 UUID 不受後續準備改動。
- **預期 Red**：重送後已存在棋局的 UUID 或先手被換掉。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-08 等候房離開後清除先前準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止補位沿用離開前的準備狀態。
- **前置條件**：Fixture「HTTP 雙席等候房」；小明、小華各用獨立資料組，僅由其中一人以 OP5 準備。
- **輸入**：小華用 OP8 離開，唯讀觀測後小美用 OP3 與原房碼補位。
- **觀測通道**：離開及加入回應；`OnlineRoomStore.members(roomId)`。
- **預期輸出**：離開回 200；剩餘小明為未準備且小華不再占位；小美能加入同一房間並坐空席，仍為 waiting。
- **必須不變**：小明的 UUID 與座位。
- **預期 Red**：離開後仍讀到小明 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-09 最後一人離開後舊房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止空房仍可用原房碼加入。
- **前置條件**：Fixture「HTTP 單席等候房」。
- **輸入**：小明用 OP8 離開，同一請求重送一次；小美用 OP3、暱稱「小美」及原房碼加入。
- **觀測通道**：離開和加入的回應；`OnlineRoomStore.members(roomId)`。
- **預期輸出**：離開兩份均為 200、收據相同且重送不含快照；公開成員清單為空；新加入回 404 ROOM_NOT_FOUND。
- **必須不變**：無，輸入前沒有相應結果。
- **預期 Red**：舊房碼加入回 201。
- **需求依據**：FR-002、FR-007、FR-016、US1-2、US1-7

#### BE-10 同一落子重疊送出只生效一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.moves(gameId)`
- **意圖**：防止同一操作在重試時增加兩顆棋。
- **前置條件**：Fixture「HTTP 雙席開局」。
- **輸入**：小明用相同 body `{"operationId":OP9,"gameId":棋局UUID,"turnNumber":1,"columnNumber":3}` 重疊送出兩次。
- **觀測通道**：兩份回應；`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：兩份均為 200，收據的第 1 手為第 3 欄第 1 列；持久清單恰有這一手，回應手數 1 且當前玩家為小華。
- **必須不變**：棋局 UUID、先手與原兩席身分。
- **預期 Red**：兩份成功後持久清單增加成兩顆棋。
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-11 錯誤玩家不可落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止非當前玩家改變棋盤。
- **前置條件**：Fixture「HTTP 雙席開局」。
- **輸入**：小華用 OP9、棋局 UUID、`turnNumber=1,columnNumber=3`。
- **觀測通道**：拒絕回應與 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：棋步仍空、手數仍 0，持久結果仍 in_progress。
- **預期 Red**：小華落子收到 200 且第 1 手出現。
- **需求依據**：FR-005、US1-5

#### BE-12 過期手數不可落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止手數不相符的請求改變棋盤。
- **前置條件**：Fixture「HTTP 已落一手」。
- **輸入**：輪到的小華用 OP10、棋局 UUID、`turnNumber=1,columnNumber=4`。
- **觀測通道**：拒絕回應與 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：原一手與進行中結果。
- **預期 Red**：錯誤手數請求新增第 2 手。
- **需求依據**：FR-005、US1-5

#### BE-13 越界欄不可落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止落子寫進棋盤之外。
- **前置條件**：Fixture「HTTP 雙席開局」。
- **輸入**：小明以新操作識別分別送正確棋局及第 1 手，`columnNumber=0` 和 `8`。
- **觀測通道**：每次回應與 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：每次均拒絕，400 INVALID_COLUMN。
- **必須不變**：原空盤、原手數 0 和 in_progress。
- **預期 Red**：其中一次新增非法欄的棋步。
- **需求依據**：FR-005、US1-5

#### BE-14 滿欄不可落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止第七顆棋落入滿欄。
- **前置條件**：Fixture「HTTP 棋步重播」；用欄序 3,3,3,3,3,3。
- **輸入**：小明用 OP15、棋局 UUID、`turnNumber=7,columnNumber=3`。
- **觀測通道**：拒絕回應與 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：原 6 手與 in_progress。
- **預期 Red**：持久紀錄包含第 7 手第 3 欄。
- **需求依據**：FR-005、US1-5

#### BE-15 各方向連四判給實際連線者

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止合法連四未被裁定。
- **前置條件**：Fixture「HTTP 棋步重播」；每組只重播「驗算」所列欄序的末手之前。
- **輸入**：當前玩家以新操作識別，送出「驗算」中的末手欄與手數。
- **觀測通道**：落子回應與 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：四組均於末手回 200，房間 finished、`game.result=connect_four`、`winnerMemberId` 為該組末手的玩家；下一手欄位為 null，另連線讀到同一終局。
- **必須不變**：先前所有已確認棋步與先手。
- **預期 Red**：任一組末手後結果仍 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-16 滿盤無連四才是和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止無連四的滿盤沒有裁定和局。
- **前置條件**：Fixture「HTTP 棋步重播」；重播和局欄序 1 至 41 手。
- **輸入**：小華用 OP50、棋局 UUID、`turnNumber=42`，欄取「驗算」和局末欄。
- **觀測通道**：落子回應與 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：200，42 手且 `game.result=draw`、勝方為 null、下一手為 null；持久結果相同。
- **必須不變**：前 41 手。
- **預期 Red**：滿盤後仍 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 終局禁止再落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止終局被之後的落子覆寫。
- **前置條件**：Fixture「HTTP 七手直連四」。
- **輸入**：小華送 OP16、原棋局 UUID、`turnNumber=8,columnNumber=2`。
- **觀測通道**：拒絕回應與 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：原七手、connect_four 和勝方小明。
- **預期 Red**：變成 8 手。
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### FE-01 兩頁建房至七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／模式、準備與棋盤
- **意圖**：防止兩頁共用的對局無法完成七手直連四。
- **前置條件**：環境「雙頁」「先手」。
- **輸入**：
  1. 小明在「線上雙人」輸入暱稱「小明」並按「建立房間」。
  2. 小華在另一頁輸入「小華」與小明畫面的房碼，按「加入房間」。
  3. 兩人先後按「準備」。
  4. 小明點第 1 欄一次。
  5. 照雙方回合依序交替落第 2、1、2、1、2、1 欄。
- **觀測通道**：兩個獨立頁面的座位、棋盤、行棋狀態與結果。
- **預期輸出**：
  1. 小明可看到房碼與「等待朋友加入」。
  2. 兩頁有相同房碼、兩個不同座位及相同暱稱。
  3. 兩頁各只有一個空盤，只有小明可操作。
  4. 兩頁同為 1 手，底列第 1 欄為小明的棋，只有小華可操作。
  5. 兩頁都保留 7 顆棋，小明在第 1 欄直連四且同顯示「小明獲勝」，所有落子欄皆停用。
- **必須不變**：確認後的棋步在後續同步保留原先位置。
- **預期 Red**：兩頁手數或勝方不一致。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到的舊盤不可回退

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤與同房同步回應
- **意圖**：防止較舊的快照蓋掉最新盤面。
- **前置條件**：Fixture「瀏覽器空棋局」。
- **輸入**：把同房第 1 手的同步回應保留到第 2 手快照已呈現才交給小明視窗；小明落第 1 欄，小華落第 2 欄。
- **觀測通道**：收到舊包前後的手數、盤面及可用欄。
- **預期輸出**：仍顯示 2 手及雙方底列各一棋，輪回小明。
- **必須不變**：第 2 手快照呈現後的 2 手盤面與行棋者。
- **預期 Red**：手數回退到 1。
- **需求依據**：FR-004、US1-4

#### FE-03 保留同機雙人入口

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上功能移除同機雙人玩法。
- **前置條件**：環境「雙頁」的新頁。
- **輸入**：點「同機雙人」，依序點第 1、2 欄，再返回模式選單。
- **觀測通道**：棋盤的紅黃入棋及模式選單。
- **預期輸出**：紅黃依序落入第 1、2 欄底列，返回後仍顯示三個模式。
- **必須不變**：無，輸入前沒有相應結果。
- **預期 Red**：只能看到線上雙人入口。
- **需求依據**：FR-017、US1-8

#### FE-04 保留人機雙人交替

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止人機模式不回應玩家落子。
- **前置條件**：環境「雙頁」的新頁。
- **輸入**：點「人機對戰」，玩家點第 4 欄一次。
- **觀測通道**：棋盤與電腦席位。
- **預期輸出**：玩家落一手後電腦再落一手，各一顆且均由底列起。
- **必須不變**：無，輸入前沒有相應結果。
- **預期 Red**：玩家已落子而電腦未走棋。
- **需求依據**：FR-017、US1-8

#### FE-05 套用線上棋盤視覺規格

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤失去指定的棋色與樣式。
- **前置條件**：Fixture「瀏覽器空棋局」。
- **輸入**：兩人分別點第 1、2 欄。
- **觀測通道**：畫面計算樣式與可操作欄。
- **預期輸出**：深藍背景 #0B1630；盤面 #15294B；兩棋為 #F76472、#FFD15C，介面使用 UI §2 的系統 sans-serif 字體串；可用欄有可聚焦按鈕。
- **必須不變**：無，輸入前沒有相應結果。
- **預期 Red**：畫面以同色顯示兩席棋子。
- **需求依據**：FR-018、US1-8

#### NV-01 本機對手兩秒內同步

- **類型**：NFR 驗證
- **介面／seam**：F2、B3／行棋與對手畫面
- **意圖**：防止確認後對手畫面超過 2 秒才更新。
- **前置條件**：Fixture「瀏覽器空棋局」；兩頁前景且連線，額外延遲為零。
- **量測步驟**：建 3 間獨立的新房，各依序交替點欄 1,2,1,2,1,2，記錄 18 手從發送方成功確認到對手同時呈現該手與回合的時間。
- **觀測通道**：同一量測時基上的發送方成功回應與對手 DOM 的手數、棋位及回合。
- **通過門檻**：18 手每手都 ≤ 2 秒。
- **執行時機**：US1 全部 TDD Slice 與 Acceptance Journey 通過之後。
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局

#### DB-03 定時評估單獨保存逾時勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止定時評估漏存單方逾時結果。
- **前置條件**：環境「直接資料交易」「時間」；Fixture「資料層時序棋局」；小明 T0、小華 T0+28 秒最後在線。
- **輸入**：時鐘設為 T0+30 秒；只呼叫一次 `assessRooms`。
- **觀測通道**：呼叫返回後第一次 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`；期間無 HTTP 或其他寫入。
- **預期輸出**：持久結果 timeout，勝方小華。
- **必須不變**：原第 1 手，以及兩席最後在線時間 T0 與 T0+28 秒。
- **預期 Red**：首次讀取仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-04 定時評估單獨保存雙方作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止兩個重連期限都到時仍不作廢。
- **前置條件**：環境「直接資料交易」「時間」；Fixture「資料層時序棋局」；雙方最後在線等於 T0。
- **輸入**：時鐘到 T0+30 秒，僅呼叫一次 `assessRooms`。
- **觀測通道**：呼叫返回後首次 `OnlineRoomStore.savedGame(roomId)`，無其他寫入。
- **預期輸出**：持久結果 void，無勝方。
- **必須不變**：既有第 1 手。
- **預期 Red**：讀到 timeout 並有勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 到期者同步不可續期且須保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止過期原玩家的同步漏存應有裁定。
- **前置條件**：環境「直接資料交易」「時間」；Fixture「資料層時序棋局」；各獨立資料組的小華最後在線為 T0+28 秒、T0+2 秒、T0；小明皆 T0。
- **輸入**：設時鐘 T0+30 秒；僅用原小明的 tokenHash 呼叫 `sync(roomId, tokenHash, Clock)` 一次。
- **觀測通道**：直接回傳及立刻第一次 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；沒有 HTTP、定時評估或他人同步。
- **預期輸出**：小華 T0+28 秒時持久結果 timeout 且勝方小華；T0+2 秒時回傳 paused，持久結果 in_progress 且無勝方；T0 時持久結果 void 且無勝方。
- **必須不變**：原第 1 手；小明最後在線仍為 T0；未來訪的小華最後在線不變。
- **預期 Red**：回傳 timeout 但首次唯讀結果仍 in_progress，或小明最後在線變成 T0+30 秒。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-06 有期限的對手返回時保存獲勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止逾期後尚可返回的對手拿不到應有勝方。
- **前置條件**：環境「直接資料交易」「時間」；Fixture「資料層時序棋局」；小明 T0，小華 T0+2 秒。
- **輸入**：時鐘 T0+30 秒只用小華的 tokenHash 同步一次。
- **觀測通道**：同步回傳後首次 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。
- **預期輸出**：持久結果 timeout、勝方小華。
- **必須不變**：原第 1 手，小明最後在線仍為 T0。
- **預期 Red**：首次唯讀仍 in_progress，其後才由排程寫入。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 到期的當前玩家送合法落子

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止到期的當前玩家送合法落子時目標操作漏存應有裁定。
- **前置條件**：環境「直接資料交易」「時間」；Fixture「資料層時序棋局」；本組小明最後在線 T0，小華最後在線 T0+28 秒。各資料組以小明為本輪當前玩家時，建立一手棋的行棋者設為小華。若小華送出，第一手由小明落。
- **輸入**：時鐘推進至 T0+30 秒；只用小明的原 tokenHash 呼叫 `play(roomId, tokenHash, OP20, 請求摘要, gameId, 2, 4, T0+30秒)` 一次，等待操作回傳或拒絕。
- **觀測通道**：命令完成即另連線首次 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；無 HTTP、排程、同步或其他寫入者。
- **預期輸出**：棋步未新增，第一次唯讀已是 timeout、勝方小華；小明仍在成員讀取內，最後在線等於 T0。
- **必須不變**：原第 1 手與原兩席最後在線時間；此次不增加棋步。
- **預期 Red**：拒絕後首次唯讀仍 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-08 在線的當前玩家在對手到期時落子

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止在線的當前玩家在對手到期時落子時目標操作漏存應有裁定。
- **前置條件**：環境「直接資料交易」「時間」；Fixture「資料層時序棋局」；本組小明最後在線 T0，小華最後在線 T0+28 秒。各資料組以小明為本輪當前玩家時，建立一手棋的行棋者設為小華。若小華送出，第一手由小明落。
- **輸入**：時鐘推進至 T0+30 秒；只用小華的原 tokenHash 呼叫 `play(roomId, tokenHash, OP20, 請求摘要, gameId, 2, 4, T0+30秒)` 一次，等待操作回傳或拒絕。
- **觀測通道**：命令完成即另連線首次 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；無 HTTP、排程、同步或其他寫入者。
- **預期輸出**：棋步未新增，第一次唯讀已是 timeout、勝方小華。
- **必須不變**：原第 1 手與原兩席最後在線時間；此次不增加棋步。
- **預期 Red**：落子拒絕但首次唯讀仍 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-09 到期的原玩家嘗試離開

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止到期的原玩家嘗試離開時目標操作漏存應有裁定。
- **前置條件**：環境「直接資料交易」「時間」；Fixture「資料層時序棋局」；本組小明最後在線 T0，小華最後在線 T0+28 秒。第一手由小明落。
- **輸入**：時鐘推進至 T0+30 秒；只用小明的原 tokenHash 呼叫 `leave(roomId, tokenHash, OP20, 請求摘要, Clock)` 一次，等待操作回傳或拒絕。
- **觀測通道**：命令完成即另連線首次 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；無 HTTP、排程、同步或其他寫入者。
- **預期輸出**：第一次唯讀已是 timeout、勝方小華；小明沒有釋出座位或延長最後在線。
- **必須不變**：原第 1 手及仍留在房內的對手最後在線時間。
- **預期 Red**：首次唯讀仍 in_progress，或因離開變成 resignation。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 在線玩家於對手到期時離開

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止在線玩家於對手到期時離開時目標操作漏存應有裁定。
- **前置條件**：環境「直接資料交易」「時間」；Fixture「資料層時序棋局」；本組小明最後在線 T0，小華最後在線 T0+28 秒。第一手由小明落。
- **輸入**：時鐘推進至 T0+30 秒；只用小華的原 tokenHash 呼叫 `leave(roomId, tokenHash, OP20, 請求摘要, Clock)` 一次，等待操作回傳或拒絕。
- **觀測通道**：命令完成即另連線首次 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；無 HTTP、排程、同步或其他寫入者。
- **預期輸出**：第一次唯讀已是 timeout、勝方小華；離開不能把終局改判為小明獲勝。
- **必須不變**：原第 1 手及仍留在房內的對手最後在線時間。
- **預期 Red**：首次讀到 resignation、小明獲勝。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-18 五秒界線阻止在線玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止暫離門檻後仍能落子。
- **前置條件**：Fixture「HTTP 已落一手」。小華為當前玩家，T0+3 秒同步一次；小明最後在線 T0；其餘頁面與請求靜止。
- **輸入**：分別在新房的 T0+4.999 秒、T0+5 秒與 T0+5.001 秒，小華用 OP10、原棋局 UUID、`turnNumber=2,columnNumber=4` 落子；5 秒組由小華同時序同步觀察 paused。
- **觀測通道**：落子回應、首次 `OnlineRoomStore.savedGame(roomId)`、等待快照。
- **預期輸出**：首組接受第 2 手；後兩組 409 GAME_PAUSED 且只有原第 1 手，5 秒組同時顯示 paused。
- **必須不變**：後兩組原第 1 手與 in_progress 結果。
- **預期 Red**：5 秒組的落子成功且保存第 2 手。
- **需求依據**：FR-005、FR-009、US2-2

#### BE-19 在期限前以原身分續局

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止 29.999 秒時拒絕仍有效的原席位。
- **前置條件**：Fixture「HTTP 已落一手」。T0+28 秒由小華同步一次，小明保持 T0。
- **輸入**：T0+29.999 秒小明用原憑證同步一次。
- **觀測通道**：同步回應；`OnlineRoomStore.members(roomId)`。
- **預期輸出**：200，`status=playing`，小明的 `youMemberId` 不變且可操作，下一手仍是小華；小明最後在線更新到輸入時間。
- **必須不變**：原房、棋局、先手、第 1 手及 in_progress 結果。
- **預期 Red**：小明在期限前失去原席位。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-20 到期同步的回應維持已保存裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止原席位重返重設期限。
- **前置條件**：Fixture「HTTP 已落一手」。小華於 T0+28 秒同步，小明不再有流量。
- **輸入**：在 T0+30 秒及 T0+30.001 秒分別用小明原憑證同步。
- **觀測通道**：同一 HTTP 回應；首次 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。
- **預期輸出**：兩次均為 200，`canAct=false`、finished、timeout、小華獲勝，保存結果及勝方相同。
- **必須不變**：原第 1 手與小明的最後在線 T0。
- **預期 Red**：第二次同步取得可操作權或原最後在線變動。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-21 到期落子按原角色拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止到期先判的行棋操作被接受。
- **前置條件**：Fixture「HTTP 到期競合」；兩組分別由小明或小華先落，使目標玩家為合法的下一位玩家。
- **輸入**：在 T0+30 秒用該玩家原憑證發送 OP20、原棋局 UUID、`turnNumber=2,columnNumber=4`。
- **觀測通道**：HTTP 回應；立即第一次 `OnlineRoomStore.savedGame(roomId)`，不用同步讀回。
- **預期輸出**：到期的小明送出回 403 RECONNECT_EXPIRED；在線的小華送出因棋局已裁定回 409 GAME_FINISHED；兩組首次讀均為 timeout、小華獲勝。
- **必須不變**：原第 1 手及棋步數。
- **預期 Red**：任一組接受第 2 手。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-22 到期離房遵從原裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止離房把到期的勝方改掉。
- **前置條件**：Fixture「HTTP 到期競合」。
- **輸入**：在 T0+30 秒的獨立房間，分別由已到期小明及在線小華用各自原憑證與 OP20 離開。
- **觀測通道**：離房 HTTP 回應與立即第一次 `OnlineRoomStore.savedGame(roomId)`，無同步。
- **預期輸出**：小明的操作回 403 RECONNECT_EXPIRED；小華的操作以 200 完成離房；兩組的唯讀結果皆為 timeout、勝方小華。
- **必須不變**：原第 1 手及棋步數。
- **預期 Red**：在線小華離開反判小明獲勝。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-23 期限內離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止仍有資格的玩家離開不產生認輸裁定。
- **前置條件**：Fixture「HTTP 已落一手」；以新房分別安排 T0 的進行中狀態，以及小華在線而小明已暫離但在期限內的 paused 狀態。
- **輸入**：小明分別在 T0 或 T0+5 秒用 OP20 離開。
- **觀測通道**：離房回應、立即第一次 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：200，持久結果 resignation，勝方小華。
- **必須不變**：原第 1 手。
- **預期 Red**：完成離開後仍為 in_progress。
- **需求依據**：FR-008、FR-015、US2-1

#### BE-24 先落子勝出不得被後續離房覆寫

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止後到離房覆寫先確認的連四終局。
- **前置條件**：Fixture「HTTP 棋步重播」重播 1,2,1,2,1,2。
- **輸入**：小明用 OP15 下第 7 手第 1 欄，收到 200 後用 OP20 離開並重送同一離開。
- **觀測通道**：首次落子回應及離房後首次 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：持久結果仍是 connect_four、小明獲勝、7 手；兩次離房收據相同。
- **必須不變**：連四已確認的棋步、結果與勝方。
- **預期 Red**：離房改寫為 resignation。
- **需求依據**：FR-006、FR-008、FR-016

#### BE-25 離房先確定時後到的勝著不得改判

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止尚未提交的勝著覆蓋已保存的認輸。
- **前置條件**：Fixture「HTTP 棋步重播」重播 1,2,1,2,1,2。
- **輸入**：小華先用 OP20 離開，收到 200 後小明用 OP15 嘗試第 7 手第 1 欄。
- **觀測通道**：落子回應、兩操作之間與後續的 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：小明落子回 409 GAME_FINISHED；兩次唯讀皆為 resignation、小明獲勝、6 手。
- **必須不變**：離房後的持久終局及前六手。
- **預期 Red**：後到的勝著新增第 7 手並改判成連四。
- **需求依據**：FR-005、FR-008、FR-016

#### BE-26 重啟繼續使用原期限與原棋盤

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止服務重啟延長重連期限。
- **前置條件**：Fixture「HTTP 已落一手」。原小明 T0，小華 T0+28 秒；兩組在維持原資料庫與業務時間下重啟 HTTP。
- **輸入**：一組在 T0+29.999 秒、另一組在 T0+30 秒以原小明憑證同步。
- **觀測通道**：同步回應及 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：未到期組原席位可操作且恢復原盤；到期組 200 但 `canAct=false`、已判小華獲勝。
- **必須不變**：原棋局、兩人的識別與第 1 手。
- **預期 Red**：到期組因重啟被當成仍在期限內。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3、US2-4

#### FE-06 隔離連線後重整續局或看到裁定

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／雙頁斷線與返回
- **意圖**：防止斷線後的原座位或盤面無法續接。
- **前置條件**：Fixture「瀏覽器空棋局」；開兩個獨立房間分別走未到期及到期路徑。
- **輸入**：
  1. 小明在各房點第 3 欄，雙頁確認後隔離小明連線。
  2. 業務時間到小明最後確認在線加 5 秒，小華保持在線並查看落子欄。
  3. 第一房在小明期限前解除隔離並重整原頁；第二房讓小明滿 30 秒後解除隔離並重整原頁。
- **觀測通道**：兩個房間雙方頁面的席位、棋盤、手數、回合和提示文字。
- **預期輸出**：
  1. 兩房雙方皆顯示 1 手，底列第 3 欄有小明棋。
  2. 小華兩房均看見「等待重連」，棋盤維持一手且不可落子。
  3. 第一房小明回原席、盤面同一手且輪到小華；第二房雙頁判小華獲勝且鎖盤，返回不能續局。
- **必須不變**：兩房的既有第 1 手和房間、座位識別。
- **預期 Red**：第一房以新席位出現，或第二房重新開放行棋。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-07 房碼不能在新頁接管原座位

- **類型**：TDD Slice
- **介面／seam**：F1、F3、B1、B3／新頁重連
- **意圖**：防止房碼代替原身分。
- **前置條件**：Fixture「瀏覽器空棋局」；小明暫停連線而仍在期限內。
- **輸入**：小美在全新頁的「線上雙人」輸入「小美」與原房碼，按「加入房間」。
- **觀測通道**：小美的入房提示；小華頁的座位與棋局。
- **預期輸出**：小美無法進入原小明席位，且原房座位仍是小明、小華。
- **必須不變**：小明原座位與棋局。
- **預期 Red**：小美成功成為原小明席位。
- **需求依據**：FR-011、US2-3

### US3 在同一房間交換訊息

#### BE-27 聊天按房內序號保留發訊者與盤面

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止聊天保存時遺失內容或發訊者。
- **前置條件**：Fixture「HTTP 已落一手」。
- **輸入**：小明用 OP21 傳 `{"operationId":OP21,"messageText":"你好"}`，小華用 OP22 傳「收到」；兩人各讀一次訊息。
- **觀測通道**：POST 回應、雙方 GET、`OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：均回 200，雙方訊息依序恰為 (1, 小明, 你好)、(2, 小華, 收到)，會員識別與原房相符。
- **必須不變**：原第 1 手、回合小華、原棋局及 in_progress 結果。
- **預期 Red**：兩份 GET 讀到反序或暱稱錯置。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-28 讀取訊息不續期也不裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止聊天讀取掩蓋被驗證命令漏寫的到期狀態。
- **前置條件**：Fixture「HTTP 有一則訊息」；小明最後在線 T0，隔離其他流量；若實作可證明排程已停，另以小華 T0+28 秒與小明 T0+30 秒首次讀取；否則只做無到期的整合資料組。
- **輸入**：小明以原憑證在原房讀取訊息一次。
- **觀測通道**：GET 前後立即以 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 唯讀比較。
- **預期輸出**：在有效資料組回 200，該房訊息為 (1, 小明, 你好)。在隔離已證明且合約仍有會籍的到期組，GET 同樣不更改棋局與在線時間。
- **必須不變**：原第 1 手、原結果、兩席原最後在線時間。
- **預期 Red**：僅 GET 後即可見最後在線更新。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-29 聊天重送只保存一則

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一訊息請求重複保存。
- **前置條件**：Fixture「HTTP 已落一手」。
- **輸入**：小明以 OP21 及原憑證，重疊送兩次相同的「你好」，再於回應後重送一次。
- **觀測通道**：三份回應；小華的 GET。
- **預期輸出**：三次皆為 200，原收據及訊息序號相同，GET 只有第 1 則「你好」。
- **必須不變**：無，輸入前沒有相應結果。
- **預期 Red**：GET 出現兩筆一樣的內容。
- **需求依據**：FR-012、FR-016

#### BE-30 房外無法讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客讀到內容。
- **前置條件**：Fixture「HTTP 有一則訊息」；小美只知道房碼與房間 UUID。
- **輸入**：小美使用自己的憑證發 GET。
- **觀測通道**：訪客回應及小華的原房 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，整份訪客回應不含訊息或房內狀態。
- **必須不變**：小華仍只讀到原第 1 則。
- **預期 Red**：房外回應顯示「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-31 房外無法發訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客插入訊息。
- **前置條件**：Fixture「HTTP 有一則訊息」。
- **輸入**：小美用自己憑證、OP23 及「房外」發訊息。
- **觀測通道**：訪客回應及小華的原房 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，整份訪客回應不含訊息。
- **必須不變**：房內仍只有原第 1 則。
- **預期 Red**：成員讀到序號 2 的「房外」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-32 拒絕純空白訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止只有空白的內容被保存。
- **前置條件**：Fixture「HTTP 有一則訊息」。
- **輸入**：小華用 OP22 送出 `messageText` 為兩個 U+0020。
- **觀測通道**：HTTP 回應及小華的原房 GET。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：訊息仍只有原第 1 則。
- **預期 Red**：GET 含第二則純空白。
- **需求依據**：FR-013、US3-2

#### BE-33 按 Unicode 碼位執行訊息長度上限

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息長度上限切在錯誤的位置。
- **前置條件**：Fixture「HTTP 有一則訊息」，每組獨立建房。
- **輸入**：小華用 OP22，分別送 99、100、101 個「😀」組成的字串。
- **觀測通道**：回應及小華的原房 GET。
- **預期輸出**：99 與 100 的組別回 200、保存一則且原字串等長等值。101 組回 400 MESSAGE_TOO_LONG，沒有新增。
- **必須不變**：原序號 1 與原發訊者及內容。
- **預期 Red**：100 個 Unicode 碼位遭拒。
- **需求依據**：FR-012、FR-013、US3-2

#### BE-34 到期聊天依原身分與終局規則運作

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D4／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天對逾時規則採用另一套裁定。
- **前置條件**：Fixture「HTTP 到期競合」；兩組各先由小明在 T0 留下「你好」，此後不續期。小華於 T0+28 秒同步。
- **輸入**：T0+30 秒的兩個獨立房分別用原小明或原小華憑證與 OP23 發「到期」。
- **觀測通道**：原 HTTP 回應，命令後首次 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；然後由小華唯讀 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：小明組回 403 RECONNECT_EXPIRED，只保留第 1 則。小華組回 200，只有新序號 2 的「到期」；兩組唯讀結果皆為 timeout、勝方小華。
- **必須不變**：原第 1 手、原第 1 則、小明最後在線仍為 T0。
- **預期 Red**：到期玩家的訊息被保存，或在線玩家送出後回應成功但首次讀取仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、FR-016

#### BE-35 終局重啟後原房與訊息仍一致

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟遺失終局前已保存的訊息。
- **前置條件**：Fixture「HTTP 有一則訊息」。
- **輸入**：小華再發 OP22「收到」，由雙方接力完成七手直連四（首手已下第 3 欄，續下 4,3,4,3,4,3）；確認後用原資料庫重啟服務，以小明、小華原身分分別同步與讀取。
- **觀測通道**：雙方同步快照及 GET。
- **預期輸出**：恢復相同房間、兩席、7 手、connect_four 與小明勝方；兩則訊息各按序、內容與同一發訊者保持一致。
- **必須不變**：先前確認的棋步、回合終結、勝方及兩則訊息。
- **預期 Red**：重啟後原第 1 則訊息消失。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### FE-08 雙方聊天、原頁重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F2、F4、B3、B4／三頁房內聊天
- **意圖**：防止同房訊息在重整後遺失或對房外顯示。
- **前置條件**：Fixture「瀏覽器空棋局」；另開小美的獨立新頁。
- **輸入**：
  1. 小明在第 3 欄下第 1 手。
  2. 小明輸入「你好」並傳送；小華輸入「收到」並傳送。
  3. 小明在期限內重整原頁。
  4. 小美在第三頁持同一房識別、不含原憑證，嘗試讀取與發送「房外」。
- **觀測通道**：雙方畫面的手數、回合、訊息順序暱稱；小美頁及房外 HTTP 回應。
- **預期輸出**：
  1. 兩席棋盤均只有一手且輪到小華。
  2. 兩席依序看見小明「你好」、小華「收到」。
  3. 小明回到原席，原一手、回合與兩則訊息都還在。
  4. 房外無法讀寫且顯示 0 則，雙方訊息仍為原先兩則。
- **必須不變**：已確認的棋步、輪次及訊息先後。
- **預期 Red**：重整後序號倒置或房外頁看到訊息。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-09 標記以純文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天顯示
- **意圖**：防止畫面把訊息當成 HTML 元素。
- **前置條件**：Fixture「瀏覽器空棋局」。
- **輸入**：小明輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華頁該則訊息文字和可見元素樹。
- **預期輸出**：訊息內容恰為 `<b>將軍</b>`；它在文字節點內，訊息沒有新增粗體子元素。
- **必須不變**：盤面與輪次。
- **預期 Red**：只看到粗體「將軍」。
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 同機前景雙頁確認後 2 秒同步 | NFR 驗證 | NV-01 | 18 手實際雙頁量測，每手均須達標。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-03、BE-04、BE-09 |
| FR-003 | US1 | BE-07、FE-01 |
| FR-004 | US1 | BE-10、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-02、BE-10、BE-11、BE-12、BE-13、BE-14、BE-17、FE-01、BE-18、BE-21、BE-25 |
| FR-006 | US1、US2 | BE-15、BE-16、BE-17、FE-01、BE-24 |
| FR-007 | US1 | BE-08、BE-09 |
| FR-008 | US2 | BE-22、BE-23、BE-24、BE-25 |
| FR-009 | US2 | BE-18、FE-06 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、BE-19、BE-20、BE-21、BE-22、BE-26、FE-06、BE-28、BE-34 |
| FR-011 | US1、US2、US3 | BE-02、DB-05、BE-19、BE-20、BE-26、FE-06、FE-07、BE-35、FE-08 |
| FR-012 | US3 | BE-27、BE-28、BE-29、BE-33、BE-34、BE-35、FE-08 |
| FR-013 | US3 | BE-30、BE-31、BE-32、BE-33、BE-34、FE-08 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-15、BE-16、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、BE-19、BE-20、BE-23、BE-26、FE-06、BE-27、BE-28、BE-34、BE-35、FE-08 |
| FR-016 | US1、US2、US3 | BE-04、BE-05、BE-06、BE-07、BE-09、BE-10、BE-17、DB-07、DB-08、DB-09、DB-10、BE-21、BE-22、BE-24、BE-25、BE-29、BE-34 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | BE-10 |
| SC-004 | US2、US3 | BE-19、BE-26、FE-06、BE-35、FE-08 |
| SC-005 | US3 | BE-27、BE-30、BE-31、FE-08 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-04、BE-09 |
| US1-3 | US1 | BE-07、FE-01 |
| US1-4 | US1 | BE-10、FE-01、FE-02 |
| US1-5 | US1 | BE-11、BE-12、BE-13、BE-14、BE-17 |
| US1-6 | US1 | BE-15、BE-16、FE-01 |
| US1-7 | US1 | BE-08、BE-09 |
| US1-8 | US1 | FE-03、FE-04、FE-05 |
| US2-1 | US2 | BE-23 |
| US2-2 | US2 | BE-18、FE-06 |
| US2-3 | US2 | BE-19、BE-26、FE-06、FE-07 |
| US2-4 | US2 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、BE-20、BE-21、BE-22、BE-26、FE-06 |
| US3-1 | US3 | BE-27、BE-35、FE-08 |
| US3-2 | US3 | BE-30、BE-31、BE-32、BE-33、FE-08 |
| US3-3 | US3 | FE-09 |

- FR-002、FR-007、FR-008、FR-016、SC-003 的房況、收據與拒絕／競爭由後端組比對，瀏覽器組驗正常旅程與呈現。FR-014、FR-017、FR-018、SC-001、SC-002、NFR-001 的畫面／雙頁結果由前端或雙頁組觀察，資料層沒有對應的可見行為。

## 風險與未涵蓋

- 本根只有宣告、部分讀取摘錄及規格。HTTP 路由、服務接線、交易、時間注入、BrowserContext 驗收與 NFR 待實作後執行。先手控制不能證明正式亂數分布，來源也沒有指定分布門檻。
- HTTP 的 fixedDelay 排程或其他請求可能先補寫裁定。第一次 Store 唯讀保證觀測動作不修復，但單憑 HTTP 成功及相同持久結果不能歸因。Store 隔離案例針對落子、同步、離開與定時評估保護可由公開存取證明的交易效果，仍須保留各 HTTP 測試及瀏覽器旅程以核對接線與授權。
- 發訊尤其欠缺可確認的等價隔離入口。有效角色送出與過期角色被拒的 HTTP 效果有案例，但如果排程先寫入，首次讀回不能證明由發訊保存逾時裁定。待有可驗證的排程隔離、順序或交易寫入者證據，才可判定該效果。GET 聊天只讀能力由合約規劃，完整到期情境也受同一控制限制。
- 部分畫面文案與實際人機規則未提供可執行基線。FR-017 以模式入口、走一回合與返回保護，無法比較更深的既有 AI 策略。正式回應與畫面只使用合約／UI 記載的具體斷言。
- 遷移、部分提交失敗及掉線競態的精確控制能力尚未查證。保留重啟、唯讀持久結果及明確順序案例；尚無條件驗證注入部分交易失敗及確實重疊後房鎖的內部作業順序。
