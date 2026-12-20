# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md` 及研究連結的參考宣告與摘錄。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單依規格排除。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立席位、開局及行棋，供其他故事建立棋局 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 依既有入房及落子建立有一手的棋局 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 依既有共同棋局及原身分續局驗證訊息順序與回房復原 |

- 依前置能力排序，各案例重新建立測試資料。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3.3 O1/O5、§4–5 | US1 | 前端測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §3.3 O2、§3.4、§4–5 | US1 | 前端測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3.3 O3、§4–5 | US2、US3 | 前端測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3.3 O4、§4–5 | US3 | 前端測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom、joinRoom、markReady | US1、US2、US3 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove、GameSnapshot | US1、US2、US3 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI info.description、syncRoom、leaveRoom | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 / Spring Boot Test，直接公開 Store、真 MySQL 8.4、HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端測試 | F1、F2、F3、F4 | Playwright Chromium、Vite、真後端雙頁驗收。Node test runner 補驗狀態 | `npm --prefix connect-four/frontend run test:e2e`。狀態測試用 `npm --prefix connect-four/frontend test` |

UI 指 `ui/plan.md`。OpenAPI 指 `contracts/openapi.yaml`。DBML 指 `data/data-model.dbml`。命令取自 `research.md` §4。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`members`、`createGame`、`addMove`、`moves`、`savedGame` | D1、D2、D3 | 跨連線讀回席位、棋步、裁定和最後在線時間的錯誤 | HTTP 授權、回應及前端 |
| `OnlineRoomStore.play`、`sync`、`leave`、`assessRooms` | D2、D3 | 以原成員、同一棋局與時鐘操作，檢查獨立交易後可讀到的結果 | Bearer 解析、HTTP 映射、排程接線 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | 建房、席位競爭、重送與開局 | 畫面操作及樣式 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | 認證、回合、重力、勝負、拒絕和重播 | 前端晚到快照、背景裁定歸因 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | 原憑證及復原、主動離開、時限與結果 | 輪詢之外由定時器獨立提交的證據 |
| `GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages` | B4、D4 | 存入與排序、權限隔離、重試、字數和明文還原 | DOM 是否把文字解析為標記 |

**時序與可重現性（research.md §2–4、OpenAPI info.description 與各操作說明）**

| 情境 | 可執行的候選與選擇 | 首讀與排除理由 |
| --- | --- | --- |
| 合法玩家落子遇到逾期。到期者本來輪到，或仍在線的對手本來輪到；兩者分別計算 | HTTP moves 與 Service.play 均帶原認證及棋局。HTTP 保留實際傳輸、授權和錯誤回應。Service.play 建構及獨立接線未證實。採 Store.play 用同席位 tokenHash、真連線及當前手數辨識交易。比較雙亡、對手在線、另一方暫離等前提 | `savedGame`、`moves`、`members` 是 SELECT。前端按欄後還會輪詢，會掩蓋落子漏寫；HTTP context 可能由定時器寫入。Store.addMove 只做存取；領域 play/evaluate 只證得領域結果。sync、leave、發訊、assessRooms 另能推進裁定，首讀前均停用 |
| 已到期席位與在線席位各自離開。雙方都未到期時離開仍應判認輸 | HTTP leave 和 Service.leave 皆以同一席位身分執行。採 Store.leave 隔離，原席位及交易輸入對照參考宣告。保留 HTTP 驗證拒絕、認輸和到期優先 | `savedGame` 首讀。領域 resign/finish 無授權和交易。assessRooms 只有定時裁定，不能替代離開。sync、落子和發訊都可能先補寫裁定，因此禁作首讀 |
| 已到期者再次 sync、另一方在線、另一方尚可續局、另一方先後返回與到期 | HTTP sync、Service.sync、Store.sync 都表示以原成員身分回來。採 Store.sync 設定精確時點並以真交易首讀。保留 HTTP 及雙頁的原憑證和接線驗證 | 以 `members` 查原席位的時間、`savedGame` 查結果。領域 checkIn/evaluate 只比較純規則。再次 sync、背景評估、其他成員的命令可能遮蓋漏寫 |
| 無成員請求時按期限裁定 | 排程參考固定延遲 1 秒並呼叫 Service.assessRooms，公開服務呼叫能力未證實。採公開 Store.assessRooms 執行同一無成員評估，讓呼叫回來前的提交可由獨立讀取檢查 | `savedGame`、`members` 首讀；領域 evaluate 沒有提交。HTTP sync 由成員發起且可能續期，不能代替無人定時評估。Store 案例覆蓋評估交易，Spring 排程喚起另有驗證缺口 |
| 合法或過期者發訊遇上到期 | 合約只有 HTTP sendMessage 是有據的公開發訊路徑。參考未提供獨立 Service／Store 發訊宣告。保留 HTTP，需證實 HTTP 測試執行緒是在其他寫入者前唯一完成裁定者才能聲稱歸因 | `GET /api/online/rooms/{roomId}/messages` 可讀訊息且不續期或改棋局，`savedGame` 首讀裁定。POST sync、leave、moves、assessRooms 都能另寫裁定，但不執行發訊。背景排程未隔離時只驗回應與已保存結果，不能證明發訊本身提交了裁定 |
| 上述結果已裁定後 | 保留後續精確時鐘下的 Store 評估、原人返回和 HTTP 再操作，逐一檢查終局不覆蓋 | 第一筆裁定先用唯讀 seam 保存比較基線。已終局畫面只是呈現，不能判定哪一個操作先提交 |

### 前端測試

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 首頁模式選單、以暱稱建房與房碼加入、準備／離開 | F1 | 正確進房、等候、各模式入口及回饋 | 真資料庫唯一席位約束 |
| 欄按鈕、回合、棋盤、終局和可見狀態 | F2 | 不合法欄控制、晚到回應、配色和同步時間 | Store 交易的寫入者 |
| 原頁重整、離房確認及等待重連 | F3 | 原座位續接、暫停及結果呈現 | 後端命令與背景排程的因果 |
| 房內聊天清單、文字欄、傳送操作 | F4 | 雙方顯示、順序、標記當純文字、訪客無內容 | 寫入與收據交易的歸因 |

所有設計介面需待各自首個案例完成後使用。參考只確認公開簽名與讀取摘錄，實際接線及命令行為待實作驗證。

## 測試資料與環境

### 環境

