# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[spec.md](spec.md)、[plan.md](plan.md)、[techstack.md](techstack.md)、[research.md](research.md)、[openapi.yaml](contracts/openapi.yaml)、[data-model.dbml](data/data-model.dbml)、[UI 規劃](ui/plan.md)。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單。依規格 Out of Scope，本版無對應交付。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立可使用的房間、原席與棋局 |
| 2 | US2 離線後在期限內續局 | US1 | 使用已有落子的有效棋局及原席 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 使用已驗證的房內身分、棋局、逾時與返回行為來驗證聊天 |

- 開局與原席先完成，再驗證期限與恢復，最後驗證續局中的訊息。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5，§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3 O2、§4–5 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml 的 createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml 的 playMove、GameSnapshot | US1 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml 的 syncRoom、leaveRoom、RoomSnapshot | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml 的 sendMessage、listMessages、Message | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml 的 d1_room_membership | US1–US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml 的 d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml 的 d3_presence | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml 的 d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | 公開資料存取整合、實際 HTTP 與 MySQL 8.4；JUnit 5、Spring Boot Test、Testcontainers | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium 經 Vite、真後端與隔離 MySQL | `npm --prefix connect-four/frontend run test:e2e` |

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| 公開邊界 | 介面 | 可發現 | 無法單獨發現 |
| --- | --- | --- | --- |
| 模式選單、入房與準備畫面 | F1 | 入口、房碼、席位、提示錯誤 | 資料提交或收據去重錯誤 |
| 棋盤、欄控制、晚到同步畫面 | F2 | 實際盤色、落點、回合、舊版本回退、2 秒門檻 | 誰保存資料庫終局 |
| 離開確認、原頁重整、斷線畫面 | F3 | 暫停、原席及結果顯示錯誤 | 命令與背景裁定的持久化歸因 |
| 聊天輸入與清單 | F4 | 純文字呈現、順序與錯誤提示 | 唯一收據及提交原子性 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、重送、準備與空盤 | 畫面同步 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 授權、輪替、棋局規則、操作重送 | 瀏覽器可操作性及不受控排程中的寫入者 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 原席、離開、續局與裁定的 API 接線 | sync 會續期或補裁定，不能充當裁定歸因的唯讀檢查 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 讀寫權、文字、訊息順序、重啟回讀 | 瀏覽器文字節點、聊天命令和排程誰先裁定 |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`members` | D1 | 寫入後原席、準備與提交收據 | Bearer 解析及 HTTP 錯誤映射 |
| `OnlineRoomStore.play`、`leave`、`moves`、`savedGame` | D2 | 已確認棋步、唯一終局及指定命令保存 | HTTP 接線與瀏覽器提示 |
| `OnlineRoomStore.sync`、`assessRooms`、`members` | D3 | 到期邊界、原時間是否變更、定時評估交易 | 實際排程啟用與觸發時點 |

HTTP 與畫面按合約待建，最早於各自首案可用。Store 依 [research.md §3–4](research.md) 與本地宣告待建。唯讀證據限 `members`、`moves`、`savedGame` 的 SELECT 摘錄及合約的 GET messages。聊天未見獨立公開資料存取函式，D4 使用 HTTP 加重啟回讀。服務 API（帶 authorization）保留原角色，現有環境沒有證明可把服務單獨啟動並停用排程。Store 的 tokenHash 可保留原席查核，直接建構可排除 HTTP 輪詢與排程，但服務的授權與錯誤映射由 HTTP 案例保護。OnlineRoom 的 play、resign、evaluate、checkIn、finish 可算出記憶體結果，欠缺同交易及原身分持久化。createRoom、addMember、createGame、addMove 可以寫入個別效果，欠缺目標命令的收據、資格與轉換條件，故不用於替代該命令。

## 測試資料與環境

### 環境

- **資料庫**：每案例前建立乾淨的 MySQL 8.4 `connect_four_test` 並跑 Flyway。只有重啟案例的兩次服務啟動共用同一資料庫。來源為 research.md §3–4 的參考環境。
- **時間**：後端時鐘從 `T0 = 2026-12-13T00:00:00Z` 起，依案例推進，未指定則固定 T0。5 秒與 30 秒都含等於，以微秒驗算。US1 雙頁計時用共用單調時基、前景且無額外網路延遲的本機測試環境。
- **先手**：指定小明先手，另做小華先手案。瀏覽器 8194／5194 與隔離 MySQL，兩席用獨立頁面及各自憑證，重整保留原頁身分。
- **獨立 Store**：資料庫遷移完成後停止 HTTP context，再以 `OnlineRoomStore(Connections)` 連原隔離 MySQL。只由當案直接呼叫公開操作，直到首次唯讀觀測完成。research.md §3–4 與 OnlineTestEnvironment 證實容器和 HTTP context 生命週期分開，參考排程隨 online context 啟用。HTTP 案例仍使用正常接線。
- **請求資料**：小明、小華、小美各自生成不透明憑證。每個首次命令用獨立有效 UUID，記成 O1、O2 等。重送複用原憑證、UUID、路徑和內容。房碼、房間 ID、席位 ID、棋局 ID 一律取建房、入房、開局回應。Store 測試以各玩家憑證的對應雜湊及請求標準化雜湊呼叫。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 小明房 | 小明、房碼 SROOM1、一席 | 在獨立 Store 以小明身分呼叫 registerRoom，暱稱小明、房碼 SROOM1、操作 O1、T0 | US1 DB-01 之後 |
| Store 空盤 | 小明先手、小華後手、兩席在線 T0 | Store 小明房以小華身分呼叫 joinRoom（SROOM1、小華、O2、T0），兩席以 ready（O3、O4、T0）開局 | US1 DB-02 之後 |
| Store 一手盤 | 棋步恰好是第 1 手第 1 欄，下一手小華 | Store 空盤以小明呼叫 play（開局 ID、第 1 手、第 1 欄、O5、T0） | US1 DB-03 之後 |
| Store 錯開在線 | 一手盤，小華最後在線 T0+28 秒，小明 T0，仍未裁定 | Store 一手盤，小華於 T0+28 秒以原席呼叫 sync，再停在該時間 | US2 DB-04 之後 |
| API 小明房 | 小明等候、系統回傳房碼 | 小明 POST /api/online/rooms，`{"operationId":"O1","nickname":"小明"}` | US1 BE-01 之後 |
| API 雙席 | 小明、小華都未準備 | API 小明房；小華 POST /api/online/rooms/join，`{"operationId":"O2","code":"建房房碼","nickname":"小華"}` | US1 BE-02 之後 |
| API 空盤 | 6×7 空盤，小明先手 | API 雙席；小明、小華依序 POST ready，body 為 O3、O4 的 operationId | US1 BE-06 之後 |
| API 一手盤 | 小明已下第 1 手第 1 欄，小華下一手 | API 空盤；小明以 O5 POST moves，開局 ID、turnNumber 1、columnNumber 1 | US1 BE-07 之後 |
| API 小明勝盤 | 7 手直連四 | API 空盤；兩席依序 POST moves 欄序 `1,2,1,2,1,2,1`，手數 1–7、操作各異 | US1 BE-10 之後 |
| 雙頁空盤 | 小明、小華進同房且雙方已準備，小明先手 | 小明選「線上雙人」、輸入「小明」後按「建立房間」；小華輸入回傳房碼和「小華」後按「加入房間」；兩人點「準備」 | US1 FE-01 之後 |
| API 一條訊息 | 一手盤，清單只有小明「你好」 | API 一手盤，小明用新操作 POST messages，messageText 為「你好」 | US3 BE-46 之後 |

**驗算**：棋盤列從底方編號。欄序 `1,2,1,2,1,2,1` 的末手在第 1 欄第 4 列。欄序 `3,3,3,3,3,3` 無連四，該欄已滿。T0+29.999999 秒仍可續，T0+30 秒到期。100 個「😀」是 100 個碼位。資料庫競賽以兩個獨立交易在發送前同步起跑，裁決依各回應和已存結果推定，並不指定先取得鎖的玩家。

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

- 等於、仍為、欄位後接值表示對明列的值做精確比對。棋盤的位置用欄、由底起的列及棋色比對。未列欄位不比。
- 恰好、只有、空表示完整集合與筆數都符合；同序要求逐項同位置等值，保留原盤指 42 格逐格相同。
- 顯示與停用以可見文字及實際控制狀態判定。整份回應無訊息指沒有房內的訊息項目或已知內容。2 秒內指時間差 ≤ 2.000 秒。
- 下文把命令簡記成 POST rooms、join、ready、moves、sync、leave、messages 與 GET messages，路徑對應 Seams。moves 的參數順序是 operationId、gameId、turnNumber、columnNumber。ready 與 leave 的 body 只含 operationId；messages 的欄位是 operationId 和 messageText。

### US1 與朋友從建房玩到終局

- **Independent Test**：FE-01。

