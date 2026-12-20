# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`；同步為房內狀態，沒有獨立通知介面。另核對 `reference/constraints.md`、公開 Java 宣告、排程及測試環境。
- **不納入**：
  - 對戰技能，規格明確排除。
  - 公開配對、會員及排行榜，首版使用房碼與訪客席位。
  - 線上再戰和單方重開，規格以重新建房回到新局。
  - 跨裝置接管和歷史清單，範圍限同一房及原頁原憑證。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 提供建房、准入、開局、棋步、原席同步及雙頁前提 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 一手 API 局、既有席身分、房間恢復及已確認結果作為時間前提 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 房間及棋局來自 US1，原席返回、重啟和期限分支沿用 US2 |

- US3 的聊天期限案例在聊天端點可用後執行；每案重建自己的資料。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O1、O5、§4 | US1 | 畫面與雙頁 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O2、§4–5 | US1 | 畫面與雙頁 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O3、§4–5 | US2 | 畫面與雙頁 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O4、§4–5 | US3 | 畫面與雙頁 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1、US2 | 後端與持久化 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1、US2 | 後端與持久化 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom；plan.md 定時評估 | US1、US2、US3 | 後端與持久化 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages | US3 | 後端與持久化 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端與持久化 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2 | 後端與持久化 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2、US3 | 後端與持久化 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端與持久化 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與持久化 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 畫面與雙頁 | F1、F2、F3、F4 | Playwright Chromium | `npm --prefix connect-four/frontend run test:e2e` |

命令依 `research.md` §4，瀏覽器組透過 UI 操作及公開網路回應量測，後端組透過 API 或 Store 驗證。前端 Node runner 可跑公開狀態單元測試，但目前沒有可引用的匯出宣告，本規劃由公開畫面涵蓋。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 模式選單、建房／加入及席位準備（UI O1、O5） | F1 | 模式可達性、提示、原模式輪替與入房 | 資料層交易原子性 |
| 棋盤欄按鈕與回合／結果（UI O2） | F2 | 雙頁一致、舊 revision、棋盤鎖定 | 寫入者與持久化提交順序 |
| 離房確認、等待與原頁重整（UI O3） | F3 | 使用者路徑、真憑證傳送、盤面恢復 | 命令與排程裁定歸因 |
| 聊天輸入、訊息列與文字節點（UI O4） | F4 | 暱稱、排序、標記純文字 | 資料庫訊息提交的時序 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、雙席開局、重播與授權 | 畫面、排程執行狀態 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 行棋規則、並發去重、拒絕、真 Bearer | 畫面、獨立證明期限裁定歸因 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 原頁授權、期限、返場、離開、重啟回復 | 永遠唯讀的觀測 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 合法寫入、權限、讀取順序、復原；GET 只讀訊息 | HTML 呈現、聊天的獨立 Store 寫入歸因 |
| `OnlineRoomStore.createRoom`、`OnlineRoomStore.members` | D1 | 建房席位的保存與讀回、有效席與準備狀態 | HTTP Bearer 的驗證 |
| `OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame` | D2 | 持久化棋局、棋步與勝方；公開 SELECT 讀取不改寫業務結果 | HTTP 回應格式與畫面 |
| `OnlineRoomStore.sync`、`OnlineRoomStore.play`、`OnlineRoomStore.leave`、`OnlineRoomStore.assessRooms`、`OnlineRoomStore.members` | D2、D3 | 原席雜湊、個別操作後的已提交裁定與最後在線 | Bearer 解析、HTTP 錯誤碼、排程啟用與接線 |

HTTP 最早於各端點初案可使用，資料邊界最早於 DB-01、DB-02 與 DB-03～DB-14 的對應公開 Store 操作可用時使用，瀏覽器最早於各故事 Journey 的綠燈可使用。能力依 research.md §2–4、參考 Store／Service／測試環境的公開宣告及最新版 OpenAPI；唯讀證據來自 Store 摘錄中的 SELECT。UI 確認依正式應用與 UI plan，雛形假狀態不能提供整合證據。

期限操作依 OpenAPI `info.description`、`syncRoom`、`playMove`、`leaveRoom`、`sendMessage`、DBML D1～D4 及 research.md §2～4 比較。HTTP 端點與原頁操作保留真 Bearer、傳輸、HTTP 狀態與畫面。關閉 HTTP context 後，`OnlineRoomStore(Connections)` 可經測試環境已公開的 JDBC 連線維持同一資料庫。直接命令使用原席雜湊和原交易輸入，驗單一呼叫結束時已提交的業務結果。

| 情境及整合案例 | 選用的公開操作 | 可改寫結果的其他入口與排除依據 |
| --- | --- | --- |
| B 在線，A 到期同步或 B 同步（BE-32、BE-35）；B 暫離後在期限內自己返回（BE-41） | DB-05 的 Store.sync 分別保留 A 不續期、B 在線續期、B 由暫離返回的角色與結果。 | 評估可先寫前兩案的 timeout；BE-41 的 B 同步可先續期再由評估補存結果。A 或 B 的另一個同步、期限內命令也可能補寫，但要驗原發起者及在線變更，不能用評估或其他命令替代。 |
| B 暫離而 A 到期同步（BE-38） | DB-06 以 Store.sync 驗 A 不能返回、回傳 paused 與保持未裁定。 | 評估可先進入等待。B 在同一時點同步會改為 timeout，B 直接離房會判認輸，後續兩席到期會作廢。 |
| 兩席同時到期，或先等候再到第二席界線（BE-44、BE-47） | DB-07 以原到期席 Store.sync 首讀提交的 void，分別建立兩種時序。 | 評估及其他期限操作可產生同樣的 void，沒有同一同步發起者及其不得續期的條件。 |
| 落子動作者為到期的 A 或在線的 B（BE-33、BE-36），B 暫離時由 A 或 B 落子（BE-39、BE-42），兩席到期由 A 落子（BE-45） | DB-08～DB-10 分別以 Store.play 保留輪次、欄與有效操作識別，驗證拒絕後已保存的 timeout、等待中的未裁定、void 及棋步與在線不變。 | 評估可先寫入終局或等待，再由落子只做拒絕。B 另行同步可恢復在線並改判。在沒有逾期時，仍由 BE-49 驗成功落子不續期。 |
| 離房動作者為到期 A 或在線 B（BE-34、BE-37），B 暫離時由 A 或 B 離房（BE-40、BE-43），兩席到期由 A 離房（BE-46） | DB-11～DB-14 以 Store.leave 驗原席拒絕不釋位、合資格 B 釋位及保存的勝方。 | 評估可先補 timeout／void，也可能先保存 paused。BE-43 的定時評估不能判認輸；B 若先同步返回就會產生 timeout 並改變離房效果。只有同一席的離房可驗釋位及其結果。 |
| B 在線（BE-50、BE-51）、B 暫離仍可返回（BE-52、BE-53）、雙方到期（BE-54）的發訊息 | 保留 HTTP POST 後先讀 savedGame/members，再由仍有會籍的原席 GET 讀訊息。無已確認的同效公開 Store 或 Service 發訊息方法。 | 評估可先寫 timeout／void 或 paused；任一同步及其他受期限約束的操作也可先評估。B 在 BE-52、BE-53 同步會改判。GET 只讀、不發訊息；其他命令均不能產生原訊息與收據。各案限制詳見「風險與未涵蓋」。 |
| 背景裁定（DB-04） | 直接呼叫同資料庫 Store.assessRooms，隔離 context，分別核對在線對手及先等待後雙到期。 | 真排程是另一個寫入者。它對 Service 評估的呼叫只證明參考接線，直接 Store 案不證明實際排程啟動。 |

`OnlineRoomService.sync/play/leave` 接收原始授權，但參考只提供宣告，沒有可證實保留 Clock、交易及無排程的獨立建構方式。採用 Store 驗持久效果，HTTP 案驗授權和狀態碼。 `OnlineRoom.evaluate/checkIn/play/resign/finish` 能改記憶體狀態，不能證明已提交、授權或操作收據。 `OnlineRoomStore.addMove` 和 `createGame` 能寫棋步／初始棋局，不能替代原席的期限命令。`join/ready` 等准入、開局入口沒有同一既有對局的期限裁定契約。兩頁操作透過同組 HTTP 路徑且會輪詢，沒有額外獨立的裁定能力。 `savedGame`、`moves`、`members` 按 SELECT 摘錄只讀，不能替代操作；`members` 只看有效席。 `savedGame` 不回傳房間 status，拒絕分支的 paused 持久狀態不可由 in_progress 推得。

## 測試資料與環境

### 環境

