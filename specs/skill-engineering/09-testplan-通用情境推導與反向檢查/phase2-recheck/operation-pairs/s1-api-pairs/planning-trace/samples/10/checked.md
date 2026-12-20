# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：本功能位於 `specs/001-connect-four-online/`。使用 spec.md、plan.md、research.md §1–4、techstack.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md；無 notification/plan.md。
- **不納入**：
- 對戰技能、配對、會員及排行依 spec Out of Scope 排除，首版以訪客和房碼邀請。
  - 線上再戰、單方重開、跨裝置接管及歷史清單依 spec Out of Scope 排除，終局後可回選單、原頁可讀房內結果。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 開房、準備及行棋提供其他故事前提 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 重用原席、棋局、落子及同步 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用房內身分、棋局與可控制的續局期限 |

- US2 先驗證棋局及席位的復原，US3 再驗證含訊息的復原。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3–5 O1/O5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §3–5 O2 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3–5 O3 | US1、US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3–5 O4 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` rooms、join、ready | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` moves、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` sync、leave、info.description | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` GET/POST messages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Playwright Chromium，接真 HTTP 與 MySQL；Node 測試純狀態 | `npm --prefix connect-four/frontend run test:e2e`；狀態單元使用 `npm --prefix connect-four/frontend test` |

