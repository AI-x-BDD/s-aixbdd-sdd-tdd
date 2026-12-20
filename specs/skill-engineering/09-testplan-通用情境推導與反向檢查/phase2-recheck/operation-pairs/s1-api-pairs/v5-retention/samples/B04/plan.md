# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/spec.md`、`specs/001-connect-four-online/plan.md`、`specs/001-connect-four-online/techstack.md`、`specs/001-connect-four-online/research.md`、`specs/001-connect-four-online/contracts/openapi.yaml`、`specs/001-connect-four-online/data/data-model.dbml`、`specs/001-connect-four-online/ui/plan.md`，以及 research.md §3–4 引用的 reference/connect-four 摘錄。
- **不納入**：
  - 對戰技能、公開配對、會員與排行榜、線上再戰與單方重開、跨裝置接管與歷史對局清單，依 spec.md Out of Scope 排除。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 首先提供獨立房、開局、落子及棋盤前置。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 時間邊界與重啟需已保存的一手及原席位。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用已驗證的房間、對局、回復與到期裁定。 |

- 先確立建房與行棋，再驗續局，最後驗聊天與原狀態恢復。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5、§4–5 | US1 | 雙頁畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3 O2、§4–5 | US1、US2 | 雙頁畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US1、US2、US3 | 雙頁畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 雙頁畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1、US2 | 後端與持久化 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端與持久化 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom 及 info.description | US1、US2、US3 | 後端與持久化 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端與持久化 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端與持久化 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2、US3 | 後端與持久化 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端與持久化 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端與持久化 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與持久化 | B1～B4、D1～D4 | JUnit 5、Spring Boot Test、真 MySQL 容器與 JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 雙頁畫面 | F1～F4 | Playwright Chromium 及真後端 | `npm --prefix connect-four/frontend run test:e2e` |

- 狀態碼及回應欄位出自 OpenAPI，畫面文字與樣式出自 UI 規劃，持久化與交易預期出自 DBML 和系統計劃。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

以下路徑以專案根為基準。HTTP 及畫面依合約與 UI 待建，自所列第一案可用。Store 及領域是 reference 宣告提供的可規劃公開入口，實際接線待驗證。

| 公開 seam | 介面 | 能抓到 | 抓不到 | 來源及首次可用 |
| --- | --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、joinRoom、ready、members | D1 | 保存席位、準備與准入競態 | HTTP 認證轉接、UI 文案 | research §3、Store 摘錄，依 DB-01～DB-03 |
| OnlineRoomStore.play、moves、savedGame | D1、D2 | 同手收據與棋步提交，唯讀首次取證 | 前端更新、HTTP 錯誤轉譯 | 同上，savedGame 自 DB-03，play 自 DB-04 |
| OnlineRoomStore.assessRooms、sync、members | B3、D2、D3 | 獨立時間評估、席位時間與棋局提交 | Spring 的排程線路、前端返回 | plan B3、research §3–4 與 Store 摘錄，DB-05～DB-06 |
| OnlineRoom.play、snapshot | B2 | 四方向、末手和局優先規則 | 交易、會員權限及 HTTP | research §3、OnlineRoom 摘錄，BE-13 |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1 | 憑證、准入、收據、開局 | 實際雙頁顯示、純規則分支 | OpenAPI，BE-01、BE-02、BE-05 |
| POST /api/online/rooms/{roomId}/moves | B2 | 無權、無效或合法落子回應 | 背景工作是否曾搶先裁定 | OpenAPI，BE-06 |
| POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/{roomId}/sync | B3 | 釋位、認輸、實際授權、續局與到期回應 | 帶排程 HTTP 的裁定歸因 | OpenAPI，BE-16、BE-23 |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages | B4、D4 | 送讀授權、內容與順序；GET 不續期或改棋局 | 畫面純文字渲染、未提供的 D4 Store 測試 | OpenAPI，BE-36 |
| 線上雙人選單、房間等候、棋盤欄控與結果；同機雙人、人機對戰 | F1、F2 | 實際玩法、舊畫面、配色及兩秒反映 | 資料提交時點、完整既有 AI 策略 | ui/plan.md §2–5，FE-01、FE-03～FE-04 |
| 離開房間、重整與聊天 | F3、F4 | 原位恢復、離線提示與聊天純文本 | 精確資料庫寫入者 | ui/plan.md §3–5，FE-07、FE-09 |

## 測試資料與環境

### 環境

- **資料庫**：各案例及各參數分支使用新遷移的隔離 MySQL 8.4 資料庫 `connect_four_test`。重啟分支在同一案例沿用原庫，案例結束回收。
- **時間**：業務時鐘置於 t0 = 2026-12-13T00:00:00Z；t+n 表示該時刻加 n 秒。每次用新房對應指定時間。時間案例只送明列的前景請求。NFR 的實時間隔用單調時鐘，兩前景頁實際輪詢且無網路延遲注入。
- **先手**：可控來源固定小明先手；兩個座位顏色依建房與加入回應。規格要求可從兩席選擇，若更換可控來源，以當次回應來源驗證雙頁同一先手。
- **身分**：小明、小華、小美各有獨立合法分頁憑證。HA、HB、HX 為對應憑證雜湊。Store R/G/A/B/X 為案例建立時提供的不同 UUID，C 為該 Store 建房使用的 K7M4PX；HTTP R/G/C 從原建房或開局回應取值。O01 等 O 加數字代表本案例固定且有效的 UUID（以標籤數字填十六進位尾碼，例如 O01 = 00000000-0000-4000-8000-000000000001）。H 同號為該命令與目標輸入的摘要。同操作原樣重送沿用原 ID、內容和身分。
- **真服務雙頁**：隔離 HTTP/前端服務與 Chromium 獨立情境。固定測試服務 8194、5194，HTTP 重啟案例採同庫及同一業務時鐘。對每個資料組另開頁並清除前個情境的分頁身分。
- **獨立 Store**：獨立 Store 環境只開同一個隔離 MySQL，不啟動 HTTP 或 Spring 排程；初始觀測及操作後首讀均使用不同資料庫連線，期間沒有其他寫入者。 參考 research.md §3–4 的 OnlineRoomStore(Connections) 與測試容器連線可獨立組合；先套用目標遷移，再組成 Store 測試。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 單席 Store 房 | 小明、R/C | 依 DB-01 使用 registerRoom 建立小明的房。 | US1 DB-01 之後 |
| 雙席 Store 房 | 小明、小華各一席 | 單席 Store 房加 joinRoom(C,B,小華,HB,O02,H02,t0)。 | US1 DB-02 之後 |
| Store 空盤 | 固定小明先手，兩席已準備 | 雙席 Store 房以 DB-03 的兩個 ready 命令準備。 | US1 DB-03 之後 |
| Store 一手 | 第 1 手為欄 1 | Store 空盤透過 play(R,HA,O07,H07,G,1,1,t0) 確認一手。 | US1 DB-04 之後 |
| 單席 HTTP 房 | 小明、房碼 C | 小明 POST /api/online/rooms 送暱稱「小明」、O11；取回 C、R。 | US1 BE-01 之後 |
| 雙席 HTTP 房 | 兩位等候玩家 | 單席 HTTP 房，小華 POST /api/online/rooms/join 送 C、暱稱「小華」、O12。 | US1 BE-02 之後 |
| HTTP 空盤 | R、G、固定小明先手 | 雙席 HTTP 房兩方到 POST /api/online/rooms/{roomId}/ready 送 O14、O15。 | US1 BE-05 之後 |
| HTTP 一手 | 現行玩家小華 | HTTP 空盤，小明 POST /api/online/rooms/{roomId}/moves，G、第 1 手、欄 1、O57。 | US1 BE-06 之後 |
| HTTP 六手滿欄 | 第 3 欄自底交替六顆 | HTTP 空盤雙方用 moves 依序第 1～6 手皆第 3 欄，O71～O76。 | US1 BE-06 之後 |
| HTTP 直連四終局 | 小明勝、七手 | HTTP 空盤以 moves 交替送 1、2、1、2、1、2、1 欄、O71～O77。 | US1 BE-06 之後 |
| 雙頁空盤 | 兩頁同一房的初盤 | 按 FE-01 前三步從「線上雙人」建房、小華加入、兩人按「準備」。 | US1 FE-01 之後 |
| 雙頁一手 | 雙頁同步第 1 手第 1 欄 | 雙頁空盤由小明點第 1 欄並等待兩頁皆確認。 | US1 FE-01 之後 |
| HTTP 含訊息房 | 小明「好」、第 1 手 | HTTP 一手，小明 POST /api/online/rooms/{roomId}/messages 送「好」、O81。 | US3 BE-36 之後 |

