# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[規格](spec.md)、[介面盤點](plan.md)、[技術堆疊](techstack.md)、[技術研究](research.md)、[REST 合約](contracts/openapi.yaml)、[資料模型](data/data-model.dbml)、[畫面規劃](ui/plan.md)。
- **不納入**：
  - 對戰技能：依使用者決定不提供。
  - 公開配對、會員與排行榜：首版以房碼邀請與訪客身分入房。
  - 線上再戰及單方重開：本輪結束後由模式選單重新建房。
  - 跨裝置接管及歷史對局清單：首版只恢復原頁面身分及讀回該房結果。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先建立房間、開局與行棋邊界 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用 US1 開局及已確認一手盤面 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用 US1 建房與行棋以及 US2 原頁重整恢復原席 |

- US2 使用無聊天的一手棋局；US3 補足原身分返回時的訊息順序。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1、O5；§4 入房及模式狀態 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2；§4 棋盤及終局；§5 舊盤 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3；§4 恢復與裁定 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4；§5 聊天限制 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端整合測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端整合測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom；plan.md 定時評估 | US1、US2、US3 | 後端整合測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端整合測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端整合測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端整合測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2 | 後端整合測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端整合測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端整合測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test，直接 Store 與真 HTTP 連隔離 MySQL 8.4；JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 雙頁、真 HTTP 與 MySQL；指定回應順序案例於瀏覽器重播公開 HTTP 快照 | `npm --prefix connect-four/frontend run test:e2e` |

D1～D3 直接使用已宣告的 Store 方法；D4 使用 B4 端點穿過真 MySQL，參考資料無 D4 專用的公開 Store 宣告。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端整合測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| `OnlineRoomStore.createRoom`、`addMember`、`members` | D1、D3 | US1、US2 | 席位或最後在線時間讀回錯誤 | HTTP 授權及畫面 |
| `OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame` | D2 | US1、US2 | 重複手數寫入或已確認棋步、結果讀回錯誤 | 回合畫面與拒絕提示 |
| `OnlineRoomStore.assessRooms` 與 `members`、`savedGame` | B3、D2、D3 | US2 | 無頁面呼叫時未裁定、過期時間被改寫 | 正式服務定時觸發是否接通 |
| 服務定時觸發與 `OnlineRoomStore.savedGame`、`members` | B3、D2、D3 | US2 | 定時觸發未接通導致逾時未提交 | 瀏覽器裁定提示 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1、D2 | US1 | 超賣席位、重送多建房或多開局 | 表單與座位提示 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D1、D2 | US1、US2 | 重力、輪流、結果及重送錯誤 | 對手頁面的同步速度 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | US1、US2、US3 | 失效、認輸、續局及到期轉移錯誤 | 瀏覽器是否保留原身分 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D1、D4 | US3 | 房外讀寫、字數、重送、重啟順序錯誤 | 頁面把純文字當成標記渲染 |

### 前端畫面測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| 模式選單、建房、入房與準備 | F1 | US1 | 路徑不通、畫面漏顯示房碼與拒絕理由 | 交易競爭下的席位數量 |
| 棋盤欄位與回合、終局、同房 HTTP 快照 | F2、B3 | US1 | 舊盤覆蓋、回合控制錯誤、兩頁不同步 | MySQL 回滾與完整裁定分支 |
| 離房、斷線與原頁重整 | F3 | US2 | 停用、恢復、裁定提示及原身分遺失 | 最後在線時間是否被寫回 |
| 聊天區與訊息顯示 | F4 | US3 | 訊息排序、暱稱及純文字顯示錯誤 | 同時重送的持久化原子性 |

## 測試資料與環境

### 環境

- **資料庫**：MySQL 8.4 InnoDB Testcontainers 用 Flyway 遷移。每個案例使用清空的隔離資料庫，各並行分支連同一案例資料庫。跨重啟案例只換服務與連線，保留該資料庫。瀏覽器整合服務用 8194、5194，每個案例重置測試資料與各分頁身分。
- **時間**：可控時鐘起點 T0 = 2026-03-01T10:00:00Z。一般功能案例保持 T0。時間案例只在指定點推進。由指定同步觸發的案例隔離背景輪詢與定時觸發；直接定時評估案例只執行指定輪次。正式定時接線案例啟用背景觸發。
- **先手**：固定小明為先手，只有明列測另一抽籤結果的案例選小華。席色以入房回應取得。Store 建置資料用 RED、YELLOW。
- **頁面**：小明、小華、小美使用獨立 Chromium 情境。重整沿用原頁面。量測用兩個保持前景的連線頁面、真實單調時間與未加延遲的本機連線。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 等候房 | 房碼 K7M4PX，席位小明 | 用 DB-01 的具體 `createRoom` 輸入重建 | US1 DB-01 之後 |
| Store 雙席房 | 小明 RED、小華 YELLOW，最後在線均 T0 | 由「Store 等候房」以 DB-02 的 `addMember` 輸入補第二席 | US1 DB-02 之後 |
| Store 空棋局 | 小明先手，棋步為空 | 「Store 雙席房」執行 DB-03 的 `createGame` 輸入 | US1 DB-03 之後 |
| 等候房 | 小明一席，房碼由系統生成 | 小明 `POST /api/online/rooms` `{"nickname":"小明","operationId":"O01"}` | US1 BE-01 之後 |
| 雙席房 | 小明、小華，尚未準備 | 「等候房」由小華 `POST /api/online/rooms/join` `{"code":"房碼","nickname":"小華","operationId":"O02"}` | US1 BE-03 之後 |
| 小明已準備 | 雙席房，小明已準備 | 「雙席房」由小明 `POST /api/online/rooms/{roomId}/ready` `{"operationId":"O03"}` | US1 BE-06 之後 |
| 對局空盤 | 小明先手，第 1 手 | 「小明已準備」由小華 `POST /api/online/rooms/{roomId}/ready` `{"operationId":"O04"}` | US1 BE-07 之後 |
| 一手棋局 | 小明在欄 1 底部，下一手小華 | 「對局空盤」由小明 `POST /api/online/rooms/{roomId}/moves` `{"operationId":"O11","gameId":"棋局 ID","turnNumber":1,"columnNumber":1}` | US1 BE-11 之後 |
| 直連四終局 | 七手，小明勝 | 在「對局空盤」依欄序 `1,2,1,2,1,2,1` 走棋 | US1 BE-18 之後 |
| 已開局雙頁 | 小明、小華在同房空盤 | 按 FE-01 步驟 1～3，建立新房並準備 | US1 FE-01 之後 |
| 雙頁一手 | 欄 1 一顆小明棋，輪小華 | 「已開局雙頁」小明點第 1 欄 | US1 FE-01 之後 |
| 一則訊息 | 同房原座位，列表第一筆為小明的「你好」 | 「一手棋局」小明 `POST /api/online/rooms/{roomId}/messages` `{"operationId":"O81","messageText":"你好"}` | US3 BE-44 之後 |
| 雙頁已有一則訊息 | 雙頁一手棋局，列表為小明「你好」 | 「雙頁一手」小明在聊天區輸入「你好」並傳送，直到兩頁都顯示 | US3 FE-10 之後 |

