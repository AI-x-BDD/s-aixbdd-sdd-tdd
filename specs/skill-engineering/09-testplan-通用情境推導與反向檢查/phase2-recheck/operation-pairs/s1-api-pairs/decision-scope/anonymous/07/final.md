# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：spec.md、plan.md、research.md、techstack.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md，以及 reference 內的能力摘錄與限制。
- **不納入**：
  - 公開配對、會員、排行榜、對戰技能、線上再戰、單方重開、跨裝置接管及歷史清單，依 spec.md 的 Out of Scope。FR、NFR、SC 均有對應案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 提供有權雙席、可觀測的棋局與已確認棋步。 |
| 2 | US2 離線後在期限內續局 | US1 | 從有權雙席及已確認第一手開始，比較原位與終局。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 對同一棋局驗證聊天不動盤及到期後的讀寫限制。 |

- US2 依賴 US1 的原雙席、開局與首手；US3 另依賴 US2 的停機續局與期限。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1、US2、US3 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2、US3 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、info.description | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL、JaCoCo；公開 Store 與真 MySQL、HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Playwright Chromium 畫面與雙頁驗收 | `npm --prefix connect-four/frontend run test:e2e`（research.md §4 規劃命令，參考 package.json 尚未提供） |

介面名稱與端點類型取自 plan.md。跨故事共用的 seam 依案例列出具體操作與責任。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### US1 與朋友從建房玩到終局

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 模式選單、等候房、欄按鈕、棋盤 | F1、F2 | 雙頁接線、落子可用性、同步時效及模式回歸 | 失敗前後實際存入何值 |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1 | 准入、請求重送與競爭、唯一開局 | 未觀測的部分寫入 |
| POST /api/online/rooms/{roomId}/moves | B2 | 輪次、手數、重力、連四、重播及拒絕 | HTTP 回應單獨不能證明資料已提交 |
| POST /api/online/rooms/{roomId}/leave | B3 | 原身分離席與房碼生命週期 | 停機後資料是否還原 |
| OnlineRoomStore.registerRoom、members、createGame、addMove、savedGame、moves | D1、D2 | 原席、實際棋步與已存棋局（research.md §3） | 直接寫入的 setup 不證明 HTTP 授權；唯讀邊界不產生裁定 |

### US2 離線後在期限內續局

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁重整、等待重連提示、離開確認 | F3 | 正確顯示原座位或終局並鎖盤 | 誰寫入裁定 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 真憑證、回應形狀、返回、終局 | 排程可能先寫入相同結果 |
| OnlineRoomStore.assessRooms、members、savedGame | D2、D3 | 以單獨時鐘觸發的延期裁定及已提交資料 | Controller 接線、排程實際啟用 |
| OnlineRoomStore.play、leave、sync | D2、D3 | 具原憑證雜湊與實際 MySQL 的操作結果 | Bearer 解析及 HTTP 映射；命令實作效果待案例證實 |

在無 HTTP／排程的隔離 MySQL 上，Store.play、leave、sync 使用原憑證雜湊及原請求資料，分別驗合法輪次、原席資格、交易提交與公開回傳。Service.play、leave、sync 保留原認證參數，但完整接線及排程隔離未證；HTTP 仍驗原 Bearer、狀態碼、完整收據與房間快照。Domain.play、resign、evaluate、checkIn、finish 只提供領域效果，snapshot 只讀記憶體；其身分、交易與收據範圍不足以替代這些操作。Store.addMove、createGame、addMember 用於建立前提。

Store.assessRooms、HTTP 排程、另一席 sync 與其他受期限約束的命令都可能提交裁定；評估無落子、離席、返回或原收據效果。下面的 Store 命令案每次只允許單一目標寫入。Store.savedGame、members、moves 是首讀，sync 會另行評估及續期，僅可在首讀後用來驗使用者所見。savedGame 不回傳持久房間 status，members 不含已離席者的最後在線。研究來源為 research.md §2–4 及 Store、Service、Domain、排程與測試環境摘錄。

### US3 在同一房間交換訊息

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁聊天室、文字內容、重整 | F4 | 原字串、發訊者、順序、可見權限 | 拒絕時是否曾寫入再修復 |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages | B4、D4 | 發訊、權限、排序、持久讀回 | 研究沒有可確認的公開 Store 聊天方法；不能單靠 HTTP 排除排程先裁定 |
| POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members | B3、D2、D3 | 受限快照與首次唯讀棋局、最後在線 | sync 是可能另寫狀態的命令；Store 讀取不觀察聊天收據 |

發訊及發訊重播都需原 Bearer 的 POST。參考 Service、Store、Domain 沒有公開的等價聊天入口。GET messages 只讀清單；Store.savedGame／members 只讀棋局及時間。sync、其他受期限影響的命令與排程可代寫 timeout，均不能代為寫入訊息、重取某人的聊天收據或授予聊天權。期限案停用兩席輪詢，在目標前及回應後立即首讀；背景排程仍可能遮蔽 POST 漏存結果。

## 測試資料與環境

### 環境

- **資料庫**：每案從隔離的 MySQL 8.4 `connect_four_test` 空資料開始並套用遷移；同案重啟 HTTP 沿用資料庫。獨立 Store 使用同一隔離 MySQL 的連線，該組案例不啟動 HTTP 應用。
- **識別**：小明、小華、小美持各自高熵 Bearer。Store 使用原 Bearer 雜湊及請求摘要。UUID n 指有效固定值 `40000000-0000-4000-8000-0000000000nn`，nn 為十進位兩位的 n；多手棋使用每手不同 UUID（100 起，用末十二位表示）；房、棋局、會員 ID 取自成功回應或 Store 建立時的識別值。
- **時間**：邊界案例 t=0 固定 2026-12-13T00:00:00Z，t 為相對秒，微秒依 D3。開局後兩席在 t=0 各同步一次以建立共同基線。無關時間的後端案例維持 t=0。research.md §3–4 證實參考環境可控制 Clock、跨 HTTP 重啟與注入資料連線。HTTP 排程的實際啟用與隔離未經驗證。
- **先手**：受控先手預設小明，小華先手依待建的另一個可控抽籤結果驗證，參考首手來源固定傳回 0。紅黃席與原會員 ID 取自建房、入房回應。
- **雙頁**：測試用 Chromium 的兩個獨立瀏覽器情境，以原頁重整保留原席。瀏覽器連正式測試 HTTP 與獨立資料庫，測試前後端埠採 research.md §2 的 5194、8194。後端 HTTP 整合摘錄用動態埠，重啟後依實際埠連線。候選服務與畫面尚待開發。
- **同步量測**：兩頁連線並在前景，在同一主機、不加網路延遲、使用實際時鐘與前景每秒同步。以共用單調時基從小明落子成功確認到小華畫面出現新棋及回合記錄一次時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 小明房 | PLAN01、小明原席 | 依 DB-01 對公開 Store 以 PLAN01 及小明身分建房。 | US1 DB-01 之後 |
| 小明房 | 小明獨占等候房 | 小明 UUID 1、nickname=小明，POST /api/online/rooms；保存回傳 ID 與房碼。 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華未準備 | 在「小明房」用 UUID 2、nickname=小華、原 code，POST /api/online/rooms/join。 | US1 BE-03 之後 |
| 空盤對局 | 雙席、空棋盤、小明先手 | 在「雙席等候」分別以 UUID 4、5 POST /api/online/rooms/{roomId}/ready。 | US1 BE-06 之後 |
| 一手棋局 | 欄 1 底格小明棋，輪到小華 | 在「空盤對局」用 UUID 7、原 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves；畫面案可用「線上雙人」建房、加入、雙方準備，小明按欄 1。 | HTTP 自 US1 BE-09；雙頁自 US1 FE-01，均於該案之後 |
| 七手終局 | 小明直連四獲勝 | 在「空盤對局」以新操作 UUID 依序交替下 1,2,1,2,1,2,1，從首手起手數遞增。 | US1 BE-18 之後 |
| Store 期限時序 | 第 1 手欄 1，兩席時間 t=0 | 從「Store 小明房」於 t=0 以 `addMember` 加小華黃席，依 DB-02 建局、存第 1 手，以 `members` 讀基線。 | US1 DB-02 之後 |
| HTTP 期限時序 | 第 1 手欄 1，兩席確認 t=0 | 從「一手棋局」在 t=0 由原兩席 POST /api/online/rooms/{roomId}/sync。 | US2 BE-25 之後 |
| 已有訊息 | 一手棋局及小明「你好」一筆 | 在「一手棋局」以小明 UUID 9、messageText=你好 POST /api/online/rooms/{roomId}/messages，保留原 receipt。 | US3 BE-52 之後 |

