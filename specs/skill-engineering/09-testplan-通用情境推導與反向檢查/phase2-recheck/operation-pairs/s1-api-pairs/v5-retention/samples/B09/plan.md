# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/` 下的 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。沒有 notification/plan.md；B3 合約確認以同步提供房內狀態。
- **不納入**：
  - 對戰技能，依使用者決定。
  - 公開配對、帳號、排行、跨裝置接管、歷史清單、線上再戰及單方重開，依 spec.md Out of Scope 和 ui/plan.md §1。
  - WebSocket、SSE、H2，依技術研究的技術選擇。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建房、兩席、準備、落子與同步是續局及聊天取得原房的前提。 |
| 2 | US2 離線後在期限內續局 | US1 | 重用已確認一手棋局及原憑證。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 以既有棋局測旁路訊息，再使用原身分及重啟能力驗跨故事保存。 |

- SC-004 的持久訊息斷言在 US3 補齊，US2 的續局路徑獨立完成棋局與原席位恢復。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1、O5；§4–5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3.3 O2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、Move、GameSnapshot | US1 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、RoomSnapshot | US1、US2 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 房間、席位、操作收據 | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 棋局及棋步 | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 最後在線 | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 訊息及序號 | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4，含公開 Store、HTTP 與整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 雙頁 UI | `npm --prefix connect-four/frontend run test:e2e` |

待開發程式位於 `connect-four/backend` 與 `connect-four/frontend`。測試與技術決策見 techstack.md、research.md §4。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| 介面 | seam | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| D1 | `OnlineRoomStore.registerRoom/joinRoom/ready/members` | 席位及準備提交、重複收據、跨房回滾 | Bearer 轉換及 HTTP 格式 |
| D2 | `OnlineRoomStore.play/moves/savedGame` | 同手唯一提交、保存勝方、唯讀第一觀測 | UI，HTTP 是否呼叫等價交易 |
| D2、D3 | `OnlineRoomStore.leave/sync/assessRooms/members` | 用相同原身分、原時間與真 MySQL 隔離驗證在線、認輸與逾時保存 | 排程啟動、HTTP/Bearer 接線 |
| B1 | `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | HTTP 准入、授權、重送與空盤 | 畫面如何呈現 |
| B2 | `POST /api/online/rooms/{roomId}/moves` | 授權、拒絕、重力、競合與終局 | 畫面晚到回應處理 |
| B3 | `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | HTTP 授權、回應前應見的裁定、重啟可恢復性 | 排程先行時無法由結果歸因 |
| B4、D4 | `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | 原身分准入、字數、排序、重送及只讀持久可見性 | 排程先行時無法單靠 HTTP 證明命令提交裁定 |

資料層入口據 research.md §3 和 `reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt`。Store 查詢已由摘錄確認無業務寫入；命令只有宣告。D1–D3 擬在對應 DB 案例完成最小持久行為時可用。D4 暫無公開 Store 讀寫宣告，最早在 US3 第一個 BE 案例開通 HTTP 文字保存與讀取。HTTP 路由依合約分案實作。

### 前端畫面測試

| 介面 | seam | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| F1 | 線上雙人、入房表單、等候畫面、同機及人機入口 | 呼叫正常入口後的控件、房碼和提示 | 真交易首次寫入者 |
| F2 | 欄按鈕、回合、盤面、結果及已確認快照 | 重力可見性、舊回應覆蓋、真雙頁同步時間 | 終局是哪一個交易先保存 |
| F3 | 離開房間、等待重連、原頁重整 | 續局及終局展示與操作限制 | 背景處理與命令的提交先後 |
| F4 | 聊天輸入、發訊者與文字列表 | 房內外隔離、錯誤提示、文字節點與跨頁順序 | 緩存以外的持久性來源 |

UI 依 ui/plan.md §2–5，每組畫面最早於對應 US 的 Journey 可用。前端延遲輸入須控制已擷取的真 HTTP 回應，兩次確定的伺服器 revision 可從回應讀取。

## 測試資料與環境

### 環境

- **資料庫**：每組資料列建立新 MySQL 8.4 InnoDB 測試資料庫 `connect_four_test`，執行 Flyway，清除先前案例全部房間及相依資料。每案重建；跨服務重啟案例使用同一隔離資料庫。資料層直接由環境提供 JDBC 連線，無 HTTP 或排程。
- **時間**：t0 為 2026-12-13T00:00:00Z，時間依案例精確至 UTC 微秒推進。回應門檻從成功確認至對手顯示以單調時基量測。HTTP 的在線評估可能並行，暫停瀏覽器輪詢只去掉頁面寫入者。
- **先手**：一般用受控抽籤讓小明先手；資料層準備獨立確認兩個合法結果。
- **身分與識別**：A、B、E 指小明、小華、小美各自生成且不同的 Bearer 憑證，H 為各自的雜湊，並以當次請求取得合法摘要。U1 至 U96 指具體 UUID `10000000-0000-4000-8000-000000000001` 起，末 12 位取十進位補零的案例數字。R、M、G、C 指建房、准入、準備所得房、會員、棋局、房碼；G2 指另一房透過開局取得的有效棋局識別。直接 Store 的候選房間及會員識別以新產生 UUID 入參指定，資料層 D41F01、D41F02 由呼叫者提供，HTTP 房碼只從回應取得。UNISSUED01 為隔離環境未發過的有效格式房碼。
- **瀏覽器**：兩原頁和第三頁各用獨立 Chromium BrowserContext，原頁憑證跨重整保留；前景本機 UI 5194、後端 8194。兩處同步不額外引入延遲，延遲快照案依指定方式限制回應送達次序。重啟使用同一時鐘與容器。能力據 research.md §2–4 及 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java`。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層首席房 | D41F01，R，原小明單席且未準備 | 依 DB-01 的 registerRoom 輸入登記 | US1 DB-01 之後 |
| 資料層雙席房 | D41F01，小明、小華兩席均未準備 | 資料層首席房；小華以自身 H、會員候選 ID、U2、摘要及 t0 執行 joinRoom | US1 DB-03 之後 |
| 資料層空棋局 | 兩有效席，0 手，小明先手 | 資料層雙席房；小明 U5、小華 U6 以各自 H 及 t0 準備，取得 G | US1 DB-05 之後 |
| 資料層一手棋局 | 欄 1 底格小明，輪小華，兩席 t0 | 資料層空棋局；小明以 H、U7、摘要及 t0 落第 1 手欄 1 | US1 DB-06 之後 |
| HTTP 首席房 | 小明一席，房碼 C | A 向建房 API 送 U1、小明，從回應取得 C、R、M | US1 BE-01 之後 |
| HTTP 雙席房 | 小明、小華、同房兩席 | HTTP 首席房；B 以 U2、小華、C 加入 | US1 BE-02 之後 |
| HTTP 空棋局 | 小明先手，手數 0 | HTTP 雙席房；A 用 U5、B 用 U6 準備。取得 G | US1 BE-06 之後 |
| 資料層黃方先手一手棋局 | 小華欄 1 底格、小明第 2 手，兩席 t0 | 資料層雙席房雙方準備，抽籤指定小華。小華以 H、U7、摘要及 t0 落第 1 手欄 1。 | US1 DB-06 之後，沿用 DB-05 已規劃驗證的另一先手 |
| 黃方先手一手棋局 | 小華欄 1 底格、小明第 2 手，兩席 t0 | HTTP 雙席房以 U5、U6 準備，抽籤指定小華；B 用 U7、G、第 1 手、欄 1。 | US1 BE-10 之後，沿用 DB-05 已規劃驗證的抽籤分支 |
| 一手對局 | 小明已下欄 1，輪小華，兩席 t0 | HTTP 空棋局；A 用 U7、G、第 1 手、欄 1。瀏覽器案以兩原頁重現等價流程 | HTTP：US1 BE-10 之後。原頁：US1 FE-01 之後 |
| 滿欄盤 | 欄 3 六枚交錯，輪小明第 7 手 | HTTP 空棋局；兩席輪流走欄 3 六次，U51–U56 | US1 BE-10 之後 |
| 直連四終局 | 小明在欄 1 連四，7 手 | HTTP 空棋局；兩席交替走 1、2、1、2、1、2、1，U51–U57 | US1 BE-10 之後 |
| 已有兩則訊息 | 一手盤，小明「先手」、小華「收到」 | 一手對局；A 以 U18 發「先手」，B 以 U19 發「收到」；原頁保留同一身分 | US3 BE-43 之後 |

棋盤取七欄六列；正斜向從左下至右上，反斜向從左上至右下。案例欄序均以逐手落入最低空格驗算，和局無四連，滿盤末手勝的前 41 手無勝方。時間界線均以各席最後確認時間計。

## 測試案例

每個 TDD Slice 與 Acceptance Journey 是一個紅燈 → 綠燈 → 重構循環。`tasks` 把每個案例拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例不屬於 TDD 循環，由 `tasks` 排成 `[非 TDD]` 任務。

各欄位的用法：

- **前置條件** → Arrange：依「Fixtures」表的建立方式建立引用的 Fixture，再做本案例列出的步驟。TDD Slice 不以「接續」引用其他案例。
- **輸入** → Act：使用寫出的具體值。
- **觀測通道**：Assert 只從這裡列出的回應、回傳值或畫面讀值。
- **預期輸出** → Assert：本案例要驗證的一個行為結果。Acceptance Journey 的第 n 條對應輸入的第 n 步。
- **必須不變** → Assert：輸入前已經存在、輸入後必須相同的狀態。只從觀測通道讀取，不另做會改變狀態的操作。沒有這種狀態時寫「無」並寫出原因。
- **意圖**、**預期 Red** → 意圖驗證：意圖只寫一個要防止的錯誤；預期 Red 寫這個錯誤發生時，從觀測通道會讀到的值。功能還沒實作時的失敗（例如路由不存在的 404、函式不存在）不寫在預期 Red。
- **需求依據**：意圖被破壞時會違反的需求。流程經過、但沒有斷言的需求不列。
- **量測步驟**、**通過門檻**、**執行時機**：只用在 NFR 驗證。量測步驟寫重複的操作與次數，使用具體值；通過門檻寫可以直接判定通過或失敗的數值條件；執行時機寫在哪個案例或 User Story 之後執行。NFR 驗證的類型、介面／seam、意圖、前置條件、觀測通道與需求依據，用法同 TDD Slice。

