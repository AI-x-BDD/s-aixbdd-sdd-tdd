# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：spec.md、plan.md 的「系統介面盤點」、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml 與 ui/plan.md。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史清單。依 spec.md Out of Scope 排除，首版不提供。
  - FR、NFR、SC 均有案例。證據限制見「風險與未涵蓋」。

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
| OnlineRoomStore.registerRoom、joinRoom、ready、play、sync、leave、assessRooms；獨立連線 members、moves、savedGame | D1、D2、D3、B3 | US1、US2 | 提交後丟資料、棋步或裁定重複、在線時間被改寫 | HTTP 認證、狀態映射與畫面；savedGame 無 room.status，members 只回活躍席 |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1 | US1 | 房碼及席位分配、準備、重送與競態 | 前端錯誤呈現 |
| POST /api/online/rooms/{roomId}/moves | B2 | US1、US2 | 重力、行棋資格、終局、棋步重複 | 畫面及同步速度 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | US1、US2、US3 | 原位回房、離開認輸與逾時裁定的回應 | 同步可寫，無法當獨立唯讀見證；排程歸因 |
| POST 與 GET /api/online/rooms/{roomId}/messages | B4、D4 | US3 | 讀寫身分、內容、順序、重送及重啟 | DOM 是否使用純文字，參考無獨立聊天 Store 入口 |
| 模式選單、建房入房、準備、欄按鈕 | F1、F2 | US1 | 雙頁回合、色彩、舊快照、同步延遲 | 繞過畫面的並行交易 |
| 斷線提示、原分頁重整、離開及終局畫面 | F3 | US2 | 盤面鎖定、原位恢復、視覺裁定 | 服務內首次寫入者 |
| 聊天輸入區、作者及清單文字 | F4 | US3 | 錯誤回饋、標記渲染、重整排序 | 聊天與逾時裁定的交易範圍 |

| 公開候選與干擾依據 | 保留的行為與選用 |
| --- | --- |
| moves：前景 F2 欄按鈕僅在可行棋時能送件；HTTP、Service.play 與 Store.play 能以原席提交。領域 play 只更新領域物件，addMove 只寫棋步。5 秒時 sync／評估可先暫停；30 秒時其他命令、sync 與評估可先保存終局。 | BE-25、BE-30–31、BE-37、BE-52 保留 REST 結果。DB-06 保留到期行棋者／在線行棋者／雙到期三個獨立前提；DB-07 比較 5 秒前、整點、越界及 A 到期而 B 仍離線時的行棋，皆由隔離 Store 首讀判定。 |
| sync：F3 原頁重整、HTTP、Service.sync、Store.sync 可確認原席返回；領域 checkIn 只算領域結果，並無保存。其他期限命令及評估可先保存已到期的勝負或作廢。處於暫離的 B 須以同步返回，評估無法替 B 確認在線。 | BE-26–28、BE-32–33、FE-08 保留原身分、重啟、回應及畫面。DB-03 驗證期限前回房續期，DB-08 以到期 A 分別同步在線／離線仍可回來／雙到期三種局面；DB-09 分別由在線 B 及仍可回來的 B 同步。須先讀到命令回應及保存狀態，才允許下一個同步推進局況。 |
| leave：可用時的 F3 離房、HTTP、Service.leave、Store.leave 可原席離開。領域 resign/finish 不釋出席位。B 在線時評估、sync 或其他受期限約束的命令可先存 timeout；B 離線時它們不能代 B 釋席及提交 resignation，B 的額外同步卻可改資格及裁定。 | DB-10 以 A 原雜湊分別驗證對手在線、仍離線或雙到期，DB-11 驗證在線 B 離房。BE-36 的 HTTP 首讀足以查獨立的認輸及釋席，保留原案和 BE-24、BE-34–35、BE-38、BE-53、FE-09 的跨層保護。 |
| 定時評估：排程適配器呼叫 Service.assessRooms；Store.assessRooms(Clock) 可獨立指定時鐘，無玩家憑證及續期。領域 evaluate 只有計算；受期限影響的 REST 命令可先寫裁定，但另有玩家授權及自身效果。 | 隔離 DB-04 單一到期、DB-05 同時／依序到期、DB-12 既有終局，直接執行評估並唯讀首觀。週期觸發與 5 秒等待的保存狀態另見風險。 |
| 訊息 POST：F4 僅能由可送出的頁面操作；HTTP 是唯一可確認的送訊及保存收據入口。GET messages 只讀清單，savedGame/members 只讀保存。定時評估、sync、moves、leave 可先寫裁定或等待，B 同步也可先返回。 | BE-47 到期 A、BE-48 在線 B、BE-49 仍離線的合資格 B、BE-50 雙到期、BE-54 到期 A 且 B 仍可返回，各保留原角色、時間、授權、訊息收據及首讀。先獨立讀已存裁定及時間才 GET，排除 GET 掩蓋裁定差異。B4 無已知獨立可寫 Store/Service，保留 HTTP 及下列歸因限制。 |
| BE-11、BE-39、BE-55、FE-02：同身分的新同步能改寫在線、更新畫面；GET 只應讀自己的訊息清單。 | 確認第2手後才重送第1手，分別比原收據及新快照；POST 與 GET 各在可量到時間變化的時點唯讀；舊回應交付後先取樣，後續輪詢回應暫扣。 |

Service 公開簽名可確認以 Authorization 辨識角色，但參考的建構宣告不完整，無獨立執行、交易接線或關閉背景評估的證據。Store 隔離案沿用同角色的憑證雜湊、可達狀態、業務動作與交易保存效果；原 HTTP／UI 案繼續驗傳輸、接線、真實授權、錯誤映射及畫面。依據為 research.md §3–4、OpenAPI 全域及各操作、D1–D4、OnlineRoomStore、OnlineRoomService、OnlineRoom、OnlinePresenceScheduler、OnlineTestEnvironment 的參考摘錄。

公開宣告、查詢摘錄及控制依據見 research.md §3–4 與 reference/connect-four/backend。各 seam 需待實作與接線，在首次引用它的案例才驗證可用。

## 測試資料與環境

### 環境