命令來自 research.md §4，待對應程式與測試目標實作。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom/joinRoom/ready/leave/members` | D1 | 收據、有效席位、準備保存 | Bearer 解析、畫面 |
| `OnlineRoomStore.play/moves/savedGame`、`OnlineRoom.play/snapshot` | D2 | 真庫棋步與裁定、規則的重力和終局 | HTTP 接線、雙方 DOM |
| `OnlineRoomStore.sync/assessRooms/members/savedGame` | D3 | 無 HTTP 排程的時間判定、提交及續期 | 線上排程有無起動、原頁憑證恢復 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入及準備、認證與收據 | 畫面錯誤、時序精確歸因 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 合法及拒絕分支、重送、授權 | UI 鎖盤、另一頁延遲 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 續期與恢復、離開及裁定的整合效果 | 背景先寫時的唯一歸因 |
| `GET/POST /api/online/rooms/{roomId}/messages` | B4、D4 | 授權、順序、重啟保存 | DOM 純文字；未有直接聊天 Store 宣告 |
| UI O1/O5、O2、O3、O4 | F1、F2、F3、F4 | 真頁面能操作、拒絕提示、同步後棋盤及聊天 | 私下交易是否先提交 |
 
Store 構造、唯讀證據、時間與重啟能力來自 research.md §3–4 及其 reference 摘錄，最早於對應 Java seam 與遷移可執行時。HTTP 於合約接線後可用；UI 於各 O1–O5 實作後可用。Reference 僅提供宣告與讀取摘錄。

## 測試資料與環境

### 環境

- **資料庫**：每案新建 Testcontainers MySQL 8.4 `connect_four_test`，由 Flyway 初始化；重啟保留該案同一個容器，下一案換庫。直接 Store 案使用同一資料源，不啟動 HTTP context。
- **時間**：行為測試初值 T=`2026-12-13T00:00:00Z`，按案例控制相對時間。非時間案例維持 T。直接 Store 用顯式時間／Clock，HTTP 使用 research §4 所述測試環境啟動入口與業務時鐘，實際採用仍待可執行時確認。
- **先手**：涉及角色判斷的案例固定小明先手；準備案例另在獨立房測小華先手分支。雙頁時間量測使用真實單調時間。
- **頁面**：兩個獨立 Chromium BrowserContext，第三個代表小美；開發埠 8193/5193、隔離測試服務 8194/5194 或測試環境分配的 HTTP 埠。
- **操作**：下文 `opN` 是測試端指定的 UUID `00000000-0000-4000-8000-0000000000NN`，NN 是兩位十進位編號；同一案例重用才代表重送。分頁各有不同有效 Bearer，房碼、房 ID、席位 ID、棋局 ID 取自已確認回應。後端簡稱 rooms、join、ready、moves、sync、leave、messages 依上表完整路徑。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 三名訪客 | 小明 A、小華 B、小美 C，互異憑證 | 開三個獨立瀏覽器情境；HTTP 用各自分頁原憑證 | US1 第一個案例 |
| 已建房 | A 的等候房 | A POST rooms `{"operationId":"op01","nickname":"小明"}` | US1 BE-01 後 |
| 雙席等候 | A、B 同房，未準備 | 已建房，B POST join `{"operationId":"op02","code":房碼,"nickname":"小華"}` | US1 BE-02 後 |
| 開局 | A 先手的空盤 | 雙席等候，A、B 分別 POST ready `{"operationId":"op03"}` 和 `{"operationId":"op04"}` | US1 BE-04 後 |
| 一手棋 | A 第 1 欄底落子，B 當前 | 開局，A POST moves `{"operationId":"op05","gameId":棋局ID,"turnNumber":1,"columnNumber":1}` | US1 BE-05 後 |
| 等候超時前提 | 一手棋，B 最後在線 T；A 在線或暫離 | 一手棋，僅 A POST sync：在線版 T+29 秒、暫離版 T+20 秒；雙到期版省略同步；目標時刻 T+30 秒 | US1 BE-06 後 |

同一欄由底向上計列。以下手數含已確認棋步，下一手為手數加一。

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

- 「等於」「仍為」「相同」比較列出的標量與陣列內容，盤面按格比對，棋步及訊息依順序逐項比對。
- 「只有」「恰好」同時比對個數及指定項目。成功回應碼及錯誤 code 按合約精確比對，提示按 UI 原文或所列語意比對。
- 「沒有」表示零筆或無該節點／欄位；「空棋盤」是 6×7 皆為 null；「鎖盤」是所有欄停用。時間門檻含等於。

### US1 與朋友從建房玩到終局

#### DB-01 原建房操作只保存一次

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止收據重送另建一個有效房
- **前置條件**：環境「資料庫」「時間」
- **輸入**：registerRoom 連續兩次：測試端 UUID R1、M1、房碼 K7M4PX、暱稱小明、A 憑證雜湊、op01、同一標準化請求摘要、T。
- **觀測通道**：Admission、members(R1) 首讀
- **預期輸出**：兩次返回同一房與席位，members 恰好一筆小明。
- **必須不變**：首次成功的席位。
- **預期 Red**：第二次返回不同房 ID。
- **需求依據**：FR-001、FR-016

#### DB-02 棋步保存按手數讀回

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createRoom、addMember、createGame、addMove、moves、savedGame
- **意圖**：防止保存後遺失棋步
- **前置條件**：環境「資料庫」「時間」；用測試端 UUID R1、M1、M2、G1，依序 createRoom(R1,K7M4PX,M1,小明,A雜湊,T)、addMember(R1,M2,小華,YELLOW,B雜湊,T)、createGame(R1,G1,M1,T)。
- **輸入**：addMove(G1,1,1)。
- **觀測通道**：moves(G1)、savedGame(R1) 的首次唯讀讀取。
- **預期輸出**：棋局 G1 及該局唯一棋步第 1 手第 1 欄。
- **必須不變**：先手仍為 M1。
- **預期 Red**：moves 為空。
- **需求依據**：FR-015

#### BE-01 建立可邀請房間

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms
- **意圖**：防止建立後缺少可分享房碼
- **前置條件**：Fixture「三名訪客」
- **輸入**：A 送 `{"operationId":"op01","nickname":"小明"}`。
- **觀測通道**：建房回應。
- **預期輸出**：201，非空房碼，waiting，youMemberId 為唯一小明席位。
- **必須不變**：無，輸入前尚未建立目標狀態。
- **預期 Red**：201，room.code 空字串。
- **需求依據**：FR-001、US1-1

#### BE-02 房碼只分配一個空席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST join、members
- **意圖**：防止兩個訪客同時取得最後席位
- **前置條件**：Fixture「已建房」
- **輸入**：B/C 同時以各自憑證送 `{"operationId":"op02","code":房碼,"nickname":"小華"}`、`{"operationId":"op02","code":房碼,"nickname":"小美"}`，成功者原樣重送。
- **觀測通道**：各 HTTP 回應、members。
- **預期輸出**：恰好一筆初次 201，另一筆 409 ROOM_FULL；原樣重送同一席及收據，總席位兩個。
- **必須不變**：A 的 ID 與分配席位。
- **預期 Red**：兩筆初次 201 指向不同加入者。
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 失效及不存在房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST join、leave
- **意圖**：防止失效房碼重新准入
- **前置條件**：Fixture「已建房」；A 以 op09 離開。
- **輸入**：B POST join，op02、小華、已關閉房碼；另案用未分配的 NOEX42。
- **觀測通道**：加入回應。
- **預期輸出**：404 ROOM_NOT_FOUND。
- **必須不變**：無，目標房碼無有效席位。
- **預期 Red**：201 分配席位。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-04 兩人準備僅建立一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST ready、savedGame
- **意圖**：防止重複準備開第二局
- **前置條件**：Fixture「雙席等候」
- **輸入**：A 送 `{"operationId":"op03"}`，隨後 B 送 `{"operationId":"op04"}`，重送 op04，再送 op07；另房雙方同時準備；分開固定 A 或 B 先手。 另房由 C 以有效原外部憑證送 op08 準備。
- **觀測通道**：各回應、savedGame。
- **預期輸出**：有序案第一回應無局；兩席準備後空盤、手數 0、先手為固定席；重送收據相同，後續回應均為同一棋局。 C 403 ROOM_FORBIDDEN；兩個原席仍未準備且無棋局。
- **必須不變**：原席位及暱稱。
- **預期 Red**：重送後 game.id 不同。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 合法落子最多確認一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、moves
- **意圖**：防止同操作並行時重複落子
- **前置條件**：Fixture「開局」
- **輸入**：A 同時送兩次 POST moves `{"operationId":"op05","gameId":棋局ID,"turnNumber":1,"columnNumber":1}`。另案用 op06 重送第 1 手。 第一次成功後，另以原 op05 把 columnNumber 改為 2；並模擬首次成功回應未交付後原樣重送，兩種在獨立房執行。
- **觀測通道**：兩回應、moves 首讀。
- **預期輸出**：同操作回同一原收據；不同操作同手只接受一次；唯一棋步第 1 欄底列、手數 1、B 接手。 改欄重用原鍵回 409 OPERATION_CONFLICT，原樣重試收到首次提交的棋步及收據。
- **必須不變**：同一棋局及先手。
- **預期 Red**：出現兩顆棋或手數 2。
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-06 同步回傳目前確定棋局

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止雙席收到不同棋盤
- **前置條件**：Fixture「一手棋」；時鐘維持 T。
- **輸入**：A、B 各 POST sync，無本文。
- **觀測通道**：兩個快照。
- **預期輸出**：同盤、同棋局、同 B 當前、下一手 2，youMemberId 為請求原席。
- **必須不變**：棋盤、手數、房間及原席 ID。
- **預期 Red**：B 讀到 0 手。
- **需求依據**：FR-004、FR-015、US1-4

#### BE-07 拒絕不合法落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、savedGame
- **意圖**：防止非法落子改盤
- **前置條件**：Fixture「一手棋」；滿欄另由開局交替完成第 3 欄六手，終局另完成 1,2,1,2,1,2,1。
- **輸入**：A 在 B 回合送第 2 手第 2 欄；B 送第 1 手第 2 欄、正確手數的第 0/8 欄；滿欄房 A 送第 7 手第 3 欄；終局房 B 送第 8 手第 2 欄。各案重置，使用 op06。 另房由 C 用自己的有效憑證與原棋局 ID 送第 2 手第 2 欄；B 另以另一房已確認的 gameId 送同一合法手。
- **觀測通道**：錯誤回應；先 savedGame，仍可對局時再由原席同步。
- **預期輸出**：依序為 409 WRONG_TURN、409 STALE_TURN、400 INVALID_COLUMN、409 COLUMN_FULL、409 GAME_FINISHED；均無新增棋步。 兩個追加組分別 403 ROOM_FORBIDDEN、409 STALE_TURN。
- **必須不變**：時鐘固定 T，棋步序列、手數及原裁定。
- **預期 Red**：其中一筆非法輸入回成功且 savedGame 多一手。
- **需求依據**：FR-005、US1-5、FR-016

#### BE-08 等候離開清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST leave、members
- **意圖**：防止空席補人後沿用前人的準備
- **前置條件**：Fixture「雙席等候」；A POST ready op03。
- **輸入**：B POST leave op09；首讀後原樣重送，再由 C POST join op02、小美、原房碼。
- **觀測通道**：首個離開回應後立即 members，重送及加入回應。
- **預期輸出**：B 離開後只剩 A 且 ready=false；原樣重送收據相同，不帶快照；C 201 得新 ID。
- **必須不變**：A 原席及房碼；沒有任何新棋局。
- **預期 Red**：首讀 A.ready=true。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-09 連四先於滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、savedGame
- **意圖**：防止合法連四未記為勝方
- **前置條件**：Fixture「開局」；每組另建房。
- **輸入**：按序交替 POST moves，turnNumber 從 1 遞增、op10 起逐次加一：直 1,2,1,2,1,2,1；橫 1,1,2,2,3,3,4；左斜 5,6,1,1,5,6,2,2,7,5,5,4,4,6,3,4,6,2,1,1,1,3；右斜 6,5,1,5,1,5,2,2,1,3,5,2,4,6,7,1,4,6,4,1,6,4,1,7,2,2,5,7,6,2,7,4,4,7,7；滿盤橫 5,2,1,3,3,6,4,3,1,2,5,6,6,3,1,7,4,1,2,7,7,5,2,7,3,6,5,6,7,7,5,3,1,1,2,2,6,4,4,4,5,4。
- **觀測通道**：每一手的 HTTP 回應，末手後 savedGame。
- **預期輸出**：末手前皆 in_progress；末手分別 7 手 小明 勝、7 手 小明 勝、22 手 小華 勝、35 手 小明 勝、42 手 小華 勝，result=connect_four，無下一手。
- **必須不變**：前綴原有棋步與先手。
- **預期 Red**：第 42 手回 draw。
- **需求依據**：FR-006、US1-6

#### BE-10 滿盤無連四為和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、savedGame
- **意圖**：防止無連四滿盤仍能下棋
- **前置條件**：Fixture「開局」。
- **輸入**：按手數 1 至 42、op10 至 op51，交替落欄 6,6,5,1,3,5,3,1,6,7,1,2,1,1,7,3,2,4,3,1,5,4,6,6,6,3,3,2,2,7,2,5,4,5,2,4,7,7,5,7,4,4。
- **觀測通道**：HTTP 每手回應及末手 savedGame。
- **預期輸出**：前 41 手 in_progress，末手 draw、無勝方、手數 42、無下一手。
- **必須不變**：原棋步前綴。
- **預期 Red**：第 42 手結果 in_progress。
- **需求依據**：FR-006、US1-6

#### FE-01 雙頁建房到七手終局

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／O1、O2
- **意圖**：防止兩個原席無法完成同一局
- **前置條件**：Fixture「三名訪客」；先手固定小明。
- **輸入**：
  1. A 在「線上雙人」填小明按「建立房間」，B 填小華及 A 顯示的房碼按「加入房間」。
  2. A、B 各按「準備」。
  3. 從 A 起點第 1、2、1、2、1、2、1 欄，逐手等待兩頁確認該手。
- **觀測通道**：兩頁房碼、座位、盤面、手數、回合、欄位按鈕與結果。
- **預期輸出**：
  1. 兩頁同房，A/B 顯示各自原席位。
  2. 兩頁同一空盤，A 的欄位可用、B 停用。
  3. 第 1 至 6 手兩頁棋子、手數及輪次相同且只有輪到者可落子；第 7 手 A 在第 1 欄形成四子，兩頁顯示「小明獲勝」並鎖盤。
- **必須不變**：原房及雙席身分。
- **預期 Red**：B 看到第 6 手或不同勝方。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到快照不得回退

- **類型**：TDD Slice
- **介面／seam**：F2／同步回應與棋盤
- **意圖**：防止較舊快照覆寫新盤
- **前置條件**：環境「頁面」；依 FE-01 的開局步驟建第二個房，從 A 開始落第 1 欄；保留同房 0 手快照及較低 revision。
- **輸入**：在畫面交付 1 手同步快照後，交付較早的 0 手快照，另案交付另一房的一手快照。
- **觀測通道**：每次交付後、下一次同步回應前首讀 DOM。
- **預期輸出**：仍顯示原房 1 手、第 1 欄底為 A、輪到 B。
- **必須不變**：已確認的房碼、回合、盤面、手數。
- **預期 Red**：版號較低的快照使手數回 0。
- **需求依據**：FR-004、US1-4

#### FE-03 模式選單既有棋局可玩

- **類型**：TDD Slice
- **介面／seam**：F1、F2／O5
- **意圖**：防止既有模式入口無法對戰
- **前置條件**：環境「頁面」。
- **輸入**：各自自首頁按「同機雙人」或「人機對戰」，點第 1 欄；等待合法電腦回應後返回模式選單。
- **觀測通道**：模式標籤、底格、回合、操控狀態。
- **預期輸出**：同機 1 手後輪到另一色；人機中玩家第 1 欄後等待電腦走合法一手，電腦回合不能輸入；均可回到選單。
- **必須不變**：無，輸入前尚未建立目標狀態。
- **預期 Red**：人機點欄後永遠沒有電腦落子。
- **需求依據**：FR-017、US1-8

#### FE-04 線上桌遊色彩及文字

- **類型**：TDD Slice
- **介面／seam**：F1、F2／O1、O2
- **意圖**：防止線上模式沒有指定棋盤樣式
- **前置條件**：環境「頁面」；依 FE-01 的開局步驟另建房；雙方各下一手，欄 1 及 2。
- **輸入**：在兩頁查看線上棋盤。
- **觀測通道**：背景、兩顆棋 computed color、字體與按鈕可讀名稱。
- **預期輸出**：背景 #0B1630，紅 #F76472、黃 #FFD15C，字體堆疊為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；欄位可按名稱識別。
- **必須不變**：原棋盤及手數。
- **預期 Red**：棋子均為同一顏色。
- **需求依據**：FR-018、US1-8

#### NV-01 雙頁落子同步兩秒

- **類型**：NFR 驗證
- **介面／seam**：F2、B3／真雙頁 O2 與 POST sync
- **意圖**：防止已確認的落子在對手頁面超過 2 秒才呈現。
- **前置條件**：環境「頁面」，兩前景同服務連線且無額外延遲；以 FE-01 開局步驟另建三房。
- **量測步驟**：每房第 1 欄落第 1 手、第 2 欄落第 2 手，共 6 次。用同一單調時鐘記發起方收到成功回應的時刻與對手頁首次同時出現該棋及新回合的時刻。
- **觀測通道**：成功 HTTP 回應時間與對手棋盤和回合 DOM 首次更新時間。
- **通過門檻**：六次均在成功確認起 2 秒內已可見。
- **執行時機**：US1 完成後及發版前。
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局

#### DB-03 定時評估單獨提交到期結果

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.assessRooms、members、savedGame
- **意圖**：防止定時評估只計算而漏存裁定
- **前置條件**：環境「資料庫」「時間」；無 HTTP。以 registerRoom、joinRoom、ready 在 T 建立雙席空盤；為單方到期組在 T+29 只由 A 以 Store.sync 續期一次；雙方到期組不續期。 漸次到期組只由 A 於 T+20 續期，先在 T+30 評估一次，savedGame 仍為 in_progress，且後續無任何 HTTP 或 Store.sync。
- **輸入**：單方及同時到期組在 T+30 單獨 assessRooms(Clock)；漸次到期組在 T+50 再單獨 assessRooms(Clock)。
- **觀測通道**：呼叫返回後先 savedGame，再 members。
- **預期輸出**：單方 timeout 且 A 勝；同時或漸次到期的最後一次評估保存 void、無勝方。
- **必須不變**：原棋步空序列；兩者最後在線時間各為前提的值。
- **預期 Red**：savedGame 仍為 in_progress。
- **需求依據**：FR-010、FR-015

#### DB-04 未到期原席直接同步才續期

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止原席同步沒有保存有效在線時間
- **前置條件**：環境「資料庫」「時間」；無 HTTP；與定時評估案例相同 Store 建房方式，A 在 T+29 已 sync，B 為 T。
- **輸入**：B 的雜湊一個 Store.sync，Clock 為 T+29.999999。
- **觀測通道**：返回的會員及棋局，首次 members、savedGame。
- **預期輸出**：B 的 lastSeenAt 為 T+29.999999，回傳原 B 身分、可繼續棋局。
- **必須不變**：A 仍為 T+29，棋局和棋步不變。
- **預期 Red**：B 仍為 T。
- **需求依據**：FR-009、FR-010、FR-011、FR-015

#### DB-05 過期原席同步只讀裁定

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止過期同步重設最後在線時間
- **前置條件**：環境「資料庫」「時間」；無 HTTP。按 DB-04 建立，再分三間房：A 最後在線 T+29、T+20、T，B 都為 T。
- **輸入**：B 的雜湊一個 Store.sync，Clock 為 T+30。
- **觀測通道**：首讀 savedGame、members 及返回值。
- **預期輸出**：依序為已保存 timeout 且 A 勝、等待中且仍 in_progress、已保存 void 且無勝方。B 不取得操作資格。等待僅從返回的房間狀態判定。
- **必須不變**：B 時間 T、A 時間維持各房前提，原棋步序列。
- **預期 Red**：等待房中 B 的時間變成 T+30，或任一終局組首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015

#### DB-06 到期落子拒絕仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止落子拒絕使到期裁定回滾
- **前置條件**：環境「資料庫」「時間」；無 HTTP，直接建房後 A 在 T 提交第 1 手第 1 欄。分房安排 A 最後在線 T+29、T+20、T，B 都為 T 且當前。另兩房於 T 讓 B 再下第 2 手第 2 欄，由 A 為當前席，A 最後在線 T+29 或 T+20。
- **輸入**：前三組以 B 雜湊、手數 2、欄 2；另兩組以 A 雜湊、手數 3、欄 3 呼叫 Store.play。均用 op06、相應請求摘要、原棋局 ID、T+30。
- **觀測通道**：Store 返回／拒絕；先 savedGame 再 members，無 sync 或定時評估。
- **預期輸出**：五組均拒絕行棋。savedGame 依序為 timeout 且 A 勝、in_progress、void、timeout 且 A 勝、in_progress。等待及錯誤碼由 HTTP 案觀察。
- **必須不變**：前三組一手棋，後兩組兩手棋；兩席最後時間等於各房前提。
- **預期 Red**：拒絕逾期 B 後首讀仍 in_progress（A 在線或雙到期組），或接受 A 落子並增加手數（A 暫離組）。
- **需求依據**：FR-005、FR-010、FR-015

#### DB-07 到期離開拒絕仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離開拒絕使到期裁定回滾
- **前置條件**：環境「資料庫」「時間」；無 HTTP；同 DB-05 的三個最後在線組合，另兩間房由仍具資格的 A 離開，A 最後在線為 T+29 或 T+20，B 皆 T。
- **輸入**：各以指定原席雜湊、op06、離開請求摘要、T+30 Clock 呼叫 Store.leave。
- **觀測通道**：Store 返回／拒絕；先 savedGame 再 members，無 sync 或定時評估。
- **預期輸出**：前三組 B 離開遭拒且仍為原席，savedGame 依序 timeout（A 勝）、in_progress、void。後兩組 A 離開成功、有效席位釋出，依序保留 timeout（A 勝）、保存 resignation（B 勝）。
- **必須不變**：原棋步；members 可見之未離開者最後在線維持前提。
- **預期 Red**：逾期 B 遭拒但 timeout 或 void 組首讀仍為 in_progress；A 在線組先判 resignation 並給 B 勝。
- **需求依據**：FR-008、FR-010、FR-015

#### BE-11 五秒門檻暫停

- **類型**：TDD Slice
- **介面／seam**：B3、B2／POST sync、moves
- **意圖**：防止暫離未按五秒界線生效
- **前置條件**：Fixture「一手棋」；各案 B 於所列時點同步，A 停止同步且仍為 T，B 為當前玩家。
- **輸入**：獨立案 T+4.999999、T+5、T+5.000001 由 B POST sync；取回首個快照後在暫停房送 POST moves `{"operationId":"op06","gameId":棋局ID,"turnNumber":2,"columnNumber":2}`。
- **觀測通道**：同步回應、落子拒絕及 savedGame。
- **預期輸出**：依序為 playing、paused、paused；暫停案 409 GAME_PAUSED。
- **必須不變**：原棋盤與手數。
- **預期 Red**：B 在 T+5 的首次 sync 回應仍為 playing，或暫停房接受了第 2 手。
- **需求依據**：FR-009、US2-2

#### BE-12 原席有效期內返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST sync、members
- **意圖**：防止期限內返回失去原席
- **前置條件**：Fixture「一手棋」；只由 A 在 T+29 同步；B 停止同步。
- **輸入**：T+29.999999 時 B 原憑證 POST sync；另案由 C 以有效新憑證 POST sync，只知道同房 ID 及房碼。
- **觀測通道**：原席及房外回應、members。
- **預期輸出**：B 200，playing，原房原席；C 403 ROOM_FORBIDDEN 且無快照。
- **必須不變**：盤面 1 手、B 當前、結果 in_progress，A 時間 T+29。
- **預期 Red**：原席回傳不同 youMemberId。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-13 仍具資格離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST leave、savedGame
- **意圖**：防止主動離開未記為認輸
- **前置條件**：Fixture「一手棋」；進行組固定 T，暫停組在 A 仍在線而 B 最後同步已五秒時，以 A 身分離開；兩組另建房。
- **輸入**：A POST leave `{"operationId":"op06"}`，原樣重送。 原席首讀之後另案由 C 用自己的有效憑證先試 op08 離開，再由 A 正常離開。
- **觀測通道**：第一回應後 savedGame；原操作重送收據。
- **預期輸出**：resignation，B 勝；重送同收據。 C 回 403 ROOM_FORBIDDEN，第一個有效裁定仍為 A 的認輸。
- **必須不變**：第 1 手第 1 欄；終局後原裁定固定。
- **預期 Red**：首讀尚為 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-14 B 在 A在線 時送 moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST moves、savedGame、members
- **意圖**：防止 moves 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+29，B=T，B 為當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，B 送 POST moves `{"operationId":"op06","gameId":棋局ID,"turnNumber":2,"columnNumber":2}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。 終局首次保存檢查在 GET messages 或另一命令之前。
- **預期輸出**：403 RECONNECT_EXPIRED。timeout，A 勝。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：403 已回傳，首讀仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-15 B 在 A在線 時送 leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST leave、savedGame、members
- **意圖**：防止 leave 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+29，B=T，B 為當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，B 送 POST leave `{"operationId":"op06"}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。 終局首次保存檢查在 GET messages 或另一命令之前。
- **預期輸出**：403 RECONNECT_EXPIRED。timeout，A 勝。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：403 已回傳，首讀仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-16 B 在 A在線 時送 sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST sync、savedGame、members
- **意圖**：防止 sync 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+29，B=T，B 為當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，B 送 POST sync（無本文）。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。
- **預期輸出**：200，room.status=finished，B 的 canAct=false；savedGame=timeout，A 勝。B 時間仍為 T。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：200 的快照回 playing，或 B 的時間變為 T+30。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-17 B 在 A暫離 時送 moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST moves、savedGame、members
- **意圖**：防止 moves 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+20，B=T；B 當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，B 送 POST moves `{"operationId":"op06","gameId":棋局ID,"turnNumber":2,"columnNumber":2}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。
- **預期輸出**：403 RECONNECT_EXPIRED。仍等候，未裁定。 savedGame=in_progress；拒絕回應無房間快照，單憑這兩個觀測不能判定 paused 是否已保存。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：200 且棋步增加為兩手。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-18 B 在 A暫離 時送 leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST leave、savedGame、members
- **意圖**：防止 leave 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+20，B=T；B 當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，B 送 POST leave `{"operationId":"op06"}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。
- **預期輸出**：403 RECONNECT_EXPIRED。仍等候，未裁定。 savedGame=in_progress；拒絕回應無房間快照，單憑這兩個觀測不能判定 paused 是否已保存。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：200 且 B 不在原席，或已保存 resignation。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-19 B 在 A暫離 時送 sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST sync、savedGame、members
- **意圖**：防止 sync 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+20，B=T；B 當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，B 送 POST sync（無本文）。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。
- **預期輸出**：200，room.status=paused，B 的 canAct=false；savedGame=in_progress，兩席未獲勝且 B 時間仍是 T。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：200 但 room.status=playing，B 的 lastSeenAt 變成 T+30。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-20 B 在 同到期 時送 moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST moves、savedGame、members
- **意圖**：防止 moves 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=B=T，B 當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，B 送 POST moves `{"operationId":"op06","gameId":棋局ID,"turnNumber":2,"columnNumber":2}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。 終局首次保存檢查在 GET messages 或另一命令之前。
- **預期輸出**：403 RECONNECT_EXPIRED。void，無勝方。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：落子已拒絕，首讀仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-21 B 在 同到期 時送 leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST leave、savedGame、members
- **意圖**：防止 leave 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=B=T，B 當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，B 送 POST leave `{"operationId":"op06"}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。 終局首次保存檢查在 GET messages 或另一命令之前。
- **預期輸出**：403 RECONNECT_EXPIRED。void，無勝方。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：離開已拒絕，首讀仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-22 B 在 同到期 時送 sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST sync、savedGame、members
- **意圖**：防止 sync 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=B=T，B 當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，B 送 POST sync（無本文）。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。
- **預期輸出**：200，room.status=finished，B 的 canAct=false；savedGame=void，無勝方。B 時間仍為 T。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：快照回 void，首讀卻仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-23 A 在 A在線且輪到A 時送 moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST moves、savedGame、members
- **意圖**：防止 moves 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+29，B=T；於 T 先完成第 2 手欄 2，A 為當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，A 送 POST moves `{"operationId":"op06","gameId":棋局ID,"turnNumber":3,"columnNumber":3}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。
- **預期輸出**：409 GAME_FINISHED，已存 timeout、A 勝。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：200 且增加第 3 手，或保存了不同於 timeout 的結果。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-24 A 在 A在線 時送 leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST leave、savedGame、members
- **意圖**：防止 leave 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+29，B=T，B 為當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，A 送 POST leave `{"operationId":"op06"}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。
- **預期輸出**：200，已存 timeout、A 勝，離開不改判。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：保存成 resignation，勝方 B。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-25 A 在 A在線 時送 sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST sync、savedGame、members
- **意圖**：防止 sync 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+29，B=T，B 為當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，A 送 POST sync（無本文）。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。
- **預期輸出**：200，finished、timeout，A 勝。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：A 看到 playing 或保存的勝方為 B。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-26 A 在 A暫離且輪到A 時送 moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST moves、savedGame、members
- **意圖**：防止 moves 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+20，B=T；於 T 先完成第 2 手欄 2，A 為當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，A 送 POST moves `{"operationId":"op06","gameId":棋局ID,"turnNumber":3,"columnNumber":3}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。
- **預期輸出**：409 GAME_PAUSED，沒有終局，A 未被視為返回。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：200 且增加第 3 手，或 A 的時間變成 T+30。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-27 A 在 A暫離 時送 leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST leave、savedGame、members
- **意圖**：防止 leave 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+20，B=T；B 當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，A 送 POST leave `{"operationId":"op06"}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。
- **預期輸出**：200，仍具資格的 A 認輸，保存 resignation、B 勝。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：已退出但首讀仍為 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、US2-1

#### BE-28 A 在 A暫離 時送 sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST sync、savedGame、members
- **意圖**：防止 sync 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+20，B=T；B 當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，A 送 POST sync（無本文）。
- **觀測通道**：目標回應；立即 savedGame，再 members；首讀前不另送同步。
- **預期輸出**：200，A 返回後 finished、timeout，A 勝；B 的時間仍為 T。
- **必須不變**：一手棋、B 的席位及最後在線時間 T。
- **預期 Red**：A 返回後仍為 paused 或保存 void。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-29 未到期行棋不得續期

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST moves、members
- **意圖**：防止行棋把玩家標記成已返回
- **前置條件**：Fixture「一手棋」；T+4 時兩席仍在線，沒有同步。
- **輸入**：B 送 POST moves `{"operationId":"op06","gameId":棋局ID,"turnNumber":2,"columnNumber":2}`。
- **觀測通道**：回應後首讀 members 和 savedGame。
- **預期輸出**：200，第 2 手第 2 欄，B 的 lastSeenAt 仍為 T。
- **必須不變**：A 的時間、先手與原棋步。
- **預期 Red**：B 的 lastSeenAt 變成 T+4。
- **需求依據**：FR-005、FR-010

#### BE-30 服務重啟後讀回確定棋局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST sync、savedGame、members
- **意圖**：防止換服務程序後失去已確認棋局
- **前置條件**：Fixture「一手棋」；保持同一資料庫；T 時保留原兩席與確認回應。
- **輸入**：停止並重啟 HTTP 程序，T+2 先唯讀再由 B POST sync；另案以七手直勝終局重啟。
- **觀測通道**：重啟後首次 savedGame、members，再讀原席回應。
- **預期輸出**：兩組皆恢復相同房、棋局、原 B 席，前者下一手 2，後者仍為 connect_four、A 勝且無下一手。
- **必須不變**：舊棋步、重啟前的最後在線（首次唯讀時）。
- **預期 Red**：新程序讀不到原房。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### FE-05 隔離後返回或逾期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／O2、O3
- **意圖**：防止原頁斷線後看不到應有盤面與裁定
- **前置條件**：環境「時間」「頁面」；各分支獨立開房，使用 FE-01 的建房準備流程。
- **輸入**：
  1. 開局後 A 點第 1 欄。
  2. 隔離 B 連線，讓 A 保持前景同步，令 B 正好五秒未同步。
  3. 期限前案 T+29.999999 解除隔離並讓 B 重整。期限到達案用另一局，隔離到 T+30 再讓 B 原頁重整。
- **觀測通道**：兩頁 DOM、原席名稱和同步快照；最後在線基準取各案 B 的最後確認。
- **預期輸出**：
  1. 兩頁顯示 A 在第 1 欄底、1 手、B 當前。
  2. A 顯示「等待重連」且鎖盤，盤面仍 1 手。
  3. 期限前案兩頁恢復 playing，B 原席可走第 2 手；到期案兩頁顯示 A 獲勝及逾時，原盤保留且鎖盤。
- **必須不變**：原房、原 B 席、一手棋。
- **預期 Red**：期限前回到空盤。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-06 對局離開顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F3／O3
- **意圖**：防止對手未看到認輸結果
- **前置條件**：環境「頁面」；依 FE-01 的開局步驟另建房，A 已落第 1 欄，兩位原席頁面皆連線。
- **輸入**：A 按「離開房間」後確認「離開將判為認輸」。
- **觀測通道**：B 的結果文字及棋盤各欄。
- **預期輸出**：B 看到「小華獲勝。小明已認輸」與鎖盤。
- **必須不變**：原盤及手數。
- **預期 Red**：B 仍看到可行棋狀態。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-31 B 在 A在線 時送 messages

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止 messages 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+29，B=T，B 為當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，B 送 POST messages `{"operationId":"op06","messageText":"仍在嗎"}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；由仍有會籍的 A GET messages 首讀訊息清單；首讀前不另送同步。 終局首次保存檢查在 GET messages 或另一命令之前。
- **預期輸出**：403 RECONNECT_EXPIRED，GET 不含該筆，savedGame timeout、A 勝。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：403 後首讀仍為 in_progress，或 GET 多一則「仍在嗎」。
- **需求依據**：FR-010、FR-013、FR-015

