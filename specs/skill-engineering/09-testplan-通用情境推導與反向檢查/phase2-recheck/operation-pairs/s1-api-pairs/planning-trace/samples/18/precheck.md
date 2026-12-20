# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：適用規格 `specs/001-connect-four-online/`。以下 S、P、R、H、D、U 依序指該目錄的 `spec.md`、`plan.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。本文路徑相對專案根。
- **不納入**：
  - 線上技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單由 S 排除於首版。所有已編號 FR、NFR、SC 均納入。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建房、準備、行棋與同步是其他故事的起點。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已驗證的一手棋局、會員憑證與同步。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用對局 Fixture 與原席位重整／重啟。聊天觸發逾期的案例於 B4 可用後驗證。 |

- US1 提供房間與棋局，US2 提供續局與期限，US3 在已驗證的房間、棋局及續局上添加聊天。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | U §3 O1/O5、§4 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | U §3 O2、§4–5 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | U §3 O3、§4 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | U §3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | H createRoom/joinRoom/markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | H playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | H syncRoom/leaveRoom、info.description | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | H sendMessage/listMessages、Message | US2、US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | D D1、收據與唯一席位 | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | D D2、終態與棋步 | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | D D3、last_seen_at | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | D D4、sequence_number | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 規則與 Store、Spring Boot Test HTTP、Testcontainers MySQL、JaCoCo | `mvn -f connect-four/backend/pom.xml verify`；P backend/src/test/java/tw/connectfour/，R §4 |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium 真雙頁、同源前端與 HTTP | `npm --prefix connect-four/frontend run test:e2e`；P frontend/tests/，R §4 |

B4 與 D4 由 HTTP 接真 MySQL。第一個直接 Store 案自 DB-01 開始。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### US1 與朋友從建房玩到終局（P1）

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| Store.registerRoom/joinRoom/ready/members | D1、D2 | 席位、準備、收據與開局持久化 | HTTP 與顯示 |
| Store.play/moves/savedGame | D1、D2 | 棋步交易、保存與原收據 | 路由錯誤、畫面 |
| HTTP 建房、加入、ready、moves、sync、leave | B1、B2、B3 | Bearer、規則、API 接線 | 畫面套用順序 |
| 模式選單、等候房、棋盤 | F1、F2 | 真雙頁顯示、鎖盤與版本套用 | 資料提交的寫入者 |

Store 入口依 R §3 的公開宣告，最早可用於各 DB 案完成；HTTP 和畫面依 H/U 於各首次驗證案可用。所有入口為待開發規劃。

### US2 離線後在期限內續局（P2）

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| Store.sync、play、leave、assessRooms、members、savedGame | D1、D2、D3 | 原會員、時限、先讀持久結果、提交後副作用 | HTTP 實際授權及畫面；排程啟動 |
| POST sync、moves、leave | B2、B3 | Bearer、錯誤、快照和裁定 | 排程可能比 HTTP 更早寫入 |
| 原頁同步、離房、重整 | F2、F3 | 提示、斷線恢復、回合與鎖盤 | 交易寫入者 |

以下直接 Store 的操作帶入 Fixture 房 ID、發起者 tokenHash、環境摘要與 Clock/Instant。play 另帶棋局 ID、指定下一手和欄。沒有 HTTP context 的 Store 與 members/savedGame 唯讀依 R §3–4；這些驗證不涵蓋 Bearer 擷取或 HTTP 接線。HTTP 仍測原操作。

### US3 在同一房間交換訊息（P3）

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| POST messages、GET messages | B4、D4 | 真 MySQL 上同房權限、原文、順序、重送及回讀；GET 不續期或改盤 | 畫面純文字；背景能替 POST 提前完成逾時判定 |
| POST sync、Store.members/savedGame | B3、D2、D3 | 重整後房快照、寫入前後續期與裁定證據 | Store 唯讀不能送訊息；sync 可觸發額外裁定 |
| 房內聊天及原頁重整 | F4、F3 | 實際暱稱、純文字與恢復後順序 | 伺服器錯誤分支的完整覆蓋 |

H 定義讀寫。R §3 只證實 Store 的席位、棋步與棋局讀取，聊天交易無已知公開 Store 命令，故 D4 以 B4 接真 MySQL，於 BE-29 初次可用。

## 測試資料與環境

### 環境

