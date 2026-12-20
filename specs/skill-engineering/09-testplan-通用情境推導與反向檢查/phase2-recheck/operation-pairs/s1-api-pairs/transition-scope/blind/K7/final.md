# Test Plan: 四子棋線上雙人對戰

**Spec**: specs/001-connect-four-online/spec.md  
**Plan**: specs/001-connect-four-online/plan.md

## 測試範疇

- **規劃依據**：spec.md、plan.md、techstack.md、research.md、OpenAPI、D1～D4 資料模型及 UI 規劃。
- **納入**：三個 User Story 的受保護結果、原模式回歸、MySQL 持久一致性、雙前景頁同步門檻。
- **不納入**：
  - 公開配對、會員、排行、對戰技能、線上再戰或單方重開、跨裝置接管和歷史清單，依 spec.md 的 Out of Scope。FR、NFR、SC 均有案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 提供有權雙席、可觀測的棋局與已確認棋步。 |
| 2 | US2 離線後在期限內續局 | US1 | 從有權雙席及已確認第一手開始，比較原位與終局。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 對同一棋局驗證聊天不動盤及到期後的讀寫限制。 |

- US2 沿用 US1 的已確認棋步；US3 沿用 US2 的期限與返回前提。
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
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | 公開 Store 與真 MySQL、HTTP 整合，使用 JUnit 5、Spring Boot Test、Testcontainers、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Chromium 畫面、雙頁驗收，使用 Playwright Chromium | `npm --prefix connect-four/frontend run test:e2e` |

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
| OnlineRoomStore.play、leave、sync | D1、D2、D3 | US2 的獨立 Store 命令案例用原憑證雜湊、原輪次與收據，於無 HTTP 環境核對操作的提交效果 | Bearer 解析及 HTTP 映射；命令實作效果待案例證實 |
| OnlineRoomService.play、leave、sync | B2、B3 | 具原 Authorization 入參的候選 | 參考宣告未證實可在排程外以同一交易獨立組裝，採 HTTP 保留接線，採 Store 隔離保存效果 |
| OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot、away、expired | B2、B3 | 記憶體時間、行棋、認輸或裁定的候選 | 無公開證據可完成原席授權、收據或持久提交 |

依 research §3 的公開宣告，`savedGame`、`moves`、`members` 為唯讀首查。HTTP 整合保留原傳輸與授權。排程及 `assessRooms` 可代寫裁定，其他席位同步、落子、離房、發訊或重播也可先保存裁定；同步還能續期。這些命令均不得置於目標操作與首讀間。評估案例以評估為目標；建房、入席與直接存棋只用於建立前提。Store 命令依上述獨立環境使用，業務效果待案例證實。

### US3 在同一房間交換訊息

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁聊天室、文字內容、重整 | F4 | 原字串、發訊者、順序、可見權限 | 拒絕時是否曾寫入再修復 |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages | B4、D4 | 發訊、權限、排序、持久讀回 | 研究沒有可確認的公開 Store 聊天方法；不能單靠 HTTP 排除排程先裁定 |
| POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members | B3、D2、D3 | 受限快照與首次唯讀棋局、最後在線 | sync 是可能另寫狀態的命令；Store 讀取不觀察聊天收據 |

## 測試資料與環境

### 環境