- **資料庫**：每案例及表列資料變體各啟新 Testcontainers MySQL 8.4 InnoDB，執行 Flyway 遷移；重啟案例保留該容器與資料，只重啟 HTTP context。參考 research.md §3–4、OnlineTestEnvironment。
- **時間**：使用業務 Clock，T0=2026-12-13T00:00:00Z。非時間案例維持 T0。指定到秒或毫秒的案例以 Clock 指定值推進，瀏覽器與排程各自是可能寫入者。
- **身分**：獨立的合法測試 Bearer A、B、V 對應小明、小華、小美；D 層 H_A、H_B 是同一席測試憑證的雜湊，requestHash 由該提交的目標和輸入取得。房間角色測時以案例 A、B 為準。
- **請求識別**：示意 O 指該次操作的有效 UUID（首次以 00000000-0000-4000-8000-000000000001 起順序分配），重送保留原值，其他請求各有不同 O。R、C、G 取回應的房間 ID、房碼、棋局 ID；直接 Store 前提的測試 R、A、B、G 使用依序尾碼 0101、0102、0103、0104 的同格式 UUID。建房及加入的 B 取新席，V 一律是房外訪客。
- **亂數**：來源見 research.md §4。資料庫直接建立時先手指定 A；旅程與 HTTP 使用獨立回應辨識先手，沿用其席色及 ID，不寫死服務產生的值。
- **雙頁**：Playwright Chromium 前景兩頁、獨立 BrowserContext，房外另開第三個；測試服務使用隔離 8194／5194。UI 與技術研究是目標能力，可執行應用尚未提供。
- **同步量測**：NFR-001 在真服務、兩頁前景均連線且無額外延遲，以同一單調時鐘觀測送出方成功確認回應及對手首次完整呈現；用真時間，不混入 Clock 門檻控制。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 儲存房 | R、A、小明、K7M4PX，未準備 | 呼叫 createRoom(R, "K7M4PX", A, "小明", H_A, T0)。 | US1 DB-01 之後 |
| API 單席房 | R、C、小明原席 | 小明 POST /api/online/rooms，以暱稱小明和新 O 建立。 | US1 BE-01 之後 |
| API 雙席房 | 小明、小華有效席 | 由「API 單席房」建立；小華 POST /api/online/rooms/join，以 C、暱稱小華及新 O 加入。 | US1 BE-03 之後 |
| 單方已準備 | 小明 ready=true，小華 false | 由「API 雙席房」建立；小明 POST /api/online/rooms/{roomId}/ready，以新 O 準備。 | US1 BE-08 之後 |
| API 空局 | R、G、兩席、空盤 | 由「單方已準備」建立；小華 POST /api/online/rooms/{roomId}/ready，以新 O 開局。 | US1 BE-09 之後 |
| 兩手同欄 | 同房第 2 欄底起兩枚 | 由「API 空局」建立；先手、次手分別以新 O 和 G POST /api/online/rooms/{roomId}/moves，turnNumber=1、2，columnNumber=2。 | US1 BE-10 之後 |
| 第三欄六手 | 第 3 欄滿六枚 | 由「API 空局」建立；以合法順序 POST /api/online/rooms/{roomId}/moves 第 1–6 手均選欄 3，雙方交替持原 Bearer、新 O 和 G。 | US1 BE-10 之後 |
| 七手終局 | 先手勝、手數 7 | 由「API 空局」建立；交替 POST /api/online/rooms/{roomId}/moves 第 1–7 手欄 1,2,1,2,1,2,1。 | US1 BE-17 之後 |
| 一手 API 局 | 一手已確認、時鐘 T0，次手待走 | 由「API 空局」建立；先手 POST /api/online/rooms/{roomId}/moves，G、第 1 手、第 1 欄、新 O；雙方以原 Bearer 在 T0 各同步。時間案稱先手 A、後手 B，另指定者依案例角色。 | US1 BE-23 之後 |
| 期限前一手 | 依指定的在線時間及輪次建立原席 A、B | 從「一手 API 局」開始；若案例輪到 A，則 A=次手、B=先手，反之 A=先手、B=次手。兩席最後在線初始均 T0。B 若需 T0+1 或 T0+26 秒，在指定時點用 B 的原 Bearer 呼叫 POST /api/online/rooms/{roomId}/sync 一次，A 不再同步。若 B 指定仍為 T0，跳過該步。 | US2 BE-29 之後 |
| 隔離的一手局 | 同一容器、兩原席、一手、無 HTTP context | 於 T0 用「一手 API 局」建立；輪到 A 時令 A=次手、B=先手，輪到 B 時令 A=先手、B=次手。於 T0 關閉 HTTP context，等其停止後唯讀確認兩席 T0、棋步 [(1,1)]、in_progress、無勝方，保留資料庫和原席雜湊。案例需 B 在 T0+1 或 T0+26 秒確認時，於指定時點單獨呼叫 Store.sync(R,H_B,Clock)，唯讀確認時間與未裁定後，再推進到目標時點。無指定刷新時 B 保持 T0。 | US2 DB-03 之後 |
| 雙頁空局 | 小明、小華原頁、R、空盤 | 兩頁在「線上雙人」建房及持房碼加入，再分別按「準備」，以頁面先手為準。 | US1 FE-01 之後 |
| 已有一則訊息 | (1,小明,你好) | 由「一手 API 局」建立；小明 POST /api/online/rooms/{roomId}/messages，以原 Bearer、新 O 和 messageText=你好，保留成功回應及 O。 | US3 BE-55 之後 |

有期限的案例首讀前只送出指定操作。HTTP 單案例不開瀏覽器，兩頁案例只在指定時點讓相關同步到達，排程仍可能寫入。隔離 Store 案在關閉 HTTP context 後才推進 Clock，資料庫不重建，沒有頁面、HTTP、排程或其他 Store 寫入者。

T0+5 秒即暫離，T0+30 秒即逾期。B 在 T0+1 秒同步後，B 的 5 秒與 30 秒門檻為 T0+6 秒、T0+31 秒；B 在 T0+26 秒同步，T0+30 秒時仍在線。棋盤由欄序用重力重建。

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

- 「等於」「保持」「維持」以輸入前記錄值逐欄深比，集合按 ID／席色比，棋盤自頂列逐格比，棋步和訊息逐項依序比。先手／次手 ID 與席色取基準回應或頁面。
- 「恰好」「僅」「只有」比項數及內容；若有並行得主，以成功回覆識別，不固定勝出請求。訊息排序按 sequenceNumber 數值遞增。
- 「無」「不含」「空」分別檢查欄位缺席或 null、空陣列，依該合約或案例定義比較；公開錯誤回應不得攜帶受保護快照。
- 「顯示」對明文文案比可見字串，對角色化結果比較姓名、效果及控制狀態；「≤」包含界線，Δ 用同一單調時鐘作差。坐標列由下而上採一基底，盤面字串由上而下，每列由左至右；首／次對應實際棋色，空對應 null。

### US1 與朋友從建房玩到終局

#### DB-01 保存建房席位

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止建房後讀不到房主席位
- **前置條件**：環境「資料庫」「時間」；房 R、席 A 取測試 UUID。
- **輸入**：呼叫 createRoom(R, "K7M4PX", A, "小明", H_A, T0)。
- **觀測通道**：`OnlineRoomStore.members(roomId)` 首次公開唯讀取值
- **預期輸出**：恰好一席 A，暱稱小明，席色為指定的兩種之一，ready=false，lastSeenAt=T0。
- **必須不變**：無，輸入前沒有該房的業務狀態。
- **預期 Red**：members 回傳零席。
- **需求依據**：FR-001、FR-015

#### DB-02 有序讀回棋步

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、addMove、moves、savedGame
- **意圖**：防止重讀的棋步順序與確認順序不同
- **前置條件**：Fixture「儲存房」；棋局 G 取測試 UUID。
- **輸入**：createGame(R,G,A,T0)；依序 addMove(G,1,2)、addMove(G,2,1)。
- **觀測通道**：moves(G) 與 savedGame(R)。
- **預期輸出**：兩次落子均成功，兩個公開讀取的棋步序列等於 [(1,2),(2,1)]，savedGame 的首手等於 A。
- **必須不變**：原房 R 與首席 A 仍是棋局所屬房及先手。
- **預期 Red**：回讀先出現第 2 手。
- **需求依據**：FR-015

#### BE-01 以暱稱建房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建房欠缺可分享房碼
- **前置條件**：環境「資料庫」「身分」。
- **輸入**：小明以 A 的 Bearer 呼叫 POST /api/online/rooms，body `{"operationId":"O","nickname":"小明"}`。
- **觀測通道**：HTTP 回應及 members(R)。
- **預期輸出**：201，回傳非空房碼、waiting、game=null，youMemberId=小明席 ID，席位清單只有小明且未準備；回應無憑證。
- **必須不變**：無，輸入前沒有該房的業務狀態。
- **預期 Red**：201 但 code 為空。
- **需求依據**：FR-001、US1-1

#### BE-02 房主原操作重送

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止原建房操作重送另建一房
- **前置條件**：Fixture「API 單席房」，保留建房 O。
- **輸入**：以相同 Bearer、同 O 及小明暱稱重送原建房請求。
- **觀測通道**：初次與重送 HTTP 回應。
- **預期輸出**：201，room.id、code、youMemberId 及完整 receipt 等於首次結果。
- **必須不變**：原房與原席身分保持。
- **預期 Red**：重送回不同房 ID。
- **需求依據**：FR-016

#### BE-03 加入使用可用席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止合法加入分配房主原席
- **前置條件**：Fixture「API 單席房」。
- **輸入**：小華以 B 的 Bearer 呼叫 POST /api/online/rooms/join，body `{"operationId":"O","code":"C","nickname":"小華"}`，C 取房主建房回應。
- **觀測通道**：HTTP 回應及 members(R)。
- **預期輸出**：201，room.id=R、code=C、youMemberId 為小華新身分，恰好兩個不同 ID 與紅黃各一，兩人均未準備。
- **必須不變**：小明 ID、暱稱與席色保持。
- **預期 Red**：兩人取得同色席。
- **需求依據**：FR-001、US1-1

#### BE-04 拒絕房碼 不曾分配的 ZZ0000

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止訪客繞過房間准入條件
- **前置條件**：環境「資料庫」「身分」。
- **輸入**：小美以 C 席以外的訪客 Bearer 呼叫 POST /api/online/rooms/join，body `{"operationId":"O","code":"ZZ0000","nickname":"小美"}`。
- **觀測通道**：HTTP 回應。
- **預期輸出**：404 和 ROOM_NOT_FOUND，錯誤回應不含 RoomSnapshot。
- **必須不變**：已有房時，原兩席清單完全相同；空環境無原房可比較。
- **預期 Red**：回 201 且新增小美席。
- **需求依據**：FR-002、US1-2

#### BE-05 拒絕房碼 C

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止訪客繞過房間准入條件
- **前置條件**：Fixture「API 雙席房」。
- **輸入**：小美以 C 席以外的訪客 Bearer 呼叫 POST /api/online/rooms/join，body `{"operationId":"O","code":"C","nickname":"小美"}`。
- **觀測通道**：HTTP 回應及 members(R)。
- **預期輸出**：409 和 ROOM_FULL，錯誤回應不含 RoomSnapshot。
- **必須不變**：已有房時，原兩席清單完全相同；空環境無原房可比較。
- **預期 Red**：回 201 且新增小美席。
- **需求依據**：FR-002、US1-2

#### BE-06 競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join
- **意圖**：防止兩個訪客同時取得最後一席
- **前置條件**：Fixture「API 單席房」；小華、小美有不同 Bearer 與 O。
- **輸入**：兩人各以 `{"operationId":"O","code":"C","nickname":"小華"}` 與 `{"operationId":"O","code":"C","nickname":"小美"}` 同時加入。
- **觀測通道**：兩個 HTTP 回應及 members(R)。
- **預期輸出**：恰好一個 201 和一個 409 ROOM_FULL；持久席位恰好小明及取得 201 的人，勝者 ID 取其回應。
- **必須不變**：小明席未變。
- **預期 Red**：兩個請求皆回 201。
- **需求依據**：FR-002、FR-016

#### BE-07 重送加入原席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join
- **意圖**：防止同一次加入重送重複佔位
- **前置條件**：Fixture「API 雙席房」，保存 B 加入的 O。
- **輸入**：丟棄首個成功回覆作為客戶端輸入，以 B 的 Bearer、原 O、原 C 和暱稱小華重送。
- **觀測通道**：兩份 HTTP 回應和 members(R)。
- **預期輸出**：201 且 receipt 與原來完全相同；youMemberId 等於原小華席 ID。
- **必須不變**：兩席總數、ID、席色保持。
- **預期 Red**：重送回 ALREADY_JOINED 或追加席。
- **需求依據**：FR-016

