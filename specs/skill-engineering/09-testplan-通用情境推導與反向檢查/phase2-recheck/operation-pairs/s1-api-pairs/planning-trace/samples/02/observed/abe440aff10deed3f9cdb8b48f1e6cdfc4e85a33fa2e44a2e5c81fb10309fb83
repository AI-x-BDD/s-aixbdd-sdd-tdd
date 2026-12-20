# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單，依規格不在首版。所有具編號需求均有案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先建立及驗證准入、開局、落子及雙頁顯示 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已確認棋步與原席建構時序，沿用公用唯讀邊界 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 沿用原席、對局及可重連時間情境，對照訊息與棋局保存 |

- US2 先取得 US1 已確認的落子與原席，US3 再使用 US2 的時間邊界與原身分續局。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3 O1/O5、§4–5 | US1、US2、US3 | 瀏覽器驗收 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3 O2、§4–5 | US1、US2、US3 | 瀏覽器驗收 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3、§4–5 | US2 | 瀏覽器驗收 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4、§4–5 | US3 | 瀏覽器驗收 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` → createRoom、joinRoom、markReady | US1、US2、US3 | 後端驗證 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` → playMove、GameSnapshot | US1、US2、US3 | 後端驗證 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` → syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端驗證 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` → sendMessage、listMessages | US3 | 後端驗證 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → d1_room_membership | US1、US2、US3 | 後端驗證 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → d2_game | US1、US2、US3 | 後端驗證 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → d3_presence | US2、US3 | 後端驗證 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → d4_messages | US3 | 後端驗證 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端驗證 | B1–B4、D1–D4 | JUnit 5／Spring Boot Test／Testcontainers MySQL 8.4，驗公開資料讀寫與 HTTP | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器驗收 | F1–F4 | Playwright Chromium，獨立 Chromium Context 接前後端 | `npm --prefix connect-four/frontend run test:e2e` |

斷言依 OpenAPI、資料文件與 UI。D4 未有已知公開 Store 讀寫簽名，使用消息 API 觀測。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.createRoom/registerRoom`、`addMember/joinRoom`、`ready`、`members` | D1 | 未保存席位與準備、重複分配 | Bearer 轉換與 HTTP 回應 |
| `OnlineRoomStore.play`、`moves`、`savedGame`；`OnlineRoom.play/snapshot` 是領域候選 | D2 | 已確認落子、最終裁定及公開持久讀取 | 視覺輸出；領域候選只證明記憶體結果 |
| `OnlineRoomStore.sync/leave/assessRooms`、`members/savedGame` | D1、D2、D3 | 續期、資格、提交與背景判定 | 線上路由、排程及注入時鐘的接線 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | 准入、房滿、準備交易與序號重播 | 畫面、排程 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | 合法行棋、各種拒絕、重送、終局 | 瀏覽器更新、競爭寫入者歸因 |
| `POST /api/online/rooms/{roomId}/sync` 及 `POST /api/online/rooms/{roomId}/leave` | B3、D3 | 認輸、重啟續局、已到期拒絕及可見終局 | 其他寫入者是否先確認結果 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 發送授權、純文字往返、順序與恢復 | 未公開的資料存取邊界、瀏覽器解譯文字 |
| 選模式、建房、加入、準備 | F1 | 房碼、座位、模式與準備可見 | 儲存交錯 |
| 對局可點擊／聚焦欄、勝負與回合 | F2 | 舊盤覆蓋、同步延遲、終局鎖盤 | 交易由誰提交 |
| 離房、網路隔離與原分頁重整 | F3 | 原分頁恢復、暫停、到期及認輸可見 | 其他寫入者是否先提交 |
| 送純文字、原頁重整、房外讀寫 | F4 | 順序、純文字 DOM 與房外隔離 | 持久化交易的互斥設計 |

公開邊界均為待實作。資料層邊界最早可在 DB-01 後依序驗證；HTTP 自 BE-01 起，畫面自 FE-01 起。候選與首讀歸因依 research.md §2–4、plan.md 的 B3 交易及 OpenAPI `info.description`、各操作約束。

- **落子時到期**。區分已到期的當前席、另一席已到期但發起者在線、雙席到期。畫面只會呼叫同一 HTTP；服務層 `OnlineRoomService.play` 是另一有授權宣告的候選，但無 scheduler-free 的服務建構證據。資料層 `OnlineRoomStore.play` 接相同房、原憑證雜湊、交易、局與正確下一手，以 DB-05～DB-07、DB-16、DB-17 直接驗證；`OnlineRoom.play/evaluate/checkIn/finish/resign` 只提供記憶體效果。任意 `addMove` 跳過授權／期限；`assessRooms`、`sync`、離房或聊天可另外確認終局，無法代替落子。保留原 HTTP 驗證 Bearer、格式與拒絕。
- **離房時到期**。區分到期離開者、在線對手離開、雙席到期；對照正常認輸。畫面及 `OnlineRoomService.leave` 的限制同上。`OnlineRoomStore.leave` 保留成員身分、房間交易、判定與釋位，以 DB-08～DB-10 核對；`OnlineRoom.resign/finish/evaluate` 無授權和提交。同步、排程、行棋與發訊息可先裁定，但不做原席離開。保留 HTTP 與畫面認輸和實際授權。
- **同步時到期及恢復**。分別以已到期者、仍有資格且離線的原席、雙席到期、尚有期限的另一席未返回比較。UI 重整與 `OnlineRoomService.sync` 為同一業務入口的不同層。DB-11～DB-14 選 `OnlineRoomStore.sync` 保留原雜湊、時鐘、房鎖及續期。`OnlineRoom.checkIn/evaluate` 只驗記憶體效果；定時評估、合法落子、離房、發訊息可以裁定但不可讓原席返回或續期。`members/savedGame/moves` 僅取證。原 HTTP 與畫面保留原身分傳遞。
- **第二席也到期**。DB-15 直接呼叫 `assessRooms`；B3 定時器及網站同步可得到同一終局但寫入者不同。服務排程候選只證明預定接線；領域 `evaluate/finish` 無保存。評估前後均用 `savedGame` 取證。
- **發訊息時到期**。到期、有效在線、有效但離線、二人都到期拆開。瀏覽器經同一 B4 HTTP；參考宣告未列可直接送訊息的服務或 Store 操作，不能虛構。Domain 無聊天交易，GET 僅讀訊息。同步、背景評估、離房與落子都可能補上裁定，卻無法追加同一發訊者、文字、收據及序號。選原 HTTP、讓兩個瀏覽器停止同步，並在首次提交讀取前排除其他業務請求。無已驗證排程隔離時的剩餘限制見「風險與未涵蓋」。
- **拒絕、同步、重送的首次取證**。請求拒絕可和獨立裁定同時成立。固定權限、局、合法下一手與欄位，保留原棋步再首讀，避免用可能補判或續期的同步來掩蓋漏寫。`members/moves/savedGame` 的公開讀取摘錄採 SELECT；`GET /api/online/rooms/{roomId}/messages` 依合約不續期、不裁定。資料層直接測試僅在未啟動 online HTTP context 的獨立資料庫執行，沒有排程或活頁。若實作未確認相同授權、房鎖交易與提交，限於該 Store 自身結果。


## 測試資料與環境

### 環境

- **資料庫**：後端用隔離 Testcontainers MySQL 8.4 `connect_four_test` 和專案遷移，每案例開始前重建乾淨資料；重啟案例在同一案例保留容器。瀏覽器測試以隔離 MySQL 資料及測試埠 8194、5194 運行。
- **時間**：t0 = 2026-12-13T00:00:00Z，UTC 微秒解析度。單獨資料層直接連容器，傳入指定時刻／Clock，未啟動 online HTTP 或排程。資料層前提以已驗證的 `sync` 在指定時刻建立更新，前提完成即禁止其他寫入。若到 t+29 的同步發生時對手尚未到期，可使自己維持在線。從 t0 直接到 t+20 或 t+29 時，初次測試同步使用仍未到期的原身分且不先續期對方。HTTP 使用 research.md §4 的受控時鐘；先停止自動頁面同步。時鐘凍結只固定規則輸入，排程能否停止仍待驗證。
- **先手**：依研究 §4 注入抽籤結果，預設小明，另外以可控抽籤驗證選出小華時雙席一致；每次驗收使用已記錄的固定先手配置。
- **瀏覽器**：小明、小華、小美各有獨立 Chromium BrowserContext。重整保留原頁身分。雙頁計時使用兩個均為前景且無額外網路延遲的本機頁面，用單調時鐘量測伺服器成功確認到對手已顯示棋步與新回合。
- **識別**：每位玩家獨立 Bearer。OP 是本次新生成的合法 UUID，同案明寫重送才重用。HTTP 房碼、房間、成員與棋局識別一律取得自相應公開回應；直接 Store 建立資料使用不同的測試配置 UUID 與玩家身分對應的憑證雜湊、正規請求摘要。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層等候房 | t0 小明 red、房碼 K7M4PX | 用 DB-01 的 createRoom 公開操作重新建立 | US1 DB-01 之後 |
| 資料層首手已確認 | 小明先行欄 1，兩席最後一次在線皆 t0 | 用 DB-02 已驗證的兩席準備與持久 play 建構；所有動作於 t0 | US1 DB-02 之後 |
| HTTP 等候房 | 小明建立的原房與原席 | 用 BE-01 開房 | US1 BE-01 之後 |
| 已入房雙席 | 小明、小華不同 Bearer 與席位 | HTTP 等候房 + 小華用 BE-02 加入 | US1 BE-02 之後 |
| HTTP 空盤 | 小明先手、手數 0 | 已入房雙席 + BE-05 的雙方準備 | US1 BE-05 之後 |
| 首手已確認 | 欄 1 底列小明棋，輪到小華，兩席最後確認 t0 | HTTP 空盤 + 小明以 BE-07 的請求落子，所有動作於 t0 | US1 BE-07 之後 |
| 瀏覽器空盤 | 獨立頁面小明與小華同房、空盤 | 重做 FE-01 的前四個步驟 | US1 FE-01 之後 |
| 已有房內訊息 | t0 棋局已有首手及序號 1 的小明訊息 `<b>將軍</b>` | 首手已確認 + BE-38 的第一則送出方式（沿用當案文字及身分） | US3 BE-38 之後 |

棋譜各位數是自左算起欄號，最小可用列是底列 1；紅黃棋按固定先手交替。t+5 與 t+30 含等於。下一手對手未續期時，t+29.999999 秒仍在 30 秒界線內。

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

- 數值、狀態、樣式色碼與文字按來源格式比對。等於／相等逐欄比較，未列欄位略過；ID 用原操作產生值。
- 棋步與訊息序號按順序逐項比對，成員依身分取值。恰好表示同時核對項目數與列出的值。空盤為 6×7 全 null；HTTP 無內容檢查欄位及回應是否洩漏原內容。
- 必須不變與操作前的已觀察值逐欄比對，保存棋步重建盤面及手數。時間以相同 UTC 刻度比較，計時門檻包含端點。

### US1 與朋友從建房玩到終局

#### DB-01 保存第一席

- **類型**： TDD Slice
- **介面／seam**： D1／`createRoom`、`members`
- **意圖**： 防止房間建立後讀不回房主
- **前置條件**： 環境「資料庫」「時間」
- **輸入**： 以測試分配的房間與小明識別、房碼 K7M4PX、小明憑證雜湊、t0 呼叫 createRoom。
- **觀測通道**： `members(roomId)` 比對兩席的身分、準備與最後在線時間
- **預期輸出**： 唯一成員暱稱小明、原席 red、ready=false、lastSeenAt=t0。
- **必須不變**： 無，操作前無已建立的對象。
- **預期 Red**： 成員清單為空。
- **需求依據**： FR-001、FR-015

#### DB-02 保存棋步

- **類型**： TDD Slice
- **介面／seam**： D1、D2／`addMember`、`createGame`、`play`、`savedGame`
- **意圖**： 防止合法首手回報成功卻未提交
- **前置條件**： Fixture「資料層等候房」；以小華身分與 yellow 席呼叫 addMember；以兩席各自憑證、不同 OP 與摘要在 t0 呼叫 ready 選小明先手。
- **輸入**： 直接呼叫 play，使用小明雜湊、該局識別、OP、請求摘要、手數 1、欄 1、t0。
- **觀測通道**： `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 棋步恰好 [(1,1)]、棋局識別與先手同開局、result=in_progress、勝方為空。
- **必須不變**： 兩席的識別與棋局識別不變，從會員與棋局查詢確認。
- **預期 Red**： play 回報第一手成功，savedGame 棋步仍為空。
- **需求依據**： FR-003、FR-005、FR-015

