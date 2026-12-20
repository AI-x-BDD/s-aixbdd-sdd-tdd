# 測試規劃草稿：四子棋線上雙人對戰

## 測試範疇

- 依 [已選案例](selected.md) 保留 77 個候選來源的入選去向，C74、C75 列入未涵蓋。案例標題保留 C 編號，供追溯合併及參數列。
- 規劃依據為 [規格](project/specs/001-connect-four-online/spec.md)、[系統介面](project/specs/001-connect-four-online/plan.md)、[研究](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI 規劃](project/specs/001-connect-four-online/ui/plan.md)及本地參考摘錄。
- 依規格排除對戰技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管、歷史對局清單。FR-001～FR-018、NFR-001、SC-001～SC-005 均有規劃案例，部分效果的驗證限制見末節。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立可重現的房間、席位、已確認棋局。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 以已確認棋局驗證等待、逾時、重啟與原身分恢復。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 沿用已確認棋局和原身分恢復，驗證聊天保存、期限裁定及回讀。 |

各故事先驗資料庫，再驗 HTTP，接著驗完整旅程、前端切片及適用的 NFR。下列為首次規劃。各案建立獨立資料，案例編號表示能力的開發順序。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3.3 O1/O5、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2、§3.3 O2、§3.4、§4–5 | US1、US2、US3 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3.3 O3、§3.4、§4–5 | US1、US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3.3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI rooms、join、ready | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI moves、GameSnapshot、Receipt | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI sync、leave、RoomSnapshot | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI messages 的 GET/POST、MessageList、Receipt | US1、US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| --- | --- | --- | --- |
| 後端 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1–F4 | Playwright Chromium 雙頁整合 | `npm --prefix connect-four/frontend run test:e2e` |

命令依研究 §4，待測試入口建成。POM 摘錄的 Failsafe 位於 `online-tests` profile，交付時需核對該 profile 的啟用方式。前端 package 摘錄尚無測試 scripts。F2 如有公開狀態入口證據，可依研究 §4 以 `npm --prefix connect-four/frontend test` 補強已選回應次序案例。

## Seams

| 介面 | 公開操作與最早取證點 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D1、D2 | OnlineRoomStore 的 createRoom、addMember、createGame、addMove、members、moves、savedGame，DB-01～04 | 公開存取約束、提交後回讀、棋步排序 | HTTP 請求驗證、畫面 |
| D1、D2、D3 | 同一 Store 的 play、sync、leave、assessRooms，DB-05～19 | 原憑證雜湊的命令效果、候補席、固定 Instant／Clock 下的首讀、生效的裁定及時間 | Bearer 接線、排程實際觸發時點 |
| B1 | POST rooms、join、ready，BE-01 起 | 端點狀態、錯誤格式、原收據及房間快照 | 真畫面呈現 |
| B2 | POST moves，BE-12 起 | 傳輸、步數與行棋資格、盤面、裁定格式 | 畫面是否採用新盤、排程寫入歸因 |
| B3 | POST leave、sync，BE-08 起 | 原 Bearer、離開收據、原席恢復、回應與可讀終態 | 排程寫入歸因、畫面焦點 |
| B4、D4 | POST／GET messages，BE-49 起，重啟後同稿回讀 | 房內授權、原文、序號、收據、恢復 | 雙席到期後可能無合資格讀者，缺獨立唯讀訊息存取方法 |
| F1 | 原生模式選單、等候畫面，AJ-01 起 | 開房與入房操作、提示、既有模式入口 | 單筆交易內部邊界 |
| F2 | 原生棋盤欄位、回合與結果、回應交付，AJ-01 起 | 欄位權限與棋盤、舊狀態覆蓋、真雙頁延遲 | 拒絕後資料是否另被背景程序修正 |
| F3 | 原頁重整、離開確認及等待狀態，AJ-02 與 FE-06 | 回原席、停用、勝方與作廢提示 | 精確微秒、儲存寫入者 |
| F4 | 聊天輸入與清單，AJ-03 起 | 暱稱、順序、重整結果、純文字呈現 | 儲存交易中斷 |

Store 的方法簽名、唯讀 SELECT 摘錄、測試時鐘及排程來源見研究 §3–4 與 [Store 摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)。實際 HTTP 欄位以 OpenAPI 為準。直接 Store 案從建置前提到首讀不啟動 HTTP context。

## 測試資料與環境

### 環境

- **資料庫**：每案使用全新隔離的 MySQL 8.4 `connect_four_test`，套用功能遷移，無遺留房間、席位、棋步、收據或訊息。重啟案只重啟服務，同案容器與時鐘保留。直接 Store 使用同一資料庫的連線來源。
- **時間**：UTC，基準 T0 為 2026-12-13T00:00:00Z。微秒為最小測試步進。未標時間的後端案例固定在 T0，競爭案的兩個請求皆在同一測試時刻。門檻案從建置至首讀停送其他請求與雙頁自動同步。真雙頁量測使用運行中的時鐘。
- **先手**：精確後端案例的開局選擇固定為所需原席。HTTP 可先依實際先手安排欄序與輪次，再指定哪一席在時鐘上為 A 或 B。瀏覽器依回傳先手開始。見研究 §4 及 [測試環境摘錄](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java)。
- **瀏覽器**：本機隔離埠 5194／8194，兩位玩家與房外小美各用獨立前景情境。涉及斷線與回應次序的案例依指定時序控制請求。測試使用原生畫面。
- **固定輸入**：HTTP A、B、C 為小明、小華、小美各自獨立的不透明 Bearer。時間案例的 A 指基準席，可按實際先手分配暱稱。Store 的 hA、hB、hC 分別為 32 個 0xA1、0xB2、0xC3 位元組。直接命令的 requestHash 為對應測試輸入的 32 位元組摘要，測試輸入冪等重用時沿用原摘要。每案本地編號 `op(n)` 按 `00000000-0000-4000-8000-` 加 12 位十進位補零形成 UUID。測試擁有的低階資料識別值用 `op(901)` 起的 UUID。HTTP 的房碼 K、房間 R、棋局 G、席位 a/b/c 一律取實際成功回應之值。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| Store 等候房 | K7M4PX／小明 | createRoom(op(901), K7M4PX, op(902), 小明, hA, T0) | US1 DB-01 後 |
| Store 雙席 | 小明紅、小華黃 | 在 Store 等候房 addMember(R, op(903), 小華, YELLOW, hB, T0) | US1 DB-02 後 |
| Store 空盤 | G、固定先手、0 手 | Store 雙席用 createGame(R, op(904), 先手 ID, T0) 建立。時間序列以後續 `sync` 設定最後在線，見門檻案例的安排。 | US1 DB-03 後 |
| 小明等候房 | A／小明有效，房碼 K | A 建房，body 為 `{operationId:op(901),nickname:"小明"}` | US1 BE-01 後 |
| 小明小華雙席 | 房內 A/B，皆未準備 | 小明等候房由 B 加入，body 為 `{operationId:op(902),code:K,nickname:"小華"}` | US1 BE-02 後 |
| 雙席空盤 | 一棋局、0 手、先手已確認 | 小明小華雙席分別送 ready，body 為 `{operationId:op(903)}` 和 `{operationId:op(904)}` | US1 BE-07 後 |
| 已確認一手 | 首手落在第 1 欄底列，現輪後手 | 雙席空盤由先手送 moves，body 為 `{operationId:op(905),gameId:G,turnNumber:1,columnNumber:1}` | US1 BE-12 後 |
| 已確認六手 | 先手可直連四 | 雙席空盤按回應輪序送 `1,2,1,2,1,2`，每手使用該手數及 op(905) 起不同 ID | US1 BE-12 後 |
| 瀏覽器雙席棋局 | 獨立原頁的小明、小華 | 小明點「線上雙人」，填暱稱並「建立房間」。小華點「線上雙人」，填暱稱與 K，點「加入房間」。雙方點「準備」。 | US1 AJ-01 後 |
| 兩則已確認訊息 | 小明「先手」、小華「輪你」，各自原席及一手棋 | 已確認一手中由 A、B 依序 POST messages，body 分別為 `{operationId:op(906),messageText:"先手"}` 及 `{operationId:op(907),messageText:"輪你"}` | US3 BE-49 後 |

### 比對方式

- 「相同／維持」按已擷取基準逐欄判等。盤面按 6×7 陣列及每格值比對，列由頂到底，落點 rowNumber 則由底列起算。棋步及訊息按原順序比對，成員按席位或 ID 比對。
- 「恰一／只有」同時驗證數量與列出項目。「無新增／無資料」分別比較前後清單，或確認回應無房內快照、座位、棋步、訊息。「空」依欄位類型為 null、空清單或空 Optional。HTTP 錯誤核對狀態及 code，message 須是可理解的繁體中文提示。
- 原收據指逐欄等於首次成功收據，包含適用的原棋步、發訊者、序號及結果。不同次快照以房間、revision 及案例指定欄位判斷。競爭輸出允許任一合法勝方，成功數、保存結果與各收據必須對應。
- 後端案例的 HTTP 後端案例的路徑相對於 `/api/online/rooms`，`POST /` 指建房端點，`/{R}` 為實際房間 UUID。無 body 的 sync 與 GET 只送原 Bearer。欄序縮寫代表每手依下手者、G、手數和欄號送出 PlayMove，用不重複的 operationId。Store 的 R、G、a/b 取直接建立時指定或公開回傳的同案 ID。
- 時間案首讀依序取 savedGame(R)、moves(G)、members(R)，核對目前提交的結果、棋步和仍有效成員時間。日後重播與會續期的 sync 均排在首讀後。離房成功者已從公開 members 移除，該席更新前後的時間無法由此方法直接比對。

## 測試案例

### US1 與朋友從建房玩到終局

#### DB-01 建房後讀回首席（C76）

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止房間建立後遺失首席
- **前置條件**：環境「資料庫、時間」。
- **輸入**：createRoom(op(901), K7M4PX, op(902), 小明, hA, T0)。
- **觀測通道**：members(op(901))。
- **預期輸出**：恰有 op(902)、小明、RED、未準備、T0 的有效席。
- **必須不變**：無，空資料庫尚無房內基準。
- **預期 Red**：成員清單為空。
- **需求依據**：FR-002、FR-015；DBML D1/D3

#### DB-02 同房有效席位唯一（C76）

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.addMember、members
- **意圖**：防止同一有效席被第二次分配
- **前置條件**：Fixture「Store 等候房」。
- **輸入**：addMember(R, op(903), 小華, YELLOW, hB, T0)；再以 op(906)、小美、YELLOW、hC、T0 嘗試同席。
- **觀測通道**：members(R) 與命令回傳或拒絕。
- **預期輸出**：成功加入小華，第二次未加入。首讀恰有小明 RED、小華 YELLOW。
- **必須不變**：小明的 ID、席色與時間維持。
- **預期 Red**：首讀出現第三位有效成員，與小華同席。
- **需求依據**：FR-002、FR-015；DBML D1

#### DB-03 一房保留一局（C76）

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、savedGame
- **意圖**：防止同房建立第二局時覆蓋原局
- **前置條件**：Fixture「Store 雙席」。
- **輸入**：createGame(R, op(904), a, T0)；再嘗試 createGame(R, op(906), b, T0)。
- **觀測通道**：savedGame(R) 與命令結果。
- **預期輸出**：首局回讀為 op(904)、先手 a、0 手、in_progress、勝方空，第二局未建立。
- **必須不變**：首次讀回的整個 SavedGame 維持。
- **預期 Red**：重建後首讀變成 op(906)。
- **需求依據**：FR-003、FR-015；DBML D2

#### DB-04 同一手數不重覆存入（C76）

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.addMove、moves
- **意圖**：防止重覆手數覆蓋已確認棋步
- **前置條件**：Fixture「Store 空盤」。
- **輸入**：addMove(G, 1, 1)；成功首讀後再嘗試 addMove(G, 1, 2)。
- **觀測通道**：moves(G) 與兩次操作結果。
- **預期輸出**：首次讀回一筆 (G,1,1)，第二次未新增。
- **必須不變**：第二次後棋步恰為 (G,1,1)。
- **預期 Red**：第二次後讀回第 1 手改在第 2 欄。
- **需求依據**：FR-005、FR-015；DBML D2

#### BE-01 建房重播保留原房（C01）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /`
- **意圖**：防止同一建房請求重送時另外分房
- **前置條件**：環境「資料庫、固定輸入」。
- **輸入**：A 送兩次 {operationId:op(1),nickname:"小明"}。
- **觀測通道**：兩份 HTTP 回應、members(首份 room.id)。
- **預期輸出**：均為 201，receipt 相同。room.id、房碼 K、youMemberId 一致，房間 waiting 且只有小明一席，回應皆無 Bearer。
- **必須不變**：首份回應的房間與有效席識別維持。
- **預期 Red**：兩份 201 回傳不同 room.id。
- **需求依據**：FR-001、FR-015、FR-016、US1-1；OpenAPI createRoom