#### BE-08 單方準備

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止單方準備提前建立棋局
- **前置條件**：Fixture「API 雙席房」。
- **輸入**：小明以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"O"}`。
- **觀測通道**：HTTP 回應、members(R) 與 savedGame(R)。
- **預期輸出**：小明 ready=true、等候，game=null，savedGame 為空。
- **必須不變**：小華 ready=false，雙方席 ID、席色保持。
- **預期 Red**：savedGame 已有一局。
- **需求依據**：FR-003、US1-3

#### BE-09 雙席準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止第二席準備造成重複開局
- **前置條件**：Fixture「單方已準備」。
- **輸入**：小華同時送兩次相同 Bearer、同一 `{"operationId":"O"}` 的準備請求；另以新 O 再準備一次。
- **觀測通道**：兩個重送回應與各步後 savedGame(R)；新 O 後再唯讀取值。
- **預期輸出**：開局兩份回應 200 且同收據、同局 G，playing、6×7 全空、moveCount=0、turnNumber=1，兩方之一為先手和當前玩家；後續準備保留 G。
- **必須不變**：兩席 ID、座色保持。
- **預期 Red**：重送後棋局 ID 不同。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-10 合法落子依重力輪替

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法落子落到錯誤的位置
- **前置條件**：Fixture「API 空局」。
- **輸入**：先手與次手依序送 `{"operationId":"O","gameId":"G","turnNumber":1,"columnNumber":2}`、`{"operationId":"O","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首次公開唯讀取值。
- **預期輸出**：均 200；第一手落第 2 欄底列、第二手落第 2 欄第 2 列，兩顆分屬先手與次手；各次 moveCount=1、2，下一手是另一席，第 2 手後下一手為 3。每手回應後、下一手前，savedGame(R).moves 依序等於 [(1,2)]、[(1,2),(2,2)]。
- **必須不變**：首手落點不被第二手覆寫，棋局 ID 及先手不變。
- **預期 Red**：第 2 手覆寫底列，或成功回應後首讀缺少當手。
- **需求依據**：FR-004、FR-005、US1-4、FR-015

#### BE-11 拒絕錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止錯誤玩家的操作改寫棋局
- **前置條件**：Fixture「API 空局」。
- **輸入**：次手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":1,"columnNumber":1}`。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首次公開唯讀取值。
- **預期輸出**：409，code=WRONG_TURN，未保存新手。
- **必須不變**：原棋局 ID、先手、已保存的有序棋步、裁定與勝方均等於輸入前建立的值。
- **預期 Red**：回應即使拒絕，唯讀棋步仍多一筆。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕過期手數

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止過期手數的操作改寫棋局
- **前置條件**：Fixture「兩手同欄」。
- **輸入**：先手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":1,"columnNumber":3}`。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首次公開唯讀取值。
- **預期輸出**：409，code=STALE_TURN，未保存新手。
- **必須不變**：原棋局 ID、先手、已保存的有序棋步、裁定與勝方均等於輸入前建立的值。
- **預期 Red**：回應即使拒絕，唯讀棋步仍多一筆。
- **需求依據**：FR-005、US1-5

#### BE-13 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿欄的操作改寫棋局
- **前置條件**：Fixture「第三欄六手」。
- **輸入**：先手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":7,"columnNumber":3}`。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首次公開唯讀取值。
- **預期輸出**：409，code=COLUMN_FULL，未保存新手。
- **必須不變**：原棋局 ID、先手、已保存的有序棋步、裁定與勝方均等於輸入前建立的值。
- **預期 Red**：回應即使拒絕，唯讀棋步仍多一筆。
- **需求依據**：FR-005、US1-5

#### BE-14 越界欄位 0 與 8

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止欄位 0的操作改寫棋局
- **前置條件**：
  - 第 1 組：Fixture「API 空局」。
  - 第 2 組：Fixture「API 空局」。
- **輸入**：
  - 第 1 組：先手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":1,"columnNumber":0}`。
  - 第 2 組：先手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":1,"columnNumber":8}`。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首次公開唯讀取值。
- **預期輸出**：
  - 第 1 組：400，code=INVALID_COLUMN，未保存新手。
  - 第 2 組：400，code=INVALID_COLUMN，未保存新手。
- **必須不變**：原棋局 ID、先手、已保存的有序棋步、裁定與勝方均等於輸入前建立的值。
- **預期 Red**：
  - 第 1 組：回應即使拒絕，唯讀棋步仍多一筆。
  - 第 2 組：回應即使拒絕，唯讀棋步仍多一筆。
- **需求依據**：FR-005、US1-5

#### BE-15 同手同操作提交兩次

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止同一手重送多加棋子
- **前置條件**：Fixture「API 空局」。
- **輸入**：先手同時以相同 Bearer 和 `{"operationId":"O","gameId":"G","turnNumber":1,"columnNumber":1}` 送兩次。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首次公開唯讀取值。
- **預期輸出**：兩份 200 與原收據相等，已保存棋步只有 (1,1)，room.game.moveCount=1、currentMemberId=次手、turnNumber=2。
- **必須不變**：原棋局 ID、先手及 in_progress 結果維持。
- **預期 Red**：moveCount=2 或任一回覆收據不相等。
- **需求依據**：FR-016、SC-003

#### BE-16 同操作換輸入被拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止重用操作識別改寫首次請求
- **前置條件**：Fixture「兩手同欄」；保留先手第 1 手操作 O。
- **輸入**：先手用第 1 手的 O 改送 `{"operationId":"O","gameId":"G","turnNumber":3,"columnNumber":3}`。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首次公開唯讀取值。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：原棋局 ID、先手、已保存的有序棋步、裁定與勝方均等於輸入前建立的值。
- **預期 Red**：操作被接受而追加第 3 手。
- **需求依據**：FR-016

#### BE-17 橫、直及兩個斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止直線最後一手得到錯誤結果
- **前置條件**：
  - 第 1 組：Fixture「API 空局」；按欄 1、2、1、2、1、2 依序確認六手且仍 in_progress。
  - 第 2 組：Fixture「API 空局」；按第 1 至 9 手順序交替送欄 [6, 1, 5, 2, 2, 4, 2, 7, 6]；逐手確認仍 in_progress。
  - 第 3 組：Fixture「API 空局」；按第 1 至 11 手順序交替送欄 [5, 7, 4, 2, 4, 5, 5, 4, 3, 3, 3]；逐手確認仍 in_progress。
  - 第 4 組：Fixture「API 空局」；按第 1 至 11 手順序交替送欄 [4, 3, 7, 5, 2, 4, 3, 2, 2, 3, 6]；逐手確認仍 in_progress。
- **輸入**：
  - 第 1 組：先手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":7,"columnNumber":1}`。
  - 第 2 組：次手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":10,"columnNumber":3}`。
  - 第 3 組：次手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":12,"columnNumber":5}`。
  - 第 4 組：次手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":12,"columnNumber":2}`。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首次公開唯讀取值。
- **預期輸出**：
  - 第 1 組：200，status=finished，result=connect_four、winnerMemberId=先手 ID、moveCount=7、currentMemberId=null、turnNumber=null，盤面 空空空空空空空／空空空空空空空／首空空空空空空／首次空空空空空／首次空空空空空／首次空空空空空；保存的完整欄序為 [1, 2, 1, 2, 1, 2, 1]，保存裁定與勝方一致。
  - 第 2 組：200，status=finished，result=connect_four、winnerMemberId=次手 ID、moveCount=10、currentMemberId=null、turnNumber=null，盤面 空空空空空空空／空空空空空空空／空空空空空空空／空首空空空空空／空首空空空首空／次次次次首首次；保存的完整欄序為 [6, 1, 5, 2, 2, 4, 2, 7, 6, 3]，保存裁定與勝方一致。
  - 第 3 組：200，status=finished，result=connect_four、winnerMemberId=次手 ID、moveCount=12、currentMemberId=null、turnNumber=null，盤面 空空空空空空空／空空空空空空空／空空空空次空空／空空首次首空空／空空次首次空空／空次首首首空次；保存的完整欄序為 [5, 7, 4, 2, 4, 5, 5, 4, 3, 3, 3, 5]，保存裁定與勝方一致。
  - 第 4 組：200，status=finished，result=connect_four、winnerMemberId=次手 ID、moveCount=12、currentMemberId=null、turnNumber=null，盤面 空空空空空空空／空空空空空空空／空次空空空空空／空首次空空空空／空次首次空空空／空首次首次首首；保存的完整欄序為 [4, 3, 7, 5, 2, 4, 3, 2, 2, 3, 6, 2]，保存裁定與勝方一致。
- **必須不變**：前面已確認的每一手原欄位不變；先手與 G 不變。
- **預期 Red**：
  - 第 1 組：結果仍 in_progress 或結果／勝方不等於上述值。
  - 第 2 組：結果仍 in_progress 或結果／勝方不等於上述值。
  - 第 3 組：結果仍 in_progress 或結果／勝方不等於上述值。
  - 第 4 組：結果仍 in_progress 或結果／勝方不等於上述值。
- **需求依據**：FR-006、US1-6

#### BE-18 和局終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止和局最後一手得到錯誤結果
- **前置條件**：Fixture「API 空局」；按第 1 至 41 手順序交替送欄 [1, 6, 1, 2, 6, 7, 5, 4, 2, 2, 2, 6, 5, 2, 2, 7, 1, 4, 4, 5, 3, 7, 7, 1, 3, 3, 6, 6, 6, 1, 5, 4, 3, 7, 4, 7, 4, 3, 3, 1, 5]；逐手確認仍 in_progress。
- **輸入**：次手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":42,"columnNumber":5}`。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首次公開唯讀取值。
- **預期輸出**：200，status=finished，result=draw、winnerMemberId=null、moveCount=42、currentMemberId=null、turnNumber=null，盤面 次首首首次首次／次次次首首次次／次首首次首首首／首次次首次次次／首首首次首首次／首次首次首次次；保存的完整欄序為 [1, 6, 1, 2, 6, 7, 5, 4, 2, 2, 2, 6, 5, 2, 2, 7, 1, 4, 4, 5, 3, 7, 7, 1, 3, 3, 6, 6, 6, 1, 5, 4, 3, 7, 4, 7, 4, 3, 3, 1, 5, 5]，保存裁定與勝方一致。
- **必須不變**：前面已確認的每一手原欄位不變；先手與 G 不變。
- **預期 Red**：結果仍 in_progress 或結果／勝方不等於上述值。
- **需求依據**：FR-006、US1-6

#### BE-19 滿盤連四終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤連四最後一手得到錯誤結果
- **前置條件**：Fixture「API 空局」；按第 1 至 41 手順序交替送欄 [7, 1, 4, 2, 1, 4, 7, 5, 3, 4, 5, 7, 5, 4, 4, 1, 1, 3, 3, 1, 6, 6, 5, 6, 3, 2, 6, 6, 3, 2, 6, 5, 2, 3, 2, 2, 7, 1, 5, 7, 7]；逐手確認仍 in_progress。
- **輸入**：次手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":42,"columnNumber":4}`。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首次公開唯讀取值。
- **預期輸出**：200，status=finished，result=connect_four、winnerMemberId=次手 ID、moveCount=42、currentMemberId=null、turnNumber=null，盤面 次次次次首首首／次首首首次次次／首首首次首首首／次次首次首次次／首次次次首次首／次次首首次首首；保存的完整欄序為 [7, 1, 4, 2, 1, 4, 7, 5, 3, 4, 5, 7, 5, 4, 4, 1, 1, 3, 3, 1, 6, 6, 5, 6, 3, 2, 6, 6, 3, 2, 6, 5, 2, 3, 2, 2, 7, 1, 5, 7, 7, 4]，保存裁定與勝方一致。
- **必須不變**：前面已確認的每一手原欄位不變；先手與 G 不變。
- **預期 Red**：結果仍 in_progress 或結果／勝方不等於上述值。
- **需求依據**：FR-006、US1-6

#### BE-20 終局之後拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止連四結果被後到落子改寫
- **前置條件**：Fixture「七手終局」。
- **輸入**：次手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":8,"columnNumber":3}`。
- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(roomId)` 首次公開唯讀取值。
- **預期輸出**：409 GAME_FINISHED，沒有第 8 手。
- **必須不變**：原棋局 ID、先手、已保存的有序棋步、裁定與勝方均等於輸入前建立的值。
- **預期 Red**：回應拒絕但裁定被改寫。
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-21 等候離房釋位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止補位後繼承原有準備
- **前置條件**：Fixture「單方已準備」。
- **輸入**：小華以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"O"}`。 先取證，再讓小美以原房碼 C 和暱稱小美加入。
- **觀測通道**：離開回應及離開後立即 members(R)；補位 HTTP 回應。
- **預期輸出**：離開 200、room=null；立即只剩小明且 ready=false；小美 201 取得離開留下的席色及新 ID，準備為 false。
- **必須不變**：原房及小明 ID、房碼、席色不變。
- **預期 Red**：離開後小明仍 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-22 最後離開關房

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止空房的舊房碼再被使用
- **前置條件**：Fixture「API 單席房」。
- **輸入**：小明以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"O"}`。 小美用舊房碼 C 外加暱稱小美提交加入。
- **觀測通道**：離開與加入 HTTP 回應；離開後先讀 members(R)。
- **預期輸出**：離開 200 且無有效席，加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，房內原唯一有效席應移除。
- **預期 Red**：小美加入回 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-23 同房原成員同步

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止原席同步讀到錯房棋盤
- **前置條件**：Fixture「兩手同欄」。
- **輸入**：小明、小華各以原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/sync`，無 body。
- **觀測通道**：兩個 HTTP 快照及已確認棋局。
- **預期輸出**：200，皆為原 R、同 G、兩手同欄、相同回合；youMemberId 各為自己的原 ID。
- **必須不變**：棋步、先手、結果和席位不變。
- **預期 Red**：兩席收到不同棋局 ID。
- **需求依據**：FR-004、FR-015、US1-4