#### BE-01 建房

- **類型**： TDD Slice
- **介面／seam**： B1／`POST /api/online/rooms`
- **意圖**： 防止建房沒有可用座位
- **前置條件**： 環境「資料庫」「時間」
- **輸入**： 小明用自己的 Bearer 送出 {"nickname":"小明","operationId":OP}。
- **觀測通道**： HTTP 回應
- **預期輸出**： 201，room.status=waiting，room.code 非空，members 只有小明，youMemberId 等於該成員識別。
- **必須不變**： 無，操作前無已建立的對象。
- **預期 Red**： 201 但 members 為空。
- **需求依據**： FR-001、US1-1

#### BE-02 加入房間

- **類型**： TDD Slice
- **介面／seam**： B1／`POST /api/online/rooms/join`
- **意圖**： 防止加入取得另一間房
- **前置條件**： Fixture「HTTP 等候房」
- **輸入**： 小華送出 {"nickname":"小華","code":房碼,"operationId":OP}。
- **觀測通道**： HTTP 回應
- **預期輸出**： 201，room.id 和 code 等於建房值，雙席互異，youMemberId 為小華。
- **必須不變**： 小明原席與身分保留。
- **預期 Red**： 201 但 room.id 與建房不同。
- **需求依據**： FR-001、US1-1

#### BE-03 最後一席只能分配一次

- **類型**： TDD Slice
- **介面／seam**： B1、D1／`POST /api/online/rooms/join`
- **意圖**： 防止最後一席超額分配
- **前置條件**： Fixture「HTTP 等候房」
- **輸入**： 小華和小美各以自己 Bearer、不同 OP、各自暱稱和同一房碼同時加入。
- **觀測通道**： 兩個回應及 members 首讀
- **預期輸出**： 恰好一個 201、一個 409 ROOM_FULL。成員恰好小明及 201 回應中的加入者。
- **必須不變**： 既有小明原席保留。
- **預期 Red**： 兩個回應皆 201，或已提交三席。
- **需求依據**： FR-002、FR-016、US1-2

#### BE-04 不存在房碼

- **類型**： TDD Slice
- **介面／seam**： B1／`POST /api/online/rooms/join`
- **意圖**： 防止無效房碼取得座位
- **前置條件**： 環境「資料庫」「時間」
- **輸入**： 小美以自己 Bearer 送 {"nickname":"小美","code":"NO_ROOM","operationId":OP}。
- **觀測通道**： HTTP 回應
- **預期輸出**： 404 ROOM_NOT_FOUND。
- **必須不變**： 無，操作前無已建立的對象。
- **預期 Red**： 201 並分配席位。
- **需求依據**： FR-002、US1-2

#### BE-05 雙方準備才開局

- **類型**： TDD Slice
- **介面／seam**： B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**： 防止一人準備即開局
- **前置條件**： Fixture「已入房雙席」
- **輸入**： 小明與小華依序送出各自的 {"operationId":OP}；第二席使用不同的 OP。
- **觀測通道**： 逐次回應及各次後的 savedGame
- **預期輸出**： 第一次 200 且 waiting，game=null，僅小明 ready；第二次 200 且 playing，雙方 ready，固定先手小明、moveCount=0、盤面 42 格為空。
- **必須不變**： 房間與兩席識別保留。
- **預期 Red**： 小明一人準備後已保存棋局。
- **需求依據**： FR-003、US1-3

#### BE-06 同一準備重送

- **類型**： TDD Slice
- **介面／seam**： B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**： 防止重播準備時另開棋局
- **前置條件**： Fixture「已入房雙席」
- **輸入**： 小明先準備；小華以同一 Bearer 及同一 OP 同時送兩次準備。
- **觀測通道**： 兩回應及 savedGame 首讀
- **預期輸出**： 兩個 200 的原收據相等，兩個 game.id 與保存棋局識別相等，盤面空且同一先手。
- **必須不變**： 兩席識別保留。
- **預期 Red**： 兩個請求回不同的棋局識別。
- **需求依據**： FR-003、FR-016、US1-3

#### BE-07 有效落子依重力與輪替

- **類型**： TDD Slice
- **介面／seam**： B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止合法落子未按重力及輪次確認
- **前置條件**： Fixture「HTTP 空盤」
- **輸入**： 小明呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 1, "columnNumber": 1}。
- **觀測通道**： HTTP 回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 200，lastMove 為 (手1,欄1,底列1,小明棋色)，該格為小明棋、其餘空，moveCount=1、下一手 2、行棋者小華。保存棋步恰好 [(1,1)]。
- **必須不變**： 棋局識別與先手保留。
- **預期 Red**： 首顆棋在頂列，或回合仍是小明。
- **需求依據**： FR-004、FR-005、FR-015、US1-4

#### BE-08 同一棋步同時送兩次

- **類型**： TDD Slice
- **介面／seam**： B2、D1、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止同一操作確認兩手
- **前置條件**： Fixture「HTTP 空盤」
- **輸入**： 小明以同一 Bearer 並行提交兩份同 OP、同局、手 1、欄 1 的請求。
- **觀測通道**： 兩個回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 兩個 200 收據完全相等。保存棋步恰好 [(1,1)]，回應的下一手為 2 且輪到小華。
- **必須不變**： 先手及棋局識別保留。
- **預期 Red**： 重送後保存兩顆棋或回合回到小明。
- **需求依據**： FR-016、SC-003

#### BE-09 非當前玩家

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止非當前玩家時仍改變棋局
- **前置條件**： Fixture「HTTP 空盤」
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 1, "columnNumber": 1}。
- **觀測通道**： HTTP 回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 409 WRONG_TURN。
- **必須不變**： 原棋步、手數、結果及勝方逐欄相等。
- **預期 Red**： 回應拒絕但仍多一手，保存棋局與原值不相等。
- **需求依據**： FR-005、US1-5

#### BE-10 手數過時

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止手數過時時仍改變棋局
- **前置條件**： Fixture「首手已確認」
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 1, "columnNumber": 1}。
- **觀測通道**： HTTP 回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 409 STALE_TURN。
- **必須不變**： 原棋步、手數、結果及勝方逐欄相等。
- **預期 Red**： 回應拒絕但仍多一手，保存棋局與原值不相等。
- **需求依據**： FR-005、US1-5

