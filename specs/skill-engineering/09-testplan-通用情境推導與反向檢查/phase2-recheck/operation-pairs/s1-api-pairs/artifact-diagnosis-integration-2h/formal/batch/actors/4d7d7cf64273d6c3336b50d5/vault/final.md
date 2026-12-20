# Test Plan: 四子棋線上雙人對戰

**Spec**: specs/001-connect-four-online/spec.md  
**Plan**: specs/001-connect-four-online/plan.md

## 測試範疇

- **規劃依據**：功能規格、介面盤點、REST 合約、資料模型、畫面規劃及技術研究。
- **納入**：三個 User Story 的受保護結果、原模式回歸、MySQL 持久一致性、雙前景頁同步門檻。
- **不納入**：
  - 公開配對、會員、排行、對戰技能、線上再戰或單方重開、跨裝置接管和歷史清單，皆非首版範疇。所有 FR、NFR、SC 均有案例，未能獨立證明的子效果列於風險。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 提供有權雙席、可觀測的棋局與已確認棋步。 |
| 2 | US2 離線後在期限內續局 | US1 | 從有權雙席及已確認第一手開始，比較原位與終局。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 對同一棋局驗證聊天不動盤及到期後的讀寫限制。 |

- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、info.description | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers、JaCoCo：公開 Store 與真 MySQL、HTTP 整合 | `mvn -f connect-four/backend/pom.xml -Ponline-tests verify` |
| 前端 | F1、F2、F3、F4 | Playwright Chromium：畫面、雙頁驗收 | `npm --prefix connect-four/frontend run test:e2e`（待測試指令建置） |

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

共通取證見下列說明，各故事另列公開入口、可抓到與不能抓到的結果。

- **操作與觀測**：B2 落子、B3 離房／同步、B4 訊息 POST（含重播）以及背景評估均可能改寫到期結果。畫面按鈕走相同 HTTP；輪詢與重整會另外觸發同步。`savedGame`、`moves`、`members` 是不寫業務狀態的首讀（研究 §3）；`GET` 訊息只讀聊天，不續期、不改棋局，不能取代棋局首讀。`sync` 不是唯讀。Store 讀值不證明持久房間 `status`、完整收據或 HTTP 權限。
- **隔離選擇**：D2／D3 的 `OnlineRoomStore.play`、`leave`、`sync` 使用相同原席憑證雜湊、操作識別／摘要（適用時）、棋局與時間，連獨立真資料庫。研究 §3–4 與公開建構子支持獨立連線及時間輸入；操作效果由案例驗證。這組驗原席業務交易，不替代 HTTP 的 Bearer 解析、路由、回應或畫面。接 Authorization 的 Service 宣告不足以證明可獨立組裝並隔離排程；`assessRooms` 只驗背景評估，不能代表原席命令。領域 `play`、`resign`、`finish`、`evaluate`、`checkIn` 無同一授權與提交證據；`snapshot`、`away`、`expired` 不執行同一操作。直接建房、准入、建局、寫步只建立前提，不替代期限命令。B4 無已確認的等價 Service／Store 命令。
- **首讀順序**：期限 HTTP 案在指定基線後停其他客戶端、輪詢及使用者操作；除寫明的準備事件外，只送目標請求，回應後先讀保存狀態，再做明列的後續同步或觀察。排程仍可能先寫或於回應至首讀間寫，故 HTTP 保護回應及整合結果，不單憑首讀歸因。獨立 Store 案沒有 HTTP 程序、排程、頁面或其他寫入者；若遷移需要啟動應用，時間推進前完成並關閉。推進時間後、目標呼叫前先唯讀基線，呼叫完成（包括拒絕）後用獨立連線首讀；不重試、固定等待或事後修復。

## 測試資料與環境

### 環境

- **資料庫**：每案從隔離的 MySQL 8.4 `connect_four_test` 空資料開始並套用遷移；同案重啟 HTTP 沿用資料庫。獨立 Store 使用同一隔離 MySQL 的連線，該組案例不啟動 HTTP 應用。
- **識別**：小明、小華、小美持各自高熵 Bearer。Store 使用原 Bearer 雜湊及請求摘要。UUID n 指有效固定值 `40000000-0000-4000-8000-0000000000nn`，nn 為十進位兩位的 n；多手棋使用每手不同 UUID（100 起，用末十二位表示）；房、棋局、會員 ID 取自成功回應或 Store 建立時的識別值。
- **時間**：邊界案例 t=0 固定 2026-12-13T00:00:00Z，t 為相對秒，微秒依 D3。開局後兩席在 t=0 各同步一次以建立共同基線。無關時間的後端案例維持 t=0。research.md §3–4 證實參考環境可控制 Clock、跨 HTTP 重啟與注入資料連線。HTTP 排程的實際啟用與隔離未經驗證。
- **先手**：受控先手預設小明，準備案例另以小華驗證另一合法輸出。紅黃席與原會員 ID 取自建房、入房回應。
- **雙頁**：測試用 Chromium 的兩個獨立瀏覽器情境，以原頁重整保留原席。瀏覽器連正式測試 HTTP 與獨立資料庫，測試前後端埠採 research.md §2 的 5194、8194。候選服務與畫面尚待開發。
- **同步量測**：兩頁連線並在前景，在同一主機、不加網路延遲、使用實際時鐘與前景每秒同步。以共用單調時基從小明落子成功確認到小華畫面出現新棋及回合記錄一次時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 小明房 | PLAN01、小明原席 | 依 DB-01 對公開 Store 以 PLAN01 及小明身分建房。 | US1 DB-01 之後 |
| 小明房 | 小明獨占等候房 | 小明 UUID 1、nickname=小明，POST /api/online/rooms；保存回傳 ID 與房碼。 | US1 BE-01 之後 |
| 小美原席 | 小美本人在另一個獨立等候房 | 小美以自己 Bearer、UUID 3、暱稱小美 POST /api/online/rooms；保存所回房及席位識別。 | US1 BE-05 之後 |
| 雙席等候 | 小明與小華未準備 | 在「小明房」用 UUID 2、nickname=小華、原 code，POST /api/online/rooms/join。 | US1 BE-03 之後 |
| 空盤對局 | 雙席、空棋盤、小明先手 | 在「雙席等候」分別以 UUID 4、5 POST /api/online/rooms/{roomId}/ready。 | US1 BE-06 之後 |
| 一手棋局 | 欄 1 底格小明棋，輪到小華 | 在「空盤對局」用 UUID 7、原 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves；畫面案可用「線上雙人」建房、加入、雙方準備，小明按欄 1。 | HTTP 自 US1 BE-09；雙頁自 US1 FE-01，均於該案之後 |
| 七手終局 | 小明直連四獲勝 | 在「空盤對局」以新操作 UUID 依序交替下 1,2,1,2,1,2,1，從首手起手數遞增。 | US1 BE-17 之後 |
| Store 期限時序 | 小明紅席、小華黃席，已確認欄 1 一手，兩席 t=0 | 由「Store 小明房」依 DB-02 加入小華並開局；小明用 `OnlineRoomStore.play` 以原席雜湊、UUID 7、該請求摘要、原 gameId、第 1 手欄 1、t=0 確認一手，留存原回傳；兩原席用 `OnlineRoomStore.sync` 在 t=0 同步，以 `members` 與 `savedGame` 確認基線。 | US2 DB-03 之後；DB-03 自環境建立並確認本表的基線 |
| 期限時序 | 原 HTTP 雙席 t=0、一手棋局及原落子收據 | 自「一手棋局」保留 UUID 7 的成功收據；各席用原 Bearer 在 t=0 POST /api/online/rooms/{roomId}/sync，以唯讀查詢確認基線。 | US2 BE-24 之後；BE-24 自「一手棋局」建立並確認此基線 |
| 在線對手 | 小明 t=0、小華 t=26 | 從相應期限基線，只在 t=26 以小華原席同步一次，用 `members` 確認時間。若另有兩手前提，先在 t=0 建兩手，再進此步。 | Store 自 US2 DB-03、HTTP 自 US2 BE-24 之後 |
| 暫離對手 | 小明 t=0、小華 t=10 | 從相應期限基線，只在 t=10 以小華原席同步一次，用 `members` 確認時間。若另有兩手前提，先在 t=0 建兩手，再進此步。 | Store 自 US2 DB-04、HTTP 自 US2 BE-34 之後 |
| 到期方原本當前 | 兩手未終局，小明應下第 3 手 | 於相應一手期限基線的 t=0，由小華原席用 UUID 11、原 roomId／gameId、第 2 手欄 2 落子；Store 組用原席雜湊與該請求摘要。確認原棋局未終局且只增加這一步，再依案例讓小華同步。 | Store 自 US2 DB-05、HTTP 自 US2 BE-24 之後 |
| 已有訊息 | 一手棋局及小明「你好」一筆 | 在「一手棋局」以小明 UUID 9、messageText=你好 POST /api/online/rooms/{roomId}/messages，保存原收據。 | US3 BE-44 的「你好」資料組之後 |
| 原兩筆訊息 | 小明「你好」序號 1、小華「收到」序號 2 | 自「已有訊息」，小華用 UUID 11、messageText=收到 POST /api/online/rooms/{roomId}/messages。 | US3 BE-51 之後 |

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

