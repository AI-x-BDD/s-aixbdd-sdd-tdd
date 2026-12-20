# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。納入所有 FR、NFR 與 SC。
- **不納入**：
  - 對戰技能、公開配對、會員排行、再戰、跨裝置接管與歷史清單，依 spec.md 的 Out of Scope 排除。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建房、準備與落子供後續故事建立對局 |
| 2 | US2 離線後在期限內續局 | US1 | 沿用原席位、同步與已確認落子 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 沿用同房對局、有效與到期身分及續局 |

- 開發與規格優先序一致，先建立對局，再驗證重連與聊天。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3–5 模式、建房和準備 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2–5 棋盤、回合和結果 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3–5 暫停、續局及裁定 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3–5 聊天及拒絕提示 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、RoomSnapshot | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages、Message | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、MySQL 8.4 Testcontainers、JaCoCo；research.md §3–4 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Playwright Chromium 雙頁與 Node test runner；research.md §2、4 | `npm --prefix connect-four/frontend run test:e2e`；`npm --prefix connect-four/frontend test` |

HTTP 狀態與欄位依 OpenAPI，持久化依 DBML，畫面文字與樣式依 UI 規劃。D4 以真 MySQL 的端點往返驗證。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### US1 與朋友從建房玩到終局

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、joinRoom、ready、play、sync、members、savedGame | D1、D2、D3 | 房／席、當前棋局和棋步實際保存 | HTTP 授權、畫面 |
| POST P、P/join、Q/ready | B1 | 准入、重播、同時準備、首手 | 重啟後畫面 |
| POST Q/moves、Q/sync、Q/leave | B2、B3 | 真實權限、棋盤和終局輸出、離席 | 若同步能寫入則無法證明先前寫入者 |
| 模式選單、房間、棋盤、兩頁與同房回應 | F1、F2 | 對應提示、revision 防回退、真同步延遲、兩頁勝方 | 底層收據與交易 |

### US2 離線後在期限內續局

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| OnlineRoomStore.play、leave、sync、assessRooms | D2、D3 | 明確時點下直接交易；同庫無 HTTP 排程時可驗寫入歸因 | HTTP 錯誤映射、Bearer 接線 |
| OnlineRoomStore.savedGame、members | D2、D3 | 立即獨立確認已提交的棋步、裁定及在線時間 | 無法自行模擬操作者或取回 HTTP 收據 |
| POST Q/moves、Q/leave、Q/sync、原成功命令 | B1、B2、B3 | 真實授權、受限快照、回應與重啟 | 定時評估可能在回應前保存相同結果 |
| 原頁離線、重整、離開 | F3、F2 | 人可看到等待／原位恢復／終局 | 操作交易歸因 |

### US3 在同一房間交換訊息

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| POST、GET Q/messages | B4、D4 | 讀寫權、字數、序號、重送、持久恢復；GET 不確認在線 | 排程參與時不能單獨歸因 POST 的裁定保存；缺少公開聊天 Store 宣告 |
| POST Q/sync 及 Store.savedGame、members | B3、D2、D3 | 受限快照、真實保存裁定及在線時間 | POST 同步可另行裁定；Store 讀取不執行發訊 |
| 房內聊天、原頁重整 | F4、F3 | 暱稱、順序、原字串和畫面可見性 | 交易回滾點 |

## 測試資料與環境

### 環境

- **資料庫**：各案例開始前啟動全新 MySQL 8.4 隔離資料庫 `connect_four_test`，以 Flyway 建置。案例內重啟保留同一資料庫及已提交資料；各列、各情境獨立重置。依 research.md §3–4。直接 Store 案例使用同一隔離環境的公開連線來源，不啟動 HTTP context。
- **時間**：除畫面效能量測以單調實時時計外，業務時鐘固定起點 `2026-12-13T00:00:00Z`（t=0），只按案例推進。微秒邊界以 D3 的 UTC 微秒解析度判定。參考 OnlineTestEnvironment 的固定 Clock、推進及同庫重啟。
- **先手**：固定抽籤取小明，準備案例另外固定取小華後重跑，皆由回應確認。雙頁若不能選擇先手，以實際先手／後手識別玩家並使用相同棋序。
- **身分**：小明 A、小華 B、小美 C 各用獨立分頁憑證。Store 案例的測試憑證雜湊由輸入直接給定，A 為 32 個 A1 位元組、B 為 32 個 B1 位元組；房與席 UUID 為該 Store 案例自備不同 UUID。每次新操作使用不同客戶端 UUID，輸入中的 `o1` 等為該案例的 UUID 代號，重送同一代號。房、席、盤及收據中系統生成的識別取自相應公開回應。
- **雙頁**：本機測試服務 8194／5194，Chromium 獨立瀏覽器情境，各頁前景並可獨立隔離連線。畫面驗收使用真應用、真後端。
- **定時處理**：HTTP online context 有每秒評估的參考宣告。直接 Store 案例維持同一隔離庫、不啟動該 context、沒有其他請求；排程行為由明確評估入口另驗。無法排除排程的 HTTP 案例只驗接口結果及首筆讀取可見的保存結果。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 小明等候房 | 原房及 A | A POST P {operationId:o1,nickname:小明}，保留房碼、房席識別 | US1 BE-01 之後 |
| 雙席等候房 | A、B | 小明等候房加 B POST P/join {operationId:o2,code:原房碼,nickname:小華} | US1 BE-02 之後 |
| 空棋局 | A 先手、空盤 | 雙席等候房，A、B 各 POST Q/ready {operationId:o3}、{operationId:o4}，保存 game.id | US1 BE-05 之後 |
| 一手棋局 | A 欄 1、B 第 2 手 | 空棋局由 A POST Q/moves {operationId:o5,gameId:原局,turnNumber:1,columnNumber:1} | US1 BE-09 之後 |
| 雙頁空棋局 | 小明、小華原頁、同房空盤 | 兩頁分別從模式選單線上雙人進房，暱稱小明建房、小華以顯示房碼加入，雙方按「準備」 | US1 FE-01 之後 |
| Store 小明房 | A、K7M4PX | registerRoom 使用環境給定房／席 UUID、暱稱小明、A 測試雜湊、o1、32 個 01 位元組、t=0 | US1 DB-01 之後 |
| Store 雙席房 | A、B | Store 小明房上執行 joinRoom(K7M4PX, B 的輸入席 UUID, 小華, B 測試雜湊, o2, 32 個 02 位元組, t=0) | US1 DB-02 之後 |
| Store 空棋局 | A 先手 | Store 雙席房中依序 ready(原房, A/B 測試雜湊, o3/o4, 分別 32 個 03/04 位元組, t=0, 固定 A 先手) | US1 DB-03 之後 |
| Store 一手棋局 | A 已下第 1 手欄 1 | Store 空棋局外加 play(原房, A 測試雜湊, o5, 32 個 05 位元組, 原局, 1, 1, t=0) 並保留回傳原收據 | US1 DB-04 之後 |
| 對手在線窗口 | A 最後 t=0；B 最後 t=26 | 一手棋局，B 以空 body POST Q/sync，先在 t=4、8、12、16、20、24，再在 t=26；A 不同步。若排程已標示 paused，仍保留原一手 | US1 BE-09 之後 |
| 對手暫離窗口 | A 最後 t=0；B 最後 t=4 | 一手棋局，B 在 t=4 POST Q/sync 空 body，其後雙方無同步 | US1 BE-09 之後 |
| Store 在線窗口 | A=t=0，B=t=26 | Store 一手棋局由 B 的雜湊對原房在 t=4、8、12、16、20、24、26 依序 sync，Clock 依次固定到指定時刻 | US1 DB-05 之後 |
| Store 暫離窗口 | A=t=0，B=t=4 | Store 一手棋局由 B 的雜湊對原房於 t=4 sync 一次 | US1 DB-05 之後 |
| 兩則訊息的一手棋局 | 小明「你好」、小華「收到」 | 一手棋局 t=0，依序 POST Q/messages {operationId:o6,messageText:你好}、{operationId:o7,messageText:收到}，保留兩份收據 | US3 BE-32 之後 |
| 對手在線窗口含訊息 | 原兩則與 A=t=0、B=t=26 | 兩則訊息的一手棋局，按對手在線窗口的時間同步 B | US3 BE-32 之後 |
| 對手暫離窗口含訊息 | 原兩則與 A=t=0、B=t=4 | 兩則訊息的一手棋局，依對手暫離窗口同步 B | US3 BE-32 之後 |

