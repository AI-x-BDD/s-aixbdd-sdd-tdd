# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 依 spec 的 Out of Scope 排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單。所有 FR、NFR、SC 均有案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 先建立房、席位、棋盤及同步 |
| 2 | US2 離線後在期限內續局 | US1 | 要以已確認的棋步驗證續局及裁定 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 要用原席位、棋局、重整續局及到期規則驗證聊天 |

- NFR-001 直接由旅程斷言。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1/O5、§4–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4–5 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US1、US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom 及 info.description | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml listMessages、sendMessage | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 公開規則、Spring Boot HTTP、Testcontainers MySQL 8.4 Store 與整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Playwright Chromium 隔離頁面接真後端 | `npm --prefix connect-four/frontend run test:e2e` |

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

以下依合約及參考宣告規劃。各邊界自首次對應案例開發時可用。研究 §3–4 支持直接建立連真 MySQL 的 Store 與唯讀查詢，尚未執行驗證。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`members` | D1 | 未保存席位、重送造成另一房 | HTTP Bearer 接線 |
| `OnlineRoomStore.ready`、`play`、`savedGame`、`moves` | D1、D2 | 首次存檔、重送多寫、裁定未提交 | HTTP 格式及網頁 |
| `OnlineRoomStore.sync`、`leave`、`assessRooms`、`members`、`savedGame` | D2、D3 | 在線時間錯寫、逾時裁定未提交 | HTTP Bearer、路由及背景排程接線 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | 准入與開局資格、最後一席競態、重送錯誤 | 畫面文案 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | 重力、回合、拒絕碼、勝負與終局接線 | 頁面更新及排程介入時的個別寫入者 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | 原身分、終局、回應及重啟還原 | 輪詢與定時工作同時運行時的個別寫入者 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 授權、字數、保存和排序 | DOM 純文字呈現 |
| 「線上雙人」、建房、加入、準備及兩項既有模式 | F1 | 表單、准入提示、模式切換 | 後端併發順序 |
| 棋盤欄按鈕、回合文字、手數與終局 | F2 | 兩頁可操作性、同步延遲、舊盤回退 | 裁定寫入來源 |
| 「離開房間」、原頁重整及等待重連 | F3 | 提示、續局、鎖盤 | 資料層首次提交 |
| 聊天輸入、傳送及清單 | F4 | 發訊者、順序、文字呈現、錯誤提示 | 交易鎖及去重鍵 |

### 到期情境的候選與首次取證

合約 info.description 及 playMove 明定落子遭拒保留棋步，獨立的 FR-010 裁定仍須在回應前保存。一般非法落子用在線且未到期的前提檢驗原結果。5 秒先辨認暫離，滿 30 秒按兩席資格裁定，只有同步可續期。過期原席的 sync 仍可讀等待或終局。

| 情境 | 執行候選及選擇 | 可改寫的干擾與首次觀測 |
| --- | --- | --- |
| 過期行棋者落子／在線行棋者遇對方到期 | HTTP moves 保留整合；Store play 含原席雜湊、棋局、輪次及同房寫入，用最小直接 Store 環境分別驗兩角色。Service play 宣告保留 Bearer，但沒有不啟排程的獨立組裝證據。OnlineRoom.play/evaluate/finish 能改記憶體，沒有授權交易與提交 | 禁用其他客戶端，直接 Store 不啟 HTTP 或 Scheduler。先 savedGame、moves、members，再允許同步 |
| 過期席讀回／仍合資格席返回／兩席到期 | HTTP sync 保留整合；Store sync 直接分支，維持原席及原時間。Service sync 同上。OnlineRoom.checkIn/evaluate 缺授權與提交 | 其他同步、定時評估、落子、離房、發訊均可能先判；首讀同上。sync 不能當其他命令的唯讀觀測 |
| 過期席離房／合資格席離房遇對方到期 | HTTP leave 保留整合；Store leave 直接驗拒絕或退出時期限裁定優先。Service leave 同上。OnlineRoom.resign/finish 可改記憶體，未證明完整效果 | 其他命令與排程都可能先判；首讀 savedGame、members，先於任何 sync |
| 過期席發訊／合資格席發訊遇對方到期 | HTTP messages POST 保留實際授權、訊息與裁定結果；研究及參考沒有同等 Store 或 Service 發訊宣告。GET messages 只驗訊息，Store savedGame 才能唯讀取證裁定 | 停其他客戶端並在回應後立即唯讀取證；仍無法隔離 HTTP 中的排程，歸因列為未涵蓋 |
| 只有時間推進 | Store assessRooms 驗業務評估；Scheduler 參考只證明宣告呼叫，HTTP sync 或其他命令都不是定時觸發 | 直接 Store 呼叫前後唯讀 savedGame/members；不以固定等待證明實際排程的寫入 |
| 同一房已確認變更被重送 | HTTP 命令保留授權及收據；同名 Service 不另加一層。Store 直接驗建房及落子實際保存 | 原收據與當前快照分開比較；落子同時提交後先讀 moves，等候房與聊天室先讀唯讀結果或各回應及最後有權快照 |

## 測試資料與環境

### 環境

- **資料庫**：每案使用新 MySQL 8.4 Testcontainers 資料庫並以 Flyway 初始化。重啟案例保留同一案的資料庫，重建 HTTP 服務；結束後銷毀該案資料。
- **時間**：後端業務時鐘從 `2026-12-14T00:00:00Z`（T）開始，依指定偏移推進。同一呼叫期間時鐘固定。直接 Store 環境只有連線來源與指定時間，不啟動 HTTP 或定時處理。
- **先手**：通常固定選小明；另以固定抽籤選小華驗證來源有效。
- **分頁**：每案新 Chromium 頁面及獨立身分，測試後端 8194、前端 5194。US1 時間量測使用兩個連線的前景頁面、實際經過時間、無額外網路延遲。US2 以業務時鐘控制，依案例隔離指定分頁。分頁重整保留該頁身分。
- **識別**：HTTP 入參的 `operationId` 為有效 UUID，表中的 O1、O2 等代表尾碼分別為 000000000001、000000000002 等的 `00000000-0000-4000-8000-000000000000`。建立前提與待測操作用不同操作 ID，明示重送時沿用。房、席、棋局 ID 和房碼取自原回應，Store 房/席輸入 ID 使用互異 UUID I1、I2、I3，尾碼依序為 101、102、103（補零至 12 位）。小明、小華、小美、小傑使用各自獨立的新分頁憑證，直接 Store 使用對應雜湊。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 房主 | 小明一席 | T 時 registerRoom(I1, K7M4PX, I2, 小明, 原雜湊, O1, 原請求摘要, T) | US1 DB-01 之後 |
| Store 開局 | 空盤，小明先手 | Store 房主，小華 joinRoom(K7M4PX, I3, 小華, 原雜湊, O2, 加入摘要, T)；兩席分別以 ready(I1, 原雜湊, O3/O4, 準備摘要, T, 選小明) 準備 | US1 DB-02 之後 |
| Store 一手 | 小明第 1 手在欄 1 底列 | Store 開局，小明 play(I1, 原雜湊, O5, 落子摘要, 棋局 ID, 1, 1, T) | US1 DB-03 之後 |
| HTTP 房主 | 小明一席 | T 時小明 POST 建房 `{"operationId":"O1","nickname":"小明"}` | US1 BE-01 之後 |
| HTTP 雙席 | 小明和小華同房 | HTTP 房主，小華 POST 加入 `{"operationId":"O2","code":房碼,"nickname":"小華"}` | US1 BE-02 之後 |
| HTTP 開局 | 雙方已準備，小明先手 | HTTP 雙席，T 時兩席各 POST 準備 `{"operationId":"O3"}`、`{"operationId":"O4"}` | US1 BE-04 之後 |
| HTTP 一手 | 小明第 1 手落欄 1 底列，小華下一手 | HTTP 開局，小明 POST 落子 `{"operationId":"O5","gameId":棋局 ID,"turnNumber":1,"columnNumber":1}` | US1 BE-06 之後 |
| 瀏覽器開局 | 小明與小華兩個頁面、空盤 | 各進「線上雙人」，小明填暱稱點「建立房間」，小華填暱稱及回傳房碼點「加入房間」，各按「準備」 | US1 FE-01 之後 |
| 聊天一則 | HTTP 一手，小明先送「你好」 | 小明 POST 訊息 `{"operationId":"O6","messageText":"你好"}` | US3 BE-25 之後 |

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

