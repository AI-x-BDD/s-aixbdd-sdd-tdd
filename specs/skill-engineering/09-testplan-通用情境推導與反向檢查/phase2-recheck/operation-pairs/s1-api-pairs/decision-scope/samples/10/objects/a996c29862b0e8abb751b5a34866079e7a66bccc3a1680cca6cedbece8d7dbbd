# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md 與既有能力參考。
- **不納入**：
  - 公開配對、會員、排行、對戰技能、線上再戰、單方重開、跨裝置接管及歷史清單，依 spec.md。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 提供有權雙席、可觀測的棋局與已確認棋步。 |
| 2 | US2 離線後在期限內續局 | US1 | 從有權雙席及已確認第一手開始，比較原位與終局。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 對同一棋局驗證聊天不動盤及到期後的讀寫限制。 |

- US1 提供雙席及已確認棋局，US2 提供期限情境，US3 沿用兩者。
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
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | 公開 Store 與真 MySQL、HTTP 整合（JUnit 5、Spring Boot Test、Testcontainers、JaCoCo） | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Chromium 畫面、雙頁驗收（Playwright Chromium） | `npm --prefix connect-four/frontend run test:e2e` |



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

### US3 在同一房間交換訊息

| seam | 介面 | 能抓到 | 抓不到 |
| 原頁聊天室、文字內容、重整 | F4 | 原字串、發訊者、順序、可見權限 | 拒絕時是否曾寫入再修復 |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages | B4、D4 | 發訊、權限、排序、持久讀回 | 研究沒有可確認的公開 Store 聊天方法；不能單靠 HTTP 排除排程先裁定 |
| POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members | B3、D2、D3 | 受限快照與首次唯讀棋局、最後在線 | sync 是可能另寫狀態的命令；Store 讀取不觀察聊天收據 |

- US2 DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17 在同技術堆疊的獨立 MySQL 啟動遷移，使用公開 Store 命令，無 HTTP context，首讀前無評估、輪詢或其他請求。BE-27、BE-28 對應 DB-06，BE-29、BE-30、BE-31、BE-32 對應 DB-07／08／11／12，BE-33、BE-34、BE-35、BE-36 對應 DB-13／16／09／10，BE-39／40／42 對應 DB-14／17／15。前提中的時鐘、憑證雜湊與可達輪次均跟隨對應 HTTP 案。BE-37、37、39、41、43 保留原操作及首讀，其中 37／41 認輸與 39 返回效果不會由定時器代做。
- savedGame、moves、members 只讀已保存資料；合格原席 GET messages 只讀聊天。sync 會評估且能續期，不能用作歸因首讀。其他席位同步、落子、離房、發訊及背景評估可改寫新結果，在首讀前停其他測試請求。Service 操作有原 authorization，獨立建構與排程控制缺證據；領域 play、resign、finish、evaluate、checkIn 只保護計算或記憶體變化；Store 的准入、準備與建局／加棋可設前提，不能代替目標交易。定時 assessRooms 能完成到期裁定，不能代替原席發起的續期、合法離席、落子重播或聊天。參見 research.md §3–4 與公開方法參考。
- Store 的隔離證據只涵蓋可讀的交易結果、原棋與在線時間。HTTP 維持原 Bearer、路由連接、錯誤與快照合約；FE-01、FE-09、FE-11 維持真雙頁。BE-65 的權限及空清單以兩種實際非空清單前提檢查，裁定另由 DB-13／14 驗證對應 sync。定時評估的歷史勝負與作廢另由 DB-03、DB-04、DB-05 驗證。

## 測試資料與環境

### 環境

