# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[規格](spec.md)、[系統規劃](plan.md)、[技術堆疊](techstack.md)、[技術研究](research.md)、[REST 合約](contracts/openapi.yaml)、[資料模型](data/data-model.dbml)及 [UI 規劃](ui/plan.md)。
- **不納入**：
  - 規格列出的對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。首版不交付這些功能。
  - FR-017 的既有人機策略細節。研究 §1 只提供入口與既有規則說明，足以驗收模式及回合，無法鎖定電腦的具體選欄。
  - NFR-001 的外網、背景分頁及額外延遲環境，超出本機前景驗收條件。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立建房、席位、棋盤、落子與同步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 用 US1 的棋局驗證斷線、恢復和裁定。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 用原席位、一手局及 US2 已驗證的原分頁恢復驗證聊天順序。 |

- 依賴排序結果與本規格優先序一致。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | [UI](ui/plan.md) §3.3 O1、O5，§4–5 | US1 | 前端畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | [UI](ui/plan.md) §3.3 O2，§4–5 | US1、US2、US3 | 前端畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | [UI](ui/plan.md) §3.3 O3，§4–5 | US2 | 前端畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | [UI](ui/plan.md) §3.3 O4，§4–5 | US3 | 前端畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | [REST](contracts/openapi.yaml) `createRoom`、`joinRoom`、`markReady` | US1、US2 | 後端與持久化 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | [REST](contracts/openapi.yaml) `playMove`、`PlayMove`、`GameSnapshot` | US1、US2 | 後端與持久化 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | [REST](contracts/openapi.yaml) `syncRoom`、`leaveRoom`、`RoomSnapshot`、`info.description` | US1、US2 | 後端與持久化 |
| B4 | 房內訊息 | 後端（前端 → 後端） | [REST](contracts/openapi.yaml) `sendMessage`、`listMessages`、`MessageList` | US3 | 後端與持久化 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | [DBML](data/data-model.dbml) `d1_room_membership` 與操作收據備註 | US1、US2、US3 | 後端與持久化 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | [DBML](data/data-model.dbml) `d2_game` 與棋局、棋步備註 | US1、US2、US3 | 後端與持久化 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | [DBML](data/data-model.dbml) `d3_presence` 與 `last_seen_at` 備註 | US2、US3 | 後端與持久化 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | [DBML](data/data-model.dbml) `d4_messages` 與 `sequence_number` 備註 | US3 | 後端與持久化 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與持久化 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 公開領域／Store 與 Spring Boot 真 HTTP，接 Testcontainers MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面 | F1、F2、F3、F4 | Playwright Chromium 接同源代理及隔離服務 | `npm --prefix connect-four/frontend run test:e2e` |

- D1～D3 以公開 Store 方法直測；D4 經 B4 鑑別讀寫及原身分讀回，研究 §3 的公開 Store 清單沒有聊天方法。資料表約束是斷言依據。
- HTTP 碼及欄位以合約為準。參考宣告僅用於辨識可候選的操作及讀取能力。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端與持久化

| Seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`addMember`、`members` | D1、D3 | 原席、準備及最後在線時間保存 | Bearer 授權與 HTTP 接線 |
| `OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame` | D2 | 已確認棋步、先手、裁定與勝方的獨立讀回 | 更新來源需由時序與執行入口證明 |
| `OnlineRoomStore.play`、`leave`、`sync`、`assessRooms` | D2、D3 | 帶原憑證摘要的命令、獨立定時評估與已提交結果 | 請求解碼、原 Bearer 轉譯、實際排程接線 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 房碼、准入、準備、重送與爭席 | 雙頁提示和輸入 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 當前玩家與手數、重力、拒絕、終局、收據 | DOM 接受快照的順序 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 暫離、逾時、席位恢復與離房、真 HTTP 接線 | POST 同步可改寫在線狀態和裁定，不能作為結果的首個唯讀觀測 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 原席存取及訊息保存、原字串、順序；GET 唯讀 | DOM 文字節點，及有排程競爭時的唯一裁定寫入者 |

### 前端畫面

| Seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 由「線上雙人」建房、加入與準備；同機及人機入口 | F1 | 進入模式、同房席位、提示及回合 | 交易提交原子性 |
| 可聚焦的棋盤欄按鈕及兩頁快照 | F2 | 棋盤、回合、較舊回應及實際同步耗時 | Store 寫入來源 |
| 離房確認、暫離提示與原頁重整 | F3 | 棋盤鎖定、原座及裁定可見性 | 在線資料寫入的精確時機 |
| 聊天輸入與清單 | F4 | 草稿、原字串、發訊者、順序及重整可見性 | 依時序判定命令或排程是哪個寫入者 |

#### 裁定與副作用的公開邊界

- **判定依據**。FR-005 的拒絕限制保護棋步與手數。合約 `playMove` 明定結果仍須適用 FR-010；合約 `info.description` 要求到期操作在回應前保存應有裁定，即使命令被拒。FR-010 只有同步可續期。已存在終局不改判；仍有資格的玩家在尚未裁定的暫停局離開適用 `leaveRoom` 的認輸規則。聊天只有讀取不觸發棋局更新，POST 仍應依同一到期規則處理。
- **落子**（DB-04、DB-07、DB-09；HTTP BE-24、BE-25、BE-29）。比較逾期且輪到甲、乙在線且輪到乙、乙暫離但有期限且輪到乙。保留原席、正確局識別、手數及合法欄，排除已先被身分或手數阻擋的情境。候選為棋盤、HTTP、`OnlineRoomService.play`、`OnlineRoomStore.play`、`OnlineRoom.play`。選 Store 直接呼叫、保留原憑證摘要，應用未啟動使前景輪詢與排程都不能補寫；領域方法只驗棋規，`addMove` 只寫棋步，兩者都不能證明帶期限授權的命令提交。Service 宣告有 Authorization，但未證明能脫離排程建構完整接線。HTTP 保留拒絕、作者及時鐘接線。
- **離房**（DB-05、DB-08、DB-12；HTTP BE-26、BE-27、BE-23）。比較原甲已逾期、在線乙離房時應先鎖定乙勝、雙方已逾期後乙離房。候選為畫面、HTTP、`OnlineRoomService.leave`、`OnlineRoomStore.leave`、`OnlineRoom.resign`。Store 依上段條件直接測帶原角色和期限的提交；領域認輸只改盤局，未證明席位與裁定一起保存。保留真 HTTP，首次保存讀取不可由下一次同步先把終局寫好。
- **同步和定時評估**（DB-06、DB-10、DB-11、DB-13、DB-03；HTTP BE-28、BE-30、BE-31、BE-32）。分別核對逾期返回者、仍有期限而恢復的乙、兩人已屆期、未滿期限恢復雙方可行棋。候選為重整、HTTP、`OnlineRoomService.sync`、`OnlineRoomStore.sync`、`OnlineRoom.checkIn`，以及有不同發動者的排程與 `OnlineRoomStore.assessRooms`。Store 隔離驗原席同步交易，`checkIn` 不能證明資料已保存。定時評估直接驗 Store，`evaluate` 只能算狀態，任何玩家同步都可能代做裁定並改在線時間，不可替代定時評估。HTTP 與瀏覽器保留實際整合。
- **發送訊息**（BE-42、BE-43、BE-44、BE-45、BE-46）。分別核對甲逾時且乙在線、乙在線發送、乙離線未到期發送、甲逾時且乙待返、兩人均到期發送。候選是房內 UI 與 B4 POST，研究 §3 的 Service、Store、Domain 公開清單無等價發訊息命令；GET 清單只能觀察。選真 HTTP 與首次 Store 唯讀；選不到具證據的較小隔離入口。裁定可被定時評估補做，因此在「風險與未涵蓋」限制寫入歸因。
- **首讀能力**。研究 §3 的 `members`、`savedGame`、`moves` 是 SELECT。先取首讀，才可做額外同步、重試、排程或其他可能補寫的操作。保存時間用 `members`，棋步與終局用 `savedGame`；該公開讀值沒有房間狀態，等待狀態由 HTTP 快照驗證。Store 命令隔離依據是其 JDBC 連線建構子與獨立 MySQL 容器；真 HTTP 的 `online` profile 另有每秒背景排程，固定 Clock 不足以證明排程未執行。以上入口為參考宣告及設計佐證，正式接線需由各案實作驗證。

## 測試資料與環境

### 環境

