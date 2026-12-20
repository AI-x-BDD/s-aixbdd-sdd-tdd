# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[spec.md](./spec.md)、[plan.md](./plan.md)、[techstack.md](./techstack.md)、[research.md](./research.md)、[HTTP 合約](./contracts/openapi.yaml)、[資料模型](./data/data-model.dbml)、[UI 規劃](./ui/plan.md)。期限裁定依 OpenAPI info.description，在受影響操作回應前提交，拒絕也須保存；落子拒絕時棋盤與手數不變，結果可因獨立期限規則改變。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單，依 spec.md 的 Out of Scope 排除。所有編號需求均規劃案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 提供入房、準備、行棋與同步 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 以已確認一手的原房驗證期限、離房與恢復 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 以已開局房驗證聊天，沿用期限時序驗證聊天不續期及拒絕時裁定 |

- 各案例重新建置資料。最早可用位置是依賴的行為已建立的位置。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3 O1/O5、§4–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3 O2、§4–5 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3、§4–5 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` info.description、syncRoom、leaveRoom | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` info.description、sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4，驗證 Store、公開規則及真實 HTTP | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Playwright Chromium 雙頁與實際後端；Node 狀態測試作為前端同步規則補充 | `npm --prefix connect-four/frontend run test:e2e`；`npm --prefix connect-four/frontend test` |

HTTP 欄位依目前合約。Store 的參數與唯讀性依 research.md §3–4 及參考宣告；參考服務 DTO 欄位僅供接線能力判斷。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.createRoom/addMember/registerRoom/joinRoom/ready`、`members(roomId)` | D1 | 席位與收據原子性、重送、滿席與準備持久化 | Bearer 解析、HTTP 狀態與 UI |
| `OnlineRoomStore.createGame/addMove/play`、`moves(gameId)`、`savedGame(roomId)` | D2 | 檢查合法棋步、競態、終局與提交；兩個查詢僅 SELECT，首次讀取可驗證保存 | HTTP 或畫面接線 |
| `OnlineRoomStore.sync/leave/assessRooms`、`members(roomId)` | D3、D2 | 以注入時間區分報到、離房、背景裁定及不續期；members 唯讀 | 定時器接線及 Bearer |
| `OnlineRoom.evaluate/checkIn/play/resign/finish/snapshot` | B2、B3 | 規則計算與記憶體變換 | 交易提交、會員驗證及 HTTP |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 真實認證、最後一席、重送的收據及唯一開局 | UI 提示與按鈕 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 合法輪替、權限、拒絕原因及落子回應 | 背景可能先完成裁定；需首次唯讀及獨立對照 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 真實身分、恢復、期限及離房合約 | sync 可改寫時間及補裁定，不能當首次唯讀證據 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 訊息、順序、真 MySQL 重啟恢復；GET 不續期、不裁定 | 定時工作的寫入來源及 UI 文字節點 |
| 首頁的模式、建房、加入及準備；棋盤各欄與結果 | F1、F2 | 導航、同步、舊版本、回合及配色 | 資料交易、競態全面檢查 |
| 原分頁重整、恢復、等待重連、離開房間 | F3 | 原位返回、鎖盤、裁定呈現 | 定時工作和請求誰先寫入 |
| 聊天輸入、送出及清單 | F4 | 排序、錯誤、原樣文字 | 保存交易及 API 房外授權 |

### 期限裁定的候選邊界

- 落子、離開及同步按發起者資格、對手在線／暫離／到期、5 秒與 30 秒前後區分。對每個需在回應前裁定或維持等待的情境，真 HTTP 保留。首次結果取 `savedGame`，首次時間取 `members`，均在任何後續 sync、重試或重啟前讀取。到期者的 sync 可讀，但它本身能寫裁定。合法對手的 sync 可同時報到及裁定，兩者均可掩蓋前一命令漏寫。UI 的輪詢也是 sync；相關 HTTP 案例使用無瀏覽器的客戶端。
- D3 直接對照逐一使用 `OnlineRoomStore.play`（同原席 tokenHash、棋局、手數、欄及時點）、`leave`（同原席、操作識別及 Clock）、`sync`（同原席與 Clock），以同一 MySQL 容器且不呼叫 `startHttp()` 排除排程，命令完成立即讀 `savedGame`、`members`。以 DS 案例的拒絕、棋步、席位、時間及裁定斷言判定等價；Store 使用已知原身分雜湊，HTTP 仍負責驗證真實 Bearer、狀態碼與接線。若實際 Store 分支不具等價效果，該分支只保留可證效果並揭露歸因限制。
- `OnlineRoomService.play/leave/sync` 接原 Authorization，宣告未證明能在沒有 online 排程的環境完成同一交易，故保留 HTTP 並取有隔離證據的 Store。控制器只承接同組 HTTP。領域 `OnlineRoom.play/resign/finish/evaluate/checkIn` 可模擬規則，但略過身分、提交及收據；`addMove` 只寫棋步，不能取代落子命令。`assessRooms` 與定時處理能另寫期限裁定，只在排程專案作為目標操作，其餘需排除。帶新操作識別的其他合法落子、離開、發訊息也可引發裁定；首讀前禁止送出。
- 聊天 POST 與其他受保護命令同樣可裁定。參考未宣告等價的聊天 Service 或 Store，不能以 `assessRooms`、sync、棋局方法代替。訊息用 GET 首讀，裁定用 `savedGame` 首讀，時間用 `members` 首讀；若真 HTTP 排程先寫，仍可驗訊息未追加、時間未續期與可見裁定，無法證明 POST 本身寫入。見 US3 期限案例及風險。
- D3 的期限角色矩陣見 DS-09～DS-23；對應真 HTTP 見 BE-24 至 BE-38。聊天候選與限制對應 BE-52 至 BE-56。

## 測試資料與環境

### 環境

- **資料庫**：各案起一個乾淨的 Testcontainers MySQL 8.4 `connect_four_test`，執行 Flyway 遷移。重啟案保留同一資料庫，其餘案不共用。Store 隔離案直接接同一容器，建立資料時使用專案遷移，HTTP context 不啟動。依 research.md §3–4。
- **時間**：T0 為 `2026-12-13T00:00:00Z`，期限案時間取 UTC 微秒，依案例推進。瀏覽器時間量測使用單調時鐘、兩頁前景且連線、無注入延遲；續局案例依隔離測試時鐘操作。
- **先手**：可控抽籤使小明先手，另驗小華先手分支。E2E 若不固定抽籤，以首局顯示的先手作為第一手及預期勝方。
- **身分與請求**：獨立分頁 Bearer 分別屬於小明、小華、小美、小傑。以 `op(n)` 代表 UUID `00000000-0000-4000-8000-` 後接 12 位十進位 n。每案獨立，重送沿用 n；Store 的 `tokenHash` 與 `requestHash` 分別由該席與相同標準化請求產生。HTTP 內 `R`、`G`、`C` 來自本案已確認的 `room.id`、`game.id`、`room.code`，會員 ID 來自原 `youMemberId`。
- **頁面**：首頁及 HTTP 分別使用隔離測試埠 5194、8194；每案開獨立頁面身分。重整保留原頁身分。US1 延遲回應案只改變已捕捉的真實回應交付順序。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席 | 小明、房碼 TROOM1、T0 | 以 `createRoom(roomId, "TROOM1", 小明ID, "小明", 小明雜湊, T0)` 建立；Store 測資識別由案例提供，與 HTTP 系統產生 ID 分開 | US1 DS-01 之後 |
| Store 空局 | 小明紅、小華黃、兩席 T0、已開空局 | Store 單席；`joinRoom("TROOM1", 小華ID, "小華", 小華雜湊, op(2), 加入摘要, T0)`；兩席依序 `ready(R, 本人雜湊, op(3)/op(4), 準備摘要, T0, 固定小明先手)`，取 G | US1 DS-03 之後 |
| Store 已下一手 | Store 空局、小明第 1 手在第 1 欄底列 | `play(R, 小明雜湊, op(5), 落子摘要, G, 1, 1, T0)` | US1 DS-04 之後 |
| HTTP 單席 | 小明已建房、小華與小美未入房 | 小明 `POST /api/online/rooms`，`{"operationId":"op(1)","nickname":"小明"}` | US1 BE-01 之後 |
| HTTP 雙席 | 小明、小華未準備 | HTTP 單席；小華 `POST /api/online/rooms/join`，`{"operationId":"op(2)","code":"C","nickname":"小華"}` | US1 BE-02 之後 |
| HTTP 空局 | HTTP 雙席、已開空盤，小明先手 | 小明、小華依序 `POST /api/online/rooms/{roomId}/ready`，body 各為 `{"operationId":"op(3)"}`、`{"operationId":"op(4)"}` | US1 BE-07 之後 |
| HTTP 已下一手 | 第 1 手在第 1 欄底列、輪到小華、開局 T0 | HTTP 空局；小明 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"op(5)","gameId":"G","turnNumber":1,"columnNumber":1}` | US1 BE-10 之後 |
| HTTP 七手終局 | 小明第 7 手直連四獲勝 | HTTP 空局；依序提交欄 1、2、1、2、1、2、1，兩席輪流、`turnNumber` 1～7、op(5)～op(11) | US1 BE-16 之後 |
| 雙頁同房 | 小明、小華已準備，兩獨立頁同房 | 小明以「線上雙人」建房，小華以原房碼加入，各按「準備」 | US1 FE-01 之後 |
| 雙頁已下一手 | 雙頁同房，先手的棋子位於第 1 欄底 | 先手按第 1 欄，等雙頁顯示已確認 1 手 | US1 FE-01 之後 |
| HTTP 兩則訊息 | HTTP 已下一手；小明「你好」、小華「輪到我」 | 兩席依序 `POST /api/online/rooms/{roomId}/messages`，body 分別 `{"operationId":"op(20)","messageText":"你好"}`、`{"operationId":"op(21)","messageText":"輪到我"}` | US3 BE-42 之後 |

