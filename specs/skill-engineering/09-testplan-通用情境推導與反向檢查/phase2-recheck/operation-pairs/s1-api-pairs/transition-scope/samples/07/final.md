# Test Plan: 四子棋線上雙人對戰

**Spec**: specs/001-connect-four-online/spec.md  
**Plan**: specs/001-connect-four-online/plan.md

## 測試範疇

- **規劃依據**：spec.md、plan.md、research.md、techstack.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md 與 research.md 引用的專案參考宣告。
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
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2、US3 | 後端 |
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
- **識別**：小明、小華、小美持各自高熵 Bearer。Store 使用原 Bearer 雜湊及請求摘要。UUID n 指有效固定值 `40000000-0000-4000-8000-0000000000nn`，nn 為十進位兩位的 n；多手棋使用每手不同 UUID（100 起，用末十二位表示）；房、棋局、會員 ID 取自成功回應或 Store 建立時的識別值。
- **時間**：邊界案例 t=0 固定 2026-12-13T00:00:00Z，t 為相對秒，微秒依 D3。開局後兩席在 t=0 各同步一次以建立共同基線。無關時間的後端案例維持 t=0。research.md §3–4 證實參考環境可控制 Clock、跨 HTTP 重啟與注入資料連線。HTTP 排程的實際啟用及停用能力未經驗證。獨立 Store 只與該案的 MySQL 連線，沒有 HTTP、定時評估及其他使用者。期限案例的唯一目標操作前保存唯讀基線，操作後首讀再與回應相互核對；期間不插入會寫入的請求。
- **先手**：受控先手預設小明，準備與鏡像案例採指定的合法先手。參考環境固定第一席，第二席的可控分支在相應案例建成後使用；純 Store 的建局可明確指定已加席的先手。紅黃席與原會員 ID 取自建房、入房回應。
- **雙頁**：測試用 Chromium 的兩個獨立瀏覽器情境，以原頁重整保留原席。瀏覽器連正式測試 HTTP 與獨立資料庫，測試前後端埠採 research.md §2 的 5194、8194。候選服務與畫面尚待開發。
- **同步量測**：兩頁連線並在前景，在同一主機、不加網路延遲、使用實際時鐘與前景每秒同步。以共用單調時基從小明落子成功確認到小華畫面出現新棋及回合記錄一次時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| Store 小明房 | PLAN01、小明原席 | 依 DB-01 對公開 Store 以 PLAN01 及小明身分建房。 | US1 DB-01 之後 |
| 小明房 | 小明獨占等候房 | 小明 UUID 1、nickname=小明，POST /api/online/rooms；保存回傳 ID 與房碼。 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華未準備 | 在「小明房」用 UUID 2、nickname=小華、原 code，POST /api/online/rooms/join。 | US1 BE-03 之後 |
| 空盤對局 | 雙席、空棋盤、小明先手 | 在「雙席等候」分別以 UUID 4、5 POST /api/online/rooms/{roomId}/ready。 | US1 BE-07 之後 |
| 一手棋局 | 欄 1 底格小明棋，輪到小華 | 在「空盤對局」用 UUID 7、原 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves；畫面案可用「線上雙人」建房、加入、雙方準備，小明按欄 1。 | HTTP 自 US1 BE-10；雙頁自 US1 FE-01，均於該案之後 |
| 雙頁空盤 | 小明與小華原頁顯示同房空盤，小明先手 | 依 FE-01 步驟 1–3，以小明建房、小華加入並兩席準備；保留原頁。 | US1 FE-01 之後 |
| 七手終局 | 小明直連四獲勝 | 在「空盤對局」以新操作 UUID 依序交替下 1,2,1,2,1,2,1，從首手起手數遞增。 | US1 BE-18 之後 |
| Store 一手棋局 | 雙席最後在線 t=0，原局第 1 手欄 1 | 從「Store 小明房」按 DB-02 加小華黃席、建局、存第 1 手。選小明先手，須小明為下一手的案例改選小華先手。依 members 確認兩席時間。 | US1 DB-02 之後 |
| 期限時序 | HTTP 已確認一手，兩席 t=0 | 「一手棋局」建妥後，從兩個原 Bearer 於 t=0 各執行一次 POST /api/online/rooms/{roomId}/sync，核對兩席 t=0。 | US2 BE-25 之後；BE-25 自行建立同步前提 |
| 小明下一手的期限時序 | 小華先落欄 1，輪到小明，兩席 t=0 | 依 BE-07 選小華為先手；小華按 BE-10 同樣的合法第 1 手欄 1 請求落子後，於 t=0 兩席各同步一次。 | US2 BE-25 之後 |
| 期限對手在線 | 以案中指定的一手棋局為起點，小明 t=0、小華 t=26 | 僅小華用原身分同步於 t=26；之後暫停其他測試請求至案中目標操作。Store 首個同步案從「Store 一手棋局」建立自己的前提。 | Store 自 US2 DB-03、HTTP 自 US2 BE-25 之後 |
| 期限對手暫離 | 以案中指定的一手棋局為起點，小明 t=0、小華 t=10 | 僅小華用原身分同步於 t=10；之後暫停其他測試請求至案中目標操作。 | Store 自 US2 DB-03、HTTP 自 US2 BE-25 之後 |
| 已有訊息 | 一手棋局及小明「你好」一筆 | 在「一手棋局」以小明 UUID 9、messageText=你好 POST /api/online/rooms/{roomId}/messages，保留原 receipt。 | US3 BE-45 之後 |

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
- **必須不變**：失敗目標仍只有原席；成功目標仍包含原房主。
- **預期 Red**：兩次 201，兩房都新增小華。
- **需求依據**：FR-016

#### BE-06 首席準備後仍等候

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／POST /api/online/rooms/{roomId}/ready、members、savedGame
- **意圖**：防止只有一席準備便開局。
- **前置條件**：Fixture「雙席等候」。
- **輸入**：小明原 Bearer、UUID 4 準備。
- **觀測通道**：回應後立即讀 members 與 savedGame，再允許第二席操作。
- **預期輸出**：200，room.status=waiting、game=null；僅小明 ready=true，savedGame 無棋局。
- **必須不變**：小華 ready=false，原房與兩席維持。
- **預期 Red**：第一席確認時已有 game 或小華也被設為 ready。
- **需求依據**：FR-003、US1-3

