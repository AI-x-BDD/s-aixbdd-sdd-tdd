# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`「系統介面盤點」、`techstack.md`、`research.md` §1–4、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。依 `spec.md` 的 Out of Scope，首版沒有這些行為。
  - NFR-001 依指定本機雙頁環境量測。跨網路、背景分頁與實際服務容量不在門檻範圍。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建房、開局及落子供其他故事建立測試前提 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已落一手的房間建立時間窗及續局前提 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用已驗證的房間、對局與到期機制檢查聊天權限和保存 |

- US1 建立房間及對局，US2 驗證在線期限，US3 再用期限驗證發訊、收據及快照讀取。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3 O1、O3、O5、§4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3 O2、§4、§5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3、§4、§5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4、§4、§5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom、info.description；`data/data-model.dbml` D3 | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages、Message | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D1 房間、席位與收據約束 | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D2 每房一局、棋步及終局 | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D3 席位在線時間 | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D4 訊息主鍵與順序 | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 公開規則；Spring Boot Test HTTP 接線；Testcontainers MySQL 8.4 交易與重啟 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 雙頁接完整服務 | `npm --prefix connect-four/frontend run test:e2e` |

- API 欄位及錯誤以 OpenAPI 為準。參考 Java 宣告只用於判斷公開邊界及可觀測能力。D4 尚無可確認的公開 Store 訊息方法，依 B4 的唯讀清單與重啟驗證保存。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| `OnlineRoomStore.createRoom`、`members` | D1、D3 | US1、US2 | 首次寫入後的席位、準備、最後在線是否保存 | HTTP 的登入憑證檢查或回應 |
| `OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame` | D2 | US1、US2 | 棋步是否提交、首個唯讀結果是否有終局 | HTTP 驗證、排程器接線 |
| `OnlineRoomStore.play`、`leave`、`sync`、`assessRooms` | D1、D2、D3、B3 | US2 | 無排程 context 下，實際房間交易是否提交裁定、錯誤操作有沒有續期；用原席 token 雜湊及同一角色條件 | Bearer 轉換、拒絕碼、受限快照及排程觸發 |
| `OnlineRoom.play`、`snapshot`、`evaluate`、`checkIn` | B2、B3 | US1、US2 | 公開領域規則可算連四及期限；前兩者直接用於連四及和局 | 評估或報到是否在拒絕回應前提交；沒有資料庫或 HTTP |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | US1 | 准入、雙席準備、操作收據、接線 | 角色操作提示 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | US1、US2 | 行棋授權、手數、錯誤碼及重播 | 對手看到的畫面延遲 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | US1、US2、US3 | 原身分、續期、等待與裁定、離席及快照 | 完整服務下缺乏寫入來源時，無法辨別是命令還是排程先保存裁定 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`（B4 實作後） | B4、D4 | US3 | 權限、排序、收據與重啟後的已確認資料 | DOM 文字呈現、發訊與排程各自的寫入歸因 |

`research.md` §3 及 Store 參考摘錄證實 `members`、`moves`、`savedGame` 是唯讀。兩位玩家的 `sync` 都可寫入在線或裁定，不能先同步再用結果證明目標命令已提交。已知會另寫同一裁定的候選有 B2 落子、B3 同步／離開、B4 發訊、定時 `OnlinePresenceScheduler` → `OnlineRoomService.assessRooms()` → Store 評估路徑。Sync／leave／play 的服務宣告提供原 authorization，但建構與接線證據不完整，沒有已證實能獨立啟動的服務層入口。Store 的同名交易提供對應目標及原席雜湊，待以相同狀態、同一業務時點及首讀確認效果。 `createGame`、`addMove` 是建資料入口；領域 `evaluate`、`checkIn`、`resign`、`finish` 無保存證據。沒有用它們替代命令歸因。

### 前端畫面測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| 模式選單 → 入房 → 等候與準備 | F1 | US1 | 模式、房碼、席位與按鈕可用狀態 | 准入競爭與房鎖 |
| 棋盤欄按鈕、確認後棋盤及回合 | F2 | US1 | 手數、欄狀態、較舊回應、配色及雙頁時間 | 儲存交易寫入者 |
| 原頁斷線、重整與離房確認 | F3 | US2 | 續位、等待、勝負與停用落子 | 背景評估與命令提交的先後 |
| 房內聊天、訊息清單與房外提示 | F4 | US3 | 暱稱、順序、純文字及讀取限制 | 資料庫順序主鍵、時間裁定寫入者 |

## 測試資料與環境

### 環境

- **資料庫、時間與身分**：MySQL 8.4 容器 `connect_four_test`，啟動時套用 Flyway；每個案例與各資料組使用獨立乾淨資料庫，特別指定重啟時在同一容器保留資料。依 `research.md` §3–4，初始時間 T0 = 2026-12-13T00:00:00Z，t 表示自 T0 的秒數；控制 Clock 到指定時點。小明、小華、小美各有獨立的分頁高熵 Bearer；H明、H華分別是原憑證的雜湊。R、G、A、B 是 Store 輸入測試 UUID，尾碼分別為 000000000101、000000000102、000000000103、000000000104，其餘前綴均為 `00000000-0000-4000-8000-`。On 是同前綴加上 n 的 12 位十進位尾碼；同一操作者重播保留相同 On 和標準化後的原請求摘要。
- **時間**：一般交易於 t=0 完成；指定秒數的案例只由列明的同步續期。其他 HTTP 能力依 `research.md` §4 的重啟及 Clock 注入入口，實際啟用須在實作後核對。
- **先手**：除驗證抽籤兩組及明定其他值者，測試固定小明紅方先手。房碼、房間及席位識別只引用回應所產生的值；資料庫直接案例使用明確傳入的識別。
- **落子**：序列中第 n 個欄值依次送 `POST /api/online/rooms/{roomId}/moves`，`operationId` 用 O(10+n)，`gameId` 用本局識別，`turnNumber=n`，`columnNumber` 用該欄值，奇數手小明偶數手小華。每手確認後再送下一手；時間維持 t=0，除非個案另列。
- **獨立交易**：依 `research.md` §3–4，使用測試容器的 JDBC 連線直接建構公開 Store，不啟動 online HTTP context，因此沒有定時評估或分頁輪詢。命令返回後用獨立連線首次讀保存狀態，排除後續操作補寫。完整 HTTP 測試保留 HTTP context；參考的排程每 1000 ms 評估，固定 Clock 仍可能觸發，沒有查證可獨立停用的接線。
- **雙頁**：後端 8194、前端 5194，前景 Chromium 頁面使用獨立瀏覽器情境，同一測試服務及乾淨 DB。冷啟動後等雙頁房間狀態已載入才開始量時。
- **計時**：本機無額外網路延遲、不節流、不延遲同步；落子確認成功到對手頁同時顯示棋子及新回合，用同一單調時間基準記錄。每次重置後只驗明定一手的 2 秒門檻。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料庫單席房 | R、房碼 TEST01、小明 A | 依「資料庫、時間與身分」在 T0 呼叫 `createRoom(R, "TEST01", A, "小明", H明, T0)` | US1 DB-01 之後 |
| 單席房 | 小明的等待房 | 小明送 `POST /api/online/rooms`，`{"operationId":O1,"nickname":"小明"}`；保存回應房碼及識別 | US1 BE-01 之後 |
| 雙席等候 | 小明、小華未準備 | 單席房；小華送 `POST /api/online/rooms/join`，`{"operationId":O2,"code":房碼,"nickname":"小華"}` | US1 BE-02 之後 |
| 空盤 | 同房雙席，小明先手，0 手 | 雙席等候；小明、小華依序在 `POST /api/online/rooms/{roomId}/ready` 送 `{"operationId":O4}`、`{"operationId":O5}` | US1 BE-03 之後 |
| 一手棋 | 第 1 欄底格為先手，輪小華 | 空盤；小明 O11 在 `POST /api/online/rooms/{roomId}/moves` 下第 1 手第 1 欄 | US1 BE-06 之後 |
| 資料庫一手棋 | 獨立 Store 上的原房、雙席及 O11 收據 | 資料庫單席房；小華用 `joinRoom("TEST01",B,"小華",H華,O2,加入摘要,T0)`，小明和小華依序對 R 用 `ready`、各自原雜湊、O4／O5、準備摘要、T0 與 0 先手來源；保留該局識別，`play(R,H明,O11,首手摘要,棋局識別,1,1,T0)` | US1 DB-03 之後 |
| 雙頁空盤 | 小明、小華雙頁同房同局 | 雙頁依序選「線上雙人」，小明輸入「小明」按「建立房間」，小華輸入「小華」及原房碼按「加入房間」，各按「準備」 | US1 FE-01 之後 |
| 一則訊息 | 一手棋及小明序號 1 的原訊息 | 一手棋；小明在 `POST /api/online/rooms/{roomId}/messages` 送 `{"operationId":O71,"messageText":"先下這裡"}` 並保留原收據 | US3 BE-25 之後 |

- 和局欄序列：2、3、5、4、5、6、5、7、7、4、3、4、1、2、4、6、7、5、4、1、4、3、7、7、1、3、1、1、7、3、2、5、5、1、6、6、2、6、3、6、2、2。
- 滿盤連四欄序列：3、2、4、4、5、2、4、2、3、4、3、5、2、3、5、2、5、4、5、2、3、3、1、4、1、7、7、1、7、6、6、7、1、6、1、7、1、7、6、6、6、5。
- 兩序列前 41 手皆無四連。和局第 42 手後無四連；滿盤連四第 42 手為後手獲勝。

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

- `=`、「等於」、「相同」及「仍」表示欄位按型別比較，與列明的原回應或輸入前保存值逐項相等。棋步與訊息陣列按順序比較，完整收據按欄位和值比較。
- 「恰一」或「只有」驗證項數及列出的內容。空陣列是 `[]`，`null` 為 JSON null；沒有欄位表示回應中不存在該欄位。「無」後接理由時表示沒有可比對的既存狀態。
- `board[5][0]` 用零起算陣列索引，即最底列左起第一格；「底列欄 1」指同一格。時限 `≤` 含等於。

### US1 與朋友從建房玩到終局（開發順序 1）

#### DB-01 保存建房席位

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.createRoom`、`OnlineRoomStore.members`
- **意圖**：防止建房後席位沒有提交
- **前置條件**：環境「資料庫、時間與身分」
- **輸入**：`createRoom(R, "TEST01", A, "小明", H明, T0)`
- **觀測通道**：直接讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：讀到恰好一席，`id=A`、`nickname="小明"`、`ready=false`、`lastSeenAt=T0`
- **必須不變**：無，輸入前無房
- **預期 Red**：讀到 0 席
- **需求依據**：FR-001、FR-015

