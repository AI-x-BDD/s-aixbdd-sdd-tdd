# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md
- **不納入**：
  - 公開配對、會員、排行、對戰技能、線上再戰、跨裝置接管與歷史清單，由 spec.md 的 Out of Scope 排除。所有 FR、NFR、SC 保留案例映射。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立房間、原席、開局與棋步 |
| 2 | US2 離線後在期限內續局 | US1 | 使用原席及已確認首手 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 使用同房棋步、原位返回及逾期讀取界線 |

- 每案重新建置所需的房間或頁面。早期案例只提供已驗證的 seam。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5、§4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml → POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml → POST /api/online/rooms/{roomId}/moves | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml → POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml → GET、POST /api/online/rooms/{roomId}/messages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml → online_rooms、online_room_members、online_operation_receipts | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml → online_games、online_moves | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml → online_room_presence | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml → online_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1～B4、D1～D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1～F4 | Playwright Chromium、Node test runner | `npm --prefix connect-four/frontend run test:e2e`；`npm --prefix connect-four/frontend test` |

命令及工具依 research.md §4。參考宣告與設計的公開入口，最早於對應首個 TDD Slice 或 Journey 配備後可用。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、joinRoom、ready、members | D1 | 可抓房與席位、準備保存錯誤 | HTTP 序列化、使用者畫面 |
| OnlineRoomStore.play、moves、savedGame | D2 | 可抓棋步重複、結果或勝方未提交；moves/savedGame 為唯讀取證 | HTTP 授權接線 |
| OnlineRoomStore.sync、leave、assessRooms；members、savedGame 首讀 | D2、D3 | 獨立 Store 下可抓漏續期、漏裁定或錯誤順序 | 實際服務啟用排程與呼叫歸屬 |
| POST /api/online/rooms、POST /api/online/rooms/join、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、滿房、重複操作與單局 | 瀏覽器顯示 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 非法棋步、競爭重送及合法結果 | HTTP 排程已先補裁定時的寫入者 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 原席續局、重啟與回傳快照；兩者可獨立改變裁定 | 無寫入證據時的 HTTP 裁定歸因 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 合法讀寫、順序與重啟恢復；GET 可驗聊天清單，不能證明裁定 | 訊息命令與補償的寫入歸因 |

### 前端畫面測試

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 模式選單、建房及準備 | F1 | 入口、座位與準備畫面 | 資料交易 |
| 棋盤、回合、兩個前景頁的結果 | F2 | 階段、過時回應、NFR-001 | 真實外網延遲 |
| 原頁重整、離線與等待 | F3 | 原席恢復與到期鎖盤 | 競合交易歸因 |
| 聊天清單與發文 | F4 | 文字、發訊人和訊息隔離的畫面 | 單次 HTTP 命令先完成裁定 |

## 測試資料與環境

### 環境

- **資料庫**。每案使用新建且已遷移的 MySQL 8.4 隔離資料庫 connect_four_test。重啟個案保留同一資料庫，案末重置房間、席位、在線時間、棋局、棋步、訊息與收據。依 research.md §3–4，唯讀首查使用獨立連線。
- **時鐘**。T 為 2026-12-13T00:00:00Z。各案例明定時點前凍結，同時到點後才執行目標命令。5 秒暫離及 30 秒到期皆含等於。獨立 Store 僅啟 MySQL，未起 HTTP context。端對端正常使用服務排程。
- **身分**。A、B、C 為三個獨立分頁高熵憑證，對應小明、小華、小美。每個操作識別標號代表固定請求內的獨立 UUID，同標號重播用原 UUID；不同案例各自重置。Store 的測試房、成員識別為該案獨立生成的 UUID，tokenHash 及請求摘要取相同原憑證與具體輸入的標準化結果。HTTP 的房碼與 id 從對應回應取用。
- **先手**。在有先手控制的案例抽籤結果固定為小明（research.md §4）。所有操作及盤面以回應取得的原成員識別與實際席色比對。
- **前景頁面**。以兩個獨立 Chromium 瀏覽器情境開同服務。以第三個情境保有房外的獨立憑證；同頁重整沿用該頁原憑證。
- **本機量測**。後端 8194、前端 5194；兩頁均連線、均前景、無附加延遲，允許正常每秒同步。採同一單調時間來源讀取 HTTP 確認回應完成與畫面同時顯示有效棋步、新回合的時點。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席 | CFTEST，小明 | 按建房持久案例以 registerRoom 建立再唯讀確認 | US1 BE-01 之後 |
| Store 雙席 | CFTEST，小明、小華 | 從 Store 單席用 joinRoom 及 03 分配小華第二席 | US1 BE-02 之後 |
| Store 空盤 | 小明先手，雙席皆在 T 確認在線 | 從 Store 雙席用原 tokenHash、06、07 依序 ready | US1 BE-03 之後 |
| Store 首手 | 第 1 欄底格為小明，輪到小華 | 從 Store 空盤用 play 及 08 落第 1 手第 1 欄 | US1 BE-04 之後 |
| Store 在線門檻 | 小明最後在線 T，小華最後在線 T+27 秒 | 從 Store 首手，僅小華以原 tokenHash 在 T+27 用 sync；此後由個案推進時鐘 | US1 BE-05 之後 |
| Store 暫離門檻 | 小明最後在線 T，小華最後在線 T+10 秒 | 從 Store 首手，僅小華以原 tokenHash 在 T+10 用 sync；此後由個案推進時鐘 | US1 BE-05 之後 |
| 單席等候 | 小明持有建房產生的房碼 | A POST /api/online/rooms，{operationId:02,nickname:小明} | US1 BE-06 之後 |
| 雙席等候 | 原房小明與小華各一席 | 從單席等候，B POST /api/online/rooms/join，{operationId:03,nickname:小華,code:原房碼} | US1 BE-06 之後 |
| 空盤 | 小明先手，0 手 | 從雙席等候，小明與小華在 T 依序送 `POST /api/online/rooms/{roomId}/ready`，操作識別 06、07 | US1 BE-09 之後 |
| 首手已確認 | 第 1 欄底格為小明，輪到小華 | 從空盤，小明在 T 以 `POST /api/online/rooms/{roomId}/moves` 送 `{operationId:08, gameId:原棋局 id, turnNumber:1, columnNumber:1}` | US1 BE-10 之後 |
| 在線門檻 | 小明最後在線 T、小華 T+27 秒 | 從首手已確認，小華於 T+27 用 `POST /api/online/rooms/{roomId}/sync`；之後不發同步直到目標操作 | US1 BE-11 之後 |
| 暫離門檻 | 小明最後在線 T、小華 T+10 秒 | 從首手已確認，小華於 T+10 用 `POST /api/online/rooms/{roomId}/sync`；之後不發同步直到目標操作 | US1 BE-11 之後 |
| 在線門檻互換 | 小華最後在線 T、小明 T+27 秒 | 從首手已確認，小明於 T+27 用 `POST /api/online/rooms/{roomId}/sync`；之後不發同步直到目標操作 | US1 BE-11 之後 |
| 兩則訊息 | 1 小明「你好」，2 小華「換你了」 | 從首手已確認，在 T 依序以 `POST /api/online/rooms/{roomId}/messages` 送 `{operationId:31, messageText:你好}` 與 `{operationId:32, messageText:換你了}` | US3 BE-52 之後 |

座標欄從左 1 起算，列從底 1 起算；盤面陣列從頂列開始。門檻前 1 微秒為 T+4.999999 或 T+29.999999 秒。T+27 同步者在 T+30 仍在線且於 T+57 到期；T+10 同步者在 T+30 暫離且於 T+40 到期。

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

