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
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml online_room_presence.last_seen_at | US2 | 後端測試 |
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

- **資料庫**：每案及每組獨立參數使用空的已遷移 MySQL 8.4 `connect_four_test`。重啟保持同一容器及資料。獨立資料層測試先完成遷移，再關閉 online HTTP context 並保留同一容器；此後只用公開 Store 與獨立連線，無背景排程。參考 OnlineTestEnvironment 與 research §3–4。
- **時間**：T 固定為 2026-12-13T00:00:00Z，未指定時間均於 T。秒數相對 T，精度微秒；效能用真實經過時間。兩頁前景、連線且沒有人工延遲。
- **身分與亂數**：小明 A、小華 B、小美 C、阿仁 D；各用獨立原分頁 Bearer，重整保留。資料層直接輸入 UUID（尾碼 901 房、902 A、903 B、904 C）及 32 bytes 重複的 01、02、03 身分雜湊，操作 requestHash 用 32 bytes 重複的操作 ID 末兩個十進字元所代表的十六進位。固定 A 先手，另外以 B 先手驗證同等開局。真實瀏覽器若未固定，依已顯示的先手與後手映射 A、B。
- **頁面**：兩個隔離 Chromium BrowserContext，本機驗收前後端使用 5194、8194。HTTP 測試環境參考使用動態實際埠；5194、8194 為固定本機驗收埠。業務時鐘和第二席先手的實際應用接線待驗證。延遲案例只延遲指定快照。

## 測試案例

### 比對方式

等於、同一與不變指欄位逐值相等且陣列順序相同。恰好指只有列出的項目。不含指整個指定回應未揭露，空清單為 []，空識別為 null。鎖盤指七欄皆不可落子。座標以（欄、列）表示，左起欄 1，底列 1。保存值以前後公開讀取對照。
create 與 join 分別指 POST /api/online/rooms 與 POST /api/online/rooms/join；其他 HTTP 簡寫均以 /api/online/rooms/{roomId}/ 加上端點名稱，除 GET messages 外均為 POST。ID n 指 UUID 前綴 00000000-0000-4000-8000- 加十二位 n，重播使用原憑證和原請求。move(n,c,id) 指原 gameId、turnNumber n、columnNumber c 及 operationId id。未另寫 body 的 sync 無 body。正式生成的房碼、局及席位識別只取自建立回應。

### US1 與朋友從建房玩到終局

#### Seams

| 介面 | 公開 seam（最早可用） | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D1 | OnlineRoomStore.registerRoom、joinRoom、ready、members（DB-01 至 DB-03） | 房席、收據及準備讀回 | HTTP 授權接線 |
| D2 | OnlineRoomStore.play、moves、savedGame（DB-04） | 棋步、勝方讀回及同手唯一 | 畫面回合 |
| B1 | create、join、ready（BE-01 至 BE-05） | 配位、開局及錯誤 | 介面可操作性 |
| B2 | moves（BE-07 起） | 回合、非法落子、棋局結果 | 用戶端晚到回應 |
| B3 | sync、leave（BE-06、BE-18） | 快照一致、離房 | 瀏覽器同步速度 |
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
- **觀測通道**：回傳與 members(房901)
- **預期輸出**：並送組恰好一方取得准入，房內恰好兩席；僅 B 組由 B 取得唯一空席，房內恰好 A 與 B
- **必須不變**：A 原席不變
- **預期 Red**：兩方都收到准入，即使最後只保存一席也失敗
- **需求依據**：FR-002、FR-016、US1-2

#### DB-03 準備只開一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.ready、savedGame
- **意圖**：防止同時準備多開一局
- **前置條件**：Fixture「資料雙席」
- **輸入**：A、B 並送原房、原雜湊、ID13/14、請求雜湊、T、A 先手；重播 B
- **觀測通道**：雙方準備完成後先讀取 savedGame(原房)，記下局 ID；重播後再讀並對照各回傳
- **預期輸出**：唯一一局、A 先手、棋步空；重播原收據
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
- **觀測通道**：HTTP 回應
- **預期輸出**：201，兩次房碼、席及 receipt 相同
- **必須不變**：首次取得的房與席不變
- **預期 Red**：第二次取得不同房碼
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 加入

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止重播加入另占席
- **前置條件**：Fixture「單席」
- **輸入**：B 送 ID2、原 code、nickname 小華兩次
- **觀測通道**：HTTP 回應
- **預期輸出**：201；兩席共房，B 收據相同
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
- **意圖**：防止無可用房席時被加入
- **前置條件**：Fixture「單席」
- **輸入**：C 送 ID10、nickname 小美、房碼 N0ROOM；獨立庫只含 Fixture 的房，若建立回應恰為 N0ROOM，輸入改用 N0RM02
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
- **觀測通道**：首次開局回應後先讀 savedGame 並記下局 ID，兩種重送後各讀一次；比較兩席回應與原局
- **預期輸出**：首席準備時無局，雙席準備後 200、有一局 0 手空盤、雙方同先手，重播原收據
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
- **觀測通道**：拒絕回應後立即先讀 savedGame 及 moves；之後才用 sync 確認盤面與手數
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
- **觀測通道**：拒絕回應後立即先讀 savedGame 及 moves；之後才用 sync 確認盤面與手數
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
- **觀測通道**：拒絕回應後立即先讀 savedGame 及 moves；之後才用 sync 確認盤面與手數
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
- **觀測通道**：拒絕回應後立即先讀 savedGame 及 moves；之後才用 sync 確認盤面與手數
- **預期輸出**：400 / INVALID_COLUMN，欄位越界遭拒
- **必須不變**：原棋步、盤面、moveCount、結果勝方均保留
- **預期 Red**：保存額外棋步
- **需求依據**：FR-005、US1-5

#### BE-12 已終局

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止接受已終局的落子
- **前置條件**：Fixture「空局」；交替欄1,2,1,2,1,2,1，ID31–37
- **輸入**：B move(8,2,40)
- **觀測通道**：拒絕回應後立即先讀 savedGame 及 moves；之後才用 sync 確認盤面與手數
- **預期輸出**：409 / GAME_FINISHED
- **必須不變**：原棋步、盤面、moveCount、結果勝方均保留
- **預期 Red**：保存額外棋步
- **需求依據**：FR-005、US1-5

#### BE-13 無權身分不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止房外憑證借用已知房與局
- **前置條件**：Fixture「一手局」；C 用獨立頁面身分
- **輸入**：C 對原局送 move(2,2,40)
- **觀測通道**：HTTP 回應及 moves、savedGame 首讀
- **預期輸出**：403 / ROOM_FORBIDDEN
- **必須不變**：原棋步、局及無勝方狀態不變
- **預期 Red**：回應 200 或保存手2
- **需求依據**：FR-005、FR-016