#### DB-02 保存棋步並重新讀取

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame`
- **意圖**：防止已保存的棋步無法重讀
- **前置條件**：Fixture「資料庫單席房」；`createGame(R, G, A, T0)`
- **輸入**：`addMove(G, 1, 2)`
- **觀測通道**：`moves(G)` 及 直接從獨立資料庫連線首次讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：新增成功，讀回恰好一手 `(G, 1, 2)`
- **必須不變**：棋局 `id=G`、`firstMemberId=A`
- **預期 Red**：新增成功但讀回 0 手
- **需求依據**：FR-015

#### DB-03 原席開局後提交一手與收據

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.joinRoom`、`ready`、`play`、`savedGame`
- **意圖**：防止正式 Store 行棋路徑回了收據卻漏存棋步
- **前置條件**：Fixture「資料庫單席房」；用 `joinRoom("TEST01",B,"小華",H華,O2,加入摘要,T0)` 加入小華，依序用 `ready` 傳 R、H明／H華、O4／O5、準備摘要、T0 與 0 先手來源；保留開局回傳的棋局識別。
- **輸入**：`play(R,H明,O11,首手摘要,棋局識別,1,1,T0)`
- **觀測通道**：命令回傳的棋步及收據；獨立連線首次 `savedGame(R)`
- **預期輸出**：回傳收據的棋步是第 1 手第 1 欄第 1 列，獨立連線讀到恰一手，首手欄號為 1。
- **必須不變**：同一棋局識別與首位成員 A。
- **預期 Red**：命令有收據，首次讀取卻仍是空棋步序列。
- **需求依據**：FR-005、FR-015、US1-4

#### BE-01 建房重送維持原房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止回應遺失後重送建房產生新房
- **前置條件**：環境「資料庫、時間與身分」
- **輸入**：小明連送兩次 `{"operationId":O1,"nickname":"小明"}`
- **觀測通道**：兩個 HTTP 回應及 直接讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：兩次 201，第二份 `receipt` 與第一份完全相同；第一次給非空 `room.code`，狀態 `waiting`，會員只有小明
- **必須不變**：第二次 `room.id`、`room.code`、小明的 `youMemberId` 同第一次
- **預期 Red**：重送回不同房間識別
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 房碼准入只分配一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止同一房碼競爭時超收席位
- **前置條件**：Fixture「單席房」
- **輸入**：小華送 `{"operationId":O2,"code":房碼,"nickname":"小華"}` 並重送；小美以 O3 和暱稱「小美」同時競爭同一空席；另以沒有競爭的單獨資料組建立 Fixture
- **觀測通道**：回應及 直接讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：只有一個不同的操作者成功，201 的 `room.id` 是原房，`youMemberId` 為新席；原勝者重送回原 201 與 `receipt`；落選者 409 `ROOM_FULL`，房內最終恰兩席
- **必須不變**：小明原席識別與暱稱
- **預期 Red**：兩個競爭者都拿到 201 和不同席位
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 第二席準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止多次準備另開一局
- **前置條件**：Fixture「雙席等候」
- **輸入**：小明送 `{"operationId":O4}`，小華以同一發送屏障並行送兩次 `{"operationId":O5}`；另用一組資料依序送以取得各階段快照；兩組先手分別固定為小明或小華
- **觀測通道**：回應及 直接從獨立資料庫連線首次讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：依序組第一席完成時 `game=null`；雙席準備後 `playing` 且 6×7 空盤、`moveCount=0`、`turnNumber=1`，兩個 O5 回原 200 與原 `receipt`；唯一棋局的先手及當前玩家等於該組指定席
- **必須不變**：房間及兩位會員識別
- **預期 Red**：重送後棋局識別改變
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 有餘席的等待房釋位

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止等待房離開後仍占席或留下準備資格
- **前置條件**：Fixture「雙席等候」；小明先送 O4 準備
- **輸入**：小華送兩次 `{"operationId":O6}`，小美用房碼送 O3 加入
- **觀測通道**：離開及加入回應，及 直接讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：離開回 200，重送原收據且 `room=null`；小美 201 補入，雙席 `ready=false`、`game=null`
- **必須不變**：房碼及小明的席位識別
- **預期 Red**：補入遭拒，或小明仍為已準備
- **需求依據**：FR-007、FR-016、US1-7

