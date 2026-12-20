# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：目標目錄的 spec.md、plan.md、research.md、techstack.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md；能力證據參見 research.md §3–4 引用的 reference/connect-four。
- **不納入**：
  - 對戰技能、公開配對、會員與排行、再戰、單方重開、跨裝置接管及歷史清單，依 spec.md Out of Scope 排除。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立原席位與合法落子 |
| 2 | US2 離線後在期限內續局 | US1 | 用已驗證的房間、準備、落子與讀取操作建立前提 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 用原席位與棋局驗證房內訊息，以續局驗證恢復 |

- US2 先驗棋局續接，US3 接著驗棋局及訊息合併復原（SC-004）。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3–5，O1/O5 | US1 | 前端畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2–5，O2 | US1 | 前端畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3–5，O3 | US2 | 前端畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3–5，O4 | US3 | 前端畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom/joinRoom/markReady | US1 | 後端與 MySQL |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1 | 後端與 MySQL |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom/leaveRoom | US1、US2、US3（續接觀測） | 後端與 MySQL |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage/listMessages | US3 | 後端與 MySQL |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 TableGroup | US1、US2、US3 | 後端與 MySQL |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 TableGroup | US1、US2 | 後端與 MySQL |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 TableGroup | US2 | 後端與 MySQL |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 TableGroup | US3 | 後端與 MySQL |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 前端畫面 | F1、F2、F3、F4 | Playwright Chromium；隔離後端及 Vue 畫面 | `npm --prefix connect-four/frontend run test:e2e` |
| 後端與 MySQL | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |

命令及目錄據 plan.md Source Code、research.md §2–4、techstack.md。前端側以畫面公開邊界測試。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 | 最早可用與能力來源 |
| --- | --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、joinRoom、ready、members | D1 | 真 MySQL 的准入、席位、收據與單局互斥 | HTTP Bearer/狀態碼、畫面 | US1 DB-01 起；research.md §3 與 Store 宣告 |
| OnlineRoomStore.play、moves、savedGame | D2 | 拒絕時棋步、終局是否於交易保存 | Controller 驗證與呈現 | US1 DB-03 起；research.md §3 SELECT 摘錄 |
| OnlineRoomStore.leave、sync、assessRooms；members、savedGame | D1、D2、D3 | 認輸、同步續期、獨立評估、交易歸因 | 排程啟用、HTTP 與已離席者的原時間 | leave 自 US1 DB-04，續局自 US2 DB-05；research.md §3–4 |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1 | 原憑證授權、回應及可見准入 | 排程與畫面 | US1 BE-01 起；OpenAPI |
| POST /api/online/rooms/{roomId}/moves | B2 | 行棋輸入授權、回合與重送的 HTTP 結果 | 定時裁定寫入歸因 | US1 BE-04 起；OpenAPI |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 續局、離房與裁定在 HTTP 的可見結果 | 同步會改在線，不能用於命令後的首次唯讀取證 | US1 BE-05 起，期限自 US2；OpenAPI |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages | B4、D4 | 房內授權、純文字、排序與持久復原。GET 不續期 | 排程先裁的可能、DOM 跳脫 | US3 BE-25 起；OpenAPI、D4，無已知直接 D4 方法 |
| 模式選單、房間表單、準備、欄按鈕、離開房間、原頁重整及聊天 | F1～F4 | 真使用者路徑、雙頁狀態、鎖盤、訊息純文字 | 收據提交與背景排程歸因 | 各故事 FE Journey；ui/plan.md O1～O5 |
### 受干擾情境的反向檢查

| 保護結果及仍可通過的錯誤 | 保留的有效斷言與範圍 |
| --- | --- |
| 落子回拒絕後由 sync 或排程補裁 | DB-07～DB-10 單獨呼叫 Store.play，以相同有效身分、輪次及時間檢查首次 savedGame；錯誤在 DB-07、DB-08、DB-10 立即留下 in_progress。DB-09 保護不同狀態，須拒絕且仍無終局。BE-19 保留 HTTP 錯誤與原盤保護。Service.play/HTTP 未有無排程接線證據；Room.play/evaluate 不會提交。 |
| 離房先判認輸，稍後同步端才修正結果 | DB-11 首讀 timeout 且小華勝。DB-12 保留暫離未到期者的認輸分支。DB-13～DB-15 分別驗到期者不能釋席，且第一個保存結果符合對手在線、暫離或也到期。DB-18 保護已提交的終局。Service.leave 與 HTTP 仍受排程干擾，BE-20/BE-23 驗實際 Bearer 與狀態碼。Room.resign 只做領域裁定。 |
| 到期者被續期但畫面仍顯示等待，下一次合法同步掩蓋錯誤 | DB-05、DB-16、RT-01 以 members 首讀固定時間，savedGame 讀終局。Store.sync 單獨走指定座位與提交，Store.assessRooms 只在明示步驟執行，Room.checkIn 不足以證明永久保存。BE-21 保留原憑證、HTTP 重啟與恢復。 |
| 發訊息只回正確 HTTP 結果，裁定由排程補上 | BE-32～BE-36 保留發起者資格、GET 首讀及訊息斷言。Service、Store、Room 的摘錄沒有同義發送入口。GET messages 唯讀，members/savedGame 可看結果不能發送，Store.sync/assessRooms 與到期命令是干擾者。無可證歸因的替代，因此未把裁定歸因列成已涵蓋。 |
| 準備旗標未清除但補位後恢復正常 | DB-04 與 API-01 在補位前讀 members，ready=false 會攔截。addMember 不等價於完整加入；createGame 不等價於 ready；Store 直接方法與 B1/B3 各保留其範圍。 |
| 回成功但重送寫入另一筆、拒絕後寫入棋步或訊息 | DB-03、BE-18 首讀棋步數量與原收據；BE-08～BE-12 先讀 savedGame；BE-26～BE-31 用 GET 不會重寫。更低層 addMove 略過原身分與收據，不取代這些案。AD-01 證明雙訪客同爭最後一席；API-02 保護變更輸入。 |
| 畫面靠後一個正常快照自動恢復 | FE-02 在已顯示較新的手數後才送舊快照並於下次狀態之前觀測，FE-01 以發起頁確認至另一頁新回合計時。DB/Service 皆不能代替 DOM。 |


## 測試資料與環境

### 環境

- **資料庫**：MySQL 8.4 隔離容器 `connect_four_test`，以規劃遷移建立資料。每個案例及參數列重置到空業務資料。明確要求重啟者保留同一容器及資料。Store 案以公開連線來源接同一測試庫，隔離執行時不啟 HTTP/Spring 排程。HTTP 整合可用環境配置的臨時埠。雙頁服務用 8194、5194，兩位玩家及房外訪客各用獨立瀏覽情境。
- **時間**：T0 為 UTC 2026-12-13 00:00:00。D3 使用可指定的 UTC 業務時鐘，毫秒比較以表列時間為準。HTTP 啟動入口可註冊時鐘及保留原資料庫，排程是否採用相同時鐘與可否受控仍待驗證。2 秒案用單一實際經過時間基準，雙頁均連線且前景，無額外網路延遲。
- **識別**：小明、小華、小美各一個獨立 Bearer 憑證；每個新請求使用新的合法 UUID 操作 ID。重送指定沿用原請求及操作 ID。以回應捕捉生成的房碼、房 ID、成員 ID 及棋局 ID。Store 直接輸入固定 UUID 結尾 001、002、003、011、021（共同前綴 00000000-0000-4000-8000-000000000），分別是小明、小華、小美、房與棋局，並提供各角色不同的固定 32 位元組憑證摘要及原請求摘要。測試用房碼 `Q7M4PX`。
- **亂數**：可控首手資料列分別指定小明或小華；其餘固定小明先手。瀏覽器流程按畫面識別實際先手，以先手和後手選欄。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席 | 小明等候、無棋局 | T0 以 registerRoom 建立 Q7M4PX | US1 DB-01 之後 |
| Store 雙席空盤 | 小明先手、小華後手 | Store 單席以小華 joinRoom，再以小明及小華 ready | US1 DB-02 之後 |
| Store 一手 | 小明第 1 手欄 1，小華第 2 手 | Store 雙席空盤以小明 play 第 1 手欄 1 | US1 DB-03 之後 |
| HTTP 單席 | 小明等候 | 以小明 POST /api/online/rooms，nickname 為小明 | US1 BE-01 之後 |
| HTTP 雙席 | 小明、小華等候 | HTTP 單席加小華 POST /api/online/rooms/join，nickname 為小華，code 用建房回應 | US1 BE-02 之後 |
| HTTP 空盤 | 小明先手 | HTTP 雙席各 POST /api/online/rooms/{roomId}/ready 一次 | US1 BE-03 之後 |
| HTTP 一手 | 小明第 1 手欄 1，小華第 2 手 | HTTP 空盤以小明 POST /api/online/rooms/{roomId}/moves，turnNumber=1、columnNumber=1 | US1 BE-04 之後 |
| HTTP 首訊 | 小明已送「你好」 | HTTP 一手，以小明對 POST /api/online/rooms/{roomId}/messages 送 messageText=你好 | US3 BE-25 之後 |