- 等於採型別和值逐一比較；棋盤逐格、收據逐欄。恰好指基數及成員相符；有指定順序時以案中列序為準。保留、仍、不變表示與先前明列的基線相等。
- 口語「空」指欄位約定空值，JSON 的 null 及 [] 分別比較；不含表示回應全文無指定受保護訊息或欄位；≤ 含門檻；狀態集合僅接受列出的值。畫面文字以可見內容比對，按鈕可用指可被操作。身分、房碼及系統產生的識別依來源引用。

### US1 與朋友從建房玩到終局

- **Independent Test**：FE-01。

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 模式選單、等候房、欄按鈕、棋盤 | F1、F2 | 雙頁接線、落子可用性、同步時效及模式回歸 | 失敗前後實際存入何值 |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1 | 准入、請求重送與競爭、唯一開局 | 未觀測的部分寫入 |
| POST /api/online/rooms/{roomId}/moves | B2 | 輪次、手數、重力、連四、重播及拒絕 | HTTP 回應單獨不能證明資料已提交 |
| POST /api/online/rooms/{roomId}/leave | B3 | 原身分離席與房碼生命週期 | 停機後資料是否還原 |
| OnlineRoomStore.registerRoom、members、createGame、addMove、savedGame、moves | D1、D2 | 原席、實際棋步與已存棋局（research.md §3） | 直接寫入的 setup 不證明 HTTP 授權；唯讀邊界不產生裁定 |

#### DB-01 建房保存原座位

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`members`
- **意圖**：防止建房收據確認後查無席位。
- **前置條件**：環境「資料庫」與「識別」。
- **輸入**：以小明的 roomId、房碼 `PLAN01`、memberId、憑證雜湊、操作 UUID 1、相同請求摘要及 t=0 呼叫 `registerRoom`。
- **觀測通道**：回傳 Admission 與 `members(roomId)`。
- **預期輸出**：Admission 的房與會員 ID 等於輸入，members 恰好一席，為小明且未準備。
- **必須不變**：無。此前資料庫為空。
- **預期 Red**：回傳 Admission 後讀到零席。
- **需求依據**：FR-001、FR-015

