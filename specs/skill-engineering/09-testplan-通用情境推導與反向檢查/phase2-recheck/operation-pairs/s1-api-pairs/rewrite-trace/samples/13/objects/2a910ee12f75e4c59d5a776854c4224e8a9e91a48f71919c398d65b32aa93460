# 測試計劃：四子棋線上雙人對戰

## 測試範疇

- **納入**：FR-001 至 FR-018、NFR-001、SC-001 至 SC-005。
- **不納入**：spec 的 Out of Scope 禁用線上技能，首版排除公開配對、會員、排行、再戰、單方重開、跨裝置接管及歷史清單。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1/O5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom | US1、US2 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml online_rooms、online_room_members、online_operation_receipts | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml online_games、online_moves | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml online_room_presence | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml online_messages | US3 | 後端測試 |

## 測試組

| 測試組 | 介面 | 層級與工具 | 測試命令 |
| --- | --- | --- | --- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | 資料層及 HTTP，JUnit 5、Spring Boot Test、Testcontainers MySQL | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 使用者操作 | `npm --prefix connect-four/frontend run test:e2e` |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房間、棋局與同步 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 驗證已有棋步的對局與座位 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用房間、座位及已驗證的到期控制 |

## 環境

- **資料庫**：每案及每組獨立參數使用空的已遷移 MySQL 8.4 `connect_four_test`。重啟保持同一容器及資料。獨立資料層測試在遷移完成後關閉 online context，再使用 MySQL，不啟動背景排程。依 research §3–4。
- **時間**：T 固定為 2026-12-13T00:00:00Z，未指定時間均於 T。秒數相對 T，精度微秒；效能用真實經過時間。兩頁前景、連線且沒有人工延遲。
- **身分與亂數**：小明 A、小華 B、小美 C、阿仁 D；各用獨立原分頁 Bearer，重整保留。資料層直接輸入 UUID（尾碼 901 房、902 A、903 B、904 C）及 32 bytes 重複的 01、02、03 身分雜湊，操作 requestHash 用 32 bytes 重複的操作 ID 末兩個十進字元所代表的十六進位。固定 A 先手，另外以 B 先手驗證同等開局。真實瀏覽器若未固定，依已顯示的先手與後手映射 A、B。
- **頁面**：兩個隔離 Chromium BrowserContext，本機驗收前後端使用 5194、8194。時間邊界由服務的業務時鐘控制，延遲案例只延遲指定快照。期限案例逐一放行指定的同步，在觀察該時點前不放行後續分頁同步；線上排程的歸因限制見「風險與未涵蓋」。

## 測試案例

### 比對方式

等於、同一與不變指欄位逐值相等且陣列順序相同。恰好指只有列出的項目。不含指整個指定回應未揭露，空清單為 []，空識別為 null。鎖盤指七欄皆不可落子。座標以（欄、列）表示，左起欄 1，底列 1。保存值以前後公開讀取對照。首讀是目標命令正常返回或拒絕後的第一組公開唯讀觀測，先於同步、重播或後續寫入。順序以已收到的回應或已完成的讀取為分隔。
create 與 join 分別指 POST /api/online/rooms 與 POST /api/online/rooms/join；其他 HTTP 簡寫均以 /api/online/rooms/{roomId}/ 加上端點名稱，除 GET messages 外均為 POST。ID n 指 UUID 前綴 00000000-0000-4000-8000- 加十二位 n，重播使用原憑證和原請求。move(n,c,id) 指原 gameId、turnNumber n、columnNumber c 及 operationId id。未另寫 body 的 sync 無 body。正式生成的房碼、局及席位識別只取自建立回應。

### US1 與朋友從建房玩到終局

#### Seams

| 介面 | 公開 seam（最早可用） | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D1 | OnlineRoomStore.registerRoom、joinRoom、ready、members（DB-01 至 DB-03，依 research §3 公開宣告規劃） | 房席、收據及準備讀回 | HTTP 授權接線 |
| D2 | OnlineRoomStore.play、moves、savedGame（DB-04） | 棋步、勝方讀回及同手唯一 | 畫面回合 |
| B1 | create、join、ready（BE-01 至 BE-05） | 配位、開局及錯誤 | 介面可操作性 |
| B2 | moves（BE-07 起） | 回合、非法落子、棋局結果 | 用戶端晚到回應 |
| B3 | sync、leave（BE-06、BE-15） | 快照一致、離房 | 瀏覽器同步速度 |
| F1、F2 | 模式選單、等候、棋盤（FE-01 起） | 回合、視覺、兩頁可玩 | 資料寫入者 |

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 資料房 | DATA01，小明 A | registerRoom(房901, DATA01, 席902, 小明, 原雜湊, ID11, 請求雜湊, T) | US1 DB-01 之後 |
| 資料雙席 | A、B | 資料房，joinRoom(DATA01, 席903, 小華, 原雜湊, ID12, 請求雜湊, T) | US1 DB-02 之後 |
| 資料空局 | A 先手 | 資料雙席，A、B 依序 ready(原房, 各原雜湊, ID13及14, 請求雜湊, T, A先手) | US1 DB-03 之後 |
| 單席 | 小明 A | create ID1、nickname 小明 | US1 BE-01 之後 |
| 雙席 | A 與小華 B | 單席，join ID2、nickname 小華及回應 code | US1 BE-02 之後 |
| 空局 | A 先手 | 雙席，A ready ID3、B ready ID4 | US1 BE-05 之後 |
| 一手局 | A 在（1,1），輪 B | 空局，A move(1,1,5) | US1 BE-07 之後 |
| 雙頁一手局 | 頁面 A 先下欄 1 | 依 FE-01 步驟 1–3，然後 A 選欄 1 | US1 FE-01 之後 |

依 research §2–4 與公開宣告，HTTP create／join／ready／moves、同義 Service 與 Store.registerRoom／joinRoom／ready／play 是命令候選。Service 的獨立接線未獲證實。Store.createRoom／addMember／createGame／addMove 與領域 play／snapshot 缺少原身分、收據或完整提交保障。members／savedGame／moves 可唯讀取證；sync 與重播可能補寫。BE-01、BE-02、BE-05、BE-07 在後續命令前首讀，DB-02 至 DB-04 另驗併發唯一性。

#### DB-01 建房收據可重取

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止重送另配一席
- **前置條件**：環境「資料庫、時間、身分與亂數」
- **輸入**：A 以房901、DATA01、席902、暱稱小明、原雜湊、ID11 與請求雜湊、T 提交兩次
- **觀測通道**：首次回傳及重送回傳後各讀 members(房901)，首讀先於重送
- **預期輸出**：首次回傳即保存唯一 A 席；重送回相同房、席及收據
- **必須不變**：首建後原房與席不變
- **預期 Red**：首次回傳成功但 members 為空，重送後才出現 A
- **需求依據**：FR-001、FR-015、FR-016

