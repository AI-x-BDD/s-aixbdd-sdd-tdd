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
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot、info.description | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、info.description | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2、US3 | 後端 |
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
| 3 | US3 在同一房間交換訊息 | US1、US2 | 對同一棋局驗證聊天不動盤及到期後的讀寫限制。 |

## 測試資料與環境

### 環境

- **資料庫**：每案從隔離的 MySQL 8.4 `connect_four_test` 空資料開始並套用遷移；同案重啟 HTTP 沿用資料庫。獨立 Store 使用同一隔離 MySQL 的連線，該組案例不啟動 HTTP 應用。
- **識別**：小明、小華、小美持各自高熵 Bearer。Store 使用原 Bearer 雜湊及請求摘要。摘要取各案動作、目標及輸入的標準化值，重播沿用原成功請求的摘要。UUID n 指有效固定值 `40000000-0000-4000-8000-0000000000nn`，nn 為十進位兩位的 n；多手棋使用每手不同 UUID（100 起，用末十二位表示）；房、棋局、會員 ID 取自成功回應或 Store 建立時的識別值。
- **時間**：邊界案例 t=0 固定 2026-12-13T00:00:00Z，t 為相對秒，微秒依 D3。期限案由兩原席用當案的同步入口在 t=0 建立共同基線，核對原房、原席及時間。無關時間的後端案例維持 t=0。research.md §3–4 證實參考環境可控制 Clock、跨 HTTP 重啟與注入資料連線。期限 HTTP 案停用雙頁輪詢，首讀前不送其他測試請求。online 排程仍可能先寫，固定時間、重啟與立即首讀均不能排除。純 Store 案只連隔離 MySQL，不啟動 HTTP context，因此沒有定時器或頁面輪詢。
- **先手**：受控先手預設小明，準備案例另以小華驗證另一合法輸出。紅黃席與原會員 ID 取自建房、入房回應。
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
| HTTP 兩手期限盤 | 第 1 手小明欄 1、第 2 手小華欄 2，輪小明 | 「期限時序」中小華 t=0 以原 Bearer 送 UUID 11、原 gameId、turnNumber=2、columnNumber=2。 | US2 BE-24 之後 |
| Store 雙席棋局 | 小明紅席、小華黃席、原 gameId、小明先手 | 「Store 小明房」以小華原雜湊及 t=0 用 addMember 加黃席，再用 createGame 建空盤；一手盤用 addMove(gameId, 1, 1)，兩手盤再存 addMove(gameId, 2, 2)。重播案從空盤執行原命令取得成功收據。 | US1 DB-02 之後 |
| Store 期限時序 | 兩原席最後在線 t=0，指定一手盤或兩手盤 | 「Store 雙席棋局」以兩原席原雜湊及 t=0 Clock 各呼叫 Store.sync，確認各自原席並唯讀核對時間 t=0。 | US2 DB-05 之後 |
| 期限時序 | 已確認一手，兩原席 t=0 | 「一手棋局」的兩原席於 t=0 各以原 Bearer POST /api/online/rooms/{roomId}/sync。 | US2 BE-24 之後 |
| 已有訊息 | 一手棋局及小明「你好」一筆 | 「一手棋局」於 t=0 用小明 UUID 9、messageText=你好 POST /api/online/rooms/{roomId}/messages；保留原 receipt、發訊者及序號 1。 | US3 BE-44 之後 |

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
- **觀測通道**：首次 409 後立即唯讀原房 members(roomId)，其間無其他寫入。
- **預期輸出**：409，code 等於 OPERATION_CONFLICT。
- **必須不變**：原房小明席位及暱稱。
- **預期 Red**：雖回 409，首讀原會員暱稱卻已被改成小美。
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
- **輸入**：小明 UUID 4、小華 UUID 5 併行準備，小華同 UUID 重送，另測先手控制選小華。
- **觀測通道**：記錄每一回應的已開局快照，在併行回應後、重送前先讀 savedGame(roomId)；重送後再讀一次。
- **預期輸出**：三次 200，小華兩份收據相等。每份已開局回應的 gameId、先手都與首讀保存棋局一致；42 格皆空、手數 0、當前會員等於受控先手。
- **必須不變**：兩個原席相同，由快照取證。
- **預期 Red**：兩個已開局回應給出不同 gameId，即使最後只留一局。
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
- **觀測通道**：離開回應後先讀 members(roomId)，再由小美送加入並讀 HTTP 回應。
- **預期輸出**：離開 200，首讀有效席數為 0；原碼加入 404 ROOM_NOT_FOUND。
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
- **前置條件**：Fixture「一手棋局」；確認下一手是第 2 手且小華為當前玩家，兩席均在線。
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
- **前置條件**：Fixture「一手棋局」；小華頁先顯示手數 1。
- **輸入**：讓同房手數 0 的較低 revision 同步回應在手數 1 的較高 revision 之後送達小華頁。
- **觀測通道**：低版本回應送達後、下一份有效同步回應送達前，觀察小華頁棋盤、手數、當前回合及欄按鈕。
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

