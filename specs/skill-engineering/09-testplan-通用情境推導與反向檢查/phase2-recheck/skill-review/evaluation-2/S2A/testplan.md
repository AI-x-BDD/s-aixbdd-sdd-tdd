# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md` 與專案內的參考宣告。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史清單，依 `spec.md` Out of Scope 排除。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立共用的准入、開局、行棋及房間讀回能力。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 用已確認第一手的房間、原席位和離房入口驗證期限與裁定。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 用對局盤面驗證聊天的隔離，用已驗證的重連與裁定前提核對聊天交互作用。 |

- 依賴順序與產品優先序一致。案例各自重建房間。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O1、O3、O5 和 §4 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O2、§4–5 | US1、US2、US3 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O3、§4–5 | US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages、Message | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 公開規則、MySQL 8.4 Testcontainers 資料整合、Spring Boot Test HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium，獨立瀏覽器情境走真 HTTP 與隔離資料庫 | `npm --prefix connect-four/frontend run test:e2e` |

測試命令與隔離配置依 `research.md` §4。介面以下均為規劃能力，待各自案例所需入口實作後可用。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| `OnlineRoomStore.createRoom`、`registerRoom`、`addMember`、`joinRoom`、`ready`、`members` | D1 | 准入與準備寫入、席位競爭、持久收據 | HTTP Bearer 轉換與畫面 |
| `OnlineRoomStore.createGame`、`addMove`、`play`、`moves`、`savedGame` | D2 | 已提交棋步及終局的錯存與漏存 | 按鈕及傳輸 |
| `OnlineRoomStore.sync`、`leave`、`assessRooms`、`members` | D2、D3 | 期限交易、原席位在線時間及裁定保存 | HTTP 授權及排程是否接線 |
| `OnlineRoom.play`、`snapshot`、`evaluate`、`checkIn`、`resign`、`finish` | B2、B3 | 純規則可分辨落點、勝負、門檻 | 授權、交易提交及網路接線 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | HTTP 准入、重送及開局 | 多頁呈現 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | 行棋權限、盤面及收據 | 首讀前若有別的裁定者，不能單憑 HTTP 結果證明寫入者 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | 原憑證、回應、續期、離房與裁定 | 同步會評估及可能續期，不能作為其他操作的第一個保存證據 |
| `GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages` | B4、D4 | 聊天權限、純文字、排序與保存 | GET 只讀訊息，不能取證裁定，POST 的裁定來源可能受排程干擾 |

### 瀏覽器

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| 首頁模式選單、房間表單及準備 | F1 | 准入提示、座位、準備與既有模式入口 | 交易鎖、任意併發交錯 |
| 棋盤欄按鈕、回合文字、結果、晚到同房同步回應 | F2 | 合法欄、舊盤回退、共同勝方與同步時限 | 交易寫入者 |
| 離房確認、隔離連線、原頁重整 | F3 | 認輸、斷線提示、原身分接續 | 秒級邊界及寫入歸因 |
| 聊天輸入、訊息清單及房外頁 | F4 | 文字、順序、草稿和資訊隔離 | 權限判定的全部路徑 |

### 期限操作的公開邊界