- **資料庫**：每案從隔離的 MySQL 8.4 `connect_four_test` 空資料開始並套用遷移；同案重啟 HTTP 沿用資料庫。獨立 Store 使用同一隔離 MySQL 的連線，該組案例不啟動 HTTP 應用。
- **識別**：小明、小華、小美持各自高熵 Bearer。Store 使用相同原 Bearer 的雜湊及規範化動作、目標、輸入的請求摘要；成功與重送使用同一摘要。Store 基線房、席位及棋局 ID 分別以 UUID 91、92／93、94 傳入，從公開回傳或唯讀結果確認。UUID n 指有效固定值 `40000000-0000-4000-8000-0000000000nn`，nn 為十進位兩位的 n；多手棋使用每手不同 UUID（100 起，用末十二位表示）；房、棋局、會員 ID 取自成功回應或 Store 建立時的識別值。
- **時間**：邊界案例 t=0 固定 2026-12-13T00:00:00Z，t 為相對秒，微秒依 D3。需要 HTTP 期限基線時，開局後兩席在 t=0 各同步一次。Store 期限基線用回讀的原兩席 t=0。無關時間的後端案例維持 t=0。research.md §3–4 證實參考環境可控制 Clock、跨 HTTP 重啟與注入資料連線。HTTP 排程的實際啟用與隔離未經驗證。獨立 Store 案在未啟動 HTTP context、排程或雙頁的隔離 MySQL 執行，依 research §3–4 以公開連線來源建 Store。移鐘前唯讀確認原棋步、裁定與兩席時間；移鐘後先執行目標操作，回傳或拒絕後立即用獨立讀取首查，首讀前無其他命令或評估。
- **先手**：受控先手預設小明，準備案例另以小華驗證另一合法輸出。紅黃席與原會員 ID 取自建房、入房回應。
- **雙頁**：測試用 Chromium 的兩個獨立瀏覽器情境，以原頁重整保留原席。瀏覽器連正式測試 HTTP 與獨立資料庫，測試前後端埠採 research.md §2 的 5194、8194。候選服務與畫面尚待開發。
- **同步量測**：兩頁連線並在前景，在同一主機、不加網路延遲、使用實際時鐘與前景每秒同步。以共用單調時基從小明落子成功確認到小華畫面出現新棋及回合記錄一次時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 小明房 | PLAN01、小明原席 | 依 DB-01 對公開 Store 以 PLAN01 及小明身分建房。 | US1 DB-01 之後 |
| 小明房 | 小明獨占等候房 | 小明 UUID 1、nickname=小明，POST /api/online/rooms；保存回傳 ID 與房碼。 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華未準備 | 在「小明房」用 UUID 2、nickname=小華、原 code，POST /api/online/rooms/join。 | US1 BE-03 之後 |
| 空盤對局 | 雙席、空棋盤、小明先手 | 在「雙席等候」分別以 UUID 4、5 POST /api/online/rooms/{roomId}/ready。 | US1 BE-07 之後 |
| 一手棋局 | 欄 1 底格小明棋，輪到小華 | 在「空盤對局」用 UUID 7、原 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves；畫面案可用「線上雙人」建房、加入、雙方準備，小明按欄 1。 | HTTP 自 US1 BE-10；雙頁自 US1 FE-01，均於該案之後 |
| 雙頁等候 | 小明、小華在原兩頁，雙席未準備 | 依 FE-01 前兩步由兩個原頁建房、以所見房碼加入並保留頁面。 | US1 FE-01 之後 |
| 七手終局 | 小明直連四獲勝 | 在「空盤對局」以新操作 UUID 依序交替下 1,2,1,2,1,2,1，從首手起手數遞增。 | US1 BE-18 之後 |
| Store 一手棋局 | 小明先手，第一手欄 1，原兩席 t=0，具第 1 手收據 | 依「Store 小明房」在 t=0 加小華黃席並以公開 ready 讓兩席開局，接著以小明原憑證雜湊、UUID 7、原摘要與原 gameId 呼叫 play（第 1 手欄 1），記錄收據及唯讀基線。 | US2 DB-03 之後 |
| Store 在線對手 | 一手棋局，小明 t=0、小華 t=26，未終局 | 由「Store 一手棋局」持小華原雜湊於 t=26 同步，唯讀兩席時間與原棋局。 | US2 DB-04 之後 |
| Store 暫離對手 | 一手棋局，小明 t=0、小華 t=10，未終局 | 由「Store 一手棋局」持小華原雜湊於 t=10 同步，唯讀兩席時間與原棋局。 | US2 DB-05 之後 |
| HTTP 期限時序 | 第一手欄 1，原兩席 t=0 | 由「一手棋局」在 t=0 分別以原 Bearer 同步，保存原第 1 手收據與唯讀基線。 | US2 BE-25 之後 |
| HTTP 在線對手 | 小明 t=0、小華 t=26，一手且未終局 | 由「HTTP 期限時序」只讓小華於 t=26 用原 Bearer 同步，唯讀原狀。 | US2 BE-26 之後 |
| HTTP 暫離對手 | 小明 t=0、小華 t=10，一手且未終局 | 由「HTTP 期限時序」只讓小華於 t=10 用原 Bearer 同步，唯讀原狀。 | US2 BE-26 之後 |
| 已有訊息 | 一手棋局及小明「你好」一筆 | 在「一手棋局」以小明 UUID 9、messageText=你好 POST /api/online/rooms/{roomId}/messages，保留原 receipt。 | US3 BE-47 之後 |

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

#### BE-06 第一席準備只更新該席

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止僅一席準備便提早開局。
- **前置條件**：Fixture「雙席等候」。
- **輸入**：小明以原 Bearer 送 UUID 4。
- **觀測通道**：HTTP 回應後先讀 `members(roomId)`、`savedGame(roomId)`，其間不送第二次準備。
- **預期輸出**：200，room.status=waiting，小明 ready=true；沒有已存棋局。
- **必須不變**：小華仍未準備、兩席會員 ID 與座位保留。
- **預期 Red**：首讀已有棋局或小華被標為已準備。
- **需求依據**：FR-003、US1-3

#### BE-07 雙席準備只建立一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止同時與重複準備建立多局。
- **前置條件**：Fixture「雙席等候」。
- **輸入**：小明 UUID 4、小華 UUID 5 併行準備，小華同 UUID 重送，以兩個獨立房分別控制小明與小華先手；原樣重送後另以小明 UUID 11 提交新準備。
- **觀測通道**：三回應和 `savedGame(roomId)`。 對原樣重送及新準備各自讀 `savedGame` 後才執行下個操作。
- **預期輸出**：三次 200，小華兩份收據相等。已開局快照與已存棋局 ID 一致，盤面 42 格空、手數 0，當前會員與受控先手一致。 新準備的回應狀態依 OpenAPI 可為 200 或 409 ROOM_UNAVAILABLE；兩次追加操作後的既有 gameId、空盤及先手都與開局時相同。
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
- **觀測通道**：兩次 HTTP 回應。 離開回應後先確定 `members(roomId)` 為空，再試原碼。
- **預期輸出**：離開 200；加入 404，code 等於 ROOM_NOT_FOUND。 首讀沒有有效席位。
- **必須不變**：無。離開會移除唯一有效席位。
- **預期 Red**：舊碼加入回 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-10 合法落子依重力換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止首手未落在最低空格或未交棒。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明 UUID 7，原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：200，lastMove 為欄 1 底列 1 的小明棋；棋盤恰好一顆，moveCount=1、turnNumber=2、currentMemberId 為小華，保存第 1 手欄 1。
- **必須不變**：先手、小明小華的原會員 ID 與棋局 ID。 原兩席最後在線皆維持 t=0。
- **預期 Red**：棋子出現在第 6 列。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-11 同一落子併行重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一手併行重送重複保存。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明兩次併行送 UUID 7、原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：兩次 200 且 receipt 相等；只保存第 1 手欄 1。兩快照手數 1，新行棋者小華。
- **必須不變**：棋局 ID、先手與結果 in_progress。 原兩席最後在線皆維持 t=0。
- **預期 Red**：保存兩手或出現不同收據。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-12 不同操作競爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止兩個不同操作同時占用一個手數。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明用 UUID 7 和 8 併行，分別送原 gameId、turnNumber=1、columnNumber=1 和 2。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：恰好一次 200，另一次 409（手數已變且已換手，觀察 code 為 STALE_TURN 或 WRONG_TURN）；只存成功收據的那一欄。
- **必須不變**：先手及結果 in_progress。 原兩席最後在線皆維持 t=0。
- **預期 Red**：兩次都確認。
- **需求依據**：FR-005、FR-016

