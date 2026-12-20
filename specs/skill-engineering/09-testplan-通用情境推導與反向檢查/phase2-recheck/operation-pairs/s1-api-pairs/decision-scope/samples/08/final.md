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
- **時間**：邊界案例 t=0 固定 2026-12-13T00:00:00Z，t 為相對秒，微秒依 D3。開局後兩席在 t=0 各同步一次以建立共同基線。無關時間的後端案例維持 t=0。research.md §3–4 證實參考環境可控制 Clock、跨 HTTP 重啟與注入資料連線。HTTP 排程的實際啟用與隔離未經驗證。
- **先手**：受控先手預設小明；可設定抽籤來源時，準備案例使用兩個獨立資料組驗證兩個合法輸出。紅黃席與原會員 ID 取自建房、入房回應。
- **雙頁**：測試用 Chromium 的兩個獨立瀏覽器情境，以原頁重整保留原席。瀏覽器連正式測試 HTTP 與獨立資料庫，測試前後端埠採 research.md §2 的 5194、8194。候選服務與畫面尚待開發。
- **同步量測**：兩頁連線並在前景，在同一主機、不加網路延遲、使用實際時鐘與前景每秒同步。以共用單調時基從小明落子成功確認到小華畫面出現新棋及回合記錄一次時間。

- **期限取證**：HTTP 後端期限案在目標請求前停止其他頁面輪詢，禁止其他測試請求。收完目標回應即以獨立 MySQL 連線讀公開 `OnlineRoomStore.savedGame`、`members`，需要時讀 `moves`，再做後續操作。參考摘錄只以 SELECT 讀棋局、棋步及有效席位。online 定時器可與請求交錯，業務時鐘固定不能控制排程。US2 的獨立 Store 案只啟動隔離的資料庫與遷移，透過 `OnlineRoomStore(Connections)` 使用該庫，沒有 HTTP context 或其他寫入者。依 research.md §3–4、參考測試環境及定時器宣告。
- **Store 識別**：用固定 roomId、兩個 memberId （依序 UUID 70、71、72）；直接 createGame 使用 UUID 73，經 ready 建局則取回傳的 gameId，以識別段的原 Bearer 雜湊及確定的請求摘要執行。相同操作重播傳入同一摘要。使用 HTTP 時則以回應取得 ID。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| Store 小明房 | PLAN01、小明原席 | 以 UUID 70、PLAN01、UUID 71、暱稱小明、原雜湊、操作 UUID 1、建房摘要及 t=0 呼叫 registerRoom。 | US1 DB-01 之後 |
| 小明房 | 小明獨占等候房 | 小明 UUID 1、nickname=小明，POST /api/online/rooms；保存回傳 ID 與房碼。 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華未準備 | 在「小明房」用 UUID 2、nickname=小華、原 code，POST /api/online/rooms/join。 | US1 BE-03 之後 |
| 空盤對局 | 雙席、空棋盤、小明先手 | 在「雙席等候」分別以 UUID 4、5 POST /api/online/rooms/{roomId}/ready。 | US1 BE-06 之後 |
| 一手棋局 | 欄 1 底格小明棋，輪到小華 | 在「空盤對局」用 UUID 7、原 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves；畫面案可用「線上雙人」建房、加入、雙方準備，小明按欄 1。 | HTTP 自 US1 BE-10；雙頁自 US1 FE-01，均於該案之後 |
| 七手終局 | 小明直連四獲勝 | 在「空盤對局」以新操作 UUID 依序交替下 1,2,1,2,1,2,1，從首手起手數遞增。 | US1 BE-18 之後 |
| Store 空盤對局 | 原兩席已準備、小明先手的空盤 | 在「Store 小明房」以小華、UUID 72、黃席及原雜湊於 t=0 呼叫 addMember；兩席各帶原雜湊、原請求摘要和 UUID 4、5 呼叫 ready，指定先手供應值 0；取已保存 gameId。 | US1 DB-03 之後 |
| Store 一手棋局 | 已確認小明第 1 手，輪小華 | 從「Store 空盤對局」，t=0 小明以原雜湊、UUID 7、請求摘要、原 gameId 送第 1 手欄 1，保存原回傳收據。 | US1 DB-04 之後 |
| 雙頁等候 | 小明和小華已從獨立頁加入、皆未準備 | 小明選「線上雙人」填暱稱小明並按「建立房間」，小華在另一頁以暱稱小華與所見房碼按「加入房間」。 | US1 FE-01 之後 |
| 期限時序 | HTTP 一手棋及兩席 t=0 | 在「一手棋局」以兩席原 Bearer 依次 POST /api/online/rooms/{roomId}/sync，確認各有原會員 ID，以 members 讀兩席 t=0。 | US2 BE-25 之後 |
| Store 期限時序 | 獨立 MySQL，一手棋及兩席 t=0 | 在「Store 一手棋局」，於 t=0 分別以兩席原雜湊與 Clock 呼叫 Store.sync，從 members 確認兩席 t=0。 | US2 DB-05 之後 |
| 雙頁期限時序 | 兩原頁均看到一手，最後同步時間可追蹤 | 從畫面「一手棋局」開始，用兩原頁各自的成功同步回應與業務時鐘記錄基線。 | US1 FE-01 之後 |
| 已有訊息 | 一手棋局及小明「你好」一筆 | 在「一手棋局」以小明 UUID 9、messageText=你好 POST /api/online/rooms/{roomId}/messages，保留原 receipt，並由小明 GET 確認第一筆。 | US3 BE-45 之後 |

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
| OnlineRoomStore.addMember、ready、play | D1、D2 | 原憑證雜湊開出合法對局並提交棋步，作為隔離期限案例的公開前提 | HTTP Bearer 解析、回應與排程接線 |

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
- **前置條件**：Fixture「Store 小明房」；以 `addMember(roomId, UUID 72, 小華, 黃席, 小華原雜湊, t=0)` 加席，確認 true。
- **輸入**：以測試 gameId 與小明 memberId 在 t=0 建局，以 `addMove` 寫第 1 手欄 1。
- **觀測通道**：`savedGame(roomId)`、`moves(gameId)`。
- **預期輸出**：棋局 ID 與先手等於輸入，棋步恰好為第 1 手欄 1，結果為 in_progress，勝方為空。
- **必須不變**：存入前後兩席相同，以 `members(roomId)` 取證。
- **預期 Red**：重讀棋步為空。
- **需求依據**：FR-015