比對方式：

- 「相同」「等於」「維持」為指定值逐項相等，棋盤由頂列向下、列內左到右；棋步列號從最低格起，棋盤比對包含所有未下的格。
- 「恰有」「只有」「無」為指定集合精確比對，訊息清單順序比對整列和序號，不只比筆數。允許的競態拒絕代碼以明列集合判定，勝方由規格及原會員識別導出。
- 「首讀」為目標操作已返回後，在發送下一業務命令前，從獨立連線透過公開查詢讀取，按觀測欄順序比對。「鎖盤」表示所有落子控制停用。
- 「在…秒內」以前景本機同一單調時基計成功 HTTP 確認至對手新棋、新回合首次均可見，≤2 秒。資料上界含等號。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：FE-01。兩個獨立頁面建房、雙方準備、輪流落子至第七手直連四。

#### DB-01 建房保存首席

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`OnlineRoomStore.members`
- **意圖**：防止建房後首席未保存。
- **前置條件**：環境「資料庫」「時間」「身分與識別」
- **輸入**：以 R、房碼 D41F01、小明的 M、H、U1、對應請求摘要及 t0 登記。
- **觀測通道**：回傳 Admission；另以 R 呼叫 `OnlineRoomStore.members`。
- **預期輸出**：房間及收據指向 R。恰有小明的 M 一席，準備為 false，最後在線為 t0。
- **必須不變**：無，輸入前無已提交狀態。
- **預期 Red**：建房後首席未保存，讀回空席。
- **需求依據**：FR-001、FR-015

#### DB-02 同一登記重播原收據

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`
- **意圖**：防止重送另存一房。
- **前置條件**：Fixture「資料層首席房」
- **輸入**：以同 H、U1 及請求摘要重試，傳新候選房間和會員識別 R2、M2，房碼 D41F02。
- **觀測通道**：兩次 Admission／receipt；查 R 及 R2 的有效席。
- **預期輸出**：重試回原 R、M 及相同收據。R2 無有效席。
- **必須不變**：R 有原唯一席位小明。
- **預期 Red**：重送另存一房，R2 出現席位。
- **需求依據**：FR-016

#### DB-03 末席並行競爭

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.joinRoom`、`OnlineRoomStore.members`
- **意圖**：防止兩名競爭者均得到有效座位。
- **前置條件**：Fixture「資料層首席房」
- **輸入**：小華、小美用各自 H、會員候選 ID、U2、U3、相應摘要及 t0 同時嘗試加入 D41F01。
- **觀測通道**：兩次加入回傳；都返回後首讀有效席。
- **預期輸出**：恰一方得到加入，總共兩有效席，末席只屬於成功方。
- **必須不變**：小明的座位及原會籍。
- **預期 Red**：兩名競爭者均得到有效座位，超出兩席。
- **需求依據**：FR-002、FR-016

#### DB-04 跨房操作鍵衝突回滾

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`
- **意圖**：防止失去操作鍵競爭的房間仍保存一席。
- **前置條件**：環境「資料庫」「時間」「身分與識別」
- **輸入**：同 H、U4 同時登記目標 R、D41F01、小明，以及 R2、D41F02、小華。兩者請求摘要不同。
- **觀測通道**：兩次回傳及兩房首次 members。
- **預期輸出**：一方成功，另一方得到操作衝突，只有成功方的房間存在有效席。
- **必須不變**：無，輸入前無已提交狀態。
- **預期 Red**：失去操作鍵競爭的房間仍保存一席，回滾失敗。
- **需求依據**：FR-016

#### DB-05 雙方準備只保存一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.ready`、`OnlineRoomStore.savedGame`
- **意圖**：防止重送準備建立第二局。
- **前置條件**：Fixture「資料層雙席房」
- **輸入**：小明 U5、小華 U6 用各自 H、對應摘要與 t0 同時準備；成功後原樣重送觸發開局的 U5 或 U6。各用新房抽籤分別指定小明與小華。
- **觀測通道**：命令回傳、兩次 savedGame（開局後、重送後）、members。
- **預期輸出**：兩席均準備；兩次讀取是同一 G，先手是指定原玩家，零棋步、進行中。
- **必須不變**：兩位玩家的身分、座位。
- **預期 Red**：重送準備建立第二局，棋局識別改變。
- **需求依據**：FR-003、FR-015、FR-016、US1-3