- **資料庫**：每案從隔離的 MySQL 8.4 `connect_four_test` 空資料開始並套用遷移；同案重啟 HTTP 沿用資料庫。獨立 Store 使用同一隔離 MySQL 的連線，該組案例不啟動 HTTP 應用。
- **識別**：小明、小華、小美持各自高熵 Bearer。Store 使用原 Bearer 雜湊及請求摘要。UUID n 指有效固定值 `40000000-0000-4000-8000-0000000000nn`，nn 為十進位兩位的 n；多手棋使用每手不同 UUID（100 起，用末十二位表示）；房、棋局、會員 ID 取自成功回應或 Store 建立時的識別值。
- **時間**：邊界案例 t=0 固定 2026-12-13T00:00:00Z，t 為相對秒，微秒依 D3。期限 HTTP 案依前置條件在 t=0 確認兩席基線；純 Store 案以首次唯讀確認兩席 t=0。無關時間的後端案例維持 t=0。research.md §3–4 證實參考環境可控制 Clock、跨 HTTP 重啟與注入資料連線。HTTP 排程的實際啟用與隔離未經驗證。
- **先手**：受控先手預設小明，準備案例另以小華驗證另一合法輸出。紅黃席與原會員 ID 取自建房、入房回應。
- **雙頁**：測試用 Chromium 的兩個獨立瀏覽器情境，以原頁重整保留原席。瀏覽器連正式測試 HTTP 與獨立資料庫，測試前後端埠採 research.md §2 的 5194、8194。候選服務與畫面尚待開發。
- **同步量測**：兩頁連線並在前景，在同一主機、不加網路延遲、使用實際時鐘與前景每秒同步。以共用單調時基從小明落子成功確認到小華畫面出現新棋及回合記錄一次時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 小明房 | PLAN01、小明原席 | 依 DB-01 對公開 Store 以 PLAN01 及小明身分建房。 | US1 DB-01 之後 |
| 小明房 | 小明獨占等候房 | 小明 UUID 1、nickname=小明，POST /api/online/rooms；保存回傳 ID 與房碼。 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華未準備 | 在「小明房」用 UUID 2、nickname=小華、原 code，POST /api/online/rooms/join。 | US1 BE-03 之後 |
| 空盤對局 | 雙席、空棋盤、小明先手 | 在「雙席等候」分別以 UUID 4、5 POST /api/online/rooms/{roomId}/ready。 | US1 BE-06 之後 |
| 一手棋局 | 欄 1 底格小明棋，輪到小華 | 在「空盤對局」用 UUID 7、原 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves；畫面案可用「線上雙人」建房、加入、雙方準備，小明按欄 1。 | HTTP 自 US1 BE-10；雙頁自 US1 FE-01，均於該案之後 |
| 七手終局 | 小明直連四獲勝 | 在「空盤對局」以新操作 UUID 依序交替下 1,2,1,2,1,2,1，從首手起手數遞增。 | US1 BE-18 之後 |
| 期限時序 | 已確認一手，兩席 t=0 | HTTP 由「一手棋局」開始，兩席 POST /api/online/rooms/{roomId}/sync。純 Store 由「Store 小明房」加小華黃席，依 DB-02 建局、保存第 1 手，兩席最後在線 t=0 由 members 首讀確認。 | 純 Store 自 US2 DB-03；HTTP 自 US2 BE-25，均於該案之後 |
| 已有訊息 | 一手棋局及小明「你好」一筆 | 在「一手棋局」以小明 UUID 9、messageText=你好 POST /api/online/rooms/{roomId}/messages，保留原 receipt。 | US3 BE-49 之後 |
| 兩手棋局 | 第 1 手欄 1、第 2 手欄 2，輪到小明 | 在「一手棋局」由小華於 t=0 以 UUID 11、原 gameId 下第 2 手欄 2。 | US1 BE-10 之後 |
| 對手在線的期限時序 | 小明 t=0、小華 t=26 | 在「期限時序」用小華原憑證同步，Store 使用原雜湊與 Clock。 | 純 Store 自 US2 DB-03；HTTP 自 US2 BE-25，均於該案之後 |
| 對手暫離的期限時序 | 小明 t=0、小華 t=10 | 在「期限時序」用小華原憑證同步，Store 使用原雜湊與 Clock。 | 純 Store 自 US2 DB-03；HTTP 自 US2 BE-25，均於該案之後 |

兩種 30 秒前提中，小華 t=26 最後在線時只過 4 秒仍在線；t=10 最後在線時已過 20 秒暫離，至 t=40 才到期。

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
- **前置條件**：Fixture「Store 小明房」；呼叫 addMember(roomId, 小華 memberId, 小華, 黃席, 原憑證雜湊, t=0)，確認 true。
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
- **預期輸出**：兩次 201 且收據相等；房與小華座位等於原回應。members 恰好是建房回應的小明 ID 與加房回應的小華 ID，兩席不同。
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
- **輸入**：在獨立房先讓小明用 UUID 4 準備並首讀，再讓小華用 UUID 5 準備並首讀，然後重送 UUID 5；用另外獨立房使兩個原請求重疊執行，再重送 UUID 5。兩種安排各用小明及小華先手資料。
- **觀測通道**：每次回應及各次首次 savedGame。
- **預期輸出**：單席先準備時回 200、waiting，只小明 ready，savedGame 為空。雙席完成後只建立一個棋局；所有已開局快照與各次保存同 ID、42 格空、手數 0、當前會員是受控先手。小華的成功重播收據與原收據相等。
- **必須不變**：兩個原席相同，由快照取證。
- **預期 Red**：第一席準備時已存棋局，或重播後棋局 ID 改變。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 開局後新準備維持原局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止新準備操作重開一局。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小華以原 Bearer 及新 UUID 12 準備。
- **觀測通道**：首次 savedGame。
- **預期輸出**：仍為原 gameId。
- **必須不變**：原先手與空棋步。
- **預期 Red**：讀到另一棋局。
- **需求依據**：FR-003、FR-016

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
- **觀測通道**：離開回應；先讀 members(roomId)，再送原碼加入。
- **預期輸出**：離開 200，members 為空；加入 404 ROOM_NOT_FOUND。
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
- **輸入**：交付同房手數 1 的新回應後，再交付保留的手數 0 舊回應；取證完成才交付下一次同步回應。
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
- **前置條件**：Fixture「雙席等候」；新開小美頁。
- **輸入**：小美填暱稱、原房碼並按「加入房間」。
- **觀測通道**：小美頁與原房席位。
- **預期輸出**：顯示「房間已滿」，小美沒有進入等候房。
- **必須不變**：小明與小華仍在原座位。
- **預期 Red**：小美頁顯示自己已入房。
- **需求依據**：FR-002、US1-2