- 「等於」「維持」「相同」為指定值逐欄相等，陣列逐項及順序相等；「恰好」另限制數量；「含」要求可見指定項目；「無」表示空集合、未呈現或未發生指定效果，欄位 JSON 空值寫 `null`。
- 棋盤以視覺的左到右欄 1–7、由底往上列 1–6 指棋格，陣列由頂列開始。勝方及先手用原回應的會員 ID，比對兩頁時用其暱稱。落子序列逐手以當前合法角色、相同棋局 ID 與從 1 起的手數提交，每手使用新的操作 ID。
- 各案例重建 Fixture。HTTP 動作以對應角色的 Bearer 發送。寫入前後的「唯讀」指 Store SELECT 型公開查詢或 GET messages，sync 僅用於同步、重連或取整合快照。比較棋盤與結果時分開比對已保存棋步、原結果及獨立期限裁定。


### US1 與朋友從建房玩到終局

#### DB-01 建房重送只保存一席

- **類型**：TDD Slice
- **介面／seam**：D1／registerRoom、members
- **意圖**：防止同一建房重送建立另一房。
- **前置條件**：環境「資料庫」「時間」「識別」。
- **輸入**：T 時以 I1、K7M4PX、I2、小明、原雜湊、O1、同一摘要呼叫 registerRoom 兩次。第二次保持請求內容。
- **觀測通道**：兩個 Admission；唯讀 members(I1)。
- **預期輸出**：兩個 Admission 的房與席 ID 相同；members 恰有小明一席。
- **必須不變**：首次分配的席位與暱稱。
- **預期 Red**：第二次回另一個房 ID。
- **需求依據**：FR-001、FR-015、FR-016

#### DB-02 雙席準備保存一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／joinRoom、ready、savedGame
- **意圖**：防止兩席準備重疊時各開一局。
- **前置條件**：Fixture「Store 房主」；小華 joinRoom(K7M4PX, I3, 小華, 原雜湊, O2, 加入摘要, T)。
- **輸入**：T 時以兩席原雜湊、不同準備摘要和 O3/O4 同時 ready(I1, …, T, 選小明)。
- **觀測通道**：兩個回傳的棋局識別；savedGame(I1)、members(I1)。
- **預期輸出**：至少一個確認開局；出現的棋局 ID 均等於唯一 SavedGame ID，先手 I2、已保存棋步為空。
- **必須不變**：房號與兩個席位 ID；members 恰為小明與小華。
- **預期 Red**：看到兩個不同棋局 ID。
- **需求依據**：FR-003、FR-016

#### DB-03 同一手只提交一筆

- **類型**：TDD Slice
- **介面／seam**：D1、D2／play、moves、savedGame
- **意圖**：防止同一手兩次提交多寫一筆棋步。
- **前置條件**：Fixture「Store 開局」。
- **輸入**：T 時小明兩次同時 play(I1, 原雜湊, O5, 同一落子摘要, 棋局 ID, 1, 1, T)。
- **觀測通道**：回傳收據、棋局及首次唯讀 moves(棋局 ID)、savedGame(I1)。
- **預期輸出**：兩個收據同一棋步（1 手、欄 1、列 1）；唯讀棋步恰為一筆第一手欄 1，兩個棋局回傳下一手皆為 2、輪小華。
- **必須不變**：已保存棋局 ID 與先手。
- **預期 Red**：持久化超過一筆，或兩份收據指不同棋步。
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建房分配座位

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建房後缺少可邀請的房碼或原席。
- **前置條件**：環境「資料庫」。
- **輸入**：小明 POST /api/online/rooms，{"operationId":"O1","nickname":"小明"}。
- **觀測通道**：回應。
- **預期輸出**：201，room.code 非空；members 恰為小明，youMemberId 等於小明 ID，status 為 waiting；回應不含憑證。
- **必須不變**：無，建房前無房。
- **預期 Red**：201 但房碼為空或成員清單沒有小明。
- **需求依據**：FR-001、US1-1

#### BE-02 加入只取得空位

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止加入覆蓋房主的座位。
- **前置條件**：Fixture「HTTP 房主」。
- **輸入**：小華送出 /api/online/rooms/join，{"operationId":"O2","code":房碼,"nickname":"小華"}。
- **觀測通道**：回應。
- **預期輸出**：201，兩席恰為小明小華且顏色不同，youMemberId 等於小華 ID。
- **必須不變**：原房 ID、房碼及小明的 ID 和席位。
- **預期 Red**：小華拿到小明 ID 或小明從清單消失。
- **需求依據**：FR-001、FR-002、US1-1

