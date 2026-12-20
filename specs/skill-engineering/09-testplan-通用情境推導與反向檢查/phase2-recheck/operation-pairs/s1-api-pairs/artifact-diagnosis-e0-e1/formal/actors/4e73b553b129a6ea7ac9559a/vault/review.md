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
- **時間**：邊界案例 t=0 固定 2026-12-13T00:00:00Z，t 為相對秒，微秒依 D3。開局後兩席在 t=0 各同步一次以建立共同基線。無關時間的後端案例維持 t=0。research.md §3–4 證實參考環境可控制 Clock、跨 HTTP 重啟與注入資料連線。HTTP 排程的實際啟用與隔離未經驗證。
- **先手**：受控先手預設小明，準備案例另以小華驗證另一合法輸出。紅黃席與原會員 ID 取自建房、入房回應。
- **雙頁**：測試用 Chromium 的兩個獨立瀏覽器情境，以原頁重整保留原席。瀏覽器連正式測試 HTTP 與獨立資料庫，測試前後端埠採 research.md §2 的 5194、8194。候選服務與畫面尚待開發。
- **同步量測**：兩頁連線並在前景，在同一主機、不加網路延遲、使用實際時鐘與前景每秒同步。以共用單調時基從小明落子成功確認到小華畫面出現新棋及回合記錄一次時間。

- **唯讀首窗**：對下列時序案，在指定時點先以 `savedGame(roomId)`、`members(roomId)`、必要時 `moves(gameId)` 記錄保存基線；執行一次目標操作；收到回傳或拒絕後以另開連線讀同組值，再允許同步、重播、補位或其他請求。保留各案後續觀測，但不得拿它替代首讀。不用等待或重試取得正確值。
- **寫入者隔離**：純 Store 案只有隔離資料來源與受控時間（research §3–4），不啟動 HTTP、排程或頁面。HTTP 案停掉測試端輪詢及其他請求，不能據此排除 online 排程；即使基線未裁定且首讀已裁定，也不證明請求是寫入者。雙頁案驗實際同步與畫面，不歸因後端寫入。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| Store 小明房 | PLAN01、小明原席 | 依 DB-01 對公開 Store 以 PLAN01 及小明身分建房。 | US1 DB-01 之後 |
| 小明房 | 小明獨占等候房 | 小明 UUID 1、nickname=小明，POST /api/online/rooms；保存回傳 ID 與房碼。 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華未準備 | 在「小明房」用 UUID 2、nickname=小華、原 code，POST /api/online/rooms/join。 | US1 BE-03 之後 |
| 空盤對局 | 雙席、空棋盤、小明先手 | 在「雙席等候」分別以 UUID 4、5 POST /api/online/rooms/{roomId}/ready。 | US1 BE-06 之後 |
| 一手棋局 | 欄 1 底格小明棋，輪到小華 | 在「空盤對局」用 UUID 7、原 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves；畫面案可用「線上雙人」建房、加入、雙方準備，小明按欄 1。 | HTTP 自 US1 BE-09；雙頁自 US1 FE-01，均於該案之後 |
| 七手終局 | 小明直連四獲勝 | 在「空盤對局」以新操作 UUID 依序交替下 1,2,1,2,1,2,1，從首手起手數遞增。 | US1 BE-17 之後 |
| 期限時序 | 已確認一手，兩席最後在線 t=0；預設小明先手 | HTTP 由「一手棋局」開始，兩席 t=0 用原席同步；保留原首手的請求及收據。BE-28/34 另以小華先手合法下第 1 手欄 1，再立相同在線基線。 | US2 BE-24 首次驗證 HTTP 同步；其後可重用 |
| Store 期限時序 | 原席、已確認第 1 手欄 1、兩席最後在線 t=0 | 由「Store 小明房」加小華黃席，建局後由先手以 `play` 保存第 1 手，保留 UUID 7、原摘要與可見收據，再以兩席原雜湊在 t=0 分別 `sync`。 | US2 DB-02A 之後 |
| 已有訊息 | 一手棋局及小明「你好」一筆 | 在「一手棋局」以小明 UUID 9、messageText=你好 POST /api/online/rooms/{roomId}/messages，保留原 receipt。 | US3 BE-44A 之後 |

## 測試案例

比對方式：等於採型別和值逐一比較，棋盤逐格比較，收據逐欄比較；恰好指基數及成員相符，順序以案中列序為準；保留、仍、不變表示與操作前已保存或顯示的同一值相等；∅、空、null 採各欄允許的空值；不含表示回應全文無受保護訊息或欄位；≤ 含指定門檻；只允許列出的狀態集合。所有案例先解析各生成值，再按來源引用。