- HTTP 的房碼、房間 ID、棋局 ID、會員 ID 都取自首次成功回應的房間快照；比對呼叫方席位時用該成員的 `youMemberId`。案例所示的 `Oxx` 是測試輸入 UUID `00000000-0000-4000-8000-0000000000xx`。走棋前綴依序使用 O11～O52，逐手 `turnNumber` 從 1 增加，交替使用兩位玩家的獨立憑證。合約中的 rowNumber 從底部算 1，board 的索引從頂部算 0。
- Store 專用輸入 UUID 採同一格式，尾碼 91、92、93、94 分別代表房間 R、小明 M、小華 H、棋局 G；`kM`、`kH` 分別為 32 個值 1、2 的位元組。HTTP 身分使用各訪客獨立生成的測試憑證。
- 時間案例以同步前的最後在線為起算點。以 T0 為起點時，T0+4.999s 仍在線，T0+5s 暫離，T0+29.999s 仍可續，T0+30s 到期。T0+2s 最後在線的席位在 T0+32s 到期。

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

- 「等於／原值／同一」比對完整指定值，棋盤逐格、訊息及棋步依序、收據逐欄位。未要求順序的席位對照以會員 ID 為鍵。
- 「只／恰好」比對數量及列出的項目；「不含」檢查指定的快照、回應或畫面範圍。停用的欄按鈕指不能提交落子；顯示文字按對應區域比對。無勝方或無下手時直接比對 null。
- HTTP 錯誤同時比對狀態與指定的 code。沒有固定字串契約的標籤，依指定的可觀察行為判定。

### US1 與朋友從建房玩到終局

#### DB-01 建立席位後可讀回

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止房主席位未保存
- **前置條件**：環境段「資料庫」
- **輸入**：`createRoom(R,"K7M4PX",M,"小明",kM,T0)` 後讀 `members(R)`。
- **觀測通道**：members 回傳
- **預期輸出**：恰好一席，ID M、暱稱小明、RED、ready false、最後在線 T0。
- **必須不變**：無，輸入前尚無此狀態。
- **預期 Red**：members 回傳空清單。
- **需求依據**：FR-001、FR-015

#### DB-02 第二席寫入後可讀回

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.addMember、members
- **意圖**：防止第二席未保存
- **前置條件**：Fixture「Store 等候房」
- **輸入**：`addMember(R,H,"小華",YELLOW,kH,T0)`。
- **觀測通道**：addMember；members(R)
- **預期輸出**：回傳 true；新席為 H、小華、YELLOW、ready false、最後在線 T0。
- **必須不變**：M 的席位資料等於輸入前。
- **預期 Red**：members 只讀到 M。
- **需求依據**：FR-001、FR-015

#### DB-03 新連線讀回開局

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、savedGame
- **意圖**：防止棋局只存在建立端
- **前置條件**：Fixture「Store 雙席房」
- **輸入**：`createGame(R,G,M,T0)` 後換連線讀 `savedGame(R)`。
- **觀測通道**：savedGame(R) 與 members(R)
- **預期輸出**：回傳 G、先手 M、空棋步、in_progress、勝方為空。
- **必須不變**：房間 R 的兩席資料維持原值，由 members(R) 觀測。
- **預期 Red**：savedGame 回傳空。
- **需求依據**：FR-003、FR-015

#### DB-04 同一手數只寫入一次

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.addMove、moves
- **意圖**：防止同一手數被覆寫
- **前置條件**：Fixture「Store 空棋局」；先呼叫 `addMove(G,1,1)`。
- **輸入**：`addMove(G,1,2)`。
- **觀測通道**：moves(G)；addMove 回傳
- **預期輸出**：回傳 false。
- **必須不變**：棋步恰好一筆 `(G,1,1)`。
- **預期 Red**：棋步變成 `(G,1,2)`。
- **需求依據**：FR-005、FR-015

#### BE-01 建立房間

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止開房沒有分到有效座位
- **前置條件**：環境段「資料庫」
- **輸入**：小明送 `{"nickname":"小明","operationId":"O01"}`。
- **觀測通道**：開房回應
- **預期輸出**：201；房碼非空；waiting；恰好一席小明，`youMemberId` 等於小明席位 ID。
- **必須不變**：無，輸入前尚無此狀態。
- **預期 Red**：`members` 是空陣列。
- **需求依據**：FR-001、US1-1

#### BE-02 建房重送回同一收據

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms
- **意圖**：防止建房重送再開一房
- **前置條件**：Fixture「等候房」
- **輸入**：小明用原憑證重送 `{"nickname":"小明","operationId":"O01"}`。
- **觀測通道**：原回應與重送回應
- **預期輸出**：201；`receipt` 等於首次收據。
- **必須不變**：房間 ID、房碼及席位 ID 與首次相同。
- **預期 Red**：重送回另一房間 ID。
- **需求依據**：FR-016

#### BE-03 加入原房第二席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止使用有效房碼卻加入另一房
- **前置條件**：Fixture「等候房」
- **輸入**：小華送 `{"code":"房碼","nickname":"小華","operationId":"O02"}`。
- **觀測通道**：加入回應
- **預期輸出**：201；房間 ID 及房碼與建房回應相同；恰好小明、小華兩席，`youMemberId` 等於小華席位 ID，兩席顏色不同。
- **必須不變**：原小明席位 ID 與暱稱。
- **預期 Red**：回應房間 ID 不同。
- **需求依據**：FR-001、US1-1

#### BE-04 兩個訪客競爭同一空席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join
- **意圖**：防止一個空席被分配兩次
- **前置條件**：Fixture「等候房」
- **輸入**：同步釋放小華 `{"code":"房碼","nickname":"小華","operationId":"O02"}`、小美 `{"code":"房碼","nickname":"小美","operationId":"O05"}` 兩請求。
- **觀測通道**：兩個加入回應
- **預期輸出**：恰好一個 201，另一個 409 ROOM_FULL；成功快照恰好小明與取得 201 的訪客。
- **必須不變**：小明仍在原席。
- **預期 Red**：兩個請求皆 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-05 滿房拒絕第三人

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止滿房仍接受第三名訪客
- **前置條件**：Fixture「雙席房」
- **輸入**：小美送 `{"code":"房碼","nickname":"小美","operationId":"O05"}`。
- **觀測通道**：加入回應及 members(房間 ID)
- **預期輸出**：409 ROOM_FULL。
- **必須不變**：仍只有原雙席。
- **預期 Red**：第三名訪客收到 201。
- **需求依據**：FR-002、US1-2

#### BE-06 單方只標記準備

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止單方準備就誤開局
- **前置條件**：Fixture「雙席房」
- **輸入**：小明送 `{"operationId":"O03"}`。
- **觀測通道**：準備回應
- **預期輸出**：200；小明 ready true；房間仍 waiting、game 為 null。
- **必須不變**：小華 ready false。
- **預期 Red**：room.status 為 playing。
- **需求依據**：FR-003、US1-3

#### BE-07 第二人準備開出空盤

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止兩人準備後沒有開出共同空盤
- **前置條件**：Fixture「小明已準備」
- **輸入**：小華送 `{"operationId":"O04"}`。
- **觀測通道**：準備回應；savedGame(房間 ID)
- **預期輸出**：200；兩席 ready true，playing；6×7 全 null，moveCount 0、turnNumber 1；小明為 firstMemberId 及 currentMemberId；savedGame 的棋局 ID 與回應相同。
- **必須不變**：兩席 ID 及顏色原值。
- **預期 Red**：game 仍為 null。
- **需求依據**：FR-003、US1-3