#### DB-01 建房提交原席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止確認建房卻未保存原席
- **前置條件**：環境段「獨立 Store」、「時間」
- **輸入**：小明以 registerRoom（SROOM1、小明、原憑證雜湊、O1、T0）建房
- **觀測通道**：命令回傳及以回傳房間 ID 呼叫 members
- **預期輸出**：回傳房碼 SROOM1；members 恰好一席，ID 與回傳原席相同、暱稱小明
- **必須不變**：無，原先無房
- **預期 Red**：命令已回傳原席，members 為空
- **需求依據**：FR-001、FR-015

#### DB-02 雙席準備只保存一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.joinRoom、ready、savedGame
- **意圖**：防止重送第二次準備改建棋局
- **前置條件**：Fixture「Store 小明房」
- **輸入**：小華 joinRoom（SROOM1、小華、O2、T0）；小明 ready（O3、T0，小明先手來源）；小華 ready（O4、T0，同先手來源）後重送 O4
- **觀測通道**：兩份 O4 回傳，立即 savedGame，不呼叫 sync
- **預期輸出**：O4 回傳同一棋局 ID；savedGame 為同 ID、先手小明、棋步空、結果 in_progress
- **必須不變**：兩席 ID 仍為各自取得的 ID
- **預期 Red**：O4 重送回傳第二局的 ID
- **需求依據**：FR-003、FR-016、US1-3

#### DB-03 成功確認落子即保存

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.play、moves、savedGame
- **意圖**：防止落子回傳成功但遺失棋步
- **前置條件**：Fixture「Store 空盤」
- **輸入**：小明 play（房間 ID、原憑證雜湊、O5、棋局 ID、1、1、T0）
- **觀測通道**：命令回傳；新連線立即 moves 與 savedGame
- **預期輸出**：棋步恰好為原棋局第 1 手第 1 欄，命令落點第 1 列
- **必須不變**：棋局 ID 與先手保持；結果 in_progress
- **預期 Red**：回傳合法落點，moves 仍空
- **需求依據**：FR-005、FR-015

#### BE-01 建立等候房

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms
- **意圖**：防止合法建房沒有可分享房碼
- **前置條件**：環境段「資料庫」與「請求資料」
- **輸入**：小明送 `{"operationId":"O1","nickname":"小明"}`
- **觀測通道**：201 回應
- **預期輸出**：room.code 為非空的系統值，room.status 為 waiting，members 恰好是小明，youMemberId 等於他的席位 ID
- **必須不變**：無，房間由本操作建立
- **預期 Red**：201 卻 room.code 為空
- **需求依據**：FR-001、US1-1

#### BE-02 加入同一間房

- **類型**：TDD Slice
- **介面／seam**：B1／POST join
- **意圖**：防止合法房碼分配到不同房間
- **前置條件**：Fixture「API 小明房」
- **輸入**：小華送 `{"operationId":"O2","code":"建房房碼","nickname":"小華"}`
- **觀測通道**：回應
- **預期輸出**：201；room.id 為建房 ID、members 恰好小明與小華，youMemberId 對應小華且兩席顏色不同
- **必須不變**：房碼、小明原席不變
- **預期 Red**：201 卻建立另一間房
- **需求依據**：FR-001、FR-002、US1-1

#### BE-03 只分配最後一席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST join 與 Store.members
- **意圖**：防止交錯准入分配超過兩席
- **前置條件**：Fixture「API 小明房」
- **輸入**：小華與小美各以 O2、O3、建房房碼及本人暱稱，同時 POST join
- **觀測通道**：兩份回應；新連線 Store.members
- **預期輸出**：恰好一份 201、一份 409 ROOM_FULL；兩席恰好為小明與取得 201 的人
- **必須不變**：小明原席不變
- **預期 Red**：兩份 201 或唯讀出現第三席
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 加入回應遺失後重送

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST join 與 Store.members
- **意圖**：防止相同准入操作占用另一席
- **前置條件**：Fixture「API 小明房」
- **輸入**：小華以 O2、建房房碼及暱稱小華加入，截留首次回應後重送同一命令
- **觀測通道**：兩份回應、重送後 Store.members
- **預期輸出**：兩份 201 且 receipt 相同；小華只占一席
- **必須不變**：小明原席不變
- **預期 Red**：重送回 ROOM_FULL 或小華的席位多了一筆
- **需求依據**：FR-016

#### BE-05 只一人準備仍等候

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready
- **意圖**：防止只有一席準備就開局
- **前置條件**：Fixture「API 雙席」
- **輸入**：小明以 O3 送 ready
- **觀測通道**：回應
- **預期輸出**：200，room.status 等於 waiting，game 等於 null，小明 ready=true
- **必須不變**：小華 ready=false
- **預期 Red**：只一席準備便回傳棋局
- **需求依據**：FR-003、US1-3

#### BE-06 開局及重送的先手一致

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST ready、sync
- **意圖**：防止重送準備重抽先手
- **前置條件**：Fixture「API 雙席」；分兩個隔離房，抽籤結果分別固定小明、小華
- **輸入**：兩席以 O3、O4 準備，再送相同 O4，最後小明、小華各送 sync
- **觀測通道**：兩份 O4 回應與兩份 sync 快照
- **預期輸出**：200；開局只有一個棋局 ID，四份快照首手及當前席皆為該組固定先手，moveCount=0、turnNumber=1、棋盤 42 格均空；O4 receipt 相同
- **必須不變**：房間 ID 和雙席 ID 不變
- **預期 Red**：抽籤固定小華的房仍回小明先手，或重送改變已確定先手
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 合法落子換手

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止合法落子後未換成對手
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明送（O5、開局 ID、1、1）
- **觀測通道**：200 回應
- **預期輸出**：第 1 欄第 1 列為小明的棋色、其他格空，moveCount=1、turnNumber=2、currentMemberId=小華
- **必須不變**：棋局 ID、先手與結果不變
- **預期 Red**：棋子落定但仍輪到小明
- **需求依據**：FR-004、FR-005、US1-4

#### BE-08 同一手同時重送

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves 與 Store.moves
- **意圖**：防止同一手同時重送重複下棋
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明兩個請求同時送（O5、開局 ID、1、1）
- **觀測通道**：兩份回應；新連線 Store.moves；回應中的快照
- **預期輸出**：兩份 200 且 receipt 相同；棋步恰好第 1 手第 1 欄；moveCount=1、currentMemberId=小華、turnNumber=2
- **必須不變**：棋局 ID、先手與結果不變
- **預期 Red**：兩個落點、兩次換手，或重送失去原收據
- **需求依據**：FR-016、SC-003

#### BE-09 不同命令不得共用已確認操作 ID

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves 與 Store.moves
- **意圖**：防止變更輸入後重用操作 ID 落下不同棋步
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小明以同一 O5 送（O5、開局 ID、1、2）
- **觀測通道**：回應與首次 Store.moves
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：棋步恰好仍是第 1 手第 1 欄
- **預期 Red**：回應把兩種欄輸入視為同一收據或另提交新棋步
- **需求依據**：FR-016

#### BE-10 直連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST moves、sync、Store.savedGame
- **意圖**：防止直連四判錯終局
- **前置條件**：Fixture「API 空盤」；時間 T0
- **輸入**：兩席交替送欄序 `1,2,1,2,1,2,1`，手數 1–7、各用新操作。末手後先唯讀，再由兩席各送 sync
- **觀測通道**：各命令回應；末手後立即 Store.savedGame；兩份 sync 快照
- **預期輸出**：前 6 手 result=in_progress；末手在第 1 欄第 4 列，結果 connect_four，winnerMemberId=小明；兩份快照有相同 7 手盤面且 currentMemberId、turnNumber 皆 null；唯讀結果同一裁定
- **必須不變**：棋局 ID、原席和先手不變
- **預期 Red**：末手後仍 in_progress，或滿盤時回 draw
- **需求依據**：FR-006、FR-015、US1-6

#### BE-11 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST moves、sync、Store.savedGame
- **意圖**：防止橫連四判錯終局
- **前置條件**：Fixture「API 空盤」；時間 T0
- **輸入**：兩席交替送欄序 `1,1,3,5,4,1,2`，手數 1–7、各用新操作。末手後先唯讀，再由兩席各送 sync
- **觀測通道**：各命令回應；末手後立即 Store.savedGame；兩份 sync 快照
- **預期輸出**：前 6 手 result=in_progress；末手在第 2 欄第 1 列，結果 connect_four，winnerMemberId=小明；兩份快照有相同 7 手盤面且 currentMemberId、turnNumber 皆 null；唯讀結果同一裁定
- **必須不變**：棋局 ID、原席和先手不變
- **預期 Red**：末手後仍 in_progress，或滿盤時回 draw
- **需求依據**：FR-006、FR-015、US1-6

#### BE-12 向右上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST moves、sync、Store.savedGame
- **意圖**：防止向右上斜連四判錯終局
- **前置條件**：Fixture「API 空盤」；時間 T0
- **輸入**：兩席交替送欄序 `4,3,3,4,5,4,3,4,4,3,1,7,1,2,6,6,4,1,5,1,6,6,7,6,2,6,7,3,7`，手數 1–29、各用新操作。末手後先唯讀，再由兩席各送 sync
- **觀測通道**：各命令回應；末手後立即 Store.savedGame；兩份 sync 快照
- **預期輸出**：前 28 手 result=in_progress；末手在第 7 欄第 4 列，結果 connect_four，winnerMemberId=小明；兩份快照有相同 29 手盤面且 currentMemberId、turnNumber 皆 null；唯讀結果同一裁定
- **必須不變**：棋局 ID、原席和先手不變
- **預期 Red**：末手後仍 in_progress，或滿盤時回 draw
- **需求依據**：FR-006、FR-015、US1-6

