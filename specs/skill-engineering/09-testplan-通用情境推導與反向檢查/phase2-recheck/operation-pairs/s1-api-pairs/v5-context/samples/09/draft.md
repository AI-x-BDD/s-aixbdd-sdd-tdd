# 四子棋線上雙人對戰測試規劃初稿

Phase 2 步驟 5。 [入選情境](selected.md) · [原始候選](candidates.md) · [需求](project/specs/001-connect-four-online/spec.md) · [計畫](project/specs/001-connect-four-online/plan.md) · [技術研究](project/specs/001-connect-four-online/research.md) · [技術堆疊](project/specs/001-connect-four-online/techstack.md)

## 測試範疇

涵蓋房間准入、準備及釋位、行棋與唯一終局、兩道在線門檻、重連與重啟、聊天權限和順序、既有模式入口與本機雙頁同步。只依原輸入的公開操作與目前可確認的觀測。規格排除的對戰技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管及歷史清單均不納入。缺少可控制或可觀測條件的部分列於風險。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §§2–5，O1/O5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §§2–5，O2 | US1、US2、US3 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §§3–5，O3 | US1、US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §§3–5，O4 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom/joinRoom/markReady | US1、US2、US3 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove、GameSnapshot | US1、US2、US3 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI syncRoom/leaveRoom，DBML D3 | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage/listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US1、US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | 後端 |

[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml) · [UI](project/specs/001-connect-four-online/ui/plan.md)

## 測試組

| 組 | 介面 | 層級與工具 | 從 project 執行的命令 |
| --- | --- | --- | --- |
| 後端 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL，Maven verify | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1–F4 | Playwright Chromium，前端受控回應與雙頁驗收 | `npm --prefix connect-four/frontend run test:e2e` |

命令及相對專案路徑依 research §4 和 plan Source Code。參考樹提供宣告與部分程式碼，實作與測試服務待建。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先建立房間、身分、初局與行棋；本故事驗證旅程所需的基本同步 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 重用已驗證的雙席、棋步、同步及終局 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 聊天用同房席位，重整與期限案例重用 US2 的公開時序與恢復 |

## 測試資料與環境

- **資料庫**：每案及每個矩陣資料列使用全新遷移完成的 MySQL 8.4 隔離資料庫；重啟案例只重啟服務，沿用本案資料庫。直接 Store 可用獨立連線來源。先完成遷移並關閉啟動遷移所用的 HTTP context，再建立該案資料；從前提建立至首讀均無 HTTP context、排程或其他請求，並送案例只允許列出的寫入者。依 research §3–4 與參考測試環境。
- **HTTP 與頁面**：隔離測試埠 8194、5194，後端整合也可用測試 context 分配的本機埠。每席一個獨立分頁身分，雙頁驗收另用獨立瀏覽器 context；重整使用原頁。訪客各自產生憑證，以 Bearer 提交，Store 使用同一身分的憑證雜湊。只有會測錯誤憑證的資料列才變更它。HTTP 時序案只允許表列使用者請求，背景評估仍可能執行。
- **時間**：業務起點 T = `2026-12-13T00:00:00Z`，一般規則及重播案例固定 T；時間資料列明列相對 T 的秒數，保存精度至微秒。兩席初始最後在線均為 T。除頁面旅程明列的同步外，觀測前不補送 sync。實際上線的 Clock 接線尚待確認（research §3–4）。NFR 用經過時間，兩頁均在前景且無額外延遲。
- **先手**：一般 API、Store 與雙頁案讓小明先手。指定行棋者為 B 的門檻案採同一空局令 B 先手。資料庫開局另測可控選取兩席；參考 HTTP 環境僅示範固定來源，故 HTTP 案若未證實兩種選擇可控，從回應辨識當前席後依場景安排該席的在線時間。
- **記號**：A＝小明，B＝小華，V＝訪客小美，W＝訪客小安。R、G、A/B 席位 ID、房碼由公開建房、加入、準備結果取得。指定錯誤棋局 ID 時用另一房公開回傳的 G。O1、O2 等為測試端產生的相異合法 UUID，每案獨立；「同 O」只重用同一 UUID。Store 的請求摘要以所列原命令與輸入對應的標準化摘要提供；比較相同請求時重用相同摘要（DBML D1）。
- **路由**：`create`＝`POST /api/online/rooms`；`join`＝`POST /api/online/rooms/join`；`ready`、`moves`、`sync`、`leave`、`send`、`list` 分別在 `/api/online/rooms/{roomId}/` 追加 `ready`、`moves`、`sync`、`leave`、`messages`、`messages`。`list` 用 GET，其餘用 POST。HTTP 輸入欄以 JSON 欄位給值，近似 JSON 的 R/G/O 引用值於執行時代入。

## 測試案例

### 比對方式

狀態碼、代碼、數值、顏色與純文字逐值比較。相同 ID、收據、棋步序列、盤面與訊息清單用完整值比較，清單依指定順序，成員集合按 ID 比對。只有／一筆／零資料檢查精確筆數，拒絕且無洩漏檢查整份回應無房間、棋步或訊息資料。保存值用目標操作前基準與操作返回後第一組唯讀結果比對；有並送時於指定請求均完成後首讀。成功回包的快照用於當次公開狀態，收據重播依原收據比較。終局用結果、勝方及棋步數比對，終局快照另驗目前席與下一手為空。UI「顯示」驗可見文字或盤面，「鎖定」驗欄位不可操作，計時使用收件者可見狀態首次同時符合的單調時間戳。相對時間差以微秒精度比較。

### US1 與朋友從建房玩到終局

#### Seams

| 介面 | 公開 seam | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D1、D2、D3 | Store.registerRoom/joinRoom/ready/play/leave/sync，Store.members/moves/savedGame | 提交後的席位、手數、原身分、終局；獨立唯讀可查保存效果 | HTTP 收據映射、Bearer 解析、UI；members 看不到已離席者時間 |
| B1 | create/join/ready | HTTP 准入、狀態對映、重送 | 單憑回包無法查孤立保存資料 |
| B2、B3 | moves、leave、sync | 合法落子、錯誤、房間生命週期及傳輸 | UI 舊應答處理；sync 可寫狀態，不用作期限首讀 |
| F1、F2、F3 | 模式選單、等待房、棋盤及離房操作 | 雙頁房間、盤面、切房與畫面收斂 | 鎖次序與資料層更動 |
 
Service.create/join/ready/play/leave/sync 是宣告中的 Bearer 入口。Store 帶 tokenHash 的業務命令可直接驗持久效果。createRoom、addMember、createGame、addMove 可寫入資料，但缺少原驗證及收據，不替代業務命令；Domain.play/resign/finish/snapshot 可驗盤內規則，缺乏資料提交及房間授權。入口證據見 research §3 與同處列出的 Store／Service／Domain 參考宣告；上述 HTTP 與 UI 於對應案實作後可用。

#### Fixtures

| 名稱 | 內容與建立方式 | 最早可用 |
| --- | --- | --- |
| Store 單席 | 環境「資料庫」，A 以 Store.registerRoom 提供本案新房／房碼／成員識別、憑證雜湊、暱稱小明、O1、摘要、T；以回傳識別定位 R | US1 DB-01 後 |
| Store 雙席 | Store 單席，B 以 joinRoom(原房碼、本案 B ID、小華、B 雜湊、O2、摘要、T) | US1 DB-02 後 |
| Store 首席就緒／空局 | Store 雙席，A 以 ready(R,A 雜湊,O3,摘要,T,指定先手)；空局再由 B 用 O4 執行同一命令並取 G | US1 DB-03／DB-04 後 |
| Store 一手／六手 | 各自從 Store 空局，A/B 交替用 play(R,當前席雜湊,新 O,摘要,G,手數,欄,T)；一手為欄 1，六手為 1,2,1,2,1,2 | US1 DB-05 後 |
| HTTP 單席／雙席 | A create 暱稱小明 O1；雙席再由 B join 小華、A 回傳房碼、O2 | US1 BE-01／BE-03 後 |
| HTTP 首席就緒／空局 | HTTP 雙席，A ready O3；空局再由 B ready O4，記兩席與 G | US1 BE-08／BE-09 後 |
| HTTP 一手／六手／連四 | 各自從 HTTP 空局用 moves 依序送 1；1,2,1,2,1,2；或 1,2,1,2,1,2,1。每手使用當前席、新 O、原 G 與 1 起算的手數 | US1 BE-15／BE-15／BE-23 後 |
| 雙頁空局／一手 | A、B 依 AJ-01 步驟 1–3 操作，兩頁見同局；一手再由 A 點第 1 欄並看到確認 | US1 AJ-01 後 |

#### DB-01 保存建房的一席

- **類型**：TDD Slice
- **介面／seam**：D1、D3／Store.registerRoom、members
- **意圖**：防止建房有收據卻讀不回原席。
- **前置條件**：環境「資料庫」「時間」。
- **輸入**：registerRoom(本案新房 ID、新房碼、新 A ID,小明,A 雜湊,O1,摘要,T)。
- **觀測通道**：操作回傳後首讀 Store.members(R)。
- **預期輸出**：有效席恰為回傳的 A，暱稱小明，未準備，最後在線 T。
- **必須不變**：無，前提無同一資源的既有狀態可比對。
- **預期 Red**：回傳有房間識別，members 查得 0 席。
- **需求依據**：FR-001、FR-015

#### DB-02 加入保存第二席

- **類型**：TDD Slice
- **介面／seam**：D1／Store.joinRoom、members
- **意圖**：防止加入覆寫原席。
- **前置條件**：Fixture「Store 單席」。
- **輸入**：joinRoom(原房碼,新 B ID,小華,B 雜湊,O2,摘要,T)。
- **觀測通道**：操作回傳後首讀 Store.members(R)。
- **預期輸出**：恰有 A、B 各一席，座位不同，B 為小華且未準備。
- **必須不變**：A 的成員 ID、暱稱與席位。
- **預期 Red**：只剩小華一席。
- **需求依據**：FR-002、FR-015

#### DB-03 只有首席準備

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready、members、savedGame
- **意圖**：防止第一人準備就開局。
- **前置條件**：Fixture「Store 雙席」。
- **輸入**：ready(R,A 雜湊,O3,摘要,T,指定 A 先手)。
- **觀測通道**：命令回傳及首讀 members(R)、savedGame(R)。
- **預期輸出**：A 已準備，B 未準備；savedGame 為空。
- **必須不變**：兩人原席位與 B 未準備。
- **預期 Red**：savedGame 出現一局。
- **需求依據**：FR-003、US1-3

#### DB-04 第二席開局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready、savedGame
- **意圖**：防止開局忽略指定的先手來源。
- **前置條件**：Fixture「Store 首席就緒」，每列獨立。
- **輸入**：B ready(R,B 雜湊,O4,摘要,T,指定先手)，兩列分別指定 A、B。
- **觀測通道**：回傳與首讀 savedGame(R)。
- **預期輸出**：兩列各有唯一 G、零棋步、in_progress，先手依列等於 A、B。
- **必須不變**：兩個原成員識別。
- **預期 Red**：指定 B 仍讀回 A 先手。
- **需求依據**：FR-003、FR-015

