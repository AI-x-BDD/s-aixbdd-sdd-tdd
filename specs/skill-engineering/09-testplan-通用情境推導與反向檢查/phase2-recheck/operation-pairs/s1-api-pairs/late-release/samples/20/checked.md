# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 公開配對、帳號、排行榜、對戰技能、線上再戰、單方重開、跨裝置接管與歷史清單，依規格排除。FR、NFR、SC 均納入。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先有房、席位、盤面與同步 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 以已驗證的棋局與同步建立時間前提 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 以原房、原席及期限行為驗證訊息權限 |

- 案例各自建立資料。後案只重用已在此前驗證的公開行為。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3–5 O1/O5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2–5 O2 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3–5 O3 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3–5 O4 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom/joinRoom/markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom/leaveRoom | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage/listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5／HTTP、MySQL Testcontainers | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium／獨立頁面 | `npm --prefix connect-four/frontend run test:e2e` |

D4 從正式 HTTP 讀回保存訊息，research.md §3 未列可直接呼叫的聊天 Store 方法。D1–D3 使用下列可確認的 Store seam。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`members` | D1、D3 | 房主、席位、已保存最後在線時間 | HTTP 授權與回應格式 |
| `OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame` | D2 | 異連線讀取保存棋步與裁定 | HTTP 身分及 UI |
| `OnlineRoomStore.assessRooms` | D2、D3 | 依各期限時點保存裁定 | 排程接線、觸發歸因至 HTTP 命令 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、準備及重播 | 畫面、直接存取能力 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 重力、棄絕非法操作、裁定、重播 | 單由回應無法確認誰提交裁定 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 授權、續期、狀態與離房結果 | 排程與命令競爭中的實際寫入者 |
| `GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages` | B4、D4 | 聊天資格、內容、次序、同庫重啟保留 | 欄位渲染、獨立 Store 聊天接線 |
| 模式選單、入房和準備、欄位操作、離房重整、聊天 | F1、F2、F3、F4 | 角色操作、同步、文字與可見裁定 | 交易原子性與首次保存歸因 |
 
| `OnlineRoomStore.play`、`leave`、`sync` | D1、D2、D3 | 同原身分執行命令後，首讀是否已保存裁定及維持棋步／期限 | Controller 映射、實際 HTTP 授權接線、前端呈現 |
 
以上以 research.md §2–4、公用宣告與合約為依據，均為待建或待確認接線。各操作最早可於該 seam 首個案例使用。

## 測試資料與環境

### 環境

- **資料庫與時間**：每個案例及獨立試次用全新 Testcontainers MySQL 8.4 `connect_four_test`，套用 Flyway；重啟案例在同一容器只重啟應用。t0 固定為 2026-12-13T00:00:00Z，其他 t 值是相對 t0 的秒數，保留微秒。首手控制為小明；席色以回應為準。research.md §3–4 記載測試時鐘、先手來源及同庫重啟入口。
- **瀏覽器**：空資料庫，Chromium 每人獨立 BrowserContext 與前景頁面，隔離於 8194／5194。同一單調時計時；NFR 試次不注入延遲。非效能案例可在公開同步回應上安排傳送順序。
- **動作資料**：O1 至 O13 是測試輸入 UUID，格式 `00000000-0000-4000-8000-0000000000NN`，NN 為兩位十進位編號。未另寫 ID 的每手使用 `00000000-0000-4000-8000-0000000001NN`，NN 為手數，按伺服器回合送 `turnNumber`，同一操作重試保持原內容。小明第 1 手使用 O7。HTTP 以各頁各自生成並保存的原 Bearer 操作。R、M、G 為直接 Store 測試輸入 UUID（尾數 901、902、903，同格式其餘數字為零），H明為 32 位元組皆為十六進位 11 的識別摘要；HTTP 房碼、ID、席色自建立、加入或準備回應擷取。由 HTTP 建立的獨立 Store 試次，R、G、席位識別取自實際 HTTP 回應，H明／H華為同一原憑證的持久層摘要，S7／S8／S9／S102 為依 D1 正式摘要規則對相應操作、目標與輸入計算的值；重播沿用原值。
- **獨立 Store**：依 research.md §3–4 的測試容器連線構造 Store。需要排除排程時，完成前提後關閉所有 HTTP context 與頁面，再推進時鐘、呼叫目標 Store 方法及首次唯讀查詢。HTTP 案例關閉其他頁面同房請求；測試 context 排程仍可能執行。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層一席 | R，房碼 K7M4PX，房主 M 小明 | `createRoom(R,K7M4PX,M,小明,H明,t0)` | US1 DB-01 之後 |
| 小明房 | 小明一席 | 小明 O1 `POST /api/online/rooms` nickname=小明 | US1 BE-01 之後 |
| 雙席等候房 | 小明、小華 | 小明房，小華 O2 `POST /api/online/rooms/join` 帶回應的 code、nickname=小華 | US1 BE-02 之後 |
| 空盤 | 小明先手的小明、小華同房 | 雙席等候房，依序以 O3、O4 `POST /api/online/rooms/{roomId}/ready`，雙方最後在線 t0 | US1 BE-03 之後 |
| 一手盤 | 小明欄 3 底格，輪小華 | 空盤，小明 O7 對 G 用 `POST /api/online/rooms/{roomId}/moves` 送第 1 手欄 3 | US1 BE-06 之後 |
| 空盤雙頁 | 小明、小華原頁，已開局 | 依七手旅程步驟 1、2 建房入房及準備 | US1 FE-01 之後 |
| 小明先到期、對手在線 | 一手盤，小明最後 t0、小華 t27 | 建立一手盤，小華於 t27 `POST /api/online/rooms/{roomId}/sync`；兩手變體先於 t0 小華送第 2 手欄 4 | US1 BE-15 之後 |
| 小明先到期、對手暫離 | 一手盤，小明 t0、小華 t10 | 建立一手盤，小華於 t10 用原身分同步 | US1 BE-15 之後 |
| 隔離評估盤 | 一手盤，小明 t0、小華 t0 或 t27 | 建立一手盤；錯過界線試次小華先於 t27 同步；到界線前關閉 HTTP context 及頁面，保留同庫 | US1 BE-15 之後 |
| 房內兩訊息 | 一手盤及兩則原訊息 | t0 小明 O10 POST messages「你好」，小華 O11 POST messages `<b>將軍</b>` | US3 BE-29 之後 |

「滿盤序列」以 1 起算欄，第 1 手為小明。
 
