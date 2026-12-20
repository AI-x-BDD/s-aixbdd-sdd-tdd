# 四子棋線上雙人對戰測試規劃草稿

## 測試範疇

沿用 [固定選案](selected.md)。驗證房碼准入、準備、線上對局、授權與重送、離線裁定、原位復原及房內純文字聊天，並保留既有模式和線上畫面回歸。斷言依據為 [產品規格](project/specs/001-connect-four-online/spec.md)、[介面盤點](project/specs/001-connect-four-online/plan.md)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料設計](project/specs/001-connect-four-online/data/data-model.dbml)、[畫面規劃](project/specs/001-connect-four-online/ui/plan.md)。能力取自 [研究](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)及本文環境所列專案摘錄。

不納入對戰技能、公開配對、會員、排行、再戰、單方重開、跨裝置接管及歷史清單，依規格 Out of Scope。C47 排除指定提交階段的故障注入。現有輸入缺可公開控制的中斷點。

## 開發順序

| 順序 | 故事 | 依賴及原因 |
| --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 建立雙席及可行棋棋局 |
| 2 | US2 離線後在期限內續局 | US1 提供原席、開局、已確認棋步及可達終局 |
| 3 | US3 在同一房間交換訊息 | US1 提供同房與棋盤，US2 提供原位及同庫重啟復原 |

各故事先做直接資料存取，再做後端、驗收旅程、前端及獨立量測。跨故事動作跟隨介面首次可用時點。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | 故事 | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §2、§3 O1/O5、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2、§3 O2、§3.4、§4–5 | US1、US2 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3 O3、§4–5 | US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom、joinRoom、markReady | US1、US2 | Java |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove、GameSnapshot | US1、US2 | Java |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI syncRoom、leaveRoom，DBML D3 | US1、US2、US3 | Java |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage、listMessages | US3 | Java |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1、US2、US3 | Java |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2 | Java |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | Java |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | Java |

| 測試組 | 層級 | 測試命令（研究 §4，待程式接線） |
| --- | --- | --- |
| Java | JUnit 5 公開領域、Spring Boot Test HTTP、Testcontainers MySQL 整合 | `mvn -f connect-four/backend/pom.xml verify`，參考 POM 的線上整合執行為 `mvn -f connect-four/backend/pom.xml -Ponline-tests verify` |
| 瀏覽器 | Playwright Chromium，分情境接真後端 | `npm --prefix connect-four/frontend run test:e2e` |

## Seams

| 介面 | 公開邊界 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| F1 | 模式、暱稱、房碼、建房／加入／準備 | 模式入口、提示、雙席開局顯示 | 實際交易與重送鍵 |
| F2 | 欄按鈕、棋盤、手數、回合、終局 | 盤面回退、控制及結果顯示 | 裁定寫入者與 DB 原子性 |
| F3 | 離開房間、原分頁重整、等待與終局畫面 | 原身分接續、鎖盤、裁定可見 | 準確截止微秒與排程先後 |
| F4 | 文字輸入、傳送及訊息清單 | 房外可見性、文字呈現、提示、顯示次序 | 交易提交與寫入者 |
| B1/D1 | HTTP create/join/ready；Service.create/join/ready；Store.registerRoom/joinRoom/ready | HTTP 授權與合約，Store 可見席位和保存效果 | HTTP 無法單靠回應辨別持久性，Store 無法測 Bearer 解析 |
| B2/D2 | HTTP moves；Service.play；Store.play；OnlineRoom.play/snapshot | 行棋授權、合法性、棋步保存與裁定；領域可測棋形 | 領域無法測席位憑證、HTTP 或持久化 |
| B3/D1/D2/D3 | HTTP leave/sync；Service.leave/sync；Store.leave/sync；OnlineRoom.resign/checkIn/evaluate/away | 席位釋出、身分、期限、終局與返回 | 單靠 HTTP 結果無法排除背景先寫入 |
| B3/D3 | Store.assessRooms(Clock)；正式前景同步和定時路徑 | 獨立評估及保存；整合觀察自然運行結果 | 直接呼叫無法證明定時接線；自然運行無法證明由誰先寫 |
| D1/D2/D3 | Store.createRoom/addMember/createGame/addMove；Store.members/moves/savedGame | 直接建置與唯讀持久結果、有效席與時戳 | 沒有公開房間狀態 SELECT，離席者時戳不可再由 members 取得 |
| B4/D4 | HTTP POST messages 送出，GET messages 按序唯讀 | 授權、提交可見性、重啟復讀 | 未有可確認的 Service 或 Store 發訊／讀訊入口；HTTP 缺單獨歸因能力 |

表列 HTTP 與 UI 是對應功能實作後可用的觀測。Service、領域及 Store 以 [公開宣告與 SELECT 摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)和研究 §3 為能力證據。合約的 `code`、`canAct`、聊天收據等欄位依 OpenAPI，參考 Controller 摘錄形狀較早。

## 測試資料與環境

- **隔離庫**　每案及每組資料使用全新或重置且完成遷移的 MySQL 8.4 `connect_four_test`，跨重啟案停止 HTTP 並以原庫重新啟動，保留原分頁及原時計。Java HTTP 可用環境分配的埠，雙頁整合使用 8194／5194、獨立前景 Chromium 情境。參考 [測試環境](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java)。
- **時間**　UTC 基準 T0 = 2026-12-13T00:00:00Z。以受控 Clock 或公開命令的時間參數給定微秒。需兩席不同時戳時，先以合法同步建立較晚值，推鐘前用 members 確認兩個起點。A 最後在線 T0，30 秒案在 T0+30s 操作；B 在線用 T0+29s，暫離可續期用 T0+20s，雙逾期用 T0。5 秒案 B 用 T0+4s。避免準備、操作或探查時額外續期。隔離 Store 連同環境連線來源使用原庫，未啟動 HTTP 或定時工作者。HTTP 取證條件與限制見末節。
- **身分與先手**　小明紅、小華黃、小美第三獨立身分，皆使用各自新生成的 Bearer。可控抽籤指定首手；指定「首手後當手」時讓另一席先走。可控兩種抽籤及時鐘須依公開接線能力實現，參考摘錄只展示首手供應固定為 0。瀏覽器旅程依實際回應認出先手。
- **符號**　R、G、M、K 分別為回應取得的房 ID、棋局 ID、會員 ID、房碼。K' 為隔離庫確認未分配的有效格式房碼，例如 Z9Y8X7。新 op 均為呼叫端新 UUID，重送明示沿用原值；新 ID 變體各自獨立。公開 Store 以呼叫端提供的 UUID、每席同一身分摘要及每個請求的相應摘要呼叫，時間按上述約定。所有路徑的房內動作以 `/api/online/rooms/{R}` 為前綴；`move(n,c)` 表示 JSON 的 gameId=G、turnNumber=n、columnNumber=c 及 op，`msg(s)` 表示 messageText=s 及 op。ready/leave body 只有 operationId，sync 沒有 body。棋形比較底列為第 1 列，HTTP 陣列依 OpenAPI 由頂到底。同序表示值與排列逐項相等，同一收據比較整張 receipt 及原 HTTP 狀態。除非明列，不固定 revision 增量。
- **首讀**　有保存斷言時先以新連線 Store.savedGame(R)、moves(G)、members(R) 讀回，各步皆讀同次操作提交後的結果。訊息另用合法會籍 GET messages。讓待測命令完整返回或拒絕再讀；移除其他用戶動作及前景輪詢，首讀前不送同步或其他命令。若實際 HTTP 環境不能排除定時工作者，只取可見結果，保留歸因限制。

### Fixtures

| 名稱 | 內容與建立方式 | 最早可用 |
| --- | --- | --- |
| 空白隔離庫／新分頁 | 環境重置，三席各有獨立憑證；新分頁由模式首頁進入 | 首案 |
| 小明等候房 | 小明 POST /api/online/rooms，nickname=小明，記 R、K、小明會員 | US1 C01 後 |
| 小明小華雙席房 | 小華 POST /api/online/rooms/join，code=K、nickname=小華；雙席未準備 | US1 C02 後 |
| 可行棋空盤 | 雙席各 POST ready，記 G 及抽中的先手 | US1 C08 後 |
| 已有一手棋局 | 可行棋空盤由指定先手 move(1,1)，保存原盤及下一席 | US1 C11 後 |
| 七手直連四 | 小明先手，交替落 1,2,1,2,1,2,1，最後一手結果 connect_four | US1 C19 後 |
| 已有兩筆訊息 | 小明送「你好」，小華送「到你了」，由原席讀回兩筆。使用案例所需的等候、對局或終局房 | US3 C36 後 |

## 測試案例

### US1 與朋友從建房玩到終局

#### C22a 房與席位跨 Store 保存

- **類型**：TDD Slice
- **介面／seam**：D1 Store.createRoom/addMember/members
- **意圖**：防止「重建後只讀到小明」。
- **前置條件**：隔離庫，T0，小明及小華身分摘要。
- **輸入**：用新 R、小明 M、K7M4PX、暱稱小明建房；用新小華 M、Seat.YELLOW、小華摘要、T0 加入；換同庫 Store。
- **觀測通道**：members(R) 及 addMember 回值。
- **預期輸出**：addMember 為 true；恰兩席，小明 red、小華 yellow，ID 各等於輸入，兩席時戳 T0。
- **必須不變**：無，原庫無席位。
- **預期 Red**：重建後只讀到小明。
- **需求依據**：FR-015；DBML D1。

#### C22b 棋步與裁定跨 Store 保存

- **類型**：TDD Slice
- **介面／seam**：D2 Store.createGame/addMove/play/moves/savedGame
- **意圖**：防止「七手讀回但結果仍 in_progress」。
- **前置條件**：隔離庫，按 C22a 公開操作建立兩席，T0。
- **輸入**：以 registerRoom/joinRoom/ready 取得合格雙席與 G，小明先手，依序用兩席摘要 play 送 1,2,1,2,1,2,1；換同庫 Store。
- **觀測通道**：回傳及 savedGame(R)、moves(G)。
- **預期輸出**：所存 G、先手小明，恰有依手數 1–7 的欄 1,2,1,2,1,2,1，connect_four、小明勝。
- **必須不變**：既有前六手完全相同。
- **預期 Red**：七手讀回但結果仍 in_progress。
- **需求依據**：FR-015；DBML D2。

