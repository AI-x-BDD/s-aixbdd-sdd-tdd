# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md` 的介面盤點、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單均在 spec 的 Out of Scope。
  - 所有 FR、NFR、SC 均有案例。部分歸因與規格細節的限制見「風險與未涵蓋」。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先建立房間、兩個席位與可落子的棋局。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 由原席位和一手棋局觸發暫離、續局或離房。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用既有房、席位、棋局及重整、期限與原身分恢復。 |

- 三個故事的依賴順序與規格優先序一致。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §§3.3 O1、O5、§4 | US1 | 前端測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §§3.3 O2、§5 | US1 | 前端測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §§3.3 O3、§4、§5 | US2 | 前端測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §§3.3 O4、§4、§5 | US3 | 前端測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、info.description | US1、US2 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml online_rooms、online_room_members、online_operation_receipts | US1～US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml online_games、online_moves | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml online_room_presence | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml online_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1～B4、D1～D4 | JUnit 5／MySQL Testcontainers、Spring Boot HTTP | `mvn -f connect-four/backend/pom.xml verify` |
| 前端測試 | F1～F4 | Playwright Chromium 雙頁整合 | `npm --prefix connect-four/frontend run test:e2e` |

測試環境與兩項指令依 research.md §§2–4。D4 目前從訊息提交後的重啟及 GET 觀測，研究沒有列獨立訊息 Store 方法。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1、D2 | 房碼、席位、準備、收據、開局與並行准入 | 瀏覽器呈現 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D1、D2 | 合法行棋與重力、拒絕、連四、和局及相同操作重送 | 輪詢或排程介入時的獨立歸因 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave`、排程呼叫 `OnlineRoomStore.assessRooms` | B3、D1、D2、D3 | 原身分恢復、半途離房、報到、期限與終局 | HTTP 與排程同時可寫時，單靠快照不能識別寫入者 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 身分、排序、長度與文字，重啟後回讀 | 瀏覽器文字呈現及排程介入時的裁定歸因 |
| `OnlineRoomStore.createRoom`、`addMember`、`createGame`、`addMove`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`、`moves(gameId)` | D1、D2、D3 | 真資料庫保存及公開唯讀觀測 | HTTP Bearer、傳輸及畫面 |
| `OnlineRoomStore.play`、`leave`、`sync`、`assessRooms` | B2、B3、D1、D2、D3 | 依原席憑證雜湊呼叫真資料庫命令，隔離其他寫入來源，對比第一筆保存結果 | HTTP Bearer 轉換、路由／服務接線、實際排程啟動或設定 |
| 模式選單、入房表單和等候畫面 | F1 | 房碼、各席及模式轉換 | 交易與重送 |
| 雙頁棋盤進行與裁定 | F2 | 行棋權、舊狀態、最新盤面和同步時間 | 保存時間與寫入者 |
| 等待重連、原頁重整和確認離房 | F3 | 恢復、裁定及鎖盤 | 保存事務及寫入者 |
| 房內聊天及原頁重整 | F4 | 同序、暱稱、文字呈現與房外限制 | 真資料庫提交時點 |

- 能力依據為 research.md §3–4 引用的 `OnlineRoomStore` 宣告、唯讀摘錄、`OnlineTestEnvironment` 建構子、`startHttp()` 及排程宣告。公用資料存取方法依宣告規劃。隔離專案尚無可執行服務。
- **比較期限到達的候選**：DB-06 走同一原席、遊戲、輪次及欄位。HTTP 落子和 `OnlineRoomService.play(authorization,...)` 核對傳輸與原身分。參考宣告無獨立服務啟動或排程關閉的證據。Store `play` 以對應原席雜湊和相同命令保留資料層授權及提交要求，直接建 Store 時沒有 HTTP context，首讀可識別「拒絕正確但漏存」。Domain `OnlineRoom.play` 只走規則，沒有資料交易。
- **比較離開與返回**：DB-07 與 DB-09 分開到期、合法離開與在線對手離開。DB-03、DB-08 分開到期者、仍有期限者及其返回時間。HTTP 與 Service `leave`／`sync` 輸入保留原身分；只有 Store 直接呼叫能以已知啟動邊界排除排程。Domain `resign`、`finish`、`checkIn`、`evaluate` 的公開性只足以驗算領域反應，沒有席位授權或提交證據。
- **比較定時與訊息**：DB-04、DB-05 直接執行一次 `assessRooms`，保持原房及同一 Clock，不以 `sync` 替代。同步、落子、離開、發訊息及其他原玩家都是可能先改寫期限結果的入口。只讀聊天、`members`、`moves`、`savedGame` 可取證，這四項都不能取代命令。訊息提交只有 HTTP 公開入口有合約；可排除其他頁面請求，排程歸因依下方風險保留。
- **權威來源**：截止前合法落子和截止時裁定須分開判定。合約 info.description 與 playMove 明定回應前保存期限裁定，FR-005 保護拒絕落子的棋步，FR-010 保護期限裁定與在線時間。兩規則共同斷言於隔離 Store 首讀與 HTTP 整合案例。

## 測試資料與環境

### 環境