### 共用案例斷言與首讀

以下條件屬於所列案例的輸入、觀測通道與斷言；在線時間以本段列明的角色值為準，已離席不是「必須不變」。在各成功准入與準備序列中，首次成功與重播之間暫停該測試端的下一操作，先保留即時讀值。

- BE-01／03／06：首個成功回應後與重播後都讀 `members`（BE-06 另讀 `savedGame`）；比較原席、準備狀態及有局回應、已存棋局 ID。BE-02 拒絕後立即讀原席及暱稱；BE-08 的 404 只證明舊碼不能准入。BE-05 仍在任何補救前比對兩房席位，BE-07 仍先讀席位及準備才補位。
- BE-12～16／23：輸入前讀棋步、結果與勝方；拒絕後不做同步直接讀同欄位，正確錯誤碼但多出一手仍失敗。BE-17～22 在倒數第二手取證 in_progress、棋步及原棋局；末手後首次保存值須含整條輸入序列（含最後一手）和正確裁定、勝方；只回對結果而少存末手須失敗。
- BE-24～43、BE-52～60 應用唯讀首窗。尚留席者的時間具體斷言：BE-24 小明更新為 t=29.999999、保留小華 t=26；BE-26/27 落子後兩席仍 t=0/t=4，BE-27 隨後的同步是獨立窗口，不用其 paused 推定落子已保存 pause；BE-28～33 與 BE-52/53/56 保持 t=0/t=26（BE-31 僅能讀仍留席的小明）；BE-34～40 與 BE-54/55/57/60 暫離分組保持 t=0/t=10（BE-37 小華已離席；BE-39 合格小華更新為 t=30）；BE-42 保持 t=0/t=26。上述離席是預期變更，不列作必須不變。BE-41 在重播或對手同步前首讀；此時固定 t=1 不足以產生任何逾時，認輸不由定時評估產生。到期同步與重播比較的是當前快照與操作權，原收據另行比對。
- BE-28～33／42、BE-52～57 讀到合約預期的終局不等於 HTTP 請求親自提交；排程可填補漏寫。DB-05～10 各自驗其命令，不替其他命令歸因。BE-34～36／38／40 的讀取保護不提早終局、不偷續期、不增棋步；可見的 paused 不代表已持久提交，不另造唯讀接口。BE-37／39 是不同事件，先離房和先返回不能互代。BE-42 啟動後的排程可先完成裁定，仍保留原身分、接線及首讀。
- BE-45/46/48/49/52～57 的合格席聊天 GET 在任何後續同步或寫入前進行；BE-52/54 拒絕但新增一筆、BE-53/55 成功卻漏寫／錯序或偷續期、BE-56/57 原收據正確卻重新插入，均由清單或首讀抓到。BE-53/55 合格者讀到舊訊息不是洩漏。BE-56/57 逐欄比對原 receipt（含原 message），`room.messages` 必須為空，兩者不可混為一談。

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
- **必須不變**：兩房原房主及座位。
- **預期 Red**：兩次 201，兩房都新增小華。
- **需求依據**：FR-016

#### BE-06 雙席準備只建立一局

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
- **意圖**：防止首手未落在欄 1 的最低空格。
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
- **觀測通道**：每步兩頁各自第一次顯示更新時的房碼、席位、棋盤格、手數、回合文字、各欄是否可用；落子確認時間與對手畫面時間。逐手比對對應棋盤、手數與可落子方，不以後續正確畫面抵銷前一步。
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
- **觀測通道**：確認該低版本回應已交付，在任何後續更新前首讀小華頁棋盤、手數與欄按鈕；無法證明交付順序時不把最終畫面列為證據。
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

#### FE-06A 失效房碼顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止已關房的拒絕顯示為入房成功。
- **前置條件**：Fixture「小明房」；小明依 BE-08 使用 UUID 6 主動離開，保留原房碼。
- **輸入**：小美在新頁選「線上雙人」，填暱稱小美及原房碼，按「加入房間」。
- **觀測通道**：小美頁表單回饋與座位畫面。
- **預期輸出**：顯示「找不到房間，或房碼已失效」，未進入原房。
- **必須不變**：小美仍未取得房內席位。
- **預期 Red**：小美頁顯示入房或沒有失效原因。
- **需求依據**：FR-002、FR-007、US1-2

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁重整、等待重連提示、離開確認 | F3 | 正確顯示原座位或終局並鎖盤 | 誰寫入裁定 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 真憑證、回應形狀、返回、終局 | 排程可能先寫入相同結果 |
| OnlineRoomStore.assessRooms、members、savedGame | D2、D3 | 以單獨時鐘觸發的延期裁定及已提交資料 | Controller 接線、排程實際啟用 |
| OnlineRoomStore.play、leave、sync | D2、D3 | 具原憑證雜湊與實際 MySQL 的操作結果 | Bearer 解析及 HTTP 映射；命令實作效果待案例證實 |