#### C01 建立可辨識的第一席

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms；F1 由 C23 取證
- **意圖**：防止「201 但沒有小明席」。
- **前置條件**：空白隔離庫。
- **輸入**：小明帶新 op，nickname=小明。
- **觀測通道**：201 回應及 members(R)。
- **預期輸出**：201、非空 K、waiting、僅小明一席、youMemberId 及 receipt.memberId 等於該席。
- **必須不變**：無，房間為新建。
- **預期 Red**：201 但沒有小明席。
- **需求依據**：FR-001、FR-015、US1-1；OpenAPI createRoom。

#### C02 加入分配不同席位

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join；F1 見 C23
- **意圖**：防止「回 201 卻把小明席給小華」。
- **前置條件**：小明等候房。
- **輸入**：小華帶新 op，code=K、nickname=小華。
- **觀測通道**：回應及 members(R)。
- **預期輸出**：201，同 R、K，恰兩席 ID／座位相異，youMemberId 為小華。
- **必須不變**：小明席位與原會員 ID。
- **預期 Red**：回 201 卻把小明席給小華。
- **需求依據**：FR-001、FR-002、US1-1；OpenAPI joinRoom。

#### C03 拒絕沒有可加入席位的房碼

- **類型**：TDD Slice
- **介面／seam**：B1 join、D1 members；F1 見 C77
- **意圖**：防止「滿房時給小美 201」。
- **前置條件**：小明小華雙席房；獨立房碼 K' 和由 C10 關閉的 K 供失效分支。
- **輸入**：小美用新 op、nickname=小美，分別送滿房 K、K'、關房後舊 K。
- **觀測通道**：join 回應及 members(R)。
- **預期輸出**：滿房 409 ROOM_FULL；兩失效組皆 404 ROOM_NOT_FOUND。
- **必須不變**：滿房原席及閉房無有效席。
- **預期 Red**：滿房時給小美 201。
- **需求依據**：FR-002、FR-007、US1-2；OpenAPI joinRoom。

#### C04 絕不分配同一空席兩次

- **類型**：TDD Slice
- **介面／seam**：B1 join、D1 members
- **意圖**：防止「兩份 201」。
- **前置條件**：小明等候房。
- **輸入**：小華、小美帶各自憑證與 op 同時送 K 加入。
- **觀測通道**：兩回應、members(R)。
- **預期輸出**：恰一個 201，另一個 409 ROOM_FULL；成功者 ID 為唯一第二席。
- **必須不變**：小明紅席。
- **預期 Red**：兩份 201。
- **需求依據**：FR-002、FR-016；OpenAPI joinRoom、DBML D1。

#### C05 加入重送保留原席

- **類型**：TDD Slice
- **介面／seam**：B1 join、D1 members
- **意圖**：防止「重送 409 ROOM_FULL」。
- **前置條件**：小明等候房兩組。
- **輸入**：一組小華首次加入後丟棄客戶端回應，再送原 K、暱稱、op；另一組重疊送兩次相同請求。
- **觀測通道**：兩次 HTTP 及首讀 members。
- **預期輸出**：兩次 201，原收據相同，小華只佔一席。
- **必須不變**：小明席。
- **預期 Red**：重送 409 ROOM_FULL。
- **需求依據**：FR-016；OpenAPI joinRoom。

#### C06 建房重送沿用原房

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms、D1 members
- **意圖**：防止「重送 201 卻得到另一個 R」。
- **前置條件**：空白隔離庫。
- **輸入**：小明以同 op、nickname=小明送兩次；改暱稱同 ID 見 C44。
- **觀測通道**：兩次回應、members。
- **預期輸出**：兩次 201 且原收據、R、K 及 M 相同。
- **必須不變**：首次建成的小明席。
- **預期 Red**：重送 201 卻得到另一個 R。
- **需求依據**：FR-016；OpenAPI createRoom、全域。

#### C07 第一人準備時未開局

- **類型**：TDD Slice
- **介面／seam**：B1 ready、D1/D2 members/savedGame
- **意圖**：防止「出現 G」。
- **前置條件**：小明小華雙席房。
- **輸入**：小明 POST ready。
- **觀測通道**：回應和首讀。
- **預期輸出**：200、waiting、小明 true、小華 false、game=null、savedGame 空。
- **必須不變**：雙席 ID 與位置。
- **預期 Red**：出現 G。
- **需求依據**：FR-003、US1-3；OpenAPI markReady。

#### C08 雙方準備只建立一局

- **類型**：TDD Slice
- **介面／seam**：B1 ready、D2 savedGame、B3 sync
- **意圖**：防止「兩個 G 或兩席先手不一致」。
- **前置條件**：小明小華雙席房；各自設定小明／小華首手。
- **輸入**：依序及作重疊資料組，各送一次 ready；重播原請求及再送新 ready；比較雙席快照。
- **觀測通道**：第二次完成的開局回應、重播收據、savedGame 及兩席 sync。
- **預期輸出**：恰一個 G，6×7 全 null，moveCount=0、turnNumber=1、先手與當手同所選成員，兩席皆準備。重送的原收據相同，後續沒有新 G。
- **必須不變**：初始雙席與 K；開局後固定 G。
- **預期 Red**：兩個 G 或兩席先手不一致。
- **需求依據**：FR-003、FR-016、US1-3；OpenAPI markReady/syncRoom。

#### C09 有人留房時清準備並可補位

- **類型**：TDD Slice
- **介面／seam**：B3 leave、D1 members、B1 join
- **意圖**：防止「先讀仍見小明 ready=true」。
- **前置條件**：小明小華雙席房，小明單獨 ready。
- **輸入**：小華 leave；唯讀檢查後小美用 K 新 op 加入。
- **觀測通道**：leave 回應、先讀 members、join 回應。
- **預期輸出**：200；先讀恰小明一席且 ready=false；小美 201 得空席。
- **必須不變**：R、K、小明席。
- **預期 Red**：先讀仍見小明 ready=true。
- **需求依據**：FR-007、US1-7；OpenAPI leaveRoom/joinRoom。

#### C10 最後一席離開使舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B3 leave、B1 join、D1 members
- **意圖**：防止「舊碼取得 201」。
- **前置條件**：小明等候房。
- **輸入**：小明 leave；小美用原 K、nickname=小美、新 op 加入。
- **觀測通道**：回應與 members。
- **預期輸出**：leave 200、空有效席，join 404 ROOM_NOT_FOUND。
- **必須不變**：無，房會關閉且無人留下。
- **預期 Red**：舊碼取得 201。
- **需求依據**：FR-007、US1-7；OpenAPI leaveRoom/joinRoom。

#### C11 核對重力和每手輪替

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 moves/savedGame、OnlineRoom.play/snapshot
- **意圖**：防止「第二顆也落到底列」。
- **前置條件**：可行棋空盤，小明先手、兩席在線。
- **輸入**：小明 move(1,3)，小華 move(2,3)；每手後先讀。
- **觀測通道**：HTTP 快照及保存棋步，領域同序回傳。
- **預期輸出**：兩次 200，列分別 1、2，各手後 moveCount=1、2，換手小華、小明，盤恰對應紅、黃兩顆。
- **必須不變**：第二手後第一顆仍在底列。
- **預期 Red**：第二顆也落到底列。
- **需求依據**：FR-004、FR-005、US1-4；OpenAPI playMove/Move。

#### C12 拒絕非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 savedGame
- **意圖**：防止「黃棋新增於第 3 欄」。
- **前置條件**：可行棋空盤，小明先手。
- **輸入**：小華 move(1,3)。
- **觀測通道**：回應及首讀。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：空盤、手數 0、in_progress、先手。
- **預期 Red**：黃棋新增於第 3 欄。
- **需求依據**：FR-005、US1-5；OpenAPI playMove。

#### C13 拒絕與當前手不符的請求

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 savedGame
- **意圖**：防止「舊手數仍使原局成兩手」。
- **前置條件**：已有一手棋局，小明先手。
- **輸入**：小華分房送 move(1,2)；另取另一局合法 G' 放入 move(2,2)。
- **觀測通道**：回應及首讀。
- **預期輸出**：兩組 409 STALE_TURN。
- **必須不變**：原盤一手及原 G、結果。
- **預期 Red**：舊手數仍使原局成兩手。
- **需求依據**：FR-005、US1-5；OpenAPI playMove。

#### C14 拒絕已滿欄

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 savedGame
- **意圖**：防止「接受第 7 顆入同欄」。
- **前置條件**：可行棋空盤，輪流填第 3 欄六手。
- **輸入**：當手 move(7,3)。
- **觀測通道**：回應及首讀。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：六手、原盤及 in_progress。
- **預期 Red**：接受第 7 顆入同欄。
- **需求依據**：FR-005、US1-5；OpenAPI playMove。

#### C15 限制欄號邊界

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 savedGame
- **意圖**：防止「第 8 欄成功」。
- **前置條件**：可行棋空盤，每欄號一組。
- **輸入**：先手 move(1,c)，c=0、1、7、8。
- **觀測通道**：回應及首讀。
- **預期輸出**：0/8 為 400 INVALID_COLUMN；1/7 為 200 且該欄底列一顆。
- **必須不變**：拒絕組空盤及結果。
- **預期 Red**：第 8 欄成功。
- **需求依據**：FR-005、US1-5；OpenAPI PlayMove。

#### C17 重送一手只保存一次

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 moves/savedGame
- **意圖**：防止「兩筆棋步或第二份不同收據」。
- **前置條件**：可行棋空盤，小明先手。
- **輸入**：同一 op 對 move(1,1) 重疊送兩次，另組在首回應遺失後重送。
- **觀測通道**：兩個回應、原收據及首讀。
- **預期輸出**：兩次 200 同一收據，恰一筆第 1 手，下一手為小華。
- **必須不變**：既有 G 及先手。
- **預期 Red**：兩筆棋步或第二份不同收據。
- **需求依據**：FR-016、SC-003；OpenAPI playMove。