#### BE-13 向右下斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST moves、sync、Store.savedGame
- **意圖**：防止向右下斜連四判錯終局
- **前置條件**：Fixture「API 空盤」；時間 T0
- **輸入**：兩席交替送欄序 `1,4,2,2,4,1,7,3,6,2,2,6,6,4,1,3,2,6,5,6,4,1`，手數 1–22、各用新操作。末手後先唯讀，再由兩席各送 sync
- **觀測通道**：各命令回應；末手後立即 Store.savedGame；兩份 sync 快照
- **預期輸出**：前 21 手 result=in_progress；末手在第 1 欄第 4 列，結果 connect_four，winnerMemberId=小華；兩份快照有相同 22 手盤面且 currentMemberId、turnNumber 皆 null；唯讀結果同一裁定
- **必須不變**：棋局 ID、原席和先手不變
- **預期 Red**：末手後仍 in_progress，或滿盤時回 draw
- **需求依據**：FR-006、FR-015、US1-6

#### BE-14 滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST moves、sync、Store.savedGame
- **意圖**：防止滿盤和局判錯終局
- **前置條件**：Fixture「API 空盤」；時間 T0
- **輸入**：兩席交替送欄序 `2,5,6,1,4,7,5,2,4,2,5,5,3,4,2,4,4,2,2,1,6,6,4,6,6,7,5,6,5,7,7,7,7,3,3,1,3,3,1,1,1,3`，手數 1–42、各用新操作。末手後先唯讀，再由兩席各送 sync
- **觀測通道**：各命令回應；末手後立即 Store.savedGame；兩份 sync 快照
- **預期輸出**：前 41 手 result=in_progress；末手在第 3 欄第 6 列，結果 draw，winnerMemberId=null；兩份快照有相同 42 手盤面且 currentMemberId、turnNumber 皆 null；唯讀結果同一裁定
- **必須不變**：棋局 ID、原席和先手不變
- **預期 Red**：末手填滿卻未回 draw
- **需求依據**：FR-006、FR-015、US1-6

#### BE-15 滿盤仍優先判連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST moves、sync、Store.savedGame
- **意圖**：防止滿盤仍優先判連四判錯終局
- **前置條件**：Fixture「API 空盤」；時間 T0
- **輸入**：兩席交替送欄序 `1,5,6,3,7,3,6,7,6,3,5,5,5,2,3,7,1,7,4,2,7,5,2,5,7,3,3,1,1,2,4,4,2,6,4,2,6,1,1,4,6,4`，手數 1–42、各用新操作。末手後先唯讀，再由兩席各送 sync
- **觀測通道**：各命令回應；末手後立即 Store.savedGame；兩份 sync 快照
- **預期輸出**：前 41 手 result=in_progress；末手在第 4 欄第 6 列，結果 connect_four，winnerMemberId=小華；兩份快照有相同 42 手盤面且 currentMemberId、turnNumber 皆 null；唯讀結果同一裁定
- **必須不變**：棋局 ID、原席和先手不變
- **預期 Red**：末手後仍 in_progress，或滿盤時回 draw
- **需求依據**：FR-006、FR-015、US1-6

#### BE-16 等候離開釋位並清準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST leave、join、Store.members
- **意圖**：防止補位時承襲舊準備
- **前置條件**：Fixture「API 雙席」；小明以 O3 準備
- **輸入**：小華以 O4 離開；唯讀成員後，小美以 O5 和建房房碼加入
- **觀測通道**：兩份命令回應；離開後立即 Store.members
- **預期輸出**：離開 200、room=null；唯讀恰好小明且 ready=false；小美 201 且取得原空席，room.game=null
- **必須不變**：小明席位 ID 與房碼不變
- **預期 Red**：小美可加入但小明仍 ready=true
- **需求依據**：FR-007、FR-016、US1-7

#### BE-17 空房舊房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST leave、join
- **意圖**：防止最後一席離開後舊碼仍能加入
- **前置條件**：Fixture「API 小明房」
- **輸入**：小明以 O2 離開；小華以 O3 對舊碼加入；另以 O4 對從未分配且格式合法的房碼加入
- **觀測通道**：三份回應
- **預期輸出**：離開 200；兩次加入各為 404 ROOM_NOT_FOUND
- **必須不變**：無，空房關閉後無可入房的原席
- **預期 Red**：小華能加入已關閉房間
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-18 錯誤玩家遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves 與 Store.savedGame
- **意圖**：防止錯誤玩家仍寫入棋步
- **前置條件**：Fixture「API 空盤」；時間 T0
- **輸入**：小華送（O5、開局 ID、1、1）
- **觀測通道**：回應；回應後立即 Store.savedGame，之前不送 sync
- **預期輸出**：409 WRONG_TURN
- **必須不變**：空棋步，in_progress
- **預期 Red**：收到拒絕但唯讀多一手，或收到 200
- **需求依據**：FR-005、US1-5

#### BE-19 舊手數遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves 與 Store.savedGame
- **意圖**：防止舊手數仍寫入棋步
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小華送（O6、開局 ID、1、2）
- **觀測通道**：回應；回應後立即 Store.savedGame，之前不送 sync
- **預期輸出**：409 STALE_TURN
- **必須不變**：只有第 1 手第 1 欄，in_progress
- **預期 Red**：收到拒絕但唯讀多一手，或收到 200
- **需求依據**：FR-005、US1-5

#### BE-20 滿欄遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves 與 Store.savedGame
- **意圖**：防止滿欄仍寫入棋步
- **前置條件**：Fixture「API 空盤」；時間 T0；兩席交替走 3,3,3,3,3,3
- **輸入**：小明送（新操作、開局 ID、7、3）
- **觀測通道**：回應；回應後立即 Store.savedGame，之前不送 sync
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：棋步恰好原先 6 手，in_progress
- **預期 Red**：收到拒絕但唯讀多一手，或收到 200
- **需求依據**：FR-005、US1-5

#### BE-21 欄位越界遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves 與 Store.savedGame
- **意圖**：防止欄位越界仍寫入棋步
- **前置條件**：Fixture「API 空盤」；時間 T0
- **輸入**：小明送（O5、開局 ID、1、8）
- **觀測通道**：回應；回應後立即 Store.savedGame，之前不送 sync
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：空棋步，in_progress
- **預期 Red**：收到拒絕但唯讀多一手，或收到 200
- **需求依據**：FR-005、US1-5

#### BE-22 已終局遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves 與 Store.savedGame
- **意圖**：防止已終局仍寫入棋步
- **前置條件**：Fixture「API 小明勝盤」
- **輸入**：小華送（新操作、開局 ID、8、2）
- **觀測通道**：回應；回應後立即 Store.savedGame，之前不送 sync
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：原 7 手，小明 connect_four
- **預期 Red**：收到拒絕但唯讀多一手，或收到 200
- **需求依據**：FR-005、US1-5

#### BE-23 舊棋局識別遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves 與 Store.savedGame
- **意圖**：防止舊棋局識別仍寫入棋步
- **前置條件**：Fixture「API 空盤」；時間 T0
- **輸入**：小明送（O5、另一不同的有效 UUID、1、1）
- **觀測通道**：回應；回應後立即 Store.savedGame，之前不送 sync
- **預期輸出**：409 STALE_TURN
- **必須不變**：空棋步，in_progress
- **預期 Red**：收到拒絕但唯讀多一手，或收到 200
- **需求依據**：FR-005、US1-5

#### BE-24 房外落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves 與 Store.savedGame
- **意圖**：防止房外落子仍寫入棋步
- **前置條件**：Fixture「API 空盤」；時間 T0
- **輸入**：小美送（O5、開局 ID、1、1）
- **觀測通道**：回應；回應後立即 Store.savedGame，之前不送 sync
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：空棋步，in_progress
- **預期 Red**：收到拒絕但唯讀多一手，或收到 200
- **需求依據**：FR-016

#### BE-25 建房回應遺失後重送

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST rooms、Store.members
- **意圖**：防止同憑證同操作重送產生第二個房碼
- **前置條件**：環境段「資料庫」、「請求資料」
- **輸入**：小明 POST rooms（O1、小明）；截留首份回應，再用相同輸入重送
- **觀測通道**：兩份回應；Store.members
- **預期輸出**：兩份 201、同房、同房碼、同原席且收據相同；唯讀恰好一席
- **必須不變**：無，首次命令才建房
- **預期 Red**：兩份 201 但房碼不同
- **需求依據**：FR-001、FR-015、FR-016

