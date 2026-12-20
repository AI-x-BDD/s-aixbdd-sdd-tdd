# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：spec.md、plan.md 的「系統介面盤點」、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml 與 ui/plan.md。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史清單。依 spec.md Out of Scope 排除，首版不提供。
  - FR、NFR、SC 均對應至少一項斷言。候選邊界與證據限制見「Seams」及「風險與未涵蓋」。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建房、開局與落子供後續共用 |
| 2 | US2 離線後在期限內續局 | US1 | 原席與盤面來自 US1，續局在此驗證 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 讀回訊息以 US1 房間與 US2 原身分恢復為前提 |

- 以各案例最早驗證的 seam 進行排序，跨案例只重建前提資料。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5 與 §4–5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、info.description | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages、info.description | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers，含公開 Store 與 REST | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium、獨立頁面及真後端 | `npm --prefix connect-four/frontend run test:e2e` |

認證與期限斷言取合約；色彩與提示取 UI 規劃；提交約束取資料模型。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、joinRoom、ready、play、sync、leave、assessRooms；獨立連線 members、moves、savedGame | D1、D2、D3、B3 | US1、US2 | 提交後丟資料、棋步或裁定重複、在線時間被改寫 | HTTP 認證、狀態映射與畫面；savedGame 無 room.status |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1 | US1 | 房碼及席位分配、準備、重送與競態 | 前端錯誤呈現 |
| POST /api/online/rooms/{roomId}/moves | B2 | US1、US2 | 重力、行棋資格、終局、棋步重複 | 畫面及同步速度 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | US1、US2、US3 | 原位回房、離開認輸與逾時裁定的回應 | 同步可寫，無法當獨立唯讀見證；排程歸因 |
| POST 與 GET /api/online/rooms/{roomId}/messages | B4、D4 | US3 | 讀寫身分、內容、順序、重送及重啟 | DOM 是否使用純文字，參考無獨立聊天 Store 入口 |
| 模式選單、建房入房、準備、欄按鈕 | F1、F2 | US1 | 雙頁回合、色彩、舊快照、同步延遲 | 繞過畫面的並行交易 |
| 斷線提示、原分頁重整、離開及終局畫面 | F3 | US2 | 盤面鎖定、原位恢復、視覺裁定 | 服務內首次寫入者 |
| 聊天輸入區、作者及清單文字 | F4 | US3 | 錯誤回饋、標記渲染、重整排序 | 聊天與逾時裁定的交易範圍 |

公開宣告、查詢摘錄及控制依據見 research.md §2–4、OpenAPI 各 operation 及 reference/connect-four/backend。以下選擇為測試規劃，公開操作的執行效果與實際接線待驗。每個 seam 從首個使用它的案例起可驗，Fixture 只依賴更早的案例。

| 情境與案例 | 執行目標的公開候選及選用 | 可能改寫結果的操作及首讀 |
| --- | --- | --- |
| 5 秒離席與行棋（DB-08、BE-25、FE-08） | 棋盤（F2/F3）、POST moves 與 Service.play 使用原後手、第 2 手及空欄。DB-08 使用有會員雜湊與整筆落子參數的 Store.play，於無背景程序時比較門檻前、到達與越過的合法落子。保留 HTTP 拒絕、雙頁停用與提示。 | 同步可使任一席續期，亦可先評估暫停；排程可先暫停。DB-08 第一個操作是 play，獨立 savedGame 首讀有無新棋步，members 只讀時間。 |
| 30 秒落子（DB-06、BE-30～32、BE-38） | 棋盤會擋住逾時／暫停的動作，HTTP 與 Service.play 可直接提交。Store.play 以原雜湊、新操作識別與原局手數執行同一持久化操作。到期 A（B 在線或離線）、在線 B、仍可續局的離線 B，以及兩席皆到期的 A 各維持原行棋資格與時點。保留 HTTP 錯誤與回應映射。 | 同步和掃描可先寫 timeout、void、paused，亦可能由另一席的受期限約束命令完成。DB-06 排除這些寫入者，先讀 savedGame、members。拒絕回應無房間快照；此處可辨別棋步、勝方、終局及在線時間，無法獨立讀回 paused。 |
| 30 秒同步（DB-03、DB-05、BE-26～28、BE-33～34、FE-08） | 原頁恢復／輪詢、POST sync、Service.sync 與 Store.sync 都可用原身分。Store.sync 接受原雜湊與可控 Clock，在孤立交易中分別查到期來訪者、在線對手、尚可續局的對手、兩席到期。保留 HTTP 授權、快照、重啟與原頁返回。 | 掃描或其他命令能先寫裁定。其他同步還能改寫期限。一個同步的 Store 回傳與首次獨立 savedGame、members 在任何後續操作前取得。DB-03 證明期限內本人續期；DB-05 證明各同步分支的終局歸因及等待回傳。 |
| 30 秒離開（DB-07、BE-35～37、BE-39） | 「離開房間」、POST leave、Service.leave 與 Store.leave 皆能發起離開。UI 的停用會阻斷到期角色，Store.leave 仍以到期 A、在線 B、可續局離線 B 或同時到期的 A 各自原雜湊、新操作識別及 Clock 驗證交易。HTTP 保留回應及席位整合。 | 掃描可先寫終局再讓缺期限檢查的 leave 只釋位；另一席同步也可先完成或改變裁定。DB-07 關閉背景後只送原角色命令，首次 savedGame、members 分辨裁定、是否釋位與留席者時間。 |
| 30 秒發訊息（BE-48～51） | 聊天輸入與 POST messages 可發送，UI 會擋到期席。以 POST 覆蓋到期 A、在線 B、可續局離線 B 及雙到期 A。Service／Store 摘錄沒有等效聊天命令。 | B3 同步、掃描及其他受期限約束的命令能裁定，均不能替原發訊者提交訊息／收據。獨立 savedGame、members 首讀，之後由仍具會籍的原席 GET messages。GET 不續期或寫棋局。HTTP 排程介入的限制見風險段。 |
| 定時評估（DB-04） | 排程經服務的無使用者掃描，Store.assessRooms(Clock) 是有公開宣告且可獨立執行的掃描入口。直接評估在線對手取勝與雙方到期作廢，不以原席同步代替。 | 關閉 HTTP context 後，掃描前無目標時點的寫入，掃描後首次由 savedGame、members 證明保存與在線時間。 |

Service 的 play／sync／leave 宣告保留 Bearer 介面，但參考建構子截斷，未證實能獨立組裝及避開排程。領域 OnlineRoom.play／resign／evaluate／checkIn／finish 改變記憶體，無同一身分授權、收據、房間交易或可獨立讀回的提交。Store 的 createRoom／addMember／createGame／addMove 是建立或低階寫入，無同一操作資格與副作用。create、join、ready 不具備受查對局操作的業務效果。Store 的 members／moves／savedGame 僅取證，不能執行目標。獨立 Store 案例驗證雜湊綁定的原席與公開交易，不涵蓋 Bearer 驗證、HTTP 接線或排程啟動。

## 測試資料與環境

### 環境

