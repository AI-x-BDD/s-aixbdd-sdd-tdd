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
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | 後端 |

## 測試組

| 測試組 | 介面 | 測試層級 | 工具 | 測試命令 |
| --- | --- | --- | --- | --- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | 公開 Store 與真 MySQL、HTTP 整合 | JUnit 5、Spring Boot Test、Testcontainers、JaCoCo | `mvn -f connect-four/backend/pom.xml verify`；參考 POM 的 HTTP 整合 profile 為 `online-tests` |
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
- **識別**：小明、小華、小美持各自高熵 Bearer。Store 使用原 Bearer 雜湊及請求摘要。UUID n 指有效固定值 `40000000-0000-4000-8000-0000000000nn`，UUID 1–99 的 nn 為兩位十進位 n；多手棋使用每手不同 UUID（100 起，用末十二位表示）；房、棋局、會員 ID 取自成功回應或 Store 建立時的識別值。
- **時間**：邊界案例 t=0 固定 2026-12-13T00:00:00Z，t 為相對秒，微秒依 D3。兩席於 t=0 建房、加入並開局時建立共同基線，以 `members(roomId)` 確認。無關時間的後端案例維持 t=0。research.md §3–4 證實參考環境可控制 Clock、跨 HTTP 重啟與注入資料連線。HTTP 排程的實際啟用與隔離未經驗證。
- **首次觀測**：純 Store 案從建立前提至首讀均只在隔離資料庫執行列出的公開命令，無 HTTP、排程及其他呼叫者。HTTP 案從最後一次基線確認到首讀，停止非目標頁輪詢及其他測試命令；回應後先讀 `savedGame`、`members`（或適用的 `moves`），其後才使用同步或其他可能改寫結果的命令。無法控制 online 排程時，HTTP 案的首讀記錄保存值，寫入者及回應前提交時點須有排程隔離或獨立順序證據才可歸因。
- **先手**：受控先手預設小明，準備案例另以小華驗證另一合法輸出。紅黃席與原會員 ID 取自建房、入房回應。
- **雙頁**：測試用 Chromium 的兩個獨立瀏覽器情境，以原頁重整保留原席。瀏覽器連正式測試 HTTP 與獨立資料庫，測試前後端埠採 research.md §2 的 5194、8194。候選服務與畫面尚待開發。
- **同步量測**：兩頁連線並在前景，在同一主機、不加網路延遲、使用實際時鐘與前景每秒同步。以共用單調時基從小明落子成功確認到小華畫面出現新棋及回合記錄一次時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| Store 小明房 | PLAN01、小明原席 | 依 DB-01 對公開 Store 以 PLAN01 及小明身分建房。 | US1 DB-01 之後 |
| 小明房 | 小明獨占等候房 | 小明 UUID 1、nickname=小明，POST /api/online/rooms；保存原 201、收據、ID 與房碼。 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華未準備 | 在「小明房」用 UUID 2、nickname=小華、原 code，POST /api/online/rooms/join。 | US1 BE-03 之後 |
| 空盤對局 | 雙席、空棋盤、小明先手 | 在「雙席等候」分別以 UUID 4、5 POST /api/online/rooms/{roomId}/ready，記下兩次原 200 與各自收據。 | US1 BE-07 之後 |
| 一手棋局 | 欄 1 底格小明棋，輪到小華 | 在「空盤對局」用 UUID 7、原 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves，保留原 200 與收據；畫面案可用「線上雙人」建房、加入、雙方準備，小明按欄 1。 | HTTP 自 US1 BE-10；雙頁自 US1 FE-01，均於該案之後 |
| 七手終局 | 小明直連四獲勝 | 在「空盤對局」以新操作 UUID 依序交替下 1,2,1,2,1,2,1，從首手起手數遞增。 | US1 BE-19 之後 |
| 期限時序 | HTTP 已確認第 1 手，兩席 t=0 | 以 t=0 的「一手棋局」建立，由 members 首讀確認原席及兩席時間。 | US1 BE-10 之後 |
| Store 期限時序 | Store 已保存第 1 手，兩席 t=0 | 以「Store 小明房」開始，在 t=0 依 DB-02 新增小華黃席、建立棋局並保存第 1 手欄 1。用 members 確認基線。 | US1 DB-02 之後 |
| 小明加入後的一手及聊天 | 小華建房、小明加入，小明先手並有原訊息 | t=0 小華用 UUID 1、nickname=小華 POST /api/online/rooms；小明用 UUID 2、nickname=小明及原 code POST /api/online/rooms/join，保存原 201、收據與房席。兩席各用 UUID 4（小明）、5（小華）準備；受控小明先手以 UUID 7 落第 1 手欄 1，再用 UUID 9 發「你好」。 | US3 BE-49 之後 |
| 已有訊息 | 一手棋局及小明「你好」一筆 | 在「一手棋局」以小明 UUID 9、messageText=你好 POST /api/online/rooms/{roomId}/messages，保留原 receipt。 | US3 BE-49 之後 |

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