棋盤以 (欄, 列) 由左與底起算；回應陣列從頂列開始。欄 1、2 交替 7 手使先手在 (1,1) 至 (1,4) 連四；同欄交替六手填滿但不連四。5 秒與 30 秒均含等於，4.999999 秒與 29.999999 秒分別仍在兩門檻前。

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

- `欄位=值` 為欄位值相等；「不變」逐值比較操作前快照，棋步、棋盤及訊息順序一起比較。未列欄位不斷言。「同一收據」比較全部收據欄位。「恰好」比較計數及所列成員；有順序時逐項比較。保存結果比對公開 Store 回傳值。
- 「顯示／保留／停用」分別以可見文字或實際狀態、此前畫面值及控制無法操作判定。「純文字」比較文字內容並確認不出現由輸入標記建立的元素。
- 「2 秒內」為成功落子回應在出手頁可被觀測至對手盤與新回合均可見，差值 ≤ 2.000 秒。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-011、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：開兩個獨立頁面，建立房間、雙方準備並交替落子至七手直連四。 由 FE-01 驗證。

#### DS-01 單席可從 MySQL 讀回

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止房主的席位寫入後遺失
- **前置條件**：環境「資料庫」「時間」
- **輸入**：在 T0 以房碼 TROOM1 與小明身分呼叫 createRoom
- **觀測通道**：members(R) 回傳
- **預期輸出**：恰好小明、紅席、ready=false、lastSeenAt=T0
- **必須不變**：無（原房不存在）
- **預期 Red**：讀到 0 席
- **需求依據**：FR-001、FR-015

#### DS-02 Store 加入保留房主席位

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.joinRoom、members
- **意圖**：防止加入覆蓋房主
- **前置條件**：Store 單席
- **輸入**：小華以房碼 TROOM1、小華ID、小華雜湊、op(2)、加入摘要及 T0 加入
- **觀測通道**：Admission、members(R)
- **預期輸出**：兩個不同席位，新增小華黃席、ready=false
- **必須不變**：小明仍為紅席
- **預期 Red**：小明席位消失
- **需求依據**：FR-001、FR-015

#### DS-03 第二席準備後只保存一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.ready、savedGame
- **意圖**：防止重送準備重開已建立的棋局
- **前置條件**：Store 單席；依 DS-02 接納小華
- **輸入**：兩席各於 T0 準備，小明 op(3)、小華 op(4)，再重送後者原請求
- **觀測通道**：ready 回傳、savedGame(R)
- **預期輸出**：首次雙準備後保存空局；重送仍是原 G
- **必須不變**：重送前的 G、先手和空棋步清單
- **預期 Red**：重送後 G 改變
- **需求依據**：FR-003、FR-016

#### DS-04 Store 落子與收據一同持久化

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.play、moves
- **意圖**：防止已確認的棋步沒有寫入資料庫
- **前置條件**：Store 空局
- **輸入**：小明以本人雜湊、op(5)、落子摘要、G、手數 1、欄 1、T0 提交同一手兩次
- **觀測通道**：兩次 Played、moves(G)
- **預期輸出**：兩次回同一收據，棋步恰好 (1,1)（手數、欄）
- **必須不變**：棋局 G
- **預期 Red**：收據成功但 moves(G) 是空清單
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建房分配房主與邀請碼

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建立成功卻無法邀請朋友
- **前置條件**：環境「身分與請求」
- **輸入**：小明送 {"operationId":"op(1)","nickname":"小明"}
- **觀測通道**：HTTP 回應
- **預期輸出**：201；room.code 非空，status=waiting，只有小明且 youMemberId 指向小明；回應不含 Bearer
- **必須不變**：無（新房）
- **預期 Red**：201 但 code 為空
- **需求依據**：FR-001、US1-1

#### BE-02 邀請碼加入同一房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止合法加入被分配到別房
- **前置條件**：HTTP 單席
- **輸入**：小華送 {"operationId":"op(2)","code":"C","nickname":"小華"}
- **觀測通道**：HTTP 回應
- **預期輸出**：201；room.id=R，youMemberId 指小華，恰好兩個不同席位
- **必須不變**：小明原席、房碼 C
- **預期 Red**：room.id 與 R 不同
- **需求依據**：FR-001、US1-1

#### BE-03 兩訪客爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join、B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止兩個申請均占用最後一席
- **前置條件**：HTTP 單席
- **輸入**：小華、小美同時送 {"operationId":"op(2)","code":"C","nickname":"小華"} 及 {"operationId":"op(3)","code":"C","nickname":"小美"}
- **觀測通道**：兩個 HTTP 回應及勝方回應的 members
- **預期輸出**：恰好一個 201，另一個 409 ROOM_FULL；成員只有小明與 201 的人
- **必須不變**：小明原席
- **預期 Red**：兩個回應都 201
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 失效房碼拒入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止不存在的房碼被接納
- **前置條件**：環境「資料庫」
- **輸入**：小美送 {"operationId":"op(3)","code":"MISSING","nickname":"小美"}
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND
- **必須不變**：無（沒有房間）
- **預期 Red**：201 且分配席位
- **需求依據**：FR-002、US1-2

#### BE-05 加入原請求重送

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止原加入重送被當成新申請
- **前置條件**：HTTP 雙席
- **輸入**：小華重送 {"operationId":"op(2)","code":"C","nickname":"小華"}
- **觀測通道**：兩次加入 HTTP 回應
- **預期輸出**：同為 201 且收據相同
- **必須不變**：小華席位與兩席員數
- **預期 Red**：第二次取得新會員識別
- **需求依據**：FR-016

#### BE-06 不同輸入不得重用操作識別

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止相同操作識別的新暱稱覆蓋原動作
- **前置條件**：HTTP 雙席
- **輸入**：小華送 {"operationId":"op(2)","code":"C","nickname":"小美"}
- **觀測通道**：HTTP 回應、members(R)
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：小華暱稱及席位
- **預期 Red**：暱稱改為小美
- **需求依據**：FR-016