直連四、橫連四在第 7 手，兩個斜向在第 13 手。滿盤和局與末格連四均在第 42 手，後者由小華獲勝。期限按各席最後在線加 5 秒或 30 秒計算，等於即生效。每個案例獨立重建 Fixture。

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

等於採型別和值逐一比較，棋盤逐格比較，收據逐欄比較；恰好指基數及成員相符，順序以案中列序為準；保留、仍、不變表示與操作前已保存或顯示的同一值相等；∅、空、null 採各欄允許的空值；不含表示回應全文無受保護訊息或欄位；≤ 含指定門檻；只允許列出的狀態集合。所有案例先解析各生成值，再按來源引用。

### US1 與朋友從建房玩到終局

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
- **前置條件**：Fixture「Store 小明房」；t=0 用 `addMember(roomId, 小華 ID, 小華, YELLOW, 小華原雜湊, now)`，公開回傳 true。
- **輸入**：以測試 gameId 與小明 memberId 在 t=0 建局，以 `addMove` 寫第 1 手欄 1。
- **觀測通道**：`savedGame(roomId)`、`moves(gameId)`。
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
- **輸入**：小明 UUID 4、小華 UUID 5 併行準備，小華同 UUID 重送，再以 UUID 12 送新的準備。另用獨立房驗小華先手。
- **觀測通道**：各回應；第一次開局、重播及新操作之後分別首讀 `savedGame(roomId)`。
- **預期輸出**：開局為 200，快照與保存的棋局 ID 相同、空盤 42 格、先手為受控值。原樣重送回同一 200 及收據，新操作不建立另一局。
- **必須不變**：第一次開局之後的棋局 ID、先手、空盤及原席。
- **預期 Red**：重播看似正確，新的準備卻另建棋局。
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
- **意圖**：防止首手未落在最低空格或未交棒。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明 UUID 7，原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：200，lastMove 為欄 1 底列 1 的小明棋；棋盤恰好一顆，moveCount=1、turnNumber=2、currentMemberId 為小華，保存第 1 手欄 1。
- **必須不變**：先手、小明小華的原會員 ID 與棋局 ID。
- **預期 Red**：棋子出現在第 6 列。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-10 同欄第二手依重力疊放

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves
- **意圖**：防止同欄落子覆蓋底格。
- **前置條件**：Fixture「空盤對局」；小明以 UUID 7 送原 gameId、第 1 手欄 1。
- **輸入**：小華以 UUID 8、原 gameId、turnNumber=2、columnNumber=1 落子。
- **觀測通道**：HTTP 回應後首讀 `moves(gameId)`。
- **預期輸出**：200，lastMove 在欄 1 列 2，moveCount=2，保存第 1、2 手均在欄 1。
- **必須不變**：欄 1 底格仍是小明棋，棋局 ID 不變。
- **預期 Red**：第 2 手覆寫欄 1 底格。
- **需求依據**：FR-005、US1-5

#### BE-11 同一落子併行重播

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

#### BE-12 不同操作競爭同一手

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

#### BE-13 拒絕錯誤玩家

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

#### BE-14 拒絕舊手數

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

#### BE-15 拒絕舊棋局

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

#### BE-16 拒絕滿欄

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

#### BE-17 拒絕越界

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

#### BE-18 直連四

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

#### BE-19 橫連四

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

#### BE-20 左低右高斜連四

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

#### BE-21 左高右低斜連四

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

#### BE-22 滿盤無連四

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

#### BE-23 末格連四優先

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

#### BE-24 終局拒絕新落子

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
- **前置條件**：環境「雙頁」；小華頁已取得有手數 0 的同房同步回應但先延後送達。
- **輸入**：小明下欄 1；確認小華較高 revision 的同房回應先送達、顯示手數 1，再送達低 revision 的原回應，首讀前不送其他回應。
- **觀測通道**：查實際回應到達次序，讀到達低 revision 後第一次呈現的棋盤、手數與欄控制。
- **預期輸出**：手數等於 1，欄 1 底格仍顯示小明棋，且小華頁的合法欄仍可按。
- **必須不變**：當前行棋者為小華。
- **預期 Red**：頁面降為 0 手。
- **需求依據**：FR-004、US1-4

#### FE-03 其他房間快照不改目前棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／同步與棋盤
- **意圖**：防止其他房的回應覆寫原房。
- **前置條件**：Fixture「一手棋局」的雙頁形式；另開獨立房取得自己的空盤快照。
- **輸入**：讓小華頁接到帶另一房 id 的空盤快照。
- **觀測通道**：首個畫面呈現及欄控制，期間不送其他回應。
- **預期輸出**：仍為原房第 1 手、欄 1 底格是小明棋。
- **必須不變**：原房識別、盤、手數及回合。
- **預期 Red**：畫面被清空或改成另一房。
- **需求依據**：FR-004、US1-4

#### FE-04 同機雙人保留模式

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

#### FE-05 人機對戰保留模式

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口破壞人機對局。
- **前置條件**：環境「雙頁」的小明新頁，位於模式選單。
- **輸入**：選「人機對戰」，在玩家回合下欄 1。
- **觀測通道**：棋盤與電腦席位、欄按鈕。
- **預期輸出**：玩家棋落欄 1 底格。電腦走棋時停用輸入，接著出現一顆合法電腦棋，原玩家棋位置保留並交回合。
- **必須不變**：無。輸入前沒有棋步。
- **預期 Red**：電腦未下棋或可在電腦回合插入玩家棋。
- **需求依據**：FR-017、US1-8