局面以各列指定的欄序合法交替重播。座標列由底起，HTTP board 陣列則由頂列起。時間矩陣固定 T0 的小明，5 秒與 30 秒都是包含等於。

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

- 等於／仍為／維持：原始值或指定值深度相同。棋盤 42 格、棋步、收據、訊息清單逐欄比對，清單順序及數量亦相同。僅／至多用項目數與身分斷言。
- 有／顯示為：檢查該值、可見文字、選項或局面。無／不含：對應欄位為空、清單零筆或文字／元素不存在，依觀測指定。停用／鎖盤指欄控制全部不可操作。
- 時間取 UTC，毫秒相減；期限以前／恰到／超過分別用小於／等於／大於。顏色以計算後 RGB 比對指定色碼，字體比對 CSS 的候選序列。

### US1 與朋友從建房玩到終局

#### DB-01 原操作只建立一次房間

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止同身分同操作重送建立另一房。
- **前置條件**：環境段「資料庫」「時間」「識別」「亂數」
- **輸入**：小明於 T0 以 room=011、host=001、暱稱小明、Q7M4PX 和固定摘要執行 registerRoom 兩次。
- **觀測通道**：`OnlineRoomStore.members(房 ID)`；兩次 Admission。
- **預期輸出**：兩次 Admission 的房與成員相同，只有小明有效；回相同 ReceiptData。
- **必須不變**：第一次建立的房碼與席位。
- **預期 Red**：第二次取得新房或收據。
- **需求依據**：FR-001、FR-016

#### DB-02 第二席準備後唯一開局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.joinRoom、ready、savedGame
- **意圖**：防止準備重疊導致第二個棋局。
- **前置條件**：Fixture「Store 單席」。
- **輸入**：小華以 Q7M4PX、002 與其摘要 joinRoom；分別以小明、小華摘要對房 011 ready，並重送小華的原準備。獨立跑小明先手、小華先手兩列。
- **觀測通道**：`OnlineRoomStore.members(房 ID)`；`OnlineRoomStore.savedGame(房 ID)`；ready 回傳。
- **預期輸出**：第一席準備後立即讀 savedGame 為空；雙準備成功與小華重送時的 ready 回傳、其後 savedGame 共用唯一棋局 ID、指定先手，已保存棋步為空。
- **必須不變**：準備與重送期間保持原席位 ID。
- **預期 Red**：重送後棋局 ID 改變。
- **需求依據**：FR-003、FR-016、US1-3

#### DB-03 同一手並行只提交一次

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.play、savedGame
- **意圖**：防止同操作並行重複落子。
- **前置條件**：Fixture「Store 雙席空盤」。
- **輸入**：以小明摘要在 T0 對同一棋局同時提交兩份相同摘要、同一操作 ID 的 play(第 1 手,欄 1)。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)`；兩次 Played。
- **預期輸出**：保存棋步恰為第 1 手欄 1，回相同收據；當前玩家為小華、第 2 手。
- **必須不變**：原棋局 ID。
- **預期 Red**：保存兩手或回合再次變小明。
- **需求依據**：FR-005、FR-016、SC-003

#### DB-04 等候離席清除準備

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.leave、members
- **意圖**：防止補位前留下原準備狀態。
- **前置條件**：Fixture「Store 單席」，小華加入 Q7M4PX；僅小明 ready。
- **輸入**：以小華摘要在 T0 呼叫 leave 房 011。
- **觀測通道**：`OnlineRoomStore.members(房 ID)`立即首讀，然後才可補位。
- **預期輸出**：只有小明，ready=false。
- **必須不變**：小明成員 ID 與席色。
- **預期 Red**：小明仍為 ready=true。
- **需求依據**：FR-007、US1-7

#### AD-01 兩訪客爭最後一席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.joinRoom、members
- **意圖**：防止兩個獨立訪客同時占用最後一席。
- **前置條件**：Fixture「Store 單席」。
- **輸入**：小華（002）與小美（003）各以本人摘要、新操作 ID 及自己的暱稱同時 joinRoom(Q7M4PX)，時間同為 T0。
- **觀測通道**：`OnlineRoomStore.members(房 ID)` 及兩次 joinRoom 的返回結果。
- **預期輸出**：只有一個訪客有成功 Admission，房內恰好小明和該 Admission 的成員 ID，兩人座色不同。
- **必須不變**：小明的成員 ID 與座色。
- **預期 Red**：兩次都回成功或讀到第三席。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-01 房碼由建房回傳

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建房成功卻無法邀請。
- **前置條件**：環境段「資料庫」「時間」「識別」「亂數」
- **輸入**：小明建房，操作 ID 與下列欄位：`nickname=小明`
- **觀測通道**：HTTP 回應。
- **預期輸出**：201，room.code 為非空房碼，status=waiting，僅小明有效；youMemberId 為回應的小明 ID，回應無 Bearer。
- **必須不變**：無，新建房。
- **預期 Red**：201 但 code 空。
- **需求依據**：FR-001、US1-1

#### BE-02 二席准入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止加入時覆蓋原席。
- **前置條件**：Fixture「HTTP 單席」。
- **輸入**：以小華加入，操作 ID 與下列欄位：`code=建房房碼`、`nickname=小華`
- **觀測通道**：HTTP 回應與 `OnlineRoomStore.members(房 ID)`。
- **預期輸出**：201，兩個不同成員 ID、不同座色，共用所建房 ID。
- **必須不變**：小明 ID 及座色。
- **預期 Red**：僅有小華。
- **需求依據**：FR-001、FR-002、US1-1

#### BE-03 同房空盤與指定先手

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止雙方準備後看到不同一局。
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：各用原憑證送一個 operationId，重送小華的同一請求。
- **觀測通道**：原成功與重送的 HTTP 回應及 `OnlineRoomStore.savedGame(房 ID)`。
- **預期輸出**：200；重送 receipt 相同；同一 game.id，棋盤全空，firstMemberId/currentMemberId 為小明，turnNumber=1。
- **必須不變**：兩成員原席位。
- **預期 Red**：重送產生不同 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 合法落子重力及換手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止落子浮在空格。
- **前置條件**：Fixture「HTTP 空盤」。
- **輸入**：小明送 操作 ID 與下列欄位：`gameId=房中棋局`、`turnNumber=1`、`columnNumber=1`
- **觀測通道**：HTTP 回應、`OnlineRoomStore.savedGame(房 ID)`。
- **預期輸出**：200；lastMove.rowNumber=1、columnNumber=1，moveCount=1，turnNumber=2，currentMemberId 為小華；保存唯一第 1 手。
- **必須不變**：其餘 41 格仍空。
- **預期 Red**：rowNumber=2，底格仍為空。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-05 同步識別正確的已確認盤

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止合法對手同步讀到別房棋局。
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：T0 小華用原憑證同步同房。
- **觀測通道**：HTTP 回應。
- **預期輸出**：200，同房同棋局、其 youMemberId 為小華，board 底列第 1 欄為小明座色，moveCount=1、currentMemberId 為小華。
- **必須不變**：已確認的棋步與原座位。
- **預期 Red**：回空盤。
- **需求依據**：FR-004、FR-015、US1-4

#### BE-06 第三席與無效碼遭拒

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止無可加入的房碼獲得成員資格。
- **前置條件**：Fixture「HTTP 雙席」；不存在的房碼用 Q7M4PZ，先確保與生成房碼不同。
- **輸入**：小美用雙席房碼或上述不存在碼，nickname=小美，分列獨立請求。
- **觀測通道**：HTTP 回應，`OnlineRoomStore.members(房 ID)`。
- **預期輸出**：雙席等候房回 409 ROOM_FULL，不存在碼回 404 ROOM_NOT_FOUND。
- **必須不變**：原兩成員、席色及準備不變。
- **預期 Red**：201 及新成員。
- **需求依據**：FR-002、US1-2

#### BE-07 最後離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave、B1 join
- **意圖**：防止關房後舊房碼仍可加入。
- **前置條件**：Fixture「HTTP 單席」。
- **輸入**：小明以原憑證送一個 operationId 離開，原樣重送；小美以原房碼與 nickname=小美加入。
- **觀測通道**：HTTP 離開及加入回應，`OnlineRoomStore.members(房 ID)`。
- **預期輸出**：離開 200，重送原 receipt 且 room=null；加入 404 ROOM_NOT_FOUND，有效席位為空。
- **必須不變**：離開重送的操作結果。
- **預期 Red**：小美加入回 201。
- **需求依據**：FR-002、FR-007、FR-016、US1-7

#### BE-08 非當前玩家落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止非當前玩家請求寫入棋步。
- **前置條件**：Fixture「HTTP 空盤」於 T0 交替依欄序 1 落子。
- **輸入**：小明送 操作 ID 與下列欄位：`gameId=原棋局`、`turnNumber=2`、`columnNumber=2`
- **觀測通道**：HTTP 回應；不先同步，首讀 `OnlineRoomStore.savedGame(房 ID)`。
- **預期輸出**：409，code=WRONG_TURN。
- **必須不變**：第一筆成功觀測記錄的棋步、結果與勝方完全相同。
- **預期 Red**：額外保存一手或結果變更。
- **需求依據**：FR-005、US1-5

#### BE-09 過時手數落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止過時手數請求寫入棋步。
- **前置條件**：Fixture「HTTP 空盤」於 T0 交替依欄序 1 落子。
- **輸入**：小華送 操作 ID 與下列欄位：`gameId=原棋局`、`turnNumber=1`、`columnNumber=2`
- **觀測通道**：HTTP 回應；不先同步，首讀 `OnlineRoomStore.savedGame(房 ID)`。
- **預期輸出**：409，code=STALE_TURN。
- **必須不變**：第一筆成功觀測記錄的棋步、結果與勝方完全相同。
- **預期 Red**：額外保存一手或結果變更。
- **需求依據**：FR-005、US1-5

#### BE-10 欄滿落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止欄滿請求寫入棋步。
- **前置條件**：Fixture「HTTP 空盤」於 T0 交替依欄序 1,1,1,1,1,1 落子。
- **輸入**：小明送 操作 ID 與下列欄位：`gameId=原棋局`、`turnNumber=7`、`columnNumber=1`
- **觀測通道**：HTTP 回應；不先同步，首讀 `OnlineRoomStore.savedGame(房 ID)`。
- **預期輸出**：409，code=COLUMN_FULL。
- **必須不變**：第一筆成功觀測記錄的棋步、結果與勝方完全相同。
- **預期 Red**：額外保存一手或結果變更。
- **需求依據**：FR-005、US1-5

#### BE-11 越界落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止越界請求寫入棋步。
- **前置條件**：Fixture「HTTP 空盤」於 T0 交替依欄序 1 落子。
- **輸入**：小華送 操作 ID 與下列欄位：`gameId=原棋局`、`turnNumber=2`、`columnNumber=0 與 8 各一次`
- **觀測通道**：HTTP 回應；不先同步，首讀 `OnlineRoomStore.savedGame(房 ID)`。
- **預期輸出**：400，code=INVALID_COLUMN。
- **必須不變**：第一筆成功觀測記錄的棋步、結果與勝方完全相同。
- **預期 Red**：額外保存一手或結果變更。
- **需求依據**：FR-005、US1-5

#### BE-12 已終局落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止已終局請求寫入棋步。
- **前置條件**：Fixture「HTTP 空盤」於 T0 交替依欄序 1,2,1,2,1,2,1 落子。
- **輸入**：小華送 操作 ID 與下列欄位：`gameId=原棋局`、`turnNumber=8`、`columnNumber=2`
- **觀測通道**：HTTP 回應；不先同步，首讀 `OnlineRoomStore.savedGame(房 ID)`。
- **預期輸出**：409，code=GAME_FINISHED。
- **必須不變**：第一筆成功觀測記錄的棋步、結果與勝方完全相同。
- **預期 Red**：額外保存一手或結果變更。
- **需求依據**：FR-005、US1-5

#### BE-13 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止最後一手被判成錯誤結果。
- **前置條件**：Fixture「HTTP 空盤」於 T0 依欄序 1,1,2,2,3,3,4 交替完成前 6 手。
- **輸入**：小明送 操作 ID 與下列欄位：`gameId=原棋局`、`turnNumber=7`、`columnNumber=4`
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(房 ID)`；之後雙方各同步一次。
- **預期輸出**：200；第 7 手才終局，result=connect_four、winnerMemberId=小明的 ID，兩頁來源的 game 及終局相同，currentMemberId 和 turnNumber 為 null。
- **必須不變**：前 6 手依原順序與欄位保留。
- **預期 Red**：終局結果或勝方與指定值不同。
- **需求依據**：FR-006、US1-6