#### BE-02 加入重播保留原席（C02）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /join`
- **意圖**：防止同一加入請求重送時另配席位
- **前置條件**：Fixture「小明等候房」。
- **輸入**：B 送兩次 {operationId:op(2),code:K,nickname:"小華"}。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：兩次皆 201、receipt 相同、room.id=R，youMemberId=b，A/B 有不同有效席。
- **必須不變**：小明原席 a 維持。
- **預期 Red**：重送回另一成員 ID。
- **需求依據**：FR-001、FR-002、FR-016、US1-1；OpenAPI joinRoom

#### BE-03 等候房滿拒絕（C03）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /join`
- **意圖**：防止第三人加入已滿等候房
- **前置條件**：Fixture「小明小華雙席」。
- **輸入**：C 送 {operationId:op(3),code:K,nickname:"小美"}。
- **觀測通道**：HTTP 狀態、Error 與首讀。
- **預期輸出**：409 ROOM_FULL，回應無房內快照。
- **必須不變**：members 恰為原 A/B。
- **預期 Red**：小美取得 201 與房間快照。
- **需求依據**：FR-002、US1-2；OpenAPI joinRoom

#### BE-04 找不到房碼時拒絕（C04）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /join`
- **意圖**：防止不存在的房碼仍能入房
- **前置條件**：Fixture「小明等候房」。隔離庫尚未配發 NO4ROOM，先確認與 K 不同。
- **輸入**：C 送 {operationId:op(4),code:NO4ROOM,nickname:"小美"}。
- **觀測通道**：HTTP 狀態、Error 與首讀。
- **預期輸出**：404 ROOM_NOT_FOUND，回應無房內快照。
- **必須不變**：原房 R 仍只有小明。
- **預期 Red**：小美取得新席位及 201。
- **需求依據**：FR-002、US1-2；OpenAPI joinRoom

#### BE-05 同時競爭最後一席（C05）

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /join`
- **意圖**：防止並行加入同一空位時接受兩人
- **前置條件**：Fixture「小明等候房」。
- **輸入**：B {operationId:op(5),code:K,nickname:"小華"} 與 C {operationId:op(6),code:K,nickname:"小美"} 同時交付。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：恰一份 201，另一份 409 ROOM_FULL。members 恰為 A 與成功收據的成員。
- **必須不變**：小明仍占原席。
- **預期 Red**：兩份回應都為 201。
- **需求依據**：FR-002、FR-016；OpenAPI joinRoom、DBML D1

#### BE-06 單席準備保持等候（C07）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /{R}/ready`
- **意圖**：防止第一位準備即開局
- **前置條件**：Fixture「小明小華雙席」。
- **輸入**：A 送兩次 {operationId:op(7)}。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：兩次 200 同收據，只 A ready=true，room.status=waiting、game=null，savedGame 空。
- **必須不變**：B 的席位及 ready=false 維持。
- **預期 Red**：首次回應 game 有值。
- **需求依據**：FR-003、FR-016、US1-3；OpenAPI markReady

#### BE-07 同時準備只建立同一局（C08）

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /{R}/ready`
- **意圖**：防止雙方同時準備時建立兩局
- **前置條件**：Fixture「小明小華雙席」。
- **輸入**：A {operationId:op(8)}、B {operationId:op(9)} 同時送達。待兩份完成，分別用原 body 重送。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：皆 200。恢復快照為同 G、同一合法先手、空 6×7 盤、moveCount=0、兩席 ready=true。各重送保留各自原收據，savedGame 只讀回 G。
- **必須不變**：已分配的兩席不變。
- **預期 Red**：兩席在完成後讀到不同 game.id。
- **需求依據**：FR-003、FR-016、US1-3；OpenAPI markReady、DBML D2

#### BE-08 離開清準備並釋位（C09、C78）

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／`POST /{R}/leave`、`POST /join`
- **意圖**：防止等候離開後保留另一席舊準備
- **前置條件**：Fixture「小明小華雙席」。獨立列一由 A 先準備，列二由 B 先準備，準備 body 均為 {operationId:op(7)}。
- **輸入**：B {operationId:op(10)} 離開，先唯讀，重送同請求，再讓 C {operationId:op(11),code:K,nickname:"小美"} 補入，再重送 B 的原請求。
- **觀測通道**：每次 leave 回應及提交後 members(R)。
- **預期輸出**：離開 200、room=null，兩列首讀均只餘 A 且 ready=false。之後 C 加入 201。兩次重送收據都與首次相同，最後恰有 A/C。
- **必須不變**：A 的 ID 與席色維持。C 補位後再重送時，C 的 ID 與席色維持。
- **預期 Red**：第一個 leave 回 200 後，A 的 ready 仍為 true。
- **需求依據**：FR-007、FR-016、US1-7；OpenAPI leaveRoom/joinRoom

#### BE-09 最後一席離開使舊碼失效（C10）

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /{R}/leave`、`POST /join`
- **意圖**：防止最後一席退出後舊房碼仍可加入
- **前置條件**：Fixture「小明等候房」。
- **輸入**：A {operationId:op(12)} 離開成功後，C 送 {operationId:op(13),code:K,nickname:"小美"}。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：leave 200、room=null，members 空。舊碼加入回 404 ROOM_NOT_FOUND。
- **必須不變**：無，第一個命令釋出唯一席位。
- **預期 Red**：小美使用 K 獲 201。
- **需求依據**：FR-007、FR-002、US1-7；OpenAPI leaveRoom/joinRoom

#### BE-10 不同請求不能借用原操作 ID（C06）

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /join`、`POST /{R}/ready`
- **意圖**：防止原操作 ID 被改參數重用而再生效
- **前置條件**：Fixture「小明小華雙席」。另以 C 建立第二個房間 R2、K2（使用 op(906)）。
- **輸入**：每列獨立，B 重用原 join 的 op(902)：改暱稱為小華二、改 code 為 K2、改在 R 上 POST ready。
- **觀測通道**：HTTP Error，兩房 members、savedGame。
- **預期輸出**：各列 409 OPERATION_CONFLICT、無房內快照。
- **必須不變**：R 中兩席與準備維持，R2 仍只有原主 C，兩房均無局。
- **預期 Red**：重用 ID 後 R2 出現 B 的有效席。
- **需求依據**：FR-016；OpenAPI 總則、DBML D1

#### BE-11 跨房競爭同一收據鍵（C73）

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /join`
- **意圖**：防止兩個異房交易同時提交同一收據鍵
- **前置條件**：Fixture「小明等候房」。小美 C 另用 op(906) 建第二間等候房 R2、K2。
- **輸入**：B 同時向兩房送 {operationId:op(14),code:K,nickname:"小華"} 與 {operationId:op(14),code:K2,nickname:"小華"}。先首讀，後依成功房重送原請求。
- **觀測通道**：兩份 HTTP 結果及兩房 members。
- **預期輸出**：恰一份 201 及一份 409 OPERATION_CONFLICT。唯成功房新增 B，重送返回原收據。
- **必須不變**：各房原主的原席維持，失敗房仍只有原主。
- **預期 Red**：兩房各保留一個 B 席。
- **需求依據**：FR-016；OpenAPI 總則、DBML D1

#### BE-12 單欄依重力交替落子（C12）

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /{R}/moves`
- **意圖**：防止第二顆棋未疊在同欄下一空格
- **前置條件**：Fixture「雙席空盤」。
- **輸入**：先手 {operationId:op(15),gameId:G,turnNumber:1,columnNumber:1}、後手 {operationId:op(16),gameId:G,turnNumber:2,columnNumber:1}，第一份回應完成才交第二份。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：兩次 200。首手 rowNumber=1、moveCount=1、turnNumber=2、currentMemberId=後手。次手 rowNumber=2、moveCount=2、turnNumber=3、currentMemberId=先手。board[5][0] 為先手席色、board[4][0] 為後手席色。
- **必須不變**：第二手後首手的格色與已存棋步仍相同。
- **預期 Red**：第二手回報 rowNumber=1 或覆蓋第一顆棋。
- **需求依據**：FR-004、FR-005、US1-4；OpenAPI playMove、Move

#### BE-13 拒絕非當前玩家（C13）

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /{R}/moves`
- **意圖**：防止落子資格不符仍被提交
- **前置條件**：Fixture「雙席空盤」。
- **輸入**：後手 送 {operationId:op(17),gameId:G,turnNumber:1,columnNumber:1}。
- **觀測通道**：HTTP 狀態、Error 與首讀。
- **預期輸出**：409 WRONG_TURN，不回傳命令成功收據。
- **必須不變**：原先已確認棋步、棋盤、手數及棋局結果維持。
- **預期 Red**：回 200 且多一手。
- **需求依據**：FR-005、US1-5；OpenAPI playMove

#### BE-14 拒絕過時手數（C14）

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /{R}/moves`
- **意圖**：防止落子資格不符仍被提交
- **前置條件**：Fixture「雙席空盤」。先依序落欄 1、2，共兩手。
- **輸入**：先手 送 {operationId:op(18),gameId:G,turnNumber:1,columnNumber:4}。
- **觀測通道**：HTTP 狀態、Error 與首讀。
- **預期輸出**：409 STALE_TURN，不回傳命令成功收據。
- **必須不變**：原先已確認棋步、棋盤、手數及棋局結果維持。
- **預期 Red**：存出另一筆第 1 手。
- **需求依據**：FR-005、US1-5；OpenAPI playMove

#### BE-15 拒絕其他局識別（C14）

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /{R}/moves`
- **意圖**：防止落子資格不符仍被提交
- **前置條件**：Fixture「已確認一手」。另用獨立訪客重建雙席空盤取得 G2。
- **輸入**：當前玩家 送 {operationId:op(19),gameId:G2,turnNumber:2,columnNumber:4}。
- **觀測通道**：HTTP 狀態、Error 與首讀。
- **預期輸出**：409 STALE_TURN，不回傳命令成功收據。
- **必須不變**：原先已確認棋步、棋盤、手數及棋局結果維持。
- **預期 Red**：在 R 或 G2 的棋局資料中新增此落子。
- **需求依據**：FR-005、US1-5；OpenAPI playMove

#### BE-16 拒絕滿欄（C15）

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /{R}/moves`
- **意圖**：防止落子資格不符仍被提交
- **前置條件**：Fixture「雙席空盤」。依序下 3,3,3,3,3,3。
- **輸入**：當前玩家 送 {operationId:op(20),gameId:G,turnNumber:7,columnNumber:3}。
- **觀測通道**：HTTP 狀態、Error 與首讀。
- **預期輸出**：409 COLUMN_FULL，不回傳命令成功收據。
- **必須不變**：原先已確認棋步、棋盤、手數及棋局結果維持。
- **預期 Red**：第 3 欄出現第 7 手。
- **需求依據**：FR-005、US1-5；OpenAPI playMove

#### BE-17 欄位合法邊界（C16）

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /{R}/moves`
- **意圖**：防止越界欄被視為可落子欄
- **前置條件**：Fixture「雙席空盤」。每欄號重建獨立空盤。
- **輸入**：首手分別送 {operationId:op(21),gameId:G,turnNumber:1,columnNumber:c}，c=0、8、1、7。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：0、8 各 400 INVALID_COLUMN 且無棋步。1、7 各 200，一手落在指定欄第 1 列。
- **必須不變**：拒絕列維持空盤、0 手與 in_progress。
- **預期 Red**：欄 8 取得 200。
- **需求依據**：FR-005、US1-5；OpenAPI playMove