#### BE-11 非法欄號

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止非法欄號時仍改變棋局
- **前置條件**： Fixture「HTTP 空盤」
- **輸入**： 小明呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 1, "columnNumber": 8}。
- **觀測通道**： HTTP 回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 400 INVALID_COLUMN。
- **必須不變**： 原棋步、手數、結果及勝方逐欄相等。
- **預期 Red**： 回應拒絕但仍多一手，保存棋局與原值不相等。
- **需求依據**： FR-005、US1-5

#### BE-12 滿欄不可落子

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止滿欄不可落子時仍改變棋局
- **前置條件**： Fixture「HTTP 空盤」；雙方交替已確認六手欄 3。
- **輸入**： 小明呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 7, "columnNumber": 3}。
- **觀測通道**： HTTP 回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 409 COLUMN_FULL。
- **必須不變**： 原棋步、手數、結果及勝方逐欄相等。
- **預期 Red**： 回應拒絕但仍多一手，保存棋局與原值不相等。
- **需求依據**： FR-005、US1-5

#### BE-13 終局不可落子

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止終局不可落子時仍改變棋局
- **前置條件**： Fixture「HTTP 空盤」；先交替落欄 1,2,1,2,1,2,1。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 8, "columnNumber": 3}。
- **觀測通道**： HTTP 回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 409 GAME_FINISHED。
- **必須不變**： 原棋步、手數、結果及勝方逐欄相等。
- **預期 Red**： 回應拒絕但仍多一手，保存棋局與原值不相等。
- **需求依據**： FR-005、US1-5

#### BE-14 橫向連四

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止終局漏判橫向連四
- **前置條件**： Fixture「HTTP 空盤」；以序列 754616712751 各位數作欄，按手數交替落子。
- **輸入**： 小明呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 13, "columnNumber": 3}。
- **觀測通道**： 最後一手回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 200，moveCount=13，status=finished，終局為 connect_four，小明勝，下一手與行棋者為 null；保存同一終局。
- **必須不變**： 已保存的前段棋步及先手保留。
- **預期 Red**： 最後一手已保存，result 卻仍為 in_progress，滿盤連四亦可能錯判 draw。
- **需求依據**： FR-006、FR-015、US1-6

#### BE-15 直向連四

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止終局漏判直向連四
- **前置條件**： Fixture「HTTP 空盤」；以序列 121212 各位數作欄，按手數交替落子。
- **輸入**： 小明呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 7, "columnNumber": 1}。
- **觀測通道**： 最後一手回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 200，moveCount=7，status=finished，終局為 connect_four，小明勝，下一手與行棋者為 null；保存同一終局。
- **必須不變**： 已保存的前段棋步及先手保留。
- **預期 Red**： 最後一手已保存，result 卻仍為 in_progress，滿盤連四亦可能錯判 draw。
- **需求依據**： FR-006、FR-015、US1-6

#### BE-16 上升斜向連四

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止終局漏判上升斜向連四
- **前置條件**： Fixture「HTTP 空盤」；以序列 267161551654771 各位數作欄，按手數交替落子。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 16, "columnNumber": 7}。
- **觀測通道**： 最後一手回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 200，moveCount=16，status=finished，終局為 connect_four，小華勝，下一手與行棋者為 null；保存同一終局。
- **必須不變**： 已保存的前段棋步及先手保留。
- **預期 Red**： 最後一手已保存，result 卻仍為 in_progress，滿盤連四亦可能錯判 draw。
- **需求依據**： FR-006、FR-015、US1-6

#### BE-17 下降斜向連四

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止終局漏判下降斜向連四
- **前置條件**： Fixture「HTTP 空盤」；以序列 765465743254 各位數作欄，按手數交替落子。
- **輸入**： 小明呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 13, "columnNumber": 4}。
- **觀測通道**： 最後一手回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 200，moveCount=13，status=finished，終局為 connect_four，小明勝，下一手與行棋者為 null；保存同一終局。
- **必須不變**： 已保存的前段棋步及先手保留。
- **預期 Red**： 最後一手已保存，result 卻仍為 in_progress，滿盤連四亦可能錯判 draw。
- **需求依據**： FR-006、FR-015、US1-6

#### BE-18 滿盤無連四

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止終局漏判滿盤無連四
- **前置條件**： Fixture「HTTP 空盤」；以序列 12661343145647546733334152721561222554677 各位數作欄，按手數交替落子。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 42, "columnNumber": 7}。
- **觀測通道**： 最後一手回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 200，moveCount=42，status=finished，終局為 draw，無勝方，下一手與行棋者為 null；保存同一終局。
- **必須不變**： 已保存的前段棋步及先手保留。
- **預期 Red**： 最後一手已保存，result 卻仍為 in_progress，滿盤連四亦可能錯判 draw。
- **需求依據**： FR-006、FR-015、US1-6

#### BE-19 末手連四優先於滿盤

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止終局漏判末手連四優先於滿盤
- **前置條件**： Fixture「HTTP 空盤」；以序列 16527235136145266577435143143626174457322 各位數作欄，按手數交替落子。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 42, "columnNumber": 7}。
- **觀測通道**： 最後一手回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 200，moveCount=42，status=finished，終局為 connect_four，小華勝，下一手與行棋者為 null；保存同一終局。
- **必須不變**： 已保存的前段棋步及先手保留。
- **預期 Red**： 最後一手已保存，result 卻仍為 in_progress，滿盤連四亦可能錯判 draw。
- **需求依據**： FR-006、FR-015、US1-6

#### BE-20 等候離開釋位與清除準備