#### DB-06 重送落子只提交一次

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.play`、`OnlineRoomStore.moves`
- **意圖**：防止重送多落一棋。
- **前置條件**：Fixture「資料層空棋局」
- **輸入**：小明以同 H、U7、摘要、R、G、手數 1、欄 1、t0 同時提交兩次。
- **觀測通道**：兩次回傳及第一次 moves、savedGame。
- **預期輸出**：收據相等，只有第 1 手欄 1；落點第 1 列且輪替一次至小華。
- **必須不變**：先手、棋局識別及進行中結果。
- **預期 Red**：重送多落一棋，手數變為 2。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-01 HTTP 建房身分與房碼

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止重送改配一個房碼。
- **前置條件**：環境「資料庫」「時間」「身分與識別」
- **輸入**：小明以 A 送 `{"operationId":"U1","nickname":"小明"}`，原樣重送。
- **觀測通道**：兩次 POST 回應中的房間與收據。
- **預期輸出**：兩次 201；房碼非空、房間 ID／會員 ID 及收據相等；一席小明。回應無憑證。
- **必須不變**：無，輸入前無已提交狀態。
- **預期 Red**：重送改配一個房碼，房間識別不同。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 房碼加入與重播席位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止重送給小華不同會員 ID。
- **前置條件**：Fixture「HTTP 首席房」
- **輸入**：小華以 B 送 `{"operationId":"U2","code":"C","nickname":"小華"}`，原樣重送。
- **觀測通道**：HTTP 回應及公開 members。
- **預期輸出**：兩次 201 及同一收據；同 R、C，兩原身分各一席且席位不同，小華的 youMemberId 為其原席。
- **必須不變**：小明的座位與準備。
- **預期 Red**：重送給小華不同會員 ID，原席未保留。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-03 房滿及失效拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止滿房仍接納小美。
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小美以 E 送 `{"operationId":"U3","code":"C","nickname":"小美"}`；另以 U4 把 code 換成環境保證未發行的 UNISSUED01。
- **觀測通道**：回應及公開 members。
- **預期輸出**：等候滿房 409 ROOM_FULL；未發行碼 404 ROOM_NOT_FOUND。
- **必須不變**：原房仍只有小明、小華兩席。
- **預期 Red**：滿房仍接納小美，出現第三席。
- **需求依據**：FR-002、US1-2

#### BE-04 操作鍵不得變更原輸入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止更換暱稱仍收到成功。
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小華以原 B 和 U2 送 `{"operationId":"U2","code":"C","nickname":"小美"}`。
- **觀測通道**：回應；P.members 首讀。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：兩原席及暱稱。
- **預期 Red**：更換暱稱仍收到成功，操作識別衝突未拒。
- **需求依據**：FR-016

#### BE-05 只允許原席位準備

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止外人請求改了小明準備為 true。
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小美以 E、U5 準備；獨立一次無 Bearer 重送同內容。
- **觀測通道**：HTTP 回應及 members。
- **預期輸出**：小美 403 ROOM_FORBIDDEN；缺憑證 401 UNAUTHORIZED。
- **必須不變**：兩席準備均 false。
- **預期 Red**：外人請求改了小明準備為 true，身分未核。
- **需求依據**：FR-016

#### BE-06 準備空盤與收據

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重送準備換局。
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：
  1. 小明以 A 送 `{"operationId": "U5"}`，重送 U5。
  2. 小華以 B 送 `{"operationId": "U6"}`，重送 U6。
- **觀測通道**：兩方命令回應；P.savedGame。
- **預期輸出**：小明準備而小華未準備時 game=null；小華準備後 200，同一 G 重播，棋盤所有 42 格 null、moveCount 0，先手及當前玩家均為小明，turnNumber 1。
- **必須不變**：兩席原身分。
- **預期 Red**：重送準備換局，game.id 改變。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 同步只向該房原會員揭露

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外同步取得原房快照。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小明以 A、小華以 B、小美以 E 各同步 R。
- **觀測通道**：三個 HTTP 回應。
- **預期輸出**：兩原席各得 200、同一房、相同 revision 與棋局，youMemberId 為請求者；小美 403 ROOM_FORBIDDEN，回應無房間或訊息。
- **必須不變**：相同棋盤、回合及手數。
- **預期 Red**：房外同步取得原房快照，洩露房內狀態。
- **需求依據**：FR-004、FR-011、FR-016

#### BE-08 離開等候房清準備再補位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止離房後原準備仍為 true。
- **前置條件**：Fixture「HTTP 雙席房」；小明以 U5 準備。
- **輸入**：小華以 B、U8 離開；首讀後小美以 E、U3 及原 C 加入；小華再重送原 U8。
- **觀測通道**：每次回應；離開、補位與重送各自首次唯讀 members。
- **預期輸出**：離開 200；只剩小明且 ready=false；小美加入 201、取得另一席；重送相同離開收據且 room=null，沒有釋出小美席位。
- **必須不變**：房碼與小明原席。
- **預期 Red**：離房後原準備仍為 true，補位前已能讀到。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-09 最後離開讓舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止關房後舊碼仍能加入。
- **前置條件**：Fixture「HTTP 首席房」
- **輸入**：小明以 A、U8 離開，第一次唯讀後由小美以 E、U3、舊 C 加入。
- **觀測通道**：離房與加入回應；唯讀 members。
- **預期輸出**：離開 200 後無有效席；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，原有效席本來就應釋出。
- **預期 Red**：關房後舊碼仍能加入，回應 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-10 落子按重力且只換一次手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止雙送增加兩棋。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小明用 A 送 `{"operationId": "U7", "gameId": "G", "turnNumber": 1, "columnNumber": 1}`，同一請求並行兩次。
- **觀測通道**：兩 HTTP 回應與首次 savedGame、moves。
- **預期輸出**：兩次 200、相等棋步收據；第 1 手的 columnNumber、rowNumber 都是 1，只有小明座色一棋，moveCount 1、turnNumber 2、currentMemberId 是小華。
- **必須不變**：棋局識別與先手。
- **預期 Red**：雙送增加兩棋，moveCount 變 2。
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-11 不同鍵競爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一手兩次被不同鍵接受。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小明以 A 並行送 `{"operationId": "U7", "gameId": "G", "turnNumber": 1, "columnNumber": 1}` 與 `{"operationId": "U9", "gameId": "G", "turnNumber": 1, "columnNumber": 2}`。
- **觀測通道**：兩 HTTP 回應及首次 savedGame、moves。
- **預期輸出**：只有一個 200；另一個 409 WRONG_TURN 或 STALE_TURN。已確認的一手欄號等於成功請求欄號，兩欄不會同時新增。
- **必須不變**：棋局識別與進行中結果。
- **預期 Red**：同一手兩次被不同鍵接受，盤面加兩棋。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-12 拒絕錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤玩家被接受。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小華 B 送 `{"operationId": "U9", "gameId": "G", "turnNumber": 1, "columnNumber": 1}`
- **觀測通道**：命令 HTTP 回應；第一筆另讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：已確認棋步、手數、棋局識別及結果與輸入前逐項相等。
- **預期 Red**：錯誤玩家被接受，增加一手。
- **需求依據**：FR-005、US1-5

#### BE-13 拒絕錯誤手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤手數被接受。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小明 A 送 `{"operationId": "U9", "gameId": "G", "turnNumber": 2, "columnNumber": 1}`
- **觀測通道**：命令 HTTP 回應；第一筆另讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已確認棋步、手數、棋局識別及結果與輸入前逐項相等。
- **預期 Red**：錯誤手數被接受，增加一手。
- **需求依據**：FR-005、US1-5

#### BE-14 拒絕異局識別

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止異局請求被接受。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小明 A 送 `{"operationId": "U9", "gameId": "G2", "turnNumber": 1, "columnNumber": 1}`
- **觀測通道**：命令 HTTP 回應；第一筆另讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已確認棋步、手數、棋局識別及結果與輸入前逐項相等。
- **預期 Red**：異局請求被接受，增加一手。
- **需求依據**：FR-005、US1-5

#### BE-15 拒絕越界欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界請求被接受。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小明 A 送 `{"operationId": "U9", "gameId": "G", "turnNumber": 1, "columnNumber": 8}`；另以新房送 `{"operationId": "U9", "gameId": "G", "turnNumber": 1, "columnNumber": 0}`。
- **觀測通道**：命令 HTTP 回應；第一筆另讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：已確認棋步、手數、棋局識別及結果與輸入前逐項相等。
- **預期 Red**：越界請求被接受，增加一手。
- **需求依據**：FR-005、US1-5

#### BE-16 拒絕已滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄仍接受第七顆。
- **前置條件**：Fixture「滿欄盤」
- **輸入**：小明 A 送 `{"operationId": "U9", "gameId": "G", "turnNumber": 7, "columnNumber": 3}`
- **觀測通道**：命令 HTTP 回應；第一筆另讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：已確認棋步、手數、棋局識別及結果與輸入前逐項相等。
- **預期 Red**：滿欄仍接受第七顆，增加一手。
- **需求依據**：FR-005、US1-5

#### BE-17 拒絕終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後仍接受落子。
- **前置條件**：Fixture「直連四終局」
- **輸入**：小華 B 送 `{"operationId": "U9", "gameId": "G", "turnNumber": 8, "columnNumber": 2}`
- **觀測通道**：命令 HTTP 回應；第一筆另讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：已確認棋步、手數、棋局識別及結果與輸入前逐項相等。
- **預期 Red**：終局後仍接受落子，增加一手。
- **需求依據**：FR-005、US1-5、FR-016

#### BE-18 拒絕房外落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止外人加入棋步。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小美 E 送 `{"operationId": "U9", "gameId": "G", "turnNumber": 1, "columnNumber": 1}`
- **觀測通道**：命令 HTTP 回應；第一筆另讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：已確認棋步、手數、棋局識別及結果與輸入前逐項相等。
- **預期 Red**：外人加入棋步，增加一手。
- **需求依據**：FR-016

#### BE-19 橫向連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手連四漏判。
- **前置條件**：Fixture「HTTP 空棋局」；依合法輪替先下欄序 1、1、2、2、3、3。
- **輸入**：小明 A 送 `{"operationId": "U60", "gameId": "G", "turnNumber": 7, "columnNumber": 4}`。
- **觀測通道**：命令 HTTP 回應；第一筆另讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：200，moveCount=7、turnNumber=null；result=connect_four，winnerMemberId=小明。
- **必須不變**：先前各棋步位置與先手。
- **預期 Red**：最後一手連四漏判，result 不是 connect_four。
- **需求依據**：FR-006、US1-6

#### BE-20 正斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手連四漏判。
- **前置條件**：Fixture「HTTP 空棋局」；依合法輪替先下欄序 1、2、2、3、4、3、3、4、7、4。
- **輸入**：小明 A 送 `{"operationId": "U60", "gameId": "G", "turnNumber": 11, "columnNumber": 4}`。
- **觀測通道**：命令 HTTP 回應；第一筆另讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：200，moveCount=11、turnNumber=null；result=connect_four，winnerMemberId=小明。
- **必須不變**：先前各棋步位置與先手。
- **預期 Red**：最後一手連四漏判，result 不是 connect_four。
- **需求依據**：FR-006、US1-6

#### BE-21 反斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手連四漏判。
- **前置條件**：Fixture「HTTP 空棋局」；依合法輪替先下欄序 7、6、6、5、4、5、5、4、1、4。
- **輸入**：小明 A 送 `{"operationId": "U60", "gameId": "G", "turnNumber": 11, "columnNumber": 4}`。
- **觀測通道**：命令 HTTP 回應；第一筆另讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：200，moveCount=11、turnNumber=null；result=connect_four，winnerMemberId=小明。
- **必須不變**：先前各棋步位置與先手。
- **預期 Red**：最後一手連四漏判，result 不是 connect_four。
- **需求依據**：FR-006、US1-6

#### BE-22 滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤無四連被判成勝負。
- **前置條件**：Fixture「HTTP 空棋局」；依合法輪替先下欄序 6、5、1、5、2、5、3、3、7、3、5、1、2、2、1、4、3、7、7、3、4、6、3、2、2、2、6、6、7、7、6、6、4、7、5、5、1、1、4、4、4。
- **輸入**：小華 B 送 `{"operationId": "U60", "gameId": "G", "turnNumber": 42, "columnNumber": 1}`。
- **觀測通道**：命令 HTTP 回應；第一筆另讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：200，moveCount=42、turnNumber=null；result=draw、winnerMemberId=null。
- **必須不變**：先前各棋步位置與先手。
- **預期 Red**：滿盤無四連被判成勝負，result 不是 draw。
- **需求依據**：FR-006、US1-6

#### BE-23 滿盤末手連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手連四漏判。
- **前置條件**：Fixture「HTTP 空棋局」；依合法輪替先下欄序 6、4、2、6、5、2、5、7、6、6、5、6、3、5、7、7、1、7、7、6、4、3、7、3、2、3、4、2、3、2、3、2、1、1、4、5、5、1、1、4、1。
- **輸入**：小華 B 送 `{"operationId": "U60", "gameId": "G", "turnNumber": 42, "columnNumber": 4}`。
- **觀測通道**：命令 HTTP 回應；第一筆另讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`。
- **預期輸出**：200，moveCount=42、turnNumber=null；result=connect_four，winnerMemberId=小華。
- **必須不變**：先前各棋步位置與先手。
- **預期 Red**：最後一手連四漏判，result 不是 connect_four。
- **需求依據**：FR-006、US1-6

#### FE-01 雙頁從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、等候房、欄按鈕
- **意圖**：防止七手直連四後雙頁未確認同一勝方。
- **前置條件**：環境「資料庫」「時間」「身分與識別」；環境「瀏覽器」「先手」。
- **輸入**：
  1. 小明、小華在獨立頁開「線上雙人」。小明填「暱稱」小明，點「建立房間」；小華填暱稱與取得的房碼 C，點「加入房間」。
  2. 小明點「準備」；小華點「準備」，再重送小華的同一準備操作。
  3. 由小明開始輪流點欄 1、2、1、2、1、2、1。每次只在前一手已顯示後再下一手；每一手從送棋方成功確認開始計時，保留對手首次顯示的時間。
- **觀測通道**：兩頁可見房碼、座位、準備、棋盤、回合、手數、欄按鈕可用性與終局；同一單調時基與 HTTP 落子成功事件。
- **預期輸出**：
  1. 兩頁列同一 C 及小明、小華，各有各自座位。
  2. 小明準備後只有其狀態更新。雙方準備後只見一局 42 格空盤，兩頁指向同一先手小明。
  3. 每手兩頁相符且非當前頁的各欄停用。每手成功至對手看到該棋與更新回合狀態皆 ≤2 秒，末手以終局鎖盤作新的回合狀態。第 7 手欄 1 自底四格均小明座色，欄 2 自底三格均小華座色；兩頁顯示「小明獲勝」並鎖盤。
- **必須不變**：入房後房碼及兩人座位持續保持。
- **預期 Red**：兩頁勝方不同，第七手後其中一頁未顯示小明獲勝。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊盤不覆蓋新盤