- 「等於／相同／原值／維持」對標量比同值，對棋盤、棋步、收據、訊息比對全部指定欄位。
- 「恰好」成員比數量與成員身分、訊息及棋步逐筆依序比對。
- 「沒有／不含」檢查指定物件、文字或額外項目缺席。null 及 [] 為明確空值，狀態碼和既定文字逐字比對。
- 「先／後／內」依事件實際觀測順序或所寫時點及含等號的上限比對。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：FE-01

#### BE-01 建房持久讀回

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止建房成功卻遺失首席
- **前置條件**：環境「資料庫、時鐘、身分」
- **輸入**：以測試房識別、房碼 CFTEST、A 的成員識別與憑證摘要、暱稱小明、操作識別 01 及其請求摘要、T 呼叫 registerRoom
- **觀測通道**：回傳的 Admission；另開連線 members(roomId)
- **預期輸出**：回傳房與成員識別符合輸入；成員清單恰好為小明，ready=false、lastSeenAt=T
- **必須不變**：無，原無房間
- **預期 Red**：有 Admission 但讀不到小明
- **需求依據**：FR-001、FR-015

#### BE-02 Store 加入保存第二席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.joinRoom、members
- **意圖**：防止加入成功卻讀不回第二席
- **前置條件**：Fixture「Store 單席」
- **輸入**：用房碼 CFTEST、小華測試成員識別、暱稱小華、B 的 tokenHash、操作識別 03 與原請求摘要、T 呼叫 joinRoom
- **觀測通道**：Admission；另開連線 members(roomId)
- **預期輸出**：加入回傳小華原測試識別；只有小明及小華兩個相異席位
- **必須不變**：小明原席位維持原值
- **預期 Red**：加入回傳成功但只讀回小明
- **需求依據**：FR-001、FR-015

#### BE-03 Store 兩席準備保存空局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.ready、savedGame
- **意圖**：防止開局成功卻未持久保存
- **前置條件**：Fixture「Store 雙席」
- **輸入**：A、B 依序用原房識別及各自 tokenHash、操作識別 06、07 與各自摘要、T、指定小明先手呼叫 ready
- **觀測通道**：回傳的 Membership；另開連線 savedGame(roomId)
- **預期輸出**：第一席準備未開局；第二席回傳的棋局可讀回相同 id、先手小明、無棋步、in_progress
- **必須不變**：兩個成員識別維持原值
- **預期 Red**：第二席回傳開局但讀回沒有棋局
- **需求依據**：FR-003、FR-015

#### BE-04 Store 合法首手保存

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.play、moves
- **意圖**：防止回傳棋步但獨立讀取為空
- **前置條件**：Fixture「Store 空盤」
- **輸入**：用房識別、A 的 tokenHash、操作識別 08、請求摘要、原 gameId、手 1、欄 1、T 呼叫 play
- **觀測通道**：回傳的 Played；另開連線 moves(gameId)
- **預期輸出**：回傳首手落在第 1 欄底格，獨立讀取得到恰好手 1、欄 1
- **必須不變**：棋局識別與先手維持原值
- **預期 Red**：回傳棋步但持久讀回沒有首手
- **需求依據**：FR-005、FR-015

#### BE-05 Store 同步只更新原來訪者

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members
- **意圖**：防止合法同步同時續期對手
- **前置條件**：Fixture「Store 首手」
- **輸入**：時鐘固定於 T+1 秒，小華用原房識別、原 tokenHash、Clock 呼叫 sync
- **觀測通道**：回傳 Membership；獨立 members(roomId)、savedGame(roomId)
- **預期輸出**：小華取得原房座位；小華 lastSeenAt=T+1 秒
- **必須不變**：小明 lastSeenAt=T；原棋步及勝方不變
- **預期 Red**：小明的 lastSeenAt 也變為 T+1 秒
- **需求依據**：FR-010、FR-011、FR-015

#### BE-06 建房與入房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms；POST /api/online/rooms/join
- **意圖**：防止加入者被分到另一間房
- **前置條件**：環境「資料庫、時鐘、身分」
- **輸入**：A 送 {operationId:02,nickname:小明} 建房；B 以回傳 code 送 {operationId:03,nickname:小華,code:該房碼} 加入
- **觀測通道**：兩個 HTTP 回應；members(roomId)
- **預期輸出**：兩次皆 201，room.id 相同，兩個 youMemberId 不同，成員名為小明、小華且席色相異
- **必須不變**：小明原席位及識別不變
- **預期 Red**：加入回傳的 room.id 不同
- **需求依據**：FR-001、US1-1

#### BE-07 競爭第二席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join
- **意圖**：防止競爭使同房出現第三席
- **前置條件**：Fixture「單席等候」
- **輸入**：B 與 C 以同一房碼同時送 {operationId:04,nickname:小華,code:該房碼} 與 {operationId:05,nickname:小美,code:該房碼}
- **觀測通道**：兩個 HTTP 回應；members(roomId)
- **預期輸出**：恰好一個 201、另一個 409 ROOM_FULL；只保存房主和成功回應所指席位
- **必須不變**：房主席位不變
- **預期 Red**：兩個 201
- **需求依據**：FR-002、FR-016、US1-2

#### BE-08 加入重播

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join
- **意圖**：防止同一次加入重試消耗額外席位
- **前置條件**：Fixture「雙席等候」
- **輸入**：B 以原憑證重送 Fixture 的原 body 03
- **觀測通道**：HTTP 回應；members(roomId)
- **預期輸出**：201，receipt 等於當初加入的 receipt
- **必須不變**：成員仍恰好小明與小華
- **預期 Red**：409 ROOM_FULL 或回傳新收據
- **需求依據**：FR-016

#### BE-09 兩席準備開唯一一局

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重複準備建立第二局
- **前置條件**：Fixture「雙席等候」
- **輸入**：小明送 `{operationId:06}`；小華送 `{operationId:07}` 並以同憑證重送一次
- **觀測通道**：HTTP 回應；savedGame(roomId)
- **預期輸出**：小明首份 room.game=null；小華兩次 200 且 receipt 相同，同一 game.id，42 格空、moveCount=0、先手與 currentMemberId 同為小明；讀回單一棋局
- **必須不變**：兩個成員識別不變
- **預期 Red**：重送後 game.id 改變
- **需求依據**：FR-003、FR-016、US1-3

#### BE-10 落子重送只生效一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一手因競爭多寫一顆棋
- **前置條件**：Fixture「空盤」
- **輸入**：小明同時送兩份 `{operationId:08, gameId:原棋局 id, turnNumber:1, columnNumber:1}`
- **觀測通道**：兩份 HTTP 回應；moves(gameId)
- **預期輸出**：兩份皆 200、receipt 相同；room 中底列第 1 欄為小明席色、moveCount=1、currentMemberId=小華、turnNumber=2；moves 恰好手 1 欄 1
- **必須不變**：棋局與成員識別不變
- **預期 Red**：已保存兩手
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-11 兩席同步同一盤

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止對手讀不到確認落子
- **前置條件**：Fixture「首手已確認」
- **輸入**：小明、小華以各自原憑證呼叫同步，無 body
- **觀測通道**：兩份 HTTP 回應
- **預期輸出**：兩份 200 的 game.id、board、moveCount=1、turnNumber=2、currentMemberId=小華相同，youMemberId 各為自己
- **必須不變**：已確認首手位置不變
- **預期 Red**：小華手數仍為 0
- **需求依據**：FR-004、FR-015、US1-4

#### BE-12 非回合拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非回合的落子寫入
- **前置條件**：Fixture「空盤」
- **輸入**：小華 送 `{operationId:09, gameId:原棋局 id, turnNumber:1, columnNumber:1}`
- **觀測通道**：HTTP 回應後立即唯讀 savedGame(roomId)
- **預期輸出**：回應 409 WRONG_TURN
- **必須不變**：已保存的棋局識別、棋步序列、結果與勝方等於輸入前的讀值
- **預期 Red**：多一筆棋步或原棋步被替換
- **需求依據**：FR-005、US1-5

