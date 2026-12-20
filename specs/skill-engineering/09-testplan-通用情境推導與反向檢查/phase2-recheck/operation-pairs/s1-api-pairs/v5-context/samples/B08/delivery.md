# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：同功能資料夾的 spec.md、plan.md、research.md、techstack.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md，以及 research.md §3–4 指向的專案參考。通知由房內同步呈現。
- **不納入**：
  - 規格 Out of Scope 的對戰技能、公開配對、會員與排行、線上再戰、單方重開、跨裝置接管及歷史對局清單。首版沒有這些操作。
  - 人機策略完整等價性。只有需求與參考依賴宣告，缺少可執行的原有策略基準。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立同房、開局、落子、存取與雙頁入口。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已確認一手的棋局與同房兩席；先固定非同步命令與期限互動。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 以已入房棋局驗聊天，並沿用重整與續局。 |

- US2 中先在期限案例建立 B4 的最小發訊與讀取邊界，US3 再驗證完整聊天體驗。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1、O5、§4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3.3 O2、§4、§5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4、§5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、info.description；data/data-model.dbml D3 | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US2、US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4，公開 Store 和 HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 雙頁及狀態呈現 | `npm --prefix connect-four/frontend run test:e2e` |

測試工具與命令用 research.md §4。HTTP 斷言取自合約。前端選擇從 Chrome 的房間畫面觀測，同組即可覆蓋版本亂序。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、準備、授權和重送；BE-01 起 | SQL 交易故障位置及畫面 |
| `POST /api/online/rooms/{roomId}/moves`；OnlineRoomStore.play、moves、savedGame | B2、D2 | 棋盤更新、非法寫入及裁定；DB-02、BE-10 起，DB-03 開始期限寫入 | HTTP 外的直接 Store 案不驗路由或 Bearer 解析 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave`；OnlineRoomStore.members、leave、sync、assessRooms | B3、D1、D3 | 座位、續期及獨立評估；DB-01 開始讀席，離線獨立能力從 DB-04 起 | 公開 HTTP 中排程先後與寫入歸因 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 跨會籍、序號、原字串與同房持久化；US2 到期發訊起 | 獨立聊天 Store 及出錯交易提交順序 |
| 模式、建房、準備、盤面、原頁重整及聊天 | F1、F2、F3、F4 | 雙頁同狀態、操作提示及渲染；各 US Journey 起 | 資料列及寫入者 |

候選的公開入口、角色與效果見 `candidates.md`。引用的 Store、環境與排程證據見 research.md §3–4。

## 測試資料與環境

### 環境

- **資料庫**：隔離 MySQL 8.4 `connect_four_test`。每案及每組變體從空資料庫執行遷移。重啟案例只重啟 HTTP 服務，保留該案資料庫。依 research.md §3–4 的容器與 JDBC 入口，直接 Store 案先完成獨立遷移，保持 online HTTP context 未啟動。
- **時間**：T0 = 2026-12-13 00:00:00 UTC。除標明時間進展，業務時鐘固定於 T0。分別單調推進至案例指定瞬間，每個變體重建。前景雙頁時序量測使用同一真實單調鐘；網路零額外延遲。期限案例的未隔離頁以同步維持在線；目標 HTTP 呼叫後先唯讀觀測。
- **先手**：固定小明，準備變體再固定小華。從開局確認回應辨認先手與後手。
- **識別**：O1–O99 代表合法且彼此不同的 UUID，以該十進位數字左補零至 12 碼，放入 `00000000-0000-4000-8000-` 後。Store 用 R、G、A、B 分別取 O96、O97、O98、O99。H(A) 和 H(B) 是各自原測試憑證雜湊，請求摘要以同一輸入產生。HTTP 請求各用該角色的合法獨立 Bearer；房間、席位及棋局 ID、房碼從該案成功回應取得。A 指小明，B 指小華。
- **畫面**：兩位玩家與房外訪客用獨立 Chromium context，各從首頁出發；測試埠 8194、5194。重整仍使用同一分頁的原身分。地端真實量測與可控時間案例使用獨立執行。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席房 | R／CF0001、小明 A | 以 createRoom(R,CF0001,A,小明,H(A),T0) 建立。 | US1 DB-01 之後 |
| HTTP 單席房 | 小明有房碼及房間 ID | 小明 呼叫 `POST /api/online/rooms`，body 為 `{"operationId":"O1","nickname":"小明"}`。 | US1 BE-01 之後 |
| HTTP 雙席房 | 小明、小華尚未準備 | HTTP 單席房；小華 呼叫 `POST /api/online/rooms/join`，body 為 `{"operationId":"O2","code":"房碼","nickname":"小華"}`。 | US1 BE-02 之後 |
| HTTP 空盤 | 雙席已準備，小明先手 | HTTP 雙席房；小明 O4、小華 O5 各呼叫 POST /api/online/rooms/{roomId}/ready。 | US1 BE-07 之後 |
| HTTP 一手 | 先手第 1 欄底列，手數 1 | HTTP 空盤；小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O8","gameId":"棋局 ID","turnNumber":1,"columnNumber":1}`。 | US1 BE-10 之後 |
| HTTP 滿欄 | 第 3 欄有六顆 | HTTP 空盤；雙方按回合及手數 1 至 6 交替呼叫 POST /api/online/rooms/{roomId}/moves，全部第 3 欄。 | US1 BE-10 之後 |
| HTTP 直勝 | 先手第七手獲勝 | HTTP 空盤；依下方「直線」欄序落完。 | US1 BE-16 之後 |
| 雙頁開局 | 小明、小華各自頁面，共用空棋局 | 環境段「畫面」；小明選「線上雙人」填小明並建房，小華填小華與房碼加入，雙方按「準備」。 | US1 FE-01 之後 |
| Store 一手 | R／G、A 小明、B 小華，A 先手，首手第 1 欄 | Store 單席房；以 addMember 將 B 小華、黃席、H(B)、T0 加入 R；createGame(R,G,A,T0)，addMove(G,1,1)。 | US1 DB-02 之後 |
| HTTP 有訊息 | 依序為小明「你好」、小華「換你」 | HTTP 一手；小明 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O11","messageText":"你好"}`；小華 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O12","messageText":"換你"}`。 | US3 BE-49 之後 |

**驗算**：每列從空盤開始，雙方自第 1 手交替，每次以對應棋局 ID、手數、欄及新操作鍵向 `POST /api/online/rooms/{roomId}/moves` 提交。各列最後一手前均無終局；第 42 手案例填滿 42 格，只有「滿盤連四」同時出現連四。

- 直線：1, 2, 1, 2, 1, 2, 1。
- 橫線：4, 7, 2, 4, 3, 3, 1。
- 右上斜線：7, 6, 4, 5, 2, 6, 6, 7, 5, 7, 7。
- 左上斜線：3, 3, 5, 2, 6, 4, 5, 3, 3, 4, 4。
- 滿盤和局：1, 6, 4, 3, 6, 6, 1, 1, 2, 3, 1, 5, 3, 5, 6, 5, 4, 1, 7, 4, 3, 7, 5, 4, 6, 3, 2, 6, 7, 3, 7, 4, 4, 2, 1, 5, 5, 2, 2, 7, 2, 7。
- 滿盤連四：5, 7, 2, 2, 3, 4, 3, 3, 3, 5, 1, 7, 7, 3, 5, 6, 6, 1, 2, 5, 5, 7, 5, 2, 3, 1, 1, 4, 6, 2, 6, 7, 1, 4, 1, 2, 4, 4, 7, 6, 6, 4。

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

- 狀態碼及代碼逐值比對 `code`，快照與保存值按欄位比對；只檢查列出的欄位。房間、成員、棋局及收據識別以成功來源相等判定。座位、暱稱、棋步序列與訊息清單比對實際值；「恰有」比對集合或數量，「依序」比對完整順序。
- 棋盤依合約頂列到最底列，落點列從底部起算。手數是已確認數量；回合是下一手的席。文字按可見字面值；保留消息或棋步時比較完整有序值。首讀是目標操作完成後第一個不改寫業務狀態的讀取。有序棋步等於輸入前的手數和欄序，即由固定先手與重力重建相同的完整棋盤。
- 2 秒內含等於 2 秒，計時起點為落子操作成功確認時，終點為對手畫面同時顯示該手及新回合。

### US1 與朋友從建房玩到終局（開發順序 1）

#### DB-01 建房後保存原席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止建房遺失房主席位
- **前置條件**：環境段「資料庫」、「時間」、「識別」
- **輸入**：以房間 R、房碼 CF0001、席位 A、小明、H(A)、T0 呼叫 createRoom。
- **觀測通道**：OnlineRoomStore.members(roomId)
- **預期輸出**：恰有 A，暱稱小明，ready 為 false，lastSeenAt 為 T0。
- **必須不變**：無，案例中才建立受測狀態。
- **預期 Red**：名單為空。
- **需求依據**：FR-015

#### DB-02 讀回首手棋步

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、addMove、moves、savedGame
- **意圖**：防止成功保存的棋步讀不回
- **前置條件**：Fixture「Store 單席房」；以 addMember(R,B,小華,黃席,H(B),T0) 補位。
- **輸入**：呼叫 createGame(R,G,A,T0)，再以 addMove(G,1,1) 保存首手。
- **觀測通道**：OnlineRoomStore.moves(gameId) 與 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：棋局為 G，先手 A，連續棋步只有第 1 手第 1 欄。
- **必須不變**：原席 A 仍為先手。
- **預期 Red**：首讀棋步為空。
- **需求依據**：FR-015

#### BE-01 訪客建立等候房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建房漏發邀請房碼
- **前置條件**：環境段「資料庫」、「時間」、「識別」
- **輸入**：小明 呼叫 `POST /api/online/rooms`，body 為 `{"operationId":"O1","nickname":"小明"}`
- **觀測通道**：目標 HTTP 回應
- **預期輸出**：201，room.code 非空，room.status 為 waiting；members 恰有小明一席，youMemberId 為該席。
- **必須不變**：無，案例中才建立受測狀態。
- **預期 Red**：回應沒有可分享的房碼。
- **需求依據**：FR-001、US1-1

#### BE-02 受邀者取得空席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止以房碼入房時分到不同房間
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小華 呼叫 `POST /api/online/rooms/join`，body 為 `{"operationId":"O2","code":"房碼","nickname":"小華"}`
- **觀測通道**：目標 HTTP 回應及小明同步回應
- **預期輸出**：201，雙方 room 或同步快照同房，members 恰有兩暱稱且 assignedSeat 互異，兩人 youMemberId 各指自己。
- **必須不變**：小明席位識別與房碼維持原值。
- **預期 Red**：小華取得不同房間 ID。
- **需求依據**：FR-001、US1-1

#### BE-03 最後一席只分配一次

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join、OnlineRoomStore.members(roomId)
- **意圖**：防止兩位訪客並行占用最後一席
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小華 呼叫 `POST /api/online/rooms/join`，body 為 `{"operationId":"O2","code":"房碼","nickname":"小華"}`與小美 呼叫 `POST /api/online/rooms/join`，body 為 `{"operationId":"O3","code":"房碼","nickname":"小美"}`並行。
- **觀測通道**：目標 HTTP 回應與 OnlineRoomStore.members(roomId)
- **預期輸出**：恰一個 201、另一個 409 ROOM_FULL。首讀有且僅有房主與成功者。
- **必須不變**：房主席位保持原值。
- **預期 Red**：兩份入房回應均為 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 房碼不存在

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止不存在的房碼被接受
- **前置條件**：環境段「資料庫」、「時間」、「識別」
- **輸入**：小美 呼叫 `POST /api/online/rooms/join`，body 為 `{"operationId":"O3","code":"ZZZZZZ","nickname":"小美"}`
- **觀測通道**：目標 HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND。
- **必須不變**：無，案例中才建立受測狀態。
- **預期 Red**：201。
- **需求依據**：FR-002、US1-2

#### BE-05 首次建房重送回原收據

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms
- **意圖**：防止同鍵重送另建房間
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小明 呼叫 `POST /api/online/rooms`，body 為 `{"operationId":"O1","nickname":"小明"}`
- **觀測通道**：目標 HTTP 回應
- **預期輸出**：201，收據等於首次收據；room.id 和 code 均等於首次。
- **必須不變**：小明席位相同。
- **預期 Red**：回傳另一個房間 ID。
- **需求依據**：FR-016

#### BE-06 同鍵不同輸入發生衝突

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止請求鍵換內容後被當成原加入
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小華 呼叫 `POST /api/online/rooms/join`，body 為 `{"operationId":"O2","code":"房碼","nickname":"小花"}`
- **觀測通道**：目標 HTTP 回應與 OnlineRoomStore.members(roomId)
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：首讀席位及暱稱維持原樣。
- **預期 Red**：201 或小華暱稱被改。
- **需求依據**：FR-016

#### BE-07 雙方準備才開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止開局次數與已準備的人數不符
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/ready`，body 為 `{"operationId":"O4"}`，再並行送兩份完全相同的小華 呼叫 `POST /api/online/rooms/{roomId}/ready`，body 為 `{"operationId":"O5"}`。
- **觀測通道**：三份回應及第一次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：第一份保留 waiting、只小明 ready，game 為 null。小華兩份回應為 200，原收據及棋局 ID 相同。棋盤全空，手數 0，共用先手為配置的先手。以兩種先手配置獨立重跑。
- **必須不變**：房間及原兩席識別不變。
- **預期 Red**：第一份已有棋局，或後兩份回傳不同棋局。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-08 等候離開釋位及清準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.members(roomId)
- **意圖**：防止離開等候房後殘留準備
- **前置條件**：Fixture「HTTP 雙席房」，小明先準備。
- **輸入**：小華 呼叫 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"O7"}`；完成首讀後小美以 O3 補位。
- **觀測通道**：離開回應及加入前 OnlineRoomStore.members(roomId)；補位回應。
- **預期輸出**：首讀只有小明，ready 為 false；小美加入 201，同房且取得空出的席。
- **必須不變**：小明保留原席和房碼。
- **預期 Red**：留下小明 ready 仍為 true。
- **需求依據**：FR-007、US1-7

#### BE-09 空房使原房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止最後一席離開後舊邀請仍有效
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"O7"}`；小美 呼叫 `POST /api/online/rooms/join`，body 為 `{"operationId":"O3","code":"房碼","nickname":"小美"}`。
- **觀測通道**：兩個回應。
- **預期輸出**：離開 200；原房碼加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，案例中才建立受測狀態。
- **預期 Red**：小美用舊碼加入 201。
- **需求依據**：FR-007、FR-002、US1-7、US1-2