#### FE-06 加入房滿或已關閉房間時顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止加入遭拒後未顯示該房碼對應的原因。
- **前置條件**：Fixture「雙席等候」作房滿資料列；另一獨立房用 Fixture「小明房」，小明離開並確認原碼失效。小美頁皆未入房。
- **輸入**：小美在「加入房間」填暱稱小美與當列原房碼並送出；兩列各以獨立房執行。
- **觀測通道**：小美頁與原房席位。
- **預期輸出**：房滿列顯示「房間已滿」；關房列顯示「找不到房間，或房碼已失效」。兩列小美都沒有進入等候房。
- **必須不變**：房滿列保留兩原席；關房列仍無有效席。
- **預期 Red**：房滿列誤入等候房，或關房列誤顯示「房間已滿」。
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁重整、等待重連提示、離開確認 | F3 | 正確顯示原座位或終局並鎖盤 | 誰寫入裁定 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 真憑證、回應形狀、返回、終局 | 排程可能先寫入相同結果 |
| OnlineRoomStore.assessRooms、members、savedGame | D2、D3 | 以單獨時鐘觸發的延期裁定及已提交資料 | Controller 接線、排程實際啟用 |
| POST /api/online/rooms/{roomId}/moves（含原重播） | B2 | 原 Bearer 授權、路由、狀態碼、收據、快照、回應後首讀 | 定時器可能先完成裁定 |
| OnlineRoomStore.play、leave、sync | D2、D3 | 同房同原席憑證雜湊的操作結果與 MySQL 首讀，可隔離命令交易 | Bearer 解析與 HTTP 映射、序列化、受限欄位由原 HTTP 案保護 |
| OnlineRoomStore.members、savedGame、moves | D1～D3 | 原席、最後在線、已存棋步與勝負，research §3 及 Store SELECT 摘錄支持唯讀 | in_progress 只能證明沒有終局，無法證明已保存 paused |

DB-06～20 逐案以原席、原操作、同盤與時點直接呼叫 Store；無 HTTP context 排除定時器與頁面輪詢。Service.play、leave、sync 接受原授權，但參考建構與交易接線不足以證明可隔離，取用 online context 仍可能有定時器。assessRooms 仍單獨驗 DB-03、DB-04 的評估行為，無法代替落子、離席、續期或原收據。領域 play/resign/finish/evaluate/checkIn/snapshot 與 Store addMove/addMember/createGame 僅支援規則或基線，欠缺原會員命令的交易與收據。B1 create/join/ready 及 Store 對應方法改變基線，排除於期限觀測。UI 同步可續期與裁定，延至首讀後；B4 GET 只讀聊天，不能取代原命令。

#### DB-05 原兩席同步建立 Store 時間基線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止 Store 同步確認錯誤的原席。
- **前置條件**：Fixture「Store 雙席棋局」一手盤，無 HTTP。
- **輸入**：兩席各以原雜湊及 t=0 Clock 呼叫 sync，各回傳後首讀；再用小華原雜湊及 t=4 Clock 呼叫 sync。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：回傳原房及各自會員 ID；首讀先為兩席 t=0，後為小明 t=0、小華 t=4。
- **必須不變**：兩原席、原棋局、第 1 手欄 1、in_progress、無勝方。
- **預期 Red**：小華同步後小明時間變 t=4，小華仍為 t=0。
- **需求依據**：FR-010、FR-011、US2-3

#### DB-03 依歷史在線狀態完成延後評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止遲到的評估以當下雙方皆過期覆蓋原已生效的勝負。
- **前置條件**：Fixture「Store 期限時序」一手盤；小華 t=26 用原雜湊同步。評估前唯讀核對第 1 手欄 1、in_progress、無勝方、兩席時間 t=0、t=26。
- **輸入**：把 Clock 直接移到 t=56，執行一次 `assessRooms(Clock)`。
- **觀測通道**：每次評估後先讀 savedGame(roomId)、moves(gameId)、members(roomId)。
- **預期輸出**：result=timeout，winner 等於小華 ID。
- **必須不變**：棋步及最後在線小明 t=0、小華 t=26。
- **預期 Red**：讀到 void 且無勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-04 雙方到期才作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`
- **意圖**：防止第二席到期後仍未作廢。
- **前置條件**：Fixture「Store 期限時序」一手盤；小華 t=10 用原雜湊同步。評估前唯讀核對第 1 手欄 1、in_progress、無勝方、兩席時間 t=0、t=10。
- **輸入**：設 Clock 為 t=30 執行一次評估，取得首讀後設為 t=40 再評估。
- **觀測通道**：每次評估後先讀 savedGame(roomId)、moves(gameId)、members(roomId)。t=30 的 in_progress 僅用於驗證尚未終局。
- **預期輸出**：t=30 result=in_progress，winner 為空；t=40 result=void，winner 為空。
- **必須不變**：棋步及兩席最後在線 t=0、t=10。
- **預期 Red**：t=40 首讀仍為 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-06 小華新落子交易（對應 BE-27）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止門檻當下錯誤確認新手。
- **前置條件**：Fixture「Store 期限時序」一手盤。小華用原雜湊在 t=4 同步；推到 t=5，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=4。
- **輸入**：`play(roomId, 原小華雜湊, UUID 8, 本次落子請求摘要, gameId, 2, 2, t=5 Instant)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：拒絕第 2 手；首讀 in_progress、無勝方。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及時間 t=0、t=4。
- **預期 Red**：暫離門檻時仍存第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-07 小明新落子交易（對應 BE-28）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止逾期本人落子拒絕後漏存到期勝負。
- **前置條件**：Fixture「Store 期限時序」兩手盤。小華用原雜湊在 t=26 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1、第 2 手欄 2，輪小明、in_progress、無勝方及兩原席時間 t=0、t=26。
- **輸入**：`play(roomId, 原小明雜湊, UUID 8, 本次落子請求摘要, gameId, 3, 3, t=30 Instant)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：拒絕第 3 手；首讀 timeout、小華勝。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及時間 t=0、t=26。
- **預期 Red**：拒絕後首讀仍為 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-08 小華新落子交易（對應 BE-29）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止合格對手落子拒絕後漏存到期勝負。
- **前置條件**：Fixture「Store 期限時序」一手盤。小華用原雜湊在 t=26 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=26。
- **輸入**：`play(roomId, 原小華雜湊, UUID 8, 本次落子請求摘要, gameId, 2, 2, t=30 Instant)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：拒絕第 2 手；首讀 timeout、小華勝。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及時間 t=0、t=26。
- **預期 Red**：拒絕後首讀仍為 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-09 小明離席交易（對應 BE-30）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止到期離席拒絕仍刪除原席。
- **前置條件**：Fixture「Store 期限時序」一手盤。小華用原雜湊在 t=26 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=26。
- **輸入**：`leave(roomId, 原小明雜湊, UUID 6, 原離開請求摘要, t=30 Clock)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：逾期離席遭拒；首讀 timeout、小華勝。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及時間 t=0、t=26。
- **預期 Red**：小明席被釋出或首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-10 小華離席交易（對應 BE-31）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止合格對手離席覆蓋已生效的逾時勝。
- **前置條件**：Fixture「Store 期限時序」一手盤。小華用原雜湊在 t=26 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=26。
- **輸入**：`leave(roomId, 原小華雜湊, UUID 6, 原離開請求摘要, t=30 Clock)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：離席成功，僅小明原席；首讀 timeout、小華勝。
- **必須不變**：原棋局 ID、先手及原棋步清單；小明原席與時間 t=0。
- **預期 Red**：裁定被覆成 resignation、小明勝。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-11 小明同步交易（對應 BE-32）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止逾期同步只在快照顯示裁定。
- **前置條件**：Fixture「Store 期限時序」一手盤。小華用原雜湊在 t=26 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=26。
- **輸入**：`sync(roomId, 原小明雜湊, t=30 Clock)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：原房公開快照 finished；首讀 timeout、小華勝。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及時間 t=0、t=26。
- **預期 Red**：快照 finished 而首讀仍為 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-12 小明原落子重播交易（對應 BE-33）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止原收據重播略過已生效裁定。
- **前置條件**：Fixture「Store 雙席棋局」空盤；兩原席以原雜湊和 t=0 Clock 各同步並核對身分與時間。小明在 t=0 以原雜湊、UUID 7、原請求摘要、原 gameId、手數 1、欄 1 呼叫 Store.play；確認成功並保存原收據。小華用原雜湊在 t=26 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=26。
- **輸入**：`play(roomId, 原小明雜湊, UUID 7, 第 1 手原請求摘要, gameId, 1, 1, t=30 Instant)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：原收據及 finished 公開快照；首讀 timeout、小華勝。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及時間 t=0、t=26。
- **預期 Red**：回原收據而首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-13 小明新落子交易（對應 BE-34）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止逾期本人於等待時以新落子改變棋局。
- **前置條件**：Fixture「Store 期限時序」兩手盤。小華用原雜湊在 t=10 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1、第 2 手欄 2，輪小明、in_progress、無勝方及兩原席時間 t=0、t=10。
- **輸入**：`play(roomId, 原小明雜湊, UUID 8, 本次落子請求摘要, gameId, 3, 3, t=30 Instant)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：拒絕第 3 手；首讀 in_progress、無勝方。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及時間 t=0、t=10。
- **預期 Red**：多存第 3 手或誤判小華勝。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-14 小華新落子交易（對應 BE-35）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止把暫離對手的落子視為返回。
- **前置條件**：Fixture「Store 期限時序」一手盤。小華用原雜湊在 t=10 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=10。
- **輸入**：`play(roomId, 原小華雜湊, UUID 8, 本次落子請求摘要, gameId, 2, 2, t=30 Instant)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：拒絕第 2 手；首讀 in_progress、無勝方。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及時間 t=0、t=10。
- **預期 Red**：新增第 2 手、更新小華時間或擅自判勝。
- **需求依據**：FR-005、FR-009、FR-010、US2-2、US2-4