- **資料庫**。使用隔離的 MySQL 8.4 InnoDB、Flyway 初始化。每案例及每則參數資料前使用空應用資料，跨 HTTP 重啟驗證則持續用同一容器及房間。直接 Store 案例使用同樣 migration 與公開 JDBC 入口，但不啟動 HTTP 或定時程序。[研究 §3–4](research.md)
- **時間**。T0 固定為 2026-03-01 10:00:00 UTC，除邊界與延遲量測外保持不動。依研究 §4 使用可控制的業務時鐘。HTTP 測試環境參考例可變更業務時鐘並讓 HTTP 服務重啟連回同一容器，正式服務是否採用注入值由邊界案例驗證。
- **期限時序**。甲是小明、乙是小華；在 T0 開局且落完第一手。乙在線局面是乙於 T0+28 秒以原身分同步，乙待返局面是乙於 T0+24 秒同步，同刻到期局面是兩席皆停在 T0。甲之後不再同步，直到案中指定的目標操作。Store 版透過原摘要的 `sync` 建立乙時間，HTTP 版透過 B3；另立新局可指定乙先手供甲第 2 手。到期目標事件開始前、首次唯讀前，不發其他客戶端請求。HTTP 排程相關限制見風險段。
- **先手**。可控制的先手來源預設選小明，另依案件指定小華。兩種結果在不同局驗收。[研究 §4](research.md)
- **身分**。小明、小華、小美各有不同的高熵 Bearer，取自各分頁或獨立呼叫者的預生成值，從不由房碼派生。Store 用對應摘要；直接建立時 roomId、房主 ID、小華 ID、gameId 分別採測試提供的 `10000000-0000-4000-8000-000000000001` 至 `10000000-0000-4000-8000-000000000004`。HTTP 路徑 `{roomId}` 取建房的 `room.id`；席位識別、房碼、棋局識別均取成功回應。房碼 K7M4PX 只用作 Store 可傳資料或空庫的無效碼。操作 n 使用 `20000000-0000-4000-8000-` 加 12 位十進位補零的 n，例如操作 9 為 `20000000-0000-4000-8000-000000000009`。正文用 `<操作 n>` 表示該 UUID；不同命令使用不同操作，重送才重用。
- **HTTP 與瀏覽器**。本機隔離服務 8194／5194，Chromium 每位玩家一個獨立瀏覽器情境。非效能的時序案例固定業務時間；以指定頁面的連線隔離控制到達順序。時間推進後分別確認目標回應及狀態。
- **延遲量測**。使用正常前景 1 秒同步、同機且無額外網路延遲、共用單調計時來源，兩頁一直接通，業務時間正常推進。成功回應已由送出頁收到，且對手 DOM 同時已呈現棋步及回合時記為 0；不是 NFR 的等待不從計時樣本刪除。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席房 | 小明、K7M4PX、甲原席 | 環境「身分」與「時間」；依 DB-01 的公開 `registerRoom` 步驟建立。 | US1 DB-01 之後 |
| Store 一手局 | 同一房有小明、小華，第 1 手欄 4、列 1 | Store 單席房；以環境小華 UUID 和乙憑證摘要用 `addMember` 加入另一席；於 T0 用 `createGame` 指定環境棋局 UUID，依案例指定先手，再用 `addMove(gameId, 1, 4)`（DB-02 的持久化邊界）。 | US1 DB-02 之後 |
| API 單席房 | 小明，房碼及房間識別取建房回應 | `POST /api/online/rooms`，甲送操作 1、`nickname` 小明。 | US1 BE-01 之後 |
| API 雙席房 | 小明、小華，兩席均未準備 | API 單席房；乙送 `POST /api/online/rooms/join`，操作 2、`nickname` 小華、`code` 為建房所得。 | US1 BE-02 之後 |
| API 空局 | 7 欄 × 6 列空棋盤，預設小明先手 | API 雙席房；甲、乙分別以操作 4、5 送 `POST /api/online/rooms/{roomId}/ready`。 | US1 BE-05 之後 |
| API 一手局 | 欄 4 底格一顆棋，預設輪小華 | API 空局；當前玩家送 `POST /api/online/rooms/{roomId}/moves`，操作 9、`gameId` 取開局回應、`turnNumber` 1、`columnNumber` 4。 | US1 BE-09 之後 |
| API 滿一欄局 | 第 3 欄六顆，小明準備下第 7 手 | API 空局；雙方輪流走第 1 至 6 手，欄均為 3、操作 101–106。 | US1 BE-09 之後 |
| API 直連四終局 | 小明第 7 手獲勝 | API 空局；雙方輪流落欄 1、2、1、2、1、2、1；手數 1–7、操作 101–107。 | US1 BE-14 之後 |
| 獨立首頁 | 小明、小華、小美可各有獨立首頁 | 環境「HTTP 與瀏覽器」；各自開首頁的模式選單。 | US1 第一個案例 |
| 瀏覽器空局 | 小明、小華兩頁已開出同一空局 | 獨立首頁；小明以暱稱小明建房，小華以暱稱小華與回傳房碼加入，雙方點「準備」。 | US1 FE-01 之後 |
| API 兩訊息局 | 原棋局仍一手，訊息序號 1、2 | API 一手局；小明、小華以原憑證向 `POST /api/online/rooms/{roomId}/messages` 送操作 71、72，`messageText` 依序是「你好」、「好棋」。 | US3 BE-35 之後 |

欄從左起 1–7，列從底起 1–6；API `board` 由頂列至底列。七手直連四佔欄 1 底部四格。兩斜向驗算皆於第 13 手首次連四。滿盤序列逐手驗算，和局無連四，最後一格連四的序列第 42 手才成局。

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

- 「等於」「維持」逐欄位比對原值；棋盤逐格、棋步逐手、訊息逐筆比較。同一房快照依房間和成員 ID 比對，允許每頁的 `youMemberId` 不同。
- 「恰為」「只有」驗證項目數量與成員識別；未指定順序的席位視為集合。指定按序的棋步或訊息，順序及內容都要相同。「空」依形狀比對 null、空清單或棋盤空格。
- HTTP 狀態碼比對數值，錯誤代碼比對 `code` 原值，UI 引號文字比對可見文本；理由只驗可理解文字時以合約與 UI 指定的語意比對。
- 計時從確認成功到對手顯示棋步及新回合，≤ 2.000 秒含等於；安全邊界時間比較以 UTC 微秒為準。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-015、FR-001、FR-016、US1-1、FR-002、US1-2、FR-003、US1-3、FR-007、US1-7、FR-004、FR-005、SC-003、US1-4、US1-5、FR-006、US1-6、SC-001、FR-017、US1-8、FR-018、NFR-001、SC-002
- **Independent Test**：由 FE-01 驗證。

#### DB-01 儲存原席位

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`members`
- **意圖**：防止建房提交後遺失原席位。
- **前置條件**：環境「資料庫」「時間」「身分」
- **輸入**：以環境的房間、房主、K7M4PX、暱稱小明、甲憑證摘要、操作 1、該請求摘要及 T0 呼叫 `registerRoom`。
- **觀測通道**：唯讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：恰有一席，ID 為輸入的房主 UUID，暱稱小明、原分配座位與准入結果相同，未準備。
- **必須不變**：無，輸入前沒有本案所建立的對象可比對。
- **預期 Red**：讀回 0 席。
- **需求依據**：FR-015