A 最後在線 t=0 時在 t=5 暫離、t=30 到期。若 B 最後在線 t=26，t=30 當下 B 在線；若 B 最後在線 t=4，t=30 當下 B 暫離，t=34 到期。棋序的列由欄內已有棋數加一。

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

「為」或「等於」採精確相等（包含型別），快照只比較列出的欄位；「同一」比對原識別或原收據所有欄位；「維持」比對該欄位輸入前值；「恰好」比對整份集合及筆數（有序項按宣告順序）；「不含」搜索整份已解析內容；棋盤座標欄由左起 1～7、列由底起 1～6；「鎖盤」指七欄皆不可操作；「拒絕」比對狀態碼與有明文依據的錯誤代碼，即使同時有獨立裁定。候選結果集合只接受所列值。
HTTP 路徑用 `P=/api/online/rooms`，`Q=P/{roomId}`，每次以對應角色的 Authorization 發送。時間與欄序表以相對值或公開回應表示。

### US1 與朋友從建房玩到終局


#### DB-01 以公開 Store 建房後讀回原席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止建房成功卻未保存原席。
- **前置條件**：環境「資料庫、時間、身分」。
- **輸入**：registerRoom(測試房 UUID, K7M4PX, A 的輸入席 UUID, 小明, A 的測試憑證雜湊, o1, 32 個 01 位元組, t=0)。
- **觀測通道**：registerRoom 回傳及獨立 members(該房)。
- **預期輸出**：原房與 A 席識別相同；成員恰好小明一席，ready=false、lastSeenAt=t=0。
- **必須不變**：無，房間初次建立。
- **預期 Red**：成功回傳後 members 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 Store 准入後保存第二席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.joinRoom、members
- **意圖**：防止准入回傳成功但沒有保存席位。
- **前置條件**：Fixture「Store 小明房」。
- **輸入**：joinRoom(K7M4PX, B 的輸入席 UUID, 小華, B 的測試憑證雜湊, o2, 32 個 02 位元組, t=0)。
- **觀測通道**：回傳後 members(原房)。
- **預期輸出**：回傳有 B 席，保存 A、B 兩席，兩人 ready=false 且 lastSeenAt=t=0。
- **必須不變**：A 席維持。
- **預期 Red**：回傳 B 成功但重讀時只有 A。
- **需求依據**：FR-001、FR-015

#### DB-03 Store 準備保存唯一空棋局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.ready、savedGame
- **意圖**：防止兩席準備後棋局尚未持久保存。
- **前置條件**：Fixture「Store 雙席房」。
- **輸入**：ready(原房、A 的雜湊、o3、32 個 03 位元組、t=0、固定先手選 A)，B 用其雜湊、o4、32 個 04 位元組隨後執行。
- **觀測通道**：兩操作後分別 savedGame(原房)。
- **預期輸出**：首次無棋局，第二次讀得原房唯一棋局、firstMemberId=A，零手、in_progress。
- **必須不變**：原兩席維持。
- **預期 Red**：兩席準備後讀不到棋局。
- **需求依據**：FR-003、FR-015

#### DB-04 Store 正常落子保存棋步與原收據

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.play、savedGame
- **意圖**：防止 Store 回傳已確認落子但未提交原手。
- **前置條件**：Fixture「Store 空棋局」。
- **輸入**：play(原房、A 的雜湊、o5、32 個 05 位元組、原局 UUID、1、1、t=0)。
- **觀測通道**：回傳及首讀 savedGame。
- **預期輸出**：回傳首手及原收據，原局保存恰好一手、欄 1；棋盤底列欄 1 屬 A。
- **必須不變**：原盤識別與 in_progress 結果維持。
- **預期 Red**：回傳首手但獨立讀取零手。
- **需求依據**：FR-005、FR-015

#### DB-05 Store 同步只保存來訪席時間

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members
- **意圖**：防止 B 同步時也刷新 A 的重連期限。
- **前置條件**：Fixture「Store 一手棋局」。
- **輸入**：在 t=4，sync(原房、B 的雜湊、t=4 的 Clock)。
- **觀測通道**：回傳後 members(原房)。
- **預期輸出**：B 仍在原席且 lastSeenAt=t=4。
- **必須不變**：A 的 lastSeenAt=t=0；原兩席維持。
- **預期 Red**：A 的 lastSeenAt 也變 t=4。
- **需求依據**：FR-010、FR-015

#### BE-01 建房重送保留一席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST P
- **意圖**：防止回應遺失後重送建房而產生第二房。
- **前置條件**：環境「資料庫、身分」。
- **輸入**：A 兩次 POST P，兩次皆 {operationId:o1,nickname:小明}，第一次回應不交給操作者。
- **觀測通道**：比較兩次 HTTP 回應及 members(首個 room.id)。
- **預期輸出**：兩次為 201，同一房、code、席及原收據，成員恰好一席。
- **必須不變**：原房碼與 A 席維持。
- **預期 Red**：第二次 201 指向另一 room.id。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 兩人競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST P/join
- **意圖**：防止併發搶位突破兩席限制。
- **前置條件**：Fixture「小明等候房」。
- **輸入**：B 與 C 併發 POST P/join，{operationId:o2,code:原房碼,nickname:小華} 與 {operationId:o3,code:原房碼,nickname:小美}。
- **觀測通道**：回應與 members(原房)。
- **預期輸出**：回應集合恰好一份 201 及一份 409 ROOM_FULL；成員恰好 A 與 201 的成員，兩人席色不同。
- **必須不變**：A 的席位與房碼維持。
- **預期 Red**：兩份 201 或兩個新席都存入。
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 加入重送保持原席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST P/join
- **意圖**：防止房已滿後把原加入者重送當第三人。
- **前置條件**：Fixture「雙席等候房」。
- **輸入**：B 重送 {operationId:o2,code:原房碼,nickname:小華}。
- **觀測通道**：HTTP 回應及 members(原房)。
- **預期輸出**：201 且 receipt 與首次完全相同。
- **必須不變**：房碼及兩席維持。
- **預期 Red**：重送回 409 ROOM_FULL。
- **需求依據**：FR-016

#### BE-04 同鍵跨房競爭回滾非勝方

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST P/join
- **意圖**：防止操作收據跨房競爭留下第二筆入房變更。
- **前置條件**：Fixture「小明等候房」；B 以 POST P {operationId:o4,nickname:小華} 另建一房。
- **輸入**：C 以同一 o3 與暱稱小美同時對兩個房碼加入。
- **觀測通道**：兩份 HTTP 回應，立即 members(兩房)。
- **預期輸出**：恰好 201 及 409 OPERATION_CONFLICT；僅 201 的房有 C，另一房恰好原主持者一席。
- **必須不變**：兩房主持席維持。
- **預期 Red**：409 的房仍有小美。
- **需求依據**：FR-016