#### FE-06 線上棋盤主題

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

#### FE-07 第三訪客看到房滿原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止房滿拒絕被顯示成成功。
- **前置條件**：Fixture「雙席等候」；新開小美頁。
- **輸入**：小美填暱稱、原房碼並按「加入房間」。
- **觀測通道**：小美頁與原房席位。
- **預期輸出**：顯示「房間已滿」，小美沒有進入等候房。
- **必須不變**：小明與小華仍在原座位。
- **預期 Red**：小美頁顯示自己已入房。
- **需求依據**：FR-002、US1-2

#### FE-08 已關房碼顯示失效原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止已關房碼被顯示為可加入。
- **前置條件**：環境「雙頁」；小明建房取得房碼，作為唯一會員按「離開房間」。
- **輸入**：小華填自己的暱稱和該房碼，按「加入房間」。
- **觀測通道**：小華的入房表單。
- **預期輸出**：顯示「找不到房間，或房碼已失效」，仍在入房表單。
- **必須不變**：無。小華原先未入房。
- **預期 Red**：改顯示房滿或加入成功。
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局

#### DB-03 原席的 Store 同步更新在線時間

- **類型**：TDD Slice
- **介面／seam**：D1、D3／`OnlineRoomStore.sync`
- **意圖**：防止原席同步續期寫到另一個座位。
- **前置條件**：Fixture「Store 期限時序」。
- **輸入**：t=1 小華用原房 ID、原雜湊及固定於 t=1 的 Clock 呼叫 sync。
- **觀測通道**：回傳 Membership 與首次唯讀 `members(roomId)`、`savedGame(roomId)`。
- **預期輸出**：回傳小華原 memberId，已保存小華最後在線 t=1。
- **必須不變**：小明時間 t=0、原雙席與原棋步。
- **預期 Red**：小華仍是 t=0，或小明被改為 t=1。
- **需求依據**：FR-010

#### DB-04 依歷史在線狀態完成延後評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止遲到的評估以當下雙方皆過期覆蓋原已生效的勝負。
- **前置條件**：Fixture「Store 期限時序」，無 HTTP 服務；小華於 t=26 同步。
- **輸入**：把 Clock 直接移到 t=56，執行一次 `assessRooms(Clock)`。
- **觀測通道**：先在 t=56 以 `savedGame(roomId)`、`members(roomId)` 確認 in_progress 及 t=0／26，再執行評估，由同通道首讀。
- **預期輸出**：result=timeout，winner 等於小華 ID。
- **必須不變**：棋步及最後在線小明 t=0、小華 t=26。
- **預期 Red**：讀到 void 且無勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 一席到期時保留等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`
- **意圖**：防止第一席到期時把暫離對手提前判勝。
- **前置條件**：Fixture「Store 期限時序」，無 HTTP；小華於 t=10 同步。
- **輸入**：t=30 執行一次 `assessRooms(Clock)`。
- **觀測通道**：每次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：首讀 in_progress，無勝方。
- **必須不變**：棋步及兩席最後在線 t=0、t=10。
- **預期 Red**：已保存 timeout 或 void。
- **需求依據**：FR-010、US2-4

#### DB-06 雙方到期才作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`
- **意圖**：防止第二席到期仍未作廢。
- **前置條件**：Fixture「Store 期限時序」；小華 t=10 同步。各用獨立房，直接推進，或在 t=30 評估並首讀確認未終局後再推進。
- **輸入**：t=40 僅評估一次。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：結果 void，勝方為空。
- **必須不變**：第 1 手及 t=0／10、原席位。
- **預期 Red**：仍為 in_progress 或有勝方。
- **需求依據**：FR-010、US2-4

#### DB-07 小華於 t=4.999999 執行 play（HTTP 對應 BE-28）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=4 以原雜湊同步。
- **輸入**：t=4.999999 只讓小華以原雜湊呼叫 play，參數為原房 ID、第 2 手欄 2，原 gameId 及 UUID 8 和相同具體內容的請求摘要。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：保存第 2 手，仍 in_progress。
- **必須不變**：原先手、席位、第 1 手、兩席時間 t=0／4。
- **預期 Red**：無新手或在線時間改變。
- **需求依據**：FR-009、US2-2

#### DB-08 小華於 t=5 執行 play（HTTP 對應 BE-29）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=4 以原雜湊同步。
- **輸入**：t=5 只讓小華以原雜湊呼叫 play，參數為原房 ID、第 2 手欄 2，原 gameId 及 UUID 8 和相同具體內容的請求摘要。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：拒絕，未增加棋步及勝方。
- **必須不變**：原棋步、原席與最後在線 t=0／4。
- **預期 Red**：保存第 2 手。
- **需求依據**：FR-009、US2-2

#### DB-09 小明於 t=30 執行 play（HTTP 對應 BE-30）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；t=0 小華以原雜湊、原 gameId、UUID 12、其請求摘要及第 2 手欄 2 呼叫 Store.play，先確認保存並輪到小明。小華於 t=26 以原雜湊同步。
- **輸入**：t=30 只讓小明以原雜湊呼叫 play，參數為原房 ID、第 3 手欄 3，原 gameId 及 UUID 8 和相同具體內容的請求摘要。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：拒絕並保存 timeout／小華勝。
- **必須不變**：原棋步、原席與最後在線 t=0／26。
- **預期 Red**：仍 in_progress 或新增第 3 手。
- **需求依據**：FR-010、US2-4

#### DB-10 小華於 t=30 執行 play（HTTP 對應 BE-31）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=26 以原雜湊同步。
- **輸入**：t=30 只讓小華以原雜湊呼叫 play，參數為原房 ID、第 2 手欄 2，原 gameId 及 UUID 8 和相同具體內容的請求摘要。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：拒絕並保存 timeout／小華勝。
- **必須不變**：原棋步、原席與最後在線 t=0／26。
- **預期 Red**：仍 in_progress 或新增第 2 手。
- **需求依據**：FR-010、US2-4

#### DB-11 小明於 t=30 執行 leave（HTTP 對應 BE-32）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=26 以原雜湊同步。
- **輸入**：t=30 只讓小明以原雜湊呼叫 leave，參數為原房 ID、UUID 6 與離房請求摘要。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：拒絕，保留兩席，保存 timeout／小華勝。
- **必須不變**：原棋步、原席與最後在線 t=0／26。
- **預期 Red**：原席被移除或仍未保存終局。
- **需求依據**：FR-010、US2-4

#### DB-12 小華於 t=30 執行 leave（HTTP 對應 BE-33）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=26 以原雜湊同步。
- **輸入**：t=30 只讓小華以原雜湊呼叫 leave，參數為原房 ID、UUID 6 與離房請求摘要。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：小華離席，保存 timeout／小華勝。
- **必須不變**：原棋步與小明席位、最後在線 t=0。
- **預期 Red**：改判 resignation 或小華仍在席。
- **需求依據**：FR-010、US2-4