- **隔離與時間**：每個案例與資料列使用全新 MySQL 8.4 Testcontainers 的 connect_four_test，先以 Flyway 遷移。重啟僅停服務，保留同庫。T0 為 2026-12-13T00:00:00Z，只有案例列出偏移才移動業務 Clock。獨立 Store 案例自建房起只用公開 Store 連同庫，不啟動 HTTP 或排程。完成每次指定的前提操作及首次唯讀觀測後才移到下一時點。HTTP 案例只發列出的請求，不開前景頁或其他請求者。HTTP context 的定時評估仍可執行。唯讀觀測使用獨立連線。依 research.md §3–4、OnlineTestEnvironment 與 Store 查詢摘錄。
- **雙頁**：Playwright Chromium，A、B、C 各獨立 BrowserContext，Vite 同源接真 HTTP 及 MySQL，測試埠 5194、8194。每案重開頁面及 DB。前端 test:e2e 為 research.md §4 規劃命令，參考 package.json 的腳本待接線。同步效能使用正常連線與前景頁、無額外網路延遲，從成功回應到對手畫面以同一單調時間軸量測。
- **先手**：預設先手小明。抽籤另一分支固定小華。欄由左 1 起，列從底 1 起，HTTP board 由頂列開始。與方向、和局及滿盤連四有關的序列已逐手檢核。
- **身分與操作**：A、B、C 是各頁獨立生成的憑證，對應小明、小華、小美。HTTP 為 Authorization Bearer；Store 使用相應雜湊及正規化請求摘要。O<n> 表示尾數對應標號的測試 UUID，例如 O1 為 00000000-0000-4000-8000-000000000001。重送沿用原值。R、G、房碼及會員識別取自成功回應，唯 Store 初建的 R、M 及新入房 B 會員使用不同的測試 UUID，分別固定為 10000000-0000-4000-8000-000000000001、10000000-0000-4000-8000-000000000002、10000000-0000-4000-8000-000000000003。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席房 | 小明與 K7M4PX | 以 環境指定的 R、M、房碼 K7M4PX、暱稱小明、A 雜湊、O1、請求摘要及 T0 呼叫 registerRoom | US1 DB-01 之後 |
| Store 空盤 | A 小明、B 小華；兩席最後在線 T0，尚無棋步 | 用「Store 單席房」。T0 以房碼 K7M4PX、環境指定 B UUID、小華、B 雜湊、O2、請求摘要呼叫 joinRoom。A、B 在 T0 用各自雜湊、O4／O5 及摘要呼叫 ready，先手預設 A，有標示的資料列固定 B。G 取 ready 回傳。 | US1 DB-02 之後 |
| Store 一手 | 原先手在欄1列1，另一位待下第2手 | 用「Store 空盤」，T0 先手以原雜湊及摘要呼叫 play(R, 先手雜湊, O8, 請求摘要, G, 1, 1, T0)。 | US1 DB-02 之後 |
| 單席等候房 | 小明是唯一席位 | A 送 POST /api/online/rooms {operationId: O1, nickname: 小明} | US1 BE-01 之後 |
| 雙席等候房 | 小明、小華各一席 | 用「單席等候房」，B 送 POST /api/online/rooms/join {operationId: O2, code: 房碼, nickname: 小華} | US1 BE-02 之後 |
| 空盤對局 | 雙方已準備，空 6×7 盤 | 用「雙席等候房」，A、B 依序 POST /api/online/rooms/{roomId}/ready {operationId: O4} 與 {operationId: O5} | US1 BE-05 之後 |
| 已確認一手 | 欄1列1為先手，後手待下第2手 | 用「空盤對局」，先手 POST /api/online/rooms/{roomId}/moves {operationId: O8, gameId: G, turnNumber: 1, columnNumber: 1} | US1 BE-10 之後 |
| 滿三欄 | 欄3六顆交替 | 用「空盤對局」，依序同欄3由雙方合法送第1至6手，操作 ID O8 至 O13 | US1 BE-10 之後 |
| 六手待直連四 | 欄1有 A 三顆、欄2有 B 三顆，A 待下第7手 | 用「空盤對局」，T0 按欄序 1、2、1、2、1、2 由 A、B 依次送 moves，O8 至 O13 | US1 BE-10 之後 |
| 已關房碼 | 小明建立後獨自離開的房碼 | 用「單席等候房」，記下原房碼，A 送 POST /api/online/rooms/{roomId}/leave {operationId: O6} | US1 BE-09 之後 |
| 七手終局 | 先手直連四 | 用「空盤對局」，透過 moves 按手數選欄1、2、1、2、1、2、1，操作 ID O8 至 O14 | US1 BE-16 之後 |
| 瀏覽器雙席等候房 | 小明及小華各一頁 | A 選線上雙人、暱稱小明、建立房間；B 選線上雙人、暱稱小華、填 A 顯示的房碼、加入房間 | US1 FE-01 之後 |
| 瀏覽器空盤 | 兩頁開同一局空盤 | 用「瀏覽器雙席等候房」，依次按 A、B 的「準備」 | US1 FE-01 之後 |
| 房內已有兩則 | 第1手欄1；小明你好、小華好棋 | 用「已確認一手」，依次 POST /api/online/rooms/{roomId}/messages，A {operationId: O30, messageText: 你好}、B {operationId: O31, messageText: 好棋} | US3 BE-40 之後 |
| 瀏覽器有兩則 | A、B 同房同序 | 用「瀏覽器空盤」，A 落欄1，再依序由 A 發你好、B 回好棋 | US3 FE-10 之後 |

**驗算**：七手欄序 1、2、1、2、1、2、1 使先手在欄1由底往上連四。邊界以 T0 加 5 秒及 30 秒計算，達門檻即生效。😀 為單一 Unicode 碼位。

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

- **等於、相同、保持**比對列出的欄位。盤逐格比較，棋步按手數，成員依身分，收據比較列出的原資料。**嚴格增加**比較同房前後兩次 revision，後值須大於前值。
- **恰為、只有、順序**否定其他項目，棋步按手數、訊息按序號逐項比較。**無／不含**比較 null、筆數及回應結構和文字。
- **可用、停用、可聚焦、顯示**以實際操作狀態、焦點和畫面文字判定。**≤2.000 秒**從成功確認到對手頁同時顯示該手及新回合。
- **HTTP 狀態與代碼**同時比對 HTTP 狀態及 Error.code。**較低 revision**依同房兩回應的版本整數比較。時間以微秒 UTC 比較。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證

#### DB-01 提交房間與房主席位

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止建房成功後讀不回原房主席位
- **前置條件**：環境「隔離與時間」
- **輸入**：以新測試 UUID R、M、O，房碼 K7M4PX、暱稱小明、M 的測試雜湊、該命令摘要與 T0 呼叫 registerRoom，再讀 members(R)。
- **觀測通道**：Admission 回傳及獨立連線的 members(R)
- **預期輸出**：Admission 的房及會員識別為 R、M。會員清單只有 M，暱稱小明、準備為假。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：Admission 成功但讀回的會員清單為空。
- **需求依據**：FR-001、FR-015

#### DB-02 公開資料層接續保存棋步

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.joinRoom、ready、play、moves、savedGame
- **意圖**：防止公開交易回成功後棋步無法讀回
- **前置條件**：Fixture「Store 單席房」。
- **輸入**：小華用房碼 K7M4PX、測試身分 B、O2 加入。A、B 在 T0 以 O4、O5 準備，先手固定 A；A 以 O8、原 gameId、第1手、欄7 呼叫 play，憑證雜湊及內容摘要使用各原請求值。
- **觀測通道**：Played、獨立連線的 moves 及 savedGame
- **預期輸出**：回傳僅第1手欄7列1。moves 為該局第1手欄7一筆，savedGame 同 gameId、firstMemberId 為 A、result=in_progress。
- **必須不變**：既有房識別、原席位及暱稱不變。
- **預期 Red**：Played 有一手但 moves 為空。
- **需求依據**：FR-003、FR-005、FR-015

#### BE-01 原建房操作只建立一次

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建房回應遺失後重送配置第二組房碼及座位
- **前置條件**：環境「隔離與時間」
- **輸入**：小明以憑證 A 送兩次 {operationId: O1, nickname: 小明}，第二次重送前丟棄第一次回應給呼叫者，獨立記錄第一次原始回應。
- **觀測通道**：兩次 HTTP 回應及第一次 roomId 的 members
- **預期輸出**：兩次 201，原收據、room.id、room.code、room.youMemberId 一致。
- **必須不變**：首次提交後的房主席位仍只有小明。
- **預期 Red**：第二次 201 回另一個 room.id。
- **需求依據**：FR-001、FR-015、FR-016

#### BE-02 加入重送保留原席位

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止重送加入取得另一座位
- **前置條件**：Fixture「單席等候房」
- **輸入**：小華 B 以 {operationId: O2, code: 房碼, nickname: 小華} 加入並重送同一請求。
- **觀測通道**：兩次回應及 members
- **預期輸出**：兩次 201 且原收據相同，兩名會員同房、席色互異，B 的 youMemberId 為原收據的 memberId。
- **必須不變**：小明的原房、席位、暱稱不變。
- **預期 Red**：第二次拒絕或回新 memberId。
- **需求依據**：FR-001、FR-002、FR-016、US1-1

#### BE-03 兩人同搶最後一席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止最後一席分給兩個人
- **前置條件**：Fixture「單席等候房」
- **輸入**：B 小華與 C 小美，各用獨立 operationId O2、O3，以原房碼並行加入。
- **觀測通道**：兩次回應及寫入完成後的 members
- **預期輸出**：一個 201、另一個 409 ROOM_FULL。停在等候階段，會員恰為房主及成功者。
- **必須不變**：房主仍在原座位。
- **預期 Red**：兩次皆 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 不存在的房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止查無房碼時配置席位
- **前置條件**：環境「隔離與時間」
- **輸入**：C 送 {operationId: O3, code: NONE22, nickname: 小美}，資料庫無房。
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND，無房間資料。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：201 並建立席位。
- **需求依據**：FR-002、US1-2

