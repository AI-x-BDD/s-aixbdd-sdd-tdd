# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`「系統介面盤點」、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。路徑皆相對 `specs/001-connect-four-online/`。
- **不納入**：
  - 不提供對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史清單。這些均列於 spec.md 的 Out of Scope。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 自空庫建房、入房、開局與第一手 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已驗證的一手對局與席位 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用一手對局、原身分重整與期限控制 |

- 三項的依賴順序與優先序一致。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1、O5 及 §4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3.3 O2、§4 與 §5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4 與 §5 | US2、US3 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§4 與 §5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml → createRoom、joinRoom、markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml → playMove | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml → syncRoom、leaveRoom；plan.md → 定時評估 | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml → sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml → d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml → d2_game | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml → d3_presence | US1、US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml → d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test；公開 Store、真 HTTP 與 MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 雙頁；補充 Node 狀態測試 | `npm --prefix connect-four/frontend run test:e2e`；`npm --prefix connect-four/frontend test` |

測試命令與隔離方式取 research.md §4、techstack.md 與 plan.md Source Code。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| 介面 | seam | 最早可用 | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| D1 | 公開 Store registerRoom、joinRoom、ready、leave、members | US1 DB-01 後各依首用 | 查席位、重播、準備與有效身分 | Bearer 傳輸及畫面 |
| D2 | 公開 Store play、moves、savedGame、assessRooms | US1 DB-02 後各依首用 | 棋步、終局與真正保存；獨立評估可歸因 | HTTP 授權與排程接線 |
| D3 | 公開 Store sync、members、assessRooms | US2 DB 案例依首用；members 已於 US1 DB-01 | 期限前後、提交、最後在線；members 不會續期 | 排程是否啟用、前端提示 |
| D4、B4 | HTTP POST/GET messages，連真 MySQL | US3 首個 BE | 排序、保存、隔離與內容限制 | 聊天命令本身何時完成獨立裁定需排程控制；研究無直接訊息存取宣告 |
| B1 | HTTP POST rooms、join、ready | US1 各首個 BE | 房碼、Bearer、雙席準備與收據 | UI 回饋 |
| B2 | HTTP POST moves | US1 首個合法落子及拒絕案例 | 棋形、錯誤碼、重播與房間狀態 | 單靠拒絕回應不能確認保存與寫入者 |
| B3 | HTTP POST sync、leave | US1 對應首個 BE | 真實 Bearer、恢復、認輸及 HTTP 拒絕 | sync 會寫入；與排程競爭時不能以終局證明命令歸因 |
| F1 | O1 入房等候、O5 模式入口 | US1 FE-01 起依首用 | 建房、加入、準備及模式仍可進入 | 同時搶席的交易 |
| F2 | O2 畫面落子及狀態更新 | US1 FE-01 起 | 畫面、回合、舊回應與實際雙頁時限 | 服務內部交易與全分支棋形 |
| F3 | O3 離房、暫離、重整 | US2 Acceptance Journey | 原頁身分、等待、終局 | 首次保存時點 |
| F4 | O4 聊天傳送與顯示 | US3 Acceptance Journey | 純文字、提示、順序與房外隔離 | 私有資料及排程實際先後 |

研究 §3 的公開 Store 資料路徑直接用於 D1～D3。D4 無具名公開資料存取方法，沿用 B4 HTTP 並以同一資料庫重啟驗證 D4。B3 同步不是唯讀。領域與 Service 宣告未提供應用接線或獨立交易的參考環境。

## 測試資料與環境

### 環境

- **資料庫**：每案使用獨立、完成 Flyway 遷移的 MySQL 8.4 InnoDB 容器資料庫；重啟案例在同案保留同一資料庫，跨案例重新建立。依 research.md §3～4。
- **獨立資料庫邊界**：僅建立 OnlineRoomStore 與隔離資料庫連線，不啟動 HTTP、背景排程或瀏覽器。命令結束後由另一連線先唯讀，不用同步替代。獨立建構與唯讀依 research.md §3。資料固定房識別為 11111111-1111-4111-8111-111111111111，Store 測試會員識別分別以同 UUID 尾碼 112、113。Store 小明、小華的測試 tokenHash 各為 32 個 01 與 02 十六進位位元組，請求摘要採操作 ID 尾碼數字對應的 32 位元組值，重送時保持原摘要。
- **HTTP 時間控制**：參考 research.md §3～4 使用隔離服務、可控 Clock 與真資料庫。除各案例指明外沒有瀏覽器輪詢。HTTP 環境啟動時可能帶排程，固定 Clock 只能控制期限生效，無法排除排程；各測試應保留獨立資料邊界與 HTTP 的不同證明範圍。
- **時間**：T0 為 2026-12-13T00:00:00Z；指定 T+ 秒數沿用同一個 UTC 時軸，微秒精度。未指定推進的案例在 T0 進行。
- **先手**：通常固定抽選小明，指定反例分支時固定小華。適用於真應用與 Store 的首手來源。
- **瀏覽器**：本機 Chromium，不同人使用獨立瀏覽器情境；測試用 8194／5194；使用真正後端，套用 research.md §2、§4。各案重置瀏覽器狀態。NFR 兩頁均前景且無額外延遲，從成功確認起用同一單調時軸計時。
- **識別**：HTTP 房識別、房碼、會員識別、棋局識別、分頁 Bearer 取各自實際建立或取得的值。文中 body 裡的「房碼」「棋局識別」需用該案的值代入，UUID 操作識別使用列出的具體值。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席房 | 小明是唯一有效席位 | 在「獨立資料庫邊界」以 DB-01 的 registerRoom 參數登記同一測試房。 | US1 DB-01 之後 |
| Store 一手對局 | 小明先下欄 1，輪到小華，兩席最後確認時間 T0 | Store 單席房；T0 用 `joinRoom("K7M4PX", 小華測試會員識別, "小華", 小華雜湊, 00000000-0000-4000-8000-000000000002, 加入摘要, T0)`。以兩人各自雜湊、操作 ID 00000000-0000-4000-8000-000000000003 和 00000000-0000-4000-8000-000000000004、各自準備摘要呼叫 `ready(房識別, 雜湊, 操作 ID, 摘要, T0, 小明先手)`。取保存棋局識別，由小明以 `play(房識別, 小明雜湊, 00000000-0000-4000-8000-000000000006, 該落子摘要, 棋局識別, 1, 1, 固定當前時間)` 下第 1 手。 | US1 DB-02 之後 |
| HTTP 單席房 | 小明以分頁憑證取得房間與唯一席 | 小明以 Bearer 送 `POST /api/online/rooms`，`{"operationId": "00000000-0000-4000-8000-000000000101", "nickname": "小明"}`。 | US1 BE-01 之後 |
| HTTP 雙席等候房 | 小明、小華皆未準備 | HTTP 單席房；小華以自己的 Bearer 送 `POST /api/online/rooms/join`，`{"operationId": "00000000-0000-4000-8000-000000000102", "code": "房碼", "nickname": "小華"}`。 | US1 BE-03 之後 |
| HTTP 小明已準備 | 小明準備、小華未準備 | HTTP 雙席等候房；小明送 `POST /api/online/rooms/{roomId}/ready`，`{"operationId": "00000000-0000-4000-8000-000000000103"}`。 | US1 BE-06 之後 |
| HTTP 空盤對局 | 小明先手，兩席最後確認時間 T0 | HTTP 小明已準備；小華送 `POST /api/online/rooms/{roomId}/ready`，`{"operationId": "00000000-0000-4000-8000-000000000104"}`。 | US1 BE-07 之後 |
| HTTP 一手對局 | 第 1 手欄 1 底格紅棋，小華輪次；雙方 T0 | HTTP 空盤對局；T0 小明送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId": "00000000-0000-4000-8000-000000000105", "gameId": "棋局識別", "turnNumber": 1, "columnNumber": 1}`。 | US1 BE-10 之後 |
| HTTP 七手終局 | 小明直連四勝出 | HTTP 空盤對局；由小明先手交替行棋，第 n 手送 `POST /api/online/rooms/{roomId}/moves`，body 包含棋局識別、turnNumber=n、指定 columnNumber，operationId 最後 12 碼為 300+n 的十進位數字補零，其餘維持 `00000000-0000-4000-8000-`。欄序 1, 2, 1, 2, 1, 2, 1。 | US1 BE-17 之後 |
| 瀏覽器雙席開局 | 獨立頁小明紅、小華黃，小明先手 | 同一真服務，讓小明由「線上雙人」輸入暱稱「小明」按「建立房間」，小華輸入「小華」和取得的房碼後按「加入房間」，兩位各按「準備」。 | US1 FE-01 之後 |
| 一手兩則訊息 | 原棋盤一手，序號 1 小明、2 小華 | HTTP 一手對局；T0 小明送 `POST /api/online/rooms/{roomId}/messages` `{"operationId": "00000000-0000-4000-8000-000000000401", "messageText": "好棋"}`；收到確認後小華送 `POST /api/online/rooms/{roomId}/messages` `{"operationId": "00000000-0000-4000-8000-000000000402", "messageText": "<b>將軍</b>"}`。 | US3 BE-33 之後 |

**驗算**：第 1 欄與第 2 欄交替，七手後第 1 欄底部四格紅，第 2 欄底部三格黃。棋形欄序按重力逐手核對，兩個滿盤欄序皆為各欄 6 顆，連四滿盤樣本第 42 手才成線。B 於 T+24 確認時，確切期限為 T+54。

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

- 「欄位=值」只對列出的欄位做型別和值相等比較。null 是空值；非空為非空字串或物件。保留值及身分以同案先前讀值為基準。
- 「恰好」「唯一」「僅」要求完整項目集合及數量，寫明順序時同時逐項比對。棋步 (n,c) 分別為手數與欄號，棋盤完整維度為 6 × 7 陣列。
- 「含」「不含」檢查列出內容是否出現在畫面或完整回應。訊息原字串比對 Unicode 碼位順序，不當成 HTML 解析。
- 「2 秒內」在確認成功事件與對手首次同時呈現該手及新回合間以單調時鐘量測，差值須 ≤ 2.000 秒。停用以欄控制不可觸發送出判定。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證