- **隔離與時間**：每個案例與資料列使用全新 MySQL 8.4 Testcontainers 的 connect_four_test，先以 Flyway 遷移。重啟僅停服務，保留同庫。T0 為 2026-12-13T00:00:00Z，只有案例列出偏移才移動業務 Clock。需要隔離的 Store 案例先關閉用於安排前提的 HTTP context，確認停止且同庫仍可連線後才推進到目標時間。關閉前可在各案指定的未到期時點建立前提。隔離執行只留目標的公開 Store 命令；無 HTTP、瀏覽器輪詢、排程或其他寫入者。先用獨立連線讀保存基準；目標完成或回覆業務拒絕後立刻用獨立連線讀 savedGame、members 或 moves，再容許任何後續命令。HTTP 組也排除額外請求，但 context 內的排程仍可能執行。依 research.md §3–4 與 OnlineTestEnvironment。
- **雙頁**：Playwright Chromium，A、B、C 各獨立 BrowserContext，Vite 同源接真 HTTP 及 MySQL，測試埠 5194、8194。每案重開頁面及 DB。同步效能使用正常連線與前景頁、無額外網路延遲，從成功回應到對手畫面以同一單調時間軸量測。
- **先手**：預設先手小明。抽籤另一分支固定小華。欄由左 1 起，列從底 1 起，HTTP board 由頂列開始。與方向、和局及滿盤連四有關的序列已逐手檢核。
- **身分與操作**：A、B、C 是各頁獨立生成的憑證，對應小明、小華、小美。HTTP 為 Authorization Bearer；Store 使用相應雜湊及正規化請求摘要。O<n> 表示尾數對應標號的測試 UUID，例如 O1 為 00000000-0000-4000-8000-000000000001。重送沿用原值。R、G、房碼及會員識別取自成功回應，唯 Store 初建的 R、M 由測試給定不同 UUID。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席房 | 小明與 K7M4PX | 以 DB 首案的測試 UUID、A 雜湊及 T0 呼叫 registerRoom | US1 DB-01 之後 |
| 單席等候房 | 小明是唯一席位 | A 送 POST /api/online/rooms {operationId: O1, nickname: 小明} | US1 BE-01 之後 |
| 雙席等候房 | 小明、小華各一席 | 用「單席等候房」，B 送 POST /api/online/rooms/join {operationId: O2, code: 房碼, nickname: 小華} | US1 BE-02 之後 |
| 空盤對局 | 雙方已準備，空 6×7 盤 | 用「雙席等候房」，A、B 依序 POST /api/online/rooms/{roomId}/ready {operationId: O4} 與 {operationId: O5} | US1 BE-05 之後 |
| 已確認一手 | 欄1列1為先手，後手待下第2手 | 用「空盤對局」，先手 POST /api/online/rooms/{roomId}/moves {operationId: O8, gameId: G, turnNumber: 1, columnNumber: 1} | US1 BE-10 之後 |
| B 已同步的一手棋局 | 第一手欄1；A 未再同步 | 用「已確認一手」；若案例指定 B 先手，使用先手來源固定 B，第一手改由 B 提交。只由 B 於案例指定的 T0+2、+4、+28 或 +29 秒，用 B 原憑證送無主體 POST /api/online/rooms/{roomId}/sync，回應後以 members 確認 A 最後在線為 T0、B 為指定時點 | US1 BE-23 之後 |
| 滿三欄 | 欄3六顆交替 | 用「空盤對局」，依序同欄3由雙方合法送第1至6手，操作 ID O8 至 O13 | US1 BE-10 之後 |
| 七手終局 | 先手直連四 | 用「空盤對局」，透過 moves 按手數選欄1、2、1、2、1、2、1，操作 ID O8 至 O14 | US1 BE-16 之後 |
| 瀏覽器雙席等候房 | 小明及小華各一頁 | A 選線上雙人、暱稱小明、建立房間；B 選線上雙人、暱稱小華、填 A 顯示的房碼、加入房間 | US1 FE-01 之後 |
| 瀏覽器空盤 | 兩頁開同一局空盤 | 用「瀏覽器雙席等候房」，依次按 A、B 的「準備」 | US1 FE-01 之後 |
| 房內已有兩則 | 第1手欄1；小明你好、小華好棋 | 用「已確認一手」，依次 POST /api/online/rooms/{roomId}/messages，A {operationId: O30, messageText: 你好}、B {operationId: O31, messageText: 好棋} | US3 BE-39 之後 |
| B 已同步且已有兩則訊息 | 第一手及原兩則；A 最後在線 T0 | 用「房內已有兩則」，只由 B 於案例指定的 T0+2 或 +29 秒用 B 原憑證送無主體 POST /api/online/rooms/{roomId}/sync，回應後以 members 確認 A 最後在線為 T0、B 為指定時點 | US3 BE-39 之後 |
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

- **等於、相同、保持**比對列出的欄位。盤逐格比較，棋步按手數，成員依身分，收據比較列出的原資料；保存終局比對 result、winner，保存棋步比對手數與欄號，落點列、座位顏色及回合另比對列明的快照。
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
- **觀測通道**：兩次回應及完成後的 members；等候狀態取成功回應的 room.status。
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
- **預期輸出**：第一回應僅小明 ready、game=null。小華兩回應 200，原收據一致，同一 game.id、6×7 空盤、moveCount=0、turnNumber=1，firstMemberId 與 currentMemberId 均為該資料列指定席位。獨立 savedGame 首讀同 ID、指定先手、零棋步、in_progress、winner=null；members 為兩席皆 ready。
- **必須不變**：暱稱與席位不變。
- **預期 Red**：小華重送回另一個 game.id，或回應有空盤而 savedGame 首讀為空。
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
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，盤只有先手席色在欄1列1，lastMove 對應手數1、欄1、列1。moveCount=1、turnNumber=2、currentMemberId=後手，保存棋步只有第1手欄1。
- **必須不變**：先手、會員與 in_progress 結果不變。
- **預期 Red**：棋子出現在頂列，或目前玩家仍是先手。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-11 同手同時重送只落一子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止重送落子額外加一手
- **前置條件**：Fixture「空盤對局」
- **輸入**：先手並行兩次送 {operationId: O8, gameId: G, turnNumber: 1, columnNumber: 7}。兩回應後先讀保存狀態，再由後手送 {operationId: O9, gameId: G, turnNumber: 2, columnNumber: 6}；第2手成功後，先手重送原 O8。
- **觀測通道**：兩次 O8 回應及獨立讀 savedGame；O9 回應、最後 O8 回應及其後的獨立 savedGame 首讀。
- **預期輸出**：三次 O8 皆 200 且同一原收據。兩初次回應均一手、turnNumber=2、後手可動，首讀保存恰為第1手欄7。最後 O8 的 room 有兩手，欄7列1先手與欄6列1後手，turnNumber=3、先手可動，最後保存恰為同兩手。
- **必須不變**：同一棋局、先手及 in_progress 結果保持。第2手成功後的棋盤、回合和棋步保持。
- **預期 Red**：並行重送多落一子，或第2手後重送回 moveCount=1 的舊房間快照。
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-12 錯誤玩家不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止錯誤玩家的請求存成有效棋步
- **前置條件**：Fixture「空盤對局」；時間仍 T0。
- **輸入**：後手送 {operationId: O40, gameId: G, turnNumber: 1, columnNumber: 2}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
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
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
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
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-15 越界欄不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止越界欄號的請求存成有效棋步
- **前置條件**：Fixture「空盤對局」；時間仍 T0。
- **輸入**：先手送 {operationId: O40, gameId: G, turnNumber: 1, columnNumber: 0 或 8，各自從同一前提建立獨立房況}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-16 直連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止直連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 1、2、1、2、1、2 逐手送合法落子，前綴無終局。
- **輸入**：第 7 手由先手送 {operationId: O90, gameId: G, turnNumber: 7, columnNumber: 1}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄1列4第7手。status=finished、result=connect_four、winnerMemberId=先手；currentMemberId、turnNumber 均為 null，保存結果等於回應。 savedGame 保有 7 手，最後一筆是第 7 手欄1。
- **必須不變**：既有 6 手的棋步及席色不變。
- **預期 Red**：首讀結果為 in_progress，或回應顯示終局但首讀缺第 7 手。
- **需求依據**：FR-006、US1-6、SC-001