#### BE-13 舊手數拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊手數的落子寫入
- **前置條件**：Fixture「首手已確認」
- **輸入**：小華 送 `{operationId:09, gameId:原棋局 id, turnNumber:1, columnNumber:2}`
- **觀測通道**：HTTP 回應後立即唯讀 savedGame(roomId)
- **預期輸出**：回應 409 STALE_TURN
- **必須不變**：已保存的棋局識別、棋步序列、結果與勝方等於輸入前的讀值
- **預期 Red**：多一筆棋步或原棋步被替換
- **需求依據**：FR-005、US1-5

#### BE-14 滿欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄的落子寫入
- **前置條件**：Fixture「空盤」，在 T 依輪替落 3,3,3,3,3,3
- **輸入**：小明 送 `{operationId:09, gameId:原棋局 id, turnNumber:7, columnNumber:3}`
- **觀測通道**：HTTP 回應後立即唯讀 savedGame(roomId)
- **預期輸出**：回應 409 COLUMN_FULL
- **必須不變**：已保存的棋局識別、棋步序列、結果與勝方等於輸入前的讀值
- **預期 Red**：多一筆棋步或原棋步被替換
- **需求依據**：FR-005、US1-5

#### BE-15 越界拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界的落子寫入
- **前置條件**：Fixture「空盤」
- **輸入**：小明 送 `{operationId:09, gameId:原棋局 id, turnNumber:1, columnNumber:8}`
- **觀測通道**：HTTP 回應後立即唯讀 savedGame(roomId)
- **預期輸出**：回應 400 INVALID_COLUMN
- **必須不變**：已保存的棋局識別、棋步序列、結果與勝方等於輸入前的讀值
- **預期 Red**：多一筆棋步或原棋步被替換
- **需求依據**：FR-005、US1-5

#### BE-16 終局後拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後的落子寫入
- **前置條件**：Fixture「空盤」，在 T 依輪替落 1,2,1,2,1,2,1
- **輸入**：小華 送 `{operationId:09, gameId:原棋局 id, turnNumber:8, columnNumber:2}`
- **觀測通道**：HTTP 回應後立即唯讀 savedGame(roomId)
- **預期輸出**：回應 409 GAME_FINISHED
- **必須不變**：已保存的棋局識別、棋步序列、結果與勝方等於輸入前的讀值
- **預期 Red**：多一筆棋步或原棋步被替換
- **需求依據**：FR-005、US1-5

#### BE-17 橫向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫向連四判成錯誤終局
- **前置條件**：Fixture「空盤」，在 T 依輪替送欄序 1、1、2、2、3、3，此前回應均為 in_progress
- **輸入**：末手送 `{operationId:10, gameId:原棋局 id, turnNumber:7, columnNumber:4}`
- **觀測通道**：HTTP 回應；savedGame(roomId)
- **預期輸出**：200；status=finished、moveCount=7、result=connect_four、winnerMemberId=小明、currentMemberId 與 turnNumber 均為 null；獨立讀回結果與勝方一致
- **必須不變**：前 6 手的欄序維持原值
- **預期 Red**：終局仍顯示 in_progress，或結果／勝方與預期不同
- **需求依據**：FR-006、US1-6

#### BE-18 右上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止右上斜連四判成錯誤終局
- **前置條件**：Fixture「空盤」，在 T 依輪替送欄序 5、2、5、4、5、5、2、7、4、3、6、4、6、7、7，此前回應均為 in_progress
- **輸入**：末手送 `{operationId:10, gameId:原棋局 id, turnNumber:16, columnNumber:3}`
- **觀測通道**：HTTP 回應；savedGame(roomId)
- **預期輸出**：200；status=finished、moveCount=16、result=connect_four、winnerMemberId=小華、currentMemberId 與 turnNumber 均為 null；獨立讀回結果與勝方一致
- **必須不變**：前 15 手的欄序維持原值
- **預期 Red**：終局仍顯示 in_progress，或結果／勝方與預期不同
- **需求依據**：FR-006、US1-6

#### BE-19 右下斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止右下斜連四判成錯誤終局
- **前置條件**：Fixture「空盤」，在 T 依輪替送欄序 2、3、5、2、2、4、2、5、3、1、5、7、3、3，此前回應均為 in_progress
- **輸入**：末手送 `{operationId:10, gameId:原棋局 id, turnNumber:15, columnNumber:4}`
- **觀測通道**：HTTP 回應；savedGame(roomId)
- **預期輸出**：200；status=finished、moveCount=15、result=connect_four、winnerMemberId=小明、currentMemberId 與 turnNumber 均為 null；獨立讀回結果與勝方一致
- **必須不變**：前 14 手的欄序維持原值
- **預期 Red**：終局仍顯示 in_progress，或結果／勝方與預期不同
- **需求依據**：FR-006、US1-6

#### BE-20 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤無連四判成錯誤終局
- **前置條件**：Fixture「空盤」，在 T 依輪替送欄序 6、2、4、1、4、2、1、2、4、4、7、5、5、7、2、5、7、2、7、1、7、7、4、5、3、2、3、1、3、4、5、3、3、6、3、6、6、1、1、6、5，此前回應均為 in_progress
- **輸入**：末手送 `{operationId:10, gameId:原棋局 id, turnNumber:42, columnNumber:6}`
- **觀測通道**：HTTP 回應；savedGame(roomId)
- **預期輸出**：200；status=finished、moveCount=42、result=draw、winnerMemberId=null、currentMemberId 與 turnNumber 均為 null；獨立讀回結果與勝方一致
- **必須不變**：前 41 手的欄序維持原值
- **預期 Red**：終局仍顯示 in_progress，或結果／勝方與預期不同
- **需求依據**：FR-006、US1-6

#### BE-21 滿盤末手連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤末手連四判成錯誤終局
- **前置條件**：Fixture「空盤」，在 T 依輪替送欄序 3、5、3、6、3、6、7、4、5、5、2、2、4、5、6、5、2、3、6、7、1、1、2、4、4、1、3、7、4、4、6、7、5、6、1、2、2、3、7、1、7，此前回應均為 in_progress
- **輸入**：末手送 `{operationId:10, gameId:原棋局 id, turnNumber:42, columnNumber:1}`
- **觀測通道**：HTTP 回應；savedGame(roomId)
- **預期輸出**：200；status=finished、moveCount=42、result=connect_four、winnerMemberId=小華、currentMemberId 與 turnNumber 均為 null；獨立讀回結果與勝方一致
- **必須不變**：前 41 手的欄序維持原值
- **預期 Red**：終局仍顯示 in_progress，或結果／勝方與預期不同
- **需求依據**：FR-006、US1-6

#### BE-22 等候房離開釋位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止補位後承接舊準備
- **前置條件**：Fixture「雙席等候」，小明先準備 `{operationId:06}`
- **輸入**：小華離開 `{operationId:11}`；以同請求重送；小美以原房碼加入 {operationId:12,nickname:小美,code:原房碼}
- **觀測通道**：離開和加入回應；members(roomId)
- **預期輸出**：離開重播 200，receipt 與首次相同且 room=null；加入 201，成員恰好小明、小美，兩人 ready=false
- **必須不變**：原房碼及小明席位不變
- **預期 Red**：小明仍是 ready=true
- **需求依據**：FR-007、FR-016、US1-7