#### FE-07 異房回應不覆蓋目前房間

- **類型**：TDD Slice
- **介面／seam**：F2／同步與棋盤
- **意圖**：防止晚到的異房快照覆蓋目前棋盤。
- **前置條件**：Fixture「一手棋局」；另一房經「線上雙人」建立且手數 0。
- **輸入**：呈現本房後交付異房回應，暫緩下一份本房同步。
- **觀測通道**：小華頁房碼、棋盤及欄按鈕。
- **預期輸出**：仍為本房一手，小華仍可下合法欄。
- **必須不變**：原房碼、手數及欄 1 底格。
- **預期 Red**：顯示異房空盤。
- **需求依據**：FR-004、US1-4

#### FE-08 失效房碼提示

- **類型**：TDD Slice
- **介面／seam**：F1／「加入房間」
- **意圖**：防止失效房碼被顯示為可用。
- **前置條件**：Fixture「小明房」；小明為最後一席並離房。
- **輸入**：小美以自己暱稱和原房碼按「加入房間」。
- **觀測通道**：小美頁。
- **預期輸出**：顯示「找不到房間，或房碼已失效」。
- **必須不變**：仍在入房表單。
- **預期 Red**：出現房間等候畫面。
- **需求依據**：FR-002、FR-007、US1-2

### US2 離線後在期限內續局

#### DB-03 依歷史在線狀態完成延後評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止遲到的評估以當下雙方皆過期覆蓋原已生效的勝負。
- **前置條件**：環境「資料庫」「時間」；依 DB-02 建一手棋局，兩席 t=0，無 HTTP；小華以原雜湊及 t=26 的 Clock 同步並首讀基線。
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
- **前置條件**：Fixture「期限時序」的純 Store 執行，無 HTTP；小華於 t=10 同步。
- **輸入**：t=30 呼叫一次 assessRooms(Clock)。
- **觀測通道**：單次目標操作結束即讀 savedGame、members；首讀前無其他命令或評估。
- **預期輸出**：仍 in_progress，無勝方。
- **必須不變**：棋步及兩席最後在線 t=0、t=10。
- **預期 Red**：已存 timeout 或 void。
- **需求依據**：FR-010、US2-4