#### DB-01 存入第一席後跨連線讀回

- **類型**：TDD Slice
- **介面／seam**：D1／registerRoom、members
- **意圖**：防止建房回傳成功卻未保存席位
- **前置條件**：環境「獨立資料庫邊界」；環境「時間」。
- **輸入**：`registerRoom(測試房識別, "K7M4PX", 小明測試會員識別, "小明", 小明雜湊, 00000000-0000-4000-8000-000000000001, 建房摘要, T0)`。
- **觀測通道**：Admission；另開連線首讀 `OnlineRoomStore.members(房識別)`。
- **預期輸出**：Admission 指向測試房與小明；讀回唯一有效席小明，暱稱小明、準備為 false，最後在線 T0。
- **必須不變**：無，輸入前沒有這項資料。
- **預期 Red**：已回傳 Admission，但重新讀取的有效席位為空。
- **需求依據**：FR-001、FR-015

#### DB-02 已確認棋步可從新連線重建

- **類型**：TDD Slice
- **介面／seam**：D1、D2／joinRoom、ready、play、savedGame、moves
- **意圖**：防止成功落子只寫入目前回傳的盤面
- **前置條件**：Fixture「Store 單席房」；環境「獨立資料庫邊界」。
- **輸入**：小華以自己的雜湊加入 K7M4PX，操作 ID 00000000-0000-4000-8000-000000000002。小明、小華各準備，操作 ID 尾碼分別 003、004，首手固定小明。以同棋局識別在 T0 由小明下第 1 手欄 1、由小華下第 2 手欄 2，使用各自雜湊、相應摘要及操作 ID 尾碼 006、005。
- **觀測通道**：每次回傳與 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.moves(棋局識別)`；第 1 手後及第 2 手後立即各讀一次。
- **預期輸出**：讀回同一棋局，小明先手。第 1 手是 (1,1)，第 2 手後按序為 (1,1)、(2,2)，結果 in_progress，勝方空。
- **必須不變**：小明第一手仍在最底列第 1 欄。
- **預期 Red**：第 2 手回報成功，但保存仍只有第一手。
- **需求依據**：FR-003、FR-005、FR-015

#### BE-01 小明建房取得房碼

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止合法建房未分配席位
- **前置條件**：環境「資料庫」；環境「時間」。
- **輸入**：小明送 `{"operationId": "00000000-0000-4000-8000-000000000101", "nickname": "小明"}`，帶自己的分頁 Bearer。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.members(房識別)`。
- **預期輸出**：201，room.code 非空；room.status=waiting；唯一有效席之 id 等於 room.youMemberId，暱稱小明。
- **必須不變**：無，輸入前沒有這項資料。
- **預期 Red**：201 但沒有有效席位。
- **需求依據**：FR-001、US1-1

#### BE-02 建房遺失回應後重播原結果

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms`
- **意圖**：防止重送建房產生另一間房
- **前置條件**：Fixture「HTTP 單席房」；首個 201 的收據已記錄。
- **輸入**：以相同 Bearer 重送 `{"operationId": "00000000-0000-4000-8000-000000000101", "nickname": "小明"}`。
- **觀測通道**：兩次回應。
- **預期輸出**：201；receipt 與初次相同，room.id、room.code 與 room.youMemberId 等於首次結果。
- **必須不變**：同一小明席位身分。
- **預期 Red**：相同命令收到另一 room.id。
- **需求依據**：FR-016

#### BE-03 房碼加入獲得第二席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止合法加入無法進入邀請房
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小華送 `{"operationId": "00000000-0000-4000-8000-000000000102", "code": "房碼", "nickname": "小華"}`，房碼取自建立回應。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.members(房識別)`。
- **預期輸出**：201，room.id 為小明的房；room.youMemberId 為新席，兩個席位分別是小明和小華。
- **必須不變**：小明的席位身分及暱稱。
- **預期 Red**：201 卻取得另一房或覆蓋小明席位。
- **需求依據**：FR-001、FR-002、US1-1

#### BE-04 爭用最後一席只成功一次

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止同時加入突破兩個座位
- **前置條件**：Fixture「HTTP 單席房」；小美與小傑為各自的新 Bearer。
- **輸入**：並送 `{"operationId": "00000000-0000-4000-8000-000000000110", "code": "房碼", "nickname": "小美"}` 與 `{"operationId": "00000000-0000-4000-8000-000000000111", "code": "房碼", "nickname": "小傑"}`；加入完成後，勝方以同 Bearer、同 body 重送一次。
- **觀測通道**：兩次競爭回應、一次重播回應；`OnlineRoomStore.members(房識別)`在重播前及重播後各讀一次。
- **預期輸出**：競爭恰好一個 201 與一個 409 ROOM_FULL；兩次成員讀取均只有小明及 201 所指新席。第三次回原 201 和相同 receipt。
- **必須不變**：小明席位。
- **預期 Red**：兩競爭請求皆為 201 或第三次改配別席。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-05 未知房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止不存在的房碼可加入
- **前置條件**：環境「資料庫」；環境「時間」。
- **輸入**：小美送 `{"operationId": "00000000-0000-4000-8000-000000000112", "code": "NO0000", "nickname": "小美"}`。
- **觀測通道**：HTTP 回應。
- **預期輸出**：404，code=ROOM_NOT_FOUND，message 有可理解的提示。
- **必須不變**：無，輸入前沒有這項資料。
- **預期 Red**：201 並分配席位。
- **需求依據**：FR-002、US1-2