#### BE-08 另一抽籤結果可選小華

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止開局先手永遠是房主
- **前置條件**：Fixture「小明已準備」；該案例抽籤選小華。
- **輸入**：小華送 `{"operationId":"O04"}`。
- **觀測通道**：準備回應
- **預期輸出**：200；firstMemberId 及 currentMemberId 等於小華 ID。
- **必須不變**：小明席位及 ready 原值。
- **預期 Red**：firstMemberId 仍等於小明 ID。
- **需求依據**：FR-003、US1-3

#### BE-09 重送準備不重開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止準備重送改成新棋局
- **前置條件**：Fixture「對局空盤」
- **輸入**：兩份小華原請求 `{"operationId":"O04"}` 同時重送。
- **觀測通道**：兩個回應；savedGame(房間 ID)
- **預期輸出**：兩個 200，收據等於初次且同一棋局 ID。
- **必須不變**：先手、空盤與席位原值。
- **預期 Red**：savedGame 的 ID 與初次不同。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-10 兩席同步讀同一局

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止兩個座位讀到不同開局
- **前置條件**：Fixture「對局空盤」
- **輸入**：兩席各以原憑證同步，空 body。
- **觀測通道**：兩個同步回應
- **預期輸出**：均 200；game 全欄位等於開局快照；兩個 youMemberId 各等於自己 ID。
- **必須不變**：原房與雙席識別。
- **預期 Red**：一個回應為另一個 game.id。
- **需求依據**：FR-003、FR-004、US1-3

#### BE-11 合法落子依重力換手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止確認的棋步沒有更新到正確落點與回合
- **前置條件**：Fixture「對局空盤」
- **輸入**：小明送 `{"operationId":"O11","gameId":"棋局 ID","turnNumber":1,"columnNumber":1}`。
- **觀測通道**：操作回應；另一方同步快照
- **預期輸出**：200；兩快照僅底列第 1 欄是小明席色；lastMove 為手 1、欄 1、列 1、小明席色；moveCount 1、turnNumber 2、currentMemberId 等於小華 ID。
- **必須不變**：房間與棋局 ID 原值；result 仍 in_progress。
- **預期 Red**：棋子出現在頂列，底列空。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-12 同一手同時重送只確認一次

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止同一手同時提交卻重複生效
- **前置條件**：Fixture「對局空盤」
- **輸入**：同步送兩次小明的 `{"operationId":"O11","gameId":"棋局 ID","turnNumber":1,"columnNumber":1}`。
- **觀測通道**：操作回應；原成員以空 body 同步取得的快照；moves(棋局 ID)
- **預期輸出**：兩個 200，兩份 receipt 等於彼此；moves 恰好一筆第 1 手欄 1；moveCount 1 且輪小華。
- **必須不變**：game.id 與 firstMemberId 原值。
- **預期 Red**：其中一次回 STALE_TURN，或兩顆棋出現。
- **需求依據**：FR-016、SC-003

#### BE-13 拒絕非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止非當前玩家能落子
- **前置條件**：Fixture「對局空盤」
- **輸入**：小華送 `{"operationId":"O71","gameId":"棋局 ID","turnNumber":1,"columnNumber":1}`。
- **觀測通道**：操作回應；原成員以空 body 同步取得的快照
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：同步快照的 `game.board`、`moveCount`、`currentMemberId`、`result`、`winnerMemberId` 等於輸入前。
- **預期 Red**：回應 200 且快照接受該棋步。
- **需求依據**：FR-005、US1-5

#### BE-14 拒絕過時手數

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止過時手數仍改盤
- **前置條件**：Fixture「一手棋局」
- **輸入**：小華送 `{"operationId":"O71","gameId":"棋局 ID","turnNumber":1,"columnNumber":2}`。
- **觀測通道**：操作回應；原成員以空 body 同步取得的快照
- **預期輸出**：409 STALE_TURN。
- **必須不變**：同步快照的 `game.board`、`moveCount`、`currentMemberId`、`result`、`winnerMemberId` 等於輸入前。
- **預期 Red**：回應 200 且快照接受該棋步。
- **需求依據**：FR-005、US1-5

#### BE-15 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止第七顆棋仍能落在同一欄
- **前置條件**：Fixture「對局空盤」；依欄序 `3,3,3,3,3,3` 走完六手。
- **輸入**：小明送 `{"operationId":"O71","gameId":"棋局 ID","turnNumber":7,"columnNumber":3}`。
- **觀測通道**：操作回應；原成員以空 body 同步取得的快照
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：同步快照的 `game.board`、`moveCount`、`currentMemberId`、`result`、`winnerMemberId` 等於輸入前。
- **預期 Red**：回應 200 且快照接受該棋步。
- **需求依據**：FR-005、US1-5

#### BE-16 拒絕越界欄

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止棋子可落在第八欄
- **前置條件**：Fixture「對局空盤」
- **輸入**：小明送 `{"operationId":"O71","gameId":"棋局 ID","turnNumber":1,"columnNumber":8}`。
- **觀測通道**：操作回應；原成員以空 body 同步取得的快照
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：同步快照的 `game.board`、`moveCount`、`currentMemberId`、`result`、`winnerMemberId` 等於輸入前。
- **預期 Red**：回應 200 且快照接受該棋步。
- **需求依據**：FR-005、US1-5