#### BE-26 同時準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST ready、Store.savedGame
- **意圖**：防止兩席同時準備分別開出兩局
- **前置條件**：Fixture「API 雙席」
- **輸入**：小明 O3、小華 O4 同時送 ready
- **觀測通道**：兩個回應及 Store.savedGame
- **預期輸出**：兩回應皆 200；任何非空的 game 皆是唯讀的同一棋局 ID；保存先手為小明、棋步空
- **必須不變**：雙席 ID 不變
- **預期 Red**：兩份回應含不同棋局 ID，或一位已準備後未建局
- **需求依據**：FR-003、FR-016、US1-3

#### BE-27 兩個操作識別同搶一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、Store.savedGame
- **意圖**：防止用不同 UUID 同時確認同一手兩次
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明同時送（O5、開局 ID、1、1）、（O6、開局 ID、1、2）
- **觀測通道**：兩份回應及首次 Store.savedGame
- **預期輸出**：恰好一份 200；另一份 409，回合或手數拒絕；已保存恰好一手，欄等於成功收據的欄
- **必須不變**：原棋局 ID 和先手不變
- **預期 Red**：兩份 200 或首讀保存與成功收據不同
- **需求依據**：FR-005、FR-016

#### BE-28 同一操作識別跨房不能再次生效

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST join、Store.members
- **意圖**：防止只按房間檢查操作識別衝突
- **前置條件**：Fixture「API 小明房」；小美用獨立憑證與新操作建立第二房
- **輸入**：小華以同一 O2 同時對兩個房碼送 join，暱稱小華
- **觀測通道**：兩份回應及兩房各自第一次 Store.members
- **預期輸出**：恰好一份 201，另一份 409 OPERATION_CONFLICT；小華只出現在成功回應對應房間
- **必須不變**：兩房原席都保留
- **預期 Red**：兩份都成功，且兩房都保存小華
- **需求依據**：FR-016

#### BE-29 已確認終局重送不重判

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、Store.savedGame
- **意圖**：防止最後一手原收據被終局拒絕取代
- **前置條件**：Fixture「API 小明勝盤」；保留第 7 手收到的原 200 與 receipt
- **輸入**：小明以第 7 手的相同操作、開局 ID、手數 7、欄 1 重送
- **觀測通道**：重送回應與立即 Store.savedGame
- **預期輸出**：200，receipt 等於原收據；唯讀仍小明 connect_four
- **必須不變**：棋步恰好原 7 手
- **預期 Red**：重送得到 GAME_FINISHED 或不同勝方
- **需求依據**：FR-006、FR-015、FR-016

#### FE-01 雙頁由建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、建房、準備、欄按鈕
- **意圖**：防止兩個獨立頁面不能共玩同一場七手棋
- **前置條件**：環境段「先手」、「時間」、「資料庫」
- **輸入**：
  1. 小明選「線上雙人」，輸入暱稱小明按「建立房間」；小華填暱稱小華及小明頁的房碼按「加入房間」。
  2. 兩席各按「準備」。
  3. 兩席交替下前六手，欄序 1、2、1、2、1、2，每手等兩頁確認再下。
  4. 小明下第 7 手第 1 欄。
- **觀測通道**：兩個頁面的席位、盤面、欄控制、回合與結果；步驟 3 同一單調時基記成功回應及對手首見新盤和回合的時點
- **預期輸出**：
  1. 雙頁同一房碼，顯示兩個相異的原席。
  2. 雙頁同一空盤，都指向小明先手。
  3. 每手兩頁顯示同盤與相同手數，確認成功後對手 2 秒內看到該手及「輪到你了」，只有下一手可操作。
  4. 雙頁看到「小明獲勝」，第 1 欄四顆小明棋及第 2 欄三顆小華棋，各欄停用。
- **必須不變**：步驟 2–4 兩人仍在原房原席
- **預期 Red**：第七手後另一頁仍顯示對局中或仍可落子
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 忽略晚到的舊版本

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤接收同步快照
- **意圖**：防止舊回應把畫面退回前一手
- **前置條件**：Fixture「雙頁空盤」；小明下第 1 手第 1 欄前，截住一份仍是空盤的同步回應
- **輸入**：先讓小華收到有第 1 手的新版本；選定其下一次可見觀測前投遞被截住的舊版本，期間暫扣其他同步回應
- **觀測通道**：小華頁收到每份回應後的第一次盤面與欄狀態
- **預期輸出**：收到舊回應後仍呈現新版本第 1 欄第 1 列的棋、1 手與「輪到你了」
- **必須不變**：有效盤及回合與新快照一致
- **預期 Red**：瞬間退回空盤，即使下一輪又恢復也失敗
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人可輪流對戰

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人
- **意圖**：防止模式入口切換後無法使用既有同機規則
- **前置條件**：環境段「資料庫」；首頁模式選單
- **輸入**：選「同機雙人」，同一頁依序點第 1 欄兩次
- **觀測通道**：棋盤、兩席及回合
- **預期輸出**：第 1 欄最底兩格依序為第一手與第二手不同棋色，兩人再次輪到第一手玩家
- **必須不變**：其餘欄空
- **預期 Red**：第二次落子仍是同色或不換手
- **需求依據**：FR-017、US1-8

#### FE-04 人機模式可完成一輪

- **類型**：TDD Slice
- **介面／seam**：F1／人機對戰
- **意圖**：防止電腦模式入口失去既有回應
- **前置條件**：環境段「資料庫」；首頁模式選單
- **輸入**：選「人機對戰」，玩家首手點第 4 欄
- **觀測通道**：玩家及電腦席位、棋盤與控制
- **預期輸出**：玩家落子後電腦走棋期間鎖輸入，完成後棋盤恰有一顆玩家棋和一顆電腦棋並交還回合
- **必須不變**：玩家棋仍在第 4 欄第 1 列
- **預期 Red**：電腦沒有落子，或其回合允許玩家再下
- **需求依據**：FR-017、US1-8

#### FE-05 線上桌遊視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上房間偏離要求的配色與字體
- **前置條件**：Fixture「雙頁空盤」；兩席各下 1 手，欄序 1、2
- **輸入**：在兩頁閱讀棋盤及控制的計算樣式
- **觀測通道**：棋盤、背景、棋子與計算字體
- **預期輸出**：深藍背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C，字體堆疊含 system-ui 與 sans-serif
- **必須不變**：盤面仍是原兩手
- **預期 Red**：線上背景不是指定深藍或缺少系統字體堆疊
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

- **Independent Test**：FE-06。

#### DB-04 同步只更新原席最後在線

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members
- **意圖**：防止一席同步替另一席延長期限
- **前置條件**：Fixture「Store 一手盤」；環境段「獨立 Store」
- **輸入**：小華於 T0+28 秒 sync（房間 ID、小華憑證雜湊、該時鐘）
- **觀測通道**：新連線讀 members
- **預期輸出**：小華 lastSeenAt 恰為 T0+28 秒
- **必須不變**：小明 lastSeenAt 仍為 T0
- **預期 Red**：小明的保存時間也更新成 T0+28 秒
- **需求依據**：FR-010、FR-011