HTTP、原頁重整與輪詢保護真實授權、傳輸及畫面；不隔離排程。`OnlineRoomService.play/leave/sync` 有 Authorization 但無證據可獨立接線並隔離；B4 無已確認的等價 Store／服務入口。`assessRooms` 只負責時鐘評估，不能執行玩家落子、離席、返回或重播；本房其他請求可改寫裁定或在線前提，不是等價入口。`OnlineRoom.evaluate/checkIn` 可判時間，`play/resign/finish` 改領域記憶體，`snapshot/away/expired` 只讀或計算；都不執行原身分的持久交易。`registerRoom`、`joinRoom`、`addMember`、`ready`、`createGame` 建前提，`addMove` 不能建立合法落子收據。`savedGame/moves/members` 唯讀；GET 聊天僅取有權清單。原角色不可換成房外或管理身分。

#### DB-02A Store 原席命令基線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/sync/savedGame/members`
- **意圖**：防止原席命令基線只有棋步而無可重播的原操作。
- **前置條件**：Fixture「Store 小明房」；以原憑證雜湊在 t=0 加小華為黃席，`createGame` 建空盤。分別用小明或小華任先手，保留新棋局 ID。
- **輸入**：先手用原雜湊、UUID 7、首手欄 1 的請求摘要、原 gameId、turn=1、column=1、now=t=0 呼叫 `play`；首次讀取後兩位各用原雜湊及 t=0 Clock 呼叫 `sync`。
- **觀測通道**：公開回傳及「唯讀首窗」。
- **預期輸出**：原 `Played` 可讀到原會員、棋局、首手及原收據資料，首讀保存第 1 手欄 1；t=0 同步確認原兩席及在線基線。
- **必須不變**：原棋局 ID、先手與兩原席。
- **預期 Red**：首手保存卻無原操作的公開收據資料；不得以 `addMove` 代替該重播前提。
- **需求依據**：FR-005、FR-010、FR-015、FR-016

#### DB-03 依歷史在線狀態完成延後評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止遲到的評估以當下雙方皆過期覆蓋原已生效的勝負。
- **前置條件**：Fixture「Store 期限時序」，無 HTTP；小華以原雜湊於 t=26 同步。適用「唯讀首窗」，評估前保存結果為 in_progress。
- **輸入**：把 Clock 直接移到 t=56，執行一次 `assessRooms(Clock)`。
- **觀測通道**：首讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：result=timeout，winner 等於小華 ID。
- **必須不變**：棋步及最後在線小明 t=0、小華 t=26。
- **預期 Red**：讀到 void 且無勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-04 雙方到期才作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`
- **意圖**：防止第一席到期時把暫離對手提前判勝。
- **前置條件**：Fixture「Store 期限時序」，無 HTTP，適用「唯讀首窗」。分組 A 小華於 t=10 以原雜湊同步；分組 B 兩席最後確認均為 t=0，不再同步。
- **輸入**：A 設 Clock 為 t=30 評估，首讀後至 t=40 再評估；B 只在 t=30 評估一次。
- **觀測通道**：各次前後 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：A 首次為 in_progress、無勝方，第二次為 void、無勝方；B 首次即 void、無勝方。in_progress 不證明已保存 paused。
- **必須不變**：棋步及兩席最後在線，A 為 t=0、t=10，B 皆 t=0。
- **預期 Red**：t=30 已有 timeout，或 t=40 仍未作廢。
- **需求依據**：FR-010、US2-4

#### DB-05 原席新落子拒絕仍保存到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/savedGame/members`
- **意圖**：防止合法輪次的落子因逾時拒絕時漏保存應有終局。
- **前置條件**：Fixture「Store 期限時序」；唯讀首窗確認 in_progress。A 小華先手，B 小明先手，兩案小華 t=26 同步；C 小華先手，小華 t=10 同步。
- **輸入**：A 小明、B 小華於 t=30，C 小明於 t=40，各用原雜湊、UUID 8、該請求摘要、原 gameId、turn=2、column=2、指定 now 呼叫 `play`。
- **觀測通道**：公開拒絕與首讀 `savedGame/members`。
- **預期輸出**：均不確認新手；A/B 首讀 timeout、小華勝；C 首讀 void、無勝方。
- **必須不變**：第 1 手欄 1、原棋局、先手及兩原席與時間（小明 t=0，小華維持該組同步時間）。
- **預期 Red**：正常拒絕但首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、US2-4；HTTP 對照 BE-28/29。