#### BE-05 準備重送仍開同一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止第二席準備重送建立兩局
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小明送 {operationId: O4}，小華並行兩次送 {operationId: O5}。各獨立資料列以環境「先手」抽籤兩個輸出各執行一次。
- **觀測通道**：各回應、獨立連線的 members 及 savedGame
- **預期輸出**：第一回應僅小明 ready、game=null。小華兩回應 200，原收據一致，同一 game.id、6×7 空盤、moveCount=0、turnNumber=1，firstMemberId 與 currentMemberId 均為該列指定席位。savedGame 恰為同一局、同先手且無棋步。
- **必須不變**：暱稱與席位不變。
- **預期 Red**：小華重送回另一個 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 房外身分無權修改或讀取房間

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／ready、moves、leave、sync
- **意圖**：防止房碼被當成受保護操作的身分
- **前置條件**：Fixture「空盤對局」
- **輸入**：各獨立樣本由 C 携原房碼作 Bearer，以房間 id 呼叫 ready {operationId: O6}、moves {operationId: O6, gameId: G, turnNumber: 1, columnNumber: 1}、leave {operationId: O6} 或 sync（無主體）。
- **觀測通道**：HTTP 回應、members、savedGame
- **預期輸出**：拒絕且不回傳房間快照、收據、棋盤或訊息；若以 C 合法的房外憑證送同樣請求，403 ROOM_FORBIDDEN。
- **必須不變**：會員、棋局與棋步不變。
- **預期 Red**：房碼憑證可操控或讀回該房。
- **需求依據**：FR-011、FR-016

#### BE-07 重用同一操作識別但更改請求

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止同一憑證以原識別執行不同建房命令
- **前置條件**：Fixture「單席等候房」
- **輸入**：A 用建房已確認的 O1 改送 {operationId: O1, nickname: 小美}。
- **觀測通道**：HTTP 回應與原房 members
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：原會員仍是小明，席位不變。
- **預期 Red**：201 並建立新房。
- **需求依據**：FR-016

#### BE-08 等候離房釋放席位並清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止等候離房後舊準備隨補位帶入新組合
- **前置條件**：Fixture「雙席等候房」，小明先送準備 O4。
- **輸入**：小華送 leave {operationId: O6}，首讀後小美以 {operationId: O7, code: 房碼, nickname: 小美} 加入。
- **觀測通道**：leave 回應；離房後補位前讀 members，加入回應。
- **預期輸出**：leave 為 200、room=null；首次讀只有小明且 ready=false；加入為 201，兩席為小明與小美，game=null。
- **必須不變**：小明的會員 id 和席色不變。
- **預期 Red**：補位前小明仍是 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-09 最後離開使舊房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止空房的房碼仍能分配座位
- **前置條件**：Fixture「單席等候房」
- **輸入**：小明送 leave {operationId: O6}，C 以 {operationId: O7, code: 原房碼, nickname: 小美} 加入。
- **觀測通道**：兩回應、離開後立即讀 members
- **預期輸出**：200 且 leave 的 room=null；原房活躍會員 0；再加入回 404 ROOM_NOT_FOUND。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：C 收到 201 並取得席位。
- **需求依據**：FR-002、FR-007、US1-7