#### DB-05 到期原席讀取不續期

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止到期讀取替原席續期
- **前置條件**：Fixture「Store 一手盤」；隔離兩席無其他操作到 T0+30 秒
- **輸入**：小明以原憑證雜湊在 T0+30 秒呼叫 sync
- **觀測通道**：命令回傳或拒絕；回應後第一個觀測在新連線呼叫 savedGame、members，期間沒有 HTTP 或 assessRooms
- **預期輸出**：可讀原房；savedGame 結果 void，勝方空
- **必須不變**：兩席 lastSeenAt 仍為 T0；棋步仍第 1 手第 1 欄
- **預期 Red**：回傳 void 但小明的保存時間已變成 T0+30 秒
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 定時評估在第二席到期後作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止定時評估將雙方到期局繼續保留
- **前置條件**：Fixture「Store 一手盤」；環境段「獨立 Store」；小華於 T0+20 秒 sync，之後兩席無呼叫
- **輸入**：用時鐘 T0+30 秒執行 assessRooms，讀取後推到 T0+50 秒執行一次
- **觀測通道**：每次評估後立即 savedGame、members
- **預期輸出**：第一次仍 in_progress、無勝方；第二次 void、無勝方
- **必須不變**：兩席最後在線 T0 與 T0+20 秒及一手棋步均維持
- **預期 Red**：第二次唯讀仍 in_progress，或第一次提前作廢
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 在線落子遭拒仍提交對手逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止拒絕合法輪次落子時回滾應有逾時裁定
- **前置條件**：Fixture「Store 錯開在線」；環境段「獨立 Store」
- **輸入**：T0+30 秒，小華以本人憑證雜湊送 play（房間 ID、O6、棋局 ID、2、2、該時間）
- **觀測通道**：命令回傳或拒絕；回應後第一個觀測在新連線呼叫 savedGame、members，期間沒有 HTTP 或 assessRooms
- **預期輸出**：拒絕落子且唯讀 result=timeout、winner=小華
- **必須不變**：棋步仍只有第 1 手第 1 欄；兩席最後在線仍為 T0 與 T0+28 秒
- **預期 Red**：命令拒絕但首次唯讀仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-08 到期落子遭拒仍提交對手逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止先拒絕到期原席而漏存逾時裁定
- **前置條件**：Fixture「Store 空盤」；獨立 Store；小華於 T0+28 秒 sync，仍輪到小明
- **輸入**：T0+30 秒，小明以原憑證雜湊送 play（房間 ID、O6、開局 ID、1、1、該時間）
- **觀測通道**：命令回傳或拒絕；回應後第一個觀測在新連線呼叫 savedGame、members，期間沒有 HTTP 或 assessRooms
- **預期輸出**：拒絕落子；首讀 timeout，勝方小華
- **必須不變**：棋步仍空；最後在線仍為 T0 與 T0+28 秒
- **預期 Red**：回應拒絕但首讀無勝方
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-09 在線席離開先處理對手到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止在線者離開把已到期對手改判為勝方
- **前置條件**：Fixture「Store 錯開在線」；環境段「獨立 Store」
- **輸入**：T0+30 秒，小華以原憑證雜湊送 leave（房間 ID、O6、該時鐘）
- **觀測通道**：命令回傳或拒絕；回應後第一個觀測在新連線呼叫 savedGame、members，期間沒有 HTTP 或 assessRooms
- **預期輸出**：首讀 timeout，勝方小華
- **必須不變**：原棋步及仍可讀的小明最後在線 T0
- **預期 Red**：首讀 resignation 且勝方為小明
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-10 到期席離開拒絕後仍提交裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止以已到期者的離開改寫逾時原因
- **前置條件**：Fixture「Store 錯開在線」；環境段「獨立 Store」
- **輸入**：T0+30 秒，小明送 leave（房間 ID、原憑證雜湊、O6、該時鐘）
- **觀測通道**：命令回傳或拒絕；回應後第一個觀測在新連線呼叫 savedGame、members，期間沒有 HTTP 或 assessRooms
- **預期輸出**：拒絕離開；首讀 timeout、勝方小華
- **必須不變**：一手棋步與兩席最後在線保持
- **預期 Red**：拒絕後首讀仍 in_progress，或結果為 resignation
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-11 仍在期限內的離線落子不算返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止把離線中的合法輪次落子當成在線報到
- **前置條件**：Fixture「Store 一手盤」；環境段「獨立 Store」；小明 T0+27 秒以原席 sync
- **輸入**：小華於 T0+29 秒送 play（房間 ID、原憑證雜湊、O6、開局 ID、2、2、該時間）
- **觀測通道**：命令回傳或拒絕；回應後第一個觀測在新連線呼叫 savedGame、members，期間沒有 HTTP 或 assessRooms
- **預期輸出**：拒絕落子
- **必須不變**：一手棋步與兩席最後在線 T0+27 秒、T0 均不變
- **預期 Red**：拒絕後小華時間變成 T0+29 秒，或落子被接受
- **需求依據**：FR-009、FR-010、US2-2

#### DB-12 離線席可在期限內認輸

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.leave、savedGame
- **意圖**：防止把暫停當成不得認輸
- **前置條件**：Fixture「Store 一手盤」；小明 T0+5 秒 sync，小華已暫離但仍有資格
- **輸入**：T0+6 秒小華以原憑證雜湊送 leave（房間 ID、O6、該時鐘）
- **觀測通道**：命令回傳或拒絕；回應後第一個觀測在新連線呼叫 savedGame、members，期間沒有 HTTP 或 assessRooms
- **預期輸出**：保存 resignation，勝方小明
- **必須不變**：棋步仍只有第 1 手第 1 欄，小明最後在線仍 T0+5 秒
- **預期 Red**：結束後首次唯讀仍 in_progress
- **需求依據**：FR-008、FR-010、FR-015、US2-1

#### DB-13 到期席對仍離線對手送離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止到期離房讓仍離線的對手提前獲勝
- **前置條件**：Fixture「Store 一手盤」；小華在 T0+20 秒 sync；小明 T0，仍無裁定
- **輸入**：T0+30 秒小明以原憑證雜湊呼叫 leave（房間 ID、O6、該時鐘）
- **觀測通道**：命令回傳或拒絕；回應後第一個觀測在新連線呼叫 savedGame、members，期間沒有 HTTP 或 assessRooms
- **預期輸出**：拒絕離房；首讀勝方空、結果 in_progress
- **必須不變**：原棋步及兩席最後在線不變
- **預期 Red**：回傳拒絕但已保存 timeout 或 resignation
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 最後一手在期限前完成便保留勝局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、assessRooms、savedGame
- **意圖**：防止後續到期覆蓋先提交的連四
- **前置條件**：Fixture「Store 空盤」；T0 走前 6 手欄序 1,2,1,2,1,2；T0+26 秒兩席同步
- **輸入**：T0+29.999999 秒小明 play（新操作、開局 ID、7、1），立即首讀；T0+56 秒執行 assessRooms，再讀
- **觀測通道**：play 回傳及兩次 savedGame
- **預期輸出**：先保存小明 connect_four、第 7 手第 1 欄；評估後仍是同一終局
- **必須不變**：後續評估棋步仍恰好七手
- **預期 Red**：首次已有連四但評估後變為 void
- **需求依據**：FR-006、FR-010、FR-015、FR-016

#### BE-30 同步呈現 5 秒界線

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止 5 秒暫離界線早一刻或晚一刻生效
- **前置條件**：Fixture「API 一手盤」
- **輸入**：在兩個獨立房重做相同前提，小明分別於 T0+4.999999 秒、T0+5 秒以原憑證 POST sync；小華無請求
- **觀測通道**：兩份 200 快照
- **預期輸出**：前一房小華 online、status=playing；另一房小華 away、status=paused
- **必須不變**：同房原席、棋局、一手盤維持
- **預期 Red**：正好 5 秒仍顯示 playing
- **需求依據**：FR-009、US2-2

#### BE-31 在線玩家無法在暫停時落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST sync、moves、Store.savedGame
- **意圖**：防止一方暫離時仍能落子
- **前置條件**：Fixture「API 一手盤」；小華於 T0+5 秒 POST sync，取得小明 away 的暫停快照
- **輸入**：小華送（O6、開局 ID、2、2）
- **觀測通道**：命令回應與立即 Store.savedGame
- **預期輸出**：409 GAME_PAUSED
- **必須不變**：棋步仍僅第 1 手第 1 欄、結果 in_progress
- **預期 Red**：暫停中仍能確認第 2 手
- **需求依據**：FR-009、US2-2

#### BE-32 期限前原席恢復

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止未達 30 秒時原席被判過期
- **前置條件**：Fixture「API 一手盤」；小華於 T0+28 秒同步，小明 T0 後無請求
- **輸入**：小明於 T0+29.999999 秒用原憑證 POST sync
- **觀測通道**：200 快照
- **預期輸出**：兩席 online、status=playing、canAct=true，youMemberId=小明原席，turnNumber=2、currentMemberId=小華
- **必須不變**：同房、同棋局、原一手盤與 in_progress
- **預期 Red**：期限前小明被判 expired 或房間終局
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-33 等待至對手返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST sync、Store.members
- **意圖**：防止先到期時把仍離線的另一席提前判勝
- **前置條件**：Fixture「API 一手盤」；小華於 T0+20 秒 sync，之後兩席無請求
- **輸入**：小明於 T0+30 秒 sync；先唯讀 members；小華於 T0+31 秒才 sync
- **觀測通道**：兩份快照；首次回應後立即 Store.members
- **預期輸出**：先為 paused、winnerMemberId=null、小明 expired 且 canAct=false；小華返回後 timeout、勝方小華
- **必須不變**：首讀小明 lastSeenAt=T0；兩份快照均保有原手數與落點
- **預期 Red**：第一份已有勝方，或小華返回後還沒裁定
- **需求依據**：FR-010、FR-015、US2-4

#### BE-34 雙方到期後返回只讀裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST sync、Store.members、savedGame
- **意圖**：防止過期同步重新開啟已作廢的局
- **前置條件**：Fixture「API 一手盤」；兩席皆無後續同步
- **輸入**：小明在 T0+30 秒、小華在 T0+31 秒各以原憑證送 sync
- **觀測通道**：兩份快照及各次後的 Store.members、savedGame
- **預期輸出**：兩次均 finished、void、無勝方、本人 canAct=false；保存結果同為 void
- **必須不變**：兩個 lastSeenAt 都是 T0，原棋局及一手盤維持
- **預期 Red**：第二個同步把局改回 playing 或任一最後在線被更改
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-35 服務重啟保存盤與期限

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST sync 與 Store.members
- **意圖**：防止重啟後原席無法恢復已確認棋局
- **前置條件**：Fixture「API 一手盤」；兩席於 T0+10 秒依序原席同步，停止 HTTP 並保留同一 MySQL
- **輸入**：在 T0+39 秒重啟原服務，小華與小明以原憑證送 sync
- **觀測通道**：停機後首次 Store.members 與重啟後第二份快照
- **預期輸出**：停機後兩席最後在線均 T0+10 秒；重啟後兩席同原房原席、playing、同一手盤且小華輪到
- **必須不變**：棋局 ID、先手、手數、落點與結果不改
- **預期 Red**：再次同步見空局、不同席或時限已遺失
- **需求依據**：FR-011、FR-015、US2-3

