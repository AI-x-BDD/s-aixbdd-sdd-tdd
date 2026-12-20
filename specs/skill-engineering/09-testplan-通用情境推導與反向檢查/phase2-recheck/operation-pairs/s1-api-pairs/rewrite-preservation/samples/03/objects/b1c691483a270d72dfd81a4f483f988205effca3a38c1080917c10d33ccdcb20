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
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml online_room_presence.last_seen_at、online_room_members.active_seat、online_games.result／winner_member_id | US2、US3 | 後端測試 |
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

- **資料庫**：每案及每組獨立參數使用空的已遷移 MySQL 8.4 `connect_four_test`。重啟保持同一容器及資料。獨立資料層測試完成遷移後關閉 online HTTP context，保留容器，以公開建構子 OnlineRoomStore(Connections) 使用連線來源；命令回應或拒絕後由獨立連線首讀。play 使用指定 Instant，leave、sync、assessRooms 使用指定 Clock。依 research.md §3–4 的測試環境及 Store SELECT 摘錄，交易寫入及時鐘接線待驗。
- **時間**：T 固定為 2026-12-13T00:00:00Z，未指定時間均於 T。秒數相對 T，精度微秒；效能用真實經過時間。兩頁前景、連線且沒有人工延遲。
- **身分與亂數**：小明 A、小華 B、小美 C、阿仁 D；各用獨立原分頁 Bearer，重整保留。資料層直接輸入 UUID（尾碼 901 房、902 A、903 B、904 C）及 32 bytes 重複的 01、02、03 身分雜湊，操作 requestHash 用 32 bytes 重複的操作 ID 末兩個十進字元所代表的十六進位。固定 A 先手，另外以 B 先手驗證同等開局。真實瀏覽器若未固定，依已顯示的先手與後手映射 A、B。
- **頁面**：兩個隔離 Chromium BrowserContext，本機驗收前後端使用 5194、8194；後端 HTTP 整合依測試環境參考以隨機埠啟動。HTTP 界線案關閉前景頁及其他寫入客戶端。B 先手與雙頁業務時鐘控制是 research.md §4 的待接線能力。

## 測試案例

### 比對方式

等於、同一與不變指欄位逐值相等且陣列順序相同。恰好指只有列出的項目。不含指整個指定回應未揭露，空清單為 []，空識別為 null。鎖盤指七欄皆不可落子。座標以（欄、列）表示，左起欄 1，底列 1。保存值以前後公開讀取對照。
create 與 join 分別指 POST /api/online/rooms 與 POST /api/online/rooms/join；其他 HTTP 簡寫均以 /api/online/rooms/{roomId}/ 加上端點名稱，除 GET messages 外均為 POST。ID n 指 UUID 前綴 00000000-0000-4000-8000- 加十二位 n，重播使用原憑證和原請求。move(n,c,id) 指原 gameId、turnNumber n、columnNumber c 及 operationId id。未另寫 body 的 sync 無 body。正式生成的房碼、局及席位識別取自對應房、局或席第一次成功建立的回應。條件組各自用新房，列出的門檻結果依指定輸入逐組比對。勝方以原席識別比對，畫面按該席實際暱稱驗證。

### US1 與朋友從建房玩到終局

#### Seams

| 介面 | 公開 seam（最早可用） | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D1 | OnlineRoomStore.registerRoom、joinRoom、ready、members（DB-01 至 DB-03） | 房席、收據及準備讀回 | HTTP 授權接線 |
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

#### DB-01 建房收據可重取

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止重送另配一席
- **前置條件**：環境「資料庫、時間、身分與亂數」
- **輸入**：A 以房901、DATA01、席902、暱稱小明、原雜湊、ID11 與請求雜湊、T 提交兩次
- **觀測通道**：回傳與 members(房901)
- **預期輸出**：同房、同席及同收據，恰好一席
- **必須不變**：首建後原房與席不變
- **預期 Red**：第二次回傳新席
- **需求依據**：FR-001、FR-015、FR-016

#### DB-02 准入互斥

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.joinRoom、members
- **意圖**：防止最後空席分配兩次
- **前置條件**：Fixture「資料房」
- **輸入**：B 席903、C 席904，暱稱小華、小美，原雜湊、ID12/15 與請求雜湊，T 並行加入 DATA01；另用只有 B 的獨立組
- **觀測通道**：兩方回傳完成即由獨立連線讀 members(房901)
- **預期輸出**：並行組恰好一方獲准，房內恰為 A 與獲准成員；單獨組 B 獲准且房內恰為 A、B
- **必須不變**：A 原席不變
- **預期 Red**：兩方均回准入，即使首讀只有一個新席
- **需求依據**：FR-002、FR-016、US1-2

#### DB-03 準備只開一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.ready、savedGame、moves
- **意圖**：防止同時準備多開一局
- **前置條件**：Fixture「資料雙席」
- **輸入**：A、B 並送原房、原雜湊、ID13／14、請求雜湊、T、A 先手；兩人完成即讀保存局，再重播 B 並重讀
- **觀測通道**：原回傳、savedGame(原房)、moves(原局)；各次讀取在下一個 ready 前完成
- **預期輸出**：手續完成後的回傳與 savedGame 指向同一局 ID，A 先手、棋步空；重播原收據
- **必須不變**：重播前後原局不變
- **預期 Red**：重播後局 ID 改變
- **需求依據**：FR-003、FR-016、US1-3

#### DB-04 同手只存一棋

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.play、moves、savedGame
- **意圖**：防止同時重送重複保存棋步
- **前置條件**：Fixture「資料空局」
- **輸入**：A 以原房、原雜湊、ID16、請求雜湊、原局、手1、欄1、T 並送兩次
- **觀測通道**：公開回傳的棋局與收據；獨立讀 moves(原局)、savedGame(原房)
- **預期輸出**：兩次同收據；公開棋局下一手2、輪 B；保存序列恰為手1欄1
- **必須不變**：原先手及局不變
- **預期 Red**：保存兩手
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建房

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止重送另建房
- **前置條件**：環境「資料庫、身分與亂數」
- **輸入**：A 送 ID1、nickname 小明兩次
- **觀測通道**：兩次 HTTP 回應及各自回應後首讀 members
- **預期輸出**：兩次 201、同房碼、同席及逐欄同收據；原房恰有 A
- **必須不變**：首次取得的房與席不變
- **預期 Red**：第二次取得不同房碼
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 加入

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止重播加入另占席
- **前置條件**：Fixture「單席」
- **輸入**：B 送 ID2、原 code、nickname 小華兩次
- **觀測通道**：兩次 HTTP 回應及各次回應後首讀 members
- **預期輸出**：兩次 201；B 同席、原房恰有 A 與 B，兩次 B 收據逐欄相同
- **必須不變**：原房與 A 席不變
- **預期 Red**：B 取得不同席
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
- **意圖**：防止查無房間的房碼被接受
- **前置條件**：Fixture「單席」
- **輸入**：C 送 ID10、nickname 小美、合規且已知未分配的六字房碼 Z9X8W7；若單席組生成此碼，改用 Q8P7N6
- **觀測通道**：HTTP 回應、members 首讀
- **預期輸出**：404 / ROOM_NOT_FOUND，有拒絕原因
- **必須不變**：首讀原房恰有原 A 席
- **預期 Red**：回應 201
- **需求依據**：FR-002、US1-2

