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
| 3 | US3 在同一房間交換訊息 | US1、US2 | 對同一棋局驗證聊天不動盤及到期後的讀寫限制。 |

## 測試資料與環境

### 環境

- **資料庫**：每案從隔離的 MySQL 8.4 `connect_four_test` 空資料開始並套用遷移；同案重啟 HTTP 沿用資料庫。獨立 Store 使用同一隔離 MySQL 的連線，該組案例不啟動 HTTP 應用。
- **識別**：小明、小華、小美持各自高熵 Bearer。Store 使用原 Bearer 雜湊及請求摘要。UUID n 指有效固定值 `40000000-0000-4000-8000-0000000000nn`，nn 為十進位兩位的 n；多手棋使用每手不同 UUID（100 起，用末十二位表示）；房、棋局、會員 ID 取自成功回應或 Store 建立時的識別值。
- **時間**：邊界案例 t=0 固定 2026-12-13T00:00:00Z，t 為相對秒，微秒依 D3。開局後兩席在 t=0 各同步一次以建立共同基線。無關時間的後端案例維持 t=0。research.md §3–4 證實參考環境可控制 Clock、跨 HTTP 重啟與注入資料連線。參考 online profile 宣告每 1000 毫秒執行一次評估。HTTP 中即使凍結業務時鐘，排程仍可能在請求或首次讀取前寫入；純 Store 案獨占資料庫，沒有 HTTP、頁面或評估排程。
- **先手**：受控先手預設小明，準備案例另以小華驗證另一合法輸出。紅黃席與原會員 ID 取自建房、入房回應。
- **雙頁**：測試用 Chromium 的兩個獨立瀏覽器情境，以原頁重整保留原席。瀏覽器連正式測試 HTTP 與獨立資料庫，測試前後端埠採 research.md §2 的 5194、8194。候選服務、畫面及研究列出的 Playwright 指令須在對應介面與測試入口實作後可用。
- **同步量測**：兩頁連線並在前景，在同一主機、不加網路延遲、使用實際時鐘與前景每秒同步。以共用單調時基從小明落子成功確認到小華畫面出現新棋及回合記錄一次時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| Store 小明房 | PLAN01、小明原席 | 依 DB-01 對公開 Store 以 PLAN01 及小明身分建房。 | US1 DB-01 之後 |
| 小明房 | 小明獨占等候房 | 小明 UUID 1、nickname=小明，POST /api/online/rooms；保存回傳 ID 與房碼。 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華未準備 | 在「小明房」用 UUID 2、nickname=小華、原 code，POST /api/online/rooms/join。 | US1 BE-03 之後 |
| 空盤對局 | 雙席、空棋盤、小明先手 | 在「雙席等候」分別以 UUID 4、5 POST /api/online/rooms/{roomId}/ready。 | US1 BE-07 之後 |
| 一手棋局 | 欄 1 底格小明棋，輪到小華 | 在「空盤對局」用 UUID 7、原 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves；畫面案可用「線上雙人」建房、加入、雙方準備，小明按欄 1。 | HTTP 自 US1 BE-10；雙頁自 US1 FE-01，均於該案之後 |
| 七手終局 | 小明直連四獲勝 | 在「空盤對局」以新操作 UUID 依序交替下 1,2,1,2,1,2,1，從首手起手數遞增。 | US1 BE-18 之後 |
| 期限時序 | 已確認一手，兩席 t=0 | 「一手棋局」兩席各用原 Bearer POST /api/online/rooms/{roomId}/sync，保留 UUID 7 的原 HTTP 狀態和收據。 | US2 BE-25 之後 |
| Store 期限時序 | 兩席、一手、原落子收據 | 「Store 小明房」依 DB-02 加小華黃席及建局；小明於 t=0 以原憑證雜湊、UUID 7、固定請求摘要、原 gameId、第 1 手欄 1 使用 Store.play，保留其資料回傳值。兩席在 t=0 用 Store.sync 確認原身分與讀值。各案始於隔離資料庫。 | US2 DB-05 之後 |
| 已有訊息 | 一手棋局及小明「你好」一筆 | 在「一手棋局」以小明 UUID 9、messageText=你好 POST /api/online/rooms/{roomId}/messages，保留原 receipt。 | US3 BE-47 之後 |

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
- **觀測通道**：HTTP 回應和原房 `members(roomId)`。
- **預期輸出**：409，code 等於 OPERATION_CONFLICT。
- **必須不變**：原房小明席位及暱稱。
- **預期 Red**：回 201 且回傳另一筆建房收據，或原房的 members 顯示暱稱變為小美。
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

#### BE-06 首位準備仍等待同伴

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止一席準備即開局。
- **前置條件**：Fixture「雙席等候」。
- **輸入**：小明以原 Bearer 送 UUID 4。
- **觀測通道**：HTTP 回應後先查 members 與 savedGame。
- **預期輸出**：200，room.status=waiting、game=null，小明 ready=true、小華 ready=false；savedGame 無棋局。
- **必須不變**：原雙席及房碼。
- **預期 Red**：只一席準備就有已存棋局。
- **需求依據**：FR-003、US1-3

#### BE-07 雙席準備只建立一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止同時與重複準備建立多局。
- **前置條件**：Fixture「雙席等候」。
- **輸入**：小明 UUID 4、小華 UUID 5 併行準備，小華同 UUID 重送，另測先手控制選小華。
- **觀測通道**：三回應和 `savedGame(roomId)`。
- **預期輸出**：三次 200，小華兩份收據相等。已開局快照與已存棋局 ID 一致，盤面 42 格空、手數 0，當前會員與受控先手一致。
- **必須不變**：兩個原席相同，由快照取證。
- **預期 Red**：重送後 game ID 不同。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-08 離開等候房釋位並清準備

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

