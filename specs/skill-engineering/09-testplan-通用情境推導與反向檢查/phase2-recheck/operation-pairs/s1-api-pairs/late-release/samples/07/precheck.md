# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史清單依 `spec.md` 排除，首版沒有這些入口。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房間、席位及棋局的公開入口 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 以房內已確認棋局驗證暫停、返回與裁定 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 沿用房內身分與棋局，並使用 US2 驗證的到期與原席恢復前提 |

- 資料庫案例先驗公開存取，後端案例驗真服務與 MySQL，旅程驗跨頁操作。規則例外留在最接近可觀測效果的層級。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O1、O5、§4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove | US1 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom | US1、US2 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D1 | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D2 | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D3 | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D4 | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium、獨立 BrowserContext、隔離後端 | `npm --prefix connect-four/frontend run test:e2e` |

組別依 `techstack.md` 與 `research.md` §4。HTTP 欄位依合約，畫面提示依 UI 規劃。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| `OnlineRoomStore.createRoom`、`addMember`、`members`、`createGame`、`addMove`、`moves`、`savedGame` | D1、D2、D3 | US1、US2 | 席位、在線時間、棋步及裁定讀回錯誤；其中 `members`、`moves`、`savedGame` 可作首次唯讀取證 | HTTP 接線及實際權限 |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`play`、`leave`、`sync`、`assessRooms` | D1、D2、D3 | US1、US2 | 以各命令的原房間與原憑證雜湊直接驗交易；`assessRooms` 是獨立定時寫入者 | Bearer 解析、HTTP 欄位、服務層可能另做的裁定與訊息裁剪 |
| `OnlineRoom.play`、`snapshot`、`evaluate`、`checkIn`、`resign`、`finish` | B2、B3 | US1、US2 | 重力、勝負、門檻的領域結果；`resign` 與 `finish` 可改變結果 | 原席授權、持久化與交易，因此不能取代期限命令 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | US1 | 准入、開局及收據一致性 | 頁面同步 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | US1、US2 | HTTP 行棋資格、去重、裁定和指定回應 | 單憑拒絕回應無法證明保存效果 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | US1、US2、US3 | 原席續局、裁定、認輸、關房與權限 | `sync` 會評估期限並可能更新在線，不能作期限案例的首次獨立讀取 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | US3 | 真 MySQL 上的訊息內容、排序、存取權及去重；GET 只讀訊息 | GET 不顯示棋局裁定；研究未列公開聊天 Store 命令 |

依 `research.md` §3–4，Store 的公開讀取摘錄為 SELECT。直接以同一測試資料庫的連線建 Store 且全程不啟動 HTTP context 時，該 context 的排程與瀏覽器輪詢均不會介入。Store 方法、領域方法與 HTTP 合約是在各案例開發時驗證的邊界，參考宣告只提供簽名與上述讀取證據。服務層候選 `OnlineRoomService.create/join/ready/play/leave/sync` 接原 Authorization，但建構與正式接線證據不完整，不能據此聲稱可獨立啟動並排除排程。控制器沒有可用的替代入口證據。

### 前端畫面測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| 模式選單、建房／入房、準備及候補 | F1 | US1 | 模式遺失、房滿提示、席位及準備顯示錯誤 | 交易鎖和收據寫入來源 |
| 雙頁棋盤、手數、回合與結果 | F2 | US1 | 同步超標、延遲回應覆蓋新盤、終局仍可落子 | 每個狀態的資料庫提交來源 |
| 隔離分頁連線、原頁重整、離房 | F3 | US2 | 等待、續局及終局畫面與原座恢復 | 精確時序下哪個命令保存首次裁定 |
| 聊天輸入、列表、房外頁 | F4 | US3 | 原字串顯示、發訊者、恢復後排序與房外隔離 | 資料庫交易或裁定的寫入來源 |

## 測試資料與環境

### 環境

- **資料庫**：每個案例與參數列使用全新 MySQL 8.4 測試庫，套用 Flyway。重啟案例對同一庫重新啟動服務。應用驗收走隔離 HTTP 8194、Vite 5194。
- **時間**：期限案例基準為 2026-12-13T00:00:00Z（T+0），最後在線時間與命令時點以 UTC 表示。HTTP 採 `research.md` §3–4 的業務時鐘入口，測試前驗證它已接到實際評估路徑。直接 Store 傳固定 Instant 或 Clock。一般後端命令在 T+0 執行。NFR 使用真實單調時間。
- **先手**：小明先手，另以指定小華先手的獨立輸入驗證先手來源；參考測試環境只提供固定抽籤，其他分支控制待開發時驗證。
- **身分與請求**：小明、小華、小美、小傑各用獨立分頁憑證。HTTP 路徑中的 `{roomId}` 和請求內房碼、`gameId` 取建立／開局回應。案例中的 op01、op02 等各對應尾碼 12 位補零的 UUID（如 op01 = `00000000-0000-4000-8000-000000000001`）；同一案例的新操作依序取下一號，重送明寫沿用原號與完整請求。各 Fixture 的 op01～op05 保留給建立步驟；案例新命令由 op06 起。
- **瀏覽器**：每案新開獨立 Chromium BrowserContext，各用自己的 sessionStorage；重整保留同一分頁身分。狀態命令的首次讀取前，以案例規定隔離其他來訪和定時寫入。直接 Store 案例不啟 HTTP 或前景輪詢；HTTP 如無已驗證的排程隔離，執行回應及首次讀回斷言並按風險限制歸因。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 雙席 | 小明與小華在 STORE1，T+0 在線 | 環境「資料庫」；以同一 `OnlineRoomStore.createRoom` 建立測試房間 UUID、房碼 STORE1、小明 UUID、暱稱、本人雜湊及 T+0；`addMember` 使用原房、小華 UUID、暱稱「小華」、YELLOW、本人雜湊、T+0；先以 `members` 確認兩席 | US1 DB-01 之後 |
| Store 一手棋局 | STORE1 小明先手，已下第 1 手欄 1，雙席 T+0 | Fixture「Store 雙席」；以原房一個具名測試棋局 UUID 開 `createGame`，先手小明，T+0；再用 `addMove` 保存第 1 手欄 1 | US1 DB-02 之後 |
| 單席等候房 | 小明建房、尚未準備 | 小明送 `POST /api/online/rooms`，`{operationId:op01,nickname:小明}`，保存房碼、回應房間 id 與成員 id | US1 BE-01 之後 |
| 雙席等候房 | 小明、小華、雙方未準備 | Fixture「單席等候房」加小華 `POST /api/online/rooms/join`，`{operationId:op02,code:建立回應房碼,nickname:小華}` | US1 BE-02 之後 |
| 空盤棋局 | 同房、先手小明、空棋盤 | Fixture「雙席等候房」；小明、小華按順序用 `POST /api/online/rooms/{roomId}/ready`，分別 `{operationId:op03}`、`{operationId:op04}`，保存回應 `game.id` | US1 BE-04 之後 |
| 一手棋局 | 第 1 手紅棋在欄 1 最底、輪小華 | Fixture「空盤棋局」；小明 `POST /api/online/rooms/{roomId}/moves`，`{operationId:op06,gameId:原棋局 id,turnNumber:1,columnNumber:1}` | US1 BE-08 之後 |
| 滿第三欄 | 第 3 欄六顆、無連四、手數 6、輪小明 | Fixture「空盤棋局」；兩席輪流 `POST /api/online/rooms/{roomId}/moves`，第 1 至 6 手操作各新號，原棋局 id、手數 1～6、欄 3 | US1 BE-08 之後 |
| 七手直連四 | 小明直連四、已終局 | Fixture「空盤棋局」；兩席輪流 `POST /api/online/rooms/{roomId}/moves`，原棋局 id、各新號、手數 1～7、欄序 1,2,1,2,1,2,1 | US1 BE-13 之後 |
| 瀏覽器空局 | 小明、小華同房且準備完成，畫面同一空盤 | 兩獨立分頁由「線上雙人」開房及加入，房碼取小明的建房畫面，雙方各按「準備」。先手依環境 | US1 FE-01 之後 |
| 已有一則訊息 | 小明先手已下一手，小明有第一則「早安」 | Fixture「一手棋局」；小明 `POST /api/online/rooms/{roomId}/messages`，`{operationId:op07,messageText:早安}` | US3 BE-33 之後 |