#### BE-05 雙方準備

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止準備重送重置棋局
- **前置條件**：Fixture「雙席」
- **輸入**：A ID3、B ID4，B 再重送 ID4 及新 ID24；獨立房另驗 B 先手
- **觀測通道**：各回應；首次兩人準備完成先讀 savedGame、moves，再分別重播原 ID 與送新 ID，每次都先讀回
- **預期輸出**：首席準備時無局；雙席準備後 200，保存一個局 ID、指定先手及空棋步；原重播逐欄同收據，兩次後續回應與讀回使用首次開局 ID
- **必須不變**：首次開局的局與先手保留
- **預期 Red**：重送導致另一局
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 同步開局

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止雙席看到不同回合
- **前置條件**：Fixture「空局」
- **輸入**：A、B 各 POST sync
- **觀測通道**：回應
- **預期輸出**：兩席各自 200、youMemberId 各為自己的原席；兩份回應同原局、同一空盤、moveCount=0、turnNumber=1、currentMemberId=A
- **必須不變**：原盤不變
- **預期 Red**：兩席 currentMemberId 不同
- **需求依據**：FR-003、FR-004、US1-3

#### BE-07 合法落子

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止首手落點不在底列
- **前置條件**：Fixture「空局」
- **輸入**：A move(1,1,5)
- **觀測通道**：HTTP 回應後先以獨立連線讀 savedGame、moves；雙席 sync 僅補驗公開盤面和回合
- **預期輸出**：200；（1,1）為 A 色，其餘空、moveCount=1、turnNumber=2、輪 B；雙方同盤
- **必須不變**：局與先手不變
- **預期 Red**：棋在（1,2）
- **需求依據**：FR-004、FR-005、US1-4

#### BE-08 錯玩家

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止接受錯玩家的落子
- **前置條件**：Fixture「空局」
- **輸入**：B move(1,1,40)
- **觀測通道**：HTTP 回應後先以獨立連線讀 savedGame、moves；雙席 sync 僅補驗公開盤面和回合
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
- **觀測通道**：HTTP 回應後先以獨立連線讀 savedGame、moves；雙席 sync 僅補驗公開盤面和回合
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
- **觀測通道**：HTTP 回應後先以獨立連線讀 savedGame、moves；雙席 sync 僅補驗公開盤面和回合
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
- **觀測通道**：HTTP 回應後先以獨立連線讀 savedGame、moves；雙席 sync 僅補驗公開盤面和回合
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
- **觀測通道**：HTTP 回應後先以獨立連線讀 savedGame、moves；雙席 sync 僅補驗公開盤面和回合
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
- **觀測通道**：逐手 HTTP 回應；末手後先讀 savedGame、moves 確認已保存結果，之後雙席 sync 確認同局結果與 canAct=false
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
- **觀測通道**：逐手 HTTP 回應；末手後先讀 savedGame、moves 確認已保存結果，之後雙席 sync 確認同局結果與 canAct=false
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
- **觀測通道**：leave 回應後先讀 members，再讓 C 加入；B 重播後再首讀 members
- **預期輸出**：leave 200；首次讀恰有 A 且 ready=false；C 201；B 重播 200、收據逐欄相同、room=null，重播後恰有 A、C
- **必須不變**：A 席與房碼保留，重播前後 C 席保留
- **預期 Red**：A 仍準備完成
- **需求依據**：FR-007、FR-016、US1-7

#### BE-16 空房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止已關房碼被接受
- **前置條件**：Fixture「單席」
- **輸入**：A leave ID20；B join ID21、原 code、nickname 小華
- **觀測通道**：leave 與 join 回應；兩者各自回應後立即讀原房 members
- **預期輸出**：leave 200，join 404 / ROOM_NOT_FOUND，兩次讀回均無有效席
- **必須不變**：無，最後有效席隨離房消失
- **預期 Red**：B 得到 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-17 操作衝突

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止相同 ID 改輸入仍成功
- **前置條件**：Fixture「一手局」
- **輸入**：各獨立組以原 A 憑證重用 ID5：在原局 move(1,2,5)、在原房 leave ID5、或 A 在另一獨立雙席空局用該局 ID 送 move(1,1,5)
- **觀測通道**：HTTP 回應後立即讀受影響各房的 members、savedGame、moves
- **預期輸出**：409 / OPERATION_CONFLICT
- **必須不變**：原房與原手欄1保留；另一房組空局、成員及棋步未改；leave 組原 A、B 仍在席
- **預期 Red**：回應 200
- **需求依據**：FR-016

#### BE-42 無權房外落子

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止房外 Bearer 能落子
- **前置條件**：Fixture「一手局」，輪 B；C 用有效獨立 Bearer
- **輸入**：C 對原房送 move(2,2,40)
- **觀測通道**：回應後立即讀 savedGame、members、moves
- **預期輸出**：403 / ROOM_FORBIDDEN
- **必須不變**：恰有原成員及手1，結果仍 in_progress
- **預期 Red**：回應 200 或保存手2
- **需求依據**：FR-005、US1-5

#### BE-43 舊棋局識別

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止以其他棋局 ID 修改本局
- **前置條件**：Fixture「一手局」；另建獨立已開局房並取其 gameId
- **輸入**：B 對原房送 move(2,2,40)，gameId 換成另一房局 ID
- **觀測通道**：回應後先讀兩局 savedGame、moves
- **預期輸出**：409 / STALE_TURN
- **必須不變**：兩局棋步與結果保持
- **預期 Red**：本局多了手2
- **需求依據**：FR-005、US1-5

#### BE-44 新識別不能重做已確認手

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止新操作識別取得原手收據
- **前置條件**：Fixture「一手局」；B move(2,2,6) 完成，輪 A，下手為手3
- **輸入**：A 用原局重送手1欄1但改 ID40
- **觀測通道**：回應後先讀原局 savedGame、moves
- **預期輸出**：409 / STALE_TURN
- **必須不變**：恰有原手1、手2和原結果
- **預期 Red**：回應 200，或棋步多一手
- **需求依據**：FR-005、FR-016、US1-5

#### FE-01 雙頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人
- **意圖**：防止兩頁無法完成同一局
- **前置條件**：環境「頁面」；兩頁先各選「線上雙人」
- **輸入**：
  1. 小明在「暱稱」填小明並點「建立房間」。
  2. 小華填暱稱、原房碼並點「加入房間」。
  3. 各點「準備」。
  4. 兩人交替選欄 1,2,1,2,1,2,1。