#### DB-05 第二席到期保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止第二席到期後仍未作廢。
- **前置條件**：Fixture「對手暫離的期限時序」純 Store；依 DB-04 在 t=30 評估且首讀無終局。
- **輸入**：以 t=40 的 Clock 呼叫一次 assessRooms。
- **觀測通道**：單次目標操作結束即讀 savedGame、members；首讀前無其他命令或評估。
- **預期輸出**：result=void，winner 為空。
- **必須不變**：棋步及兩席時間 t=0、t=10。
- **預期 Red**：讀回 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-06 五秒暫離門檻落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止五秒邊界兩側被判為相同落子資格。
- **前置條件**：Fixture「期限時序」純 Store；兩獨立房均由小華以原雜湊 t=4 同步。
- **輸入**：分別在 t=4.999999、t=5 由小華原雜湊、房 ID、UUID 8、請求摘要、原 gameId、第 2 手欄 2 呼叫 play。
- **觀測通道**：單次目標操作結束即讀 savedGame、members；首讀前無其他命令或評估。
- **預期輸出**：門檻前存第 2 手；到門檻拒絕，僅有原第 1 手。
- **必須不變**：原先手、原棋與兩席在線 t=0、t=4。
- **預期 Red**：t=5 多存第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-07 小明落子，小華最後在線 t=26

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止新落子的期限分支錯誤處理已生效的棋局狀態。
- **前置條件**：Fixture「期限時序」純 Store。t=0 先由小華原雜湊、UUID 11、對應摘要及原 gameId 下第 2 手欄 2。小華在 t=26 以原雜湊同步。
- **輸入**：t=30 由小明原雜湊、房 ID、UUID 8、對應摘要、原 gameId、第 3 手欄 3 呼叫 play。
- **觀測通道**：單次目標操作結束即讀 savedGame、members；首讀前無其他命令或評估。
- **預期輸出**：拒絕落子；保存 timeout、小華勝。
- **必須不變**：原 2 手、先手、原席及 t=0、t=26。
- **預期 Red**：仍 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-08 小華落子，小華最後在線 t=26

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止新落子的期限分支錯誤處理已生效的棋局狀態。
- **前置條件**：Fixture「期限時序」純 Store。小華在 t=26 以原雜湊同步。
- **輸入**：t=30 由小華原雜湊、房 ID、UUID 8、對應摘要、原 gameId、第 2 手欄 2 呼叫 play。
- **觀測通道**：單次目標操作結束即讀 savedGame、members；首讀前無其他命令或評估。
- **預期輸出**：拒絕落子；保存 timeout、小華勝。
- **必須不變**：原 1 手、先手、原席及 t=0、t=26。
- **預期 Red**：仍 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-09 小明落子，小華最後在線 t=10

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止新落子的期限分支錯誤處理已生效的棋局狀態。
- **前置條件**：Fixture「期限時序」純 Store。t=0 先由小華原雜湊、UUID 11、對應摘要及原 gameId 下第 2 手欄 2。小華在 t=10 以原雜湊同步。
- **輸入**：t=30 由小明原雜湊、房 ID、UUID 8、對應摘要、原 gameId、第 3 手欄 3 呼叫 play。
- **觀測通道**：單次目標操作結束即讀 savedGame、members；首讀前無其他命令或評估。
- **預期輸出**：拒絕落子；仍 in_progress、無勝方。
- **必須不變**：原 2 手、先手、原席及 t=0、t=10。
- **預期 Red**：多一手、續期或提前裁定。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-10 小華落子，小華最後在線 t=10

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止新落子的期限分支錯誤處理已生效的棋局狀態。
- **前置條件**：Fixture「期限時序」純 Store。小華在 t=10 以原雜湊同步。
- **輸入**：t=30 由小華原雜湊、房 ID、UUID 8、對應摘要、原 gameId、第 2 手欄 2 呼叫 play。
- **觀測通道**：單次目標操作結束即讀 savedGame、members；首讀前無其他命令或評估。
- **預期輸出**：拒絕落子；仍 in_progress、無勝方。
- **必須不變**：原 1 手、先手、原席及 t=0、t=10。
- **預期 Red**：多一手、續期或提前裁定。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-11 小華在線時由小明離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止離房交易漏存或改判已生效的逾時終局。
- **前置條件**：Fixture「對手在線的期限時序」純 Store。
- **輸入**：t=30 原小明雜湊、房 ID、UUID 6、對應摘要及 Clock 呼叫 leave。
- **觀測通道**：單次目標操作結束即讀 savedGame、members；首讀前無其他命令或評估。
- **預期輸出**：保存 timeout、小華勝；拒絕，保留兩席。
- **必須不變**：原棋步與小明最後在線 t=0。小華時間保持 t=26。
- **預期 Red**：首讀 in_progress 或 resignation。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-12 小華在線時由小華離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止離房交易漏存或改判已生效的逾時終局。
- **前置條件**：Fixture「對手在線的期限時序」純 Store。
- **輸入**：t=30 原小華雜湊、房 ID、UUID 6、對應摘要及 Clock 呼叫 leave。
- **觀測通道**：單次目標操作結束即讀 savedGame、members；首讀前無其他命令或評估。
- **預期輸出**：保存 timeout、小華勝；成功，只剩小明席位。
- **必須不變**：原棋步與小明最後在線 t=0。
- **預期 Red**：首讀 in_progress 或 resignation。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-13 逾期小明在 t=30 同步，小華最後在線 t=26

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止逾期同步略過期限狀態。
- **前置條件**：Fixture「期限時序」純 Store；小華 t=26 用原雜湊同步。
- **輸入**：Clock 直接到 t=30，以小明原雜湊和房 ID 同步一次。
- **觀測通道**：回傳及首讀 savedGame、members。
- **預期輸出**：已存 timeout、小華勝。
- **必須不變**：原棋、兩席原 ID、最後在線 t=0、t=26。
- **預期 Red**：首次保存 in_progress 或 void。
- **需求依據**：FR-010、US2-4

#### DB-14 逾期小明在 t=30 同步，小華最後在線 t=10

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止逾期同步略過期限狀態。
- **前置條件**：Fixture「期限時序」純 Store；小華 t=10 用原雜湊同步。
- **輸入**：Clock 直接到 t=30，以小明原雜湊和房 ID 同步一次。
- **觀測通道**：回傳及首讀 savedGame、members。
- **預期輸出**：回傳房狀態 paused；已存 in_progress、無勝方。
- **必須不變**：原棋、兩席原 ID、最後在線 t=0、t=10。
- **預期 Red**：回傳 playing 或續期。
- **需求依據**：FR-010、US2-4

#### DB-15 逾期小明在 t=56 同步，小華最後在線 t=26

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止逾期同步略過期限狀態。
- **前置條件**：Fixture「期限時序」純 Store；小華 t=26 用原雜湊同步。
- **輸入**：Clock 直接到 t=56，以小明原雜湊和房 ID 同步一次。
- **觀測通道**：回傳及首讀 savedGame、members。
- **預期輸出**：已存 timeout、小華勝。
- **必須不變**：原棋、兩席原 ID、最後在線 t=0、t=26。
- **預期 Red**：首次保存 in_progress 或 void。
- **需求依據**：FR-010、US2-4