**驗算**：欄 1、2 交替七手使紅棋在欄 1 的第 1～4 列連線。第 3 欄滿欄樣本從底向上紅黃交替，沒有連線。滿盤兩組欄序逐手檢查重力與四方向連線，組 A 第 42 手後無連線，組 B 的小華於第 42 手才連線。T+30 時，最後在線 T+27 的對手僅離線 3 秒，T+10 的對手已暫離 20 秒且仍有 10 秒可返回。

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

- 等於、仍為、相同：比較指定欄位與明列值或操作前基線，物件逐欄比較，棋盤與訊息按陣列索引比較。未列欄位不參與比對。
- 恰好：檢查筆數和值；列明順序時逐筆依序。無、空陣列、null 分別表示無該值、零筆 JSON 陣列及 JSON null。
- 看到文字以指定畫面或元素的可見文字比對；停用表示無法以滑鼠或鍵盤送出；保留原字串以文字內容完全相同比對。
- HTTP 回應比較傳輸狀態及列明欄位；包含表示指定項存在，整份回應不含表示序列化後查無指定資料。首次唯讀是目標命令完成後，任何其他業務命令之前的獨立查詢。
- 2 秒內指同一單調時鐘量得差值不大於 2000 ms。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證

#### DB-01 建房提交後讀回原席

- **類型**：TDD Slice
- **介面／seam**：D1、D3／`OnlineRoomStore.createRoom`、`addMember`、`members`
- **意圖**：防止建房遺失原始席位
- **前置條件**：環境「資料庫、時間」
- **輸入**：以環境固定時間、Store 房碼「STORE1」、具名小明的測試 UUID 與憑證雜湊建房。以相同房間 UUID 查席位。 接著呼叫 `addMember`，傳同房、小華另定的測試 UUID、暱稱「小華」、YELLOW、本人雜湊與 T+0。
- **觀測通道**：每一步提交後以獨立連線的 `members`。
- **預期輸出**：首次讀回恰好小明；新增小華後再讀恰好原小明與小華兩席，識別與暱稱等於輸入，均未準備、最後在線 T+0。
- **必須不變**：無，輸入前無房間。
- **預期 Red**：提交後席位讀回零筆。
- **需求依據**：FR-001、FR-015