#### DB-02 保存的棋步可讀回

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.createGame`、`addMove`、`savedGame`、`moves`
- **意圖**：防止保存後漏讀已確認棋步。
- **前置條件**：Fixture「Store 小明房」；在 t=0 以小華 memberId、暱稱小華、黃席及原憑證雜湊呼叫 `addMember`，確認成功與兩席。
- **輸入**：以測試 gameId 與小明 memberId 在 t=0 建局，以 `addMove` 寫第 1 手欄 1。
- **觀測通道**：`savedGame(roomId)`、`moves(gameId)`。
- **預期輸出**：addMove 回 true；棋局 ID 與先手等於輸入，棋步恰好為第 1 手欄 1，結果為 in_progress，勝方為空。
- **必須不變**：存入前後兩席相同，以 `members(roomId)` 取證。
- **預期 Red**：重讀棋步為空。
- **需求依據**：FR-015

#### BE-01 原建房請求重送

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止重送產生新房。
- **前置條件**：環境「資料庫」「識別」。
- **輸入**：小明以 UUID 1、暱稱小明建房，再送完全相同請求。
- **觀測通道**：記錄首次 HTTP 狀態、原收據及房與席回應，先讀 `members(roomId)`，再重送並比對第二次回應及重送後的有效成員。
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
- **觀測通道**：記錄首次 HTTP 狀態、原收據及房與席回應，先讀 `members(roomId)`，再重送並比對第二次回應及重送後的有效成員。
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

#### BE-06 單席準備尚不開局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止只有一席準備就啟動對局。
- **前置條件**：Fixture「雙席等候」。
- **輸入**：小明以原 Bearer 送 UUID 4。
- **觀測通道**：回應及 `members(roomId)`、`savedGame(roomId)`。
- **預期輸出**：200，room.status=waiting，只有小明 ready=true，無保存棋局。
- **必須不變**：兩席的會員 ID、暱稱及座位維持原值。
- **預期 Red**：首讀已有棋局。
- **需求依據**：FR-003、US1-3

#### BE-07 雙席準備只建立一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止同時與重複準備建立多局。
- **前置條件**：Fixture「雙席等候」。
- **輸入**：小明 UUID 4、小華 UUID 5 併行準備，小華同 UUID 重送，另測先手控制選小華。
- **觀測通道**：三次回應均記錄，前兩個併行命令完成後先讀 `savedGame(roomId)`，重送完成再讀同一房。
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
- **觀測通道**：兩次 HTTP 回應。
- **預期輸出**：離開 200；加入 404，code 等於 ROOM_NOT_FOUND。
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

#### BE-11 同欄後手疊於原棋上

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落在已有棋的欄時覆蓋原棋。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：小華以 UUID 8 送原 gameId、turnNumber=2、columnNumber=1。
- **觀測通道**：HTTP 回應及 `moves(gameId)`。
- **預期輸出**：200，lastMove 為欄 1 第 2 列的小華棋，清單依序為第 1、2 手欄 1。
- **必須不變**：盤面欄 1 底格仍為小明棋。
- **預期 Red**：回應中小華棋佔底格且小明棋消失。
- **需求依據**：FR-005、US1-4

#### BE-12 同一落子併行重播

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

#### BE-13 不同操作競爭同一手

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

#### BE-14 拒絕錯誤玩家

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

#### BE-15 拒絕舊手數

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

#### BE-16 拒絕舊棋局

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

#### BE-17 拒絕滿欄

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

#### BE-18 拒絕越界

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

#### BE-19 直連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「直連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,1,2,1,2,1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：末手前各次成功回應為 in_progress。第 7 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=7，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 首讀棋步恰好 7 手且逐手與輸入欄序相同；末手為欄 1 底起第 4 列。
- **必須不變**：同一棋局、先手及第 6 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-20 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「橫連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,1,2,2,3,3,4。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：末手前各次成功回應為 in_progress。第 7 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=7，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 首讀棋步恰好 7 手且逐手與輸入欄序相同；末手為欄 4 底起第 1 列。
- **必須不變**：同一棋局、先手及第 6 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-21 左低右高斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「左低右高斜連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,2,3,5,3,3,4,5,4,6,4,4。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：末手前各次成功回應為 in_progress。第 13 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=13，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 首讀棋步恰好 13 手且逐手與輸入欄序相同；末手為欄 4 底起第 4 列。
- **必須不變**：同一棋局、先手及第 12 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-22 左高右低斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「左高右低斜連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 7,6,6,5,3,5,5,4,3,4,2,4,4。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：末手前各次成功回應為 in_progress。第 13 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=13，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 首讀棋步恰好 13 手且逐手與輸入欄序相同；末手為欄 4 底起第 4 列。
- **必須不變**：同一棋局、先手及第 12 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-23 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「滿盤無連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 7,4,7,6,1,7,6,7,4,3,2,4,5,7,7,2,4,4,2,5,4,2,6,1,2,1,2,5,3,6,3,5,3,6,1,3,5,1,1,3,5,6。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：末手前各次成功回應為 in_progress。第 42 手回 200，room.status=finished，game.result=draw，winnerMemberId=null、moveCount=42，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 首讀棋步恰好 42 手且逐手與輸入欄序相同；末手為欄 6 底起第 6 列。
- **必須不變**：同一棋局、先手及第 41 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-24 末格連四優先

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「末格連四優先」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 6,4,2,2,3,3,6,6,7,2,6,4,6,5,7,6,7,4,3,3,3,1,4,7,1,1,3,7,7,4,2,4,2,2,1,1,5,5,5,1,5,5。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：末手前各次成功回應為 in_progress。第 42 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小華 ID、moveCount=42，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 首讀棋步恰好 42 手且逐手與輸入欄序相同；末手為欄 5 底起第 6 列。
- **必須不變**：同一棋局、先手及第 41 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-25 終局拒絕新落子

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
  5. 小華開始交替下欄 2、1、2、1、2、1，每手等兩頁確認。終局前只有輪到的頁面開放合法欄。
- **觀測通道**：每手收斂後比較兩頁的房碼、席位、棋盤、手數、下一手及合法欄；首手另外記錄確認與對手可見時點。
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
- **前置條件**：Fixture「空盤對局」的建房、加入與準備步驟以原兩頁完成；保留小華同房空盤同步回應並延遲交付。
- **輸入**：小明下欄 1，讓新同步快照先送達並顯示於小華頁，再交付原低版本回應。另以相同交付時序送入另一個獨立合法房的回應。
- **觀測通道**：交付後、下一個正常同步回應送達前，讀取小華的棋盤、手數、當前座位與欄按鈕。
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
- **前置條件**：Fixture「雙席等候」；新開小美頁。
- **輸入**：小美填暱稱、原房碼並按「加入房間」。
- **觀測通道**：小美頁與原房席位。
- **預期輸出**：顯示「房間已滿」，小美沒有進入等候房。
- **必須不變**：小明與小華仍在原座位。
- **預期 Red**：小美頁顯示自己已入房。
- **需求依據**：FR-002、US1-2

#### FE-07 已失效房碼顯示拒絕原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止失效房碼仍顯示可入房。
- **前置條件**：Fixture「小明房」；小明用原憑證及 UUID 6 離開，使用離開前的房碼。
- **輸入**：小美在新頁填暱稱小美與該房碼，按「加入房間」。
- **觀測通道**：表單下方文字與小美頁所在畫面。
- **預期輸出**：顯示「找不到房間，或房碼已失效」，小美仍在加入表單。
- **必須不變**：輸入的房碼仍指原已關房。
- **預期 Red**：小美進入舊房或只見房滿提示。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁重整、等待重連提示、離開確認 | F3 | 正確顯示原座位或終局並鎖盤 | 誰寫入裁定 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 真憑證、回應形狀、返回、終局 | 排程可能先寫入相同結果 |
| OnlineRoomStore.assessRooms、members、savedGame | D2、D3 | 以單獨時鐘觸發的延期裁定及已提交資料 | Controller 接線、排程實際啟用 |
| OnlineRoomStore.play、leave、sync | D2、D3 | 具原憑證雜湊與實際 MySQL 的操作結果 | Bearer 解析及 HTTP 映射；命令實作效果待案例證實 |

候選：HTTP 與同名 Service（帶 Bearer 授權）均能表達目標動作，參考宣告未證明 Service 可脫離排程並保留完整接線。Store.play、leave、sync 可獨立以原身分雜湊、具體參數和隔離 MySQL 首讀驗證提交；Service 的 Bearer 解析、HTTP 錯誤映射及完整快照仍由 HTTP 案斷言。Store.assessRooms 和排程可另寫同一裁定。Domain.evaluate、checkIn、play、resign、finish 可計算相應狀態，沒有憑證與交易證據。Store.createGame、addMove 等直接寫入只建立資料。savedGame、moves、members 是已確認的唯讀邊界，無法直接讀取保存的 room.status、revision 或已離席席位的時間。依據 research.md §3–4、plan.md 的 B3 與合約全域時序。

#### DB-03 Store 原席於未到期時同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止期限前的原席同步沒有更新來訪者的最後在線。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。
- **輸入**：小華原雜湊以 t=26 的 Clock 同步；首讀後小明原雜湊以 t=29.999999 的 Clock 同步，再首讀。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：第一讀小華 t=26、小明 t=0；第二讀小明 t=29.999999，原棋局仍在進行。
- **必須不變**：第二讀小華仍 t=26；兩次均只保存原第 1 手欄 1 及原席。
- **預期 Red**：小明沒有續期，或原棋步遺失。
- **需求依據**：FR-010、FR-011、US2-3

#### DB-04 依歷史在線狀態完成延後評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止遲到的評估以當下雙方皆過期覆蓋原已生效的勝負。
- **前置條件**：Fixture「Store 期限時序」的純 Store 執行，無 HTTP 服務；小華用原雜湊經 Store.sync 於 t=26 同步。
- **輸入**：把 Clock 直接移到 t=56，執行一次 `assessRooms(Clock)`。
- **觀測通道**：首讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：result=timeout，winner 等於小華 ID。
- **必須不變**：棋步及最後在線小明 t=0、小華 t=26。
- **預期 Red**：讀到 void 且無勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 雙方到期才作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`
- **意圖**：防止第一席到期時把暫離對手提前判勝。
- **前置條件**：Fixture「Store 期限時序」的純 Store 執行，無 HTTP；小華用原雜湊經 Store.sync 於 t=10 同步。
- **輸入**：設 Clock 為 t=30 執行一次評估，取得首讀後設為 t=40 再評估。另用相同獨立前提直接跳到 t=40，只評估一次。
- **觀測通道**：每次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：t=30 result=in_progress，winner 為空；兩條 t=40 路徑 result=void，winner 為空。
- **必須不變**：棋步及兩席最後在線 t=0、t=10。
- **預期 Red**：t=30 已有 timeout，或 t=40 仍未作廢。
- **需求依據**：FR-010、US2-4