#### BE-10 落子確認重力與下一回合

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.moves(gameId)
- **意圖**：防止合法棋步落到錯誤的列
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：先手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O8","gameId":"棋局 ID","turnNumber":1,"columnNumber":1}`；後手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O9","gameId":"棋局 ID","turnNumber":2,"columnNumber":1}`。
- **觀測通道**：兩次回應及首次 OnlineRoomStore.moves(gameId)
- **預期輸出**：200；兩次落點依次是第 1 欄第 1、2 列。確認手數依次為 1、2，currentMemberId 依次為後手、先手；保存欄序為 1、1。
- **必須不變**：先手識別不變。
- **預期 Red**：後手棋子落在第 1 列。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-11 拒絕非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止不合法棋步被接受
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：後手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O10","gameId":"棋局 ID","turnNumber":1,"columnNumber":1}`
- **觀測通道**：目標 HTTP 回應後首次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 result 維持 in_progress。
- **預期 Red**：拒絕回應正確但首讀多一手。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕舊手數

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止不合法棋步被接受
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：後手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O10","gameId":"棋局 ID","turnNumber":1,"columnNumber":2}`
- **觀測通道**：目標 HTTP 回應後首次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：409 STALE_TURN。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 result 維持 in_progress。
- **預期 Red**：拒絕回應正確但首讀多一手。
- **需求依據**：FR-005、US1-5