- 第一個持久化觀測使用 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`。參考摘錄只有 SELECT，前兩者讀棋局裁定與棋步，後者讀現有席位及最後在線。房況由操作回傳確認。訊息 GET 不續期，但也不提供棋局或期限。HTTP 同步、頁面輪詢、行棋、離開、發訊息及定時評估均可能先寫，須依下列各案排除。開房、加房、準備不會在既有對局中執行同一裁定。依 `research.md` §2–4、`plan.md` B3 與 OpenAPI 的期限總則。
- 行棋（DB-06、BE-16、BE-17）：HTTP 與 `OnlineRoomService.play` 都帶原憑證，進入完整應用時仍可能與定時處理重疊。直接 `OnlineRoomStore.play` 帶同一會員的 tokenHash、房與棋局、正確輪次、操作 ID 與時點，接續同房交易，可隔離背景程序及其後的同步。對手在線時核對逾期請求方判負，輪到在線方時核對對手到期後棋步被拒並記在線方勝。純 `OnlineRoom.play`／evaluate／finish 少了會員交易與保存。HTTP 案保留接線、拒絕與實際授權。
- 離開（DB-07、DB-09、BE-18、BE-19）：HTTP 與 `OnlineRoomService.leave` 有原身分及離房語意。直接 `OnlineRoomStore.leave` 用相同席位、房、操作識別與時鐘，分開驗證到期者遭拒仍裁定、仍有資格者在對手到期時先裁定再離開，以及暫停中離房判認輸。純 resign／finish、定時評估及同步皆不能同時驗證離房結果與原操作者的會籍效果。
- 同步（DB-05、DB-08、BE-15、FE-08）：HTTP 與 `OnlineRoomService.sync` 按實際憑證恢復，直接 `OnlineRoomStore.sync` 保留原會員、先評估後續期及保存。分開比較期限內返回、到期者返回、尚有資格的對手返回與雙方到期。純 checkIn／evaluate 缺保存，定時評估不替會員報到。瀏覽器驗重整和原身分。
- 定時評估（DB-10）：`OnlineRoomStore.assessRooms` 自身是裁定寫入者，可在沒有 HTTP 的資料環境直接叫用。定時處理參考另呼叫 `rooms.assessRooms()`，服務建構與獨立排程控制未經驗證。不得以同步補算通過來確認定時工作。
- 聊天（BE-25～BE-27）：畫面發送和 HTTP POST 能執行同一發訊息操作，只有 HTTP 便於固定角色、時間及精確提交。參考資料無獨立交易型發訊息公開入口。行棋、離開、同步、定時評估可另寫裁定，均不能代替聊天的授權、訊息寫入或拒絕。以唯讀棋局及訊息作最早可用觀測。HTTP 無排程隔離證據時，保存結果和寫入歸因按風險段限制。

## 測試資料與環境

### 環境

- **資料庫**：各案例及各組資料前，以全新隔離 MySQL 8.4 `connect_four_test` 與相同遷移建立空庫。重啟案例沿用當次資料庫與原憑證。
- **時間**：後端以 `2026-12-13T00:00:00Z` 為 T0。固定非期限案例的時鐘。期限案例按指定微秒推進同一業務時鐘。瀏覽器斷線時受測頁單獨斷線，依所觀察的請求完成與可見狀態進行下一步。時鐘與首手來源依 `research.md` §4 和 `OnlineTestEnvironment` 參考。
- **交易隔離**：資料案例直建接同一測試資料庫的 `OnlineRoomStore`，全程不啟動 HTTP 應用或排程。一次只送出指定目標命令，等回傳或拒絕後立刻用獨立連線的公開讀取取證。HTTP 案沒有其他頁面輪詢，期限案的應用排程狀態依風險段處理。
- **先手**：固定小明先手，指定先手分支單獨固定小華。房碼及服務產生的識別自成功回應擷取。資料層明確傳入的房間、會員、棋局識別分別記為 R、A、B、G，測試輸入使用 00000000-0000-4000-8000-000000000001 至 004，第二個請求者併發時外部會員 C 使用尾數 005。
- **操作資料**：小明、小華、小美及小傑使用彼此獨立的預產分頁憑證。資料層用各身分既定且相異的 32 位元組 tokenHash（依序填滿十六進位 11、22、33、44）。測試傳入的操作 ID 用 `10000000-0000-4000-8000-` 加 12 位十進位數字，從 000000000001 依序遞增，重送用同一值。資料層相同請求沿用同一 requestHash，修改輸入改用相異值。具體請求下文簡寫 `op` 為下一個操作 ID。房間與棋局皆使用對應 Fixture 的識別。
- **瀏覽器**：兩位玩家各用獨立 Chromium 情境。量測接本機測試服務 8194、5194，兩頁在前景且連線且無額外延遲。HTTP 整合環境可用參考中的獨立服務埠。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層單席房 | R、房碼 K7M4PX、A 小明 | 依環境呼叫 `OnlineRoomStore.createRoom(R,"K7M4PX",A,"小明",小明的 tokenHash,T0)` | US1 DB-01 後 |
| 資料層一手房 | R、原會員 A/B，小明先手、欄 1 底格已有一顆，兩人最後在線 T0 | 資料層單席房，以 `joinRoom("K7M4PX",B,"小華",小華的 tokenHash,op,requestHash,T0)` 加入。以 `ready(R,各自 tokenHash,各自 op、requestHash,T0,首手小明)` 依序開局，接 `play(R,小明的 tokenHash,新op、requestHash,所得棋局識別,1,1,T0)` | US2 DB-05 後 |
| HTTP 單席房 | 小明初始座位、房間與房碼 | 小明以獨立 Bearer 向 `POST /api/online/rooms` 送 `{"operationId":op,"nickname":"小明"}`，保存 `room.id`、`room.code`、`room.youMemberId` | US1 BE-01 後 |
| HTTP 雙席房 | 小明、小華各一席，未準備 | HTTP 單席房，小華以自己的 Bearer 向 `POST /api/online/rooms/join` 送 `{"operationId":op,"code":原房碼,"nickname":"小華"}`，保存原席與席色 | US1 BE-02 後 |
| HTTP 空盤 | 小明先手，手數 0 | HTTP 雙席房，兩位以各自 Bearer 對 `POST /api/online/rooms/{roomId}/ready` 依序送 `{"operationId":op}`，由第二次回應擷取 `room.game.id` | US1 BE-04 後 |
| HTTP 一手房 | 小明已落欄 1，小華當前，起點都在 T0 | HTTP 空盤，小明對 `POST /api/online/rooms/{roomId}/moves` 送 `{"operationId":op,"gameId":該局,"turnNumber":1,"columnNumber":1}` | US1 BE-06 後 |
| 瀏覽器空盤 | 小明、小華兩個原頁面，尚未落子 | 個別於首頁選「線上雙人」，小明填「小明」並「建立房間」，小華以取得的房碼與「小華」加入，雙方按「準備」 | US1 FE-01 後 |
| 已有訊息的一手房 | 已確認第一手及第一則「你好」 | HTTP 一手房，在 T0 由小明 `POST /api/online/rooms/{roomId}/messages` 送 `{"operationId":op,"messageText":"你好"}`。讀訊息使用原會員 `GET /api/online/rooms/{roomId}/messages` | US3 BE-20 後 |

**棋步驗算**。先手固定小明，手數從 1 起，42 格。以下欄序按順序交替落子，使用原會員及每手的新 op。直勝 `1,2,1,2,1,2,1`（第 7 手欄 1 列 4）；橫勝 `1,1,2,2,3,3,4`（第 7 手欄 4 列 1）；斜勝 `1,2,2,3,4,3,3,4,6,4,4` 及鏡射 `7,6,6,5,4,5,5,4,2,4,4`，均第 11 手連四。小明勝這四組。和局 `1,5,4,5,3,3,5,6,6,3,4,3,1,6,4,2,5,6,3,2,7,1,2,6,6,4,5,4,1,1,7,5,4,3,1,7,2,7,2,7,7,2`，42 手沒有連四。滿盤勝 `5,5,2,7,6,7,7,1,6,7,2,7,7,4,3,3,3,2,3,2,2,5,4,4,5,4,6,3,2,3,1,6,4,1,5,5,1,1,1,6,6,4`，第 42 手小華在欄 4 頂格完成連四。兩組前 41 手均無提前終局。

**期限資料組**。從一手房開始，T0 兩位都確認在線、尚未裁定、當前手為小華。用原席在指定時刻執行對應層的公開同步，第一個評估事件按案例指定。HTTP 組無瀏覽器輪詢，資料層組完全無應用排程。不可用同步讀取當前時鐘的房況來確認「尚未裁定」，先用唯讀棋局與成員確認前提。

| 組別 | T0 之後的有效在線確認 | 操作時間 | 動作前的期限條件 |
| ---- | ---- | ---- | ---- |
| P | 小明在 26 秒同步，小華維持 T0 | 30 秒，指定組另驗 30.000001 秒 | 當前手小華剛逾期，小明在線 |
| Q | 小華在 26 秒同步，小明維持 T0 | 30 秒 | 當前手小華在線，小明剛逾期 |
| R | 小明在 4 秒同步，小華維持 T0 | 30 秒 | 小華已到期，小明暫離但尚有 4 秒；小明可於 31 秒返回，若一直沒有返回則在 34 秒到期 |
| S | 兩人最後在線都是 T0 | 30 秒 | 同時到期 |
| V | 小明在 26 秒同步，小華維持 T0 | 29.999999 秒 | 小華暫離但仍有期限，小明在線 |

在給定時間用 `members` 讀實際保存的最後在線，以組別時點核對。R 的小明在 31 秒返回與在 34 秒到期是新建兩組，避免先返回延長另一組期限。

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

- 「欄位為值」、等號及數字以型別和值精確比對。對象用本例建立時取得的識別。列出的欄位比較到指定深度，其他欄位不加斷言。
- 席位的「恰好」比會員集合及數量。棋步、棋盤、訊息與序號按排列位置完全比對，棋盤以合約陣列頂列到最底列、欄由左至右。畫面棋譜按相同格位與席色。
- 回應碼為 HTTP 狀態，英文錯誤碼比對 `code`。房外回應無訊息指無訊息資料或其紀錄中的內容。文字原樣比 Unicode 字元序列；「看到」比可見文字。停用的欄位應無法送出棋步。
- 同一或不變與案例輸入前快照比對，以可用唯讀 seam 為先。「首讀」指目標回應或拒絕後，尚無其他可寫操作的第一個持久觀測。時限含等號，使用單調時計。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證。

#### DB-01 建立及讀回首席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止已建立的首席讀不回來
- **前置條件**：環境「資料庫」「操作資料」
- **輸入**：createRoom(R, "K7M4PX", A, "小明", 小明的 tokenHash, T0)；立即 members(R)
- **觀測通道**：獨立連線的 members(R)
- **預期輸出**：恰好有 A，暱稱小明，ready=false，最後在線為 T0
- **必須不變**：無，首席在本次建立
- **預期 Red**：清單為空
- **需求依據**：FR-001、FR-015

#### DB-02 兩人競逐最後一席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.joinRoom、members
- **意圖**：防止最後一席在兩個交易均被占用
- **前置條件**：Fixture「資料層單席房」
- **輸入**：小華與小美各用 joinRoom("K7M4PX", B 或 C, 各自暱稱和 tokenHash, 各自 op、requestHash, T0) 同時提交
- **觀測通道**：兩次回傳及首次 members(R)
- **預期輸出**：恰好一個加入成功，讀到首席與成功者兩席
- **必須不變**：小明仍為 A，最後在線 T0
- **預期 Red**：兩個加入皆回成功
- **需求依據**：FR-002、FR-016

#### DB-03 保存第一手棋步

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、addMove、savedGame、moves
- **意圖**：防止確認的棋步無法從獨立連線讀回
- **前置條件**：Fixture「資料層單席房」；先以 DB-02 已驗證的 joinRoom 及小華的 B、tokenHash 加入
- **輸入**：createGame(R,G,A,T0)，addMove(G,1,7)，再讀 savedGame(R) 和 moves(G)
- **觀測通道**：兩個公開讀取的回傳
- **預期輸出**：savedGame 的 id=G、firstMemberId=A，兩處的棋步清單皆恰好為 (G,1,7)
- **必須不變**：無，觀測的棋局在本次建立
- **預期 Red**：棋局存在但棋步清單為空
- **需求依據**：FR-015

#### DB-04 登記重送保留同一房席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止建房重送分配第二個房間
- **前置條件**：環境「資料庫」「操作資料」
- **輸入**：小明 registerRoom(R,"K7M4PX",A,"小明",小明的 tokenHash,op,requestHash,T0)，同一操作以新的候選房識別及候選房碼 "N6D2QT" 再送，原請求摘要相同
- **觀測通道**：兩次回傳及 members(R)
- **預期輸出**：兩次回原房 R、原會員 A 及同一登記結果，原房一席
- **必須不變**：第一次結果的房與會員識別在重送後相同
- **預期 Red**：重送回新的候選房
- **需求依據**：FR-001、FR-016

#### BE-01 暱稱建房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房成功卻沒有可邀請的席位
- **前置條件**：環境「資料庫」「操作資料」
- **輸入**：小明 POST /api/online/rooms {"operationId":op,"nickname":"小明"}，再原樣重送一次
- **觀測通道**：兩次 HTTP 回應及 members(room.id)
- **預期輸出**：兩次 201，回相同 receipt、room.id、非空 room.code；恰好一席且 youMemberId 是該席
- **必須不變**：重送前後首席保持同一會員
- **預期 Red**：重送回不同 room.id
- **需求依據**：FR-001、FR-015、FR-016

#### BE-02 房碼加入及重送

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止有效房碼加入分配錯房
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小華 POST /api/online/rooms/join {"operationId":op,"code":所得房碼,"nickname":"小華"}，原樣重送
- **觀測通道**：兩次 HTTP 回應及 members(room.id)
- **預期輸出**：兩次 201、同一 receipt，雙方同房識別、恰好兩個不同會員與席色
- **必須不變**：小明的會員識別及席色
- **預期 Red**：原請求成功但回另一房
- **需求依據**：FR-001、FR-002、FR-016、US1-1

#### BE-03 拒絕無可用席位的房碼

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止不可用邀請仍配置座位
- **前置條件**：Fixture「HTTP 雙席房」；資料庫另無 "XXXX00" 房碼
- **輸入**：小美分組 POST /api/online/rooms/join {"operationId":op,"code":雙席房碼或"XXXX00","nickname":"小美"}
- **觀測通道**：HTTP 回應及雙席房 members
- **預期輸出**：第一組 409 ROOM_FULL；第二組 404 ROOM_NOT_FOUND
- **必須不變**：原房只有小明與小華
- **預期 Red**：房滿仍回 201 且回第三位會員
- **需求依據**：FR-002、US1-2

#### BE-04 準備只開一次空盤

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止準備重送或雙方同時就緒重複開局
- **前置條件**：Fixture「HTTP 雙席房」；兩個先手設定分組
- **輸入**：小明、小華 POST /api/online/rooms/{roomId}/ready，各自 {"operationId":op}。一組依序並原樣重送第二席，一組同時送出並各重送，再由原會員以新 op 準備
- **觀測通道**：各 HTTP 回應及第一個 savedGame
- **預期輸出**：依序組首個回應只標小明 ready=true、game=null；雙方就緒後 200，存一個相同棋局，42 格皆 null、moveCount=0，firstMemberId 與 currentMemberId 均為該組指定會員
- **必須不變**：兩席識別不變；開局後重送維持相同 game.id
- **預期 Red**：重送回另一個 game.id
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 同步讀回原會員

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同房的兩位原玩家取得不同開局
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：兩人分別 POST /api/online/rooms/{roomId}/sync，無 body
- **觀測通道**：兩個 HTTP 回應
- **預期輸出**：200，同 room.id、game.id、board、firstMemberId、currentMemberId、moveCount；youMemberId 分別為原席
- **必須不變**：空盤及雙方席位
- **預期 Red**：其中一人讀到不同先手
- **需求依據**：FR-003、FR-004、FR-015、US1-3

#### BE-06 合法落子遵守重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子未放入最低空格
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明、小華各依序 POST /api/online/rooms/{roomId}/moves，body 為 {"operationId":op,"gameId":該局,"turnNumber":1 或 2,"columnNumber":7}
- **觀測通道**：兩次 HTTP 回應和 moves(game.id)
- **預期輸出**：兩次 200；同欄 rowNumber 依序 1、2，棋色為各自席色，moveCount 1、2，currentMemberId 依序小華、小明；保存棋步為第 1、2 手欄 7
- **必須不變**：其他六欄為空
- **預期 Red**：第二顆寫到第 3 列
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-07 同一手並發只寫一次

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一落子重送重複加棋
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明同時兩次 POST /api/online/rooms/{roomId}/moves，完全相同 {"operationId":op,"gameId":該局,"turnNumber":1,"columnNumber":1}；再把同一 op 的欄改成 2 送出
- **觀測通道**：三次 HTTP 回應、首讀 moves、回應棋盤與輪次
- **預期輸出**：兩次 200 同 receipt，皆只有一手且下一手為小華第 2 手；改欄回 409 OPERATION_CONFLICT
- **必須不變**：首次確認棋步是欄 1 底列
- **預期 Red**：重送後看到兩顆棋或換手兩次
- **需求依據**：FR-005、FR-016、SC-003

#### BE-08 連四在正確一手才裁成勝利

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止連四未判勝
- **前置條件**：Fixture「HTTP 空盤」；各組依「棋步驗算」分開重建
- **輸入**：依序 POST /api/online/rooms/{roomId}/moves，輪到的原會員送 {"operationId":op,"gameId":該局,"turnNumber":該手,"columnNumber":該欄}，使用直、橫、雙斜與滿盤勝欄序；終局後以原 op 重送最後一手
- **觀測通道**：每次 HTTP 回應，末手及重送之後立即 savedGame
- **預期輸出**：最後一手之前 result=in_progress；末手與重送 200、同一末手 receipt，result=connect_four，勝方是末手會員，currentMemberId 與 turnNumber 皆 null
- **必須不變**：重送不改終局、勝方及棋步
- **預期 Red**：其中一種斜向末手仍為 in_progress，或滿盤勝被裁成 draw
- **需求依據**：FR-006、FR-016、US1-6

#### BE-09 無連四滿盤才判和局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止無勝方的滿盤無法終局
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：以 BE-08 相同請求格式送「棋步驗算」和局欄序
- **觀測通道**：HTTP 回應及 savedGame
- **預期輸出**：第 41 手仍 in_progress，第 42 手 200，moveCount=42、result=draw、winnerMemberId 與下一手兩欄均 null
- **必須不變**：已確認的前 41 手位置不變
- **預期 Red**：滿盤仍 in_progress
- **需求依據**：FR-006、US1-6

#### BE-10 拒絕非法行棋並保留原局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非法請求改動確認過的棋局
- **前置條件**：Fixture「HTTP 空盤」；各組建局後依下列欄序到指定狀態
- **輸入**：同一路徑 POST /api/online/rooms/{roomId}/moves，每組用新 op、該局識別。空盤由小華送第 1 手欄 1；先下欄 7 後小華送第 1 手欄 2；空盤由小明送第 1 手欄 0、8（各一組）；欄 3 連下六手後小明送第 7 手欄 3；七手直連四後小華送第 8 手欄 2
- **觀測通道**：HTTP 回應；第一個 savedGame 與 moves
- **預期輸出**：依序 409 WRONG_TURN、409 STALE_TURN、兩組 400 INVALID_COLUMN、409 COLUMN_FULL、409 GAME_FINISHED
- **必須不變**：棋步、手數、結果及勝方維持各組送前原值
- **預期 Red**：滿欄請求回 200 且多出第 7 手
- **需求依據**：FR-005、FR-016、US1-5

#### BE-11 等候房釋位清準備

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止補位者繼承前一次準備
- **前置條件**：Fixture「HTTP 雙席房」；小明先以新 op 準備
- **輸入**：小華 POST /api/online/rooms/{roomId}/leave {"operationId":op}；立即讀 members；以同 op 重送；小美 POST /api/online/rooms/join {"operationId":新op,"code":原房碼,"nickname":"小美"}
- **觀測通道**：HTTP 回應、首讀 members 及加入回應
- **預期輸出**：第一次與重送皆 200 同 receipt 且 room=null；首讀只剩小明且 ready=false；補位 201、與小明同房且 game=null
- **必須不變**：小明原會員識別與房碼
- **預期 Red**：補位後小明仍 ready=true
- **需求依據**：FR-007、FR-016、US1-7

#### BE-12 最後一位離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止閉房的房碼仍可加入
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小明 POST /api/online/rooms/{roomId}/leave {"operationId":op}；小華用原房碼 POST /api/online/rooms/join {"operationId":新op,"code":原房碼,"nickname":"小華"}
- **觀測通道**：兩次 HTTP 回應及 members
- **預期輸出**：離開 200；加入 404 ROOM_NOT_FOUND；無有效席位
- **必須不變**：無，最後的原席位應被釋出
- **預期 Red**：原房碼讓小華加入並回 201
- **需求依據**：FR-002、FR-007、US1-7

#### FE-01 雙頁從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、等候及棋盤
- **意圖**：防止兩位朋友無法完成同一場對局
- **前置條件**：環境「瀏覽器」「先手」，首頁的兩個新頁
- **輸入**：
  1. 小明選「線上雙人」，填暱稱小明並按「建立房間」。
  2. 小華選「線上雙人」，填暱稱小華和取得的房碼，按「加入房間」。
  3. 兩頁各按「準備」。
  4. 小明、小華按欄 1、2 交替七手，每次等兩頁顯示確認的手數才走下一手。
- **觀測通道**：兩個頁面上的房碼、座位、盤面、回合及結果
- **預期輸出**：
  1. 小明頁見房碼和「等待朋友加入」。
  2. 兩頁見同一房碼和各自原座位，恰好小明、小華兩席。
  3. 顯示同一盤 7×6 空盤和小明先行，只有小明可落子。
  4. 每手兩頁棋盤與手數相同；前六手交換可操作方；第七手兩頁見「小明獲勝」，欄 1 四顆小明棋、欄 2 三顆小華棋，各欄停用。
- **必須不變**：兩席身分與房碼在步驟 2–4 不變
- **預期 Red**：第七手兩頁的勝方不一致
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-4、US1-6

#### FE-02 過時快照不倒退

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤及同房同步回應
- **意圖**：防止已確認棋盤被晚到舊版本覆蓋
- **前置條件**：Fixture「瀏覽器空盤」
- **輸入**：保留小華頁第 0 手的同房同步回應；小明落欄 1，小華先收到較新快照後才交付保留的舊回應。另組交付另一房間的快照
- **觀測通道**：小華頁收到各回應後的盤面、手數、回合和欄位；受控回應交付順序
- **預期輸出**：兩組均保留 1 手、新盤及「輪到你了」，欄 1 底格小明棋
- **必須不變**：小華仍在原房與原席
- **預期 Red**：盤面還原 0 手並停用小華的欄按鈕
- **需求依據**：FR-004、US1-4

#### FE-03 模式選單保留既有入口

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上模式擠掉既有同機與人機玩法
- **前置條件**：環境「瀏覽器」的首頁，各模式用新頁
- **輸入**：點「同機雙人」後落欄 1、欄 2；另一頁點「人機對戰」後玩家落欄 1
- **觀測通道**：兩個模式的棋盤、回合與席位
- **預期輸出**：同機兩欄底列各有不同棋色並交回原色；人機顯示玩家和電腦，電腦走棋期間欄位停用，回覆一手後輪到玩家
- **必須不變**：各頁仍為所選模式
- **預期 Red**：其中一模式無法進入棋盤
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤沿用指定視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上對局
- **意圖**：防止線上棋盤偏離產品指定的桌遊樣式
- **前置條件**：Fixture「瀏覽器空盤」
- **輸入**：小明落欄 1、小華落欄 2
- **觀測通道**：線上背景、棋位顏色與字體的畫面樣式；盤面文字及欄按鈕
- **預期輸出**：背景 #0B1630，兩種棋色 #F76472、#FFD15C，字體堆疊 system-ui、-apple-system、BlinkMacSystemFont、sans-serif，欄位可聚焦且棋色有對應座位文字
- **必須不變**：房間及會員仍是原兩席
- **預期 Red**：背景或棋色未採指定值
- **需求依據**：FR-018、US1-8

#### FE-05 對手兩秒內看見確認落子

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙頁盤面與同步
- **意圖**：防止本機已確認的一手超過 2 秒才同步
- **前置條件**：Fixture「瀏覽器空盤」；環境「瀏覽器」量測條件
- **輸入**：小明點欄 1，再由小華點欄 2；每手從落子成功確認起計至對手盤面及新回合均顯示
- **觀測通道**：單一單調時計、落子成功回應及兩頁的盤面與回合
- **預期輸出**：兩個方向各自 ≤2,000 毫秒；若對手已於成功回應前顯示同一確認狀態，延遲計 0
- **必須不變**：既有棋步位置在下手後不變
- **預期 Red**：其中方向在 2,001 毫秒仍無新回合
- **需求依據**：NFR-001、SC-002

#### FE-06 不可用房碼顯示相符原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間表單
- **意圖**：防止加入被拒時畫面說錯原因
- **前置條件**：環境「瀏覽器」；一組已由兩位玩家占滿等候房，另一組用無配置的房碼 XXXX00
- **輸入**：小美在新頁點「線上雙人」，填「小美」及各組房碼，按「加入房間」
- **觀測通道**：小美的表單訊息及原先兩個等候頁
- **預期輸出**：房滿組顯示「房間已滿」，無效組顯示「找不到房間，或房碼已失效」；小美停留表單
- **必須不變**：房滿組原兩席相同
- **預期 Red**：房滿組提示無效房碼
- **需求依據**：FR-002、US1-2

#### FE-07 等候席位離房後可由新人補位

- **類型**：TDD Slice
- **介面／seam**：F1、F3／等候、離開房間與加入
- **意圖**：防止補位後沿用上一人的準備結果
- **前置條件**：環境「瀏覽器」；小明、小華從首頁建房及加入，小明按「準備」
- **輸入**：小華點「離開房間」；小美用新頁填小美和原房碼，按「加入房間」
- **觀測通道**：原等候頁及新人頁
- **預期輸出**：離房後小明回到「等待朋友加入」且未準備；補位後小明與小美見兩席均未準備及相同房碼
- **必須不變**：小明原座位與房碼
- **預期 Red**：新兩席畫面仍把小明標成已準備
- **需求依據**：FR-007、US1-7

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-08 驗證。

#### DB-05 原席在期限前返回才續期

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.joinRoom`、`ready`、`play`、`sync`、`members`、`savedGame`
- **意圖**：防止未逾期的原玩家無法接回原局
- **前置條件**：環境「交易隔離」「時間」；Fixture「資料層單席房」
- **輸入**：在 T0 以 `joinRoom("K7M4PX", B, "小華", 小華的 tokenHash, op, requestHash, T0)` 加小華。兩人依序 `ready(R, 各自 tokenHash, 各自 op, requestHash, T0, 首手小明)`。小明以 `play(R, 小明的 tokenHash, 新 op, requestHash, 取得的棋局識別, 1, 1, T0)` 確認第 1 手。令小明在 T0+26 秒以 `sync(R, 小明的 tokenHash, 當前 Clock)` 報到。T0+29.999999 秒由小華以 `sync(R, 小華的 tokenHash, 當前 Clock)` 返回。
- **觀測通道**：小華的 sync 回傳，立即 members(R)、savedGame(R)
- **預期輸出**：原會員 B 返回，房況 playing，只更新 B 的最後在線至當前時點
- **必須不變**：小明最後在線 T0+26 秒、原棋局及第 1 手欄 1、結果 in_progress
- **預期 Red**：回傳的房況仍是 paused，members 仍讀到小華最後在線為 T0。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-3