#### DB-02 已確認棋步讀回

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame`
- **意圖**：防止提交後無法依手數讀回已確認棋步。
- **前置條件**：Fixture「Store 單席房」；`addMember` 在同房加入小華、另一席、乙憑證摘要、T0。
- **輸入**：以環境棋局 UUID 和小明 ID 於 T0 呼叫 `createGame`，再呼叫 `addMove(gameId, 1, 4)`。
- **觀測通道**：唯讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：一筆同棋局識別的棋步，手 1、欄 4；先手小明。
- **必須不變**：原房間識別。
- **預期 Red**：沒有第 1 手。
- **需求依據**：FR-015

#### BE-01 房主建房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止房主建房沒有獲配席位。
- **前置條件**：環境「資料庫」「時間」「身分」
- **輸入**：小明送 `{"operationId":"<操作 1>","nickname":"小明"}`；遺失首次回應後以原憑證重送原請求。
- **觀測通道**：首次與重送 HTTP 回應
- **預期輸出**：兩次皆 201，系統產生同一房碼；`receipt` 相同，`room.youMemberId` 等於收據成員，成員恰為小明。
- **必須不變**：重送前已提交的房間與原席位識別。
- **預期 Red**：重送得到不同房間或成員。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 加入並重送

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止重送加入占用額外席位。
- **前置條件**：Fixture「API 單席房」
- **輸入**：小華送 `{"operationId":"<操作 2>","nickname":"小華","code":"<建房回傳房碼>"}`，並重送一次。
- **觀測通道**：兩次 HTTP 回應與 唯讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：兩次皆 201，收據相同；同一房間的成員恰為小明與小華，占用兩個不同座位。
- **必須不變**：小明原席位。
- **預期 Red**：重送多分配一席，或回覆不同收據。
- **需求依據**：FR-001、FR-002、FR-016、US1-1

#### BE-03 爭用第二席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止不同來賓同時進入房間而超賣末席。
- **前置條件**：Fixture「API 單席房」
- **輸入**：小華、小美以各自憑證重疊送出操作 2、3，暱稱分別為小華與小美，房碼皆為建立房間所得。
- **觀測通道**：兩應答與 唯讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：成功集合及拒絕集合各一筆，分別是 201、409 `ROOM_FULL`；成功者 ID 對應唯一新增席。
- **必須不變**：原房主座位。
- **預期 Red**：兩個請求均成功。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 拒絕不存在的房碼

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止替不存在的房碼分配座位。
- **前置條件**：環境「資料庫」「時間」「身分」；資料庫為空。
- **輸入**：小美送 `{"operationId":"<操作 3>","code":"K7M4PX","nickname":"小美"}`。
- **觀測通道**：HTTP 回應
- **預期輸出**：404 `ROOM_NOT_FOUND`。
- **必須不變**：無，輸入前沒有本案所建立的對象可比對。
- **預期 Red**：201 並回傳房間。
- **需求依據**：FR-002、US1-2

#### BE-05 獨立準備與唯一開局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止兩席準備或重送建立多局。
- **前置條件**：Fixture「API 雙席房」
- **輸入**：小明先送 `{"operationId":"<操作 4>"}`，小華再同時兩次送 `{"operationId":"<操作 5>"}`。
- **觀測通道**：三次 HTTP 回應與 唯讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：第一個房間仍 `waiting`，僅小明已準備且 `game` 為空；另兩回應 200 且同收據，同一局 `board` 為 6×7 空格、`moveCount` 為 0，先手與當前玩家由環境指定為小明，下一手為 1。另以小華先手獨立重跑，兩份開局快照先手皆為小華。
- **必須不變**：房間與兩席識別。
- **預期 Red**：小華重送回另一局識別，或只一人準備即開局。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 房內授權

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止只知道房間識別的訪客變更準備。
- **前置條件**：Fixture「API 雙席房」
- **輸入**：小美送 `{"operationId":"<操作 6>"}`。
- **觀測通道**：HTTP 回應、唯讀 `OnlineRoomStore.savedGame(roomId)` 與 唯讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：403 `ROOM_FORBIDDEN`。
- **必須不變**：兩原席仍未準備，仍無棋局。
- **預期 Red**：小美能標記準備。
- **需求依據**：FR-016

#### BE-07 等候房補位

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止等候房釋位後殘留準備。
- **前置條件**：Fixture「API 雙席房」；小明先送準備操作 4。
- **輸入**：小華送 `{"operationId":"<操作 7>"}`，遺失回應後重送；小美以原房碼與暱稱小美送操作 8。
- **觀測通道**：HTTP 回應與 唯讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：離開兩次皆 200、收據相同且 `room` 為空；補位 201，成員恰為未準備的小明與小美。
- **必須不變**：小明的原座位與房碼。
- **預期 Red**：補位後小明仍為準備。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-08 最後一席離開關房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止空房的舊房碼仍能使用。
- **前置條件**：Fixture「API 單席房」
- **輸入**：小明送 `{"operationId":"<操作 7>"}`；小美以同一房碼與暱稱小美送操作 8。
- **觀測通道**：兩次 HTTP 回應與 唯讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：離開 200；加入 404 `ROOM_NOT_FOUND`，有效席數為 0。
- **必須不變**：無，原有席位應消失。
- **預期 Red**：小美用舊房碼加入成功。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-09 同步唯一本局已確認棋步

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止落子重送多落一顆或再次換手。
- **前置條件**：Fixture「API 空局」
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"<操作 9>","gameId":"<本局 gameId>","turnNumber":1,"columnNumber":4}`；讓兩份相同請求重疊，再由雙方各同步一次。
- **觀測通道**：HTTP 回應與 唯讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：兩個 200 與同一收據；棋步手 1 欄 4 列 1 為小明棋色；兩快照只有該格有棋，`moveCount` 1、`turnNumber` 2、`currentMemberId` 為小華；唯讀棋步恰為一筆。
- **必須不變**：空格之外的資料依逐格比對，除欄 4 底格外其餘 41 格仍空，先手仍小明。
- **預期 Red**：兩筆棋步或多換一次手。
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-10 拒絕非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止小華被接受。
- **前置條件**：Fixture「API 空局」
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"<操作 50>","gameId":"<本局 gameId>","turnNumber":1,"columnNumber":4}`
- **觀測通道**：HTTP 回應及首次 唯讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 `WRONG_TURN`。
- **必須不變**：已確認棋盤、手數、結果與既有棋步逐值等於輸入前。
- **預期 Red**：收到成功，或唯讀讀到小華被接受。
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕過時手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止接受過時的手數。
- **前置條件**：Fixture「API 一手局」
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"<操作 50>","gameId":"<本局 gameId>","turnNumber":1,"columnNumber":4}`
- **觀測通道**：HTTP 回應及首次 唯讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 `STALE_TURN`。
- **必須不變**：已確認棋盤、手數、結果與既有棋步逐值等於輸入前。
- **預期 Red**：收到成功，或唯讀讀到接受過時的手數。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第 3 欄增加第七顆。
- **前置條件**：Fixture「API 滿一欄局」
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"<操作 50>","gameId":"<本局 gameId>","turnNumber":7,"columnNumber":3}`
- **觀測通道**：HTTP 回應及首次 唯讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 `COLUMN_FULL`。
- **必須不變**：已確認棋盤、手數、結果與既有棋步逐值等於輸入前。
- **預期 Red**：收到成功，或唯讀讀到第 3 欄增加第七顆。
- **需求依據**：FR-005、US1-5

#### BE-13 拒絕欄越界

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止送出越界欄卻確認。
- **前置條件**：Fixture「API 空局」
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"<操作 50>","gameId":"<本局 gameId>","turnNumber":1,"columnNumber":8}`
- **觀測通道**：HTTP 回應及首次 唯讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：400 `INVALID_COLUMN`。
- **必須不變**：已確認棋盤、手數、結果與既有棋步逐值等於輸入前。
- **預期 Red**：收到成功，或唯讀讀到送出越界欄卻確認。
- **需求依據**：FR-005、US1-5

#### BE-14 直連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止直連四裁定錯誤。
- **前置條件**：Fixture「API 空局」；雙方輪流按欄序列 1,2,1,2,1,2,1 先下前 6 手。
- **輸入**：第 7 手由小明送操作 107、本局識別、手數 7、欄 1。
- **觀測通道**：命令回應、唯讀 `OnlineRoomStore.savedGame(roomId)`，之後雙方各同步一次。
- **預期輸出**：200，雙方快照皆保有 7 手、`status` 為 `finished`、`result` 為 `connect_four`、勝方為小明、下一手及當前玩家皆空；欄 1 列 1–4。保存結果及勝方與回應相同。
- **必須不變**：先前棋步及先手。
- **預期 Red**：第 7 手之後保存結果並非 `connect_four`。
- **需求依據**：FR-006、US1-6

#### BE-15 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止橫連四裁定錯誤。
- **前置條件**：Fixture「API 空局」；雙方輪流按欄序列 1,1,2,2,3,3,4 先下前 6 手。
- **輸入**：第 7 手由小明送操作 107、本局識別、手數 7、欄 4。
- **觀測通道**：命令回應、唯讀 `OnlineRoomStore.savedGame(roomId)`，之後雙方各同步一次。
- **預期輸出**：200，雙方快照皆保有 7 手、`status` 為 `finished`、`result` 為 `connect_four`、勝方為小明、下一手及當前玩家皆空；底列欄 1–4。保存結果及勝方與回應相同。
- **必須不變**：先前棋步及先手。
- **預期 Red**：第 7 手之後保存結果並非 `connect_four`。
- **需求依據**：FR-006、US1-6

#### BE-16 上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止上斜連四裁定錯誤。
- **前置條件**：Fixture「API 空局」；雙方輪流按欄序列 1,2,2,3,7,3,3,4,7,4,6,4,4 先下前 12 手。
- **輸入**：第 13 手由小明送操作 113、本局識別、手數 13、欄 4。
- **觀測通道**：命令回應、唯讀 `OnlineRoomStore.savedGame(roomId)`，之後雙方各同步一次。
- **預期輸出**：200，雙方快照皆保有 13 手、`status` 為 `finished`、`result` 為 `connect_four`、勝方為小明、下一手及當前玩家皆空；欄 1 至 4 分別為列 1 至 4。保存結果及勝方與回應相同。
- **必須不變**：先前棋步及先手。
- **預期 Red**：第 13 手之後保存結果並非 `connect_four`。
- **需求依據**：FR-006、US1-6

#### BE-17 反向斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止反向斜連四裁定錯誤。
- **前置條件**：Fixture「API 空局」；雙方輪流按欄序列 7,6,6,5,1,5,5,4,1,4,2,4,4 先下前 12 手。
- **輸入**：第 13 手由小明送操作 113、本局識別、手數 13、欄 4。
- **觀測通道**：命令回應、唯讀 `OnlineRoomStore.savedGame(roomId)`，之後雙方各同步一次。
- **預期輸出**：200，雙方快照皆保有 13 手、`status` 為 `finished`、`result` 為 `connect_four`、勝方為小明、下一手及當前玩家皆空；欄 7 至 4 分別為列 1 至 4。保存結果及勝方與回應相同。
- **必須不變**：先前棋步及先手。
- **預期 Red**：第 13 手之後保存結果並非 `connect_four`。
- **需求依據**：FR-006、US1-6

#### BE-18 滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止滿盤和局裁定錯誤。
- **前置條件**：Fixture「API 空局」；雙方輪流按欄序列 6,3,4,3,5,3,4,1,3,1,2,5,5,7,1,4,2,7,6,1,7,4,4,4,7,2,6,6,1,7,2,6,2,1,5,7,5,3,6,3,2,5 先下前 41 手。
- **輸入**：第 42 手由小華送操作 142、本局識別、手數 42、欄 5。
- **觀測通道**：命令回應、唯讀 `OnlineRoomStore.savedGame(roomId)`，之後雙方各同步一次。
- **預期輸出**：200，雙方快照皆保有 42 手、`status` 為 `finished`、`result` 為 `draw`、勝方為空值、下一手及當前玩家皆空；全盤無連四。保存結果及勝方與回應相同。
- **必須不變**：先前棋步及先手。
- **預期 Red**：第 42 手之後保存結果並非 `draw`。
- **需求依據**：FR-006、US1-6