#### BE-09 清空等候房使原碼失效

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止最後一席離開後舊碼仍可准入。
- **前置條件**：Fixture「小明房」。
- **輸入**：小明用 UUID 6 離開；小美用 UUID 3、暱稱小美及原房碼加入。
- **觀測通道**：離開回應後，任何人再加入前先讀 members(roomId)，再讀小美加入回應。
- **預期輸出**：離開 200，首次成員清單為空；加入 404，code 等於 ROOM_NOT_FOUND。
- **必須不變**：無。離開會移除唯一有效席位。
- **預期 Red**：舊碼加入回 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-10 合法落子依重力換手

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
- **前置條件**：Fixture「七手終局」；最後一次成功回應及 savedGame 均為小明勝、7 手。以歷史合法輪替下的下一席小華送同房同棋局請求。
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
- **輸入**：收下一份同房手數 0 的實際同步回應並延後交付；落首手後交付手數 1 的實際新版回應，待看到新盤才交付舊回應。觀察舊回應交付後的首次畫面，觀測前不再交付同步更新。
- **觀測通道**：小華頁棋盤、手數與欄按鈕。
- **預期輸出**：手數等於 1，欄 1 底格仍顯示小明棋，且小華頁的合法欄仍可按。
- **必須不變**：當前行棋者為小華。
- **預期 Red**：頁面降為 0 手。
- **需求依據**：FR-004、US1-4

#### FE-03 其他房間的回應不能改盤

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤與同步
- **意圖**：防止其他房的快照蓋掉目前房間。
- **前置條件**：Fixture「一手棋局」的雙頁方式；環境「雙頁」另建立隔離對局，於不同房保存一份實際同步回應，其 revision 高於原房。
- **輸入**：原房小華頁已顯示一手、新回合時，交付另一房的同步回應；在下一份原房同步結果前觀察。
- **觀測通道**：小華頁房碼、棋盤、手數、行棋者。
- **預期輸出**：頁面仍顯示原房、欄 1 底格唯一小明棋、1 手且輪到小華。
- **必須不變**：房碼、座位與合法欄位可用性。
- **預期 Red**：畫面改成另一房或其盤面。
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
- **前置條件**：環境「雙頁」的小明新頁。
- **輸入**：選「人機對戰」，在玩家回合下欄 1。
- **觀測通道**：棋盤與電腦席位、欄按鈕。
- **預期輸出**：玩家棋落欄 1 底格，電腦行棋期間停用輸入，接著出現一顆合法電腦棋並交回合。
- **必須不變**：玩家已確認的棋子位置保留。
- **預期 Red**：電腦未下棋或可在電腦回合插入玩家棋。
- **需求依據**：FR-017、US1-8

#### FE-06 線上棋盤主題

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房與棋盤
- **意圖**：防止線上對局使用錯誤的棋子識別與配色。
- **前置條件**：Fixture「一手棋局」；小華在欄 2 下第 2 手。
- **輸入**：在兩頁查看背景、兩色棋子、席位文字及字體。
- **觀測通道**：可見樣式、棋色、字型與文字名稱。
- **預期輸出**：背景 #0B1630、紅棋 #F76472、黃棋 #FFD15C，字型宣告為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif。盤與兩席都有可讀名稱。
- **必須不變**：查看前後棋盤及手數相等。
- **預期 Red**：棋子顏色無法區分。
- **需求依據**：FR-018、US1-8

#### FE-07 第三訪客看到房滿原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止房滿拒絕被顯示成成功。
- **前置條件**：環境「雙頁」；用兩個原頁依 FE-01 的步驟 1 和 2 建房、加入。另開小美頁。
- **輸入**：小美填暱稱、原房碼並按「加入房間」。
- **觀測通道**：小美頁與原房席位。
- **預期輸出**：顯示「房間已滿」，小美沒有進入等候房。
- **必須不變**：小明與小華仍在原座位。
- **預期 Red**：小美頁顯示自己已入房。
- **需求依據**：FR-002、US1-2

#### FE-08 已失效房碼顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止舊房碼被視為可加入。
- **前置條件**：環境「雙頁」；小明以 FE-01 的建房步驟建只有自己的等候房，以原席透過 BE-09 已驗證的離開 API 關房，記下舊碼。
- **輸入**：小美在新頁填暱稱小美、貼原房碼並按「加入房間」。
- **觀測通道**：小美頁的入房表單。
- **預期輸出**：顯示「找不到房間，或房碼已失效」，仍停留在入房表單。
- **必須不變**：舊房已無席位。
- **預期 Red**：小美看見原房等候畫面。
- **需求依據**：FR-002、FR-007、US1-2

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁重整、等待重連提示、離開確認 | F3 | 正確顯示原座位或終局並鎖盤 | 誰寫入裁定 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 真憑證、回應形狀、返回、終局 | 排程可能先寫入相同結果 |
| OnlineRoomStore.assessRooms、members、savedGame | D2、D3 | 以單獨時鐘觸發的延期裁定及已提交資料 | Controller 接線、排程實際啟用 |
| OnlineRoomStore.play、leave、sync | D2、D3 | 具原憑證雜湊與實際 MySQL 的操作結果 | Bearer 解析及 HTTP 映射；命令實作效果待案例證實 |

B2／B3 的到期命令由相關的 DB-05～DB-21 比對各自的 Store 候選。Service 具 authorization 宣告，但缺少可隔離建構與交易接線證據；領域操作只提供規則結果；assessRooms 可代寫裁定但沒有原命令、資格或收據。這些邊界不替代命令持久化證據。