#### BE-18 拒絕終局後落子（C17）

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /{R}/moves`
- **意圖**：防止落子資格不符仍被提交
- **前置條件**：Fixture「已確認六手」。先由先手第 7 手下第 1 欄完成直連四。
- **輸入**：原後手 送 {operationId:op(22),gameId:G,turnNumber:8,columnNumber:2}。
- **觀測通道**：HTTP 狀態、Error 與首讀。
- **預期輸出**：409 GAME_FINISHED，不回傳命令成功收據。
- **必須不變**：原先已確認棋步、棋盤、手數及棋局結果維持。
- **預期 Red**：第一筆終局後多一顆棋或原勝方被改寫。
- **需求依據**：FR-005、US1-5；OpenAPI playMove

#### BE-19 同一手同時重送（C18）

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2／`POST /{R}/moves`
- **意圖**：防止同一落子操作生效兩次
- **前置條件**：Fixture「雙席空盤」。
- **輸入**：先手同時送兩次 {operationId:op(23),gameId:G,turnNumber:1,columnNumber:1}。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：兩份 200、原收據相同，棋步只有第 1 手第 1 欄第 1 列，moveCount=1、下一手 2 且輪後手。
- **必須不變**：棋局及先手識別維持。
- **預期 Red**：存到兩顆棋，或快照下一手變成 3。
- **需求依據**：FR-004、FR-016、SC-003；OpenAPI playMove

#### BE-20 遺失回應後重播原棋步（C72）

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2／`POST /{R}/moves`
- **意圖**：防止重播拿當前最後一手充當原收據
- **前置條件**：Fixture「雙席空盤」。
- **輸入**：先手送 {operationId:op(24),gameId:G,turnNumber:1,columnNumber:1}，保留伺服器提交成功的證據，請求頁不接收回應。後手 {operationId:op(25),gameId:G,turnNumber:2,columnNumber:2} 完成後，先手用原 body 再送。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：重播 200、receipt.move 對應第 1 手欄 1 列 1。room.game 包含兩手，lastMove 是第 2 手欄 2。
- **必須不變**：重播前已存的兩筆棋步與目前回合維持。
- **預期 Red**：重播收據的 move.turnNumber=2。
- **需求依據**：FR-015、FR-016；OpenAPI 總則、playMove

#### BE-21 不同操作競爭同一手（C19）

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /{R}/moves`
- **意圖**：防止同一回合被兩個不同操作提交
- **前置條件**：Fixture「雙席空盤」。
- **輸入**：先手同時送 {operationId:op(26),gameId:G,turnNumber:1,columnNumber:1} 與 {operationId:op(27),gameId:G,turnNumber:1,columnNumber:2}。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：恰一份 200，另一份 409 且錯誤屬輪次失效（WRONG_TURN 或 STALE_TURN）。首讀只有成功收據所指欄位的第 1 手。
- **必須不變**：其他未選欄仍空、棋局 ID 與先手維持。
- **預期 Red**：兩個不同欄位都出現已確認棋步。
- **需求依據**：FR-005、FR-016；OpenAPI playMove、DBML D2

#### BE-22 連四方向（C20、C22、C23）

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /{R}/moves`
- **意圖**：防止橫向或斜向的連四漏判
- **前置條件**：Fixture「雙席空盤」。三列各用獨立新局。
- **輸入**：C20 橫向 1,1,2,2,3,3,4。C22 上升斜向 5,5,5,4,4,6,6,6,3,1,2,1,6。C23 下降斜向 4,4,4,1,6,3,3,3,7,5,3,2,5。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：C20 第 7 手、C22/C23 第 13 手首度回報 connect_four、勝者先手、currentMemberId 與 turnNumber 空，savedGame 保存相同裁定。
- **必須不變**：各列最後一手前的棋步依序保留。
- **預期 Red**：合法連四後仍為 in_progress。
- **需求依據**：FR-006、US1-6；OpenAPI playMove、GameSnapshot

#### BE-23 滿盤且無連四判和局（C24）

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /{R}/moves`
- **意圖**：防止無連四的滿盤沒有裁定
- **前置條件**：Fixture「雙席空盤」。依序落下 41 手：4,7,7,5,1,7,6,1,6,4,4,6,1,5,6,7,7,6,1,7,6,1,1,4,5,5,5,4,2,3,2,5,3,3,3,2,3,4,2,2,3。
- **輸入**：後手送 {operationId:op(28),gameId:G,turnNumber:42,columnNumber:2}。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：200、moveCount=42、棋盤無空格、result=draw、winnerMemberId=null、currentMemberId 與 turnNumber 空，savedGame 保存同裁定。
- **必須不變**：已確認的前 41 手保持原序與欄位。
- **預期 Red**：42 格填滿仍為 in_progress。
- **需求依據**：FR-006、US1-6；OpenAPI playMove、GameSnapshot

#### BE-24 最後一格連四優先（C25）

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /{R}/moves`
- **意圖**：防止滿盤末手形成連四卻被和局規則蓋掉
- **前置條件**：Fixture「雙席空盤」。依序落下 41 手：1,3,3,1,5,5,6,4,4,3,5,4,2,5,1,6,4,1,1,1,4,7,2,6,3,7,3,2,6,5,6,6,3,2,5,7,7,7,7,2,4。
- **輸入**：後手送 {operationId:op(28),gameId:G,turnNumber:42,columnNumber:2}。
- **觀測通道**：HTTP 狀態、CommandResponse 及 Store 首讀。
- **預期輸出**：200、moveCount=42、棋盤無空格、result=connect_four、winnerMemberId=後手、currentMemberId 與 turnNumber 空，savedGame 保存同裁定。
- **必須不變**：已確認的前 41 手保持原序與欄位。
- **預期 Red**：最後一手有連四卻回 draw。
- **需求依據**：FR-006、US1-6；OpenAPI playMove、GameSnapshot

#### BE-25 房外身分不能執行受保護命令（C31）

- **類型**：TDD Slice
- **介面／seam**：B1–B3／`POST /{R}/ready`、`POST /{R}/moves`、`POST /{R}/leave`、`POST /{R}/sync`
- **意圖**：防止房外取得有效席位的操作權
- **前置條件**：Fixture「小明小華雙席」。用於 ready／leave／sync。moves 另用雙席空盤。四列使用不同房。
- **輸入**：C 送 ready {operationId:op(29)}、moves {operationId:op(30),gameId:G,turnNumber:1,columnNumber:1}、leave {operationId:op(31)}、sync 無 body。
- **觀測通道**：HTTP 狀態、Error 與首讀。
- **預期輸出**：每個端點獨立回 403 ROOM_FORBIDDEN，無快照、棋步或成員欄位。
- **必須不變**：成員、棋步、準備與結果維持原值。
- **預期 Red**：任一端點以 C 回成功快照。
- **需求依據**：FR-011、FR-016；OpenAPI 各受保護端點

#### BE-26 舊席位無法同步補位後的房（C78）

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /{R}/sync`
- **意圖**：防止原席已釋出卻仍可取回房內快照
- **前置條件**：Fixture「小明小華雙席」。B 已以 {operationId:op(10)} 離開，C 以 {operationId:op(11),code:K,nickname:"小美"} 補入。
- **輸入**：B 送 sync，無 body。
- **觀測通道**：HTTP 狀態、Error 與首讀。
- **預期輸出**：403 ROOM_FORBIDDEN，無房內快照。
- **必須不變**：A/C 席位與準備不變。
- **預期 Red**：B 得到 A/C 的成員快照。
- **需求依據**：FR-007、FR-011、FR-016；OpenAPI syncRoom

#### AJ-01 雙頁七手直連四（C11、C21）

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、等候、棋盤
- **意圖**：防止兩個訪客無法完成同一局七手直連四
- **前置條件**：環境「瀏覽器」，小明與小華均在首頁。
- **輸入**：
  1. 小明選「線上雙人」，輸入「小明」，點「建立房間」。
  2. 小華選「線上雙人」，輸入「小華」及畫面房碼 K，點「加入房間」。
  3. 雙方各按「準備」。
  4. 由實際先手開始，兩頁依序點欄 1,2,1,2,1,2,1。每一手待雙方看見確認後再點下一手。
- **觀測通道**：兩個原分頁的房間、席位、棋盤、回合、提示及對應 HTTP 回應。房外步驟另觀測第三頁及其回應。
- **預期輸出**：
  1. 小明看到房碼和自己的席位，顯示「等待朋友加入」。
  2. 兩頁顯示同房，同見小明與小華，且各自為不同席。
  3. 兩頁只見同一空盤、同先手，由先手頁可落子。
  4. 前六手逐次顯示同盤、同手數與同一當前玩家，只有當前玩家能落子。第 7 手後，第 1 欄底部 4 格同為先手席色，兩頁同顯先手獲勝，手數 7，所有欄停用。
- **必須不變**：建房後的房間與雙方取得的席位維持到終局。
- **預期 Red**：第 7 手後仍能落子，兩頁未顯示同一勝方。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、US1-1、US1-3、US1-4、US1-6、SC-001；UI §3–5

#### FE-01 入房拒絕原因可辨識（C03、C04、C10）

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人加入表單
- **意圖**：防止入房遭拒後畫面無法辨別原因
- **前置條件**：環境「瀏覽器」。各列先透過已驗 B1/B3 建出等候滿房、最後一人離開的房，另選隔離庫未配發的 NO4ROOM。
- **輸入**：各列小美填「小美」及該列房碼，點「加入房間」。
- **觀測通道**：入房表單、表單下方提示、join 回應。
- **預期輸出**：滿房列顯示「房間已滿」。不存在與失效列各顯示「找不到房間，或房碼已失效」。
- **必須不變**：小美頁停留入房表單，原房資料不出現在小美頁。
- **預期 Red**：滿房列顯示無效房碼。
- **需求依據**：FR-002、FR-007、US1-2；UI §4–5

#### FE-02 舊回應交付後保留新版棋盤（C26、C77）

- **類型**：TDD Slice
- **介面／seam**：F2、B2、B3／原生棋盤同步與回應交付
- **意圖**：防止晚到狀態覆蓋較新的當前房盤面
- **前置條件**：Fixture「瀏覽器雙席棋局」。A 先手下欄 1，B 是當前玩家；雙席保持未達 5 秒。另備一場 D 房回應，盤面、手數及回合異於 R。
- **輸入**：同房列先截留 A 成功 sync 的低 revision 回應，讓 B 先完成同步並點欄 2。讓 A 先收到 R 新版並呈現，再交付截留回應（UI 示例版本 9 先於 8，真服務用實際相對版本）。異房列在同一公開回應交付邊界送達異房有效快照，revision 高於 R 的已顯版本。
- **觀測通道**：記錄交付的房間 ID、版本、先後與畫面。檢查較新版首次顯示後、下一次有效同步前的畫面。
- **預期輸出**：兩列各自保持 R 兩手盤面、手數 2、輪 A，A 空欄可用，房間及兩席仍為 R。
- **必須不變**：已顯 R 的新版盤面、手數、回合及可用欄維持。
- **預期 Red**：交付舊回應後，畫面一度退到一手，下一次同步才恢復。
- **需求依據**：FR-004、US1-4；UI §3.4、§5，OpenAPI 總則

#### FE-03 同機雙人繼續輪替（C28）

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單至同機雙人
- **意圖**：防止線上模式加入後破壞同機雙人輪替
- **前置條件**：環境「瀏覽器」，首頁模式選單。
- **輸入**：點「同機雙人」，紅棋與黃棋先後按第 1 欄及第 2 欄。
- **觀測通道**：原生同機棋盤與回合。
- **預期輸出**：第 1 欄底列紅、第 2 欄底列黃，控制權回到紅方。
- **必須不變**：紅棋在黃方落子後仍留在第 1 欄。
- **預期 Red**：紅方落子後黃方不能下。
- **需求依據**：FR-017、US1-8；UI §3.3 O5、§4

#### FE-04 人機仍完成電腦回合（C29）

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單至人機對戰
- **意圖**：防止人機入口失去電腦回合
- **前置條件**：環境「瀏覽器」，首頁模式選單。
- **輸入**：點「人機對戰」，由玩家在可操作時點第 1 欄。
- **觀測通道**：玩家／電腦席名、欄按鈕與確認棋盤。
- **預期輸出**：玩家一手後，電腦走棋期間欄按鈕全停用，電腦新增一顆合法棋後交還玩家。
- **必須不變**：玩家原落點保留。
- **預期 Red**：電腦回合仍允許玩家再下。
- **需求依據**：FR-017、US1-8；UI §3.3 O5、§4

#### FE-05 棋盤配色與鍵盤選欄（C30）

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤、欄按鈕
- **意圖**：防止線上棋盤失去可識別且可操作的紅黃欄位
- **前置條件**：Fixture「瀏覽器雙席棋局」。先手點第 1 欄、後手點第 2 欄，輪回先手。
- **輸入**：先手用 Tab 移到第 3 欄，鍵盤確認落子。
- **觀測通道**：可見座位文字、計算樣式、焦點位置與確認棋盤。
- **預期輸出**：背景 #0B1630、棋盤 #15294B，紅棋 #F76472、黃棋 #FFD15C，字體依 system-ui, -apple-system, BlinkMacSystemFont, sans-serif 堆疊。欄可聚焦，第 3 欄底列獲確認，席位有文字名稱。
- **必須不變**：原本兩顆棋不移動、雙方席色維持。
- **預期 Red**：焦點無法到達第 3 欄，鍵盤確認後手數仍為 2。
- **需求依據**：FR-018、FR-004、US1-8；UI §2、§3.3 O2

#### NV-01 真雙頁落子同步每次最多 2 秒（C27）