#### DB-16 逾期原落子重播，小華最後在線 t=26

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止原收據重播略過期限狀態。
- **前置條件**：環境「資料庫」「時間」；按 DB-02 建兩席與棋局，改以小明原雜湊、房 ID、UUID 7、對應摘要、原 gameId、第 1 手欄 1 在 t=0 呼叫 play。保存原回傳，小華 t=26 同步。
- **輸入**：t=30 完整重用原 play 的非時間參數。
- **觀測通道**：原及重播回傳、首次 savedGame、members。
- **預期輸出**：原棋步收據；保存 timeout、小華勝。
- **必須不變**：恰好原第 1 手、兩席及最後在線 t=0、t=26。
- **預期 Red**：只有原收據，已存仍 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-17 逾期原落子重播，小華最後在線 t=10

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止原收據重播略過期限狀態。
- **前置條件**：環境「資料庫」「時間」；按 DB-02 建兩席與棋局，改以小明原雜湊、房 ID、UUID 7、對應摘要、原 gameId、第 1 手欄 1 在 t=0 呼叫 play。保存原回傳，小華 t=10 同步。
- **輸入**：t=30 完整重用原 play 的非時間參數。
- **觀測通道**：原及重播回傳、首次 savedGame、members。
- **預期輸出**：原棋步收據；回傳 paused，已存 in_progress、無勝方。
- **必須不變**：恰好原第 1 手、兩席及最後在線 t=0、t=10。
- **預期 Red**：多出棋步、時間續期或提前判勝。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-25 同步可在期限前原位返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚差一微秒才到期就拒絕原身分返回。
- **前置條件**：Fixture「一手棋局」；t=0 兩席各以原 Bearer 同步，先唯讀基線；小華 t=26 同步後確認其時間，重啟 HTTP 沿用同一庫。
- **輸入**：t=29.999999，小明用原 Bearer 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，room.status=playing，youMemberId=小明 ID，原 gameId、moveCount=1、currentMemberId=小華，canAct=true；小明 lastSeenAt=t=29.999999。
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
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：門檻時存下第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-29 小明於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「兩手棋局」；小華在 t=26 同步，之後無其他測試請求。
- **輸入**：t=30 小明以原 Bearer 送 UUID 8、原 gameId、turnNumber=3、columnNumber=3。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：原兩手、先手、棋局、兩席與最後在線 t=0、t=26。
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
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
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
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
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
- **必須不變**：已存棋步與小明席次保留；確認小華已離席，不以 members 讀離席者時間。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-33 小明於在線對手逾期裁定情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30 由逾期小明用原 Bearer 同步，無 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、US2-4

#### BE-34 小明於在線對手逾期裁定情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「期限時序」；保存原棋步的 200、完整請求及 receipt；小華於 t=26 同步。
- **輸入**：t=30 小明以原 Bearer 重送 UUID 7、原 gameId、第 1 手欄 1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：恰好原第 1 手、原先手、兩席與最後在線 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-35 小明於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「兩手棋局」；小華在 t=10 同步，之後無其他測試請求。
- **輸入**：t=30 小明以原 Bearer 送 UUID 8、原 gameId、turnNumber=3、columnNumber=3。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：原兩手、先手、棋局、兩席與最後在線 t=0、t=10。
- **預期 Red**：在逾期拒絕回應之後仍多一手、更新小明最後在線或存了不應生效的終局。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-36 小華於另一席暫離情境執行moves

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

#### BE-37 小明於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：403 但小明席位消失、最後在線改變或已判終局。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-38 小華於另一席暫離情境執行leave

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

#### BE-39 小明於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30 由逾期小明用原 Bearer 同步，無 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=paused、canAct=false、game.moveCount=1；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：回 200 卻顯示 playing、有勝方，或小明最後在線被推進。
- **需求依據**：FR-010、US2-4

#### BE-40 小華於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30 由未到期的小華用原 Bearer 同步，無 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=finished、game.winnerMemberId=小華 ID，lastSeenAt=t=30；保存結果為 timeout，小華 ID。
- **必須不變**：小明最後在線 t=0、原棋步與座位。
- **預期 Red**：首讀仍 in_progress，或小華 lastSeenAt 仍為 t=10。
- **需求依據**：FR-010、US2-4

#### BE-41 小明於另一席暫離情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「期限時序」；保存原棋步的 200、完整請求及 receipt；小華於 t=10 同步。
- **輸入**：t=30 小明以原 Bearer 重送 UUID 7、原 gameId、第 1 手欄 1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=paused、canAct=false；保存結果為 in_progress，無勝方。
- **必須不變**：恰好原第 1 手、原先手、兩席與最後在線 t=0、t=10。
- **預期 Red**：重播回應遺失原收據，或原棋步、最後在線、等待狀態改變。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-42 正常對局的原席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中離席沒有保存認輸結果。
- **前置條件**：Fixture「期限時序」，t=1 從小明原憑證送操作。
- **輸入**：t=1 由小明原 Bearer 送 UUID 6 離房一次。
- **觀測通道**：首次回應後且重播前讀 savedGame、members。
- **預期輸出**：200；result=resignation、小華勝，小明已離席。
- **必須不變**：保留原棋步、小華席位及其最後在線。
- **預期 Red**：離開 200 但第一次查詢仍 in_progress。
- **需求依據**：FR-008、US2-1

#### BE-43 離房後重播原收據

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止原成功離房收據無法重取。
- **前置條件**：Fixture「一手棋局」；依 BE-42 在 t=1 離房且首次唯讀已見認輸。
- **輸入**：小明以原 Bearer 重送 UUID 6。
- **觀測通道**：原及重播回應，重播後 savedGame、members。
- **預期輸出**：200、原 receipt、room=null。
- **必須不變**：原棋、小華 resignation 勝且只留小華一席。
- **預期 Red**：回 403 或收據不同。
- **需求依據**：FR-016

