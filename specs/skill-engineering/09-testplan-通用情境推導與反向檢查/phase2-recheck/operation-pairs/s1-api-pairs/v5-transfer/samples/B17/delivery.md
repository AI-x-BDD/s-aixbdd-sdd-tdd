# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[規格](./spec.md)、[系統分析](./plan.md)、[技術堆疊](./techstack.md)、[研究](./research.md)、[HTTP 合約](./contracts/openapi.yaml)、[資料模型](./data/data-model.dbml)、[介面規劃](./ui/plan.md)。
- **不納入**：
  - 對戰技能，依規格排除。
  - 公開配對、會員、排行榜，首版採房碼與訪客身分。
  - 線上再戰、單方重開，終局後可由模式選單另開房。
  - 跨裝置接管、歷史清單，首版恢復限同房原身分。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立房間、原席位、棋局及基本同步 |
| 2 | US2 離線後在期限內續局 | US1 | 使用已確認的房間、原席位及首手 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 聊天使用入房與恢復原席位，並驗證發訊受到同一時限約束 |

- 依賴與優先序相符。基本同步先在 US1 等候房建立；在線時間與裁定由 US2 加入。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O1、O5、§4–5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §3.4、§4–5 | US1、US2 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O3、§4–5 | US1、US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1、US2 | 後端與資料庫測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1、US2 | 後端與資料庫測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom；`data/data-model.dbml` D3 | US1、US2、US3 | 後端與資料庫測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages | US2、US3 | 後端與資料庫測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D1 的房間、會員與操作收據 | US1～US3 | 後端與資料庫測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D2 的棋局與落子 | US1、US2、US3 | 後端與資料庫測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D3 的在線紀錄 | US1、US2、US3 | 後端與資料庫測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D4 的訊息排序 | US3 | 後端與資料庫測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與資料庫測試 | B1～B4、D1～D4 | JUnit 5、真 MySQL Testcontainers／直接 Store 與 HTTP 整合。 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1～F4 | Playwright Chromium，雙獨立頁接真後端與 MySQL。 | `npm --prefix connect-four/frontend run test:e2e` |

前端狀態測試可用既有 Node runner `npm --prefix connect-four/frontend test` 重現快照套用次序；目前斷言以 FE-03 的畫面為可觀察出口。D4 使用公開訊息 GET 的讀回驗證，研究與參考宣告未提供直接訊息資料存取介面。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| Seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`addMember`、`createGame`、`addMove` | D1、D2 | US1、US2 | 可重建已確認席位及棋步，供直接資料層案例安排前提 | 這些設定入口可略過正式授權及完整命令交易；不能取代正式行棋、離房或到期命令 |
| `OnlineRoomStore.members`、`moves`、`savedGame` | D1、D2、D3 | US1～US3 | 在任何後續同步／評估前擷取首份已提交棋步、裁定與在線時間；研究 §3 的 SELECT 摘錄支持唯讀 | 沒有房間狀態唯讀欄、收據列表、訊息列表或寫入者標記；不能當成命令 |
| `OnlineRoomStore.play`、`leave`、`sync` | D1、D2、D3 | US2 | 以原 tokenHash、相同棋局／手數、相同時間與新資料庫連線檢驗直接持久化命令 | HTTP 解析、Bearer 轉換、實際接線、錯誤映射；參考宣告本身未證明端點接線 |
| `OnlineRoomStore.assessRooms(Clock)` | D2、D3 | US2 | 定時路徑是否提交逾時；單獨直接呼叫以查其副作用 | 不能替代任何需帶原身分的命令，也不能證明實際排程啟動時點 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | US1、US2 | 房碼、席位、併送、操作識別與開局合同 | 實際畫面回饋 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2、D3 | US1、US2 | 正式身分、回合、落點、裁定與收據 | 排程是否搶先寫入，需首讀與隔離證據 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | US1、US2、US3 | 離房釋位、原頁續局、時間規則及鎖盤狀態 | sync 有寫入副作用，不能拿來確認上一命令已保存 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | US2、US3 | 授權、原文、順序、重送與訊息讀回；GET 合約無續期副作用 | 無已證實等價 Store 或 Service 發訊入口；GET 不會執行發訊或觀察裁定保存 |
| 模式選單、等待室與兩頁棋盤 | F1、F2 | US1 | 入口、準備、真實同步、晚到快照、防止非當前玩家落子、畫面呈現 | 所有 MySQL 競合次序與寫入者歸因 |
| 斷線、重整及離開的真實頁面 | F3 | US2 | 復原、認輸、等待與結果文字 | 不能排除背景定時程序已先完成裁定 |
| 聊天室與原頁重整 | F4 | US3 | 雙頁訊息文字、順序、草稿與純文字 DOM | 跨交易歸因與資料庫命令是否走同一鎖 |

### 期限情境的寫入者與首讀

- DB-03、DB-04、DB-05、DB-06、BE-24、BE-25、BE-27、BE-28、BE-29、FE-09、BE-39、BE-40 的 HTTP 路徑保留真實 Bearer、合約錯誤和傳輸。能更改期限或裁定的活動包括兩頁輪詢、正式 sync、定時評估及其他成員命令。每組預先安排最後在線，再由指定角色送出第一個命令。首次觀測只調用 SELECT 型 Store 查詢，訊息另用唯讀 GET。隨後的 sync 用於接線與畫面。Clock 控制時間的證據來自研究 §3–4，單獨凍結 Clock 不能排除同一時間的排程。
- 同步的等價候選是 `OnlineRoomService.sync(authorization, roomId)` 與帶原 tokenHash 的 `OnlineRoomStore.sync`。Service 仍需證實如何脫離 Spring 排程啟動。DB-04 直接建立 Store，不啟動 HTTP 或排程，再驗有資格的另一席返回並在首讀前保存 timeout。到期者只讀、不續期以及兩席次序仍由對應 HTTP 案驗證，Service 宣告本身未證實獨立作用。
- 落子候選包含畫面、HTTP、帶原 authorization 的 `OnlineRoomService.play`、帶原 tokenHash 的交易型 `OnlineRoomStore.play`，還有領域 `OnlineRoom.play` 與 `OnlineRoomStore.addMove`。後兩者只保護行棋或寫入，無同一房內角色及期限交易，不能替代。DB-05 可在不啟動排程下辨識在線當前玩家與雙到期列的交易效果；其他角色的 HTTP 列保留並按其各自時序查驗。
- 離房候選為畫面、HTTP、帶原 authorization 的 `OnlineRoomService.leave`、帶原 tokenHash 的交易型 `OnlineRoomStore.leave`。DB-06 獨立驗證在線與已到期角色在對手在線條件下的保存次序。領域 `OnlineRoom.resign`、`finish` 欠原席位權限與持久化交易；仍有資格但離線的角色及雙逾期先走原 HTTP 路徑。
- 發訊只有畫面和 B4 合約支持相同業務效果，參考宣告無等價 Service 或 Store 發訊操作。唯讀 GET 可辨識有權會員能見的新訊息，不能用來證明哪個寫入者完成裁定。B4 採獨立保存首讀，歸因仍取決於能否隔離排程或證明事件順序。
- `OnlineRoom.evaluate`、`checkIn` 可辨明時間規則，欠交易及原憑證驗證。定時 `assessRooms` 可先改寫結果，DB-03 單獨驗證其保存，勿作其他案例的前置評估。`members`、`moves`、`savedGame` 是觀測者，無法執行目標操作。

## 測試資料與環境

### 環境