#### DB-06 Store 落子於 4.999999 秒

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止合法落子在暫離門檻前被拒。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=4 以原雜湊執行 Store.sync。
- **輸入**：小華於 t=4.999999 以原雜湊、UUID 8 及該請求摘要送原 gameId、第 2 手欄 2。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：保存第 2 手欄 2。
- **必須不變**：兩席 t=0、t=4 及原第 1 手；無新增終局。
- **預期 Red**：時間門檻前沒有第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-07 Store 落子於 5 秒

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止達暫離門檻時仍保存新棋步。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=4 以原雜湊執行 Store.sync。
- **輸入**：小華於 t=5 以原雜湊、UUID 8 及該請求摘要送原 gameId、第 2 手欄 2。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：操作未確認，首讀僅第 1 手。
- **必須不變**：兩席 t=0、t=4 及原第 1 手；無新增終局。
- **預期 Red**：門檻當下保存了第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-08 Store 小明新落子，小華前次在線 t=26，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止到期落子拒絕時遺漏應保存的在線對手勝負。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。t=0 由小華用原雜湊、UUID 11 及請求摘要以 Store.play 成功送第 2 手欄 2。小華 t=26 以原雜湊執行 Store.sync。
- **輸入**：t=30 由小明使用原憑證雜湊，傳入 UUID 8、該請求摘要、原 gameId、第 3 手欄 3、指定 Instant。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 timeout、小華勝；拒絕、無第 3 手。
- **必須不變**：原棋局、已確認棋步及仍有效席位保留；除明列的同步續期外，仍可讀取的小明 t=0、小華 t=26 保留。
- **預期 Red**：拒絕回傳正確，首讀仍是 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-09 Store 小華新落子，小華前次在線 t=26，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止合格一方落子時遺漏已成立的勝負。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=26 以原雜湊執行 Store.sync。
- **輸入**：t=30 由小華使用原憑證雜湊，傳入 UUID 8、該請求摘要、原 gameId、第 2 手欄 2、指定 Instant。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 timeout、小華勝；拒絕、無第 2 手。
- **必須不變**：原棋局、已確認棋步及仍有效席位保留；除明列的同步續期外，仍可讀取的小明 t=0、小華 t=26 保留。
- **預期 Red**：沒有保存第 2 手，但首讀仍是 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-10 Store 小明離開，小華前次在線 t=26，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止到期席被拒絕離房時遺漏應保存的勝負。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=26 以原雜湊執行 Store.sync。
- **輸入**：t=30 由小明使用原憑證雜湊，傳入 UUID 6、該請求摘要、指定 Clock。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 timeout、小華勝；拒絕、仍保有兩席。
- **必須不變**：原棋局、已確認棋步及仍有效席位保留；除明列的同步續期外，仍可讀取的小明 t=0、小華 t=26 保留。
- **預期 Red**：回拒絕，兩席仍在，但首讀沒有 timeout。
- **需求依據**：FR-010、US2-4

#### DB-11 Store 小華離開，小華前次在線 t=26，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止合格在線對手離房時把已生效的逾時勝改判認輸。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=26 以原雜湊執行 Store.sync。
- **輸入**：t=30 由小華使用原憑證雜湊，傳入 UUID 6、該請求摘要、指定 Clock。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 timeout、小華勝；小華已離席。
- **必須不變**：原棋局與已確認第 1 手保留，小明仍佔原席，最後在線仍 t=0。
- **預期 Red**：小華已離席，保存值是 resignation、小明勝。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-12 Store 小明同步，小華前次在線 t=26，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止到期同步僅回應裁定而沒有保存。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=26 以原雜湊執行 Store.sync。
- **輸入**：t=30 由小明使用原憑證雜湊，傳入指定 Clock。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 timeout、小華勝；小明時間仍 t=0。
- **必須不變**：原棋局、已確認棋步及仍有效席位保留；除明列的同步續期外，仍可讀取的小明 t=0、小華 t=26 保留。
- **預期 Red**：首讀小明仍 t=0，但棋局仍 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-13 Store 小明重播，小華前次在線 t=26，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止原落子重播命中收據後漏完成裁定。
- **前置條件**：Fixture「Store 小明房」；以 DB-02 的公開步驟在 t=0 加小華、建空盤，改以小明原雜湊、UUID 7、原請求摘要和 Store.play 保存第 1 手欄 1，記下其公開收據欄位。小華於 t=26 以原雜湊同步。全程無 HTTP、排程。
- **輸入**：t=30 由小明使用原憑證雜湊，傳入原 UUID 7、相同摘要、原 gameId、第 1 手欄 1、指定 Instant。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 timeout、小華勝；回原落子收據、未寫第二手。
- **必須不變**：原棋局、已確認棋步及仍有效席位保留；除明列的同步續期外，仍可讀取的小明 t=0、小華 t=26 保留。
- **預期 Red**：仍回原收據、棋步只有一手，首讀卻仍 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-14 Store 小明新落子，小華前次在線 t=10，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止到期者發起新落子時把暫離的對手提早判勝。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。t=0 由小華用原雜湊、UUID 11 及請求摘要以 Store.play 成功送第 2 手欄 2。小華 t=10 以原雜湊執行 Store.sync。
- **輸入**：t=30 由小明使用原憑證雜湊，傳入 UUID 8、該請求摘要、原 gameId、第 3 手欄 3、指定 Instant。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 in_progress、無勝方；拒絕、無第 3 手。
- **必須不變**：原棋局、已確認棋步及仍有效席位保留；除明列的同步續期外，仍可讀取的小明 t=0、小華 t=10 保留。
- **預期 Red**：拒絕無第 3 手，但首讀出現 timeout。
- **需求依據**：FR-010、US2-4

#### DB-15 Store 小華新落子，小華前次在線 t=10，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止仍暫離的下一手玩家以落子被誤認為已返回。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=10 以原雜湊執行 Store.sync。
- **輸入**：t=30 由小華使用原憑證雜湊，傳入 UUID 8、該請求摘要、原 gameId、第 2 手欄 2、指定 Instant。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 in_progress、無勝方；拒絕、無第 2 手。
- **必須不變**：原棋局、已確認棋步及仍有效席位保留；除明列的同步續期外，仍可讀取的小明 t=0、小華 t=10 保留。
- **預期 Red**：未保存第 2 手，但小華時間變 t=30，或已出現 timeout。
- **需求依據**：FR-010、US2-4

#### DB-16 Store 小明離開，小華前次在線 t=10，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止到期席離房遭拒時提早寫入終局。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=10 以原雜湊執行 Store.sync。
- **輸入**：t=30 由小明使用原憑證雜湊，傳入 UUID 6、該請求摘要、指定 Clock。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 in_progress、無勝方；拒絕、仍保有兩席。
- **必須不變**：原棋局、已確認棋步及仍有效席位保留；除明列的同步續期外，仍可讀取的小明 t=0、小華 t=10 保留。
- **預期 Red**：兩席仍在，首次讀到 timeout 或 resignation。
- **需求依據**：FR-010、US2-4

#### DB-17 Store 小華離開，小華前次在線 t=10，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止暫離且仍合格的席位離房被誤當作返回。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=10 以原雜湊執行 Store.sync。
- **輸入**：t=30 由小華使用原憑證雜湊，傳入 UUID 6、該請求摘要、指定 Clock。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 resignation、小明勝；小華已離席。
- **必須不變**：原棋局與已確認第 1 手保留，小明仍佔原席，最後在線仍 t=0。
- **預期 Red**：小華雖已離席，首讀寫下 timeout、小華勝。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-18 Store 小明同步，小華前次在線 t=10，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止到期席同步使尚在期限內的暫離對手提前獲勝。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=10 以原雜湊執行 Store.sync。
- **輸入**：t=30 由小明使用原憑證雜湊，傳入指定 Clock。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 in_progress、無勝方；小明時間仍 t=0。
- **必須不變**：原棋局、已確認棋步及仍有效席位保留；除明列的同步續期外，仍可讀取的小明 t=0、小華 t=10 保留。
- **預期 Red**：時鐘停在 t=30 而首讀已 timeout。
- **需求依據**：FR-010、US2-4