#### FE-01 兩頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單至線上終局
- **意圖**：防止兩頁對同一局顯示不同終局
- **前置條件**：環境「雙頁」「亂數」「同步量測」。
- **輸入**：
  1. A 頁從「線上雙人」填暱稱「小明」按「建立房間」，抄回實際房碼。
  2. B 頁從「線上雙人」填暱稱「小華」和同一房碼，按「加入房間」。
  3. A、B 依序按「準備」，記下空盤顯示的先手。
  4. 先手在第 1 欄落子，抓成功確認到對手畫面顯示該棋子與新回合的單次時間。
  5. 依次用有權頁面按欄 2、1、2、1、2、1；每手等兩頁顯示該盤再繼續。
- **觀測通道**：兩頁公開畫面及由同一單調時鐘記錄的 HTTP 成功回應、DOM 更新。
- **預期輸出**：
  1. 顯示實際生成且非空房碼、小明一席、「等待朋友加入」。
  2. 兩頁房碼相等，皆顯示小明、小華為不同席。
  3. 兩頁各顯示同一空盤及一致先手，只有先手頁可落子。
  4. 由確認落子成功起算，對手在 ≤2 秒看見第 1 欄底部先手色棋子、1 手與新回合；原先手各欄停用。
  5. 兩頁 7 手；第 1 欄底起 4 顆先手色，第 2 欄底起 3 顆次手色，其餘空；顯示同一位先手獲勝，兩頁各欄停用。
- **必須不變**：入房後房碼、席色及暱稱維持；既確認的棋子在後續步驟保持原處。
- **預期 Red**：第 7 手只在送出方畫面顯示勝方。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到快照不回退

- **類型**：TDD Slice
- **介面／seam**：F2／前景同步至棋盤
- **意圖**：防止回應晚到使可見盤面回退
- **前置條件**：Fixture「雙頁空局」；先保存同房 0 手的成功同步回應作為延後配送的快照。
- **輸入**：先手以公開欄按鈕在第 1 欄送一手；對手頁先收到已確認 1 手的較高 revision，然後釋放先前的 0 手回應。
- **觀測通道**：網路回應的到達順序與對手頁棋子、手數、回合文字與欄位可用狀態。
- **預期輸出**：晚到後仍顯示第 1 欄底部棋子、1 手與對手頁輪到你了。
- **必須不變**：較新畫面的盤面、手數、回合、可操作欄維持。
- **預期 Red**：釋放舊回應後棋子消失。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人入口

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止同機雙人失去原輪流玩法
- **前置條件**：環境「雙頁」；首頁模式選單。
- **輸入**：按「同機雙人」，依序按欄 1、1。
- **觀測通道**：模式及盤面、棋色、欄位可用狀態。
- **預期輸出**：同欄底起有兩種不同棋色，回到第一色回合。
- **必須不變**：原第一手棋子位置維持至第二手。
- **預期 Red**：第二步仍放第一色。
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰入口

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止人機對戰失去原輪流玩法
- **前置條件**：環境「雙頁」；首頁模式選單。
- **輸入**：按「人機對戰」，玩家按欄 1，等電腦回合完成。
- **觀測通道**：模式及盤面、棋色、欄位可用狀態。
- **預期輸出**：玩家棋子在第 1 欄底，總數 2 且有一顆電腦色，電腦走棋期間停用輸入。
- **必須不變**：原第一手棋子位置維持至第二手。
- **預期 Red**：電腦回合期間可多落一顆玩家棋。
- **需求依據**：FR-017、US1-8

#### FE-05 線上桌遊外觀

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房間與棋盤
- **意圖**：防止線上棋色難以識別
- **前置條件**：Fixture「雙頁空局」。
- **輸入**：兩頁依序按第 1 欄、第 2 欄。
- **觀測通道**：畫面計算樣式、棋子文字名稱、欄按鈕可聚焦性。
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C，字體宣告 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；座位與盤面有棋色文字名稱，當前方可聚焦欄位。
- **必須不變**：房碼及暱稱維持原值。
- **預期 Red**：畫面兩枚棋子未呈現紅黃兩色。
- **需求依據**：FR-018、US1-8


### US2 離線後在期限內續局

#### DB-03 唯有同步續期

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members
- **意圖**：防止同步把雙方在線期限一起延後
- **前置條件**：Fixture「一手 API 局」。於 T0 關閉 HTTP context，保留資料庫及兩原席雜湊。停止後確認兩席最後在線均 T0；三組各自重建。
- **輸入**：分別將 Clock 定在 T0+1、T0+4.999、T0+26 秒，且在各組只由小華用原席雜湊呼叫 sync(R,小華的雜湊,Clock)。
- **觀測通道**：單一 Store 呼叫結束後的 members(R) 與 savedGame(R) 首讀。
- **預期輸出**：各組小華 lastSeenAt 等於指定 Clock，小明仍為 T0。savedGame.result=in_progress、winner=null。
- **必須不變**：兩席身分、準備狀態與已確認棋步不變；以 savedGame(R) 讀盤。
- **預期 Red**：小明時間也變為指定時點，或小華仍為 T0。
- **需求依據**：FR-009、FR-010、FR-015

#### DB-04 定時評估獨立保存唯一終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止定時評估漏存該時點應有的終局。
- **前置條件**：Fixture「隔離的一手局」；兩組獨立。第 1 組 B 在 T0+26 秒同步，第 2 組 B 在 T0+1 秒同步。兩組均於評估前唯讀確認尚未裁定。
- **輸入**：第 1 組於 T0+30 秒單獨呼叫 assessRooms(Clock)，首讀後以相同時間再評估。第 2 組於 T0+30 秒單獨評估並首讀，再到 T0+31 秒單獨評估並首讀。
- **觀測通道**：每次評估完成後、任何其他命令前讀 savedGame(R) 與 members(R)。
- **預期輸出**：第 1 組保存 timeout、勝方 B，重複評估值相同。第 2 組先讀 in_progress、winner=null，T0+31 秒首讀為 void、winner=null。
- **必須不變**：原 G、先手、棋步 [(1,1)]、兩席與最後在線均維持。
- **預期 Red**：第 1 組 T0+30 秒或第 2 組 T0+31 秒評估後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016