- **資料庫**：JUnit 與 Chromium 案例使用隔離的 MySQL 8.4 InnoDB，採 Flyway 建置。每案、每獨立資料列重新建空庫；重啟服務的案例保留原庫。測試服務用 8194、5194。單獨 HTTP 整合可由研究 §4 的隔離環境選擇動態後端埠。
- **時間**：T=2026-12-13T00:00:00Z，以同一可控 UTC Clock 驅動業務時間；T 前綴的相對時間以秒加算，毫秒可表示。資料層直接傳具名時點，HTTP 和畫面案例按研究 §3–4 注入時鐘。非期限案例固定 T。若未證實實際服務共用此時鐘，期限的精度與排程次序仍待確認。
- **身分**：HTTP 的小明、小華、小美均使用獨立頁所產生的原 Bearer；不互傳憑證。本文 JSON 中 o1、o2 等表示操作 UUID，oN 具體代入 `00000000-0000-4000-8000-000000000000` 的末 12 位十進數補零 N。例如 o9 是尾碼 000000000009。`{roomId}`、`{code}`、`{gameId}` 指本案建房／開局回應所給的值，原會員取其 youMemberId。G2 是與回應 game.id 不同的合法 UUID，使用 `20000000-0000-4000-8000-000000000002`。直接 Store 案的 R1、M1、M2、G1、U(9) 分別為測試輸入 UUID，同上格式以尾碼 101、201、202、301、009 表示；H1、H2 分別 32 個 01 或 02 位元組，Q(9) 是 32 個 09 位元組的單次操作摘要輸入。HTTP 回應不得揭露原 Bearer。
- **先手**：正常套件把來源值固定選小明；準備案例個別固定選小華以驗第二分支；期限矩陣要換當前玩家時，重建新房並選相反先手，首手仍落欄 3。依研究 §4 現有環境有固定首席的來源；第二抽籤值為規劃中的控制，最早用於雙方準備案例。
- **單一寫入者**：直接 Store 案依研究 §3–4 使用資料庫連線來源，依資料庫初始化後在未開 HTTP context 的執行環境做命令與首讀。HTTP 案禁止兩頁背景同步與其他命令，目標命令後先獨立唯讀，再允許其它寫入者。HTTP 排程目前只有固定週期宣告，需有證據表明首次讀之前未評估該房，或有可獨立佐證寫入先後的觀測。首讀時如不能證明這個條件，仍可驗 HTTP、授權、可見結果及已存結果，歸因留待查證。
- **瀏覽器**：每案新建獨立 Chromium 頁面情境並從首頁進入，原頁重整保留 sessionStorage。全程只用本案隔離服務。頁面測試依 UI §3–5 的動作、文字與欄位。
- **同步計時**：兩頁前景連線，無人工加入延遲或回應保留。使用單一單調時鐘，每次從正式成功回應確認至對手畫面同時呈現落點及新回合。若畫面已於確認前呈現，確認時檢查已呈現，餘延遲為 0。
- **棋序**：從空盤按欄序輪流下棋，每個請求的手數從 1 起連續遞增、操作 UUID 取尾碼 500 加手數。直＝1,2,1,2,1,2,1；橫＝1,1,2,2,3,3,4；右上斜＝5,7,5,6,4,6,1,7,6,7,7；右下斜＝4,3,6,5,1,4,3,1,5,3,3,1,4。最後一格各為 (1,4)、(4,1)、(7,4)、(4,3)。
- **棋序（滿盤）**：最後一手連四＝2,7,5,3,6,6,1,1,2,4,5,5,2,4,3,3,6,3,7,5,6,2,3,5,3,4,5,2,7,1,1,7,7,7,4,4,6,4,2,6,1,1。和局＝2,7,5,3,2,3,6,1,6,1,6,1,1,2,7,2,7,2,4,3,4,6,1,5,7,6,2,7,1,6,4,5,7,4,3,5,3,4,5,5,4,3。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 一席等候房 | 小明一席，未準備 | 向 `POST /api/online/rooms` 送 {"operationId":"o1","nickname":"小明"}。room.id、code 與你自己的 memberId 取自回應。 | US1 BE-01 之後 |
| 雙席等候房 | 小明、小華同房且均未準備 | 由「一席等候房」，小華以自己的 Bearer 向 `POST /api/online/rooms/join` 送 {"operationId":"o2","code":"{code}","nickname":"小華"}。 | US1 BE-02 之後 |
| 開局空盤 | 小明先手、空盤 | 由「雙席等候房」，小明、小華向 `POST /api/online/rooms/{roomId}/ready` 依序送 {"operationId":"o4"}、{"operationId":"o5"}；gameId 取第二次回應的 game.id。以另一先手時由抽籤來源控制。 | US1 BE-06 之後 |
| 已確認一手 | 小明第 1 手在 (3,1)，輪小華 | 由「開局空盤」，小明向 `POST /api/online/rooms/{roomId}/moves` 送 {"operationId":"o7","gameId":"{gameId}","turnNumber":1,"columnNumber":3}，兩人於 T 同步一次。 | US1 BE-07 之後 |
| 滿欄棋盤 | 第 3 欄六顆交替，無四連，輪小明 | 由「開局空盤」，依序送第 1～6 手且欄均為 3，其他欄空白。 | US1 BE-07 之後 |
| 已結束的七手直連四 | 已確定小明連四 | 由「開局空盤」交替送環境段「棋序」的直向棋序。 | US1 BE-15 之後 |
| 畫面雙席等候房 | 獨立頁的小明及小華共房且未準備 | 依 FE-01 的第 1、2 步以「建立房間」「加入房間」完成，讀畫面產生的房碼。 | US1 FE-01 之後 |
| 畫面已開局 | 小明先手、雙頁板面為空 | 由「畫面雙席等候房」，依序各按「準備」，等候兩頁確認，先手固定小明。 | US1 FE-01 之後 |
| 一席保持在線 | 小明最後在線 T，小華保持在線；原第 1 手已存 | 由「已確認一手」，隔離小明，停掉他所有背景同步；由小華原 Bearer 在 T+4、8、12、16、20、24、29 秒同步。若案例需重啟，中斷服務時不改最後保存時間，恢復後可在指定時點續發。 | US1 BE-04 之後 且 US1 BE-07 之後 |
| 雙方隔離、期限錯開 | 小明最後在線 T，小華 T+1 秒 | 由「已確認一手」，只讓小華在 T+1 秒送一次 `POST /api/online/rooms/{roomId}/sync`，然後隔離兩頁直到案例指定的首個請求。 | US1 BE-04 之後 且 US1 BE-07 之後 |
| 已有兩則訊息 | 原兩則依序為小明「準備好了」、小華「輪到我了」 | 由「已確認一手」，固定 T，以 `POST /api/online/rooms/{roomId}/messages` 依序送 {"operationId":"o10","messageText":"準備好了"}、{"operationId":"o11","messageText":"輪到我了"}；用 `GET /api/online/rooms/{roomId}/messages` 讀取順序及兩筆序號。 | US3 BE-32 之後 |

棋序依重力逐手重播核對，終手前各序列均無四連。滿盤連四樣本終點 (1,6) 為後手，和局樣本終點 (3,6) 且無連線。欄從左起、列從底起；HTTP board 列的順序從頂到底。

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

- HTTP 狀態碼比對數值，錯誤代碼、角色、房間狀態、結果及文字比對原值。描述性回饋以可見意思驗證。畫面文字引號代表可見文字內容。序列比對按順序及數量逐筆相等。
- 「同一」「不變」比對指定快照的識別及值，「只有」比對成員或操作狀態的精確集合。棋盤逐格比對；落點用（欄，底起列），所有沒新增的格按案列保持。相同收據比對完整收據，沒有要求動態房間快照等值。
- 「無」「空」「沒有」比對不存在的內容或 schema 定義的 null 或空陣列。房外整份 JSON 不包含該房訊息或內部狀態。停用以使用者無法發出落子操作驗證。
- 「首次」表示前一次目標命令回應後，在第二個寫入者之前讀取。使用同一單調時鐘驗時間差，2.000 秒含等於。沒有指定提示原文時按 UI 規劃的可觀察結果比對。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證

#### DB-01 席位可由資料庫讀回

- **類型**：TDD Slice
- **介面／seam**：D1、D3／`OnlineRoomStore.createRoom`、`members`
- **意圖**：防止建房後遺失原席位或其最後在線時間
- **前置條件**：環境段「資料庫」、「時間」、「身分」
- **輸入**：以 `createRoom(R1, 'T001', M1, '小明', H1, T)` 建房。
- **觀測通道**：新連線的 `members(R1)` 回傳值
- **預期輸出**：恰為小明一席，識別 M1、未準備、最後在線為 T。
- **必須不變**：無，操作前尚無此房間
- **預期 Red**：席位空白或最後在線時間不同於 T。
- **需求依據**：FR-015