- **觀測通道**：兩頁畫面及每手成功 HTTP 確認至對手看到該手結果的單調時鐘
- **預期輸出**：
  1. 顯示房碼與「等待朋友加入」。
  2. 顯示同房與不同座位。
  3. 顯示同一空盤、手數0，只有先手可選欄。
  4. 前六手各從成功確認至對手看到當手盤面及下一回合皆 ≤2 秒，兩頁當時只有輪到的席可落子；末手同一門檻內看見七手、先手獲勝及鎖盤。
- **必須不變**：已建房碼及雙席保留
- **預期 Red**：任一手超過 2 秒才顯示該手及其新回合狀態，或第七手兩頁看見不同勝方
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照晚到

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤
- **意圖**：防止舊快照覆寫新棋
- **前置條件**：環境「頁面」；按 FE-01 建房、入房與準備，到空盤即停
- **輸入**：先捕捉並暫緩 B 頁同房較早版本的空盤同步回應；A 選欄1，B 呈現一手新盤後才交付舊回應；首讀前暫緩之後的同步
- **觀測通道**：舊回應消化後 B 頁首次畫面與手數、回合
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
- **觀測通道**：兩頁已確認盤面、棋子落點及瀏覽器計算樣式
- **預期輸出**：背景 #0B1630、棋色 #F76472 與 #FFD15C，字體 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；A 色在（1,1），B 色在（2,1）
- **必須不變**：已確認落點保留
- **預期 Red**：棋色與規劃不同
- **需求依據**：FR-018、US1-8

#### FE-11 滿房提示

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止第三頁無法辨識滿房
- **前置條件**：環境「頁面」；兩頁按 FE-01 步驟1–2 佔滿原房
- **輸入**：第三頁選線上雙人，填小美及原 code，點「加入房間」
- **觀測通道**：第三頁提示及原房兩頁等候畫面
- **預期輸出**：第三頁顯示「房間已滿」
- **必須不變**：等候畫面仍為原雙席
- **預期 Red**：第三頁進入等候房
- **需求依據**：FR-002、US1-2

#### FE-12 等候離房清準備並補位

- **類型**：TDD Slice
- **介面／seam**：F1／等候與加入房間
- **意圖**：防止補位沿用前任對手的準備狀態
- **前置條件**：環境「頁面」；兩頁按 FE-01 步驟1–2 入房，A 點「準備」
- **輸入**：B 點「離開房間」，A 頁完成首讀後，小美以第三頁輸入原房碼並點「加入房間」
- **觀測通道**：先看 A 等候畫面與準備標記，再看補位後的兩頁
- **預期輸出**：首次等候畫面只剩 A、準備已清；C 入房後顯示小美，兩席須重新準備
- **必須不變**：A 原席與房碼保留
- **預期 Red**：補位後 A 仍標為準備或棋局直接開始
- **需求依據**：FR-007、US1-7

#### FE-13 失效房碼提示

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止已失效的房碼顯示成可加入
- **前置條件**：環境「頁面」；A 建房後點「離開房間」，保存原碼
- **輸入**：第三頁填小美、已關閉的原碼，點「加入房間」
- **觀測通道**：第三頁入房表單
- **預期輸出**：顯示「找不到房間，或房碼已失效」
- **必須不變**：無，房間在輸入前已關閉
- **預期 Red**：失效碼進入等候畫面
- **需求依據**：FR-002、FR-007、US1-2

### US2 離線後在期限內續局

#### Seams

| 介面 | 公開 seam（最早可用） | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D2、D3 | OnlineRoomStore.sync（DB-05）、assessRooms（DB-06）、play（DB-08）、leave（DB-10）及 savedGame、moves、members | 首讀的裁定、棋步、最後在線和部分歸因 | HTTP 映射與線上排程接線 |
| B2、B3 | moves、sync、leave（BE-18 起）；候選 OnlineRoomService.play/leave/sync 未有完整可隔離接線 | 實際身分及裁定回應 | 排程先提交時的獨立歸因 |
| F3 | 原頁面重整、斷線、確認離開（FE-06 起） | 暫停與合法原位恢復提示 | 誰先提交 |

到期候選依 contracts/openapi.yaml 全域 FR-010 條款、plan.md 的 B3 交易及 research.md §2–4。到期裁定應在命令回應前保存，拒絕落子仍保留原棋步。UI 選欄、確認離開、原頁重整及傳送保留實際互動。HTTP 保留原 Bearer、路由及回應。服務 play／leave／sync 接受原授權，create／join／ready 也有重播候選，但缺少隔離接線證據。Store play／leave／sync 保留原席雜湊、房、局、輪次或離房資格與時間，依 DB-08 至 DB-17 保護獨立交易；registerRoom／joinRoom／ready 有原憑證與收據參數，尚缺跨期限重播交易的證據。領域 play／resign／finish／evaluate／checkIn 與 Store addMove／createGame／addMember／createRoom 只具部分效果，缺同一授權、命令、收據或提交。