#### DB-03 Store 雙席準備後建立可行棋的對局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.ready、savedGame
- **意圖**：防止原兩席完成準備後未提交可行棋的空盤。
- **前置條件**：Fixture「Store 小明房」，小華以 UUID 72、黃席和原雜湊於 t=0 透過 addMember 入席。
- **輸入**：兩席依序以原憑證雜湊、各自請求摘要和 UUID 4、5 在 t=0 呼叫 ready，指定先手供應值 0。
- **觀測通道**：第二次 ready 的公開 Membership 回傳；獨立連線讀 savedGame、members。
- **預期輸出**：回傳房態為 playing，讀得同一個已保存 gameId、先手小明、空棋步、in_progress 且無勝方。
- **必須不變**：兩個原會員 ID 與席色。
- **預期 Red**：兩席 ready 後讀不到已存棋局。
- **需求依據**：FR-003、FR-015、US1-3

#### DB-04 Store 以原席落子後可立即讀回原棋步

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.play、savedGame
- **意圖**：防止原席命令回傳成功卻未提交第一手。
- **前置條件**：Fixture「Store 空盤對局」。
- **輸入**：t=0 以小明原雜湊、UUID 7 及原請求摘要，對 ready 回傳的 gameId 送第 1 手欄 1。
- **觀測通道**：Store.play 的 Played 回傳及獨立連線的 savedGame。
- **預期輸出**：成功回傳及其收據含同一原棋步；首讀恰好第 1 手欄 1，result=in_progress。
- **必須不變**：原棋局 ID、先手與無勝方。
- **預期 Red**：回傳確認第一手但首讀棋步為空。
- **需求依據**：FR-005、FR-015、US1-4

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
- **輸入**：以獨立房分組，小明 UUID 4、小華 UUID 5 併行準備，小華同 UUID 重送。可控制先手時分別以小明與小華作指定輸出；參考環境目前只提供小明。
- **觀測通道**：三回應和 `savedGame(roomId)`。
- **預期輸出**：三次 200，小華兩份收據相等。已開局快照與已存棋局 ID 一致，盤面 42 格空、手數 0，當前會員與該組指定先手一致。
- **必須不變**：兩個原席相同，由快照取證。
- **預期 Red**：重送後 game ID 不同。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 第一席準備後仍等另一席

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready、savedGame
- **意圖**：防止單席準備就開局。
- **前置條件**：Fixture「雙席等候」，兩席均未準備。
- **輸入**：小明以原 Bearer、UUID 4 準備一次。
- **觀測通道**：HTTP 回應後先讀 savedGame、members；小華仍無任何準備請求。
- **預期輸出**：200、room.status=waiting、room.game=null，savedGame 無棋局；只有小明 ready=true。
- **必須不變**：兩個原席位、小華 ready=false。
- **預期 Red**：小華未送準備時已保存棋局，或小華被一併標記準備。
- **需求依據**：FR-003、US1-3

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
- **觀測通道**：離開回應後先用 members 確認原房已沒有有效席，然後才讀小美加入回應。
- **預期輸出**：離開 200，members 為空；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無。離開會移除唯一有效席位。
- **預期 Red**：舊碼加入回 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-10 合法落子依重力換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法首手未提交符合重力及輪次的新局面。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明 UUID 7，原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：200，lastMove 為欄 1 底列 1 的小明棋；棋盤恰好一顆，moveCount=1、turnNumber=2、currentMemberId 為小華，保存第 1 手欄 1。
- **必須不變**：先手、小明小華的原會員 ID 與棋局 ID。
- **預期 Red**：棋子出現在第 6 列、回應未交棒，或唯讀未保存原手。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-11 同一落子併行重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一手併行重送重複保存。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明兩次併行送 UUID 7、原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：兩次 200 且 receipt 相等；只保存第 1 手欄 1。兩快照除了底列第 1 欄的小明棋外均為空格，手數 1，下一手小華。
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
- **預期 Red**：兩次都確認，或只確認一次卻存下落敗欄或多存棋步。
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
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,1,2,1,2,1。第 1～6 手逐手確認原棋局繼續、手數遞增且交換行棋者。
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
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,1,2,2,3,3,4。第 1～6 手逐手確認原棋局繼續、手數遞增且交換行棋者。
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
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,2,3,5,3,3,4,5,4,6,4,4。第 1～12 手逐手確認原棋局繼續、手數遞增且交換行棋者。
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
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 7,6,6,5,3,5,5,4,3,4,2,4,4。第 1～12 手逐手確認原棋局繼續、手數遞增且交換行棋者。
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
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 7,4,7,6,1,7,6,7,4,3,2,4,5,7,7,2,4,4,2,5,4,2,6,1,2,1,2,5,3,6,3,5,3,6,1,3,5,1,1,3,5,6。第 1～41 手逐手確認原棋局繼續、手數遞增且交換行棋者。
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
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 6,4,2,2,3,3,6,6,7,2,6,4,6,5,7,6,7,4,3,3,3,1,4,7,1,1,3,7,7,4,2,4,2,2,1,1,5,5,5,1,5,5。第 1～41 手逐手確認原棋局繼續、手數遞增且交換行棋者。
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
  5. 每次確認後兩頁顯示同盤與手數，終局前僅下一手玩家可落子；第 7 手均顯示「小明獲勝」、7 手、小明在欄 1 底四格，且全部欄位停用。
- **必須不變**：原房碼及雙方座位持續一致，以兩頁所見比對。
- **預期 Red**：小華看到不同盤面、未及時換手，或任一頁第七手後仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到低版本不能回退