#### DB-02 唯一棋局與落子重建

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.createGame`、`addMove`、`savedGame`
- **意圖**：防止已提交的棋步在重開連線後遺失
- **前置條件**：環境段「資料庫」、「時間」、「身分」，以資料庫邊界開房並以 `addMember(R1,M2,'小華',yellow,H2,T)` 補第二席。
- **輸入**：以 `createGame(R1,G1,M1,T)` 開局，後以 `addMove(G1,1,3)` 寫入一手。
- **觀測通道**：`savedGame(R1)` 的獨立連線讀值
- **預期輸出**：讀回 G1、先手 M1、棋步恰為第 1 手第 3 欄，進行中且無勝方。
- **必須不變**：小明、小華原有席位識別不變，可用 `members(R1)` 讀取。
- **預期 Red**：G1 查無該手。
- **需求依據**：FR-015

#### BE-01 建立房間只分配一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房重送產生第二間房
- **前置條件**：環境段「資料庫」、「時間」、「身分」
- **輸入**：小明以原 Bearer 兩次送 {"operationId":"o1","nickname":"小明"}，第一次回應可丟棄但記錄其確認結果。
- **觀測通道**：兩次 HTTP 回應及 `members(roomId)`
- **預期輸出**：兩次 201，原收據、房間識別與房碼相同，房碼非空且只有小明席位。
- **必須不變**：重送前已確認的房間與席位識別不變。
- **預期 Red**：重送回不同房碼或創造第二席。
- **需求依據**：FR-001、FR-015、FR-016、US1-1

#### BE-02 兩人爭搶最後一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止同時加入突破兩席上限
- **前置條件**：Fixture「一席等候房」
- **輸入**：小華送 {"operationId":"o2","code":"{code}","nickname":"小華"} 與小美送 {"operationId":"o3","code":"{code}","nickname":"小美"}，兩請求重疊，並僅重送原勝方的同一請求。
- **觀測通道**：加入的三個回應及 `members(roomId)`
- **預期輸出**：最先提交者 201 並取得另一色席位，另一方 409 ROOM_FULL，原勝方重送 201 且收據相同。
- **必須不變**：原小明席位及房碼維持。
- **預期 Red**：兩個不同加入者均收到 201。
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 不存在或關閉的房碼無法加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止失效房碼取得席位
- **前置條件**：Fixture「一席等候房」
- **輸入**：小美以 {"operationId":"o3","code":"NO-ROOM","nickname":"小美"} 加入，再由小明以 {"operationId":"o4"} 離房。小美於關房後以 {"operationId":"o5","code":"{code}","nickname":"小美"} 加入。
- **觀測通道**：兩次加入的 HTTP 回應與 `members(roomId)`
- **預期輸出**：兩次加入均 404 ROOM_NOT_FOUND；房間沒有有效席位。
- **必須不變**：無，原席位因離房而釋放。
- **預期 Red**：已關閉房碼回 201 並分配舊席。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-04 會員同步保留自己的座位

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同房快照將對手的識別當成請求者
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小明、小華各以原 Bearer 同步，分別送空 body。
- **觀測通道**：兩次同步回應
- **預期輸出**：200；房間、房碼與兩個座位相同，各自的 youMemberId 對應自己的席位識別。
- **必須不變**：等候房先前未開局，game 仍為 null。
- **預期 Red**：兩人的 youMemberId 相同。
- **需求依據**：FR-001、FR-015、US1-1

#### BE-05 等候房離開會清除準備並可補位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止已準備狀態帶到補位後的新組合
- **前置條件**：Fixture「雙席等候房」，小華以 {"operationId":"o4"} 準備且留下已確認回應。
- **輸入**：小明以 {"operationId":"o5"} 離房並重送一次。小華同步後，小美以 {"operationId":"o6","code":"{code}","nickname":"小美"} 補位。
- **觀測通道**：準備回應、首次與重送的離房回應、小華同步及小美加入回應
- **預期輸出**：準備回應 game 為 null；離房 200，重送為原收據且 room 為 null；同步只見小華且 ready=false；補位 201 且雙方 ready=false。
- **必須不變**：room.id、code 與小華的席位維持。
- **預期 Red**：小華仍 ready=true，或離房重送再次變更席位。
- **需求依據**：FR-003、FR-007、FR-016、US1-3、US1-7

#### BE-06 雙方準備只開一盤

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/{roomId}/ready`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重複準備造成第二局
- **前置條件**：Fixture「雙席等候房」，環境段「先手」的兩種抽籤值各用一間新房。
- **輸入**：小明 {"operationId":"o4"}、小華 {"operationId":"o5"} 重疊提交；小華重送原請求，再以 {"operationId":"o6"} 準備一次；雙方同步。
- **觀測通道**：準備與同步回應，獨立 `savedGame(roomId)`
- **預期輸出**：首次雙方準備完成即 playing，同一 game.id、42 個空格、moveCount=0、turnNumber=1，firstMemberId 與 currentMemberId 均是抽定席；重送保留原收據，後續準備若回 ROOM_UNAVAILABLE 亦保留原局。
- **必須不變**：兩人座位不變。
- **預期 Red**：第二次準備開出不同 game.id 或房主總是先手。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 有效落子依重力換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法落子跳格或落錯欄
- **前置條件**：Fixture「開局空盤」
- **輸入**：小明送 {"operationId":"o7","gameId":"{gameId}","turnNumber":1,"columnNumber":3}，小華送 {"operationId":"o8","gameId":"{gameId}","turnNumber":2,"columnNumber":3}。
- **觀測通道**：落子回應及 `savedGame(roomId)`
- **預期輸出**：兩次 200，兩顆依序落在 (3,1)、(3,2)，落點顏色依各自 assignedSeat；moveCount 為 1、2，currentMemberId 依序為小華、小明，下一手為 2、3。
- **必須不變**：除新增的格以外其他格維持，仍進行中。
- **預期 Red**：手 2 出現在 (3,3) 或覆蓋 (3,1)。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-08 同一手並送及丟失回應後重試

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一操作確認兩顆棋
- **前置條件**：Fixture「開局空盤」
- **輸入**：小明以兩條連線同時送 {"operationId":"o7","gameId":"{gameId}","turnNumber":1,"columnNumber":3}，確認後小華送 {"operationId":"o8","gameId":"{gameId}","turnNumber":2,"columnNumber":4}，再由小明重試原請求。
- **觀測通道**：各命令回應與每組完成後的 `savedGame(roomId)`
- **預期輸出**：兩個並送都是 200、收據相同；第一次只保存第 1 手欄 3，換手給小華一次；最後重送回原收據且 room 是已確認兩手的當前快照。
- **必須不變**：初始已存在的棋局識別不變，重送不改第 2 手。
- **預期 Red**：兩筆首手或重送回退為僅一手。
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-09 相同憑證與操作識別限原請求

- **類型**：TDD Slice
- **介面／seam**：B1、B2／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重用操作識別改寫原操作
- **前置條件**：Fixture「已確認一手」
- **輸入**：小明將原 o7 改為欄 4 重送；再以相同 o7 呼叫準備。兩個變體各重建 Fixture。
- **觀測通道**：兩次錯誤回應與 `savedGame(roomId)`
- **預期輸出**：均 409 OPERATION_CONFLICT。
- **必須不變**：已確認的棋步序列、盤面、手數及先手、進行中結果不變。
- **預期 Red**：修改版實際重放原成功或回寫另一顆棋。
- **需求依據**：FR-016