#### BE-23 最後離房使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`；POST /api/online/rooms/join
- **意圖**：防止已關房碼可再入房
- **前置條件**：Fixture「單席等候」
- **輸入**：小明離開 `{operationId:11}`，小美加入 {operationId:12,nickname:小美,code:原房碼}
- **觀測通道**：HTTP 回應；members(roomId)
- **預期輸出**：離開 200；加入 404 ROOM_NOT_FOUND；有效成員清單為空
- **必須不變**：無，原唯一有效席位應釋出
- **預期 Red**：小美加入 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-01 雙頁完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人到終局
- **意圖**：防止兩頁走完同一局卻顯示不同結果
- **前置條件**：環境「前景頁面、先手」
- **輸入**：
  1. 小明選「線上雙人」，輸入「小明」並點「建立房間」。
  2. 小華在獨立頁輸入「小華」及小明顯示的房碼，點「加入房間」。
  3. 兩頁各點「準備」。
  4. 從小明起交替點第 1、2、1、2、1、2 欄，每一步先等兩頁顯示已確認手數。
  5. 小明點第 1 欄落第 7 手。
- **觀測通道**：兩頁房碼、座位、棋盤、回合、結果與欄控制
- **預期輸出**：
  1. 小明看到房碼、一席與「等待朋友加入」。
  2. 兩頁房碼一致，顯示小明、小華及相異席位。
  3. 兩頁皆顯示 7×6 空盤及小明先手，只有小明可落子。
  4. 每手兩頁棋色、落點、手數及新回合一致，只有當前玩家可落子。
  5. 兩頁均為 7 手，第 1 欄底部直連四且顯示「小明獲勝」，兩頁各欄均停用。
- **必須不變**：房碼及座位於開局至終局保持一致
- **預期 Red**：第 7 手後對手畫面未顯示相同勝方或仍能落子
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到同步不得回退

- **類型**：TDD Slice
- **介面／seam**：F2／行棋畫面
- **意圖**：防止舊 revision 覆蓋目前回合
- **前置條件**：Fixture「首手已確認」
- **輸入**：先交付同房第 2 手已確認快照，再交付先前第 1 手快照
- **觀測通道**：棋盤、手數、回合與欄按鈕
- **預期輸出**：保留第 2 手後的棋盤、手數 2、小明回合與可操作欄
- **必須不變**：第 1 手落點保持原值
- **預期 Red**：畫面手數降為 1
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人可行棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止模式入口失去既有行棋能力
- **前置條件**：環境「前景頁面」
- **輸入**：在模式選單點「同機雙人」，選第 1 欄再選第 2 欄
- **觀測通道**：棋盤、席位、回合及欄按鈕
- **預期輸出**：第 1 欄底格為紅棋，第 2 欄底格為黃棋，輪到紅方
- **必須不變**：無，輸入開始前未進入該模式
- **預期 Red**：該模式進入後無法完成輪替
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰可行棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止模式入口失去既有行棋能力
- **前置條件**：環境「前景頁面」
- **輸入**：在模式選單點「人機對戰」，選第 1 欄
- **觀測通道**：棋盤、席位、回合及欄按鈕
- **預期輸出**：玩家在第 1 欄底格落子，電腦走棋期間停用輸入，電腦合法落一手後交回玩家
- **必須不變**：無，輸入開始前未進入該模式
- **預期 Red**：該模式進入後無法完成輪替
- **需求依據**：FR-017、US1-8

#### FE-05 線上配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上介面遺失指定視覺樣式
- **前置條件**：Fixture「首手已確認」，小華在第 2 欄落第 2 手
- **輸入**：在兩個線上頁面查看棋盤與文字
- **觀測通道**：頁面計算樣式、棋子及文字
- **預期輸出**：背景色 #0B1630，兩色棋子 #F76472 與 #FFD15C，字體族為 system-ui、-apple-system、BlinkMacSystemFont、sans-serif
- **必須不變**：第 1、2 手的棋子位置不變
- **預期 Red**：棋色與指定色碼不符
- **需求依據**：FR-018、US1-8

#### FE-06 對手在兩秒內看見新回合

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙頁棋盤與落子確認
- **意圖**：防止已確認落子超過同步期限
- **前置條件**：環境「本機量測」；Fixture「空盤」；兩頁開同局
- **輸入**：小明點第 1 欄落第 1 手
- **觀測通道**：同一計時來源記錄落子成功回應到小華頁同時顯示新棋步和回合的經過時間
- **預期輸出**：兩者最遲在落子確認成功後 2 秒可見，且小華頁可合法落子
- **必須不變**：原棋局及席位識別不變
- **預期 Red**：超過 2 秒仍缺棋步或新回合
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：FE-07

#### BE-24 逾期落子遭拒仍保存勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止呼叫拒絕後首次讀得 in_progress
- **前置條件**：Fixture「Store 在線門檻」；之前在 T 由小華落第 2 手於第 2 欄；容器中獨立建構公開 Store，HTTP 未啟動，無排程或其他命令
- **輸入**：小明以原 tokenHash、操作識別 21 與其請求摘要、原 gameId、手 3、欄 1、T+30 呼叫 play
- **觀測通道**：目標呼叫返回或拋出後，第一個觀察以獨立連線執行 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；之前不呼叫任何可評估的入口
- **預期輸出**：保存 timeout、小華勝，不增加棋步
- **必須不變**：原棋局識別及已保存棋步序列維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：呼叫拒絕後首次讀得 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-25 逾期離開遭拒仍保存勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止呼叫拒絕後首次讀得 in_progress，或原席消失
- **前置條件**：Fixture「Store 在線門檻」；容器中獨立建構公開 Store，HTTP 未啟動，無排程或其他命令
- **輸入**：小明以原 tokenHash、操作識別 22 與其請求摘要、固定 T+30 的 Clock 呼叫 leave
- **觀測通道**：目標呼叫返回或拋出後，第一個觀察以獨立連線執行 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；之前不呼叫任何可評估的入口
- **預期輸出**：保存 timeout、小華勝，兩席仍有效
- **必須不變**：原棋局識別及已保存棋步序列維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：呼叫拒絕後首次讀得 in_progress，或原席消失
- **需求依據**：FR-008、FR-010、US2-4

#### BE-26 到期同步先保存裁定且不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止首次讀得 in_progress 或小明 lastSeenAt=T+30
- **前置條件**：Fixture「Store 在線門檻」；容器中獨立建構公開 Store，HTTP 未啟動，無排程或其他命令
- **輸入**：小明以原 tokenHash 與固定 T+30 的 Clock 呼叫 sync
- **觀測通道**：目標呼叫返回或拋出後，第一個觀察以獨立連線執行 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；之前不呼叫任何可評估的入口
- **預期輸出**：保存 timeout、小華勝；小明 lastSeenAt=T
- **必須不變**：原棋局識別及已保存棋步序列維持原值
- **預期 Red**：首次讀得 in_progress 或小明 lastSeenAt=T+30
- **需求依據**：FR-010、FR-015、US2-4

#### BE-27 重播落子仍保存已到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止返回原收據後首次讀得 in_progress
- **前置條件**：Fixture「Store 在線門檻」；容器中獨立建構公開 Store，HTTP 未啟動，無排程或其他命令
- **輸入**：小明以原 tokenHash、操作識別 08、原請求摘要、原 gameId、手 1、欄 1、T+30 呼叫 play
- **觀測通道**：目標呼叫返回或拋出後，第一個觀察以獨立連線執行 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；之前不呼叫任何可評估的入口
- **預期輸出**：重取原棋步收據；保存 timeout、小華勝
- **必須不變**：原棋局識別及已保存棋步序列維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：返回原收據後首次讀得 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### BE-28 暫離對手離房依認輸裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止首次讀得 timeout、小華勝，或仍為 in_progress
- **前置條件**：Fixture「Store 暫離門檻」；於 T+20 先呼叫 assessRooms 確立暫停，之後保持靜默至 T+30；容器中獨立建構公開 Store，HTTP 未啟動，無排程或其他命令
- **輸入**：小華以原 tokenHash、操作識別 22 與其請求摘要、固定 T+30 的 Clock 呼叫 leave
- **觀測通道**：目標呼叫返回或拋出後，第一個觀察以獨立連線執行 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；之前不呼叫任何可評估的入口
- **預期輸出**：保存 resignation、小明勝；小明 lastSeenAt=T、小華席位已釋出；離開收據反映認輸
- **必須不變**：原棋局識別及已保存棋步序列維持原值
- **預期 Red**：首次讀得 timeout、小華勝，或仍為 in_progress
- **需求依據**：FR-008、FR-010、FR-016、US2-1、US2-4