#### BE-14 向右上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止最後一手被判成錯誤結果。
- **前置條件**：Fixture「HTTP 空盤」於 T0 依欄序 2,4,1,3,2,4,1,4,4,3,7,5,3 交替完成前 12 手。
- **輸入**：小明送 操作 ID 與下列欄位：`gameId=原棋局`、`turnNumber=13`、`columnNumber=3`
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(房 ID)`；之後雙方各同步一次。
- **預期輸出**：200；第 13 手才終局，result=connect_four、winnerMemberId=小明的 ID，兩頁來源的 game 及終局相同，currentMemberId 和 turnNumber 為 null。
- **必須不變**：前 12 手依原順序與欄位保留。
- **預期 Red**：終局結果或勝方與指定值不同。
- **需求依據**：FR-006、US1-6

#### BE-15 向右下斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止最後一手被判成錯誤結果。
- **前置條件**：Fixture「HTTP 空盤」於 T0 依欄序 2,3,5,1,2,3,7,2,2,4,4,1,3 交替完成前 12 手。
- **輸入**：小明送 操作 ID 與下列欄位：`gameId=原棋局`、`turnNumber=13`、`columnNumber=3`
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(房 ID)`；之後雙方各同步一次。
- **預期輸出**：200；第 13 手才終局，result=connect_four、winnerMemberId=小明的 ID，兩頁來源的 game 及終局相同，currentMemberId 和 turnNumber 為 null。
- **必須不變**：前 12 手依原順序與欄位保留。
- **預期 Red**：終局結果或勝方與指定值不同。
- **需求依據**：FR-006、US1-6

#### BE-16 滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止最後一手被判成錯誤結果。
- **前置條件**：Fixture「HTTP 空盤」於 T0 依欄序 1,5,4,7,4,4,4,5,5,2,6,4,2,6,6,6,7,4,7,7,6,7,3,1,5,3,1,1,7,1,6,1,5,3,3,5,2,2,2,3,2,3 交替完成前 41 手。
- **輸入**：小華送 操作 ID 與下列欄位：`gameId=原棋局`、`turnNumber=42`、`columnNumber=3`
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(房 ID)`；之後雙方各同步一次。
- **預期輸出**：200；第 42 手才終局，result=draw、winnerMemberId=null，兩頁來源的 game 及終局相同，currentMemberId 和 turnNumber 為 null。
- **必須不變**：前 41 手依原順序與欄位保留。
- **預期 Red**：終局結果或勝方與指定值不同。
- **需求依據**：FR-006、US1-6

#### BE-17 滿盤連四優先

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止最後一手被判成錯誤結果。
- **前置條件**：Fixture「HTTP 空盤」於 T0 依欄序 6,7,3,4,7,6,3,5,1,7,7,3,5,5,1,5,4,3,3,1,6,4,5,5,4,4,7,2,7,2,1,3,2,6,2,4,1,6,6,1,2,2 交替完成前 41 手。
- **輸入**：小華送 操作 ID 與下列欄位：`gameId=原棋局`、`turnNumber=42`、`columnNumber=2`
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(房 ID)`；之後雙方各同步一次。
- **預期輸出**：200；第 42 手才終局，result=connect_four、winnerMemberId=小華的 ID，兩頁來源的 game 及終局相同，currentMemberId 和 turnNumber 為 null。
- **必須不變**：前 41 手依原順序與欄位保留。
- **預期 Red**：終局結果或勝方與指定值不同。
- **需求依據**：FR-006、US1-6

#### BE-18 兩份同手 HTTP 重送

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止傳輸層並行重試讓同一手重複提交。
- **前置條件**：Fixture「HTTP 空盤」。
- **輸入**：小明並行送同一 operationId 的兩份 操作 ID 與下列欄位：`gameId=原棋局`、`turnNumber=1`、`columnNumber=1`
- **觀測通道**：兩份回應；`OnlineRoomStore.savedGame(房 ID)`。
- **預期輸出**：兩份 200 且 receipt 一致，保存恰一手，下一手為小華第 2 手。
- **必須不變**：原棋局 ID。
- **預期 Red**：兩份回應造成重複棋步。
- **需求依據**：FR-016、SC-003

#### API-01 等待房釋席後可補位

- **類型**：TDD Slice
- **介面／seam**：B1、B3、D1／join、leave、members
- **意圖**：防止仍開放的房間遺失可用席位。
- **前置條件**：Fixture「HTTP 雙席」；小明透過 ready 準備。
- **輸入**：小華用本人憑證 POST /api/online/rooms/{roomId}/leave，帶新 operationId。唯讀觀測一次後，小美 POST /api/online/rooms/join，nickname=小美、code=原房碼。
- **觀測通道**：離房及加入回應；`OnlineRoomStore.members(房 ID)` 在補位前後各一次。
- **預期輸出**：離房回 200，首讀僅剩小明且 ready=false；加入回 201，小美有不同於小華的 ID 並填補空席。
- **必須不變**：原房碼及小明成員 ID。
- **預期 Red**：小美被拒絕為房滿，或入房前小明仍準備。
- **需求依據**：FR-007、US1-7

#### API-02 原操作 ID 不可改動輸入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止同憑證以相同 ID 改寫原操作。
- **前置條件**：Fixture「HTTP 單席」，保存小明建房的請求與 receipt。
- **輸入**：沿用小明的 Bearer 與原 operationId，POST /api/online/rooms，nickname 改為小明二。
- **觀測通道**：HTTP 回應及 `OnlineRoomStore.members(房 ID)`。
- **預期輸出**：409 OPERATION_CONFLICT；原房仍只有小明。
- **必須不變**：原房及席位 ID、暱稱。
- **預期 Red**：201 並建立另一房。
- **需求依據**：FR-016