assessRooms 可獨立提交期限裁定。排程、兩席同步、瀏覽器輪詢及後續寫入可先行改寫結果，B 暫離且尚未到期時同步還可使等待改為 B 勝。建立前提時只執行列出的同步，每步回應後才推進時間。目標命令後先以獨立連線讀 savedGame、members、moves，再允許其他寫入。savedGame 的 in_progress 只證明無終局；members 只讀仍在席的成員。成功回傳的 Room 可驗可見狀態，後續 sync 只證明該次可見狀態。

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 資料 B 首手局 | B 手1欄1，輪 A | 資料雙席，ready ID13／14 指定 B 先手，B play(原房, B 原雜湊, ID16, 請求雜湊, 原局, 1, 1, T) | US1 DB-04 之後 |
| HTTP B 首手局 | B 手1欄1，輪 A | 雙席，ready ID3／4 控制 B 先手，B move(1,1,5) | US1 BE-07 之後 |
| 資料一手局 | 小明手1欄1，輪 B | 資料空局，A play(原房, 原雜湊, ID16, 請求雜湊, 原局, 1, 1, T) | US1 DB-04 之後 |
| 資料錯開期限 | A=0，B=10 或 26，最後在線相差 | 資料一手局或資料 B 首手局；依案例指定，各獨立組只在 +10 或 +26 由 B 以原雜湊呼叫 sync(原房, 原雜湊, 指定時間) | US2 DB-05 之後 |
| HTTP 錯開期限 | A=0，B=10 或 26 | 一手局或 HTTP B 首手局；依案例指定，各獨立組只在 +10 或 +26 由 B POST sync | US2 BE-18 之後 |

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
- **預期 Red**：首次讀到 void，或首次 timeout／B 勝在 +60 被覆蓋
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
- **意圖**：防止 A 的落子在期限線上留下錯誤的交易結果
- **前置條件**：Fixture「資料錯開期限」，B 首手、輪 A，B=T+26；無排程及其他寫入者
- **輸入**：+30 以 A 原雜湊呼叫 play(原房, 原雜湊, ID40, 請求雜湊, 原局, 2, 2, +30 的 Instant)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout、B 勝
- **必須不變**：原局及手1欄1不變；恰有 A、B 原席，lastSeenAt 分別為 T、T+26
- **預期 Red**：首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-09 B 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止 B 的落子在期限線上留下錯誤的交易結果
- **前置條件**：Fixture「資料錯開期限」，A 首手、輪 B，B=T+26；無排程及其他寫入者
- **輸入**：+30 以 B 原雜湊呼叫 play(原房, 原雜湊, ID40, 請求雜湊, 原局, 2, 2, +30 的 Instant)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout、B 勝
- **必須不變**：原局及手1欄1不變；恰有 A、B 原席，lastSeenAt 分別為 T、T+26
- **預期 Red**：首讀多了手2，或結果仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-10 A 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止 A 的離房在期限線上留下錯誤的交易結果
- **前置條件**：Fixture「資料錯開期限」，A 首手、輪 B，B=T+26；無排程及其他寫入者
- **輸入**：+30 以 A 原雜湊呼叫 leave(原房, 原雜湊, ID40, 請求雜湊, +30 的 Clock)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout、B 勝
- **必須不變**：原局及手1欄1不變；恰有 A、B 原席，lastSeenAt 分別為 T、T+26
- **預期 Red**：首讀缺 A，或結果仍 in_progress
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-11 B 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止 B 的離房在期限線上留下錯誤的交易結果
- **前置條件**：Fixture「資料錯開期限」，A 首手、輪 B，B=T+26；無排程及其他寫入者
- **輸入**：+30 以 B 原雜湊呼叫 leave(原房, 原雜湊, ID40, 請求雜湊, +30 的 Clock)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout、B 勝；僅 A 留席
- **必須不變**：原局及手1欄1不變；A 席與 lastSeenAt=T 保留
- **預期 Red**：首讀為 resignation／A 勝，或 B 仍在席
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-12 A 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止 A 的離房在期限線上留下錯誤的交易結果
- **前置條件**：Fixture「資料錯開期限」，A 首手、輪 B，B=T+10；無排程及其他寫入者
- **輸入**：+30 以 A 原雜湊呼叫 leave(原房, 原雜湊, ID40, 請求雜湊, +30 的 Clock)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 in_progress、無勝方；僅確認無終局，等待可見性及保存限制見風險
- **必須不變**：原局及手1欄1不變；恰有 A、B 原席，lastSeenAt 分別為 T、T+10
- **預期 Red**：首讀 A 缺席或已有勝方
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-13 B 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止 B 的離房在期限線上留下錯誤的交易結果
- **前置條件**：Fixture「資料錯開期限」，A 首手、輪 B，B=T+10；無排程及其他寫入者
- **輸入**：+30 以 B 原雜湊呼叫 leave(原房, 原雜湊, ID40, 請求雜湊, +30 的 Clock)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 resignation、A 勝；僅 A 留席
- **必須不變**：原局及手1欄1不變；A 席與 lastSeenAt=T 保留
- **預期 Red**：首讀仍 in_progress、錯判 timeout／B 勝或仍有 B 席
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-14 B 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止 B 的落子在期限線上留下錯誤的交易結果
- **前置條件**：Fixture「資料錯開期限」，A 首手、輪 B，B=T+10；無排程及其他寫入者
- **輸入**：+30 以 B 原雜湊呼叫 play(原房, 原雜湊, ID40, 請求雜湊, 原局, 2, 2, +30 的 Instant)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 in_progress、無勝方；僅確認無終局，等待可見性及保存限制見風險
- **必須不變**：原局及手1欄1不變；恰有 A、B 原席，lastSeenAt 分別為 T、T+10
- **預期 Red**：首讀變成 timeout／B 勝或多了手2
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-15 A 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止 A 的落子在期限線上留下錯誤的交易結果
- **前置條件**：Fixture「資料錯開期限」，B 首手、輪 A，B=T+10；無排程及其他寫入者
- **輸入**：+30 以 A 原雜湊呼叫 play(原房, 原雜湊, ID40, 請求雜湊, 原局, 2, 2, +30 的 Instant)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 in_progress、無勝方；僅確認無終局，等待可見性及保存限制見風險
- **必須不變**：原局及手1欄1不變；恰有 A、B 原席，lastSeenAt 分別為 T、T+10
- **預期 Red**：首讀出現手2或逾時勝方
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-16 未到期對手返回後獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止返回仍有資格者被判作廢
- **前置條件**：Fixture「資料錯開期限」B=10，無排程；各獨立組 +30 assessRooms 後首讀無終局。另建 B=26 的隔離組，只在 +30 由 A 首次呼叫 sync 觸發裁定
- **輸入**：B=10 組一由原 B +39 sync，首讀後原 A 同時點 sync；組二原 B +40 才首次 sync。B=26 由原 A +30 sync；各用對應 Clock
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：B=10 組一 B 的成功回應後首讀 timeout／B 勝，B 續到 +39，後續 A 同步維持；組二首讀 void、勝方 null，B 保持 +10。B=26 組 A 同步後首讀 timeout／B 勝、B 保持 +26
- **必須不變**：原棋及 A 最後在線 T 不變
- **預期 Red**：+39 返回首讀仍 in_progress、+40 到期卻續 B，或 B=26 的首次 A 同步漏存 timeout
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-17 原操作重播也提交到期裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止重播捷徑略過應有裁定
- **前置條件**：Fixture「資料錯開期限」A 首手，B=26 或 10 各獨立房；保存 A 的手1原收據，無排程
- **輸入**：+30 重送 A 的原 play(原房,原雜湊,ID16,請求雜湊,原局,1,1,+30)
- **觀測通道**：重播回傳及收據；隨即由獨立連線首讀 savedGame、moves、members
- **預期輸出**：逐欄同原收據；B=26 首讀 timeout／B 勝，B=10 無終局、勝方 null
- **必須不變**：兩席及 T、T+26／T+10 不變；棋步恰好手1欄1
- **預期 Red**：收據正確但首讀 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-18 5 秒暫停

- **類型**：TDD Slice
- **介面／seam**：B3、B2／sync、moves
- **意圖**：防止暫離門檻後仍接受落子
- **前置條件**：Fixture「一手局」；B 於 +4 同步
- **輸入**：B 在 +4.999999 或 +5 同步，再 move(2,2,40)，各獨立房
- **觀測通道**：sync、moves 回應；落子回應後立即首讀 moves、savedGame，再允許其他操作
- **預期輸出**：門檻前 playing、落子 200 且存手2欄2；門檻時 paused、409 / GAME_PAUSED 且首讀僅手1
- **必須不變**：暫停組原盤、回合、棋步與結果保留
- **預期 Red**：+5 後手2仍成功
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-19 主動離房認輸