#### BE-06 一席準備後保持等候

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止一位玩家準備就開局
- **前置條件**：Fixture「HTTP 雙席等候房」
- **輸入**：小明送 `{"operationId": "00000000-0000-4000-8000-000000000103"}`。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(房識別)`。
- **預期輸出**：200，room.status=waiting，小明 ready=true，小華 ready=false，room.game=null；無保存棋局。
- **必須不變**：兩席身分不變。
- **預期 Red**：room.status=playing。
- **需求依據**：FR-003、US1-3

#### BE-07 兩席準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止第二席重送準備建立第二局
- **前置條件**：Fixture「HTTP 小明已準備」
- **輸入**：小華並送兩個相同 `{"operationId": "00000000-0000-4000-8000-000000000104"}`；另一組全新房將抽籤固定為小華，重做相同步驟。
- **觀測通道**：兩份回應及`OnlineRoomStore.savedGame(房識別)`。
- **預期輸出**：兩回應 200，receipt 相同，room.game.id 等於保存識別；42 格全空，moveCount=0。第一組先手小明，第二組先手小華。
- **必須不變**：小明與小華席位及各自暱稱。
- **預期 Red**：兩次準備回不同棋局識別。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-08 離開等候房釋位並清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止釋出一席後留下的玩家仍為準備
- **前置條件**：Fixture「HTTP 小明已準備」
- **輸入**：小華送 `{"operationId": "00000000-0000-4000-8000-000000000115"}`；首讀成員後，小美以 `{"operationId": "00000000-0000-4000-8000-000000000116", "code": "房碼", "nickname": "小美"}` 加入。
- **觀測通道**：離開與加入回應；第一次讀取 `OnlineRoomStore.members(房識別)`。
- **預期輸出**：離開 200；加入前只剩小明且 ready=false；加入 201 並分配空位，任何席尚未準備。
- **必須不變**：同一間房和小明身分。
- **預期 Red**：小美加入前直接讀到小明仍 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-09 最後一人離開後房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止已關房碼仍能分配席位
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小明送 `{"operationId": "00000000-0000-4000-8000-000000000117"}` 離房；小美以 `{"operationId": "00000000-0000-4000-8000-000000000118", "code": "房碼", "nickname": "小美"}` 加入。
- **觀測通道**：離開、加入回應；`OnlineRoomStore.members(房識別)`。
- **預期輸出**：離開 200，成員已空；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，最後一席本應移除。
- **預期 Red**：同一房碼成功供小美加入。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-10 正確手數的落子遵守重力並換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法落子沒有形成正確的下一手狀態
- **前置條件**：Fixture「HTTP 空盤對局」
- **輸入**：小明送 `{"operationId": "00000000-0000-4000-8000-000000000105", "gameId": "棋局識別", "turnNumber": 1, "columnNumber": 1}`。
- **觀測通道**：回應及`OnlineRoomStore.moves(棋局識別)`。
- **預期輸出**：200。receipt.move 為第 1 手、欄 1、列 1、紅棋；room.game.board 最底列第一格紅，moveCount=1；下一手 2，currentMemberId 為小華；保存棋步 (1,1)。
- **必須不變**：同棋局與同先手，結果 in_progress。
- **預期 Red**：第一手顯示在頂列或回合仍屬小明。
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-11 同一手並送及補送只落一次

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重送行棋追加第二顆棋
- **前置條件**：Fixture「HTTP 空盤對局」
- **輸入**：小明並送兩份 `{"operationId": "00000000-0000-4000-8000-000000000105", "gameId": "棋局識別", "turnNumber": 1, "columnNumber": 1}`；收齊後先讀保存棋步，再以小明原 Bearer 重送一次。
- **觀測通道**：三次 HTTP 回應及並送後、補送後的`OnlineRoomStore.savedGame(房識別)`。
- **預期輸出**：三次均 200；同 operationId 同 receipt；兩次保存均只有 (1,1)；room.game.moveCount=1，currentMemberId 小華。
- **必須不變**：原先手與兩席身分。
- **預期 Red**：保存有兩手，或重送回不同 receipt。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-12 同一操作 ID 改輸入被拒

- **類型**：TDD Slice
- **介面／seam**：B2、D1／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重播 ID 用於另一個落點
- **前置條件**：Fixture「HTTP 一手對局」
- **輸入**：小明以原操作 ID 改送欄 2：`{"operationId": "00000000-0000-4000-8000-000000000105", "gameId": "棋局識別", "turnNumber": 1, "columnNumber": 2}`。
- **觀測通道**：HTTP 回應及`OnlineRoomStore.savedGame(房識別)`。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：保存僅 (1,1)，同棋局及結果。
- **預期 Red**：回 200 並將原落點替換成欄 2。
- **需求依據**：FR-016

#### BE-13 錯誤玩家拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤玩家請求落下一顆棋
- **前置條件**：Fixture「HTTP 空盤對局」
- **輸入**：小華 送 `{"operationId": "00000000-0000-4000-8000-000000000120", "gameId": "棋局識別", "turnNumber": 1, "columnNumber": 2}`。
- **觀測通道**：回應；立即用`OnlineRoomStore.savedGame(房識別)`讀棋步及結果。
- **預期輸出**：409，code=WRONG_TURN。
- **必須不變**：空盤，結果 in_progress 且無勝方。
- **預期 Red**：回 200，保存棋步較輸入前多一手。
- **需求依據**：FR-005、US1-5

#### BE-14 錯誤手數拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤手數請求落下一顆棋
- **前置條件**：Fixture「HTTP 一手對局」
- **輸入**：小華 送 `{"operationId": "00000000-0000-4000-8000-000000000121", "gameId": "棋局識別", "turnNumber": 1, "columnNumber": 2}`。
- **觀測通道**：回應；立即用`OnlineRoomStore.savedGame(房識別)`讀棋步及結果。
- **預期輸出**：409，code=STALE_TURN。
- **必須不變**：僅 (1,1)，結果 in_progress 且無勝方。
- **預期 Red**：回 200，保存棋步較輸入前多一手。
- **需求依據**：FR-005、US1-5

#### BE-15 欄滿拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止欄滿請求落下一顆棋
- **前置條件**：Fixture「HTTP 空盤對局」；雙方依次將第 1～6 手送欄 3。
- **輸入**：小明 送 `{"operationId": "00000000-0000-4000-8000-000000000122", "gameId": "棋局識別", "turnNumber": 7, "columnNumber": 3}`。
- **觀測通道**：回應；立即用`OnlineRoomStore.savedGame(房識別)`讀棋步及結果。
- **預期輸出**：409，code=COLUMN_FULL。
- **必須不變**：欄 3 恰好六手，結果 in_progress 且無勝方。
- **預期 Red**：回 200，保存棋步較輸入前多一手。
- **需求依據**：FR-005、US1-5

#### BE-16 欄位越界拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止欄位越界請求落下一顆棋
- **前置條件**：Fixture「HTTP 空盤對局」
- **輸入**：小明 送 `{"operationId": "00000000-0000-4000-8000-000000000123", "gameId": "棋局識別", "turnNumber": 1, "columnNumber": 8}`。
- **觀測通道**：回應；立即用`OnlineRoomStore.savedGame(房識別)`讀棋步及結果。
- **預期輸出**：400，code=INVALID_COLUMN。
- **必須不變**：空盤，結果 in_progress 且無勝方。
- **預期 Red**：回 200，保存棋步較輸入前多一手。
- **需求依據**：FR-005、US1-5

#### BE-17 直連四完成終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手被裁成錯誤結果
- **前置條件**：Fixture「HTTP 空盤對局」；由小明先手交替行棋，第 n 手送 `POST /api/online/rooms/{roomId}/moves`，body 包含棋局識別、turnNumber=n、指定 columnNumber，operationId 最後 12 碼為 300+n 的十進位數字補零，其餘維持 `00000000-0000-4000-8000-`。欄序 1, 2, 1, 2, 1, 2。
- **輸入**：小明 送 `{"operationId": "00000000-0000-4000-8000-000000000307", "gameId": "棋局識別", "turnNumber": 7, "columnNumber": 1}`。
- **觀測通道**：末手回應及`OnlineRoomStore.savedGame(房識別)`，之後由原兩席各同步一次核對呈現資料。
- **預期輸出**：200，room.status=finished，result=connect_four，勝方為小明會員識別，保存共 7 手。兩席同步皆得到同結果、canAct=false。
- **必須不變**：末手前已確認的所有棋步。
- **預期 Red**：末手回應與保存仍為 in_progress，或被裁為另一個結果。
- **需求依據**：FR-006、US1-6

#### BE-18 橫連四完成終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手被裁成錯誤結果
- **前置條件**：Fixture「HTTP 空盤對局」；由小明先手交替行棋，第 n 手送 `POST /api/online/rooms/{roomId}/moves`，body 包含棋局識別、turnNumber=n、指定 columnNumber，operationId 最後 12 碼為 300+n 的十進位數字補零，其餘維持 `00000000-0000-4000-8000-`。欄序 4, 1, 3, 7, 5, 4。
- **輸入**：小明 送 `{"operationId": "00000000-0000-4000-8000-000000000307", "gameId": "棋局識別", "turnNumber": 7, "columnNumber": 2}`。
- **觀測通道**：末手回應及`OnlineRoomStore.savedGame(房識別)`，之後由原兩席各同步一次核對呈現資料。
- **預期輸出**：200，room.status=finished，result=connect_four，勝方為小明會員識別，保存共 7 手。兩席同步皆得到同結果、canAct=false。
- **必須不變**：末手前已確認的所有棋步。
- **預期 Red**：末手回應與保存仍為 in_progress，或被裁為另一個結果。
- **需求依據**：FR-006、US1-6

#### BE-19 右上斜連四完成終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手被裁成錯誤結果
- **前置條件**：Fixture「HTTP 空盤對局」；由小明先手交替行棋，第 n 手送 `POST /api/online/rooms/{roomId}/moves`，body 包含棋局識別、turnNumber=n、指定 columnNumber，operationId 最後 12 碼為 300+n 的十進位數字補零，其餘維持 `00000000-0000-4000-8000-`。欄序 2, 1, 3, 2, 2, 3, 2, 4, 4, 3, 4。
- **輸入**：小華 送 `{"operationId": "00000000-0000-4000-8000-000000000312", "gameId": "棋局識別", "turnNumber": 12, "columnNumber": 4}`。
- **觀測通道**：末手回應及`OnlineRoomStore.savedGame(房識別)`，之後由原兩席各同步一次核對呈現資料。
- **預期輸出**：200，room.status=finished，result=connect_four，勝方為小華會員識別，保存共 12 手。兩席同步皆得到同結果、canAct=false。
- **必須不變**：末手前已確認的所有棋步。
- **預期 Red**：末手回應與保存仍為 in_progress，或被裁為另一個結果。
- **需求依據**：FR-006、US1-6

#### BE-20 右下斜連四完成終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手被裁成錯誤結果
- **前置條件**：Fixture「HTTP 空盤對局」；由小明先手交替行棋，第 n 手送 `POST /api/online/rooms/{roomId}/moves`，body 包含棋局識別、turnNumber=n、指定 columnNumber，operationId 最後 12 碼為 300+n 的十進位數字補零，其餘維持 `00000000-0000-4000-8000-`。欄序 4, 1, 2, 2, 2, 1, 6, 3, 3, 1。
- **輸入**：小明 送 `{"operationId": "00000000-0000-4000-8000-000000000311", "gameId": "棋局識別", "turnNumber": 11, "columnNumber": 1}`。
- **觀測通道**：末手回應及`OnlineRoomStore.savedGame(房識別)`，之後由原兩席各同步一次核對呈現資料。
- **預期輸出**：200，room.status=finished，result=connect_four，勝方為小明會員識別，保存共 11 手。兩席同步皆得到同結果、canAct=false。
- **必須不變**：末手前已確認的所有棋步。
- **預期 Red**：末手回應與保存仍為 in_progress，或被裁為另一個結果。
- **需求依據**：FR-006、US1-6

#### BE-21 滿盤和局完成終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手被裁成錯誤結果
- **前置條件**：Fixture「HTTP 空盤對局」；由小明先手交替行棋，第 n 手送 `POST /api/online/rooms/{roomId}/moves`，body 包含棋局識別、turnNumber=n、指定 columnNumber，operationId 最後 12 碼為 300+n 的十進位數字補零，其餘維持 `00000000-0000-4000-8000-`。欄序 5, 3, 6, 1, 2, 3, 3, 5, 6, 7, 6, 5, 5, 6, 1, 7, 4, 2, 1, 6, 3, 2, 5, 1, 5, 2, 7, 3, 2, 3, 4, 4, 2, 7, 7, 6, 4, 7, 1, 4, 1。
- **輸入**：小華 送 `{"operationId": "00000000-0000-4000-8000-000000000342", "gameId": "棋局識別", "turnNumber": 42, "columnNumber": 4}`。
- **觀測通道**：末手回應及`OnlineRoomStore.savedGame(房識別)`，之後由原兩席各同步一次核對呈現資料。
- **預期輸出**：200，room.status=finished，result=draw，勝方為null，保存共 42 手。兩席同步皆得到同結果、canAct=false。
- **必須不變**：末手前已確認的所有棋步。
- **預期 Red**：末手回應與保存仍為 in_progress，或被裁為另一個結果。
- **需求依據**：FR-006、US1-6

#### BE-22 滿盤末手連四完成終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手被裁成錯誤結果
- **前置條件**：Fixture「HTTP 空盤對局」；由小明先手交替行棋，第 n 手送 `POST /api/online/rooms/{roomId}/moves`，body 包含棋局識別、turnNumber=n、指定 columnNumber，operationId 最後 12 碼為 300+n 的十進位數字補零，其餘維持 `00000000-0000-4000-8000-`。欄序 2, 3, 4, 1, 3, 4, 1, 6, 7, 6, 6, 5, 2, 1, 4, 2, 6, 7, 2, 3, 5, 2, 1, 4, 5, 5, 4, 1, 6, 7, 3, 3, 3, 7, 1, 5, 7, 5, 7, 2, 4。
- **輸入**：小華 送 `{"operationId": "00000000-0000-4000-8000-000000000342", "gameId": "棋局識別", "turnNumber": 42, "columnNumber": 6}`。
- **觀測通道**：末手回應及`OnlineRoomStore.savedGame(房識別)`，之後由原兩席各同步一次核對呈現資料。
- **預期輸出**：200，room.status=finished，result=connect_four，勝方為小華會員識別，保存共 42 手。兩席同步皆得到同結果、canAct=false。
- **必須不變**：末手前已確認的所有棋步。
- **預期 Red**：末手回應與保存仍為 in_progress，或被裁為另一個結果。
- **需求依據**：FR-006、US1-6

#### BE-23 終局後合法格式落子也被拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後新增棋步
- **前置條件**：Fixture「HTTP 七手終局」
- **輸入**：小華送 `{"operationId": "00000000-0000-4000-8000-000000000150", "gameId": "棋局識別", "turnNumber": 8, "columnNumber": 2}`。
- **觀測通道**：HTTP 回應及`OnlineRoomStore.savedGame(房識別)`。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：保存共 7 手，connect_four、勝方小明。
- **預期 Red**：第 8 手進入保存棋步。
- **需求依據**：FR-005、FR-006、US1-5

#### BE-24 同房兩席同步已確認棋步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止對手同步看不到已確認棋步
- **前置條件**：Fixture「HTTP 一手對局」
- **輸入**：小華以原 Bearer 同步空 body。
- **觀測通道**：同步回應。
- **預期輸出**：200，room id 與棋局 id 取原值，moveCount=1，末手第 1 欄底列紅棋，currentMemberId 為小華，canAct=true。
- **必須不變**：已確認棋步與先手。
- **預期 Red**：舊空盤或仍輪到小明。
- **需求依據**：FR-004、US1-4

#### FE-01 雙頁建房、準備及七手連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／O1、O2
- **意圖**：防止雙方無法完成同一場七手對戰
- **前置條件**：環境「瀏覽器」；環境「先手」為小明。
- **輸入**：
  1. 小明從「線上雙人」輸入「小明」並按「建立房間」。
  2. 小華從另一頁「線上雙人」輸入「小華」與小明房碼，按「加入房間」。
  3. 兩位各按「準備」。
  4. 第 1 手由小明選第 1 欄。
  5. 第 2 手由小華選第 2 欄。
  6. 第 3 手由小明選第 1 欄。
  7. 第 4 手由小華選第 2 欄。
  8. 第 5 手由小明選第 1 欄。
  9. 第 6 手由小華選第 2 欄。
  10. 第 7 手由小明選第 1 欄。
- **觀測通道**：獨立兩頁的房碼、席位、棋盤、回合及終局；兩頁的單調時間軸。
- **預期輸出**：
  1. 小明可見非空房碼與「等待朋友加入」。
  2. 兩頁房碼相同，看到小明及小華，席位相異。
  3. 兩頁僅同一局空盤，且小明看見「輪到你了」。
  4. 兩頁顯示 1 手與相同盤面；落子確認起 2 秒內，對手看到該手及新回合，小華畫面顯示「輪到你了」。
  5. 兩頁顯示 2 手與相同盤面；落子確認起 2 秒內，對手看到該手及新回合，小明畫面顯示「輪到你了」。
  6. 兩頁顯示 3 手與相同盤面；落子確認起 2 秒內，對手看到該手及新回合，小華畫面顯示「輪到你了」。
  7. 兩頁顯示 4 手與相同盤面；落子確認起 2 秒內，對手看到該手及新回合，小明畫面顯示「輪到你了」。
  8. 兩頁顯示 5 手與相同盤面；落子確認起 2 秒內，對手看到該手及新回合，小華畫面顯示「輪到你了」。
  9. 兩頁顯示 6 手與相同盤面；落子確認起 2 秒內，對手看到該手及新回合，小明畫面顯示「輪到你了」。
  10. 兩頁均顯示 7 手及「小明獲勝」，各欄停用。第七手獲確認後 2 秒內，對手頁顯示末手與終局。
- **必須不變**：各已確認棋子保留在原位。
- **預期 Red**：第七手後兩個頁面的勝方不同，或確認後 2 秒對手仍顯示前一手。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、US1-1、US1-3、US1-4、US1-6、NFR-001、SC-001、SC-002

#### FE-02 晚到狀態不回退

- **類型**：TDD Slice
- **介面／seam**：F2／O2 狀態更新
- **意圖**：防止延遲回應將新盤替換成舊盤
- **前置條件**：Fixture「瀏覽器雙席開局」；小明在第 1 欄落第 1 手。
- **輸入**：在該房第 1 手後保存實際同步回應及其 revision，延後向小明畫面交付。小華送第 2 手欄 2，使用 operationId 00000000-0000-4000-8000-000000000119。先讓已使用小明原身分進房的畫面收到含第 2 手且較高 revision 的回應，再交付先前的舊回應。
- **觀測通道**：畫面手數、盤面及回合文字；確認較高 revision 已呈現後才交付舊回應。
- **預期輸出**：畫面持續顯示 2 手：欄 1 底列紅、欄 2 底列黃，小明頁「輪到你了」。
- **必須不變**：高 revision 呈現的棋子、手數與可落子狀態。
- **預期 Red**：交付低 revision 後顯示 1 手且回合轉給小華。
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式仍可開始對戰

- **類型**：TDD Slice
- **介面／seam**：F1／O5
- **意圖**：防止線上入口使既有玩法失去可用入口
- **前置條件**：環境「瀏覽器」。
- **輸入**：分開從模式選單進入「同機雙人」與「人機對戰」，各先選第 4 欄。
- **觀測通道**：模式畫面與棋盤。
- **預期輸出**：同機盤第 4 欄底部落一棋，切換另一席；人機盤可接受玩家落子，接著由電腦落一棋。
- **必須不變**：無，棋盤在本次輸入建立。
- **預期 Red**：進入同機或人機模式後，選欄無法完成一手。
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤使用指定外觀

- **類型**：TDD Slice
- **介面／seam**：F1、F2／O1、O2
- **意圖**：防止線上棋盤未採產品指定外觀
- **前置條件**：Fixture「瀏覽器雙席開局」。
- **輸入**：小明第 1 欄、小華第 2 欄各下一手。
- **觀測通道**：畫面的計算字體與配色、紅黃棋及可聚焦欄按鈕。
- **預期輸出**：頁背景 #0B1630，棋盤 #15294B，紅黃棋 #F76472、#FFD15C，字體使用系統 sans-serif；欄可用鍵盤聚焦。
- **必須不變**：兩席有直接可讀的文字名稱。
- **預期 Red**：棋子以同色顯示，或未採深藍背景。
- **需求依據**：FR-018、US1-8


### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-05 驗證

#### DB-03 第 5 秒開始拒絕落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、moves、members
- **意圖**：防止暫離生效後仍能新增棋步
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。兩組各自重建，各自只推時間。
- **輸入**：將時鐘分別推至 T+4.999999 秒、T+5.000000 秒，由小華各呼叫 `play(房識別, 小華雜湊, 00000000-0000-4000-8000-000000000201, 該落子摘要, 棋局識別, 2, 2, 固定當前時間)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：4.999999 秒保存 (1,1)、(2,2)；5.000000 秒拒絕並只保存 (1,1)。
- **必須不變**：兩組兩席最後在線均為 T0。
- **預期 Red**：5.000000 秒仍保存第二手。
- **需求依據**：FR-009、FR-010、US2-2