#### API-03 無會籍不能準備

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止房外身分改變準備狀態。
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：持小美的原 Bearer 對此房 ready，送新 operationId。
- **觀測通道**：HTTP 回應及 `OnlineRoomStore.members(房 ID)`、`OnlineRoomStore.savedGame(房 ID)`。
- **預期輸出**：403 ROOM_FORBIDDEN；不存在棋局。
- **必須不變**：兩名原成員的準備旗標及席位。
- **預期 Red**：200 且任一席被準備。
- **需求依據**：FR-016

#### API-04 無會籍不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止房外身分送入棋步。
- **前置條件**：Fixture「HTTP 空盤」。
- **輸入**：小美以本人 Bearer 送新 operationId、gameId=原局、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應及 `OnlineRoomStore.savedGame(房 ID)`。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：棋步仍空且結果 in_progress。
- **預期 Red**：保存一手。
- **需求依據**：FR-005、FR-016

#### FE-01 雙頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人及欄按鈕
- **意圖**：防止訪客無法由建房走到同一盤終局。
- **前置條件**：環境段「資料庫」「時間」「識別」「亂數」
- **輸入**：
  1. 小明按「線上雙人」，填暱稱並按「建立房間」。小華從獨立頁填暱稱及該房碼，按「加入房間」。
  2. 小明與小華各按「準備」。
  3. 識別當前先手，先手與後手交替選欄 1、2；逐次操作至手序 1,2,1,2,1,2,1。逐手待發起者確認後觀測雙頁。
- **觀測通道**：雙頁畫面、手數、欄按鈕、回合提示；落子成功確認到對手畫面顯示的經過時間。
- **預期輸出**：
  1. 同房碼且兩名玩家各自分配不同座色。
  2. 同一空棋盤，只有先手可落子。
  3. 每個非終局落子確認起 2 秒內對手看見同一手、新回合與正確欄控制；第 7 手兩頁均顯示先手勝，盤面鎖定。
- **必須不變**：已確認的棋子位置與房碼保留。
- **預期 Red**：兩個頁面看到不同勝方或觀測到舊回合逾 2 秒。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照到達不退版

- **類型**：TDD Slice
- **介面／seam**：F2／欄按鈕與已確認盤畫面
- **意圖**：防止晚到快照回退局面。
- **前置條件**：Fixture「HTTP 一手」；在測試頁以原小華身分觀測。
- **輸入**：先取得一手快照並保留該回應；小華選欄 2，等兩手快照顯示後，交付原保留的一手回應並在任何新回應送達前觀測。
- **觀測通道**：棋盤、手數、兩方欄按鈕。
- **預期輸出**：仍是兩手，各自底格欄 1、2；輪到小明。
- **必須不變**：兩手快照的已確認盤面、手數與回合。
- **預期 Red**：手數退到 1。
- **需求依據**：FR-004、US1-4

#### FE-03 房滿提示

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單與相關畫面
- **意圖**：防止房滿提示行為退化。
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：選「線上雙人」；小美用等候雙席房碼按「加入房間」。
- **觀測通道**：畫面、盤面與欄控制。
- **預期輸出**：顯示「房間已滿」；無席位。
- **必須不變**：既有房間及原席位（有房間的案例）；無，模式盤在輸入中建立（其餘案例）。
- **預期 Red**：畫面缺少上述提示、結果或樣式。
- **需求依據**：FR-002、US1-2

#### FE-04 失效房碼提示

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單與相關畫面
- **意圖**：防止失效房碼提示行為退化。
- **前置條件**：Fixture「HTTP 單席」；小明先離開。
- **輸入**：選「線上雙人」；小美用剛由最後成員離開的房碼按「加入房間」。
- **觀測通道**：畫面、盤面與欄控制。
- **預期輸出**：顯示「找不到房間，或房碼已失效」。
- **必須不變**：既有房間及原席位（有房間的案例）；無，模式盤在輸入中建立（其餘案例）。
- **預期 Red**：畫面缺少上述提示、結果或樣式。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-05 同機雙人保留

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單與相關畫面
- **意圖**：防止同機雙人保留行為退化。
- **前置條件**：環境段「資料庫」「時間」「識別」「亂數」；從首頁開始。
- **輸入**：選「同機雙人」；選欄 1、欄 2。
- **觀測通道**：畫面、盤面與欄控制。
- **預期輸出**：底列欄 1 與欄 2 顏色不同，紅黃交替。
- **必須不變**：既有房間及原席位（有房間的案例）；無，模式盤在輸入中建立（其餘案例）。
- **預期 Red**：畫面缺少上述提示、結果或樣式。
- **需求依據**：FR-017、US1-8

#### FE-06 人機模式保留

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單與相關畫面
- **意圖**：防止人機模式保留行為退化。
- **前置條件**：環境段「資料庫」「時間」「識別」「亂數」；從首頁開始。
- **輸入**：選「人機對戰」；玩家選欄 1。
- **觀測通道**：畫面、盤面與欄控制。
- **預期輸出**：玩家棋落底格，接著只增加一顆電腦合法棋。
- **必須不變**：既有房間及原席位（有房間的案例）；無，模式盤在輸入中建立（其餘案例）。
- **預期 Red**：畫面缺少上述提示、結果或樣式。
- **需求依據**：FR-017、US1-8

#### FE-07 線上盤面樣式

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單與相關畫面
- **意圖**：防止線上盤面樣式行為退化。
- **前置條件**：環境段「資料庫」「時間」「識別」「亂數」；Fixture「HTTP 雙席」。
- **輸入**：選「線上雙人」；兩席準備並各落一手。
- **觀測通道**：畫面、盤面與欄控制。
- **預期輸出**：背景 #0B1630、棋色 #F76472 與 #FFD15C，字體 system-ui, -apple-system, BlinkMacSystemFont, sans-serif，各合法欄可聚焦。
- **必須不變**：既有房間及原席位（有房間的案例）；無，模式盤在輸入中建立（其餘案例）。
- **預期 Red**：畫面缺少上述提示、結果或樣式。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### DB-05 同步只在期限內續期

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止到期原憑證重設最後在線時間。
- **前置條件**：Fixture「Store 一手」；在 T0+28 秒以小華同步，先用獨立 Store，同時停掉其他同步及 HTTP。
- **輸入**：小明以原摘要對房 011 sync；分別在 T0+29.999、+30、+30.001 秒執行，以獨立房重建每列。
- **觀測通道**：`OnlineRoomStore.members(房 ID)`與 `OnlineRoomStore.savedGame(房 ID)` 於請求返回後首讀；同步回傳。
- **預期輸出**：29.999 秒：小明最後在線更新到該時刻，雙方恢復行棋。30 與 30.001 秒：小明到期，保存 timeout、小華勝，原身分可讀裁定。
- **必須不變**：小華的最後在線仍是 T0+28 秒，原第 1 手與棋局 ID 不變；到期列小明時間仍為 T0。
- **預期 Red**：到期列小明時間被改成請求時刻。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-3、US2-4

#### DB-06 暫離門檻鎖住在線者行棋

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、members、savedGame
- **意圖**：防止未同步的落子越過暫離門檻。
- **前置條件**：Fixture「Store 一手」；無 HTTP/排程；小華在 T0+4 秒同步，輪到小華。
- **輸入**：小華以原摘要送 play 第 2 手欄 2，時間分別是 T0+4.999、+5、+5.001 秒。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)`與 `OnlineRoomStore.members(房 ID)` 首讀。
- **預期輸出**：4.999 秒保存第 2 手。5 與 5.001 秒暫停拒絕，只保存第 1 手，result=in_progress。
- **必須不變**：兩人最後在線仍為 T0、T0+4 秒。
- **預期 Red**：5 秒列保存第 2 手。
- **需求依據**：FR-009、FR-010、US2-2

#### DB-07 到期碰到在線玩家落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止 到期碰到在線玩家落子 時留下錯誤的已保存裁定。
- **前置條件**：Fixture「Store 一手」；小華同步於 T0+28 秒；測試不啟 HTTP、排程或其他寫入者。
- **輸入**：play(房 011、小華憑證摘要、新操作及請求摘要、原棋局 ID、手數 2、欄 2、T0+30 秒)。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)` 與 `OnlineRoomStore.members(房 ID)` 在返回或拒絕後立即首讀，期間不做同步。
- **預期輸出**：拒絕落子，保存 timeout、小華勝。 兩人仍各保留原席。
- **必須不變**：已確認第 1 手與棋局 ID；兩人 lastSeenAt 與操作前相同。
- **預期 Red**：只拒絕但首讀 in_progress。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### DB-08 到期者嘗試落子遇在線對手

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止 到期者嘗試落子遇在線對手 時留下錯誤的已保存裁定。
- **前置條件**：Fixture「Store 一手」；小明同步於 T0+28 秒；測試不啟 HTTP、排程或其他寫入者。
- **輸入**：play(房 011、小華憑證摘要、新操作及請求摘要、原棋局 ID、手數 2、欄 2、T0+30 秒)。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)` 與 `OnlineRoomStore.members(房 ID)` 在返回或拒絕後立即首讀，期間不做同步。
- **預期輸出**：拒絕落子，保存 timeout、小明勝。 兩人仍各保留原席。
- **必須不變**：已確認第 1 手與棋局 ID；兩人 lastSeenAt 與操作前相同。
- **預期 Red**：只拒絕但首讀 in_progress。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### DB-09 到期者嘗試落子遇暫離對手

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止 到期者嘗試落子遇暫離對手 時留下錯誤的已保存裁定。
- **前置條件**：Fixture「Store 一手」；小明同步於 T0+20 秒；測試不啟 HTTP、排程或其他寫入者。
- **輸入**：play(房 011、小華憑證摘要、新操作及請求摘要、原棋局 ID、手數 2、欄 2、T0+30 秒)。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)` 與 `OnlineRoomStore.members(房 ID)` 在返回或拒絕後立即首讀，期間不做同步。
- **預期輸出**：拒絕落子，保存結果維持 in_progress（等候）。 兩人仍各保留原席。
- **必須不變**：已確認第 1 手與棋局 ID；兩人 lastSeenAt 與操作前相同。
- **預期 Red**：第 2 手被保存或先把對手判勝。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### DB-10 雙方到期仍送落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止 雙方到期仍送落子 時留下錯誤的已保存裁定。
- **前置條件**：Fixture「Store 一手」；兩人均未再同步；測試不啟 HTTP、排程或其他寫入者。
- **輸入**：play(房 011、小華憑證摘要、新操作及請求摘要、原棋局 ID、手數 2、欄 2、T0+30 秒)。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)` 與 `OnlineRoomStore.members(房 ID)` 在返回或拒絕後立即首讀，期間不做同步。
- **預期輸出**：拒絕落子，保存 void、無勝方。 兩人仍各保留原席。
- **必須不變**：已確認第 1 手與棋局 ID；兩人 lastSeenAt 與操作前相同。
- **預期 Red**：只拒絕但首讀 in_progress。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### DB-11 仍在線者離房前先保存逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止 仍在線者離房前先保存逾時勝 時留下錯誤的已保存裁定。
- **前置條件**：Fixture「Store 一手」；小華同步於 T0+28 秒；測試不啟 HTTP、排程或其他寫入者。
- **輸入**：leave(房 011、小華憑證摘要、新操作及請求摘要、時鐘 T0+30 秒)。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)` 與 `OnlineRoomStore.members(房 ID)` 在返回或拒絕後立即首讀，期間不做同步。
- **預期輸出**：離房仍保留 timeout、小華勝。 小華已無有效席位。
- **必須不變**：已確認第 1 手與棋局 ID；小明時間完全相同。
- **預期 Red**：保存 resignation、小明勝。
- **需求依據**：FR-010、FR-016、US2-4、FR-008、US2-1