#### BE-13 拒絕錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤玩家的請求被確認。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小華 UUID 8，原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：409，code 等於 WRONG_TURN。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。 原兩席最後在線皆維持 t=0。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-14 拒絕舊手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊手數的請求被確認。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：小華 UUID 8，原 gameId、turnNumber=1、columnNumber=2。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：409，code 等於 STALE_TURN。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。 原兩席最後在線皆維持 t=0。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-15 拒絕舊棋局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊棋局的請求被確認。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明 UUID 8，UUID 95 當 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：409，code 等於 STALE_TURN。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。 原兩席最後在線皆維持 t=0。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-16 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄的請求被確認。
- **前置條件**：Fixture「空盤對局」；交替落六手欄 3，以唯讀查詢記錄原值。
- **輸入**：小明 UUID 8，原 gameId、turnNumber=7、columnNumber=3。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：409，code 等於 COLUMN_FULL。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。 原兩席最後在線皆維持 t=0。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-17 拒絕越界

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界的請求被確認。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明 UUID 8，原 gameId、turnNumber=1，分案測 columnNumber=0 與 8。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：400，code 等於 INVALID_COLUMN。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。 原兩席最後在線皆維持 t=0。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-18 直連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「直連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,1,2,1,2,1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：第 7 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=7，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 首次唯讀的完整棋步等於列出的欄序及手數，包含終局那一手。
- **必須不變**：同一棋局、先手及第 6 手前累積的棋步位置。 原兩席最後在線皆維持 t=0。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。 少保存最後一手亦失敗。
- **需求依據**：FR-006、US1-6

#### BE-19 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「橫連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,1,2,2,3,3,4。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：第 7 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=7，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 首次唯讀的完整棋步等於列出的欄序及手數，包含終局那一手。
- **必須不變**：同一棋局、先手及第 6 手前累積的棋步位置。 原兩席最後在線皆維持 t=0。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。 少保存最後一手亦失敗。
- **需求依據**：FR-006、US1-6

#### BE-20 左低右高斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「左低右高斜連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,2,3,5,3,3,4,5,4,6,4,4。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：第 13 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=13，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 首次唯讀的完整棋步等於列出的欄序及手數，包含終局那一手。
- **必須不變**：同一棋局、先手及第 12 手前累積的棋步位置。 原兩席最後在線皆維持 t=0。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。 少保存最後一手亦失敗。
- **需求依據**：FR-006、US1-6

#### BE-21 左高右低斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「左高右低斜連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 7,6,6,5,3,5,5,4,3,4,2,4,4。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：第 13 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=13，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 首次唯讀的完整棋步等於列出的欄序及手數，包含終局那一手。
- **必須不變**：同一棋局、先手及第 12 手前累積的棋步位置。 原兩席最後在線皆維持 t=0。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。 少保存最後一手亦失敗。
- **需求依據**：FR-006、US1-6

#### BE-22 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「滿盤無連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 7,4,7,6,1,7,6,7,4,3,2,4,5,7,7,2,4,4,2,5,4,2,6,1,2,1,2,5,3,6,3,5,3,6,1,3,5,1,1,3,5,6。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：第 42 手回 200，room.status=finished，game.result=draw，winnerMemberId=null、moveCount=42，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 首次唯讀的完整棋步等於列出的欄序及手數，包含終局那一手。
- **必須不變**：同一棋局、先手及第 41 手前累積的棋步位置。 原兩席最後在線皆維持 t=0。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。 少保存最後一手亦失敗。
- **需求依據**：FR-006、US1-6

#### BE-23 末格連四優先

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「末格連四優先」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 6,4,2,2,3,3,6,6,7,2,6,4,6,5,7,6,7,4,3,3,3,1,4,7,1,1,3,7,7,4,2,4,2,2,1,1,5,5,5,1,5,5。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：第 42 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小華 ID、moveCount=42，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 首次唯讀的完整棋步等於列出的欄序及手數，包含終局那一手。
- **必須不變**：同一棋局、先手及第 41 手前累積的棋步位置。 原兩席最後在線皆維持 t=0。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。 少保存最後一手亦失敗。
- **需求依據**：FR-006、US1-6

#### BE-24 終局拒絕新落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局再接受一手。
- **前置條件**：Fixture「七手終局」。
- **輸入**：小華 UUID 8，以該 gameId 送 turnNumber=8、columnNumber=2。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。 併讀 `members(roomId)` 核對兩席最後在線。
- **預期輸出**：409，code 等於 GAME_FINISHED。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。 原兩席最後在線皆維持 t=0。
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
- **前置條件**：Fixture「雙頁等候」；兩席按準備，在空盤時保留小華同房的較低 revision 同步回應，之後小明按欄 1，讓小華先收到手數 1 的較高 revision。
- **輸入**：將保留的空盤回應交付小華頁。
- **觀測通道**：交付後、下一次新同步前，小華頁的棋盤、手數與欄按鈕。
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
- **前置條件**：Fixture「一手棋局」雙頁；小華按欄 2，兩頁均確認第 2 手。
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

#### FE-07 失效房碼顯示拒絕原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止畫面顯示錯誤的房間狀態。
- **前置條件**：環境「雙頁」；小明建房後在仍只有一席時按「離開房間」，取得原房碼。
- **輸入**：新頁小美填暱稱小美及原房碼並按「加入房間」。
- **觀測通道**：該頁顯示及房間狀態，於下一次有效更新前觀察。
- **預期輸出**：顯示「找不到房間，或房碼已失效」，沒有進入等候房。
- **必須不變**：無，輸入前小美尚未入房。
- **預期 Red**：顯示已入房或只顯示房滿。
- **需求依據**：FR-002、US1-2