#### DB-04 期限前同步原席可返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、members、savedGame
- **意圖**：防止合法同步沒有更新原席最後在線
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。將時鐘推至 T+29.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。
- **輸入**：至 T+29.999999 秒由小明執行 `sync(房識別, 小明雜湊, 固定時鐘)`。
- **觀測通道**：sync 回傳與命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：回傳同房同席，status=playing；保存小明時間為 T+29.999999 秒。
- **必須不變**：小華時間 T+29.000000 秒，棋局、棋步 (1,1)、先手及 in_progress 保持。
- **預期 Red**：同步維持暫離，或小明時間仍為 T0。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-05 到期小明落子仍須提交逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止落子處理下的期限業務結果被跳過
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。先於 T0 讓小華送 `play(房識別, 小華雜湊, 00000000-0000-4000-8000-000000000205, 該落子摘要, 棋局識別, 2, 2, 固定當前時間)`，保證輪到小明。將時鐘推至 T+29.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。
- **輸入**：將時鐘推至 T+30.000000 秒；小明 執行 `play(房識別, 小明雜湊, 00000000-0000-4000-8000-000000000210, 該落子摘要, 棋局識別, 3, 1, 固定當前時間)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：落子未成功；保存 result=timeout，勝方小華的會員識別。
- **必須不變**：兩手 (1,1)、(2,2)，小明時間 T0、小華時間 T+29 秒。
- **預期 Red**：落子拒絕，但首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-06 在線小華落子不得先於已到期規則

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止落子處理下的期限業務結果被跳過
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。將時鐘推至 T+29.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。
- **輸入**：將時鐘推至 T+30.000000 秒；小華 執行 `play(房識別, 小華雜湊, 00000000-0000-4000-8000-000000000211, 該落子摘要, 棋局識別, 2, 2, 固定當前時間)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：落子未成功；保存 result=timeout，勝方小華的會員識別。
- **必須不變**：保存棋步僅 (1,1)，小明時間 T0、小華時間 T+29.000000 秒。
- **預期 Red**：首讀新增第二手，或只拒絕且仍 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-07 離線小華送落子不算返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止落子處理下的期限業務結果被跳過
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。將時鐘推至 T+24.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。
- **輸入**：將時鐘推至 T+30.000000 秒；小華 執行 `play(房識別, 小華雜湊, 00000000-0000-4000-8000-000000000212, 該落子摘要, 棋局識別, 2, 2, 固定當前時間)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：落子未成功；保存 result=in_progress，勝方為空。
- **必須不變**：保存棋步僅 (1,1)，小明時間 T0、小華時間 T+24.000000 秒。
- **預期 Red**：首讀變 timeout，勝方小華，或小華時間被改成 T+30 秒。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-08 到期小明落子不改寫尚待對手的期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止落子處理下的期限業務結果被跳過
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。先於 T0 讓小華送 `play(房識別, 小華雜湊, 00000000-0000-4000-8000-000000000206, 該落子摘要, 棋局識別, 2, 2, 固定當前時間)`，保證輪到小明。將時鐘推至 T+24.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。
- **輸入**：將時鐘推至 T+30.000000 秒；小明 執行 `play(房識別, 小明雜湊, 00000000-0000-4000-8000-000000000213, 該落子摘要, 棋局識別, 3, 1, 固定當前時間)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：落子未成功；保存 result=in_progress，勝方為空。
- **必須不變**：兩手 (1,1)、(2,2)，小明 T0、小華 T+24 秒。
- **預期 Red**：小明時間更新成 T+30 秒，或應等待卻先裁為 timeout。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-09 雙方恰好到期時落子仍保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止落子處理下的期限業務結果被跳過
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。雙方最後在線均為 T0。
- **輸入**：將時鐘推至 T+30.000000 秒；小華 執行 `play(房識別, 小華雜湊, 00000000-0000-4000-8000-000000000214, 該落子摘要, 棋局識別, 2, 2, 固定當前時間)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：落子未成功；保存 result=void，勝方為空。
- **必須不變**：保存棋步僅 (1,1)，雙方時間 T0。
- **預期 Red**：拒絕但首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-10 已到期小明離房仍需保存對手勝出

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、savedGame、members
- **意圖**：防止離房錯用期限或認輸裁定
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。將時鐘推至 T+29.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。
- **輸入**：將時鐘推至 T+30.000000 秒；小明 執行 `leave(房識別, 小明雜湊, 00000000-0000-4000-8000-000000000230, 離房摘要, 固定時鐘)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：保存 result=timeout，勝方小華的會員識別。 已到期小明的操作不釋位。
- **必須不變**：雙席仍有效，保存棋步僅 (1,1)，小明時間 T0、小華時間 T+29.000000 秒。
- **預期 Red**：離房被拒但結果仍 in_progress，或席位已釋出。
- **需求依據**：FR-010、US2-4