#### BE-05 雙方準備唯一開局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST Q/ready
- **意圖**：防止最後準備和重送各自開出新局。
- **前置條件**：Fixture「雙席等候房」；A 先送 o3 準備。兩席同時準備的獨立執行跳過這個先送步驟。
- **輸入**：B 送 {operationId:o4}，同時 A 重送 {operationId:o3}；B 再重送 o4。 另一執行兩席各首次送原準備操作，同時提交，再重送 B。
- **觀測通道**：HTTP 回應及 savedGame(原房)。
- **預期輸出**：先由 A 準備的執行中，首次 A 為 200、game=null、只有 A ready；先由 A 準備的執行中，B 首次及重送 200、同一收據、playing；6×7 空盤，moveCount=0、turnNumber=1、currentMemberId=firstMemberId；先手依環境選中席，保存同一 game.id。同時首次準備的執行中，最終讀到同一局，B 原快照可為等待或開局；B 重送見開局。A 重送保有原收據，room 可反映交錯當下。
- **必須不變**：原兩席與各自身分維持。
- **預期 Red**：B 重送時 game.id 或先手改變。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 同步讀回原席且房外拒絕

- **類型**：TDD Slice
- **介面／seam**：B3／POST Q/sync
- **意圖**：防止房外身分取得房間快照。
- **前置條件**：Fixture「空棋局」。
- **輸入**：A、B、C 分別以空 body POST Q/sync，C 有房碼及房 UUID。
- **觀測通道**：各 HTTP 回應。
- **預期輸出**：A、B 為 200，同房同局且 youMemberId 各自對應原席；C 為 403 ROOM_FORBIDDEN，整份回應不含棋盤與成員。
- **必須不變**：已確認空盤、先手維持。
- **預期 Red**：C 讀到成員或盤面。
- **需求依據**：FR-004、FR-011、FR-016

#### BE-07 等候房離席清除準備並可補位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST Q/leave
- **意圖**：防止補位後沿用原準備。
- **前置條件**：Fixture「雙席等候房」；A 以 o3 準備。
- **輸入**：B POST Q/leave {operationId:o4} 並重送；C POST P/join {operationId:o5,code:原房碼,nickname:小美}。
- **觀測通道**：離房回應後先 members(原房)，其後重送與加入回應。
- **預期輸出**：離房 200，先讀恰好 A 且 ready=false；重送 200、同一收據、room=null；C 201，原房且 game=null。
- **必須不變**：A 的席位與房碼維持。
- **預期 Red**：B 離開後 A 仍 ready=true。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-08 最後離房使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST Q/leave、POST P/join
- **意圖**：防止空房仍可透過舊房碼加入。
- **前置條件**：Fixture「小明等候房」。
- **輸入**：A POST Q/leave {operationId:o2}，C POST P/join {operationId:o3,code:原房碼,nickname:小美}；獨立空庫以合法未分配房碼 K7M4PX 重跑加入。
- **觀測通道**：離房與加入回應、members(原房)。
- **預期輸出**：離房 200，成員空；兩種加入均 404 ROOM_NOT_FOUND。
- **必須不變**：無，最後席位應被釋出。
- **預期 Red**：C 以舊碼取得 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-09 落子併發重送只生效一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止同一手入庫兩次。
- **前置條件**：Fixture「空棋局」。
- **輸入**：A 同時提交兩份 {operationId:o5,gameId:原局,turnNumber:1,columnNumber:1}。
- **觀測通道**：HTTP 回應；不先同步，讀 savedGame(原房)；再由 B 同步。
- **預期輸出**：兩份 200、同一 receipt；保存恰好第 1 手第 1 欄；棋子在欄 1 列 1，moveCount=1、turnNumber=2、currentMemberId=B，B 同步亦見相同。
- **必須不變**：原局 id、先手及 in_progress 維持。
- **預期 Red**：保存棋步多於一筆或回合換回 A。
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-10 重力讓同欄第二棋疊高

- **類型**：TDD Slice
- **介面／seam**：B2／POST Q/moves
- **意圖**：防止第二手覆蓋底列。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：B 以 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:1} 落子。
- **觀測通道**：HTTP、savedGame(原房)。
- **預期輸出**：200；lastMove.rowNumber=2，底列仍 A，第二列為 B，保存欄序為 1、1，turnNumber=3、currentMemberId=A。
- **必須不變**：原第一手及 in_progress 維持。
- **預期 Red**：第二棋寫到第 1 列。
- **需求依據**：FR-005

#### BE-11 拒絕非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止非當前玩家的請求寫入棋步。
- **前置條件**：Fixture「空棋局」。
- **輸入**：B 送 {operationId:新 UUID,gameId:原局,turnNumber:1,columnNumber:1}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應拒絕但保存序列增加一手。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕過時回合

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止過時回合的請求寫入棋步。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：B 送 {operationId:新 UUID,gameId:原局,turnNumber:1,columnNumber:1}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應拒絕但保存序列增加一手。
- **需求依據**：FR-005、US1-5

#### BE-13 拒絕其他棋局識別

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止其他棋局識別的請求寫入棋步。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：B 送 {operationId:新 UUID,gameId:任一不同於原局的有效 UUID,turnNumber:2,columnNumber:1}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應拒絕但保存序列增加一手。
- **需求依據**：FR-005、US1-5

#### BE-14 拒絕越界欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止越界欄的請求寫入棋步。
- **前置條件**：Fixture「空棋局」。
- **輸入**：A 送 {operationId:新 UUID,gameId:原局,turnNumber:1,columnNumber:0、8 分別執行}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應拒絕但保存序列增加一手。
- **需求依據**：FR-005、US1-5

#### BE-15 拒絕已滿欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止已滿欄的請求寫入棋步。
- **前置條件**：Fixture「空棋局」；以合法欄序 3、3、3、3、3、3 落滿欄 3。
- **輸入**：A 送 {operationId:新 UUID,gameId:原局,turnNumber:7,columnNumber:3}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應拒絕但保存序列增加一手。
- **需求依據**：FR-005、US1-5

#### BE-16 拒絕終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止終局後落子的請求寫入棋步。
- **前置條件**：Fixture「空棋局」；以合法欄序 1、2、1、2、1、2、1 完成直連四。
- **輸入**：B 送 {operationId:新 UUID,gameId:原局,turnNumber:8,columnNumber:1}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應拒絕但保存序列增加一手。
- **需求依據**：FR-005、US1-5

#### BE-17 拒絕房外落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止房外落子的請求寫入棋步。
- **前置條件**：Fixture「空棋局」。
- **輸入**：C 送 {operationId:新 UUID,gameId:原局,turnNumber:1,columnNumber:1}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應拒絕但保存序列增加一手。
- **需求依據**：FR-016