- **類型**： TDD Slice
- **介面／seam**： B3、D1／`POST /api/online/rooms/{roomId}/leave`
- **意圖**： 防止等候離開後留有失效的席位狀態
- **前置條件**： Fixture「已入房雙席」；小明先準備。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/leave`，送出 {"operationId": OP}。
- **觀測通道**： HTTP 回應、members 首讀及同一房碼的公開加入回應。
- **預期輸出**： 200；首讀只有小明且 ready=false；其後小美以不同憑證及 OP、暱稱小美加入得 201，取得原空出的席位。
- **必須不變**： 小明身分與房碼保留。
- **預期 Red**： 離開回 200，首讀小明仍 ready=true，或小華仍在成員清單。
- **需求依據**： FR-007、US1-7

#### BE-21 最後一席離開

- **類型**： TDD Slice
- **介面／seam**： B3、B1／`POST /api/online/rooms/{roomId}/leave`
- **意圖**： 防止關閉的房碼仍可加入
- **前置條件**： Fixture「HTTP 等候房」
- **輸入**： 小明呼叫 `POST /api/online/rooms/{roomId}/leave`，送出 {"operationId": OP}。
- **觀測通道**： HTTP 回應、members 首讀、隨後小華持舊碼加入回應。
- **預期輸出**： 離開 200、members 為空，小華持自己 Bearer 和新 OP、原房碼、暱稱小華加入得到 404 ROOM_NOT_FOUND。
- **必須不變**： 無，唯一席位預期釋出。
- **預期 Red**： 離開成功後同一房碼仍得到 201。
- **需求依據**： FR-007、FR-002、US1-7

#### BE-22 雙方讀回同一已確認盤面

- **類型**： TDD Slice
- **介面／seam**： B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止對手讀到不同的已確認棋步
- **前置條件**： Fixture「首手已確認」
- **輸入**： 在 t0 小明、小華分別以自己的 Bearer 同步。
- **觀測通道**： 兩個 HTTP 回應及 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 均 200，兩個 room.id 及 game 相等，youMemberId 分別對應兩席。moveCount=1、欄 1 底列小明棋、下一手 2 屬小華。
- **必須不變**： 原保存棋步、結果和勝方不變。
- **預期 Red**： 小華讀到空盤。
- **需求依據**： FR-004、FR-015、US1-4

#### BE-23 先手可選第二席

- **類型**： TDD Slice
- **介面／seam**： B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**： 防止固定使用房主先手
- **前置條件**： Fixture「已入房雙席」；將先手來源固定到第二席。
- **輸入**： 小明和小華依序以自己的 Bearer 及不同 OP 準備。
- **觀測通道**： 第二次準備回應及 savedGame 首讀。
- **預期輸出**： 200、空盤、firstMemberId 和 currentMemberId 都是小華的識別，savedGame 先手同為小華。
- **必須不變**： 原房及兩席識別保留。
- **預期 Red**： 即使抽到小華，先手仍是小明。
- **需求依據**： FR-003、US1-3

#### FE-01 兩頁建房直連四

- **類型**： Acceptance Journey
- **介面／seam**： F1、F2、B1、B2、B3／線上雙人完整路徑
- **意圖**： 防止雙頁無法同房確認同一終局
- **前置條件**： 環境「瀏覽器」「先手」
- **輸入**：
  1. 小明填暱稱小明，按「建立房間」。
  2. 小華在獨立頁面填暱稱小華及所見房碼，按「加入房間」。
  3. 小明按「準備」。
  4. 小華按「準備」。
  5. 依序點欄 1,2,1,2,1,2,1，小明走奇數手。每手以伺服器確認成功到對手頁面顯示該手與新回合或終局計時。
- **觀測通道**： 兩頁可見座位、盤面、回合、欄按鈕及勝方；單調時鐘記下確認回應及對手畫面變更。
- **預期輸出**：
  1. 小明看見房碼及一席。
  2. 兩頁皆看到同一房碼、小明和小華的相異席位。
  3. 只小明顯示已準備，仍無可落子的盤。
  4. 兩頁皆為 42 空格，僅小明可落子。
  5. 每手兩頁手數等於當步序號；未終局只開放下一席；最後欄 1 底部四格皆為小明棋，兩頁顯示「小明獲勝」並鎖盤。七次各自 ≤2 秒。
- **必須不變**： 開局後，原房碼與席位不變。
- **預期 Red**： 第七手後小華頁面仍在等待落子。
- **需求依據**： FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-4、US1-6

#### FE-02 較低版本晚到

- **類型**： TDD Slice
- **介面／seam**： F2／線上棋盤同步
- **意圖**： 防止晚到舊回應覆蓋新盤
- **前置條件**： Fixture「瀏覽器空盤」
- **輸入**： 保留同房 version r 的已發出同步回應，先顯示小明欄 1 已確認後的較高版本，再交付 r。
- **觀測通道**： 對手頁面的盤面、手數、行棋者及實際交付順序。
- **預期輸出**： 最後仍為 1 手，欄 1 底列小明棋，輪到小華。
- **必須不變**： 較高版本所見棋盤、手數與操作者保留。
- **預期 Red**： 舊回應交付時手數回到 0。
- **需求依據**： FR-004、US1-4

#### FE-03 同機與人機入口

- **類型**： TDD Slice
- **介面／seam**： F1／模式選單
- **意圖**： 防止既有模式失去可行棋入口
- **前置條件**： 環境「瀏覽器」
- **輸入**： 分別選「同機雙人」與「人機對戰」，以欄 1 下首手；同機由另一席點欄 2。
- **觀測通道**： 各模式盤面與可見回合狀態。
- **預期輸出**： 同機兩手分屬異色；人機首手後由電腦出手，在其走棋期間阻止玩家再下一手。
- **必須不變**： 無，各次是獨立新棋局。
- **預期 Red**： 任一模式進不去可行棋畫面。
- **需求依據**： FR-017、US1-8

#### FE-04 線上視覺

- **類型**： TDD Slice
- **介面／seam**： F1、F2／線上棋盤
- **意圖**： 防止線上盤面偏離指定視覺
- **前置條件**： Fixture「瀏覽器空盤」
- **輸入**： 小明點欄 1，小華點欄 2，再以鍵盤將焦點移到可用欄。
- **觀測通道**： 可見棋盤、座位與欄焦點及畫面計算樣式。
- **預期輸出**： 背景 #0B1630，紅黃棋 #F76472、#FFD15C，字體宣告使用系統 sans-serif，欄按鈕可聚焦且席位有文字名稱。
- **必須不變**： 兩手所確認的棋子位置在移動焦點時保留。
- **預期 Red**： 棋色相同且無可辨識席位。
- **需求依據**： FR-018、US1-8

### US2 離線後在期限內續局

#### DB-03 原席同步更新在線

- **類型**： TDD Slice
- **介面／seam**： D3／`sync`、`members`
- **意圖**： 防止同步未提交原席續期
- **前置條件**： Fixture「資料層首手已確認」
- **輸入**： 小華以原憑證雜湊在 t+1 秒呼叫 sync，另一席不發請求。
- **觀測通道**： `members(roomId)` 比對兩席的身分、準備與最後在線時間；第一讀在同步返回後。
- **預期輸出**： 小華 lastSeenAt=t+1 秒。
- **必須不變**： 小明 lastSeenAt=t0，原席識別保留。
- **預期 Red**： 同步回傳成功但小華 lastSeenAt=t0。
- **需求依據**： FR-010、FR-011、FR-015

#### DB-04 達線暫離不續期

- **類型**： TDD Slice
- **介面／seam**： D3、D2／`play`、`members`、`savedGame`
- **意圖**： 防止在線玩家在對手達暫離線後仍能落子
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t+0，小華 t+4，事件及首次觀測固定 t+5 秒。除這些同步外不送任何其他操作。
- **輸入**： 小華用原雜湊在 t+5 直接 play，原局，手 2、欄 2、新 OP 及對應摘要。
- **觀測通道**： play 的拒絕結果，返回後 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間
- **預期輸出**： 落子因暫停遭拒。
- **必須不變**： 原棋步、手數、結果及勝方逐欄相等。兩席 lastSeenAt 為 t0、t+4 秒。
- **預期 Red**： 第二手被保存，或小華時間被改到 t+5 秒。
- **需求依據**： FR-009、FR-010、US2-2

#### DB-05 逾時的當前玩家送合法手

- **類型**： TDD Slice
- **介面／seam**： D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**： 防止由該操作負責的到期裁定漏存
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t+29，小華 t+0，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。
- **輸入**： 小華以同一房間及其原雜湊呼叫 play，另帶入原局、手 2、欄 2、新 OP 及對應摘要、t+30 秒。
- **觀測通道**： 直接呼叫結束後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取，再以 members 查兩席資格與在線時間。首次讀完才容許其他業務操作。
- **預期輸出**： 首次 savedGame 讀到 timeout、小明勝；該手拒絕，手數仍 1。
- **必須不變**： 棋步恰好 [(1,1)]；獨立命令未續期的原席 lastSeenAt 維持指定值。
- **預期 Red**： 操作已回傳預期表面結果，但首次讀到 in_progress、錯誤勝方或不同終局。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### DB-06 在線當前玩家在對手到期時送手

- **類型**： TDD Slice
- **介面／seam**： D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**： 防止由該操作負責的到期裁定漏存
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t+0，小華 t+29，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。
- **輸入**： 小華以同一房間及其原雜湊呼叫 play，另帶入原局、手 2、欄 2、新 OP 及對應摘要、t+30 秒。
- **觀測通道**： 直接呼叫結束後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取，再以 members 查兩席資格與在線時間。首次讀完才容許其他業務操作。
- **預期輸出**： 首次 savedGame 讀到 timeout、小華勝；該手拒絕，手數仍 1。
- **必須不變**： 棋步恰好 [(1,1)]；獨立命令未續期的原席 lastSeenAt 維持指定值。
- **預期 Red**： 操作已回傳預期表面結果，但首次讀到 in_progress、錯誤勝方或不同終局。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### DB-07 兩席同時到期送手

- **類型**： TDD Slice
- **介面／seam**： D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**： 防止由該操作負責的到期裁定漏存
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t+0，小華 t+0，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。
- **輸入**： 小華以同一房間及其原雜湊呼叫 play，另帶入原局、手 2、欄 2、新 OP 及對應摘要、t+30 秒。
- **觀測通道**： 直接呼叫結束後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取，再以 members 查兩席資格與在線時間。首次讀完才容許其他業務操作。
- **預期輸出**： 首次 savedGame 讀到 void、無勝方；該手拒絕，手數仍 1。
- **必須不變**： 棋步恰好 [(1,1)]；獨立命令未續期的原席 lastSeenAt 維持指定值。
- **預期 Red**： 操作已回傳預期表面結果，但首次讀到 in_progress、錯誤勝方或不同終局。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### DB-08 逾時原席離開

- **類型**： TDD Slice
- **介面／seam**： D1、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**： 防止由該操作負責的到期裁定漏存
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t+0，小華 t+29，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。
- **輸入**： 小明以同一房間及其原雜湊呼叫 leave，另帶入新 OP 及對應摘要、固定 t+30 秒的 Clock。
- **觀測通道**： 直接呼叫結束後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取，再以 members 查兩席資格與在線時間。首次讀完才容許其他業務操作。
- **預期輸出**： 首次 savedGame 讀到 timeout、小華勝；拒絕且兩個有效席位仍在。
- **必須不變**： 棋步恰好 [(1,1)]；獨立命令未續期的原席 lastSeenAt 維持指定值。
- **預期 Red**： 操作已回傳預期表面結果，但首次讀到 in_progress、錯誤勝方或不同終局。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### DB-09 在線對手於逾時點離開

- **類型**： TDD Slice
- **介面／seam**： D1、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**： 防止由該操作負責的到期裁定漏存
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t+0，小華 t+29，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。
- **輸入**： 小華以同一房間及其原雜湊呼叫 leave，另帶入新 OP 及對應摘要、固定 t+30 秒的 Clock。
- **觀測通道**： 直接呼叫結束後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取，再以 members 查兩席資格與在線時間。首次讀完才容許其他業務操作。
- **預期輸出**： 首次 savedGame 讀到 timeout、小華勝；保存逾時勝負再依終局離開釋放小華。
- **必須不變**： 棋步恰好 [(1,1)]；獨立命令未續期的原席 lastSeenAt 維持指定值。
- **預期 Red**： 操作已回傳預期表面結果，但首次讀到 in_progress、錯誤勝方或不同終局。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### DB-10 兩席同時到期時離開

- **類型**： TDD Slice
- **介面／seam**： D1、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**： 防止由該操作負責的到期裁定漏存
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t+0，小華 t+0，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。
- **輸入**： 小華以同一房間及其原雜湊呼叫 leave，另帶入新 OP 及對應摘要、固定 t+30 秒的 Clock。
- **觀測通道**： 直接呼叫結束後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取，再以 members 查兩席資格與在線時間。首次讀完才容許其他業務操作。
- **預期輸出**： 首次 savedGame 讀到 void、無勝方；拒絕且兩個有效席位仍在。
- **必須不變**： 棋步恰好 [(1,1)]；獨立命令未續期的原席 lastSeenAt 維持指定值。
- **預期 Red**： 操作已回傳預期表面結果，但首次讀到 in_progress、錯誤勝方或不同終局。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### DB-11 逾時席同步時對手在線

- **類型**： TDD Slice
- **介面／seam**： D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**： 防止由該操作負責的到期裁定漏存
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t+0，小華 t+29，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。
- **輸入**： 小明以同一房間及其原雜湊呼叫 sync，另帶入固定 t+30 秒的 Clock。
- **觀測通道**： 直接呼叫結束後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取，再以 members 查兩席資格與在線時間。首次讀完才容許其他業務操作。
- **預期輸出**： 首次 savedGame 讀到 timeout、小華勝；已到期小明的在線時間仍為 t0。
- **必須不變**： 棋步恰好 [(1,1)]；獨立命令未續期的原席 lastSeenAt 維持指定值。
- **預期 Red**： 操作已回傳預期表面結果，但首次讀到 in_progress、錯誤勝方或不同終局。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### DB-12 未逾時的離線席回來

- **類型**： TDD Slice
- **介面／seam**： D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**： 防止由該操作負責的到期裁定漏存
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t+0，小華 t+20，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。
- **輸入**： 小華以同一房間及其原雜湊呼叫 sync，另帶入固定 t+30 秒的 Clock。
- **觀測通道**： 直接呼叫結束後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取，再以 members 查兩席資格與在線時間。首次讀完才容許其他業務操作。
- **預期輸出**： 首次 savedGame 讀到 timeout、小華勝；小華獲勝且小明的在線時間仍為 t0。
- **必須不變**： 棋步恰好 [(1,1)]；獨立命令未續期的原席 lastSeenAt 維持指定值。
- **預期 Red**： 操作已回傳預期表面結果，但首次讀到 in_progress、錯誤勝方或不同終局。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### DB-13 雙席到期時原席同步

- **類型**： TDD Slice
- **介面／seam**： D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**： 防止由該操作負責的到期裁定漏存
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t+0，小華 t+0，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。
- **輸入**： 小明以同一房間及其原雜湊呼叫 sync，另帶入固定 t+30 秒的 Clock。
- **觀測通道**： 直接呼叫結束後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取，再以 members 查兩席資格與在線時間。首次讀完才容許其他業務操作。
- **預期輸出**： 首次 savedGame 讀到 void、無勝方；已到期小明的在線時間仍為 t0。
- **必須不變**： 棋步恰好 [(1,1)]；獨立命令未續期的原席 lastSeenAt 維持指定值。
- **預期 Red**： 操作已回傳預期表面結果，但首次讀到 in_progress、錯誤勝方或不同終局。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### DB-14 過期返回而對手仍可重連

- **類型**： TDD Slice
- **介面／seam**： D2、D3／`sync`、`savedGame`、`members`
- **意圖**： 防止過期回來重設期限或提前裁定
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t+0，小華 t+20，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。
- **輸入**： 小明以原憑證雜湊於 t+30 秒 sync。
- **觀測通道**： sync 回傳及第一個 savedGame、members 讀取。
- **預期輸出**： 房間仍暫停，result=in_progress、無勝方；小明 lastSeenAt=t0。
- **必須不變**： 棋步恰好 [(1,1)]，小華 lastSeenAt=t+20 秒。
- **預期 Red**： 返回被當作重新上線，或尚離線的小華被提前判勝。
- **需求依據**： FR-010、US2-4

#### DB-15 對手也到期由定時處理作廢

- **類型**： TDD Slice
- **介面／seam**： D2、D3／`assessRooms`、`savedGame`
- **意圖**： 防止定時處理漏存第二席到期的作廢
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t0，小華 t+20。在 t+30 只評估一次，首讀為 in_progress；不再同步，時間推進到 t+50 秒。
- **輸入**： 直接呼叫 assessRooms，Clock 固定在 t+50 秒。
- **觀測通道**： 呼叫完成立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取，members 讀在線時間。
- **預期輸出**： 保存結果 void 且無勝方。
- **必須不變**： 棋步恰好 [(1,1)]，兩席最後確認時間仍為 t0 與 t+20 秒。
- **預期 Red**： 評估完成首次讀仍為 in_progress。
- **需求依據**： FR-010、FR-015、US2-4

#### DB-16 五秒前合法落子不續期

- **類型**： TDD Slice
- **介面／seam**： D2、D3／`play`、`members`
- **意圖**： 防止合法落子被計作在線同步
- **前置條件**： Fixture「資料層首手已確認」；兩席仍為 t0，時間固定 t+4.999999 秒。
- **輸入**： 小華以原雜湊、原局、手 2、欄 2、新 OP、新摘要在指定時刻直接 play。
- **觀測通道**： 直接返回及 savedGame、members 首讀。
- **預期輸出**： 接受第二手，保存棋步為 [(1,1),(2,2)]。
- **必須不變**： 兩席最後在線都仍為 t0。
- **預期 Red**： 第二手成功但小華 lastSeenAt=t+4.999999 秒。
- **需求依據**： FR-005、FR-009、FR-010

#### DB-17 期限後而對手尚離線的落子

- **類型**： TDD Slice
- **介面／seam**： D2、D3／`play`、`members`、`savedGame`
- **意圖**： 防止已到期玩家落子時提前裁定
- **前置條件**： Fixture「資料層首手已確認」；小明最後確認 t+20，小華 t+0，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。
- **輸入**： 小華以原雜湊、原局、手 2、欄 2、新 OP、摘要於 t+30 直接 play。
- **觀測通道**： 直接返回及 savedGame、members 首讀；無後續同步。
- **預期輸出**： 因資格到期拒絕；保存結果仍 in_progress、無勝方。
- **必須不變**： 棋步恰好 [(1,1)]；兩席最後在線仍分別為 t+20 與 t0。
- **預期 Red**： 小華被拒但小明被提前判為勝方。
- **需求依據**： FR-010、FR-015、US2-4

#### BE-24 認輸及重送

- **類型**： TDD Slice
- **介面／seam**： B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**： 防止具資格的離開漏判認輸
- **前置條件**： Fixture「首手已確認」
- **輸入**： 小明於 t0 發離開 {"operationId":OP} 後以原身分與 OP 重送。
- **觀測通道**： 兩個回應及第一次回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取
- **預期輸出**： 兩個 200、收據相等、room=null；首讀 resignation、小華勝。
- **必須不變**： 棋步恰好 [(1,1)]，棋局識別保留。
- **預期 Red**： 第一個離開已回成功但首讀 result=in_progress。
- **需求依據**： FR-008、FR-015、FR-016、US2-1

#### BE-25 達五秒停盤拒絕落子

- **類型**： TDD Slice
- **介面／seam**： B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止暫離期間接受在線對手的落子
- **前置條件**： Fixture「首手已確認」；小華 t+4 同步，t+5 小明仍未再同步。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 2, "columnNumber": 2}。
- **觀測通道**： 落子拒絕、立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取，其後由小華同步觀察暫停。
- **預期輸出**： 409 GAME_PAUSED；其後同步看到 paused，查無第二手。
- **必須不變**： 原棋步、手數、結果及勝方逐欄相等。
- **預期 Red**： 收到 200 且盤面增加至 2 手。
- **需求依據**： FR-009、FR-005、US2-2

#### BE-26 原身分重啟後在期限內恢復

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止重啟丟失原席及已確認盤面
- **前置條件**： Fixture「首手已確認」；小華於 t+25 秒與 t+29.5 秒同步，再停止 HTTP，保留資料庫和時鐘。
- **輸入**： 重啟連同一資料庫，小明於 t+29.999999 秒以原 Bearer 同步。
- **觀測通道**： 首次同步回應及保存棋步讀取。
- **預期輸出**： 200、playing、canAct=true、youMemberId 為開房原席，moveCount=1、欄 1 底列小明棋，下一手 2 屬小華。
- **必須不變**： 棋局、兩席、已確認棋步和結果仍為原值。
- **預期 Red**： 回傳新棋局、已失效或空盤。
- **需求依據**： FR-010、FR-011、FR-015、US2-3

#### BE-27 房碼不能接管

- **類型**： TDD Slice
- **介面／seam**： B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止新憑證接管舊席
- **前置條件**： Fixture「首手已確認」；小華於 t+5 同步，小明未連線。
- **輸入**： 小美以自己的 Bearer 及新 OP，暱稱小美和既有房碼嘗試加入，再以自己的 Bearer 向既有房間同步。
- **觀測通道**： 兩個 HTTP 回應及 members 首讀。
- **預期輸出**： 加入得到 409，同步得到 403 ROOM_FORBIDDEN，兩個回應皆無棋盤或訊息。
- **必須不變**： 原席仍是小明、小華。
- **預期 Red**： 小美得到 room 或取代小明。
- **需求依據**： FR-011、FR-016、US2-3

#### BE-28 逾時當前席的合法落子

- **類型**： TDD Slice
- **介面／seam**： B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止跨越到期線的合法身分操作回傳與已保存結果不符
- **前置條件**： Fixture「首手已確認」；小明最後確認 t+29，小華 t+0，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；動作前記錄原保存棋步，瀏覽器保持停用。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 2, "columnNumber": 2}。
- **觀測通道**： HTTP 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；不以同步驗證落子或離開的副作用。
- **預期輸出**： 403 RECONNECT_EXPIRED；保存 timeout、小明勝。若回應帶 game，其終局與保存結果相等。
- **必須不變**： 棋步恰好 [(1,1)]，棋局識別保留。兩席身分保留。兩席仍存在時 lastSeenAt 維持指定時刻；合法離房仍保留對方的時間。
- **預期 Red**： 回應符合狀態預期，但保存結果仍是 in_progress（應維持等待的案例則提早出現 timeout），或錯誤寫入第二手／認輸結果。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### BE-29 在線當前席的合法落子

- **類型**： TDD Slice
- **介面／seam**： B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止跨越到期線的合法身分操作回傳與已保存結果不符
- **前置條件**： Fixture「首手已確認」；小明最後確認 t+0，小華 t+29，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；動作前記錄原保存棋步，瀏覽器保持停用。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 2, "columnNumber": 2}。
- **觀測通道**： HTTP 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；不以同步驗證落子或離開的副作用。
- **預期輸出**： 409 GAME_FINISHED；保存 timeout、小華勝。若回應帶 game，其終局與保存結果相等。
- **必須不變**： 棋步恰好 [(1,1)]，棋局識別保留。兩席身分保留。兩席仍存在時 lastSeenAt 維持指定時刻；合法離房仍保留對方的時間。
- **預期 Red**： 回應符合狀態預期，但保存結果仍是 in_progress（應維持等待的案例則提早出現 timeout），或錯誤寫入第二手／認輸結果。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### BE-30 兩席同時到期後落子

- **類型**： TDD Slice
- **介面／seam**： B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止跨越到期線的合法身分操作回傳與已保存結果不符
- **前置條件**： Fixture「首手已確認」；小明最後確認 t+0，小華 t+0，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；動作前記錄原保存棋步，瀏覽器保持停用。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/moves`，送出 {"operationId": OP, "gameId": 棋局識別, "turnNumber": 2, "columnNumber": 2}。
- **觀測通道**： HTTP 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；不以同步驗證落子或離開的副作用。
- **預期輸出**： 403 RECONNECT_EXPIRED；保存 void、無勝方。若回應帶 game，其終局與保存結果相等。
- **必須不變**： 棋步恰好 [(1,1)]，棋局識別保留。兩席身分保留。兩席仍存在時 lastSeenAt 維持指定時刻；合法離房仍保留對方的時間。
- **預期 Red**： 回應符合狀態預期，但保存結果仍是 in_progress（應維持等待的案例則提早出現 timeout），或錯誤寫入第二手／認輸結果。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### BE-31 逾時原席離開

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**： 防止跨越到期線的合法身分操作回傳與已保存結果不符
- **前置條件**： Fixture「首手已確認」；小明最後確認 t+0，小華 t+29，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；動作前記錄原保存棋步，瀏覽器保持停用。
- **輸入**： 小明呼叫 `POST /api/online/rooms/{roomId}/leave`，送出 {"operationId": OP}。
- **觀測通道**： HTTP 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；不以同步驗證落子或離開的副作用。
- **預期輸出**： 403 RECONNECT_EXPIRED；保存 timeout、小華勝。若回應帶 game，其終局與保存結果相等。
- **必須不變**： 棋步恰好 [(1,1)]，棋局識別保留。兩席身分保留。兩席仍存在時 lastSeenAt 維持指定時刻；合法離房仍保留對方的時間。
- **預期 Red**： 回應符合狀態預期，但保存結果仍是 in_progress（應維持等待的案例則提早出現 timeout），或錯誤寫入第二手／認輸結果。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### BE-32 在線席於對手到期時離開

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**： 防止跨越到期線的合法身分操作回傳與已保存結果不符
- **前置條件**： Fixture「首手已確認」；小明最後確認 t+0，小華 t+29，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；動作前記錄原保存棋步，瀏覽器保持停用。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/leave`，送出 {"operationId": OP}。
- **觀測通道**： HTTP 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；不以同步驗證落子或離開的副作用。
- **預期輸出**： 200，room=null；保存 timeout、小華勝。若回應帶 game，其終局與保存結果相等。
- **必須不變**： 棋步恰好 [(1,1)]，棋局識別保留。兩席仍存在時 lastSeenAt 維持指定時刻；合法離房仍保留對方的時間。
- **預期 Red**： 回應符合狀態預期，但保存結果仍是 in_progress（應維持等待的案例則提早出現 timeout），或錯誤寫入第二手／認輸結果。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### BE-33 兩席同時到期後離開

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**： 防止跨越到期線的合法身分操作回傳與已保存結果不符
- **前置條件**： Fixture「首手已確認」；小明最後確認 t+0，小華 t+0，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；動作前記錄原保存棋步，瀏覽器保持停用。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/leave`，送出 {"operationId": OP}。
- **觀測通道**： HTTP 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；不以同步驗證落子或離開的副作用。
- **預期輸出**： 403 RECONNECT_EXPIRED；保存 void、無勝方。若回應帶 game，其終局與保存結果相等。
- **必須不變**： 棋步恰好 [(1,1)]，棋局識別保留。兩席身分保留。兩席仍存在時 lastSeenAt 維持指定時刻；合法離房仍保留對方的時間。
- **預期 Red**： 回應符合狀態預期，但保存結果仍是 in_progress（應維持等待的案例則提早出現 timeout），或錯誤寫入第二手／認輸結果。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### BE-34 逾時原席同步讀裁定

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止跨越到期線的合法身分操作回傳與已保存結果不符
- **前置條件**： Fixture「首手已確認」；小明最後確認 t+0，小華 t+29，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；動作前記錄原保存棋步，瀏覽器保持停用。
- **輸入**： 小明持原 Bearer 在 t+30 秒呼叫 `POST /api/online/rooms/{roomId}/sync`，無 body。
- **觀測通道**： HTTP 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；不以同步驗證落子或離開的副作用。
- **預期輸出**： 200，canAct=false；保存 timeout、小華勝。若回應帶 game，其終局與保存結果相等。
- **必須不變**： 棋步恰好 [(1,1)]，棋局識別保留。兩席身分保留。兩席仍存在時 lastSeenAt 維持指定時刻；合法離房仍保留對方的時間。
- **預期 Red**： 回應符合狀態預期，但保存結果仍是 in_progress（應維持等待的案例則提早出現 timeout），或錯誤寫入第二手／認輸結果。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### BE-35 仍可續局的離線原席同步

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止跨越到期線的合法身分操作回傳與已保存結果不符
- **前置條件**： Fixture「首手已確認」；小明最後確認 t+0，小華 t+20，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；動作前記錄原保存棋步，瀏覽器保持停用。
- **輸入**： 小華持原 Bearer 在 t+30 秒呼叫 `POST /api/online/rooms/{roomId}/sync`，無 body。
- **觀測通道**： HTTP 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；不以同步驗證落子或離開的副作用。
- **預期輸出**： 200，status=finished；保存 timeout、小華勝。若回應帶 game，其終局與保存結果相等。
- **必須不變**： 棋步恰好 [(1,1)]，棋局識別保留。兩席身分保留。
- **預期 Red**： 回應符合狀態預期，但保存結果仍是 in_progress（應維持等待的案例則提早出現 timeout），或錯誤寫入第二手／認輸結果。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### BE-36 逾時席返回仍須等待

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止跨越到期線的合法身分操作回傳與已保存結果不符
- **前置條件**： Fixture「首手已確認」；小明最後確認 t+0，小華 t+20，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；動作前記錄原保存棋步，瀏覽器保持停用。
- **輸入**： 小明持原 Bearer 在 t+30 秒呼叫 `POST /api/online/rooms/{roomId}/sync`，無 body。
- **觀測通道**： HTTP 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；不以同步驗證落子或離開的副作用。
- **預期輸出**： 200，status=paused、canAct=false；保存 in_progress、無勝方。若回應帶 game，其終局與保存結果相等。
- **必須不變**： 棋步恰好 [(1,1)]，棋局識別保留。兩席身分保留。兩席仍存在時 lastSeenAt 維持指定時刻；合法離房仍保留對方的時間。
- **預期 Red**： 回應符合狀態預期，但保存結果仍是 in_progress（應維持等待的案例則提早出現 timeout），或錯誤寫入第二手／認輸結果。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### BE-37 兩席到期均不得恢復

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止跨越到期線的合法身分操作回傳與已保存結果不符
- **前置條件**： Fixture「首手已確認」；小明最後確認 t+0，小華 t+0，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；動作前記錄原保存棋步，瀏覽器保持停用。
- **輸入**： 小明持原 Bearer 在 t+30 秒呼叫 `POST /api/online/rooms/{roomId}/sync`，無 body。
- **觀測通道**： HTTP 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；不以同步驗證落子或離開的副作用。
- **預期輸出**： 200，canAct=false；保存 void、無勝方。若回應帶 game，其終局與保存結果相等。
- **必須不變**： 棋步恰好 [(1,1)]，棋局識別保留。兩席身分保留。兩席仍存在時 lastSeenAt 維持指定時刻；合法離房仍保留對方的時間。
- **預期 Red**： 回應符合狀態預期，但保存結果仍是 in_progress（應維持等待的案例則提早出現 timeout），或錯誤寫入第二手／認輸結果。
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### FE-05 斷線後續局及到期