- **類型**：TDD Slice
- **介面／seam**：F2／同步回應後的棋盤
- **意圖**：防止晚到回應回退畫面。
- **前置條件**：Fixture「一手對局」；環境「瀏覽器」。
- **輸入**：小華點欄 2。讓小明頁得第 2 手的快照，再放行預先保留的第 1 手同房快照；另用獨立一次讓舊房的回應晚到。
- **觀測通道**：快照抵達次序與其 revision；舊回應後、下一筆輪詢前立即讀棋盤、手數、回合、可用欄。
- **預期輸出**：仍為第 2 手的盤面，底列欄 1 小明、欄 2 小華，手數 2、小明行棋。
- **必須不變**：舊回應前的第 2 手畫面與當時的可操作狀態。
- **預期 Red**：晚到回應回退畫面，手數從 2 變為 1。
- **需求依據**：FR-004、US1-4

#### FE-03 候補與房碼拒絕提示

- **類型**：TDD Slice
- **介面／seam**：F1／房間等候、加入房間
- **意圖**：防止已關房碼仍顯示可加入。
- **前置條件**：Fixture「HTTP 雙席房」；環境「瀏覽器」，第三頁為小美。
- **輸入**：小美填 C 並點「加入房間」；重新獨立執行，原兩人依序點「離開房間」後，小美再填舊 C 點加入。
- **觀測通道**：第三頁表單回饋；房間仍存在時讀兩原頁座位。
- **預期輸出**：先顯示「房間已滿」，關房後顯示「找不到房間，或房碼已失效」。
- **必須不變**：滿房拒絕當下原兩席。
- **預期 Red**：已關房碼仍顯示可加入，失效提示未呈現。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-04 原模式仍可走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、同機與人機棋盤
- **意圖**：防止模式入口仍顯示但無法走棋。
- **前置條件**：環境「瀏覽器」，新首頁。
- **輸入**：在獨立頁分別點「同機雙人」及「人機對戰」，由玩家點第 1 欄；同機的第二人再點第 2 欄，人機則等待電腦完成一手。
- **觀測通道**：棋盤、棋子數、席位、輪替與輸入狀態。
- **預期輸出**：兩模式都可開始。同機欄 1、2 底格各一棋、顏色不同；人機顯示電腦席，電腦回合鎖輸入並在合法欄完成一手。
- **必須不變**：兩模式未落子前的原席位類型。
- **預期 Red**：模式入口仍顯示但無法走棋，手數維持 0。
- **需求依據**：FR-017、US1-8

#### FE-05 線上配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上可落子但視覺規範被破壞。
- **前置條件**：Fixture「一手對局」；環境「瀏覽器」，小華再下欄 2。
- **輸入**：兩頁檢視房間背景、欄按鈕、座位與紅黃棋文字及樣式。
- **觀測通道**：兩頁可見樣式及計算字體。
- **預期輸出**：背景 #0B1630，紅棋 #F76472，黃棋 #FFD15C，字體清單為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；座位及棋盤提供文字名稱，欄按鈕可聚焦。
- **必須不變**：棋盤與輪替。
- **預期 Red**：線上可落子但視覺規範被破壞，背景顏色錯誤。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：FE-06。各獨立棋局先下一手，隔離一位玩家並控制最後在線時間，重連或逾時。

#### DB-07 期限內離開立即保存認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止離開回應成功卻未提交裁定。
- **前置條件**：Fixture「資料層空棋局」
- **輸入**：在未啟動 HTTP 或定時評估的資料層環境，小明以 H、R、U8、同請求摘要及 t0 時鐘離開。
- **觀測通道**：離開回傳；第一個後續讀取為 P.savedGame(R)，讀 moves(G) 及小華的 members。
- **預期輸出**：第一筆讀回 resignation，小華是勝方；沒有棋步。
- **必須不變**：原棋局識別與小華最後在線 t0。
- **預期 Red**：離開回應成功卻未提交裁定，首讀仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、US2-1

#### DB-08 期限內原席同步才能更新在線

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members`
- **意圖**：防止在期限前同步仍無法恢復。
- **前置條件**：Fixture「資料層一手棋局」
- **輸入**：同一資料庫單獨執行：小華在 t+28 同步，首讀後小明於 t+29.999999 同步。以各自 H、R、指定 Clock。
- **觀測通道**：每次同步前後的 members 及 savedGame，無 HTTP 排程。
- **預期輸出**：每次只有請求者 lastSeenAt 改為當次時間；末次確認恢復原兩席，棋局 in_progress，原手數和下一輪仍為小華。
- **必須不變**：棋局識別、已確認欄 1 底格與手數 1。
- **預期 Red**：在期限前同步仍無法恢復，或把對手的最後在線一同續期。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-3

#### DB-09 定時評估無請求也完成裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`
- **意圖**：防止評估必須等同步才會裁定。
- **前置條件**：Fixture「資料層一手棋局」；獨立三次，末確認時間分別為「小明 t0、小華 t+28」「小明 t0、小華 t+10」「兩席 t0」。以原席位同步建立時間。
- **輸入**：依序各房首次評估在 t+30；等待房再於 t+40 評估。重送評估同一時點。
- **觀測通道**：每次評估返回後先 P.savedGame(R) 及 P.members(R)，不中途用同步觀測。
- **預期輸出**：第一房 timeout、勝方小華；第二房 t+30 為 in_progress、未有勝方，t+40 void；第三房 t+30 void。重送後已保存的終局仍相等。
- **必須不變**：兩席最後在線時間及原欄 1 棋步。
- **預期 Red**：評估必須等同步才會裁定，首讀結果仍 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 對手在線／小明落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止命令返回後首次讀取的結果或勝方與期限規則不符。
- **前置條件**：Fixture「資料層黃方先手一手棋局」；小明最後確認在線 t0，小華於 t+28 以原身分同步。僅資料層，沒有 HTTP 或定時評估。
- **輸入**：t+30 由小明原憑證單獨送出 `play`，房間 R、小明的 H、U96、對應摘要、棋局 G、手數 2、欄 2、時間 t+30。
- **觀測通道**：操作回傳；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：拒絕已到期原席位的命令；首讀持久結果 為 timeout、勝方為小華。
- **必須不變**：小華已確認的欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：命令返回後首次讀取的結果或勝方與期限規則不符，後續同步可掩蓋。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### DB-11 仍在等待／小明落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止命令返回後首次讀取的結果或勝方與期限規則不符。
- **前置條件**：Fixture「資料層黃方先手一手棋局」；小明最後確認在線 t0，小華於 t+10 以原身分同步。僅資料層，沒有 HTTP 或定時評估。
- **輸入**：t+30 由小明原憑證單獨送出 `play`，房間 R、小明的 H、U96、對應摘要、棋局 G、手數 2、欄 2、時間 t+30。
- **觀測通道**：操作回傳；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：拒絕已到期原席位的命令；首讀持久結果 為 in_progress、勝方為空。
- **必須不變**：小華已確認的欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：命令返回後首次讀取的結果或勝方與期限規則不符，後續同步可掩蓋。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### DB-12 雙方到期／小明落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止命令返回後首次讀取的結果或勝方與期限規則不符。
- **前置條件**：Fixture「資料層黃方先手一手棋局」；兩席最後確認在線均為 t0。僅資料層，沒有 HTTP 或定時評估。
- **輸入**：t+30 由小明原憑證單獨送出 `play`，房間 R、小明的 H、U96、對應摘要、棋局 G、手數 2、欄 2、時間 t+30。
- **觀測通道**：操作回傳；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：拒絕已到期原席位的命令；首讀持久結果 為 void、勝方為空。
- **必須不變**：小華已確認的欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：命令返回後首次讀取的結果或勝方與期限規則不符，後續同步可掩蓋。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### DB-13 對手在線／小明離開

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止命令返回後首次讀取的結果或勝方與期限規則不符。
- **前置條件**：Fixture「資料層一手棋局」；小明最後確認在線 t0，小華於 t+28 以原身分同步。僅資料層，沒有 HTTP 或定時評估。
- **輸入**：t+30 由小明原憑證單獨送出 `leave`，房間 R、小明的 H、U96、對應摘要、固定在 t+30 的 Clock。
- **觀測通道**：操作回傳；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：拒絕已到期原席位的命令；首讀持久結果 為 timeout、勝方為小華。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；離開遭拒，兩席皆仍可由 members 讀回，最後確認時間和有效席不變。
- **預期 Red**：命令返回後首次讀取的結果或勝方與期限規則不符，後續同步可掩蓋。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 仍在等待／小明離開

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止命令返回後首次讀取的結果或勝方與期限規則不符。
- **前置條件**：Fixture「資料層一手棋局」；小明最後確認在線 t0，小華於 t+10 以原身分同步。僅資料層，沒有 HTTP 或定時評估。
- **輸入**：t+30 由小明原憑證單獨送出 `leave`，房間 R、小明的 H、U96、對應摘要、固定在 t+30 的 Clock。
- **觀測通道**：操作回傳；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：拒絕已到期原席位的命令；首讀持久結果 為 in_progress、勝方為空。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；離開遭拒，兩席皆仍可由 members 讀回，最後確認時間和有效席不變。
- **預期 Red**：命令返回後首次讀取的結果或勝方與期限規則不符，後續同步可掩蓋。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 雙方到期／小明離開

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止命令返回後首次讀取的結果或勝方與期限規則不符。
- **前置條件**：Fixture「資料層一手棋局」；兩席最後確認在線均為 t0。僅資料層，沒有 HTTP 或定時評估。
- **輸入**：t+30 由小明原憑證單獨送出 `leave`，房間 R、小明的 H、U96、對應摘要、固定在 t+30 的 Clock。
- **觀測通道**：操作回傳；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：拒絕已到期原席位的命令；首讀持久結果 為 void、勝方為空。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；離開遭拒，兩席皆仍可由 members 讀回，最後確認時間和有效席不變。
- **預期 Red**：命令返回後首次讀取的結果或勝方與期限規則不符，後續同步可掩蓋。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 對手在線／小明同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止命令返回後首次讀取的結果或勝方與期限規則不符。
- **前置條件**：Fixture「資料層一手棋局」；小明最後確認在線 t0，小華於 t+28 以原身分同步。僅資料層，沒有 HTTP 或定時評估。
- **輸入**：t+30 由小明原憑證單獨送出 `sync`，房間 R、小明的 H、固定在 t+30 的 Clock。
- **觀測通道**：操作回傳；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：仍能讀當前狀態且不能續期；首讀持久結果 為 timeout、勝方為小華。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：命令返回後首次讀取的結果或勝方與期限規則不符，後續同步可掩蓋。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-17 仍在等待／小明同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止命令返回後首次讀取的結果或勝方與期限規則不符。
- **前置條件**：Fixture「資料層一手棋局」；小明最後確認在線 t0，小華於 t+10 以原身分同步。僅資料層，沒有 HTTP 或定時評估。
- **輸入**：t+30 由小明原憑證單獨送出 `sync`，房間 R、小明的 H、固定在 t+30 的 Clock。
- **觀測通道**：操作回傳；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：仍能讀當前狀態且不能續期；首讀持久結果 為 in_progress、勝方為空。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：命令返回後首次讀取的結果或勝方與期限規則不符，後續同步可掩蓋。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-18 雙方到期／小明同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止命令返回後首次讀取的結果或勝方與期限規則不符。
- **前置條件**：Fixture「資料層一手棋局」；兩席最後確認在線均為 t0。僅資料層，沒有 HTTP 或定時評估。
- **輸入**：t+30 由小明原憑證單獨送出 `sync`，房間 R、小明的 H、固定在 t+30 的 Clock。
- **觀測通道**：操作回傳；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：仍能讀當前狀態且不能續期；首讀持久結果 為 void、勝方為空。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：命令返回後首次讀取的結果或勝方與期限規則不符，後續同步可掩蓋。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-19 對手在線／小華落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止對手在線／小華落子錯失期限效果。
- **前置條件**：Fixture「資料層一手棋局」；小明 t0、小華在 t+28 原身分同步。無 HTTP 或定時評估。
- **輸入**：只呼叫 `play`，參數為 R、小華 H、U96、對應摘要、G、手 2、欄 2、t+30。
- **觀測通道**：命令回傳；第一份獨立 savedGame(R)，再讀 moves(G) 和 members(R)。過程不再次同步。
- **預期輸出**：拒絕原本輪到的小華落第 2 手；不會多一棋。 首份持久裁定為 timeout，小華勝。
- **必須不變**：原棋步及小明 t0。小華最後在線亦維持前提值。
- **預期 Red**：獨立首讀裁定不符，或合法的其他命令副作用取代期限判定。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### DB-20 仍在等待／小華落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止仍在等待／小華落子錯失期限效果。
- **前置條件**：Fixture「資料層一手棋局」；小明 t0、小華在 t+10 原身分同步。無 HTTP 或定時評估。
- **輸入**：只呼叫 `play`，參數為 R、小華 H、U96、對應摘要、G、手 2、欄 2、t+30。
- **觀測通道**：命令回傳；第一份獨立 savedGame(R)，再讀 moves(G) 和 members(R)。過程不再次同步。
- **預期輸出**：拒絕暫停局落子且不更新在線。 首份持久裁定為 in_progress，無勝方。
- **必須不變**：原棋步及小明 t0。小華最後在線亦維持前提值。
- **預期 Red**：獨立首讀裁定不符，或合法的其他命令副作用取代期限判定。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### DB-21 對手在線／小華離開

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止對手在線／小華離開錯失期限效果。
- **前置條件**：Fixture「資料層一手棋局」；小明 t0、小華在 t+28 原身分同步。無 HTTP 或定時評估。
- **輸入**：只呼叫 `leave`，參數為 R、小華 H、U96、對應摘要與 t+30 的 Clock。
- **觀測通道**：命令回傳；第一份獨立 savedGame(R)，再讀 moves(G) 和 members(R)。過程不再次同步。
- **預期輸出**：先完成逾時裁定，然後離開，只釋放小華有效席。 首份持久裁定為 timeout，小華勝。
- **必須不變**：原棋步及小明 t0。
- **預期 Red**：獨立首讀裁定不符，或合法的其他命令副作用取代期限判定。
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### DB-22 仍在等待／小華離開

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止仍在等待／小華離開錯失期限效果。
- **前置條件**：Fixture「資料層一手棋局」；小明 t0、小華在 t+10 原身分同步。無 HTTP 或定時評估。
- **輸入**：只呼叫 `leave`，參數為 R、小華 H、U96、對應摘要與 t+30 的 Clock。
- **觀測通道**：命令回傳；第一份獨立 savedGame(R)，再讀 moves(G) 和 members(R)。過程不再次同步。
- **預期輸出**：小華仍具資格；其離開在暫停局判認輸。 首份持久裁定為 resignation，小明勝。
- **必須不變**：原棋步及小明 t0。
- **預期 Red**：獨立首讀裁定不符，或合法的其他命令副作用取代期限判定。
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### DB-23 對手在線／小華同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止對手在線／小華同步錯失期限效果。
- **前置條件**：Fixture「資料層一手棋局」；小明 t0、小華在 t+28 原身分同步。無 HTTP 或定時評估。
- **輸入**：只呼叫 `sync`，參數為 R、小華 H、t+30 的 Clock。
- **觀測通道**：命令回傳；第一份獨立 savedGame(R)，再讀 moves(G) 和 members(R)。過程不再次同步。
- **預期輸出**：回原資格與裁定；保有原小華身分。 首份持久裁定為 timeout，小華勝。
- **必須不變**：原棋步及小明 t0。
- **預期 Red**：獨立首讀裁定不符，或合法的其他命令副作用取代期限判定。
- **需求依據**：FR-010、FR-015、US2-4、FR-011

