# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
- 編號需求全部納入。部分因果歸因仍需公開控制能力，見「風險與未涵蓋」。
  - 規格 Out of Scope 的對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史清單，均非首版功能。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先建立房間、開局與行棋邊界 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 從已開房且有確認棋步的房間開始 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 需要房間與棋局，並重用原分頁恢復與逾期驗證 |

- 先交付入房、行棋和同步，再建立時間和恢復行為，最後加入聊天室。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` → §3 O1、O5、§4–5 | US1 | 前端測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` → §3 O2、§4–5 | US1 | 前端測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` → §3 O3、§4–5 | US2 | 前端測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` → §3 O4、§4–5 | US3 | 前端測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` → createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` → playMove | US1 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` → syncRoom、leaveRoom；data/data-model.dbml D3 | US1、US2 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` → sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → D1 房間、席位、收據 | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → D2 棋局、落子、勝方 | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → D3 最後在線 | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → D4 訊息與順序 | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 前端測試 | F1、F2、F3、F4 | Playwright Chromium 的頁面與雙頁旅程；Node test runner 作可控網路回應的狀態測試 | `npm --prefix connect-four/frontend run test:e2e`、`npm --prefix connect-four/frontend test` |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 規則、MySQL 8.4 Testcontainers Store、Spring Boot Test HTTP；由 JaCoCo 觀察覆蓋 | `mvn -f connect-four/backend/pom.xml verify` |

斷言以當前 OpenAPI 及 UI 為準。工具、Store 宣告與可控測試環境見 research.md §2–4。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`addMember`、`members` | D1、D3 | 真 MySQL 讀回席位、準備、最後在線 | HTTP 憑證驗證 |
| `OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame` | D2 | 確認棋步、結果、勝方可從新的 Store 讀回 | 畫面及正式 HTTP 接線 |
| `OnlineRoomStore.play`、`leave`、`sync`、`assessRooms` | B2、B3、D1、D2、D3 | 隔離寫入者後確認原席位、時間、拒絕及交易落盤 | HTTP 傳輸、Bearer 解碼或定時觸發接線 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | 建立與加入、上限、準備、候選先手、重送 | 畫面與顯示 |
| `POST /api/online/rooms/{roomId}/moves`、`OnlineRoom.play`、`OnlineRoom.snapshot` | B2、D2 | 行棋、錯誤回應、局面、終局、重複提交 | 對手瀏覽器何時更新；領域規則本身無交易與權限接線 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | 身分、離開、續局、重啟及回應 | 定時檢查是否早於 HTTP 完成裁定 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 文字、排序、權限、重送與重啟讀回 | GET 看不到最後在線與棋局；畫面是否建立文字節點 |
| 模式選單、房內等候、棋盤各欄操作與結果 | F1、F2 | 真雙頁授權、畫面落點、開關操作、盤面收斂、同步用時 | 寫入順序、交易提交者及先手分布 |
| 原分頁重整、棋盤重連提示、離開確認 | F3 | 看得到等待與裁定，原席位恢復 | 背景或請求誰先評估逾時 |
| 聊天輸入及訊息清單 | F4 | 渲染辨識、兩頁順序、重整與房外限制 | 收據鍵唯一性與寫入歸因 |

### 受干擾情境的候選與選擇

- FR-010 以全域合約要求指定四項操作在回應前保存應有裁定。拒絕保有棋步，但若到期則可改變結果。固定兩席時間、輪次及憑證，各自核對仍在線對手與已到期者。尚在期限內但暫離的對手由同步才可報到，另驗等待至返回及雙方到期。此安排把拒絕與獨立的期限觸發分開。
- 開局、落子與終局都有並行候選。準備 HTTP／Service／Store 可建局，`createGame` 可直接建局但跳過兩人準備。落子 HTTP／Service／Store 為同一正式路徑的各邊界；`addMove` 和 `OnlineRoom.play` 缺實際授權或完整落子交易。離房與時限可另寫終局。準備、落子、認輸及重試採單一測試住戶、受控時鐘及唯讀 Store 首讀，併發僅開放目標請求。
- 對「原操作在到期時立即寫入」：正式 HTTP 的 moves、leave、sync 及 messages 能各自執行各人原操作。Service 的 play／leave／sync 可接收同角色 Bearer，來源沒有獨立無排程組裝其完整依賴的證據。research.md §3–4 明列可由連線來源直接建立 Store，無須啟動 HTTP 或排程；`play`／`leave`／`sync` 含原席 tokenHash、目標及所需交易參數。以 DB-04 起的對照確認 Store 能證明的持久化效果，並保留 HTTP 的身分、傳輸、回應及實際接線。Store 無訊息寫入宣告，不能代替 messages。領域 `evaluate`／`checkIn`／`resign`／`finish` 可計算或改變記憶體狀態，不具同一席位授權及提交。定時器與 `assessRooms` 無原操作者，能補做裁定，僅用於獨立定時情境。瀏覽器同步可另外寫入，HTTP 核對期間禁用瀏覽器及額外同步。HTTP 定時器干擾見風險。
- 首讀用 `members`、`savedGame`、`moves`。research.md §3 確認其查詢不改業務資料。B4 GET 不會續期，僅能首讀訊息、順序與讀取權限；B3 POST sync 可更新時間及修復裁定，禁止用於第一次取證。前端使用受控回應順序驗證舊畫面，與正常雙頁輪詢分別驗證；只看最終頁面無法發現短暫倒退。
- 恢復案例需停止 HTTP 後保留同一資料庫。重啟前先保存最後確認棋步與時鐘值；新服務第一個同席請求使用原憑證。另以唯讀 Store 首讀辨識持久化錯誤。重啟或隨後 sync 都不能代替觀察到期操作原本應保存的效果。
- 最早可用時點由各 Fixture 與首案界定。reference 是宣告及摘錄，合約中的端點和畫面要待對應案例實作後可執行。

## 測試資料與環境

### 環境