#### BE-17 橫向四連

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法終局被裁成錯誤結果
- **前置條件**：Fixture「對局空盤」；依欄序 `1,1,2,2,3,3` 走前 6 手。
- **輸入**：小明送 `{"operationId":"O17","gameId":"棋局 ID","turnNumber":7,"columnNumber":4}`。
- **觀測通道**：落子回應；雙席同步快照；savedGame(房間 ID)
- **預期輸出**：200；雙席快照 game.result 等於 connect_four，winnerMemberId 等於 小明 ID；moveCount 7，房間 finished；currentMemberId 及 turnNumber 為 null；savedGame 的結果及勝方一致。
- **必須不變**：前置的棋子格位與棋局 ID 保持原值。
- **預期 Red**：game.result 仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-18 直向四連

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法終局被裁成錯誤結果
- **前置條件**：Fixture「對局空盤」；依欄序 `1,2,1,2,1,2` 走前 6 手。
- **輸入**：小明送 `{"operationId":"O17","gameId":"棋局 ID","turnNumber":7,"columnNumber":1}`。
- **觀測通道**：落子回應；雙席同步快照；savedGame(房間 ID)
- **預期輸出**：200；雙席快照 game.result 等於 connect_four，winnerMemberId 等於 小明 ID；moveCount 7，房間 finished；currentMemberId 及 turnNumber 為 null；savedGame 的結果及勝方一致。
- **必須不變**：前置的棋子格位與棋局 ID 保持原值。
- **預期 Red**：game.result 仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-19 向右上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法終局被裁成錯誤結果
- **前置條件**：Fixture「對局空盤」；依欄序 `1,5,6,7,7,3,7,3,1,4,1,3,4,7,6,5,3` 走前 17 手。
- **輸入**：小華送 `{"operationId":"O28","gameId":"棋局 ID","turnNumber":18,"columnNumber":6}`。
- **觀測通道**：落子回應；雙席同步快照；savedGame(房間 ID)
- **預期輸出**：200；雙席快照 game.result 等於 connect_four，winnerMemberId 等於 小華 ID；moveCount 18，房間 finished；currentMemberId 及 turnNumber 為 null；savedGame 的結果及勝方一致。
- **必須不變**：前置的棋子格位與棋局 ID 保持原值。
- **預期 Red**：game.result 仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-20 向右下斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法終局被裁成錯誤結果
- **前置條件**：Fixture「對局空盤」；依欄序 `4,2,2,1,2,1,3,2,4,2,5,1,4,5,3,5` 走前 16 手。
- **輸入**：小明送 `{"operationId":"O27","gameId":"棋局 ID","turnNumber":17,"columnNumber":1}`。
- **觀測通道**：落子回應；雙席同步快照；savedGame(房間 ID)
- **預期輸出**：200；雙席快照 game.result 等於 connect_four，winnerMemberId 等於 小明 ID；moveCount 17，房間 finished；currentMemberId 及 turnNumber 為 null；savedGame 的結果及勝方一致。
- **必須不變**：前置的棋子格位與棋局 ID 保持原值。
- **預期 Red**：game.result 仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-21 滿盤沒有連四判和

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法終局被裁成錯誤結果
- **前置條件**：Fixture「對局空盤」；依欄序 `1,5,6,7,7,3,7,3,1,4,1,3,4,7,6,5,3,4,4,7,2,3,7,3,5,2,2,2,6,4,4,2,2,1,5,6,1,6,5,5,6` 走前 41 手。
- **輸入**：小華送 `{"operationId":"O52","gameId":"棋局 ID","turnNumber":42,"columnNumber":1}`。
- **觀測通道**：落子回應；雙席同步快照；savedGame(房間 ID)
- **預期輸出**：200；雙席快照 game.result 等於 draw，winnerMemberId 等於 null；moveCount 42，房間 finished；currentMemberId 及 turnNumber 為 null；savedGame 的結果及勝方一致。
- **必須不變**：前置的棋子格位與棋局 ID 保持原值。
- **預期 Red**：game.result 仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-22 滿盤連四優先判勝

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法終局被裁成錯誤結果
- **前置條件**：Fixture「對局空盤」；依欄序 `4,2,1,4,7,5,2,6,4,7,3,2,1,4,3,5,7,5,7,7,3,1,4,7,1,3,3,3,5,4,5,2,6,2,1,5,6,1,6,6,6` 走前 41 手。
- **輸入**：小華送 `{"operationId":"O52","gameId":"棋局 ID","turnNumber":42,"columnNumber":2}`。
- **觀測通道**：落子回應；雙席同步快照；savedGame(房間 ID)
- **預期輸出**：200；雙席快照 game.result 等於 connect_four，winnerMemberId 等於 小華 ID；moveCount 42，房間 finished；currentMemberId 及 turnNumber 為 null；savedGame 的結果及勝方一致。
- **必須不變**：前置的棋子格位與棋局 ID 保持原值。
- **預期 Red**：game.result 仍為 in_progress；滿盤有連四時誤判 draw。
- **需求依據**：FR-006、US1-6

#### BE-23 終局後拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局被新棋步覆寫
- **前置條件**：Fixture「直連四終局」
- **輸入**：小華送 `{"operationId":"O71","gameId":"棋局 ID","turnNumber":8,"columnNumber":2}`。
- **觀測通道**：操作回應；原成員以空 body 同步取得的快照
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：同步快照的 `game.board`、`moveCount`、`currentMemberId`、`result`、`winnerMemberId` 等於輸入前。
- **預期 Red**：回應 200 且快照接受該棋步。
- **需求依據**：FR-005、US1-5

#### BE-24 同一加入請求同時重送

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join
- **意圖**：防止同一次加入被當成第二次入房
- **前置條件**：Fixture「等候房」
- **輸入**：同時送兩次小華 `{"code":"房碼","nickname":"小華","operationId":"O02"}`。
- **觀測通道**：兩個回應；房主同步
- **預期輸出**：兩個 201；同一收據及會員 ID；房主快照恰好兩席。
- **必須不變**：小明的原席。
- **預期 Red**：重送收到 ROOM_FULL。
- **需求依據**：FR-016

#### BE-25 同操作識別改輸入回衝突

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms
- **意圖**：防止變更輸入重用操作識別仍可提交
- **前置條件**：Fixture「等候房」
- **輸入**：小明以同憑證送 `{"nickname":"小明改名","operationId":"O01"}`。
- **觀測通道**：操作回應；原成員以空 body 同步取得的快照
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：原小明席位與暱稱原值。
- **預期 Red**：回 201 且產生新的房間。
- **需求依據**：FR-016

#### BE-26 等待階段離開清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止空席補回後沿用舊準備
- **前置條件**：Fixture「小明已準備」
- **輸入**：小華送 `{"operationId":"O72"}`。
- **觀測通道**：離房回應；小明同步
- **預期輸出**：200；同步只剩小明，ready false，waiting、game null。
- **必須不變**：房碼及小明 ID 原值。
- **預期 Red**：小明 ready 仍 true。
- **需求依據**：FR-007、US1-7

#### BE-27 新人補位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/join
- **意圖**：防止等候離開後的席位不可補
- **前置條件**：Fixture「小明已準備」；小華先以 O72 離房。
- **輸入**：小美送 `{"code":"房碼","nickname":"小美","operationId":"O73"}`。
- **觀測通道**：加入回應
- **預期輸出**：201；恰好小明、小美；兩席 ready false。
- **必須不變**：房間 ID 與房碼原值。
- **預期 Red**：回 409 ROOM_FULL。
- **需求依據**：FR-007、US1-7

#### BE-28 最後一人離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止空房房碼仍可再次入房
- **前置條件**：Fixture「等候房」
- **輸入**：小明送 `{"operationId":"O72"}` 離房後，小華送 `{"code":"原房碼","nickname":"小華","operationId":"O02"}`。
- **觀測通道**：離開及加入回應
- **預期輸出**：離開 200；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，唯一有效席因操作移除。
- **預期 Red**：小華收到 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-01 雙頁建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B3／建房、準備與雙頁棋盤
- **意圖**：防止雙頁無法以同房完成一局
- **前置條件**：環境段「頁面」；按本機前景量測條件操作，服務此案例使用真實時間。
- **輸入**：
  1. 小明首頁選「線上雙人」，輸入暱稱小明並按「建立房間」。
  2. 小華選「線上雙人」，輸入小華與小明房碼，按「加入房間」。
  3. 小明、小華依序按「準備」。
  4. 小明在第 1 欄落第一手，記小明收到成功落子回應的時刻。
  5. 小華、小明交替點欄 `2,1,2,1,2,1`。每手記錄落子成功回應及對手看到新棋子的時間。前 6 手亦記錄對手看到新回合的時間。逐手等兩頁反映後再下下一手。
- **觀測通道**：雙頁房碼、座位、棋盤、手數、回合及結果；每一手成功的 HTTP 回應及對手畫面首次同時看到該手棋子和新回合狀態的單調時間。第 7 手的新狀態以終局結果與欄位停用判定。
- **預期輸出**：
  1. 小明見房碼、自己的席位及「等待朋友加入」。
  2. 兩頁顯示同一房碼、兩個暱稱及各自席位。
  3. 兩頁恰好一盤 6×7 空盤、0 手；小明「輪到你了」且欄可選，小華「等待對手落子」且欄停用。
  4. 小明確認成功後 2 秒內，小華頁欄 1 底部出現小明第一顆棋，手數 1 且顯示「輪到你了」；小明頁同盤且顯示「等待對手落子」。
  5. 每一手確認後 2 秒內，對手看到該手與新回合狀態。第 7 手後，兩頁都顯示 7 手、第 1 欄底部起四顆小明棋，第 2 欄底部起三顆小華棋、「小明獲勝」，全部欄按鈕停用。