#### DB-06 期限後的落子拒絕仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止行棋交易遭拒時一起撤銷應有裁定
- **前置條件**：Fixture「資料層一手房」；按「期限資料組」V、P、Q、R、S 分別重建，皆由當前手小華送出
- **輸入**：於組別指定時間呼叫 play(R,小華的 tokenHash,op,requestHash,該局,2,2,當前時間)，不再送其他命令
- **觀測通道**：目標拒絕、立即 savedGame、moves、members
- **預期輸出**：各組均拒絕落子。V、R 首讀為 in_progress。P 為 timeout、小明勝。Q 為 timeout、小華勝。S 為 void、勝方空。R 的等待房況由 BE-15 的同步回應驗證。
- **必須不變**：只有第 1 手欄 1。兩席在首次持久讀取時的最後在線時間與送前相同
- **預期 Red**：P 或 Q 已拒絕落子，首讀仍是 in_progress。若只有其中一種角色路徑漏存，對應組別的首讀會失敗。
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-07 逾期者離開須先保存期限結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離開的拒絕撤銷獨立的逾時裁定
- **前置條件**：Fixture「資料層一手房」；P、R、S 分組，請求者皆小華
- **輸入**：依組別時間呼叫 leave(R,小華的 tokenHash,op,requestHash,當前 Clock)
- **觀測通道**：目標拒絕；先讀 savedGame、members，再做其他操作
- **預期輸出**：P 為 timeout 且小明勝；R 為 in_progress 待仍有期限者；S 為 void 且無勝方
- **必須不變**：第 1 手欄 1；逾期小華仍為原會員 B，最後在線為 T0
- **預期 Red**：R 的離開反而存成認輸，或 P 的拒絕之後仍未裁出逾時勝方
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-08 同步依原期限判斷後才變更在線時間

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止逾期的報到覆蓋原期限
- **前置條件**：Fixture「資料層一手房」；P、Q、R、S 分組
- **輸入**：依組別由小華呼叫 sync(R,小華的 tokenHash,當前 Clock)；R 組首讀完畢後由小明在 T0+31 秒同樣 sync 原席；另建 R 組讓時間到 T0+34 秒再由小明 sync
- **觀測通道**：每次 sync 回傳、立即 savedGame 與 members
- **預期輸出**：P 裁小明 timeout 勝；Q 在線小華 timeout 勝；R 首讀 in_progress、回傳 paused，小明在 31 秒返回後存 timeout 小明勝；34 秒組及 S 存 void 無勝方。P、R、S 的過期小華回傳原會員並維持原期限
- **必須不變**：原盤、手數、棋局及逾期席的原時間不變
- **預期 Red**：R 的小華刷新到 T0+30 秒，後續本該作廢的對局被恢復
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-09 仍可離開者不覆蓋已生效裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止有資格的在線方離房把逾時勝利改成認輸
- **前置條件**：Fixture「資料層一手房」；Q；對照組在 T0+5 秒，小華 T0 時最後在線且仍可續局，小明 T0+4 秒最後在線
- **輸入**：Q 由在線小華 leave(R,其 tokenHash,op,requestHash,當前 Clock)；對照由仍合資格的小華離開
- **觀測通道**：目標回傳，立即 savedGame、members
- **預期輸出**：Q 已提交 timeout 小華勝且小華離房；對照組提交 resignation 小明勝且小華離房
- **必須不變**：原第 1 手欄 1；剩餘原會員
- **預期 Red**：Q 首讀為 resignation、小明勝
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1、US2-4