- **資料庫**：MySQL 8.4 InnoDB 及 Flyway 正式遷移。每案用新的測試 schema 或恢復為空，測試資料互不共用。伺服器重啟案例保留同案資料庫。Store 依 research.md §3 從隔離連線來源建立，不開 HTTP 或排程。
- **時間**：起點 T0 為 `2026-12-13T00:00:00Z`。邊界精度 1 微秒，時間只依案例推進。非時限案例維持 T0。research.md §3–4 提供可控 Clock、HTTP 及同庫重啟；獨立 Store 對受控輸入使用指定時間。
- **先手**：一般固定小明。BE-04 額外固定小華驗證第二選項。人機案例的電腦落子不寫死欄位。
- **分頁**：Chromium 每案使用全新獨立分頁情境。操作使用各團員自己的原分頁憑證，房外用不同憑證。刷新保留原分頁存放的憑證。測試服務使用 8194、5194。NFR 量測用真服務與本機單調時鐘，兩頁均維持前景，網路不加延遲。
- **順序**：除目標併發外，對同房只有目標操作可寫入。直接 Store 可排除 HTTP 排程。HTTP 在開始前確認無其他用戶請求，使用唯讀 Store 首讀並按風險限制歸因。所有順序用操作完成與可確認的回應關係控制。
- **識別值**：房間、房碼、席位、棋局識別以建立結果帶入。輸入中 OpN 表示以 N 補零成 12 位、替換 `10000000-0000-4000-8000-000000000000` 尾段的合法 UUID。不同 Op 代表不同命令，相同 Op 與值代表重送。憑證由小明、小華、小美三個獨立客戶端生成。Store 參數使用各憑證的 tokenHash、相同請求摘要與固定測試識別。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 雙席 | 小明紅、小華黃，兩席位最後在線 T0 | `createRoom` 以房碼 K7M4PX、兩個固定合法 UUID 房間與房主識別、新憑證雜湊、小明、T0；`addMember` 以該房及小華識別、黃席、雜湊、T0。 | US1 DB-01 之後 |
| Store 首手局 | 小明先手、底列第 1 欄已落紅、輪到小華 | Store 雙席；`createGame` 以該房、固定合法棋局 UUID、小明識別、T0；`addMove` 送第 1 手、欄 1。 | US1 DB-02 之後 |
| 已建房 | 小明有紅席，房碼由回應取得 | 小明以 Op1 和 nickname 小明呼叫 `POST /api/online/rooms`。 | US1 BE-01 之後 |
| 等候雙席 | 小明紅、小華黃 | 已建房；小華以 Op2、該房碼、nickname 小華呼叫 `POST /api/online/rooms/join`。 | US1 BE-02 之後 |
| 空盤局 | 雙方已準備，小明先手 | 等候雙席；小明與小華依序以 Op3、Op4 呼叫 `POST /api/online/rooms/{roomId}/ready`。 | US1 BE-04 之後 |
| 已走首手 | 空盤局已確認紅方第 1 欄落底列，輪到小華 | 小明以 Op5、棋局識別、第 1 手、欄 1 呼叫 `POST /api/online/rooms/{roomId}/moves`。 | US1 BE-05 之後 |
| 直四終局 | 七手後小明獲勝 | 空盤局；以 Op11 至 Op17 在輪到時依序落欄 1、2、1、2、1、2、1。 | US1 BE-06 之後 |
| 雙頁盤 | 小明小華在獨立頁面，盤面一手 | 小明用「線上雙人」輸入暱稱按「建立房間」。小華輸入暱稱及生成的房碼按「加入房間」。雙方按「準備」，等「輪到你了」，小明按欄 1，兩方看到第 1 手。 | US1 FE-01 之後 |
| 期限對照 Store | 小華輪到落子、雙方原最後在線 T0 | 從 Store 首手局開始；只有案例指定報到者可透過 `sync` 報到，測試時鐘設到指定秒數，首讀兩席時間。 | US2 DB-03 之後 |
| 期限對照 HTTP | 小華輪到落子，原確認首手仍在 | 從已走首手開始；只有案例指定報到者可送 `POST /api/online/rooms/{roomId}/sync`，首次對照以 `members` 和 `savedGame` 讀取。 | US2 BE-18 之後 |
| 已有訊息 | 小明房內已有一則「將軍」 | 已走首手；小明以 Op30 和 messageText「將軍」呼叫 `POST /api/online/rooms/{roomId}/messages`。 | US3 BE-30 之後 |

T0+4.999999 秒仍在線，T0+5 秒暫離。T0+29.999999 秒可返回，T0+30 秒到期。若小華最後確認時間為 T0+4 秒，T0+30 秒仍可返回但已暫離，T0+34 秒亦到期。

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

- 「等於／保留／不變」表示逐項精確相同。盤面逐格比對。回應的動態欄位只比指定的房間、席位、棋局、收據或版本。
- 「恰好」比較數量及指定項目。手數、落點及訊息序列按時間或 sequenceNumber 正序逐項比較。
- 「拒絕」表示回應不成功及指定合約錯誤。若未指定代碼，只比行為。房外回應不得出現訊息全文、發訊者及序號。
- 門檻以下用小於，期限及量測上限包括相等。顯示文字比對來源指定的文字或可見語意，色碼以瀏覽器計算色值比較。

### US1 與朋友從建房玩到終局

#### DB-01 雙席可持久讀回

- **類型**： TDD Slice
- **介面／seam**： D1／`OnlineRoomStore.createRoom`、`addMember`、`members`
- **意圖**： 防止已確認席位未落盤
- **前置條件**： 環境「資料庫」「時間」「識別值」，固定房碼 K7M4PX。
- **輸入**： 以房間、席位和身分識別於 T0 建房小明，再加入黃席小華。
- **觀測通道**： 新 Store 的 `members(roomId)`。
- **預期輸出**： 恰好小明紅席、小華黃席，ready 均 false，lastSeenAt 均 T0。
- **必須不變**： 無。輸入前沒有同房可比較的狀態。
- **預期 Red**： 新 Store 只讀到小明。
- **需求依據**： FR-001、FR-015

#### DB-02 讀回第一手

- **類型**： TDD Slice
- **介面／seam**： D2／`OnlineRoomStore.createGame`、`addMove`、`savedGame`、`moves`
- **意圖**： 防止已保存的棋步在新連線遺失
- **前置條件**： Fixture「Store 雙席」。
- **輸入**： 建局小明先手，送第 1 手、欄 1；新 Store 讀取。
- **觀測通道**： 首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 同局、同先手、恰好一手，第一手第 1 欄。
- **必須不變**： 兩席識別及原最後在線時間不變。
- **預期 Red**： 新 Store 讀到 0 手。
- **需求依據**： FR-005、FR-015

#### BE-01 建房回傳原席

- **類型**： TDD Slice
- **介面／seam**： B1／`POST /api/online/rooms`
- **意圖**： 防止建房未分配原席
- **前置條件**： 環境「資料庫」「識別值」。
- **輸入**： 小明送 `{"operationId":"Op1", "nickname":"小明"}`。
- **觀測通道**： HTTP 回應及 `members(roomId)`。
- **預期輸出**： 201，有生成房碼、房間識別，小明紅席，等候中。
- **必須不變**： 無。輸入前沒有同房可比較的狀態。
- **預期 Red**： 201，但房內無小明席位。
- **需求依據**： FR-001、US1-1

#### BE-02 加入朋友原房

- **類型**： TDD Slice
- **介面／seam**： B1／`POST /api/online/rooms/join`
- **意圖**： 防止加入者取得另一個房間
- **前置條件**： Fixture「已建房」。
- **輸入**： 小華送 `{"operationId":"Op2", "code":"已建房房碼", "nickname":"小華"}`。
- **觀測通道**： HTTP 回應及 `members(roomId)`。
- **預期輸出**： 201、既有房 ID、小華黃席，雙席恰好兩人。
- **必須不變**： 小明原席不變。
- **預期 Red**： 加入後回應 ID 對應不同房間。
- **需求依據**： FR-001、US1-1

#### BE-03 最後一席只分配一次

- **類型**： TDD Slice
- **介面／seam**： B1、D1／`POST /api/online/rooms/join`、`OnlineRoomStore.members`
- **意圖**： 防止最後一席重複分配
- **前置條件**： Fixture「已建房」。
- **輸入**： 合法小華與小美同時送各自 Op2 與 Op6，加同一房碼。重送獲勝方的原輸入一次，再由尚無席位者送 Op7。
- **觀測通道**： HTTP 回應及 `members(roomId)` 首讀。
- **預期輸出**： 恰一首次 201，另一 409 ROOM_FULL，成功方重送仍是原 201 和席位，最後 Op7 拒絕。
- **必須不變**： 小明席位保持原值。
- **預期 Red**： 兩個第三方請求均 201，或重播後席位不等於原回應。
- **需求依據**： FR-002、FR-016、US1-2

#### BE-04 兩人準備只開一局

- **類型**： TDD Slice
- **介面／seam**： B1、D2／`POST /api/online/rooms/{roomId}/ready`、`OnlineRoomStore.savedGame`
- **意圖**： 防止重複準備建立第二局
- **前置條件**： Fixture「等候雙席」。
- **輸入**： 雙方同時 Op3、Op4，並重送 Op4。兩個獨立執行分別固定小明、小華先手。另從等候雙席一人先送 Op3，於第二人送出前取樣。
- **觀測通道**： 各回應及 `savedGame(roomId)` 唯讀。
- **預期輸出**： 單席準備無棋局。雙席準備和重播只建立同一局，空盤、0 手、先手等於指定選項，重送回原收據。
- **必須不變**： 原房及原兩席位保持。
- **預期 Red**： 重送回不同 game ID，或第二次執行先手仍是小明。
- **需求依據**： FR-003、FR-016、US1-3