#### BE-32 B 在 A暫離 時送 messages

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止 messages 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+20，B=T；B 當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，B 送 POST messages `{"operationId":"op06","messageText":"仍在嗎"}`。
- **觀測通道**：目標拒絕回應，首先 savedGame、再 members；由仍有會籍的 A GET messages，期間不發同步。
- **預期輸出**：403 RECONNECT_EXPIRED，GET 不含該筆，savedGame 未裁定且等候。 savedGame=in_progress；拒絕回應無房間快照，單憑這兩個觀測不能判定 paused 是否已保存。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：200 或保存了新訊息，或 B 的時間變成 T+30。
- **需求依據**：FR-010、FR-013、FR-015

#### BE-33 B 在 同到期 時送 messages

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止 messages 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=B=T，B 當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，B 送 POST messages `{"operationId":"op06","messageText":"仍在嗎"}`。
- **觀測通道**：目標拒絕回應，首先 savedGame、再 members；結果已確定後用原席 POST sync 讀訊息快照；先比對首讀結果再發 sync。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame=void、無勝方。首讀後以過期原席 POST sync 取得已裁定快照，messages 不出現「仍在嗎」，members 內原最後在線時間保持 T。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：403 後首讀仍為 in_progress，或已裁定快照多一則「仍在嗎」。
- **需求依據**：FR-010、FR-013、FR-015