#### DB-03 依歷史在線狀態完成延後評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`、`sync`
- **意圖**：防止遲到的評估以當下雙方皆過期覆蓋原已生效的勝負。
- **前置條件**：Fixture「Store 小明房」依 DB-02 建原雙席及一手棋局，初始 lastSeenAt 均為 t=0。環境「資料庫」的純 Store 執行；小華 t=26 用原雜湊及控制時鐘呼叫 Store.sync，確認回傳原席，藉 members 查得兩席分別 t=0、26，並以 savedGame 確認原一手與 in_progress。
- **輸入**：把 Clock 直接移到 t=56，執行一次 `assessRooms(Clock)`。
- **觀測通道**：評估返回後、任何下一個命令前，以獨立連線首讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：result=timeout，winner 等於小華 ID。
- **必須不變**：棋步及最後在線小明 t=0、小華 t=26。
- **預期 Red**：讀到 void 且無勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-04 雙方到期才作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、assessRooms、savedGame、members
- **意圖**：防止第一席到期時把暫離對手提前判勝。
- **前置條件**：Fixture「Store 小明房」依 DB-02 建原雙席及一手棋局，初始 lastSeenAt 均為 t=0。環境「資料庫」的純 Store 執行；小華 t=10 用原雜湊及控制時鐘呼叫 Store.sync，確認回傳原席，藉 members 查得兩席分別 t=0、10，並以 savedGame 確認原一手與 in_progress。
- **輸入**：依序在 t=30、39.999999、40 各執行一次評估，每次首讀後才推進時鐘。
- **觀測通道**：每次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：t=30、39.999999 保存結果為 in_progress、無勝方；t=40 保存結果為 void、無勝方。
- **必須不變**：棋步及兩席最後在線 t=0、t=10。
- **預期 Red**：若第一席到期即裁定，t=30 首讀有勝負或 void；若漏作廢，t=40 首讀仍為 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-05 純 Store 原席於期限前返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、sync、savedGame、members
- **意圖**：防止未滿期限的原席被當成逾期者。
- **前置條件**：Fixture「Store 小明房」依 DB-02 加原小華黃席及建局；t=0 小明原雜湊、UUID 7、原棋局、第 1 手欄 1、固定摘要呼叫 Store.play，保留回傳。兩席以原雜湊在 t=0 各 sync，再由小華於 t=26 sync；首讀原狀。
- **輸入**：t=29.999999，小明以原雜湊及控制時鐘呼叫 sync。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：原會員、原棋局可操作；小明 lastSeenAt=t=29.999999，小華=t=26。
- **必須不變**：仍為原一手及 in_progress，無勝方。
- **預期 Red**：讀到小明 lastSeenAt=t=0 或原席不可恢復。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-06 小明的 play 在獨立資料庫生效（BE-29）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止回應時應有的小華逾時勝未保存。
- **前置條件**：Fixture「Store 期限時序」；於 t=0 小華已用 UUID 8、同棋局在欄 2 下第 2 手；小華在 t=26 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小明用原憑證雜湊、原 roomId、UUID 11、第 3 手欄 3、原 gameId 及此請求的固定摘要、Instant t=30 呼叫 play。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：新操作拒絕；首讀結果為 timeout、小華勝。
- **必須不變**：棋局 ID、先手、原棋步保留。兩席 lastSeenAt 仍為 t=0／26。
- **預期 Red**：首讀出現 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-07 小華的 play 在獨立資料庫生效（BE-30）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止回應時應有的小華逾時勝未保存。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=26 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小華用原憑證雜湊、原 roomId、UUID 8、第 2 手欄 2、原 gameId 及此請求的固定摘要、Instant t=30 呼叫 play。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：新操作拒絕；首讀結果為 timeout、小華勝。
- **必須不變**：棋局 ID、先手、原棋步保留。兩席 lastSeenAt 仍為 t=0／26。
- **預期 Red**：首讀出現 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-08 小明的 leave 在獨立資料庫生效（BE-31）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止回應時應有的小華逾時勝未保存。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=26 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小明用原憑證雜湊、原 roomId、UUID 6 及此請求固定摘要、Clock t=30 呼叫 leave。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：新操作拒絕且原席仍在；首讀結果為 timeout、小華勝。
- **必須不變**：棋局 ID、先手、原棋步保留。兩席 lastSeenAt 仍為 t=0／26。
- **預期 Red**：首讀出現 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-09 小華的 leave 在獨立資料庫生效（BE-32）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離席與到期評估的順序改變勝方。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=26 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小華用原憑證雜湊、原 roomId、UUID 6 及此請求固定摘要、Clock t=30 呼叫 leave。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：小華席位已釋出；首讀結果為 timeout、小華勝。
- **必須不變**：棋局 ID、先手、原棋步保留。只查到留席小明的 t=0。
- **預期 Red**：首讀出現 resignation、小明勝。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-10 小明的 sync 在獨立資料庫生效（BE-33）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止回應時應有的小華逾時勝未保存。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=26 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小明用原憑證雜湊、原 roomId、控制時鐘 呼叫 sync。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：僅可讀原席終局；首讀結果為 timeout、小華勝。
- **必須不變**：棋局 ID、先手、原棋步保留。兩席 lastSeenAt 仍為 t=0／26。
- **預期 Red**：首讀出現 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-11 小明的 play 在獨立資料庫生效（BE-34）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止到期落子重播回原收據時遺漏有效裁定或重做原棋步。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=26 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小明用原憑證雜湊、原 roomId、UUID 7 及原請求摘要、第 1 手欄 1、原 gameId、Instant t=30 呼叫 play。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：保留 UUID 7 原收據；首讀結果為 timeout、小華勝。
- **必須不變**：棋局 ID、先手、原棋步保留。兩席 lastSeenAt 仍為 t=0／26。
- **預期 Red**：首讀出現 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-12 小明的 play 在獨立資料庫生效（BE-35）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止第一席到期而另一席仍暫離時提前裁定。
- **前置條件**：Fixture「Store 期限時序」；於 t=0 小華已用 UUID 8、同棋局在欄 2 下第 2 手；小華在 t=10 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小明用原憑證雜湊、原 roomId、UUID 11、第 3 手欄 3、原 gameId 及此請求的固定摘要、Instant t=30 呼叫 play。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：新操作拒絕；首讀結果為 in_progress、無勝方。
- **必須不變**：棋局 ID、先手、原棋步保留。兩席 lastSeenAt 仍為 t=0／10。
- **預期 Red**：首讀出現 timeout。
- **需求依據**：FR-010、US2-4

