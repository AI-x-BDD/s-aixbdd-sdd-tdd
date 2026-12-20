# Test Plan: 四子棋線上雙人對戰

**Spec**: specs/001-connect-four-online/spec.md  
**Plan**: specs/001-connect-four-online/plan.md

## 測試範疇

- **納入**：三個 User Story 的受保護結果、原模式回歸、MySQL 持久一致性、雙前景頁同步門檻。
- **不納入**：公開配對、會員、排行、對戰技能、線上再戰或單方重開、跨裝置接管和歷史清單，依 spec.md 的 Out of Scope。FR、NFR、SC 均有案例。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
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
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | 後端 |

## 測試組

| 測試組 | 介面 | 測試層級 | 工具 | 測試命令 |
| --- | --- | --- | --- | --- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | 公開 Store 與真 MySQL、HTTP 整合 | JUnit 5、Spring Boot Test、Testcontainers、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Chromium 畫面、雙頁驗收 | Playwright Chromium | `npm --prefix connect-four/frontend run test:e2e` |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 提供有權雙席、可觀測的棋局與已確認棋步。 |
| 2 | US2 離線後在期限內續局 | US1 | 從有權雙席及已確認第一手開始，比較原位與終局。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 對同一棋局驗證聊天不動盤及到期後的讀寫限制，使用 US2 的同步與裁定邊界。 |

## 測試資料與環境

### 環境

- **資料庫**：每案從隔離的 MySQL 8.4 `connect_four_test` 空資料開始並套用遷移；同案重啟 HTTP 沿用資料庫。獨立 Store 使用同一隔離 MySQL 的連線，該組案例不啟動 HTTP 應用。
- **識別**：小明、小華、小美持各自高熵 Bearer。Store 使用原 Bearer 雜湊及請求摘要。UUID n 指有效固定值 `40000000-0000-4000-8000-0000000000nn`，nn 為十進位兩位的 n；多手棋使用每手不同 UUID（100 起，用末十二位表示）；房、棋局、會員 ID 取自成功回應或 Store 建立時的識別值。
- **時間**：邊界案例 t=0 固定 2026-12-13T00:00:00Z，t 為相對秒，微秒依 D3。開局後兩席在 t=0 各同步一次以建立共同基線。無關時間的後端案例維持 t=0。research.md §3–4 證實參考環境可控制 Clock、跨 HTTP 重啟與注入資料連線。HTTP 排程的實際啟用與隔離未經驗證。獨立 HTTP 整合的 port 由系統配置；下列 8194／5194 用於雙頁服務。純 Store 使用已遷移的隔離資料庫、案內單一呼叫者與固定或可推進的測試 Clock，從建立前提至首次唯讀觀測都不啟動 HTTP 或排程。到期案在跳時後先用 SELECT 邊界確認有無既有終局，執行一次目標命令後立即以同一唯讀邊界讀取，期間不呼叫其他命令。
- **先手**：受控先手預設小明，準備案例另以小華驗證另一合法輸出，參考 helper 目前固定 0，另一值依 research §4 所規劃的注入來源待實作。紅黃席與原會員 ID 取自建房、入房回應。
- **雙頁**：測試用 Chromium 的兩個獨立瀏覽器情境，以原頁重整保留原席。瀏覽器連正式測試 HTTP 與獨立資料庫，測試前後端埠採 research.md §2 的 5194、8194。候選服務與畫面尚待開發。
- **同步量測**：兩頁連線並在前景，在同一主機、不加網路延遲、使用實際時鐘與前景每秒同步。以共用單調時基從小明落子成功確認到小華畫面出現新棋及回合記錄一次時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| Store 小明房 | PLAN01、小明原席 | 依 DB-01 對公開 Store 以 PLAN01 及小明身分建房。 | US1 DB-01 之後 |
| 小明房 | 小明獨占等候房 | 小明 UUID 1、nickname=小明，POST /api/online/rooms；保存回傳 ID 與房碼。 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華未準備 | 在「小明房」用 UUID 2、nickname=小華、原 code，POST /api/online/rooms/join。 | US1 BE-03 之後 |
| 空盤對局 | 雙席、空棋盤、小明先手 | 在「雙席等候」分別以 UUID 4、5 POST /api/online/rooms/{roomId}/ready。 | US1 BE-06 之後 |
| 一手棋局 | 欄 1 底格小明棋，輪到小華 | 在「空盤對局」用 UUID 7、原 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves；畫面案可用「線上雙人」建房、加入、雙方準備，小明按欄 1。 | HTTP 自 US1 BE-09；雙頁自 US1 FE-01，均於該案之後 |
| 七手終局 | 小明直連四獲勝 | 在「空盤對局」以新操作 UUID 依序交替下 1,2,1,2,1,2,1，從首手起手數遞增。 | US1 BE-17 之後 |
| 期限時序 | 已確認一手，兩席 t=0 | HTTP 由「一手棋局」開始，兩席 POST /api/online/rooms/{roomId}/sync。純 Store 由「Store 小明房」以小華 ID、暱稱、黃席、原雜湊及 t=0 呼叫 addMember，依 DB-02 建局、保存第 1 手，兩席於 t=0 以 roomId、各原雜湊與同一測試 Clock 呼叫 Store.sync。需測小明當前回合時，以相同棋局前提保存第 2 手欄 2；需重播時，以 Store.play 生成第 1 手及其收據，代替 addMove 鋪入該手。保留原操作 ID、摘要與參數。 | HTTP 自 US2 BE-24 後；直接 Store 自 US2 DB-03 後。兩者的首次案例明列建立步驟，純 Store 原落子收據變體自 DB-07 後 |
| 在線對手時序 | 小明 t=0、小華 t=26 | 在「期限時序」只讓小華以原席 POST sync 或以原雜湊呼叫 Store.sync，固定 t=26；此後首讀前停止兩席輪詢，只送本案目標操作。 | Store 自 US2 DB-03 後；HTTP 自 US2 BE-24 後 |
| 暫離對手時序 | 小明 t=0、小華 t=10 | 在「期限時序」只讓小華以原席 POST sync 或以原雜湊呼叫 Store.sync，固定 t=10；此後首讀前停止兩席輪詢，只送本案目標操作。 | Store 自 US2 DB-04 後；HTTP 自 US2 BE-34 後 |
| 已有訊息 | 一手棋局及小明「你好」一筆 | 在「一手棋局」以小明 UUID 9、messageText=你好 POST /api/online/rooms/{roomId}/messages，保留原 receipt。 | US3 BE-44 之後 |