#### FE-08 其他房的同步回應不能覆蓋本房

- **類型**：TDD Slice
- **介面／seam**：F2／房間同步畫面
- **意圖**：防止畫面顯示錯誤的房間狀態。
- **前置條件**：Fixture「一手棋局」雙頁；小華已見 1 手，另用獨立新頁建不同房並取得該房公開同步回應。
- **輸入**：交付另外一房的快照給小華頁。
- **觀測通道**：該頁顯示及房間狀態，於下一次有效更新前觀察。
- **預期輸出**：本房仍見原房碼、1 手、原座位及小華回合。
- **必須不變**：操作前的房碼、原盤與座位。
- **預期 Red**：畫面換成另一房或失去欄 1 底格。
- **需求依據**：FR-004、US1-4

### US2 離線後在期限內續局

#### DB-03 Store 原席同步只更新來訪者

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止合法同步不能保留或更新原席。
- **前置條件**：環境「資料庫」「時間」及 Fixture「Store 小明房」；於 t=0 以小華 UUID 2 透過 Store.joinRoom 加黃席，兩席以各自原雜湊、UUID 4、5 及原摘要執行 Store.ready，控制先手為小明。以小明原雜湊、UUID 7、原摘要呼叫 Store.play（原 gameId、第 1 手欄 1），讀回一手、保存收據及兩席 t=0。
- **輸入**：小華在 t=4 用原憑證雜湊及時鐘呼叫 Store.sync。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：回到原小華席，members 顯示小華 t=4；保存結果 in_progress，無勝方。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。小明仍 t=0。
- **預期 Red**：小華仍 t=0、換席或小明被續期。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-04 依歷史在線狀態完成延後評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止遲到的評估以當下雙方皆過期覆蓋原已生效的勝負。
- **前置條件**：Fixture「Store 一手棋局」；小華以原憑證雜湊於 t=26 呼叫 Store.sync；記下無終局的基線。
- **輸入**：把 Clock 直接移到 t=56，執行一次 `assessRooms(Clock)`。
- **觀測通道**：首讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：result=timeout，winner 等於小華 ID。
- **必須不變**：棋步及最後在線小明 t=0、小華 t=26。
- **預期 Red**：讀到 void 且無勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 第一席到期時仍等待暫離對手

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`
- **意圖**：防止第一席到期時把暫離對手提前判勝。
- **前置條件**：Fixture「Store 一手棋局」；小華以原憑證雜湊於 t=10 呼叫 Store.sync；記下無終局的基線。
- **輸入**：t=30 執行一次 `assessRooms(Clock)`。
- **觀測通道**：`savedGame(roomId)`、`members(roomId)` 首讀。
- **預期輸出**：結果 in_progress，無勝方。
- **必須不變**：棋步及兩席最後在線 t=0、t=10。
- **預期 Red**：首讀為 timeout、有勝方或已作廢。
- **需求依據**：FR-010、US2-4

#### DB-06 最後一席到期後評估作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`
- **意圖**：防止雙方均逾期仍維持等待。
- **前置條件**：Fixture「Store 暫離對手」；此後無同步或其他寫入。
- **輸入**：t=40 執行一次評估。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：首讀 void，無勝方。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席最後在線 t=0、t=10。
- **預期 Red**：首讀 in_progress 或有勝方。
- **需求依據**：FR-010、US2-4

#### DB-07 雙席逾期的首次同步保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止同步返回作廢卻沒有提交。
- **前置條件**：Fixture「Store 暫離對手」；仍未保存終局。
- **輸入**：t=40，小明用原憑證雜湊首次同步。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：受限終局對應作廢，首讀 void，無勝方。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席保留，最後在線 t=0、t=10。
- **預期 Red**：回作廢但首讀 in_progress，或小明時間改成 t=40。
- **需求依據**：FR-010、US2-4

#### DB-08 小明於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止此操作漏保存已生效的逾時勝負。
- **前置條件**：Fixture「Store 在線對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小明用原憑證雜湊對原房執行 Store.play，原 gameId、第 2 手欄 2、UUID 8 及對應摘要。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：操作拒絕，首讀 timeout、小華勝。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席保留且最後在線 t=0、t=26。
- **預期 Red**：回應或返回值表面符合，但首讀 in_progress、resignation 或 void，與已生效的小華逾時勝負不符。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-09 小華於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止此操作漏保存已生效的逾時勝負。
- **前置條件**：Fixture「Store 在線對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小華用原憑證雜湊對原房執行 Store.play，原 gameId、第 2 手欄 2、UUID 8 及對應摘要。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：操作拒絕，首讀 timeout、小華勝。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席保留且最後在線 t=0、t=26。
- **預期 Red**：回應或返回值表面符合，但首讀 in_progress、resignation 或 void，與已生效的小華逾時勝負不符。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-10 小明於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止此操作漏保存已生效的逾時勝負。
- **前置條件**：Fixture「Store 在線對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小明用原憑證雜湊對原房執行 Store.leave，UUID 6 及原房離開摘要。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：操作拒絕，首讀 timeout、小華勝。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席保留且最後在線 t=0、t=26。
- **預期 Red**：回應或返回值表面符合，但首讀 in_progress、resignation 或 void，與已生效的小華逾時勝負不符。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-11 小華於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止此操作漏保存已生效的逾時勝負。
- **前置條件**：Fixture「Store 在線對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小華用原憑證雜湊對原房執行 Store.leave，UUID 6 及原房離開摘要。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：小華離席，首讀 timeout、小華勝。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。小明仍在原席且最後在線 t=0。
- **預期 Red**：回應或返回值表面符合，但首讀 in_progress、resignation 或 void，與已生效的小華逾時勝負不符。小華仍佔席亦失敗。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-12 小明於在線對手逾期裁定情境執行sync

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止此操作漏保存已生效的逾時勝負。
- **前置條件**：Fixture「Store 在線對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小明用原憑證雜湊對原房執行 Store.sync，原房與指定時鐘。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：回應原席的終局，首讀 timeout、小華勝。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席保留且最後在線 t=0、t=26。
- **預期 Red**：回應或返回值表面符合，但首讀 in_progress、resignation 或 void，與已生效的小華逾時勝負不符。
- **需求依據**：FR-010、US2-4