#### DB-24 仍在等待／小華同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止仍在等待／小華同步錯失期限效果。
- **前置條件**：Fixture「資料層一手棋局」；小明 t0、小華在 t+10 原身分同步。無 HTTP 或定時評估。
- **輸入**：只呼叫 `sync`，參數為 R、小華 H、t+30 的 Clock。
- **觀測通道**：命令回傳；第一份獨立 savedGame(R)，再讀 moves(G) 和 members(R)。過程不再次同步。
- **預期輸出**：同一次同步使未過期的小華返回並得到勝方。 首份持久裁定為 timeout，小華勝。
- **必須不變**：原棋步及小明 t0。
- **預期 Red**：獨立首讀裁定不符，或合法的其他命令副作用取代期限判定。
- **需求依據**：FR-010、FR-015、US2-4、FR-011

#### BE-24 主動離開終止對局或暫停局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止暫停局仍不裁認輸。
- **前置條件**：Fixture「一手對局」；各用獨立房，小明在 t0 或 t+5.000001 離開。暫停支以小華先在 t+5 同步，確定已暫停。
- **輸入**：小明以 A 送 `{"operationId": "U8"}`；原樣重送。
- **觀測通道**：兩回應與首次 P.savedGame；最後由小華同步核對。
- **預期輸出**：兩次 200、同離開收據及 room=null；終局 result=resignation 且 winnerMemberId=小華，兩方不能再行棋。
- **必須不變**：原一手棋步及棋局。
- **預期 Red**：暫停局仍不裁認輸，savedGame 為 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1