#### BE-07 雙席準備只建立一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止同時與重複準備建立多局。
- **前置條件**：Fixture「雙席等候」。
- **輸入**：小明 UUID 4、小華 UUID 5 重疊送準備。兩回應後小華以同 UUID 重送，再以 UUID 11 準備。獨立資料以可控先手各驗小明、小華。
- **觀測通道**：四次回應及重播前後的 savedGame、members。
- **預期輸出**：四次皆 200，原 UUID 5 的兩份 receipt 相等。已開局的所有快照與 savedGame 為同一 gameId、同一受控先手，42 格空、moveCount=0。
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
- **觀測通道**：離開回應後先讀 members(roomId)，再嘗試加入與觀察回應。
- **預期輸出**：離開 200，首讀無有效席；舊碼加入 404 ROOM_NOT_FOUND。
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
- **必須不變**：原 gameId、先手、按手數排列的完整棋步、既有結果及勝方，均等於操作前的 savedGame／moves。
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
- **必須不變**：原 gameId、先手、按手數排列的完整棋步、既有結果及勝方，均等於操作前的 savedGame／moves。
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
- **必須不變**：原 gameId、先手、按手數排列的完整棋步、既有結果及勝方，均等於操作前的 savedGame／moves。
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
- **必須不變**：原 gameId、先手、按手數排列的完整棋步、既有結果及勝方，均等於操作前的 savedGame／moves。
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
- **必須不變**：原 gameId、先手、按手數排列的完整棋步、既有結果及勝方，均等於操作前的 savedGame／moves。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-18 直連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「直連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,1,2,1,2,1。
- **觀測通道**：每手 HTTP 回應；下一手前立即讀 savedGame／moves。
- **預期輸出**：第 7 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=7，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 所有非末手均回 200 且 in_progress，沒有勝方；每手棋盤逐格等於依欄序掉落的結果，已存棋步為輸入欄序的前綴，先手不變。
- **必須不變**：同一棋局、先手及第 6 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-19 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「橫連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,1,2,2,3,3,4。
- **觀測通道**：每手 HTTP 回應；下一手前立即讀 savedGame／moves。
- **預期輸出**：第 7 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=7，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 所有非末手均回 200 且 in_progress，沒有勝方；每手棋盤逐格等於依欄序掉落的結果，已存棋步為輸入欄序的前綴，先手不變。
- **必須不變**：同一棋局、先手及第 6 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-20 左低右高斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「左低右高斜連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,2,3,5,3,3,4,5,4,6,4,4。
- **觀測通道**：每手 HTTP 回應；下一手前立即讀 savedGame／moves。
- **預期輸出**：第 13 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=13，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 所有非末手均回 200 且 in_progress，沒有勝方；每手棋盤逐格等於依欄序掉落的結果，已存棋步為輸入欄序的前綴，先手不變。
- **必須不變**：同一棋局、先手及第 12 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-21 左高右低斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「左高右低斜連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 7,6,6,5,3,5,5,4,3,4,2,4,4。
- **觀測通道**：每手 HTTP 回應；下一手前立即讀 savedGame／moves。
- **預期輸出**：第 13 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=13，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 所有非末手均回 200 且 in_progress，沒有勝方；每手棋盤逐格等於依欄序掉落的結果，已存棋步為輸入欄序的前綴，先手不變。
- **必須不變**：同一棋局、先手及第 12 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-22 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「滿盤無連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 7,4,7,6,1,7,6,7,4,3,2,4,5,7,7,2,4,4,2,5,4,2,6,1,2,1,2,5,3,6,3,5,3,6,1,3,5,1,1,3,5,6。
- **觀測通道**：每手 HTTP 回應；下一手前立即讀 savedGame／moves。
- **預期輸出**：第 42 手回 200，room.status=finished，game.result=draw，winnerMemberId=null、moveCount=42，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 所有非末手均回 200 且 in_progress，沒有勝方；每手棋盤逐格等於依欄序掉落的結果，已存棋步為輸入欄序的前綴，先手不變。
- **必須不變**：同一棋局、先手及第 41 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-23 末格連四優先

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「末格連四優先」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 6,4,2,2,3,3,6,6,7,2,6,4,6,5,7,6,7,4,3,3,3,1,4,7,1,1,3,7,7,4,2,4,2,2,1,1,5,5,5,1,5,5。
- **觀測通道**：每手 HTTP 回應；下一手前立即讀 savedGame／moves。
- **預期輸出**：第 42 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小華 ID、moveCount=42，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 所有非末手均回 200 且 in_progress，沒有勝方；每手棋盤逐格等於依欄序掉落的結果，已存棋步為輸入欄序的前綴，先手不變。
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
- **必須不變**：原 gameId、先手、按手數排列的完整棋步、既有結果及勝方，均等於操作前的 savedGame／moves。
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
  5. 各次確認兩頁棋盤與手數相同，進行中只有當前玩家頁能落子；終局兩頁均顯示「小明獲勝」、7 手、小明在欄 1 底四格，且全部欄位停用。
- **必須不變**：原房碼及雙方座位持續一致，以兩頁所見比對。
- **預期 Red**：小華看到不同盤面、未及時換手，或任一頁第七手後仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到低版本不能回退

- **類型**：TDD Slice
- **介面／seam**：F2／同房同步與棋盤
- **意圖**：防止舊同步回應把新棋步消掉。
- **前置條件**：Fixture「雙頁空盤」；保存小華頁同房手數 0 的同步回應，延後交付。
- **輸入**：小明按欄 1。讓小華頁先交付顯示手數 1 的較高 revision 回應，確認畫面後再交付被延後的版本；交付後首讀之前延後其他更新。
- **觀測通道**：核對兩個同房同步回應的 revision 及實際交付順序；舊回應交付後、下一次更新前讀小華頁棋盤、手數、回合文字及按鈕。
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
- **必須不變**：電腦走棋時，已保存的玩家棋位置不變。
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

