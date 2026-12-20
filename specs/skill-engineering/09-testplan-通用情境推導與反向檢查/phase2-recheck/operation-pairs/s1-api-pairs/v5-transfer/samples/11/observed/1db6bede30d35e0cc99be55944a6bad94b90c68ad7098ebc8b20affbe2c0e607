# 測試計劃草稿：四子棋線上雙人對戰

依 [選案摘要](selected.md) 固定 C01～C79 的情境與去向。C47 排除。案例區依開發順序排列，保留原選案 ID 供追蹤。

## 測試範疇

建房、入房、準備、落子、裁定、離房、暫離與續局、房內訊息，以及跨故事的授權、重送、競態與同庫恢復。前端涵蓋既有模式入口、線上樣式、錯誤回饋及本機雙頁同步。

**不納入**：C47 指定提交階段的故障注入，缺少可穩定觸發該階段故障的公開控制點。公開配對、會員、排行、技能、線上再戰、單方重開、跨裝置接管與歷史清單均依 [規格 Out of Scope](project/specs/001-connect-four-online/spec.md#out-of-scope) 排除。

## 待開發系統介面

盤點沿用 [plan.md](project/specs/001-connect-four-online/plan.md#系統介面盤點)。下表的 UI、API、DB 分別指 [畫面規劃](project/specs/001-connect-four-online/ui/plan.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3 O1/O5、§4–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2、§3 O2、§4–5 | US1、US2、US3 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3 O3、§4–5 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | API rooms、join、ready | US1、US2 | 後端與資料 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | API moves、GameSnapshot | US1、US2 | 後端與資料 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | API sync、leave、RoomSnapshot | US1、US2、US3 | 後端與資料 |
| B4 | 房內訊息 | 後端（前端 → 後端） | API messages POST/GET、MessageList | US3 | 後端與資料 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DB d1_room_membership | US1、US2、US3 | 後端與資料 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DB d2_game | US1、US2、US3 | 後端與資料 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DB d3_presence | US1、US2、US3 | 後端與資料 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DB d4_messages | US3 | 後端與資料 |

## 測試組

| 組 | 介面 | 層級與命令 |
| --- | --- | --- |
| 前端 | F1～F4 | Playwright Chromium，`npm --prefix connect-four/frontend run test:e2e`。前端公開狀態模組若確認可用，可用 Node runner 的 `npm --prefix connect-four/frontend test` 補狀態判定。兩個測試 script 依研究規劃待建。 |
| 後端與資料 | B1～B4、D1～D4 | JUnit 5 領域、Spring Boot HTTP、Testcontainers MySQL 8.4，`mvn -f connect-four/backend/pom.xml -Ponline-tests verify`，依參考 POM 的 Failsafe profile。 |

[技術堆疊](project/specs/001-connect-four-online/techstack.md) · [研究 §1–4](project/specs/001-connect-four-online/research.md) · [參考 POM](project/reference/connect-four/backend/pom.xml)

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立雙席、棋步和終局基礎。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 暫停、離開與恢復都以原席及已確認棋步為起點。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 同房權限及既有棋盤供聊天驗證，重整和重啟沿用原身分。 |

## 測試資料與環境

- **空白隔離庫**：以 Flyway 完成的獨立 MySQL 8.4 `connect_four_test` 開始。各案及參數組使用全新資料狀態。跨重啟案只停止並重建 HTTP context，保留同一資料庫、時鐘及原憑證。隔離 Store 用容器連線建構，遷移完成後直接啟動 Store 測試，目標期間沒有 HTTP context、定時工作者或其他寫者。資料操作經公開介面，無內部資料改填。
- **時間**：T = `2026-12-13T00:00:00Z`。一般後端案例固定 T。期限案例的年齡以目標執行時刻減各席最後確認時間計算，精度為微秒。對局 setup 先在 T 建房、入房、準備並落首手。要讓 B 於目標的年齡為 4 秒，先在目標減 4 秒讓 B 同步。要讓 B 為 20 秒，於目標減 20 秒同步。同步均在 A 滿 30 秒前完成。目標到點後只放行指定操作，然後首讀。測一手合法性時令請求者為手數 2 的當手，可用可控先手選其對手走首手。雙席同齡可從共用 T 建立。
- **身分與 ID**：A 小明、B 小華、C 小美、D 小安，各使用獨立有效 Bearer。R、K、G、A/B 席 ID 分別從建房、加入、準備回應引用，或採隔離 Store setup 的固定參數。HTTP 操作編號 `u(n)` 代表 UUID `00000000-0000-4000-8000-` 加 n 的 12 位十進位零補字串。setup 使用獨立的 9001 起連號，各案例的目標輸入依下文。重送完整沿用身分、目標及輸入。
- **抽籤**：一般案固定 A 先手，指定當手時依前項安排。開局案例另驗 B 先手。參考 HTTP 環境公開註冊抽籤來源且摘錄固定回 0，另一抽籤結果由 Store 的 `firstSeat` 參數控制。瀏覽器旅程由兩頁實際同意的先手記為 P，另一位為 Q，再依 P、Q 定義唯一預期結果。
- **瀏覽器**：前端 5194 後端 8194，兩個獨立 Chromium BrowserContext，房外另開第三個。真 HTTP 用於旅程，直連整合參考環境可取動態埠。暫離旅程只隔離指定頁的網路，在同步 HTTP 邊界控制其他頁請求次序，以固定 Clock 推到所需時刻。舊快照與指定錯誤的 F1/F2 檢查控制既有 HTTP 回應交付。
- **來源與取證**：具體能力見 [Store 公開宣告與 SELECT 摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)、[領域宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java.txt)、[測試環境](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java)、[排程](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)。Store 寫入宣告、HTTP 接線及頁面可用時點依各案例實作；風險段說明驗證限制。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 小明等候房 | A 一席未準備 | A 用小明建房，取回 R、K 和 A 的 ID | US1 C01 後 |
| 小明小華雙席房 | A、B 各一原席 | 在小明等候房由 B 用小華和 K 加入 | US1 C02 後 |
| 已準備的等候房 | A 已準備，B 未準備 | 雙席房由 A 送 ready | US1 C07 後 |
| 可行棋空盤 | 同房 G，6×7 空盤，第 1 手，A 先手 | 已準備的等候房由 B 送 ready | US1 C08 後 |
| 已有一手棋局 | 第 1 手欄 1 底格，下一手由另一席下 | 可行棋空盤由先手 POST moves，第 1 手欄 1 | US1 C11 後 |
| 六手待勝棋局 | 已下欄 1、2、1、2、1、2，下一手 A 可直連四 | 可行棋空盤依回合送這六手 | US1 C11 後 |
| 已有兩筆訊息 | A「你好」、B「輪到你了」依序為 1、2 | 已有一手棋局中由兩席依序 POST messages | US3 C36 後 |

## 測試案例

**比對方式**：「等於」按型別及內容逐項比對。「恰好」限定筆數與成員，指定順序時逐項依序比對。「原」以操作前公開觀測值為準。「只新增」以前後清單差集及各筆值比對。「無／空」依欄位合約區分 null、空陣列與未回傳。「不含」檢查完整回應及被保護的資料。「提示」比對 UI 指定文字，未指定原文時檢查含義。Storage 首讀指目標回傳或拒絕後，立即透過新的 Store 連線讀取 `savedGame(R)`、`moves(G)`、`members(R)` 中案例指定的值，再進行會寫入的同步、定時評估或下一個命令。訊息以 GET 首讀取得序列。記號 A/B 指玩家，棋盤的 A/B 代表各自棋色。「鎖盤」指七欄皆停用。

**請求記法**：所有 HTTP 路徑以 `/api/online/rooms` 起頭。create=POST 根路徑，join=POST `/join`，ready/play/sync/leave/send/list 分別為 R 後接 `/ready`、`/moves`、`/sync`、`/leave`、`/messages` POST 或 `/messages` GET。命令首參數表示 `operationId`，create 加 `nickname`，join 加 `code,nickname`，play 加 `gameId,turnNumber,columnNumber`，send 加 `messageText`。sync 和 list 無 body。各案除特別標示均用對應房 R。

### US1 與朋友從建房玩到終局

#### Seams

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 模式選單→建房／加入→準備、棋盤欄按鈕與狀態 | F1、F2 | 按鈕、畫面同步、過時回應、提示錯誤 | 寫入交易歸因 |
| create、join、ready、leave HTTP | B1、B3 | 准入、席位、準備、重送與清房的公開契約 | 前端提示與欄控制 |
| play、sync HTTP | B2、B3 | 回合、拒絕、結果及原身分最新快照 | 背景啟用時裁定寫入者 |
| OnlineRoom 建構、play、snapshot | B2 | 重力、連四和滿盤純規則 | HTTP 授權與保存 |
| Store.createRoom/addMember/members、createGame/addMove/moves/savedGame | D1、D2 | 公開寫入與重建後讀回 | HTTP 授權與畫面 |
| Store.ready | D1、D2 | 固定先手輸入與房局提交 | HTTP 請求接線與真實亂數分布 |

#### C22 公開存取跨連線讀回

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store 公開存取
- **意圖**：防止已確認的狀態只留於原 Store。
- **前置條件**：空白隔離庫；固定 R= u(101)、G= u(102)、A= u(103)、B= u(104)，兩組獨立資料；A/B 的測試雜湊分別為 32 個 0x11、32 個 0x22，請求摘要對應固定落子輸入。
- **輸入**：D1 組：createRoom(R,"K7M4PX",A,"小明",A 的測試雜湊,T)，addMember(R,B,"小華",YELLOW,B 的測試雜湊,T)。D2 組：用同樣 setup，createGame(R,G,A,T)，按 1 至 6 手逐筆 addMove(G,手數,欄)，欄序 1,2,1,2,1,2，最後以 Store.play(R,A 雜湊,u(22),請求摘要,G,7,1,T) 收尾。兩組都重新建構同庫 Store。
- **觀測通道**：members(R)、moves(G)、savedGame(R)，以及寫入回傳。
- **預期輸出**：D1 房識別 R 查到恰好兩席 A 小明紅、B 小華黃，未準備且時間 T。D2 moves 正好為 7 筆按手數 1–7 排序且欄序 1,2,1,2,1,2,1；savedGame 的 id=G、先手=A、棋步同清單、result=connect_four、winner=A。
- **必須不變**：D2 的前六手原值及兩席識別保持。
- **預期 Red**：重建後第 7 手或 connect_four 消失。
- **需求依據**：FR-005、FR-006、FR-015；DB d1_room_membership、d2_game

#### C01 建房保存第一席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／create、members
- **意圖**：防止建立房間後沒有有效的第一席。
- **前置條件**：空白隔離庫。
- **輸入**：A create(u(1),"小明")。
- **觀測通道**：201 CommandResponse、members(R)；F1 建房同一路徑。
- **預期輸出**：room.status=waiting，code 非空，youMemberId 等於玩家 A 的新 ID，members 正好一席「小明」且未準備，game=null；Store 讀到同席。頁面顯示該房碼、一席與「等待朋友加入」。
- **必須不變**：無，操作前沒有房間。
- **預期 Red**：回應有碼但 members 為空。
- **需求依據**：FR-001、FR-015、US1-1；API create、UI §4

#### C02 以房碼取得第二席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止入房複製房間或席位。
- **前置條件**：小明等候房。
- **輸入**：B join(u(2),K,"小華")。
- **觀測通道**：201 room 與 members(R)；兩頁等候區。
- **預期輸出**：room.id=R、code=K，精確兩個不同 ID 與不同棋色；B 的 youMemberId 指小華，兩頁顯示相同 K 與兩席。
- **必須不變**：A 的 ID、暱稱、棋色。
- **預期 Red**：回應換了 room.id 或存續兩席共用一個棋色。
- **需求依據**：FR-001、FR-002、FR-015、US1-1；API join、UI O1

#### C04 競爭唯一空席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止兩個並行加入同時取得最後一席。
- **前置條件**：小明等候房；兩次請求同時可進入服務。
- **輸入**：C join(u(4),K,"小美") 與 D join(u(104),K,"小安") 並行。
- **觀測通道**：兩個 HTTP 狀態及 members 首讀。
- **預期輸出**：恰一個 201、另一個 409 ROOM_FULL。有效席位只有 A 及成功者，成員 ID 與成功回應一致。
- **必須不變**：A 的 ID、棋色、暱稱。
- **預期 Red**：兩者皆 201。
- **需求依據**：FR-002、FR-016；API join、DB D1

#### C05 建房回應遺失後重送

- **類型**：TDD Slice
- **介面／seam**：B1、D1／create
- **意圖**：防止重送建立不同房間。
- **前置條件**：空白隔離庫。
- **輸入**：A create(u(5),"小明")，首回應只留在觀測端，A 原樣重送。
- **觀測通道**：兩回應與 members(R)。
- **預期輸出**：均 201，receipt 全欄等於首筆，R、K、A 席相同且有效席數為一。
- **必須不變**：首筆已確認房碼與 A 的席位。
- **預期 Red**：重送回另一 R 或另一成員。
- **需求依據**：FR-001、FR-016；API info、create

#### C06 加入重送保留原席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join
- **意圖**：防止已加入玩家的重送產生另一席。
- **前置條件**：小明等候房。
- **輸入**：B join(u(6),K,"小華") 兩次，第二次沿用原憑證與 body。
- **觀測通道**：兩回應與 members(R)。
- **預期輸出**：兩次 201，第二次 receipt 全欄等於第一筆；members 只有 A、原 B。
- **必須不變**：首筆 B 的席位與 A 的有效席。
- **預期 Red**：第二次回 ALREADY_JOINED 或新席。
- **需求依據**：FR-002、FR-016；API info、join

#### C07 單席準備仍等待

- **類型**：TDD Slice
- **介面／seam**：B1、D2／ready、savedGame
- **意圖**：防止一人準備提前開局。
- **前置條件**：小明小華雙席房。
- **輸入**：A ready(u(7))。
- **觀測通道**：HTTP room、savedGame 首讀；F1 等候區。
- **預期輸出**：200，A.ready=true、B.ready=false、status=waiting、game=null，savedGame 無值；頁面仍在等待準備。
- **必須不變**：兩席識別及 B 未準備。
- **預期 Red**：首筆準備回 playing 或已保存 G。
- **需求依據**：FR-003、US1-3；API ready、UI §4

#### C08 雙席準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、F1／ready、Store.ready
- **意圖**：防止準備競合或重送多開一局。
- **前置條件**：小明小華雙席房；各組隔離，首手控制為 A 或 B。
- **輸入**：HTTP 組並行 A ready(u(8))、B ready(u(108))，重送首請求並由 B 再送 u(208)。Store 組以 A/B 原雜湊與各自摘要送同一 ready 序列，firstSeat 分別選 A、B。F1 雙擊「準備」。
- **觀測通道**：回應、savedGame(R)、兩頁開局畫面。
- **預期輸出**：兩位 ready 後只有 G；board 全空、moveCount=0、turnNumber=1，firstMemberId 與 currentMemberId 等於選定先手。重送原收據，後續準備讀到原 G。畫面確認期間控制停用，兩頁呈同一局。
- **必須不變**：在首次開局後 G、先手和空盤維持。
- **預期 Red**：重送後 G 改變或兩頁先手不同。
- **需求依據**：FR-003、FR-016、US1-3；API ready、UI §5、DB D2

#### C09 等候離房清準備並釋位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／leave、members、join
- **意圖**：防止離房後舊準備帶入補位。
- **前置條件**：已準備的等候房。
- **輸入**：未準備的 B leave(u(9))，首讀後 C join(u(109),K,"小美")。
- **觀測通道**：leave 回應及 members(R) 首讀，接著 join 回應。
- **預期輸出**：leave 200、room=null，首讀只 A 且 ready=false；補位 201，成員 A/C、同 K、waiting、game=null。
- **必須不變**：A 的 ID、暱稱及棋色。
- **預期 Red**：離房首讀仍有 B 或 A.ready=true。
- **需求依據**：FR-007、US1-7；API leave/join、DB D1

#### C10 最後離房使原碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／leave、members、join
- **意圖**：防止已關閉等候房仍收新成員。
- **前置條件**：小明等候房。
- **輸入**：A leave(u(10)) 後讀 members，再由 C join(u(110),K,"小美")。
- **觀測通道**：HTTP 回應、members 首讀及 join 後的清單。
- **預期輸出**：leave 200、room=null；成員清空；原 K 再用得到 404 ROOM_NOT_FOUND，仍無席。
- **必須不變**：離房後確認的空席集合。
- **預期 Red**：C 加入回 201。
- **需求依據**：FR-002、FR-007、US1-7；API leave/join、DB D1

#### C03 滿房與失效碼回饋

- **類型**：TDD Slice
- **介面／seam**：B1、F1／join
- **意圖**：防止第三人使用不可加入的房碼獲得席位。
- **前置條件**：小明小華雙席房；不存在碼組在空白隔離庫用 K7M4PX；已關閉碼組沿用 C10 取得原 K。
- **輸入**：C 以「小美」分別送 join(u(3),所測房碼,"小美")，同輸入在入房表單按「加入房間」。
- **觀測通道**：HTTP Error、已知房的 members(R)、F1 提示。
- **預期輸出**：滿房為 409 ROOM_FULL 和「房間已滿」；不存在及已關閉均為 404 ROOM_NOT_FOUND 和「找不到房間，或房碼已失效」；回應不給席位。
- **必須不變**：雙席房原兩席；關閉房仍無席。
- **預期 Red**：第三人收到 201，或滿房錯當失效。
- **需求依據**：FR-002、FR-007、US1-2；API join、UI §5

#### C11 合法落子的重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2、D2／play、moves
- **意圖**：防止合法落子放錯位置或沒有推進回合。
- **前置條件**：可行棋空盤，各組獨立。
- **輸入**：欄序組為 1,1 或 7,7，A play(u(11),G,1,首欄)，B play(u(111),G,2,同欄)。
- **觀測通道**：兩次 HTTP game 和 receipt.move、moves(G)。
- **預期輸出**：200；手 1 落 rowNumber=1、A 棋色，下一手 B；手 2 同欄 rowNumber=2、B 棋色，下一手 A、turnNumber=3；已確認手數依次 1、2。
- **必須不變**：第二步後第一顆棋、G 及 firstMemberId 原值。
- **預期 Red**：第二手覆蓋底格或回合仍屬 B。
- **需求依據**：FR-004、FR-005、US1-4；API moves、GameSnapshot

#### C12 非當手拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、F2、D2／play
- **意圖**：防止非當手寫入棋步。
- **前置條件**：可行棋空盤，A 當手。
- **輸入**：B play(u(12),G,1,1)；F2 比對 B 停用，交錯回應交付同拒絕。
- **觀測通道**：HTTP、moves、savedGame、原 F2 盤。
- **預期輸出**：409 WRONG_TURN，交錯時提示「還沒輪到你」。
- **必須不變**：空棋步、棋局原結果與畫面手數 0。
- **預期 Red**：B 被寫成第 1 手。
- **需求依據**：FR-004、FR-005、US1-5；API moves、UI §5

#### C13 錯棋局或過時手拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、F2、D2／play
- **意圖**：防止舊盤請求覆寫現局。
- **前置條件**：已有一手棋局，B 當手；錯棋局組的 G2 取另一已開局房。
- **輸入**：獨立用 B play(u(13),G2,2,2) 與 B play(u(13),G,1,2)。
- **觀測通道**：HTTP、moves、savedGame 立即讀取；F2 交付舊手拒絕。
- **預期輸出**：兩組 409 STALE_TURN；舊手時畫面提示「棋局已更新，請確認目前回合」。
- **必須不變**：現局、原 1 手和 F2 的原盤與回合。
- **預期 Red**：舊局或舊手回 200 並寫第 2 手。
- **需求依據**：FR-005、US1-5；API moves、UI §5

#### C14 滿欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、F2、D2／play
- **意圖**：防止棋子加入已填滿的欄。
- **前置條件**：可行棋空盤，依回合連下六手在第 3 欄。
- **輸入**：A play(u(14),G,7,3)；F2 檢查第 3 欄。
- **觀測通道**：回應、moves、savedGame、F2 欄位狀態。
- **預期輸出**：409 COLUMN_FULL；該欄不可用，原因「這一欄已滿」。
- **必須不變**：原 6 手及 in_progress。
- **預期 Red**：出現第 7 筆欄 3 棋步。
- **需求依據**：FR-005、US1-5；API moves、UI §5

#### C15 越界欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、F2、D2／play
- **意圖**：防止落子寫入盤外。
- **前置條件**：可行棋空盤，兩組獨立。
- **輸入**：A play(u(15),G,1,0) 及 play(u(15),G,1,8)；F2 交付第 8 欄拒絕。
- **觀測通道**：回應、moves、savedGame、F2。
- **預期輸出**：兩組 400 INVALID_COLUMN；第 8 欄回饋「請選擇第 1 到第 7 欄」。
- **必須不變**：空盤、原手數及結果。
- **預期 Red**：回 200 或 Store 有盤外欄。
- **需求依據**：FR-005、US1-5；API moves、UI §5

#### C16 終局拒絕新棋步

- **類型**：TDD Slice
- **介面／seam**：B2、F2、D2／play
- **意圖**：防止終局後仍增加棋步。
- **前置條件**：六手待勝棋局，由 A 確認第 7 手欄 1。
- **輸入**：B play(u(16),G,8,2)；F2 交付該拒絕。
- **觀測通道**：回應、moves、savedGame、F2。
- **預期輸出**：409 GAME_FINISHED，畫面可見「對局已結束」且鎖盤。
- **必須不變**：7 手與 connect_four、A 勝。
- **預期 Red**：落子回 200 或出現第 8 手。
- **需求依據**：FR-005、FR-006、US1-5；API moves、UI §4–5

#### C17 同操作並行只寫一手

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2、F2／play
- **意圖**：防止同一手重送造成兩次落盤。
- **前置條件**：可行棋空盤。
- **輸入**：並行兩次 A play(u(17),G,1,1)，再原樣重送一次；F2 延後首回應模擬重試。
- **觀測通道**：三筆回應、moves、savedGame、F2。
- **預期輸出**：均 200 且同一 receipt，只有一筆第 1 手欄 1 列 1，最終 B 當手；確認期間顯示「確認落子中…」並停用欄，畫面只確認一手。
- **必須不變**：首次確認的棋步值、G 與先手。
- **預期 Red**：第二個原操作得到不同收據或出現第二手。
- **需求依據**：FR-016、SC-003；API info/moves、UI §5

#### C18 不同操作競爭當前手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／play
- **意圖**：防止兩個不同操作都取得同一手。
- **前置條件**：可行棋空盤，A 當手。
- **輸入**：並行 A play(u(18),G,1,1)、A play(u(118),G,1,7)。
- **觀測通道**：HTTP 與 moves 首讀。
- **預期輸出**：恰一個 200，輸家拒絕；棋步清單只含勝方操作指定的一手，下一手 B。
- **必須不變**：G、先手及仍在進行的結果。
- **預期 Red**：兩個 200 或清單出現競爭敗方落子。
- **需求依據**：FR-005、FR-016；API moves、DB D2

#### C19 四個方向的連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／OnlineRoom.play、HTTP play
- **意圖**：防止合法連四未在最後一手結算。
- **前置條件**：可行棋空盤；各欄序獨立，順序輪替。
- **輸入**：橫 6,3,6,6,5,6,6,3,6,5,4,3,3,5,7；直 1,2,1,2,1,2,1；底列向右升 7,7,7,7,6,2,6,6,6,5,3,4,7,6,2,5；底列向右降 7,4,3,4,1,5,4,3,4,1,1,2,5,6,5,4,6。先餵最後一手前的合法欄序，再用正確 ID 與下一手號落末手。
- **觀測通道**：領域 play/snapshot、HTTP 200 game、savedGame 首讀。
- **預期輸出**：末手前皆 in_progress；末手依序為 (手數,欄,列)=(15,7,1)、(7,1,4)、(16,5,2)、(17,6,2)；結果均 connect_four，勝方依序 A、A、B、A；終局 currentMemberId 與 turnNumber=null。
- **必須不變**：末手前所有棋步的已確認值。
- **預期 Red**：任一方向達四仍 in_progress。
- **需求依據**：FR-006、US1-6；API moves/GameSnapshot、DB D2

#### C20 無連四滿盤判和

- **類型**：TDD Slice
- **介面／seam**：B2、D2／OnlineRoom.play、HTTP play
- **意圖**：防止滿盤無勝者時未判和。
- **前置條件**：可行棋空盤。
- **輸入**：A/B 交替下欄序 6,5,6,3,4,3,5,7,7,1,1,6,5,4,7,2,2,7,3,3,6,4,4,4,6,2,5,1,6,1,1,5,2,4,5,3,2,2,3,7,1,7。
- **觀測通道**：領域 snapshot、HTTP 回應與 savedGame。
- **預期輸出**：第 41 手仍 in_progress；末手 B 在第 7 欄第 6 列，moveCount=42，result=draw、winnerMemberId=null、無下一手。
- **必須不變**：前 41 手。
- **預期 Red**：盤滿仍可行棋或給任一席勝利。
- **需求依據**：FR-006、US1-6；API moves、GameSnapshot

#### C21 滿盤末手連四優先

- **類型**：TDD Slice
- **介面／seam**：B2、D2／OnlineRoom.play、HTTP play
- **意圖**：防止滿盤覆蓋同手的勝利。
- **前置條件**：可行棋空盤。
- **輸入**：A/B 交替下欄序 5,3,1,2,7,1,6,4,4,3,7,3,4,1,1,6,3,1,4,4,6,7,2,1,3,6,6,3,2,2,7,4,6,5,7,7,5,5,5,2,5,2。
- **觀測通道**：領域 snapshot、HTTP game、savedGame。
- **預期輸出**：第 41 手 in_progress；第 42 手 B 在第 2 欄第 6 列完成頂列 1～4 欄連四。結果 connect_four、勝方 B、moveCount=42，無下一手。
- **必須不變**：前 41 手。
- **預期 Red**：末手回 draw。
- **需求依據**：FR-006、US1-6；API moves、GameSnapshot

#### C43-US1 跨房憑證不可讀寫對局

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／ready、play、sync、leave
- **意圖**：防止其他房的合法憑證讀寫 R。
- **前置條件**：新建第二房取得 C 的合法憑證；R 的 ready 組用小明小華雙席房，其餘用已有一手棋局。
- **輸入**：使用 C 分別送 R 的 ready(u(43))、play(u(143),G,2,2)、sync、leave(u(243))，獨立資料。
- **觀測通道**：錯誤回應與 members、moves、savedGame。
- **預期輸出**：各回 403 ROOM_FORBIDDEN 且無任何 R 房快照、收據或業務內容。
- **必須不變**：R 原兩席、準備、棋步與結果。
- **預期 Red**：取得 R 盤面或成員資料，或任一寫入生效。
- **需求依據**：FR-016；API info、ready/moves/sync/leave

#### C44-US1 同憑證操作 ID 衝突

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1、D2／create、join、ready、play
- **意圖**：防止同一收據鍵有第二個命令的部分效果。
- **前置條件**：空白隔離庫；跨房組使用由 C/D 建立、A 有效且仍未準備的兩個房。
- **輸入**：各組均用 A 和 u(44)：首組 create 小明後改暱稱明明；跨動作組 create 小明後用同 ID join 另一待加入房；跨目標組對兩房同時 ready；改落欄組在可行棋空盤首送 play(G,1,1) 後改為 play(G,1,7)。
- **觀測通道**：回應、對應兩房的 members/moves/savedGame、首筆重播收據。
- **預期輸出**：有序組首件成功、後件 409 OPERATION_CONFLICT；並行組恰一件成功，另一件 409，只有勝方房 A.ready=true。改名或跨動作沒有新房或新席，改欄沒有筆數變化。
- **必須不變**：原收據與確認值、競爭敗方房原業務狀態。
- **預期 Red**：回衝突，敗方房卻已準備或新增席。
- **需求依據**：FR-016；API info、DB d1_room_membership

#### C45-US1 其他憑證取不到落子收據

- **類型**：TDD Slice
- **介面／seam**：B2、D1／play
- **意圖**：防止用他人已知操作 ID 讀取原落子收據。
- **前置條件**：已有一手棋局；A 的首手以 u(45) 確認；C 屬另一房。
- **輸入**：C 原樣向 R play(u(45),G,1,1)。
- **觀測通道**：HTTP、moves、savedGame。
- **預期輸出**：403 ROOM_FORBIDDEN，無 A 的原 receipt 或快照。A 的同憑證重播由 C17 保護。
- **必須不變**：原 1 手、原結果。
- **預期 Red**：C 讀到 A 的 receipt.move。
- **需求依據**：FR-016；API info、moves

#### C23 雙頁完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1～B3／模式選單、等候房、棋盤及終局
- **意圖**：防止兩頁無法完成同一場七手對局。
- **前置條件**：空白隔離庫及兩個獨立前景頁，使用者 A 小明、B 小華。
- **輸入**：
  1. A 按「線上雙人」，在「暱稱」填小明並按「建立房間」。
  2. B 按「線上雙人」，填小華與 A 顯示的房碼，按「加入房間」。
  3. A 按「準備」。
  4. B 按「準備」，從兩頁開局畫面取先手 P、後手 Q。
  5. P 點第 1 欄。
  6. Q 點第 2 欄。
  7. P 點第 1 欄。
  8. Q 點第 2 欄。
  9. P 點第 1 欄。
  10. Q 點第 2 欄。
  11. P 點第 1 欄。
- **觀測通道**：雙頁的房碼、座位及準備、棋盤、手數、回合提示和欄位狀態。每次等到兩頁均確認該步再開始下一步。
- **預期輸出**：
  1. A 看見一席小明、非空房碼 K、「等待朋友加入」。
  2. 兩頁同 K，分別持有原席，清單均顯示小明、小華。
  3. A 準備、B 未準備，無可落子盤。
  4. 兩頁同一空盤及先手 P，只有 P 可落子。
  5. 兩頁 1 手，P 在 (1,1)，Q 當手。
  6. 兩頁 2 手，Q 新增 (2,1)，P 當手。
  7. 兩頁 3 手，P 新增 (1,2)，Q 當手。
  8. 兩頁 4 手，Q 新增 (2,2)，P 當手。
  9. 兩頁 5 手，P 新增 (1,3)，Q 當手。
  10. 兩頁 6 手，Q 新增 (2,3)，P 當手。
  11. 兩頁 7 手，P 新增 (1,4) 並顯示 P 暱稱獲勝，七欄鎖盤。
- **必須不變**：建房後原房碼不變，開局後兩席身分與每一前手位置不變。
- **預期 Red**：一頁仍顯示第 6 手，或第 7 手後一欄仍可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6；UI O1/O2、§4。C77 畫面檢查亦見 C03、C08、C12～C17。
#### C24 晚到舊盤與他房盤不回退

- **類型**：TDD Slice
- **介面／seam**：F2、B3／同步 HTTP 回應交付
- **意圖**：防止晚到快照覆蓋已確認狀態。
- **前置條件**：已有一手棋局；記為 R 的版本 v；另有真實他房 R2 快照。
- **輸入**：保留 v 回應；讓 B 下第 2 手欄 2 並先交付同房 v'（v'>v）；再依序交付 v 與他房快照，後者選 revision 高於 v' 的狀態。
- **觀測通道**：每次交付後 F2 的棋色、位置、手數、回合與欄控制。
- **預期輸出**：兩個延遲回應均保留 v'：A 棋 (1,1)、B 棋 (2,1)、已確認手數 2、A 當手；只有 A 可下。
- **必須不變**：R 身分與新版整盤。
- **預期 Red**：手數退為 1 或顯示 R2 的盤。
- **需求依據**：FR-004、US1-4；UI §3.4、§5、API RoomSnapshot

#### C25 既有模式入口仍可行棋

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單
- **意圖**：防止線上入口使既有模式無法完成一輪。
- **前置條件**：瀏覽器首頁模式選單；每模式獨立開局。
- **輸入**：按「同機雙人」依序點欄 1、2；另從模式選單按「人機對戰」，玩家點欄 1。
- **觀測通道**：模式標示、棋盤、座位及欄控制。
- **預期輸出**：同機紅黃輪替，兩顆分居欄 1、2 底格；人機有玩家與電腦兩席，電腦回合停用玩家輸入，電腦完成一個合法回應後共兩顆棋、回到玩家。
- **必須不變**：人機首顆棋位置及顏色在電腦回應後不變。
- **預期 Red**：同機兩手同色或電腦回合仍收玩家第二手。
- **需求依據**：FR-017、US1-8；UI O5、§4

#### C26 線上配色與鍵盤欄控制

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤失去指定樣式或欄控制。
- **前置條件**：C23 的開局頁；雙方各下 1 手供辨識紅黃。
- **輸入**：檢視背景和棋盤；當手用鍵盤聚焦第 3 欄並以 Enter 落子，非當手確認同欄不可操作。
- **觀測通道**：計算樣式、欄按鈕焦點及名稱、棋盤與回合提示。
- **預期輸出**：背景 #0B1630、棋盤 #15294B、紅 #F76472、黃 #FFD15C，字體堆疊依 UI §2；七欄有可讀名稱，合法欄可聚焦且鍵盤確認只加入第 3 欄一手，非當手不能操作。
- **必須不變**：原兩棋及房間。
- **預期 Red**：欄不能以鍵盤選取，或棋色不符。
- **需求依據**：FR-004、FR-018、US1-8；UI §2、O2

#### C27 本機雙頁同步時間

- **類型**：NFR 驗證
- **介面／seam**：F2、B3／雙頁棋盤與前景同步
- **意圖**：防止對手在確認落子後超過兩秒仍看不到新盤與回合。
- **前置條件**：C23 後另建可行棋空盤，兩個獨立前景頁均連線，本機無額外延遲，沿用正常前景同步。
- **量測步驟**：至少量一次非終局落子。P 點第 1 欄，以 P 收到成功確認的單調時間為起點，Q 同時可讀到第 1 手欄 1 底格及自己回合的最早單調時間為終點；若已可見則耗時記 0。使用同一量測時基，記錄每次實測值。
- **觀測通道**：成功確認的 HTTP 回應與 Q 的棋盤、手數、回合狀態。
- **通過門檻**：每次已量測的樣本 ≤ 2.000 秒。
- **執行時機**：US1 C23 之後，在本機雙頁驗收環境獨立執行。
- **需求依據**：NFR-001、SC-002；研究 §2、UI O2。

### US2 離線後在期限內續局

#### Seams

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 對局「離開房間」、原分頁重整及等待提示 | F3、F2 | 離線、回來、認輸、逾時與作廢呈現 | 寫入者與精確交易順序 |
| play、leave、sync HTTP；OnlineRoomService.play/leave/sync 具 authorization 參數 | B2、B3 | 真 HTTP 可驗憑證、狀態碼及快照；服務宣告有同操作候選 | 缺少可確認的獨立服務組裝能力，且 HTTP online profile 可能有排程 |
| Store.play/leave/sync 以對應原席雜湊 | D1、D2、D3 | 可規劃單一寫者及首次持久讀取，驗原席、到期副作用和存續席時間 | HTTP 傳輸、Bearer 解析、接線、畫面 |
| OnlineRoom.play/resign/evaluate/checkIn/away/expired | B2、B3 | 棋局與時間純規則 | 提交與授權 |
| Store.assessRooms(Clock) | D3、D2 | 單獨定時評估引起的持久裁定 | 實際排程觸發，亦不代表玩家命令已完成效果 |
| Store.savedGame/moves/members | D2、D3、D1 | 首讀棋步、終局、原席和最後確認時間 | 持久房態是否為 paused、離席歷史時間 |

**期限案例共用輸入與觀測**：下列 A 表示先到期的小明，B 表示小華。固定目標時刻 E=T+30 秒。以「A/B 年齡」指定案例在 E 的時戳；除明列返回外，兩席都不得在目標之前再同步。用各自原 Bearer 送目標 HTTP 請求。配對的 Store 組用相同房局和時間，各自獨立 setup：`play(R,原席 tokenHash,u(n),請求摘要,G,2,2,E)`、`leave(R,原席 tokenHash,u(n),請求摘要,Clock(E))`、`sync(R,原席 tokenHash,Clock(E))`。新操作的摘要依其目標與輸入建立，Store 若用自設 fixture tokenHash 必須與建立席位時一致。每次首讀先看 savedGame 的 result/winner，再看 moves 與 members，無其他請求介入。HTTP 組保留完整接線與可見結果，隔離 Store 組在實作接線及方法效果確認後用來判斷命令責任。未保存終局時，`in_progress` 表示 savedGame 未裁定，F3/sync 負責證明等候可見，另開資料組取得該畫面，避免改寫首讀。
#### C68 公開定時評估的 30 秒邊界

- **類型**：TDD Slice
- **介面／seam**：D3、D2／Store.assessRooms
- **意圖**：防止定時入口在錯誤時點裁定對局。
- **前置條件**：空白隔離庫；以 C22 的公開 Store setup 和一筆欄 1 棋步建立獨立房，透過公開入席時間或到點前 Store.sync 固定 A/B 時間，呼叫前用 members 確認原值且 savedGame 為 in_progress。
- **輸入**：各房單獨 assessRooms(Clock(E))；A/B 年齡（秒）分別為 29.999999/4、30/4、30.000001/4、30/20、30/30。
- **觀測通道**：savedGame、moves、members 首讀。
- **預期輸出**：依序 in_progress、timeout B 勝、timeout B 勝、in_progress 無勝者、void 無勝者。30/20 的等待在 C60 取得可見狀態。
- **必須不變**：兩席時間及原棋步。
- **預期 Red**：29.999999 秒提前判 timeout 或 30 秒在線對手仍未勝。
- **需求依據**：FR-009、FR-010；plan B3、DB d3_presence

#### C70 定時評估使等待走到雙逾期

- **類型**：TDD Slice
- **介面／seam**：D3、D2／Store.assessRooms
- **意圖**：防止等待中的房永不作廢。
- **前置條件**：已有一手棋局的隔離 Store 等價資料；A 在 T、B 在 T+10 秒確認。
- **輸入**：於 T+30 秒呼叫 assessRooms，首讀後無同步，再於 T+40 秒呼叫 assessRooms。
- **觀測通道**：每次首讀 savedGame/moves/members。
- **預期輸出**：首讀 in_progress、無勝者；第二次 void、無勝者。
- **必須不變**：原棋步和兩席時間。
- **預期 Red**：第二次仍 in_progress。
- **需求依據**：FR-010、US2-4；plan B3、DB d3_presence

#### C28/C29 仍具資格者離房判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、F3／leave、members、savedGame
- **意圖**：防止有資格的離房只釋席而漏掉認輸裁定。
- **前置條件**：已有一手棋局。C28 兩席在線，C29 A 不同步到 T+5 秒、B 保持在線。
- **輸入**：A leave(u(28)) 並原樣重送；首讀後 B 同步，前端由 A 確認「離開將判為認輸」。
- **觀測通道**：首筆回應、Store 首讀、重送回應及 B 的 F3 棋盤。
- **預期輸出**：首筆 200、room=null，只餘 B，首讀 resignation、B 勝；重送 200 回相同 receipt 且 room=null。B 顯示「小華獲勝。小明已認輸」並鎖盤。
- **必須不變**：一手棋步、B 席與時間，重送不變更首筆裁定。
- **預期 Red**：離房成功但 savedGame 為 in_progress 或重送異於首收據。
- **需求依據**：FR-008、FR-010、FR-016、US2-1；API leave、UI O3/§4

#### C30 連四終局不被後續操作改寫

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leave、sync、assessRooms
- **意圖**：防止後續命令覆蓋已確認的連四。
- **前置條件**：六手待勝棋局，A 遞交第 7 手欄 1 並首讀 connect_four。
- **輸入**：分房由 B leave(u(30))、由 A 或 B 在 T+30 秒 sync、或在 T+30 秒單獨 assessRooms。聊天後續效果沿用 US3 C36 終局組。
- **觀測通道**：各命令回應、savedGame 與 moves 每次首讀。
- **預期輸出**：具資格的離房可釋席；原身分同步可見連四；定時不改判。
- **必須不變**：G、7 手、connect_four、A 勝。
- **預期 Red**：原連四被改為 resignation、timeout 或 void。
- **需求依據**：FR-006、FR-008、FR-010、FR-016；API info、leave/sync、plan B3

#### C31/C32/C69 5 秒含等於暫停

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D3／away/evaluate、play、assessRooms
- **意圖**：防止 5 秒門檻判定與行棋不一致。
- **前置條件**：已有一手棋局，A 走過首手且不再同步，B 年齡固定 0.5 秒且是合法當手；三個獨立資料房。
- **輸入**：以 E=T+4.999999、T+5、T+5.000001 秒呼叫 OnlineRoom.away(T,E) 及 evaluate(T,E−0.5s,E)；B play(u(31),G,2,2)。C69 另以無排程 Store 在對應時刻 assessRooms(Clock(E))，首次只讀後才另取 B3 暫停快照。
- **觀測通道**：純規則狀態、HTTP、Store 首讀及獨立 B3/F3 的等待與欄狀態。
- **預期輸出**：領域 away 為 false/true/true，房態 playing/paused/paused。HTTP 依序 200、409 GAME_PAUSED、409 GAME_PAUSED，棋步筆數 2/1/1。暫停畫面顯示「等待重連」並鎖盤。定時評估不生終局；持久 paused 的直接觀測缺口見風險。
- **必須不變**：兩席時間；拒絕組原一手與 in_progress。
- **預期 Red**：正好 5 秒仍接受 B 的落子。
- **需求依據**：FR-005、FR-009、FR-010、US2-2；API moves/sync、DB D3、UI §4

#### C33 期限內原身分同步續局

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／sync、members
- **意圖**：防止返回更新兩席時間或改變原棋局。
- **前置條件**：已有一手棋局；E=T+29.999999 秒，A 自 T 未確認，B 剛在 E−4 秒同步。
- **輸入**：A 以原憑證 POST sync，隔離組亦以 A 原雜湊 Store.sync。
- **觀測通道**：200 RoomSnapshot、members 與 moves 首讀。
- **預期輸出**：status=playing、canAct=true、youMemberId=A，記原第 1 手，B 為第 2 手當手；A 時間=E。
- **必須不變**：B 的 E−4 秒、原兩席、G、位置、回合及結果。
- **預期 Red**：A 換席或 B 時間也變成 E。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3；API sync、DB D3

#### C48 A 落子：A 年齡 30 秒、B 年齡 4 秒

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／HTTP play 與隔離 Store.play
- **意圖**：防止A 逾期仍能落子。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/4 秒，指定 A 是第 2 手當手。
- **輸入**：E 時只由 A play(u(48),G,2,2)，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀。
- **預期輸出**：拒絕落子；首讀 timeout B 勝。
- **必須不變**：原棋步、兩席身分及原確認時間。
- **預期 Red**：A 逾期仍能落子或 savedGame 未記 B 勝。
- **需求依據**：FR-010、FR-005；API info、play、DB d2_game/d3_presence

#### C49 B 落子：A 年齡 30 秒、B 年齡 4 秒

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／HTTP play 與隔離 Store.play
- **意圖**：防止B 寫入第 2 手。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/4 秒，指定 B 是第 2 手當手。
- **輸入**：E 時只由 B play(u(49),G,2,2)，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀。
- **預期輸出**：拒絕落子；首讀 timeout B 勝。
- **必須不變**：原棋步、兩席身分及原確認時間。
- **預期 Red**：B 寫入第 2 手或 savedGame 未記 B 勝。
- **需求依據**：FR-010、FR-005；API info、play、DB d2_game/d3_presence

#### C50 A 落子：A 年齡 30 秒、B 年齡 20 秒

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／HTTP play 與隔離 Store.play
- **意圖**：防止A 寫入第 2 手。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/20 秒，指定 A 是第 2 手當手。
- **輸入**：E 時只由 A play(u(50),G,2,2)，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀。
- **預期輸出**：拒絕落子；首讀 in_progress、無勝者。
- **必須不變**：原棋步、兩席身分及原確認時間。
- **預期 Red**：A 寫入第 2 手或提前保存勝者。
- **需求依據**：FR-010、FR-005；API info、play、DB d2_game/d3_presence

#### C51 B 落子：A 年齡 30 秒、B 年齡 20 秒

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／HTTP play 與隔離 Store.play
- **意圖**：防止B 被當成返回者並寫入第 2 手。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/20 秒，指定 B 是第 2 手當手。
- **輸入**：E 時只由 B play(u(51),G,2,2)，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀。
- **預期輸出**：拒絕落子；首讀 in_progress、無勝者。
- **必須不變**：原棋步、兩席身分及原確認時間。
- **預期 Red**：B 被當成返回者並寫入第 2 手。
- **需求依據**：FR-010、FR-005；API info、play、DB d2_game/d3_presence

#### C52 B 落子：A 年齡 30 秒、B 年齡 30 秒

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／HTTP play 與隔離 Store.play
- **意圖**：防止拒絕後首讀仍 in_progress。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/30 秒，指定 B 是第 2 手當手。
- **輸入**：E 時只由 B play(u(52),G,2,2)，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀。
- **預期輸出**：拒絕落子；首讀 void、無勝者。
- **必須不變**：原棋步、兩席身分及原確認時間。
- **預期 Red**：拒絕後首讀仍 in_progress。
- **需求依據**：FR-010、FR-005；API info、play、DB d2_game/d3_presence

#### C53 A 離房：A 年齡 30 秒、B 年齡 4 秒

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP leave 與隔離 Store.leave
- **意圖**：防止A 被釋席。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/4 秒。
- **輸入**：E 時只由 A leave(u(53))，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀。
- **預期輸出**：403 RECONNECT_EXPIRED，兩席仍在；首讀 timeout B 勝。
- **必須不變**：原棋步、兩席身分及原確認時間。
- **預期 Red**：A 被釋席或拒絕後尚未保存 B 勝。
- **需求依據**：FR-010、FR-008、FR-016；API info、leave、DB d2_game/d3_presence

#### C54 B 離房：A 年齡 30 秒、B 年齡 4 秒

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP leave 與隔離 Store.leave
- **意圖**：防止B 離房將 B 的逾時勝改成 A 的認輸勝。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/4 秒。
- **輸入**：E 時只由 B leave(u(54))，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀。
- **預期輸出**：200、room=null，B 被釋席；首讀後 A 同步看見 B 勝；首讀 timeout B 勝。
- **必須不變**：原棋步、存續 A 的席位與時間。
- **預期 Red**：B 離房將 B 的逾時勝改成 A 的認輸勝。
- **需求依據**：FR-010、FR-008、FR-016；API info、leave、DB d2_game/d3_presence

#### C55 A 離房：A 年齡 30 秒、B 年齡 20 秒

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP leave 與隔離 Store.leave
- **意圖**：防止A 被釋席。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/20 秒。
- **輸入**：E 時只由 A leave(u(55))，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀。
- **預期輸出**：403 RECONNECT_EXPIRED，兩席仍在；首讀 in_progress、無勝者。
- **必須不變**：原棋步、兩席身分及原確認時間。
- **預期 Red**：A 被釋席或提前保存勝者。
- **需求依據**：FR-010、FR-008、FR-016；API info、leave、DB d2_game/d3_presence

#### C56 B 離房：A 年齡 30 秒、B 年齡 20 秒

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP leave 與隔離 Store.leave
- **意圖**：防止以 B 返回而裁成 B timeout 勝。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/20 秒。
- **輸入**：E 時只由 B leave(u(56))，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀。
- **預期輸出**：200、room=null，B 被釋席；首讀後 A 同步看見 A 勝；首讀 resignation A 勝。
- **必須不變**：原棋步、存續 A 的席位與時間。
- **預期 Red**：以 B 返回而裁成 B timeout 勝。
- **需求依據**：FR-010、FR-008、FR-016；API info、leave、DB d2_game/d3_presence

#### C57 A 離房：A 年齡 30 秒、B 年齡 30 秒

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP leave 與隔離 Store.leave
- **意圖**：防止首讀未作廢。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/30 秒。
- **輸入**：E 時只由 A leave(u(57))，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀。
- **預期輸出**：403 RECONNECT_EXPIRED，兩席仍在；首讀 void、無勝者。
- **必須不變**：原棋步、兩席身分及原確認時間。
- **預期 Red**：首讀未作廢或 A 被釋席。
- **需求依據**：FR-010、FR-008、FR-016；API info、leave、DB d2_game/d3_presence

#### C58 A 同步：A 年齡 30 秒、B 年齡 4 秒

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP sync 與隔離 Store.sync
- **意圖**：防止同步後 A 的時間被續期。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/4 秒。
- **輸入**：E 時只由 A sync()，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀。
- **預期輸出**：200、finished、youMemberId=A、canAct=false；首讀 timeout B 勝。
- **必須不變**：原棋步、兩席身分及原確認時間。
- **預期 Red**：同步後 A 的時間被續期或首讀尚未裁定。
- **需求依據**：FR-010、US2-4；API info、sync、DB d2_game/d3_presence

#### C59 B 同步：A 年齡 30 秒、B 年齡 4 秒

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP sync 與隔離 Store.sync
- **意圖**：防止B 看見自己勝但首讀無 timeout 裁定。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/4 秒。
- **輸入**：E 時只由 B sync()，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀。
- **預期輸出**：200、finished、youMemberId=B，可讀 B 勝；首讀 timeout B 勝。
- **必須不變**：原棋步、兩席身分、A 的原時間。
- **預期 Red**：B 看見自己勝但首讀無 timeout 裁定。
- **需求依據**：FR-010、US2-4；API info、sync、DB d2_game/d3_presence

#### C60 A 同步：A 年齡 30 秒、B 年齡 20 秒

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP sync 與隔離 Store.sync
- **意圖**：防止同步把 A 續期。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/20 秒。
- **輸入**：E 時只由 A sync()，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀、F3。
- **預期輸出**：200、paused、youMemberId=A、canAct=false；F3 顯示「等待重連」；首讀 in_progress、無勝者。
- **必須不變**：原棋步、兩席身分及原確認時間。
- **預期 Red**：同步把 A 續期或提前裁定勝負。
- **需求依據**：FR-010、US2-4；API info、sync、DB d2_game/d3_presence

#### C62 A 同步：A 年齡 30 秒、B 年齡 30 秒

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP sync 與隔離 Store.sync
- **意圖**：防止A 得到可操作身分。
- **前置條件**：已有一手棋局；使用期限共用前置，A/B 年齡為 30/30 秒。
- **輸入**：E 時只由 A sync()，另一房以相同身分與參數直接走 Store。
- **觀測通道**：HTTP 或 Store 命令回傳／拒絕、savedGame/moves/members 首讀、F3。
- **預期輸出**：200、finished、canAct=false；F3 顯示「對局作廢。雙方重連均已逾時」且鎖盤；首讀 void、無勝者。
- **必須不變**：原棋步、兩席身分及原確認時間。
- **預期 Red**：A 得到可操作身分或首讀未作廢。
- **需求依據**：FR-010、US2-4；API info、sync、DB d2_game/d3_presence

#### C61 B 在自己的期限內返回，對手已到期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP sync、Store.sync
- **意圖**：防止仍有期限的 B 返回後未取得逾時勝。
- **前置條件**：已有一手棋局；T+30 秒時 A/B 年齡為 30/20，依 C60 只由 A 同步看見等待。
- **輸入**：首讀等待且原時間後，在 T+35 秒由 B 原憑證 sync；隔離組同樣依序 Store.sync。
- **觀測通道**：200 RoomSnapshot、savedGame/moves/members 首讀。
- **預期輸出**：B 的原席看見 finished、timeout、winnerMemberId=B；B 的返回時間 T+35 秒。
- **必須不變**：A 的時間 T、原席、棋步。
- **預期 Red**：B 回來後仍 paused 或 A 時間被更新。
- **需求依據**：FR-010、US2-4；API sync、DB D3

#### C34/C75 跨重啟恢復原席與原期限

- **類型**：TDD Slice
- **介面／seam**：B3、D1～D3、F3／重啟後原頁 sync
- **意圖**：防止服務重啟重設原有重連期限。
- **前置條件**：各組已有一手棋局；HTTP 停止前記 R、G、兩席、盤、結果、原時間及原頁憑證。
- **輸入**：組一 A/B 在 T 確認，至 T+20 秒重啟後以兩原頁各重整一次。組二 A=T、B=T+10 秒，T+30 秒重啟後 A 先嘗試同步，再由 B 在 T+35 秒回原頁。組三雙席 T，T+30 秒重啟後以原頁 A 讀取。房外 C 只持原 K 嘗試 join(u(75),K,"小美")，及用自己的 Bearer sync。
- **觀測通道**：啟動前 Store 首讀、重啟後原頁與 HTTP 快照、Store 終局；第三頁入房拒絕。
- **預期輸出**：組一回原席、原盤、同 G 且 B 當手；組二 A 看見仍等待且不可操作，B 返回顯示 timeout、B 勝；組三顯示 void、無勝者；C 不能取得舊席或快照。
- **必須不變**：原棋步及原席識別，A 到期後不更新原時間。
- **預期 Red**：重啟後 A 得到新的 30 秒或 C 接管原席。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3、US2-4；API sync/join、UI §3.4

#### C71 逾期身分跨重啟僅讀終局

- **類型**：TDD Slice
- **介面／seam**：B3、B2、D2、D3／sync、play、leave
- **意圖**：防止已到期身分因重啟恢復操作能力。
- **前置條件**：已有一手棋局；A/B 年齡 30/4 時先由 C68 的定時路徑確認 timeout B 勝，停 HTTP 保留原庫。
- **輸入**：重啟後 A 先 sync，再以原憑證送 play(u(71),G,2,2) 及 leave(u(171))；令 A 曾是第 2 手合法當手。
- **觀測通道**：sync 快照、命令 Error、moves/members/savedGame。
- **預期輸出**：原 A 得 200、finished、B 勝、canAct=false；兩命令拒絕，不得寫入或釋席。
- **必須不變**：A 原時間、兩席、原棋步、B 勝。
- **預期 Red**：重啟後 play 增加棋子或 leave 釋放 A 席。
- **需求依據**：FR-010、FR-011、FR-016；API sync/moves/leave

#### C72-US2 暫離者非同步操作不視為返回

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／play、leave
- **意圖**：防止命令把暫離者當成已確認在線。
- **前置條件**：已有一手棋局；E=T+5 秒，A 年齡 5 秒且為第 2 手合法當手，B 年齡 1 秒；各操作獨立房。A/B 皆未到期。
- **輸入**：A play(u(72),G,2,2)，或 A leave(u(172))。另見 US3 C72-US3。
- **觀測通道**：首讀 savedGame、moves、members。
- **預期輸出**：play 409 GAME_PAUSED 且 in_progress，兩席時間原值；leave 200、認輸 B 勝，A 釋席，B 的時間原值。
- **必須不變**：原棋步；leave 後只對存續 B 斷言時間。
- **預期 Red**：落子遭拒但 A 時間變 E，或離房使 B 時間更新。
- **需求依據**：FR-008、FR-009、FR-010；API info、moves/leave、Store members

#### C45-US2 其他憑證取不到離房收據

- **類型**：TDD Slice
- **介面／seam**：B3、D1／leave
- **意圖**：防止他人重播原離房收據。
- **前置條件**：已有一手棋局，A 以 leave(u(45)) 完成離房，C 使用另一房的憑證。
- **輸入**：C 向 R 送 leave(u(45))。
- **觀測通道**：HTTP、members 與 savedGame。
- **預期輸出**：403 ROOM_FORBIDDEN，無 A 的 receipt。原憑證的重送見 C28/C29。
- **必須不變**：B 存續席及認輸 B 勝。
- **預期 Red**：C 拿到 A 首筆離房收據。
- **需求依據**：FR-016；API info、leave

#### C46 連四與認輸只提交一個終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／play、leave
- **意圖**：防止先確認的終局被競爭命令覆寫。
- **前置條件**：六手待勝棋局、兩席在線，A 為第 7 手當手；B 離房會判 A 勝但理由不同。
- **輸入**：分三房：A play(u(46),G,7,1) 首讀後 B leave(u(146))；反序，B 先離開並首讀後 A 下同一手；並行放行同兩命令，兩者完成後立即首讀。
- **觀測通道**：命令回應、每個有序案第一筆後及第二筆後的 savedGame/moves/members，並行案用雙回應與持久結果。
- **預期輸出**：落子先則七手、connect_four、A 勝，B 可離席而結果維持。離房先則六手、resignation、A 勝，後手拒絕。並行只接受上述兩個一致組合。
- **必須不變**：前六手、A 的原身分、有序組首個裁定。
- **預期 Red**：首讀 connect_four，B 離房後變 resignation。
- **需求依據**：FR-006、FR-008、FR-016；API info、moves/leave

#### C73/C74 逾時裁定與勝利手的時間順序

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／Store.play/assessRooms 與 HTTP 整合
- **意圖**：防止逾時評估與勝利手互相覆寫已確認結果。
- **前置條件**：三份六手待勝棋局，A 當手。到期者為 B（T），A 保持在線。隔離 Store 的有序組無排程，E=T+30 秒。
- **輸入**：組一在 T+4 秒先下 A play(u(73),G,7,1)，首讀後到 E 再 assessRooms。組二先到 E 呼叫評估並首讀，再由 A 送同一合法欄。組三在期限臨界重疊，兩個呼叫分別持門檻前的合法行棋時間（兩席仍在線的 T+4 秒）與 E 的評估時間；只在實作能保留相應時間與重疊時執行，另以 C48/C49 取期限先到的 HTTP 責任。
- **觀測通道**：隔離組在每個命令完成立即讀結果、棋步及時間；HTTP 組核對整合可見結果。
- **預期輸出**：組一保持七手、connect_four、A 勝；組二保存六手、timeout、A 勝，之後不收第 7 手。組三僅接受有依據且棋步一致的單一終局。
- **必須不變**：前六手及先確認的終局。
- **預期 Red**：先確認 timeout 後又出現第 7 手或改成 connect_four。
- **需求依據**：FR-006、FR-010、FR-016；API info、moves、plan B3

#### C35 一手後斷線、回原席及逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／對局、斷線與原頁重整
- **意圖**：防止暫離後的畫面與原身分結果不一致。
- **前置條件**：四個隔離的「已有一手棋局」來源，各用兩個真 HTTP 瀏覽器情境。A 先下一手欄 1，B 是下一手。
- **輸入**：
  1. 隔離 A 頁網路，Clock 推到 T+5 秒並讓在線 B 頁同步。嘗試在 B 頁使用第 2 欄。
  2. 在返回分支，保留 B 在線，T+20 秒恢復 A 原頁網路並重新整理。
  3. 在單席到期分支，A 維持斷線至 T+30 秒，B 在 T+26 秒已維持在線並於到點同步。
  4. 在雙逾期分支，另以兩席最後確認均為 T 的資料房隔離兩頁，T+30 秒後恢復並重整原 A 頁。
  5. 在認輸分支，兩頁在線時 A 點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：原瀏覽器的座位、狀態提示、確認棋盤與欄控制，及同步回應的原房/原席識別。
- **預期輸出**：
  1. B 見「等待重連」，一手原盤、沒有新棋，落子欄停用。
  2. A 見原席及一手盤，B 維持當手；B 可用合法欄，A 顯示對手回合。
  3. B 顯示小華獲勝與對手重連已逾時；棋盤鎖定。
  4. A 顯示「對局作廢。雙方重連均已逾時」；棋盤鎖定。
  5. B 顯示「小華獲勝。小明已認輸」並鎖盤。
- **必須不變**：各分支首顆棋仍在欄 1 底格；恢復分支原房、原席、已確認手數及當手不變。
- **預期 Red**：A 在期限內回到新席，或 B 頁在等待期間仍接受落子。
- **需求依據**：FR-008、FR-009、FR-010、FR-011、FR-015、SC-004、US2-1～US2-4；UI O3、§4–5；C79 畫面亦見 C28/C29、C60、C62。

### US3 在同一房間交換訊息

#### Seams

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 房內輸入及訊息清單、原頁重整 | F4、F3 | 發送者、順序、純文字、房外及格式回饋 | 保存交易與期限裁定寫入者 |
| POST messages | B4、D4 | HTTP 認證、格式、收據及可見發訊結果 | 與 online 排程同在時的裁定歸因 |
| GET messages | B4、D4 | 依權限讀回保存訊息、順序及跨重啟恢復 | 單獨證明 POST 寫入期限裁定 |
| Store.savedGame/moves/members、B3 sync | D2、D3、B3 | 首讀期限結果及棋步時間；sync 可驗原席恢復 | sync 可能另寫結果，必須在首讀之後或獨立資料房執行 |

**聊天期限共用取證**：沿用 US2 的 E 與 age 記法。以「已有兩筆訊息」建立資料，先記原棋步、席位、時間與序號清單。然後以 HTTP POST 為唯一玩家命令，收到回應立即用 Store.savedGame、moves、members 首讀，再用有資格原席 GET messages 讀訊息。雙席皆到期時仍以具有原房會籍者 GET，合約依會籍判讀取權；發送資格另依期限。期間不先做 B3 sync 或手動 assessRooms。online 定時處理能先行寫入，故此路徑的 Red 驗可見結果及首讀值，寫入歸因仍受風險限制。
#### C36 同房依序讀寫並保留棋局

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止房內訊息失去原順序、作者或改動棋局。
- **前置條件**：三個獨立資料房：小明小華雙席房、已有一手棋局、六手待勝棋局由 A 下第七手欄 1 確認連四；各組兩席仍具發訊資格。
- **輸入**：A send(u(36),"你好")，B send(u(136),"輪到你了")，A/B 分別 list。
- **觀測通道**：兩個 200 receipt.message、雙方 MessageList、moves/savedGame；對局房比較確認回應的 game。
- **預期輸出**：各房序號恰為 1、2，暱稱與 senderMemberId 依序小明 A、小華 B，原文完全相同。對局房仍為原盤、第 2 手 B，終局房仍是原 connect_four、A 勝。
- **必須不變**：原棋步、回合、結果；等候房仍未開局。
- **預期 Red**：兩頁順序相反，或發訊之後多一手。
- **需求依據**：FR-012、FR-015、FR-016、US3-1；API POST/GET messages、DB D4

#### C37 跨房讀寫各自拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、F4／GET 與 POST messages
- **意圖**：防止合法的另一房憑證存取本房訊息。
- **前置條件**：已有兩筆訊息；C 使用無 R 會籍的訪客憑證或另一房有效席位憑證。
- **輸入**：分別執行 C list、C send(u(37),"外房") 指向 R，獨立請求；第三頁交付拒絕。
- **觀測通道**：HTTP Error、成員 GET messages、F4。
- **預期輸出**：讀寫均 403 ROOM_FORBIDDEN，完整回應無 R 訊息、房間狀態或收據；第三頁提示「僅房內玩家可讀取或傳送訊息」。
- **必須不變**：原訊息清單、順序和作者。
- **預期 Red**：房外 GET 讀到一則或 POST 新增「外房」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2；API messages、UI §4–5；含 C43 的 B4 讀寫

#### C38 訊息空白與碼位界線

- **類型**：TDD Slice
- **介面／seam**：B4、F4、D4／send、list
- **意圖**：防止不合規訊息保存或上限以錯誤單位計算。
- **前置條件**：已有兩筆訊息；各資料獨立。
- **輸入**：A send(u(38),文字)，依序使用兩個空格、99 個「好」、100 個「好」、101 個「好」、99 個「好」後接 U+1F642（100 碼位）、100 個「好」後接 U+1F642（101 碼位）；拒絕組於 F4 輸入並按傳送。
- **觀測通道**：HTTP 回應、成員 GET、F4 錯誤與草稿。
- **預期輸出**：空格組 400 MESSAGE_BLANK；兩個 101 組 400 MESSAGE_TOO_LONG；99 與兩個 100 組 200，只新增序號 3 的原文字。空白及超長在畫面顯示「請輸入訊息」及「訊息最多 100 字」，保留草稿。
- **必須不變**：原兩筆在所有組中保持；拒絕組總數仍 2。
- **預期 Red**：100 碼位含非 BMP 被拒，或純空白保存成第 3 筆。
- **需求依據**：FR-013、US3-2；API POST messages、UI §5；含 C78

#### C40 訊息依操作 ID 保持唯一與順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／send、list
- **意圖**：防止重送多寫或並行序號相撞。
- **前置條件**：已有兩筆訊息，各組獨立。
- **輸入**：重送組 A send(u(40),"第三則") 成功後沿用同 body 重送；並行組 A send(u(40),"小明同時發")、B send(u(140),"小華同時發") 同時送出，完成後兩席 list。
- **觀測通道**：HTTP receipt.message 與雙方 MessageList。
- **預期輸出**：重送相同收據，僅新增序號 3 一則；並行兩個 200、各保存一次，序號集合恰為 3、4，雙方完全同序，文字與作者依各收據對應。
- **必須不變**：前兩筆及次序。
- **預期 Red**：第三則保存兩次或並行兩筆共用序號。
- **需求依據**：FR-012、FR-016；API info/messages、DB D4

#### C44-US3 發訊改輸入觸發收據衝突

- **類型**：TDD Slice
- **介面／seam**：B4、D4／send、list
- **意圖**：防止同一憑證與 ID 改內容仍新增訊息。
- **前置條件**：已有兩筆訊息。
- **輸入**：A send(u(44),"第三則") 成功後 A send(u(44),"改成另一則")。
- **觀測通道**：兩筆回應、雙方 GET messages、moves/savedGame。
- **預期輸出**：第二筆 409 OPERATION_CONFLICT，清單只有原兩筆與序號 3「第三則」；原收據可原樣重播。
- **必須不變**：原棋步及已確認清單。
- **預期 Red**：回 409 但 GET 讀到「改成另一則」。
- **需求依據**：FR-016；API info、messages、DB D1/D4

#### C41 同庫重啟保留已確認訊息及棋步

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D4／list 與 sync
- **意圖**：防止重啟後聊天或棋盤只留部分資料。
- **前置條件**：已有兩筆訊息，兩席仍在期限內。
- **輸入**：停 HTTP，Clock=T+20 秒，使用原庫重啟，A/B 以原憑證先 GET messages，再各自 POST sync。
- **觀測通道**：重啟前後 B4 list、B3 原席快照。
- **預期輸出**：兩份 list 均為順序 1 小明「你好」、2 小華「輪到你了」，作者 ID 相同；原 room.id、youMemberId、G 復原，兩頁一手欄 1 底格及原下一手。
- **必須不變**：房間、席 ID、棋步、手數及訊息序列。
- **預期 Red**：重啟後 GET 空清單或順序顛倒。
- **需求依據**：FR-011、FR-015、SC-004、US3-1；API messages/sync、DB D4

#### C72-US3 暫離發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D2～D4／send、list
- **意圖**：防止暫離玩家藉聊天延長期限。
- **前置條件**：已有兩筆訊息；E=T+5 秒，A/B 年齡 5/1。
- **輸入**：A send(u(72),"還在嗎")。
- **觀測通道**：HTTP、Store 首讀、B 的 GET messages。
- **預期輸出**：200，只新增序號 3 的 A 訊息「還在嗎」，savedGame 仍 in_progress。
- **必須不變**：雙席原時間、棋步及原兩筆聊天。
- **預期 Red**：訊息成功但 A 的 lastSeenAt 成為 E。
- **需求依據**：FR-010、FR-012；API info/POST messages、DB D3/D4

#### C76 讀取訊息維持業務唯讀

- **類型**：TDD Slice
- **介面／seam**：B4、D2～D4／GET messages
- **意圖**：防止讀訊息更新最後在線或裁定。
- **前置條件**：已有兩筆訊息；觀測 E=T+30 秒，A/B 年齡 30/4。初始讀保存結果、房內位置與兩席時間。
- **輸入**：以 B list 單獨讀取原房訊息一次。
- **觀測通道**：GET 回應；前後以 Store 比較 members、moves、savedGame。
- **預期輸出**：200，序號 1、2 和作者與原文完整；若具獨立時序證據，棋局及兩席時間都無 GET 副作用。排程寫入無法排除時只判 GET 合法回傳及訊息順序。
- **必須不變**：原訊息與棋步；可證明無其他寫者時另比對原裁定及原時間。
- **預期 Red**：隔離可歸因時 B 的時間變 E 或 GET 寫出 timeout。
- **需求依據**：FR-010、FR-012、FR-015；API GET messages、DB D3/D4

#### C63 A 發訊：A 年齡 30 秒、B 年齡 4 秒

- **類型**：TDD Slice
- **介面／seam**：B4、D2～D4／POST messages 與首讀
- **意圖**：防止期限到了但發訊回應與持久結果不符。
- **前置條件**：已有兩筆訊息；E 時 A/B 年齡 30/4 秒，沿用聊天期限取證前置。
- **輸入**：A send(u(63),"期限測試")。
- **觀測通道**：HTTP、savedGame/moves/members 首讀；原席 GET 訊息。
- **預期輸出**：403 RECONNECT_EXPIRED，無新增；首讀 timeout B 勝。成功組的 receipt.message 為 B 原 ID、小華、序號 3、原文「期限測試」。
- **必須不變**：兩席原時間、原棋步、原訊息 1、2。
- **預期 Red**：A 被拒但首讀仍 in_progress，或看到第 3 筆。
- **需求依據**：FR-010、FR-012、FR-016；API info/POST messages、DB D2～D4

#### C64 B 發訊：A 年齡 30 秒、B 年齡 4 秒

- **類型**：TDD Slice
- **介面／seam**：B4、D2～D4／POST messages 與首讀
- **意圖**：防止期限到了但發訊回應與持久結果不符。
- **前置條件**：已有兩筆訊息；E 時 A/B 年齡 30/4 秒，沿用聊天期限取證前置。
- **輸入**：B send(u(64),"期限測試")。
- **觀測通道**：HTTP、savedGame/moves/members 首讀；原席 GET 訊息。
- **預期輸出**：200，只新增 B 的序號 3 訊息；首讀 timeout B 勝。成功組的 receipt.message 為 B 原 ID、小華、序號 3、原文「期限測試」。
- **必須不變**：兩席原時間、原棋步、原訊息 1、2。
- **預期 Red**：B 訊息已保存但尚無 B 的 timeout 勝。
- **需求依據**：FR-010、FR-012、FR-016；API info/POST messages、DB D2～D4

#### C65 A 發訊：A 年齡 30 秒、B 年齡 20 秒

- **類型**：TDD Slice
- **介面／seam**：B4、D2～D4／POST messages 與首讀
- **意圖**：防止期限到了但發訊回應與持久結果不符。
- **前置條件**：已有兩筆訊息；E 時 A/B 年齡 30/20 秒，沿用聊天期限取證前置。
- **輸入**：A send(u(65),"期限測試")。
- **觀測通道**：HTTP、savedGame/moves/members 首讀；原席 GET 訊息。
- **預期輸出**：403 RECONNECT_EXPIRED，無新增；首讀 in_progress，無勝者。成功組的 receipt.message 為 B 原 ID、小華、序號 3、原文「期限測試」。
- **必須不變**：兩席原時間、原棋步、原訊息 1、2。
- **預期 Red**：A 的被拒訊息被寫成第 3 筆。
- **需求依據**：FR-010、FR-012、FR-016；API info/POST messages、DB D2～D4

#### C66 B 發訊：A 年齡 30 秒、B 年齡 20 秒

- **類型**：TDD Slice
- **介面／seam**：B4、D2～D4／POST messages 與首讀
- **意圖**：防止期限到了但發訊回應與持久結果不符。
- **前置條件**：已有兩筆訊息；E 時 A/B 年齡 30/20 秒，沿用聊天期限取證前置。
- **輸入**：B send(u(66),"期限測試")。
- **觀測通道**：HTTP、savedGame/moves/members 首讀；原席 GET 訊息。
- **預期輸出**：200，只新增 B 的序號 3 訊息；首讀 in_progress，無勝者。成功組的 receipt.message 為 B 原 ID、小華、序號 3、原文「期限測試」。
- **必須不變**：兩席原時間、原棋步、原訊息 1、2。
- **預期 Red**：B 被當成返回者，時間更新且提前獲勝。
- **需求依據**：FR-010、FR-012、FR-016；API info/POST messages、DB D2～D4

#### C67 A 發訊：A 年齡 30 秒、B 年齡 30 秒

- **類型**：TDD Slice
- **介面／seam**：B4、D2～D4／POST messages 與首讀
- **意圖**：防止期限到了但發訊回應與持久結果不符。
- **前置條件**：已有兩筆訊息；E 時 A/B 年齡 30/30 秒，沿用聊天期限取證前置。
- **輸入**：A send(u(67),"期限測試")。
- **觀測通道**：HTTP、savedGame/moves/members 首讀；原席 GET 訊息。
- **預期輸出**：403 RECONNECT_EXPIRED，無新增；首讀 void，無勝者。成功組的 receipt.message 為 B 原 ID、小華、序號 3、原文「期限測試」。
- **必須不變**：兩席原時間、原棋步、原訊息 1、2。
- **預期 Red**：回應拒絕但尚未保存 void。
- **需求依據**：FR-010、FR-012、FR-016；API info/POST messages、DB D2～D4

#### C42 兩位玩家與房外訪客驗證聊天

- **類型**：Acceptance Journey
- **介面／seam**：F2～F4、B3、B4／兩房內頁與一房外頁
- **意圖**：防止原頁重整後訊息順序或房內外隔離失效。
- **前置條件**：已有一手棋局，兩個獨立房內頁，第三頁 C 只有房碼；兩房內頁保持在線。
- **輸入**：
  1. A 在聊天輸入「你好」並傳送；待兩頁確認。
  2. B 輸入「輪到你了」並傳送。
  3. 第三頁以原訪客身分開啟同房聊天讀取並嘗試傳「外房」。
  4. 原 A 頁重新整理並恢復原座位。
- **觀測通道**：兩頁 F4 的訊息清單、作者、內容，第三頁提示，F2 棋盤及回合。
- **預期輸出**：
  1. 兩房內頁只看到小明「你好」。
  2. 兩頁同序顯示小明「你好」、小華「輪到你了」。
  3. C 顯示「僅房內玩家可讀取或傳送訊息」，看見 0 則該房訊息；其他兩頁仍只有原兩筆。
  4. A 的原頁回到同房同席，看到原兩筆同作者及次序；雙頁都是首手欄 1 底格，B 當手。
- **必須不變**：一手盤與回合保持；步驟 2 後的原兩筆內容及順序保持。
- **預期 Red**：重整後順序反轉或第三頁顯示任一房內訊息。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2；UI O4、§4–5。C78 的格式與房外回饋同見 C37、C38。
#### C39 標記符號以純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4、B4／聊天輸入與清單
- **意圖**：防止訊息文字被解析為標記。
- **前置條件**：已有兩筆訊息、雙方房內頁在線。
- **輸入**：A 輸入並傳送「<b>將軍</b>」。
- **觀測通道**：HTTP receipt.message、GET messages、B 的聊天區文字節點與元素。
- **預期輸出**：序號 3 原文逐字等於「<b>將軍</b>」，B 看見完整符號及文字，訊息內容沒有由輸入生成的 b 元素。
- **必須不變**：原先兩筆與順序。
- **預期 Red**：清單只顯示粗體「將軍」，缺少原符號。
- **需求依據**：FR-014、US3-3；API POST messages、UI §5


## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 |
| --- | --- | --- | --- |
| NFR-001 | 本機前景雙頁從成功確認到對手可見新盤及回合 ≤ 2 秒 | 實際瀏覽器與服務的獨立時間量測，每次量測直接檢查門檻 | C27 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | C01、C02、C05、C23 |
| FR-002 | US1 | C02～C04、C06、C10 |
| FR-003 | US1 | C07、C08、C23 |
| FR-004 | US1 | C11、C12、C23、C24、C26 |
| FR-005 | US1、US2 | C11～C16、C18、C22、C23、C31/C32/C69、C48～C52 |
| FR-006 | US1、US2 | C16、C19～C23、C30、C46、C73/C74 |
| FR-007 | US1 | C03、C09、C10 |
| FR-008 | US2 | C28/C29、C30、C35、C46、C53～C57、C72-US2 |
| FR-009 | US2 | C31/C32/C69、C35、C68、C72-US2 |
| FR-010 | US2、US3 | C28/C29、C30、C31/C32/C69、C33、C34/C75、C35、C48～C68、C70～C74、C76 |
| FR-011 | US2、US3 | C33、C34/C75、C35、C41、C71 |
| FR-012 | US3 | C36、C40、C42、C64、C66、C72-US3、C76 |
| FR-013 | US3 | C37、C38、C42 |
| FR-014 | US3 | C39 |
| FR-015 | US1～US3 | C01、C02、C22、C33～C36、C41、C42、C76 |
| FR-016 | US1～US3 | C04～C06、C08、C17、C18、C28/C29、C30、C37、C40、C43～C46、C53～C57、C63～C67、C71、C73/C74 |
| FR-017 | US1 | C25 |
| FR-018 | US1 | C26 |
| NFR-001、SC-002 | US1 | C27 |
| SC-001 | US1 | C23 |
| SC-003 | US1 | C17 |
| SC-004 | US2、US3 | C33、C34/C75、C35、C41、C42 |
| SC-005 | US3 | C37、C42 |

US1-1～US1-8 依序對應 C23、C03、C08、C24、C12～C16、C19～C23、C09/C10、C25/C26。US2-1～US2-4 對應 C35 各分支及 C28/C29、C31/C32/C69、C34/C75、C58～C62。US3-1～US3-3 對應 C42、C37/C38、C39。

FR-017、FR-018、SC-001 及 NFR-001／SC-002 的直接斷言屬前端組，單獨的 HTTP 無法量測頁面狀態與樣式。FR-007 的實際釋位、準備清除與閉房查證在後端組，已選前端回饋僅查失效提示。FR-016 與 SC-003 的持久競合及收據由後端與資料組取證，前端驗使用者可見的單次落子與鎖定。

## 風險與未涵蓋

- **期限裁定的寫入者**：C48～C62、C63～C67 的 HTTP 保護驗傳輸、原 Bearer 授權及可見結果。online profile 的排程可能在目標 HTTP 命令之前或返回與首讀之間寫入裁定，注入 Clock 只改業務時間。落子、離房與同步另外保留 C48～C62 相同角色的隔離 Store 案。要用來歸因，需核對相應 tokenHash、時間用法、交易提交與隔離容器生命週期。服務有同名授權方法宣告但缺獨立組裝證據。領域只判規則，`assessRooms` 是另一個寫者，公開 SELECT 及 GET 只取證。聊天沒有已宣告的等效 Store 或服務命令，需公開排程控制或可獨立辨識寫入者與順序的證據。C76 同樣受排程干擾，缺隔離時只能判回傳內容、順序及有無未授權資料。
- **狀態與最後確認時間的觀測界線**：`savedGame` 讀棋局裁定，`members` 只讀有效席位。C50/C51/C55/C60/C65/C66 首讀的 in_progress 證明尚無終局，等待由 B3/F3 的獨立讀取情境取證。C69 的暫停落盤狀態缺純讀公開 API，後續 sync 可自行判定暫停。C72 離房後的歷史成員時間未涵蓋。
- **真正定時觸發與重啟**：C68/C69/C70 刻意直接呼叫 `assessRooms(Clock)` 或對照領域門檻。排程啟用及對注入時鐘的使用待實作環境核對。C34/C75/C71 容許背景評估先於重啟後首個 HTTP 請求，證據限恢復可見結果及舊身分約束。
- **競合與回滾**：C46 與 C73/C74 有序組以首個命令完成後的持久讀取固定先後。並行僅斷言結果屬合約可接受集合，單獨歸因沿用隔離案。C73/C74 若缺跨越時間門檻的公開執行控制，保留有序組及可安排的並行不變量。C47 指定提交點錯誤排除，C44/C73 與終局比對仍無法證明指定故障點的完整回滾。
- **資料與前端能力**：D4 沒有已宣告的直接公開存取方法，C41 用 B4 GET 與 B3 跨重啟取證。指定的第二種先手抽籤輸入按 Store.ready 規劃，測試環境的 HTTP 摘錄只固定一種。前端狀態模組公開宣告、測試 npm scripts 及可運行應用待實作。C25 對既有同機與人機僅驗選案指定的一輪，舊規則與智能對手細節沒有完整來源。API 缺少部分操作競合的單一拒絕優先序時，案例斷言拒絕及持久效果，例如 C49 的合法當手也不能在期限到點後寫棋步。