#### BE-03 最後空席只有一個得主

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止兩位訪客同時取得最後一席。
- **前置條件**：Fixture「HTTP 房主」。
- **輸入**：小華、小美分別以 O2、O3 及各自暱稱與原房碼同時加入；勝出的原請求重送一次；小傑以 O4 及同房碼加入。
- **觀測通道**：兩次競爭回應、勝方重送回應、小傑回應。
- **預期輸出**：恰一個 201，另一個及小傑均 409 ROOM_FULL；重送 201 且原收據與原席相同。
- **必須不變**：房主 ID 與席位。
- **預期 Red**：兩個訪客均收到有新席的 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 準備到齊只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止未到齊即開局或重送切換棋局。
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：小明送 O3、小華送 O4，各 body 為該 operationId；小華再送相同 O4 和新 O5。先手來源分別固定小明與小華重跑。
- **觀測通道**：各回應。
- **預期輸出**：小明準備後 waiting、只有小明 ready；第二席令 200 playing、42 格為 null、moveCount=0、turnNumber=1、firstMemberId 及 currentMemberId 等於該次固定先手；重送收據與開局一致；新準備未更換棋局。
- **必須不變**：兩席 ID 與各自顏色。
- **預期 Red**：第一席已開局，或第二席重送得到另一 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 等候離房釋位並清準備

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止補位者承接離房前的準備。
- **前置條件**：Fixture「HTTP 雙席」；小明準備 O3。
- **輸入**：小華以 O10 離房並重送原 body；小美用 O11、原房碼與暱稱加入。
- **觀測通道**：離房及補位回應。
- **預期輸出**：兩次離房 200 且 receipt 相同、重送 room=null；補位 201，兩席恰為小明及小美，ready 皆為 false。
- **必須不變**：房碼及小明的會員 ID、顏色。
- **預期 Red**：小美無法補位，或小明 ready 仍為 true。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-06 落子確認重力與回合

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止合法棋步落錯格或換錯回合。
- **前置條件**：Fixture「HTTP 開局」。
- **輸入**：小明送 {"operationId":"O5","gameId":棋局 ID,"turnNumber":1,"columnNumber":1}；小華原身分同步。
- **觀測通道**：命令及同步快照。
- **預期輸出**：200；欄 1 列 1 是小明顏色，其餘 41 格為 null；兩份快照同盤、moveCount=1、turnNumber=2、currentMemberId 為小華。
- **必須不變**：棋局 ID、firstMemberId 及 result=in_progress。
- **預期 Red**：棋子落在欄 1 頂列，或輪到小明。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-07 最後離房使原房碼失效

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止空房仍可用舊房碼入房。
- **前置條件**：Fixture「HTTP 房主」。
- **輸入**：小明以 O10 離房，小美以 O11、原房碼、暱稱小美加入。
- **觀測通道**：離房及加入回應。
- **預期輸出**：離房 200，加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，房間從一席轉關閉。
- **預期 Red**：小美收到 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-08 非當前席不得落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame、moves
- **意圖**：防止非當前席落子成功。
- **前置條件**：Fixture「HTTP 一手」；固定 T，輸入若含棋步序列，於最後一筆待測請求前完成並保存基線。
- **輸入**：小明送 {"operationId":"O20","gameId":棋局 ID,"turnNumber":2,"columnNumber":2}。
- **觀測通道**：HTTP 回應及立即唯讀已保存棋局及棋步。
- **預期輸出**：409，code=WRONG_TURN。
- **必須不變**：棋步清單、盤面、手數、結果與勝方等於輸入前。
- **預期 Red**：回 200，或唯讀棋步比基線多一筆。
- **需求依據**：FR-005、US1-5

#### BE-09 舊手數不得落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame、moves
- **意圖**：防止舊手數請求成功。
- **前置條件**：Fixture「HTTP 一手」；固定 T，輸入若含棋步序列，於最後一筆待測請求前完成並保存基線。
- **輸入**：小華送 {"operationId":"O20","gameId":棋局 ID,"turnNumber":1,"columnNumber":2}。
- **觀測通道**：HTTP 回應及立即唯讀已保存棋局及棋步。
- **預期輸出**：409，code=STALE_TURN。
- **必須不變**：棋步清單、盤面、手數、結果與勝方等於輸入前。
- **預期 Red**：回 200，或唯讀棋步比基線多一筆。
- **需求依據**：FR-005、US1-5

#### BE-10 越界不得落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame、moves
- **意圖**：防止越界落子成功。
- **前置條件**：Fixture「HTTP 一手」；固定 T，輸入若含棋步序列，於最後一筆待測請求前完成並保存基線。
- **輸入**：小華分案送 {"operationId":"O20","gameId":棋局 ID,"turnNumber":2,"columnNumber":0} 與 {"operationId":"O20","gameId":棋局 ID,"turnNumber":2,"columnNumber":8}。
- **觀測通道**：HTTP 回應及立即唯讀已保存棋局及棋步。
- **預期輸出**：400，code=INVALID_COLUMN。
- **必須不變**：棋步清單、盤面、手數、結果與勝方等於輸入前。
- **預期 Red**：回 200，或唯讀棋步比基線多一筆。
- **需求依據**：FR-005、US1-5

#### BE-11 滿欄不得落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame、moves
- **意圖**：防止滿欄落子成功。
- **前置條件**：Fixture「HTTP 開局」；固定 T，輸入若含棋步序列，於最後一筆待測請求前完成並保存基線。
- **輸入**：小明交替下滿欄 3 共六手後送 {"operationId":"O20","gameId":棋局 ID,"turnNumber":7,"columnNumber":3}。
- **觀測通道**：HTTP 回應及立即唯讀已保存棋局及棋步。
- **預期輸出**：409，code=COLUMN_FULL。
- **必須不變**：棋步清單、盤面、手數、結果與勝方等於輸入前。
- **預期 Red**：回 200，或唯讀棋步比基線多一筆。
- **需求依據**：FR-005、US1-5

#### BE-12 終局不得再落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame、moves
- **意圖**：防止終局後再次落子。
- **前置條件**：Fixture「HTTP 開局」；固定 T，輸入若含棋步序列，於最後一筆待測請求前完成並保存基線。
- **輸入**：直連四序列 1,2,1,2,1,2,1 後，小華送 {"operationId":"O20","gameId":棋局 ID,"turnNumber":8,"columnNumber":2}。
- **觀測通道**：HTTP 回應及立即唯讀已保存棋局及棋步。
- **預期輸出**：409，code=GAME_FINISHED。
- **必須不變**：棋步清單、盤面、手數、結果與勝方等於輸入前。
- **預期 Red**：回 200，或唯讀棋步比基線多一筆。
- **需求依據**：FR-005、US1-5

#### BE-13 房外身分不得行棋

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame、moves
- **意圖**：防止房外身分行棋。
- **前置條件**：Fixture「HTTP 一手」；固定 T，輸入若含棋步序列，於最後一筆待測請求前完成並保存基線。
- **輸入**：小美送 {"operationId":"O20","gameId":棋局 ID,"turnNumber":2,"columnNumber":2}。
- **觀測通道**：HTTP 回應及立即唯讀已保存棋局及棋步。
- **預期輸出**：403，code=ROOM_FORBIDDEN。
- **必須不變**：棋步清單、盤面、手數、結果與勝方等於輸入前。
- **預期 Red**：回 200，或唯讀棋步比基線多一筆。
- **需求依據**：FR-016

#### BE-14 回應遺失後重送原棋步

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止重送以當前手數重新處理舊請求。
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：小華送 {"operationId":"O10","gameId":棋局 ID,"turnNumber":2,"columnNumber":2}，小明送 {"operationId":"O11","gameId":棋局 ID,"turnNumber":3,"columnNumber":1}，小華原樣重送 O10。
- **觀測通道**：三個命令回應及 moves。
- **預期輸出**：重送 200，receipt 等於原 O10，room.game.moveCount=3、turnNumber=4、currentMemberId 為小華；moves 恰有三筆。
- **必須不變**：原第二手欄 2 列 1 的收據與已確認第三手。
- **預期 Red**：重送回 STALE_TURN 或寫成第 4 手。
- **需求依據**：FR-016