#### BE-07 雙準備僅開一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止兩席獨立準備的競爭導致多次開局
- **前置條件**：HTTP 雙席
- **輸入**：小明 op(3) 準備兩次與小華 op(4) 準備重疊；另以相同輸入在新房測固定小華先手
- **觀測通道**：HTTP 回應及 savedGame(R)
- **預期輸出**：準備完成後各席 ready=true；唯一已保存空局 G；指定抽籤席為 firstMemberId=currentMemberId、turnNumber=1、moveCount=0
- **必須不變**：兩席身分及顏色
- **預期 Red**：兩份開始後快照指向不同棋局
- **需求依據**：FR-003、FR-016、US1-3

#### BE-08 等候離房清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave、B1／POST /api/online/rooms/join
- **意圖**：防止等候離房保留了會使新人直接開局的準備狀態
- **前置條件**：HTTP 雙席；小明先用 op(3) 準備
- **輸入**：小華 op(6) 離房；小美以 op(7)、房碼 C、暱稱小美加入
- **觀測通道**：離房回應、members(R) 首讀、加入回應
- **預期輸出**：200 且 room=null；首讀只有小明且 ready=false；小美 201 補位、game=null
- **必須不變**：小明原席與房碼
- **預期 Red**：小明仍 ready=true
- **需求依據**：FR-007、US1-7

#### BE-09 最後一席離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave、B1／POST /api/online/rooms/join
- **意圖**：防止閉房房碼仍能分配座位
- **前置條件**：HTTP 單席
- **輸入**：小明以 op(6) 離房；小美送 op(7)、房碼 C、暱稱小美加入
- **觀測通道**：離房及加入 HTTP 回應
- **預期輸出**：離房 200 room=null，加入 404 ROOM_NOT_FOUND
- **必須不變**：無（原席已離開）
- **預期 Red**：加入回 201
- **需求依據**：FR-002、FR-007、US1-7

#### BE-10 合法首手遵循重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves、B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止合法棋子沒有落底並交給對手
- **前置條件**：HTTP 空局
- **輸入**：小明送 {"operationId":"op(5)","gameId":"G","turnNumber":1,"columnNumber":1}；雙方在 T0 同步一次
- **觀測通道**：落子及兩人同步 HTTP 回應
- **預期輸出**：200、lastMove=(第1手、第1欄、第1列、紅)、moveCount=1、turnNumber=2、currentMemberId=小華；兩席同一棋盤
- **必須不變**：G、先手、其餘 41 格仍空
- **預期 Red**：棋子出現在頂列
- **需求依據**：FR-004、FR-005、US1-4

#### BE-11 同一棋步同時提交兩次

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止同一請求確認出兩顆棋
- **前置條件**：HTTP 空局
- **輸入**：小明同時提交兩份 {"operationId":"op(5)","gameId":"G","turnNumber":1,"columnNumber":1}
- **觀測通道**：兩個回應及 moves(G)
- **預期輸出**：兩個 200 與相同收據；只存第 1 手第 1 欄；當前回合是小華第 2 手
- **必須不變**：G 與先手
- **預期 Red**：moveCount=2 或換回小明
- **需求依據**：FR-005、FR-016、SC-003

#### BE-12 錯誤玩家不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止未輪到的席位可落子
- **前置條件**：HTTP 已下一手
- **輸入**：小明送 {"operationId":"op(6)","gameId":"G","turnNumber":2,"columnNumber":2}
- **觀測通道**：HTTP 回應、savedGame(R)
- **預期輸出**：409 WRONG_TURN
- **必須不變**：棋步清單與結果
- **預期 Red**：新增第 2 手
- **需求依據**：FR-005、US1-5

#### BE-13 過時手數不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止當前玩家能提交已使用手數
- **前置條件**：HTTP 已下一手
- **輸入**：小華送 {"operationId":"op(6)","gameId":"G","turnNumber":1,"columnNumber":2}
- **觀測通道**：HTTP 回應、savedGame(R)
- **預期輸出**：409 STALE_TURN
- **必須不變**：棋步清單與結果
- **預期 Red**：第 1 手遭覆寫
- **需求依據**：FR-005、US1-5

#### BE-14 越界欄不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止越界被映射到合法欄
- **前置條件**：HTTP 已下一手
- **輸入**：每組用新房，小華送 op(6)、G、turnNumber=2，columnNumber 分別為 0、8
- **觀測通道**：HTTP 回應、savedGame(R)
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：棋步清單與結果
- **預期 Red**：新增第 2 手
- **需求依據**：FR-005、US1-5

#### BE-15 第七顆不能落入滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿欄仍接受棋步
- **前置條件**：HTTP 空局；輪流在第 3 欄落滿前六手（op(5)～op(10)）
- **輸入**：小明送 op(11)、G、turnNumber=7、columnNumber=3
- **觀測通道**：HTTP 回應、savedGame(R)
- **預期輸出**：409 COLUMN_FULL；原 6 手全部在第 3 欄
- **必須不變**：棋步清單與結果
- **預期 Red**：新增第 7 手
- **需求依據**：FR-005、US1-5

#### BE-16 最後一手正確裁定連四

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves、B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止成線未裁定勝方
- **前置條件**：HTTP 空局；依輸入各組棋序提交至倒數一手，依 turnNumber 及先手交替，op(4+手數)
- **輸入**：各組當回合提交最後一欄：直 [1,2,1,2,1,2,1]；橫 [3,7,4,5,1,3,6,3,2]；斜升 [1,3,6,6,4,3,3,4,2,1,2,4,4]；斜降 [5,2,3,1,3,2,2,1,1,3,1,7,4]；滿盤連四 [2,7,7,2,1,6,7,7,1,4,5,1,1,2,2,1,3,7,1,7,3,2,6,6,3,2,5,3,6,4,6,5,5,6,3,4,4,4,3,4,5,5]。每手 body 含 op(4+手數)、G、對應手數與欄
- **觀測通道**：最後落子回應、savedGame(R)、其後雙席在 T0 的同步回應
- **預期輸出**：五組均 result=connect_four、status=finished、回合欄為 null；前四組勝方小明，滿盤組第 42 手勝方小華
- **必須不變**：相對倒數手已確認的落點保留
- **預期 Red**：第 42 手被裁定為 draw
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 滿盤無連四才和局

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止未連四的滿盤不能結束
- **前置條件**：HTTP 空局；依 [7,4,1,7,4,7,5,1,7,2,1,5,3,4,4,4,4,5,5,3,7,7,5,6,5,3,3,1,2,6,6,1,3,3,2,2,2,6,6,1,2,6] 完成前 41 手，op(4+手數)
- **輸入**：小華送 op(46)、G、turnNumber=42、該序列最後一欄
- **觀測通道**：回應、savedGame(R)
- **預期輸出**：moveCount=42、result=draw、winnerMemberId=null、status=finished
- **必須不變**：前 41 手落點
- **預期 Red**：仍是 in_progress
- **需求依據**：FR-006、US1-6

#### BE-18 終局不接納新手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局後仍可追加入棋
- **前置條件**：HTTP 七手終局
- **輸入**：小華送 op(12)、G、turnNumber=8、columnNumber=3
- **觀測通道**：回應、savedGame(R)
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：七手、棋局及勝方小明
- **預期 Red**：盤面變八手
- **需求依據**：FR-005、FR-006、US1-5

#### BE-19 房外不得操作既有房

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／準備、落子、離開、同步 HTTP
- **意圖**：防止持有房碼和房間識別可冒用席位
- **前置條件**：HTTP 雙席測準備；HTTP 已下一手獨立測另三項
- **輸入**：小美用自己的 Bearer 分別同步、送準備 op(50)、送離房 op(51)、送 G 第2手第2欄 op(52)
- **觀測通道**：每個 HTTP 回應、members(R)、對局組 savedGame(R)
- **預期輸出**：各 403 ROOM_FORBIDDEN，回應不含房內快照
- **必須不變**：原會員、棋步及結果
- **預期 Red**：403 但原會員席位被移除
- **需求依據**：FR-011、FR-016