#### DB-02 棋步由獨立連線重讀

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame`
- **意圖**：防止已寫入棋步無法復原
- **前置條件**：Fixture「Store 雙席」
- **輸入**：以小明為先手、T+0、測試棋局 UUID 開局；以該棋局 UUID 保存第 1 手欄 1。
- **觀測通道**：獨立連線 `moves`、`savedGame`。
- **預期輸出**：恰好一手，turn=1、column=1；讀回棋局 id、先手等於建立輸入。
- **必須不變**：小明、小華的房間與成員 id 維持原值，從 `savedGame` 核對先手，從 `members` 核對原席。
- **預期 Red**：重讀缺少第 1 手。
- **需求依據**：FR-015

#### BE-01 重送開房只取得原席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房重送另建房
- **前置條件**：環境「身分與請求」
- **輸入**：小明以 `{operationId:op01,nickname:小明}` 建房，丟棄用戶端首次結果再原樣重送。
- **觀測通道**：兩份 HTTP 回應及 `members`。
- **預期輸出**：兩次均 201，收據相同，房碼與房間、席位 id 相同。
- **必須不變**：第二次讀回的原席清單與第一次相同。
- **預期 Red**：重送回另一個房間 id。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 重送加入取得原席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加入重送遺失原收據
- **前置條件**：Fixture「單席等候房」
- **輸入**：小華先後兩次送 `{operationId:op02,code:房碼,nickname:小華}`。
- **觀測通道**：兩份 HTTP 回應及 `members`。
- **預期輸出**：兩次 201、相同收據；同一房恰好小明、小華，各有不同席位。
- **必須不變**：小明原有 id、暱稱與席位。
- **預期 Red**：小華重送回房滿。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-03 兩人競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止最後一席超額分配
- **前置條件**：Fixture「單席等候房」
- **輸入**：小華、小美各以原憑證在同一輪競爭提交 `{operationId:op02,code:房碼,nickname:本人暱稱}`。
- **觀測通道**：兩份回應；完成後 `members` 首讀。
- **預期輸出**：恰好一份 201、一份 409 `ROOM_FULL`；成員只含小明與 201 的操作者。
- **必須不變**：小明原席。
- **預期 Red**：兩份回應都是 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 雙方準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重複準備重開棋局
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小明 op03、小華 op04 同時準備，各提交 `{operationId:該原號}`；原樣重送 op04，再用小華 op05 重新準備。以兩個指定先手分別執行。
- **觀測通道**：回應、`savedGame`、`members`。
- **預期輸出**：兩席都準備後恰好一局、6×7 空盤、moveCount=0；先手等於該列指定席，重送 op04 回原 200 及原收據，後續準備不能另建棋局，保存的棋局仍為原局。
- **必須不變**：原席與房間識別。
- **預期 Red**：重送後棋局 id 改變。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 同步回當前盤與回合

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同一房的兩個原席讀到不同回合
- **前置條件**：Fixture「空盤棋局」
- **輸入**：小明、小華以各自原憑證同步，無 body。
- **觀測通道**：兩份回應。
- **預期輸出**：均 200，同一棋局與空盤、下一手 1、小明為 `currentMemberId`，`youMemberId` 分別對應本人。
- **必須不變**：原棋局 id、棋盤與手數。
- **預期 Red**：兩個原席讀到不同的當前玩家。
- **需求依據**：FR-004、US1-4

#### BE-06 等候離房釋位並清準備

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止等候成員離開後保留舊準備
- **前置條件**：Fixture「雙席等候房」；小明先送 `{operationId:op03}` 準備
- **輸入**：小華送 `{operationId:op06}` 離開後原樣重送；唯讀確認後小美用 `{operationId:op07,code:房碼,nickname:小美}` 加入。
- **觀測通道**：離房及加入回應，補位前首次讀 `members`。
- **預期輸出**：兩次離房同為 200、同收據、重送 room=null；首讀只剩未準備的小明；小美 201 補原空位。
- **必須不變**：小明原 id、原房碼。
- **預期 Red**：小明在首讀仍為已準備。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-07 最後一人離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止關房後仍能使用原房碼
- **前置條件**：Fixture「單席等候房」
- **輸入**：小明以 `{operationId:op06}` 離開；小美用 `{operationId:op07,code:原房碼,nickname:小美}` 加入。
- **觀測通道**：回應與 `members`。
- **預期輸出**：離開 200，席位為零；加入 404 `ROOM_NOT_FOUND`。
- **必須不變**：無，唯一原席由離開移除。
- **預期 Red**：原房碼仍可取得 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-08 同一手只重播收據

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一合法落子重複生效
- **前置條件**：Fixture「空盤棋局」
- **輸入**：小明並行提交兩份 {operationId:op06, gameId:原棋局 id, turnNumber:1, columnNumber:1}；若其中一份回應遺失，用同一請求重取。
- **觀測通道**：兩份 200 與重取回應；`moves`；保存首讀完成後兩席同步。
- **預期輸出**：收據相同；恰好第 1 手欄 1、底列紅棋，兩頁資料的下一手為 2、當前玩家為小華。
- **必須不變**：同一棋局與先手。
- **預期 Red**：資料庫存兩手，或回合跳過小華。
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-09 非當前席位拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非當前席位的請求寫入棋步
- **前置條件**：Fixture「空盤棋局」
- **輸入**：小華 送 {operationId:下一新號, gameId:原棋局 id, turnNumber:1, columnNumber:1}。
- **觀測通道**：命令回應；`moves`、`savedGame` 首讀。
- **預期輸出**：409 `WRONG_TURN`。
- **必須不變**：已保存的落子欄序、手數、結果、勝方與基線相同。
- **預期 Red**：拒絕後唯讀查到新棋步。
- **需求依據**：FR-005、US1-5

#### BE-10 手數錯誤拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止手數錯誤的請求寫入棋步
- **前置條件**：Fixture「空盤棋局」
- **輸入**：小明 送 {operationId:下一新號, gameId:原棋局 id, turnNumber:2, columnNumber:1}。
- **觀測通道**：命令回應；`moves`、`savedGame` 首讀。
- **預期輸出**：409 `STALE_TURN`。
- **必須不變**：已保存的落子欄序、手數、結果、勝方與基線相同。
- **預期 Red**：拒絕後唯讀查到新棋步。
- **需求依據**：FR-005、US1-5

#### BE-11 欄位越界拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止欄位越界的請求寫入棋步
- **前置條件**：Fixture「空盤棋局」
- **輸入**：小明 送 {operationId:下一新號, gameId:原棋局 id, turnNumber:1, columnNumber:0 與 8（各獨立）}。
- **觀測通道**：命令回應；`moves`、`savedGame` 首讀。
- **預期輸出**：400 `INVALID_COLUMN`。
- **必須不變**：已保存的落子欄序、手數、結果、勝方與基線相同。
- **預期 Red**：拒絕後唯讀查到新棋步。
- **需求依據**：FR-005、US1-5

#### BE-12 滿欄拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄的請求寫入棋步
- **前置條件**：Fixture「滿第三欄」
- **輸入**：小明 送 {operationId:下一新號, gameId:原棋局 id, turnNumber:7, columnNumber:3}。
- **觀測通道**：命令回應；`moves`、`savedGame` 首讀。
- **預期輸出**：409 `COLUMN_FULL`。
- **必須不變**：已保存的落子欄序、手數、結果、勝方與基線相同。
- **預期 Red**：拒絕後唯讀查到新棋步。
- **需求依據**：FR-005、US1-5

#### BE-13 連線方向定出同一勝方

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止漏判指定方向的連四
- **前置條件**：Fixture「空盤棋局」
- **輸入**：兩席輪流用公開落子，手數自 1 連續、新操作各新號。每列獨立：直向 1,2,1,2,1,2,1；橫向 1,7,2,7,3,6,4；斜向甲 6,6,3,4,4,6,6,5,3,5,5；斜向乙 2,2,5,4,4,2,2,3,5,3,3。
- **觀測通道**：每手回應；`savedGame` 首讀；之後雙席同步。
- **預期輸出**：各列末手前為 `in_progress`；第 7、7、11、11 手分別結束，`result=connect_four`、勝方小明、雙席讀到同一結果，終局回合為 null。
- **必須不變**：各末手前的棋步照原順序保留。
- **預期 Red**：斜向連四時 `result` 仍為 `in_progress`。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-14 終局後落子拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後落子的請求寫入棋步
- **前置條件**：Fixture「七手直連四」
- **輸入**：小華 送 {operationId:下一新號, gameId:原棋局 id, turnNumber:8, columnNumber:2}。
- **觀測通道**：命令回應；`moves`、`savedGame` 首讀。
- **預期輸出**：409 `GAME_FINISHED`。
- **必須不變**：已保存的落子欄序、手數、結果、勝方與基線相同。
- **預期 Red**：拒絕後唯讀查到新棋步。
- **需求依據**：FR-005、US1-5

#### BE-15 滿盤依最後一手裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止把滿盤當成固定和局
- **前置條件**：Fixture「空盤棋局」
- **輸入**：輪流提交第 1 至 42 手，每手各新號。獨立欄序 A 7,5,7,4,2,2,1,7,7,1,2,2,6,6,6,5,5,7,1,3,2,3,7,3,1,6,2,6,6,1,5,1,4,4,4,4,3,4,5,3,3,5；B 2,4,1,6,2,5,1,2,5,6,6,5,6,5,2,5,3,2,2,3,3,3,3,1,3,4,7,6,7,7,6,7,1,1,4,1,7,4,7,4,4,5。
- **觀測通道**：第 1 至 42 手回應、`savedGame` 首讀。
- **預期輸出**：各列前 41 手 `in_progress`；第 42 手滿盤，A 為 `draw`、勝方 null，B 為 `connect_four`、勝方小華。兩列回合為 null。
- **必須不變**：前 41 筆棋步的順序與欄位。
- **預期 Red**：B 的第 42 手被判為 `draw`。
- **需求依據**：FR-006、US1-6

#### BE-16 同一操作號換輸入被拒

- **類型**：TDD Slice
- **介面／seam**：B2、D1／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一操作號接受不同輸入
- **前置條件**：Fixture「一手棋局」
- **輸入**：小明以首手使用的 op06 將欄 1 改成欄 2，其餘欄位相同。
- **觀測通道**：回應與 `moves` 首讀。
- **預期輸出**：409 `OPERATION_CONFLICT`。
- **必須不變**：原第 1 手仍在欄 1，恰好一手。
- **預期 Red**：重送的新輸入未被識別為衝突。
- **需求依據**：FR-016

#### FE-01 雙頁建房官定七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、席位、準備、棋盤
- **意圖**：防止雙頁無法完成同一局七手直連四
- **前置條件**：環境「瀏覽器、資料庫、先手」
- **輸入**：
  1. 小明選「線上雙人」，輸入暱稱並按「建立房間」。
  2. 小華於另一獨立頁選「線上雙人」，輸入暱稱及小明頁房碼，按「加入房間」。
  3. 小明、小華依序按「準備」。
  4. 小明選第 1 欄，小華在新回合選第 2 欄，維持交替到欄序 1,2,1,2,1,2,1，每手確認後再送下一手。
- **觀測通道**：雙頁可見文字、棋子、欄按鈕，以及第 1 至 6 手 HTTP 成功確認事件與對手新回合顯示的共同單調時間。
- **預期輸出**：
  1. 小明頁顯示產生的房碼與「等待朋友加入」。
  2. 兩頁房碼一致，席位恰好小明與小華。
  3. 兩頁同一空盤，顯示一致先手小明，僅小明的可落子欄可用。
  4. 每手在雙頁同一落點，第 1 至 6 手各自於發送頁收到成功確認後 2 秒內，對手見該手及新回合；第 7 手紅方直連四，兩頁均見「小明獲勝」及 7 手，欄按鈕停用。
- **必須不變**：兩個已取得的原席位與房碼貫穿全局。
- **預期 Red**：第七手後其中一頁仍顯示可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊版快照晚到

- **類型**：TDD Slice
- **介面／seam**：F2／雙頁棋盤
- **意圖**：防止舊快照回退新盤
- **前置條件**：Fixture「瀏覽器空局」
- **輸入**：小明下第 1 欄，先暫留小華頁一份開局同步回應，再讓小華頁先收到已落一手的同房同步回應，確認畫面後交付原先暫留的空盤快照。
- **觀測通道**：小華頁手數、欄按鈕與棋盤。
- **預期輸出**：仍見第 1 手紅棋、手數 1、「輪到你了」。
- **必須不變**：新回應畫面已顯示的落點、回合及手數。
- **預期 Red**：收到舊快照後手數回到 0。
- **需求依據**：FR-004、US1-4

#### FE-03 滿房與失效提示

- **類型**：TDD Slice
- **介面／seam**：F1／入房表單
- **意圖**：防止入房失敗回饋與原因不符
- **前置條件**：環境「瀏覽器」；滿房列用 Fixture「雙席等候房」；失效列用 Fixture「單席等候房」並讓小明 op06 離房，記下原房碼
- **輸入**：小美輸入暱稱和對應房碼，按「加入房間」，各列獨立。
- **觀測通道**：小美頁表單回饋。
- **預期輸出**：滿房見「房間已滿」，失效見「找不到房間，或房碼已失效」。
- **必須不變**：輸入前無房內可見資訊，拒絕後仍未取得席位。
- **預期 Red**：失效房碼誤顯示房滿。
- **需求依據**：FR-002、US1-2

#### FE-04 既有模式可繼續落子

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口破壞原模式對戰
- **前置條件**：環境「瀏覽器、資料庫、先手」
- **輸入**：各獨立開啟「同機雙人」與「人機對戰」；同機在第 1、2 欄輪流下一手；人機在第 1 欄下首手並等待電腦。
- **觀測通道**：模式棋盤、顏色、席位及按鈕狀態。
- **預期輸出**：同機依紅黃輪替出現兩顆棋；人機呈現玩家與電腦席，電腦思考時停用落子，電腦完成後有合法回應棋步。
- **必須不變**：既有模式的席位形式與棋盤尺寸。
- **預期 Red**：進入人機後第 1 手沒有可操作棋盤。
- **需求依據**：FR-017、US1-8

#### FE-05 線上桌遊色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤偏離指定桌遊樣式
- **前置條件**：Fixture「瀏覽器空局」
- **輸入**：小明下第 1 欄，小華下第 2 欄，在兩頁讀背景、棋色與字體。
- **觀測通道**：頁面計算樣式及可讀座位名稱。
- **預期輸出**：背景 #0B1630，紅棋 #F76472，黃棋 #FFD15C，字體依 `system-ui, -apple-system, BlinkMacSystemFont, sans-serif`，棋色與座位有文字。
- **必須不變**：原兩席身分。
- **預期 Red**：下棋後棋色無法區分紅黃。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-008、FR-009、FR-010、FR-011、FR-013、FR-015、FR-016、SC-004、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-06 驗證

#### DB-03 定時評估保存到期時已生效的勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`、`members`
- **意圖**：防止延後評估改判生效的勝負
- **前置條件**：Fixture「Store 一手棋局」；固定由小明首手欄 1，小華為下一手。每列獨立資料，其他寫入者均不啟動
- **輸入**：以 `sync` 在 T+27 確認小華，小明維持 T+0；全程不啟 HTTP；直到 T+60 才以該時鐘首次執行 `assessRooms`。
- **觀測通道**：完成後立即 `savedGame`、`members`。
- **預期輸出**：T+30 時小華僅離上次在線 3 秒，首次讀回 `timeout`、勝方小華。
- **必須不變**：兩席最後在線分別 T+0、T+27，唯一棋步仍為第 1 手欄 1。
- **預期 Red**：重評 T+60 時誤判 `void`。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-04 定時評估保持已提交終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`
- **意圖**：防止重複定時評估覆蓋終局
- **前置條件**：Fixture「Store 一手棋局」；按 DB-03 輸入安排至 T+60
- **輸入**：完成首次評估後，T+61 再評估原房。
- **觀測通道**：每次完成後的 `savedGame`。
- **預期輸出**：結果兩次均為 `timeout`，勝方小華。
- **必須不變**：棋步、勝方與首次提交值。
- **預期 Red**：第二次評估覆蓋勝方為空。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-05 到期原席同步後立即讀回裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止到期原席同步完成後漏存應生效的裁定
- **前置條件**：Fixture「Store 一手棋局」；固定由小明首手欄 1，小華為下一手。每列獨立資料，其他寫入者均不啟動；小華以原憑證雜湊同步一次於 T+27，小明維持 T+0。
- **輸入**：以原房 id、小明原憑證雜湊及 T+30 的 Clock 呼叫 sync。
- **觀測通道**：成功返回或業務拒絕後立即首次唯讀 `savedGame`、`members`；期間無 `assessRooms`、HTTP、其他同步。
- **預期輸出**：若命令交易承擔該保存效果，首次讀回 `timeout`、勝方小華；小明 lastSeen=T+0，小華=T+27。
- **必須不變**：第 1 手欄 1 是唯一棋步。
- **預期 Red**：命令完成後第一次直接查詢仍為 `in_progress`。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-06 未到期暫離者同步後立即讀回裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止未到期暫離者同步完成後漏存應生效的裁定
- **前置條件**：Fixture「Store 一手棋局」；固定由小明首手欄 1，小華為下一手。每列獨立資料，其他寫入者均不啟動；小華以原憑證雜湊同步一次於 T+10，小明維持 T+0。
- **輸入**：以原房 id、小華原憑證雜湊及 T+30 的 Clock 呼叫 sync。
- **觀測通道**：成功返回或業務拒絕後立即首次唯讀 `savedGame`、`members`；期間無 `assessRooms`、HTTP、其他同步。
- **預期輸出**：若命令交易承擔該保存效果，首次讀回 `timeout`、勝方小華；小明 lastSeen=T+0；小華同步成功確認在線。
- **必須不變**：第 1 手欄 1 是唯一棋步。
- **預期 Red**：命令完成後第一次直接查詢仍為 `in_progress`。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-07 兩席同時到期後嘗試落子立即保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止到期者嘗試落子完成後漏存應生效的裁定
- **前置條件**：Fixture「Store 一手棋局」；固定由小明首手欄 1，小華為下一手。每列獨立資料，其他寫入者均不啟動；兩席 lastSeen 均維持 T+0。
- **輸入**：以原房 id、小華原憑證雜湊、新 op07、對應摘要、原棋局 id、第 2 手欄 2、T+30 呼叫 play。
- **觀測通道**：成功返回或業務拒絕後立即首次唯讀 `savedGame`、`members`；期間無 `assessRooms`、HTTP、其他同步。
- **預期輸出**：若命令交易承擔該保存效果，首次讀回 `void`、勝方null；兩席 lastSeen 都是 T+0。
- **必須不變**：第 1 手欄 1 是唯一棋步。
- **預期 Red**：命令完成後第一次直接查詢仍為 `in_progress`。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-08 未到期在線者嘗試落子後立即讀回裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止未到期在線者嘗試落子完成後漏存應生效的裁定
- **前置條件**：Fixture「Store 一手棋局」；固定由小明首手欄 1，小華為下一手。每列獨立資料，其他寫入者均不啟動；小華以原憑證雜湊同步一次於 T+27，小明維持 T+0。
- **輸入**：以原房 id、小華原憑證雜湊、新 op07、對應摘要、原棋局 id、第 2 手欄 2、T+30 呼叫 play。
- **觀測通道**：成功返回或業務拒絕後立即首次唯讀 `savedGame`、`members`；期間無 `assessRooms`、HTTP、其他同步。
- **預期輸出**：若命令交易承擔該保存效果，首次讀回 `timeout`、勝方小華；小明 lastSeen=T+0、小華=T+27。
- **必須不變**：第 1 手欄 1 是唯一棋步。
- **預期 Red**：命令完成後第一次直接查詢仍為 `in_progress`。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-09 到期席位嘗試離房後立即讀回裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止到期席位嘗試離房完成後漏存應生效的裁定
- **前置條件**：Fixture「Store 一手棋局」；固定由小明首手欄 1，小華為下一手。每列獨立資料，其他寫入者均不啟動；小華以原憑證雜湊同步一次於 T+27，小明維持 T+0。
- **輸入**：以原房 id、小明原憑證雜湊、新 op07、對應摘要及 T+30 的 Clock 呼叫 leave。
- **觀測通道**：成功返回或業務拒絕後立即首次唯讀 `savedGame`、`members`；期間無 `assessRooms`、HTTP、其他同步。
- **預期輸出**：若命令交易承擔該保存效果，首次讀回 `timeout`、勝方小華；兩個原席仍在；lastSeen 維持 T+0、T+27。
- **必須不變**：第 1 手欄 1 是唯一棋步。
- **預期 Red**：命令完成後第一次直接查詢仍為 `in_progress`。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-10 暫離對手在期限內直接離房後立即讀回裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止暫離對手在期限內直接離房完成後漏存應生效的裁定
- **前置條件**：Fixture「Store 一手棋局」；固定由小明首手欄 1，小華為下一手。每列獨立資料，其他寫入者均不啟動；小華以原憑證雜湊同步一次於 T+10，小明維持 T+0。
- **輸入**：以原房 id、小華原憑證雜湊、新 op07、對應摘要及 T+30 的 Clock 呼叫 leave。
- **觀測通道**：成功返回或業務拒絕後立即首次唯讀 `savedGame`、`members`；期間無 `assessRooms`、HTTP、其他同步。
- **預期輸出**：若命令交易承擔該保存效果，首次讀回 `resignation`、勝方小明；小華從有效席位消失；小明 lastSeen=T+0。
- **必須不變**：第 1 手欄 1 是唯一棋步。
- **預期 Red**：命令完成後第一次直接查詢仍為 `in_progress`。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### DB-11 到期原操作者重播棋步的保存時點

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止 Store 棋步重播漏存裁定
- **前置條件**：Fixture「Store 雙席」；用小明為先手呼叫 `createGame`，再用 Store `play` 保存小明原 op06（第 1 手欄 1）及收據；小華 T+27 用 Store 同步，小明 T+0
- **輸入**：T+30 小明用同一房、憑證雜湊、op06、原摘要、原棋局、第 1 手欄 1 再呼叫 `play`。
- **觀測通道**：交易返回後先 `savedGame`、`members`，無 HTTP context、排程或其他命令。
- **預期輸出**：原棋步收據相同；保存 `timeout`、勝方小華。
- **必須不變**：只有原第 1 手，最後在線 T+0、T+27。
- **預期 Red**：收據可重取但保存仍 `in_progress`。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-12 到期對手暫離時的 Store 落子拒絕

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止 Store 落子把暫離操作者當成返回
- **前置條件**：Fixture「Store 一手棋局」；小明 T+0、小華 T+10 用 Store 同步
- **輸入**：T+30 小華以原雜湊、原棋局、op08、相符摘要、第 2 手欄 2 呼叫 `play`。
- **觀測通道**：公開命令拒絕及首次 `savedGame`、`members`。
- **預期輸出**：落子被拒，進行中而無勝方。
- **必須不變**：棋步仍僅第 1 手、兩席最後在線 T+0、T+10。
- **預期 Red**：小華被確認在線且直接獲勝。
- **需求依據**：FR-005、FR-009、FR-010、US2-2、US2-4

#### DB-13 到期原席的新棋步保存逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止過期原席的落子拒絕漏存逾時裁定
- **前置條件**：Fixture「Store 一手棋局」；輪小華，小華 T+0，小明以 Store 同步至 T+27
- **輸入**：T+30 小華以原雜湊、原棋局、op08、相符摘要、第 2 手欄 2 呼叫 `play`。
- **觀測通道**：命令拒絕後立即以 `savedGame`、`members` 首讀；無其他寫入者。
- **預期輸出**：命令拒絕且已保存 `timeout`、勝方小明。
- **必須不變**：只有第 1 手，最後在線 T+27、T+0。
- **預期 Red**：正確拒絕但獨立讀回仍 `in_progress`。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-17 進行中自願離房判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局成員退出未裁定認輸
- **前置條件**：Fixture「一手棋局」；兩席在 T+0 在線
- **輸入**：小明送 `{operationId:op07}` 離房。
- **觀測通道**：離房回應與 `savedGame` 首讀，再由小華同步。
- **預期輸出**：200，裁定 `resignation`，勝方小華、小華同步看到 `finished`。
- **必須不變**：已保存第 1 手與小華原席。
- **預期 Red**：回應接受離房但保存結果仍是 `in_progress`。
- **需求依據**：FR-008、FR-015、US2-1

#### BE-18 五秒門檻只暫停已達門檻者

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止把五秒暫離門檻當成嚴格大於
- **前置條件**：Fixture「一手棋局」；小明最後在線 T+0；小華 T+4 同步，仍輪到小華
- **輸入**：各獨立在 T+4.999999、T+5、T+5.000001 由小華送 `{operationId:op08,gameId:原棋局 id,turnNumber:2,columnNumber:2}`。
- **觀測通道**：回應、`savedGame`、`members` 首讀；被拒分支首讀後可再由小華同步觀測暫停。
- **預期輸出**：門檻前 200、第 2 手確認；到達及超過時 409 `GAME_PAUSED`，隨後的同步為 `paused`。
- **必須不變**：拒絕列盤面只有原棋步、結果仍進行中；每列命令本身未更新兩席最後在線。
- **預期 Red**：恰好 5 秒仍接受第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-19 重啟後期限前同席續局

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟遺失可續局狀態
- **前置條件**：Fixture「一手棋局」；小華依序於 T+4、8、12、16、20、24、28 同步，小明仍 T+0
- **輸入**：對同一庫重啟服務，T+29.999999 用原小明憑證同步，無 body。
- **觀測通道**：回應、`members`、`savedGame`。
- **預期輸出**：200、`playing`、canAct=true、youMemberId 是小明，手數 1、輪小華；小明在線時間是 T+29.999999。
- **必須不變**：房間、席位、棋局、欄 1 底列紅棋與 `in_progress`。
- **預期 Red**：重啟後遺失原座位或原盤。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-20 房碼不能接管原席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房碼冒用既有席位
- **前置條件**：Fixture「一手棋局」；小明 T+5 未同步
- **輸入**：小美持自己的憑證與原房碼用 `{operationId:op07,code:房碼,nickname:小明}` 加入；再以本人憑證同步原 roomId。
- **觀測通道**：兩份回應、`members`。
- **預期輸出**：加入為 409（合約中的 `ROOM_FULL` 或 `ROOM_UNAVAILABLE`）；同步 403 `ROOM_FORBIDDEN` 且不給房間快照。
- **必須不變**：兩席身分及在線時間。
- **預期 Red**：小美成功以房碼取得小明原席。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-21 到期席位不能延長期限

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期同步重設期限
- **前置條件**：Fixture「一手棋局」；小華 T+10 曾同步，小明 T+0
- **輸入**：T+30 初次及 T+30.000001 再由小明同步；兩次都不安排小華返回。
- **觀測通道**：兩次回應及每次回應後 `members` 首讀。
- **預期輸出**：均 200，`paused`、小明 `expired`、canAct=false，原局結果仍 `in_progress`，小華仍為暫離。
- **必須不變**：小明最後在線 T+0、小華 T+10；棋盤、手數與勝方 null。
- **預期 Red**：第二次同步將小明標為在線。
- **需求依據**：FR-009、FR-010、US2-4

#### BE-22 等待中的另一席先返回便獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已到期席位的對局恢復行棋
- **前置條件**：Fixture「一手棋局」；小明最後在線 T+0，小華 T+10 同步，小明 T+30 同步僅見等待
- **輸入**：T+39.999999 以小華原身分同步。
- **觀測通道**：首次回應與 `savedGame` 首讀。
- **預期輸出**：200、`finished`、`timeout`、勝方小華，終局下一手欄位 null。
- **必須不變**：第一手欄 1。
- **預期 Red**：小華返回後棋局恢復為可落子。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-23 等待到另一席也到期即作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止將第二席到期門檻當成仍可返回
- **前置條件**：Fixture「一手棋局」；小明 T+0，小華 T+10 同步，小明 T+30 同步僅見等待
- **輸入**：T+40 以小華原身分同步，T+41 以小明原身分同步。
- **觀測通道**：兩份回應及各自 `savedGame`、`members` 首讀。
- **預期輸出**：首次即 `finished`、`void`、勝方 null，兩份 canAct=false，第二次同結果。
- **必須不變**：兩席最後在線 T+0、T+10；原棋盤與手數。
- **預期 Red**：T+40 允許小華返回並判小華獲勝。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-24 到期席位的新離房時裁定已保存

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止到期席位的新離房漏存應生效的裁定
- **前置條件**：Fixture「一手棋局」；小明 T+0，小華 T+27 同步，T+30 應裁定小華逾時獲勝
- **輸入**：時鐘 T+30，小明送 `{operationId:op08}`。
- **觀測通道**：HTTP 回應和緊接的 `savedGame`、`members` 首讀；期間無其他玩家或後續同步。
- **預期輸出**：403 `RECONNECT_EXPIRED`，小明有效席位未被釋出；首次讀回 `timeout`、勝方為 T+27 在線的對手。
- **必須不變**：原第 1 手、原棋局、兩席最後在線時間。若有原收據，內容與原確認完全相同。
- **預期 Red**：回應中的契約資訊正確，首次唯讀卻仍為 `in_progress`。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-25 未到期在線席位的新落子時裁定已保存

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止未到期在線席位的新落子漏存應生效的裁定
- **前置條件**：Fixture「一手棋局」；小明 T+0，小華 T+27 同步，T+30 應裁定小華逾時獲勝
- **輸入**：時鐘 T+30，小華送 `{operationId:op08,gameId:原棋局 id,turnNumber:2,columnNumber:2}`。
- **觀測通道**：HTTP 回應和緊接的 `savedGame`、`members` 首讀；期間無其他玩家或後續同步。
- **預期輸出**：409 `GAME_FINISHED`；首次讀回 `timeout`、勝方為 T+27 在線的對手。
- **必須不變**：原第 1 手、原棋局、兩席最後在線時間。若有原收據，內容與原確認完全相同。
- **預期 Red**：回應中的契約資訊正確，首次唯讀卻仍為 `in_progress`。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-26 到期席位重送原落子時裁定已保存

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期席位重送原落子漏存應生效的裁定
- **前置條件**：Fixture「一手棋局」；小明 T+0，小華 T+27 同步，T+30 應裁定小華逾時獲勝
- **輸入**：時鐘 T+30，小明重送原 `{operationId:op06,gameId:原棋局 id,turnNumber:1,columnNumber:1}`。
- **觀測通道**：HTTP 回應和緊接的 `savedGame`、`members` 首讀；期間無其他玩家或後續同步。
- **預期輸出**：200、原收據；room 為 `finished`、canAct=false、messages=[]；首次讀回 `timeout`、勝方為 T+27 在線的對手。
- **必須不變**：原第 1 手、原棋局、兩席最後在線時間。若有原收據，內容與原確認完全相同。
- **預期 Red**：回應中的契約資訊正確，首次唯讀卻仍為 `in_progress`。
- **需求依據**：FR-005、FR-010、FR-013、FR-016、US2-4

#### BE-27 到期席位重送准入收據時裁定已保存

- **類型**：TDD Slice
- **介面／seam**：B1、D2、D3／`POST /api/online/rooms`、`POST /api/online/rooms/join`
- **意圖**：防止到期席位重送准入收據漏存應生效的裁定
- **前置條件**：Fixture「一手棋局」；小明 T+0，小華 T+27 同步，T+30 應裁定小華逾時獲勝
- **輸入**：時鐘 T+30，小明原樣重送 `{operationId:op01,nickname:小明}`；另以新環境將小華設為到期者、小明維持在線，重送小華 `{operationId:op02,code:原房碼,nickname:小華}`。
- **觀測通道**：HTTP 回應和緊接的 `savedGame`、`members` 首讀；期間無其他玩家或後續同步。
- **預期輸出**：201、原收據及當前 `finished`、canAct=false、messages=[]；首次讀回 `timeout`、勝方為 T+27 在線的對手。
- **必須不變**：原第 1 手、原棋局、兩席最後在線時間。若有原收據，內容與原確認完全相同。
- **預期 Red**：回應中的契約資訊正確，首次唯讀卻仍為 `in_progress`。
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-28 到期席位重送原準備時裁定已保存

- **類型**：TDD Slice
- **介面／seam**：B1、D2、D3／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止到期席位重送原準備漏存應生效的裁定
- **前置條件**：Fixture「一手棋局」；小明 T+0，小華 T+27 同步，T+30 應裁定小華逾時獲勝
- **輸入**：時鐘 T+30，小明重送 `{operationId:op03}`。
- **觀測通道**：HTTP 回應和緊接的 `savedGame`、`members` 首讀；期間無其他玩家或後續同步。
- **預期輸出**：200、原收據及 `finished`、canAct=false、messages=[]；首次讀回 `timeout`、勝方為 T+27 在線的對手。
- **必須不變**：原第 1 手、原棋局、兩席最後在線時間。若有原收據，內容與原確認完全相同。
- **預期 Red**：回應中的契約資訊正確，首次唯讀卻仍為 `in_progress`。
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-29 尚在期限但暫離的對手直接離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止直接離房被當成在線返回
- **前置條件**：Fixture「一手棋局」；小華 T+10 同步，小明維持 T+0
- **輸入**：T+30 小華直接送 `{operationId:op08}` 離房，中間無小華同步。
- **觀測通道**：HTTP 回應、首次 `savedGame` 與 `members`。
- **預期輸出**：200，裁定 `resignation`、勝方小明；有效席位只剩小明。
- **必須不變**：原第 1 手、小明最後在線 T+0。
- **預期 Red**：先將離房視為返回，裁定 `timeout` 並判小華獲勝。
- **需求依據**：FR-008、FR-009、FR-010、FR-016、US2-1、US2-4

#### BE-30 到期對手暫離時仍拒絕有效落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止仍有資格的暫離者以落子觸發返回
- **前置條件**：Fixture「一手棋局」；小華 T+10 同步，小明維持 T+0
- **輸入**：T+30 由仍有資格且輪到的小華送 `{operationId:op08,gameId:原棋局 id,turnNumber:2,columnNumber:2}`。
- **觀測通道**：回應，先讀 `savedGame`、`members`；之後才以到期的小明同步觀測等待。
- **預期輸出**：409 `GAME_PAUSED`；後續到期者同步見 `paused`、canAct=false。
- **必須不變**：第 1 手欄 1、原回合、`in_progress` 及最後在線時間。
- **預期 Red**：落子被視為小華返回，使其直接得逾時勝。
- **需求依據**：FR-005、FR-009、FR-010、US2-2、US2-4

#### BE-31 到期原席的合法形狀棋步仍需裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止拒絕到期原席的落子時漏存已生效裁定
- **前置條件**：Fixture「一手棋局」；小華輪值且 T+0，小明 T+27 同步
- **輸入**：T+30 小華交 `{operationId:op08,gameId:原棋局 id,turnNumber:2,columnNumber:2}`。
- **觀測通道**：原回應後立即 `savedGame`、`members`，期間不執行同步。
- **預期輸出**：403 `RECONNECT_EXPIRED`；已保存 `timeout`、勝方小明。
- **必須不變**：第 1 手盤面、原兩席最後在線。
- **預期 Red**：403 正確但首次讀回仍 `in_progress`。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-32 已生效逾時先於對手直接離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離房改判同時點已生效的逾時勝負
- **前置條件**：Fixture「一手棋局」；小明 T+0、小華 T+27 同步
- **輸入**：T+30 小華送 `{operationId:op08}` 離房。
- **觀測通道**：回應和立即 `savedGame`、`members`，沒有再同步。
- **預期輸出**：200、只離開而保留 `timeout`、勝方小華，小華有效席位移除。
- **必須不變**：原第 1 手、小明最後在線 T+0。
- **預期 Red**：舊勝方被覆蓋，改為小明因認輸獲勝。
- **需求依據**：FR-008、FR-010、FR-016、US2-4、US2-1

#### FE-06 斷線、原頁返回及逾時支線

- **類型**：Acceptance Journey
- **介面／seam**：F3／同頁重整、等待重連、裁定
- **意圖**：防止斷線及重整後喪失原局或錯誤恢復行棋
- **前置條件**：Fixture「瀏覽器空局」
- **輸入**：
  1. 小明第 1 欄落子，記錄兩頁房碼、席位與手數；固定雙方在 T+0 最後同步。
  2. 隔離小明網路，小華頁仍可同步，在 T+5 觀察小華棋盤。
  3. 獨立支線 A 保持小華在線，T+20 恢復小明同一頁連線並重整。
  4. 獨立支線 B 重建步驟 1–2，在小華持續在線時等業務時鐘達 T+30，再恢復小明原頁連線。
- **觀測通道**：原兩頁的座位和棋盤、等待及勝負提示、欄按鈕。
- **預期輸出**：
  1. 兩頁同一棋盤，唯一紅棋在第 1 欄最底列，手數 1。
  2. 小華見「等待重連」，欄按鈕停用、手數 1。
  3. 小明返回原房原席、仍為手數 1 且輪小華，小華可操作。
  4. 兩頁都顯示小華是逾時勝方且棋盤鎖定，小明返回沒有改判。
- **必須不變**：兩支線都保持原第 1 手的落點。
- **預期 Red**：原頁重整後回到空盤或佔用新座。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US2-4、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-07 驗證

#### BE-33 訊息原樣保存並按順序讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止已確認聊天室內容重讀時失去原本順序或內容
- **前置條件**：Fixture「一手棋局」
- **輸入**：小明送 `{operationId:op07,messageText:早安}`；等確認後小華送 `{operationId:op08,messageText:"<b>將軍</b>"}`。兩人 GET，再以同一資料庫重啟後各自 GET。
- **觀測通道**：兩次寫入回應、前後各自 GET、`savedGame` 及 `members` 首讀。
- **預期輸出**：兩次 200，GET 回 200，列表恰好序號 1 小明「早安」、序號 2 小華原字串 `<b>將軍</b>`，發訊者 id 等於原席。重啟前後清單完全相同。
- **必須不變**：棋局、已保存的第 1 手、回合與兩席最後在線時間。
- **預期 Red**：重啟後訊息順序反轉。
- **需求依據**：FR-012、FR-014、FR-015、SC-004、SC-005、US3-1、US3-3

#### BE-34 訊息重送不多寫一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送訊息重複寫入
- **前置條件**：Fixture「已有一則訊息」
- **輸入**：小華並行送兩份 `{operationId:op08,messageText:收到}`；捨棄一份用戶端回應後原樣重送，成員再 GET。
- **觀測通道**：三份命令回應及成員 GET。
- **預期輸出**：均 200、原樣收據；清單依序恰好小明「早安」和小華「收到」，序號 1、2。
- **必須不變**：原第一筆的發訊者、序號與文字。
- **預期 Red**：清單出現兩筆「收到」。
- **需求依據**：FR-012、FR-016

#### BE-35 房外訪客不能讀訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客不能讀訊息的限制未生效
- **前置條件**：Fixture「已有一則訊息」
- **輸入**：小美以自己的憑證 GET，知道房碼與 roomId。
- **觀測通道**：HTTP 回應，另一原席 GET。
- **預期輸出**：403 `ROOM_FORBIDDEN`，整份回應不含原訊息。
- **必須不變**：原訊息及既有排序；拒絕時筆數維持 1。
- **預期 Red**：小美的 GET 回應出現「早安」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-36 房外訪客不能發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客不能發訊息的限制未生效
- **前置條件**：Fixture「已有一則訊息」
- **輸入**：小美送 `{operationId:op08,messageText:闖入}`。
- **觀測通道**：HTTP 回應，另一原席 GET。
- **預期輸出**：403 `ROOM_FORBIDDEN`。
- **必須不變**：原訊息及既有排序；拒絕時筆數維持 1。
- **預期 Red**：拒絕後成員清單出現「闖入」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-37 純空白拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白拒絕的限制未生效
- **前置條件**：Fixture「已有一則訊息」
- **輸入**：小華送 `{operationId:op08,messageText:"  "}`。
- **觀測通道**：HTTP 回應，另一原席 GET。
- **預期輸出**：400 `MESSAGE_BLANK`。
- **必須不變**：原訊息及既有排序；拒絕時筆數維持 1。
- **預期 Red**：拒絕後清單出現第二則純空白訊息。
- **需求依據**：FR-013、US3-2

#### BE-38 碼位長度上限

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止以 UTF-16 單元取代碼位判定長度
- **前置條件**：Fixture「已有一則訊息」
- **輸入**：小華各獨立送 `{operationId:op08,messageText:😀重複99、100、101次}`；每列字串不含其他字符。
- **觀測通道**：HTTP 回應，另一原席 GET。
- **預期輸出**：99、100 碼位為 200、原字串成第二筆；101 為 400 `MESSAGE_TOO_LONG` 且原清單仍僅一筆。
- **必須不變**：原訊息及既有排序；拒絕時筆數維持 1。
- **預期 Red**：100 個 😀 因被算成 200 字而收到 400。
- **需求依據**：FR-012、FR-013、US3-2

#### BE-39 到期席位的新發訊拒絕且保存裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期發訊被拒時漏存裁定
- **前置條件**：Fixture「已有一則訊息」；小明 T+0，小華 T+27 同步，T+30 應判小華獲勝
- **輸入**：T+30 小明送 `{operationId:op08,messageText:已逾期}`。
- **觀測通道**：回應後立即先 `savedGame`、`members`，再由有權的小華 GET。期間無其他玩家同步。
- **預期輸出**：403 `RECONNECT_EXPIRED`；首次裁定已為 `timeout`、勝方小華。
- **必須不變**：原訊息仍僅「早安」，原盤及兩席最後在線保持原值。
- **預期 Red**：拒絕正確且未寫訊息，首次唯讀仍為 `in_progress`。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US2-4

#### BE-40 到期前暫離者發訊不構成返回

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止發訊誤確認暫離者在線
- **前置條件**：Fixture「已有一則訊息」；小明 T+0，小華 T+10 同步
- **輸入**：T+30 小華直接送 `{operationId:op08,messageText:還在嗎}`；畫面輪詢與小華同步均不得先發生。
- **觀測通道**：命令回應及 `savedGame`、`members` 首讀，再由小華 GET；若需觀測到期者畫面，可於首讀後由小明同步。
- **預期輸出**：200，room.status=`paused`；清單第二筆小華「還在嗎」，棋局仍 `in_progress`。
- **必須不變**：兩席最後在線 T+0、T+10，原棋步、手數與勝方 null。
- **預期 Red**：接受發訊後小華被標為在線，並獲勝。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-41 原發訊收據重播與當前聊天權限分離

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重播本人舊收據恢復對整個聊天清單的權限
- **前置條件**：Fixture「已有一則訊息」；小明 T+0，小華 T+27 同步，T+30 應判小華獲勝
- **輸入**：在 T+28 小華先送 `{operationId:op08,messageText:後續}`。T+30 小明原樣重送 op07 `{operationId:op07,messageText:早安}`。首讀取證完成後，小明同步並 GET，小華以原憑證 GET。
- **觀測通道**：重播回應、第一時間 `savedGame`、`members`，兩席的 GET 與小明的同步。
- **預期輸出**：重播 200、收據完整等於原成功收據且 `receipt.message` 是「早安」；room 為 `finished`、`timeout`、勝方小華、canAct=false、messages=[]。首讀保存裁定相同；小明 sync 200、messages=[]；小明 GET 403 `ROOM_FORBIDDEN`；小華可讀恰好序號 1、2。
- **必須不變**：原訊息順序、棋步及兩席最後在線 T+0、T+27。
- **預期 Red**：重播回了原收據但快照還帶序號 2 的聊天內容。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、FR-016、SC-005、US2-4、US3-2

#### BE-42 已離房重播只回原收據

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止已離房的重播回應暴露快照
- **前置條件**：Fixture「已有一則訊息」
- **輸入**：小明送 `{operationId:op08}` 主動離房；隨後以原憑證送原 `{operationId:op07,messageText:早安}`，最後由小華 GET。
- **觀測通道**：重播回應、小華的 GET。
- **預期輸出**：重播 200，receipt 與原成功值相同，room=null；小華仍讀到原訊息。
- **必須不變**：清單維持原序號 1 與原發訊者。
- **預期 Red**：已離席的回應帶有房間快照。
- **需求依據**：FR-012、FR-013、FR-015、FR-016

#### BE-43 仍在線者發訊要先保存自己的逾時勝負

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法訊息成功時漏存獨立逾時裁定
- **前置條件**：Fixture「已有一則訊息」；小明 T+0、小華 T+27 同步
- **輸入**：T+30 小華送 `{operationId:op08,messageText:收到}`。
- **觀測通道**：回應後立即 `savedGame`、`members` 首讀，之後才 GET。
- **預期輸出**：200、room 為 `finished`、`timeout`、勝方小華；首次讀回同結果。訊息清單新增第 2 筆小華「收到」。
- **必須不變**：原棋盤及兩席最後在線。
- **預期 Red**：寫入訊息成功但裁定未提交。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-44 到期者不能從唯讀清單取得其他人的訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天讀取依賴背景先標記到期
- **前置條件**：Fixture「已有一則訊息」；小明 T+0、小華 T+10 同步，小華於 T+29 發送 `{operationId:op08,messageText:只有房內看得到}`
- **輸入**：T+30 小明直接 GET，其他頁不執行同步或寫入。
- **觀測通道**：GET 回應；獨立 `members`、`savedGame` 首讀。
- **預期輸出**：403 `ROOM_FORBIDDEN`，整份回應不含任何聊天文字。
- **必須不變**：兩席最後在線 T+0、T+10，唯讀未改裁定及棋步。
- **預期 Red**：GET 未經同步就能讀到別人的訊息。
- **需求依據**：FR-010、FR-013、SC-005、US3-2

#### FE-07 成員雙頁聊天、原頁重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天、原頁重整、房外頁
- **意圖**：防止三頁聊天室讀取結果偏離原身分與原訊息順序
- **前置條件**：Fixture「瀏覽器空局」；小明先在第 1 欄落一手，第三頁以小美的獨立身分留在房外
- **輸入**：
  1. 小明在聊天區送出「早安」。
  2. 小華在聊天區送出 `<b>將軍</b>`。
  3. 重整小華原頁，等待原位恢復。
  4. 由小美的第三頁以自己的憑證要求讀取該房消息並嘗試發送「闖入」。
- **觀測通道**：兩原席畫面與房外頁的 HTTP 回應、房外頁可見內容，小華原頁的棋盤和回合。
- **預期輸出**：
  1. 兩頁收到第一筆，小明「早安」。
  2. 兩頁依序為小明「早安」及小華 `<b>將軍</b>`，標記字串全數可見。
  3. 小華回原席，兩筆的發訊者、原文、順序相同。
  4. 房外請求均為 403 `ROOM_FORBIDDEN`，小美看不到房間訊息，兩原席列表仍只有原兩筆。
- **必須不變**：在聊天、重整及房外嘗試前後，欄 1 最底一顆紅棋、手數 1、輪小華。
- **預期 Red**：重整後列表倒序或房外頁讀到「早安」。
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-08 聊天錯誤提示並保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止聊天輸入錯誤遺失草稿或對應原因
- **前置條件**：Fixture「瀏覽器空局」
- **輸入**：小華分別輸入兩個空格與 101 個「好」，按傳送，各列獨立。
- **觀測通道**：聊天區可見提示、草稿與列表。
- **預期輸出**：依序顯示「請輸入訊息」「訊息最多 100 字」。
- **必須不變**：錯誤文字保留於各列草稿；聊天清單仍空。
- **預期 Red**：空白草稿被清掉且沒有提示。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機前景雙頁對手在成功確認後 2 秒內看到該手和新回合 | Acceptance Journey 的逐手斷言 | FE-01 | 門檻為單次可斷言的上限，驗前六手並逐手比對 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-03、BE-07、FE-03 |
| FR-003 | US1 | BE-04、FE-01 |
| FR-004 | US1 | BE-05、BE-08、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-08、BE-09、BE-10、BE-11、BE-12、BE-14、FE-01、DB-12、DB-13、BE-18、BE-25、BE-26、BE-30、BE-31 |
| FR-006 | US1 | BE-13、BE-15、FE-01 |
| FR-007 | US1 | BE-06、BE-07 |
| FR-008 | US2 | DB-10、BE-17、BE-24、BE-29、BE-32 |
| FR-009 | US2 | DB-12、BE-18、BE-21、BE-29、BE-30、FE-06 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、BE-18、BE-19、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、FE-06、BE-39、BE-40、BE-41、BE-43、BE-44 |
| FR-011 | US2、US3 | BE-19、BE-20、FE-06、FE-07 |
| FR-012 | US3 | BE-33、BE-34、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、FE-07 |
| FR-013 | US2、US3 | BE-26、BE-27、BE-28、BE-35、BE-36、BE-37、BE-38、BE-39、BE-41、BE-42、BE-44、FE-07、FE-08 |
| FR-014 | US3 | BE-33、FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-13、DB-03、BE-17、BE-19、BE-22、BE-23、FE-06、BE-33、BE-41、BE-42、FE-07 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-06、BE-08、BE-16、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-13、BE-20、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-31、BE-32、BE-34、BE-36、BE-39、BE-40、BE-41、BE-42、BE-43 |
| FR-017 | US1 | FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-08 |
| SC-004 | US2、US3 | BE-19、BE-33、FE-07 |
| SC-005 | US3 | BE-33、BE-35、BE-41、BE-44、FE-07 |

- FR-014 的純文字在 API 驗回傳字串，在瀏覽器驗畫面；兩層各有觀測。
- FR-016、SC-003 由後端測試核對同一請求的並行提交、收據與落庫次數；瀏覽器控制會抑制相同操作再次送出，無法驗證交易競爭。
- FR-017、FR-018、NFR-001、SC-001、SC-002 由前端畫面測試驗模式操作、視覺及真雙頁可見結果；後端沒有這些畫面觀測。後端另外核對連四與可重讀的棋局。

## 風險與未涵蓋

- **等待與裁定的寫入歸因**：`research.md` §3 只證明可注入 Clock、可另開 Store 和讀取不改業務資料。HTTP 環境宣告每秒定時評估，未證明可停排程、阻止啟動時評估或取得可靠的寫入來源。時鐘固定、兩個請求同時起跑及事後再同步均不能隔離寫入者。受影響的 HTTP 案例保留整合回應及首次讀回斷言。若排程先保存，HTTP 案只能證明首次可觀測結果，無法證明目標 HTTP 命令在回應前親自保存。
- **同步和排程**：DB-05、DB-06、DB-03、DB-04 分開以 `Store.sync` 和 `Store.assessRooms` 取證。前者保留原憑證雜湊和兩席時序，後者使用房鎖交易和時間，均以 `savedGame`、`members` 首讀。在仍等待、沒有終局的分支，已知 Store 讀取可檢查盤面、結果、最後在線，但沒有唯讀房間狀態；後續同步所見的 `paused` 可能由該同步評估，只證明當時對外可見。領域 `evaluate/checkIn` 可以辨認純狀態，不能證明提交；重啟、對手同步與定時程序都可能先寫裁定。
- **落子及離房的候選**：適用 DB-08、DB-13、DB-12、DB-11、DB-09、DB-10。在單獨 Store 用同一命令、原房、憑證雜湊、摘要、手數及時序，檢查提交或業務拒絕後的唯讀盤面、裁定、成員與期限；以各案的實際結果驗證這些 Store 命令是否承擔同一交易效果。領域 `play/resign/finish` 缺授權及交易，`addMove/createGame` 只為準備，`sync/assessRooms` 是潛在補寫者。若直接命令略過服務才有的效果，該層只能證明自身效果，HTTP 的裁定歸因仍缺排程隔離證據。已離席的最後在線無已知公開唯讀查詢，`members` 只列有效席，離房案例以結果優先順序辨識誤返回，無法驗證被移除席位的持久在線值。
- **已到期重播**：落子使用相同 Store 命令、憑證及摘要，獨立首讀另見 DB-11。准入、準備的 `registerRoom/joinRoom/ready` 具有原操作識別，然而參考宣告沒有證明可在重播時評估該原房期限並返回受限快照；`createRoom/addMember/createGame` 跳過收據。因而 BE-27、BE-28 保留原 Bearer、原 HTTP 狀態、原收據和當前快照斷言，以首次唯讀檢視保存，HTTP 的寫入歸因依排程控制證據。離開後原重播快照 `room=null` 的特例分別由 BE-06、BE-42 驗證。
- **聊天相關的候選**：BE-39、BE-40、BE-41、BE-43、BE-44 以合法發訊者、到期原席、讀取者的各別資格安排輸入。研究沒有宣告可獨立呼叫的發訊、重播或聊天保存 Store／領域入口。GET 是唯讀的聊天證據，無法回報誰核定棋局；`savedGame/members` 可檢視提交時點及期限，`sync/assessRooms` 會污染裁定歸因。訊息案保留 HTTP/持久化及兩頁顯示；不能證明命令自身落庫裁定時，沿用排程限制。
- **格式與未定細節**：HTTP 錯誤以合約狀態與 code 比對，`message` 沒有精確原文；正在對局時以房碼加入只斷言拒絕及同一席位，`ROOM_FULL`、`ROOM_UNAVAILABLE` 的優先次序未定。暫停時 `currentMemberId/turnNumber` 依合約可能保留，斷言行棋權與保存盤面。雛形的房碼、玩家與樣本不可代替執行時產生的識別。
- **工具與環境**：材料是宣告及設計，尚未執行產品測試。庫恢復、競爭交易、時鐘實際接線與真雙頁延遲待案例開發後驗證；NFR 沒有涵蓋網際網路延遲。既有人機規則細節僅有 UI 規劃及研究中的宣告，案例驗可進入、合法回應及控制狀態。亂數案例只比較兩個指定先手分支，沒有分布驗收。