- **類型**： Acceptance Journey
- **介面／seam**： F3、B2、B3／原分頁恢復
- **意圖**： 防止原分頁斷線後無法按期限處理棋局
- **前置條件**： Fixture「瀏覽器空盤」；每個分支使用新棋局，時間起點 t0。
- **輸入**：
  1. 小明走欄 1，確認後隔離小明分頁所有網路；小華保持在線。
  2. 時鐘到 t+5 秒，由小華的同步觀察狀態並試圖按欄 2。
  3. 期限內情境於 t+29.999999 秒放行小明原頁並重整；到期情境在獨立重建前兩步的棋局於 t+30 秒才放行原頁重整。
- **觀測通道**： 兩個瀏覽器的盤面、操作狀態、席位及結果。記錄放行後第一個原身分同步回應。
- **預期輸出**：
  1. 兩頁在隔離前均已顯示欄 1 底列小明棋，手數 1。
  2. 小華看到「等待重連」，棋盤保留且欄 2 停用。
  3. 期限內回到原席與原盤，輪到小華。到期情境兩頁顯示小華勝、盤鎖定，小明無法操作。
- **必須不變**： 欄 1 棋子與手數 1 保持。
- **預期 Red**： 重整使已到期的小明重新取得行棋資格。
- **需求依據**： FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-06 離開顯示認輸