欄序由左到右從 1 編號、落點列從底為 1。序列各自驗算前綴皆沒有連四，以下按時間列出，末手在最後一欄：
- 橫向（7 手） 6、6、4、2、5、3、7。
- 直向（7 手） 6、7、6、3、6、1、6。
- 斜向一（11 手） 2、3、3、5、6、5、4、4、4、5、5。
- 斜向二（11 手） 6、3、4、5、5、3、2、3、3、4、4。
- 和局（42 手） 6、1、4、3、4、6、5、3、3、4、5、1、1、5、5、2、1、3、1、1、4、5、5、6、4、3、2、2、4、3、6、6、6、7、7、2、2、2、7、7、7、7。
- 滿盤勝局（42 手） 4、6、1、1、1、2、3、4、2、4、5、2、3、3、5、6、5、6、4、1、2、1、2、5、4、1、5、7、5、4、3、3、7、2、6、6、3、6、7、7、7、7。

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

- 「等於」「相同」「維持」依欄位、棋盤由頂到第六列逐格、序列逐項比對，集合另述。
- 「恰好」指定完整筆數及成員，棋步及訊息有順序。兩個席位比較成員 ID 與座位，不依清單排列。
- 「含／不含」檢查整份資料或可見文字的存在。空為零筆或全 null，分別以清單或棋盤欄位判斷。
- HTTP 數字表示狀態碼，尾隨大寫值表示 Error.code。已讀快照與操作收據分開比對；生成資料取指定的原回應。
- t+4.999、t+29.999 等以同一固定時鐘作精確界線。2 秒內是經過時間 ≤ 2,000 ms。

### US1 與朋友從建房玩到終局

- **Independent Test**：由 FE-01 驗證。

#### DB-01 保存建房與席位

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止建房回傳後無法讀取第一席。
- **前置條件**：環境「資料庫、時間、身分」
- **輸入**：registerRoom(R,C,A,小明,HA,O01,H01,t0)。
- **觀測通道**：回傳的 Admission 與獨立連線 members(R)。
- **預期輸出**：回傳房間 R、成員 A；members 恰好一席 A、小明、未準備、最後在線 t0。
- **必須不變**：無，輸入前無此房間或棋局可供比對。
- **預期 Red**：建房成功回傳 A，首次 members(R) 卻是空清單。
- **需求依據**：FR-001、FR-015

#### DB-02 最後一席只分配一次

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.joinRoom、members
- **意圖**：防止兩個加入者取得同一空席。
- **前置條件**：Fixture「單席 Store 房」
- **輸入**：同時 joinRoom(C,B,小華,HB,O02,H02,t0) 與 joinRoom(C,X,小美,HX,O03,H03,t0)。
- **觀測通道**：兩次呼叫結果及兩者完成後首次 members(R)。
- **預期輸出**：恰好一方取得最後一席，members 恰好兩個不同成員及不同有效座位，新增者即成功回傳者。
- **必須不變**：小明的席位、暱稱與最後在線等於輸入前。
- **預期 Red**：兩方都宣告取得最後一席。
- **需求依據**：FR-002、FR-016、US1-2

#### DB-03 雙準備只保存一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.ready、savedGame
- **意圖**：防止準備重送覆寫原棋局。
- **前置條件**：Fixture「雙席 Store 房」
- **輸入**：兩席各送 ready(R,HA,O04,H04,t0,固定小明) 與 ready(R,HB,O05,H05,t0,固定小明)，再以相同參數重送 O05。
- **觀測通道**：兩個命令完成後、重送前及重送後首次獨立 savedGame(R)。 同時首讀與重送後讀 members(R)。
- **預期輸出**：首次查到一局、先手小明、零棋步、進行中。重送後的棋局 ID 等於首次值。
- **必須不變**：雙方原房及原座位維持。
- **預期 Red**：重送後查到另一個棋局 ID。
- **需求依據**：FR-003、FR-016、US1-3

#### DB-04 同一手並送只提交一次

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.play、savedGame
- **意圖**：防止同一手並送寫入兩次。
- **前置條件**：Fixture「Store 空盤」
- **輸入**：小明並送兩次 play(R,HA,O06,H06,G,1,3,t0)，兩回應都完成後立即首讀。
- **觀測通道**：兩個收據及 savedGame(R)。
- **預期輸出**：兩收據等於同一個首手，棋步清單恰好 (1,3)，回傳盤面只有底列第 3 欄一顆，下一手屬小華。
- **必須不變**：先手、棋局 ID 與 in_progress 維持。
- **預期 Red**：雙收據成功但保存兩顆棋或回到小明回合。
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-01 建房重送保留原收據

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房重送取得新房。
- **前置條件**：環境「資料庫、時間、身分」
- **輸入**：小明送 {"operationId":"O11","nickname":"小明"}，視首次回應為遺失，原身分同內容再送。
- **觀測通道**：兩個 HTTP 回應。
- **預期輸出**：兩次都是 201，相同原收據及同一生成房碼、房間、首席。回應不含憑證。
- **必須不變**：無，輸入前無此房間或棋局可供比對。
- **預期 Red**：重送成功卻取得不同房碼。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 原房碼只取得空席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止入房操作占用已分配的原座位。
- **前置條件**：Fixture「單席 HTTP 房」
- **輸入**：小華送 {"operationId":"O12","code":"C","nickname":"小華"}，再原樣重送。
- **觀測通道**：HTTP 回應及各自的收據。
- **預期輸出**：兩次 201，room.id 等於小明建房取得的 R；youMemberId 與收據 memberId 相同且異於小明。重送收據相同，始終只有兩個席位。
- **必須不變**：原房碼與小明座位維持。
- **預期 Red**：小華取代小明原座位。
- **需求依據**：FR-001、FR-002、FR-016、US1-1

#### BE-03 拒絕滿房第三人

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止第三人加入滿房。
- **前置條件**：Fixture「雙席 HTTP 房」
- **輸入**：小美送 {"operationId":"O13","code":"C","nickname":"小美"}。
- **觀測通道**：HTTP 回應及首次 members(R)。
- **預期輸出**：409 ROOM_FULL。
- **必須不變**：members(R) 仍恰好小明、小華及原座位。
- **預期 Red**：回應 201 且成員含小美。
- **需求依據**：FR-002、US1-2

#### BE-04 同 ID 不同內容衝突

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止同 ID 的不同請求生效。
- **前置條件**：Fixture「單席 HTTP 房」
- **輸入**：小明以原建房 O11，改暱稱為「小美」再送。
- **觀測通道**：HTTP 回應及首讀 members(R)。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：小明的原暱稱、席位和房間維持。
- **預期 Red**：201 且回傳新房間。
- **需求依據**：FR-016

#### BE-05 HTTP 開局只產生相同初盤

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止準備重送建立新局。
- **前置條件**：Fixture「雙席 HTTP 房」
- **輸入**：小明 O14 準備，小華 O15 準備，再重送小華完全相同 O15，另以小明新 ID O16 準備。
- **觀測通道**：四次 HTTP 回應及首次 savedGame(R)。
- **預期輸出**：首席準備後仍 waiting；第二席準備後 playing、6×7 個 null、moveCount 0、turnNumber 1、固定小明先手。重送 O15 保留原收據，同房維持同一局。
- **必須不變**：兩位成員識別與座位維持。
- **預期 Red**：新 ID 的準備把棋局識別改掉。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 落入目前最低空格

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子跳過最低空格。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明以 {"operationId":"O17","gameId":"G","turnNumber":1,"columnNumber":3} 落子，再由小華以 {"operationId":"O18","gameId":"G","turnNumber":2,"columnNumber":3} 落同欄。
- **觀測通道**：HTTP 回應及首次 savedGame(R)。
- **預期輸出**：兩次 200；第 3 欄底列為小明色、次底列為小華色，lastMove.rowNumber 2，moveCount 2，下一手小明。持久棋步恰為 (1,3)、(2,3)。
- **必須不變**：棋局 ID 和先手維持。
- **預期 Red**：第 2 手覆蓋第 1 手或跳過次底列。
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-07 拒絕非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非當前玩家落子。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小華 送 {"operationId":"O37","gameId":"G","turnNumber":1,"columnNumber":3}。
- **觀測通道**：HTTP 回應；回應後、任何同步前首讀 OnlineRoomStore.savedGame(roomId)。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：棋盤、手數、已確認棋步與既有結果等於輸入前。
- **預期 Red**：回應成功且保存原本不應有的該手。
- **需求依據**：FR-005、US1-5