#### BE-10 錯誤玩家的落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止後手搶走先手回合
- **前置條件**：Fixture「開局空盤」
- **輸入**：小華 送 {"operationId":"o9","gameId":"{gameId}","turnNumber":1,"columnNumber":4}。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步
- **預期輸出**：409 WRONG_TURN，沒有新棋步。
- **必須不變**：已確認的棋步序列、盤面、手數及先手及原結果等於送出前。
- **預期 Red**：回 200 或首次唯讀讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-11 舊手數的落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止用有效但舊的手數落子
- **前置條件**：Fixture「已確認一手」
- **輸入**：小華 送 {"operationId":"o9","gameId":"{gameId}","turnNumber":1,"columnNumber":4}。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步
- **預期輸出**：409 STALE_TURN，沒有新棋步。
- **必須不變**：已確認的棋步序列、盤面、手數及先手及原結果等於送出前。
- **預期 Red**：回 200 或首次唯讀讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-12 舊棋局的落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止以不同棋局識別落子
- **前置條件**：Fixture「已確認一手」
- **輸入**：小華 送 {"operationId":"o9","gameId":"G2","turnNumber":2,"columnNumber":4}。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步
- **預期輸出**：409 STALE_TURN，沒有新棋步。
- **必須不變**：已確認的棋步序列、盤面、手數及先手及原結果等於送出前。
- **預期 Red**：回 200 或首次唯讀讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-13 越界欄的落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止在盤外落子
- **前置條件**：Fixture「開局空盤」
- **輸入**：小明 送 {"operationId":"o9","gameId":"{gameId}","turnNumber":1,"columnNumber":0} 與 {"operationId":"o9","gameId":"{gameId}","turnNumber":1,"columnNumber":8}（分房）。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步
- **預期輸出**：400 INVALID_COLUMN，沒有新棋步。
- **必須不變**：已確認的棋步序列、盤面、手數及先手及原結果等於送出前。
- **預期 Red**：回 200 或首次唯讀讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-14 滿欄的落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第 7 顆被置於同一欄
- **前置條件**：Fixture「滿欄棋盤」
- **輸入**：小明 送 {"operationId":"o9","gameId":"{gameId}","turnNumber":7,"columnNumber":3}。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步
- **預期輸出**：409 COLUMN_FULL，沒有新棋步。
- **必須不變**：已確認的棋步序列、盤面、手數及先手及原結果等於送出前。
- **預期 Red**：回 200 或首次唯讀讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-15 橫、直及兩個斜向的連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止合法四連線漏判
- **前置條件**：Fixture「開局空盤」；使用環境段「棋序」中的四種連四樣本。
- **輸入**：每組逐欄交替落子，最後一手是目標命令。
- **觀測通道**：各落子回應；終手後先 `savedGame(roomId)`，再由雙方同步。
- **預期輸出**：終手前 in_progress；終手 finished、connect_four，勝方為終手者，雙方結果一致，currentMemberId 與 turnNumber 均為 null。
- **必須不變**：先前各格不移動，僅新增終手格。
- **預期 Red**：終手後仍 in_progress，或勝方是對手。
- **需求依據**：FR-005、FR-006、FR-015、US1-6

#### BE-16 滿盤依是否連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止總是把第 42 手判為和局
- **前置條件**：Fixture「開局空盤」；使用環境段「棋序」兩組 42 手樣本。
- **輸入**：交替落至第 41 手，再由小華送第 42 手，依樣本選第 1 欄或第 3 欄。
- **觀測通道**：第 41、42 手回應、`savedGame(roomId)` 及雙方同步
- **預期輸出**：第 41 手還在進行；42 手終局。第 1 欄樣本 connect_four 且勝方小華，第 3 欄樣本 draw 且無勝方，兩組皆無下一手。
- **必須不變**：舊 41 手位置保持。
- **預期 Red**：第 1 欄樣本被判 draw 或第 3 欄樣本仍 playing。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 終局後的新落子不能覆判

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後再寫入
- **前置條件**：Fixture「已結束的七手直連四」
- **輸入**：小華用新操作送 {"operationId":"o9","gameId":"{gameId}","turnNumber":8,"columnNumber":2}。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：七手棋步、進行終局的原勝方及 connect_four 保存值不變。
- **預期 Red**：出現手 8 或勝方遭改寫。
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-18 同一終手重送只裁定一次

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重複終手產生第二終局
- **前置條件**：Fixture「開局空盤」；依棋序「直」提交前六手。
- **輸入**：小明用兩條連線重疊送 {"operationId":"o70","gameId":"{gameId}","turnNumber":7,"columnNumber":1}。
- **觀測通道**：雙回應、首次 `savedGame(roomId)`
- **預期輸出**：200 與原收據相同，僅第 7 手新增，connect_four 及小明勝方唯一。
- **必須不變**：前六手全部維持。
- **預期 Red**：兩個終手的收據勝方不同，或第 7 手被寫兩筆。
- **需求依據**：FR-006、FR-016、SC-003