#### BE-36 房碼不能取回舊席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST join、sync
- **意圖**：防止第三人以房碼取代暫離的原席
- **前置條件**：Fixture「API 一手盤」；小明於 T0+6 秒 sync，保持小華暫離
- **輸入**：小美用房碼與 O6 嘗試加入，再用自己憑證同步該房 ID
- **觀測通道**：兩份回應及 Store.members
- **預期輸出**：加入 409 ROOM_UNAVAILABLE；同步 403 ROOM_FORBIDDEN，均無房內快照
- **必須不變**：小華原席不變
- **預期 Red**：小美得到小華 ID 或可回房內快照
- **需求依據**：FR-011、FR-016、US2-3

#### BE-37 在線當前席落子遇到 30 秒裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／命令 HTTP 及 Store.savedGame
- **意圖**：防止在線當前席落子與到期相遇時回錯結果
- **前置條件**：Fixture「API 一手盤」；小華於 T0+28 秒 sync；保留原席，無瀏覽器輪詢
- **輸入**：T0+30 秒，由小華以原憑證送 POST moves（O6、開局 ID、2、2）
- **觀測通道**：回應與緊接的首次 Store.savedGame、members；在此之前不再發其他請求
- **預期輸出**：409 GAME_FINISHED；唯讀裁定 timeout、勝方小華
- **必須不變**：原棋步保留；仍有會籍的席位最後在線維持原值
- **預期 Red**：拒絕卻仍 in_progress，或認輸勝方取代逾時勝方
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-38 到期當前席落子遇到 30 秒裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／命令 HTTP 及 Store.savedGame
- **意圖**：防止到期當前席落子與到期相遇時回錯結果
- **前置條件**：Fixture「API 一手盤」；T0 由小華下第 2 手第 2 欄；小華再於 T0+28 秒 sync；保留原席，無瀏覽器輪詢
- **輸入**：T0+30 秒，由小明以原憑證送 POST moves（O7、開局 ID、3、1）
- **觀測通道**：回應與緊接的首次 Store.savedGame、members；在此之前不再發其他請求
- **預期輸出**：403 RECONNECT_EXPIRED；唯讀裁定 timeout、勝方小華
- **必須不變**：原棋步保留；仍有會籍的席位最後在線維持原值
- **預期 Red**：拒絕卻仍 in_progress，或認輸勝方取代逾時勝方
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-39 在線席離房遇到 30 秒裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／命令 HTTP 及 Store.savedGame
- **意圖**：防止在線席離房與到期相遇時回錯結果
- **前置條件**：Fixture「API 一手盤」；小華於 T0+28 秒 sync；保留原席，無瀏覽器輪詢
- **輸入**：T0+30 秒，由小華以原憑證送 POST leave（O6）
- **觀測通道**：回應與緊接的首次 Store.savedGame、members；在此之前不再發其他請求
- **預期輸出**：200、room=null；唯讀裁定 timeout、勝方小華
- **必須不變**：原棋步保留；仍有會籍的席位最後在線維持原值
- **預期 Red**：拒絕卻仍 in_progress，或認輸勝方取代逾時勝方
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-40 到期席離房遇到 30 秒裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／命令 HTTP 及 Store.savedGame
- **意圖**：防止到期席離房與到期相遇時回錯結果
- **前置條件**：Fixture「API 一手盤」；小華於 T0+28 秒 sync；保留原席，無瀏覽器輪詢
- **輸入**：T0+30 秒，由小明以原憑證送 POST leave（O6）
- **觀測通道**：回應與緊接的首次 Store.savedGame、members；在此之前不再發其他請求
- **預期輸出**：403 RECONNECT_EXPIRED；唯讀裁定 timeout、勝方小華
- **必須不變**：原棋步保留；仍有會籍的席位最後在線維持原值
- **預期 Red**：拒絕卻仍 in_progress，或認輸勝方取代逾時勝方
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-41 主動離開重送保留認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST leave、Store.savedGame
- **意圖**：防止離開重送重判或再暴露房間
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小明以 O6 提交 leave，同一命令再送一次
- **觀測通道**：兩份回應；第一次與重送後各立即 Store.savedGame
- **預期輸出**：兩份 200、原 receipt 相同、room=null；兩次首讀 resignation、winner=小華
- **必須不變**：原手數和棋步不變
- **預期 Red**：第二次回傳快照或重新裁定
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-42 同時認輸與最後一手只確定一個終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST moves、leave、Store.savedGame
- **意圖**：防止後取得房鎖的操作覆蓋第一個終局
- **前置條件**：Fixture「API 空盤」；T0 前 6 手欄序 1,2,1,2,1,2
- **輸入**：小明送（新操作、開局 ID、7、1）同時小華用自己的新操作 POST leave
- **觀測通道**：兩份回應及首次 Store.savedGame
- **預期輸出**：可接受的完整結果為七手的小明 connect_four 且落子成功，或六手的小明 resignation 且落子拒絕；唯讀只保存一個結果
- **必須不變**：原前六手與勝方小明一致
- **預期 Red**：同時得到新七手與 resignation，或結果與確認的落子不一致
- **需求依據**：FR-006、FR-008、FR-016

#### BE-43 離開後重送不誤傷補位者

- **類型**：TDD Slice
- **介面／seam**：B1、B3、D1／POST leave、join、Store.members
- **意圖**：防止重播舊離房收據再次清掉後來的席位
- **前置條件**：Fixture「API 雙席」；小華以 O3 離開，小美以 O4 加入並以 O5 準備
- **輸入**：小華再送原 O3 離房
- **觀測通道**：重送回應；立即 Store.members
- **預期輸出**：200、原收據、room=null
- **必須不變**：小美席位及 ready=true、小明未準備
- **預期 Red**：收據正常但小美被清除或準備變為 false
- **需求依據**：FR-007、FR-016

#### BE-44 雙方到期的認輸命令仍作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST leave、Store.savedGame
- **意圖**：防止雙方到期時把被拒離開誤判為認輸
- **前置條件**：Fixture「API 一手盤」；兩席從 T0 到 T0+30 秒沒有再同步
- **輸入**：T0+30 秒以小明原憑證 POST leave（O6）
- **觀測通道**：回應後第一次 Store.savedGame；期間保持無其他請求
- **預期輸出**：403 RECONNECT_EXPIRED，首讀 void、無勝方
- **必須不變**：原一手盤不動
- **預期 Red**：回 403 但首讀 in_progress，或首讀把小華判勝
- **需求依據**：FR-010、FR-015、US2-4

#### BE-45 在線報到與已到期者不同步

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST sync、Store.members
- **意圖**：防止對手同步替已到期者復權
- **前置條件**：Fixture「API 一手盤」；小華 T0+28 秒 POST sync，小明時間仍 T0
- **輸入**：T0+30 秒由小華以原席 POST sync
- **觀測通道**：200 快照、立即 Store.members
- **預期輸出**：status=finished、result=timeout、winnerMemberId=小華；小明 presence=expired
- **必須不變**：小明 lastSeenAt 仍 T0，原棋步不變
- **預期 Red**：小華同步後小明變成 online 或取得新的時間
- **需求依據**：FR-010、FR-015、US2-4

#### FE-06 雙頁從暫離恢復或到期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／雙頁斷線、原頁重整與等待結果
- **意圖**：防止斷線後無法回原位或對手看不到期限裁定
- **前置條件**：Fixture「雙頁空盤」；兩個獨立房各走小明第 1 手第 1 欄
- **輸入**：
  1. 兩房均在 T0 阻斷小華頁面連線，小明維持前景同步，時計到 T0+5 秒。
  2. 在第一房 T0+29 秒恢復小華連線並重整原頁。
  3. 第二房維持小華離線至 T0+30 秒，讓小明頁收到同步結果。
- **觀測通道**：兩房頁面、棋盤、欄控制及結果文字
- **預期輸出**：
  1. 小明見「等待重連」，各欄停用，原棋步可見。
  2. 第一房小華回原席，兩頁同一手原盤，小華見「輪到你了」，小華可選欄。
  3. 第二房小明見「小明獲勝。對手重連已逾時」，原棋步保留，各欄停用。
- **必須不變**：兩房各自原房與棋步全程一致
- **預期 Red**：原頁返回顯示另一席或空盤，或者已逾期仍等待
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-07 認輸後對手看見原盤與結果

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止認輸後留下的頁面仍接受落子
- **前置條件**：Fixture「雙頁空盤」；小明先下第 1 手第 1 欄
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華頁面的結果與欄按鈕
- **預期輸出**：小華顯示「小華獲勝。小明已認輸」，各欄停用
- **必須不變**：原棋步維持
- **預期 Red**：對手仍能按欄落子
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

- **Independent Test**：FE-08。

#### BE-46 傳送單則房內純文字

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D4／POST messages、GET messages、Store.savedGame
- **意圖**：防止訊息送出成功卻未保存
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小明送 `{"operationId":"O6","messageText":"你好"}`，兩席各讀 GET messages
- **觀測通道**：命令回應、兩席唯讀清單、Store.savedGame
- **預期輸出**：200；兩清單恰好相同一筆，sequenceNumber=1，senderMemberId=小明，nickname=小明，messageText=你好
- **必須不變**：同一棋局、同樣棋步與同一結果
- **預期 Red**：200 但另一席讀不到此訊息
- **需求依據**：FR-012、FR-015、US3-1