#### BE-34 A 在 A在線 時送 messages

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止 messages 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+29，B=T，B 為當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，A 送 POST messages `{"operationId":"op06","messageText":"仍在嗎"}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；由仍有會籍的 A GET messages 首讀訊息清單；首讀前不另送同步。 終局首次保存檢查在 GET messages 或另一命令之前。
- **預期輸出**：200，保留訊息一次且 savedGame 為 timeout、A 勝。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：訊息已保存，首讀卻仍為 in_progress。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-35 A 在 A暫離 時送 messages

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止 messages 於此資格組合漏掉到期結果
- **前置條件**：Fixture「等候超時前提」；A=T+20，B=T；B 當前。 只觸發指定原席的請求。 停止其他客戶端請求。不假設定時器已停；若未能先確認目標請求前未有定時裁定，本案只驗回應及保存狀態。
- **輸入**：T+30，A 送 POST messages `{"operationId":"op06","messageText":"仍在嗎"}`。
- **觀測通道**：目標回應；立即 savedGame，再 members；由仍有會籍的 A GET messages 首讀訊息清單；首讀前不另送同步。
- **預期輸出**：200，保留訊息一次，savedGame 仍未裁定，A 不續期。
- **必須不變**：原先棋步與手數；目標操作不是 sync 時，仍可讀的原席最後在線時間不變。
- **預期 Red**：訊息成功後 A 的時間改為 T+30，或首讀提前顯示 A 勝。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-36 聊天重送只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D3／POST/GET messages、members、savedGame
- **意圖**：防止聊天重送新增重複紀錄
- **前置條件**：Fixture「一手棋」；T+4 時兩席仍在線。
- **輸入**：A 同時兩次送 `{"operationId":"op06","messageText":"你好"}`；B 確認後以 op07 送「換你了」；另案兩個不同鍵同時送；同庫重啟再由原席 GET。
- **觀測通道**：每個收據與 GET messages，HTTP 完成後首讀 members、savedGame。
- **預期輸出**：同鍵回同收據，A 訊息只一筆；依序案兩方皆讀回小明「你好」、小華「換你了」，序號 1、2；不同鍵同時送時兩則皆一筆、兩方排序相同；重啟維持已確認清單。
- **必須不變**：原棋局、盤面、輪次與在線時間。
- **預期 Red**：GET 出現兩筆「你好」，或重啟後原收據所列序號從清單消失。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、SC-004、US3-1

#### BE-37 房外不可讀寫

- **類型**：TDD Slice
- **介面／seam**：B4、D4／GET/POST messages
- **意圖**：防止房碼持有人得到聊天權限
- **前置條件**：Fixture「一手棋」，A 已送 op06、訊息「你好」；C 持同一房碼及 ID、使用自己的憑證。
- **輸入**：C 先 GET messages，再 POST `{"operationId":"op07","messageText":"房外"}`。
- **觀測通道**：C 兩個回應、A 的 GET。
- **預期輸出**：皆 403 ROOM_FORBIDDEN，C 看到 0 則；A 仍只讀到一則。
- **必須不變**：原來的訊息序號、作者、文字。
- **預期 Red**：C GET 回 200 並含「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-38 聊天範圍以 Unicode 碼位判定

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止字數界線以錯誤單位判定
- **前置條件**：Fixture「一手棋」；各組先由 A 送一則「你好」、op06。
- **輸入**：B 用 op07 在獨立房送兩個半形空格、99、100、101 個「😀」。
- **觀測通道**：回應及 A GET。
- **預期輸出**：空格 400 MESSAGE_BLANK，99 與 100 個分別 200 且原字串保存，101 個 400 MESSAGE_TOO_LONG。
- **必須不變**：原先一筆訊息；拒絕組總數仍 1。
- **預期 Red**：100 個「😀」回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、US3-2

#### FE-07 原頁重整仍能讀同序訊息

- **類型**：Acceptance Journey
- **介面／seam**：F4、F2／O4、O2
- **意圖**：防止重整後聊天順序與另一頁不一致
- **前置條件**：Fixture「三名訪客」；照 FE-01 的建房與準備流程開局，A 先下第 1 欄。
- **輸入**：
  1. A 輸入「你好」並送出，再由 B 輸入「<b>將軍</b>」並送出。
  2. B 原頁重整，A 保持連線。
  3. C 用獨立頁面憑證與房碼嘗試讀寫聊天，A 與 B 保持原頁。
- **觀測通道**：兩頁聊天 DOM、盤面、回合；C 的房內訊息 HTTP 回應。
- **預期輸出**：
  1. 兩頁依序看到小明「你好」及小華原樣文字「<b>將軍</b>」，無新增 b 元素。
  2. 兩頁作者、內容、順序相同，B 原位且仍第 2 手。
  3. C 看到零則且送出遭拒，原房無新增訊息。
- **必須不變**：盤面 1 手、B 當前。
- **預期 Red**：B 重整後順序顛倒。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-08 無效訊息保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／O4
- **意圖**：防止使用者送出不合規內容後丟失草稿
- **前置條件**：環境「頁面」；依 FE-07 的開局與送訊息步驟另建房，只先送小明的「你好」。
- **輸入**：各在獨立房填兩個半形空格或 101 個「好」並送出。
- **觀測通道**：聊天輸入、提示、訊息清單。
- **預期輸出**：依序顯示「請輸入訊息」及「訊息最多 100 字」，保留填入字串。
- **必須不變**：原有一則及盤面。
- **預期 Red**：提示出現但草稿被清空。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機前景雙頁確認後 2 秒內同步 | NFR 驗證 | NV-01 | 透過真 HTTP、輪詢及 DOM 重複量測 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03 |
| FR-003 | US1 | BE-04、FE-01 |
| FR-004 | US1 | BE-05、BE-06、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-05、BE-07、DB-06、BE-29 |
| FR-006 | US1 | BE-09、BE-10、FE-01 |
| FR-007 | US1 | BE-03、BE-08 |
| FR-008 | US2 | DB-07、BE-13、BE-27、FE-06 |
| FR-009 | US2 | DB-04、BE-11、FE-05 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、BE-12、BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、FE-05、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36 |
| FR-011 | US2 | DB-04、BE-12、BE-30、FE-05 |
| FR-012 | US3 | BE-34、BE-35、BE-36、BE-38、FE-07 |
| FR-013 | US3 | BE-31、BE-32、BE-33、BE-37、BE-38、FE-07、FE-08 |
| FR-014 | US3 | FE-07 |
| FR-015 | US1、US2、US3 | DB-02、BE-06、DB-03、DB-04、DB-05、DB-06、DB-07、BE-12、BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-30、FE-05、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、FE-07 |
| FR-016 | US1、US2、US3 | DB-01、BE-02、BE-04、BE-05、BE-07、BE-08、BE-13、BE-36 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | BE-05 |
| SC-004 | US2、US3 | BE-30、FE-05、BE-36、FE-07 |
| SC-005 | US3 | BE-37、FE-07 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-02、BE-03 |
| US1-3 | US1 | BE-04、FE-01 |
| US1-4 | US1 | BE-05、BE-06、FE-01、FE-02 |
| US1-5 | US1 | BE-07 |
| US1-6 | US1 | BE-09、BE-10、FE-01 |
| US1-7 | US1 | BE-03、BE-08 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | BE-13、BE-27、FE-06 |
| US2-2 | US2 | BE-11、FE-05 |
| US2-3 | US2 | BE-12、BE-30、FE-05 |
| US2-4 | US2 | BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-28、FE-05 |
| US3-1 | US3 | BE-36、FE-07 |
| US3-2 | US3 | BE-37、BE-38、FE-07、FE-08 |
| US3-3 | US3 | FE-07 |

FR-002、FR-007、FR-016、SC-003 的房鎖、准入及收據由後端核對，雙頁一般入口無法保證送達競爭。FR-014 的 DOM、FR-017、FR-018 與 NFR-001/SC-002 由前端測試組取得實際畫面證據，後端無呈現及可見延遲觀測。

## 風險與未涵蓋

- OpenAPI 未訂同時符合數個錯誤分支時的狀態細節；以單一非法條件驗證，使用者提示未定原文處按行為判讀。
- Reference 沒有可執行應用，真 HTTP 的時鐘與排程接線、MySQL 交易及 Chromium 延遲須待各 seam 建立後執行。只憑前後快照無法證明兩個並行命令的實際取得房鎖順序。
- 原子性先以重送、同庫重啟和已確認結果讀回驗證。完整的操作中途失敗、定時交易回滾仍缺公開且可控制的故障點。
- 既有人機策略細節無可用依據，FE-03 只測模式可玩及共同遊戲規則，電腦選欄只按合法性判定。


### 反向檢查與候選取捨

| 受保護結果與可掩蓋的錯誤 | 候選、選用及有效斷言 |
| --- | --- |
| 准入收據或最後空席重複，後來失效或離開使成員數看似正確 | 原角色在 F1、HTTP、Service.create/join、Store.registerRoom/joinRoom；使用 DB-01 Admission 和 BE-02 的各回應及首個 members，無離開介入。createRoom/addMember 僅資料建置，缺同等收據。 |
| 準備首席誤開局、二席開兩局、離開漏清準備，補位後畫面看似正常 | F1／B1／Service.ready／Store.ready 可開局，createGame 缺原席準備。BE-04 先斷言首席無局，再逐次比對 game.id，BE-08 在補位前首讀 members，能使 ready=true 失敗；Store.leave 和 HTTP leave 同作用，HTTP 保留接線。 |
| 錯誤回應之後仍多寫棋步，或重送原收據卻多扣一手 | F2、B2、Service.play、Store.play 以同角色行棋，OnlineRoom.play 只證計算，addMove 不檢資格。BE-05/BE-07 在同步前先唯讀 moves/savedGame，無其他合法寫入；一手多顆或拒絕後多一手即失敗。 |
| 連四最後一格錯判和局、先存錯終局再被另一處更新 | BE-09/BE-10 讀每手與首次 savedGame，等時間固定且不發離開。OnlineRoom.finish/resign 或到期評估可寫結果，均非行棋等價。HTTP 和 FE-01 分別保留傳輸與兩頁。 |
| 下一次同步修復回退，延後 DOM 讀取會誤判 | FE-02 在發出下一次交付前讀 DOM，已覆蓋兩種來源。服務快照與其他 HTTP 命令不能代替前端的套用回應。 |
| 五秒暫停由排程先寫；拒絕後其他 sync 恢復盤面 | B3 sync、Service.sync、Store.sync、Store.assessRooms、Service.assessRooms 都可評估，OnlineRoom.evaluate 只算，moves 驗資格。BE-11 用門檻前、恰到與略過值，讀首回應再送 moves；這能證公開行為，定時器誰先寫仍未證。DB-03 只驗獨立評估。 |
| 到期落子拒絕碼正確，交易卻遺失裁定；A/B 資格互換可能先遇輪次檢查 | BE-14/17/20 用 B 當前原席，BE-23/26 由 A 當前，分別達到前提。F2、HTTP、Service.play 與 Store.play 可送真正落子；OnlineRoom.play/evaluate 分別是規則／時間計算、addMove 只存棋步，均不保護原角色裁定交易。選 DB-06，同角色雜湊、手數及期限，無 HTTP context，首讀 savedGame/members。再次代入漏存反例，timeout/void 組的 in_progress 直接失敗。等待組只驗未裁定、未動盤與不續期，Store 讀取不足以證明此前已寫 paused。保留所有 HTTP 案以驗實際授權、回應與整合。 |
| 到期離開被拒但漏存裁定；具資格且在線者離開先誤判認輸；仍在期限但暫離者合法離開 | BE-15/18/21 與 BE-24/27 分開；F3、HTTP、Service.leave、Store.leave 可送授權離開，OnlineRoom.resign/finish 無到期前提或交易。DB-07 選帶相同憑證雜湊及 Clock 的 Store.leave，排除排程，首讀檢裁定與有效席位；若先認輸，應為 A 勝卻見 B 勝。HTTP 驗回應與終局不翻轉。釋座後 members 排除原席，未能單靠此觀測證明離房者底層時間完全未動。 |
| 到期 sync 看起來帶正確裁定，排程已先寫；過期者的時間被更新、仍有資格者返回未續期 | BE-12/16/19/22/25/28 保留 HTTP 效果。F3 返回、HTTP、Service.sync、Store.sync 可做原席返回；assessRooms/evaluate 無來訪人、OnlineRoom.checkIn 不保存資料、join 不能恢復原席。DB-04/05 無 HTTP context，首次觀測由 members 的最後在線及 savedGame 的終局抓到；直接 Store 不證 Bearer 或頁面復原。 |
| 發訊被拒仍須裁定，後續 GET 讀空但排程替該命令補寫裁定；合格 A 發訊不可變成返回 | BE-31–35 根據發起者資格、在線／暫離／雙到期比對。F4 與 HTTP POST messages 為已知寫入候選，GET messages 只讀，sync/assessRooms 可補裁定但非聊天。Reference 沒有 Service/Store 的聊天命令，不能虛構等價入口。留 HTTP，先比 savedGame/members，另以 GET 核對消息。若背景已先寫，這些案不能單獨證明聊天在回應前完成裁定；若可排除背景，漏存會在首讀失敗。 |
| B 過期 A 暫離，B 的嘗試不能續期，之後 A 在自己期限內返回；兩席都到期作廢 | BE-17–19、BE-26/28、BE-32 與 BE-20–22/33 使用等價初值的獨立房，直接案 DB-05–07 在不送第二同步的環境首讀。A 的合法返回只由 sync 完成，GET 不能完成。A 的返回可能掩蓋 B 先前漏寫等待，因此等待持久化仍未歸因。 |
| 終局競合、持久化回復、訊息排序 | 已確認後的命令需保留原裁定；BE-07、BE-13、BE-24、BE-30 保護原終局。BE-36 先核收據及 GET 再同庫重啟，BE-37/38 先由房內 GET 檢查拒絕未存；FE-07 DOM 保護不解析標記。僅同時起跑不能辨認鎖順序，固定時間不等於停排程。 |
| 真實玩家可用控制及兩秒同步 | FE-01/03/04/05/06/07/08 分別保留畫面、角色及內容觀測。NV-01 起點為成功而非點擊；只有真同源前景房的 DOM 更新能判定。 |

- `OnlineRoomStore.savedGame/moves/members` 的唯讀能力來自 research.md §3 與其 Store 摘錄的 SELECT 路徑。客戶端 sync 可能續期或裁定，不能用於首次取證。直接啟動資料庫並由 Store 接收連線，依 `OnlineTestEnvironment` 摘錄可不啟動 HTTP context。較小 seam 的交易動作只有宣告，實際等效仍待實作驗證。
- BE-14–28、BE-31–35 的 HTTP 定時干擾源是 `OnlinePresenceScheduler` online profile。測試環境的 startHttp 使用該 profile，沒有禁用、逐步執行或查出寫入者的公開能力證據。目標請求歸因需獨立排除定時器或證明實際提交順序；保留可驗整合效果，不把先看到終局當成歸因。
- BE-17/18/32 若回應無快照，savedGame 只能讀到 in_progress，members 只讀席位與時間，缺在首次同步前唯讀 room.status 的公開入口。BE-19/26 驗等待可見結果，仍不能倒推拒絕操作已先保存等待。
- BE-33 的到期聊天拒絕先唯讀核對裁定，再使用已裁定原席快照核對未新增。GET 仍受會籍限制。缺少聊天公開 Store 命令與 HTTP 定時控制時，無法單獨驗證拒絕聊天引起的提交。