#### BE-10 重力落子並換手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止落子跳過該欄最低空格
- **前置條件**：Fixture「空盤對局」
- **輸入**：先手送 {operationId: O8, gameId: G, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：HTTP 成功快照的棋盤、棋步、成員及回合，與操作完成後獨立連線的 savedGame(R)。
- **預期輸出**：200，盤只有先手席色在欄1列1，lastMove 對應手數1、欄1、列1。moveCount=1、turnNumber=2、currentMemberId=後手，保存棋步只有第1手欄1。
- **必須不變**：先手、會員與 in_progress 結果不變。
- **預期 Red**：棋子出現在頂列，或目前玩家仍是先手。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-11 同手同時重送只落一子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止重送落子額外加一手
- **前置條件**：Fixture「空盤對局」
- **輸入**：先手並行兩次送 {operationId: O8, gameId: G, turnNumber: 1, columnNumber: 7}。兩回應後再重送同一請求。
- **觀測通道**：三次回應與操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：三次 200，收據為同一棋步，只有欄7列1有先手棋子，moveCount=1、turnNumber=2，後手可動，保存棋步恰一筆。
- **必須不變**：先手及 in_progress 結果不變。
- **預期 Red**：保存兩筆棋步或換手兩次。
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-12 錯誤玩家不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止錯誤玩家的請求存成有效棋步
- **前置條件**：Fixture「空盤對局」；時間仍 T0。
- **輸入**：後手送 {operationId: O40, gameId: G, turnNumber: 1, columnNumber: 2}。
- **觀測通道**：HTTP 回應與操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-13 錯誤手數不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止錯誤手數的請求存成有效棋步
- **前置條件**：Fixture「已確認一手」；時間仍 T0。
- **輸入**：後手送 {operationId: O40, gameId: G, turnNumber: 1, columnNumber: 2}。
- **觀測通道**：HTTP 回應與操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 STALE_TURN。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-14 滿欄不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿欄的請求存成有效棋步
- **前置條件**：Fixture「滿三欄」；時間仍 T0。
- **輸入**：先手送 {operationId: O40, gameId: G, turnNumber: 7, columnNumber: 3}。
- **觀測通道**：HTTP 回應與操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-15 越界列不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止欄號超出 1 至 7 時仍保存棋步
- **前置條件**：Fixture「空盤對局」；時間仍 T0。
- **輸入**：先手送 {operationId: O40, gameId: G, turnNumber: 1, columnNumber: 0 或 8，各自從同一前提建立獨立房況}。
- **觀測通道**：HTTP 回應與操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-16 直連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止直連四被錯判
- **前置條件**：Fixture「六手待直連四」，時間 T0。
- **輸入**：第 7 手由先手送 {operationId: O90, gameId: G, turnNumber: 7, columnNumber: 1}。
- **觀測通道**：HTTP 成功快照的終局、盤面及落點；立即從獨立連線讀 savedGame(R)。
- **預期輸出**：200，lastMove 為欄1列4第7手。status=finished、result=connect_four、winnerMemberId=先手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 6 手在獨立首讀的手數與欄號、成功快照中這些落點的顏色及原先手保持原值。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-17 橫連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止橫連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 1、1、2、2、3、3 逐手送合法落子，前綴無終局。
- **輸入**：第 7 手由先手送 {operationId: O90, gameId: G, turnNumber: 7, columnNumber: 4}。
- **觀測通道**：HTTP 成功快照的終局、盤面及落點；立即從獨立連線讀 savedGame(R)。
- **預期輸出**：200，lastMove 為欄4列1第7手。status=finished、result=connect_four、winnerMemberId=先手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 6 手在獨立首讀的手數與欄號、成功快照中這些落點的顏色及原先手保持原值。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-18 右上斜連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止右上斜連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 4、4、5、3、7、6、6、1、5、7、4、5、6、4、2 逐手送合法落子，前綴無終局。
- **輸入**：第 16 手由後手送 {operationId: O90, gameId: G, turnNumber: 16, columnNumber: 6}。
- **觀測通道**：HTTP 成功快照的終局、盤面及落點；立即從獨立連線讀 savedGame(R)。
- **預期輸出**：200，lastMove 為欄6列4第16手。status=finished、result=connect_four、winnerMemberId=後手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 15 手在獨立首讀的手數與欄號、成功快照中這些落點的顏色及原先手保持原值。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-19 右下斜連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止右下斜連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 6、7、2、5、2、6、5、4、6、5、2、5、4、7、4 逐手送合法落子，前綴無終局。
- **輸入**：第 16 手由後手送 {operationId: O90, gameId: G, turnNumber: 16, columnNumber: 4}。
- **觀測通道**：HTTP 成功快照的終局、盤面及落點；立即從獨立連線讀 savedGame(R)。
- **預期輸出**：200，lastMove 為欄4列4第16手。status=finished、result=connect_four、winnerMemberId=後手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 15 手在獨立首讀的手數與欄號、成功快照中這些落點的顏色及原先手保持原值。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-20 滿盤和局裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤和局被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 3、6、1、2、3、7、6、5、3、5、1、6、2、3、3、2、4、4、4、5、3、6、2、6、1、1、6、2、5、7、2、7、5、5、7、4、4、4、7、7、1 逐手送合法落子，前綴無終局。
- **輸入**：第 42 手由後手送 {operationId: O90, gameId: G, turnNumber: 42, columnNumber: 1}。
- **觀測通道**：HTTP 成功快照的終局、盤面及落點；立即從獨立連線讀 savedGame(R)。
- **預期輸出**：200，lastMove 為欄1列6第42手。status=finished、result=draw、winnerMemberId=null；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 41 手在獨立首讀的手數與欄號、成功快照中這些落點的顏色及原先手保持原值。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-21 滿盤連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 5、6、6、3、7、5、7、6、2、4、5、7、2、3、3、1、1、2、1、3、5、6、1、1、1、6、7、2、2、3、7、3、6、2、5、7、4、5、4、4、4 逐手送合法落子，前綴無終局。
- **輸入**：第 42 手由後手送 {operationId: O90, gameId: G, turnNumber: 42, columnNumber: 4}。
- **觀測通道**：HTTP 成功快照的終局、盤面及落點；立即從獨立連線讀 savedGame(R)。
- **預期輸出**：200，lastMove 為欄4列6第42手。status=finished、result=connect_four、winnerMemberId=後手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 41 手在獨立首讀的手數與欄號、成功快照中這些落點的顏色及原先手保持原值。
- **預期 Red**：最終棋步保存但 result 為 draw。
- **需求依據**：FR-006、US1-6

#### BE-22 終局後拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局後再落一子
- **前置條件**：Fixture「七手終局」
- **輸入**：後手以 {operationId: O91, gameId: G, turnNumber: 8, columnNumber: 2} 送出。
- **觀測通道**：HTTP 回應與操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；connect_four 與先手勝方不變。
- **預期 Red**：加入第八手。
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-23 兩席同步同一最新棋盤

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同步回傳已確認手數之前的快照
- **前置條件**：Fixture「已確認一手」
- **輸入**：T0 下 A、B 分別以原憑證同步無主體。
- **觀測通道**：兩個 HTTP 回應
- **預期輸出**：均 200，同 room、同 game、同盤同手，moveCount=1、turnNumber=2、currentMemberId=後手；youMemberId 各對應本人。
- **必須不變**：會員、先手及 in_progress 結果不變。
- **預期 Red**：其中一頁收到空盤。
- **需求依據**：FR-004、FR-015、US1-4

#### FE-01 雙頁從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、入房、準備及棋盤
- **意圖**：防止兩頁無法共用同一局並看到同一勝方
- **前置條件**：環境「雙頁」與「先手」，小明 A、小華 B 從首頁出發。
- **輸入**：
  1. 小明選「線上雙人」，填「暱稱」小明，按「建立房間」。
  2. 小華選「線上雙人」，填「暱稱」小華與小明頁上的「房碼」，按「加入房間」。
  3. 小明先按「準備」，等兩頁顯示小明已準備，小華再按「準備」。
  4. 從顯示「輪到你了」者開始交替點欄 1、2、1、2、1、2，在每手雙頁更新後才點下一手。
  5. 先手點欄1完成第7手。
- **觀測通道**：兩頁房碼、暱稱、席色、準備、棋盤、輪替提示與終局。第 1 至 6 手記錄伺服器成功回應與對手畫面更新時間。
- **預期輸出**：
  1. 小明看到新房碼與「等待朋友加入」。
  2. 兩頁同房碼，看到不同且各自正確的席位。
  3. 第一次準備後尚未開局，第二次後雙頁同一 6×7 空盤，同一人先手。
  4. 每步按重力落子，雙頁手數及輪替相同，只有當前玩家可落子。自每手成功確認至對手看到該手與新回合 ≤2.000 秒。
  5. 兩頁七手、欄1底部四顆先手棋、同一勝方，欄全停用。
- **必須不變**：建房後房碼及原席位保持一致。
- **預期 Red**：一頁終局顯示先手勝，另一頁仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊同步回應不能回退

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤畫面
- **意圖**：防止舊房間版本回退已確認棋盤
- **前置條件**：Fixture「瀏覽器空盤」；保留 B 開局的真實同步回應，先完成 A 的欄1落子並顯示新版於 B。
- **輸入**：向 B 交付先前保留的同房較低 revision 回應。
- **觀測通道**：交付前及交付後首個畫面的盤、手數、提示、欄可用性
- **預期輸出**：交付後仍顯示欄1列1有第1手、手數1、B「輪到你了」。
- **必須不變**：首個新版畫面的盤與可選欄維持一樣。
- **預期 Red**：舊回應把盤清空並停用 B 的欄。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人入口仍可玩

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止同機雙人既有落子流程失效
- **前置條件**：環境「雙頁」之一開首頁。
- **輸入**：選「同機雙人」，在空盤點欄1。
- **觀測通道**：棋盤、席位及輪替畫面
- **預期輸出**：欄1底部出現先手棋，另一席輪到，待走欄可用。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：點欄後棋盤不更新。
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰入口仍可玩

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止人機對戰既有落子流程失效
- **前置條件**：環境「雙頁」之一開首頁。
- **輸入**：選「人機對戰」，在空盤點欄1。
- **觀測通道**：棋盤、席位及輪替畫面
- **預期輸出**：欄1底部出現玩家棋，電腦行棋期間停用輸入，電腦合法走一手後輪回玩家。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：點欄後棋盤不更新。
- **需求依據**：FR-017、US1-8

#### FE-05 線上對局使用指定視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤失去指定棋色與配色
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：依回合在欄1、2各確認一手，聚焦可用的欄3。
- **觀測通道**：兩頁渲染樣式、棋子和欄按鈕
- **預期輸出**：深藍 #0B1630，紅 #F76472、黃 #FFD15C，字體配置為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif，欄3可聚焦且回合有文字。
- **必須不變**：盤面仍為 7 欄×6列。
- **預期 Red**：紅黃同色。
- **需求依據**：FR-018、US1-8

#### FE-06 第三人看到房滿

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止加入被拒時沒有原因
- **前置條件**：Fixture「瀏覽器雙席等候房」；環境「雙頁」增第三獨立頁。
- **輸入**：小美選「線上雙人」，填暱稱小美、已滿房碼，按「加入房間」。
- **觀測通道**：小美的表單；小明、小華兩個原頁的席位與房碼。
- **預期輸出**：小美仍在表單，顯示「房間已滿」。
- **必須不變**：兩原席位及房碼不變。
- **預期 Red**：小美入房或表單沒有原因。
- **需求依據**：FR-002、US1-2

#### FE-07 第三人看到房碼失效

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止加入被拒時沒有原因
- **前置條件**：Fixture「已關房碼」與環境「雙頁」，小美使用獨立頁面。
- **輸入**：小美選「線上雙人」，填暱稱小美、Fixture 中已關閉的原房碼，按「加入房間」。
- **觀測通道**：小美表單及可用的房內畫面
- **預期輸出**：小美仍在表單，顯示「找不到房間，或房碼已失效」。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：小美入房或表單沒有原因。
- **需求依據**：FR-002、FR-007、US1-2

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-08 驗證

#### DB-03 Store 同步保存本人在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止讀取並返回時沒有保存本人在線時間
- **前置條件**：Fixture「Store 一手」與環境「隔離與時間」。A、B 最後在線 T0，B 為後手。以 A 原雜湊呼叫 sync(R, A 雜湊, T0+28 秒的 Clock)，完成後以 members 確認 A=T0+28 秒、B=T0。
- **輸入**：以 B 原雜湊呼叫 sync(R, B 雜湊, T0+29.999999 秒的 Clock)。
- **觀測通道**：Membership.room 與返回後首個獨立連線的 members(R)、savedGame(R)。
- **預期輸出**：回傳同房同席且 status=playing。首讀 B 的 lastSeenAt 恰為 T0+29.999999 秒且棋局仍為 in_progress、無勝方。
- **必須不變**：先手的 lastSeenAt 恰為 T0+28 秒，棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：回傳 playing 但後手讀回仍是 T0。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-3

#### DB-04 定時評估自行保存逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止定時掃描漏存已到期結果
- **前置條件**：Fixture「Store 一手」與環境「隔離與時間」，每列獨立。第一列在 T0+29 秒由 B 原雜湊呼叫 sync，確認 B=T0+29 秒、A=T0。第二列兩席保持 T0。兩列先唯讀確認 result=in_progress、winner=null。
- **輸入**：每列以 T0+30 秒的 Clock 呼叫 assessRooms(Clock) 一次。首讀前無同步、其他命令或第二次掃描。
- **觀測通道**：操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：第一列首次 savedGame 為 timeout、勝方 B；第二列為 void、winner=null。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；A、B 的 lastSeenAt 不變。
- **預期 Red**：掃描返回後第一列仍 in_progress，或第二列未保存無勝方的 void。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-05 原席同步交易完成當前期限裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止同步回傳期限裁定卻未保存應有的終局
- **前置條件**：Fixture「Store 一手」與環境「隔離與時間」。各列獨立。A 一律最後在線 T0。B 依下表以自己的雜湊在指定時間呼叫 sync 作前提，B 為 T0 時不另同步。移到目標時點前，獨立讀取並確認兩席時間、原棋步及 result=in_progress。
- **輸入**：依下表以原席雜湊呼叫 sync(R, 原席雜湊, 指定時點的 Clock)。末兩列在 A 的首讀完成後才讓 B 發下一次同步，各自在獨立房況執行。
- **觀測通道**：每次 Membership.room／game 回傳，立即由獨立連線讀 savedGame(R)、members(R)。各首讀前無其他請求或掃描。
- **預期輸出**：讀值依下表。
- **必須不變**：棋局識別、先手、第1手欄1及兩個原席均保留。A 的 lastSeenAt 保持 T0。已到期的 B 不續期；B 發出資格仍有效的同步前，A 的讀取亦不改 B 的時間。
- **預期 Red**：回傳 timeout 或 void 時，獨立首讀仍為 in_progress；等待列在 B 返回前已有勝方。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

| B 最後在線 | 呼叫者與時點 | 回傳及首次獨立讀值 |
| --- | --- | --- |
| T0+29 秒 | A 在 T0+30 秒 | finished，timeout、勝方 B；首讀同裁定，A 未續期 |
| T0+29 秒 | B 在 T0+30 秒 | finished，timeout、勝方 B；首讀同裁定 |
| T0 | A 在 T0+30 秒 | finished，void、無勝方；首讀同裁定，兩席時間仍為 T0 |
| T0+2 秒 | A 在 T0+30 秒，首讀後 B 在 T0+31 秒 | A 回傳 paused，首讀 in_progress、無勝方且兩席時間不動。B 回傳 finished，首讀 timeout、勝方 B |
| T0+2 秒 | A 在 T0+30 秒，首讀後 B 在 T0+32 秒 | A 回傳 paused，首讀 in_progress、無勝方且兩席時間不動。B 回傳 finished，首讀 void、無勝方，兩席時間不動 |

#### DB-06 落子交易先完成當前期限裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止落子交易拒絕請求時漏存由同一命令應完成的期限裁定
- **前置條件**：環境「隔離與時間」。各列獨立，以表列 Fixture 和先手建立。A 最後在線 T0；B 若有偏移，先在該時點以原雜湊呼叫 sync。移時前以獨立連線確認兩席時間、原棋步及 result=in_progress。
- **輸入**：在 T0+30 秒呼叫 play(R, 表列原席雜湊, 新識別 O23, 請求摘要, G, 表列手數, 表列欄號, T0+30 秒)，每列一次。所選欄有空位且該席原本輪到。
- **觀測通道**：play 的公開結果（含拒絕），返回後先由獨立連線讀 savedGame(R)、members(R)。首讀前無掃描、同步或其他命令。
- **預期輸出**：每列皆拒絕且無確認棋步。首讀結果及勝方依下表；無公開 Store 錯誤細節可對照時，精確錯誤碼由 HTTP 案例斷言。
- **必須不變**：原棋局識別、先手、全部原棋步、兩個原席及各自 lastSeenAt 不變。
- **預期 Red**：play 拒絕後應有 timeout 或 void 的首讀仍為 in_progress，或等待列錯把落子當返回並多存一手。
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

| 對應 HTTP 案例 | Fixture／先手 | B 最後在線 | 操作者／手數／欄 | 首讀 result／winner |
| --- | --- | --- | --- | --- |
| BE-30 | Store 一手／B | T0+29 秒 | A／2／2 | timeout／B |
| BE-30 等待列 | Store 一手／B | T0+2 秒 | A／2／2 | in_progress／無 |
| BE-31 | Store 一手／A | T0+29 秒 | B／2／2 | timeout／B |
| BE-32 | Store 一手／A | T0+2 秒 | B／2／2 | in_progress／無 |
| BE-38 | Store 空盤／A | T0 | A／1／1 | void／無 |

#### DB-07 離開交易依當前期限裁定與釋位

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離開採用過期資格或覆寫期限裁定
- **前置條件**：環境「隔離與時間」。各列獨立，A 先手且最後在線 T0，依下表建房。若 B 時間有偏移，先以 B 雜湊在該時點呼叫 sync。移時前獨立確認兩席時間、原棋步及 result=in_progress。
- **輸入**：T0+30 秒呼叫 leave(R, 表列原席雜湊, 新識別 O23, 請求摘要, T0+30 秒的 Clock)，每列一次。
- **觀測通道**：leave 的公開結果（含拒絕），返回後立即由獨立連線讀 savedGame(R)、members(R)。首讀前不執行掃描、同步或其他命令。
- **預期輸出**：成功／拒絕及首讀裁定、活躍席依下表。
- **必須不變**：原棋局識別、先手及所有已確認棋步不變。所有仍在房中的原席，其 lastSeenAt 保持表列時點。
- **預期 Red**：到期命令被拒但首讀漏判 timeout 或 void；在線 B 離房改判 A 認輸勝；仍可續局的離線 B 被錯拒或未釋位。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

| 對應 HTTP 案例 | Fixture | B 最後在線 | 操作者 | 公開結果 | 首讀 result／winner | 活躍席 |
| --- | --- | --- | --- | --- | --- | --- |
| BE-35 | Store 一手 | T0+29 秒 | A | 拒絕 | timeout／B | A、B |
| BE-35 等待列 | Store 一手 | T0+2 秒 | A | 拒絕 | in_progress／無 | A、B |
| BE-36 | Store 一手 | T0+29 秒 | B | 成功 | timeout／B | A |
| BE-37 | Store 一手 | T0+2 秒 | B | 成功 | resignation／A | A |
| BE-39 | Store 空盤 | T0 | A | 拒絕 | void／無 | A、B |

#### DB-08 離席門檻直接限制落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止尚未由同步或掃描評估離席時，落子忽略 5 秒門檻
- **前置條件**：Fixture「Store 一手」與環境「隔離與時間」，A 先手且最後在線 T0。三份獨立房況均由 B 在 T0+4 秒以原雜湊同步。首讀確認兩席時間及原有第1手。
- **輸入**：B 在 T0+4.999999、T0+5、T0+5.000001 秒各對獨立房況呼叫 play(R, B 雜湊, O21, 請求摘要, G, 2, 2, 各列時點)。到達各列時點後，play 是第一個寫入操作。
- **觀測通道**：play 的公開結果與返回後首個獨立連線的 savedGame(R)、members(R)。
- **預期輸出**：門檻前確認第2手欄2，首讀有第2手。到達或超過門檻時拒絕，首讀棋步只有第1手。
- **必須不變**：原棋局、先手、第1手欄1、in_progress、空勝方與兩席 lastSeenAt 不變。
- **預期 Red**：恰好 5 秒的首讀新增第2手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-24 對局成員離開只認輸一次

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止主動離房重送破壞已保存的認輸結果
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：小明以 {operationId: O20} 離開，首讀後重送。
- **觀測通道**：兩回應；首次回應後、重送前及重送後各讀 savedGame、members。
- **預期輸出**：兩次 200、原收據相同、room=null；第一次首讀 result=resignation，winner=小華，且活躍席位只剩小華。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；重送前後裁定與小華 lastSeenAt 相同。
- **預期 Red**：第一次首讀仍在下棋，或重送覆寫勝方。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### BE-25 5 秒正好暫停並拒絕在線玩家

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/moves
- **意圖**：防止把 5 秒離線門檻作成大於 5 秒
- **前置條件**：Fixture「已確認一手」；A 未再同步，後手 B 於 T0+4 秒同步。
- **輸入**：各獨立房況在 T0+4.999999、T0+5、T0+5.000001 秒，先由 B 送 {operationId: O21, gameId: G, turnNumber: 2, columnNumber: 2}。完成各房況的首讀後，B 才發無主體的同步。
- **觀測通道**：落子回應，返回後獨立 savedGame 首讀，再觀測 B 的同步回應。
- **預期輸出**：門檻前落子 200 且首讀確有第2手，後續同步 playing、A online。到達及越過門檻時落子 409 GAME_PAUSED，後續同步 paused、A away。
- **必須不變**：拒絕列維持第1手、原先手、in_progress、無勝方。
- **預期 Red**：在 5 秒正好仍接受第2手。
- **需求依據**：FR-005、FR-009、US2-2

#### BE-26 重啟同資料庫保有原席和棋步

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟後遺失棋局及原座位
- **前置條件**：Fixture「已確認一手」；A 自 T0 未同步，B 在 T0+28 秒同步。
- **輸入**：停止 HTTP 服務，以同 MySQL 重啟，T0+29 秒 A 用原憑證同步。
- **觀測通道**：重啟前參照與新服務第一個 A 同步回應
- **預期輸出**：200，room、youMemberId、game.id、棋盤與先手與原值相同，第1手欄1列1、moveCount=1、目前後手、下一手2、playing、in_progress、無勝方。
- **必須不變**：原房碼與兩席的顏色、名稱不變。
- **預期 Red**：回到新房、空盤或錯誤席位。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-27 一人到期後等另一人返回

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止一人到期時把仍可回來的離線對手提前裁成輸贏
- **前置條件**：Fixture「已確認一手」；A 最後 T0，B 最後 T0+2 秒，無其他同步。
- **輸入**：各獨立房況在 T0+30 秒先由 A 同步，首讀後 B 分別於 T0+31 秒與 T0+32 秒使用原憑證同步。
- **觀測通道**：兩個同步回應及各回應後 savedGame、members
- **預期輸出**：兩列 A 均得 200、paused、A expired、B away、canAct=false，無勝方。B 在 T0+31 秒得 200、finished、timeout、B 勝；在 T0+32 秒得 200、finished、void、無勝方。各終局首讀與回應相同，作廢列兩席時間仍為 T0、T0+2 秒。
- **必須不變**：初次同步後兩席 lastSeenAt 仍為 T0、T0+2 秒；棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：首次已有 B 勝，或 B 正好到自己期限仍獲勝。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-28 雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止雙方同於門檻到期仍分出勝方
- **前置條件**：Fixture「已確認一手」；雙方最後 T0。
- **輸入**：A 在 T0+30 秒及 T0+31 秒各以原身分同步。
- **觀測通道**：兩個回應及各回應後 savedGame、members
- **預期輸出**：兩次 200，狀態 finished、result=void、winnerMemberId=null、canAct=false，首次保存已為 void。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；兩席 lastSeenAt 不變。
- **預期 Red**：第一個回應顯示發出請求的一方獲勝。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-29 合法落子不確認在線

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST /api/online/rooms/{roomId}/moves、members
- **意圖**：防止落子延長行棋者的重連期限
- **前置條件**：Fixture「空盤對局」；兩席最後時間 T0。
- **輸入**：T0+4 秒先手送 {operationId: O22, gameId: G, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：HTTP 回應及於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：200、確認第1手，A 與 B 的 lastSeenAt 仍為 T0。
- **必須不變**：原房席與先手不變。
- **預期 Red**：200 且 A 的 lastSeenAt 變成 T0+4 秒。
- **需求依據**：FR-010、US2-4

#### BE-30 move 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止到期 A 的落子被當成仍有資格的操作
- **前置條件**：Fixture「已確認一手」採 B 為固定先手，由 B 下第1手欄1，A 為待走者。各列獨立，A 最後同步 T0，B 分別在 T0+29 秒或 T0+2 秒同步。
- **輸入**：T0+30 秒由 A 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}。
- **觀測通道**：首個 HTTP 回應，返回後立即以獨立連線讀 savedGame(R)、members(R)。首讀前不發其他請求。
- **預期輸出**：403 RECONNECT_EXPIRED；B 在線列首讀 timeout、勝方 B，B 尚可續局而離線列首讀 in_progress、無勝方。
- **必須不變**：原棋局識別、先手、唯一已確認棋步、兩席及其 lastSeenAt 保持原值。
- **預期 Red**：到期 A 得 200 或首讀顯示其操作副作用。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-31 move 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止在線 B 的落子越過應先完成的逾時勝負
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應，返回後立即以獨立連線讀 savedGame(R)、members(R)。首讀前不發其他請求。
- **預期輸出**：409 GAME_FINISHED，應已保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：回 200 且獨立首讀讀到第2手。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-32 move 在 30 秒時由可續局的離線席發出

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止可續局但離線的 B 以落子返回
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應，返回後立即以獨立連線讀 savedGame(R)、members(R)。首讀前不發其他請求。
- **預期輸出**：409 GAME_PAUSED；首讀 result=in_progress、winner=null。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：錯誤實作會把 B 的落子當成返回並增加第2手。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-33 sync 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止到期 A 的同步仍可續期
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應，返回後立即以獨立連線讀 savedGame(R)、members(R)。首讀前不發其他請求。
- **預期輸出**：200，finished、result=timeout，B 獲勝、A canAct=false。首讀的結果與回應一致。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：A 收到 canAct=true 或首讀 A 的時間變成 T0+30 秒。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-34 sync 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止在線 B 同步仍收到未裁定的快照
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應，返回後立即以獨立連線讀 savedGame(R)、members(R)。首讀前不發其他請求。
- **預期輸出**：200，finished、result=timeout，B 獲勝。首讀的結果與回應一致。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：B 收到 paused 或 game.result=in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-35 leave 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止到期 A 的離開被當成仍有資格的操作
- **前置條件**：Fixture「已確認一手」。各列獨立，A 最後同步 T0，B 分別在 T0+29 秒或 T0+2 秒同步。
- **輸入**：T0+30 秒由 A 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}。
- **觀測通道**：首個 HTTP 回應，返回後立即以獨立連線讀 savedGame(R)、members(R)。首讀前不發其他請求。
- **預期輸出**：403 RECONNECT_EXPIRED；B 在線列首讀 timeout、勝方 B，B 尚可續局而離線列首讀 in_progress、無勝方。
- **必須不變**：原棋局識別、先手、唯一已確認棋步、兩席及其 lastSeenAt 保持原值。
- **預期 Red**：到期 A 得 200 或首讀少了 A。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-36 leave 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止在線 B 離開時覆寫已生效的逾時裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應，返回後立即以獨立連線讀 savedGame(R)、members(R)。首讀前不發其他請求。
- **預期輸出**：200、room=null。首讀 result=timeout、勝方 B，members 恰為 A。
- **必須不變**：棋局識別、先手及已確認棋步保持原值；A 原席與 lastSeenAt=T0 不變。
- **預期 Red**：回 200 但首讀改為 resignation、A 勝，或仍讀到 B 在房。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-37 leave 在 30 秒時由可續局的離線席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止將 B 在期限內離開誤判為返回或拒絕
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應，返回後立即以獨立連線讀 savedGame(R)、members(R)。首讀前不發其他請求。
- **預期輸出**：200、room=null。首讀 result=resignation、勝方 A，members 恰為 A。
- **必須不變**：棋局識別、先手及已確認棋步保持原值；A 原席與 lastSeenAt=T0 不變。
- **預期 Red**：B 被拒絕，或回 200 卻首讀到 timeout、B 勝或 B 仍在房。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### BE-38 雙方到期的move不能產生新效果

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止雙方到期後仍新增棋步
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25, gameId: G, turnNumber: 1, columnNumber: 1}，之後不發同步。
- **觀測通道**：首個 HTTP 回應，返回後立即以獨立連線讀 savedGame(R)、members(R)。首讀前不發其他請求。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、winner=null。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：首讀多出第1手，或回應把命令當成有效落子。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-39 雙方到期的leave不能產生新效果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止雙方到期後仍因主動離開而釋位或認輸
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25}，之後不發同步。
- **觀測通道**：首個 HTTP 回應，返回後立即以獨立連線讀 savedGame(R)、members(R)。首讀前不發其他請求。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、winner=null。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：首讀少了 A 或裁定為 resignation。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-53 落子與離開競用同一個終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame、members
- **意圖**：防止第二個命令覆寫上一個已確認的終局
- **前置條件**：Fixture「六手待直連四」，時間 T0。兩種順序各用獨立房況。A 為當前玩家，B 仍具會員資格。
- **輸入**：A 送 moves {operationId: O90, gameId: G, turnNumber: 7, columnNumber: 1}，B 送 leave {operationId: O20}。先跑落子再離開，另一房況先跑離開再落子。各順序均等首個回應與獨立首讀完成才送第二個命令。
- **觀測通道**：每次 HTTP 回應後以獨立連線讀 savedGame(R)、members(R)，兩次讀取前均不發同步。
- **預期輸出**：落子先到時，首個 200 保存第7手欄1、connect_four、A 勝；B 離開回 200、room=null，僅剩 A，七手及連四裁定不變。離開先到時，首個 200、room=null，保存六手、resignation、A 勝且僅剩 A；A 落子回 409 GAME_FINISHED，首讀仍為原六手與認輸裁定。
- **必須不變**：先手、原棋局識別、原先六手和 A 的原席不變。第二命令後的裁定及勝方等於第一次首讀。
- **預期 Red**：連四後 B 離開使 result 變為 resignation，或 B 先離開後仍保存第7手。
- **需求依據**：FR-005、FR-006、FR-008、FR-015、FR-016