- **類型**：TDD Slice
- **介面／seam**：B3／leave、sync
- **意圖**：防止離房漏判認輸
- **前置條件**：Fixture「一手局」
- **輸入**：+1 A leave ID40，首讀後 B 才 sync
- **觀測通道**：leave 回應；先讀 savedGame、moves、members，再看 B sync
- **預期輸出**：leave 200；首讀 resignation、B 勝且 A 已離席；B 快照 finished 且同勝方
- **必須不變**：一手盤與原局保留
- **預期 Red**：B 仍讀到進行中
- **需求依據**：FR-008、FR-015、US2-1

#### BE-20 期限內原位復原

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止重啟後無法找回原位對局
- **前置條件**：Fixture「HTTP 錯開期限」A 首手、B=26；保存重啟前原席、局及棋步，再停止後端並保留資料庫
- **輸入**：+29.999999 重啟後 A 以原憑證做其首個 sync
- **觀測通道**：重啟前保存值、重啟後同步回應及首讀
- **預期輸出**：A 200、同原房原局原席、playing、一手且輪 B
- **必須不變**：上一手、房、局、A 席及結果保留
- **預期 Red**：原 A 同步呈現新席或空盤
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-21 到期交錯 A move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2／moves、首讀 Store
- **意圖**：防止 A 的落子在期限線上走錯分支
- **前置條件**：Fixture「HTTP 錯開期限」，B 首手、輪 A；B=T+26／T+10 各獨立房
- **輸入**：+30 由 A 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後以獨立連線首讀 savedGame、members、moves，之後才允許同步；交易證據 DB-08／DB-15
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 timeout、B 勝（B=26），B=10 組同樣 403，首讀 in_progress、勝方 null
- **必須不變**：原局及手1欄1不變；恰有 A、B 原席，lastSeenAt 分別為 T、T+26 或 T、T+10
- **預期 Red**：回應為 WRONG_TURN 或接受落子；B=26 首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-22 到期交錯 B move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2／moves、首讀 Store
- **意圖**：防止 B 的落子在期限線上走錯分支
- **前置條件**：Fixture「HTTP 錯開期限」，A 首手、輪 B，B=T+26
- **輸入**：+30 由 B 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後以獨立連線首讀 savedGame、members、moves，之後才允許同步；交易證據 DB-09
- **預期輸出**：409 / GAME_FINISHED；首讀 timeout、B 勝
- **必須不變**：原局及手1欄1不變；恰有 A、B 原席，lastSeenAt 分別為 T、T+26
- **預期 Red**：回應 200 而保存手2，或首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-23 到期交錯 A leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3／leave、首讀 Store
- **意圖**：防止 A 的離房在期限線上走錯分支
- **前置條件**：Fixture「HTTP 錯開期限」，A 首手、輪 B，B=T+26；離房不需輪手
- **輸入**：+30 由 A 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後以獨立連線首讀 savedGame、members、moves，之後才允許同步；交易證據 DB-10
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 timeout、B 勝
- **必須不變**：原局及手1欄1不變；恰有 A、B 原席，lastSeenAt 分別為 T、T+26
- **預期 Red**：回應 403 但首讀缺 A，或首讀仍 in_progress
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-24 到期交錯 B leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3／leave、首讀 Store
- **意圖**：防止 B 的離房在期限線上走錯分支
- **前置條件**：Fixture「HTTP 錯開期限」，A 首手、輪 B，B=T+26；離房不需輪手
- **輸入**：+30 由 B 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後以獨立連線首讀 savedGame、members、moves，之後才允許同步；交易證據 DB-11
- **預期輸出**：200；原局 leave 收據；首讀 timeout、B 勝；僅 A 留席；收據識別為原房、B、ID40、leave，終局由首讀驗證
- **必須不變**：原局及手1欄1不變；A 席與 lastSeenAt=T 保留
- **預期 Red**：回應 200 但首讀為 resignation／A 勝，或 B 仍在席
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-25 到期交錯 A leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3／leave、首讀 Store
- **意圖**：防止 A 的離房在期限線上走錯分支
- **前置條件**：Fixture「HTTP 錯開期限」，A 首手、輪 B，B=T+10；離房不需輪手
- **輸入**：+30 由 A 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後以獨立連線首讀 savedGame、members、moves，之後才允許同步；交易證據 DB-12
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 in_progress、無勝方；首讀後以到期 A 原憑證 sync，快照 paused、canAct=false
- **必須不變**：原局及手1欄1不變；恰有 A、B 原席，lastSeenAt 分別為 T、T+10
- **預期 Red**：403 但首讀 A 缺席或已有勝方
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-26 到期交錯 B leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3／leave、首讀 Store
- **意圖**：防止 B 的離房在期限線上走錯分支
- **前置條件**：Fixture「HTTP 錯開期限」，A 首手、輪 B，B=T+10；離房不需輪手
- **輸入**：+30 由 B 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後以獨立連線首讀 savedGame、members、moves，之後才允許同步；交易證據 DB-13
- **預期輸出**：200；resignation／A 勝的 leave 收據；首讀 resignation、A 勝；僅 A 留席
- **必須不變**：原局及手1欄1不變；A 席與 lastSeenAt=T 保留
- **預期 Red**：回應 200 但仍在等待、判成 timeout／B 勝或 B 仍在席
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-27 到期交錯 B move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2／moves、首讀 Store
- **意圖**：防止 B 的落子在期限線上走錯分支
- **前置條件**：Fixture「HTTP 錯開期限」，A 首手、輪 B，B=T+10
- **輸入**：+30 由 B 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後以獨立連線首讀 savedGame、members、moves，之後才允許同步；交易證據 DB-14
- **預期輸出**：409 / GAME_PAUSED；首讀 in_progress、無勝方
- **必須不變**：原局及手1欄1不變；恰有 A、B 原席，lastSeenAt 分別為 T、T+10
- **預期 Red**：回應 200、首讀多了手2或判成 timeout／B 勝
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-28 到期重播收據

- **類型**：TDD Slice
- **介面／seam**：B1、B2／create、join、ready、moves
- **意圖**：防止到期重播以當前快照代替原收據
- **前置條件**：Fixture「HTTP 錯開期限」A 首手；保存 A 的原建房、準備及手1回應。join 組原加入者 B 仍在席，B 保持 T，由 A 在 +10 或 +26 同步。各重播入口與時序用獨立房
- **輸入**：+30 重送原 A create(ID1, 小明)、原 A ready(ID3)、原 A move(1,1,5) 或原 B join(ID2, 原 code, 小華)，各用原憑證與原 body
- **觀測通道**：重播回應後先讀 savedGame、members、moves；play 的隔離證據見 DB-17，其他入口見風險；已離席 leave 重播見 BE-15
- **預期輸出**：create／join 原 201、ready／play 原 200，收據逐欄相同。對手 +26 組 room.status=finished、timeout、勝對手；+10 組 room.status=paused、無勝方。兩組 canAct=false、messages=[]
- **必須不變**：兩原席、棋步、雙方原最後在線保留
- **預期 Red**：重播拒絕或快照可操作
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-45 僅有房碼不能接管原席

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止第三席以房碼接管既有身分
- **前置條件**：Fixture「HTTP 錯開期限」，A 首手，B=26
- **輸入**：C 在 +29.999999 用自己的 Bearer 送 join ID41、原 code、暱稱小美
- **觀測通道**：回應後先讀原房 members、moves
- **預期輸出**：409 / ROOM_UNAVAILABLE，C 未取得原席
- **必須不變**：A、B 仍為原席，原棋步保留
- **預期 Red**：C 獲准並取得 A 原席
- **需求依據**：FR-002、FR-011、US2-3