#### FE-07 失效房碼提示

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人、加入房間
- **意圖**：防止加入失效房碼時未顯示拒絕原因。
- **前置條件**：Fixture「小明房」；依 BE-09 的公開離房流程關閉房間，保留原房碼供另一頁輸入。
- **輸入**：小美頁填暱稱小美及原房碼，按「加入房間」。
- **觀測通道**：小美頁表單與房間畫面。
- **預期輸出**：顯示「找不到房間，或房碼已失效」，且留在入房表單。
- **必須不變**：小美原頁仍使用自己的獨立身分。
- **預期 Red**：進入等候房或無失效提示。
- **需求依據**：FR-002、FR-007、US1-2

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁重整、等待重連提示、離開確認 | F3 | 正確顯示原座位或終局並鎖盤 | 誰寫入裁定 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 真憑證、回應形狀、返回、終局 | 排程可能先寫入相同結果 |
| OnlineRoomStore.assessRooms、members、savedGame | D2、D3 | 以單獨時鐘觸發的延期裁定及已提交資料 | Controller 接線、排程實際啟用 |
| OnlineRoomStore.play、leave、sync | D2、D3 | 相同業務角色、入參及時點下，用原憑證雜湊執行單一命令並首讀 MySQL；research.md §3–4 的 Connections 可獨立運作 | HTTP Bearer 解析、接線、碼值、快照遮蔽和真排程；保留 BE-29 至 BE-44 及 FE-08/08 |
| OnlineRoomService.play、leave、sync；OnlineRoom.play、resign、finish、evaluate、checkIn | B2、B3 | Service 具有授權入參，領域入口可隔離規則與時間 | Service 無已證實的獨立接線或排程控制；領域入口無會員驗證、收據與已提交狀態 |

在 t=30 對手在線的分支，排程和後續受影響命令都可能先寫 timeout；t=30 對手暫離時，背景評估只會保持等待，能返回的小華同期同步才會使其勝出。逾期或合法角色的 play、leave 及重播各走不同路徑。以下 Store 命令分案維持各自角色和資格，先讀基線、再做唯一目標操作，後續只讀。assessRooms 無發起者或操作收據，限用於評估案例。members、savedGame、moves 只能首讀；底層加席／棋步不執行目標操作。HTTP 與畫面續驗實際授權、傳輸及可見結果。