#### FE-08 斷線、原位返回和到期的雙頁流程

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／棋盤及等待重連
- **意圖**：防止頁面在暫離後遺失原席或顯示錯誤裁定
- **前置條件**：Fixture「瀏覽器空盤」，環境「隔離與時間」與「雙頁」。
- **輸入**：
  1. A 在欄1落第1手，保持兩頁原憑證。
  2. 隔離 A 的同步，B 的最後同步為 T0+4 秒，推時鐘到 T0+5 秒，B 保持同步並點欄2。
  3. 保持 B 前景並在 T0+28 秒同步，T0+29 秒讓原 A 頁恢復連線並重整。
  4. 獨立一局重走第1、2步，讓 A 持續隔離到 T0+30 秒，B 在 T0+29 秒同步後再於門檻同步。
- **觀測通道**：兩頁原房碼、座位、手數、回合及欄按鈕，觀察 B 的等待及勝方提示。
- **預期輸出**：
  1. 兩頁第1手落欄1列1，B 是當前玩家。
  2. B 顯示「等待重連」且無法點出第2手。
  3. A 回到原房與原位，兩頁保留第1手與 B 的原回合，B 可落子。
  4. B 顯示自己因對手重連逾時而獲勝，全部欄鎖定。
- **必須不變**：同一局的原席位、房碼與第1手落點在暫停及返回後保持相同。
- **預期 Red**：原頁重整後回到線上入口，無法取回原座位。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-09 原對手畫面顯示認輸勝利

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止主動離開後對手畫面仍能落子
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華的結果、棋盤與欄按鈕
- **預期輸出**：顯示「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**：空盤不變。
- **預期 Red**：小華畫面仍顯示可落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-10 驗證