- **必須不變**：步驟 2～5 保持房碼及已顯示的原座位。
- **預期 Red**：第七手後，小華頁仍顯示等待落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 較低 revision 不回退畫面

- **類型**：TDD Slice
- **介面／seam**：F2、B3／棋盤與同房同步回應
- **意圖**：防止舊同步覆蓋已確認的一手棋
- **前置條件**：Fixture「已開局雙頁」
- **輸入**：取同一場合法同步的空盤回應，延遲它；小明點第 1 欄。小華頁先收到已確認一手的較新 revision，確認已顯示一手，再送達舊回應。
- **觀測通道**：小華頁棋盤、手數、回合及欄按鈕
- **預期輸出**：欄 1 底部保留小明棋，1 手，「輪到你了」，第 1 欄仍可按。
- **必須不變**：房間及雙席顯示同一組。
- **預期 Red**：顯示 0 手、「等待對手落子」。
- **需求依據**：FR-004、US1-4

#### FE-03 滿房畫面顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止滿房沒有可理解的回饋
- **前置條件**：Fixture「雙席房」；小美在獨立頁面。
- **輸入**：選「線上雙人」，輸入小美與該房房碼，按「加入房間」。
- **觀測通道**：小美頁入房表單；原房兩席
- **預期輸出**：顯示「房間已滿」且留在入房表單。
- **必須不變**：原房仍為兩席。
- **預期 Red**：小美進入房間。
- **需求依據**：FR-002、US1-2

#### FE-04 無效房碼畫面顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止無效房碼沒有提示
- **前置條件**：環境段「資料庫」、環境段「頁面」。
- **輸入**：小美選「線上雙人」，輸入「小美」、房碼 `INVALID01`，按「加入房間」。
- **觀測通道**：小美頁入房表單
- **預期輸出**：顯示「找不到房間，或房碼已失效」。
- **必須不變**：無，輸入前尚無此狀態。
- **預期 Red**：表單未顯示拒絕原因。
- **需求依據**：FR-002、US1-2

#### FE-05 同機雙人維持輪流

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人模式
- **意圖**：防止同機雙人的輪替中斷
- **前置條件**：環境段「頁面」
- **輸入**：選「同機雙人」，依序點第 1、2 欄。
- **觀測通道**：同機棋盤與席色
- **預期輸出**：第 1、2 欄底部各一顆，兩顆分屬不同席色，輪到第一手玩家。
- **必須不變**：無，初次進入此棋局。
- **預期 Red**：兩顆為同一席色。
- **需求依據**：FR-017、US1-8

#### FE-06 人機模式可完成一輪

- **類型**：TDD Slice
- **介面／seam**：F1／人機對戰模式
- **意圖**：防止人機開局後電腦沒有完成合法應手
- **前置條件**：環境段「頁面」
- **輸入**：選「人機對戰」，在玩家取得回合時點第 1 欄，等待電腦一手。
- **觀測通道**：人機棋盤與玩家、電腦席位
- **預期輸出**：玩家的落子已確認；接下來恰新增一顆電腦棋，依重力置於其落欄最低空格，輪回玩家。
- **必須不變**：玩家落點在電腦走棋前後一致。
- **預期 Red**：玩家落子後未見電腦應手。
- **需求依據**：FR-017、US1-8

#### FE-07 線上棋盤採用指定視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤與座位
- **意圖**：防止指定的桌遊外觀套用失敗
- **前置條件**：Fixture「已開局雙頁」
- **輸入**：小明點欄 1、小華點欄 2。
- **觀測通道**：線上頁面計算後樣式、席位文字與欄按鈕
- **預期輸出**：背景 #0B1630、兩棋色為 #F76472、#FFD15C；字型配置 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；兩席有文字名稱，各合法欄可聚焦。
- **必須不變**：原席位及房碼。
- **預期 Red**：棋子沒有紅黃區分。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### DB-05 定時評估在沒有同步請求時確認逾時

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、members、savedGame
- **意圖**：防止逾時必須等到有人同步才裁定
- **前置條件**：Fixture「一手棋局」；T0+29s 小華同步。
- **輸入**：T0+30s 只呼叫一次 `assessRooms(Clock=T0+30s)`。
- **觀測通道**：直接 members(房間 ID)、savedGame(房間 ID)，期間不呼叫 sync。
- **預期輸出**：savedGame.result 等於 timeout，winner 等於小華 ID。
- **必須不變**：members 中小明及小華最後在線仍為 T0、T0+29s；棋步仍為第 1 手欄 1。
- **預期 Red**：savedGame.result 仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 已裁定棋局再次定時評估保持原判

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、members、savedGame
- **意圖**：防止後續評估改寫第一次裁定
- **前置條件**：Fixture「一手棋局」；T0+29s 小華同步；T0+30s 先呼叫 assessRooms 得到 timeout、小華勝。
- **輸入**：T0+60s 再呼叫 `assessRooms(Clock=T0+60s)`。
- **觀測通道**：呼叫前後各讀一次 savedGame(房間 ID) 與 members(房間 ID)，期間不呼叫 sync。
- **預期輸出**：原 timeout 與小華勝仍是唯一已確認裁定。
- **必須不變**：savedGame 全值及 members 的最後在線時間原值。
- **預期 Red**：result 改為 void。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-07 定時評估失敗後可重判同一份狀態

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、members、savedGame
- **意圖**：防止未成功提交的評估破壞後續裁定
- **前置條件**：Fixture「一手棋局」；T0+29s 小華同步。第一次評估的資料庫交易確定在提交前失敗；讀回及重試的連線保持可用。
- **輸入**：T0+30s 呼叫 assessRooms，記錄失敗；以獨立連線讀取，再於同一時刻正常重呼叫 assessRooms。
- **觀測通道**：兩次評估結果；各次後讀 members(房間 ID)、savedGame(房間 ID)，不呼叫 sync。
- **預期輸出**：第一次回報資料存取失敗且 savedGame 仍 in_progress；重試後保存 timeout、小華勝。
- **必須不變**：兩次讀回皆保留第 1 手欄 1、兩席最後在線 T0 與 T0+29s。
- **預期 Red**：第一次讀回已有裁定，或重試仍無法得到原時序應有的裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-29 主動離場判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止離開後對手仍在進行中的棋局
- **前置條件**：Fixture「一手棋局」
- **輸入**：小明送 `{"operationId":"O72"}`。
- **觀測通道**：小明離開回應；小華同步；savedGame(房間 ID)
- **預期輸出**：離開 200；小華看到 finished、resignation、小華 ID 為勝方，currentMemberId 與 turnNumber 為 null；savedGame 同裁定。
- **必須不變**：一手棋盤與 moveCount 1 原值。
- **預期 Red**：小華同步仍為 playing。
- **需求依據**：FR-008、US2-1

#### BE-30 離場重送只回原收據

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止重送離房再次執行裁定
- **前置條件**：Fixture「一手棋局」；小明以 O72 首次離開。
- **輸入**：小明同時重送兩次 `{"operationId":"O72"}`。
- **觀測通道**：三次離房回應；小華同步
- **預期輸出**：每次重送均 200、原 receipt、room null。
- **必須不變**：小華同步仍為原 resignation、勝方小華、棋盤及 1 手原值。
- **預期 Red**：重送 403 ROOM_FORBIDDEN。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-31 未滿五秒仍可行棋

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止提早暫停棋局
- **前置條件**：Fixture「一手棋局」
- **輸入**：T0+4.999s 小華以原憑證同步，空 body。
- **觀測通道**：小華同步回應
- **預期輸出**：200；status playing，小明 presence online。
- **必須不變**：棋盤、下一手小華、手數及結果原值。
- **預期 Red**：status paused。
- **需求依據**：FR-009、US2-2