#### BE-13 拒絕越界欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止不合法棋步被接受
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：先手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O10","gameId":"棋局 ID","turnNumber":1,"columnNumber":8}`。另在同前提的獨立房以相同欄位測第 0 欄。
- **觀測通道**：目標 HTTP 回應後首次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 result 維持 in_progress。
- **預期 Red**：拒絕回應正確但首讀多一手。
- **需求依據**：FR-005、US1-5

#### BE-14 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止不合法棋步被接受
- **前置條件**：Fixture「HTTP 滿欄」
- **輸入**：先手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O10","gameId":"棋局 ID","turnNumber":7,"columnNumber":3}`
- **觀測通道**：目標 HTTP 回應後首次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 result 維持 in_progress。
- **預期 Red**：拒絕回應正確但首讀多一手。
- **需求依據**：FR-005、US1-5

#### BE-15 同一手並行重送只增加一顆棋

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.moves(gameId)
- **意圖**：防止同一操作重複確認
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：同時送兩份 先手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O8","gameId":"棋局 ID","turnNumber":1,"columnNumber":1}`；兩份回應均完成後立即首讀；再用原請求重試一次。
- **觀測通道**：三份回應及首次 OnlineRoomStore.moves(gameId)
- **預期輸出**：三份均為 200，收據相同；首讀恰好第 1 手第 1 欄；所有快照手數為 1，currentMemberId 為後手。
- **必須不變**：棋局 ID 與原先手保持相同。
- **預期 Red**：首讀多於一手。
- **需求依據**：FR-016、SC-003

#### BE-16 直線的終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止直線被誤判
- **前置條件**：Fixture「HTTP 空盤」；依欄序「直線」先落前 6 手。
- **輸入**：先手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O90","gameId":"棋局 ID","turnNumber":7,"columnNumber":1}`
- **觀測通道**：目標 HTTP 回應及首次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：200，第 7 手後為 finished，result 為 connect_four，winnerMemberId 為先手；回應與首讀裁定相同，currentMemberId 和 turnNumber 為 null。
- **必須不變**：此前棋步前綴不變。
- **預期 Red**：收到合法最後一手，裁定與該欄序的預期不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 橫線的終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止橫線被誤判
- **前置條件**：Fixture「HTTP 空盤」；依欄序「橫線」先落前 6 手。
- **輸入**：先手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O90","gameId":"棋局 ID","turnNumber":7,"columnNumber":1}`
- **觀測通道**：目標 HTTP 回應及首次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：200，第 7 手後為 finished，result 為 connect_four，winnerMemberId 為先手；回應與首讀裁定相同，currentMemberId 和 turnNumber 為 null。
- **必須不變**：此前棋步前綴不變。
- **預期 Red**：收到合法最後一手，裁定與該欄序的預期不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-18 右上斜線的終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止右上斜線被誤判
- **前置條件**：Fixture「HTTP 空盤」；依欄序「右上斜線」先落前 10 手。
- **輸入**：先手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O90","gameId":"棋局 ID","turnNumber":11,"columnNumber":7}`
- **觀測通道**：目標 HTTP 回應及首次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：200，第 11 手後為 finished，result 為 connect_four，winnerMemberId 為先手；回應與首讀裁定相同，currentMemberId 和 turnNumber 為 null。
- **必須不變**：此前棋步前綴不變。
- **預期 Red**：收到合法最後一手，裁定與該欄序的預期不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-19 左上斜線的終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止左上斜線被誤判
- **前置條件**：Fixture「HTTP 空盤」；依欄序「左上斜線」先落前 10 手。
- **輸入**：先手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O90","gameId":"棋局 ID","turnNumber":11,"columnNumber":4}`
- **觀測通道**：目標 HTTP 回應及首次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：200，第 11 手後為 finished，result 為 connect_four，winnerMemberId 為先手；回應與首讀裁定相同，currentMemberId 和 turnNumber 為 null。
- **必須不變**：此前棋步前綴不變。
- **預期 Red**：收到合法最後一手，裁定與該欄序的預期不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-20 滿盤和局的終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止滿盤和局被誤判
- **前置條件**：Fixture「HTTP 空盤」；依欄序「滿盤和局」先落前 41 手。
- **輸入**：後手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O90","gameId":"棋局 ID","turnNumber":42,"columnNumber":7}`
- **觀測通道**：目標 HTTP 回應及首次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：200，第 42 手後為 finished，result 為 draw，winnerMemberId 為 null；回應與首讀裁定相同，currentMemberId 和 turnNumber 為 null。
- **必須不變**：此前棋步前綴不變。
- **預期 Red**：收到合法最後一手，裁定與該欄序的預期不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-21 滿盤連四的終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止滿盤連四被誤判
- **前置條件**：Fixture「HTTP 空盤」；依欄序「滿盤連四」先落前 41 手。
- **輸入**：後手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O90","gameId":"棋局 ID","turnNumber":42,"columnNumber":4}`
- **觀測通道**：目標 HTTP 回應及首次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：200，第 42 手後為 finished，result 為 connect_four，winnerMemberId 為後手；回應與首讀裁定相同，currentMemberId 和 turnNumber 為 null。
- **必須不變**：此前棋步前綴不變。
- **預期 Red**：收到合法最後一手，裁定與該欄序的預期不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-22 終局落子不改裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止終局後仍可落子
- **前置條件**：Fixture「HTTP 直勝」
- **輸入**：後手 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O91","gameId":"棋局 ID","turnNumber":8,"columnNumber":2}`
- **觀測通道**：目標 HTTP 回應後首次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 result 與勝方維持原值。
- **預期 Red**：首讀有第 8 手或不同結果。
- **需求依據**：FR-005、FR-016、US1-5