#### BE-29 延後評估保留先到期時的勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止首次讀得 void
- **前置條件**：Fixture「Store 在線門檻」；T+27 後停用一切同步至 T+58；容器中獨立建構公開 Store，HTTP 未啟動，無排程或其他命令
- **輸入**：時鐘直接到 T+58，只呼叫 assessRooms(Clock) 一次
- **觀測通道**：目標呼叫返回或拋出後，第一個觀察以獨立連線執行 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；之前不呼叫任何可評估的入口
- **預期輸出**：保存 timeout、小華勝（小明 T+30 到期時小華距同步 3 秒；小華至 T+57 才到期）
- **必須不變**：原棋局識別及已保存棋步序列維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：首次讀得 void
- **需求依據**：FR-010、FR-015、US2-4

#### BE-30 兩席同時到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止取得 timeout 且有勝方
- **前置條件**：Fixture「Store 首手」；雙方最後在線均為 T；容器中獨立建構公開 Store，HTTP 未啟動，無排程或其他命令
- **輸入**：時鐘到 T+30，只呼叫 assessRooms(Clock) 一次
- **觀測通道**：目標呼叫返回或拋出後，第一個觀察以獨立連線執行 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；之前不呼叫任何可評估的入口
- **預期輸出**：保存 void，勝方為空
- **必須不變**：原棋局識別及已保存棋步序列維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：取得 timeout 且有勝方
- **需求依據**：FR-010、US2-4

#### BE-31 先到期後對手仍暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止讀得 timeout 或 void
- **前置條件**：Fixture「Store 暫離門檻」；容器中獨立建構公開 Store，HTTP 未啟動，無排程或其他命令
- **輸入**：時鐘到 T+30，只呼叫 assessRooms(Clock) 一次
- **觀測通道**：目標呼叫返回或拋出後，第一個觀察以獨立連線執行 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；之前不呼叫任何可評估的入口
- **預期輸出**：savedGame 為 in_progress、勝方空；小華 lastSeenAt=T+10
- **必須不變**：原棋局識別及已保存棋步序列維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：讀得 timeout 或 void
- **需求依據**：FR-010、US2-4

#### BE-32 先到期後對手同步返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止首次讀得恢復行棋或沒有勝方
- **前置條件**：Fixture「Store 暫離門檻」；T+30 已定時評估，未有終局；容器中獨立建構公開 Store，HTTP 未啟動，無排程或其他命令
- **輸入**：小華於 T+35 用原 tokenHash 與該時點 Clock 呼叫 sync
- **觀測通道**：目標呼叫返回或拋出後，第一個觀察以獨立連線執行 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；之前不呼叫任何可評估的入口
- **預期輸出**：保存 timeout、小華勝，小華 lastSeenAt=T+35，小明仍為 T
- **必須不變**：原棋局識別及已保存棋步序列維持原值
- **預期 Red**：首次讀得恢復行棋或沒有勝方
- **需求依據**：FR-010、FR-011、US2-4

#### BE-33 先到期後對手也到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止讀得 timeout
- **前置條件**：Fixture「Store 暫離門檻」；T+30 已定時評估，未有終局；容器中獨立建構公開 Store，HTTP 未啟動，無排程或其他命令
- **輸入**：時鐘到 T+40 呼叫 assessRooms(Clock) 一次
- **觀測通道**：目標呼叫返回或拋出後，第一個觀察以獨立連線執行 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；之前不呼叫任何可評估的入口
- **預期輸出**：保存 void，勝方為空
- **必須不變**：原棋局識別及已保存棋步序列維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：讀得 timeout
- **需求依據**：FR-010、US2-4

#### BE-34 Store 在線方落子先保存逾時終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止對手到期後只拒絕行棋而未保存勝方
- **前置條件**：Fixture「Store 在線門檻」；輪到小華；獨立 Store，HTTP 與排程尚未啟動
- **輸入**：小華用原 tokenHash、操作識別 21、請求摘要、原 gameId、手 2、欄 2、T+30 呼叫 play
- **觀測通道**：拒絕後以獨立連線首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`
- **預期輸出**：已持久保存 timeout、小華勝
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：首次讀得 in_progress 或多一手
- **需求依據**：FR-005、FR-010、US2-4

#### BE-35 Store 在線方離房不能覆寫先到期勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止尚未補登的逾時勝被退出覆寫
- **前置條件**：Fixture「Store 在線門檻」；獨立 Store，HTTP 與排程尚未啟動
- **輸入**：小華用原 tokenHash、操作識別 22、原請求摘要、固定 T+30 的 Clock 呼叫 leave
- **觀測通道**：呼叫後獨立連線首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`
- **預期輸出**：保存 timeout、小華勝；小華離席
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值；小明 lastSeenAt=T
- **預期 Red**：保存 resignation、小明勝，或仍為 in_progress
- **需求依據**：FR-008、FR-010、US2-4

#### BE-36 五秒前仍可落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止五秒前提前暫停
- **前置條件**：Fixture「空盤」；小明在 T+4 秒同步，小華最後在線為 T
- **輸入**：小明於 T+4.999999 秒送 `{operationId:23, gameId:原棋局 id, turnNumber:1, columnNumber:1}`
- **觀測通道**：HTTP 回應；moves(gameId)、members(roomId)
- **預期輸出**：200，保存第 1 手，status=playing
- **必須不變**：兩席識別維持原值，小明 lastSeenAt=T+4 秒，小華 lastSeenAt=T
- **預期 Red**：回 409 GAME_PAUSED
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-37 五秒時在線方落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止達門檻後在線席仍能行棋
- **前置條件**：Fixture「首手已確認」；小華在 T+4.999999 秒同步，小明最後在線為 T
- **輸入**：小華於 T+5 秒送 `{operationId:23, gameId:原棋局 id, turnNumber:2, columnNumber:2}`
- **觀測通道**：HTTP 回應；savedGame(roomId)
- **預期輸出**：409 GAME_PAUSED；無新增棋步
- **必須不變**：原棋步與 in_progress 不變
- **預期 Red**：200 並保存第 2 手
- **需求依據**：FR-009、US2-2

#### BE-38 進行中主動離開

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止進行中離房未判認輸
- **前置條件**：Fixture「首手已確認」
- **輸入**：小明於 T+1 送 `{operationId:22}`
- **觀測通道**：HTTP 回應；savedGame(roomId)；members(roomId)
- **預期輸出**：200，room=null；保存 resignation、小華勝，小明席位釋出
- **必須不變**：原棋步及小華的 lastSeenAt 不變
- **預期 Red**：仍為 in_progress
- **需求依據**：FR-008、FR-010、US2-1

#### BE-39 已終局後離開不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止後續離開覆寫既有終局
- **前置條件**：Fixture「空盤」，在 T 送 1、2、1、2、1、2、1
- **輸入**：勝方小明於 T+1 送 `{operationId:22}`
- **觀測通道**：HTTP 回應；savedGame(roomId)；members(roomId)
- **預期輸出**：200 且小明已離席
- **必須不變**：原棋步、connect_four 與小明勝保持不變
- **預期 Red**：既有連四變成認輸
- **需求依據**：FR-008、FR-016