#### C18 兩個不同操作競爭同一手只提交一次

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 moves/savedGame
- **意圖**：防止「兩個 200 或保存兩手」。
- **前置條件**：可行棋空盤，小明先手。
- **輸入**：小明同時用不同 op 送 move(1,1)、move(1,2)。
- **觀測通道**：回應及首讀。
- **預期輸出**：恰一個 200；另一送件因輪次不符而拒；唯一第 1 手等於成功回應，下一席小華。
- **必須不變**：G 不變。
- **預期 Red**：兩個 200 或保存兩手。
- **需求依據**：FR-005、FR-016；OpenAPI playMove。

#### C19 四個方向皆能在正確一手連四

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 savedGame、OnlineRoom.play/snapshot
- **意圖**：防止「其中一個斜向第 11 手仍 in_progress」。
- **前置條件**：可行棋空盤，每序列一房，小明先手。
- **輸入**：直 1,2,1,2,1,2,1；橫 1,7,2,7,3,6,4；兩斜向 2,3,4,4,2,7,1,4,4,3,3 及 3,2,3,1,4,1,7,2,2,1,1；按手數與角色輪流送。
- **觀測通道**：逐手公開快照、HTTP 結果及首讀。
- **預期輸出**：最後一手以前均 in_progress；最後一手 connect_four、勝方小明、當手與下一手數為 null。
- **必須不變**：各確認前綴的棋步。
- **預期 Red**：其中一個斜向第 11 手仍 in_progress。
- **需求依據**：FR-006、US1-6；OpenAPI GameSnapshot。

#### C16 終局拒絕追加棋步

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 savedGame
- **意圖**：防止「第 8 手被保存」。
- **前置條件**：七手直連四；安排在 C19 後執行。
- **輸入**：兩個角色各於獨立同前提送 move(8,2)。
- **觀測通道**：回應及首讀。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：七手棋盤、connect_four、小明勝。
- **預期 Red**：第 8 手被保存。
- **需求依據**：FR-005、FR-006、FR-016、US1-5；OpenAPI playMove。

#### C20 滿盤無連四才和局

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 savedGame、OnlineRoom.play/snapshot
- **意圖**：防止「第 42 手仍可行棋」。
- **前置條件**：可行棋空盤，小明先手。
- **輸入**：欄序 4,2,5,6,2,1,6,4,6,2,2,5,7,7,5,3,4,3,2,2,5,4,4,3,1,1,4,7,7,6,5,6,6,5,3,3,1,3,7,1,7,1，依手數交替。
- **觀測通道**：逐手快照與首讀。
- **預期輸出**：前 41 手進行中，第 42 手 draw、無勝方，滿盤且無可行棋回合。
- **必須不變**：已確認的前 41 手。
- **預期 Red**：第 42 手仍可行棋。
- **需求依據**：FR-006、US1-6；OpenAPI playMove。

#### C21 末手連四優先於同時滿盤

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 savedGame、OnlineRoom.play/snapshot
- **意圖**：防止「第 42 手判 draw」。
- **前置條件**：可行棋空盤，小明先手。
- **輸入**：欄序 5,2,6,7,6,7,4,2,2,3,4,3,5,6,3,3,1,4,4,4,3,4,3,1,7,7,1,6,7,5,7,6,5,1,5,5,1,2,2,2,1,6。
- **觀測通道**：逐手快照與首讀。
- **預期輸出**：前 41 手進行中，第 42 手滿盤、connect_four、小華勝。
- **必須不變**：前 41 手。
- **預期 Red**：第 42 手判 draw。
- **需求依據**：FR-006、US1-6；OpenAPI playMove。

#### C43a 他房憑證無本房權限

- **類型**：TDD Slice
- **介面／seam**：B1 ready、B2 moves、B3 sync/leave
- **意圖**：防止「他房 sync 取得本房快照」。
- **前置條件**：小明小華雙席房及可行棋房各一組，小美有另一房合法憑證。
- **輸入**：對目標 R 分組送 ready、move(1,1)、sync、leave，均由小美發出。
- **觀測通道**：HTTP、members、savedGame。
- **預期輸出**：全部 403 ROOM_FORBIDDEN，沒有本房快照或收據。
- **必須不變**：兩席、棋步、結果及時戳。
- **預期 Red**：他房 sync 取得本房快照。
- **需求依據**：FR-016、跨故事2；OpenAPI 各端點。

#### C44a 同憑證同 op 只接受單一請求摘要

- **類型**：TDD Slice
- **介面／seam**：B1 create/join/ready、B2 moves、B3 leave
- **意圖**：防止「兩房各新增一手」。
- **前置條件**：小明等候房或可行棋空盤；跨房組用同小明憑證建立兩個獨立雙席房。
- **輸入**：已成功建房後改暱稱成小美重送；原 ready op 於同房改作 leave；兩房先安排小明皆為合法當手，同 op 並行送 move(1,1) 至各 G。
- **觀測通道**：HTTP、members、savedGame。
- **預期輸出**：改摘要或改動作 409 OPERATION_CONFLICT；競爭兩房恰一個 200、另一 409 OPERATION_CONFLICT，只有一房新增一手。
- **必須不變**：原建房收據對應房席、ready 席位及失敗房原盤。
- **預期 Red**：兩房各新增一手。
- **需求依據**：FR-016、跨故事2；OpenAPI 全域、DBML D1。

#### C45a 原落子收據只向原憑證重播

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 savedGame
- **意圖**：防止「小美得到原收據」。
- **前置條件**：已有一手棋局，原收據可查。
- **輸入**：小明用原 op 重送原 move；小美以他房憑證送同請求。
- **觀測通道**：回應及首讀。
- **預期輸出**：小明原狀態與收據；小美 403 且無收據或房間內容。
- **必須不變**：原一手。
- **預期 Red**：小美得到原收據。
- **需求依據**：FR-016；OpenAPI 全域。

#### C23 兩頁從建房到七手連四

- **類型**：Acceptance Journey
- **介面／seam**：F1/F2 經 B1/B2/B3 真實 HTTP
- **意圖**：驗證兩個獨立訪客能玩完同一局。
- **前置條件**：新分頁，兩個獨立前景情境。
- **輸入**
  1. 小明點「線上雙人」，填暱稱「小明」，按「建立房間」。
  2. 小華填暱稱「小華」及取得的 K，按「加入房間」。
  3. 兩人各按「準備」，辨識實際先手。
  4. 先手與次手交替按欄 1,2,1,2,1,2,1，每次等待該手確認。
- **觀測通道**：兩頁房碼、座位、盤、手數、回合、欄按鈕及 HTTP 狀態。
- **預期輸出**
  1. 小明得到房碼且等待朋友加入。
  2. 兩頁顯示相同 K、相異原席。
  3. 共一個 G 及空盤，兩頁同一先手，只有先手能落子。
  4. 每手確認後雙頁盤面、手數、回合相符；第 7 手兩頁同一先手獲勝且鎖盤。
- **必須不變**：第 2 步後原房碼與雙席；各次已確認棋子留原位。
- **預期 Red**：一頁顯示先手勝，另一頁仍進行。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、US1-1、US1-3、US1-4、US1-6、SC-001、US1 Independent Test；UI O1/O2。

#### C24 晚到的舊盤及他房快照不能覆寫新盤

- **類型**：TDD Slice
- **介面／seam**：F2 可見棋盤及 B3 HTTP 交付
- **意圖**：防止「手數降回 0」。
- **前置條件**：已有一手棋局，備同房較舊空盤和另一房快照。
- **輸入**：讓同一頁先收較新同房版本（例 9），再分組交付較低（例 8）的空盤或他房較高版本（例 10）。
- **觀測通道**：盤面、手數、回合與請求相應快照。
- **預期輸出**：仍為新同房一手，第 1 欄底列，下一手仍為實際次手。
- **必須不變**：同房識別與回合控制。
- **預期 Red**：手數降回 0。
- **需求依據**：FR-004、US1-4；UI §3.4、§5。

#### C25a 同機仍可雙人輪替

- **類型**：TDD Slice
- **介面／seam**：F1 同機雙人及棋盤
- **意圖**：防止「第二手與首手同色」。
- **前置條件**：新分頁。
- **輸入**：點「同機雙人」，依序選第 1、2 欄。
- **觀測通道**：可見棋盤與回合。
- **預期輸出**：兩欄底列各一顆、兩色輪流，下一手回第一色。
- **必須不變**：首顆位置。
- **預期 Red**：第二手與首手同色。
- **需求依據**：FR-017、US1-8；UI O5、§4。

#### C25b 人機模式能完成一輪

- **類型**：TDD Slice
- **介面／seam**：F1 人機對戰及棋盤
- **意圖**：防止「電腦回合可插入第二顆玩家棋」。
- **前置條件**：新分頁。
- **輸入**：點「人機對戰」，由玩家選第 1 欄並觀察一輪。
- **觀測通道**：可見玩家／電腦席、棋盤與控制。
- **預期輸出**：玩家一顆，電腦期間停用輸入，電腦確認一顆後交回玩家；電腦欄號由實際顯示取得。
- **必須不變**：玩家第一顆的位置。
- **預期 Red**：電腦回合可插入第二顆玩家棋。
- **需求依據**：FR-017、US1-8；UI O5、§4。

#### C26 線上盤與座位視覺可辨認

- **類型**：TDD Slice
- **介面／seam**：F1/F2 畫面與鍵盤
- **意圖**：防止「黃色棋與紅色棋同色」。
- **前置條件**：可行棋空盤，兩席各落一手。
- **輸入**：當手頁用鍵盤巡覽欄按鈕並觀察盤面和兩席。
- **觀測通道**：顏色、字體、焦點、可讀名稱。
- **預期輸出**：背景 #0B1630、棋盤 #15294B、棋子 #F76472/#FFD15C、字體為 UI §2 系統字體列；可落欄可聚焦，盤及座位有文字名稱。
- **必須不變**：已確認的兩手盤面。
- **預期 Red**：黃色棋與紅色棋同色。
- **需求依據**：FR-018、US1-8；UI §2。