#### DB-13 小華的 play 在獨立資料庫生效（BE-36）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止第一席到期而另一席仍暫離時提前裁定。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=10 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小華用原憑證雜湊、原 roomId、UUID 8、第 2 手欄 2、原 gameId 及此請求的固定摘要、Instant t=30 呼叫 play。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：新操作拒絕；首讀結果為 in_progress、無勝方。
- **必須不變**：棋局 ID、先手、原棋步保留。兩席 lastSeenAt 仍為 t=0／10。
- **預期 Red**：首讀出現 timeout。
- **需求依據**：FR-010、US2-4

#### DB-14 小明的 leave 在獨立資料庫生效（BE-37）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止第一席到期而另一席仍暫離時提前裁定。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=10 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小明用原憑證雜湊、原 roomId、UUID 6 及此請求固定摘要、Clock t=30 呼叫 leave。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：新操作拒絕且原席仍在；首讀結果為 in_progress、無勝方。
- **必須不變**：棋局 ID、先手、原棋步保留。兩席 lastSeenAt 仍為 t=0／10。
- **預期 Red**：首讀出現 resignation。
- **需求依據**：FR-010、US2-4

#### DB-15 小華的 leave 在獨立資料庫生效（BE-38）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離席與到期評估的順序改變勝方。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=10 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小華用原憑證雜湊、原 roomId、UUID 6 及此請求固定摘要、Clock t=30 呼叫 leave。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：小華席位已釋出；首讀結果為 resignation、小明勝。
- **必須不變**：棋局 ID、先手、原棋步保留。只查到留席小明的 t=0。
- **預期 Red**：首讀出現 timeout、小華勝。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-16 小明的 sync 在獨立資料庫生效（BE-39）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止第一席到期而另一席仍暫離時提前裁定。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=10 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小明用原憑證雜湊、原 roomId、控制時鐘 呼叫 sync。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：回暫停狀態；首讀結果為 in_progress、無勝方。
- **必須不變**：棋局 ID、先手、原棋步保留。兩席 lastSeenAt 仍為 t=0／10。
- **預期 Red**：首讀出現 timeout。
- **需求依據**：FR-010、US2-4

#### DB-17 小華的 sync 在獨立資料庫生效（BE-40）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止回應時應有的小華逾時勝未保存。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=10 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小華用原憑證雜湊、原 roomId、控制時鐘 呼叫 sync。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：小華 lastSeenAt=t=30；首讀結果為 timeout、小華勝。
- **必須不變**：棋局 ID、先手、原棋步保留。小明仍為 t=0。
- **預期 Red**：首讀出現 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-18 小明的 play 在獨立資料庫生效（BE-41）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止到期落子重播回原收據時遺漏有效裁定或重做原棋步。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=10 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小明用原憑證雜湊、原 roomId、UUID 7 及原請求摘要、第 1 手欄 1、原 gameId、Instant t=30 呼叫 play。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：保留 UUID 7 原收據；首讀結果為 in_progress、無勝方。
- **必須不變**：棋局 ID、先手、原棋步保留。兩席 lastSeenAt 仍為 t=0／10。
- **預期 Red**：首讀出現 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-19 小明的 sync 在獨立資料庫生效（BE-43）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止以當下雙方均到期覆寫原生效時的小華勝。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=26 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=56 僅由小明用原憑證雜湊、原 roomId、控制時鐘 呼叫 sync。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：僅可讀原席終局；首讀結果為 timeout、小華勝。
- **必須不變**：棋局 ID、先手、原棋步保留。兩席 lastSeenAt 仍為 t=0／26。
- **預期 Red**：首讀出現 void。
- **需求依據**：FR-010、US2-4

#### DB-20 小華的 sync 在獨立資料庫生效（BE-33）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止回應時應有的小華逾時勝未保存。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=26 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=30 僅由小華用原憑證雜湊、原 roomId、控制時鐘 呼叫 sync。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：小華 lastSeenAt=t=30；首讀結果為 timeout、小華勝。
- **必須不變**：棋局 ID、先手、原棋步保留。小明仍為 t=0。
- **預期 Red**：首讀出現 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-21 小華的 play 在獨立資料庫生效（BE-28）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止五秒暫離門檻仍可寫入第 2 手。
- **前置條件**：Fixture「Store 期限時序」；小華在 t=4 以原雜湊 sync；首讀原棋步、兩席時間與 in_progress。無其他命令、HTTP 或定時評估。
- **輸入**：t=5 僅由小華用原憑證雜湊、原 roomId、UUID 8、第 2 手欄 2、原 gameId 及此請求的固定摘要、Instant t=5 呼叫 play。
- **觀測通道**：完成唯一目標操作後、任何其他命令前，從獨立連線首讀 savedGame(roomId)、members(roomId)，並檢查此操作的公開回傳或拒絕。
- **預期輸出**：拒絕第 2 手；首讀結果為 in_progress、無勝方。
- **必須不變**：棋局 ID、先手、原棋步保留。兩席 lastSeenAt 仍為 t=0／4。
- **預期 Red**：首讀出現 多出第 2 手欄 2。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-25 同步可在期限前原位返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚差一微秒才到期就拒絕原身分返回。
- **前置條件**：Fixture「一手棋局」及環境「時間」；兩席於 t=0 以原 Bearer 同步，讀取原盤、原回合及兩席時間。小華 t=26 同步後停機，再用同庫重啟。
- **輸入**：t=29.999999，小明用原 Bearer 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=playing、youMemberId=小明原 ID、canAct=true；原 game.id、欄 1 底列唯一小明棋、moveCount=1、turnNumber=2、currentMemberId=小華。members 的小明 lastSeenAt 為 t=29.999999。
- **必須不變**：小華最後在線 t=26、舊棋步和原座位。
- **預期 Red**：改發新席位或只給受限快照。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-26 房碼無法接管原座位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證憑房碼取得原會員席位。
- **前置條件**：Fixture「期限時序」，t=6；小美只知道房碼與測試觀測用房間 ID。
- **輸入**：小美使用自己的 Bearer、UUID 3、暱稱小美以房碼加入，再嘗試同步。
- **觀測通道**：加入後先讀 members，再由小美同步，觀察兩個 HTTP 回應。
- **預期輸出**：加入遭 409 拒絕，同步 403 ROOM_FORBIDDEN；小美不在成員清單。
- **必須不變**：兩個原成員與座位。
- **預期 Red**：同步回 200 且回傳原席。
- **需求依據**：FR-002、FR-011、US2-3