#### DB-02 保存的棋局可重建

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.createGame`、`addMove`、`savedGame`、`moves`
- **意圖**：防止保存後漏讀已確認棋步。
- **前置條件**：Fixture「Store 小明房」；以 `addMember` 將小華加為黃席，確認結果為 true。
- **輸入**：以測試 gameId 與小明 memberId 在 t=0 建局，以 `addMove` 寫第 1 手欄 1。
- **觀測通道**：`savedGame(roomId)`、`moves(gameId)`、寫入前後的 `members(roomId)`。
- **預期輸出**：棋局 ID 與先手等於輸入，棋步恰好為第 1 手欄 1，結果為 in_progress，勝方為空。
- **必須不變**：存入前後兩席相同，以 `members(roomId)` 取證。
- **預期 Red**：重讀棋步為空。
- **需求依據**：FR-015

#### BE-01 原建房請求重送

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止重送產生新房。
- **前置條件**：環境「資料庫」「識別」。
- **輸入**：小明以 UUID 1、暱稱小明建房，再送完全相同請求。
- **觀測通道**：兩次回應與 `members(roomId)`。
- **預期輸出**：兩次 201 且收據、房 ID、房碼與座位相同，members 恰好為小明。
- **必須不變**：首次建立的席位與房碼。
- **預期 Red**：第二次取得不同房 ID。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 重用操作識別改暱稱

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止同一操作識別接受不同輸入。
- **前置條件**：Fixture「小明房」。
- **輸入**：小明以 UUID 1 改暱稱為小美建房。
- **觀測通道**：HTTP 回應和原房 `members(roomId)`。
- **預期輸出**：409，code 等於 OPERATION_CONFLICT。
- **必須不變**：原房小明席位及暱稱。
- **預期 Red**：201 且回傳另一筆操作。
- **需求依據**：FR-016

#### BE-03 同房加入與原操作重播

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止重送加入重新分席。
- **前置條件**：Fixture「小明房」。
- **輸入**：小華以 UUID 2、暱稱小華與原房碼加入，並重送。
- **觀測通道**：兩次回應與 `members(roomId)`。
- **預期輸出**：兩次 201 且收據相等，room.id 等於小明房 ID，youMemberId 等於小華收據會員 ID，房內恰好兩個不同席位。
- **必須不變**：小明原席位保留。
- **預期 Red**：重送回另一會員 ID。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-04 競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止兩個併行加入都取得最後空席。
- **前置條件**：Fixture「小明房」。
- **輸入**：小華 UUID 2 與小美 UUID 3，各以自己的暱稱及同房碼送加入，安排請求重疊。
- **觀測通道**：兩回應與 `members(roomId)`。
- **預期輸出**：恰好一個 201 與一個 409 ROOM_FULL；席位恰好是小明與成功請求者。
- **必須不變**：小明席位及暱稱。
- **預期 Red**：兩次 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-05 同操作識別競爭不同目標

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止跨房競爭提交兩份共用收據鍵的加入。
- **前置條件**：Fixture「小明房」；小美用 UUID 3 建另一空席房。
- **輸入**：小華用 UUID 2 及暱稱小華，同時向兩個房碼各發一個加入。
- **觀測通道**：兩回應及兩房 `members(roomId)`。
- **預期輸出**：恰好一個 201，另一個 409 OPERATION_CONFLICT，只有成功房新增小華席位。
- **必須不變**：兩房原房主及座位。
- **預期 Red**：兩次 201，兩房都新增小華。
- **需求依據**：FR-016

#### BE-06 雙席準備只建立一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止同時與重複準備建立多局。
- **前置條件**：Fixture「雙席等候」。
- **輸入**：各用獨立新房，分別固定先手為小明及小華。小明 UUID 4、小華 UUID 5 併行準備；兩次回應後先確認保存的唯一棋局，再由小華同 UUID 重送。
- **觀測通道**：三回應，重送前後用 `savedGame(roomId)` 比對同一棋局。
- **預期輸出**：三次 200，小華兩份收據相等。已開局快照與已存棋局 ID 一致，盤面 42 格空、手數 0，當前會員與受控先手一致。
- **必須不變**：兩個原席相同，由快照取證。
- **預期 Red**：重送後 game ID 不同。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 離開等候房釋位並清準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止空席釋出後留有前一輪準備。
- **前置條件**：Fixture「雙席等候」；小明 UUID 4 準備，回應房仍 waiting 且小明 ready=true。
- **輸入**：小華 UUID 6 離開；首次讀取後小美以 UUID 3 和原房碼加入。
- **觀測通道**：離開 HTTP 回應；先讀 `members(roomId)` 再看加入回應。
- **預期輸出**：離開 200；首次只讀到小明且未準備；小美 201 取得可用席。
- **必須不變**：小明的會員 ID 與原席位。
- **預期 Red**：首次讀仍為 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-08 清空等候房使原碼失效

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止最後一席離開後舊碼仍可准入。
- **前置條件**：Fixture「小明房」。
- **輸入**：小明用 UUID 6 離開；小美用 UUID 3、暱稱小美及原房碼加入。
- **觀測通道**：兩次 HTTP 回應。
- **預期輸出**：離開 200；加入 404，code 等於 ROOM_NOT_FOUND。
- **必須不變**：無。離開會移除唯一有效席位。
- **預期 Red**：舊碼加入回 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-09 合法落子依重力換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止首手沒有在最低空格確認。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明 UUID 7，原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：200，lastMove 為欄 1 底列 1 的小明棋；棋盤恰好一顆，moveCount=1、turnNumber=2、currentMemberId 為小華，保存第 1 手欄 1。
- **必須不變**：先手、小明小華的原會員 ID 與棋局 ID。
- **預期 Red**：棋子出現在第 6 列。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-10 同一落子併行重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一手併行重送重複保存。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明兩次併行送 UUID 7、原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：兩次 200 且 receipt 相等；只保存第 1 手欄 1。兩快照手數 1，新行棋者小華。
- **必須不變**：棋局 ID、先手與結果 in_progress。
- **預期 Red**：保存兩手或出現不同收據。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-11 不同操作競爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止兩個不同操作同時占用一個手數。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明用 UUID 7 和 8 併行，分別送原 gameId、turnNumber=1、columnNumber=1 和 2。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：恰好一次 200，另一次 409（手數已變且已換手，觀察 code 為 STALE_TURN 或 WRONG_TURN）；只存成功收據的那一欄。
- **必須不變**：先手及結果 in_progress。
- **預期 Red**：兩次都確認。
- **需求依據**：FR-005、FR-016

#### BE-12 拒絕錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤玩家的請求被確認。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小華 UUID 8，原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：409，code 等於 WRONG_TURN。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-13 拒絕舊手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊手數的請求被確認。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：小華 UUID 8，原 gameId、turnNumber=1、columnNumber=2。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：409，code 等於 STALE_TURN。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-14 拒絕舊棋局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊棋局的請求被確認。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明 UUID 8，另一有效 UUID 當 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：409，code 等於 STALE_TURN。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-15 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄的請求被確認。
- **前置條件**：Fixture「空盤對局」；交替落六手欄 3，以唯讀查詢記錄原值。
- **輸入**：小明 UUID 8，原 gameId、turnNumber=7、columnNumber=3。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：409，code 等於 COLUMN_FULL。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-16 拒絕越界

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界的請求被確認。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明 UUID 8，原 gameId、turnNumber=1，分案測 columnNumber=0 與 8。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：400，code 等於 INVALID_COLUMN。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

BE-17 至 BE-22 的欄序列均以最後一手為目標操作：先在 t=0 依序完成除末手外的合法棋步，要求處理至此未終局，以 `savedGame`、`moves` 記錄原棋步前綴；末手回應後先讀提交結果、末手欄位與手數，逐手比對保存前綴，期間不送其他命令。按重力及輪替驗算：BE-17 末手補欄 1 第 4 列；BE-18 補欄 4 第 1 列；BE-19、BE-20 的底起列序均為 1、2、3、4，方向互為鏡像。BE-21 末手小華補欄 6 第 6 列，滿盤仍無連四；BE-22 末手小華補欄 5 第 6 列，和欄 4 第 5 列、欄 3 第 4 列、欄 2 第 3 列相連。

#### BE-17 直連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「直連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,1,2,1,2,1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：第 7 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=7，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。
- **必須不變**：同一棋局、先手及第 6 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-18 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「橫連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,1,2,2,3,3,4。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：第 7 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=7，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。
- **必須不變**：同一棋局、先手及第 6 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-19 左低右高斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「左低右高斜連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,2,3,5,3,3,4,5,4,6,4,4。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：第 13 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=13，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。
- **必須不變**：同一棋局、先手及第 12 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-20 左高右低斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「左高右低斜連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 7,6,6,5,3,5,5,4,3,4,2,4,4。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：第 13 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=13，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。
- **必須不變**：同一棋局、先手及第 12 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-21 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「滿盤無連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 7,4,7,6,1,7,6,7,4,3,2,4,5,7,7,2,4,4,2,5,4,2,6,1,2,1,2,5,3,6,3,5,3,6,1,3,5,1,1,3,5,6。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：第 42 手回 200，room.status=finished，game.result=draw，winnerMemberId=null、moveCount=42，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。
- **必須不變**：同一棋局、先手及第 41 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-22 末格連四優先

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「末格連四優先」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 6,4,2,2,3,3,6,6,7,2,6,4,6,5,7,6,7,4,3,3,3,1,4,7,1,1,3,7,7,4,2,4,2,2,1,1,5,5,5,1,5,5。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：第 42 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小華 ID、moveCount=42，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。
- **必須不變**：同一棋局、先手及第 41 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-23 終局拒絕新落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局再接受一手。
- **前置條件**：Fixture「七手終局」。
- **輸入**：小華 UUID 8，以該 gameId 送 turnNumber=8、columnNumber=2。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：409，code 等於 GAME_FINISHED。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。
- **預期 Red**：保存第 8 手。
- **需求依據**：FR-005、FR-006、US1-5

#### MV-01 首手確認後交棒給對手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止已確認首手後伺服器仍將同一席列為當前行棋者。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明原 Bearer、UUID 7、原 gameId、第 1 手欄 1。
- **觀測通道**：HTTP 快照及 `moves(gameId)` 首讀。
- **預期輸出**：200，moveCount=1、turnNumber=2、currentMemberId=小華；只保存第 1 手欄 1。
- **必須不變**：原棋局、先手、雙席、結果 in_progress。
- **預期 Red**：首手及棋步正確，但快照 currentMemberId 仍為小明。
- **需求依據**：FR-004、FR-005、US1-4

#### AU-01 他房合法席不能準備本房

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止把他房合法席當成本房會員。
- **前置條件**：Fixture「雙席等候」「小美原席」。用 `members` 記錄目標房兩席未準備，`savedGame` 查無棋局。
- **輸入**：小美 Bearer 與 UUID 12 對目標雙席房準備。
- **觀測通道**：HTTP、目標房 `members` 與 `savedGame` 首讀。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：兩席未準備，未建棋局。
- **預期 Red**：準備被確認或原席被改為準備。
- **需求依據**：FR-016

#### AU-02 他房合法席不能替本房落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止他房合法席在本房取得行棋授權。
- **前置條件**：Fixture「空盤對局」「小美原席」。
- **輸入**：小美 Bearer、UUID 12、目標 gameId、第 1 手欄 1。
- **觀測通道**：HTTP、`savedGame` 與 `members` 首讀。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：保存空盤、未終局、原席及其最後在線。
- **預期 Red**：回 200 或首次唯讀多一手。
- **需求依據**：FR-016

#### AU-03 他房合法席不能觸發本房離席

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止以他房身分觸發本房離席或其認輸效果。
- **前置條件**：Fixture「空盤對局」「小美原席」。
- **輸入**：小美 Bearer、UUID 13、目標 roomId。
- **觀測通道**：HTTP、目標 `members`、`savedGame` 首讀。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：雙席、原最後在線、空盤及 in_progress。
- **預期 Red**：回 200 或讀到原席被釋出、棋局被裁為 resignation。
- **需求依據**：FR-016

#### FE-01 兩頁下完七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／模式選單、棋盤、同步
- **意圖**：防止線上模式不能由兩個獨立頁面玩到同一終局。
- **前置條件**：環境「雙頁」「先手」「同步量測」。
- **輸入**：
  1. 小明選「線上雙人」，填「暱稱」小明，按「建立房間」。
  2. 小華在另一頁選「線上雙人」，填自己的暱稱和所見房碼，按「加入房間」。
  3. 兩頁各按一次「準備」。
  4. 小明下欄 1，記錄成功確認至小華看見更新的時間。
  5. 小華開始交替下欄 2、1、2、1、2、1，每手等待兩頁確認。
- **觀測通道**：兩頁的房碼、席位、棋盤格、手數、回合文字、各欄是否可用；落子確認時間與對手畫面時間。
- **預期輸出**：
  1. 小明看到房碼、自己座位及「等待朋友加入」。
  2. 兩頁房碼相同，均看到小明與小華及自己的座位。
  3. 兩頁顯示同一空盤和 0 手，只小明頁可落子。
  4. 小華頁在 ≤2 秒顯示欄 1 底格的小明棋、1 手及「輪到你了」。
  5. 兩頁均顯示「小明獲勝」、7 手、小明在欄 1 底四格，且全部欄位停用。
- **必須不變**：原房碼及雙方座位持續一致，以兩頁所見比對。
- **預期 Red**：小華看到不同盤面、未及時換手，或任一頁第七手後仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到低版本不能回退

- **類型**：TDD Slice
- **介面／seam**：F2／同房同步與棋盤
- **意圖**：防止舊同步回應把新棋步消掉。
- **前置條件**：環境「雙頁」；由原兩頁建房、準備，兩頁確認空盤。保留此時小華一次真實同房同步的手數 0 回應，尚未交付小華頁。
- **輸入**：小明下欄 1；令小華先收手數 1 的較高 revision，確認棋盤與回合後才交付保存的舊回應。
- **觀測通道**：已知交付順序及公開畫面；舊回應處理完成即讀棋盤、手數與欄按鈕，在下一份更新交付前完成。
- **預期輸出**：手數等於 1，欄 1 底格仍顯示小明棋，且小華頁的合法欄仍可按。
- **必須不變**：當前行棋者為小華。
- **預期 Red**：頁面降為 0 手。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人保留模式

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口取代同機輪替。
- **前置條件**：環境「雙頁」的小明新頁。
- **輸入**：選「同機雙人」，依序下欄 1 和欄 2。
- **觀測通道**：棋盤與回合。
- **預期輸出**：前兩手由紅黃交替落在欄 1、2 底格，模式選單入口仍可返回。
- **必須不變**：無。此前位於選單。
- **預期 Red**：第二手顏色未換。
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰保留模式

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口破壞人機對局。
- **前置條件**：環境「雙頁」的小明新頁。
- **輸入**：選「人機對戰」，在玩家回合下欄 1。
- **觀測通道**：棋盤與電腦席位、欄按鈕。
- **預期輸出**：玩家棋落欄 1 底格，電腦行棋期間停用輸入，接著出現一顆合法電腦棋並交回合，且玩家棋仍在欄 1 底格。
- **必須不變**：無，輸入前尚未落第一顆棋。
- **預期 Red**：電腦未下棋或可在電腦回合插入玩家棋。
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤主題

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房與棋盤
- **意圖**：防止線上對局使用錯誤的棋子識別與配色。
- **前置條件**：Fixture「一手棋局」；小華在欄 2 下第 2 手。
- **輸入**：在兩頁查看棋盤、席位文字與字體。
- **觀測通道**：可見樣式、棋色、字型與文字名稱。
- **預期輸出**：背景 #0B1630、紅棋 #F76472、黃棋 #FFD15C，字型宣告為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif。盤與兩席都有可讀名稱。
- **必須不變**：查看前後棋盤及手數相等。
- **預期 Red**：棋子顏色無法區分。
- **需求依據**：FR-018、US1-8

#### FE-06 第三訪客看到房滿原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止房滿拒絕被顯示成成功。
- **前置條件**：環境「雙頁」；依 FE-01 建房與加入後停在等候雙席，不按準備；新開小美頁。舊碼資料組另建一個等候房，小明作唯一席離開，保留該房碼。
- **輸入**：小美填暱稱，分別在獨立資料組用原雙席房碼或已關房碼，按「加入房間」。
- **觀測通道**：小美頁與仍存在的原雙席房。
- **預期輸出**：雙席房顯示「房間已滿」；已關房顯示「找不到房間，或房碼已失效」；均不入房。
- **必須不變**：小明與小華仍在原座位。
- **預期 Red**：小美頁顯示自己已入房。
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局

- **Independent Test**：FE-07。

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁重整、等待重連提示、離開確認 | F3 | 正確顯示原座位或終局並鎖盤 | 誰寫入裁定 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 真憑證、回應形狀、返回、終局 | 排程可能先寫入相同結果 |
| OnlineRoomStore.assessRooms、members、savedGame | D2、D3 | 以單獨時鐘觸發的延期裁定及已提交資料 | Controller 接線、排程實際啟用 |
| OnlineRoomStore.play、leave、sync | D2、D3 | 具原憑證雜湊與實際 MySQL 的操作結果 | Bearer 解析及 HTTP 映射；命令實作效果待案例證實 |

#### DB-03 依歷史在線狀態完成延後評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止遲到的評估以當下雙方皆過期覆蓋原已生效的勝負。
- **前置條件**：環境「資料庫」「時間」與獨立 Store 隔離；依「Store 期限時序」建立並確認兩席 t=0 及唯一棋步，再由小華於 t=26 同步。到 t=56、呼叫前先讀 in_progress、無勝方、原棋步和 t=0／26。
- **輸入**：把 Clock 直接移到 t=56，執行一次 `assessRooms(Clock)`。
- **觀測通道**：首讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：result=timeout，winner 等於小華 ID。
- **必須不變**：棋步及最後在線小明 t=0、小華 t=26。
- **預期 Red**：首讀仍是 in_progress、未保存裁定，或誤判 void 且無勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-04 雙方到期才作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`
- **意圖**：防止第一席到期時把暫離對手提前判勝。
- **前置條件**：Fixture「Store 期限時序」；小華於 t=10 同步。每次移鐘後、呼叫前先讀保存基線：未終局、無勝方、原棋步及原時間。t=30 保存結果只判斷尚無終局，不據此斷言 paused 已持久化。
- **輸入**：設 Clock 為 t=30 執行一次評估，取得首讀後設為 t=40 再評估。
- **觀測通道**：每次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：t=30 result=in_progress，winner 為空；t=40 result=void，winner 為空。
- **必須不變**：棋步及兩席最後在線 t=0、t=10。
- **預期 Red**：t=30 已有 timeout，或 t=40 仍未作廢。
- **需求依據**：FR-010、US2-4