#### DB-05 落子保存且不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、moves、members
- **意圖**：防止合法落子替操作者續期。
- **前置條件**：Fixture「Store 空局」，A 先手，兩席最後在線 T。
- **輸入**：play(R,A 雜湊,O5,摘要,G,1,1,T+1 秒)。
- **觀測通道**：操作回傳後首讀 Store.savedGame(R)、Store.moves(G) 與 Store.members(R)。
- **預期輸出**：棋步恰為 (1,1)。
- **必須不變**：兩席最後在線均為 T，原棋局識別不變。
- **預期 Red**：棋步 (1,1) 已保存，A 最後在線變成 T+1 秒。
- **需求依據**：FR-005、FR-010、FR-015

#### DB-06 基本同步保存在線

- **類型**：TDD Slice
- **介面／seam**：D3／Store.sync、members
- **意圖**：防止合法同步沒有保存到訪時間。
- **前置條件**：Fixture「Store 空局」，兩席最後在線 T。
- **輸入**：sync(R,A 雜湊,T+1 秒的 Clock)。
- **觀測通道**：命令回傳及首讀 members(R)、savedGame(R)。
- **預期輸出**：A 最後在線 T+1 秒，狀態 playing。
- **必須不變**：B 最後在線 T，原空局與先手。
- **預期 Red**：回傳 playing，A 的保存時間仍是 T。
- **需求依據**：FR-010、FR-015

#### DB-07 等候房離開清準備

- **類型**：TDD Slice
- **介面／seam**：D1／Store.leave、members
- **意圖**：防止釋位後保留他人的準備。
- **前置條件**：Fixture「Store 首席就緒」。
- **輸入**：leave(R,B 雜湊,O4,摘要,T 的 Clock)。
- **觀測通道**：操作回傳後首讀 Store.members(R)。
- **預期輸出**：有效席恰有 A，A 未準備。
- **必須不變**：A 的原 ID、暱稱、席位。
- **預期 Red**：只剩 A 但 A 仍已準備。
- **需求依據**：FR-007、US1-7

#### BE-01 建房回傳房碼

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止建房成功卻沒有可分享房碼。
- **前置條件**：環境「HTTP 與頁面」「資料庫」。
- **輸入**：A 送 {operationId: O1, nickname: 小明}。
- **觀測通道**：HTTP 回應與首讀 Store.members(R)。
- **預期輸出**：201；room.code 為非空系統生成值，room 為 waiting；room.youMemberId 為恰有的一席，暱稱小明；首讀成員一致。
- **必須不變**：無，前提無同一資源的既有狀態可比對。
- **預期 Red**：201，但 room.code 空白。
- **需求依據**：FR-001、FR-015、US1-1

#### BE-02 建房重播

- **類型**：TDD Slice
- **介面／seam**：B1、D1／create、Store.members
- **意圖**：防止建房重送分配另一房。
- **前置條件**：環境「HTTP 與頁面」；每列新憑證與空資料庫。
- **輸入**：A 用 O1 建小明房，分別同時送兩次、首請求處理完成後丟棄客戶端回包再重送。
- **觀測通道**：兩次服務端回應及首讀兩回包指向的席位。
- **預期輸出**：兩次 201，原收據完整相同，唯一回傳 R 及 A 席。
- **必須不變**：序列列的原收據與席位。
- **預期 Red**：兩個收據指向不同房碼。
- **需求依據**：FR-016

#### BE-03 用正確房碼加入

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止加入取得原玩家的席位。
- **前置條件**：Fixture「HTTP 單席」。
- **輸入**：B 送 {operationId: O2, code: A 的房碼, nickname: 小華}。
- **觀測通道**：回應及首讀 Store.members(R)。
- **預期輸出**：201；同一 R，youMemberId 為 B，不同於 A，兩席恰 A/B。
- **必須不變**：A 的原身分、暱稱與席位。
- **預期 Red**：B 的 youMemberId 等於 A。
- **需求依據**：FR-001、FR-002、US1-1

#### BE-04 不存在的房碼

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止不具空席資格的加入取得席位。
- **前置條件**：Fixture「HTTP 單席」。
- **輸入**：V 送 {operationId: O5, code: 本案從未分配的 NOROOM99, nickname: 小美}。
- **觀測通道**：回應及原房 Store.members(R)。
- **預期輸出**：404、ROOM_NOT_FOUND，沒有新席位。
- **必須不變**：R 原席位集合。
- **預期 Red**：201 且回傳新席位。
- **需求依據**：FR-002、US1-2

#### BE-05 滿席房拒絕第三人

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止不具空席資格的加入取得席位。
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：V 送 {operationId: O5, code: 原房碼, nickname: 小美}。
- **觀測通道**：回應及原房 Store.members(R)。
- **預期輸出**：409、ROOM_FULL，沒有新席位。
- **必須不變**：R 原席位集合。
- **預期 Red**：201 且回傳新席位。
- **需求依據**：FR-002、US1-2

#### BE-06 同身分用新 ID 再加入

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止不具空席資格的加入取得席位。
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：B 送 {operationId: O5, code: 原房碼, nickname: 小美}。
- **觀測通道**：回應及原房 Store.members(R)。
- **預期輸出**：409、ALREADY_JOINED，沒有新席位。
- **必須不變**：R 原席位集合。
- **預期 Red**：201 且回傳新席位。
- **需求依據**：FR-016

#### BE-07 加入競爭及重播

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、Store.members
- **意圖**：防止一次空席需求分配兩個席位。
- **前置條件**：Fixture「HTTP 單席」，每列新房。
- **輸入**：不同人列：V/O5 小美與 W/O6 小安同時用原房碼加入；同人列：B/O5 小華同請求並送；遺失列：B 首次提交後丟棄該客戶端回包，以同 O5 重送。
- **觀測通道**：各命令回應及雙請求後首讀 Store.members(R)。
- **預期輸出**：不同人列，恰一個 201、另一個 409 ROOM_FULL；同人及遺失列，兩個 201 回原收據。每列只增加一個有效席。
- **必須不變**：A 的原席。
- **預期 Red**：保存兩個新增成員，或同人列回傳不同收據所指的席位。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-08 首位準備的快照

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止第一人準備即回傳棋盤。
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：A 送 {operationId: O3}。
- **觀測通道**：回應及首讀 Store.members(R)、savedGame(R)。
- **預期輸出**：200；A 準備、B 未準備，waiting、game 為 null，savedGame 為空。
- **必須不變**：兩個原席位。
- **預期 Red**：第一位準備後回 playing。
- **需求依據**：FR-003、US1-3

#### BE-09 第二位準備的快照

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止兩席準備後沒有可行棋空局。
- **前置條件**：Fixture「HTTP 首席就緒」。
- **輸入**：B 送 {operationId: O4}。
- **觀測通道**：回應及首讀 Store.savedGame(R)。
- **預期輸出**：200；playing、兩席皆準備、棋盤全空、moveCount=0、turnNumber=1、firstMemberId=currentMemberId=A，savedGame 對應同一 G。
- **必須不變**：兩名原成員 ID 與原房 ID。
- **預期 Red**：仍 waiting 且 game 為 null。
- **需求依據**：FR-003、US1-3

#### BE-10 重送和並行準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／ready、Store.savedGame
- **意圖**：防止重複準備更換已開棋局。
- **前置條件**：Fixture「HTTP 雙席」，每列新房。
- **輸入**：A/O3、B/O4 同時 ready；記已保存 G，B 再以 O4 重送；最後 B 以 O5 再送準備。
- **觀測通道**：回應及各次操作後首讀 savedGame(R)。
- **預期輸出**：兩席準備後只有一個 G；同 O4 回原狀態碼與收據；新 O5 後 G、先手、空盤不變。
- **必須不變**：首次開局確認後的 G 與先手。
- **預期 Red**：重送後 savedGame 的 ID 與首次不同。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-11 房外不能準備或離房

- **類型**：TDD Slice
- **介面／seam**：B1、B3／ready、leave
- **意圖**：防止房外命令改動他人等候房。
- **前置條件**：Fixture「HTTP 首席就緒」，每個端點獨立房。
- **輸入**：V 用自己的 Bearer 分別送 ready 或 leave，body {operationId: O5}。
- **觀測通道**：各回應及首讀 members(R)、savedGame(R)。
- **預期輸出**：皆 403 ROOM_FORBIDDEN，無房間快照。
- **必須不變**：A 準備、B 未準備，原雙席與無棋局。
- **預期 Red**：V 成功離房且 B 席被清除。
- **需求依據**：FR-016

#### BE-12 等候房釋位可補人

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止離房後新訪客無法補位。
- **前置條件**：Fixture「HTTP 首席就緒」。
- **輸入**：B leave {operationId: O5}；首讀後 V join {operationId: O6, code: 原房碼, nickname: 小美}。
- **觀測通道**：離開後讀 Store.members(R)，再觀察加入回應。
- **預期輸出**：離房 200，首讀只有未準備的 A；加入 201，同房恰 A、V。
- **必須不變**：A 的 ID 與席位。
- **預期 Red**：離房成功但 V 收 ROOM_FULL。
- **需求依據**：FR-007、US1-7

#### BE-13 末席離房後房碼永久失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止閉房仍允許訪客加入。
- **前置條件**：Fixture「HTTP 單席」。
- **輸入**：A leave {operationId: O5}；V 以原碼、小美、O6 join。
- **觀測通道**：離房回應；首讀 members(R)；之後查加入回應。
- **預期輸出**：離房 200，無有效席；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，前提無同一資源的既有狀態可比對。
- **預期 Red**：V 用已關房碼取得 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-14 離房同 ID 重播

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止同一離房重播失去原收據。
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：B 用 O5 離房兩次，第二次不更換原 Bearer。
- **觀測通道**：回應及每次後的 Store.members(R)。
- **預期輸出**：兩次 200、完整同一收據；第二次 room=null。
- **必須不變**：首離後的 A 身分及有效席集合。
- **預期 Red**：重播回 403 或回另一收據。
- **需求依據**：FR-016

#### BE-15 落在最低空格並換手

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止棋子未落入該欄最低空格。
- **前置條件**：Fixture「HTTP 空局」，各資料列獨立；疊放列先 A 下欄 1、B 下欄 2。
- **輸入**：A 送 {operationId: O7, gameId: G, turnNumber: 1, columnNumber: 1 或 7}；疊放列第 3 手下欄 1。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：200。兩空盤列 rowNumber=1、moveCount=1；疊放列 rowNumber=2、moveCount=3；紅棋落點依列為 (1,1)、(7,1)、(1,2)（欄、列），三列皆換 B；首讀保存本手。
- **必須不變**：原房、棋局及先前每顆棋的位置。
- **預期 Red**：疊放列第 3 手讀到 rowNumber=1。
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-16 同手同 ID 只落一次

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止同一落子的重播增加第二手。
- **前置條件**：Fixture「HTTP 空局」，每列獨立。
- **輸入**：A 以 {operationId: O5, gameId: G, turnNumber: 1, columnNumber: 1} 同時送兩次；另一列遺失首回應後原樣重送。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：兩次 200，receipt.move 同為第 1 手、第 1 欄、第 1 列紅棋。首讀恰 1 手，回包當前席為 B、下一手=2。
- **必須不變**：先手與棋局 ID。
- **預期 Red**：首讀有兩手，或兩次 receipt.move 不同。
- **需求依據**：FR-016、SC-003