#### BE-14 舊棋局不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止拿別局識別提交當前一手
- **前置條件**：兩個獨立 Fixture「一手局」，取另房的 gameId
- **輸入**：B 對原房送另房 gameId、turnNumber=2、columnNumber=2、operationId=ID40
- **觀測通道**：HTTP 回應及原局 moves 首讀
- **預期輸出**：409 / STALE_TURN
- **必須不變**：原局僅手1欄1
- **預期 Red**：原局保存手2
- **需求依據**：FR-005

#### BE-15 新操作 ID 不得再占同一手

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止僅按 ID 去重而接受已完成手數
- **前置條件**：Fixture「空局」
- **輸入**：A 用 ID40 和 ID41 同時送原局手1欄1，兩回應後先讀保存值
- **觀測通道**：HTTP 回應與 moves、savedGame
- **預期輸出**：恰一筆 200，僅保存一手
- **必須不變**：原局與先手不變
- **預期 Red**：兩個不同操作均被確認
- **需求依據**：FR-005、FR-016

#### BE-16 橫直與斜向連四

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

#### BE-17 滿盤終局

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

#### BE-18 離房清準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／leave、members
- **意圖**：防止剩餘席沿用準備
- **前置條件**：Fixture「雙席」；A ready ID3
- **輸入**：B leave ID20，首讀後 C join ID21、暱稱小美、原 code；再由 B 重播
- **觀測通道**：B 離房後在 C 加入前先讀 members；C 加入及 B 重播後再讀 members
- **預期輸出**：200；首讀僅 A、ready=false；C 201，重播離開收據相同且 room=null
- **必須不變**：A 席與房保留；B 重播前後 C 席相同
- **預期 Red**：A 仍準備完成
- **需求依據**：FR-007、FR-016、US1-7

#### BE-19 空房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止最後一席離房後仍可用舊房碼入房
- **前置條件**：Fixture「單席」
- **輸入**：A leave ID20；B join ID21、原 code、nickname 小華
- **觀測通道**：join 回應後首讀原房的 members(原房)
- **預期輸出**：leave 200，join 404 / ROOM_NOT_FOUND，原房有效席清單為空
- **必須不變**：無，最後有效席隨離房消失
- **預期 Red**：B 得到 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-20 操作衝突

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／create、join、moves、leave
- **意圖**：防止相同 ID 改輸入仍成功
- **前置條件**：Fixture「一手局」；另備一房 ID，原房原手 ID5 已成功
- **輸入**：A 以 ID5 改欄2、或以 ID5 從落子改為原房 leave；獨立房組由 A 對另房及其 gameId 送原本手1欄1及 ID5，A 以相同原憑證在該房為當前玩家。另在空庫，由處於房外的原身分使用同 ID60 併送 create（暱稱小明）與 join（暱稱小明、預建等候房碼）
- **觀測通道**：HTTP 回應，隨即讀各受影響房的 moves 及 members
- **預期輸出**：與成功操作 ID 衝突各回 409 / OPERATION_CONFLICT；首次准入競爭恰一個 201，另一個 OPERATION_CONFLICT
- **必須不變**：原手1欄1及原席保留；勝方准入只出現於其回應的房
- **預期 Red**：兩個同 ID 且不同動作或目標均成功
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
- **觀測通道**：兩頁畫面及每手成功 HTTP 確認起至對手畫面呈現的單調時鐘
- **預期輸出**：
  1. 顯示房碼與「等待朋友加入」。
  2. 顯示同房與不同座位。
  3. 顯示同一空盤、手數0，只有先手可選欄。
  4. 前六手各自從確認成功至對手看到該手及新行棋者 ≤2秒；兩頁盤、手數及回合一致。末手兩頁同先手勝方、七手及鎖盤，對手在確認後 ≤2秒看到第七手及終局。
- **必須不變**：已建房碼及雙席保留
- **預期 Red**：兩頁看見不同勝方
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照晚到

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤
- **意圖**：防止舊快照覆寫新棋
- **前置條件**：環境「頁面」；兩頁建房並準備，在開局空盤時留住 B 的空盤同步回應
- **輸入**：A 選欄1；B 先收到一手快照並顯示輪 B，再交付原空盤回應。自交付起至首次畫面觀測暫緩其他同步回應
- **觀測通道**：B 畫面
- **預期輸出**：保留 1 手及 B 的回合
- **必須不變**：原房與（1,1）保留
- **預期 Red**：首次畫面回到空盤，手數為0
- **需求依據**：FR-004、US1-4

#### FE-03 另一房快照不改本房

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤
- **意圖**：防止別房較新回應覆蓋本房
- **前置條件**：Fixture「雙頁一手局」；另有一個較新 revision 的已確認房間快照
- **輸入**：向 B 頁交付另一房的快照；首讀畫面前暫緩其餘回應
- **觀測通道**：B 頁首次可見棋盤及房間
- **預期輸出**：仍為原房的一手盤、輪 B
- **必須不變**：原席及原棋（1,1）保留
- **預期 Red**：出現另房盤或回合
- **需求依據**：FR-004

#### FE-04 同機雙人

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

#### FE-05 人機對戰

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

#### FE-06 線上配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上桌遊呈現偏離規劃
- **前置條件**：Fixture「雙頁一手局」
- **輸入**：B 選欄2；兩頁收到手2後觀察紅黃棋
- **觀測通道**：瀏覽器計算樣式
- **預期輸出**：背景 #0B1630、棋色 #F76472 與 #FFD15C，字體 system-ui, -apple-system, BlinkMacSystemFont, sans-serif
- **必須不變**：已確認落點保留
- **預期 Red**：棋色與規劃不同
- **需求依據**：FR-018、US1-8

#### FE-07 房滿或失效時呈現原因

- **類型**：TDD Slice
- **介面／seam**：F1／房碼加入
- **意圖**：防止房碼拒絕時沒有正確原因
- **前置條件**：環境「頁面」；一組由兩頁建立雙席等候房，另一組由唯一玩家離房使房碼失效；另開 C 頁
- **輸入**：C 在兩個獨立組填暱稱小美與對應房碼，點「加入房間」
- **觀測通道**：C 的入房表單與既有房間頁
- **預期輸出**：依組顯示「房間已滿」或「找不到房間，或房碼已失效」，C 未取得席
- **必須不變**：房滿組的原兩席保留；失效組保持沒有有效席
- **預期 Red**：C 成功入房或未收到該組的拒絕原因
- **需求依據**：FR-002、FR-007、US1-2