#### DB-11 在線小華離房不可把到期改為認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、savedGame、members
- **意圖**：防止離房錯用期限或認輸裁定
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。將時鐘推至 T+29.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。
- **輸入**：將時鐘推至 T+30.000000 秒；小華 執行 `leave(房識別, 小華雜湊, 00000000-0000-4000-8000-000000000231, 離房摘要, 固定時鐘)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：保存 result=timeout，勝方小華的會員識別。
- **必須不變**：棋步僅 (1,1)，必要在線時間無續期。
- **預期 Red**：首讀 resignation，勝方小明。
- **需求依據**：FR-010、US2-4

#### DB-12 已到期小明不能離房也不結束等待

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、savedGame、members
- **意圖**：防止離房錯用期限或認輸裁定
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。將時鐘推至 T+24.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。
- **輸入**：將時鐘推至 T+30.000000 秒；小明 執行 `leave(房識別, 小明雜湊, 00000000-0000-4000-8000-000000000232, 離房摘要, 固定時鐘)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：保存 result=in_progress，勝方為空。 已到期小明的操作不釋位。
- **必須不變**：雙席仍有效，保存棋步僅 (1,1)，小明時間 T0、小華時間 T+24.000000 秒。
- **預期 Red**：釋出小明席位，或轉成 resignation。
- **需求依據**：FR-010、US2-4

#### DB-13 仍具資格的小華離開暫停局判認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、savedGame、members
- **意圖**：防止離房錯用期限或認輸裁定
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。將時鐘推至 T+24.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。
- **輸入**：將時鐘推至 T+30.000000 秒；小華 執行 `leave(房識別, 小華雜湊, 00000000-0000-4000-8000-000000000233, 離房摘要, 固定時鐘)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：保存 result=resignation，勝方小明的會員識別。
- **必須不變**：保存棋步僅 (1,1)，小明時間 T0。
- **預期 Red**：首讀 timeout，勝方小華，表示離房誤算返回。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-14 雙方到期的離房先保存作廢

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、savedGame、members
- **意圖**：防止離房錯用期限或認輸裁定
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。雙席時間均為 T0。
- **輸入**：將時鐘推至 T+30.000000 秒；小明 執行 `leave(房識別, 小明雜湊, 00000000-0000-4000-8000-000000000234, 離房摘要, 固定時鐘)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：保存 result=void，勝方為空。 已到期小明的操作不釋位。
- **必須不變**：雙席仍有效，棋步僅 (1,1)，雙席時間 T0。
- **預期 Red**：拒絕離房但首讀仍 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-15 到期小明同步僅確認對手已勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members
- **意圖**：防止同步時以錯誤期限或角色寫入結果
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。將時鐘推至 T+29.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。
- **輸入**：將時鐘推至 T+30.000000 秒；小明 執行 `sync(房識別, 小明雜湊, 固定時鐘)`。
- **觀測通道**：同步回傳與命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：回傳 finished，原小明可讀、不能行棋；保存 result=timeout，勝方小華的會員識別。
- **必須不變**：保存棋步僅 (1,1)，小明時間 T0、小華時間 T+29.000000 秒。
- **預期 Red**：read 仍進行中，或小明時間改成 T+30 秒。
- **需求依據**：FR-010、FR-011、US2-4

#### DB-16 到期小明同步保持等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members
- **意圖**：防止同步時以錯誤期限或角色寫入結果
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。將時鐘推至 T+24.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。
- **輸入**：將時鐘推至 T+30.000000 秒；小明 執行 `sync(房識別, 小明雜湊, 固定時鐘)`。
- **觀測通道**：同步回傳與命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：回傳 paused，小明不能行棋；保存 result=in_progress，勝方為空。
- **必須不變**：保存棋步僅 (1,1)，小明時間 T0、小華時間 T+24.000000 秒。
- **預期 Red**：read 顯示小華獲勝，或更新小明時間。
- **需求依據**：FR-010、FR-011、US2-4

#### DB-17 仍合資格的小華回來後獲勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members
- **意圖**：防止同步時以錯誤期限或角色寫入結果
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。將時鐘推至 T+24.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。到 T+30.000000 秒讓小明執行 `sync(房識別, 小明雜湊, 固定時鐘)`，先確認回傳 paused 且首讀仍 in_progress。
- **輸入**：將時鐘推至 T+53.999999 秒；小華 執行 `sync(房識別, 小華雜湊, 固定時鐘)`。
- **觀測通道**：同步回傳與命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：回傳 finished、小華獲勝；保存 result=timeout，勝方小華的會員識別。
- **必須不變**：棋步僅 (1,1)，小明時間 T0。
- **預期 Red**：回傳 paused，或裁定前已有其他寫入者。
- **需求依據**：FR-010、FR-011、US2-4

#### DB-18 小華恰在自己的期限返回則作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members
- **意圖**：防止同步時以錯誤期限或角色寫入結果
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。將時鐘推至 T+24.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。到 T+30.000000 秒讓小明執行 `sync(房識別, 小明雜湊, 固定時鐘)`，先確認回傳 paused 且首讀仍 in_progress。
- **輸入**：將時鐘推至 T+54.000000 秒；小華 執行 `sync(房識別, 小華雜湊, 固定時鐘)`。
- **觀測通道**：同步回傳與命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：回傳 finished、無勝方；保存 result=void，勝方為空。
- **必須不變**：保存棋步僅 (1,1)，小明時間 T0、小華時間 T+24.000000 秒。
- **預期 Red**：仍判小華勝出，或續期為 T+54 秒。
- **需求依據**：FR-010、FR-011、US2-4

#### DB-19 雙方同時到期後同步保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members
- **意圖**：防止同步時以錯誤期限或角色寫入結果
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。雙席時間均為 T0。
- **輸入**：將時鐘推至 T+30.000000 秒；小明 執行 `sync(房識別, 小明雜湊, 固定時鐘)`。
- **觀測通道**：同步回傳與命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：回傳 finished、無勝方；保存 result=void，勝方為空。
- **必須不變**：兩席時間 T0，棋步僅 (1,1)。
- **預期 Red**：回傳 void 但首讀仍 in_progress。
- **需求依據**：FR-010、FR-011、US2-4

#### DB-20 定時評估單獨保存逾時判決

- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、savedGame、members
- **意圖**：防止定時評估未提交應有的逾時結果
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。將時鐘推至 T+29.000000 秒，只由小華呼叫 `sync(房識別, 小華雜湊, 固定時鐘)`；讀得小華時間等於該時點後停止所有同步。
- **輸入**：定時角色在 T+30.000000 秒 呼叫 `assessRooms(固定時鐘)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：保存 result=timeout，勝方小華的會員識別。
- **必須不變**：保存棋步僅 (1,1)，小明時間 T0、小華時間 T+29.000000 秒。
- **預期 Red**：首讀仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-21 定時評估單獨保存雙方作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、savedGame、members
- **意圖**：防止雙方到期但定時評估仍留存未裁定狀態
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。兩人最後在線 T0。
- **輸入**：定時角色在 T+30.000000 秒 呼叫 `assessRooms(固定時鐘)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；其間沒有其他寫入者。
- **預期輸出**：保存 result=void，勝方為空。
- **必須不變**：保存棋步僅 (1,1)，兩席時間 T0。
- **預期 Red**：仍 in_progress，或保存任一方為勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-22 定時評估不可覆蓋既有終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、savedGame、members
- **意圖**：防止定時評估覆蓋已提交的認輸
- **前置條件**：Fixture「Store 一手對局」；環境「獨立資料庫邊界」。T0 小明執行 `leave(房識別, 小明雜湊, 00000000-0000-4000-8000-000000000250, 離房摘要, 固定時鐘)`，首讀已保存 resignation、小華勝。
- **輸入**：T+30.000000 秒定時角色呼叫 `assessRooms(固定時鐘)`。
- **觀測通道**：命令結束後，下一個操作立即從另一資料庫連線讀 `OnlineRoomStore.savedGame(房識別)`；其間沒有其他寫入者。
- **預期輸出**：保存 result=resignation，勝方小華的會員識別。
- **必須不變**：保存棋步及原勝方、裁定原因。
- **預期 Red**：結果換成 void 或 timeout。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-25 認輸及其重送保留唯一終局

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止正常對局離開後未保存認輸
- **前置條件**：Fixture「HTTP 一手對局」；環境「HTTP 時間控制」。
- **輸入**：在 T0 小明送 `{"operationId": "00000000-0000-4000-8000-000000000251"}`。先讀保存結果，再由小明重送同一命令。
- **觀測通道**：兩次回應及第一次離開後立即讀`OnlineRoomStore.savedGame(房識別)`；最後小華同步讀終局。
- **預期輸出**：200，保存 resignation、小華勝，兩回 receipt 相同，重播 room=null。小華同步看見 finished 和 canAct=false。
- **必須不變**：棋步僅 (1,1)。
- **預期 Red**：第一次離開後仍 in_progress，或重送改裁定。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-26 暫離時 HTTP 拒絕在線者落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 HTTP 仍接受暫離對局的落子
- **前置條件**：Fixture「HTTP 一手對局」；環境「HTTP 時間控制」。將時鐘推至 T+4.000000 秒，只由小華以原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`，其後不再送同步。
- **輸入**：將時間推至 T+5.000000 秒，由小華送 `{"operationId": "00000000-0000-4000-8000-000000000252", "gameId": "棋局識別", "turnNumber": 2, "columnNumber": 2}`。
- **觀測通道**：回應；先查 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)` 再由小華同步觀察狀態。
- **預期輸出**：409 GAME_PAUSED；後續同步回傳 paused。
- **必須不變**：落子拒絕後只存 (1,1)，棋局 in_progress，首讀小華時間 T+4 秒。
- **預期 Red**：回 200 並新增第二手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-27 小明以 HTTP 落子時保留到期裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 HTTP 的合法憑證命令繞過逾時裁定
- **前置條件**：Fixture「HTTP 一手對局」；環境「HTTP 時間控制」。T0 由小華下第 2 手欄 2，使用 `{"operationId": "00000000-0000-4000-8000-000000000258", "gameId": "棋局識別", "turnNumber": 2, "columnNumber": 2}`。將時鐘推至 T+29.000000 秒，只由小華以原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`，其後不再送同步。
- **輸入**：在 T+30.000000 秒 由小明帶原 Bearer 送 `{"operationId": "00000000-0000-4000-8000-000000000253", "gameId": "棋局識別", "turnNumber": 3, "columnNumber": 1}`。
- **觀測通道**：HTTP 回應，隨即首讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`，其後才由原身分同步。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；保存 result=timeout，勝方小華的會員識別。原身分同步可見同一終局。
- **必須不變**：已確認的棋步和棋局識別。
- **預期 Red**：首次唯讀仍 in_progress，或把小華勝出改成認輸。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-28 小華以 HTTP 落子時保留到期裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 HTTP 的合法憑證命令繞過逾時裁定
- **前置條件**：Fixture「HTTP 一手對局」；環境「HTTP 時間控制」。將時鐘推至 T+29.000000 秒，只由小華以原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`，其後不再送同步。
- **輸入**：在 T+30.000000 秒 由小華帶原 Bearer 送 `{"operationId": "00000000-0000-4000-8000-000000000254", "gameId": "棋局識別", "turnNumber": 2, "columnNumber": 2}`。
- **觀測通道**：HTTP 回應，隨即首讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`，其後才由原身分同步。
- **預期輸出**：HTTP 409 GAME_FINISHED；保存 result=timeout，勝方小華的會員識別。原身分同步可見同一終局。
- **必須不變**：已確認的棋步和棋局識別。
- **預期 Red**：首次唯讀仍 in_progress，或把小華勝出改成認輸。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-29 小明以 HTTP 離房時保留到期裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 HTTP 的合法憑證命令繞過逾時裁定
- **前置條件**：Fixture「HTTP 一手對局」；環境「HTTP 時間控制」。將時鐘推至 T+29.000000 秒，只由小華以原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`，其後不再送同步。
- **輸入**：在 T+30.000000 秒 由小明帶原 Bearer 送 `{"operationId": "00000000-0000-4000-8000-000000000255"}`。
- **觀測通道**：HTTP 回應，隨即首讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`，其後才由原身分同步。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；保存 result=timeout，勝方小華的會員識別。原身分同步可見同一終局。
- **必須不變**：已確認的棋步和棋局識別。
- **預期 Red**：首次唯讀仍 in_progress，或把小華勝出改成認輸。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-30 小華以 HTTP 離房時保留到期裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 HTTP 的合法憑證命令繞過逾時裁定
- **前置條件**：Fixture「HTTP 一手對局」；環境「HTTP 時間控制」。將時鐘推至 T+29.000000 秒，只由小華以原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`，其後不再送同步。
- **輸入**：在 T+30.000000 秒 由小華帶原 Bearer 送 `{"operationId": "00000000-0000-4000-8000-000000000256"}`。
- **觀測通道**：HTTP 回應，隨即首讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`，其後才由原身分同步。
- **預期輸出**：HTTP 200；保存 result=timeout，勝方小華的會員識別。原身分同步可見同一終局。
- **必須不變**：已確認的棋步和棋局識別。
- **預期 Red**：首次唯讀仍 in_progress，或把小華勝出改成認輸。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-31 重啟後憑原身分取回原盤

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止在期限內重啟服務使原身分與棋步遺失
- **前置條件**：Fixture「HTTP 一手對局」；環境「HTTP 時間控制」。將時鐘推至 T+29.000000 秒，只由小華以原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`，其後不再送同步。
- **輸入**：保留同一資料庫與時鐘，關閉舊 HTTP 服務，在 T+29.999999 秒啟動新服務，先查保存值，再由小明以原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：重啟前後的`OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`；新服務回應。
- **預期輸出**：200，room.id、youMemberId、game.id 皆同原值；盤上只有欄 1 底格紅，moveCount=1，currentMemberId=小華。
- **必須不變**：重啟後同步前的已存棋步、結果及最後在線時間不變。
- **預期 Red**：新服務以原身分返回 403，或原盤變空。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-32 房碼不能接管或讀取原席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外分頁使用房碼取得舊座位
- **前置條件**：Fixture「HTTP 一手對局」；環境「HTTP 時間控制」。將時鐘推至 T+29.000000 秒，只由小華以原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`，其後不再送同步。
- **輸入**：未見過該房的小美在 T+29.999999 秒用其 Bearer 送 `{"operationId": "00000000-0000-4000-8000-000000000257", "code": "房碼", "nickname": "小美"}`，再對同一房送 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：兩個回應及`OnlineRoomStore.members(房識別)`。
- **預期輸出**：加入 409 ROOM_FULL 或 ROOM_UNAVAILABLE，sync 403 ROOM_FORBIDDEN；回應不含房內快照。
- **必須不變**：兩位原席均仍有效且未刷新小明時間。
- **預期 Red**：回 200 及小明的會員識別。
- **需求依據**：FR-011、FR-016、US2-3

#### FE-05 雙頁暫離、原分頁返回與逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／O3、O2
- **意圖**：防止原席在重整後無法接著對局
- **前置條件**：Fixture「瀏覽器雙席開局」；環境「HTTP 時間控制」。隔離後由可觀測的同步回應確認各指定的最後在線時點，未明列的額外同步均保持隔離。
- **輸入**：
  1. 小明按第 1 欄；兩頁接收確認。
  2. 隔離小明頁連線，在 T+4 秒完成小華同步，再推至 T+5 秒讓小華頁正常同步。
  3. 在 T+29 秒先讓小華同步，再恢復小明原分頁連線並重整。
  4. 於 T+29 秒的小明返回請求完成後重新隔離小明，再推至 T+33 秒。小華從 T+33 秒到 T+58 秒，每 4 秒內完成一次同步，並在 T+58 秒完成最後一次確認，再於 T+59 秒觀察小華頁。
- **觀測通道**：兩頁可見的席位、棋盤、手數、欄控制及結果；服務的 HTTP 同步回應。
- **預期輸出**：
  1. 兩頁看到第 1 欄底格紅棋、1 手及小華回合。
  2. 小華頁看到「等待重連」且棋盤鎖定。
  3. 兩頁進入原房，席位不變，仍為原棋盤、1 手、小華回合。
  4. 小華頁顯示小華得勝且理由為重連逾時，各欄停用。
- **必須不變**：第一手及兩位原房席位在重整前後一致。
- **預期 Red**：小明在到期前重整後被分配新席位或盤面清空。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-06 對手看見認輸結果

- **類型**：TDD Slice
- **介面／seam**：F3／O3
- **意圖**：防止對手離開後畫面仍可落子
- **前置條件**：Fixture「瀏覽器雙席開局」。
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華頁面與欄控制。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，所有欄停用。
- **必須不變**：空盤保持。
- **預期 Red**：小華仍看到可行棋的對局。
- **需求依據**：FR-008、US2-1


### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US2-4、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-07 驗證

#### BE-33 聊天寫入後按房內序號讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止確認的聊天未保存給兩位房員
- **前置條件**：Fixture「HTTP 一手對局」
- **輸入**：小明送 `{"operationId": "00000000-0000-4000-8000-000000000401", "messageText": "好棋"}`；小華在收到確認後送 `{"operationId": "00000000-0000-4000-8000-000000000402", "messageText": "<b>將軍</b>"}`。
- **觀測通道**：兩個回應；雙席各讀 `GET /api/online/rooms/{roomId}/messages`；保存`OnlineRoomStore.savedGame(房識別)`及`OnlineRoomStore.members(房識別)`。
- **預期輸出**：兩次 200；兩席都依序讀到 sequenceNumber 1 小明「好棋」，2 小華「<b>將軍</b>」原字串。
- **必須不變**：固定時間 T0 下，棋步僅 (1,1)，結果 in_progress，仍輪到小華。
- **預期 Red**：第二次成功後任一席讀不到 2 或順序相反。
- **需求依據**：FR-012、FR-014、FR-015、US3-1