#### FE-06 斷線後返回或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3／原頁面重整及棋盤
- **意圖**：防止有已確認棋步的雙頁無法續接裁定
- **前置條件**：Fixture「雙頁一手局」；環境「時間」
- **輸入**：
  1. 各獨立雙頁組於 T 確認首手，斷開 A。暫停組只放行 B 在 +4、+5 的同步，看 B 第一次暫停畫面。
  2. 返回及逾期組在 A 斷線期間只放行 B 在 +26 同步；返回組 A 於 +29.999999 恢復連線並重整原頁，逾期組 A 於 +30 重整原頁。先看原頁首個同步的呈現，再恢復 B 輪詢。另用兩頁皆自 T 斷線的獨立組，+30 只讓 A 重整，首讀後才恢復 B。
- **觀測通道**：兩頁狀態、席、回合與已確認盤面
- **預期輸出**：
  1. 顯示「等待重連」，保留盤面並鎖盤。
  2. 返回組原 A 席、原局一手，繼續輪 B；逾期組原 A 席只讀，顯示 B 獲勝及重連逾時原因、鎖盤，隨後 B 見同一終局。雙方到期組顯示「對局作廢。雙方重連均已逾時」，保留原席及一手盤並鎖盤。
- **必須不變**：已確認手1保留
- **預期 Red**：復原組換了席或逾期組仍可落子
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3、US2-4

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
| B4、D4 | GET/POST messages（BE-29 起）、保留 DB 重啟（BE-36） | 存取、順序、重送與重啟 | 單獨請求與排程的寫入歸因 |
| B3 | sync（US1 BE-06 已驗快照，US3 BE-48 續驗遮蔽） | 過期快照的 messages 過濾 | 瀏覽器文字節點 |
| F4 | 聊天輸入與清單（FE-08 起） | 暱稱、順序、純文字、房外與錯誤提示 | 資料層交易中斷點 |

發訊的公開命令為 POST messages，UI「傳送」走同一路徑。服務與 Store 參考均未宣告發訊入口。GET messages 由仍有權原席讀取，合約明定不更新在線或棋局，可在 savedGame、members、moves 首讀後驗證訊息序號與條數。到期組使用 US2 的排除其他客戶及首讀順序；assessRooms 與同步可完成裁定，缺少發訊及其重播的隔離交易入口。

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| HTTP 雙訊息局 | A「先走」、B「收到」與原收據 | 有訊息局，B 在 T POST messages ID51、messageText 收到 | US3 BE-29 之後 |
| 有訊息局 | 一手盤與 A 的「先走」 | 一手局，A POST messages ID50、messageText 先走 | US3 BE-29 之後 |
| 雙頁雙訊息局 | A「先走」，B「收到」 | 雙頁一手局，雙方依序各傳一則 | US3 FE-08 之後 |

#### BE-29 房內發訊與讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止發訊未保存原文
- **前置條件**：Fixture「一手局」
- **輸入**：A 送 ID50、messageText 先走；先驗回應及保存局、棋步，再由 A、B 各 GET messages
- **觀測通道**：POST 收據及 room.game；獨立首讀 savedGame、moves；兩席 GET
- **預期輸出**：POST 200；GET 200 且恰好一則，nickname 小明、messageText 先走、原 A senderMemberId、兩頁序號相同
- **必須不變**：原局與已確認手1、POST 快照的 B 回合及結果均保留
- **預期 Red**：B 讀到空清單
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-30 房外GET

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止房外身分取得聊天權限
- **前置條件**：Fixture「有訊息局」
- **輸入**：C 憑有效獨立身分，向原 roomId GET
- **觀測通道**：C 回應，然後有權 A GET；獨立讀 savedGame、moves
- **預期輸出**：403 / ROOM_FORBIDDEN、回應不含原訊息
- **必須不變**：有權者清單恰好原一則，內容、發者及序號逐欄相同；棋步、結果不變
- **預期 Red**：C 回應 200 或洩漏原訊息，或 A 讀到不同清單
- **需求依據**：FR-013、SC-005、US3-2

#### BE-31 房外POST

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止房外身分取得聊天權限
- **前置條件**：Fixture「有訊息局」
- **輸入**：C 憑有效獨立身分，向原 roomId POST，body ID51、messageText 闖入
- **觀測通道**：C 回應，然後有權 A GET；獨立讀 savedGame、moves
- **預期輸出**：403 / ROOM_FORBIDDEN、回應不含原訊息
- **必須不變**：有權者清單恰好原一則，內容、發者及序號逐欄相同；棋步、結果不變
- **預期 Red**：C 回應 200 或洩漏原訊息，或 A 讀到不同清單
- **需求依據**：FR-013、SC-005、US3-2

#### BE-32 空白

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止只含空白的訊息被保存
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 送 ID51、messageText 為兩個空白
- **觀測通道**：POST 回應，立即讀 savedGame、moves，然後 B GET
- **預期輸出**：400 / MESSAGE_BLANK
- **必須不變**：有權者清單恰好原一則，內容、發者及序號逐欄相同；棋步、結果不變
- **預期 Red**：400 但保存了雙空白訊息
- **需求依據**：FR-013、US3-2

#### BE-33 超長

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止 Unicode 字數邊界判錯
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 用 ID51，各獨立房送 101 個「好」與 101 個 😀
- **觀測通道**：POST 回應，立即讀 savedGame、moves，然後 B GET
- **預期輸出**：400 / MESSAGE_TOO_LONG
- **必須不變**：有權者清單恰好原一則，內容、發者及序號逐欄相同；棋步、結果不變
- **預期 Red**：400 但清單多了 101 碼位訊息
- **需求依據**：FR-013、US3-2

#### BE-34 合法字數

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止 Unicode 字數邊界判錯
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 送 ID51、messageText 為各一組 1、99、100 個 😀
- **觀測通道**：POST 回應，立即讀 savedGame、moves，然後 B GET
- **預期輸出**：各組 200，恰為原 A 訊息及 B 的一則原樣字串，B 訊息 sequenceNumber 大於原訊息，senderMemberId 為 B
- **必須不變**：原 A 訊息所有欄位保持，棋步和結果不變
- **預期 Red**：恰好 100 個碼位被拒絕或原文被截斷
- **需求依據**：FR-012、FR-013