#### BE-47 留言長度在上限之內

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST messages、GET messages
- **意圖**：防止以 UTF-16 單元誤算可接受的碼位長度
- **前置條件**：Fixture「API 一條訊息」；獨立資料兩組
- **輸入**：小華用新操作分別送 99 與 100 個「😀」
- **觀測通道**：各組回應與即刻 GET messages
- **預期輸出**：兩組分別 200；原房第二筆原文恰為輸入的 99 或 100 個該碼位
- **必須不變**：第一筆仍是小明「你好」
- **預期 Red**：100 個碼位收到 MESSAGE_TOO_LONG
- **需求依據**：FR-012、FR-013

#### BE-48 純空白訊息遭拒

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST messages、GET messages
- **意圖**：防止純空白訊息寫入房間
- **前置條件**：Fixture「API 一條訊息」
- **輸入**：小華以新操作 POST messages，messageText=兩個 U+0020 空格
- **觀測通道**：回應與即刻 GET messages
- **預期輸出**：400 MESSAGE_BLANK，有可理解的繁體中文提示
- **必須不變**：訊息清單仍恰好一筆小明「你好」，原序號與文字不變
- **預期 Red**：收到 400 但第二筆已保存
- **需求依據**：FR-013、US3-2

#### BE-49 超過 100 字遭拒

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST messages、GET messages
- **意圖**：防止超過 100 字寫入房間
- **前置條件**：Fixture「API 一條訊息」
- **輸入**：小華以新操作 POST messages，messageText=101 個「好」
- **觀測通道**：回應與即刻 GET messages
- **預期輸出**：400 MESSAGE_TOO_LONG，有可理解的繁體中文提示
- **必須不變**：訊息清單仍恰好一筆小明「你好」，原序號與文字不變
- **預期 Red**：收到 400 但第二筆已保存
- **需求依據**：FR-013、US3-2

#### BE-50 房外讀取沒有訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止知道房間 ID 的訪客讀到聊天
- **前置條件**：Fixture「API 一條訊息」
- **輸入**：小美用獨立憑證 GET messages，原席再由同一路徑唯讀
- **觀測通道**：兩個回應
- **預期輸出**：小美 403 ROOM_FORBIDDEN，整份回應無房內訊息
- **必須不變**：小明的清單保持原一筆
- **預期 Red**：房外收到 200 或拒絕回應洩露「你好」
- **需求依據**：FR-013、SC-005、US3-2

#### BE-51 房外寫入不改訊息清單

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST messages、GET messages
- **意圖**：防止房外請求增添房內訊息
- **前置條件**：Fixture「API 一條訊息」
- **輸入**：小美 POST messages，操作 O7、文字「可以加入嗎」
- **觀測通道**：回應；小明立即 GET messages
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應無房內訊息
- **必須不變**：小明讀到的訊息清單恰好原一筆
- **預期 Red**：回應 403 但小明讀到新增訊息
- **需求依據**：FR-013、FR-016、US3-2

#### BE-52 同時重送只存一筆訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST messages、GET messages
- **意圖**：防止同一則訊息競合時取得兩個序號
- **前置條件**：Fixture「API 一條訊息」
- **輸入**：小華同時送兩個 `{"operationId":"O7","messageText":"收到"}`
- **觀測通道**：兩份回應與任一原席立即 GET messages
- **預期輸出**：兩份 200、receipt 相同；清單恰好兩筆，第二筆 sequenceNumber=2、作者小華、內容收到
- **必須不變**：小明第一筆的序號與原文不變
- **預期 Red**：回兩份不同序號或清單有三筆
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-53 不同席同時傳送仍有共同順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST messages、GET messages
- **意圖**：防止併送時兩頁讀到不同順序
- **前置條件**：Fixture「API 一條訊息」
- **輸入**：小明以 O7 送「輪到你」，小華以 O8 送「收到」，兩請求同時啟動，兩回應後各讀清單
- **觀測通道**：兩份收據及兩席 GET messages
- **預期輸出**：兩份 200；兩清單逐項相同，恰好三筆，序號為 1、2、3，後兩個序號與各自收據相符且文字符合作者
- **必須不變**：小明第一筆「你好」及其序號不變
- **預期 Red**：兩訊息共用序號或兩席讀出不同次序
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-54 重啟保留訊息與終局

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／POST sync、GET messages
- **意圖**：防止重啟後聊天與同房終局遺失
- **前置條件**：Fixture「API 小明勝盤」；小明以新操作送「謝謝」，小華以新操作送「好棋」
- **輸入**：兩席 GET messages；停服務後共用同一 MySQL 重啟，原席 POST sync 並各 GET messages
- **觀測通道**：兩份重啟後快照及前後清單
- **預期輸出**：兩席仍讀到同序「小明／謝謝」、「小華／好棋」且同一盤第 7 手、winnerMemberId=小明
- **必須不變**：房間、原席、棋局 ID 及終局勝方不變
- **預期 Red**：新服務的清單為空或順序顛倒
- **需求依據**：FR-012、FR-015、US3-1

#### BE-55 重連期限內保留先前訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4／POST sync、GET messages
- **意圖**：防止原頁重連後失去已確認的聊天順序
- **前置條件**：Fixture「API 一條訊息」；小華在 T0 同房送「收到」，其餘同 Fixture
- **輸入**：小明於 T0+28 秒同步，小華於 T0+29.999999 秒以原席同步並 GET messages
- **觀測通道**：小華快照與 GET messages
- **預期輸出**：回原席，顯示相同已落一手及兩筆訊息依序為小明「你好」、小華「收到」
- **必須不變**：房間、席位、棋局與原手數不變
- **預期 Red**：棋局恢復但訊息少一筆或順序不同
- **需求依據**：FR-011、FR-015、SC-004、US2-3、US3-1

#### BE-56 到期原席發訊息遭拒仍應裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST messages、GET messages、Store.savedGame、members
- **意圖**：防止聊天拒絕到期原席時漏掉逾時裁定
- **前置條件**：Fixture「API 一條訊息」；小華於 T0+28 秒 POST sync，小明 T0 後未報到，兩頁無輪詢
- **輸入**：T0+30 秒，小明以原席送 O7、文字「再一局」
- **觀測通道**：命令回應；回應後立即使用原席 GET messages 與新連線 Store.savedGame、members，其間不送同步
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=timeout，勝方小華
- **必須不變**：仍只有「你好」，棋步及兩席最後在線不變
- **預期 Red**：回 403 但首讀仍 in_progress，或清單出現「再一局」
- **需求依據**：FR-010、FR-013、FR-015、FR-016、US2-4

#### BE-57 在線席送訊息遇到對手到期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST messages、GET messages、Store.savedGame、members
- **意圖**：防止成功聊天後卻沒保存已生效的逾時裁定
- **前置條件**：Fixture「API 一條訊息」；小華於 T0+28 秒 POST sync，小明 T0 後未報到，兩頁無輪詢
- **輸入**：T0+30 秒，小華送 O7、文字「我還在」
- **觀測通道**：命令回應；回應後立即使用原席 GET messages 與新連線 Store.savedGame、members，其間不送同步
- **預期輸出**：200；首讀保存第二筆「我還在」及 timeout、勝方小華
- **必須不變**：維持原棋步、首筆「你好」與兩席最後在線時間
- **預期 Red**：新增訊息成功但首次唯讀仍 in_progress
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US2-4

#### BE-58 有期限的離線席發訊息不算返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST messages、GET messages、Store.savedGame、members
- **意圖**：防止離線席發訊息被當成返回對局
- **前置條件**：Fixture「API 一條訊息」；小華於 T0+20 秒 POST sync；其後兩席無同步
- **輸入**：T0+30 秒，小華用原憑證送 O7、文字「還在等」
- **觀測通道**：命令回應；回應後立即使用原席 GET messages 與新連線 Store.savedGame、members，其間不送同步
- **預期輸出**：200，回應顯示 paused，沒有勝方；清單第二筆「還在等」，首讀 result=in_progress
- **必須不變**：小華最後在線仍 T0+20 秒、小明仍 T0；一手盤不變
- **預期 Red**：小華 lastSeenAt 被更新，或直接保存小華 timeout 勝利
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-59 到期訊息觸發雙方作廢

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST messages、GET messages、Store.savedGame、members
- **意圖**：防止兩席都到期時拒絕訊息卻漏存作廢
- **前置條件**：Fixture「API 一條訊息」；兩席最後在線均 T0，無輪詢
- **輸入**：小明於 T0+30 秒送 O7、文字「再一局」
- **觀測通道**：403 回應；回應後立即 Store.savedGame、members；以仍有會籍的原席 GET messages
- **預期輸出**：403 RECONNECT_EXPIRED；首次唯讀 result=void、無勝方
- **必須不變**：原棋步與兩席最後在線維持；清單仍恰好一筆
- **預期 Red**：403 但首次讀取仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### FE-08 兩席交換訊息後原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F2、F3／聊天清單、棋盤、原頁重整
- **意圖**：防止同房對話順序在原頁重整後丟失
- **前置條件**：Fixture「雙頁空盤」；小明下第 1 手第 1 欄；小美另開獨立頁且未入房
- **輸入**：
  1. 小明送「你好」，等待兩頁顯示它，再由小華送「收到」。
  2. 小華重新整理原頁等恢復。
  3. 小美用同房房碼試圖加入進行中的對局，並留在其房外頁。