#### BE-23 同鍵重送加入仍取得原席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join、OnlineRoomStore.members(roomId)
- **意圖**：防止同一加入請求重送時占第二席
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小華 呼叫 `POST /api/online/rooms/join`，body 為 `{"operationId":"O2","code":"房碼","nickname":"小華"}`
- **觀測通道**：目標 HTTP 回應與 OnlineRoomStore.members(roomId)
- **預期輸出**：201、原收據及原小華席 ID。
- **必須不變**：原雙席完整名單與準備不變。
- **預期 Red**：重送回傳不同席或錯稱房滿。
- **需求依據**：FR-016

#### BE-24 兩席同時準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止最後兩個準備請求競爭開出兩局
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：並行送 小明 呼叫 `POST /api/online/rooms/{roomId}/ready`，body 為 `{"operationId":"O4"}` 和 小華 呼叫 `POST /api/online/rooms/{roomId}/ready`，body 為 `{"operationId":"O5"}`。
- **觀測通道**：兩份回應、首讀 OnlineRoomStore.savedGame(roomId)，再由雙方同步。
- **預期輸出**：均 200；至少最後提交後存在一局，兩席均已準備，兩個同步快照棋局 ID 等於首讀且手數為 0。
- **必須不變**：不換房或分配新席。
- **預期 Red**：兩次成功確認後仍未開局。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-25 不同操作鍵競逐同一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.moves(gameId)
- **意圖**：防止同一手數因不同鍵而寫入兩次
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：同時送 小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O8","gameId":"棋局 ID","turnNumber":1,"columnNumber":1}` 和 小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O9","gameId":"棋局 ID","turnNumber":1,"columnNumber":2}`。
- **觀測通道**：兩個回應及首次 OnlineRoomStore.moves(gameId)
- **預期輸出**：恰有一次成功。首讀只有手數 1，欄及位置等於成功收據。
- **必須不變**：原棋局及先手保持。
- **預期 Red**：兩操作各自回成功。
- **需求依據**：FR-005、FR-016

#### FE-01 從邀請到七手直勝

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／建房、加入、準備及棋盤
- **意圖**：防止兩個獨立頁面不能看到同一終局
- **前置條件**：環境段「畫面」
- **輸入**：
  1. 小明選「線上雙人」，以小明暱稱按「建立房間」。小華在獨立頁用該房碼和小華暱稱按「加入房間」。
  2. 兩人各按「準備」。
  3. 先手落第 1 欄；待確認成功，在對手頁觀察第一手。
  4. 後手先下第 2 欄，再交替下第 1、2、1、2、1 欄。
- **觀測通道**：兩頁棋盤、座位、狀態文字及落子成功回應的同時鐘時間戳。
- **預期輸出**：
  1. 兩頁顯示同一房碼、小明及小華的兩個異色座位。
  2. 兩頁盤面 6 列 7 欄全空且 0 手。只開放先手落子。
  3. 對手在落子確認成功後 2 秒內顯示第 1 欄底列棋子、1 手及「輪到你了」。先手頁顯示「等待對手落子」。
  4. 兩頁手數為 7，同一盤面第 1 欄底部 4 顆先手棋、第 2 欄底部 3 顆後手棋，同為先手獲勝，各欄停用。
- **必須不變**：兩頁房碼與各自席位從加入後保持原值。
- **預期 Red**：兩頁勝方不同，或第 1 手在對手頁延遲超過 2 秒。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 忽略較舊及異房畫面

- **類型**：TDD Slice
- **介面／seam**：F2／房間狀態與棋盤
- **意圖**：防止晚到快照倒退畫面
- **前置條件**：Fixture「雙頁開局」
- **輸入**：保留同房 0 手回應；第 1 欄成功落第 1 手且畫面已顯示，才交付保留回應。在獨立重跑用另建房間快照替代。
- **觀測通道**：快照交付後、下一次輪詢更新前的棋盤及回合。
- **預期輸出**：同一第 1 欄底部棋子、1 手與新回合仍可見。
- **必須不變**：房碼及已顯示的第 1 手維持原值。
- **預期 Red**：收到舊狀態後變成 0 手。
- **需求依據**：FR-004、US1-4

#### FE-03 各模式可從選單進入

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單
- **意圖**：防止線上入口使現有模式無法開始
- **前置條件**：環境段「畫面」
- **輸入**：各自從首頁進入「同機雙人」「人機對戰」。同機依序按第 1、2 欄；人機從第 1 欄下棋並等電腦完成。
- **觀測通道**：兩模式棋盤與輸入狀態。
- **預期輸出**：同機確認紅黃各一手；人機顯示玩家與電腦兩席，電腦行棋期間欄按鈕停用，之後棋盤出現電腦棋。
- **必須不變**：無，案例中才建立受測狀態。
- **預期 Red**：人機無法走棋或入口無法使用。
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤外觀

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上盤面
- **意圖**：防止線上使用錯誤棋色及字體
- **前置條件**：Fixture「雙頁開局」
- **輸入**：下第 1、2 欄各一手。
- **觀測通道**：背景、盤上兩席棋子及頁面字體。
- **預期輸出**：深藍 #0B1630，棋子分別為 #F76472、#FFD15C，字體為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif。
- **必須不變**：無，案例中才建立受測狀態。
- **預期 Red**：棋子沒有正確紅黃配色。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

#### DB-03 落子被拒時仍提交逾時勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止落子拒絕讓同交易的逾時結果一起回滾
- **前置條件**：Fixture「Store 一手」；環境段「時間」。 A 最後在線 T0、B 在 T0+29.5 秒用 Store.sync 報到，先以 members 確認兩時間。另用兩手盤（第 1、2 欄）使 A 是當前玩家，重跑 A 為發起者。
- **輸入**：T0+30 秒以 H(B)、O10、對應請求摘要、G、第 2 手、第 2 欄呼叫 play。重跑以 H(A)、O10、正確第 3 手、第 2 欄發送。
- **觀測通道**：操作回傳或拒絕；完成後先讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，全程沒有 HTTP context 或其他寫入者。
- **預期輸出**：落子拒絕；首讀保存 timeout 且勝方為 B；兩條路徑的在線時間各維持輸入前。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。
- **預期 Red**：操作已拒絕但首讀結果仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DB-04 離房不把到期輸局改成認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離房先於應有的逾時裁定
- **前置條件**：Fixture「Store 一手」；環境段「時間」。 A 最後在線 T0、B 在 T0+29.5 秒同步。
- **輸入**：T0+30 以 O7、對應請求摘要、指向該時刻的 Clock 分別測 H(A)、H(B)，每一角色重建前提。
- **觀測通道**：完成後第一次 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)；無其他寫入者。
- **預期輸出**：兩組均保存 timeout、B 勝；A 發起時遭拒且 A 席尚在；B 發起時可離房且只移除 B 的有效座位。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 留在房內的原玩家最後在線不變。
- **預期 Red**：首讀仍在進行，或保存 resignation。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-05 離線時間到界由評估器獨立裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止無使用者請求就不確認雙方逾時
- **前置條件**：Fixture「Store 一手」；環境段「時間」。 兩席最後在線均為 T0。
- **輸入**：T0+30 秒直接執行 assessRooms，使用指向該時刻的 Clock。
- **觀測通道**：立即取 OnlineRoomStore.savedGame(roomId) 和 OnlineRoomStore.members(roomId)；HTTP context 未啟動。
- **預期輸出**：首讀 result 為 void，winner 為 null。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 兩席最後在線仍為 T0。
- **預期 Red**：首讀 result 仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 到期原席同步仍保留對手重連期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止到期席報到延長時間或立刻判未到期對手勝
- **前置條件**：Fixture「Store 一手」；環境段「時間」。 A 最後在線 T0，B 最後在線 T0+1 秒。
- **輸入**：T0+30 以 H(A) 及該時鐘同步。各自重建相同前提，分別由 B 在 T0+30.5 秒、T0+31 秒同步。
- **觀測通道**：每次操作後立即首讀 OnlineRoomStore.members(roomId)、OnlineRoomStore.savedGame(roomId)；無 HTTP context。
- **預期輸出**：A 返回為等候、結果 in_progress，A 時間仍 T0。B 在 30.5 秒的獨立情境返回後首讀 timeout 且 B 勝；B 在 31 秒的獨立情境返回後首讀 void 且無勝方。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。
- **預期 Red**：A 第一次同步即續期，或 B 尚無回來就取得勝局。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-26 對局離開確認認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止具資格玩家離開後仍可繼續對局
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"O7"}`，再以原請求重送。
- **觀測通道**：兩份回應及首次 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：200 且首次及重送收據相同；重送 room 為 null。保存 resignation 與小華勝。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。
- **預期 Red**：離開回傳成功但首讀仍在進行。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-27 五秒到界暫停行棋

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止暫離門檻提前或延後
- **前置條件**：Fixture「HTTP 一手」；小明最後在線 T0，小華在 T0+4 秒同步。
- **輸入**：各自重建，在 T0+4.999999、T0+5、T0+5.000001 秒由小華以正確第 2 手落第 2 欄。
- **觀測通道**：落子回應及首次 OnlineRoomStore.moves(gameId)；拒絕後才由小華同步看狀態。
- **預期輸出**：界線前 200 且 2 手；達界及剛過 409 GAME_PAUSED，仍只有第 1 手且同步顯示 paused。
- **必須不變**：拒絕的兩組完整棋步保持原值。
- **預期 Red**：恰好 5 秒仍接受落子。
- **需求依據**：FR-009、US2-2