#### DB-10 定時評估獨立提交到期結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止定時輪次漏掉應提交的終局
- **前置條件**：Fixture「資料層一手房」；P、R、S 分組
- **輸入**：按時點呼叫 assessRooms(當前 Clock)，R 先在 30 秒執行再於 34 秒執行；終局後再執行一輪
- **觀測通道**：每輪立即以 savedGame 與 members 讀取
- **預期輸出**：P timeout 小明勝；R 30 秒 in_progress、34 秒 void；S void；再次執行終態相同
- **必須不變**：盤面棋步及兩席最後在線時間
- **預期 Red**：S 首讀仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-13 五秒界線才停止行棋

- **類型**：TDD Slice
- **介面／seam**：B3、B2／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止暫離門檻及其落子限制錯位
- **前置條件**：Fixture「HTTP 一手房」；各組讓小明最後在線 T0、小華在 T0+4 秒同步
- **輸入**：小華在 T0+4.999999、5、5.000001 秒各組送 POST /api/online/rooms/{roomId}/sync，再以新 op、原 gameId、turnNumber=2、columnNumber=2 送 POST /api/online/rooms/{roomId}/moves
- **觀測通道**：HTTP 回應及 `moves`、`savedGame` 首讀
- **預期輸出**：門檻前 playing、落子 200；等於及越界為 paused、小明 away、落子 409 GAME_PAUSED
- **必須不變**：拒絕各組仍保有原第 1 手與 in_progress
- **預期 Red**：正好 5 秒的請求仍成功放下第二顆
- **需求依據**：FR-005、FR-009、US2-2