#### DB-13 小明於 t=30 執行 sync（HTTP 對應 BE-34）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=26 以原雜湊同步。
- **輸入**：t=30 只讓小明以原雜湊呼叫 sync，參數為原房 ID、原雜湊與 Clock。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：保存 timeout／小華勝，小明不續期。
- **必須不變**：原棋步、原席與最後在線 t=0／26。
- **預期 Red**：仍未保存終局或小明續期。
- **需求依據**：FR-010、US2-4

#### DB-14 小明於 t=30 執行 play（HTTP 對應 BE-35）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 小明房」；t=0 加小華黃席並用小明先手建局，做法同 DB-02，保留空盤。小明以原雜湊呼叫 Store.play，原 gameId、UUID 7、原請求摘要、第 1 手欄 1，保留成功回傳 ReceiptData。小華於 t=26 以原雜湊同步。
- **輸入**：t=30 只讓小明以原雜湊呼叫 play，參數為原房 ID、原 UUID 7 第 1 手欄 1，原 gameId 及原摘要。
- **觀測通道**：比較 play 的公開回傳 ReceiptData；在目標時點，操作前及回傳後立即唯讀 `savedGame(roomId)`、`members(roomId)`，期間僅本案寫入。
- **預期輸出**：公開原收據一致，保存 timeout／小華勝。
- **必須不變**：原棋步、原席與最後在線 t=0／26。
- **預期 Red**：返回不同棋步、另存棋步或漏存終局。
- **需求依據**：FR-010、US2-4、FR-016

#### DB-15 小明於 t=30 執行 play（HTTP 對應 BE-36）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；t=0 小華以原雜湊、原 gameId、UUID 12、其請求摘要及第 2 手欄 2 呼叫 Store.play，先確認保存並輪到小明。小華於 t=10 以原雜湊同步。
- **輸入**：t=30 只讓小明以原雜湊呼叫 play，參數為原房 ID、第 3 手欄 3，原 gameId 及 UUID 8 和相同具體內容的請求摘要。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：拒絕，保留原兩手，in_progress／無勝方。
- **必須不變**：原棋步、原席與最後在線 t=0／10。
- **預期 Red**：新增第 3 手或提前有勝方。
- **需求依據**：FR-010、US2-4

#### DB-16 小華於 t=30 執行 play（HTTP 對應 BE-37）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=10 以原雜湊同步。
- **輸入**：t=30 只讓小華以原雜湊呼叫 play，參數為原房 ID、第 2 手欄 2，原 gameId 及 UUID 8 和相同具體內容的請求摘要。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：拒絕，保留原第 1 手，in_progress／無勝方。
- **必須不變**：原棋步、原席與最後在線 t=0／10。
- **預期 Red**：新增第 2 手或提前有勝方。
- **需求依據**：FR-010、US2-4

#### DB-17 小明於 t=30 執行 leave（HTTP 對應 BE-38）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=10 以原雜湊同步。
- **輸入**：t=30 只讓小明以原雜湊呼叫 leave，參數為原房 ID、UUID 6 與離房請求摘要。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：拒絕，保留兩席，in_progress／無勝方。
- **必須不變**：原棋步、原席與最後在線 t=0／10。
- **預期 Red**：小明離席或提前有勝方。
- **需求依據**：FR-010、US2-4

#### DB-18 小華於 t=30 執行 leave（HTTP 對應 BE-39）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=10 以原雜湊同步。
- **輸入**：t=30 只讓小華以原雜湊呼叫 leave，參數為原房 ID、UUID 6 與離房請求摘要。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：小華離席，保存 resignation／小明勝。
- **必須不變**：原棋步與小明席位、最後在線 t=0。
- **預期 Red**：仍等待或勝方／原因錯誤。
- **需求依據**：FR-010、US2-4、FR-008、US2-1

#### DB-19 小明於 t=30 執行 sync（HTTP 對應 BE-40）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=10 以原雜湊同步。
- **輸入**：t=30 只讓小明以原雜湊呼叫 sync，參數為原房 ID、原雜湊與 Clock。
- **觀測通道**：查看 Store.sync 公開 Membership 的 Room，並在目標前及回傳後立即首讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：Room.status=paused；保存 in_progress、無勝方，小明不續期。
- **必須不變**：原棋步、原席與最後在線 t=0／10。
- **預期 Red**：小明續期或提前有勝方。
- **需求依據**：FR-010、US2-4

#### DB-20 小華於 t=30 執行 sync（HTTP 對應 BE-41）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=10 以原雜湊同步。
- **輸入**：獨立房各在 t=30、t=39.999999 由小華以原雜湊、原房 ID 與固定在輸入時點的 Clock 呼叫 sync。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：小華時間等於輸入時點，保存 timeout、小華勝。
- **必須不變**：原棋步、原席位及小明最後在線 t=0。
- **預期 Red**：未保存終局或以小華過期處理。
- **需求依據**：FR-010、US2-4

#### DB-21 小明於 t=30 執行 play（HTTP 對應 BE-42）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 小明房」；t=0 加小華黃席並用小明先手建局，做法同 DB-02，保留空盤。小明以原雜湊呼叫 Store.play，原 gameId、UUID 7、原請求摘要、第 1 手欄 1，保留成功回傳 ReceiptData。小華於 t=10 以原雜湊同步。
- **輸入**：t=30 只讓小明以原雜湊呼叫 play，參數為原房 ID、原 UUID 7 第 1 手欄 1，原 gameId 及原摘要。
- **觀測通道**：比較 play 的公開回傳 ReceiptData；在目標時點，操作前及回傳後立即唯讀 `savedGame(roomId)`、`members(roomId)`，期間僅本案寫入。
- **預期輸出**：公開原收據一致，仍 in_progress／無勝方。
- **必須不變**：原棋步、原席與最後在線 t=0／10。
- **預期 Red**：原收據變更、重做或提前有勝方。
- **需求依據**：FR-010、US2-4、FR-016

#### DB-22 小明於 t=56 執行 sync（HTTP 對應 BE-44）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=26 以原雜湊同步。
- **輸入**：t=56 只讓小明以原雜湊呼叫 sync，參數為原房 ID、原雜湊與 Clock。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：保存歷史 timeout／小華勝，兩席不續期。
- **必須不變**：原棋步、原席與最後在線 t=0／26。
- **預期 Red**：誤判 void 或續期。
- **需求依據**：FR-010、US2-4

#### DB-23 小華於 t=30 執行 sync（HTTP 對應 BE-46）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=26 以原雜湊同步。
- **輸入**：t=30 只讓小華以原雜湊呼叫 sync，參數為原房 ID、原雜湊與 Clock。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：保存 timeout／小華勝，原身分可讀該終局。
- **必須不變**：原棋步、原席位及小明最後在線 t=0。
- **預期 Red**：漏存終局或判給小明。
- **需求依據**：FR-010、US2-4

#### DB-24 小華於 t=40 執行 sync（HTTP 對應 BE-47）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止相同原角色的命令留下錯誤棋局效果。
- **前置條件**：Fixture「Store 期限時序」；小華 t=10 以原雜湊同步。
- **輸入**：t=40 只讓小華以原雜湊呼叫 sync，參數為原房 ID、原雜湊與 Clock。
- **觀測通道**：在目標時點，操作前及回傳後立即用 `savedGame(roomId)`、`members(roomId)` 唯讀，過程只允許本案目標操作寫入。
- **預期輸出**：保存 void／無勝方，小華不續期。
- **必須不變**：原棋步、原席與最後在線 t=0／10。
- **預期 Red**：仍等待或小華續期。
- **需求依據**：FR-010、US2-4