#### BE-17 橫連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止橫連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 1、1、2、2、3、3 逐手送合法落子，前綴無終局。
- **輸入**：第 7 手由先手送 {operationId: O90, gameId: G, turnNumber: 7, columnNumber: 4}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄4列1第7手。status=finished、result=connect_four、winnerMemberId=先手；currentMemberId、turnNumber 均為 null，保存結果等於回應。 savedGame 保有 7 手，最後一筆是第 7 手欄4。
- **必須不變**：既有 6 手的棋步及席色不變。
- **預期 Red**：首讀結果為 in_progress，或回應顯示終局但首讀缺第 7 手。
- **需求依據**：FR-006、US1-6

#### BE-18 右上斜連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止右上斜連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 4、4、5、3、7、6、6、1、5、7、4、5、6、4、2 逐手送合法落子，前綴無終局。
- **輸入**：第 16 手由後手送 {operationId: O90, gameId: G, turnNumber: 16, columnNumber: 6}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄6列4第16手。status=finished、result=connect_four、winnerMemberId=後手；currentMemberId、turnNumber 均為 null，保存結果等於回應。 savedGame 保有 16 手，最後一筆是第 16 手欄6。
- **必須不變**：既有 15 手的棋步及席色不變。
- **預期 Red**：首讀結果為 in_progress，或回應顯示終局但首讀缺第 16 手。
- **需求依據**：FR-006、US1-6

#### BE-19 右下斜連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止右下斜連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 6、7、2、5、2、6、5、4、6、5、2、5、4、7、4 逐手送合法落子，前綴無終局。
- **輸入**：第 16 手由後手送 {operationId: O90, gameId: G, turnNumber: 16, columnNumber: 4}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄4列4第16手。status=finished、result=connect_four、winnerMemberId=後手；currentMemberId、turnNumber 均為 null，保存結果等於回應。 savedGame 保有 16 手，最後一筆是第 16 手欄4。
- **必須不變**：既有 15 手的棋步及席色不變。
- **預期 Red**：首讀結果為 in_progress，或回應顯示終局但首讀缺第 16 手。
- **需求依據**：FR-006、US1-6

#### BE-20 滿盤和局裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤和局被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 3、6、1、2、3、7、6、5、3、5、1、6、2、3、3、2、4、4、4、5、3、6、2、6、1、1、6、2、5、7、2、7、5、5、7、4、4、4、7、7、1 逐手送合法落子，前綴無終局。
- **輸入**：第 42 手由後手送 {operationId: O90, gameId: G, turnNumber: 42, columnNumber: 1}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄1列6第42手。status=finished、result=draw、winnerMemberId=null；currentMemberId、turnNumber 均為 null，保存結果等於回應。 savedGame 保有 42 手，最後一筆是第 42 手欄1。
- **必須不變**：既有 41 手的棋步及席色不變。
- **預期 Red**：首讀結果為 in_progress，或回應顯示終局但首讀缺第 42 手。
- **需求依據**：FR-006、US1-6

#### BE-21 滿盤連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 5、6、6、3、7、5、7、6、2、4、5、7、2、3、3、1、1、2、1、3、5、6、1、1、1、6、7、2、2、3、7、3、6、2、5、7、4、5、4、4、4 逐手送合法落子，前綴無終局。
- **輸入**：第 42 手由後手送 {operationId: O90, gameId: G, turnNumber: 42, columnNumber: 4}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄4列6第42手。status=finished、result=connect_four、winnerMemberId=後手；currentMemberId、turnNumber 均為 null，保存結果等於回應。 savedGame 保有 42 手，最後一筆是第 42 手欄4。
- **必須不變**：既有 41 手的棋步及席色不變。
- **預期 Red**：首讀結果為 draw，或回應顯示終局但首讀缺第 42 手。
- **需求依據**：FR-006、US1-6

#### BE-22 終局後拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局後再落一子
- **前置條件**：Fixture「七手終局」
- **輸入**：後手以 {operationId: O91, gameId: G, turnNumber: 8, columnNumber: 2} 送出。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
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
- **輸入**：向 B 交付先前保留的同房較低 revision 回應。從確認新版到交付後首次畫面取樣，暫扣其他後續同步回應；首讀以後才恢復交付。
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
- **觀測通道**：小美表單及可用的房內畫面
- **預期輸出**：小美仍在表單，顯示「房間已滿」。
- **必須不變**：兩原席位及房碼不變。
- **預期 Red**：小美入房或表單沒有原因。
- **需求依據**：FR-002、US1-2

#### FE-07 第三人看到房碼失效

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止加入被拒時沒有原因
- **前置條件**：環境「隔離與時間」無房；環境「雙頁」增第三獨立頁。
- **輸入**：小美選「線上雙人」，填暱稱小美、NONE22，按「加入房間」。
- **觀測通道**：小美表單及可用的房內畫面
- **預期輸出**：小美仍在表單，顯示「找不到房間，或房碼已失效」。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：小美入房或表單沒有原因。
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-08 驗證

#### DB-03 Store 同步保存本人在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止讀取並返回時沒有保存本人在線時間
- **前置條件**：Fixture「已確認一手」；先手 A 在 T0+28 秒用原憑證同步，後手 B 仍最後在線於 T0。關閉 HTTP context 後才繼續推進時間。
- **輸入**：以後手 B 的原雜湊呼叫 sync(R, B 雜湊, T0+29.999999 秒的 Clock) 一次。
- **觀測通道**：同步回傳，隨即 於獨立連線讀 `OnlineRoomStore.members(roomId)`；操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：同步回傳 playing；後手 lastSeenAt 等於 T0+29.999999 秒。
- **必須不變**：先手的 lastSeenAt 恰為 T0+28 秒，棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：回傳 playing 但後手讀回仍是 T0。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-3