#### C77a 准入拒絕清楚顯示

- **類型**：TDD Slice
- **介面／seam**：F1 經 B1 join
- **意圖**：防止「房外表單進入等候房」。
- **前置條件**：小明小華雙席房；另組 C10 的關房 K。
- **輸入**：小美輸入暱稱小美、相應 K，按「加入房間」。
- **觀測通道**：表單與原兩席畫面。
- **預期輸出**：滿房顯示「房間已滿」，失效顯示「找不到房間，或房碼已失效」。
- **必須不變**：滿房原席及外頁無席。
- **預期 Red**：房外表單進入等候房。
- **需求依據**：FR-002、US1-2；UI §4–5。

#### C77b 準備重送畫面仍只開一局

- **類型**：TDD Slice
- **介面／seam**：F1/F2 經 B1 ready
- **意圖**：防止「畫面因重送切換新局」。
- **前置條件**：雙席已入房，小華已準備。
- **輸入**：小明雙擊「準備」，重送相同操作回應。
- **觀測通道**：兩頁盤面、先手與控制。
- **預期輸出**：等待時抑制重送控制，完成後兩頁僅一局空盤，先手一致。
- **必須不變**：原房原席。
- **預期 Red**：畫面因重送切換新局。
- **需求依據**：FR-003、FR-016、US1-3；UI §5。

#### C77c 非法與已終局落子維持原盤

- **類型**：TDD Slice
- **介面／seam**：F2 經 B2 moves
- **意圖**：防止「拒絕後盤上多一顆棋」。
- **前置條件**：第 3 欄已滿、非當手、小明局已七手結束、已有兩手各為一組。
- **輸入**：觀察第 3 欄；觸發非當手、舊手數、第 8 欄或終局後請求的錯誤回應交付，每組只送相應操作。
- **觀測通道**：欄控制、錯誤文字、盤及手數。
- **預期輸出**：滿欄停用並示「這一欄已滿」；錯玩家、舊手、越界、終局按 UI §5 顯示各專用提示並保持相應操作鎖。
- **必須不變**：各組原盤、手數及終局勝方。
- **預期 Red**：拒絕後盤上多一顆棋。
- **需求依據**：FR-004、FR-005、FR-006、US1-5；UI §4–5。

#### C27 本機雙前景頁同步門檻

- **類型**：TDD Slice
- **介面／seam**：F2、B2 確認、B3 同步
- **意圖**：防止對手超過 2 秒仍未見確認的一手。
- **前置條件**：新分頁，C23 後另開一局，兩個前景頁在線，本機無額外網路延遲。
- **輸入**：實際先手點第 1 欄一次。
- **觀測通道**：用同一單調時間基準取成功確認時間 t0，及對手頁首次同時顯示新棋與回合時間 t1。
- **預期輸出**：手數 1、第 1 欄底列新棋且輪到對手，t1 ≤ t0+2.000s。
- **必須不變**：原房與兩席。
- **預期 Red**：到 t0+2.001s 才同見新棋和回合。
- **需求依據**：NFR-001、SC-002、FR-004；UI O2、research §2。

### US2 離線後在期限內續局

#### C68 評估保存 30 秒邊界應有終局

- **類型**：TDD Slice
- **介面／seam**：D3 Store.assessRooms/savedGame/members；B3 定時整合見 C35
- **意圖**：防止「A=29.999999s 便保存 timeout」。
- **前置條件**：已有一手棋局，隔離庫；A=T0，B 在線／暫離／同時到期依環境。
- **輸入**：分房於 T0+29.999999s、+30s、+30.000001s 傳入 Clock 呼叫 assessRooms。
- **觀測通道**：savedGame、members 首讀；B3/F3 以 C35 看等待。
- **預期輸出**：門檻前無此逾時終局；達門檻 B 在線為 timeout、B 勝，B 尚可續期為 in_progress、無勝方，雙過期為 void、無勝方。
- **必須不變**：兩席時戳、原棋步。
- **預期 Red**：A=29.999999s 便保存 timeout。
- **需求依據**：FR-009、FR-010；plan B3、DBML D3。

#### C69 暫離在 5 秒含等號生效

- **類型**：TDD Slice
- **介面／seam**：D3 Store.assessRooms/members、OnlineRoom.away/evaluate；B3/F3 見 C31/C35
- **意圖**：防止「5s 仍回 playing」。
- **前置條件**：已有一手棋局，A=T0、B=T0+4s。
- **輸入**：分三房於 T0+4.999999s、+5s、+5.000001s 批次評估，領域以原欄序 [1]、兩時戳及同時間判斷。
- **觀測通道**：領域回傳狀態及 Store 唯讀時戳。
- **預期輸出**：領域依序 playing、paused、paused；Store 評估後時間未更新、未產生終局，畫面等待另由 C35 觀察。
- **必須不變**：原棋步及兩席原時戳。
- **預期 Red**：5s 仍回 playing。
- **需求依據**：FR-009、FR-010；DBML D3、FR 門檻。

#### C28 在線離房裁定並可重播原離房操作

- **類型**：TDD Slice
- **介面／seam**：B3 leave、D1/D2 Store.leave/members/savedGame
- **意圖**：防止「結果維持 in_progress」。
- **前置條件**：已有一手棋局，兩席在線。
- **輸入**：小明 leave，首讀後以原憑證原 op 重送。
- **觀測通道**：HTTP、首讀；未離席小華頁由 C79 取證。
- **預期輸出**：200、resignation、小華勝，原回執重播且 room=null；有效席只有小華。
- **必須不變**：原一手。
- **預期 Red**：結果維持 in_progress。
- **需求依據**：FR-008、FR-016、US2-1；OpenAPI leaveRoom。

#### C29 尚具資格的暫離席離房仍判認輸

- **類型**：TDD Slice
- **介面／seam**：B3 leave、Store.leave/savedGame
- **意圖**：防止「房只存 paused 無勝方」。
- **前置條件**：已有一手棋局，小明達 5s、未滿 30s，小華在線，評估後已暫停。
- **輸入**：小明用新 op 離房。
- **觀測通道**：回應、savedGame、members。
- **預期輸出**：離席成功，resignation、小華勝、僅保留小華席。
- **必須不變**：盤凍結，小華時戳不變。
- **預期 Red**：房只存 paused 無勝方。
- **需求依據**：FR-008、FR-010；OpenAPI leaveRoom。

#### C30a 其他合法房間操作保留既有連四

- **類型**：TDD Slice
- **介面／seam**：B3 leave/sync、Store.assessRooms/savedGame；聊天見 C30b
- **意圖**：防止「評估把 connect_four 改成 timeout」。
- **前置條件**：七手直連四，每操作一房，原席仍具相應資格。
- **輸入**：小華用新 op 離房、原席同步、或以 T0+30s 評估。
- **觀測通道**：回應、savedGame、members。
- **預期輸出**：只做相應釋席、讀取或評估，回讀仍 connect_four、小明勝。
- **必須不變**：G、七手、勝方。
- **預期 Red**：評估把 connect_four 改成 timeout。
- **需求依據**：FR-006、FR-008、FR-010、FR-016；OpenAPI 全域。

#### C31 在線當手在對手達 5 秒時不能落子

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 moves、F3 見 C35
- **意圖**：防止「接受第 2 手」。
- **前置條件**：已有一手棋局，小明先手，A 小明=T0、B 小華=T0+4s。
- **輸入**：T0+5s 小華 move(2,2)。
- **觀測通道**：HTTP、savedGame/members；等待畫面另取。
- **預期輸出**：409 GAME_PAUSED，沒有第 2 手。
- **必須不變**：原盤、手數、結果及兩席時間。
- **預期 Red**：接受第 2 手。
- **需求依據**：FR-009、US2-2；OpenAPI playMove。

#### C32 5 秒前當手仍可行棋且不續期

- **類型**：TDD Slice
- **介面／seam**：B2 moves、Store.play/moves/members
- **意圖**：防止「第 2 手提早被 GAME_PAUSED 拒絕，或小華原時間被換成當前時間」。
- **前置條件**：同 C31 的角色與在線時間，另房。
- **輸入**：T0+4.999999s 小華 move(2,2)。
- **觀測通道**：回應與持久首讀。
- **預期輸出**：200，第 2 手落第 2 欄底列，下一手小明。
- **必須不變**：首手及兩席時戳。
- **預期 Red**：第 2 手提早被 GAME_PAUSED 拒絕，或小華原時間被換成當前時間。
- **需求依據**：FR-005、FR-009、FR-010；OpenAPI playMove。

#### C33 期限前原身分同步續同一局

- **類型**：TDD Slice
- **介面／seam**：B3 sync、Store.sync/members；F3 由 C35 取證
- **意圖**：防止「同步另發座位或仍 paused」。
- **前置條件**：已有一手棋局，小明先手，A=T0，B=T0+29s。
- **輸入**：T0+29.999999s 小明原頁重整並取得原憑證 sync，再由小華 move(2,2)。
- **觀測通道**：同步回應、首讀時戳、續手回應。
- **預期輸出**：200、同 R/G/小明 ID、原一手及小華當手，playing；首讀小明時戳等於同步時間，小華仍 T0+29s；第 2 手合法。
- **必須不變**：原盤、席位及 B 時戳在同步前後相同。
- **預期 Red**：同步另發座位或仍 paused。
- **需求依據**：FR-009、FR-010、FR-011、US2-3；OpenAPI syncRoom。

#### C34 重啟後原身分回原席

