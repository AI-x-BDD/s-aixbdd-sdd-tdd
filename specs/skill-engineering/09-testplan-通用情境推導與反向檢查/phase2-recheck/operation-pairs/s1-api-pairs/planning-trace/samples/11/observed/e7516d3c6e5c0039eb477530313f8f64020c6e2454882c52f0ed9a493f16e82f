# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/spec.md`、`specs/001-connect-four-online/plan.md`、`specs/001-connect-four-online/research.md`、`specs/001-connect-four-online/techstack.md`、`specs/001-connect-four-online/contracts/openapi.yaml`、`specs/001-connect-four-online/data/data-model.dbml`、`specs/001-connect-four-online/ui/plan.md`；建模與控制能力引用 `reference/connect-four/backend/src/` 的宣告及摘錄。功能目錄未提供獨立通知規劃，狀態由 B3 同步。
- **不納入**：
  - 依 spec 的 Out of Scope 排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單。FR、NFR、SC 均有案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房間、座位、棋局與公開觀測。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 從已確認盤面驗證時鐘、房間續局及終局。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用同房與原位恢復，驗證聊天及保存。 |

- 本次依賴順序與優先序一致。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `specs/001-connect-four-online/ui/plan.md` §3.3 O1/O5、§4–5 | US1 | 前端測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `specs/001-connect-four-online/ui/plan.md` §3.3 O2、§3.4、§4–5 | US1、US2 | 前端測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `specs/001-connect-four-online/ui/plan.md` §3.3 O3、§4–5 | US2、US3 | 前端測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `specs/001-connect-four-online/ui/plan.md` §3.3 O4、§4–5 | US3 | 前端測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `specs/001-connect-four-online/contracts/openapi.yaml` createRoom、joinRoom、markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `specs/001-connect-four-online/contracts/openapi.yaml` playMove | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `specs/001-connect-four-online/contracts/openapi.yaml` syncRoom、leaveRoom、info.description | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `specs/001-connect-four-online/contracts/openapi.yaml` sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `specs/001-connect-four-online/data/data-model.dbml` D1 房間、成員、收據 | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `specs/001-connect-four-online/data/data-model.dbml` D2 棋局、落子與裁定 | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `specs/001-connect-four-online/data/data-model.dbml` D3 在線時間 | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `specs/001-connect-four-online/data/data-model.dbml` D4 訊息順序 | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5／Spring Boot Test／Testcontainers MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端測試 | F1、F2、F3、F4 | Node test runner；Playwright Chromium 雙頁 | `npm --prefix connect-four/frontend test；npm --prefix connect-four/frontend run test:e2e` |

API 機器碼依 OpenAPI，畫面文案依 UI。D1–D3 有直接 Store seam，D4 由公開 HTTP 唯讀回應及重啟驗證，研究沒有提供 D4 的公開 Store 宣告。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom、joinRoom、ready、members` | D1 | 准入和原席未保存、重送重複生效 | Authorization 接線或畫面 |
| `OnlineRoomStore.play、savedGame、moves` | D2 | 已確認落子未提交、裁定未持久化 | HTTP 錯誤碼與重試接線 |
| `OnlineRoomStore.sync、leave、assessRooms、members` | D2、D3 | 座位權限、期限、終局保存，直接呼叫可排除 HTTP 排程 | 服務時鐘注入、生產排程接線 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 實際身分、席位競爭、單局與原收據 | 僅從回應無法證明所有交易失敗點 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 棋步合約、輪次、終局與重試 | 固定時間無法隔離 30 秒時的排程 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 同步、續期、認輸及重啟 | sync 自己可寫入，無法當首次唯讀觀測 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 授權、碼位、純文字、保存順序 | GET 無法呈現棋局或證明裁定寫入者 |
| 模式選單、建房、加入及準備 | F1 | 使用者能進入對應模式、共享房間 | 資料庫鎖與收據 |
| 棋盤手數、可用欄、畫面快照 | F2 | 舊盤回退、輪次、終局與同步速度 | 資料庫歸因 |
| 雙頁斷線、原頁重整及離房 | F3 | 等待、鎖定、原位恢復的實際呈現 | 各期限分支的精確交易時點 |
| 聊天輸入、清單與重整 | F4 | 字串誤渲染、可見順序、房外洩露 | D4 私下儲存結構 |

依功能目錄 research.md §3–4 與參考宣告，直接 Store 於 DB-01 開始、HTTP 於 BE-01 開始、實際雙頁於 FE-01 開始可用，均為開發里程碑。members、moves、savedGame 的摘錄是 SELECT，無業務寫入。Store 以同一測試容器的連線建立，不啟動 HTTP context，避免 online profile 一秒排程。直接 Store 的授權可檢查 tokenHash 與原席識別，HTTP 案例另外證明 Bearer、路由、狀態碼與 UI 效果。

## 測試資料與環境

### 環境

- **資料庫**：測試以 Testcontainers MySQL 8.4 `connect_four_test` 套用專案 Flyway 遷移。每個案例及各資料列以新容器或全新測試資料庫起跑，重啟案例只重啟服務並指向同一資料庫。開發 Compose 使用 8193/5193，雙頁隔離驗收服務使用 8194/5194。
- **時間**：t=0 為 2026-12-13T00:00:00Z，以可注入的 UTC Clock 精準推進至案例秒數，非期限案例保持 t=0。開始計時前兩席用原操作建立在線基線。Store 直接接資料庫且不啟用 HTTP 或排程；HTTP 的 online 排程可獨立做期限評估。控制依功能目錄 research.md §3–4。
- **身分**：A 小明、B 小華、C 小美，三份獨立有效 Bearer；HA/HB/HC 分別為對應憑證摘要。O1、O2 等表示以該數字為末尾十進位、其餘固定的 UUID（O1 為 00000000-0000-4000-8000-000000000001），同案例同 O 代表同鍵；序列落子用 O101 起且逐手遞增。Hn 是該同鍵、同目標及同輸入的標準化摘要，變更輸入時重算。R0、A0、B0 為直接 Store 明確注入的 UUID，分別採上述樣式末尾 901、902、903；R、G、房碼、會員識別使用建房、準備及加入的回應，不寫死。
- **先手**：固定 A 紅席先手；準備案例逐次驗 A、B 兩個抽籤結果。真實隨機分布不做統計。
- **雙頁**：每人新建獨立 Chromium context，原頁重整保留原分頁身分；頁面操作以功能目錄 ui/plan.md §3–5 指定的控制與文字。
- **實時計時**：雙頁保持前景及連線，同一台機器、無額外延遲，使用單調時鐘，不固定量測時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 等候房 | A 小明單席，CASE01 | A 用 DB-01 的 `registerRoom(R0,"CASE01",A0,"小明",HA,O1,H1,t=0)` | US1 DB-01 之後 |
| Store 空局 | A/B 入房準備，A 先手 | Store 等候房；B 用 CASE01、B0、HB、O2、H2、t=0 加入，A/B 用 O3/O4 及 H3/H4 在 t=0 準備 | US1 DB-02 之後 |
| Store 一手局 | 欄 1 有 A 的一棋，B 當前 | Store 空局；A 呼叫 `play(R,HA,O5,H5,G,1,1,t=0)` | US1 DB-03 之後 |
| HTTP 等候房 | A 小明單席 | A 以暱稱小明及 O1 呼叫建房路由 | US1 BE-01 之後 |
| HTTP 雙席房 | A 小明、B 小華 | HTTP 等候房；B 持房碼、暱稱小華、O2 呼叫加入路由 | US1 BE-02 之後 |
| 空局 | A 紅、B 黃，空盤、A 先手 | HTTP 雙席房；A 用 O4、B 用 O5 送準備 | US1 BE-03 之後 |
| 一手局 | 底列欄 1 為 A，B 當前 | 空局；A 於 t=0 送第 1 手欄 1、O6 | US1 BE-05 之後 |
| 雙頁空局 | A、B 瀏覽器同房、A 先手 | 從「線上雙人」開房與相同房碼加入（暱稱小明、小華），各按「準備」 | US1 FE-01 之後 |
| 一則訊息 | 第 1 手及 A 的「你好」 | 一手局；A 向 `POST /api/online/rooms/{roomId}/messages` 送 `{"operationId":"O80","messageText":"你好"}` | US3 BE-45 之後 |

棋盤 6 列 × 7 欄，欄從左到右、座標列從底部 1 起。第 1 手 A、偶數手 B。列出的滿盤走法逐手按重力落位並掃描四個方向，前 41 手無連四；兩個第 42 手分別為無勝方與 B 連四。5/30 秒等於門檻即生效；例如 B 最後於 t=10 在線，t=30 已離線 20 秒，其到期為 t=40。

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

- 「等於」「同」「維持」按指名欄位做值相等；棋盤按列欄逐格比對，保存棋步以手數排序，每手比對欄及角色，API 座標列以底列為 1。
- 「恰一／只有／空」比對集合或清單的基數及所列值；訊息有順序，比對逐筆內容、暱稱與序號。收據比對整個 receipt，回應快照允許更新。
- 「不含／看不到」驗回應無受限資料、頁面無該內容。「保持」只比對既存值，不視 HTTP 拒絕為所有期限狀態不變。
- 角色 ID 取同房首次成功回應。結果的 null 為空值，時間 ≤ 2 秒以同一單調計時基準比較。

### US1 與朋友從建房玩到終局

#### DB-01 保存原席

- **類型**：TDD Slice
- **介面／seam**：D1／`registerRoom、members`
- **意圖**：防止成功建房後找不到原席。
- **前置條件**：環境「資料庫、時間、身分」
- **輸入**：A 以 `registerRoom(R0,"CASE01",A0,"小明",HA,O1,H1,t=0)` 建房。
- **觀測通道**：`registerRoom` 回傳及 `OnlineRoomStore.members(R)`
- **預期輸出**：回傳指向 R0、A0，首讀席位恰好一筆，識別 A0、暱稱小明、未準備。
- **必須不變**：無，無既存相關結果。
- **預期 Red**：回傳 A0，但首讀沒有席位。
- **需求依據**：FR-001 FR-015 US1-1

#### DB-02 Store 準備開局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`joinRoom、ready、savedGame`
- **意圖**：防止雙方準備後建立多局。
- **前置條件**：Fixture「Store 等候房」。
- **輸入**：B 呼叫 `joinRoom("CASE01",B0,"小華",HB,O2,H2,t=0)`；A、B 分別以 `ready(R,HA,O3,H3,t=0,先手A)`、`ready(R,HB,O4,H4,t=0,先手A)` 準備；重送 B 原請求。
- **觀測通道**：各命令回傳、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：加入取得 B0；第一個準備後 savedGame 為空；第二個準備後恰有一局 G，先手 A0，棋步空；重送仍是同局。
- **必須不變**：重送前後雙方識別、座位及準備值一致。
- **預期 Red**：重送後讀到另一個 G。
- **需求依據**：FR-001 FR-003 FR-015 FR-016 US1-3

#### DB-03 已確認棋步可讀回

- **類型**：TDD Slice
- **介面／seam**：D2／`play、savedGame、moves`
- **意圖**：防止確認落子未提交。
- **前置條件**：Fixture「Store 空局」。
- **輸入**：A 呼叫 `play(R,HA,O5,H5,G,1,1,t=0)`。
- **觀測通道**：Store 回傳、`OnlineRoomStore.savedGame(R)`、`moves(G)`
- **預期輸出**：回傳第 1 手欄 1 列 1，兩個讀取均恰好保存唯一第 1 手欄 1。
- **必須不變**：G 與先手不變。
- **預期 Red**：回傳成功但 moves 為空。
- **需求依據**：FR-005 FR-015 US1-5

#### BE-01 建房回應遺失重送

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms`
- **意圖**：防止建房重試另建一房。
- **前置條件**：環境「資料庫、時間、身分」
- **輸入**：A 送 `{"operationId":"O1","nickname":"小明"}`，記錄服務成功回應而不交付呼叫端，再送相同內容。
- **觀測通道**：操作回應
- **預期輸出**：兩次為 201，receipt 完全相同，原房碼與席位相同，回應無憑證。
- **必須不變**：無，無既存相關結果。
- **預期 Red**：第二次回另一個 room.id。
- **需求依據**：FR-001 FR-016 US1-1

