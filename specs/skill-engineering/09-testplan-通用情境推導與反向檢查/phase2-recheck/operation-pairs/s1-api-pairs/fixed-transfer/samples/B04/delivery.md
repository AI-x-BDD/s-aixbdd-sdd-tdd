# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。依規格 Out of Scope，首版採訪客房碼與原頁身分。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立房間、座位及可重現的棋局 |
| 2 | US2 離線後在期限內續局 | US1 | 以已下一手的棋局驗證離線與恢復 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 以同房棋局及原頁續局驗證訊息保存 |

- 測試開發依賴依序為建房行棋、續局、聊天及含訊息的恢復。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3 O1、O5 及 §4 | US1 | 畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §3 O2 及 §4–5 | US1 | 畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3 及 §4–5 | US2 | 畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4 及 §4–5 | US3 | 畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game_state | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1～B4、D1～D4 | JUnit 5、Spring Boot HTTP、Testcontainers MySQL 8.4、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 畫面測試 | F1～F4 | Playwright Chromium，Vite、HTTP 與 MySQL | `npm --prefix connect-four/frontend run test:e2e` |

D4 以 B4 讀取端點及重啟檢查取證，研究未列獨立聊天 Store。Node test runner 可補同步狀態單元測試，FW-02 以規劃內的公開畫面路徑取證。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`members`、`savedGame` | D1、D2 | 席位、開局、收據及重開連線後的資料不一致 | Bearer 和 HTTP 映射 |
| `OnlineRoomStore.play`、`leave`、`sync`、`assessRooms`；唯讀 `savedGame`、`moves`、`members` | D2、D3 | 在相同身分與時間安排下辨識裁定是否在第一次回傳前提交，拒絕後是否改寫棋步或在線時間 | HTTP 接線與排程在正式服務的啟用 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | 驗證請求、准入、重送及開局 | 實際按鈕狀態 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | 行棋資格、落點、結果、跨交易重送 | 畫面更新及精確歸因給 HTTP 請求 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1～D3 | 原憑證、續局、離開、快照一致性 | 其他寫入者先後順序 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 授權、字數、排序、重送及重啟讀回 | 純文字的 DOM 呈現及發訊息本身是否先完成逾時裁定 |

### 畫面測試

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 模式選單、入房表單、等候座位 | F1 | 模式入口、房滿與失效提示 | 房鎖的競爭次序 |
| 各欄按鈕、棋盤、手數與回合文字 | F2 | 可操作性、舊版本倒退、雙頁結果及 2 秒同步 | 唯一裁定由哪一處保存 |
| 原頁重整、離房、等待及裁定 | F3 | 原位返回、逾期提示、鎖盤 | 首次提交時間及寫入者 |
| 房內聊天的清單及輸入 | F4 | 原樣文字、重整順序、房外無揭露 | 資料庫鎖及收據的持久性 |

上述邊界為規劃中的應用能力，最早可用時點為各邊界首次對應案例，Fixture 表另標示可重用時點。Store 宣告、唯讀查詢實作及可不啟動 HTTP 而建立的隔離 MySQL 環境見 [research.md §3–4](research.md) 和 [測試環境參考](../../reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java)。Store 的認證範圍為原席位雜湊，HTTP 另驗原 Bearer。

## 測試資料與環境

### 環境

- **資料庫**：每案重新建立隔離 MySQL 8.4 `connect_four_test`，以 Flyway 遷移；重啟案保留同一容器及原資料。直接 Store 案只連該容器，從建房到首次讀取均不啟動 HTTP 或排程，也無其他客戶端；只有定時評估案例主動呼叫 `assessRooms`。
- **時間**：起點 T 為 2026-12-13T00:00:00Z，使用業務 Clock。T+n 為起點後 n 秒，小數保留至毫秒。正式畫面同步量測使用前景雙頁與單調實時鐘，無額外網路延遲。
- **先手**：固定抽籤選小明，另用可控抽籤選小華驗第二分支；以回應及席位辨識棋色。
- **身分與輸入**：每人獨立頁面或不同有效 Bearer，保存原憑證。下文 R 表建立後回應的房間 ID、C 表其生成房碼、G 表準備後的棋局 ID。每案新命令的 O1、O2 等代表測試輸入 UUID `00000000-0000-4000-8000-000000000001`、尾碼依編號遞增，Fixture 使用 O1～O10，新操作從 O11 起。Store 使用對應原憑證雜湊與原請求摘要，重送使用相同值；自行傳入的 Store 識別值以測試輸入 UUID 固定，R/G 或席位對應取回傳或建房輸入。
- **服務**：獨立 Chromium BrowserContext，參照 research.md §2、§4 使用測試後端 8194、前端 5194。只有刻意延遲案交錯回應；重連案可切斷單一頁面的請求並控制業務時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席房 | 小明建房，時間 T | `registerRoom`，傳入測試 UUID、房碼 `STORE01`、暱稱小明、原憑證雜湊、O1、原請求摘要與 T | US1 DB-01 之後 |
| Store 一手棋 | 小明紅色先手，第 1 手第 1 欄，輪到小華 | Store 單席房；`joinRoom("STORE01", 小華的測試 UUID, "小華", 小華雜湊, O2, 摘要, T)`；雙方 `ready(R, 原雜湊, O3／O4, 摘要, T, 小明先手)`；小明 `play(R, 原雜湊, O5, 摘要, G, 1, 1, T)` | US1 DB-02 之後 |
| 首位在線 | Store 一手棋；小華最後 T，小明最後 T+29 | T 時兩席各 `sync(R, 原雜湊, Clock)`；T+29 小明同一同步。小華原可下第 2 手 | US2 DB-03 之後 |
| 兩席錯開 | Store 一手棋；小華最後 T，小明最後 T+10 | T 時兩席各同步；T+10 小明同一同步，之後只有列出的目標操作 | US2 DB-03 之後 |
| HTTP 單席房 | 小明、房碼 C | `POST /api/online/rooms`，小明 `{"operationId":O1,"nickname":"小明"}` | US1 BE-01 之後 |
| HTTP 雙席房 | 小明、小華，尚未準備 | HTTP 單席房；小華 `POST /api/online/rooms/join`，`{"operationId":O2,"code":C,"nickname":"小華"}` | US1 BE-02 之後 |
| HTTP 空盤 | 小明先手與小華，棋局 G | HTTP 雙席房；雙方 `POST /api/online/rooms/{roomId}/ready`，`{"operationId":O3}` 與 `{"operationId":O4}` | US1 BE-04 之後 |
| HTTP 一手棋 | 小明第 1 手落在第 1 欄 | HTTP 空盤；小明 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":O5,"gameId":G,"turnNumber":1,"columnNumber":1}` | US1 BE-05 之後 |
| HTTP 雙席在線 | HTTP 一手棋，兩席最後 T | HTTP 一手棋；T 時兩席各以原 Bearer `POST /api/online/rooms/{roomId}/sync` | US1 BE-06 之後 |
| HTTP 一則訊息 | HTTP 一手棋，有小明說「你好」 | HTTP 一手棋；小明 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":O6,"messageText":"你好"}` | US3 BE-26 之後 |
| 瀏覽器雙席空盤 | 小明與小華各一個新頁情境，小明先手 | 小明「線上雙人」填「小明」並「建立房間」；小華填「小華」及畫面房碼，按「加入房間」；雙方按「準備」 | US1 FW-01 之後 |
| 瀏覽器一手棋 | 瀏覽器雙席空盤加小明在第 1 欄下一手 | 瀏覽器雙席空盤；小明點第 1 欄，兩頁看到第 1 手和小華回合 | US1 FW-01 之後 |
| 瀏覽器雙席等候 | 小明、小華已同房，未準備 | 兩個新頁各選「線上雙人」；小明填「小明」建房，小華填「小華」及畫面房碼加入 | US1 FW-01 之後 |