#### DB-04 定時評估自行保存逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止定時掃描漏存已到期結果
- **前置條件**：Fixture「B 已同步的一手棋局」，B 在 T0+29 秒同步；確認保存仍為 in_progress，關閉 HTTP context 後才推進至目標時點。
- **輸入**：在 T0+30 秒呼叫 assessRooms(Clock) 一次。
- **觀測通道**：操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：savedGame 的 result=timeout，winner 為 B。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；A、B 的 lastSeenAt 不變。
- **預期 Red**：savedGame 仍為 in_progress，直到另一次同步才裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-05 定時評估保存雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.assessRooms、savedGame、members
- **意圖**：防止定時評估在兩席均到期時漏存作廢
- **前置條件**：各列新庫。甲用「空盤對局」且兩席最後在線 T0；乙用「B 已同步的一手棋局」，B 最後在線 T0+2 秒。關閉 HTTP context，確認保存仍 in_progress、無勝方。
- **輸入**：甲於 T0+30 秒呼叫 assessRooms(Clock) 一次；乙在 T0+30 秒評估並保存首讀，再於 T0+32 秒評估並保存首讀。
- **觀測通道**：指定 Store 操作返回或業務拒絕後，立即在獨立連線以 savedGame(R)、members(R) 首讀；期間無其他請求與背景寫入。
- **預期輸出**：甲首讀 void、winner=null；乙首讀依序為 in_progress、winner=null 及 void、winner=null。
- **必須不變**：棋局識別、先手、既有棋步、原兩席及其最後在線時間保持各列原值。
- **預期 Red**：甲或乙最終讀到 in_progress，或乙首讀提前有勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 落子命令在到期終局時先保存裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play、savedGame、members
- **意圖**：防止本應拒絕的落子漏存應有終局
- **前置條件**：Fixture「B 已同步的一手棋局」；按各列使用指定時點建立，關閉 HTTP context，確認 savedGame 為 in_progress、winner=null，才推進到目標時間。每列新庫。 甲指定 B 先手，B 最後在線 T0+29 秒；乙指定 A 先手，B 最後在線 T0+29 秒；丙改用空盤對局，兩席最後在線 T0，A 先手。
- **輸入**：在 T0+30 秒呼叫 play(R, 原操作者雜湊, O23, 所列請求摘要, G, 手數, 欄, 該時刻)：甲由 A 送第2手欄2；乙由 B 送第2手欄2；丙由 A 送第1手欄1。
- **觀測通道**：指定 Store 操作返回或業務拒絕後，立即在獨立連線以 savedGame(R)、members(R) 首讀；期間無其他請求與背景寫入。
- **預期輸出**：各列均無落子確認。甲、乙首讀 timeout、B 勝；丙首讀 void、winner=null。業務拒絕使用公開 Store 所提供的回傳或拒絕，例外須區分業務拒絕與連線／交易故障。
- **必須不變**：棋局識別、先手、既有棋步、原兩席及其最後在線時間保持各列原值。
- **預期 Red**：回報拒絕後獨立首讀仍 in_progress，或多了目標棋步。
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-07 落子在暫離門檻不得增加棋步

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play、savedGame、members
- **意圖**：防止落子只信任先前保存的可行棋狀態
- **前置條件**：Fixture「B 已同步的一手棋局」；按各列使用指定時點建立，關閉 HTTP context，確認 savedGame 為 in_progress、winner=null，才推進到目標時間。每列新庫。 先手 A 已落第1手，後手 B 待走；甲至丙 B 最後在線 T0+4 秒，丁 B 為 T0+2 秒。
- **輸入**：B 以原雜湊呼叫 play(R, B 雜湊, O21, 原請求摘要, G, 2, 2, 指定時刻)，甲至丁時刻依序為 T0+4.999999、+5、+5.000001、+30 秒。
- **觀測通道**：指定 Store 操作返回或業務拒絕後，立即在獨立連線以 savedGame(R)、members(R) 首讀；期間無其他請求與背景寫入。
- **預期輸出**：甲成功且保存第2手欄2。乙丙丁均無落子確認，保存恰為原第1手，in_progress、winner=null。依 Store 公開回傳或業務拒絕判定；連線／交易故障算失敗。
- **必須不變**：棋局識別、先手、第1手、兩原席及最後在線時間保持各列原值。
- **預期 Red**：乙或丁首讀多了第2手，或丁未等待 B 返回就已判勝。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### DB-08 到期席同步獨立判定且不續期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync、savedGame、members
- **意圖**：防止到期席同步省略按原在線時間應有的裁定
- **前置條件**：Fixture「B 已同步的一手棋局」；按各列使用指定時點建立，關閉 HTTP context，確認 savedGame 為 in_progress、winner=null，才推進到目標時間。每列新庫。 甲 B 最後在線 T0+29 秒，乙 B 為 T0+2 秒，丙改用「已確認一手」且雙方最後在線 T0。
- **輸入**：在 T0+30 秒，以 A 原雜湊呼叫 sync(R, A 雜湊, Clock) 一次。
- **觀測通道**：Membership 回傳的 room.status；指定 Store 操作返回或業務拒絕後，立即在獨立連線以 savedGame(R)、members(R) 首讀；期間無其他請求與背景寫入。
- **預期輸出**：甲回 finished，首讀 timeout、B 勝；乙回 paused，首讀 in_progress、winner=null；丙回 finished，首讀 void、winner=null。
- **必須不變**：棋局識別、先手、既有棋步、原兩席及其最後在線時間保持各列原值。
- **預期 Red**：甲或丙首讀仍 in_progress；乙提前終局，或 A 被錯誤續期為 T0+30 秒。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-09 合資格對手同步獨立保存逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync、savedGame、members
- **意圖**：防止仍有資格的 B 同步後只回應逾時勝卻漏存結果
- **前置條件**：Fixture「B 已同步的一手棋局」；按各列使用指定時點建立，關閉 HTTP context，確認 savedGame 為 in_progress、winner=null，才推進到目標時間。每列新庫。 甲 B 最後在線 T0+29 秒；乙 B 為 T0+2 秒，確認 A 到期時保存仍 in_progress，且 B 未以其他入口返回。
- **輸入**：甲於 T0+30 秒，乙於 T0+31 秒，各以 B 原雜湊呼叫 sync(R, B 雜湊, 該時刻的 Clock) 一次。
- **觀測通道**：Membership 回傳的 room.status；指定 Store 操作返回或業務拒絕後，立即在獨立連線以 savedGame(R)、members(R) 首讀；期間無其他請求與背景寫入。
- **預期輸出**：兩列都回 finished，獨立首讀皆為 timeout、B 勝。
- **必須不變**：棋局識別、先手、原棋步、兩原席及 A 的 lastSeenAt=T0 均保持。
- **預期 Red**：回傳 finished，但首讀保存仍是 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 到期席離開獨立保存該有的裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.leave、savedGame、members
- **意圖**：防止到期原席被拒離開時漏存應有終局
- **前置條件**：Fixture「B 已同步的一手棋局」；按各列使用指定時點建立，關閉 HTTP context，確認 savedGame 為 in_progress、winner=null，才推進到目標時間。每列新庫。 甲 B 最後在線 T0+29 秒，乙 B 為 T0+2 秒，丙改用「空盤對局」且雙方最後在線 T0。
- **輸入**：T0+30 秒，以 A 原雜湊呼叫 leave(R, A 雜湊, O23, 該離開請求摘要, Clock) 一次。
- **觀測通道**：指定 Store 操作返回或業務拒絕後，立即在獨立連線以 savedGame(R)、members(R) 首讀；期間無其他請求與背景寫入。
- **預期輸出**：各列不確認離開；甲首讀 timeout、B 勝，乙 in_progress、無勝方，丙 void、無勝方。依 Store 公開回傳或業務拒絕判定；連線／交易故障算失敗。
- **必須不變**：棋局識別、先手、既有棋步、原兩席及其最後在線時間保持各列原值。
- **預期 Red**：甲或丙仍 in_progress，或任何一列的 members 少了 A。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-11 在線對手到期限離開仍先保存逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.leave、savedGame、members
- **意圖**：防止在線 B 離開改寫應有的逾時裁定
- **前置條件**：Fixture「B 已同步的一手棋局」；按各列使用指定時點建立，關閉 HTTP context，確認 savedGame 為 in_progress、winner=null，才推進到目標時間。每列新庫。 B 最後在線 T0+29 秒，A 為 T0。
- **輸入**：T0+30 秒由 B 呼叫 leave(R, B 雜湊, O23, 該離開請求摘要, Clock) 一次。
- **觀測通道**：指定 Store 操作返回或業務拒絕後，立即在獨立連線以 savedGame(R)、members(R) 首讀；期間無其他請求與背景寫入。
- **預期輸出**：首讀 result=timeout、B 勝；members 只剩 A。
- **必須不變**：A 原席、lastSeenAt=T0、棋局識別、先手及棋步保持。
- **預期 Red**：存成 resignation、A 勝；或 B 已釋席而保存仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-12 定時評估不改寫既有終局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.assessRooms、savedGame、members
- **意圖**：防止掃描將已確認連四覆蓋成雙到期作廢
- **前置條件**：Fixture「七手終局」；首讀結果為 connect_four、A 勝，兩席最後在線 T0，關閉 HTTP context。
- **輸入**：T0+30 秒呼叫 assessRooms(Clock) 一次。
- **觀測通道**：指定 Store 操作返回或業務拒絕後，立即在獨立連線以 savedGame(R)、members(R) 首讀；期間無其他請求與背景寫入。
- **預期輸出**：保留 connect_four、A 勝。
- **必須不變**：棋局識別、先手、既有棋步、原兩席及其最後在線時間保持各列原值。
- **預期 Red**：首讀改成 void、winner=null。
- **需求依據**：FR-010、FR-015、FR-016