#### DB-02 准入互斥

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.joinRoom、members
- **意圖**：防止最後空席分配兩次
- **前置條件**：Fixture「資料房」
- **輸入**：B 席903、C 席904，暱稱小華、小美，原雜湊、ID12/15 與請求雜湊，T 並行加入 DATA01；另用只有 B 的獨立組
- **觀測通道**：回傳與 members(房901)
- **預期輸出**：並行組恰好一方取得准入，兩席恰好是 A 與准入回傳的成員；單獨 B 組取得准入且恰好 A、B 兩席
- **必須不變**：A 原席不變
- **預期 Red**：並行組兩者均取得准入，或成員讀回出現第三個有效席位
- **需求依據**：FR-002、FR-016、US1-2

#### DB-03 準備只開一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.ready、savedGame
- **意圖**：防止同時準備多開一局
- **前置條件**：Fixture「資料雙席」
- **輸入**：A、B 並送原房、原雜湊、ID13/14、請求雜湊、T、A 先手；重播 B
- **觀測通道**：並行呼叫皆完成後先讀 savedGame，再重播 B 並再次讀取
- **預期輸出**：首次開局回傳與 savedGame 同局，A 先手、棋步空；重播原收據，讀回同局
- **必須不變**：重播前後原局不變
- **預期 Red**：重播後局 ID 改變
- **需求依據**：FR-003、FR-016、US1-3

#### DB-04 同手只存一棋

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.play、moves、savedGame
- **意圖**：防止同時重送重複保存棋步
- **前置條件**：Fixture「資料空局」
- **輸入**：A 以原房、原雜湊、ID16、請求雜湊、原局、手1、欄1、T 並送兩次
- **觀測通道**：回傳、moves(原局)、savedGame(原房)
- **預期輸出**：同收據，恰好保存手1欄1，輪 B
- **必須不變**：原先手及局不變
- **預期 Red**：保存兩手
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建房

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止重送另建房
- **前置條件**：環境「資料庫、身分與亂數」
- **輸入**：A 送 ID1、nickname 小明兩次
- **觀測通道**：HTTP 回應；首次回應後、重送前首讀 members(首回 room.id)
- **預期輸出**：首次 201，首讀恰好一席且為首回原席；重送 201，房碼、席及 receipt 相同
- **必須不變**：首次取得的房與席不變
- **預期 Red**：首次回 201 但首讀無 A，重送後才出現
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 加入

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止重播加入另占席
- **前置條件**：Fixture「單席」
- **輸入**：B 送 ID2、原 code、nickname 小華兩次
- **觀測通道**：HTTP 回應；首次回應後、重送前首讀 members(原房)
- **預期輸出**：首次 201 且首讀恰好 A、B 原席；重送 201 且 B 收據相同
- **必須不變**：原房與 A 席不變
- **預期 Red**：首次回應給 B 席，但首讀仍只有 A
- **需求依據**：FR-001、FR-016、US1-1

#### BE-03 房滿

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止無可用房席時被加入
- **前置條件**：Fixture「雙席」
- **輸入**：C 送 ID10、nickname 小美、原 code
- **觀測通道**：HTTP 回應、members 首讀
- **預期輸出**：409 / ROOM_FULL，有拒絕原因
- **必須不變**：既有房席不變
- **預期 Red**：回應 201
- **需求依據**：FR-002、US1-2

#### BE-04 房碼不存在

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止無可用房席時被加入
- **前置條件**：Fixture「單席」
- **輸入**：C 送 ID10、nickname 小美、空庫未配置的 UNKNOWN01
- **觀測通道**：HTTP 回應、members 首讀
- **預期輸出**：404 / ROOM_NOT_FOUND，有拒絕原因
- **必須不變**：既有房席不變
- **預期 Red**：回應 201
- **需求依據**：FR-002、US1-2

#### BE-05 雙方準備

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止準備重送重置棋局
- **前置條件**：Fixture「雙席」
- **輸入**：A ID3、B ID4，B 再重送 ID4 及新 ID24；獨立房另驗 B 先手
- **觀測通道**：各次 HTTP 回應；A 準備後首讀 members、savedGame；B 首次準備後、重送前再讀 savedGame
- **預期輸出**：A 準備後僅 A ready=true 且無局；B 首次準備即回 200、0 手空盤，首讀保存同局及該組指定的先手；重播原收據，新 ID 不另開局
- **必須不變**：首次開局的局與先手保留
- **預期 Red**：B 首回有局但重送前 savedGame 為空
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 同步開局

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止雙席看到不同回合
- **前置條件**：Fixture「空局」
- **輸入**：A、B 各 POST sync
- **觀測通道**：回應
- **預期輸出**：200、共同原局及盤；moveCount=0、turnNumber=1、currentMemberId=A、youMemberId 為各自原席
- **必須不變**：原盤不變
- **預期 Red**：兩席 currentMemberId 不同
- **需求依據**：FR-003、FR-004、US1-3

#### BE-07 合法落子

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止首手落點不在底列
- **前置條件**：Fixture「空局」
- **輸入**：A move(1,1,5)
- **觀測通道**：回應、先讀 moves，再雙方 sync
- **預期輸出**：200；首讀 moves 恰好手1欄1；回應（1,1）為 A 色，其餘空、moveCount=1、turnNumber=2、輪 B；後續同步雙方同盤
- **必須不變**：局與先手不變
- **預期 Red**：回應顯示手1，但首讀尚無棋步
- **需求依據**：FR-004、FR-005、US1-4

#### BE-08 錯玩家

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止接受錯玩家的落子
- **前置條件**：Fixture「空局」
- **輸入**：B move(1,1,40)
- **觀測通道**：回應、savedGame 及 moves 首讀，後續 sync
- **預期輸出**：409 / WRONG_TURN
- **必須不變**：原棋步、盤面、moveCount、結果勝方均保留
- **預期 Red**：保存額外棋步
- **需求依據**：FR-005、US1-5

#### BE-09 錯手數

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止接受錯手數的落子
- **前置條件**：Fixture「一手局」
- **輸入**：B move(1,1,40)
- **觀測通道**：回應、savedGame 及 moves 首讀，後續 sync
- **預期輸出**：409 / STALE_TURN
- **必須不變**：原棋步、盤面、moveCount、結果勝方均保留
- **預期 Red**：保存額外棋步
- **需求依據**：FR-005、US1-5

#### BE-10 滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止接受滿欄的落子
- **前置條件**：Fixture「空局」；雙方交替欄3六手，ID31–36
- **輸入**：A move(7,3,40)
- **觀測通道**：回應、savedGame 及 moves 首讀，後續 sync
- **預期輸出**：409 / COLUMN_FULL
- **必須不變**：原棋步、盤面、moveCount、結果勝方均保留
- **預期 Red**：保存額外棋步
- **需求依據**：FR-005、US1-5