#### BE-18 連四依橫與雙斜向判勝

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止指定方向的連四未終局。
- **前置條件**：Fixture「空棋局」。
- **輸入**：各欄序獨立執行，按先手 A 起輪替、手數從 1，POST Q/moves {operationId:每手新 UUID,gameId:原局,turnNumber:該手, columnNumber:該欄}。欄序 1,1,2,2,3,3,4；5,3,4,7,4,2,3,2,4,1,1,4,5,3；1,3,5,3,2,2,1,2,5,4,1,6,6,1。
- **觀測通道**：每手回應、末手後首讀 savedGame(原房)。
- **預期輸出**：各手 200；末手前均 in_progress；末手 finished、result=connect_four；橫向勝方 A，兩個斜向勝方 B、turnNumber 與 currentMemberId 為 null，保存同結果、勝方與完整有序棋步。
- **必須不變**：原局識別、先手與末手前的棋步維持。
- **預期 Red**：末手未回應及保存應有的終局。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-19 滿盤無連四判和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止無勝方滿盤仍繼續。
- **前置條件**：Fixture「空棋局」。
- **輸入**：各欄序獨立執行，按先手 A 起輪替、手數從 1，POST Q/moves {operationId:每手新 UUID,gameId:原局,turnNumber:該手, columnNumber:該欄}。欄序 7,5,2,3,2,1,4,5,3,5,3,1,6,3,5,7,6,2,3,3,4,2,1,5,6,4,2,2,5,4,4,6,6,6,1,1,1,7,4,7,7,7。
- **觀測通道**：每手回應、末手後首讀 savedGame(原房)。
- **預期輸出**：各手 200；末手前均 in_progress；末手 finished、result=draw、winnerMemberId=null、turnNumber 與 currentMemberId 為 null，保存同結果、勝方與完整有序棋步。
- **必須不變**：原局識別、先手與末手前的棋步維持。
- **預期 Red**：末手未回應及保存應有的終局。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-20 滿盤末手連四優先判勝

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止滿盤同時連四誤判和局。
- **前置條件**：Fixture「空棋局」。
- **輸入**：各欄序獨立執行，按先手 A 起輪替、手數從 1，POST Q/moves {operationId:每手新 UUID,gameId:原局,turnNumber:該手, columnNumber:該欄}。欄序 2,4,1,4,1,7,6,6,2,3,1,6,7,7,5,4,5,1,1,7,7,6,4,1,2,2,7,2,6,6,5,2,3,3,3,5,5,4,3,4,5,3。
- **觀測通道**：每手回應、末手後首讀 savedGame(原房)。
- **預期輸出**：各手 200；末手前均 in_progress；末手 finished、result=connect_four、winnerMemberId=B、turnNumber 與 currentMemberId 為 null，保存同結果、勝方與完整有序棋步。
- **必須不變**：原局識別、先手與末手前的棋步維持。
- **預期 Red**：末手未回應及保存應有的終局。
- **需求依據**：FR-006、FR-015、US1-6

#### FE-01 兩個獨立頁面從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、等候、棋盤
- **意圖**：防止兩個頁面無法完成同一盤確認過的棋局。
- **前置條件**：環境「雙頁、身分、先手」。
- **輸入**：
  1. 小明從「線上雙人」用暱稱小明建立房間；小華用顯示的房碼及暱稱小華加入。
  2. 兩頁各按「準備」。
  3. 由先手起輪替點欄 1、2、1、2、1、2、1。
- **觀測通道**：兩頁操作及各步後渲染的房碼、席位、棋盤、回合與結果。
- **預期輸出**：
  1. 兩頁顯示同一房碼、兩個暱稱及各自座位。
  2. 兩頁同一空盤與先手，先手頁「輪到你了」、後手頁「等待對手落子」，只有先手頁的可落欄按鈕可用。
  3. 每手兩頁所見棋盤與手數一致；在 7 手時兩頁同顯示先手勝、欄 1 底起四顆同色並鎖盤。
- **必須不變**：房碼與兩個原席位維持。
- **預期 Red**：第七手後任一頁未見同一勝方或仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照晚到保留新回合

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤回應
- **意圖**：防止較舊同房狀態使棋盤回退。
- **前置條件**：Fixture「一手棋局」；雙頁已渲染一手，保留同房空盤的已確認同步回應。
- **輸入**：把較低 revision 的原空盤回應延遲至一手回應渲染後才交給同頁。
- **觀測通道**：棋盤、手數、回合提示與欄控制。
- **預期輸出**：收到空盤回應後仍顯示第 1 欄底格、1 手，B 的頁面為「輪到你了」。
- **必須不變**：一手後的棋盤與回合維持。
- **預期 Red**：收到舊回應後顯示空盤或 A 回合。
- **需求依據**：FR-004、US1-4

#### FE-03 模式選單進入既有玩法

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口使既有對戰失去操作能力。
- **前置條件**：環境「雙頁」。
- **輸入**：從選單各開「同機雙人」「人機對戰」；同機按第 1 欄再按第 2 欄；人機在可落子時按第 1 欄。
- **觀測通道**：選單與兩種棋盤。
- **預期輸出**：同機盤新增兩顆不同色、依序輪替；人機顯示玩家及電腦席位，玩家落子後可觀察電腦完成一手。
- **必須不變**：無，兩局皆由畫面新建。
- **預期 Red**：某模式無法開盤或完成一輪。
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤採指定樣式

- **類型**：TDD Slice
- **介面／seam**：F1、F2／等候與棋盤
- **意圖**：防止線上模式缺漏指定的視覺樣式。
- **前置條件**：Fixture「雙頁空棋局」。
- **輸入**：打開線上雙人房間，兩席在第 1、2 欄各下一手。
- **觀測通道**：線上畫面及瀏覽器計算樣式。
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C；字體依 UI §2 的 system-ui、-apple-system、BlinkMacSystemFont、sans-serif。
- **必須不變**：房碼與成員顯示維持。
- **預期 Red**：棋色相同或背景／字體與 UI 規劃不符。
- **需求依據**：FR-018、US1-8

#### FE-05 對手兩秒內看到確認手與新回合

- **類型**：TDD Slice
- **介面／seam**：F2／真雙頁畫面
- **意圖**：防止雙頁已確認落子同步超過本機門檻。
- **前置條件**：Fixture「雙頁空棋局」；環境「雙頁」，無額外延遲，保持兩頁前景連線。
- **輸入**：由先手點第 1 欄，擷取其成功確認時刻；再由後手點第 2 欄，擷取其成功確認時刻。
- **觀測通道**：獨立單調時計，比對各手確認與對手頁渲染出新格及新回合的時刻。
- **預期輸出**：兩手各自確認至對手頁可見新棋與新回合的延遲 ≤ 2 秒。
- **必須不變**：原房及兩席維持。
- **預期 Red**：有一手到 2 秒時對手仍未看見新棋或回合。
- **需求依據**：NFR-001、SC-002

#### FE-06 滿席與失效房碼顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入表單
- **意圖**：防止拒絕加入時不顯示對應原因。
- **前置條件**：Fixture「雙席等候房」；另由單席房最後成員離房取得失效碼。
- **輸入**：小美各用兩個房碼，在「線上雙人」輸入暱稱小美並按「加入房間」。
- **觀測通道**：入房表單。
- **預期輸出**：滿席顯示「房間已滿」，失效碼顯示「找不到房間，或房碼已失效」。
- **必須不變**：原有兩席維持。
- **預期 Red**：拒絕後沒有原因或兩類顯示相同原因。
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局


#### DB-06 直接定時評估保存期限當時的勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止停機跨兩席期限後把已生效逾時勝利改判作廢。
- **前置條件**：Fixture「Store 在線窗口」；HTTP 服務在 t=26 後停止，同庫無其他寫入者。
- **輸入**：在 t=57 以該時點 Clock 呼叫 assessRooms，另外重跑 t=30 準時版本。
- **觀測通道**：評估完成後先 savedGame(原房)，再 members(原房)。
- **預期輸出**：兩次均保存 timeout，勝方 B；t=30 當下 B 最後在線只經過 4 秒。
- **必須不變**：棋步與 A=t=0、B=t=26 的最後在線維持。
- **預期 Red**：延後版本保存 void 或 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 直接落子拒絕仍保存到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止到期落子拒絕回滾應先保存的逾時勝負。
- **前置條件**：Fixture「Store 在線窗口」；同一隔離庫，全程未啟動 HTTP 或排程。B 是當前玩家。
- **輸入**：t=30，B 的 tokenHash、o6、32 個 06 位元組、原局、第 2 手第 2 欄及當前時間呼叫 play；另一案例資料改用到期的 A 同樣送出第 2 手。
- **觀測通道**：操作回傳或拒絕後，不開 HTTP，先讀 savedGame(原房) 再讀 members(原房)。
- **預期輸出**：兩個發起者均未落子；首次唯讀即得 timeout、勝方 B。
- **必須不變**：原一手與 A=t=0、B=t=26 的最後在線維持。
- **預期 Red**：拒絕但首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016