#### BE-27 落子於暫離門檻前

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

#### BE-28 落子於暫離門檻即時

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止五秒門檻仍確認落子。
- **前置條件**：Fixture「期限時序」；小華 t=4 同步。
- **輸入**：t=5，小華 UUID 8，原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_PAUSED，首讀仍只有第 1 手；小華再同步看到 paused 與原棋盤。
- **必須不變**：兩席 lastSeenAt 為 t=0／4，以首次讀取比對；原棋步、棋局 ID、先手、座位及 in_progress 原值仍保留。
- **預期 Red**：門檻時存下第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-29 小明於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；t=0 小華以 UUID 8、原 gameId 在欄 2 下第 2 手。小華於 t=26 同步，兩席之後不再同步。
- **輸入**：t=30 小明用原 Bearer、UUID 11、原 gameId、turnNumber=3、columnNumber=3。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原序列（第 1 手欄 1、第 2 手欄 2）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-30 小華於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_FINISHED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-31 小明於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-32 小華於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，原離席成功，小華席次已釋出；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原棋步及小明原席與 lastSeenAt=t=0 相等。
- **預期 Red**：若先執行離席再評估，首讀為 resignation、小明勝。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-33 小明於在線對手逾期裁定情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小明用原 Bearer 同步，無 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、US2-4

#### BE-34 小明於在線對手逾期裁定情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30 小明用原 Bearer 完整重送 UUID 7、原 gameId、第 1 手欄 1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-35 小明於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；t=0 小華以 UUID 8、原 gameId 在欄 2 下第 2 手。小華於 t=10 同步，兩席之後不再同步。
- **輸入**：t=30 小明用原 Bearer、UUID 11、原 gameId、turnNumber=3、columnNumber=3。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：原序列（第 1 手欄 1、第 2 手欄 2）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-36 小華於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_PAUSED；保存結果為 in_progress，無勝方。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### BE-37 小明於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-38 小華於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，小華席位已釋出；保存結果為 resignation、小明 ID。
- **必須不變**：首讀小明 lastSeenAt=t=0 且原席保留，原第 1 手落點、先手與棋局 ID 保留。
- **預期 Red**：若將小華離開當成返回，首讀結果為 timeout、小華勝。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### BE-39 小明於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明用原 Bearer 同步，無 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=paused、canAct=false、game.moveCount=1；保存結果為 in_progress，無勝方。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-40 小華於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華用原 Bearer 同步，無 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=finished、game.winnerMemberId=小華 ID，lastSeenAt=t=30；保存結果為 timeout，小華 ID。
- **必須不變**：小明最後在線 t=0、原棋步與座位。
- **預期 Red**：若只回正確勝負而未保存，首讀仍為 in_progress；小華未更新時讀到 t=10 而非 t=30。
- **需求依據**：FR-010、US2-4

#### BE-41 小明於另一席暫離情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30 小明用原 Bearer 完整重送 UUID 7、原 gameId、第 1 手欄 1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=paused、canAct=false；保存結果為 in_progress，無勝方。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-42 正常對局的原席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中離席沒有保存認輸結果。
- **前置條件**：Fixture「期限時序」，t=1 從小明原憑證送操作。
- **輸入**：小明 UUID 6 離開；後續原樣重送。
- **觀測通道**：首次回應後、重送前先讀 savedGame 與 members；重送後以同一通道再讀，另比對兩次回應。
- **預期輸出**：第一次 HTTP 和重播均為 200，receipt 相等且重播 room=null；每次唯讀查詢均顯示 resignation、小華勝，小明席位已釋出。
- **必須不變**：保留原棋步、小華席位及其最後在線。
- **預期 Red**：離開 200 但第一次查詢仍 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-43 遲到回應仍依原期限勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止停機後第一次請求將已生效的勝負判成作廢。
- **前置條件**：Fixture「期限時序」；小華 t=26 同步，然後停機；t=56 用同一資料庫重啟。
- **輸入**：小明使用原憑證 t=56 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=finished，canAct=false，game.result=timeout，winnerMemberId=小華；首讀保存相同裁定。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=26。
- **預期 Red**：回 void 或改寫小明在線時間。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-44 已裁定連四後離開不改判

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

#### BE-45 對手在線時同步保存原逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止仍在線原席同步時套用未更新的雙方到期結果。
- **前置條件**：Fixture「期限時序」；小華 t=26 以原 Bearer 同步，先讀 in_progress 及兩席 t=0／26。
- **輸入**：t=30 小華以原 Bearer 同步，無 body。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：200、status=finished、game.result=timeout、winnerMemberId 等於小華 ID；首次查到同結果，小華 lastSeenAt=t=30。
- **必須不變**：小明 t=0、原棋步及席位保留。
- **預期 Red**：首讀仍為 in_progress 或勝方不是小華。
- **需求依據**：FR-010、US2-4