#### BE-05 落子只落最低空格

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.moves`
- **意圖**： 防止棋子落點不遵守重力
- **前置條件**： Fixture「空盤局」。
- **輸入**： 小明送 `{"operationId":"Op5", "gameId":"該局識別", "turnNumber":1, "columnNumber":1}`，小華送 `{"operationId":"Op6", "gameId":"該局識別", "turnNumber":2, "columnNumber":1}`。
- **觀測通道**： 每個命令回應及最後的 `moves(gameId)`。
- **預期輸出**： 首手欄 1 列 1 紅，第二手欄 1 列 2 黃，兩次成功均只增加一手並換手。
- **必須不變**： 其他欄仍空，棋局識別不變。
- **預期 Red**： 第二手落在欄 1 列 1。
- **需求依據**： FR-004、FR-005、US1-4

#### BE-06 四種連線都可終局

- **類型**： TDD Slice
- **介面／seam**： B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoom.play`
- **意圖**： 防止已達連四仍可行棋
- **前置條件**： Fixture「空盤局」及相同雙席的公開領域規則。
- **輸入**： 每組從新空盤交替落子。直向 1,2,1,2,1,2,1；橫向 1,1,2,2,3,3,4；斜向 1,2,2,3,7,3,3,4,7,4,6,4,4 與其欄鏡像 7,6,6,5,1,5,5,4,1,4,2,4,4。HTTP 至少執行直向。
- **觀測通道**： 最後回應或 `snapshot()` 實際狀態。
- **預期輸出**： 在最後一手才得到 connect_four，勝方小明，當前行棋欄位為空。
- **必須不變**： 最後一手以前的已確認棋子仍在原位。
- **預期 Red**： 斜線最後一手仍 in_progress。
- **需求依據**： FR-006、SC-001、US1-6

#### BE-07 滿盤且無連四判和局

- **類型**： TDD Slice
- **介面／seam**： B2／`OnlineRoom.play`、`snapshot`
- **意圖**： 防止最終一手誤判賽果
- **前置條件**： 環境「先手」；建立小明紅、小華黃的空盤公開領域物件。
- **輸入**： 兩席交替，依序落欄 2,4,2,2,2,2,2,4,6,3,4,1,5,4,3,6,6,3,7,1,7,5,1,1,1,5,3,7,4,1,6,5,3,3,5,5,7,6,6,7,7,4。
- **觀測通道**： 每次呼叫後的 `snapshot()`。
- **預期輸出**： 前 41 手均 in_progress。第 42 手 draw，勝方為空，無下一位。
- **必須不變**： 前 41 手確認的棋子仍在原位。
- **預期 Red**： 滿盤仍 in_progress
- **需求依據**： FR-006、US1-6

#### BE-08 第 42 手連四優先

- **類型**： TDD Slice
- **介面／seam**： B2／`OnlineRoom.play`、`snapshot`
- **意圖**： 防止最終一手誤判賽果
- **前置條件**： 環境「先手」；建立小明紅、小華黃的空盤公開領域物件。
- **輸入**： 兩席交替，依序落欄 2,1,5,1,2,6,5,3,3,2,5,7,7,5,3,1,6,4,2,5,5,6,1,2,1,4,7,4,4,3,2,6,6,6,4,3,4,3,7,7,7,1。
- **觀測通道**： 每次呼叫後的 `snapshot()`。
- **預期輸出**： 前 41 手均 in_progress。第 42 手 connect_four，勝方小華，無下一位。
- **必須不變**： 前 41 手確認的棋子仍在原位。
- **預期 Red**： 滿盤誤判 draw
- **需求依據**： FR-006、US1-6

#### BE-09 拒絕他方輪次

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**： 防止接受他方輪次的落子
- **前置條件**： Fixture「已走首手」。時鐘固定 T0。
- **輸入**： 小明送 `{"operationId":"Op20", "gameId":"該局識別", "turnNumber":2, "columnNumber":2}`。
- **觀測通道**： HTTP 回應；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 拒絕，code 為 WRONG_TURN。
- **必須不變**： 盤面、手數、結果與原最後在線時間逐項保持。
- **預期 Red**： 拒絕回應後卻讀到額外棋步。
- **需求依據**： FR-005、US1-5

#### BE-10 拒絕手數落後

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**： 防止接受手數落後的落子
- **前置條件**： Fixture「已走首手」。時鐘固定 T0。
- **輸入**： 小華送 `{"operationId":"Op20", "gameId":"該局識別", "turnNumber":1, "columnNumber":2}`。
- **觀測通道**： HTTP 回應；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 拒絕，code 為 STALE_TURN。
- **必須不變**： 盤面、手數、結果與原最後在線時間逐項保持。
- **預期 Red**： 拒絕回應後卻讀到額外棋步。
- **需求依據**： FR-005、US1-5

#### BE-11 拒絕欄已滿

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**： 防止接受欄已滿的落子
- **前置條件**： Fixture「空盤局」；雙方在欄 3 落完前六手。時鐘固定 T0。
- **輸入**： 小明送 `{"operationId":"Op20", "gameId":"該局識別", "turnNumber":7, "columnNumber":3}`。
- **觀測通道**： HTTP 回應；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 拒絕，code 為 COLUMN_FULL。
- **必須不變**： 盤面、手數、結果與原最後在線時間逐項保持。
- **預期 Red**： 拒絕回應後卻讀到額外棋步。
- **需求依據**： FR-005、US1-5

#### BE-12 拒絕欄越界

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**： 防止接受欄越界的落子
- **前置條件**： Fixture「已走首手」。時鐘固定 T0。
- **輸入**： 小華送 `{"operationId":"Op20", "gameId":"該局識別", "turnNumber":2, "columnNumber":8}`。
- **觀測通道**： HTTP 回應；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 拒絕，code 為 INVALID_COLUMN。
- **必須不變**： 盤面、手數、結果與原最後在線時間逐項保持。
- **預期 Red**： 拒絕回應後卻讀到額外棋步。
- **需求依據**： FR-005、US1-5

#### BE-13 拒絕賽果已定

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**： 防止接受賽果已定的落子
- **前置條件**： Fixture「直四終局」。時鐘固定 T0。
- **輸入**： 小華送 `{"operationId":"Op20", "gameId":"該局識別", "turnNumber":8, "columnNumber":2}`。
- **觀測通道**： HTTP 回應；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 拒絕，code 為 GAME_FINISHED。
- **必須不變**： 盤面、手數、結果與原最後在線時間逐項保持。
- **預期 Red**： 拒絕回應後卻讀到額外棋步。
- **需求依據**： FR-005、US1-5

#### BE-14 拒絕無原席位

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**： 防止接受無原席位的落子
- **前置條件**： Fixture「已走首手」。時鐘固定 T0。
- **輸入**： 小美送 `{"operationId":"Op20", "gameId":"該局識別", "turnNumber":2, "columnNumber":2}`。
- **觀測通道**： HTTP 回應；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 拒絕，code 為 ROOM_FORBIDDEN。
- **必須不變**： 盤面、手數、結果與原最後在線時間逐項保持。
- **預期 Red**： 拒絕回應後卻讀到額外棋步。
- **需求依據**： FR-016

#### BE-15 同手同時重送僅換手一次

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.moves`
- **意圖**： 防止同一操作的併發重送再落一顆
- **前置條件**： Fixture「空盤局」。
- **輸入**： 小明同時送兩份 `{"operationId":"Op21", "gameId":"該局識別", "turnNumber":1, "columnNumber":1}`。收到後使用同 Op21 但 columnNumber 2 再送。
- **觀測通道**： 兩個回應、原收據、HTTP room 及 `moves(gameId)` 首讀。
- **預期輸出**： 前兩份同原收據，恰一棋步，輪到小華且下一手是 2；變更輸入得到 409 OPERATION_CONFLICT。
- **必須不變**： 棋局識別、先手、兩席時間保持。
- **預期 Red**： 兩個同操作回應均成功，但持久棋步為兩顆。
- **需求依據**： FR-016、SC-003

#### BE-16 等候房離開後釋位

- **類型**： TDD Slice
- **介面／seam**： B3、D1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`、`OnlineRoomStore.members`
- **意圖**： 防止離座保留已準備狀態
- **前置條件**： Fixture「等候雙席」；小明 Op3 準備。
- **輸入**： 小華送 `{"operationId":"Op22"}` 並重送；唯讀讀取後，小美以 Op23 加入。
- **觀測通道**： 離房回應、離開後加入前的 `members`、加入回應。
- **預期輸出**： 小明仍在但 ready false；原重送收據且 room=null；小美取得空出的黃席。
- **必須不變**： 原房與小明席位不變。
- **預期 Red**： 離房成功且可補位，但首讀小明 ready 仍 true。
- **需求依據**： FR-007、FR-016、US1-7