## 測試案例

比對方式：等於採型別和值逐一比較，棋盤逐格比較，收據逐欄比較；恰好指基數及成員相符，順序以案中列序為準；保留、仍、不變表示與操作前已保存或顯示的同一值相等；∅、空、null 採各欄允許的空值；不含表示回應全文無受保護訊息或欄位；≤ 含指定門檻；只允許列出的狀態集合。所有案例先解析各生成值，再按來源引用。

### US1 與朋友從建房玩到終局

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
- **觀測通道**：每次回應後立即讀 `members(roomId)`；第一次首讀完成才送重播。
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
- **觀測通道**：每次回應後立即讀 `members(roomId)`；第一次首讀完成才送重播。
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
- **輸入**：小明 UUID 4、小華 UUID 5 併行準備，小華同 UUID 在首讀後重送。另一獨立房依序準備，先手控制選小華，第一人完成後先讀席位與棋局，再送第二人的準備。
- **觀測通道**：各次回應、`members(roomId)` 和 `savedGame(roomId)`；併行兩回應後、重送前先讀棋局。
- **預期輸出**：準備回應 200，重播的小華收據相等。順序組第一席準備後只該席旗標為 true 且無已存棋局，第二席後兩旗標為 true。重送前後為同一棋局。已開局快照與已存棋局 ID 一致，盤面 42 格空、手數 0，當前會員與受控先手一致。
- **必須不變**：兩個原席相同，由快照取證。
- **預期 Red**：重送後 game ID 不同。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 離開等候房釋位並清準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止空席釋出後留有前一輪準備。
- **前置條件**：Fixture「雙席等候」；小明 UUID 4 準備，回應房仍 waiting 且小明 ready=true。
- **輸入**：小華 UUID 6 離開；首次讀取後小美以 UUID 3 和原房碼加入。
- **觀測通道**：離開 HTTP 回應；先讀 `members(roomId)`，才送小美的加入，並讀加入回應。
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
- **預期輸出**：200，lastMove 為欄 1 底列 1 且 assignedSeat 為小明原席棋色的棋；棋盤恰好一顆，moveCount=1、turnNumber=2、currentMemberId 為小華，保存第 1 手欄 1。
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

#### BE-17 直連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「直連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,1,2,1,2,1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：第 7 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=7，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照；唯讀回傳完整棋步與輸入欄序逐手相同，包含末手。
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
- **預期輸出**：第 7 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=7，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照；唯讀回傳完整棋步與輸入欄序逐手相同，包含末手。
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
- **預期輸出**：第 13 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=13，currentMemberId 與 turnNumber 為 null；另驗第 3 手欄 2 為 rowNumber=2；保存結果及勝方同快照；唯讀回傳完整棋步與輸入欄序逐手相同，包含末手。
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
- **預期輸出**：第 13 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=13，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照；唯讀回傳完整棋步與輸入欄序逐手相同，包含末手。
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
- **預期輸出**：第 42 手回 200，room.status=finished，game.result=draw，winnerMemberId=null、moveCount=42，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照；唯讀回傳完整棋步與輸入欄序逐手相同，包含末手。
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
- **預期輸出**：第 42 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小華 ID、moveCount=42，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照；唯讀回傳完整棋步與輸入欄序逐手相同，包含末手。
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
  5. 小華開始交替下欄 2、1、2、1、2、1，每手等待兩頁確認同一盤面、手數與當前行棋者。
- **觀測通道**：兩頁的房碼、席位、棋盤格、手數、回合文字、各欄是否可用；落子確認時間與對手畫面時間。
- **預期輸出**：
  1. 小明看到房碼、自己座位及「等待朋友加入」。
  2. 兩頁房碼相同，均看到小明與小華及自己的座位。
  3. 兩頁顯示同一空盤和 0 手，只小明頁可落子。
  4. 小華頁在 ≤2 秒顯示欄 1 底格的小明棋、1 手及「輪到你了」；小明頁同盤同手數、欄按鈕停用。
  5. 兩頁均顯示「小明獲勝」、7 手、小明在欄 1 底四格，且全部欄位停用。