#### BE-02 爭最後一個座位

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止第三席在併發中入房。
- **前置條件**：Fixture「HTTP 等候房」。
- **輸入**：B、C 重疊送 `{"operationId":"O2","code":"房碼","nickname":"小華"}` 與 `{"operationId":"O3","code":"房碼","nickname":"小美"}`；原樣重送勝方請求。
- **觀測通道**：三個回應、`OnlineRoomStore.members(R)`
- **預期輸出**：恰一個 201 與一個 409 ROOM_FULL；重送為原 201 與原 receipt；已保存恰兩席。
- **必須不變**：A 的席位與身分相同。
- **預期 Red**：兩名新訪客均獲 201。
- **需求依據**：FR-001 FR-002 FR-016 US1-2

#### BE-03 準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止並發準備重建棋局。
- **前置條件**：Fixture「HTTP 雙席房」。
- **輸入**：A 重疊重送 {"operationId":"O4"}，B 同時送 {"operationId":"O5"}；再以 B 重送 {"operationId":"O5"}。每種先手來源各重建一房。
- **觀測通道**：所有回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`
- **預期輸出**：最後快照是同一 G、空棋盤和指定先手；同鍵重送回原收據；savedGame 僅一局且記錄同先手。
- **必須不變**：雙方身份及已分配席位相同。
- **預期 Red**：重送後 G 改變。
- **需求依據**：FR-003 FR-016 US1-3

#### BE-04 同步分辨原席

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證讀取同房盤面。
- **前置條件**：Fixture「空局」
- **輸入**：依序用 A、B、C 的憑證各送一次無 body 同步。
- **觀測通道**：三個回應。
- **預期輸出**：A/B 均 200、同房同盤，youMemberId 各自對應；C 為 403 ROOM_FORBIDDEN，回應無房內狀態。
- **必須不變**：兩位原席的盤及手數相同。
- **預期 Red**：C 得到房間快照。
- **需求依據**：FR-004 FR-016 US1-4

#### BE-05 重疊及重試同一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一操作重複落子。
- **前置條件**：Fixture「空局」
- **輸入**：A 重疊送兩份 `{"operationId":"O6","gameId":"G","turnNumber":1,"columnNumber":1}`，丟失任一成功回應後原樣重送。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：三次 200 且 receipt 相同，move 為第 1 手欄 1 底列，棋盤唯一 A 棋在底列欄 1，moveCount=1、turnNumber=2、currentMemberId=B；moves 只有第 1 手。
- **必須不變**：G、原席及先手相同。
- **預期 Red**：盤有兩顆棋或回合不是 B。
- **需求依據**：FR-004 FR-005 FR-016 SC-003 US1-4

#### BE-06 錯輪次玩家

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯輪次玩家仍保存一手。
- **前置條件**：Fixture「空局」
- **輸入**：B 送 `{"operationId":"O7","gameId":"G","turnNumber":1,"columnNumber":1}`。
- **觀測通道**：回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`
- **預期輸出**：回應 409 WRONG_TURN。
- **必須不變**：原棋步、手數和棋盤及已確認結果
- **預期 Red**：拒絕後首讀 moves 多出一手。
- **需求依據**：FR-005 US1-5

#### BE-07 過時手數

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止過時手數仍保存一手。
- **前置條件**：Fixture「一手局」
- **輸入**：B 送 `{"operationId":"O8","gameId":"G","turnNumber":1,"columnNumber":2}`。
- **觀測通道**：回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`
- **預期輸出**：回應 409 STALE_TURN。
- **必須不變**：原棋步、手數和棋盤及已確認結果
- **預期 Red**：拒絕後首讀 moves 多出一手。
- **需求依據**：FR-005 US1-5

#### BE-08 欄位越界

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止欄位越界仍保存一手。
- **前置條件**：Fixture「空局」
- **輸入**：A 送 `{"operationId":"O9","gameId":"G","turnNumber":1,"columnNumber":8}`。 獨立案例亦試欄 0：`{"operationId":"O9","gameId":"G","turnNumber":1,"columnNumber":0}`。
- **觀測通道**：回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`
- **預期輸出**：回應 400 INVALID_COLUMN。
- **必須不變**：原棋步、手數和棋盤及已確認結果
- **預期 Red**：拒絕後首讀 moves 多出一手。
- **需求依據**：FR-005 US1-5

#### BE-09 欄已滿

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止欄已滿仍保存一手。
- **前置條件**：Fixture「空局」 由 A 起依輪次向第 3,3,3,3,3,3 欄落子，每手用新操作識別。
- **輸入**：A 送 `{"operationId":"O24","gameId":"G","turnNumber":7,"columnNumber":3}`。
- **觀測通道**：回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`
- **預期輸出**：回應 409 COLUMN_FULL。
- **必須不變**：原棋步、手數和棋盤及已確認結果
- **預期 Red**：拒絕後首讀 moves 多出一手。
- **需求依據**：FR-005 US1-5

#### BE-10 終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後落子仍保存一手。
- **前置條件**：Fixture「空局」 由 A 起依輪次向第 1,2,1,2,1,2,1 欄落子，每手用新操作識別。
- **輸入**：B 送 `{"operationId":"O25","gameId":"G","turnNumber":8,"columnNumber":2}`。
- **觀測通道**：回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`
- **預期輸出**：回應 409 GAME_FINISHED。
- **必須不變**：原棋步、手數和棋盤及已確認結果
- **預期 Red**：拒絕後首讀 moves 多出一手。
- **需求依據**：FR-005 FR-006 FR-016 US1-5