#### BE-17 最後離開使房碼失效

- **類型**： TDD Slice
- **介面／seam**： B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**： 防止最後一名離開後舊碼仍可加入
- **前置條件**： Fixture「已建房」。
- **輸入**： 小明送 `{"operationId":"Op22"}`；小美以 Op23 輸入舊房碼，再以 Op24 輸入不存在的房碼 NOROOM404。
- **觀測通道**： 加入回應。
- **預期輸出**： 兩次都 404 ROOM_NOT_FOUND。
- **必須不變**： 無。輸入前沒有同房可比較的狀態。
- **預期 Red**： 舊碼加入得到 201。
- **需求依據**： FR-002、FR-007、US1-2、US1-7

#### FE-01 雙頁建房至七手直連四

- **類型**： Acceptance Journey
- **介面／seam**： F1、F2／模式、準備、棋盤
- **意圖**： 防止兩位朋友無法從建房走到同一終局
- **前置條件**： 環境「分頁」「先手」；兩頁都在模式選單。
- **輸入**：
  1. 小明點「線上雙人」，輸入「小明」，按「建立房間」。
  2. 小華點「線上雙人」，輸入「小華」和小明頁回傳房碼，按「加入房間」。
  3. 小明、小華分別按「準備」。
  4. 兩頁依序點欄 1、2、1、2、1、2，交替確認後才出下一手。每手記錄確認與對手顯示的時點。
  5. 小明按欄 1。
- **觀測通道**： 雙頁房碼、席位、已確認棋盤、手數、回合、欄可用性與單調時鐘。
- **預期輸出**：
  1. 小明取得房碼及紅席。
  2. 兩頁房碼相同，看到兩個暱稱與原紅黃席。
  3. 兩頁進入同一空盤，唯小明欄可用。
  4. 每手按重力落點，對手在確認後 2 秒內看到棋步和新回合。兩頁同盤同手數，只有應走者可操作。對手先看到新狀態時用零計。
  5. 兩頁皆顯示「小明獲勝」，已下 7 手，欄全停用。
- **必須不變**： 無。輸入前沒有同房可比較的狀態。
- **預期 Red**： 小明達成連四後，小華還可落子。
- **需求依據**： FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊回應不能倒退棋盤

- **類型**： TDD Slice
- **介面／seam**： F2／棋盤與公開同步回應
- **意圖**： 防止同房晚到回應回退盤面
- **前置條件**： Fixture「雙頁盤」，透過網路回應控制安排兩個同房可達快照。
- **輸入**： 延遲第 1 手回應；先交付第 2 手已確認黃棋在欄 2 底列、較高 revision，再交付較低 revision。
- **觀測通道**： 兩次回應各自到達後立即讀棋盤、手數與回合。
- **預期輸出**： 較新回應顯示兩手、輪到小明。較舊回應之後仍顯示兩手及同一回合。
- **必須不變**： 第二手首次可見後，其落點及回合不變。
- **預期 Red**： 舊回應後畫面重新顯示 1 手。
- **需求依據**： FR-004、US1-4

#### FE-03 同機雙人模式仍能輪替

- **類型**： TDD Slice
- **介面／seam**： F1／模式選單與棋盤
- **意圖**： 防止線上模式使同機模式失效
- **前置條件**： 環境「分頁」。
- **輸入**： 從「同機雙人」點欄 1、2。
- **觀測通道**： 本頁棋盤及紅黃輪替。
- **預期輸出**： 第一手紅、第二手黃，落底列。
- **必須不變**： 無。輸入前沒有同房可比較的狀態。
- **預期 Red**： 第二手未落黃棋。
- **需求依據**： FR-017、US1-8

#### FE-04 人機保有電腦回合

- **類型**： TDD Slice
- **介面／seam**： F1／模式選單與棋盤
- **意圖**： 防止人機模式停止電腦走棋
- **前置條件**： 環境「分頁」。
- **輸入**： 從「人機對戰」進入，點欄 1。
- **觀測通道**： 棋盤及玩家／電腦席位。
- **預期輸出**： 玩家有一棋，電腦回應恰一顆對色棋，走棋期間不接受玩家第二手。
- **必須不變**： 無。輸入前沒有同房可比較的狀態。
- **預期 Red**： 玩家落子後沒有電腦棋。
- **需求依據**： FR-017、US1-8

#### FE-05 線上棋盤配色與字體

- **類型**： TDD Slice
- **介面／seam**： F1、F2／線上棋盤計算樣式
- **意圖**： 防止線上模式使用非設計指定的棋盤樣式
- **前置條件**： Fixture「雙頁盤」。
- **輸入**： 小華於欄 2 落子，讀取雙方棋色及棋盤頁文字。
- **觀測通道**： 可見棋盤、可聚焦欄按鈕及計算樣式。
- **預期輸出**： 背景 #0B1630，棋為 #F76472、#FFD15C，字體由 system-ui、-apple-system、BlinkMacSystemFont、sans-serif 字族解析，欄可聚焦。
- **必須不變**： 小明原確認棋步保留。
- **預期 Red**： 黃棋的色值與 UI 規劃不同。
- **需求依據**： FR-018、US1-8

### US2 離線後在期限內續局

#### DB-03 同步才報到

- **類型**： TDD Slice
- **介面／seam**： B3、D3／`OnlineRoomStore.sync`、`members`
- **意圖**： 防止有效同步未更新該席最後在線
- **前置條件**： Fixture「Store 首手局」。
- **輸入**： 時鐘 T0+2 秒，小華以原 tokenHash 同步一次。
- **觀測通道**： 首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 小華 lastSeenAt=T0+2 秒，小明仍 T0。
- **必須不變**： 棋步、結果及兩席識別保持。
- **預期 Red**： 同步後小華最後在線仍 T0。
- **需求依據**： FR-010、FR-011

#### DB-04 play 由小華觸發時限

- **類型**： TDD Slice
- **介面／seam**： B2、D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**： 防止指定操作在跨到期門檻時漏存裁定
- **前置條件**： Fixture「期限對照 Store」；小華於 T0+26 秒報到；另一席不再報到。若需小明為當前者，T0 先由小華在欄 2 送第 2 手。準備報到後先唯讀確認棋局仍 in_progress，無 HTTP、排程或其他請求。
- **輸入**： 時鐘 T0+30 秒，由小華以 roomId、該席 tokenHash、Op50、相同請求摘要、gameId、目前手數 2 或 3（依角色）、欄 3、Instant T0+30 秒 只執行一次。
- **觀測通道**： 首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。 比較操作返回後第一次存取。
- **預期輸出**： 以原有狀態回絕落子，唯讀 first/turn 保持，`savedGame` 已提交 timeout，勝方為行棋者。
- **必須不變**： 棋步、盤面、原首手保持。除有效同步和合約允許的終局離座，其餘原有會員狀態與最後在線時間保持。
- **預期 Red**： 目標返回後第一次讀到 in_progress，必須再執行同步才出現 timeout。
- **需求依據**： FR-010、FR-016、US2-4

#### DB-05 play 由小明觸發時限