#### BE-40 訊息按確認順序、跨服務保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息快照看似正確但重啟後順序或內容遺失
- **前置條件**：Fixture「已確認一手」，兩席最後在線 T0。先記錄落子成功快照的 revision。
- **輸入**：T0+1 秒 A 送 {operationId: O30, messageText: 你好}。確認成功後，T0+2 秒 B 送 {operationId: O31, messageText: 好棋}。T0+3 秒兩原憑證各 GET messages，以同資料庫重啟後在同一時點各再讀一次。
- **觀測通道**：兩 POST 收據及成功快照，各次 GET 回應。每次 POST 或 GET 後、下一操作前由獨立連線讀 savedGame(R)、members(R)。
- **預期輸出**：兩 POST 均 200，房間 revision 逐次嚴格增加。原席各次 GET 均 200，恰為 sequenceNumber 1 小明「你好」、2 小華「好棋」，senderMemberId 對應原會員，重啟後同序同文。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 與兩席 lastSeenAt 不變。
- **預期 Red**：重啟讀回的第2則排在第1則前，或發送／讀取後觀測到任一席的 lastSeenAt 變成該時刻。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-41 同一聊天操作重送只存一則

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息成功重送取得第二個序號
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：A 以同一 {operationId: O30, messageText: 好棋} 並行送兩次。
- **觀測通道**：兩回應與其後原身分唯讀 GET
- **預期輸出**：兩次 200，收據訊息序號同為1，GET 恰有 1 則小明的好棋。
- **必須不變**：第1手及原回合由成功快照保持。
- **預期 Red**：GET 出現兩則同文訊息。
- **需求依據**：FR-012、FR-016