- **資料庫**：每案開獨立 MySQL 8.4 InnoDB 容器 `connect_four_test`，先跑 Flyway，重啟案在案內沿用原容器及資料。每個表列分支重開 Fixture。直接 Store 案完成遷移後只保留容器與 JDBC 連線，計時前無 online HTTP context 或背景評估。R §3–4、D。
- **頁面**：Chromium 獨立瀏覽器情境，前後端測試服務 5194、8194。重整使用原分頁，保留 sessionStorage。延遲回應案控制首次新舊交付順序，快照來自同一次對局；其餘頁面在需要隔離時停止自動同步。R §2、§4、U §3。
- **時間**：業務時鐘固定 T＝2026-12-13T00:00:00Z，除標明外保持 T。T+n 使用 UTC 精準移至指定秒或微秒。性能量測以同一單調時鐘記錄頁面事件。R §3–4；參考 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java`。
- **亂數**：可控抽籤固定甲先，另以乙先驗證開局抽籤分支。甲、乙、丙、丁暱稱為小明、小華、小美、小安。每人使用不同有效 Bearer，Store 使用對應 tokenHash；跨房重送測試照案重用憑證。
- **請求資料**：請求內 `operationId` 用由序號 n 產生的 UUID `00000000-0000-4000-8000-` 接 12 位十進位 n。每案由 1 遞增，重送原樣複用，衝突案照指示重用。HTTP 的 roomId、gameId、code、memberId 取建房、入房或開局的回應。Store 的建房房碼用 `LOCAL1`，呼叫者分配的 roomId、memberId 以同一 UUID 形式分別使用序號 101、111–114，棋局 ID 由 ready 結果取得。Store 的 requestHash 為適用操作、目標與輸入標準化摘要，相同命令使用同一摘要。以公開回傳資料取證。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 獨立訪客 | 甲乙丙丁，無房、各自原憑證 | 四個獨立分頁或等價獨立 Bearer | US1 第一案前 |
| Store 單席 | LOCAL1 中甲未準備 | `registerRoom` 以環境識別、暱稱、甲 tokenHash、操作 1、摘要、T 建房 | US1 DB-01 後 |
| Store 雙席 | LOCAL1 中甲乙未準備 | Store 單席後，`joinRoom` 以 LOCAL1、乙 ID、暱稱、乙 tokenHash、操作 2、摘要、T 加入 | US1 DB-02 後 |
| Store 空盤 | 甲先手，雙席在線 | Store 雙席後兩席各 `ready`（房 ID、原 tokenHash、操作 3 與 4、摘要、T、甲先） | US1 DB-03 後 |
| Store 一手 | 甲已下第 1 手欄 1，乙待第 2 手 | Store 空盤後 `play` 以房 ID、甲 tokenHash、操作 5、摘要、棋局 ID、1、1、T | US1 DB-04 後 |
| HTTP 單席 | 甲與生成房碼 | 甲 POST /api/online/rooms，暱稱小明、操作 1 | US1 BE-01 後 |
| HTTP 雙席 | 甲乙未準備 | HTTP 單席後乙 POST /api/online/rooms/join，生成房碼、暱稱小華、操作 2 | US1 BE-02 後 |
| HTTP 空盤 | 已建一局，甲先 | HTTP 雙席後依序 POST ready，操作 3、4 | US1 BE-04 後 |
| HTTP 一手 | 甲落欄 1，乙待走 | HTTP 空盤後甲 POST moves，棋局 ID、第 1 手、欄 1、操作 5 | US1 BE-05 後 |
| 雙頁一手 | 原甲乙頁面，甲落欄 1 | 以 FE-01 步驟 1–3 建局並完成步驟 4 的第一手 | US1 FE-01 後 |
| Store 分離在線 | 甲時間 T，乙時間 T+2 或 T+29 | 使用「Store 一手」或需甲輪次時「Store 空盤」，僅乙在指定時點 sync(房 ID, 原 tokenHash, Clock)，後續停止同步 | US2 DB-05 後 |
| HTTP 分離在線 | 甲時間 T，乙時間 T+2 或 T+29 | 使用「HTTP 一手」或需甲輪次時「HTTP 空盤」，僅乙在指定時點以原 Bearer POST sync，無 body，後續停止同步 | US1 BE-04 後 |
| HTTP 兩訊息 | HTTP 一手與「你好」「輪到你」 | 甲乙分別 POST messages，操作 6、7，文字如左；以 GET 讀回 | US3 BE-29 後 |

棋盤座標用欄、底起列，七手直連四的盤面為甲在第 1 欄四顆、乙在第 2 欄三顆。換手以已確認手數的奇偶由先手推算。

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

**比對方式**。「等於」為數值、字元序列或結構一致。清單、棋步、棋盤按順序與位置比對。「恰好」無額外列、成員或格；「維持」與輸入前該欄位基線相同。棋盤以（欄、底起列）描述，未列的格皆空。存取回傳的勝者識別對應原成員。拒絕以合約 HTTP 狀態和 `code` 比對，無指定代碼時比對拒絕理由的可觀察意義。「鎖盤」為所有欄控制不可提交。時限含門檻。

**HTTP 記法**。建房為 POST /api/online/rooms，加入為 POST /api/online/rooms/join。其餘路徑後綴一律接在 /api/online/rooms/{roomId}，預設 POST。ready/leave body 為 `{"operationId":n}`，moves 為 `{"operationId":n,"gameId":棋局ID,"turnNumber":手數,"columnNumber":欄}`，messages POST 為 `{"operationId":n,"messageText":文字}`，加入為 `{"operationId":n,"code":房碼,"nickname":暱稱}`，建房為 `{"operationId":n,"nickname":暱稱}`。n 以環境規則展開。sync 無 body。讀聊天為 GET messages。所有具會員身分操作使用該席原 Bearer。

### US1 與朋友從建房玩到終局（P1）（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證

#### DB-01 建房交易保存原席位

- **類型**：TDD Slice
- **介面／seam**：D1／Store.registerRoom、members
- **意圖**：防止重送另建一房
- **前置條件**：Fixture「獨立訪客」與環境「資料庫」、「請求資料」
- **輸入**：registerRoom(LOCAL1、甲、操作 1、T)，同輸入重送
- **觀測通道**：原 Admission、重送 Admission、members(房 ID)
- **預期輸出**：兩次房及成員識別和收據一致；members 恰有小明原席
- **必須不變**：首次提交後的有效席位及準備狀態
- **預期 Red**：重試回第二房或第二席
- **需求依據**：FR-001、FR-015、FR-016、US1-1

#### DB-02 同次加入僅分配一席

- **類型**：TDD Slice
- **介面／seam**：D1／Store.joinRoom、members
- **意圖**：防止重送加入多分配席位
- **前置條件**：Fixture「Store 單席」
- **輸入**：joinRoom(LOCAL1、乙、操作 2、T) 並重送相同摘要
- **觀測通道**：Admission 與 members(房 ID)
- **預期輸出**：同一乙識別與收據；兩有效席恰為甲乙
- **必須不變**：甲原席
- **預期 Red**：乙重送回不同席或失去原收據
- **需求依據**：FR-001、FR-002、FR-015、FR-016、US1-1

#### DB-03 兩席準備只建一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready、savedGame
- **意圖**：防止重複準備重開棋局
- **前置條件**：Fixture「Store 雙席」
- **輸入**：甲乙各以操作 3、4 ready，取樣先後與重疊提交；再重送操作 4。各以甲先、乙先重做
- **觀測通道**：Membership、每次關鍵提交後 savedGame(房 ID)
- **預期輸出**：首位準備時未開局（先後組）；兩位完成後只有一個棋局 ID、0 棋步、先手等於抽籤結果；重送回原收據
- **必須不變**：雙方原席位
- **預期 Red**：一人準備已開局、重送後換局或抽籤變更先手
- **需求依據**：FR-003、FR-015、FR-016、US1-3

#### DB-04 重複落子只提交一次

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.play、moves、savedGame
- **意圖**：防止同一手重送重複保存
- **前置條件**：Fixture「Store 空盤」
- **輸入**：甲以操作 5、第 1 手、欄 1 同時請求兩次，或首回應未交付後重送
- **觀測通道**：兩次 Played、首次唯讀 moves(棋局 ID) 與 savedGame(房 ID)
- **預期輸出**：兩份收據同為第 1 手欄 1 底列；只保存一份棋步；下一手為 2、輪乙
- **必須不變**：原棋局及先手
- **預期 Red**：兩顆棋或回合切換兩次
- **需求依據**：FR-004、FR-005、FR-015、FR-016、SC-003、US1-4

#### BE-01 建房回應

- **類型**：TDD Slice
- **介面／seam**：B1／建房
- **意圖**：防止建房未提供可分享的房碼
- **前置條件**：Fixture「獨立訪客」
- **輸入**：甲建房操作 1、暱稱小明
- **觀測通道**：HTTP
- **預期輸出**：201，room.code 非空，持有小明一席，youMemberId 對應甲
- **必須不變**：無，首次建房
- **預期 Red**：房碼缺少
- **需求依據**：FR-001、US1-1

#### BE-02 加入同房

- **類型**：TDD Slice
- **介面／seam**：B1／加入
- **意圖**：防止持有效房碼加入錯房
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：乙以甲房碼、暱稱小華送操作 2，重送相同請求
- **觀測通道**：HTTP
- **預期輸出**：201，room.id 等於甲房 ID，會員清單為甲乙，乙重送同一收據
- **必須不變**：甲房碼及原席
- **預期 Red**：加入取得其他房 ID 或第二席
- **需求依據**：FR-001、FR-016、US1-1

#### BE-03 末席競爭

- **類型**：TDD Slice
- **介面／seam**：B1、D1／加入、Store.members
- **意圖**：防止同房最後一席被超額分配
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：乙和丙以各自暱稱及甲房碼競爭加入，操作 2、3；另以 HTTP 雙席重驗丙單獨加入
- **觀測通道**：HTTP；首次 members(房 ID)
- **預期輸出**：競爭恰一個 201、另一個 409 ROOM_FULL；已兩席組必為 409 ROOM_FULL；恰兩位有效會員
- **必須不變**：甲原席
- **預期 Red**：第三席保存成功
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 開局與同步一致

- **類型**：TDD Slice
- **介面／seam**：B1、B3／ready、sync
- **意圖**：防止雙席看到不同開局
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：甲 ready 3、乙 ready 4，乙重送 4；甲乙各 sync
- **觀測通道**：HTTP
- **預期輸出**：甲單獨準備仍 waiting；兩席各回同一 playing 棋局、空盤、甲先、turnNumber 1；乙重送同原收據
- **必須不變**：原座位
- **預期 Red**：兩頁取得不同 game.id 或先手
- **需求依據**：FR-003、FR-004、FR-016、US1-3

#### BE-05 合法落子的重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2、B3／moves、sync
- **意圖**：防止棋子未落入最低空位
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：甲 moves(5,1,1)，乙 moves(6,2,1)；完成每手後各席 sync
- **觀測通道**：HTTP
- **預期輸出**：兩手皆 200；第一手 (1,1) 甲，第二手 (1,2) 乙；手數依序 1、2，輪到乙、甲；兩席同步相同盤與當前玩家
- **必須不變**：棋局識別、先手
- **預期 Red**：第二棋覆蓋第一棋或落空格以上
- **需求依據**：FR-004、FR-005、US1-4

#### BE-06 HTTP 重複落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.moves
- **意圖**：防止 HTTP 重送重複生效
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：甲同時以相同操作 5、棋局 ID、手數 1、欄 1 送兩次；另測首回應遺失後重送
- **觀測通道**：HTTP；Store.moves(棋局 ID)
- **預期輸出**：兩次 200，收據同為第 1 手欄 1 底列；唯讀只有一筆，最新快照輪乙，第 2 手待走
- **必須不變**：原棋局 ID
- **預期 Red**：第二次回另一棋步或多一筆持久棋步
- **需求依據**：FR-005、FR-016、SC-003、US1-4

#### BE-07 等候離開清除準備

- **類型**：TDD Slice
- **介面／seam**：B1、B3、D1／ready、leave、加入、Store.members
- **意圖**：防止補位時繼承準備
- **前置條件**：Fixture「HTTP 雙席」；甲 ready 操作 3
- **輸入**：乙 leave 操作 4，同一請求重送；於首次 members 之後丙用生成房碼以小美加入，操作 5
- **觀測通道**：leave 回應；每次 leave 後先 members，再看加入回應
- **預期輸出**：離房重送回原收據且 room=null；首次讀只剩未準備的甲；補位後兩席未準備且 waiting
- **必須不變**：甲座位與房碼
- **預期 Red**：甲仍準備或乙仍佔座
- **需求依據**：FR-007、FR-016、US1-7

#### BE-08 失效房碼

- **類型**：TDD Slice
- **介面／seam**：B1、B3／leave、加入
- **意圖**：防止用失效房碼入房
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：甲 leave 操作 2；丙用舊碼小美加入操作 3；獨立空庫用 LOCAL1 重驗未知房碼
- **觀測通道**：HTTP
- **預期輸出**：兩分支均 404 ROOM_NOT_FOUND
- **必須不變**：已退出的甲席不復活
- **預期 Red**：舊碼加入成功
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-09 同操作鍵的不同內容

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D2／建房、moves、Store.moves
- **意圖**：防止同操作識別覆用另一個請求
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：甲以原操作 5 改欄為 2；另以操作 5 建房暱稱小明；第三組在已開局的另一房以原操作 5 送欄 1
- **觀測通道**：HTTP、Store.moves(兩房棋局 ID)
- **預期輸出**：均 409 OPERATION_CONFLICT；另一房不出現被拒棋步
- **必須不變**：先前棋步與原房座位
- **預期 Red**：另一目標或欄得到成功收據
- **需求依據**：FR-016

#### BE-10 錯輪拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.savedGame
- **意圖**：防止錯輪仍確認落子
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：甲 moves(6,2,2)
- **觀測通道**：HTTP；回應後先以 savedGame(房 ID) 讀棋步與結果，再 sync 讀盤及手數
- **預期輸出**：409 WRONG_TURN
- **必須不變**：原一手，回合與盤面維持原值
- **預期 Red**：出現新增棋步或拒絕後仍讀到改寫棋盤
- **需求依據**：FR-005、US1-5

#### BE-11 錯手數拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.savedGame
- **意圖**：防止錯手數仍確認落子
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：乙 moves(6,1,2)，獨立重驗手數 3；另以乙第 2 手欄 2 帶另一局 gameId
- **觀測通道**：HTTP；回應後先以 savedGame(房 ID) 讀棋步與結果，再 sync 讀盤及手數
- **預期輸出**：409 STALE_TURN
- **必須不變**：原一手，回合與盤面維持原值
- **預期 Red**：出現新增棋步或拒絕後仍讀到改寫棋盤
- **需求依據**：FR-005、US1-5

#### BE-12 滿欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.savedGame
- **意圖**：防止滿欄仍確認落子
- **前置條件**：Fixture「HTTP 空盤」；雙方交替 6 手全下欄 3，操作 5–10
- **輸入**：甲 moves(11,7,3)
- **觀測通道**：HTTP；回應後先以 savedGame(房 ID) 讀棋步與結果，再 sync 讀盤及手數
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：原六手直欄交錯，回合與盤面維持原值
- **預期 Red**：出現新增棋步或拒絕後仍讀到改寫棋盤
- **需求依據**：FR-005、US1-5

#### BE-13 越界拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.savedGame
- **意圖**：防止越界仍確認落子
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：乙 moves(6,2,0)，獨立重驗欄 8
- **觀測通道**：HTTP；回應後先以 savedGame(房 ID) 讀棋步與結果，再 sync 讀盤及手數
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：原一手，回合與盤面維持原值
- **預期 Red**：出現新增棋步或拒絕後仍讀到改寫棋盤
- **需求依據**：FR-005、US1-5

#### BE-14 終局後落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.savedGame
- **意圖**：防止終局後落子仍確認落子
- **前置條件**：Fixture「HTTP 空盤」；欄 1、2 交替 7 手，操作 5–11，甲已勝
- **輸入**：乙 moves(12,8,2)
- **觀測通道**：HTTP；回應後先以 savedGame(房 ID) 讀棋步與結果，再 sync 讀盤及手數
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：原七手、連四結果、甲勝，回合與盤面維持原值
- **預期 Red**：出現新增棋步或拒絕後仍讀到改寫棋盤
- **需求依據**：FR-005、US1-5

#### BE-15 橫向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.savedGame
- **意圖**：防止終局判定偏離連四優先規則
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：由甲開始每手輪替，operationId 從 5 逐手加一，各組欄序獨立重建：[5,6,3,1,4,3,2]
- **觀測通道**：每手 HTTP 快照；最後一手後先讀 savedGame(房 ID)，再由兩席 sync
- **預期輸出**：第 7 手（欄 2、底起第 1 列）才終局，connect_four、甲勝；棋步與欄序相同，兩席快照一致，currentMemberId、turnNumber 皆空
- **必須不變**：先手及前綴棋步
- **預期 Red**：提前終局、最後仍 in_progress，或把滿盤連四判和
- **需求依據**：FR-006、FR-015、US1-6

#### BE-16 兩種斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.savedGame
- **意圖**：防止終局判定偏離連四優先規則
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：由甲開始每手輪替，operationId 從 5 逐手加一，各組欄序獨立重建：[3,3,5,6,1,1,4,7,5,7,7,6,7,3,6]；[2,4,1,6,5,1,3,3,7,3,1,1,2,2]
- **觀測通道**：每手 HTTP 快照；最後一手後先讀 savedGame(房 ID)，再由兩席 sync
- **預期輸出**：第 15 手（欄 6、底起第 3 列）才終局，connect_four、甲勝；棋步與欄序相同，兩席快照一致，currentMemberId、turnNumber 皆空。第 14 手（欄 2、底起第 3 列）才終局，connect_four、乙勝；棋步與欄序相同，兩席快照一致，currentMemberId、turnNumber 皆空
- **必須不變**：先手及前綴棋步
- **預期 Red**：提前終局、最後仍 in_progress，或把滿盤連四判和
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 滿盤判定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.savedGame
- **意圖**：防止終局判定偏離連四優先規則
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：由甲開始每手輪替，operationId 從 5 逐手加一，各組欄序獨立重建：[4,6,2,5,7,6,6,6,6,2,3,3,2,1,4,5,3,4,5,5,4,6,5,5,4,2,7,4,3,2,7,7,2,7,7,3,3,1,1,1,1,1]；[2,3,2,2,1,5,1,1,3,6,3,2,2,5,1,6,4,6,5,4,2,7,3,5,1,3,4,3,5,4,7,1,7,5,6,7,6,6,4,7,7,4]
- **觀測通道**：每手 HTTP 快照；最後一手後先讀 savedGame(房 ID)，再由兩席 sync
- **預期輸出**：第 42 手（欄 1、底起第 6 列）才終局，draw、勝者空；棋步與欄序相同，兩席快照一致，currentMemberId、turnNumber 皆空。第 42 手（欄 4、底起第 6 列）才終局，connect_four、乙勝；棋步與欄序相同，兩席快照一致，currentMemberId、turnNumber 皆空
- **必須不變**：先手及前綴棋步
- **預期 Red**：提前終局、最後仍 in_progress，或把滿盤連四判和
- **需求依據**：FR-006、FR-015、US1-6


#### BE-18 房外不能準備已入房玩家

- **類型**：TDD Slice
- **介面／seam**：B1、D1／ready、Store.members
- **意圖**：防止持房碼的外部憑證更改其他玩家準備
- **前置條件**：Fixture「HTTP 雙席」；丙有房碼和測試用房 ID
- **輸入**：丙 ready(3)
- **觀測通道**：HTTP 與首次 members(房 ID)
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：甲乙原席均仍未準備
- **預期 Red**：丙改寫任一玩家的準備狀態
- **需求依據**：FR-016

#### BE-19 房外不能落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、Store.moves
- **意圖**：防止持棋局 ID 的外部憑證落子
- **前置條件**：Fixture「HTTP 空盤」；丙持房與棋局 ID
- **輸入**：丙 moves(5,1,1)
- **觀測通道**：HTTP 與首次 moves(棋局 ID)
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：棋步為 0
- **預期 Red**：房外憑證能使盤增加一手
- **需求依據**：FR-016

#### BE-20 房外不能離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1／leave、Store.members
- **意圖**：防止外部憑證清除房內成員
- **前置條件**：Fixture「HTTP 雙席」；丙持房碼與測試用房 ID
- **輸入**：丙 leave(3)
- **觀測通道**：HTTP 與首次 members(房 ID)
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：兩席仍在房且未準備
- **預期 Red**：任何原席被移除
- **需求依據**：FR-016

#### BE-21 同一操作鍵競爭不同房間

- **類型**：TDD Slice
- **介面／seam**：B1、D1／加入、Store.members
- **意圖**：防止相同憑證操作鍵跨房提交兩筆
- **前置條件**：Fixture「HTTP 單席」；丁以操作 2 和暱稱小安建另一單席房
- **輸入**：乙以同一操作 3、暱稱小華與各房碼同時送加入；兩命令均結束後，再以原勝方請求重送
- **觀測通道**：兩個 HTTP 結果；首讀兩房 members(房 ID)
- **預期輸出**：恰一 201 和一 409 OPERATION_CONFLICT；勝方重送同原收據；一房兩席、一房一席
- **必須不變**：每房原房主身份和席位
- **預期 Red**：兩邊都回成功，或敗方拒絕卻留下乙席
- **需求依據**：FR-002、FR-016

#### FE-01 雙頁建房至七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／建房、準備、棋盤
- **意圖**：防止朋友無法完成一局線上四子棋
- **前置條件**：Fixture「獨立訪客」，環境「頁面」、「亂數」
- **輸入**：
  1. 甲選「線上雙人」，填小明按「建立房間」。
  2. 乙填小華與甲頁房碼，按「加入房間」。
  3. 兩頁依序按「準備」。
  4. 從目前行棋者起，雙頁交替選欄 1、2、1、2、1、2、1。第一手記錄甲頁確認成功至乙頁同時顯示該棋步與新回合時間。
- **觀測通道**：兩頁使用者可見狀態；第一手兩個單調時間戳
- **預期輸出**：
  1. 等候房顯示生成房碼與小明一席。
  2. 兩頁為同房，對應小明、小華兩席。
  3. 兩頁同一空盤，按環境抽籤控制由甲先；甲顯示「輪到你了」，乙顯示「等待對手落子」。
  4. 第 1 到 6 手兩頁同盤、同手數與當前玩家，僅當前玩家可落子；第一手從甲頁確認至乙頁棋步與新回合出現 ≤ 2 秒。第 7 手甲欄 1 底起四顆，乙欄 2 底起三顆，兩頁顯示「小明獲勝」並鎖盤。
- **必須不變**：兩席、房碼及已確認棋步
- **預期 Red**：兩頁結果不同、未在七手終局，或第一手延遲超過 2 秒
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到快照

- **類型**：TDD Slice
- **介面／seam**：F2、B3／已確認棋盤與 sync
- **意圖**：防止舊回應覆蓋已確認棋盤
- **前置條件**：Fixture「雙頁一手」；保留該手後乙的 sync 回應
- **輸入**：乙點欄 2 取得更新盤面後，先交付新快照，再向乙頁交付所保留的回應
- **觀測通道**：乙頁第二次交付前後，下一次 sync 交付前
- **預期輸出**：兩次觀察均顯示甲 (1,1)、乙 (2,1)、2 手及「等待對手落子」
- **必須不變**：新的棋盤、手數、回合
- **預期 Red**：舊回應使畫面回到 1 手或開放乙落子
- **需求依據**：FR-004、US1-4

#### FE-03 房滿與失效提示

- **類型**：TDD Slice
- **介面／seam**：F1／加入表單
- **意圖**：防止不可加入時沒有明確原因
- **前置條件**：環境「頁面」；依 FE-01 步驟 1–2 建立雙頁等候房；另建甲單席並按「離開房間」
- **輸入**：丙輸入小美及兩席等候房房碼按「加入房間」；另以甲關房前取得的房碼重驗
- **觀測通道**：丙頁回饋與原頁座位
- **預期輸出**：分別顯示「房間已滿」「找不到房間，或房碼已失效」
- **必須不變**：房滿組仍為原甲乙兩席
- **預期 Red**：空白提示或丙進入房內
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-04 同機模式輪替

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、同機棋盤
- **意圖**：防止同機入口無法完成紅黃輪替
- **前置條件**：環境「頁面」初始首頁
- **輸入**：選「同機雙人」，依序按欄 1、2
- **觀測通道**：同機棋盤
- **預期輸出**：兩顆棋位於底列欄 1、2 且色不同，第三手輪首位
- **必須不變**：第一顆棋的位置與顏色
- **預期 Red**：第二手不切換玩家
- **需求依據**：FR-017、US1-8

#### FE-05 人機模式應手

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、人機棋盤
- **意圖**：防止人機入口無法完成對手回合
- **前置條件**：環境「頁面」初始首頁
- **輸入**：選「人機對戰」，玩家取得首回合時選欄 4
- **觀測通道**：人機棋盤與控制
- **預期輸出**：顯示玩家、電腦席位；等電腦期間停用輸入；電腦應手後盤只增加一顆並交還玩家
- **必須不變**：玩家已落棋位置
- **預期 Red**：電腦未應手或其回合可插入玩家第二手
- **需求依據**：FR-017、US1-8

#### FE-06 線上桌遊樣式

- **類型**：TDD Slice
- **介面／seam**：F1、F2／房間與棋盤
- **意圖**：防止線上棋盤偏離 UI 視覺規格
- **前置條件**：Fixture「雙頁一手」再由乙選欄 2
- **輸入**：查看背景、兩顆棋與頁面字體
- **觀測通道**：Chromium 畫面和計算樣式
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C，字體堆疊 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；欄按鈕可聚焦且棋色可讀為文字
- **必須不變**：棋步、手數
- **預期 Red**：棋色不符或欄無法聚焦
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（P2）（開發順序 2）

- **涵蓋需求**：FR-005、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-07 驗證

#### DB-05 5 秒確認暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止暫離判定偏離 5 秒門檻
- **前置條件**：Fixture「Store 一手」
- **輸入**：各重建棋局，在 T+4.999999、T+5 或 T+5.000001 秒僅乙 sync，一次
- **觀測通道**：Membership、首次 members/savedGame(房 ID)
- **預期輸出**：房間依序 playing、paused、paused；乙時間等於同步時點
- **必須不變**：甲時間 T；1 手、結果 in_progress
- **預期 Red**：達 T+5 已過卻仍 playing 或尚未達 5 秒已暫停
- **需求依據**：FR-009、FR-010、US2-2

#### DB-06 截止前原席返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止期限內原席被當作過期
- **前置條件**：Fixture「Store 一手」
- **輸入**：乙在 T+29 秒 sync，甲在 T+29.999999 秒以原憑證 sync
- **觀測通道**：甲回應；首次 members/savedGame(房 ID)
- **預期輸出**：甲仍在原席，時間 T+29.999999，playing；仍輪乙
- **必須不變**：乙在線時間 T+29、原棋局與一手
- **預期 Red**：甲仍 expired、席位改變或棋局未恢復
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-07 落子觸發單方逾時（甲）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.play、savedGame、members
- **意圖**：防止甲的play回應前漏保存應有的終局
- **前置條件**：Fixture「Store 分離在線」由「Store 空盤」建立，乙時間 T+29 秒，甲待走
- **輸入**：甲 play(操作 6、第 1 手、欄 2、T+30 秒)；不啟動 HTTP 或定時評估
- **觀測通道**：命令返回後、任何同步或其他寫入前，首次 savedGame(房 ID)，接著 members(房 ID)
- **預期輸出**：保存 timeout、乙勝；落子拒絕；乙時間為 T+29
- **必須不變**：原棋步及棋局；甲 lastSeenAt 為 T
- **預期 Red**：命令回應後首讀仍 in_progress、勝者錯誤，或甲時間被續期
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-08 落子觸發單方逾時（乙）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.play、savedGame、members
- **意圖**：防止乙的play回應前漏保存應有的終局
- **前置條件**：Fixture「Store 分離在線」由「Store 一手」建立，乙時間 T+29 秒，乙待走
- **輸入**：乙 play(操作 6、第 2 手、欄 2、T+30 秒)；不啟動 HTTP 或定時評估
- **觀測通道**：命令返回後、任何同步或其他寫入前，首次 savedGame(房 ID)，接著 members(房 ID)
- **預期輸出**：保存 timeout、乙勝；落子拒絕；乙時間為 T+29
- **必須不變**：原棋步及棋局；甲 lastSeenAt 為 T
- **預期 Red**：命令回應後首讀仍 in_progress、勝者錯誤，或甲時間被續期
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-09 同步觸發單方逾時（甲）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.sync、savedGame、members
- **意圖**：防止甲的sync回應前漏保存應有的終局
- **前置條件**：Fixture「Store 分離在線」由「Store 一手」建立，乙時間 T+29 秒，乙待走
- **輸入**：甲 sync(T+30 秒)；不啟動 HTTP 或定時評估
- **觀測通道**：命令返回後、任何同步或其他寫入前，首次 savedGame(房 ID)，接著 members(房 ID)
- **預期輸出**：保存 timeout、乙勝；回傳原席可讀裁定，甲仍於 T
- **必須不變**：原棋步及棋局；甲 lastSeenAt 為 T
- **預期 Red**：命令回應後首讀仍 in_progress、勝者錯誤，或甲時間被續期
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 同步觸發單方逾時（乙）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.sync、savedGame、members
- **意圖**：防止乙的sync回應前漏保存應有的終局
- **前置條件**：Fixture「Store 分離在線」由「Store 一手」建立，乙時間 T+29 秒，乙待走
- **輸入**：乙 sync(T+30 秒)；不啟動 HTTP 或定時評估
- **觀測通道**：命令返回後、任何同步或其他寫入前，首次 savedGame(房 ID)，接著 members(房 ID)
- **預期輸出**：保存 timeout、乙勝；乙回傳可操作原席，乙 lastSeenAt 更新到 T+30
- **必須不變**：原棋步及棋局；甲 lastSeenAt 為 T
- **預期 Red**：命令回應後首讀仍 in_progress、勝者錯誤，或甲時間被續期
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-11 離房觸發單方逾時（甲）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members
- **意圖**：防止甲的leave回應前漏保存應有的終局
- **前置條件**：Fixture「Store 分離在線」由「Store 一手」建立，乙時間 T+29 秒，乙待走
- **輸入**：甲 leave(操作 6、T+30 秒)；不啟動 HTTP 或定時評估
- **觀測通道**：命令返回後、任何同步或其他寫入前，首次 savedGame(房 ID)，接著 members(房 ID)
- **預期輸出**：保存 timeout、乙勝；到期離開拒絕；甲保有原席
- **必須不變**：原棋步及棋局；甲 lastSeenAt 為 T
- **預期 Red**：命令回應後首讀仍 in_progress、勝者錯誤，或甲時間被續期
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-12 離房觸發單方逾時（乙）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members
- **意圖**：防止乙的leave回應前漏保存應有的終局
- **前置條件**：Fixture「Store 分離在線」由「Store 一手」建立，乙時間 T+29 秒，乙待走
- **輸入**：乙 leave(操作 6、T+30 秒)；不啟動 HTTP 或定時評估
- **觀測通道**：命令返回後、任何同步或其他寫入前，首次 savedGame(房 ID)，接著 members(房 ID)
- **預期輸出**：保存 timeout、乙勝；乙離開可確認，已保存結果為逾時而非認輸
- **必須不變**：原棋步及棋局；甲 lastSeenAt 為 T
- **預期 Red**：命令回應後首讀仍 in_progress、勝者錯誤，或甲時間被續期
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-13 雙方逾期由 play 完成作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、members、savedGame
- **意圖**：防止雙方到期未保存作廢
- **前置條件**：Fixture「Store 一手」及另一組「Store 空盤」；乙於 T+2 秒 sync 後停止確認；在 T+30 秒以 Store.assessRooms 評估一次，savedGame 首讀仍為 in_progress
- **輸入**：分資料組由乙在 T+32 秒發起 play(操作 6、第 2 手、欄 2)，另一組重建空盤後由仍輪到的甲發起 play(操作 6、第 1 手、欄 2)；除目標命令外停止評估
- **觀測通道**：回應後先 savedGame(房 ID)、再 members(房 ID)，在其他命令之前
- **預期輸出**：首讀 void、勝者空；操作拒絕
- **必須不變**：甲 lastSeenAt 為 T、乙為 T+2；原棋步（兩組分別為一手與空盤）
- **預期 Red**：首讀仍 in_progress、誤判一方獲勝，或任何期限更新
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 雙方逾期由 sync 完成作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止雙方到期未保存作廢
- **前置條件**：Fixture「Store 分離在線」由「Store 一手」建立，乙時間 T+2 秒 後停止確認；在 T+30 秒以 Store.assessRooms 評估一次，savedGame 首讀仍為 in_progress
- **輸入**：分資料組由甲或乙在 T+32 秒發起 sync；除目標命令外停止評估
- **觀測通道**：回應後先 savedGame(房 ID)、再 members(房 ID)，在其他命令之前
- **預期輸出**：首讀 void、勝者空；原席可讀裁定
- **必須不變**：甲 lastSeenAt 為 T、乙為 T+2；原一手
- **預期 Red**：首讀仍 in_progress、誤判一方獲勝，或任何期限更新
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 雙方逾期由 leave 完成作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.leave、members、savedGame
- **意圖**：防止雙方到期未保存作廢
- **前置條件**：Fixture「Store 分離在線」由「Store 一手」建立，乙時間 T+2 秒 後停止確認；在 T+30 秒以 Store.assessRooms 評估一次，savedGame 首讀仍為 in_progress
- **輸入**：分資料組由甲或乙在 T+32 秒發起 leave(操作 6)；除目標命令外停止評估
- **觀測通道**：回應後先 savedGame(房 ID)、再 members(房 ID)，在其他命令之前
- **預期輸出**：首讀 void、勝者空；操作拒絕
- **必須不變**：甲 lastSeenAt 為 T、乙為 T+2；原一手
- **預期 Red**：首讀仍 in_progress、誤判一方獲勝，或任何期限更新
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 一方到期且另一方仍離線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、play、leave、members、savedGame
- **意圖**：防止非同步命令將尚可返回的玩家當作已返回
- **前置條件**：Fixture「Store 分離在線」由「Store 一手」建立，乙時間 T+2 秒，此後無確認
- **輸入**：重建各分支，T+30 秒甲 sync、甲 leave(6)、乙 play(6,第 2 手,欄 2) 分別作為唯一觸發；首讀後乙於 T+31 秒 sync
- **觀測通道**：各命令返回後立即 savedGame、members；最後乙 sync 回應
- **預期輸出**：首讀 in_progress、無勝方；甲 sync 讀 paused，甲 leave 和乙 play 拒絕；乙 sync 返回後才讀 timeout、乙勝
- **必須不變**：首讀兩席時刻 T／T+2、棋局及一手
- **預期 Red**：非同步呼叫將乙視為在線裁定乙勝，或首讀甲時間續期
- **需求依據**：FR-009、FR-010、FR-015、US2-2、US2-4

#### DB-17 無人操作的定時評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms、members、savedGame
- **意圖**：防止無使用者請求時不保存逾時終局
- **前置條件**：Fixture「Store 分離在線」由「Store 一手」建立，乙時間 T+29 秒
- **輸入**：T+30 秒僅 assessRooms(Clock) 一次，隨即讀取，不執行 sync
- **觀測通道**：首次 savedGame(房 ID) 與 members(房 ID)
- **預期輸出**：原棋局保存 timeout、乙勝
- **必須不變**：棋步與兩席上次在線 T、T+29
- **預期 Red**：結果仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-18 期限內暫離者可認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、members、savedGame
- **意圖**：防止仍具資格的離線成員離開時被錯當成逾期
- **前置條件**：Fixture「Store 一手」；T+5 由乙 sync 使房進入 paused
- **輸入**：各自重建，T+5 由甲、乙分別 leave(6)，同一命令重送
- **觀測通道**：命令回應；首次 savedGame(房 ID) 和 members(房 ID)
- **預期輸出**：保存 resignation，勝者為留下者；離開者失去有效席，重送原結果
- **必須不變**：盤面棋步；留存者最後在線為其原時刻
- **預期 Red**：拒絕認輸或勝者不是對手
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### DB-19 合法落子不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、members
- **意圖**：防止合法落子被計為確認在線
- **前置條件**：Fixture「Store 一手」
- **輸入**：乙於 T+4 秒 play(6,第 2 手,欄 2)
- **觀測通道**：Played 與首次 members(房 ID)
- **預期輸出**：接受第二手，兩席 lastSeenAt 都等於 T
- **必須不變**：兩席的期限基準
- **預期 Red**：乙 lastSeenAt 變成 T+4
- **需求依據**：FR-005、FR-010


#### DB-20 尚可返回的成員主動離房

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、members、savedGame
- **意圖**：防止另一席已過期時把離房誤當返回並改判勝方
- **前置條件**：Fixture「Store 分離在線」由「Store 一手」建立，乙時間 T+2 秒，此後兩頁均不確認
- **輸入**：T+30 乙單獨 leave(6)，甲已到期、乙仍在其期限內；不啟動定時評估
- **觀測通道**：命令回應後首次 savedGame(房 ID) 和 members(房 ID)
- **預期輸出**：乙有資格主動離開，保存 resignation，勝方甲；乙有效席清除
- **必須不變**：原一手、仍在房的甲時間 T
- **預期 Red**：乙被誤視為已返回而獲逾時勝，或首讀未裁定
- **需求依據**：FR-008、FR-010、FR-015、US2-1、US2-4

#### DB-21 等待另一席時拒絕到期方落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、members、savedGame
- **意圖**：防止到期者落子成為續期
- **前置條件**：Fixture「Store 分離在線」由「Store 空盤」建立，乙時間 T+2 秒，甲仍是第一手行棋者
- **輸入**：T+30 甲單獨 play(操作 5、第 1 手、欄 1、T+30 秒)
- **觀測通道**：回應後首次 savedGame 和 members；其他命令前
- **預期輸出**：拒絕，不記棋步；仍無勝方且 in_progress
- **必須不變**：原棋局及兩席時間 T、T+2
- **預期 Red**：拒絕後甲被續期，或誤判乙在線而獲勝
- **需求依據**：FR-005、FR-010、US2-4

#### BE-22 暫停拒絕在線者落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／sync、moves、savedGame
- **意圖**：防止等待重連期間仍可落子
- **前置條件**：Fixture「HTTP 一手」；T+5 秒乙 sync
- **輸入**：乙 moves(6,2,2)
- **觀測通道**：sync、moves 回應；首次 savedGame
- **預期輸出**：sync 顯示 paused，moves 409 GAME_PAUSED
- **必須不變**：原一手與結果 in_progress
- **預期 Red**：乙取得第二手
- **需求依據**：FR-009、FR-005、US2-2

#### BE-23 原憑證重啟復原

- **類型**：TDD Slice
- **介面／seam**：B1、B3／sync、加入
- **意圖**：防止服務重啟後失去原席
- **前置條件**：Fixture「HTTP 一手」，乙於 T+4 秒 sync
- **輸入**：關閉並重啟 HTTP，沿用原 DB；T+6 秒乙及甲各以原憑證 sync；丙用小美與原房碼加入(6)，並以自己憑證 sync
- **觀測通道**：HTTP
- **預期輸出**：兩席 playing，原識別、盤面及輪乙；丙不能加入或讀取原席
- **必須不變**：原房碼、棋局、原一手、結果
- **預期 Red**：返回不同席位、空盤，或丙取得原席
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-24 到期操作的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／moves、sync、leave、savedGame、members
- **意圖**：防止端點接受到期成員操作
- **前置條件**：Fixture「HTTP 一手」；乙在 T+29 sync；甲發 moves 分支由 HTTP 空盤開始以保留甲輪次
- **輸入**：各重建，T+30 秒甲 moves(6,1,2)、sync、leave(6) 或乙 moves(6,2,2)、sync、leave(6)，每次僅執行一個
- **觀測通道**：HTTP；首讀 savedGame、members，禁止其他客戶端 sync
- **預期輸出**：甲 moves/leave 403 RECONNECT_EXPIRED；甲 sync 200、canAct=false；乙 moves 拒絕、乙 sync 200、乙 leave 200 且 room=null；每組首讀 timeout 乙勝
- **必須不變**：棋步及甲最後在線 T
- **預期 Red**：到期者可落子、可離開或續期，或首讀錯誤終局
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### BE-25 雙方到期 HTTP 可讀作廢

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／moves、leave、sync、savedGame
- **意圖**：防止雙方到期回傳有效對局
- **前置條件**：Fixture「HTTP 分離在線」由「HTTP 一手」建立，乙時間 T+2 秒。甲送 moves 的分支用「HTTP 空盤」，乙仍於 T+2 秒 sync
- **輸入**：重建每個分支。T+32 秒甲 moves(6,1,2) 或乙 moves(6,2,2)，另由雙方各自重驗 leave(6) 與 sync；另以 T+32.000001 重驗邊界後
- **觀測通道**：HTTP；首讀 savedGame 及 members
- **預期輸出**：moves/leave 403 RECONNECT_EXPIRED；sync 200、canAct=false、result=void、勝方空；保存相同終局
- **必須不變**：原棋步（視前置條件為 0 或 1 手），兩席時間 T 與 T+2
- **預期 Red**：返回未裁定或有勝方
- **需求依據**：FR-010、FR-015、US2-4

#### BE-26 已裁定結果不可覆蓋

- **類型**：TDD Slice
- **介面／seam**：B3、D2／leave、sync、savedGame
- **意圖**：防止晚到離開改寫逾時裁定
- **前置條件**：Fixture「HTTP 一手」；乙在 T+29 sync，T+30 乙 sync 得 timeout
- **輸入**：乙操作 6 leave 並重送，T+31 後甲 sync
- **觀測通道**：HTTP、首次 savedGame
- **預期輸出**：重送相同離開收據；甲可讀同一 timeout 與乙勝，無操作資格
- **必須不變**：一手、終局種類、勝者及甲時間
- **預期 Red**：逾時勝敗變成認輸或勝者改變
- **需求依據**：FR-010、FR-016、US2-4


#### BE-27 等待和返回依首次事件判定

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／sync、moves、leave、savedGame、members
- **意圖**：防止 B3 把沒有續期資格的命令視為返回
- **前置條件**：Fixture「HTTP 分離在線」由「HTTP 一手」建立，乙時間 T+2 秒，無後續確認至 T+30 秒；甲落子分支用 HTTP 空盤，讓甲為行棋者
- **輸入**：各組只送一個 T+30 操作：甲 sync、甲 moves(6,1,2)、甲 leave(6)、乙 moves(6,2,2)。首讀後在 T+31 秒讓乙 sync。另從同前提改由乙直接 sync 作為唯一觸發
- **觀測通道**：HTTP、每次命令後先 savedGame、members；最後 read sync 回應
- **預期輸出**：甲 sync 為 paused、canAct=false，其 moves/leave 403 RECONNECT_EXPIRED，乙 moves 409 GAME_PAUSED；命令首讀均 in_progress。乙 sync 後才保存 timeout、乙勝
- **必須不變**：此前棋步與首讀兩席時刻 T、T+2
- **預期 Red**：尚未 sync 已裁定乙勝，或乙 sync 後仍未裁定
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### BE-28 已暫停的合資格成員仍可認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／leave、savedGame
- **意圖**：防止原玩家離開被當成回房而誤判勝者
- **前置條件**：Fixture「HTTP 分離在線」由「HTTP 一手」建立，乙時間 T+2 秒
- **輸入**：T+30 秒只由乙 leave(6)；甲已到期，乙仍有期限但不在線
- **觀測通道**：leave 回應；首次 savedGame(房 ID)
- **預期輸出**：200，保存 resignation、甲勝
- **必須不變**：原一手
- **預期 Red**：認輸被改判為乙逾時勝
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### FE-07 雙頁斷線後原位恢復與逾期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／對局、原頁重整
- **意圖**：防止斷線後遺失原棋局
- **前置條件**：Fixture「雙頁一手」，環境「時間」、「頁面」
- **輸入**：
  1. 隔離甲頁連線並停其同步，T+5 讓乙同步，嘗試點欄 2。
  2. T+29 秒讓乙同步，T+29.999999 秒恢復甲連線並重整原頁。另以相同前提重開一場，讓甲保持離線至 T+30 秒，再由乙同步、甲重整。
  3. 恢復組由乙點欄 2；到期組甲嘗試點欄 2。
- **觀測通道**：雙頁可見暱稱、棋盤、手數、回合及欄位控制
- **預期輸出**：
  1. 乙頁顯示「等待重連」、1 手、鎖盤。
  2. 恢復組甲回原座位、同盤 1 手並輪乙；到期組兩原頁顯示乙為逾時勝方。
  3. 恢復組兩頁同盤 2 手輪甲；到期組鎖盤，維持原 1 手及勝方。
- **必須不變**：同房、原棋局、首手座標；返回時保留原座位
- **預期 Red**：甲返回空棋盤、逾期仍可下棋或乙看不到裁定
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 離房的認輸提示

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止主動離開沒有向對手顯示勝負
- **前置條件**：Fixture「雙頁一手」
- **輸入**：甲選「離開房間」並確認「離開將判為認輸」
- **觀測通道**：乙頁結果、棋盤與欄控制
- **預期輸出**：顯示「小華獲勝。小明已認輸」，鎖盤
- **必須不變**：欄 1 底列的首手及總手數 1
- **預期 Red**：對手仍可落子或顯示錯誤勝者
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（P3）（開發順序 3）

- **涵蓋需求**：FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US2-4、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-09 驗證

#### BE-29 房內訊息排序

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D2／POST/GET messages、Store.savedGame
- **意圖**：防止兩席讀到不同的訊息順序
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：甲 POST messages(6,「你好」)，乙 POST messages(7,「輪到你」)，各席 GET messages；在等候房與甲七手獲勝的房間另跑同一組
- **觀測通道**：POST 收據、兩份 GET、首次 savedGame；借已驗證的 sync 讀盤
- **預期輸出**：兩份 GET 恰為第 1 筆小明「你好」、第 2 筆小華「輪到你」，同房發送者為原會員；POST 皆 200
- **必須不變**：一手組盤面及輪乙；等待組無棋局；終局組原終局
- **預期 Red**：兩席順序不同或聊天室改盤
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-30 房外不能讀取

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止房外憑證讀到訊息
- **前置條件**：Fixture「HTTP 兩訊息」；丙持房碼及測試用房 ID，無席位
- **輸入**：丙 GET messages
- **觀測通道**：丙 HTTP 回應；甲 GET messages 比對
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含訊息
- **必須不變**：兩筆原內容、順序
- **預期 Red**：丙能讀到任一原訊息
- **需求依據**：FR-013、SC-005、US3-2

#### BE-31 房外不能寫入

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止房外憑證插入訊息
- **前置條件**：Fixture「HTTP 兩訊息」；丙無席位
- **輸入**：丙 POST messages(8,「我是訪客」)
- **觀測通道**：丙 HTTP；回應後甲首次 GET messages
- **預期輸出**：403 ROOM_FORBIDDEN，清單只有原兩筆
- **必須不變**：原訊息及順序
- **預期 Red**：拒絕回應後仍讀到丙的訊息
- **需求依據**：FR-013、FR-016、US3-2

#### BE-32 純空白拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止純空白被寫入
- **前置條件**：Fixture「HTTP 兩訊息」
- **輸入**：甲 POST messages(8,兩個 U+0020)
- **觀測通道**：HTTP；回應後首次 GET messages
- **預期輸出**：400 MESSAGE_BLANK，清單恰兩筆
- **必須不變**：原內容及順序
- **預期 Red**：看到空白第三筆
- **需求依據**：FR-013、US3-2

#### BE-33 Unicode 碼位上限

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止以 UTF-16 單元取代 Unicode 碼位計數
- **前置條件**：Fixture「HTTP 兩訊息」
- **輸入**：每次重建後由甲 POST messages(8, 🟡 重複 99／100／101 次)
- **觀測通道**：HTTP；回應後首次 GET messages
- **預期輸出**：99、100 均 200、第三筆完整等於輸入；101 為 400 MESSAGE_TOO_LONG，無第三筆
- **必須不變**：前兩筆內容及順序
- **預期 Red**：100 個碼位被拒或 101 個碼位入庫
- **需求依據**：FR-013、US3-2

#### BE-34 訊息重送

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止遺失回應後重送產生重複訊息
- **前置條件**：Fixture「HTTP 兩訊息」
- **輸入**：甲 POST messages(8,「再見」)；各組並送同操作兩次或在首次回應未交付後重送
- **觀測通道**：兩份收據；回應後首次 GET messages
- **預期輸出**：兩次回傳相同第 3 筆收據；恰三筆
- **必須不變**：前兩筆內容及順序
- **預期 Red**：回原收據但資料多一筆
- **需求依據**：FR-012、FR-016

#### BE-35 兩席競爭訊息序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止同時訊息共用序號
- **前置條件**：Fixture「HTTP 兩訊息」
- **輸入**：甲 POST messages(8,「再見」)，乙同時 POST messages(9,「下次見」)
- **觀測通道**：兩份回應；各席 GET messages
- **預期輸出**：各成功一筆，序號集合恰 3 和 4；兩席序列一致，內容對應各自發送者
- **必須不變**：前兩筆內容及順序
- **預期 Red**：兩筆使用同序號、遺失一筆或兩席順序不同
- **需求依據**：FR-012、FR-016

#### BE-36 重啟後讀回完整對局

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／sync、GET messages
- **意圖**：防止服務重啟遺失同房訊息
- **前置條件**：Fixture「HTTP 兩訊息」；T 下完欄 2、1、2、1、2、1，操作 8–13，使甲七手獲勝
- **輸入**：保持同一資料庫，重啟 HTTP，T+3 秒甲與乙各 sync 並 GET messages
- **觀測通道**：兩席重啟後 HTTP 回應
- **預期輸出**：同一房、同原席、同七手盤、connect_four、甲勝；兩筆訊息依原序、發送人及內容逐欄相同
- **必須不變**：既有盤面、席位、終局和訊息
- **預期 Red**：訊息清空、順序互換或結果被重寫
- **需求依據**：FR-011、FR-015、SC-004、US3-1

#### BE-37 傳訊不確認在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3／POST/GET messages、Store.members
- **意圖**：防止合法送訊息延長續局期限
- **前置條件**：Fixture「HTTP 兩訊息」
- **輸入**：T+4 秒乙 POST messages(8,「還在嗎」)；首讀後於 T+5 秒乙 GET messages，再讀 members
- **觀測通道**：HTTP、每階段首次 members(房 ID)
- **預期輸出**：寫入成功且成同房第三筆；乙最後在線兩次都等於 T，GET 不續期
- **必須不變**：原期限、原訊息與盤面
- **預期 Red**：乙時間被更新為傳送或讀取時間
- **需求依據**：FR-010、FR-012

#### BE-38 訊息觸發單方逾期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST/GET messages、savedGame、members
- **意圖**：防止逾期訊息不執行應有判定
- **前置條件**：Fixture「HTTP 兩訊息」；乙 T+29 秒 sync
- **輸入**：各組 T+30 秒甲或乙 POST messages(8,「期限到了」)
- **觀測通道**：HTTP；先 savedGame 與 members，再由仍具資格的乙 GET；期間無其他客戶端 sync
- **預期輸出**：首讀 timeout、乙勝；甲 403 RECONNECT_EXPIRED 且原清單兩筆；乙可於終局發送一筆，原時間仍 T+29
- **必須不變**：甲時間 T、原一手、原訊息順序
- **預期 Red**：拒絕正確但沒有終局，或已拒絕的訊息被保存
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-39 訊息觸發雙方逾期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止兩人到期時聊天命令留下未裁定棋局
- **前置條件**：Fixture「HTTP 兩訊息」；乙於 T+2 秒 sync
- **輸入**：各組 T+32 甲或乙 POST messages(8,「期限到了」)
- **觀測通道**：HTTP；首次 savedGame、members；沒有合資格讀者則不推定訊息清單
- **預期輸出**：403 RECONNECT_EXPIRED，首讀 void、勝者空
- **必須不變**：一手與兩席原時間
- **預期 Red**：兩席拒絕但首讀仍 in_progress 或時間被改
- **需求依據**：FR-010、FR-015、US2-4

#### BE-40 尚可返回者傳訊後仍等待

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST messages、savedGame、members、GET messages
- **意圖**：防止未到期成員傳訊被誤判為已返回
- **前置條件**：Fixture「HTTP 兩訊息」；乙 T+2 秒 sync
- **輸入**：各組 T+30 秒甲或乙 POST messages(8,「還在嗎」)。首讀後乙於 T+31 秒 sync
- **觀測通道**：HTTP；首次 savedGame、members；乙同步回應
- **預期輸出**：甲到期拒絕，乙合法分支可傳訊；首讀仍 in_progress；乙同步回來才 timeout、乙勝
- **必須不變**：首讀兩席基準 T、T+2、原一手與原兩筆
- **預期 Red**：聊天使乙時間續期或提前裁定
- **需求依據**：FR-010、FR-012、US2-4

#### FE-09 兩席聊天、房外拒絕與重整

- **類型**：Acceptance Journey
- **介面／seam**：F3、F4、B4／聊天、重整、GET messages
- **意圖**：防止重整後聊天順序或可見權限錯誤
- **前置條件**：Fixture「雙頁一手」與「獨立訪客」的丙
- **輸入**：
  1. 小明由聊天欄送出「你好」，小華確認出現後送出「輪到你」。
  2. 丙用獨立憑證和同房 ID GET messages。
  3. 甲重整原頁，兩席重新查看聊天。
- **觀測通道**：兩頁清單與棋盤，丙的 HTTP 回應
- **預期輸出**：
  1. 兩頁依序是小明「你好」、小華「輪到你」。
  2. 丙 403 ROOM_FORBIDDEN，0 則房內訊息。
  3. 兩頁仍為相同兩則、原暱稱、原文字及順序；兩頁盤仍一手，輪小華。
- **必須不變**：原盤面、席位及輪次
- **預期 Red**：丙看到訊息，或甲重整後漏訊息或次序反向
- **需求依據**：FR-012、FR-013、FR-015、SC-005、US3-1、US3-2

#### FE-10 原樣文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止純文字被渲染為標記
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小明輸入 `<b>將軍</b>` 並傳送
- **觀測通道**：小華頁聊天項文字與節點
- **預期輸出**：內容逐字等於 `<b>將軍</b>`，無由該內容建立的 b 元素
- **必須不變**：原棋盤與輪替
- **預期 Red**：只顯示加粗的「將軍」
- **需求依據**：FR-014、US3-3

#### FE-11 無效訊息回饋

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與清單
- **意圖**：防止格式不合規時遺失使用者草稿
- **前置條件**：Fixture「雙頁一手」；兩席依 FE-09 第一步各發一則
- **輸入**：小明分別輸入兩空格、101 個「好」並送出
- **觀測通道**：甲頁錯誤提示、草稿與兩頁清單
- **預期輸出**：各顯示「請輸入訊息」「訊息最多 100 字」，兩頁無第三筆
- **必須不變**：草稿及原順序
- **預期 Red**：訊息遭拒但草稿被清除
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 前景、本機、無附加延遲的兩頁同步 ≤ 2 秒 | Acceptance Journey 直接斷言 | FE-01 | S 為單次延遲上限，未指定分位或統計比例。用第一手成功確認與對手頁實際呈現的新盤、新回合計時。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、DB-02、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-03、BE-08、BE-21、FE-03 |
| FR-003 | US1 | DB-03、BE-04、FE-01 |
| FR-004 | US1 | DB-04、BE-04、BE-05、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-05、BE-06、BE-10、BE-11、BE-12、BE-13、BE-14、FE-01、DB-19、DB-21、BE-22、BE-24 |
| FR-006 | US1 | BE-15、BE-16、BE-17、FE-01 |
| FR-007 | US1 | BE-07、BE-08、FE-03 |
| FR-008 | US2 | DB-18、DB-20、BE-28、FE-08 |
| FR-009 | US2 | DB-05、DB-16、BE-22、BE-27、FE-07 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、FE-07、BE-37、BE-38、BE-39、BE-40 |
| FR-011 | US2、US3 | DB-06、BE-23、FE-07、BE-36 |
| FR-012 | US3 | BE-29、BE-34、BE-35、BE-37、BE-38、BE-40、FE-09 |
| FR-013 | US3 | BE-30、BE-31、BE-32、BE-33、FE-09、FE-11 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、BE-15、BE-16、BE-17、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-20、BE-23、BE-24、BE-25、BE-27、FE-07、BE-29、BE-36、BE-38、BE-39、FE-09 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、BE-02、BE-03、BE-04、BE-06、BE-07、BE-09、BE-18、BE-19、BE-20、BE-21、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-18、BE-26、BE-31、BE-34、BE-35 |
| FR-017 | US1 | FE-04、FE-05 |
| FR-018 | US1 | FE-06 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-04、BE-06 |
| SC-004 | US2、US3 | BE-36 |
| SC-005 | US3 | BE-29、BE-30、FE-09 |

FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 的字元呈現、模式入口、視覺、雙頁畫面與延遲需由瀏覽器觀察。SC-003 的並送由後端重現，瀏覽器控制會擋第二次送出。SC-004 在 BE-36 讀同房原席、盤面及完整訊息；FE-07 另驗原頁續局。

## 風險與未涵蓋

- 參考宣告未驗證線上正式接線或注入是否生效。R §3–4 所載可直接建構 Store、容器與時鐘為能力依據。HTTP context 的定時評估可能在命令前處理逾期。BE-24、BE-25、BE-38–40 直接展示合約結果；不能僅依回應後保存值證明 HTTP 命令自身完成寫入。
- OnlineRoomStore 查詢摘錄證實 members、moves、savedGame 為唯讀。members 只列有效座位，離房成功後無從由它讀該離開者的歷史 lastSeenAt。公開證據缺完整操作收據唯讀與聊天 Store 命令，B4 無法用等價下層排除逾時排程。
- 參考只提供業務時鐘推進、啟動 online context 與定時評估宣告。缺獨立控制排程、指定資料存取故障時點或寫入者識別的證據。DB-17 驗證直接呼叫批次入口可持久裁定。背景實際接線及交易中途故障後重試仍待能力證據。
- U 定義人機可完成走棋並暫停輸入。R §1 未提供既有人機策略的規則實作，FE-05 僅驗可用入口與應手。

### 反向檢查與觀測歸因

各列以同一合資格角色及前提做反例，先讀獨立結果再做可能續期或裁定的同步。候選詳見本計畫各 Seams 與 R §3–4。表中 Store 指公開方法接同一測試 MySQL、無 online context，具原 tokenHash、操作識別及房間交易；原 HTTP 仍驗 Bearer、路由與回應。只讀方法無法執行原命令。

| 反例與適用前提 | 入口逐一比較與選擇 | 會失敗的斷言或限制 |
| --- | --- | --- |
| 原建房／加入回應正確，重送或跨房競爭偷偷多配席 | UI 可重試但不能表達同一鍵跨房；B1 保留真准入和兩房並送；Service.create/join 有相同角色但無必要的較小隔離收益；Store.registerRoom/joinRoom 有收據交易；createRoom/addMember 不保留完整准入。保留公開 members 首讀 | DB-01、DB-02、BE-03、BE-21 的席位或收據不符 |
| ready 只送正確空盤但保存第二局，補位才清除準備 | UI 保留可見流程；B1/B3 保留兩席真命令；Service.ready/leave 與 Store.ready/leave 有對應角色，createGame 不經準備。savedGame 先讀棋局，members 在補位前讀 | DB-03 棋局識別改變；BE-07 首讀仍 ready |
| 拒絕落子仍寫一步，或回原收據卻再次提交 | B2 保留真授權及錯誤；Service.play 可帶原角色但隔離能力未證；Store.play 可驗持久交易；規則 play 無交易、addMove 缺業務決策。moves/savedGame 在 sync 前讀 | DB-04、BE-06、BE-10–14 首讀棋步不符；BE-18–20 能辨識房外寫入 |
| 終局正確顯示但未保存，之後操作改判 | UI 驗真可見終局；B2 保留合法最後一手；Service.play/Store.play 仍是同一落子效果；規則 finish/resign 不等價最後一手，選 savedGame 首讀 | BE-15–17 的首次持久結果，BE-26 勝方與結果不變 |
| 新盤被舊畫面覆蓋隨即由下一次同步修好 | F2 延遲真 B3 回應，舊回應交付後立即觀察；B3、Service.sync、Store.sync 只能建立快照；不以再次同步取證 | FE-02 在下一個快照之前讀到錯盤 |
| T+5 暫離太早或太晚，被排程補到預期；邊界前原席回來被判過期 | F3/B3 保留使用者行為，排程會評估；Service.sync 有同角色但隔離未證。Store.sync 可同身分與 Clock 執行交易，直呼規則 evaluate/checkIn 無提交；members 先讀時間 | DB-05 門檻前後 status、DB-06 原席與續期時間，失敗即使稍後可恢復 |
| 甲到期乙在線，甲有輪次發 play，或乙有輪次發 play，請求被拒但裁定漏寫 | F2 發起、B2 HTTP、Service.play、Store.play 對應同一請求。UI 可能先停用，HTTP 排程或另一請求可先裁定，Service 未證排程隔離；無 online context 的 Store 以原 tokenHash、合法手數與棋局驗交易。evaluate/assessRooms 可寫結果但不代表目標落子；savedGame 首讀不補寫 | DB-07/08 首讀 timeout 乙勝，moves 不增加；BE-24 保留 HTTP 拒絕 |
| 同一單方到期前提，甲 sync 只讀或乙 sync 可續期，回傳對卻漏存 | F3 與 B3 保留原分頁及端點；Service.sync 原角色已知但注入和獨立啟動未證；Store.sync 可隔離且用原時刻，checkIn 只在規則層。不得用第二個 sync 觀測 | DB-09/10 首讀 timeout 與各自應有 lastSeenAt |
| 同一單方到期前提，甲 leave 已過期、乙 leave 仍有資格，誤把應有逾時判成認輸 | F3、B3、Service.leave、Store.leave 皆可能送原離開；按角色比較到期拒絕及在線者終局後離房，選 Store.leave 隔離。Store.assessRooms 無離房身分，OnlineRoom.resign 無期限、席位與提交 | DB-11/12 首讀為 timeout 乙勝；乙離房後 lastSeenAt 不在 members 可查範圍 |
| 甲到期乙仍離線，非同步不構成乙返回；乙可在期限內同步或主動離房 | F2/F3、B2/B3、Service.play/sync/leave、相應 Store 命令候選各保有發起者。只看最終乙勝會混淆返回與先前誤裁定；Store 首讀先於乙 sync。乙 leave 是具資格認輸，與乙 sync 返回為不同效果；規則 evaluate/resign 不能證明交易 | DB-16、DB-20、DB-21 的首次結果／時間，BE-27、BE-28 保留整合 |
| 雙方到期，只回拒絕／唯讀快照但未保存作廢 | F2/F3、B2/B3、Service.play/sync/leave、Store.play/sync/leave 逐操作保留其角色與手數。Store 隔離至首讀；assessRooms、其他 sync 可補寫，不能代替。規則 evaluate 不保存 | DB-13–15 首讀 void、兩席不續期；BE-25 保留 HTTP |
| 可於期限前認輸，或合法落子錯誤重設期限 | F2/F3、B2/B3、Service.play/leave、Store.play/leave 候選；以直接 Store 檢查棋局首讀與仍可讀的時間。leave 釋席後失去該離房者原時間的公開讀取。後續 sync 會覆蓋時刻 | DB-18/19；FE-08 驗對手的認輸結果 |
| 無命令時排程未寫裁定，後來 sync 補寫 | 參考 scheduler 在 online 內呼叫 service 定時評估，完整接線未證；Store.assessRooms 有持久交易與 Clock，規則 evaluate 只計算。選 Store 單次評估，首讀 savedGame | DB-17 首讀 timeout。背景觸發時間與失敗回滾重試無已證控制 |
| 訊息在回應正確後多寫、被改寫或遭外部讀出 | F4 驗文字節點，B4 POST/GET 保留房內身分與訊息交易。B3 sync 可讀訊息但會續期；無已證 Store 聊天命令。GET 直接取證，不能替代送出或判定逾期 | BE-29–37、FE-09、FE-10 到 FE-11 的順序、原文、權限和草稿 |
| 聊天在甲到期乙在線、乙仍在期限但離線、或雙方到期時漏寫裁定／錯續期 | 每一組分開使用甲與乙的合法 body、原身分和聊天室 HTTP；F4 可能先封鎖。B4 為唯一有合約的寫入；無 Service/Store 等價宣告，GET、savedGame、members 為唯讀；Store.sync、assessRooms、其他 HTTP 可補寫但角色和行為不同 | BE-38–40 驗回應及首次可取持久結果。無法排除背景先寫終局；不主張 POST 自身起因。雙方到期時無合資格 B4 讀者，未證無訊息追加 |
| 重啟用暫存而沒有持久化 | F3 原頁和真 B3/B4；Store.savedGame 看保存棋局但不能替代 HTTP 鑑權或訊息；換服務實例不換 DB | BE-23、BE-36 有原席、棋步、結果或訊息清單不符 |