#### BE-19 最後一格連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止最後一格連四裁定錯誤。
- **前置條件**：Fixture「API 空局」；雙方輪流按欄序列 5,6,4,1,5,4,6,5,1,6,6,3,2,6,4,6,1,4,3,3,4,4,7,5,3,7,7,3,1,3,2,2,2,1,1,7,7,7,5,2,2,5 先下前 41 手。
- **輸入**：第 42 手由小華送操作 142、本局識別、手數 42、欄 5。
- **觀測通道**：命令回應、唯讀 `OnlineRoomStore.savedGame(roomId)`，之後雙方各同步一次。
- **預期輸出**：200，雙方快照皆保有 42 手、`status` 為 `finished`、`result` 為 `connect_four`、勝方為小華、下一手及當前玩家皆空；全盤填滿。保存結果及勝方與回應相同。
- **必須不變**：先前棋步及先手。
- **預期 Red**：第 42 手之後保存結果並非 `connect_four`。
- **需求依據**：FR-006、US1-6

#### BE-20 拒絕終局落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止既定終局再新增棋步。
- **前置條件**：Fixture「API 直連四終局」
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"<操作 50>","gameId":"<本局 gameId>","turnNumber":8,"columnNumber":4}`
- **觀測通道**：HTTP 回應及 唯讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 `GAME_FINISHED`。
- **必須不變**：已確認棋盤、手數、結果與既有棋步等於原 7 手與小明勝。
- **預期 Red**：成功新增第 8 手。
- **需求依據**：FR-005、FR-016、US1-5

#### BE-21 衝突的操作識別

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止相同識別被用於另一個請求。
- **前置條件**：Fixture「API 一手局」
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"<操作 9>","gameId":"<本局 gameId>","turnNumber":1,"columnNumber":5}`
- **觀測通道**：HTTP 回應及 唯讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 `OPERATION_CONFLICT`。
- **必須不變**：已確認棋盤、手數、結果與既有棋步等於輸入前。
- **預期 Red**：改送另一欄後取回成功收據或新增棋步。
- **需求依據**：FR-016

#### FE-01 雙頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／等候與棋盤
- **意圖**：防止雙頁未能完成同一個七手勝局。
- **前置條件**：Fixture「獨立首頁」
- **輸入**：
  1. 小明選「線上雙人」填「暱稱」並按「建立房間」；小華同樣進模式，輸入小華及小明取得的「房碼」，按「加入房間」。
  2. 雙方按「準備」。
  3. 依欄序 1、2、1、2、1、2、1，從顯示「輪到你了」的一方起交替下棋。
- **觀測通道**：兩頁房碼、席位、棋盤、回合與結果
- **預期輸出**：
  1. 兩頁顯示同房碼及相同兩席，各對應自己的暱稱。
  2. 同一 7×6 空盤、0 手、小明先手；只有小明的合法欄可用。
  3. 每步兩頁棋盤、手數與行棋者相同，確認後只有當前玩家可操作；第 7 手同見「小明獲勝」，欄 1 四顆小明的棋且所有欄停用。
- **必須不變**：建房後兩原座位及房碼在整段對局保持原值。
- **預期 Red**：小明已見 7 手與勝方，小華仍見 6 手。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 忽略較舊房間快照

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤同步
- **意圖**：防止晚到舊快照回退棋盤。
- **前置條件**：Fixture「瀏覽器空局」；捕捉小華一個 0 手的同房同步回應並暫留。
- **輸入**：小明落第 1 手到欄 4；小華看見該手後送達暫留的 0 手回應。
- **觀測通道**：小華頁面棋盤與合法欄
- **預期輸出**：仍見第 1 手落於欄 4 底格、已確認手數 1 及「輪到你了」。
- **必須不變**：較新盤面的每格與欄可操作性。
- **預期 Red**：回到 0 手，顯示「等待對手落子」。
- **需求依據**：FR-004、US1-4

#### FE-03 保留同機雙人

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止同機雙人模式失去原有輪替操作。
- **前置條件**：Fixture「獨立首頁」
- **輸入**：按「同機雙人」，使用欄 4。
- **觀測通道**：棋盤、席位與操作狀態
- **預期輸出**：欄 4 底格紅棋，下一手黃方。
- **必須不變**：無，輸入前沒有本案所建立的對象可比對。
- **預期 Red**：落子後仍是紅方。
- **需求依據**：FR-017、US1-8

#### FE-04 保留人機對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止人機對戰模式失去原有輪替操作。
- **前置條件**：Fixture「獨立首頁」
- **輸入**：按「人機對戰」，使用欄 4。
- **觀測通道**：棋盤、席位與操作狀態
- **預期輸出**：呈現玩家及電腦席位，玩家欄 4 落子後電腦走一手，電腦走棋期間不能再下。
- **必須不變**：無，輸入前沒有本案所建立的對象可比對。
- **預期 Red**：玩家能在電腦回合再下一手。
- **需求依據**：FR-017、US1-8

#### FE-05 線上桌遊配色與控制

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤缺少指定的辨識樣式。
- **前置條件**：Fixture「瀏覽器空局」
- **輸入**：小明下第 1 手欄 1，小華以下一個可聚焦欄按鈕下第 2 手欄 2。
- **觀測通道**：房間與棋盤的實際樣式、棋子和欄按鈕
- **預期輸出**：背景 #0B1630；兩棋使用 #F76472 與 #FFD15C，座位和盤面有可讀名稱；字體序列為 `system-ui, -apple-system, BlinkMacSystemFont, sans-serif`。
- **必須不變**：同房座位顏色。
- **預期 Red**：兩色棋顯示成同色。
- **需求依據**：FR-018、US1-8

#### FE-06 顯示房滿

- **類型**：TDD Slice
- **介面／seam**：F1／入房表單
- **意圖**：防止房滿沒有可理解的提示。
- **前置條件**：Fixture「瀏覽器空局」；小美開獨立首頁。
- **輸入**：小美選「線上雙人」，填「暱稱」小美及「房碼」另一個由小明、小華加入但未準備的等候房的實際房碼，按「加入房間」。
- **觀測通道**：小美入房表單
- **預期輸出**：顯示「房間已滿」，小美仍在表單。
- **必須不變**：小美原未入房。
- **預期 Red**：看不到指定錯誤文字。
- **需求依據**：FR-002、US1-2

#### FE-07 顯示房碼失效

- **類型**：TDD Slice
- **介面／seam**：F1／入房表單
- **意圖**：防止房碼失效沒有可理解的提示。
- **前置條件**：Fixture「瀏覽器空局」；小美開獨立首頁。
- **輸入**：小美選「線上雙人」，填「暱稱」小美及「房碼」已依等候房流程建立並由最後一席離開的房碼，按「加入房間」。
- **觀測通道**：小美入房表單
- **預期輸出**：顯示「找不到房間，或房碼已失效」，小美仍在表單。
- **必須不變**：小美原未入房。
- **預期 Red**：看不到指定錯誤文字。
- **需求依據**：FR-002、US1-2

#### NV-01 本機雙頁同步延遲

- **類型**：NFR 驗證
- **介面／seam**：F2、B3／瀏覽器棋盤與 `POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止前景頁落子同步超過 2 秒。
- **前置條件**：Fixture「瀏覽器空局」；環境「延遲量測」。
- **量測步驟**：獨立建局 10 次，每局小明下欄 4 一手，小華確認看見該步與新回合後下欄 5 一手。兩方向各記 10 次，以同一量測時基由送出頁收到成功落子回應計到對手 DOM 同時出現該步與新回合。
- **觀測通道**：成功 HTTP 回應時間及對手頁首次同時出現棋子和新回合的時間。
- **通過門檻**：20 筆皆有效且每筆 ≤ 2.000 秒。
- **執行時機**：US1 唯一 Acceptance Journey 及前端 TDD Slice 均通過後，在本機驗收環境執行。
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-009、FR-010、FR-015、US2-2、US2-4、FR-016、FR-011、SC-004、US2-3、FR-005、FR-008、US2-1
- **Independent Test**：由 FE-08 驗證。

#### DB-03 主動評估暫離及逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`、`members`
- **意圖**：防止未收到新請求的房間在門檻被錯誤評估。
- **前置條件**：Fixture「Store 一手局」；每列重建；甲最後確認 T0，乙初始同甲，僅在超過 5 秒的兩組門檻案例中先用原乙憑證呼叫 `sync`，將乙最後確認置於 T0+28 秒（4.999999 及 5 秒兩列保留 T0，但 5 秒時可由兩席同時暫離）。
- **輸入**：將獨立業務時鐘分別設到 T0+4.999999 秒（尚未暫離）、T0+5 秒（正好暫離）、T0+29.999999 秒（仍可續局）、T0+30 秒（首次逾時）、T0+30.000001 秒（已經逾時），呼叫 `assessRooms(clock)`；在任何同步前取第一次唯讀結果。
- **觀測通道**：首次唯讀 `savedGame(roomId)`、`members(roomId)`；首次唯讀完成後可由甲在該時點同步以驗證公開可見的狀態，暫離本身另由 HTTP 案例檢查。
- **預期輸出**：前 3 列棋局仍 `in_progress`，末 2 列已保存 `timeout` 且勝方小華。4.999999 秒時仍可行棋，5 秒時暫離門檻由後續 HTTP 案例檢查。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；兩席輸入前的最後確認在線時間。
- **預期 Red**：在 29.999999 秒預先裁定，或 30 秒首次唯讀仍為 `in_progress`。
- **需求依據**：FR-009、FR-010、FR-015、US2-2、US2-4