- **資料庫**：測試使用隔離的 MySQL 8.4 `connect_four_test`，各案前重建空資料庫並遷移；同一案的 HTTP 重啟沿用原資料庫。直接 Store 案不啟動 HTTP／Spring 定時排程，同一房無其他來源或例行輪詢寫入。能力依 `research.md` §3–4 的連線與測試環境參考。
- **時間**：基準 T0 為 UTC 2026-12-13T00:00:00Z。未標增加時間時維持 T0。逐步時間案例只在指定時點前進，精度至微秒。時鐘停止前進無法停掉 HTTP 排程。HTTP 期限案例在送出前先由唯讀 seam 確認棋局尚未裁定；回應後立即唯讀，不先同步。如無可驗證的排程隔離或交易寫入來源，HTTP 只證明呈現與保存，Store 案證明命令歸因。
- **原身分**：小明、小華、小美各自先生成合約規定的不同高熵 Bearer；保存至同頁重整。Store 案使用對應原憑證雜湊。各新操作使用不同測試 UUID，照各案明示重送時才保留 ID、操作者、目標與內容。
- **先手**：控制為小明先手，反向抽籤分支另控制為小華。雙頁驗收使用隔離 Chromium 情境、測試服務 8194／5194。NFR 案用正常走時，兩頁保持前景並連線，無額外網路延遲。
- **操作值**：範例 JSON 中 ROOM、GAME、CODE 及 MEMBER 分別取自建房、開局、建房及本人入房回應。每案操作 ID `U1`、`U2` 等是輸入別名，第 n 個值為 UUID `00000000-0000-4000-8000-0000000000NN`，NN 用 n 的兩位十進位；超過 99 次時使用再高一位。參數 `requestHash` 對應當次明示輸入的標準化摘要，重送沿用。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 單席 Store 房 | T0，小明紅席，手動指定識別 S1/R1 與房碼 STORE1 | `createRoom(R1, "STORE1", S1, "小明", 小明憑證雜湊, T0)`。R1、S1、S2 分別為環境 U90 至 U92 | US1 DB-01 之後 |
| Store 空棋局 | T0，R1 上小明紅席先手、小華黃席；棋局 G1 取自第二次 ready 回應 | 「單席 Store 房」以 `addMember(R1, S2, "小華", yellow, 小華憑證雜湊, T0)` 入席，雙方在 T0 呼叫 `ready(R1, 本人憑證雜湊, U1 或 U2, 該請求摘要, T0, 小明先手)`；先驗證開局持久化 | US1 DB-02 之後 |
| HTTP 單席房 | T0，小明、房碼 CODE、房間 ROOM | 小明以 `POST /api/online/rooms` 送 `{"operationId":"U1","nickname":"小明"}` | US1 BE-01 之後 |
| HTTP 雙席等候 | T0，小明、小華，尚未準備 | 「HTTP 單席房」，小華在 `POST /api/online/rooms/join` 送 `{"operationId":"U2","code":"CODE","nickname":"小華"}` | US1 BE-02 之後 |
| HTTP 空棋局 | 小明先手，兩席各準備一次 | 「HTTP 雙席等候」，依序用小明／小華憑證 `POST /api/online/rooms/{roomId}/ready` 並送 `{"operationId":"U3"}`、`{"operationId":"U4"}` | US1 BE-05 之後 |
| HTTP 一手棋局 | T0，小明在第 1 欄底部落一手，小華行棋 | 「HTTP 空棋局」，小明以 `POST /api/online/rooms/{roomId}/moves` 送 `{"operationId":"U5","gameId":"GAME","turnNumber":1,"columnNumber":1}` | US1 BE-06 之後 |
| Store 一手棋局 | T0，小明在第 1 欄底部落一手，小華行棋 | 「Store 空棋局」，小明執行 `play(R1, 小明憑證雜湊, U3, 該請求摘要, G1, 1, 1, T0)` | US1 DB-03 之後 |
| 原頁一手 | 小明、小華各一前景頁，小明走第 1 欄 | 首頁「線上雙人」，用「小明」建房，另一頁用「小華」及畫面房碼加入。兩方點「準備」，小明按第 1 欄 | US1 FE-01 之後 |
| HTTP 過期棋局 | T0 小明最後在線，T+26s 小華更新，T+30s 小明到期。相反角色由空局不落子，更新小華後仍輪到小明 | 「HTTP 一手棋局」或「HTTP 空棋局」；不讓小明再報到。T+26s 由小華 `POST /api/online/rooms/{roomId}/sync`，再前進至 T+30s。本案首次續期或裁定請求在輸入列出 | US2 BE-20 之後 |
| 發訊後一手棋局 | 小明已有訊息「你好」，棋局第 1 欄一手 | 「HTTP 一手棋局」，小明在 `POST /api/online/rooms/{roomId}/messages` 送 `{"operationId":"U6","messageText":"你好"}` | US3 BE-27 之後 |

**驗算**：T0+4.999999s 尚在線，T0+5s 暫離，T0+29.999999s 尚有續局資格，T0+30s 到期；T+26s 到 T+30s 只過 4s。第 1 欄第一手是列 1，雙方棋子以實際分配的紅黃席位比對。勝負樣本依重力逐手重播。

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

- 「等於」、「為」和 `欄位=值` 比較明示值；「原值」比較輸入前保存的觀察；清單含「按序」時比順序、筆數及每項標示欄位。
- 「恰好」表示完整集合或筆數；「沒有」表示可見回應、畫面或可搜索內容中不存在。棋盤比較 42 格；「不變」涵蓋明示欄位。
- 「2 秒內」以落子成功確認至對手同時呈現該手與新回合的單調經過時間為準，含 2.000 秒。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證

#### DB-01 保存第一個房內席位

- **類型**：TDD Slice
- **介面／seam**：D1／`createRoom`、`members`
- **意圖**：防止建房交易遺失有效席位
- **前置條件**：環境「資料庫」「時間」「原身分」
- **輸入**：`createRoom(R1, "STORE1", S1, "小明", 小明憑證雜湊, T0)`（R1、S1 為環境 U90、U91）
- **觀測通道**：立即以獨立連線讀 `members`，首讀前無其他命令
- **預期輸出**：恰好一席小明，id=S1，未準備，lastSeenAt=T0
- **必須不變**：無，輸入前無房間
- **預期 Red**：members 空清單
- **需求依據**：FR-015