#### DB-19 Store 小華同步，小華前次在線 t=10，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止暫離但未到期的對手回來後未提交應有的勝負。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=10 以原雜湊執行 Store.sync。
- **輸入**：t=30 由小華使用原憑證雜湊，傳入指定 Clock。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 timeout、小華勝；小華時間為 t=30。
- **必須不變**：原棋局、原棋步、兩席保留，小明最後在線仍 t=0。
- **預期 Red**：小華最後在線已是 t=30，但保存結果仍 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-20 Store 小明重播，小華前次在線 t=10，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止原落子重播誤認為新返回而提前結束等待。
- **前置條件**：Fixture「Store 小明房」；以 DB-02 的公開步驟在 t=0 加小華、建空盤，改以小明原雜湊、UUID 7、原請求摘要和 Store.play 保存第 1 手欄 1，記下其公開收據欄位。小華於 t=10 以原雜湊同步。全程無 HTTP、排程。
- **輸入**：t=30 由小明使用原憑證雜湊，傳入原 UUID 7、相同摘要、原 gameId、第 1 手欄 1、指定 Instant。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 in_progress、無勝方；回原落子收據、未寫第二手。
- **必須不變**：原棋局、已確認棋步及仍有效席位保留；除明列的同步續期外，仍可讀取的小明 t=0、小華 t=10 保留。
- **預期 Red**：原收據正確且未曾加棋，但首讀已寫入終局。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-21 Store 小明同步，小華前次在線 t=26，操作 t=56

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止延後同步依處理時兩席都過期而覆蓋已成立的逾時勝。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=26 以原雜湊執行 Store.sync。
- **輸入**：t=56 由小明使用原憑證雜湊，傳入指定 Clock。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 timeout、小華勝；小明時間仍 t=0。
- **必須不變**：原棋局、已確認棋步及仍有效席位保留；除明列的同步續期外，仍可讀取的小明 t=0、小華 t=26 保留。
- **預期 Red**：t=56 首讀 void 且無勝方。
- **需求依據**：FR-010、US2-4

#### DB-22 Store 小華同步，小華前次在線 t=26，操作 t=30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止合格在線對手的同步遺漏已在期限生效的勝負。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=26 以原雜湊執行 Store.sync。
- **輸入**：t=30 由小華使用原憑證雜湊，傳入指定 Clock。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 timeout、小華勝；原裁定維持。
- **必須不變**：原棋步及小明時間 t=0 保留。
- **預期 Red**：小華有可用的同步回傳，但首讀仍 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-23 Store 小明同步，小華前次在線 t=10，操作 t=40

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止兩席到期且沒有已成立勝負時，同步未完成作廢。
- **前置條件**：Fixture「Store 期限時序」；無 HTTP、排程。小華 t=10 以原雜湊執行 Store.sync。
- **輸入**：t=40 由小明使用原憑證雜湊，傳入指定 Clock。
- **觀測通道**：直接 Store 回傳或拒絕後，先讀同庫 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：首讀保存 void、無勝方；到期小明時間仍 t=0。
- **必須不變**：原棋局、已確認棋步及仍有效席位保留；除明列的同步續期外，仍可讀取的小明 t=0、小華 t=10 保留。
- **預期 Red**：t=40 首讀仍 in_progress 或顯示任何勝方。
- **需求依據**：FR-010、US2-4

#### BE-26 同步可在期限前原位返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚差一微秒才到期就拒絕原身分返回。
- **前置條件**：Fixture「期限時序」；小華在 t=26 同步；停止服務，在同一資料庫重啟。
- **輸入**：t=29.999999，小明用原 Bearer 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，room.status=playing，youMemberId=小明 ID，原 gameId、moveCount=1、currentMemberId=小華，canAct=true；小明 lastSeenAt=t=29.999999。
- **必須不變**：小華最後在線 t=26、舊棋步和原座位。
- **預期 Red**：改發新席位或只給受限快照。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-27 房碼無法接管原座位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證憑房碼取得原會員席位。
- **前置條件**：Fixture「期限時序」，t=6；小美只知道房碼與測試觀測用房間 ID。
- **輸入**：小美使用自己的 Bearer、UUID 3、暱稱小美以房碼加入，再嘗試同步。
- **觀測通道**：逐一記錄 join 與 sync 回應，每個請求後先讀 `members(roomId)`，再送下一個請求。
- **預期輸出**：加入遭 409 拒絕，同步 403 ROOM_FORBIDDEN；小美不在成員清單。
- **必須不變**：兩個原成員與座位。
- **預期 Red**：同步回 200 且回傳原席。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-28 落子於暫離門檻前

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

#### BE-29 落子於暫離門檻即時

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止五秒門檻仍確認落子。
- **前置條件**：Fixture「期限時序」；小華 t=4 同步。
- **輸入**：t=5，小華 UUID 8，原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_PAUSED，首讀仍只有第 1 手；小華再同步看到 paused 與原棋盤。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席最後在線各維持其請求前的值。
- **預期 Red**：門檻時存下第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-30 小明於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。 t=0 小華以 UUID 11 合法落第 2 手欄 2，使小明是下一手。
- **輸入**：t=30，小明原 Bearer，UUID 8、原 gameId、turnNumber=3、columnNumber=3。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原第 1、2 手分別在欄 1、2，先手、棋局 ID 及兩席不變；小明 t=0、小華 t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-31 小華於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_FINISHED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席最後在線各維持其請求前的值。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-32 小明於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席最後在線各維持其請求前的值。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-33 小華於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，原離席成功，小華席次已釋出；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原棋步、小明席次及小明最後在線 t=0 仍保留。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-34 小明於在線對手逾期裁定情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小明同步，不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。 快照保持原房、原身分、原棋局與棋步。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席最後在線各維持其請求前的值。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、US2-4