以下資料層案例採 Seams 的獨立 Store 隔離與首讀順序。每筆資料重建自己的基線；輸入時間到點後，呼叫前與呼叫後各讀 `savedGame`、`members`，保存原棋步、先手、席位及最後在線供逐欄比較。表中的「一手／兩手」分別指欄 1／欄 1、2，均為未終局；未特列者不改。Store 回傳只依公開型別觀察，不指定 HTTP 映射或未宣告的例外。

#### DB-05 門檻前的落子確實保存

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止早於五秒門檻的合法棋步沒有保存。
- **前置條件**：Fixture「Store 期限時序」；小華原席 t=4 同步。
- **輸入**：小華原席雜湊、UUID 8、其請求摘要、原 roomId／gameId、第 2 手欄 2、t=4.999999。
- **觀測通道**：回傳及獨立 `savedGame`、`members` 首讀。
- **預期輸出**：返回已確認落子，保存棋步恰好兩手。
- **必須不變**：首手、原席、先手、結果 in_progress、最後在線 t=0／4。
- **預期 Red**：首讀仍只一手。
- **需求依據**：FR-005、FR-009、FR-010

#### DB-06 門檻上的落子不保存

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止五秒暫離門檻上的落子被接受。
- **前置條件**：Fixture「Store 期限時序」；小華原席 t=4 同步。
- **輸入**：小華原席雜湊、UUID 8、其請求摘要、原 roomId／gameId、第 2 手欄 2、t=5。
- **觀測通道**：回傳或拒絕及獨立 `savedGame`、`members` 首讀。
- **預期輸出**：沒有確認第 2 手。
- **必須不變**：只一手，無終局，原席及最後在線 t=0／4。
- **預期 Red**：首讀多出第 2 手。
- **需求依據**：FR-005、FR-009、FR-010

#### DB-07 在線對手勝負由落子交易保存

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止新落子受拒時沒有保存已生效的逾時勝負。
- **前置條件**：Fixture「Store 期限時序」「在線對手」；到期小明資料組用「到期方原本當前」，小華資料組用一手局；首讀確認尚未保存終局。
- **輸入**：在各自房的 t=30，以小明／小華原席雜湊、UUID 8 及相應請求摘要，原 roomId／gameId，分別送第 3 手欄 3／第 2 手欄 2。
- **觀測通道**：`play` 結果與獨立 `savedGame`、`members` 首讀。
- **預期輸出**：均無新棋步確認；保存 timeout，小華勝。
- **必須不變**：各自原棋步、先手、席位及最後在線 t=0／26。
- **預期 Red**：拒絕但保存仍為 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-08 暫離對手的落子不形成終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止把落子當成返回而在等待中判勝。
- **前置條件**：Fixture「Store 期限時序」「暫離對手」；到期小明資料組兩手，小華資料組一手，同 DB-07 的輪次設置。
- **輸入**：t=30，原兩席各在其獨立資料組用 UUID 8、對應摘要及原 roomId／gameId 送第 3 手欄 3／第 2 手欄 2。
- **觀測通道**：`play` 結果與獨立 `savedGame`、`members` 首讀。
- **預期輸出**：兩者均未確認新步。
- **必須不變**：in_progress、無勝方、原棋步、先手、席位及時間 t=0／10。
- **預期 Red**：小華落子被當成返回，首讀 timeout；或原步數已有增加。
- **需求依據**：FR-005、FR-009、FR-010、US2-4