#### FE-01 雙頁從邀請到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／首頁、等候房、棋盤
- **意圖**：防止兩位訪客無法完成同一局
- **前置條件**：環境「頁面」
- **輸入**：
  1. 小明按「線上雙人」填暱稱並「建立房間」。
  2. 小華用顯示的房碼及自己的暱稱「加入房間」。
  3. 兩人各按「準備」。
  4. 先手與後手依 1、2、1、2、1、2 交替選欄。
  5. 先手選第 1 欄。
- **觀測通道**：兩頁座位、回合、棋盤、送手頁成功回應及對手畫面單調時間
- **預期輸出**：
  1. 小明看到非空房碼及「等待朋友加入」。
  2. 兩頁房碼及小明、小華座位一致，各自識別不同。
  3. 兩頁同一 7×6 空盤；只有先手可以選欄。
  4. 每手確認成功後 2 秒內對手看見相同盤及新回合；當時僅新回合玩家可落子。
  5. 兩頁顯示 7 手、同一先手勝方，所有欄停用。
- **必須不變**：建房後的房碼與兩人加入後的席位
- **預期 Red**：對手仍看舊盤，或七手後勝方相異
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊版晚到不能回退畫面

- **類型**：TDD Slice
- **介面／seam**：F2／對局棋盤
- **意圖**：防止較低 revision 覆寫新棋盤
- **前置條件**：雙頁已下一手
- **輸入**：保留後手頁的一次同房較低版同步回應；後手選第 2 欄並等較高版的 2 手出現後，交付較低版
- **觀測通道**：受測頁棋子、手數、回合提示與按鈕
- **預期輸出**：始終維持 2 手及先手的新回合
- **必須不變**：第 2 手已顯示時的棋盤與操作資格
- **預期 Red**：較低版到達時變回 1 手
- **需求依據**：FR-004、US1-4

#### FE-03 第三席錯誤可理解

- **類型**：TDD Slice
- **介面／seam**：F1／加入表單
- **意圖**：防止第三人看不到房滿或已失效原因
- **前置條件**：環境「頁面」；由公開建房與加入建立未準備的滿房；另案開新房後房主離開
- **輸入**：小美用滿房房碼或另案用已關房碼按「加入房間」
- **觀測通道**：小美頁面
- **預期輸出**：滿房顯示「房間已滿」；閉房顯示「找不到房間，或房碼已失效」
- **必須不變**：小美留在入房表單
- **預期 Red**：顯示等候房
- **需求依據**：FR-002、US1-2

#### FE-04 同機雙人從選單仍可對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、同機棋盤
- **意圖**：防止同機模式入口失效
- **前置條件**：環境「頁面」
- **輸入**：選「同機雙人」，依序選第 1、2 欄
- **觀測通道**：同機棋盤與可見模式
- **預期輸出**：兩個不同顏色棋子分別在兩欄底列並輪替
- **必須不變**：無（新盤）
- **預期 Red**：第 2 手沒有出現
- **需求依據**：FR-017、US1-8

#### FE-05 人機從選單仍可對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、人機棋盤
- **意圖**：防止電腦沒有完成回合
- **前置條件**：環境「頁面」
- **輸入**：選「人機對戰」，玩家回合按第 1 欄
- **觀測通道**：人機棋盤、席位及輸入控制
- **預期輸出**：包含玩家與電腦席；電腦新增一顆棋後回到玩家回合，電腦走棋期間停用落子
- **必須不變**：玩家在第 1 欄底的落點
- **預期 Red**：盤面始終只有玩家棋
- **需求依據**：FR-017、US1-8

#### FE-06 線上盤呈現指定配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／等候房及棋盤
- **意圖**：防止線上樣式偏離已指定的遊戲介面
- **前置條件**：雙頁已下一手；後手落第 2 欄並確認
- **輸入**：讀取線上頁、棋盤及雙色棋的呈現
- **觀測通道**：頁面呈現樣式、席位及欄按鈕
- **預期輸出**：深藍 #0B1630，紅 #F76472、黃 #FFD15C，字體 system-ui、-apple-system、BlinkMacSystemFont、sans-serif，欄按鈕可聚焦
- **必須不變**：兩顆已確認棋子及席位
- **預期 Red**：紅黃棋同色
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-006、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、SC-004、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：建立獨立棋局並先下一手，隔離一位玩家的連線，控制最後在線時間，依情境重連或逾時。 由 FE-07 驗證。

#### DS-05 同步可見 5 秒暫離

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members
- **意圖**：防止正好 5 秒的對手仍可行棋
- **前置條件**：Store 已下一手；T0+4 秒小華以 sync 報到
- **輸入**：各組重新建房；小華以本人雜湊在 T0+4.999999 秒及 T0+5 秒呼叫 sync(R, 小華雜湊, Clock)
- **觀測通道**：sync 回傳、members(R) 與 savedGame(R)
- **預期輸出**：兩組狀態分別 playing、paused，小華 lastSeenAt 是該組同步時刻
- **必須不變**：小明 lastSeenAt=T0；G、棋步與 in_progress
- **預期 Red**：5 秒仍取得 playing
- **需求依據**：FR-009、FR-010、US2-2

#### DS-06 排程入口獨立保存逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.assessRooms、savedGame
- **意圖**：防止定時評估只算逾時而未提交
- **前置條件**：Store 已下一手；T0+29 秒小華同步一次
- **輸入**：以 T0+30 秒 Clock 呼叫 assessRooms，一次後立即唯讀，再在 T0+31 秒再評估一次
- **觀測通道**：savedGame(R)、members(R)
- **預期輸出**：兩次首讀都為 timeout、勝方小華
- **必須不變**：棋步、小明 T0、小華 T0+29 秒
- **預期 Red**：第一次仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-07 合資格落子不能充當報到

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.play、members
- **意圖**：防止落子延長發起者的期限
- **前置條件**：Store 已下一手；雙方最後確認均 T0
- **輸入**：小華在 T0+4 秒以本人雜湊、op(6)、G、turn=2、column=2 及相應摘要落子
- **觀測通道**：Played、立即 members(R)
- **預期輸出**：保存第 2 手
- **必須不變**：兩席 lastSeenAt 均為 T0
- **預期 Red**：小華 lastSeenAt 被寫為 T0+4 秒
- **需求依據**：FR-005、FR-010

#### DS-08 期限前主動離房不能充當報到

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.leave、members、savedGame
- **意圖**：防止合資格暫離者在期限前不能主動認輸
- **前置條件**：Store 已下一手；T0+25 秒小華同步，另一席仍為 T0
- **輸入**：T0+29.999999 秒小明以原雜湊、op(6)、離房摘要與 Clock 離開
- **觀測通道**：leave 回傳、savedGame(R)、members(R)
- **預期輸出**：保存 resignation，勝方小華；小明席位釋出
- **必須不變**：G、棋步及小華 lastSeenAt=T0+25 秒
- **預期 Red**：savedGame(R) 仍為 in_progress 且小明仍在有效席位
- **需求依據**：FR-008、FR-010、US2-1