#### BE-46 連四與逾期依生效次序保留終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／moves、sync、savedGame
- **意圖**：防止尚未獲確認的致勝手覆蓋已生效的逾時勝。
- **前置條件**：Fixture「空盤對局」；兩個獨立案例 t=0 依 BE-18 下前六手，輪到小明。兩席 t=0 同步，小華 t=26 同步。第一個案例在 t=1 完成第七手並先確認已保存；第二個案例 t=1 不落子。
- **輸入**：t=30 第一個案例由小明原憑證 sync；第二個案例小明送同一第七手 UUID、原 gameId、turnNumber=7、columnNumber=1。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：第一個案例 200，首讀仍為七手連四、小明勝；第二個案例 403，首讀為六手、timeout、小華勝。
- **必須不變**：原六手、兩個原席與先手保留。
- **預期 Red**：第二個案例保存第七手及小明勝。
- **需求依據**：FR-005、FR-006、FR-010、FR-016、US2-4

#### FE-09 隔離後從原頁返回並觀察逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原分頁重整、等待與終局
- **意圖**：防止原頁失去續局或合理終局。
- **前置條件**：Fixture「一手棋局」；環境「雙頁」及「時間」，原頁都採實際建立並保存自己的席位。
- **輸入**：
  1. 待兩頁 t=0 原憑證同步確認，只隔離小明頁；小華於 t=4 同步，t=5 取得更新，嘗試下欄 2。
  2. t=25 恢復小明連線並重整原頁；小華 t=24 已同步。
  3. 以小明 t=25 已確認的同步回應為基準再次隔離，確保該頁沒有再成功同步。小華 t=51 同步並於 t=55 確認結果。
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

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁聊天室、文字內容、重整 | F4 | 原字串、發訊者、順序、可見權限 | 拒絕時是否曾寫入再修復 |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages | B4、D4 | 發訊、權限、排序、持久讀回 | 研究沒有可確認的公開 Store 聊天方法；不能單靠 HTTP 排除排程先裁定 |
| POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members | B3、D2、D3 | 受限快照與首次唯讀棋局、最後在線 | sync 是可能另寫狀態的命令；Store 讀取不觀察聊天收據 |

#### BE-47 訊息的字數與原文保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止按 UTF-16 長度錯誤拒絕合規 Unicode 碼位。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：各用獨立房，分別以同一原席發送 1、99、100 個「😀」，UUID 9。
- **觀測通道**：發訊回應中的 room.game；在任何 sync 前讀 savedGame 與原席 GET。
- **預期輸出**：均 200，messages 恰好一筆，原文與暱稱相等，sequenceNumber=1。
- **必須不變**：保存棋步仍只有第 1 手欄 1、結果 in_progress；快照的棋盤、手數及行棋者維持欄 1 底格一棋、1 手及小華。
- **預期 Red**：100 個 emoji 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、FR-015

#### BE-48 拒絕MESSAGE_BLANK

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

#### BE-49 拒絕MESSAGE_TOO_LONG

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

#### BE-50 房外訪客無法讀取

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

#### BE-51 房外訪客無法發送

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

#### BE-52 並行重送訊息只保存一次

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

#### BE-53 兩個發訊者併行取得各自順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同房併行寫入共用同一訊息序號。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：小明以 UUID 9 送「你好」，小華以 UUID 10 併行送「收到」。
- **觀測通道**：兩次回應、雙方各 GET 一次，以及 savedGame(roomId)。
- **預期輸出**：兩次 200，雙方清單相同，序號恰好依序為 1、2，每筆對應回應的正確發訊者與原文。
- **必須不變**：原棋盤、手數及輪到小華的狀態；從兩份快照的 game 與已存棋步比對。
- **預期 Red**：兩回應回報相同序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-54 重啟後原席原順序讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟遺失訊息或打亂同房順序。
- **前置條件**：Fixture「已有訊息」；小華 UUID 10 接著發「收到」。
- **輸入**：停止 HTTP，用同一資料庫重啟。t=1 原兩席各先 GET，讀取後才分別以原憑證同步。
- **觀測通道**：兩份快照與原席 GET 回應。
- **預期輸出**：各為 200，原房與原席 ID 相同，棋步及手數仍為第 1 手欄 1；按序讀到小明「你好」及小華「收到」。
- **必須不變**：已確認房、席位、棋步、結果及訊息順序。
- **預期 Red**：重啟後只剩一筆訊息。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-55 小明到期、小華在線時小明發送新訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期席位成功新增聊天記錄。
- **前置條件**：Fixture「已有訊息」及環境「時間」；小明最後同步 t=0，小華 t=26 使用原 Bearer 同步；先保存原棋步、席位、兩席時間及 in_progress 基線。之後無其他測試請求或瀏覽器輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=26。原成功訊息逐欄保留。
- **預期 Red**：HTTP 表面拒絕，但小華 GET 多讀到「新訊息」。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-56 小明到期、小華在線時小華發送新訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止另一席到期剝奪仍合格成員的發訊權。
- **前置條件**：Fixture「已有訊息」及環境「時間」；小明最後同步 t=0，小華 t=26 使用原 Bearer 同步；先保存原棋步、席位、兩席時間及 in_progress 基線。之後無其他測試請求或瀏覽器輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：200，新增序號 2；保存結果為 timeout，小華勝。清單為原筆加新筆，順序固定。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=26。原成功訊息逐欄保留。
- **預期 Red**：小華的請求被拒絕，合法訊息未保存。
- **需求依據**：FR-010、FR-012、US3-1

#### BE-57 小明到期、小華暫離時小明發送新訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期席位成功新增聊天記錄。
- **前置條件**：Fixture「已有訊息」及環境「時間」；小明最後同步 t=0，小華 t=10 使用原 Bearer 同步；先保存原棋步、席位、兩席時間及 in_progress 基線。之後無其他測試請求或瀏覽器輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=10。原成功訊息逐欄保留。
- **預期 Red**：HTTP 表面拒絕，但小華 GET 多讀到「新訊息」。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-58 小明到期、小華暫離時小華發送新訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止另一席到期剝奪仍合格成員的發訊權。
- **前置條件**：Fixture「已有訊息」及環境「時間」；小明最後同步 t=0，小華 t=10 使用原 Bearer 同步；先保存原棋步、席位、兩席時間及 in_progress 基線。之後無其他測試請求或瀏覽器輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：200，新增序號 2；保存結果為 in_progress，無勝方。清單為原筆加新筆，順序固定。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=10。原成功訊息逐欄保留。
- **預期 Red**：小華的請求被拒絕，合法訊息未保存。
- **需求依據**：FR-010、FR-012、US3-1