#### DB-09 到期方離房不能釋位

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止新離房請求替到期席完成離席。
- **前置條件**：Fixture「Store 期限時序」，各自建立「在線對手」與「暫離對手」，未存終局。
- **輸入**：t=30，小明原席雜湊、UUID 6、該離房摘要、原 roomId、當時 Clock。
- **觀測通道**：獨立 `members`、`savedGame` 首讀。
- **預期輸出**：席位仍有小明；在線組保存 timeout、小華勝；暫離組仍 in_progress、無勝方。
- **必須不變**：棋步、先手、原席及在線時間 t=0／26 或 t=0／10。
- **預期 Red**：首讀缺小明；在線組若因拒絕略過逾時，首讀也是失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-10 在線勝方離席不變更逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止合資格勝方離席覆蓋已生效的逾時結果。
- **前置條件**：Fixture「Store 期限時序」「在線對手」；一組尚未保存終局；對照組在 t=30 先用 DB-03 的公開評估入口保存 timeout、小華勝並首讀確認。
- **輸入**：t=30，小華原席雜湊、UUID 6、其離房摘要、原 roomId、當時 Clock。
- **觀測通道**：`leave` 回傳與獨立 `savedGame`、`members` 首讀。
- **預期輸出**：小華不在有效席位，兩組均保存 timeout、小華勝。
- **必須不變**：原棋步與先手、小明原席及 t=0；既存終局組結果與勝方不變。
- **預期 Red**：首讀仍有小華，或結果改為 resignation。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-11 暫離方直接離席才判認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止仍合資格的暫離席離房被當成同步返回。
- **前置條件**：Fixture「Store 期限時序」「暫離對手」。
- **輸入**：t=30，小華原席雜湊、UUID 6、其離房摘要、原 roomId、當時 Clock。
- **觀測通道**：獨立 `savedGame`、`members` 首讀。
- **預期輸出**：小華已離席，保存 resignation、小明勝。
- **必須不變**：原棋步、先手與小明 t=0 及原席。
- **預期 Red**：只釋位仍 in_progress，或錯判 timeout、小華勝。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### DB-12 到期前同步恢復原席

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止可返回的原席在期限前沒有報到。
- **前置條件**：Fixture「Store 期限時序」「在線對手」。
- **輸入**：小明雜湊、原 roomId、Clock t=29.999999。
- **觀測通道**：`sync` 回傳以及獨立 `members`、`savedGame` 首讀。
- **預期輸出**：回到小明原席，回傳房為 playing；小明時間更新到 t=29.999999。
- **必須不變**：小華 t=26、雙席、原棋步及 in_progress。
- **預期 Red**：小明 lastSeenAt 仍為 t=0。
- **需求依據**：FR-010、FR-011、US2-3

#### DB-13 原席同步提交已生效的 timeout

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止同步返回前略過應有的歷史逾時勝負。
- **前置條件**：Fixture「Store 期限時序」「在線對手」；呼叫前尚未保存終局。
- **輸入**：各獨立房用原 roomId 與當時 Clock：小明 t=30、小華 t=30、小明 t=56。每組只送該席的首次同步。
- **觀測通道**：`sync` 回傳及獨立 `savedGame`、`members` 首讀。
- **預期輸出**：均保存 timeout、小華勝；不返回可行棋房。
- **必須不變**：棋步、先手、席位；小明 t=0，未送同步的小華維持 t=26；到期小明同步不使任何席位續期。
- **預期 Red**：首讀仍 in_progress，或延後組誤判 void。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 到期席同步不能把等待變成終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止到期席的同步被當成返回。
- **前置條件**：Fixture「Store 期限時序」「暫離對手」。
- **輸入**：t=30 原 roomId、小明原席雜湊和當時 Clock。
- **觀測通道**：`sync` 回傳及獨立 `savedGame`、`members` 首讀。
- **預期輸出**：可觀察的返回房為 paused。
- **必須不變**：保存 in_progress、無勝方，兩席與最後在線 t=0／10、原棋步。
- **預期 Red**：小明時間變成 t=30 或回傳 playing。
- **需求依據**：FR-010、US2-4

#### DB-15 合資格暫離席同步返回才判勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止原席返回後仍不保存對手已到期的裁定。
- **前置條件**：Fixture「Store 期限時序」「暫離對手」。
- **輸入**：t=30 原 roomId、小華原席雜湊及當時 Clock。
- **觀測通道**：獨立 `savedGame`、`members` 首讀。
- **預期輸出**：保存 timeout、小華勝，且小華最後在線為 t=30。
- **必須不變**：小明 t=0、原席與原棋步。
- **預期 Red**：小華仍為 t=10，或首讀仍 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-16 到期原落子重播不重做

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止到期重播路徑重做原落子或略過應生效的期限判定。
- **前置條件**：Fixture「Store 期限時序」，各設「在線對手」及「暫離對手」並取保存基線。本案只適用於 Store 承接同一原落子重播的邊界；若無該入口，按風險段落保留 HTTP 證據，不用新命令代替。
- **輸入**：t=30 小明以原雜湊、原 roomId、UUID 7、原請求摘要、原 gameId、第 1 手欄 1 呼叫一次。
- **觀測通道**：原操作回傳與獨立 `savedGame`、`members` 首讀。
- **預期輸出**：回傳原落子結果；在線組已存 timeout、小華勝；暫離組 in_progress、無勝方。HTTP 收據和受限快照由 BE-33、BE-40 驗證。
- **必須不變**：原第 1 手、先手、兩席與時間 t=0／26 或 t=0／10。
- **預期 Red**：首讀多一手，或在線組仍未保存 timeout。
- **需求依據**：FR-010、FR-016、US2-4

期限 HTTP 案及其隔離對照：BE-24 → DB-12；BE-26／27 → DB-05／06；BE-28／29 → DB-07；BE-34／35 → DB-08；BE-30／36 → DB-09；BE-31 → DB-10；BE-37 → DB-11；BE-32／42 → DB-13；BE-38 → DB-14；BE-39 → DB-15；BE-33／40 → DB-16（須承接同一重播）。BE-27 後續同步僅驗可見暫停；BE-31／37 首讀還有小華席位即失敗；BE-39 首讀缺小華報到時間 t=30 或未保存 timeout 即失敗。BE-33／40 以原收據逐欄對照當前快照，兩者不混用；含真實聊天的遮蔽另由 BE-61 取證。

#### BE-24 同步可在期限前原位返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚差一微秒才到期就拒絕原身分返回。
- **前置條件**：從 Fixture「一手棋局」按「期限時序」建立並以 `members`、`savedGame` 確認基線；小華在 t=26 同步並確認時間；停止服務，在同一資料庫重啟。
- **輸入**：t=29.999999，小明用原 Bearer 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=playing，youMemberId=小明 ID，原 gameId、moveCount=1、欄 1 底格仍為小明棋、currentMemberId=小華，canAct=true；首讀原第 1 手欄 1，小明 lastSeenAt 從 t=0 變為 t=29.999999。
- **必須不變**：小華最後在線 t=26、舊棋步和原座位。
- **預期 Red**：改發新席位或只給受限快照。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-25 房碼無法接管原座位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證憑房碼取得原會員席位。
- **前置條件**：Fixture「期限時序」，t=6；小美只知道房碼與測試觀測用房間 ID。
- **輸入**：小美使用自己的 Bearer、UUID 3、暱稱小美以房碼加入，再嘗試同步。
- **觀測通道**：HTTP 回應和 `members(roomId)`。
- **預期輸出**：加入遭 409 拒絕，同步 403 ROOM_FORBIDDEN；小美不在成員清單。
- **必須不變**：兩個原成員與座位。
- **預期 Red**：同步回 200 且回傳原席。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-26 落子於暫離門檻前

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止五秒門檻前錯誤拒絕落子。
- **前置條件**：Fixture「期限時序」；小華 t=4 同步。
- **輸入**：t=4.999999，小華 UUID 8，原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，盤面與存檔增加第 2 手欄 2。
- **必須不變**：兩席最後在線 t=0、t=4，結果 in_progress。
- **預期 Red**：門檻前回 GAME_PAUSED。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-27 落子於暫離門檻即時

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止五秒門檻仍確認落子。
- **前置條件**：Fixture「期限時序」；小華 t=4 同步。
- **輸入**：獨立房各在 t=5 與 t=5.000001，以小華原 Bearer、UUID 8、原 gameId、turnNumber=2、columnNumber=2 落子。
- **觀測通道**：HTTP 回應後先讀 `savedGame(roomId)`、`members(roomId)`，其間不送其他請求；隨後另讀小華同步的可見狀態，不作首讀證據。
- **預期輸出**：兩組各 409 GAME_PAUSED；後續同步呈現 paused 與原棋盤。
- **必須不變**：在首讀中仍僅第 1 手欄 1，先手、棋局 ID、雙席及最後在線 t=0／4 不變。
- **預期 Red**：門檻時存下第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-28 到期的小明原本當前，對手在線時拒絕新落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止原本輪到的到期席仍能行棋。
- **前置條件**：Fixture「期限時序」「到期方原本當前」「在線對手」。
- **輸入**：t=30，小明原 Bearer 送 UUID 8、原 gameId、turnNumber=3、columnNumber=3。
- **觀測通道**：HTTP 回應與 `savedGame(roomId)`、`members(roomId)` 的非改寫首讀。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝。DB-07 只對獨立 Store 操作取證，不歸因於此 HTTP 請求。
- **必須不變**：前兩手欄 1、2、先手、棋局、兩席及 lastSeenAt t=0／26。
- **預期 Red**：讀到第 3 手，或首讀無應有的 timeout。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-29 小華於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_FINISHED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-30 小明於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-31 小華於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，原離席成功，小華席次已釋出；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存棋步與小明席次保留；確認小華已離席，不以 members 讀離席者時間。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-32 小明於在線對手逾期裁定情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：獨立房分別在 t=30、t=30.000001 小明憑原 Bearer 同步，不送 body。
- **觀測通道**：回應後依序首讀 `savedGame(roomId)`、`members(roomId)`，其間無其他測試請求。
- **預期輸出**：兩組各 200、status=finished、canAct=false；game.result=timeout、game.winnerMemberId=小華，`savedGame` 首讀同一結果與勝方。
- **必須不變**：第 1 手欄 1、先手、棋局 ID、原席及最後在線 t=0／26。
- **預期 Red**：受限回應表面正確，但獨立首讀沒有 timeout 或小明最後在線被更新。
- **需求依據**：FR-010、US2-4