#### DB-03 依歷史在線狀態完成延後評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止遲到的評估以當下雙方皆過期覆蓋原已生效的勝負。
- **前置條件**：Fixture「Store 一手棋局」；t=26 以小華雜湊及該時鐘執行 Store.sync，從 members 核對 t=0、t=26，savedGame 為 in_progress。全案不啟動 HTTP。
- **輸入**：把 Clock 直接移到 t=56，執行一次 `assessRooms(Clock)`。
- **觀測通道**：首讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：result=timeout，winner 等於小華 ID。
- **必須不變**：棋步及最後在線小明 t=0、小華 t=26。
- **預期 Red**：讀到 void 且無勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-04 首席到期且對手暫離時維持等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`
- **意圖**：防止第一席到期時把暫離對手提前判勝。
- **前置條件**：Fixture「Store 一手棋局」與「期限對手暫離」，使用獨立 Store。
- **輸入**：t=30 執行一次 assessRooms(Clock)。
- **觀測通道**：每次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：t=30 result=in_progress，winner 為空。
- **必須不變**：棋步及兩席最後在線 t=0、t=10。
- **預期 Red**：首次讀已是 timeout 或 void。
- **需求依據**：FR-010、US2-4

#### DB-05 兩席均到期才保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、savedGame、members
- **意圖**：防止兩席均到期仍留下進行中棋局。
- **前置條件**：Fixture「Store 一手棋局」及「期限對手暫離」；按 DB-04 在 t=30 評估並讀到 in_progress。
- **輸入**：雙方均不返回；t=40 再調用一次 assessRooms(Clock)。
- **觀測通道**：評估完成後、任何後續命令前，以獨立連線上的公開查詢取得 savedGame(roomId) 與 members(roomId)。
- **預期輸出**：result=void 且 winner 為空。
- **必須不變**：原 gameId、先手、第 1 手欄 1 和未離席者的會員 ID、座位及最後在線。
- **預期 Red**：首讀仍 in_progress 或有勝方。
- **需求依據**：FR-010、US2-4

#### DB-06 小明獨立 play 對應 BE-29

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止已到期的當前行棋者請求漏存逾時裁定。
- **前置條件**：Fixture「Store 一手棋局」與「期限對手在線」。小華先手並已下欄 1，輪到小明。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=26。
- **輸入**：小明以原憑證雜湊與原 roomId、原 gameId、UUID 8、該請求的摘要、第 2 手欄 2、Instant t=30調用 play 一次。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：拒絕新棋步；timeout、小華勝。
- **必須不變**：原 gameId、先手、第 1 手欄 1 和未離席者的會員 ID、座位及最後在線。
- **預期 Red**：首讀仍 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-07 小華獨立 play 對應 BE-30

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止仍在線的當前行棋者請求漏存逾時裁定。
- **前置條件**：Fixture「Store 一手棋局」與「期限對手在線」。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=26。
- **輸入**：小華以原憑證雜湊與原 roomId、原 gameId、UUID 8、該請求的摘要、第 2 手欄 2、Instant t=30調用 play 一次。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：拒絕新棋步；timeout、小華勝。
- **必須不變**：原 gameId、先手、第 1 手欄 1 和未離席者的會員 ID、座位及最後在線。
- **預期 Red**：首讀仍 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-08 小明獨立 play 對應 BE-35

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止已到期的當前行棋者在等待分支改寫本局。
- **前置條件**：Fixture「Store 一手棋局」與「期限對手暫離」。小華先手並已下欄 1，輪到小明。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=10。
- **輸入**：小明以原憑證雜湊與原 roomId、原 gameId、UUID 8、該請求的摘要、第 2 手欄 2、Instant t=30調用 play 一次。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：到期原席被拒；in_progress，無勝方。
- **必須不變**：原 gameId、先手、第 1 手欄 1 和未離席者的會員 ID、座位及最後在線。
- **預期 Red**：增加第 2 手或產生終局。
- **需求依據**：FR-010、US2-4

#### DB-09 小華獨立 play 對應 BE-36

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止在期限內但仍暫離的當前行棋者誤跳過等待。
- **前置條件**：Fixture「Store 一手棋局」與「期限對手暫離」。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=10。
- **輸入**：小華以原憑證雜湊與原 roomId、原 gameId、UUID 8、該請求的摘要、第 2 手欄 2、Instant t=30調用 play 一次。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：暫停拒絕；in_progress，無勝方。
- **必須不變**：原 gameId、先手、第 1 手欄 1 和未離席者的會員 ID、座位及最後在線。
- **預期 Red**：增加第 2 手或產生終局。
- **需求依據**：FR-010、US2-4

#### DB-10 小明獨立 leave 對應 BE-31

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止到期者離開被拒時漏存應有終局。
- **前置條件**：Fixture「Store 一手棋局」與「期限對手在線」。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=26。
- **輸入**：小明以原憑證雜湊與原 roomId、UUID 6、該請求的摘要及 t=30 的 Clock調用 leave 一次。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：到期者被拒；兩席保留；timeout、小華勝。
- **必須不變**：原 gameId、先手、第 1 手欄 1 和未離席者的會員 ID、座位及最後在線。
- **預期 Red**：首讀仍 in_progress 或小明席位消失。
- **需求依據**：FR-010、US2-4

#### DB-11 小華獨立 leave 對應 BE-32

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離席先於逾時資格判定而改變勝方。
- **前置條件**：Fixture「Store 一手棋局」與「期限對手在線」。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=26。
- **輸入**：小華以原憑證雜湊與原 roomId、UUID 6、該請求的摘要及 t=30 的 Clock調用 leave 一次。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：離房成功，小華已不在有效席位；timeout、小華勝。
- **必須不變**：小明仍保留原席、最後在線 t=0；第 1 手欄 1、先手及原 gameId 保留。members 只讀有效席。
- **預期 Red**：離席後讀到 resignation、小明勝或仍 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-12 小明獨立 leave 對應 BE-37

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止到期者離房誤釋位或改判等待。
- **前置條件**：Fixture「Store 一手棋局」與「期限對手暫離」。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=10。
- **輸入**：小明以原憑證雜湊與原 roomId、UUID 6、該請求的摘要及 t=30 的 Clock調用 leave 一次。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：到期者被拒；兩席保留；in_progress，無勝方。
- **必須不變**：原 gameId、先手、第 1 手欄 1 和未離席者的會員 ID、座位及最後在線。
- **預期 Red**：小明席位消失或出現終局。
- **需求依據**：FR-010、US2-4

#### DB-13 小明獨立 sync 對應 BE-33

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止到期同步只產出快照而漏存應有終局。
- **前置條件**：Fixture「Store 一手棋局」與「期限對手在線」。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=26。
- **輸入**：小明以原憑證雜湊與原 roomId 與 t=30 的 Clock調用 sync 一次。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：原席可讀 finished，已保存 timeout、小華勝。
- **必須不變**：原 gameId、先手、第 1 手欄 1 和未離席者的會員 ID、座位及最後在線。
- **預期 Red**：首讀仍 in_progress 或小明時間變為 t=30。
- **需求依據**：FR-010、US2-4

#### DB-14 小明獨立 sync 對應 BE-39

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止到期同步把等待中的過期身分當返回。
- **前置條件**：Fixture「Store 一手棋局」與「期限對手暫離」。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=10。
- **輸入**：小明以原憑證雜湊與原 roomId 與 t=30 的 Clock調用 sync 一次。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：原席可讀 paused；保存 in_progress，無勝方。
- **必須不變**：原 gameId、先手、第 1 手欄 1 和未離席者的會員 ID、座位及最後在線。
- **預期 Red**：回傳 playing 或小明時間變為 t=30。
- **需求依據**：FR-010、US2-4

#### DB-15 小華獨立 sync 對應 BE-40

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止合格返回只續期而未完成裁定。
- **前置條件**：Fixture「Store 一手棋局」與「期限對手暫離」。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=10。
- **輸入**：小華用原雜湊、roomId 和 Clock 執行 sync。各用獨立房，第一組 t=30 直接返回；第二組先於 t=30 由 assessRooms 確立等待，首讀 in_progress，t=31 以小華原席返回。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：小華時間為目標同步時刻，回傳 finished；保存 timeout、小華勝。
- **必須不變**：小明 t=0、原棋步、棋局及兩席身分。
- **預期 Red**：小華已續期，但首讀仍 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-16 小明獨立 sync 對應 BE-43

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止晚執行的同步把歷史勝負判為作廢。
- **前置條件**：Fixture「Store 一手棋局」與「期限對手在線」。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=26。
- **輸入**：小明以原憑證雜湊與原 roomId 與 t=56 的 Clock調用 sync 一次。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：原席可讀 finished，已保存 timeout、小華勝。
- **必須不變**：原 gameId、先手、第 1 手欄 1 和未離席者的會員 ID、座位及最後在線。
- **預期 Red**：讀到 void 或刷新小明時間。
- **需求依據**：FR-010、US2-4

#### DB-17 小明獨立 play 對應 BE-34

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止取原落子收據時漏存已生效裁定。
- **前置條件**：Fixture「Store 一手棋局」的公開建立流程，改用原雜湊、UUID 7 及標準化摘要，以 Store.play 保存小明第 1 手欄 1 並記回傳收據；再建立「期限對手在線」。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=26。
- **輸入**：小明以原憑證雜湊與原 roomId、UUID 7、原摘要、原 gameId、第 1 手欄 1、Instant t=30調用 play 一次。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：原操作收據相等且只有一手；保存 timeout、小華勝。
- **必須不變**：原 gameId、先手、第 1 手欄 1 和未離席者的會員 ID、座位及最後在線。
- **預期 Red**：取回原收據，但首讀仍 in_progress。
- **需求依據**：FR-010、US2-4、FR-016

#### DB-18 小明獨立 play 對應 BE-41

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止等待分支重播落子再次生效。
- **前置條件**：Fixture「Store 一手棋局」的公開建立流程，改用原雜湊、UUID 7 及標準化摘要，以 Store.play 保存小明第 1 手欄 1 並記回傳收據；再建立「期限對手暫離」。先讀 savedGame 為 in_progress，並從 members 確認兩席 t=0、t=10。
- **輸入**：小明以原憑證雜湊與原 roomId、UUID 7、原摘要、原 gameId、第 1 手欄 1、Instant t=30調用 play 一次。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。
- **預期輸出**：原操作收據相等且只有一手；回傳 paused、保存 in_progress，無勝方。
- **必須不變**：原 gameId、先手、第 1 手欄 1 和未離席者的會員 ID、座位及最後在線。
- **預期 Red**：多出棋步或小明時間變為 t=30。
- **需求依據**：FR-010、US2-4、FR-016

#### BE-25 同步可在期限前原位返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚差一微秒才到期就拒絕原身分返回。
- **前置條件**：Fixture「一手棋局」；在 t=0 兩席各用原 Bearer 調用 POST /api/online/rooms/{roomId}/sync，members 確認兩席 t=0；小華於 t=26 再同步；停止服務，在同一資料庫重啟。
- **輸入**：t=29.999999，小明用原 Bearer 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=playing、youMemberId=小明 ID、原 gameId、moveCount=1、原欄 1 底格及其餘格不變、currentMemberId=小華、canAct=true；小明 lastSeenAt=t=29.999999。
- **必須不變**：小華最後在線 t=26、舊棋步和原座位。
- **預期 Red**：改發新席位或只給受限快照。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-26 房碼無法接管原座位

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
- **必須不變**：首次首讀第 1 手欄 1、先手、棋局 ID 與保留席次均等於原值；小明與小華 lastSeenAt 分別為 t=0、t=4。後續小華同步只供確認畫面的等待狀態。
- **預期 Red**：t=5 存下第 2 手，或首次讀到小華已被此落子續期至 t=5。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-29 小明於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「小明下一手的期限時序」「期限對手在線」。
- **輸入**：t=30，由小明送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後在任何後續請求前先讀 savedGame(roomId) 與 members(roomId)。HTTP 捕捉回應及已存值；相應獨立 Store 案排除排程歸因。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：第一手欄 1、先手、原 gameId 及兩席等於輸入前；小明、小華的 lastSeenAt 分別為 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、US2-4

#### BE-30 小華於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」「期限對手在線」。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後在任何後續請求前先讀 savedGame(roomId) 與 members(roomId)。HTTP 捕捉回應及已存值；相應獨立 Store 案排除排程歸因。
- **預期輸出**：409 GAME_FINISHED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：第一手欄 1、先手、原 gameId 及兩席等於輸入前；小明、小華的 lastSeenAt 分別為 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-31 小明於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」「期限對手在線」。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後在任何後續請求前先讀 savedGame(roomId) 與 members(roomId)。HTTP 捕捉回應及已存值；相應獨立 Store 案排除排程歸因。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：第一手欄 1、先手、原 gameId 及兩席等於輸入前；小明、小華的 lastSeenAt 分別為 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-32 小華於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」「期限對手在線」。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後在任何後續請求前先讀 savedGame(roomId) 與 members(roomId)。HTTP 捕捉回應及已存值；相應獨立 Store 案排除排程歸因。
- **預期輸出**：200，原離席成功，小華席次已釋出；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：小明有效席及 lastSeenAt=t=0、原 gameId、原先手及第 1 手欄 1；已離席的小華時間不從 members 推論。
- **預期 Red**：離席成功但首讀沒有 timeout、小華勝，或小華仍佔有效席。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-33 小明於在線對手逾期裁定情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」「期限對手在線」。
- **輸入**：t=30，小明持原 Bearer 同步，無 body。
- **觀測通道**：回應後在任何後續請求前先讀 savedGame(roomId) 與 members(roomId)。HTTP 捕捉回應及已存值；相應獨立 Store 案排除排程歸因。
- **預期輸出**：200，status=finished、canAct=false、game.result=timeout 且小華勝，保存值與回應裁定一致。
- **必須不變**：第一手欄 1、先手、原 gameId 及兩席等於輸入前；小明、小華的 lastSeenAt 分別為 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、US2-4

#### BE-34 小明於在線對手逾期裁定情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」「期限對手在線」。先保存小明原 UUID 7 落子回應及收據，再確認期限基線。
- **輸入**：t=30 小明以同一原 Bearer 完整重送 UUID 7、原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：回應後在任何後續請求前先讀 savedGame(roomId) 與 members(roomId)。HTTP 捕捉回應及已存值；相應獨立 Store 案排除排程歸因。
- **預期輸出**：200、原 receipt、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：第一手欄 1、先手、原 gameId 及兩席等於輸入前；小明、小華的 lastSeenAt 分別為 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-35 小明於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「小明下一手的期限時序」「期限對手暫離」。
- **輸入**：t=30，由小明送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：第一手欄 1、先手、原 gameId 及兩席等於輸入前；小明、小華的 lastSeenAt 分別為 t=0、t=10。
- **預期 Red**：403 且首讀仍多出第 2 手、改換有效席或已出現終局。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-36 小華於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」「期限對手暫離」。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_PAUSED；保存結果為 in_progress，無勝方。
- **必須不變**：第一手欄 1、先手、原 gameId 及兩席等於輸入前；小明、小華的 lastSeenAt 分別為 t=0、t=10。
- **預期 Red**：拒絕前後對照顯示第 2 手已存、最後在線更新或產生終局。
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### BE-37 小明於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」「期限對手暫離」。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：第一手欄 1、先手、原 gameId 及兩席等於輸入前；小明、小華的 lastSeenAt 分別為 t=0、t=10。
- **預期 Red**：403 但小明席位消失，或首讀變成已終局。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-38 小華於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」「期限對手暫離」。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，首讀小華已不在有效席，savedGame.result=resignation、winner=小明 ID。
- **必須不變**：小明有效席、最後在線 t=0、第 1 手欄 1、先手與棋局 ID 維持原值。
- **預期 Red**：200 但小華仍佔席、未存終局或存成 timeout、小華勝。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### BE-39 小明於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」「期限對手暫離」。
- **輸入**：t=30，小明持原 Bearer 同步，無 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=paused、canAct=false、game.moveCount=1；保存結果為 in_progress，無勝方。
- **必須不變**：第一手欄 1、先手、原 gameId 及兩席等於輸入前；小明、小華的 lastSeenAt 分別為 t=0、t=10。
- **預期 Red**：回應 playing／finished，或首次唯讀看到小明時刻被刷新。
- **需求依據**：FR-010、US2-4

#### BE-40 小華於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」「期限對手暫離」。
- **輸入**：t=30，小華持原 Bearer 同步，無 body。
- **觀測通道**：回應後在任何後續請求前先讀 savedGame(roomId) 與 members(roomId)。HTTP 捕捉回應及已存值；相應獨立 Store 案排除排程歸因。
- **預期輸出**：200、status=finished、game.winnerMemberId=小華 ID，lastSeenAt=t=30；保存結果為 timeout，小華 ID。
- **必須不變**：小明最後在線 t=0、原棋步與座位。
- **預期 Red**：回應顯示終局，但首讀缺少 timeout、小華勝，或小華未更新至 t=30。
- **需求依據**：FR-010、US2-4

#### BE-41 小明於另一席暫離情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」「期限對手暫離」。先保存小明原 UUID 7 落子回應及收據，再確認期限基線。
- **輸入**：t=30 小明以同一原 Bearer 完整重送 UUID 7、原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=paused、canAct=false；保存結果為 in_progress，無勝方。
- **必須不變**：第一手欄 1、先手、原 gameId 及兩席等於輸入前；小明、小華的 lastSeenAt 分別為 t=0、t=10。
- **預期 Red**：原收據相同但重播增加棋步、刷新小明在線或回傳非等待狀態。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-42 正常對局的原席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中離席沒有保存認輸結果。
- **前置條件**：Fixture「期限時序」，t=1 從小明原憑證送操作。
- **輸入**：小明 UUID 6 離開；後續原樣重送。
- **觀測通道**：第一次回應後立即讀 savedGame、members；重送後再同樣唯讀一次並逐欄比對收據。
- **預期輸出**：首次讀結果 resignation、勝方小華、小明已離席；第二次首讀保存同一結果與有效席。兩次 200 且 receipt 相等，重播 room=null。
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
- **必須不變**：原 gameId、先手、第 1 手欄 1、原席及兩席最後在線 t=0、t=26。
- **預期 Red**：回 void 或改寫小明在線時間。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-44 已裁定連四後離開不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開覆寫已有的終局。
- **前置條件**：Fixture「七手終局」，t=1。
- **輸入**：小明 UUID 6 離開。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，小明已離席，保存的結果仍為 connect_four，勝方小明。
- **必須不變**：保存的 connect_four、小明勝及依手數排序的原 7 手棋步維持；小華有效席仍保留。
- **預期 Red**：保存結果變成 resignation。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### FE-08 隔離後從原頁返回並觀察逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原分頁重整、等待與終局
- **意圖**：防止原頁失去續局或合理終局。
- **前置條件**：Fixture「一手棋局」；環境「雙頁」及「時間」，原頁都採實際建立並保存自己的席位。先確認兩頁自 t=0 成功同步；依各步放行指定的同步，確認到達及成功回應後再推進時鐘。視覺觀察前避免額外同步覆蓋指定回應。
- **輸入**：
  1. 只隔離小明頁的連線；小華於 t=4 同步，t=5 取得更新，嘗試下欄 2。
  2. t=25 恢復小明連線並重整原頁；小華 t=24 已同步。
  3. 確認小明最後一次成功同步為 t=25 後立即隔離，期間只放行小華 t=51 的同步及 t=55 的首次有效觀察。
- **觀測通道**：兩頁畫面、欄按鈕和棋盤；小華的時點同步回應。
- **預期輸出**：
  1. 小華頁顯示「等待重連」，欄 2 不可使用，已確認棋盤仍為一手。
  2. 小明以原座位恢復；確認 t=25 返回成功後，兩頁仍只有欄 1 底部原棋，輪到小華。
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
| --- | --- | --- | --- |
| 原頁聊天室、文字內容、重整 | F4 | 原字串、發訊者、順序、可見權限 | 拒絕時是否曾寫入再修復 |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages | B4、D4 | 發訊、權限、排序、持久讀回 | 研究沒有可確認的公開 Store 聊天方法；不能單靠 HTTP 排除排程先裁定 |
| POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members | B3、D2、D3 | 受限快照與首次唯讀棋局、最後在線 | sync 是可能另寫狀態的命令；Store 讀取不觀察聊天收據 |

#### BE-45 訊息的字數與原文保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止按 UTF-16 長度錯誤拒絕合規 Unicode 碼位。
- **前置條件**：Fixture「一手棋局」；確認兩席 t=0，將時鐘推至 t=1 後執行目標操作。
- **輸入**：各用獨立房，分別以同一原席發送 1、99、100 個「😀」，UUID 9。
- **觀測通道**：目標 HTTP 回應後先讀 savedGame 與 members，之後才由有資格的原成員 GET 清單。
- **預期輸出**：均 200，messages 恰好一筆，原文與暱稱相等，sequenceNumber=1。
- **必須不變**：原棋步與行棋者保留。 首次唯讀的原棋步與結果維持，兩席 lastSeenAt 仍為 t=0。
- **預期 Red**：100 個 emoji 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、FR-015、US3-1

#### BE-46 拒絕MESSAGE_BLANK

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」；確認兩席 t=0，將時鐘推至 t=1 後執行目標操作。
- **輸入**：小明以 UUID 10 發送兩個 ASCII 空格。
- **觀測通道**：目標 HTTP 回應後先讀 savedGame 與 members，之後才由有資格的原成員 GET 清單。
- **預期輸出**：400，code 等於 MESSAGE_BLANK。
- **必須不變**：只保留原本那一筆訊息、原棋步與結果。 首次唯讀的原棋步與結果維持，兩席 lastSeenAt 仍為 t=0。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-47 拒絕MESSAGE_TOO_LONG

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」；確認兩席 t=0，將時鐘推至 t=1 後執行目標操作。
- **輸入**：小明以 UUID 10 發送101 個「好」。
- **觀測通道**：目標 HTTP 回應後先讀 savedGame 與 members，之後才由有資格的原成員 GET 清單。
- **預期輸出**：400，code 等於 MESSAGE_TOO_LONG。
- **必須不變**：只保留原本那一筆訊息、原棋步與結果。 首次唯讀的原棋步與結果維持，兩席 lastSeenAt 仍為 t=0。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-48 房外訪客無法讀取

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證取得房內訊息能力。
- **前置條件**：Fixture「已有訊息」；小美未入房；確認兩席 t=0，將時鐘推至 t=1 後執行目標操作。
- **輸入**：小美憑自己的 Bearer 讀取清單。
- **觀測通道**：目標 HTTP 回應後先讀 savedGame 與 members，之後才由有資格的原成員 GET 清單。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：原訊息內容與順序。 首次唯讀的原棋步與結果維持，兩席 lastSeenAt 仍為 t=0。
- **預期 Red**：回 200 或揭露「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-49 房外訪客無法發送

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證取得房內訊息能力。
- **前置條件**：Fixture「已有訊息」；小美未入房；確認兩席 t=0，將時鐘推至 t=1 後執行目標操作。
- **輸入**：小美憑自己的 Bearer 送 UUID 10、messageText=「房外」。
- **觀測通道**：目標 HTTP 回應後先讀 savedGame 與 members，之後才由有資格的原成員 GET 清單。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：原訊息內容與順序。 首次唯讀的原棋步與結果維持，兩席 lastSeenAt 仍為 t=0。
- **預期 Red**：回 200、揭露「你好」或原身分 GET 多出「房外」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-50 並行重送訊息只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊重送多存一筆。
- **前置條件**：Fixture「已有訊息」；確認兩席 t=0，將時鐘推至 t=1 後執行目標操作。
- **輸入**：小華併行送 UUID 10、messageText=「收到」兩次。
- **觀測通道**：目標 HTTP 回應後先讀 savedGame 與 members，之後才由有資格的原成員 GET 清單。
- **預期輸出**：兩次 200 且原 receipt 相等，清單依序為「你好」、「收到」，序號 1、2。
- **必須不變**：第一筆原發訊者與內容。 首次唯讀的原棋步與結果維持，兩席 lastSeenAt 仍為 t=0。
- **預期 Red**：GET 讀到兩筆「收到」。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-51 兩個發訊者併行取得各自順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同房併行寫入共用同一訊息序號。
- **前置條件**：Fixture「一手棋局」；確認兩席 t=0，將時鐘推至 t=1 後執行目標操作。
- **輸入**：小明以 UUID 9 送「你好」，小華以 UUID 10 併行送「收到」。
- **觀測通道**：目標 HTTP 回應後先讀 savedGame 與 members，之後才由有資格的原成員 GET 清單。 兩原席各讀一次。
- **預期輸出**：兩次 200，雙方清單相同，序號恰好依序為 1、2，每筆對應回應的正確發訊者與原文。
- **必須不變**：無既有訊息；兩頁的棋步與回合保留。 首次唯讀的原棋步與結果維持，兩席 lastSeenAt 仍為 t=0。
- **預期 Red**：兩回應回報相同序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-52 重啟後原席原順序讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟遺失訊息或打亂同房順序。
- **前置條件**：每組從 Fixture「已有訊息」開始，小華用 UUID 10 發「收到」。第一組維持原一手棋局；第二組從該第 1 手起，由小華開始依序補欄 2、1、2、1、2、1，於 t=0 保存小明直連四結果。
- **輸入**：停止 HTTP 再用同一資料庫重啟。t=1 原席先 GET，隨後兩席用原 Bearer 同步。
- **觀測通道**：重啟後首次原席 GET，再讀兩份同步快照。
- **預期輸出**：首次 GET 及其後兩個同步均為 200，按序讀到小明「你好」及小華「收到」。原房與原席 ID 相同。第一組仍第 1 手欄 1、輪到小華；第二組仍有原 7 手、小明 connect_four 獲勝。
- **必須不變**：已確認房、席位、棋步、結果及訊息順序。
- **預期 Red**：首次 GET 缺一筆，或原席同步讀不到原 7 手的已確認終局。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-53 到期聊天：小明、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止已到期原席發新訊息生效。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：第 1 手欄 1、先手、原棋局 ID 和兩席保留；lastSeenAt 仍為小明 t=0、小華 t=26；原訊息內容及序號 1 維持。
- **預期 Red**：拒絕回應含受保護訊息、合資格清單多出「新訊息」、有任何席被續期，或首讀裁定不同於預期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-54 到期聊天：小華、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止尚具資格的發訊被錯判為在線返回。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原有權限的發訊者小華新增序號 2；清單依序為小明「你好」、小華「新訊息」，棋局為 timeout、小華勝。
- **必須不變**：第 1 手欄 1、先手、原棋局 ID 和兩席保留；lastSeenAt 仍為小明 t=0、小華 t=26；原訊息內容及序號 1 維持。
- **預期 Red**：成功回應卻漏寫或多寫「新訊息」，首讀兩席有一席被續期，或首讀裁定不同於預期。
- **需求依據**：FR-010、FR-012

#### BE-55 到期聊天：小明、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止已到期原席發新訊息生效。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：第 1 手欄 1、先手、原棋局 ID 和兩席保留；lastSeenAt 仍為小明 t=0、小華 t=10；原訊息內容及序號 1 維持。
- **預期 Red**：拒絕回應含受保護訊息、合資格清單多出「新訊息」、有任何席被續期，或首讀裁定不同於預期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-56 到期聊天：小華、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止尚具資格的發訊被錯判為在線返回。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原有權限的發訊者小華新增序號 2；清單依序為小明「你好」、小華「新訊息」，棋局為 in_progress、無勝方，回應 room.status=paused。
- **必須不變**：第 1 手欄 1、先手、原棋局 ID 和兩席保留；lastSeenAt 仍為小明 t=0、小華 t=10；原訊息內容及序號 1 維持。
- **預期 Red**：成功回應卻漏寫或多寫「新訊息」，首讀兩席有一席被續期，或首讀裁定不同於預期。
- **需求依據**：FR-010、FR-012

#### BE-57 到期聊天：小明、對手在線、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止已到期原作者重播發訊時恢復完整房內權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，全房快照 canAct=false、messages=[]、status=finished；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：第 1 手欄 1、先手、原棋局 ID 和兩席保留；lastSeenAt 仍為小明 t=0、小華 t=26；原訊息內容及序號 1 維持。
- **預期 Red**：原收據被換成新結果、room.messages 非空、合資格清單增筆、原作者被續期，或首讀裁定不同於預期。
- **需求依據**：FR-010、FR-013、FR-016、US3-2

#### BE-58 到期聊天：小明、對手暫離、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止已到期原作者重播發訊時恢復完整房內權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，room.canAct=false、room.messages=[]、status=paused；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：第 1 手欄 1、先手、原棋局 ID 和兩席保留；lastSeenAt 仍為小明 t=0、小華 t=10；原訊息內容及序號 1 維持。
- **預期 Red**：原收據被換成新結果、room.messages 非空、合資格清單增筆、原作者被續期，或首讀裁定不同於預期。
- **需求依據**：FR-010、FR-013、FR-016、US3-2

#### BE-59 到期聊天：小明、對手在線、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止逾期原席以 GET 讀取聊天資料。
- **前置條件**：Fixture「已有訊息」；小明 t=0、小華 t=26；t=30 起獨立做兩組。第一組含可能仍未提交裁定的原狀態；第二組先讓小明同步並首讀確認 timeout、小華勝，才開始 GET。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息；小華 GET 清單恰好只有原筆。已有終局組的已存 timeout、小華勝仍相同；未裁定基線組只記錄首讀結果，timeout 可能由排程保存。
- **必須不變**：原棋步及原席保留；小明與小華仍分別為 t=0、t=26，原訊息內容及順序不變。
- **預期 Red**：403 但回應包含「你好」，或原成員時間被續期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-60 到期聊天：小明、對手暫離、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止逾期原席以 GET 讀取聊天資料。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息；小華 GET 清單恰好只有原筆。維持等待且不形成勝方；t=30 沒有合格對手返回。
- **必須不變**：原棋步及原席保留；小明與小華仍分別為 t=0、t=10，原訊息內容及順序不變。
- **預期 Red**：403 但回應包含「你好」，或原成員時間被續期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-61 到期同步只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期身分從同步讀取原聊天室。
- **前置條件**：Fixture「已有訊息」；各用獨立房，小明 t=0，小華最後同步分別為 t=10 或 t=26。
- **輸入**：t=30 小明用原憑證同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由小華 GET。
- **預期輸出**：兩組都回 200、canAct=false、messages=[]。t=10 組回 paused、原一手棋；t=26 組回 finished、timeout、小華勝。小華 GET 均仍讀到原筆「你好」。
- **必須不變**：首讀兩席最後在線仍是輸入前 t=0、t=10 或 t=26；原棋步、席位及訊息原文不變。
- **預期 Red**：小明快照包含原訊息或時間被續期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-62 到期落子重播不得洩露已有聊天

- **類型**：TDD Slice
- **介面／seam**：B2、B4、D2、D3／POST /api/online/rooms/{roomId}/moves、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止本人原落子收據被用來讀取過期後的完整聊天室。
- **前置條件**：Fixture「已有訊息」及原 UUID 7 收據；小明 t=0、小華分別 t=10、t=26。
- **輸入**：t=30 小明用原 Bearer 完整重送 UUID 7、原 gameId、第 1 手欄 1。
- **觀測通道**：目標操作回傳後、任何後續命令前，以獨立連線上的公開查詢取得 `savedGame(roomId)`、`members(roomId)`；比對目標操作回傳。 再由有資格的小華 GET 聊天。
- **預期輸出**：兩組均為原 HTTP 200 及原 receipt，room.canAct=false、room.messages=[]。t=10 組回 paused，t=26 組回 finished／timeout、小華勝；小華都讀到原「你好」。
- **必須不變**：第 1 手、席位、兩席 lastSeenAt 與原訊息維持原值。
- **預期 Red**：原收據正確但 room.messages 含「你好」。
- **需求依據**：FR-010、FR-013、FR-016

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

#### FE-12 純空白聊天提示

- **類型**：TDD Slice
- **介面／seam**：F4／原頁聊天室
- **意圖**：防止無效發訊缺少可見的拒絕原因。
- **前置條件**：Fixture「一手棋局」的原兩頁；先送並確認小明「你好」。
- **輸入**：小華在聊天輸入 兩個 ASCII 空格 並嘗試送出。
- **觀測通道**：小華聊天輸入區與雙方已顯示的清單。
- **預期輸出**：小華看到「請輸入訊息」。
- **必須不變**：原輸入草稿及兩頁原清單逐筆相同。
- **預期 Red**：沒有指定提示，或清單出現新訊息。
- **需求依據**：FR-013、US3-2

#### FE-13 超長聊天提示

- **類型**：TDD Slice
- **介面／seam**：F4／原頁聊天室
- **意圖**：防止無效發訊缺少可見的拒絕原因。
- **前置條件**：Fixture「一手棋局」的原兩頁；先送並確認小明「你好」。
- **輸入**：小華在聊天輸入 101 個「好」 並嘗試送出。
- **觀測通道**：小華聊天輸入區與雙方已顯示的清單。
- **預期輸出**：小華看到「訊息最多 100 字」。
- **必須不變**：原輸入草稿及兩頁原清單逐筆相同。
- **預期 Red**：沒有指定提示，或清單出現新訊息。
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
| FR-005 | US1、US2 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、BE-24、BE-27、BE-28、BE-30、BE-35 |
| FR-006 | US1 | BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、FE-01 |
| FR-007 | US1 | BE-08、BE-09、FE-07 |
| FR-008 | US2 | BE-32、BE-38、BE-42、BE-44、FE-09 |
| FR-009 | US2 | BE-27、BE-28、BE-36、FE-08 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-25、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-43、BE-44、FE-08、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62 |
| FR-011 | US2、US3 | BE-25、BE-26、BE-43、FE-08、BE-52 |
| FR-012 | US3 | BE-45、BE-50、BE-51、BE-52、BE-54、BE-56、FE-10 |
| FR-013 | US3 | BE-45、BE-46、BE-47、BE-48、BE-49、BE-53、BE-55、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、FE-10、FE-12、FE-13 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-25、BE-43、FE-08、BE-45、BE-50、BE-51、BE-52、FE-10 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-07、BE-11、BE-12、DB-17、DB-18、BE-26、BE-31、BE-34、BE-37、BE-41、BE-42、BE-44、BE-50、BE-51、BE-57、BE-58、BE-62 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-11 |
| SC-004 | US2、US3 | BE-52 |
| SC-005 | US3 | BE-48、BE-49、FE-10 |

只有後端案例涵蓋的權限、併行、重播及儲存斷言需要精確請求與首次唯讀結果，瀏覽器控制不提供資料來源歸因。FR-017、FR-018 與 NFR-001 只由前端量測或驗證，API 不含原模式的介面、樣式或畫面出現時間。

## 風險與未涵蓋

- 參考 online profile 可能啟用定時評估，實際接線待驗。受影響 HTTP 及雙頁案先保存唯讀基線，目標回應後首讀 savedGame／members，隨後才允許 GET 或同步。原時序中，定時評估及另一方的同步、落子、離房或發訊可補裁定。固定 Clock 和立即查詢不足以證明沒有排程競爭；獨立 Store 只針對對應命令證明資料效果。B4 缺獨立命令或可靠 HTTP 排程控制，無法證明發訊及其重播本身做了到期提交。GET 有可能與合法排程寫入同時發生，只有已裁定基線能直接比對其結果維持；不能把背景裁定歸因給 GET。
- savedGame、moves、members 已確認為公開唯讀；沒有唯讀 Room 狀態、離席者的歷史時間、跨房枚舉或公開收據讀口。等待以回應及拒絕觀察，in_progress 只證明沒有終局，無法證明 paused 已保存。離席只驗有效席及可見結果；無法由原房的席位名單排除衝突建房留下未知孤房。
- 倒序畫面需能延後同房真實回應並證明交付順序。若前端路徑無法形成該交錯，需有已確認的公開狀態入口或交付控制才可驗證，單讀最終畫面不足。FE-08 的精確期限由後端案保護，畫面旅程依實際同步回應建立時序。
- 前端 test:e2e 由 research.md §4 規劃，參考 package.json 尚未提供該指令；原 HTTP 與畫面整合能力待實作。
- 交易失敗中斷、回應遺失後的恢復只透過相同操作重送、併行與資料恢復觀察。缺少可確定位置的公開故障注入；特定半途失敗的回滾尚未證明。
- 同機、人機保留模式按可查證的落子與輪替驗證，研究未提供電腦策略規格。
- 畫面識別器、聊天送出按鈕文字、連線競態下錯誤優先序未列合約。使用可見行為與適用代碼集合。