#### BE-28 重啟後原憑證續局

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.members(roomId)
- **意圖**：防止服務重啟捨棄已確認盤或重設逾時
- **前置條件**：Fixture「HTTP 一手」；用同一資料庫重啟服務，小華以同步保持在線。
- **輸入**：小明在 T0+29 秒同步；另起獨立房，重啟後在 T0+30 秒才用原小明身分同步。
- **觀測通道**：首次同步回應及同步前後 OnlineRoomStore.members(roomId)
- **預期輸出**：29 秒為 200、playing、原小明席、原一手與後手回合；30 秒為 200、finished、timeout、小華勝，canAct 為 false，讀回小明的在線時間仍為 T0。
- **必須不變**：房間、席位識別與原落子維持原值。
- **預期 Red**：29 秒讀回空盤或 30 秒可繼續行棋。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3、US2-4

#### BE-29 只有房碼不能回到舊席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止房外訪客接管對局席位
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小美 呼叫 `POST /api/online/rooms/join`，body 為 `{"operationId":"O3","code":"房碼","nickname":"小美"}`，再用小美原憑證同步同房。
- **觀測通道**：兩次 HTTP 回應及 OnlineRoomStore.members(roomId)
- **預期輸出**：加入 409 且不給原席；同步 403 ROOM_FORBIDDEN，沒有快照。
- **必須不變**：原兩席及棋步不變。
- **預期 Red**：小美取得原席快照。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-30 兩席同時離房只確認一次終局

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止已判認輸被另一席的離開覆蓋
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：並行送 小明 呼叫 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"O7"}` 與 小華 呼叫 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"O17"}`；兩個完成後首讀，再分別重送。
- **觀測通道**：首讀 OnlineRoomStore.savedGame(roomId)、離開收據與重送後保存讀取。
- **預期輸出**：首讀為 resignation，為先確認離開者的對手。兩份收據若帶裁定，皆須與首讀結果和勝方一致。兩個重送各保留原收據，保存結果同首讀。
- **必須不變**：原一手及先手保持。
- **預期 Red**：第二次離開改判首個裁定。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-31 到期席落子，另一席在線

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止落子請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線為 T0+29.5 秒。B 的時間由先行同步建立。改為前兩手已落（第 1、2 欄），使 A 是當前玩家。
- **輸入**：T0+30 秒 A 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O10","gameId":"棋局 ID","turnNumber":3,"columnNumber":2}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 timeout、勝方 小華。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 403 RECONNECT_EXPIRED，但首讀 result 或勝方錯誤，或在拒絕後仍變更棋步及手數。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-32 到期席落子，另一席暫離未到期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止落子請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線為 T0+1 秒。B 的時間由先行同步建立。改為前兩手已落（第 1、2 欄），使 A 是當前玩家。
- **輸入**：T0+30 秒 A 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O10","gameId":"棋局 ID","turnNumber":3,"columnNumber":2}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 in_progress、勝方 null；如目標回應帶房間快照，status 為 paused。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 403 RECONNECT_EXPIRED，但首讀已提前裁定，或把非同步請求者的在線時間更新。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-33 到期席落子，另一席也到期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止落子請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線亦為 T0。B 的時間由先行同步建立。改為前兩手已落（第 1、2 欄），使 A 是當前玩家。
- **輸入**：T0+30 秒 A 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O10","gameId":"棋局 ID","turnNumber":3,"columnNumber":2}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 void、勝方 null。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 403 RECONNECT_EXPIRED，但首讀 result 或勝方錯誤，或在拒絕後仍變更棋步及手數。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-34 另一席落子，另一席在線

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止落子請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線為 T0+29.5 秒。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 B 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O10","gameId":"棋局 ID","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：409 GAME_FINISHED；首次保存結果為 timeout、勝方 小華。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 409 GAME_FINISHED，但首讀 result 或勝方錯誤，或在拒絕後仍變更棋步及手數。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-35 另一席落子，另一席暫離未到期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止落子請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線為 T0+1 秒。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 B 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O10","gameId":"棋局 ID","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：409 GAME_PAUSED；首次保存結果為 in_progress、勝方 null；如目標回應帶房間快照，status 為 paused。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 409 GAME_PAUSED，但首讀已提前裁定，或把非同步請求者的在線時間更新。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-36 另一席落子，另一席也到期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止落子請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線亦為 T0。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 B 呼叫 `POST /api/online/rooms/{roomId}/moves`，body 為 `{"operationId":"O10","gameId":"棋局 ID","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 void、勝方 null。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 403 RECONNECT_EXPIRED，但首讀 result 或勝方錯誤，或在拒絕後仍變更棋步及手數。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-37 到期席離房，另一席在線

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止離房請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線為 T0+29.5 秒。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 A 呼叫 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"O7"}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 timeout、勝方 小華；有效座位與輸入前相同。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 403 RECONNECT_EXPIRED，但首讀 result 或勝方錯誤，或在拒絕後仍變更座位。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-38 到期席離房，另一席暫離未到期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止離房請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線為 T0+1 秒。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 A 呼叫 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"O7"}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 in_progress、勝方 null；有效座位與輸入前相同；如目標回應帶房間快照，status 為 paused。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 403 RECONNECT_EXPIRED，但首讀已提前裁定，或把非同步請求者的在線時間更新。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-39 到期席離房，另一席也到期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止離房請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線亦為 T0。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 A 呼叫 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"O7"}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 void、勝方 null；有效座位與輸入前相同。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 403 RECONNECT_EXPIRED，但首讀 result 或勝方錯誤，或在拒絕後仍變更座位。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-40 另一席離房，另一席在線

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止離房請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線為 T0+29.5 秒。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 B 呼叫 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"O7"}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：200；首次保存結果為 timeout、勝方 小華；離房者的有效座位消失。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 200，但首讀 result 或勝方錯誤，或在拒絕後仍變更座位。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-41 另一席離房，另一席暫離未到期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止離房請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線為 T0+1 秒。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 B 呼叫 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"O7"}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：200；首次保存結果為 resignation、勝方 小明；離房者的有效座位消失。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 200，但首讀 result 或勝方錯誤，或在拒絕後仍變更座位。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### BE-42 另一席離房，另一席也到期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止離房請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線亦為 T0。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 B 呼叫 `POST /api/online/rooms/{roomId}/leave`，body 為 `{"operationId":"O7"}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 void、勝方 null；有效座位與輸入前相同。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 403 RECONNECT_EXPIRED，但首讀 result 或勝方錯誤，或在拒絕後仍變更座位。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-43 到期席發訊，另一席在線

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止發訊請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線為 T0+29.5 秒。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 A 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O11","messageText":"回來了"}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。再以仍具資格的 B 讀 GET /api/online/rooms/{roomId}/messages。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 timeout、勝方 小華；沒有成功收據，小華讀到原訊息清單。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 403 RECONNECT_EXPIRED，但首讀 result 或勝方錯誤，或在拒絕後仍變更訊息。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-44 到期席發訊，另一席暫離未到期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止發訊請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線為 T0+1 秒。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 A 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O11","messageText":"回來了"}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。完成首讀後，B 於 T0+30.5 秒先恢復原身分，從該快照讀訊息清單，維持原值。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 in_progress、勝方 null；沒有成功收據；如目標回應帶房間快照，status 為 paused。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 403 RECONNECT_EXPIRED，但首讀已提前裁定，或把非同步請求者的在線時間更新。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-45 到期席發訊，另一席也到期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止發訊請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線亦為 T0。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 A 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O11","messageText":"回來了"}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 void、勝方 null；沒有成功收據。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 403 RECONNECT_EXPIRED，但首讀 result 或勝方錯誤，或在拒絕後仍變更訊息。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-46 另一席發訊，另一席在線

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止發訊請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線為 T0+29.5 秒。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 B 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O11","messageText":"回來了"}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。再以仍具資格的 B 讀 GET /api/online/rooms/{roomId}/messages。
- **預期輸出**：200；首次保存結果為 timeout、勝方 小華；成功回應有原訊息收據且訊息清單增加一筆「回來了」。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 200，但首讀 result 或勝方錯誤，或在拒絕後仍變更訊息。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-47 另一席發訊，另一席暫離未到期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止發訊請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線為 T0+1 秒。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 B 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O11","messageText":"回來了"}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。再以仍具資格的 B 讀 GET /api/online/rooms/{roomId}/messages。
- **預期輸出**：200；首次保存結果為 in_progress、勝方 null；成功回應有原訊息收據且訊息清單增加一筆「回來了」；如目標回應帶房間快照，status 為 paused。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 200，但首讀已提前裁定，或把非同步請求者的在線時間更新。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-48 另一席發訊，另一席也到期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止發訊請求錯誤處理已生效的重連門檻
- **前置條件**：Fixture「HTTP 一手」；A 為小明最後在線 T0；B 最後在線亦為 T0。B 的時間由先行同步建立。
- **輸入**：T0+30 秒 B 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O11","messageText":"回來了"}`。
- **觀測通道**：目標 HTTP 回應後，先取 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)，中間不送同步或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存結果為 void、勝方 null；沒有成功收據。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 仍在房內者的 lastSeenAt 維持各自原值。
- **預期 Red**：收到 403 RECONNECT_EXPIRED，但首讀 result 或勝方錯誤，或在拒絕後仍變更訊息。
- **需求依據**：FR-010、FR-016、US2-4