#### BE-11 欄位越界

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止接受欄位越界的落子
- **前置條件**：Fixture「空局」
- **輸入**：A 各獨立送 move(1,0,40)、move(1,8,40)
- **觀測通道**：回應、savedGame 及 moves 首讀，後續 sync
- **預期輸出**：400 / INVALID_COLUMN
- **必須不變**：原棋步、盤面、moveCount、結果勝方均保留
- **預期 Red**：保存額外棋步
- **需求依據**：FR-005、US1-5

#### BE-12 已終局

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止接受已終局的落子
- **前置條件**：Fixture「空局」；交替欄1,2,1,2,1,2,1，ID31–37
- **輸入**：B move(8,2,40)
- **觀測通道**：回應、savedGame 及 moves 首讀，後續 sync
- **預期輸出**：409 / GAME_FINISHED
- **必須不變**：原棋步、盤面、moveCount、結果勝方均保留
- **預期 Red**：保存額外棋步
- **需求依據**：FR-005、US1-5

#### BE-13 橫直與斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止錯判橫直與斜向連四
- **前置條件**：Fixture「空局」
- **輸入**：每組獨立，A、B 輪流 move(序號,欄,100加序號)，欄序 1,2,1,2,1,2,1；1,1,2,2,3,3,4；2,7,4,4,3,2,3,5,7,3,2,2；3,2,4,4,3,3,4,1,6,4,4,2
- **觀測通道**：逐手回應、savedGame 首讀及雙方 sync
- **預期輸出**：末手前 in_progress，末手 前兩組 A 第7手勝，後兩組 B 第12手勝；均 connect_four；終局 currentMemberId 及 turnNumber 為 null
- **必須不變**：原局與先手不變
- **預期 Red**：終局分類或勝方與指定值不同
- **需求依據**：FR-006、FR-015、US1-6

#### BE-14 滿盤終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止錯判滿盤終局
- **前置條件**：Fixture「空局」
- **輸入**：每組獨立，A、B 輪流 move(序號,欄,100加序號)，欄序 1,2,7,4,5,6,7,1,1,1,5,7,6,3,1,3,2,1,7,6,6,6,2,4,6,5,2,2,4,2,7,7,4,3,4,4,3,3,3,5,5,5；6,6,6,6,5,1,6,1,7,7,1,7,1,3,2,2,1,1,3,7,5,3,2,4,4,4,6,5,7,7,4,3,4,3,4,2,3,5,2,5,2,5
- **觀測通道**：逐手回應、savedGame 首讀及雙方 sync
- **預期輸出**：末手前 in_progress，末手 第一組第42手 draw、勝方 null，第二組第42手 connect_four、B 勝；終局 currentMemberId 及 turnNumber 為 null
- **必須不變**：原局與先手不變
- **預期 Red**：終局分類或勝方與指定值不同
- **需求依據**：FR-006、FR-015、US1-6

#### BE-15 離房清準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／leave、members
- **意圖**：防止剩餘席沿用準備
- **前置條件**：Fixture「雙席」；A ready ID3
- **輸入**：B leave ID20，首讀後 C join ID21、暱稱小美、原 code；再由 B 重播
- **觀測通道**：離房後、C 准入前首讀 members；C 准入後與 B 重播後再各讀 members，並比對各 HTTP 回應
- **預期輸出**：200；首讀僅 A、ready=false；C 201，重播離開收據相同且 room=null
- **必須不變**：A 席與房碼保留，重播前後 C 席保留
- **預期 Red**：首讀仍見 A 已準備，或重播使 C 消失
- **需求依據**：FR-007、FR-016、US1-7

#### BE-16 空房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止已關房碼被接受
- **前置條件**：Fixture「單席」
- **輸入**：A leave ID20；B join ID21、原 code、nickname 小華
- **觀測通道**：回應
- **預期輸出**：leave 200，join 404 / ROOM_NOT_FOUND
- **必須不變**：無，最後有效席隨離房消失
- **預期 Red**：B 得到 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-17 操作衝突

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止相同 ID 改輸入仍成功
- **前置條件**：Fixture「一手局」
- **輸入**：A move(1,2,5)
- **觀測通道**：回應與 moves 首讀
- **預期輸出**：409 / OPERATION_CONFLICT
- **必須不變**：原手欄1不變
- **預期 Red**：回應 200
- **需求依據**：FR-016

#### FE-01 雙頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人
- **意圖**：防止兩頁無法完成同一局
- **前置條件**：環境「頁面」
- **輸入**：
  1. 小明在「暱稱」填小明並點「建立房間」。
  2. 小華填暱稱、原房碼並點「加入房間」。
  3. 各點「準備」。
  4. 兩人交替選欄 1,2,1,2,1,2,1。
- **觀測通道**：兩頁畫面及第一手成功 HTTP 的單調時鐘
- **預期輸出**：
  1. 顯示房碼與「等待朋友加入」。
  2. 顯示同房與不同座位。
  3. 顯示同一空盤、手數0，只有先手可選欄。
  4. 前六手顯示相同盤與輪替，第一手從確認成功到對手看到棋與新回合 ≤2秒；末手兩頁顯示同一先手勝方、七手、鎖盤。
- **必須不變**：已建房碼及雙席保留
- **預期 Red**：兩頁看見不同勝方
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照晚到

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤
- **意圖**：防止舊快照覆寫新棋
- **前置條件**：Fixture「雙頁一手局」；建立時先保留 B 的空盤 sync 回應，再透過另一個回應確認第1手已在 B 顯示
- **輸入**：確認 B 已顯示第1手後，才交付保留回應；獨立組同樣交付另一房快照。兩組在首次觀測前皆不交付後續快照
- **觀測通道**：B 套用或忽略指定回應後、接收任何其他快照前的棋盤、手數與回合
- **預期輸出**：保留 1 手及 B 的回合
- **必須不變**：原房與（1,1）保留
- **預期 Red**：回到空盤
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止既有模式無法繼續
- **前置條件**：環境「頁面」
- **輸入**：點「同機雙人」，依序選欄1、2
- **觀測通道**：盤面及欄按鈕
- **預期輸出**：欄1紅、欄2黃，下一手紅
- **必須不變**：先落的欄1保留
- **預期 Red**：未完成規則指定的輪替
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止既有模式無法繼續
- **前置條件**：環境「頁面」
- **輸入**：點「人機對戰」，玩家走欄1
- **觀測通道**：盤面及欄按鈕
- **預期輸出**：電腦走棋期間欄位停用，確認後有電腦棋並輪回玩家
- **必須不變**：先落的欄1保留
- **預期 Red**：未完成規則指定的輪替
- **需求依據**：FR-017、US1-8