- 甲：6,4,2,1,4,6,3,5,1,2,7,1,3,2,5,7,4,4,6,1,2,1,1,4,4,2,6,2,3,7,6,3,3,5,7,5,5,6,5,3,7,7。
- 乙：4,6,1,2,7,3,1,2,7,7,5,7,5,4,4,6,1,7,7,2,3,5,4,3,6,4,2,1,2,1,5,1,2,4,6,3,3,6,3,6,5,5。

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

- 等於、相同、保留、仍為：純量逐值，物件按相關欄位，陣列按元素與順序比較；席集合按 ID 比對成員及數量。無勝方、無下一手及無可回快照用 null，空清單用 []。
- 恰、只、未增加：比較輸出或唯讀結果的實際數量。已確認棋步比較手數、欄及順序，棋盤比 42 格；文字逐 Unicode 碼位，色碼比較同等 sRGB。
- 不含：遍歷回應的所有欄位。≤ 2 秒：同一單調時計的顯示時刻減落子成功時刻，至多 2000 毫秒。

### US1 與朋友從建房玩到終局

#### DB-01 房主與席位可讀回

- **類型**：TDD Slice
- **介面／seam**：D1／createRoom、members
- **意圖**：保存後找不到房主
- **前置條件**：環境「資料庫與時間」
- **輸入**：createRoom(R, K7M4PX, M, 小明, H明, t0)
- **觀測通道**：members(R) 首讀
- **預期輸出**：恰一席：M、小明、ready=false、lastSeenAt=t0
- **必須不變**：無，原先沒有房
- **預期 Red**：找不到 M
- **需求依據**：FR-015

#### DB-02 落子可按手數取回

- **類型**：TDD Slice
- **介面／seam**：D2／createGame、addMove、savedGame、moves
- **意圖**：保存後棋步位置遺失
- **前置條件**：Fixture「資料層一席」
- **輸入**：createGame(R,G,M,t0)；addMove(G,1,3)
- **觀測通道**：moves(G)、新連線 savedGame(R)
- **預期輸出**：回合與欄序列等於 [(1,3)]；棋局 G、先手 M、結果 in_progress
- **必須不變**：房主 M
- **預期 Red**：棋步清單為空
- **需求依據**：FR-015

#### BE-01 重送建房取得原席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：重送建出第二間房
- **前置條件**：環境「資料庫與時間」
- **輸入**：小明送兩次相同 {operationId:O1,nickname:小明}
- **觀測通道**：兩份回應、members
- **預期輸出**：兩份均 201；receipt 相等；room.id、code、youMemberId 相同，恰一席
- **必須不變**：首次確認的小明席
- **預期 Red**：重送取得第二房碼
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 同搶最後一席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：競爭造成第三席
- **前置條件**：Fixture「小明房」
- **輸入**：小華、小美各以自身暱稱、房碼、O2 同時加入，收兩份回應後由成功者原樣重送
- **觀測通道**：回應及 members
- **預期輸出**：恰一筆首次 201、另一筆 409 ROOM_FULL；重送 201 且原 receipt 相同；恰小明與勝方兩席
- **必須不變**：小明席 ID
- **預期 Red**：兩人均首次加入成功
- **需求依據**：FR-002、FR-016、US1-2

#### BE-03 同時準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：重送準備重開棋局
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小明 O3 準備；小華並送兩份 O4 準備
- **觀測通道**：三份回應及 savedGame
- **預期輸出**：首份等候，只有小明 ready；後兩份 200 且同 receipt；同一局 42 空格、moveCount=0、firstMemberId 為小明，currentMemberId 同先手
- **必須不變**：雙席
- **預期 Red**：小華重送回傳不同 game.id
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 等候離房清準備並補位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：離開後留下準備狀態
- **前置條件**：Fixture「雙席等候房」，小明 O3 已準備
- **輸入**：小華 O5 離房，重送 O5；小美帶原房碼 O6 加入
- **觀測通道**：離房回應後立即 members；重播及加入回應
- **預期輸出**：首讀只有小明且 ready=false；重播 200、原 receipt、room=null；小美 201 補空席，小明仍未準備
- **必須不變**：小明 ID 與房碼
- **預期 Red**：首讀小明仍 ready=true
- **需求依據**：FR-007、FR-016、US1-7

#### BE-05 空房房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：最後玩家離開後舊碼可用
- **前置條件**：Fixture「小明房」
- **輸入**：小明 O5 離開；小美 O6 以該房碼加入；另在空資料庫以同格式未分配的 K7M4PX 送加入
- **觀測通道**：HTTP 回應與 members
- **預期輸出**：離開 200 後無有效席；兩種加入均 404 ROOM_NOT_FOUND
- **必須不變**：無，空房只保留歷史資料
- **預期 Red**：舊碼回 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-06 重送落子只換一次回合

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：同一手落兩顆棋
- **前置條件**：Fixture「空盤」
- **輸入**：小明以 O7、G、turnNumber=1、columnNumber=3 並送兩份
- **觀測通道**：回應、moves、savedGame
- **預期輸出**：兩份 200、receipt 相等；lastMove=(1,3,1,小明席色)；第 6 陣列列第 3 欄為該色；moveCount=1、turnNumber=2、currentMemberId 是小華；保存棋步恰一筆
- **必須不變**：game.id、firstMemberId 與 in_progress
- **預期 Red**：保存兩筆棋步或回合為 3
- **需求依據**：FR-004、FR-005、FR-015、FR-016、SC-003、US1-4

#### BE-07 非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止非當前玩家的落子寫入棋局
- **前置條件**：Fixture「空盤」
- **輸入**：使用新 O8、原 G（指定異值時依指定）送出小華第 1 手欄 3
- **觀測通道**：HTTP 回應及前後各一次 savedGame
- **預期輸出**：回 409 WRONG_TURN
- **必須不變**：棋步序列、手數、結果與勝方同輸入前
- **預期 Red**：拒絕回應後首讀增加了一筆棋步
- **需求依據**：FR-005、US1-5

#### BE-08 過期回合

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止過期回合的落子寫入棋局
- **前置條件**：Fixture「一手盤」
- **輸入**：使用新 O8、原 G（指定異值時依指定）送出小華第 1 手欄 3
- **觀測通道**：HTTP 回應及前後各一次 savedGame
- **預期輸出**：回 409 STALE_TURN
- **必須不變**：棋步序列、手數、結果與勝方同輸入前
- **預期 Red**：拒絕回應後首讀增加了一筆棋步
- **需求依據**：FR-005、US1-5

#### BE-09 錯棋局

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止錯棋局的落子寫入棋局
- **前置條件**：Fixture「空盤」
- **輸入**：使用新 O8、原 G（指定異值時依指定）送出小明以 O6 作不存在的 gameId、第 1 手欄 3
- **觀測通道**：HTTP 回應及前後各一次 savedGame
- **預期輸出**：回 409 STALE_TURN
- **必須不變**：棋步序列、手數、結果與勝方同輸入前
- **預期 Red**：拒絕回應後首讀增加了一筆棋步
- **需求依據**：FR-005、US1-5