- **資料庫**：每案一份隔離 MySQL 8.4 `connect_four_test`，先套 Flyway，無上案資料；只有重啟案例保留同一資料庫。用於提交歸因的資料案例僅啟動資料庫、套用遷移和直接建構 Store，無 HTTP、排程及背景寫入，目標操作回傳後第一件事是公開唯讀。research.md §§3–4 提供測試環境的連線入口和 Clock 設計。
- **時間**：t0 是 `2026-12-13T00:00:00Z`。業務 Clock 只依各案移動，在同一時刻建立的兩席最後在線都是 t0。其他案例在 t0 完成。跳至門檻後用明確回應或首次唯讀判定，無固定延遲。畫面量測用單調時鐘，兩頁前景連線且無額外延遲。
- **先手**：確定性案例固定選小明，例外案固定選小華。由先手來源選成員，兩席實際紅黃以回應為準。雙頁及固定棋色案例用 UI 樣本的小明紅席、小華黃席。
- **輸入識別**：小明、小華、小美使用不同分頁產生的 Bearer。每次 HTTP 命令用原 Bearer，非成員使用小美自己的 Bearer。op(n) 是 `10000000-0000-4000-8000-` 接 n 的十二位補零十進位字串。Room ID、gameId、成員 ID 及房碼以相應建立回應為準。資料層種子輸入以 op(901) 至 op(905) 為房間、小明、小華、小美、棋局值，使用各原 Bearer 的對應雜湊與相同請求內容的摘要。Store 案例的 `play` 以原時刻 Instant，`leave`、`sync`、`assessRooms` 以 Clock。
- **雙頁**：Vite、獨立後端及專用 MySQL，兩個獨立 Chromium BrowserContext。頁面等前一個可觀測結果成立後才送下一步。延遲舊回應時保留該房真實舊同步回應，讓下一個真實較新回應先被畫面處理。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層雙席 | 小明紅、小華黃 | 以 `OnlineRoomStore.createRoom` 按 DB-01 建小明，再以 `addMember` 加小華，原成員 ID、yellow、小華的雜湊、t0，並用 members 核對。 | US1 DB-01 之後 |
| 資料層一手棋局 | 第 1 手小明在第 1 欄 | 資料層雙席，以 `createGame` 建原棋局，`addMove` 存 (1,1)，t0。 | US1 DB-02 之後 |
| 資料層一手且僅小華在線 | 至 t+30s 小華仍在線 | 資料層一手棋局，小華於 t+25.000001s 以自己憑證雜湊和 Clock 直接 sync。 | US2 DB-03 之後 |
| 資料層一手且對手暫離 | t+30s 小明到期，小華最後在線 t+10s | 資料層一手棋局；小華於 t+10s 直接 sync，時鐘不變前讀 members 核對 t+10s。 | US2 DB-03 之後 |
| HTTP 單席等候房 | 小明一席 | 小明以自己的 Bearer 送 nickname 小明及 op(1) 建房。 | US1 BE-01 之後 |
| HTTP 雙席等候房 | 小明及小華 | HTTP 單席等候房，小華用原房碼、nickname 小華及 op(2) 加入。 | US1 BE-02 之後 |
| HTTP 空棋局 | 兩席均已準備，小明先手 | HTTP 雙席等候房，雙方各送 op(4)、op(5) 準備，在 t0 核對同步回應。 | US1 BE-07 之後 |
| HTTP 一手棋局 | 第 1 手小明落第 1 欄 | HTTP 空棋局，小明送本局 gameId、turnNumber 1、columnNumber 1、op(6)。 | US1 BE-08 之後 |
| HTTP 第 3 欄已滿 | 六顆棋堆滿第 3 欄 | HTTP 空棋局，第 1 至 6 手皆以當前玩家落第 3 欄，棋局 ID 相同，每手命令用不同 op(21) 至 op(26)。 | US1 BE-08 之後 |
| HTTP 七手終局 | 小明直連四 | HTTP 空棋局，按欄序表直連四一列，雙方交替落子並在每手採不同 op(21) 至 op(27)。 | US1 BE-14 之後 |
| 雙頁已開局 | 獨立頁面小明、小華 | 小明從線上雙人選單建房，小華以原房碼加入，雙方各按準備並見同一盤。 | US1 FE-01 之後 |
| HTTP 含兩則訊息棋局 | 確認 1 手，聊天兩則 | HTTP 一手棋局，小明送 op(9)「早安」，小華送 op(10)「<b>將軍</b>」。 | US3 BE-28 之後 |

欄序表由小明開始，奇數手小明、偶數手小華。按空格最低處放子。種子使用以下具體欄序，測試房 A/B 彼此隔離，每手使用不同 op(n)。

| 結果 | 欄序 |
| ---- | ---- |
| 直連四 | 1,2,1,2,1,2,1 |
| 橫連四 | 5,1,4,7,2,1,3 |
| 右升斜連四 | 7,4,4,3,7,2,6,4,5,7,5,5,2,3,1,5 |
| 右降斜連四 | 3,1,6,2,1,2,3,3,4,4,7,4,2,5,6,2 |
| 滿盤和局 | 1,3,6,6,1,6,5,6,3,1,7,4,5,4,7,3,4,1,4,7,1,1,7,2,4,7,5,3,6,6,7,4,2,3,2,5,2,2,3,2,5,5 |
| 滿盤連四 | 7,1,6,4,1,4,1,2,6,5,4,5,1,5,4,4,6,1,7,1,3,2,5,2,5,6,5,6,2,4,7,7,3,3,7,7,6,3,2,2,3,3 |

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

- 「等於」「相同」「保持」指完整比對指定欄位或原狀態。
- 「恰好」「只有」要求筆數與指定值都相同。明定次序則逐項比對。
- 「不含」檢查完整回應或指定畫面中沒有受保護值。
- 「停用」由實際公開欄位控制的可操作狀態判斷。
- 「不超過」含等於；「首次」指目標回應後、其他寫入開始前的可觀察讀取。

### US1 與朋友從建房玩到終局