#### DB-06 逾時已生效時離席不改判

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止逾時勝負被離席流程跳過或當成認輸。
- **前置條件**：Fixture「Store 期限時序」；小華 t=26 同步，首窗基線 in_progress。
- **輸入**：各用獨立房，A 小明、B 小華，以原雜湊、UUID 6、該離房摘要及 t=30 Clock 呼叫 `leave`。
- **觀測通道**：公開回傳或拒絕及首讀 `savedGame/members`。
- **預期輸出**：A 拒絕、兩原席保留；B 成功且小華席釋出；兩案首讀均 timeout、小華勝。
- **必須不變**：棋步、先手、原棋局、小明原席及 t=0；A 小華仍在原席且 t=26，B 不以 `members` 觀測離席者時間。
- **預期 Red**：拒絕後仍 in_progress，或成功離房後首讀 resignation。
- **需求依據**：FR-008、FR-010、US2-4；HTTP 對照 BE-30/31。

#### DB-07 仍暫離的原席直接離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止把尚有資格者的離房當成先返回後結算。
- **前置條件**：Fixture「Store 期限時序」；小華 t=10 同步，首窗無終局，之後不得再同步。
- **輸入**：小華原雜湊、UUID 6、離房摘要，t=30 Clock 呼叫 `leave`。
- **觀測通道**：公開回傳與首讀 `savedGame/members`。
- **預期輸出**：離席成功，只剩小明原席；首讀 resignation、小明勝。
- **必須不變**：第 1 手、先手、棋局和小明 t=0；不讀已離席時間。
- **預期 Red**：保存 timeout、小華勝。
- **需求依據**：FR-008、FR-010、US2-1、US2-4；HTTP 對照 BE-37。

#### DB-08 到期原席同步提交依時間已生效的裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync/savedGame/members`
- **意圖**：防止返回只計算裁定而不保存，或以返回當下覆蓋歷史裁定。
- **前置條件**：Fixture「Store 期限時序」，各組基線 in_progress，期間不執行評估；A/B 小華 t=26 同步，C 小華 t=10 同步。
- **輸入**：小明原雜湊，分別 A t=30、B t=56、C t=40 的 Clock 呼叫 `sync`。
- **觀測通道**：公開快照與首讀 `savedGame/members`。
- **預期輸出**：A/B 保存 timeout、小華勝；C 保存 void、無勝方。公開回傳中可見的裁定同首讀。
- **必須不變**：原兩席及時間 t=0／該組同步時間，原棋局及棋步。
- **預期 Red**：首讀仍 in_progress，或 B 錯判 void。
- **需求依據**：FR-010、US2-4；HTTP 對照 BE-32/42/42A。

#### DB-09 合格原席同步確認在線並保存勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync/savedGame/members`
- **意圖**：防止合格原席同步未完成本人確認與應得裁定。
- **前置條件**：Fixture「Store 期限時序」；小華最後同步在 A t=26（仍在線）或 B t=10（仍暫離）；未裁定，無其他命令。
- **輸入**：小華原雜湊及 t=30 Clock 呼叫 `sync`。
- **觀測通道**：公開回傳及唯讀首窗。
- **預期輸出**：兩組首讀小華時間為 t=30，保存 timeout、小華勝；B 不得由其他請求先促成本人返回。
- **必須不變**：兩原席、小明 t=0、原棋局與第 1 手。
- **預期 Red**：任一組小華在線時間仍為前值或仍未保存終局。
- **需求依據**：FR-010、US2-4；HTTP 對照 BE-32A/39。