#### FE-08 等候離房釋席並清準備

- **類型**：TDD Slice
- **介面／seam**：F1／等候畫面
- **意圖**：防止補位後沿用舊準備
- **前置條件**：環境「頁面」；A 以暱稱小明建房，B 以暱稱小華及原房碼加入，A 點「準備」
- **輸入**：B 點「離開房間」；A 畫面首次顯示後，C 填小美與原房碼點「加入房間」
- **觀測通道**：A 等候畫面及 C 進房畫面
- **預期輸出**：補位前 A 為唯一席且未準備；C 可加入同房，仍等待雙方準備
- **必須不變**：A 席與房碼保留
- **預期 Red**：B 離開後 A 仍顯示已準備
- **需求依據**：FR-007、US1-7

### US2 離線後在期限內續局

#### Seams

| 介面 | 公開 seam（最早可用） | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D2、D3 | OnlineRoomStore.play、savedGame、moves、members（US1 DB-01 至 DB-04）；sync（DB-05）、assessRooms（DB-06）、leave（DB-10） | 首讀的裁定、棋步、最後在線和部分歸因 | HTTP 映射與線上排程接線 |
| B2、B3 | moves（US1 BE-07 起）、sync（US1 BE-06 起）、leave（US1 BE-18 起）；候選 OnlineRoomService.play/leave/sync 未有完整可隔離接線 | 實際身分及裁定回應 | 排程先提交時的獨立歸因 |
| F3 | 原頁面重整、斷線（FE-09 起）、確認離開（FE-10） | 暫停與合法原位恢復提示 | 誰先提交 |

時序控制依 research §3–4 與環境「資料庫、時間」。HTTP 的 moves、leave、sync 和相應 UI 以原 Bearer 執行，保留原授權、傳輸和可見回應。OnlineRoomService 的 play、leave、sync 可帶原 authorization，宣告缺完整的隔離接線；Store play、leave、sync 以原席雜湊、相同資格及交易結果作持久化證據。OnlineRoom.play/resign/evaluate/checkIn 只覆蓋領域效果，Store addMove/createGame/addMember 等沒有等價的身分和命令語意。Store assessRooms 是定時裁定的獨立交易，能另寫逾時結果，不能代替原玩家的落子、離席或續期。Store create/join/ready 相應的 registerRoom/joinRoom/ready 與服務入口雖有原身分及收據參數，尚無其到期重播會走同一裁定交易的證據。

保存值由 savedGame、moves、members 唯讀觀察。+30 的 B=+26 組，排程可先寫 B 勝；B=+10 組，排程可先評估等待，B 的後續 sync 更可將等待改成 B 勝。其他命令（含重播）、背景評估及雙頁輪詢均可先改寫裁定。獨立 Store 案排除 HTTP、排程及其他呼叫者，HTTP 案在下一個命令前首讀保存值並保留整合觀察。savedGame 的 in_progress 只能證明無終局；對等待的持久讀取限制見文末。

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 資料一手局 | 小明手1欄1，輪 B | 資料空局，A play(原房, 原雜湊, ID16, 請求雜湊, 原局, 1, 1, T) | US1 DB-04 之後 |
| 資料錯開期限 | A=0，B=10 或 26，最後在線相差 | 資料一手局；各獨立組只在 +10 或 +26 由 B 以原雜湊呼叫 sync(原房, 原雜湊, 指定時間) | US2 DB-05 之後 |
| 資料錯開期限，B 先下 | B 手1欄1，輪 A；A=T，B=+10 或 +26 | 資料雙席，兩席 ready 指定 B 先手；B 以原雜湊 play 原局手1欄1 ID16；只由 B 在指定時間 sync | US2 DB-05 之後 |
| HTTP 錯開期限，B 先下 | B 手1欄1，輪 A；A=T，B=+10 或 +26 | 雙席指定 B 先手準備；B 送 move(1,1,5)，此後僅 B 在指定時間 sync | US2 BE-21 之後 |
| HTTP 錯開期限 | A=0，B=10 或 26 | 一手局；各獨立組只在 +10 或 +26 由 B POST sync | US2 BE-21 之後 |