#### FE-05 線上配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上桌遊呈現偏離規劃
- **前置條件**：Fixture「雙頁一手局」；B 選欄2
- **輸入**：觀察雙頁已確認的紅黃棋
- **觀測通道**：瀏覽器計算樣式
- **預期輸出**：背景 #0B1630、棋色 #F76472 與 #FFD15C，字體 system-ui, -apple-system, BlinkMacSystemFont, sans-serif
- **必須不變**：已確認落點保留
- **預期 Red**：棋色與規劃不同
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### Seams

| 介面 | 公開 seam（最早可用） | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D2、D3 | OnlineRoomStore.play、leave、sync、assessRooms 及 savedGame、moves、members（DB-05 起，依 research §3–4 公開宣告及隔離環境規劃） | 首讀的裁定、棋步、最後在線和部分歸因 | HTTP 映射與線上排程接線 |
| B2、B3 | moves、sync、leave（BE-18 起）；候選 OnlineRoomService.play/leave/sync 未有完整可隔離接線 | 實際身分及裁定回應 | 排程先提交時的獨立歸因 |
| F3 | 原頁面重整、斷線、確認離開（FE-06 起） | 暫停與合法原位恢復提示 | 誰先提交 |

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 資料一手局 | 小明手1欄1，輪 B | 資料空局，A play(原房, 原雜湊, ID16, 請求雜湊, 原局, 1, 1, T) | US1 DB-04 之後 |
| 資料錯開期限 | A=0，B=10 或 26，最後在線相差 | 資料一手局；各獨立組只在 +10 或 +26 由 B 以原雜湊呼叫 sync(原房, 原雜湊, 指定時間) | US2 DB-05 之後 |
| HTTP 錯開期限 | A=0，B=10 或 26 | 一手局；各獨立組只在 +10 或 +26 由 B POST sync | US2 BE-18 之後 |

#### DB-05 同步只續本人期限

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members
- **意圖**：防止同步更新對手期限
- **前置條件**：Fixture「資料一手局」；環境「資料庫、時間」的無排程環境
- **輸入**：B 原雜湊於 T+10、T+26 各獨立組 sync(原房, 原雜湊, 對應時鐘)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：B lastSeenAt 分別為 T+10 或 T+26；A lastSeenAt=T
- **必須不變**：原棋步、局及 A 時鐘不變
- **預期 Red**：A lastSeenAt 也被更新
- **需求依據**：FR-009、FR-010、FR-015、US2-2

#### DB-06 延後評估保留已生效勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、savedGame
- **意圖**：防止延後評估用現在狀態改判
- **前置條件**：Fixture「資料錯開期限」B=26；無排程環境
- **輸入**：直至 +56 才以該時鐘 assessRooms，先讀後於 +60 再評估
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首次讀 timeout、勝 B，因 A 在 +30 時 B 仍在線（4秒）；+60 同裁定
- **必須不變**：手1欄1、原局及最後在線不變
- **預期 Red**：結果 void
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-07 雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、savedGame
- **意圖**：防止兩席都逾時後仍等待
- **前置條件**：Fixture「資料錯開期限」B=10；無排程環境
- **輸入**：+30 assessRooms 並首讀；+40 再 assessRooms 並首讀；兩席皆 T 的獨立組 +30 評估
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：B=10 組 +30 in_progress、+40 void；同時到期組 +30 void；皆無勝方
- **必須不變**：棋步一手、原局與時間不變
- **預期 Red**：+40 仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 A 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止命令完成時裁定仍未提交或被錯判
- **前置條件**：Fixture「資料錯開期限」B=26；無排程及其他客戶。另以 B 為先手於 T 下手1欄1、ID16，讓 A 成為手2行棋者，再由 B 於 +26 單獨同步
- **輸入**：+30 由 A 以本人原雜湊呼叫 play(原房, 原雜湊, ID40, 請求雜湊, 原局, 2, 2, +30)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout，B 勝，兩席均保留
- **必須不變**：原局及首手欄1保留；仍在席者最後在線保持原值（A=T，仍在席的 B=T+26）
- **預期 Red**：拒絕，但首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-09 B 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止命令完成時裁定仍未提交或被錯判
- **前置條件**：Fixture「資料錯開期限」B=26；無排程及其他客戶
- **輸入**：+30 由 B 以本人原雜湊呼叫 play(原房, 原雜湊, ID40, 請求雜湊, 原局, 2, 2, +30)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout，B 勝，兩席均保留
- **必須不變**：原局及首手欄1保留；仍在席者最後在線保持原值（A=T，仍在席的 B=T+26）
- **預期 Red**：回報終局，但首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-10 A 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止命令完成時裁定仍未提交或被錯判
- **前置條件**：Fixture「資料錯開期限」B=26；無排程及其他客戶
- **輸入**：+30 由 A 以本人原雜湊呼叫 leave(原房, 原雜湊, ID40, 請求雜湊, +30 的時鐘)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout，B 勝，兩席均保留
- **必須不變**：原局及首手欄1保留；仍在席者最後在線保持原值（A=T，仍在席的 B=T+26）
- **預期 Red**：首讀仍 in_progress 或 A 已離席
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-11 B 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止命令完成時裁定仍未提交或被錯判
- **前置條件**：Fixture「資料錯開期限」B=26；無排程及其他客戶
- **輸入**：+30 由 B 以本人原雜湊呼叫 leave(原房, 原雜湊, ID40, 請求雜湊, +30 的時鐘)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout，B 勝，只剩 A
- **必須不變**：原局及首手欄1保留；仍在席者最後在線保持原值（A=T，仍在席的 B=T+26）
- **預期 Red**：首讀雖是 timeout，但 B 仍在席
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-12 A 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止命令完成時裁定仍未提交或被錯判
- **前置條件**：Fixture「資料錯開期限」B=10；無排程及其他客戶
- **輸入**：+30 由 A 以本人原雜湊呼叫 leave(原房, 原雜湊, ID40, 請求雜湊, +30 的時鐘)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 in_progress、無勝方，兩席均保留
- **必須不變**：原局及首手欄1保留；仍在席者最後在線保持原值（A=T，仍在席的 B=T+10）
- **預期 Red**：少了 A、出現勝方或 B 時間變 +30
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-13 B 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止命令完成時裁定仍未提交或被錯判
- **前置條件**：Fixture「資料錯開期限」B=10；無排程及其他客戶
- **輸入**：+30 由 B 以本人原雜湊呼叫 leave(原房, 原雜湊, ID40, 請求雜湊, +30 的時鐘)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 resignation，A 勝，只剩 A
- **必須不變**：原局及首手欄1保留；仍在席者最後在線保持原值（A=T，仍在席的 B=T+10）
- **預期 Red**：仍 in_progress，或被改判 timeout、B 勝
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-14 B 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止命令完成時裁定仍未提交或被錯判
- **前置條件**：Fixture「資料錯開期限」B=10；無排程及其他客戶
- **輸入**：+30 由 B 以本人原雜湊呼叫 play(原房, 原雜湊, ID40, 請求雜湊, 原局, 2, 2, +30)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 in_progress、無勝方，兩席均保留
- **必須不變**：原局及首手欄1保留；仍在席者最後在線保持原值（A=T，仍在席的 B=T+10）
- **預期 Red**：首讀多了手2、B 時間變 +30 或出現勝方
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-15 A 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止命令完成時裁定仍未提交或被錯判
- **前置條件**：Fixture「資料錯開期限」B=10；無排程及其他客戶。另以 B 為先手於 T 下手1欄1、ID16，讓 A 成為手2行棋者，再由 B 於 +10 單獨同步
- **輸入**：+30 由 A 以本人原雜湊呼叫 play(原房, 原雜湊, ID40, 請求雜湊, 原局, 2, 2, +30)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 in_progress、無勝方，兩席均保留
- **必須不變**：原局及首手欄1保留；仍在席者最後在線保持原值（A=T，仍在席的 B=T+10）
- **預期 Red**：首讀多了手2、A 時間變 +30 或出現勝方
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-16 未到期對手返回後獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止返回仍有資格者被判作廢
- **前置條件**：Fixture「資料錯開期限」B=10；無排程及其他客戶。第一組不先評估，第二組於 +30 先評估並唯讀確認未終局
- **輸入**：各組 B 原雜湊於 +39 sync，首讀後再由 A 原雜湊於 +39 sync
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：B 的首次回應後首讀即 timeout、B 勝，B 累計最後在線 +39；A 再同步不改判、不續期
- **必須不變**：原棋及 A 最後在線 T 不變
- **預期 Red**：B 返回後仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-17 原操作重播也提交到期裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止重播捷徑略過應有裁定
- **前置條件**：Fixture「資料錯開期限」B=26；原 A 已成功提交同一手，無排程
- **輸入**：+30 重送 A 的原 play(原房,原雜湊,ID16,請求雜湊,原局,1,1,+30)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令及重播收據
- **預期輸出**：原收據、首讀 timeout 且 B 勝
- **必須不變**：A 時間 T、棋步只有手1欄1
- **預期 Red**：收據正確但首讀 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-18 到期者首次同步保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止到期席的同步只組出裁定快照而漏存裁定
- **前置條件**：Fixture「資料錯開期限」B=26；獨立組用「資料一手局」兩席最後在線均為 T。無排程及其他客戶
- **輸入**：A 呼叫 sync(原房, A 原雜湊, +30 的時鐘)
- **觀測通道**：命令回傳後立刻由獨立連線首讀 savedGame、members、moves，首讀前無其他命令
- **預期輸出**：B=26 組 timeout、勝 B；兩席均在 T 組 void、無勝方
- **必須不變**：原局、手1欄1、兩席與最後在線保持原值
- **預期 Red**：回應裁定正確但首讀 in_progress，或 A 被續期到 +30
- **需求依據**：FR-010、FR-015、US2-4