#### DB-13 小明於在線對手逾期裁定情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止此操作漏保存已生效的逾時勝負。
- **前置條件**：Fixture「Store 在線對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小明用原憑證雜湊對原房執行 Store.play，原 gameId、UUID 7、原操作摘要及第 1 手欄 1，完整重送。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：讀到原收據，首讀 timeout、小華勝。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席保留且最後在線 t=0、t=26。
- **預期 Red**：回應或返回值表面符合，但首讀 in_progress、resignation 或 void，與已生效的小華逾時勝負不符。原收據改變或重做第一手亦失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-14 小明於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止此操作在等待分支寫入錯誤終局或其他違規副作用。
- **前置條件**：Fixture「Store 暫離對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小明用原憑證雜湊對原房執行 Store.play，原 gameId、第 2 手欄 2、UUID 8 及對應摘要。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：操作拒絕，首讀 in_progress、無勝方。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席保留且最後在線 t=0、t=10。
- **預期 Red**：首次讀到終局、第二手、席位消失或任一最後在線被延長。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-15 小華於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止此操作在等待分支寫入錯誤終局或其他違規副作用。
- **前置條件**：Fixture「Store 暫離對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小華用原憑證雜湊對原房執行 Store.play，原 gameId、第 2 手欄 2、UUID 8 及對應摘要。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：操作拒絕，首讀 in_progress、無勝方。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席保留且最後在線 t=0、t=10。
- **預期 Red**：首次讀到終局、第二手、席位消失或任一最後在線被延長。
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### DB-16 小明於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止此操作在等待分支寫入錯誤終局或其他違規副作用。
- **前置條件**：Fixture「Store 暫離對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小明用原憑證雜湊對原房執行 Store.leave，UUID 6 及原房離開摘要。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：操作拒絕，首讀 in_progress、無勝方。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席保留且最後在線 t=0、t=10。
- **預期 Red**：首次讀到終局、第二手、席位消失或任一最後在線被延長。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-17 小華於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止仍有資格的小華直接離房被當成返回並判其獲勝。
- **前置條件**：Fixture「Store 暫離對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小華用原憑證雜湊對原房執行 Store.leave，UUID 6 及原房離開摘要。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：小華離席，首讀 resignation、小明勝。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。小明仍在原席且最後在線 t=0。
- **預期 Red**：首讀 timeout、小華勝，與直接離房應保存的認輸不符。小華仍佔席亦失敗。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### DB-18 小明於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止此操作在等待分支寫入錯誤終局或其他違規副作用。
- **前置條件**：Fixture「Store 暫離對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小明用原憑證雜湊對原房執行 Store.sync，原房與指定時鐘。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：回應原席的等待，首讀 in_progress、無勝方。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席保留且最後在線 t=0、t=10。
- **預期 Red**：首次讀到終局、第二手、席位消失或任一最後在線被延長。
- **需求依據**：FR-010、US2-4

#### DB-19 小華於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止此操作漏保存已生效的逾時勝負。
- **前置條件**：Fixture「Store 暫離對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小華用原憑證雜湊對原房執行 Store.sync，原房與指定時鐘。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：回應原席的終局，首讀 timeout、小華勝。小華 lastSeenAt=t=30。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。原雙席及小明 t=0 保留。
- **預期 Red**：回應或返回值表面符合，但首讀 in_progress、resignation 或 void，與已生效的小華逾時勝負不符。
- **需求依據**：FR-010、US2-4

#### DB-20 小明於另一席暫離情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止此操作在等待分支寫入錯誤終局或其他違規副作用。
- **前置條件**：Fixture「Store 暫離對手」；移鐘前保有原一手、原兩席時間及 in_progress、無勝方。
- **輸入**：t=30，小明用原憑證雜湊對原房執行 Store.play，原 gameId、UUID 7、原操作摘要及第 1 手欄 1，完整重送。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：讀到原收據，首讀 in_progress、無勝方。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席保留且最後在線 t=0、t=10。
- **預期 Red**：首次讀到終局、第二手、席位消失或任一最後在線被延長。原收據改變或重做第一手亦失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-21 遲到回應仍依原期限勝負

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止此操作漏保存已生效的逾時勝負。
- **前置條件**：Fixture「Store 在線對手」；移鐘前唯讀確認已有一手、原兩席時間、in_progress、無勝方。
- **輸入**：t=56，小明用原憑證雜湊對原房執行 Store.sync，原房與指定時鐘。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：回應原席的終局，首讀 timeout、小華勝。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席保留且最後在線 t=0、t=26。
- **預期 Red**：回應或返回值表面符合，但首讀 in_progress、resignation 或 void，與已生效的小華逾時勝負不符。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-22 已保存逾時勝負後小華離席不改判

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止離席覆蓋已保存的逾時勝負。
- **前置條件**：Fixture「Store 在線對手」；t=30 先以 assessRooms 保存 timeout、小華勝，再唯讀確認兩席、原棋步及該終局。
- **輸入**：t=31，小華用原憑證雜湊對原房執行 Store.leave，UUID 6 及原房離開摘要。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：小華離席，首讀 timeout、小華勝。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。小明仍在原席且最後在線 t=0。
- **預期 Red**：回應或返回值表面符合，但首讀 in_progress、resignation 或 void，與已生效的小華逾時勝負不符。小華仍佔席亦失敗。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-25 原位同步建立可重現的期限基線

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止原憑證同步時以不同基準更新原席。
- **前置條件**：Fixture「一手棋局」；時鐘固定 t=0。
- **輸入**：小明及小華依序以各自原 Bearer 同步，不送 body。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：兩次 200、同一房與各自原席、game.moveCount=1、currentMemberId 為小華。members 兩席 lastSeenAt=t=0。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。
- **預期 Red**：回不同席、空盤或 lastSeenAt 偏離 t=0。
- **需求依據**：FR-010、FR-011、US2-3