#### DB-08 直接離開保留先前生效逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止在線對手主動離開覆寫已生效逾時勝負。
- **前置條件**：Fixture「Store 在線窗口」；同一隔離庫，全程未啟動 HTTP 或排程。
- **輸入**：B 在 t=30 用原房、其 tokenHash、o6、32 個 06 位元組及 Clock 呼叫 leave。
- **觀測通道**：回傳後先讀 savedGame，再讀 members。
- **預期輸出**：保留 timeout、勝方 B；B 釋出席位。
- **必須不變**：既有一手維持，A 的最後在線維持 t=0。
- **預期 Red**：保存 resignation，勝方改為 A。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-09 直接離開觸發暫離對手認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止仍可重連的暫離席位直接離房被錯當返回而獲勝。
- **前置條件**：Fixture「Store 暫離窗口」；同一隔離庫，全程未啟動 HTTP 或排程。
- **輸入**：B 在 t=33 以原房、其 tokenHash、o6、32 個 06 位元組及 Clock 呼叫 leave。
- **觀測通道**：操作後首讀 savedGame，再讀 members。
- **預期輸出**：保存 resignation、勝方已到期的 A，B 釋位，A 最後在線 t=0。
- **必須不變**：一手棋步維持。
- **預期 Red**：保存 timeout 且 B 勝，或仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-10 直接同步只刷新可返回席

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止已到期席位同步重設在線期限。
- **前置條件**：Fixture「Store 暫離窗口」；同一隔離庫，全程未啟動 HTTP 或排程。
- **輸入**：A 在 t=30 用原房、A 的 tokenHash 和 Clock 呼叫 sync；在獨立資料改由 B 在 t=33 以原身分 sync。
- **觀測通道**：回傳後先 members 和 savedGame。
- **預期輸出**：A 案最後在線仍 t=0，棋局仍 in_progress；B 案最後在線改為 t=33，保存 timeout 且 B 勝。
- **必須不變**：兩案均維持 A 的最後在線與已確認一手。
- **預期 Red**：A 同步後 lastSeenAt 變 t=30。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-11 到期席直接離房遭拒仍先保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止到期席位離房拒絕時一起回滾已生效裁定。
- **前置條件**：Fixture「Store 在線窗口」；同一隔離庫，全程未啟動 HTTP 或排程。
- **輸入**：在 t=30 用 A 原房 UUID、A 的 tokenHash、o6、32 個 06 位元組與受控 Clock 呼叫 leave。
- **觀測通道**：操作拒絕後先 savedGame，再 members；期間不呼叫 assessRooms 或同步。
- **預期輸出**：A 未離席，仍可從 members 讀到。首讀保存 timeout、B 勝。
- **必須不變**：原一手及兩方最後在線 A=t=0、B=t=26 維持。
- **預期 Red**：拒絕後仍 in_progress 或 A 被移出。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-12 到期重播已確認落子須先保存裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止收據快取提早返回而漏存已生效逾時。
- **前置條件**：Fixture「Store 在線窗口」，保留首手 Store 回傳收據，全程未啟動 HTTP 或排程。
- **輸入**：t=30 用 A 同一 tokenHash、o5、原 32 個 05 位元組、原局、第 1 手第 1 欄與當下時間呼叫 play；同一資料另在 t=57 執行。
- **觀測通道**：比較 Store 公開回傳的 receiptData 與首手收據的共同欄位；回傳後第一觀測 savedGame，再 members。
- **預期輸出**：原命令結果可重取，棋步、房席、gameId 與原結果相等；最先讀取已保存 timeout、B 勝，t=57 亦同。
- **必須不變**：原一手、A=t=0、B=t=26 最後在線維持。
- **預期 Red**：回傳原棋步卻保存 in_progress、void 或續期。
- **需求依據**：FR-010、FR-016

#### DB-13 背景評估在兩席到期後保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止仍有期限但暫離者未返回時被誤判勝方。
- **前置條件**：Fixture「Store 暫離窗口」；同一隔離庫，全程未啟動 HTTP 或排程。
- **輸入**：t=30 呼叫 assessRooms，於 t=34 再呼叫。
- **觀測通道**：每次公開操作返回後首讀 savedGame、members，期間沒有同步。
- **預期輸出**：t=30 仍 in_progress、winner=null；t=34 保存 void、winner=null。
- **必須不變**：已確認一手及最後在線 A=t=0、B=t=4 維持。
- **預期 Red**：t=30 就保存 timeout 或 t=34 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 直接落子不使剩餘暫離席返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止把暫離對手落子當成同步返回而判其勝。
- **前置條件**：Fixture「Store 暫離窗口」；同一隔離庫，全程未啟動 HTTP 或排程。
- **輸入**：B 在 t=33 用原房、B 的 tokenHash、o6、32 個 06 位元組、原局、第 2 手第 2 欄和目前時間呼叫 play。
- **觀測通道**：拒絕後首讀 savedGame 與 members，再於 t=34 呼叫 assessRooms 後讀 savedGame。
- **預期輸出**：首讀只一手且仍 in_progress；後讀 void、無勝方。
- **必須不變**：首讀 B=t=4、A=t=0 最後在線維持，原棋步維持。
- **預期 Red**：B=t=33 續期或棋局提前判 B 勝。
- **需求依據**：FR-005、FR-009、FR-010

#### BE-21 5 秒門檻拒絕仍在線對手的落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D3／POST Q/moves、POST Q/sync
- **意圖**：防止在暫離生效後仍接受當前玩家落子。
- **前置條件**：Fixture「一手棋局」；B 在 t=4 同步，A 從 t=0 起不再同步。
- **輸入**：B 以 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:2} 分別在 t=4.999999、5、5.000001 獨立送出。
- **觀測通道**：落子 HTTP、首讀 savedGame、members，必要時再由 B 同步看 paused。
- **預期輸出**：前一案 200、有第 2 手；後兩案 409 GAME_PAUSED、僅一手、B 同步見 paused；落子不更新 B 最後在線 t=4。
- **必須不變**：第 1 手與未終局的結果維持。
- **預期 Red**：t=5 仍 200 且保存第二手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-22 29.999999 秒原憑證同庫重啟續局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/sync
- **意圖**：防止重啟消失已確認棋步或原席。
- **前置條件**：Fixture「對手在線窗口」；在 t=26 停止 HTTP，用原資料庫啟動新服務。
- **輸入**：A 在 t=29.999999 發 POST Q/sync 空 body。
- **觀測通道**：HTTP 回應、members 與 savedGame。
- **預期輸出**：200、playing、canAct=true、原 A 席、原房、原局；欄 1 列 1 是 A、moveCount=1、turnNumber=2、currentMemberId=B，A 最後在線為 t=29.999999、B 為 t=26。
- **必須不變**：原房、雙席、一手棋、輪替與 in_progress 維持。
- **預期 Red**：服務重啟後只回空盤或無法找回 A。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-23 對局中主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST Q/leave
- **意圖**：防止對局離開後無法對手獲勝。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：同 t=0 A 送 {operationId:o6} 到 POST Q/leave，再重送原請求。
- **觀測通道**：首次離房後立即 savedGame，接著重送與 B 同步。
- **預期輸出**：首次及重送皆 200、同一收據；重送 room=null；首讀 resignation、B 勝；B 同步 finished、無下一手。
- **必須不變**：棋步與手數維持一手。
- **預期 Red**：離房成功後仍 in_progress，或 B 看不到自己獲勝。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-24 到期席位拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST Q/moves
- **意圖**：防止以不合資格的操作改動棋局。
- **前置條件**：Fixture「對手在線窗口」。
- **輸入**：A 在 t=30 送 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、勝方 B。原成員未離席，lastSeenAt 不更新。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：結果與 timeout、勝方 B 不同，或新增一手。
- **需求依據**：FR-005、FR-010、FR-016