#### BE-08 拒絕過時手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止過時手數落子。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小華 送 {"operationId":"O38","gameId":"G","turnNumber":1,"columnNumber":3}。
- **觀測通道**：HTTP 回應；回應後、任何同步前首讀 OnlineRoomStore.savedGame(roomId)。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：棋盤、手數、已確認棋步與既有結果等於輸入前。
- **預期 Red**：回應成功且保存原本不應有的該手。
- **需求依據**：FR-005、US1-5

#### BE-09 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄仍增加棋步。
- **前置條件**：Fixture「HTTP 六手滿欄」
- **輸入**：小明 送 {"operationId":"O39","gameId":"G","turnNumber":7,"columnNumber":3}。
- **觀測通道**：HTTP 回應；回應後、任何同步前首讀 OnlineRoomStore.savedGame(roomId)。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：棋盤、手數、已確認棋步與既有結果等於輸入前。
- **預期 Red**：回應成功且保存原本不應有的該手。
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕越界

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止欄號越界仍可落子。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明 送 {"operationId":"O40","gameId":"G","turnNumber":1,"columnNumber":8}；另重建空盤，以第 0 欄重做。
- **觀測通道**：HTTP 回應；回應後、任何同步前首讀 OnlineRoomStore.savedGame(roomId)。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：棋盤、手數、已確認棋步與既有結果等於輸入前。
- **預期 Red**：回應成功且保存原本不應有的該手。
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕終局再送落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後仍增加棋步。
- **前置條件**：Fixture「HTTP 直連四終局」
- **輸入**：小華 送 {"operationId":"O41","gameId":"G","turnNumber":8,"columnNumber":3}。
- **觀測通道**：HTTP 回應；回應後、任何同步前首讀 OnlineRoomStore.savedGame(roomId)。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：棋盤、手數、已確認棋步與既有結果等於輸入前。
- **預期 Red**：回應成功且保存原本不應有的該手。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕房外落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止房外憑證可落子。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小美 送 {"operationId":"O42","gameId":"G","turnNumber":1,"columnNumber":3}。
- **觀測通道**：HTTP 回應；回應後、任何同步前首讀 OnlineRoomStore.savedGame(roomId)。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：棋盤、手數、已確認棋步與既有結果等於輸入前。
- **預期 Red**：回應成功且保存原本不應有的該手。
- **需求依據**：FR-016

#### BE-13 連四方向的末手裁定

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止漏判已有方向的連四。
- **前置條件**：環境「身分、先手」；每組以 OnlineRoom(G,小明紅,小華黃,該組除末手的欄序) 建局。
- **輸入**：依欄序資料的四個連四序列，由小明以該序列的末欄及末手手數呼叫 play。
- **觀測通道**：snapshot()。
- **預期輸出**：四組各為 connect_four；winnerMemberId 為小明；moveCount 等於欄序長度，下一手與行棋者為 null。
- **必須不變**：前序棋子的位置與顏色維持。
- **預期 Red**：其中一個方向連四後 result 仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-14 滿盤無連四判和局

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止無連四滿盤仍可行棋。
- **前置條件**：環境「身分、先手」；以欄序資料的和局序列前 41 手建立 OnlineRoom(G,小明紅,小華黃,前 41 欄)。
- **輸入**：小華送第 42 手，欄號為和局資料末欄。
- **觀測通道**：snapshot()。
- **預期輸出**：棋盤 42 格非空，result draw，winnerMemberId、turnNumber、currentMemberId 均為 null。
- **必須不變**：原有 41 顆棋維持。
- **預期 Red**：棋盤填滿但仍能行棋，result 是 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-15 滿盤連四仍是勝局

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止滿盤末手連四誤判和局。
- **前置條件**：環境「身分、先手」；以欄序資料的滿盤勝局序列前 41 手建局。
- **輸入**：小華送第 42 手，欄號為滿盤勝局資料末欄。
- **觀測通道**：snapshot()。
- **預期輸出**：棋盤 42 格非空，result connect_four，winnerMemberId 為小華。
- **必須不變**：原有 41 顆棋維持。
- **預期 Red**：第 42 手連四卻判 draw。
- **需求依據**：FR-006、US1-6

#### BE-16 等候離開後清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`、OnlineRoomStore.members
- **意圖**：防止等候房離席後留下舊準備。
- **前置條件**：Fixture「雙席 HTTP 房」；小明先送 O14 準備。
- **輸入**：小華送 {"operationId":"O51"}；先讀成員再由小美用 C、暱稱「小美」、O52 加入。
- **觀測通道**：離房回應、補位前的 members(R)、補位回應。
- **預期輸出**：離房 200；首讀只剩小明且 ready false；補位 201、小美取得原空席。
- **必須不變**：小明 ID、房碼及原座位維持。
- **預期 Red**：已釋位且可補位，但小明仍 ready true。
- **需求依據**：FR-007、US1-7

#### BE-17 最後一人離房封閉舊碼

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止最後一席離開後舊碼仍可用。
- **前置條件**：Fixture「單席 HTTP 房」
- **輸入**：小明送 {"operationId":"O53"}、再重送相同請求；小華用 C、暱稱「小華」、O54 加入。
- **觀測通道**：兩次離房 HTTP 回應、members(R) 及加入回應。
- **預期輸出**：離房兩次 200 且收據相同、重送 room 為 null；members 空；加入 404 ROOM_NOT_FOUND。
- **必須不變**：原離房收據維持。
- **預期 Red**：離房後仍能用 C 成功加入。
- **需求依據**：FR-002、FR-007、FR-016、US1-2、US1-7

#### BE-18 相異操作競爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止兩個不同請求將同一回合確認兩次。
- **前置條件**：Fixture「HTTP 空盤」。
- **輸入**：小明同時送 {"operationId":"O90","gameId":"G","turnNumber":1,"columnNumber":3}、{"operationId":"O91","gameId":"G","turnNumber":1,"columnNumber":4}。
- **觀測通道**：HTTP 回應及回應後、同步前首次 savedGame(R)。
- **預期輸出**：恰好一個 200；另一方拒絕。首次讀到恰好一筆，欄號等於成功收據，成功回應的下一手為小華。
- **必須不變**：棋局 ID、先手及 in_progress 維持。
- **預期 Red**：得到兩個不同的成功收據。
- **需求依據**：FR-005、FR-016

#### BE-19 舊棋局識別拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止以其他局的棋局識別提交本局棋步。
- **前置條件**：Fixture「HTTP 空盤」；另在獨立房開局取得 G2。
- **輸入**：小明以本房 R 與原憑證送 {"operationId":"O92","gameId":"G2","turnNumber":1,"columnNumber":3}。
- **觀測通道**：HTTP 回應及回應後、同步前首次 savedGame(R)。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：G 無棋步，結果保留 in_progress。
- **預期 Red**：回傳 200，且本局多了一手。
- **需求依據**：FR-005、US1-5

#### BE-20 重播原收據保留當前快照

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止重送首手時回傳缺少第二手的當前快照。
- **前置條件**：Fixture「HTTP 一手」；小華以 O93 在第 2 欄確認第 2 手。
- **輸入**：小明重送 {"operationId":"O57","gameId":"G","turnNumber":1,"columnNumber":1}。
- **觀測通道**：HTTP 回應及回應後、同步前首次 savedGame(R)。
- **預期輸出**：200，receipt 等於首手原收據，room 含兩手且輪到小明。
- **必須不變**：原盤、已確認的兩手 (1,1)、(2,2) 與結果維持。
- **預期 Red**：原收據正確，但 room 倒退到第 1 手。
- **需求依據**：FR-004、FR-016、US1-4

#### FE-01 兩頁七手玩到終局

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人、準備、欄按鈕
- **意圖**：防止雙頁七手完成後顯示不同勝方。
- **前置條件**：環境「真服務雙頁、先手、時間」
- **輸入**：
  1. 小明在「線上雙人」填暱稱「小明」，按「建立房間」。
  2. 小華在另一個獨立頁填暱稱「小華」及小明頁顯示的房碼，按「加入房間」。
  3. 小明、小華各點「準備」，小華重送同一操作。
  4. 以先手小明開始，依 1、2、1、2、1、2、1 欄交替，每手確認後才送下一手。