#### BE-42 同房不同訊息並行仍有唯一順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止不同合法訊息並行分得同一序號
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：A 送 {operationId: O30, messageText: 先看這欄}，B 並行送 {operationId: O31, messageText: 收到}。
- **觀測通道**：兩收據與完成後雙方 GET
- **預期輸出**：兩次 200，各得不同序號；兩 GET 均按 1、2 升序，序號與原發送收據及發訊者配對。
- **必須不變**：第1手及原回合由成功快照保持。
- **預期 Red**：一則訊息遭覆蓋或兩收據序號相同。
- **需求依據**：FR-012、FR-016

#### BE-43 房外讀取被拒

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼持有人獲得聊天權限
- **前置條件**：Fixture「房內已有兩則」；C 只知道房碼和房 id。
- **輸入**：GET 以 C 的獨立憑證與指定 roomId，無主體。
- **觀測通道**：C 的 HTTP 回應，其後 A 的唯讀 GET
- **預期輸出**：C 回 403 ROOM_FORBIDDEN，整份回應不含房間快照、訊息、發訊者及會員資料。
- **必須不變**：A 的清單仍為第1則小明你好、第2則小華好棋。
- **預期 Red**：C 得 200 且收到任一原訊息。
- **需求依據**：FR-013、US3-2

#### BE-44 房外傳送被拒

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼持有人獲得聊天權限
- **前置條件**：Fixture「房內已有兩則」；C 只知道房碼和房 id。
- **輸入**：POST 以 C 的獨立憑證與指定 roomId，{operationId: O32, messageText: 打擾}。
- **觀測通道**：C 的 HTTP 回應，其後 A 的唯讀 GET
- **預期輸出**：C 回 403 ROOM_FORBIDDEN，整份回應不含房間快照、訊息、發訊者及會員資料。
- **必須不變**：A 的清單仍為第1則小明你好、第2則小華好棋。
- **預期 Red**：C 得 200 或 A 清單出現第3則「打擾」。
- **需求依據**：FR-013、US3-2

#### BE-45 純空白的內容

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天內容的純空白條件判斷錯誤
- **前置條件**：Fixture「房內已有兩則」；每個長度使用獨立房況。
- **輸入**：A 送 {operationId: O32, messageText: 兩個 ASCII 空格}。
- **觀測通道**：回應及 A 的唯讀 GET
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：原第1、2則的序號、暱稱與文字不變。總數恰為 2。
- **預期 Red**：回 200 且保存第3則。
- **需求依據**：FR-013、US3-2

#### BE-46 長度合規的內容

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天內容的長度合規條件判斷錯誤
- **前置條件**：Fixture「房內已有兩則」；每個長度使用獨立房況。
- **輸入**：A 送 {operationId: O32, messageText: 單碼位 😀 重複 99 或 100 次}。
- **觀測通道**：回應及 A 的唯讀 GET
- **預期輸出**：200，原文逐碼位相同並分配序號3。
- **必須不變**：原第1、2則的序號、暱稱與文字不變。
- **預期 Red**：100 個碼位因被算為 200 個 UTF-16 單位而遭拒。
- **需求依據**：FR-013、US3-2

#### BE-47 超出上限的內容

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天內容的超出上限條件判斷錯誤
- **前置條件**：Fixture「房內已有兩則」；每個長度使用獨立房況。
- **輸入**：A 送 {operationId: O32, messageText: 單碼位 😀 重複 101 次}。
- **觀測通道**：回應及 A 的唯讀 GET
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：原第1、2則的序號、暱稱與文字不變。總數恰為 2。
- **預期 Red**：回 200 且保存第3則。
- **需求依據**：FR-013、US3-2

#### BE-48 期限交會時到期席送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止有原會籍但已到期的 A 新增訊息
- **前置條件**：Fixture「房內已有兩則」。兩列獨立，A 最後在線 T0，B 分別在 T0+29 秒或 T0+2 秒同步。目標 T0+30 秒。
- **輸入**：A 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 HTTP 回應後立即以獨立連線讀 savedGame(R)、members(R)，完成首讀後才以原席 B 憑證 GET messages（無主體）。GET 依合約僅需仍有會籍。
- **預期輸出**：兩列均為 403 RECONNECT_EXPIRED，GET 恰為原2則。B 在線列首讀 timeout、勝方 B；B 尚可續局而離線列首讀 in_progress、無勝方。
- **必須不變**：兩席及其 lastSeenAt、原棋局識別、先手與已確認棋步維持原值；原前兩則的作者、序號及文字不變。
- **預期 Red**：到期 A 的訊息取得成功或成為第3則。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-49 期限交會時在線席送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止在線 B 發訊息的成功快照漏掉應有的逾時裁定
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+29 秒，目標 T0+30 秒。
- **輸入**：B 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 HTTP 回應後立即以獨立連線讀 savedGame(R)、members(R)，完成首讀後才以原席 B 憑證 GET messages（無主體）。GET 依合約僅需仍有會籍。
- **預期輸出**：200，房間快照為 finished、timeout、B 勝，首讀同裁定。GET 恰有3則，末筆 seq=3、senderMemberId=B、暱稱小華、原文「仍在嗎」。
- **必須不變**：兩席及其 lastSeenAt、原棋局識別、先手與已確認棋步維持原值；原前兩則的作者、序號及文字不變。
- **預期 Red**：回應成功但快照仍 in_progress，或末筆未保存。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-50 期限交會時可續局離線席送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止發訊息把可續局但離線的 B 當成已返回
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+2 秒，目標 T0+30 秒。
- **輸入**：B 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 HTTP 回應後立即以獨立連線讀 savedGame(R)、members(R)，完成首讀後才以原席 B 憑證 GET messages（無主體）。GET 依合約僅需仍有會籍。
- **預期輸出**：200，回應 room.status=paused、A expired、B away；首讀 in_progress、無勝方。GET 恰有3則，末筆 seq=3、senderMemberId=B、暱稱小華、原文「仍在嗎」。
- **必須不變**：兩席及其 lastSeenAt、原棋局識別、先手與已確認棋步維持原值；原前兩則的作者、序號及文字不變。
- **預期 Red**：快照顯示 B online 或 timeout、B 勝，或首讀 B 的時間被更新。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-51 期限交會時雙方均到期送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止雙席均到期時仍接受發訊息
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+0 秒，目標 T0+30 秒。
- **輸入**：A 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 HTTP 回應後立即以獨立連線讀 savedGame(R)、members(R)，完成首讀後才以原席 B 憑證 GET messages（無主體）。GET 依合約僅需仍有會籍。
- **預期輸出**：403 RECONNECT_EXPIRED，訊息總數仍2。 已保存 result=void、無勝方。
- **必須不變**：兩席及其 lastSeenAt、原棋局識別、先手與已確認棋步維持原值；原前兩則的作者、序號及文字不變。
- **預期 Red**：到期雙席之下發訊息獲准或 GET 出現第3則。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-52 同一終局與訊息跨重啟讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／POST /api/online/rooms/{roomId}/sync、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止恢復同房只讀回棋步或訊息其中一項
- **前置條件**：Fixture「房內已有兩則」；在 T0 補完欄序 2、1、2、1、2、1 至七手，由先手 A 獲勝。
- **輸入**：同 MySQL 重啟，T0+1 秒原 A 同步後讀 GET。
- **觀測通道**：重啟前的最後落子回應、重啟後同步與 GET
- **預期輸出**：仍是原 room、member、game，七手、欄1有4顆 A 棋，result=connect_four、勝方 A、無下一手；兩則原文、作者與順序相同。
- **必須不變**：原房碼、席色、盤及結果不變。
- **預期 Red**：有盤但找不到舊訊息，或訊息齊全但終局變 in_progress。
- **需求依據**：FR-011、FR-012、FR-015