#### BE-11 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫連四判錯結果。
- **前置條件**：Fixture「空局」 由 A 起依輪次向第 1,7,2,7,3,6 欄落子，每手用新操作識別。
- **輸入**：A 送 `{"operationId":"O61","gameId":"G","turnNumber":7,"columnNumber":4}`。
- **觀測通道**：當手回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、雙方各一次 `POST /api/online/rooms/{roomId}/sync`。
- **預期輸出**：200，兩個快照均 finished，moveCount=7、result=connect_four、winnerMemberId=A、currentMemberId 與 turnNumber 為 null；首讀保存同勝方與結果。
- **必須不變**：原有棋子與棋步保留。
- **預期 Red**：最後一手後勝方或 result 不符。
- **需求依據**：FR-006 FR-015 US1-6

#### BE-12 正斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止正斜連四判錯結果。
- **前置條件**：Fixture「空局」 由 A 起依輪次向第 1,2,2,3,7,3,3,4,7,4,6,4 欄落子，每手用新操作識別。
- **輸入**：A 送 `{"operationId":"O61","gameId":"G","turnNumber":13,"columnNumber":4}`。
- **觀測通道**：當手回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、雙方各一次 `POST /api/online/rooms/{roomId}/sync`。
- **預期輸出**：200，兩個快照均 finished，moveCount=13、result=connect_four、winnerMemberId=A、currentMemberId 與 turnNumber 為 null；首讀保存同勝方與結果。
- **必須不變**：原有棋子與棋步保留。
- **預期 Red**：最後一手後勝方或 result 不符。
- **需求依據**：FR-006 FR-015 US1-6

#### BE-13 反斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止反斜連四判錯結果。
- **前置條件**：Fixture「空局」 由 A 起依輪次向第 7,6,6,5,1,5,5,4,1,4,2,4 欄落子，每手用新操作識別。
- **輸入**：A 送 `{"operationId":"O61","gameId":"G","turnNumber":13,"columnNumber":4}`。
- **觀測通道**：當手回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、雙方各一次 `POST /api/online/rooms/{roomId}/sync`。
- **預期輸出**：200，兩個快照均 finished，moveCount=13、result=connect_four、winnerMemberId=A、currentMemberId 與 turnNumber 為 null；首讀保存同勝方與結果。
- **必須不變**：原有棋子與棋步保留。
- **預期 Red**：最後一手後勝方或 result 不符。
- **需求依據**：FR-006 FR-015 US1-6

#### BE-14 無連四滿盤

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止無連四滿盤判錯結果。
- **前置條件**：Fixture「空局」 由 A 起依輪次向第 4,5,7,2,1,2,1,1,4,4,4,1,6,6,6,3,2,4,3,4,5,3,7,2,5,5,3,5,7,1,1,5,3,7,2,7,3,6,7,2,6 欄落子，每手用新操作識別。
- **輸入**：B 送 `{"operationId":"O61","gameId":"G","turnNumber":42,"columnNumber":6}`。
- **觀測通道**：當手回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、雙方各一次 `POST /api/online/rooms/{roomId}/sync`。
- **預期輸出**：200，兩個快照均 finished，moveCount=42、result=draw、winnerMemberId=null、currentMemberId 與 turnNumber 為 null；首讀保存同勝方與結果。
- **必須不變**：原有棋子與棋步保留。
- **預期 Red**：最後一手後勝方或 result 不符。
- **需求依據**：FR-006 FR-015 US1-6

#### BE-15 滿盤連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤連四判錯結果。
- **前置條件**：Fixture「空局」 由 A 起依輪次向第 1,1,7,6,4,4,6,5,5,5,1,4,5,3,3,1,7,6,7,1,6,5,2,6,1,2,2,4,4,5,2,4,6,7,7,2,7,2,3,3,3 欄落子，每手用新操作識別。
- **輸入**：B 送 `{"operationId":"O61","gameId":"G","turnNumber":42,"columnNumber":3}`。
- **觀測通道**：當手回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、雙方各一次 `POST /api/online/rooms/{roomId}/sync`。
- **預期輸出**：200，兩個快照均 finished，moveCount=42、result=connect_four、winnerMemberId=B、currentMemberId 與 turnNumber 為 null；首讀保存同勝方與結果。
- **必須不變**：原有棋子與棋步保留。
- **預期 Red**：最後一手後勝方或 result 不符。
- **需求依據**：FR-006 FR-015 US1-6

#### BE-16 等候房清準備再補位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止新玩家承接上輪準備。
- **前置條件**：Fixture「HTTP 雙席房」；A 送準備 O4。
- **輸入**：B 送 {"operationId":"O72"} 後原樣重送；首讀席位後 C 持原房碼加入，暱稱小美、操作 O73。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`、C 加入回應。
- **預期輸出**：離開回應為 200，重送回原 receipt 且 room=null；首次保存讀取僅 A 且未準備；C 201、兩人均未準備。
- **必須不變**：保留原房與 A 席位。
- **預期 Red**：A 仍 ready=true。
- **需求依據**：FR-007 FR-016 US1-7

#### BE-17 關房後舊房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止最後離開後舊房碼仍可入房。
- **前置條件**：Fixture「HTTP 等候房」。
- **輸入**：A 送 {"operationId":"O71"}；B 持原房碼以暱稱小華、O72 加入。
- **觀測通道**：離開及加入回應。
- **預期輸出**：離開 200；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，無既存相關結果。
- **預期 Red**：舊房碼加入成功。
- **需求依據**：FR-002 FR-007 US1-2 US1-7

#### BE-18 不同操作競爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止兩個不同操作確認同一手。
- **前置條件**：Fixture「空局」
- **輸入**：A 重疊送 `{"operationId":"O76","gameId":"G","turnNumber":1,"columnNumber":1}` 與 `{"operationId":"O77","gameId":"G","turnNumber":1,"columnNumber":2}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：只有一個 200，另一個 409；只保存勝出回應所指的一步，手數 1、輪到 B。
- **必須不變**：G 和先手不變。
- **預期 Red**：兩個不同收據都確認第一手。
- **需求依據**：FR-004 FR-005 FR-016

#### BE-19 同鍵改寫輸入

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止同一憑證重用操作鍵改變已確認席位。
- **前置條件**：Fixture「HTTP 雙席房」；原 B 的加入使用 O2。
- **輸入**：B 以同一 O2、原房碼，將暱稱由小華改為小美再次加入。
- **觀測通道**：回應及 `OnlineRoomStore.members(R)`
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：B 保持原席和小華暱稱。
- **預期 Red**：相同 O2 確認為另一個輸入。
- **需求依據**：FR-016

#### BE-20 跨房同憑證操作鍵碰撞

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止失去收據競爭的房間仍新增席位。
- **前置條件**：Fixture「HTTP 等候房」；另由 C 用暱稱小美及 O78 建立第二房，各有一個空席。
- **輸入**：B 用同一憑證及 O79 向兩個房碼並發加入，兩請求暱稱均小華。用勝出房碼原樣重送。
- **觀測通道**：兩個首回應與重送、兩房各自的 members。
- **預期輸出**：恰一個 201、另一個 409 OPERATION_CONFLICT；勝出重送 receipt 相等，B 僅在勝出房，另一房僅原席。
- **必須不變**：兩間房的原成員保留。
- **預期 Red**：失敗房亦讀到 B。
- **需求依據**：FR-002 FR-015 FR-016

#### FE-01 雙頁建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／建房、加入、準備、棋盤
- **意圖**：防止兩頁無法從同房玩到一致終局。
- **前置條件**：環境「雙頁」；A 與 B 均在模式選單。
- **輸入**：
  1. A 選「線上雙人」，在「暱稱」輸入小明，按「建立房間」。
  2. B 選「線上雙人」，填小華及 A 顯示的房碼，按「加入房間」。
  3. A、B 點「準備」，A 再點一次。
  4. 以 A 為先手，雙方依次選欄 1、2、1、2、1、2、1。
- **觀測通道**：兩頁房碼、席位、棋盤、欄位可用性、手數、回合、終局。
- **預期輸出**：
  1. A 顯示新房碼、一席與「等待朋友加入」。
  2. 兩頁房碼相同，均顯示小明與小華兩席。
  3. 兩頁顯示同一空盤、0 手、A 可落子，B 各欄停用。
  4. 每手兩盤棋色座標及手數相同，前六手只有當前席可落子；第七手欄 1 有 A 自底連四，兩頁顯示「小明獲勝」且鎖盤。
- **必須不變**：步驟 3–4 期間兩席身份及房碼保持。
- **預期 Red**：第 7 手後 B 仍可落子。
- **需求依據**：FR-001 FR-003 FR-004 FR-005 FR-006 SC-001 US1-1 US1-3 US1-4 US1-6