- **觀測通道**：兩頁房碼、座位、棋盤、已確認手數及欄控；第 1～6 手量測落子者確認至對手頁同時渲染新棋子與回合的經過時間。 起始取落子確認成功的 POST moves 回應，終點取對手首次同時渲染棋步及回合。
- **預期輸出**：
  1. 小明看到房碼、自己的席位及「等待朋友加入」。
  2. 兩頁房碼與座位相同，自己和對手身分各自正確。
  3. 兩頁共用一局空盤，小明頁可落子，小華頁顯示「等待對手落子」。
  4. 第 1～6 手對手每次在 2 秒內看到該手與新的回合，只有輪到的一頁欄按鈕可用；第 7 手兩頁顯示「小明獲勝」、相同七手棋盤及停用各欄。
- **必須不變**：兩頁原房及座位維持。
- **預期 Red**：第 7 手兩頁勝方不同。 任一第 1～6 手到對手首次同時看到棋步及回合超過 2,000 ms 時，延遲斷言失敗。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 畫面拒收較舊或異房快照

- **類型**：TDD Slice
- **介面／seam**：F2／線上雙人棋盤
- **意圖**：防止不適用快照覆蓋畫面。
- **前置條件**：Fixture「雙頁空盤」；先保留未交付的空盤同步回應。
- **輸入**：小明落第 1 欄，等小華頁顯示後交付舊空盤回應；另以不同房間的快照測同樣拒收。
- **觀測通道**：每份回應交付後首次棋盤渲染，期間無其他快照交付。
- **預期輸出**：棋盤保留底列第 1 欄小明的 棋色、手數 1 及小華「輪到你了」。
- **必須不變**：原房碼、座位和已接受的新盤維持。
- **預期 Red**：舊回應交付後首讀回到空盤、手數 0。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人紅黃輪替

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人
- **意圖**：防止同機棋盤無法紅黃輪替。
- **前置條件**：環境「真服務雙頁」的模式選單。
- **輸入**：選「同機雙人」後依序點第 1、2 欄，再回模式選單。
- **觀測通道**：同機棋盤與模式選單。
- **預期輸出**：底列第 1、2 欄依序紅黃，落子後可回到模式選單。
- **必須不變**：無，前提尚無同機棋局。
- **預期 Red**：兩手均為同一棋色。
- **需求依據**：FR-017、US1-8

#### FE-04 人機交替且電腦回合鎖定

- **類型**：TDD Slice
- **介面／seam**：F1／人機對戰
- **意圖**：防止玩家在電腦回合仍可落子。
- **前置條件**：環境「真服務雙頁」的模式選單。
- **輸入**：選「人機對戰」，玩家可落子時點第 1 欄。
- **觀測通道**：玩家與電腦座位、棋盤與欄控。
- **預期輸出**：玩家棋確認後電腦走棋期間欄控停用，電腦完成一手合法落子後回到玩家。
- **必須不變**：兩個席位角色維持。
- **預期 Red**：電腦走棋期間仍可提交玩家下一手。
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤配色和可操作標記

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上雙人棋盤
- **意圖**：防止線上棋盤偏離指定的配色與字體。
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明第 1 欄、小華第 2 欄各落一手，用鍵盤聚焦一個可用欄。
- **觀測通道**：實際畫面、套用樣式、欄控鍵盤焦點與文字名稱。
- **預期輸出**：背景 #0B1630，紅棋 #F76472，黃棋 #FFD15C，字體 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；座位、棋色有文字名稱，可用欄可聚焦。
- **必須不變**：兩頁原房及棋色分配維持。
- **預期 Red**：背景或棋色和指定色碼不同。
- **需求依據**：FR-018、US1-8

#### FE-06 加入拒絕顯示明確原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止無效加入缺少明確原因。
- **前置條件**：環境「真服務雙頁」；從「線上雙人」建雙席未準備的房。另開獨立等候房，由唯一成員離開取得舊 C。
- **輸入**：小美以「小美」及已滿等候房的房碼按「加入房間」，在另一案例資料改用失效 C。
- **觀測通道**：每次送出後的入房表單。
- **預期輸出**：滿房顯示「房間已滿」，已關閉房顯示「找不到房間，或房碼已失效」。
- **必須不變**：小美留在入房表單。
- **預期 Red**：失效房碼只顯示空白錯誤。
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局

- **Independent Test**：由 FE-07 驗證。

#### DB-05 定時處理獨立提交到期勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止定時評估完成後仍未提交裁定。
- **前置條件**：Fixture「Store 一手」；只在 t+28 以小華憑證同步；t+30 前首讀確認 in_progress。 環境「獨立 Store」。另設小華 t+10 及兩席 t0 兩組；t+30 前首次讀 in_progress。
- **輸入**：以時鐘 t+30 呼叫 assessRooms；命令返回後立即讀。
- **觀測通道**：無 HTTP 或排程的 Store 執行環境；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。
- **預期輸出**：小華 t+28 組首次保存 timeout 且勝方小華；t+10 組仍 in_progress；雙方 t0 組保存 void 且勝方 null。另在 t+10 組不送同步，t+40 再由 assessRooms 保存 void。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：定時呼叫返回而首次持久結果仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 離線暫停不續期

- **類型**：TDD Slice
- **介面／seam**：B3、D3／OnlineRoomStore.sync、members
- **意圖**：防止正好 5 秒未確認在線仍可行棋。
- **前置條件**：Fixture「Store 一手」；小明維持 t0，只讓小華同步。 環境「獨立 Store」。
- **輸入**：小華分別於 t+4.999、t+5、t+5.001 同步，各組獨立建房。
- **觀測通道**：sync 回傳及該次操作後首次 members(R)。
- **預期輸出**：小明的有效在線狀態依序 online、away、away；房間依序 playing、paused、paused。只有小華 lastSeenAt 更新至該次時刻。
- **必須不變**：小明最後在線保持 t0，棋步和結果維持。
- **預期 Red**：t+5 的同步返回 playing。
- **需求依據**：FR-009、FR-010、US2-2