#### BE-18 5 秒暫停

- **類型**：TDD Slice
- **介面／seam**：B3、B2／sync、moves
- **意圖**：防止暫離門檻後仍接受落子
- **前置條件**：Fixture「一手局」；除 B 在 +4 同步，兩席無後續操作至測試時點
- **輸入**：B 在 +4.999999 或 +5 各獨立房送 move(2,2,40)；首讀後由 B sync
- **觀測通道**：moves 回應後先首讀 savedGame、moves、members，再讀 sync 回應
- **預期輸出**：門檻前落子 200 且首讀增加手2；門檻時回 409 / GAME_PAUSED、首讀仍一手且 B 最後在線 +4，後續同步讀到 paused
- **必須不變**：暫停組原盤、棋步與未終局結果保留；落子首讀時 A、B 最後在線均未被落子刷新
- **預期 Red**：+5 落子成功，或回 409 卻存入手2
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-19 主動離房認輸

- **類型**：TDD Slice
- **介面／seam**：B3／leave、sync
- **意圖**：防止離房漏判認輸
- **前置條件**：Fixture「一手局」
- **輸入**：+1 A leave ID40；首讀後才由 B sync
- **觀測通道**：leave 回應後、B sync 前首讀 savedGame、members；再看 B 的 sync
- **預期輸出**：leave 200；首讀 resignation 且 B 勝，只剩 B；B 同步看到相同終局
- **必須不變**：一手盤與原局保留
- **預期 Red**：首讀仍 in_progress 或仍有 A，即使後續同步顯示 B 勝
- **需求依據**：FR-008、FR-015、US2-1

#### BE-20 期限內原位復原

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止重啟後遺失棋步或重連資格
- **前置條件**：Fixture「HTTP 錯開期限」B=26；停止後端、保留資料庫
- **輸入**：+29.999999 重啟後 A 原憑證首個 sync；C 以原 code 送 join ID41、暱稱小美
- **觀測通道**：sync、join 回應
- **預期輸出**：A 200、共房原局原席、playing、一手且輪 B；C 不取得原座位
- **必須不變**：上一手、房、局、A 席及結果保留
- **預期 Red**：A 得到新席或空盤
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-21 到期交錯 A move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2、B3／moves、leave
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=26；另建 B 首手、輪 A 的組，維持相同時間
- **輸入**：+30 由 A 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 timeout、B 勝
- **必須不變**：原棋步保留，仍在席者 lastSeenAt 不變
- **預期 Red**：回應或首讀的結果與指定分支不同
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-22 到期交錯 B move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2、B3／moves、leave
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=26
- **輸入**：+30 由 B 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：409 / GAME_FINISHED；首讀 timeout、B 勝
- **必須不變**：原棋步保留，仍在席者 lastSeenAt 不變
- **預期 Red**：回應或首讀的結果與指定分支不同
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-23 到期交錯 A leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leave、savedGame、members、moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=26
- **輸入**：+30 由 A 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 timeout、B 勝，A、B 均在席
- **必須不變**：原棋步保留，仍在席者 lastSeenAt 不變
- **預期 Red**：回應或首讀的結果與指定分支不同
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-24 到期交錯 B leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leave、savedGame、members、moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=26
- **輸入**：+30 由 B 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：200、room=null；首讀 timeout、B 勝，恰好只剩 A
- **必須不變**：原棋步保留，仍在席者 lastSeenAt 不變
- **預期 Red**：回應或首讀的結果與指定分支不同
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-25 到期交錯 A leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leave、savedGame、members、moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=10
- **輸入**：+30 由 A 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 in_progress、無勝方，A、B 均在席
- **必須不變**：原棋步保留，仍在席者 lastSeenAt 不變
- **預期 Red**：回應或首讀的結果與指定分支不同
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-26 到期交錯 B leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leave、savedGame、members、moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=10
- **輸入**：+30 由 B 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：200、room=null；首讀 resignation、A 勝，恰好只剩 A
- **必須不變**：原棋步保留，仍在席者 lastSeenAt 不變
- **預期 Red**：回應或首讀的結果與指定分支不同
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-27 到期交錯 B move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2、B3／moves、leave
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=10
- **輸入**：+30 由 B 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：409 / GAME_PAUSED；首讀 in_progress、無勝方
- **必須不變**：原棋步保留，仍在席者 lastSeenAt 不變
- **預期 Red**：回應或首讀的結果與指定分支不同
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-28 到期重播收據

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／create、ready、moves、sync
- **意圖**：防止到期重播以當前快照代替原收據
- **前置條件**：Fixture「HTTP 錯開期限」B=26 或 10；保存 A 原建房、準備及手1收據。另用 B=0、A=26 或 10 的獨立房驗 B 原加入收據。各原請求用獨立房
- **輸入**：+30 分案以到期原憑證重送一條原成功請求，再嘗試 sync
- **觀測通道**：重播回應後先讀 savedGame、members、moves，再 sync
- **預期輸出**：原 HTTP 狀態及逐欄同一收據；room.canAct=false、messages=[]。對手在線組回 room.status=finished 且首讀 timeout、對手勝；對手暫離組回 room.status=paused 且首讀 in_progress、無勝方；後續 sync 同為受限快照
- **必須不變**：重播前棋步及原最後在線保留
- **預期 Red**：重播回原收據卻續期、可操作，或原收據被當前裁定覆蓋
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### FE-06 斷線後返回或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3／原頁面重整及棋盤
- **意圖**：防止有已確認棋步的雙頁無法續接裁定
- **前置條件**：Fixture「雙頁一手局」；環境「時間」
- **輸入**：
  1. 令 A 不再同步，放行 B 在 +4 及 +5 的同步再看畫面。
  2. 復原組 B +26 同步，A +29.999999 恢復連線並重整；逾期組 B +26 同步，A +30 重整。