#### DB-05 同步保存逾時勝局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止同步傳回勝局但沒有保存逾時裁定。
- **前置條件**：Fixture「隔離的一手局」。各組獨立建立，原房 R、原局 G 及棋步 [(1,1)]。 第 1 組 A=T0，B=T0+26 秒；輪到 A。 第 2 組 A=T0，B=T0+26 秒；輪到 B。 第 3 組 A=T0，B=T0+1 秒；輪到 B。
- **輸入**：第 1 組 在 T0+30 秒只呼叫 sync(R,H_A,Clock)。 第 2 組 在 T0+30 秒只呼叫 sync(R,H_B,Clock)。 第 3 組 在 T0+30 秒只呼叫 sync(R,H_B,Clock)。
- **觀測通道**：目標 Store 呼叫完成後，尚未進行任何其他命令時，立即唯讀 savedGame(R) 及 members(R)。另比對 Store.sync 回傳的 Membership。
- **預期輸出**：第 1 組 savedGame 首讀 result=timeout、winner=B。回傳原席 A、room.status=finished。members 仍有 A、B 原席。 第 2 組 savedGame 首讀 result=timeout、winner=B。回傳原席 B、room.status=finished。B 的 lastSeenAt=T0+30 秒。members 仍有 A、B 原席。 第 3 組 savedGame 首讀 result=timeout、winner=B。回傳原席 B、room.status=finished。B 的 lastSeenAt=T0+30 秒。members 仍有 A、B 原席。
- **必須不變**：G、先手及棋步 [(1,1)] 維持。 第 1 組 A、B 的 lastSeenAt 分別仍為 T0、T0+26 秒。 第 2 組 A 的 lastSeenAt=T0。 第 3 組 A 的 lastSeenAt=T0。
- **預期 Red**：呼叫後首讀仍為 in_progress，或到期 A 的時間被更新。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-06 到期席同步維持等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止到期席同步在另一席暫離時提早裁定。
- **前置條件**：Fixture「隔離的一手局」。各組獨立建立，原房 R、原局 G 及棋步 [(1,1)]。 第 1 組 A=T0，B=T0+1 秒；輪到 A。
- **輸入**：第 1 組 在 T0+30 秒只呼叫 sync(R,H_A,Clock)。
- **觀測通道**：目標 Store 呼叫完成後，尚未進行任何其他命令時，立即唯讀 savedGame(R) 及 members(R)。另比對 Store.sync 回傳的 Membership。
- **預期輸出**：第 1 組 savedGame 首讀 result=in_progress、winner=null。回傳原席 A、room.status=paused。members 仍有 A、B 原席。
- **必須不變**：G、先手及棋步 [(1,1)] 維持。 第 1 組 A、B 的 lastSeenAt 分別仍為 T0、T0+1 秒。
- **預期 Red**：首讀 timeout 或 void，或 A 時間變成 T0+30 秒。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-07 到期席同步保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止同步收到雙方到期時漏存作廢。
- **前置條件**：Fixture「隔離的一手局」。各組獨立建立，原房 R、原局 G 及棋步 [(1,1)]。 第 1 組 A=T0，B=T0；輪到 A。 第 2 組 A=T0，B=T0+1 秒；輪到 A。
- **輸入**：第 1 組 在 T0+30 秒只呼叫 sync(R,H_A,Clock)。 第 2 組 T0+30 秒先單獨呼叫 sync(R,H_A,Clock)，首次讀到 paused、savedGame=in_progress、winner=null、兩席在線時間未改，再推進 Clock。在 T0+31 秒只呼叫 sync(R,H_A,Clock)。
- **觀測通道**：目標 Store 呼叫完成後，尚未進行任何其他命令時，立即唯讀 savedGame(R) 及 members(R)。另比對 Store.sync 回傳的 Membership。
- **預期輸出**：第 1 組 savedGame 首讀 result=void、winner=null。回傳原席 A、room.status=finished。members 仍有 A、B 原席。 第 2 組 savedGame 首讀 result=void、winner=null。回傳原席 A、room.status=finished。members 仍有 A、B 原席。
- **必須不變**：G、先手及棋步 [(1,1)] 維持。 第 1 組 A、B 的 lastSeenAt 分別仍為 T0、T0。 第 2 組 A、B 的 lastSeenAt 分別仍為 T0、T0+1 秒。
- **預期 Red**：直到最後一次同步後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-08 拒絕落子仍保存逾時勝局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止落子被拒時一併遺失逾時裁定。
- **前置條件**：Fixture「隔離的一手局」。各組獨立建立，原房 R、原局 G 及棋步 [(1,1)]。 第 1 組 A=T0，B=T0+26 秒；輪到 A。 第 2 組 A=T0，B=T0+26 秒；輪到 B。
- **輸入**：第 1 組 在 T0+30 秒只呼叫 play(R,H_A,O,requestHash,G,2,2,T0+30 秒)。 第 2 組 在 T0+30 秒只呼叫 play(R,H_B,O,requestHash,G,2,2,T0+30 秒)。
- **觀測通道**：目標 Store 呼叫完成後，尚未進行任何其他命令時，立即唯讀 savedGame(R) 及 members(R)。拒絕與 HTTP 錯誤碼由對應的整合案斷言。
- **預期輸出**：第 1 組 savedGame 首讀 result=timeout、winner=B。members 仍有 A、B 原席。 第 2 組 savedGame 首讀 result=timeout、winner=B。members 仍有 A、B 原席。
- **必須不變**：G、先手及棋步 [(1,1)] 維持。 第 1 組 A、B 的 lastSeenAt 分別仍為 T0、T0+26 秒。 第 2 組 A、B 的 lastSeenAt 分別仍為 T0、T0+26 秒。
- **預期 Red**：遭拒後首讀仍為 in_progress，即使棋步只有一手。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-09 等待期間落子不裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止落子把對手尚可返回的等待狀態錯判為終局。
- **前置條件**：Fixture「隔離的一手局」。各組獨立建立，原房 R、原局 G 及棋步 [(1,1)]。 第 1 組 A=T0，B=T0+1 秒；輪到 A。 第 2 組 A=T0，B=T0+1 秒；輪到 B。
- **輸入**：第 1 組 在 T0+30 秒只呼叫 play(R,H_A,O,requestHash,G,2,2,T0+30 秒)。 第 2 組 在 T0+30 秒只呼叫 play(R,H_B,O,requestHash,G,2,2,T0+30 秒)。
- **觀測通道**：目標 Store 呼叫完成後，尚未進行任何其他命令時，立即唯讀 savedGame(R) 及 members(R)。拒絕與 HTTP 錯誤碼由對應的整合案斷言。
- **預期輸出**：第 1 組 savedGame 首讀 result=in_progress、winner=null。members 仍有 A、B 原席。 第 2 組 savedGame 首讀 result=in_progress、winner=null。members 仍有 A、B 原席。
- **必須不變**：G、先手及棋步 [(1,1)] 維持。 第 1 組 A、B 的 lastSeenAt 分別仍為 T0、T0+1 秒。 第 2 組 A、B 的 lastSeenAt 分別仍為 T0、T0+1 秒。
- **預期 Red**：首讀得到 timeout 或 void，或棋步出現第 2 手。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-10 拒絕落子仍保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止落子被拒時一併遺失雙方到期的作廢。
- **前置條件**：Fixture「隔離的一手局」。各組獨立建立，原房 R、原局 G 及棋步 [(1,1)]。 第 1 組 A=T0，B=T0；輪到 A。
- **輸入**：第 1 組 在 T0+30 秒只呼叫 play(R,H_A,O,requestHash,G,2,2,T0+30 秒)。
- **觀測通道**：目標 Store 呼叫完成後，尚未進行任何其他命令時，立即唯讀 savedGame(R) 及 members(R)。拒絕與 HTTP 錯誤碼由對應的整合案斷言。
- **預期輸出**：第 1 組 savedGame 首讀 result=void、winner=null。members 仍有 A、B 原席。
- **必須不變**：G、先手及棋步 [(1,1)] 維持。 第 1 組 A、B 的 lastSeenAt 分別仍為 T0、T0。
- **預期 Red**：遭拒後首讀仍為 in_progress，即使沒有第 2 手。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-11 離房保留期限優先的勝局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離房略過期限裁定，導致漏存或改判該逾時勝局。
- **前置條件**：Fixture「隔離的一手局」。各組獨立建立，原房 R、原局 G 及棋步 [(1,1)]。 第 1 組 A=T0，B=T0+26 秒；輪到 A。 第 2 組 A=T0，B=T0+26 秒；輪到 B。
- **輸入**：第 1 組 在 T0+30 秒只呼叫 leave(R,H_A,O,requestHash,Clock)。 第 2 組 在 T0+30 秒只呼叫 leave(R,H_B,O,requestHash,Clock)。
- **觀測通道**：目標 Store 呼叫完成後，尚未進行任何其他命令時，立即唯讀 savedGame(R) 及 members(R)。拒絕與 HTTP 錯誤碼由對應的整合案斷言。
- **預期輸出**：第 1 組 savedGame 首讀 result=timeout、winner=B。members 仍有 A、B 原席。 第 2 組 savedGame 首讀 result=timeout、winner=B。members 只剩原席 A。
- **必須不變**：G、先手及棋步 [(1,1)] 維持。 第 1 組 A、B 的 lastSeenAt 分別仍為 T0、T0+26 秒。 第 2 組 A 的 lastSeenAt=T0。
- **預期 Red**：首讀仍為 in_progress 或判成 resignation，或 A 的離房清除了原席。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-12 等待期間到期者離房不裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止到期席的離房被當成認輸。
- **前置條件**：Fixture「隔離的一手局」。各組獨立建立，原房 R、原局 G 及棋步 [(1,1)]。 第 1 組 A=T0，B=T0+1 秒；輪到 A。
- **輸入**：第 1 組 在 T0+30 秒只呼叫 leave(R,H_A,O,requestHash,Clock)。
- **觀測通道**：目標 Store 呼叫完成後，尚未進行任何其他命令時，立即唯讀 savedGame(R) 及 members(R)。拒絕與 HTTP 錯誤碼由對應的整合案斷言。
- **預期輸出**：第 1 組 savedGame 首讀 result=in_progress、winner=null。members 仍有 A、B 原席。
- **必須不變**：G、先手及棋步 [(1,1)] 維持。 第 1 組 A、B 的 lastSeenAt 分別仍為 T0、T0+1 秒。
- **預期 Red**：首讀 resignation 或 members 不再有 A。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-13 等待期間合資格者離房保存認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止合資格席離房被當作重新確認在線而改判。
- **前置條件**：Fixture「隔離的一手局」。各組獨立建立，原房 R、原局 G 及棋步 [(1,1)]。 第 1 組 A=T0，B=T0+1 秒；輪到 B。
- **輸入**：第 1 組 在 T0+30 秒只呼叫 leave(R,H_B,O,requestHash,Clock)。
- **觀測通道**：目標 Store 呼叫完成後，尚未進行任何其他命令時，立即唯讀 savedGame(R) 及 members(R)。拒絕與 HTTP 錯誤碼由對應的整合案斷言。
- **預期輸出**：第 1 組 savedGame 首讀 result=resignation、winner=A。members 只剩原席 A。
- **必須不變**：G、先手及棋步 [(1,1)] 維持。 第 1 組 A 的 lastSeenAt=T0。
- **預期 Red**：首讀 timeout、勝方 B，或 B 仍未釋席。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-008、US2-1

#### DB-14 拒絕離房仍保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離房被拒時一併遺失雙方到期的作廢。
- **前置條件**：Fixture「隔離的一手局」。各組獨立建立，原房 R、原局 G 及棋步 [(1,1)]。 第 1 組 A=T0，B=T0；輪到 A。
- **輸入**：第 1 組 在 T0+30 秒只呼叫 leave(R,H_A,O,requestHash,Clock)。
- **觀測通道**：目標 Store 呼叫完成後，尚未進行任何其他命令時，立即唯讀 savedGame(R) 及 members(R)。拒絕與 HTTP 錯誤碼由對應的整合案斷言。
- **預期輸出**：第 1 組 savedGame 首讀 result=void、winner=null。members 仍有 A、B 原席。
- **必須不變**：G、先手及棋步 [(1,1)] 維持。 第 1 組 A、B 的 lastSeenAt 分別仍為 T0、T0。
- **預期 Red**：遭拒後首讀仍為 in_progress，或 A 的原席被清除。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-24 進行中主動離開認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止主動離開遺失對手勝局
- **前置條件**：Fixture「一手 API 局」；兩席最後在線 T0；推進至 T0+4 秒，只送指定離房。
- **輸入**：小明以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"O"}`。
- **觀測通道**：HTTP 回應、`OnlineRoomStore.savedGame(roomId)` 首次公開唯讀取值、`OnlineRoomStore.members(roomId)` 首次公開唯讀取值。
- **預期輸出**：200，room=null；已保存 resignation、勝方小華，小明已無有效座位。
- **必須不變**：原局與第 1 手棋步、小華席 ID 不變；小華最後在線仍 T0。
- **預期 Red**：HTTP 200 但首讀 result=in_progress，或小華最後在線被改成 T0+4 秒。
- **需求依據**：FR-008、US2-1、FR-010、FR-015

#### BE-25 離房回覆遺失後重送

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止已離開的同一操作失去原裁定收據
- **前置條件**：Fixture「一手 API 局」。
- **輸入**：小明以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"O"}`。 捨棄客戶端的初次回覆，以同 Bearer 和 O 原樣重送。
- **觀測通道**：首回和重送回應；每次後 savedGame 與 members。
- **預期輸出**：兩次均為 200、room=null，同一收據；只有小華的有效席，裁定始終 resignation、勝方小華。
- **必須不變**：首次之後原勝方、第 1 手與小華最後在線保持。
- **預期 Red**：重送以 403 取代原成功收據。
- **需求依據**：FR-016