#### DB-10 到期落子重播不跳過裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/savedGame/members`
- **意圖**：防止回原操作收據時漏存應有裁定。
- **前置條件**：Fixture「Store 期限時序」，小明先手，有首手原收據，未裁定；小華在 A t=26、B t=10 同步。
- **輸入**：小明原雜湊、UUID 7、首手原摘要、原 gameId、turn=1、column=1，A now=t=30、B now=t=40。
- **觀測通道**：回傳中公開原收據資料和唯讀首窗。
- **預期輸出**：公開可比的收據資料等於原值；A 保存 timeout、小華勝，B 保存 void、無勝方。
- **必須不變**：原一手棋步及兩席與時間（t=0／該組同步時間）。
- **預期 Red**：回原收據資料卻仍 in_progress。
- **需求依據**：FR-010、FR-016、US2-4；HTTP 對照 BE-33/42B。

#### BE-24 同步可在期限前原位返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚差一微秒才到期就拒絕原身分返回。
- **前置條件**：Fixture「一手棋局」與環境「時間」；兩席先於 t=0 以原 Bearer 同步，確認一手、原席及 t=0 在線基線；小華於 t=26 同步，停止服務，在同一資料庫重啟。
- **輸入**：t=29.999999，小明用原 Bearer 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，room.status=playing，youMemberId=小明 ID，原 gameId、moveCount=1、currentMemberId=小華，canAct=true；小明 lastSeenAt=t=29.999999。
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
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，小明輪到第 2 手，以原 Bearer 送 UUID 8、原 gameId、turnNumber=2、columnNumber=2（依 Fixture 的小華先手分組）。
- **觀測通道**：唯讀首窗，對照 DB-05；回應後立即讀 `savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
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
- **輸入**：t=30，由小明送 不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，任何改判亦需失敗。
- **需求依據**：FR-010、US2-4

另用獨立房重做 BE-32：先保存 t=30 已生效的 timeout、小華勝，再由小明在 t=56 以原憑證同步。首讀仍須是原 timeout、小華勝，不續期；不可用此資料組證明同步會首次保存終局。

#### BE-32A 仍在線原席同步確認本人而不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止仍合格者收到正確快照但自身在線確認無效。
- **前置條件**：Fixture「期限時序」；小華 t=26 同步後無其他測試請求。
- **輸入**：t=30，小華用原 Bearer 同步，不帶 body。
- **觀測通道**：回應與唯讀首窗；隔離比較見 DB-09。
- **預期輸出**：200，finished、timeout、小華勝；保存同一裁定，小華 lastSeenAt=t=30。
- **必須不變**：小明 t=0、原席與第 1 手。
- **預期 Red**：小華收到終局快照但首讀仍為 t=26。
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

#### BE-34 小明於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，小明輪到第 2 手，以原 Bearer 送 UUID 8、原 gameId、turnNumber=2、columnNumber=2（依 Fixture 的小華先手分組）。
- **觀測通道**：唯讀首窗；回應後立即讀 `savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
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
- **預期輸出**：200、status=finished、game.winnerMemberId=小華 ID，lastSeenAt=t=30；保存結果為 timeout，小華 ID。
- **必須不變**：小明最後在線 t=0、原棋步與座位。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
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
- **輸入**：小明 UUID 6 離開；後續原樣重送。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。另比對離開兩次的回應。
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

#### BE-42A 第二席到期的首次同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止兩席均到期後同步仍回等待或恢復。
- **前置條件**：Fixture「期限時序」；小華 t=10 同步後無其他請求，直推 t=40，不先呼叫評估；記錄唯讀基線。
- **輸入**：小明以原 Bearer 同步，不帶 body。
- **觀測通道**：回應及唯讀首窗；DB-08 C 隔離請求與排程。
- **預期輸出**：200、finished、canAct=false、game.result=void、winnerMemberId=null；首讀保存相同裁定。
- **必須不變**：棋步、原席及 t=0/t=10。
- **預期 Red**：回作廢卻讀到未裁定，或回可操作快照。
- **需求依據**：FR-010、US2-4

#### BE-42B 第二席到期時落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重播回原收據卻漏掉已生效的作廢。
- **前置條件**：Fixture「期限時序」；小華 t=10 同步後無其他請求，直推 t=40，不先同步或評估；記錄唯讀基線。
- **輸入**：小明原 Bearer、UUID 7、原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：回應及唯讀首窗；DB-10 B 隔離請求與排程。
- **預期輸出**：200、原 receipt、當前 room 為 finished、canAct=false、void 且無勝方；首讀保存相同作廢。
- **必須不變**：只保留原一手棋、原席及 t=0/t=10。
- **預期 Red**：收據相同但仍回等待或首讀 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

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