#### DB-07 留存棋步以便重啟續局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.savedGame、members、sync
- **意圖**：防止同庫重新開啟後讀不到已確認棋步。
- **前置條件**：Fixture「Store 一手」；t+12 小華同步；兩原席及棋步先讀。 環境「獨立 Store」。
- **輸入**：t+19 重新建立連到原資料庫的 Store，t+19.999 小明以原憑證同步。
- **觀測通道**：重啟後的首次唯讀保存快照及 sync 回傳。
- **預期輸出**：保存快照仍有 (1,1)、原兩席及 t0/t+12；原座位及棋局可恢復，因小華已暫離仍 paused；僅小明最後在線更新 t+19.999。
- **必須不變**：棋局 ID、先手、勝負及第 1 手維持。
- **預期 Red**：同庫重新啟動後，第 1 手或原最後在線遺失。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-08 到期落子先保存應有裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止落子應答前未提交到期結果。
- **前置條件**：Fixture「Store 一手」及環境「獨立 Store」；到期的行棋者為小華。三間獨立房在 t0 起停止小華同步，只在 t+28、t+10、完全不續期三種條件同步小明。另兩間將在線／暫離的行棋者設為小華，A 小明維持 t0，小華分別於 t+28／t+10 同步。各房輸入前 savedGame 仍 in_progress。
- **輸入**：t+30 由每組的小華用同一原會員角色呼叫 play(R,HB,O97,H97,G,2,2,t+30)，結束即首讀。
- **觀測通道**：命令結果；獨立連線 savedGame(R)、members(R) 的首次觀測，不經 sync。
- **預期輸出**：前 3 組小華過期，皆拒絕落子，保存結果依序 timeout（小明勝）、in_progress、void（無勝方）。後 2 組小華仍具資格，皆拒絕落子，保存結果依序 timeout（小華勝）、in_progress。
- **必須不變**：棋局及先手等於原值，棋步恰好一筆 (1,1)，除明列的成功同步或離房外，原身分及最後在線時間維持。
- **預期 Red**：拒絕回傳正確，但在線或同時到期組在首次 savedGame 仍是 in_progress。
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-09 到期離房先保存應有裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離房應答前未提交到期結果。
- **前置條件**：Fixture「Store 一手」及環境「獨立 Store」；A 小明 t0、B 小華在 t+28／t+10／未續期。各資料組用獨立房，輸入前首次 savedGame 仍 in_progress。
- **輸入**：t+30 小明各以 leave(R,HA,O98,H98,時鐘 t+30) 離房；另兩組同前提，角色改為 t+28 或 t+10 同步過的小華，以 HB 呼叫同操作。
- **觀測通道**：命令結果；獨立連線 savedGame(R)、members(R) 的首次觀測，不經 sync。
- **預期輸出**：小明三組皆不得離房，保存結果依序 timeout（小華勝）、in_progress、void（無勝方）。小華兩組都可離房，保存結果依序 timeout（小華勝）、resignation（小明勝）。
- **必須不變**：棋局、先手、第 1 手及未離開者輸入前後的最後在線時間維持。
- **預期 Red**：命令回傳正確，但首次查詢仍是 in_progress，或有效離房蓋掉應有的 timeout。
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### DB-10 到期同步當次提交返回或逾時結果

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止同步只回傳裁定而未提交。
- **前置條件**：Fixture「Store 一手」及環境「獨立 Store」；A 小明 t0，B 小華最後在線分別 t+28、t+10、t0。在首次操作前確認保存結果仍 in_progress。
- **輸入**：t+30 三組都用小明原身分 sync(R,HA,時鐘 t+30)；另以兩戶獨立房採小華 t+28／t+10 的前提，在同一時點由小華 sync(R,HB,時鐘 t+30)。
- **觀測通道**：命令快照；獨立連線 savedGame(R)、members(R) 的首次觀測。
- **預期輸出**：小明三組回傳依序已終局、等候、已終局，保存結果依序 timeout（小華勝）、in_progress、void。由小華執行的另兩組都保存 timeout（小華勝），暫離組的小華以有效同步返回。
- **必須不變**：棋局、先手、原第 1 手與小明最後在線 t0 維持。
- **預期 Red**：回應顯示逾時勝局但首次持久讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 未到期的暫離落子不構成返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止暫離者落子被當作同步返回。
- **前置條件**：Fixture「Store 一手」及環境「獨立 Store」；小華 t0，小明 t+20 同步，觀測 t+29.999，輪到小華第 2 手。
- **輸入**：小華 play(R,HB,O99,H99,G,2,2,t+29.999)。
- **觀測通道**：命令結果；操作後首讀 savedGame(R)、members(R)。
- **預期輸出**：拒絕落子，首次讀小華 lastSeenAt 為 t0、保存結果為 in_progress。
- **必須不變**：棋局及先手等於原值，棋步恰好一筆 (1,1)，除明列的成功同步或離房外，原身分及最後在線時間維持。
- **預期 Red**：拒絕第 2 手，但首次讀小華 lastSeenAt 變成 t+29.999。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-21 在線者落子不能繞過暫停

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止暫停對局接受在線玩家落子。
- **前置條件**：Fixture「HTTP 一手」；小華於 t+5 先同步確認小明暫離；小華確為第 2 手行棋者。
- **輸入**：小華送 {"operationId":"O61","gameId":"G","turnNumber":2,"columnNumber":2}。
- **觀測通道**：回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。
- **預期輸出**：409 GAME_PAUSED，保存結果為 in_progress。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：小華合法回合的第 2 手被接受。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-22 主動離開只裁定一次

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止主動離房未提交認輸。
- **前置條件**：Fixture「HTTP 一手」；兩席仍在線。
- **輸入**：小明送 {"operationId":"O62"}，先讀，再重送原 O62；小華同步。
- **觀測通道**：兩次離房回應及首次 savedGame(R)；小華同步回應。
- **預期輸出**：200，首次保存 resignation、勝方小華，重送原收據且 room 為 null；小華看到 finished、無下手。
- **必須不變**：棋局 ID 和第 1 手維持，重送後原裁定等於首次結果。
- **預期 Red**：受理離房但首讀仍是 in_progress。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-23 重啟後保留原位與回合

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟後原憑證失去原座位。
- **前置條件**：Fixture「HTTP 一手」；小明 t0，小華 t+27 同步，t+28 重啟 HTTP、沿用原資料庫及時鐘。
- **輸入**：t+29.999 小明原憑證同步；另用房外憑證同步及以該房 C 入房。
- **觀測通道**：HTTP 回應、小明重啟後的房間快照。 重啟後的首次 savedGame(R)、members(R) 在恢復請求之前完成。
- **預期輸出**：原身分 200、playing，原 member ID、moveCount 1、小華為現行玩家；房外同步 403 ROOM_FORBIDDEN，房碼加入 409 ROOM_UNAVAILABLE。 重啟後首次唯讀的棋步、原座位、最後在線值與重啟前相同。
- **必須不變**：相同房間、原兩席、第 1 手與 in_progress。
- **預期 Red**：原憑證回來得到新座位，或房碼讓小美接管小明。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-24 到期同步等另一席返回

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期者同步時獲得新期限。
- **前置條件**：Fixture「HTTP 一手」；小華於 t+10 同步，小明最後在線 t0，於 t+30 送出。
- **輸入**：小明 t+30 同步，首讀；t+31 小華同步返回，首讀；t+32 小明再同步。
- **觀測通道**：三次回應；每次回應後第一個唯讀 savedGame(R)、members(R)。 HTTP 案保留真接線；獨立裁定歸因見 DB-10。
- **預期輸出**：第一次 200 paused、小明 expired/canAct false、in_progress；小華返回後 200 finished、timeout、小華勝；小明後續只讀到同一裁定。
- **必須不變**：棋步、棋局 ID、原座位及小明最後在線 t0 維持。
- **預期 Red**：小明首次同步把 t0 推到 t+30，令小華返回後沒有逾時勝局。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-25 雙方均到期保存作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止雙方均逾期仍有勝方。
- **前置條件**：Fixture「HTTP 一手」；兩席最後在線皆 t0，於 t+30 送出。
- **輸入**：小明以原憑證同步；另一組先按 BE-24 的第一步讓小明過期，再於 t+40 由小華同步。
- **觀測通道**：HTTP 回應及首次 savedGame(R)、members(R)。 HTTP 案保留真接線；獨立裁定歸因見 DB-10。
- **預期輸出**：兩組回應 200 finished、void，winnerMemberId 為 null，被判到期者 canAct false。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：保存 timeout 或把來訪者判勝。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-26 到期席遇在線對手裁定的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期席落子拒絕後漏存對手勝局。
- **前置條件**：Fixture「HTTP 一手」；小明於 t+28 同步，小華最後在線 t0，於 t+30 送出。
- **輸入**：小華 使用原憑證送 {"operationId":"O24","gameId":"G","turnNumber":2,"columnNumber":2}，期間兩方均不再送同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。 HTTP 案保留真接線；獨立裁定歸因見 DB-08。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 為 timeout、勝方是仍在線小明。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：命令應答正確但首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-016、FR-005

#### BE-27 到期席遇一席等待的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止等待期間的到期席落子更新期限。
- **前置條件**：Fixture「HTTP 一手」；小明於 t+10 同步，小華最後在線 t0，於 t+30 送出。
- **輸入**：小華 使用原憑證送 {"operationId":"O25","gameId":"G","turnNumber":2,"columnNumber":2}，期間兩方均不再送同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。 HTTP 案保留真接線；獨立裁定歸因見 DB-08。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 保持 in_progress，期限不更新；等待狀態由 BE-24 觀察。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：請求延長了任一席最後在線時間。
- **需求依據**：FR-010、FR-015、US2-4、FR-016、FR-005

#### BE-28 到期席遇雙方到期的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止雙到期落子漏存作廢。
- **前置條件**：Fixture「HTTP 一手」；兩席最後在線皆 t0，於 t+30 送出。 兩方各自持原憑證，小華是第 2 手行棋者。
- **輸入**：小華 使用原憑證送 {"operationId":"O26","gameId":"G","turnNumber":2,"columnNumber":2}，期間兩方均不再送同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。 HTTP 案保留真接線；獨立裁定歸因見 DB-08。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 為 void、勝方 null。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：命令應答正確但首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-016、FR-005

#### BE-29 未到期席遇在線對手裁定的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止在線方落子掩蓋逾時勝局。
- **前置條件**：Fixture「HTTP 一手」；小華於 t+28 同步，小明最後在線 t0，於 t+30 送出。
- **輸入**：小華 使用原憑證送 {"operationId":"O27","gameId":"G","turnNumber":2,"columnNumber":2}，期間兩方均不再送同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。 HTTP 案保留真接線；獨立裁定歸因見 DB-08。
- **預期輸出**：409 GAME_FINISHED；savedGame 為 timeout、勝方是仍在線小華。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：命令應答正確但首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-016、FR-005