#### FE-05 從斷線一手到返回及逾期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／斷線、重整與終局
- **意圖**：防止原分頁無法依期限續局及取得裁定
- **前置條件**：Fixture「雙頁開局」
- **輸入**：
  1. 小明第 1 手落第 1 欄，暫停小明頁網路，小華仍持續同步。
  2. 小明隔離至 29 秒後以原分頁恢復網路並重整。
  3. 重新建立相同一手盤，隔離小明至滿 30 秒，小華保持在線；再恢復小明頁。
  4. 另起相同一手盤，雙方都停止同步至各自滿 30 秒，再由原頁讀回。
- **觀測通道**：兩頁的原席、盤面、狀態文字、欄按鈕，配合可控業務時間。
- **預期輸出**：
  1. 小華保有首手棋子與下一回合；5 秒到界顯示「等待重連」並鎖盤。
  2. 小明回到原座位，兩頁保有第 1 欄底列、手數 1、小華回合。
  3. 小華顯示自己因對手逾時而獲勝；小明只能看裁定，兩頁鎖盤。
  4. 兩頁顯示「對局作廢。雙方重連均已逾時」且鎖盤。
- **必須不變**：每組已確認的首手位置、手數及原棋局相同。
- **預期 Red**：29 秒返回後空盤，或滿 30 秒還能操作。
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-06 認輸提示對手並鎖盤