#### DS-09 到期者落子時對手在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止首次唯讀仍為 in_progress
- **前置條件**：Store 已下一手，T0+29 秒由小明同步；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 play(R, 小華雜湊, op(6), 落子摘要, G, 2, 2, 現在)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：拒絕落子；timeout，勝方小明；保存終局
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：首次唯讀仍為 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-10 到期者落子時對手仍在期限內但暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止操作被當成重連並確認
- **前置條件**：Store 已下一手，T0+20 秒由小明同步；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 play(R, 小華雜湊, op(6), 落子摘要, G, 2, 2, 現在)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：拒絕落子；in_progress，狀態仍等待重連；若目標回傳快照，該快照為 paused
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：操作被當成重連並確認
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-11 到期者落子時對手也到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止首次唯讀仍為 in_progress
- **前置條件**：Store 已下一手，兩席保持 T0；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 play(R, 小華雜湊, op(6), 落子摘要, G, 2, 2, 現在)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：拒絕落子；void，無勝方；保存終局
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：首次唯讀仍為 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-12 在線者落子時對手已到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止首次唯讀仍為 in_progress
- **前置條件**：Store 已下一手，T0+29 秒由小華同步；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 play(R, 小華雜湊, op(6), 落子摘要, G, 2, 2, 現在)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：拒絕落子；timeout，勝方小華；保存終局
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：首次唯讀仍為 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-13 尚可續局的暫離者落子時對手已到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止操作被當成重連並確認
- **前置條件**：Store 已下一手，T0+20 秒由小華同步；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 play(R, 小華雜湊, op(6), 落子摘要, G, 2, 2, 現在)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：拒絕落子；in_progress，狀態仍等待重連；若目標回傳快照，該快照為 paused
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：操作被當成重連並確認
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-14 到期者離開時對手在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止首次唯讀仍為 in_progress
- **前置條件**：Store 已下一手，T0+29 秒由小明同步；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 leave(R, 小華雜湊, op(6), 離房摘要, Clock)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：拒絕離開；timeout，勝方小明；保存終局
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：首次唯讀仍為 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-15 到期者離開時對手仍在期限內但暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止操作被當成重連並確認
- **前置條件**：Store 已下一手，T0+20 秒由小明同步；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 leave(R, 小華雜湊, op(6), 離房摘要, Clock)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：拒絕離開；in_progress，狀態仍等待重連；若目標回傳快照，該快照為 paused
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：操作被當成重連並確認
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-16 到期者離開時對手也到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止首次唯讀仍為 in_progress
- **前置條件**：Store 已下一手，兩席保持 T0；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 leave(R, 小華雜湊, op(6), 離房摘要, Clock)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：拒絕離開；void，無勝方；保存終局
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：首次唯讀仍為 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-17 在線者離開時對手已到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止首次唯讀仍為 in_progress
- **前置條件**：Store 已下一手，T0+29 秒由小華同步；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 leave(R, 小華雜湊, op(6), 離房摘要, Clock)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：確認離開；timeout，勝方小華；保存終局
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：首次唯讀仍為 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-18 尚可續局的暫離者離開時對手已到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止成功離開卻仍是 in_progress
- **前置條件**：Store 已下一手，T0+20 秒由小華同步；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 leave(R, 小華雜湊, op(6), 離房摘要, Clock)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：確認離開；resignation，勝方小明；保存終局
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：成功離開卻仍是 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-19 到期者同步時對手在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止首次唯讀仍為 in_progress
- **前置條件**：Store 已下一手，T0+29 秒由小明同步；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 sync(R, 小華雜湊, Clock)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：回原席快照；timeout，勝方小明；保存終局
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：首次唯讀仍為 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-20 到期者同步時對手仍在期限內但暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止到期者被當成在線並續期
- **前置條件**：Store 已下一手，T0+20 秒由小明同步；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 sync(R, 小華雜湊, Clock)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：回原席快照；in_progress，狀態仍等待重連；若目標回傳快照，該快照為 paused
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：到期者被當成在線並續期
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-21 到期者同步時對手也到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止首次唯讀仍為 in_progress
- **前置條件**：Store 已下一手，兩席保持 T0；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 sync(R, 小華雜湊, Clock)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：回原席快照；void，無勝方；保存終局
- **必須不變**：首手與 G；剩餘有效席位的 lastSeenAt 保持各自原值
- **預期 Red**：首次唯讀仍為 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-22 在線者同步時對手已到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止首次唯讀仍為 in_progress
- **前置條件**：Store 已下一手，T0+29 秒由小華同步；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 sync(R, 小華雜湊, Clock)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：回原席快照；timeout，勝方小華；保存終局
- **必須不變**：首手與 G；小華的返回由同步處理；裁定讀取以原棋局為準
- **預期 Red**：首次唯讀仍為 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DS-23 尚可續局的暫離者同步時對手已到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止首次唯讀仍為 in_progress
- **前置條件**：Store 已下一手，T0+20 秒由小華同步；不啟動 HTTP 排程，停止其餘報到
- **輸入**：T0+30 秒，以小華原雜湊呼叫 sync(R, 小華雜湊, Clock)
- **觀測通道**：命令結果後立即 savedGame(R) 及 members(R)，先於其他操作
- **預期輸出**：回原席快照；timeout，勝方小華；保存終局
- **必須不變**：首手與 G；小華的返回由同步處理；裁定讀取以原棋局為準
- **預期 Red**：首次唯讀仍為 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-20 對局離開判認輸且重送不改判

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止主動離開未保存認輸勝方
- **前置條件**：HTTP 已下一手
- **輸入**：小明在 T0 送 {"operationId":"op(6)"}；首次唯讀後重送同一請求
- **觀測通道**：兩次離房回應及首次與重送後的 savedGame(R)
- **預期輸出**：兩次 200 且同一收據、room=null；result=resignation、勝方小華
- **必須不變**：G 及首手落點
- **預期 Red**：對手的結果仍為 in_progress
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-21 過 5 秒的有效對手使落子暫停

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止暫離期間仍接受落子
- **前置條件**：HTTP 已下一手；T0+4 秒由小華同步
- **輸入**：小華 T0+5 秒送 {"operationId":"op(6)","gameId":"G","turnNumber":2,"columnNumber":2}
- **觀測通道**：HTTP 回應後立即 savedGame(R)、members(R)
- **預期輸出**：409 GAME_PAUSED
- **必須不變**：首手、in_progress、雙方各自 lastSeenAt
- **預期 Red**：第 2 手被新增
- **需求依據**：FR-009、FR-010、US2-2

#### BE-22 未滿 30 秒可回到原棋局

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止期限前原玩家失去已確認棋局
- **前置條件**：HTTP 已下一手；T0+29 秒小明同步，伺服器停啟時同一資料庫、時鐘及原 Bearer
- **輸入**：T0+29.999999 秒小華同步 R
- **觀測通道**：HTTP 回應及首次 members(R)
- **預期輸出**：200、status=playing、canAct=true、youMemberId 為原小華，lastSeenAt=本次同步時間
- **必須不變**：R、G、原座位、原盤、turnNumber=2、in_progress
- **預期 Red**：原身分被視為到期
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-23 房碼不能接管原席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止第三人可接管暫離席位
- **前置條件**：HTTP 已下一手；T0+4 秒小華同步，T0+5 秒再同步觀察等待
- **輸入**：小美送 {"operationId":"op(7)","code":"C","nickname":"小明"}
- **觀測通道**：HTTP 回應、members(R)
- **預期輸出**：409 ROOM_UNAVAILABLE；小美沒有原席權限
- **必須不變**：兩原席、暱稱及身分
- **預期 Red**：小美取得小明會員識別
- **需求依據**：FR-011、US2-3