#### FE-10 三頁交換訊息、驗證房外限制及重整

- **類型**：Acceptance Journey
- **介面／seam**：F2、F4、B4／聊天與原頁返回
- **意圖**：防止房內訊息不能按原順序跨頁及重整取回
- **前置條件**：Fixture「瀏覽器空盤」與環境「雙頁」，A 在 T0 先下欄1，記錄兩頁原房碼、座位及已確認手數。小美使用第三個獨立頁面。業務時間保持 T0，原頁重整發生在重連期限內。
- **輸入**：
  1. 小明的聊天輸入區送「你好」，等小華讀到。
  2. 小華送「好棋」。
  3. 小美獨立頁在僅知房碼及房 id 下讀取該房訊息。
  4. 小明原分頁重整，回到聊天室。
- **觀測通道**：A、B 的房碼、座位、手數、棋盤、輪替及聊天清單；小美頁的確切 GET 回應。
- **預期輸出**：
  1. 兩房內頁列出小明的「你好」。
  2. 兩頁清單依序是小明「你好」、小華「好棋」。
  3. 小美收到 403 ROOM_FORBIDDEN 且訊息數為 0。
  4. 小明重整後回同一房碼及原座位，欄1列1仍是第1手，已確認手數為1且輪到小華，兩頁清單仍為原有兩則的作者、內容及順序。
- **必須不變**：第1手在欄1列1，輪到小華，聊天室操作期間保持。
- **預期 Red**：小明重整後順序顛倒，或小美收到一則房內訊息。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-11 聊天標記以文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止聊天標記被當成畫面指令
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：A 在聊天區傳送 `<b>將軍</b>`。
- **觀測通道**：B 聊天清單的文字與元素
- **預期輸出**：字面顯示 `<b>將軍</b>`，該訊息只有字元文本，沒有由內容建立的粗體元素。
- **必須不變**：原盤與回合不變。
- **預期 Red**：B 只看到被格式化的將軍。
- **需求依據**：FR-014、US3-3

#### FE-12 聊天驗證顯示「請輸入訊息」

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止拒絕訊息時沒有對應提示
- **前置條件**：Fixture「瀏覽器有兩則」。
- **輸入**：A 輸入兩個空格並送出。
- **觀測通道**：原清單、輸入內容與錯誤區
- **預期輸出**：顯示「請輸入訊息」。
- **必須不變**：草稿仍是原輸入，清單保持原兩則及順序。
- **預期 Red**：未顯示錯誤或清掉原草稿。
- **需求依據**：FR-013、US3-2

#### FE-13 聊天驗證顯示「訊息最多 100 字」

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止拒絕訊息時沒有對應提示
- **前置條件**：Fixture「瀏覽器有兩則」。
- **輸入**：A 輸入101 個「好」並送出。
- **觀測通道**：原清單、輸入內容與錯誤區
- **預期輸出**：顯示「訊息最多 100 字」。
- **必須不變**：草稿仍是原輸入，清單保持原兩則及順序。
- **預期 Red**：未顯示錯誤或清掉原草稿。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁從成功確認至對手看到該手及新回合 ≤2 秒 | Acceptance Journey 逐手斷言 | FE-01 | 固定數值門檻可直接斷言，沒有統計比例要求 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03、BE-04、BE-09、FE-06、FE-07 |
| FR-003 | US1 | DB-02、BE-05、FE-01 |
| FR-004 | US1 | BE-10、BE-11、BE-23、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-02、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-22、FE-01、DB-06、DB-08、BE-25、BE-30、BE-31、BE-32、BE-53 |
| FR-006 | US1、US2 | BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01、BE-53 |
| FR-007 | US1 | BE-08、BE-09、FE-07 |
| FR-008 | US2 | DB-07、BE-24、BE-37、BE-53、FE-09 |
| FR-009 | US2 | DB-03、DB-08、BE-25、FE-08 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、BE-24、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、FE-08、BE-40、BE-48、BE-49、BE-50、BE-51 |
| FR-011 | US1、US2、US3 | BE-06、DB-03、BE-26、FE-08、BE-52、FE-10 |
| FR-012 | US3 | BE-40、BE-41、BE-42、BE-48、BE-49、BE-50、BE-51、BE-52、FE-10 |
| FR-013 | US3 | BE-43、BE-44、BE-45、BE-46、BE-47、FE-10、FE-12、FE-13 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-01、BE-23、DB-03、DB-04、DB-05、DB-06、DB-07、BE-26、BE-27、BE-28、BE-53、FE-08、BE-40、BE-48、BE-49、BE-50、BE-51、BE-52、FE-10 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-05、BE-06、BE-07、BE-11、BE-22、DB-04、DB-05、DB-06、DB-07、BE-24、BE-28、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-53、BE-41、BE-42、BE-48、BE-49、BE-50、BE-51 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-11 |
| SC-004 | US3 | FE-10 |
| SC-005 | US3 | FE-10 |

- FR-014、FR-017、FR-018、NFR-001、SC-002 由前端驗證。斷言是純文字 DOM、既有模式、視覺樣式或雙頁畫面延遲。
- FR-016、SC-003 由後端驗證。斷言直接比對原收據、交易及持久結果。FE-01 和各前端旅程涵蓋使用者可見的操作與一致畫面。
- SC-004、SC-005 由 FE-10 驗證完整情境。BE-26、BE-40、BE-43、BE-44、BE-52 分別提供座位與盤面重啟、訊息持久性和房外權限的後端證據。
- 期限裁定的覆蓋範圍依下節列出的公開觀測與控制限制。

## 風險與未涵蓋

- 參考提供公開宣告、唯讀查詢摘錄與 online context 測試安排。命令的實際權限、交易、HTTP、排程及前端接線待執行驗證。
- online context 每 1 秒的排程在業務時鐘凍結時仍可能執行。HTTP 期間缺少已證實的排程停用、單步或獨立寫入來源證據。BE-25、BE-27～28、BE-30～39、BE-48～51 以首回應及獨立首讀驗整合結果，HTTP 內的命令保存歸因仍未證明。DB-03～08 提供相應公開 Store 的獨立交易證據。BE-48～51 缺少可獨立安排同一原席發訊息、配置序號、保存訊息和期限裁定的公開入口，故無獨立的發訊息裁定歸因證據。
- savedGame、moves、members 可以見證已提交棋步、結果、勝方及活動席時間。它們無法唯讀取得已提交的 paused、已離開者的在線紀錄、收據或終局寫入歷程。DB-05、BE-27、BE-50 的快照可驗等待語意；DB-06～07、BE-30、BE-32、BE-35、BE-48 在等待列可驗拒絕及未出現終局。這些結果不足以證明在命令返回前已獨立提交 paused；所缺為可讀取已提交房間狀態且不做重新評估的公開介面。DB-04 亦無法獨立證明掃描保存了等待狀態。
- plan.md B3 的掃描／同步失敗回滾與補做尚缺可控部分寫入失敗點及跨層提交觀測。各回應後的首讀、重送、並行請求與重啟可驗可見一致性，無法證明每個中斷點的原子性與寫入歷程。BE-53 比較兩種可重現的完成順序；重疊時取得房鎖的確切先後缺少獨立見證。
- 參考目前無正式 UI selector、既有電腦走棋的確切策略或已接線的 test:e2e 腳本。畫面以 UI 規劃的文字及可操作效果觀測，延遲在 NFR-001 指定環境量測。
- 暫停的下手欄位依合約可保留。各案例比較暫停狀態、欄停用及原回合回復。若兩個拒絕理由同時成立，依合約可確認的分支和外顯結果斷言。