#### BE-24 對局成員離開只認輸一次

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止主動離房重送破壞已保存的認輸結果
- **前置條件**：Fixture「已確認一手」；兩席最後在線 T0，離開及重送均在 T0+1 秒。
- **輸入**：小明以 {operationId: O20} 離開，首讀後重送。
- **觀測通道**：兩回應；首次回應後、重送前及重送後各讀 savedGame、members。
- **預期輸出**：兩次 200、原收據相同、room=null；第一次首讀 result=resignation，winner=小華，且活躍席位只剩小華。
- **必須不變**：棋局識別、先手及既有棋步不變；兩次保存讀均只有小華，lastSeenAt 維持 T0；裁定和勝方保持。
- **預期 Red**：首讀仍 in_progress，或重送後 members 又列出小明，或勝方改變。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### BE-25 5 秒正好暫停並拒絕在線玩家

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/moves
- **意圖**：防止把 5 秒離線門檻作成大於 5 秒
- **前置條件**：Fixture「B 已同步的一手棋局」，B 最後在線 T0+4 秒。
- **輸入**：各獨立樣本在 T0+4.999999、+5、+5.000001 秒，由 B 先送 {operationId: O21, gameId: G, turnNumber: 2, columnNumber: 2}，保存首讀後才由 B 同步。
- **觀測通道**：B 的落子首回應，隨即獨立讀 savedGame；其後取得 B 的同步回應。
- **預期輸出**：界線前落子 200、保存第2手欄2，後續同步為 playing、A online；到達及越過時落子 409 GAME_PAUSED，後續同步為 paused、A away。
- **必須不變**：拒絕列維持第1手、原先手、in_progress、無勝方。
- **預期 Red**：在 5 秒正好仍接受第2手。
- **需求依據**：FR-005、FR-009、US2-2

#### BE-26 重啟同資料庫保有原席和棋步

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟後遺失棋局及原座位
- **前置條件**：Fixture「B 已同步的一手棋局」，B 最後在線 T0+28 秒。
- **輸入**：停止 HTTP 服務，以同 MySQL 重啟，T0+29 秒 A 用原憑證同步。
- **觀測通道**：重啟前參照與新服務第一個 A 同步回應
- **預期輸出**：200，room、youMemberId、game.id、棋盤與先手與原值相同，第1手欄1列1、moveCount=1、目前後手、下一手2、playing、in_progress、無勝方。
- **必須不變**：原房碼與兩席的顏色、名稱不變。
- **預期 Red**：回到新房、空盤或錯誤席位。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-27 一人到期後等另一人返回

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止一人到期時把仍可回來的離線對手提前裁成輸贏
- **前置條件**：Fixture「B 已同步的一手棋局」，B 最後在線 T0+2 秒。
- **輸入**：A 在 T0+30 秒同步，保存首讀之後，B 在 T0+31 秒用原憑證同步。
- **觀測通道**：兩個同步回應及各回應後 savedGame、members
- **預期輸出**：A 得 200、paused、A expired、B away、canAct=false、無勝方；首讀 in_progress、winner=null。B 得 200、finished、timeout、B 勝，第二次保存首讀同為 timeout、B 勝。
- **必須不變**：A 在兩次操作後最後在線均為 T0；初次同步後 B 最後在線仍為 T0+2 秒；棋局識別、先手和既有棋步保持。
- **預期 Red**：首次同步提前判 B 勝或替 A 續期，或 B 返回時回應有勝方而保存首讀仍 in_progress。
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
- **觀測通道**：HTTP 回應及 於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：200、確認第1手，A 與 B 的 lastSeenAt 仍為 T0。
- **必須不變**：原房席與先手不變。
- **預期 Red**：200 且 A 的 lastSeenAt 變成 T0+4 秒。
- **需求依據**：FR-010、US2-4