#### BE-24 到期者落子時對手在線的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止首次 savedGame 仍是 in_progress
- **前置條件**：HTTP 已下一手，T0+29 秒由小明同步；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(6)","gameId":"G","turnNumber":2,"columnNumber":2}
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=timeout、勝方小明
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：首次 savedGame 仍是 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-25 到期者落子時對手仍在期限內但暫離的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止暫離方落子獲確認
- **前置條件**：HTTP 已下一手，T0+20 秒由小明同步；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(6)","gameId":"G","turnNumber":2,"columnNumber":2}
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=in_progress
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：暫離方落子獲確認
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-26 到期者落子時對手也到期的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止首次 savedGame 仍是 in_progress
- **前置條件**：HTTP 已下一手，兩席保持 T0；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(6)","gameId":"G","turnNumber":2,"columnNumber":2}
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、無勝方
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：首次 savedGame 仍是 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-27 在線者落子時對手已到期的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止首次 savedGame 仍是 in_progress
- **前置條件**：HTTP 已下一手，T0+29 秒由小華同步；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(6)","gameId":"G","turnNumber":2,"columnNumber":2}
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：409 GAME_FINISHED；首讀 result=timeout、勝方小華
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：首次 savedGame 仍是 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-28 尚可續局的暫離者落子時對手已到期的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止暫離方落子獲確認
- **前置條件**：HTTP 已下一手，T0+20 秒由小華同步；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(6)","gameId":"G","turnNumber":2,"columnNumber":2}
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：409 GAME_PAUSED；首讀 result=in_progress
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：暫離方落子獲確認
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-29 到期者離開時對手在線的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止首次 savedGame 仍是 in_progress
- **前置條件**：HTTP 已下一手，T0+29 秒由小明同步；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(6)"}
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=timeout、勝方小明
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：首次 savedGame 仍是 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-30 到期者離開時對手仍在期限內但暫離的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止暫離方落子獲確認
- **前置條件**：HTTP 已下一手，T0+20 秒由小明同步；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(6)"}
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=in_progress
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：暫離方落子獲確認
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-31 到期者離開時對手也到期的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止首次 savedGame 仍是 in_progress
- **前置條件**：HTTP 已下一手，兩席保持 T0；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(6)"}
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、無勝方
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：首次 savedGame 仍是 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-32 在線者離開時對手已到期的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止首次 savedGame 仍是 in_progress
- **前置條件**：HTTP 已下一手，T0+29 秒由小華同步；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(6)"}
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：200 且 room=null；首讀 result=timeout、勝方小華
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：首次 savedGame 仍是 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-33 尚可續局的暫離者離開時對手已到期的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止首次 savedGame 仍是 in_progress
- **前置條件**：HTTP 已下一手，T0+20 秒由小華同步；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(6)"}
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：200 且 room=null；首讀 result=resignation、勝方小明
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：首次 savedGame 仍是 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-34 到期者同步時對手在線的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止首次 savedGame 仍是 in_progress
- **前置條件**：HTTP 已下一手，T0+29 秒由小明同步；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 無 body 的 POST
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：200、原席快照、canAct=false、status=finished；首讀 result=timeout、勝方小明
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：首次 savedGame 仍是 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-35 到期者同步時對手仍在期限內但暫離的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止到期者 canAct=true
- **前置條件**：HTTP 已下一手，T0+20 秒由小明同步；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 無 body 的 POST
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：200、原席快照、canAct=false、status=paused；首讀 result=in_progress
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：到期者 canAct=true
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-36 到期者同步時對手也到期的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止首次 savedGame 仍是 in_progress
- **前置條件**：HTTP 已下一手，兩席保持 T0；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 無 body 的 POST
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：200、原席快照、canAct=false、status=finished；首讀 result=void、無勝方
- **必須不變**：G、首手與在 members(R) 仍可讀到的席位各自 lastSeenAt
- **預期 Red**：首次 savedGame 仍是 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-37 在線者同步時對手已到期的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止首次 savedGame 仍是 in_progress
- **前置條件**：HTTP 已下一手，T0+29 秒由小華同步；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 無 body 的 POST
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：200、原席快照、canAct=true、status=finished；首讀 result=timeout、勝方小華
- **必須不變**：G、首手與原席及原盤
- **預期 Red**：首次 savedGame 仍是 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-38 尚可續局的暫離者同步時對手已到期的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止首次 savedGame 仍是 in_progress
- **前置條件**：HTTP 已下一手，T0+20 秒由小華同步；不使用瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 無 body 的 POST
- **觀測通道**：目標回應，之後立即 savedGame(R)、members(R)，先於任何新請求
- **預期輸出**：200、原席快照、canAct=true、status=finished；首讀 result=timeout、勝方小華
- **必須不變**：G、首手與原席及原盤
- **預期 Red**：首次 savedGame 仍是 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-39 連四終局不被晚來的離房覆寫

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止對局已結束後離房改判認輸
- **前置條件**：HTTP 七手終局
- **輸入**：小明用 op(12) 離房
- **觀測通道**：HTTP 回應、savedGame(R)
- **預期輸出**：200，room=null
- **必須不變**：七手、connect_four、勝方小明
- **預期 Red**：保存結果改為 resignation
- **需求依據**：FR-006、FR-008、FR-016

#### BE-40 逾期等待不可被已到期者返回延長

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止第一位掉線者在等待中重設期限
- **前置條件**：HTTP 已下一手；T0+20 秒小明同步，兩席此後停報到
- **輸入**：小華在 T0+30 秒 sync；首讀後在 T0+49.999999 秒再 sync；T0+50 秒再 sync
- **觀測通道**：三次快照及各次後首次 members(R)、savedGame(R)
- **預期輸出**：前兩次 paused、canAct=false；末次 finished、void、winnerMemberId=null
- **必須不變**：兩人 lastSeenAt 各為 T0、T0+20 秒；G、首手
- **預期 Red**：第二次小華 lastSeenAt 改成當下或滿 50 秒仍不能作廢
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-41 連四與認輸競爭只提交一種終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／落子、離開與 savedGame
- **意圖**：防止同房兩個合法終局互相覆寫
- **前置條件**：HTTP 空局；T0 完成棋序 1、2、1、2、1、2，op(5)～op(10)，輪到小明
- **輸入**：同時交付小明第 7 手第 1 欄（op(11)、G）與同一小明離房 op(12)；兩回應均完成後唯讀
- **觀測通道**：兩回應與 savedGame(R)
- **預期輸出**：保存的配對只可以是 connect_four／勝方小明／第 7 手已確認，或 resignation／勝方小華／只保留 6 手；沒有後來的覆寫
- **必須不變**：前 6 手位置及 G
- **預期 Red**：保存了第 7 手但改為 resignation
- **需求依據**：FR-006、FR-008、FR-016

#### FE-07 獨立對局的一手後斷線、返回或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／等待重連、原頁重整、裁定畫面
- **意圖**：防止隔離連線後原席與已確認棋局無法正常恢復或結束
- **前置條件**：雙頁已下一手；用兩個獨立新房驗證返回與逾時
- **輸入**：
  1. 兩房均隔離後手頁；先手頁以間距小於 5 秒持續同步，前進至後手最後確認滿 5 秒再看先手頁。
  2. 返回組在 29 秒時讓後手原頁重整並恢復連線，先手保持在線。
  3. 逾時組先手保持在線，讓後手滿 30 秒後才恢復連線。
- **觀測通道**：兩頁座位、棋盤、手數與提示
- **預期輸出**：
  1. 兩房先手頁均顯示「等待重連」，棋盤保留 1 手且各欄停用。
  2. 返回組後手回到原座位，兩頁保留 1 手且輪到原後手。
  3. 逾時組兩頁顯示相同逾時勝方（先手）、棋盤停用，遲到的返回不能繼續。
- **必須不變**：同房原盤及首手位置
- **預期 Red**：原頁返回分配新座位，或逾時後仍可落子
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-08 主動離開對手看到認輸結果

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止認輸後對手頁仍可落子
- **前置條件**：雙頁已下一手
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華頁的結果及欄按鈕
- **預期輸出**：顯示「小華獲勝。小明已認輸」，各欄停用
- **必須不變**：首手盤面
- **預期 Red**：棋盤重新開放
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US3-1、US3-2、US3-3
- **Independent Test**：以兩位玩家與一位房外訪客驗證訊息及重整後的順序。 由 FE-09 驗證。

#### BE-42 原樣文字在同房有穩定順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 和 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止兩席看到的訊息排序或發訊者不同
- **前置條件**：HTTP 已下一手
- **輸入**：小明送 {"operationId":"op(20)","messageText":"你好"}，小華送 {"operationId":"op(21)","messageText":"輪到我"}，兩人各 GET
- **觀測通道**：POST 收據、GET 回應、savedGame(R)
- **預期輸出**：各 200；兩份清單均恰為第 1 筆小明「你好」、第 2 筆小華「輪到我」，senderMemberId 為兩人各原席
- **必須不變**：棋步與結果
- **預期 Red**：小華讀到反向序號
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-43 房外讀寫不能觸及清單