#### DB-15 小明離席交易（對應 BE-36）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止等待情境下拒絕逾期離席卻釋席。
- **前置條件**：Fixture「Store 期限時序」一手盤。小華用原雜湊在 t=10 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=10。
- **輸入**：`leave(roomId, 原小明雜湊, UUID 6, 原離開請求摘要, t=30 Clock)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：逾期離席遭拒，兩原席保留；首讀 in_progress、無勝方。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及時間 t=0、t=10。
- **預期 Red**：拒絕卻釋出小明席。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-16 小華離席交易（對應 BE-37）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止把合格暫離對手的離席視為返回。
- **前置條件**：Fixture「Store 期限時序」一手盤。小華用原雜湊在 t=10 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=10。
- **輸入**：`leave(roomId, 原小華雜湊, UUID 6, 原離開請求摘要, t=30 Clock)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：離席成功，僅小明原席；首讀 resignation、小明勝。
- **必須不變**：原棋局 ID、先手及原棋步清單；小明原席與時間 t=0。
- **預期 Red**：把離席當返回，寫成 timeout、小華勝。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### DB-17 小明同步交易（對應 BE-38）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止逾期同步錯誤恢復等待中的棋局。
- **前置條件**：Fixture「Store 期限時序」一手盤。小華用原雜湊在 t=10 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=10。
- **輸入**：`sync(roomId, 原小明雜湊, t=30 Clock)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：原房公開快照 paused；首讀 in_progress、無勝方。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及時間 t=0、t=10。
- **預期 Red**：快照 playing 或小明最後在線更新。
- **需求依據**：FR-010、US2-4

#### DB-18 小華同步交易（對應 BE-39）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止合格原席同步返回後未完成裁定。
- **前置條件**：Fixture「Store 期限時序」一手盤。小華用原雜湊在 t=10 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=10。於 t=30 先單獨 assessRooms，首讀確認 in_progress、無勝方、原棋步及原兩席時間，然後才執行小華的同步。
- **輸入**：`sync(roomId, 原小華雜湊, t=30 Clock)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：原房、小華原會員及 finished 公開快照；首讀 timeout、小華勝，小華時間 t=30。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及小明時間 t=0。
- **預期 Red**：小華同步後首讀仍在等待或未更新小華時間。
- **需求依據**：FR-010、US2-4