#### BE-25 五秒邊界控制落子資格

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止剛好五秒仍允許第 2 手。
- **前置條件**：Fixture「一手對局」
- **輸入**：各用新房：小明末在線 t0，小華在 t+4.999999、t+5 或 t+5.000001 同步，立即以 B 送 `{"operationId": "U96", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`。
- **觀測通道**：目標同步回應、落子回應、首次 P.moves 與 P.members。
- **預期輸出**：4.999999 秒快照 playing，落子 200 成第 2 手；5 與 5.000001 秒快照 paused，落子 409 GAME_PAUSED，棋步一筆。
- **必須不變**：小明最後在線 t0；拒絕組合的棋盤、棋局及結果。
- **預期 Red**：剛好五秒仍允許第 2 手，離線條件晚生效。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-26 重啟期限內以原憑證還原

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/join`
- **意圖**：防止重啟遺失身分。
- **前置條件**：Fixture「一手對局」；HTTP 停止，原 MySQL 保留。在 t+28 以原資料庫重啟 HTTP，小華同步一次。
- **輸入**：在 t+29.999999 由小明 A 同步 R；小美 E 用原 C 送 `{"operationId":"U3","code":"C","nickname":"小美"}`。
- **觀測通道**：小明同步快照、小美加入回應及公開 members、savedGame。
- **預期輸出**：原 A 得 200，原 R、C、小明原 M 和 G，moveCount 1、盤底欄 1 小明座色、currentMemberId 小華；房碼加入 409 ROOM_UNAVAILABLE，不能取得原席。
- **必須不變**：確認棋步、手數、進行中結果、小華最後在線及原席。
- **預期 Red**：重啟遺失身分，原憑證無法讀回原棋局。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-27 對手在線／小明落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期者得到新操作資格或首讀缺少應有期限結果。
- **前置條件**：Fixture「黃方先手一手棋局」；小明最後確認在線 t0，小華於 t+28 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小明原憑證單獨送出 `POST /api/online/rooms/{roomId}/moves` `{"operationId": "U96", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀持久結果 為 timeout、勝方為小華。
- **必須不變**：小華已確認的欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：到期者得到新操作資格或首讀缺少應有期限結果，以回應與首份讀值判定。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-28 仍在等待／小明落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期者得到新操作資格或首讀缺少應有期限結果。
- **前置條件**：Fixture「黃方先手一手棋局」；小明最後確認在線 t0，小華於 t+10 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小明原憑證單獨送出 `POST /api/online/rooms/{roomId}/moves` `{"operationId": "U96", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀持久結果 為 in_progress、勝方為空。
- **必須不變**：小華已確認的欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：到期者得到新操作資格或首讀缺少應有期限結果，以回應與首份讀值判定。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-29 雙方到期／小明落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期者得到新操作資格或首讀缺少應有期限結果。
- **前置條件**：Fixture「黃方先手一手棋局」；兩席最後確認在線均為 t0。停兩頁輪詢。
- **輸入**：t+30 由小明原憑證單獨送出 `POST /api/online/rooms/{roomId}/moves` `{"operationId": "U96", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀持久結果 為 void、勝方為空。
- **必須不變**：小華已確認的欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：到期者得到新操作資格或首讀缺少應有期限結果，以回應與首份讀值判定。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-30 對手在線／小明離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止到期者得到新操作資格或首讀缺少應有期限結果。
- **前置條件**：Fixture「一手對局」；小明最後確認在線 t0，小華於 t+28 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小明原憑證單獨送出 `POST /api/online/rooms/{roomId}/leave` `{"operationId": "U96"}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀持久結果 為 timeout、勝方為小華。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；離開遭拒，兩席皆仍可由 members 讀回，最後確認時間和有效席不變。
- **預期 Red**：到期者得到新操作資格或首讀缺少應有期限結果，以回應與首份讀值判定。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-31 仍在等待／小明離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止到期者得到新操作資格或首讀缺少應有期限結果。
- **前置條件**：Fixture「一手對局」；小明最後確認在線 t0，小華於 t+10 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小明原憑證單獨送出 `POST /api/online/rooms/{roomId}/leave` `{"operationId": "U96"}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀持久結果 為 in_progress、勝方為空。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；離開遭拒，兩席皆仍可由 members 讀回，最後確認時間和有效席不變。
- **預期 Red**：到期者得到新操作資格或首讀缺少應有期限結果，以回應與首份讀值判定。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-32 雙方到期／小明離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止到期者得到新操作資格或首讀缺少應有期限結果。
- **前置條件**：Fixture「一手對局」；兩席最後確認在線均為 t0。停兩頁輪詢。
- **輸入**：t+30 由小明原憑證單獨送出 `POST /api/online/rooms/{roomId}/leave` `{"operationId": "U96"}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀持久結果 為 void、勝方為空。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；離開遭拒，兩席皆仍可由 members 讀回，最後確認時間和有效席不變。
- **預期 Red**：到期者得到新操作資格或首讀缺少應有期限結果，以回應與首份讀值判定。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-33 對手在線／小明同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止到期者得到新操作資格或首讀缺少應有期限結果。
- **前置條件**：Fixture「一手對局」；小明最後確認在線 t0，小華於 t+28 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小明原憑證單獨送出 `POST /api/online/rooms/{roomId}/sync` 無 body。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：200，canAct=false、youMemberId=小明的原 M；首讀持久結果 為 timeout、勝方為小華。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：到期者得到新操作資格或首讀缺少應有期限結果，以回應與首份讀值判定。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-34 仍在等待／小明同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止到期者得到新操作資格或首讀缺少應有期限結果。
- **前置條件**：Fixture「一手對局」；小明最後確認在線 t0，小華於 t+10 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小明原憑證單獨送出 `POST /api/online/rooms/{roomId}/sync` 無 body。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：200，canAct=false、youMemberId=小明的原 M；首讀持久結果 為 in_progress、勝方為空。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：到期者得到新操作資格或首讀缺少應有期限結果，以回應與首份讀值判定。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-35 雙方到期／小明同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止到期者得到新操作資格或首讀缺少應有期限結果。
- **前置條件**：Fixture「一手對局」；兩席最後確認在線均為 t0。停兩頁輪詢。
- **輸入**：t+30 由小明原憑證單獨送出 `POST /api/online/rooms/{roomId}/sync` 無 body。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：200，canAct=false、youMemberId=小明的原 M；首讀持久結果 為 void、勝方為空。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：到期者得到新操作資格或首讀缺少應有期限結果，以回應與首份讀值判定。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-36 對手在線／小華落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限到時仍成功走第 2 手。
- **前置條件**：Fixture「一手對局」；小明最後確認在線 t0，小華於 t+28 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小華原憑證單獨送出 `POST /api/online/rooms/{roomId}/moves` `{"operationId": "U96", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：409 GAME_FINISHED；首讀持久結果 為 timeout、勝方小華。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：期限到時仍成功走第 2 手，盤面增加一棋。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-37 仍在等待／小華落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子被當作返回而完成錯誤裁定。
- **前置條件**：Fixture「一手對局」；小明最後確認在線 t0，小華於 t+10 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小華原憑證單獨送出 `POST /api/online/rooms/{roomId}/moves` `{"operationId": "U96", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：409 GAME_PAUSED；首讀持久結果 為 in_progress、無勝方。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。
- **預期 Red**：落子被當作返回而完成錯誤裁定，或多一棋。
- **需求依據**：FR-009、FR-010、US2-4

#### BE-38 對手在線／小華離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止主動離開覆蓋原逾時裁定。
- **前置條件**：Fixture「一手對局」；小明最後確認在線 t0，小華於 t+28 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小華原憑證單獨送出 `POST /api/online/rooms/{roomId}/leave` `{"operationId": "U96"}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：200 且 room=null；首讀持久結果 為 timeout、勝方小華。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；小明仍有效席的最後確認時間保持 t0。members 讀取排除已主動離席的小華，無法由該查詢斷言其離席後保存的時間。
- **預期 Red**：主動離開覆蓋原逾時裁定，結果變 resignation。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-39 仍在等待／小華離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止仍有資格的暫離者離開未認輸。
- **前置條件**：Fixture「一手對局」；小明最後確認在線 t0，小華於 t+10 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小華原憑證單獨送出 `POST /api/online/rooms/{roomId}/leave` `{"operationId": "U96"}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：200 且 room=null；首讀持久結果 為 resignation、勝方小明。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；小明仍有效席的最後確認時間保持 t0。members 讀取排除已主動離席的小華，無法由該查詢斷言其離席後保存的時間。
- **預期 Red**：仍有資格的暫離者離開未認輸，結果仍 in_progress。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-40 對手在線／小華同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止仍在線的同步返回錯誤結果。
- **前置條件**：Fixture「一手對局」；小明最後確認在線 t0，小華於 t+28 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小華原憑證單獨送出 `POST /api/online/rooms/{roomId}/sync` 無 body。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：200、原小華 youMemberId；首讀持久結果 為 timeout、勝方小華。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；原到期小明的最後確認時間仍 t0。
- **預期 Red**：仍在線的同步返回錯誤結果，結果未裁定。
- **需求依據**：FR-010、US2-4

#### BE-41 仍在等待／小華同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止在期限內的同步未確認返回。
- **前置條件**：Fixture「一手對局」；小明最後確認在線 t0，小華於 t+10 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小華原憑證單獨送出 `POST /api/online/rooms/{roomId}/sync` 無 body。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`。送新請求前完成首次觀測。
- **預期輸出**：200、原小華 youMemberId；首讀持久結果 為 timeout、勝方小華。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；原到期小明的最後確認時間仍 t0。
- **預期 Red**：在期限內的同步未確認返回，仍顯示等待。
- **需求依據**：FR-010、FR-011、US2-4

#### BE-42 拒絕以重送改寫終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止重送或離開覆蓋終局。
- **前置條件**：Fixture「直連四終局」；將業務時間推進 t+30。
- **輸入**：小明原樣重送贏棋第 7 手的 U57，再由小華以 B、U8 送新離房。
- **觀測通道**：兩命令回應及各自第一筆 P.savedGame、moves。
- **預期輸出**：原回應 200，重送收據仍為原第 7 手及小明勝；離開 200 只離席。首讀始終 connect_four、勝方小明。
- **必須不變**：原盤 7 手、先手及同一終局。
- **預期 Red**：重送或離開覆蓋終局，勝方或結果改變。
- **需求依據**：FR-008、FR-010、FR-015、FR-016

#### FE-06 斷線後返回或到期

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／等待重連、重整原分頁、終局畫面
- **意圖**：防止連線中斷後的原身分失去應有的續局或結果。
- **前置條件**：環境「資料庫」「瀏覽器」「時間」「先手」；每條分支重建新房。
- **輸入**：
  1. 兩個獨立頁面以小明／小華建立及加入，雙方準備，小明先點欄 1。
  2. 隔離小明頁面連線，推進到 t+5，小華同步後依原欄按鈕嘗試第 2 手。
  3. 返回分支：小華維持在線至 t+28；小明在 t+29.999999 重整原頁並恢復連線。
  4. 到期分支：小明 t0、原小華 t+10；t+30 先讓過期小明同步，再各用獨立的一局讓小華於 t+31 返回，或讓兩席無返回至 t+40。
- **觀測通道**：兩頁房碼、席位、手數、盤面、提示與欄按鈕；目標 sync 回應及終局畫面。
- **預期輸出**：
  1. 同一房、原兩席；第 1 手在欄 1 底格，小華回合。
  2. 顯示「等待重連」並停用小華欄按鈕，第 2 手未加到棋盤。
  3. 小明回到原座位、原棋局及第 1 手，輪到小華。
  4. 小明到期後只能讀等待且不能落子；小華早於自己期限返回則小華逾時獲勝，無人返回分支顯示「對局作廢。雙方重連均已逾時」。均鎖盤。
- **必須不變**：已確認第 1 手及原棋局識別。
- **預期 Red**：在期限內無法取回原席，或逾期者恢復了落子資格。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-07 主動認輸的對手畫面

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間與終局
- **意圖**：防止對手仍可落子。
- **前置條件**：Fixture「一手對局」；雙頁顯示同一局。
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華的結果、已確認棋子、欄按鈕。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，所有欄停用。
- **必須不變**：原欄 1 底格與手數 1。
- **預期 Red**：對手仍可落子，認輸沒有實際鎖盤。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：FE-08。兩位玩家與一位房外訪客驗證房內訊息及原頁重整後的順序。

#### BE-43 房內訊息寫入後可按序讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止第二則書寫成功但首份清單遺失或倒序。
- **前置條件**：Fixture「一手對局」
- **輸入**：小明 A 發 `{"operationId": "U18", "messageText": "先手"}` 後小華 B 發 `{"operationId": "U19", "messageText": "收到"}`。
- **觀測通道**：兩個命令回應；兩人各 GET messages；P.savedGame、moves、members。
- **預期輸出**：兩次 200；兩份清單依序同為小明「先手」、小華「收到」，sequenceNumber 自 1 起連續到 2 且 senderMemberId 指各原席。
- **必須不變**：棋盤、輪次、結果及最後在線 t0。
- **預期 Red**：第二則書寫成功但首份清單遺失或倒序，序號不為 1、2。
- **需求依據**：FR-010、FR-012、FR-015、SC-005、US3-1

#### BE-44 同一發訊重送只保存一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止原訊息再次附加。
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：小明 A 以原 U18 同時重送兩次「先手」。
- **觀測通道**：命令回應、首 GET messages。
- **預期輸出**：兩次 200、原收據相同，原 sequenceNumber 1 沒有再使用於新訊息。
- **必須不變**：清單仍為兩則同序、同發訊者及同內容。
- **預期 Red**：原訊息再次附加，清單達三則。
- **需求依據**：FR-012、FR-016

#### BE-45 重疊新訊息各快照一致

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止兩筆新訊息共用一序號。
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：小明用 A、U20 送「第三候選」，小華用 B、U21 送「第四候選」，兩請求重疊。
- **觀測通道**：兩回應及兩席首份 GET；P.savedGame、moves、members。
- **預期輸出**：兩次 200，兩個新序號恰為 3、4，各出現一次；兩讀取者以相同、嚴格遞增的清單順序讀回。
- **必須不變**：原兩則訊息及已確認棋盤與最後在線時間。
- **預期 Red**：兩筆新訊息共用一序號，至少一份清單缺一則。
- **需求依據**：FR-010、FR-012、FR-016

#### BE-46 房外不能讀該房訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外讀得到成功。
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：小美持房碼 C、非會員 E 讀取 R 的訊息。
- **觀測通道**：小美回應；小華首份 GET。
- **預期輸出**：403 ROOM_FORBIDDEN 且回應無 messages。
- **必須不變**：原兩則訊息的資料、順序及長度。
- **預期 Red**：房外讀得到成功，房間權限檢查失效。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-47 房外不能寫該房訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外寫得到成功。
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：小美持房碼 C、非會員 E 發 `{"operationId": "U22", "messageText": "外人"}`。
- **觀測通道**：小美回應；小華首份 GET。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：原兩則訊息的資料、順序及長度。
- **預期 Red**：房外寫得到成功，房間權限檢查失效。
- **需求依據**：FR-013、SC-005、US3-2、FR-016

#### BE-48 拒絕純空白

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白被存入。
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：小明以 A 送 `{"operationId": "U22", "messageText": "  "}`。
- **觀測通道**：回應和小華首份 GET。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：兩則原訊息依序及數量保持。
- **預期 Red**：純空白被存入，清單多一列。
- **需求依據**：FR-013、US3-2

#### BE-49 拒絕超過 100 碼位

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止第 101 個碼位被接受。
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：小明以 A 送 `{"operationId": "U22", "messageText": "🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡🟡"}`。
- **觀測通道**：回應和小華首份 GET。
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：兩則原訊息依序及數量保持。
- **預期 Red**：第 101 個碼位被接受，清單多一列。
- **需求依據**：FR-013、US3-2

#### BE-50 100 碼位內原樣保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止受 UTF-16 字元數誤算。
- **前置條件**：Fixture「已有兩則訊息」
- **輸入**：各用獨立房，以小明 A、U22 分別傳送一個「🟡」、99 個「🟡」、100 個「🟡」。
- **觀測通道**：POST 回應與小華首份 GET。
- **預期輸出**：皆 200，序號 3 的原字串恰為該組輸入。
- **必須不變**：前兩則內容與順序。
- **預期 Red**：受 UTF-16 字元數誤算，100 碼位合法訊息遭拒。
- **需求依據**：FR-012、FR-013

#### BE-51 對手在線／小明發訊

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天遭拒卻未完成裁定。
- **前置條件**：Fixture「已有兩則訊息」；小明最後確認在線 t0，小華於 t+28 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小明原憑證單獨送出 `POST /api/online/rooms/{roomId}/messages` `{"operationId": "U96", "messageText": "到期測試"}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`及 `GET /api/online/rooms/{roomId}/messages`。送新請求前完成首次觀測。
- **預期輸出**：403 RECONNECT_EXPIRED，沒有新增訊息；首讀持久結果 為 timeout、勝方小華。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。由仍能讀取原房訊息的成員身分查原兩則，確認完整陣列相同。倘該房兩席均到期且 GET 拒絕，訊息列數無唯讀證據，僅保留 POST 拒絕及棋局斷言。
- **預期 Red**：到期聊天遭拒卻未完成裁定，首次保存結果 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-52 仍在等待／小明發訊

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天替小明更新時間或新增一則訊息。
- **前置條件**：Fixture「已有兩則訊息」；小明最後確認在線 t0，小華於 t+10 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小明原憑證單獨送出 `POST /api/online/rooms/{roomId}/messages` `{"operationId": "U96", "messageText": "到期測試"}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`及 `GET /api/online/rooms/{roomId}/messages`。送新請求前完成首次觀測。
- **預期輸出**：403 RECONNECT_EXPIRED，沒有新增訊息；首讀持久結果 為 in_progress、無勝方。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。由仍能讀取原房訊息的成員身分查原兩則，確認完整陣列相同。倘該房兩席均到期且 GET 拒絕，訊息列數無唯讀證據，僅保留 POST 拒絕及棋局斷言。
- **預期 Red**：到期聊天替小明更新時間或新增一則訊息，首讀可辨識。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-53 雙方到期／小明發訊

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天遭拒但尚未寫入作廢。
- **前置條件**：Fixture「已有兩則訊息」；兩席最後確認在線均為 t0。停兩頁輪詢。
- **輸入**：t+30 由小明原憑證單獨送出 `POST /api/online/rooms/{roomId}/messages` `{"operationId": "U96", "messageText": "到期測試"}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`及 `GET /api/online/rooms/{roomId}/messages`。送新請求前完成首次觀測。
- **預期輸出**：403 RECONNECT_EXPIRED，沒有新增訊息；首讀持久結果 為 void、無勝方。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。由仍能讀取原房訊息的成員身分查原兩則，確認完整陣列相同。倘該房兩席均到期且 GET 拒絕，訊息列數無唯讀證據，僅保留 POST 拒絕及棋局斷言。
- **預期 Red**：到期聊天遭拒但尚未寫入作廢，仍讀到 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-54 對手在線／小華發訊

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止收下訊息但缺少期限裁定。
- **前置條件**：Fixture「已有兩則訊息」；小明最後確認在線 t0，小華於 t+28 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小華原憑證單獨送出 `POST /api/online/rooms/{roomId}/messages` `{"operationId": "U96", "messageText": "到期測試"}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`及 `GET /api/online/rooms/{roomId}/messages`。送新請求前完成首次觀測。
- **預期輸出**：200，序號 3 的新訊息為小華「到期測試」；首讀持久結果 為 timeout、勝方小華。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。只由仍具資格的小華 GET，原兩則在相同索引，新訊息為唯一新增一列。
- **預期 Red**：收下訊息但缺少期限裁定，首讀仍是 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-55 仍在等待／小華發訊

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止用聊天做返回。
- **前置條件**：Fixture「已有兩則訊息」；小明最後確認在線 t0，小華於 t+10 以原身分同步。停兩頁輪詢。
- **輸入**：t+30 由小華原憑證單獨送出 `POST /api/online/rooms/{roomId}/messages` `{"operationId": "U96", "messageText": "到期測試"}`。
- **觀測通道**：HTTP 回應；返回後第一筆 `OnlineRoomStore.savedGame(R)`，隨後 `OnlineRoomStore.moves(G)`、`OnlineRoomStore.members(R)`及 `GET /api/online/rooms/{roomId}/messages`。送新請求前完成首次觀測。
- **預期輸出**：200，序號 3 的新訊息為小華「到期測試」；首讀持久結果 為 in_progress、無勝方。
- **必須不變**：原欄 1 底格、手數 1、房間和棋局識別維持；兩原玩家的最後確認時間保持。只由仍具資格的小華 GET，原兩則在相同索引，新訊息為唯一新增一列。
- **預期 Red**：用聊天做返回，保存結果提早裁小華勝。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-56 跨故事確認資料重啟還原

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟後只保住盤面。
- **前置條件**：Fixture「已有兩則訊息」；原輪次續下 2、1、2、1、2、1，取得小明連四終局。停 HTTP 並在 t+6 以同 MySQL 重啟。
- **輸入**：小明以原 A 同步原 R，小華以 B 同步並 GET messages。
- **觀測通道**：兩份同步快照、GET 清單及第一份 P.savedGame。
- **預期輸出**：恢復原房碼、席位、棋局、7 手、棋步與勝方小明，訊息依序小明「先手」、小華「收到」。
- **必須不變**：原棋局、已確認結果、已發布訊息的內容、順序及原會員 ID。
- **預期 Red**：重啟後只保住盤面，原兩則訊息遺失或順序翻轉。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### FE-08 雙頁聊天與重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／房間聊天室、原頁重整
- **意圖**：防止房內原席重整後遺失訊息順序。
- **前置條件**：Fixture「一手對局」；環境「瀏覽器」的兩個原頁。
- **輸入**：
  1. 小明輸入「先手」並傳送；小華看見後輸入「收到」並傳送。
  2. 原小明頁重整；小美用獨立頁只持房碼 C 嘗試查看原房訊息。
- **觀測通道**：三頁聊天清單、發訊者與棋盤，第三頁的房外限制。
- **預期輸出**：
  1. 兩原頁依序看見小明「先手」和小華「收到」。
  2. 原小明頁仍有同列表和原席，第三頁該房訊息 0 則。
- **必須不變**：兩原頁第 1 手及小華行棋。
- **預期 Red**：重整後清單反序，或房外頁看到私有訊息。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-09 含標記訊息以文字節點呈現

- **類型**：TDD Slice
- **介面／seam**：F4／房間聊天室
- **意圖**：防止標記變成排版。
- **前置條件**：Fixture「已有兩則訊息」；環境「瀏覽器」。
- **輸入**：小明輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華聊天清單渲染文字與該則的可見元素。
- **預期輸出**：顯示原字串 `<b>將軍</b>`，該筆訊息沒有由內容產生的 b 元素。
- **必須不變**：原訊息清單前兩筆和原棋步。
- **預期 Red**：標記變成排版，只看得到粗體「將軍」。
- **需求依據**：FR-012、FR-014、US3-3

#### FE-10 聊天驗證顯示具體原因

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室輸入區與清單
- **意圖**：防止空白或超長請求雖被拒絕。
- **前置條件**：Fixture「已有兩則訊息」；環境「瀏覽器」。
- **輸入**：各用獨立房，輸入兩個空格，或輸入 101 個「好」，點傳送。
- **觀測通道**：聊天輸入區提示、原草稿、雙頁清單。
- **預期輸出**：依序分支顯示「請輸入訊息」及「訊息最多 100 字」。
- **必須不變**：原草稿及雙頁兩則已確認訊息。
- **預期 Red**：空白或超長請求雖被拒絕，畫面沒有顯示對應原因。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 落子成功確認後 2 秒內對手看到新棋及新回合 | Acceptance Journey 直接斷言 | FE-01 | 本機雙前景頁，規格為每手單一上界，無統計要求。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-03、BE-03、BE-09、FE-03 |
| FR-003 | US1 | DB-05、BE-06、FE-01 |
| FR-004 | US1 | BE-07、BE-10、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-06、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、FE-01、DB-10、DB-11、DB-12、BE-25、BE-27、BE-28、BE-29、BE-36、DB-19、DB-20 |
| FR-006 | US1 | BE-19、BE-20、BE-21、BE-22、BE-23、FE-01 |
| FR-007 | US1 | BE-08、BE-09、FE-03 |
| FR-008 | US2 | DB-07、BE-24、BE-38、BE-39、BE-42、FE-07、DB-21、DB-22 |
| FR-009 | US2 | DB-08、BE-25、BE-37、FE-06 |
| FR-010 | US2、US3 | DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、FE-06、BE-43、BE-45、BE-51、BE-52、BE-53、BE-54、BE-55、DB-19、DB-20、DB-21、DB-22、DB-23、DB-24 |
| FR-011 | US1、US2、US3 | BE-07、DB-08、BE-26、BE-41、FE-06、BE-56、FE-08、DB-23、DB-24 |
| FR-012 | US3 | BE-43、BE-44、BE-45、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、BE-56、FE-08、FE-09 |
| FR-013 | US3 | BE-46、BE-47、BE-48、BE-49、BE-50、FE-08、FE-10 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-05、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-24、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-42、FE-06、BE-43、BE-51、BE-52、BE-53、BE-54、BE-55、BE-56、FE-08、DB-19、DB-20、DB-21、DB-22、DB-23、DB-24 |
| FR-016 | US1、US2、US3 | DB-02、DB-03、DB-04、DB-05、DB-06、BE-01、BE-02、BE-04、BE-05、BE-06、BE-07、BE-08、BE-10、BE-11、BE-17、BE-18、DB-09、BE-24、BE-38、BE-42、BE-44、BE-45、BE-47 |
| FR-017 | US1 | FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-06、BE-10、BE-11 |
| SC-004 | US2、US3 | DB-08、BE-26、FE-06、BE-56、FE-08 |
| SC-005 | US3 | BE-43、BE-46、BE-47、FE-08 |

- FR-016、SC-003 的精確收據及並行交易由後端測試驗，瀏覽器 Journey 保護可見去重。
- FR-017、FR-018、NFR-001、SC-001、SC-002 由前端畫面驗，後端無模式入口、畫面或可見延遲。
- FR-015 的跨故事整合由 US3 的重啟案例涵蓋，US1 與 US2 驗對應持久狀態。規格各 US 的編號情境由案例的需求依據索引。

## 風險與未涵蓋

- HTTP 整合的排程啟動、實際 Clock 採用、交易與接線仍待實作查證。HTTP 測試保留授權、傳輸和首次持久讀取。在同樣資料及角色上，直接 Store 可分離定時評估與命令，但方法宣告不證明業務交易已實作。
- 發訊沒有已宣告可單獨執行的 Service 或 Store 邊界。公開 GET 及 Store SELECT 不改寫結果，HTTP 容器的評估可先行；未證明是哪個交易保存逾時裁定。
- 完整斷言覆蓋既有模式入口、合法落子與基本輪替。既有人機策略與細部規則缺可執行來源，只能依 FR-017 和 ui/plan.md §4 測可見行為。
- 需在真 MySQL 與 HTTP 初始化後驗證交易故障控制。當前無已知公開注入點可以精確令房間業務寫入中途失敗，不能斷言每個 TDD 案例都覆蓋任意中斷點。

### 反向檢查與公開邊界判定

| 反例及案例 | 選用的首讀與控制 | 其他候選與證據限制 |
| --- | --- | --- |
| 建房重播、末席、跨房鍵及準備（DB-01–DB-05、BE-01–BE-09） | 按操作集合等候全部回應，首讀 members、savedGame，再作補位或重播。檢查原身分、收據及提交資料。若競爭者錯存一席或另一局，首讀 B/D 組即失敗。 | UI、HTTP、Service 能走正式流程但會帶同步與排程；保留 HTTP 的實際身分與錯誤。Store.registerRoom/joinRoom/ready 保有原操作者鍵與交易輸入。createRoom、addMember、createGame 缺收據及完整業務資格。 |
| 同手錯存、非法手仍寫棋、終局錯判（DB-06、BE-10–BE-23） | 對指定請求集合做首讀 moves、savedGame。凍結未到期業務時鐘，送下一手前即觀測。錯誤回應若表面仍拒絕但保存了棋步，首次棋步比較也失敗。 | UI 與 HTTP 驗整合；Service 有原授權但可混入 context 排程。Store.play 用相同 H、G、手數及 U，具完整命令參數；addMove 無角色與完整交易；OnlineRoom.play/finish 無外部授權、提交與收據。 |
| 舊畫面先錯後被新輪詢修正（FE-02） | 等第 2 手可見後釋放舊快照，第一個 DOM 讀取在下一次輪詢前；若畫面短暫回退，直接失敗。 | HTTP sync 與 Store 同步不能判斷 DOM 是否丟棄陳舊資料。頁面控制能力依前端協調設計，待 F2 測試入口建立。 |
| 暫停第一次被漏掉（BE-25、FE-06）及期限內主動認輸後補裁（DB-07、BE-24、FE-07） | 暫停由目標 sync 自己回應，落子由相同角色緊接提交；4.999999、5、5.000001 分房。認輸的 Store 呼叫無 context，返回後先讀保存結果，測試中的時計在兩人具有效資格內。 | 頁面提示驗可見性；HTTP/Service 保留原整合但可能先被定時評估設為 paused。Store.assessRooms 能造成暫停或逾時，不能代離開寫 resignation；OnlineRoom.resign 只見記憶體。 |
| 目標落子、離開、同步在到期時漏判，事後由排程補寫（DB-10–DB-24、BE-27–BE-41） | Store.play/leave/sync 使用原 H、房及命令的原業務輸入，單獨建 Store 連隔離 MySQL，建立最後在線時間後只走目標操作，返回後先 savedGame、再 moves/members。到期者落子刻意保留到期前的當前輪次，避免用錯輪次掩蓋期限。每案以首次讀值驗 timeout、等待、void、應保持棋步及在線時間。 | UI、HTTP、Service 各有原角色但沒有查證可關閉 online 排程的環境。Store.assessRooms 是另一寫入者，只在 DB-09 單獨驗排程的業務入口。G.evaluate/expired、G.play/resign/checkIn 缺提交和授權；P.savedGame 等唯讀取證。HTTP 案例保留實際握手、欄位、403/409/200 規則，僅將歸因限定到 Store 切片。 |
| 仍有資格者用非同步操作被誤視為返回（DB-19–DB-24、BE-36–BE-41、BE-54–BE-55） | 保留「仍在線」及「暫離但可返回」的兩個分支。後者須讓同一位未到期原成員分別送落子、離開、同步或聊天，按結果與原最後在線即時比較。同步分支可明確改變裁定，正好區分聊天、落子不能代替返回。 | 頁面一般須先同步才恢復操作，因此直接 HTTP 使用原憑證能維持原情境。Store.play/leave/sync 可隔離前三者；讀 messages 與 P.members 是觀測，P.assessRooms 不可代替原身分返回。 |
| 恢復或後到命令掩蓋了早前錯存（BE-26、BE-42、BE-56） | 恢復驗同庫原身分、原棋步與訊息，首讀前不先重送可修正結果的命令。終局之後的重送保留原收據並查現存結果，重送與新命令各自讀取。 | HTTP 重啟證明持久恢復與身分接線。重啟同時啟動排程的能力無法顯示較早操作的寫入者，使用 DB-09–DB-24 作獨立證據。 |
| 聊天成功或拒絕後由別人完成逾時、誤續期、或內容被新列表覆蓋（BE-43–BE-55、FE-08–FE-10） | 用無業務寫入的 GET／members／savedGame 首讀。停止兩頁輪詢；比對到期、仍有資格、暫離與雙到期時的收據、內容、棋步與最後在線。含標記在接收頁檢查字串以及元素。 | B4 的 POST 是已知執行入口，已查資料沒有等價 Service/Store 聊天命令；單獨 P.assessRooms 不含發訊權限或交易。HTTP 的 online 排程可能先保存 timeout/void，缺獨立排程控制、寫入者與先後證據。雙席到期後若無授權 GET，只有拒絕回應可以觀察聊天拒絕。 |
| 可見資料正確但 UI 未達規格（FE-01、FE-03–FE-05） | 實際雙頁驗各回合顯示、單調時計、原模式和線上樣式。 | API 與 Store 都無可見狀態和 DOM 渲染。 |