#### DB-04 甲到期時原甲落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止逾期者的play命令漏掉適用的期限效果。
- **前置條件**：Fixture「Store 一手局」；按環境「期限時序」建立乙在線局面，固定 小華先手、小明下一手；從 T0+30 秒起只執行目標命令。
- **輸入**：甲為當前玩家的版本：乙先下欄 4，甲持有效原憑證送手 2 欄 5（操作 51），呼叫 `OnlineRoomStore.play(roomId, tokenHash, operationId, requestHash, gameId, 2, 5, now)`。
- **觀測通道**：命令回傳或拒絕，隨即 首次唯讀 `savedGame(roomId)`、`members(roomId)`；不先調用同步、排程或其他命令。
- **預期輸出**：保存 `timeout`、勝方小華。
- **必須不變**：命令未接納，保存棋步仍恰有一手，兩在線時間維持原值。
- **預期 Red**：拒絕正確但保存仍為 `in_progress`。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-05 甲到期時原甲離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止逾期者的leave命令漏掉適用的期限效果。
- **前置條件**：Fixture「Store 一手局」；按環境「期限時序」建立乙在線局面，固定 小明先手、小華下一手；從 T0+30 秒起只執行目標命令。
- **輸入**：甲持原憑證送離開（操作 52），呼叫 `OnlineRoomStore.leave(roomId, tokenHash, operationId, requestHash, clock)`。
- **觀測通道**：命令回傳或拒絕，隨即 首次唯讀 `savedGame(roomId)`、`members(roomId)`；不先調用同步、排程或其他命令。
- **預期輸出**：保存 `timeout`、勝方小華。
- **必須不變**：離房未接納，兩原席仍可由唯讀介面辨識；在線時間維持原值。
- **預期 Red**：拒絕正確但保存仍為 `in_progress`。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-06 甲到期時原甲同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止逾期者的sync命令漏掉適用的期限效果。
- **前置條件**：Fixture「Store 一手局」；按環境「期限時序」建立乙在線局面，固定 小明先手、小華下一手；從 T0+30 秒起只執行目標命令。
- **輸入**：甲持原憑證同步，呼叫 `OnlineRoomStore.sync(roomId, tokenHash, clock)`。
- **觀測通道**：命令回傳或拒絕，隨即 首次唯讀 `savedGame(roomId)`、`members(roomId)`；不先調用同步、排程或其他命令。
- **預期輸出**：保存 `timeout`、勝方小華。
- **必須不變**：甲不續期；兩席原在線時間保持。
- **預期 Red**：甲被續期，或保存尚無裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-07 甲到期而原乙落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止在線者的play命令漏掉適用的期限效果。
- **前置條件**：Fixture「Store 一手局」；按環境「期限時序」建立乙在線局面，固定 小明先手、小華下一手；從 T0+30 秒起只執行目標命令。
- **輸入**：乙持原憑證送手 2 欄 5（操作 53），呼叫 `OnlineRoomStore.play(roomId, tokenHash, operationId, requestHash, gameId, 2, 5, now)`。
- **觀測通道**：命令回傳或拒絕，隨即 首次唯讀 `savedGame(roomId)`、`members(roomId)`；不先調用同步、排程或其他命令。
- **預期輸出**：保存 `timeout`、勝方小華。
- **必須不變**：落子未接納且仍一手；在線時間維持原值。
- **預期 Red**：拒絕正確但保存仍為 `in_progress`。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-08 甲到期而原乙離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止在線者的leave命令漏掉適用的期限效果。
- **前置條件**：Fixture「Store 一手局」；按環境「期限時序」建立乙在線局面，固定 小明先手、小華下一手；從 T0+30 秒起只執行目標命令。
- **輸入**：乙持原憑證送離開（操作 54），呼叫 `OnlineRoomStore.leave(roomId, tokenHash, operationId, requestHash, clock)`。
- **觀測通道**：命令回傳或拒絕，隨即 首次唯讀 `savedGame(roomId)`、`members(roomId)`；不先調用同步、排程或其他命令。
- **預期輸出**：保存結果為 `timeout`、勝方小華；依已裁定狀態處理離房。
- **必須不變**：甲原在線時間與已存棋步維持。
- **預期 Red**：保存 `resignation`、勝方小明。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-09 乙仍離線時原乙落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止可續局但未返回者的play命令漏掉適用的期限效果。
- **前置條件**：Fixture「Store 一手局」；按環境「期限時序」建立乙待返局面，固定 小明先手、小華下一手；從 T0+30 秒起只執行目標命令。
- **輸入**：乙持原憑證送手 2 欄 5（操作 55），呼叫 `OnlineRoomStore.play(roomId, tokenHash, operationId, requestHash, gameId, 2, 5, now)`。
- **觀測通道**：命令回傳或拒絕，隨即 首次唯讀 `savedGame(roomId)`、`members(roomId)`；不先調用同步、排程或其他命令。
- **預期輸出**：保存的棋局仍 `in_progress`；第 2 手未新增。
- **必須不變**：兩席在線時間與已存棋步維持。
- **預期 Red**：錯將落子視為返回，保存 `timeout` 或新增棋步。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 乙回來取得逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止可續局且返回者的sync命令漏掉適用的期限效果。
- **前置條件**：Fixture「Store 一手局」；按環境「期限時序」建立乙待返局面，固定 小明先手、小華下一手；從 T0+30 秒起只執行目標命令。
- **輸入**：乙持原憑證同步，呼叫 `OnlineRoomStore.sync(roomId, tokenHash, clock)`。
- **觀測通道**：命令回傳或拒絕，隨即 首次唯讀 `savedGame(roomId)`、`members(roomId)`；不先調用同步、排程或其他命令。
- **預期輸出**：保存 `timeout`、勝方小華；小華最後確認為 T0+30 秒。
- **必須不變**：甲的最後確認仍為 T0，原棋步維持。
- **預期 Red**：首次唯讀仍為 `in_progress`。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-11 兩席同時到期時原甲同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止逾期者的sync命令漏掉適用的期限效果。
- **前置條件**：Fixture「Store 一手局」；按環境「期限時序」建立同刻到期局面，固定 小明先手、小華下一手；從 T0+30 秒起只執行目標命令。
- **輸入**：甲持原憑證同步，呼叫 `OnlineRoomStore.sync(roomId, tokenHash, clock)`。
- **觀測通道**：命令回傳或拒絕，隨即 首次唯讀 `savedGame(roomId)`、`members(roomId)`；不先調用同步、排程或其他命令。
- **預期輸出**：保存 `void` 且無勝方。
- **必須不變**：兩席在線時間及原棋步維持。
- **預期 Red**：保存 `timeout`，或甲期限延長。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-12 兩席同時到期時原乙離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止逾期者的leave命令漏掉適用的期限效果。
- **前置條件**：Fixture「Store 一手局」；按環境「期限時序」建立同刻到期局面，固定 小明先手、小華下一手；從 T0+30 秒起只執行目標命令。
- **輸入**：乙持原憑證送離開（操作 56），呼叫 `OnlineRoomStore.leave(roomId, tokenHash, operationId, requestHash, clock)`。
- **觀測通道**：命令回傳或拒絕，隨即 首次唯讀 `savedGame(roomId)`、`members(roomId)`；不先調用同步、排程或其他命令。
- **預期輸出**：保存 `void` 且無勝方。
- **必須不變**：離房未接納，原席、棋步與時間維持。
- **預期 Red**：回傳拒絕但沒有保存作廢。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-13 首次重連更新原席而不改棋局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止有效同步未保存新的在線時間。
- **前置條件**：Fixture「Store 一手局」；乙在 T0+28 秒以原摘要同步，甲僅有 T0 的確認。
- **輸入**：固定 T0+29.999999 秒，原甲呼叫 `sync(roomId, tokenHash, clock)`。
- **觀測通道**：同步回傳及 首次唯讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：回傳原席位與本局，甲已保存的最後確認在線時間為 T0+29.999999 秒。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；乙的確認時間仍 T0+28 秒。
- **預期 Red**：同步看似恢復，但首讀仍見甲的 T0。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-22 5 秒前與正好 5 秒的行棋資格

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止暫離門檻被提早或延後。
- **前置條件**：Fixture「API 一手局」；小華為第 2 手玩家；每列獨立，小華於 T0+4 秒同步、甲保持 T0。
- **輸入**：在 T0+4.999999 秒及 T0+5 秒兩列，由小華先同步，再以操作 60、手 2、欄 5 送出落子。
- **觀測通道**：同步、落子 HTTP 回應及首次唯讀棋步。
- **預期輸出**：前列 `playing` 且落子 200、新增第 2 手；後列 `paused`、甲 `away` 且落子 409 `GAME_PAUSED`，仍一手、`in_progress`。
- **必須不變**：原第 1 手；後列原結果與手數維持。
- **預期 Red**：後列落子成功，或前列已暫停。
- **需求依據**：FR-009、FR-005、US2-2