- **類型**：TDD Slice
- **介面／seam**：F3／離房確認及結果
- **意圖**：防止主動離開後對手看不到已判勝負
- **前置條件**：Fixture「雙頁開局」
- **輸入**：小明按「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁面。
- **預期輸出**：顯示「小華獲勝。小明已認輸」且欄按鈕停用。
- **必須不變**：原盤及手數維持。
- **預期 Red**：小華仍可落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

#### BE-49 兩則訊息保存暱稱與順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止同房成員讀到不同訊息順序
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O11","messageText":"你好"}`；再小華 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O12","messageText":"換你"}`。
- **觀測通道**：兩個收據、兩人 GET 清單及 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：皆 200。兩清單依序為序號 1、小明、你好，及序號 2、小華、換你；收據訊息與清單相同。
- **必須不變**：首讀的完整棋步序列、先手和所有棋步位置同輸入前。 result 仍為 in_progress。
- **預期 Red**：清單倒序或聊天改寫盤。
- **需求依據**：FR-012、FR-015、US3-1

#### BE-50 兩個並行發訊重試只存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止同鍵聊天重複保存
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：並行重送小明的 O11「你好」兩次；用原權限讀清單。
- **觀測通道**：兩份回應與第一次訊息 GET。
- **預期輸出**：均為 200 且收據相同，序號為原序號。
- **必須不變**：有序訊息清單保持原值。
- **預期 Red**：清單追加第二筆「你好」。
- **需求依據**：FR-016

#### BE-51 房外憑證不可讀訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房外訪客讀同房訊息
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：持房碼的小美 呼叫 `GET /api/online/rooms/{roomId}/messages`
- **觀測通道**：拒絕回應與原玩家的 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，整份拒絕回應沒有既有訊息。
- **必須不變**：原清單維持原值。
- **預期 Red**：小美收到房內訊息或清單增加小美的文字。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-52 房外憑證不可寫訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止房外訪客寫同房訊息
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：持房碼的小美 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O13","messageText":"我是小美"}`
- **觀測通道**：拒絕回應與原玩家的 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，整份拒絕回應沒有既有訊息。
- **必須不變**：原清單維持原值。
- **預期 Red**：小美收到房內訊息或清單增加小美的文字。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-53 拒絕純空白

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止接收純空白訊息
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O13","messageText":"  "}`；重複字數採實字串展開。
- **觀測通道**：拒絕回應與同一房員 GET。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：原清單及序號同輸入前。
- **預期 Red**：訊息雖遭拒絕仍出現在清單。
- **需求依據**：FR-013、US3-2

#### BE-54 拒絕超過碼位上限

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止接收超過碼位上限訊息
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O13","messageText":"101 個「好」"}`；重複字數採實字串展開。
- **觀測通道**：拒絕回應與同一房員 GET。
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：原清單及序號同輸入前。
- **預期 Red**：訊息雖遭拒絕仍出現在清單。
- **需求依據**：FR-013、US3-2

#### BE-55 以 Unicode 碼位接受上限

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止把代理對錯算成兩個字
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小明以 O13 發送 99 個「好」接 1 個「😀」。在各別新房另測 1 個「😀」、99 個「😀」和 101 個「😀」。
- **觀測通道**：回應與同房 GET 清單。
- **預期輸出**：1、99、100 碼位均 200 且保留原串；101 碼位 400 MESSAGE_TOO_LONG。
- **必須不變**：既有訊息順序與內容不變。
- **預期 Red**：100 碼位被拒。
- **需求依據**：FR-013、US3-2

#### BE-56 兩人並行送不同訊息仍同序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止並行訊息拿到同一序號
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：並行送 小明 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O14","messageText":"甲"}` 與 小華 呼叫 `POST /api/online/rooms/{roomId}/messages`，body 為 `{"operationId":"O15","messageText":"乙"}`。
- **觀測通道**：兩個收據及兩位原席 GET。
- **預期輸出**：均 200；兩新訊息恰有序號 3、4，每筆作者與文字同收據，兩份 GET 均依序號升序。
- **必須不變**：原兩訊息保持序號 1、2 和內容。
- **預期 Red**：兩收據同序號或有一則讀不到。
- **需求依據**：FR-012、FR-016、US3-1