#### BE-15 合法連線裁定勝方

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止漏判任一連四方向。
- **前置條件**：Fixture「HTTP 開局」，每組獨立房。
- **輸入**：依序送欄 1,1,2,2,3,3,4；或 1,2,1,2,1,2,1；或 1,2,2,3,7,3,3,4,7,4,6,4,4；或將最後一組每欄換為 8 減原欄。
- **觀測通道**：每手回應和雙方同步。
- **預期輸出**：前綴都 in_progress；末手雙方 finished、connect_four、勝方小明且回合欄位 null。
- **必須不變**：原先手、棋局 ID。
- **預期 Red**：合法斜連四後仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-16 無連線滿盤判和

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止無連線的滿盤持續行棋。
- **前置條件**：Fixture「HTTP 開局」。
- **輸入**：依序落欄 6,5,7,1,1,7,7,2,2,4,4,5,2,5,1,2,4,1,4,4,7,6,3,4,7,6,2,2,5,3,1,7,1,6,6,3,5,6,5,3,3,3。
- **觀測通道**：逐手回應與雙方最後同步。
- **預期輸出**：前 41 手 in_progress；最後一手後盤面無空格，雙方 moveCount=42、finished、draw、勝方 null，下一手及當前玩家皆 null。
- **必須不變**：棋局 ID、先手。
- **預期 Red**：最後一手仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-17 滿盤連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止最後一手連四被滿盤和局覆蓋。
- **前置條件**：Fixture「HTTP 開局」。
- **輸入**：依序落欄 1,4,1,2,7,5,7,2,7,2,6,4,6,4,3,6,5,1,6,1,4,4,2,6,1,2,3,6,3,7,4,5,7,3,5,5,2,7,3,3,1,5。
- **觀測通道**：逐手回應與雙方最後同步。
- **預期輸出**：前 41 手 in_progress；最後一手後盤面無空格，雙方 moveCount=42、finished、connect_four、勝方小華，下一手及當前玩家皆 null。
- **必須不變**：棋局 ID、先手。
- **預期 Red**：最後一手得到 draw。
- **需求依據**：FR-006、US1-6

#### FE-01 從房碼邀請玩到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／建房、加入、準備、欄按鈕
- **意圖**：防止兩頁無法完成同一局。
- **前置條件**：環境「分頁」「先手」。
- **輸入**：
  1. 小明選「線上雙人」，填暱稱建房；小華從獨立頁面填暱稱及房碼加入。
  2. 兩頁各按「準備」。
  3. 小明按欄 1；記下成功落子回應至小華畫面已顯示棋子及新回合的時間。
  4. 小華、小明依序再下 2,1,2,1,2,1，每一手也記錄該手成功回應至對手看到棋步及新回合或終局。
- **觀測通道**：兩頁畫面、成功落子的 HTTP 回應、同一單調計時基準上的兩個時間點。
- **預期輸出**：
  1. 兩頁顯示同一房碼與小明小華兩席。
  2. 兩頁只有同一個空盤；小明「輪到你了」，小華「等待對手落子」且欄不可用。
  3. 2 秒內小華看到欄 1 底列棋子、1 手、「輪到你了」；小明欄不可用。
  4. 每個非終局確認後對手於 2 秒內同時看到棋子及新回合。第七手雙方欄 1 底部有小明四子、欄 2 有小華三子，顯示「小明獲勝」且各欄停用。
- **必須不變**：房碼與兩席暱稱維持。
- **預期 Red**：第七手後一頁未顯示小明勝，或非終局任一手超過 2 秒。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊盤不回退

- **類型**：TDD Slice
- **介面／seam**：F2／同房畫面及 sync 回應
- **意圖**：防止晚到的低 revision 恢復舊盤。
- **前置條件**：Fixture「瀏覽器開局」。
- **輸入**：保留小華頁面一次落子前的真實同步回應；小明按欄 1，讓小華先收到真實更新盤並看到第 1 手，再交付先前回應。
- **觀測通道**：小華第 1 手呈現前後的畫面及兩份回應的 revision 高低。
- **預期輸出**：先確認較新版本已呈現；較舊版本交付後仍顯示 1 手、欄 1 底列棋子及「輪到你了」。
- **必須不變**：已呈現的新盤、手數、可行棋欄。
- **預期 Red**：回到空盤或顯示「等待對手落子」。
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式可對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單及本機棋盤
- **意圖**：防止線上入口導致既有模式無法對戰。
- **前置條件**：環境「分頁」。
- **輸入**：各用新頁面選「同機雙人」或「人機對戰」，先按欄 1；同機第二位按欄 2，人機等待其合法一手，再回模式選單。
- **觀測通道**：既有模式棋盤與選單。
- **預期輸出**：兩種模式各完成兩手；首子在欄 1 底部、第二手異色並有合法落點；可回到選單。
- **必須不變**：無，棋盤互動本身改變狀態。
- **預期 Red**：人機模式輸入後無合法對手棋，或既有模式入口不能開棋。
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤使用指定風格

- **類型**：TDD Slice
- **介面／seam**：F1、F2／棋盤與欄按鈕
- **意圖**：防止線上對局遺失指定配色與可操作欄位。
- **前置條件**：Fixture「瀏覽器開局」。
- **輸入**：小明用鍵盤在欄 1 落子，小華在欄 2 落子。
- **觀測通道**：兩頁的呈現顏色、字型與欄按鈕可及名稱。
- **預期輸出**：背景 #0B1630、棋盤 #15294B，紅黃棋各為 #F76472、#FFD15C，字型使用 system-ui, -apple-system, BlinkMacSystemFont, sans-serif，欄按鈕可聚焦且以文字辨識。
- **必須不變**：房碼及席位。
- **預期 Red**：紅黃棋無法辨識或欄不能以鍵盤落子。
- **需求依據**：FR-018、US1-8


### US2 離線後在期限內續局

#### DB-04 5 秒暫離及返回的時點

- **類型**：TDD Slice
- **介面／seam**：D3／sync、members、savedGame
- **意圖**：防止暫離門檻或合法返回判定偏一。
- **前置條件**：Fixture「Store 一手」，兩席最後在線 T。
- **輸入**：用獨立房比較 T+4.999999 秒與 T+5 秒，小華 sync(I1, 原雜湊, 該時間)；第二組小明再於 T+5 秒原身分 sync。
- **觀測通道**：各同步回傳及每步後唯讀 members、savedGame。
- **預期輸出**：第一組 playing；第二組第一次 paused，小明時間仍為 T、小華為 T+5，第二次 playing、兩席為 T+5。
- **必須不變**：原棋局 ID、棋步和結果；各同步呼叫中對手的最後在線時間不變。
- **預期 Red**：T+5 仍 playing，或小明有效返回後仍 paused。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3

#### DB-05 斷線時間由直接評估持久化

- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、savedGame、members
- **意圖**：防止無客戶端請求時逾期裁定只留在記憶體。
- **前置條件**：Fixture「Store 一手」；T+26 秒由小華 sync，確認 paused、小華時間為 T+26、小明為 T。
- **輸入**：T+30 秒直接 assessRooms(該時鐘)，沒有客戶端請求。
- **觀測通道**：評估前後唯讀 savedGame(I1)、members(I1)。
- **預期輸出**：前為 in_progress；後為 timeout，勝方小華。
- **必須不變**：棋局 ID；已確認第一手仍為欄 1 底列，小明棋子。 兩席最後在線時間不變。
- **預期 Red**：評估後唯讀結果仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 過期落子者須遵守期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members、moves
- **意圖**：防止落子拒絕時跳過應有的期限處理。
- **前置條件**：環境「時間」「資料庫」；依輸入所列 Fixture 準備各角色。
- **輸入**：小明為待測行棋席。用 Store 開局（空盤小明先手），小華 T+26 sync；T+30 小明 play(I1, 原雜湊, O10, 落子摘要, 棋局 ID, 1, 1, T+30)；命令前確認當前手數、前次在線及原結果。
- **觀測通道**：命令結果及在任何其他命令前首次唯讀 savedGame、members、moves；等待分支再取小明 sync 回傳。
- **預期輸出**：命令被拒；首次唯讀結果為 timeout，勝方小華。
- **必須不變**：兩席時間等於命令前；唯讀 0 筆棋步。
- **預期 Red**：拒絕後首次唯讀結果與應有裁定不同，或落子使最後在線時間前進。
- **需求依據**：FR-005、FR-010、FR-015、FR-016