#### DB-19 小明原落子重播交易（對應 BE-40）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止等待中的原重播改變棋局或期限。
- **前置條件**：Fixture「Store 雙席棋局」空盤；兩原席以原雜湊和 t=0 Clock 各同步並核對身分與時間。小明在 t=0 以原雜湊、UUID 7、原請求摘要、原 gameId、手數 1、欄 1 呼叫 Store.play；確認成功並保存原收據。小華用原雜湊在 t=10 同步；推到 t=30，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=10。
- **輸入**：`play(roomId, 原小明雜湊, UUID 7, 第 1 手原請求摘要, gameId, 1, 1, t=30 Instant)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：原收據及 paused 公開快照；首讀 in_progress、無勝方。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及時間 t=0、t=10。
- **預期 Red**：回原收據卻多存一手、重設小明時間或先判勝。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-20 小明同步交易（對應 BE-42）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止晚到同步按處理時點改寫勝負。
- **前置條件**：Fixture「Store 期限時序」一手盤。小華用原雜湊在 t=26 同步；推到 t=56，目標交易前唯讀確認第 1 手欄 1，輪小華、in_progress、無勝方及兩原席時間 t=0、t=26。
- **輸入**：`sync(roomId, 原小明雜湊, t=56 Clock)`。
- **觀測通道**：命令回傳或拒絕後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首讀前沒有其他同步、重播或評估。有公開快照或收據時比對回傳。
- **預期輸出**：原房公開快照 finished；首讀 timeout、小華勝。
- **必須不變**：原棋局 ID、先手及原棋步清單；兩原席及時間 t=0、t=26。
- **預期 Red**：首讀仍為 in_progress 或依當下兩席到期改成 void。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-21 第一席到期時保留暫離對手的續局資格

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止首席到期時將仍有期限的暫離對手直接判勝。
- **前置條件**：Fixture「Store 期限時序」一手盤；小華在 t=10 以原雜湊同步。評估前唯讀確認第 1 手欄 1、in_progress、無勝方與兩席時間 t=0、t=10。
- **輸入**：把 Clock 設為 t=30，僅呼叫一次 `assessRooms(Clock)`。
- **觀測通道**：評估後先讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；其間無其他命令。
- **預期輸出**：首讀為 in_progress，勝方為空。
- **必須不變**：原棋局、原第 1 手、兩原席與時間 t=0、t=10。
- **預期 Red**：首讀為 timeout、小華勝。
- **需求依據**：FR-010、US2-4

#### BE-24 同步可在期限前原位返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚差一微秒才到期就拒絕原身分返回。
- **前置條件**：Fixture「一手棋局」。t=0 兩原席各以原 Bearer 同步，核對原房、原座位及兩席時間 t=0。小華於 t=26 同步，停止服務並以同一資料庫重啟。
- **輸入**：t=29.999999，小明用原 Bearer 同步。
- **觀測通道**：回應後首讀 savedGame(roomId)、moves(gameId)、members(roomId)。
- **預期輸出**：200，room.status=playing，youMemberId=小明 ID，原 gameId、moveCount=1、currentMemberId=小華，canAct=true；小明 lastSeenAt=t=29.999999。
- **必須不變**：恰好第 1 手欄 1、原兩席、小華 t=26，保存結果 in_progress、無勝方。
- **預期 Red**：小明取得受限快照，或放行原席但首讀的小明時間未更新為 t=29.999999。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-25 房碼無法接管原座位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證憑房碼取得原會員席位。
- **前置條件**：Fixture「期限時序」，t=6；小美只知道房碼與測試觀測用房間 ID。
- **輸入**：小美使用自己的 Bearer、UUID 3、暱稱小美以房碼加入，再嘗試同步。
- **觀測通道**：加入拒絕後先讀 members(roomId)，再嘗試同步並再次唯讀席次。
- **預期輸出**：加入遭 409 拒絕，同步 403 ROOM_FORBIDDEN；小美不在成員清單。
- **必須不變**：兩個原成員與座位。
- **預期 Red**：同步回 200 且回傳原席。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-26 落子於暫離門檻前

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止五秒門檻前錯誤拒絕落子。
- **前置條件**：Fixture「期限時序」；小華 t=4 同步；目標前唯讀核對第 1 手欄 1、無勝方及時間 t=0、t=4。
- **輸入**：t=4.999999，小華 UUID 8，原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：200，盤面與存檔增加第 2 手欄 2。
- **必須不變**：兩席最後在線 t=0、t=4，結果 in_progress。
- **預期 Red**：門檻前回 GAME_PAUSED。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-27 落子於暫離門檻即時

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止門檻當下錯誤確認新手在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華 t=4 同步，目標前唯讀核對第 1 手欄 1、無勝方與兩席時間 t=0、t=4。
- **輸入**：t=5，小華 UUID 8，原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。 首讀後由小華同步看等待畫面。
- **預期輸出**：409 GAME_PAUSED，首讀仍只有第 1 手，in_progress、無勝方。其後小華同步顯示 paused 與原棋盤。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；兩原席與時間 t=0、t=4。
- **預期 Red**：門檻仍回 200，首讀多出第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-28 小明於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期本人落子拒絕後漏存到期勝負在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「HTTP 兩手期限盤」；小華於 t=26 同步；目標前唯讀核對兩手、無勝方與 t=0、t=26。
- **輸入**：t=30，小明以原 Bearer 送 UUID 8、原 gameId、turnNumber=3、columnNumber=3。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原第 1 手欄 1 及第 2 手欄 2、原 gameId 與先手；兩原席與時間 t=0、t=26。
- **預期 Red**：當前玩家已到期，卻收到 200 或首讀新增第 3 手。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-29 小華於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合格對手落子拒絕後漏存到期勝負在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華於 t=26 以原 Bearer 同步。目標前唯讀核對第 1 手欄 1、in_progress、無勝方、兩原席時間 t=0、t=26。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：409 GAME_FINISHED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；兩原席與時間 t=0、t=26。
- **預期 Red**：棋局應已終結，卻接受第 2 手。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-30 小明於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止到期離席拒絕仍刪除原席在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華於 t=26 以原 Bearer 同步。目標前唯讀核對第 1 手欄 1、in_progress、無勝方、兩原席時間 t=0、t=26。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；兩原席與時間 t=0、t=26。
- **預期 Red**：回 403 RECONNECT_EXPIRED，但小明原席已遭釋出。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-31 小華於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止合格對手離席覆蓋已生效的逾時勝在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華於 t=26 以原 Bearer 同步。目標前唯讀核對第 1 手欄 1、in_progress、無勝方、兩原席時間 t=0、t=26。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：200，原離席成功，小華席次已釋出；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；小明原席及時間 t=0。
- **預期 Red**：回 200 但小華仍占席，或首讀寫成 resignation、小明勝。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-32 小明於在線對手逾期裁定情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期同步只在快照顯示裁定在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華於 t=26 以原 Bearer 同步。目標前唯讀核對第 1 手欄 1、in_progress、無勝方、兩原席時間 t=0、t=26。
- **輸入**：t=30，小明用原 Bearer 同步，不送 body。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：200、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；兩原席與時間 t=0、t=26。
- **預期 Red**：到期小明收到 canAct=true，不是受限終局快照。
- **需求依據**：FR-010、US2-4

#### BE-33 小明於在線對手逾期裁定情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止原收據重播略過已生效裁定在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華於 t=26 以原 Bearer 同步。目標前唯讀核對第 1 手欄 1、in_progress、無勝方、兩原席時間 t=0、t=26。
- **輸入**：t=30，小明用原 Bearer 完整重送 UUID 7、原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：200、原 receipt，room.status=finished、canAct=false、messages=[]；首讀timeout、小華勝。 BE-56、BE-57 另以先有訊息驗證兩態的重播遮蔽。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；兩原席與時間 t=0、t=26。
- **預期 Red**：重播沒有回傳原收據，或仍允許過期小明操作。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-34 小明於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期本人於等待時以新落子改變棋局在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「HTTP 兩手期限盤」；小華於 t=10 同步；目標前唯讀核對兩手、無勝方與 t=0、t=10。
- **輸入**：t=30，小明以原 Bearer 送 UUID 8、原 gameId、turnNumber=3、columnNumber=3。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：原第 1 手欄 1 及第 2 手欄 2、原 gameId 與先手；兩原席與時間 t=0、t=10。
- **預期 Red**：到期小明收到落子確認，首讀增加第 3 手。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-35 小華於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止把暫離對手的落子視為返回在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華於 t=10 以原 Bearer 同步。目標前唯讀核對第 1 手欄 1、in_progress、無勝方、兩原席時間 t=0、t=10。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：409 GAME_PAUSED；保存結果為 in_progress，無勝方。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；兩原席與時間 t=0、t=10。
- **預期 Red**：小華的新落子被確認，或時間被更新為 t=30。
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### BE-36 小明於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止等待情境下拒絕逾期離席卻釋席在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華於 t=10 以原 Bearer 同步。目標前唯讀核對第 1 手欄 1、in_progress、無勝方、兩原席時間 t=0、t=10。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；兩原席與時間 t=0、t=10。
- **預期 Red**：拒絕離席但首讀小明席已被刪除。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-37 小華於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止把合格暫離對手的離席視為返回在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華於 t=10 以原 Bearer 同步。目標前唯讀核對第 1 手欄 1、in_progress、無勝方、兩原席時間 t=0、t=10。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：200、離席成功；保存結果為 resignation，小明 ID。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；小明原席及時間 t=0。
- **預期 Red**：首讀改判逾時勝小華，或小華席仍在。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### BE-38 小明於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期同步錯誤恢復等待中的棋局在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華於 t=10 以原 Bearer 同步。目標前唯讀核對第 1 手欄 1、in_progress、無勝方、兩原席時間 t=0、t=10。
- **輸入**：t=30，小明用原 Bearer 同步，不送 body。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：200、status=paused、canAct=false、game.moveCount=1；保存結果為 in_progress，無勝方。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；兩原席與時間 t=0、t=10。
- **預期 Red**：過期小明的同步快照為 playing 或 canAct=true。
- **需求依據**：FR-010、US2-4

#### BE-39 小華於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止合格原席同步返回後未完成裁定在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華於 t=10 以原 Bearer 同步。目標前唯讀核對第 1 手欄 1、in_progress、無勝方、兩原席時間 t=0、t=10。
- **輸入**：t=30，小華用原 Bearer 同步，不送 body。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：200、status=finished、game.winnerMemberId=小華 ID，lastSeenAt=t=30；保存結果為 timeout，小華 ID。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；兩原席及小明時間 t=0。
- **預期 Red**：同步回應未宣布小華獲勝，或首讀小華時間仍為 t=10。
- **需求依據**：FR-010、US2-4

#### BE-40 小明於另一席暫離情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止等待中的原重播改變棋局或期限在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華於 t=10 以原 Bearer 同步。目標前唯讀核對第 1 手欄 1、in_progress、無勝方、兩原席時間 t=0、t=10。
- **輸入**：t=30，小明用原 Bearer 完整重送 UUID 7、原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：200、原 receipt，room.status=paused、canAct=false、messages=[]；首讀in_progress、無勝方。 BE-56、BE-57 另以先有訊息驗證兩態的重播遮蔽。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；兩原席與時間 t=0、t=10。
- **預期 Red**：原收據被拒絕、重播多存一手或快照仍可操作。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-41 正常對局的原席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中離席沒有保存認輸結果。
- **前置條件**：Fixture「期限時序」，t=1 從小明原憑證送操作。
- **輸入**：小明 UUID 6 離開；後續原樣重送。
- **觀測通道**：第一次回應後、重送之前先讀 savedGame(roomId)、moves(gameId)、members(roomId)；比較兩次 HTTP 回應並在重送後再唯讀一次。
- **預期輸出**：首次讀 result=resignation、勝方小華，小明已離席；兩次 200 且 receipt 相等，重播 room=null。重送後仍恰好僅小華原席，棋局仍為 resignation、小華勝。
- **必須不變**：保留原棋步、小華席位及其最後在線。
- **預期 Red**：離開 200 但第一次查詢仍 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-42 遲到回應仍依原期限勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止晚到同步按處理時點改寫勝負在 HTTP 邊界的可見效果出錯。
- **前置條件**：Fixture「期限時序」；小華 t=26 同步，先唯讀核對一手、in_progress、無勝方與兩席時間 t=0、t=26，然後停機。t=56 用同一資料庫重啟。
- **輸入**：t=56，小明用原 Bearer 同步，不送 body。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
- **預期輸出**：200，status=finished，canAct=false，game.result=timeout，winnerMemberId=小華；首讀保存相同裁定。
- **必須不變**：原第 1 手欄 1、原 gameId 與先手；兩原席與時間 t=0、t=26。
- **預期 Red**：延後同步回 void 或改寫小明在線時間。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-43 已裁定連四後離開不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開覆寫已有的終局。
- **前置條件**：Fixture「七手終局」，t=1。
- **輸入**：小明 UUID 6 離開。
- **觀測通道**：目標回應後先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，首讀前不送其他請求。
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
  1. 確認兩原頁在 t=0 完成同步後，只隔離小明頁的連線；小華於 t=4 同步，t=5 取得更新，嘗試下欄 2。
  2. 先觀察步驟 1 的等待結果；小華於 t=24 同步，t=25 才恢復小明連線並重整原頁。
  3. 確認小明 t=25 返回原盤後立即再次隔離小明頁，期間不再確認小明在線；小華 t=51 同步並於 t=55 確認結果。
- **觀測通道**：兩頁畫面、欄按鈕和棋盤；小華的時點同步回應。
- **預期輸出**：
  1. 小華頁顯示「等待重連」，欄 2 不可使用，已確認棋盤仍為一手。
  2. 小明在同一原頁以原身分恢復原座位；兩頁仍只有欄 1 底部原有的棋，手數 1，輪到小華。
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
| --- | --- | --- | --- |
| 原頁聊天室、文字內容、重整 | F4 | 原字串、發訊者、順序、可見權限 | 拒絕時是否曾寫入再修復 |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages | B4、D4 | 發訊、權限、排序、持久讀回 | 研究沒有可確認的公開 Store 聊天方法；不能單靠 HTTP 排除排程先裁定 |
| POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members | B3、D2、D3 | 受限快照與首次唯讀棋局、最後在線 | sync 是可能另寫狀態的命令；Store 讀取不觀察聊天收據 |

#### BE-44 訊息的字數與原文保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止按 UTF-16 長度錯誤拒絕合規 Unicode 碼位。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：各用獨立房，分別以同一原席發送 1、99、100 個「😀」，UUID 9。
- **觀測通道**：發訊回應、原席 GET 及 `savedGame(roomId)`。
- **預期輸出**：均 200，messages 恰好一筆，原文與暱稱相等，sequenceNumber=1。
- **必須不變**：原棋步與行棋者保留。
- **預期 Red**：100 個 emoji 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、FR-015、US3-1

#### BE-45 拒絕MESSAGE_BLANK

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小明以 UUID 10 發送兩個 ASCII 空格。
- **觀測通道**：拒絕後先唯讀 savedGame(roomId) 與 moves(gameId)，再由原席 GET 清單；首讀前不重新發送或同步。
- **預期輸出**：400，code 等於 MESSAGE_BLANK。
- **必須不變**：序號 1 小明「你好」為清單唯一一筆，原第 1 手欄 1 及原棋局結果保留。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-46 拒絕MESSAGE_TOO_LONG

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小明以 UUID 10 發送101 個「好」。
- **觀測通道**：拒絕後先唯讀 savedGame(roomId) 與 moves(gameId)，再由原席 GET 清單；首讀前不重新發送或同步。
- **預期輸出**：400，code 等於 MESSAGE_TOO_LONG。
- **必須不變**：序號 1 小明「你好」為清單唯一一筆，原第 1 手欄 1 及原棋局結果保留。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-47 房外訪客無法讀取

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證取得房內訊息能力。
- **前置條件**：Fixture「已有訊息」；小美未入房。
- **輸入**：小美憑自己的 Bearer 讀取清單。
- **觀測通道**：拒絕後先唯讀 savedGame(roomId) 與 moves(gameId)，再由原席 GET 清單；首讀前不重新發送或同步。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：序號 1 小明「你好」為清單唯一一筆，原第 1 手欄 1 及原棋局結果保留。
- **預期 Red**：回 200 或揭露「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-48 房外訪客無法發送

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證取得房內訊息能力。
- **前置條件**：Fixture「已有訊息」；小美未入房。
- **輸入**：小美憑自己的 Bearer 送 UUID 10、messageText=「房外」。
- **觀測通道**：拒絕後先唯讀 savedGame(roomId) 與 moves(gameId)，再由原席 GET 清單；首讀前不重新發送或同步。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：序號 1 小明「你好」為清單唯一一筆，原第 1 手欄 1 及原棋局結果保留。
- **預期 Red**：回 200 或揭露「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-49 並行重送訊息只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊重送多存一筆。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小華併行送 UUID 10、messageText=「收到」兩次。
- **觀測通道**：兩次回應、原身分 GET。
- **預期輸出**：兩次 200、收據逐欄相等並指向同一個小華的序號 2；原席 GET 恰好依序讀到序號 1 小明「你好」、序號 2 小華「收到」。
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
- **輸入**：停止 HTTP 再用同一資料庫重啟，在 t=1 讓兩席同步，並用原身分讀取。
- **觀測通道**：兩份快照與原席 GET 回應。
- **預期輸出**：各為 200，原房與原席 ID 相同，棋步及手數仍為第 1 手欄 1；按序讀到小明「你好」及小華「收到」。
- **必須不變**：已確認房、席位、棋步、結果及訊息順序。
- **預期 Red**：重啟後只剩一筆訊息。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-52 到期聊天：小明、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止已到期小明的新訊息被寫入。
- **前置條件**：Fixture「已有訊息」。t=0 兩原席各同步並確認原席和時間；小華於 t=26 同步。目標請求前停用輪詢，唯讀核對原棋步、無勝方及兩席時間 t=0、t=26。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，再由仍有讀取權的小華以原 Bearer GET /api/online/rooms/{roomId}/messages；其間不發送、不重播、不續期。
- **預期輸出**：403 RECONNECT_EXPIRED，回應不洩漏舊訊息；小華的清單恰好只有序號 1、小明「你好」。 HTTP 回應後首讀保存結果為 timeout、小華勝。
- **必須不變**：原棋局 ID、先手、第 1 手欄 1、兩個原席及其時間 t=0、t=26；保留序號 1、小明「你好」。
- **預期 Red**：雖拒絕請求，小華 GET 卻多讀到序號 2 的「新訊息」。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-53 到期聊天：小華、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止小明到期時錯誤拒絕仍在線的小華發訊。
- **前置條件**：Fixture「已有訊息」。t=0 兩原席各同步並確認原席和時間；小華於 t=26 同步。目標請求前停用輪詢，唯讀核對原棋步、無勝方及兩席時間 t=0、t=26。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，再由仍有讀取權的小華以原 Bearer GET /api/online/rooms/{roomId}/messages；其間不發送、不重播、不續期。
- **預期輸出**：200，收據對應序號 2；清單依序恰好為序號 1 小明「你好」、序號 2 小華「新訊息」。 HTTP 回應後首讀保存結果為 timeout、小華勝。
- **必須不變**：原棋局 ID、先手、第 1 手欄 1、兩個原席及其時間 t=0、t=26；保留序號 1、小明「你好」。
- **預期 Red**：小華的請求被拒絕，GET 只讀到原筆。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-54 到期聊天：小明、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止已到期小明的新訊息被寫入。
- **前置條件**：Fixture「已有訊息」。t=0 兩原席各同步並確認原席和時間；小華於 t=10 同步。目標請求前停用輪詢，唯讀核對原棋步、無勝方及兩席時間 t=0、t=10。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，再由仍有讀取權的小華以原 Bearer GET /api/online/rooms/{roomId}/messages；其間不發送、不重播、不續期。
- **預期輸出**：403 RECONNECT_EXPIRED，回應不洩漏舊訊息；小華的清單恰好只有序號 1、小明「你好」。 HTTP 回應後首讀保存結果為 in_progress、無勝方。
- **必須不變**：原棋局 ID、先手、第 1 手欄 1、兩個原席及其時間 t=0、t=10；保留序號 1、小明「你好」。
- **預期 Red**：雖拒絕請求，小華 GET 卻多讀到序號 2 的「新訊息」。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-55 到期聊天：小華、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止仍合格的小華發訊被錯誤當成返回。
- **前置條件**：Fixture「已有訊息」。t=0 兩原席各同步並確認原席和時間；小華於 t=10 同步。目標請求前停用輪詢，唯讀核對原棋步、無勝方及兩席時間 t=0、t=10。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，再由仍有讀取權的小華以原 Bearer GET /api/online/rooms/{roomId}/messages；其間不發送、不重播、不續期。
- **預期輸出**：200，收據對應序號 2；清單依序恰好為序號 1 小明「你好」、序號 2 小華「新訊息」。 HTTP 回應後首讀保存結果為 in_progress、無勝方。
- **必須不變**：原棋局 ID、先手、第 1 手欄 1、兩個原席及其時間 t=0、t=10；保留序號 1、小明「你好」。
- **預期 Red**：200 但小華最後在線被改成 t=30，或讀不到新增且唯一的第 2 筆。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-56 到期聊天：小明、對手在線、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止已到期小明重播時洩漏聊天室或再次寫入該訊息。
- **前置條件**：Fixture「已有訊息」。t=0 兩原席各同步並確認原席和時間；小華於 t=26 同步。目標請求前停用輪詢，唯讀核對原棋步、無勝方及兩席時間 t=0、t=26。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，再由仍有讀取權的小華以原 Bearer GET /api/online/rooms/{roomId}/messages；其間不發送、不重播、不續期。
- **預期輸出**：200、原 receipt、room.status=finished、room.canAct=false、room.messages=[]；小華的清單仍恰好一筆。 HTTP 回應後首讀保存結果為 timeout、小華勝。
- **必須不變**：原棋局 ID、先手、第 1 手欄 1、兩個原席及其時間 t=0、t=26；保留序號 1、小明「你好」。
- **預期 Red**：finished 快照帶有原訊息，或小華讀到兩筆「你好」。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-57 到期聊天：小明、對手暫離、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止已到期小明重播時洩漏聊天室或再次寫入該訊息。
- **前置條件**：Fixture「已有訊息」。t=0 兩原席各同步並確認原席和時間；小華於 t=10 同步。目標請求前停用輪詢，唯讀核對原棋步、無勝方及兩席時間 t=0、t=10。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，再由仍有讀取權的小華以原 Bearer GET /api/online/rooms/{roomId}/messages；其間不發送、不重播、不續期。
- **預期輸出**：200、原 receipt、room.status=paused、room.canAct=false、room.messages=[]；小華的清單仍恰好一筆。 HTTP 回應後首讀保存結果為 in_progress、無勝方。
- **必須不變**：原棋局 ID、先手、第 1 手欄 1、兩個原席及其時間 t=0、t=10；保留序號 1、小明「你好」。
- **預期 Red**：paused 快照帶有原訊息，或小華讀到兩筆「你好」。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-58 到期聊天：小明、對手在線、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期原席透過唯讀聊天取得房內訊息。
- **前置條件**：Fixture「已有訊息」。t=0 兩原席各同步並確認原席和時間；小華於 t=26 同步。目標請求前停用輪詢，唯讀核對原棋步、無勝方及兩席時間 t=0、t=26。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，再由仍有讀取權的小華以原 Bearer GET /api/online/rooms/{roomId}/messages；其間不發送、不重播、不續期。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息；小華清單仍恰好只有序號 1、小明「你好」。
- **必須不變**：原棋局 ID、先手、第 1 手欄 1、兩個原席及其時間 t=0、t=26；保留序號 1、小明「你好」。
- **預期 Red**：小明收到舊訊息，或 GET 之後小明時間被更新為 t=30。
- **需求依據**：FR-010、FR-012、FR-013、US3-2

#### BE-59 到期聊天：小明、對手暫離、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期原席透過唯讀聊天取得房內訊息。
- **前置條件**：Fixture「已有訊息」。t=0 兩原席各同步並確認原席和時間；小華於 t=10 同步。目標請求前停用輪詢，唯讀核對原棋步、無勝方及兩席時間 t=0、t=10。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，再由仍有讀取權的小華以原 Bearer GET /api/online/rooms/{roomId}/messages；其間不發送、不重播、不續期。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息；小華清單仍恰好只有序號 1、小明「你好」。
- **必須不變**：原棋局 ID、先手、第 1 手欄 1、兩個原席及其時間 t=0、t=10；保留序號 1、小明「你好」。
- **預期 Red**：小明收到舊訊息，或 GET 之後小明時間被更新為 t=30。
- **需求依據**：FR-010、FR-012、FR-013、US3-2

#### BE-60 到期同步只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已到期小明透過同步快照取得房內訊息。
- **前置條件**：Fixture「已有訊息」；各列用獨立房。兩原席 t=0 同步並確認原身分，等候列由小華 t=10 同步，終局列由小華 t=26 同步。
- **輸入**：t=30 小明用原憑證同步。
- **觀測通道**：先唯讀 savedGame(roomId)、moves(gameId)、members(roomId)，再由仍有讀取權的小華以原 Bearer GET /api/online/rooms/{roomId}/messages；其間不發送、不重播、不續期。
- **預期輸出**：兩列均為 200、room.canAct=false、room.messages=[]；等候列 room.status=paused，終局列 room.status=finished。小華在兩列都恰好讀到原筆。
- **必須不變**：兩原席、小明 t=0、小華在各列仍為 t=10 或 t=26、原棋與序號 1 小明「你好」。
- **預期 Red**：任一快照含原訊息，例如等候列已遮蔽但終局列仍回傳「你好」。
- **需求依據**：FR-010、FR-013、US3-2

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
- **觀測通道**：小華頁的訊息字面文字及該訊息內的元素。
- **預期輸出**：逐字顯示 `<b>將軍</b>`，該訊息內沒有生成 b 元素。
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
| FR-005 | US1、US2 | BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-23、DB-06、DB-07、DB-08、DB-13、DB-14、BE-26、BE-27、BE-28、BE-29、BE-34 |
| FR-006 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、FE-01 |
| FR-007 | US1 | BE-07、BE-08 |
| FR-008 | US2 | DB-10、DB-16、BE-31、BE-37、BE-41、BE-43、FE-08 |
| FR-009 | US2 | DB-06、DB-14、BE-26、BE-27、BE-35、FE-07 |
| FR-010 | US2、US3 | DB-05、DB-03、DB-04、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、BE-24、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-42、BE-43、FE-07、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60 |
| FR-011 | US2、US3 | DB-05、BE-24、BE-25、BE-42、FE-07、BE-51 |
| FR-012 | US3 | BE-44、BE-49、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、FE-09 |
| FR-013 | US3 | BE-44、BE-45、BE-46、BE-47、BE-48、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、FE-09 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-20、BE-24、BE-42、FE-07、BE-44、BE-49、BE-50、BE-51、FE-09 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-06、BE-10、BE-11、DB-09、DB-12、DB-15、DB-19、BE-25、BE-30、BE-33、BE-36、BE-40、BE-41、BE-43、BE-49、BE-50、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-10 |
| SC-004 | US2、US3 | BE-24、BE-51 |
| SC-005 | US3 | BE-47、BE-48、FE-09 |

期限相關 HTTP／UI 映射涵蓋可見的授權、傳輸及使用者結果；DB-06～20 映射各同操作的隔離首讀與命令效果。DB-03、DB-04、DB-21 只映射定時評估。聊天 POST 的期限寫入者及 GET 是否直接寫裁定未列入歸因涵蓋。

只有後端案例涵蓋的權限、併行、重播及儲存斷言需要精確請求與首次唯讀結果，瀏覽器控制不提供資料來源歸因。FR-017、FR-018 與 NFR-001 只由前端量測或驗證，API 不含原模式的介面、樣式或畫面出現時間。

## 風險與未涵蓋

- BE-24～43 驗證真 HTTP 的授權、路由、回應與首讀。online 定時器可能在目標請求前或回應至首讀之間提交相同裁定。DB-06～20 可隔離對應 Store 交易，DB-03、DB-04、DB-21 獨立驗評估。拒絕若無公開房間快照，savedGame 的 in_progress 仍無法證明 paused 已保存。Store 的公開命令宣告待實作驗證，拒絕形式與 HTTP 序列化分由各層觀測。
- BE-52～57 可驗 POST 的拒絕、新增順序、不續期、原收據與快照遮蔽。參考 Service、Store 缺少等價發訊或重播入口，亦無可證實的 HTTP 排程隔離或寫入順序觀測；首讀結果無法證明個別 POST 在回應前提交期限裁定。BE-58、BE-59 驗 GET 權限、棋步、期限與原訊息，定時器可合法改變棋局結果，GET 本身無裁定寫入仍缺隔離證據。BE-60 以兩態快照驗遮蔽；FE-07 觀察畫面暫離、返回與逾時，皆不以畫面判定寫入者。
- 交易失敗中斷、回應遺失後的恢復只透過相同操作重送、併行與資料恢復觀察。缺少可確定位置的公開故障注入；特定半途失敗的回滾尚未證明。
- 同機、人機保留模式按可查證的落子與輪替驗證，研究未提供電腦策略規格。
- 畫面識別器、聊天送出按鈕文字、連線競態下錯誤優先序未列合約。使用可見行為與適用代碼集合。