#### BE-14 重啟仍可原位續局

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/join`
- **意圖**：防止重啟清掉原憑證與已確認的棋步
- **前置條件**：Fixture「HTTP 一手房」；小華在 T0+26 秒同步，仍離線的是小明
- **輸入**：停舊服務、依環境「資料庫」啟同庫服務，時鐘 T0+29.999999 秒，小明用原 Bearer POST /api/online/rooms/{roomId}/sync；小美用相同房碼和暱稱小明 POST /api/online/rooms/join，body 帶新 op
- **觀測通道**：HTTP 回應及 savedGame
- **預期輸出**：原小明 200、playing、youMemberId 為原席，仍輪小華走第 2 手；小美被拒且無原座位
- **必須不變**：房 id、game.id、第一棋步位置、moveCount=1、result=in_progress
- **預期 Red**：服務重啟後同樣的憑證讀到新空盤
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-15 逾期同步可讀但不續期

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步把剛好到期的原席當成可操作
- **前置條件**：Fixture「HTTP 一手房」；環境「期限資料組」P、R、S，P 另驗 T0+30.000001 秒
- **輸入**：小華帶原 Bearer POST /api/online/rooms/{roomId}/sync；取證後，R 分組由小明在 31 秒返回或兩方均到期後在 34 秒返回
- **觀測通道**：HTTP 回應；每次立即 savedGame、members
- **預期輸出**：第一回合三組皆 200 且小華原 youMemberId、presence=expired、canAct=false。P finished/timeout 小明勝；R paused，31 秒返回後 timeout 小明勝，34 秒返回分支 void；S finished/void
- **必須不變**：小華原最後在線時間和第 1 手棋步不變
- **預期 Red**：正好 30 秒仍回 canAct=true
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-4

#### BE-16 正好到期的行棋者被拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止有效原席在期限已屆後仍被允許行棋
- **前置條件**：Fixture「HTTP 一手房」；P、R、S 分組；保持小華是當前手
- **輸入**：小華原 Bearer POST /api/online/rooms/{roomId}/moves {"operationId":op,"gameId":該局,"turnNumber":2,"columnNumber":2}
- **觀測通道**：HTTP 拒絕；首次 savedGame、moves、members；之後才讀畫面所需同步
- **預期輸出**：403 RECONNECT_EXPIRED；P 存 timeout 小明勝、R 保持等候、第 1 手不變、S 存 void。歸因由 DB-06 補強
- **必須不變**：第 1 手及小華最後在線 T0
- **預期 Red**：P 拒絕結果正確但首次資料讀取仍為 in_progress
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### BE-17 在線方不能在對手逾期後再下棋

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止已到期的對手被一手新棋取代逾時裁定
- **前置條件**：Fixture「HTTP 一手房」；Q，小華是有權且當前手
- **輸入**：小華原 Bearer POST /api/online/rooms/{roomId}/moves {"operationId":op,"gameId":該局,"turnNumber":2,"columnNumber":2}
- **觀測通道**：HTTP 回應及首次 savedGame、moves
- **預期輸出**：409 GAME_FINISHED；首讀 timeout，小華勝；DB-06 Q 驗證命令的保存責任
- **必須不變**：盤面只有第 1 手欄 1
- **預期 Red**：裁定仍為 in_progress 或保存第 2 手
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### BE-18 逾期的離房不能當作認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、savedGame
- **意圖**：防止到期者主動離房改變期限裁定
- **前置條件**：Fixture「HTTP 一手房」；P、R、S 及已裁定 P 的原小華分組
- **輸入**：小華帶原 Bearer POST /api/online/rooms/{roomId}/leave {"operationId":op}
- **觀測通道**：回應及首次 savedGame、members
- **預期輸出**：403 RECONNECT_EXPIRED；P timeout 小明勝，R 仍等待，S void；已裁定組仍是同一 timeout 結果
- **必須不變**：小華原會籍、最後在線及第 1 手仍在
- **預期 Red**：P 變 resignation，或 R 被提前裁定
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### BE-19 有資格的離房保留優先成立的裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、savedGame
- **意圖**：防止在線方離開時將對手逾時的勝局改判
- **前置條件**：Fixture「HTTP 一手房」；Q；另分已暫停但兩方仍在期限內，與已由同步確認的 Q
- **輸入**：小華帶原 Bearer POST /api/online/rooms/{roomId}/leave {"operationId":op}，再用同 op 原樣重送
- **觀測通道**：HTTP 回應及各次首讀 savedGame、members
- **預期輸出**：兩次 200 同 receipt 且 room=null；Q 及已裁定 Q 保留 timeout 小華勝；暫停組為 resignation 小明勝。小華的有效席位已釋出
- **必須不變**：既有棋步及已裁定組原勝方不變
- **預期 Red**：Q 首次保存 resignation 小明勝
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1、US2-4

#### FE-08 雙頁斷線後續局或到期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／隔離連線與原頁重整
- **意圖**：防止玩家無法以原分頁取回確認的棋局與裁定
- **前置條件**：Fixture「瀏覽器空盤」分兩間獨立房，環境「時間」「瀏覽器」
- **輸入**：
  1. 兩間均由小明落欄 1。
  2. 兩間均隔離小明頁；每間小華保持連線，於小明最後同步滿 5 秒後觀看欄位。
  3. 第一間於小明未滿 30 秒時恢復網路並重整其原頁；第二間維持隔離至滿 30 秒，由仍在線的小華觀察結果再讓小明重整。
- **觀測通道**：兩分支的原頁畫面、已確認在線的同步時點、手數與欄按鈕
- **預期輸出**：
  1. 兩頁都顯示同一第 1 手、輪到小華。
  2. 小華看到「等待重連」，各欄停用。
  3. 第一間小明返回原席，兩頁同盤且只小華可落；第二間雙方看見小華逾時勝、棋盤停用，逾期原頁未恢復操作。
- **必須不變**：各自房碼、第一棋步、手數及雙方座位在離線前後相同
- **預期 Red**：期限前重整後看到空盤或失去原席
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-09 主動離房在對手頁判認輸

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離開及結果
- **意圖**：防止主動離開只退出頁面而未顯示認輸裁定
- **前置條件**：Fixture「瀏覽器空盤」
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」
- **觀測通道**：小華頁的結果、欄按鈕及手數
- **預期輸出**：顯示「小華獲勝。小明已認輸」，各欄停用
- **必須不變**：小華保留原棋盤和手數 0
- **預期 Red**：小華頁仍可落子
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US2-4、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-10 驗證。

#### BE-20 房內依序保存訊息且不動棋局

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止確認的聊天在同房讀回時丟失次序或棋局
- **前置條件**：Fixture「HTTP 一手房」；另分等候房及七手已終局
- **輸入**：小明、小華分別 POST /api/online/rooms/{roomId}/messages {"operationId":op,"messageText":"你好"}、{"operationId":新op,"messageText":"<b>將軍</b>"}；雙方 GET /api/online/rooms/{roomId}/messages
- **觀測通道**：發送回應、各方的唯讀訊息與首次 savedGame
- **預期輸出**：兩個 200；兩方清單均依序恰好 (1,小明,你好)、(2,小華,<b>將軍</b>)；senderMemberId 各為原會員，讀回純文字原字串
- **必須不變**：有棋局的組別保留棋步、結果、勝方及回應顯示的回合；等候組 game=null
- **預期 Red**：訊息排序反轉或寫成另一位玩家
- **需求依據**：FR-012、FR-014、FR-015、US3-1、US3-3

#### BE-21 拒絕房外讀取及發送

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止只有房碼的訪客取得房內聊天權限
- **前置條件**：Fixture「已有訊息的一手房」；小美持獨立但未入房的憑證
- **輸入**：小美 GET /api/online/rooms/{roomId}/messages；POST 同端點 {"operationId":op,"messageText":"插話"}，再由小明 GET
- **觀測通道**：三次 HTTP 回應
- **預期輸出**：小美兩次 403 ROOM_FORBIDDEN，回應無房內訊息；小明仍可取原訊息
- **必須不變**：小明讀回的原清單完全相同
- **預期 Red**：房外 GET 收到「你好」或房外 POST 後清單多出「插話」
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-22 聊天拒絕空白及超過百碼位

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規的訊息進入清單
- **前置條件**：Fixture「已有訊息的一手房」分組
- **輸入**：小華 POST /api/online/rooms/{roomId}/messages，以新 op，分別送兩個半形空格及 101 個「好」；另用 1、99、100 個「😀」各自送出
- **觀測通道**：HTTP 回應與首次 GET /api/online/rooms/{roomId}/messages
- **預期輸出**：空白 400 MESSAGE_BLANK，101 碼位 400 MESSAGE_TOO_LONG；1、99、100 碼位各 200，對應清單最後一項原樣相同
- **必須不變**：原有第一則訊息保持位置和內容；拒絕組清單原樣
- **預期 Red**：100 個「😀」因 UTF-16 長度被錯拒
- **需求依據**：FR-012、FR-013、US3-2

#### BE-23 同一訊息併發只存一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止相同操作競爭時重複寫入聊天
- **前置條件**：Fixture「已有訊息的一手房」
- **輸入**：小華併發兩次完全相同的 POST /api/online/rooms/{roomId}/messages {"operationId":op,"messageText":"收到"}；再以同 op 改送「改了」
- **觀測通道**：三次 HTTP 回應、原會員 GET /api/online/rooms/{roomId}/messages
- **預期輸出**：兩次 200、receipt 相同且 sequenceNumber=2；改字 409 OPERATION_CONFLICT；清單只有「你好」「收到」
- **必須不變**：第一則仍為小明的「你好」
- **預期 Red**：兩個回應有不同 sequenceNumber 且多出第二則「收到」
- **需求依據**：FR-012、FR-015、FR-016

#### BE-24 服務重啟後讀回同一局與訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止原玩家返回時遺失已確認訊息
- **前置條件**：Fixture「已有訊息的一手房」；小華再帶新 op 送「收到」；另分同欄序先走到已確認連四的房
- **輸入**：在 T0+1 秒重啟同庫後端，小明帶原 Bearer POST /api/online/rooms/{roomId}/sync，兩位原玩家 GET /api/online/rooms/{roomId}/messages
- **觀測通道**：同步及兩份訊息回應；重啟前最後確認狀態
- **預期輸出**：原小明 200 回同房同席；兩位原會員均讀到依序「你好」「收到」及原發訊者；終局組原勝方仍可讀
- **必須不變**：房、棋局、席位、棋子位置、手數、回合、結果及訊息順序
- **預期 Red**：恢復原盤但清單為空
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-25 到期發訊息遭拒仍適用裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、savedGame、members
- **意圖**：防止到期發送遭拒掩蓋漏算期限結果
- **前置條件**：Fixture「已有訊息的一手房」；先在 T0 完成初始訊息，再按 P、R、S 分組，小華是到期原席
- **輸入**：小華原 Bearer POST /api/online/rooms/{roomId}/messages {"operationId":op,"messageText":"我回來了"}
- **觀測通道**：HTTP 回應；第一個保存觀測 savedGame、members；原會員的唯讀訊息 GET；首讀後可用同步確認等待
- **預期輸出**：403 RECONNECT_EXPIRED；P 首讀 timeout 小明勝，R 維持 in_progress，S void。觀測條件與歸因限制見風險
- **必須不變**：原棋步、最後在線與訊息清單維持
- **預期 Red**：P 已回 403 且訊息未新增，但第一個 savedGame 仍 in_progress
- **需求依據**：FR-010、FR-013、FR-015、FR-016、US2-4

#### BE-26 有資格發訊息時仍保存對手到期裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D4／`POST /api/online/rooms/{roomId}/messages`、savedGame、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天成功卻漏存同時已生效的逾時裁定
- **前置條件**：Fixture「已有訊息的一手房」；Q，小華仍在線且原房未裁定
- **輸入**：小華原 Bearer POST /api/online/rooms/{roomId}/messages {"operationId":op,"messageText":"收到"}
- **觀測通道**：發送回應；立即 savedGame，之後訊息 GET
- **預期輸出**：200，回應和首讀 timeout 小華勝，訊息新增一筆次序 2。觀測條件與歸因限制見風險
- **必須不變**：第一則訊息及第一手棋步不變
- **預期 Red**：收到 200 且訊息已保存，首次 savedGame 仍 in_progress
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-27 訊息內容遭拒仍保存獨立裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D4／`POST /api/online/rooms/{roomId}/messages`、savedGame、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止內容驗證提前結束並漏存期限裁定
- **前置條件**：Fixture「已有訊息的一手房」；Q，小華仍在線且原房未裁定；空白和超長各一組
- **輸入**：小華原 Bearer POST /api/online/rooms/{roomId}/messages，body 新 op，messageText 分別為兩個半形空格或 101 個「好」
- **觀測通道**：HTTP 回應；立即 savedGame、原會員的唯讀訊息 GET
- **預期輸出**：兩組分別 400 MESSAGE_BLANK、400 MESSAGE_TOO_LONG，首次 savedGame 均 timeout 小華勝。觀測條件與歸因限制見風險
- **必須不變**：棋步和已存訊息完全相同
- **預期 Red**：收到正確拒絕，但首次 savedGame 還是 in_progress
- **需求依據**：FR-010、FR-013、FR-015、US2-4

#### BE-28 房外身分不能變更或恢復既有棋局

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／`POST /api/online/rooms/{roomId}/ready`、`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止持有房碼的房外訪客冒用有效座位
- **前置條件**：Fixture「HTTP 一手房」，另以「HTTP 雙席房」檢查準備
- **輸入**：小美用房外憑證分組 POST /api/online/rooms/{roomId}/ready、POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/{roomId}/sync。準備、離開 body 為新 op；落子送新 op、原 gameId、turnNumber=2、columnNumber=2；同步無 body
- **觀測通道**：HTTP 回應、members、savedGame
- **預期輸出**：各組 403 ROOM_FORBIDDEN、無座位和房間快照
- **必須不變**：既有席位、準備、最後在線及棋局資料不變
- **預期 Red**：房外離開請求回 200 並使原席失效
- **需求依據**：FR-011、FR-016