#### BE-10 滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿欄的落子寫入棋局
- **前置條件**：Fixture「空盤」；雙方交替在欄 3 下滿六手
- **輸入**：使用新 O8、原 G（指定異值時依指定）送出小明第 7 手欄 3
- **觀測通道**：HTTP 回應及前後各一次 savedGame
- **預期輸出**：回 409 COLUMN_FULL
- **必須不變**：棋步序列、手數、結果與勝方同輸入前
- **預期 Red**：拒絕回應後首讀增加了一筆棋步
- **需求依據**：FR-005、US1-5

#### BE-11 越界欄

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止越界欄的落子寫入棋局
- **前置條件**：Fixture「空盤」
- **輸入**：使用新 O8、原 G（指定異值時依指定）送出小明第 1 手欄 0 與欄 8，各重建前提
- **觀測通道**：HTTP 回應及前後各一次 savedGame
- **預期輸出**：回 400 INVALID_COLUMN
- **必須不變**：棋步序列、手數、結果與勝方同輸入前
- **預期 Red**：拒絕回應後首讀增加了一筆棋步
- **需求依據**：FR-005、US1-5

#### BE-12 終局鎖盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局鎖盤的落子寫入棋局
- **前置條件**：Fixture「空盤」；欄 1、2、1、2、1、2、1
- **輸入**：使用新 O8、原 G（指定異值時依指定）送出小華第 8 手欄 3
- **觀測通道**：HTTP 回應及前後各一次 savedGame
- **預期輸出**：回 409 GAME_FINISHED
- **必須不變**：棋步序列、手數、結果與勝方同輸入前
- **預期 Red**：拒絕回應後首讀增加了一筆棋步
- **需求依據**：FR-005、US1-5

#### BE-13 多向連線確認勝方

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：符合連四卻未裁勝負
- **前置條件**：Fixture「空盤」
- **輸入**：各自新局交替落子：直 1,2,1,2,1,2,1；橫 1,1,2,2,3,3,4；斜 3,4,5,4,1,2,2,5,7,3,5,4,7,5；反斜 4,3,3,2,2,1,3,2,2,1,4,1,5
- **觀測通道**：每手回應、末手後 savedGame
- **預期輸出**：末手前均 in_progress；末手 connect_four，勝方分別為小明、小明、小華、小明，turnNumber 及 currentMemberId 為 null，保存勝方等於回應
- **必須不變**：已確認的前綴棋步
- **預期 Red**：有方向的末手仍 in_progress
- **需求依據**：FR-006、US1-6

#### BE-14 滿盤裁定連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：末格連四被判成和局
- **前置條件**：Fixture「空盤」
- **輸入**：兩組各用新局、小明先手，逐手使用本節「滿盤序列」
- **觀測通道**：各手回應與 savedGame
- **預期輸出**：前 41 手 in_progress；第 42 手序列甲 draw 且無勝方，序列乙 connect_four 且小華勝；兩組均 moveCount=42、下一手為 null
- **必須不變**：前 41 筆棋步
- **預期 Red**：序列乙回 draw
- **需求依據**：FR-006、US1-6

#### BE-15 同步交付最新棋步

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：同步交付落子前快照
- **前置條件**：Fixture「一手盤」
- **輸入**：小華於 t1 用原分頁憑證同步
- **觀測通道**：HTTP 同步回應
- **預期輸出**：200，原房、原席、moveCount=1、turnNumber=2、currentMemberId 是小華、欄 3 底格為小明席色
- **必須不變**：已確認棋盤及結果
- **預期 Red**：快照仍是 0 手
- **需求依據**：FR-004、FR-015、US1-4

#### BX-01 同一手不同操作只接受一次

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止兩個不同操作同時取得同一手
- **前置條件**：Fixture「空盤」
- **輸入**：小明同時用 O7 送 G、第 1 手欄 3，及 O8 送 G、第 1 手欄 4
- **觀測通道**：兩份 HTTP 回應後立即 moves 與 savedGame
- **預期輸出**：恰一份 200，另一份 409；保存棋步只有第 1 手，欄等於成功收據，成功快照 moveCount=1、下一手第 2 手屬小華
- **必須不變**：原棋局 ID、先手與 in_progress
- **預期 Red**：兩請求均成功，即使棋局只讀到一手
- **需求依據**：FR-005、FR-016、SC-003

#### BX-02 房外憑證不能發出受保護操作

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／POST /api/online/rooms/{roomId}/ready、POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/leave
- **意圖**：防止持有房碼的非成員繞過授權
- **前置條件**：Fixture「空盤」；小美以自己的憑證持有房碼與房 ID，另以「雙席等候房」驗準備
- **輸入**：小美送 O8 準備、O9 離房與 O12 對 G 落第 1 手欄 3，分別重建對應前提
- **觀測通道**：三份 HTTP 回應及各試次後立即 members、savedGame
- **預期輸出**：三者皆 403 ROOM_FORBIDDEN，無房內盤面
- **必須不變**：原席、準備與棋步
- **預期 Red**：房外操作取得 200 或原席、準備、棋步被改寫
- **需求依據**：FR-016

#### FE-01 雙頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B3／雙頁房間與棋盤
- **意圖**：雙頁無法確認同一終局
- **前置條件**：環境「瀏覽器」
- **輸入**：
  1. 小明在「線上雙人」建立房間，小華輸入房碼加入
  2. 雙方點「準備」
  3. 依序在欄 1、2、1、2、1、2、1 輪流落子，每手確認後才下下一手
- **觀測通道**：兩頁房碼、己方座位、棋盤、手數、回合文字；同一單調時計時
- **預期輸出**：
  1. 兩頁房碼相同、己方席位相異
  2. 兩頁空盤且小明先手，只有小明可選欄
  3. 每手對手自落子成功起 ≤2 秒看見同一新盤及新回合；第 7 手欄 1 為小明四連、欄 2 為小華三顆，雙頁顯示「小明獲勝」、停用各欄
- **必須不變**：房碼與各自座位
- **預期 Red**：雙頁顯示不同勝方
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 拒絕舊回應回退畫面