#### DB-02 開局可跨連線讀回

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`addMember`、`ready`、`savedGame`
- **意圖**：防止雙方準備後遺失已確認棋局
- **前置條件**：Fixture「單席 Store 房」
- **輸入**：`addMember(R1, S2, "小華", yellow, 小華憑證雜湊, T0)`（S2 為 U92）；小明、小華依序 `ready(R1, 本人憑證雜湊, U1 或 U2, 該請求摘要, T0, 小明先手)`。由第二次回傳讀 G1，後續 Store Fixture 用此值
- **觀測通道**：立即以獨立連線讀 `savedGame`，首讀前無同步、排程或其他命令
- **預期輸出**：讀回 G1、先手 S1、空棋步，result=in_progress
- **必須不變**：小明席位仍有效，另由 members 讀取
- **預期 Red**：savedGame 為空
- **需求依據**：FR-003、FR-015

#### DB-03 已確認棋步可跨連線讀回

- **類型**：TDD Slice
- **介面／seam**：D2／`play`、`moves`
- **意圖**：防止回應已落子但棋步沒有保存
- **前置條件**：Fixture「Store 空棋局」
- **輸入**：小明 `play(R1, 小明憑證雜湊, U3, 該請求摘要, G1, 1, 1, T0)`
- **觀測通道**：獨立連線 `moves(G1)`、`savedGame(R1)`
- **預期輸出**：按序恰好一手 turn=1、column=1
- **必須不變**：G1、先手及 in_progress 維持原值
- **預期 Red**：棋步清單空
- **需求依據**：FR-005、FR-015