#### DB-07 仍在線的落子者須遵守期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members、moves
- **意圖**：防止落子拒絕時跳過應有的期限處理。
- **前置條件**：環境「時間」「資料庫」；依輸入所列 Fixture 準備各角色。
- **輸入**：小華為待測行棋席。用 Store 一手，小華 T+26 sync；T+30 小華 play(I1, 原雜湊, O10, 落子摘要, 棋局 ID, 2, 2, T+30)；命令前確認當前手數、前次在線及原結果。
- **觀測通道**：命令結果及在任何其他命令前首次唯讀 savedGame、members、moves；等待分支再取小明 sync 回傳。
- **預期輸出**：命令被拒；首次唯讀結果為 timeout，勝方小華。
- **必須不變**：兩席時間等於命令前；唯讀 恰好第一手欄 1。
- **預期 Red**：拒絕後首次唯讀結果與應有裁定不同，或落子使最後在線時間前進。
- **需求依據**：FR-005、FR-010、FR-015、FR-016

#### DB-08 仍未到期的離線落子者須遵守期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members、moves
- **意圖**：防止落子拒絕時跳過應有的期限處理。
- **前置條件**：環境「時間」「資料庫」；依輸入所列 Fixture 準備各角色。
- **輸入**：小華是下一手；用 Store 一手，小華 T+20 sync；T+30 小華 play(I1, 原雜湊, O10, 落子摘要, 棋局 ID, 2, 2, T+30)；命令前確認當前手數、前次在線及原結果。
- **觀測通道**：命令結果及在任何其他命令前首次唯讀 savedGame、members、moves；等待分支再取小明 sync 回傳。
- **預期輸出**：命令被拒；首次唯讀結果為 in_progress，勝方空；之後只呼叫小明 sync，回 paused 且仍過期。
- **必須不變**：兩席時間等於命令前；唯讀 恰好第一手欄 1。
- **預期 Red**：拒絕後首次唯讀結果與應有裁定不同，或落子使最後在線時間前進。
- **需求依據**：FR-005、FR-010、FR-015、FR-016

#### DB-09 過期席讀回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members、moves
- **意圖**：防止同步錯判「過期席讀回」的資格或結果。
- **前置條件**：Fixture「Store 一手」。
- **輸入**：小華 T+26 sync；小明在 T+30 sync。 各步以原雜湊與該時鐘呼叫 sync(I1, …)。
- **觀測通道**：每步的回傳，及立即唯讀 savedGame、members、moves。
- **預期輸出**：timeout，小華勝；小明時間仍為 T，不能續期；終局分支的結果已保存。
- **必須不變**：棋局 ID；已確認第一手仍為欄 1 底列，小明棋子。
- **預期 Red**：同步回傳或首次保存結果與該時點裁定不符，或過期時間被續寫。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-10 未過期原席於界線前返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members、moves
- **意圖**：防止同步錯判「未過期原席於界線前返回」的資格或結果。
- **前置條件**：Fixture「Store 一手」。
- **輸入**：小華 T+26 sync；小明在 T+29.999999 sync。 各步以原雜湊與該時鐘呼叫 sync(I1, …)。
- **觀測通道**：每步的回傳，及立即唯讀 savedGame、members、moves。
- **預期輸出**：playing、in_progress；小明時間為 T+29.999999；終局分支的結果已保存。
- **必須不變**：棋局 ID；已確認第一手仍為欄 1 底列，小明棋子。
- **預期 Red**：同步回傳或首次保存結果與該時點裁定不符，或過期時間被續寫。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 未過期離線對手可返回勝出

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members、moves
- **意圖**：防止同步錯判「未過期離線對手可返回勝出」的資格或結果。
- **前置條件**：Fixture「Store 一手」。
- **輸入**：小華 T+20 sync；小明 T+30 sync，之後小華 T+31 sync。 各步以原雜湊與該時鐘呼叫 sync(I1, …)。
- **觀測通道**：每步的回傳，及立即唯讀 savedGame、members、moves。
- **預期輸出**：第一次 paused，小明時間仍 T；第二次 finished、timeout，小華勝且可確認其在線；終局分支的結果已保存。
- **必須不變**：棋局 ID；已確認第一手仍為欄 1 底列，小明棋子。
- **預期 Red**：同步回傳或首次保存結果與該時點裁定不符，或過期時間被續寫。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 兩席到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members、moves
- **意圖**：防止同步錯判「兩席到期作廢」的資格或結果。
- **前置條件**：Fixture「Store 一手」。
- **輸入**：兩席最後在線皆 T；小明在 T+30 sync。 各步以原雜湊與該時鐘呼叫 sync(I1, …)。
- **觀測通道**：每步的回傳，及立即唯讀 savedGame、members、moves。
- **預期輸出**：finished、void、勝方空，兩席時間皆 T；終局分支的結果已保存。
- **必須不變**：棋局 ID；已確認第一手仍為欄 1 底列，小明棋子。
- **預期 Red**：同步回傳或首次保存結果與該時點裁定不符，或過期時間被續寫。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 過期席不能改用離房認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／leave、savedGame、members、moves
- **意圖**：防止離房跳過或覆寫期限裁定。
- **前置條件**：Fixture「Store 一手」。
- **輸入**：T+26 小華 sync；T+30 小明 leave。leave(I1, 該席原雜湊, O10, 離房摘要, 指定時鐘)。
- **觀測通道**：命令結果及在任何其他命令前首次唯讀 savedGame、members、moves。
- **預期輸出**：拒絕離房；已存 timeout，小華勝。
- **必須不變**：棋局 ID；已確認第一手仍為欄 1 底列，小明棋子。 離房未更新原在線時間。
- **預期 Red**：首次保存為錯誤勝方或錯誤裁定原因。
- **需求依據**：FR-008、FR-010、FR-015、FR-016

#### DB-14 在線勝方離房也先確定逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／leave、savedGame、members、moves
- **意圖**：防止離房跳過或覆寫期限裁定。
- **前置條件**：Fixture「Store 一手」。
- **輸入**：T+26 小華 sync；T+30 小華 leave。leave(I1, 該席原雜湊, O10, 離房摘要, 指定時鐘)。
- **觀測通道**：命令結果及在任何其他命令前首次唯讀 savedGame、members、moves。
- **預期輸出**：可離房；已存 timeout，小華勝。
- **必須不變**：棋局 ID；已確認第一手仍為欄 1 底列，小明棋子。 仍在房的成員最後在線時間不變；members 只回仍在房的成員。
- **預期 Red**：首次保存為錯誤勝方或錯誤裁定原因。
- **需求依據**：FR-008、FR-010、FR-015、FR-016