- **觀測通道**：兩頁狀態、席、回合與已確認盤面
- **預期輸出**：
  1. 顯示「等待重連」，保留盤面並鎖盤。
  2. 復原組原席復原、繼續輪 B；逾期組顯示 B 獲勝與逾時原因、鎖盤。
- **必須不變**：已確認手1保留
- **預期 Red**：復原組換了席或逾期組仍可落子
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-07 離房後對手勝

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止對手未看到認輸結果
- **前置條件**：Fixture「雙頁一手局」
- **輸入**：A 點「離開房間」、確認「離開將判為認輸」
- **觀測通道**：B 畫面
- **預期輸出**：B 獲勝、顯示 A 認輸、鎖盤
- **必須不變**：B 原一手盤不變
- **預期 Red**：B 仍可選欄
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### Seams

| 介面 | 公開 seam（最早可用） | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| B4、D4 | GET/POST messages（依 OpenAPI 實作後，BE-29 起）、保留資料的重啟（BE-36） | 存取、順序、重送與重啟 | 單獨請求與排程的寫入歸因 |
| B3 | sync（US1 BE-06 起） | 過期快照的 messages 過濾 | 瀏覽器文字節點 |
| F4 | 聊天輸入與清單（FE-08 起） | 暱稱、順序、純文字、房外與錯誤提示 | 資料層交易中斷點 |

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 有訊息局 | 一手盤與 A 的「先走」 | 一手局，A POST messages ID50、messageText 先走 | US3 BE-29 之後 |
| 雙頁雙訊息局 | A「先走」，B「收到」 | 雙頁一手局，雙方依序各傳一則 | US3 FE-08 之後 |

發訊只有合約的 POST messages 有公開寫入依據。GET messages 只讀且不續期，sync 改在線並可能裁定，評估可另寫裁定，皆不能代替發訊；參見 OpenAPI、research §3 與「風險與未涵蓋」。

#### BE-29 房內發訊與讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止發訊未保存原文
- **前置條件**：Fixture「一手局」
- **輸入**：A 送 ID50、messageText 先走；A、B 各 GET messages
- **觀測通道**：POST 回應後先讀 savedGame、moves、members，再由 A、B 各自 GET
- **預期輸出**：POST 200；GET 200 且恰好一則，nickname 小明、messageText 先走、原 A senderMemberId、兩頁序號相同
- **必須不變**：原棋步及結果保存；POST 回應的原手數、盤面、回合保持
- **預期 Red**：B 讀到空清單
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-30 房外GET

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止房外身分取得聊天權限
- **前置條件**：Fixture「有訊息局」
- **輸入**：C 憑有效獨立身分，向原 roomId GET
- **觀測通道**：C 回應及 A 再 GET
- **預期輸出**：403 / ROOM_FORBIDDEN、回應不含原訊息
- **必須不變**：A 清單原一則不變
- **預期 Red**：C 回應 200
- **需求依據**：FR-013、SC-005、US3-2

#### BE-31 房外POST

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止房外身分取得聊天權限
- **前置條件**：Fixture「有訊息局」
- **輸入**：C 憑有效獨立身分，向原 roomId POST，body ID51、messageText 闖入
- **觀測通道**：C 回應及 A 再 GET
- **預期輸出**：403 / ROOM_FORBIDDEN、回應不含原訊息
- **必須不變**：A 清單原一則不變
- **預期 Red**：C 回應 200
- **需求依據**：FR-013、SC-005、US3-2

#### BE-32 空白

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止 Unicode 字數邊界判錯
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 送 ID51、messageText 為兩個空白
- **觀測通道**：POST 回應及 B GET
- **預期輸出**：400 / MESSAGE_BLANK
- **必須不變**：GET 恰好只有 A 的原訊息，原內容及序號保留
- **預期 Red**：POST 回 400 / MESSAGE_BLANK，但 GET 多出被拒絕的訊息
- **需求依據**：FR-013、US3-2

#### BE-33 超長

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止 Unicode 字數邊界判錯
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 送 ID51、messageText 為101 個好
- **觀測通道**：POST 回應及 B GET
- **預期輸出**：400 / MESSAGE_TOO_LONG
- **必須不變**：GET 恰好只有 A 的原訊息，原內容及序號保留
- **預期 Red**：POST 回 400 / MESSAGE_TOO_LONG，但 GET 多出被拒絕的訊息
- **需求依據**：FR-013、US3-2

#### BE-34 合法字數

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止 Unicode 字數邊界判錯
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 送 ID51、messageText 為各一組 1、99、100 個 😀
- **觀測通道**：POST 回應及 B GET
- **預期輸出**：200，各組清單增加一條原樣字串
- **必須不變**：GET 恰好只有 A 的原訊息，原內容及序號保留
- **預期 Red**：與指定狀態相反
- **需求依據**：FR-012、FR-013