在 BE-28 與 BE-30 各增一組獨立截止資料：小明 t=0、小華 t=10，無其他請求直接推至 t=40。以小明原身分送同一新落子／離開請求（落子仍採小華先手），兩案均拒絕為 403 RECONNECT_EXPIRED、首讀 void 無勝方，原棋步及兩席時間、席位不變；遺漏的裁定在首讀表現為 in_progress。落子匹配 DB-05 C；HTTP 不能排除排程替離房寫入。

#### FE-07 隔離後從原頁返回並觀察逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原分頁重整、等待與終局
- **意圖**：防止原頁失去續局或合理終局。
- **前置條件**：Fixture「一手棋局」；環境「雙頁」及「時間」，原頁都採實際建立並保存自己的席位。
- **輸入**：
  1. 只隔離小明頁的連線；小華於 t=4 同步，t=5 取得更新，嘗試下欄 2。
  2. t=25 恢復小明連線並重整原頁；小華 t=24 已同步。
  3. 再次隔離小明頁，小華 t=51 同步並於 t=55 確認結果。
- **觀測通道**：兩頁畫面、欄按鈕和棋盤；小華的時點同步回應。以雙席 t=0 的同步確認建立首窗；驗證小明 t=25 的原頁同步成功後才重新隔離，t=55 的結果另窗讀取。不得讓非指定輪詢改寫用來計算期限的確認時間；未能固定時序時不宣稱驗到恰達門檻。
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

#### BE-44A 原席發訊建立可重播的基線

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合格席的首次發訊無可重取的原訊息收據資料。
- **前置條件**：Fixture「一手棋局」，時間 t=0。
- **輸入**：小明原 Bearer、UUID 9、messageText=「你好」。
- **觀測通道**：發訊回應、首讀棋局及小華以原 Bearer GET。
- **預期輸出**：200；保存的清單恰一筆、序號 1、小明「你好」，與原 receipt.message 相同。
- **必須不變**：原棋步與回合。
- **預期 Red**：清單有「你好」但回應缺原訊息收據。
- **需求依據**：FR-012、FR-015、FR-016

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
- **預期 Red**：即使訪客收到 403，合格席首讀仍多出「房外」。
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
- **觀測通道**：兩次回應，首讀 `savedGame` 與保存棋步，依先手與棋步確認仍輪到小華；雙方各 GET 一次。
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

#### BE-51A 終局與訊息一起恢復

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／原席 `sync`、`GET messages`。
- **意圖**：防止終局房重啟後失去已確認的結果或對應聊天。
- **前置條件**：Fixture「七手終局」，原兩席在 t=0 分別以 UUID 9/10 發送「你好」「收到」，記錄原棋局與清單。
- **輸入**：同一資料庫重啟服務，t=1 小華以原 Bearer 同步並讀取清單。
- **觀測通道**：同步快照、`savedGame` 及合格 GET。
- **預期輸出**：200，仍為同房、同原席、7 手連四、小明勝；清單依序小明「你好」、小華「收到」。
- **必須不變**：棋步、終局、勝方及內容順序。
- **預期 Red**：訊息仍在但結果重置為 in_progress。
- **需求依據**：FR-011、FR-015、SC-004、US3-1

#### BE-52 到期聊天：小明、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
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
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
- **預期 Red**：200 但清單缺「新訊息」或不是第二筆；首讀若小華被偷偷續期，或裁定非 timeout，也失敗。
- **需求依據**：FR-010、FR-012

#### BE-54 到期聊天：小明、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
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
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
- **預期 Red**：200 但清單缺第二筆，或小華 t=10 被改成 t=30、首讀錯判小華勝。
- **需求依據**：FR-010、FR-012

#### BE-56 到期聊天：小明、對手在線、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，全房快照 canAct=false、messages=[]、status=finished；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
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
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-58 到期聊天：對手在線時不揭露清單

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止小明到期後仍能讀取聊天清單。
- **前置條件**：Fixture「已有訊息」；小明 t=0、小華 t=26，t=30 不開始其他測試請求。
- **輸入**：t=30，小明原 Bearer 呼叫 GET，不帶 body。
- **觀測通道**：小明回應；再由小華原 Bearer GET。
- **預期輸出**：403 ROOM_FORBIDDEN，不含任何房內訊息；小華讀到原一筆。
- **必須不變**：原清單內容與順序。
- **預期 Red**：拒絕回應仍含「你好」。
- **需求依據**：FR-012、FR-013、US3-2