#### DB-15 仍合資格的離線席離房判認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／leave、savedGame、members、moves
- **意圖**：防止離房跳過或覆寫期限裁定。
- **前置條件**：Fixture「Store 一手」。
- **輸入**：T+20 小華 sync；T+30 小華 leave，小明已過期而小華仍在期限內。leave(I1, 該席原雜湊, O10, 離房摘要, 指定時鐘)。
- **觀測通道**：命令結果及在任何其他命令前首次唯讀 savedGame、members、moves。
- **預期輸出**：可離房；原期限分支應等待，仍具資格的小華離房後已存 resignation，小明勝。
- **必須不變**：棋局 ID；已確認第一手仍為欄 1 底列，小明棋子。 仍在房的成員最後在線時間不變；members 只回仍在房的成員。
- **預期 Red**：首次保存為錯誤勝方或錯誤裁定原因。
- **需求依據**：FR-008、FR-010、FR-015、FR-016

#### DB-16 合法落子也不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、members、moves
- **意圖**：防止合法落子刷新行棋者的最後在線時間。
- **前置條件**：Fixture「Store 開局」，兩位最後確認在線皆為 T。
- **輸入**：T+4 秒小明 play(I1, 原雜湊, O5, 落子摘要, 棋局 ID, 1, 1, T+4)。
- **觀測通道**：回傳與首次唯讀 members、moves。
- **預期輸出**：第一手確認，棋步恰為手 1 欄 1。
- **必須不變**：兩席最後在線皆為 T。
- **預期 Red**：第一手確認，但小明的最後在線變為 T+4。
- **需求依據**：FR-010

#### BE-18 正常認輸後重送不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave、savedGame
- **意圖**：防止離房重送再次改判。
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：T 時小明以 O10 離房，原樣重送；再由小華原身分 sync。
- **觀測通道**：兩個回應、第一次離房後立即唯讀 savedGame、對手同步。
- **預期輸出**：兩次 200 及相同 receipt；重送 room=null；首次保存 resignation 且勝方小華，小華讀到 finished、無下一手。
- **必須不變**：棋局 ID；已確認第一手仍為欄 1 底列，小明棋子。
- **預期 Red**：離房後首次保存仍 in_progress，或對手讀到不同裁定。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-19 暫停中的非同步命令不能續期

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D3／POST /api/online/rooms/{roomId}/moves、members
- **意圖**：防止暫停時仍在線的行棋方落子並偷偷更新其在線時間。
- **前置條件**：Fixture「HTTP 一手」；小華於 T+4 秒 sync，小明留在 T。
- **輸入**：T+5 秒，小華以新 O10 送出原棋局、turnNumber=2、columnNumber=2；先取證，再由小華同步。
- **觀測通道**：回應；立即唯讀 moves、savedGame 及 members；後續同步。
- **預期輸出**：409 GAME_PAUSED；小華同步見 paused。
- **必須不變**：棋局 ID；已確認第一手仍為欄 1 底列，小明棋子。 命令後小華在線時間仍是 T+4、小明仍是 T，結果 in_progress。
- **預期 Red**：落子成功，或小華時間因拒絕變成 T+5。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-20 服務重啟保留期限與棋局

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、members
- **意圖**：防止重啟重設席位期限或遺失已確認棋步。
- **前置條件**：Fixture「HTTP 一手」；小華 T+26 sync，保存原房、會員、盤面與最後在線時間。
- **輸入**：同一資料庫重啟服務；兩個獨立房分別在 T+29.999999 與 T+30 讓小明原身分 sync；前者另以小美及原房碼嘗試加入。
- **觀測通道**：重啟前後唯讀 members；各同步與加入回應。
- **預期輸出**：界線前 200、原小明 ID、playing、canAct=true、仍輪小華；界線恰到 200、canAct=false、timeout、勝方小華；小美 409 ROOM_UNAVAILABLE。
- **必須不變**：棋局 ID；已確認第一手仍為欄 1 底列，小明棋子。 房 ID、席位、手數和棋步位置一致，過期小明時間仍 T。
- **預期 Red**：T+30 小明可行動，或重啟後棋步消失。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3、US2-4

#### BE-21 過期行棋方請求

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、savedGame、members、moves
- **意圖**：防止本請求跨過到期仍得到錯誤操作結果。
- **前置條件**：Fixture「HTTP 開局」；小華 於 T+26 同步。
- **輸入**：T+30 小明 POST /api/online/rooms/{roomId}/moves，body {"operationId":"O10","gameId":棋局 ID,"turnNumber":1,"columnNumber":1}。
- **觀測通道**：命令回應；立即唯讀 savedGame、members、moves，其後才從有權原頁同步。
- **預期輸出**：403 RECONNECT_EXPIRED；可讀到已存 timeout，勝方 小華。
- **必須不變**：盤面及手數等於空盤；命令不續期。
- **預期 Red**：照常落子或改判認輸；首次唯讀結果缺少 timeout 時整合取證失敗。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-22 仍在線行棋方請求

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、savedGame、members、moves
- **意圖**：防止本請求跨過到期仍得到錯誤操作結果。
- **前置條件**：Fixture「HTTP 一手」；小華 於 T+26 同步。
- **輸入**：T+30 小華 POST /api/online/rooms/{roomId}/moves，body {"operationId":"O10","gameId":棋局 ID,"turnNumber":2,"columnNumber":2}。
- **觀測通道**：命令回應；立即唯讀 savedGame、members、moves，其後才從有權原頁同步。
- **預期輸出**：409 GAME_FINISHED；可讀到已存 timeout，勝方 小華。
- **必須不變**：盤面及手數等於原第一手；命令不續期。
- **預期 Red**：照常落子或改判認輸；首次唯讀結果缺少 timeout 時整合取證失敗。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-23 過期席離房請求

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、savedGame、members、moves
- **意圖**：防止本請求跨過到期仍得到錯誤操作結果。
- **前置條件**：Fixture「HTTP 一手」；小華 於 T+26 同步。
- **輸入**：T+30 小明 POST /api/online/rooms/{roomId}/leave，body {"operationId":"O10"}。
- **觀測通道**：命令回應；立即唯讀 savedGame、members、moves，其後才從有權原頁同步。
- **預期輸出**：403 RECONNECT_EXPIRED；可讀到已存 timeout，勝方 小華。
- **必須不變**：盤面及手數等於原第一手；命令不續期。
- **預期 Red**：照常落子或改判認輸；首次唯讀結果缺少 timeout 時整合取證失敗。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-24 仍在線勝方離房請求

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、savedGame、members、moves
- **意圖**：防止本請求跨過到期仍得到錯誤操作結果。
- **前置條件**：Fixture「HTTP 一手」；小華 於 T+26 同步。
- **輸入**：T+30 小華 POST /api/online/rooms/{roomId}/leave，body {"operationId":"O10"}。
- **觀測通道**：命令回應；立即唯讀 savedGame、members、moves，其後才從有權原頁同步。
- **預期輸出**：200；可讀到已存 timeout，勝方 小華。
- **必須不變**：盤面及手數等於原第一手；仍在房的成員最後在線時間不變。
- **預期 Red**：照常落子或改判認輸；首次唯讀結果缺少 timeout 時整合取證失敗。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### FE-05 隔離一頁後在期限內續局並驗證逾期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／欄按鈕、等待重連、原頁重整
- **意圖**：防止斷線後無法依期限繼續或結束棋局。
- **前置條件**：Fixture「瀏覽器開局」；依環境「時間」從 T 開始；以下兩個時間分支重建獨立棋局。
- **輸入**：
  1. 小明按欄 1，等小華看到第 1 手。
  2. 在最後確認在線為 T 後隔離小明；推進至 T+5，保持小華定期同步。
  3. 分支 A 在 T+29.999999 恢復網路並重整小明原頁；小華於同一時刻確認。
  4. 分支 B 保持隔離至 T+30，由小華前景同步；之後再重整小明。