#### BE-35 小明於在線對手逾期裁定情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小明完整重送 UUID 7、第 1 手欄 1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席最後在線各維持其請求前的值。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-36 小明於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。 t=0 小華以 UUID 11 合法落第 2 手欄 2，使小明是下一手。
- **輸入**：t=30，小明原 Bearer，UUID 8、原 gameId、turnNumber=3、columnNumber=3。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：原第 1、2 手分別在欄 1、2，先手、棋局 ID 及兩席不變；小明 t=0、小華 t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-37 小華於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_PAUSED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席最後在線各維持其請求前的值。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### BE-38 小明於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席最後在線各維持其請求前的值。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-39 小華於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、離席成功；保存結果為 resignation，小明 ID。
- **必須不變**：原棋步、小明席次及小明最後在線 t=0 仍保留。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### BE-40 小明於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明同步，不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=paused、canAct=false、game.moveCount=1；保存結果為 in_progress，無勝方。 快照保持原房、原身分、原棋局與棋步。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席最後在線各維持其請求前的值。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-41 小華於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華同步，不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=finished、game.winnerMemberId=小華 ID，lastSeenAt=t=30；保存結果為 timeout，小華 ID。
- **必須不變**：小明最後在線 t=0、原棋步與座位。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-42 小明於另一席暫離情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明完整重送 UUID 7、第 1 手欄 1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=paused、canAct=false；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席最後在線各維持其請求前的值。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-43 正常對局的原席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中離席沒有保存認輸結果。
- **前置條件**：Fixture「期限時序」，t=1 從小明原憑證送操作。
- **輸入**：小明用原 Bearer、UUID 6 離開一次。
- **觀測通道**：離開回應後先讀 `savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：200；首次讀 result=resignation、勝方小華，小明已離席。
- **必須不變**：保留原棋步、小華席位及其最後在線。
- **預期 Red**：離開 200 但第一次查詢仍 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-44 已離席者重播原認輸收據

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止認輸重播再次改寫終局。
- **前置條件**：Fixture「期限時序」；t=1 依 BE-43 記下首次離開的 200、原收據與已保存棋局。
- **輸入**：小明以同 Bearer、同 UUID 6 重送離開。
- **觀測通道**：HTTP 回應後先讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：原 HTTP 200、原收據且 room=null。
- **必須不變**：仍為 resignation、小華勝；原棋步與有效席位仍相同。
- **預期 Red**：重播回新的收據或原終局改變。
- **需求依據**：FR-008、FR-016

#### BE-45 遲到回應仍依原期限勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止停機後第一次請求將已生效的勝負判成作廢。
- **前置條件**：Fixture「期限時序」；小華 t=26 同步，然後停機；t=56 用同一資料庫重啟。
- **輸入**：小明使用原憑證 t=56 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=finished，canAct=false，game.result=timeout，winnerMemberId=小華；首讀保存相同裁定。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；兩席最後在線各維持其請求前的值。
- **預期 Red**：回 void 或改寫小明在線時間。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-46 已裁定連四後離開不改判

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

#### BE-47 小華同步取得timeout、小華勝的裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步回傳與應有裁定不同的終局。
- **前置條件**：Fixture「期限時序」；只送案中請求。小華於 t=26 以原憑證同步，之後兩席皆不再同步。
- **輸入**：t=30 由小華用原 Bearer 同步，無 body。
- **觀測通道**：HTTP 回應及首讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：200，room.status=finished，快照與保存值均為 timeout、小華勝。
- **必須不變**：原棋步、原席與小明上次在線 t=0。
- **預期 Red**：收到仍在等待的快照，或首讀保存不同裁定。
- **需求依據**：FR-010、US2-4

#### BE-48 小明同步取得void、無勝方的裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步回傳與應有裁定不同的終局。
- **前置條件**：Fixture「期限時序」；只送案中請求。小華於 t=10 以原憑證同步，之後兩席皆不再同步。
- **輸入**：t=40 由小明用原 Bearer 同步，無 body。
- **觀測通道**：HTTP 回應及首讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：200，room.status=finished，快照與保存值均為 void、無勝方。到期身分 canAct=false。
- **必須不變**：原棋步、原席與小明上次在線 t=0。
- **預期 Red**：收到仍在等待的快照，或首讀保存不同裁定。
- **需求依據**：FR-010、US2-4

#### FE-08 隔離後從原頁返回並觀察逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原分頁重整、等待與終局
- **意圖**：防止原頁失去續局或合理終局。
- **前置條件**：Fixture「一手棋局」的兩個原頁；以「時間」把開局與第一手控制於 t=0，首次讀取確認兩席時間。
- **輸入**：
  1. 只隔離小明頁。小華 t=4 同步，於 t=5 交付其取得的暫停狀態並嘗試操作欄 2。
  2. 小華 t=24 同步；t=25 恢復小明連線並重整原頁，讓原身分同步於 t=25 完成。
  3. 小明 t=25 的同步完成後再次隔離該頁。小華 t=51 同步，t=55 取得逾時更新。
- **觀測通道**：兩個原頁畫面、欄按鈕、棋盤與同步回應；以小華各次指定同步送達時點、原席實際重整請求及對手頁更新定位關鍵順序。
- **預期輸出**：
  1. 小華頁顯示「等待重連」，欄 2 不可使用，已確認棋盤仍為一手。
  2. 小明恢復原座位；兩頁仍只有欄 1 底部原有的棋，輪到小華。
  3. 小華顯示自己獲勝及對手逾時，所有欄位停用。
- **必須不變**：棋局與座位的原身分、原第 1 手與手數。
- **預期 Red**：重整後從空盤開始，或在逾時前無法返回、到期後仍開放落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-09 認輸後對手頁停止落子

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

候選：發訊 POST 執行新發訊或原請求重播，GET 為唯讀清單。沒有查證可承擔發訊授權、提交、排序和收據的公開 Store／Service。排程、Store.assessRooms、成員同步或其他命令可能做同一房裁定；不能執行這個發訊。唯讀首取 savedGame、members，之後再比對 GET 清單；依 openapi.yaml 全域期限、sendMessage、listMessages 與 RoomSnapshot。

#### BE-49 訊息的字數與原文保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止按 UTF-16 長度錯誤拒絕合規 Unicode 碼位。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：各用獨立房，分別以同一原席發送 1、99、100 個「😀」，UUID 9。
- **觀測通道**：發訊回應（含快照的棋盤與回合），在 GET 或其他命令前首讀 `savedGame(roomId)`、`members(roomId)`；再由合格兩席讀訊息。
- **預期輸出**：均 200，messages 恰好一筆，原文與暱稱相等，sequenceNumber=1。
- **必須不變**：保存的原第 1 手欄 1、結果 in_progress、兩席 t=0 與快照小華的下一手維持。
- **預期 Red**：100 個 emoji 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、FR-015、US3-1

#### BE-50 拒絕MESSAGE_BLANK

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

#### BE-51 拒絕MESSAGE_TOO_LONG

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：在獨立的相同前提下，各以小明原 Bearer 與 UUID 10 發送 101 個「好」及 101 個「😀」。
- **觀測通道**：HTTP 回應；立即由原席 GET，讀 `savedGame(roomId)`。
- **預期輸出**：400，code 等於 MESSAGE_TOO_LONG。
- **必須不變**：只保留原本那一筆訊息、原棋步與結果。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-52 房外訪客無法讀取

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

#### BE-53 房外訪客無法發送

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

#### BE-54 並行重送訊息只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊重送多存一筆。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小華併行送 UUID 10、messageText=「收到」兩次。
- **觀測通道**：發訊回應（含快照的棋盤與回合），在 GET 或其他命令前首讀 `savedGame(roomId)`、`members(roomId)`；再由合格兩席讀訊息。
- **預期輸出**：兩次 200 且原 receipt 相等，清單依序為「你好」、「收到」，序號 1、2。
- **必須不變**：原棋局第 1 手欄 1、快照回合小華、結果 in_progress、兩席 t=0 保留。 第一筆為小明的「你好」。
- **預期 Red**：GET 讀到兩筆「收到」。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-55 兩個發訊者併行取得各自順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同房併行寫入共用同一訊息序號。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：小明以 UUID 9 送「你好」，小華以 UUID 10 併行送「收到」。
- **觀測通道**：發訊回應（含快照的棋盤與回合），在 GET 或其他命令前首讀 `savedGame(roomId)`、`members(roomId)`；再由合格兩席讀訊息。
- **預期輸出**：兩次 200，雙方清單相同，序號恰好依序為 1、2，每筆對應回應的正確發訊者與原文。
- **必須不變**：原棋局第 1 手欄 1、快照回合小華、結果 in_progress、兩席 t=0 保留。
- **預期 Red**：兩回應回報相同序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-56 重啟後原席原順序讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟遺失訊息或打亂同房順序。
- **前置條件**：Fixture「已有訊息」；小華 UUID 10 接著發「收到」。
- **輸入**：停止 HTTP 再用同一資料庫重啟，在 t=1 讓兩席同步，並用原身分讀取。
- **觀測通道**：重啟後，原席送第一個同步前先讀 `savedGame(roomId)` 和 `members(roomId)`，其後記錄兩份同步快照及只讀 GET 回應。
- **預期輸出**：各為 200，原房與原席 ID 相同，棋步及手數仍為第 1 手欄 1；按序讀到小明「你好」及小華「收到」。
- **必須不變**：已確認房、席位、棋步、結果及訊息順序。
- **預期 Red**：重啟後只剩一筆訊息。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-57 到期聊天：小明、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期原席的新聊天請求取得使用聊天室的權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：403 RECONNECT_EXPIRED；合格原席 GET 恰好只有原筆。
- **必須不變**：原第 1 手欄 1、原棋局、兩席保留，小明最後在線 t=0、小華 t=26。有權席保有原本序號 1 的小明「你好」。
- **預期 Red**：到期者取得訊息，或合格原席清單多了到期者的新訊息。
- **需求依據**：FR-012、FR-013、US3-2

#### BE-58 到期聊天：小華、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止仍有資格的原席發訊未提交。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：200，收據及合格原席 GET 有小華的新訊息「新訊息」，序號 2；原筆仍為序號 1。
- **必須不變**：原第 1 手欄 1、原棋局、兩席保留，小明最後在線 t=0、小華 t=26。有權席保有原本序號 1 的小明「你好」。
- **預期 Red**：HTTP 回成功收據，合格席只讀到一筆「你好」。
- **需求依據**：FR-012、FR-015、US3-1

#### BE-59 到期聊天：小明、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期原席的新聊天請求取得使用聊天室的權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：403 RECONNECT_EXPIRED；合格原席 GET 恰好只有原筆。
- **必須不變**：原第 1 手欄 1、原棋局、兩席保留，小明最後在線 t=0、小華 t=10。有權席保有原本序號 1 的小明「你好」。
- **預期 Red**：到期者取得訊息，或合格原席清單多了到期者的新訊息。
- **需求依據**：FR-012、FR-013、US3-2

#### BE-60 到期聊天：小華、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止仍有資格的原席發訊未提交。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：200，收據及合格原席 GET 有小華的新訊息「新訊息」，序號 2；原筆仍為序號 1。
- **必須不變**：原第 1 手欄 1、原棋局、兩席保留，小明最後在線 t=0、小華 t=10。有權席保有原本序號 1 的小明「你好」。
- **預期 Red**：HTTP 回成功收據，合格席只讀到一筆「你好」。
- **需求依據**：FR-012、FR-015、US3-1

#### BE-61 到期聊天：小明、對手在線、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期重播重新發訊或遺失原發訊收據。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：原 200、原收據逐欄相同（可含本人原筆）；room.canAct=false、room.messages=[]、room.status=finished。合格席只讀到原筆。
- **必須不變**：原第 1 手欄 1、原棋局、兩席保留，小明最後在線 t=0、小華 t=26。有權席保有原本序號 1 的小明「你好」。
- **預期 Red**：回應未保留原收據，或合格原席讀到兩筆「你好」。受限快照若含聊天室清單則遮蔽斷言失敗。
- **需求依據**：FR-010、FR-013、FR-016、US3-2

#### BE-62 到期聊天：小明、對手暫離、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期重播重新發訊或遺失原發訊收據。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：原 200、原收據逐欄相同（可含本人原筆）；room.canAct=false、room.messages=[]、room.status=paused。合格席只讀到原筆。
- **必須不變**：原第 1 手欄 1、原棋局、兩席保留，小明最後在線 t=0、小華 t=10。有權席保有原本序號 1 的小明「你好」。
- **預期 Red**：回應未保留原收據，或合格原席讀到兩筆「你好」。受限快照若含聊天室清單則遮蔽斷言失敗。
- **需求依據**：FR-010、FR-013、FR-016、US3-2

#### BE-63 到期聊天：小明、對手在線、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期原席的新聊天請求取得使用聊天室的權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 送 GET，不送 body。
- **觀測通道**：GET 前讀 `savedGame(roomId)` 及 `members(roomId)` 記錄入參時的基線；記錄 HTTP 回應，即時重讀相同唯讀 Store，再由小華 GET 原清單。
- **預期輸出**：小明 403 ROOM_FORBIDDEN，回應不含訊息；合格小華只讀到序號 1 小明「你好」。
- **必須不變**：兩席時間 t=0、t=26、原棋步與原訊息維持。棋局的保存結果中，能隔離其他寫入者的觀測窗須與 GET 前的基線相等。
- **預期 Red**：GET 回 200 並傳回「你好」。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-64 到期聊天：小明、對手暫離、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期原席的新聊天請求取得使用聊天室的權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 送 GET，不送 body。
- **觀測通道**：GET 前讀 `savedGame(roomId)` 及 `members(roomId)` 記錄入參時的基線；記錄 HTTP 回應，即時重讀相同唯讀 Store，再由小華 GET 原清單。
- **預期輸出**：小明 403 ROOM_FORBIDDEN，回應不含訊息；合格小華只讀到序號 1 小明「你好」。
- **必須不變**：兩席時間 t=0、t=10、原棋步與原訊息維持。棋局的保存結果中，能隔離其他寫入者的觀測窗須與 GET 前的基線相等。
- **預期 Red**：GET 回 200 並傳回「你好」。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-65 聊天命令保存時序：小明到期、小華 t=26、新發訊／小明

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止命令回應符合預期但留錯保存裁定。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：首次讀取為 timeout、小華勝。記錄 HTTP 回應與首讀保存值；只有能排除排程寫入或獨立證明寫入時序才歸因於發訊命令。
- **必須不變**：首讀兩席時間仍為 t=0、t=26，原棋步和席位維持。
- **預期 Red**：回應正確但首讀仍 in_progress。
- **需求依據**：FR-010

#### BE-66 聊天命令保存時序：小明到期、小華 t=26、新發訊／小華

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止命令回應符合預期但留錯保存裁定。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：首次讀取為 timeout、小華勝。記錄 HTTP 回應與首讀保存值；只有能排除排程寫入或獨立證明寫入時序才歸因於發訊命令。
- **必須不變**：首讀兩席時間仍為 t=0、t=26，原棋步和席位維持。
- **預期 Red**：回應正確但首讀仍 in_progress。
- **需求依據**：FR-010

#### BE-67 聊天命令保存時序：小明到期、小華 t=10、新發訊／小明

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止命令回應符合預期但留錯保存裁定。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：首次讀取為 in_progress、無勝方。記錄 HTTP 回應與首讀保存值；只有能排除排程寫入或獨立證明寫入時序才歸因於發訊命令。
- **必須不變**：首讀兩席時間仍為 t=0、t=10，原棋步和席位維持。
- **預期 Red**：回應正確但首讀已 timeout。
- **需求依據**：FR-010

#### BE-68 聊天命令保存時序：小明到期、小華 t=10、新發訊／小華

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止命令回應符合預期但留錯保存裁定。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：首次讀取為 in_progress、無勝方。記錄 HTTP 回應與首讀保存值；只有能排除排程寫入或獨立證明寫入時序才歸因於發訊命令。
- **必須不變**：首讀兩席時間仍為 t=0、t=10，原棋步和席位維持。
- **預期 Red**：回應正確但首讀已 timeout。
- **需求依據**：FR-010

#### BE-69 聊天命令保存時序：小明到期、小華 t=26、重播／小明

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止命令回應符合預期但留錯保存裁定。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：首次讀取為 timeout、小華勝。記錄 HTTP 回應與首讀保存值；只有能排除排程寫入或獨立證明寫入時序才歸因於發訊命令。
- **必須不變**：首讀兩席時間仍為 t=0、t=26，原棋步和席位維持。
- **預期 Red**：回應正確但首讀仍 in_progress。
- **需求依據**：FR-010

#### BE-70 聊天命令保存時序：小明到期、小華 t=10、重播／小明

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止命令回應符合預期但留錯保存裁定。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：首次讀取為 in_progress、無勝方。記錄 HTTP 回應與首讀保存值；只有能排除排程寫入或獨立證明寫入時序才歸因於發訊命令。
- **必須不變**：首讀兩席時間仍為 t=0、t=10，原棋步和席位維持。
- **預期 Red**：回應正確但首讀已 timeout。
- **需求依據**：FR-010

#### BE-71 尚未到期小華可唯讀聊天，前次在線 t=26

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合格席在另一席到期後失去讀取或被錯誤續期。
- **前置條件**：Fixture「已有訊息」；小華 t=26 同步，從此到首讀無其他頁輪詢。
- **輸入**：t=30 小華用原 Bearer GET 清單。
- **觀測通道**：請求前後讀 `savedGame(roomId)` 及 `members(roomId)`，並比較 GET 回應。
- **預期輸出**：200，messages 恰好為序號 1 小明「你好」。
- **必須不變**：兩席最後在線仍為 t=0 和 t=26。可排除排程時，前後已存棋局相同。
- **預期 Red**：合法 GET 被拒，或首次讀取發現小華在線更新為 t=30。
- **需求依據**：FR-010、FR-012

#### BE-72 尚未到期小華可唯讀聊天，前次在線 t=10

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合格席在另一席到期後失去讀取或被錯誤續期。
- **前置條件**：Fixture「已有訊息」；小華 t=10 同步，從此到首讀無其他頁輪詢。
- **輸入**：t=30 小華用原 Bearer GET 清單。
- **觀測通道**：請求前後讀 `savedGame(roomId)` 及 `members(roomId)`，並比較 GET 回應。
- **預期輸出**：200，messages 恰好為序號 1 小明「你好」。
- **必須不變**：兩席最後在線仍為 t=0 和 t=10。可排除排程時，前後已存棋局相同。
- **預期 Red**：合法 GET 被拒，或首次讀取發現小華在線更新為 t=30。
- **需求依據**：FR-010、FR-012

#### BE-73 到期同步只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期身分從同步讀取原聊天室。
- **前置條件**：Fixture「已有訊息」；小華 t=10 同步。
- **輸入**：t=30 小明用原憑證同步。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：200，status=paused、canAct=false、messages=[]，小華 GET 仍讀到「你好」。
- **必須不變**：原第 1 手欄 1、原棋局、兩席保留，小明最後在線 t=0、小華 t=10。有權席保有原本序號 1 的小明「你好」。
- **預期 Red**：小明快照包含原訊息或時間被續期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-74 到期同步的逾時快照遮蔽訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止到期者從受限快照看見已保存的聊天。
- **前置條件**：Fixture「已有訊息」；小華 t=26 同步，之後兩頁不輪詢。
- **輸入**：t=30 小明原 Bearer 同步，不送 body。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：200，快照 status=finished、canAct=false、messages=[]；小華只讀到原筆。
- **必須不變**：原兩席與棋步保留，兩席時間分別為 t=0 及 t=26。
- **預期 Red**：受限快照的 messages 含「你好」。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-75 到期落子重播的逾時快照遮蔽訊息

- **類型**：TDD Slice
- **介面／seam**：B2、B4／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期者從受限快照看見已保存的聊天。
- **前置條件**：Fixture「已有訊息」；小華 t=26 同步，之後兩頁不輪詢。
- **輸入**：t=30 小明原 Bearer 重播 UUID 7、原 gameId、turnNumber=1、columnNumber=1，保留原 HTTP 及收據比對。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：200，快照 status=finished、canAct=false、messages=[]；小華只讀到原筆。原狀態碼與原收據相同。
- **必須不變**：原兩席與棋步保留，兩席時間分別為 t=0 及 t=26。
- **預期 Red**：受限快照的 messages 含「你好」。
- **需求依據**：FR-010、FR-013、FR-016、US3-2

#### BE-76 到期落子重播的等待快照遮蔽訊息

- **類型**：TDD Slice
- **介面／seam**：B2、B4／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期者從受限快照看見已保存的聊天。
- **前置條件**：Fixture「已有訊息」；小華 t=10 同步，之後兩頁不輪詢。
- **輸入**：t=30 小明原 Bearer 重播 UUID 7、原 gameId、turnNumber=1、columnNumber=1，保留原 HTTP 及收據比對。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：200，快照 status=paused、canAct=false、messages=[]；小華只讀到原筆。原狀態碼與原收據相同。
- **必須不變**：原兩席與棋步保留，兩席時間分別為 t=0 及 t=10。
- **預期 Red**：受限快照的 messages 含「你好」。
- **需求依據**：FR-010、FR-013、FR-016、US3-2

#### BE-77 到期原操作重播 rooms，小華 t=26

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／`POST /api/online/rooms`
- **意圖**：防止到期原席重播建房時改變原操作結果。
- **前置條件**：Fixture「已有訊息」；原操作留存 HTTP 狀態與收據，小華 t=26 同步後無其他頁輪詢。
- **輸入**：t=30 用小明原 Bearer，UUID 1、nickname=小明，重送本人原成功請求。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：原 201 與原收據，原房快照 status=finished、保存 timeout 小華勝，canAct=false、messages=[]。
- **必須不變**：同一房、原兩席、原棋局及第 1 手維持；首讀小明 t=0、小華 t=26；合格小華 GET 只讀到序號 1 小明「你好」。
- **預期 Red**：重播建房回傳不同房、席位或棋局的收據，或出現完整聊天清單。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-78 到期原操作重播 join，小華 t=26

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／`POST /api/online/rooms/join`
- **意圖**：防止到期原席重播加入時改變原操作結果。
- **前置條件**：Fixture「小明加入後的一手及聊天」；小華於 t=26 以原 Bearer 同步，其後無其他頁輪詢。
- **輸入**：t=30 用小明原 Bearer，UUID 2、nickname=小明、原 code，重送本人原成功請求。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：原 201 與原收據，原房快照 status=finished、保存 timeout 小華勝，canAct=false、messages=[]。
- **必須不變**：同一房、原兩席、原棋局及第 1 手維持；首讀小明 t=0、小華 t=26；合格小華 GET 只讀到序號 1 小明「你好」。
- **預期 Red**：重播加入回傳不同房、席位或棋局的收據，或出現完整聊天清單。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-79 到期原操作重播 ready，小華 t=26

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止到期原席重播準備時改變原操作結果。
- **前置條件**：Fixture「已有訊息」；原操作留存 HTTP 狀態與收據，小華 t=26 同步後無其他頁輪詢。
- **輸入**：t=30 用小明原 Bearer，UUID 4、原 roomId，重送本人原成功請求。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：原 200 與原收據，原房快照 status=finished、保存 timeout 小華勝，canAct=false、messages=[]。
- **必須不變**：同一房、原兩席、原棋局及第 1 手維持；首讀小明 t=0、小華 t=26；合格小華 GET 只讀到序號 1 小明「你好」。
- **預期 Red**：重播準備回傳不同房、席位或棋局的收據，或出現完整聊天清單。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-80 到期原操作重播 rooms，小華 t=10

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／`POST /api/online/rooms`
- **意圖**：防止到期原席重播建房時改變原操作結果。
- **前置條件**：Fixture「已有訊息」；原操作留存 HTTP 狀態與收據，小華 t=10 同步後無其他頁輪詢。
- **輸入**：t=30 用小明原 Bearer，UUID 1、nickname=小明，重送本人原成功請求。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：原 201 與原收據，原房快照 status=paused、保存 in_progress 無勝方，canAct=false、messages=[]。
- **必須不變**：同一房、原兩席、原棋局及第 1 手維持；首讀小明 t=0、小華 t=10；合格小華 GET 只讀到序號 1 小明「你好」。
- **預期 Red**：重播建房回傳不同房、席位或棋局的收據，或出現完整聊天清單。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-81 到期原操作重播 join，小華 t=10

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／`POST /api/online/rooms/join`
- **意圖**：防止到期原席重播加入時改變原操作結果。
- **前置條件**：Fixture「小明加入後的一手及聊天」；小華於 t=10 以原 Bearer 同步，其後無其他頁輪詢。
- **輸入**：t=30 用小明原 Bearer，UUID 2、nickname=小明、原 code，重送本人原成功請求。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：原 201 與原收據，原房快照 status=paused、保存 in_progress 無勝方，canAct=false、messages=[]。
- **必須不變**：同一房、原兩席、原棋局及第 1 手維持；首讀小明 t=0、小華 t=10；合格小華 GET 只讀到序號 1 小明「你好」。
- **預期 Red**：重播加入回傳不同房、席位或棋局的收據，或出現完整聊天清單。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-82 到期原操作重播 ready，小華 t=10

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止到期原席重播準備時改變原操作結果。
- **前置條件**：Fixture「已有訊息」；原操作留存 HTTP 狀態與收據，小華 t=10 同步後無其他頁輪詢。
- **輸入**：t=30 用小明原 Bearer，UUID 4、原 roomId，重送本人原成功請求。
- **觀測通道**：回應後先讀 `savedGame(roomId)` 與 `members(roomId)`，其後才由仍具資格的原席 GET 訊息。
- **預期輸出**：原 200 與原收據，原房快照 status=paused、保存 in_progress 無勝方，canAct=false、messages=[]。
- **必須不變**：同一房、原兩席、原棋局及第 1 手維持；首讀小明 t=0、小華 t=10；合格小華 GET 只讀到序號 1 小明「你好」。
- **預期 Red**：重播準備回傳不同房、席位或棋局的收據，或出現完整聊天清單。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-83 重啟後仍合格的原席讀回已確認終局與聊天

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／同步及 GET messages
- **意圖**：防止服務重啟遺失原終局房的已確認資料。
- **前置條件**：Fixture「已有訊息」；t=0 由小華 UUID 10 發「收到」，再延續欄 2、1、2、1、2、1，以每手新 UUID 下成七手直連四。
- **輸入**：停止 HTTP 並以原資料庫重啟，t=1 由小明用原 Bearer 同步，再 GET 清單。
- **觀測通道**：同步前先讀 `savedGame(roomId)`；再讀原席快照及 GET 清單。
- **預期輸出**：保存與快照均為原 7 手、connect_four、小明勝；清單為小明「你好」後接小華「收到」。
- **必須不變**：原房、兩席、棋局 ID、棋步順序、勝方及聊天順序。
- **預期 Red**：首讀已有終局卻返回空盤，或已確認聊天遺失。
- **需求依據**：FR-006、FR-011、FR-012、FR-015

#### FE-10 兩席通訊、原頁重整與房外隔離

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

#### FE-11 標記字串只以純文字顯示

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

#### FE-12 聊天顯示「請輸入訊息」

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止無效草稿未得到可理解的拒絕提示。
- **前置條件**：Fixture「一手棋局」的兩個原頁；小明先送「你好」，等兩頁顯示。
- **輸入**：小華輸入兩個 ASCII 空格，操作聊天送出控制。
- **觀測通道**：小華輸入區、草稿與雙頁清單。
- **預期輸出**：顯示「請輸入訊息」，沒有新增訊息。
- **必須不變**：原草稿仍在小華輸入區，原訊息與順序保留。
- **預期 Red**：無錯誤提示，或原草稿或訊息遺失。
- **需求依據**：FR-013、US3-2

#### FE-13 聊天顯示「訊息最多 100 字」

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止無效草稿未得到可理解的拒絕提示。
- **前置條件**：Fixture「一手棋局」的兩個原頁；小明先送「你好」，等兩頁顯示。
- **輸入**：小華輸入101 個「好」，操作聊天送出控制。
- **觀測通道**：小華輸入區、草稿與雙頁清單。
- **預期輸出**：顯示「訊息最多 100 字」，沒有新增訊息。
- **必須不變**：原草稿仍在小華輸入區，原訊息與順序保留。
- **預期 Red**：無錯誤提示，或原草稿或訊息遺失。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 對手在 2 秒內看到已確認的一手及新回合 | Acceptance Journey 斷言 | FE-01 | 單一時間上限，可直接判定。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-04、BE-09、FE-06、FE-07 |
| FR-003 | US1 | BE-06、BE-07、FE-01 |
| FR-004 | US1 | BE-10、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、BE-18、BE-25、DB-06、DB-07、BE-28、BE-29、BE-30、BE-31、BE-36 |
| FR-006 | US1、US3 | BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、FE-01、BE-83 |
| FR-007 | US1 | BE-08、BE-09、FE-07 |
| FR-008 | US2 | DB-11、DB-17、BE-33、BE-39、BE-43、BE-44、BE-46、FE-09 |
| FR-009 | US2 | DB-06、DB-07、BE-28、BE-29、BE-37、FE-08 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、DB-23、BE-26、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-45、BE-46、BE-47、BE-48、FE-08、BE-61、BE-62、BE-63、BE-64、BE-65、BE-66、BE-67、BE-68、BE-69、BE-70、BE-71、BE-72、BE-73、BE-74、BE-75、BE-76、BE-77、BE-78、BE-79、BE-80、BE-81、BE-82 |
| FR-011 | US2、US3 | DB-03、BE-26、BE-27、BE-45、FE-08、BE-56、BE-83 |
| FR-012 | US3 | BE-49、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、BE-71、BE-72、BE-83、FE-10 |
| FR-013 | US3 | BE-49、BE-50、BE-51、BE-52、BE-53、BE-57、BE-59、BE-61、BE-62、BE-63、BE-64、BE-73、BE-74、BE-75、BE-76、BE-77、BE-78、BE-79、BE-80、BE-81、BE-82、FE-10、FE-12、FE-13 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-04、BE-26、BE-45、FE-08、BE-49、BE-54、BE-55、BE-56、BE-58、BE-60、BE-83、FE-10 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-07、BE-12、BE-13、DB-13、DB-20、BE-27、BE-32、BE-35、BE-38、BE-42、BE-43、BE-44、BE-46、BE-54、BE-55、BE-61、BE-62、BE-75、BE-76、BE-77、BE-78、BE-79、BE-80、BE-81、BE-82 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-12 |
| SC-004 | US2、US3 | BE-26、BE-56 |
| SC-005 | US3 | BE-52、BE-53、FE-10 |

只有後端案例涵蓋的權限、併行、重播及儲存斷言需要精確請求與首次唯讀結果，瀏覽器控制不提供資料來源歸因。FR-017、FR-018 與 NFR-001 只由前端量測或驗證，API 不含原模式的介面、樣式或畫面出現時間。

## 風險與未涵蓋

- HTTP 參考流程啟動 online profile。排程可能在目標回應前至首讀間保存裁定；停掉其他頁與控 Clock 仍不足以隔離排程。HTTP 保護傳輸、授權、回應及已觀測保存值；歸因依相應 Store 隔離案能證實的效果。發訊、GET 與建房／加入／準備的到期重播缺少完整等價邊界或隔離證據，尚無法歸因其裁定提交時點；GET 首讀若已是 timeout，需取得獨立證據區分排程與 GET。
- Store 命令宣告及連線能力支持規劃直接測試；其各分支的授權、例外／收據對外形狀和交易尚待實測。Store 提交斷言限於有公開讀取的棋步、終局、勝方、有效席位與時間。HTTP 完整回應與 Store 命令各以其公開結果證明。
- 唯讀 Store 摘錄未提供 room.status、revision、已離席者的最後在線、全房索引或完整收據讀取；相應 HTTP 快照或原收據能驗對外結果，暫離／GET 潛在房狀態寫入、離席者已無法讀取的時間，以及全域是否有不可見孤立資料尚無直接證據。
- 測試服務、Clock 接線與前端測試命令依 plan.md、research.md 規劃。現有前端 package.json 摘錄尚未宣告 test:e2e；實際應用與排程控制未驗證。
- 交易失敗中斷、回應遺失後的恢復只透過相同操作重送、併行與資料恢復觀察。缺少可確定位置的公開故障注入；特定半途失敗的回滾尚未證明。
- 同機、人機保留模式按可查證的落子與輪替驗證，研究未提供電腦策略規格。
- 畫面識別器、聊天送出按鈕文字、連線競態下錯誤優先序未列合約。使用可見行為與適用代碼集合。