- **類型**：TDD Slice
- **介面／seam**：F2／同房同步與棋盤
- **意圖**：防止舊同步回應把新棋步消掉。
- **前置條件**：環境「雙頁」。兩個原頁從建房到準備開出空盤；在小明落子前，取得將送往小華頁的真實同房 0 手同步回應並暫緩交付。公開傳輸時序控制需在驗收環境具備。
- **輸入**：小明下欄 1，先讓小華頁收到更高 revision 的同房回應並顯示 1 手，再交付原本扣留的同房 0 手回應。
- **觀測通道**：確認低版回應已實際送達；觀察小華頁處理該回應後至下一個房間回應前的盤面、手數與欄控制。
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
- **必須不變**：無。開始位於模式選單。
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
- **前置條件**：Fixture「雙頁等候」；新開小美頁。
- **輸入**：小美填暱稱、原房碼並按「加入房間」。
- **觀測通道**：小美頁與原房席位。
- **預期輸出**：顯示「房間已滿」，小美沒有進入等候房。
- **必須不變**：小明與小華仍在原座位。
- **預期 Red**：小美頁顯示自己已入房。
- **需求依據**：FR-002、US1-2

#### FE-07 失效房碼顯示拒絕

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止失效房碼被當成有效邀請。
- **前置條件**：環境「雙頁」；小明從「線上雙人」以暱稱小明按「建立房間」，保存房碼，按「離開房間」讓最後一席退出。
- **輸入**：小美在新頁填暱稱小美與原房碼，按「加入房間」。
- **觀測通道**：小美頁的表單與房間畫面。
- **預期輸出**：顯示「找不到房間，或房碼已失效」，小美頁仍是入房表單。
- **必須不變**：無。小美新頁沒有既有房或席位。
- **預期 Red**：小美頁誤進原房。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-08 其他房間回應不更改當前棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／線上棋盤及公開同步回應
- **意圖**：防止晚到的其他房間快照覆蓋目前棋局。
- **前置條件**：Fixture「一手棋局」的雙頁版本。保留小明原頁已請求的同房真實同步回應，暫緩交付；小明離開後由同一頁以暱稱小明另建房，小華另用能獨立入房的頁面以暱稱小華加入，雙方準備並確認新房第 1 手。
- **輸入**：向該頁交付扣留的舊房回應，並確認已抵達；讀取當前畫面前不交付新房其他回應。
- **觀測通道**：房碼、座位、盤面、手數及欄控制。
- **預期輸出**：處理舊房回應前後皆顯示新房，棋盤與下一手完整保留。
- **必須不變**：新房席位及其原棋步。
- **預期 Red**：視圖顯示舊房的房碼或棋盤。
- **需求依據**：FR-004、US1-4

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁重整、等待重連提示、離開確認 | F3 | 正確顯示原座位或終局並鎖盤 | 誰寫入裁定 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 真憑證、回應形狀、返回、終局 | 排程可能先寫入相同結果 |
| OnlineRoomStore.assessRooms、members、savedGame | D2、D3 | 以單獨時鐘觸發的延期裁定及已提交資料 | Controller 接線、排程實際啟用 |
| OnlineRoomStore.play、leave、sync | D1、D2、D3 | 無背景寫入者時，由同一原席執行命令並首讀提交效果。依 research.md §3 的公開宣告，最早於對應 Store 案實作後可用 | Bearer 解析、HTTP 映射及接線 |
| OnlineRoomService.play、leave、sync | B2、B3 | 宣告接受 authorization 並發起原成員操作 | 建構宣告不完整，無獨立無排程接線證據。沿用 HTTP 及獨立 Store |
| OnlineRoom.evaluate、checkIn、play、resign、finish | B2、B3 | 期限及棋局計算 | 無成員授權與提交證據。Store 的 addMove、createGame 同樣只用於建立公開基線 |

B2 的 moves、B3 的 leave／sync 以及 B4 的 POST 都可能依合約評估期限；小華返回時的 sync 還會確認在線。定時器也可能完成同一裁定，或隨其他頁面輪詢先被請求完成。目標操作只送一次並按環境「期限取證」首讀。下列獨立 Store 案各從新房開始，在目標 Clock 推進前以唯讀查詢記錄未有終局的基線。除明示的同步外，測試前提完成後保持兩席靜默。