#### BE-23 對局離房只確認一次認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止主動離房未形成唯一認輸結果。
- **前置條件**：Fixture「API 一手局」；在同一 T0 進行。
- **輸入**：小明以原憑證送 `{"operationId":"<操作 61>"}`，遺失回應後重送；小華再送同步。
- **觀測通道**：兩次離房回應、首次 首次唯讀 `savedGame(roomId)`、`members(roomId)`、小華同步。
- **預期輸出**：兩次 200、原收據相同、`room` 皆空；已保存 `resignation`、勝方小華；小華見 `finished` 且無下一手。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；小華確認時間在其同步前維持 T0。
- **預期 Red**：小華看到仍可走，或裁定勝方為小明。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-24 逾時玩家落子被拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **意圖**：防止「逾時玩家落子被拒」的期限結果錯誤。
- **前置條件**：Fixture「API 一手局」；環境「期限時序」的乙在線局面，預設 T0+30 秒。
- **輸入**：小明先用小華先手版本成為第 2 手當前玩家；送 `POST /api/online/rooms/{roomId}/moves`，手 2、欄 5、操作 62；落子請求帶原 `gameId` 與所列 `turnNumber`、`columnNumber`；操作識別採環境 UUID。
- **觀測通道**：目標 HTTP 回應後立刻 首次唯讀 `savedGame(roomId)`、`members(roomId)`；首次讀取前不發額外同步。
- **預期輸出**：403 `RECONNECT_EXPIRED`，保存的結果為 `timeout`、勝方小華。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；除有權同步的原發起者外，其他有效席位的在線時間不得改寫。
- **預期 Red**：落子成功，或最先唯讀仍為 `in_progress`。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-25 仍在線玩家落子由既定逾時鎖定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **意圖**：防止「仍在線玩家落子由既定逾時鎖定」的期限結果錯誤。
- **前置條件**：Fixture「API 一手局」；環境「期限時序」的乙在線局面，預設 T0+30 秒。
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/moves`，手 2、欄 5、操作 63；落子請求帶原 `gameId` 與所列 `turnNumber`、`columnNumber`；操作識別採環境 UUID。
- **觀測通道**：目標 HTTP 回應後立刻 首次唯讀 `savedGame(roomId)`、`members(roomId)`；首次讀取前不發額外同步。
- **預期輸出**：拒絕落子且保存 `timeout`、勝方小華。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；除有權同步的原發起者外，其他有效席位的在線時間不得改寫。
- **預期 Red**：落子成功，或變成其他勝方。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-26 逾時玩家離房被拒

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **意圖**：防止「逾時玩家離房被拒」的期限結果錯誤。
- **前置條件**：Fixture「API 一手局」；環境「期限時序」的乙在線局面，預設 T0+30 秒。
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/leave`，操作 64；落子請求帶原 `gameId` 與所列 `turnNumber`、`columnNumber`；操作識別採環境 UUID。
- **觀測通道**：目標 HTTP 回應後立刻 首次唯讀 `savedGame(roomId)`、`members(roomId)`；首次讀取前不發額外同步。
- **預期輸出**：403 `RECONNECT_EXPIRED`，讀回原兩席及 `timeout`、小華勝。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；除有權同步的原發起者外，其他有效席位的在線時間不得改寫。
- **預期 Red**：逾時原甲仍可離房，或保留 `in_progress`。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-27 在線者離房沿用逾時勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **意圖**：防止「在線者離房沿用逾時勝負」的期限結果錯誤。
- **前置條件**：Fixture「API 一手局」；環境「期限時序」的乙在線局面，預設 T0+30 秒。
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/leave`，操作 65；落子請求帶原 `gameId` 與所列 `turnNumber`、`columnNumber`；操作識別採環境 UUID。
- **觀測通道**：目標 HTTP 回應後立刻 首次唯讀 `savedGame(roomId)`、`members(roomId)`；首次讀取前不發額外同步。
- **預期輸出**：200、`room` 空，保存 `timeout`、勝方小華。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；除有權同步的原發起者外，其他有效席位的在線時間不得改寫。
- **預期 Red**：存成 `resignation`、勝方小明。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-28 到期玩家只能讀等候

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **意圖**：防止「到期玩家只能讀等候」的期限結果錯誤。
- **前置條件**：Fixture「API 一手局」；環境「期限時序」的乙待返局面，預設 T0+30 秒。
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/sync`；落子請求帶原 `gameId` 與所列 `turnNumber`、`columnNumber`；操作識別採環境 UUID。
- **觀測通道**：目標 HTTP 回應後立刻 首次唯讀 `savedGame(roomId)`、`members(roomId)`；首次讀取前不發額外同步。
- **預期輸出**：200，`status` 為 `paused`、甲 `expired`、乙 `away`、`canAct` 為 false，甲時間仍 T0。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；除有權同步的原發起者外，其他有效席位的在線時間不得改寫。
- **預期 Red**：甲續期或房間直接判勝。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-29 仍有效但未同步的落子不構成返回

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **意圖**：防止「仍有效但未同步的落子不構成返回」的期限結果錯誤。
- **前置條件**：Fixture「API 一手局」；環境「期限時序」的乙待返局面，預設 T0+30 秒。
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/moves`，手 2、欄 5、操作 66；落子請求帶原 `gameId` 與所列 `turnNumber`、`columnNumber`；操作識別採環境 UUID。
- **觀測通道**：目標 HTTP 回應後立刻 首次唯讀 `savedGame(roomId)`、`members(roomId)`；首次讀取前不發額外同步。
- **預期輸出**：409 `GAME_PAUSED`，保存棋局仍 `in_progress`，乙時間仍 T0+24 秒。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；除有權同步的原發起者外，其他有效席位的在線時間不得改寫。
- **預期 Red**：小華時間被更新或保存逾時勝。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-30 未到期對手同步取得逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **意圖**：防止「未到期對手同步取得逾時勝」的期限結果錯誤。
- **前置條件**：Fixture「API 一手局」；環境「期限時序」的乙待返局面，預設 T0+30 秒。
- **輸入**：小華送 `POST /api/online/rooms/{roomId}/sync`；落子請求帶原 `gameId` 與所列 `turnNumber`、`columnNumber`；操作識別採環境 UUID。
- **觀測通道**：目標 HTTP 回應後立刻 首次唯讀 `savedGame(roomId)`、`members(roomId)`；首次讀取前不發額外同步。
- **預期輸出**：200，`finished`、`timeout`、勝方小華，乙時間為 T0+30 秒。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；除有權同步的原發起者外，其他有效席位的在線時間不得改寫。
- **預期 Red**：看到仍等待或反判小明勝。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-31 雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **意圖**：防止「雙方到期作廢」的期限結果錯誤。
- **前置條件**：Fixture「API 一手局」；環境「期限時序」的同刻到期局面，預設 T0+30 秒。
- **輸入**：小明送 `POST /api/online/rooms/{roomId}/sync`；落子請求帶原 `gameId` 與所列 `turnNumber`、`columnNumber`；操作識別採環境 UUID。
- **觀測通道**：目標 HTTP 回應後立刻 首次唯讀 `savedGame(roomId)`、`members(roomId)`；首次讀取前不發額外同步。
- **預期輸出**：200，`finished`、`void`，勝方空，終局不可行棋。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；除有權同步的原發起者外，其他有效席位的在線時間不得改寫。
- **預期 Red**：過期同步獲得新期限或有人勝。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-32 第二位到期前後的結局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **意圖**：防止「第二位到期前後的結局」的期限結果錯誤。
- **前置條件**：Fixture「API 一手局」；環境「期限時序」的乙待返局面，預設 T0+30 秒。
- **輸入**：甲持原憑證送 `POST /api/online/rooms/{roomId}/sync`；獨立重建後分別固定為 T0+53.999999 秒與 T0+54 秒；落子請求帶原 `gameId` 與所列 `turnNumber`、`columnNumber`；操作識別採環境 UUID。
- **觀測通道**：目標 HTTP 回應後立刻 首次唯讀 `savedGame(roomId)`、`members(roomId)`；首次讀取前不發額外同步。
- **預期輸出**：兩次皆 200；第一列 `paused`、`in_progress`，第二列 `finished`、`void`，勝方空。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；除有權同步的原發起者外，其他有效席位的在線時間不得改寫。
- **預期 Red**：提早作廢或在 T0+54 秒仍等待。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-33 重啟後在期限內同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟遺失未到期的原席與棋局。
- **前置條件**：Fixture「API 一手局」；小華在 T0+28 秒同步後關閉 HTTP 服務，保留同一 MySQL。
- **輸入**：業務時鐘固定 T0+29.999999 秒重啟 HTTP；小明用原 Bearer 送 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：HTTP 回應與 首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：200；原房、原 `youMemberId`、原 `game.id`、欄 4 底格、`moveCount` 1、`turnNumber` 2、目前行棋小華、`result` `in_progress`，狀態 `playing`。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別與小華時間。
- **預期 Red**：開出新局或把原甲判逾期。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-34 房碼不能取回原席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止外人用房碼冒領離線原席。
- **前置條件**：Fixture「API 一手局」；甲離線，乙在 T0+24 秒同步，固定 T0+25 秒。
- **輸入**：小美以自己的有效憑證、操作 67、暱稱小美及原房碼嘗試加入，再以小美憑證送 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：HTTP 回應與 首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：加入 409 `ROOM_UNAVAILABLE`，同步 403 `ROOM_FORBIDDEN`，無該房快照。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；兩席最後在線時間。
- **預期 Red**：小美獲得甲的原席或盤面。
- **需求依據**：FR-011、FR-016、US2-3

#### FE-08 隔離連線後返回原座或到期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／原分頁恢復及終局
- **意圖**：防止已確認棋局在原分頁斷線恢復或裁定時遺失。
- **前置條件**：Fixture「瀏覽器空局」；返回、逾時及作廢分支各用獨立新局。
- **輸入**：
  1. 小明在欄 4 落一手，兩頁確認之後隔離小明。
  2. 以業務時鐘在 T0+5 秒讓小華同步並查看棋盤。
  3. 返回分支讓小華於 T0+28 秒保持在線，小明於 T0+29 秒解除隔離並在原分頁重整。
  4. 逾時分支讓小華於 T0+28 秒同步，甲保持隔離；到 T0+30 秒讓小華同步，再讓甲重整。
  5. 作廢分支第 1 手後隔離兩頁，沒有再確認在線；到 T0+30 秒才恢復連線。
- **觀測通道**：兩頁棋盤、原席、行棋指示與結果提示
- **預期輸出**：
  1. 兩頁同見欄 4 底格及一手。
  2. 小華看到「等待重連」及原一手，合法欄均停用。
  3. 原分頁回到原席、同房同盤；仍一手，輪到小華。
  4. 小華獲勝，頁面顯示對手逾時且鎖盤；甲遲到不改勝方。
  5. 雙方看到「對局作廢。雙方重連均已逾時」，原一手保留且落子停用。
- **必須不變**：各分支的原座位識別與第 1 手。
- **預期 Red**：重整回到另一個座位或清空已確認盤面。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-09 認輸結果對手可見

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止對手在認輸後仍看到進行中的棋局。
- **前置條件**：Fixture「瀏覽器空局」
- **輸入**：小明按「離開房間」並接受「離開將判為認輸」。
- **觀測通道**：小華頁面
- **預期輸出**：顯示「小華獲勝。小明已認輸」，欄按鈕停用。
- **必須不變**：原空棋盤及 0 手。
- **預期 Red**：仍可在棋盤落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-012、FR-015、FR-016、SC-005、US3-1、FR-013、US3-2、FR-010、FR-011、SC-004、FR-014、US3-3
- **Independent Test**：由 FE-10 驗證。

#### BE-35 訊息同序讀回且重送不新增

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送訊息新增重複項目。
- **前置條件**：Fixture「API 一手局」
- **輸入**：小明送 `{"operationId":"<操作 71>","messageText":"你好"}`，遺失回應後同憑證重送；小華送 `{"operationId":"<操作 72>","messageText":"好棋"}`；兩席各唯讀一次。
- **觀測通道**：HTTP 回應、`GET /api/online/rooms/{roomId}/messages`（原房內席位的唯讀清單）及 首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：三次 200，小明兩次收據相同；雙方清單有且只有按序號 1、2 排列的「小明／你好」、「小華／好棋」，發訊者識別與原席一致。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別及兩席最後在線時間；第 1 手仍使小華為下一位。
- **預期 Red**：讀回兩筆「你好」，或第二筆順序錯。
- **需求依據**：FR-012、FR-015、FR-016、SC-005、US3-1

#### BE-36 拒絕房外讀

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止只持房碼的外人讀入房內訊息。
- **前置條件**：Fixture「API 兩訊息局」
- **輸入**：小美以獨立有效 Bearer 嘗試 `GET /api/online/rooms/{roomId}/messages`。
- **觀測通道**：HTTP 回應、`GET /api/online/rooms/{roomId}/messages`（原房內席位的唯讀清單）及 首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：403 `ROOM_FORBIDDEN`，無訊息；整份回應無房間或訊息內容。
- **必須不變**：原兩則訊息與棋局、在線時間維持。
- **預期 Red**：房外讀得到 200。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-37 拒絕房外寫

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止只持房碼的外人寫入房內訊息。
- **前置條件**：Fixture「API 兩訊息局」
- **輸入**：小美以獨立有效 Bearer 嘗試 `POST /api/online/rooms/{roomId}/messages`，本文為 `{"operationId":"<操作 73>","messageText":"我在外面"}`。
- **觀測通道**：HTTP 回應、`GET /api/online/rooms/{roomId}/messages`（原房內席位的唯讀清單）及 首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：403 `ROOM_FORBIDDEN`，原清單仍只有「你好」、「好棋」。
- **必須不變**：原兩則訊息與棋局、在線時間維持。
- **預期 Red**：房外寫得到 200。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-38 聊天純空白

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白輸入被錯誤判定。
- **前置條件**：Fixture「API 兩訊息局」
- **輸入**：小明送操作 74，`messageText` 為兩個 U+0020 空格。
- **觀測通道**：HTTP 回應、`GET /api/online/rooms/{roomId}/messages`（原房內席位的唯讀清單）及 首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：400 `MESSAGE_BLANK`。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別及兩席最後在線時間；原兩筆訊息的序號、作者、文字與相對順序。
- **預期 Red**：接受並新增第 3 筆。
- **需求依據**：FR-013、US3-2

#### BE-39 聊天101 碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止101 碼位輸入被錯誤判定。
- **前置條件**：Fixture「API 兩訊息局」
- **輸入**：小明送操作 74，`messageText` 為101 個「好」。
- **觀測通道**：HTTP 回應、`GET /api/online/rooms/{roomId}/messages`（原房內席位的唯讀清單）及 首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：400 `MESSAGE_TOO_LONG`。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別及兩席最後在線時間；原兩筆訊息的序號、作者、文字與相對順序。
- **預期 Red**：接受並新增第 3 筆。
- **需求依據**：FR-013、US3-2

#### BE-40 聊天100 碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止100 碼位輸入被錯誤判定。
- **前置條件**：Fixture「API 兩訊息局」
- **輸入**：小明送操作 74，`messageText` 為99 個「好」加一個「😀」。
- **觀測通道**：HTTP 回應、`GET /api/online/rooms/{roomId}/messages`（原房內席位的唯讀清單）及 首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：200；新增序號 3 並保留全部 100 碼位。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別及兩席最後在線時間；原兩筆訊息的序號、作者、文字與相對順序。
- **預期 Red**：將 100 碼位當成超長。
- **需求依據**：FR-013、US3-2

#### BE-41 有權玩家可在等候及終局聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止有會籍的玩家因非進行中的棋局被排除。
- **前置條件**：Fixture「API 雙席房」與 Fixture「API 直連四終局」 分別獨立。
- **輸入**：小明以原憑證送 `{"operationId":"<操作 75>","messageText":"下次見"}`，小華用原憑證讀回。
- **觀測通道**：HTTP 回應、`GET /api/online/rooms/{roomId}/messages`（原房內席位的唯讀清單）及 首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：送出 200；兩個獨立情境的第一筆皆為小明的「下次見」。
- **必須不變**：等候房無棋局，終局的原結果、勝方與七手，兩席在線時間。
- **預期 Red**：終局或等候房的原席遭拒。
- **需求依據**：FR-012

#### BE-42 逾時席發訊息前先保存逾時勝負

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止逾時席發訊息前先保存逾時勝負的期限效果遺漏。
- **前置條件**：Fixture「API 一手局」；採環境「期限時序」的乙在線局面，T0+30 秒開始只允許目標請求。
- **輸入**：小明以原憑證送 `{"operationId":"<操作 76>","messageText":"還在嗎"}`。
- **觀測通道**：HTTP 回應後立即 首次唯讀 `savedGame(roomId)`、`members(roomId)`，再用可讀之原房內身分讀 `GET /api/online/rooms/{roomId}/messages`；首讀前不得同步。
- **預期輸出**：403 `RECONNECT_EXPIRED`；已保存 `timeout`、勝方小華，沒有新訊息。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；雙方原在線時間。
- **預期 Red**：403 正確但首次唯讀仍為 `in_progress`。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-43 在線席發訊息前保存逾時勝負

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止在線席發訊息前保存逾時勝負的期限效果遺漏。
- **前置條件**：Fixture「API 一手局」；採環境「期限時序」的乙在線局面，T0+30 秒開始只允許目標請求。
- **輸入**：小華以原憑證送 `{"operationId":"<操作 76>","messageText":"還在嗎"}`。
- **觀測通道**：HTTP 回應後立即 首次唯讀 `savedGame(roomId)`、`members(roomId)`，再用可讀之原房內身分讀 `GET /api/online/rooms/{roomId}/messages`；首讀前不得同步。
- **預期輸出**：200；訊息序號 1；已保存 `timeout`、勝方小華。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；雙方原在線時間。
- **預期 Red**：訊息成功，但首次唯讀仍為 `in_progress`。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-44 離線未到期席的發訊息不構成返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止離線未到期席的發訊息不構成返回的期限效果遺漏。
- **前置條件**：Fixture「API 一手局」；採環境「期限時序」的乙待返局面，T0+30 秒開始只允許目標請求。
- **輸入**：小華以原憑證送 `{"operationId":"<操作 76>","messageText":"還在嗎"}`。
- **觀測通道**：HTTP 回應後立即 首次唯讀 `savedGame(roomId)`、`members(roomId)`，再用可讀之原房內身分讀 `GET /api/online/rooms/{roomId}/messages`；首讀前不得同步。
- **預期輸出**：200；訊息序號 1；保存棋局仍 `in_progress`。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；乙最後確認仍為 T0+24 秒、甲為 T0。
- **預期 Red**：發訊息後乙的時間被改寫，或誤判乙已返回而獲勝。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-45 逾時席發訊息保留等待

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止逾時席發訊息保留等待的期限效果遺漏。
- **前置條件**：Fixture「API 一手局」；採環境「期限時序」的乙待返局面，T0+30 秒開始只允許目標請求。
- **輸入**：小明以原憑證送 `{"operationId":"<操作 76>","messageText":"還在嗎"}`。
- **觀測通道**：HTTP 回應後立即 首次唯讀 `savedGame(roomId)`、`members(roomId)`，再用可讀之原房內身分讀 `GET /api/online/rooms/{roomId}/messages`；首讀前不得同步。
- **預期輸出**：403 `RECONNECT_EXPIRED`；保存棋局仍 `in_progress`，未新增訊息。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；兩席最後確認時間仍是 T0、T0+24 秒。
- **預期 Red**：錯判甲返場或乙已獲勝。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-46 雙方到期拒絕訊息時保存作廢

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止雙方到期拒絕訊息時保存作廢的期限效果遺漏。
- **前置條件**：Fixture「API 一手局」；採環境「期限時序」的同刻到期局面，T0+30 秒開始只允許目標請求。
- **輸入**：小華以原憑證送 `{"operationId":"<操作 76>","messageText":"還在嗎"}`。
- **觀測通道**：HTTP 回應後立即 首次唯讀 `savedGame(roomId)`、`members(roomId)`，再用可讀之原房內身分讀 `GET /api/online/rooms/{roomId}/messages`；首讀前不得同步。
- **預期輸出**：403 `RECONNECT_EXPIRED`；已保存 `void` 且無勝方，未新增訊息。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別；兩席最後確認仍為 T0。
- **預期 Red**：拒絕正確但首次唯讀仍為 `in_progress`。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-47 純讀聊天不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`GET /api/online/rooms/{roomId}/messages`、`members`
- **意圖**：防止讀取訊息被當作在線更新。
- **前置條件**：Fixture「API 兩訊息局」；將時鐘推到 T0+4 秒。
- **輸入**：小華用原憑證讀 `GET /api/online/rooms/{roomId}/messages`。
- **觀測通道**：回應後立即 首次唯讀 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：200，讀回同兩則訊息。
- **必須不變**：原第 1 手（欄 4、列 1）、先手、房間與未主動離席者的識別及兩席最後在線時間；原訊息序列、暱稱及文字。
- **預期 Red**：小華最後確認從 T0 變成 T0+4 秒。
- **需求依據**：FR-010、FR-012、FR-015

#### FE-10 雙頁聊天重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4／聊天室、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重整後訊息的房內順序或房外隔離失效。
- **前置條件**：Fixture「瀏覽器空局」；小美用第三個獨立首頁。
- **輸入**：
  1. 小明於欄 4 落一手，然後送「你好」，小華收到後送「好棋」。
  2. 小華重整同一分頁，以原身分恢復。
  3. 小美只持房碼，用自己的身分嘗試讀寫該房訊息。
- **觀測通道**：兩頁聊天順序、暱稱、棋盤和輪次；房外頁及拒絕回應
- **預期輸出**：
  1. 兩頁依序看到「小明／你好」「小華／好棋」，棋盤一手、輪到小華。
  2. 小華仍是原席，兩則按原順序及發訊者顯示，一手與輪替維持。
  3. 小美看到「僅房內玩家可讀取或傳送訊息」，收到的房內訊息為 0 則，原兩人的清單未被修改。
- **必須不變**：完成第一手後，聊天和重整前後的棋盤、手數及輪次。
- **預期 Red**：重整後清單變成「好棋」在前，或房外能看到任一則。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-11 標記符號原樣顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入及清單
- **意圖**：防止聊天文字被解析成標記。
- **前置條件**：Fixture「瀏覽器空局」
- **輸入**：小明送 `<b>將軍</b>`。
- **觀測通道**：小華聊天清單的可見文字和訊息內容
- **預期輸出**：可見文字恰為 `<b>將軍</b>`，該訊息只有文字內容。
- **必須不變**：原棋局盤面及回合。
- **預期 Red**：只顯示粗體「將軍」。
- **需求依據**：FR-014、US3-3

#### FE-12 聊天空白提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與錯誤提示
- **意圖**：防止空白訊息的錯誤提示缺漏。
- **前置條件**：Fixture「瀏覽器空局」；小明先送一則「你好」。
- **輸入**：小華輸入兩個空格並嘗試傳送。
- **觀測通道**：小華聊天輸入區、草稿及清單
- **預期輸出**：顯示「請輸入訊息」，草稿保留。
- **必須不變**：原一列「小明／你好」、盤面與回合。
- **預期 Red**：清單多出一則違規文字，或未提示。
- **需求依據**：FR-013、US3-2

#### FE-13 聊天過長提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與錯誤提示
- **意圖**：防止過長訊息的錯誤提示缺漏。
- **前置條件**：Fixture「瀏覽器空局」；小明先送一則「你好」。
- **輸入**：小華輸入101 個「好」並嘗試傳送。
- **觀測通道**：小華聊天輸入區、草稿及清單
- **預期輸出**：顯示「訊息最多 100 字」，草稿保留。
- **必須不變**：原一列「小明／你好」、盤面與回合。
- **預期 Red**：清單多出一則違規文字，或未提示。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 無額外延遲時，對手在 2 秒內看到落子及新回合 | NFR 驗證 | NV-01 | 衡量兩方向及不同同步週期的實機畫面延遲 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03、BE-04、BE-08、FE-06、FE-07 |
| FR-003 | US1 | BE-05、FE-01 |
| FR-004 | US1 | BE-09、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-09、BE-10、BE-11、BE-12、BE-13、BE-20、BE-22 |
| FR-006 | US1 | BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、FE-01 |
| FR-007 | US1 | BE-07、BE-08 |
| FR-008 | US2 | BE-23、FE-09 |
| FR-009 | US2 | DB-03、BE-22、FE-08 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、FE-08、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47 |
| FR-011 | US2、US3 | DB-13、BE-33、BE-34、FE-08、FE-10 |
| FR-012 | US3 | BE-35、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、FE-10 |
| FR-013 | US3 | BE-36、BE-37、BE-38、BE-39、BE-40、FE-10、FE-12、FE-13 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、FE-08、BE-35、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、FE-10 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-05、BE-06、BE-07、BE-09、BE-20、BE-21、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-34、BE-35、BE-36、BE-37、BE-42、BE-43、BE-44、BE-45、BE-46 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | BE-09 |
| SC-004 | US2、US3 | DB-13、BE-33、FE-08、FE-10 |
| SC-005 | US3 | BE-35、BE-36、BE-37、FE-10 |

- FR-005、FR-016、SC-003 的錯誤碼、並行請求與首次保存斷言以後端測試為準。畫面測獨立明文的控制與結果，無法替代拒絕後的首個唯讀。
- FR-017、FR-018、SC-001、SC-002、NFR-001 的模式、樣式及雙頁結果由瀏覽器驗證。後端不渲染畫面也不觀察雙頁計時。
- FR-014 的純文字呈現由瀏覽器驗證；REST 的純文字返還可由聊天代表案例觀察。

undefined

## 風險與未涵蓋

- **HTTP 歸因**。BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32 與 BE-42、BE-43、BE-44、BE-45、BE-46 首讀之前背景排程仍可能已代寫裁定。Store 隔離案例覆蓋列出的落子、離房及同步條件；HTTP 的傳輸、角色、錯誤與結果可驗。B4 無已知等價公開發送入口，未證明由 POST 自身在回應前提交裁定。需可獨立停控背景評估或可證明寫入者與提交先後的公開證據，不能以固定等待代替。
- **定時評估**。Store 直接案例證實計畫中應測的交易效果。實際 `online` 排程是否啟動、何時開始某房交易，以及資料錯誤後的房級回滾與下次自動重評，現有參考缺少可重現的控制及觀測證據。
- **授權與交易部署**。研究摘錄是參考宣告，沒有完整 wiring 或可執行應用。跨房的收據鍵衝突回滾、已提交前的中途失敗注入與回復只能在可控制的交易邊界補驗；本計畫的正常重送與併發結果不證明每個故障點。D4 尚無公開 Store 方法，持久排序先以 B4 和原分頁恢復驗證。
- **未指定細節**。FR-017 的電腦選欄算法、錯誤回應的任意繁體中文訊息及非固定畫面文案不寫死。FR-018 的樣式可驗，主觀的可讀性只依 UI 文件給出的名稱、欄控制及樣式要求驗證。