#### BE-25 同步可在期限前原位返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚差一微秒才到期就拒絕原身分返回。
- **前置條件**：Fixture「一手棋局」；兩席先於 t=0 同步，小華於 t=26 再同步；停止服務並用同一資料庫重啟。
- **輸入**：t=29.999999，小明用原 Bearer 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，根快照 status=playing，youMemberId=小明 ID，原 game.id、moveCount=1、currentMemberId=小華，canAct=true，小明 lastSeenAt=t=29.999999。
- **必須不變**：小華最後在線 t=26、舊棋步和原座位。
- **預期 Red**：改發新席位或只給受限快照。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-26 房碼無法接管原座位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證憑房碼取得原會員席位。
- **前置條件**：Fixture「HTTP 期限時序」，t=6；小美只知道房碼與測試觀測用房間 ID。
- **輸入**：小美以自己的 Bearer、UUID 3、暱稱小美與房碼加入。
- **觀測通道**：HTTP 回應和 `members(roomId)`。
- **預期輸出**：409，小美不在成員清單。
- **必須不變**：兩個原成員與座位。
- **預期 Red**：回 201 或成員清單出現小美。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-27 房外訪客不能同步原座

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證讀回原席。
- **前置條件**：Fixture「HTTP 期限時序」，t=6；小美未入房但知道房間 ID。
- **輸入**：小美用原訪客 Bearer 同步，不送 body。
- **觀測通道**：HTTP 回應後首讀 `members(roomId)`。
- **預期輸出**：403 ROOM_FORBIDDEN，回應無房內快照。
- **必須不變**：兩原席及時間。
- **預期 Red**：200 或讀到原席。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-28 落子於暫離門檻前

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止五秒門檻前錯誤拒絕落子。
- **前置條件**：Fixture「HTTP 期限時序」；小華 t=4 同步。
- **輸入**：t=4.999999，小華 UUID 8，原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：200，盤面與存檔增加第 2 手欄 2。
- **必須不變**：兩席最後在線 t=0、t=4，結果 in_progress。
- **預期 Red**：門檻前回 GAME_PAUSED。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-29 落子於暫離門檻即時

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止五秒門檻仍確認落子。
- **前置條件**：Fixture「HTTP 期限時序」；小華 t=4 同步。
- **輸入**：t=5，小華 UUID 8，原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後才讓小華同步，驗暫停畫面。
- **預期輸出**：409 GAME_PAUSED，首讀仍只有第 1 手；小華再同步看到 paused 與原棋盤。
- **必須不變**：原第 1 手、原棋局、兩席及最後在線 t=0／4。
- **預期 Red**：門檻時存下第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-30 小明於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 期限時序」；t=0 小華以 UUID 12、原 gameId 下第 2 手欄 2，使小明輪第 3 手。小華在 t=26 同步後停用輪詢。
- **輸入**：t=30 小明用 UUID 8、原 gameId、turnNumber=3、columnNumber=3。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout，小華勝。
- **必須不變**：原兩手棋步、先手、原棋局、原席及最後在線 t=0／26。
- **預期 Red**：保存第 3 手、重設時間或首次保存結果異於預期。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-31 小華於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：409 GAME_FINISHED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 各自與操作前相等。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-32 小明於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 各自與操作前相等。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-33 小華於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：200，原離席成功，小華席次已釋出；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原棋步及小明席位、最後在線 t=0。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-34 小明於在線對手逾期裁定情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30 小明以原 Bearer 同步，無 body。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：200、根快照 status=finished、canAct=false、messages=[]；保存 timeout、小華勝。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 各自與操作前相等。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、US2-4

#### BE-35 小明於在線對手逾期裁定情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，小明以原 Bearer 完整重送 UUID 7、第 1 手欄 1。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：200、receipt 與原值相等、room.status=finished、room.canAct=false；room.game 與保存結果均為 timeout、小華勝。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 各自與操作前相等。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-36 小明於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 期限時序」；t=0 小華以 UUID 12、原 gameId 下第 2 手欄 2，使小明輪第 3 手。小華在 t=10 同步後停用輪詢。
- **輸入**：t=30 小明用 UUID 8、原 gameId、turnNumber=3、columnNumber=3。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 in_progress，無勝方。
- **必須不變**：原兩手棋步、先手、原棋局、原席及最後在線 t=0／10。
- **預期 Red**：保存第 3 手、重設時間或首次保存結果異於預期。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-37 小華於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：409 GAME_PAUSED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 各自與操作前相等。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### BE-38 小明於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 各自與操作前相等。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-39 小華於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：200、小華離席；保存 resignation、小明勝。
- **必須不變**：小明席位、時間 t=0 及原第 1 手。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### BE-40 小明於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30 小明以原 Bearer 同步，無 body。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：200、status=paused、canAct=false、game.moveCount=1；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 各自與操作前相等。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-41 小華於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：獨立房各在 t=30、t=39.999999 由小華以原 Bearer 同步，無 body。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：200、status=finished、保存 timeout、小華勝。小華新在線時間等於實際輸入時點。
- **必須不變**：小明最後在線 t=0、原棋步與座位。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-42 小明於另一席暫離情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，小明以原 Bearer 完整重送 UUID 7、第 1 手欄 1。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：200、receipt 與原值相等、room.status=paused、room.canAct=false；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 各自與操作前相等。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-43 正常對局的原席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中離席沒有保存認輸結果。
- **前置條件**：Fixture「HTTP 期限時序」，t=1 從小明原憑證送操作。
- **輸入**：小明 UUID 6 離開；後續原樣重送。
- **觀測通道**：第一次回應後、重播前立刻唯讀 `savedGame(roomId)`、`members(roomId)`，再比較重播回應。
- **預期輸出**：首次讀 result=resignation、勝方小華，小明已離席；兩次 200 且 receipt 相等，重播 room=null。
- **必須不變**：保留原棋步、小華席位及其最後在線。
- **預期 Red**：離開 200 但第一次查詢仍 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-44 遲到回應仍依原期限勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止停機後第一次請求將已生效的勝負判成作廢。
- **前置條件**：Fixture「HTTP 期限時序」；小華 t=26 同步，然後停機；t=56 用同一資料庫重啟。
- **輸入**：小明使用原憑證 t=56 同步。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：200，status=finished，canAct=false，game.result=timeout，winnerMemberId=小華；首讀保存相同裁定。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 各自與操作前相等。
- **預期 Red**：回 void 或改寫小明在線時間。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-45 已裁定連四後離開不改判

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

#### BE-46 小華在 t=30 同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／sync
- **意圖**：防止此期限組合的原席同步改判或取得不當操作資格。
- **前置條件**：Fixture「HTTP 期限時序」；小華 t=26 同步後，兩席停止其他同步。
- **輸入**：t=30 小華以原 Bearer 同步，無 body。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：200、status=finished；保存 timeout，小華勝。youMemberId 為小華原 ID。
- **必須不變**：原棋步，小明原席及 t=0；小華仍為原席。
- **預期 Red**：裁定不同於期限結果，或已到期同步恢復資格。
- **需求依據**：FR-010、US2-4