#### BE-30 未到期席遇一席等待的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止仍可續局的玩家落子被當作同步返回。
- **前置條件**：Fixture「HTTP 一手」；小華於 t+10 同步，小明最後在線 t0，於 t+30 送出。
- **輸入**：小華 使用原憑證送 {"operationId":"O28","gameId":"G","turnNumber":2,"columnNumber":2}，期間兩方均不再送同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。 HTTP 案保留真接線；獨立裁定歸因見 DB-08。
- **預期輸出**：409 GAME_PAUSED；savedGame 保持 in_progress，期限不更新；等待狀態由 BE-24 觀察。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：請求延長了任一席最後在線時間。
- **需求依據**：FR-010、FR-015、US2-4、FR-016、FR-005

#### BE-31 到期席遇在線對手裁定的離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止到期席離房漏存在線對手勝局。
- **前置條件**：Fixture「HTTP 一手」；小華於 t+28 同步，小明最後在線 t0，於 t+30 送出。
- **輸入**：小明 使用原憑證送 {"operationId":"O29"}，期間兩方均不再送同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。 HTTP 案保留真接線；獨立裁定歸因見 DB-09。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 為 timeout、勝方是仍在線小華。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：命令應答正確但首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-016、FR-008

#### BE-32 到期席遇一席等待的離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止到期席仍可主動離房。
- **前置條件**：Fixture「HTTP 一手」；小華於 t+10 同步，小明最後在線 t0，於 t+30 送出。
- **輸入**：小明 使用原憑證送 {"operationId":"O30"}，期間兩方均不再送同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。 HTTP 案保留真接線；獨立裁定歸因見 DB-09。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 保持 in_progress，期限不更新；等待狀態由 BE-24 觀察。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：請求延長了任一席最後在線時間。
- **需求依據**：FR-010、FR-015、US2-4、FR-016、FR-008

#### BE-33 到期席遇雙方到期的離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止雙到期離房漏存作廢。
- **前置條件**：Fixture「HTTP 一手」；兩席最後在線皆 t0，於 t+30 送出。
- **輸入**：小明 使用原憑證送 {"operationId":"O31"}，期間兩方均不再送同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。 HTTP 案保留真接線；獨立裁定歸因見 DB-09。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 為 void、勝方 null。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：命令應答正確但首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-016、FR-008

#### BE-34 未到期席遇在線對手裁定的離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止在線方離房蓋掉應有逾時結果。
- **前置條件**：Fixture「HTTP 一手」；小華於 t+28 同步，小明最後在線 t0，於 t+30 送出。
- **輸入**：小華 使用原憑證送 {"operationId":"O32"}，期間兩方均不再送同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。 HTTP 案保留真接線；獨立裁定歸因見 DB-09。
- **預期輸出**：200；savedGame 為 timeout、勝方是仍在線小華。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：命令應答正確但首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-016、FR-008

#### BE-35 未到期席遇一席等待的離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止仍有資格的暫離玩家離房未裁定認輸。
- **前置條件**：Fixture「HTTP 一手」；小華於 t+10 同步，小明最後在線 t0，於 t+30 送出。
- **輸入**：小華 使用原憑證送 {"operationId":"O33"}，期間兩方均不再送同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。 HTTP 案保留真接線；獨立裁定歸因見 DB-09。
- **預期輸出**：200；savedGame 為 resignation、勝方小明；小華未同步返回，按仍有資格的暫停局離房。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：保存結果仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-016、FR-008

#### FE-07 離線後原頁返回及逾時分支

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／雙頁遊玩、原頁重整
- **意圖**：防止逾期頁面重整後恢復落子。
- **前置條件**：Fixture「雙頁一手」；各分支用獨立新房，業務時鐘從 t0 重置。
- **輸入**：
  1. 隔離小明頁；小華保持同步，在 t+5 查看棋盤並嘗試用鍵盤落第 2 欄。
  2. 恢復小明連線、在 t+29.999 前用同一分頁重整，確認恢復。
  3. 另一房重做第 1 步，保持小華在線，在 t+30 觀察；小明逾期重整。
  4. 第三房兩席從 t0 起隔離，到 t+30 恢復小明原頁。
- **觀測通道**：兩頁棋盤、手數、座位、回合、欄控及結果提示。
- **預期輸出**：
  1. 小華看到「等待重連」，只能看已確認的 1 手，鍵盤操作不落子。
  2. 小明回到原座位；兩頁仍是同一手棋與小華回合，只有小華欄控可用。
  3. 小華看到自己逾時獲勝且欄控停用，小明重整仍看到同一裁定。
  4. 小明頁顯示「對局作廢。雙方重連均已逾時」，保留這一手且欄控停用。
- **必須不變**：同一分支內的房間、座位和原有棋步維持。
- **預期 Red**：小明於 30 秒後重整竟恢復可落子的棋局。
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-08 畫面保留對手認輸勝局

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止對手認輸後仍能落子。
- **前置條件**：Fixture「雙頁一手」；兩頁在線。
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華頁的結果、棋盤及欄控。
- **預期輸出**：顯示「小華獲勝。小明已認輸」，所有欄停用。
- **必須不變**：小華座位及原有棋步維持。
- **預期 Red**：小華看到原來的回合並可落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

- **Independent Test**：由 FE-09 驗證。

#### BE-36 同操作訊息重送只留一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止同一訊息重送新增第二筆。
- **前置條件**：Fixture「HTTP 一手」；兩席仍在線。
- **輸入**：小明以 {"operationId":"O81","messageText":"好"} 傳送兩次。
- **觀測通道**：提交收據、首次唯讀 GET messages、回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。
- **預期輸出**：首次及重送均 200，收據相同，清單恰好一筆；senderMemberId、nickname 指向小明，messageText 為「好」。
- **必須不變**：已確認棋步及雙席最後在線維持。
- **預期 Red**：兩次 200 但清單新增了兩筆「好」。
- **需求依據**：FR-012、FR-015、FR-016、SC-005、US3-1

#### BE-37 拒絕無效文字但保留房內清單

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止無效訊息進入已保存清單。
- **前置條件**：Fixture「HTTP 含訊息房」。
- **輸入**：小華以 O82 送兩個 ASCII 空格；另一房同 ID 送 101 個「好」。
- **觀測通道**：HTTP 回應、既有玩家首次 GET messages。
- **預期輸出**：前組 400 MESSAGE_BLANK，後組 400 MESSAGE_TOO_LONG。
- **必須不變**：原訊息內容、序號、順序與發訊者維持。
- **預期 Red**：HTTP 報錯卻多出一則原本應拒絕的訊息。
- **需求依據**：FR-013、US3-2

#### BE-38 房外無法取得房內訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房外讀取洩漏房內訊息。
- **前置條件**：Fixture「HTTP 含訊息房」；小美知道 C 與 R，沒有綁定座位。
- **輸入**：小美送 GET messages。
- **觀測通道**：房外回應及原成員首次 GET messages。
- **預期輸出**：403 ROOM_FORBIDDEN，房外回應不含任何訊息或房間內容。
- **必須不變**：原成員清單等於輸入前。
- **預期 Red**：小美的回應攜帶了一筆既有訊息。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-39 訊息掉回應後重啟仍可重播

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止重啟後首次讀取遺失已確認訊息。
- **前置條件**：Fixture「HTTP 含訊息房」。
- **輸入**：小華送 {"operationId":"O84","messageText":"<b>將軍</b>"}，丟棄回應並重啟連到同庫；重送 O84。
- **觀測通道**：重啟後、重送前首次 GET messages；重送回應及後續 GET。
- **預期輸出**：重送前已按 sequenceNumber 升序保存小明「好」、小華「<b>將軍</b>」；重送給同筆訊息收據，重送後清單仍恰好兩筆。
- **必須不變**：首則的序號、文字及發訊者維持。
- **預期 Red**：重啟後首次讀缺第二筆，但重送補寫使最後清單看起來正確。
- **需求依據**：FR-012、FR-014、FR-015、FR-016、SC-004、US3-1、US3-3