#### BE-44 遲到回應仍依原期限勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止停機後第一次請求將已生效的勝負判成作廢。
- **前置條件**：Fixture「期限時序」；小華 t=26 同步，然後停機；t=56 用同一資料庫重啟。
- **輸入**：小明使用原憑證 t=56 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=finished，canAct=false，game.result=timeout，winnerMemberId=小華；首讀保存相同裁定。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：回 void、首讀仍 in_progress 或改寫小明在線時間。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-45 已裁定連四後離開不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開覆寫已有的終局。
- **前置條件**：各用獨立房。連四分支用 Fixture「七手終局」，t=1；逾時分支用 Fixture「對手在線的期限時序」，由小華 t=30 同步後先讀到已提交 timeout、小華勝，時鐘仍為 t=30。
- **輸入**：各由原勝方以原 Bearer 與 UUID 6 離開，連四分支是小明，逾時分支是小華。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：各回 200，原勝方已離席。
- **必須不變**：原棋步、棋局與原裁定，分別為 connect_four、小明勝及 timeout、小華勝。
- **預期 Red**：保存結果變成 resignation。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### BE-46 到期未離席重播建房

- **類型**：TDD Slice
- **介面／seam**：B1、D2、D3／POST /api/online/rooms
- **意圖**：防止到期原席遺失先前成功的建房收據。
- **前置條件**：Fixture「期限時序」；保存小明原成功回應。兩獨立房均兩席 t=0，由小華分別在 t=26 或 t=10 同步。
- **輸入**：t=30 以小明原 Bearer 完整重送UUID 1、nickname=小明。
- **觀測通道**：原／重播回應、首讀 savedGame、members。
- **預期輸出**：201、原 receipt、canAct=false、messages=[]。對手 t=26 時 finished、保存 timeout、小華勝；t=10 時 paused、無勝方。
- **必須不變**：原房、棋步、席位和兩席最後在線。
- **預期 Red**：拒絕原收據、重做操作、續期或回未受限快照。
- **需求依據**：FR-010、FR-016

#### BE-47 到期未離席重播加入

- **類型**：TDD Slice
- **介面／seam**：B1、D2、D3／POST /api/online/rooms/join
- **意圖**：防止到期原席遺失先前成功的加入收據。
- **前置條件**：Fixture「期限時序」；保存小華原成功回應。兩獨立房均兩席 t=0，由小明分別在 t=26 或 t=10 同步。
- **輸入**：t=30 以小華原 Bearer 完整重送UUID 2、原房碼、nickname=小華。
- **觀測通道**：原／重播回應、首讀 savedGame、members。
- **預期輸出**：201、原 receipt、canAct=false、messages=[]。對手 t=26 時 finished、保存 timeout、小明勝；t=10 時 paused、無勝方。
- **必須不變**：原房、棋步、席位和兩席最後在線。
- **預期 Red**：拒絕原收據、重做操作、續期或回未受限快照。
- **需求依據**：FR-010、FR-016

#### BE-48 到期未離席重播準備

- **類型**：TDD Slice
- **介面／seam**：B1、D2、D3／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止到期原席遺失先前成功的準備收據。
- **前置條件**：Fixture「期限時序」；保存小明原成功回應。兩獨立房均兩席 t=0，由小華分別在 t=26 或 t=10 同步。
- **輸入**：t=30 以小明原 Bearer 完整重送UUID 4。
- **觀測通道**：原／重播回應、首讀 savedGame、members。
- **預期輸出**：200、原 receipt、canAct=false、messages=[]。對手 t=26 時 finished、保存 timeout、小華勝；t=10 時 paused、無勝方。
- **必須不變**：原房、棋步、席位和兩席最後在線。
- **預期 Red**：拒絕原收據、重做操作、續期或回未受限快照。
- **需求依據**：FR-010、FR-016

#### FE-09 隔離後從原頁返回並觀察逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原分頁重整、等待與終局
- **意圖**：防止原頁失去續局或合理終局。
- **前置條件**：Fixture「一手棋局」；環境「雙頁」及「時間」，原頁都採實際建立並保存自己的席位。
- **輸入**：
  1. 只隔離小明頁的連線；小華於 t=4 同步，t=5 取得更新，嘗試下欄 2。
  2. t=25 恢復小明連線並重整原頁；小華 t=24 已同步。
  3. 確認小明 t=25 成功同步後立即隔離小明後續請求，小華 t=51 同步完成後再於 t=55 同步觀察。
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

#### BE-49 訊息的字數與原文保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止按 UTF-16 長度錯誤拒絕合規 Unicode 碼位。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：各用獨立房，分別以同一原席發送 1、99、100 個「😀」，UUID 9。
- **觀測通道**：目標回應後先讀 savedGame、moves，再由合格原席 GET。比對前後棋局及可取得的回應快照中的回合；拒絕無快照時，先做唯讀取證再同步。
- **預期輸出**：均 200，messages 恰好一筆，原文與暱稱相等，sequenceNumber=1。
- **必須不變**：原棋步與行棋者保留。
- **預期 Red**：100 個 emoji 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、FR-015、US3-1

