# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。同步涵蓋房內狀態，沒有獨立通知介面。
- **不納入**：
  - 對戰技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管與歷史對局清單。依 spec 的 Out of Scope，首版無此功能。
  - 本機前景雙頁是 NFR-001 驗收環境。跨裝置、背景分頁與額外網路延遲的效能無本版門檻。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 提供建房、雙席、開局、棋步與同步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用 US1 已確認的原席位及一手棋，觀察時間推進與恢復。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 用原席位及對局建立聊天前提，採用已驗證的重啟、期限與原頁恢復 seam。 |

- 前置狀態每案重建。先以本案或較早案例已驗證的公開操作建前提，再測本案輸入。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3 O1、O5、§4 等候與模式、§5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3 O2、§4 回合與終局、§5 舊盤 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3、§4 重連及裁定、§5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4、§4 房外限制、§5 聊天 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages、Message | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D1；`contracts/openapi.yaml` Receipt | US1～US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D2；`contracts/openapi.yaml` GameSnapshot | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D3；`contracts/openapi.yaml` syncRoom | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D4；`contracts/openapi.yaml` MessageList | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1～B4、D1～D4 | JUnit 5、Spring Boot Test；MySQL 8.4 Testcontainers 的 Store 與真 HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1～F4 | Playwright Chromium，透過 Vite 與真後端／MySQL；舊回應兩個不同版本的送達順序由瀏覽器網路邊界控制 | `npm --prefix connect-four/frontend run test:e2e` |

- 技術與命令依 `research.md` §4 及 `techstack.md`。HTTP 合約的欄位採 `contracts/openapi.yaml`。參考 Java 宣告只證明公開入口與可讀資料，欄名以各自公開邊界為準。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端與資料庫

| Seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`members` | D1 | 原席、準備與收據交易的保存錯誤 | HTTP Bearer 接線與錯誤呈現 |
| `OnlineRoomStore.play`、`moves`、`savedGame` | D2 | 成功未落庫；期限裁定與盤面、手數的保存不同步 | UI 棋盤與 HTTP 錯誤碼 |
| `OnlineRoomStore.sync`、`leave`、`assessRooms`，以及唯讀 `members`、`savedGame` | D1、D2、D3 | 房鎖內的時序與裁定；到期續期；跨連線讀回 | HTTP 服務中的自動排程、實際認證接線與瀏覽器刷新 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、席位上限、準備競合、重送 | 模式按鈕、瀏覽器同步 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 合法重力、兩斜向結果、錯手及並送 | 兩頁更新延遲、到期保存由何者寫入 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 恢復時的 Bearer、逾期唯讀、主動離房及重啟 | 同步與排程併行時單一寫入者的歸因 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`（D4 透過 B4 驗證） | B4、D4 | 會籍、純文字保存、序號、重送和重啟 | 畫面文字節點、排程競合中的裁定歸因；目前無已證實公開的 D4 Store 入口 |

### 前端畫面

| Seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 「線上雙人」「同機雙人」「人機對戰」、建房、加入與準備 | F1 | 三模式是否可走棋；房碼與席位能否供雙頁操作 | 准入同時提交時的交易保護 |
| 棋盤各欄、回合文字、結果及樣式 | F2 | 鎖欄、舊盤晚到、重力呈現、2 秒同步 | 拒絕結果是否在 MySQL 留了副作用 |
| 「離開房間」、隔離網路與原頁重整 | F3 | 暫離、返回、認輸與逾時畫面 | 專屬寫入者和真正的成交時間 |
| 聊天輸入、清單和第三頁 | F4 | 提示、文字 DOM、順序與隔離 | 跨交易是否唯一提交序號 |

### 受干擾情境的候選邊界

- **先裁定再回應**。FR-005 保護拒絕落子的棋步。OpenAPI 的 `playMove` 及頂層期限條文保留 FR-010 的獨立裁定，連拒絕回應前也須保存。以已到期的一席和仍在線的對手為前提，逐一比較兩個角色發起落子（DB-04／05、BE-33／34）、離開（DB-06／07、BE-35／36）、同步（DB-08，另有對手從暫離返回的 DB-09）、聊天（BE-48／49）。原發起者的 HTTP 和同名服務保持原身分及路由合約，但啟動的服務可能有定時程序先完成裁定。UI 又會輪詢。D2、D3 公開 Store 的 `play`、`leave`、`sync` 宣告帶原身分摘要、室別、時鐘與必要操作 ID（`research.md` §3），可在無服務程序下獨立送出，並用不同連線唯讀保存結果。各案最後一次確認時間與角色見前置。涵蓋 Store 交易層；實際 Bearer 解析、路由與畫面仍由原 HTTP 及旅程保護。公開方法的實際接線與時鐘採用仍須實作時確認。
- **等待及雙方到期**。原過期席同步（BE-30）、仍有效的對手返回（DB-09、BE-31）、對手也到期的同步（BE-32）有不同身分或時序。到期者發出的落子及離開可能遇到另一席仍暫離，只有同步才可返回。檢查拒絕前保存等待或終局的規則時，先查目標呼叫後的 `members`、`savedGame`；這兩個查詢不能產生等待或裁定。定時 `assessRooms` 可獨立驗自己的作廢寫入（DB-10），但不可代替原發起者。正式服務的定時呼叫與觸發端點用同一房間交易（`plan.md` B3）。
- **排除其他候選**。`OnlineRoom.evaluate`、`checkIn`、`resign`、`finish` 只證明領域結果，無授權或提交。Store 的 `createGame`、`addMove` 能造棋步，跳過完整行棋、原操作者及收據，不能代替 `play`。 `OnlineRoomStore.assessRooms` 或後續 B3 同步可能修復原端點漏寫。禁止用它們作首次觀測。 `GET /api/online/rooms/{roomId}/messages` 只讀訊息；`moves`、`savedGame`、`members` 分別只讀棋步、裁定與席位時間。聊天沒有已證實可隔離且保持原角色、裁定及訊息交易的服務／Store 公開入口，保留 B4 整合證據與限制。
- **重送與先後**。BE-03／06／12／21／44 看原 receipts 和唯讀保存值，再做可能有副作用的後續操作；BE-45 改變輸入、動作、目標以排除只按操作 ID 比對。FE-02 鎖定 HTTP 到達順序，避免自然輪詢把錯誤的回退覆蓋掉；首次觀測在舊回應交付後、下一份狀態交付前。BE-28／46 重啟仍用原資料庫，分別先讀 `members`、GET 訊息，再做可能更新在線時間的同步。

## 測試資料與環境

### 環境

- **隔離 MySQL**：依 `research.md` §3–4 的參考環境使用 MySQL 8.4 及 Flyway 遷移。每案由空白的獨立 `connect_four_test` 起跑，重啟案例僅重啟應用並保留同一資料庫。瀏覽器整合的服務使用隔離後端 8194、前端 5194。
- **請求識別**：小明、小華、小美各有獨立的分頁 Bearer；HTTP 房內命令以該發起者憑證提交。表中的「操作 n」及「n 號 UUID」都表示 JSON 字串 `00000000-0000-4000-8000-` 加上 12 位以 0 補齊的十進位 n。例如操作 5 為 `00000000-0000-4000-8000-000000000005`。每案獨立；同一操作重送沿用原 body、目標和憑證。落子 body 鍵為 `operationId, gameId, turnNumber, columnNumber`，準備／離開只有 `operationId`，聊天用 `operationId, messageText`。
- **邊界時間**：T0 = 2026-12-13T00:00:00Z。業務測試時間以注入 Clock 控制；未另述者固定在 T0。重啟沿用該時間線。首次唯讀前停送其他客戶端請求，線上服務排程仍可能執行。5.000 秒是 `away`，30.000 秒是 `expired`；有一人逾期時，另一位恰好滿 5 秒未確認屬仍可續而暫離。
- **無 HTTP 的 Store**：使用 `research.md` §3 的公開 `OnlineRoomStore(Connections)` 建構子與隔離 MySQL，無服務 context、UI 或排程。操作傳入由測試設定的原席位憑證摘要、請求摘要及 T0 或所列事件時點；演進用的同步只在前置明列時呼叫。第一個結束後的讀取使用獨立連線。Store 測試房間與會員 UUID 為測試輸入，分別取上述 UUID 格式 n=901、902、903。
- **固定先手**：用技術研究的可控來源使小明先手。房間 ID、席位 ID、實際房碼與棋局 ID 都從建立操作回應取得。範例色彩來自小明與小華各自的 `assignedSeat`。
- **瀏覽器**：小明與小華用獨立前景瀏覽器情境，小美另開一個；每案清除前一案的分頁身分。FE-01 以真實單調經過時間量測，維持本機連線且沒有額外網路延遲。FE-02 單獨控制兩個已取得的有效快照的到達順序。FE-06 使用可控業務時鐘，恢復時保留原瀏覽器情境與原頁身分。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席 | 小明，房碼 TESTROOM1，未準備 | 依 DB-01 的 `registerRoom` 與相同輸入重建 | US1 DB-01 之後 |
| Store 雙席 | 小明、小華未準備 | Store 單席，再按 DB-02 的 `joinRoom` 具體參數加入小華 | US1 DB-02 之後 |
| Store 空盤 | 小明先手，空盤 | Store 雙席。在 T0 依序用操作 3、4 由小明、小華呼叫 `ready`，先手小明 | US1 DB-03 之後 |
| Store 一手盤 | 第 1 手欄 1，輪小華 | Store 空盤；小明以操作 5、開局棋局 UUID、手數 1、欄 1、T0 呼叫 `play` | US1 DB-03 之後 |
| 單席房 | 小明等候，R 為房間回應 ID，C 為房碼 | 小明以操作 1、暱稱小明 `POST /api/online/rooms` | US1 BE-01 之後 |
| 雙席房 | 小明及小華等候 | 單席房；小華 `POST /api/online/rooms/join`，操作 2、C、暱稱小華 | US1 BE-02 之後 |
| 空盤 | 小明先手、棋局 G | 雙席房；小明、小華先後呼叫 `POST /api/online/rooms/{roomId}/ready`，各為操作 3、4 | US1 BE-06 之後 |
| 一手棋 | 欄 1 底列有小明棋、輪小華 | 空盤；小明 `POST /api/online/rooms/{roomId}/moves`，操作 5、G、手數 1、欄 1 | US1 BE-07 之後 |
| 七手終局 | 小明在第 1 欄直連四 | 空盤；交替 `POST /api/online/rooms/{roomId}/moves`，操作 21～27、G、手數 1～7、欄序 1,2,1,2,1,2,1 | US1 BE-13 之後 |
| 瀏覽器開局 | 小明、小華各在自己的前景頁，原座位、小明先手 | 兩頁選「線上雙人」，小明暱稱小明建房，小華暱稱小華以看到的房碼加入，再各按「準備」 | US1 FE-01 之後 |
| 兩則聊天 | 小明「你好」、小華「換你了」依序存在 | 一手棋；兩位依序 `POST /api/online/rooms/{roomId}/messages`，操作 70、71，文字如內容欄 | US3 BE-39 之後 |

**驗算**：欄 1、2 交替 7 手得到第 1 欄四子、第 2 欄三子。第 1 手以底列為 `rowNumber=1`，在頂至底的 `board` 陣列則為最後一列。BE-14～18 以每手之最低空格重播，核對末手前無連四；滿盤樣本均填 42 格。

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

- JSON 用欄位等值比對；`null` 須為該欄的 JSON null。整份回應不含某資料指無該資料欄位與內容暴露。陣列「有序等於」逐位置和值比對；「恰好」核對無增減，未要求順序的雙席按會員 ID 或暱稱比對。
- 「仍」、「相同」及「維持」均對照本案輸入前的基準，明列的欄位才納入；盤面按列欄逐格、棋步按手數與欄位逐手比。拒絕前若因逾期需獨立保存裁定，以首次唯讀的結果欄位為準，棋步仍取請求前基準。
- 「顯示」指頁面可見文字，棋盤同時讀公開盤格、已確認手數和各欄的可用狀態。色碼比對計算後等值 RGB；棋子標記文字比對原字串。「≤2 秒」從 B2 落子確認成功的回應起至對手頁同時顯示落點及新回合，取同一單調時間來源。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：DB-01。

#### DB-01 建房後可讀回原席位

- **類型**：Acceptance Journey
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`members`
- **意圖**：防止第一次建房未保存原席位
- **前置條件**：環境「隔離 MySQL」
- **輸入**：以公開 `registerRoom` 建立房碼 `TESTROOM1`、暱稱小明、時間 T0、測試房與會員 UUID、原身分摘要及操作 1
- **觀測通道**：新連線 `members(測試房 UUID)`
- **預期輸出**：恰好一席；讀回的會員 UUID、暱稱小明、未準備與 T0 等於建房輸入及初始值
- **必須不變**：無，原先沒有席位
- **預期 Red**：回傳空清單
- **需求依據**：undefined

#### DB-02 Store 加入只分配可用席

- **類型**：Acceptance Journey
- **介面／seam**：D1／`OnlineRoomStore.joinRoom`、`members`
- **意圖**：防止 Store 加入覆蓋房主席位
- **前置條件**：Fixture「Store 單席」
- **輸入**：`joinRoom(TESTROOM1, 小華測試 UUID, 小華, 小華身分摘要, 操作 2, 該請求摘要, T0)`
- **觀測通道**：加入回傳及新連線 `members(測試房 UUID)`
- **預期輸出**：兩席是小明、小華，各有不同的座位與會員 ID
- **必須不變**：房主原席位、暱稱與最後在線 T0
- **預期 Red**：加入後唯讀仍只有一席或原房主被替換
- **需求依據**：undefined

#### DB-03 公開行棋保存棋步

- **類型**：Acceptance Journey
- **介面／seam**：D1、D2／`OnlineRoomStore.ready`、`play`、`moves`、`savedGame`
- **意圖**：防止已確認落子只存在回傳快照
- **前置條件**：Fixture「Store 雙席」；依序以小明、小華身分摘要在 T0 呼叫 `ready`（操作 3、4，先手小明）
- **輸入**：以小明身分摘要執行 `play` 操作 5，使用開局回傳棋局 UUID、手數 1、欄 1、T0
- **觀測通道**：`play` 回傳；新連線 `moves(棋局 UUID)`、`savedGame(房間 UUID)`
- **預期輸出**：回傳落點欄 1、列 1；新連線讀到恰好手數 1、欄 1，`savedGame` 的棋步相同
- **必須不變**：開局 ID、先手與未終局結果維持
- **預期 Red**：回傳成功但 `moves` 讀不到該手
- **需求依據**：undefined

#### BE-01 建立等候房

- **類型**：Acceptance Journey
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止合法訪客建房未取得原席位
- **前置條件**：環境「隔離 MySQL」與「請求識別」
- **輸入**：小明送 `{"operationId":1號UUID,"nickname":"小明"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：201；`room.status=waiting`、`room.game=null`；`room.code` 為非空字串，`room.members` 恰好一席且暱稱小明；`youMemberId` 等於該席 ID；整份回應不含憑證
- **必須不變**：無，輸入前無房間
- **預期 Red**：201 但找不到小明的席位
- **需求依據**：undefined

#### BE-02 合法房碼分配另一席

- **類型**：Acceptance Journey
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加入房間取得房主原有席位
- **前置條件**：Fixture「單席房」
- **輸入**：小華送 `{"operationId":2號UUID,"code":C,"nickname":"小華"}`
- **觀測通道**：HTTP 回應；唯讀 `members(R)`
- **預期輸出**：201，房間 ID 與房碼為 R、C；`members` 恰好小明、小華，各有不同 `id` 與 `assignedSeat`；`youMemberId` 等於小華的 ID
- **必須不變**：小明的 ID 與分配席位
- **預期 Red**：小華的席位等於小明的席位
- **需求依據**：undefined

#### BE-03 競爭最後一席

- **類型**：Acceptance Journey
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止兩名訪客同時佔用最後一席
- **前置條件**：Fixture「單席房」
- **輸入**：小華、小美用各自 Bearer 與名稱，分別以操作 2、3 及 C 同時加入；勝方再重送原請求
- **觀測通道**：HTTP 回應；重送前及後以 `members(R)` 唯讀
- **預期輸出**：恰好一個 201、一個 409 `ROOM_FULL`；重送回 201 和同一收據，首讀及重送後皆恰好兩席
- **必須不變**：小明的 ID 與席位
- **預期 Red**：兩個不同身分都獲 201；或勝方重送另發一席
- **需求依據**：undefined

#### BE-04 無效房碼拒絕

- **類型**：Acceptance Journey
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止不存在的房碼被用來入房
- **前置條件**：環境「隔離 MySQL」
- **輸入**：小美以操作 3、`code="NONE0001"`、`nickname="小美"` 加入
- **觀測通道**：HTTP 回應
- **預期輸出**：404 `ROOM_NOT_FOUND`
- **必須不變**：無，沒有可讀的目標房
- **預期 Red**：201 並取得席位
- **需求依據**：undefined

#### BE-05 第一席準備仍等候

- **類型**：Acceptance Journey
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止只有一位準備便開局
- **前置條件**：Fixture「雙席房」
- **輸入**：小明送 `{"operationId":3號UUID}`
- **觀測通道**：HTTP 回應；`savedGame(R)`
- **預期輸出**：200、`room.status=waiting`、`game=null`；只有小明 `ready=true`；唯讀查不到棋局
- **必須不變**：兩席身份與席位
- **預期 Red**：已建立棋局
- **需求依據**：undefined

#### BE-06 第二席準備只開一局

- **類型**：Acceptance Journey
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止雙方準備競合或重送產生第二局
- **前置條件**：Fixture「雙席房」，兩席未準備
- **輸入**：小明操作 3、小華操作 4 同時準備；分別重送，並另送小華操作 5 準備
- **觀測通道**：HTTP 回應；每次後 `savedGame(R)`
- **預期輸出**：唯一開局 ID；開局兩席 `ready=true`，6×7 皆空、`moveCount=0`、`turnNumber=1`、先手與當前行棋者都是小明；相同操作回原收據；後續準備無第二棋局
- **必須不變**：兩人 ID 與座位
- **預期 Red**：後續回應出現另一個棋局 ID
- **需求依據**：undefined

#### BE-07 合法落子依重力換手

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止已確認的落點或下一回合錯誤
- **前置條件**：Fixture「空盤」
- **輸入**：小明送操作 5、G、`turnNumber=1`、`columnNumber=1`
- **觀測通道**：HTTP 回應及 `moves(G)`
- **預期輸出**：200；紅／黃席色取小明入房時分配值；只有盤面底列第 1 欄是小明棋；`lastMove` 手數 1、欄 1、列 1；`moveCount=1`、`turnNumber=2`、`currentMemberId` 為小華；唯讀保存同一手
- **必須不變**：棋局 ID、先手及結果 `in_progress`
- **預期 Red**：棋子浮在底列以上或手數增加後仍輪小明
- **需求依據**：undefined

#### BE-08 非當前玩家落子遭拒

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非當前玩家落子改動棋局
- **前置條件**：Fixture「空盤」
- **輸入**：小華 送操作 20、G、`turnNumber=1`、`columnNumber=1`
- **觀測通道**：HTTP 回應；拒絕後第一個觀測為 `savedGame(R)`，由棋步重建盤面
- **預期輸出**：409 `WRONG_TURN`
- **必須不變**：棋步序列、手數、棋局 ID、結果及勝方等於請求前的唯讀基準
- **預期 Red**：HTTP 拒絕但唯讀資料多出一手，或 HTTP 接受違規落子
- **需求依據**：undefined

#### BE-09 舊手數落子遭拒

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊手數落子改動棋局
- **前置條件**：Fixture「一手棋」
- **輸入**：小華 送操作 20、G、`turnNumber=1`、`columnNumber=2`
- **觀測通道**：HTTP 回應；拒絕後第一個觀測為 `savedGame(R)`，由棋步重建盤面
- **預期輸出**：409 `STALE_TURN`
- **必須不變**：棋步序列、手數、棋局 ID、結果及勝方等於請求前的唯讀基準
- **預期 Red**：HTTP 拒絕但唯讀資料多出一手，或 HTTP 接受違規落子
- **需求依據**：undefined

#### BE-10 超出欄界落子遭拒

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止超出欄界落子改動棋局
- **前置條件**：Fixture「空盤」
- **輸入**：小明 送操作 20、G、`turnNumber=1`、`columnNumber=0、8（各自重建）`
- **觀測通道**：HTTP 回應；拒絕後第一個觀測為 `savedGame(R)`，由棋步重建盤面
- **預期輸出**：400 `INVALID_COLUMN`
- **必須不變**：棋步序列、手數、棋局 ID、結果及勝方等於請求前的唯讀基準
- **預期 Red**：HTTP 拒絕但唯讀資料多出一手，或 HTTP 接受違規落子
- **需求依據**：undefined

#### BE-11 滿欄落子遭拒

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄落子改動棋局
- **前置條件**：Fixture「空盤」；輪流下六手，欄序 3,3,3,3,3,3，固定 T0
- **輸入**：小明 送操作 20、G、`turnNumber=7`、`columnNumber=3`
- **觀測通道**：HTTP 回應；拒絕後第一個觀測為 `savedGame(R)`，由棋步重建盤面
- **預期輸出**：409 `COLUMN_FULL`
- **必須不變**：棋步序列、手數、棋局 ID、結果及勝方等於請求前的唯讀基準
- **預期 Red**：HTTP 拒絕但唯讀資料多出一手，或 HTTP 接受違規落子
- **需求依據**：undefined

#### BE-12 同一手並送只確認一次

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重送同手多保存一次
- **前置條件**：Fixture「空盤」
- **輸入**：小明同時送兩份操作 5、G、手數 1、欄 1；丟棄其中一份回應後重送同一請求
- **觀測通道**：HTTP 回應；重送前後 `moves(G)`
- **預期輸出**：200 且有相同原收據；唯讀恰好一手；回應快照手數 1、當前小華
- **必須不變**：棋局 ID、先手與結果
- **預期 Red**：重送後手數成為 2 或回合又換回小明
- **需求依據**：undefined

#### BE-13 直連四

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止直連四時裁定錯誤
- **前置條件**：Fixture「空盤」
- **輸入**：小明先手，固定 T0，照欄序 1,2,1,2,1,2,1 輪替；手數依位置從 1 起，操作 UUID 每手各異（21 起）
- **觀測通道**：各落子回應及最後一手後 `savedGame(R)`
- **預期輸出**：末手前皆 `in_progress`；末手 7 回 200，`room.status=finished`、`game.result=connect_four`、勝方 小明、`turnNumber=null`、`currentMemberId=null`；唯讀裁定相同
- **必須不變**：末手前已確認棋步是終局棋步的原序前綴
- **預期 Red**：末手結果仍為 in_progress，或滿盤連四錯判 draw
- **需求依據**：undefined

#### BE-14 橫連四

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫連四時裁定錯誤
- **前置條件**：Fixture「空盤」
- **輸入**：小明先手，固定 T0，照欄序 1,1,2,2,3,3,4 輪替；手數依位置從 1 起，操作 UUID 每手各異（21 起）
- **觀測通道**：各落子回應及最後一手後 `savedGame(R)`
- **預期輸出**：末手前皆 `in_progress`；末手 7 回 200，`room.status=finished`、`game.result=connect_four`、勝方 小明、`turnNumber=null`、`currentMemberId=null`；唯讀裁定相同
- **必須不變**：末手前已確認棋步是終局棋步的原序前綴
- **預期 Red**：末手結果仍為 in_progress，或滿盤連四錯判 draw
- **需求依據**：undefined

#### BE-15 上斜連四

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止上斜連四時裁定錯誤
- **前置條件**：Fixture「空盤」
- **輸入**：小明先手，固定 T0，照欄序 1,2,2,3,7,3,3,4,7,4,6,4,4 輪替；手數依位置從 1 起，操作 UUID 每手各異（21 起）
- **觀測通道**：各落子回應及最後一手後 `savedGame(R)`
- **預期輸出**：末手前皆 `in_progress`；末手 13 回 200，`room.status=finished`、`game.result=connect_four`、勝方 小明、`turnNumber=null`、`currentMemberId=null`；唯讀裁定相同
- **必須不變**：末手前已確認棋步是終局棋步的原序前綴
- **預期 Red**：末手結果仍為 in_progress，或滿盤連四錯判 draw
- **需求依據**：undefined

#### BE-16 下斜連四

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止下斜連四時裁定錯誤
- **前置條件**：Fixture「空盤」
- **輸入**：小明先手，固定 T0，照欄序 7,6,6,5,1,5,5,4,1,4,2,4,4 輪替；手數依位置從 1 起，操作 UUID 每手各異（21 起）
- **觀測通道**：各落子回應及最後一手後 `savedGame(R)`
- **預期輸出**：末手前皆 `in_progress`；末手 13 回 200，`room.status=finished`、`game.result=connect_four`、勝方 小明、`turnNumber=null`、`currentMemberId=null`；唯讀裁定相同
- **必須不變**：末手前已確認棋步是終局棋步的原序前綴
- **預期 Red**：末手結果仍為 in_progress，或滿盤連四錯判 draw
- **需求依據**：undefined

#### BE-17 滿盤和局

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤和局時裁定錯誤
- **前置條件**：Fixture「空盤」
- **輸入**：小明先手，固定 T0，照欄序 4,4,4,4,5,5,4,4,5,2,3,2,1,2,5,7,3,3,1,1,7,3,2,3,1,1,3,6,6,6,7,7,7,2,6,6,5,1,7,6,2,5 輪替；手數依位置從 1 起，操作 UUID 每手各異（21 起）
- **觀測通道**：各落子回應及最後一手後 `savedGame(R)`
- **預期輸出**：末手前皆 `in_progress`；末手 42 回 200，`room.status=finished`、`game.result=draw`、勝方 null、`turnNumber=null`、`currentMemberId=null`；唯讀裁定相同
- **必須不變**：末手前已確認棋步是終局棋步的原序前綴
- **預期 Red**：末手結果仍為 in_progress，或滿盤連四錯判 draw
- **需求依據**：undefined

#### BE-18 滿盤最後一手連四

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤最後一手連四時裁定錯誤
- **前置條件**：Fixture「空盤」
- **輸入**：小明先手，固定 T0，照欄序 4,1,1,2,2,7,1,4,2,1,2,2,5,5,5,4,7,6,7,6,4,4,2,5,6,4,1,6,5,7,1,7,3,5,3,3,3,6,6,3,3,7 輪替；手數依位置從 1 起，操作 UUID 每手各異（21 起）
- **觀測通道**：各落子回應及最後一手後 `savedGame(R)`
- **預期輸出**：末手前皆 `in_progress`；末手 42 回 200，`room.status=finished`、`game.result=connect_four`、勝方 小華、`turnNumber=null`、`currentMemberId=null`；唯讀裁定相同
- **必須不變**：末手前已確認棋步是終局棋步的原序前綴
- **預期 Red**：末手結果仍為 in_progress，或滿盤連四錯判 draw
- **需求依據**：undefined

#### BE-19 終局鎖定

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後接受新落子
- **前置條件**：Fixture「七手終局」
- **輸入**：小華送新操作 60、G、手數 8、欄 3
- **觀測通道**：HTTP 回應；第一個 `savedGame(R)`
- **預期輸出**：409 `GAME_FINISHED`
- **必須不變**：原 7 手、`connect_four` 和小明勝方不變
- **預期 Red**：已有勝方仍增加到 8 手
- **需求依據**：undefined

#### BE-20 會員同步讀回房間

- **類型**：Acceptance Journey
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止雙方同步讀到不同已確認棋局
- **前置條件**：Fixture「一手棋」
- **輸入**：在 T0 小明、小華各送一次同步，空請求主體
- **觀測通道**：兩個 HTTP 回應
- **預期輸出**：200；相同 R、G、盤面、手數 1、下一位小華；各自 `youMemberId` 為自己的 ID
- **必須不變**：棋步、先手與結果
- **預期 Red**：對手回應仍是空盤
- **需求依據**：undefined

#### BE-21 等候離房釋位與清準備

- **類型**：Acceptance Journey
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止釋位後把舊準備帶進補位的配對
- **前置條件**：Fixture「雙席房」；小明操作 3 準備
- **輸入**：小華送操作 10 離房並重送；小美以操作 11、C、暱稱小美加入
- **觀測通道**：離房及加入 HTTP 回應；第一個 `members(R)` 在補位前
- **預期輸出**：離房 200，重送同收據且 `room=null`；首讀恰好小明且未準備；小美加入 201，恰好小明、小美且皆未準備、無棋局
- **必須不變**：小明的席位與房間 R、C
- **預期 Red**：補位前小明仍準備，或小華重送移除了小明
- **需求依據**：undefined

#### BE-22 最後一人離開後舊碼失效

- **類型**：Acceptance Journey
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止空房的舊碼再次放行
- **前置條件**：Fixture「單席房」
- **輸入**：小明操作 10 離房；小美操作 11 以 C 加入
- **觀測通道**：HTTP 回應；`members(R)`
- **預期輸出**：離房 200；加入 404 `ROOM_NOT_FOUND`；有效席位為空
- **必須不變**：無，最後一席是此操作要移除的資料
- **預期 Red**：小美用舊碼取得席位
- **需求依據**：undefined

#### BE-23 房外身分不能準備或落子或離房

- **類型**：Acceptance Journey
- **介面／seam**：B1、B2、B3／房間的 `ready`、`moves`、`leave` HTTP 路徑
- **意圖**：防止房外身分命令變更成員或棋局
- **前置條件**：Fixture「雙席房」驗準備和離開；Fixture「空盤」驗落子；三次各自重建
- **輸入**：小美使用自己的 Bearer，向 R 的 `/api/online/rooms/{roomId}/ready`、`/api/online/rooms/{roomId}/leave` 各送操作 64；向 `/api/online/rooms/{roomId}/moves` 送操作 64、G、手數 1、欄 1
- **觀測通道**：HTTP 回應及首次 `members(R)`、`savedGame(R)`
- **預期輸出**：403 `ROOM_FORBIDDEN`；不回傳房或棋局快照
- **必須不變**：兩席、準備值、既有棋局及棋步與時點基準
- **預期 Red**：訪客被拒前已改寫席位或落了一手
- **需求依據**：undefined

#### FE-01 雙頁建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人房間與棋盤
- **意圖**：防止兩頁無法完成同一盤七手直連四
- **前置條件**：環境「瀏覽器」與「固定先手」
- **輸入**：
  1. 小明選「線上雙人」，於「暱稱」輸入小明，按「建立房間」。小華在獨立頁面填小華及小明畫面房碼，按「加入房間」。
  2. 兩頁各按「準備」。
  3. 小明選第 1 欄，記錄 B2 成功確認時點並讀對手畫面。
  4. 等待各手確認後輪流選 2,1,2,1,2,1。
- **觀測通道**：獨立兩頁的房碼、座位、棋盤、回合文字、可操作欄位與結果；B2 第 1 手成功回應及對手畫面的單調時間
- **預期輸出**：
  1. 兩頁顯示同一房碼、小明與小華各自的席位。
  2. 兩頁同一 6×7 空盤及同一先手；小明可落，小華各欄停用。
  3. 兩頁底列第 1 欄是小明棋，手數 1；對手從成功確認起 ≤2 秒看到該棋、手數和「輪到你了」，小明顯示「等待對手落子」。
  4. 終局手數 7，第 1 欄底起連四均為小明棋，第 2 欄底起三顆小華棋；兩頁顯示「小明獲勝」且各欄停用。
- **必須不變**：同一房碼、暱稱和席位保留至終局
- **預期 Red**：一頁沒有第七手成果或顯示不同勝方；第一手超過門檻才顯示對手回合
- **需求依據**：undefined

#### FE-02 舊同步回應不得回退棋盤

- **類型**：Acceptance Journey
- **介面／seam**：F2／同房同步後的棋盤與回合
- **意圖**：防止較晚到達的舊版本覆蓋新盤
- **前置條件**：Fixture「瀏覽器開局」
- **輸入**：保留小華的一份真 B3 空盤回應；讓小明於第 1 欄落子並讓新快照先到小華；隨後交付原空盤回應
- **觀測通道**：小華頁面；兩份公開 HTTP 回應及送達順序
- **預期輸出**：首個新版本使手數 1、底列第 1 欄有小明棋、顯示「輪到你了」；舊版本抵達後三值仍相同
- **必須不變**：較新畫面中的房碼、盤面、手數與行棋者
- **預期 Red**：舊回應後棋子消失、手數回到 0
- **需求依據**：undefined

#### FE-03 線上桌遊外觀

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／棋盤畫面
- **意圖**：防止線上棋子或整體樣式逸離 UI 規劃
- **前置條件**：Fixture「瀏覽器開局」
- **輸入**：小明以可聚焦欄按鈕在欄 1 下棋，小華在欄 2 下棋
- **觀測通道**：公開畫面、按鈕焦點及計算樣式
- **預期輸出**：背景 #0B1630；兩種棋子對應座位且用 #F76472、#FFD15C；字體堆疊 `system-ui, -apple-system, BlinkMacSystemFont, sans-serif`
- **必須不變**：兩席暱稱與棋色映射
- **預期 Red**：棋子無法分辨或失去指定樣式
- **需求依據**：undefined

#### FE-04 同機雙人仍可輪替

- **類型**：Acceptance Journey
- **介面／seam**：F1／同機雙人
- **意圖**：防止模式選單改動使同機雙人無法落子
- **前置條件**：環境「瀏覽器」
- **輸入**：點「同機雙人」後依序點第 1、2 欄
- **觀測通道**：公開棋盤及輪替畫面
- **預期輸出**：底列第 1、2 欄各有一顆不同色棋，紅黃輪替
- **必須不變**：無，進入模式前無盤
- **預期 Red**：只能落第一手，第二方不能落子
- **需求依據**：undefined

#### FE-05 人機模式仍能走棋

- **類型**：Acceptance Journey
- **介面／seam**：F1／人機對戰
- **意圖**：防止模式選單改動讓電腦無法完成回合
- **前置條件**：環境「瀏覽器」
- **輸入**：點「人機對戰」，玩家在第 1 欄落一手
- **觀測通道**：公開棋盤與玩家、電腦席位顯示
- **預期輸出**：棋盤有玩家第 1 欄底列一顆，接著新增一顆合法電腦棋；電腦走棋時停止玩家輸入
- **必須不變**：玩家原落點維持
- **預期 Red**：玩家落子後無合法電腦回合
- **需求依據**：undefined

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：DB-04。

#### DB-04 到期者的落子先保存逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止到期者的落子回應前漏存應有逾時裁定
- **前置條件**：Fixture「Store 一手盤」；環境「無 HTTP 的 Store」；小明最後同步 +29 秒，T0+30 秒輪小華且他到期；先唯讀確認仍未裁定
- **輸入**：於 T0+30 秒只執行一次 小華 的 `play`，傳原席位的身分摘要與房間 UUID、操作 60、原棋局 UUID、手數 2、欄 2、該時刻
- **觀測通道**：目標呼叫回傳或拒絕後，另一連線首先讀 `savedGame(R)`，其次讀 `members(R)`；期間無同步、排程或其他寫入
- **預期輸出**：`timeout`、勝方小明；小華落子未入庫
- **必須不變**：第一手欄 1、手數 1、原席位、棋局 ID 及依前置記錄的最後在線時間
- **預期 Red**：落子被拒但首次唯讀仍是 `in_progress`
- **需求依據**：undefined

#### DB-05 在線者的落子先保存逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止在線者的落子回應前漏存應有逾時裁定
- **前置條件**：Fixture「Store 空盤」；環境「無 HTTP 的 Store」；用 Store 開局空盤（輪小明），小明最後同步 +29 秒，小華到期；先唯讀確認仍未裁定
- **輸入**：於 T0+30 秒只執行一次 小明 的 `play`，傳原席位的身分摘要與房間 UUID、操作 60、原棋局 UUID、手數 1、欄 2、該時刻
- **觀測通道**：目標呼叫回傳或拒絕後，另一連線首先讀 `savedGame(R)`，其次讀 `members(R)`；期間無同步、排程或其他寫入
- **預期輸出**：`timeout`、勝方小明；零手
- **必須不變**：空盤及零手；小明、小華的最後在線時間
- **預期 Red**：回應拒絕但首次只讀仍無裁定，或接受小明第一手
- **需求依據**：undefined

#### DB-06 到期者的離開先保存逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止到期者的離開回應前漏存應有逾時裁定
- **前置條件**：Fixture「Store 一手盤」；環境「無 HTTP 的 Store」；小明最後同步 +29 秒，T0+30 秒小華到期；先唯讀確認仍未裁定
- **輸入**：於 T0+30 秒只執行一次 小華 的 `leave`，傳原席位的身分摘要與房間 UUID、操作 60、該時刻的 Clock
- **觀測通道**：目標呼叫回傳或拒絕後，另一連線首先讀 `savedGame(R)`，其次讀 `members(R)`；期間無同步、排程或其他寫入
- **預期輸出**：`timeout`、勝方小明；小華不能用本操作主動釋席
- **必須不變**：第一手、手數 1 與裁定勝方身份來源；仍在房席位的原在線時間
- **預期 Red**：首讀是 resignation 或沒有已存結果
- **需求依據**：undefined

#### DB-07 在線者的離開先保存逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止在線者的離開回應前漏存應有逾時裁定
- **前置條件**：Fixture「Store 一手盤」；環境「無 HTTP 的 Store」；小明最後同步 +29 秒，T0+30 秒小華到期；先唯讀確認仍未裁定
- **輸入**：於 T0+30 秒只執行一次 小明 的 `leave`，傳原席位的身分摘要與房間 UUID、操作 60、該時刻的 Clock
- **觀測通道**：目標呼叫回傳或拒絕後，另一連線首先讀 `savedGame(R)`，其次讀 `members(R)`；期間無同步、排程或其他寫入
- **預期輸出**：`timeout`、勝方小明，即使離房成功
- **必須不變**：第一手、手數 1 與裁定勝方身份來源；仍在房席位的原在線時間
- **預期 Red**：首讀變成小華因認輸獲勝
- **需求依據**：undefined

#### DB-08 到期者的同步先保存逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止到期者的同步回應前漏存應有逾時裁定
- **前置條件**：Fixture「Store 一手盤」；環境「無 HTTP 的 Store」；小明最後同步 +29 秒，T0+30 秒小華到期；先唯讀確認仍未裁定
- **輸入**：於 T0+30 秒只執行一次 小華 的 `sync`，傳原席位的身分摘要與房間 UUID、該時刻的 Clock
- **觀測通道**：目標呼叫回傳或拒絕後，另一連線首先讀 `savedGame(R)`，其次讀 `members(R)`；期間無同步、排程或其他寫入
- **預期輸出**：`timeout`、勝方小明；小華最後在線仍 T0
- **必須不變**：第一手欄 1、手數 1、原席位、棋局 ID 及依前置記錄的最後在線時間
- **預期 Red**：同步回傳已裁定但首次唯讀無裁定或小華最後在線更新
- **需求依據**：undefined

#### DB-09 尚可返回者的同步先保存逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止尚可返回者的同步回應前漏存應有逾時裁定
- **前置條件**：Fixture「Store 一手盤」；環境「無 HTTP 的 Store」；小明最後同步 +15 秒，在 +30 秒時仍離線且小華到期；先唯讀確認仍未裁定
- **輸入**：於 T0+30 秒只執行一次 小明 的 `sync`，傳原席位的身分摘要與房間 UUID、該時刻的 Clock
- **觀測通道**：目標呼叫回傳或拒絕後，另一連線首先讀 `savedGame(R)`，其次讀 `members(R)`；期間無同步、排程或其他寫入
- **預期輸出**：`timeout`、勝方小明；只有小明最後在線等於 T0+30 秒
- **必須不變**：已保存的第一手及小華最後在線 T0
- **預期 Red**：讀回結果未裁定或勝方不是小明
- **需求依據**：undefined

#### DB-10 定時評估直接保存雙逾期作廢

- **類型**：Acceptance Journey
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`
- **意圖**：防止定時評估只計算而不保存作廢
- **前置條件**：Fixture「Store 一手盤」；環境「無 HTTP 的 Store」；雙方最後在線 T0
- **輸入**：時鐘推至 T0+30 秒，只呼叫一次 `assessRooms(該時鐘)`
- **觀測通道**：第一個讀取是另一連線的 `savedGame(R)`；`members(R)`
- **預期輸出**：保存 `void` 且勝方 `null`
- **必須不變**：原第一手、手數及雙方最後在線時間 T0
- **預期 Red**：評估後仍只讀到 `in_progress`
- **需求依據**：undefined

#### BE-24 主動離開判認輸

- **類型**：Acceptance Journey
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止有效離房沒有判對手獲勝
- **前置條件**：Fixture「一手棋」；T0 兩人在線
- **輸入**：小明送操作 61 離房；重送同操作
- **觀測通道**：HTTP 兩份回應與第一個 `savedGame(R)`；小華的同步快照於唯讀取證後取得
- **預期輸出**：200、重送同收據且 `room=null`；首次保存 `resignation`、勝方小華；同步 `finished` 且下一手與當前玩家皆空
- **必須不變**：原第一手與棋局 ID
- **預期 Red**：首次保存仍未裁定，或勝方成小明
- **需求依據**：undefined

#### BE-25 5 秒門檻暫離

- **類型**：Acceptance Journey
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止暫離門檻提前或延遲
- **前置條件**：Fixture「一手棋」；小華 T0+4 秒同步，小明最後 T0
- **輸入**：小華分別於 T0+4.999 秒、T0+5.000 秒發送無主體的同步；兩次均無小明請求
- **觀測通道**：兩次 HTTP 回應；`members(R)`
- **預期輸出**：前者 `playing`、小明 `online`；後者 `paused`、小明 `away`
- **必須不變**：棋盤、手數、未終局結果；小明最後在線 T0
- **預期 Red**：正好 5 秒仍顯示 playing
- **需求依據**：undefined

#### BE-26 暫停拒絕輪到的在線玩家

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止對手暫離時還能行棋
- **前置條件**：Fixture「一手棋」；小華於 +4 秒同步；於 +5 秒小明暫離，輪小華
- **輸入**：小華送操作 60、G、手數 2、欄 2
- **觀測通道**：HTTP 回應；首先 `savedGame(R)`、`members(R)`
- **預期輸出**：409 `GAME_PAUSED`
- **必須不變**：原第一手、手數 1、`in_progress`、兩席最後在線
- **預期 Red**：回 200 或拒絕後多一手
- **需求依據**：undefined

#### BE-27 29.999 秒原席位可續

- **類型**：Acceptance Journey
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止合法返回被提前當作逾期
- **前置條件**：Fixture「一手棋」；小華維持同步（+4、+8、+12、+16、+20、+24、+28 秒），小明停在 T0
- **輸入**：小明於 +29.999 秒用原憑證同步
- **觀測通道**：HTTP 回應；`members(R)`
- **預期輸出**：200，`canAct=true`、`playing`、小明 `online`；仍輪小華，小明最後在線為該時刻
- **必須不變**：房間、席位、盤面、手數 1 與結果
- **預期 Red**：把 29.999 秒視為 `expired`
- **需求依據**：undefined

#### BE-28 重啟保留原身分和最後確認盤

- **類型**：Acceptance Journey
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟丟失原房或重設重連期限
- **前置條件**：Fixture「一手棋」；兩人 T0 同步；T0+20 秒停止服務並用同一 DB 重啟
- **輸入**：+20 秒重啟後第一個請求前唯讀 `members`；小華先同步、小明 +21 秒以原憑證同步
- **觀測通道**：重啟後首次唯讀與兩次真 HTTP 快照
- **預期輸出**：首次讀雙席最後在線仍 T0；小明回 `playing`、原房 R、原席 ID、G、手數 1、原第一手、輪小華
- **必須不變**：已確認棋步、房、席與結果
- **預期 Red**：重啟後首次讀不到席、期限變動或回到空盤
- **需求依據**：undefined

#### BE-29 房碼不能取代原身分

- **類型**：Acceptance Journey
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外訪客用房碼接管原席
- **前置條件**：Fixture「一手棋」；+5 秒小明暫離，小華 +4 秒同步
- **輸入**：小美送操作 61、C、暱稱小明加入，再用小美的 Bearer 同步 R
- **觀測通道**：HTTP 回應與 `members(R)`
- **預期輸出**：加入被拒且沒有原席，狀態碼 409；同步 403 `ROOM_FORBIDDEN` 且無房間快照
- **必須不變**：兩席 ID、原最後在線與既有棋步
- **預期 Red**：小美獲取小明 ID 或同步讀到房間
- **需求依據**：undefined

#### BE-30 已過期玩家同步不續期

- **類型**：Acceptance Journey
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止到期者重連重設最後在線時間
- **前置條件**：Fixture「一手棋」；小華最後同步 +15 秒，小明 T0
- **輸入**：小明 +30 秒、+31 秒均用原憑證同步
- **觀測通道**：每次 HTTP 回應後立即 `members(R)`；最後 `savedGame(R)`
- **預期輸出**：兩次 200、`paused`、`canAct=false`；小明 `expired`、小華 `away`、未終局；兩次均讀到小明 T0
- **必須不變**：既有棋步、小華最後在線 +15 秒
- **預期 Red**：第一次同步後小明期限重設或能操作
- **需求依據**：undefined

#### BE-31 另一席在期限內返回後獲勝

- **類型**：Acceptance Journey
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚有期限的對手返回後未得逾時勝
- **前置條件**：Fixture「一手棋」；小明 T0、小華 +15 秒；+30 秒由小明同步得到 `paused`
- **輸入**：小華於 +31 秒同步，然後小明 +32 秒再同步
- **觀測通道**：兩次 HTTP 回應及第一次回應後 `savedGame(R)`
- **預期輸出**：小華回 `finished`、`timeout`、勝方小華；小明讀到同一結果且不可操作
- **必須不變**：棋步、手數 1、小明最後在線 T0
- **預期 Red**：小華返回後仍暫停或原到期者獲勝
- **需求依據**：undefined

#### BE-32 雙方各自到期作廢

- **類型**：Acceptance Journey
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止第二席到期時被誤判為勝方
- **前置條件**：Fixture「一手棋」；小明 T0、小華 +15 秒，+30 秒由小明同步得到 `paused`
- **輸入**：小華在 T0+45 秒同步；小明 +46 秒同步
- **觀測通道**：HTTP 回應；首次回應後 `savedGame(R)`
- **預期輸出**：200、`finished`、`void`、勝方 `null`；兩席都 `expired`，重回不改判
- **必須不變**：棋步、手數及兩席最後在線時間
- **預期 Red**：第二席在正好 30 秒仍獲取勝方或續期
- **需求依據**：undefined

#### BE-33 到期者落子適用逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期者落子繞過既有的逾時規則
- **前置條件**：Fixture「一手棋」；小明於 +29 秒同步，小華上次 T0；到 T0+30 秒時停止其他客戶端請求
- **輸入**：小華於 +30 秒送操作 64、G、手數 2、欄 2
- **觀測通道**：HTTP 回應；收到後立即 `savedGame(R)` 與 `members(R)`。此組觀測得端點與已保存結果，排程歸因見 D2、D3 Store 案
- **預期輸出**：403 `RECONNECT_EXPIRED`；已保存 `timeout`，勝方小明
- **必須不變**：原棋步、手數及仍在房席位的最後在線時間
- **預期 Red**：HTTP 接受已逾期者操作，或勝方／結果被該動作改寫
- **需求依據**：undefined

#### BE-34 在線對手落子適用逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止在線對手落子繞過既有的逾時規則
- **前置條件**：Fixture「空盤」；小明於 +29 秒同步，小華上次 T0；到 T0+30 秒時停止其他客戶端請求
- **輸入**：小明於 +30 秒送操作 64、G、手數 1、欄 2
- **觀測通道**：HTTP 回應；收到後立即 `savedGame(R)` 與 `members(R)`。此組觀測得端點與已保存結果，排程歸因見 D2、D3 Store 案
- **預期輸出**：409 `GAME_FINISHED`；已保存 `timeout`，勝方小明
- **必須不變**：原棋步、手數及仍在房席位的最後在線時間
- **預期 Red**：HTTP 接受已逾期者操作，或勝方／結果被該動作改寫
- **需求依據**：undefined

#### BE-35 到期者離房適用逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止到期者離房繞過既有的逾時規則
- **前置條件**：Fixture「一手棋」；小明於 +29 秒同步，小華上次 T0；到 T0+30 秒時停止其他客戶端請求
- **輸入**：小華於 +30 秒送操作 64
- **觀測通道**：HTTP 回應；收到後立即 `savedGame(R)` 與 `members(R)`。此組觀測得端點與已保存結果，排程歸因見 D2、D3 Store 案
- **預期輸出**：403 `RECONNECT_EXPIRED`；已保存 `timeout`，勝方小明
- **必須不變**：原棋步、手數及仍在房席位的最後在線時間
- **預期 Red**：HTTP 接受已逾期者操作，或勝方／結果被該動作改寫
- **需求依據**：undefined

#### BE-36 在線對手離房適用逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止在線對手離房繞過既有的逾時規則
- **前置條件**：Fixture「一手棋」；小明於 +29 秒同步，小華上次 T0；到 T0+30 秒時停止其他客戶端請求
- **輸入**：小明於 +30 秒送操作 64
- **觀測通道**：HTTP 回應；收到後立即 `savedGame(R)` 與 `members(R)`。此組觀測得端點與已保存結果，排程歸因見 D2、D3 Store 案
- **預期輸出**：200、裁定維持 `timeout`；已保存 `timeout`，勝方小明
- **必須不變**：原棋步、手數及仍在房席位的最後在線時間
- **預期 Red**：HTTP 接受已逾期者操作，或勝方／結果被該動作改寫
- **需求依據**：undefined

#### BE-37 暫離玩家的落子不續期

- **類型**：Acceptance Journey
- **介面／seam**：B2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.members`
- **意圖**：防止暫離中的行棋者靠落子確認在線
- **前置條件**：Fixture「一手棋」；輪小華；小明 +4 秒同步，小華最後 T0
- **輸入**：小華 +5 秒送操作 64、G、手數 2、欄 2
- **觀測通道**：HTTP 回應；第一個 `members(R)` 和 `savedGame(R)`
- **預期輸出**：409 `GAME_PAUSED`
- **必須不變**：小華最後在線 T0、小明 +4 秒、棋盤第一手及結果 `in_progress`
- **預期 Red**：小華最後在線更新或棋盤新增一手
- **需求依據**：undefined

#### BE-38 暫離玩家主動離開仍認輸

- **類型**：Acceptance Journey
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止未到期的暫離者主動離房被當成同步返回
- **前置條件**：Fixture「一手棋」；小華最後 T0，小明 +4 秒同步
- **輸入**：小華 +5 秒以原憑證送操作 64 離房
- **觀測通道**：HTTP 回應；首次 `savedGame(R)` 及 `members(R)`
- **預期輸出**：200；`resignation` 小明勝，原離席者不在有效席位中
- **必須不變**：第一手與手數；小明最後在線 +4 秒
- **預期 Red**：變成 playing、沒有認輸裁定或小明誤成輸方
- **需求依據**：undefined

#### FE-06 隔離連線後原位續局及逾期裁定

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／雙頁棋盤、斷線與重整
- **意圖**：防止前端在短斷或到期後顯示錯誤狀態
- **前置條件**：Fixture「瀏覽器開局」；環境「邊界時間」；各分支獨立重建
- **輸入**：
  1. 小明下第 1 欄，兩頁確認。記下小明最後一次成功同步時點，自該次開始隔離小明頁面網路。
  2. 小華維持同步；小明最後同步後到 +5 秒，等下一個已確認狀態到達小華。
  3. 恢復分支於 +20 秒恢復小明原頁網路並重整。逾時分支持續隔離至 +30 秒，讓小華同步後再恢復小明原頁並重整。
- **觀測通道**：兩頁盤面、手數、回合和欄位可用狀態；本機公開同步回應
- **預期輸出**：
  1. 兩頁同一盤第一手、仍輪小華。
  2. 小華顯示「等待重連」，原第一手且各欄停用。
  3. 恢復分支取回原房原席，兩頁同手數 1 且小華可落；逾時分支兩頁顯示小華逾時獲勝，均不能落子。
- **必須不變**：原確認第一手及兩人顯示身份
- **預期 Red**：原頁重整後丟掉第一手、逾時者仍可落子或兩頁結果不同
- **需求依據**：undefined

#### FE-07 主動離開提示及結果

- **類型**：Acceptance Journey
- **介面／seam**：F3／離房與終局
- **意圖**：防止對手看不到主動離開的結果
- **前置條件**：Fixture「瀏覽器開局」
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」
- **觀測通道**：小明的確認文字與小華棋盤、結果
- **預期輸出**：確認後小華顯示「小華獲勝。小明已認輸」，各欄停用
- **必須不變**：小華的房間與原空盤
- **預期 Red**：小華仍可落子或看不到認輸結果
- **需求依據**：undefined

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：BE-39。

#### BE-39 送出後按房內順序讀回

- **類型**：Acceptance Journey
- **介面／seam**：B4、D4／`POST`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止雙方讀到不同的已保存聊天順序
- **前置條件**：Fixture「一手棋」；T0 兩席在線
- **輸入**：小明操作 70 送 `messageText="你好"`；確認後小華操作 71 送 `messageText="換你了"`；小明與小華各讀一次
- **觀測通道**：兩份 POST 回應、雙方 GET 回應；`savedGame(R)`、`members(R)`
- **預期輸出**：200；雙方 GET `messages` 有序等於 [序號 1、小明、你好；序號 2、小華、換你了]，作者 ID 來自房內席位
- **必須不變**：原棋步、回合與最後在線 T0
- **預期 Red**：兩頁讀到順序或作者不一致，或 API 正確但保存後棋局被變更
- **需求依據**：undefined

#### BE-40 房外訪客不能讀聊天室

- **類型**：Acceptance Journey
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止非會員讀到房內訊息
- **前置條件**：Fixture「兩則聊天」；小美有 C 及自己的 Bearer
- **輸入**：小美向 R GET，無主體
- **觀測通道**：小美的 HTTP 回應；小明第一個唯讀 GET
- **預期輸出**：403 `ROOM_FORBIDDEN`，整份回應不含房間快照或任何該房訊息
- **必須不變**：原兩筆訊息及相同順序
- **預期 Red**：小美讀到內容或會員清單新增外來訊息
- **需求依據**：undefined

#### BE-41 房外訪客不能寫聊天室

- **類型**：Acceptance Journey
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止非會員寫到房內訊息
- **前置條件**：Fixture「兩則聊天」；小美有 C 及自己的 Bearer
- **輸入**：小美向 R POST，操作 72、`messageText="外來訊息"`
- **觀測通道**：小美的 HTTP 回應；小明第一個唯讀 GET
- **預期輸出**：403 `ROOM_FORBIDDEN`，整份回應不含房間快照或任何該房訊息
- **必須不變**：原兩筆訊息及相同順序
- **預期 Red**：小美讀到內容或會員清單新增外來訊息
- **需求依據**：undefined

#### BE-42 純空白遭拒

- **類型**：Acceptance Journey
- **介面／seam**：B4／`POST`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息空白檢查漏掉分支
- **前置條件**：Fixture「兩則聊天」
- **輸入**：小華操作 72；`messageText` 為 "  "（兩個 U+0020）；另以空字串重建測試
- **觀測通道**：回應；第一個會員 GET
- **預期輸出**：400；兩個空格回 `MESSAGE_BLANK`
- **必須不變**：既有兩則及其順序
- **預期 Red**：空白文字新增成第 3 則
- **需求依據**：undefined

#### BE-43 字數上限以 Unicode 碼位判定

- **類型**：Acceptance Journey
- **介面／seam**：B4／`POST`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息長度界線判錯
- **前置條件**：Fixture「兩則聊天」
- **輸入**：小華操作 72；`messageText` 為 個別重建後送 `😀` 1、99、100、101 次組成的四種字串
- **觀測通道**：回應；第一個會員 GET
- **預期輸出**：1、99、100 回 200 且 GET 第 3 則原樣；101 回 400 `MESSAGE_TOO_LONG` 且無第 3 則
- **必須不變**：既有兩則及其順序
- **預期 Red**：100 個 Unicode 碼位因當成 200 個 UTF-16 單位而被拒，或 101 被接受
- **需求依據**：undefined

#### BE-44 同一則訊息只保存一次

- **類型**：Acceptance Journey
- **介面／seam**：B4、D4／`POST`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一請求重送新增聊天副本
- **前置條件**：Fixture「兩則聊天」
- **輸入**：小明平行送兩份操作 72、`messageText="再一手"`，收到一次 200 後再重送
- **觀測通道**：HTTP 收據；首輪後及重送後分別用小華 GET
- **預期輸出**：收據相同，第三筆內容是「再一手」、序號 3；永久只增加一筆
- **必須不變**：原兩則順序與作者
- **預期 Red**：會員看到兩筆「再一手」，或重送傳回不同序號
- **需求依據**：undefined

#### BE-45 同一操作識別的不同內容衝突

- **類型**：Acceptance Journey
- **介面／seam**：B4、B2／`POST /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重用操作身分後執行不同命令
- **前置條件**：Fixture「兩則聊天」；操作 71 屬小華、原內容「換你了」，現仍輪小華
- **輸入**：各自重建後，小華用操作 71 改送「改字」、或向 R 送 G 手數 2 欄 2、或改送第二個同樣由小華具合法會籍的房間並維持原文
- **觀測通道**：兩房 HTTP 回應；第一個會員 GET 和 `savedGame(R)`
- **預期輸出**：409 `OPERATION_CONFLICT`
- **必須不變**：原兩則訊息、原順序及原第一手；第二個房間的訊息清單仍空
- **預期 Red**：換文字、動作或房間後仍提交成功
- **需求依據**：undefined

#### BE-46 重新啟動讀回已保存的終局與聊天

- **類型**：Acceptance Journey
- **介面／seam**：B3、B4、D2、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟只恢復部分已確認房內資料
- **前置條件**：Fixture「兩則聊天」；輪流補欄 2,1,2,1,2,1 成七手直連四；所有操作在 T0
- **輸入**：保留同一 DB，在 +10 秒重啟 HTTP；先由小華 GET 訊息，再以雙方原 Bearer 同步
- **觀測通道**：第一次 GET 與原身分的雙方真 HTTP 快照
- **預期輸出**：`messages` 保留序號與原文；原房、兩席、棋局、完整 7 手、`connect_four`、小明勝、回合空值皆與重啟前相同
- **必須不變**：原房、原席、已確認的棋步、終局與聊天順序
- **預期 Red**：聊天室回空清單，或終局重啟後又可行棋
- **需求依據**：undefined

#### BE-47 暫離者送訊息不替代同步

- **類型**：Acceptance Journey
- **介面／seam**：B4、D3／`POST`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members`
- **意圖**：防止暫離者發送訊息繞過重連資格或續期
- **前置條件**：Fixture「兩則聊天」；小明最後 T0，小華在輸入時點前 1 秒同步；之後其他用戶端停送同步
- **輸入**：小明 於 T0+5 秒用操作 72 發「仍在嗎」
- **觀測通道**：HTTP 回應；立即由獨立連線讀 `savedGame(R)`、`members(R)`；小華 GET 為唯讀訊息觀測。逾時寫入者的隔離缺口見風險段
- **預期輸出**：200；唯讀清單新增第 3 則，依房內會籍可送信但仍未返回；唯讀結果 `in_progress`
- **必須不變**：原第一手、手數、已有兩則訊息及雙方最後在線時間
- **預期 Red**：讀到新最後在線時間、已過期者寫入訊息或裁定被改寫
- **需求依據**：undefined

#### BE-48 已到期者送訊息不替代同步

- **類型**：Acceptance Journey
- **介面／seam**：B4、D3／`POST`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members`
- **意圖**：防止已到期者發送訊息繞過重連資格或續期
- **前置條件**：Fixture「兩則聊天」；小明最後 T0，小華在輸入時點前 1 秒同步；之後其他用戶端停送同步
- **輸入**：小明 於 T0+30 秒用操作 72 發「仍在嗎」
- **觀測通道**：HTTP 回應；立即由獨立連線讀 `savedGame(R)`、`members(R)`；小華 GET 為唯讀訊息觀測。逾時寫入者的隔離缺口見風險段
- **預期輸出**：403 `RECONNECT_EXPIRED`；會員唯讀清單維持原兩則，已保存勝方為小華；唯讀結果 `timeout`
- **必須不變**：原第一手、手數、已有兩則訊息及雙方最後在線時間
- **預期 Red**：讀到新最後在線時間、已過期者寫入訊息或裁定被改寫
- **需求依據**：undefined

#### BE-49 仍在線者送訊息不替代同步

- **類型**：Acceptance Journey
- **介面／seam**：B4、D3／`POST`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members`
- **意圖**：防止仍在線者發送訊息繞過重連資格或續期
- **前置條件**：Fixture「兩則聊天」；小明最後 T0，小華在輸入時點前 1 秒同步；之後其他用戶端停送同步
- **輸入**：小華 於 T0+30 秒用操作 72 發「仍在嗎」
- **觀測通道**：HTTP 回應；立即由獨立連線讀 `savedGame(R)`、`members(R)`；小華 GET 為唯讀訊息觀測。逾時寫入者的隔離缺口見風險段
- **預期輸出**：200；唯讀清單新增第 3 則，已保存勝方為小華；唯讀結果 `timeout`
- **必須不變**：原第一手、手數、已有兩則訊息及雙方最後在線時間
- **預期 Red**：讀到新最後在線時間、已過期者寫入訊息或裁定被改寫
- **需求依據**：undefined

#### FE-08 雙人訊息與房外隔離及原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4／聊天清單及重整
- **意圖**：防止重整破壞房內訊息順序或暴露給訪客
- **前置條件**：Fixture「瀏覽器開局」；另開小美獨立頁
- **輸入**：
  1. 小明於第 1 欄落子。小明輸入「你好」並傳送，小華收到後回「換你了」。
  2. 重整小華原頁；小美僅用房碼嘗試加入，並以小美的 Bearer 向公開 GET 讀該房聊天。
  3. 小明傳送 `<b>將軍</b>`。
- **觀測通道**：雙方公開棋盤與聊天清單；小美頁面及公開 GET 回應
- **預期輸出**：
  1. 兩頁按 [小明、你好；小華、換你了] 顯示，原第一手及輪小華不受聊天影響。
  2. 小華原頁顯示相同房、席及兩則原順序。小美頁面顯示 0 則房內訊息，GET 403。
  3. 兩個成員頁面最後一項文字為 `<b>將軍</b>`，清單項目內無由這段訊息產生的 `b` 元素。
- **必須不變**：第 1 手落點、手數、回合及前兩則訊息順序
- **預期 Red**：一頁在重整後順序改變，訪客讀到任一則，或標記被當作畫面元素
- **需求依據**：undefined

#### FE-09 聊天無效內容有提示

- **類型**：Acceptance Journey
- **介面／seam**：F4／聊天輸入與提示
- **意圖**：防止無效聊天輸入缺少可理解的錯誤回饋
- **前置條件**：Fixture「瀏覽器開局」；小明先送「你好」，雙方已讀到
- **輸入**：小華各自重建後輸入兩個空格、101 個「好」並嘗試傳送
- **觀測通道**：聊天輸入區、清單
- **預期輸出**：分別顯示「請輸入訊息」「訊息最多 100 字」，草稿保持原值
- **必須不變**：原一則訊息與清單順序
- **預期 Red**：清單新增訊息或畫面無對應錯誤提示
- **需求依據**：undefined

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機兩個前景頁面，落子確認後 2 秒內顯示該手與新回合 | Acceptance Journey | FE-01 | 單次固定門檻可直接斷言；規格未要求統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |


- SC-001、SC-002、NFR-001 和 FR-017、FR-018 驗收依畫面、時間或既有模式，不從 MySQL／HTTP 推斷。SC-003 的同操作真併行及 FR-016 的跨動作、跨房間收據驗證留在後端；前端結果仍由旅程驗證。
- 兩項跨故事情境對應 BE-46（原身分重啟保留棋局、席位、結果、訊息）與 BE-03、BE-06、BE-12、BE-19、BE-21、BE-23、DB-04～10、BE-40～45（權限、同時／重送及唯一裁定）。

## 風險與未涵蓋

- **定時寫入歸因**。參考的 `OnlinePresenceScheduler.java` 宣告啟用排程；提供的 HTTP 環境只能注入 Clock、重啟並保留 DB，沒有證據能控制第一個定時 tick。BE-33～36、BE-48／49 的 HTTP 回應與獨立讀回仍驗合約最終可見結果。DB-04～10 在不啟 HTTP 的 Store 邊界隔離來源；它們不證明真路由接線，也不證明 HTTP 路由本身完成裁定。尤其發訊息未有等價的可隔離公開候選，BE-48／49 無法區分 POST 漏寫後由排程先補齊，直到有獨立定時控制或可驗證的寫入順序。單靠 Clock、事後同步或等背景 tick 均不能補足。
- **跨請求的競合**。同操作並送驗證唯一提交及結果；沒有交易排序控制證據時，不要求特定准入勝者、先完成者或聲稱能重現任意鎖定交錯。回應遺失後重送以原已確認收據驗證；參考未提供可控的 MySQL 中途故障點，未證明各階段的部分寫入回滾。
- **原模式與提示**。既有 AI 策略和更細的同機玩法未隨此 spec 提供可執行基準，FE-04／05 只驗文件中的原有入口及回合。HTTP 的共用 Error 提示只指定可理解的繁體中文，案例用明定錯誤碼及 UI 已有文案，未鎖定其他句子。
- **實作狀態**。Store 方法、時鐘及 HTTP 參考入口的完整接線未執行驗證；計畫僅以本專案的規格和宣告為依據。