- **類型**：NFR 驗證
- **介面／seam**：F2、B2、B3／真雙頁落子、回應與同步呈現
- **意圖**：防止對手超過 2 秒才看到確認的棋步和新回合。
- **前置條件**：環境「瀏覽器」。無附加網路延遲，兩個獨立前景頁面均連線，每輪重建「瀏覽器雙席棋局」。
- **量測步驟**：4 局各下前三手，欄序 1,2,1。每手由同一單調時間基準標記請求者收到成功確認的時點，記錄對手首次呈現該手新棋格與相符新回合的時點。已在確認時呈現則延遲記為 0。每手取得結果才開始下一手。
- **觀測通道**：落子請求成功回應、對手可見棋盤與回合、12 筆延遲。
- **通過門檻**：12 筆皆有配對結果，每筆延遲 ≤ 2.000 秒。
- **執行時機**：AJ-01 與 FE-02 完成後，在 US1 整合驗收時執行。
- **需求依據**：NFR-001、SC-002；研究 §2、UI §4

### US2 離線後在期限內續局

#### DB-05 到期同步只讀逾時勝（C40）

- **類型**：TDD Slice
- **介面／seam**：D1–D3／OnlineRoomStore.sync
- **意圖**：防止首個目標操作留下錯誤的資格或裁定結果
- **前置條件**：環境「資料庫、時間」，Fixture「Store 空盤」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 以 addMove(G,1,1) 存首手。A 最後在線為 T0，B 最後在線為 T0+29 秒。需調整 B 時，以原 hB、該時點的固定 Clock 專做一次 sync，採 members 讀回時間。全程連獨立資料庫，HTTP context、排程及其他同步停止。
- **輸入**：時鐘前進到 T0+30、30.000001 各自獨立試驗 秒，sync(R,hA,固定 Clock)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：同步回傳已終局且保留原身分可讀資訊，已存 timeout、勝方 b，A 不續期。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：A 的最後在線被寫成目標時刻。
- **需求依據**：FR-010、FR-016、US2-4；OpenAPI syncRoom

#### DB-06 到期者同步時對手仍可返回（C47）

- **類型**：TDD Slice
- **介面／seam**：D1–D3／OnlineRoomStore.sync
- **意圖**：防止首個目標操作未留下應有的裁定或資格結果
- **前置條件**：環境「資料庫、時間」，Fixture「Store 空盤」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 以 addMove(G,1,1) 存首手。A 最後在線為 T0，B 最後在線為 T0+10 秒。需調整 B 時，以原 hB、該時點的固定 Clock 專做一次 sync，採 members 讀回時間。全程連獨立資料庫，HTTP context、排程及其他同步停止。
- **輸入**：時鐘前進到 T0+30 秒，sync(R,hA,固定 Clock)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：同步仍等待，A 到期、B 暫離。保存結果 in_progress、勝方空，A 未續期。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：首讀錯判 timeout、b 勝。
- **需求依據**：FR-010、US2-4；OpenAPI syncRoom

#### DB-07 仍有期限的原席回來並獲勝（C51）

- **類型**：TDD Slice
- **介面／seam**：D1–D3／OnlineRoomStore.sync
- **意圖**：防止首個目標操作未留下應有的裁定或資格結果
- **前置條件**：環境「資料庫、時間」，Fixture「Store 空盤」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 以 addMove(G,1,1) 存首手。A 最後在線為 T0，B 最後在線為 T0+10 秒。需調整 B 時，以原 hB、該時點的固定 Clock 專做一次 sync，先用 members 確認第一次 sync 將 B 的最後在線寫為 T0+10 秒、A 仍為 T0，並確認棋局仍進行中。全程連獨立資料庫，HTTP context、排程及其他同步停止。
- **輸入**：時鐘前進到 T0+30 秒，sync(R,hB,固定 Clock)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：B 原席確認在線為 T0+30 秒，保存 timeout、勝方 b。
- **必須不變**：A 的最後在線及兩席原 ID、已確認棋步維持。
- **預期 Red**：B 已返回卻只讀到 paused 或 in_progress。
- **需求依據**：FR-010、US2-4；OpenAPI syncRoom

#### DB-08 雙方同時到期的首個同步（C52）

- **類型**：TDD Slice
- **介面／seam**：D1–D3／OnlineRoomStore.sync
- **意圖**：防止首個目標操作未留下應有的裁定或資格結果
- **前置條件**：環境「資料庫、時間」，Fixture「Store 空盤」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 以 addMove(G,1,1) 存首手。A 最後在線為 T0，B 最後在線為 T0+0 秒。需調整 B 時，以原 hB、該時點的固定 Clock 專做一次 sync，採 members 讀回時間。全程連獨立資料庫，HTTP context、排程及其他同步停止。
- **輸入**：時鐘前進到 T0+30 秒，sync(R,hA（A 列）／hB（B 列）,固定 Clock)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：兩列各自可讀原身分，均已保存 void、勝方空。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：任一原席 sync 後復活並判自己勝。
- **需求依據**：FR-010、FR-016、US2-4；OpenAPI syncRoom

#### DB-09 已到期的當前玩家落子（C41）

- **類型**：TDD Slice
- **介面／seam**：D1–D3／OnlineRoomStore.play
- **意圖**：防止首個目標操作未留下應有的裁定或資格結果
- **前置條件**：環境「資料庫、時間」，Fixture「Store 空盤」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 以 addMove(G,1,1) 存首手。A 最後在線為 T0，B 最後在線為 T0+29 秒。需調整 B 時，以原 hB、該時點的固定 Clock 專做一次 sync，採 members 讀回時間。全程連獨立資料庫，HTTP context、排程及其他同步停止。
- **輸入**：時鐘前進到 T0+30 秒，play(R,hA,op(45),原請求摘要,G,2,2,固定 Instant)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：拒絕 A 落子，首讀已提交 timeout、b 勝。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：落子被拒，但首讀仍為 in_progress。
- **需求依據**：FR-005、FR-010、FR-016；OpenAPI 總則、playMove

#### DB-10 在線當前玩家在對手到期時落子（C42）

- **類型**：TDD Slice
- **介面／seam**：D1–D3／OnlineRoomStore.play
- **意圖**：防止首個目標操作未留下應有的裁定或資格結果
- **前置條件**：環境「資料庫、時間」，Fixture「Store 空盤」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 以 addMove(G,1,1) 存首手。A 最後在線為 T0，B 最後在線為 T0+29 秒。需調整 B 時，以原 hB、該時點的固定 Clock 專做一次 sync，採 members 讀回時間。全程連獨立資料庫，HTTP context、排程及其他同步停止。
- **輸入**：時鐘前進到 T0+30 秒，play(R,hB,op(46),原請求摘要,G,2,2,固定 Instant)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：拒絕 B 輸入的第 2 手，首讀已提交 timeout、b 勝。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：回應拒絕，但首讀仍為 in_progress 或多了一手。
- **需求依據**：FR-005、FR-010、FR-016；OpenAPI 總則、playMove

#### DB-11 仍可返回的當前玩家不能用落子回房（C48）

- **類型**：TDD Slice
- **介面／seam**：D1–D3／OnlineRoomStore.play
- **意圖**：防止首個目標操作未留下應有的裁定或資格結果
- **前置條件**：環境「資料庫、時間」，Fixture「Store 空盤」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 以 addMove(G,1,1) 存首手。A 最後在線為 T0，B 最後在線為 T0+10 秒。需調整 B 時，以原 hB、該時點的固定 Clock 專做一次 sync，採 members 讀回時間。全程連獨立資料庫，HTTP context、排程及其他同步停止。
- **輸入**：時鐘前進到 T0+30 秒，play(R,hB,op(47),原請求摘要,G,2,2,固定 Instant)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：拒絕落子，持續等待，首讀 in_progress、勝方空。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：B 的最後在線被推到 T0+30 秒並取得 timeout 勝。
- **需求依據**：FR-005、FR-009、FR-010；OpenAPI playMove

#### DB-12 雙方均到期時拒絕落子並保存作廢（C53）

- **類型**：TDD Slice
- **介面／seam**：D1–D3／OnlineRoomStore.play
- **意圖**：防止首個目標操作未留下應有的裁定或資格結果
- **前置條件**：環境「資料庫、時間」，Fixture「Store 空盤」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 以 addMove(G,1,1) 存首手。A 最後在線為 T0，B 最後在線為 T0+0 秒。需調整 B 時，以原 hB、該時點的固定 Clock 專做一次 sync，採 members 讀回時間。全程連獨立資料庫，HTTP context、排程及其他同步停止。
- **輸入**：時鐘前進到 T0+30 秒，play(R,hA,op(48),原請求摘要,G,2,2,固定 Instant)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：拒絕原輪次 A，已提交 void、勝方空。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：拒絕後首讀仍為 in_progress。
- **需求依據**：FR-005、FR-010、FR-016；OpenAPI 總則、playMove

#### DB-13 到期席不能離房改裁定（C43）

- **類型**：TDD Slice
- **介面／seam**：D1–D3／OnlineRoomStore.leave
- **意圖**：防止首個目標操作未留下應有的裁定或資格結果
- **前置條件**：環境「資料庫、時間」，Fixture「Store 空盤」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 以 addMove(G,1,1) 存首手。A 最後在線為 T0，B 最後在線為 T0+29 秒。需調整 B 時，以原 hB、該時點的固定 Clock 專做一次 sync，採 members 讀回時間。全程連獨立資料庫，HTTP context、排程及其他同步停止。
- **輸入**：時鐘前進到 T0+30 秒，leave(R,hA,op(49),原請求摘要,固定 Clock)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：拒絕 A 離房，首讀有 A/B 且已保存 timeout、b 勝。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。 原兩個有效席維持。
- **預期 Red**：拒絕後 A 從有效成員消失。
- **需求依據**：FR-008、FR-010、FR-016；OpenAPI leaveRoom

#### DB-14 在線勝方離開維持逾時結果（C44）

- **類型**：TDD Slice
- **介面／seam**：D1–D3／OnlineRoomStore.leave
- **意圖**：防止首個目標操作未留下應有的裁定或資格結果
- **前置條件**：環境「資料庫、時間」，Fixture「Store 空盤」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 以 addMove(G,1,1) 存首手。A 最後在線為 T0，B 最後在線為 T0+29 秒。需調整 B 時，以原 hB、該時點的固定 Clock 專做一次 sync，採 members 讀回時間。全程連獨立資料庫，HTTP context、排程及其他同步停止。
- **輸入**：時鐘前進到 T0+30 秒，leave(R,hB,op(50),原請求摘要,固定 Clock)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：接受 B 離房，首讀只剩 A，結果 timeout、b 勝。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：B 離房後存 resignation、a 勝。
- **需求依據**：FR-008、FR-010、FR-016；OpenAPI leaveRoom

#### DB-15 對手仍可返回時有效席離開判認輸（C49）

- **類型**：TDD Slice
- **介面／seam**：D1–D3／OnlineRoomStore.leave
- **意圖**：防止首個目標操作未留下應有的裁定或資格結果
- **前置條件**：環境「資料庫、時間」，Fixture「Store 空盤」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 以 addMove(G,1,1) 存首手。A 最後在線為 T0，B 最後在線為 T0+10 秒。需調整 B 時，以原 hB、該時點的固定 Clock 專做一次 sync，採 members 讀回時間。全程連獨立資料庫，HTTP context、排程及其他同步停止。
- **輸入**：時鐘前進到 T0+30 秒，leave(R,hB,op(51),原請求摘要,固定 Clock)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：接受仍有資格的 B 離房，先前等待的棋局保存 resignation、a 勝。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：離開被當成 B 返回，讀到 timeout、b 勝。
- **需求依據**：FR-008、FR-010；OpenAPI leaveRoom

#### DB-16 雙方到期時拒絕離房並保存作廢（C54）

- **類型**：TDD Slice
- **介面／seam**：D1–D3／OnlineRoomStore.leave
- **意圖**：防止首個目標操作未留下應有的裁定或資格結果
- **前置條件**：環境「資料庫、時間」，Fixture「Store 空盤」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 以 addMove(G,1,1) 存首手。A 最後在線為 T0，B 最後在線為 T0+0 秒。需調整 B 時，以原 hB、該時點的固定 Clock 專做一次 sync，採 members 讀回時間。全程連獨立資料庫，HTTP context、排程及其他同步停止。
- **輸入**：時鐘前進到 T0+30 秒，leave(R,hA,op(52),原請求摘要,固定 Clock)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：拒絕 A 離開；兩席仍保留，首讀 void、勝方空。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：拒絕後首讀仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016；OpenAPI 總則、leaveRoom