落點座標以欄 1～7、底列 1 起算。開局棋步數 0，下一手 1；小明首手欄 1 的列為 1，小華下一手為 2。在線時間 T 的兩條界線是 T+5、T+30。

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

- JSON 中列出的欄位逐項精確相等；未寫到的欄位不比較。身分依對應回應 ID，棋子依席位顏色比較。
- 「只有／恰好」表示項目數及內容都相等；棋步、盤格和訊息順序逐項比較，座位按身分比對。「不變」指與輸入前公開讀值相同；未指明的欄位不作比較。
- 「看到」要求畫面出現指定文字或狀態；「鎖定」要求所有落子控制停用；「無訊息／房間內容」要求回應及畫面不出現該受保護資料。
- 一次 HTTP 成功指對應合約的 2xx；拒絕指非 2xx，附代碼時以合約 `code` 精確比對。嚴格時間門檻以同一單調時計差，2 秒含等於。
- 棋譜由小明起交替，手數由 1 起。送出棋譜表示依列出的順序發送落子，每一手用不同操作識別及當前房的 G。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FW-01 驗證

#### DB-01 同一建房只保存一個原席位

- **類型**：TDD Slice
- **介面／seam**：D1／`registerRoom`、`members`
- **意圖**：防止重送建房多寫一個有效席位
- **前置條件**：環境段「資料庫」、「身分與輸入」
- **輸入**：小明以 `registerRoom(R, "STORE01", 小明的測試 UUID, "小明", 小明雜湊, O1, 摘要, T)` 建房，以相同參數重送
- **觀測通道**：兩次 `Admission` 與新連線 `members(R)`
- **預期輸出**：兩次房間及會員識別相同；只保存一席小明，準備為 false，最後在線 T
- **必須不變**：無，房間在本案建立
- **預期 Red**：讀回多一席或重送得到不同房間識別
- **需求依據**：FR-001、FR-015、FR-016

#### DB-02 已確認棋步跨連線保存

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`joinRoom`、`ready`、`play`、`savedGame`、`moves`
- **意圖**：防止已回傳的首手未提交
- **前置條件**：Fixture「Store 單席房」
- **輸入**：小華用 `joinRoom("STORE01", 小華的測試 UUID, "小華", 小華雜湊, O2, 摘要, T)` 入房，雙方 `ready(R, 各自雜湊, O3／O4, 摘要, T, 小明先手)`；小明 `play(R, 原雜湊, O5, 摘要, G, 1, 1, T)`
- **觀測通道**：開局及落子回傳；另連線 `savedGame(R)` 與 `moves(G)`
- **預期輸出**：回傳第 1 手，保存同 G、小明先手及唯一一筆第 1 手第 1 欄，`in_progress`
- **必須不變**：已有小明身分與 R
- **預期 Red**：回傳已落子但唯讀棋步為空
- **需求依據**：FR-003、FR-005、FR-015