#### FE-10 兩位玩家與房外訪客交換並重讀訊息

- **類型**：Acceptance Journey
- **介面／seam**：F4、F2、F3／雙頁聊天與原頁重整
- **意圖**：防止重整後原房的雙頁訊息不一致
- **前置條件**：Fixture「瀏覽器空盤」及第三個未入房的獨立首頁
- **輸入**：
  1. 小明在欄 1 落子，接著傳送「你好」。
  2. 小華傳送「<b>將軍</b>」。
  3. 小華原頁在期限內重整。第三位保持房外，以自己的憑證 GET `/api/online/rooms/{roomId}/messages` 及 POST 同一路徑，body 為 `{"operationId":op,"messageText":"插話"}`，路徑使用本案房間識別。
- **觀測通道**：雙方及房外畫面、兩頁棋盤與輪替、第三位的聊天 HTTP 回應
- **預期輸出**：
  1. 兩頁恰好一則小明「你好」。
  2. 兩頁依序顯示小明「你好」、小華「<b>將軍</b>」，字串含原尖括號且以文字呈現。
  3. 原小華頁及小明頁列表仍依步驟 2 的順序。第三位的兩個回應均為 403 ROOM_FORBIDDEN，房外頁與房外回應皆為零則該房訊息。
- **必須不變**：步驟 1 確認的落點、手數 1、輪到小華及原席在步驟 2–3 不變
- **預期 Red**：重整後依序相反，或畫面把標記當成元素
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-005、US3-1、US3-2、US3-3