- **必須不變**：原房碼及雙方座位持續一致，以兩頁所見比對。
- **預期 Red**：小華看到不同盤面、未及時換手，或任一頁第七手後仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到低版本不能回退

- **類型**：TDD Slice
- **介面／seam**：F2／同房同步與棋盤
- **意圖**：防止舊同步回應把新棋步消掉。
- **前置條件**：Fixture「一手棋局」；小華頁先顯示手數 1。
- **輸入**：讓同房手數 0 的較低 revision 同步回應在手數 1 的較高 revision 之後送達小華頁。使用瀏覽器攔截／釋放公開同步回應，待低版本回應處理後、在允許下一份同步回應送達前讀取畫面。
- **觀測通道**：小華頁棋盤、手數與欄按鈕。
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
- **預期輸出**：玩家棋落欄 1 底格，電腦行棋期間停用輸入，接著出現一顆合法電腦棋並交回合。
- **必須不變**：玩家已確認的棋子位置保留。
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
- **前置條件**：Fixture「雙席等候」；新開小美頁；另一資料組使用 BE-08 的已失效房碼。
- **輸入**：小美填暱稱、原房碼並按「加入房間」。
- **觀測通道**：小美頁與原房席位。
- **預期輸出**：房滿顯示「房間已滿」，失效房碼顯示「找不到房間，或房碼已失效」；兩組小美均未入房。
- **必須不變**：小明與小華仍在原座位。
- **預期 Red**：小美頁顯示自己已入房。
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁重整、等待重連提示、離開確認 | F3 | 正確顯示原座位或終局並鎖盤 | 誰寫入裁定 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 真憑證、回應形狀、返回、終局 | 排程可能先寫入相同結果 |
| OnlineRoomStore.assessRooms、members、savedGame | D2、D3 | 以單獨時鐘觸發的延期裁定及已提交資料 | Controller 接線、排程實際啟用 |
| OnlineRoomStore.play、leave、sync | D2、D3 | 具原憑證雜湊與實際 MySQL 的操作結果 | Bearer 解析及 HTTP 映射；命令實作效果待案例證實 |

候選比較（research §3–4、plan 的 B3、OpenAPI 各命令、參考排程及測試環境）

- DB-03／04 選 Store.assessRooms，只執行無使用者的評估。BE-42 的重啟排程可能先提交相同結果，DB-03 證明評估，DB-10 的延後 Store.sync 證明同步路徑。
- BE-27／28／29／34／35 的目標是原席新落子，DB-05／06 選原雜湊、同一局、正確手數與時間的 Store.play；BE-33／40 的目標是本人舊落子重播，DB-07 須先有同操作成功收據。角色、t=0／26 與 0／10 的前提不互代，addMove、領域 play 或 assessRooms 無法同時保留原憑證、重播與交易。
- BE-30／31／36／37 的目標是原席離房，DB-08 選具相同時間、資格與原雜湊的 Store.leave。assessRooms 可代寫 timeout，不能代替合法離席、保留逾期席位或判認輸。BE-37 的認輸和 BE-41／43 的正常離席、重播與既有勝負仍由 HTTP 觀測。
- BE-32／38 的目標是逾期席本人同步，DB-09 選 Store.sync；BE-24／39 的目標是合格席的首次返回，HTTP 限定無第二個原席同步，直接核對只有該席續期。其他請求不能替代指定角色。到期同步的帶訊息快照由 BE-60 驗證。
- Controller／HTTP 可執行各原命令並證明 Bearer、傳輸、授權、可見快照及接線；online 排程可以先寫相同裁定。Service.play、leave、sync 接收原 Bearer 並是同操作候選，但沒有可確認的完整無排程建構與交易接線。Domain.play、resign、checkIn、evaluate、snapshot 可檢查部分規則，缺原憑證、收據或已提交資料。Store 的同步及評估可另寫結果，均在首次讀取之後才可追加；savedGame、moves、members 是 SELECT 唯讀，不能觸發目標操作。直接 Store 的回傳及保存證據不延伸至 HTTP 代碼、Bearer 解析、Controller、排程啟用或瀏覽器呈現。