#### DB-17 已保存逾時裁定的重覆同步（C59）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止原到期者重覆同步改寫保存結果
- **前置條件**：依 C40 與 C52 各建立一列已提交的終局，保留相同 Store 資料庫及原 a、b。
- **輸入**：到 T0+31 秒及 T0+32 秒，均由 A 以 hA 呼叫 sync(R,hA,固定 Clock)，每次先首讀再前進。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：原席仍可讀，不續期。原 timeout 列保留 b，void 列保持勝方空。
- **必須不變**：棋步、Game ID、結果、勝者與兩席原最後在線維持。
- **預期 Red**：第二次 sync 後結果由 void 改為 timeout。
- **需求依據**：FR-010、FR-016、US2-4；OpenAPI syncRoom

#### DB-18 單次評估保存逾時勝（C56）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止評估只回傳計算結果而漏存逾時裁定
- **前置條件**：Fixture「Store 空盤」，B 為先手。addMove(G,1,1)，A.lastSeenAt=T0，B 在 T0+29 秒用 hB 同步。首讀確認尚未裁定。獨立資料庫未啟動 HTTP 或排程。
- **輸入**：T0+30 秒只執行一次 assessRooms(固定 Clock)。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：首讀結果 timeout、勝方 b。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：只觀察到原 in_progress。
- **需求依據**：FR-010、FR-015、US2-4；plan B3 定時評估、DBML D2/D3

#### DB-19 單次評估處理仍可返回與雙席到期（C57）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止仍可返回的席與已到期席被等同處理
- **前置條件**：Fixture「Store 空盤」，A 先手，第 1 手第 1 欄。A.lastSeenAt=T0，B 在 T0+10 秒用 hB 同步。各列獨立資料庫，HTTP context、排程及其餘請求全停。
- **輸入**：一列 T0+30 秒，只呼叫一次 assessRooms(固定 Clock)。另一列至 T0+40 秒只呼叫一次，立即首讀後再同時刻重跑。
- **觀測通道**：目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：30 秒列保存 in_progress、勝方空。40 秒列首讀已保存 void、勝方空，重跑仍相同。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：在 30 秒列提前保存 void，或在 40 秒列仍保存 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4；plan B3、DBML D2/D3

#### BE-27 到期同步只讀逾時勝（C40）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/sync`；D2、D3 首讀
- **意圖**：防止到期命令回應與期限下可讀結果不符
- **前置條件**：Fixture「已確認一手」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 A 的最後同步 T0，B 最後同步 T0+29 秒。若 B 的確認時間晚於 T0，由 B 在該時點用原 Bearer 提前完成一次 sync。停送雙頁及其他請求。
- **輸入**：到 T0+30、30.000001 各自獨立試驗 秒，A 送 sync，無 body。
- **觀測通道**：HTTP 回應與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 交易歸因對應 DB-05，HTTP 排程限制見風險。
- **預期輸出**：200，room status=finished、youMemberId=a、canAct=false、presence=expired，game.result=timeout、winnerMemberId=b。首讀裁定相同。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：A 的最後在線被寫成目標時刻。
- **需求依據**：FR-010、FR-016、US2-4；OpenAPI syncRoom

#### BE-28 到期者同步時對手仍可返回（C47）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/sync`；D2、D3 首讀
- **意圖**：防止到期命令回應與期限下可讀結果不符
- **前置條件**：Fixture「已確認一手」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 A 的最後同步 T0，B 最後同步 T0+10 秒。若 last 大於 0，由 B 在該時點用原 Bearer 提前完成一次 sync。停送雙頁及其他請求。
- **輸入**：到 T0+30 秒，A 送 sync，無 body。
- **觀測通道**：HTTP 回應與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 交易歸因對應 DB-06，HTTP 排程限制見風險。
- **預期輸出**：200，paused、youMemberId=a、canAct=false，A expired、B away，首讀 in_progress、勝方空。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：首讀錯判 timeout、b 勝。
- **需求依據**：FR-010、US2-4；OpenAPI syncRoom

#### BE-29 仍有期限的原席回來並獲勝（C51）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/sync`；D2、D3 首讀
- **意圖**：防止到期命令回應與期限下可讀結果不符
- **前置條件**：Fixture「已確認一手」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 A 的最後同步 T0，B 最後同步 T0+10 秒。若 last 大於 0，由 B 在該時點用原 Bearer 提前完成一次 sync。停送雙頁及其他請求。
- **輸入**：到 T0+30 秒，B 送 sync，無 body。
- **觀測通道**：HTTP 回應與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 交易歸因對應 DB-07，HTTP 排程限制見風險。
- **預期輸出**：200，finished、youMemberId=b、B online、game.result=timeout、winnerMemberId=b。首讀 B 時間更新且裁定相同。
- **必須不變**：A 的最後在線及兩席原 ID、已確認棋步維持。
- **預期 Red**：B 已返回卻只讀到 paused 或 in_progress。
- **需求依據**：FR-010、US2-4；OpenAPI syncRoom

#### BE-30 雙方同時到期的首個同步（C52）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/sync`；D2、D3 首讀
- **意圖**：防止到期命令回應與期限下可讀結果不符
- **前置條件**：Fixture「已確認一手」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 A 的最後同步 T0，B 最後同步 T0+0 秒。若 last 大於 0，由 B 在該時點用原 Bearer 提前完成一次 sync。停送雙頁及其他請求。
- **輸入**：到 T0+30 秒，A、B 各在自己的獨立房送 sync，無 body。
- **觀測通道**：HTTP 回應與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 交易歸因對應 DB-08，HTTP 排程限制見風險。
- **預期輸出**：各列 200，finished、canAct=false、game.result=void、winnerMemberId=null，首讀裁定一致。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：任一原席 sync 後復活並判自己勝。
- **需求依據**：FR-010、FR-016、US2-4；OpenAPI syncRoom