#### BE-25 未到期當前者的落子受逾時終局阻擋

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST Q/moves
- **意圖**：防止以不合資格的操作改動棋局。
- **前置條件**：Fixture「對手在線窗口」。
- **輸入**：B 在 t=30 送 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
- **預期輸出**：409 GAME_FINISHED；保存 timeout、勝方 B。原成員未離席，lastSeenAt 不更新。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：結果與 timeout、勝方 B 不同，或新增一手。
- **需求依據**：FR-005、FR-010、FR-016

#### BE-26 到期者離開遭拒

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/leave
- **意圖**：防止以不合資格的操作改動棋局。
- **前置條件**：Fixture「對手在線窗口」。
- **輸入**：A 在 t=30 送 {operationId:o6}。
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、勝方 B。原成員未離席，lastSeenAt 不更新。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：結果與 timeout、勝方 B 不同，或新增一手。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-27 在線勝方離開不改逾時

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/leave
- **意圖**：防止把先前生效的逾時勝負改成認輸。
- **前置條件**：Fixture「對手在線窗口」。
- **輸入**：B 在 t=30 送 {operationId:o6}。
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
- **預期輸出**：200，離房生效；保存 timeout、勝方 B。成功離房者從有效成員移除。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：結果與 timeout、勝方 B 不同，或新增一手。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-28 暫離對手直接離開仍算認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/leave
- **意圖**：防止把離房當成同步返回。
- **前置條件**：Fixture「對手暫離窗口」。
- **輸入**：B 在 t=33 送 {operationId:o6}。
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
- **預期輸出**：200，離房生效；保存 resignation、勝方 A。成功離房者從有效成員移除。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：結果與 resignation、勝方 A 不同，或新增一手。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-29 暫離對手仍有期限時到期者不能離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/leave
- **意圖**：防止以不合資格的操作改動棋局。
- **前置條件**：Fixture「對手暫離窗口」。
- **輸入**：A 在 t=30 送 {operationId:o6}。
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 in_progress，勝方 null。原成員未離席，lastSeenAt 不更新。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：結果與 in_progress，勝方 null 不同，或新增一手。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-30 到期者只讀等待與後續裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST Q/sync
- **意圖**：防止到期回覆延展期限或在對手仍暫離時搶先判勝。
- **前置條件**：Fixture「對手暫離窗口」。
- **輸入**：A 在 t=30 以空 body 同步；獨立執行 1：B 在 t=33 同步。獨立執行 2：B 不回，A 在 t=34 再同步。
- **觀測通道**：每次 HTTP 後首讀 savedGame、members。
- **預期輸出**：A t=30 為 200、paused、canAct=false、A expired，保存 in_progress。執行 1 得 finished、timeout、B 勝，B 最後在線 t=33。執行 2 得 finished、void、無勝方，兩席最後在線仍 t=0、t=4。
- **必須不變**：原一手及到期 A 的最後在線維持。
- **預期 Red**：A t=30 續期，或第二席到期後仍 paused。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### BE-31 到期原成功命令重取收據

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1、D2、D3／HTTP 原命令重送
- **意圖**：防止到期攔截吞掉本人原成功收據。
- **前置條件**：Fixture「對手在線窗口」及「對手暫離窗口」；保留 A 建房、準備、首手的回應。加入重播獨立以「空棋局」建立，A 先下第 1 手；令 B 自 t=0 不同步，由 A 在 t=4 並按對應窗口續接同步，使 B 到期。保留 B 的加入回應。
- **輸入**：在 t=30 由到期席各自以原憑證重送原建房、加入、準備、落子請求，每種操作與窗口獨立執行。
- **觀測通道**：原始與重送 HTTP；回應後首讀 savedGame、members，不先發同步。
- **預期輸出**：HTTP 與 receipt 等於原成功結果（建房／加入 201，準備／落子 200）；room.canAct=false、messages=[]；在線窗口 room.status=finished、timeout 勝方為未過期的在線席；暫離窗口 room.status=paused、保存 in_progress。
- **必須不變**：原一手、兩席最後在線及原收據維持。
- **預期 Red**：送回到期錯誤、帶回可操作快照、增加棋步或重設時間。
- **需求依據**：FR-010、FR-013、FR-016

#### FE-07 一手後原頁離線續局及逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／原頁、斷線與重整
- **意圖**：防止玩家重整後回不到原座位並遺失最後棋步。
- **前置條件**：Fixture「雙頁空棋局」；兩個獨立情境各自重建。
- **輸入**：
  1. 先手落第 1 欄並確認，隔離先手分頁連線，在兩頁最後在線基準上推進到先手恰滿 5 秒；另一頁維持在線。
  2. 情境一在先手滿 29 秒重開連線並重整原分頁；情境二保持隔離直到先手滿 30 秒。
- **觀測通道**：兩頁所見棋盤、席位、手數、回合、等待和終局。
- **預期輸出**：
  1. 在線頁顯示「等待重連」，一手棋盤保留且鎖盤。
  2. 情境一回原席、一手棋盤與後手回合並恢復操作；情境二在線頁顯示對手重連逾時、本人獲勝並鎖盤。
- **必須不變**：原房與已確認棋步維持。
- **預期 Red**：在期限內返回出現新席位或空盤。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 離開確認後對手看見認輸終局

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止認輸後對手畫面仍可操作。
- **前置條件**：Fixture「雙頁空棋局」。
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華頁結果與各欄控制。
- **預期輸出**：顯示「小華獲勝。小明已認輸」並鎖盤。
- **必須不變**：原空棋盤維持。
- **預期 Red**：小華頁仍顯示行棋回合。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息


#### BE-32 同房訊息重啟讀回順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET Q/messages
- **意圖**：防止重啟遺失房內訊息或作者。
- **前置條件**：Fixture「一手棋局」，t=0。
- **輸入**：A 以 {operationId:o6,messageText:你好} 和 B 以 {operationId:o7,messageText:收到} 依序 POST，停 HTTP 並用同庫重啟，A、B GET。
- **觀測通道**：每個 HTTP 回應、兩份清單及 savedGame。
- **預期輸出**：兩次送出 200；兩份清單恰好序號 1 小明「你好」、序號 2 小華「收到」，senderMemberId 各等於原席。
- **必須不變**：棋步、結果與原席維持；回合仍屬 B。
- **預期 Red**：重啟後清單遺失、逆序或作者錯位。
- **需求依據**：FR-012、FR-015、SC-004、SC-005、US3-1

#### BE-33 同一訊息併發重送一次保存

- **類型**：TDD Slice
- **介面／seam**：B4、D1、D4／POST、GET Q/messages
- **意圖**：防止相同操作被存兩筆。
- **前置條件**：Fixture「兩則訊息的一手棋局」。
- **輸入**：B 同時重送兩份 {operationId:o7,messageText:收到}。
- **觀測通道**：兩次 HTTP、B 先 GET 清單、再 savedGame。
- **預期輸出**：兩份 200、原 receipt 相同，清單恰好原序號 1、2 的訊息。
- **必須不變**：棋步與結果維持。
- **預期 Red**：清單出現第二則「收到」。
- **需求依據**：FR-012、FR-016

#### BE-34 並行新訊息配置不同次序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET Q/messages
- **意圖**：防止並行合法新訊息相互覆蓋。
- **前置條件**：Fixture「兩則訊息的一手棋局」。
- **輸入**：A 送 {operationId:o8,messageText:左}，B 同時送 {operationId:o9,messageText:右}。
- **觀測通道**：兩份 HTTP，A 與 B 各 GET。
- **預期輸出**：兩份 200，兩份清單相同，原訊息後恰有序號 3、4，文字集合恰好「左」「右」，原發送者及收據序號對得上。
- **必須不變**：前兩則順序、棋步與結果維持。
- **預期 Red**：兩次成功卻有一筆缺失或序號重複。
- **需求依據**：FR-012、FR-015、FR-016