#### BE-30 move 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「B 已同步的一手棋局」，B 最後在線 T0+29 秒，目標請求在 T0+30 秒。指定 B 先手已落第1手，A 是原當前玩家。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；其後立即在獨立連線讀 savedGame(R)、members(R)，早於任何後續請求。
- **預期輸出**：403 RECONNECT_EXPIRED，應先保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-31 move 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「B 已同步的一手棋局」，B 最後在線 T0+29 秒，目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；其後立即在獨立連線讀 savedGame(R)、members(R)，早於任何後續請求。
- **預期輸出**：409 GAME_FINISHED，應已保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-32 sync 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「B 已同步的一手棋局」，B 最後在線 T0+29 秒，目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；其後立即在獨立連線讀 savedGame(R)、members(R)，早於任何後續請求。
- **預期輸出**：200，finished、result=timeout，B 獲勝、A canAct=false。首讀的結果與回應一致。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-33 sync 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「B 已同步的一手棋局」，B 最後在線 T0+29 秒，目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；其後立即在獨立連線讀 savedGame(R)、members(R)，早於任何後續請求。
- **預期輸出**：200，finished、result=timeout，B 獲勝。首讀的結果與回應一致。
- **必須不變**：棋局識別、先手與棋步保持；A 在原席，lastSeenAt=T0。
- **預期 Red**：首讀尚未保存 timeout，或 A 的 lastSeenAt 改為 T0+30 秒。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-34 leave 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「B 已同步的一手棋局」，B 最後在線 T0+29 秒，目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；其後立即在獨立連線讀 savedGame(R)、members(R)，早於任何後續請求。
- **預期輸出**：403 RECONNECT_EXPIRED，應先保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-35 leave 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「B 已同步的一手棋局」，B 最後在線 T0+29 秒，目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；其後立即在獨立連線讀 savedGame(R)、members(R)，早於任何後續請求。
- **預期輸出**：200、room=null；首讀為 timeout、勝方 B，members 只剩 A。
- **必須不變**：A 的原席位及 lastSeenAt=T0，棋局識別、先手及棋步保持。
- **預期 Red**：保存裁定或勝方與 timeout、B 不同，或回 200 卻仍保留 B 的有效席位。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-36 leave 在 30 秒時由可續局的離線席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「B 已同步的一手棋局」，B 最後在線 T0+2 秒，目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；其後立即在獨立連線讀 savedGame(R)、members(R)，早於任何後續請求。
- **預期輸出**：200、room=null；首讀為 resignation、勝方 A，members 只剩 A。
- **必須不變**：A 的原席位及 lastSeenAt=T0，棋局識別、先手及棋步保持。
- **預期 Red**：保存裁定或勝方與 resignation、A 不同，或回 200 卻仍保留 B 的有效席位。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### BE-37 雙方到期的move不能產生新效果

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止雙方到期時被拒的落子請求使應有作廢漏存
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25, gameId: G, turnNumber: 1, columnNumber: 1}，之後不發同步。
- **觀測通道**：首個 HTTP 回應；其後立即在獨立連線讀 savedGame(R)、members(R)，早於任何後續請求。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、winner=null。
- **必須不變**：棋步恰為零，兩個原有效席位及 lastSeenAt=T0 保持。
- **預期 Red**：首讀仍 in_progress 或誤判 resignation。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-38 雙方到期的leave不能產生新效果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止雙方到期時被拒的離開請求使應有作廢漏存
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25}，之後不發同步。
- **觀測通道**：首個 HTTP 回應；其後立即在獨立連線讀 savedGame(R)、members(R)，早於任何後續請求。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、winner=null。
- **必須不變**：棋步恰為零，兩個原有效席位及 lastSeenAt=T0 保持。
- **預期 Red**：首讀仍 in_progress 或誤判 resignation。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-52 另一席到期時仍離線的後手不得行棋

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、savedGame、members
- **意圖**：防止仍有會籍等同於在線可行棋
- **前置條件**：Fixture「B 已同步的一手棋局」，B 最後在線 T0+2 秒且為原當前玩家。
- **輸入**：T0+30 秒，B 送 {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2} 一次。
- **觀測通道**：首個 HTTP 回應；其後立即在獨立連線讀 savedGame(R)、members(R)，早於任何後續請求。
- **預期輸出**：409 GAME_PAUSED，保存第1手、in_progress、winner=null。
- **必須不變**：棋局識別、先手、既有棋步、原兩席及其最後在線時間保持各列原值。
- **預期 Red**：200 且保存欄2第2手，或 B 被提前判勝。
- **需求依據**：FR-005、FR-009、FR-010、US2-4

#### BE-53 對手仍可返回時拒絕已到期席離開

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、savedGame、members
- **意圖**：防止期限已到的 A 在待決對局仍可離開並改判
- **前置條件**：Fixture「B 已同步的一手棋局」，B 最後在線 T0+2 秒。
- **輸入**：T0+30 秒，A 以原憑證送 {operationId: O23} 一次。
- **觀測通道**：首個 HTTP 回應；其後立即在獨立連線讀 savedGame(R)、members(R)，早於任何後續請求。
- **預期輸出**：403 RECONNECT_EXPIRED，savedGame 仍為 in_progress、winner=null。
- **必須不變**：棋局識別、先手、既有棋步、原兩席及其最後在線時間保持各列原值。
- **預期 Red**：回 200 或首讀顯示 A 已釋席、終局已裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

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