#### DB-05 同步只續本人期限

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members、savedGame、moves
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
- **意圖**：防止本次命令返回時應有的終局尚未提交
- **前置條件**：Fixture「資料錯開期限，B 先下」B=+26；環境「資料庫」的停止 HTTP 組
- **輸入**：A 於 +30 呼叫 play(原房、原雜湊、ID40、請求雜湊, 原局, 2, 2, Instant T+30)
- **觀測通道**：命令返回或拒絕後，由獨立連線先讀 savedGame(原房)、members(原房)、moves(原局)；首讀前沒有其他命令
- **預期輸出**：首讀 timeout、勝方 B
- **必須不變**：原局、原手1欄1、A 和 B 均在席且時間分別 T、T+26
- **預期 Red**：首讀仍為 in_progress 或已保存不同勝方；應為 timeout、勝方 B
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-09 B 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止本次命令返回時應有的終局尚未提交
- **前置條件**：Fixture「資料錯開期限」B=+26；環境「資料庫」的停止 HTTP 組
- **輸入**：B 於 +30 呼叫 play(原房、原雜湊、ID40、請求雜湊, 原局, 2, 2, Instant T+30)
- **觀測通道**：命令返回或拒絕後，由獨立連線先讀 savedGame(原房)、members(原房)、moves(原局)；首讀前沒有其他命令
- **預期輸出**：首讀 timeout、勝方 B
- **必須不變**：原局、原手1欄1、A 和 B 均在席且時間分別 T、T+26
- **預期 Red**：首讀仍為 in_progress 或已保存不同勝方；應為 timeout、勝方 B
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-10 A 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止本次命令返回時應有的終局尚未提交
- **前置條件**：Fixture「資料錯開期限」B=+26；環境「資料庫」的停止 HTTP 組
- **輸入**：A 於 +30 呼叫 leave(原房、原雜湊、ID40、請求雜湊, Clock T+30)
- **觀測通道**：命令返回或拒絕後，由獨立連線先讀 savedGame(原房)、members(原房)、moves(原局)；首讀前沒有其他命令
- **預期輸出**：首讀 timeout、勝方 B
- **必須不變**：原局、原手1欄1、A 和 B 均在席且時間分別 T、T+26
- **預期 Red**：首讀仍為 in_progress 或已保存不同勝方；應為 timeout、勝方 B
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-11 B 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止本次命令返回時應有的終局尚未提交
- **前置條件**：Fixture「資料錯開期限」B=+26；環境「資料庫」的停止 HTTP 組
- **輸入**：B 於 +30 呼叫 leave(原房、原雜湊、ID40、請求雜湊, Clock T+30)
- **觀測通道**：命令返回或拒絕後，由獨立連線先讀 savedGame(原房)、members(原房)、moves(原局)；首讀前沒有其他命令
- **預期輸出**：首讀 timeout、勝方 B；members 恰好 A
- **必須不變**：原局、原手1欄1與 A 的時間 T
- **預期 Red**：首讀仍為 in_progress 或已保存不同勝方；應為 timeout、勝方 B
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-12 到期前合法離房先裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止把在對手逾期前已確認的離房改成對手逾期
- **前置條件**：Fixture「資料錯開期限」B=+26；停止 HTTP，且從 +26 後尚未評估
- **輸入**：B 於 +29.999999 以原雜湊、ID40、請求雜湊和對應 Clock 呼叫 leave；首次唯讀後才在 +30 評估
- **觀測通道**：離房後及 +30 評估後各由獨立連線首讀 savedGame、members
- **預期輸出**：兩次皆 resignation 且 A 勝；B 離席
- **必須不變**：A 的時間 T、原局及一手欄1保留
- **預期 Red**：結果改為 timeout 且 B 勝
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-13 A 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止等待中的棋局被本次命令錯判終局
- **前置條件**：Fixture「資料錯開期限」B=+10；環境「資料庫」的停止 HTTP 組
- **輸入**：A 於 +30 呼叫 leave(原房、原雜湊、ID40、請求雜湊, Clock T+30)
- **觀測通道**：命令返回或拒絕後，由獨立連線先讀 savedGame(原房)、members(原房)、moves(原局)；首讀前沒有其他命令
- **預期輸出**：首讀 in_progress、勝方 null
- **必須不變**：原局、原手1欄1、A 和 B 均在席且時間分別 T、T+10
- **預期 Red**：首讀變成 timeout 或 resignation，應仍無勝方
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-14 B 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止本次命令返回時應有的終局尚未提交
- **前置條件**：Fixture「資料錯開期限」B=+10；環境「資料庫」的停止 HTTP 組
- **輸入**：B 於 +30 呼叫 leave(原房、原雜湊、ID40、請求雜湊, Clock T+30)
- **觀測通道**：命令返回或拒絕後，由獨立連線先讀 savedGame(原房)、members(原房)、moves(原局)；首讀前沒有其他命令
- **預期輸出**：首讀 resignation、勝方 A；members 恰好 A
- **必須不變**：原局、原手1欄1與 A 的時間 T
- **預期 Red**：首讀仍為 in_progress 或已保存不同勝方；應為 resignation、勝方 A
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-15 B 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止等待中的棋局被本次命令錯判終局
- **前置條件**：Fixture「資料錯開期限」B=+10；環境「資料庫」的停止 HTTP 組
- **輸入**：B 於 +30 呼叫 play(原房、原雜湊、ID40、請求雜湊, 原局, 2, 2, Instant T+30)
- **觀測通道**：命令返回或拒絕後，由獨立連線先讀 savedGame(原房)、members(原房)、moves(原局)；首讀前沒有其他命令
- **預期輸出**：首讀 in_progress、勝方 null
- **必須不變**：原局、原手1欄1、A 和 B 均在席且時間分別 T、T+10
- **預期 Red**：首讀變成 timeout 或 resignation，應仍無勝方
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-16 A 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止等待中的棋局被本次命令錯判終局
- **前置條件**：Fixture「資料錯開期限，B 先下」B=+10；環境「資料庫」的停止 HTTP 組
- **輸入**：A 於 +30 呼叫 play(原房、原雜湊、ID40、請求雜湊, 原局, 2, 2, Instant T+30)
- **觀測通道**：命令返回或拒絕後，由獨立連線先讀 savedGame(原房)、members(原房)、moves(原局)；首讀前沒有其他命令
- **預期輸出**：首讀 in_progress、勝方 null
- **必須不變**：原局、原手1欄1、A 和 B 均在席且時間分別 T、T+10
- **預期 Red**：首讀變成 timeout 或 resignation，應仍無勝方
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-17 未到期對手返回後獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止尚有返回資格的 B 同步後仍未完成勝局
- **前置條件**：Fixture「資料錯開期限」B=10，無排程；+30 先獨立評估為未終局
- **輸入**：原 B 於 +39 sync，原 A 再於 +39 sync
- **觀測通道**：B 同步返回後先從獨立連線讀 savedGame、moves、members；完成首讀才由 A 同步，再讀相同保存值
- **預期輸出**：B 的首次回應後首讀即 timeout、B 勝，B 累計最後在線 +39；A 再同步不改判、不續期
- **必須不變**：原棋及 A 最後在線 T 不變
- **預期 Red**：B 返回後仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-18 到達自身期限的同步不返回

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止雙席均到期時同步把本人救回
- **前置條件**：Fixture「資料錯開期限」B=+10；停止 HTTP；於 +30 獨立評估，先讀到尚無終局
- **輸入**：B 於 +40 以原雜湊同步（Clock 為 T+40）
- **觀測通道**：命令返回或拒絕後，由獨立連線先讀 savedGame(原房)、members(原房)、moves(原局)；首讀前沒有其他命令
- **預期輸出**：首讀 void、無勝方
- **必須不變**：棋步一手、A 時間 T、B 時間 T+10
- **預期 Red**：首讀 timeout 由 B 獲勝或 B 的時間變成 +40
- **需求依據**：FR-010、FR-015、US2-4

#### DB-19 已到期同步不更新原期限

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止 A 的首次到期同步被當成返回
- **前置條件**：Fixture「資料錯開期限」，B=+26 與 +10 各獨立房；停止 HTTP，+30 之前沒有其他評估
- **輸入**：A 於 +30 用原雜湊、Clock T+30 同步
- **觀測通道**：命令返回或拒絕後，由獨立連線先讀 savedGame(原房)、members(原房)、moves(原局)；首讀前沒有其他命令
- **預期輸出**：B=+26 首讀 timeout、B 勝；B=+10 同步回傳 paused，首讀 in_progress 且無勝方
- **必須不變**：A 的時間 T、B 的原時間、原局與一手棋保留
- **預期 Red**：A 的時間變成 +30 或 B=+26 首讀仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-20 原操作重播也提交到期裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止重播捷徑略過應有裁定
- **前置條件**：Fixture「資料錯開期限」B=+26 或 +10，各獨立房；A 原手已成功，停止 HTTP
- **輸入**：+30 重送 A 的原 play(原房,原雜湊,ID16,請求雜湊,原局,1,1,+30)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令及重播收據
- **預期輸出**：原收據；B=+26 首讀 timeout 且 B 勝；B=+10 仍 in_progress 且無勝方
- **必須不變**：原兩席時間 T、T+26 或 T、T+10；棋步只有手1欄1
- **預期 Red**：原收據正確但 +26 組首讀 in_progress，或 +10 組錯成有勝方
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-21 5 秒暫停