#### BE-26 同步可在期限前原位返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚差一微秒才到期就拒絕原身分返回。
- **前置條件**：Fixture「HTTP 期限時序」；小華在 t=26 同步；停止服務，在同一資料庫重啟。
- **輸入**：t=29.999999，小明用原 Bearer 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，room.status=playing，youMemberId=小明 ID，原 gameId、moveCount=1、currentMemberId=小華，canAct=true；小明 lastSeenAt=t=29.999999。
- **必須不變**：小華最後在線 t=26、舊棋步和原座位。
- **預期 Red**：改發新席位或只給受限快照。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-27 房碼無法接管原座位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證憑房碼取得原會員席位。
- **前置條件**：Fixture「HTTP 期限時序」，t=6；小美只知道房碼與測試觀測用房間 ID。
- **輸入**：小美使用自己的 Bearer、UUID 3、暱稱小美以房碼加入，再嘗試同步。
- **觀測通道**：收到加入拒絕後先查 `members(roomId)`，再用小美憑證同步並查成員。
- **預期輸出**：加入遭 409 拒絕，同步 403 ROOM_FORBIDDEN；小美不在成員清單。
- **必須不變**：兩個原成員與座位。
- **預期 Red**：同步回 200 且回傳原席。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-28 落子於暫離門檻前

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止五秒門檻前錯誤拒絕落子。
- **前置條件**：Fixture「HTTP 期限時序」；小華 t=4 同步。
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
- **前置條件**：Fixture「HTTP 期限時序」；小華 t=4 同步。
- **輸入**：t=5，小華 UUID 8，原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_PAUSED，首讀仍只有第 1 手；小華再同步看到 paused 與原棋盤。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；除同步分支所指定者外，兩席 lastSeenAt 相等。
- **預期 Red**：門檻時存下第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-30 小明於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 在線對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，由小明送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-31 小華於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 在線對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_FINISHED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-32 小明於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 在線對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-33 小華於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 在線對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，原離席成功，小華席次已釋出；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存棋步與小明席次保留；確認小華已離席，不以 members 讀離席者時間。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-34 小明於在線對手逾期裁定情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 在線對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，小明以原 Bearer 同步，不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。 小明的受限快照 messages=[]。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、US2-4

#### BE-35 小明於在線對手逾期裁定情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 在線對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，小明以原 Bearer 完整重送 UUID 7、第 1 手欄 1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=finished、canAct=false；savedGame 的 result 與 winner 為 timeout、小華 ID。 小明的受限快照 messages=[]。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-36 小明於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 暫離對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，由小明送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-37 小華於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 暫離對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_PAUSED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### BE-38 小明於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 暫離對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-39 小華於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 暫離對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、離席成功；保存結果為 resignation，小明 ID。
- **必須不變**：小明最後在線 t=0 及第 1 手原位；小華已離席。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### BE-40 小明於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 暫離對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，小明以原 Bearer 同步，不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=paused、canAct=false、game.moveCount=1；保存結果為 in_progress，無勝方。 小明的受限快照 messages=[]。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-41 小華於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 暫離對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，小華以原 Bearer 同步，不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=finished、game.winnerMemberId=小華 ID；members 讀到小華 lastSeenAt=t=30，savedGame 結果為 timeout、小華 ID。
- **必須不變**：小明最後在線 t=0、原棋步與座位。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-42 小明於另一席暫離情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 暫離對手」；只移鐘並送此目標請求，其他客戶端請求皆停止。
- **輸入**：t=30，小明以原 Bearer 完整重送 UUID 7、第 1 手欄 1。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、原 receipt、room.status=paused、canAct=false；保存結果為 in_progress，無勝方。 小明的受限快照 messages=[]。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-43 正常對局的原席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中離席沒有保存認輸結果。
- **前置條件**：Fixture「HTTP 期限時序」，t=1 從小明原憑證送操作。
- **輸入**：小明 UUID 6 離開；後續原樣重送。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。另比對離開兩次的回應。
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
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=finished，canAct=false，game.result=timeout，winnerMemberId=小華；首讀保存相同裁定。 小明的受限快照 messages=[]。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=26。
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
- **必須不變**：7 手棋步及原勝方。 小華原席位及其最後在線保留。
- **預期 Red**：保存結果變成 resignation。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### BE-46 雙席逾期的同步只提供作廢快照

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止雙方均逾期仍顯示行棋或錯判勝方。
- **前置條件**：Fixture「HTTP 期限時序」；小華 t=10 同步，隨後兩席皆不返回。
- **輸入**：t=40，小明以原 Bearer 同步，不送 body。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：200，status=finished、game.result=void、winnerMemberId=null、canAct=false、messages=[]；保存結果同為 void。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席時間 t=0、t=10。
- **預期 Red**：顯示有勝方、恢復操作資格或首讀未作廢。
- **需求依據**：FR-010、FR-013、US2-4

#### FE-09 隔離後從原頁返回並觀察逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原分頁重整、等待與終局
- **意圖**：防止原頁失去續局或合理終局。
- **前置條件**：Fixture「一手棋局」；環境「雙頁」及「時間」，原頁都採實際建立並保存自己的席位。
- **輸入**：
  1. 確認小明最後一次成功同步為 t=0，隔離小明頁，觀察小華 t=4 成功同步及 t=5 收到更新，嘗試按欄 2。
  2. 確認小華 t=24 成功同步，恢復小明連線並重整原頁，使原頁第一筆成功同步為 t=25。
  3. t=25 的回應完成後再次隔離小明頁，確認小華 t=51 成功同步，再於 t=55 取得同步結果。