#### BE-34 同訊息並送及重播不插入副本

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送聊天產生第二份已確認訊息
- **前置條件**：Fixture「HTTP 一手對局」
- **輸入**：小明使用兩個相同 `{"operationId": "00000000-0000-4000-8000-000000000401", "messageText": "好棋"}` 並送；首讀後再重送同一份。
- **觀測通道**：三次回應與第一次、第三次完成後的`GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：HTTP 均 200，receipt.message.sequenceNumber 均為 1，兩次讀取均恰好一則小明的「好棋」。
- **必須不變**：棋盤與回合從 room 回應維持一手及小華回合。
- **預期 Red**：聊天清單有兩份「好棋」。
- **需求依據**：FR-012、FR-016

#### BE-35 房外讀取無訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外讀取無訊息的限制失效
- **前置條件**：Fixture「一手兩則訊息」；小美只有房碼及自己的分頁 Bearer。
- **輸入**：小美執行 GET 無 body。
- **觀測通道**：HTTP 回應及由小華緊接首次唯讀 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含「好棋」與「<b>將軍</b>」。
- **必須不變**：原有訊息與序號 1、2 保持。
- **預期 Red**：回成功，或房外回應出現原有訊息。
- **需求依據**：FR-013、US3-2、SC-005

#### BE-36 房外無法寫入

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外無法寫入的限制失效
- **前置條件**：Fixture「一手兩則訊息」；小美只有房碼及自己的分頁 Bearer。
- **輸入**：小美執行 `{"operationId": "00000000-0000-4000-8000-000000000411", "messageText": "讓我看"}`。
- **觀測通道**：HTTP 回應及由小華緊接首次唯讀 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：原有訊息與序號 1、2 保持。
- **預期 Red**：回成功，或房外回應出現原有訊息。
- **需求依據**：FR-013、US3-2

#### BE-37 純空白被拒

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白被拒的限制失效
- **前置條件**：Fixture「一手兩則訊息」；小美只有房碼及自己的分頁 Bearer。
- **輸入**：小明執行 `{"operationId": "00000000-0000-4000-8000-000000000412", "messageText": "  "}`。
- **觀測通道**：HTTP 回應及由小華緊接首次唯讀 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：原有訊息與序號 1、2 保持。
- **預期 Red**：回成功，或房外回應出現原有訊息。
- **需求依據**：FR-013、US3-2

#### BE-38 101 碼位被拒

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止101 碼位被拒的限制失效
- **前置條件**：Fixture「一手兩則訊息」；小美只有房碼及自己的分頁 Bearer。
- **輸入**：小明執行 operationId 00000000-0000-4000-8000-000000000413，messageText 為 101 個「好」。
- **觀測通道**：HTTP 回應及由小華緊接首次唯讀 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：原有訊息與序號 1、2 保持。
- **預期 Red**：回成功，或房外回應出現原有訊息。
- **需求依據**：FR-013、US3-2

#### BE-39 正好 100 個 Unicode 碼位可送出

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止字數誤用 UTF-16 長度而拒絕上限內訊息
- **前置條件**：Fixture「一手兩則訊息」
- **輸入**：小明用 operationId 00000000-0000-4000-8000-000000000414，messageText 為 100 個「😀」。
- **觀測通道**：回應及`GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：200，sequenceNumber=3；第 3 則逐字為 100 個「😀」。
- **必須不變**：原序號 1、2 的訊息原樣與順序。
- **預期 Red**：400 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013

#### BE-40 逾期玩家發訊息先保存對手勝出

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊息改寫或延後獨立期限規則
- **前置條件**：Fixture「一手兩則訊息」；環境「HTTP 時間控制」。將時鐘推至 T+29.000000 秒，只由小華以原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`，其後不再送同步。
- **輸入**：時鐘到 T+30.000000 秒，小明以原 Bearer 送 `{"operationId": "00000000-0000-4000-8000-000000000420", "messageText": "再一局"}`。
- **觀測通道**：HTTP 回應後先讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`，再以保有會員身分的原席只讀 `GET /api/online/rooms/{roomId}/messages`；首讀前禁止再次送命令及同步。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED。保存 result=timeout，勝方小華的會員識別。清單仍只有原序號 1、2。
- **必須不變**：保存棋步僅 (1,1)，小明時間 T0、小華時間 T+29.000000 秒。
- **預期 Red**：首讀結果與該列門檻不符，或發訊息者的最後在線被改成 T+30 秒。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、US2-4

#### BE-41 仍在線玩家發訊息不能妨礙逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊息改寫或延後獨立期限規則
- **前置條件**：Fixture「一手兩則訊息」；環境「HTTP 時間控制」。將時鐘推至 T+29.000000 秒，只由小華以原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`，其後不再送同步。
- **輸入**：時鐘到 T+30.000000 秒，小華以原 Bearer 送 `{"operationId": "00000000-0000-4000-8000-000000000421", "messageText": "再一局"}`。
- **觀測通道**：HTTP 回應後先讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`，再以保有會員身分的原席只讀 `GET /api/online/rooms/{roomId}/messages`；首讀前禁止再次送命令及同步。
- **預期輸出**：HTTP 200。保存 result=timeout，勝方小華的會員識別。清單新增第 3 則「再一局」。
- **必須不變**：保存棋步僅 (1,1)，小明時間 T0、小華時間 T+29.000000 秒。
- **預期 Red**：首讀結果與該列門檻不符，或發訊息者的最後在線被改成 T+30 秒。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-42 逾期玩家發訊息仍等待對手

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊息改寫或延後獨立期限規則
- **前置條件**：Fixture「一手兩則訊息」；環境「HTTP 時間控制」。將時鐘推至 T+24.000000 秒，只由小華以原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`，其後不再送同步。
- **輸入**：時鐘到 T+30.000000 秒，小明以原 Bearer 送 `{"operationId": "00000000-0000-4000-8000-000000000422", "messageText": "再一局"}`。
- **觀測通道**：HTTP 回應後先讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`，再以保有會員身分的原席只讀 `GET /api/online/rooms/{roomId}/messages`；首讀前禁止再次送命令及同步。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED。保存 result=in_progress，勝方為空。清單仍只有原序號 1、2。
- **必須不變**：保存棋步僅 (1,1)，小明時間 T0、小華時間 T+24.000000 秒。
- **預期 Red**：首讀結果與該列門檻不符，或發訊息者的最後在線被改成 T+30 秒。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、US2-4

#### BE-43 仍具資格的暫離者發訊息不算返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊息改寫或延後獨立期限規則
- **前置條件**：Fixture「一手兩則訊息」；環境「HTTP 時間控制」。將時鐘推至 T+24.000000 秒，只由小華以原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`，其後不再送同步。
- **輸入**：時鐘到 T+30.000000 秒，小華以原 Bearer 送 `{"operationId": "00000000-0000-4000-8000-000000000423", "messageText": "再一局"}`。
- **觀測通道**：HTTP 回應後先讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`，再以保有會員身分的原席只讀 `GET /api/online/rooms/{roomId}/messages`；首讀前禁止再次送命令及同步。
- **預期輸出**：HTTP 200。保存 result=in_progress，勝方為空。清單新增第 3 則「再一局」。
- **必須不變**：保存棋步僅 (1,1)，小明時間 T0、小華時間 T+24.000000 秒。
- **預期 Red**：首讀結果與該列門檻不符，或發訊息者的最後在線被改成 T+30 秒。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-44 雙方到期的聊天拒絕且作廢

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊息改寫或延後獨立期限規則
- **前置條件**：Fixture「一手兩則訊息」；環境「HTTP 時間控制」。雙方最後在線 T0。
- **輸入**：時鐘到 T+30.000000 秒，小明以原 Bearer 送 `{"operationId": "00000000-0000-4000-8000-000000000424", "messageText": "再一局"}`。
- **觀測通道**：HTTP 回應後先讀 `OnlineRoomStore.savedGame(房識別)`、`OnlineRoomStore.members(房識別)`，再以保有會員身分的原席只讀 `GET /api/online/rooms/{roomId}/messages`；首讀前禁止再次送命令及同步。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED。保存 result=void，勝方為空。清單仍只有原序號 1、2。
- **必須不變**：保存棋步僅 (1,1)，小明時間 T0、小華時間 T+0.000000 秒。
- **預期 Red**：首讀結果與該列門檻不符，或發訊息者的最後在線被改成 T+30 秒。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、US2-4

#### BE-45 服務重啟仍可讀原房訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息排序或內容只留在程序記憶體
- **前置條件**：Fixture「一手兩則訊息」；環境「HTTP 時間控制」；同一真 MySQL。
- **輸入**：在 T0 讀兩席訊息後重啟 HTTP 服務，在 T+1 秒以原 Bearer 再讀兩席。
- **觀測通道**：重啟前及重啟後 GET 回應。
- **預期輸出**：200；兩席重啟後仍按順序讀到原來的發訊者、內容及序號。
- **必須不變**：重啟前的兩則內容、順序及房間身分。
- **預期 Red**：新服務回空清單或顛倒序號。
- **需求依據**：FR-012、FR-015、US3-1

#### FE-07 兩位原玩家與房外訪客驗證聊天恢復

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／O4、O3
- **意圖**：防止房內聊天無法隔離房外身分並於原頁重整後恢復
- **前置條件**：Fixture「瀏覽器雙席開局」；環境「瀏覽器」。
- **輸入**：
  1. 小明在第 1 欄完成第 1 手，等兩頁確認。
  2. 小明輸入「好棋」並傳送；小華看到後輸入「<b>將軍</b>」並傳送。
  3. 小華在期限內重整原分頁。
  4. 小美以第三獨立頁面持房碼向同一房查閱及送出「讓我看」。
- **觀測通道**：三頁的訊息文字、DOM 文字節點、兩位原席的棋盤與回合；小美頁的房內限制回饋。
- **預期輸出**：
  1. 兩頁同為 1 手，欄 1 底部紅棋，小華回合。
  2. 兩頁訊息依序顯示小明「好棋」、小華「<b>將軍</b>」，後者包含原符號且無 b 標籤。
  3. 小華仍在原座位，原訊息順序、棋步及手數維持。
  4. 小美見「僅房內玩家可讀取或傳送訊息」，房內訊息 0 則。