- **類型**：TDD Slice
- **介面／seam**：B3、B2／sync、moves
- **意圖**：防止暫離門檻後仍接受落子
- **前置條件**：Fixture「一手局」；B 於 +4 同步
- **輸入**：B 在 +4.999999 或 +5 同步，再 move(2,2,40)，各獨立房
- **觀測通道**：sync 與 moves 回應；moves 完成即首讀 savedGame 和 moves，再允許下一次同步
- **預期輸出**：門檻前 playing、200；門檻時 paused、409 / GAME_PAUSED
- **必須不變**：暫停組原盤、回合、棋步與結果保留
- **預期 Red**：+5 後手2仍成功
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-22 主動離房認輸

- **類型**：TDD Slice
- **介面／seam**：B3／leave、sync
- **意圖**：防止離房漏判認輸
- **前置條件**：Fixture「一手局」
- **輸入**：於 +1 A 先 leave ID40，首讀完成才由 B sync
- **觀測通道**：leave 回應後立即 savedGame、members 及 moves，之後觀測 B sync
- **預期輸出**：leave 200；首讀 resignation、B 勝且僅 B 在席；B 看到 resignation、winnerMemberId 為 B、status finished
- **必須不變**：一手盤與原局保留
- **預期 Red**：leave 已回 200，首讀仍為 in_progress 或仍有 A 席
- **需求依據**：FR-008、FR-015、US2-1

#### BE-23 期限內原位復原

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止重啟後未到期的原身分遺失原棋局
- **前置條件**：Fixture「HTTP 錯開期限」B=26；停止後端、保留資料庫
- **輸入**：於 +29.999999 重啟，A 用原憑證送第一個 sync；其餘客戶在此之前不請求
- **觀測通道**：首個 sync 回應及 savedGame、members、moves
- **預期輸出**：A 200、原房原局原席、playing、一手且輪 B
- **必須不變**：上一手、房、局、A 席及結果保留
- **預期 Red**：A 的 youMemberId 與原席不同或回傳空盤
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-24 房碼不能接管舊席

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止原席被僅持有房碼的訪客接管
- **前置條件**：Fixture「HTTP 錯開期限」B=+26；A 尚未返回但仍在期限內
- **輸入**：於 +29.999999 由 C 持原 code、ID41、暱稱小美送 join
- **觀測通道**：HTTP 回應與 members 首讀
- **預期輸出**：拒絕加入，C 未取得舊席
- **必須不變**：A、B 原席保留
- **預期 Red**：C 201 且取得房內席
- **需求依據**：FR-011、US2-3

#### BE-25 到期交錯 A move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限，B 先下」；輪 A；B=+26 或 +10，各獨立組
- **輸入**：+30 由 A 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險
- **預期輸出**：403 / RECONNECT_EXPIRED；+26 首讀 timeout、B 勝；+10 首讀 in_progress、無勝方
- **必須不變**：A、B 二席及各自原時間與棋步保留
- **預期 Red**：到期 A 得到 200 或首讀新增手2。若 +26 組因排程補寫才讀到 B 勝，DB-08 的無排程首讀仍會看到 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-26 到期交錯 B move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」；輪 B；B=+26
- **輸入**：+30 由 B 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險
- **預期輸出**：409 / GAME_FINISHED；首讀 timeout、B 勝
- **必須不變**：原一手、二席與原時間保留
- **預期 Red**：回應 200 或首讀多一手；漏判另由 DB-09 首讀辨識
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-27 到期交錯 A leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」；B=+26
- **輸入**：+30 由 A 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 timeout、B 勝
- **必須不變**：二席仍在席且時間不變，原一手保留
- **預期 Red**：A 被釋席；漏判另由 DB-10 首讀辨識
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-28 到期交錯 B leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」；B=+26
- **輸入**：+30 由 B 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險
- **預期輸出**：200、room=null；首讀 timeout、B 勝且僅 A 在席
- **必須不變**：A 時間 T 及原棋步保留
- **預期 Red**：先認輸而變為 A 勝、或 B 未釋席；隔離對應 DB-11
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-29 到期交錯 A leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止到期離房錯誤釋放原席
- **前置條件**：Fixture「HTTP 錯開期限」；B=+10
- **輸入**：+30 由 A 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 in_progress、無勝方
- **必須不變**：二席仍在席且時間不變，原一手保留
- **預期 Red**：A 離席或首讀有勝方；隔離對應 DB-13
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-30 到期交錯 B leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」；B=+10
- **輸入**：+30 由 B 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險
- **預期輸出**：200、room=null；首讀 resignation 且 A 勝，僅 A 在席
- **必須不變**：A 時間 T 及原棋步保留
- **預期 Red**：首讀仍等待、錯判 timeout 或 B 仍在席；隔離對應 DB-14
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-31 到期交錯 B move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」；輪 B；B=+10
- **輸入**：+30 由 B 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險
- **預期輸出**：409 / GAME_PAUSED；首讀 in_progress、無勝方
- **必須不變**：二席時鐘及原棋步保留
- **預期 Red**：回應 200、保存手2 或 B 被續期；隔離對應 DB-15
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-32 到期重播收據

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／create、join、ready、moves
- **意圖**：防止到期重播以當前快照代替原收據
- **前置條件**：Fixture「HTTP 錯開期限」，B=+26 或 +10；保存 A 的建房、準備及手1收據。加入重播另用 B 最後在線 T、A 於 +26 或 +10 同步的房
- **輸入**：各獨立房於 +30 只重送一個原成功請求。A 建房 ID1 暱稱小明、A 在原房 ready ID3、A 在原局 move(1,1,5)，或 B join ID2 以原 code 及暱稱小華；各用該操作的原 Bearer
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險；首讀完成才用重播者原憑證同步
- **預期輸出**：建房與加入回原 201、準備與落子回原 200，receipt 逐欄等於原成功回應。room.canAct=false、messages=[]；對手 +26 組為 finished、timeout 且對手勝，+10 組為 paused 且無勝方
- **必須不變**：重播前棋步及原最後在線保留
- **預期 Red**：相同操作回 403、receipt 被現在勝負改寫，或仍回 canAct=true；play 的隔離提交由 DB-20 觀察
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### FE-09 斷線後返回或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3／原頁面重整及棋盤
- **意圖**：防止有已確認棋步的雙頁無法續接裁定
- **前置條件**：Fixture「雙頁一手局」；環境「時間」
- **輸入**：
  1. 在獨立的一手局阻隔 A 的同步，B 於 +4、+5 同步；觀察 B。
  2. 兩個獨立一手局僅 B 在 +26 同步，阻隔下一次自動輪詢。復原組 A 於 +29.999999 解除阻隔並原頁重整，逾期組於 +30 執行同樣操作。