#### FE-02 晚到快照不回退

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤公開畫面
- **意圖**：防止晚到的同步覆蓋已確認盤面。
- **前置條件**：Fixture「雙頁空局」；取得同房空盤的同步回應但延後交付。
- **輸入**：A 落第 1 手欄 1，B 已顯示該手後才交付此前空盤回應；觀察前不接受另外的同步回應。
- **觀測通道**：B 頁棋盤、手數、回合提示及可用欄。
- **預期輸出**：交付舊回應後仍顯示 1 手、B 的「輪到你了」、第 1 欄底格為 A。
- **必須不變**：原兩席與房碼維持。
- **預期 Red**：B 回到空盤、0 手。
- **需求依據**：FR-004 US1-4

#### FE-03 異房快照無法換盤

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤公開畫面
- **意圖**：防止同一分頁套用異房快照。
- **前置條件**：Fixture「雙頁空局」及另一獨立房；另一房以同樣公開操作建房、加入並準備。
- **輸入**：A 落欄 1；B 顯示第 1 手後，交付另一房的同步快照。另一房依序確認欄 1、2、1、2 共四手並讀取快照，以回應值驗證 revision 高於本房才投遞；首讀前不再交付其他回應。
- **觀測通道**：B 頁房碼、棋盤、手數與回合。
- **預期輸出**：仍是本房、第 1 手及 B 可落子。
- **必須不變**：原身份維持。
- **預期 Red**：B 套用另一房快照。
- **需求依據**：FR-004 US1-4

#### FE-04 同機雙人可玩

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止同機雙人入口破壞原有對戰。
- **前置條件**：環境「雙頁」；A 位於首頁。
- **輸入**：點「同機雙人」，A 點第 1 欄，第二位玩家點第 2 欄。
- **觀測通道**：畫面席位及棋盤。
- **預期輸出**：兩次手動落於欄 1、2 後紅黃各佔一底格。
- **必須不變**：無，無既存相關結果。
- **預期 Red**：落子後仍空盤。
- **需求依據**：FR-017 US1-8

#### FE-05 人機對戰可玩

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止人機對戰入口破壞原有對戰。
- **前置條件**：環境「雙頁」；A 位於首頁。
- **輸入**：點「人機對戰」，A 點第 1 欄。
- **觀測通道**：畫面席位及棋盤。
- **預期輸出**：A 選第 1 欄後可見玩家棋及電腦一手合法回應。
- **必須不變**：無，無既存相關結果。
- **預期 Red**：落子後仍空盤。
- **需求依據**：FR-017 US1-8

#### FE-06 線上視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／棋盤
- **意圖**：防止線上棋盤遺失指定視覺。
- **前置條件**：Fixture「雙頁空局」。
- **輸入**：A 選第 1 欄，B 選第 2 欄。
- **觀測通道**：兩頁棋棋色、背景與樣式的公開計算值。
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C，字體族依 UI §2 的 system-ui, -apple-system, BlinkMacSystemFont, sans-serif。
- **必須不變**：雙方席位文字維持。
- **預期 Red**：紅黃棋同色。
- **需求依據**：FR-018 US1-8

#### FE-07 對手兩秒內看到落子

- **類型**：TDD Slice
- **介面／seam**：F2、B3／前景雙頁
- **意圖**：防止正常本機同步超過 2 秒。
- **前置條件**：Fixture「雙頁空局」；環境「實時計時」。
- **輸入**：A 選第 1 欄一次，以 A 成功確認第 1 手的時刻為起點。
- **觀測通道**：A 成功確認與 B 首次同時顯示第 1 手及新回合，以同一單調計時基準。
- **預期輸出**：B 底列欄 1 為 A 棋、手數 1 且 B 可落子，經過時間 ≤ 2 秒。
- **必須不變**：原席與原房碼不變。
- **預期 Red**：B 在 2 秒時仍未顯示新回合。
- **需求依據**：NFR-001 SC-002 US1-4

### US2 離線後在期限內續局

#### DB-04 Store 返回門檻保存

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`sync、savedGame、members`
- **意圖**：防止原席期限邊界續期錯誤。
- **前置條件**：Fixture「Store 一手局」。每筆重建，B 於 t=4、8、12、16、20、24、28 用 HB 同步，A 最後確認在 t=0。
- **輸入**：在 t=29.999999、30、30.000001 各以 A 憑證 HA 呼叫 `sync(R,HA,該列 Clock)`。
- **觀測通道**：Store 回傳與首次 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`。
- **預期輸出**：29.999999 列恢復 playing、A 在線時間等於該時點；30 與 30.000001 列保存 timeout、勝方 B、A lastSeenAt=t=0。
- **必須不變**：原棋步、手數和棋盤與 B 的最後在線 t=28 保持。
- **預期 Red**：t=30 仍續期或保存結果仍 in_progress。
- **需求依據**：FR-010 FR-011 FR-015 US2-3 US2-4

#### DB-05 排程的獨立逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`assessRooms(Clock)、savedGame`
- **意圖**：防止無人請求時已到期棋局未裁定。
- **前置條件**：Fixture「Store 一手局」；兩席 t=0 為最後在線，不啟動 HTTP。
- **輸入**：t=30 僅呼叫 `assessRooms(Clock)`；t=31 重做一次。
- **觀測通道**：每次呼叫後 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`。
- **預期輸出**：首次 savedGame.result=void、winner=null；第二次同一 G 同結果。
- **必須不變**：原棋步、手數和棋盤及兩席最後在線時間相同。
- **預期 Red**：首次讀仍 in_progress。
- **需求依據**：FR-010 FR-015 FR-016 US2-4

#### DB-06 逾期 A 落子且 B 在線

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止落子的同一次處理遺漏期限效果。
- **前置條件**：Fixture「Store 空局」 B 在 t=4、8、12、16、20、24、28 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `play(R,HA,O75,H75,G,1,2,t=30)`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：Store 命令未確認該操作；命令回應後第一筆 savedGame 已保存 result=timeout、winner=B。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 timeout，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-005

#### DB-07 當前 B 落子且 A 已逾期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止落子的同一次處理遺漏期限效果。
- **前置條件**：Fixture「Store 一手局」 B 在 t=4、8、12、16、20、24、28 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：B 帶本人憑證從該入口執行 `play(R,HB,O75,H75,G,2,2,t=30)`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：Store 命令未確認該操作；命令回應後第一筆 savedGame 已保存 result=timeout、winner=B。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 timeout，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-005

#### DB-08 逾期 A 落子且 B 可返回

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止落子的同一次處理遺漏期限效果。
- **前置條件**：Fixture「Store 空局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `play(R,HA,O75,H75,G,1,2,t=30)`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`；首讀之後才用 HA 呼叫 Store sync 查看暫停。
- **預期輸出**：Store 命令未確認該操作；首讀 savedGame.result=in_progress、winner=null；後續 A 同步顯示 paused，無法續期。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 in_progress，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-005

#### DB-09 暫離 B 落子且 A 已逾期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止落子的同一次處理遺漏期限效果。
- **前置條件**：Fixture「Store 一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：B 帶本人憑證從該入口執行 `play(R,HB,O75,H75,G,2,2,t=30)`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`；首讀之後才用 HA 呼叫 Store sync 查看暫停。
- **預期輸出**：Store 命令未確認該操作；首讀 savedGame.result=in_progress、winner=null；後續 A 同步顯示 paused，無法續期。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 in_progress，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-005

#### DB-10 A 落子遇兩席均逾期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止落子的同一次處理遺漏期限效果。
- **前置條件**：Fixture「Store 空局」 兩席最後在線均為 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `play(R,HA,O75,H75,G,1,2,t=30)`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：Store 命令未確認該操作；命令回應後第一筆 savedGame 已保存 result=void、winner=null。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 void，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-005

#### DB-11 逾期 A 離開且 B 在線

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止離開的同一次處理遺漏期限效果。
- **前置條件**：Fixture「Store 一手局」 B 在 t=4、8、12、16、20、24、28 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `leave(R,HA,O75,H75,Clock=t=30)`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：Store 命令未確認該操作；命令回應後第一筆 savedGame 已保存 result=timeout、winner=B。 仍在席成員 恰有 A、B。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 timeout，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4

#### DB-12 在線 B 離開且 A 已逾期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止離開的同一次處理遺漏期限效果。
- **前置條件**：Fixture「Store 一手局」 B 在 t=4、8、12、16、20、24、28 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：B 帶本人憑證從該入口執行 `leave(R,HB,O75,H75,Clock=t=30)`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：Store 回傳確認離房；命令回應後第一筆 savedGame 已保存 result=timeout、winner=B。 仍在席成員 恰有 A。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 timeout，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4