#### BE-31 已到期的當前玩家落子（C41）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /{R}/moves`；D2、D3 首讀
- **意圖**：防止到期命令回應與期限下可讀結果不符
- **前置條件**：Fixture「已確認一手」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 A 的最後同步 T0，B 最後同步 T0+29 秒。若 last 大於 0，由 B 在該時點用原 Bearer 提前完成一次 sync。停送雙頁及其他請求。
- **輸入**：到 T0+30 秒，A 送 moves {operationId:op(45),gameId:G,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 回應與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 交易歸因對應 DB-09，HTTP 排程限制見風險。
- **預期輸出**：403 RECONNECT_EXPIRED，無成功收據，首讀 timeout、b 勝。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：落子被拒，但首讀仍為 in_progress。
- **需求依據**：FR-005、FR-010、FR-016；OpenAPI 總則、playMove

#### BE-32 在線當前玩家在對手到期時落子（C42）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /{R}/moves`；D2、D3 首讀
- **意圖**：防止到期命令回應與期限下可讀結果不符
- **前置條件**：Fixture「已確認一手」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 A 的最後同步 T0，B 最後同步 T0+29 秒。若 last 大於 0，由 B 在該時點用原 Bearer 提前完成一次 sync。停送雙頁及其他請求。
- **輸入**：到 T0+30 秒，B 送 moves {operationId:op(46),gameId:G,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 回應與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 交易歸因對應 DB-10，HTTP 排程限制見風險。
- **預期輸出**：409 GAME_FINISHED，首讀 timeout、b 勝。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：回應拒絕，但首讀仍為 in_progress 或多了一手。
- **需求依據**：FR-005、FR-010、FR-016；OpenAPI 總則、playMove

#### BE-33 仍可返回的當前玩家不能用落子回房（C48）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /{R}/moves`；D2、D3 首讀
- **意圖**：防止到期命令回應與期限下可讀結果不符
- **前置條件**：Fixture「已確認一手」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 A 的最後同步 T0，B 最後同步 T0+10 秒。若 last 大於 0，由 B 在該時點用原 Bearer 提前完成一次 sync。停送雙頁及其他請求。
- **輸入**：到 T0+30 秒，B 送 moves {operationId:op(47),gameId:G,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 回應與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 交易歸因對應 DB-11，HTTP 排程限制見風險。
- **預期輸出**：409 GAME_PAUSED，首讀 in_progress、勝方空。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：B 的最後在線被推到 T0+30 秒並取得 timeout 勝。
- **需求依據**：FR-005、FR-009、FR-010；OpenAPI playMove

#### BE-34 雙方均到期時拒絕落子並保存作廢（C53）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /{R}/moves`；D2、D3 首讀
- **意圖**：防止到期命令回應與期限下可讀結果不符
- **前置條件**：Fixture「已確認一手」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 A 的最後同步 T0，B 最後同步 T0+0 秒。若 last 大於 0，由 B 在該時點用原 Bearer 提前完成一次 sync。停送雙頁及其他請求。
- **輸入**：到 T0+30 秒，A 送 moves {operationId:op(48),gameId:G,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 回應與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 交易歸因對應 DB-12，HTTP 排程限制見風險。
- **預期輸出**：403 RECONNECT_EXPIRED，首讀 void、勝方空。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：拒絕後首讀仍為 in_progress。
- **需求依據**：FR-005、FR-010、FR-016；OpenAPI 總則、playMove

#### BE-35 到期席不能離房改裁定（C43）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/leave`；D2、D3 首讀
- **意圖**：防止到期命令回應與期限下可讀結果不符
- **前置條件**：Fixture「已確認一手」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 A 的最後同步 T0，B 最後同步 T0+29 秒。若 last 大於 0，由 B 在該時點用原 Bearer 提前完成一次 sync。停送雙頁及其他請求。
- **輸入**：到 T0+30 秒，A 送 leave {operationId:op(49)}。
- **觀測通道**：HTTP 回應與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 交易歸因對應 DB-13，HTTP 排程限制見風險。
- **預期輸出**：403 RECONNECT_EXPIRED，首讀有 A/B 且結果 timeout、b 勝。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。 原兩個有效席維持。
- **預期 Red**：拒絕後 A 從有效成員消失。
- **需求依據**：FR-008、FR-010、FR-016；OpenAPI leaveRoom

#### BE-36 在線勝方離開維持逾時結果（C44）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/leave`；D2、D3 首讀
- **意圖**：防止到期命令回應與期限下可讀結果不符
- **前置條件**：Fixture「已確認一手」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 A 的最後同步 T0，B 最後同步 T0+29 秒。若 last 大於 0，由 B 在該時點用原 Bearer 提前完成一次 sync。停送雙頁及其他請求。
- **輸入**：到 T0+30 秒，B 送 leave {operationId:op(50)}。
- **觀測通道**：HTTP 回應與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 交易歸因對應 DB-14，HTTP 排程限制見風險。
- **預期輸出**：200、room=null、leave 收據屬 B，首讀只剩 A，timeout、b 勝。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：B 離房後存 resignation、a 勝。
- **需求依據**：FR-008、FR-010、FR-016；OpenAPI leaveRoom

#### BE-37 對手仍可返回時有效席離開判認輸（C49）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/leave`；D2、D3 首讀
- **意圖**：防止到期命令回應與期限下可讀結果不符
- **前置條件**：Fixture「已確認一手」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 A 的最後同步 T0，B 最後同步 T0+10 秒。若 last 大於 0，由 B 在該時點用原 Bearer 提前完成一次 sync。停送雙頁及其他請求。
- **輸入**：到 T0+30 秒，B 送 leave {operationId:op(51)}。
- **觀測通道**：HTTP 回應與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 交易歸因對應 DB-15，HTTP 排程限制見風險。
- **預期輸出**：200、room=null、leave 收據屬 B，首讀只剩 A，resignation、a 勝。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：離開被當成 B 返回，讀到 timeout、b 勝。
- **需求依據**：FR-008、FR-010；OpenAPI leaveRoom

#### BE-38 雙方到期時拒絕離房並保存作廢（C54）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/leave`；D2、D3 首讀
- **意圖**：防止到期命令回應與期限下可讀結果不符
- **前置條件**：Fixture「已確認一手」。於 T0 建局、存第 1 手第 1 欄。若目標落子由 A 發起，令 B 為先手。若由 B 發起，令 A 為先手。 A 的最後同步 T0，B 最後同步 T0+0 秒。若 last 大於 0，由 B 在該時點用原 Bearer 提前完成一次 sync。停送雙頁及其他請求。
- **輸入**：到 T0+30 秒，A 送 leave {operationId:op(52)}。
- **觀測通道**：HTTP 回應與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 交易歸因對應 DB-16，HTTP 排程限制見風險。
- **預期輸出**：403 RECONNECT_EXPIRED，兩席仍保留，首讀 void、勝方空。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：拒絕後首讀仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016；OpenAPI 總則、leaveRoom

#### BE-39 重覆同步保留既定終局（C59）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/sync`
- **意圖**：防止到期的原 Bearer 重覆同步續期
- **前置條件**：Fixture「已確認一手」依 BE-27／BE-30 分別保存 timeout 與 void。
- **輸入**：A 於 T0+31、T0+32 秒各送 sync，無 body；每次先首讀才繼續。
- **觀測通道**：HTTP 快照與 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：各 200、canAct=false、A expired，原終局原勝方相同。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：第二份回應由 expired 改為 online。
- **需求依據**：FR-010、FR-016、US2-4；OpenAPI syncRoom

#### BE-40 對局離開及重送保存認輸（C32）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/leave`
- **意圖**：防止發生認輸後仍可另行改寫裁定
- **前置條件**：Fixture「已確認一手」，兩席皆在 5 秒內。
- **輸入**：A 送兩次 leave {operationId:op(53)}，首讀完成後 B 同步。
- **觀測通道**：兩份 HTTP 回應，目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。 最後取 B sync。
- **預期輸出**：兩次 200、room=null、原收據相同。首讀已存 resignation、b 勝、A 退出，B 看到同一終局。
- **必須不變**：原棋步與 B 的最後在線在 leave 首讀前保持。
- **預期 Red**：兩次收據的原勝者不同，或首讀沒有 resignation。
- **需求依據**：FR-008、FR-016、US2-1；OpenAPI leaveRoom

#### BE-41 暫離但未到期者仍能認輸（C33）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/leave`
- **意圖**：防止仍在期限內的暫離原席不能確認離開
- **前置條件**：Fixture「已確認一手」，A T0 同步後暫離，B 在 T0+5 秒原席同步，回報 paused。
- **輸入**：T0+5 秒 A 用原 Bearer 送 leave {operationId:op(54)}。
- **觀測通道**：HTTP 回應及 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：200、room=null、保存 resignation、b 勝，只餘 B 有效席。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。
- **預期 Red**：A 收到拒絕且棋局仍進行中。
- **需求依據**：FR-008、FR-010、US2-1；OpenAPI leaveRoom

#### BE-42 第七手先提交，離開維持連四（C34、C60）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/leave`、B2／`POST /{R}/moves`
- **意圖**：防止終局後離開將連四改成認輸
- **前置條件**：Fixture「已確認六手」，A 為可獲勝的先手，雙席在線。
- **輸入**：A 送 moves {operationId:op(55),gameId:G,turnNumber:7,columnNumber:1}。等 200 與首讀確認 connect_four 後，A 送 leave {operationId:op(56)}，完成後同身分重送。
- **觀測通道**：每次回應，目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：連四先提交，勝者 a。離房及重送 200、room=null、原收據相同，a 離席，終局仍 connect_four。
- **必須不變**：七手序列、勝方 a 及 G 保持。
- **預期 Red**：離開 A 之後改判 b 勝、resignation。
- **需求依據**：FR-006、FR-008、FR-016；OpenAPI playMove/leaveRoom

#### BE-43 離開先提交，第七手不能翻案（C61）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/leave`、B2／`POST /{R}/moves`
- **意圖**：防止較晚送達的獲勝手覆蓋已提交認輸
- **前置條件**：Fixture「已確認六手」，A 為當前玩家，雙席在線。
- **輸入**：截留 A 的 moves {operationId:op(57),gameId:G,turnNumber:7,columnNumber:1}。先交付 A 的 leave {operationId:op(58)}，待 200 及首讀 resignation 才交付該落子。
- **觀測通道**：leave、moves 回應及 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：leave 已確認 resignation、b 勝。落子因 A 失去房內資格被拒絕（403 ROOM_FORBIDDEN），首讀保留 b 勝。
- **必須不變**：6 手棋步、棋局 ID 及已提交認輸結果維持。
- **預期 Red**：遲到落子使棋步變 7 並改判 a 勝。
- **需求依據**：FR-005、FR-008、FR-016；OpenAPI playMove/leaveRoom

#### BE-44 未達 5 秒仍可下（C35）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /{R}/moves`
- **意圖**：防止暫離判定在該時間邊界的行棋結果錯誤
- **前置條件**：Fixture「已確認一手」。A 為先手，A 最後在線 T0，B 在 T0+4 秒原席 sync。停其他連線操作。
- **輸入**：T0+4.999999 秒，B 送 moves {operationId:op(59),gameId:G,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 回應及 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：200，確認第 2 手欄 2 底列，轉交對手；members 時間均不變。
- **必須不變**：第 1 手棋步、結果及兩席最後在線維持。
- **預期 Red**：尚未達 5 秒即回 GAME_PAUSED。
- **需求依據**：FR-005、FR-009、FR-010、US2-2；OpenAPI playMove、DBML D3

#### BE-45 恰到與剛過 5 秒時鎖盤（C36）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /{R}/moves`
- **意圖**：防止暫離判定在該時間邊界的行棋結果錯誤
- **前置條件**：Fixture「已確認一手」。A 為先手，A 最後在線 T0，B 在 T0+4 秒原席 sync。停其他連線操作。
- **輸入**：T0+5.000000、5.000001 各自獨立列 秒，B 送 moves {operationId:op(59),gameId:G,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 回應及 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：各 409 GAME_PAUSED，無新棋步，原盤保持。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。 原結果 in_progress 維持。
- **預期 Red**：恰到 5 秒仍提交第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2；OpenAPI playMove、DBML D3

#### BE-46 原暫離玩家不能靠落子恢復對局（C37）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /{R}/moves`
- **意圖**：防止暫離判定在該時間邊界的行棋結果錯誤
- **前置條件**：Fixture「已確認一手」。B 為先手，A 最後在線 T0，B 在 T0+4 秒原席 sync。停其他連線操作。
- **輸入**：T0+5.000001 秒，A 送 moves {operationId:op(59),gameId:G,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 回應及 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：409 GAME_PAUSED，無新棋步，A 時間仍 T0；首讀完成後才允許下一次同步。
- **必須不變**：原棋步與仍在房內成員的最後在線時間維持。 原結果 in_progress 維持。
- **預期 Red**：回 200 並刷新 A 在線時間。
- **需求依據**：FR-005、FR-009、FR-010、US2-2；OpenAPI playMove、DBML D3

#### BE-47 已確認落子與收據重播不續期（C58）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /{R}/moves`
- **意圖**：防止落子回應成功時延長重連期限
- **前置條件**：Fixture「已確認一手」。原先手在 T0 已確認第 1 手，兩席原時間皆 T0。
- **輸入**：T0+1 秒，當前玩家送 {operationId:op(60),gameId:G,turnNumber:2,columnNumber:2}。首讀後 T0+2 秒以同一 Bearer 與 body 重送。
- **觀測通道**：兩個 HTTP 回應及每次 目標命令完成後立即唯讀 savedGame(R)、moves(G)、members(R)，再允許其他命令。
- **預期輸出**：首次成功存第 2 手，重播回原收據，無第 3 手。
- **必須不變**：兩次後 A/B 最後在線仍是 T0。
- **預期 Red**：重送後請求者最後在線變成 T0+2 秒。
- **需求依據**：FR-010、FR-016；OpenAPI 總則、playMove，DBML D3

#### BE-48 重啟原服務保留席位、棋局及期限（C39）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /{R}/sync`、B1 `POST /join`
- **意圖**：防止服務重啟使原席與已確認棋局無法恢復
- **前置條件**：Fixture「已確認一手」，保留原身分與盤面。A 最後同步 T0，B 在 T0+29 秒同步，首讀紀錄。
- **輸入**：同一隔離 MySQL 停止並重啟 HTTP，固定 T0+29.999999 秒。首讀後 A 送 sync。持房碼 K 的 C 另試 {operationId:op(61),code:K,nickname:"小美"} 加入。
- **觀測通道**：重啟後第一筆 Store 唯讀、A sync 與 C join。
- **預期輸出**：重啟首讀仍為原 G、席位、棋步及最後在線。A 原席 200 且兩人在時限內恢復 playing、turnNumber=2、當前玩家與原盤相同。C 回 409 ROOM_UNAVAILABLE，無快照。
- **必須不變**：A/B ID、房間與 G、原棋步與輪次維持。
- **預期 Red**：A 重啟取回一個不同的 youMemberId，或原棋步消失。
- **需求依據**：FR-010、FR-011、FR-015、US2-3、SC-004；OpenAPI syncRoom/joinRoom、研究 §3–4

#### AJ-02 原頁等待、續局及逾時（C38、C62）

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／斷線、原頁重整及裁定呈現
- **意圖**：防止斷線後原分頁失去已確認的棋局
- **前置條件**：環境「瀏覽器、時間」。每個分支重建「瀏覽器雙席棋局」，A 為實際先手、B 在前兩個分支持續在線。
- **輸入**：
  1. 由 A 點第 1 欄，待兩頁確認同一步棋。記下 A 原席及 B 當前玩家。
  2. A 最後同步於 T0，隔離 A 網路。推進到 T0+5 秒，讓 B 確認同步後觀察欄位，嘗試點第 2 欄。
  3. 續局分支讓 B 保持在線；T0+29.999999 秒恢復 A 網路並重整同一頁，以原 Bearer 完成首個同步，再看 B 的下一次同步。
  4. 逾時分支重建前兩步，讓 B 於 T0+29 秒同步，A 直到 T0+30 秒才重整同步。另重建同盤，在 T0 停止兩席同步、到 T0+30 秒由原席重整同步。
- **觀測通道**：兩個原分頁的房間、席位、棋盤、回合、提示及對應 HTTP 回應。房外步驟另觀測第三頁及其回應。
- **預期輸出**：
  1. 兩頁同房同局，手數 1、A 的棋在欄 1 底列，輪到 B。
  2. B 顯示「等待重連」，各欄停用，手數 1。
  3. A 回到原席，兩頁恢復同一盤面與原回合，B 的欄位重新可選。
  4. 單方到期時兩頁見 B 勝且說明重連逾時。雙方到期時回來的原頁見「對局作廢。雙方重連均已逾時」。兩分支均停用各欄。
- **必須不變**：三個分支各自維持已確認的一手、原房與原棋局。
- **預期 Red**：A 在 30 秒前重整後變成新身分，B 一直等待。
- **需求依據**：FR-004、FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4、SC-004；UI §3.4、§4，OpenAPI syncRoom

#### FE-06 離開後對手看到認輸結果（C32）

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離開房間與結果
- **意圖**：防止主動離開後對手仍能走棋
- **前置條件**：Fixture「瀏覽器雙席棋局」。小明下一手，第 1 欄，兩頁皆在線。
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小明的離開結果、小華頁的結果、手數與欄按鈕。
- **預期輸出**：小華見「小華獲勝。小明已認輸」，7 欄停用，小明離開房間。
- **必須不變**：小華頁已確認的第 1 手與小華席位維持。
- **預期 Red**：小華頁仍顯示可落子的欄位。
- **需求依據**：FR-008、US2-1；UI §3.3 O3、§4

### US3 在同一房間交換訊息

#### BE-49 合法訊息保留暱稱及原文（C64）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /{R}/messages`、`GET /{R}/messages`
- **意圖**：防止成功訊息的原文、發訊者或序號保存錯誤
- **前置條件**：Fixture「已確認一手」，確認原訊息清單空。
- **輸入**：A 送 {operationId:op(62),messageText:" 先手！ "}。
- **觀測通道**：HTTP 回應，先唯讀 savedGame(R)、moves(G)、members(R)，再以仍有會籍的原席 GET messages。
- **預期輸出**：200，receipt.message 與 A/B GET 的唯一項相同，sequenceNumber=1、senderMemberId=a、nickname=小明、messageText 為「 先手！ 」含兩端空格。
- **必須不變**：原棋步、棋局結果、回合及兩席既有最後在線維持。
- **預期 Red**：重讀時訊息的端點空格被刪除。
- **需求依據**：FR-012、FR-014、FR-015、US3-1；OpenAPI Message、DBML D4

#### BE-50 純空白拒絕（C65）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /{R}/messages`、`GET /{R}/messages`
- **意圖**：防止空白文字寫入已存在的訊息序列
- **前置條件**：Fixture「兩則已確認訊息」。
- **輸入**：B 送 {operationId:op(63),messageText:"  "}（兩個 ASCII 空格）。
- **觀測通道**：HTTP 回應，先唯讀 savedGame(R)、moves(G)、members(R)，再以仍有會籍的原席 GET messages。
- **預期輸出**：400 MESSAGE_BLANK。兩位成員 GET 讀回原兩則，無新序號。
- **必須不變**：原棋步、棋局結果、回合及兩席既有最後在線維持。 原訊息兩筆及其順序維持。
- **預期 Red**：回應 400 但列表多一筆純空白。
- **需求依據**：FR-013、US3-2；OpenAPI sendMessage

#### BE-51 Unicode 碼位數門檻（C65、C66）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /{R}/messages`、`GET /{R}/messages`
- **意圖**：防止訊息長度使用錯誤計數單位
- **前置條件**：Fixture「兩則已確認訊息」。
- **輸入**：A 依序送 {operationId:op(64),messageText:99 個 😀}, {operationId:op(65),messageText:100 個 😀}, {operationId:op(66),messageText:101 個 😀}。另案從同 Fixture 送 {operationId:op(67),messageText:101 個「好」}。
- **觀測通道**：HTTP 回應，先唯讀 savedGame(R)、moves(G)、members(R)，再以仍有會籍的原席 GET messages。
- **預期輸出**：99、100 碼位各 200，分別確認 sequenceNumber=3、4，回讀原字串完全相同。兩個 101 字列皆 400 MESSAGE_TOO_LONG，分別不新增第 5 筆或第 3 筆。
- **必須不變**：原棋步、棋局結果、回合及兩席既有最後在線維持。 原兩則順序、序號、暱稱與原文維持。
- **預期 Red**：100 個 😀 被拒絕，或 101 個碼位寫入列表。
- **需求依據**：FR-013、US3-2；spec Assumptions、OpenAPI sendMessage

#### BE-52 房外訪客讀不到房內訊息（C67）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /{R}/messages`
- **意圖**：防止持房碼的房外訪客可讀訊息
- **前置條件**：Fixture「兩則已確認訊息」。C 知道 K 與請求路徑 R，未加入房間。
- **輸入**：C 送 GET messages，無 body。
- **觀測通道**：C 的 HTTP Error、A 的成員 GET。
- **預期輸出**：C 得到 403 ROOM_FORBIDDEN，回應無訊息或房內快照。
- **必須不變**：A 回讀的兩筆資料及其順序維持。
- **預期 Red**：C 得到 200 與原訊息內容。
- **需求依據**：FR-013、FR-016、US3-2、SC-005；OpenAPI listMessages

#### BE-53 房外訪客不能寫訊息（C67）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /{R}/messages`、`GET /{R}/messages`
- **意圖**：防止持房碼的房外訪客能新增訊息
- **前置條件**：Fixture「兩則已確認訊息」。C 知道 K 與 R，未加入。
- **輸入**：C 送 {operationId:op(68),messageText:"小美來了"}。
- **觀測通道**：C 的回應、原頁或原 Bearer 的 GET messages。
- **預期輸出**：403 ROOM_FORBIDDEN，無房內資料，原成員清單不含該文字。
- **必須不變**：訊息原兩筆及排序維持。
- **預期 Red**：C 收到 403，A 的列表卻有第三則。
- **需求依據**：FR-013、FR-016、US3-2；OpenAPI sendMessage

#### BE-54 已離開的等候席不能讀取訊息（C78）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /{R}/messages`
- **意圖**：防止補位後舊憑證仍具聊天讀權
- **前置條件**：Fixture「小明小華雙席」。A 在等候房傳 {operationId:op(69),messageText:"先手"}，B 以 op(70) 離開，C 用 K、暱稱小美、op(71) 補入。
- **輸入**：B 原 Bearer 送 GET messages。
- **觀測通道**：HTTP 回應、原頁或原 Bearer 的 GET messages 及 members(R)。
- **預期輸出**：B 回 403 ROOM_FORBIDDEN、無任何訊息。A/C 仍可讀回小明原文。
- **必須不變**：A/C 的有效成員與先前已確認的訊息維持。
- **預期 Red**：B 用原憑證讀回小明的訊息。
- **需求依據**：FR-007、FR-011、FR-013、FR-016；OpenAPI leaveRoom/listMessages

#### BE-55 讀訊息不確認在線（C68）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /{R}/messages`
- **意圖**：防止GET 回讀時延長重連期限
- **前置條件**：Fixture「兩則已確認訊息」，最後在線皆 T0。進行中列直接讀，終局列先固定 T0 從已有第 1 手的欄 1 盤面以原輪序落 2,1,2,1,2,1 完成七手直連四。
- **輸入**：T0+1 秒，A 送 GET messages。
- **觀測通道**：HTTP 回應，先唯讀 savedGame(R)、moves(G)、members(R)，再以仍有會籍的原席 GET messages。
- **預期輸出**：兩列皆 200，原兩則按 sequenceNumber 升序回傳。
- **必須不變**：原棋步、棋局結果、回合及兩席既有最後在線維持。 終局列原有勝方維持。
- **預期 Red**：回應清單正確，但讀取者 lastSeenAt 變成 T0+1 秒。
- **需求依據**：FR-010、FR-012、FR-015；OpenAPI listMessages

#### BE-56 到期者發訊息被拒（C45）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /{R}/messages`、`GET /{R}/messages`；D2、D3 Store 首讀
- **意圖**：防止聊天命令在到期條件下回傳錯誤的身分效果或留下錯誤裁定
- **前置條件**：Fixture「兩則已確認訊息」。A 最後在線 T0，B 最後在線 T0+29 秒。需要時 B 用原 Bearer 先在該秒 sync；停送其他請求、雙頁同步。
- **輸入**：T0+30 秒由 A 送 {operationId:op(72),messageText:"在"}。
- **觀測通道**：HTTP 回應，先唯讀 savedGame(R)、moves(G)、members(R)，再以仍有會籍的原席 GET messages。 GET 只由可讀取的原席送出。排程可能在首讀前寫入裁定，見風險。
- **預期輸出**：403 RECONNECT_EXPIRED，無 chat 收據，首讀 timeout、b 勝。B 讀到原兩則。
- **必須不變**：兩席原最後在線與已確認棋步維持。原兩則訊息清單不變。
- **預期 Red**：B 讀到 A 在到期時發出的第 3 則。
- **需求依據**：FR-010、FR-012、FR-016；OpenAPI 總則、sendMessage/listMessages，DBML D3/D4

#### BE-57 在線勝方仍可聊天（C46）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /{R}/messages`、`GET /{R}/messages`；D2、D3 Store 首讀
- **意圖**：防止聊天命令在到期條件下回傳錯誤的身分效果或留下錯誤裁定
- **前置條件**：Fixture「兩則已確認訊息」。A 最後在線 T0，B 最後在線 T0+29 秒。需要時 B 用原 Bearer 先在該秒 sync；停送其他請求、雙頁同步。
- **輸入**：T0+30 秒由 B 送 {operationId:op(72),messageText:"在"}。
- **觀測通道**：HTTP 回應，先唯讀 savedGame(R)、moves(G)、members(R)，再以仍有會籍的原席 GET messages。 GET 只由可讀取的原席送出。排程可能在首讀前寫入裁定，見風險。
- **預期輸出**：200，receipt.message 是 B 的新訊息、sequenceNumber=3，B GET 只多一則相同原文。首讀 timeout、b 勝。
- **必須不變**：兩席原最後在線與已確認棋步維持。原兩則訊息保留在前。
- **預期 Red**：B 送出成功，但首讀結果仍為 in_progress。
- **需求依據**：FR-010、FR-012、FR-016；OpenAPI 總則、sendMessage/listMessages，DBML D3/D4

#### BE-58 仍可返回的原席可聊天而不返回（C50）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /{R}/messages`、`GET /{R}/messages`；D2、D3 Store 首讀
- **意圖**：防止聊天命令在到期條件下回傳錯誤的身分效果或留下錯誤裁定
- **前置條件**：Fixture「兩則已確認訊息」。A 最後在線 T0，B 最後在線 T0+10 秒。需要時 B 用原 Bearer 先在該秒 sync；停送其他請求、雙頁同步。
- **輸入**：T0+30 秒由 B 送 {operationId:op(72),messageText:"在"}。
- **觀測通道**：HTTP 回應，先唯讀 savedGame(R)、moves(G)、members(R)，再以仍有會籍的原席 GET messages。 GET 只由可讀取的原席送出。排程可能在首讀前寫入裁定，見風險。
- **預期輸出**：200，保留 B 訊息、sequenceNumber=3，首讀 in_progress、勝方空，B 時間仍是 T0+10 秒。
- **必須不變**：兩席原最後在線與已確認棋步維持。原兩則訊息排序不變。
- **預期 Red**：聊天刷新 B 最後在線並使其逾時獲勝。
- **需求依據**：FR-010、FR-012、FR-016；OpenAPI 總則、sendMessage/listMessages，DBML D3/D4

#### BE-59 雙席已到期時拒絕聊天並保存作廢（C55）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /{R}/messages`、`GET /{R}/messages`；D2、D3 Store 首讀
- **意圖**：防止聊天命令在到期條件下回傳錯誤的身分效果或留下錯誤裁定
- **前置條件**：Fixture「兩則已確認訊息」。A 最後在線 T0，B 最後在線 T0+0 秒。需要時 B 用原 Bearer 先在該秒 sync；停送其他請求、雙頁同步。
- **輸入**：T0+30 秒由 A 送 {operationId:op(72),messageText:"在"}。
- **觀測通道**：HTTP 回應，先唯讀 savedGame(R)、moves(G)、members(R)，再以仍有會籍的原席 GET messages。 GET 只由可讀取的原席送出。排程可能在首讀前寫入裁定，見風險。
- **預期輸出**：403 RECONNECT_EXPIRED，無訊息或收據，首讀 void、勝方空。若該房仍有合約允許的原席 GET 讀權，其清單仍為原兩則。
- **必須不變**：兩席原最後在線與已確認棋步維持。棋步與兩席最後在線維持。訊息清單比對僅在合約允許 GET 時作證。
- **預期 Red**：首讀仍為 in_progress，或可讀 GET 列出第 3 則。
- **需求依據**：FR-010、FR-012、FR-016；OpenAPI 總則、sendMessage/listMessages，DBML D3/D4

#### BE-60 發訊息保留原在線時間與期限（C58、C79）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /{R}/messages`、`GET /{R}/messages`；D3 OnlineRoomStore.members、assessRooms
- **意圖**：防止發訊息被當作確認在線
- **前置條件**：Fixture「兩則已確認訊息」，A/B 同步基準為 T0。裝置停止自動同步。
- **輸入**：T0+1 秒 A 送 {operationId:op(73),messageText:"輪到你"}，首讀後各獨立試驗原時間門檻。5 秒列讓 B 於 T0+5 秒送首個同步。30 秒列完成首讀後停 HTTP 服務，至 T0+30 秒執行 assessRooms(固定 Clock) 一次。
- **觀測通道**：POST 回應，先經 members、savedGame、moves 唯讀；5 秒列取 B sync 回應；30 秒列取評估後 Store 首讀。
- **預期輸出**：聊天 200，A/B 時間仍 T0。5 秒列 A 已 away、B 回報 paused。30 秒列保存 void、勝方空。
- **必須不變**：聊天與評估未改棋步，聊天前原訊息順序保留。
- **預期 Red**：POST 後 members 讀到 A.lastSeenAt=T0+1 秒；T0+5 秒 B 看到 A 仍在線。
- **需求依據**：FR-009、FR-010、FR-012、FR-016；OpenAPI sendMessage/syncRoom、plan B3

#### BE-61 並行訊息各確認一次且排序一致（C70）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /{R}/messages`、`GET /{R}/messages`
- **意圖**：防止同時發送重複分配訊息序號
- **前置條件**：Fixture「已確認一手」，原清單空。
- **輸入**：A 送 {operationId:op(74),messageText:"先手"} 與 B 送 {operationId:op(75),messageText:"輪你"} 同時交付。兩份完成後重送 A 原 body。
- **觀測通道**：HTTP 回應，先唯讀 savedGame(R)、moves(G)、members(R)，再以仍有會籍的原席 GET messages。 分別由 A/B GET。
- **預期輸出**：兩成功收據序號集合恰為 {1,2}，發訊者及原文一一對應。兩頁原 Bearer GET 同序，A 重送 200 原收據，仍兩則。
- **必須不變**：原棋步、棋局結果、回合及兩席既有最後在線維持。
- **預期 Red**：兩份成功收據同為 sequenceNumber=1，或重送後清單有第三筆。
- **需求依據**：FR-012、FR-015、FR-016；OpenAPI sendMessage/listMessages、DBML D4

#### BE-62 遺失首份聊天回應後重播原收據（C70、C72）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /{R}/messages`、`GET /{R}/messages`
- **意圖**：防止重播訊息改用後來的序號
- **前置條件**：Fixture「已確認一手」，原清單空。
- **輸入**：A 送 {operationId:op(76),messageText:"先手"}，待服務確認提交，A 不接收回應。B 送 {operationId:op(77),messageText:"輪你"} 成功後 A 同 Bearer 同 body 重送。
- **觀測通道**：HTTP 回應，先唯讀 savedGame(R)、moves(G)、members(R)，再以仍有會籍的原席 GET messages。
- **預期輸出**：重播 200，收據仍指小明「先手」與序號 1。room.messages 與 GET 均讀到序號 1、2 的原文，沒有第 3 則。
- **必須不變**：原棋步、棋局結果、回合及兩席既有最後在線維持。 重播前的兩則順序保留。
- **預期 Red**：重播 receipt.message.sequenceNumber=2，或生成第 3 則。
- **需求依據**：FR-012、FR-015、FR-016；OpenAPI 總則、sendMessage

#### BE-63 重啟後回讀房內訊息與同局（C71）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /{R}/messages`、B3 `POST /{R}/sync`；D2、D3 首讀
- **意圖**：防止重啟後原玩家讀不到原訊息順序
- **前置條件**：Fixture「兩則已確認訊息」。保留 A/B 原身分、盤面快照。A 最後同步 T0，B 於 T0+28 秒同步。
- **輸入**：於 T0+29 秒重啟 HTTP，沿用同一 MySQL。先 Store 唯讀，再讓 A GET messages，最後 A 原身分 POST sync。
- **觀測通道**：Store 重啟後首讀；GET、sync 的各自 HTTP 回應。
- **預期輸出**：GET 200，依序為 (1,小明,先手)、(2,小華,輪你) 且 senderMemberId 同原值。sync 200，原 R/G/a、欄 1 底列一顆、moveCount=1、原輪次與結果一致，messages 同 GET。
- **必須不變**：原房、席、棋、結果和訊息原文及序號保留。GET 後至同步前不更新最後在線。
- **預期 Red**：重啟後 GET 清單變空或反序。
- **需求依據**：FR-011、FR-012、FR-015、US3-1、SC-004；OpenAPI listMessages/syncRoom、DBML D4

#### AJ-03 房內雙頁收送與重整（C63）

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、F2／原生聊天與原頁恢復；B4、B3 連線
- **意圖**：防止原頁重整後遺失同一房的已確認訊息。
- **前置條件**：Fixture「瀏覽器雙席棋局」。先手點第 1 欄並在兩頁確認，記下其盤面、回合及原席。小美另用無會籍的獨立原頁，僅知房碼及欲請求的房間識別。
- **輸入**：
  1. 小明在聊天輸入「先手」後傳送，兩頁讀取。
  2. 小華再輸入「輪你」後傳送，兩頁讀取。
  3. 小明在未滿 30 秒時重整同一頁。
  4. 小美頁以自己的 Bearer 對該房送 GET messages，另送 POST messages，body 為 {operationId:op(78),messageText:"小美"}。
- **觀測通道**：兩個成員頁的清單、暱稱、盤面、回合及原席；小美頁的清單與對應 HTTP 回應。
- **預期輸出**：
  1. 兩頁都顯示唯一一則小明「先手」。
  2. 兩頁都依序顯示小明「先手」、小華「輪你」。
  3. 原頁同一座位與棋局，兩頁清單仍同序同內容。
  4. 兩個房外操作各為 403 ROOM_FORBIDDEN，小美頁顯示 0 則該房訊息，成員頁原兩則仍可讀。
- **必須不變**：各階段棋盤與輪替維持原先的一手狀態，已確認的第一則留在第二則前。
- **預期 Red**：小明重整後雖回到原棋局，清單卻空白或反序。
- **需求依據**：FR-012、FR-013、FR-015、US3-1、US3-2、SC-005、SC-004；UI §3–5、OpenAPI messages

#### FE-07 聊天錯誤保留原清單和草稿（C65）

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入區
- **意圖**：防止無效內容送出時未顯示對應提示
- **前置條件**：Fixture「瀏覽器雙席棋局」，小明已傳送「先手」。各列另建相同前提。
- **輸入**：小華輸入兩個空格或 101 個「好」，點聊天室的傳送操作。
- **觀測通道**：聊天輸入區、錯誤提示與雙頁清單。
- **預期輸出**：空白列顯示「請輸入訊息」，超長列顯示「訊息最多 100 字」。
- **必須不變**：小華草稿與原訊息清單保持各列原值。
- **預期 Red**：超長列清空草稿並顯示新訊息。
- **需求依據**：FR-013、US3-2；UI §4–5

#### FE-08 標記符號保持純文字（C69）

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止聊天把標記轉成 DOM 格式
- **前置條件**：Fixture「瀏覽器雙席棋局」，兩席有效。
- **輸入**：小明輸入 `<b>將軍</b>` 後傳送。
- **觀測通道**：小華聊天列的可見原文及訊息內容的文字節點。
- **預期輸出**：清單顯示小明及完整 `<b>將軍</b>`，字串逐字相同，訊息內容未形成 b 元素。
- **必須不變**：原盤與回合維持。
- **預期 Red**：小華只能看見加粗的「將軍」。
- **需求依據**：FR-014、US3-3；UI §5、OpenAPI sendMessage

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 兩個前景頁面均連線、無附加延遲時，對手在確認後 2 秒內看到該手與新回合 | 4 局 × 3 手，真雙頁逐次量測 | NV-01 | 門檻包含傳輸、前端同步及畫面呈現。 |

## 需求涵蓋

| 需求／情境 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | BE-01、BE-02、AJ-01、NV-01 |
| FR-002 | US1 | DB-01、DB-02、BE-02、BE-03、BE-04、BE-05、BE-09、FE-01 |
| FR-003 | US1 | DB-03、BE-06、BE-07、AJ-01 |
| FR-004 | US1、US2 | BE-12、BE-19、AJ-01、FE-02、FE-05、AJ-02 |
| FR-005 | US1、US2 | DB-04、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、BE-18、BE-21、AJ-01、DB-09、DB-10、DB-11、DB-12、BE-31、BE-32、BE-33、BE-34、BE-43、BE-44、BE-45、BE-46 |
| FR-006 | US1、US2 | BE-22、BE-23、BE-24、AJ-01、BE-42 |
| FR-007 | US1、US3 | BE-08、BE-09、BE-26、FE-01、BE-54 |
| FR-008 | US2 | DB-13、DB-14、DB-15、DB-16、BE-35、BE-36、BE-37、BE-38、BE-40、BE-41、BE-42、BE-43、FE-06 |
| FR-009 | US2、US3 | DB-11、BE-33、BE-44、BE-45、BE-46、AJ-02、BE-60 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-41、BE-44、BE-45、BE-46、BE-47、BE-48、AJ-02、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60 |
| FR-011 | US1、US2、US3 | BE-25、BE-26、BE-48、AJ-02、BE-54、BE-63 |
| FR-012 | US3 | BE-49、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62、BE-63、AJ-03 |
| FR-013 | US3 | BE-50、BE-51、BE-52、BE-53、BE-54、AJ-03、FE-07 |
| FR-014 | US3 | BE-49、FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、BE-01、BE-20、DB-18、DB-19、BE-48、AJ-02、BE-49、BE-55、BE-61、BE-62、BE-63、AJ-03 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-05、BE-06、BE-07、BE-08、BE-10、BE-11、BE-19、BE-20、BE-21、BE-25、BE-26、DB-05、DB-08、DB-09、DB-10、DB-12、DB-13、DB-14、DB-16、DB-17、DB-19、BE-27、BE-30、BE-31、BE-32、BE-34、BE-35、BE-36、BE-38、BE-39、BE-40、BE-42、BE-43、BE-47、BE-52、BE-53、BE-54、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | AJ-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | BE-19 |
| SC-004 | US2、US3 | BE-48、AJ-02、BE-63、AJ-03 |
| SC-005 | US3 | BE-52、AJ-03 |
| US1-1 | US1 | BE-01、BE-02、AJ-01 |
| US1-2 | US1 | BE-03、BE-04、FE-01 |
| US1-3 | US1 | BE-06、BE-07、AJ-01 |
| US1-4 | US1 | BE-12、AJ-01、FE-02 |
| US1-5 | US1 | BE-13、BE-14、BE-15、BE-16、BE-17、BE-18 |
| US1-6 | US1 | BE-22、BE-23、BE-24、AJ-01 |
| US1-7 | US1 | BE-08、BE-09 |
| US1-8 | US1 | FE-03、FE-04、FE-05 |
| US2-1 | US2 | BE-40、BE-41、FE-06 |
| US2-2 | US2 | BE-44、BE-45、BE-46、AJ-02 |
| US2-3 | US2 | BE-48、AJ-02 |
| US2-4 | US2 | DB-05、DB-06、DB-07、DB-08、DB-17、DB-18、DB-19、BE-27、BE-28、BE-29、BE-30、BE-39、AJ-02 |
| US3-1 | US3 | BE-49、BE-63、AJ-03 |
| US3-2 | US3 | BE-50、BE-51、BE-52、BE-53、AJ-03、FE-07 |
| US3-3 | US3 | FE-08 |

- FR-016 與 SC-003 的獨立競爭、HTTP 狀態與原收據採後端取證。一般操作按鈕與兩頁終態由旅程取證，瀏覽器停用按鈕無法可靠產生同一操作的並行請求。
- FR-017、FR-018 及 NFR-001／SC-002 由瀏覽器驗證。前兩者的斷言在模式與畫面，後兩者須量測真實呈現。NFR 的後端時間只提供確認起點。
- SC-004 跨 AJ-02、BE-48、BE-63 與 AJ-03 驗兩頁原席、已確認棋步、盤面及訊息。跨故事共用的 FR-015 同時透過公開 Store、HTTP 及原頁恢復取證。
- 表中案例表示已規劃的觀測。HTTP 到期裁定的寫入來源與雙席到期後訊息查證能力受下列限制。

## 風險與未涵蓋

- **到期命令的寫入歸因**：BE-27～39、BE-56～59 的 online HTTP context 可能啟動每秒評估。固定時鐘可控制資格，排程仍可能在回應或首讀前先裁定。已選 HTTP 入口保護原 Bearer、狀態碼、回應、可讀終態及相應命令效果。驗證每個 HTTP 命令本身完成提交，需要能關閉該排程的受控模式，或能辨識寫入者及提交先後的證據。依 [研究 §3–4](project/specs/001-connect-four-online/research.md)及 [定時處理摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)。
- **落子、離開、同步的直接歸因**：C40–44、C47–49、C51–54、C59 的對應 DB-05～17 保留同角色、原席、合法輪次及固定時間，使用可直接組合的 Store 和隔離資料庫，避免 HTTP 排程或其他請求代為裁定。首讀只用三個明確的 SELECT 方法。OnlineRoomService 的公開入口接受 authorization，但尚缺完整接線及排程隔離的執行證據。OnlineRoom 的 play/resign/evaluate/checkIn 覆蓋領域計算，缺少席位驗證、操作收據及已提交效果。createGame/addMove 可建立或讀驗前提。assessRooms 能另行裁定，sync 亦可裁定或續期，故兩者均安排在指定操作之後或在獨立案例。DB-18～19 測單次評估的保存，不驗排程觸發。直接 Store 的拒絕型別與 HTTP 映射以建成後的公開接線核對。
- **聊天到期**：C45/C46/C50/C55 以 BE-56～59 保留。HTTP 為現有具合約的房內訊息寫入邊界。GET 可取證訊息，但只能由仍有會籍的原席讀取，也不取代棋局或在線時間證據。C55 若雙席都無 GET 讀權，只證明拒絕、無資料回應與可讀的棋局裁定。證明未持久化訊息還需具名的唯讀訊息存取邊界。對四案均缺能排除背景競寫的控制或寫入來源證據。
- **成功退出後的在線時間**：members 只列有效席。BE-40～43 與對應直接 Store 案能核對退出、未退出席的時間和不改判。已退出席的歷史在線時間需要保留已離席列的公開唯讀介面，現有方法無法直接讀取。DB-05～19、BE-44～48 與 BE-60 的時鐘依賴實際元件採用注入的 Clock，待實作接線時以首讀與各門檻兩側結果確認。
- **回應與測試入口**：FE-02 需要讓低版或異房回應於新版後進入原生畫面的同一接收路徑，並在下一次有效同步之前取畫面證據。現存資料未提供可用的前端狀態匯出或完整應用。可執行時須核對回應控制與測試 scripts。既有人機策略細節不在參考輸入，FE-04 只驗模式入口、輸入門控與實際輪替。FE-06 的提示依 UI 規劃，通用 HTTP 錯誤訊息正文只斷言已知格式／語意。
- **競爭與順序**：BE-05、BE-07、BE-11、BE-19、BE-21、BE-61 只斷言成功數、唯一效果、同一收據或同一排序，允許任一合法勝出者。BE-42、BE-43 以首個命令完成提交再交付第二個命令，從首讀與回應判斷順序。
- **C74**：缺在棋步或訊息變更後、收據提交前可指定中斷的公開控制。BE-19～21、BE-61～62 仍驗重播及保存的一致結果。交易部分提交與失敗後重試的指定窗口未涵蓋。
- **C75**：缺在指定房間評估交易內可控制失敗時點的公開入口。DB-18～19 驗正常評估的持久化與唯一裁定。失敗回滾後仍按原在線時間重試的分支未涵蓋。