#### BE-59 小明到期、小華在線時重取原發訊收據

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期席位重取本人收據時揭露聊天室。
- **前置條件**：Fixture「已有訊息」及環境「時間」；小明最後同步 t=0，小華 t=26 使用原 Bearer 同步；先保存原棋步、席位、兩席時間及 in_progress 基線。之後無其他測試請求或瀏覽器輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：200，原 receipt，受限快照 canAct=false、messages=[]、status=finished；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=26。原成功訊息逐欄保留。
- **預期 Red**：原 receipt 相同，但 room.messages 還含原有的「你好」。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-60 小明到期、小華暫離時重取原發訊收據

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期席位重取本人收據時揭露聊天室。
- **前置條件**：Fixture「已有訊息」及環境「時間」；小明最後同步 t=0，小華 t=10 使用原 Bearer 同步；先保存原棋步、席位、兩席時間及 in_progress 基線。之後無其他測試請求或瀏覽器輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：200，原 receipt，room.canAct=false、room.messages=[]、status=paused；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：原序列（第 1 手欄 1）、先手、棋局 ID 與保留席位相等；小明、小華的 lastSeenAt 分別仍為 t=0、t=10。原成功訊息逐欄保留。
- **預期 Red**：原 receipt 相同，但 room.messages 還含原有的「你好」。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-61 到期聊天：小明、對手在線、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」及環境「時間」；小明最後同步 t=0，小華 t=26 使用原 Bearer 同步；先保存原棋步、席位、兩席時間及 in_progress 基線。之後無其他測試請求或瀏覽器輪詢。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息。仍有資格的小華 GET 只讀到原筆。
- **必須不變**：兩席 lastSeenAt 仍為 t=0／26；原棋步及原訊息保留。排程不介入時，已存棋局結果等於呼叫前。
- **預期 Red**：回應揭露「你好」，或首讀發現在線時間變更。HTTP 排程介入時只靠結果差異不能歸因。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-62 到期聊天：小明、對手暫離、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」及環境「時間」；小明最後同步 t=0，小華 t=10 使用原 Bearer 同步；先保存原棋步、席位、兩席時間及 in_progress 基線。之後無其他測試請求或瀏覽器輪詢。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息。仍有資格的小華 GET 只讀到原筆。
- **必須不變**：兩席 lastSeenAt 仍為 t=0／10；原棋步及原訊息保留。排程不介入時，已存棋局結果等於呼叫前。
- **預期 Red**：回應揭露「你好」，或首讀發現在線時間變更。HTTP 排程介入時只靠結果差異不能歸因。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-63 到期同步只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期身分從同步讀取原聊天室。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0。各在獨立房讓小華於 t=10（暫離）或 t=26（在線）同步；之後無其他測試請求或瀏覽器輪詢。
- **輸入**：t=30 小明用原憑證同步。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：兩次均 200、canAct=false、messages=[]。t=10 分支回 paused，保存 in_progress、無勝方；t=26 分支回 finished 且保存 timeout、小華勝。仍有權小華 GET 讀到原「你好」。
- **必須不變**：原棋步、兩席原 ID、先手與棋局 ID 不變。兩分支小明 lastSeenAt=t=0、小華保持各自設定值。
- **預期 Red**：小明快照包含原訊息或時間被續期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-64 到期的房間操作重播維持原收據及受限權限

- **類型**：TDD Slice
- **介面／seam**：B1、B3、D2、D3／rooms、rooms/join、ready、savedGame、members
- **意圖**：防止把本人已成功的房間操作重播成新操作。
- **前置條件**：Fixture「期限時序」的建立過程保留建房 UUID 1、加入 UUID 2、雙方準備 UUID 4／5 的原請求、回應和該席 Bearer。每個分支用獨立房；令該原操作者於 t=0 最後同步，另一席於 t=26 同步，後續無輪詢。
- **輸入**：t=30 分案原樣重送建房、加入、小明準備或小華準備。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：原建房及加入各 201，原準備各 200，各回原 receipt；room 為原房終局，canAct=false、messages=[]，首讀為另一席 timeout 勝。
- **必須不變**：原席次、棋步及兩席分別 t=0／26 的 lastSeenAt。
- **預期 Red**：重送建立新房或新局，或更新到期者在線時間。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-65 落子原收據不揭露聊天室

- **類型**：TDD Slice
- **介面／seam**：B2、B4、D4／moves、GET messages
- **意圖**：防止經到期落子重播取得其他房內資料。
- **前置條件**：Fixture「已有訊息」；小明 t=0 最後同步，小華在獨立房分別 t=10 或 t=26 同步。保留 UUID 7 原棋步收據，其餘請求停到首次觀察完成。
- **輸入**：t=30 小明以原 Bearer 重送 UUID 7、同棋局、第 1 手欄 1。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：兩分支均回 200 及原棋步收據，canAct=false、messages=[]；前者 paused，後者 finished 且小華 timeout 勝；有權小華 GET 仍恰好一筆「你好」。
- **必須不變**：最後在線仍為 t=0 及小華設定值；原棋步及原訊息保留。
- **預期 Red**：room.messages 洩漏「你好」。
- **需求依據**：FR-010、FR-013、FR-016、US3-2