#### BE-35 重播同一訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止訊息重播新增重複列
- **前置條件**：Fixture「有訊息局」
- **輸入**：A 同時兩次重送 ID50、messageText 先走；之後 A ID51 送「再來」、B ID52 送「收到」並行
- **觀測通道**：收據及雙 GET
- **預期輸出**：重播皆 200 同原收據且仍一條；獨立新訊息各恰好一次，兩席均按相同遞增序號讀到三則
- **必須不變**：原訊息序號與棋步不變
- **預期 Red**：第一次重播後有第二條先走
- **需求依據**：FR-012、FR-016、US3-1

#### BE-36 重啟後原訊息順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止重啟遺失已確認訊息
- **前置條件**：Fixture「有訊息局」；B POST messages ID51、messageText 收到。以兩席 GET 記下清單及順序，以 savedGame、members 記下原局及席
- **輸入**：於 +1 停止後端後在同一庫啟動，A、B 原憑證各 GET messages
- **觀測通道**：重啟前後的 GET、savedGame 及 members
- **預期輸出**：依序小明先走、小華收到，兩序號同重啟前
- **必須不變**：席、局、先前的已確認棋步與結果保留
- **預期 Red**：重啟後訊息清單空
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-37 到期界線發訊 A

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止發訊的在線時鐘或獨立裁定出錯
- **前置條件**：Fixture「有訊息局」；僅 B 在 +26 sync
- **輸入**：+30 由 A 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應；立即首讀 savedGame、members、moves，再由有權限的 B GET。其間無同步、重播或後續發訊
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 timeout、勝 B；B 的 GET 200 且恰好只有原訊息
- **必須不變**：原訊息內容及序號、首手與 A=T、B=T+26 的最後在線保留
- **預期 Red**：回 403 但 B 的 GET 多出「還在嗎」，或首讀 A 時間變成 +30
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-38 到期界線發訊 B

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止發訊的在線時鐘或獨立裁定出錯
- **前置條件**：Fixture「有訊息局」；僅 B 在 +26 sync
- **輸入**：+30 由 B 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應；立即首讀 savedGame、members、moves，再由有權限的 B GET。其間無同步、重播或後續發訊
- **預期輸出**：200，room.status=finished；首讀 timeout、勝 B；B 的 GET 200，原訊息後恰好新增小華「還在嗎」，senderMemberId 為 B，與 receipt.message 相同
- **必須不變**：原訊息內容及序號、首手與 A=T、B=T+26 的最後在線保留
- **預期 Red**：回 200 但 B 的 GET 仍只有原訊息，或首讀 B 時間變成 +30
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-39 到期界線發訊 A

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止發訊的在線時鐘或獨立裁定出錯
- **前置條件**：Fixture「有訊息局」；僅 B 在 +10 sync
- **輸入**：+30 由 A 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應；立即首讀 savedGame、members、moves，再由有權限的 B GET。其間無同步、重播或後續發訊
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 in_progress、無勝方；B 的 GET 200 且恰好只有原訊息
- **必須不變**：原訊息內容及序號、首手與 A=T、B=T+10 的最後在線保留
- **預期 Red**：回 403 但 B 的 GET 多出「還在嗎」，或首讀 A 時間變成 +30
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-40 到期界線發訊 B

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止發訊的在線時鐘或獨立裁定出錯
- **前置條件**：Fixture「有訊息局」；僅 B 在 +10 sync
- **輸入**：+30 由 B 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應；立即首讀 savedGame、members、moves，再由有權限的 B GET。其間無同步、重播或後續發訊
- **預期輸出**：200，room.status=paused；首讀 in_progress、無勝方；B 的 GET 200，原訊息後恰好新增小華「還在嗎」，senderMemberId 為 B，與 receipt.message 相同
- **必須不變**：原訊息內容及序號、首手與 A=T、B=T+10 的最後在線保留
- **預期 Red**：回 200 但 B 的 GET 仍只有原訊息，或首讀 B 時間變成 +30
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-41 到期遮蔽訊息及原收據

- **類型**：TDD Slice
- **介面／seam**：B4、B3／GET/POST messages、sync
- **意圖**：防止已到期身分讀到訊息清單
- **前置條件**：Fixture「有訊息局」；B 另送 ID51、messageText 收到，僅 B +26 或 +10 同步，各組獨立
- **輸入**：+30 首次由 A 重播 ID50、messageText 先走，先唯讀保存值，再由 A GET messages 和 sync
- **觀測通道**：依序為重播回應、savedGame／members／moves 首讀、A GET、A sync。再由 B GET 檢查清單並重讀 members
- **預期輸出**：回原 200 及逐欄同一 receipt；room.canAct=false、messages=[]；A GET 403 / ROOM_FORBIDDEN 且回應不含原訊息；A sync 200、canAct=false、messages=[]。B=26 首讀 timeout、勝 B；B=10 首讀 in_progress、無勝方且重播 room.status=paused
- **必須不變**：兩席最後在線、棋步及 B 可讀的兩條原訊息不變
- **預期 Red**：收據正確但重播或同步洩漏訊息，或 B 查到多出的重播訊息
- **需求依據**：FR-010、FR-013、FR-016

#### FE-08 雙頁與房外訪客驗證聊天

- **類型**：Acceptance Journey
- **介面／seam**：F4／聊天
- **意圖**：防止重整破壞聊天順序
- **前置條件**：Fixture「雙頁一手局」及 C 獨立頁
- **輸入**：
  1. A 傳送「先走」，B 看到後傳送「收到」。
  2. A 原頁重整。
  3. C 以外部身分嘗試讀寫原房，送「闖入」。
- **觀測通道**：兩個成員頁的聊天清單及第三頁可見內容
- **預期輸出**：
  1. 兩頁依序顯示小明先走、小華收到。
  2. 同樣發者、內容與順序。
  3. C 顯示存取限制、不見房內訊息；兩頁仍恰好原兩條。
- **必須不變**：手1與 B 回合保留
- **預期 Red**：重整後兩頁順序不同
- **需求依據**：FR-012、FR-013、FR-015、SC-005、US3-1、US3-2

#### FE-09 純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止把純文字標記當成 HTML
- **前置條件**：Fixture「雙頁雙訊息局」
- **輸入**：A 傳送 `<b>將軍</b>`
- **觀測通道**：B 清單文字與呈現
- **預期輸出**：顯示字面 `<b>將軍</b>`
- **必須不變**：原兩筆與棋盤不變
- **預期 Red**：只顯示粗體的將軍
- **需求依據**：FR-014、US3-3

#### FE-10 不合法聊天保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天
- **意圖**：防止拒絕時清掉草稿
- **前置條件**：Fixture「雙頁雙訊息局」
- **輸入**：B 各在獨立局傳送兩空白或101個好
- **觀測通道**：B 文字輸入及清單
- **預期輸出**：依序提示「請輸入訊息」或「訊息最多 100 字」
- **必須不變**：草稿及原清單不變
- **預期 Red**：錯誤後原草稿消失
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 通過門檻 | 涵蓋方式 | 案例 |
| --- | --- | --- | --- |
| NFR-001 | 兩前景已連線本機頁，從落子成功確認到對手看到該手及新回合 ≤2 秒 | Acceptance Journey 實測並直接斷言 | FE-01 |