- **觀測通道**：兩頁狀態、席、回合與已確認盤面
- **預期輸出**：
  1. B 在 +5 顯示「等待重連」，保留盤面且鎖盤。
  2. 復原組 A 回同房原席、雙頁仍一手且輪 B；逾期組 A 可見 B 獲勝及逾時原因，無法落子。
- **必須不變**：已確認手1保留
- **預期 Red**：復原組換了席或逾期組仍可落子
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-10 離房後對手勝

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
| B4、D4 | GET/POST messages（BE-33 起）、保留 DB 重啟（BE-41） | 存取、順序、重送與重啟 | 單獨請求與排程的寫入歸因 |
| B3 | sync（US1 BE-06 起） | 過期快照的 messages 過濾 | 瀏覽器文字節點 |
| F4 | 聊天輸入與清單（FE-11 起） | 暱稱、順序、純文字、房外與錯誤提示 | 資料層交易中斷點 |

B4 的 POST messages 與聊天 UI 是已知的發訊候選。後者會經前景同步；保留 FE-11 呈現、POST 的身分和收據。現有 Service、Store 與 Domain 宣告沒有同義發訊交易入口；GET messages 只讀有權者的清單，不更新棋局或最後在線。B3 sync 和背景評估可另寫裁定，Store play 重播不能代替消息重播。首讀先取保存的棋局與時間，排程歸因限制見文末。

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 有訊息局 | 一手盤與 A 的「先走」 | 一手局，A POST messages ID50、messageText 先走 | US3 BE-33 之後 |
| 雙訊息局 | 一手盤，A「先走」、B「收到」 | 有訊息局，再由 B POST messages ID51、messageText 收到 | US3 BE-33 之後 |
| 雙頁雙訊息局 | A「先走」，B「收到」 | 雙頁一手局，雙方依序各傳一則 | US3 FE-11 之後 |

#### BE-33 房內發訊與讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止發訊未保存原文
- **前置條件**：Fixture「一手局」
- **輸入**：A 送 ID50、messageText 先走；A、B 各 GET messages
- **觀測通道**：POST 回應的 room.game 與 receipt；立即由獨立連線讀 savedGame、moves，再以雙方 GET 讀清單
- **預期輸出**：POST 200；GET 200 且恰好一則，nickname 小明、messageText 先走、原 A senderMemberId、兩頁序號相同
- **必須不變**：盤、手數、回合及結果保留
- **預期 Red**：B 讀到空清單
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-34 房外GET

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止房外身分取得聊天權限
- **前置條件**：Fixture「有訊息局」
- **輸入**：C 憑有效獨立身分，向原 roomId GET
- **觀測通道**：C 回應及 A 再 GET
- **預期輸出**：403 / ROOM_FORBIDDEN、回應不含原訊息
- **必須不變**：有權 A 或 B 立即 GET 仍恰好原一則，發者、原文及序號相同
- **預期 Red**：C 回應 200
- **需求依據**：FR-013、SC-005、US3-2

#### BE-35 房外POST

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止房外身分取得聊天權限
- **前置條件**：Fixture「有訊息局」
- **輸入**：C 憑有效獨立身分，向原 roomId POST，body ID51、messageText 闖入
- **觀測通道**：C 回應及 A 再 GET
- **預期輸出**：403 / ROOM_FORBIDDEN、回應不含原訊息
- **必須不變**：有權 A 或 B 立即 GET 仍恰好原一則，發者、原文及序號相同
- **預期 Red**：C 回應 200
- **需求依據**：FR-013、SC-005、US3-2

#### BE-36 空白

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止純空白訊息被接受
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 送 ID51、messageText 為兩個空白
- **觀測通道**：POST 回應及 B GET
- **預期輸出**：400 / MESSAGE_BLANK
- **必須不變**：有權 A 或 B 立即 GET 仍恰好原一則，發者、原文及序號相同
- **預期 Red**：回應 200、code 不是 MESSAGE_BLANK，或 GET 新增拒絕的內容
- **需求依據**：FR-013、US3-2

#### BE-37 超長

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止 Unicode 字數邊界判錯
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 用 ID51 分別在獨立房送 101 個好或 101 個 😀
- **觀測通道**：POST 回應及 B GET
- **預期輸出**：400 / MESSAGE_TOO_LONG
- **必須不變**：有權 A 或 B 立即 GET 仍恰好原一則，發者、原文及序號相同
- **預期 Red**：回應 200、code 不是 MESSAGE_TOO_LONG，或 GET 新增拒絕的內容
- **需求依據**：FR-013、US3-2

#### BE-38 合法字數

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止 Unicode 字數邊界判錯
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 送 ID51、messageText 為各一組 1、99、100 個 😀
- **觀測通道**：POST 回應及 B GET
- **預期輸出**：200，各組清單增加一條原樣字串
- **必須不變**：A 原訊息內容、序與棋局保留
- **預期 Red**：100 個 😀 被拒為 MESSAGE_TOO_LONG，或成功但清單沒有同一則原字串
- **需求依據**：FR-012、FR-013

#### BE-39 重播同一訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止訊息重播新增重複列
- **前置條件**：Fixture「有訊息局」
- **輸入**：A 同時兩次重送 ID50、messageText 先走；兩次回應後立即 GET
- **觀測通道**：收據及雙 GET
- **預期輸出**：兩次均為 200 且同原收據；清單恰好原一條先走
- **必須不變**：原訊息序號與棋步不變
- **預期 Red**：第一次重播後有第二條先走
- **需求依據**：FR-012、FR-016、US3-1

#### BE-40 並行新訊息一致排序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止並行訊息序號重複或遺失
- **前置條件**：Fixture「有訊息局」
- **輸入**：A 用 ID51 發「再來」與 B 用 ID52 發「收到」同時送出；兩回應後 GET
- **觀測通道**：兩個 POST 收據、兩席 GET
- **預期輸出**：兩請求均 200；後兩則序號相異，兩席各按升序讀到三則且後兩則各恰好一次
- **必須不變**：原訊息的原文及序號保留
- **預期 Red**：兩條新訊息序號相同、或兩頁讀到的順序不同
- **需求依據**：FR-012、FR-016、US3-1