#### FE-11 拒絕無效聊天時保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與回饋
- **意圖**：防止聊天輸入遭拒時清掉原草稿
- **前置條件**：Fixture「瀏覽器空盤」；小明先傳送「你好」
- **輸入**：小華送兩個半形空格；在另一房以相同前提送 101 個「好」
- **觀測通道**：輸入框、錯誤提示及兩頁清單
- **預期輸出**：各組顯示「請輸入訊息」或「訊息最多 100 字」，原草稿字元完整保留
- **必須不變**：原訊息「你好」依舊在兩頁
- **預期 Red**：送出失敗後輸入框變空
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 連線的本機雙頁，落子確認起 2 秒內顯示該手與新回合 | 瀏覽器 TDD Slice | FE-05 | 每次落子都有固定可判定門檻，規格未要求統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、DB-04、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-02、BE-03、BE-12、FE-06 |
| FR-003 | US1 | BE-04、BE-05、FE-01 |
| FR-004 | US1 | BE-05、BE-06、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-06、BE-07、BE-10、FE-01、DB-06、BE-13、BE-16、BE-17 |
| FR-006 | US1 | BE-08、BE-09、FE-01 |
| FR-007 | US1 | BE-11、BE-12、FE-07 |
| FR-008 | US2 | DB-07、DB-09、BE-18、BE-19、FE-09 |
| FR-009 | US2 | DB-05、BE-13、BE-15、FE-08 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、FE-08、BE-25、BE-26、BE-27 |
| FR-011 | US2、US3 | DB-05、DB-08、BE-14、BE-15、FE-08、BE-24、BE-28 |
| FR-012 | US3 | BE-20、BE-22、BE-23、BE-24、BE-26、FE-10 |
| FR-013 | US3 | BE-21、BE-22、BE-25、BE-27、FE-10、FE-11 |
| FR-014 | US3 | BE-20、FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、BE-01、BE-05、BE-06、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、FE-08、BE-20、BE-23、BE-24、BE-25、BE-26、BE-27、FE-10 |
| FR-016 | US1、US2、US3 | DB-02、DB-04、BE-01、BE-02、BE-04、BE-07、BE-08、BE-10、BE-11、DB-06、DB-07、DB-09、DB-10、BE-18、BE-19、BE-21、BE-23、BE-25、BE-28 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | BE-07 |
| SC-004 | US3 | BE-24 |
| SC-005 | US3 | BE-21、FE-10 |
| US1-1 | US1 | BE-02、FE-01 |
| US1-2 | US1 | BE-03、FE-06 |
| US1-3 | US1 | BE-04、BE-05 |
| US1-4 | US1 | BE-06、FE-01、FE-02 |
| US1-5 | US1 | BE-10 |
| US1-6 | US1 | BE-08、BE-09、FE-01 |
| US1-7 | US1 | BE-11、BE-12、FE-07 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | DB-09、BE-19、FE-09 |
| US2-2 | US2 | BE-13、FE-08 |
| US2-3 | US2 | DB-05、BE-14、FE-08 |
| US2-4 | US2、US3 | DB-06、DB-07、DB-08、DB-09、DB-10、BE-15、BE-16、BE-17、BE-18、BE-19、FE-08、BE-25、BE-26、BE-27 |
| US3-1 | US3 | BE-20、BE-24、FE-10 |
| US3-2 | US3 | BE-21、BE-22、FE-10、FE-11 |
| US3-3 | US3 | BE-20、FE-10 |