#### BE-66 仍有權的暫離成員可唯讀聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／GET messages、savedGame、members
- **意圖**：防止讀聊天被當成返回或續期。
- **前置條件**：Fixture「已有訊息」；小明 t=0 最後同步，小華 t=10 同步後停下輪詢。
- **輸入**：t=30 小華用原 Bearer GET 同房訊息，不送 body。
- **觀測通道**：HTTP 回應後、其他命令前，先以 savedGame(roomId) 及 members(roomId) 首讀；若需查訊息，再由原有權小華使用聊天 GET。
- **預期輸出**：200，清單恰好是小明「你好」。
- **必須不變**：原紀錄及棋步保留；兩席時間仍為 t=0／10，等待中無勝方。
- **預期 Red**：收到清單時小華 lastSeenAt 被改成 t=30。
- **需求依據**：FR-010、FR-012、FR-013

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

#### FE-13 聊天驗證錯誤保留草稿與清單

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止輸入錯誤破壞聊天草稿或原訊息。
- **前置條件**：Fixture「一手棋局」的雙頁方式；小明送「你好」，兩頁可看到原訊息。
- **輸入**：在獨立情境讓小華各輸入兩個空格或 101 個「好」並操作聊天室的送出控制。
- **觀測通道**：小華草稿和輸入區提示、雙方聊天清單。
- **預期輸出**：空白顯示「請輸入訊息」，101 字顯示「訊息最多 100 字」。
- **必須不變**：仍保留對應原草稿，兩頁清單皆只有小明「你好」，盤面和回合不變。
- **預期 Red**：錯誤提示出現但清單多出一筆，或原草稿被清空。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 對手在 2 秒內看到已確認的一手及新回合 | Acceptance Journey 斷言 | FE-01 | 單一時間上限，可直接判定。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1、US2 | BE-04、BE-09、FE-07、FE-08、BE-26 |
| FR-003 | US1 | BE-06、BE-07、FE-01 |
| FR-004 | US1 | BE-10、FE-01、FE-02、FE-03 |
| FR-005 | US1、US2 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、BE-24、DB-21、BE-27、BE-28、BE-29、BE-30、BE-35、BE-46 |
| FR-006 | US1、US2 | BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、FE-01、BE-46 |
| FR-007 | US1 | BE-08、BE-09、FE-08 |
| FR-008 | US2 | DB-09、DB-15、BE-32、BE-38、BE-42、BE-44、FE-10 |
| FR-009 | US2 | DB-21、BE-27、BE-28、BE-36、FE-09 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、BE-25、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-43、BE-44、BE-45、BE-46、FE-09、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、BE-63、BE-64、BE-65、BE-66 |
| FR-011 | US2、US3 | DB-05、BE-25、BE-26、FE-09、BE-54 |
| FR-012 | US3 | BE-47、BE-52、BE-53、BE-54、BE-56、BE-58、BE-59、BE-60、BE-66、FE-11 |
| FR-013 | US3 | BE-47、BE-48、BE-49、BE-50、BE-51、BE-55、BE-57、BE-59、BE-60、BE-61、BE-62、BE-63、BE-64、BE-65、BE-66、FE-11、FE-13 |
| FR-014 | US3 | FE-12 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-05、BE-25、BE-43、FE-09、BE-47、BE-52、BE-53、BE-54、FE-11 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-07、BE-11、BE-12、DB-11、DB-18、BE-31、BE-34、BE-37、BE-41、BE-42、BE-44、BE-46、BE-52、BE-53、BE-59、BE-60、BE-64、BE-65 |
| FR-017 | US1 | FE-04、FE-05 |
| FR-018 | US1 | FE-06 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-11 |
| SC-004 | US2、US3 | BE-25、BE-54 |
| SC-005 | US3 | BE-50、BE-51、FE-11 |

只有後端案例涵蓋的權限、併行、重播及儲存斷言需要精確請求與首次唯讀結果，瀏覽器控制不提供資料來源歸因。前端組獨有的原模式入口、線上樣式、純文字渲染及 2 秒門檻必須從瀏覽器觀察。後端沒有可斷言的介面樣式、畫面內容及呈現時間。

## 風險與未涵蓋

- HTTP 參考流程啟動 online profile，定時器可能先評估。HTTP 案可斷言傳輸、權限、回應及回應後已保存值，無法單靠此證據歸因。無 HTTP 的 Store 評估案例可獨立觸發評估。聊天命令沒有已查證的等價 Store 入口。
- 交易失敗中斷、回應遺失後的恢復只透過相同操作重送、併行與資料恢復觀察。缺少可確定位置的公開故障注入；特定半途失敗的回滾尚未證明。
- 同機、人機保留模式按可查證的落子與輪替驗證，研究未提供電腦策略規格。
- 畫面識別器、聊天送出按鈕文字、連線競態下錯誤優先序未列合約。使用可見行為與適用代碼集合。


- D2／D3 的保存結果首讀與 HTTP 快照各為獨立證據。參考測試環境沒有已證實的關閉排程入口。聊天 POST 和重播的公開 Store 或 Service 等價命令未見宣告，B4 案的回應與回應後資料可驗，裁定是否由該命令先寫入仍待可隔離的正式入口。
- Store.members 只看到仍保留的席位。BE-32、BE-38 與對應 Store 測試能確認離席及勝負，無法確認已離席者最後在線的保存值。savedGame 的 in_progress 與無勝方不證明房間 paused 已另行持久化，該項尚缺唯讀房間狀態。
- 案例假定待實作入口能採用受控時鐘及測試資料庫。Store 命令若未承擔對應分支的原身分、收據及完成交易，該分支不能用資料層案例歸因 HTTP 的效果。

- 到期發生前近 5 秒已進入暫停時，原六手後立即落子的前提不可達。終局次序案以前面已確認的合法連四與到期後才送出第七手比較，並以首次唯讀資料確認結果。不同請求實際重疊的內部處理次序缺少可公開控制的交易邊界。
- 相同操作識別但竄改建房輸入時，公開介面可辨識錯發的成功收據及原房被改寫。未回傳新房識別且無公開列舉房間時，無法直接偵測無關識別下的孤立房間。