#### BE-33 小明於在線對手逾期裁定情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小明送 完整重送 UUID 7、第 1 手欄 1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-34 到期的小明原本當前，對手暫離時拒絕新落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止等待中接受已到期的原當前席棋步。
- **前置條件**：Fixture「期限時序」「到期方原本當前」；小華於 t=10 同步並確認時間，此後無其他請求。
- **輸入**：t=30，小明原 Bearer 送 UUID 8、原 gameId、turnNumber=3、columnNumber=3。
- **觀測通道**：HTTP 回應及 `savedGame(roomId)`、`members(roomId)` 首讀；持久化對照為 DB-08。
- **預期輸出**：403 RECONNECT_EXPIRED。
- **必須不變**：前兩手欄 1、2、先手、棋局、原席、時間 t=0／10；in_progress、無勝方。
- **預期 Red**：首讀多一手，或過早寫出終局。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-35 小華於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_PAUSED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### BE-36 小明於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-37 小華於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、離席成功；保存結果為 resignation，小明 ID。
- **必須不變**：小明最後在線 t=0 及第 1 手原位；小華已離席。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### BE-38 小明於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明送 不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=paused、canAct=false、game.moveCount=1；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-39 小華於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華送 不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=finished、game.result=timeout、game.winnerMemberId=小華 ID；`members` 首讀小華最後在線 t=30，`savedGame` 首讀 timeout、小華勝。
- **必須不變**：小明最後在線 t=0、原棋步與座位。
- **預期 Red**：回應顯示小華獲勝，但保存仍 in_progress 或小華時間仍 t=10。
- **需求依據**：FR-010、US2-4

#### BE-40 小明於另一席暫離情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明送 完整重送 UUID 7、第 1 手欄 1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=paused、canAct=false；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-41 正常對局的原席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中離席沒有保存認輸結果。
- **前置條件**：Fixture「期限時序」，t=1 從小明原憑證送操作。
- **輸入**：小明 UUID 6 離開；在首次回應與兩個唯讀查詢完成後，才原樣重送。
- **觀測通道**：首次回應後、重播前讀 `savedGame(roomId)` 與 `members(roomId)`；另比對兩次 HTTP 回應。t=1 的排程不能替原席判認輸。
- **預期輸出**：首次讀 result=resignation、勝方小華，小明已離席；兩次 200 且 receipt 相等，重播 room=null。
- **必須不變**：保留原棋步、小華席位及其最後在線。
- **預期 Red**：離開 200 但第一次查詢仍 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-42 遲到回應仍依原期限勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止停機後第一次請求將已生效的勝負判成作廢。
- **前置條件**：Fixture「期限時序」；小華 t=26 同步，然後停機；t=56 用同一資料庫重啟。
- **輸入**：小明使用原憑證 t=56 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=finished，canAct=false，game.result=timeout，winnerMemberId=小華；首讀保存相同裁定。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：回 void 或改寫小明在線時間。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-43 已裁定連四後離開不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開覆寫已有的終局。
- **前置條件**：Fixture「七手終局」，t=1。
- **輸入**：小明 UUID 6 離開。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，小明已離席，保存的結果仍為 connect_four，勝方小明。
- **必須不變**：7 手棋步及原勝方。
- **預期 Red**：保存結果變成 resignation。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### FE-07 隔離後從原頁返回並觀察逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原分頁重整、等待與終局
- **意圖**：防止原頁失去續局或合理終局。
- **前置條件**：Fixture「一手棋局」；環境「雙頁」及「時間」，原頁都採實際建立並保存自己的席位。
- **輸入**：
  1. t=0 確認兩頁原席同步均完成，只隔離小明頁，控制未排定的同步不送達；小華在 t=4 完成同步、t=5 取得首個暫停畫面，嘗試下欄 2。
  2. t=24 確認小華已同步，t=25 恢復小明連線並重整原頁；確認小明首次原席同步完成且雙頁恢復回合後，才再次隔離小明。
  3. 以該次小明確認在線為 T；小華在 T+26 完成同步，在 T+30 完成同步後讀首個逾時畫面。兩次同步間隔以確認事件與受控時鐘安排。
- **觀測通道**：兩頁畫面、欄按鈕和棋盤；小華的時點同步回應。
- **預期輸出**：
  1. 小華頁顯示「等待重連」，欄 2 不可使用，已確認棋盤仍為一手。
  2. 小明恢復原座位；兩頁仍只有欄 1 底部原有的棋，輪到小華。
  3. 小華顯示自己獲勝及對手逾時，所有欄位停用。
- **必須不變**：棋局與座位的原身分、原第 1 手與手數。
- **預期 Red**：重整後從空盤開始，或在逾時前無法返回、到期後仍開放落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 認輸後對手頁停止落子

- **類型**：TDD Slice
- **介面／seam**：F3／「離開房間」
- **意圖**：防止對手看不到認輸。
- **前置條件**：Fixture「一手棋局」；原兩頁已顯示棋局。
- **輸入**：小明按「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁的狀態文字、棋盤和欄控制。
- **預期輸出**：小華顯示「小華獲勝。小明已認輸」，棋欄全停用。
- **必須不變**：欄 1 底列原棋及原手數。
- **預期 Red**：小華仍可選欄。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

- **Independent Test**：FE-09。

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁聊天室、文字內容、重整 | F4 | 原字串、發訊者、順序、可見權限 | 拒絕時是否曾寫入再修復 |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages | B4、D4 | 發訊、權限、排序、持久讀回 | 研究沒有可確認的公開 Store 聊天方法；不能單靠 HTTP 排除排程先裁定 |
| POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members | B3、D2、D3 | 受限快照與首次唯讀棋局、最後在線 | sync 是可能另寫狀態的命令；Store 讀取不觀察聊天收據 |

#### BE-44 訊息的字數與原文保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止按 UTF-16 長度錯誤拒絕合規 Unicode 碼位。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：各用獨立房，小明用 UUID 9 分別發送 1、99、100 個「😀」，另用獨立房發「你好」建立可重播的原始訊息基線。
- **觀測通道**：發訊回應、原席 GET 及 `savedGame(roomId)`。
- **預期輸出**：均 200，messages 恰好一筆，原文與暱稱相等，sequenceNumber=1。
- **必須不變**：原棋步與行棋者保留。
- **預期 Red**：100 個 emoji 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、FR-015、US3-1

BE-45～BE-50 在 t=0 取基線，回應後不先同步。先以原身分 GET 比對清單，另首讀 `savedGame`、`moves`、`members` 確認原棋步、結果及具資格席位時間；有成功房間快照時，比對回應的原行棋者，不以 Store 讀值替代回合。拒絕案以既有訊息、棋步與席位首讀驗證未寫入。