- FR-002、FR-005、FR-007、FR-010、FR-011、FR-013、FR-016 的授權、交易、副作用與精確門檻以 HTTP／資料層確認。瀏覽器驗實際可操作的流程及可見回饋，無法用不合法或停用的正常介面操作替代 API 的拒絕分支，也無法從畫面辨認交易寫入者。
- SC-003 以後端同一識別重複請求可穩定觀測棋步數及原收據。瀏覽器會暫停輸入，無法保證兩請求都送達。
- FR-017、FR-018、NFR-001 和 SC-002 只由瀏覽器驗證，因後端沒有模式畫面、樣式或對手頁完成更新的觀測。

## 風險與未涵蓋

- **期限保存的歸因**。HTTP 啟動參考使用 `online` profile，定時器參考每秒呼叫 `assessRooms`。凍結或推進業務時鐘不會暫停排程。HTTP 首讀即使看到正確裁定，定時處理也可能先寫；測試環境尚未證實能控制定時器、驗明時鐘接線或證明個別 HTTP 寫入者。DB-06～DB-10 的獨立資料邊界排除其他寫入，能辨認 Store 指定操作漏存，但不證明 HTTP 呼叫路徑未漏做。HTTP 保留合約、原憑證與回應觀測。若前置唯讀已呈終局，該回合只能驗終局保持。第一個唯讀觀測之間若無寫入來源證據，不用它確認命令歸因。
- **聊天期限保存**。BE-25～BE-27 各保留有效內容、拒絕內容、原席資格及保存結果的斷言。資料與服務參考未宣告可隔離的聊天交易型公開操作，`GET messages` 不讀裁定，`POST sync` 會補算裁定，定時評估也可能掩蓋聊天漏算。未證明聊天本身在回應前提交裁定或等待房況的首次保存。需由實作提供可驗證的排程控制、公開等價入口或獨立寫入歸因，才能把這部分列為已覆蓋。
- **首次讀取的範圍**。`savedGame`、`moves`、`members` 可獨立證明棋步、終局和期限時間，無公開唯讀房況與 revision 取證。R 組的等待房況由同步回應觀測，若同步本身可重算則僅證明外部可見結果。影響 DB-06～DB-08、BE-16、BE-18、BE-25。
- **舊宣告與待建能力**。參考服務的 RoomSnapshot 與 Receipt 欄位少於 OpenAPI，HTTP 斷言採最新合約。D4 目前以公用 HTTP 讀取跨重啟驗證，缺可直接呼叫的公開聊天資料存取宣告。資料層命令接線、交易、遷移、時鐘及 Playwright 測試環境須隨開發實跑。
- **未涵蓋條件**。兩秒門檻只適用本機前景頁；先手驗兩分支，未衡量長期分布；既有人機模式僅驗能走完一輪及輸入鎖定，參考未提供選步細節。缺可控制的交易中斷點及可證明競爭生效次序的公開證據，未聲稱涵蓋部分失敗注入或所有交易交錯。
- **反向檢查**。DB-06 的 V 與 P 保護期限前拒絕和到期拒絕的不同結果，Q 驗獨立的在線執行者，S 驗無勝方。DB-07/DB-09 區分逾期的離房拒絕、仍有資格的離房，以及原本生效的逾時勝方。DB-08 的 R 分支分開檢驗有效返回與雙方到期，讀 `members` 揭露到期回房延長期限。FE-02 指定先呈新版再交舊版。BE-23 用訊息的實際筆數辨識只回相同收據卻重複寫入。