#### BE-40 服務重啟後原席續局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟遺失未到期席位
- **前置條件**：Fixture「首手已確認」；服務停止，保留 MySQL；服務重新啟動前時鐘至 T+29.999999 秒
- **輸入**：小華先以原憑證同步，再由小明同步，兩請求均在該時點
- **觀測通道**：HTTP 回應；members(roomId)
- **預期輸出**：兩次 200；第二份 status=playing、game.currentMemberId=小華；兩席識別、房間識別及第 1 手落點一致
- **必須不變**：同一 game.id、原結果與棋步維持原值
- **預期 Red**：原憑證無法同步或回到空盤
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-41 房碼無法接管原席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/join；`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止持房碼的第三人冒用斷線席位
- **前置條件**：Fixture「首手已確認」；T+5 時由小華同步，小明暫離
- **輸入**：小美用獨立憑證加入 {operationId:12,code:原房碼,nickname:小明}，再用該憑證同步
- **觀測通道**：HTTP 回應與 members(roomId)
- **預期輸出**：加入遭拒；同步 403 ROOM_FORBIDDEN，不返回房間內容
- **必須不變**：兩席識別不變
- **預期 Red**：小美取得小明的席位
- **需求依據**：FR-011、FR-016、US2-3

#### BE-42 到期落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止200 或棋步新增
- **前置條件**：Fixture「在線門檻」於 T+30 秒，小華曾於 T 落第 2 手第 2 欄
- **輸入**：小明 以原憑證送 `{operationId:21, gameId:原棋局 id, turnNumber:3, columnNumber:1}`
- **觀測通道**：HTTP 回應；收到後首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，之前不追加同步或重試
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；對應回應或保存結果為 timeout、小華勝
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值；已到期者的最後在線維持原值
- **預期 Red**：200 或棋步新增
- **需求依據**：FR-005、FR-010、US2-4

#### BE-43 到期離房遭拒

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止200 或原席消失
- **前置條件**：Fixture「在線門檻」於 T+30 秒
- **輸入**：小明 以原憑證送 `{operationId:22}`
- **觀測通道**：HTTP 回應；收到後首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，之前不追加同步或重試
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；對應回應或保存結果為 timeout、小華勝，原席仍保留
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值
- **預期 Red**：200 或原席消失
- **需求依據**：FR-008、FR-010、US2-4

#### BE-44 已到期者原憑證讀取

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止canAct=true 或終局缺失
- **前置條件**：Fixture「在線門檻」於 T+30 秒
- **輸入**：小明 以原憑證送 無 body
- **觀測通道**：HTTP 回應；收到後首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，之前不追加同步或重試
- **預期輸出**：HTTP 200；對應回應或保存結果為 room 表示 finished，game.result=timeout、小華勝、canAct=false、messages=[]
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值；已到期者的最後在線維持原值
- **預期 Red**：canAct=true 或終局缺失
- **需求依據**：FR-010、FR-011、FR-013、US2-4

#### BE-45 已到期者重播原棋步

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重作落子、回拒絕或快照仍為 playing
- **前置條件**：Fixture「在線門檻」於 T+30 秒
- **輸入**：小明 以原憑證送 `{operationId:08, gameId:原棋局 id, turnNumber:1, columnNumber:1}`
- **觀測通道**：HTTP 回應；收到後首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，之前不追加同步或重試
- **預期輸出**：HTTP 200 且 receipt 等於原成功收據；對應回應或保存結果為 room.status=finished、game.result=timeout、小華勝、canAct=false
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值；已到期者的最後在線維持原值
- **預期 Red**：重作落子、回拒絕或快照仍為 playing
- **需求依據**：FR-010、FR-016、US2-4

#### BE-46 尚未到期的暫離方直接認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止timeout、小華勝，或拒絕離房
- **前置條件**：Fixture「暫離門檻」於 T+30 秒
- **輸入**：小華 以原憑證送 `{operationId:22}`
- **觀測通道**：HTTP 回應；收到後首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，之前不追加同步或重試
- **預期輸出**：HTTP 200、room=null；對應回應或保存結果為 resignation、小明勝，原未離開的小明仍為 lastSeenAt=T
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值
- **預期 Red**：timeout、小華勝，或拒絕離房
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### BE-47 已到期的本人重播建房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止另開房間或遺失收據
- **前置條件**：Fixture「在線門檻」於 T+30 秒
- **輸入**：小明 以原憑證送 {operationId:02,nickname:小明}
- **觀測通道**：HTTP 回應；收到後首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，之前不追加同步或重試
- **預期輸出**：HTTP 201 且 receipt 等於原建房收據；對應回應或保存結果為 原 room.id、finished、timeout、小華勝、canAct=false
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值；已到期者的最後在線維持原值
- **預期 Red**：另開房間或遺失收據
- **需求依據**：FR-010、FR-016

#### BE-48 已到期的本人重播加入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止回傳新席位或拒絕原收據
- **前置條件**：Fixture「在線門檻互換」於 T+30
- **輸入**：小華 以原憑證送 {operationId:03,nickname:小華,code:原房碼}
- **觀測通道**：HTTP 回應；收到後首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，之前不追加同步或重試
- **預期輸出**：HTTP 201 且 receipt 等於原加入收據；對應回應或保存結果為 原 room.id、finished、timeout、小明勝、canAct=false
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值；已到期者的最後在線維持原值
- **預期 Red**：回傳新席位或拒絕原收據
- **需求依據**：FR-010、FR-016

#### BE-49 已到期的本人重播準備

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止開新局或拒絕原收據
- **前置條件**：Fixture「在線門檻」於 T+30 秒
- **輸入**：小明 以原憑證送 `{operationId:06}`
- **觀測通道**：HTTP 回應；收到後首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，之前不追加同步或重試
- **預期輸出**：HTTP 200 且 receipt 等於原準備收據；對應回應或保存結果為 原 game.id、finished、timeout、小華勝、canAct=false
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值；已到期者的最後在線維持原值
- **預期 Red**：開新局或拒絕原收據
- **需求依據**：FR-010、FR-016

#### BE-50 在線方落子先確認對手逾時

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止在線方在對手已到期時多落一手
- **前置條件**：Fixture「在線門檻」於 T+30 秒；小華為當前玩家
- **輸入**：小華送 `{operationId:21, gameId:原棋局 id, turnNumber:2, columnNumber:2}`
- **觀測通道**：HTTP 回應後立即唯讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`
- **預期輸出**：409 GAME_FINISHED；保存 timeout、小華勝；補償可能介入，歸因以對應 Store 案為準
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：多出第 2 手或仍未裁定
- **需求依據**：FR-005、FR-010、US2-4