#### BE-39 訊息按確認順序、跨服務保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息快照看似正確但重啟後順序或內容遺失
- **前置條件**：Fixture「已確認一手」；兩席最後在線為 T0。
- **輸入**：T0+1 秒 A 送 {operationId: O30, messageText: 你好}，完成首讀。T0+2 秒 B 送 {operationId: O31, messageText: 好棋}，完成首讀後才由兩原憑證分別 GET；以同資料庫重啟，再由兩原憑證 GET。
- **觀測通道**：兩 POST 收據及快照；各 POST 後、下一個 HTTP 請求前獨立讀 savedGame、members；重啟前後各 GET。
- **預期輸出**：兩 POST 200，兩 GET 均 200，排序為 sequenceNumber 1 小明 你好、2 小華 好棋，senderMemberId 為相應原會員；重啟仍相同。
- **必須不變**：兩個 POST 的保存首讀均為同棋局、先手、原棋步、in_progress、無勝方，兩席 lastSeenAt 皆為 T0；POST 回應的回合仍為 B 下一手 2。
- **預期 Red**：重啟後順序顛倒或缺訊息，或任一 POST 首讀將發訊者 lastSeenAt 改成送訊時間。
- **需求依據**：FR-010、FR-012、FR-015、SC-004、US3-1

#### BE-40 同一聊天操作重送只存一則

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

#### BE-41 同房不同訊息並行仍有唯一順序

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

#### BE-42 房外讀取被拒

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼持有人獲得聊天權限
- **前置條件**：Fixture「房內已有兩則」；C 只知道房碼和房 id。
- **輸入**：GET 以 C 的獨立憑證與指定 roomId，無主體。
- **觀測通道**：C 的 HTTP 回應，其後 A 的唯讀 GET
- **預期輸出**：C 回 403 ROOM_FORBIDDEN，整份回應不含房間快照、訊息、發訊者及會員資料。
- **必須不變**：A 的清單仍為第1則小明你好、第2則小華好棋。
- **預期 Red**：C 取得任一則訊息或 A 的清單新增打擾。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-43 房外傳送被拒

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼持有人獲得聊天權限
- **前置條件**：Fixture「房內已有兩則」；C 只知道房碼和房 id。
- **輸入**：POST 以 C 的獨立憑證與指定 roomId，{operationId: O32, messageText: 打擾}。
- **觀測通道**：C 的 HTTP 回應，其後 A 的唯讀 GET
- **預期輸出**：C 回 403 ROOM_FORBIDDEN，整份回應不含房間快照、訊息、發訊者及會員資料。
- **必須不變**：A 的清單仍為第1則小明你好、第2則小華好棋。
- **預期 Red**：C 取得任一則訊息或 A 的清單新增打擾。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-44 純空白的內容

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

#### BE-45 長度合規的內容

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

#### BE-46 超出上限的內容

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

#### BE-47 期限交會時到期席送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「B 已同步且已有兩則訊息」，B 最後在線 T0+29 秒。目標只送一個 POST，時點 T0+30 秒。
- **輸入**：A 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 POST 回應；隨即獨立讀 savedGame、members，其後才用仍有會籍的原憑證 B GET messages。
- **預期輸出**：403 RECONNECT_EXPIRED，訊息總數仍2。 已保存 result=timeout、winner 為 B。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：命令返回時 保存結果仍 in_progress，待背景同步才修正。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-48 期限交會時在線席送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「B 已同步且已有兩則訊息」，B 最後在線 T0+29 秒。目標只送一個 POST，時點 T0+30 秒。
- **輸入**：B 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 POST 回應；隨即獨立讀 savedGame、members，其後才用仍有會籍的原憑證 B GET messages。
- **預期輸出**：200，room.status=finished、game.result=timeout、勝方 B，首讀保存同為 timeout、勝方 B；GET 恰有三則，第3則為 B 的「仍在嗎」。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：命令返回時 保存結果仍 in_progress，待背景同步才修正。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-49 期限交會時可續局離線席送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「B 已同步且已有兩則訊息」，B 最後在線 T0+2 秒。目標只送一個 POST，時點 T0+30 秒。
- **輸入**：B 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 POST 回應；隨即獨立讀 savedGame、members，其後才用仍有會籍的原憑證 B GET messages。
- **預期輸出**：200，room.status=paused，A expired、B away，game.result=in_progress、無勝方；首讀保存仍為 in_progress、winner=null；GET 恰有三則，第3則為 B 的「仍在嗎」。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：B 被判為 online、提前判 B 獲勝，或 members 首讀把 B 的 lastSeenAt 改成 T0+30 秒。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-50 期限交會時雙方均到期送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；兩席最後在線皆為 T0。目標只送一個 POST，時點 T0+30 秒。
- **輸入**：A 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 POST 回應；隨即獨立讀 savedGame、members，其後才用仍有會籍的原憑證 B GET messages。
- **預期輸出**：403 RECONNECT_EXPIRED，訊息總數仍2。 已保存 result=void、無勝方。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：命令返回時 保存結果仍 in_progress，待背景同步才修正。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-51 同一終局與訊息跨重啟讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／POST /api/online/rooms/{roomId}/sync、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止恢復同房只讀回棋步或訊息其中一項
- **前置條件**：Fixture「房內已有兩則」；在 T0 補完欄序 2、1、2、1、2、1 至七手，由先手 A 獲勝。
- **輸入**：同 MySQL 重啟，T0+1 秒原 A 同步後讀 GET。
- **觀測通道**：重啟前的最後落子回應、重啟後同步與 GET
- **預期輸出**：仍是原 room、member、game，七手、欄1有4顆 A 棋，result=connect_four、勝方 A、無下一手；兩則原文、作者與順序相同。
- **必須不變**：原房碼、席色、盤及結果不變。
- **預期 Red**：有盤但找不到舊訊息，或訊息齊全但終局變 in_progress。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-54 對手仍可返回時拒絕已到期席發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST／GET /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止等待另一席時允許到期 A 送訊
- **前置條件**：Fixture「B 已同步且已有兩則訊息」，B 最後在線 T0+2 秒。
- **輸入**：T0+30 秒 A 送 {operationId: O32, messageText: 仍在嗎} 一次，保存首讀後才由 B GET messages。
- **觀測通道**：POST 回應、獨立連線保存首讀 savedGame、members，最後 B 的 GET。
- **預期輸出**：403 RECONNECT_EXPIRED、首讀 in_progress、winner=null；B GET 200，恰有原兩則。
- **必須不變**：棋局識別、先手、既有棋步、原兩席及其最後在線時間保持各列原值。 原兩則順序、發訊者與原文保持。
- **預期 Red**：看到第3則訊息，或獨立首讀提前判 B 勝。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-55 房內讀訊息不更新在線或棋局

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／GET /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止讀聊天清單被當成同步
- **前置條件**：Fixture「房內已有兩則」；A、B 最後在線 T0。用獨立讀取保存原棋步、結果及兩席當前值。
- **輸入**：T0+3 秒由原 A 送無主體 GET 一次，不送同步及其他命令。
- **觀測通道**：GET 回應，立即在獨立連線讀 savedGame、members。
- **預期輸出**：200，恰有原兩則，依序是小明你好、小華好棋。
- **必須不變**：棋局識別、先手、既有棋步、原兩席及其最後在線時間保持各列原值。 結果仍 in_progress、winner=null。
- **預期 Red**：GET 回正確清單，但 A 的 lastSeenAt 變成 T0+3 秒或棋局改變。
- **需求依據**：FR-010、FR-012、FR-015