#### BE-45 拒絕MESSAGE_BLANK

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小明以 UUID 10 發送兩個 ASCII 空格。
- **觀測通道**：HTTP 回應；立即由原席 GET，讀 `savedGame(roomId)`。
- **預期輸出**：400，code 等於 MESSAGE_BLANK。
- **必須不變**：只保留原本那一筆訊息、原棋步與結果。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-46 拒絕MESSAGE_TOO_LONG

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小明以 UUID 10 發送101 個「好」。
- **觀測通道**：HTTP 回應；立即由原席 GET，讀 `savedGame(roomId)`。
- **預期輸出**：400，code 等於 MESSAGE_TOO_LONG。
- **必須不變**：只保留原本那一筆訊息、原棋步與結果。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-47 房外訪客無法讀取

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證取得房內訊息能力。
- **前置條件**：Fixture「已有訊息」；小美未入房。
- **輸入**：小美憑自己的 Bearer 讀取清單。
- **觀測通道**：小美 HTTP 回應、原身分 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：原訊息內容與順序。
- **預期 Red**：回 200 或揭露「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-48 房外訪客無法發送

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證取得房內訊息能力。
- **前置條件**：Fixture「已有訊息」；小美未入房。
- **輸入**：小美憑自己的 Bearer 送 UUID 10、messageText=「房外」。
- **觀測通道**：小美 HTTP 回應、原身分 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：原訊息內容與順序。
- **預期 Red**：回 200、揭露「你好」，或合法原席首個清單多出「房外」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-49 並行重送訊息只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊重送多存一筆。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小華併行送 UUID 10、messageText=「收到」兩次。
- **觀測通道**：兩次回應、原身分 GET。
- **預期輸出**：兩次 200 且原 receipt 相等，清單依序為「你好」、「收到」，序號 1、2。
- **必須不變**：第一筆原發訊者與內容。
- **預期 Red**：GET 讀到兩筆「收到」。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-50 兩個發訊者併行取得各自順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同房併行寫入共用同一訊息序號。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：小明以 UUID 9 送「你好」，小華以 UUID 10 併行送「收到」。
- **觀測通道**：兩次回應，雙方各 GET 一次。
- **預期輸出**：兩次 200，雙方清單相同，序號恰好依序為 1、2，每筆對應回應的正確發訊者與原文。
- **必須不變**：無既有訊息；兩頁的棋步與回合保留。
- **預期 Red**：兩回應回報相同序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-51 重啟後原席原順序讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟遺失訊息或打亂同房順序。
- **前置條件**：Fixture「已有訊息」；小華 UUID 10 接著發「收到」。
- **輸入**：停止 HTTP 再用同一資料庫重啟，在 t=1 先用兩位原席 Bearer 各 GET 一次校驗訊息清單，再分別同步驗原身分與棋局。
- **觀測通道**：首批原席 GET 回應及後續兩份快照。
- **預期輸出**：各為 200，原房與原席 ID 相同，棋步及手數仍為第 1 手欄 1；按序讀到小明「你好」及小華「收到」。
- **必須不變**：已確認房、席位、棋步、結果及訊息順序。
- **預期 Red**：重啟後只剩一筆訊息。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

BE-52～BE-60 採無客戶端干擾的 HTTP 期限基線：先在 t=0 確認兩原席同步及保存棋步，按案例只讓小華於 t=26 或 t=10 報到，取 `members` 當作最後在線基線。目標命令回應後，先讀 `savedGame` 與 `members` 才由小華 GET；不得以同步取代首讀。B4 無已查證可隔離的寫入入口：過期 POST 的 timeout 整合結果可能由排程先提交，in_progress 只證明無終局；不得據此宣稱目標 POST 提交了裁定或保存了 paused。合法小華的快照可含原訊息，其 Red 是錯拒、漏存／多存、續期、已確認棋步改動或出現錯誤裁定，並非看到有權讀的舊訊息。BE-56／57、BE-60 從「原兩筆訊息」起始，收據內小明本人原文允許保留，但小華的原文不得出現在到期者回應。

#### BE-52 到期聊天：小明、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED，回應不含聊天；首讀保存 timeout、小華勝。
- **必須不變**：小華首個 GET 只有原筆；原棋步、先手、棋局、兩席及 lastSeenAt t=0／26。
- **預期 Red**：403 但小華 GET 多出「新訊息」或保存值仍沒有 timeout。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-53 到期聊天：小華、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，新增序號 2；保存 timeout、小華勝；小華首個清單按序是「你好」「新訊息」。
- **必須不變**：原棋步、先手、棋局、兩席及 lastSeenAt t=0／26；原筆原文與發訊者。
- **預期 Red**：發訊雖成功，首讀小華 lastSeenAt 變成 t=30 或未保存應有的 timeout。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-54 到期聊天：小明、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED，回應不含聊天。
- **必須不變**：小華首個 GET 只有原筆；保存 in_progress、無勝方、原棋步、先手、棋局、兩席及 lastSeenAt t=0／10。
- **預期 Red**：403 但小華 GET 多出「新訊息」，或首讀成為終局。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-55 到期聊天：小華、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，新增序號 2，room.status=paused；小華首個清單按序是「你好」「新訊息」。
- **必須不變**：保存 in_progress、無勝方；原棋步、先手、棋局、兩席及 lastSeenAt t=0／10；原筆原文與發訊者。
- **預期 Red**：發訊成功但小華時間變成 t=30 或保存結果變為 timeout。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-56 到期聊天：小明、對手在線、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止在線對手已勝時，重播原收據夾帶當前聊天清單。
- **前置條件**：Fixture「原兩筆訊息」「在線對手」，留存小明 UUID 9 首次 200 收據；雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，受限 room 的 canAct=false、messages=[]、status=finished；保存結果為 timeout、小華勝。小華首個 GET 恰有序號 1 的小明「你好」及序號 2 的小華「收到」；重播回應不含「收到」。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
- **預期 Red**：即使原收據正確，room 包含任一原聊天、小華 GET 多一筆、時間被續期，或首讀未保存 timeout。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-57 到期聊天：小明、對手暫離、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止處於等待時重播原收據夾帶當前聊天清單。
- **前置條件**：Fixture「原兩筆訊息」「暫離對手」，留存小明 UUID 9 首次 200 收據；雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，room.canAct=false、room.messages=[]、status=paused；保存結果為 in_progress，無勝方。小華首個 GET 恰有序號 1 的小明「你好」及序號 2 的小華「收到」；重播回應不含「收到」。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
- **預期 Red**：即使原收據正確，room 含任一原聊天、小華 GET 多一筆、時間被續期，或首讀已有勝方。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-58 到期後讀聊天不能改寫已保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止已裁定房間的到期聊天讀取改變受保護的保存值。
- **前置條件**：Fixture「已有訊息」「在線對手」；以小明 t=30 同步建立受限終局，用 `savedGame`、`members` 確認 timeout、小華勝與 t=0／26；用小華 GET 確認唯一原訊息。時鐘停 t=30。
- **輸入**：小明原 Bearer GET，不送 body。
- **觀測通道**：回應，唯讀 `savedGame`、`members`，接著由小華 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含原訊息。
- **必須不變**：timeout、小華勝、原棋局、棋步、席位、t=0／26 及唯一原訊息。
- **預期 Red**：即使回應 403，首讀已保存的裁定或時間仍被改寫。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-59 等待期間的到期聊天讀取不變更棋局

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期讀取在等待中寫成新的結果。
- **前置條件**：Fixture「已有訊息」「暫離對手」；小明 t=30 同步建立受限等待，先確認 paused 回應、`savedGame` 尚未終局、`members` 時間 t=0／10 及小華 GET 的原訊息。時鐘停 t=30。
- **輸入**：小明原 Bearer GET，不送 body。
- **觀測通道**：回應，唯讀 `savedGame`、`members`，接著小華 GET；不再同步以推論 GET 的效果。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含原訊息。
- **必須不變**：保存 in_progress、無勝方、原棋步、原席與 t=0／10；小華仍讀到唯一原訊息。
- **預期 Red**：403 但保存了勝方或小明時間變為 t=30。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-60 到期同步只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期身分從同步讀取原聊天室。
- **前置條件**：Fixture「原兩筆訊息」；獨立房分別於 t=10、26 僅確認小華同步。
- **輸入**：各在 t=30 小明用原憑證同步，沒有其他探測命令。
- **觀測通道**：回應後立即讀 `savedGame(roomId)` 與 `members(roomId)`，再由小華 GET。
- **預期輸出**：均為 200，canAct=false、messages=[]；t=10 組回應 paused 且無終局，t=26 組回應 finished 且保存 timeout、小華勝。小華 GET 仍依序讀到「你好」「收到」。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：小明快照包含原訊息或時間被續期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-61 到期落子重播不從當前快照揭露聊天

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3、D4／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法重取原棋步收據時夾帶目前聊天室。
- **前置條件**：Fixture「原兩筆訊息」；保留小明原 UUID 7 成功落子收據；自 t=0 期限基線分房，只讓小華在 t=10 或 t=26 報到，停輪詢。
- **輸入**：t=30 小明完全重送原 Bearer、UUID 7、原 gameId、第 1 手欄 1。
- **觀測通道**：HTTP 回應、`savedGame`、`members` 首讀，最後由小華 GET 清單。
- **預期輸出**：原 200 及原收據；room.canAct=false、messages=[]，按 t=10／26 資料組分別為 paused／finished。回應不含任一聊天原文。
- **必須不變**：上一手、先手、原席、兩席最後在線及小華所見的原兩筆訊息順序。
- **預期 Red**：原收據正確，但當前快照包含「收到」。
- **需求依據**：FR-010、FR-013、FR-016、US3-2