#### BE-35 房外拒絕讀寫

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET Q/messages
- **意圖**：防止持房碼訪客窺見或寫入房內訊息。
- **前置條件**：Fixture「兩則訊息的一手棋局」；C 有房碼與房 UUID。
- **輸入**：C GET Q/messages，並以 {operationId:o8,messageText:訪客} POST，兩操作獨立重跑。
- **觀測通道**：C 的 HTTP 回應；A 首次 GET 清單。
- **預期輸出**：讀寫均 403 ROOM_FORBIDDEN；回應不含清單及任何房內訊息。
- **必須不變**：原兩筆內容與順序維持。
- **預期 Red**：訪客拿到一則原文或清單多一則「訪客」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-36 拒絕純空白而保留清單

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET Q/messages
- **意圖**：防止空白被保存為訊息。
- **前置條件**：Fixture「兩則訊息的一手棋局」。
- **輸入**：A 送 {operationId:o8,messageText:"  "}。
- **觀測通道**：HTTP 與 A 首次 GET 清單。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：既有兩則訊息內容與序號維持。
- **預期 Red**：空白訊息列入清單。
- **需求依據**：FR-013、US3-2

#### BE-37 字數按 Unicode 碼位計算

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET Q/messages
- **意圖**：防止以編碼單元誤判字數上限。
- **前置條件**：Fixture「兩則訊息的一手棋局」。
- **輸入**：獨立送出 99、100、101 個 U+1F600 無分隔，以 A 的 {operationId:o8,messageText:該字串}。
- **觀測通道**：HTTP 與 A 首次 GET 清單。
- **預期輸出**：99、100 碼位均 200，原樣列為第 3 則；101 為 400 MESSAGE_TOO_LONG，清單仍恰好兩則。
- **必須不變**：原兩則內容與序號維持。
- **預期 Red**：100 個 emoji 被拒絕或 101 個被保存。
- **需求依據**：FR-013、US3-2

#### BE-38 到期新發訊拒絕並保存裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止過期的訊息操作略過必要裁定。
- **前置條件**：Fixture「對手在線窗口含訊息」。
- **輸入**：A 在 t=30 送 POST Q/messages，{operationId:o8,messageText:太遲}。
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、B 勝。清單仍兩筆。
- **必須不變**：403 正確，但首讀仍 in_progress，或清單意外多一則。
- **預期 Red**：收到回應時已保存結果、原收據、權限或訊息與預期不同。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-39 在線席發訊保留已生效逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止發訊回覆延後既有裁定。
- **前置條件**：Fixture「對手在線窗口含訊息」。
- **輸入**：B 在 t=30 送 POST Q/messages，{operationId:o8,messageText:已到期}。
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：200、room.status=finished、room.game.result=timeout、勝方 B；保存同結果。清單加一筆 B「已到期」。
- **必須不變**：200 且新訊息已存，首讀卻仍 in_progress。
- **預期 Red**：收到回應時已保存結果、原收據、權限或訊息與預期不同。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-40 仍有期限的暫離席發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止將暫離席的發訊誤計為同步。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：B 在 t=33 送 POST Q/messages，{operationId:o8,messageText:仍在等待}。
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：200、room.status=paused；保存 in_progress、勝方 null。清單加一筆 B「仍在等待」。
- **必須不變**：200 且正確保存訊息，B 的最後在線卻變 t=33。
- **預期 Red**：收到回應時已保存結果、原收據、權限或訊息與預期不同。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-41 到期本人重播只取原聊天收據

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止原收據重播授予到期席聊天讀寫權。
- **前置條件**：Fixture「對手在線窗口含訊息」。
- **輸入**：A 在 t=30 送 POST Q/messages，{operationId:o6,messageText:你好}。
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：200、receipt 等於原成功收據且 message 是 A「你好」；room.canAct=false、room.messages=[]、finished、timeout、勝方 B；保存同結果。清單仍兩筆。
- **必須不變**：原收據可取，但首讀仍 in_progress 或快照洩漏 B 的文字。
- **預期 Red**：收到回應時已保存結果、原收據、權限或訊息與預期不同。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-42 等待裁定時的到期重播也限制快照

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止原收據重播授予到期席聊天讀寫權。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：A 在 t=30 送 POST Q/messages，{operationId:o6,messageText:你好}。
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：200、原 receipt、room.canAct=false、room.messages=[]、paused；保存 in_progress、勝方 null。清單仍兩筆。
- **必須不變**：回傳原收據，但 room.messages 含另一席的訊息或 canAct=true。
- **預期 Red**：收到回應時已保存結果、原收據、權限或訊息與預期不同。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-43 到期後拒讀清單且同步無訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／GET Q/messages
- **意圖**：防止到期者仍讀到房內對話。
- **前置條件**：Fixture「對手暫離窗口含訊息」，另依「對手在線窗口含訊息」獨立重跑。
- **輸入**：A 在 t=30 送 GET Q/messages，無 body。
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。 隨後 A 同步觀測受限快照。
- **預期輸出**：GET 403 ROOM_FORBIDDEN，整份回應不含原訊息；其後 A 同步 200、canAct=false、messages=[]；暫離窗口 paused，在線窗口 finished、timeout、B 勝。B 的清單仍兩筆。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：FR-010、FR-013
- **需求依據**：FR-010、FR-013、FR-016

#### FE-09 兩位玩家交換訊息及原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／房內聊天與原頁
- **意圖**：防止重整後漏掉或改寫同房已確認訊息。
- **前置條件**：Fixture「雙頁空棋局」；第三個情境使用小美的獨立憑證。
- **輸入**：
  1. 先手在第 1 欄下一手，然後送「你好」。
  2. 小華送「<b>將軍</b>」。
  3. 重整小明原分頁；小美使用房碼嘗試進入同一房間。
- **觀測通道**：兩位原成員畫面與小美畫面，對照棋盤及回合。
- **預期輸出**：
  1. 兩頁皆見小明「你好」。
  2. 兩頁依序見小明「你好」、小華「<b>將軍</b>」，第二則可讀文字恰為原字串。
  3. 小明仍見同一序列與原席；小美可見該房的訊息恰好 0 則。
- **必須不變**：傳送及重整均維持一手棋盤與同一回合。
- **預期 Red**：重整清掉原訊息、解讀標記成元素或房外頁面可見訊息。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-3