#### BE-47 小華在 t=40 同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／sync
- **意圖**：防止此期限組合的原席同步改判或取得不當操作資格。
- **前置條件**：Fixture「HTTP 期限時序」；小華 t=10 同步後，兩席停止其他同步。
- **輸入**：t=40 小華以原 Bearer 同步，無 body。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：200、status=finished；保存 void，無勝方。canAct=false、messages=[]。
- **必須不變**：原棋步，原兩席及最後在線 t=0／10。
- **預期 Red**：裁定不同於期限結果，或已到期同步恢復資格。
- **需求依據**：FR-010、US2-4

#### BE-48 到期仍在席者重播原建房

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／`POST /api/online/rooms`
- **意圖**：防止到期原席重播原建房時重做操作或失去原成功收據。
- **前置條件**：Fixture「HTTP 期限時序」；保留 小明 原成功的建房回應。小明 自 t=0 不再同步，小華 分別在獨立房 t=26 或 t=10 同步。
- **輸入**：t=30，小明 用原 Bearer、原請求 UUID 1、nickname=小明 重送。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：重取原 201 與原 receipt。t=26 組 room.status=finished 且保存 timeout／小華勝；t=10 組 room.status=paused 且無勝方。均 canAct=false、messages=[]。
- **必須不變**：原雙席、原棋局、原第 1 手、小明 時間 t=0 及另一席最後同步時間。
- **預期 Red**：回新房、新席、新局、新收據、續期或使受限快照可操作。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-49 到期仍在席者重播原加入

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／`POST /api/online/rooms/join`
- **意圖**：防止到期原席重播原加入時重做操作或失去原成功收據。
- **前置條件**：Fixture「HTTP 期限時序」；保留 小華 原成功的加入回應。小華 自 t=0 不再同步，小明 分別在獨立房 t=26 或 t=10 同步。
- **輸入**：t=30，小華 用原 Bearer、原請求 UUID 2、原房碼、nickname=小華 重送。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：重取原 201 與原 receipt。t=26 組 room.status=finished 且保存 timeout／小明勝；t=10 組 room.status=paused 且無勝方。均 canAct=false、messages=[]。
- **必須不變**：原雙席、原棋局、原第 1 手、小華 時間 t=0 及另一席最後同步時間。
- **預期 Red**：回新房、新席、新局、新收據、續期或使受限快照可操作。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-50 到期仍在席者重播原準備

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止到期原席重播原準備時重做操作或失去原成功收據。
- **前置條件**：Fixture「HTTP 期限時序」；保留 小明 原成功的準備回應。小明 自 t=0 不再同步，小華 分別在獨立房 t=26 或 t=10 同步。
- **輸入**：t=30，小明 用原 Bearer、原請求 UUID 4 重送。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。
- **預期輸出**：重取原 200 與原 receipt。t=26 組 room.status=finished 且保存 timeout／小華勝；t=10 組 room.status=paused 且無勝方。均 canAct=false、messages=[]。
- **必須不變**：原雙席、原棋局、原第 1 手、小明 時間 t=0 及另一席最後同步時間。
- **預期 Red**：回新房、新席、新局、新收據、續期或使受限快照可操作。
- **需求依據**：FR-010、FR-016、US2-4

建房、加入、準備的到期重播同受 FR-016 約束。Store.registerRoom、joinRoom、ready 為候選，各自帶原雜湊及摘要；公開宣告不足以證明完整原 HTTP 收據、目前期限裁定與受限快照。保留 B1 各操作 HTTP 案，另由無排程案例證明可識別的 B2、B3 持久化效果。已成功離席的重送適用離席收據與 room=null 的既有案例，原席到期仍在席的前提無法套入。

#### FE-09 隔離後從原頁返回並觀察逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原分頁重整、等待與終局
- **意圖**：防止原頁失去續局或合理終局。
- **前置條件**：Fixture「一手棋局」；環境「雙頁」及「時間」，原頁都採實際建立並保存自己的席位。
- **輸入**：
  1. 確認兩席 t=0 已同步，隔離小明。小華 t=4、t=5 分別完成同步，嘗試下欄 2。
  2. 確認小華已在 t=24 同步，t=25 恢復小明原頁並重整，觀察首次成功同步。
  3. 小明 t=25 成功後立即再次隔離。小華於 t=51 同步並維持連線至 t=55，確認終局。
- **觀測通道**：兩頁畫面、欄按鈕和棋盤；小華的時點同步回應。
- **預期輸出**：
  1. 小華頁顯示「等待重連」，欄 2 不可使用，已確認棋盤仍為一手。
  2. 小明恢復原座位；兩頁仍只有欄 1 底部原有的棋，輪到小華。
  3. 小華顯示自己獲勝及對手逾時，所有欄位停用。
- **必須不變**：棋局與座位的原身分、原第 1 手與手數。
- **預期 Red**：重整後從空盤開始，或在逾時前無法返回、到期後仍開放落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-10 認輸後對手頁停止落子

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

#### BE-51 訊息的字數與原文保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止按 UTF-16 長度錯誤拒絕合規 Unicode 碼位。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：各用獨立房，分別以同一原席發送 1、99、100 個「😀」，UUID 9。
- **觀測通道**：發訊回應的 room.game、原席 GET 及 `savedGame(roomId)`。
- **預期輸出**：均 200，messages 恰好一筆，原文與暱稱相等，sequenceNumber=1。
- **必須不變**：原棋步與行棋者保留。
- **預期 Red**：100 個 emoji 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、FR-015、US3-1

#### BE-52 原席首筆聊天能讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止已確認聊天無法由合法原席讀回。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：小明在 t=0 以 UUID 9 送「你好」，小華以原 Bearer GET。
- **觀測通道**：原發訊回應、原席 GET 與首讀 `savedGame(roomId)`。
- **預期輸出**：200、原收據的 message 為小明「你好」序號 1，GET 恰好一筆相同訊息。
- **必須不變**：原第 1 手及 in_progress。
- **預期 Red**：發送成功但 GET 空清單。
- **需求依據**：FR-012、FR-015、US3-1

#### BE-53 拒絕MESSAGE_BLANK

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

#### BE-54 拒絕MESSAGE_TOO_LONG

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

#### BE-55 房外訪客無法讀取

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

#### BE-56 房外訪客無法發送

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證取得房內訊息能力。
- **前置條件**：Fixture「已有訊息」；小美未入房。
- **輸入**：小美憑自己的 Bearer 送 UUID 10、messageText=「房外」。
- **觀測通道**：小美 HTTP 回應、原身分 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：原訊息內容與順序。
- **預期 Red**：回 200 或揭露「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-57 並行重送訊息只保存一次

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