#### BE-41 重啟後原訊息順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止重啟遺失已確認訊息
- **前置條件**：Fixture「雙訊息局」；先保存兩席 GET、原房原席及一手棋的公開輸出
- **輸入**：於 +1 停止後端，再連同一資料庫啟動；兩原憑證先各 GET，之後 sync
- **觀測通道**：重啟前後的 GET、savedGame、members 與其後的同步快照
- **預期輸出**：依序小明先走、小華收到，兩序號同重啟前
- **必須不變**：席、局、先前的已確認棋步與結果保留
- **預期 Red**：重啟後訊息清單空
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-42 到期界線發訊 A

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止到期時發訊改變席位的在線確認時間
- **前置條件**：Fixture「有訊息局」；僅 B 在 +26 sync，此後無其他客戶請求
- **輸入**：+30 由 A 送 ID51、messageText 還在嗎
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險；唯讀保存值完成後才以 B 原憑證 GET messages
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 timeout、B 勝；B 的 GET 恰好原一則「先走」
- **必須不變**：原訊息、原局與棋步保留，A 時間 T、B 時間 T+26
- **預期 Red**：回應 403 且清單如預期，但首讀 A 或 B 的時間被改為 +30
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-43 到期界線發訊 B

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止到期時發訊改變席位的在線確認時間
- **前置條件**：Fixture「有訊息局」；僅 B 在 +26 sync，此後無其他客戶請求
- **輸入**：+30 由 B 送 ID51、messageText 還在嗎
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險；唯讀保存值完成後才以 B 原憑證 GET messages
- **預期輸出**：200，收據含 B 原身分與訊息「還在嗎」；首讀 timeout、B 勝；B 的 GET 恰好原一則及新一則「還在嗎」，新增者為 B、序號較大
- **必須不變**：原訊息、原局與棋步保留，A 時間 T、B 時間 T+26
- **預期 Red**：回應 200 且清單已增加一筆，但首讀 B 的時間被改為 +30
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-44 到期界線發訊 A

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止到期時發訊改變席位的在線確認時間
- **前置條件**：Fixture「有訊息局」；僅 B 在 +10 sync，此後無其他客戶請求
- **輸入**：+30 由 A 送 ID51、messageText 還在嗎
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險；唯讀保存值完成後才以 B 原憑證 GET messages
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 in_progress、無勝方；B 的 GET 恰好原一則「先走」
- **必須不變**：原訊息、原局與棋步保留，A 時間 T、B 時間 T+10
- **預期 Red**：回應 403 且清單如預期，但首讀 A 或 B 的時間被改為 +30
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-45 到期界線發訊 B

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止到期時發訊改變席位的在線確認時間
- **前置條件**：Fixture「有訊息局」；僅 B 在 +10 sync，此後無其他客戶請求
- **輸入**：+30 由 B 送 ID51、messageText 還在嗎
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險；唯讀保存值完成後才以 B 原憑證 GET messages
- **預期輸出**：200，收據含 B 原身分與訊息「還在嗎」；首讀 in_progress、無勝方；B 的 GET 恰好原一則及新一則「還在嗎」，新增者為 B、序號較大；room.status=paused、A expired、B away
- **必須不變**：原訊息、原局與棋步保留，A 時間 T、B 時間 T+10
- **預期 Red**：回應 200 且清單已增加一筆，但首讀 B 的時間被改為 +30
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-46 到期遮蔽訊息及原收據

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members、GET messages
- **意圖**：防止到期聊天重播改寫原收據或夾帶他人的訊息
- **前置條件**：Fixture「雙訊息局」；分別只由 B 在 +26 或 +10 同步
- **輸入**：於 +30 由 A 原憑證重播 ID50、messageText 先走；完成首讀才以 B 原憑證 GET messages
- **觀測通道**：HTTP 回應後立即由獨立連線讀 savedGame、members、moves；期間無其他客戶請求。排程限制見風險；重播的 receipt、room 與 B 的 GET 清單
- **預期輸出**：200、完整原收據（含 A 的原收據訊息）；room.canAct=false、messages=[]。B=+26 時首讀 timeout 且 B 勝，+10 時 in_progress 且快照為 paused。B 的清單恰好原兩條
- **必須不變**：兩席最後在線、原棋步及已確認訊息序號不變
- **預期 Red**：原訊息收據遭拒、快照夾帶「收到」，或 B 讀到第三則「先走」
- **需求依據**：FR-010、FR-013、FR-016

#### BE-47 到期 GET 拒絕聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／GET messages、savedGame、members
- **意圖**：防止到期成員透過聊天清單看到任何房內訊息
- **前置條件**：Fixture「雙訊息局」；B 在 +26 或 +10 同步，+30 A 到期後先以 A 同步完成應有裁定並讀取基線
- **輸入**：A 用原 Bearer GET messages；完成首讀後 B 用原 Bearer GET messages
- **觀測通道**：兩個 GET 回應、savedGame、members、moves
- **預期輸出**：A 403 / ROOM_FORBIDDEN，回應不含任何房內訊息；B 仍可讀恰好原兩則
- **必須不變**：席位時間、裁定及原棋步不變
- **預期 Red**：A 的回應含有「先走」或「收到」
- **需求依據**：FR-010、FR-013

#### BE-48 到期同步遮蔽聊天

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／sync、savedGame、members
- **意圖**：防止到期同步快照洩漏聊天清單
- **前置條件**：Fixture「雙訊息局」；僅 B 在 +26 或 +10 同步
- **輸入**：+30 A 用原憑證 sync；首讀完成後 B GET messages
- **觀測通道**：sync 回應、savedGame、members 與 B 的 GET
- **預期輸出**：200、canAct=false、messages=[]；+26 組終局且 B 勝，+10 組 paused；B 仍讀得原兩則
- **必須不變**：A 的原期限、原盤及原訊息清單不變
- **預期 Red**：A 快照顯示任一原訊息或被意外續期
- **需求依據**：FR-010、FR-013

#### FE-11 雙頁與房外訪客驗證聊天

- **類型**：Acceptance Journey
- **介面／seam**：F4／聊天
- **意圖**：防止重整破壞聊天順序
- **前置條件**：Fixture「雙頁一手局」及 C 獨立頁
- **輸入**：
  1. A 在聊天送出「先走」，B 再送出「收到」。
  2. A 原分頁重整。
  3. C 以獨立房外頁嘗試用原房碼進房，不取得原席。
