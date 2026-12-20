# 四子棋線上雙人對戰測試規劃草稿

## 測試範疇

- 納入固定選案的准入、準備、行棋、同步與離開、斷線續局、聊天、原身分授權、持久化、重送及競合。案例標題保留 [選案摘要](selected.md) 的 C 編號。
- 不納入對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單，依規格範圍排除。指定中斷點及排程失敗注入見風險。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3 O1/O5、§4–5 | US1 | 雙頁 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2、§3 O2、§4–5 | US1 | 雙頁 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3 O3、§4–5 | US2 | 雙頁 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3 O4、§4–5 | US3 | 雙頁 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom、joinRoom、markReady | US1、US3 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove、Move、GameSnapshot | US1、US2、US3 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage、listMessages、Message | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML D1、操作收據鍵 | US1、US2、US3 | 資料庫 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML D2、唯一棋局及手數 | US1、US2、US3 | 資料庫 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML D3、UTC 微秒 | US2、US3 | 資料庫 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML D4、房內序號 | US3 | 資料庫 |

來源：[介面盤點](project/specs/001-connect-four-online/plan.md#系統介面盤點)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[DBML](project/specs/001-connect-four-online/data/data-model.dbml)、[UI](project/specs/001-connect-four-online/ui/plan.md)。

## 測試組

| 組別 | 介面 | 層級與待實作執行命令 |
| --- | --- | --- |
| 資料庫 | D1–D4 | JUnit 5、Testcontainers MySQL 8.4，`mvn -f connect-four/backend/pom.xml -Ponline-tests verify`。D4 由 HTTP 傳送及查詢驗證真庫。 |
| 後端 | B1–B4 | Spring Boot Test 真 HTTP，同一 Maven verify；純棋規在同一建置以 JUnit 5 呼叫公開領域方法。 |
| 雙頁 | F1–F4 | Playwright Chromium，`npm --prefix connect-four/frontend run test:e2e`，待應用及指令實作。 |

來源：[技術研究 §1–4](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[參考 POM](project/reference/connect-four/backend/pom.xml)。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房間、雙席、棋局與已確認棋步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 從已確認棋步、雙席及原憑證建立續局基準。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 依賴房內會籍、原身分恢復、期限及保存的棋局。 |

## 測試資料與環境

- **隔離**。每案及表列變體從全新遷移的 MySQL 8.4 庫開始。需重啟時沿用該案資料庫與時鐘，只重啟後端。Store 案遷移後先關閉 HTTP context 再建立前提，使用公開連線來源建立 Store；首讀前只有指定命令執行。HTTP 案用個別隔離服務實例。瀏覽器實測用隔離測試埠 8194、5194，每位玩家各用獨立瀏覽器情境，原頁重整保留該頁身分。
- **時間與先手**。UTC 基準 T = `2026-12-13T00:00:00Z`。小明為 A、小華為 B、小美為 C。固定 A 先手，只有雙席準備的另一組固定 B 先手。用公開同步建立個別最後在線時間，之後只推進受控時鐘。時間案將 A、B 的基準與命令時點明列。非時間案把時鐘留在 T。
- **身分與識別**。每人使用獨立高熵 Bearer；Store 以同一人的憑證雜湊執行。HTTP 的房間 R、房碼 K、會員及棋局 G 均從前置回應取得。Store 准入預配 UUID、測試房碼及成員 ID，後續以提交的識別為準。以 O1、O2… 表示請求端各自分配的有效且不同 UUID；重送或衝突特別標註沿用。Store 使用對應操作、目標與輸入的 32 位元組摘要；同一輸入使用同一摘要，衝突使用相異摘要。
- **觀測**。HTTP 檢查回應，接著在任何後續同步之前讀指定的 Store 或 GET 訊息。Store 首讀採 `members(R)`、`savedGame(R)`、`moves(G)`（分別讀有效席位、完整已保存棋局、依手數排序的落子）。保留基準值供事前事後比較。時間案的 HTTP context 含可能啟用的定時評估。單一時鐘值及唯讀首查可證明觀測時狀態，寫入歸因須使用同前提的獨立 Store 案。
- **輸入記法**。HTTP 路徑以下以 `/api/online/rooms` 為根；`R/moves(A,O1,G,2,1)` 表示 A 的 Bearer 與 body `{operationId:O1,gameId:G,turnNumber:2,columnNumber:1}`。ready、leave body 為 `{operationId}`，sync 無 body，messages 的 POST 用 `{operationId,messageText}`。Store 採對應公開方法及其宣告參數，帶入房間、身分雜湊、操作 UUID、摘要及指定時間（`sync/leave/assessRooms` 使用 Clock）。欄序按手數遞增，由指定先手交替，每手用新 UUID，等待前手確認。

能力來源：[研究 §3–4](project/specs/001-connect-four-online/research.md)、[公開 Store 宣告及讀取實作](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)、[公開領域宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java.txt)、[公開服務宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java.txt)、[環境摘錄](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java)、[排程摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)。

## 測試案例

### 比對方式

「同一」指對應識別值相等。「原值／維持」按案前取樣逐欄比較，棋盤依 6×7 的 42 格、棋步與訊息依序列逐項比較。筆數、手數、成員數是精確計數。「無」對應清單長度 0、缺少條目或合約所定 null，以欄位描述為準。持久時計至微秒。「僅一筆」依成功回傳和唯讀讀回同時判斷。時間差使用同一單調計時來源，2 秒含等於。指定畫面文字比對原文，其他提示比對指出的欄位或原因。收據逐欄比對，房間快照依當時的同房狀態另比；末手終局的下一手及行棋者均為 null。

### US1 與朋友從建房玩到終局

#### Seams

| 公開邊界 | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| Store registerRoom、joinRoom、ready、leave；members、savedGame | D1、D2 | 准入、釋位、準備、收據衝突的持久效果 | HTTP 驗證與提示 |
| Store play；moves、savedGame | D2 | 唯一棋步與終局保存 | 回應格式與畫面 |
| 建房、加入、ready、moves、sync、leave 的 POST | B1、B2、B3 | Bearer、收據、房與盤的快照 | 寫入者歸因及使用者畫面 |
| OnlineRoom.play／snapshot | B2 | 重力及四種方向、滿盤判定 | 憑證、傳輸及交易 |
| 模式選單、等候頁、鍵盤或欄按鈕及結果 | F1、F2 | 流程、同步、版本保護及樣式 | 潛在持久化偏差 |

#### Fixtures

| 名稱 | 建立方式 | 最早可用 |
| --- | --- | --- |
| 小明的等候房 | A 以「小明」及 O1 建房，取得 R、K 及紅席。Store 走 registerRoom，HTTP 走根路徑 POST。 | Store US1 DB01；HTTP US1 BE01 |
| 小明與小華的雙席房 | 在「小明的等候房」由 B 以「小華」、K、O2 加入，記錄兩席。 | Store US1 DB02；HTTP US1 BE02 |
| 小明先手空盤 | 雙席各以新 UUID 準備，保留 G，固定 A 先手；瀏覽器從建房表單操作。 | Store US1 DB07；HTTP US1 BE06；雙頁 US1 AJ01 |
| 小明已在欄 1 下一手 | 從空盤由 A 落第 1 手於欄 1，得到 R、G、已確認紅棋及 B 的第 2 手。 | Store US1 DB12；HTTP US1 BE09；雙頁 US1 AJ01 |
| 七手直連四 | 從空盤下 `1,2,1,2,1,2,1`，小明勝，僅保留已確認原結果。 | Store US1 DB13；HTTP 與雙頁 US1 AJ01 |
| 六手直連四前一手 | 從空盤下 `1,2,1,2,1,2`，下一手輪 A。 | Store US1 DB13；HTTP 與雙頁 US1 AJ01 |

#### DB01 建房只建立原席（C01、C02）

- **類型**：TDD Slice
- **介面／seam**：D1／registerRoom、members
- **意圖**：防止建房只建立原席的規則遭破壞。
- **前置條件**：環境「隔離」「時間與先手」
- **輸入**：A 以「小明」、R、預配 K、A 的會員識別、O1 在 T 建房；原參數重播一次
- **觀測通道**：兩次 Admission；members(R)
- **預期輸出**：第一次回有效房和紅席，兩次房、會員和收據相同；members 為 A 一席
- **必須不變**：首次確認的房碼與 A 席位
- **預期 Red**：原 UUID 重播取得另一房或另一會員
- **需求依據**：FR-001、FR-015、FR-016。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB02 加入只分配原空席（C01、C07）

- **類型**：TDD Slice
- **介面／seam**：D1／joinRoom、members
- **意圖**：防止加入只分配原空席的規則遭破壞。
- **前置條件**：小明的等候房
- **輸入**：B 以 K、「小華」、O2 在 T 加入後重播
- **觀測通道**：兩次 Admission；members(R)
- **預期輸出**：同原收據、同一 R 與 B 黃席，恰為 A、B 兩席
- **必須不變**：A 紅席和原 K
- **預期 Red**：重播產生另一會員或失去黃席
- **需求依據**：FR-002、FR-015、FR-016。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB03 滿房保留兩席（C03）

- **類型**：TDD Slice
- **介面／seam**：D1／joinRoom、members
- **意圖**：防止滿房保留兩席的規則遭破壞。
- **前置條件**：小明與小華的雙席房
- **輸入**：C 以 K、「小美」、O3 在 T 加入
- **觀測通道**：加入結果；members(R)
- **預期輸出**：拒絕房滿
- **必須不變**：有效席位名單為 A、B
- **預期 Red**：C 擠掉 B 或加成第三席
- **需求依據**：FR-002、US1-2。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB04 競爭最後一席只提交一人（C06）

- **類型**：TDD Slice
- **介面／seam**：D1／joinRoom、members
- **意圖**：防止競爭最後一席只提交一人的規則遭破壞。
- **前置條件**：小明的等候房
- **輸入**：B、C 分別以 K、「小華」O2、「小美」O3 競爭；兩呼叫各自完成後才讀
- **觀測通道**：兩次結果及 members(R)
- **預期輸出**：恰一人取得黃席，另一人被拒；唯一新席屬成功者
- **必須不變**：A 紅席
- **預期 Red**：兩呼叫均取得有效席
- **需求依據**：FR-002、FR-016。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB05 跨房競爭同一收據鍵只提交一次（C09）

- **類型**：TDD Slice
- **介面／seam**：D1／joinRoom、members
- **意圖**：防止跨房競爭同一收據鍵只提交一次的規則遭破壞。
- **前置條件**：小明的等候房及 C 以「小美」另建的等候房 K2
- **輸入**：B 以相同身分、O7、暱稱「小華」同時加入 K、K2，各自目標摘要；重播勝方輸入
- **觀測通道**：兩房 members、原結果與重播
- **預期輸出**：僅一房增加 B；另一請求衝突；勝方收據逐欄相同
- **必須不變**：兩房原房主
- **預期 Red**：兩房各增加 B
- **需求依據**：FR-002、FR-016。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB06 單席準備保持等候（C10）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／ready、members、savedGame
- **意圖**：防止單席準備保持等候的規則遭破壞。
- **前置條件**：小明的等候房
- **輸入**：A 於 T 以 O3 準備
- **觀測通道**：成員及首讀 savedGame
- **預期輸出**：A.ready=true；無棋局
- **必須不變**：A 原會員和紅席
- **預期 Red**：單人準備即保存棋局
- **需求依據**：FR-003。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB07 雙席準備只提交一局（C11）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／ready、savedGame
- **意圖**：防止雙席準備只提交一局的規則遭破壞。
- **前置條件**：小明與小華的雙席房
- **輸入**：A O3、B O4 準備；另一房兩席同時送各自準備；兩組分別固定抽到 A 與 B
- **觀測通道**：members、savedGame、兩次結果
- **預期輸出**：兩席皆準備；各房一個 G，棋步空、in_progress、勝方空；先手為各組指定席
- **必須不變**：兩席身分
- **預期 Red**：第二席完成後仍無棋局或產生不同 G
- **需求依據**：FR-003、FR-015、FR-016、US1-3。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB08 開局後準備沿用原局（C12）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／ready、savedGame
- **意圖**：防止開局後準備沿用原局的規則遭破壞。
- **前置條件**：小明先手空盤
- **輸入**：B 重播 O4，再以 O5 準備
- **觀測通道**：兩次回傳和 savedGame
- **預期輸出**：同操作回原收據；新操作仍指向 G
- **必須不變**：G、先手及空盤
- **預期 Red**：再準備改變棋局識別
- **需求依據**：FR-003、FR-016。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB09 等候房離開先清準備再補位（C13）

- **類型**：TDD Slice
- **介面／seam**：D1／leave、members、joinRoom
- **意圖**：防止等候房離開先清準備再補位的規則遭破壞。
- **前置條件**：小明與小華的雙席房；A O3 準備
- **輸入**：B O4 離開，先讀 members；C O5 用 K 加入
- **觀測通道**：兩次 members 與加入結果
- **預期輸出**：首讀只 A，且 ready=false；C 之後取得 B 釋出的有效席
- **必須不變**：A 識別與 K
- **預期 Red**：B 已離席但首讀 A.ready=true
- **需求依據**：FR-007、US1-7。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB10 最後一人離開使房碼失效（C14）

- **類型**：TDD Slice
- **介面／seam**：D1／leave、members、joinRoom
- **意圖**：防止最後一人離開使房碼失效的規則遭破壞。
- **前置條件**：小明的等候房
- **輸入**：A O3 離開，B 用 K、「小華」、O4 加入
- **觀測通道**：離開及加入結果、members
- **預期輸出**：無有效席；原 K 拒絕加入
- **必須不變**：無，最後席被釋出
- **預期 Red**：B 取得已關房席位
- **需求依據**：FR-007、US1-7。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB11 離場重播沿用原收據（C15）

- **類型**：TDD Slice
- **介面／seam**：D1／leave、members
- **意圖**：防止離場重播沿用原收據的規則遭破壞。
- **前置條件**：小明與小華的雙席房
- **輸入**：B 以 O3 離開兩次
- **觀測通道**：兩次收據、members
- **預期輸出**：回原離開收據，僅釋 B 席
- **必須不變**：A 席
- **預期 Red**：第二次回傳不同收據或釋 A 席
- **需求依據**：FR-007、FR-016。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB12 合法落子使用欄內最低空格（C17）

- **類型**：TDD Slice
- **介面／seam**：D2／play、moves、savedGame
- **意圖**：防止合法落子使用欄內最低空格的規則遭破壞。
- **前置條件**：小明先手空盤；本案先由 A 以第 1 手欄 1 確認基準
- **輸入**：B 以 O6、G、第 2 手、欄 1 於 T 落子
- **觀測通道**：首讀 moves 與 savedGame，對照 Played
- **預期輸出**：兩筆棋步為 (1,1)、(2,1)；B 落底起第 2 列，輪 A 第 3 手
- **必須不變**：G、先手、首手
- **預期 Red**：第二顆落到第 3 列或未保存第 2 手
- **需求依據**：FR-004、FR-005、FR-015、US1-4。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB13 終局後落子保留既有結果（C30）

- **類型**：TDD Slice
- **介面／seam**：D2／play、savedGame
- **意圖**：防止終局後落子保留既有結果的規則遭破壞。
- **前置條件**：小明先手空盤；在案內下欄序 1,2,1,2,1,2,1
- **輸入**：B 以 O12、G、第 8 手、欄 2 落子
- **觀測通道**：拒絕結果與 savedGame 首讀
- **預期輸出**：拒絕落子；仍只有七手，connect_four、勝方 A
- **必須不變**：完整七手序、G、勝方
- **預期 Red**：讀到第八手或勝方被清除
- **需求依據**：FR-005、FR-006、FR-016、US1-5。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB14 同操作重播只提交一手（C22、C80）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／play、moves
- **意圖**：防止同操作重播只提交一手的規則遭破壞。
- **前置條件**：小明先手空盤
- **輸入**：A 以 O5、G、第 1 手、欄 1 確認；另組在提交之後丟棄客戶端收到的回應；A 原參數重播
- **觀測通道**：收據與 moves 首讀
- **預期輸出**：原棋步的收據維持；只有 (1,1)，輪 B 第 2 手
- **必須不變**：G、先手、首次裁定
- **預期 Red**：新增第二手或回合跳回 A
- **需求依據**：FR-005、FR-016、SC-003。來源 DBML D1–D2、HTTP 對應端點的操作敘述。

#### DB15 不同操作同一手只提交一筆（C23）

- **類型**：TDD Slice
- **介面／seam**：D2／play、moves
- **意圖**：防止不同操作同一手只提交一筆的規則遭破壞。
- **前置條件**：小明先手空盤
- **輸入**：A 以 O5、O6 競爭 G 第 1 手，欄 1、2
- **觀測通道**：兩個命令結果及 moves 首讀
- **預期輸出**：恰一手成功，保存欄等於成功回傳；輪 B 第 2 手
- **必須不變**：G、先手
- **預期 Red**：兩案都確認或棋步數成 2
- **需求依據**：FR-005、FR-016、SC-003。來源 DBML D1–D2、HTTP 對應端點的操作敘述。
#### BE01 建房重播回最初收據（C01、C02、C80）

- **類型**：TDD Slice
- **介面／seam**：B1／POST 根路徑
- **意圖**：防止建房重播回最初收據的規則遭破壞。
- **前置條件**：環境「隔離」及 A 的 Bearer
- **輸入**：A 送 {operationId:O1,nickname:小明} 兩次；另組丟棄首次已提交回應後重送
- **觀測通道**：HTTP 與 members 首讀
- **預期輸出**：兩次 201；收據、R、K、A 的 ID 相同；房碼非空且一席，回應無憑證
- **必須不變**：首建紅席
- **預期 Red**：重播回另一房碼或會員
- **需求依據**：FR-001、FR-015、FR-016、US1-1。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE02 加入重播回最初收據（C07、C80）

- **類型**：TDD Slice
- **介面／seam**：B1／POST join
- **意圖**：防止加入重播回最初收據的規則遭破壞。
- **前置條件**：小明的等候房
- **輸入**：B 送 {operationId:O2,code:K,nickname:小華} 兩次；另組首次確認回應丟棄後重送
- **觀測通道**：HTTP 與 members 首讀
- **預期輸出**：兩次 201，同一收據、R、B 的黃席；恰兩席
- **必須不變**：A 原席
- **預期 Red**：重播成第三席或回失敗
- **需求依據**：FR-001、FR-002、FR-016。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE03 滿房有明確拒絕（C03、C06）

- **類型**：TDD Slice
- **介面／seam**：B1／POST join
- **意圖**：防止滿房有明確拒絕的規則遭破壞。
- **前置條件**：雙席房；競爭組改從小明的等候房起跑
- **輸入**：雙席房由 C O3 送 K 與「小美」；競爭組 B O2、C O3 分別送 K 與各自暱稱
- **觀測通道**：HTTP、members 首讀
- **預期輸出**：滿房組為 409 ROOM_FULL；競爭組一個 201、另一個 409 ROOM_FULL；黃席屬成功者
- **必須不變**：原滿房組兩席；競爭組 A 的席
- **預期 Red**：C 收到 201 並擠掉 B
- **需求依據**：FR-002、FR-016、US1-2。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE04 未知房碼不可加入（C04）

- **類型**：TDD Slice
- **介面／seam**：B1／POST join
- **意圖**：防止未知房碼不可加入的規則遭破壞。
- **前置條件**：隔離庫未分配 ZZ99ZZ
- **輸入**：B 送 {operationId:O2,code:ZZ99ZZ,nickname:小華}
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND
- **必須不變**：無，該碼無房
- **預期 Red**：201 並回一個席位
- **需求依據**：FR-002、US1-2。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE05 重用收據鍵不得改原意圖（C08、C09）

- **類型**：TDD Slice
- **介面／seam**：B1／POST 根路徑、join、ready
- **意圖**：防止重用收據鍵不得改原意圖的規則遭破壞。
- **前置條件**：A O1 在 R 建房；第二組 B O2 用 K 加入 R，另有 C 的等候房 K2
- **輸入**：A 以 O1 改暱稱「小明二」；A O1 在 R 改送 ready（A 已有原房權限）；B O2 改用 K2；競爭組同一 B、O2 同送 K、K2
- **觀測通道**：HTTP、兩房 members 首讀、原請求的重播收據
- **預期輸出**：修改各為 409 OPERATION_CONFLICT；競爭組恰一個 201、另一個 409 OPERATION_CONFLICT
- **必須不變**：原成功收據及原操作的席；輸方房無 B
- **預期 Red**：改目標後兩房都有 B
- **需求依據**：FR-016。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE06 準備需原席且只開一局（C10、C11、C12、C82）

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST ready、sync
- **意圖**：防止準備需原席且只開一局的規則遭破壞。
- **前置條件**：小明的等候房
- **輸入**：B 用自己的 Bearer、O3 嘗試 ready；A O4 準備；B O2 成功入房後以新 O5 準備，再以 O5 與 O6 各送一次
- **觀測通道**：每次 HTTP、savedGame 首讀及兩席 sync
- **預期輸出**：未入房 403 ROOM_FORBIDDEN；A 單席準備無 G；B 入房並準備後回 200、雙席原 ID、同 G、42 格空、同先手；後續準備保留 G
- **必須不變**：A 的位；開局後保留 G、先手及空盤
- **預期 Red**：未入房即標成已準備，或重送建第二局
- **需求依據**：FR-003、FR-016、US1-3。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE07 等候房離開收據反映釋位（C13、C14、C15）

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST leave、join
- **意圖**：防止等候房離開收據反映釋位的規則遭破壞。
- **前置條件**：雙席房，A O3 已準備；末席組用單席房
- **輸入**：B O4 離開並重播，首讀 members 後由 C O5 用 K 補位；末席組 A O4 離開後 B O5 用原 K 加入
- **觀測通道**：HTTP、members（先於補位）
- **預期輸出**：離開及重播 200，回原收據且重播 room=null；首讀 A 未準備且 C 可補位；末席組原 K 回 404 ROOM_NOT_FOUND
- **必須不變**：雙席組 A 的席與原 K
- **預期 Red**：補位前 A.ready 仍 true 或關房碼可加入
- **需求依據**：FR-007、FR-016、US1-7。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE08 未開局不可落子（C16）

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止未開局不可落子的規則遭破壞。
- **前置條件**：小明的等候房，尚無棋局
- **輸入**：A O5 送一個未分配 UUID、第 1 手、欄 1
- **觀測通道**：HTTP、savedGame 首讀
- **預期輸出**：409 GAME_UNAVAILABLE；無保存棋局
- **必須不變**：A 原席與等待狀態（members 及後續快照）
- **預期 Red**：200 且出現棋局或棋步
- **需求依據**：FR-003、FR-005。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE09 合法落子回傳正確棋步和輪次（C17）

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止合法落子回傳正確棋步和輪次的規則遭破壞。
- **前置條件**：小明先手空盤；先用 A 第 1 手欄 1 建基準
- **輸入**：R/moves(B,O6,G,2,1)
- **觀測通道**：HTTP、moves 及 savedGame
- **預期輸出**：200，receipt.move 為第 2 手、欄 1、從底第 2 列、黃；room.game 為 2 手、輪 A 第 3 手；保存兩步
- **必須不變**：底列欄 1 的紅棋、G 與先手
- **預期 Red**：回應第 2 列卻只保存首手
- **需求依據**：FR-004、FR-005、FR-015、US1-4。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE10 錯誤玩家落子保持原局（C18）

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止錯誤玩家落子保持原局的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手
- **輸入**：R/moves(A,O6,G,2,2)
- **觀測通道**：HTTP，先 savedGame 再同步核對盤面
- **預期輸出**：409 WRONG_TURN
- **必須不變**：原盤、棋步、輪 B 第 2 手與結果
- **預期 Red**：A 取得第 2 手
- **需求依據**：FR-005、US1-5。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE11 舊棋局或手數保持原局（C19）

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止舊棋局或手數保持原局的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手；另一組另建有效棋局 G2
- **輸入**：分別送 R/moves(B,O6,G,1,2) 及 R/moves(B,O6,G2,2,2)
- **觀測通道**：HTTP，先 savedGame 再同步
- **預期輸出**：兩組 409 STALE_TURN
- **必須不變**：原盤、棋步、第 2 手及結果
- **預期 Red**：舊手數或其他棋局的棋步被保存
- **需求依據**：FR-005、US1-5。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE12 滿欄保持原局（C20）

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止滿欄保持原局的規則遭破壞。
- **前置條件**：小明先手空盤，欄 3 交替下滿六手
- **輸入**：R/moves(A,O12,G,7,3)
- **觀測通道**：HTTP，先 savedGame 再同步
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：六步、輪 A 第 7 手、原棋盤與結果
- **預期 Red**：新增第 7 手或覆蓋欄 3 既有棋
- **需求依據**：FR-005、US1-5。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE13 界外欄位保持原局（C21）

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止界外欄位保持原局的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手
- **輸入**：R/moves(B,O6,G,2,0) 及重置後欄 8
- **觀測通道**：HTTP，先 savedGame 再同步
- **預期輸出**：兩組 400 INVALID_COLUMN
- **必須不變**：原盤、棋步、下一手及結果
- **預期 Red**：回 200 並新增鉤到界內的棋步
- **需求依據**：FR-005、US1-5。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE14 終局拒絕第八手（C30）

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止終局拒絕第八手的規則遭破壞。
- **前置條件**：小明先手空盤，用 HTTP 下 1,2,1,2,1,2,1 取得終局
- **輸入**：R/moves(B,O12,G,8,2)
- **觀測通道**：HTTP、savedGame 首讀
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：七手與 connect_four／A
- **預期 Red**：回 200 或保存第八手
- **需求依據**：FR-005、FR-006、US1-5。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE15 重送和同手競爭回應對應唯一棋步（C22、C23、C80）

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止重送和同手競爭回應對應唯一棋步的規則遭破壞。
- **前置條件**：小明先手空盤，每個變體用獨立房
- **輸入**：A 對 G 第 1 手欄 1 重送同一 O5（另組丟棄首次確認），競爭組同手欄 1 與欄 2 用 O5、O6
- **觀測通道**：HTTP、moves 首讀、之後同步
- **預期輸出**：同 O5 的 200 和收據相同；不同 O 的競爭僅一個 200，另案 409 STALE_TURN 或 WRONG_TURN，兩者均為合約拒絕且以實際驗證順序為準；唯一一手與成功欄相符，輪 B 第 2 手
- **必須不變**：G、原先手
- **預期 Red**：兩個不同欄皆獲確認或保存兩手
- **需求依據**：FR-005、FR-016、SC-003。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE16 橫向與兩斜向連四（C25、C26、C27）

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止橫向與兩斜向連四的規則遭破壞。
- **前置條件**：環境「隔離」「時間與先手」，以 G、A 紅及 B 黃建立規則物件
- **輸入**：三組欄序 1,7,2,7,3,6,4；2,3,3,4,5,4,4,2,5,5,5；6,5,5,4,3,4,4,6,3,3,3。每步傳當前成員、1 起手數及欄
- **觀測通道**：每步 Move、snapshot
- **預期輸出**：終手前皆 in_progress；第 7/11/11 手分別落 (欄,列)=(4,1)/(5,4)/(3,4)，皆 connect_four、A 勝、無下一手
- **必須不變**：各前面棋步的格位
- **預期 Red**：斜線滿四仍為 in_progress
- **需求依據**：FR-005、FR-006、US1-6。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE17 無連四的滿盤為和局（C28）

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止無連四的滿盤為和局的規則遭破壞。
- **前置條件**：環境「時間與先手」；以 G、A 紅及 B 黃建立規則物件
- **輸入**：欄序 5,4,6,1,5,7,1,4,2,2,3,5,7,3,2,4,4,1,4,1,3,2,6,3,4,3,3,5,2,6,6,2,7,5,5,1,1,7,6,6,7,7
- **觀測通道**：每手 snapshot
- **預期輸出**：第 41 手仍進行；第 42 手 B 落 (7,6)，滿盤、draw，無勝方、無下一手
- **必須不變**：前 41 顆位置
- **預期 Red**：第 42 手後仍有下一手或判任一方勝
- **需求依據**：FR-005、FR-006、US1-6。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。

#### BE18 最後一格連四優先（C29）

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止最後一格連四優先的規則遭破壞。
- **前置條件**：環境「時間與先手」；以 G、A 紅及 B 黃建立規則物件
- **輸入**：欄序 1,2,2,2,5,4,4,3,3,5,2,3,5,7,4,2,2,5,3,4,6,5,3,3,6,5,4,1,1,4,1,1,7,6,7,1,7,7,7,6,6,6
- **觀測通道**：每手 snapshot
- **預期輸出**：第 41 手仍進行；第 42 手 B 落 (6,6)，滿盤、connect_four、B 勝、無下一手
- **必須不變**：前 41 顆位置
- **預期 Red**：滿盤判 draw 蓋掉 B 的連四
- **需求依據**：FR-005、FR-006、US1-6。來源 OpenAPI paths、Receipt、RoomSnapshot 與 GameSnapshot。
#### AJ01 從建房到七手直連四（C01、C24、C35）

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、房間、欄按鈕、結果；B1、B2、B3／真 HTTP 回應與同步。
- **意圖**：防止雙方從建房至終局的畫面分歧。
- **前置條件**：環境「隔離」「時間與先手」。兩個前景頁、均連線、無額外延遲。
- **輸入**：
  1. A 選「線上雙人」，填「小明」，按「建立房間」。
  2. B 選「線上雙人」，填「小華」和 A 頁取得的 K，按「加入房間」。
  3. A、B 各按「準備」。
  4. A、B 確認前一手後交替選欄 1、2、1、2、1、2、1。
- **觀測通道**：兩頁房碼、暱稱、欄按鈕、盤面、手數、回合與結果；每手記成功確認與對手同時可見該棋步和新回合／終局的時間差。
- **預期輸出**：
  1. A 看到 K、自己的紅席及「等待朋友加入」。
  2. 兩頁顯示同一 K、紅小明黃小華及各自座位。
  3. 兩頁各顯示同一 42 格空盤，僅 A 可選欄。
  4. 每手的盤面、已確認手數及輪次相同，輪到者才有可用欄；每手觀測差 ≤ 2 秒。第七手的欄 1 從底起四紅、欄 2 三黃，兩頁顯示「小明獲勝」並鎖盤。
- **必須不變**：入房後的 R、K、原席；開局後 G；各確認棋子的格位。
- **預期 Red**：第七手兩頁勝方不同、非當前玩家可落子，或對手需超過 2 秒才見到該手及新回合。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、US1-1、US1-3、US1-4、US1-6、SC-001、SC-002。UI §3–5、OpenAPI playMove／syncRoom。

#### FE01 入房缺欄位提示指向原欄（C05）

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人表單
- **意圖**：防止入房缺欄位提示指向原欄的規則遭破壞。
- **前置條件**：環境「隔離」，首頁
- **輸入**：填兩個空格按「建立房間」；另組填「小華」且留空房碼按「加入房間」
- **觀測通道**：表單及入房畫面
- **預期輸出**：各顯示「請輸入暱稱」及「請輸入房碼」，仍停在表單
- **必須不變**：各組已填入的其他欄位
- **預期 Red**：提示錯指另一欄，或進入等候房
- **需求依據**：FR-001。來源 UI §2–5、OpenAPI RoomSnapshot 及收據語意。

#### FE02 同房晚到同步不回退盤面（C31）

- **類型**：TDD Slice
- **介面／seam**：F2／原房畫面與 sync 回應
- **意圖**：防止同房晚到同步不回退盤面的規則遭破壞。
- **前置條件**：小明先手空盤；延後同一 R 的舊同步回應；新版至少多一手
- **輸入**：A 欄 1 確認；讓 B 先呈現新版，再交付曾保留的舊盤回應
- **觀測通道**：B 畫面版本所對應盤面、手數、回合及欄控
- **預期輸出**：交付舊盤後仍顯示欄 1 底紅、1 手、輪到 B
- **必須不變**：已顯示的新盤與回合
- **預期 Red**：舊同步使畫面回到 0 手
- **需求依據**：FR-004、US1-4。來源 UI §2–5、OpenAPI RoomSnapshot 及收據語意。

#### FE03 晚到命令收據不能回退同房快照（C32）

- **類型**：TDD Slice
- **介面／seam**：F2／房內命令與同步回應
- **意圖**：防止晚到命令收據不能回退同房快照的規則遭破壞。
- **前置條件**：小明先手空盤；延後 A 欄 1 的命令回應，B 透過真同步取得該手
- **輸入**：B 確認欄 2；A 先透過 sync 看見兩手，再收到欄 1 的舊命令回應（含原收據）
- **觀測通道**：A 的盤面、手數、欄控及回傳收據
- **預期輸出**：A 顯示兩手，輪 A 第 3 手；收據仍確認首手
- **必須不變**：最新棋子、手數、回合
- **預期 Red**：只留下首手，畫面變回等待對手
- **需求依據**：FR-004、FR-016、US1-4。來源 UI §2–5、OpenAPI RoomSnapshot 及收據語意。

#### FE04 其他房回應不能取代目前房（C83）

- **類型**：TDD Slice
- **介面／seam**：F1、F2／離開後入新房及延遲回應
- **意圖**：防止其他房回應不能取代目前房的規則遭破壞。
- **前置條件**：雙頁的原等候房，已保留其一次 sync 回應
- **輸入**：A 按「離開房間」後從「線上雙人」建立新房，以「小明」建房；新房已顯示後交付原房回應
- **觀測通道**：畫面 K、新房原席及等候狀態
- **預期輸出**：仍顯示新 K、新 R 對應席與「等待朋友加入」
- **必須不變**：新房快照及房碼
- **預期 Red**：畫面顯示原房 K
- **需求依據**：FR-004、US1-4。來源 UI §2–5、OpenAPI RoomSnapshot 及收據語意。

#### FE05 同機雙人仍可走棋（C33）

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人入口
- **意圖**：防止同機雙人仍可走棋的規則遭破壞。
- **前置條件**：環境「隔離」，首頁
- **輸入**：按「同機雙人」，紅下欄 1、黃下欄 2
- **觀測通道**：棋盤及輪替
- **預期輸出**：欄 1 紅、欄 2 黃，下一手紅
- **必須不變**：首手紅棋
- **預期 Red**：模式無法進入或兩手同色
- **需求依據**：FR-017、US1-8。來源 UI §2–5、OpenAPI RoomSnapshot 及收據語意。

#### FE06 人機對戰仍可走棋（C33）

- **類型**：TDD Slice
- **介面／seam**：F1／人機對戰入口
- **意圖**：防止人機對戰仍可走棋的規則遭破壞。
- **前置條件**：環境「隔離」，首頁
- **輸入**：按「人機對戰」；到玩家可操作時選欄 1，等電腦完成合法一步
- **觀測通道**：棋盤、席位、欄控
- **預期輸出**：玩家與電腦席可讀；雙方各完成一手，電腦行棋時停用操控
- **必須不變**：玩家已確認棋格
- **預期 Red**：玩家下後電腦永不回手或電腦回合仍可操作
- **需求依據**：FR-017、US1-8。來源 UI §2–5、OpenAPI RoomSnapshot 及收據語意。

#### FE07 線上棋盤與欄控制可辨識（C34）

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤失去指定的視覺辨識與鍵盤操作。
- **前置條件**：小明先手空盤
- **輸入**：A 鍵盤聚焦第 1 欄並啟動，B 再選欄 2
- **觀測通道**：頁面計算樣式、文字名稱、鍵盤及盤面
- **預期輸出**：背景 #0B1630，棋盤 #15294B，棋色 #F76472/#FFD15C，字體系統 sans-serif；欄可聚焦，座位與棋盤可用文字分辨；棋子出現在所選欄
- **必須不變**：兩席的名稱與顏色對應
- **預期 Red**：欄不可聚焦或兩色不可區別
- **需求依據**：FR-018、US1-8。來源 UI §2–5、OpenAPI RoomSnapshot 及收據語意。

#### FE08 和局畫面鎖盤（C28）

- **類型**：TDD Slice
- **介面／seam**：F2／兩頁棋盤及結果
- **意圖**：防止和局畫面鎖盤的規則遭破壞。
- **前置條件**：小明先手空盤
- **輸入**：兩頁依 BE17 的 42 手和局欄序輪流落子
- **觀測通道**：兩頁棋盤、結果與欄控制
- **預期輸出**：42 格都滿、兩頁「和局」、所有欄停用
- **必須不變**：前 41 手格位
- **預期 Red**：任一頁顯示勝方或仍可落子
- **需求依據**：FR-006、US1-6。來源 UI §2–5、OpenAPI RoomSnapshot 及收據語意。

### US2 離線後在期限內續局

#### Seams

| 公開邊界 | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| Store.play、leave、sync、assessRooms；members、savedGame | D1、D2、D3 | 在隔離時鐘及首讀下比較各角色的棋步、會籍、最後在線與裁定 | HTTP Bearer、運輸和畫面；純等待的持久房況無唯讀入口 |
| POST sync、moves、leave；OnlineRoomService.sync、play、leave | B2、B3 | HTTP 組原憑證授權、實際回應及可見結果；服務公開宣告保留同操作的候選 | 現有接線證據不足以在服務層獨立排程或證明提交者 |
| OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot | B2、B3 | 可驗時間、行棋及終局計算 | 原憑證、會籍更新及交易提交 |
| 離開、原頁重整、兩頁等候及裁定 | F3 | 原座位與盤面、等待提示及鎖盤 | 排程與命令先後、誰寫入 |

對時間條件，先讀 members/savedGame，HTTP 回應、Store 命令回傳及領域記憶體快照分別提供不同證據。同步、定時評估、具資格的落子／離場／發訊均可能讓裁定生效；時間推進固定資格。隔離 Store 案重現同角色的合法 tokenHash、回合、目標、時間與命令輸入，HTTP 案證明資格與可見結果。領域操作可以計算結果，提交與資格以原整合或直接 Store 觀測為準。競合案例取證均在後續同步前。

#### Fixtures

| 名稱 | 建立方式 | 最早可用 |
| --- | --- | --- |
| 一席暫離 | 從一手棋局最後在線 A=T、B=T+4 秒（B 原憑證 sync）；推到 T+5 秒。保留欄 1 紅棋，輪 B。 | Store US2 DB04；HTTP US2 BE04 |
| 期限房 | 從小明已在欄 1 下一手；於 T 以 A、B 原憑證各同步，之後只讓指定席同步。依下表建立相對時間；有效輪換至 A 的組另由 B 在 T 下欄 2 第 2 手。 | Store US2 DB06；HTTP US2 BE04 |
| 兩席暫離 | 從一手房，A、B 同步於 T，T+5 秒後兩席無同步；在 T+10 秒安排指定的第一位返回。 | Store US2 DB07；HTTP US2 BE05 |

時間資料均為與 T 的秒數差。表中一次前置同步附近均未到 30 秒。B 最後在線為 28 的組，前置同步只讓 B 返回並已讀出成為在線；A 的期限仍從 0 起算。

| 房況 | A 最後在線 | B 最後在線 | 目標時點 | 目標前提 |
| --- | ---: | ---: | ---: | --- |
| Q4 | 0 | 4 | 4.999999 | 兩席在線 |
| Q5 | 0 | 4 | 5 | A 暫離、B 在線 |
| QR | 0 | 28 | 29.999999 | A 暫離仍可回、B 在線 |
| QE | 0 | 28 | 30 | A 到期、B 在線 |
| QW | 0 | 10 | 30 | A 到期、B 暫離且還能返回 |
| QD | 0 | 10 | 40 | A、B 均到期 |

#### DB01 有效離場保存認輸（C36）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／leave、savedGame、members
- **意圖**：防止有效離場保存認輸的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手；仍為 T
- **輸入**：A O7 原雜湊 leave(R)，讀回前無同步
- **觀測通道**：savedGame、members
- **預期輸出**：resignation、B 勝、A 有效席釋出
- **必須不變**：原一手及 B 的席與時間
- **預期 Red**：A 離場後 savedGame 仍 in_progress
- **需求依據**：FR-008、FR-010、FR-015、US2-1。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB02 暫離期間合格離場仍保存認輸（C37）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、savedGame、members
- **意圖**：防止暫離期間合格離場仍保存認輸的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手，B 於 T+4 原身分同步；T+5 A 暫離未逾期
- **輸入**：A O7 於 T+5 leave(R)
- **觀測通道**：savedGame、members 首讀
- **預期輸出**：resignation、B 勝；A 釋位，B 時間仍 T+4
- **必須不變**：原一手及 B 的席
- **預期 Red**：因暫停回絕認輸，棋局仍未裁定
- **需求依據**：FR-008、FR-009、FR-010。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB03 終局後離場不可改判（C38）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／leave、savedGame、members
- **意圖**：防止終局後離場不可改判的規則遭破壞。
- **前置條件**：七手直連四，原結果 connect_four／A
- **輸入**：A O12 於 T 離開
- **觀測通道**：savedGame、members 首讀
- **預期輸出**：A 釋位，結果仍 connect_four、A 勝
- **必須不變**：七手、G、勝方身分
- **預期 Red**：保存結果改 resignation／B
- **需求依據**：FR-006、FR-008、FR-016。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB04 五秒前可行棋（C39）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止五秒前可行棋的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手；Q4，B 是當前玩家
- **輸入**：B O7、G、第 2 手、欄 2，時間 T+4.999999
- **觀測通道**：savedGame、members 首讀
- **預期輸出**：第 2 手欄 2 已提交，仍 in_progress，輪 A 第 3 手
- **必須不變**：第一手、A=T、B=T+4
- **預期 Red**：尚未滿五秒已拒絕 B
- **需求依據**：FR-005、FR-009、FR-010。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB05 恰五秒的有效手須被拒絕（C41）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止恰五秒的有效手須被拒絕的規則遭破壞。
- **前置條件**：一席暫離 Q5，B 是下一手
- **輸入**：B O7、G、第 2 手、欄 2，時間 T+5
- **觀測通道**：play 結果、savedGame、members 首讀
- **預期輸出**：暫停拒絕，保存結果仍 in_progress
- **必須不變**：一手棋、A=T、B=T+4
- **預期 Red**：第二手已寫入或 B 時間變 T+5
- **需求依據**：FR-009、FR-010、US2-2。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB06 期限內原身分恢復同一局（C42）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／sync、savedGame、members
- **意圖**：防止期限內原身分恢復同一局的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手，QR；A 尚未到 30 秒
- **輸入**：A 以原雜湊對 R sync，Clock=T+29.999999
- **觀測通道**：回傳 Membership；savedGame、members 首讀
- **預期輸出**：返回原 A 與 R、playing、原 G；A 的時間為 T+29.999999
- **必須不變**：棋步、輪 B；B=T+28
- **預期 Red**：返回新席或 A 時間仍 T
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB07 只有一席返回仍等待（C43）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、members、savedGame
- **意圖**：防止只有一席返回仍等待的規則遭破壞。
- **前置條件**：兩席暫離
- **輸入**：A 原憑證對 R sync，Clock=T+10
- **觀測通道**：sync 回傳；members、savedGame 首讀
- **預期輸出**：paused；A 續到 T+10，B 仍 T，結果 in_progress
- **必須不變**：兩席 ID、原一手
- **預期 Red**：A 一回來就恢復行棋
- **需求依據**：FR-009、FR-010。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB08 逾期者同步須保存在線對手勝利（C46）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members
- **意圖**：防止逾期者同步須保存在線對手勝利的規則遭破壞。
- **前置條件**：期限房 QE，A 逾期、B 在線
- **輸入**：A 原雜湊對 R sync，Clock=T+30
- **觀測通道**：sync 及首讀 savedGame、members
- **預期輸出**：原席讀到終局；保存 timeout、B 勝
- **必須不變**：原棋步及 A=T、B=T+28
- **預期 Red**：回終局但保存仍 in_progress，或 A 時間改 T+30
- **需求依據**：FR-010、FR-015、US2-4。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB09 在線者同步須保存逾期對手敗局（C47）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members
- **意圖**：防止在線者同步須保存逾期對手敗局的規則遭破壞。
- **前置條件**：期限房 QE，B 在線，A 到期
- **輸入**：B 原雜湊 sync，Clock=T+30
- **觀測通道**：sync 及首讀 savedGame、members
- **預期輸出**：保存 timeout、B 勝；同步續 B 為 T+30
- **必須不變**：原棋步、A=T
- **預期 Red**：只延長 B 時間而裁定未保存
- **需求依據**：FR-010、FR-015、US2-4。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB10 逾期者同步只得等待（C48）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members
- **意圖**：防止逾期者同步只得等待的規則遭破壞。
- **前置條件**：期限房 QW，A 到期、B 還可返回
- **輸入**：A 原雜湊 sync，Clock=T+30
- **觀測通道**：sync 回傳及首讀 savedGame、members
- **預期輸出**：回 paused，尚未裁定，A 未續期
- **必須不變**：原棋步與 A=T、B=T+10
- **預期 Red**：逾期 A 拿到行棋資格或已判 B 勝
- **需求依據**：FR-010、US2-4。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB11 仍具資格者返回時裁定對手已逾期（C49）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members
- **意圖**：防止仍具資格者返回時裁定對手已逾期的規則遭破壞。
- **前置條件**：期限房 QW，B 暫離但未到期
- **輸入**：B 原雜湊 sync，Clock=T+30
- **觀測通道**：回傳、savedGame、members 首讀
- **預期輸出**：B 續期至 T+30，保存 timeout、B 勝
- **必須不變**：A=T、原棋步
- **預期 Red**：B 成為在線後仍保存 in_progress
- **需求依據**：FR-010、FR-015、US2-4。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB12 雙逾期同步保存作廢（C50）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／sync、savedGame、members
- **意圖**：防止雙逾期同步保存作廢的規則遭破壞。
- **前置條件**：期限房 QD
- **輸入**：A 原雜湊 sync，Clock=T+40；獨立變體由 B 發起
- **觀測通道**：回傳及 savedGame、members 首讀
- **預期輸出**：保存 void、勝方空，終局仍可由原會籍讀
- **必須不變**：原一手，A=T、B=T+10
- **預期 Red**：任何一席續期或被判勝
- **需求依據**：FR-010、FR-015、US2-4。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB13 定時評估保存在線對手勝利（C51）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、savedGame、members
- **意圖**：防止定時評估保存在線對手勝利的規則遭破壞。
- **前置條件**：期限房 QE，無 HTTP context
- **輸入**：assessRooms(Clock=T+30) 一次
- **觀測通道**：savedGame、members 首讀
- **預期輸出**：timeout、B 勝
- **必須不變**：原棋步及兩席時間
- **預期 Red**：仍 in_progress 或勝方為 A
- **需求依據**：FR-010、FR-015。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB14 定時評估保留可返回者的期限（C52）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、savedGame、members；OnlineRoom.evaluate
- **意圖**：防止定時評估保留可返回者的期限的規則遭破壞。
- **前置條件**：期限房 QW，無 HTTP context
- **輸入**：assessRooms(Clock=T+30)；同組時間獨立傳給領域 evaluate
- **觀測通道**：savedGame、members 首讀及領域回傳
- **預期輸出**：無終局，領域計算 paused
- **必須不變**：原棋步與兩席時間
- **預期 Red**：提前保存 timeout 或延長期限
- **需求依據**：FR-009、FR-010。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB15 定時評估獨立保存雙逾期作廢（C53）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、savedGame、members
- **意圖**：防止定時評估獨立保存雙逾期作廢的規則遭破壞。
- **前置條件**：期限房 QD，無 HTTP context
- **輸入**：assessRooms(Clock=T+40) 一次
- **觀測通道**：savedGame、members 首讀
- **預期輸出**：void、勝方空
- **必須不變**：原棋步、A=T、B=T+10
- **預期 Red**：執行完仍未保存 void
- **需求依據**：FR-010、FR-015。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB16 五秒定時評估保持棋步和計時基準（C81）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、members、savedGame；OnlineRoom.evaluate
- **意圖**：防止五秒定時評估保持棋步和計時基準的規則遭破壞。
- **前置條件**：一席暫離 Q5，無 HTTP context
- **輸入**：assessRooms(Clock=T+5)；另以相同 A、B 的時間做 evaluate
- **觀測通道**：members、savedGame 首讀和領域回傳
- **預期輸出**：領域計算 paused；持久棋局仍未終局
- **必須不變**：已確認一手、A=T、B=T+4
- **預期 Red**：產生逾時勝方或排程刷新 A 的時間
- **需求依據**：FR-009、FR-010。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB17 逾期的當前玩家落子前保存裁定（C54）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止逾期的當前玩家落子前保存裁定的規則遭破壞。
- **前置條件**：期限房 QE；T 已有欄 1,2 兩手，輪 A
- **輸入**：A O8、G、第 3 手、欄 3，Clock 時點 T+30
- **觀測通道**：play 回傳或拒絕；savedGame、members 首讀
- **預期輸出**：拒絕該手，保存 timeout、B 勝
- **必須不變**：兩手、會籍與兩席時間
- **預期 Red**：落子拒絕但 savedGame 仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB18 在線的當前玩家落子前保存裁定（C55）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止在線的當前玩家落子前保存裁定的規則遭破壞。
- **前置條件**：期限房 QE；原一手，輪 B
- **輸入**：B O8、G、第 2 手、欄 2，時間 T+30
- **觀測通道**：拒絕結果；savedGame、members 首讀
- **預期輸出**：拒絕第 2 手，保存 timeout、B 勝
- **必須不變**：原一手、會籍與兩席時間
- **預期 Red**：B 合法手先入庫才判 timeout
- **需求依據**：FR-005、FR-010、FR-015。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB19 逾期者離場拒絕仍保存裁定（C56）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、savedGame、members
- **意圖**：防止逾期者離場拒絕仍保存裁定的規則遭破壞。
- **前置條件**：期限房 QE
- **輸入**：A O8 leave(R)，Clock=T+30
- **觀測通道**：拒絕結果；savedGame、members 首讀
- **預期輸出**：A 不得以離場覆寫裁定；保存 timeout、B 勝
- **必須不變**：A、B 有效席、原一手與兩席時間
- **預期 Red**：已釋 A 席或保存 resignation
- **需求依據**：FR-008、FR-010、FR-015。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB20 在線者離場先保存逾時勝負（C57）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、savedGame、members
- **意圖**：防止在線者離場先保存逾時勝負的規則遭破壞。
- **前置條件**：期限房 QE
- **輸入**：B O8 leave(R)，Clock=T+30
- **觀測通道**：leave 回傳；savedGame、members 首讀
- **預期輸出**：先保存 timeout、B 勝，再處理終局退席；B 釋位
- **必須不變**：棋步、A 的會籍與未續期時間
- **預期 Red**：判 resignation、A 勝
- **需求依據**：FR-008、FR-010、FR-015、FR-016。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB21 仍可返回的暫離者落子不構成返回（C60）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止仍可返回的暫離者落子不構成返回的規則遭破壞。
- **前置條件**：期限房 QW；原一手、輪 B，B 未到期但仍暫離
- **輸入**：B O8、G、第 2 手、欄 2，時間 T+30
- **觀測通道**：拒絕回傳，savedGame、members 首讀
- **預期輸出**：停在等待，棋局尚無終局且沒有新棋
- **必須不變**：原棋步、A=T、B=T+10
- **預期 Red**：B 時間變 T+30 或第 2 手確認
- **需求依據**：FR-009、FR-010。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB22 仍可返回的暫離者離場可認輸（C61）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、savedGame、members
- **意圖**：防止仍可返回的暫離者離場可認輸的規則遭破壞。
- **前置條件**：期限房 QW；B 未到期但暫離
- **輸入**：B O8 leave(R)，Clock=T+30
- **觀測通道**：回傳；savedGame、members 首讀
- **預期輸出**：在等待中的合格席離場，保存 resignation、A 勝；B 釋位
- **必須不變**：原棋步，A 時間及原席
- **預期 Red**：以離房充作 B 重連並改判 timeout
- **需求依據**：FR-008、FR-010、FR-015。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB23 等待中的逾期者不得落子（C63）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止等待中的逾期者不得落子的規則遭破壞。
- **前置條件**：期限房 QW；先有兩手欄 1,2，下一手 A
- **輸入**：A O8、G、第 3 手、欄 3，時間 T+30
- **觀測通道**：回傳；savedGame、members 首讀
- **預期輸出**：到期拒絕，尚無終局
- **必須不變**：兩手、兩席原時間
- **預期 Red**：第 3 手新增，或誤判 B 已在線而勝
- **需求依據**：FR-005、FR-010。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB24 等待中的逾期者不得退席（C63）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、savedGame、members
- **意圖**：防止等待中的逾期者不得退席的規則遭破壞。
- **前置條件**：期限房 QW
- **輸入**：A O8 leave(R)，Clock=T+30
- **觀測通道**：回傳；savedGame、members 首讀
- **預期輸出**：到期拒絕，尚無終局
- **必須不變**：兩席會籍、時間及原一手
- **預期 Red**：拒絕之後 A 席已被清除
- **需求依據**：FR-008、FR-010。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB25 落子遇雙逾期須保存作廢（C85）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止落子遇雙逾期須保存作廢的規則遭破壞。
- **前置條件**：期限房 QD；原一手且輪 B
- **輸入**：B O8、G、第 2 手、欄 2，時間 T+40
- **觀測通道**：拒絕回傳；savedGame、members 首讀
- **預期輸出**：拒絕該手，保存 void、勝方空
- **必須不變**：原棋步及兩席時間
- **預期 Red**：回拒絕但未保存 void
- **需求依據**：FR-005、FR-010、FR-015。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB26 離場遇雙逾期須保存作廢（C85）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／leave、savedGame、members
- **意圖**：防止離場遇雙逾期須保存作廢的規則遭破壞。
- **前置條件**：期限房 QD
- **輸入**：B O8 leave(R)，Clock=T+40
- **觀測通道**：拒絕回傳；savedGame、members 首讀
- **預期輸出**：拒絕退席；保存 void、勝方空
- **必須不變**：原一手、有效席及時間
- **預期 Red**：讀到 resignation 或已釋席
- **需求依據**：FR-008、FR-010、FR-015。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB27 確定終局不被時間覆蓋（C65、C84）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／assessRooms、sync、savedGame
- **意圖**：防止確定終局不被時間覆蓋的規則遭破壞。
- **前置條件**：依七手直連四、DB01 的認輸、DB08 的逾時，分房先首讀已保存各結果
- **輸入**：對各組推進至 T+70；單獨 assessRooms 後首讀，再由仍有原會籍的 B sync 並再讀
- **觀測通道**：每步 savedGame；原席 sync 回應
- **預期輸出**：各步保持第一個確認結果與原勝方
- **必須不變**：G、原棋步、原結果與勝方
- **預期 Red**：已確認的 connect_four／resignation／timeout 被改 void
- **需求依據**：FR-006、FR-008、FR-010、FR-016。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB28 合法成功落子不續期（C66）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／play、savedGame、members
- **意圖**：防止合法成功落子不續期的規則遭破壞。
- **前置條件**：期限房 Q4；原一手、輪 B
- **輸入**：B O8、G、第 2 手、欄 2，時間 T+4.999999
- **觀測通道**：savedGame、members 首讀
- **預期輸出**：新棋已保存，結果 in_progress
- **必須不變**：A=T、B=T+4 及首手
- **預期 Red**：新棋正確但 B 被續到 T+4.999999
- **需求依據**：FR-005、FR-010。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### DB29 先確認的終局決定後到命令效果（C79）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／play、leave、savedGame
- **意圖**：防止先確認的終局決定後到命令效果的規則遭破壞。
- **前置條件**：六手直連四前一手，各自獨立房
- **輸入**：組 1 A O12 下第 7 手欄 1，首讀勝方才由 B O13 離場；組 2 B O13 先離場，首讀認輸後 A O12 下同一手
- **觀測通道**：每次命令及 savedGame 首讀
- **預期輸出**：組 1 connect_four、A 勝且 7 手；組 2 resignation、A 勝且 6 手，A 後手被拒
- **必須不變**：第一次確認的裁定和當時棋步
- **預期 Red**：勝方雖同為 A，後到命令改寫結果或增加棋步
- **需求依據**：FR-005、FR-006、FR-008、FR-016。來源 DBML D1–D3、OpenAPI info 與 sync／moves／leave。

#### BE01 主動離開回應對應已保存的認輸（C36、C37）

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止主動離開回應對應已保存的認輸的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手；兩組分別在 T 及 Q5
- **輸入**：A 對 R 以 O7 離開；Q5 組 A 未達 30 秒
- **觀測通道**：HTTP、savedGame、members 首讀；B 之後 sync
- **預期輸出**：離開 200；保存 resignation、B 勝，A 釋位；B 取得同一終局
- **必須不變**：原棋步及 B 的席與時間（同步前）
- **預期 Red**：離場 200 但仍 in_progress
- **需求依據**：FR-008、FR-010、FR-015、US2-1。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE02 終局退席維持原裁定（C38）

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止終局退席維持原裁定的規則遭破壞。
- **前置條件**：七手直連四，有 connect_four／A
- **輸入**：A O12 離開；稍後 B sync
- **觀測通道**：HTTP、savedGame 與 members 首讀；B sync
- **預期輸出**：200 且 A 有效席已釋；在場 B 見原結果
- **必須不變**：七手、G 及 A 勝
- **預期 Red**：後續退席把結果改為認輸
- **需求依據**：FR-006、FR-008、FR-016。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE03 有效輪次在五秒門檻受限（C39、C41）

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止有效輪次在五秒門檻受限的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手，兩隔離房分別 Q4、Q5
- **輸入**：兩組均 R/moves(B,O7,G,2,2)
- **觀測通道**：HTTP 及 savedGame／members 首讀
- **預期輸出**：Q4 回 200、2 手、輪 A；Q5 回 409 GAME_PAUSED，一手；各組時間照舊
- **必須不變**：首手、原席與原在線時間
- **預期 Red**：恰五秒仍回 200 且新增棋步
- **需求依據**：FR-005、FR-009、FR-010、US2-2。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE04 恰五秒同步顯示等待（C40）

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止恰五秒同步顯示等待的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手；先由 B 在 T+4 原憑證同步
- **輸入**：B 對 R 在 T+5 sync
- **觀測通道**：HTTP 回應及 savedGame、members 首讀
- **預期輸出**：200，status=paused，A.presence=away，B 時間=T+5；原一手可見
- **必須不變**：A=T，棋盤與原席
- **預期 Red**：回 playing 或把 A 刷成在線
- **需求依據**：FR-009、FR-010、US2-2。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE05 期限內原席恢復與單方返回等待（C42、C43）

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止期限內原席恢復與單方返回等待的規則遭破壞。
- **前置條件**：第一組期限房 QR；第二組兩席均在 T 同步，之後均離線到 T+10
- **輸入**：以 A 原憑證 sync R；時間各為 T+29.999999、T+10
- **觀測通道**：HTTP、members 及 savedGame 首讀
- **預期輸出**：第一組 200 playing 與原 G、B 的第 2 手；第二組 200 paused 且原盤；只續 A 到請求時點
- **必須不變**：R、原席、G、原棋步、B 的時間
- **預期 Red**：只有一方回來即顯示 playing，或續局換席
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-3。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE06 同庫重啟以原身分續局（C44）

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止同庫重啟以原身分續局的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手；B 最後在 T+4，兩席原憑證仍在
- **輸入**：T+5 停後端並保留資料庫與時鐘；原服務恢復後在 T+6 由 A sync R
- **觀測通道**：HTTP、savedGame、members
- **預期輸出**：200，A 讀原房原席原 G、唯一紅棋、B 第 2 手，狀態 playing
- **必須不變**：R、席、已確認一手與輪次
- **預期 Red**：回空盤或產生新 A ID
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE07 第三人持房碼不能接管（C45）

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST join、sync
- **意圖**：防止第三人持房碼不能接管的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手，第三人 C 只有 K 及自己的 Bearer
- **輸入**：C O9 送 K、「小美」加入，並對 R sync
- **觀測通道**：HTTP、members 與 savedGame 首讀
- **預期輸出**：加入 409 ROOM_UNAVAILABLE；同步 403 ROOM_FORBIDDEN，不含 R 快照
- **必須不變**：原席、時間與已確認棋步
- **預期 Red**：C 拿到原席或一手盤面
- **需求依據**：FR-002、FR-011、FR-016、US2-3。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE08 同步依角色回傳逾期結果（C46、C47、C48、C49、C50）

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止同步依角色回傳逾期結果的規則遭破壞。
- **前置條件**：期限房 QE、QW、QD；以下每列發起者均用原 Bearer、每一變體獨立
- **輸入**：QE 於 T+30 分別由 A、B sync；QW 於 T+30 分別由 A、B sync；QD 於 T+40 分別由 A、B sync
- **觀測通道**：HTTP、savedGame、members 首讀
- **預期輸出**：均 200；QE 兩組回 finished、timeout／B，僅 B 發起組更新 B 時間；QW/A 回 paused 且 canAct=false，兩席不續，QW/B 返回後 timeout／B 且續 B；QD 回 finished、void、canAct=false，兩席不續
- **必須不變**：R、各原席、原棋步；A 過期基準保持 T
- **預期 Red**：到期角色續期，或 QW/A 提早確定勝方
- **需求依據**：FR-010、FR-015、US2-4。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE09 到期競合的有效輪次落子須先反映裁定（C54、C55）

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止到期競合的有效輪次落子須先反映裁定的規則遭破壞。
- **前置條件**：兩個 QE 房：兩手組輪 A、一手組輪 B
- **輸入**：R/moves(A,O8,G,3,3) 或 R/moves(B,O8,G,2,2)
- **觀測通道**：HTTP，立即 savedGame、members，之後原席 sync
- **預期輸出**：A 為 403 RECONNECT_EXPIRED；B 已終局故 409 GAME_FINISHED；首讀 timeout／B，後續原席得同裁定
- **必須不變**：原棋步、時間及席
- **預期 Red**：命令遭拒但首讀無 timeout，或有額外棋步
- **需求依據**：FR-005、FR-010、FR-015、US2-4。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE10 到期競合離場遵守先裁定再處理席位（C56、C57）

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止到期競合離場遵守先裁定再處理席位的規則遭破壞。
- **前置條件**：兩個 QE 房
- **輸入**：於 T+30 分別由 A、B 以 O8 leave
- **觀測通道**：HTTP，立即 savedGame、members
- **預期輸出**：A 回 403 RECONNECT_EXPIRED、兩席仍在；B 回 200 且釋位；兩組首讀 timeout、B 勝
- **必須不變**：原棋步、A 時間及席；A 拒絕組 B 的席及時間
- **預期 Red**：在線方退出反而判 A 勝
- **需求依據**：FR-008、FR-010、FR-015、US2-4。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE11 等待返回的有效回合落子不能代替同步（C60、C63）

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止等待返回的有效回合落子不能代替同步的規則遭破壞。
- **前置條件**：QW；原一手輪 B，另房兩手輪到已逾期 A
- **輸入**：B O8 在 T+30 提交 G、2、2；A 在另房提交 G、3、3
- **觀測通道**：HTTP、savedGame、members 首讀
- **預期輸出**：B 409 GAME_PAUSED；A 403 RECONNECT_EXPIRED；保存棋局仍未終局
- **必須不變**：各組棋步、席及兩席時間
- **預期 Red**：B 發出落子便刷新最後在線或 A 取得第 3 手
- **需求依據**：FR-005、FR-009、FR-010。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE12 等待返回的離場依原角色資格（C61、C63）

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止等待返回的離場依原角色資格的規則遭破壞。
- **前置條件**：兩個 QW 房
- **輸入**：於 T+30 分別由 B、A 以 O8 leave
- **觀測通道**：HTTP、savedGame、members 首讀
- **預期輸出**：B 200、resignation／A、B 退席；A 403 RECONNECT_EXPIRED、仍等待且原席保持
- **必須不變**：棋步、A 原時間；A 組保留 B 原時間
- **預期 Red**：B 發出離場使 B 成為在線勝方，或逾期 A 釋位
- **需求依據**：FR-008、FR-010、FR-015。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE13 雙逾期命令先保存作廢（C85）

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST moves、leave
- **意圖**：防止雙逾期命令先保存作廢的規則遭破壞。
- **前置條件**：兩個 QD 房，均原一手、輪 B
- **輸入**：於 T+40 由 B 以 O8 送 G、第 2 手、欄 2；另組 O8 離場
- **觀測通道**：HTTP、savedGame、members 首讀
- **預期輸出**：兩組 403 RECONNECT_EXPIRED；首讀 void、勝方空
- **必須不變**：原棋步、兩席與最後在線時間
- **預期 Red**：403 正確但持久結果仍 in_progress
- **需求依據**：FR-005、FR-008、FR-010、FR-015。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE14 已確認終局不受後續返回影響（C65、C84）

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止已確認終局不受後續返回影響的規則遭破壞。
- **前置條件**：分房建立七手連四、主動認輸及逾時勝負；各房保存結果已首讀
- **輸入**：T+70 以仍具原會籍的一席 sync R
- **觀測通道**：回應與 savedGame
- **預期輸出**：200；原結果、勝方、G 及棋步對得上，沒有復活回合；時間先跨門檻的落子和離場另測 BE09、BE10
- **必須不變**：終局及已確認棋步
- **預期 Red**：重連後 timeout 被替成 void
- **需求依據**：FR-006、FR-008、FR-010、FR-015、FR-016。來源 OpenAPI info、syncRoom、leaveRoom、playMove。

#### BE15 先確認的落子或離場勝負不變（C79）

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST moves、leave
- **意圖**：防止先確認的落子或離場勝負不變的規則遭破壞。
- **前置條件**：兩房各下六手直連四前一手，A 第 7 手
- **輸入**：房 1 A O12 欄 1 成功並讀回後 B O13 離開；房 2 B O13 先離開確認後 A O12 落同一手
- **觀測通道**：每次 HTTP、savedGame 首讀
- **預期輸出**：房 1 最終 connect_four／A 且 7 手；房 2 後到落子 409 GAME_FINISHED，終局 resignation／A 且 6 手
- **必須不變**：首個已保存裁定及其棋步
- **預期 Red**：房 2 接受第七手並改判連四
- **需求依據**：FR-005、FR-006、FR-008、FR-016。來源 OpenAPI info、syncRoom、leaveRoom、playMove。
#### AJ01 原頁在期限內續局及到期鎖盤（C64）

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／雙頁、斷線、重整與欄控制；B3／同步。
- **意圖**：防止原席續局結果與已確認盤面分離。
- **前置條件**：「小明已在欄 1 下一手」。兩種結果分別使用獨立房和獨立雙頁。A 最後成功同步在 T；B 保持前景連線，使用成功的 B 同步建立其最後在線時間。
- **輸入**：
  1. 隔離原 A 頁連線，至 T+5 由 B 頁完成一次同步。
  2. 續局房在 T+20 恢復 A 原頁連線並重整。令 B 在 T+19 已同步。
  3. 逾期房令 A 持續隔離，B 於 T+28 仍在線；到 T+30 等 B 的同步完成，再讓 A 原頁重整返回。
- **觀測通道**：兩頁房碼、席位、盤面、手數、狀態文字、欄控及已完成的同步回應。
- **預期輸出**：
  1. B 見「等待重連」，欄 1 底紅仍在，不能落子。
  2. 續局房的 A 回原 R、原紅席和原棋局；兩頁維持一手、由 B 落第 2 手。
  3. 逾期房兩頁顯示 B 勝與 A 重連逾時，棋盤維持一手且鎖盤；A 返回後沒有可用欄。
- **必須不變**：各房的原識別、原席與已確認紅棋。
- **預期 Red**：期限內回到空棋盤或別席；逾期組仍可落子。
- **需求依據**：US2-2、US2-3、US2-4、FR-009、FR-010、FR-011、FR-015、SC-004。UI §3–5，OpenAPI syncRoom。

#### FE01 認輸結果鎖定對局（C36、C37、C38）

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離開房間、確認提示、結果
- **意圖**：防止認輸結果鎖定對局的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手；獨立變體用 Q5 與七手終局
- **輸入**：A 點「離開房間」，進行與暫停組確認「離開將判為認輸」；終局組離開
- **觀測通道**：原 B 頁結果、已確認棋步及欄控
- **預期輸出**：進行及暫停組 B 顯示「小華獲勝。小明已認輸」且鎖盤；終局組仍為「小明獲勝」及七手
- **必須不變**：各組原棋步；終局組勝方與結果
- **預期 Red**：離場後 B 頁仍可落子，或連四勝方被改
- **需求依據**：FR-006、FR-008、FR-009、FR-016、US2-1。來源 UI O3、§4。

### US3 在同一房間交換訊息

#### Seams

| 公開邊界 | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| POST、GET messages 接真 MySQL | D4、B4 | 唯一儲存與序號、同序回讀、授權、跨重啟恢復 | 沒有公開聊天 Store 宣告，無法獨立隔離 POST 的交易寫入 |
| Store savedGame、members；HTTP sync | D1、D2、D3、B3 | 棋步、有效席、時間與勝方保留；原身分快照 | sync 可續期或裁定；禁止以它代替聊天後首讀 |
| 聊天輸入、清單、重整及房外頁 | F4 | 暱稱、文字節點、草稿提示、房內外可見性 | 留在資料庫的棋步與時鐘 |

POST 聊天是有據可用的公開寫入入口，GET 只讀。若期限已到，排程、同步、落子和離開也能改裁定。HTTP 案停用其他客戶端操作，GET 及 Store 首讀置於後續 sync 之前。現有排程控制無法避免背景寫入，C58、C59、C62、C63、C85 的 HTTP 觀測只驗證回應及首讀狀態。依據為 OpenAPI info／messages、DBML D3–D4 及研究 §3。

#### Fixtures

| 名稱 | 建立方式 | 最早可用 |
| --- | --- | --- |
| 已保存房內訊息 | 在小明已在欄 1 下一手的房，A O7 送「你好」，B O8 送「到你了」，在雙席 GET 確認序號 1、2 及發送者。 | US3 DB01 |
| 終局含聊天的房 | 以上一 Fixture 為起點交替再下欄 2,1,2,1,2,1 到連四，保留原 R、席、棋局及訊息。 | US3 DB04 |
| 房外小美 | 獨立第三身分 C 未加入目標 R；跨房組由 C 在不同房以「小美」建房並記錄自己的身分。 | US1 BE01（跨房組）；無會籍組從環境可用 |

#### DB01 真庫保存同房順序與發送者（C67）

- **類型**：TDD Slice
- **介面／seam**：D4／POST、GET messages
- **意圖**：防止真庫保存同房順序與發送者的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手，空聊天清單
- **輸入**：R/messages 分別 A O7 送「你好」、B O8 送「到你了」；在各自確認後用 A、B 讀取
- **觀測通道**：兩席 GET、兩次 POST 收據、保存棋局
- **預期輸出**：兩個 POST 200；GET 同序，為 (1,A,小明,你好)、(2,B,小華,到你了)
- **必須不變**：G、首手位置及 B 的第 2 手
- **預期 Red**：B 看見反序或訊息缺失
- **需求依據**：FR-012、FR-015、US3-1。來源 DBML D1、D4、OpenAPI sendMessage／listMessages。

#### DB02 重播訊息只保存原序號（C72、C80）

- **類型**：TDD Slice
- **介面／seam**：D4／POST、GET messages
- **意圖**：防止重播訊息只保存原序號的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手，空聊天清單
- **輸入**：A O7 送「你好」後同請求重播；另組首次提交後丟棄收到的回應再重播
- **觀測通道**：兩次 HTTP、收據與雙席 GET
- **預期輸出**：原回應 200，重播相同收據、序號 1；GET 僅原一筆
- **必須不變**：原訊息的發送者與文字
- **預期 Red**：重播插入序號 2 或改寫原序號
- **需求依據**：FR-012、FR-016。來源 DBML D1、D4、OpenAPI sendMessage／listMessages。

#### DB03 並發訊息逐筆唯一且雙席同序（C73）

- **類型**：TDD Slice
- **介面／seam**：D4／POST、GET messages
- **意圖**：防止並發訊息逐筆唯一且雙席同序的規則遭破壞。
- **前置條件**：小明已在欄 1 下一手，空聊天清單
- **輸入**：A O7「你好」、B O8「到你了」重疊送出，兩個回應都完成後各 GET
- **觀測通道**：收據、各席 GET
- **預期輸出**：兩個 200；清單恰兩筆，各原暱稱和內容，依序號 1、2 遞增，兩頁讀回相同順序
- **必須不變**：原棋步與回合（保存棋局及後續快照）
- **預期 Red**：兩則共用序號或兩席讀到不同順序
- **需求依據**：FR-012、FR-015、FR-016。來源 DBML D1、D4、OpenAPI sendMessage／listMessages。

#### DB04 同庫重啟讀回原訊息與已定結果（C77）

- **類型**：TDD Slice
- **介面／seam**：D4、D2／GET messages、savedGame；B3／POST sync
- **意圖**：防止同庫重啟讀回原訊息與已定結果的規則遭破壞。
- **前置條件**：已保存房內訊息；按終局房欄序完成連四
- **輸入**：同庫同時鐘重啟 HTTP，再用 A、B 原 Bearer 直接 GET R/messages，原席 sync R
- **觀測通道**：GET、savedGame、sync
- **預期輸出**：逐筆相同 ID、發送者、原文與序號；返回原房、原席、G、七手、connect_four／A
- **必須不變**：原棋步、勝方、訊息與座位
- **預期 Red**：重啟後訊息空白或勝方遺失
- **需求依據**：FR-011、FR-012、FR-015、SC-004。來源 DBML D1、D4、OpenAPI sendMessage／listMessages。
#### BE01 空房聊天回傳零筆（C67）

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止空房聊天回傳零筆的規則遭破壞。
- **前置條件**：小明與小華的雙席房，未送過訊息
- **輸入**：A 和 B 各 GET R/messages
- **觀測通道**：HTTP、兩席清單
- **預期輸出**：兩個 200，messages=[]
- **必須不變**：兩個原席（members）
- **預期 Red**：回傳其他房的訊息
- **需求依據**：FR-012、FR-013。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE02 房外身分不可讀取訊息（C68、C78）

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止房外身分不可讀取訊息的規則遭破壞。
- **前置條件**：已保存房內訊息、房外小美
- **輸入**：C GET R/messages；A 再 GET 對照
- **觀測通道**：C 回應、A 的 GET
- **預期輸出**：C 403 ROOM_FORBIDDEN，整份回應不含該房及訊息；A 仍可讀兩筆
- **必須不變**：原序號與原文
- **預期 Red**：C 403 回應中仍夾帶訊息
- **需求依據**：FR-013、FR-016、US3-2、SC-005。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE03 房外身分不可傳送訊息（C68、C78）

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止房外身分不可傳送訊息的規則遭破壞。
- **前置條件**：已保存房內訊息、房外小美
- **輸入**：C O9 對 R 送「我在房外」
- **觀測通道**：C 回應；首讀 A GET
- **預期輸出**：403 ROOM_FORBIDDEN，回應不揭露訊息；A 仍只有原兩筆
- **必須不變**：原訊息及順序
- **預期 Red**：C 被拒但 A 讀到第 3 筆
- **需求依據**：FR-013、FR-016、US3-2。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE04 無效及跨房憑證不得操作原席（C78、C86）

- **類型**：TDD Slice
- **介面／seam**：B1–B4／准入、ready、moves、leave、sync、GET／POST messages
- **意圖**：防止無效及跨房憑證不得操作原席的規則遭破壞。
- **前置條件**：已保存房內訊息；C 已在另一房，名為「小美」；庫中可另建新房
- **輸入**：以缺標頭或明確不合法的 Bearer 各送建房 {O9,小美}、加入 {O9,K,小美}；對 R 各受保護端點分別用無憑證、無效憑證、C 的有效外房憑證，ready／leave 用 O9，moves 用 G、第 2 手、欄 2，聊天 POST 為 O9「我在房外」
- **觀測通道**：HTTP、members、savedGame、A GET，均先於任何合法 sync
- **預期輸出**：缺或無效憑證 401 UNAUTHORIZED；外房憑證對受保護端點 403 ROOM_FORBIDDEN；整份拒絕回應不揭露原房盤面或訊息
- **必須不變**：兩席、時間、棋步與原兩訊息
- **預期 Red**：外房憑證取得快照或改寫第 2 手
- **需求依據**：FR-011、FR-013、FR-016。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE05 合法訊息以 Unicode 碼位計長度（C69、C70）

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages
- **意圖**：防止合法訊息以 Unicode 碼位計長度的規則遭破壞。
- **前置條件**：小明與小華的雙席房，各變體空訊息清單
- **輸入**：各房 A O7 送「好」、98 個「好」接一個「🙂」、99 個「好」接一個「🙂」
- **觀測通道**：POST、GET 訊息
- **預期輸出**：1、99、100 碼位均 200，各保留一筆同原文
- **必須不變**：房間原席
- **預期 Red**：100 碼位含補充平面字元遭誤拒
- **需求依據**：FR-012、FR-013。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE06 純空白不得儲存（C69）

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages
- **意圖**：防止純空白不得儲存的規則遭破壞。
- **前置條件**：已保存房內訊息
- **輸入**：A O9 分別送兩個空格及單一全形空格（U+3000）
- **觀測通道**：HTTP、A 的 GET 首讀
- **預期輸出**：各 400 MESSAGE_BLANK，仍兩筆
- **必須不變**：前兩筆原文與順序
- **預期 Red**：收到 400 但查到新空白訊息
- **需求依據**：FR-013、US3-2。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE07 超長文字不得儲存（C70）

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages
- **意圖**：防止超長文字不得儲存的規則遭破壞。
- **前置條件**：已保存房內訊息
- **輸入**：A O9 發送 101 個「好」
- **觀測通道**：HTTP、A 的 GET 首讀
- **預期輸出**：400 MESSAGE_TOO_LONG，仍兩筆
- **必須不變**：前兩筆原文與順序
- **預期 Red**：收到 200 或以截短值儲存
- **需求依據**：FR-013、US3-2。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE08 合法讀取不刷新最後在線時間（C74、C86）

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages；D2、D3／savedGame、members
- **意圖**：防止合法讀取不刷新最後在線時間的規則遭破壞。
- **前置條件**：已保存房內訊息，QR 中 A 暫離但仍有會籍，另以終局仍在原席組對照
- **輸入**：用 A 原 Bearer 在各指定時點 GET；同一時點不送 sync
- **觀測通道**：GET、savedGame、members 首讀
- **預期輸出**：200，完整原順序；讀取前後 A 時間相等
- **必須不變**：棋局、結果、兩席最後在線時間、既存訊息
- **預期 Red**：GET 成功但更新 A 最後在線
- **需求依據**：FR-010、FR-012、FR-015。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE09 合法發訊不改棋局與在線時間（C75）

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages；D2、D3／savedGame、members
- **意圖**：防止合法發訊不改棋局與在線時間的規則遭破壞。
- **前置條件**：三組分別雙席等候、原一手進行中、終局含聊天的房；時鐘推 T+1
- **輸入**：有會籍的 B O9 送「好」
- **觀測通道**：HTTP、GET、savedGame、members 首讀
- **預期輸出**：各 200，訊息只追加一筆；等候房無 G、進行組仍一手且輪 B、終局組原勝方及結果
- **必須不變**：各組前置棋步、G、結果及兩席最後在線
- **預期 Red**：新訊息已在，但 B 的最後在線被更新
- **需求依據**：FR-010、FR-012、FR-015、FR-016。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE10 逾期發訊拒絕且保留已定裁定（C58）

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages；D2、D3／savedGame、members
- **意圖**：防止逾期發訊拒絕且保留已定裁定的規則遭破壞。
- **前置條件**：已保存房內訊息，QE；A 到期而 B 在線
- **輸入**：A O9 在 T+30 送「我回來了」
- **觀測通道**：HTTP；B GET、savedGame、members 首讀
- **預期輸出**：403 RECONNECT_EXPIRED，只有原兩筆；首讀 timeout／B
- **必須不變**：原棋步、會籍、兩席原時間及前兩筆訊息
- **預期 Red**：拒絕但新增第 3 筆，或首讀仍 in_progress
- **需求依據**：FR-010、FR-013、FR-015。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE11 在線者發訊時須已有逾時裁定（C59）

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages；D2、D3／savedGame、members
- **意圖**：防止在線者發訊時須已有逾時裁定的規則遭破壞。
- **前置條件**：已保存房內訊息，QE；B 是在線成員
- **輸入**：B O9 在 T+30 送「再見」
- **觀測通道**：HTTP、GET、savedGame、members 首讀
- **預期輸出**：200，第三筆 (3,B,小華,再見)；回應可見終局、首讀 timeout／B
- **必須不變**：原棋步、兩席原時間及前兩筆訊息
- **預期 Red**：訊息已追加但回應或首讀未見 timeout
- **需求依據**：FR-010、FR-012、FR-015。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE12 暫離未逾期者發訊不得當成返回（C62）

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages；D2、D3／savedGame、members
- **意圖**：防止暫離未逾期者發訊不得當成返回的規則遭破壞。
- **前置條件**：已保存房內訊息，QW；B 尚可返回但未同步
- **輸入**：B O9 在 T+30 送「稍等」
- **觀測通道**：HTTP、GET、savedGame、members 首讀
- **預期輸出**：成員可送純文字，200、第三筆為 B；未恢復行棋；尚無終局
- **必須不變**：B=T+10、A=T 與原一手
- **預期 Red**：傳送讓 B 成為在線並判 timeout／B
- **需求依據**：FR-009、FR-010、FR-012。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE13 等待中到期者不得發訊（C63）

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages；D2、D3／savedGame、members
- **意圖**：防止等待中到期者不得發訊的規則遭破壞。
- **前置條件**：已保存房內訊息，QW；A 逾期、B 尚可返回
- **輸入**：A O9 在 T+30 送「我回來了」
- **觀測通道**：HTTP、B GET、savedGame、members 首讀
- **預期輸出**：403 RECONNECT_EXPIRED，仍等待、尚無終局且僅原兩筆
- **必須不變**：原棋步、會籍、時間、原訊息
- **預期 Red**：訊息被寫入或 A 已續期
- **需求依據**：FR-010、FR-013、FR-015。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。

#### BE14 雙逾期發訊前須保存作廢（C85）

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages；D2、D3／savedGame、members
- **意圖**：防止雙逾期發訊前須保存作廢的規則遭破壞。
- **前置條件**：已保存房內訊息，QD；仍有原會籍
- **輸入**：B O9 在 T+40 送「再見」
- **觀測通道**：HTTP；A GET、savedGame、members 首讀
- **預期輸出**：403 RECONNECT_EXPIRED，首讀 void、無勝方，無新訊息
- **必須不變**：原兩筆、棋步及兩席時間
- **預期 Red**：拒絕後仍讀到 in_progress 或有新訊息
- **需求依據**：FR-010、FR-013、FR-015。來源 OpenAPI info、messages、RoomSnapshot 與各受保護路徑。
#### AJ01 房內交換訊息並於原頁重整讀回（C67、C76）

- **類型**：Acceptance Journey
- **介面／seam**：F4、F2、F3／聊天清單、棋盤、原頁重整，B4／真後端讀寫。
- **意圖**：防止房內訊息順序或原頁重整後的可見範圍失真。
- **前置條件**：「小明已在欄 1 下一手」與「房外小美」，A、B、C 各獨立頁，清單空，時間 T。
- **輸入**：
  1. A 在聊天室輸入「你好」並傳送，等兩頁顯示。
  2. B 輸入「到你了」並傳送；C 留在房外，以房外身分嘗試開啟該房聊天內容。
  3. A 原頁重整，等恢復原席後讀取聊天。
- **觀測通道**：A、B 的聊天室及棋盤，C 的可見內容，房內的原座位及下一手。
- **預期輸出**：
  1. 兩頁出現第一筆「小明」與「你好」，盤面一手且仍輪 B。
  2. A、B 依序看見「小明／你好」「小華／到你了」，C 讀得 0 則該房訊息。
  3. A 回原席後同順序、暱稱及原文，兩頁原盤仍在且 B 行第 2 手。
- **必須不變**：棋盤、回合、兩席及 R；首筆的順序、發送者及原文。
- **預期 Red**：重整顛倒兩則、遺失發訊者暱稱，或 C 頁顯示任何該房訊息。
- **需求依據**：FR-012、FR-013、FR-015、US3-1、SC-004、SC-005。來源 UI O4／§4–5、OpenAPI messages。

#### FE01 標記符號顯示為文字（C71）

- **類型**：TDD Slice
- **介面／seam**：F4／同房聊天清單
- **意圖**：防止標記符號顯示為文字的規則遭破壞。
- **前置條件**：小明與小華的雙席房
- **輸入**：A 傳送 <b>將軍</b>
- **觀測通道**：B 頁訊息文字及訊息 DOM
- **預期輸出**：顯示逐字原樣的 <b>將軍</b>，該筆無 b 元素
- **必須不變**：原房與雙席
- **預期 Red**：B 只看到粗體「將軍」
- **需求依據**：FR-014、US3-3。來源 UI O4、§4–5，OpenAPI sendMessage。

#### FE02 無效聊天保留草稿與清單（C69、C70）

- **類型**：TDD Slice
- **介面／seam**：F4／聊天表單
- **意圖**：防止無效聊天保留草稿與清單的規則遭破壞。
- **前置條件**：已保存房內訊息；用原同房頁面
- **輸入**：一組輸入兩個空格後傳送；另一組輸入 101 個「好」後傳送
- **觀測通道**：表單、草稿、清單
- **預期輸出**：分別顯示「請輸入訊息」「訊息最多 100 字」；兩組草稿保留，清單仍兩筆
- **必須不變**：原訊息及順序
- **預期 Red**：提示出現但草稿被清空
- **需求依據**：FR-013、US3-2。來源 UI O4、§4–5，OpenAPI sendMessage。

## NFR 涵蓋

| 需求 | 案例 | 量測與門檻 |
| --- | --- | --- |
| NFR-001 | US1 AJ01 | 本機兩個前景頁維持連線，無額外延遲。逐手記錄落子成功確認至對手同時可見新棋步及新回合／終局的時間，7 手每手 ≤ 2 秒。可在單一旅程斷言。 |

## 需求涵蓋

| 需求或驗收情境 | 案例 |
| --- | --- |
| FR-001 | US1 DB01、BE01、BE02、AJ01、FE01 |
| FR-002 | US1 DB02、DB03、DB04、DB05、BE02、BE03、BE04；US2 BE07 |
| FR-003 | US1 DB06、DB07、DB08、BE06、BE08、AJ01 |
| FR-004 | US1 DB12、BE09、AJ01、FE02、FE03、FE04 |
| FR-005 | US1 DB12、DB13、DB14、DB15、BE08、BE09、BE10、BE11、BE12、BE13、BE14、BE15、BE16、BE17、BE18、AJ01；US2 DB04、DB17、DB18、DB23、DB25、DB28、DB29、BE03、BE09、BE11、BE13、BE15 |
| FR-006 | US1 DB13、BE14、BE16、BE17、BE18、AJ01、FE08；US2 DB03、DB27、DB29、BE02、BE14、BE15、FE01 |
| FR-007 | US1 DB09、DB10、DB11、BE07 |
| FR-008 | US2 DB01、DB02、DB03、DB19、DB20、DB22、DB24、DB26、DB27、DB29、BE01、BE02、BE10、BE12、BE13、BE14、BE15、FE01 |
| FR-009 | US2 DB02、DB04、DB05、DB07、DB14、DB16、DB21、BE03、BE04、BE05、BE11、AJ01、FE01；US3 BE12 |
| FR-010 | US2 DB01、DB02、DB04、DB05、DB06、DB07、DB08、DB09、DB10、DB11、DB12、DB13、DB14、DB15、DB16、DB17、DB18、DB19、DB20、DB21、DB22、DB23、DB24、DB25、DB26、DB27、DB28、BE01、BE03、BE04、BE05、BE06、BE08、BE09、BE10、BE11、BE12、BE13、BE14、AJ01；US3 BE08、BE09、BE10、BE11、BE12、BE13、BE14 |
| FR-011 | US2 DB06、BE05、BE06、BE07、AJ01；US3 DB04、BE04 |
| FR-012 | US3 DB01、DB02、DB03、DB04、BE01、BE05、BE08、BE09、BE11、BE12、AJ01 |
| FR-013 | US3 BE01、BE02、BE03、BE04、BE05、BE06、BE07、BE10、BE13、BE14、AJ01、FE02 |
| FR-014 | US3 FE01 |
| FR-015 | US1 DB01、DB02、DB07、DB12、BE01、BE09；US2 DB01、DB06、DB08、DB09、DB11、DB12、DB13、DB15、DB17、DB18、DB19、DB20、DB22、DB25、DB26、BE01、BE05、BE06、BE08、BE09、BE10、BE12、BE13、BE14、AJ01；US3 DB01、DB03、DB04、BE08、BE09、BE10、BE11、BE13、BE14、AJ01 |
| FR-016 | US1 DB01、DB02、DB04、DB05、DB07、DB08、DB11、DB13、DB14、DB15、BE01、BE02、BE03、BE05、BE06、BE07、BE15、FE03；US2 DB03、DB20、DB27、DB29、BE02、BE07、BE14、BE15、FE01；US3 DB02、DB03、BE02、BE03、BE04、BE09 |
| FR-017 | US1 FE05、FE06 |
| FR-018 | US1 FE07 |
| NFR-001 | US1 AJ01 |
| SC-001 | US1 AJ01 |
| SC-002 | US1 AJ01 |
| SC-003 | US1 DB14、DB15、BE15 |
| SC-004 | US2 DB06、BE05、BE06、AJ01；US3 DB04、AJ01 |
| SC-005 | US3 BE02、AJ01 |
| US1-1 | US1 BE01、AJ01 |
| US1-2 | US1 DB03、BE03、BE04 |
| US1-3 | US1 DB07、BE06、AJ01 |
| US1-4 | US1 DB12、BE09、AJ01、FE02、FE03、FE04 |
| US1-5 | US1 DB13、BE10、BE11、BE12、BE13、BE14 |
| US1-6 | US1 BE16、BE17、BE18、AJ01、FE08 |
| US1-7 | US1 DB09、DB10、BE07 |
| US1-8 | US1 FE05、FE06、FE07 |
| US2-1 | US2 DB01、BE01、FE01 |
| US2-2 | US2 DB05、BE03、BE04、AJ01 |
| US2-3 | US2 DB06、BE05、BE06、BE07、AJ01 |
| US2-4 | US2 DB08、DB09、DB10、DB11、DB12、BE08、BE09、BE10、AJ01 |
| US3-1 | US3 DB01、AJ01 |
| US3-2 | US3 BE02、BE03、BE06、BE07、FE02 |
| US3-3 | US3 FE01 |

純棋規無須依賴瀏覽器傳輸，公開 OnlineRoom 與 HTTP 分別驗判定和合約。重播、授權、精準時間及保存值由後端與真庫掌握，畫面以使用者可見結果取證。FR-014、FR-017、FR-018 的文字呈現、既有模式可操作性及樣式以實際 DOM 和使用者操作驗證。NFR-001／SC-002 的門檻以雙頁實測；單一 HTTP 回應只提供起算時點。跨故事的兩個驗收情境分別由 FR-015 的原房讀回、FR-016 的授權、重播、競爭及唯一裁定保護。

## 風險與未涵蓋

| 影響 | 可取證範圍 | 待具備的能力或依據 |
| --- | --- | --- |
| C39–C63、C81、C84–C85 的命令寫入者與觸發順序 | HTTP 可核對實際授權、回應及首讀。隔離 Store 可以對照同前提的命令，證明該次獨立呼叫的棋步、勝方、會籍與時間等持久效果。 | 參考僅有 Store 簽名與 SELECT 摘錄。真應用需核對完整交易、回滾、Clock／抽籤注入及排程接線；HTTP context 的排程若先提交，首讀不能歸因給 HTTP 路由。 |
| C40、C43、C48、C52、C60、C63、C81 的等待持久狀態 | HTTP／Store 回傳可查可見等待；領域可查時間計算；members/savedGame 能查無新棋步、無提前裁定、未續期。 | 缺直接唯讀的房況入口；sync 可能先修正狀態，無法證明 `paused` 已由指定交易保存。 |
| C58、C59、C62、C63、C85 的聊天前置裁定及時間變化 | 房內 GET 可查是否多寫訊息，Store 首讀可查棋局、勝方和時間；原 HTTP 可查操作資格。 | 無公開聊天 Store、HTTP 排程單獨暫停或提交來源證據；POST、定時評估、同步或別的命令可能各自先裁定。B 被釋位後 members 不再回傳他的時間，C57、C61 只能檢查仍有效席位的時間。 |
| C06、C09、C23、C73、C79、C84 的交易先後 | 競爭案查唯一提交、席位或序號，先後案在首次提交及首讀後送另一命令。 | 同時起跑無法指定真實鎖定與提交順序，首讀只能證明已完成的先後，不證明特定重疊交錯。 |
| C80 的部分交易失敗 | 已提交但遺失回應可透過原操作重播驗 C02、C07、C22、C72 的唯一性；丟棄回應所需控制待測試接線。 | 缺可驗證的交易中斷點；無從指定在已寫部分結果但尚未提交時精準失敗。 |
| C87 的定時交易失敗及重試 | C51–C53 獨立評估無故障分支。 | 缺故障注入時點及排程實際執行證據，未規劃部分寫入失敗後的回滾歸因和下一輪重試斷言。 |
| C31、C32、C83 的晚到輸入與 C35 的本機量測 | 公開回應與可見畫面提供盤面與時間。 | 需要在實際瀏覽器測試接線上控制回應送達順序，並建立共同單調時間基準。現有輸入是規劃和參考摘錄，未提供可跑的應用。 |
| C33 的人機原有策略 | 模式入口、回合、合法走棋和輪替可核對。 | 既有演算法及難度缺規格與可執行版本，沒有可比對的具體選欄。 |
| HTTP 細節及可用資源 | OpenAPI 是 wire 斷言依據，Java 摘錄只證明公開宣告。對未規定的拒絕優先序、聊天送出按鈕原文以及 Store 拒絕型別按可見語意檢驗。 | Service 摘錄的快照及收據欄位和 OpenAPI 並非完全一致，另缺完整的啟動、遷移、UI 雛形及測試執行接線。應用實作時須核對合約和可用控制。 |

風險來源：[規格](project/specs/001-connect-four-online/spec.md)、[合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI](project/specs/001-connect-four-online/ui/plan.md)、[研究 §2–4](project/specs/001-connect-four-online/research.md)、[固定選案](selected.md)。