#### BE-62 原席從已確認終局讀回棋步與聊天

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／同步與訊息清單
- **意圖**：防止重啟讀回終局時遺失棋步、結果或訊息順序。
- **前置條件**：Fixture「七手終局」；在 t=0 以各自原席用 UUID 9、11 先後傳小明「你好」、小華「收到」，保存房、席、棋局、結果和訊息順序。
- **輸入**：同一資料庫重啟 HTTP，t=1 由兩原席先各 GET，再同步。
- **觀測通道**：兩個原席 GET、兩次同步回應及 `savedGame`。
- **預期輸出**：200；同房、各自原席；保存 7 手原欄序，兩快照原棋盤、moveCount=7、connect_four、小明勝，清單依序為小明「你好」、小華「收到」。
- **必須不變**：原房、原席、棋局、棋步、結果及訊息。
- **預期 Red**：訊息皆在但原棋局結果退回 in_progress。
- **需求依據**：FR-011、FR-015、SC-004

#### FE-09 兩席通訊、原頁重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4／房內聊天與房外訊息讀取
- **意圖**：防止雙頁聊天不能依原順序恢復並隔離房外。
- **前置條件**：Fixture「一手棋局」；兩個原頁已看到該手，另開小美新頁。
- **輸入**：
  1. 小明在聊天送「你好」。
  2. 小華送「收到」。
  3. 重整小華原頁並等待顯示原房。
  4. 用小美房外身分讀取該房聊天室。
- **觀測通道**：原兩頁聊天清單、暱稱、盤面與輪替；房外頁及 GET 回應。
- **預期輸出**：
  1. 兩頁都看到小明「你好」，共一則。
  2. 兩頁清單依序為小明「你好」、小華「收到」。
  3. 原頁依同序讀回兩筆並仍為原席。
  4. 小美看到零則該房訊息，GET 為 403 ROOM_FORBIDDEN。
- **必須不變**：兩房內頁原棋盤、原手數與輪到小華的狀態。
- **預期 Red**：原頁重整後訊息亂序，或小美看見任一訊息。
- **需求依據**：FR-012、FR-013、FR-015、SC-005、US3-1、US3-2

#### FE-10 標記字串只以純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止聊天室把文字解讀成標記。
- **前置條件**：Fixture「一手棋局」；同房兩個原頁。
- **輸入**：小明送 `<b>將軍</b>`。
- **觀測通道**：小華頁的訊息文字及呈現。
- **預期輸出**：訊息逐字顯示 `<b>將軍</b>`。
- **必須不變**：盤面與當前回合。
- **預期 Red**：只看見粗體「將軍」，遺失標記字面值。
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 對手在 2 秒內看到已確認的一手及新回合 | Acceptance Journey 斷言 | FE-01 | 單一時間上限，可直接判定。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-04、BE-08、FE-06 |
| FR-003 | US1 | BE-06、FE-01 |
| FR-004 | US1 | BE-09、MV-01、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-09～BE-16、BE-23、MV-01、DB-05～DB-08、BE-26～BE-29、BE-34 |
| FR-006 | US1 | BE-17～BE-23、FE-01 |
| FR-007 | US1 | BE-07、BE-08 |
| FR-008 | US2 | DB-10、DB-11、BE-31、BE-37、BE-41、BE-43、FE-08 |
| FR-009 | US2 | DB-05、DB-06、DB-08、BE-26、BE-27、BE-35、FE-07 |
| FR-010 | US2、US3 | DB-03～DB-16、BE-24、BE-26～BE-40、BE-42、BE-43、FE-07、BE-52～BE-61 |
| FR-011 | US2、US3 | DB-12、BE-24、BE-25、BE-42、FE-07、BE-51、BE-62 |
| FR-012 | US3 | BE-44、BE-49～BE-57、FE-09 |
| FR-013 | US3 | BE-44～BE-48、BE-52～BE-61、FE-09 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-13、BE-24、BE-42、FE-07、BE-44、BE-49～BE-51、BE-62、FE-09 |
| FR-016 | US1、US2、US3 | BE-01～BE-06、BE-10、BE-11、AU-01～AU-03、DB-09、DB-10、DB-16、BE-25、BE-30、BE-33、BE-36、BE-40、BE-41、BE-43、BE-49、BE-50、BE-52～BE-57、BE-61 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-10 |
| SC-004 | US2、US3 | BE-24、BE-51、BE-62 |
| SC-005 | US3 | BE-47、BE-48、FE-09 |

跨故事驗收：原房、原席、棋步、結果及訊息整組持久讀回由 BE-62 斷言，BE-24／51 與 FE-07／09 各保護重啟或原頁返回的可見子結果。權限與操作最多一次由 BE-01～BE-06、BE-10／11、AU-01～AU-03、BE-25、BE-41、BE-47～BE-50、BE-56／57 取證；原終局不覆寫由 BE-43、DB-10 驗證。

只有後端案例涵蓋的 FR-007、FR-016 與 SC-003，其儲存、授權、併行或重播斷言需要精確請求與首次唯讀結果，畫面不提供資料來源歸因。FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 的呈現、整合旅程或畫面計時只由前端驗證；API 不含畫面呈現與出現時間。SC-004 的完整帶訊息狀態比對由 HTTP 及保存讀取驗證，雙頁旅程只驗各自的續局或聊天子結果。

## 風險與未涵蓋

- **期限寫入者**：HTTP 執行環境可能有定時評估；即使 Clock 固定、沒有其他客戶端、首讀不寫，仍缺能排除排程或逐筆識別寫入者的公開證據。BE-24、BE-26～40、BE-42 保留傳輸、實際授權、回應和保存值；DB-03／04 只歸因背景評估，DB-05～16 只歸因相應獨立 Store 交易。若 Store 不承接原收據重播，BE-33／40／61 只證明 HTTP 可見結果，不證明漏保存可由隔離重播辨別。
- **聊天與等待**：BE-52～57 的發訊與重播沒有已確認的可隔離同義命令；在線 timeout 可能被排程補寫，不能證明由 POST 先提交。BE-58／59 可驗既有穩定狀態下 GET 不改棋局，不能在未評估的到期瞬間排除排程同時寫入，也不能將讀請求當裁定者。`savedGame` 的 in_progress 不能證明持久化 paused；缺可取已提交房間狀態的公開唯讀入口，影響 DB-04、DB-06／08／09／14／16 及相關等待分支。BE-31／37 離席者時間未公開，不由缺席推定其時間值。
- **畫面事件順序**：FE-02 要證明舊回應確已處理、且下一份新回應未先修復；FE-07 要能安排每次同步完成及隔離的先後。若測試環境不能控制或確認這些事件，不宣稱相應競態已覆蓋；保留原畫面整合結果。參考宣告與測試命令不證明實際接線、時鐘或執行啟用。
- **准入副作用**：BE-01／02 可確認原收據及原房，但若另建不可見孤立房仍回正確收據，沒有按此次操作查房或直接讀收據的公開入口，未證明不存在該副作用。BE-08 只證明舊碼不可准入，不代表其他房無副作用。
- 交易失敗中斷、回應遺失後的恢復只透過相同操作重送、併行與資料恢復觀察。缺少可確定位置的公開故障注入；特定半途失敗的回滾尚未證明。
- 同機、人機保留模式按可查證的落子與輪替驗證，研究未提供電腦策略規格。
- 畫面識別器、聊天送出按鈕文字、連線競態下錯誤優先序未列合約。使用可見行為與適用代碼集合。