#### BE-26 暫離門檻前

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止 5 秒邊界選錯房間狀態
- **前置條件**：Fixture「一手 API 局」；A、B 的 lastSeenAt=T0。
- **輸入**：Clock=T0+4.999 秒，B 以原 Bearer 同步。
- **觀測通道**：HTTP 快照與 `OnlineRoomStore.members(roomId)` 首次公開唯讀取值。
- **預期輸出**：200，status=playing，A 的 presence=online，B 為 online；B 最後在線更新為 T0+4.999 秒。
- **必須不變**：A 最後在線仍 T0；盤面、手數及未裁定結果維持。
- **預期 Red**：在該門檻得到相反的 playing／paused。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-27 暫離恰好門檻

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止 5 秒邊界選錯房間狀態
- **前置條件**：Fixture「一手 API 局」；A、B 的 lastSeenAt=T0。
- **輸入**：Clock=T0+5 秒，B 以原 Bearer 同步。
- **觀測通道**：HTTP 快照與 `OnlineRoomStore.members(roomId)` 首次公開唯讀取值。
- **預期輸出**：200，status=paused，A 的 presence=away，B 為 online；B 最後在線更新為 T0+5 秒。
- **必須不變**：A 最後在線仍 T0；盤面、手數及未裁定結果維持。
- **預期 Red**：在該門檻得到相反的 playing／paused。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-28 暫離期間阻擋落子

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止在線輪到的玩家在暫停時仍落子
- **前置條件**：Fixture「一手 API 局」；次手 B 在 T0+5 秒同步，A 未返回。
- **輸入**：次手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：HTTP 回應，立即唯讀 savedGame(R)、members(R)。
- **預期輸出**：409 GAME_PAUSED。
- **必須不變**：原棋局 ID、先手、已保存的有序棋步、裁定與勝方均等於輸入前建立的值。 A、B 在線時間不變。
- **預期 Red**：盤面出現第 2 手。
- **需求依據**：FR-009、FR-010、US2-2、FR-005

#### BE-29 期限內原席返回繼續棋局

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止精確到期前的合法返回遭拒
- **前置條件**：Fixture「一手 API 局」；A 的最後在線 T0，B 在 T0+26 秒同步。
- **輸入**：Clock=T0+29.999 秒，A 以原 Bearer 同步。
- **觀測通道**：A 的 HTTP 快照、savedGame(R) 和 members(R)。
- **預期輸出**：200，status=playing、canAct=true，原 A 席、G 和已確認一手，雙方 presence=online；A 最後在線更新為返回時間。
- **必須不變**：B 在線時間、盤面、輪到 B 和結果保持。
- **預期 Red**：A 被標為 expired 或換成另一座位。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-30 原席與棋局跨服務重啟

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟使原席序列遺失
- **前置條件**：Fixture「一手 API 局」；原身分仍保存，A、B 最後在線 T0。
- **輸入**：在 T0+4 秒停止並重啟 HTTP context、沿用資料庫及 Clock；先唯讀讀取後，A 以舊 Bearer 同步。
- **觀測通道**：重啟後、首次同步前的 savedGame(R)、members(R) 和 A 的 HTTP 快照。
- **預期輸出**：重啟後仍有兩席及 T0、原 G 和第 1 手；原憑證 200，youMemberId=A、原色、moveCount=1、輪到 B。
- **必須不變**：房碼與房間、棋局 ID、B 最後在線、已確認棋子及結果維持。
- **預期 Red**：原憑證被拒或重開空棋局。
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### BE-31 房碼不能取回原席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／join、sync
- **意圖**：防止訪客憑邀請房碼取得原座位
- **前置條件**：Fixture「一手 API 局」；T0+5 秒由 B 以原 Bearer 同步一次，A 仍暫離；固定 Clock 後才送以下請求。
- **輸入**：小美以訪客 Bearer 用房碼 C 和暱稱小明加入；再以同一訪客 Bearer 同步原 R。
- **觀測通道**：兩個 HTTP 回應、members(R)。
- **預期輸出**：加入被拒，沒有 A 的席位或原憑證；同步 403 ROOM_FORBIDDEN，無房間快照。
- **必須不變**：原兩席、lastSeenAt 與棋局已確認棋步維持；以 savedGame(R) 讀盤。
- **預期 Red**：訪客取得 A 的 youMemberId 和可操作快照。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-32 對手在線：到期原席同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止期限處理讓到期原席的同步產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+26 秒，輪到 A；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：A 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/sync`，無 body。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-05 驗證。
- **預期輸出**：200，status=finished、result=timeout、winnerMemberId=B。 canAct=false，A 不續期。 savedGame 首讀結果 timeout、勝方 B、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0+26 秒。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 timeout、勝方 B。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-33 對手在線：到期原席落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止期限處理讓到期原席的落子產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+26 秒，輪到 A；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：A 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"O","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-08 驗證。
- **預期輸出**：403 RECONNECT_EXPIRED；該命令未生效。 savedGame 首讀結果 timeout、勝方 B、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0+26 秒。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 timeout、勝方 B。若錯誤接受落子，首讀會多出 (2,2)。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-34 對手在線：到期原席離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止期限處理讓到期原席的離房產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+26 秒，輪到 A；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：A 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"O"}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-11 驗證。
- **預期輸出**：403 RECONNECT_EXPIRED；該命令未生效。 savedGame 首讀結果 timeout、勝方 B、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0+26 秒。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 timeout、勝方 B。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-35 對手在線：仍具資格原席同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止期限處理讓仍具資格原席的同步產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+26 秒，輪到 B；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：B 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/sync`，無 body。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-05 驗證。
- **預期輸出**：200，status=finished、result=timeout、winnerMemberId=B。 B 最後在線更新為 T0+30 秒。 savedGame 首讀結果 timeout、勝方 B、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。A 原席 lastSeenAt=T0；B 原席其餘欄位保持。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 timeout、勝方 B。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-36 對手在線：仍具資格原席落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止期限處理讓仍具資格原席的落子產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+26 秒，輪到 B；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：B 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"O","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-08 驗證。
- **預期輸出**：409 GAME_FINISHED，沒有第 2 手。 savedGame 首讀結果 timeout、勝方 B、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0+26 秒。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 timeout、勝方 B。若錯誤接受落子，首讀會多出 (2,2)。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-37 對手在線：仍具資格原席離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止期限處理讓仍具資格原席的離房產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+26 秒，輪到 B；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：B 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"O"}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-11 驗證。
- **預期輸出**：200、room=null，只有 B 釋出有效席。 savedGame 首讀結果 timeout、勝方 B、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 恰好保留 A 原席，lastSeenAt=T0。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 timeout、勝方 B。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-38 對手暫離未到期：到期原席同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止期限處理讓到期原席的同步產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+1 秒，輪到 A；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：A 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/sync`，無 body。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-06 驗證。
- **預期輸出**：200，status=paused、result=in_progress、winnerMemberId=null。 canAct=false，A 不續期。 savedGame 首讀結果 in_progress、勝方 null、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0+1 秒。
- **預期 Red**：對手未返回即首讀到 timeout 或 void。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-39 對手暫離未到期：到期原席落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止期限處理讓到期原席的落子產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+1 秒，輪到 A；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：A 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"O","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-09 驗證。
- **預期輸出**：403 RECONNECT_EXPIRED；該命令未生效。 savedGame 首讀結果 in_progress、勝方 null、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0+1 秒。
- **預期 Red**：對手未返回即首讀到 timeout 或 void。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-40 對手暫離未到期：到期原席離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止期限處理讓到期原席的離房產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+1 秒，輪到 A；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：A 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"O"}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-12 驗證。
- **預期輸出**：403 RECONNECT_EXPIRED；該命令未生效。 savedGame 首讀結果 in_progress、勝方 null、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0+1 秒。
- **預期 Red**：對手未返回即首讀到 timeout 或 void。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-41 對手暫離未到期：仍具資格原席同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止期限處理讓仍具資格原席的同步產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+1 秒，輪到 B；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：B 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/sync`，無 body。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-05 驗證。
- **預期輸出**：200，status=finished、result=timeout、winnerMemberId=B。 B 最後在線更新為 T0+30 秒。 savedGame 首讀結果 timeout、勝方 B、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。A 原席 lastSeenAt=T0；B 原席其餘欄位保持。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 timeout、勝方 B。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-42 對手暫離未到期：仍具資格原席落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止期限處理讓仍具資格原席的落子產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+1 秒，輪到 B；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：B 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"O","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-09 驗證。
- **預期輸出**：409 GAME_PAUSED，沒有第 2 手。 savedGame 首讀結果 in_progress、勝方 null、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0+1 秒。
- **預期 Red**：對手未返回即首讀到 timeout 或 void。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-43 對手暫離未到期：仍具資格原席離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止期限處理讓仍具資格原席的離房產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+1 秒，輪到 B；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：B 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"O"}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-13 驗證。
- **預期輸出**：200、room=null，只有 B 釋出有效席。 savedGame 首讀結果 resignation、勝方 A、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 恰好保留 A 原席，lastSeenAt=T0。
- **預期 Red**：首讀 timeout、勝方 B，表示本次離房被當成返回；或首讀仍為 in_progress，表示沒有保存認輸。
- **需求依據**：FR-010、FR-016、US2-4、FR-008、US2-1

#### BE-44 雙方到期：到期原席同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止期限處理讓到期原席的同步產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0，輪到 A；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：A 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/sync`，無 body。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-07 驗證。
- **預期輸出**：200，status=finished、result=void、winnerMemberId=null。 canAct=false，A 不續期。 savedGame 首讀結果 void、勝方 null、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 void。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-45 雙方到期：到期原席落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止期限處理讓到期原席的落子產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0，輪到 A；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：A 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"O","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-10 驗證。
- **預期輸出**：403 RECONNECT_EXPIRED；該命令未生效。 savedGame 首讀結果 void、勝方 null、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 void。若錯誤接受落子，首讀會多出 (2,2)。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-46 雙方到期：到期原席離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止期限處理讓到期原席的離房產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0，輪到 A；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：A 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"O"}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。同前提的持久效果歸因由 DB-14 驗證。
- **預期輸出**：403 RECONNECT_EXPIRED；該命令未生效。 savedGame 首讀結果 void、勝方 null、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 void。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-47 等待中的對手再到期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止第二席到期被錯判成首位到期者獲勝
- **前置條件**：Fixture「期限前一手」；A、B 最後在線 T0 與 T0+1 秒；T0+30 秒時到期 A 以原憑證同步一次，保存回應，唯讀確認尚未裁定。
- **輸入**：Clock 到 T0+31 秒，A 再以原 Bearer 同步。
- **觀測通道**：T0+30 秒與 T0+31 秒各自的 HTTP 快照，緊接各回應唯讀 savedGame(R)、members(R)，兩次之間沒有其他請求。相同時序的持久裁定由 DB-07 隔離驗證。
- **預期輸出**：先前仍 paused／in_progress；現在 finished／void，winnerMemberId=null，canAct=false，savedGame 首讀 result=void、winner=null。
- **必須不變**：兩席原時間、棋步與原 G 不變。
- **預期 Red**：t=31 秒仍 paused 或 A 被判獲勝。
- **需求依據**：FR-010、US2-4

#### BE-48 終局保留跨重啟

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟後重新裁定已確認結果
- **前置條件**：Fixture「七手終局」。
- **輸入**：Clock 向前 31 秒；使用同資料庫重啟 HTTP；以兩席原 Bearer 分別同步。
- **觀測通道**：重啟後首讀 savedGame(R)，以及雙方同步快照。
- **預期輸出**：先於同步就保存 connect_four、原勝方及七手，雙方 200 且 finished、相同 G、棋步和勝方。
- **必須不變**：終局、勝方、棋步、席 ID、房碼保持。
- **預期 Red**：重啟後被改判 void。
- **需求依據**：FR-010、FR-011、FR-015、FR-016、US2-4