#### DB-12 暫離但仍具資格者離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止 暫離但仍具資格者離房 時留下錯誤的已保存裁定。
- **前置條件**：Fixture「Store 一手」；小華同步於 T0+20 秒；測試不啟 HTTP、排程或其他寫入者。
- **輸入**：leave(房 011、小華憑證摘要、新操作及請求摘要、時鐘 T0+30 秒)。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)` 與 `OnlineRoomStore.members(房 ID)` 在返回或拒絕後立即首讀，期間不做同步。
- **預期輸出**：離房判 resignation、小明勝。 小華已無有效席位。
- **必須不變**：已確認第 1 手與棋局 ID；小明時間完全相同。
- **預期 Red**：離房沒有保存終局。
- **需求依據**：FR-010、FR-016、US2-4、FR-008、US2-1

#### DB-13 到期者離房遇在線對手

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止 到期者離房遇在線對手 時留下錯誤的已保存裁定。
- **前置條件**：Fixture「Store 一手」；小明同步於 T0+28 秒；測試不啟 HTTP、排程或其他寫入者。
- **輸入**：leave(房 011、小華憑證摘要、新操作及請求摘要、時鐘 T0+30 秒)。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)` 與 `OnlineRoomStore.members(房 ID)` 在返回或拒絕後立即首讀，期間不做同步。
- **預期輸出**：拒絕離房，保存 timeout、小明勝。 兩人仍各保留原席。
- **必須不變**：已確認第 1 手與棋局 ID；兩人 lastSeenAt 與操作前相同。
- **預期 Red**：只拒絕但首讀 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-14 到期者離房遇未到期暫離對手

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止 到期者離房遇未到期暫離對手 時留下錯誤的已保存裁定。
- **前置條件**：Fixture「Store 一手」；小明同步於 T0+20 秒；測試不啟 HTTP、排程或其他寫入者。
- **輸入**：leave(房 011、小華憑證摘要、新操作及請求摘要、時鐘 T0+30 秒)。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)` 與 `OnlineRoomStore.members(房 ID)` 在返回或拒絕後立即首讀，期間不做同步。
- **預期輸出**：拒絕離房，保存結果維持 in_progress（等候）。 兩人仍各保留原席。
- **必須不變**：已確認第 1 手與棋局 ID；兩人 lastSeenAt 與操作前相同。
- **預期 Red**：拒絕後已出現勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-15 到期者離房遇雙到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止 到期者離房遇雙到期 時留下錯誤的已保存裁定。
- **前置條件**：Fixture「Store 一手」；兩人均未再同步；測試不啟 HTTP、排程或其他寫入者。
- **輸入**：leave(房 011、小華憑證摘要、新操作及請求摘要、時鐘 T0+30 秒)。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)` 與 `OnlineRoomStore.members(房 ID)` 在返回或拒絕後立即首讀，期間不做同步。
- **預期輸出**：拒絕離房，保存 void、無勝方。 兩人仍各保留原席。
- **必須不變**：已確認第 1 手與棋局 ID；兩人 lastSeenAt 與操作前相同。
- **預期 Red**：只拒絕但首讀 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-16 最後具資格玩家返回才裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止等待中過早裁定或把到期者續期。
- **前置條件**：Fixture「Store 一手」；小華於 T0+10 秒同步；不啟 HTTP、排程或其他寫入者。
- **輸入**：T0+30 秒小明用原摘要 sync；T0+39.999 秒小華用原摘要 sync，兩次都在房 011。
- **觀測通道**：每次返回後即讀 `OnlineRoomStore.savedGame(房 ID)` 與 `OnlineRoomStore.members(房 ID)`，並觀測 sync 回傳。
- **預期輸出**：第一次 paused、in_progress、無勝方，小明仍 T0。第二次保存 timeout、小華勝，小華時間更新到 39.999 秒。
- **必須不變**：原棋步及小明最後在線。
- **預期 Red**：第一次 sync 就有勝方或小明時間被更新。
- **需求依據**：FR-010、FR-011、US2-4