#### BE-57 重啟讀回已確認的終局房訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／POST /api/online/rooms/{roomId}/sync、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止已確認的聊天室順序只留在服務記憶體
- **前置條件**：Fixture「HTTP 有訊息」；小明以 O7 離房判認輸。
- **輸入**：重啟 HTTP 服務，保留資料庫；小華原身份先讀 GET /api/online/rooms/{roomId}/messages，讀完才同步。
- **觀測通道**：第一份訊息清單及下一份房間快照。
- **預期輸出**：GET 200，原兩訊息字面值、暱稱及序號完整有序；快照為小華原席、原一手、resignation、小華勝。
- **必須不變**：清單、原房間 ID、棋局及已確認棋步維持原值。
- **預期 Red**：重啟後 GET 成功但缺原訊息。
- **需求依據**：FR-011、FR-015、SC-004、US3-1

#### FE-07 同房聊天與重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天、房外隔離及原頁重整
- **意圖**：防止重整後失去房內有序聊天
- **前置條件**：Fixture「雙頁開局」
- **輸入**：
  1. 小明第 1 欄下一手，再送「你好」；小華送「<b>將軍</b>」。
  2. 用獨立的小美頁只持房碼，嘗試查看此房聊天。
  3. 原小華頁重整。
- **觀測通道**：三頁可見內容、聊天文字節點與棋盤。
- **預期輸出**：
  1. 兩頁依序呈現小明：你好、小華：<b>將軍</b>，標記作字面文字顯示。
  2. 小美可見該房訊息數量為 0。
  3. 回到小華原席，同序同文字，手數 1、第 1 欄底列棋子與小華回合維持。
- **必須不變**：聊天前已存在的第 1 手及小華輪次保持。
- **預期 Red**：重整後訊息倒序，或標記被呈現為 HTML 元素。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-08 訊息拒絕保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止非法訊息提示與草稿遺失
- **前置條件**：Fixture「雙頁開局」
- **輸入**：小明分別輸入兩個空格及 101 個「好」後送出，每組重新開房。
- **觀測通道**：輸入區、錯誤提示與訊息清單。
- **預期輸出**：依次顯示「請輸入訊息」及「訊息最多 100 字」。
- **必須不變**：當次草稿及發送前訊息清單維持。
- **預期 Red**：送出後草稿消失。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機兩前景頁同步 ≤2 秒 | Acceptance Journey | FE-01 | 規格可在一次落子成功後直接斷言，沒有統計百分比。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-03、BE-04、BE-09 |
| FR-003 | US1 | BE-07、BE-24、FE-01 |
| FR-004 | US1 | BE-10、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-22、BE-25、DB-03、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36 |
| FR-006 | US1 | BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、FE-01 |
| FR-007 | US1 | BE-08、BE-09 |
| FR-008 | US2 | DB-04、BE-26、BE-30、BE-41、FE-06 |
| FR-009 | US2 | BE-27、FE-05 |
| FR-010 | US2 | DB-03、DB-04、DB-05、DB-06、BE-28、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、FE-05 |
| FR-011 | US2、US3 | BE-28、BE-29、FE-05、BE-57 |
| FR-012 | US3 | BE-49、BE-56、FE-07 |
| FR-013 | US3 | BE-51、BE-52、BE-53、BE-54、BE-55、FE-07、FE-08 |
| FR-014 | US3 | FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、DB-05、DB-06、BE-28、BE-49、BE-57、FE-07 |
| FR-016 | US1、US2、US3 | BE-03、BE-05、BE-06、BE-07、BE-15、BE-22、BE-23、BE-24、BE-25、DB-03、DB-04、BE-26、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、BE-50、BE-56 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-15 |
| SC-004 | US2、US3 | BE-28、FE-05、BE-57、FE-07 |
| SC-005 | US3 | BE-51、BE-52、FE-07 |

FR-002、FR-007、FR-005、FR-016 與 SC-003 的細分拒絕、釋位和競爭主要由後端用明確命令及唯讀保存結果驗證。前端不適合穩定提交非法手或共用同一操作鍵。FR-017、FR-018、FR-014、NFR-001 及 SC-001／SC-002 的模式、純文字渲染與雙頁結果要直接由使用者邊界驗證；後端無法觀測畫面。各案需求依據另列所覆蓋的 Acceptance Scenario。

## 風險與未涵蓋

- BE-31～BE-36：F2 及 B2 HTTP 保留傳輸、實際權限和拒絕分支。服務 play 有同一 Authorization 及輸入，宣告未證實可獨立提交；Store.play 可以保持原憑證雜湊、房間、棋局、輪次及時間。DB-03 只對「A 到期、B 在線」兩種發起者，使用無 HTTP context 的真資料庫首次讀取證明拒絕前已保存 timeout。當另一席暫離或也到期，HTTP 仍驗對外結果；獨立 Store 評估 DB-05、DB-06 只覆蓋各自的狀態分支，無法證明該次 HTTP 落子寫入。領域 play、addMove 不處理完整期限與授權，不能替代。
- BE-37～BE-42：B3 HTTP 仍驗實際權限與回應。Store.leave 以原雜湊、操作鍵及 Clock 重現到期者／在線對手兩條路，DB-04 在沒有排程的環境首讀保存值與席位；其餘對手狀態的 HTTP 案保留可見結果。服務 leave 的無排程組裝未證實；領域 resign 或 finish 不具房間資格、收據與交易，不能替代。
- BE-43～BE-48：F4 與 B4 可送出合法角色的原命令。未找到等價的 Java 發訊公開宣告；GET 只讀清單，不能證明裁定。用 savedGame、moves、members 首讀；若排程已先提交，仍不能判定 POST 自己有保存裁定。雙方都到期時缺少已證實的純訊息持久讀取能力，僅從拒絕回應、現有唯讀棋局／在線證據檢查本案。
- 同步以 DB-06 及重啟 HTTP 案驗原時點報到、等待、勝負與作廢。Store.sync 保留原憑證雜湊、時鐘與提交；領域 checkIn/evaluate 只保護運算。assessRooms 會另外寫入結果，DB-05 直接測無請求的評估效果，不能代替玩家操作。HTTP 首讀不先同步；即使業務時鐘固定，也無法排除排程先寫。實際排程是否啟用、能否停住或識別寫入者，須在接線後查驗。
- 5 秒拒絕、期限前與到界角色在上述案例使用可讀結果；資料庫回滾後的自動重試、跨房同鍵交易競爭的輸家回滾、精確致勝與離房提交順序，現有摘錄未提供可控制的故障／鎖點。測試結果不能由固定等待判定。雙頁 2 秒只主張規格所定本機前景條件。
- 既有人機策略沒有完整可執行基準。前端案例保護選單入口及可落子，策略與全量相容性待完整應用可執行時查驗。HTTP 測試環境、資料遷移、排程接線與前端測試命令均待實作時驗證。