#### BE-58 兩個發訊者併行取得各自順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同房併行寫入共用同一訊息序號。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：小明以 UUID 9 送「你好」，小華以 UUID 10 併行送「收到」。
- **觀測通道**：兩份 room.game、雙方 GET、在回應後首讀 `savedGame(roomId)`。
- **預期輸出**：兩次 200，雙方清單相同，序號恰好依序為 1、2，每筆對應回應的正確發訊者與原文。
- **必須不變**：兩份快照仍為原一手且輪到小華；原保存棋步未變。
- **預期 Red**：兩回應回報相同序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-59 重啟後原席原順序讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟遺失訊息或打亂同房順序。
- **前置條件**：Fixture「已有訊息」；小華 UUID 10 接著發「收到」。
- **輸入**：停止 HTTP 再用同一資料庫重啟，在 t=1 讓兩席同步，並用原身分讀取。
- **觀測通道**：兩份快照與原席 GET 回應。
- **預期輸出**：各為 200，原房與原席 ID 相同，棋步及手數仍為第 1 手欄 1；按序讀到小明「你好」及小華「收到」。
- **必須不變**：已確認房、席位、棋步、結果及訊息順序。
- **預期 Red**：重啟後只剩一筆訊息。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-60 重啟後原終局與原訊息並存

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／sync、GET messages
- **意圖**：防止續讀聊天室時遺失已確認終局。
- **前置條件**：Fixture「七手終局」；小明 UUID 9 送「你好」，小華 UUID 10 送「收到」，保留原回應。
- **輸入**：t=1 停止 HTTP，以同一資料庫重啟，再由兩席以各自原 Bearer 同步及 GET。
- **觀測通道**：首讀 `savedGame(roomId)`、兩份同步回應、合法席位清單。
- **預期輸出**：200，兩份同步均為 finished、connect_four、小明勝、7 手；GET 依次為小明「你好」、小華「收到」。
- **必須不變**：原棋局、勝方、盤面、原席位及兩則原訊息順序。
- **預期 Red**：仍讀得到兩筆訊息，但勝方變空或盤被清除。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-61 到期聊天：小明、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期者仍能發訊。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：原第 1 手、先手、原棋局、保留席次及最後在線 t=0／26；原「你好」內容與順序保留。
- **預期 Red**：回 200、清單多一筆或小明續期。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-62 到期聊天：小華、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止有席位資格的發訊被當成續期。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後仍合格小華 GET 清單。
- **預期輸出**：200，新增序號 2；保存結果為 timeout，小華勝。清單為原筆加新筆，順序固定。
- **必須不變**：原第 1 手、先手、原棋局、保留席次及最後在線 t=0／26；原「你好」內容與順序保留。
- **預期 Red**：照常新增第 2 筆，但小華時間錯寫 t=30。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-63 到期聊天：小明、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期者仍能發訊。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：原第 1 手、先手、原棋局、保留席次及最後在線 t=0／10；原「你好」內容與順序保留。
- **預期 Red**：回 200、清單多一筆或小明續期。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-64 到期聊天：小華、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止有席位資格的發訊被當成續期。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後仍合格小華 GET 清單。
- **預期輸出**：200，新增序號 2；保存結果為 in_progress，無勝方。清單為原筆加新筆，順序固定。
- **必須不變**：原第 1 手、先手、原棋局、保留席次及最後在線 t=0／10；原「你好」內容與順序保留。
- **預期 Red**：照常新增第 2 筆，但小華時間錯寫 t=30 或等待情境提前判小華勝。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-65 到期聊天：小明、對手在線、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止逾期重播重做原發訊或返還房間聊天快照。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，全房快照 canAct=false、messages=[]、status=finished；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：原第 1 手、先手、原棋局、保留席次及最後在線 t=0／26；原「你好」內容與順序保留。
- **預期 Red**：收據與原值不同、小明快照含原訊息或清單多一筆。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-66 到期聊天：小明、對手暫離、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止逾期重播重做原發訊或返還房間聊天快照。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，room.canAct=false、room.messages=[]、status=paused；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：原第 1 手、先手、原棋局、保留席次及最後在線 t=0／10；原「你好」內容與順序保留。
- **預期 Red**：收據與原值不同、小明快照含原訊息或清單多一筆。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-67 到期聊天：小明、對手在線、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止逾期的仍在席者從唯讀操作取得聊天室內容。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華 t=26 同步，雙頁停止輪詢。以獨立房跑兩組。第一組在 t=30 先由已規劃的公開評估保存 timeout／小華勝，再首讀基線。第二組在 t=30 不做任何前置評估，驗讀取權限；排程可先寫 timeout，無法歸因 GET 期間發生的保存。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後小華用自己的 Bearer GET。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含聊天室訊息；小華讀到原筆。
- **必須不變**：原棋步、席位、時間 t=0／26、合法清單。已建立穩定裁定的執行中，保存結果及勝方維持基線。
- **預期 Red**：回 200、回應包含原文、時間續期或已建立的裁定被改。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-68 到期聊天：小明、對手暫離、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止逾期的仍在席者從唯讀操作取得聊天室內容。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華 t=10 同步，雙頁停止輪詢。在 t=30 先由公開評估確認仍在等待，首讀 in_progress、無勝方。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後小華用自己的 Bearer GET。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含聊天室訊息；小華讀到原筆。
- **必須不變**：原棋步、席位、時間 t=0／10、合法清單。已建立穩定裁定的執行中，保存結果及勝方維持基線。
- **預期 Red**：回 200、回應包含原文、時間續期或已建立的裁定被改。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-69 到期同步只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期身分從同步讀取原聊天室。
- **前置條件**：Fixture「已有訊息」；小華在獨立房分別於 t=10 或 t=26 同步，其後停用輪詢。
- **輸入**：t=30 小明用原憑證同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由小華 GET。
- **預期輸出**：200、canAct=false、messages=[]；t=10 組為 paused，t=26 組為 finished 且 timeout／小華勝。兩組均由小華讀回「你好」。
- **必須不變**：原棋步、先手、原席及最後在線 t=0／10 或 t=0／26。
- **預期 Red**：小明快照包含原訊息或時間被續期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-70 到期落子重播不揭露聊天室

- **類型**：TDD Slice
- **介面／seam**：B2、B4／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期原席重播舊落子請求時讀取聊天室。
- **前置條件**：Fixture「已有訊息」；兩席於 t=0 同步；保留 小明 原成功操作回應；小華 分別於 t=10 或 t=26 同步後停止輪詢。
- **輸入**：t=30，小明原樣重送原 Bearer 與 UUID 7、原 gameId、第 1 手欄 1。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後由小華 GET。
- **預期輸出**：原 200 及原收據，room.canAct=false、room.messages=[]；t=10 組 paused，t=26 組 finished。原清單仍可由小華讀取。
- **必須不變**：原房、原棋步、兩席、小明時間 t=0 及另一人的最後在線。
- **預期 Red**：收據正確，但 room.messages 含「你好」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-71 到期建房重播不揭露聊天室