- **類型**：TDD Slice
- **介面／seam**：F2、B3／棋盤與 POST /api/online/rooms/{roomId}/sync
- **意圖**：晚到舊盤覆蓋新盤
- **前置條件**：Fixture「空盤雙頁」
- **輸入**：小華頁保留第 0 手同步回應；小明落欄 3 後讓小華先看到第 1 手，再釋放舊回應；另送異房快照
- **觀測通道**：小華棋盤、手數、回合
- **預期輸出**：仍顯示第 1 手及「輪到你了」，欄 3 底格為小明席色
- **必須不變**：已顯示第 1 手的盤、手數與回合
- **預期 Red**：出現空盤或等待對手
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人入口可換手

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：同機模式失去紅黃輪替
- **前置條件**：環境「瀏覽器」
- **輸入**：點「同機雙人」，依序點欄 1、2
- **觀測通道**：畫面棋盤與回合
- **預期輸出**：欄 1、2 底格兩色相異，回到第一席行棋
- **必須不變**：無，測試自模式選單開始
- **預期 Red**：第二手仍是同色
- **需求依據**：FR-017、US1-8

#### FE-04 人機入口能對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：電腦沒有回應玩家落子
- **前置條件**：環境「瀏覽器」
- **輸入**：點「人機對戰」，玩家可行棋時選欄 1
- **觀測通道**：玩家／電腦席位與棋盤
- **預期輸出**：顯示雙席、電腦行棋期間欄停用；完成後顯示電腦另一色棋子並交還玩家
- **必須不變**：玩家已確認棋步
- **預期 Red**：電腦未新增棋子
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤使用指定樣式

- **類型**：TDD Slice
- **介面／seam**：F1、F2／房間棋盤
- **意圖**：線上盤未套用指定配色字體
- **前置條件**：Fixture「空盤雙頁」
- **輸入**：小明落欄 1、小華落欄 2
- **觀測通道**：背景、兩顆棋與可見文字的計算樣式
- **預期輸出**：背景 #0B1630、紅棋 #F76472、黃棋 #FFD15C；字體串 system-ui, -apple-system, BlinkMacSystemFont, sans-serif
- **必須不變**：兩步的棋子座位顏色配對
- **預期 Red**：棋盤未套用深藍背景
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### DB-03 延後首評按到期當時狀態

- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、savedGame
- **意圖**：延後評估錯將既得勝負判作廢
- **前置條件**：Fixture「隔離評估盤」
- **輸入**：個別新局：小明 t0、小華 t27 最後同步，t58 首次 assessRooms；另用兩席 t0、t30 首次 assessRooms
- **觀測通道**：savedGame、members 首讀
- **預期輸出**：首組 timeout、小華勝；次組 void 且無勝方；重複評估保存相同結果
- **必須不變**：棋局 ID、既有棋步與未離房各席的 lastSeenAt
- **預期 Red**：首組顯示 void
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-04 到期的原憑證同步立即提交勝負
 
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`
- **意圖**：同步只回傳逾時結果而未提交
- **前置條件**：Fixture「小明先到期、對手在線」，採獨立 Store 模式
- **輸入**：t30 用 H明對原房呼叫 sync(R,H明,Clock[t30])
- **觀測通道**：命令回傳或拒絕；命令完成後以新連線立即 `savedGame(R)` 與 `members(R)`，其間無其他命令或排程。
- **預期輸出**：首讀 timeout、小華勝，原席仍在，且小明 lastSeenAt=t0
- **必須不變**：棋步、原棋局 ID 及未離席者的 lastSeenAt
- **預期 Red**：首讀 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 到期發起落子仍保存逾時
 
- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：到期原操作者遭拒後漏存裁定
- **前置條件**：Fixture「小明先到期、對手在線」，採獨立 Store 模式；兩手變體，小明當前行棋
- **輸入**：play(R,H明,O8,S8,G,3,3,t30)
- **觀測通道**：命令回傳或拒絕；命令完成後以新連線立即 `savedGame(R)` 與 `members(R)`，其間無其他命令或排程。
- **預期輸出**：拒絕；首讀 timeout、小華勝
- **必須不變**：棋步、原棋局 ID 及未離席者的 lastSeenAt
- **預期 Red**：拒絕後首讀 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DB-06 輪到在線對手下棋時須先保存逾時
 
- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：在線方的新落子越過已生效的裁定
- **前置條件**：Fixture「小明先到期、對手在線」，採獨立 Store 模式；小華當前行棋
- **輸入**：play(R,H華,O8,S8,G,2,4,t30)
- **觀測通道**：命令回傳或拒絕；命令完成後以新連線立即 `savedGame(R)` 與 `members(R)`，其間無其他命令或排程。
- **預期輸出**：拒絕；首讀 timeout、小華勝，仍只有第 1 手
- **必須不變**：棋步、原棋局 ID 及未離席者的 lastSeenAt
- **預期 Red**：首讀有 2 手或結果 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DB-07 重播到期者原落子時先提交逾時
 
- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：重播直接返回收據並跳過裁定
- **前置條件**：Fixture「小明先到期、對手在線」，採獨立 Store 模式
- **輸入**：以原摘要 S7 呼叫 play(R,H明,O7,S7,G,1,3,t30)
- **觀測通道**：命令回傳或拒絕；命令完成後以新連線立即 `savedGame(R)` 與 `members(R)`，其間無其他命令或排程。
- **預期輸出**：返回原成功收據所含棋步；首讀 timeout、小華勝，保持小明 t0
- **必須不變**：棋步、原棋局 ID 及未離席者的 lastSeenAt
- **預期 Red**：有舊收據，但首讀 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### DB-08 重播仍在線者原落子時先提交逾時
 
- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：未到期者重播略過對手的到期裁定
- **前置條件**：Fixture「小明先到期、對手在線」，採獨立 Store 模式；兩手變體記錄小華落子所用 O 為尾數 102 的 UUID、原摘要 S102
- **輸入**：以小華原摘要呼叫 play(R,H華,該 O,S102,G,2,4,t30)
- **觀測通道**：命令回傳或拒絕；命令完成後以新連線立即 `savedGame(R)` 與 `members(R)`，其間無其他命令或排程。
- **預期輸出**：返回第二手原收據；首讀 timeout、小華勝
- **必須不變**：棋步、原棋局 ID 及未離席者的 lastSeenAt
- **預期 Red**：舊收據正確，但首讀 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### DB-09 到期離房拒絕仍須提交逾時
 
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：離房遭拒卻沒有保存裁定
- **前置條件**：Fixture「小明先到期、對手在線」，採獨立 Store 模式
- **輸入**：leave(R,H明,O9,S9,Clock[t30])
- **觀測通道**：命令回傳或拒絕；命令完成後以新連線立即 `savedGame(R)` 與 `members(R)`，其間無其他命令或排程。
- **預期輸出**：拒絕；首讀 timeout、小華勝，兩成員仍有效
- **必須不變**：棋步、原棋局 ID 及未離席者的 lastSeenAt
- **預期 Red**：拒絕後首讀 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### DB-10 在線者離房保留先到的逾時勝負
 
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：離房覆寫當事人已取得的勝負
- **前置條件**：Fixture「小明先到期、對手在線」，採獨立 Store 模式
- **輸入**：leave(R,H華,O9,S9,Clock[t30])
- **觀測通道**：命令回傳或拒絕；命令完成後以新連線立即 `savedGame(R)` 與 `members(R)`，其間無其他命令或排程。
- **預期輸出**：成功；首讀 timeout、小華勝；小華離席
- **必須不變**：棋步、原棋局 ID 及未離席者的 lastSeenAt
- **預期 Red**：首讀 resignation、小明勝
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-11 暫離對手直接離房按認輸保存
 
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：離房被誤作返回並奪得勝方
- **前置條件**：Fixture「小明先到期、對手暫離」，採獨立 Store 模式
- **輸入**：leave(R,H華,O9,S9,Clock[t31])
- **觀測通道**：命令回傳或拒絕；命令完成後以新連線立即 `savedGame(R)` 與 `members(R)`，其間無其他命令或排程。
- **預期輸出**：成功；首讀 resignation、小明勝；小華離席
- **必須不變**：棋步、原棋局 ID 及未離席者的 lastSeenAt
- **預期 Red**：首讀 timeout、小華勝
- **需求依據**：FR-008、FR-010、US2-4

#### DB-12 暫離對手直接落子不恢復在線
 
- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：落子將暫離者誤認為重新在線
- **前置條件**：Fixture「小明先到期、對手暫離」，採獨立 Store 模式；仍輪小華
- **輸入**：play(R,H華,O8,S8,G,2,4,t31)
- **觀測通道**：命令回傳或拒絕；命令完成後以新連線立即 `savedGame(R)` 與 `members(R)`，其間無其他命令或排程。
- **預期輸出**：拒絕；首讀原棋步與 in_progress；小華 lastSeenAt=t10
- **必須不變**：棋步、原棋局 ID 及未離席者的 lastSeenAt
- **預期 Red**：首讀小華時間 t31 或裁成 timeout
- **需求依據**：FR-009、FR-010

#### DB-13 有效的同步返回立即提交勝負
 
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`
- **意圖**：尚未到期者同步返回卻未保存逾時勝負
- **前置條件**：Fixture「小明先到期、對手暫離」，採獨立 Store 模式
- **輸入**：t31 呼叫 sync(R,H華,Clock[t31])
- **觀測通道**：命令回傳或拒絕；命令完成後以新連線立即 `savedGame(R)` 與 `members(R)`，其間無其他命令或排程。
- **預期輸出**：首讀 timeout、小華勝、小華 lastSeenAt=t31
- **必須不變**：棋步與小明 t0
- **預期 Red**：回應顯示勝方但首讀 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### DB-14 雙到期首個同步提交作廢
 
- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`
- **意圖**：到期訪客同步只回作廢而未保存
- **前置條件**：Fixture「小明先到期、對手暫離」，採獨立 Store 模式
- **輸入**：t40 由小明呼叫 sync(R,H明,Clock[t40])
- **觀測通道**：命令回傳或拒絕；命令完成後以新連線立即 `savedGame(R)` 與 `members(R)`，其間無其他命令或排程。
- **預期輸出**：首讀 void、無勝方；小明 t0、小華 t10
- **必須不變**：棋步、原棋局 ID 及未離席者的 lastSeenAt
- **預期 Red**：首讀 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### BE-16 五秒暫離鎖住落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync
- **意圖**：門檻已到仍可落子
- **前置條件**：Fixture「一手盤」；小明最後同步 t0，小華在 t4 同步
- **輸入**：各用獨立房，在 t4.999999 與 t5 由小華 O8 下第 2 手欄 4；門檻組隨後小華同步
- **觀測通道**：落子回應、savedGame 首讀、同步回應
- **預期輸出**：門檻前 200；門檻時 409 GAME_PAUSED、同步 status=paused、原棋局 in_progress
- **必須不變**：門檻組仍僅第 1 手欄 3
- **預期 Red**：t5 仍增加第 2 手
- **需求依據**：FR-009、US2-2

#### BE-17 主動離房保存認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：合法主動離房漏存認輸
- **前置條件**：Fixture「一手盤」；雙席最後同步 t0
- **輸入**：小明 t1 O9 離房並在首讀後原樣重送
- **觀測通道**：目標回應，隨即在任何其他前景請求前用 members 與 savedGame 首讀
- **預期輸出**：首回與重播 200、receipt 相等、重播 room=null；首讀 resignation、小華勝、小明沒有有效席
- **必須不變**：既有棋步及小華最後在線時間
- **預期 Red**：首讀結果仍 in_progress
- **需求依據**：FR-008、FR-016、US2-1

#### BE-18 期限前以原身分復局

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：期限內返回被當成逾期
- **前置條件**：Fixture「小明先到期、對手在線」
- **輸入**：t29.999999 小明同步
- **觀測通道**：目標回應，隨即在任何其他前景請求前用 members 與 savedGame 首讀
- **預期輸出**：200，playing；小明 lastSeenAt=t29.999999；小華仍為行棋者；兩席身分與原房相同
- **必須不變**：棋盤及小華 t27
- **預期 Red**：仍 paused 或小明未續期
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-19 到期同步不可續期

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：到期的同步恢復出手資格
- **前置條件**：Fixture「小明先到期、對手在線」
- **輸入**：t30 小明同步
- **觀測通道**：目標回應，隨即在任何其他前景請求前用 members 與 savedGame 首讀
- **預期輸出**：200，canAct=false、finished、timeout、小華勝；保存結果相同
- **必須不變**：棋局 ID、既有棋步與未離房各席的 lastSeenAt
- **預期 Red**：小明 lastSeenAt 變為 t30 或快照 playing
- **需求依據**：FR-010、US2-4

#### BE-20 到期者落子仍須保存逾時

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：落子拒絕時漏存已生效裁定
- **前置條件**：Fixture「小明先到期、對手在線」的兩手變體，小華第 2 手欄 4 已確認
- **輸入**：小明 t30 以 O8 送 G、第 3 手欄 3
- **觀測通道**：目標回應，隨即在任何其他前景請求前用 members 與 savedGame 首讀
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝
- **必須不變**：棋局 ID、既有棋步與未離房各席的 lastSeenAt
- **預期 Red**：回 403 但首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-21 在線玩家的合法輪次仍受逾時拘束

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：對手到期仍寫入新棋步
- **前置條件**：Fixture「小明先到期、對手在線」
- **輸入**：當前玩家小華 t30 O8 送 G、第 2 手欄 4
- **觀測通道**：目標回應，隨即在任何其他前景請求前用 members 與 savedGame 首讀
- **預期輸出**：409 GAME_FINISHED，首讀 timeout、小華勝
- **必須不變**：棋局 ID、既有棋步與未離房各席的 lastSeenAt
- **預期 Red**：首讀出現第 2 手
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-22 到期重播本人落子保留原收據

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：到期重播錯將原成功操作拒絕
- **前置條件**：Fixture「小明先到期、對手在線」
- **輸入**：t30 小明原樣重送 O7、第 1 手欄 3
- **觀測通道**：目標回應，隨即在任何其他前景請求前用 members 與 savedGame 首讀
- **預期輸出**：200、相同 receipt；快照 finished、timeout、小華勝、canAct=false；首讀保存小華勝
- **必須不變**：棋局 ID、既有棋步與未離房各席的 lastSeenAt
- **預期 Red**：回 403 或 receipt 改為 timeout 收據
- **需求依據**：FR-010、FR-016、US2-4

#### BE-23 到期者離房仍須保存逾時

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：離房遭拒卻漏存逾時
- **前置條件**：Fixture「小明先到期、對手在線」
- **輸入**：小明 t30 O9 離房
- **觀測通道**：目標回應，隨即在任何其他前景請求前用 members 與 savedGame 首讀
- **預期輸出**：403 RECONNECT_EXPIRED；首讀兩席仍有效、timeout、小華勝
- **必須不變**：棋局 ID、既有棋步與未離房各席的 lastSeenAt
- **預期 Red**：回 403 但首讀仍 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### BE-24 在線對手離房保留已生效勝方

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：到期先於離房卻被覆蓋為認輸
- **前置條件**：Fixture「小明先到期、對手在線」
- **輸入**：小華 t30 O9 離房
- **觀測通道**：目標回應，隨即在任何其他前景請求前用 members 與 savedGame 首讀
- **預期輸出**：200；小華已離席；首讀 timeout、小華勝
- **必須不變**：既有棋步與小明 t0
- **預期 Red**：首讀 resignation、小明勝
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-25 尚可返回的暫離玩家直接離房

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：錯把離房當作返回並判離房者勝
- **前置條件**：Fixture「小明先到期、對手暫離」
- **輸入**：小華 t31 O9 直接離房
- **觀測通道**：目標回應，隨即在任何其他前景請求前用 members 與 savedGame 首讀
- **預期輸出**：200；首讀 resignation、小明勝，小華不再有有效席；離房前的有效席時間為 t10
- **必須不變**：既有棋步、小明 t0
- **預期 Red**：首讀 timeout、小華勝
- **需求依據**：FR-008、FR-010、US2-4

#### BE-26 暫離對手晚回仍在期限內

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：一席先到期時錯判雙方作廢
- **前置條件**：Fixture「小明先到期、對手暫離」
- **輸入**：t30 由已到期小明同步；觀測後 t31 小華同步
- **觀測通道**：目標回應，隨即在任何其他前景請求前用 members 與 savedGame 首讀
- **預期輸出**：t30 paused、in_progress、小明 canAct=false；t31 finished、timeout、小華勝；只有小華時間變 t31
- **必須不變**：既有棋步、小明 t0
- **預期 Red**：t30 已作廢或 t31 恢復 playing
- **需求依據**：FR-010、US2-4

#### BE-27 第二席到期才作廢

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：第二席到期前錯判作廢
- **前置條件**：Fixture「小明先到期、對手暫離」
- **輸入**：依序在 t39.999999、t40、t41 用小明同步，每次首次回應後唯讀
- **觀測通道**：目標回應，隨即在任何其他前景請求前用 members 與 savedGame 首讀
- **預期輸出**：首回 paused；次回與末回 finished、void、無勝方；保存快照指定的作廢結果
- **必須不變**：棋局 ID、既有棋步與未離房各席的 lastSeenAt
- **預期 Red**：首回 void 或 t40 仍未完成裁定
- **需求依據**：FR-010、FR-016、US2-4

#### BE-28 房碼無法在重啟後接管座位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/sync
- **意圖**：持房碼的訪客接管舊席
- **前置條件**：Fixture「一手盤」；同庫重啟服務於 t10
- **輸入**：小美用房碼 O6 加入並以自身憑證同步；其後原小明憑證同步
- **觀測通道**：回應、members
- **預期輸出**：小美加入遭拒且同步 403 ROOM_FORBIDDEN；原小明 200 且原 youMemberId、已存第 1 手、下一手第 2 手
- **必須不變**：原成員 ID、棋步
- **預期 Red**：小美取得小明席與盤
- **需求依據**：FR-011、FR-015、US2-3

#### FE-06 原頁續局並驗證期限

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／雙頁斷線與恢復
- **意圖**：原頁在時限內無法找回盤面
- **前置條件**：Fixture「空盤雙頁」；兩個獨立新房試次
- **輸入**：
  1. 小明落第 1 手欄 3，記錄兩頁
  2. 阻斷小明頁網路，固定小明 t0，讓小華維持同步，移至 t5
  3. 試次甲 t29 恢復網路並重整小明原頁；試次乙 t30 還未恢復，先觀察小華後才恢復小明
- **觀測通道**：原頁與小華頁座位、盤、手數、回合和結果
- **預期輸出**：
  1. 兩頁一手，輪小華
  2. 小華見「等待重連」、欄停用、一手盤保留
  3. 甲回原座且仍一手、輪小華；乙小華獲勝、雙頁鎖盤，遲返也顯示同裁定
- **必須不變**：房內棋子位置與原座位
- **預期 Red**：試次甲重整變空盤
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-07 離房後對手看到認輸勝負

- **類型**：TDD Slice
- **介面／seam**：F3／「離開房間」
- **意圖**：離房後對手仍能落子
- **前置條件**：Fixture「空盤雙頁」
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華畫面
- **預期輸出**：顯示「小華獲勝。小明已認輸」，欄皆停用
- **必須不變**：空盤
- **預期 Red**：仍可選欄
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-29 純文字依序保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：訊息恢復後順序或內容錯誤
- **前置條件**：Fixture「一手盤」
- **輸入**：小明 O10 送「你好」，小華 O11 送 `<b>將軍</b>`；停服後同庫重啟並在 t1 由兩席 GET
- **觀測通道**：POST 收據與重啟後兩份 GET；savedGame
- **預期輸出**：兩 POST 200；兩份 messages 皆依序為 (1,小明,你好)、(2,小華,<b>將軍</b>)，senderMemberId 對應原席
- **必須不變**：棋步、結果、先手及輪替
- **預期 Red**：重啟後訊息倒序
- **需求依據**：FR-012、FR-014、FR-015、SC-004、US3-1

#### BE-30 碼位上限含一百

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：誤用 UTF-16 長度拒絕合法碼位
- **前置條件**：Fixture「房內兩訊息」
- **輸入**：小明以 O12 送 99 個「😀」，再以 O13 送 100 個「😀」
- **觀測通道**：回應、GET、savedGame
- **預期輸出**：兩份均 200，追加序號 3、4；messageText 逐碼位等於原值
- **必須不變**：原訊息順序、棋步及輪替
- **預期 Red**：99 或 100 個被回 MESSAGE_TOO_LONG
- **需求依據**：FR-012、FR-013

#### BE-31 拒絕空白訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：非法內容保存成新訊息
- **前置條件**：Fixture「房內兩訊息」
- **輸入**：小明以 O12 送兩個空格
- **觀測通道**：原回應、小華 GET、savedGame
- **預期輸出**：回 400 MESSAGE_BLANK
- **必須不變**：原兩訊息次序、棋步、結果
- **預期 Red**：GET 出現第三筆
- **需求依據**：FR-013、US3-2

#### BE-32 拒絕超長訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：非法內容保存成新訊息
- **前置條件**：Fixture「房內兩訊息」
- **輸入**：小明以 O12 送101 個「好」
- **觀測通道**：原回應、小華 GET、savedGame
- **預期輸出**：回 400 MESSAGE_TOO_LONG
- **必須不變**：原兩訊息次序、棋步、結果
- **預期 Red**：GET 出現第三筆
- **需求依據**：FR-013、US3-2

#### BE-33 房外憑證無法讀寫

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：房碼可用來越過聊天室授權
- **前置條件**：Fixture「房內兩訊息」
- **輸入**：小美持房碼及自己的憑證，向房間 ID 送 GET 及 O12「偷看」
- **觀測通道**：小美兩份回應；小華 GET
- **預期輸出**：皆 403 ROOM_FORBIDDEN，回應不含任何原訊息
- **必須不變**：小華讀到原兩筆且次序相同
- **預期 Red**：小美 GET 取得「你好」
- **需求依據**：FR-013、SC-005、US3-2

#### BE-34 發訊重播只保留一項

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：並送重播造成重複訊息
- **前置條件**：Fixture「房內兩訊息」
- **輸入**：小明並送兩份 O12「第三則」；首次確認後小明用 O12 改送「改文」
- **觀測通道**：回應、GET、savedGame
- **預期輸出**：相同兩份 200、原 receipt 相同；異文回 409 OPERATION_CONFLICT；GET 只追加第 3 則「第三則」
- **必須不變**：先前兩則與棋步
- **預期 Red**：新增兩筆相同訊息
- **需求依據**：FR-012、FR-016

#### BE-35 到期成員發新訊息仍須保存裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：拒絕新訊息時漏存已生效的逾時裁定
- **前置條件**：Fixture「小明先到期、對手在線」，兩席於 t0 已發 Fixture「房內兩訊息」的兩筆
- **輸入**：小明 t30 O12 發「到期後」
- **觀測通道**：回應後立即 savedGame、members，再由有權小華 GET
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝；清單維持兩筆
- **必須不變**：落子、訊息順序與雙席 lastSeenAt
- **預期 Red**：403 後保存結果仍 in_progress
- **需求依據**：FR-010、FR-013、FR-016

#### BE-36 仍有資格的對手發訊不延長期限

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：成功發訊讓暫離者變在線
- **前置條件**：Fixture「小明先到期、對手暫離」；t0 已有原兩訊息
- **輸入**：小華 t31 O12 發「還在嗎」
- **觀測通道**：回應後立即 members、savedGame，再由小華 GET
- **預期輸出**：200；room.status=paused、in_progress；GET 追加第 3 則「還在嗎」
- **必須不變**：小明 t0、小華 t10、棋步、前兩訊息
- **預期 Red**：小華 lastSeenAt=t31 或 timeout 判小華勝
- **需求依據**：FR-010、FR-012

#### BE-37 仍在線的對手發訊保存已生效勝負

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：成功發送遮蔽應已保存的裁定
- **前置條件**：Fixture「小明先到期、對手在線」；t0 已有原兩訊息
- **輸入**：小華 t30 O12 發「還在嗎」
- **觀測通道**：回應後立即 savedGame、members，再由小華 GET
- **預期輸出**：200；當前快照 finished，保存 timeout、小華勝；GET 追加第 3 則
- **必須不變**：小明 t0、小華 t27、棋步、前兩訊息
- **預期 Red**：首讀仍 in_progress
- **需求依據**：FR-010、FR-012、FR-016

#### BE-38 到期重播只回本人原發訊收據

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：重播洩漏仍保存在房內的聊天
- **前置條件**：Fixture「小明先到期、對手在線」；t0 小明 O10「你好」、小華 O11 `<b>將軍</b>`
- **輸入**：t30 小明以 O10 原樣發「你好」
- **觀測通道**：回應後立即 savedGame、members，再由小華 GET
- **預期輸出**：200、receipt 等於小明原收據；room.messages=[]、canAct=false、finished；首讀 timeout、小華勝
- **必須不變**：雙席 lastSeenAt、盤、GET 原兩則
- **預期 Red**：快照包含小華訊息
- **需求依據**：FR-010、FR-013、FR-016

#### BE-39 到期讀取清單受限

- **類型**：TDD Slice
- **介面／seam**：B3、B4／POST /api/online/rooms/{roomId}/sync、GET /api/online/rooms/{roomId}/messages
- **意圖**：到期身分仍讀到聊天室
- **前置條件**：Fixture「小明先到期、對手暫離」；t0 已有原兩訊息
- **輸入**：t30 小明先 GET，再 POST sync；小華 GET
- **觀測通道**：三份回應、members
- **預期輸出**：小明 GET 403 ROOM_FORBIDDEN；sync 200 paused、canAct=false、messages=[]；小華 GET 原序兩訊息
- **必須不變**：小明 t0、小華 t10、原訊息
- **預期 Red**：小明 sync 讀到非空 messages
- **需求依據**：FR-010、FR-013

#### FE-08 雙頁聊天、重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4／聊天室及 GET /api/online/rooms/{roomId}/messages
- **意圖**：重整後聊天室與另一頁不一致
- **前置條件**：Fixture「空盤雙頁」；小美是房外第三頁
- **輸入**：
  1. 小明送「你好」，待小華見到後小華送 `<b>將軍</b>`
  2. 重整小明原頁
  3. 小美以自身憑證請求房內訊息清單與發「偷看」
- **觀測通道**：雙頁聊天文字節點、暱稱、棋盤；小美 HTTP 回應
- **預期輸出**：
  1. 雙頁同序顯示小明「你好」、小華原字串 `<b>將軍</b>` 且無新增 b 元素
  2. 小明原座位及聊天相同，雙頁仍同序
  3. 小美讀、寫皆被拒，看到 0 則，雙頁原兩則未受影響
- **必須不變**：原盤與輪替
- **預期 Red**：重整後丟失第二則
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-005、US3-1、US3-2、US3-3

#### FE-09 聊天驗證保留原清單

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：輸入錯誤後原訊息消失
- **前置條件**：Fixture「空盤雙頁」，小明先發「你好」並確認兩頁可見
- **輸入**：小華分別以原狀態嘗試送兩個空格、101 個「好」
- **觀測通道**：小華輸入區與雙頁清單
- **預期輸出**：分別顯示「請輸入訊息」、「訊息最多 100 字」，保留原草稿與既有一則
- **必須不變**：既有清單與棋盤
- **預期 Red**：錯誤後清單變空
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機對手同步 ≤ 2 秒 | Acceptance Journey 每一步落子皆限時 | FE-01 | 需求定義逐手門檻，直接以斷言驗證 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | BE-01、FE-01 |
| FR-002 | US1 | BE-02、BE-05 |
| FR-003 | US1 | BE-03、FE-01 |
| FR-004 | US1 | BE-06、BE-15、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-06、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-20、BE-21、DB-05、DB-06、BX-01 |
| FR-006 | US1 | BE-13、BE-14、FE-01 |
| FR-007 | US1 | BE-04、BE-05 |
| FR-008 | US2 | BE-17、BE-24、BE-25、FE-07、DB-10、DB-11 |
| FR-009 | US2 | BE-16、FE-06、DB-12 |
| FR-010 | US2、US3 | DB-03、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、FE-06、BE-35、BE-36、BE-37、BE-38、BE-39、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14 |
| FR-011 | US2 | BE-18、BE-28、FE-06 |
| FR-012 | US3 | BE-29、BE-30、BE-34、BE-36、BE-37、FE-08 |
| FR-013 | US3 | BE-30、BE-31、BE-32、BE-33、BE-35、BE-38、BE-39、FE-08、FE-09 |
| FR-014 | US3 | BE-29、FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-06、BE-15、DB-03、BE-18、BE-28、FE-06、BE-29、FE-08、DB-04 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-06、DB-03、BE-17、BE-20、BE-21、BE-22、BE-23、BE-24、BE-27、BE-34、BE-35、BE-37、BE-38、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-13、DB-14、BX-01、BX-02 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-06、BX-01 |
| SC-004 | US3 | BE-29 |
| SC-005 | US3 | BE-33、FE-08 |

時間邊界、重播、競爭、非法請求與首次保存由後端控制。瀏覽器驗畫面、使用者流程及同步門檻，無法穩定安排所有交易交錯。FR-017、FR-018 與 NFR-001／SC-001／SC-002 只由瀏覽器驗，因為後端看不到模式入口、樣式與畫面顯示時間。

## 公開邊界與首次保存核對

| 受干擾情境與案例 | 選用及排除依據 |
| --- | --- |
| 到期同步與仍具資格者返回、雙人到期（DB-04、DB-13、DB-14） | 保留 B3 同步整合，歸因用 Store.sync 加唯讀 savedGame/members。HTTP 與 Service.sync 可走正式業務，但無證據可隔離排程；domain checkIn/evaluate 無提交；assessRooms 無同步操作者且不續期。 |
| 原席到期或在線對手的新落子、兩種成功落子重播、暫離對手直接落子（DB-05、DB-06、DB-07、DB-08、DB-12） | Store.play 攜帶原身分摘要、操作鍵、棋局、手數及時刻；只在能以參考宣告和新接線核實等價交易時主張獨立歸因。HTTP 與 Service.play 留給實際授權與收據接線，OnlineRoom.play 無持久授權、addMove 僅資料寫入。進一步用 moves/savedGame 首讀防止補寫；sync 或 assessRooms 會改寫待查結果。 |
| 到期者離房、在線對手離房、暫離對手離房（DB-09、DB-10、DB-11） | 分別驗拒絕但提交、勝負先於離席、未返回而認輸。選具同一原身分和操作鍵的 Store.leave；HTTP 與 Service.leave 無排程隔離證據，domain resign/finish 不能證明授權與提交，members 僅能讀有效席。HTTP 保留狀態碼及重播驗證。 |
| 延後與同時評估（DB-03） | 直接 assessRooms 後唯讀。排程只是呼叫者；對手同步會改變在線時間；延後到 t58 讀到 timeout 可區分誤用當下狀態。 |
| 到期新發訊、未到期的在線及暫離對手發訊、原發訊重播 | 保留原 POST 的回應及首次唯讀；查詢清單用 GET。未有可比較的公開聊天 Store/服務方法或可控制的 HTTP 排程。sync、assessRooms、leave、play 可能先保存裁定，皆不能代替指定的發訊。即使先停其他頁面輪詢，排程仍可能讓漏存的 POST 通過。 |
| 等候准入、準備、落子與重播 | 搶席、重播須用原憑證與操作鍵；registerRoom/joinRoom/ready 與 play 是 Store 候選，createRoom/addMember/createGame/addMove 只能驗基本資料寫入。常態雙席在線、時間固定，排程不會產生相同的准入、準備、棋步或收據，故保留 HTTP＋首讀。 |

## 風險與未涵蓋

- research.md §3–4 的宣告可定位 Store、服務及定時評估，但 HTTP 運行接線、排程控制與各元件採用注入時鐘仍待實作驗證。HTTP 案例雖在回應後立即唯讀，可能由排程先提交相同結果。
- 既有電腦策略的完整要求未隨輸入提供。只驗證原入口、交替與電腦落子。
- 合約未固定一般成功收據的 outcomeCode 值或所有錯誤的逐字文案。案例以已定義 code、原收據關聯及可觀察行為斷言。

- Store 簽章與獨立資料庫連線可查，但角色驗證、正規化摘要相容與同交易提交仍須在實作中驗證。若 Store 無法提供相同業務效果，保留 HTTP 驗證並視為缺少獨立歸因。HTTP POST 聊天的回應前提交來源仍未證明。
- 已離席者的 lastSeenAt 不能由 members 首讀；直接離房案例以首讀認輸結果排除「返回後取得逾時勝方」，無法獨立驗證已離席者的歷史在線欄位。
- 研究未確認可在資料庫交易內穩定注入部分寫入故障，未證明回滾時點。HTTP 重送與重啟只驗公開可見的一致結果。