- **觀測通道**：雙席與小美頁面的聊天室、棋盤及回合
- **預期輸出**：
  1. 兩頁依序顯示小明「你好」、小華「收到」。
  2. 小華恢復同席，看見原順序及原盤；小華仍輪到第 2 手。
  3. 小美的房外頁面顯示 0 則該房訊息。
- **必須不變**：兩位原成員房間、棋盤和回合保持
- **預期 Red**：重整後順序倒置，或房外頁面看見該房至少一則訊息
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-09 標記字串顯示為文字

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止訊息中的標記被當成格式
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明送 `<b>將軍</b>`
- **觀測通道**：小華聊天清單的可見文字與該訊息的元素
- **預期輸出**：訊息列顯示原字串 `<b>將軍</b>`，沒有因此產生 b 元素
- **必須不變**：棋盤保持空盤，回合仍為小明
- **預期 Red**：只顯示粗體「將軍」而漏掉字面標記
- **需求依據**：FR-014、US3-3

#### FE-10 無效訊息保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止拒絕無效訊息時清空玩家輸入
- **前置條件**：Fixture「雙頁空盤」；小明先送「你好」
- **輸入**：小華在兩個獨立重建場景各輸入兩個 U+0020 空格及 101 個「好」後送出
- **觀測通道**：聊天輸入、提示與清單
- **預期輸出**：分別顯示「請輸入訊息」與「訊息最多 100 字」，各保留對應草稿
- **必須不變**：原清單恰好仍一筆小明「你好」
- **預期 Red**：錯誤顯示後草稿被清空
- **需求依據**：FR-013、US3-2


## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 連線前景雙頁的本機對手同步 ≤ 2 秒 | Acceptance Journey | FE-01 | 每次從落子成功回應到對手首次看見該手及新回合，可用一個時間差直接斷言，規格無統計比例 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、BE-25、FE-01 |
| FR-002 | US1 | BE-02、BE-03、BE-17 |
| FR-003 | US1 | DB-02、BE-05、BE-06、BE-26、FE-01 |
| FR-004 | US1 | BE-07、FE-01、FE-02 |
| FR-005 | US1 | DB-03、BE-07、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-27 |
| FR-006 | US1、US2 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-29、FE-01、DB-14、BE-42 |
| FR-007 | US1、US2 | BE-16、BE-17、BE-43 |
| FR-008 | US2 | DB-09、DB-12、BE-41、BE-42、FE-07 |
| FR-009 | US2 | DB-11、BE-30、BE-31、FE-06 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、BE-32、BE-33、BE-34、BE-37、BE-38、BE-39、BE-40、BE-44、BE-45、FE-06、BE-56、BE-57、BE-58、BE-59 |
| FR-011 | US2、US3 | DB-04、BE-32、BE-35、BE-36、FE-06、BE-55、FE-08 |
| FR-012 | US3 | BE-46、BE-47、BE-52、BE-53、BE-54、BE-57、BE-58、FE-08 |
| FR-013 | US3 | BE-47、BE-48、BE-49、BE-50、BE-51、BE-56、FE-08、FE-10 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-25、BE-29、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-12、DB-13、DB-14、BE-32、BE-33、BE-34、BE-35、BE-37、BE-38、BE-39、BE-40、BE-41、BE-44、BE-45、FE-06、BE-46、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、FE-08 |
| FR-016 | US1、US2、US3 | DB-02、BE-03、BE-04、BE-06、BE-08、BE-09、BE-16、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、DB-07、DB-08、DB-09、DB-10、DB-14、BE-34、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-51、BE-52、BE-53、BE-56、BE-57、BE-59 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-08 |
| SC-004 | US3 | BE-55、FE-08 |
| SC-005 | US3 | BE-50、FE-08 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-17 |
| US1-3 | US1 | DB-02、BE-05、BE-06、BE-26、FE-01 |
| US1-4 | US1 | BE-07、FE-01、FE-02 |
| US1-5 | US1 | BE-18、BE-19、BE-20、BE-21、BE-22、BE-23 |
| US1-6 | US1 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、FE-01 |
| US1-7 | US1 | BE-16、BE-17 |
| US1-8 | US1 | FE-03、FE-04、FE-05 |
| US2-1 | US2 | DB-12、BE-41、FE-07 |
| US2-2 | US2 | DB-11、BE-30、BE-31、FE-06 |
| US2-3 | US2、US3 | BE-32、BE-35、BE-36、FE-06、BE-55 |
| US2-4 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-13、BE-33、BE-34、BE-37、BE-38、BE-39、BE-40、BE-44、BE-45、FE-06、BE-56、BE-57、BE-58、BE-59 |
| US3-1 | US3 | BE-46、BE-52、BE-53、BE-54、BE-55、FE-08 |
| US3-2 | US3 | BE-48、BE-49、BE-50、BE-51、FE-08、FE-10 |
| US3-3 | US3 | FE-09 |

- 跨故事驗收 1 的已確認棋步及終局重啟回讀由 BE-54 保護，期限內原席及訊息由 BE-55、FE-08 保護。跨故事驗收 2 由准入、準備、行棋、離房及聊天的重送與競爭案例共同保護，另有房外落子及聊天案例檢查身分。
- FR-005 的非法輸入、FR-016 的同時操作與 SC-003 由後端直接組裝請求；瀏覽器的合法操作控制會擋下其中部分輸入。NFR-001、SC-001、SC-002、FR-017、FR-018 以真實畫面觀測，由瀏覽器組驗證。資料恢復與裁定首讀使用後端組，前端組驗證對手可見結果。

## 風險與未涵蓋

- **裁定與拒絕各自取證**。依 OpenAPI 的共用規則及 playMove 描述，達 30 秒時拒絕落子仍須保存應有裁定，棋步及手數不得變動。未越過時間邊界的拒絕另驗結果不變（BE-18～BE-24）。DB-07、DB-08、DB-09、DB-10 依在線／到期角色分開，將寫入命令置於無 HTTP context 的 Store 環境，拒絕後首讀 `savedGame`、`members`。若命令只回正確錯誤而漏存裁定，首讀會失敗。該組不涵蓋 HTTP 授權接線，保留 BE-37～BE-40 與 FE-06、FE-07。
- **可單獨被排程遮蔽的結果**。同步（HTTP、Service、Store）會續期或補裁定，排程或公開的 `assessRooms` 也可能先保存，另席的落子、離房與送訊亦會評估 30 秒。因此 HTTP 到期案例停掉其他有狀態請求，改從唯讀首查取證。參考環境未證實可關閉其 Spring 排程，HTTP 成功只能證明回應與當時可讀狀態。BE-56～BE-59 的聊天缺等價的獨立服務／Store 宣告，無法把期限裁定的寫入歸因到送訊命令。BE-58 的回應可見 paused，唯讀只能獨立證明棋局仍未裁定與最後在線時間未變，欠缺公開的房間狀態唯讀查詢。
- **期限內、等於期限與處理次序**。DB-05、DB-06、DB-11、DB-13、DB-14 檢查逾期回讀、定時前後、離線落子、到期後仍等待、先確定的連四。領域 `OnlineRoom` 公開計算可表示各結果，但不能檢驗持久提交或最後在線；對應整合保留 BE-30～BE-41、BE-44、BE-45。排程實際起跑與其精準觸發順序未查證，規劃用明確業務時點、回應與首讀觀察，不靠固定等待。
- **重送和競賽**。BE-03、BE-04、BE-08、BE-25～BE-29、BE-42、BE-43、BE-52、BE-53 以雙回應和獨立唯讀檢查異常副作用。支持兩個公開請求同時啟動，未證明有公開交易中斷點或資料庫失敗注入，故不宣稱能精準控制鎖取得順序、重播部分交易失敗或驗證所有回滾點。終局競合以可接受結果組合和先後已完成的鏈驗證。
- **房間快照與顯示**。FE-02 讓舊快照成為首次觀測前唯一投遞的回應，避免後續輪詢修復並掩蓋回退。跨房舊回應、極端延遲和真實網路未涵蓋。隨機先手驗證兩種抽籤輸出與重送一致性，未驗其機率分布。本地參考只有同機與人機模式需求及設定，FE-03、FE-04 驗可繼續對戰，未斷言 AI 選欄策略。
- **能力待實作驗證**。Store 命令的公開簽名、獨立連線和唯讀 SQL 有本地來源，實際授權、效果與事務接線仍待開發。HTTP 未有等價的獨立聊天資料入口。UI 規劃中的雛形假狀態無法證明多頁、真服務或重啟，用正式頁面與隔離 MySQL 執行。