- **觀測通道**：兩頁畫面、欄按鈕、棋盤及所列公開同步的接受時點；首末步之間核對小明無其他成功同步。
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

#### BE-47 訊息的字數與原文保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止按 UTF-16 長度錯誤拒絕合規 Unicode 碼位。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：各用獨立房，分別以同一原席發送 1、99、100 個「😀」，UUID 9。
- **觀測通道**：發訊回應、原席 GET 及 `savedGame(roomId)`。 在任何後續同步前讀 `savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：均 200，messages 恰好一筆，原文與暱稱相等，sequenceNumber=1。
- **必須不變**：原棋步與行棋者保留。 原棋步、結果及兩席最後在線維持操作前的值。
- **預期 Red**：100 個 emoji 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、FR-015、US3-1

#### BE-48 拒絕MESSAGE_BLANK

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小明以 UUID 10 發送兩個 ASCII 空格。
- **觀測通道**：HTTP 回應；立即由原席 GET，讀 `savedGame(roomId)`。 在任何後續同步前讀 `savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：400，code 等於 MESSAGE_BLANK。
- **必須不變**：只保留原本那一筆訊息、原棋步與結果。 原棋步、結果及兩席最後在線維持操作前的值。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-49 拒絕MESSAGE_TOO_LONG

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小明以 UUID 10 發送101 個「好」。
- **觀測通道**：HTTP 回應；立即由原席 GET，讀 `savedGame(roomId)`。 在任何後續同步前讀 `savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：400，code 等於 MESSAGE_TOO_LONG。
- **必須不變**：只保留原本那一筆訊息、原棋步與結果。 原棋步、結果及兩席最後在線維持操作前的值。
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
- **觀測通道**：小美 HTTP 回應、原身分 GET。 在任何後續同步前讀 `savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：原訊息內容與順序。 原棋步、結果及兩席最後在線維持操作前的值。
- **預期 Red**：回 200 或揭露「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-52 並行重送訊息只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊重送多存一筆。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小華併行送 UUID 10、messageText=「收到」兩次。
- **觀測通道**：兩次回應、原身分 GET。 在任何後續同步前讀 `savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：兩次 200 且原 receipt 相等，清單依序為「你好」、「收到」，序號 1、2。
- **必須不變**：第一筆原發訊者與內容。 原棋步、結果及兩席最後在線維持操作前的值。
- **預期 Red**：GET 讀到兩筆「收到」。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-53 兩個發訊者併行取得各自順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同房併行寫入共用同一訊息序號。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：小明以 UUID 9 送「你好」，小華以 UUID 10 併行送「收到」。
- **觀測通道**：兩次回應，雙方各 GET 一次。 在任何後續同步前讀 `savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：兩次 200，雙方清單相同，序號恰好依序為 1、2，每筆對應回應的正確發訊者與原文。
- **必須不變**：無既有訊息；兩頁的棋步與回合保留。 原棋步、結果及兩席最後在線維持操作前的值。
- **預期 Red**：兩回應回報相同序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-54 重啟後原席原順序讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟遺失訊息或打亂同房順序。
- **前置條件**：Fixture「已有訊息」；小華 UUID 10 接著發「收到」。
- **輸入**：停止 HTTP 再用同一資料庫重啟，t=1 小華以原身分先讀訊息，再由兩席同步。
- **觀測通道**：第一筆 GET 回應、接著兩份同步快照。
- **預期輸出**：各為 200，原房與原席 ID 相同，棋步及手數仍為第 1 手欄 1；按序讀到小明「你好」及小華「收到」。
- **必須不變**：已確認房、席位、棋步、結果及訊息順序。
- **預期 Red**：重啟後只剩一筆訊息。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-55 到期聊天：小明、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED，無聊天內容；首讀 timeout、小華勝；小華唯讀清單只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=26。原成功訊息仍在。
- **預期 Red**：拒絕但清單多一筆、續期或未保存應生效的裁定。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-56 到期聊天：小華、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，收據的新訊息序號 2；首讀 timeout、小華勝；小華唯讀清單為原筆加新筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=26。原成功訊息仍在。
- **預期 Red**：發送成功但缺第 2 筆、續期或首讀未保存裁定。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-57 到期聊天：小明、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED，無聊天內容；首讀 in_progress、無勝方；小華清單只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=10。原成功訊息仍在。
- **預期 Red**：提前終局、續期或清單多一筆。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-58 到期聊天：小華、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，收據的新訊息序號 2；首讀 in_progress、無勝方；小華清單為原筆加新筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=10。原成功訊息仍在。
- **預期 Red**：發送使小華恢復在線、提前終局、或成功卻未新增訊息。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-59 到期聊天：小明、對手在線、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，room.canAct=false、messages=[]、status=finished；首讀 timeout、小華勝。小華清單只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=26。原成功訊息仍在。
- **預期 Red**：受限快照洩漏、原收據改變、重寫訊息或在線，或未保存應生效裁定。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-60 到期聊天：小明、對手暫離、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天在此權限分支中破壞原裁定或資料權限。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，room.canAct=false、messages=[]、status=paused；首讀 in_progress、無勝方。小華清單只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=10。原成功訊息仍在。
- **預期 Red**：受限快照洩漏、原收據改變、重寫訊息或在線，或提前裁定。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-61 到期聊天：小明、對手在線、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止已到期原席從聊天 GET 取得原訊息或引入不允許的寫入。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息；小華清單恰好只有原筆。記下首讀裁定，排程可能於此時獨立提交 timeout、小華勝。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=26。原成功訊息仍在。
- **預期 Red**：逾期者取得訊息或其期限被延長；首讀 timeout 本身無法識別寫入者。
- **需求依據**：FR-010、FR-012、FR-013、US3-2