- **類型**： TDD Slice
- **介面／seam**： F3／原分頁離開
- **意圖**： 防止對手看不到認輸的勝負
- **前置條件**： Fixture「瀏覽器空盤」
- **輸入**： 小明按「離開房間」並確認「離開將判為認輸」。
- **觀測通道**： 小華頁面的結果區、棋盤和欄按鈕。
- **預期輸出**： 顯示「小華獲勝。小明已認輸」，欄按鈕全部停用。
- **必須不變**： 小華所見於開局後已確認的空盤保持。
- **預期 Red**： 小華仍看到對局中可落子的棋盤。
- **需求依據**： FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-38 以原文字追加且不動回合

- **類型**： TDD Slice
- **介面／seam**： B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**： 防止聊天寫入改變棋局
- **前置條件**： Fixture「首手已確認」
- **輸入**： 小明呼叫 `POST /api/online/rooms/{roomId}/messages`，送出 {"operationId": OP, "messageText": "<b>將軍</b>"}。
- **觀測通道**： 回應及 `GET /api/online/rooms/{roomId}/messages` 首讀、`savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間
- **預期輸出**： 200，GET 讀到恰好一筆，sequenceNumber=1、暱稱小明、messageText="<b>將軍</b>"。
- **必須不變**： 原棋步、手數、結果及勝方逐欄相等。兩席最後在線時間仍為 t0。
- **預期 Red**： 訊息追加成功但已確認盤面、下一手或最後在線被改變。
- **需求依據**： FR-012、FR-014、FR-015、FR-010、US3-1

#### BE-39 聊天重送只保留一個序號

- **類型**： TDD Slice
- **介面／seam**： B4、D1、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**： 防止重送新增第二筆訊息
- **前置條件**： Fixture「首手已確認」
- **輸入**： 小華以相同 Bearer、OP、房間、messageText="好棋" 同時發送兩次。
- **觀測通道**： 兩次回應、`GET /api/online/rooms/{roomId}/messages` 首讀
- **預期輸出**： 均 200、原收據相同；清單恰好一筆，sequenceNumber=1，senderMemberId 為小華。
- **必須不變**： 無，輸入前訊息清單空。
- **預期 Red**： 同一文字有兩個序號。
- **需求依據**： FR-016、FR-012

#### BE-40 房外讀取

- **類型**： TDD Slice
- **介面／seam**： B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止房外讀取的判定出錯
- **前置條件**： Fixture「已有房內訊息」
- **輸入**： 小美用自己的 Bearer 呼叫 `GET /api/online/rooms/{roomId}/messages`，無 body。
- **觀測通道**： 回應及 `GET /api/online/rooms/{roomId}/messages` 首讀（由有權小明執行首讀）
- **預期輸出**： 403 ROOM_FORBIDDEN；拒絕回應不含任何訊息或房間內容。
- **必須不變**： 原訊息的序號、暱稱、文字保留，總筆數仍為 1。
- **預期 Red**： 不符身分或長度限制的結果得到相反的准入判定。
- **需求依據**： FR-013、US3-2

#### BE-41 房外發送

- **類型**： TDD Slice
- **介面／seam**： B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**： 防止房外發送的判定出錯
- **前置條件**： Fixture「已有房內訊息」
- **輸入**： 小美用自己的 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，新 OP、messageText 為 '闖入'。
- **觀測通道**： 回應及 `GET /api/online/rooms/{roomId}/messages` 首讀（由有權小明執行首讀）
- **預期輸出**： 403 ROOM_FORBIDDEN；拒絕回應不含任何訊息或房間內容。
- **必須不變**： 原訊息的序號、暱稱、文字保留，總筆數仍為 1。
- **預期 Red**： 不符身分或長度限制的結果得到相反的准入判定。
- **需求依據**： FR-013、US3-2

#### BE-42 拒絕純空白

- **類型**： TDD Slice
- **介面／seam**： B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**： 防止拒絕純空白的判定出錯
- **前置條件**： Fixture「已有房內訊息」
- **輸入**： 小華用自己的 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，新 OP、messageText 為 '  '。
- **觀測通道**： 回應及 `GET /api/online/rooms/{roomId}/messages` 首讀（由有權小明執行首讀）
- **預期輸出**： 400 MESSAGE_BLANK；拒絕回應不含任何訊息或房間內容。
- **必須不變**： 原訊息的序號、暱稱、文字保留，總筆數仍為 1。
- **預期 Red**： 不符身分或長度限制的結果得到相反的准入判定。
- **需求依據**： FR-013、US3-2

#### BE-43 拒絕 101 碼位

- **類型**： TDD Slice
- **介面／seam**： B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**： 防止拒絕 101 碼位的判定出錯
- **前置條件**： Fixture「已有房內訊息」
- **輸入**： 小華用自己的 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，新 OP、messageText 為 '101 個「好」'。
- **觀測通道**： 回應及 `GET /api/online/rooms/{roomId}/messages` 首讀（由有權小明執行首讀）
- **預期輸出**： 400 MESSAGE_TOO_LONG；拒絕回應不含任何訊息或房間內容。
- **必須不變**： 原訊息的序號、暱稱、文字保留，總筆數仍為 1。
- **預期 Red**： 不符身分或長度限制的結果得到相反的准入判定。
- **需求依據**： FR-013、US3-2

#### BE-44 接受恰好 100 碼位

- **類型**： TDD Slice
- **介面／seam**： B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**： 防止接受恰好 100 碼位的判定出錯
- **前置條件**： Fixture「已有房內訊息」
- **輸入**： 小華用自己的 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，新 OP、messageText 為 '100 個「🙂」'。
- **觀測通道**： 回應及 `GET /api/online/rooms/{roomId}/messages` 首讀（由有權小明執行首讀）
- **預期輸出**： 200；新增序號 2，內容恰好 100 個 🙂。
- **必須不變**： 原訊息的序號、暱稱、文字保留。
- **預期 Red**： 不符身分或長度限制的結果得到相反的准入判定。
- **需求依據**： FR-013、US3-2

#### BE-45 逾時席送訊息觸發逾時勝負

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**： 防止發訊息使到期規則延後或因發言改變玩家在線資格
- **前置條件**： Fixture「已有房內訊息」；小明最後確認 t+0，小華 t+29，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；保留發送前原訊息與遊戲值。
- **輸入**： 小明呼叫 `POST /api/online/rooms/{roomId}/messages`，送出 {"operationId": OP, "messageText": "下一手"}。
- **觀測通道**： 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；有權席位可用 `GET /api/online/rooms/{roomId}/messages` 查訊息。等待狀態以回應中的 room（可用時）觀察。全員過期時用拒絕回應與公開讀取可見範圍，若沒有合法讀者就不以房外拒絕推論訊息未保存。
- **預期輸出**： 403 RECONNECT_EXPIRED；首讀保存 timeout、小華勝。拒絕且無新訊息收據，有權讀取時清單恰好原訊息。
- **必須不變**： 棋步恰好 [(1,1)]；兩席最後確認時間仍為指定時間，原訊息在有權觀測時保留。
- **預期 Red**： 回應可以正確，但保存結果遺失、已確認的 lastSeenAt 被改到 t+30，或在可讀清單中多出遭拒的訊息。
- **需求依據**： FR-010、FR-012、FR-015、FR-016

#### BE-46 在線席送訊息觸發逾時勝負

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**： 防止發訊息使到期規則延後或因發言改變玩家在線資格
- **前置條件**： Fixture「已有房內訊息」；小明最後確認 t+0，小華 t+29，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；保留發送前原訊息與遊戲值。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/messages`，送出 {"operationId": OP, "messageText": "下一手"}。
- **觀測通道**： 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；有權席位可用 `GET /api/online/rooms/{roomId}/messages` 查訊息。等待狀態以回應中的 room（可用時）觀察。全員過期時用拒絕回應與公開讀取可見範圍，若沒有合法讀者就不以房外拒絕推論訊息未保存。
- **預期輸出**： 200；首讀保存 timeout、小華勝。序號 2、暱稱小華、原文「下一手」。
- **必須不變**： 棋步恰好 [(1,1)]；兩席最後確認時間仍為指定時間，原訊息在有權觀測時保留。
- **預期 Red**： 回應可以正確，但保存結果遺失、已確認的 lastSeenAt 被改到 t+30，或在可讀清單中多出遭拒的訊息。
- **需求依據**： FR-010、FR-012、FR-015、FR-016