- **類型**： TDD Slice
- **介面／seam**： B2、D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**： 防止指定操作在跨到期門檻時漏存裁定
- **前置條件**： Fixture「期限對照 Store」；小明於 T0+26 秒報到；另一席不再報到。若需小明為當前者，T0 先由小華在欄 2 送第 2 手。準備報到後先唯讀確認棋局仍 in_progress，無 HTTP、排程或其他請求。
- **輸入**： 時鐘 T0+30 秒，由小明以 roomId、該席 tokenHash、Op50、相同請求摘要、gameId、目前手數 2 或 3（依角色）、欄 3、Instant T0+30 秒 只執行一次。
- **觀測通道**： 首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。 比較操作返回後第一次存取。
- **預期輸出**： 以原有狀態回絕落子，唯讀 first/turn 保持，`savedGame` 已提交 timeout，勝方為行棋者。
- **必須不變**： 棋步、盤面、原首手保持。除有效同步和合約允許的終局離座，其餘原有會員狀態與最後在線時間保持。
- **預期 Red**： 目標返回後第一次讀到 in_progress，必須再執行同步才出現 timeout。
- **需求依據**： FR-010、FR-016、US2-4

#### DB-06 leave 由小華觸發時限

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**： 防止指定操作在跨到期門檻時漏存裁定
- **前置條件**： Fixture「期限對照 Store」；小華於 T0+26 秒報到，小明不再報到。準備報到後先唯讀確認棋局仍 in_progress，無 HTTP、排程或其他請求。
- **輸入**： 時鐘 T0+30 秒，由小華以 roomId、該席 tokenHash、Op51、相同請求摘要、Clock T0+30 秒 只執行一次。
- **觀測通道**： 首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。 比較操作返回後第一次存取。
- **預期輸出**： 首次唯讀已提交 timeout，小華勝。已在線小華可以進行合約所述終局離開，已定勝方保持。
- **必須不變**： 棋步、盤面、原首手保持。除有效同步和合約允許的終局離座，其餘原有會員狀態與最後在線時間保持。
- **預期 Red**： 目標返回後第一次讀到 in_progress，必須再執行同步才出現 timeout。
- **需求依據**： FR-010、FR-016、US2-4

#### DB-07 leave 由小明觸發時限

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**： 防止指定操作在跨到期門檻時漏存裁定
- **前置條件**： Fixture「期限對照 Store」；小華於 T0+26 秒報到，小明不再報到。準備報到後先唯讀確認棋局仍 in_progress，無 HTTP、排程或其他請求。
- **輸入**： 時鐘 T0+30 秒，由小明以 roomId、該席 tokenHash、Op51、相同請求摘要、Clock T0+30 秒 只執行一次。
- **觀測通道**： 首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。 比較操作返回後第一次存取。
- **預期輸出**： 首次唯讀已提交 timeout，小華勝。到期小明無法離開以認輸或釋位。
- **必須不變**： 棋步、盤面、原首手保持。除有效同步和合約允許的終局離座，其餘原有會員狀態與最後在線時間保持。
- **預期 Red**： 目標返回後第一次讀到 in_progress，必須再執行同步才出現 timeout。
- **需求依據**： FR-010、FR-016、US2-4

#### DB-08 sync 由小華觸發時限

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**： 防止指定操作在跨到期門檻時漏存裁定
- **前置條件**： Fixture「期限對照 Store」；小華於 T0+26 秒報到，小明不再報到。準備報到後先唯讀確認棋局仍 in_progress，無 HTTP、排程或其他請求。
- **輸入**： 時鐘 T0+30 秒，由小華以 roomId、該席 tokenHash、Clock T0+30 秒 只執行一次。
- **觀測通道**： 首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。 比較操作返回後第一次存取。
- **預期輸出**： 同房已提交 timeout，小華勝；同步發起者若小明，lastSeenAt 仍 T0；同步發起者若小華，依其有效身分續期。
- **必須不變**： 棋步、盤面、原首手保持。除有效同步和合約允許的終局離座，其餘原有會員狀態與最後在線時間保持。
- **預期 Red**： 目標返回後第一次讀到 in_progress，必須再執行同步才出現 timeout。
- **需求依據**： FR-010、FR-016、US2-4

#### DB-09 sync 由小明觸發時限

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**： 防止指定操作在跨到期門檻時漏存裁定
- **前置條件**： Fixture「期限對照 Store」；小華於 T0+26 秒報到，小明不再報到。準備報到後先唯讀確認棋局仍 in_progress，無 HTTP、排程或其他請求。
- **輸入**： 時鐘 T0+30 秒，由小明以 roomId、該席 tokenHash、Clock T0+30 秒 只執行一次。
- **觀測通道**： 首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。 比較操作返回後第一次存取。
- **預期輸出**： 同房已提交 timeout，小華勝；同步發起者若小明，lastSeenAt 仍 T0；同步發起者若小華，依其有效身分續期。
- **必須不變**： 棋步、盤面、原首手保持。除有效同步和合約允許的終局離座，其餘原有會員狀態與最後在線時間保持。
- **預期 Red**： 目標返回後第一次讀到 in_progress，必須再執行同步才出現 timeout。
- **需求依據**： FR-010、FR-016、US2-4

#### DB-10 到期落子者不能因送棋續期

- **類型**： TDD Slice
- **介面／seam**： B2、D2、D3／`OnlineRoomStore.play`、`members`、`savedGame`
- **意圖**： 防止到期的當前玩家以落子取代續局
- **前置條件**： Fixture「期限對照 Store」；於 T0+26 秒只讓非當前的小明同步，當前的小華最後在線 T0。報到後唯讀確認未終局。
- **輸入**： 於 T0+30 秒以小華 tokenHash、Op52、摘要、該局、第 2 手、欄 2 呼叫 `play` 一次。
- **觀測通道**： 首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 原操作拒絕，第一次唯讀 timeout、小明勝，小華 lastSeenAt=T0。
- **必須不變**： 原位置、棋子、手數、先手和最新確認的玩家時間保持原值。
- **預期 Red**： 落子拒絕但保存的棋局仍 in_progress，或小華最後在線被更新。
- **需求依據**： FR-005、FR-010、US2-4

#### DB-11 暫離者的命令不算返回

- **類型**： TDD Slice
- **介面／seam**： B2、B3、D3／`OnlineRoomStore.play`、`leave`、`members`
- **意圖**： 防止未到期的暫離者以其他命令重設期限
- **前置條件**： Fixture「期限對照 Store」；T0+4 秒小明同步，T0+5 秒小華即為暫離。
- **輸入**： 兩個獨立房。T0+5 秒小華分別以 Op53 送第 2 手欄 2，及以 Op54 離開；保存原時間後才允許其他操作。
- **觀測通道**： 首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 小華落子受暫停規則拒絕；原席位認輸時小明勝。兩者均沒有小華報到。離席前有席位的落子案可直接讀小華仍 T0；離開後成員查詢排除小華。
- **必須不變**： 原確認首手保留；未離開的成員時間保持。
- **預期 Red**： 落子返回 GAME_PAUSED 後小華 lastSeenAt 卻變新。離座者時間的直接歸因見風險。
- **需求依據**： FR-008、FR-009、FR-010、US2-2

#### DB-12 定時評估保存雙方逾期

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`
- **意圖**： 防止無玩家請求時的期限評估漏存終局
- **前置條件**： Fixture「期限對照 Store」；雙席均未報到，T0+29.999999 秒唯讀仍無終局。
- **輸入**： T0+30 秒只呼叫 `assessRooms(Clock)`；返回後唯讀，T0+31 秒重複評估並再唯讀。
- **觀測通道**： 首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 第一次即 void，勝方空值；第二次同一裁定。
- **必須不變**： 原位置、棋子、手數、先手和最新確認的玩家時間保持原值。
- **預期 Red**： 第一次還是 in_progress，直到有玩家回來才 void。
- **需求依據**： FR-010、FR-016、US2-4

#### BE-18 有效同步保留首手

- **類型**： TDD Slice
- **介面／seam**： B3、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.members`
- **意圖**： 防止有權同步未回傳已確認棋步
- **前置條件**： Fixture「已走首手」。
- **輸入**： T0+2 秒小華以原 Bearer 同步。
- **觀測通道**： HTTP 回應；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 200，原座位及棋局，恰好一手，輪到小華，lastSeenAt=T0+2 秒。
- **必須不變**： 原棋步、小明最後在線時間不變。
- **預期 Red**： 回應已回原席，但回傳空盤。
- **需求依據**： FR-011、FR-015