#### DB-01 保存後讀不到原席位

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.createRoom`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止保存後讀不到原席位
- **前置條件**：環境段「資料庫」與「時間」
- **輸入**：用附列識別與小明、房碼 `TST101`、小明的憑證雜湊、t0 建房。
- **觀測通道**：`OnlineRoomStore.members(roomId)`
- **預期輸出**：同一房讀到唯一有效成員小明，ID 為建房輸入的小明 ID。
- **必須不變**：無。此案例從空房或空棋局開始，沒有先前的同類結果可比對。
- **預期 Red**：讀不到小明的席位。
- **需求依據**：FR-001、FR-015

#### DB-02 確認棋步後無法按原順序讀回

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止確認棋步後無法按原順序讀回
- **前置條件**：Fixture「資料層雙席」
- **輸入**：以附列棋局 ID、小明 ID、t0 存入棋局，存入第 1 手第 1 欄、第 2 手第 2 欄。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：讀回原棋局、小明為先手，恰好讀到 (1,1)、(2,2)，依手數升序。
- **必須不變**：既有有效成員未因保存棋局而改變。以 `OnlineRoomStore.members(roomId)` 比對。
- **預期 Red**：讀回棋步的順序為 (2,2)、(1,1)。
- **需求依據**：FR-015

#### BE-01 建房沒有取得有效房碼與原席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房沒有取得有效房碼與原席
- **前置條件**：環境段「資料庫」與「時間」
- **輸入**：小明以自己的 Bearer 送 nickname 小明及 op(1)。
- **觀測通道**：第一次回應。
- **預期輸出**：201，room.code 非空，`members` 恰有小明且 `youMemberId` 是小明的成員 ID。
- **必須不變**：無。此案例從空房或空棋局開始，沒有先前的同類結果可比對。
- **預期 Red**：201 但 room.code 空白。
- **需求依據**：FR-001、US1-1

#### BE-02 由房碼加入後座位指派錯誤

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止由房碼加入後座位指派錯誤
- **前置條件**：Fixture「HTTP 單席等候房」
- **輸入**：小華以自己的 Bearer、房碼和 nickname 小華送 op(2)。
- **觀測通道**：加入回應。
- **預期輸出**：201，room.id 與小明房間相同，成員恰為小明和小華，兩席不同，youMemberId 是小華。
- **必須不變**：小明原座位與暱稱維持。
- **預期 Red**：小華取得小明原席。
- **需求依據**：FR-001、US1-1

#### BE-03 競爭同一空位時超額准入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止競爭同一空位時超額准入
- **前置條件**：Fixture「HTTP 單席等候房」
- **輸入**：小華、小美以各自 Bearer 與暱稱對同一房碼提交 op(2)、op(3)，讓請求重疊。
- **觀測通道**：兩次回應，然後立即 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：恰好一次 201、一次 409 ROOM_FULL。首次保存讀取恰好有兩席。
- **必須不變**：原小明席未移除。
- **預期 Red**：兩次 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 同一加入請求重送再分配一次

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止同一加入請求重送再分配一次
- **前置條件**：Fixture「HTTP 雙席等候房」
- **輸入**：小華以同一 Bearer、房碼、暱稱、op(2) 重送。
- **觀測通道**：原回應、重送回應及 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：201 且收據等於原收據。
- **必須不變**：仍恰好有原兩成員及同樣席位。
- **預期 Red**：409 ALREADY_JOINED，未重播原收據。
- **需求依據**：FR-016

#### BE-05 並行準備建立兩個棋局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止並行準備建立兩個棋局
- **前置條件**：Fixture「HTTP 雙席等候房」
- **輸入**：小明、小華各以自己的 Bearer 送 op(4)、op(5) 且請求重疊。小華原樣重送 op(5)。
- **觀測通道**：各回應與 `OnlineRoomStore.savedGame(roomId)`，所有準備請求結束才觀測。
- **預期輸出**：保存的棋局只有一局，先手是固定來源選出的成員且棋步空。重播是原收據。開出棋局的回應與最終保存棋局 ID 相同。
- **必須不變**：成員 ID 與席位維持。
- **預期 Red**：重送回第二個棋局 ID。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 開局忽略先手來源的另一個選項

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止開局忽略先手來源的另一個選項
- **前置條件**：Fixture「HTTP 雙席等候房」，先手來源選小華。
- **輸入**：小明、小華依序送 op(4)、op(5)。
- **觀測通道**：第二次回應。
- **預期輸出**：空棋盤的 firstMemberId、currentMemberId 均等於小華 ID。
- **必須不變**：兩席與初始暱稱相同。
- **預期 Red**：firstMemberId 固定是小明。
- **需求依據**：FR-003、US1-3

#### BE-07 已確認棋局無法透過原身分同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已確認棋局無法透過原身分同步
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：t0 兩位原玩家各以上述 Bearer 同步一次，無 request body。
- **觀測通道**：兩次回應及 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：200，兩頁讀到同一房、同一棋局、空盤與相同先手，youMemberId 各是原成員。
- **必須不變**：保存的棋局識別及空棋步相同。
- **預期 Red**：小華讀到不同的 game.id。
- **需求依據**：FR-003、FR-004、FR-015

#### BE-08 合法落子沒有按重力保存

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法落子沒有按重力保存
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小明於 t0 對本局送 op(6)、turnNumber 1、columnNumber 1。
- **觀測通道**：回應、立即 `OnlineRoomStore.savedGame(roomId)`，之後小華在 t0 同步。
- **預期輸出**：200；lastMove 為第 1 手第 1 欄第 1 列紅棋，保存棋步恰為 (1,1)，兩回應棋盤與手數相同，下一手為小華。
- **必須不變**：原 game.id 與 firstMemberId 維持。
- **預期 Red**：回應把第 1 顆棋放到第 6 列。
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-09 非當前玩家仍可落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非當前玩家仍可落子
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小華 以自己 Bearer 送 op(80)、本局 gameId、turnNumber 1、columnNumber 3。
- **觀測通道**：拒絕回應及首次 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：已確認棋步、手數、勝方與結果與送出前相等。
- **預期 Red**：回 200，保存棋步多一手。
- **需求依據**：FR-005、US1-5

#### BE-10 過時手數仍可落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止過時手數仍可落子
- **前置條件**：Fixture「HTTP 一手棋局」
- **輸入**：小華 以自己 Bearer 送 op(80)、本局 gameId、turnNumber 1、columnNumber 3。
- **觀測通道**：拒絕回應及首次 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已確認棋步、手數、勝方與結果與送出前相等。
- **預期 Red**：回 200，保存棋步多一手。
- **需求依據**：FR-005、US1-5

#### BE-11 滿欄仍可落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄仍可落子
- **前置條件**：Fixture「HTTP 第 3 欄已滿」
- **輸入**：小明 以自己 Bearer 送 op(80)、本局 gameId、turnNumber 7、columnNumber 3。
- **觀測通道**：拒絕回應及首次 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：已確認棋步、手數、勝方與結果與送出前相等。
- **預期 Red**：回 200，保存棋步多一手。
- **需求依據**：FR-005、US1-5

#### BE-12 越界欄仍可落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界欄仍可落子
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小明 以自己 Bearer 送 op(80)、本局 gameId、turnNumber 1、columnNumber 8。
- **觀測通道**：拒絕回應及首次 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：已確認棋步、手數、勝方與結果與送出前相等。
- **預期 Red**：回 200，保存棋步多一手。
- **需求依據**：FR-005、US1-5

#### BE-13 同一手同時送出造成雙落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一手同時送出造成雙落子
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小明於 t0 同時送兩份完全相同的 op(6)、本局 gameId、turnNumber 1、columnNumber 1。
- **觀測通道**：兩次回應、`OnlineRoomStore.savedGame(roomId)`，之後小華同步。
- **預期輸出**：兩回應 200、收據相等，盤面和保存棋步恰好只有第 1 手，輪到小華第 2 手。
- **必須不變**：棋局 ID 與先手維持。
- **預期 Red**：棋盤多一顆或第二次換手。
- **需求依據**：FR-016、SC-003

#### BE-14 直連四的終局裁定錯誤

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止直連四的終局裁定錯誤
- **前置條件**：Fixture「HTTP 空棋局」。各資料列獨立執行，照欄序表在 t0 走完最後一手前的全部棋步。
- **輸入**：合法的最後行棋者用欄序表末欄、本局 gameId、該列長度作 turnNumber 與 op(81) 落子。資料列為直連四、橫連四、右升斜連四、右降斜連四。
- **觀測通道**：最終回應、`OnlineRoomStore.savedGame(roomId)`，之後兩位原玩家同步。
- **預期輸出**：末手 200，兩頁均 finished，已保存及回應結果均為 connect_four，勝方為 走最後一手的成員 ID，兩頁末手與手數相同，終局沒有下一手。
- **必須不變**：末手前所有棋步保持原順序與位置。
- **預期 Red**：連四讀回 in_progress 或 draw；和局讀回 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-15 滿盤和局的終局裁定錯誤

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤和局的終局裁定錯誤
- **前置條件**：Fixture「HTTP 空棋局」。各資料列獨立執行，照欄序表在 t0 走完最後一手前的全部棋步。
- **輸入**：合法的最後行棋者用欄序表末欄、本局 gameId、該列長度作 turnNumber 與 op(81) 落子。資料列為滿盤和局。
- **觀測通道**：最終回應、`OnlineRoomStore.savedGame(roomId)`，之後兩位原玩家同步。
- **預期輸出**：末手 200，兩頁均 finished，已保存及回應結果均為 draw，勝方為 null，兩頁末手與手數相同，終局沒有下一手。
- **必須不變**：末手前所有棋步保持原順序與位置。
- **預期 Red**：連四讀回 in_progress 或 draw；和局讀回 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-16 滿盤連四的終局裁定錯誤

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤連四的終局裁定錯誤
- **前置條件**：Fixture「HTTP 空棋局」。各資料列獨立執行，照欄序表在 t0 走完最後一手前的全部棋步。
- **輸入**：合法的最後行棋者用欄序表末欄、本局 gameId、該列長度作 turnNumber 與 op(81) 落子。資料列為滿盤連四。
- **觀測通道**：最終回應、`OnlineRoomStore.savedGame(roomId)`，之後兩位原玩家同步。
- **預期輸出**：末手 200，兩頁均 finished，已保存及回應結果均為 connect_four，勝方為 走最後一手的成員 ID，兩頁末手與手數相同，終局沒有下一手。
- **必須不變**：末手前所有棋步保持原順序與位置。
- **預期 Red**：連四讀回 in_progress 或 draw；和局讀回 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 終局後仍可落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後仍可落子
- **前置條件**：Fixture「HTTP 七手終局」
- **輸入**：小華送 op(80)、本局 gameId、turnNumber 8、columnNumber 3。
- **觀測通道**：拒絕回應及首次 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：已確認棋步、手數、勝方與結果與送出前相等。
- **預期 Red**：回 200 且多第 8 手。
- **需求依據**：FR-005、FR-006、US1-5

#### BE-18 等候房離開未清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止等候房離開未清除準備
- **前置條件**：Fixture「HTTP 雙席等候房」，小明送 op(4) 準備。
- **輸入**：小華送 op(7) 離開。核對首次保存讀取得到的席位，再讓小美以原房碼、暱稱小美送 op(8) 補位。
- **觀測通道**：離房回應，第一次 `OnlineRoomStore.members(roomId)`，然後加入回應。
- **預期輸出**：離開 200，補位前只剩小明且 ready 為 false。小美加入 201 且分配原空出的有效席位。
- **必須不變**：房碼保持不變。
- **預期 Red**：補位前小明仍 ready。
- **需求依據**：FR-007、US1-7

#### BE-19 最後一人離開後房碼仍可加入

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止最後一人離開後房碼仍可加入
- **前置條件**：Fixture「HTTP 單席等候房」
- **輸入**：小明送 op(7) 離開，原樣重送，再由小美使用原房碼與暱稱小美送 op(8)。
- **觀測通道**：離房及加入回應。
- **預期輸出**：首次 200，重送 200、room 為 null 且收據與首次相同；小美取得 404 ROOM_NOT_FOUND。
- **必須不變**：原離房收據保持相同。
- **預期 Red**：小美使用舊房碼得到 201。
- **需求依據**：FR-002、FR-007、FR-016、US1-2、US1-7

#### FE-01 雙頁無法完成七手對局

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／入房、準備、棋盤
- **意圖**：防止雙頁無法完成七手對局
- **前置條件**：環境段「雙頁」與「時間」
- **輸入**：
  1. 小明從「線上雙人」輸入小明並按「建立房間」；小華從獨立頁輸入小華與小明畫面的房碼並按「加入房間」。
  2. 雙方點「準備」。
  3. 從小明第 1 欄開始，雙方按 1,2,1,2,1,2,1，確認上一手後才走下一手。
- **觀測通道**：雙頁座位、棋盤、手數、回合文字、欄位是否可操作及首手同步時間。
- **預期輸出**：
  1. 雙頁房碼相同，座位相異。
  2. 一個相同的 6×7 空盤、0 手，小明可以點欄、小華各欄停用。
  3. 每手只有當前玩家可操作。第一手從小明確認到小華同時看到紅棋及新回合不超過 2 秒。第 7 手雙頁同見「小明獲勝」，各欄停用。
- **必須不變**：同一房碼與席位從開局保持至第 7 手。
- **預期 Red**：第 7 手小華仍可點欄且沒有顯示勝方。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊棋盤蓋過已確認的新版本

- **類型**：TDD Slice
- **介面／seam**：F2／公開同步回應所驅動的畫面
- **意圖**：防止晚到舊棋盤蓋過已確認的新版本
- **前置條件**：Fixture「雙頁已開局」
- **輸入**：保留小華先前的同房版本 R 空盤同步回應。小明第 1 手落第 1 欄，小華畫面先依後續 R+1 回應顯示該手，再遞送 R 回應。
- **觀測通道**：小華畫面的棋盤、手數及回合文字，在兩次回應套用後各觀測一次。
- **預期輸出**：R 回應抵達後仍顯示第 1 欄底列紅棋、1 手及「輪到你了」。
- **必須不變**：R+1 已呈現的棋盤、手數及回合相等。
- **預期 Red**：R 把畫面改回空盤。
- **需求依據**：FR-004、US1-4

#### FE-03 線上模式的桌遊介面失去指定樣式

- **類型**：TDD Slice
- **介面／seam**：F1、F2／棋盤畫面
- **意圖**：防止線上模式的桌遊介面失去指定樣式
- **前置條件**：Fixture「雙頁已開局」
- **輸入**：小明按第 1 欄，小華於確認後按第 2 欄。
- **觀測通道**：兩頁畫面與棋盤可見樣式。
- **預期輸出**：深藍背景 #0B1630、紅棋 #F76472、黃棋 #FFD15C，字體採 UI 規劃的 system-ui 字體列。
- **必須不變**：兩席文字與房碼保持。
- **預期 Red**：黃棋顯示為紅棋。
- **需求依據**：FR-018、US1-8

#### FE-04 同機雙人模式無法繼續原有對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與棋盤
- **意圖**：防止同機雙人模式無法繼續原有對戰
- **前置條件**：環境段「雙頁」的新頁
- **輸入**：從模式選單選「同機雙人」，在人類回合按第 1 欄。
- **觀測通道**：畫面棋盤及回合操作。
- **預期輸出**：第 1 欄紅棋且切到黃方。
- **必須不變**：無。此案例從空房或空棋局開始，沒有先前的同類結果可比對。
- **預期 Red**：無法從模式選單進入可操作棋盤。
- **需求依據**：FR-017、US1-8

#### FE-05 人機對戰模式無法繼續原有對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與棋盤
- **意圖**：防止人機對戰模式無法繼續原有對戰
- **前置條件**：環境段「雙頁」的新頁
- **輸入**：從模式選單選「人機對戰」，在人類回合按第 1 欄。
- **觀測通道**：畫面棋盤及回合操作。
- **預期輸出**：顯示玩家與電腦席位，電腦走棋期間停用輸入。
- **必須不變**：無。此案例從空房或空棋局開始，沒有先前的同類結果可比對。
- **預期 Red**：無法從模式選單進入可操作棋盤。
- **需求依據**：FR-017、US1-8

### US2 離線後在期限內續局

#### DB-03 有效席位已暫離時無法在期限內照原身分恢復

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止有效席位已暫離時無法在期限內照原身分恢復
- **前置條件**：Fixture「資料層一手棋局」
- **輸入**：在各自獨立棋局以小華於 t+26s 同步，然後令小明分別於 t+29.999999s 或 t+30s 同步。
- **觀測通道**：目標操作的公開回傳或拒絕；返回後立即 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。首次讀取前不啟動 HTTP、排程或任何其他命令。
- **預期輸出**：界線前，小明仍是原席且房間回到 playing，小明 lastSeenAt 設成同步時刻；恰於期限，保存 timeout，勝方小華，小明 lastSeenAt 仍為 t0。
- **必須不變**：保存棋步仍恰為 (1,1)，未有額外棋步。
- **預期 Red**：恰於期限仍令小明 lastSeenAt 成為 t+30s，且保存 in_progress。
- **需求依據**：FR-010、FR-011、FR-015、US2-3、US2-4

#### DB-04 定時處理未在期限上保存唯一結果

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止定時處理未在期限上保存唯一結果
- **前置條件**：Fixture「資料層一手且僅小華在線」
- **輸入**：獨立房間於 t+29.999999s 與 t+30s 各只用一個 Clock 值呼叫 assessRooms。
- **觀測通道**：目標操作的公開回傳或拒絕；返回後立即 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。首次讀取前不啟動 HTTP、排程或任何其他命令。
- **預期輸出**：界線前保存 in_progress；界線上保存 timeout，小華為勝方。
- **必須不變**：保存棋步仍恰為 (1,1)，未有額外棋步。
- **預期 Red**：界線上第一次保存讀取仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 兩席同時到期未保存作廢

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止兩席同時到期未保存作廢
- **前置條件**：Fixture「資料層一手棋局」
- **輸入**：雙方都未同步，於 t+30s 手動執行 assessRooms 一次。
- **觀測通道**：目標操作的公開回傳或拒絕；返回後立即 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。首次讀取前不啟動 HTTP、排程或任何其他命令。
- **預期輸出**：返回後首讀 result 為 void，winner 為 null，兩席 lastSeenAt 均仍是 t0。
- **必須不變**：保存棋步仍恰為 (1,1)，未有額外棋步。
- **預期 Red**：首讀仍 in_progress 或指定一位勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 到期時落子回拒絕卻漏存裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止到期時落子回拒絕卻漏存裁定
- **前置條件**：Fixture「資料層一手且僅小華在線」。每個角色使用獨立棋局。
- **輸入**：t+30s 先由當前且在線的小華嘗試第 2 手第 2 欄。另一房在 t0 再完成小華第 2 手第 2 欄以讓輪次回到小明，t+26s 仍只由小華同步，t+30s 由剛到期的小明嘗試第 3 手第 3 欄。各送 op(82)、原對應雜湊。
- **觀測通道**：目標操作的公開回傳或拒絕；返回後立即 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。首次讀取前不啟動 HTTP、排程或任何其他命令。
- **預期輸出**：兩案皆拒絕落子且首讀存為 timeout、小華勝。兩人的 lastSeenAt 保持前值。
- **必須不變**：分別保存一手與兩手的原欄序，無新棋步。
- **預期 Red**：回拒絕，首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 到期時離開使逾時被認輸掩蓋

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止到期時離開使逾時被認輸掩蓋
- **前置條件**：Fixture「資料層一手且僅小華在線」，兩個角色各用獨立棋局。
- **輸入**：t+30s 分別以已到期的小明和仍在線的小華送 op(83)、對應的原請求雜湊與該刻 Clock。
- **觀測通道**：目標操作的公開回傳或拒絕；返回後立即 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。首次讀取前不啟動 HTTP、排程或任何其他命令。
- **預期輸出**：小明離房遭拒，小華可離開；兩案首讀均為 timeout 且小華是勝方。仍可由 members 讀到的席位，其在線時間不變。
- **必須不變**：保存棋步仍恰為 (1,1)，未有額外棋步。
- **預期 Red**：保存結果為 resignation、in_progress，或勝方變成小明。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 一方到期時過早裁定仍可回房的對手

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止一方到期時過早裁定仍可回房的對手
- **前置條件**：Fixture「資料層一手且對手暫離」
- **輸入**：t+30s 以到期小明同步；先保存首讀，再在兩份獨立房間中分別令小華在 t+39.999999s 返回或於 t+40s 返回。
- **觀測通道**：目標操作的公開回傳或拒絕；返回後立即 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。首次讀取前不啟動 HTTP、排程或任何其他命令。
- **預期輸出**：第一次仍 in_progress 且小明 lastSeenAt 仍 t0。小華期限內返回的分支保存 timeout、小華勝；恰滿期限的分支保存 void，勝方為空。
- **必須不變**：保存棋步仍恰為 (1,1)，未有額外棋步。
- **預期 Red**：第一次已作廢，或恰滿期限仍判小華勝。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 期限前有資格的主動離開未保存認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止期限前有資格的主動離開未保存認輸
- **前置條件**：Fixture「資料層一手棋局」
- **輸入**：在 t+4.999999s 小明以原憑證雜湊、op(83) 與該刻 Clock 主動離開。
- **觀測通道**：目標操作的公開回傳或拒絕；返回後立即 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。首次讀取前不啟動 HTTP、排程或任何其他命令。
- **預期輸出**：首讀為 resignation、小華勝。
- **必須不變**：保存棋步仍恰為 (1,1)，未有額外棋步。
- **預期 Red**：離開後首讀仍 in_progress。
- **需求依據**：FR-008、FR-015、US2-1

#### BE-20 滿五秒仍讓對手行棋

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止滿五秒仍讓對手行棋
- **前置條件**：Fixture「HTTP 一手棋局」，小華在 t+4s 同步。界線前、恰到門檻和略過門檻各重建。
- **輸入**：小華分別在 t+4.999999s、t+5s、t+5.000001s 送 op(82)、本局 gameId、turnNumber 2、columnNumber 2；其後小華在同一業務時刻同步。
- **觀測通道**：落子回應，先 `OnlineRoomStore.savedGame(roomId)`，之後同步回應。
- **預期輸出**：界線前落子 200；界線上及略過均為 409 GAME_PAUSED，同步顯示 paused 且小明 away。
- **必須不變**：拒絕兩案保存棋步恰為 (1,1)；結果仍 in_progress。
- **預期 Red**：t+5s 仍回 200 且保存第二手。
- **需求依據**：FR-009、FR-005、US2-2

#### BE-21 有資格的原玩家重啟後失去原局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止有資格的原玩家重啟後失去原局
- **前置條件**：Fixture「HTTP 一手棋局」，小華於 t+28s 同步，重啟前保留原房碼、房間、棋局、座位及盤面。
- **輸入**：關閉 HTTP 後用同一測試資料庫重啟，時鐘 t+29.999999s。小明使用原 Bearer 同步；小美以相同房碼與暱稱小明加入。
- **觀測通道**：同步與加入回應。
- **預期輸出**：同步 200，原小明成員 ID 和原遊戲 ID，1 手紅棋在第 1 欄底列，原小華行棋，status playing。小美加入拒絕，無小明座位或快照。
- **必須不變**：資料庫中的棋步與 in_progress 未變。
- **預期 Red**：原小明被給新席或空盤。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-22 小華在期限上使用 moves 後遺失應有逾時結果

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止小華在期限上使用 moves 後遺失應有逾時結果
- **前置條件**：Fixture「HTTP 一手棋局」，小華於 t+26s 同步；之後沒有其他 HTTP 請求。
- **輸入**：業務時鐘跳到 t+30s，只有小華用原 Bearer 送 op(82)、本局 gameId、turnNumber 2、columnNumber 2。
- **觀測通道**：HTTP 回應後、任何後續同步前，立即 `OnlineRoomStore.savedGame(roomId)` 和 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：回應顯示拒絕落子且不多一手；首讀 timeout、小華勝。有資格且可讀的席位除合約允許的同步外，在線時間不變。
- **必須不變**：原棋步序、手數不變。
- **預期 Red**：動作回拒絕或成功，但首讀仍 in_progress 或結果為 resignation。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-23 小明在期限上使用 moves 後遺失應有逾時結果

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止小明在期限上使用 moves 後遺失應有逾時結果
- **前置條件**：Fixture「HTTP 一手棋局」，t0 補第 2 手至第 2 欄，使小明是當前玩家，小華於 t+26s 同步；之後沒有其他 HTTP 請求。
- **輸入**：業務時鐘跳到 t+30s，只有小明用原 Bearer 送 op(82)、本局 gameId、turnNumber 3、columnNumber 3。
- **觀測通道**：HTTP 回應後、任何後續同步前，立即 `OnlineRoomStore.savedGame(roomId)` 和 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：回應顯示原席到期被拒絕且不多一手；首讀 timeout、小華勝。有資格且可讀的席位除合約允許的同步外，在線時間不變。
- **必須不變**：原棋步序、手數不變。
- **預期 Red**：動作回拒絕或成功，但首讀仍 in_progress 或結果為 resignation。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-24 小華在期限上使用 leave 後遺失應有逾時結果

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止小華在期限上使用 leave 後遺失應有逾時結果
- **前置條件**：Fixture「HTTP 一手棋局」，小華於 t+26s 同步；之後沒有其他 HTTP 請求。
- **輸入**：業務時鐘跳到 t+30s，只有小華用原 Bearer 送 op(82)。
- **觀測通道**：HTTP 回應後、任何後續同步前，立即 `OnlineRoomStore.savedGame(roomId)` 和 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：回應顯示仍可離開，逾時勝方仍為小華；首讀 timeout、小華勝。有資格且可讀的席位除合約允許的同步外，在線時間不變。
- **必須不變**：原棋步序、手數不變。
- **預期 Red**：動作回拒絕或成功，但首讀仍 in_progress 或結果為 resignation。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-25 小明在期限上使用 leave 後遺失應有逾時結果

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止小明在期限上使用 leave 後遺失應有逾時結果
- **前置條件**：Fixture「HTTP 一手棋局」，小華於 t+26s 同步；之後沒有其他 HTTP 請求。
- **輸入**：業務時鐘跳到 t+30s，只有小明用原 Bearer 送 op(82)。
- **觀測通道**：HTTP 回應後、任何後續同步前，立即 `OnlineRoomStore.savedGame(roomId)` 和 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：回應顯示到期無法用離房改判認輸；首讀 timeout、小華勝。有資格且可讀的席位除合約允許的同步外，在線時間不變。
- **必須不變**：原棋步序、手數不變。
- **預期 Red**：動作回拒絕或成功，但首讀仍 in_progress 或結果為 resignation。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-26 小明在期限上使用 sync 後遺失應有逾時結果

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止小明在期限上使用 sync 後遺失應有逾時結果
- **前置條件**：Fixture「HTTP 一手棋局」，小華於 t+26s 同步；之後沒有其他 HTTP 請求。
- **輸入**：業務時鐘跳到 t+30s，只有小明用原 Bearer 送 同步（無 body）。
- **觀測通道**：HTTP 回應後、任何後續同步前，立即 `OnlineRoomStore.savedGame(roomId)` 和 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：回應顯示200 只可讀取終局，canAct 為 false；首讀 timeout、小華勝。有資格且可讀的席位除合約允許的同步外，在線時間不變。
- **必須不變**：原棋步序、手數不變。
- **預期 Red**：動作回拒絕或成功，但首讀仍 in_progress 或結果為 resignation。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-27 合法離開重送讓終局再次裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止合法離開重送讓終局再次裁定
- **前置條件**：Fixture「HTTP 一手棋局」
- **輸入**：t0 小明送 op(7) 兩份同時離開。保存首讀後小華以新的 op(8) 離開。
- **觀測通道**：兩個小明回應及前後 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：小明兩個 200 收據相同，初次保存 resignation、小華勝；小華後來離開也不能改判。
- **必須不變**：已確認第 1 手與首次裁定在第二位離開後相同。
- **預期 Red**：第二位離開把勝方改成小明。
- **需求依據**：FR-008、FR-016、US2-1

#### FE-06 隔離連線後無法按原席續局

- **類型**：Acceptance Journey
- **介面／seam**：F3／斷線、等待、返回
- **意圖**：防止隔離連線後無法按原席續局
- **前置條件**：Fixture「雙頁已開局」，小明在第 1 欄走第 1 手，確認小華同見 1 手與新回合。
- **輸入**：
  1. 隔離小明連線和輪詢，讓小華在 t+4s 同步。業務時間推至 t+5s，待小華同步回應顯示。
  2. 在 t+26s 小華同步；於 t+29.999999s 解除小明連線隔離並重新整理原頁，先觀測小明原身分同步。
  3. 重做隔離，讓小華繼續每小於 5 秒完成一次同步，直到小明自上次確認在線滿 30 秒。觀測小華同步後的畫面。
- **觀測通道**：雙頁可見的房碼、座位、已確認棋盤、手數、回合、按鈕與結果。
- **預期輸出**：
  1. 小華見「等待重連」，棋盤所有欄均停用。
  2. 小明原房、原席、1 手盤面與小華回合恢復。
  3. 小華看到自己獲勝及對手重連已逾時，棋盤鎖定。
- **必須不變**：第 1 手的位置與棋色持續相同。
- **預期 Red**：期限內重整顯示新席或清空棋盤。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-07 主動離房沒有向對手顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止主動離房沒有向對手顯示認輸
- **前置條件**：Fixture「雙頁已開局」
- **輸入**：小明選「離開房間」並確認「離開將判為認輸」。待小華下一個成功同步被畫面處理。
- **觀測通道**：小華結果文字與欄位操作。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，所有欄停用。
- **必須不變**：小華原房棋盤不動。
- **預期 Red**：小華仍見對手回合且未顯示勝負。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-28 排序或內容在聊天保存後失真

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止排序或內容在聊天保存後失真
- **前置條件**：Fixture「HTTP 一手棋局」
- **輸入**：小明送 op(9) 與「早安」，小華送 op(10) 與「<b>將軍</b>」，之後用另一個 HTTP 服務連回原資料庫。
- **觀測通道**：兩次回應、兩位原玩家各作 `GET /api/online/rooms/{roomId}/messages`，以及聊天前後 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：兩次 200，讀回恰好兩則，順序為 1 小明 早安、2 小華 <b>將軍</b>。
- **必須不變**：原棋盤與輪次仍對應已保存的第 1 手。
- **預期 Red**：第二則被移除符號，或排序倒轉。
- **需求依據**：FR-012、FR-014、FR-015、SC-005、US3-1、US3-3

#### BE-29 空白被當成有效訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止空白被當成有效訊息
- **前置條件**：Fixture「HTTP 含兩則訊息棋局」
- **輸入**：小明 用自己的 Bearer 送 op(11)，messageText 為兩個空格。
- **觀測通道**：回應後第一個讀取是小華 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：訊息仍恰有原兩則，內容與順序相等。
- **預期 Red**：回 200 且第 3 則被保存。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-30 超過碼位上限仍寫入訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止超過碼位上限仍寫入訊息
- **前置條件**：Fixture「HTTP 含兩則訊息棋局」
- **輸入**：小明 用自己的 Bearer 送 op(11)，messageText 為101 個 😀。
- **觀測通道**：回應後第一個讀取是小華 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：訊息仍恰有原兩則，內容與順序相等。
- **預期 Red**：回 200 且第 3 則被保存。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-31 房外訪客可以送訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客可以送訊息
- **前置條件**：Fixture「HTTP 含兩則訊息棋局」
- **輸入**：小美 用自己的 Bearer 送 op(11)，messageText 為你好。
- **觀測通道**：回應後第一個讀取是小華 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：訊息仍恰有原兩則，內容與順序相等。
- **預期 Red**：回 200 且第 3 則被保存。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-32 100 個 Unicode 碼位被當成超長

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止100 個 Unicode 碼位被當成超長
- **前置條件**：Fixture「HTTP 含兩則訊息棋局」
- **輸入**：小明送 op(12)，messageText 是 100 次重複的 😀。
- **觀測通道**：回應及小華 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：200，序號 3 的訊息完整等於 100 個 😀。
- **必須不變**：前兩則內容與次序均相同。
- **預期 Red**：400 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013

#### BE-33 房外訪客讀到房內訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客讀到房內訊息
- **前置條件**：Fixture「HTTP 含兩則訊息棋局」
- **輸入**：小美以自己的 Bearer 對該已知 roomId 執行 GET。
- **觀測通道**：小美回應的完整內容。
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含任何房內訊息。
- **必須不變**：無。小美原本無房內資料可讀。
- **預期 Red**：回應含「早安」或「<b>將軍</b>」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-34 同一訊息重送產生第二筆

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一訊息重送產生第二筆
- **前置條件**：Fixture「HTTP 含兩則訊息棋局」
- **輸入**：小明以同 Bearer 同時送兩份 op(13)，messageText 為「再下一手」。
- **觀測通道**：兩個回應及小華 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：兩個 200 的收據相同，恰好新增一則序號 3、小明、再下一手。
- **必須不變**：原兩則不變。
- **預期 Red**：讀回 4 則且序號 3 和 4 內容相同。
- **需求依據**：FR-012、FR-016

#### BE-35 小明在期限上發訊息後遺失逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止小明在期限上發訊息後遺失逾時裁定
- **前置條件**：Fixture「HTTP 含兩則訊息棋局」；小華於 t+26s 同步，之後停所有頁面輪詢。
- **輸入**：跳時鐘到 t+30s，只由小明用原 Bearer 送 op(14)、messageText「界線測試」。
- **觀測通道**：發訊息回應後，任何同步前首先 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`，再由小華 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：保存 timeout、小華勝。小明收到 403 RECONNECT_EXPIRED 且原兩則訊息維持。
- **必須不變**：兩席 lastSeenAt 與原棋步保持原值。
- **預期 Red**：回應訊息結果正確，首次保存讀取仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-36 小華在期限上發訊息後遺失逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止小華在期限上發訊息後遺失逾時裁定
- **前置條件**：Fixture「HTTP 含兩則訊息棋局」；小華於 t+26s 同步，之後停所有頁面輪詢。
- **輸入**：跳時鐘到 t+30s，只由小華用原 Bearer 送 op(14)、messageText「界線測試」。
- **觀測通道**：發訊息回應後，任何同步前首先 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`，再由小華 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：保存 timeout、小華勝。小華仍具資格，收到 200 並存一則序號 3 的原樣訊息。
- **必須不變**：兩席 lastSeenAt 與原棋步保持原值。
- **預期 Red**：回應訊息結果正確，首次保存讀取仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### FE-08 重整後雙頁無法保留相同聊天內容與順序

- **類型**：Acceptance Journey
- **介面／seam**：F3、F4／房內聊天與原分頁恢復
- **意圖**：防止重整後雙頁無法保留相同聊天內容與順序
- **前置條件**：Fixture「雙頁已開局」，小明先走第 1 欄，小華確認同一盤。
- **輸入**：
  1. 小明在聊天輸入「早安」並傳送，小華看到後傳送「<b>將軍</b>」。
  2. 小明重整原頁，等待原席恢復；令小華查看其畫面。
  3. 小美在獨立頁用原房碼嘗試加入並查看是否可取得聊天。
- **觀測通道**：三頁聊天面板，以及雙方棋盤、手數與回合。
- **預期輸出**：
  1. 雙頁依序顯示小明「早安」和小華「<b>將軍</b>」。尖括號依原字串呈現。
  2. 原小明仍佔原席，兩頁按原順序顯示同兩則訊息、同一手、同輪次。
  3. 小美沒有任何此房訊息可讀。
- **必須不變**：原第 1 手與小華回合維持。
- **預期 Red**：小明重整後只讀到最後一則。
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 前景雙頁本機 2 秒內見已確認的新棋步及回合 | Acceptance Journey | FE-01 | 規格給單次固定門檻，無百分位或重複量測要求。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 線上建立／加入 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 房碼與席位拒絕 | US1 | BE-03、BE-19 |
| FR-003 準備與開局 | US1 | BE-05、BE-06、BE-07、FE-01 |
| FR-004 盤面及回合同步 | US1 | BE-07、BE-08、FE-01、FE-02 |
| FR-005 落子驗證 | US1、US2 | BE-08、BE-09、BE-10、BE-11、BE-12、BE-17、BE-20 |
| FR-006 棋局判定 | US1 | BE-14、BE-15、BE-16、BE-17、FE-01 |
| FR-007 等候離房 | US1 | BE-18、BE-19 |
| FR-008 主動認輸 | US2 | DB-09、BE-27、FE-07 |
| FR-009 暫離與暫停 | US2 | BE-20、FE-06 |
| FR-010 重連與裁定 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、FE-06、BE-35、BE-36 |
| FR-011 原席恢復 | US2、US3 | DB-03、BE-21、FE-06、FE-08 |
| FR-012 聊天與回合 | US3 | BE-28、BE-32、BE-34、FE-08 |
| FR-013 聊天授權和字數 | US3 | BE-29、BE-30、BE-31、BE-32、BE-33、FE-08 |
| FR-014 純文字 | US3 | BE-28、FE-08 |
| FR-015 持久恢復 | US1、US2、US3 | DB-01、DB-02、BE-07、BE-08、BE-14、BE-15、BE-16、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、FE-06、BE-28、BE-35、BE-36、FE-08 |
| FR-016 權限與重送 | US1、US2、US3 | BE-03、BE-04、BE-05、BE-13、BE-19、BE-27、BE-29、BE-30、BE-31、BE-34 |
| FR-017 既有模式 | US1 | FE-04、FE-05 |
| FR-018 外觀 | US1 | FE-03 |
| NFR-001 本機前景同步 | US1 | FE-01 |
| SC-001 雙頁七手直連四 | US1 | FE-01 |
| SC-002 2 秒同步 | US1 | FE-01 |
| SC-003 同手提交兩次 | US1 | BE-13 |
| SC-004 原席與資料續局 | US3 | FE-08 |
| SC-005 聊天室內外隔離 | US3 | BE-28、BE-33、FE-08 |

- FR-002、FR-005、FR-007、FR-016 與 SC-003 的列示案例由後端核對，因需要精確錯誤碼、獨立保存首讀或真正重疊的請求。FR-017、FR-018、SC-001、NFR-001、SC-002、SC-004 由畫面驗證，因必須操作模式、看棋盤、樣式或比較兩個實際頁面。

## 風險與未涵蓋

- **HTTP 期限歸因**：`startHttp()` 會啟動 online context，參考排程每 1000 ms 呼叫 assessRooms。Clock 可推進時間，但現有摘錄無法證明排程尚未先寫。HTTP 回應及首讀可驗傳輸、授權和已保存的裁定，獨立歸因採 DB-06、DB-07、DB-03、DB-08；這些直接 Store 命令只證明真資料庫命令範圍。HTTP 接線本身是否漏呼叫正確命令、實際排程註冊／上一輪執行次序尚未證明。
- **發訊息的期限歸因**：合法席位送出及到期席位被拒的情境都可能被 assessRooms 補寫。在沒有所有權相符的公開訊息 Store／Service、可停排程的 HTTP 啟動條件，或獨立寫入來源證據前，僅能驗回應、訊息、副作用及保存結果。沒有推定 Store 存在訊息命令。
- **錯誤與交易**：合約和參考摘錄未提供公開方式可精準安排房鎖取得次序或注入保存故障。重疊操作案例驗結果與收據，不能宣稱已證明每一種失敗回滾交錯。只有 `savedGame`、`moves`、`members` 有確認的唯讀摘錄，`paused` 狀態仍由公開回應確認。
- **計畫環境**：合約欄位優先於較舊 Java 宣告的名稱。正式應用、真實 MySQL 測試、Playwright、時鐘接線及先手設定待實作。既有 AI 策略細節缺少可運作的程式，本計畫只確認操作及輪替。實際網路延遲未由 NFR-001 要求。