#### BE-62 到期聊天：小明、對手暫離、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止已到期原席從聊天 GET 取得原訊息或引入不允許的寫入。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息；首讀 in_progress、無勝方；小華清單恰好只有原筆。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=10。原成功訊息仍在。
- **預期 Red**：逾期者取得訊息、續期或首讀出現提前終局。
- **需求依據**：FR-010、FR-012、FR-013、US3-2

#### BE-63 到期同步只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期身分從同步讀取原聊天室。
- **前置條件**：Fixture「已有訊息」；小華 t=10 同步，確認小明最後在線 t=0、尚未有終局。
- **輸入**：t=30 小明用原憑證同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由小華 GET。
- **預期輸出**：200，status=paused、canAct=false、messages=[]；首讀 in_progress、無勝方，小華 GET 仍讀到「你好」。
- **必須不變**：已存第 1 手欄 1、先手、棋局 ID 與保留席次等於操作前；兩席最後在線仍是 t=0、t=10。
- **預期 Red**：受限快照洩漏、提前終局或小明成功續期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-64 期限前聊天讀取維持棋局與在線時間

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止讀取訊息順帶確認在線或寫入棋局。
- **前置條件**：Fixture「已有訊息」；兩席最後確認在線 t=0，首讀一手棋局、無勝方。
- **輸入**：t=4，小華以原 Bearer GET 清單。
- **觀測通道**：操作回傳或拒絕後，依序唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，並讀取本案指定的操作回傳。
- **預期輸出**：200，只有小明「你好」、sequenceNumber=1。
- **必須不變**：原 gameId、先手及恰好第一手欄 1 保留。兩席及最後在線 t=0、結果 in_progress、無勝方。
- **預期 Red**：讀取成功但把小華時間改成 t=4 或變更棋步。
- **需求依據**：FR-010、FR-012、FR-015、US3-1

#### FE-11 兩席通訊、原頁重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4／房內聊天與房外訊息讀取
- **意圖**：防止雙頁聊天不能依原順序恢復並隔離房外。
- **前置條件**：Fixture「一手棋局」；兩個原頁已看到該手，另開小美新頁。
- **輸入**：
  1. 小明在聊天送「你好」。
  2. 小華送「收到」。
  3. 先確認兩頁皆有兩筆，再重整小華原頁，期間不再發訊，等待顯示原房。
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
| FR-002 | US1 | BE-04、BE-09、FE-06、FE-07 |
| FR-003 | US1 | BE-06、BE-07、FE-01 |
| FR-004 | US1 | BE-10、FE-01、FE-02、FE-08 |
| FR-005 | US1、US2 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、BE-24、DB-08、DB-09、DB-14、BE-28、BE-29、BE-30、BE-31、BE-36 |
| FR-006 | US1 | BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、FE-01 |
| FR-007 | US1 | BE-08、BE-09 |
| FR-008 | US2 | DB-11、DB-17、DB-22、BE-33、BE-39、BE-43、BE-45、FE-10 |
| FR-009 | US2 | DB-15、BE-28、BE-29、BE-37、FE-09 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、BE-25、BE-26、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-44、BE-45、BE-46、FE-09、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、BE-63、BE-64 |
| FR-011 | US2、US3 | DB-03、BE-25、BE-26、BE-27、BE-44、FE-09、BE-54 |
| FR-012 | US3 | BE-47、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、BE-64、FE-11 |
| FR-013 | US2、US3 | BE-46、BE-47、BE-48、BE-49、BE-50、BE-51、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、BE-63、FE-11 |
| FR-014 | US3 | FE-12 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-21、BE-26、BE-44、FE-09、BE-47、BE-52、BE-53、BE-54、BE-64、FE-11 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-07、BE-11、BE-12、DB-10、DB-13、DB-16、DB-20、DB-22、BE-27、BE-32、BE-35、BE-38、BE-42、BE-43、BE-45、BE-52、BE-53、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-11 |
| SC-004 | US3 | BE-54 |
| SC-005 | US3 | BE-50、BE-51、FE-11 |

FR-005、FR-007、FR-016、SC-003、SC-004 的需求斷言由後端作精確請求、首次唯讀或重啟後持久讀回，雙頁旅程觀察可見盤面與行棋控制。FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 由前端驗證純文字呈現、原模式、樣式、兩頁流程與時間，因其需讀取實際頁面。

## 風險與未涵蓋

- HTTP 參考流程啟動 online profile，定時器可能先評估。BE-30～BE-35、BE-44 與雙逾期同步整合案保護傳輸、權限、回應及已保存值。公開 Store 隔離案保護同資格與時點的提交效果。聊天 BE-55、BE-56、BE-59 缺少可等價隔離的發訊與重播命令，timeout 的寫入者無法從首讀辨識。BE-61 的 GET 是唯讀合約，看到排程可能獨立保存的 timeout 無法單憑首讀歸因或證明 GET 未寫入。BE-62、BE-64 分別從等待不提前終局與門檻前無續期取證。
- 參考 `members` 只列有效席位，BE-33、BE-39 及其 Store 案無法從該查詢讀到已離席者的最後在線時間；錯誤恢復在線造成的裁定由首讀結果與勝方檢查。
- BE-01、BE-02 的已知房間與收據可以比對；缺少公開列舉以識別從未回傳 ID 的額外房間。
- FE-02 及異房快照案例需能確認回應交付次序，並在下一個新快照處理前觀測。研究未證明應用具備可用時序控制；無法可靠安排時不主張覆蓋該交錯。
- 交易失敗中斷、回應遺失後的恢復只透過相同操作重送、併行與資料恢復觀察。缺少可確定位置的公開故障注入；特定半途失敗的回滾尚未證明。
- 同機、人機保留模式按可查證的落子與輪替驗證，研究未提供電腦策略規格。
- 畫面識別器、聊天送出按鈕文字、連線競態下錯誤優先序未列合約。使用可見行為與適用代碼集合。