#### BE-59 到期聊天：對手暫離時不揭露清單

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止對手仍可返回時，到期原席取得聊天清單。
- **前置條件**：Fixture「已有訊息」；小明 t=0、小華 t=10，t=30 不開始其他測試請求。
- **輸入**：t=30，小明原 Bearer 呼叫 GET，不帶 body。
- **觀測通道**：小明回應；再由仍合格小華 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，不含訊息；小華讀到原一筆。
- **必須不變**：原清單內容與順序。
- **預期 Red**：房間等待時回 200 或揭露原文。
- **需求依據**：FR-012、FR-013、US3-2

#### BE-59A 聊天讀取不改寫棋局或在線時間

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／GET 與 `savedGame/members`
- **意圖**：防止 GET 擔任裁定或確認在線的寫入者。
- **前置條件**：沿用 BE-58／59 原席時序，採唯讀首窗。A 先確認已保存 timeout、小華勝，再 GET；B/C 分別為對手在線／暫離、仍未保存終局，僅在能排除並行寫入或證明寫入者時取證。
- **輸入**：每組小明於 t=30 以原 Bearer GET；A 另用相同已裁定前提、獨立房，讓合格小華 GET。
- **觀測通道**：前後唯讀首窗及 GET 回應。
- **預期輸出**：小明 403 且不含清單；合格小華 200 且原序。
- **必須不變**：A 保持預存勝負；B/C 保持基線 in_progress、無勝方；原棋步及兩席時間精確等於 GET 前。不能隔離的 B/C 不對保存結果歸因，只保留 BE-58/59 的權限驗證。
- **預期 Red**：A 已裁定結果改變；可隔離的 B 呼叫後自行寫 timeout，或 C 偷續期／提前裁定。
- **需求依據**：FR-010、FR-012、FR-013、US3-2

#### BE-60 到期同步只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期身分從同步讀取原聊天室。
- **前置條件**：Fixture「已有訊息」；小華 A t=10 或 B t=26 同步後不再呼叫其他請求。
- **輸入**：t=30 小明用原憑證同步。
- **觀測通道**：回應及唯讀首窗；再由小華 GET。
- **預期輸出**：均 200、canAct=false、messages=[]；A paused、無勝方，B finished、timeout、小華勝；小華 GET 仍讀到「你好」。
- **必須不變**：第 1 手欄 1、原棋局與兩席及其時間（小明 t=0；小華 t=10 或 t=26）。
- **預期 Red**：小明快照包含原訊息或時間被續期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-60A 有聊天的原落子重播不揭露清單

- **類型**：TDD Slice
- **介面／seam**：B2、B4／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重播非聊天收據時附上到期者已無權取得的聊天。
- **前置條件**：Fixture「已有訊息」，保留首手原收據；小華 A t=10 或 B t=26 同步。B 另在已保存 timeout 的獨立房做相同檢查，保留原裁定。
- **輸入**：t=30 小明原 Bearer、UUID 7、原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：回應及唯讀首窗；再由小華 GET。
- **預期輸出**：200、原落子收據、room.canAct=false 且 messages=[]；小華仍讀到「你好」。A 為 paused 且無勝方；B 仍為 timeout、小華勝，不由舊收據重建房況。
- **必須不變**：原一手、原席次、小明 t=0（小華等於該組目標前確認值）。
- **預期 Red**：回原落子收據但 room.messages 含「你好」。
- **需求依據**：FR-010、FR-013、FR-016、US3-2