- **觀測通道**：兩分頁畫面與同步回應。
- **預期輸出**：
  1. 同盤 1 手，輪小華。
  2. 小華看到「等待重連」、欄停用。
  3. 兩席與棋局維持，兩頁保留第一手且可由小華操作，輪小華。
  4. 兩頁讀到小華因對手逾時勝出，棋盤停用；小明重整未重新開局。
- **必須不變**：兩個分支原棋子位置、已確認手數及房碼均維持。
- **預期 Red**：T+5 仍可操作、期限前原座位丟失，或期限後重整恢復行棋。
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-06 確認離開讓對手看到認輸

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止離房成功後對手畫面仍可下棋。
- **前置條件**：Fixture「瀏覽器開局」。
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華的盤面與終局區。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**：最後確認盤面為空盤。
- **預期 Red**：小華仍在對局且棋盤可操作。
- **需求依據**：FR-008、US2-1


### US3 在同一房間交換訊息

#### BE-25 聊天可由房內原席讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 和 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止確認送出後無法由兩席讀回。
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：小明 POST /api/online/rooms/{roomId}/messages，{"operationId":"O6","messageText":"你好"}；兩席各 GET 同路徑。
- **觀測通道**：送出收據、兩席訊息回應、唯讀 moves、savedGame。
- **預期輸出**：200；兩席 messages 恰為 sequenceNumber 1、senderMemberId 小明、nickname 小明、messageText 你好，與收據一致。
- **必須不變**：原棋步、結果、手數及輪小華。
- **預期 Red**：另一席讀到空清單或錯誤發訊者。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-26 房外訪客不得讀訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止只有房碼的訪客取得房內聊天權限。
- **前置條件**：Fixture「聊天一則」。
- **輸入**：小美用自己的憑證 GET /api/online/rooms/{roomId}/messages，僅持有公開房碼。
- **觀測通道**：訪客回應；兩席以 GET 讀取。
- **預期輸出**：403 ROOM_FORBIDDEN，訪客回應沒有 messages 或該房訊息內容。
- **必須不變**：房內清單仍恰為原 sequenceNumber 1 的「你好」。
- **預期 Red**：訪客回應含「你好」，或原房出現房外訪客訊息。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-27 房外訪客不得送訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止只有房碼的訪客取得房內聊天權限。
- **前置條件**：Fixture「聊天一則」。
- **輸入**：小美用自己的憑證 POST /api/online/rooms/{roomId}/messages，{"operationId":"O10","messageText":"房外訪客"}。
- **觀測通道**：訪客回應；兩席以 GET 讀取。
- **預期輸出**：403 ROOM_FORBIDDEN，訪客回應沒有 messages 或該房訊息內容。
- **必須不變**：房內清單仍恰為原 sequenceNumber 1 的「你好」。
- **預期 Red**：訪客回應含「你好」，或原房出現房外訪客訊息。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-28 空白及超長拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 和 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止空白或超長訊息寫入清單。
- **前置條件**：Fixture「聊天一則」。
- **輸入**：小華分別以 O10、O11 送 messageText 為兩個空格、101 個「好」。
- **觀測通道**：逐次回應；每次後立即 GET messages。
- **預期輸出**：分別 400 MESSAGE_BLANK、400 MESSAGE_TOO_LONG；唯讀清單仍恰有原一則。
- **必須不變**：第一則「你好」及原發訊者。
- **預期 Red**：101 字寫入清單。
- **需求依據**：FR-013、US3-2

#### BE-29 字數上界可接受

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 和 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天字數規則判錯。
- **前置條件**：Fixture「聊天一則」。
- **輸入**：小華以新操作 ID 分別送 messageText 為 99 個「好」、100 個「😀」。
- **觀測通道**：逐次回應；每次後立即 GET messages。
- **預期輸出**：兩次 200；新增兩則依次等於輸入，序號 2、3。
- **必須不變**：第一則「你好」及原發訊者。
- **預期 Red**：100 個補充平面碼位被當成 200 而拒絕。
- **需求依據**：FR-013、US3-2

#### BE-30 同一訊息重送只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 和 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止回應遺失或併發重送新增第二筆相同操作。
- **前置條件**：Fixture「聊天一則」。
- **輸入**：小華以 O10 同時 POST 兩次 messageText「下一手」，小明用 O11 送「收到」，再重送小華原 O10，隨後小華以 O10 改送「改內容」。
- **觀測通道**：所有收據、回應與最後 GET。
- **預期輸出**：同 O10 原文的 200 收據皆為序號 2；最後改文回 409 OPERATION_CONFLICT；清單恰為序號 1 你好、2 下一手、3 收到。
- **必須不變**：同一操作的既存內容、發訊者與 ID。
- **預期 Red**：清單出現兩則 O10 對應訊息，或改文成功。
- **需求依據**：FR-012、FR-015、FR-016

#### BE-31 同房並行送訊各有唯一順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 和 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止兩席同時送訊取得同一序號。
- **前置條件**：Fixture「聊天一則」。
- **輸入**：小明送 O10「小明第二則」，小華送 O11「小華第一則」，同時開始。
- **觀測通道**：兩個收據及兩席 GET。
- **預期輸出**：兩個 200；兩收據序號集合恰為 2、3，各對應自己輸入；兩席清單以 1、2、3 排序，重讀一致。
- **必須不變**：序號 1 的「你好」。
- **預期 Red**：發生重複序號、遺漏一則、兩份清單順序不同。
- **需求依據**：FR-012、FR-015、FR-016

#### BE-32 未逾期發訊不算返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止聊天命令違反該席的期限與續期規則。
- **前置條件**：Fixture「聊天一則」；只有指定客戶端請求。
- **輸入**：T+20 小華同步；T+26 小華 POST，{"operationId":"O10","messageText":"仍在房"}。
- **觀測通道**：命令回應；立即唯讀 savedGame、members、moves、由小華 GET messages。
- **預期輸出**：200，新增「仍在房」；結果 in_progress、對局保持 paused，更新前後最後在線都為小華 T+20、小明 T。
- **必須不變**：原棋步、棋局與兩席最後在線；原訊息「你好」及原序號。
- **預期 Red**：發訊刷新小華在線。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-33 過期發訊仍應保存期限裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止聊天命令違反該席的期限與續期規則。
- **前置條件**：Fixture「聊天一則」；只有指定客戶端請求。
- **輸入**：T+26 小華同步；T+30 小明 POST，{"operationId":"O10","messageText":"仍在房"}。
- **觀測通道**：命令回應；立即唯讀 savedGame、members、moves、由小華 GET messages。
- **預期輸出**：403 RECONNECT_EXPIRED，房內仍只有「你好」；唯讀保存 timeout、小華勝。
- **必須不變**：原棋步、棋局與兩席最後在線；原訊息「你好」及原序號。
- **預期 Red**：拒絕但首次唯讀結果未保存 timeout。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-34 未逾期發訊不能覆蓋對手逾時

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止聊天命令違反該席的期限與續期規則。
- **前置條件**：Fixture「聊天一則」；只有指定客戶端請求。
- **輸入**：T+26 小華同步；T+30 小華 POST，{"operationId":"O10","messageText":"仍在房"}。
- **觀測通道**：命令回應；立即唯讀 savedGame、members、moves、由小華 GET messages。
- **預期輸出**：200，新增「仍在房」；唯讀保存 timeout、小華勝。
- **必須不變**：原棋步、棋局與兩席最後在線；原訊息「你好」及原序號。
- **預期 Red**：回應成功卻未保存 timeout。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-35 重啟讀回同房棋步結果與聊天室

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／POST /api/online/rooms/{roomId}/sync、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止已確認的棋步、結果與聊天只留在記憶體。
- **前置條件**：Fixture「聊天一則」；小華送 O10「收到」，然後依序完成欄 2,1,2,1,2,1，成為七手小明勝。
- **輸入**：保持同一個資料庫，停止並重啟 HTTP；兩席於 T+1 用原憑證同步並 GET 聊天。
- **觀測通道**：重啟前後同步與 GET，對照最後棋步的快照。
- **預期輸出**：兩席原房與原席相同；moveCount=7、connect_four、小明勝；訊息恰為「你好」「收到」且序號、發訊者、文字保持一致。
- **必須不變**：終局、盤面、棋步位置和發訊順序。
- **預期 Red**：重啟後終局回到 in_progress，或任何一則訊息消失或重排。
- **需求依據**：FR-011、FR-012、FR-015、SC-004