#### BE-49 期限內落子不確認在線

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止成功落子偷偷延長期限
- **前置條件**：Fixture「一手 API 局」；環境「時間」，兩席最後在線 T0，Clock 到 T0+4 秒。
- **輸入**：次手以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"O","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：HTTP 回應；回應後立即 members(R) 和 savedGame(R)。
- **預期輸出**：200，確認第 2 手。
- **必須不變**：原兩席最後在線仍 T0，原第 1 手、G、先手與 in_progress 不變。
- **預期 Red**：盤面正確但次手最後在線變 T0+4 秒。
- **需求依據**：FR-005、FR-010

#### FE-06 隔離後原頁返回及等候裁定

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／對局、等待與恢復
- **意圖**：防止原頁暫離後無法恢復已確認盤面
- **前置條件**：Fixture「雙頁空局」；環境「時間」，各分頁獨立。
- **輸入**：
  1. 在 T0 讓先手按第 1 欄並讓兩原頁各完成一次同步，記錄席 ID 和同房同局的已確認一手。
  2. 阻止先手頁連線。將 Clock 設為 T0+5 秒，放行次手頁一次同步，待等待狀態呈現。
  3. 在 T0+26 秒先放行次手頁同步一次，再於 T0+29 秒解除先手頁斷線並重整。保持 Clock 不動至原席同步及兩頁畫面完成。
  4. 記下原先手頁最近一次成功同步在 T0+29 秒，阻止該頁後續請求。於 T0+55 秒放行次手頁一次同步，於 T0+59 秒再放行次手頁同步並觀察裁定。
- **觀測通道**：兩頁公開文字、棋盤、欄按鈕、恢復後原房識別與同步回應；Clock 與連線隔離事件。
- **預期輸出**：
  1. 同局有第 1 欄底先手棋，輪到次手。
  2. 次手頁顯示「等待重連」，盤面保留，欄按鈕停用。
  3. 原頁回同房同席同盤與次手回合，兩頁解除等待，次手頁可落子。
  4. 次手頁顯示次手獲勝及對手重連逾時，保留原棋子，欄位全停用。
- **必須不變**：房間與雙方原席 ID、最先已確認的棋子和手數保持。
- **預期 Red**：重整後回模式選單或顯示空盤。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3、US2-4

#### FE-07 主動離房後對手看到認輸

- **類型**：TDD Slice
- **介面／seam**：F3／離開確認至終局
- **意圖**：防止已確認認輸仍讓對手落子
- **前置條件**：Fixture「雙頁空局」。
- **輸入**：小明按「離開房間」，接受「離開將判為認輸」。
- **觀測通道**：小華畫面結果、棋盤與欄按鈕。
- **預期輸出**：顯示「小華獲勝。小明已認輸」，全欄停用。
- **必須不變**：原局空盤維持。
- **預期 Red**：小華畫面仍可選欄。
- **需求依據**：FR-008、US2-1


### US3 在同一房間交換訊息

#### BE-50 對手在線：到期原席發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止期限處理讓到期原席的發訊息產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+26 秒，輪到 A；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：A 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"O","messageText":"仍在房內"}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。再由原席 B 使用原 Bearer GET /api/online/rooms/{roomId}/messages，並重讀 members(R)、savedGame(R) 核對 GET 無副作用。
- **預期輸出**：403 RECONNECT_EXPIRED；回應沒有 RoomSnapshot 或訊息；合法 GET 為 200，messages=[]。 savedGame 首讀結果 timeout、勝方 B、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0+26 秒。原訊息清單仍空。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 timeout、勝方 B。若拒絕卻仍寫入，GET 清單會出現「仍在房內」。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4、FR-013

#### BE-51 對手在線：仍具資格原席發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止期限處理讓仍具資格原席的發訊息產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+26 秒，輪到 B；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：B 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"O","messageText":"仍在房內"}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。再由原席 B 使用原 Bearer GET /api/online/rooms/{roomId}/messages，並重讀 members(R)、savedGame(R) 核對 GET 無副作用。
- **預期輸出**：POST 200，room.status=finished，receipt.message 與其 room.messages 唯一一筆皆為 (1,B,B 的原暱稱,仍在房內)；GET 200，messages 只有該筆。 savedGame 首讀結果 timeout、勝方 B、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0+26 秒。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 timeout、勝方 B。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4、FR-012

#### BE-52 對手暫離未到期：到期原席發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止期限處理讓到期原席的發訊息產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+1 秒，輪到 A；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：A 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"O","messageText":"仍在房內"}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。再由原席 B 使用原 Bearer GET /api/online/rooms/{roomId}/messages，並重讀 members(R)、savedGame(R) 核對 GET 無副作用。
- **預期輸出**：403 RECONNECT_EXPIRED；回應沒有 RoomSnapshot 或訊息；合法 GET 為 200，messages=[]。 savedGame 首讀結果 in_progress、勝方 null、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0+1 秒。原訊息清單仍空。
- **預期 Red**：對手未返回即首讀到 timeout 或 void。若拒絕卻仍寫入，GET 清單會出現「仍在房內」。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4、FR-013

#### BE-53 對手暫離未到期：仍具資格原席發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止期限處理讓仍具資格原席的發訊息產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0+1 秒，輪到 B；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：B 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"O","messageText":"仍在房內"}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。再由原席 B 使用原 Bearer GET /api/online/rooms/{roomId}/messages，並重讀 members(R)、savedGame(R) 核對 GET 無副作用。
- **預期輸出**：POST 200，room.status=paused，receipt.message 與其 room.messages 唯一一筆皆為 (1,B,B 的原暱稱,仍在房內)；GET 200，messages 只有該筆。 savedGame 首讀結果 in_progress、勝方 null、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0+1 秒。
- **預期 Red**：對手未返回即首讀到 timeout 或 void。若回應成功卻未提交訊息，GET 讀回空清單。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4、FR-012

#### BE-54 雙方到期：到期原席發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止期限處理讓到期原席的發訊息產生錯誤裁定
- **前置條件**：Fixture「期限前一手」；A 最後在線 T0，B 最後在線 T0，輪到 A；到 T0+30 秒當刻。 到目標時點前唯讀確認原一手、in_progress、無勝方及表列在線時間。從升鐘到首讀只發本案請求，無瀏覽器。
- **輸入**：A 使用原 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"O","messageText":"仍在房內"}`。
- **觀測通道**：HTTP 回應後，任何下一個請求前，立即唯讀 savedGame(R) 與 members(R)。再由原席 A 使用原 Bearer GET /api/online/rooms/{roomId}/messages，並重讀 members(R)、savedGame(R) 核對 GET 無副作用。
- **預期輸出**：403 RECONNECT_EXPIRED；回應沒有 RoomSnapshot 或訊息；合法 GET 為 200，messages=[]。 savedGame 首讀結果 void、勝方 null、確認棋步只一手。
- **必須不變**：G、先手及已保存棋步 [(1,1)] 維持。members 仍有原 A、B 席，lastSeenAt 分別仍為 T0、T0。原訊息清單仍空。
- **預期 Red**：若裁定未在請求後出現，首讀仍為 in_progress，預期應為 void。若拒絕卻仍寫入，GET 清單會出現「仍在房內」。任何原席最後在線變成 T0+30 秒亦失敗。
- **需求依據**：FR-010、FR-016、US2-4、FR-013

#### BE-55 合法訊息碼位界線

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止合法碼位數被判超限
- **前置條件**：
  - 第 1 組：Fixture「一手 API 局」；聊天空清單，Clock=T0+4 秒。
  - 第 2 組：Fixture「一手 API 局」；聊天空清單，Clock=T0+4 秒。
  - 第 3 組：Fixture「一手 API 局」；聊天空清單，Clock=T0+4 秒。
- **輸入**：
  - 第 1 組：小明以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"O","messageText":"好"}`。 × 表示精確重複而非送出乘號。
  - 第 2 組：小明以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"O","messageText":"好×99"}`。 × 表示精確重複而非送出乘號。
  - 第 3 組：小明以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"O","messageText":"😀×100"}`。 × 表示精確重複而非送出乘號。
- **觀測通道**：送出回應後先唯讀 members(R)、savedGame(R)，再以小華原 Bearer GET /api/online/rooms/{roomId}/messages，GET 後再次唯讀 members(R)、savedGame(R)。
- **預期輸出**：
  - 第 1 組：200，訊息清單只有一筆，sequenceNumber=1、senderMemberId=小明席 ID、nickname=小明、messageText 等於輸入展開字串。
  - 第 2 組：200，訊息清單只有一筆，sequenceNumber=1、senderMemberId=小明席 ID、nickname=小明、messageText 等於輸入展開字串。
  - 第 3 組：200，訊息清單只有一筆，sequenceNumber=1、senderMemberId=小明席 ID、nickname=小明、messageText 等於輸入展開字串。
- **必須不變**：完整棋局及原兩席最後在線仍為 T0。
- **預期 Red**：任一組合法內容得到 MESSAGE_TOO_LONG。送出後首讀若發現在線時間變成 T0+4 秒，送出造成副作用；若只在 GET 後改變，讀取造成副作用。
- **需求依據**：FR-012、FR-013、FR-015、FR-010、SC-005、US3-1

#### BE-56 非成員讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止知道房碼的訪客讀到房內訊息
- **前置條件**：Fixture「已有一則訊息」。
- **輸入**：小美以訪客 Bearer、已知 R 呼叫 GET /api/online/rooms/{roomId}/messages。
- **觀測通道**：訪客回應與小華同一路徑的合法唯讀。
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含 messages 或內容「你好」。
- **必須不變**：合法席讀到原一筆，順序、內容及暱稱維持。
- **預期 Red**：訪客得到 200 和「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-57 拒絕純空白

- **類型**：TDD Slice
- **介面／seam**：B4／POST 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止純空白的送出改寫訊息清單
- **前置條件**：Fixture「已有一則訊息」。
- **輸入**：小明以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"O","messageText":"  "}`。
- **觀測通道**：送出回應後立即由小華 GET /api/online/rooms/{roomId}/messages。
- **預期輸出**：400 MESSAGE_BLANK，未新增或透露任何訊息。
- **必須不變**：原一筆訊息序號 1、小明及「你好」均維持。
- **預期 Red**：回應拒絕但 GET 已讀到第二筆。
- **需求依據**：FR-013、US3-2

#### BE-58 拒絕101 個碼位

- **類型**：TDD Slice
- **介面／seam**：B4／POST 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止101 個碼位的送出改寫訊息清單
- **前置條件**：Fixture「已有一則訊息」。
- **輸入**：小明以本席 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"O","messageText":"好×101"}`，messageText 展開為 101 個「好」。
- **觀測通道**：送出回應後立即由小華 GET /api/online/rooms/{roomId}/messages。
- **預期輸出**：400 MESSAGE_TOO_LONG，未新增或透露任何訊息。
- **必須不變**：原一筆訊息序號 1、小明及「你好」均維持。
- **預期 Red**：回應拒絕但 GET 已讀到第二筆。
- **需求依據**：FR-013、US3-2

#### BE-59 拒絕房外身分