#### BE-17 不同 ID 競爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止不同操作 ID 確認同一手兩次。
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：A 同送 O5/欄1 與 O6/欄7，皆 gameId=G、turnNumber=1。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：恰一個 200，另一個被拒；首讀只有勝出回應所載的第 1 手。
- **必須不變**：原棋局與先手。
- **預期 Red**：兩個請求皆成功。
- **需求依據**：FR-005、FR-016

#### BE-18 非當前席

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止不符此落子條件的請求增加棋步。
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：B 送 {operationId: O12, gameId: 本房 G, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：409、WRONG_TURN；無新增棋步。
- **必須不變**：原棋步序列、先手、棋局結果。
- **預期 Red**：回 200 且新棋步已保存。
- **需求依據**：FR-005、US1-5

#### BE-19 舊手數

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止不符此落子條件的請求增加棋步。
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：B 送 {operationId: O12, gameId: 本房 G, turnNumber: 1, columnNumber: 2}。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：409、STALE_TURN；無新增棋步。
- **必須不變**：原棋步序列、先手、棋局結果。
- **預期 Red**：回 200 且新棋步已保存。
- **需求依據**：FR-005、US1-5

#### BE-20 另一局的 ID

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止不符此落子條件的請求增加棋步。
- **前置條件**：Fixture「HTTP 空局」。另開第二空局取得其 G，只替換 gameId。
- **輸入**：A 送 {operationId: O12, gameId: 第二房 G, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：409、STALE_TURN；無新增棋步。
- **必須不變**：原棋步序列、先手、棋局結果。
- **預期 Red**：回 200 且新棋步已保存。
- **需求依據**：FR-005

#### BE-21 欄滿

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止不符此落子條件的請求增加棋步。
- **前置條件**：Fixture「HTTP 空局」。雙方先交替向欄 3 下滿六手。
- **輸入**：A 送 {operationId: O12, gameId: 本房 G, turnNumber: 7, columnNumber: 3}。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：409、COLUMN_FULL；無新增棋步。
- **必須不變**：原棋步序列、先手、棋局結果。
- **預期 Red**：回 200 且新棋步已保存。
- **需求依據**：FR-005、US1-5

#### BE-22 欄越界

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止不符此落子條件的請求增加棋步。
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：A 送 {operationId: O12, gameId: 本房 G, turnNumber: 1, columnNumber: 0 或 8，各案獨立}。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：400、INVALID_COLUMN；無新增棋步。
- **必須不變**：原棋步序列、先手、棋局結果。
- **預期 Red**：回 200 且新棋步已保存。
- **需求依據**：FR-005、US1-5

#### BE-23 四方向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.savedGame
- **意圖**：防止合法連四仍保持進行中。
- **前置條件**：Fixture「HTTP 空局」，每列新局，A 為紅先手。
- **輸入**：每步由當前方用新 O 與 G，turnNumber 自 1 連續：直 1,2,1,2,1,2,1；橫 1,1,2,2,3,3,4；斜向一 3,3,1,5,6,5,7,6,1,6,6,2,5,4,4；斜向二 1,6,4,7,1,6,3,4,4,2,5,4,5,5。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：直、橫在第 7 手由 A 勝；斜向一第 15 手 A 勝；斜向二第 14 手 B 勝。末回包與首讀均為 connect_four，無下一手。
- **必須不變**：末手之前的棋步。
- **預期 Red**：任一指定方向成線後仍 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-24 滿盤無連四作和

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.savedGame
- **意圖**：防止第 42 手裁定錯誤。
- **前置條件**：Fixture「HTTP 空局」，A 先手。
- **輸入**：由當前席使用 G、新 O 與連續手數，欄序 2,3,6,7,5,5,7,4,4,3,3,2,7,7,2,1,5,3,6,7,6,4,7,3,1,1,5,6,1,3,1,1,4,2,5,5,2,4,4,6,2,6。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：前 41 手無終局；第 42 手盤面無空位，draw，勝方 null，無下一手；保存結果一致。
- **必須不變**：末手之前的 41 手。
- **預期 Red**：42 手仍 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-25 滿盤末手連四優先

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.savedGame
- **意圖**：防止第 42 手裁定錯誤。
- **前置條件**：Fixture「HTTP 空局」，A 先手。
- **輸入**：由當前席使用 G、新 O 與連續手數，欄序 6,2,1,5,3,4,1,4,4,7,6,1,4,4,2,2,2,7,5,7,2,6,3,3,1,2,1,1,4,5,7,3,3,6,5,3,7,7,5,6,6,5。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：前 41 手無終局；第 42 手盤面無空位，connect_four，勝方 B，無下一手；保存結果一致。
- **必須不變**：末手之前的 41 手。
- **預期 Red**：42 手得到 draw。
- **需求依據**：FR-006、US1-6

#### BE-26 終局拒絕再落子

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止已確認勝負被下一手改寫。
- **前置條件**：Fixture「HTTP 連四」。
- **輸入**：B 送 {operationId: O20, gameId: G, turnNumber: 8, columnNumber: 3}。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：七手棋步、connect_four、勝方 A。
- **預期 Red**：新增第 8 手。
- **需求依據**：FR-005、FR-006、US1-5

#### BE-27 等候房拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止未開局房寫入棋步。
- **前置條件**：Fixture「HTTP 雙席」；另一合法房已開局，取其 G。
- **輸入**：A 向等候房送 {operationId: O20, gameId: 另一房 G, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：回應與原等候房 Store.savedGame(R)。
- **預期輸出**：拒絕落子；等候房仍無棋局。
- **必須不變**：兩個原席位；另一房棋局沒有新增棋步。
- **預期 Red**：收到 200 且等候房多一局。
- **需求依據**：FR-005、FR-016、playMove

#### BE-28 房外不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止房外命令探得盤面。
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：V 送 {operationId: O5, gameId: G, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：HTTP 回應；返回後首讀 Store.savedGame(R) 與 Store.moves(G)。
- **預期輸出**：403 ROOM_FORBIDDEN，整份沒有棋局資料。
- **必須不變**：原棋步與結果。
- **預期 Red**：回包包含當前棋盤。
- **需求依據**：FR-016

#### BE-29 已開局的房碼不得取得席位

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止第三人拿已開局的房碼接管席位。
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：V 送 {operationId: O5, code: 原房碼, nickname: 小美}。
- **觀測通道**：回應；首讀 Store.members(R)。
- **預期輸出**：409 ROOM_UNAVAILABLE。
- **必須不變**：兩個原席位。
- **預期 Red**：201 並回傳原 A 席位作為 V 身分。
- **需求依據**：FR-011、FR-016

#### BE-30 基本同步讀當前棋局

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止同步回應漏掉已確認棋步。
- **前置條件**：Fixture「HTTP 一手」，兩頁無並行請求。
- **輸入**：B 向 R 送 sync，無 body。
- **觀測通道**：同步回應及已由 BE-15 確認的棋步。
- **預期輸出**：200；youMemberId=B、moveCount=1，紅棋在第 1 欄底、currentMemberId=B、turnNumber=2。
- **必須不變**：房間 ID、棋局 ID，原棋步。
- **預期 Red**：返回空盤或 moveCount=0。
- **需求依據**：FR-004、US1-4

#### BE-31 拒絕空白暱稱

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止無效的准入欄位通過。
- **前置條件**：環境「HTTP 與頁面」，V 無任何席位。
- **輸入**：V 送 {operationId: O5, nickname: "  "}。
- **觀測通道**：HTTP 回應。
- **預期輸出**：400，回應為對應的輸入錯誤。合約該端點列 INVALID_NICKNAME 與 INVALID_REQUEST；依實際驗證層保留可理解的欄位回饋。
- **必須不變**：無，前提無同一資源的既有狀態可比對。
- **預期 Red**：201 且取得新席位。
- **需求依據**：FR-001

#### BE-32 拒絕空白房碼

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止無效的准入欄位通過。
- **前置條件**：環境「HTTP 與頁面」，V 無任何席位。
- **輸入**：V 送 {operationId: O5, code: "", nickname: 小華}。
- **觀測通道**：HTTP 回應。
- **預期輸出**：400，回應為對應的輸入錯誤。合約該端點列 INVALID_ROOM_CODE 與 INVALID_REQUEST；依實際驗證層保留可理解的欄位回饋。
- **必須不變**：無，前提無同一資源的既有狀態可比對。
- **預期 Red**：201 且取得新席位。
- **需求依據**：FR-001

#### BE-33 操作 ID 不能改用其他命令

- **類型**：TDD Slice
- **介面／seam**：B1–B3、D1／create、ready、moves、leave
- **意圖**：防止同一身分的同一操作識別提交不同請求。
- **前置條件**：Fixture「HTTP 空局」，每個資料列新房；改目標列另用 A 的同一 Bearer 建第二房。
- **輸入**：原請求均已確認。改輸入：A 首手 O5/欄1 後以 O5 改欄7。改動作：A 用自己的建房 O1 送 leave {operationId: O1}。改目標：A 用原房的 ready O3 向第二房 ready。
- **觀測通道**：錯誤回應、兩房的 Store.members/savedGame/moves 首讀及原請求重播回應。
- **預期輸出**：各 409 OPERATION_CONFLICT；原請求可重播原收據，沒有衝突請求效果。
- **必須不變**：原棋步與席位集合；第二房原準備狀態。
- **預期 Red**：改動後仍回成功且儲存了新效果。
- **需求依據**：FR-016

#### AJ-01 雙頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人、欄位、終局；B1–B3
- **意圖**：防止兩位玩家無法完成同一局七手直連四。
- **前置條件**：環境「HTTP 與頁面」「先手」，兩個獨立新頁。
- **輸入**：
  1. A 點「線上雙人」，輸入小明，點「建立房間」。
  2. B 點「線上雙人」，輸入小華與 A 畫面的房碼，點「加入房間」。
  3. 兩頁各點「準備」，等兩頁出現第 1 手的回合。
  4. A、B 交替操作欄 1、2、1、2、1、2、1，每手等兩頁出現確認狀態再下下一手。
- **觀測通道**：兩頁可見房碼、座位、棋盤、已確認手數、回合及結果。
- **預期輸出**：
  1. A 顯示新房碼、「等待朋友加入」與自己的一席。
  2. 雙頁顯示相同房碼，A 紅、B 黃各一席。
  3. 同一空盤、0 手；A「輪到你了」，B「等待對手落子」。
  4. 前六手同盤同手數，只有當前席可落子。第七手兩頁同見 7 手、紅方欄 1 底部直連四、「小明獲勝」，棋盤鎖定。
- **必須不變**：加入後至終局維持同一房與原兩席。
- **預期 Red**：最後一手後兩頁顯示不同勝方。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-01 准入欄位與房碼錯誤提示

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人表單
- **意圖**：防止被拒的准入缺少對應可見提示。
- **前置條件**：環境「HTTP 與頁面」，另用已驗證的准入操作備齊滿席房與已關房，每列新訪客頁。
- **輸入**：小明暱稱兩個空格點「建立房間」；小華房碼留白點「加入房間」；小華輸入已關房碼點加入；訪客小美用滿席房碼點加入。
- **觀測通道**：表單欄位、提示及是否進入等候房。
- **預期輸出**：各列依序「請輸入暱稱」、「請輸入房碼」、「找不到房間，或房碼已失效」、「房間已滿」。
- **必須不變**：無，前提無同一資源的既有狀態可比對。
- **預期 Red**：房滿時 UI 仍進等候房。
- **需求依據**：FR-001、FR-002、US1-2

#### FE-02 舊版本晚到

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤；B3 sync 回應順序
- **意圖**：防止過時回應覆寫現行畫面。
- **前置條件**：環境「HTTP 與頁面」。依該案控制既有 HTTP 回應的交付順序。同房案由 Fixture「雙頁一手」建立版本基準；第二房案從等候房開始。
- **輸入**：同房呈現 revision 9 的兩手盤後，再交付延遲的 revision 8 一手盤。
- **觀測通道**：可見房碼、棋盤、手數與回合。
- **預期輸出**：畫面仍為兩手，輪到 A。
- **必須不變**：新狀態已確認的房碼、盤面及回合。
- **預期 Red**：手數回到 1，輪到 B。
- **需求依據**：FR-004、US1-4、UI §3.4

#### FE-03 上一房應答晚到

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤；B3 sync 回應順序
- **意圖**：防止過時回應覆寫現行畫面。
- **前置條件**：環境「HTTP 與頁面」。依該案控制既有 HTTP 回應的交付順序。同房案由 Fixture「雙頁一手」建立版本基準；第二房案從等候房開始。
- **輸入**：離開等候房進入第二房並開局；第二房已顯示兩手後，才交付上一房等待狀態的回應。
- **觀測通道**：可見房碼、棋盤、手數與回合。
- **預期輸出**：第二房房碼、盤面與當前席維持。
- **必須不變**：新狀態已確認的房碼、盤面及回合。
- **預期 Red**：畫面顯示上一房房碼。
- **需求依據**：FR-004、US1-4、UI §3.4

#### FE-04 既有模式可走棋

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人、人機對戰
- **意圖**：防止模式入口保留但無法行棋。
- **前置條件**：環境「HTTP 與頁面」，從模式選單起各開新頁。
- **輸入**：分別選「同機雙人」與「人機對戰」，各點第 1 欄，依各自模式看下一步。
- **觀測通道**：畫面席位與盤面。
- **預期輸出**：同機紅棋落在第 1 欄底後輪黃；人機顯示玩家與電腦席位，玩家棋落下後電腦可完成一手合法落子。
- **必須不變**：無，前提無同一資源的既有狀態可比對。
- **預期 Red**：人機入口可開啟，但棋盤無法落子。
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤視覺與操作

- **類型**：TDD Slice
- **介面／seam**：F1、F2／等候及棋盤
- **意圖**：防止線上棋盤失去指定的視覺識別。
- **前置條件**：Fixture「雙頁空局」，再由 A、B 先後下欄 1、2。
- **輸入**：辨認兩席與棋子，於可落子的欄位用鍵盤取得操作焦點。
- **觀測通道**：可見文字、棋子和背景的呈現色、系統字體與欄位焦點。
- **預期輸出**：背景 #0B1630，紅 #F76472、黃 #FFD15C，系統 sans-serif；座位與棋盤可讀出棋色名稱，合法欄可聚焦。
- **必須不變**：兩手棋盤及回合。
- **預期 Red**：紅黃棋均顯示相同顏色。
- **需求依據**：FR-018、US1-8

#### FE-06 本機兩前景頁同步上限

- **類型**：TDD Slice
- **介面／seam**：F2／落子與回合，B2 moves、B3 sync
- **意圖**：防止對手在確認落子後超過 2 秒才看到新狀態。
- **前置條件**：Fixture「雙頁空局」，無額外網路延遲且兩頁均前景；依 research §2/4 使用本機隔離環境。
- **輸入**：A 點第 1 欄一手，記 A 收到該手成功確認的單調時間；讀 B 首次同時可見第 1 欄底紅棋、1 手與「輪到你了」的時間。
- **觀測通道**：A 的成功確認與 B 的畫面時間戳。
- **預期輸出**：B 同時呈現這三項的時間不晚於 A 成功確認後 2.000 秒。
- **必須不變**：原房碼、2 席與 G。
- **預期 Red**：確認後 2 秒，B 仍顯示 0 手或舊回合。
- **需求依據**：FR-004、NFR-001、SC-002、US1-4

### US2 離線後在期限內續局

#### Seams

| 介面 | 公開 seam | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D2、D3 | Store.sync/play/leave/assessRooms，Store.savedGame/moves/members | 隔離下的交易保存、在線續期、定時評估交易形成的終局 | HTTP 解析與實際排程觸發；唯讀方法未宣告暫停欄位 |
| B2、B3 | moves、sync、leave | 原 Bearer、到期狀態、HTTP 拒絕與快照、原身分跨重啟恢復 | 有排程競爭時無法單靠回包及首讀確認由哪個請求裁定 |
| F3 | 離開房間、等待重連、重整與終局 | 兩頁對續局與期限的可見結果 | 精確提交時點和單一寫入者 |

時間操作候選依 research §3、plan B3、OpenAPI info，Service.play/leave/sync 可用原 Bearer，Store 執行同類交易，Domain.evaluate/checkIn/away/expired 可計算時間規則，Domain.resign/finish 只能造成記憶體終局；皆無法單由宣告證明實際 HTTP 接線。Store.assessRooms 是公開執行評估的入口，參考 @Scheduled 的方法本身為套件範圍且依 online context，其每秒呼叫 Service 的實際啟用待驗。候選會修改結果的路徑包括兩席任一同步、落子、離房、B4 發訊及排程。Store 時間矩陣內以直接 Store 命令或直接評估作為唯一業務寫入，HTTP 與旅程保留傳輸與畫面。members、moves、savedGame 為 SELECT；B4 list 唯讀訊息。沒有以 sync 作首讀的案例。

#### Fixtures

| 名稱 | 內容及建立方式 | 最早可用 |
| --- | --- | --- |
| Store 時差空局 | Store 空局；依時序矩陣，在目標前先用合格原席經 Store.sync 補指定的最後在線時間，最後以 members 確認基準 | US1 DB-06 後 |
| HTTP 時差空局 | HTTP 空局；依時間矩陣，在目標前以 sync 建立相同的時差，並以 Store.members 讀基準 | US1 BE-30 後 |
| Store 連四 | Store 六手，A 第 7 手用新 O、原 G，下欄 1，首讀 connect_four / A | US1 DB-05 後 |
| 門檻前可續盤 | Store 一手或 HTTP 一手，A 的時間為 T。B 分別於 T+4、8、12、16、20、24、28 秒以目前層的 sync 續期。用 members 確認 A=T、B=T+28 秒。目標在 T+29.999999 秒 | US1 DB-06／BE-30 後 |

「時差」矩陣以目標時刻列 (A 的在線年齡, B 的在線年齡)。30 秒端點目標 T+30 秒，A=T；B 若在線，於 T+4、8、12、16、20、24、28 秒同步，故年齡 2；若暫離未到期，最後一次為 T+24 秒，故年齡 6；雙到期兩席停在 T，途中不送其他操作。5 秒矩陣在 T+4.999999 秒或 T+5 秒，B 於 T+2 秒同步。目標時間到達前不使用其他 seam 幫 A 回房。同期目標為當前合法手時，使用空盤、G、手數 1、欄 1，並以執行該手的席位作為先手。每列的目標操作生效後第一組觀測均依案例指定，不先同步。

#### DB-08 未達五秒時同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止同步以錯誤的在線門檻決定原席資格。
- **前置條件**：Fixture「Store 時差空局」，目標為 T+4.999999 秒，B 在 T+2 秒同步。
- **輸入**：sync(R,B 雜湊,目標 Clock)。
- **觀測通道**：回傳的房狀態與首讀 members(R)、savedGame(R)。
- **預期輸出**：playing、B 最後在線是當下。
- **必須不變**：A 最後在線 T、空局。
- **預期 Red**：回 paused。
- **需求依據**：FR-009、FR-010、US2-2

#### DB-09 恰五秒的原席同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止同步以錯誤的在線門檻決定原席資格。
- **前置條件**：Fixture「Store 時差空局」，目標為 T+5 秒，B 在 T+2 秒同步。
- **輸入**：sync(R,A 雜湊,目標 Clock)。
- **觀測通道**：回傳的房狀態與首讀 members(R)、savedGame(R)。
- **預期輸出**：playing、A 最後在線 T+5 秒。
- **必須不變**：B 最後在線 T+2 秒、原 G／先手。
- **預期 Red**：A 仍是 T 且回 paused。
- **需求依據**：FR-009、FR-010、US2-2

#### DB-10 到期前最後一微秒返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止同步以錯誤的在線門檻決定原席資格。
- **前置條件**：Fixture「門檻前可續盤」，目標為 T+29.999999 秒，B 在 T+28 秒同步。
- **輸入**：sync(R,A 雜湊,目標 Clock)。
- **觀測通道**：回傳的房狀態與首讀 members(R)、savedGame(R)。
- **預期輸出**：playing、A 續至 T+29.999999 秒；同一盤第 1 欄底為紅棋，下一手輪 B、第 2 手。
- **必須不變**：B 為 T+28 秒，保存的原棋步、原 G。
- **預期 Red**：A 被判到期且形成 B 勝。
- **需求依據**：FR-010、FR-011、US2-3

#### DB-11 一人返回而另一席仍暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止同步以錯誤的在線門檻決定原席資格。
- **前置條件**：Fixture「Store 時差空局」，目標為 T+6 秒，兩席在 T 後皆未同步。
- **輸入**：sync(R,A 雜湊,目標 Clock)。
- **觀測通道**：回傳的房狀態與首讀 members(R)、savedGame(R)。
- **預期輸出**：paused；A 續至 T+6 秒、B 仍為 T。
- **必須不變**：B 最後在線 T、原棋局與棋步。
- **預期 Red**：回 playing，B 仍暫離。
- **需求依據**：FR-010、FR-011、US2-3

#### DB-12 C49 同步套用到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members
- **意圖**：防止同步依更新過的資格做錯到期裁定。
- **前置條件**：Fixture「Store 時差空局」，T+30 秒年齡 (30,2)。
- **輸入**：由 A 執行 sync(R,原席雜湊,T+30 秒的 Clock)。
- **觀測通道**：同步回傳、首讀 savedGame(R)、members(R)。
- **預期輸出**：finished，timeout，B 勝；保存的棋局結果與勝方一致；時間：A、B 時間原值。
- **必須不變**：原 G 與原棋步序列。兩席時間不變。
- **預期 Red**：A 時間變成 T+30 秒。
- **需求依據**：FR-010、US2-4

#### DB-13 C50 同步套用到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members
- **意圖**：防止同步依更新過的資格做錯到期裁定。
- **前置條件**：Fixture「Store 時差空局」，T+30 秒年齡 (30,2)。
- **輸入**：由 B 執行 sync(R,原席雜湊,T+30 秒的 Clock)。
- **觀測通道**：同步回傳、首讀 savedGame(R)、members(R)。
- **預期輸出**：finished，timeout，B 勝；保存的棋局結果與勝方一致；時間：A 為 T；B 變為 T+30 秒。
- **必須不變**：原 G 與原棋步序列。A 的最後在線不變。
- **預期 Red**：仍在進行且未保存 B 勝。
- **需求依據**：FR-010、US2-4

#### DB-14 C51 同步套用到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members
- **意圖**：防止同步依更新過的資格做錯到期裁定。
- **前置條件**：Fixture「Store 時差空局」，T+30 秒年齡 (30,6)。
- **輸入**：由 A 執行 sync(R,原席雜湊,T+30 秒的 Clock)。
- **觀測通道**：同步回傳、首讀 savedGame(R)、members(R)。
- **預期輸出**：paused，in_progress，無勝方；保存的棋局結果與勝方一致；時間：兩席時間原值。
- **必須不變**：原 G 與原棋步序列。兩席時間不變。
- **預期 Red**：保存 A 勝或 A 被續期。
- **需求依據**：FR-010、US2-4

#### DB-15 C52 同步套用到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members
- **意圖**：防止同步依更新過的資格做錯到期裁定。
- **前置條件**：Fixture「Store 時差空局」，T+30 秒年齡 (30,6)。
- **輸入**：由 B 執行 sync(R,原席雜湊,T+30 秒的 Clock)。
- **觀測通道**：同步回傳、首讀 savedGame(R)、members(R)。
- **預期輸出**：finished，timeout，B 勝；保存的棋局結果與勝方一致；時間：A 為 T；B 變為 T+30 秒。
- **必須不變**：原 G 與原棋步序列。A 的最後在線不變。
- **預期 Red**：B 合格返回仍被判為離線等待。
- **需求依據**：FR-010、US2-4

#### DB-16 C53 同步套用到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members
- **意圖**：防止同步依更新過的資格做錯到期裁定。
- **前置條件**：Fixture「Store 時差空局」，T+30 秒年齡 (30,30)。
- **輸入**：由 A 及 B 各獨立資料列 執行 sync(R,原席雜湊,T+30 秒的 Clock)。
- **觀測通道**：同步回傳、首讀 savedGame(R)、members(R)。
- **預期輸出**：finished，void，無勝方；保存的棋局結果與勝方一致；時間：兩席時間皆為 T。
- **必須不變**：原 G 與原棋步序列。兩席時間不變。
- **預期 Red**：終局仍 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-17 到期後不改已確認連四

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、leave、assessRooms
- **意圖**：防止已保存終局被離開或時間裁定覆蓋。
- **前置條件**：Fixture「Store 連四」，各列新局；同步與定時列推至 T+31 秒，離房列時間 T+1 秒。
- **輸入**：同步列 A sync(R,A 雜湊,目標 Clock)；離房列 B leave(R,B 雜湊,O20,摘要,目標 Clock)；定時列 assessRooms(目標 Clock)。
- **觀測通道**：操作回傳後首讀 Store.savedGame(R)、Store.moves(G) 與 Store.members(R)。
- **預期輸出**：三列皆保留 connect_four、A 勝、七手；到期同步只讀既有終局，兩席時間保留。
- **必須不變**：棋局 ID、七手與原勝方；同步及定時列的兩席最後在線。
- **預期 Red**：定時後保存結果成 void。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-18 直接定時評估的保存效果

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.assessRooms、savedGame、members
- **意圖**：防止定時評估漏存應已成立的終局。
- **前置條件**：Fixture「Store 時差空局」，各列僅有公開評估交易為目標寫入。
- **輸入**：在 T+5 秒、年齡 (5,3) 執行 assessRooms；在 T+30 秒按 (30,2)、(30,6)、(30,30) 各執行 assessRooms(目標 Clock)。
- **觀測通道**：操作回傳後首讀 Store.savedGame(R)、Store.moves(G) 與 Store.members(R)。
- **預期輸出**：5 秒與 (30,6) 列首讀仍 in_progress、無勝方；(30,2) 保存 timeout、B 勝；(30,30) 保存 void、無勝方。
- **必須不變**：原棋步及兩席的基準最後在線時間。
- **預期 Red**：(30,2) 首讀仍 in_progress。
- **需求依據**：FR-009、FR-010、US2-4；5 秒列只驗尚未終局及無續期，暫停見 AJ-02 與風險。

#### DB-19 C43 期限下的當前席落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play、moves、savedGame、members
- **意圖**：防止暫離或到期下的合法手掩蓋獨立時間裁定。
- **前置條件**：Fixture「Store 時差空局」，於 T+5 秒 年齡 (5,3)，B 為當前席，空盤。
- **輸入**：由 B 呼叫 play(R,原席雜湊,O20,摘要,G,1,1,T+5 秒)，完成或回傳拒絕後立即首讀。
- **觀測通道**：Store 公開操作結果及首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：拒絕，棋局未終局。等待列在此 seam 驗無終局且未行棋。
- **必須不變**：原棋步為空；兩席最後在線均維持本列基準。
- **預期 Red**：仍新增第 1 手。
- **需求依據**：FR-005、FR-009、US2-2

#### DB-20 C56 期限下的當前席落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play、moves、savedGame、members
- **意圖**：防止暫離或到期下的合法手掩蓋獨立時間裁定。
- **前置條件**：Fixture「Store 時差空局」，於 T+30 秒 年齡 (30,2)，A 為當前席，空盤。
- **輸入**：由 A 呼叫 play(R,原席雜湊,O20,摘要,G,1,1,T+30 秒)，完成或回傳拒絕後立即首讀。
- **觀測通道**：Store 公開操作結果及首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：拒絕；保存 timeout、B 勝。等待列在此 seam 驗無終局且未行棋。
- **必須不變**：原棋步為空；兩席最後在線均維持本列基準。
- **預期 Red**：拒絕後首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-21 C57 期限下的當前席落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play、moves、savedGame、members
- **意圖**：防止暫離或到期下的合法手掩蓋獨立時間裁定。
- **前置條件**：Fixture「Store 時差空局」，於 T+30 秒 年齡 (30,2)，B 為當前席，空盤。
- **輸入**：由 B 呼叫 play(R,原席雜湊,O20,摘要,G,1,1,T+30 秒)，完成或回傳拒絕後立即首讀。
- **觀測通道**：Store 公開操作結果及首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：拒絕；保存 timeout、B 勝。等待列在此 seam 驗無終局且未行棋。
- **必須不變**：原棋步為空；兩席最後在線均維持本列基準。
- **預期 Red**：第 1 手已落盤。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-22 C58 期限下的當前席落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play、moves、savedGame、members
- **意圖**：防止暫離或到期下的合法手掩蓋獨立時間裁定。
- **前置條件**：Fixture「Store 時差空局」，於 T+30 秒 年齡 (30,6)，A 為當前席，空盤。
- **輸入**：由 A 呼叫 play(R,原席雜湊,O20,摘要,G,1,1,T+30 秒)，完成或回傳拒絕後立即首讀。
- **觀測通道**：Store 公開操作結果及首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：拒絕；未終局，仍需等 B。等待列在此 seam 驗無終局且未行棋。
- **必須不變**：原棋步為空；兩席最後在線均維持本列基準。
- **預期 Red**：裁成 B 勝。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-23 C59 期限下的當前席落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play、moves、savedGame、members
- **意圖**：防止暫離或到期下的合法手掩蓋獨立時間裁定。
- **前置條件**：Fixture「Store 時差空局」，於 T+30 秒 年齡 (30,6)，B 為當前席，空盤。
- **輸入**：由 B 呼叫 play(R,原席雜湊,O20,摘要,G,1,1,T+30 秒)，完成或回傳拒絕後立即首讀。
- **觀測通道**：Store 公開操作結果及首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：拒絕；未終局，仍需等 B。等待列在此 seam 驗無終局且未行棋。
- **必須不變**：原棋步為空；兩席最後在線均維持本列基準。
- **預期 Red**：當作 B 返回並續時。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-24 C60 期限下的當前席落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play、moves、savedGame、members
- **意圖**：防止暫離或到期下的合法手掩蓋獨立時間裁定。
- **前置條件**：Fixture「Store 時差空局」，於 T+30 秒 年齡 (30,30)，A 為當前席，空盤。
- **輸入**：由 A 呼叫 play(R,原席雜湊,O20,摘要,G,1,1,T+30 秒)，完成或回傳拒絕後立即首讀。
- **觀測通道**：Store 公開操作結果及首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：拒絕；保存 void、無勝方。等待列在此 seam 驗無終局且未行棋。
- **必須不變**：原棋步為空；兩席最後在線均維持本列基準。
- **預期 Red**：拒絕後首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-25 C62 離房的到期優先序

- **類型**：TDD Slice
- **介面／seam**：B3、D1–D3／Store.leave、savedGame、members
- **意圖**：防止離房錯用到期後的認輸資格。
- **前置條件**：Fixture「Store 時差空局」，於 T+30 秒年齡 (30,2)。
- **輸入**：A 呼叫 leave(R,原席雜湊,O20,摘要,T+30 秒的 Clock)。
- **觀測通道**：公開命令回傳及首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：拒絕且保存 timeout、B 勝；兩席仍在。
- **必須不變**：棋局 ID、原棋步及仍有效席的最後在線時間。
- **預期 Red**：只拒絕，首讀 in_progress。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-26 C63 離房的到期優先序

- **類型**：TDD Slice
- **介面／seam**：B3、D1–D3／Store.leave、savedGame、members
- **意圖**：防止離房錯用到期後的認輸資格。
- **前置條件**：Fixture「Store 時差空局」，於 T+30 秒年齡 (30,2)。
- **輸入**：B 呼叫 leave(R,原席雜湊,O20,摘要,T+30 秒的 Clock)。
- **觀測通道**：公開命令回傳及首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：離開、釋出 B 席且保存 timeout、B 勝。
- **必須不變**：棋局 ID、原棋步及仍有效席的最後在線時間。
- **預期 Red**：裁成 resignation、A 勝。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-27 C64 離房的到期優先序

- **類型**：TDD Slice
- **介面／seam**：B3、D1–D3／Store.leave、savedGame、members
- **意圖**：防止離房錯用到期後的認輸資格。
- **前置條件**：Fixture「Store 時差空局」，於 T+30 秒年齡 (30,6)。
- **輸入**：A 呼叫 leave(R,原席雜湊,O20,摘要,T+30 秒的 Clock)。
- **觀測通道**：公開命令回傳及首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：拒絕；兩席仍在，未終局而等 B。
- **必須不變**：棋局 ID、原棋步及仍有效席的最後在線時間。
- **預期 Red**：清除 A 席。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-28 C65 離房的到期優先序

- **類型**：TDD Slice
- **介面／seam**：B3、D1–D3／Store.leave、savedGame、members
- **意圖**：防止離房錯用到期後的認輸資格。
- **前置條件**：Fixture「Store 時差空局」，於 T+30 秒年齡 (30,6)。
- **輸入**：B 呼叫 leave(R,原席雜湊,O20,摘要,T+30 秒的 Clock)。
- **觀測通道**：公開命令回傳及首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：離開、釋出 B 席並保存 resignation、A 勝。
- **必須不變**：棋局 ID、原棋步及仍有效席的最後在線時間。
- **預期 Red**：以 B 暫離為由拒絕，無勝方。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-29 C66 離房的到期優先序

- **類型**：TDD Slice
- **介面／seam**：B3、D1–D3／Store.leave、savedGame、members
- **意圖**：防止離房錯用到期後的認輸資格。
- **前置條件**：Fixture「Store 時差空局」，於 T+30 秒年齡 (30,30)。
- **輸入**：A 呼叫 leave(R,原席雜湊,O20,摘要,T+30 秒的 Clock)。
- **觀測通道**：公開命令回傳及首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：拒絕且保存 void、無勝方；兩席仍在。
- **必須不變**：棋局 ID、原棋步及仍有效席的最後在線時間。
- **預期 Red**：形成 resignation 或仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-30 先落勝手或先認輸

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／Store.play、leave、savedGame
- **意圖**：防止後確認的命令覆蓋終局。
- **前置條件**：Fixture「Store 六手」，A 當前席，兩席均在線。離房者為 A、為 B 的兩組資料各以新局測下列三種順序。
- **輸入**：A play(R,A 雜湊,O20,摘要,G,7,1,T)；離房者 leave(R,該席雜湊,O21,摘要,T 的 Clock)。各組測落子先完成、離房先完成及同時提交。
- **觀測通道**：有序列在兩次提交間先讀 savedGame(R)，再於第二次完成後首讀；並送讀兩次回傳及最後 savedGame/moves。
- **預期輸出**：行棋先完成：7 手、connect_four、A 勝；離房先完成：6 手、resignation，A 離房組 B 勝，B 離房組 A 勝，後續不能落子。並送僅接受該組行棋先完成或離房先完成的完整結果，並核對第 7 手是否確認。
- **必須不變**：原六手及第一個完成的終局（順序列）。
- **預期 Red**：第一個首讀 A 已連四，第二次首讀變 B 因認輸獲勝。
- **需求依據**：FR-006、FR-008、FR-016、US2-1

#### BE-34 合法離房判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／leave、savedGame
- **意圖**：防止對局離房只有釋位而未裁定。
- **前置條件**：Fixture「HTTP 一手」。進行列兩席在線；暫停列讓 B 在 T+2 秒同步、T+5 秒已達 A 的暫離線，A 仍具資格。
- **輸入**：A 以原 Bearer 向 R 送 leave {operationId: O20}。
- **觀測通道**：回應後首讀 savedGame(R)、members(R)，再讓 B sync 取可見終局。
- **預期輸出**：兩列均 200、保存 resignation、B 勝；A 有效席消失；B 同步讀 finished，棋局無下一手。
- **必須不變**：已確認的一手、B 原身分；B 在首讀前的最後在線時間。
- **預期 Red**：A 已離房但 savedGame 仍 in_progress。
- **需求依據**：FR-008、FR-010、US2-1

#### BE-35 精確期限的 HTTP 同步資格

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止原席的到期同步被當成正常續期。
- **前置條件**：Fixture「HTTP 時差空局」，沿 DB-12–DB-16 五組同角色及在線時間；每列新房，T+30 秒送出。
- **輸入**：每列由 DB-12–DB-16 指定席位以原 Bearer 向 R 送 sync，無 body。
- **觀測通道**：原回應與完成後首讀 savedGame(R)、members(R)。
- **預期輸出**：各列 200，依序 finished/timeout、finished/timeout、paused/in_progress、finished/timeout、finished/void，勝方依原資料列；A 已到期時只讀等待或終局，canAct=false。B 合資格同步列僅續 B。
- **必須不變**：棋步、A 的期限與原身分。
- **預期 Red**：到期席收到 canAct=true 且時間被續到 T+30 秒。
- **需求依據**：FR-010、FR-011、US2-4

#### BE-36 精確期限的合法棋手被拒

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止 HTTP 的當前席以落子延長期限。
- **前置條件**：Fixture「HTTP 時差空局」，逐列重用 DB-19–DB-24 的目標時刻、年齡及當前席。
- **輸入**：當前席提供原 Bearer 及 {operationId: O20, gameId: G, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：HTTP 回應後首讀 savedGame、moves、members；不先做 sync。
- **預期輸出**：各列拒絕且無新增棋步；5 秒且在線 B 的列拒絕暫停中的落子；依序可讀棋局結果 in_progress、timeout/B、timeout/B、in_progress、in_progress、void。
- **必須不變**：兩席在線時間、原棋步與 G。
- **預期 Red**：C59 的 B 落子後最後在線變成 T+30 秒。
- **需求依據**：FR-005、FR-009、FR-010、US2-2、US2-4

#### BE-37 到期下 HTTP 離房的權限與結果

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止到期的席位仍能透過 HTTP 離房判認輸。
- **前置條件**：Fixture「HTTP 時差空局」，逐列重用 DB-25–DB-29 的時間與席位。
- **輸入**：指定席位用原 Bearer 送 {operationId: O20}。
- **觀測通道**：HTTP 回應與首讀 savedGame、members。
- **預期輸出**：依序拒絕並 timeout/B、成功且 timeout/B、拒絕且仍無終局、成功且 resignation/A、拒絕且 void。成功列釋出 B 席；拒絕列兩個席位仍在。
- **必須不變**：兩席原棋步、仍有效席的基準在線時間。
- **預期 Red**：C62 的到期 A 獲 200 且保存 resignation。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-38 房碼或他房憑證不能恢復

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止他人取得原席或棋局。
- **前置條件**：Fixture「HTTP 一手」；另從 V 的獨立頁建立另一房取原合法 Bearer。
- **輸入**：向 R 送 sync，第一列 Authorization 省略、手上只有房碼；第二列 V 提交他房 Bearer。
- **觀測通道**：各 HTTP 回應及首讀原房 Store.members(R)。
- **預期輸出**：第一列 401 UNAUTHORIZED，第二列 403 ROOM_FORBIDDEN；兩者均無原席、棋局或訊息。
- **必須不變**：原房席位集合、基準時間。
- **預期 Red**：用他房 Bearer 讀到 A 座位或原棋盤。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-39 重啟後原身分續局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／sync、savedGame、members
- **意圖**：防止服務重啟遺失最後確認棋局。
- **前置條件**：Fixture「門檻前可續盤」的 HTTP 版本，A 的一手已確認。
- **輸入**：於 T+28 秒 B 同步後停止服務，保留測試資料庫，在相同業務時間重新啟動；T+29.999999 秒由 A 以原 Bearer 向原 R 送 sync。
- **觀測通道**：重啟前的首讀基準與重啟後首次 sync 回包。
- **預期輸出**：200，原 R、A 席、G、紅棋在欄 1 底、moveCount=1、turnNumber=2、輪 B、in_progress。
- **必須不變**：原房、兩席、第一手落點及先手。
- **預期 Red**：重啟後回空盤、不同 G 或無權。
- **需求依據**：FR-011、FR-015、US2-3

#### AJ-02 離線後原頁返回或等到裁定

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／對局、重整、等待重連；B2、B3
- **意圖**：防止離線後棋局無法在原頁續接或顯示逾時結果。
- **前置條件**：Fixture「雙頁一手」。兩列均以原頁、一手及原 B 回合開始，逐列用新局。控制業務時鐘逐段推進，B 至少每 4 業務秒確認一次在線，借由已收到的同步回應確認進度。
- **輸入**：
  1. A 最後同步成功後隔離 A 的頁面對本機服務的連線，保持 B 可同步。
  2. 將業務時間推到 A 最後在線後恰 5 秒，令 B 同步；嘗試操作第 2 欄。
  3. 返回列在 A 的第 29 秒恢復網路並重整 A 原頁；逾時列到第 30 秒仍隔離 A，B 持續在線並同步。
  4. 返回列等兩頁呈現後由 B 下第 2 欄；逾時列讓 A 恢復網路並重整原頁。
- **觀測通道**：原雙頁的等待、盤面、手數、座位、回合與終局畫面。
- **預期輸出**：
  1. 最後確認的一手可見，B 的原回合保留。
  2. 顯示「等待重連」且不可落子，兩頁已確認盤面無新增棋子。
  3. 返回列 A 恢復原席、紅棋仍在欄 1 底且輪 B；逾時列 B 看到自己獲勝、對手重連已逾時，棋盤停止操作。
  4. 返回列兩頁看到第 2 手、輪 A；逾時列 A 回到原身分時同見 B 勝且盤面仍一手。
- **必須不變**：首次確認的棋子、原房及原席身分。
- **預期 Red**：A 在第 29 秒返回後為新座位或盤面歸零。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3、US2-4

#### FE-07 畫面確認認輸

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離開房間、認輸終局
- **意圖**：防止對手無法辨識已確認的認輸。
- **前置條件**：Fixture「雙頁一手」。
- **輸入**：A 點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：B 的結果文字、棋盤、手數及欄位。
- **預期輸出**：B 看見「小華獲勝。小明已認輸」，欄位停用。
- **必須不變**：第 1 手的位置和手數。
- **預期 Red**：B 仍看到可操作的棋盤。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### Seams

| 介面 | 公開 seam | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| B4、D4 | POST 訊息，GET 訊息 | 實際成員權限、提交後的訊息順序與字串、重啟讀回 | 未發現公開 Store/Service 聊天宣告，無法直接跑無 HTTP 的聊天交易 |
| B3、D2、D3 | sync 作使用者恢復入口，Store.savedGame/moves/members 作獨立觀測 | 恢復盤面、結果、回合與在線時間；辨認聊天是否更動棋步 | 背景評估與發訊競相寫入時，後讀無法識別提交者 |
| F4 | 房內聊天與房外提示 | 兩頁共同順序、原文文字與房外無資料 | GET 的交易與訊息如何保存 |

可用入口依 B4 OpenAPI；research §3 的 Service/Store 宣告均沒有聊天方法。B3 sync、Store.sync、Store.play、Store.leave、Store.assessRooms、其 HTTP 或排程觸發，可替房間評估時間，無法替原成員執行發訊／讀訊；Domain.evaluate/checkIn 也無聊天、授權及提交。GET 只讀訊息，savedGame/moves/members 用於時間與棋局首讀。B4 HTTP 於對應案實作後可用。

#### Fixtures

| 名稱 | 內容及建立方式 | 最早可用 |
| --- | --- | --- |
| HTTP 一則 | HTTP 一手，A 用 send {operationId: O20, messageText: 好}，由 B 以 list 讀得第 1 則 | US3 BE-40 後 |
| HTTP 兩則與一手 | HTTP 一則，B 用 send {operationId: O21, messageText: 輪到我}，取得第 2 則 | US3 BE-40 後 |
| HTTP 已聊天終局 | HTTP 兩則與一手，之後按欄 2,1,2,1,2,1 輪流落到第七手，A 勝 | US3 BE-40 後 |

#### BE-40 公開讀寫保留原文與發訊者

- **類型**：TDD Slice
- **介面／seam**：B4、D4／send、list
- **意圖**：防止合法席位的訊息回包成功但無法依序讀回。
- **前置條件**：Fixture「HTTP 雙席／HTTP 一手／HTTP 連四」，各列新房。
- **輸入**：A 送 {operationId: O20, messageText: 好}；B 另送 {operationId: O21, messageText: 輪到我}。每次回應後先由對手讀 list；最後兩人各讀一次。
- **觀測通道**：HTTP 回應；由仍有權成員先 GET messages，接著用 Store.savedGame(R)、moves(G（有棋局時）)、members(R) 讀取，觀測前不送 sync。
- **預期輸出**：兩次 200，首則 sequenceNumber=1、小明、好，次則=2、小華、輪到我；兩席讀到完全相同的兩筆及順序；棋盤與回合按各列保持原值。
- **必須不變**：等候房無棋局；對局一手及當前輪次；終局七手、connect_four 與 A 勝。
- **預期 Red**：收據成功，但 GET 缺少第二則或次序相反。
- **需求依據**：FR-012、FR-015、US3-1

#### BE-41 聊天碼位上界可用

- **類型**：TDD Slice
- **介面／seam**：B4、D4／send、list
- **意圖**：防止以 UTF-16 單元誤算聊天上限。
- **前置條件**：Fixture「HTTP 一則」，各列獨立。
- **輸入**：B 送 {operationId: O21, messageText: 連續 99 個或 100 個 U+1F642 🙂}，無空格。
- **觀測通道**：HTTP 回應；由仍有權成員先 GET messages，接著用 Store.savedGame(R)、moves(G（有棋局時）)、members(R) 讀取，觀測前不送 sync。
- **預期輸出**：兩列均 200，第 2 筆的 messageText 逐碼位與輸入相同且無截短。
- **必須不變**：原序號 1 的訊息與既有棋步／輪次。
- **預期 Red**：100 個 🙂 被回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013

#### BE-42 超出 100 碼位拒發

- **類型**：TDD Slice
- **介面／seam**：B4／send、list
- **意圖**：防止不合規訊息增加清單。
- **前置條件**：Fixture「HTTP 一則」。
- **輸入**：B 以原 Bearer 送 {operationId: O21, messageText: 101 個 U+1F642 🙂}。
- **觀測通道**：HTTP 回應；由仍有權成員先 GET messages，接著用 Store.savedGame(R)、moves(G（有棋局時）)、members(R) 讀取，觀測前不送 sync。
- **預期輸出**：400 MESSAGE_TOO_LONG，GET 恰為原有的一則。
- **必須不變**：原訊息完整值、序號及原棋局。
- **預期 Red**：回 200 且 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-43 純空白拒發

- **類型**：TDD Slice
- **介面／seam**：B4／send、list
- **意圖**：防止不合規訊息增加清單。
- **前置條件**：Fixture「HTTP 一則」。
- **輸入**：B 以原 Bearer 送 {operationId: O21, messageText: 兩個 U+0020 空格}。
- **觀測通道**：HTTP 回應；由仍有權成員先 GET messages，接著用 Store.savedGame(R)、moves(G（有棋局時）)、members(R) 讀取，觀測前不送 sync。
- **預期輸出**：400 MESSAGE_BLANK，GET 恰為原有的一則。
- **必須不變**：原訊息完整值、序號及原棋局。
- **預期 Red**：回 200 且 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-44 房外查不到訊息

- **類型**：TDD Slice
- **介面／seam**：B4、B3／list、sync
- **意圖**：防止房外讀取路徑洩漏內容。
- **前置條件**：Fixture「HTTP 一則」；V 持自己另一房的有效 Bearer。
- **輸入**：V 對 R 各送 GET messages 與 POST sync，無 body。
- **觀測通道**：訪客兩個回應的完整資料及 A 的 list。
- **預期輸出**：皆 403 ROOM_FORBIDDEN，無房間快照或任何訊息；A 仍讀到序號 1。
- **必須不變**：已存在的訊息清單。
- **預期 Red**：V 任一回應出現「好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-45 房外不能送訊息

- **類型**：TDD Slice
- **介面／seam**：B4／send、list
- **意圖**：防止房外寫入破壞原訊息順序。
- **前置條件**：Fixture「HTTP 一則」；V 使用獨立 Bearer。
- **輸入**：V 向 R 送 {operationId: O22, messageText: 插話}。
- **觀測通道**：HTTP 回應；由仍有權成員先 GET messages，接著用 Store.savedGame(R)、moves(G（有棋局時）)、members(R) 讀取，觀測前不送 sync。
- **預期輸出**：403 ROOM_FORBIDDEN，A 仍只讀到原一則。
- **必須不變**：原訊息與所屬席、序號。
- **預期 Red**：拒絕後 A 仍讀到「插話」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-46 同訊息一次確認

- **類型**：TDD Slice
- **介面／seam**：B4、D4／send、list
- **意圖**：防止重播產生第二筆訊息。
- **前置條件**：Fixture「HTTP 一則」，每種重播方式獨立。
- **輸入**：B 送 {operationId: O21, messageText: 輪到我} 兩次，並送列同時提交，遺失列在首請求確認後丟棄客戶端回包再送。
- **觀測通道**：兩次命令回應及兩席 GET。
- **預期輸出**：兩回應皆 200，原收據及其 message.sequenceNumber=2 一致；GET 恰有原序號 1 和唯一序號 2。
- **必須不變**：既有序號 1 的完整訊息。
- **預期 Red**：重播後 GET 出現序號 3 的「輪到我」。
- **需求依據**：FR-012、FR-016

#### BE-47 並送不同訊息仍有共同順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／send、list
- **意圖**：防止並行發訊分配相同序號。
- **前置條件**：Fixture「HTTP 一則」。
- **輸入**：A 用 O22 傳「甲」，B 用 O23 傳「乙」，同時向同房送。
- **觀測通道**：兩個命令回應；兩席各讀 GET。
- **預期輸出**：兩次 200，兩新訊息序號集合恰為 {2,3}，各自對應原送件席與文字，兩席皆以 1,2,3 讀取。
- **必須不變**：原序號 1 的訊息與原棋步。
- **預期 Red**：兩次回包都回序號 2，或兩席同序號讀到不同文字。
- **需求依據**：FR-012、FR-016、US3-1

#### BE-48 聊天亦遵守操作 ID 的範圍

- **類型**：TDD Slice
- **介面／seam**：B4、D1／send、list
- **意圖**：防止聊天命令繞過相同身分的收據衝突。
- **前置條件**：Fixture「HTTP 一則」，每個資料列獨立。
- **輸入**：A 使用 O20 改訊息為「改字」；另一列 A 使用其建房 O1 傳「改用命令」。
- **觀測通道**：HTTP 回應；由仍有權成員先 GET messages，接著用 Store.savedGame(R)、moves(G（有棋局時）)、members(R) 讀取，觀測前不送 sync。
- **預期輸出**：各 409 OPERATION_CONFLICT；原一則維持，沒有新訊息。
- **必須不變**：原序號 1 的完整值及原棋局。
- **預期 Red**：POST 200 且 GET 多一則。
- **需求依據**：FR-016

#### BE-49 重啟後讀回訊息及既定終局

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D2、D4／list、sync、savedGame
- **意圖**：防止重啟遺失訊息或既定終局。
- **前置條件**：Fixture「HTTP 已聊天終局」，所有命令於固定 T 確認。
- **輸入**：在 T+1 秒用同一資料庫停啟服務，原席 A、B 各先 list，接著各 sync。
- **觀測通道**：原訊息基準、存續的 savedGame、兩席 GET 與 sync 回應。
- **預期輸出**：原訊息順序 1 小明「好」、2 小華「輪到我」不變；同 R、原兩席、原 G、七手及 connect_four/A。
- **必須不變**：兩則原文字、暱稱、序號及棋步、結果。
- **預期 Red**：重啟後 GET 為空，或 sync 得到 in_progress。
- **需求依據**：FR-015、SC-004、US3-1

#### BE-50 C82 期限下發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／send、list、Store.savedGame、members
- **意圖**：防止聊天使用錯誤的期限資格。
- **前置條件**：Fixture「HTTP 時差空局」，T+30 秒年齡 (30,2)；初始訊息空，事前讀保存的棋局和成員時間。
- **輸入**：A 用原 Bearer 送 {operationId: O20, messageText: 好}。
- **觀測通道**：回應後首讀 savedGame(R)、members(R)、moves(G)，再以仍有會籍原席 GET。其他客戶端從前提至首讀無寫入。
- **預期輸出**：拒發（403），訊息清單仍空；保存 timeout、B 勝。仍無終局的列只驗 in_progress 與無勝方；保存的期限結果於首讀比較。
- **必須不變**：兩席在線時間、原 G 及原棋步。
- **預期 Red**：出現序號 1 或首讀仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-013、FR-016；B4 sendMessage

#### BE-51 C83 期限下發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／send、list、Store.savedGame、members
- **意圖**：防止聊天使用錯誤的期限資格。
- **前置條件**：Fixture「HTTP 時差空局」，T+30 秒年齡 (30,2)；初始訊息空，事前讀保存的棋局和成員時間。
- **輸入**：B 用原 Bearer 送 {operationId: O20, messageText: 好}。
- **觀測通道**：回應後首讀 savedGame(R)、members(R)、moves(G)，再以仍有會籍原席 GET。其他客戶端從前提至首讀無寫入。
- **預期輸出**：200，sequenceNumber=1，小華、好；保存 timeout、B 勝。仍無終局的列只驗 in_progress 與無勝方；保存的期限結果於首讀比較。
- **必須不變**：兩席在線時間、原 G 及原棋步。
- **預期 Red**：200 卻看不到已保存的 B 勝。
- **需求依據**：FR-010、FR-012、FR-013、FR-016；B4 sendMessage

#### BE-52 C84 期限下發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／send、list、Store.savedGame、members
- **意圖**：防止聊天使用錯誤的期限資格。
- **前置條件**：Fixture「HTTP 時差空局」，T+30 秒年齡 (30,6)；初始訊息空，事前讀保存的棋局和成員時間。
- **輸入**：A 用原 Bearer 送 {operationId: O20, messageText: 好}。
- **觀測通道**：回應後首讀 savedGame(R)、members(R)、moves(G)，再以仍有會籍原席 GET。其他客戶端從前提至首讀無寫入。
- **預期輸出**：拒發（403），仍無訊息與終局。仍無終局的列只驗 in_progress 與無勝方；保存的期限結果於首讀比較。
- **必須不變**：兩席在線時間、原 G 及原棋步。
- **預期 Red**：留下 A 安排的訊息。
- **需求依據**：FR-010、FR-012、FR-013、FR-016；B4 sendMessage

#### BE-53 C85 期限下發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／send、list、Store.savedGame、members
- **意圖**：防止聊天使用錯誤的期限資格。
- **前置條件**：Fixture「HTTP 時差空局」，T+30 秒年齡 (30,6)；初始訊息空，事前讀保存的棋局和成員時間。
- **輸入**：B 用原 Bearer 送 {operationId: O20, messageText: 好}。
- **觀測通道**：回應後首讀 savedGame(R)、members(R)、moves(G)，再以仍有會籍原席 GET。其他客戶端從前提至首讀無寫入。
- **預期輸出**：200，sequenceNumber=1，小華、好；仍無終局。仍無終局的列只驗 in_progress 與無勝方；保存的期限結果於首讀比較。
- **必須不變**：兩席在線時間、原 G 及原棋步。
- **預期 Red**：把發訊當成 B 返回並裁 B 勝。
- **需求依據**：FR-010、FR-012、FR-013、FR-016；B4 sendMessage

#### BE-54 C86 期限下發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／send、list、Store.savedGame、members
- **意圖**：防止聊天使用錯誤的期限資格。
- **前置條件**：Fixture「HTTP 時差空局」，T+30 秒年齡 (30,30)；初始訊息空，事前讀保存的棋局和成員時間。
- **輸入**：A 用原 Bearer 送 {operationId: O20, messageText: 好}。
- **觀測通道**：回應後首讀 savedGame(R)、members(R)、moves(G)，再以仍有會籍原席 GET。其他客戶端從前提至首讀無寫入。
- **預期輸出**：拒發（403），保存 void、無勝方。仍無終局的列只驗 in_progress 與無勝方；保存的期限結果於首讀比較。
- **必須不變**：兩席在線時間、原 G 及原棋步。
- **預期 Red**：回拒絕但首讀仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-013、FR-016；B4 sendMessage

#### BE-55 發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3／send、Store.members
- **意圖**：防止一般聊天誤更新最後在線。
- **前置條件**：Fixture「HTTP 一手」，兩席最後在線 T；目標 T+1 秒。
- **輸入**：B 送 {operationId: O20, messageText: 好}。
- **觀測通道**：回應及首讀 Store.members(R)、savedGame(R)，其後 B 自己 list。
- **預期輸出**：200，序號 1 是 B 的「好」。
- **必須不變**：兩席仍為 T，原棋盤及棋局不變。
- **預期 Red**：B 的最後在線變成 T+1 秒。
- **需求依據**：FR-010、FR-012

#### BE-56 唯讀聊天不得續期或改棋局

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／list、Store.savedGame、members
- **意圖**：防止訊息查詢同時寫入在線或棋局狀態。
- **前置條件**：Fixture「HTTP 一則」，令 A 停在 T；B 在 T+4、8、12、16、20、24、28 秒同步。於 T+29.999999 秒首讀保存的棋局及兩席時間，之後不送其他用戶命令。
- **輸入**：T+30 秒由仍有權限的 B 送 GET messages，無 body。
- **觀測通道**：GET 回應與首讀 savedGame(R)、members(R)、moves(G)；排程可能競先裁定。
- **預期輸出**：200、仍是序號 1 的「好」。B 最後在線為 T+28 秒。若時間裁定已發生，首讀保存資料無法辨認是否由 GET 觸發；規格要求 GET 自身不裁定。
- **必須不變**：兩席最後在線與原棋步。
- **預期 Red**：B 最後在線變成 T+30 秒；若有獨立控制或寫入者證據，GET 寫入終局亦為 Red。
- **需求依據**：FR-010、FR-012、listMessages

#### AJ-03 房內互傳、房外零則及重整

- **類型**：Acceptance Journey
- **介面／seam**：F2–F4／聊天與原頁重整；B3、B4
- **意圖**：防止原頁重整破壞兩位玩家的聊天順序。
- **前置條件**：Fixture「雙頁一手」。訪客 V 用獨立頁與獨立 Bearer，只有房碼可見。
- **輸入**：
  1. A 在聊天輸入「<b>將軍</b>」並傳送。
  2. B 輸入「輪到我」並傳送。
  3. V 以自己的 Bearer 對 R 讀取清單並發送「插話」，同時查看其訪客頁。
  4. B 在原頁重整，A 仍留在同房。
- **觀測通道**：兩頁可見的聊天、DOM 文字內容、訪客 HTTP 回應與頁面、棋盤與回合。
- **預期輸出**：
  1. 兩頁首則皆是小明及字面 <b>將軍</b>，內容呈文字且無新增 b 元素。
  2. 兩頁皆依次讀到小明的原字串、小華的「輪到我」。
  3. 讀寫均拒絕，訪客頁可讀的該房訊息為 0；房內仍恰兩則。
  4. B 原座、原紅棋、1 手、同一 B 回合；兩個房內頁一致保持原訊息文字、暱稱與順序。
- **必須不變**：傳訊及重整前後原棋步、手數與輪替。
- **預期 Red**：重整後兩則訊息次序對調，或訪客能讀到任一則。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-08 聊天欄驗證提示

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止聊天表單吞掉無效內容而無回饋。
- **前置條件**：Fixture「雙頁一手」；A 先傳「好」並確認兩頁皆可見。
- **輸入**：B 分別輸入兩個半形空格、101 個「好」，再按「傳送」，各用新頁狀態。
- **觀測通道**：B 可見提示、輸入草稿與兩頁訊息清單。
- **預期輸出**：分別「請輸入訊息」與「訊息最多 100 字」。
- **必須不變**：原草稿及兩頁原有的單筆訊息。
- **預期 Red**：超長輸入被清除且沒有錯誤提示。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| 需求 | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 本機前景雙頁，落子確認後 2 秒內同步棋步與回合 | 單次可判定的 TDD Slice | FE-06 | 規格未要求統計比例；以成功確認為計時起點 |

## 需求涵蓋

| 需求／情境 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | DB-01、BE-01、BE-03、BE-31、BE-32、AJ-01、FE-01 |
| FR-002 | US1 | DB-02、BE-03、BE-04、BE-05、BE-07、BE-13、FE-01 |
| FR-003 | US1 | DB-03、DB-04、BE-08、BE-09、BE-10、AJ-01 |
| FR-004 | US1 | BE-15、BE-30、AJ-01、FE-02、FE-03、FE-06 |
| FR-005 | US1 | DB-05、BE-15、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-26、BE-27、DB-19、DB-20、DB-21、DB-22、DB-23、DB-24、BE-36 |
| FR-006 | US1 | BE-23、BE-24、BE-25、BE-26、AJ-01、DB-30 |
| FR-007 | US1 | DB-07、BE-12、BE-13 |
| FR-008 | US2 | DB-17、DB-25、DB-26、DB-27、DB-28、DB-29、DB-30、BE-34、BE-37、FE-07 |
| FR-009 | US2 | DB-08、DB-09、DB-18、DB-19、BE-36、AJ-02 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-20、DB-21、DB-22、DB-23、DB-24、DB-25、DB-26、DB-27、DB-28、DB-29、BE-34、BE-35、BE-36、BE-37、AJ-02、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、BE-56 |
| FR-011 | US2 | BE-29、DB-10、DB-11、BE-35、BE-38、BE-39、AJ-02 |
| FR-012 | US3 | BE-40、BE-41、BE-46、BE-47、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、BE-56、AJ-03 |
| FR-013 | US3 | BE-41、BE-42、BE-43、BE-44、BE-45、BE-50、BE-51、BE-52、BE-53、BE-54、AJ-03、FE-08 |
| FR-014 | US3 | AJ-03 |
| FR-015 | US1–US3 | DB-01、DB-02、DB-04、DB-05、DB-06、BE-01、BE-15、BE-23、BE-39、BE-40、BE-49、AJ-03 |
| FR-016 | US1–US3 | BE-02、BE-06、BE-07、BE-10、BE-11、BE-14、BE-16、BE-17、BE-27、BE-28、BE-29、BE-33、DB-17、DB-25、DB-26、DB-27、DB-28、DB-29、DB-30、BE-37、BE-38、BE-45、BE-46、BE-47、BE-48、BE-50、BE-51、BE-52、BE-53、BE-54 |
| FR-017 | US1 | FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-06 |
| SC-001 | US1 | AJ-01 |
| SC-002 | US1 | FE-06 |
| SC-003 | US1 | BE-16 |
| SC-004 | US2、US3 | BE-49、AJ-03 |
| SC-005 | US3 | BE-44、BE-45、AJ-03 |
| US1-1 | US1 | BE-01、BE-03、AJ-01 |
| US1-2 | US1 | BE-04、BE-05、BE-07、BE-13、FE-01 |
| US1-3 | US1 | DB-03、BE-08、BE-09、BE-10、AJ-01 |
| US1-4 | US1 | BE-15、BE-30、AJ-01、FE-02、FE-03、FE-06 |
| US1-5 | US1 | BE-18、BE-19、BE-21、BE-22、BE-26 |
| US1-6 | US1 | BE-23、BE-24、BE-25、AJ-01 |
| US1-7 | US1 | DB-07、BE-12、BE-13 |
| US1-8 | US1 | FE-04、FE-05 |
| US2-1 | US2 | DB-30、BE-34、FE-07 |
| US2-2 | US2 | DB-08、DB-09、DB-19、BE-36、AJ-02 |
| US2-3 | US2 | DB-10、DB-11、BE-38、BE-39、AJ-02 |
| US2-4 | US2 | DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-20、DB-21、DB-22、DB-23、DB-24、DB-25、DB-26、DB-27、DB-28、DB-29、BE-35、BE-36、BE-37、AJ-02 |
| US3-1 | US3 | BE-40、BE-47、BE-49、AJ-03 |
| US3-2 | US3 | BE-42、BE-43、BE-44、BE-45、AJ-03、FE-08 |
| US3-3 | US3 | AJ-03 |

只有瀏覽器組檢查 FR-014、FR-017、FR-018、SC-001、SC-002、NFR-001，因斷言依 DOM、既有模式入口、兩頁操作與可見時間；後端只負責對應合約的可見資料。FR-005、FR-007、FR-016、SC-003 的非法請求、釋位及收據交易由後端組驗證，瀏覽器旅程走合法操作與其可見結果，並送、精確排序和獨立首讀在後端重現。

## 風險與未涵蓋

- **到期命令的寫入歸因**：BE-35–BE-37、BE-50–BE-54 使用原 HTTP 角色及即時首讀，驗證回應、保存狀態與無續期。online 排程可先裁定，其他請求已排除；凍結時鐘不足以停用排程。DB-12–DB-29 在無 HTTP context 隔離同類 Store 交易，可辨認 Store 命令的保存。這些 Store 案不證明 HTTP 必經同一交易。聊天缺少已知可在無排程環境單獨執行的公開同效入口，因此 B4 自行完成回應前裁定仍無歸因證據。要證明需能隔離排程並保留真實 HTTP 授權、同一交易及首讀，或可公開查證每次保存的提交者與順序。
- **暫停的保存、實際排程與 GET**：DB-18 的 5 秒與仍等待資料列可證明沒有終局、沒有續期。members/moves/savedGame 無房間 status，不能單獨證明 paused 已提交；sync、合約下的其他評估命令又會改寫結果。DB-19、DB-21–DB-23、DB-27、BE-50–BE-54 的等待分支同受這個觀測限制。AJ-02 仍驗暫停與拒絕的頁面／HTTP 效果。每秒排程是否接線、是否取得同一業務時鐘、是否由該定時評估保存暫停，須有實際啟用證據與不改變狀態的首讀或可辨識寫入者的紀錄。BE-56 可驗 GET 不續期；排程能獨立寫終局，需相同控制或寫入者證據才能判定 GET 是否誤觸發裁定。
- **離房者在線時間**：C67、DB-25–DB-29 與 BE-34/BE-37 可驗釋位、時序裁定及留下席位的時間。members 明確只讀有效席位，離房者的時間未能觀測。需有涵蓋已釋位成員的公開唯讀結果。
- **資料存取部分失敗**：C70 的設計需維持交易回滾和原時間。公開 Connections 宣告可供連線，但來源未證明可在目標寫入已開始、提交前的指定點注入故障。未宣稱覆蓋部分寫入回滾。需可重現的故障點與可首讀的提交結果，再證明下次評估依原時間。
- **收據的可見範圍**：BE-02 可證明所有重播回應及可定位到的身分／房間一致；現有公開入口無法列舉所有物理房間來查不可達的孤立列。能讀到的同房席位及收據使用公開接口驗證。BE-17、DB-30 並送列只驗合法結果集合，有序列以明列完成點及中間首讀為依據。
- **參考宣告與合約細節**：合約的 RoomSnapshot / Receipt 比提供的 Service 摘錄多 canAct、聊天收據等內容，HTTP 案以合約為準，完整接線待驗。兩條以上拒絕原因同時成立時，斷言規範列出的拒絕效果，避免憑文件缺項自行定超前優先序，特別是 BE-27、BE-31/32、BE-36。錯誤的精確中文句子只從 UI 計畫採用。沒有既有人機策略或難度規格，FE-04 僅驗兩模式入口與合法走棋。
- **證據狀態**：服務、遷移、可操控的 Clock 以及雙頁隔離均待實作或執行驗證。此初稿是步驟 5 產出，尚未做步驟 6 的逐情境反查或執行測試。