#### BE-19 行棋中主動離開認輸

- **類型**： TDD Slice
- **介面／seam**： B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**： 防止已認輸的終局未保存
- **前置條件**： Fixture「已走首手」；時鐘 T0，兩席在線。
- **輸入**： 小華送 `{"operationId":"Op55"}`，首讀後重送同一原命令。
- **觀測通道**： 第一次 HTTP 回應；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。 重送回應。
- **預期輸出**： 200，保存 resignation、小明勝；重送返回原收據且沒有快照。
- **必須不變**： 盤面及已確認手數不變。
- **預期 Red**： 離開回 200 但首次唯讀沒有 resignation。
- **需求依據**： FR-008、FR-016、US2-1

#### BE-20 等於五秒暫停落子

- **類型**： TDD Slice
- **介面／seam**： B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止暫離達 5 秒仍可行棋
- **前置條件**： Fixture「期限對照 HTTP」。三個房間分別測 T0+4.999999、+5、+5.000001 秒；由非當前小明停同步，小華於 T0+4 秒同步。
- **輸入**： 各門檻只由小華向欄 2 送第 2 手 Op56，首讀後由小華同步取狀態。
- **觀測通道**： 落子回應；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。 首讀後的 sync 回應。
- **預期輸出**： 低於 5 秒落子確認；其餘 409 GAME_PAUSED、保留首手，之後同步顯示 paused。
- **必須不變**： 已持久首手及小明最後在線不變。
- **預期 Red**： 等於 5 秒的落子回 200 並已新增第二手。
- **需求依據**： FR-005、FR-009、US2-2

#### BE-21 重啟後原席在期限內恢復

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`
- **意圖**： 防止重啟使原席位或最後盤面遺失
- **前置條件**： Fixture「期限對照 HTTP」；小明在 T0+26 秒同步。
- **輸入**： 保留資料庫，停止並重新啟動 HTTP。T0+29.999999 秒以小華 Bearer 同步；再用小美 Bearer 嘗試同步該房，並以房碼加入。
- **觀測通道**： 重啟後第一次 `savedGame`、原席與第三方回應。
- **預期輸出**： 小華 200、原房、原黃席、同 game ID，盤面一手、輪小華。小美無法同步或用房碼取原席位。
- **必須不變**： 初始已確認紅棋、先手維持相同。
- **預期 Red**： 重啟後小華失去原席，或取回空棋盤。
- **需求依據**： FR-011、FR-015、US2-3

#### BE-22 暫離對手在自身期限內返回才獲勝

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止仍離線且未到期的對手過早獲勝
- **前置條件**： Fixture「期限對照 HTTP」；小華 T0+4 秒同步，小明停在 T0。
- **輸入**： T0+30 秒先由小明同步；第一次取證之後 T0+31 秒由小華以原身分同步。
- **觀測通道**： 第一次回應；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。 再讀小華回應與保存結果。
- **預期輸出**： 第一回應 paused，仍無勝方、小明時間 T0。第二回應 timeout、小華獲勝並保存。
- **必須不變**： 原盤、手數及小明最後在線不變。
- **預期 Red**： 小華尚未返回時已確定自己獲勝。
- **需求依據**： FR-010、US2-4

#### BE-23 已到期落子者仍按時限裁定

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止時間門檻對原角色的操作處理不一致
- **前置條件**： Fixture「期限對照 HTTP」；只有小明在 T0+26 秒同步。T0+30 秒前首讀未終局，沒有瀏覽器或其他用戶請求。
- **輸入**： T0+30 秒由小華送 `{"operationId":"Op58", "gameId":"該局識別", "turnNumber":2, "columnNumber":2}`。
- **觀測通道**： HTTP 回應後立即讀取。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 403 RECONNECT_EXPIRED，timeout、小明勝。
- **必須不變**： 原棋步、手數保留；非同步不得報到。
- **預期 Red**： 出現未預期的落子、錯誤勝方、到期者被刷新時間，或返回後仍無裁定。
- **需求依據**： FR-010、FR-016、US2-4

#### BE-24 仍在線落子者仍按時限裁定

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**： 防止時間門檻對原角色的操作處理不一致
- **前置條件**： Fixture「期限對照 HTTP」；只有小華在 T0+26 秒同步。T0+30 秒前首讀未終局，沒有瀏覽器或其他用戶請求。
- **輸入**： T0+30 秒由小華送 `{"operationId":"Op58", "gameId":"該局識別", "turnNumber":2, "columnNumber":2}`。
- **觀測通道**： HTTP 回應後立即讀取。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 409 GAME_FINISHED，timeout、小華勝。
- **必須不變**： 原棋步、手數保留；非同步不得報到。
- **預期 Red**： 出現未預期的落子、錯誤勝方、到期者被刷新時間，或返回後仍無裁定。
- **需求依據**： FR-010、FR-016、US2-4

#### BE-25 已到期離開者仍按時限裁定

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**： 防止時間門檻對原角色的操作處理不一致
- **前置條件**： Fixture「期限對照 HTTP」；只有小華在 T0+26 秒同步。T0+30 秒前首讀未終局，沒有瀏覽器或其他用戶請求。
- **輸入**： T0+30 秒由小明送 `{"operationId":"Op59"}`。
- **觀測通道**： HTTP 回應後立即讀取。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 403 RECONNECT_EXPIRED，timeout、小華勝。
- **必須不變**： 原棋步、手數保留；非同步不得報到。
- **預期 Red**： 出現未預期的落子、錯誤勝方、到期者被刷新時間，或返回後仍無裁定。
- **需求依據**： FR-010、FR-016、US2-4

#### BE-26 仍在線離開者仍按時限裁定

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**： 防止時間門檻對原角色的操作處理不一致
- **前置條件**： Fixture「期限對照 HTTP」；只有小華在 T0+26 秒同步。T0+30 秒前首讀未終局，沒有瀏覽器或其他用戶請求。
- **輸入**： T0+30 秒由小華送 `{"operationId":"Op59"}`。
- **觀測通道**： HTTP 回應後立即讀取。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 依終局離開處理，保存 timeout、小華勝。
- **必須不變**： 原棋步、手數保留；非同步不得報到。
- **預期 Red**： 出現未預期的落子、錯誤勝方、到期者被刷新時間，或返回後仍無裁定。
- **需求依據**： FR-010、FR-016、US2-4

#### BE-27 已到期同步者仍按時限裁定

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止時間門檻對原角色的操作處理不一致
- **前置條件**： Fixture「期限對照 HTTP」；只有小華在 T0+26 秒同步。T0+30 秒前首讀未終局，沒有瀏覽器或其他用戶請求。
- **輸入**： T0+30 秒由小明送 無 body。
- **觀測通道**： HTTP 回應後立即讀取。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 200，timeout、小華勝，且小明不續期。
- **必須不變**： 原棋步、手數保留；非同步不得報到。
- **預期 Red**： 出現未預期的落子、錯誤勝方、到期者被刷新時間，或返回後仍無裁定。
- **需求依據**： FR-010、FR-016、US2-4

#### BE-28 仍在線同步者仍按時限裁定

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止時間門檻對原角色的操作處理不一致
- **前置條件**： Fixture「期限對照 HTTP」；只有小華在 T0+26 秒同步。T0+30 秒前首讀未終局，沒有瀏覽器或其他用戶請求。
- **輸入**： T0+30 秒由小華送 無 body。
- **觀測通道**： HTTP 回應後立即讀取。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 200，timeout、小華勝。
- **必須不變**： 原棋步、手數保留；非同步不得報到。
- **預期 Red**： 出現未預期的落子、錯誤勝方、到期者被刷新時間，或返回後仍無裁定。
- **需求依據**： FR-010、FR-016、US2-4

#### BE-29 逾期終局可重啟讀回

- **類型**： TDD Slice
- **介面／seam**： B3、D2／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`
- **意圖**： 防止既定作廢被後到同步重寫
- **前置條件**： Fixture「期限對照 HTTP」；雙席 T0 後都不報到。
- **輸入**： 到 T0+30 秒小明 sync 後唯讀；保留資料庫且重啟 HTTP，在 T0+30.000001 秒小華同步。
- **觀測通道**： 兩次 HTTP 回應；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 兩次皆 void，勝方空值。小華仍是原席，不能續期。
- **必須不變**： 結果確定後盤面、手數、勝方及最後在線時間不變。
- **預期 Red**： 小華重啟後得到 playing，或自己獲勝。
- **需求依據**： FR-010、FR-011、FR-015、US2-4