#### BE-01 暱稱建房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房沒有可分享的房碼
- **前置條件**：環境「資料庫」「原身分」
- **輸入**：小明送 `{"operationId":"U1","nickname":"小明"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：201、room.code 為非空，room.status=waiting，members 恰好小明、youMemberId 對應小明
- **必須不變**：無，輸入前無房
- **預期 Red**：201 但 room.code 空
- **需求依據**：FR-001、US1-1

#### BE-02 用房碼加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止房碼加入錯房
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小華送 `{"operationId":"U2","code":"CODE","nickname":"小華"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：201、room.id=ROOM，兩席為小明、小華且 id 不同，youMemberId 是小華
- **必須不變**：小明原席及原房碼
- **預期 Red**：201 卻回另一房的 id
- **需求依據**：FR-001、US1-1

#### BE-03 競爭最後空位

- **類型**：TDD Slice
- **介面／seam**：B1、D1／加入與 members
- **意圖**：防止兩個不同玩家佔用最後一席
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小華與小美各以自己的 Bearer 同時送 `{"operationId":"U2","code":"CODE","nickname":"小華"}` 與 `{"operationId":"U3","code":"CODE","nickname":"小美"}`
- **觀測通道**：兩個 HTTP 回應及 members 首讀
- **預期輸出**：恰好一個 201 和一個 409 ROOM_FULL；members 恰好小明與成功者
- **必須不變**：小明原席保留
- **預期 Red**：兩個 201 或 members 有第三人
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 重送加入仍是原操作

- **類型**：TDD Slice
- **介面／seam**：B1、D1／加入與 members
- **意圖**：防止回應遺失後重送另分配成員
- **前置條件**：Fixture「HTTP 雙席等候」
- **輸入**：小華重送 `{"operationId":"U2","code":"CODE","nickname":"小華"}`
- **觀測通道**：HTTP 回應及唯讀 members
- **預期輸出**：201，receipt 完整等於首次結果
- **必須不變**：兩席與其識別
- **預期 Red**：重送另得不同 memberId
- **需求依據**：FR-016

#### BE-05 準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止重複準備另建棋局
- **前置條件**：Fixture「HTTP 雙席等候」，每組各固定一次抽籤結果
- **輸入**：小明準備 U3，小華準備 U4，再原樣重送 U4；另一組把先手控制為小華
- **觀測通道**：三次 HTTP 回應與 savedGame
- **預期輸出**：第一人準備時 game=null 且只有本人 ready；第二人後 42 格空、moveCount=0、firstMemberId 與 currentMemberId 是控制的席。重送對應同 G 且 receipt 相同
- **必須不變**：開局後再重送時棋局 id、先手及空盤保持
- **預期 Red**：重送產生另一 game.id
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 合法落子遵循重力並換手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法棋子沒有落入最低空格
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小明送 `{"operationId":"U10","gameId":"GAME","turnNumber":1,"columnNumber":1}`；小華送 `{"operationId":"U11","gameId":"GAME","turnNumber":2,"columnNumber":1}`
- **觀測通道**：各 HTTP 成功回應
- **預期輸出**：200，第一手 rowNumber=1，第二手 rowNumber=2，兩格分屬兩人；moveCount 依序 1、2，回合依序小華、小明
- **必須不變**：棋局 id、未被選中的格仍空、第一手在第二手後仍在原位置
- **預期 Red**：第二手落在列 3
- **需求依據**：FR-004、FR-005、US1-4

#### BE-07 拒絕錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止非法落子改動棋步
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小華送 `{"operationId":"U10","gameId":"GAME","turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 回應、獨立連線 savedGame 首讀
- **預期輸出**：409 WRONG_TURN
- **必須不變**：棋步列表與棋局結果不變
- **預期 Red**：即使回錯誤，savedGame 多出一手
- **需求依據**：FR-005、US1-5

#### BE-08 拒絕過時手數

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止非法落子改動棋步
- **前置條件**：Fixture「HTTP 一手棋局」
- **輸入**：小華送 `{"operationId":"U10","gameId":"GAME","turnNumber":1,"columnNumber":2}`
- **觀測通道**：HTTP 回應、獨立連線 savedGame 首讀
- **預期輸出**：409 STALE_TURN
- **必須不變**：棋步列表與棋局結果不變
- **預期 Red**：即使回錯誤，savedGame 多出一手
- **需求依據**：FR-005、US1-5

#### BE-09 拒絕越界欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止非法落子改動棋步
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小明送 `{"operationId":"U10","gameId":"GAME","turnNumber":1,"columnNumber":8}`
- **觀測通道**：HTTP 回應、獨立連線 savedGame 首讀
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：棋步列表與棋局結果不變
- **預期 Red**：即使回錯誤，savedGame 多出一手
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**：防止非法落子改動棋步
- **前置條件**：Fixture「HTTP 空棋局」。前六手依環境 U11 至 U16 在欄 3 輪流合法落子
- **輸入**：小明送 `{"operationId":"U10","gameId":"GAME","turnNumber":7,"columnNumber":3}`
- **觀測通道**：HTTP 回應、獨立連線 savedGame 首讀
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：棋步列表與棋局結果不變
- **預期 Red**：即使回錯誤，savedGame 多出一手
- **需求依據**：FR-005、US1-5

#### BE-11 橫向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局依據錯判
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：依序送 `turnNumber` 1 至 7，欄序 [1, 1, 2, 2, 3, 3, 4]；奇數小明、偶數小華，operationId 依序 U10 起，gameId=GAME
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：最後一手前皆 in_progress；最後一手 status=finished，result=connect_four，勝方=小明，currentMemberId 與 turnNumber 為 null
- **必須不變**：既有棋步完整保留
- **預期 Red**：在最後一手之後是 in_progress 或終局結果與指定值不同
- **需求依據**：FR-006、US1-6

#### BE-12 上升斜線

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局依據錯判
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：依序送 `turnNumber` 1 至 14，欄序 [1, 5, 3, 6, 5, 2, 4, 3, 4, 4, 1, 5, 6, 5]；奇數小明、偶數小華，operationId 依序 U10 起，gameId=GAME
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：最後一手前皆 in_progress；最後一手 status=finished，result=connect_four，勝方=小華，currentMemberId 與 turnNumber 為 null
- **必須不變**：既有棋步完整保留
- **預期 Red**：在最後一手之後是 in_progress 或終局結果與指定值不同
- **需求依據**：FR-006、US1-6

#### BE-13 下降斜線

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局依據錯判
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：依序送 `turnNumber` 1 至 12，欄序 [4, 7, 4, 5, 4, 4, 1, 6, 4, 6, 5, 5]；奇數小明、偶數小華，operationId 依序 U10 起，gameId=GAME
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：最後一手前皆 in_progress；最後一手 status=finished，result=connect_four，勝方=小華，currentMemberId 與 turnNumber 為 null
- **必須不變**：既有棋步完整保留
- **預期 Red**：在最後一手之後是 in_progress 或終局結果與指定值不同
- **需求依據**：FR-006、US1-6

#### BE-14 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局依據錯判
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：依序送 `turnNumber` 1 至 42，欄序 [3, 4, 5, 4, 5, 2, 3, 5, 2, 1, 3, 6, 1, 2, 4, 1, 2, 3, 1, 3, 6, 7, 5, 1, 6, 4, 6, 3, 4, 7, 4, 5, 5, 2, 1, 7, 2, 6, 7, 7, 6, 7]；奇數小明、偶數小華，operationId 依序 U10 起，gameId=GAME
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：最後一手前皆 in_progress；最後一手 status=finished，result=draw，勝方=null，currentMemberId 與 turnNumber 為 null
- **必須不變**：既有棋步完整保留
- **預期 Red**：在最後一手之後是 in_progress 或終局結果與指定值不同
- **需求依據**：FR-006、US1-6

#### BE-15 最後一格同時連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局依據錯判
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：依序送 `turnNumber` 1 至 42，欄序 [6, 6, 3, 1, 5, 1, 3, 3, 5, 1, 5, 5, 3, 4, 1, 3, 2, 6, 5, 3, 1, 7, 6, 5, 2, 7, 1, 7, 7, 4, 6, 7, 2, 4, 7, 2, 4, 2, 2, 6, 4, 4]；奇數小明、偶數小華，operationId 依序 U10 起，gameId=GAME
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：最後一手前皆 in_progress；最後一手 status=finished，result=connect_four，勝方=小華，currentMemberId 與 turnNumber 為 null
- **必須不變**：既有棋步完整保留
- **預期 Red**：在最後一手之後是 in_progress 或終局結果與指定值不同
- **需求依據**：FR-006、US1-6

#### BE-16 終局後拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局後的命令改寫既有結果
- **前置條件**：Fixture「HTTP 空棋局」；欄 1、2 交替七手使小明直連四
- **輸入**：小華送 `{"operationId":"U30","gameId":"GAME","turnNumber":8,"columnNumber":2}`
- **觀測通道**：HTTP 與 savedGame
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：7 手、connect_four 及小明勝方均不變
- **預期 Red**：結果改寫或增加第 8 手
- **需求依據**：FR-005、FR-006、US1-5

#### BE-17 同一手同時提交只承認一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止同操作重送增加第二顆棋
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：小明同時送兩個相同的 `{"operationId":"U10","gameId":"GAME","turnNumber":1,"columnNumber":1}`
- **觀測通道**：兩個 HTTP 回應、savedGame 首讀
- **預期輸出**：兩份 200 收據相同，棋步恰好一手，最新確認的回合只變成小華
- **必須不變**：棋局 id 及先手保持
- **預期 Red**：savedGame 兩手，或兩份收據的 move 不同
- **需求依據**：FR-016、SC-003

#### BE-18 等待房讓出席位會清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止候補加入時沿用留下者已準備狀態
- **前置條件**：Fixture「HTTP 雙席等候」；小明先以 U3 準備
- **輸入**：小華離開用 U10，小美用 U11 和 CODE 加入；重送小華原離開 U10
- **觀測通道**：HTTP 回應及 members
- **預期輸出**：離開和重送 200，receipt 相同且重送 room=null；小美 201，小明、小美的 ready 都是 false
- **必須不變**：小明身分與房碼同一
- **預期 Red**：補位後小明 ready 仍為 true
- **需求依據**：FR-007、FR-016、US1-7

#### BE-19 最後一人離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、加入
- **意圖**：防止房已關閉仍能被加入
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：小明離開 U10，小美持 CODE 及暱稱小美，U11 加入
- **觀測通道**：HTTP 回應
- **預期輸出**：小美收到 404 ROOM_NOT_FOUND
- **必須不變**：離開後 members 空；拒絕後仍空
- **預期 Red**：小美 201 進入原房
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-01 兩頁走完七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／建房、加入、準備、棋盤
- **意圖**：驗證此故事的 Independent Test
- **前置條件**：環境「資料庫」「先手」「原身分」
- **輸入**：
  1. 小明開首頁，選「線上雙人」，輸入小明，點「建立房間」。
  2. 小華在獨立頁輸入小華與小明頁的房碼，點「加入房間」。
  3. 小明、小華依序點「準備」。
  4. 小明按欄 1，小華按欄 2，依此交替七手。
- **觀測通道**：兩頁的房碼、席位、棋盤、回合和結果
- **預期輸出**：
  1. 小明頁顯示可分享房碼及「等待朋友加入」。
  2. 雙方房碼相同，各有正確的兩個席位。
  3. 兩頁顯示同一張空盤及同一位先手，只有現在玩家可用欄按鈕。
  4. 每手雙方顯示同樣新棋步、手數及新回合。第 7 手兩頁均顯示「小明獲勝」，盤面有七顆棋且欄按鈕停用。
- **必須不變**：加入之後兩人的頁面各保留原席位
- **預期 Red**：兩頁終局結果不一致
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 忽略晚到房間快照

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤與回合
- **意圖**：防止舊版同步到達後退回舊盤
- **前置條件**：Fixture「原頁一手」，持有上一個已從本人同步取得的同房快照
- **輸入**：先送達含第 2 手（小華欄 2）的新 revision，再釋放含第 1 手的舊 revision
- **觀測通道**：棋盤、手數、輪到誰及欄按鈕
- **預期輸出**：仍顯示 2 手、兩顆棋且輪到小明
- **必須不變**：已確認第 2 手的狀態
- **預期 Red**：畫面改回 1 手
- **需求依據**：FR-004、US1-4

#### FE-03 同機及人機入口可玩

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口上線時破壞既有玩法
- **前置條件**：環境「資料庫」；各組從首頁開始
- **輸入**：分別選「同機雙人」或「人機對戰」；同機第 1 欄、第 2 欄各落一手；人機第 4 欄落一手
- **觀測通道**：各模式盤面、回合、模式選單
- **預期輸出**：同機依序紅黃兩手；人機可完成玩家及電腦走棋，電腦走棋中停用輸入，兩者可返回模式選單
- **必須不變**：無，輸入前沒有棋盤
- **預期 Red**：選人機或同機後顯示線上入房表單
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤符合配色

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上介面套用不符規格的配色
- **前置條件**：Fixture「原頁一手」
- **輸入**：小華按第 2 欄，兩色皆出現
- **觀測通道**：兩頁棋盤、棋子及運算後樣式
- **預期輸出**：深藍背景 #0B1630，紅棋 #F76472，黃棋 #FFD15C，字體使用系統 sans-serif 堆疊
- **必須不變**：先前的第 1 手位置
- **預期 Red**：紅黃棋為同色或背景不符
- **需求依據**：FR-018、US1-8

#### FE-05 確認後兩秒內同步

- **類型**：TDD Slice
- **介面／seam**：F2、B3／兩頁棋盤
- **意圖**：防止對手超過 2 秒才看到已確認狀態
- **前置條件**：Fixture「原頁一手」；環境「先手」的 NFR 雙頁條件，真時間
- **輸入**：小華點第 2 欄；從本人確認成功至小明畫面同時出現第 2 手和新回合計時
- **觀測通道**：兩頁確認時點、棋盤與回合
- **預期輸出**：小明頁在 2 秒內顯示第 2 手與「輪到你了」
- **必須不變**：第 1 手位置與顏色維持
- **預期 Red**：2.000 秒時對手尚未看到其中一項
- **需求依據**：NFR-001、SC-002、US1-4

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-06 驗證

#### DB-04 獨立評估提交在線對手勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、savedGame
- **意圖**：防止無人請求時漏提交逾時裁定
- **前置條件**：Fixture「Store 一手棋局」；T+26s 小華 `sync(R1, 小華憑證雜湊, Clock=T+26s)`，確認 savedGame=in_progress；無 HTTP context
- **輸入**：T+30s 只呼叫 `assessRooms(Clock=T+30s)`
- **觀測通道**：立即以獨立連線讀 `savedGame`，首讀前無同步、排程或其他命令
- **預期輸出**：result=timeout，winner=小華
- **必須不變**：棋步為第 1 手欄 1
- **預期 Red**：方法返回後仍是 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 過期原席同步不續期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、members、savedGame
- **意圖**：防止逾時的原玩家同步時被重新計時
- **前置條件**：Fixture「Store 一手棋局」；小華在 T+24s 同步一次，T+30s 前首讀仍未裁定；無 HTTP context
- **輸入**：T+30s 小明 `sync(R1, 小明憑證雜湊, Clock=T+30s)`
- **觀測通道**：此次回傳及獨立連線 members、savedGame 首讀
- **預期輸出**：等待另一位仍可續局玩家，result=in_progress
- **必須不變**：小明 lastSeenAt=T0；小華 lastSeenAt=T+24s；原手數不變
- **預期 Red**：小明的 lastSeenAt 變成 T+30s
- **需求依據**：FR-010、US2-4

#### DB-06 仍有資格的對手返回提交逾時勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、savedGame
- **意圖**：防止返回成功時漏保存對手的逾時結果
- **前置條件**：Fixture「Store 一手棋局」；小華 T+24s 同步後暫離；小明在 T+30s 到期；無 HTTP context
- **輸入**：T+30s 小華 `sync(R1, 小華憑證雜湊, Clock=T+30s)`
- **觀測通道**：立即以獨立連線讀 `savedGame`，首讀前無同步、排程或其他命令
- **預期輸出**：result=timeout，winner=小華
- **必須不變**：棋局識別及原棋步不變
- **預期 Red**：小華同步返回後仍為 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 兩位原席均到期應保存作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、savedGame
- **意圖**：防止只看發起者到期而未保存雙方作廢
- **前置條件**：Fixture「Store 一手棋局」；兩人的 lastSeenAt 都是 T0；無 HTTP context
- **輸入**：T+30s 小明 `sync(R1, 小明憑證雜湊, Clock=T+30s)`
- **觀測通道**：立即以獨立連線讀 `savedGame`，首讀前無同步、排程或其他命令
- **預期輸出**：result=void，winner=null
- **必須不變**：原棋步及兩席的最後在線時間由 savedGame、members 比對原值
- **預期 Red**：讀到 in_progress 或小華獲勝
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 落子命令即使被拒仍須提交應有裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`、savedGame
- **意圖**：防止落子被拒時一併回滾應有逾時裁定
- **前置條件**：Fixture「Store 一手棋局」或「Store 空棋局」，各案小華 T+26s `sync(R1, 小華憑證雜湊, Clock=T+26s)`。確認 T+30s 命令前 savedGame=in_progress；無 HTTP context
- **輸入**：T+30s 在一手局由本來輪到的小華 `play(R1, 小華憑證雜湊, U10, 該請求摘要, G1, 2, 2, T+30s)`；另用空局由本來輪到的已到期小明 `play(R1, 小明憑證雜湊, U10, 該請求摘要, G1, 1, 2, T+30s)`，分開重置
- **觀測通道**：呼叫的拒絕訊號及獨立連線 savedGame、members 首讀
- **預期輸出**：兩次皆拒絕，且每個獨立棋局在返回後首次讀取皆為 timeout、小華勝
- **必須不變**：各案原棋步，小明 lastSeenAt 為 T0
- **預期 Red**：雖有拒絕，立即讀到 in_progress，稍後排程才可能修復
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-09 離開不得把到期勝負改成認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`、savedGame
- **意圖**：防止離開命令搶先寫入認輸並遮蓋到期裁定
- **前置條件**：Fixture「Store 一手棋局」；小華 T+26s 以自己原憑證同步；確認命令前 savedGame=in_progress；無 HTTP context
- **輸入**：T+30s 分開重置兩組，由小華（仍在線且有資格）或小明（已到期）呼叫 `leave(R1, 本人憑證雜湊, U10, 該請求摘要, Clock=T+30s)`
- **觀測通道**：離開回傳及獨立連線 savedGame、members 首讀
- **預期輸出**：兩組結果皆 timeout、小華勝。已到期小明不得以離開取得操作許可
- **必須不變**：原棋步；小明失去資格的拒絕分支仍保留他的原席操作之前 lastSeenAt=T0
- **預期 Red**：回傳後棋局仍未裁定，或結果變為 resignation
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-10 已保存終局不可再裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、savedGame
- **意圖**：防止時間再前進改寫已提交的勝方
- **前置條件**：Fixture「Store 一手棋局」；小華 T+26s 以原憑證同步，T+30s 呼叫 assessRooms 並用 savedGame 取得 timeout 小華勝作基線（DB-04）
- **輸入**：T+56s 呼叫 `assessRooms(Clock=T+56s)`
- **觀測通道**：立即以獨立連線讀 `savedGame`，首讀前無同步、排程或其他命令
- **預期輸出**：仍可讀到終局
- **必須不變**：result=timeout、winner=小華、棋步都等於首次已保存的值
- **預期 Red**：結果變成 void
- **需求依據**：FR-010、FR-016、US2-4

#### BE-20 同步首次在第五秒顯示暫停

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止暫離門檻提前或延後
- **前置條件**：Fixture「HTTP 一手棋局」，小明沒有後續同步。兩組分開重置
- **輸入**：保持小華在線：T+4s sync；兩組分別於 T+4.999999s 及 T+5.000000s 由小華帶本人憑證同步
- **觀測通道**：HTTP 回應
- **預期輸出**：兩次 200；前者 playing、小明 online；後者 paused、小明 away
- **必須不變**：已確認的第 1 手與棋局 id
- **預期 Red**：T+5s 仍 playing
- **需求依據**：FR-009、US2-2

#### BE-21 暫停拒絕在線的當前玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止對手暫離期間仍接受有效欄的落子
- **前置條件**：Fixture「HTTP 一手棋局」；T+4s 及 T+5s 只由小華同步
- **輸入**：T+5s 小華送 `{"operationId":"U10","gameId":"GAME","turnNumber":2,"columnNumber":2}`
- **觀測通道**：HTTP 回應及 savedGame 首讀
- **預期輸出**：409 GAME_PAUSED
- **必須不變**：第 1 手、in_progress 及棋局 id
- **預期 Red**：回 200 且新增第 2 手
- **需求依據**：FR-005、FR-009、US2-2

#### BE-22 主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止正常時限內離開卻沒有保存認輸
- **前置條件**：Fixture「HTTP 一手棋局」，兩人都在 T0
- **輸入**：小明送 `{"operationId":"U10"}`；另將原操作重送一次
- **觀測通道**：HTTP 回應與 savedGame 首讀
- **預期輸出**：200，result=resignation、winner=小華；重送仍回相同 receipt
- **必須不變**：原棋步，重送後終局仍一致
- **預期 Red**：結果仍為 in_progress
- **需求依據**：FR-008、FR-016、US2-1

#### BE-23 未達三十秒跨 HTTP 重啟續局

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止服務重啟遺失原席及棋盤
- **前置條件**：Fixture「HTTP 一手棋局」。小華 T+26s 同步；同一資料庫結束再啟動 HTTP，時鐘維持 T+29.999999s；小明期間不報到
- **輸入**：原分頁的小明用原 Bearer 同步
- **觀測通道**：HTTP 回應
- **預期輸出**：200，status=playing、小明 youMemberId 同原席、game.id 同一、回合小華、moveCount=1、result=in_progress
- **必須不變**：ROOM 與第 1 欄底部棋子、原先手
- **預期 Red**：返回空盤或換座位
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-24 房碼不能續接舊席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／加入及 POST /api/online/rooms/{roomId}/sync
- **意圖**：防止訪客取得原玩家席位
- **前置條件**：Fixture「HTTP 一手棋局」；小華 T+4s、T+5s 同步
- **輸入**：T+5s 小美持本人 Bearer 與 CODE 嘗試加入，並向 ROOM 同步
- **觀測通道**：兩個 HTTP 回應、members
- **預期輸出**：加入拒絕且不回小明席位；同步 403 ROOM_FORBIDDEN；沒有房內資料
- **必須不變**：原有效席與小明 lastSeenAt= T0
- **預期 Red**：小美取得小明 id 或房間快照
- **需求依據**：FR-011、FR-016、US2-3

#### BE-25 在線對手與過期當前玩家各送合法欄時拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止到期情形仍接受落子
- **前置條件**：Fixture「HTTP 一手棋局」與「HTTP 空棋局」分開建立。各案小華 T+26s 同步、再前進至 T+30s，命令前以 savedGame 讀基線；只保留命令的真認證整合
- **輸入**：一手局小華送 `{"operationId":"U10","gameId":"GAME","turnNumber":2,"columnNumber":2}`；空局小明送 `{"operationId":"U10","gameId":"GAME","turnNumber":1,"columnNumber":2}`；各案只送一次
- **觀測通道**：HTTP 回應及 savedGame 首讀，回應後不先同步
- **預期輸出**：小華 409 GAME_FINISHED；小明 403 RECONNECT_EXPIRED。兩組首次讀到 timeout、小華勝；命令歸因由 DB-08
- **必須不變**：各預 setup 的原棋步
- **預期 Red**：403 或 409 卻讀到多一手
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-26 原身分到期返回只讀已保存裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止已到期的原席藉同步恢復操作
- **前置條件**：Fixture「HTTP 一手棋局」；小華 T+26s 同步。在 T+30s 先以 savedGame、members 取基線
- **輸入**：小明原 Bearer 在 T+30s 與 T+31s 各送一次同步。兩次各先讀 savedGame、members 再考慮任何其他請求
- **觀測通道**：HTTP 回應、savedGame、members
- **預期輸出**：兩次 200 且 canAct=false，finished、timeout，小華勝。同步交易歸因由 DB-05、DB-06、DB-07 與下方限制說明
- **必須不變**：小明的 lastSeenAt=T0，第一次確定後不得改寫棋步或勝方
- **預期 Red**：第二次同步時 canAct=true 或 lastSeenAt 延長
- **需求依據**：FR-010、FR-011、FR-016、US2-4

#### FE-06 原玩家隔離再返回並看見裁定

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／畫面重連與終局
- **意圖**：驗證此故事的 Independent Test
- **前置條件**：Fixture「原頁一手」；獨立雙頁和可控時間
- **輸入**：
  1. 隔離小明頁的網路；在 T+4s 讓小華完成同步，T+5s 確認小華有新狀態。
  2. 在 T+29s 恢復小明原頁的網路並重整；此前以小華在 T+26s 的同步保持在線。
  3. 等小明這次報到完成後再隔離其頁面，記該次最後在線為 R，於 R+26s 讓小華同步，R+30s 讓小華觀看。
- **觀測通道**：兩頁等待狀態、盤面、席位、回合及終局
- **預期輸出**：
  1. 小華看到「等待重連」、保留第 1 手，欄按鈕停用。
  2. 兩頁恢復同一房、原座位、已落一手及輪到小華。
  3. 小華畫面顯示自己獲勝且對手逾時，棋盤鎖定。
- **必須不變**：已確認的一手在各步驟都保留
- **預期 Red**：原頁回來得到空盤或佔到不同座位
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-07 對手看見離開認輸

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離開及終局
- **意圖**：防止主動認輸後另一頁仍能落子
- **前置條件**：Fixture「原頁一手」
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華頁結果和欄操作
- **預期輸出**：顯示「小華獲勝。小明已認輸」，所有欄停用
- **必須不變**：已落一手的位置
- **預期 Red**：沒有認輸結果，且欄仍可用
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-08 驗證

#### BE-27 寫入後兩席皆可依序讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止已確認的訊息無法以同一順序讀回
- **前置條件**：Fixture「HTTP 一手棋局」
- **輸入**：小明送 `{"operationId":"U6","messageText":"你好"}`、小華送 `{"operationId":"U7","messageText":"輪到我"}`；各以本人 Bearer GET 訊息
- **觀測通道**：兩個 200 收據、兩個唯讀清單及 savedGame
- **預期輸出**：兩份清單恰好按序為 (1, 小明, 你好)、(2, 小華, 輪到我)，原 member id 對應兩席
- **必須不變**：棋局 id、棋步及結果相同
- **預期 Red**：小華頁的 API 只回他自己送的訊息
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-28 訪客不能讀房內內容

- **類型**：TDD Slice
- **介面／seam**：B4、D4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房外身分讀到房內訊息
- **前置條件**：Fixture「發訊後一手棋局」
- **輸入**：小美以本人 Bearer GET ROOM 訊息，另以小明 Bearer 讀回
- **觀測通道**：兩份 GET 回應
- **預期輸出**：小美 403 ROOM_FORBIDDEN，整份回應看不到「你好」、發訊者或訊息序號
- **必須不變**：小明仍讀得原訊息及序號 1
- **預期 Red**：403 含「你好」內容
- **需求依據**：FR-013、SC-005、US3-2

#### BE-29 訪客不能寫入房內

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止拒絕後仍留下房外玩家的文字
- **前置條件**：Fixture「發訊後一手棋局」
- **輸入**：小美送 `{"operationId":"U10","messageText":"外面來的"}`
- **觀測通道**：HTTP 回應及小明 GET 訊息
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：仍只有第 1 筆原訊息
- **預期 Red**：回應拒絕，清單卻多出「外面來的」
- **需求依據**：FR-013、US3-2

#### BE-30 純空白拒絕且不產生訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止純空白被當成一筆訊息
- **前置條件**：Fixture「發訊後一手棋局」
- **輸入**：小華送 `{"operationId":"U10","messageText":"  "}`
- **觀測通道**：HTTP 回應及小明 GET 訊息
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：原訊息的清單與序號
- **預期 Red**：拒絕卻增加一筆空白
- **需求依據**：FR-013、US3-2

#### BE-31 訊息長度以 Unicode 碼位計

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止碼位邊界驗證錯誤
- **前置條件**：Fixture「發訊後一手棋局」；每組重新建立
- **輸入**：小華各用 U10 送 messageText 分別是 99、100、101 個「😀」
- **觀測通道**：HTTP 回應、唯讀訊息清單
- **預期輸出**：99 或 100 都 200、序號=2、精確回傳原文字。101 回 400 MESSAGE_TOO_LONG，清單仍一筆
- **必須不變**：原第 1 筆不變
- **預期 Red**：100 碼位回 400，或 101 碼位寫成第 2 筆
- **需求依據**：FR-013、US3-2

#### BE-32 重送同一訊息不增加序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止回應遺失後重送增加一筆
- **前置條件**：Fixture「發訊後一手棋局」
- **輸入**：小明原樣重送 `{"operationId":"U6","messageText":"你好"}`
- **觀測通道**：HTTP 回應及小華同房 GET
- **預期輸出**：200，receipt.message 和原收據相同
- **必須不變**：清單恰好一筆、原序號 1
- **預期 Red**：清單在重送後多出序號 2
- **需求依據**：FR-016

#### BE-33 過期發訊不得新增內容，裁定仍需保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D2／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、savedGame
- **意圖**：防止房內聊天拒絕時遺失應保存的超時結果
- **前置條件**：Fixture「發訊後一手棋局」；小明上次在線 T0，小華 T+26s 原憑證同步。T+30s 首讀確認是否已有裁定，不執行更新；停止客戶端輪詢及其他玩家請求
- **輸入**：T+30s 小明以原 Bearer 送 `{"operationId":"U10","messageText":"逾時來訊"}`
- **觀測通道**：回應後首先以獨立 savedGame 讀終局，再用小華 GET 訊息
- **預期輸出**：403 RECONNECT_EXPIRED；當次回應後可讀 timeout、小華勝；已保存清單沒有逾時訊息。如果有證據排除排程寫入，才可驗證發訊命令本身提交裁定
- **必須不變**：已有訊息與原棋步不變
- **預期 Red**：清單加入「逾時來訊」，或回應後 savedGame 仍是 in_progress
- **需求依據**：FR-010、FR-013、FR-015、FR-016、US3-2

#### BE-34 具資格玩家發訊時提交對手超時

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D2／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages、savedGame
- **意圖**：防止接受仍在線玩家發訊卻遺失對手超時裁定
- **前置條件**：Fixture「發訊後一手棋局」；小華 T+26s 原憑證同步；小明保持離線達 T+30s。首次讀取只用 savedGame 確認基線，關閉客戶端輪詢
- **輸入**：T+30s 小華以本人 Bearer 送 `{"operationId":"U10","messageText":"你好，稍後再玩"}`
- **觀測通道**：回應後立即 savedGame，再用小華 GET 訊息
- **預期輸出**：200，清單第 2 筆是小華的原文字。savedGame 顯示 timeout、小華勝。若無排程隔離證據，只判定回應與當下持久化結果
- **必須不變**：原第 1 筆、原棋步一直保留
- **預期 Red**：200 及第 2 筆已送，首讀卻仍 in_progress
- **需求依據**：FR-010、FR-012、FR-015、US3-1

#### BE-35 重啟續回已保存棋步、終局和訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／POST /api/online/rooms/{roomId}/sync、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止重啟後只復原部分既有結果
- **前置條件**：Fixture「HTTP 空棋局」；小明、小華各依 U10、U11 傳「你好」「輪到我」；按欄 1、2 交替 7 手以 U20 至 U26 令小明直連四。關閉 HTTP context，沿用同一 MySQL、時鐘停 T0
- **輸入**：重啟後原小華送同步，並 GET ROOM 訊息
- **觀測通道**：HTTP 回應
- **預期輸出**：原 id、原小華席位、7 手棋盤、connect_four、小明勝和原順序訊息都可從新 HTTP context 讀到
- **必須不變**：原棋步與訊息順序
- **預期 Red**：終局恢復但訊息順序顛倒
- **需求依據**：FR-015、SC-004、US3-1

#### FE-08 兩位玩家交換文字並重整，訪客看不到內容

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、F2／聊天室及原頁
- **意圖**：驗證此故事的 Independent Test
- **前置條件**：Fixture「原頁一手」；小美另開獨立首頁
- **輸入**：
  1. 小明送「你好」，小華送「<b>將軍</b>」。
  2. 小美只有房碼，嘗試由房外頁讀取該房，保留小明與小華的原頁。
  3. 原小華頁重整並回原座位。
- **觀測通道**：三頁訊息清單、發訊者、實際顯示文字、棋盤和回合
- **預期輸出**：
  1. 兩頁按相同順序顯示「小明：你好」及小華的完整字串「<b>將軍</b>」，文字中可見標記符號，訊息 DOM 無對應粗體標記節點。
  2. 小美頁沒有此房任何訊息。
  3. 小華保留原座位，兩頁仍保留兩筆原順序與原棋局。
- **必須不變**：原棋盤仍一手且輪到小華
- **預期 Red**：重整後順序顛倒，或房外頁可見原訊息
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-09 畫面提示聊天格式錯誤

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止不合規輸入未顯示相應提示
- **前置條件**：Fixture「原頁一手」；小明先送「你好」
- **輸入**：小華各自輸入兩個空格和 101 個「好」，分別點傳送
- **觀測通道**：聊天室輸入與訊息清單
- **預期輸出**：分別顯示「請輸入訊息」與「訊息最多 100 字」
- **必須不變**：送出失敗後草稿與原訊息仍在
- **預期 Red**：聊天室未提示或出現第二筆
- **需求依據**：FR-013、US3-2


## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 已確認落子在本機前景雙頁於 2 秒內顯示給對手 | TDD Slice | FE-05 | 逐手可直接以 2 秒判定，規格未要求比例統計 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-03、BE-19 |
| FR-003 | US1 | DB-02、BE-05、FE-01 |
| FR-004 | US1 | BE-06、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-03、BE-06、BE-07、BE-08、BE-09、BE-10、BE-16、DB-08、BE-21、BE-25 |
| FR-006 | US1 | BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、FE-01 |
| FR-007 | US1 | BE-18、BE-19 |
| FR-008 | US2 | DB-09、BE-22、FE-07 |
| FR-009 | US2 | BE-20、BE-21、FE-06 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、BE-23、BE-25、BE-26、FE-06、BE-33、BE-34 |
| FR-011 | US2 | BE-23、BE-24、BE-26、FE-06 |
| FR-012 | US3 | BE-27、BE-34、FE-08 |
| FR-013 | US3 | BE-28、BE-29、BE-30、BE-31、BE-33、FE-08、FE-09 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-06、DB-07、DB-08、DB-09、BE-23、BE-27、BE-33、BE-34、BE-35、FE-08 |
| FR-016 | US1、US2、US3 | BE-03、BE-04、BE-05、BE-17、BE-18、DB-08、DB-09、DB-10、BE-22、BE-24、BE-25、BE-26、BE-32、BE-33 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | BE-17 |
| SC-004 | US2、US3 | BE-23、FE-06、BE-35、FE-08 |
| SC-005 | US3 | BE-27、BE-28、FE-08 |

- FR-002、FR-005、FR-007、FR-016、SC-003 主斷言由後端驗證。各極限條件與重送採直接輸入和唯讀首讀，前端旅程只證明常態操作與顯示。
- FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 的主斷言在瀏覽器上驗證；DOM 解析、既有模式出入口及雙頁同步時間需要真頁面。

## 風險與未涵蓋

- HTTP 測試參考環境啟動 `online`，排程參考每秒嘗試評估。Clock 固定或前進本身無法隔離排程。DB-04、DB-08、DB-09 可直接從真交易及唯讀首讀辨識漏寫，BE-25、BE-26 保留 HTTP 傳輸、授權及結果。若 Store 實作無法保留同一身分資格及規定交易，兩層之間不得推論效果等價。BE-33、BE-34 的發訊沒有獨立公開命令證據，仍缺 HTTP 排程隔離或可證明實際寫入者的能力；裁定歸因未涵蓋。測試 Spring 定時器是否真的喚起交易也缺少已查證的隔離或可觀察訊號。
- 並行測試以兩個獨立呼叫、同時發出作為競爭輸入，只檢查結果限制。不據此聲稱鎖競爭的精確處理順序。若無法控制交易中斷點亦不聲稱已驗證每種失敗與回滾路徑。
- 規格未給智能對手決策細節，FE-03 驗證既有入口、走棋和輸入控制。其決策策略不在目前斷言內。
- 待開發的應用、套件設定與隔離能力仍須在實作時驗證。這份規劃的格式查核不等同所有案例可以執行。