#### BE-32 五秒整判暫停

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止五秒門檻未暫停
- **前置條件**：Fixture「一手棋局」
- **輸入**：T0+5s 小華以原憑證同步，空 body。
- **觀測通道**：同步回應；members(房間 ID)
- **預期輸出**：200；status paused、小明 presence away。
- **必須不變**：棋盤、moveCount、result 原值；小明最後在線 T0。
- **預期 Red**：小明仍 online、status playing。
- **需求依據**：FR-009、US2-2

#### BE-33 已暫停拒絕輪到的玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止暫停時仍讓在線玩家行棋
- **前置條件**：Fixture「一手棋局」；T0+5s 小華同步確認暫停。
- **輸入**：小華送 `{"operationId":"O71","gameId":"棋局 ID","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：操作回應；原成員以空 body 同步取得的快照
- **預期輸出**：409 GAME_PAUSED。
- **必須不變**：同步盤面、moveCount、result 等於輸入前。
- **預期 Red**：回 200 且棋盤變兩手。
- **需求依據**：FR-009、US2-2

#### BE-34 期限內原身分回到原局

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止原身分於期限內返回卻無法行棋
- **前置條件**：Fixture「一手棋局」；T0+29s 小華同步，確認 paused。
- **輸入**：T0+29.999s 小明以原憑證同步，空 body。
- **觀測通道**：雙席快照；members(房間 ID)
- **預期輸出**：200；status playing、小明原 youMemberId、兩席 online；小明最後在線 T0+29.999s，turnNumber 2，currentMemberId 小華。
- **必須不變**：原房、座位、棋局 ID、一手盤面與結果原值。
- **預期 Red**：小明仍 away，房間 paused。
- **需求依據**：FR-010、FR-011、US2-3

#### BE-35 重啟後期限內讀回最後確認棋步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止新服務丟失原位或已確認的一手
- **前置條件**：Fixture「一手棋局」；T0+5s 小華同步，記錄原盤與暫停狀態；重啟 HTTP 服務使用同一資料庫。
- **輸入**：T0+6s 小明以原憑證同步，空 body，再由小華同步。
- **觀測通道**：兩個同步回應；savedGame(房間 ID)
- **預期輸出**：均 200；復原 playing、輪小華、第 2 手；原遊戲 ID；savedGame 仍恰好第 1 手欄 1。
- **必須不變**：原房、原雙席、先手、一手棋盤、moveCount、result 原值。
- **預期 Red**：新服務回 403 ROOM_FORBIDDEN。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-36 房碼不能取代原席位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止持有房碼的訪客接管離線席位
- **前置條件**：Fixture「一手棋局」；T0+5s 小華同步確認暫停。
- **輸入**：小美以自己的憑證提交 `{"code":"房碼","nickname":"小美","operationId":"O74"}`，並以相同憑證向該房同步，空 body。
- **觀測通道**：加入與同步回應；members(房間 ID)
- **預期輸出**：加入遭拒；同步 403 ROOM_FORBIDDEN 且回應不含 RoomSnapshot。
- **必須不變**：原兩席與小明最後在線 T0。
- **預期 Red**：小美取得小明原會員 ID 的房間快照。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-37 三十秒整到期判在線對手勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止剛好到期的呼叫者仍可續期
- **前置條件**：Fixture「一手棋局」；T0+29s 小華同步。
- **輸入**：T0+30s 小明用原憑證同步，空 body。
- **觀測通道**：小明同步；savedGame(房間 ID)、members(房間 ID)
- **預期輸出**：200 可讀裁定；finished、timeout、勝方小華、canAct false、小明 presence expired；新回應的 currentMemberId 與 turnNumber 為 null。
- **必須不變**：小明最後在線仍 T0；原棋盤及 moveCount 1。
- **預期 Red**：小明重新 online 且 status playing。
- **需求依據**：FR-010、US2-4

#### BE-38 對手離線未到期時維持等待

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止一席到期就把仍可恢復的對手判勝
- **前置條件**：Fixture「一手棋局」；T0+2s 小華同步。
- **輸入**：T0+30s 小明用原憑證同步，空 body。
- **觀測通道**：小明同步；savedGame(房間 ID)、members(房間 ID)
- **預期輸出**：200；paused，canAct false；小明 expired、小華 away；savedGame result 仍 in_progress、無勝方。
- **必須不變**：兩席最後在線分別 T0、T0+2s；棋盤與手數原值。
- **預期 Red**：status finished、結果 timeout。
- **需求依據**：FR-010、US2-4

#### BE-39 未到期對手回來時勝出

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止等待中的有效席位回來仍未裁定
- **前置條件**：Fixture「一手棋局」；T0+2s 小華同步，T0+30s 小明同步得到 paused。
- **輸入**：T0+31s 小華用原憑證同步，空 body。
- **觀測通道**：小華同步；savedGame(房間 ID)、members(房間 ID)
- **預期輸出**：200；finished、timeout、勝方小華。
- **必須不變**：小明最後在線 T0、原一手棋盤及手數。
- **預期 Red**：status 還是 paused。
- **需求依據**：FR-010、US2-4

#### BE-40 雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止兩席均到期時仍判一方獲勝
- **前置條件**：Fixture「一手棋局」；T0+2s 小華同步，T0+30s 小明同步得到 paused。
- **輸入**：T0+32s 小華用原憑證同步，空 body。
- **觀測通道**：小華同步；savedGame(房間 ID)、members(房間 ID)
- **預期輸出**：200 可讀結果；finished、void、winnerMemberId null、currentMemberId null、turnNumber null、canAct false。
- **必須不變**：兩席最後在線分別 T0、T0+2s；原棋盤與 1 手。
- **預期 Red**：result timeout 且小華為勝方。
- **需求依據**：FR-010、US2-4

#### BE-41 終局後逾期返回不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止到期後返回改寫已確認裁定
- **前置條件**：Fixture「一手棋局」；T0+29s 小華同步，T0+30s 小明同步取得小華 timeout 勝。
- **輸入**：T0+60s 小明用原憑證同步，空 body。
- **觀測通道**：小明同步；savedGame(房間 ID)、members(房間 ID)
- **預期輸出**：200 可讀原 finished、timeout；canAct false。
- **必須不變**：原勝方小華、盤面、手數及兩席最後在線 T0、T0+29s。
- **預期 Red**：已確認的 timeout 被改成 void。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-42 終局時並行認輸只裁定一次

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止兩席同時離開讓第二次裁定覆蓋首筆
- **前置條件**：Fixture「一手棋局」
- **輸入**：同步送小明 `{"operationId":"O72"}` 與小華 `{"operationId":"O73"}` 離開。
- **觀測通道**：兩次離房回應；savedGame(房間 ID)
- **預期輸出**：兩個 200；保存一局 resignation，勝方為首次產生認輸裁定的收據所指的 winnerMemberId；後確認的收據不含相反裁定。
- **必須不變**：savedGame 的一手棋步、先手、game ID。
- **預期 Red**：兩收據回相反勝方且最後保存為後一個裁定。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-43 背景排程獨立確認逾時

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／定時觸發、OnlineRoomStore.savedGame
- **意圖**：防止服務執行時沒有觸發定時評估
- **前置條件**：Fixture「一手棋局」；正式定時觸發已在測試服務啟用，T0+29s 小華同步一次。
- **輸入**：將服務時鐘推至 T0+30s，等定時觸發，觀測最多 3 秒。期間不呼叫任何房間 HTTP 端點，也不手動評估。
- **觀測通道**：獨立連線讀取 savedGame(房間 ID)、members(房間 ID)。
- **預期輸出**：3 秒觀測期間讀到 timeout、勝方小華。
- **必須不變**：原一手棋步及兩席最後在線值 T0、T0+29s。
- **預期 Red**：超出觀測期間，savedGame 仍為 in_progress。
- **需求依據**：FR-010、US2-4

#### FE-08 雙頁斷線後重整續局並驗證逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／雙頁斷線、重整及裁定
- **意圖**：防止原頁不能拿著原席位續局
- **前置條件**：Fixture「雙頁一手」；用環境段「時間」控制。每個指定的時刻等下一個可用同步完成後才推進。
- **輸入**：
  1. 讓小明頁斷線，T0+5s 讓小華頁同步。
  2. T0+6s 恢復小明頁連線並重整原頁，讓兩頁同步。
  3. 記兩席最後一次成功同步為 T0+6s；再隔離小明頁，在 T0+35s 讓小華同步。
  4. T0+36s 讓小華頁同步，之後小明頁回線以原身分重整。
- **觀測通道**：兩頁房碼、席位、落點、手數、回合、結果及欄位狀態；成功同步回應用來確定時鐘前置。
- **預期輸出**：
  1. 小華看到「等待重連」，欄位停用。
  2. 兩頁回原房與原席，欄 1 底部一顆小明棋且手數 1；小華「輪到你了」且可落子。
  3. 小華顯示「等待重連」，尚未顯示裁定。
  4. 小華顯示自身勝、原因為對手重連逾時、欄位停用；小明讀到同一裁定且不能落子。
- **必須不變**：兩頁有快照時，一手盤面及手數維持，兩人原座位不交換。
- **預期 Red**：步驟 2 後，小明被送回建房表單。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3、US2-4

#### FE-09 主動離開顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止主動離開後對手頁未呈現勝方
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小明按「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁結果、欄按鈕、棋盤
- **預期輸出**：顯示「小華獲勝。小明已認輸」且欄按鈕停用。
- **必須不變**：保留第 1 欄底部小明棋及 1 手。
- **預期 Red**：小華仍能落第 2 手。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-44 合法訊息帶原暱稱並保留棋局

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止送出後原房讀不到發訊者與內容
- **前置條件**：Fixture「一手棋局」
- **輸入**：小明送 `{"operationId":"O81","messageText":"你好"}`，小華讀取訊息，空 body。
- **觀測通道**：送出回應與小華列表；兩席同步
- **預期輸出**：200；列表恰好一筆 sequenceNumber 1、小明 ID、nickname 小明、messageText「你好」，等於收據訊息。
- **必須不變**：同步快照的 `game.board`、`moveCount`、`currentMemberId`、`result`、`winnerMemberId` 等於輸入前。
- **預期 Red**：列表為空。
- **需求依據**：FR-012、US3-1

#### BE-45 房外訪客讀不到訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房外讀取揭露私房訊息
- **前置條件**：Fixture「一則訊息」
- **輸入**：小美讀訊息，空 body。
- **觀測通道**：嘗試的 HTTP 回應；小明讀列表
- **預期輸出**：403 ROOM_FORBIDDEN；回應不含該房的訊息列表與「你好」。
- **必須不變**：小明讀到的原列表恰好保留第 1 則「你好」。
- **預期 Red**：回應 200。
- **需求依據**：FR-013、US3-2、FR-016、SC-005

#### BE-46 房外訪客不能寫訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止房外訪客能向房內發訊
- **前置條件**：Fixture「一則訊息」
- **輸入**：小美送 `{"operationId":"O83","messageText":"房外送出"}`。
- **觀測通道**：嘗試的 HTTP 回應；小明讀列表
- **預期輸出**：403 ROOM_FORBIDDEN；回應不含該房的訊息列表與「你好」。
- **必須不變**：小明讀到的原列表恰好保留第 1 則「你好」。
- **預期 Red**：回應 200。
- **需求依據**：FR-013、US3-2、FR-016

#### BE-47 拒絕純空白訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止全空白變成一筆訊息
- **前置條件**：Fixture「一則訊息」
- **輸入**：小華送 `{"operationId":"O83","messageText":"  "}`。
- **觀測通道**：嘗試的 HTTP 回應；小明讀列表
- **預期輸出**：400 MESSAGE_BLANK；message 為可理解的繁體中文提示。
- **必須不變**：小明讀到的原列表恰好保留第 1 則「你好」。
- **預期 Red**：回應 200。
- **需求依據**：FR-013、US3-2

#### BE-48 拒絕 101 個碼位

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止超長訊息被接受
- **前置條件**：Fixture「一則訊息」
- **輸入**：小華送 `{"operationId":"O83","messageText":"好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好"}`。
- **觀測通道**：嘗試的 HTTP 回應；小明讀列表
- **預期輸出**：400 MESSAGE_TOO_LONG；message 為可理解的繁體中文提示。
- **必須不變**：小明讀到的原列表恰好保留第 1 則「你好」。
- **預期 Red**：回應 200。
- **需求依據**：FR-013、US3-2

#### BE-49 接受恰好 100 個 Unicode 碼位

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止把補充平面字元算成兩字而錯拒
- **前置條件**：Fixture「一則訊息」
- **輸入**：小華送 `{"operationId":"O83","messageText":"😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀"}`。
- **觀測通道**：送出回應、小明讀列表
- **預期輸出**：200；第 2 則文字為 100 個 😀，sequenceNumber 2、發訊者小華。
- **必須不變**：第 1 則「你好」的收據欄位原值。
- **預期 Red**：回 400 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013

#### BE-50 訊息同時重送只占一個序號

- **類型**：TDD Slice
- **介面／seam**：B4、D1、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止重送訊息在列表新增第二筆副本
- **前置條件**：Fixture「一則訊息」
- **輸入**：同時送出兩次小華 `{"operationId":"O83","messageText":"輪到我"}`。
- **觀測通道**：兩個送出回應；小明讀列表
- **預期輸出**：兩個 200；收據相同，訊息 sequenceNumber 2；恰好一筆「輪到我」。
- **必須不變**：第 1 則「你好」與排序位置原值。
- **預期 Red**：列表出現兩筆「輪到我」。
- **需求依據**：FR-012、FR-016

#### BE-51 重啟後讀回終局及訊息順序

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟漏掉已確認的終局房資料
- **前置條件**：Fixture「直連四終局」；T0 小明送 `{"operationId":"O81","messageText":"你好"}`、小華送 `{"operationId":"O83","messageText":"好局"}`，保留快照與列表後重啟服務，連回同一資料庫。
- **輸入**：T0+4s 雙方以原憑證同步並各讀列表，空 body。
- **觀測通道**：新舊快照、兩個列表
- **預期輸出**：同步及讀取均 200；結果 connect_four、勝方小明；列表恰好依序 [小明「你好」序號 1、小華「好局」序號 2]，兩頁讀取一致。
- **必須不變**：房、席、遊戲 ID、七手棋盤、手數及原裁定保持。
- **預期 Red**：列表空白或順序反轉。
- **需求依據**：FR-011、FR-012、FR-015、SC-004

#### FE-10 雙頁聊天與原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F3、F4、B4／聊天室、原頁恢復及第三訪客讀取
- **意圖**：防止原頁重整後房內訊息順序或身分丟失
- **前置條件**：Fixture「雙頁一手」；環境段「頁面」另開小美頁。
- **輸入**：
  1. 小明在聊天室輸入「你好」後傳送。
  2. 小華在聊天室輸入「輪到我」後傳送。
  3. 原小華頁重整，同時由小美頁使用自己的憑證讀取 GET /api/online/rooms/{roomId}/messages，空 body。
- **觀測通道**：兩頁聊天列表、暱稱、房碼、席位、棋盤、手數與回合；第三頁的 HTTP 回應及畫面。
- **預期輸出**：
  1. 兩頁恰好顯示小明「你好」。
  2. 兩頁恰好依序顯示小明「你好」、小華「輪到我」。
  3. 小華重整回原房原席，兩頁仍依原順序顯示這兩則。小美收到 403 ROOM_FORBIDDEN，回應及畫面均不含這兩則訊息。
- **必須不變**：版面上欄 1 底部的小明棋、手數 1 及小華當前回合保持；兩頁房碼與席位相同於輸入前。
- **預期 Red**：小華重整後聊天列表為空。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1

#### FE-11 標記字串以原文顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天純文字顯示
- **意圖**：防止瀏覽器把純文字當成格式標記
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小明在聊天輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華的訊息列文字與元素
- **預期輸出**：小華訊息列逐字顯示 `<b>將軍</b>`；該內容區沒有由輸入建立的 b 元素。
- **必須不變**：棋盤、1 手與原換手狀態保持。
- **預期 Red**：只看到加粗的「將軍」，原標記不見。
- **需求依據**：FR-014、US3-3

#### FE-12 空白訊息顯示具體提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入驗證
- **意圖**：防止不合規輸入沒有具體回饋
- **前置條件**：Fixture「雙頁已有一則訊息」。
- **輸入**：小華輸入兩個空格後傳送。
- **觀測通道**：小華聊天輸入區及兩頁列表
- **預期輸出**：輸入區顯示「請輸入訊息」。
- **必須不變**：草稿與原「你好」訊息清單保持。
- **預期 Red**：沒有錯誤提示且列表新增一筆。
- **需求依據**：FR-013、US3-2

#### FE-13 超長訊息顯示具體提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入驗證
- **意圖**：防止不合規輸入沒有具體回饋
- **前置條件**：Fixture「雙頁已有一則訊息」。
- **輸入**：小華輸入101 個「好」後傳送。
- **觀測通道**：小華聊天輸入區及兩頁列表
- **預期輸出**：輸入區顯示「訊息最多 100 字」。
- **必須不變**：草稿與原「你好」訊息清單保持。
- **預期 Red**：沒有錯誤提示且列表新增一筆。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙頁落子確認後 2 秒內出現棋子與新回合 | Acceptance Journey 直接斷言 | FE-01 | 逐次門檻可直接判定。逐手從確認回應起算，對手看到新棋子與新回合時停止計時；末手觀測終局。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 建房與加入 | US1 | DB-01、DB-02、BE-01、BE-03、FE-01 |
| FR-002 兩席及拒絕原因 | US1 | BE-04、BE-05、BE-28、FE-03、FE-04 |
| FR-003 準備與唯一開局 | US1 | DB-03、BE-06、BE-07、BE-08、BE-09、BE-10、FE-01 |
| FR-004 雙頁同步與防止舊盤 | US1 | BE-10、BE-11、FE-01、FE-02 |
| FR-005 合法行棋與拒絕 | US1 | DB-04、BE-11、BE-13、BE-14、BE-15、BE-16、BE-23、FE-01 |
| FR-006 連四與和局 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01 |
| FR-007 等候離房與補位 | US1 | BE-26、BE-27、BE-28 |
| FR-017 既有模式 | US1 | FE-05、FE-06 |
| FR-018 線上配色及字體 | US1 | FE-07 |
| NFR-001 本機同步 2 秒 | US1 | FE-01 |
| FR-008 離場認輸 | US2 | BE-29、BE-30、BE-42、FE-09 |
| FR-009 五秒暫離 | US2 | BE-31、BE-32、BE-33、FE-08 |
| FR-010 續局與逾時 | US2 | DB-05、DB-06、DB-07、BE-34、BE-35、BE-37、BE-38、BE-39、BE-40、BE-41、BE-43、FE-08 |
| FR-011 原席重整及重啟 | US2、US3 | BE-34、BE-35、BE-36、FE-08、BE-51、FE-10 |
| FR-012 收發與排序 | US3 | BE-44、BE-49、BE-50、BE-51、FE-10 |
| FR-013 聊天授權及驗證 | US3 | BE-45、BE-46、BE-47、BE-48、BE-49、FE-10、FE-12、FE-13 |
| FR-014 純文字 | US3 | FE-11 |
| FR-015 持久化 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-05、DB-06、DB-07、BE-35、BE-41、BE-51、FE-10 |
| FR-016 操作授權與冪等 | US1、US2、US3 | BE-02、BE-04、BE-09、BE-12、BE-24、BE-25、DB-06、DB-07、BE-30、BE-36、BE-41、BE-42、BE-45、BE-46、BE-50 |
| SC-001 雙頁七手直連四 | US1 | FE-01 |
| SC-002 雙頁同步 2 秒 | US1 | FE-01 |
| SC-003 同手提交只生效一次 | US1 | BE-12 |
| SC-004 原房狀態復原 | US3 | BE-51、FE-10 |
| SC-005 房內外訊息隔離 | US3 | BE-45、FE-10 |

- NFR-001、SC-001、SC-002、FR-014、FR-017、FR-018 只在畫面組。畫面可見時間、七手雙頁路徑、純文字渲染及既有模式操作由 UI 觀測。API 不判定瀏覽器是否顯示。
- FR-007、FR-016、SC-003 的專屬斷言在後端組。補位與空房生命週期以席位及伺服器拒絕回應核對；精確併發入口、唯一收據和已提交棋步可在隔離整合環境控制。畫面組驗證入房錯誤、雙頁回合及訊息隔離。
- US2 驗證無訊息棋局的恢復；SC-004 由 US3 同時斷言原棋局及聊天，保留規格要求的完整恢復狀態。

## 風險與未涵蓋

- 目前只有規劃與參考宣告。人機案例以玩家及電腦各一個合法回合判定；既有 AI 難度、選欄策略及歷史案例需取得可執行基線後補驗。
- 房碼接管案例的加入端點可能依狀態檢查順序回 ROOM_FULL 或 ROOM_UNAVAILABLE。依合約驗證拒絕及獨立同步授權。逾時勝方由 UI 知道結果及原因即可，UI 規劃只列小明勝方的完整示例。
- 先手測兩個可控選項，未量測機率分布。同步 2 秒限規格所列本機前景條件，尚未涵蓋外網延遲、分頁節流及長載。
- 排程可依真 MySQL 已保存結局確認；參考宣告不保證服務已接通注入時鐘、排程或可控提交故障。開始相關整合案例時先確認上述測試控制可用，保留 D2/D3 的無副作用讀回證據。
- 先手、同步、重啟及資料重置等控制目前是測試規劃，實際應用待開發。