- **類型**：TDD Slice
- **介面／seam**：B1、B4／`POST /api/online/rooms`
- **意圖**：防止到期原席重播舊建房請求時讀取聊天室。
- **前置條件**：Fixture「已有訊息」；兩席於 t=0 同步；保留 小明 原成功操作回應；小華 分別於 t=10 或 t=26 同步後停止輪詢。
- **輸入**：t=30，小明原樣重送原 Bearer 與 UUID 1、nickname=小明。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後由小華 GET。
- **預期輸出**：原 201 及原收據，room.canAct=false、room.messages=[]；t=10 組 paused，t=26 組 finished。原清單仍可由小華讀取。
- **必須不變**：原房、原棋步、兩席、小明時間 t=0 及另一人的最後在線。
- **預期 Red**：收據正確，但 room.messages 含「你好」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-72 到期加入重播不揭露聊天室

- **類型**：TDD Slice
- **介面／seam**：B1、B4／`POST /api/online/rooms/join`
- **意圖**：防止到期原席重播舊加入請求時讀取聊天室。
- **前置條件**：Fixture「已有訊息」；兩席於 t=0 同步；保留 小華 原成功操作回應；小明 分別於 t=10 或 t=26 同步後停止輪詢。
- **輸入**：t=30，小華原樣重送原 Bearer 與 UUID 2、原房碼、nickname=小華。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後由小明 GET。
- **預期輸出**：原 201 及原收據，room.canAct=false、room.messages=[]；t=10 組 paused，t=26 組 finished。原清單仍可由小明讀取。
- **必須不變**：原房、原棋步、兩席、小華時間 t=0 及另一人的最後在線。
- **預期 Red**：收據正確，但 room.messages 含「你好」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-73 到期準備重播不揭露聊天室

- **類型**：TDD Slice
- **介面／seam**：B1、B4／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止到期原席重播舊準備請求時讀取聊天室。
- **前置條件**：Fixture「已有訊息」；兩席於 t=0 同步；保留 小明 原成功操作回應；小華 分別於 t=10 或 t=26 同步後停止輪詢。
- **輸入**：t=30，小明原樣重送原 Bearer 與 UUID 4。
- **觀測通道**：在目標時點，操作前及回應後立即讀 `savedGame(roomId)`、`members(roomId)`，期間不送其他測試請求，HTTP 排程仍可能寫入。 首讀後由小華 GET。
- **預期輸出**：原 200 及原收據，room.canAct=false、room.messages=[]；t=10 組 paused，t=26 組 finished。原清單仍可由小華讀取。
- **必須不變**：原房、原棋步、兩席、小明時間 t=0 及另一人的最後在線。
- **預期 Red**：收據正確，但 room.messages 含「你好」。
- **需求依據**：FR-013、FR-016、US3-2

#### FE-11 兩席通訊、原頁重整與房外隔離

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

#### FE-12 標記字串只以純文字顯示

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
| FR-002 | US1 | BE-04、BE-08、FE-07、FE-08 |
| FR-003 | US1 | BE-06、FE-01 |
| FR-004 | US1 | BE-09、FE-01、FE-02、FE-03 |
| FR-005 | US1、US2 | BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、BE-24、BE-28、BE-29、BE-30、BE-31、BE-36 |
| FR-006 | US1 | BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、FE-01 |
| FR-007 | US1 | BE-07、BE-08 |
| FR-008 | US2 | DB-18、BE-33、BE-39、BE-43、BE-45、FE-10 |
| FR-009 | US2 | DB-07、DB-08、BE-28、BE-29、BE-37、FE-09 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、DB-23、DB-24、BE-25、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50、FE-09、BE-61、BE-62、BE-63、BE-64、BE-65、BE-66、BE-67、BE-68、BE-69 |
| FR-011 | US2、US3 | BE-25、BE-26、BE-27、BE-44、FE-09、BE-59、BE-60 |
| FR-012 | US3 | BE-51、BE-52、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、BE-63、BE-64、BE-65、BE-66、FE-11 |
| FR-013 | US3 | BE-51、BE-53、BE-54、BE-55、BE-56、BE-61、BE-62、BE-63、BE-64、BE-65、BE-66、BE-67、BE-68、BE-69、BE-70、BE-71、BE-72、BE-73、FE-11 |
| FR-014 | US3 | FE-12 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-04、BE-25、BE-44、FE-09、BE-51、BE-52、BE-57、BE-58、BE-59、BE-60、FE-11 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-06、BE-11、BE-12、DB-14、DB-21、BE-26、BE-27、BE-32、BE-35、BE-38、BE-42、BE-43、BE-45、BE-48、BE-49、BE-50、BE-57、BE-58、BE-61、BE-62、BE-63、BE-64、BE-65、BE-66、BE-70、BE-71、BE-72、BE-73 |
| FR-017 | US1 | FE-04、FE-05 |
| FR-018 | US1 | FE-06 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-11 |
| SC-004 | US2、US3 | BE-59、BE-60 |
| SC-005 | US3 | BE-55、BE-56、FE-11 |

只有後端案例涵蓋的權限、併行、重播及儲存斷言需要精確請求與首次唯讀結果，瀏覽器控制不提供資料來源歸因。FR-017、FR-018 與 NFR-001 只由前端量測或驗證，API 不含原模式的介面、樣式或畫面出現時間。

FR-007 的清席和準備值由後端唯讀驗證；前端僅核對已關房碼的提示。FR-014 的純文字呈現由前端驗證，HTTP 的原文回傳是輸入來源。

## 風險與未涵蓋

- HTTP 參考流程啟動 online profile，定時器可能先評估。HTTP 案可斷言傳輸、權限、回應及回應後已保存值，無法單靠此證據歸因。無 HTTP 的 Store 評估案例可獨立觸發評估。聊天命令沒有已查證的等價 Store 入口。
- 交易失敗中斷、回應遺失後的恢復只透過相同操作重送、併行與資料恢復觀察。缺少可確定位置的公開故障注入；特定半途失敗的回滾尚未證明。
- 同機、人機保留模式按可查證的落子與輪替驗證，研究未提供電腦策略規格。
- 畫面識別器、聊天送出按鈕文字、連線競態下錯誤優先序未列合約。使用可見行為與適用代碼集合。
- BE-02 只看得到原房，尚無公開列房或可重現識別來查拒絕時是否偷偷建立第二房。
- 持久 paused 缺少唯讀房間狀態，已離席者的最後在線無法透過 members 讀回。這些缺口不以快照或其他寫入操作推定。
- 在線對手分支中，排程可在 BE-61、BE-62 或 BE-65 回應及首讀前補存 timeout，故目前只能證明通過時讀到終局、發訊權限、清單、收據及時間符合。暫離對手分支的原 paused 及 in_progress 可能本來已存在，BE-63、BE-64、BE-66 和 US2 對應的暫離拒絕案例不能藉此證明重新評估。這些案例仍可識別提前終局、錯誤續期、洩漏或越權變更。要歸因須能排除排程或獨立取得寫入者與提交時點。
- 對已穩定裁定的 GET，比較原裁定可辨識覆寫，但在線且尚未保存 timeout 的 GET 路徑仍缺排程隔離。同步與重播快照各有獨立查驗。
- FE-02 及跨房回應切片的首次觀測需要可控制／可觀測交付次序；參考摘錄未驗證瀏覽器或應用接線。