#### FE-10 聊天無效輸入顯示原因並保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止無效輸入讓使用者失去草稿與可理解的回饋。
- **前置條件**：Fixture「雙頁空棋局」。
- **輸入**：小明輸入兩個空格後傳送，另一獨立情境輸入 101 個「好」傳送。
- **觀測通道**：原頁輸入區、提示、原清單。
- **預期輸出**：分別顯示「請輸入訊息」和「訊息最多 100 字」，保留中止送出的原草稿。
- **必須不變**：原訊息清單維持。
- **預期 Red**：錯誤無提示或草稿清空。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機已確認落子至對手看見該手及新回合 ≤ 2 秒 | TDD Slice | FE-05 | 每次個別量測均可直接斷言，規格無統計比例門檻 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、DB-02、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-08、FE-06 |
| FR-003 | US1 | DB-03、BE-05、FE-01 |
| FR-004 | US1 | BE-06、BE-09、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、DB-07、DB-14、BE-21、BE-24、BE-25 |
| FR-006 | US1 | BE-18、BE-19、BE-20、FE-01 |
| FR-007 | US1 | BE-07、BE-08 |
| FR-008 | US2 | DB-08、DB-09、DB-11、BE-23、BE-26、BE-27、BE-28、BE-29、FE-08 |
| FR-009 | US2 | DB-14、BE-21、BE-30、FE-07 |
| FR-010 | US1、US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、BE-21、BE-22、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、FE-07、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43 |
| FR-011 | US1、US2 | BE-06、DB-10、BE-22、FE-07 |
| FR-012 | US3 | BE-32、BE-33、BE-34、FE-09 |
| FR-013 | US2、US3 | BE-31、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、FE-09、FE-10 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-05、BE-18、BE-19、BE-20、DB-06、DB-10、DB-13、BE-22、BE-30、FE-07、BE-32、BE-34、FE-09 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-06、BE-07、BE-09、BE-17、DB-07、DB-08、DB-09、DB-11、DB-12、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-31、BE-33、BE-34、BE-35、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | BE-09 |
| SC-004 | US3 | BE-32、FE-09 |
| SC-005 | US3 | BE-32、BE-35、FE-09 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-02、BE-08、FE-06 |
| US1-3 | US1 | BE-05、FE-01 |
| US1-4 | US1 | BE-09、FE-01、FE-02 |
| US1-5 | US1 | BE-11、BE-12、BE-13、BE-14、BE-15、BE-16 |
| US1-6 | US1 | BE-18、BE-19、BE-20、FE-01 |
| US1-7 | US1 | BE-07、BE-08 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | BE-23、FE-08 |
| US2-2 | US2 | BE-21、FE-07 |
| US2-3 | US2 | BE-22、FE-07 |
| US2-4 | US2 | DB-06、DB-10、DB-13、BE-30、FE-07 |
| US3-1 | US3 | BE-32、FE-09 |
| US3-2 | US3 | BE-35、BE-36、BE-37、FE-10 |
| US3-3 | US3 | FE-09 |

只由後端驗證的項目由交易、拒絕回應、期限或併發結果決定，前端僅觀察合法畫面。NFR-001、SC-002 只由前端執行，因門檻以畫面渲染為終點。FR-017、FR-018 屬模式入口及計算樣式，由前端驗證。

## 風險與未涵蓋

- 參考應用無法在目前目錄執行。research.md §3–4 與 OnlineTestEnvironment 宣告提供隔離資料庫、業務時鐘及重啟方式。排程在 online context 的參考宣告為每秒評估；調整時鐘不保證排程停用。正式落實測試時須證實注入時鐘及排程啟用情形。
- HTTP 期限與重播案例保留角色、授權、回應代碼、快照和同庫首讀。當排程已先寫入，回應前可見的結果不能證明是哪個 HTTP 命令負責寫入。資料庫案例以無 HTTP context 的 Store 命令和唯讀首觀測驗證所列操作與時間，但參考宣告的交易效果仍待案例實作。
- 聊天無可確認的公開 Store／Service 命令或隔離排程的 HTTP 設定。聊天回應、清單、持久狀態和不續期可驗證；命令獨立完成期限裁定的歸因待有可控制的背景執行或可證明交易先後的公開能力。
- 參考材料缺少可重現的資料存取故障注入點，無法證明每個中途失敗位置都沒有留下部分寫入；回應遺失後重送、雙寫競爭與唯讀首觀測提供已規劃的可見保護。
- AI 的既有策略及精確拒絕訊息若未見於規格、合約或 UI 規劃，只驗模式可操作、回應分類及可理解提示。

### 公開候選比較與首次觀測

| 保護及案例 | 執行與歸因選擇 | 排除候選及保留範圍 |
| --- | --- | --- |
| 房間准入、準備及空房，DB-01～05、BE-01～08 | REGISTER 和 HTTP 准入後 members／savedGame 首讀，競爭以實際提交筆數驗證 | Service.create／join／ready 是可能的正式入口，但 HTTP 加上首讀已可辨識；Store.createRoom、addMember、createGame 直接寫子集合，無等價收據、權限或交易證據 |
| 一手、非法落子、連四及晚到，BE-09～20、FE-01～02 | HTTP 落子後先 savedGame；棋盤重建交叉核對公開回應 | Service.play 和 Store.play 皆可執行命令，Domain.play 只演算，addMove 只寫棋步。HTTP 的固定時間無逾時污染，已可抓到拒絕仍寫入及多寫，沿用既有案例。同步只用於其後的可見狀態 |
| 期限與定時處理，DB-06、DB-13、BE-30 | 無 HTTP context 直接 Store.assessRooms，分在線當時與仍暫離後二次到期，逐次首讀保存 | Scheduler 經服務評估可造成相同寫入；Service.assessRooms 由排程引用，無可證獨立接線。HTTP sync、Store.sync、會評估期限的落子、離房、發訊和原命令重播皆可能先寫入；Domain.evaluate 不能保存 |
| 到期本人與未逾時當前者落子，DB-07、DB-14、BE-21、BE-24～25 | Store.play 接 tokenHash、原局、手數、欄及時間，在同庫無其他寫入者執行。角色分為已過期本人、仍在線輪到的 B、仍暫離輪到的 B；savedGame／members 先讀 | Service.play 保留 Bearer 入口但獨立建構與控制依據不足；Domain.play／evaluate、Store.addMove 無完整期限交易。HTTP 保留 403／409 及整合結果；DB-14 先觀察到未回歸，再推進到第二席界線，避免定時評估修正第一個反例 |
| 在線勝方離房、到期本人離房、待返回者直接離房，DB-08～05、DB-11、BE-23、BE-26～29 | Store.leave 用原身分雜湊與受控 Clock；首讀分辨 timeout B、resignation A、拒絕但正確裁定 | Service.leave／HTTP 保留對外契約；Domain.resign 或 finish 無期限、原身分及提交。members 會濾掉離席者，無法讀取已離開席原時間；DB-09 以首個勝方／結果攔下「把該角色當返回並誤判勝」；若錯誤只更新離席者不可見時間且仍判對，現有通道無法驗證 |
| 到期本人同步、期限內恢復及 B 返回，DB-10、BE-22、BE-30、FE-07 | Store.sync 比對兩席 lastSeenAt，HTTP 保留原憑證、重啟、受限及 UI；DB-10 在無排程情況首讀，分本人到期與本人可回來 | Domain.checkIn 只有運算；Service.sync 的建構與排程獨立證據不足；HTTP 後再同步會使檢查讀取與確認在線混在一起 |
| 本人原成功命令重播，DB-12、BE-31、BE-41～42 | Store.play 對原落子收據、時間與提交做隔離，HTTP 檢查所有適用的原成功命令、快照遮罩與狀態碼，依在線／暫離窗口各測 | Store.registerRoom、joinRoom、ready 與同名 Service 命令有正常操作宣告，但無證據表明其重播支路具備同樣期限評估與有效回傳型別，不能用落子證明其他命令各自寫入。原成功離房重播的 room=null 由 BE-07、BE-23 驗證 |
| 發訊時間競合與隔離，BE-38～43 | 保留具期限資格的 B、到期 A、重播 A 和唯讀 A 各自的 HTTP；先存取唯讀 Store，再讀有權 B 清單。首讀可發現「拒絕但未保存」及「草率續期」的可見反例 | Store 或 Service 無聊天等價操作，Store.assessRooms、同步、排程可補寫裁定，無法排除後者。GET 合約只讀聊天，不作期限保存歸因；在需等到第二期限以前保留會員時間首讀 |
| 送出純文字及保存排序，BE-32～37、FE-09～10 | 真 HTTP 命令配合 GET 無副作用首讀、重啟後同庫讀取和畫面觀測 | 單用同步可遮蓋最後在線錯誤；單用畫面快取可掩蓋保存遺失，兩者均不能代替 GET |