#### BE-60B 雙到期拒絕新發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止第二席到期後新發訊未被拒絕並完成應有裁定。
- **前置條件**：Fixture「已有訊息」；小華 t=10 同步，之後不再執行同步或其他測試請求，直推 t=40。
- **輸入**：小明原 Bearer、UUID 10、messageText=「新訊息」。
- **觀測通道**：回應及唯讀首窗；兩席均無權 GET，不能用它證明清單沒有新增。
- **預期輸出**：403 RECONNECT_EXPIRED，無訊息；首讀 void、無勝方。
- **必須不變**：原棋步與原席時間 t=0/t=10。
- **預期 Red**：回 200，或首次保存值仍未作廢。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-60C 雙到期仍可取回本人已成功發訊收據

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止重播本人發訊在第二席到期時回傳錯誤的當前房況。
- **前置條件**：Fixture「已有訊息」；小華 t=10 同步，之後不執行同步或其他測試請求，直推 t=40。
- **輸入**：小明原 Bearer、原 UUID 9、messageText=「你好」。
- **觀測通道**：回應及唯讀首窗；不以過期 GET 取證清單內容。
- **預期輸出**：200、原 receipt（含原 receipt.message）；room.status=finished、canAct=false、messages=[]，game.result=void、winnerMemberId=null；首讀相同作廢。
- **必須不變**：原席與時間 t=0/t=10、棋步。
- **預期 Red**：原收據相同但房況仍等待，或已拒絕重取本人收據。
- **需求依據**：FR-010、FR-013、FR-016、US3-2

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
| FR-005 | US1、US2 | BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-23、BE-26、BE-27、BE-28、BE-29、BE-34 |
| FR-006 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、FE-01 |
| FR-007 | US1 | BE-07、BE-08、FE-06A |
| FR-008 | US2 | BE-31、BE-37、BE-41、BE-43、FE-08 |
| FR-009 | US2 | BE-26、BE-27、BE-35、FE-07 |
| FR-010 | US2、US3 | DB-02A、DB-03～10、BE-24、BE-26～40、BE-32A、BE-42、BE-42A/B、BE-43、FE-07、BE-52～57、BE-59A、BE-60、BE-60A/B/C |
| FR-011 | US2、US3 | BE-24、BE-25、BE-42、FE-07、BE-51 |
| FR-012 | US3 | BE-44、BE-49、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、FE-09 |
| FR-013 | US3 | BE-44～48、BE-52、BE-54、BE-56～59、BE-59A、BE-60、BE-60A/B/C、FE-09 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-02A、DB-03、BE-24、BE-42、FE-07、BE-44/44A、BE-49～51、BE-51A、FE-09 |
| FR-016 | US1、US2、US3 | BE-01～06、BE-10/11、DB-02A、DB-10、BE-25、BE-30/33/36/40/41、BE-42B、BE-43、BE-44A、BE-49/50、BE-56/57、BE-60A/C |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-10 |
| SC-004 | US2、US3 | BE-24、BE-51、BE-51A |
| SC-005 | US3 | BE-47、BE-48、FE-09 |

跨故事保存與恢復由 DB-01/02、BE-24、BE-51/51A、FE-09 分別保護原席、棋步、結果與訊息順序。跨故事只生效一次由 BE-03～06（准入／準備）、BE-10/11（棋步）、BE-41/43（離席與終局）、BE-49/50（發訊）及 DB-10、BE-42B、BE-56/57（到期重播）保護；無權拒絕由 BE-25、BE-47/48 及截止分支取證。

只有後端案例涵蓋的權限、併行、重播及儲存斷言需要精確請求與首次唯讀結果，瀏覽器控制不提供資料來源歸因。FR-017、FR-018 與 NFR-001 只由前端量測或驗證，API 不含原模式的介面、樣式或畫面出現時間。

## 風險與未涵蓋

- HTTP online 定時評估、同房請求與瀏覽器輪詢都可能在首讀前替目標命令寫入。凍結 Clock、停測試端輪詢或隔離頁面都不是停排程的證據。BE-28～42、BE-52～60C 保存 HTTP 角色、傳輸與回應後可見結果；DB-03/04 只歸因獨立評估，DB-05～10 只歸因所列 Store 命令，不代表 HTTP 已完成同一提交。Store 命令的身分檢查、回傳資料與提交仍待驗；若建不出原席、原命令摘要或原收據，只保留可證明部分，不以直接存棋步代替原操作。
- 無可確認的 B4 等價命令或獨立 HTTP 排程控制，B4 的拒絕／接受／重播是否親自完成截止裁定未證明；BE-59A 未裁定的 GET 部分要求可辨寫入者，沒有證據時僅保留權限、清單和已保存終局不改判的範圍。兩席均到期時沒有具資格的 GET 可查清單，不以回應無訊息證明清單沒變。
- `savedGame` 的 in_progress 不是已保存 paused 的證據；沒有獨立、不改寫的房狀態讀口。`members` 不讀已離席的最後在線時間。BE-02 缺公開跨房讀口，不能排除孤立新增房；准入和準備的首讀不能排除兩次讀取之間自行消失的寫入。FE-02 缺交付順序控制或可觀察的交付證據時，不以後續正常畫面證明未回退。
- 交易失敗中斷、回應遺失後的恢復只透過相同操作重送、併行與資料恢復觀察。缺少可確定位置的公開故障注入；特定半途失敗的回滾尚未證明。
- 同機、人機保留模式按可查證的落子與輪替驗證，研究未提供電腦策略規格。
- 畫面識別器、聊天送出按鈕文字、連線競態下錯誤優先序未列合約。使用可見行為與適用代碼集合。