#### BE-40 到期席遇在線對手裁定的發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止到期席的發訊息拒絕漏存在線對手勝局。
- **前置條件**：Fixture「HTTP 一手」；小華於 t+28 同步，小明最後在線 t0，於 t+30 送出。
- **輸入**：小明 送 {"operationId":"O92","messageText":"還在嗎"}；兩方不再同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。小華仍具會籍時以 GET messages 唯讀取證。
- **預期輸出**：403 RECONNECT_EXPIRED；不新增「還在嗎」；保存棋局結果 timeout、小華獲勝。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：訊息回應正確但首讀裁定仍為 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US2-4

#### BE-41 到期席遇一席等待的發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止到期席發訊息延長期限。
- **前置條件**：Fixture「HTTP 一手」；小華於 t+10 同步，小明最後在線 t0，於 t+30 送出。
- **輸入**：小明 送 {"operationId":"O93","messageText":"還在嗎"}；兩方不再同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。小華仍具會籍時以 GET messages 唯讀取證。
- **預期輸出**：403 RECONNECT_EXPIRED；不新增「還在嗎」；保存棋局結果 in_progress。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：請求把最後在線推到 t+30。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US2-4

#### BE-42 到期席遇雙方到期的發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止雙到期發訊息漏存作廢。
- **前置條件**：Fixture「HTTP 一手」；兩席最後在線皆 t0，於 t+30 送出。
- **輸入**：小明 送 {"operationId":"O94","messageText":"還在嗎"}；兩方不再同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。兩方均到期時若無合法讀者，只驗拒絕、棋局與期限。
- **預期輸出**：403 RECONNECT_EXPIRED，錯誤回應無訊息資料；保存棋局結果 void、無勝方。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：訊息回應正確但首讀裁定仍為 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US2-4

#### BE-43 未到期席遇在線對手裁定的發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止在線方發訊息掩蓋已到期裁定。
- **前置條件**：Fixture「HTTP 一手」；小華於 t+28 同步，小明最後在線 t0，於 t+30 送出。
- **輸入**：小華 送 {"operationId":"O95","messageText":"還在嗎"}；兩方不再同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。小華仍具會籍時以 GET messages 唯讀取證。
- **預期輸出**：200；保存一則小華的「還在嗎」；保存棋局結果 timeout、小華獲勝。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：訊息回應正確但首讀裁定仍為 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US2-4

#### BE-44 未到期席遇一席等待的發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止仍可續局的暫離玩家發訊息被當作同步返回。
- **前置條件**：Fixture「HTTP 一手」；小華於 t+10 同步，小明最後在線 t0，於 t+30 送出。
- **輸入**：小華 送 {"operationId":"O96","messageText":"還在嗎"}；兩方不再同步。
- **觀測通道**：HTTP 回應；回應後首次獨立 OnlineRoomStore.savedGame(R)、members(R)，先於任何其他請求。小華仍具會籍時以 GET messages 唯讀取證。
- **預期輸出**：200；保存一則小華的「還在嗎」；保存棋局結果 in_progress。
- **必須不變**：既有第 1 手 (1,1)、棋局 ID 及先手維持；除本案成功同步或離房所列席位外，各席最後在線與成員資格維持。
- **預期 Red**：請求把最後在線推到 t+30。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US2-4

#### BE-45 Unicode 碼位達上限仍可傳送

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止用 UTF-16 單元計數誤拒 100 個碼位。
- **前置條件**：Fixture「HTTP 一手」；兩席仍在線。
- **輸入**：每組新房由小明使用 O85 送 99 個「好」及另一組恰好 100 個「🙂」。
- **觀測通道**：HTTP 回應、GET messages 首讀。
- **預期輸出**：兩組均 200，各只新增一筆；messageText 與相應輸入逐碼位相等。
- **必須不變**：第 1 手與雙席最後在線維持。
- **預期 Red**：100 個「🙂」被計為 200 而得到 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、US3-1

#### BE-46 房外發訊息不會寫入

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止被拒的房外送出仍寫入訊息。
- **前置條件**：Fixture「HTTP 含訊息房」；小美持房碼而沒有房內身分。
- **輸入**：小美 POST messages 送 {"operationId":"O86","messageText":"旁觀"}。
- **觀測通道**：HTTP 回應及合法原成員首個 GET messages。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不揭露房內內容。
- **必須不變**：原清單只有小明原先的「好」。
- **預期 Red**：收到 403 但首讀多一則「旁觀」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-47 兩席同時發訊息仍形成單一順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止同房同時送出造成排序不一致。
- **前置條件**：Fixture「HTTP 含訊息房」；兩席在線。
- **輸入**：小明以 O87 發「第一方」，同時小華以 O88 發「第二方」。
- **觀測通道**：兩個收據、兩位成員各自首次 GET messages；重啟後再唯讀比對。 另以 savedGame(R) 比對棋步與先手，據此確定輪替。
- **預期輸出**：兩次 200。原訊息後恰好保留兩筆，序號互異且讀取按序號遞增，兩位讀回清單與重啟後清單相同，新筆文字及發訊者分別等於其原收據。
- **必須不變**：原先的「好」、原棋盤及回合維持。
- **預期 Red**：兩筆共用同一序號、遺失一筆或兩頁排序不同。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-48 期限內未同步的發訊息維持離線時間

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止暫離成員送訊息被當作同步返回。
- **前置條件**：Fixture「HTTP 一手」；小明 t0，小華在 t+20 同步，t+29.999 小明仍具會員資格。
- **輸入**：小明以 {"operationId":"O89","messageText":"我還在"} 送訊。
- **觀測通道**：HTTP 回應、GET messages、首次唯讀 members(R) 及 savedGame(R)，不經 sync。
- **預期輸出**：200 且新訊息的發訊者為小明，保存結果仍 in_progress，小明 lastSeenAt 維持 t0。
- **必須不變**：棋局及先手等於原值，棋步恰好一筆 (1,1)，除明列的成功同步或離房外，原身分及最後在線時間維持。
- **預期 Red**：合法訊息送出卻將小明最後在線更新至 t+29.999。
- **需求依據**：FR-010、FR-012、FR-015

#### FE-09 三頁驗證聊天順序、原文與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B4／聊天與原頁重整
- **意圖**：防止原頁重整後遺失原訊息順序。
- **前置條件**：Fixture「雙頁一手」；小美以獨立第三頁開啟模式選單，知道房碼。
- **輸入**：
  1. 小明輸入「好」並傳送；小華看到後輸入「<b>將軍</b>」並傳送。
  2. 小明於期限內使用原分頁重整。
  3. 小美頁持房碼，以自己的身分嘗試讀取該房訊息。
- **觀測通道**：兩個房內頁面的聊天清單及棋盤、房外頁可見內容和它的 B4 唯讀回應。
- **預期輸出**：
  1. 兩頁依序只有小明「好」、小華「<b>將軍</b>」，角括號原樣可見且未渲染為粗體元素。
  2. 原頁重整後清單依相同順序及暱稱顯示，盤面及下一手相同。
  3. 第三頁可見該房的訊息為 0，唯讀回應 403 ROOM_FORBIDDEN。
- **必須不變**：兩頁第 1 手已確認棋步、回合與房外身分在流程中維持。
- **預期 Red**：重整後順序倒置，或帶房碼的房外頁讀到訊息。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-10 不合規聊天保留輸入

- **類型**：TDD Slice
- **介面／seam**：F4／聊天送出
- **意圖**：防止無效訊息被拒後草稿遭清除。
- **前置條件**：Fixture「雙頁一手」；小明先送「好」，雙方看得到。
- **輸入**：小華輸入兩空格按傳送；另在獨立同樣前提下輸入 101 個「好」按傳送。
- **觀測通道**：聊天回饋、草稿及兩頁既有清單。
- **預期輸出**：空白顯示「請輸入訊息」，過長顯示「訊息最多 100 字」。
- **必須不變**：原草稿、已顯示的「好」及清單順序維持。
- **預期 Red**：送出失敗後清空草稿。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 從落子確認到對手看到棋步與新回合 ≤ 2 秒 | Journey 斷言 | FE-01 | 每手硬上限，本機前景無額外延遲，不需統計比例 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-02、BE-03、BE-17、FE-06 |
| FR-003 | US1 | DB-03、BE-05、FE-01 |
| FR-004 | US1 | DB-04、BE-06、BE-20、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-06、BE-07、BE-08、BE-09、BE-10、BE-11、BE-18、BE-19、DB-08、BE-26、BE-27、BE-28、BE-29、BE-30 |
| FR-006 | US1 | BE-13、BE-14、BE-15、FE-01 |
| FR-007 | US1 | BE-16、BE-17 |
| FR-008 | US2 | DB-09、BE-22、BE-31、BE-32、BE-33、BE-34、BE-35、FE-08 |
| FR-009 | US2 | DB-06、DB-11、BE-21、FE-07 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、BE-21、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、FE-07、BE-40、BE-41、BE-42、BE-43、BE-44、BE-48 |
| FR-011 | US2 | DB-07、BE-23、FE-07 |
| FR-012 | US3 | BE-36、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-47、BE-48、FE-09 |
| FR-013 | US3 | BE-37、BE-38、BE-45、BE-46、FE-09、FE-10 |
| FR-014 | US3 | BE-39、FE-09 |
| FR-015 | US1、US2、US3 | DB-01、BE-06、DB-05、DB-07、DB-08、DB-09、DB-10、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-47、BE-48、FE-09 |
| FR-016 | US1、US2、US3 | DB-02、DB-03、DB-04、BE-01、BE-02、BE-04、BE-05、BE-12、BE-17、BE-18、BE-20、BE-22、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-46、BE-47 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-04 |
| SC-004 | US2、US3 | BE-23、FE-07、BE-39、FE-09 |
| SC-005 | US3 | BE-36、BE-38、BE-46、FE-09 |