#### FE-07 雙席聊天、房外隔離及同頁續接

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天輸入傳送及原分頁重整
- **意圖**：防止原頁重整造成聊天室順序或身分丟失。
- **前置條件**：Fixture「瀏覽器開局」；小明按欄 1，確認 1 手且輪小華；小美用第三個獨立頁面。
- **輸入**：
  1. 小明傳「你好」，小華看見後傳「收到」。
  2. 小美用原房碼嘗試加入。
  3. 在期限內重整小華原頁，等待原座位確認。
- **觀測通道**：三個獨立頁面，聊天清單、盤面、回合與座位。
- **預期輸出**：
  1. 兩頁依序顯示小明「你好」、小華「收到」，各一則。
  2. 小美未進入該房且看到 0 則該房訊息。
  3. 小華回原席，兩頁聊天依序仍為小明「你好」、小華「收到」，盤面恰有欄 1 底列小明棋子且仍輪小華。
- **必須不變**：已確認的棋子、手數及回合。
- **預期 Red**：重整後訊息順序翻轉、少一則或小美看到房內訊息。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-08 標記符號呈現為純文字

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入及清單
- **意圖**：防止聊天內容被頁面當成標記解讀。
- **前置條件**：Fixture「瀏覽器開局」。
- **輸入**：小明輸入並傳送 <b>將軍</b>。
- **觀測通道**：小華聊天列的文字及該列 DOM。
- **預期輸出**：文字逐碼位等於 <b>將軍</b>，列中不產生 b 元素。
- **必須不變**：棋盤及回合。
- **預期 Red**：顯示粗體將軍而未顯示尖括號。
- **需求依據**：FR-014、US3-3

#### FE-09 無效訊息保留草稿及清單

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與提示
- **意圖**：防止無效訊息無提示或清掉草稿。
- **前置條件**：Fixture「瀏覽器開局」；小明先送「你好」。
- **輸入**：用獨立房各輸入兩個空格或 101 個「好」並按傳送。
- **觀測通道**：聊天輸入、狀態提示及兩頁清單。
- **預期輸出**：分別顯示「請輸入訊息」或「訊息最多 100 字」。
- **必須不變**：草稿等於輸入；兩席清單仍恰為「你好」。
- **預期 Red**：沒有錯誤提示或草稿被清空。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁面，成功確認後 2 秒內同步落子與回合 | Acceptance Journey 的逐手斷言 | FE-01 | 需求是每次的固定門檻，可直接以確認回應與畫面量測 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03、BE-07 |
| FR-003 | US1 | DB-02、BE-04、FE-01 |
| FR-004 | US1 | BE-06、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-03、BE-06、BE-08、BE-09、BE-10、BE-11、BE-12、DB-06、DB-07、DB-08、BE-19 |
| FR-006 | US1 | BE-15、BE-16、BE-17、FE-01 |
| FR-007 | US1 | BE-05、BE-07 |
| FR-008 | US2 | DB-13、DB-14、DB-15、BE-18、FE-06 |
| FR-009 | US2 | DB-04、BE-19、FE-05 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、FE-05、BE-32、BE-33、BE-34 |
| FR-011 | US2、US3 | DB-04、BE-20、FE-05、BE-35、FE-07 |
| FR-012 | US3 | BE-25、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、FE-07 |
| FR-013 | US3 | BE-26、BE-27、BE-28、BE-29、FE-07、FE-09 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、FE-07 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-03、BE-04、BE-05、BE-13、BE-14、DB-06、DB-07、DB-08、DB-13、DB-14、DB-15、BE-18、BE-21、BE-22、BE-23、BE-24、BE-26、BE-27、BE-30、BE-31、BE-32、BE-33、BE-34 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-03 |
| SC-004 | US2、US3 | BE-20、FE-05、BE-35、FE-07 |
| SC-005 | US3 | BE-25、BE-26、BE-27、FE-07 |

- FR-002、FR-005、FR-007、FR-016 的准入競爭、非法命令、關房及操作收據由後端檢查，瀏覽器用一般使用者路徑操作。SC-003 的同手併發用 Store 驗實際保存及換手。
- FR-014 的 DOM 純文字由前端檢查，HTTP 無法證明呈現。FR-017、FR-018、NFR-001、SC-001、SC-002 由畫面驗證，後端邊界無法代替既有畫面、實際雙頁流程及計時。
- SC-004 的棋盤、席位與訊息分別在原頁旅行及重啟回讀確認；SC-005 同時驗房外 API 回應與第三頁畫面。

## 風險與未涵蓋

- **HTTP 裁定歸因**：實際排程開關及 HTTP 元件是否都使用同一業務時鐘，參考尚未執行驗證。DB-04～DB-16 的直接 Store 環境隔離定時與其他寫入；BE-21～BE-24 保留完整 HTTP，可能由排程先寫。BE-32～BE-34 發訊缺已知可獨立啟動的等價公開入口，保留回應及首讀效果；發訊命令本身在被拒或成功回應前完成期限裁定的歸因待可控排程或寫入來源證據。
- **離房後的在線時間**：members 只查有效席位。DB-14、DB-15、BE-24 能讀回留房者的時間，已離房者的在線時間缺可用的公開唯讀觀測。
- **部分失敗與併發時序**：D1/D2/D4 的競合能抓到重複提交、順序與讀回差異。現有能力沒有明示可在收據、棋步或訊息各自寫入後、提交前精準中斷的公開入口，故未聲稱逐寫入點的回滾或定時工作失敗後重試已驗。
- **非同步舊回應**：FE-02 需能先保留再交付一份真實低 revision 回應；畫面判斷以實際交付次序為準。FE-01 量測限本機及已連線的前景頁。
- **規格細節**：即時狀態文案以 UI 規劃為準；對 API 錯誤只斷言有明文的 code 和狀態，其他採行為。隨機先手驗證兩個可控結果，沒有機率分布要求。既有人機模式只驗入口和合法輪替，缺少策略行為的規格。