#### BE-51 在線方離房保留已生效逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止先處理離房而把勝方改給已到期者
- **前置條件**：Fixture「在線門檻」於 T+30 秒
- **輸入**：小華送 `{operationId:22}`
- **觀測通道**：HTTP 回應後立即唯讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`
- **預期輸出**：200 且 room=null；小華離席，結果 timeout、小華勝
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值；小明 lastSeenAt=T
- **預期 Red**：保存 resignation、小明勝
- **需求依據**：FR-008、FR-010、US2-4

#### FE-07 雙頁斷線續局與逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／原頁重整及等待裁定
- **意圖**：防止斷線後兩頁失去原局
- **前置條件**：環境「前景頁面、時鐘、先手」；Fixture「首手已確認」
- **輸入**：
  1. 令小明頁停止連線，小華持續同步；推進到 T+5 秒。
  2. 於 T+29 秒恢復小明頁連線並重整，以原身分同步。
  3. 小明頁再次隔離 30 秒，小華持續同步。
- **觀測通道**：兩頁的等待文字、棋盤、回合、座位以及小華頁的終局
- **預期輸出**：
  1. 小華頁顯示「等待重連」，保留首手並鎖住欄按鈕。
  2. 原席恢復，小華可走第 2 手，兩頁仍顯示同一首手。
  3. 小華頁顯示原對手逾時、小華獲勝並鎖盤。
- **必須不變**：原房碼、首手落點與手數 1 維持至終局
- **預期 Red**：小明重整後取不到原座位，或逾時後盤面仍可操作
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：FE-08

#### BE-52 訊息依序保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟後聊天順序遺失
- **前置條件**：Fixture「首手已確認」
- **輸入**：小明送 `{operationId:31, messageText:你好}`，小華確認後送 `{operationId:32, messageText:換你了}`；保留原資料庫重啟服務，兩席以原憑證 GET
- **觀測通道**：送出回應及雙方 GET；savedGame(roomId)
- **預期輸出**：兩次送出與讀取均 200，兩份 messages 順序恰好為 1 小明「你好」、2 小華「換你了」，兩筆 senderMemberId 與原席位一致
- **必須不變**：原棋局識別、棋盤、手數與最後一手維持原值；結果、回合與兩席時間維持原值
- **預期 Red**：重啟後清單缺項或倒序
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-53 房外讀取隔離

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外讀取隔離行為偏離合約
- **前置條件**：Fixture「兩則訊息」
- **輸入**：小美（房外） 以該角色憑證送 無 body
- **觀測通道**：原 HTTP 回應；立即首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；最後由有權的小華 GET 原訊息清單，期間不做其他同步
- **預期輸出**：403 ROOM_FORBIDDEN，不含任何原訊息
- **必須不變**：清單仍恰好是原訊息 1、2；原棋局識別、棋盤、手數與最後一手維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：觀測到回應顯示至少一則原訊息
- **需求依據**：FR-013、US3-2、SC-005

#### BE-54 房外寫入隔離

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外寫入隔離行為偏離合約
- **前置條件**：Fixture「兩則訊息」
- **輸入**：小美（房外） 以該角色憑證送 `{operationId:33, messageText:旁觀}`
- **觀測通道**：原 HTTP 回應；立即首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；最後由有權的小華 GET 原訊息清單，期間不做其他同步
- **預期輸出**：403 ROOM_FORBIDDEN，不含任何原訊息
- **必須不變**：清單仍恰好是原訊息 1、2；原棋局識別、棋盤、手數與最後一手維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：觀測到拒絕分支仍新增訊息
- **需求依據**：FR-013、US3-2

#### BE-55 空白拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止空白拒絕行為偏離合約
- **前置條件**：Fixture「兩則訊息」
- **輸入**：小明 以該角色憑證送 `{operationId:33, messageText:兩個 U+0020}`
- **觀測通道**：原 HTTP 回應；立即首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；最後由有權的小華 GET 原訊息清單，期間不做其他同步
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：清單仍恰好是原訊息 1、2；原棋局識別、棋盤、手數與最後一手維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：觀測到拒絕分支仍新增訊息
- **需求依據**：FR-013、US3-2

#### BE-56 超過一百碼位拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止超過一百碼位拒絕行為偏離合約
- **前置條件**：Fixture「兩則訊息」
- **輸入**：小明 以該角色憑證送 `{operationId:33, messageText:重複 101 個「棋」}`
- **觀測通道**：原 HTTP 回應；立即首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；最後由有權的小華 GET 原訊息清單，期間不做其他同步
- **預期輸出**：400 MESSAGE_TOO_LONG
- **必須不變**：清單仍恰好是原訊息 1、2；原棋局識別、棋盤、手數與最後一手維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：觀測到拒絕分支仍新增訊息
- **需求依據**：FR-013、US3-2

#### BE-57 恰好一百碼位可送

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止恰好一百碼位可送行為偏離合約
- **前置條件**：Fixture「兩則訊息」
- **輸入**：小明 以該角色憑證送 `{operationId:33, messageText:重複 100 個「😀」}`
- **觀測通道**：原 HTTP 回應；立即首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；最後由有權的小華 GET 原訊息清單，期間不做其他同步
- **預期輸出**：200；訊息序號 3、文字為原 100 個「😀」
- **必須不變**：前兩則訊息內容與順序；原棋局識別、棋盤、手數與最後一手維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：觀測到合法文字被拒絕
- **需求依據**：FR-012、FR-013

#### BE-58 有權但暫離傳訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止有權但暫離傳訊不續期行為偏離合約
- **前置條件**：Fixture「兩則訊息」；小華於 T+5 同步，時鐘仍在 T+5
- **輸入**：小明 以該角色憑證送 `{operationId:33, messageText:回來了嗎}`
- **觀測通道**：原 HTTP 回應；立即首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；最後由有權的小華 GET 原訊息清單，期間不做其他同步
- **預期輸出**：200；訊息序號 3、小明 lastSeenAt=T
- **必須不變**：前兩則訊息內容與順序；原棋局識別、棋盤、手數與最後一手維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：觀測到合法文字被拒絕
- **需求依據**：FR-010、FR-012

#### BE-59 到期者讀取受限

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期者讀取受限行為偏離合約
- **前置條件**：Fixture「兩則訊息」；依 Fixture「在線門檻」安排小華在 T+27 同步，時鐘至 T+30；小華在 T+30 已同步並確認逾時裁定
- **輸入**：小明 以該角色憑證送 無 body
- **觀測通道**：原 HTTP 回應；立即首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；最後由有權的小華 GET 原訊息清單，期間不做其他同步
- **預期輸出**：403 ROOM_FORBIDDEN，不含任何原訊息
- **必須不變**：清單仍恰好是原訊息 1、2；原棋局識別、棋盤、手數與最後一手維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：觀測到回應顯示至少一則原訊息
- **需求依據**：FR-013

#### BE-60 到期者新訊息遭拒仍應裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期者新訊息遭拒仍應裁定行為偏離合約
- **前置條件**：Fixture「兩則訊息」；依 Fixture「在線門檻」安排小華在 T+27 同步，時鐘至 T+30
- **輸入**：小明 以該角色憑證送 `{operationId:33, messageText:逾時}`
- **觀測通道**：原 HTTP 回應；立即首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；最後由有權的小華 GET 原訊息清單，期間不做其他同步
- **預期輸出**：403 RECONNECT_EXPIRED；首次 savedGame 為 timeout、小華勝
- **必須不變**：清單仍恰好是原訊息 1、2；原棋局識別、棋盤、手數與最後一手維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：觀測到新訊息寫入或首次讀得 in_progress
- **需求依據**：FR-013、FR-010

#### BE-61 到期者原訊息重播

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期者原訊息重播行為偏離合約
- **前置條件**：Fixture「兩則訊息」；依 Fixture「在線門檻」安排小華在 T+27 同步，時鐘至 T+30
- **輸入**：小明 以該角色憑證送 `{operationId:31, messageText:你好}`
- **觀測通道**：原 HTTP 回應；立即首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；最後由有權的小華 GET 原訊息清單，期間不做其他同步
- **預期輸出**：200；receipt 等於 31 原收據，room.canAct=false、room.messages=[]、room.game.result=timeout、小華勝
- **必須不變**：清單仍恰好是原訊息 1、2；原棋局識別、棋盤、手數與最後一手維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：觀測到重播新增第 3 則或返回可操作的聊天快照
- **需求依據**：FR-013、FR-010、FR-016

#### BE-62 到期同步隱藏訊息

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止到期同步隱藏訊息行為偏離合約
- **前置條件**：Fixture「兩則訊息」；依 Fixture「在線門檻」安排小華在 T+27 同步，時鐘至 T+30
- **輸入**：小明 以該角色憑證送 無 body
- **觀測通道**：原 HTTP 回應；立即首讀 唯讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；最後由有權的小華 GET 原訊息清單，期間不做其他同步
- **預期輸出**：200；canAct=false、messages=[]、game.result=timeout、小華勝
- **必須不變**：清單仍恰好是原訊息 1、2；原棋局識別、棋盤、手數與最後一手維持原值；兩席最後確認在線時間維持輸入前的值
- **預期 Red**：觀測到到期快照含原訊息
- **需求依據**：FR-013、FR-010

#### BE-63 同一訊息只存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送新增重複訊息
- **前置條件**：Fixture「兩則訊息」
- **輸入**：小明同時兩份送 `{operationId:33, messageText:再來一手}`
- **觀測通道**：兩 HTTP 回應；小華使用 GET 讀清單
- **預期輸出**：兩次 200，receipt 相同；清單第三則只出現一次，sequenceNumber=3
- **必須不變**：原兩則訊息的內容與順序、棋步及兩席最後在線時間不變
- **預期 Red**：兩份文本相同的訊息分別取得序號 3、4
- **需求依據**：FR-012、FR-016

#### FE-08 雙頁聊天後重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／對局中聊天
- **意圖**：防止重整後房內清單與對方不同
- **前置條件**：環境「前景頁面」；Fixture「首手已確認」；房外的小美持房碼
- **輸入**：
  1. 小明傳「你好」，小華收到後傳「換你了」。
  2. 小明重整原頁並原位返回。
  3. 小美以獨立身分嘗試讀取與傳送「旁觀」。
- **觀測通道**：兩個原頁的聊天清單、名稱與棋盤，及房外頁訊息和錯誤回饋
- **預期輸出**：
  1. 兩頁皆按小明「你好」、小華「換你了」順序呈現。
  2. 重整後兩頁的發訊人、內容及順序與之前相同。
  3. 小美看到「僅房內玩家可讀取或傳送訊息」，看到 0 則該房訊息。
- **必須不變**：第 1 手仍在原落點，已確認手數仍為 1，小華仍是當前玩家
- **預期 Red**：重整後小明清單倒序或房外頁顯示房內文字
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-09 標記原樣顯示

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止標記文字被當作 HTML 呈現
- **前置條件**：Fixture「兩則訊息」；兩頁皆顯示原房
- **輸入**：小明送出 `<b>將軍</b>`
- **觀測通道**：小華頁聊天文字與訊息元素
- **預期輸出**：第三則暱稱為小明，訊息全文恰為 `<b>將軍</b>`，文字內沒有新建的 b 元素
- **必須不變**：前兩則次序與盤面不變
- **預期 Red**：文字顯示成粗體「將軍」且標記消失
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 落子確認後 2 秒內對手看見棋步與新回合 | TDD Slice | FE-06 | 單次合法棋步可直接以 2 秒門檻斷言；規格無統計比例 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | BE-01、BE-02、BE-06、FE-01 |
| FR-002 | US1 | BE-07、BE-23 |
| FR-003 | US1 | BE-03、BE-09、FE-01 |
| FR-004 | US1 | BE-10、BE-11、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-04、BE-10、BE-12、BE-13、BE-14、BE-15、BE-16、BE-24、BE-34、BE-36、BE-42、BE-50 |
| FR-006 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、FE-01 |
| FR-007 | US1 | BE-22、BE-23 |
| FR-008 | US2 | BE-25、BE-28、BE-35、BE-38、BE-39、BE-43、BE-46、BE-51 |
| FR-009 | US2 | BE-36、BE-37、FE-07 |
| FR-010 | US1、US2、US3 | BE-05、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-38、BE-40、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50、BE-51、FE-07、BE-58、BE-60、BE-61、BE-62 |
| FR-011 | US1、US2 | BE-05、BE-32、BE-40、BE-41、BE-44、FE-07 |
| FR-012 | US3 | BE-52、BE-57、BE-58、BE-63、FE-08 |
| FR-013 | US2、US3 | BE-44、BE-53、BE-54、BE-55、BE-56、BE-57、BE-59、BE-60、BE-61、BE-62、FE-08 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-11、BE-26、BE-29、BE-40、FE-07、BE-52、FE-08 |
| FR-016 | US1、US2、US3 | BE-07、BE-08、BE-09、BE-10、BE-22、BE-24、BE-27、BE-28、BE-39、BE-41、BE-45、BE-47、BE-48、BE-49、BE-61、BE-63 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-06 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-06 |
| SC-003 | US1 | BE-10 |
| SC-004 | US3 | FE-08 |
| SC-005 | US3 | BE-52、BE-53、FE-08 |

- FR-002、FR-005、FR-007、FR-008、FR-016、SC-003 的資格、不可變狀態、競爭與收據由後端及真實 MySQL 判定，使用者旅程不以 UI 推斷保存或交易。
- FR-014、FR-017、FR-018、SC-001、SC-002、SC-004、NFR-001 的原文渲染、模式、配色、雙頁行為或耗時由前端驗證，後端案例只驗公開 API 與持久狀態。
- FR-015、FR-012、FR-013、SC-005 由 HTTP 與雙頁共同驗證，角色及逾時影響分別取證。

## 風險與未涵蓋

- HTTP 的每秒排程及前景同步可先完成同一裁定，或在應答到首次查詢間補做；即使由 savedGame、members 獨立唯讀首查，也只能證明當時已保存。研究 §3–4 的 startHttp 啟動 online 設定，時鐘推進無法證明停排程或取證出寫入者。各 HTTP 案保留授權、路由、狀態碼、快照與收據；不以重試、額外同步或等待證明寫入歸屬。
- 拒絕落子及拒絕離開（兩種角色）、原席同步、落子重播、有效暫離席認輸各有 Store 對案 BE-24、BE-25、BE-26、BE-27、BE-28、BE-34、BE-35。用同席 tokenHash、原請求摘要、原局與相同時點直呼命令，容器啟動但 HTTP context 未起。僅在實作確認該公開方法包含同一資格判定及房間提交後，才能歸因 Store 寫入。參考析出僅證實方法與讀取、連線入口。裸 addMove、OnlineRoom.play/resign/evaluate/checkIn/finish 和只讀 savedGame/members/moves 分別缺少完整交易授權、持久化或目標寫入；assessRooms 和其他同步有相同裁定效果但替換了觸發者。Store 不證明 HTTP credential 到 tokenHash 的接線。
- 建房、加入及準備的到期重播保留 BE-47、BE-48、BE-49。registerRoom、joinRoom 的准入簽名雖有識別與時間，未證實可從既有收據定位到期中的房、依原席讀受限快照並保存裁定；ready 同樣未證實在重播分支具備期限交易。OnlineRoomService 的同名方法使用原 Authorization，但建構與排程隔離未有證據。各案的首次 HTTP 應答與唯讀資料只證明可見狀態，尚缺排除補寫的執行控制。
- 到期新發訊息及重播原訊息保留 BE-60、BE-61。研究未列聊天 Service 或 Store 公開宣告，無從證實有同行為且可單獨隔離的入口；GET messages 只讀訊息，兩個到期操作與 sync/assessRooms 具不同授權或副作用。失敗分支的裁定寫入者待可隔離排程或取得獨立提交證據後才能判定。已保留合法暫離席傳訊的 lastSeenAt 直接唯讀斷言。
- 延遲評估使用一次獨立 assessRooms 及首次唯讀查詢，涵蓋 T+30 在線與晚處理已到期的競合。服務啟動可能先評估，重啟旅程只證明跨重啟結果與原席可讀回。交易中途故障、跨房相同收據鍵回滾的具體中斷點與程序重啟排序尚無已驗證控制，不能從重播成功推知。
- 同機和人機缺少既有可執行應用，FE-04 只驗入口、合法一步與輪替。聊天受限分支、競爭衝突及時間門檻的個別錯誤訊息原文未全面定義，HTTP 驗現有 code，畫面用已規劃文字或拒絕行為。測試計畫通過格式查核只表示文件結構符合規則。