#### DB-05 依歷史在線狀態完成延後評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止遲到的評估以當下雙方皆過期覆蓋原已生效的勝負。
- **前置條件**：Fixture「Store 一手棋局」；按「期限取證」於 t=0 使用兩席原雜湊各同步，以 members 核對基線；t=26 小華同步成功後首讀 t=0、t=26，並確認棋局尚無勝方。
- **輸入**：把 Clock 直接移到 t=56，執行一次 `assessRooms(Clock)`。
- **觀測通道**：首讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：result=timeout，winner 等於小華 ID。
- **必須不變**：棋步及最後在線小明 t=0、小華 t=26。
- **預期 Red**：讀到 void 且無勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 雙方到期才作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`
- **意圖**：防止第二席到期時仍留下未裁定棋局。
- **前置條件**：Fixture「Store 期限時序」；小華於 t=10 同步，members 讀 t=0、t=10。
- **輸入**：直接設 Clock 為 t=40，只呼叫一次 assessRooms，期間沒有其他作業。
- **觀測通道**：每次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：首讀 result=void、winner=null。
- **必須不變**：棋步及兩席最後在線 t=0、t=10。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-07 第一次到期時仍可等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止第一席到期便提早結束。
- **前置條件**：Fixture「Store 期限時序」；小華以原雜湊於指定時間同步並唯讀確認其 lastSeenAt。小華於 t=10 同步。
- **輸入**：Clock 設 t=30，呼叫 assessRooms 一次。
- **觀測通道**：命令回傳或拒絕，隨即從獨立連線首讀 savedGame(roomId)、members(roomId)，期間沒有其他命令。
- **預期輸出**：首讀 in_progress、winner=null。
- **必須不變**：第 1 手欄 1、棋局 ID、先手、兩席與未更新者的最後在線保持基線。
- **預期 Red**：首讀 timeout 或 void。
- **需求依據**：FR-010、US2-4

#### DB-08 延後同步必須保存歷史裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止延後同步用當下狀態覆寫歷史期限。
- **前置條件**：Fixture「Store 期限時序」；小華以原雜湊於指定時間同步並唯讀確認其 lastSeenAt。以新房分兩組，小華分別 t=26 或 t=10。
- **輸入**：小明原雜湊、原 roomId，Clock 設 t=56 後呼叫 Store.sync 一次。
- **觀測通道**：命令回傳或拒絕，隨即從獨立連線首讀 savedGame(roomId)、members(roomId)，期間沒有其他命令。
- **預期輸出**：t=26 組首讀 timeout、小華勝；t=10 組首讀 void、無勝方。
- **必須不變**：第 1 手欄 1、棋局 ID、先手、兩席與未更新者的最後在線保持基線。
- **預期 Red**：首讀 in_progress，或 t=26 組得到 void，或 t=10 組得到 timeout。
- **需求依據**：FR-010、US2-4

#### DB-09 落子遵守五秒門檻

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止落子本身漏檢查已生效的暫離門檻。
- **前置條件**：Fixture「Store 期限時序」；小華以原雜湊於指定時間同步並唯讀確認其 lastSeenAt。小華 t=4。
- **輸入**：兩個獨立房各由小華以原雜湊和 UUID 8 的摘要在 t=4.999999、t=5 提交原棋局第 2 手欄 2。
- **觀測通道**：命令回傳或拒絕，隨即從獨立連線首讀 savedGame(roomId)、members(roomId)，期間沒有其他命令。
- **預期輸出**：門檻前讀到第 1 手欄 1 及第 2 手欄 2；門檻時公開命令拒絕暫停中的落子，首讀只有第 1 手。
- **必須不變**：兩組棋局、先手及兩席最後在線 t=0、t=4。
- **預期 Red**：門檻時已多存第 2 手，或門檻前沒有保存第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-10 小明落子前適用原期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止落子拒絕掩蓋未保存或錯誤的期限結果。
- **前置條件**：Fixture「Store 空盤對局」。兩席各於 t=0 以原雜湊同步並讀 members；以獨立房讓小華分別於 t=26 或 t=10 同步，首讀確認其最後在線。
- **輸入**：t=30，小明以原雜湊、UUID 8 及其摘要，對原棋局送第 1 手欄 2。
- **觀測通道**：命令回傳或拒絕，隨即從獨立連線首讀 savedGame(roomId)、members(roomId)，期間沒有其他命令。
- **預期輸出**：兩組均拒絕落子。t=26 組已存 timeout、小華勝；t=10 組仍為 in_progress、無勝方。
- **必須不變**：不增棋；原棋局、先手、兩席及兩席最後在線時間均等於基線。
- **預期 Red**：t=26 組回拒絕但首讀仍 in_progress，或 t=10 組已有勝方。
- **需求依據**：FR-005、FR-009、FR-010、US2-4

#### DB-11 小華落子前適用原期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止落子拒絕掩蓋未保存或錯誤的期限結果。
- **前置條件**：Fixture「Store 期限時序」。在各自房間讓小華分別於 t=26 或 t=10 同步，唯讀確認。
- **輸入**：t=30，小華以原雜湊、UUID 8 及其摘要，對原棋局送第 2 手欄 2。
- **觀測通道**：命令回傳或拒絕，隨即從獨立連線首讀 savedGame(roomId)、members(roomId)，期間沒有其他命令。
- **預期輸出**：兩組均拒絕落子。t=26 組已存 timeout、小華勝；t=10 組仍為 in_progress、無勝方。
- **必須不變**：不增棋；原棋局、先手、兩席及兩席最後在線時間均等於基線。
- **預期 Red**：t=26 組回拒絕但首讀仍 in_progress，或 t=10 組已有勝方。
- **需求依據**：FR-005、FR-009、FR-010、US2-4

#### DB-12 小明離開前適用原期限

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離開用錯期限裁定或席位資格。
- **前置條件**：Fixture「Store 期限時序」；小華以原雜湊於指定時間同步並唯讀確認其 lastSeenAt。在兩個獨立房分別為 t=26 與 t=10。
- **輸入**：t=30，小明以原雜湊、UUID 6 及其摘要呼叫 Store.leave，傳原 roomId 與 Clock。
- **觀測通道**：命令回傳或拒絕，隨即從獨立連線首讀 savedGame(roomId)、members(roomId)，期間沒有其他命令。
- **預期輸出**：兩組均拒絕且仍有兩個原席。t=26 組首讀 timeout、小華勝；t=10 組 in_progress、無勝方。
- **必須不變**：原棋步、棋局、兩席時間。
- **預期 Red**：錯判勝方、錯判結果或改變不應釋出的有效席。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-13 小華離開前適用原期限

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離開用錯期限裁定或席位資格。
- **前置條件**：Fixture「Store 期限時序」；小華以原雜湊於指定時間同步並唯讀確認其 lastSeenAt。在兩個獨立房分別為 t=26 與 t=10。
- **輸入**：t=30，小華以原雜湊、UUID 6 及其摘要呼叫 Store.leave，傳原 roomId 與 Clock。
- **觀測通道**：命令回傳或拒絕，隨即從獨立連線首讀 savedGame(roomId)、members(roomId)，期間沒有其他命令。
- **預期輸出**：兩組皆成功離席，僅剩小明。t=26 組首讀 timeout、小華勝；t=10 組首讀 resignation、小明勝。
- **必須不變**：原棋步、棋局及小明 t=0。
- **預期 Red**：錯判勝方、錯判結果或改變不應釋出的有效席。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-14 到期者同步保留期限結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止到期者的同步漏存終局或續期。
- **前置條件**：Fixture「Store 期限時序」；小華以原雜湊於指定時間同步並唯讀確認其 lastSeenAt。在兩個獨立房分別是 t=26 與 t=10。
- **輸入**：t=30 小明用原 roomId、原雜湊與 Clock 呼叫 Store.sync。
- **觀測通道**：命令回傳或拒絕，隨即從獨立連線首讀 savedGame(roomId)、members(roomId)，期間沒有其他命令。
- **預期輸出**：t=26 組回 finished，首讀 timeout、小華勝；t=10 組回 paused，首讀 in_progress、無勝方。
- **必須不變**：第 1 手欄 1、棋局 ID、先手、兩席與未更新者的最後在線保持基線。
- **預期 Red**：t=26 組快照顯示終局但首讀總是 in_progress，或 t=10 組回 playing，或小明時間變 t=30。
- **需求依據**：FR-010、US2-4

#### DB-15 尚有資格的暫離者返回觸發裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止仍具資格的返回者只在回應中獲勝。
- **前置條件**：Fixture「Store 期限時序」；小華以原雜湊於指定時間同步並唯讀確認其 lastSeenAt。小華 t=10。
- **輸入**：t=30 小華以原 roomId、雜湊與 Clock 呼叫 Store.sync。
- **觀測通道**：命令回傳或拒絕，隨即從獨立連線首讀 savedGame(roomId)、members(roomId)，期間沒有其他命令。
- **預期輸出**：回 finished，首讀 timeout、小華勝且小華 lastSeenAt=t=30。
- **必須不變**：第 1 手欄 1、棋局 ID、先手、兩席與未更新者的最後在線保持基線。
- **預期 Red**：回應顯示小華勝但獨立首讀 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-16 到期落子重播先保存應有裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止重播原棋步收據時漏存期限效果。
- **前置條件**：Fixture「Store 期限時序」。保留建立原棋步時的 Store.play 收據；兩獨立房分別使小華於 t=26 或 t=10 同步，首讀確認原時間。
- **輸入**：t=30 小明以原雜湊、原棋局、第 1 手欄 1、同一 UUID 7 及摘要重播 Store.play。
- **觀測通道**：命令回傳或拒絕，隨即從獨立連線首讀 savedGame(roomId)、members(roomId)，期間沒有其他命令。
- **預期輸出**：兩組回原收據；t=26 組首讀 timeout、小華勝；t=10 組 in_progress、無勝方。
- **必須不變**：棋步恰好只有原手；兩席及兩席最後在線未改。
- **預期 Red**：原收據相同但 t=26 組首讀仍 in_progress、棋步重複或時間被續期。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-25 同步可在期限前原位返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚差一微秒才到期就拒絕原身分返回。
- **前置條件**：Fixture「一手棋局」；兩席於 t=0 各以原 Bearer 同步，members 確認兩席時間；小華在 t=26 同步成功。停止 HTTP，保留資料庫並於目標時間重啟。
- **輸入**：t=29.999999，小明用原 Bearer 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，room.status=playing，youMemberId=小明 ID，原 gameId、moveCount=1、currentMemberId=小華，canAct=true；小明 lastSeenAt=t=29.999999。
- **必須不變**：小華最後在線 t=26、舊棋步和原座位。
- **預期 Red**：改發新席位或只給受限快照。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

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
- **觀測通道**：HTTP 拒絕後先讀 savedGame、members；完成首讀才由小華同步觀察等待。對落子自身在門檻的保存證據見 DB-09。
- **預期輸出**：409 GAME_PAUSED，首讀仍只有第 1 手；小華再同步看到 paused 與原棋盤。
- **必須不變**：第 1 手欄 1、先手、棋局 ID、兩席及 lastSeenAt（小明 t=0、小華 t=4）等於基線。
- **預期 Red**：門檻時存下第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-29 小明於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：用「空盤對局」的雙席與小明先手，兩席 t=0 同步確認基線，小華於 t=26 同步，之後無其他客戶端請求。小明是下一手玩家。
- **輸入**：t=30，小明以 UUID 8、原 gameId、turnNumber=1、columnNumber=2 落子。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：無任何已存棋步，原棋局、先手、兩席及 lastSeenAt（小明 t=0、小華 t=26）等於基線。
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
- **必須不變**：第 1 手欄 1、先手、棋局 ID、兩席及 lastSeenAt（小明 t=0、小華 t=26）等於基線。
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
- **必須不變**：第 1 手欄 1、先手、棋局 ID、兩席及 lastSeenAt（小明 t=0、小華 t=26）等於基線。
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
- **必須不變**：第 1 手欄 1、原棋局與小明席次及 t=0 不變。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-33 小明於在線對手逾期裁定情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，小明使用原 Bearer 呼叫同步，無請求主體。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：第 1 手欄 1、先手、棋局 ID、兩席及 lastSeenAt（小明 t=0、小華 t=26）等於基線。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、US2-4

#### BE-34 小明於在線對手逾期裁定情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小明以原 Bearer 完整重送 UUID 7、原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：第 1 手欄 1、先手、棋局 ID、兩席及 lastSeenAt（小明 t=0、小華 t=26）等於基線。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-35 小明於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：用「空盤對局」的雙席與小明先手，兩席 t=0 同步確認基線，小華於 t=10 同步，之後無其他客戶端請求。小明是下一手玩家。
- **輸入**：t=30，小明以 UUID 8、原 gameId、turnNumber=1、columnNumber=2 落子。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：無任何已存棋步，原棋局、先手、兩席及 lastSeenAt（小明 t=0、小華 t=10）等於基線。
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
- **必須不變**：第 1 手欄 1、先手、棋局 ID、兩席及 lastSeenAt（小明 t=0、小華 t=10）等於基線。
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
- **必須不變**：第 1 手欄 1、先手、棋局 ID、兩席及 lastSeenAt（小明 t=0、小華 t=10）等於基線。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-38 小華於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、離席成功；首讀保存 resignation、小明勝，members 恰好只剩小明。
- **必須不變**：小明席位、最後在線 t=0 及第 1 手原位。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### BE-39 小明於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，小明使用原 Bearer 呼叫同步，無請求主體。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=paused、canAct=false、game.moveCount=1；保存結果為 in_progress，無勝方。
- **必須不變**：第 1 手欄 1、先手、棋局 ID、兩席及 lastSeenAt（小明 t=0、小華 t=10）等於基線。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-40 小華於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，小華使用原 Bearer 呼叫同步，無請求主體。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=finished、game.winnerMemberId=小華 ID；savedGame 為 timeout、小華勝，members 的小華 lastSeenAt=t=30。
- **必須不變**：小明最後在線 t=0、原棋步與座位。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-41 小明於另一席暫離情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明以原 Bearer 完整重送 UUID 7、原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=paused、canAct=false；保存結果為 in_progress，無勝方。
- **必須不變**：第 1 手欄 1、先手、棋局 ID、兩席及 lastSeenAt（小明 t=0、小華 t=10）等於基線。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-42 正常對局的原席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中離席沒有保存認輸結果。
- **前置條件**：Fixture「期限時序」，兩席尚在線。
- **輸入**：t=1 小明以原 Bearer UUID 6 離開，首次唯讀後才重送相同請求。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。另比對離開兩次的回應。
- **預期輸出**：首次讀 result=resignation、勝方小華，小明已離席；兩次 200 且 receipt 相等，重播 room=null。
- **必須不變**：保留原棋步、小華席位及其最後在線。
- **預期 Red**：離開 200 但第一次查詢仍 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-43 遲到回應仍依原期限勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止停機後第一次請求將已生效的勝負判成作廢。
- **前置條件**：Fixture「期限時序」；小華 t=26 同步，然後停機；t=56 用同一資料庫重啟。
- **輸入**：t=56，小明使用原 Bearer 呼叫同步，無請求主體。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=finished，canAct=false，game.result=timeout，winnerMemberId=小華；首讀保存相同裁定。
- **必須不變**：第 1 手欄 1、先手、棋局 ID、兩席及 lastSeenAt（小明 t=0、小華 t=26）等於基線。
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
- **必須不變**：7 手棋步及原勝方。
- **預期 Red**：保存結果變成 resignation。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### FE-09 隔離後從原頁返回並觀察逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原分頁重整、等待與終局
- **意圖**：防止原頁失去續局或合理終局。
- **前置條件**：Fixture「雙頁期限時序」；環境「雙頁」及「時間」，兩頁使用各自原憑證。
- **輸入**：
  1. 只隔離小明頁的連線，從成功同步記下小明 t=0 的基線；在小華頁確認 t=4 的同步成功，於小明 t=5 時觀察小華頁，嘗試使用欄 2。
  2. 小華頁最後同步為 t=24；t=25 恢復小明連線並重整原頁，確認同一原頁的同步成功。
  3. 以小明頁最後一次成功同步為新基線，再隔離小明頁；讓小華頁在小明到期前 4 秒完成同步，核對其在線，於小明滿 30 秒觀察小華頁。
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

#### BE-45 訊息的字數與原文保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止按 UTF-16 長度錯誤拒絕合規 Unicode 碼位。
- **前置條件**：Fixture「一手棋局」；以兩席原憑證於 t=0 同步，記錄第 1 手、輪到小華及手數。
- **輸入**：各用獨立房，小明以 UUID 9 分別發送 1、99、100 個「😀」，另用獨立房發「 你好 」。
- **觀測通道**：各房發訊回應後先讀 savedGame 與 members，再用原席 GET；以發訊回應 room.game 比對發訊前的同步快照。
- **預期輸出**：各為 200，room.game 等於基線；GET 恰好一筆，序號 1，作者為小明，內容逐碼位等於輸入並保留空格。
- **必須不變**：原棋步與行棋者保留。
- **預期 Red**：100 個 emoji 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、FR-015、US3-1

#### BE-46 拒絕MESSAGE_BLANK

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

#### BE-47 拒絕MESSAGE_TOO_LONG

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

#### BE-48 房外訪客無法讀取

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

#### BE-49 房外訪客無法發送

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證取得房內訊息能力。
- **前置條件**：Fixture「已有訊息」；小美未入房。
- **輸入**：小美憑自己的 Bearer 送 UUID 10、messageText=「房外」。
- **觀測通道**：小美 HTTP 回應、原身分 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：原訊息內容與順序。
- **預期 Red**：HTTP 回 200、拒絕內容含「你好」，或原席 GET 新增「房外」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-50 並行重送訊息只保存一次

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

#### BE-51 兩個發訊者併行取得各自順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同房併行寫入共用同一訊息序號。
- **前置條件**：Fixture「一手棋局」，兩席於 t=0 同步並從快照讀得第 1 手及下一手小華。
- **輸入**：小明以 UUID 9 送「你好」，小華以 UUID 10 併行送「收到」。
- **觀測通道**：兩次回應的 receipt 和 room.game；兩次完成後首讀 savedGame，再由雙方各 GET 一次。
- **預期輸出**：兩次 200，雙方清單相同，序號恰好依序為 1、2，每筆對應回應的正確發訊者與原文。
- **必須不變**：兩份 room.game 的棋盤、下手玩家與手數，以及 savedGame 的棋步、結果，均等於基線。
- **預期 Red**：兩回應回報相同序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-52 重啟後原席原順序讀回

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

#### BE-53 到期聊天：小明、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」，於 t=0 確認原兩席最後在線與第 1 手基線。小華於 t=26 以原 Bearer 同步成功，之後沒有其它客戶端請求。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：先檢查目標 HTTP 回應，隨即以獨立連線唯讀 savedGame、members，然後才由仍具資格的小華 GET，期間沒有同步或其他客戶端寫入。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：第 1 手欄 1、原棋局、兩席及 lastSeenAt（小明 t=0、小華 t=26），及原成功訊息的內容、序號與作者。
- **預期 Red**：403 仍可能掩蓋 GET 多出「新訊息」、到期席時間變 t=30 或首讀的裁定與本案時序不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-54 到期聊天：小華、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」，於 t=0 確認原兩席最後在線與第 1 手基線。小華於 t=26 以原 Bearer 同步成功，之後沒有其它客戶端請求。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：先檢查目標 HTTP 回應，隨即以獨立連線唯讀 savedGame、members，然後才由仍具資格的小華 GET，期間沒有同步或其他客戶端寫入。
- **預期輸出**：200，receipt.message 為序號 2、小華、「新訊息」。首讀保存 timeout、小華勝。GET 依序恰好為小明「你好」（1）、小華「新訊息」（2）。
- **必須不變**：第 1 手欄 1、原棋局、兩席及 lastSeenAt（小明 t=0、小華 t=26），及原成功訊息的內容、序號與作者。
- **預期 Red**：回 200 但 GET 無小華的新訊息，或小華被發訊續期，或首讀的裁定與本案時序不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-55 到期聊天：小明、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」，於 t=0 確認原兩席最後在線與第 1 手基線。小華於 t=10 以原 Bearer 同步成功，之後沒有其它客戶端請求。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：先檢查目標 HTTP 回應，隨即以獨立連線唯讀 savedGame、members，然後才由仍具資格的小華 GET，期間沒有同步或其他客戶端寫入。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：第 1 手欄 1、原棋局、兩席及 lastSeenAt（小明 t=0、小華 t=10），及原成功訊息的內容、序號與作者。
- **預期 Red**：403 仍可能掩蓋 GET 多出「新訊息」、到期席時間變 t=30 或首讀的裁定與本案時序不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-56 到期聊天：小華、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」，於 t=0 確認原兩席最後在線與第 1 手基線。小華於 t=10 以原 Bearer 同步成功，之後沒有其它客戶端請求。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：先檢查目標 HTTP 回應，隨即以獨立連線唯讀 savedGame、members，然後才由仍具資格的小華 GET，期間沒有同步或其他客戶端寫入。
- **預期輸出**：200，receipt.message 為序號 2、小華、「新訊息」。首讀保存 in_progress、無勝方。GET 依序恰好為小明「你好」（1）、小華「新訊息」（2）。
- **必須不變**：第 1 手欄 1、原棋局、兩席及 lastSeenAt（小明 t=0、小華 t=10），及原成功訊息的內容、序號與作者。
- **預期 Red**：回 200 但 GET 無小華的新訊息，或小華被發訊續期，或首讀的裁定與本案時序不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-57 到期聊天：小明、對手在線、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」，於 t=0 確認原兩席最後在線與第 1 手基線。小華於 t=26 以原 Bearer 同步成功，之後沒有其它客戶端請求。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：先檢查目標 HTTP 回應，隨即以獨立連線唯讀 savedGame、members，然後才由仍具資格的小華 GET，期間沒有同步或其他客戶端寫入。
- **預期輸出**：200，原 receipt，全房快照 canAct=false、messages=[]、status=finished；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：第 1 手欄 1、原棋局、兩席及 lastSeenAt（小明 t=0、小華 t=26），及原成功訊息的內容、序號與作者。
- **預期 Red**：原收據照常返回，但 room.messages 含「你好」，GET 重複該筆，或首讀的時間、裁定與本案時序不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-58 到期聊天：小明、對手暫離、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」，於 t=0 確認原兩席最後在線與第 1 手基線。小華於 t=10 以原 Bearer 同步成功，之後沒有其它客戶端請求。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：先檢查目標 HTTP 回應，隨即以獨立連線唯讀 savedGame、members，然後才由仍具資格的小華 GET，期間沒有同步或其他客戶端寫入。
- **預期輸出**：200，原 receipt，room.canAct=false、room.messages=[]、status=paused；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：第 1 手欄 1、原棋局、兩席及 lastSeenAt（小明 t=0、小華 t=10），及原成功訊息的內容、序號與作者。
- **預期 Red**：原收據照常返回，但 room.messages 含「你好」，GET 重複該筆，或首讀的時間、裁定與本案時序不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-59 到期聊天：小明、對手在線、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」，於 t=0 確認原兩席最後在線與第 1 手基線。小華於 t=26 以原 Bearer 同步成功，之後沒有其它客戶端請求。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：先檢查目標 HTTP 回應，隨即以獨立連線唯讀 savedGame、members，然後才由仍具資格的小華 GET，期間沒有同步或其他客戶端寫入。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息。小華 GET 恰好讀得小明「你好」，序號 1。
- **必須不變**：第 1 手欄 1、原棋局、兩席及 lastSeenAt（小明 t=0、小華 t=26），及原成功訊息的內容、序號與作者。
- **預期 Red**：403 卻含「你好」，或首讀小明時間變 t=30，或原席 GET 遺失原筆。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-60 到期聊天：小明、對手暫離、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」，於 t=0 確認原兩席最後在線與第 1 手基線。小華於 t=10 以原 Bearer 同步成功，之後沒有其它客戶端請求。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：先檢查目標 HTTP 回應，隨即以獨立連線唯讀 savedGame、members，然後才由仍具資格的小華 GET，期間沒有同步或其他客戶端寫入。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息。小華 GET 恰好讀得小明「你好」，序號 1。
- **必須不變**：第 1 手欄 1、原棋局、兩席及 lastSeenAt（小明 t=0、小華 t=10），及原成功訊息的內容、序號與作者。
- **預期 Red**：403 卻含「你好」，或首讀小明時間變 t=30，或原席 GET 遺失原筆。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-61 到期同步只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期身分從同步讀取原聊天室。
- **前置條件**：Fixture「已有訊息」。兩獨立房均在 t=0 查得原雙席時間，小華分別於 t=10 與 t=26 同步成功，之後沒有其他客戶端請求。
- **輸入**：t=30 小明用原憑證同步。
- **觀測通道**：先檢查目標 HTTP 回應，隨即以獨立連線唯讀 savedGame、members，然後才由仍具資格的小華 GET，期間沒有同步或其他客戶端寫入。
- **預期輸出**：兩組均 200、canAct=false、messages=[]；t=10 組為 paused、首讀 in_progress、無勝方，t=26 組為 finished、首讀 timeout、小華勝；兩組小華 GET 恰好讀到小明「你好」（1）。
- **必須不變**：原棋步、原席位、小明 t=0、小華既有同步時間，及小華可讀的原訊息。
- **預期 Red**：小明快照包含原訊息或時間被續期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-62 到期 GET 保留已確定的終局

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／GET /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止讀取聊天改寫已確定的棋局。
- **前置條件**：Fixture「已有訊息」；兩席 t=0，小華 t=26 同步，t=30 由小華同步並以 savedGame 確認已保存 timeout、小華勝，記錄兩席時間。
- **輸入**：同一 t=30，小明用原 Bearer GET 訊息。
- **觀測通道**：403 回應後首讀 savedGame、members，再由小華 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，無訊息；小華恰好讀到原筆。
- **必須不變**：終局 timeout、小華勝、兩席時間、原棋步和原訊息。
- **預期 Red**：回 403 但終局被清空或其他人勝。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-63 到期非聊天重播只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B4、D2、D3、D4／POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready、POST /api/online/rooms/{roomId}/moves、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止到期非聊天操作重播帶回現有訊息。
- **前置條件**：Fixture「已有訊息」。各原操作及兩種對手狀態使用隔離房，建立過程保留被測者原成功的 HTTP 狀態與收據。被測者 t=0 同步；另一席分別於 t=10 或 t=26 同步後，以 members 確認兩席時間，停止其他客戶端。
- **輸入**：t=30 由到期且仍有原席的操作者，原樣重送本人成功的建房（小明 UUID 1）、加入（小華 UUID 2）、準備（小明 UUID 4 或小華 UUID 5）或落子（小明 UUID 7），同原 Bearer、目標與內容。
- **觀測通道**：停其他客戶端，在回應後首讀 savedGame 與 members，再由合格對手 GET 驗原訊息。
- **預期輸出**：建房／加入保留 201，準備／落子保留 200，均取回原收據；room.canAct=false、room.messages=[]。t=10 組 room.status=paused，首讀 in_progress、無勝方；t=26 組 room.status=finished，首讀 timeout、對手勝。合格對手 GET 讀回原序號 1。
- **必須不變**：棋局、手數、席位、兩席最後在線及原訊息與基線相等。
- **預期 Red**：回原收據但揭露房內「你好」，或重播使原席回到可操作。
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### FE-11 兩席通訊、原頁重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4／房內聊天與房外訊息讀取
- **意圖**：防止雙頁聊天不能依原順序恢復並隔離房外。
- **前置條件**：Fixture「一手棋局」；兩個原頁已看到該手，另開小美新頁。
- **輸入**：
  1. 小明在聊天輸入「你好」並傳送。
  2. 小華輸入「收到」並傳送。
  3. 重整小華原頁並等待顯示原房。
  4. 用小美原房外 Bearer 對該房執行 GET /api/online/rooms/{roomId}/messages；查看小美新頁。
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
| --- | --- | --- | --- | --- |
| NFR-001 | 對手在 2 秒內看到已確認的一手及新回合 | Acceptance Journey 斷言 | FE-01 | 單一時間上限，可直接判定。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-04、BE-09、FE-06、FE-07 |
| FR-003 | US1 | DB-03、BE-06、BE-07、FE-01 |
| FR-004 | US1 | BE-10、FE-01、FE-02、FE-08 |
| FR-005 | US1、US2 | DB-04、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、BE-24、DB-09、DB-10、DB-11、BE-27、BE-28、BE-29、BE-30、BE-35 |
| FR-006 | US1 | BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、FE-01 |
| FR-007 | US1 | BE-08、BE-09、FE-07 |
| FR-008 | US2 | DB-12、DB-13、BE-32、BE-38、BE-42、BE-44、FE-10 |
| FR-009 | US2 | DB-09、DB-10、DB-11、BE-27、BE-28、BE-36、FE-09 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-25、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-43、BE-44、FE-09、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、BE-63 |
| FR-011 | US2、US3 | BE-25、BE-26、BE-43、FE-09、BE-52 |
| FR-012 | US3 | BE-45、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、FE-11 |
| FR-013 | US3 | BE-45、BE-46、BE-47、BE-48、BE-49、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、BE-63、FE-11 |
| FR-014 | US3 | FE-12 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-05、BE-25、BE-43、FE-09、BE-45、BE-50、BE-51、BE-52、FE-11 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-06、BE-11、BE-12、DB-16、BE-26、BE-31、BE-34、BE-37、BE-41、BE-42、BE-44、BE-50、BE-51、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、BE-63 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-11 |
| SC-004 | US2、US3 | BE-25、BE-52 |
| SC-005 | US3 | BE-48、BE-49、FE-11 |

只有後端案例涵蓋的權限、併行、重播及儲存斷言需要精確請求與首次唯讀結果，瀏覽器控制不提供資料來源歸因。FR-017、FR-018 與 NFR-001 只由前端量測或驗證，API 不含原模式的介面、樣式或畫面出現時間。

## 風險與未涵蓋

- HTTP 使用 online profile 時定時器可能先評估，也可能在回應後至首讀間補寫。無公開排程閘門或交易完成來源證據。HTTP 保留真授權、回應、接線與保存值，獨立 Store 驗證對應動作與保存歸因；B4 沒有足以替代發布或重播效果的已證實獨立聊天命令，因此其自身回應前保存的歸因尚未證明。
- savedGame 只證明結果與已存棋步，members 只提供有效席位與時間。當拒絕沒有房態回傳，無法以這兩個查詢證明等待房態已保存；也不能證明剛離席者的歷史在線時間沒有改寫。同步及旅程仍檢查可見等待與結果。
- 真實晚到同房或其他房間回應須能取得、延後並確認送達，且在下一次回應前讀畫面。現有參考資料沒有實測時序控制。第二種先手須能控制抽籤輸出，參考測試環境目前固定第一個席位。
- 缺少按原憑證列舉房間的公開入口。原收據及已知房席位維持不變時，無法排除另外產生未回傳的房間。
- 交易失敗中斷、回應遺失後的恢復只透過相同操作重送、併行與資料恢復觀察。缺少可確定位置的公開故障注入；特定半途失敗的回滾尚未證明。
- 同機、人機保留模式按可查證的落子與輪替驗證，研究未提供電腦策略規格。
- 畫面識別器、聊天送出按鈕文字、連線競態下錯誤優先序未列合約。使用可見行為與適用代碼集合。