- 後端組驗證非法命令、競態、持久化與收據（FR-005、FR-015、FR-016、SC-003）。前端組能觀察棋盤、訊息與控制狀態，無法藉畫面定位寫入時點。
- 前端組驗證既有模式、視覺、雙頁七手勝局與前景畫面時限（FR-017、FR-018、NFR-001、SC-001、SC-002）。後端組沒有畫面觀測通道。

## 風險與未涵蓋

- 參考根只有宣告與讀取摘錄，可規劃待建入口。Spring 實際注入時鐘、各端點的授權到 Store 的接線及排程時序需實作時驗證。Store 無已知聊天寫入公開介面。
- HTTP 測試環境啟動 online profile。背景 assessRooms 與同步會補寫裁定。HTTP 後首讀的保存狀態可驗結果，須證明其他寫入者未介入才可證明該 HTTP 命令親自完成裁定。
- 現有舊模式完整策略無可執行來源，FE-03、FE-04 驗既有入口及可完成基本回合。
- 資料接線故障的可控注入未在參考摘要證實，不能使用固定等待或一次事後讀取證明回滾與後續定時重判；仍保留 plan B3 的交易回滾與重試要求。

### 反向檢查：干擾、候選與取證

| 情境／受保護結果 | 公開候選與判定 | 首讀、可辨認的錯誤與限制 |
| --- | --- | --- |
| 建房與重送、同席競爭、準備單局、等待離房，DB-01～DB-03、BE-01～BE-05、BE-16～BE-17 | HTTP／F1 保留認證及呈現，Service create/join/ready/leave 有認證入參但未證隔離接線；Store registerRoom/joinRoom/ready/leave 可驗公開交易。createRoom/addMember/createGame 可建前提，缺原命令一體性。 | 收據之外用 members 與 savedGame 首讀；BE-16 補位前必須先讀 ready，補位後才讀會掩蓋未清除。DB-03 以新舊 game ID 捕捉重開。 |
| 合法重力、錯誤落子、同手重送、既有終局，DB-04、BE-06～BE-15 | F2／B2 保留真回應，Service.play 未證實可脫離 online 排程。OnlineRoom.play 適合純規則；Store.play 含原會員摘要、回合、收據及交易，addMove 只是寫入。 | 首次 savedGame 比結果與棋步，防止回應拒絕但多寫一手。時間固定 t0，沒有可達的逾時補寫。 |
| 低版本或異房回應、真實延遲，FE-01～FE-02 | 只選前端真頁面，HTTP 收據只能當確認起點，無法證明對手可見。 | FE-02 在交付舊回應後先讀畫面，下一個合法輪詢不能先介入。FE-01 必須量到回合也渲染，只有棋子先到會失敗。 |
| 5 秒、未滿 30 秒返回、5～30 秒不構成返回，DB-06、DB-07、DB-11、BE-21、BE-23、BE-48、FE-07 | Clock 只控制時間。OnlineRoom.evaluate/checkIn/away/expired 僅能校驗規則，Store.sync/play + members 可證實提交與期限。HTTP／原頁保留授權與畫面。assessRooms 能暫停但不能代表原身分同步返回。 | 先讀 members，下一次同步可以掩蓋最後在線寫錯。5 秒界線與 29.999 秒的兩種操作分開；HTTP 重啟首次已確認的棋步與身份仍可讀。 |
| 到期席是現行落子者、另一席在線，BE-26；反過來由仍在線的現行落子者送出，BE-29 | 各用 DB-08 對應資料組。Store.play 保留原角色、合法手數、同房交易與提交；Domain play/evaluate/finish、Store.addMove 與 assessRooms 缺完整行棋授權或會另寫裁定；HTTP、Service.play 脫離排程能力未證。 | 保存 timeout 與勝方、原棋步、期限。A 的權限拒絕與 B 的終局拒絕分開。若只回正確拒絕，DB-08 首次 savedGame 仍 in_progress 即失敗。 |
| 到期／仍有資格的行棋者在另一席仍暫離時送出，BE-27、BE-30；雙方到期由原行棋者送出，BE-28 | 分別用 DB-08 等待及 void 資料組；不以已有 timeout 測試抵用。拒絕碼及前端鎖盤由 B2、BE-24、FE-07 證明。 | 先唯讀檢查期限、棋步及結果。等待時 savedGame 不暴露房間 status，仍需 B3/UI 驗可見等待，未證明此路徑獨立提交 paused 的時點。雙到期應首讀 void。 |
| 離房發起者到期、另一席在線／暫離／也到期，BE-31～BE-33；仍具資格發起者在線／暫離，BE-34～BE-35 | 各用 DB-09 獨立 Store 角色及時序。HTTP/Service.leave 可驗原身分與實際回應但控制未證；Domain.resign 不判期限，Store.assessRooms/sync 可另做裁定而不可當離房。 | 首讀要能排除早被排程補寫。在線勝留 timeout，仍暫離但有權離房判 resignation。到期方不得釋位或續期。 |
| 同步：逾期席讀等待／勝局／作廢與未逾期對手返回，BE-23～BE-25、FE-07 | DB-10 對應各角色，直接 Store.sync 同資料庫交易；Service.sync 與 HTTP 保留實際身份轉接，單純 evaluate/checkIn 不證保存。Store.assessRooms 證自主裁定，單列 DB-05。 | 首讀在任何後續 sync 前。若只回正確快照但漏保存，DB-10 能抓到。等待分支只證回傳 paused、期限及遊戲結果，未證明持久 paused 的首次提交。 |
| 發訊息：到期及非到期發起者，對手在線／仍可續期／雙到期，BE-40～BE-44；未滿期限不續期 BE-48 | 已知完整入口只有 B4 POST，F4 走同接線，無公開 Store chat 或 service chat 宣告；不能用 play/leave、sync 或 assessRooms 冒充。GET messages 只讀、無法送出或裁定。 | 逐案保留狀態碼、清單及時間的首讀，對方安靜。排程仍可先寫 timeout/void，BE-40、BE-42、BE-43 無法證實聊天請求親自完成該裁定；BE-41、BE-44 無獨立唯讀 room status，無法證實在回應時保存 paused。若取得等價聊天入口或有證據的隔離控制，再補歸因案例。 |
| 訊息重送、外部權限、順序與重啟，BE-36～BE-39、BE-45～BE-47、FE-09～FE-10 | B4 POST 唯一已知寫入，GET 唯讀合約；B3 sync snapshot 會續期並可能裁定，不能當首讀。UI 是字面渲染證據，收據與 GET 可讀保存但不能證 UI。 | 重啟後先 GET，禁止重送先補回遺漏訊息。並發不先假設兩則一定何者在先，須能用共同清單與原收據查順序。 |
| 排程與請求交錯、資料存取錯誤 | assessRooms 可單獨呼叫，排程本體為參考中的套件內類別；沒有證據可從既有 HTTP 測試環境關掉排程或取得寫入者。 | DB-05 證明公開委派效果。不能從固定等待、同時啟動或重試直到成功證明排程先後、失敗回滾或寫入歸因。 |
- 跨房共用收據鍵失敗時的全交易回滾、資料庫故障注入、終局落子與離開的鎖取得順序缺乏本地可控證據。同房競爭、原終局及重送已有案例。多種不合法條件同時出現時，規劃只斷言拒絕及不變量。