#### FE-06 一手棋局離線後返回及裁定

- **類型**： Acceptance Journey
- **介面／seam**： F3、F2／等待重連、刷新與結果
- **意圖**： 防止原頁跌出同一棋局
- **前置條件**： Fixture「雙頁盤」。依兩個獨立房間覆蓋恢復與逾時。
- **輸入**：
  1. 隔離小華的分頁請求。小明繼續同步，使小華在 T0+5 秒暫離。
  2. 恢復房：T0+29 秒讓原小華頁面恢復網路後刷新。
  3. 逾時房：小明繼續按同步節奏保持在線，讓小華在 T0+30 秒到期。
  4. 逾時房：T0+31 秒恢復小華原分頁網路後刷新。
- **觀測通道**： 雙頁文字、座位、棋子、手數、回合及欄是否可用。
- **預期輸出**：
  1. 小明見「等待重連」，首手保留且落子鎖住。
  2. 恢復房雙方回到原房、原紅黃席，棋盤一手，輪小華並重新可落子。
  3. 逾時房小明看自己獲勝，顯示重連逾時與鎖盤。
  4. 小華看到同一判決，以原時間到期且沒有續局。
- **必須不變**： 原房、原已確認首手及手數保留。
- **預期 Red**： 原小華頁面回到另一局，或逾期後能繼續走棋。
- **需求依據**： FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-07 確認離開顯示認輸

- **類型**： TDD Slice
- **介面／seam**： F3／離開確認與終局
- **意圖**： 防止對手看不到主動認輸
- **前置條件**： Fixture「雙頁盤」。
- **輸入**： 小華點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**： 小明頁的終局及欄。
- **預期輸出**： 顯示「小明獲勝。小華已認輸」，欄停用。
- **必須不變**： 小明已確認的原棋步不變。
- **預期 Red**： 小明頁仍顯示進行中。
- **需求依據**： FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-30 兩位玩家共用房內順序

- **類型**： TDD Slice
- **介面／seam**： B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止兩個原席位讀到不一致的訊息順序
- **前置條件**： Fixture「已走首手」。
- **輸入**： 小明送 `{"operationId":"Op30", "messageText":"將軍"}`；小華送 `{"operationId":"Op31", "messageText":"好"}`，兩人各 GET，真服務保留同庫重啟後以兩原憑證再 GET。
- **觀測通道**： 命令收據；B4 GET；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 兩則序號依序 1、2，原小明與小華及原文字全部相同，重啟後仍等於原序列。
- **必須不變**： 同房棋盤、手數與輪次保持。
- **預期 Red**： 其中一位讀到相反的訊息次序，或重啟後遺失其中一則。
- **需求依據**： FR-012、FR-015、US3-1

#### BE-31 房外訪客無法讀取

- **類型**： TDD Slice
- **介面／seam**： B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止第三人讀到房內訊息
- **前置條件**： Fixture「已有訊息」。
- **輸入**： 小美以外部 Bearer 用已知房碼嘗試加入已開局房，再對該房 roomId 發 GET。
- **觀測通道**： 外部回應；小明 GET。
- **預期輸出**： 小美 GET 403 ROOM_FORBIDDEN；回應不含原訊息。
- **必須不變**： 小明仍讀到恰一則「將軍」。
- **預期 Red**： 小美得到 200 及原訊息。
- **需求依據**： FR-013、SC-005、US3-2

#### BE-32 房外訪客不能新增訊息

- **類型**： TDD Slice
- **介面／seam**： B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止無席位者可送訊息
- **前置條件**： Fixture「已有訊息」。
- **輸入**： 小美送 `{"operationId":"Op32", "messageText":"加入"}`。
- **觀測通道**： 小美 HTTP 回應；原小明 GET。
- **預期輸出**： 403 ROOM_FORBIDDEN，無新增訊息。
- **必須不變**： 原序號、暱稱及文字保留。
- **預期 Red**： 回應說拒絕，但小明讀到了小美的訊息。
- **需求依據**： FR-013、FR-016、US3-2

#### BE-33 拒絕空白訊息

- **類型**： TDD Slice
- **介面／seam**： B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止保存純空白訊息
- **前置條件**： Fixture「已有訊息」。
- **輸入**： 小明送 `{"operationId":"Op33", "messageText":"  "}`。
- **觀測通道**： HTTP 回應，立即 GET。
- **預期輸出**： 400 MESSAGE_BLANK。
- **必須不變**： 原本一筆訊息和序號保留。
- **預期 Red**： 回 400 但 GET 多出一筆空白。
- **需求依據**： FR-013、US3-2

#### BE-34 以 Unicode 碼位判斷上限

- **類型**： TDD Slice
- **介面／seam**： B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止錯算 100 碼位的長度
- **前置條件**： Fixture「已有訊息」。
- **輸入**： 各從獨立房由小明 Op34 分別送 99、100、101 個 Unicode 碼位 U+1F600。
- **觀測通道**： HTTP 回應與 GET。
- **預期輸出**： 99 與 100 碼位皆 200、各新增恰一則。101 得 400 MESSAGE_TOO_LONG，沒有新增。
- **必須不變**： 原訊息仍為序號 1，內容及發訊者不變。
- **預期 Red**： 100 個 U+1F600 被視為 200 字拒絕。
- **需求依據**： FR-013、US3-2

#### BE-35 重送訊息回原序號

- **類型**： TDD Slice
- **介面／seam**： B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止同一訊息重送後重複新增
- **前置條件**： Fixture「已有訊息」。
- **輸入**： 小華同時送兩次 `{"operationId":"Op36", "messageText":"下一局"}`，其中一回應視為遺失，再以同 Op36 送一次。
- **觀測通道**： 收到的收據及小明 GET。
- **預期輸出**： 相同收據，message 序號均 2，GET 恰兩則。
- **必須不變**： 先前序號 1 保持原文及暱稱。
- **預期 Red**： 收據相同但 GET 多一則「下一局」。
- **需求依據**： FR-012、FR-016

#### BE-36 已到期發訊者維持到期規則

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止訊息將發訊者當成已報到並影響到期裁定
- **前置條件**： Fixture「已有訊息」；小明在 T0+26 秒同步，另一席自 T0 未同步，沒有其他用戶請求。
- **輸入**： T0+30 秒由小華以原 Bearer 送 `{"operationId":"Op37", "messageText":"到期邊界"}`。
- **觀測通道**： 回應後第一時間讀取。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。 之後由可讀訊息的原席送 B4 GET。
- **預期輸出**： 403 RECONNECT_EXPIRED，無新增訊息，timeout、小明勝。
- **必須不變**： 原訊息序列首筆、盤面、已確認手數及兩席最後在線時間保持。
- **預期 Red**： 訊息回應看似正常，但更新小華最後在線時間，或首次保存狀態缺少應有 timeout。
- **需求依據**： FR-010、FR-012、FR-015、FR-016