#### DB-13 逾期 A 離開且 B 可返回

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止離開的同一次處理遺漏期限效果。
- **前置條件**：Fixture「Store 一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `leave(R,HA,O75,H75,Clock=t=30)`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`；首讀之後才用 HA 呼叫 Store sync 查看暫停。
- **預期輸出**：Store 命令未確認該操作；首讀 savedGame.result=in_progress、winner=null；後續 A 同步顯示 paused，無法續期。 仍在席成員 恰有 A、B。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 in_progress，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4

#### DB-14 暫離 B 離開且 A 已逾期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止離開的同一次處理遺漏期限效果。
- **前置條件**：Fixture「Store 一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：B 帶本人憑證從該入口執行 `leave(R,HB,O75,H75,Clock=t=30)`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：Store 回傳確認離房；命令回應後第一筆 savedGame 已保存 result=resignation、winner=A。 仍在席成員 恰有 A。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 resignation，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-008

#### DB-15 A 離開遇兩席均逾期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止離開的同一次處理遺漏期限效果。
- **前置條件**：Fixture「Store 一手局」 兩席最後在線均為 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `leave(R,HA,O75,H75,Clock=t=30)`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：Store 命令未確認該操作；命令回應後第一筆 savedGame 已保存 result=void、winner=null。 仍在席成員 恰有 A、B。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 void，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4

#### DB-16 Store 逾期只讀等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync、savedGame、members`
- **意圖**：防止首次同步沒有提交對應期限裁定。
- **前置條件**：Fixture「Store 一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 呼叫 `sync(R,HA,Clock=t=30)`。期間沒有其他命令或背景程序。
- **觀測通道**：本次回傳、第一筆 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`。
- **預期輸出**：保存 result=in_progress、winner=null；回傳 paused，且不續期 A。
- **必須不變**：原棋步、手數和棋盤及 A 的最後在線 t=0 保持。
- **預期 Red**：第一次讀取發現錯誤勝方或結果。
- **需求依據**：FR-010 FR-015 US2-4

#### DB-17 Store 未逾期返回判勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync、savedGame、members`
- **意圖**：防止首次同步沒有提交對應期限裁定。
- **前置條件**：Fixture「Store 一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=31。
- **輸入**：B 呼叫 `sync(R,HB,Clock=t=31)`。期間沒有其他命令或背景程序。
- **觀測通道**：本次回傳、第一筆 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`。
- **預期輸出**：保存 result=timeout、winner=B；回傳終局，A 最後在線仍 t=0。
- **必須不變**：原棋步、手數和棋盤及 A 的最後在線 t=0 保持。
- **預期 Red**：第一次讀取發現錯誤勝方或結果。
- **需求依據**：FR-010 FR-015 US2-4

#### DB-18 Store 第二席到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync、savedGame、members`
- **意圖**：防止首次同步沒有提交對應期限裁定。
- **前置條件**：Fixture「Store 一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=40。
- **輸入**：A 呼叫 `sync(R,HA,Clock=t=40)`。期間沒有其他命令或背景程序。
- **觀測通道**：本次回傳、第一筆 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`。
- **預期輸出**：保存 result=void、winner=null；回傳終局，A 最後在線仍 t=0。
- **必須不變**：原棋步、手數和棋盤及 A 的最後在線 t=0 保持。
- **預期 Red**：第一次讀取發現錯誤勝方或結果。
- **需求依據**：FR-010 FR-015 US2-4

#### BE-21 五秒門檻暫停

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止未到五秒就暫停。
- **前置條件**：Fixture「一手局」；每筆新房，A 最後在線 t=0，B 在 t=4 秒同步。
- **輸入**：B 分別在 t=4.999999、5、5.000001 同步。
- **觀測通道**：B 的同步回應。
- **預期輸出**：狀態依序為 playing、paused、paused，A presence 依序 online、away、away。
- **必須不變**：原棋步、手數和棋盤保持。
- **預期 Red**：t=5 仍 playing。
- **需求依據**：FR-009 US2-2

#### BE-22 暫停時在線方不得落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止暫離時仍可行棋。
- **前置條件**：Fixture「一手局」；A 最後在線 t=0，B 在 t=4 同步，到 t=5。
- **輸入**：B 送 `{"operationId":"O74","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：409 GAME_PAUSED。
- **必須不變**：原棋步、手數和棋盤及已確認結果、B 的最後在線 t=4 保持。
- **預期 Red**：moves 出現第 2 手。
- **需求依據**：FR-005 FR-009 FR-010 US2-2

#### BE-23 只有同步可確認在線

- **類型**：TDD Slice
- **介面／seam**：B2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止成功落子續期。
- **前置條件**：Fixture「空局」；兩人 t=0 線上，時間到 t=4。
- **輸入**：A 送 `{"operationId":"O74","gameId":"G","turnNumber":1,"columnNumber":1}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：200 且第 1 手已保存。
- **必須不變**：兩人的最後在線仍 t=0。
- **預期 Red**：A 的最後在線成為 t=4。
- **需求依據**：FR-005 FR-010 FR-015

#### BE-24 逾期 A 落子且 B 在線

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子的同一次處理遺漏期限效果。
- **前置條件**：Fixture「空局」 B 在 t=4、8、12、16、20、24、28 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `{"operationId":"O75","gameId":"G","turnNumber":1,"columnNumber":2}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；命令回應後第一筆 savedGame 已保存 result=timeout、winner=B。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 timeout，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-005

#### BE-25 當前 B 落子且 A 已逾期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子的同一次處理遺漏期限效果。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、12、16、20、24、28 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：B 帶本人憑證從該入口執行 `{"operationId":"O75","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：HTTP 409 GAME_FINISHED；命令回應後第一筆 savedGame 已保存 result=timeout、winner=B。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 timeout，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-005

#### BE-26 逾期 A 落子且 B 可返回

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子的同一次處理遺漏期限效果。
- **前置條件**：Fixture「空局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `{"operationId":"O75","gameId":"G","turnNumber":1,"columnNumber":2}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`；首讀之後才用 A 的 `POST /api/online/rooms/{roomId}/sync` 查看暫停。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 savedGame.result=in_progress、winner=null；後續 A 同步顯示 paused，無法續期。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 in_progress，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-005

#### BE-27 暫離 B 落子且 A 已逾期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子的同一次處理遺漏期限效果。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：B 帶本人憑證從該入口執行 `{"operationId":"O75","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`；首讀之後才用 A 的 `POST /api/online/rooms/{roomId}/sync` 查看暫停。
- **預期輸出**：HTTP 409 GAME_PAUSED；首讀 savedGame.result=in_progress、winner=null；後續 A 同步顯示 paused，無法續期。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 in_progress，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-005

#### BE-28 A 落子遇兩席均逾期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子的同一次處理遺漏期限效果。
- **前置條件**：Fixture「空局」 兩席最後在線均為 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `{"operationId":"O75","gameId":"G","turnNumber":1,"columnNumber":2}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；命令回應後第一筆 savedGame 已保存 result=void、winner=null。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 void，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-005

#### BE-29 逾期 A 離開且 B 在線

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開的同一次處理遺漏期限效果。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、12、16、20、24、28 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `{"operationId":"O75"}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；命令回應後第一筆 savedGame 已保存 result=timeout、winner=B。 仍在席成員 恰有 A、B。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 timeout，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4

#### BE-30 在線 B 離開且 A 已逾期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開的同一次處理遺漏期限效果。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、12、16、20、24、28 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：B 帶本人憑證從該入口執行 `{"operationId":"O75"}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：HTTP 200；命令回應後第一筆 savedGame 已保存 result=timeout、winner=B。 仍在席成員 恰有 A。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 timeout，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4

#### BE-31 逾期 A 離開且 B 可返回

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開的同一次處理遺漏期限效果。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `{"operationId":"O75"}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`；首讀之後才用 A 的 `POST /api/online/rooms/{roomId}/sync` 查看暫停。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 savedGame.result=in_progress、winner=null；後續 A 同步顯示 paused，無法續期。 仍在席成員 恰有 A、B。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 in_progress，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4

#### BE-32 暫離 B 離開且 A 已逾期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開的同一次處理遺漏期限效果。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：B 帶本人憑證從該入口執行 `{"operationId":"O75"}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：HTTP 200；命令回應後第一筆 savedGame 已保存 result=resignation、winner=A。 仍在席成員 恰有 A。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 resignation，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-008

#### BE-33 A 離開遇兩席均逾期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開的同一次處理遺漏期限效果。
- **前置條件**：Fixture「一手局」 兩席最後在線均為 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `{"operationId":"O75"}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；命令回應後第一筆 savedGame 已保存 result=void、winner=null。 仍在席成員 恰有 A、B。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 void，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4

#### BE-34 合法離房認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止有資格成員離開卻未判對手獲勝。
- **前置條件**：Fixture「一手局」；各獨立房在 t=1 或 t=5（兩者皆暫離且仍有資格）。
- **輸入**：A 送 {"operationId":"O79"} 並重送；完成只讀後 B 查詢同步。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`、B 的同步回應。
- **預期輸出**：離開 200 且重送為同收據；savedGame 結果 resignation、勝方 B；B 快照 finished，下一手為 null。
- **必須不變**：原棋步、手數和棋盤與仍在席者最後在線時間保持。
- **預期 Red**：B 仍在等候續局。
- **需求依據**：FR-008 FR-010 FR-016 US2-1

#### BE-35 原憑證跨重啟

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟遺失原棋局。
- **前置條件**：Fixture「一手局」；A 在 t=0 確認在線。
- **輸入**：t=8 關閉原服務，以同一 MySQL 與同一時鐘啟動新服務。B 於 t=8 先同步，A 於 t=9 持原憑證同步；C 持原房碼以小美身分嘗試加入。
- **觀測通道**：重啟前保存基線及重啟後三個回應。
- **預期輸出**：A 的 200 快照 playing，房間、座位、G、先手、輪次及棋步與確認基線相符；C 409 ROOM_UNAVAILABLE。
- **必須不變**：原棋步、手數和棋盤及已確認結果保持。
- **預期 Red**：A 的原憑證進不到 G。
- **需求依據**：FR-010 FR-011 FR-015 US2-3

#### BE-36 到期原玩家僅讀等候

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已逾期原席藉同步續期。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 於 t=30 與 t=31 各送一次無 body 同步。
- **觀測通道**：各回應及 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`。
- **預期輸出**：兩次均 200、paused、A expired 且 canAct=false；B 尚在期限內，對局未確定勝方。
- **必須不變**：原棋步、手數和棋盤與 A/B 原最後在線時間保持。
- **預期 Red**：任一回應讓 A 恢復 canAct。
- **需求依據**：FR-010 FR-015 US2-4

#### BE-37 仍具資格的對手返回獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止有資格席位返回後仍卡在等待。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 於 t=30 同步並顯示等待；B 於 t=31 同步。
- **觀測通道**：兩次回應及各自首讀 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`。
- **預期輸出**：t=30 為 paused；t=31 為 finished、timeout、勝方 B，首讀已保存 B 勝。
- **必須不變**：原棋步、手數和棋盤及 A 的 t=0 保持。
- **預期 Red**：B 回來後仍無勝方。
- **需求依據**：FR-010 FR-015 US2-4

#### BE-38 雙方期限差錯開後作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止第二席逾期後仍等候。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 於 t=30 同步；此後雙方無請求直到 t=40，A 於 t=40 再同步。
- **觀測通道**：兩次回應及 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`。
- **預期輸出**：首次 paused；第二次 finished、void、winnerMemberId=null，B presence=expired。
- **必須不變**：原棋步、手數和棋盤及雙方最後在線時間保持。
- **預期 Red**：t=40 仍 paused。
- **需求依據**：FR-010 FR-015 US2-4

#### BE-39 先完成終局不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止連四終局被後續離房改判。
- **前置條件**：Fixture「空局」 由 A 起依輪次向第 1,2,1,2,1,2,1 欄落子，每手用新操作識別。
- **輸入**：A 確認連四後 B 送 {"operationId":"O91"}。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：200，B 離房後 savedGame 仍是 connect_four、勝方 A。
- **必須不變**：原棋步、手數和棋盤及終局勝方保持。
- **預期 Red**：結果變 resignation。
- **需求依據**：FR-006 FR-008 FR-016 US2-1

#### FE-08 同頁從斷線返回原局

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／落子、斷線、同頁重整
- **意圖**：防止原分頁短暫斷線後無法續同一局。
- **前置條件**：Fixture「雙頁空局」；環境「時間」。
- **輸入**：
  1. A 選第 1 欄，兩頁確認第 1 手。
  2. 只隔離 A，保持 B 同步；推進到 A 確認在線後 5 秒。
  3. 在 A 確認在線後 9 秒恢復 A 網路並重整原頁。
- **觀測通道**：雙頁房碼、座位、等待重連提示、棋盤與欄位可用性。
- **預期輸出**：
  1. 兩頁各顯示 A 底列欄 1、手數 1、B 當前可落子。
  2. B 顯示「等待重連」且停用各欄。
  3. A 原座位與原盤恢復，兩頁手數仍 1，只有 B 可落子。
- **必須不變**：步驟 1 確認的棋子在後兩步維持。
- **預期 Red**：A 重整後回入房表單，B 仍顯示等待。
- **需求依據**：FR-009 FR-010 FR-011 FR-015 US2-2 US2-3

#### FE-09 對手離房顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F3／雙頁離房
- **意圖**：防止認輸後對手介面仍可落子。
- **前置條件**：Fixture「雙頁空局」。
- **輸入**：A 點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：B 的結果提示、棋盤及欄位。
- **預期輸出**：B 顯示「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**：棋盤仍空，手數 0。
- **預期 Red**：B 仍可落子。
- **需求依據**：FR-008 US2-1

#### FE-10 逾期對手獲勝

- **類型**：TDD Slice
- **介面／seam**：F3／雙頁期限提示
- **意圖**：防止逾時後在線玩家仍只看到等待。
- **前置條件**：Fixture「雙頁空局」；環境「時間」。
- **輸入**：A 逐次同步保持在線；隔離 B，在 t=30 觀察 A。
- **觀測通道**：A 的結果提示、棋盤及欄位。
- **預期輸出**：A 顯示「小明獲勝。對手重連已逾時」，各欄停用。
- **必須不變**：棋盤仍空，手數 0。
- **預期 Red**：只顯示「等待重連」。
- **需求依據**：FR-010 US2-4

### US3 在同一房間交換訊息

#### BE-40 逾期 A 發訊息且 B 在線

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊息的同一次處理遺漏期限效果。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、12、16、20、24、28 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `{"operationId":"O75","messageText":"續局"}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`、B 的 GET 讀取訊息。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；命令回應後第一筆 savedGame 已保存 result=timeout、winner=B。 B 的 GET 清單無新增。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 timeout，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4

#### BE-41 在線 B 發訊息且 A 已逾期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊息的同一次處理遺漏期限效果。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、12、16、20、24、28 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：B 帶本人憑證從該入口執行 `{"operationId":"O75","messageText":"續局"}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`、B 的 GET 讀取訊息。
- **預期輸出**：HTTP 200；命令回應後第一筆 savedGame 已保存 result=timeout、winner=B。 B 的 GET 清單恰含 B 的一筆「續局」。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 timeout，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-012

#### BE-42 逾期 A 發訊息且 B 可返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊息的同一次處理遺漏期限效果。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `{"operationId":"O75","messageText":"續局"}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`；首讀之後才用 A 的 `POST /api/online/rooms/{roomId}/sync` 查看暫停。、B 的 GET 讀取訊息。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 savedGame.result=in_progress、winner=null；後續 A 同步顯示 paused，無法續期。 B 的 GET 清單無新增。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 in_progress，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4

#### BE-43 暫離 B 發訊息且 A 已逾期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊息的同一次處理遺漏期限效果。
- **前置條件**：Fixture「一手局」 B 在 t=4、8、10 逐次同步，之後兩席無請求；A 最後在線 t=0。 到 t=30。
- **輸入**：B 帶本人憑證從該入口執行 `{"operationId":"O75","messageText":"續局"}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`；首讀之後才用 A 的 `POST /api/online/rooms/{roomId}/sync` 查看暫停。、B 的 GET 讀取訊息。
- **預期輸出**：HTTP 200；首讀 savedGame.result=in_progress、winner=null；後續 A 同步顯示 paused，無法續期。 B 的 GET 清單恰含 B 的一筆「續局」。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 in_progress，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4 FR-012

#### BE-44 A 發訊息遇兩席均逾期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊息的同一次處理遺漏期限效果。
- **前置條件**：Fixture「一手局」 兩席最後在線均為 t=0。 到 t=30。
- **輸入**：A 帶本人憑證從該入口執行 `{"operationId":"O75","messageText":"續局"}`。
- **觀測通道**：操作回應、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`；兩席逾期列只斷言棋局保存和 HTTP 拒絕。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；命令回應後第一筆 savedGame 已保存 result=void、winner=null。
- **必須不變**：原棋步、手數和棋盤與仍在席者原在線時間相同。
- **預期 Red**：首次保存讀取的結果不符（預期 void，或原席期限被命令改寫）。
- **需求依據**：FR-010 FR-015 US2-4

#### BE-45 訊息一次保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息重送多新增一筆。
- **前置條件**：Fixture「一手局」；A、B 仍在線。
- **輸入**：A 並發送兩份 `{"operationId":"O80","messageText":"你好"}`，丟失首次回應後原樣重送。
- **觀測通道**：三個回應；A/B 的 `GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：均 200；同 receipt；兩個 GET 恰一筆小明的「你好」，暱稱、senderMemberId 和 sequenceNumber 相同。
- **必須不變**：原棋步、手數和棋盤及已確認結果、輪到 B，且雙方 t=0 最後在線保持。
- **預期 Red**：GET 有兩筆「你好」。
- **需求依據**：FR-012 FR-015 FR-016 SC-005 US3-1

#### BE-46 按碼位接受上限

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止把 100 碼位誤判超限。
- **前置條件**：Fixture「一手局」；每筆獨立房。
- **輸入**：A 使用 O81，以 messageText 為 😀 各重複 1、99、100 次分別送出。
- **觀測通道**：回應、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：每筆 200 且讀回所送的原字串，恰一筆。
- **必須不變**：原棋步、手數和棋盤及已確認結果及輪到 B 保持。
- **預期 Red**：100 個 😀 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012 FR-013

#### BE-47 純空白拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白污染歷史訊息。
- **前置條件**：Fixture「一則訊息」。
- **輸入**：B 以 O82 送 messageText 為兩個 ASCII 空格。
- **觀測通道**：回應、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：400 MESSAGE_BLANK，只保留原訊息。
- **必須不變**：原棋步、手數和棋盤及已確認結果及原序號／暱稱／內容保持。
- **預期 Red**：清單多一筆。
- **需求依據**：FR-013 US3-2

#### BE-48 101 碼位拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止101 碼位污染歷史訊息。
- **前置條件**：Fixture「一則訊息」。
- **輸入**：B 以 O82 送 messageText 為101 個「好」。
- **觀測通道**：回應、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：400 MESSAGE_TOO_LONG，只保留原訊息。
- **必須不變**：原棋步、手數和棋盤及已確認結果及原序號／暱稱／內容保持。
- **預期 Red**：清單多一筆。
- **需求依據**：FR-013 US3-2

#### BE-49 房外讀取拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證越權存取訊息。
- **前置條件**：Fixture「一則訊息」；C 已知 R 和房碼。
- **輸入**：C 使用本人憑證送 GET，無 body。
- **觀測通道**：C 的回應；B 的 `GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：403 ROOM_FORBIDDEN，C 回應不含訊息、房間或座位；B 的清單仍一筆。
- **必須不變**：原棋步、手數和棋盤及已確認結果及 B 可讀的原訊息相同。
- **預期 Red**：C 接收訊息或能新增訊息。
- **需求依據**：FR-013 FR-016 SC-005 US3-2

#### BE-50 房外寫入拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證越權存取訊息。
- **前置條件**：Fixture「一則訊息」；C 已知 R 和房碼。
- **輸入**：C 使用本人憑證送 POST，body 為 `{"operationId":"O83","messageText":"外人"}`。
- **觀測通道**：C 的回應；B 的 `GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：403 ROOM_FORBIDDEN，C 回應不含訊息、房間或座位；B 的清單仍一筆。
- **必須不變**：原棋步、手數和棋盤及已確認結果及 B 可讀的原訊息相同。
- **預期 Red**：C 接收訊息或能新增訊息。
- **需求依據**：FR-013 FR-016 SC-005 US3-2

#### BE-51 重啟保存棋局與訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟遺失已確認房間歷史。
- **前置條件**：Fixture「一則訊息」；B 以 O84 回「好」，再由 B 在 t=1 以 O85 離開使 A 勝。
- **輸入**：記錄 A 的 GET 與 savedGame 基線，在 t=8 停止服務並以同資料庫重啟；A 以原認證同步及 GET。
- **觀測通道**：重啟前後 `GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`、A 的同步回應。
- **預期輸出**：重啟後 A 原房原席、結果 resignation、勝方 A、棋步及手數 1 一致；兩條訊息依序為小明「你好」、小華「好」，序號與基線相同。
- **必須不變**：先手、最後確認棋步與結果維持。
- **預期 Red**：盤仍在但原聊天清單清空。
- **需求依據**：FR-011 FR-012 FR-015 SC-004 US3-1

#### BE-52 期限內讀回棋步及聊天

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止復原席位只讀回棋盤而遺失既有訊息。
- **前置條件**：Fixture「一則訊息」；A 最後在線 t=0，B 在 t=4、8 同步。
- **輸入**：t=8 重啟 HTTP 接原 MySQL，A 於 t=9 以原憑證送同步；再以 A 作 GET。
- **觀測通道**：A 的同步回應及 `GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`、`moves(G)`、`OnlineRoomStore.members(R)`
- **預期輸出**：200、playing、原座位及原 G，盤底欄 1 為 A、手數 1、輪到 B；訊息順序及原小明「你好」與舊序號完全一致。
- **必須不變**：原棋步與訊息保留。
- **預期 Red**：棋步恢復但 A 的清單空白。
- **需求依據**：FR-010 FR-011 FR-012 FR-015 SC-004 US3-1

#### FE-11 雙頁聊天、重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／房內聊天與原頁
- **意圖**：防止房間訊息在雙頁與重整後不同步。
- **前置條件**：Fixture「雙頁空局」；C 使用第三個獨立頁面。
- **輸入**：
  1. A 在聊天欄輸入「你好」並送出。
  2. B 在聊天欄輸入 `<b>將軍</b>` 並送出。
  3. A 重整原頁；C 以房外身份開啟同房聊天。
- **觀測通道**：A、B、C 畫面文字與聊天內容的可見元素。
- **預期輸出**：
  1. 兩原席都看到小明「你好」。
  2. 兩個清單皆依序顯示小明「你好」、小華的逐字 `<b>將軍</b>`，內容為文字且無由內容建立的粗體元素。
  3. A 同原席看到兩條原順序；C 看不到任何該房訊息，顯示「僅房內玩家可讀取或傳送訊息」。
- **必須不變**：兩原席棋盤仍空、手數 0、輪到 A。
- **預期 Red**：A 重整後訊息反序。
- **需求依據**：FR-012 FR-013 FR-014 FR-015 SC-005 US3-1 US3-2 US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁對手在 2 秒內看到已確認落子及回合 | TDD Slice | FE-07 | 單次量測可直接斷言，規格未要求分位或比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、DB-02、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-17、BE-20 |
| FR-003 | US1 | DB-02、BE-03、FE-01 |
| FR-004 | US1 | BE-04、BE-05、BE-18、FE-01、FE-02、FE-03 |
| FR-005 | US1、US2 | DB-03、BE-05、BE-06、BE-07、BE-08、BE-09、BE-10、BE-18、FE-01、DB-06、DB-07、DB-08、DB-09、DB-10、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28 |
| FR-006 | US1、US2 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、FE-01、BE-39 |
| FR-007 | US1 | BE-16、BE-17 |
| FR-008 | US2 | DB-14、BE-32、BE-34、BE-39、FE-09 |
| FR-009 | US2 | BE-21、BE-22、FE-08 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、FE-08、FE-10、BE-40、BE-41、BE-42、BE-43、BE-44、BE-52 |
| FR-011 | US2、US3 | DB-04、BE-35、FE-08、BE-51、BE-52 |
| FR-012 | US3 | BE-41、BE-43、BE-45、BE-46、BE-51、BE-52、FE-11 |
| FR-013 | US3 | BE-46、BE-47、BE-48、BE-49、BE-50、FE-11 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-11、BE-12、BE-13、BE-14、BE-15、BE-20、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-35、BE-36、BE-37、BE-38、FE-08、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-51、BE-52、FE-11 |
| FR-016 | US1、US2、US3 | DB-02、BE-01、BE-02、BE-03、BE-04、BE-05、BE-10、BE-16、BE-18、BE-19、BE-20、DB-05、BE-34、BE-39、BE-45、BE-49、BE-50 |
| FR-017 | US1 | FE-04、FE-05 |
| FR-018 | US1 | FE-06 |
| NFR-001 | US1 | FE-07 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-07 |
| SC-003 | US1 | BE-05 |
| SC-004 | US3 | BE-51、BE-52 |
| SC-005 | US3 | BE-45、BE-49、BE-50、FE-11 |

FR-017、FR-018、FR-014 的實際渲染以及 NFR-001/SC-002 由前端斷言，因 HTTP 無法觀測畫面。席位與棋步競爭、原收據、精確門檻及唯讀保存由後端驗證，因畫面等待受輪詢與排程影響。D4 只有合約 GET 和重啟可證明已保存順序。SC-004 的棋步／訊息／結果一起恢復由 US3 後端驗證。

## 風險與未涵蓋

- 摘錄只確認公開簽名、唯讀查詢與測試時鐘入口；應用接線、授權、交易及排程實際啟動尚待執行，資料庫測試也需 Docker 及依賴。
- HTTP online context 的排程及其他同步可先保存逾時；即使首讀為正確終局，仍需無競爭寫入者或寫入者證據才能歸因。固定 Clock 只控制業務時間。DB-04、DB-06～18 直接 Store 隔離只證明當前 Store 命令的儲存效果。
- 目前沒有聊天較小公開寫入 seam 或 HTTP 排程停止、先後感測、資料庫指定語句故障注入的證據；HTTP 發訊息逾時保存的寫入者與精準部分失敗當前未被證明。落子與離開的等待分支首讀可證棋局未終止、步數和期限保持；沒有可獨立唯讀取得已保存房間暫停狀態的公開入口。
- 歷史同機／人機完整規則未附可執行應用，驗基本落子及介面入口。2 秒只涵蓋本機限定條件，先手不驗機率分布。同機與人機既有策略細節沒有斷言來源。

## 整份規劃的反向檢查

以下逐項對照候選清單。將 HTTP 首次回應與第一筆唯讀保存分別取證。除明列的同步案例，首次唯讀前不呼叫 sync，不允許其他測試發起方寫入；HTTP 排程依參考 online context 仍可能獨立評估。

| 情境／最小錯誤 | 原入口與較小入口的逐項比較 | 選擇與可觀測反例 |
|---|---|---|
| 建房確認但重送另建；加入的勝方收據正確、敗方卻留下席位 | UI 與 HTTP 可驗真實原憑證及重送；registerRoom/joinRoom 保有原操作及交易，createRoom/addMember 缺收據。members 是唯讀，後續補位或離開會干擾首讀 | BE-01/02/19/20、DB-01/02；跨房敗方 members 多出 B 即失敗。FE-01 保持入房接線 |
| 兩個 ready 都應答、實際換掉 G；同手應答成功卻多寫 | ready/play 的 HTTP 與 Store 都保留角色及輸入；createGame/addMove 略過資格、收據與完整規則；OnlineRoom.play 處理記憶體規則。無逾時的固定時間及首讀 savedGame/moves 避開補作；並發只驗輸出集合 | BE-03/05/18 與 DB-02/03；G 更換、手數或棋步數重複即失敗 |
| 非法請求雖拒絕但保存錯手；末手滿盤被錯判成和局 | HTTP + Store 唯讀，拒絕後先讀保存；領域 play 可重現規則但不證明提交或 Bearer；finish 是另一入口、可另行改記憶體結果 | BE-06～15；保存棋步或結果對不上即失敗 |
| 新畫面短暫被舊版覆蓋、下一輪又修復；異房覆蓋 | F2 保持同一頁、只投遞指定公開快照；POST sync/moves 能取得快照，無法觀測畫面。首讀前不追加交付 | FE-02/03；初次 UI 比較會見到舊盤或異房 |
| 等候離開的回應成功但未釋位；合資格離開後保存錯勝方 | F1/F3/HTTP/Service.leave/Store.leave 都是相應業務入口；OnlineRoom.resign/finish 只改記憶體結果；接著加入或 sync 可能改變可見房態 | BE-16/17/34/39、FE-09；首讀 members 保護清準備，首讀 savedGame 保護認輸與既定勝負 |
| 5 秒暫停門檻差一點；正常落子偷續期 | B3 sync（HTTP、Service、Store）負責更新呼叫者；B2 play 各層只應確認棋步；OnlineRoom.away/evaluate 是計算；members 可讀而不續期 | BE-21～23、FE-08；5 秒有效狀態／原最後在線時間不符即失敗。B 觀察 A，避免 A 同步立即回線而遮住暫停 |
| A 到期同步先續期再判定，或回應正確但未保存 | F3、B3 HTTP、Service.sync、Store.sync 保留原席角色；checkIn/evaluate 沒有資料提交。背景 assessRooms 與另一席 sync 都會補判。以直接 Store、同容器且無 HTTP、同時鐘、相同前提排除其他寫入；members 和 savedGame 首讀 | DB-04/16/17/18 分別保護早於、等於、晚於門檻和三種對手狀態；HTTP BE-35～38、FE-08/10 保護實際身份、傳輸、回傳與畫面。DB-05 單獨驗 assessRooms，不能用於歸因 sync |
| 到期 A 落子拒絕卻漏保存 B 勝；B 正值其合法手而漏裁定；一方仍離線或兩方到期 | F2、B2 HTTP、Service.play、Store.play 逐角色保留原有效手；A 用空盤、B 用 A 已下一手，兩者均不先被輪次擋住。OnlineRoom.play/evaluate 只涵蓋部分效果，addMove 略過資格；同步、離開、發訊息及排程可補判 | DB-06/07 分別能讓 B 勝漏寫失敗，DB-08/09 保護等待及不續期，DB-10 保護作廢；BE-24～28 保留 HTTP 錯誤、權限與保存可見性。等待的已持久化房間狀態沒有獨立唯讀公開欄位，DB-08/09 可證未有終局、棋步與期限保持，暫停另由同步可見結果驗證 |
| 到期 A 離開應拒絕仍須裁定；B 在期限前有效離開、已到期對手不得靠認輸改勝方 | F3、B3 HTTP、Service.leave、Store.leave 維持原操作者和有效席；OnlineRoom.resign/finish/evaluate 無交易。相同計時與角色走直接 Store，第一筆唯讀避免同步、落子、發訊息或排程補寫 | DB-11/12 保護兩種 A 到期且 B 在線的勝方；DB-13/14 分別保護等待及未逾期者認輸；DB-15 保護作廢；BE-29～33 保留 HTTP 授權與可見性 |
| 到期發訊息遭拒後錯漏裁定，或合法訊息替離線席續期 | 實際寫入候選只有 POST 與 F4，F4 可能先禁用逾期席，不足以送出該請求。參考無公開 Service/Store 聊天寫入；GET 只能取證，assessRooms、sync、play、leave 能另裁定但沒有訊息效果；沒有同等可隔離入口 | BE-40～44 保留各角色與 HTTP／首讀／訊息副作用；members 可查續期，GET 可查順序。排程可能在 HTTP 前寫，無法證明聊天本身保存終局，尤其合法聊天若在已終局照樣成功。列為未涵蓋；不借用落子或離開替代 |
| 復原可明示成功但遺失棋步、席位或聊天序號 | F3、B3 HTTP、Service.sync、Store.sync；另房 join 只測越權。重啟前基線 + 同 MySQL + 原席首次回應，GET 獨立清單；sync 可能作期限裁定但不能復原不存在的棋步或訊息 | BE-35/51/52、FE-08/11；原 G、最後一手、原訊息與序號消失會失敗 |
| 聊天拒絕但新增、重試增加重複、標記進 DOM | POST/F4 是寫，GET 唯讀；原頁 reload 只能驗恢復。不得以事後再次傳送或登入掩蓋測試，固定非期限時間及其餘寫者 | BE-45～50 首讀能抓到拒絕後新增與重試重複；FE-11 保留 DOM 取證 |
| 回滾或提交先後被其他操作補正 | HTTP、有收據的 Store 命令與 assessRooms 皆比較。資料來源有 JDBC 連線入口，但沒有可信可達的精確故障點或背景作者觀測；自然收據衝突出錯可獨立證明 | BE-20 的敗方席位會揭露部分寫入；其他注入故障與背景作者不宣稱已涵蓋；同步與排程保留各自案例 |
| 對手收到落子卻未更新可操作性；同機與電腦入口壞掉 | 前景 F2/F1 公開畫面，B3 回應不代替畫面；同一單調時間避免兩頁時鐘偏差 | FE-04～07；在 2 秒內棋步與回合須一同出現，其他候選無相同觀測 |


## 核對結果

| Rule | 核對結果 |
| --- | --- |
| 1 | 12 個介面名稱及端點類型沿用 plan，每個編號僅進一組；命令來自 research §4。 |
| 2 | US1 → US2 → US3；DB 在 BE 前，FE Journey 在其同前綴其他 FE 前。重啟聊天從 US3 已驗首讀及發送開始。 |
| 3 | 以 HTTP、公開 Store、畫面和唯讀查詢為 seam；沒有採用私有 scheduler 為命令。隔離能力只採用直接 Store。 |
| 4 | 各故事一條 Journey；期限按操作者與狀態分案；首讀依反查及各案觀測通道，無法獨立取證的暫停與聊天歸因列入風險。 |
| 5 | 需求語意依 OpenAPI info 和 endpoints、DBML、UI 與 FR 核對。FR-005 的落子不改結果以 FR-010 到期裁定例外處理；只有 sync 續期；等於門檻即生效；錯誤碼取自路由宣告。 |
| 6 | 18 FR、1 NFR、5 SC 及 US1 八項、US2 四項、US3 三項驗收情境皆引用；另列單組及不足。 |
| 7 | 依具名 Fixture 或環境起跑；場景時鐘採 2026-12-13 UTC，MySQL 隔離；棋譜驗算至首次連四。 |
| 8 | 案例僅描述公開請求、參數、回應、畫面和環境結果，不寫測試程式碼。 |