- **類型**：TDD Slice
- **介面／seam**：B4／GET 和 POST /api/online/rooms/{roomId}/messages
- **意圖**：防止知道房碼的房外人取得訊息
- **前置條件**：HTTP 兩則訊息
- **輸入**：小美以自己 Bearer GET，另案 POST {"operationId":"op(22)","messageText":"借過"}
- **觀測通道**：兩種回應，之後小華 GET 原清單
- **預期輸出**：均 403 ROOM_FORBIDDEN、回應不含任何房內訊息
- **必須不變**：兩則原訊息與序號
- **預期 Red**：讀到「你好」，或成員 GET 多了「借過」
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-44 Unicode 100 碼位仍可傳送

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止以 UTF-16 長度錯拒合法 Unicode 訊息
- **前置條件**：HTTP 兩則訊息
- **輸入**：在獨立房用 op(22) 送 99 個「好」或 100 個「😀」
- **觀測通道**：POST 收據及會員 GET
- **預期輸出**：200，序號 3，messageText 完整相等
- **必須不變**：前兩則訊息與順序
- **預期 Red**：100 個「😀」被判 MESSAGE_TOO_LONG
- **需求依據**：FR-012、FR-013

#### BE-45 超出 100 碼位不可新增

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止超長文字遭截斷後仍被保存
- **前置條件**：HTTP 兩則訊息
- **輸入**：小明 op(22) 送 101 個「好」
- **觀測通道**：回應及原成員 GET
- **預期輸出**：400 MESSAGE_TOO_LONG
- **必須不變**：兩則訊息及順序
- **預期 Red**：清單新增截斷後的第 3 筆
- **需求依據**：FR-013、US3-2

#### BE-46 純空白不入列

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止空白被當成訊息保存
- **前置條件**：HTTP 兩則訊息
- **輸入**：小明 op(22) 送兩個半形空格
- **觀測通道**：回應及原成員 GET
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：兩則訊息及順序
- **預期 Red**：出現空白第 3 筆
- **需求依據**：FR-013、US3-2

#### BE-47 回應遺失後重送只保存一則

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 和 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止重送同一操作添加第二筆
- **前置條件**：HTTP 兩則訊息
- **輸入**：小華送 {"operationId":"op(22)","messageText":"好了"}；首份送達伺服器後不交付給呼叫頁，重疊送同一請求兩次
- **觀測通道**：伺服器成功回應、收據、原成員 GET
- **預期輸出**：三次 200，收據同為序號 3，清單只有一則「好了」
- **必須不變**：前兩則訊息
- **預期 Red**：清單出現兩筆「好了」
- **需求依據**：FR-012、FR-016

#### BE-48 兩位合法發訊者競爭下一個序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 和 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止不同訊息被分配相同序號
- **前置條件**：HTTP 兩則訊息
- **輸入**：小明 op(22) 送「甲」與小華 op(23) 送「乙」同時提交
- **觀測通道**：兩次 POST 收據、兩席 GET
- **預期輸出**：皆 200，兩個序號為 3 與 4，GET 清單與兩份收據的發訊者及序號相符
- **必須不變**：前兩則訊息
- **預期 Red**：序號重複或少一筆
- **需求依據**：FR-012、FR-016

#### BE-49 同一房在重啟後保存棋局終局及訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／同步與訊息 HTTP
- **意圖**：防止重啟後復原的終局缺少原訊息
- **前置條件**：HTTP 兩則訊息；保持 T0 並另下欄 2、1、2、1、2、1，手數 2～7、op(6)～op(11)
- **輸入**：重啟 HTTP 保留 MySQL 與 Clock；小華原 Bearer 同步並 GET 訊息
- **觀測通道**：同步、GET 回應與 savedGame(R)
- **預期輸出**：原房碼與席位、七手原位置、原勝方小明、訊息「你好」「輪到我」及序號 1、2 完整讀回
- **必須不變**：所有已確認的棋步、結果及訊息
- **預期 Red**：重啟後訊息空白
- **需求依據**：FR-011、FR-015、SC-004

#### BE-50 等待房與終局仍可發送訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST 和 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止合法會員在非行棋狀態被拒聊天
- **前置條件**：HTTP 雙席與 HTTP 七手終局各一房
- **輸入**：小明在每房送 op(22)、messageText=「還在嗎」；小華於原房 GET
- **觀測通道**：POST 收據、GET 回應；有棋局時唯讀 savedGame(R)
- **預期輸出**：均 200，序號 1、原樣「還在嗎」
- **必須不變**：既有棋局或等候會員狀態
- **預期 Red**：其中一房回 403
- **需求依據**：FR-012

#### BE-51 成功傳送不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3／POST /api/online/rooms/{roomId}/messages、members
- **意圖**：防止聊天被當作原玩家報到
- **前置條件**：HTTP 已下一手，兩席時間為 T0
- **輸入**：T0+4 秒小華送 {"operationId":"op(22)","messageText":"我在"}
- **觀測通道**：回應後立即 members(R)、savedGame(R)
- **預期輸出**：200 並確認訊息
- **必須不變**：雙方 lastSeenAt、棋步及結果
- **預期 Red**：小華時間被改為 T0+4 秒
- **需求依據**：FR-010、FR-012

#### BE-52 到期者發訊息時對手在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止第 3 則被意外保存
- **前置條件**：HTTP 兩則訊息，T0+29 秒由小明同步；不啟動瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(22)","messageText":"我在"}
- **觀測通道**：回應後先讀 savedGame(R) 與 members(R)，再由仍有會籍的原成員 GET；其前不送任何寫操作
- **預期輸出**：403 RECONNECT_EXPIRED，清單沒有第 3 則；首讀 result=timeout、勝方小明
- **必須不變**：G、首手、兩席 lastSeenAt、原訊息順序
- **預期 Red**：第 3 則被意外保存
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-53 到期者發訊息時對手仍在期限內但暫離

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止第 3 則被意外保存
- **前置條件**：HTTP 兩則訊息，T0+20 秒由小明同步；不啟動瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(22)","messageText":"我在"}
- **觀測通道**：回應後先讀 savedGame(R) 與 members(R)，再由仍有會籍的原成員 GET；其前不送任何寫操作
- **預期輸出**：403 RECONNECT_EXPIRED，清單沒有第 3 則；首讀 result=in_progress（等待）
- **必須不變**：G、首手、兩席 lastSeenAt、原訊息順序
- **預期 Red**：第 3 則被意外保存
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-54 到期者發訊息時對手也到期

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止第 3 則被意外保存
- **前置條件**：HTTP 兩則訊息，兩席保持 T0；不啟動瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(22)","messageText":"我在"}
- **觀測通道**：回應後先讀 savedGame(R) 與 members(R)，再由仍有會籍的原成員 GET；其前不送任何寫操作
- **預期輸出**：403 RECONNECT_EXPIRED，清單沒有第 3 則；首讀 result=void、無勝方
- **必須不變**：G、首手、兩席 lastSeenAt、原訊息順序
- **預期 Red**：第 3 則被意外保存
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-55 在線者發訊息時對手已到期

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止首讀仍 in_progress
- **前置條件**：HTTP 兩則訊息，T0+29 秒由小華同步；不啟動瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(22)","messageText":"我在"}
- **觀測通道**：回應後先讀 savedGame(R) 與 members(R)，再由仍有會籍的原成員 GET；其前不送任何寫操作
- **預期輸出**：200，收據為序號 3、內容「我在」；首讀 result=timeout、勝方小華
- **必須不變**：G、首手、兩席 lastSeenAt、原訊息順序
- **預期 Red**：首讀仍 in_progress
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-56 尚可續局的暫離者發訊息時對手已到期

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止小華時間被刷新而取得勝方裁定
- **前置條件**：HTTP 兩則訊息，T0+20 秒由小華同步；不啟動瀏覽器
- **輸入**：T0+30 秒小華以原 Bearer 送 {"operationId":"op(22)","messageText":"我在"}
- **觀測通道**：回應後先讀 savedGame(R) 與 members(R)，再由仍有會籍的原成員 GET；其前不送任何寫操作
- **預期輸出**：200，收據為序號 3、內容「我在」；首讀 result=in_progress（等待）
- **必須不變**：G、首手、兩席 lastSeenAt、原訊息順序
- **預期 Red**：小華時間被刷新而取得勝方裁定
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### FE-09 兩房內玩家與一訪客驗證聊天及原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F3、F4／聊天及原頁重整
- **意圖**：防止重整造成資訊遺失或房外外洩
- **前置條件**：雙頁已下一手；小美獨立頁停在首頁
- **輸入**：
  1. 小明在聊天輸入「你好」並送出。
  2. 小華接著輸入「輪到我」並送出。
  3. 小華原分頁重整；小美在自己的頁面保持房外，並以自己的憑證請求該房訊息。