- **類型**：TDD Slice
- **介面／seam**：F3/B3 sync、B1 join、Store.savedGame/members
- **意圖**：防止「重啟給小美原座位」。
- **前置條件**：已有一手棋局，原庫、原頁保留，兩席原時戳可查。
- **輸入**：T0+10s 同庫重啟 HTTP；小華先用原頁同步，小明隨即重整；小美用 K、新憑證、新 op 加入。
- **觀測通道**：兩原頁回應／座位、join 及持久讀。
- **預期輸出**：原兩席皆回原 R/G 及原一手輪次，最後恢復 playing；小美 409 ROOM_UNAVAILABLE。
- **必須不變**：確認棋步及原席。
- **預期 Red**：重啟給小美原座位。
- **需求依據**：FR-011、FR-015、US2-3；OpenAPI syncRoom/joinRoom。

#### C48 A 落子時 A 已到期、B 在線

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves、Service.play、Store.play
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 在線，T0+29s，操作前首讀確認未裁定，由另一席先走以使 A 為合法當手。
- **輸入**：T0+30s，A 以合法輪次發 move(2,2)。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：403 RECONNECT_EXPIRED、B timeout 勝；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、B 原時戳、A 原時戳。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、FR-005；OpenAPI 全域第 11 行及 playMove、DBML D2/D3。

#### C49 B 落子時 A 已到期、B 在線

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves、Service.play、Store.play
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 在線，T0+29s，操作前首讀確認未裁定，由另一席先走以使 B 為合法當手。
- **輸入**：T0+30s，B 以合法輪次發 move(2,2)。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：409 GAME_FINISHED、B timeout 勝；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、B 原時戳、A 原時戳。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、FR-005；OpenAPI 全域第 11 行及 playMove、DBML D2/D3。

#### C50 A 落子時 A 已到期、B 暫離可續期

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves、Service.play、Store.play
- **意圖**：防止「首讀在另一席尚未返回時已保存 timeout」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 暫離可續期，T0+20s，操作前首讀確認未裁定，由另一席先走以使 A 為合法當手。
- **輸入**：T0+30s，A 以合法輪次發 move(2,2)。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：403 RECONNECT_EXPIRED、等待且尚無裁定；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、B 原時戳、A 原時戳。
- **預期 Red**：首讀在另一席尚未返回時已保存 timeout。
- **需求依據**：FR-010、FR-016、FR-005；OpenAPI 全域第 11 行及 playMove、DBML D2/D3。

#### C51 B 落子時 A 已到期、B 暫離可續期

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves、Service.play、Store.play
- **意圖**：防止「首讀在另一席尚未返回時已保存 timeout」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 暫離可續期，T0+20s，操作前首讀確認未裁定，由另一席先走以使 B 為合法當手。
- **輸入**：T0+30s，B 以合法輪次發 move(2,2)。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：409 GAME_PAUSED、等待且尚無裁定；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、B 原時戳、A 原時戳。
- **預期 Red**：首讀在另一席尚未返回時已保存 timeout。
- **需求依據**：FR-010、FR-016、FR-005；OpenAPI 全域第 11 行及 playMove、DBML D2/D3。

#### C52 A 落子時 A 已到期、B 也到期

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves、Service.play、Store.play
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 也到期，T0，操作前首讀確認未裁定，由另一席先走以使 A 為合法當手。
- **輸入**：T0+30s，A 以合法輪次發 move(2,2)；獨立房對調紅黃席重演。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：403 RECONNECT_EXPIRED、void 且無勝方；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、B 原時戳、A 原時戳。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、FR-005；OpenAPI 全域第 11 行及 playMove、DBML D2/D3。

#### C53 A 離房時 A 已到期、B 在線

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave、Service.leave、Store.leave
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 在線，T0+29s，操作前首讀確認未裁定。
- **輸入**：T0+30s，A 原憑證用新 op 發 leave。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：403 RECONNECT_EXPIRED、不釋席、B timeout 勝；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、A 原時戳。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、FR-008；OpenAPI 全域第 11 行及 leaveRoom、DBML D2/D3。

#### C54 B 離房時 A 已到期、B 在線

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave、Service.leave、Store.leave
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 在線，T0+29s，操作前首讀確認未裁定。
- **輸入**：T0+30s，B 原憑證用新 op 發 leave。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：200、B 釋席、B timeout 勝；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、A 原時戳。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、FR-008；OpenAPI 全域第 11 行及 leaveRoom、DBML D2/D3。

#### C55 A 離房時 A 已到期、B 暫離可續期

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave、Service.leave、Store.leave
- **意圖**：防止「首讀在另一席尚未返回時已保存 timeout」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 暫離可續期，T0+20s，操作前首讀確認未裁定。
- **輸入**：T0+30s，A 原憑證用新 op 發 leave。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：403 RECONNECT_EXPIRED、不釋席、等待且尚無裁定；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、A 原時戳。
- **預期 Red**：首讀在另一席尚未返回時已保存 timeout。
- **需求依據**：FR-010、FR-016、FR-008；OpenAPI 全域第 11 行及 leaveRoom、DBML D2/D3。

#### C56 B 離房時 A 已到期、B 暫離可續期

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave、Service.leave、Store.leave
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 暫離可續期，T0+20s，操作前首讀確認未裁定。
- **輸入**：T0+30s，B 原憑證用新 op 發 leave。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：200、B 釋席、A 因 B resignation 獲勝；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、A 原時戳。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、FR-008；OpenAPI 全域第 11 行及 leaveRoom、DBML D2/D3。

#### C57 A 離房時 A 已到期、B 也到期

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave、Service.leave、Store.leave
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 也到期，T0，操作前首讀確認未裁定。
- **輸入**：T0+30s，A 原憑證用新 op 發 leave；獨立房對調紅黃席重演。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：403 RECONNECT_EXPIRED、不釋席、void 且無勝方；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、雙席原時戳、A 原時戳。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、FR-008；OpenAPI 全域第 11 行及 leaveRoom、DBML D2/D3。

#### C58 A 同步時 A 已到期、B 在線

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync、Service.sync、Store.sync
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 在線，T0+29s，操作前首讀確認未裁定。
- **輸入**：T0+30s，A 原憑證單獨發 sync。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：200、A canAct=false、B timeout 勝；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、A 原時戳。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016；OpenAPI 全域第 11 行及 syncRoom、DBML D2/D3。

#### C59 B 同步時 A 已到期、B 在線

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync、Service.sync、Store.sync
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 在線，T0+29s，操作前首讀確認未裁定。
- **輸入**：T0+30s，B 原憑證單獨發 sync。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：200、快照 finished、B timeout 勝；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、A 原時戳。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016；OpenAPI 全域第 11 行及 syncRoom、DBML D2/D3。

#### C60 A 同步時 A 已到期、B 暫離可續期

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync、Service.sync、Store.sync
- **意圖**：防止「首讀在另一席尚未返回時已保存 timeout」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 暫離可續期，T0+20s，操作前首讀確認未裁定。
- **輸入**：T0+30s，A 原憑證單獨發 sync。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：200、A canAct=false、paused、尚無裁定；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、A 原時戳。
- **預期 Red**：首讀在另一席尚未返回時已保存 timeout。
- **需求依據**：FR-010、FR-016；OpenAPI 全域第 11 行及 syncRoom、DBML D2/D3。

#### C61 B 同步時 A 已到期、B 暫離可續期

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync、Service.sync、Store.sync
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 暫離可續期，T0+20s，操作前首讀確認未裁定。
- **輸入**：T0+30s，B 原憑證單獨發 sync。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：200、B 及時返回並續期為 T0+30s、B timeout 勝；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、A 原時戳。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016；OpenAPI 全域第 11 行及 syncRoom、DBML D2/D3。

#### C62 A 同步時 A 已到期、B 也到期

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync、Service.sync、Store.sync
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 也到期，T0，操作前首讀確認未裁定。
- **輸入**：T0+30s，A 原憑證單獨發 sync；獨立房對調紅黃席重演。
- **觀測通道**：回應後首讀 savedGame/moves/members；另保留同前提無 HTTP／定時工作者的 Store 命令及首讀。
- **預期輸出**：200、呼叫席 canAct=false、void 且無勝方；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、雙席原時戳、A 原時戳。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016；OpenAPI 全域第 11 行及 syncRoom、DBML D2/D3。

#### C70 一席到期後等待另一席返回或到期

- **類型**：TDD Slice
- **介面／seam**：B3 sync、Store.sync/assessRooms、F3 見 C35
- **意圖**：防止「第一步就給 A 續期，或雙到期仍等待」。
- **前置條件**：已有一手棋局，A=T0、B=T0+20s。
- **輸入**：T0+30s 由 A 單獨 sync；分房在 T0+49.999999s 由 B sync 或 T0+50s 只執行 assessRooms。
- **觀測通道**：A、B 同步及每步保存首讀。
- **預期輸出**：第一步 paused，A canAct=false、無終局；後兩組分別 timeout/B 勝與 void/無勝方。
- **必須不變**：A=T0、棋步相同。
- **預期 Red**：第一步就給 A 續期，或雙到期仍等待。
- **需求依據**：FR-010、US2-4；OpenAPI syncRoom。

#### C71a 已逾期身分重啟後只能讀原裁定

- **類型**：TDD Slice
- **介面／seam**：B3 sync/leave、B2 moves、Store.savedGame/members
- **意圖**：防止「A 同步後能重新離席或落子」。
- **前置條件**：已有一手及 B timeout 勝，A 原憑證保留。
- **輸入**：原庫重啟，A sync；各組再送 A move(2,2) 或 A leave，兩組 A 都是原合法座位，落子組由 A 為此前當手。
- **觀測通道**：回應及保存首讀。
- **預期輸出**：sync 200、canAct=false、仍 timeout/B 勝；命令 403 RECONNECT_EXPIRED。
- **必須不變**：原棋步、A 座位與時戳、結果。
- **預期 Red**：A 同步後能重新離席或落子。
- **需求依據**：FR-010、FR-011、FR-015、US2-4；OpenAPI 各端點。

#### C72a 暫離者落子不能變成返回