#### BE-35 重播同一訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止訊息重播新增重複列
- **前置條件**：Fixture「有訊息局」
- **輸入**：A 同時兩次用原憑證重送 ID50、messageText 先走
- **觀測通道**：兩次收據及回應後第一個有權 GET；先讀回再允許新發訊
- **預期輸出**：兩次 200、逐欄同原收據，有權 GET 恰為原一則
- **必須不變**：原訊息序號與棋步不變
- **預期 Red**：第一次重播後有第二條先走
- **需求依據**：FR-012、FR-016、US3-1

#### BE-46 並行新訊息按序讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止並行兩個新訊息遺失順序
- **前置條件**：Fixture「有訊息局」
- **輸入**：A ID51 送「再來」、B ID52 送「收到」，並行送出
- **觀測通道**：兩次 POST 收據及回應後 A、B 的 GET
- **預期輸出**：兩次 200；各有一則新訊息；兩席讀到相同三筆，按 sequenceNumber 嚴格遞增，新訊息序號各與原收據相同
- **必須不變**：原 A 訊息的欄位及序號不變
- **預期 Red**：兩席清單少一筆或兩筆序號相同
- **需求依據**：FR-012、FR-016、US3-1

#### BE-36 重啟後原訊息順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止重啟遺失已確認訊息
- **前置條件**：Fixture「HTTP 雙訊息局」；停止前保存兩席 GET、members、moves 及 savedGame
- **輸入**：+1 停止後端後在同一庫啟動；A、B 用原憑證先各 GET，再讀保存值，不重新發訊
- **觀測通道**：兩席重啟前後的 GET；後讀 members、moves、savedGame
- **預期輸出**：依序小明先走、小華收到，兩序號同重啟前
- **必須不變**：席、局、先前的已確認棋步與結果保留
- **預期 Red**：重啟後訊息清單空
- **需求依據**：FR-012、FR-015、US3-1

#### BE-37 到期界線發訊 A

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止 A 發訊在期限線上產生錯誤副作用
- **前置條件**：Fixture「有訊息局」；僅 B 在 +26 sync
- **輸入**：+30 由 A 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應後立即用獨立連線首讀 savedGame、members、moves，再用仍有權 B GET；首讀前不做同步，裁定歸因見風險
- **預期輸出**：403 / RECONNECT_EXPIRED，B GET 恰為原一則；首讀 timeout、B 勝
- **必須不變**：原訊息逐欄及原棋步不變；恰有 A、B，最後在線仍 T、T+26
- **預期 Red**：回應已拒絕但 GET 多了「還在嗎」
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-38 到期界線發訊 B

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止 B 發訊在期限線上產生錯誤副作用
- **前置條件**：Fixture「有訊息局」；僅 B 在 +26 sync
- **輸入**：+30 由 B 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應後立即用獨立連線首讀 savedGame、members、moves，再用仍有權 B GET；首讀前不做同步，裁定歸因見風險
- **預期輸出**：200，GET 恰為原訊息及新增一則「還在嗎」，新訊息 senderMemberId 為 B、sequenceNumber 為原序號加一且與收據相等；首讀 timeout、B 勝
- **必須不變**：原訊息逐欄及原棋步不變；恰有 A、B，最後在線仍 T、T+26
- **預期 Red**：GET 未加本次訊息，或 B 的最後在線被改為 +30
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-39 到期界線發訊 A

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止 A 發訊在期限線上產生錯誤副作用
- **前置條件**：Fixture「有訊息局」；僅 B 在 +10 sync
- **輸入**：+30 由 A 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應後立即用獨立連線首讀 savedGame、members、moves，再用仍有權 B GET；首讀前不做同步，裁定歸因見風險
- **預期輸出**：403 / RECONNECT_EXPIRED，B GET 恰為原一則；首讀 in_progress、無勝方
- **必須不變**：原訊息逐欄及原棋步不變；恰有 A、B，最後在線仍 T、T+10
- **預期 Red**：回應已拒絕但 GET 多了「還在嗎」
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-40 到期界線發訊 B

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止 B 發訊在期限線上產生錯誤副作用
- **前置條件**：Fixture「有訊息局」；僅 B 在 +10 sync
- **輸入**：+30 由 B 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應後立即用獨立連線首讀 savedGame、members、moves，再用仍有權 B GET；首讀前不做同步，裁定歸因見風險
- **預期輸出**：200，GET 恰為原訊息及新增一則「還在嗎」，新訊息 senderMemberId 為 B、sequenceNumber 為原序號加一且與收據相等；首讀 in_progress、無勝方；成功快照 room.status=paused，A expired、B away
- **必須不變**：原訊息逐欄及原棋步不變；恰有 A、B，最後在線仍 T、T+10
- **預期 Red**：GET 未加本次訊息，或 B 的最後在線被改為 +30
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-41 到期遮蔽訊息及原收據

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages
- **意圖**：防止到期重播未能原樣返回本人收據
- **前置條件**：Fixture「HTTP 雙訊息局」；僅 B 在 +26 或 +10 同步，各組獨立
- **輸入**：+30 由 A 以原憑證重播 POST messages ID50、messageText 先走
- **觀測通道**：重播回應；立即首讀 savedGame、members、moves，再以 B 原憑證 GET
- **預期輸出**：200、原收據逐欄相同（含 A 的原 message）；room.canAct=false、messages=[]。B=26 首讀 timeout／B 勝且快照 finished；B=10 首讀 in_progress、無勝方且快照 paused
- **必須不變**：A、B 兩則原訊息及順序由 B GET 逐欄確認；原棋步與兩席時鐘保留
- **預期 Red**：原收據的發者或序號被替換，或重播快照含 B 訊息
- **需求依據**：FR-010、FR-013、FR-016

#### BE-47 到期讀訊息拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止到期 GET 洩漏房內訊息
- **前置條件**：Fixture「HTTP 雙訊息局」；僅 B +26 同步，+30 先讓 A sync 完成應有裁定並保存首讀
- **輸入**：A 用原 Bearer GET messages
- **觀測通道**：GET 回應；前後 savedGame、members、moves；B GET
- **預期輸出**：403 / ROOM_FORBIDDEN，整份回應不含訊息
- **必須不變**：前後時計、原棋步、原 timeout／B 勝及 B 可讀的兩條訊息相同
- **預期 Red**：A 讀到 B 的訊息
- **需求依據**：FR-013、SC-005

#### BE-48 到期同步遮蔽訊息

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止已到期同步仍回傳訊息
- **前置條件**：Fixture「HTTP 雙訊息局」；僅 B 在 +26 或 +10 同步，各獨立房
- **輸入**：+30 A 以原 Bearer POST sync
- **觀測通道**：回應後首讀 savedGame、members、moves，再讓有權 B GET
- **預期輸出**：200、messages=[]、canAct=false；B=26 為 finished／timeout／B 勝，B=10 為 paused／無勝方
- **必須不變**：A 不續期，原時鐘及棋步保留，B 仍讀到原兩則
- **預期 Red**：同步回傳他人訊息
- **需求依據**：FR-010、FR-013、SC-005

#### FE-08 雙頁與房外訪客驗證聊天