#### BE-19 房外憑證不能改寫房間

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／`POST /api/online/rooms/{roomId}/ready`、`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止持有房間識別的訪客冒用座位
- **前置條件**：Fixture「開局空盤」
- **輸入**：小美帶自己的 Bearer 分三房各送 {"operationId":"o9"} 準備、{"operationId":"o9","gameId":"{gameId}","turnNumber":1,"columnNumber":1} 落子或 {"operationId":"o9"} 離房。
- **觀測通道**：錯誤回應及首次 `members(roomId)`、`savedGame(roomId)`
- **預期輸出**：各為 403 ROOM_FORBIDDEN，回應不揭露房內狀態。
- **必須不變**：原成員、棋步與結果等於輸入前。
- **預期 Red**：房外請求成功認輸或新增落子。
- **需求依據**：FR-016

#### FE-01 兩頁完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／建房、加入、準備、落子
- **意圖**：防止同房的玩家無法完成一局直連四
- **前置條件**：環境段「瀏覽器」及環境段「先手」固定小明。
- **輸入**：
  1. 小明開「線上雙人」，在「暱稱」輸入小明，按「建立房間」。
  2. 小華於獨立頁選「線上雙人」，輸入自己的暱稱及小明頁顯示的房碼，按「加入房間」。
  3. 兩頁依序按「準備」，每次等確認。
  4. 兩位依序於可用欄輪流落子，欄序 1、2、1、2、1、2、1，每手等待雙頁顯示該手。
- **觀測通道**：兩頁上的房碼、座位、準備、棋盤、欄操作與回合文字
- **預期輸出**：
  1. 小明看到非空房碼及「等待朋友加入」。
  2. 兩頁顯示同一房碼及小明、小華各自的座位。
  3. 小明先手、空盤及 0 手在兩頁一致，只有小明可操作欄。
  4. 每步落到該欄最底空格且雙頁手數相同；前六手雙頁只開放輪到的一方。第七手兩頁均顯示「小明獲勝」，落子全停用。
- **必須不變**：兩頁保留原房碼及兩人各自座位。
- **預期 Red**：第 7 手兩頁勝方不同，或仍有欄可點。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 已滿制止第三頁加入

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止滿房提示缺失
- **前置條件**：環境段「瀏覽器」及 Fixture「畫面雙席等候房」
- **輸入**：小美以房碼和暱稱按「加入房間」。
- **觀測通道**：小美的入房表單及未變更的兩頁座位
- **預期輸出**：顯示「房間已滿」，維持在入房表單。
- **必須不變**：仍只顯示小明、小華兩席。
- **預期 Red**：顯示小美入房成功或缺少房滿提示。
- **需求依據**：FR-002、US1-2

#### FE-03 舊回應與別房回應不回退棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／對局畫面與同步回應
- **意圖**：防止晚到的舊快照覆寫已確認盤面
- **前置條件**：Fixture「畫面已開局」；保留同房第 0 手同步回應及另一房同格式回應。
- **輸入**：交付已確認第 1 手欄 3 的較新回應後，再交付被延遲的第 0 手與別房快照，分兩組。
- **觀測通道**：同一頁的房碼、棋盤、手數、回合與欄位狀態
- **預期輸出**：仍顯示 (3,1) 的棋子、1 手與小華回合，僅小華可落子。
- **必須不變**：已確認快照渲染的畫面維持。
- **預期 Red**：棋盤回到空盤或改為另一房。
- **需求依據**：FR-004、US1-4

#### FE-04 同機雙人紅黃輪替

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上模式改壞同機入口
- **前置條件**：環境段「瀏覽器」
- **輸入**：進「同機雙人」，依序下第 1、2 欄，返回模式選單。
- **觀測通道**：模式選單、棋盤及文字座位
- **預期輸出**：可落兩顆，依紅黃輪替並能回到模式選單。
- **必須不變**：無，進入前沒有對局盤面。
- **預期 Red**：同機入口仍要求房碼或同色連下。
- **需求依據**：FR-017、US1-8

#### FE-05 人機模式仍完成對手回合

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止人機模式失去電腦走棋
- **前置條件**：環境段「瀏覽器」
- **輸入**：進「人機對戰」，玩家下第 4 欄，等電腦回應並返回模式選單。
- **觀測通道**：兩個席位、棋盤與欄控制
- **預期輸出**：可見玩家與電腦；電腦走棋期間玩家輸入停用，其後只新增一顆合法電腦棋。
- **必須不變**：玩家第 4 欄棋子保持。
- **預期 Red**：玩家可在電腦走棋時下第二手，或棋盤沒有電腦棋。
- **需求依據**：FR-017、US1-8

#### FE-06 線上棋盤配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上對局畫面
- **意圖**：防止線上對局失去指定桌遊視覺
- **前置條件**：Fixture「畫面已開局」；小明、小華依序下欄 1、2。
- **輸入**：以鍵盤聚焦欄控制；寬及窄視窗各看一次。
- **觀測通道**：瀏覽器渲染的色彩、字族、棋盤及焦點
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C；使用 UI §2 的系統字族序列。欄可聚焦，窄畫面座位與聊天在棋盤後。
- **必須不變**：棋盤棋色與座位文字仍可辨認。
- **預期 Red**：背景色偏離 UI 色碼或欄無法以鍵盤聚焦。
- **需求依據**：FR-018、US1-8

#### FE-07 正常雙頁同步在兩秒內

- **類型**：TDD Slice
- **介面／seam**：F2／對手頁確認棋步與回合
- **意圖**：防止對手的已確認狀態超過兩秒才顯示
- **前置條件**：Fixture「畫面已開局」；環境段「同步計時」。
- **輸入**：小明點第 3 欄，記錄成功落子回應確認時刻；記錄小華頁首次同時顯示該手與「輪到你了」的時刻。
- **觀測通道**：同一單調時鐘、成功落子回應與接收頁可見畫面
- **預期輸出**：時間差 ≤ 2.000 秒；接收頁第 3 欄底列是小明棋子，手數 1，且小華可落子。
- **必須不變**：兩頁房碼與席位不變。
- **預期 Red**：確認後 2 秒仍缺棋步或新回合。
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-08 驗證

#### DB-03 定時評估保存唯一終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止評估只回報逾期而未保存結果
- **前置條件**：環境段「資料庫」、「時間」、「身分」；依 DB-01 的方式建房、以 DB-02 的方式補小華、開 G1 並存第 1 手欄 3；兩席的 lastSeenAt 都是 T。環境段「單一寫入者」
- **輸入**：直接呼叫 `assessRooms`，Clock 固定 T+30 秒；讀過之後，在 T+31 秒再評估。
- **觀測通道**：立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步，接著 以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間
- **預期輸出**：首次已保存 void、無勝方；第二次讀回同一結果。
- **必須不變**：一手欄 3、兩席最後在線均為 T。
- **預期 Red**：首次唯讀仍是 in_progress，或稍後結果被覆蓋。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-04 Store 直接同步讓另一席取得逾時勝利

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止有效原席位返回時只更新在線但沒有保存對手已逾時的裁定
- **前置條件**：環境段「資料庫」、「時間」、「身分」；直接建與 DB-03 相同的局，小明最後在線 T，小華建立時指定 T+1 秒；沒有啟動 HTTP。
- **輸入**：由 H2 呼叫 `sync(R1,H2,Clock)`，Clock=T+30 秒。
- **觀測通道**：命令回傳值；立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步，接著 以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間
- **預期輸出**：小華成功返回；保存 timeout、勝方 M2；小華確認在線為 T+30 秒。
- **必須不變**：小明最後在線仍為 T，原一手欄 3 保留。
- **預期 Red**：首次讀到 in_progress，即使其後服務端可補判。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 直接行棋交易不能延誤應到的裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止行棋交易在拒絕後回滾應有的逾期裁定
- **前置條件**：環境段「資料庫」、「時間」、「身分」；依 DB-03 建好一手。從 `members` 先確認指定時差及原席位，沒有啟動 HTTP 或定時評估。
- **輸入**：直接以 `play(R1,H2,U(9),Q(9),G1,2,4,now)` 作第一命令。A：最後在線為 T、T+29 秒，now=T+30 秒；B：最後在線同為 T，now=T+30 秒。角色為有原憑證摘要的當前玩家小華。
- **觀測通道**：命令的拒絕結果，隨即 立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步；以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間
- **預期輸出**：沒有新棋步；A 的首次唯讀已保存 timeout、M2 勝，B 已保存 void、無勝方。
- **必須不變**：原欄 3、手數及最後在線時間維持。
- **預期 Red**：命令拒絕但首次唯讀仍為 in_progress。
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-06 直接離房交易先完成逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止離房交易以認輸覆蓋已達期限的裁定
- **前置條件**：環境段「資料庫」、「時間」、「身分」；依 DB-03 建一手，小明最後在線 T、小華 T+29 秒；沒有啟動 HTTP。
- **輸入**：Clock=T+30 秒，各以獨立房執行 `leave(R1,H2,U(9),Q(9),Clock)`（在線席）或 `leave(R1,H1,U(9),Q(9),Clock)`（到期席）。
- **觀測通道**：命令結果、立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步；以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間
- **預期輸出**：兩組第一次唯讀都保存 timeout、M2 勝；到期席不得被當作合規離房，原有效席位仍可在成員查詢中讀得。
- **必須不變**：原棋步及未釋出成員最後在線時間不變。
- **預期 Red**：在線席先被判 resignation，或到期席拒絕後仍存 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### BE-20 在線門檻前仍可合法落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止在滿 5 秒之前先行暫停
- **前置條件**：Fixture「已確認一手」；兩席最後在線 T，小華在 T+4.999 秒同步。
- **輸入**：同一時刻小華送 {"operationId":"o9","gameId":"{gameId}","turnNumber":2,"columnNumber":4}。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步；以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間
- **預期輸出**：200，第 2 手在 (4,1)，仍 playing。
- **必須不變**：小明最後在線仍為 T，小華為 T+4.999 秒。
- **預期 Red**：出現 GAME_PAUSED，或小明在線時間被錯誤更新。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-21 五秒整即拒絕在線當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚未反映暫離的棋局在 5 秒整仍接受落子
- **前置條件**：Fixture「已確認一手」；兩席最後在線 T，小華在 T+4 秒同步一次，無其他請求。
- **輸入**：在 T+5.000 秒與 T+5.001 秒各用新房，小華直接送 {"operationId":"o9","gameId":"{gameId}","turnNumber":2,"columnNumber":4}；首次唯讀後才讓小華同步。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步；以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間；後續的同步回應
- **預期輸出**：409 GAME_PAUSED，首次保存仍只一手；小華同步顯示 paused，小明 presence=away。
- **必須不變**：原棋步及進行中結果未變；首次唯讀時兩席 lastSeenAt 仍為 T、T+4 秒。
- **預期 Red**：落子回 200 或被拒後唯讀仍查到第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-22 逾時前原頁身分恢復原棋局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止期限未滿的原會員喪失續局資格
- **前置條件**：Fixture「一席保持在線」；小明的原憑證保留，服務在 T+26 秒停止後重啟，MySQL 與時鐘保留。
- **輸入**：小明於 T+29.999 秒送空 body 同步，隨後小華同步；小美以自己的 Bearer 嘗試同步同一房。
- **觀測通道**：首次同步回應、`members(roomId)`、兩次後續回應
- **預期輸出**：小明 200、回原 youMemberId 且 canAct=true，playing；雙方看到原第一手與第 2 手待小華；小美 403 ROOM_FORBIDDEN 且沒有房內資料。
- **必須不變**：房間識別、席位、game.id、棋步和 in_progress 結果維持。
- **預期 Red**：重啟後變空盤、換座，或小美僅靠房間識別進房。
- **需求依據**：FR-010、FR-011、FR-015、FR-016、US2-3

#### BE-23 房碼不能接管仍保留的舊席位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止新憑證在原席位暫離時取得該席
- **前置條件**：Fixture「一席保持在線」；T+10 秒，小明暫離，小華在線。
- **輸入**：小美用自己的 Bearer、小明暱稱與原 code 送 {"operationId":"o9","code":"{code}","nickname":"小明"}。
- **觀測通道**：加入回應及 `members(roomId)`
- **預期輸出**：409 ROOM_UNAVAILABLE，無舊席位授權。
- **必須不變**：兩席與其最後在線時間不變。
- **預期 Red**：回 201 且會員識別為原小明。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-24 在線對手於到期時獲勝

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步先替已到期的席位延長期限
- **前置條件**：Fixture「一席保持在線」；環境段「單一寫入者」。
- **輸入**：小明（到期者）及小華（在線方）各自作第一個 T+30 秒同步，兩組重建各自房間。首次讀後再令小明以原憑證同步。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步；以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間；再次同步回應
- **預期輸出**：首次回 200、finished，timeout、小華獲勝；首次獨立讀已保存相同裁定；小明只能讀且 canAct=false，逾期後從未更新在線。
- **必須不變**：棋步、原席位、小明 lastSeenAt=T 維持。
- **預期 Red**：首次嘗試讓小明返回成為 online，或保存仍 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-25 尚有期限的離線對手返回才取得勝利

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止一席到期時提前判給仍離線的對手
- **前置條件**：Fixture「雙方隔離、期限錯開」；環境段「單一寫入者」。
- **輸入**：T+30 秒，小明（剛到期）先同步；唯讀查存檔。T+30.999 秒才由小華以原身分同步。
- **觀測通道**：各同步回應，逐次 立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步；以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間
- **預期輸出**：第一次 200、paused、in_progress，尚無勝方，小明 canAct=false；第二次 200、finished、timeout、勝方小華，首次唯讀已保存。
- **必須不變**：兩次均保留原盤；小明 lastSeenAt=T，第一步小華 lastSeenAt=T+1 秒。
- **預期 Red**：首讀已判 timeout，或小華返回後仍未保存 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-26 第二席的期限到達才作廢

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止兩席逾時作廢遭逾期報到覆蓋
- **前置條件**：Fixture「雙方隔離、期限錯開」；環境段「單一寫入者」，到 T+30 秒的未裁定狀態已單獨在前案驗證。
- **輸入**：兩個獨立房於 T+31 秒分別以先到期或剛到期的原 Bearer 同步。首次唯讀後在 T+32 秒令另一席同步。
- **觀測通道**：兩次同步回應，逐次 立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步；以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間
- **預期輸出**：第一回即 finished、void、無勝方，首次唯讀已保存；兩席 canAct=false，第二回相同。
- **必須不變**：原棋步與兩個原在線時間 T、T+1 秒不變。
- **預期 Red**：有席位重設期限，或保存為 timeout 並給出勝方。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-27 直接落子必須先評估三十秒期限

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子用原本看似可行棋的狀態跳過應有裁定
- **前置條件**：Fixture「一席保持在線」 或 Fixture「雙方隔離、期限錯開」；環境段「單一寫入者」。每列獨立重建，可交換先手以使發起者為原當前玩家。
- **輸入**：發起者均帶原 Bearer、正確 gameId、手數 2、欄 4，以 {"operationId":"o9","gameId":"{gameId}","turnNumber":2,"columnNumber":4} 當門檻後第一個命令。分組：T+30 秒 A 小華在線且小明到期，B 小明到期且小華在線，C 小明到期而小華仍可返回但離線，D 小華仍可返回但離線且小明到期；T+31 秒 E 雙方到期，小華發起。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步；以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間
- **預期輸出**：均拒絕；首次讀取所保存的結果 A、B 為 timeout、小華勝，C、D 為 in_progress 且無勝方，E 為 void、無勝方。
- **必須不變**：任何一組都維持原 1 手，兩席 lastSeenAt 不變。
- **預期 Red**：雖拒絕，A、B、E 首次唯讀仍為 in_progress；或 D 錯把有效但離線的玩家當成報到。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、FR-016、US2-4

#### BE-28 有效席位主動離開判認輸且只能一次

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止仍有資格的主動離開沒有留下認輸裁定
- **前置條件**：Fixture「已確認一手」；兩組分別在 T+1 秒進行中及 T+5 秒暫離中，小華在 T+4 秒同步，以確保暫離組只有小明離線。環境段「單一寫入者」
- **輸入**：小明以原憑證送 {"operationId":"o9"}，首次讀取後原樣重送，再由小華同步。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步；重送和對手同步回應
- **預期輸出**：首次 200 並保存 resignation、小華獲勝；重送 200、相同收據且 room=null；對手看到終局、無下一手。
- **必須不變**：第 1 手棋子及手數保留。
- **預期 Red**：首次唯讀仍為 in_progress 或重送覆判。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-29 離開不得延後三十秒逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離房在逾時後先判認輸
- **前置條件**：Fixture「一席保持在線」 或 Fixture「雙方隔離、期限錯開」；環境段「單一寫入者」，每列獨立。
- **輸入**：以 {"operationId":"o9"} 發送首個命令：T+30 秒 A 尚在線的小華主動離開，B 已到期小明離開且小華在線，C 已到期小明離開且小華暫離但仍具資格；T+31 秒 D 兩席逾時令小華離開。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步；以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間
- **預期輸出**：A 先保存 timeout、小華勝，依已裁定方式離房；B、C、D 拒絕，B 保存 timeout、小華勝，C 保存原 in_progress 無勝方，D 保存 void 無勝方。B、C、D 的會員未被主動釋出。
- **必須不變**：原棋步保留；仍留席者 lastSeenAt 不變。
- **預期 Red**：A 或 B 被改判 resignation；或 D 拒絕但第一次讀取還未作廢。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### BE-30 有效暫離者離開並非報到

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止還可返回的暫離者主動離開時被當成報到並判對手逾時負
- **前置條件**：Fixture「雙方隔離、期限錯開」；環境段「單一寫入者」。
- **輸入**：T+30 秒，小華在自己仍未到期且小明已到期時帶原 Bearer 送 {"operationId":"o9"}。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步；以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間
- **預期輸出**：200；小華未以同步返回，依暫停對局的主動離房規則保存 resignation，勝方小明。
- **必須不變**：小明原席位、lastSeenAt 與已確認棋步維持。
- **預期 Red**：保存為 timeout、小華勝，或忽略小華仍有資格而拒絕。
- **需求依據**：FR-008、FR-010、FR-015、US2-1、US2-4

#### BE-31 已裁定後仍可讀回原結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止重啟或日後離房覆寫既有連四終局
- **前置條件**：Fixture「已結束的七手直連四」
- **輸入**：在 T+1 秒以同一資料庫停止及重啟服務，先以小明、小華原憑證同步，後由小華用 {"operationId":"o9"} 離房。
- **觀測通道**：兩次同步回應及離房回應；立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步
- **預期輸出**：可讀回原終局與棋步；任何回應後的保存結果仍為 connect_four、小明獲勝。
- **必須不變**：原 game.id、房間識別、第 1 至 7 手及原勝方不變。
- **預期 Red**：返回後重算為 void 或被覆蓋為 resignation。
- **需求依據**：FR-010、FR-011、FR-015、FR-016、US2-4

#### FE-08 隔離連線後在期限內續局或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／對局、等待重連、恢復與結果
- **意圖**：防止原位重整後無法依剩餘期限續局或取得裁定
- **前置條件**：Fixture「畫面已開局」；環境段「時間」。以兩個獨立房分別驗續局及到期。
- **輸入**：
  1. 兩間房皆由小明在第 3 欄先下一手，等待雙頁確認。
  2. 隔離小明頁，保持小華頁可同步，將小明最後在線時間推進到滿 5 秒。讓小華嘗試操作任一欄。
  3. 續局房在 T+29.999 秒恢復小明頁連線並重整。到期房在 T+30 秒由小華頁同步，小明再重整。
- **觀測通道**：兩頁的座位、棋盤、手數、回合、欄狀態及訊息提示
- **預期輸出**：
  1. 兩頁同見第 3 欄底格及 1 手，輪到小華。
  2. 小華保留一手並顯示「等待重連」，欄不可操作。
  3. 續局房小明回原座位，雙頁仍是一手，只有小華可操作；到期房小華獲勝、雙頁欄鎖定，小明重整不能再次操作。
- **必須不變**：兩條支線都保留第 3 欄的第一顆棋及原棋局。
- **預期 Red**：到期房可再落子，或續局房回到空盤。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-09 主動離開告知對手獲勝

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止認輸後對手畫面仍可落子
- **前置條件**：Fixture「畫面已開局」
- **輸入**：小明按「離開房間」，在「離開將判為認輸」確認。
- **觀測通道**：小華頁的結果及欄控制
- **預期輸出**：顯示「小華獲勝。小明已認輸」，所有欄鎖定。
- **必須不變**：最後確認的空盤和 0 手不變。
- **預期 Red**：小華仍可以提交落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-009、FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US2-4、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-10 驗證

#### BE-32 房內訊息原樣保存且可唯讀取回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法房內文字在寫入後遺失內容、來源或順序
- **前置條件**：Fixture「已確認一手」
- **輸入**：小明依序送 {"operationId":"o10","messageText":"準備好了"}，小華送 {"operationId":"o11","messageText":"輪到我了"}；等候房、進行中及已終局各重建一次，對局進行組使用已有一手的局。
- **觀測通道**：發訊回應、由雙方原 Bearer 的首次 GET、立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步
- **預期輸出**：兩次送出均 200；兩頁讀到包含兩個不同 sequenceNumber 的有序清單，內容和暱稱依序為小明「準備好了」、小華「輪到我了」。
- **必須不變**：原棋步、回合與結果維持。
- **預期 Red**：第二筆錯用小明名稱，或首讀缺少已確認訊息。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-33 Unicode 碼位上限含一百

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天按 UTF-16 長度或錯誤邊界截斷
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：小明各在新房送 o12，messageText 為 99、100、101 個「😀」之一。
- **觀測通道**：發訊回應、雙方直接 GET
- **預期輸出**：99 和 100 個回 200，原字完整且恰增加一筆；101 個回 400 MESSAGE_TOO_LONG 且清單不新增。
- **必須不變**：原兩筆內容、發訊者與順序維持。
- **預期 Red**：100 個被拒或 101 個被截成 100 個後保存。
- **需求依據**：FR-012、FR-013、US3-2

#### BE-34 空白訊息不可保存

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白訊息混入歷史順序
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：小明送 {"operationId":"o12","messageText":"  "}。
- **觀測通道**：發訊回應，立即由小華 GET
- **預期輸出**：400 MESSAGE_BLANK 且有可理解的結果。
- **必須不變**：原有兩筆清單完全相同。
- **預期 Red**：拒絕但 GET 多了一筆空白訊息。
- **需求依據**：FR-013、US3-2

#### BE-35 房外訪客看不到房內訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止非會員讀到房內訊息
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：小美憑自己的 Bearer 並使用已知 roomId 送 GET。
- **觀測通道**：小美的整份回應；小華的 GET 作前後比對
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應沒有任何該房訊息。
- **必須不變**：小華仍可讀到原兩筆和原順序。
- **預期 Red**：回應即使是 403，仍含「準備好了」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-36 房外訪客不能發訊

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止非會員寫入房內歷史
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：小美用自己的 Bearer 送 {"operationId":"o12","messageText":"小美入房了"}。
- **觀測通道**：小美回應，立即由小華 GET
- **預期輸出**：403 ROOM_FORBIDDEN，回應沒有房內訊息，小華未讀到該筆。
- **必須不變**：原有兩筆清單完全相同。
- **預期 Red**：拒絕回應後小華卻讀到「小美入房了」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-37 訊息並送及回應遺失後可重播

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送同一操作留下重複訊息
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：小明在兩線重疊送 {"operationId":"o12","messageText":"同一則"}，記錄第一次確認後再重送。
- **觀測通道**：三次發訊回應、兩席 GET
- **預期輸出**：三次原收據等值，序號相同；房內恰新增一筆「同一則」。
- **必須不變**：舊兩筆的內容、來源與順序相同。
- **預期 Red**：重送發出兩筆同文字不同序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-38 不同發訊者的同時送出仍具固定次序

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重疊寫入搶同一房內序號
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：小明以 {"operationId":"o12","messageText":"左"} 與小華以 {"operationId":"o12","messageText":"右"} 並送。
- **觀測通道**：兩份收據與各自 GET
- **預期輸出**：兩次均 200，兩個不同序號都大於原序號；兩人的清單皆依收據的 sequenceNumber 排列「左」「右」。
- **必須不變**：原兩筆內容、順序與發送者維持。
- **預期 Red**：兩份收據序號相同或只有一則保存。
- **需求依據**：FR-012、FR-015、FR-016

#### BE-39 有效暫離者發訊不報到

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息更新暫離成員的最後在線
- **前置條件**：Fixture「已有兩則訊息」；兩人最後在線 T，固定到 T+5 秒，小華用同步保持在線，小明無同步。
- **輸入**：小明傳送 {"operationId":"o12","messageText":"我稍後回來"}。
- **觀測通道**：發訊 200 回應、以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間、小華唯讀 GET，再讀 `savedGame(roomId)`
- **預期輸出**：訊息新增一次；小明 lastSeenAt 仍是 T，回應沒有把該次發訊視作返回。
- **必須不變**：小華最後在線時間、原盤、手數、棋局結果與前兩則訊息不變。
- **預期 Red**：小明 lastSeenAt 變成 T+5 秒，或盤面回到可行棋。
- **需求依據**：FR-009、FR-010、FR-012、FR-015

#### BE-40 發訊不得跳過已到的三十秒期限

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊回應完成時應有的逾期裁定仍未保存
- **前置條件**：Fixture「一席保持在線」 或 Fixture「雙方隔離、期限錯開」；同一局先在 T 發送兩則如「已有兩則訊息」，環境段「單一寫入者」。
- **輸入**：用原 Bearer 發送 {"operationId":"o12","messageText":"門檻訊息"} 作為門檻後首個命令。T+30 秒 A 小華在線且小明到期，B 小明到期且小華在線，C 小明到期且小華暫離但仍在期限內，D 小華暫離具資格且小明到期。T+31 秒 E 兩席到期由小華送。每組獨立。
- **觀測通道**：命令回應，立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀查保存結果、勝方與棋步；以 `OnlineRoomStore.members(roomId)` 唯讀查原席位與最後在線時間；由仍有會籍且允許讀的另一席立即 GET，禁止先同步
- **預期輸出**：A 接受發訊且保存 timeout、小華勝；B 拒絕但也保存該裁定。C 拒絕且無勝方。D 可發訊但仍等待返回，沒有裁定或在線續期。E 拒絕且首次讀取已保存 void。獲准讀訊的組別，只有 A、D 多出「門檻訊息」。
- **必須不變**：所有組別先前的棋步與最後在線時間不變；GET 可讀的組別保留原兩則順序。
- **預期 Red**：B 回應 403，第一次 `savedGame` 仍為 in_progress；或 D 讓小華被報到而過早得勝。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US2-4

#### BE-41 重啟後讀回終局和已確認訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止棋局或訊息資料只留在服務記憶體
- **前置條件**：Fixture「已有兩則訊息」；固定 T，依環境段「棋序」從已有欄 3 的首手讓小華、小明分別落欄 4、3，依 4、3、4、3 完成直連四；在 T+1 秒關服務，保留資料庫與兩個原憑證。
- **輸入**：於 T+2 秒重啟。小華先 GET，再用兩席各同步。
- **觀測通道**：首個 GET、兩個同步回應及 `savedGame(roomId)`
- **預期輸出**：兩則訊息與重啟前完全相同，原房間、席位與 game.id 存在；盤面恰七手，保存 connect_four、小明勝。
- **必須不變**：原訊息序號、內容、來源與棋步不變。
- **預期 Red**：首個 GET 只剩零筆，或保存結果回到 in_progress。
- **需求依據**：FR-011、FR-015、SC-004

#### FE-10 兩個原頁與一個房外訪客驗證聊天

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4／聊天室與原頁重整
- **意圖**：防止重整後聊天順序變更或房外得知訊息
- **前置條件**：Fixture「畫面已開局」，小明先下第 3 欄，小美有獨立未入房頁面。
- **輸入**：
  1. 小明在聊天室送「準備好了」，確認後小華送「輪到我了」。
  2. 小明在原分頁重新整理，等同步恢復後再看兩頁聊天。
  3. 小美保持房外，用自己的 Bearer 與這間房的 roomId 對訊息路徑送 GET。
- **觀測通道**：房內兩頁訊息清單、送件人、盤面、手數和回合；小美頁與 GET 回應
- **預期輸出**：
  1. 兩頁依序顯示小明「準備好了」、小華「輪到我了」。
  2. 原小明席位恢復，兩頁順序、文字、發訊者同前。
  3. 小美頁看不到該房訊息，GET 回 403 ROOM_FORBIDDEN 且整份回應沒有兩則文字。
- **必須不變**：兩個房內頁面一直保留第 1 手欄 3、小華回合及原兩個座位。
- **預期 Red**：重整後順序交換，或房外回應出現任一則房內文字。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-11 有標記符號的內容以原字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止純文字被渲染成元素
- **前置條件**：Fixture「畫面已開局」
- **輸入**：小明在聊天室送 `<b>將軍</b>`。
- **觀測通道**：兩頁的可見文字及訊息 DOM
- **預期輸出**：兩頁顯示完整字串 `<b>將軍</b>`，對應訊息以文字呈現且無該字串產生的 b 元素。
- **必須不變**：原棋盤與輪到的玩家相同。
- **預期 Red**：只見粗體「將軍」，開頭與結尾符號遺失。
- **需求依據**：FR-012、FR-014、US3-3

#### FE-12 無效草稿的聊天輸入提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止輸入被拒絕時缺少原因或丟失草稿
- **前置條件**：Fixture「畫面已開局」；先由小華送「在嗎」。
- **輸入**：小明分房送兩空格及 101 個「好」。
- **觀測通道**：輸入區、訊息列表及提示
- **預期輸出**：分別顯示「請輸入訊息」及「訊息最多 100 字」。
- **必須不變**：草稿內容與原有「在嗎」訊息維持。
- **預期 Red**：輸入區被清空，或列表出現被拒的內容。
- **需求依據**：FR-013、US3-2


## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁從落子確認到對手顯示該手及回合 ≤ 2 秒 | TDD Slice | FE-07 | 門檻可用單次事件時間差直接斷言，規格未指定統計量。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 房間入口與准入 | US1 | BE-01、BE-02、BE-04、FE-01 |
| FR-002 兩席限制與房碼拒絕 | US1 | BE-02、BE-03、FE-02 |
| FR-003 雙方準備與唯一空盤 | US1 | BE-05、BE-06、FE-01 |
| FR-004 棋盤同步與回合 | US1 | BE-07、BE-08、FE-01、FE-03 |
| FR-005 合法落子與拒絕 | US1、US2 | BE-07、BE-08、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-17、FE-01、DB-05、BE-20、BE-21、BE-27 |
| FR-006 連四、和局與終局 | US1 | BE-15、BE-16、BE-17、BE-18、FE-01 |
| FR-007 等候離房與房碼失效 | US1 | BE-03、BE-05 |
| FR-008 認輸 | US2 | DB-06、BE-28、BE-29、BE-30、FE-09 |
| FR-009 暫離與暫停 | US2、US3 | BE-20、BE-21、BE-27、FE-08、BE-39 |
| FR-010 期限、報到與裁定保存 | US2、US3 | DB-03、DB-04、DB-05、DB-06、BE-20、BE-21、BE-22、BE-24、BE-25、BE-26、BE-27、BE-29、BE-30、BE-31、FE-08、BE-39、BE-40 |
| FR-011 原身分續局 | US2、US3 | BE-22、BE-23、BE-31、FE-08、BE-41 |
| FR-012 房內聊天 | US3 | BE-32、BE-33、BE-37、BE-38、BE-39、BE-40、FE-10、FE-11 |
| FR-013 房外與無效訊息拒絕 | US3 | BE-33、BE-34、BE-35、BE-36、FE-10、FE-12 |
| FR-014 純文字顯示 | US3 | FE-11 |
| FR-015 保存與恢復 | US1、US2、US3 | DB-01、DB-02、BE-01、BE-04、BE-15、BE-16、DB-03、DB-04、DB-05、DB-06、BE-22、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、FE-08、BE-32、BE-37、BE-38、BE-39、BE-40、BE-41、FE-10 |
| FR-016 權限、競爭與重送 | US1、US2、US3 | BE-01、BE-02、BE-05、BE-06、BE-08、BE-09、BE-17、BE-18、BE-19、DB-03、BE-22、BE-23、BE-24、BE-26、BE-27、BE-28、BE-29、BE-31、BE-36、BE-37、BE-38、BE-40 |
| FR-017 既有模式 | US1 | FE-04、FE-05 |
| FR-018 線上介面 | US1 | FE-06 |
| NFR-001 本機雙頁同步兩秒 | US1 | FE-07 |
| SC-001 雙頁七手連四 | US1 | FE-01 |
| SC-002 看見最新棋步與回合 | US1 | FE-07 |
| SC-003 同一手只確認一次 | US1 | BE-08、BE-18 |
| SC-004 原席位房間續接 | US3 | BE-41、FE-10 |
| SC-005 房內看到訊息且房外為零 | US3 | BE-32、BE-35、FE-10 |

- FR-016、SC-003 的精確競合、收據重送及同時送出只由後端測試負責，瀏覽器的雙擊及輪詢無法穩定約束提交交錯。
- FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 的瀏覽器純文字、模式與視覺、雙頁旅程、回合可見時間由前端畫面驗證，後端沒有畫面可供確認。FR-014 的訊息原字儲存仍由 B4 驗證。
- FR-010 涵蓋暫離／續局／逾時及各命令保存結果；三十秒門檻命令的 HTTP 歸因與尚待確認的控制條件見下節。

## 風險與未涵蓋

- **排程競合與觀測**：研究 §3–4 支持固定時鐘、同 DB 重啟與唯讀查詢，未證實實際服務排程可獨立控制。若第一個 HTTP 回應與唯讀前已被 `assessRooms` 或另一同步寫入，timeout／void 的可見、保存值仍可驗，不能據此歸因於被測 HTTP 命令。直接 DB-04～DB-06 按各案角色與前提驗交易層，正式 HTTP 額外路徑見 Seams。發訊缺等價獨立公開命令，在具備排程隔離或可查寫入順序之前無法證明發訊本身先保存裁定，尤其拒絕但正確終局可能由排程補寫。
- **尚待觀測的副作用**：直接查詢不提供房間 status 的原始保存值或操作收據清單，等待狀態從合約快照驗證，裁定以首次 savedGame 驗證。當兩席到期且已無具有效讀取資格的席位，發訊拒絕案無法透過既有 GET 排除資料庫有未顯示的額外訊息。跨房共用收據鍵失敗交易的完整中途回滾欠獨立故障注入能力。
- **能力與範圍**：框架與容器實際接線、二種抽籤值的控制、真實計時與排程能力留在測試執行時確認。人機模式的所有舊策略缺可執行基準，本計畫驗模式入口、停用時機與合法電腦落子。錯誤合約 message 只要求可理解，除 UI 已列文字之外按錯誤 code 與可見行為斷言。兩秒驗證只適用 NFR 指定的本機環境。