- **必須不變**：第 1 步確認的棋步與回合在聊天及重整過程維持。
- **預期 Red**：重整後第二則訊息消失，或房外頁顯示任一房內訊息。
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、US3-1、US3-2、US3-3、SC-004、SC-005

#### FE-08 空白聊天保留輸入

- **類型**：TDD Slice
- **介面／seam**：F4／O4
- **意圖**：防止聊天驗證失敗時清除玩家草稿
- **前置條件**：Fixture「瀏覽器雙席開局」。
- **輸入**：小明輸入兩個空格後按傳送。
- **觀測通道**：聊天輸入欄、錯誤提示及房內清單。
- **預期輸出**：顯示「請輸入訊息」，草稿原值保留。
- **必須不變**：房內訊息仍為 0 則。
- **預期 Red**：草稿變空白或房內多一則訊息。
- **需求依據**：FR-013、US3-2

#### FE-09 超長聊天保留輸入

- **類型**：TDD Slice
- **介面／seam**：F4／O4
- **意圖**：防止聊天驗證失敗時清除玩家草稿
- **前置條件**：Fixture「瀏覽器雙席開局」。
- **輸入**：小明輸入101 個「好」後按傳送。
- **觀測通道**：聊天輸入欄、錯誤提示及房內清單。
- **預期輸出**：顯示「訊息最多 100 字」，草稿原值保留。
- **必須不變**：房內訊息仍為 0 則。
- **預期 Red**：草稿變空白或房內多一則訊息。
- **需求依據**：FR-013、US3-2


## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 確認後 2 秒內對手看到該手與新回合 | Acceptance Journey 直接斷言 | FE-01 | 逐手門檻可斷言，規格未要求統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-03、BE-04、BE-05、BE-09 |
| FR-003 | US1 | DB-02、BE-06、BE-07、FE-01 |
| FR-004 | US1 | BE-10、BE-24、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-02、BE-10、BE-11、BE-13、BE-14、BE-15、BE-16、BE-23、FE-01、DB-05、DB-06、DB-07、DB-08、DB-09、BE-26 |
| FR-006 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、FE-01 |
| FR-007 | US1 | BE-08、BE-09 |
| FR-008 | US2 | DB-13、DB-22、BE-25、FE-06 |
| FR-009 | US2 | DB-03、BE-26、FE-05 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、FE-05、BE-40、BE-41、BE-42、BE-43、BE-44 |
| FR-011 | US2、US3 | DB-04、DB-15、DB-16、DB-17、DB-18、DB-19、BE-31、BE-32、FE-05、FE-07 |
| FR-012 | US3 | BE-33、BE-34、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、FE-07 |
| FR-013 | US3 | BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-42、BE-44、FE-07、FE-08、FE-09 |
| FR-014 | US3 | BE-33、FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-10、DB-04、DB-20、DB-21、BE-25、BE-31、FE-05、BE-33、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、FE-07 |
| FR-016 | US1、US2、US3 | BE-02、BE-04、BE-07、BE-11、BE-12、DB-22、BE-25、BE-27、BE-28、BE-29、BE-30、BE-32、BE-34 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-11 |
| SC-004 | US3 | FE-07 |
| SC-005 | US3 | BE-35、FE-07 |
| US1-1 | US1 | BE-01、BE-03、FE-01 |
| US1-2 | US1 | BE-04、BE-05、BE-09 |
| US1-3 | US1 | BE-06、BE-07、FE-01 |
| US1-4 | US1 | BE-10、BE-24、FE-01、FE-02 |
| US1-5 | US1 | BE-13、BE-14、BE-15、BE-16、BE-23 |
| US1-6 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01 |
| US1-7 | US1 | BE-08、BE-09 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | BE-25、FE-06 |
| US2-2 | US2 | DB-03、BE-26、FE-05 |
| US2-3 | US2 | DB-04、BE-31、BE-32、FE-05 |
| US2-4 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、BE-27、BE-28、BE-29、BE-30、FE-05、BE-40、BE-41、BE-42、BE-43、BE-44 |
| US3-1 | US3 | BE-33、BE-45、FE-07 |
| US3-2 | US3 | BE-35、BE-36、BE-37、BE-38、FE-07、FE-08、FE-09 |
| US3-3 | US3 | FE-07 |

- NFR-001、SC-001、SC-002、FR-017、FR-018 由畫面測試，因驗證對象是實際操作、呈現或跨頁時間。SC-003 用並行的真 HTTP 測試以驗證原命令重送，畫面不產生重複輸入。期限微秒與首讀提交由後端測試，畫面驗可見狀態。US2-4 的聊天相關限制由 US3 後端案例補足。

## 風險與未涵蓋

### 反向檢查的選擇與證據

- **准入與等候**：BE-02 的兩次收據與房識別會抓到重播另建房。BE-04 於重播前首讀有效席，能抓到回房滿卻分配第三席。BE-07 比兩回應與保存棋局；後續準備不能補做已分離的建立。BE-08 在補位前查到剩餘席與未準備，可抓到後來的加入碰巧清除準備。BE-09 以舊房碼實際加入遭拒核對關房。
- **行棋與畫面**：BE-10～BE-16 在下一手之前讀保存棋步，可抓出回傳成功或正確拒絕但資料被改寫。BE-17～BE-23 核對保存結果、勝方、已確認棋步與停用狀態，能抓到回應中的臨時終局未提交。FE-02 必須先看到較新版本，晚到的既知舊回應才能判定倒退。FE-01 的實際頁面仍驗證傳輸、操作及顯示。
- **落子競合**：DB-05、DB-06 分別保持到期的輪次持有人及未到期的輪次持有人，核對 timeout、勝方、原棋步與兩席時間。DB-07、DB-08 在另一席尚可返回且離線時，分別查仍具資格的輪次持有人及已到期的輪次持有人，保留等待而無續期；DB-09 查雙方到期的 void。排程與任何 sync 都可先做裁定，下一次 sync 甚至可能讓等待變成勝負，因此首讀用 savedGame、members，且只執行目標 Store.play。Service.play 與 HTTP moves 均保留玩法與授權，但參考未證明 Service 可獨立環境接線，HTTP 與畫面也無排程排除能力。Domain.play 缺期限資料與交易。使用輸入相同的反例「回應拒絕但沒建終局」，DB-05、DB-06、DB-09 的第一次保存比對應失敗。BE-26～BE-28 仍驗 HTTP 拒絕、授權及後續可見結果。
- **離房競合**：DB-10、DB-11 比較到期操作者與仍在線操作者。同一 timeout/B 必須保存，否則後者可能寫成 resignation/A。DB-12、DB-13 在等待狀態保持兩種席位資格，A 不得因離房續期、釋位或判認輸，B 仍可認輸；DB-14 在雙過期驗 void 且不釋位。依各案在同一交易完成後直接查保存與成員。Store.leave 使用原席雜湊；Service.leave、HTTP leave、O3 可走實際離房，但可能被同步或排程先裁定；Domain.resign 缺原身分與保存。BE-25、BE-29、BE-30、FE-06 保留實際離房、重送、終局及提示。
- **同步競合**：DB-04 用原席在期限前改寫最後在線；DB-15 結果已可成立時用過期席讀，但其時間不能更新；DB-16 用過期席先確認等待；DB-17、DB-18 精確區分另一原席自己期限前與等於期限；DB-19 直接同時到期。Store.sync 保持同角色、授權雜湊與提交範圍。HTTP sync、Service.sync 與原分頁重整可執行業務命令，但會因其他同步或排程先寫失去歸因；Domain.checkIn 缺保存，Store.members 和 savedGame 只能觀察。反例「過期卡住仍維持原時間，但結果只在後續同步才提交」會在 DB-15、DB-17～DB-19 的首次保存比對失敗。
- **評估與重啟**：DB-20、DB-21 以獨立 Store.assessRooms 建立 timeout 或 void，避免同步及命令先寫。DB-22 確認不能覆蓋已存在的 resignation。排程候選雖呼叫此方法，獨立 Store 不能證實排程接線。BE-31 先查同庫的資料，再讓原身分進行新服務同步，避免同步本身掩蓋資料遺失。FE-05 保留使用者回到原頁的整合證據。
- **聊天競合**：BE-40～BE-44 比較相同合法輸入下已逾期、仍在線、尚可續局及雙方已到期的角色與時點。B4 POST 與 F4 O4 能送出，後者帶頁面輪詢。B4 GET 可首讀訊息但看不到勝方與期限；Store.savedGame、members 首讀能檢查已保存結果，不會補做命令。Store.assessRooms 能寫裁定但不能聊天，Store.sync 可能將玩家視為回來，Domain 也不能發訊息。若錯誤先回拒絕但沒保存，沒有其他寫入者時 BE-40、BE-44 可見偏差；HTTP 排程可能仍足以令相同反例通過，保留此缺口。BE-43 用最後在線不變避免把合法聊天誤作返回。BE-34 先讀原序號，再允許重送。BE-45 透過唯讀 GET 跨重啟排除應用快取，FE-07 獨立驗文字節點與房外頁。 

### 保留限制

- 隔離 Store 使用雜湊與正式命令方法，直接觀察跨連線讀回的交易效果。這不驗 Bearer 到雜湊的接線、HTTP 包裝、排程啟用或畫面，相關可見行為由 HTTP 與 Journey 保留。
- 整合時，research.md §3 只記載固定每 1 秒的排程宣告及可控時鐘。缺乏單獨阻止／觀測實際排程執行的公開能力，HTTP 時間案例即使唯讀首讀成功，仍不能單獨歸因至命令。聊天只有 HTTP 寫入入口可確認，無法將此限制交給已證實等價的公開方法。
- FR-017 保留模式入口與最低可見玩法；缺少可執行舊應用與人機完整策略證據。NFR-001 依需求只量本機，未測跨網路延遲或負載。隨機先手驗兩個受控輸出，不評估分布。
- `FR-018` 調色、可聚焦欄位與字體有自動斷言；整體辨識品質未量化。所有 seam 為規劃中的實作目標，尚無應用執行證據。