#### FE-10 三頁交換訊息、驗證房外限制及重整

- **類型**：Acceptance Journey
- **介面／seam**：F2、F4、B4／聊天與原頁返回
- **意圖**：防止房內訊息不能按原順序跨頁及重整取回
- **前置條件**：Fixture「瀏覽器空盤」；環境「雙頁」增獨立小美頁；A 先下欄1。
- **輸入**：
  1. 小明的聊天輸入區送「你好」，等小華讀到。
  2. 小華送「好棋」。
  3. 小美獨立頁在僅知房碼及房 id 下讀取該房訊息。
  4. 小明原分頁重整，回到聊天室。
- **觀測通道**：A、B 的聊天清單、棋盤與輪替，小美頁的確切 GET 回應。
- **預期輸出**：
  1. 兩房內頁列出小明的「你好」。
  2. 兩頁清單依序是小明「你好」、小華「好棋」。
  3. 小美收到 403 ROOM_FORBIDDEN，Error 不含訊息清單、訊息內容或發訊者資料。
  4. 小明回原房，清單的兩則作者、內容及排序保持。
- **必須不變**：第1手在欄1列1，輪到小華，聊天室操作期間保持。
- **預期 Red**：小明重整後順序顛倒，或小美收到一則房內訊息。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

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
| NFR-001 | 本機雙前景頁從成功確認至對手看到該手及新回合 ≤2 秒 | FE-01 | FE-01 | 固定數值門檻可直接斷言，沒有統計比例要求 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03、BE-04、BE-09、FE-06、FE-07 |
| FR-003 | US1 | DB-02、BE-05、FE-01 |
| FR-004 | US1 | BE-10、BE-11、BE-23、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-02、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-22、FE-01、DB-06、DB-07、BE-25、BE-30、BE-31、BE-52 |
| FR-006 | US1 | BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01 |
| FR-007 | US1 | BE-08、BE-09 |
| FR-008 | US2 | DB-11、BE-24、BE-36、FE-09 |
| FR-009 | US2 | DB-03、DB-07、BE-25、BE-52、FE-08 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、BE-24、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-52、BE-53、FE-08、BE-39、BE-47、BE-48、BE-49、BE-50、BE-54、BE-55 |
| FR-011 | US1、US2、US3 | BE-06、DB-03、BE-26、FE-08、BE-51 |
| FR-012 | US3 | BE-39、BE-40、BE-41、BE-47、BE-48、BE-49、BE-50、BE-51、BE-54、BE-55、FE-10 |
| FR-013 | US3 | BE-42、BE-43、BE-44、BE-45、BE-46、FE-10、FE-12、FE-13 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-01、BE-23、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、BE-26、BE-27、BE-28、BE-53、FE-08、BE-39、BE-47、BE-48、BE-49、BE-50、BE-51、BE-54、BE-55、FE-10 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-05、BE-06、BE-07、BE-11、BE-22、DB-04、DB-06、DB-08、DB-09、DB-10、DB-11、DB-12、BE-24、BE-28、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-53、BE-40、BE-41、BE-47、BE-48、BE-49、BE-50、BE-54 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | BE-16、FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-11 |
| SC-004 | US2、US3 | BE-26、BE-39、BE-51、FE-10 |
| SC-005 | US3 | BE-42、BE-43、FE-10 |

- 僅前端驗證 FR-014、FR-017、FR-018、NFR-001、SC-002。斷言目標為畫面、端到端延遲或原玩法。
- 僅後端驗證 FR-007、FR-016、SC-003。斷言目標為 HTTP 併發、重送收據與保存效果。

## 風險與未涵蓋

- 參考包含公開宣告與查詢摘錄，實際認證、交易、排程與應用接線待驗。結構查核不等於執行功能測試。
- HTTP online context 宣告每秒排程。凍結業務時鐘無法停止排程。BE-27–28、BE-30–35、BE-37–38 可核對 HTTP 回應及獨立首讀的終局、席位與棋步；同操作的隔離交易證據見 DB-06、DB-08–11。這些 DB 案的相同必要反例（跳過裁定、只投影裁定或等待別人補寫）會在 savedGame 首讀分別呈現 in_progress 而非 timeout/void，或在 members 顯示錯誤續期／釋席。
- BE-47、BE-48、BE-50 的正確 timeout/void 可能先由排程完成，再被 POST 回應或保存首讀讀到。既無經證實的排程停用／單步／寫入者事件，也無已知可隔離的送訊交易入口，故範圍限於 HTTP、訊息保存、不續期及首次讀到的結果，無法證明 POST 自行在回應前寫入終局或提交的嚴格先後。BE-49、BE-54 可辨識提前判勝、續期、錯誤訊息寫入，無法為 POST 證明 paused 的保存。
- 公開唯讀 Store 能讀已提交棋步、勝方、結果與活躍席時間。房間 paused 或 revision、已釋出席的最後在線時間、拒絕收據及全房終局寫入歷程無已知唯讀通道。BE-25、BE-27、BE-49、BE-52–54 及 DB-07–08、DB-10 能檢查拒絕／等待回應與不准落子、不續期、不改判；同步可自行補做，不能用它證明較早操作獨立提交 paused。DB-04、DB-05、DB-12 只證明定時評估的公開資料交易，排程註冊、實際觸發與頻率仍待接線證據。
- BE-01、BE-05 可核對同一操作回覆及已知房的保存結果；無公開房間枚舉或收據查詢可證明完全沒有另建立但不回報的孤立資料。
- 缺少可控且已驗證的 MySQL 部分寫入失敗點及跨層提交順序證據。安排重送、並行操作及重啟，定時評估的寫入失敗、回滾及補做未具可重現條件。
- 沒有正式 UI selector 或電腦策略基準。用 UI 規劃的文字及可操作效果測試。延遲只在 NFR-001 指定本機環境量測。
- 暫停的下手欄位依合約可保留。各案例比較暫停狀態、欄停用及原回合回復。若兩個拒絕理由同時成立，依產品規格的可見效果斷言，只有分支可隔離時比對特定錯誤代碼。