#### BE-47 兩席同時到期時送訊息

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**： 防止發訊息使到期規則延後或因發言改變玩家在線資格
- **前置條件**： Fixture「已有房內訊息」；小明最後確認 t+0，小華 t+0，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；保留發送前原訊息與遊戲值。
- **輸入**： 小明呼叫 `POST /api/online/rooms/{roomId}/messages`，送出 {"operationId": OP, "messageText": "下一手"}。
- **觀測通道**： 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；有權席位可用 `GET /api/online/rooms/{roomId}/messages` 查訊息。等待狀態以回應中的 room（可用時）觀察。全員過期時用拒絕回應與公開讀取可見範圍，若沒有合法讀者就不以房外拒絕推論訊息未保存。
- **預期輸出**： 403 RECONNECT_EXPIRED；首讀保存 void、無勝方。拒絕且無新訊息收據，有權讀取時清單恰好原訊息。
- **必須不變**： 棋步恰好 [(1,1)]；兩席最後確認時間仍為指定時間，原訊息在有權觀測時保留。
- **預期 Red**： 回應可以正確，但保存結果遺失、已確認的 lastSeenAt 被改到 t+30，或在可讀清單中多出遭拒的訊息。
- **需求依據**： FR-010、FR-012、FR-015、FR-016

#### BE-48 逾時席送訊息不使離線對手提早勝出

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**： 防止發訊息使到期規則延後或因發言改變玩家在線資格
- **前置條件**： Fixture「已有房內訊息」；小明最後確認 t+0，小華 t+20，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；保留發送前原訊息與遊戲值。
- **輸入**： 小明呼叫 `POST /api/online/rooms/{roomId}/messages`，送出 {"operationId": OP, "messageText": "下一手"}。
- **觀測通道**： 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；有權席位可用 `GET /api/online/rooms/{roomId}/messages` 查訊息。等待狀態以回應中的 room（可用時）觀察。全員過期時用拒絕回應與公開讀取可見範圍，若沒有合法讀者就不以房外拒絕推論訊息未保存。
- **預期輸出**： 403 RECONNECT_EXPIRED；首讀保存 in_progress、無勝方。拒絕且無新訊息收據，有權讀取時清單恰好原訊息。
- **必須不變**： 棋步恰好 [(1,1)]；兩席最後確認時間仍為指定時間，原訊息在有權觀測時保留。
- **預期 Red**： 回應可以正確，但保存結果遺失、已確認的 lastSeenAt 被改到 t+30，或在可讀清單中多出遭拒的訊息。
- **需求依據**： FR-010、FR-012、FR-015、FR-016