- **觀測通道**：兩個成員頁的聊天清單及第三頁可見內容
- **預期輸出**：
  1. 兩頁依序顯示小明先走、小華收到。
  2. 兩頁保持同樣發者、內容與順序。
  3. C 未取得房內聊天介面，也未看見任何訊息；兩成員頁仍恰好原兩條。原房直接讀寫的拒絕由 BE-34、BE-35 驗證。
- **必須不變**：手1與 B 回合保留
- **預期 Red**：重整後兩頁順序不同
- **需求依據**：FR-012、FR-013、FR-015、SC-005、US3-1、US3-2

#### FE-12 純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止把純文字標記當成 HTML
- **前置條件**：Fixture「雙頁雙訊息局」
- **輸入**：A 傳送 <b>將軍</b>
- **觀測通道**：B 清單文字與呈現
- **預期輸出**：顯示字面 <b>將軍</b>
- **必須不變**：原兩筆與棋盤不變
- **預期 Red**：只顯示粗體的將軍
- **需求依據**：FR-014、US3-3

#### FE-13 不合法聊天保留草稿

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
| NFR-001 | 兩前景已連線本機頁，每手從落子成功確認到對手看到該手及新回合狀態 ≤2 秒 | Acceptance Journey 實測並直接斷言 | FE-01 |

## 需求涵蓋

| 需求 | 案例 |
| --- | --- |
| FR-001 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | DB-02、BE-03、BE-04、BE-19、FE-07 |
| FR-003 | DB-03、BE-05、BE-06、FE-01 |
| FR-004 | BE-06、BE-07、FE-01、FE-02、FE-03 |
| FR-005 | DB-04、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、DB-08、DB-09、DB-15、DB-16、BE-21、BE-25、BE-26、BE-31 |
| FR-006 | BE-16、BE-17、FE-01 |
| FR-007 | BE-18、BE-19、FE-07、FE-08 |
| FR-008 | DB-10、DB-11、DB-12、DB-13、DB-14、BE-22、BE-27、BE-28、BE-29、BE-30、FE-10 |
| FR-009 | DB-05、BE-21、FE-09 |
| FR-010 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、BE-21、BE-23、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、FE-09、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48 |
| FR-011 | BE-23、BE-24、FE-09 |
| FR-012 | BE-33、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、FE-11 |
| FR-013 | BE-32、BE-34、BE-35、BE-36、BE-37、BE-38、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、FE-11、FE-13 |
| FR-014 | FE-12 |
| FR-015 | DB-01、DB-04、BE-16、BE-17、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、BE-22、BE-23、BE-33、BE-41、FE-11 |
| FR-016 | DB-01、DB-02、DB-03、DB-04、BE-01、BE-02、BE-05、BE-13、BE-15、BE-18、BE-20、DB-06、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-20、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-39、BE-40、BE-42、BE-43、BE-44、BE-45、BE-46 |
| FR-017 | FE-04、FE-05 |
| FR-018 | FE-06 |
| NFR-001 | FE-01 |
| SC-001 | FE-01 |
| SC-002 | FE-01 |
| SC-003 | DB-04 |
| SC-004 | BE-23、FE-09、BE-41 |
| SC-005 | BE-33、BE-34、BE-35、FE-11 |
| US1-1 | BE-01、BE-02、FE-01 |
| US1-2 | DB-02、BE-03、BE-04、BE-19、FE-07 |
| US1-3 | DB-03、BE-05、BE-06、FE-01 |
| US1-4 | BE-07、FE-01、FE-02 |
| US1-5 | BE-08、BE-09、BE-10、BE-11、BE-12 |
| US1-6 | BE-16、BE-17、FE-01 |
| US1-7 | BE-18、BE-19、FE-08 |
| US1-8 | FE-04、FE-05、FE-06 |
| US2-1 | BE-22、FE-10 |
| US2-2 | DB-05、BE-21、FE-09 |
| US2-3 | BE-23、BE-24、FE-09 |
| US2-4 | DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、FE-09 |
| US3-1 | BE-33、BE-39、BE-40、BE-41、FE-11 |
| US3-2 | BE-34、BE-35、BE-36、BE-37、FE-11、FE-13 |
| US3-3 | FE-12 |

畫面配色、文字渲染、既有模式與雙頁效能由前端驗證，後端無可對應畫面。錯誤代碼、競態提交、期限精度及收據逐欄對照由後端驗證，瀏覽器不能可靠安排相同的請求交錯。頁面旅程仍斷言實際可見結果。

## 風險與未涵蓋

- research §3–4 只證實 MySQL 測試入口、時鐘與 SELECT 摘錄。HTTP 排程可能先提交，凍結時鐘不能排除該寫入。獨立資料層案例對應 HTTP 之外的持久化保護，HTTP 案保留身分、回應、可見狀態與整合路由。
- 沒有足夠證據可在不啟動排程的條件下單獨建立完整 OnlineRoomService。OnlineRoom 的 evaluate/checkIn/resign 只測領域，無原憑證與提交，不能承接原交易保護。GET messages 只能觀察有權者的清單；訊息寫入目前只有 HTTP 合約，BE-42 至 BE-46 的裁定來源尚不能可靠分離。
- 尚無可公開控制的 SQL 中間失敗或提交中斷點，也未證明背景評估交易的故障注入，因此只規劃已提交結果與重送，原子回滾的故障分支待可控條件。
- API 錯誤 message 未提供所有精確文案，使用回應 code 和有意義提示。人機的完整既有策略未見來源，只驗規格所述入口、電腦應手與輸入鎖。

- BE-25 至 BE-32、BE-42 至 BE-46 的 HTTP 證據包含原憑證、傳輸、回應及首讀保存值。B=+26 時排程可先寫逾時結果；時鐘固定不足以確立執行順序。DB-08、DB-09、DB-10、DB-11、DB-13、DB-14、DB-15、DB-16、DB-17、DB-20、DB-12、DB-18、DB-19 只就各自的同前提 Store 操作驗證保存效果，不能證明 HTTP 排程接線。發訊和非落子重播缺等價隔離入口，尚無法辨識命令自身完成逾時裁定的次序。
- B=+10 的等待分支，首讀 in_progress、無勝方及兩席原時間只顯示結果沒有被提前改判；缺少公開唯讀的已保存 paused 證據。成功回應或畫面中的 paused 能驗可見狀態。另缺少已釋席者的唯讀最後在線值，DB-11、DB-14 與 BE-28、BE-30 只由離席、勝方、A 的原時間與棋步證明可見交易結果。
- 等候房與房外頁面提供拒絕或不顯示清單的可見保護；資料未提供由訪客頁直接送出房內 GET／POST 的使用者入口，這兩項授權由 BE-34、BE-35 保護。實際排程觸發及失敗重試仍待公開可控條件。