#### BE-50 拒絕MESSAGE_BLANK

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小明以 UUID 10 發送兩個 ASCII 空格。
- **觀測通道**：目標回應後先讀 savedGame、moves，再由合格原席 GET。比對前後棋局及可取得的回應快照中的回合；拒絕無快照時，先做唯讀取證再同步。
- **預期輸出**：400，code 等於 MESSAGE_BLANK。
- **必須不變**：只保留原本那一筆訊息、原棋步與結果。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-51 拒絕MESSAGE_TOO_LONG

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小明以 UUID 10 發送101 個「好」。
- **觀測通道**：目標回應後先讀 savedGame、moves，再由合格原席 GET。比對前後棋局及可取得的回應快照中的回合；拒絕無快照時，先做唯讀取證再同步。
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
- **觀測通道**：目標回應後先讀 savedGame、moves，再由合格原席 GET。比對前後棋局及可取得的回應快照中的回合；拒絕無快照時，先做唯讀取證再同步。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：原訊息內容與順序。
- **預期 Red**：回 200、洩漏「你好」，或回 403 但原席讀到「房外」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-54 並行重送訊息只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊重送多存一筆。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小華併行送 UUID 10、messageText=「收到」兩次。
- **觀測通道**：目標回應後先讀 savedGame、moves，再由合格原席 GET。比對前後棋局及可取得的回應快照中的回合；拒絕無快照時，先做唯讀取證再同步。
- **預期輸出**：兩次 200 且原 receipt 相等，清單依序為「你好」、「收到」，序號 1、2。
- **必須不變**：第一筆原發訊者與內容。
- **預期 Red**：GET 讀到兩筆「收到」。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-55 兩個發訊者併行取得各自順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同房併行寫入共用同一訊息序號。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：小明以 UUID 9 送「你好」，小華以 UUID 10 併行送「收到」。
- **觀測通道**：目標回應後先讀 savedGame、moves，再由合格原席 GET。比對前後棋局及可取得的回應快照中的回合；拒絕無快照時，先做唯讀取證再同步。
- **預期輸出**：兩次 200，雙方清單相同，序號恰好依序為 1、2，每筆對應回應的正確發訊者與原文。
- **必須不變**：無既有訊息；兩頁的棋步與回合保留。
- **預期 Red**：兩回應回報相同序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-56 重啟後原席原順序讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟遺失訊息或打亂同房順序。
- **前置條件**：Fixture「已有訊息」；小華 UUID 10 接著發「收到」。
- **輸入**：停止 HTTP，使用同一資料庫在 t=1 重啟；先讀保存棋局，才讓兩席同步並由原席讀聊天。
- **觀測通道**：重啟後、兩席同步前先讀 savedGame，再比對兩份同步與原席 GET。
- **預期輸出**：均 200；原房、原席、game.id、第 1 手欄 1、手數 1、in_progress、輪到小華；依序讀到小明「你好」與小華「收到」。
- **必須不變**：已確認房、席位、棋步、結果及訊息順序。
- **預期 Red**：重啟後只剩一筆訊息。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-57 到期聊天：小明、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-58 到期聊天：小華、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，新增序號 2；保存結果為 timeout，小華勝。清單為原筆加新筆，順序固定。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
- **預期 Red**：少了新訊息、lastSeenAt 有變或首讀裁定不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-59 到期聊天：小明、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-60 到期聊天：小華、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，新增序號 2，room.status=paused；保存結果為 in_progress，無勝方。清單為原筆加新筆，順序固定。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
- **預期 Red**：少了新訊息、lastSeenAt 有變或首讀裁定不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-61 到期聊天：小明、對手在線、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，全房快照 canAct=false、messages=[]、status=finished；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-62 到期聊天：小明、對手暫離、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，room.canAct=false、room.messages=[]、status=paused；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於輸入前；除同步分支所指定者外，兩席 lastSeenAt 相等。原成功訊息仍在。
- **預期 Red**：回應揭露舊聊天、改寫在線時間，或首讀裁定和預期不符。
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-63 到期聊天：小明、對手在線、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止逾期席從 GET 取得房內訊息。
- **前置條件**：Fixture「已有訊息」；小明 t=0、小華 t=26 同步。t=30 小華同步後先確認已存 timeout、小華勝。 時間固定 t=30，沒有其他測試寫入。
- **輸入**：小明用原 Bearer 在 t=30 GET messages，無 body。
- **觀測通道**：小明的 GET 回應，首次 savedGame 及 members，接著由小華 GET。
- **預期輸出**：403 ROOM_FORBIDDEN、無房內訊息；小華仍讀到原「你好」一筆。
- **必須不變**：原棋步及目標 GET 前已觀察到的保存結果、勝方、兩席時間。
- **預期 Red**：拒絕回應洩漏訊息，或首讀結果及在線時間改變。
- **需求依據**：FR-010、FR-012、FR-013