- **類型**：TDD Slice
- **介面／seam**：B2 moves、Store.play/members
- **意圖**：防止「A 因送落子而續期」。
- **前置條件**：已有一手，A 為當手且達 5s 未滿 30s，B 在線。
- **輸入**：A 送 move(2,2)。
- **觀測通道**：HTTP、首讀棋步與兩時戳。
- **預期輸出**：409 GAME_PAUSED，仍只一手。
- **必須不變**：棋步及兩席時戳。
- **預期 Red**：A 因送落子而續期。
- **需求依據**：FR-009、FR-010；OpenAPI playMove。

#### C72b 暫離離房只做認輸與釋席

- **類型**：TDD Slice
- **介面／seam**：B3 leave、Store.leave/members/savedGame
- **意圖**：防止「B 時戳變成新的請求時間」。
- **前置條件**：同 C29，A 小明已暫離、未到期。
- **輸入**：A 用新 op leave。
- **觀測通道**：回應及首讀。
- **預期輸出**：200、A 不再是有效席、小華因 resignation 勝；離席者最後在線無唯讀證據。
- **必須不變**：B 的 T0 基準後已記錄值及棋盤。
- **預期 Red**：B 時戳變成新的請求時間。
- **需求依據**：FR-008、FR-010；OpenAPI leaveRoom。

#### C73 事件先後決定唯一合法終局

- **類型**：TDD Slice
- **介面／seam**：B2 moves、Store.play/assessRooms/savedGame
- **意圖**：防止「期限先到後仍提交第 7 手」。
- **前置條件**：可行棋房，B 先手且六手已確認（欄 1,2,1,2,1,2），B 當手；A=T0，B 在線，另做離線界線前提交對照。
- **輸入**：第一組在 A 未達 5s 前先提交 B move(7,1)，越過 30s 再評估；第二組 A 到期後再送合法勝利手；競合組評估與該手重疊，只有勝利手實際使用未暫離時間才允許 connect_four。
- **觀測通道**：每一步完成後首讀、兩操作回應。
- **預期輸出**：先確認連四保留 B connect_four 七手；期限先到為 B timeout 六手且拒絕勝利手；重疊只驗合法單一終局且棋步與結果配對。
- **必須不變**：原六手及 A 時戳。
- **預期 Red**：期限先到後仍提交第 7 手。
- **需求依據**：FR-005、FR-006、FR-010、FR-016；OpenAPI 全域、DBML D2/D3。

#### C74a 評估與落子、離房或同步競合只保存合法裁定

- **類型**：TDD Slice
- **介面／seam**：B2 moves、B3 leave/sync、Store.assessRooms
- **意圖**：防止「先保存的結果被另一操作改判」。
- **前置條件**：已有一手，A=T0 已到期，B=T0+29s 在線，另組 B=T0+20s 可續期。
- **輸入**：分房令 B 的 move(2,2)、leave 或 sync 與 assessRooms 依命令先返回、評估先返回、重疊三組執行；move 組 B 當手。
- **觀測通道**：每個明確順序在首步後先讀再送次步；重疊後首讀。
- **預期輸出**：依 C49/C51、C54/C56、C59/C61 結果核對，每次已保存終局維持；暫離 B 的同步會返回、離房會認輸、落子不會形成終局。重疊僅驗合法集合及與命令效果配對。
- **必須不變**：A 時戳、原棋步及已確立終局。
- **預期 Red**：先保存的結果被另一操作改判。
- **需求依據**：FR-010、FR-016；OpenAPI 全域、plan B3。

#### C75 重啟保留兩席原期限

- **類型**：TDD Slice
- **介面／seam**：B3 sync、F3、Store.savedGame/members
- **意圖**：防止「A 重啟後恢復可操作」。
- **前置條件**：已有一手，A=T0、B=T0+20s，保持原庫及兩頁。
- **輸入**：T0+30s 重啟 HTTP，A 原席同步；分房於 T0+49.999999s B 返回或於 T0+50s 由 A 同步讀裁定。
- **觀測通道**：原席回應、持久首讀及畫面。
- **預期輸出**：A 仍 expired 且原盤；B 及時回則 B timeout 勝，雙到期則 void；重啟沒有重算起點。
- **必須不變**：A 時戳、原盤、原席。
- **預期 Red**：A 重啟後恢復可操作。
- **需求依據**：FR-010、FR-011、FR-015、US2-4；OpenAPI syncRoom。

#### C45b 離房收據不因重送洩露給另一憑證

- **類型**：TDD Slice
- **介面／seam**：B3 leave、Store.leave/members
- **意圖**：防止「訪客得到原離房收據」。
- **前置條件**：C28 定義的原離房成功房。
- **輸入**：原席重送原 op，另一房的訪客重送同 op。
- **觀測通道**：HTTP 及首讀。
- **預期輸出**：原席同收據及狀態，room=null；訪客 403 不含房間或收據。
- **必須不變**：原終局及有效席。
- **預期 Red**：訪客得到原離房收據。
- **需求依據**：FR-015、FR-016；OpenAPI 全域、leaveRoom。

#### C46 先完成的連四或認輸為唯一終局

- **類型**：TDD Slice
- **介面／seam**：B2 moves、B3 leave、Store.play/leave/savedGame
- **意圖**：防止「後到離房把連四改為認輸」。
- **前置條件**：可行棋房，兩席在線，小明前六手（欄 1,2,1,2,1,2）後為當手。
- **輸入**：分房小明 move(7,1) 完成且取證後小華 leave；另反序；第三組兩者重疊。
- **觀測通道**：回應及每段持久首讀。
- **預期輸出**：順序組分別 connect_four／resignation，均小明勝；前者七手、後者六手。重疊只接受這兩種一致配對，已裁定後勝利手不再新增。
- **必須不變**：前六手不變。
- **預期 Red**：後到離房把連四改為認輸。
- **需求依據**：FR-005、FR-006、FR-008、FR-016；OpenAPI 全域。

#### C35 隔離一頁後暫停、返回及裁定

- **類型**：Acceptance Journey
- **介面／seam**：F2/F3 經 B2/B3 真實 HTTP
- **意圖**：驗證斷線後原頁能接續或看到裁定。
- **前置條件**：新分頁；每分支由真後端開獨立同前提房，小明已先下第 1 手第 1 欄。
- **輸入**
  1. 隔離小明原頁網路，最後在線 T0，小華保持在線；T0+5s 由小華觀看並嘗試第 2 手第 2 欄。
  2. 返回分支在 T0+29.999999s 恢復小明網路並重整，小華保持在線；恢復後小華下第 2 欄。
  3. 另房至 T0+30s，小華在線；等待分支令小華最後在線 T0+20s，分房令小華在 T0+49.999999s 返回或兩席都到期才讀裁定。
- **觀測通道**：兩頁原座、盤、手數、文字與欄控制，B2/B3 回應。
- **預期輸出**
  1. 「等待重連」，原盤一手且鎖盤，已送的 B2 操作遭拒。
  2. 小明回原席、同 G、一手及小華當手；合法下一手出現在兩頁。
  3. 小華在線或在自己期限內返回時顯示小華逾時勝；未返回但仍可續期時等待；兩席到期後顯示「對局作廢。雙方重連均已逾時」，終局鎖盤。
- **必須不變**：原席、原首手；逾時分支維持一手。
- **預期 Red**：重整分配新席或兩席到期仍可落子。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3、US2-4、US2 Independent Test；UI O3。

#### C79 正確呈現重連與裁定且鎖盤

- **類型**：TDD Slice
- **介面／seam**：F2/F3 經 B3
- **意圖**：防止「作廢顯示任一人勝出」。
- **前置條件**：分房取得 C28/C31/C68/C70 的結果，有原頁可看。
- **輸入**：未離席原頁讀取畫面，對欄 2 嘗試操作。
- **觀測通道**：可見提示、勝方、棋盤與欄可用度。
- **預期輸出**：依序顯示小華勝／小明認輸、等待重連、逾時勝方或雙方逾時作廢，欄皆停用。
- **必須不變**：最後確認盤面。
- **預期 Red**：作廢顯示任一人勝出。
- **需求依據**：FR-008、FR-009、FR-010、US2-1、US2-2、US2-4；UI §4。

### US3 在同一房間交換訊息

#### C36 同房收發維持一致的原文次序

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、F4、D2 savedGame
- **意圖**：防止「雙方看到相反順序」。
- **前置條件**：小明小華雙席房、已有一手棋局、七手直連四各一組，有會籍且未到期。
- **輸入**：小明 msg(你好)，小華 msg(到你了)，兩人各 GET；原頁重整後讀回。
- **觀測通道**：兩則收據、雙方 GET、重整清單與保存棋盤。
- **預期輸出**：各送件 200，兩清單逐項同序，sequenceNumber 1、2，senderMemberId、暱稱、原文對應；重整後同清單。
- **必須不變**：原 G、原棋步、回合及終局。
- **預期 Red**：雙方看到相反順序。
- **需求依據**：FR-012、FR-015、US3-1、SC-005；OpenAPI MessageList、DBML D4。

#### C37a 房外無法讀訊息

- **類型**：TDD Slice
- **介面／seam**：B4 GET messages
- **意圖**：防止「回應露出任何訊息」。
- **前置條件**：已有兩筆訊息；小美只持房碼，另一組持他房憑證。
- **輸入**：各從獨立身分嘗試對 R GET。
- **觀測通道**：HTTP 及原席 GET。
- **預期輸出**：有其他房憑證 403 ROOM_FORBIDDEN；只持房碼若缺 Bearer 為 401，若有訪客 Bearer 為 403；皆無訊息。C43b 使用他房的寫入組。
- **必須不變**：原兩筆及順序。
- **預期 Red**：回應露出任何訊息。
- **需求依據**：FR-013、FR-016、US3-2、SC-005；OpenAPI listMessages。

#### C37b/C43b 房外無法寫訊息

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止「房內清單多出「旁觀者」」。
- **前置條件**：已有兩筆訊息；小美持新訪客或他房合法憑證。
- **輸入**：各對 R msg(旁觀者)。
- **觀測通道**：HTTP、原席 GET。
- **預期輸出**：403 ROOM_FORBIDDEN、無房間或收據。
- **必須不變**：原兩筆內容、次序及盤。
- **預期 Red**：房內清單多出「旁觀者」。
- **需求依據**：FR-013、FR-016、US3-2；OpenAPI sendMessage。