#### BE-05 最後一席離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止已關房碼仍能入房
- **前置條件**：Fixture「單席房」
- **輸入**：小明送 `{"operationId":O6}` 離開；小美用舊房碼送 `{"operationId":O3,"code":房碼,"nickname":"小美"}`
- **觀測通道**：兩個 HTTP 回應
- **預期輸出**：離開 200，加入 404 `ROOM_NOT_FOUND`
- **必須不變**：無，房間關閉是預期效果
- **預期 Red**：小美以舊房碼收到 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-06 同一手同時重送只生效一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.moves`
- **意圖**：防止同一操作重送時再新增棋步
- **前置條件**：Fixture「空盤」
- **輸入**：小明同時送兩次 `{"operationId":O11,"gameId":棋局識別,"turnNumber":1,"columnNumber":1}`
- **觀測通道**：兩個 HTTP 回應、`moves(棋局識別)`
- **預期輸出**：兩次 200 與相同 `receipt`；兩份棋局的 `board[5][0]` 為先手棋色、`moveCount=1`、`turnNumber=2`、`currentMemberId` 為小華識別；保存恰一手第 1 欄
- **必須不變**：棋局與先手識別、其餘 41 格空白
- **預期 Red**：保存兩手或任一回應重送時失敗
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-07 同步讀回已確認棋局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步讀到舊棋局
- **前置條件**：Fixture「一手棋」
- **輸入**：小明、小華各向原房同步一次，時間均為 T0
- **觀測通道**：兩個 HTTP 回應
- **預期輸出**：兩份 200 的棋局相同，僅底列第 1 欄是先手棋色，`moveCount=1`、`turnNumber=2`、`currentMemberId` 為小華
- **必須不變**：原房與雙席識別、首手與棋局識別
- **預期 Red**：小華收到 0 手
- **需求依據**：FR-004、FR-015、US1-4

#### BE-08 拒絕錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤玩家的落子改寫對局
- **前置條件**：Fixture「空盤」
- **輸入**：小華送 `{"operationId":O60,"gameId":棋局識別,"turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 回應及 直接從獨立資料庫連線首次讀 `OnlineRoomStore.savedGame(roomId)`；同時鐘同房同步快照
- **預期輸出**：409 `WRONG_TURN`
- **必須不變**：保存棋步序列及結果與輸入前相同；同步棋盤與手數相同
- **預期 Red**：讀到第 1 手
- **需求依據**：FR-005、US1-5

#### BE-09 拒絕過時手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止過時手數的落子改寫對局
- **前置條件**：Fixture「一手棋」
- **輸入**：小華送 `{"operationId":O60,"gameId":棋局識別,"turnNumber":1,"columnNumber":2}`
- **觀測通道**：HTTP 回應及 直接從獨立資料庫連線首次讀 `OnlineRoomStore.savedGame(roomId)`；同時鐘同房同步快照
- **預期輸出**：409 `STALE_TURN`
- **必須不變**：保存棋步序列及結果與輸入前相同；同步棋盤與手數相同
- **預期 Red**：讀到第 2 手
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄的落子改寫對局
- **前置條件**：Fixture「空盤」；依環境「落子」在第 3 欄下 6 手
- **輸入**：小明送 `{"operationId":O60,"gameId":棋局識別,"turnNumber":7,"columnNumber":3}`
- **觀測通道**：HTTP 回應及 直接從獨立資料庫連線首次讀 `OnlineRoomStore.savedGame(roomId)`；同時鐘同房同步快照
- **預期輸出**：409 `COLUMN_FULL`
- **必須不變**：保存棋步序列及結果與輸入前相同；同步棋盤與手數相同
- **預期 Red**：讀到第 7 手
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕越界

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界的落子改寫對局
- **前置條件**：Fixture「空盤」
- **輸入**：小明送 `{"operationId":O60,"gameId":棋局識別,"turnNumber":1,"columnNumber":8}`
- **觀測通道**：HTTP 回應及 直接從獨立資料庫連線首次讀 `OnlineRoomStore.savedGame(roomId)`；同時鐘同房同步快照
- **預期輸出**：400 `INVALID_COLUMN`
- **必須不變**：保存棋步序列及結果與輸入前相同；同步棋盤與手數相同
- **預期 Red**：讀到第 1 手
- **需求依據**：FR-005、US1-5

#### BE-12 按連四優先規則裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`OnlineRoom.play`、`OnlineRoom.snapshot`
- **意圖**：防止連四未獲勝
- **前置條件**：環境「資料庫、時間與身分」；用 `OnlineRoom(G, Side(A, red), Side(B, yellow), 欄序列前綴)` 各自重建
- **輸入**：逐組輸入最後一手 `play(A/B, 欄序列長度, 最後一欄)`；橫向 `[1,7,2,7,3,6,4]`、直向 `[1,2,1,2,1,2,1]`、兩斜向 `[1,2,2,3,7,3,3,4,7,4,6,4,4]` 與各欄用 8 減欄號的鏡射、滿盤連四序列
- **觀測通道**：`snapshot()`
- **預期輸出**：前四組 `result=connect_four`、勝方 A；滿盤連四組第 42 手 `result=connect_four`、勝方 B；各組下一位和手數欄位為 `null`
- **必須不變**：棋局識別及先手不變
- **預期 Red**：第 42 手連四被判為和局
- **需求依據**：FR-006、US1-6

#### BE-13 滿盤無連四才和局

- **類型**：TDD Slice
- **介面／seam**：B2／`OnlineRoom.play`、`OnlineRoom.snapshot`
- **意圖**：防止滿盤無連四後仍可行棋
- **前置條件**：環境「資料庫、時間與身分」；用和局序列前 41 欄建立 `OnlineRoom(G, Side(A, red), Side(B, yellow), 欄序列前綴)`
- **輸入**：`play(B, 42, 2)`
- **觀測通道**：`snapshot()`
- **預期輸出**：42 格有棋，`moveCount=42`、`result=draw`，勝方、下一位與手數欄位均為 `null`
- **必須不變**：棋局識別及先手不變
- **預期 Red**：第 42 手後結果仍為 `in_progress`
- **需求依據**：FR-006、US1-6

#### BE-14 拒絕終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後落子的落子改寫對局
- **前置條件**：Fixture「空盤」；依環境「落子」完成欄序列 1、2、1、2、1、2、1
- **輸入**：小華送 `{"operationId":O60,"gameId":棋局識別,"turnNumber":8,"columnNumber":2}`
- **觀測通道**：HTTP 回應及 直接從獨立資料庫連線首次讀 `OnlineRoomStore.savedGame(roomId)`；同時鐘同房同步快照
- **預期輸出**：409 `GAME_FINISHED`
- **必須不變**：保存棋步序列及結果與輸入前相同；同步棋盤與手數相同
- **預期 Red**：讀到第 8 手
- **需求依據**：FR-005、US1-5

#### FE-01 雙頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／模式選單到終局
- **意圖**：防止雙頁無法完成同一局線上對戰
- **前置條件**：環境「雙頁、先手」；小明、小華各自開首頁
- **輸入**：
  1. 小明選「線上雙人」，以「小明」按「建立房間」；小華以顯示房碼及「小華」按「加入房間」。
  2. 各按一次「準備」。
  3. 從先手小明開始，按欄 1、2、1、2、1、2、1，等每手雙方確認才進下一手。
- **觀測通道**：雙頁的房碼、席位、盤面、手數、回合與欄按鈕
- **預期輸出**：
  1. 同一房碼，各頁辨識自己的席位。
  2. 同一局空盤及先手；僅小明可選欄。
  3. 前 6 手雙頁手數及盤面相同，回合交替；第 7 手紅方第 1 欄底部四連，雙頁顯示「小明獲勝」並停用所有欄。
- **必須不變**：房碼與席位不變
- **預期 Red**：其中一頁仍未終局，或兩頁勝方不同
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 延遲回應不可回退

- **類型**：TDD Slice
- **介面／seam**：F2／雙頁行棋與回應排序
- **意圖**：防止晚到的舊房間畫面覆蓋新盤
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：保留小華的空盤同步回應；小明點欄 1 並讓小華先顯示第 1 手，隨即交付舊回應
- **觀測通道**：小華頁面棋盤、手數及回合
- **預期輸出**：交付後仍顯示 1 手、欄 1 底格及「輪到你了」
- **必須不變**：較新畫面的既有棋子位置
- **預期 Red**：手數退回 0 或落子按鈕停用
- **需求依據**：FR-004、US1-4

#### FE-03 同機模式可續玩

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人
- **意圖**：防止線上模式使同機輪替失效
- **前置條件**：環境「雙頁」；開首頁
- **輸入**：按「同機雙人」，依序點欄 1、2
- **觀測通道**：棋盤及紅黃輪替
- **預期輸出**：兩手分別落於欄 1、2 底格且棋色不同
- **必須不變**：無，操作前無同機棋盤
- **預期 Red**：兩手同色
- **需求依據**：FR-017、US1-8

#### FE-04 人機模式可續玩

- **類型**：TDD Slice
- **介面／seam**：F1／人機對戰
- **意圖**：防止線上模式使電腦停止回合
- **前置條件**：環境「雙頁」；開首頁
- **輸入**：按「人機對戰」後點欄 1
- **觀測通道**：玩家及電腦席位、棋盤與欄按鈕
- **預期輸出**：玩家落子後電腦走一手，電腦走棋期間停止輸入，回到玩家回合
- **必須不變**：無，操作前無人機棋盤
- **預期 Red**：電腦沒有走第二手
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤使用規格配色

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤失去指定桌遊樣式
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明點第 1 欄，小華點第 2 欄
- **觀測通道**：線上畫面計算樣式與可聚焦欄按鈕
- **預期輸出**：深藍背景 #0B1630，棋色 #F76472、#FFD15C，字體 `system-ui, -apple-system, BlinkMacSystemFont, sans-serif`，回合的可用欄可聚焦
- **必須不變**：兩席標示不變
- **預期 Red**：雙方棋子同色或欄按鈕不能聚焦
- **需求依據**：FR-018、US1-8

#### FE-06 對手一手在兩秒內出現

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙頁行棋與同步
- **意圖**：防止對手看見確認落子超過時限
- **前置條件**：Fixture「雙頁空盤」；環境「雙頁、計時」
- **輸入**：小明點第 1 欄，記錄落子成功回應完成時間及小華首次同時看見該棋與新回合的時間
- **觀測通道**：同一單調時間基準、成功回應及小華畫面
- **預期輸出**：一手差值 ≤ 2.000 秒；小華底列第 1 欄有棋、手數 1，顯示「輪到你了」
- **必須不變**：雙頁房碼與席位
- **預期 Red**：差值 > 2.000 秒或未見新回合
- **需求依據**：NFR-001、SC-002、US1-4

### US2 離線後在期限內續局（開發順序 2）

#### DB-04 定時評估提交期限已生效的唯一終局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止定時評估漏存已生效裁定
- **前置條件**：Fixture「資料庫一手棋」；資料庫無 HTTP context，依環境「獨立交易」；小明最後在線 t=0，小華於 t=28 以原席 `sync`
- **輸入**：分成兩組，在 t=30 或 t=60 單次呼叫 `assessRooms`，再於 t=65 評估一次
- **觀測通道**：首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步；每次評估各讀一次
- **預期輸出**：兩組首次均 `result=timeout`、勝方小華；第二次仍相同
- **必須不變**：原棋步、兩席最後在線時間
- **預期 Red**：t=60 首次判 `void` 或仍 `in_progress`
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-05 同步以原資格續期並提交對手的裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止同步返回漏存應有終局
- **前置條件**：Fixture「資料庫一手棋」；資料庫無 HTTP context，依環境「獨立交易」；小明最後在線 t=0、小華 t=10；t=30 小華暫離而仍可返回
- **輸入**：t=31 小華呼叫 `sync(房間識別,H華,Clock(t=31))`
- **觀測通道**：回傳值及 首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：小華最後在線 t=31；當前結果 `timeout`、勝方小華，首讀已保存
- **必須不變**：小明維持 t=0、已保存棋局識別、棋步及底列欄 1 棋子
- **預期 Red**：回傳小華勝但首次唯讀仍是 `in_progress`
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-06 到期者同步不能覆寫已生效的逾時勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止到期的原席同步使較早時點生效的逾時勝負改判
- **前置條件**：Fixture「資料庫一手棋」；環境「獨立交易」。小明最後在線 t=0，小華在 t=28 同步，之後無任何同步及評估，小華於 t=30 仍在線。
- **輸入**：t=60 小明呼叫 `sync(R,H明,Clock(t=60))`。
- **觀測通道**：命令回傳；獨立連線首次讀 `savedGame(R)`、`members(R)`。
- **預期輸出**：此讀取只取得已裁定房間；首讀保存 `result=timeout`，勝方 B。
- **必須不變**：棋步仍是第 1 欄第 1 手；小明最後在線 t=0、小華 t=28。
- **預期 Red**：同步後以觀測當下雙方皆已到期改判 `void`，或首讀仍未裁定。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 到期者落子拒絕仍提交裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止拒絕但首讀為 `in_progress`
- **前置條件**：Fixture「資料庫一手棋」；資料庫無 HTTP context，依環境「獨立交易」；小明是當前行棋者，小華於 t=28 同步；小華於 t=0 下第 2 手在欄 2；評估前 t=0 為小明最後在線
- **輸入**：`play(房間識別,H明,O64,該手摘要,棋局識別,3,1,t=30)`
- **觀測通道**：命令回傳或拒絕及 首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：拒絕落子，`timeout` 已提交，勝方小華
- **必須不變**：已保存棋局識別、棋步及底列欄 1 棋子；可讀到的最後在線維持輸入前的值
- **預期 Red**：拒絕但首讀為 `in_progress`
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-08 仍合格者落子拒絕仍提交裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止拒絕但首讀為 `in_progress`
- **前置條件**：Fixture「資料庫一手棋」；資料庫無 HTTP context，依環境「獨立交易」；小華是當前行棋者，小華於 t=28 同步；評估前 t=0 為小明最後在線
- **輸入**：`play(房間識別,H華,O64,該手摘要,棋局識別,2,2,t=30)`
- **觀測通道**：命令回傳或拒絕及 首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：拒絕落子，`timeout` 已提交，勝方小華
- **必須不變**：已保存棋局識別、棋步及底列欄 1 棋子；可讀到的最後在線維持輸入前的值
- **預期 Red**：拒絕但首讀為 `in_progress`
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-09 到期者離房拒絕仍提交裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止拒絕但首讀仍 `in_progress`
- **前置條件**：Fixture「資料庫一手棋」；資料庫無 HTTP context，依環境「獨立交易」；小華於 t=28 同步；評估前 t=0 為小明最後在線
- **輸入**：`leave(房間識別,H明,O65,離房摘要,Clock(t=30))`
- **觀測通道**：命令回傳或拒絕及 首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：拒絕離房，`timeout` 已提交，勝方小華
- **必須不變**：已保存棋局識別、棋步及底列欄 1 棋子；可讀到的最後在線維持輸入前的值
- **預期 Red**：拒絕但首讀仍 `in_progress`
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 仍合格的暫離者主動離房提交認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止被誤當同步返回而判 `timeout` 且小華勝
- **前置條件**：Fixture「資料庫一手棋」；資料庫無 HTTP context，依環境「獨立交易」；小華於 t=10 同步；t=31 時小明已到期且小華暫離；評估前 t=0 為小明最後在線
- **輸入**：`leave(房間識別,H華,O65,離房摘要,Clock(t=31))`
- **觀測通道**：命令回傳或拒絕及 首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：離房成功，`resignation` 已提交，勝方小明
- **必須不變**：已保存棋局識別、棋步及底列欄 1 棋子；可讀到的最後在線維持輸入前的值
- **預期 Red**：被誤當同步返回而判 `timeout` 且小華勝
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4、US2-1

#### DB-11 到期者重播落子仍提交裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止收據正確但首讀仍 `in_progress`
- **前置條件**：Fixture「資料庫一手棋」；資料庫無 HTTP context，依環境「獨立交易」；小明已在 t=0 以 O11 確認首手；小華於 t=28 同步；評估前 t=0 為小明最後在線
- **輸入**：`play(房間識別,H明,O11,原摘要,棋局識別,1,1,t=30)`
- **觀測通道**：命令回傳或拒絕及 首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：可由回傳型別取得的原收據與首手相同；已提交 `timeout`、勝方小華
- **必須不變**：已保存棋局識別、棋步及底列欄 1 棋子；可讀到的最後在線維持輸入前的值
- **預期 Red**：收據正確但首讀仍 `in_progress`
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-12 同步前已生效的逾時勝負優先於離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止離房覆蓋早已生效的逾時裁定
- **前置條件**：Fixture「資料庫一手棋」；資料庫無 HTTP context，依環境「獨立交易」；小明 t=0，小華於 t=28 同步，t=30 小華仍在線
- **輸入**：t=31 小華呼叫 `leave(房間識別,H華,O65,離房摘要,Clock(t=31))`
- **觀測通道**：回傳值及 首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：小華可離房，已保存 `timeout`、勝方仍為小華
- **必須不變**：原棋步；小明最後在線 t=0
- **預期 Red**：首讀裁定成認輸且小明勝
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### BE-15 主動離開使對手獲勝

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止進行中離房漏判認輸
- **前置條件**：Fixture「一手棋」
- **輸入**：t=0 小明送 `{"operationId":O65}`，小華讀取已確認結果
- **觀測通道**：HTTP 回應、首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步，再同步
- **預期輸出**：200；首次唯讀 `result=resignation`、勝方小華；小華同步見 `finished` 且下一手為 `null`
- **必須不變**：已保存棋局識別、棋步及底列欄 1 棋子
- **預期 Red**：回 200 但仍為 `in_progress`
- **需求依據**：FR-008、US2-1

#### BE-16 未到五秒仍可行棋

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止五秒門檻提前鎖盤
- **前置條件**：Fixture「一手棋」
- **輸入**：t=4.999999 小華送 `{"operationId":O12,"gameId":棋局識別,"turnNumber":2,"columnNumber":2}`
- **觀測通道**：HTTP 回應、首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：200，棋局新增第 2 手並交回小明
- **必須不變**：已保存棋局識別、棋步及底列欄 1 棋子；首次唯讀兩人最後在線均 t=0
- **預期 Red**：過早回 `GAME_PAUSED`
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-17 五秒暫停拒絕輪到的玩家

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止暫離門檻未鎖盤
- **前置條件**：Fixture「一手棋」；小華於 t=4 同步
- **輸入**：t=5 小華同步並送 `{"operationId":O12,"gameId":棋局識別,"turnNumber":2,"columnNumber":2}`
- **觀測通道**：HTTP 回應、首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：小華同步見小明 `away`、房間 `paused`；落子 409 `GAME_PAUSED`
- **必須不變**：已保存棋局識別、棋步及底列欄 1 棋子及小明最後在線 t=0
- **預期 Red**：小明已滿五秒而小華仍可落子
- **需求依據**：FR-009、US2-2

#### BE-18 期限前原分頁可恢復最後盤面

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟後丟失原席與已確認棋步
- **前置條件**：Fixture「一手棋」；t=27 小華同步，服務關閉但保留同庫
- **輸入**：於 t=29.999999 啟動服務，以小明原憑證同步
- **觀測通道**：HTTP 回應、首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：200，`youMemberId` 為小明，`status=playing`、`moveCount=1`、`turnNumber=2`、`currentMemberId` 為小華、`game.result=in_progress`
- **必須不變**：房與席位識別、底列欄 1 棋色、首手位置；小華最後在線 t=27
- **預期 Red**：原憑證被分到新席或棋盤空掉
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-19 到期原憑證只能讀等待

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止期限等於三十秒仍可續期
- **前置條件**：Fixture「一手棋」；小華 t=10 同步
- **輸入**：t=30 小明原憑證同步；分組其後 t=31 小華返回，或到 t=40 以小明再同步
- **觀測通道**：HTTP 回應、各階段首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：第一次 200、`paused`、`canAct=false`；小華返回組 t=31 為 `timeout` 且小華勝；未返回組 t=40 為 `void` 且無勝方
- **必須不變**： t=30 的首次唯讀小明最後在線仍 t=0；各階段保存棋步不變
- **預期 Red**：t=30 小明得到操作資格或未返回組因小明續期而未作廢
- **需求依據**：FR-010、FR-011、FR-015、US2-3、US2-4

#### BE-20 房碼不能接管已有席位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證以房碼接管舊席
- **前置條件**：Fixture「一手棋」
- **輸入**：t=5 小美持自己的憑證用 `{"operationId":O3,"code":房碼,"nickname":"小明"}` 加入並同步原房
- **觀測通道**：HTTP 回應、首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：加入拒絕且未授予席位，同步 403 `ROOM_FORBIDDEN`；兩份拒絕回應不含房內棋局
- **必須不變**：原席位識別與小明最後在線 t=0
- **預期 Red**：小美拿到小明的席位或棋局
- **需求依據**：FR-011、FR-016、US2-3

#### BE-21 到期重播落子回原收據與當前結果

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止原成功操作在期限後被拒或重做
- **前置條件**：Fixture「一手棋」；小華於 t=28 同步
- **輸入**：t=30 小明重送 `{"operationId":O11,"gameId":棋局識別,"turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 回應、首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：仍是原 200 與原 `receipt`，`room` 為 `finished`、`game.result=timeout`、小華勝、`canAct=false`、`messages=[]`
- **必須不變**：已保存棋局識別、棋步及底列欄 1 棋子、小明仍 t=0
- **預期 Red**：返回 403 或房間仍顯示可操作
- **需求依據**：FR-010、FR-016、US2-4

#### BE-22 到期者新落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限已生效的命令未反映應有結果
- **前置條件**：Fixture「一手棋」；小華於 t=28 同步；小華於 t=0 已下第 2 手欄 2，使小明是當前玩家
- **輸入**：t=30 小明向 `/api/online/rooms/{roomId}/moves` 送 {"operationId":O64,"gameId":棋局識別,"turnNumber":3,"columnNumber":1}
- **觀測通道**：HTTP 回應、首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 `timeout`、勝方小華
- **必須不變**：已保存棋局識別、棋步及底列欄 1 棋子；兩席最後在線不變
- **預期 Red**：拒絕碼正確但首讀裁定仍為 `in_progress`
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-23 在線者在對手到期時不能多下一手

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限已生效的命令未反映應有結果
- **前置條件**：Fixture「一手棋」；小華於 t=28 同步
- **輸入**：t=30 小華向 `/api/online/rooms/{roomId}/moves` 送 {"operationId":O64,"gameId":棋局識別,"turnNumber":2,"columnNumber":2}
- **觀測通道**：HTTP 回應、首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：409 GAME_FINISHED；首次保存結果為 `timeout`、勝方小華
- **必須不變**：已保存棋局識別、棋步及底列欄 1 棋子；兩席最後在線不變
- **預期 Red**：拒絕碼正確但首讀裁定仍為 `in_progress`
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-24 到期者新離房遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止期限已生效的命令未反映應有結果
- **前置條件**：Fixture「一手棋」；小華於 t=28 同步
- **輸入**：t=30 小明向 `/api/online/rooms/{roomId}/leave` 送 {"operationId":O65}
- **觀測通道**：HTTP 回應、首次在獨立連線唯讀 `savedGame(房間識別)`、`members(房間識別)`，不先同步
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 `timeout`、勝方小華
- **必須不變**：已保存棋局識別、棋步及底列欄 1 棋子；兩席最後在線不變
- **預期 Red**：拒絕碼正確但首讀裁定仍為 `in_progress`
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### FE-07 原分頁續局與逾時兩組走同一旅程

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／雙頁斷線及返回
- **意圖**：防止原席重整遺失盤面或顯示錯誤裁定
- **前置條件**：Fixture「雙頁空盤」；環境「時間」；以下分成返回組與逾時組
- **輸入**：
  1. 小明點欄 1，等雙頁確認，隔離小明連線。
  2. 時鐘推至 t=5，讓小華頁面同步並嘗試點欄 2。
  3. 兩組皆維持小華每秒同步。返回組 t=29 恢復小明連線並重整原分頁；逾時組 t=30 讓小華同步後恢復小明連線並重整。
- **觀測通道**：兩頁房碼、席位、盤面、回合與畫面提示
- **預期輸出**：
  1. 雙頁同為 1 手，欄 1 底格是小明的棋。
  2. 小華顯示「等待重連」，欄 2 停用且盤面一手。
  3. 返回組小明回原房原席，小華可下第 2 手；逾時組小華獲勝，兩方盤面鎖定，小明的返回未改裁定。
- **必須不變**：房碼、原席與已確認首手
- **預期 Red**：返回組出現新席或逾時組重新解鎖棋盤
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-08 離房確認後鎖定棋盤

- **類型**：TDD Slice
- **介面／seam**：F3／「離開房間」
- **意圖**：防止認輸終局仍可操作
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」
- **觀測通道**：小華頁面、全部欄按鈕
- **預期輸出**：顯示「小華獲勝。小明已認輸」，停用所有欄
- **必須不變**：小華席位及空盤
- **預期 Red**：小華仍能點欄落子
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

#### BE-25 合法訊息只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊重送新增第二筆
- **前置條件**：Fixture「一手棋」
- **輸入**：小明同時送兩次 `{"operationId":O71,"messageText":"先下這裡"}`，小華讀取訊息
- **觀測通道**：兩次回應、最初一次唯讀 GET 及 首次唯讀 `savedGame(房間識別)`、`members(房間識別)`，期間無頁面輪詢或其他命令
- **預期輸出**：同為 200、相同 `receipt`，GET 的 `messages` 恰一筆且 `sequenceNumber=1`、小明原識別、`nickname="小明"`、`messageText="先下這裡"`
- **必須不變**：既有盤面、手數與回合；成員最後在線時間
- **預期 Red**：GET 看見兩筆同文
- **需求依據**：FR-012、FR-015、FR-016、SC-005、US3-1

#### BE-26 訊息跨重啟按序讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟後聊天順序或訊息遺失
- **前置條件**：Fixture「一則訊息」
- **輸入**：小華送 `{"operationId":O72,"messageText":"輪到我了"}`，在 t=0 重啟且保留同庫，小明和小華各 GET 一次
- **觀測通道**：兩頁各自的 HTTP 回應及 首次唯讀 `savedGame(房間識別)`、`members(房間識別)`，期間無頁面輪詢或其他命令
- **預期輸出**：兩份 200 `messages` 均是序號 1 小明「先下這裡」、序號 2 小華「輪到我了」
- **必須不變**：既有盤面、手數與回合；成員最後在線時間
- **預期 Red**：重啟後少一則或順序相反
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-27 房外讀取不洩漏訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止持房碼的房外頁讀取聊天
- **前置條件**：Fixture「一則訊息」
- **輸入**：小美持自己的憑證對原房 GET，房碼來自小明的建房回應
- **觀測通道**：HTTP 回應
- **預期輸出**：403 `ROOM_FORBIDDEN`，整份回應無 `messages` 或「先下這裡」
- **必須不變**：無，房外觀測通道未暴露房內狀態
- **預期 Red**：小美收到一則訊息
- **需求依據**：FR-013、SC-005、US3-2

#### BE-28 房外發送不寫入聊天

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外身分新增房內訊息
- **前置條件**：Fixture「一則訊息」
- **輸入**：小美送 `{"operationId":O73,"messageText":"我是訪客"}`
- **觀測通道**：回應、小華 GET
- **預期輸出**：403 `ROOM_FORBIDDEN`
- **必須不變**：小華清單仍恰一筆原文
- **預期 Red**：出現「我是訪客」
- **需求依據**：FR-013、US3-2

#### BE-29 拒絕純空白訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白文字進入聊天清單
- **前置條件**：Fixture「一則訊息」
- **輸入**：小明送 `{"operationId":O73,"messageText":兩個 ASCII 空格}`，以所述字串填入
- **觀測通道**：回應、小華 GET 及 首次唯讀 `savedGame(房間識別)`、`members(房間識別)`，期間無頁面輪詢或其他命令
- **預期輸出**：400 `MESSAGE_BLANK`，附可理解的繁中提示
- **必須不變**：原訊息完整有序；既有盤面、手數與回合；成員最後在線時間
- **預期 Red**：清單多一筆空白
- **需求依據**：FR-013、US3-2

#### BE-30 拒絕超界訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止超界文字進入聊天清單
- **前置條件**：Fixture「一則訊息」
- **輸入**：小明送 `{"operationId":O73,"messageText":101 個 U+1F600}`，以所述字串填入
- **觀測通道**：回應、小華 GET 及 首次唯讀 `savedGame(房間識別)`、`members(房間識別)`，期間無頁面輪詢或其他命令
- **預期輸出**：400 `MESSAGE_TOO_LONG`，附可理解的繁中提示
- **必須不變**：原訊息完整有序；既有盤面、手數與回合；成員最後在線時間
- **預期 Red**：清單增加 101 個碼位訊息
- **需求依據**：FR-013、US3-2

#### BE-31 接受 99 與 100 碼位

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止把碼元數當成碼位上限
- **前置條件**：Fixture「一手棋」
- **輸入**：兩間獨立房各由小明送 `{"operationId":O73,"messageText":字串}`，字串分別是 99 或 100 個 U+1F600
- **觀測通道**：回應、小華 GET 及 首次唯讀 `savedGame(房間識別)`、`members(房間識別)`，期間無頁面輪詢或其他命令
- **預期輸出**：兩組皆 200；唯一一則 `messageText` 完全等於各自輸入且未截斷
- **必須不變**：既有盤面、手數與回合；成員最後在線時間
- **預期 Red**：100 個 U+1F600 遭 `MESSAGE_TOO_LONG`
- **需求依據**：FR-012、FR-013

#### BE-32 到期者讀聊天一律拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期者由獨立列表取得房內聊天
- **前置條件**：Fixture「一則訊息」；小華於 t=28 同步
- **輸入**：t=30 小明用原憑證 GET 聊天，小華以原憑證讀同一清單
- **觀測通道**：兩個 GET 回應
- **預期輸出**：小明 403 `ROOM_FORBIDDEN`，無 `messages` 或「先下這裡」；小華 200
- **必須不變**：小華仍讀到一筆原文
- **預期 Red**：小明的 GET 仍回 200 與原文
- **需求依據**：FR-012、FR-013、US3-2

#### BE-33 到期同步移除聊天內容

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止受限快照仍洩漏房內聊天
- **前置條件**：Fixture「一則訊息」；小華於 t=10 同步
- **輸入**：t=30 小明以原憑證同步
- **觀測通道**：回應及 首次唯讀 `savedGame(房間識別)`、`members(房間識別)`，期間無頁面輪詢或其他命令
- **預期輸出**：200、`paused`、`canAct=false`、`messages=[]`
- **必須不變**：既有盤面、手數與回合；成員最後在線時間
- **預期 Red**：快照包含「先下這裡」
- **需求依據**：FR-010、FR-013、US2-4

#### BE-34 到期發訊重播保留原收據

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止回原收據但房間仍為 `playing` 或快照有任一筆訊息
- **前置條件**：Fixture「一則訊息」；小華於 t=28 同步；t=30 前不再請求
- **輸入**：t=30 小明送 `{"operationId":O71,"messageText":"先下這裡"}`
- **觀測通道**：回應及 首次唯讀 `savedGame(房間識別)`、`members(房間識別)`，期間無頁面輪詢或其他命令；第一次資料首讀後小華 GET 訊息
- **預期輸出**：200、原 `receipt` 含小明原訊息和序號 1；`room` 為 `finished`、小華因 `timeout` 獲勝，`canAct=false`、`messages=[]`
- **必須不變**：已保存盤面、手數及兩席最後在線時間；序號 1 原訊息不變
- **預期 Red**：回原收據但房間仍為 `playing` 或快照有任一筆訊息
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-35 到期者新發訊只拒絕發送

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊被拒但首次唯讀仍為 `in_progress`
- **前置條件**：Fixture「一則訊息」；小華於 t=28 同步；t=30 前不再請求
- **輸入**：t=30 小明送 `{"operationId":O73,"messageText":"已經回來"}`
- **觀測通道**：回應及 首次唯讀 `savedGame(房間識別)`、`members(房間識別)`，期間無頁面輪詢或其他命令；第一次資料首讀後小華 GET 訊息
- **預期輸出**：403 `RECONNECT_EXPIRED`，小華逾時獲勝應已保存，原訊息清單唯一一筆
- **必須不變**：已保存盤面、手數及兩席最後在線時間；序號 1 原訊息不變
- **預期 Red**：發訊被拒但首次唯讀仍為 `in_progress`
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-36 仍合格者發訊前先保存逾時結果

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息保存但首次唯讀結果仍為 `in_progress`
- **前置條件**：Fixture「一則訊息」；小華於 t=28 同步；t=30 前不再請求
- **輸入**：t=30 小華送 `{"operationId":O73,"messageText":"我還在"}`
- **觀測通道**：回應及 首次唯讀 `savedGame(房間識別)`、`members(房間識別)`，期間無頁面輪詢或其他命令；第一次資料首讀後小華 GET 訊息
- **預期輸出**：200，`room.game.result=timeout`、勝方小華，訊息增加序號 2
- **必須不變**：已保存盤面、手數及兩席最後在線時間；序號 1 原訊息不變
- **預期 Red**：訊息保存但首次唯讀結果仍為 `in_progress`
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-37 可返回但暫離者發訊不算返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天錯誤地讓暫離席位恢復在線
- **前置條件**：Fixture「一則訊息」；小華於 t=10 同步後不再同步
- **輸入**：t=31 小華送 `{"operationId":O73,"messageText":"我還在"}`
- **觀測通道**：回應、首次唯讀 `savedGame(房間識別)`、`members(房間識別)`，期間無頁面輪詢或其他命令；t=40 由已到期的小明同步
- **預期輸出**：發訊 200，`paused` 且小華最後在線仍是 t=10；t=40 為 `void`、勝方 `null`
- **必須不變**：原盤及手數；序號 1 仍為原值
- **預期 Red**：小華最後在線成為 t=31，或 t=40 對局仍未作廢
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### FE-09 雙頁交換訊息後重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4／房內聊天
- **意圖**：防止原頁重整後雙方看到不同聊天順序
- **前置條件**：Fixture「雙頁空盤」；小美另開首頁
- **輸入**：
  1. 小明送「先下這裡」，雙方看見後小華送「輪到我了」。
  2. 小華重整原頁，等原位恢復。
  3. 以小美獨立頁的身分嘗試讀寫同一房聊天，文字為「我是訪客」。
- **觀測通道**：三頁聊天畫面、房外限制提示及雙方盤面
- **預期輸出**：
  1. 兩頁依序顯示小明與小華各自原文。
  2. 小華仍讀到原順序及暱稱，與小明相同。
  3. 小美看到「僅房內玩家可讀取或傳送訊息」、0 則房內訊息；雙方仍只有原有兩則。
- **必須不變**：雙頁空盤及當前玩家
- **預期 Red**：小華重整後清單歸零，或小美看見房內訊息
- **需求依據**：FR-012、FR-013、FR-015、SC-005、US3-1、US3-2

#### FE-10 標記符號原樣呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止訊息被畫面解譯成標記
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明送 `<b>將軍</b>`
- **觀測通道**：小華的聊天訊息文字及該列的 DOM
- **預期輸出**：訊息文字完整等於 `<b>將軍</b>`，訊息中沒有由此輸入產生的 `b` 元素
- **必須不變**：空盤及目前回合
- **預期 Red**：只顯示「將軍」並生成粗體元素
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機前景雙頁看到落子與新回合 ≤ 2 秒 | TDD Slice | FE-06 | 原規格是單次門檻，可對兩個時間戳直接斷言 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-05 |
| FR-003 | US1 | BE-03、FE-01 |
| FR-004 | US1 | BE-06、BE-07、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-03、BE-06、BE-08、BE-09、BE-10、BE-11、BE-14、BE-16 |
| FR-006 | US1 | BE-12、BE-13、FE-01 |
| FR-007 | US1 | BE-04、BE-05 |
| FR-008 | US2 | DB-10、DB-12、BE-15、FE-08 |
| FR-009 | US2 | BE-16、BE-17、FE-07 |
| FR-010 | US2、US3 | DB-06、DB-04、DB-05、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、BE-16、BE-18、BE-19、BE-21、BE-22、BE-23、BE-24、FE-07、BE-33、BE-34、BE-35、BE-36、BE-37 |
| FR-011 | US2 | BE-18、BE-19、BE-20、FE-07 |
| FR-012 | US3 | BE-25、BE-26、BE-31、BE-32、BE-37、FE-09 |
| FR-013 | US3 | BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、FE-09 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-03、DB-06、DB-01、DB-02、BE-07、DB-04、DB-05、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、BE-18、BE-19、BE-22、BE-23、BE-24、BE-25、BE-26、FE-09 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-06、DB-04、DB-05、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-34、BE-35、BE-36、BE-37 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-06 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-06 |
| SC-003 | US1 | BE-06 |
| SC-004 | US2、US3 | BE-18、FE-07、BE-26 |
| SC-005 | US3 | BE-25、BE-27、FE-09 |

- FR-002、FR-005、FR-007、FR-016、SC-003 的拒絕或並行限制由後端案例定案，瀏覽器不能穩定控制命令抵達順序或隔離交易；瀏覽器旅程仍驗席位、行棋與終局。FR-014 的純文字呈現、FR-017、FR-018、NFR-001 和 SC-002 由畫面組量測，HTTP 無法觀測 DOM 或對手畫面的更新時點。

## 風險與未涵蓋

- 歸因依個別角色及時序：DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-05 分別以對應 Store 命令及首次唯讀驗證交易。到期者與仍合格者走不同授權；暫離離房依 FR-008 認輸；已於較早時點生效的逾時仍依 FR-010 保存。DB-04 只驗評估交易與歷史時點，不能代替任何命令，或證明定時接線。
- B4 的新發訊和重播有不同的資格、收據與裁定效果。沒有可確認的 Store／service 聊天命令，本地參考也無獨立啟用 B4 而停用排程的入口。BE-34、BE-35、BE-36、BE-37 保留實際授權、回應、快照及首次唯讀證據；結果正確時，仍無法從這些案例單獨判定裁定由發訊或排程先提交。GET 聊天只能觀察訊息，不當成寫入裁定的候選。凍結 Clock 不停排程，瀏覽器輪詢則在後端測試排除。
- 參考 `OnlineRoomService.java.txt` 的建構宣告不完整，Store 參考亦沒有完整交易實作與 HTTP 接線。獨立交易可證明 Store 效果；只有前述 HTTP 案例驗證端點、轉譯與權限。未取得可控制的實際提交競爭順序或失敗注入入口，不能證明某筆命令先取得房鎖或刻意中斷交易後的回滾；同發案例驗證不變量及結果，無固定等待或事後輪詢補證。
- 準備、准入、行棋及聊天的測試命令與埠是規劃資料，尚未執行應用驗證。原人機對手策略未見可執行來源，FR-017 涵蓋模式進入與下一手，未比較既有 AI 棋力。