#### BE-64 到期聊天：小明、對手暫離、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止逾期席從 GET 取得房內訊息。
- **前置條件**：Fixture「已有訊息」；小明 t=0、小華 t=10 同步。t=30 先由逾期小明同步確認 paused、無續期及已存 in_progress。 時間固定 t=30，沒有其他測試寫入。
- **輸入**：小明用原 Bearer 在 t=30 GET messages，無 body。
- **觀測通道**：小明的 GET 回應，首次 savedGame 及 members，接著由小華 GET。
- **預期輸出**：403 ROOM_FORBIDDEN、無房內訊息；小華仍讀到原「你好」一筆。
- **必須不變**：原棋步及目標 GET 前已觀察到的保存結果、勝方、兩席時間。
- **預期 Red**：拒絕回應洩漏訊息，或首讀結果及在線時間改變。
- **需求依據**：FR-010、FR-012、FR-013

#### BE-65 到期同步只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期身分從同步讀取原聊天室。
- **前置條件**：Fixture「已有訊息」；小明 t=0，兩獨立房的小華分別 t=10 或 t=26 同步。
- **輸入**：t=30 小明用原憑證同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由小華 GET。
- **預期輸出**：兩案都 200、canAct=false、messages=[]。小華 t=10 時 paused、無勝方；t=26 時 finished，保存 timeout、小華勝。小華 GET 仍讀到「你好」。
- **必須不變**：原棋步、兩席及最後在線時間。
- **預期 Red**：小明快照包含原訊息或時間被續期。
- **需求依據**：FR-010、FR-013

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
| FR-002 | US1 | BE-04、BE-09、FE-06、FE-08 |
| FR-003 | US1 | BE-06、BE-07、FE-01 |
| FR-004 | US1 | BE-10、FE-01、FE-02、FE-07 |
| FR-005 | US1、US2 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、BE-24、DB-06、DB-07、DB-08、DB-09、DB-10、BE-27、BE-28、BE-29、BE-30、BE-35 |
| FR-006 | US1 | BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、FE-01 |
| FR-007 | US1 | BE-08、BE-09、FE-08 |
| FR-008 | US2 | DB-11、DB-12、BE-32、BE-38、BE-42、BE-45、FE-10 |
| FR-009 | US2 | DB-06、BE-27、BE-28、BE-36、FE-09 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-25、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-44、BE-45、BE-46、BE-47、BE-48、FE-09、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、BE-63、BE-64、BE-65 |
| FR-011 | US2、US3 | BE-25、BE-26、BE-44、FE-09、BE-56 |
| FR-012 | US3 | BE-49、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、BE-63、BE-64、FE-11 |
| FR-013 | US3 | BE-49、BE-50、BE-51、BE-52、BE-53、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、BE-63、BE-64、BE-65、FE-11 |
| FR-014 | US3 | FE-12 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-25、BE-44、FE-09、BE-49、BE-54、BE-55、BE-56、FE-11 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-06、BE-07、BE-11、BE-12、DB-16、DB-17、BE-26、BE-31、BE-34、BE-37、BE-41、BE-43、BE-45、BE-46、BE-47、BE-48、BE-54、BE-55、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-11 |
| SC-004 | US2、US3 | BE-56 |
| SC-005 | US3 | BE-52、BE-53、FE-11 |

後端獨立驗證精確拒絕、併行、收據、保存及時鐘邊界；雙頁不提供寫入歸因。原模式、視覺及 2 秒畫面條件只由前端驗證，API 沒有對應觀測。聊天標記的字面呈現由 UI 測，後端訊息回讀只提供原文。

## 風險與未涵蓋

- HTTP 參考流程啟動 online profile，定時器可能先評估。HTTP 案可斷言傳輸、權限、回應及回應後已保存值，無法單靠此證據歸因。無 HTTP 的 Store 評估案例可獨立觸發評估。聊天命令沒有已查證的等價 Store 入口。
- 交易失敗中斷、回應遺失後的恢復只透過相同操作重送、併行與資料恢復觀察。缺少可確定位置的公開故障注入；特定半途失敗的回滾尚未證明。
- 同機、人機保留模式按可查證的落子與輪替驗證，研究未提供電腦策略規格。
- 畫面識別器、聊天送出按鈕文字、連線競態下錯誤優先序未列合約。使用可見行為與適用代碼集合。

- BE-01／02 的已知房 ID 不能枚舉另建且未回傳的房；原操作收據及已知房的席位維持原斷言。
- BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-39、40、42、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、BE-46、BE-47、BE-48 的 HTTP 可驗回應後狀態。排程可能在目標前或回應至首讀之間提交同一裁定；固定時鐘及暫停前景請求無法隔離背景。聊天沒有可確認的公開 Store 命令，BE-57、BE-58、BE-59、BE-60、BE-61、BE-62 不主張裁定寫入歸因。BE-63、59 僅覆蓋已確立狀態的 GET；尚未評估前的首次 GET 缺排程隔離。savedGame=in_progress 無法證明已持久寫入 paused。Store 回傳 paused 也只證明回傳值；BE-28、34～36、38、40、54～55、57 的 paused 保存缺獨立唯讀房狀態。離席者在 members 消失，無法直接讀其離席後的 lastSeenAt。