#### C38a 純空白不入列

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止「空白變成第三則」。
- **前置條件**：已有兩筆訊息。
- **輸入**：小明 msg(兩個 U+0020)。
- **觀測通道**：回應、GET。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：原兩筆與序號。
- **預期 Red**：空白變成第三則。
- **需求依據**：FR-013、US3-2；OpenAPI SendMessage。

#### C38b 訊息長度按 Unicode 碼位限制

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止「100 個 😀 被拒絕」。
- **前置條件**：已有兩筆訊息，每長度獨立房。
- **輸入**：小明依組送「好」×99/100/101，以及 😀×100/101。
- **觀測通道**：回應、GET。
- **預期輸出**：三個合法組是 200、恰新增 sequenceNumber=3 且原文完整；兩個 101 組皆 400 MESSAGE_TOO_LONG、無新訊息。
- **必須不變**：既有兩筆順序及內容。
- **預期 Red**：100 個 😀 被拒絕。
- **需求依據**：FR-013、US3-2；OpenAPI SendMessage、spec Assumptions。

#### C40a 同訊息 op 重送只入列一次

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止「同一文字占了兩個序號」。
- **前置條件**：已有兩筆訊息。
- **輸入**：小明同 op 重疊送 msg(再一局)，回應後再重播一次。
- **觀測通道**：原收據及 GET。
- **預期輸出**：全部 200 同一訊息、同 sequenceNumber=3，原清單只增加一則。
- **必須不變**：原兩筆。
- **預期 Red**：同一文字占了兩個序號。
- **需求依據**：FR-012、FR-015、FR-016；OpenAPI sendMessage。

#### C40b 不同訊息並行分到不同順序

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止「兩筆拿相同序號」。
- **前置條件**：已有兩筆訊息。
- **輸入**：小明 msg(紅方)、小華 msg(黃方)，各新 op 同時送。
- **觀測通道**：雙方 GET 與收據。
- **預期輸出**：兩次 200，各一則，序號集合恰為 3、4、兩方同序，依提交分配不固定發送角色。
- **必須不變**：原兩筆。
- **預期 Red**：兩筆拿相同序號。
- **需求依據**：FR-012、FR-015、FR-016；DBML D4、OpenAPI sendMessage。

#### C41 同庫重啟讀回原身份、棋步、裁定和訊息

- **類型**：TDD Slice
- **介面／seam**：B4 GET、B3 sync、F3/F4、Store.savedGame
- **意圖**：防止「空訊息清單但棋局仍可讀」。
- **前置條件**：已有兩筆訊息，各在已有一手及七手直連四房；記先手、原會員、結果及清單。
- **輸入**：保留原庫與原頁，在席位可恢復時停止再啟動 HTTP；同原憑證 GET 並重整。
- **觀測通道**：GET、原頁、B3 回應與保存首讀。
- **預期輸出**：兩原席、R/G、棋步與輪次或已確認終局，以及按序兩筆訊息都等於已確認值。
- **必須不變**：原位、原盤、原結果和訊息。
- **預期 Red**：空訊息清單但棋局仍可讀。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、跨故事1；OpenAPI listMessages/syncRoom、DBML D4。

#### C30b 合法聊天不能改動既有終局

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、Store.savedGame
- **意圖**：防止「聊天把終局改成 timeout」。
- **前置條件**：七手直連四，兩席仍有會籍。
- **輸入**：小華 msg(好棋)。
- **觀測通道**：GET 及首讀。
- **預期輸出**：只新增一則小華的原文訊息。
- **必須不變**：connect_four、小明勝、七手。
- **預期 Red**：聊天把終局改成 timeout。
- **需求依據**：FR-006、FR-012、FR-016；OpenAPI sendMessage。

#### C44b 聊天 op 改輸入只保留第一次效果

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止「衝突回 409 但仍新增「黃方」」。
- **前置條件**：已有兩筆訊息。
- **輸入**：小明 msg(紅方) 得 200，同 op 改 msg(黃方)；另分房用已提交的 ready op 發 msg(紅方)。
- **觀測通道**：回應及 GET。
- **預期輸出**：兩種衝突皆 409 OPERATION_CONFLICT；第一組恰一則紅方，第二組沒有新增。
- **必須不變**：既有清單及 ready 效果。
- **預期 Red**：衝突回 409 但仍新增「黃方」。
- **需求依據**：FR-016；OpenAPI 全域、DBML D1。

#### C63 A 發訊時 A 已到期、B 在線

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 在線，T0+29s，操作前首讀確認未裁定；原兩則訊息在未達門檻時已保存。
- **輸入**：T0+30s，A 原憑證以新 op 發 msg(到你了)。
- **觀測通道**：回應後首讀 savedGame/moves/members，另由有會籍原席 GET messages；依風險條件判定 HTTP 能否歸因。
- **預期輸出**：403 RECONNECT_EXPIRED、無新訊息、B timeout 勝；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、B 原時戳、A 原時戳及原訊息清單前綴。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、FR-012；OpenAPI 全域第 11 行及 sendMessage、DBML D2/D3。

#### C64 B 發訊時 A 已到期、B 在線

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 在線，T0+29s，操作前首讀確認未裁定；原兩則訊息在未達門檻時已保存。
- **輸入**：T0+30s，B 原憑證以新 op 發 msg(到你了)。
- **觀測通道**：回應後首讀 savedGame/moves/members，另由有會籍原席 GET messages；依風險條件判定 HTTP 能否歸因。
- **預期輸出**：200、B 新增一則、B timeout 勝；應有裁定須於回應前保存，新訊息保留 B 暱稱與原文，序號為原最大值加一。
- **必須不變**：原棋盤與一手、B 原時戳、A 原時戳及原訊息清單前綴。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、FR-012；OpenAPI 全域第 11 行及 sendMessage、DBML D2/D3。

#### C65 A 發訊時 A 已到期、B 暫離可續期

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止「首讀在另一席尚未返回時已保存 timeout」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 暫離可續期，T0+20s，操作前首讀確認未裁定；原兩則訊息在未達門檻時已保存。
- **輸入**：T0+30s，A 原憑證以新 op 發 msg(到你了)。
- **觀測通道**：回應後首讀 savedGame/moves/members，另由有會籍原席 GET messages；依風險條件判定 HTTP 能否歸因。
- **預期輸出**：403 RECONNECT_EXPIRED、無新訊息、等待且尚無裁定；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、B 原時戳、A 原時戳及原訊息清單前綴。
- **預期 Red**：首讀在另一席尚未返回時已保存 timeout。
- **需求依據**：FR-010、FR-016、FR-012；OpenAPI 全域第 11 行及 sendMessage、DBML D2/D3。

#### C66 B 發訊時 A 已到期、B 暫離可續期

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止「首讀在另一席尚未返回時已保存 timeout」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 暫離可續期，T0+20s，操作前首讀確認未裁定；原兩則訊息在未達門檻時已保存。
- **輸入**：T0+30s，B 原憑證以新 op 發 msg(到你了)。
- **觀測通道**：回應後首讀 savedGame/moves/members，另由有會籍原席 GET messages；依風險條件判定 HTTP 能否歸因。
- **預期輸出**：200、B 新增一則、等待且尚無裁定；應有裁定須於回應前保存，新訊息保留 B 暱稱與原文，序號為原最大值加一。
- **必須不變**：原棋盤與一手、B 原時戳、A 原時戳及原訊息清單前綴。
- **預期 Red**：首讀在另一席尚未返回時已保存 timeout。
- **需求依據**：FR-010、FR-016、FR-012；OpenAPI 全域第 11 行及 sendMessage、DBML D2/D3。

#### C67 A 發訊時 A 已到期、B 也到期

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止「拒絕或成功回應表面正常，但隔離首讀仍為 in_progress」。
- **前置條件**：已有一手棋局，A 時戳 T0、B 也到期，T0，操作前首讀確認未裁定；原兩則訊息在未達門檻時已保存。
- **輸入**：T0+30s，A 原憑證以新 op 發 msg(到你了)；獨立房對調紅黃席重演。
- **觀測通道**：回應後首讀 savedGame/moves/members，另由有會籍原席 GET messages；依風險條件判定 HTTP 能否歸因。
- **預期輸出**：403 RECONNECT_EXPIRED、無新訊息、void 且無勝方；應有裁定須於回應前保存。
- **必須不變**：原棋盤與一手、B 原時戳、A 原時戳及原訊息清單前綴。
- **預期 Red**：拒絕或成功回應表面正常，但隔離首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、FR-012；OpenAPI 全域第 11 行及 sendMessage、DBML D2/D3。

#### C71b 已逾期原席重啟後不能另發訊息

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、B3 同步、Store.savedGame/members
- **意圖**：防止「多出 A 的新訊息」。
- **前置條件**：C71 已保存 B timeout 勝及原清單。
- **輸入**：同庫重啟後 A 原憑證 msg(到你了)，由 B 讀取。
- **觀測通道**：HTTP、GET、持久首讀。
- **預期輸出**：403 RECONNECT_EXPIRED；B 看見原清單。
- **必須不變**：A 時戳、原裁定及訊息。
- **預期 Red**：多出 A 的新訊息。
- **需求依據**：FR-010、FR-015、US2-4；OpenAPI sendMessage。

#### C72c 暫離但可續期者的聊天不續期

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、Store.members/savedGame
- **意圖**：防止「訊息保存後 A 時戳變為送件時間」。
- **前置條件**：已有一手與兩筆訊息，A 暫離未到期、B 在線。
- **輸入**：A msg(到你了) 用新 op。
- **觀測通道**：HTTP、GET、持久首讀。
- **預期輸出**：200、追加恰一則 A 的原文字。
- **必須不變**：A、B 原時戳和棋步。
- **預期 Red**：訊息保存後 A 時戳變為送件時間。
- **需求依據**：FR-010、FR-012；OpenAPI sendMessage。