#### BE-37 仍在線發訊者維持到期規則

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止訊息將發訊者當成已報到並影響到期裁定
- **前置條件**： Fixture「已有訊息」；小華在 T0+26 秒同步，另一席自 T0 未同步，沒有其他用戶請求。
- **輸入**： T0+30 秒由小華以原 Bearer 送 `{"operationId":"Op37", "messageText":"到期邊界"}`。
- **觀測通道**： 回應後第一時間讀取。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。 之後由可讀訊息的原席送 B4 GET。
- **預期輸出**： 對已終局房可合法送一則，timeout、小華勝。
- **必須不變**： 原訊息序列首筆、盤面、已確認手數及兩席最後在線時間保持。
- **預期 Red**： 訊息回應看似正常，但更新小華最後在線時間，或首次保存狀態缺少應有 timeout。
- **需求依據**： FR-010、FR-012、FR-015、FR-016

#### BE-38 尚可返回發訊者維持到期規則

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止訊息將發訊者當成已報到並影響到期裁定
- **前置條件**： Fixture「已有訊息」；小華在 T0+4 秒同步，另一席自 T0 未同步，沒有其他用戶請求。
- **輸入**： T0+30 秒由小華以原 Bearer 送 `{"operationId":"Op37", "messageText":"到期邊界"}`。
- **觀測通道**： 回應後第一時間讀取。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。 之後由可讀訊息的原席送 B4 GET。
- **預期輸出**： 兩席最後在線小明 T0、小華 T0+4 秒。維持等待且該訊息不使小華在線；若操作按仍有效會籍成功，GET 只新增該一則。
- **必須不變**： 原訊息序列首筆、盤面、已確認手數及兩席最後在線時間保持。
- **預期 Red**： 訊息回應看似正常，但更新小華最後在線時間，或首次保存狀態缺少應有 timeout。
- **需求依據**： FR-010、FR-012、FR-015、FR-016

#### BE-39 取訊息不構成原席報到

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3／`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members`
- **意圖**： 防止純讀取刷新重連期限
- **前置條件**： Fixture「已有訊息」；隔離其他玩家請求。
- **輸入**： T0+4 秒小華 GET，T0+4.5 秒再 GET。
- **觀測通道**： 兩次 GET 回應；首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀，並以 `members(roomId)` 讀最後在線。
- **預期輸出**： 兩次 200 且原訊息相同。
- **必須不變**： 兩席 lastSeenAt 都是 T0，原棋步及結果不變。
- **預期 Red**： GET 回應原文，但小華 lastSeenAt 變為 T0+4.5 秒。
- **需求依據**： FR-010、FR-012、FR-015

#### FE-08 聊天室雙頁與房外訪客

- **類型**： Acceptance Journey
- **介面／seam**： F4、F3／聊天清單及原頁重整
- **意圖**： 防止原分頁刷新後訊息順序消失
- **前置條件**： Fixture「雙頁盤」；小美使用第三獨立分頁。
- **輸入**：
  1. 小明輸入「將軍」並傳送。
  2. 小華輸入「<b>輪到你</b>」並傳送。
  3. 小華原分頁重整，再看聊天。
  4. 小美以房碼嘗試進入已開局房並讀取聊天。
- **觀測通道**： 兩頁聊天、原席位、盤面、手數、回合，第三方可見訊息數。
- **預期輸出**：
  1. 雙方顯示小明「將軍」。
  2. 兩頁依序顯示兩則，第二則暱稱是小華、字元完整含尖括號且不成為格式標記。
  3. 小華仍在原黃席，順序、暱稱與內容保持。
  4. 小美看到 0 則該房訊息。
- **必須不變**： 原盤面、手數及輪次保持。
- **預期 Red**： 小華重整後看不到第一則，或第二則的尖括號消失。
- **需求依據**： FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-09 聊天拒絕保留草稿

- **類型**： TDD Slice
- **介面／seam**： F4／聊天輸入及錯誤提示
- **意圖**： 防止聊天拒絕時清除使用者草稿
- **前置條件**： Fixture「雙頁盤」。
- **輸入**： 小明送出兩個空格。
- **觀測通道**： 聊天欄下方提示、草稿及小華頁清單。
- **預期輸出**： 顯示「請輸入訊息」，草稿保留兩個空格。
- **必須不變**： 兩頁原空清單維持。
- **預期 Red**： 顯示提示但草稿被清除。
- **需求依據**： FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機兩個連線前景頁，對手在確認後 2 秒內看到該手與新回合 | Acceptance Journey | FE-01 | 每一非終局確認手個別斷言，規格未要求統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-03、BE-17 |
| FR-003 | US1 | BE-04、FE-01 |
| FR-004 | US1 | BE-05、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-02、BE-05、BE-09、BE-10、BE-11、BE-12、BE-13、FE-01、DB-10、BE-20 |
| FR-006 | US1 | BE-06、BE-07、BE-08、FE-01 |
| FR-007 | US1 | BE-16、BE-17 |
| FR-008 | US2 | DB-11、BE-19、FE-07 |
| FR-009 | US2 | DB-11、BE-20、FE-06 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、FE-06、BE-36、BE-37、BE-38、BE-39 |
| FR-011 | US2、US3 | DB-03、BE-18、BE-21、BE-29、FE-06、FE-08 |
| FR-012 | US3 | BE-30、BE-35、BE-36、BE-37、BE-38、BE-39、FE-08 |
| FR-013 | US3 | BE-31、BE-32、BE-33、BE-34、FE-08、FE-09 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-18、BE-21、BE-29、FE-06、BE-30、BE-36、BE-37、BE-38、BE-39、FE-08 |
| FR-016 | US1、US2、US3 | BE-03、BE-04、BE-14、BE-15、BE-16、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-12、BE-19、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-32、BE-35、BE-36、BE-37、BE-38 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | BE-06、FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-15 |
| SC-004 | US2、US3 | FE-06、FE-08 |
| SC-005 | US3 | BE-31、FE-08 |

- FR-016 和 SC-003 的提交歸因在 HTTP／Store 驗證。畫面只能讀到接受後的棋盤，無法查核交易、收據及拒絕分支。
- FR-017、FR-018、NFR-001、SC-002 是模式操作、樣式和跨頁實際呈現，後端只能提供資料，無法驗證頁面效果。
- FR-005 錯誤玩家、手數、滿欄、越界及終局後由後端各案測試，畫面保持不能落子的控制行為。FR-010 的精確門檻與交易在後端，兩頁獨立驗證過程與結果顯示。

## 風險與未涵蓋

- HTTP 採 online profile 時參考排程會週期執行。載入的研究與程式摘錄沒有可證明暫停排程的入口、每次評估完成標記或寫入者證據。在推進 Clock 後，排程可能先保存裁定，包含 HTTP 版落子、同步、離開與聊天的全部角色。HTTP 案可驗證授權、回應、首次唯讀已保存值及沒有額外棋步或延長期限；不能單獨證明該 HTTP 呼叫是首次寫入者。獨立 Store 案只補證 play、leave、sync 的同角色時限與保存。訊息的較小等價公開命令未有宣告，保留 B4 HTTP 保護，不能宣稱訊息操作本身在排程之前保存裁定。
- Store 讀取能觀察成員時間、終局及棋步。缺少房狀態唯讀讀取，無法以 savedGame 獨立證明等待狀態由哪個操作保存；HTTP 的 paused 回應和後續裁定只保護可見行為。離座後 members 排除原席，缺少同一公開邊界讀離座者原 lastSeenAt，以期限不被離開重設的完整判定仍有此缺口。
- Store 獨立呼叫沒有驗證產線排程註冊。參考的定時器僅證明宣告，沒有隔離應用可執行接線。正常雙頁與 HTTP 整合涵蓋使用者看見的逾時結果，但這些案例無法區分由排程或同步完成。若要證明排程接線，需在可執行服務另有公開排程完成或寫入者觀測。
- 已有公開 Store 調用和 REST 合約可證明已確認結果、同請求重試及可見後果。寫入中途斷線的精準注入與交易中途公開事件未見於來源，尚不能斷言任意失敗點的原子性。非本機網路、背景分頁、先手統計分布及既有人機策略細節超出已有證據。
- 測試目前為規劃。來源未提供可執行應用。檢查程式只核對格式、案例順序與需求引用，不能證明 MySQL、瀏覽器或競態行為。