## 需求涵蓋

| 需求 | 案例 |
| --- | --- |
| FR-001 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | DB-02、BE-03、BE-04、BE-16 |
| FR-003 | DB-03、BE-05、BE-06、FE-01 |
| FR-004 | BE-06、BE-07、FE-01、FE-02 |
| FR-005 | DB-04、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、DB-08、DB-09、DB-14、DB-15、BE-18、BE-21、BE-22、BE-27 |
| FR-006 | BE-13、BE-14、FE-01 |
| FR-007 | BE-15、BE-16 |
| FR-008 | DB-10、DB-11、DB-12、DB-13、BE-19、BE-23、BE-24、BE-25、BE-26、FE-07 |
| FR-009 | DB-05、BE-18、FE-06 |
| FR-010 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-18、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、FE-06、BE-37、BE-38、BE-39、BE-40、BE-41 |
| FR-011 | BE-20、FE-06 |
| FR-012 | BE-29、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、FE-08 |
| FR-013 | BE-28、BE-30、BE-31、BE-32、BE-33、BE-34、BE-37、BE-38、BE-39、BE-40、BE-41、FE-08、FE-10 |
| FR-014 | FE-09 |
| FR-015 | DB-01、DB-04、BE-13、BE-14、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-19、BE-20、BE-29、BE-36、FE-08 |
| FR-016 | DB-01、DB-02、DB-03、DB-04、BE-01、BE-02、BE-05、BE-15、BE-17、DB-06、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-35、BE-37、BE-38、BE-39、BE-40、BE-41 |
| FR-017 | FE-03、FE-04 |
| FR-018 | FE-05 |
| NFR-001 | FE-01 |
| SC-001 | FE-01 |
| SC-002 | FE-01 |
| SC-003 | DB-04 |
| SC-004 | BE-20、FE-06、BE-36 |
| SC-005 | BE-29、BE-30、BE-31、FE-08 |
| US1-1 | BE-01、BE-02、FE-01 |
| US1-2 | DB-02、BE-03、BE-04、BE-16 |
| US1-3 | DB-03、BE-05、BE-06、FE-01 |
| US1-4 | BE-07、FE-01、FE-02 |
| US1-5 | BE-08、BE-09、BE-10、BE-11、BE-12 |
| US1-6 | BE-13、BE-14、FE-01 |
| US1-7 | BE-15、BE-16 |
| US1-8 | FE-03、FE-04、FE-05 |
| US2-1 | BE-19、FE-07 |
| US2-2 | DB-05、BE-18、FE-06 |
| US2-3 | BE-20、FE-06 |
| US2-4 | DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、FE-06 |
| US3-1 | BE-29、BE-35、BE-36、FE-08 |
| US3-2 | BE-30、BE-31、BE-32、BE-33、FE-08、FE-10 |
| US3-3 | FE-09 |

畫面配色、文字渲染、既有模式與雙頁效能由前端驗證，後端無可對應畫面。錯誤代碼、競態提交、期限精度及收據逐欄對照由後端驗證，瀏覽器不能可靠安排相同的請求交錯。頁面旅程仍斷言實際可見結果。

## 風險與未涵蓋

- **候選與首讀**。依 plan「系統介面盤點」、OpenAPI、research §2–4 與公開宣告，HTTP moves／leave／sync／重播與對應 Service、Store 命令須各自維持原角色、業務前提及效果。頁面沿用同一 HTTP 路徑。Service 保留 Bearer，但未見可獨立接線的能力。Store 依原席雜湊執行，以測試連線隔離排程，返回或拒絕後立即從獨立連線用 savedGame／moves／members 唯讀取證。Store.assessRooms 可獨立改寫裁定，由 DB-06、DB-07 驗同一時點與延後評估；它不能代替原席命令或續期。線上排程經 Service 評估，未查證可隔離或辨識寫入者。其他成員 sync 可重算且續期，moves、leave、POST messages 與到期重播也可能先提交同一裁定。領域 evaluate／checkIn／play／resign／finish 無原憑證、席位釋出、收據及持久提交，不能證明同等交易。HTTP 案保留路由、授權、傳輸及回應，畫面旅程保留實際呈現。
- **落子、離房的對照**。B=26 組 A 已到期、B 在線，BE-21 至 BE-24 依序對照 DB-08 至 DB-11。前兩案的落子與 A 離房應保持棋步、席位並保存 B 勝；B 合法離房還須釋席，DB-11 的 members 首讀能抓到只由排程存勝負、命令未釋席。B=10 組 B 仍具資格但暫離，BE-25、BE-26、BE-27 分別對照 DB-12、DB-13、DB-14，DB-15 補同前提 A 落子。排程可以維持等待，但不能替代 B 主動認輸並離席；兩席時鐘與棋步的首讀可抓到其餘拒絕命令的非法副作用。savedGame 的 in_progress 無法證明已寫 paused；members 無法讀離席者歷史時鐘。缺少公開唯讀房況或退席歷史觀測，尚無法驗這兩項提交細節。
- **同步與重播**。DB-05 取證續期是否越權，DB-16 辨識 B 在自己期限內返回時是否提交應有勝負，DB-18 分別辨識到期 A 同步遇上在線對手及雙方到期時，是否只回裁定卻未提交。DB-17 只證明 A 落子原收據重播且 B 在線的交易，不能代替建房、準備、加入或聊天重播。對這些操作，Store.registerRoom／ready／joinRoom 的一般收據能力不足以確認到期重播評估路徑，Store 無已知聊天入口。BE-28、BE-41 保留原憑證、收據與可見快照；沒有 HTTP 排程隔離或提交來源時，首讀正確的終局不能證明由重播保存，未終局的首讀也不能證明已寫 paused。
- **發訊的四種組合**。BE-37、BE-38 在 B 在線時驗 A 到期遭拒及 B 可發訊；排程可先存同一 timeout，但無法補寫訊息。BE-39、BE-40 在 B 暫離時驗 A 到期遭拒及 B 可發訊，首讀只能證明未終局，無法證明已寫 paused。四案都能用原時鐘及 B 的 GET 找出誤刷新、拒絕後誤寫或成功後漏寫，BE-41 可找出重播多寫或越權揭露。沒有具相同授權與提交效果的公開聊天替代入口，也無法可靠識別請求或排程誰先裁定。
- 尚無可公開控制的 SQL 中間失敗或提交中斷點，也未證明背景評估交易的故障注入，因此只規劃已提交結果與重送，原子回滾的故障分支待可控條件。
- API 錯誤 message 未提供所有精確文案，使用回應 code 和有意義提示。人機的完整既有策略未見來源，只驗規格所述入口、電腦應手與輸入鎖。