- **類型**：TDD Slice
- **介面／seam**：B4／POST 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房外身分的送出改寫訊息清單
- **前置條件**：Fixture「已有一則訊息」。
- **輸入**：小美以訪客 Bearer 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"O","messageText":"我是小美"}`。
- **觀測通道**：送出回應後立即由小華 GET /api/online/rooms/{roomId}/messages。
- **預期輸出**：403 ROOM_FORBIDDEN，未新增或透露任何訊息。
- **必須不變**：原一筆訊息序號 1、小明及「你好」均維持。
- **預期 Red**：回應拒絕但 GET 已讀到第二筆。
- **需求依據**：FR-013、US3-2

#### BE-60 訊息回覆遺失重送

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止同一訊息被複製
- **前置條件**：Fixture「已有一則訊息」；保留原送出 O。
- **輸入**：小明先以同 O、同 Bearer、同「你好」重送，接著小華用新 O 傳「收到」，再重送小明的舊操作。
- **觀測通道**：各送出回應、合法 GET /api/online/rooms/{roomId}/messages。
- **預期輸出**：小明的原收據與序號 1 在兩次重送都等於首次；小華取得序號 2；清單恰好 [小明 你好，小華 收到]，依 1、2 排序。
- **必須不變**：原第 1 則內容、發送者、序號不變。
- **預期 Red**：重送第一筆後取得第三個序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-61 不同訊息同時傳送

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止並行訊息取得相同序號
- **前置條件**：Fixture「已有一則訊息」。
- **輸入**：小明、小華分別使用新 O 同時送「紅方」與「黃方」。
- **觀測通道**：兩份收據與小華 GET /api/online/rooms/{roomId}/messages。
- **預期輸出**：兩份 200，序號集合 {2,3}，各有原發送者和原文字；讀回按序 1、2、3，各只出現一次。
- **必須不變**：序號 1 的原訊息完全相同。
- **預期 Red**：兩份收據序號均為 2。
- **需求依據**：FR-012、FR-015、FR-016

#### BE-62 兩則訊息與勝局一併重啟恢復

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／sync 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止重啟保存棋盤卻遺失聊天室
- **前置條件**：Fixture「七手終局」；小明、小華依序送「你好」「收到」。
- **輸入**：保持原資料庫與身分重啟；先由小華讀 GET /api/online/rooms/{roomId}/messages，再由兩席同步。
- **觀測通道**：第一次合法 GET、同步快照與 savedGame(R)。
- **預期輸出**：GET 200，依序讀得 (1,小明,你好)、(2,小華,收到)；同步包含同順序訊息、原兩席及七手棋盤、connect_four 及原先手勝方。
- **必須不變**：原房、席色、棋局、手數、結果及兩則訊息內容不變。
- **預期 Red**：棋局恢復但訊息首讀為空。
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### FE-08 交換兩則訊息並重整

- **類型**：Acceptance Journey
- **介面／seam**：F4／房內聊天與原頁恢復
- **意圖**：防止合法訊息在重整後排序改變
- **前置條件**：Fixture「雙頁空局」；在 T0 由先手按第 1 欄，兩席同步確認同房一手。環境「雙頁」另開小美獨立房外頁，在重整前記下 R、兩席 ID、G、原輪次及訊息清單。
- **輸入**：
  1. 小明在聊天室輸入「你好」，按「傳送」；在雙頁看見後，小華輸入「收到」，按「傳送」。
  2. 在 T0+4 秒重整小華原頁，等原席使用原憑證同步成功。
  3. 在小美的獨立頁開「線上雙人」，填暱稱「小美」及同一房碼並按「加入房間」。
- **觀測通道**：雙頁聊天室文字節點與順序；重整前後的同步快照及房碼、棋盤與回合；小美頁入房回應、錯誤區及訊息清單。
- **預期輸出**：
  1. 兩個原席頁都依序顯示小明「你好」、小華「收到」。
  2. 小華返回同一 R、原 youMemberId 及 G；兩則依原順序，作者及內容相同。
  3. 小美入房遭拒，無原房快照，該頁可見該房訊息數為 0。
- **必須不變**：步驟 1 前已確認的第 1 欄底棋子、手數 1、原回合與原房在三步後仍保持。
- **預期 Red**：重整後兩則被顛倒，或小美能讀到其中一則。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-09 原樣顯示標記符號

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室文字呈現
- **意圖**：防止純文字被當成 HTML 標記
- **前置條件**：Fixture「雙頁空局」。
- **輸入**：小明在聊天室填 `<b>將軍</b>`，按「傳送」。
- **觀測通道**：小華訊息列的可見文字與 DOM 子元素。
- **預期輸出**：文字精確等於 `<b>將軍</b>`，沒有由訊息文字建立的 b 元素。
- **必須不變**：原空盤、手數 0 與回合保持。
- **預期 Red**：只看到「將軍」且 DOM 建出 b 元素。
- **需求依據**：FR-014、US3-3

#### FE-10 聊天輸入 兩個空格

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與錯誤提示
- **意圖**：防止不合法的聊天室草稿未得到對應回饋
- **前置條件**：Fixture「雙頁空局」；小華先傳「你好」。
- **輸入**：小明輸入兩個空格，按「傳送」。
- **觀測通道**：小明錯誤文字、草稿文字、雙頁訊息清單。
- **預期輸出**：顯示「請輸入訊息」。
- **必須不變**：草稿與原一則「你好」保持。
- **預期 Red**：錯誤文字未出現或原訊息清單新增一筆。
- **需求依據**：FR-013、US3-2

#### FE-11 聊天輸入 101 個「好」

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與錯誤提示
- **意圖**：防止不合法的聊天室草稿未得到對應回饋
- **前置條件**：Fixture「雙頁空局」；小華先傳「你好」。
- **輸入**：小明輸入101 個「好」，按「傳送」。
- **觀測通道**：小明錯誤文字、草稿文字、雙頁訊息清單。
- **預期輸出**：顯示「訊息最多 100 字」。
- **必須不變**：草稿與原一則「你好」保持。
- **預期 Red**：錯誤文字未出現或原訊息清單新增一筆。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機前景雙頁落子確認後 2 秒內同步 | Acceptance Journey 直接斷言 | FE-01 | 明確單次門檻，從成功到對手呈現 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-04、BE-05、BE-06、BE-22 |
| FR-003 | US1 | BE-08、BE-09、FE-01 |
| FR-004 | US1 | BE-10、BE-23、FE-01、FE-02 |
| NFR-001 | US1 | FE-01 |
| FR-005 | US1、US2 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-20、DB-08、DB-09、DB-10、BE-28、BE-33、BE-36、BE-39、BE-42、BE-45、BE-49 |
| FR-006 | US1 | BE-17、BE-18、BE-19、BE-20、FE-01 |
| FR-007 | US1 | BE-21、BE-22 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| FR-008 | US2 | DB-13、BE-24、BE-43、FE-07 |
| FR-009 | US2 | DB-03、BE-26、BE-27、BE-28、FE-06 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、BE-24、BE-26、BE-27、BE-28、BE-29、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49、FE-06、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55 |
| FR-011 | US2 | BE-29、BE-30、BE-31、BE-48、FE-06 |
| FR-012 | US3 | BE-51、BE-53、BE-55、BE-60、BE-61、BE-62、FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-10、BE-23、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、BE-24、BE-29、BE-30、BE-48、BE-55、BE-60、BE-61、BE-62、FE-08 |
| FR-013 | US3 | BE-50、BE-52、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、FE-08、FE-10、FE-11 |
| FR-014 | US3 | FE-09 |
| FR-016 | US1、US2、US3 | BE-02、BE-06、BE-07、BE-09、BE-15、BE-16、BE-20、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、BE-25、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-48、BE-50、BE-51、BE-52、BE-53、BE-54、BE-60、BE-61 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-15 |
| SC-004 | US2、US3 | BE-29、BE-30、BE-62、FE-08 |
| SC-005 | US3 | BE-55、BE-56、FE-08 |

- FR-017、FR-018、NFR-001、SC-002 由畫面組驗證，後端沒有模式畫面、樣式或對方 DOM 到達時間。
- FR-002、FR-007、FR-016、SC-003 由後端組驗證，畫面案例未控制無效、滿房或釋席變體及並發提交。後端可讀准入原因、操作收據與唯一保存結果。

## 風險與未涵蓋

- 參考專案僅含宣告與部分查詢摘錄，尚未實跑容器、本機服務、HTTP、瀏覽器或量測。既有人機策略沒有可執行樣本，FR-017 以入口與基本輪替確認。
- 合約沒有為所有拒絕分支定義多錯條件的優先順序。無效欄、過期手數、錯誤玩家各自使用其餘前提合法的資料；同時有多個錯誤時，無法斷言唯一錯誤碼。
- Store 公開寫入宣告與 OpenAPI DTO 並非逐欄一致；HTTP 斷言依最新合約，直接 Store 僅斷言公開可見並有共同業務依據的狀態。
- 未提供可證明對已提交半程故障的公開控制。重啟、重送及唯讀取證涵蓋可達結果；交易中斷後殘留部分寫入的因果驗證仍需要可靠故障邊界。
- D4 沒有可確認的公開 Store 函式，以 B4 的真資料庫整合及重啟路徑取證。

- BE-32～37、BE-41、BE-44～47、BE-50、BE-51、BE-54 的 HTTP 首讀證明在觀測時已保存正確終局。online 排程可能在目標請求前評估，或在請求完成至第一次唯讀間補寫。固定 Clock 只保證門檻，無法停排程。DB-05、DB-07、DB-08、DB-10、DB-11、DB-14 驗相應 Store 命令的提交歸因，但缺 HTTP 層排程隔離或可辨識的提交來源與順序。故 HTTP 請求本身在回應前寫入的因果關係仍未證明。
- BE-38～40、BE-42、BE-52、BE-53 在 A 到期且 B 暫離時，排程單獨執行只能維持等待，B 同步可改成 timeout；先停其他請求可排除該改判。DB-06、BE-38 可見同步回傳 paused，BE-53 可見聊天回應的 paused。已知唯讀 Store 介面無房間 status，故 HTTP 回覆正確或 savedGame 為 in_progress 仍不足以證明目標操作已保存 paused。須有不觸發重新評估且能讀到已保存房間狀態的公開路徑，或可獨立觀測該次提交。
- BE-50～BE-54 保留原聊天端點與合法會籍的清單首讀。缺可直接執行同一發訊息交易的公開入口，亦無 HTTP 排程隔離。BE-50、BE-51、BE-54 的終局寫入者及是否於回應前由聊天觸發仍未證明；BE-52、BE-53 只能看未終局、訊息及在線狀態，BE-53 另有回傳的 paused。GET 可以抓到被拒卻插入訊息的反例，不用其他同步補救。BE-54 的會籍依 D1 有效席與 OpenAPI GET 的會籍條件，期限到達本身不等於主動離席。
- BE-24、BE-37、BE-43 與 DB-11、DB-13 以 members 檢查未離房的一席時間與離席效果。公開 members 只回傳有效席，不能檢查離房者寫入時間後又在同一交易釋位的副作用。缺可查已釋出原席在線紀錄的公開唯讀邊界。
- FE-06 觀察真頁確認等待、續局及終局效果；頁面同步及背景評估都能觸發裁定，畫面結果不作寫入者或執行先後的證據。