#### C74b 發訊與定時評估重疊保持一致結果

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、Store.assessRooms
- **意圖**：防止「新增訊息時覆蓋已保存終局」。
- **前置條件**：已有一手，A=T0 已到期，B 在線或暫離可續期。
- **輸入**：分房以 B msg(到你了) 和明確評估依命令先返回、評估先返回、重疊執行。
- **觀測通道**：順序組首步返回後先讀；持久首讀及 GET。
- **預期輸出**：依 C64/C66，B 每組成功新增一則，B 在線最終 timeout/B 勝，B 暫離為無終局；重疊只取一致結果。
- **必須不變**：兩席時戳、已確認棋步及既有終局。
- **預期 Red**：新增訊息時覆蓋已保存終局。
- **需求依據**：FR-010、FR-016；OpenAPI 全域、plan B3。

#### C76 讀訊息本身不評估期限或續期

- **類型**：TDD Slice
- **介面／seam**：B4 GET messages、Store.savedGame/members
- **意圖**：防止「隔離成立時 GET 後多出 timeout」。
- **前置條件**：已有一手及兩筆訊息，A 到期 B 在線，savedGame 尚未裁定，須可排除 HTTP 背景評估。
- **輸入**：B 單獨 GET /messages，前後持久唯讀。
- **觀測通道**：GET 清單、savedGame、members。
- **預期輸出**：200 同順序；若隔離成立，讀完仍無新裁定且兩席時間原值。
- **必須不變**：現有訊息、時戳、棋步與結果。
- **預期 Red**：隔離成立時 GET 後多出 timeout。
- **需求依據**：FR-010、FR-012；OpenAPI listMessages。

#### C42 兩席互傳與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4/F3 經 B4/B3 真實 HTTP
- **意圖**：驗證只有房內兩席能從原頁重讀相同對話。
- **前置條件**：新分頁，兩席實際開局並確認一手；小美為第三獨立頁，只持房碼。
- **輸入**
  1. 小明送「你好」，等確認後小華送「<b>將軍</b>」。
  2. 小美對 R 嘗試讀取及寫入「旁觀者」。
  3. 兩個原分頁依序重整並等待已確認狀態。
- **觀測通道**：三頁聊天清單、提示，兩原席棋盤與 B3/B4 回應。
- **預期輸出**
  1. 兩內頁各恰兩則，順序為小明「你好」、小華「<b>將軍</b>」，保留原字串。
  2. 小美看到房外限制、零筆訊息，房內原清單仍兩筆。
  3. 原席回到相同訊息、盤面與輪次。
- **必須不變**：原棋步與輪次，已確認的清單值及順序。
- **預期 Red**：第三頁收到任一房內訊息，或原頁重整後順序交換。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、US3-1、US3-2、US3-3、SC-005、US3 Independent Test；UI O4。

#### C39 瀏覽器以原樣文字呈現標記符號

- **類型**：TDD Slice
- **介面／seam**：F4 經 B4 POST/GET
- **意圖**：防止「畫面只見粗體「將軍」」。
- **前置條件**：小明小華同房，訊息區可用。
- **輸入**：小明輸入 <b>將軍</b> 並傳送。
- **觀測通道**：小華訊息文字、元素及 HTTP 原文。
- **預期輸出**：可見文字整串為 <b>將軍</b>，訊息項目無由其內容建立的 b 元素。
- **必須不變**：其餘訊息順序。
- **預期 Red**：畫面只見粗體「將軍」。
- **需求依據**：FR-014、US3-3；UI §5、OpenAPI Message。

#### C78a 無效文字保留草稿並有相應提示

- **類型**：TDD Slice
- **介面／seam**：F4 經 B4
- **意圖**：防止「顯示提示但清空草稿」。
- **前置條件**：已有兩筆訊息的雙席房。
- **輸入**：小明分組輸入兩個空格、101 個「好」並觸發傳送驗證。
- **觀測通道**：輸入區提示、草稿和清單。
- **預期輸出**：分別顯示「請輸入訊息」「訊息最多 100 字」。
- **必須不變**：草稿原字串及原兩筆。
- **預期 Red**：顯示提示但清空草稿。
- **需求依據**：FR-013、US3-2；UI §5。

#### C78b 房外限制在畫面可理解

- **類型**：TDD Slice
- **介面／seam**：F4 經 B4
- **意圖**：防止「房外頁渲染任一條訊息」。
- **前置條件**：已有兩筆訊息，小美第三頁僅持房碼。
- **輸入**：對目標房觸發讀寫拒絕並交付回應。
- **觀測通道**：房外頁提示與兩席清單。
- **預期輸出**：「僅房內玩家可讀取或傳送訊息」，房外零條該房訊息。
- **必須不變**：兩席原清單。
- **預期 Red**：房外頁渲染任一條訊息。
- **需求依據**：FR-013、US3-2、SC-005；UI §4–5。

## NFR 涵蓋

| NFR | 方式 | 案例 | 判準 |
| --- | --- | --- | --- |
| NFR-001 | 瀏覽器單次時間斷言 | C27 | 確認成功到對手同見新棋及回合 ≤2 秒 |

## 需求涵蓋

| 需求 | 故事 | 案例 |
| --- | --- | --- |
| FR-001 | US1 | C01、C02、C23 |
| FR-002 | US1 | C02–C04、C77a |
| FR-003 | US1 | C07、C08、C23、C77b |
| FR-004 | US1 | C11、C23、C24、C27、C77c |
| FR-005 | US1 | C11–C16、C18、C23、C77c |
| FR-006 | US1 | C16、C19–C21、C23、C30、C46 |
| FR-007 | US1 | C09、C10 |
| FR-008 | US2 | C28、C29、C46、C53–C57、C72b、C79 |
| FR-009 | US2 | C31–C33、C35、C68、C69、C72a、C79 |
| FR-010 | US2、US3 | C30a、C32、C33、C35、C48–C76、C79 |
| FR-011 | US2、US3 | C33–C35、C41、C71a、C75 |
| FR-012 | US3 | C30b、C36、C40–C42、C63–C67、C72c、C76 |
| FR-013 | US3 | C37、C38、C42、C78 |
| FR-014 | US3 | C39、C42 |
| FR-015 | US1–US3 | C01、C22、C34、C36、C40–C42、C71、C75 |
| FR-016 | US1–US3 | C04–C06、C08、C16–C18、C28、C37、C40、C43–C46、C48–C67、C73、C74、C77b |
| FR-017、FR-018 | US1 | C25；C26 |
| NFR-001、SC-002 | US1 | C27 |
| SC-001、SC-003 | US1 | C23；C17 |
| SC-004 | US2、US3 | C41 含訊息，C33–C35、C75 補原席、輪次及期限 |
| SC-005 | US3 | C37a、C42、C78b |
| 跨故事驗收 1、2 | US1–US3 | C41；C43–C46、C74 |
| US1-1、2、3、4 | US1 | C23；C03/C77a；C08/C77b；C11/C23/C24/C27 |
| US1-5、6、7、8 | US1 | C12–C16/C77c；C19–C23；C09/C10；C25/C26 |
| US2-1、2、3、4 | US2 | C28/C79；C31/C35；C33–C35；C35/C70/C71/C75/C79 |
| US3-1、2、3 | US3 | C36/C42；C37/C38/C78；C39/C42 |

FR-007 的釋位清準備與 SC-003 的重疊提交由 Java 的公開命令及保存結果判定，畫面無法證明其持久語意。FR-017、FR-018、FR-014 的實際呈現、NFR-001 和 SC-001/002 的多頁可見結果由瀏覽器判定。Java 無法觀察使用者端顯示或時間。

## 風險與未涵蓋

- **C48–C67 操作歸因**　另一席的 sync、定時評估及其他房內命令都可能代寫到期結果。C48–C52 保留合法當手、C53–C57 保留各角色離席資格、C58–C62 保留原憑證與合法返回角色。隔離 Store.play/leave/sync 保留相應業務命令，須確認 tokenHash、傳入時間／Clock、房鎖及提交語意。Service 同名方法可保留授權輸入，目前無證據可脫開排程。OnlineRoom.play/resign/checkIn/evaluate 僅證領域邏輯；assessRooms 能另做獨立裁定，無法代替玩家命令。members/moves/savedGame 與 GET messages 用於唯讀首讀。仍以所有原 HTTP 案驗授權、回應、接線及可見結果。
- **聊天和 HTTP 定時干擾**　C63–C67 只有 HTTP 具備相同角色及完整訊息保存行為。線上 [排程摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java) 宣告 fixedDelay=1000ms，測試環境以 online profile 啟動。推進時鐘無法證明先後。須有排程隔離或獨立可驗的寫入者及順序才能證發訊本身保存裁定，也才能判定 C76 的 GET 自身是否改動結果。此限制同樣適用排程無法隔離的 HTTP 落子、離房與同步。C74 只在證明控制成立時判定來源，重疊只驗合法不變量。
- **等待的保存觀測**　savedGame 首讀能證無終局，無法驗證等待的 room status 已保存。B3/F3 照常驗等待畫面與回應；額外的 sync 可能代寫，禁止用於首次保存歸因。members 只返回有效席，C54/C56/C72b 的離席者時戳無此唯讀觀測。
- **排程接線及重啟**　C68/C69 明確呼叫 Store.assessRooms(Clock)。實際排程啟用及共用注入時鐘有待整合，C35 保留實際使用路徑。重啟後第一筆寫入可能來自定時工作者，C34/C41/C71/C75 只主張恢復結果正確。
- **C47 故障回滾**　缺可穩定觸發指定提交階段中斷的公開控制，未能直接驗故障回滾。C44/C73 保留公開衝突、時序及終局一致性。
- **現有宣告限制**　D4 目前以 B4 GET 跨重啟間接取證，沒有公開 Store 訊息讀寫宣告。C24 使用 F2 及 HTTP 回應交付，未有可引用的 Node 狀態模組匯出。C25 只覆蓋舊模式可見的一輪及輪替，完整舊規則並未提供。前端 test:e2e 腳本與服務接線待實作。