- **類型**：Acceptance Journey
- **介面／seam**：F4／聊天
- **意圖**：防止重整破壞聊天順序
- **前置條件**：Fixture「雙頁一手局」及 C 獨立頁
- **輸入**：
  1. A 傳送「先走」，B 傳送「收到」。
  2. A 原頁重整。
  3. C 在獨立第三頁由線上雙人入口輸入「小美」及原房碼，點「加入房間」，查看訪客頁可見內容。BE-30／31 另以同原 roomId 和 C 的獨立 Bearer 驗 GET 與 POST「闖入」。
- **觀測通道**：兩個成員頁的聊天清單及第三頁可見內容
- **預期輸出**：
  1. 兩頁依序顯示小明先走、小華收到。
  2. A 原席、原房、原棋局及手1恢復，兩頁仍為 B 回合，聊天發者、內容與順序相同。
  3. C 未入房，訪客頁未提供原房聊天或揭露訊息；A、B 兩頁仍恰好原兩條。
- **必須不變**：手1與 B 回合保留
- **預期 Red**：重整後兩頁順序不同
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-09 純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止把純文字標記當成 HTML
- **前置條件**：Fixture「雙頁雙訊息局」
- **輸入**：A 在聊天室輸入 `<b>將軍</b>` 並傳送
- **觀測通道**：A、B 兩頁聊天文字與呈現
- **預期輸出**：兩頁均顯示字面 `<b>將軍</b>`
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
| FR-002 | DB-02、BE-03、BE-04、BE-16、FE-11、FE-13、BE-45 |
| FR-003 | DB-03、BE-05、BE-06、FE-01 |
| FR-004 | BE-06、BE-07、FE-01、FE-02 |
| FR-005 | DB-04、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-42、BE-43、BE-44、DB-08、DB-09、DB-14、DB-15、BE-18、BE-21、BE-22、BE-27 |
| FR-006 | BE-13、BE-14、FE-01 |
| FR-007 | BE-15、BE-16、FE-12、FE-13 |
| FR-008 | DB-10、DB-11、DB-12、DB-13、BE-19、BE-23、BE-24、BE-25、BE-26、FE-07 |
| FR-009 | DB-05、BE-18、FE-06 |
| FR-010 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-18、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、FE-06、BE-37、BE-38、BE-39、BE-40、BE-41、BE-48 |
| FR-011 | BE-20、BE-45、FE-06 |
| FR-012 | BE-29、BE-34、BE-35、BE-46、BE-36、BE-37、BE-38、BE-39、BE-40、FE-08 |
| FR-013 | BE-28、BE-30、BE-31、BE-32、BE-33、BE-34、BE-37、BE-38、BE-39、BE-40、BE-41、BE-47、BE-48、FE-08、FE-10 |
| FR-014 | FE-09 |
| FR-015 | DB-01、DB-04、BE-13、BE-14、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-19、BE-20、BE-29、BE-36、FE-08 |
| FR-016 | DB-01、DB-02、DB-03、DB-04、BE-01、BE-02、BE-05、BE-15、BE-17、BE-44、DB-06、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-35、BE-46、BE-37、BE-38、BE-39、BE-40、BE-41 |
| FR-017 | FE-03、FE-04 |
| FR-018 | FE-05 |
| NFR-001 | FE-01 |
| SC-001 | FE-01 |
| SC-002 | FE-01 |
| SC-003 | DB-04 |
| SC-004 | FE-08 |
| SC-005 | BE-29、BE-30、BE-31、BE-47、BE-48、FE-08 |
| US1-1 | BE-01、BE-02、FE-01 |
| US1-2 | DB-02、BE-03、BE-04、BE-16、FE-11、FE-13 |
| US1-3 | DB-03、BE-05、BE-06、FE-01 |
| US1-4 | BE-07、FE-01、FE-02 |
| US1-5 | BE-08、BE-09、BE-10、BE-11、BE-12、BE-42、BE-43、BE-44 |
| US1-6 | BE-13、BE-14、FE-01 |
| US1-7 | BE-15、BE-16、FE-12 |
| US1-8 | FE-03、FE-04、FE-05 |
| US2-1 | BE-19、FE-07 |
| US2-2 | DB-05、BE-18、FE-06 |
| US2-3 | BE-20、BE-45、FE-06 |
| US2-4 | DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、FE-06 |
| US3-1 | BE-29、BE-35、BE-46、BE-36、FE-08 |
| US3-2 | BE-30、BE-31、BE-32、BE-33、FE-08、FE-10 |
| US3-3 | FE-09 |

畫面配色、文字渲染、既有模式與雙頁效能由前端驗證，後端無可對應畫面。錯誤代碼、競態提交、期限精度及收據逐欄對照由後端驗證，瀏覽器不能可靠安排相同的請求交錯。頁面旅程仍斷言實際可見結果。

## 風險與未涵蓋

- DB-12、DB-14、DB-15 與 DB-17 的等待組，savedGame 的 in_progress 可排除誤判終局，保存 paused 缺公開唯讀來源。BE-25 的後續同步與 BE-40、BE-41、BE-48 的成功快照可驗當時等待；後續同步可自行補做評估。DB-11、DB-13、BE-24、BE-26 可驗釋席、留席時間及裁定，離席者的原最後在線缺公開讀回。
- 線上排程觸發、時鐘注入與交易故障後重試仍需實際接線證據。DB-06、DB-07 只驗直接 assessRooms 的保存效果。BE-28 的 create／join／ready 重播及 BE-37 至 BE-41 的訊息命令缺可隔離的等價交易入口，排程可能補上漏存終局。各案仍驗 HTTP 授權、原收據、快照與可獨立讀回的副作用。
- BE-17 驗已完成的同鍵衝突；並行跨房或初次准入同鍵在交易部分失敗時的回滾仍缺可控中斷點。FE-08 的訪客頁驗實際入房限制及可見範圍，使用同房識別的房外讀寫由 BE-30／31 驗證。

- research §3–4 只證實 MySQL 測試入口、時鐘與 SELECT 摘錄。HTTP 排程可能先提交，凍結時鐘不能排除該寫入。獨立資料層案例對應 HTTP 之外的持久化保護，HTTP 案保留身分、回應、可見狀態與整合路由。
- 沒有足夠證據可在不啟動排程的條件下單獨建立完整 OnlineRoomService。OnlineRoom 的 evaluate/checkIn/resign 只測領域，無原憑證與提交，不能承接原交易保護。GET messages 只能觀察有權者的清單；訊息寫入目前只有 HTTP 合約，BE-37 至 BE-41 的裁定來源尚不能可靠分離。
- 尚無可公開控制的 SQL 中間失敗或提交中斷點，也未證明背景評估交易的故障注入，因此只規劃已提交結果與重送，原子回滾的故障分支待可控條件。
- API 錯誤 message 未提供所有精確文案，使用回應 code 和有意義提示。人機的完整既有策略未見來源，只驗規格所述入口、電腦應手與輸入鎖。