#### DB-17 定時評估保存雙到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame
- **意圖**：防止沒有同步觸發時無法獨立作廢。
- **前置條件**：Fixture「Store 一手」；兩人均未再同步，未啟 HTTP 及排程。
- **輸入**：T0+30 秒明確呼叫 assessRooms(Clock)。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)`與 `OnlineRoomStore.members(房 ID)` 首讀。
- **預期輸出**：保存 void、無勝方。
- **必須不變**：兩人原最後在線 T0、原第 1 手。
- **預期 Red**：首讀結果仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-18 終局後離房保留先前裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame
- **意圖**：防止終局在離房時被覆蓋。
- **前置條件**：Fixture「Store 雙席空盤」；T0 依欄序 1,2,1,2,1,2,1 完成小明直連四。
- **輸入**：以小明摘要及新操作 ID 在 T0 離房。
- **觀測通道**：`OnlineRoomStore.savedGame(房 ID)`與 `OnlineRoomStore.members(房 ID)`。
- **預期輸出**：小明已離房；原 connect_four、小明勝。
- **必須不變**：原七手及原勝方。
- **預期 Red**：離房後變成 resignation 或勝方變成小華。
- **需求依據**：FR-008、FR-015、FR-016

#### RT-01 等待到第二席到期才作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、assessRooms、members、savedGame
- **意圖**：防止第一次逾期同步錯誤續期，導致錯過第二位的到期裁定。
- **前置條件**：Fixture「Store 一手」，小華 T0+10 秒同步，其他寫入者都未啟動。
- **輸入**：小明於 T0+30 秒以原摘要 sync；小華未返回。於 T0+39.999 秒和 T0+40 秒各一次呼叫 assessRooms。
- **觀測通道**：每次呼叫後首讀 `OnlineRoomStore.savedGame(房 ID)` 與 `OnlineRoomStore.members(房 ID)`，比對第一次同步回傳。
- **預期輸出**：30 秒同步回 paused。39.999 秒 savedGame.result 為 in_progress；40 秒等於小華期限時保存 void，無勝方。
- **必須不變**：小明時間 T0、小華 T0+10 秒、原第 1 手。
- **預期 Red**：只要小明錯誤續期，40 秒仍非 void。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-19 在線對手看到移動遭拒與逾時結果

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止在線對手看到移動遭拒與逾時結果行為不成立。
- **前置條件**：Fixture「HTTP 一手」；小華在 T0+28 秒同步，輪到小華。
- **輸入**：T0+30 秒小華送 gameId=原棋局、turnNumber=2、columnNumber=2 及新 operationId。
- **觀測通道**：HTTP 回應；先讀 `OnlineRoomStore.savedGame(房 ID)` 及 `OnlineRoomStore.members(房 ID)`，再作案例明列的狀態同步。
- **預期輸出**：回拒絕，保存 timeout、小華勝；其後小華同步也讀到相同結果。
- **必須不變**：原第 1 手以及同步前的兩個在線時間。
- **預期 Red**：HTTP 回成功或保存第二手。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-20 到期原身分無法用離房改判

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止到期原身分無法用離房改判行為不成立。
- **前置條件**：Fixture「HTTP 一手」；小明在 T0+28 秒同步。
- **輸入**：T0+30 秒小華以原憑證及新 operationId 離房。
- **觀測通道**：HTTP 回應；先讀 `OnlineRoomStore.savedGame(房 ID)` 及 `OnlineRoomStore.members(房 ID)`，再作案例明列的狀態同步。
- **預期輸出**：403 RECONNECT_EXPIRED；小明其後同步可見 timeout、小明勝。
- **必須不變**：第 1 手、兩有效席位與同步前在線時間。
- **預期 Red**：收到成功離房或原席消失。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-21 原憑證服務重啟後續局

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止原憑證服務重啟後續局行為不成立。
- **前置條件**：Fixture「HTTP 一手」；雙方原分頁及同測試庫保留。
- **輸入**：T0+5 秒關閉 HTTP，再啟用相同測試庫；T0+6 秒小明與小華各送原憑證同步。
- **觀測通道**：HTTP 回應；先讀 `OnlineRoomStore.savedGame(房 ID)` 及 `OnlineRoomStore.members(房 ID)`，再作案例明列的狀態同步。
- **預期輸出**：兩次 200；第二次回 playing，room.id、game.id、youMemberId 可與重啟前原資料對應，手數 1，輪到小華，result=in_progress。
- **必須不變**：原落點、原席色及房碼。
- **預期 Red**：重啟後變成空盤或換席。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-22 房碼不能接管原座

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止房碼不能接管原座行為不成立。
- **前置條件**：Fixture「HTTP 一手」；小明的原頁暫離；小美只持已知房 ID 及房碼，仍用自己憑證。
- **輸入**：T0+5 秒小美 POST /api/online/rooms/join，nickname=小明、code=原房碼；之後小美對原房同步。
- **觀測通道**：HTTP 回應；先讀 `OnlineRoomStore.savedGame(房 ID)` 及 `OnlineRoomStore.members(房 ID)`，再作案例明列的狀態同步。
- **預期輸出**：加入拒絕，sync 403 ROOM_FORBIDDEN，無快照。
- **必須不變**：原兩席及原第 1 手。
- **預期 Red**：sync 回 200 並提供原席。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-23 對局主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止對局主動離開判認輸行為不成立。
- **前置條件**：Fixture「HTTP 一手」；雙方在 T0、皆在線。
- **輸入**：小明用原憑證送新 operationId，接著原樣重送。
- **觀測通道**：HTTP 回應；先讀 `OnlineRoomStore.savedGame(房 ID)` 及 `OnlineRoomStore.members(房 ID)`，再作案例明列的狀態同步。
- **預期輸出**：兩次 200，原 receipt 一致，保存 resignation、小華勝，留房的小華同步可見終局。
- **必須不變**：原第 1 手與原棋局 ID。
- **預期 Red**：小華同步仍可落子。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-24 兩席均到期作廢的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止兩席均到期作廢的 HTTP 結果行為不成立。
- **前置條件**：Fixture「HTTP 一手」；兩席自 T0 都未再同步。
- **輸入**：T0+30 秒任一原身分同步，再由另一原身分同步。
- **觀測通道**：HTTP 回應；先讀 `OnlineRoomStore.savedGame(房 ID)` 及 `OnlineRoomStore.members(房 ID)`，再作案例明列的狀態同步。
- **預期輸出**：兩次 200，finished、void、無勝方、canAct=false。
- **必須不變**：第 1 手與兩席時間 T0。
- **預期 Red**：任一方恢復遊戲或勝方存在。
- **需求依據**：FR-010、US2-4

#### API-05 無會籍不能離房

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止房外身分裁定對局。
- **前置條件**：Fixture「HTTP 一手」，在 T0 雙方均在線。
- **輸入**：小美用本人 Bearer 送新 operationId 到離房路徑。
- **觀測通道**：HTTP 回應及 `OnlineRoomStore.savedGame(房 ID)`、`OnlineRoomStore.members(房 ID)`。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：棋步、兩人席位、結果及最後在線時間。
- **預期 Red**：200 或首讀出現認輸結果。
- **需求依據**：FR-008、FR-016

#### IT-01 到期當前玩家的落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止 HTTP 的原身分請求走錯期限分支。
- **前置條件**：Fixture「HTTP 一手」；小明在 T0+28 秒同步，只有小華到期且原輪到小華。 停止瀏覽器輪詢。
- **輸入**：小華在 T0+30 秒送新 operationId、gameId=原局、turnNumber=2、columnNumber=2。
- **觀測通道**：HTTP 回應後立即以 `OnlineRoomStore.savedGame(房 ID)` 和 `OnlineRoomStore.members(房 ID)` 首讀，不先送 sync。
- **預期輸出**：403 RECONNECT_EXPIRED；原局終局應為 timeout、小明勝。
- **必須不變**：原第 1 手與其餘可讀席位最後在線時間。
- **預期 Red**：HTTP 成功或 savedGame 有第 2 手。
- **需求依據**：FR-010、FR-016、US2-4

#### IT-02 暫離的合法行棋者不能趁對手到期落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止 HTTP 的原身分請求走錯期限分支。
- **前置條件**：Fixture「HTTP 一手」；小華在 T0+20 秒同步；到 T0+30 秒小華仍具資格但已暫離，小明到期。 停止瀏覽器輪詢。
- **輸入**：小華在 T0+30 秒送新 operationId、gameId=原局、turnNumber=2、columnNumber=2。
- **觀測通道**：HTTP 回應後立即以 `OnlineRoomStore.savedGame(房 ID)` 和 `OnlineRoomStore.members(房 ID)` 首讀，不先送 sync。
- **預期輸出**：拒絕，維持等待與原結果 in_progress。
- **必須不變**：原第 1 手與其餘可讀席位最後在線時間。
- **預期 Red**：保存第 2 手或提早決定勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### IT-03 在線勝方在對手到期時離房

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止 HTTP 的原身分請求走錯期限分支。
- **前置條件**：Fixture「HTTP 一手」；小華在 T0+28 秒同步，對手小明到期前無其他命令。 停止瀏覽器輪詢。
- **輸入**：小華在 T0+30 秒以原 Bearer 送新 operationId 離房。
- **觀測通道**：HTTP 回應後立即以 `OnlineRoomStore.savedGame(房 ID)` 和 `OnlineRoomStore.members(房 ID)` 首讀，不先送 sync。
- **預期輸出**：200，小華已離席，首次讀回應保存 timeout、小華勝。
- **必須不變**：原第 1 手與其餘可讀席位最後在線時間。
- **預期 Red**：已保存結果變成 resignation、小明勝。
- **需求依據**：FR-010、FR-016、US2-4

#### IT-04 非同步命令不會替暫離成員報到

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止 HTTP 的原身分請求走錯期限分支。
- **前置條件**：Fixture「HTTP 一手」；小華在 T0+20 秒同步，小明未再次同步。 停止瀏覽器輪詢。
- **輸入**：T0+30 秒小華以原 Bearer 送新 operationId 離房。
- **觀測通道**：HTTP 回應後立即以 `OnlineRoomStore.savedGame(房 ID)` 和 `OnlineRoomStore.members(房 ID)` 首讀，不先送 sync。
- **預期輸出**：200，小華已離席，保存 resignation、小明勝。
- **必須不變**：原第 1 手與其餘可讀席位最後在線時間。
- **預期 Red**：把小華當作同步返回而保存 timeout、小華勝。
- **需求依據**：FR-010、FR-016、US2-4

#### FE-08 一手棋局斷線返回與逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／欄按鈕、頁面重整及等待重連
- **意圖**：防止斷線路徑遺失原座位與已確認盤。
- **前置條件**：環境段「資料庫」「時間」「識別」「亂數」；另開兩個獨立頁；兩個分支各自新房。
- **輸入**：
  1. 小明建房、小華持房碼加入；各按準備，由先手選欄 1。
  2. 隔離先手頁的網路。從該方最後成功同步算到第 5 秒，另一頁維持同步，觀測其欄按鈕。
  3. 以獨立房跑兩分支：先手第 29 秒恢復連線並重整原頁；或等到第 30 秒且對手持續在線，再恢復原頁。
- **觀測通道**：雙頁可見的房碼、席位、棋子、手數、回合、鎖盤及結果。
- **預期輸出**：
  1. 兩頁收到同一個第 1 手，同一房與不同座。
  2. 對手畫面顯示「等待重連」，該方雖輪到仍無可用欄。
  3. 29 秒分支原房原席、手數 1，輪到對手；30 秒分支對手勝、盤面鎖定，逾期原方不能續局。
- **必須不變**：各自房碼及第 1 手位置。
- **預期 Red**：期限內換席或到期後原方仍可落子。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3、US2-4

#### FE-09 認輸結果提示與停手

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止認輸後對手仍可落子。
- **前置條件**：Fixture「HTTP 一手」；同房兩頁用原憑證開啟，均在線。
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華畫面及欄按鈕。
- **預期輸出**：顯示「小華獲勝。小明已認輸」且全部欄停用。
- **必須不變**：原第 1 手。
- **預期 Red**：對手仍可操作欄按鈕。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-25 一筆房內訊息保存純文字

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止成功發訊後讀不到原文。
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：T0+2 秒小明傳 操作 ID 與下列欄位：`messageText=你好`
- **觀測通道**：HTTP 回應，兩名原成員各 GET；POST 返回後、GET 前先讀成員時間，GET 返回後再讀；`OnlineRoomStore.savedGame(房 ID)` 與 `OnlineRoomStore.members(房 ID)` 首讀。
- **預期輸出**：200；兩方清單恰有 sequenceNumber=1、nickname=小明、messageText=你好。
- **必須不變**：已確認棋步、輪替及雙方最後在線皆為 T0。
- **預期 Red**：GET 清單為空或文字被改寫。
- **需求依據**：FR-010、FR-012、FR-015、US3-1

#### BE-26 房外讀訊息遭拒

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房外讀訊息請求越過房內訊息限制。
- **前置條件**：Fixture「HTTP 首訊」。
- **輸入**：小美使用本人的憑證，無 body。
- **觀測通道**：HTTP 回應；小明再以 GET /api/online/rooms/{roomId}/messages 讀取。
- **預期輸出**：403，code=ROOM_FORBIDDEN，錯誤回應無房內訊息。
- **必須不變**：原「你好」仍唯一且序號 1。
- **預期 Red**：多一筆訊息或向訪客回傳「你好」。
- **需求依據**：FR-013、US3-2、FR-016

#### BE-27 房外發訊息遭拒

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止房外發訊息請求越過房內訊息限制。
- **前置條件**：Fixture「HTTP 首訊」。
- **輸入**：小美使用本人的憑證，messageText=偷看及新 operationId。
- **觀測通道**：HTTP 回應；小明再以 GET /api/online/rooms/{roomId}/messages 讀取。
- **預期輸出**：403，code=ROOM_FORBIDDEN，錯誤回應無房內訊息。
- **必須不變**：原「你好」仍唯一且序號 1。
- **預期 Red**：多一筆訊息或向訪客回傳「你好」。
- **需求依據**：FR-013、US3-2、FR-016

#### BE-28 純空白遭拒

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止純空白請求越過房內訊息限制。
- **前置條件**：Fixture「HTTP 首訊」。
- **輸入**：小華使用本人的憑證，messageText 為兩個 U+0020及新 operationId。
- **觀測通道**：HTTP 回應；小明再以 GET /api/online/rooms/{roomId}/messages 讀取。
- **預期輸出**：400，code=MESSAGE_BLANK，錯誤回應無房內訊息。
- **必須不變**：原「你好」仍唯一且序號 1。
- **預期 Red**：多一筆訊息或向訪客回傳「你好」。
- **需求依據**：FR-013、US3-2

#### BE-29 超過 100 個碼位遭拒

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止超過 100 個碼位請求越過房內訊息限制。
- **前置條件**：Fixture「HTTP 首訊」。
- **輸入**：小華使用本人的憑證，messageText 為 😀 重複 101 次及新 operationId。
- **觀測通道**：HTTP 回應；小明再以 GET /api/online/rooms/{roomId}/messages 讀取。
- **預期輸出**：400，code=MESSAGE_TOO_LONG，錯誤回應無房內訊息。
- **必須不變**：原「你好」仍唯一且序號 1。
- **預期 Red**：多一筆訊息或向訪客回傳「你好」。
- **需求依據**：FR-013、US3-2

#### BE-30 100 個 Unicode 碼位內可傳送

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止以 UTF-16 長度誤拒合法訊息。
- **前置條件**：Fixture「HTTP 首訊」；每列獨立重建。
- **輸入**：小華送 😀 重複 1、99、100 次，各列用新 operationId。
- **觀測通道**：HTTP 回應、GET /api/online/rooms/{roomId}/messages。
- **預期輸出**：各列 200，第二筆 sequenceNumber=2 且文字與送入碼位序列完全一致。
- **必須不變**：第一筆「你好」及發訊者、序號。
- **預期 Red**：100 個碼位回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013

#### BE-31 訊息重送只寫一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止相同訊息操作重送新增第二筆。
- **前置條件**：Fixture「HTTP 首訊」。
- **輸入**：小華同時兩次送 messageText=收到，使用相同 operationId；確認後再原樣重送一次。
- **觀測通道**：三筆 HTTP 回應及 GET /api/online/rooms/{roomId}/messages。
- **預期輸出**：三筆 200且 receipt 相同；訊息依序恰為小明「你好」、小華「收到」，序號 1、2。
- **必須不變**：第一筆內容、發訊者與序號。
- **預期 Red**：重複「收到」或原序號改變。
- **需求依據**：FR-012、FR-016、US3-1

#### BE-32 在線成員發送時對手到期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止發訊操作在重連期限邊界違反席位資格。
- **前置條件**：Fixture「HTTP 首訊」在 T0 建立；小華 T0+28 秒同步，隔離兩個前景頁的自動同步。
- **輸入**：小華在 T0+30 秒以其原 Bearer 送 操作 ID 與下列欄位：`messageText=還在嗎`
- **觀測通道**：HTTP 回應，立刻 `OnlineRoomStore.savedGame(房 ID)`、`OnlineRoomStore.members(房 ID)` 並由仍具讀取資格的原席 GET /api/online/rooms/{roomId}/messages；首次觀測前不送 sync；若排程先後無法控制，本案的保存觀測不作提交者歸因。
- **預期輸出**：200，新增一筆；第二筆序號 2，作者及文字與請求相符。 首讀可見的已保存結果應為 timeout、小華勝。
- **必須不變**：原棋步、原訊息及雙方最後在線。
- **預期 Red**：到期成員訊息被保存，或發訊者的在線時間變成 T0+30 秒。
- **需求依據**：FR-010、FR-012、FR-016、US2-4、US3-1

#### BE-33 仍具資格的暫離成員發送時對手到期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止發訊操作在重連期限邊界違反席位資格。
- **前置條件**：Fixture「HTTP 首訊」在 T0 建立；小華 T0+20 秒同步，隔離兩個前景頁的自動同步。
- **輸入**：小華在 T0+30 秒以其原 Bearer 送 操作 ID 與下列欄位：`messageText=還在嗎`
- **觀測通道**：HTTP 回應，立刻 `OnlineRoomStore.savedGame(房 ID)`、`OnlineRoomStore.members(房 ID)` 並由仍具讀取資格的原席 GET /api/online/rooms/{roomId}/messages；首次觀測前不送 sync；若排程先後無法控制，本案的保存觀測不作提交者歸因。
- **預期輸出**：200，新增一筆；第二筆序號 2，作者及文字與請求相符。 首讀可見的已保存結果應為 in_progress、無勝方，等待。
- **必須不變**：原棋步、原訊息及雙方最後在線。
- **預期 Red**：到期成員訊息被保存，或發訊者的在線時間變成 T0+30 秒。
- **需求依據**：FR-010、FR-012、FR-016、US2-4、US3-1

#### BE-34 到期成員發送時對手在線

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止發訊操作在重連期限邊界違反席位資格。
- **前置條件**：Fixture「HTTP 首訊」在 T0 建立；小華 T0+28 秒同步，隔離兩個前景頁的自動同步。
- **輸入**：小明在 T0+30 秒以其原 Bearer 送 操作 ID 與下列欄位：`messageText=還在嗎`
- **觀測通道**：HTTP 回應，立刻 `OnlineRoomStore.savedGame(房 ID)`、`OnlineRoomStore.members(房 ID)` 並由仍具讀取資格的原席 GET /api/online/rooms/{roomId}/messages；首次觀測前不送 sync；若排程先後無法控制，本案的保存觀測不作提交者歸因。
- **預期輸出**：403 RECONNECT_EXPIRED；清單仍只有「你好」。 首讀可見的已保存結果應為 timeout、小華勝。
- **必須不變**：原棋步、原訊息及雙方最後在線。
- **預期 Red**：到期成員訊息被保存，或發訊者的在線時間變成 T0+30 秒。
- **需求依據**：FR-010、FR-012、FR-016、US2-4、US3-1

#### BE-35 到期成員發送時對手暫離

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止發訊操作在重連期限邊界違反席位資格。
- **前置條件**：Fixture「HTTP 首訊」在 T0 建立；小華 T0+20 秒同步，隔離兩個前景頁的自動同步。
- **輸入**：小明在 T0+30 秒以其原 Bearer 送 操作 ID 與下列欄位：`messageText=還在嗎`
- **觀測通道**：HTTP 回應，立刻 `OnlineRoomStore.savedGame(房 ID)`、`OnlineRoomStore.members(房 ID)` 並由仍具讀取資格的原席 GET /api/online/rooms/{roomId}/messages；首次觀測前不送 sync；若排程先後無法控制，本案的保存觀測不作提交者歸因。
- **預期輸出**：403 RECONNECT_EXPIRED；清單仍只有「你好」。 首讀可見的已保存結果應為 in_progress、無勝方，等待。
- **必須不變**：原棋步、原訊息及雙方最後在線。
- **預期 Red**：到期成員訊息被保存，或發訊者的在線時間變成 T0+30 秒。
- **需求依據**：FR-010、FR-012、FR-016、US2-4、US3-1

#### BE-36 兩人均到期時發送

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、savedGame、members
- **意圖**：防止發訊操作在重連期限邊界違反席位資格。
- **前置條件**：Fixture「HTTP 首訊」在 T0 建立；兩人均未再同步，隔離兩個前景頁的自動同步。
- **輸入**：小明在 T0+30 秒以其原 Bearer 送 操作 ID 與下列欄位：`messageText=還在嗎`
- **觀測通道**：HTTP 回應，立刻 `OnlineRoomStore.savedGame(房 ID)`、`OnlineRoomStore.members(房 ID)` 並由仍具讀取資格的原席 GET /api/online/rooms/{roomId}/messages；首次觀測前不送 sync；若排程先後無法控制，本案的保存觀測不作提交者歸因。
- **預期輸出**：403 RECONNECT_EXPIRED；清單仍只有「你好」。 首讀可見的已保存結果應為 void、無勝方。
- **必須不變**：原棋步、原訊息及雙方最後在線。
- **預期 Red**：到期成員訊息被保存，或發訊者的在線時間變成 T0+30 秒。
- **需求依據**：FR-010、FR-012、FR-016、US2-4、US3-1

#### BE-37 同庫重啟後續接棋局與有序聊天

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／POST /api/online/rooms/{roomId}/sync、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止服務重啟遺失已確認訊息。
- **前置條件**：Fixture「HTTP 首訊」；小華在 T0 送 messageText=收到。
- **輸入**：T0+5 秒停啟 HTTP，保留同一容器及原頁憑證；T0+6 秒兩位玩家各同步，並 GET 原房訊息。
- **觀測通道**：sync 與 GET 回應。
- **預期輸出**：原 room.id、原兩席、原 game.id、第 1 手欄 1、moveCount=1、輪到小華，兩方訊息依序為小明「你好」、小華「收到」。
- **必須不變**：房碼、原席、棋步、消息序號及內容。
- **預期 Red**：第二筆漏掉或順序顛倒。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### CX-01 已完成棋局與訊息跨重啟

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／POST /api/online/rooms/{roomId}/sync、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止重啟後用空局或預設結果取代已確認終局。
- **前置條件**：Fixture「HTTP 首訊」。在 T0 小華送 messageText=收到，接著從既有欄 1 按欄序 2,1,2,1,2,1 合法交替完成。
- **輸入**：在 T0+2 秒關閉再啟原測試庫的 HTTP，兩位原成員於 T0+3 秒各同步及 GET。
- **觀測通道**：同步、GET 與 `OnlineRoomStore.savedGame(房 ID)`。
- **預期輸出**：同房同席同棋局；7 手完整、result=connect_four、winnerMemberId 為小明；訊息恰為小明「你好」、小華「收到」，序號 1、2。
- **必須不變**：終局勝方、棋步及訊息列表。
- **預期 Red**：任一頁的終局被重置，或訊息短少。
- **需求依據**：FR-006、FR-012、FR-015、US3-1

#### FE-10 房內雙向訊息、訪客與原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4／聊天及原分頁
- **意圖**：防止原頁返回時訊息消失或洩漏給房外。
- **前置條件**：環境段「資料庫」「時間」「識別」「亂數」；小明、小華獨立入房準備，小明首手欄 1；小美留在房外。
- **輸入**：
  1. 小明送「你好」，等兩方可見後小華送「<b>將軍</b>」。
  2. 小美嘗試以房碼查閱或傳送該房訊息。
  3. 小華原分頁重整，在 30 秒前完成恢復。
- **觀測通道**：三頁畫面的清單、文字節點、暱稱、棋盤及回合。
- **預期輸出**：
  1. 雙方只依序看到小明「你好」、小華「<b>將軍</b>」，字面尖括號可見，沒有生成 b 元素。
  2. 小美看到「僅房內玩家可讀取或傳送訊息」，該房訊息為 0 則。
  3. 重整後同順序、暱稱與內容，原房原席、第 1 手欄 1、輪到小華。
- **必須不變**：聊天與重整中已確認的第 1 手位置、不改輪替。
- **預期 Red**：重整後排序反轉或房外看到任一訊息。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-11 無效訊息保留原清單

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止無效草稿覆寫原清單。
- **前置條件**：Fixture「HTTP 首訊」；小華頁開啟原房。
- **輸入**：小華填兩個空格後傳送；另列輸入 101 個「好」後傳送。
- **觀測通道**：聊天輸入區及訊息清單。
- **預期輸出**：空格列顯示「請輸入訊息」，101 字列顯示「訊息最多 100 字」，保留各列草稿。
- **必須不變**：原清單只有小明「你好」。
- **預期 Red**：原訊息被刪除或出現無效新訊息。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 雙前景頁確認落子後 2 秒 | Acceptance Journey | FE-01 | 每個非終局落子可直接以 2 秒門檻斷言，無指定統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | BE-01、BE-02、DB-01、FE-01 |
| FR-002 | US1 | AD-01、BE-02、BE-06、BE-07、FE-03、FE-04 |
| FR-003 | US1 | BE-03、DB-02、FE-01 |
| FR-004 | US1 | BE-04、BE-05、FE-01、FE-02 |
| FR-005 | US1、US2 | API-04、BE-04、BE-08、BE-09、BE-10、BE-11、BE-12、DB-03、BE-19、DB-07、DB-08、DB-09、DB-10 |
| FR-006 | US1、US3 | BE-13、BE-14、BE-15、BE-16、BE-17、FE-01、CX-01 |
| FR-007 | US1 | API-01、BE-07、DB-04、FE-04 |
| FR-008 | US2 | API-05、BE-23、DB-11、DB-12、DB-18、FE-09 |
| FR-009 | US2 | DB-05、DB-06、FE-08 |
| FR-010 | US2、US3 | BE-19、BE-20、BE-21、BE-24、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、FE-08、IT-01、IT-02、IT-03、IT-04、RT-01、BE-25、BE-32、BE-33、BE-34、BE-35、BE-36 |
| FR-011 | US2、US3 | BE-21、BE-22、DB-05、DB-16、FE-08、BE-37 |
| FR-012 | US3 | BE-25、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、CX-01、FE-10 |
| FR-013 | US3 | BE-26、BE-27、BE-28、BE-29、BE-30、FE-10、FE-11 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | BE-05、BE-21、DB-05、DB-17、DB-18、RT-01、BE-25、BE-37、CX-01、FE-10 |
| FR-016 | US1、US2、US3 | AD-01、API-02、API-03、API-04、BE-03、BE-07、BE-18、DB-01、DB-02、DB-03、API-05、BE-20、BE-22、BE-23、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-18、IT-01、IT-02、IT-03、IT-04、BE-26、BE-27、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36 |
| FR-017 | US1 | FE-05、FE-06 |
| FR-018 | US1 | FE-07 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-18、DB-03 |
| SC-004 | US3 | BE-37、FE-10 |
| SC-005 | US3 | FE-10 |

只有前端組主張 FR-014 的文字節點、FR-017/018 的既有模式及視覺，與 NFR-001、SC-001/002/005 的真頁面結果，後端無 DOM。只有後端組主張 FR-005 的伺服器非法請求拒絕、FR-016 的交易與 SC-003 的並行正確性，畫面控制與排程無法穩定製造相同傳輸競態。跨故事驗收 1 查重啟與原頁案例；跨故事驗收 2 由各操作的授權及重送案例分配。

## 風險與未涵蓋

- HTTP 測試環境有 Clock 註冊與同資料庫重啟入口；reference 的 online 排程可能在第一個 HTTP 回應前先裁，或在回應後、首讀前補裁。Store 直接隔離可證明 Store.play、leave、sync、assessRooms 的提交，不證明 HTTP 接線也由同一寫入者完成。公開 HTTP 回應、授權和雙頁旅程保留。
- B4 無已知可在隔離 Store 執行的發訊息同義入口，GET 僅能唯讀訊息。B4 的期限案例可斷言授權、訊息及在線時間；保存裁定只能確認觀測時結果，不能證明由發送命令在回應前完成。需要可控排程或可證提交順序的證據。
- members 只回有效席位，離房後只可斷言剩餘席位時間與原棋局，無法直接排除離席者的最後在線被誤更新。savedGame/moves 可讀終局及棋步，缺少不改寫狀態的獨立 paused 房狀查詢；等待案例用既有 API 可見結果以及保存狀態合併驗證，不能把原結果未終局當作已提交 paused 的證據。
- Scheduler 參考宣告每秒評估，但欠可驗證的啟停／確定性故障點，未證明排程接線與指定資料存取失敗時的原子回滾。既有模式缺少完整可執行舊版，人機只驗入口及基本輪替。
- BE-32～BE-36 的首讀結果可能被排程補寫。即使畫面最終正確，這些案例仍未證明聊天命令自身在拒絕或成功回應前完成必要裁定。DB-17/RT-01 只涵蓋明確呼叫 Standalone Store 評估的效果。
- IT-01～IT-04 的 HTTP 首讀與 DB-07～DB-15 比對角色及時序。前者驗證 Bearer、回應及可見結果，後者隔離 Store 交易；若排程先處理，HTTP 仍可能漏掉命令自行裁定的缺陷。