- **觀測通道**：兩頁清單、棋盤、回合及小美頁面和訊息回應
- **預期輸出**：
  1. 兩席看到小明「你好」。
  2. 兩席均先小明「你好」再小華「輪到我」。
  3. 小華回原席，清單內容、發訊者及順序保持；小美沒有房內聊天及兩則文字，GET 回 403 ROOM_FORBIDDEN。
- **必須不變**：已確認棋盤、手數及輪替
- **預期 Red**：小華重整後訊息顛倒，或小美頁可見房內文字
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-10 含標記的訊息仍顯示純文字

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止聊天以 HTML 解讀輸入
- **前置條件**：雙頁同房
- **輸入**：小明送 `<b>將軍</b>`
- **觀測通道**：小華聊天室可見文字與元素結構
- **預期輸出**：顯示原字串 `<b>將軍</b>`，該訊息不產生 b 元素
- **必須不變**：原有訊息清單
- **預期 Red**：只顯示粗體「將軍」
- **需求依據**：FR-014、US3-3

#### FE-11 不合規文字保留草稿並提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與錯誤狀態
- **意圖**：防止拒絕訊息沒有對應提示
- **前置條件**：雙頁同房
- **輸入**：各在新房由小明送兩個半形空格、101 個「好」
- **觀測通道**：小明輸入區與兩頁清單
- **預期輸出**：分別顯示「請輸入訊息」、「訊息最多 100 字」
- **必須不變**：草稿、原訊息清單
- **預期 Red**：草稿清空但沒有提示
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機前景雙頁同步 ≤ 2 秒 | Acceptance Journey | FE-01 | 門檻可逐手直接斷言，規格沒有統計比率 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DS-01、DS-02、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-03、BE-04、BE-09、FE-03 |
| FR-003 | US1 | DS-03、BE-07、FE-01 |
| FR-004 | US1 | BE-10、FE-01、FE-02 |
| FR-005 | US1、US2 | DS-04、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-18、DS-07 |
| FR-006 | US1、US2 | BE-16、BE-17、BE-18、FE-01、BE-39、BE-41 |
| FR-007 | US1 | BE-08、BE-09 |
| FR-008 | US2 | DS-08、BE-20、BE-39、BE-41、FE-08 |
| FR-009 | US2 | DS-05、BE-21、FE-07 |
| FR-010 | US2、US3 | DS-05、DS-06、DS-07、DS-08、DS-09、DS-10、DS-11、DS-12、DS-13、DS-14、DS-15、DS-16、DS-17、DS-18、DS-19、DS-20、DS-21、DS-22、DS-23、BE-21、BE-22、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-40、FE-07、BE-51、BE-52、BE-53、BE-54、BE-55、BE-56 |
| FR-011 | US1、US2、US3 | BE-19、BE-22、BE-23、FE-07、BE-49 |
| FR-012 | US3 | BE-42、BE-44、BE-47、BE-48、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、BE-56、FE-09 |
| FR-013 | US3 | BE-43、BE-44、BE-45、BE-46、FE-09、FE-11 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DS-01、DS-02、DS-04、BE-16、DS-06、DS-09、DS-10、DS-11、DS-12、DS-13、DS-14、DS-15、DS-16、DS-17、DS-18、DS-19、DS-20、DS-21、DS-22、DS-23、BE-20、BE-22、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-40、FE-07、BE-42、BE-49、BE-52、BE-53、BE-54、BE-55、BE-56、FE-09 |
| FR-016 | US1、US2、US3 | DS-03、DS-04、BE-03、BE-05、BE-06、BE-07、BE-11、BE-19、DS-06、DS-09、DS-10、DS-11、DS-12、DS-13、DS-14、DS-15、DS-16、DS-17、DS-18、DS-19、DS-20、DS-21、DS-22、DS-23、BE-20、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-43、BE-47、BE-48、BE-52、BE-53、BE-54、BE-55、BE-56 |
| FR-017 | US1 | FE-04、FE-05 |
| FR-018 | US1 | FE-06 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DS-04、BE-11 |
| SC-004 | US2、US3 | BE-22、FE-07、BE-49、FE-09 |
| SC-005 | US3 | BE-42、BE-43、FE-09 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-04、FE-03 |
| US1-3 | US1 | BE-07、FE-01 |
| US1-4 | US1 | BE-10、FE-01、FE-02 |
| US1-5 | US1 | BE-12、BE-13、BE-14、BE-15、BE-18 |
| US1-6 | US1 | BE-16、BE-17、FE-01 |
| US1-7 | US1 | BE-08、BE-09 |
| US1-8 | US1 | FE-04、FE-05、FE-06 |
| US2-1 | US2 | DS-08、BE-20、FE-08 |
| US2-2 | US2 | DS-05、BE-21、FE-07 |
| US2-3 | US2 | BE-22、BE-23、FE-07 |
| US2-4 | US2 | DS-06、DS-09、DS-10、DS-11、DS-12、DS-13、DS-14、DS-15、DS-16、DS-17、DS-18、DS-19、DS-20、DS-21、DS-22、DS-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-40、FE-07 |
| US3-1 | US3 | BE-42、FE-09 |
| US3-2 | US3 | BE-43、BE-45、BE-46、FE-09、FE-11 |
| US3-3 | US3 | FE-10 |

瀏覽器獨有的 FR-017、FR-018、NFR-001、SC-002 涉及模式、畫面或實際延遲，後端無對應觀測。SC-003 與 FR-016 的相同操作識別、收據及提交競爭由後端控管，瀏覽器保留重複準備與狀態呈現，不以其按鈕行為證明資料庫競態。

## 風險與未涵蓋

- 啟用 online 的 HTTP 參考環境未證實可停排程，凍結 Clock 不能排除排程在跳時後先提交。落子、離開、同步由獨立 Store 對照隔離寫入者；HTTP 案的首次持久化讀值仍不能單獨歸因。聊天沒有相同操作的獨立公開寫入入口，亦無寫入者證據，保留 HTTP 拒絕、授權、訊息及可見結果，聊天引發裁定的交易歸因待有能力後驗證。
- 參考啟動環境的實際 Bean 接線、遷移、容器及舊模式可執行應用尚待實作驗證。既有人機只驗可觀測的席位、電腦落子及輪替，未規定電腦選欄策略。API 的人類可讀訊息按合約驗證語義，畫面按 UI 規劃有原文處驗證。
- `members(R)` 只列有效席位，不能直接讀出已離開者的時間；離房案驗已釋席、對手時間及結果。`savedGame(R)` 可首讀已保存裁定、手數與棋步，未提供等候中的房狀態；等候由目標回應或獨立規則結果檢查。缺乏可控交易中斷點，原子性以收據、操作者競爭與重啟讀回檢查，未注入提交途中故障。