#### BE-49 未到期但離線的席位發言不構成返回

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**： 防止發訊息使到期規則延後或因發言改變玩家在線資格
- **前置條件**： Fixture「已有房內訊息」；小明最後確認 t+0，小華 t+20，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。；保留發送前原訊息與遊戲值。
- **輸入**： 小華呼叫 `POST /api/online/rooms/{roomId}/messages`，送出 {"operationId": OP, "messageText": "下一手"}。
- **觀測通道**： 回應後立即 `savedGame(roomId)` 與 `moves(gameId)` 的第一筆提交後讀取、`members(roomId)` 比對兩席的身分、準備與最後在線時間；有權席位可用 `GET /api/online/rooms/{roomId}/messages` 查訊息。等待狀態以回應中的 room（可用時）觀察。全員過期時用拒絕回應與公開讀取可見範圍，若沒有合法讀者就不以房外拒絕推論訊息未保存。
- **預期輸出**： 200；首讀保存 in_progress、無勝方。序號 2、暱稱小華、原文「下一手」。
- **必須不變**： 棋步恰好 [(1,1)]；兩席最後確認時間仍為指定時間，原訊息在有權觀測時保留。
- **預期 Red**： 回應可以正確，但保存結果遺失、已確認的 lastSeenAt 被改到 t+30，或在可讀清單中多出遭拒的訊息。
- **需求依據**： FR-010、FR-012、FR-015、FR-016

#### BE-50 到期時聊天讀取沒有刷新在線

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3／`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止唯讀聊天本身裁定或續期
- **前置條件**： Fixture「已有房內訊息」；小明最後確認 t+0，小華 t+29，事件及首次觀測固定 t+30 秒。除這些同步外不送任何其他操作。
- **輸入**： 小華以原 Bearer 讀該房訊息，無 body。
- **觀測通道**： GET 回應及其後第一個 savedGame 與 members 讀取。此案須隔離定時評估以識別讀取的副作用。
- **預期輸出**： 200，只返回原訊息；若已循證排除其他寫入者，保存棋局仍為 in_progress。
- **必須不變**： 小明及小華 lastSeenAt 仍分別為 t0、t+29 秒。
- **預期 Red**： GET 回傳同一清單卻把小華續期到 t+30，或替代尚未觸發的逾時裁定。
- **需求依據**： FR-010、FR-012

#### FE-07 兩頁交換訊息並重整

- **類型**： Acceptance Journey
- **介面／seam**： F4、B4、B3／原分頁聊天
- **意圖**： 防止已確認訊息重整後遺失或外洩
- **前置條件**： Fixture「瀏覽器空盤」；小明已落欄 1；開第三個獨立頁面小美。
- **輸入**：
  1. 小明送出「你好」。
  2. 小華送出「<b>將軍</b>」。
  3. 小華在期限內重整原頁。
  4. 小美只有房碼，以自己身分開啟房內訊息讀取及發送入口（文字「闖入」）。
- **觀測通道**： 雙方訊息列表、DOM 文字、棋盤與回合；小美頁面及對應 HTTP 回應。
- **預期輸出**：
  1. 兩頁都出現小明的第 1 則「你好」。
  2. 列表順序恰好小明「你好」、小華「<b>將軍</b>」，第二項文字包含尖括號且無以該訊息產生的 b 元素。
  3. 小華仍是原席，原房、欄 1 底列小明棋、手數 1、輪到小華及兩則順序都恢復。
  4. 拒絕房外讀寫，小美看到 0 則該房訊息。兩個原席仍見原兩則。
- **必須不變**： 輸入前的首手位置、手數及行棋者保留。
- **預期 Red**： 房內第二筆重整後消失，或房外讀到任一筆。
- **需求依據**： FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-08 聊天長度與空白提示

- **類型**： TDD Slice
- **介面／seam**： F4／聊天輸入欄
- **意圖**： 防止不合規聊天缺少錯誤提示
- **前置條件**： Fixture「瀏覽器空盤」；小明先送「你好」。
- **輸入**： 小華分別輸入兩個空格、101 個「好」，各按「傳送」。
- **觀測通道**： 提示、草稿及訊息清單。
- **預期輸出**： 分別顯示「請輸入訊息」、「訊息最多 100 字」。
- **必須不變**： 原訊息與順序保留；各次草稿仍為送出前內容。
- **預期 Red**： 清單新增不合法訊息，或沒有對應提示。
- **需求依據**： FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 確認落子後本機對手 2 秒內顯示 | Acceptance Journey | FE-01 | 單次明確門檻，旅程七手各自斷言；無規定統計比例 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-03、BE-04、BE-21 |
| FR-003 | US1 | DB-02、BE-05、BE-06、BE-23、FE-01 |
| FR-004 | US1 | BE-07、BE-22、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-02、BE-07、BE-09、BE-10、BE-11、BE-12、BE-13、DB-16、BE-25 |
| FR-006 | US1 | BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、FE-01 |
| FR-007 | US1 | BE-20、BE-21 |
| FR-008 | US2 | BE-24、FE-06 |
| FR-009 | US2 | DB-04、DB-16、BE-25、FE-05 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-26、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、FE-05、BE-38、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50 |
| FR-011 | US2 | DB-03、BE-26、BE-27、FE-05 |
| FR-012 | US3 | BE-38、BE-39、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50、FE-07 |
| FR-013 | US3 | BE-40、BE-41、BE-42、BE-43、BE-44、FE-07、FE-08 |
| FR-014 | US3 | BE-38、FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-07、BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、BE-22、DB-03、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-15、DB-17、BE-24、BE-26、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、FE-05、BE-38、BE-45、BE-46、BE-47、BE-48、BE-49、FE-07 |
| FR-016 | US1、US2、US3 | BE-03、BE-06、BE-08、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、BE-24、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-39、BE-45、BE-46、BE-47、BE-48、BE-49 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-08 |
| SC-004 | US3 | FE-07 |
| SC-005 | US3 | FE-07 |

NFR-001、SC-001、SC-002、SC-004、SC-005、FR-017、FR-018 需雙頁或可見畫面，已確認狀態與傳輸由後端分層案例支援。FR-002、FR-007、FR-016 的分支和競態在後端驗證；畫面旅程不以操作重現服務級競爭。

## 風險與未涵蓋

- **HTTP 到期裁定歸因**：研究只證實 online 設定下的排程宣告與時鐘入口。HTTP 條件下，若步進時鐘後排程先評估，落子、離開、同步、發訊息可回應正確且首讀亦可正確，仍無法證明該命令在回應前完成裁定。須有已驗證排程隔離或可獨立取證的執行順序與寫入者才可作此主張。DB-05～DB-17 透過隔離 Store 識別落子、離開、同步及定時入口；保留原 HTTP 測 Bearer、拒絕及可見結果。B4 尚無等價獨立提交入口，保留可斷言的訊息結果、保存值與在線時間。定時器在真實 HTTP 接線上的執行先後未證明。
- **到期仍等待的公開保存值**：`savedGame` 可確認尚無終局，`members` 能確認未續期，兩者皆無持久房態欄位。若拒絕回應亦不帶房態，只能從合約允許的後續同步看到暫停。該同步可能補寫暫停，因此無法證明拒絕操作本身已提交暫停房態。雙方到期後若無有權訊息讀者，拒絕回應不證明未追加訊息。需公開、非改寫的取證能力或獨立因果證據。
- **重疊與回滾**：同 OP 重送與最後席位搶占可從公開回應及保存結果抓到重複副作用。實際資料庫中斷點、資料層 D4 宣告、HTTP 調用所採時鐘和更細的競爭時序尚待實作提供證據。聊天 GET 到期案例的裁定副作用亦須排除定時評估後才可歸因。
- **前端**：原有電腦策略細節缺可執行依據；驗證模式可進入、合法走棋及操作鎖，策略品質不在本功能驗收。第三人可能沒有房內操作 UI，第三方讀寫的授權保留在 HTTP 驗證。