#### DB-03 依歷史在線狀態完成延後評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止遲到的評估以當下雙方皆過期覆蓋原已生效的勝負。
- **前置條件**：Fixture「Store 小明房」，無 HTTP 服務。依 DB-02 加小華、建局及保存第 1 手欄 1。原兩席以各自雜湊與 roomId 在 t=0 呼叫 Store.sync，並唯讀確認兩席時間均為 t=0；小華以同一公開方法在 t=26 同步，確認小華時間為 t=26、小明仍為 t=0。
- **輸入**：把 Clock 直接移到 t=56，先確認尚未保存終局，再執行一次 `assessRooms(Clock)`。
- **觀測通道**：首讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：result=timeout，winner 等於小華 ID。
- **必須不變**：棋步及最後在線小明 t=0、小華 t=26。
- **預期 Red**：讀到 void 且無勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-04 雙方到期才作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`
- **意圖**：防止第一席到期時把暫離對手提前判勝。
- **前置條件**：Fixture「期限時序」的純 Store 執行，無 HTTP；小華於 t=10 同步。
- **輸入**：設 Clock 為 t=30 執行一次評估，取得首讀後設為 t=40 再評估。
- **觀測通道**：每次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：t=30 result=in_progress，winner 為空；t=40 result=void，winner 為空。
- **必須不變**：棋步及兩席最後在線 t=0、t=10。
- **預期 Red**：t=30 已有 timeout，或 t=40 仍未作廢。
- **需求依據**：FR-010、US2-4

#### DB-05 五秒暫離生效後落子不能提交

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止落子只有先由背景程序標記暫離才被拒絕。
- **前置條件**：Fixture「期限時序」的純 Store 執行；跳時前後先讀原棋局與席位，首讀前只有目標命令。 小華 t=4 同步。
- **輸入**：t=5，以小華原雜湊、UUID 8、合法請求摘要、原 gameId、手數 2、欄 2 與該時點 Instant 呼叫 play。
- **觀測通道**：命令回傳或拒絕、完成後立即讀 savedGame(roomId)、moves(gameId)、members(roomId)。
- **預期輸出**：未確認該手；只保存第 1 手欄 1，result=in_progress。
- **必須不變**：原棋步、棋局、先手與兩席最後在線時間等於輸入前；離席分支只比較仍保留的會員。
- **預期 Red**：首次讀到第 2 手欄 2。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-06 新落子不能略過到期判定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止新落子忽略到期條件並留下錯誤保存結果。
- **前置條件**：Fixture「期限時序」的純 Store 執行；跳時前後先讀原棋局與席位，首讀前只有目標命令。 小明最後在線 t=0，小華最後在線各取 t=26 與 t=10，各組獨立房，呼叫前保存 in_progress。
- **輸入**：t=30 各分支各執行一次 play，帶原雜湊、UUID 8、對應請求摘要及原 gameId：小明用兩手棋局送第 3 手欄 1，小華用一手棋局送第 2 手欄 2。
- **觀測通道**：命令回傳或拒絕、完成後立即讀 savedGame(roomId)、moves(gameId)、members(roomId)。
- **預期輸出**：四組均未確認新棋步。t=26 基線組保存 timeout、勝方小華；t=10 基線組保存 in_progress、無勝方。
- **必須不變**：原棋步、棋局、先手與兩席最後在線時間等於輸入前；離席分支只比較仍保留的會員。
- **預期 Red**：t=26 基線組返回拒絕但首次仍讀到 in_progress，或 t=10 基線組提前終局。
- **需求依據**：FR-005、FR-009、FR-010、US2-4

#### DB-07 到期落子重播保存當前裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止讀到原收據便跳過到期判定。
- **前置條件**：Fixture「期限時序」的純 Store 執行；跳時前後先讀原棋局與席位，首讀前只有目標命令。 小明以 Store.play 在 t=0 成功寫第 1 手欄 1，保存原收據；小華最後在線各取 t=26／10，使用獨立房。
- **輸入**：t=30 用小明原雜湊、原 UUID 7、原摘要、相同棋局、手數 1、欄 1 與當下 Instant 重播 play。
- **觀測通道**：命令回傳或拒絕、完成後立即讀 savedGame(roomId)、moves(gameId)、members(roomId)。
- **預期輸出**：可讀原收據欄位相等；t=26 基線組保存 timeout、小華勝；t=10 基線組保存 in_progress、無勝方。
- **必須不變**：原棋步、棋局、先手與兩席最後在線時間等於輸入前；離席分支只比較仍保留的會員。
- **預期 Red**：原收據仍正確，但在線對手分支首讀 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-08 到期分支的離房保護正確終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止離席以錯誤的到期資格或先後次序改變終局。
- **前置條件**：Fixture「期限時序」的純 Store 執行；跳時前後先讀原棋局與席位，首讀前只有目標命令。 小明最後在線 t=0，小華各以 t=26、t=10 作獨立基線，保存結果仍為 in_progress。
- **輸入**：t=30 用小明或小華原雜湊、各自 UUID 6 與離席摘要、原 roomId、該時刻 Clock 呼叫 leave。每一角色和基線組合使用獨立房。
- **觀測通道**：命令回傳或拒絕、完成後立即讀 savedGame(roomId)、moves(gameId)、members(roomId)。
- **預期輸出**：小明被拒且仍在原席，小華離席。t=26 基線兩角色均保存 timeout、小華勝；t=10 基線小明被拒時仍 in_progress、無勝方，小華合法離席時保存 resignation、小明勝。
- **必須不變**：原棋步、棋局、先手與兩席最後在線時間等於輸入前；離席分支只比較仍保留的會員。 保留席位身分相同。
- **預期 Red**：合格在線小華離席後變成小明因認輸獲勝，或暫離小華離席後沒有認輸結果。
- **需求依據**：FR-008、FR-010、FR-016、US2-1、US2-4

#### DB-09 到期席同步依另一席資格判定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止到期本人同步略過應有的判定。
- **前置條件**：Fixture「期限時序」的純 Store 執行；跳時前後先讀原棋局與席位，首讀前只有目標命令。 小華各在 t=26 或 t=10 同步並保留關鍵時間，此後無其他同步。
- **輸入**：t=30 用原 roomId、小明雜湊、該時刻 Clock 呼叫 sync。
- **觀測通道**：命令回傳或拒絕、完成後立即讀 savedGame(roomId)、moves(gameId)、members(roomId)。
- **預期輸出**：兩組回傳的 Membership 仍為小明原席且 Room 屬原房；t=26 基線組為已保存 timeout、小華勝；t=10 基線組無終局、返回 paused。
- **必須不變**：原棋步、棋局、先手與兩席最後在線時間等於輸入前；離席分支只比較仍保留的會員。
- **預期 Red**：同一原席可讀，但 t=26 基線組首讀仍 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-10 延後同步保存先前已生效的勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止延遲同步以兩席當下皆過期改判作廢。
- **前置條件**：Fixture「期限時序」的純 Store 執行；跳時前後先讀原棋局與席位，首讀前只有目標命令。 小華 t=26 同步；下一個命令直到 t=56，確認首個同步前仍未保存終局。
- **輸入**：t=56 用原 roomId、小明雜湊、該時刻 Clock 呼叫 sync。
- **觀測通道**：命令回傳或拒絕、完成後立即讀 savedGame(roomId)、moves(gameId)、members(roomId)。
- **預期輸出**：回讀同一原席終局，首次保存讀到 timeout、小華勝。
- **必須不變**：原棋步、棋局、先手與兩席最後在線時間等於輸入前；離席分支只比較仍保留的會員。
- **預期 Red**：收到終局但首讀為 void 或 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-24 同步可在期限前原位返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚差一微秒才到期就拒絕原身分返回。
- **前置條件**：Fixture「一手棋局」；兩席以原 Bearer 在 t=0 呼叫 POST /api/online/rooms/{roomId}/sync；由 members 確認時間基線。小華於 t=26 以相同路徑與原 Bearer 同步，確認只有小華續期；停止服務，在同一資料庫重啟。關閉兩頁輪詢。
- **輸入**：t=29.999999，小明用原 Bearer 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，room.status=playing，youMemberId=小明 ID，原 gameId、moveCount=1、turnNumber=2、currentMemberId=小華、canAct=true；小明 lastSeenAt=t=29.999999。
- **必須不變**：小華最後在線 t=26、舊棋步和原座位。
- **預期 Red**：改發新席位或只給受限快照。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-25 房碼無法接管原座位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證憑房碼取得原會員席位。
- **前置條件**：Fixture「期限時序」，t=6；小美只知道房碼與測試觀測用房間 ID。
- **輸入**：小美使用自己的 Bearer、UUID 3、暱稱小美以房碼加入，再嘗試同步。
- **觀測通道**：先讀加入回應和 `members(roomId)`，才送同步，再讀同步回應與席位。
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
- **輸入**：t=5，小華 UUID 8，原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_PAUSED，首讀仍只有第 1 手；小華再同步看到 paused 與原棋盤。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：門檻時存下第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-28 小明於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「在線對手時序」的兩手變體，先在 t=0 小華下第 2 手欄 2，輪到小明，再建立 t=26 基線。
- **輸入**：t=30，由小明送 UUID 8、原 gameId、turnNumber=3、columnNumber=1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存兩手依序欄 1、2、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-29 小華於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「在線對手時序」。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_FINISHED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-30 小明於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「在線對手時序」。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-31 小華於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「在線對手時序」。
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
- **前置條件**：Fixture「在線對手時序」。
- **輸入**：t=30，由小明使用原 Bearer 同步，不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。 快照 messages=[]；快照盤面保留第 1 手，game.result 與 winnerMemberId 對應timeout、勝方為小華；首次唯讀保持兩席最後在線值。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、US2-4

#### BE-33 小明於在線對手逾期裁定情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「在線對手時序」。
- **輸入**：t=30，由小明使用原 Bearer 完整重送 UUID 7、同一 gameId、第 1 手欄 1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。 快照 messages=[]；快照盤面保留第 1 手，game.result 與 winnerMemberId 對應timeout、勝方為小華；首次唯讀保持兩席最後在線值。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-34 小明於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」的兩手變體（t=0 小華已下第 2 手欄 2，輪到小明）；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明送 UUID 8、原 gameId、turnNumber=3、columnNumber=1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：已存兩手依序欄 1、2、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-35 小華於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「暫離對手時序」。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_PAUSED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### BE-36 小明於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「暫離對手時序」。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-37 小華於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「暫離對手時序」。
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
- **前置條件**：Fixture「暫離對手時序」。
- **輸入**：t=30，由小明使用原 Bearer 同步，不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=paused、canAct=false、game.moveCount=1；保存結果為 in_progress，無勝方。 快照 messages=[]；快照盤面保留第 1 手，game.result 與 winnerMemberId 對應in_progress、無勝方；首次唯讀保持兩席最後在線值。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-39 小華於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「暫離對手時序」。
- **輸入**：t=30，由小華使用原 Bearer 同步，不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=finished、game.winnerMemberId=小華 ID，lastSeenAt=t=30；保存結果為 timeout，小華 ID。
- **必須不變**：小明最後在線 t=0、原棋步與座位。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-40 小明於另一席暫離情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「暫離對手時序」。
- **輸入**：t=30，由小明使用原 Bearer 完整重送 UUID 7、同一 gameId、第 1 手欄 1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=paused、canAct=false；保存結果為 in_progress，無勝方。 快照 messages=[]；快照盤面保留第 1 手，game.result 與 winnerMemberId 對應in_progress、無勝方；首次唯讀保持兩席最後在線值。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-41 正常對局的原席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中離席沒有保存認輸結果。
- **前置條件**：Fixture「期限時序」，t=1 從小明原憑證送操作。
- **輸入**：小明 UUID 6 離開；完成第一次的唯讀觀測後才原樣重送。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。重送後再次讀取棋局與保留席位，並比對兩次回應。
- **預期輸出**：首次讀 result=resignation、勝方小華，小明已離席；兩次 200 且 receipt 相等，重播 room=null。
- **必須不變**：保留原棋步、小華席位及其最後在線。
- **預期 Red**：離開 200 但第一次查詢仍 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-42 遲到回應仍依原期限勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止停機後第一次請求將已生效的勝負判成作廢。
- **前置條件**：Fixture「在線對手時序」；小華於 t=26 成功同步後停機；t=56 用同一資料庫重啟。
- **輸入**：小明使用原憑證 t=56 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=finished，canAct=false，game.result=timeout，winnerMemberId=小華；首讀保存相同裁定。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。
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
  1. 只隔離小明頁的連線；小華於 t=4 同步，t=5 取得更新，嘗試下欄 2。
  2. t=25 恢復小明連線並重整原頁，確認當次同步成功；小華 t=24 已同步。控制同步回應與業務時鐘，按回應確認各設定時點。
  3. 在小明 t=25 同步成功後立即再次隔離該頁，不再允許任何小明同步；小華 t=51 同步成功並於 t=55 確認結果。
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

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| 原頁聊天室、文字內容、重整 | F4 | 原字串、發訊者、順序、可見權限 | 拒絕時是否曾寫入再修復 |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages | B4、D4 | 發訊、權限、排序、持久讀回 | 研究沒有可確認的公開 Store 聊天方法；不能單靠 HTTP 排除排程先裁定 |
| POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members | B3、D2、D3 | 受限快照與首次唯讀棋局、最後在線 | sync 是可能另寫狀態的命令；Store 讀取不觀察聊天收據 |

B4 候選及首次觀測（OpenAPI sendMessage、listMessages 及 research §3）

- BE-52–55 的目標是原席新發訊，BE-56／57 是原發訊者重播，僅 HTTP POST 有相應的公開合約；原席 GET 只讀、Store SELECT 不讀聊天收據，sync、離房、行棋、排程與直接 assessRooms 都可先處理裁定，不能替代相同的發訊權限、收據和寫入交易。保留 POST 後先讀 savedGame 和 members、才由尚合格原席 GET。帶訊息的 BE-60 仍用 HTTP sync；DB-09 和 BE-38 可保護棋局與資格，但不觀測已有訊息是否洩漏。
- BE-58／59 的目標是原過期席 GET，主要觀測 HTTP 拒絕與訊息隔離。t=0／10 時正常評估只等待，檢查已存棋與在線不變；t=0／26 時排程本身可提交終局，先驗已保存終局不改判。未保存終局與背景競合時的寫入者限制列於風險。

#### BE-44 訊息的字數與原文保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止按 UTF-16 長度錯誤拒絕合規 Unicode 碼位。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：各用獨立房，分別以同一原席發送 1、99、100 個「😀」，UUID 9。
- **觀測通道**：發訊回應、原席 GET 及 `savedGame(roomId)`。 請求前後用 savedGame 與 members 唯讀核對棋步及在線時間；無額外同步。
- **預期輸出**：均 200，messages 恰好一筆，原文與暱稱相等，sequenceNumber=1。
- **必須不變**：原棋步與行棋者保留。 原棋步、棋局結果與兩席最後在線時間等於基線。
- **預期 Red**：100 個 emoji 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、FR-015、US3-1

#### BE-45 拒絕MESSAGE_BLANK

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小明以 UUID 10 發送兩個 ASCII 空格。
- **觀測通道**：HTTP 回應；立即由原席 GET，讀 `savedGame(roomId)`。 請求前後用 savedGame 與 members 唯讀核對棋步及在線時間；無額外同步。
- **預期輸出**：400，code 等於 MESSAGE_BLANK。
- **必須不變**：只保留原本那一筆訊息、原棋步與結果。 原棋步、棋局結果與兩席最後在線時間等於基線。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-46 拒絕MESSAGE_TOO_LONG

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小明以 UUID 10 發送101 個「好」。
- **觀測通道**：HTTP 回應；立即由原席 GET，讀 `savedGame(roomId)`。 請求前後用 savedGame 與 members 唯讀核對棋步及在線時間；無額外同步。
- **預期輸出**：400，code 等於 MESSAGE_TOO_LONG。
- **必須不變**：只保留原本那一筆訊息、原棋步與結果。 原棋步、棋局結果與兩席最後在線時間等於基線。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-47 房外訪客無法讀取

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證取得房內訊息能力。
- **前置條件**：Fixture「已有訊息」；小美未入房。
- **輸入**：小美憑自己的 Bearer 讀取清單。
- **觀測通道**：小美 HTTP 回應、原身分 GET。 請求前後用 savedGame 與 members 唯讀核對棋步及在線時間；無額外同步。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：原訊息內容與順序。 原棋步、棋局結果與兩席最後在線時間等於基線。
- **預期 Red**：回 200 或揭露「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-48 房外訪客無法發送

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證取得房內訊息能力。
- **前置條件**：Fixture「已有訊息」；小美未入房。
- **輸入**：小美憑自己的 Bearer 送 UUID 10、messageText=「房外」。
- **觀測通道**：小美 HTTP 回應、原身分 GET。 請求前後用 savedGame 與 members 唯讀核對棋步及在線時間；無額外同步。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：原訊息內容與順序。 原棋步、棋局結果與兩席最後在線時間等於基線。
- **預期 Red**：小美取得 200 或在原席清單出現房外送出的「房外」。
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
- **觀測通道**：兩次回應，雙方各 GET 一次。 請求前後用 savedGame 與 members 唯讀核對棋步及在線時間；無額外同步。
- **預期輸出**：兩次 200，雙方清單相同，序號恰好依序為 1、2，每筆對應回應的正確發訊者與原文。
- **必須不變**：無既有訊息；兩頁的棋步與回合保留。 原棋步、棋局結果與兩席最後在線時間等於基線。
- **預期 Red**：兩回應回報相同序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-51 重啟後原席原順序讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟遺失訊息或打亂同房順序。
- **前置條件**：Fixture「已有訊息」；小華 UUID 10 接著發「收到」，重啟前由原席 GET 並保存兩筆完整順序。
- **輸入**：停止 HTTP 再用同一資料庫重啟，在 t=1 先以原身分 GET，確認重啟後首次唯讀結果，再讓兩席同步。
- **觀測通道**：兩份快照與原席 GET 回應。
- **預期輸出**：各為 200，原房與原席 ID 相同，棋步及手數仍為第 1 手欄 1；按序讀到小明「你好」及小華「收到」。
- **必須不變**：已確認房、席位、棋步、結果及訊息順序。
- **預期 Red**：重啟後只剩一筆訊息。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-52 到期聊天：小明、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-53 到期聊天：小華、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，新增序號 2；保存結果為 timeout，小華勝。清單為原筆加新筆，順序固定。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-54 到期聊天：小明、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-55 到期聊天：小華、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，新增序號 2；保存結果為 in_progress，無勝方。清單為原筆加新筆，順序固定。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-56 到期聊天：小明、對手在線、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，room 快照 canAct=false、messages=[]、status=finished；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-57 到期聊天：小明、對手暫離、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，room.canAct=false、room.messages=[]、status=paused；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-58 到期聊天：小明、對手在線、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步。t=30 先由小明以原 Bearer sync 一次，確認已保存 timeout、小華勝及兩席時間仍為 t=0／26。兩頁後續不輪詢；此時建立 GET 前的已裁定基線。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息；首讀仍為 timeout、小華勝，合格小華讀到且只讀到原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-59 到期聊天：小明、對手暫離、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息；保存仍為 in_progress、無勝方，合格小華讀到且只讀到原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-60 到期同步只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期身分從同步讀取原聊天室。
- **前置條件**：Fixture「已有訊息」；兩席最後在線起於 t=0，小華 t=10 同步，之後關閉兩頁輪詢。
- **輸入**：t=30 小明用原憑證同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由小華 GET。
- **預期輸出**：200，status=paused、canAct=false、messages=[]，小華 GET 仍讀到「你好」。 快照盤面保留第 1 手，game.result 與 winnerMemberId 對應in_progress、無勝方；首次唯讀保持兩席最後在線值。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席 lastSeenAt 分別等於該案輸入前基線。
- **預期 Red**：小明快照包含原訊息或時間被續期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-61 到期原席重播建房

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／`POST /api/online/rooms`
- **意圖**：防止到期原席重播建房時重做原命令。
- **前置條件**：Fixture「一手棋局」；保存小明原建房成功回應與輸入。小明 t=0、小華 t=26，之後無頁面同步。
- **輸入**：t=30 由小明用原 Bearer 與 UUID 1 重送，輸入 nickname=小明。
- **觀測通道**：HTTP 回應；立即用 savedGame 與 members 讀已提交狀態，無其他測試請求。
- **預期輸出**：201，receipt 逐欄與首次相同；room 為原房終局，canAct=false、messages=[]，game.result=timeout、勝方小華；首讀保存同一裁定。
- **必須不變**：原棋局、棋步、席位及兩席最後在線等於輸入前。
- **預期 Red**：回應的收據或目前快照指向不同房、會員或棋局，或回到可操作快照。
- **需求依據**：FR-010、FR-016

#### BE-62 到期原席重播加入

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／`POST /api/online/rooms/join`
- **意圖**：防止到期原席重播加入時重做原命令。
- **前置條件**：Fixture「一手棋局」；保存小華原加入成功回應與輸入。小華 t=0、小明 t=26，之後無頁面同步。
- **輸入**：t=30 由小華用原 Bearer 與 UUID 2 重送，輸入 code=原房碼、nickname=小華。
- **觀測通道**：HTTP 回應；立即用 savedGame 與 members 讀已提交狀態，無其他測試請求。
- **預期輸出**：201，receipt 逐欄與首次相同；room 為原房終局，canAct=false、messages=[]，game.result=timeout、勝方小明；首讀保存同一裁定。
- **必須不變**：原棋局、棋步、席位及兩席最後在線等於輸入前。
- **預期 Red**：回應的收據或目前快照指向不同房、會員或棋局，或回到可操作快照。
- **需求依據**：FR-010、FR-016

#### BE-63 到期原席重播準備

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止到期原席重播準備時重做原命令。
- **前置條件**：Fixture「一手棋局」；保存小明原準備成功回應與輸入。小明 t=0、小華 t=26，之後無頁面同步。
- **輸入**：t=30 由小明用原 Bearer 與 UUID 4 重送，輸入 原 roomId。
- **觀測通道**：HTTP 回應；立即用 savedGame 與 members 讀已提交狀態，無其他測試請求。
- **預期輸出**：200，receipt 逐欄與首次相同；room 為原房終局，canAct=false、messages=[]，game.result=timeout、勝方小華；首讀保存同一裁定。
- **必須不變**：原棋局、棋步、席位及兩席最後在線等於輸入前。
- **預期 Red**：回應的收據或目前快照指向不同房、會員或棋局，或回到可操作快照。
- **需求依據**：FR-010、FR-016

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
| --- | --- | --- | --- | --- |
| NFR-001 | 對手在 2 秒內看到已確認的一手及新回合 | Acceptance Journey 斷言 | FE-01 | 單一時間上限，可直接判定。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-04、BE-08、FE-06 |
| FR-003 | US1 | BE-06、FE-01 |
| FR-004 | US1 | BE-09、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-23、BE-26、BE-27、BE-28、BE-29、BE-34、DB-05、DB-06 |
| FR-006 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、FE-01 |
| FR-007 | US1 | BE-07、BE-08 |
| FR-008 | US2 | BE-31、BE-37、BE-41、BE-43、FE-08、DB-08 |
| FR-009 | US2 | BE-26、BE-27、BE-35、FE-07、DB-05、DB-06 |
| FR-010 | US2、US3 | DB-03、DB-04、BE-24、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-42、BE-43、FE-07、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、BE-61、BE-62、BE-63 |
| FR-011 | US2、US3 | BE-24、BE-25、BE-42、FE-07、BE-51 |
| FR-012 | US3 | BE-44、BE-49、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、FE-09 |
| FR-013 | US3 | BE-44、BE-45、BE-46、BE-47、BE-48、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、FE-09 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-24、BE-42、FE-07、BE-44、BE-49、BE-50、BE-51、FE-09、DB-10 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-06、BE-10、BE-11、BE-25、BE-30、BE-33、BE-36、BE-40、BE-41、BE-43、BE-49、BE-50、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、DB-07、DB-08、BE-61、BE-62、BE-63 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-10 |
| SC-004 | US2、US3 | BE-24、BE-51 |
| SC-005 | US3 | BE-47、BE-48、FE-09 |

只有後端案例涵蓋的權限、併行、重播及儲存斷言需要精確請求與首次唯讀結果，瀏覽器控制不提供資料來源歸因。FR-017、FR-018 與 NFR-001 只由前端量測或驗證，API 不含原模式的介面、樣式或畫面出現時間。

## 風險與未涵蓋

- HTTP 參考流程啟動 online profile，定時器可能先評估。HTTP 案可斷言傳輸、權限、回應及回應後已保存值，無法單靠此證據歸因。無 HTTP 的 DB-03–10 可各自觸發評估、落子、離席或同步，並觀測實際保存；驗證範圍依各 seam 與案例的回傳能力。BE-27–40、BE-42、BE-52–57、BE-60–63 的 HTTP 首讀不能單獨證明精確提交先後或寫入者。BE-52–57 和 BE-61–63 缺具相同角色、交易和收據且可隔離的公開入口或可證明 HTTP 寫入者／順序的控制；首讀不能歸因於該 HTTP 命令。BE-58 在在線對手且終局尚未提交時同樣無法排除排程寫入，欠缺獨立 GET 寫入者觀測。BE-59 的不變保存值只證明暫離分支尚未出現終局；保存介面未直接讀房間暫停狀態。
- 建房衝突或重播若秘密另建了一間未回傳的房，沒有已知公開枚舉可驗證。BE-01／02 保護回傳原房和可觀測的原席。
- 交易失敗中斷、回應遺失後的恢復只透過相同操作重送、併行與資料恢復觀察。缺少可確定位置的公開故障注入；特定半途失敗的回滾尚未證明。
- 同機、人機保留模式按可查證的落子與輪替驗證，研究未提供電腦策略規格。
- 畫面識別器、聊天送出按鈕文字、連線競態下錯誤優先序未列合約。使用可見行為與適用代碼集合。