#### BE-01 建房回傳可分享房碼

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房未分派原席位
- **前置條件**：環境段「身分與輸入」
- **輸入**：小明 `{"operationId":O1,"nickname":"小明"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：201，非空房碼 C；`waiting`；`youMemberId` 等於唯一成員小明的 ID；`game` 為 null；回應無原憑證
- **必須不變**：無，首次建房
- **預期 Red**：201 但 `members` 為空
- **需求依據**：FR-001、US1-1

#### BE-02 競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止兩個訪客併發取得同一空席
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小華與小美各用原 Bearer 同時送 `{"operationId":O2,"code":C,"nickname":"小華"}`、`{"operationId":O11,"code":C,"nickname":"小美"}`；成功方以原身分重送其原請求
- **觀測通道**：三個 HTTP 回應；`members(R)`
- **預期輸出**：成功回應恰好一個 201，另一個 409 `ROOM_FULL`；重送 201 且原收據與席位相同；只存房主及獲准者
- **必須不變**：小明仍是原座位
- **預期 Red**：兩個不同訪客都獲准
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 拒絕不存在的房碼

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止未知房碼被接受
- **前置條件**：環境段「資料庫」
- **輸入**：小美 `{"operationId":O11,"code":"NONE01","nickname":"小美"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：404 `ROOM_NOT_FOUND`
- **必須不變**：無，沒有既存房間
- **預期 Red**：201 取得席位
- **需求依據**：FR-002、US1-2

#### BE-04 兩席準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止準備重送開出第二局
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小明送 `{"operationId":O3}`，先收到回應；小華以 `{"operationId":O4}` 同時送兩次；重建房間各執行小明先手與小華先手
- **觀測通道**：HTTP 回應及 `savedGame(R)`
- **預期輸出**：第一回應只有小明準備、`game:null`；兩份後續回應同一 G、空的 6×7 盤、`moveCount:0`、`turnNumber:1`、選定先手即 `currentMemberId`；O4 收據相等，保存同一 G
- **必須不變**：原房與兩席身分
- **預期 Red**：O4 重送換了棋局 ID
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 合法落子依重力及輪替

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法棋子浮在空格上
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明 `{"operationId":O5,"gameId":G,"turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 回應及 `moves(G)`
- **預期輸出**：200，`lastMove` 是第 1 手、第 1 欄、底列 1、紅；盤面只在此格有棋；`moveCount:1`、下一手 2、小華回合；唯讀只有該手
- **必須不變**：G、先手及進行中結果
- **預期 Red**：第 1 顆不在底列
- **需求依據**：FR-004、FR-005、US1-4

#### BE-06 同房同步回傳一致的已確認棋局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止雙席同步回傳不同已確認棋盤
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：時間 T，兩位成員各以原 Bearer 同步一次
- **觀測通道**：兩個 HTTP 回應
- **預期輸出**：200；同 R、G、首手、棋盤、手數 1、下一手 2 及小華回合；各自 `youMemberId` 對應原席
- **必須不變**：棋盤及手數
- **預期 Red**：小華快照仍是空盤
- **需求依據**：FR-004、FR-015、US1-4

#### BE-07 相同落子併發只換手一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一手同時重送增加兩顆棋
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明並送兩份 `{"operationId":O11,"gameId":G,"turnNumber":1,"columnNumber":1}`；捨棄首份回應後再送同一請求
- **觀測通道**：HTTP 回應、`moves(G)`
- **預期輸出**：重送皆為 200 原收據；盤面只有紅棋一顆、手數 1、小華回合；唯一存第 1 手
- **必須不變**：G、進行中結果
- **預期 Red**：唯讀棋步有兩手
- **需求依據**：FR-016、SC-003

#### BE-08 非當前玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不合資格的落子被寫入棋譜
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：小明送 `{"operationId":O11,"gameId":G,"turnNumber":2,"columnNumber":2}`
- **觀測通道**：HTTP 回應、首次唯讀 `savedGame(R)` 與 `moves(G)`
- **預期輸出**：409 `WRONG_TURN`，未新增棋步
- **必須不變**：原棋步位置、手數和結果
- **預期 Red**：回應拒絕但唯讀多出一手
- **需求依據**：FR-005、US1-5

#### BE-09 當前玩家送舊手數

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不合資格的落子被寫入棋譜
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：小華送 `{"operationId":O11,"gameId":G,"turnNumber":1,"columnNumber":2}`
- **觀測通道**：HTTP 回應、首次唯讀 `savedGame(R)` 與 `moves(G)`
- **預期輸出**：409 `STALE_TURN`，未新增棋步
- **必須不變**：原棋步位置、手數和結果
- **預期 Red**：回應拒絕但唯讀多出一手
- **需求依據**：FR-005、US1-5

#### BE-10 滿欄拒絕第七顆

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不合資格的落子被寫入棋譜
- **前置條件**：Fixture「HTTP 空盤」，棋譜 `3,3,3,3,3,3`
- **輸入**：小明送 `{"operationId":O11,"gameId":G,"turnNumber":7,"columnNumber":3}`
- **觀測通道**：HTTP 回應、首次唯讀 `savedGame(R)` 與 `moves(G)`
- **預期輸出**：409 `COLUMN_FULL`，未新增棋步
- **必須不變**：原棋步位置、手數和結果
- **預期 Red**：回應拒絕但唯讀多出一手
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕棋盤兩側的越界欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不合資格的落子被寫入棋譜
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：小華送 `{"operationId":O11,"gameId":G,"turnNumber":2,"columnNumber":0}`；獨立重建後以欄 8 再驗
- **觀測通道**：HTTP 回應、首次唯讀 `savedGame(R)` 與 `moves(G)`
- **預期輸出**：400 `INVALID_COLUMN`，未新增棋步
- **必須不變**：原棋步位置、手數和結果
- **預期 Red**：回應拒絕但唯讀多出一手
- **需求依據**：FR-005、US1-5

#### BE-12 終局拒絕下一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不合資格的落子被寫入棋譜
- **前置條件**：Fixture「HTTP 空盤」，棋譜 `1,2,1,2,1,2,1`
- **輸入**：小華送 `{"operationId":O11,"gameId":G,"turnNumber":8,"columnNumber":2}`
- **觀測通道**：HTTP 回應、首次唯讀 `savedGame(R)` 與 `moves(G)`
- **預期輸出**：409 `GAME_FINISHED`，未新增棋步
- **必須不變**：原棋步位置、手數和結果
- **預期 Red**：回應拒絕但唯讀多出一手
- **需求依據**：FR-005、US1-5

#### BE-13 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止防止 橫連四 的終局裁定錯誤
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：送棋譜 `1,1,2,2,3,3,4`
- **觀測通道**：最後兩手的 HTTP 回應；`savedGame(R)`；雙方 `POST /api/online/rooms/{roomId}/sync`
- **預期輸出**：倒數第二手 `in_progress`；最後一手雙方同為 `finished`，手數 7，`result:connect_four`、`winnerMemberId` 為小明的 ID，下一手與行棋者皆為 null；保存同一判決
- **必須不變**：最後一手之前的棋步位置及 G
- **預期 Red**：最後一手還在進行中或保存了錯誤結果
- **需求依據**：FR-006、US1-6

#### BE-14 直連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止防止 直連四 的終局裁定錯誤
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：送棋譜 `1,2,1,2,1,2,1`
- **觀測通道**：最後兩手的 HTTP 回應；`savedGame(R)`；雙方 `POST /api/online/rooms/{roomId}/sync`
- **預期輸出**：倒數第二手 `in_progress`；最後一手雙方同為 `finished`，手數 7，`result:connect_four`、`winnerMemberId` 為小明的 ID，下一手與行棋者皆為 null；保存同一判決
- **必須不變**：最後一手之前的棋步位置及 G
- **預期 Red**：最後一手還在進行中或保存了錯誤結果
- **需求依據**：FR-006、US1-6

#### BE-15 右上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止防止 右上斜連四 的終局裁定錯誤
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：送棋譜 `1,7,7,3,6,3,7,4,5,5,2,5,3,3,3,5,6,6,5,7`
- **觀測通道**：最後兩手的 HTTP 回應；`savedGame(R)`；雙方 `POST /api/online/rooms/{roomId}/sync`
- **預期輸出**：倒數第二手 `in_progress`；最後一手雙方同為 `finished`，手數 20，`result:connect_four`、`winnerMemberId` 為小華的 ID，下一手與行棋者皆為 null；保存同一判決
- **必須不變**：最後一手之前的棋步位置及 G
- **預期 Red**：最後一手還在進行中或保存了錯誤結果
- **需求依據**：FR-006、US1-6

#### BE-16 右下斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止防止 右下斜連四 的終局裁定錯誤
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：送棋譜 `5,7,5,4,6,5,3,6,5,1,3,4,5,6,4,4`
- **觀測通道**：最後兩手的 HTTP 回應；`savedGame(R)`；雙方 `POST /api/online/rooms/{roomId}/sync`
- **預期輸出**：倒數第二手 `in_progress`；最後一手雙方同為 `finished`，手數 16，`result:connect_four`、`winnerMemberId` 為小華的 ID，下一手與行棋者皆為 null；保存同一判決
- **必須不變**：最後一手之前的棋步位置及 G
- **預期 Red**：最後一手還在進行中或保存了錯誤結果
- **需求依據**：FR-006、US1-6

#### BE-17 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止防止 滿盤無連四 的終局裁定錯誤
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：送棋譜 `1,5,2,7,6,3,3,1,1,5,5,7,3,4,4,4,7,4,4,6,1,2,7,3,2,7,5,4,7,6,6,1,3,6,1,5,3,5,6,2,2,2`
- **觀測通道**：最後兩手的 HTTP 回應；`savedGame(R)`；雙方 `POST /api/online/rooms/{roomId}/sync`
- **預期輸出**：倒數第二手 `in_progress`；最後一手雙方同為 `finished`，手數 42，`result:draw`、`winnerMemberId` 為 null，下一手與行棋者皆為 null；保存同一判決
- **必須不變**：最後一手之前的棋步位置及 G
- **預期 Red**：最後一手還在進行中或保存了錯誤結果
- **需求依據**：FR-006、US1-6

#### BE-18 滿盤最後一手連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止防止 滿盤最後一手連四 的終局裁定錯誤
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：送棋譜 `4,7,3,2,3,5,6,2,4,1,1,6,3,4,7,1,2,3,2,1,3,1,6,6,2,2,1,6,7,4,6,3,5,4,5,7,7,7,5,5,5,4`
- **觀測通道**：最後兩手的 HTTP 回應；`savedGame(R)`；雙方 `POST /api/online/rooms/{roomId}/sync`
- **預期輸出**：倒數第二手 `in_progress`；最後一手雙方同為 `finished`，手數 42，`result:connect_four`、`winnerMemberId` 為小華的 ID，下一手與行棋者皆為 null；保存同一判決
- **必須不變**：最後一手之前的棋步位置及 G
- **預期 Red**：最後一手還在進行中或保存了錯誤結果
- **需求依據**：FR-006、US1-6

#### BE-19 等候房離開後清除準備並釋位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止新人補位後沿用原準備
- **前置條件**：Fixture「HTTP 雙席房」，小明以 O3 準備
- **輸入**：小華送 `{"operationId":O11}` 離開，以同一請求重送；小美用 `{"operationId":O12,"code":C,"nickname":"小美"}` 加入
- **觀測通道**：HTTP 回應、`members(R)`
- **預期輸出**：離開 200、重送同收據且 `room:null`；小美加入 201；房內只有小明和小美，準備皆 false，未開局
- **必須不變**：R、C、小明原席
- **預期 Red**：讀回小明仍準備
- **需求依據**：FR-007、FR-016、US1-7

#### BE-20 空房舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止關閉的房碼仍能取得座位
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小明送 `{"operationId":O11}` 離開；小美以 `{"operationId":O12,"code":C,"nickname":"小美"}` 加入
- **觀測通道**：HTTP 回應、`members(R)`
- **預期輸出**：離開成功；舊碼 404 `ROOM_NOT_FOUND`，沒有存入新座位
- **必須不變**：無，原席位按需求釋出
- **預期 Red**：小美收到 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-21 同一操作識別不可改用不同請求

- **類型**：TDD Slice
- **介面／seam**：B1、B2／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止同憑證改用相同操作識別仍執行
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：小明以 O5 改欄位值為 2，送 `{"operationId":O5,"gameId":G,"turnNumber":1,"columnNumber":2}`；獨立重建時以 O5 送準備
- **觀測通道**：HTTP 回應及 `moves(G)`
- **預期輸出**：409 `OPERATION_CONFLICT`
- **必須不變**：只有原第 1 手第 1 欄
- **預期 Red**：第二次命令取代原棋步
- **需求依據**：FR-016

#### BE-22 原憑證以外的身分無狀態讀權

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止持房碼的訪客可讀到原座位
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：小美用原本未入房的 Bearer 同步 R，再以 `{"operationId":O11,"code":C,"nickname":"小華"}` 加入
- **觀測通道**：HTTP 回應
- **預期輸出**：同步 403 `ROOM_FORBIDDEN` 且不含房內資料；加入拒絕
- **必須不變**：既有兩席
- **預期 Red**：回傳小華席位或房間快照
- **需求依據**：FR-011、FR-016、US2-3

#### FW-01 獨立雙頁從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、等候座位、棋盤
- **意圖**：防止防止雙方無法在同一棋局完成七手驗收
- **前置條件**：環境段「服務」、「先手」
- **輸入**：
  1. 小明在第一個新頁選「線上雙人」，輸入「小明」，按「建立房間」。
  2. 小華在獨立新頁輸入「小華」與小明畫面的房碼，按「加入房間」。
  3. 小明按「準備」，小華再按「準備」。
  4. 小明點第 1 欄；記錄落子成功確認時間，再記錄對手看到新盤及回合的時間。
  5. 小華、小明依序交替選 `2,1,2,1,2,1`，每步等候該手確認。
- **觀測通道**：兩頁房間、棋盤、結果及時間；第 1 手成功 HTTP 回應與對手畫面狀態的同一單調時計
- **預期輸出**：
  1. 第一頁顯示可分享房碼及「等待朋友加入」。
  2. 兩頁顯示同一房碼與小明、小華的各自原席。
  3. 兩頁看到同一局空盤，小明看到「輪到你了」，小華看到「等待對手落子」。
  4. 雙方看到第 1 手底列紅棋與小華回合；小明各欄停用，小華可選；對手畫面在成功確認後 2 秒內到達新狀態。
  5. 兩頁手數 7，欄 1 底部連 4 顆紅棋、欄 2 底部連 3 顆黃棋，各顯示「小明獲勝」且鎖盤。
- **必須不變**：入房後原房碼與原席位
- **預期 Red**：第 7 手雙方顯示不同終局
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FW-02 晚到的舊回應無法回退畫面

- **類型**：TDD Slice
- **介面／seam**：F2／兩頁棋盤與同步回應
- **意圖**：防止低版本回應回退已確認盤面
- **前置條件**：Fixture「瀏覽器雙席空盤」
- **輸入**：保留小華頁落子前的真實同步回應；小明點第 1 欄；小華先收到新版，後交付原先保留的舊版
- **觀測通道**：小華頁面的棋盤、手數與欄按鈕；以兩份同房回應確認 revision 順序
- **預期輸出**：晚到後保持 1 手與「輪到你了」，第 1 欄底部紅棋仍在
- **必須不變**：收到新版時的所有盤格與欄可用狀態
- **預期 Red**：畫面回到空棋盤或小華欄按鈕停用
- **需求依據**：FR-004、US1-4

#### FW-03 入房拒絕顯示對應原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止入房受拒時未告知原因
- **前置條件**：Fixture「瀏覽器雙席等候」；另以 HTTP 單席房由小明離房取得舊碼
- **輸入**：各用小美的新頁輸入「小美」，提交雙席等候房的真實 C 及關閉房的舊碼
- **觀測通道**：表單與原房兩頁
- **預期輸出**：依資料顯示「房間已滿」與「找不到房間，或房碼已失效」
- **必須不變**：原雙席身分及舊房碼無效
- **預期 Red**：表單無拒絕原因
- **需求依據**：FR-002、US1-2

#### FW-04 兩種既有模式皆可繼續落子

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口整合破壞既有模式的落子
- **前置條件**：環境段「服務」，首頁模式選單
- **輸入**：獨立開啟「同機雙人」後選第 1、2 欄；另開「人機對戰」後選第 1 欄並觀察電腦行棋
- **觀測通道**：兩個模式的棋盤、下一回合及輸入狀態
- **預期輸出**：同機兩顆棋在各欄底部並紅黃輪替；人機先確認玩家棋，在電腦回合停用玩家輸入，完成有效回合後恢復
- **必須不變**：無，兩模式的棋局於本案建立
- **預期 Red**：既有模式正常進入但無法完成走棋
- **需求依據**：FR-017、US1-8

#### FW-05 線上盤面使用指定視覺與操作

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上房間失去指定棋盤外觀或操作辨識
- **前置條件**：Fixture「瀏覽器雙席空盤」
- **輸入**：小明與小華各用鍵盤操作欄按鈕在第 1、2 欄落子
- **觀測通道**：計算後的背景、棋色與字族，座位及盤面的可讀文字
- **預期輸出**：背景 #0B1630，紅棋 #F76472，黃棋 #FFD15C；字族為 `system-ui, -apple-system, BlinkMacSystemFont, sans-serif`；座位及棋色有文字名稱，欄按鈕可聚焦完成落子
- **必須不變**：房間與座位
- **預期 Red**：盤面缺指定棋色，或鍵盤不能選欄
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FW-06 驗證

#### DB-03 原身分同步保存最後在線

- **類型**：TDD Slice
- **介面／seam**：D3／`sync`、`members`
- **意圖**：防止同步未續期原座位
- **前置條件**：Fixture「Store 一手棋」；T 時雙方同步
- **輸入**：小明 `sync(R, 小明雜湊, Clock=T+4.999)`
- **觀測通道**：回傳與首次唯讀 `members(R)`
- **預期輸出**：小明最後在線為 T+4.999
- **必須不變**：小華最後在線仍為 T；棋步及席位相同
- **預期 Red**：兩席時間都變更或小明仍為 T
- **需求依據**：FR-010、FR-015

#### DB-04 被拒落子直接提交對手逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore` `play`、`savedGame`、`members`
- **意圖**：防止落子遭拒卻漏存已生效的裁定
- **前置條件**：Fixture「首位在線」，未啟 HTTP／排程；T+29 首次唯讀 `savedGame(R)` 得 `in_progress`
- **輸入**：小華（本來輪到她）`play(R, 小華雜湊, O11, 摘要, G, 2, 2, T+30)`
- **觀測通道**：命令回傳或拒絕；結束後第一個業務觀測為另連線 `savedGame(R)`，再 `members(R)`；中間無同步及定時評估
- **預期輸出**：拒絕，第 2 手未寫；首讀 `timeout`、勝方小明
- **必須不變**：兩席最後在線依序 T+29 與 T；棋譜仍只有第 1 手
- **預期 Red**：呼叫拒絕且原棋譜不變，但首讀仍是 `in_progress`
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-05 仍有效的當前玩家落子亦須提交逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore` `play`、`savedGame`、`members`
- **意圖**：防止仍有效的當前玩家落子先寫棋步才評估期限
- **前置條件**：Fixture「Store 一手棋」，小華 T+29 `sync`，小明最後 T；T+29 先驗唯讀結果仍進行中
- **輸入**：小華 `play(R, 小華雜湊, O11, 摘要, G, 2, 2, T+30)`
- **觀測通道**：拒絕後第一個業務觀測為另連線 `savedGame(R)`，再 `members(R)`；中間無同步及評估
- **預期輸出**：第 2 手被拒，首讀 `timeout`、勝方小華
- **必須不變**：最後在線小華 T+29、小明 T；原棋步
- **預期 Red**：讀到第 2 手，或首讀仍為進行中
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-06 到期的離房不得改成認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore` `leave`、`savedGame`、`members`
- **意圖**：防止期限已到的離房把應有的逾時判為認輸
- **前置條件**：Fixture「首位在線」，T+29 首讀結果仍進行中
- **輸入**：小華 `leave(R, 小華雜湊, O11, 摘要, Clock=T+30)`
- **觀測通道**：命令結果；首讀 `savedGame(R)`、再讀 `members(R)`，中間無同步及評估
- **預期輸出**：離房遭拒；首讀 `timeout`、勝方小明
- **必須不變**：原棋步及兩席最後在線
- **預期 Red**：拒絕但首讀仍進行中，或判為 `resignation`
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### DB-07 仍在線者離房前先確認已生效的勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore` `leave`、`savedGame`
- **意圖**：防止仍在線者離房覆蓋已生效的逾時勝負
- **前置條件**：Fixture「首位在線」，T+29 首讀結果仍進行中
- **輸入**：小明 `leave(R, 小明雜湊, O11, 摘要, Clock=T+30)`
- **觀測通道**：命令結果；首讀 `savedGame(R)`，中間無同步及評估
- **預期輸出**：離房只釋原席；首讀 `timeout`、勝方小明
- **必須不變**：原棋步
- **預期 Red**：首讀變 `resignation`，且小華成為勝方
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-08 一席到期、對手仍離線時等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore` `play`、`sync`、`savedGame`、`members`
- **意圖**：防止尚未返回的對手被誤判成在線勝方
- **前置條件**：Fixture「兩席錯開」，無排程
- **輸入**：分別重建後由小華（已到期、原輪次）以 T+30 送 `play(R, 原雜湊, O11, 摘要, G, 2, 2, T+30)`，以及由小華以 T+30 送 `sync(R, 原雜湊, Clock)`
- **觀測通道**：命令返回；首讀 `savedGame(R)`、`members(R)`
- **預期輸出**：落子拒絕；同步仍呈等待；兩種首讀都為 `in_progress`、無勝方
- **必須不變**：原棋步及兩席最後在線 T、T+10
- **預期 Red**：已判小明獲勝或小華時間被續期
- **需求依據**：FR-009、FR-010、US2-4

#### DB-09 兩席到期由定時評估提交作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore` `assessRooms`、`savedGame`、`members`
- **意圖**：防止定時評估未提交雙逾時的終局
- **前置條件**：Fixture「兩席錯開」，無 HTTP
- **輸入**：T+39.999 呼叫 `assessRooms(Clock)` 後唯讀；T+40 呼叫一次同操作，立即另連線唯讀；T+41 再評估
- **觀測通道**：每次評估後先 `savedGame(R)`，再 `members(R)`；無同步
- **預期輸出**：T+39.999 結果仍 `in_progress`；T+40 首讀 `void`、勝方為 null；T+41 保持 `void`
- **必須不變**：棋步及最後在線 T、T+10
- **預期 Red**：T+40 首次唯讀仍進行中
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 僅尚有資格的原身分可返回並完成裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore` `sync`、`savedGame`、`members`
- **意圖**：防止在期限內返回的唯一合格席位沒有即時獲勝
- **前置條件**：Fixture「兩席錯開」，T+30 前先確認原結果
- **輸入**：T+39.999 小明 `sync(R, 小明雜湊, Clock)`；首讀後 T+40 小華 `sync(R, 小華雜湊, Clock)`
- **觀測通道**：各同步回傳，緊接各自首次 `savedGame(R)` 與 `members(R)`，無排程
- **預期輸出**：小明回傳並保存 `timeout`、小明勝；小華讀到同結果、未恢復操作資格
- **必須不變**：棋步及小華最後在線 T；首次確認裁定不被第二次改寫
- **預期 Red**：小明的第一次唯讀仍是進行中
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-11 兩席皆到期時落子拒絕亦保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore` `play`、`savedGame`、`members`
- **意圖**：防止拒絕到期落子後把作廢留待後續處理
- **前置條件**：Fixture「兩席錯開」，原結果進行中
- **輸入**：T+40 小華 `play(R, 小華雜湊, O11, 摘要, G, 2, 2, T+40)`
- **觀測通道**：命令結束後立即另連線 `savedGame(R)`、`members(R)`
- **預期輸出**：拒絕；首讀 `void`、勝方 null
- **必須不變**：原棋步及最後在線 T、T+10
- **預期 Red**：收到拒絕但首讀仍進行中
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### BE-23 5 秒才暫停行棋

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止存在 5 秒門檻的邊界偏差
- **前置條件**：Fixture「HTTP 雙席在線」；每個時間配置獨立重建；小華在 T+4 同步，小明最後 T
- **輸入**：小華在 T+4.999、T+5、T+5.001 分別送 `{"operationId":O11,"gameId":G,"turnNumber":2,"columnNumber":2}`
- **觀測通道**：HTTP 回應；首次 `savedGame(R)`；後續小華同步觀察畫面所需快照
- **預期輸出**：門檻前接受第 2 手；門檻及後一毫秒 409 `GAME_PAUSED`、快照 `paused`，仍為第 1 手且 `in_progress`
- **必須不變**：門檻及之後棋步、手數不變
- **預期 Red**：剛到 5 秒仍接受落子
- **需求依據**：FR-005、FR-009、US2-2

#### BE-24 進行中原席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止主動離房未裁定對手獲勝
- **前置條件**：Fixture「HTTP 雙席在線」
- **輸入**：T+1 小明 `{"operationId":O11}` 離開，重送同請求；小華同步
- **觀測通道**：離開回應與小華快照
- **預期輸出**：首個離房成功，重送原收據；小華看到 `finished`、`resignation`、自己獲勝，下一手及行棋者為 null
- **必須不變**：棋盤與手數 1
- **預期 Red**：小華快照未鎖定
- **需求依據**：FR-008、FR-016、US2-1

#### BE-25 HTTP 保留到期操作與裁定的整合行為

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止到期請求沒有在要返回的 HTTP 狀態反映正確裁定
- **前置條件**：Fixture「HTTP 雙席在線」；T+29 小華同步，小明最後 T；落子子案改用小華先手、她在第 1 欄走首手，固定小明是原本第 2 手玩家；各子案獨立重建
- **輸入**：小明於 T+30 分別以原 Bearer 送 `{"operationId":O11,"gameId":G,"turnNumber":2,"columnNumber":2}`、送 `{"operationId":O11}` 離開、或同步
- **觀測通道**：HTTP 回應；先唯讀 `savedGame(R)` 與 `members(R)`，再由另一席同步取畫面狀態
- **預期輸出**：落子及離開回 403 `RECONNECT_EXPIRED`；同步 200 且 `canAct:false`；三案首讀與後續快照均為 `timeout` 且勝方是另一席
- **必須不變**：棋譜及到期者的最後在線時間
- **預期 Red**：到期身分操作成功或快照使其重新擁有操作權
- **需求依據**：FR-010、FR-011、US2-4

#### FW-06 隔離一頁後以原頁返回或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3／棋盤、原頁重整、到期提示
- **意圖**：防止斷線後原頁無法取得規格要求的續局結果
- **前置條件**：Fixture「瀏覽器一手棋」，於 T 確認兩頁在線；各分支用新棋局
- **輸入**：
  1. 隔離小華連線；小明保持連線，到 T+5 後讓小明收到一次同步。
  2. 續局分支於 T+29.999 恢復小華連線並原頁重整，先讓其同步送達。
  3. 逾期分支維持小華離線至 T+30，讓在線小明收到確認；小華到 T+30.001 再恢復並重整。
- **觀測通道**：兩頁畫面及原 Bearer 同步回應
- **預期輸出**：
  1. 小明看到「等待重連」，原棋留在第 1 欄，所有欄停用。
  2. 兩頁回到原房原席、第 1 手紅棋盤，小華可落第 2 手且看到「輪到你了」。
  3. 小明顯示逾時獲勝、小華看到相同勝方，兩頁鎖盤；到期返回讀取原裁定。
- **必須不變**：房號、棋步、原座位身分
- **預期 Red**：小華期限內重整被分配新席
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3、US2-4

#### FW-07 對局中離開提示與鎖盤

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止主動離開後對手仍能落子
- **前置條件**：Fixture「瀏覽器一手棋」
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華頁的結果和欄按鈕
- **預期輸出**：顯示「小華獲勝。小明已認輸」且鎖盤
- **必須不變**：第 1 手仍保留
- **預期 Red**：計入離開後仍可落子
- **需求依據**：FR-008、US2-1

#### FW-08 服務重啟保留原盤與原席

- **類型**：TDD Slice
- **介面／seam**：F3、B3／原頁重整與同步
- **意圖**：防止服務重啟後未恢復已確認棋局
- **前置條件**：Fixture「瀏覽器一手棋」；T 時兩位在線
- **輸入**：T+1 停止 HTTP，保留同一 MySQL；T+4 啟動服務，兩人各於原頁重整並同步
- **觀測通道**：兩頁與兩個同步回應
- **預期輸出**：同房、各自原席、同 G、手數 1、盤及小華回合；結果為進行中
- **必須不變**：原已確認棋步與原席身分
- **預期 Red**：重啟後為空盤
- **需求依據**：FR-011、FR-015、US2-3

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FW-09 驗證

#### BE-26 合法訊息依送出順序保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止兩名成員讀到不同的訊息順序
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：小明送 `{"operationId":O6,"messageText":"你好"}`，確認後小華送 `{"operationId":O7,"messageText":"下一手"}`；兩席各讀取一次
- **觀測通道**：POST 回應、兩份 GET 清單、首個 `savedGame(R)`；其後兩席同步
- **預期輸出**：200，兩份清單恰好為 `(1,小明,你好)`、`(2,小華,下一手)` 且發訊者 ID 相符
- **必須不變**：棋盤、1 手、進行中結果、小華回合
- **預期 Red**：小華先看到序號 2 或只收到自己的訊息
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-27 房外不能讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外房碼持有者讀到聊天內容
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：有 C 的小美以非成員 Bearer GET R 的訊息
- **觀測通道**：小美回應及小明的 GET 回應
- **預期輸出**：小美 403 `ROOM_FORBIDDEN`，無任何房內訊息；小明仍可讀到原一則
- **必須不變**：原清單及順序
- **預期 Red**：小美得到小明的訊息
- **需求依據**：FR-013、SC-005、US3-2

#### BE-28 房外不能寫入訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外傳送被寫入
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小美送 `{"operationId":O11,"messageText":"房外測試"}`
- **觀測通道**：小美回應；小明立即 GET
- **預期輸出**：403 `ROOM_FORBIDDEN`，回應無房內訊息
- **必須不變**：原清單只有序號 1
- **預期 Red**：回應被拒但小明讀到第二則
- **需求依據**：FR-013、FR-016、US3-2

#### BE-29 純空白不得寫入

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白被當成合法訊息
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小華送 `{"operationId":O11,"messageText":"  "}`
- **觀測通道**：POST 與立刻 GET
- **預期輸出**：400 `MESSAGE_BLANK`
- **必須不變**：原有序號 1 與內容
- **預期 Red**：GET 多出空白訊息
- **需求依據**：FR-013、US3-2

#### BE-30 訊息上限依 Unicode 碼位

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止把 100 碼位界線或計數單位算錯
- **前置條件**：Fixture「HTTP 一則訊息」，各筆數用獨立房
- **輸入**：小華送 `{"operationId":O11,"messageText":文字}`，文字為重複 99、100、101 次的「😀」；另以 1 個同字驗最小合法值
- **觀測通道**：POST 與立刻 GET
- **預期輸出**：1、99、100 均成功並原樣新增一則序號 2；101 回 400 `MESSAGE_TOO_LONG` 且只留原訊息
- **必須不變**：原序號 1 與內容
- **預期 Red**：100 個表情就收到超長拒絕
- **需求依據**：FR-012、FR-013、US3-2

#### BE-31 遺失回應後重送只保留一次訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天重送同一操作新增兩則
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小華並送兩份 `{"operationId":O11,"messageText":"收到"}`，遺失一份回應後重送相同請求
- **觀測通道**：POST 收據與另一次 GET
- **預期輸出**：成功收據相同，只有第 2 序號一則「收到」
- **必須不變**：原序號 1
- **預期 Red**：GET 出現兩則「收到」
- **需求依據**：FR-012、FR-016

#### BE-32 重啟讀回原房結果與聊天

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D4／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟後已確認訊息或結果遺失
- **前置條件**：Fixture「HTTP 一則訊息」；小華以 O7 發「下一手」；小明以 O11 主動離開以保存小華勝利
- **輸入**：停止服務，T+4 連同一 MySQL 重啟；小華以原憑證同步及讀取訊息
- **觀測通道**：同步、GET、`savedGame(R)`
- **預期輸出**：小華原席、同一 G、保留第 1 手與 `resignation` 勝方小華；GET 順序固定為小明「你好」、小華「下一手」
- **必須不變**：重啟前已確認的棋步、勝方與兩則訊息
- **預期 Red**：重啟後清單空白
- **需求依據**：FR-011、FR-015、US3-1

#### BE-33 到期聊天遵守裁定且不續期

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天替已到期席位續期
- **前置條件**：Fixture「HTTP 雙席在線」；小明先發 `{"operationId":O6,"messageText":"你好"}`；T+29 小明同步，小華最後 T
- **輸入**：T+30 小華送 `{"operationId":O11,"messageText":"逾期"}`
- **觀測通道**：POST 回應後先 `savedGame(R)`、`members(R)`，再由小明 GET 與同步
- **預期輸出**：403 `RECONNECT_EXPIRED`；首讀 `timeout` 且小明勝，後續快照一致
- **必須不變**：原棋譜、原訊息順序及小華最後在線 T
- **預期 Red**：聊天請求延長小華期限或寫入「逾期」
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-34 未到期的聊天也反映對手到期

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止成功聊天延長在線期限
- **前置條件**：Fixture「HTTP 雙席在線」；T+29 小明同步，小華最後 T
- **輸入**：T+30 小明送 `{"operationId":O11,"messageText":"你好"}`
- **觀測通道**：POST 回應、立即 `savedGame(R)`、`members(R)`、GET
- **預期輸出**：訊息成功，回應房間及首讀為 `timeout` 且小明勝；GET 恰好一則小明「你好」
- **必須不變**：原棋譜及兩席最後在線 T+29、T
- **預期 Red**：聊天成功但小明的最後在線從 T+29 變成 T+30
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-35 重連同時保留已確認棋步和訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重連遺失最後確認的訊息及房內位置
- **前置條件**：Fixture「HTTP 一則訊息」；T 時兩席同步，小明於 T+29 再同步
- **輸入**：T+29.999 小華以原 Bearer 同步後讀取訊息
- **觀測通道**：小華同步、GET 及原先棋局快照
- **預期輸出**：小華回原 R、原席及 G，棋盤第 1 手後輪到小華，GET 仍只有原序號 1 小明「你好」
- **必須不變**：已確認房間、席位、棋步、訊息
- **預期 Red**：同步回新座位或空訊息清單
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### FW-09 兩頁交換訊息並由原頁恢復順序

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天輸入、清單、原頁重整
- **意圖**：防止兩位成員的聊天順序在原頁重整後失真
- **前置條件**：Fixture「瀏覽器一手棋」；小美另開獨立新頁，持同一房碼
- **輸入**：
  1. 小明送「你好」，小華看到後送 `<b>將軍</b>`。
  2. 小華在期限內重整同一頁。
  3. 小美在第三頁以原房碼嘗試加入並讀取該房訊息。
- **觀測通道**：兩席聊天清單、棋盤及小美頁；小美的房外 GET 回應
- **預期輸出**：
  1. 雙方清單恰好依序為小明「你好」與小華原字串 `<b>將軍</b>`，清單無由此建立的粗體元素。
  2. 小華原席和盤面恢復，雙方仍見原順序及內容。
  3. 小美沒有房內清單，房外 GET 拒絕且回應無訊息。
- **必須不變**：各步保持盤格、手數 1 及小華回合
- **預期 Red**：重整後順序顛倒或出現標記產生的粗體元素
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-005、US3-1、US3-2、US3-3

#### FW-10 聊天驗證提示出現在輸入區

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入及清單
- **意圖**：防止聊天無效輸入未提供可理解提示
- **前置條件**：Fixture「瀏覽器一手棋」；小明先成功送「你好」
- **輸入**：小華以各自獨立資料送兩個空格、101 個「好」
- **觀測通道**：輸入區及兩頁聊天清單
- **預期輸出**：依輸入顯示「請輸入訊息」、「訊息最多 100 字」，草稿保持原輸入
- **必須不變**：訊息清單只有小明「你好」
- **預期 Red**：無錯誤提示
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁面同步 ≤ 2 秒 | Acceptance Journey 斷言 | FW-01 | 規格採單次成功確認後的固定上限，無統計門檻 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FW-01 |
| FR-002 | US1 | BE-02、BE-03、BE-20、FW-03 |
| FR-003 | US1 | DB-02、BE-04、FW-01 |
| FR-004 | US1 | BE-05、BE-06、FW-01、FW-02 |
| FR-005 | US1、US2 | DB-02、BE-05、BE-08、BE-09、BE-10、BE-11、BE-12、DB-04、DB-05、DB-11、BE-23 |
| FR-006 | US1 | BE-13、BE-14、BE-15、BE-16、BE-17、BE-18、FW-01 |
| FR-007 | US1 | BE-19、BE-20 |
| FR-008 | US2 | DB-06、DB-07、BE-24、FW-07 |
| FR-009 | US2 | DB-08、BE-23、FW-06 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、BE-25、FW-06、BE-33、BE-34、BE-35 |
| FR-011 | US1、US2、US3 | BE-22、DB-10、BE-25、FW-06、FW-08、BE-32、BE-35 |
| FR-012 | US3 | BE-26、BE-30、BE-31、BE-33、BE-34、FW-09 |
| FR-013 | US3 | BE-27、BE-28、BE-29、BE-30、FW-09、FW-10 |
| FR-014 | US3 | FW-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-06、DB-03、DB-04、DB-05、DB-06、DB-09、DB-10、DB-11、FW-08、BE-26、BE-32、BE-33、BE-34、BE-35、FW-09 |
| FR-016 | US1、US2、US3 | DB-01、BE-02、BE-04、BE-07、BE-19、BE-21、BE-22、DB-07、DB-09、BE-24、BE-28、BE-31 |
| FR-017 | US1 | FW-04 |
| FR-018 | US1 | FW-05 |
| NFR-001 | US1 | FW-01 |
| SC-001 | US1 | FW-01 |
| SC-002 | US1 | FW-01 |
| SC-003 | US1 | BE-07 |
| SC-004 | US3 | BE-35 |
| SC-005 | US3 | BE-26、BE-27、FW-09 |

- FR-005、FR-007、FR-016、SC-003 的內容及保存完整性由後端組驗證，畫面組驗證可見行棋與拒絕行為，避免用 UI 是否回復正常推定交易正確。FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 由畫面組擔任主驗，HTTP 可回傳資料而無法證明 DOM、模式或對手可見時點。SC-004 在 BE-35 用同一快照及訊息清單比對重連前後，畫面恢復由 FW-06、FW-08 驗證。

## 風險與未涵蓋

- **逾時裁定的語意與首次讀取**：`spec.md` FR-005、FR-010 及 OpenAPI info、playMove 規定遭拒的落子不改棋步，但同一操作仍須在回應前提交已生效的裁定。待命、對手在線勝、兩席作廢由原在線時間翻轉，只有同步可續期。DB-04～DB-11 固定原身分、當前手數、同一房與精確時點。首次取證使用獨立連線的 `savedGame`／`members`；`moves` 可補查棋步，獨自不能證明勝方。先做 HTTP 同步會寫入在線或裁定，會掩蓋漏寫。
- **候選邊界與寫入者**：行棋、離開與同步各有 HTTP（保留 BE-23～BE-25、FW-06～FW-08）、`OnlineRoomService.play/leave/sync`（相同業務入口的候選，但宣告未證實可單獨建立並接真資料庫而不載入排程）及同操作的 `OnlineRoomStore.play/leave/sync`（原席雜湊、Clock 或 Instant、真 MySQL，依測試環境建構子可只啟資料庫）。DB-04、DB-05、DB-11 用 Store 行棋取證到期當前玩家、仍有效當前玩家、雙到期。DB-06、DB-07 分別用 Store 離開驗到期者與仍在線者的不同效果。DB-08、DB-10 用 Store 同步驗已到期者只能讀及符合資格者返回，DB-09 直接觸發 Store 定時評估驗證該寫入者的保存。每個邊界均保留 API 整合；Store 無法證明 Bearer 到雜湊映射、HTTP 例外狀態及排程接線。
- **其他候選**：`OnlineRoom.evaluate/checkIn` 可比對計算與同步規則，`play/resign/finish` 可改記憶體棋局，皆不含正式交易及原憑證驗證。 `OnlineRoomStore.addMove/createGame` 缺同一業務命令的資格檢查。定時入口 `OnlinePresenceScheduler` 可令 `assessRooms` 先寫；其他席位的同步、落子、離開及傳訊也可能先處理期限。這些寫入者都從 Store 歸因案例中排除。畫面和 HTTP 整合即使看到正確結果，也仍可能是背景評估先提交。
- **聊天逾時寫入歸因**：BE-33、BE-34 保留到期發訊者及仍在線發訊者的同房 HTTP 結果、原棋步、最後在線與訊息保存觀察，首讀用唯讀 Store 查詢。`GET /api/online/rooms/{roomId}/messages` 只讀訊息；兩種同步及定時評估都可能先提交。技術研究與參考宣告未提供等價聊天 service/store 公開入口，也未證實 HTTP 可獨立停用排程或取得寫入者證據。現有 HTTP 驗證不能證明是送訊本身在回應前提交裁定；離線但仍具資格、兩人同時到期的聊天提交歸因同樣未涵蓋。
- **未驗證能力**：研究中的實際 Clock 接線、排程控制與真應用啟動尚未執行驗證；測試計畫不宣稱環境已啟用。交易在寫棋步與收據之間故障的直接注入點、排程存取失敗後的回滾與自主下一次重試順序亦未見公開控制，不能用正常重啟或重送代替。HTTP 通用錯誤 `message` 只斷言可理解提示；確切畫面文字依 UI。既有人機策略只有宣告及 UI 規格，FW-04 覆蓋入口和有效輪替，策略細節未涵蓋。
