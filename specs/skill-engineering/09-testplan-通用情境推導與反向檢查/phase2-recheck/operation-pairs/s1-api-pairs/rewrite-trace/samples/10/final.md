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
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml online_room_presence.last_seen_at、online_room_members.active_seat | US2 | 後端測試 |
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
- **頁面**：本機瀏覽器驗收前後端使用 5194、8194，後端整合 HTTP 使用隨機埠。各玩家分頁獨立，訪客另用第三頁。雙頁時間邊界需接上可控業務時鐘，延遲案例只延遲指定快照。

## 測試案例

### 比對方式

等於、同一與不變指欄位逐值相等且陣列順序相同。恰好指只有列出的項目。不含指整個指定回應未揭露，空清單為 []，空識別為 null。鎖盤指七欄皆不可落子。座標以（欄、列）表示，左起欄 1，底列 1。保存值以前後公開讀取對照。清單「依序」逐項比較，唯一序號須各不相同且依整數遞增。≤2 秒以同一單調時鐘的兩個時間戳相減。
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
- **觀測通道**：兩請求回傳後立即 members(房901)
- **預期輸出**：並行恰一方有准入且恰兩席；只有 B 的組回傳 B 新席，席表恰為 A、B
- **必須不變**：A 原席不變
- **預期 Red**：兩請求均回傳准入，或席表超過兩席
- **需求依據**：FR-002、FR-016、US1-2

#### DB-03 準備只開一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.ready、savedGame
- **意圖**：防止同時準備多開一局
- **前置條件**：Fixture「資料雙席」
- **輸入**：A、B 並送原房、原雜湊、ID13/14、請求雜湊、T、A 先手；首讀後重播 B，再用 B 新 ID24 準備
- **觀測通道**：兩請求完成即首讀 savedGame(原房)、moves(原局)，記下局 ID；重播和新 ID 各次回傳後均重讀
- **預期輸出**：首讀唯一可見局、A 先手、棋步空；重播回原收據；重播及新 ID 後保存局 ID 均等於首讀
- **必須不變**：重播前後原局不變
- **預期 Red**：重播後局 ID 改變
- **需求依據**：FR-003、FR-016、US1-3

#### DB-04 同手只存一棋

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.play、moves、savedGame
- **意圖**：防止同時重送重複保存棋步
- **前置條件**：Fixture「資料空局」
- **輸入**：A 以原房、原雜湊、ID16、請求雜湊、原局、手1、欄1、T 並送兩次
- **觀測通道**：回傳的棋局快照、moves(原局)、savedGame(原房)
- **預期輸出**：同原收據；保存序列恰好手1欄1；公開快照同局、下一手為2且輪 B
- **必須不變**：原先手及局不變
- **預期 Red**：保存兩手
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建房

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止重送另建房
- **前置條件**：環境「資料庫、身分與亂數」
- **輸入**：A 送 ID1、nickname 小明兩次
- **觀測通道**：HTTP 回應；首次與重播各讀 members
- **預期輸出**：兩次 201、原房碼、原席及逐欄相同收據；members 恰好 A
- **必須不變**：首次取得的房與席不變
- **預期 Red**：第二次取得不同房碼
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 加入

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止重播加入另占席
- **前置條件**：Fixture「單席」
- **輸入**：B 送 ID2、原 code、nickname 小華兩次
- **觀測通道**：HTTP 回應；首次與重播各讀 members
- **預期輸出**：兩次 201；B 取得與 A 共房的新席，重播同一 B 席及收據；members 恰好 A、B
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
- **必須不變**：members 恰為原 A、B，識別與準備值不變
- **預期 Red**：回應 201
- **需求依據**：FR-002、US1-2

#### BE-04 房碼不存在

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止無可用房席時被加入
- **前置條件**：Fixture「單席」
- **輸入**：C 送 ID10、nickname 小美及空庫未分配且符合房碼格式的 K7M4PX（若已分配給 A，改用同格式的 FULL22）
- **觀測通道**：HTTP 回應、members 首讀
- **預期輸出**：404 / ROOM_NOT_FOUND，有拒絕原因
- **必須不變**：原房 members 仍恰好原 A
- **預期 Red**：回應 201
- **需求依據**：FR-002、US1-2

#### BE-05 雙方準備

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止準備重送重置棋局
- **前置條件**：Fixture「雙席」
- **輸入**：A ID3、B ID4，B 再重送 ID4 及新 ID24；獨立房另驗 B 先手
- **觀測通道**：A 的第一次準備回應；B 完成準備立即讀 savedGame 及兩席快照；記下共同局 ID，原 ID 重播和新 ID 各後再讀 savedGame
- **預期輸出**：首席準備無局，雙席準備後 200、兩席同一局、0 手空盤及該組指定先手；原 ID 重播回原收據，重播與新 ID 後局 ID 仍為首讀值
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
- **觀測通道**：落子回應後先讀原局 moves、savedGame，才由雙方 sync
- **預期輸出**：200；首讀恰手1欄1、同局仍 in_progress；兩席確認（1,1）為 A 色，其餘空、moveCount=1、turnNumber=2、輪 B
- **必須不變**：局與先手不變
- **預期 Red**：棋在（1,2）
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

#### BE-13 錯誤棋局識別

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止原席以其他局 ID 寫入當前局
- **前置條件**：Fixture「一手局」；以 C、D 在獨立房建立另一局並取其 gameId
- **輸入**：原 B 據原房送 ID40、另一局 gameId、手2、欄2
- **觀測通道**：落子回應後先讀原局及另一局的 savedGame 和 moves，再同步原席
- **預期輸出**：409 / STALE_TURN
- **必須不變**：兩局棋步與結果保留；原局仍手1、輪 B
- **預期 Red**：錯局 ID 的落子回應成功或原局增加一手
- **需求依據**：FR-005、US1-5

#### BE-14 房外憑證落子

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止房外 Bearer 行棋
- **前置條件**：Fixture「一手局」；C 有獨立原憑證，未加入此房
- **輸入**：C 在原房送 move(2,2,40)
- **觀測通道**：回應、savedGame 及 moves 首讀，後續 sync
- **預期輸出**：403 / ROOM_FORBIDDEN；錯誤回應不揭露原房快照
- **必須不變**：原棋步、盤面、moveCount、結果勝方均保留
- **預期 Red**：C 成功落子或讀到原房快照
- **需求依據**：FR-005、FR-016

#### BE-15 新操作識別重送已確認手

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止以新操作 ID 再保存已確認手
- **前置條件**：Fixture「空局」；A、B 用原局及欄1、欄2走完手1及手2，ID5、ID6，輪 A
- **輸入**：A 以新 ID40 送原局、手1、欄1
- **觀測通道**：回應、savedGame 及 moves 首讀，後續 sync
- **預期輸出**：409 / STALE_TURN
- **必須不變**：原棋步、盤面、moveCount、結果勝方均保留
- **預期 Red**：以新 ID 接受已確認的手1
- **需求依據**：FR-005、US1-5

#### BE-16 橫直與斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止錯判橫直與斜向連四
- **前置條件**：Fixture「空局」
- **輸入**：每組獨立，A、B 輪流 move(序號,欄,100加序號)，欄序 1,2,1,2,1,2,1；1,1,2,2,3,3,4；2,7,4,4,3,2,3,5,7,3,2,2；3,2,4,4,3,3,4,1,6,4,4,2
- **觀測通道**：逐手回應、savedGame 首讀及雙方 sync
- **預期輸出**：每一末手前的成功回應均為 in_progress；前兩組 A 第7手勝，後兩組 B 第12手勝；均 connect_four。在兩席同步前首讀保存結果與勝方，兩席同步後結果與首讀相同；終局 currentMemberId 及 turnNumber 為 null
- **必須不變**：原局與先手不變
- **預期 Red**：第 12 手連成斜向四子後仍 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 滿盤終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止錯判滿盤終局
- **前置條件**：Fixture「空局」
- **輸入**：每組獨立，A、B 輪流 move(序號,欄,100加序號)，欄序 1,2,7,4,5,6,7,1,1,1,5,7,6,3,1,3,2,1,7,6,6,6,2,4,6,5,2,2,4,2,7,7,4,3,4,4,3,3,3,5,5,5；6,6,6,6,5,1,6,1,7,7,1,7,1,3,2,2,1,1,3,7,5,3,2,4,4,4,6,5,7,7,4,3,4,3,4,2,3,5,2,5,2,5
- **觀測通道**：逐手回應、savedGame 首讀及雙方 sync
- **預期輸出**：每一末手前的成功回應均為 in_progress；第一組第42手 draw、勝方 null，第二組第42手 connect_four、B 勝。在兩席同步前首讀保存結果與勝方，兩席同步後結果與首讀相同；終局 currentMemberId 及 turnNumber 為 null
- **必須不變**：原局與先手不變
- **預期 Red**：第二組滿盤第 42 手已連四卻保存 draw
- **需求依據**：FR-006、FR-015、US1-6

#### BE-18 離房清準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／leave、members
- **意圖**：防止剩餘席沿用準備
- **前置條件**：Fixture「雙席」；A ready ID3
- **輸入**：B leave ID20，首讀後 C join ID21、暱稱小美、原 code；再由 B 重播
- **觀測通道**：各次 HTTP 回應，B 初次離房後、C 補位後及 B 重播後均首讀 members
- **預期輸出**：B 初次 200，首讀僅 A、ready=false；C 201，members 為 A 及新 C；B 重播 200、逐欄同原離房收據且 room=null
- **必須不變**：A 席與房碼保留，重播前後 C 席保留
- **預期 Red**：A 仍準備完成
- **需求依據**：FR-007、FR-016、US1-7

#### BE-19 空房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止已關房碼被接受
- **前置條件**：Fixture「單席」
- **輸入**：A leave ID20；B join ID21、原 code、nickname 小華
- **觀測通道**：離房後首讀原房 members，再觀察 join 嘗試的回應並重讀 members
- **預期輸出**：leave 200，原房 members=[]；join 404 / ROOM_NOT_FOUND，原房 members 仍為空
- **必須不變**：無，最後有效席隨離房消失
- **預期 Red**：B 得到 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-20 操作衝突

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

#### BE-21 同操作識別換動作

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D1、D2／leave、members、moves
- **意圖**：防止同一憑證的操作 ID 改動作仍生效
- **前置條件**：Fixture「一手局」
- **輸入**：A 使用原 play 的 ID5 送 leave
- **觀測通道**：回應後首讀 members、moves 與 savedGame
- **預期輸出**：409 / OPERATION_CONFLICT
- **必須不變**：A、B 原席、原局、手1及未終局結果保留
- **預期 Red**：回應 200
- **需求依據**：FR-016

#### BE-22 同操作識別換目標

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止同一憑證的已確認加入識別被用於另一房
- **前置條件**：Fixture「雙席」；C create ID21、nickname 小美，記下新房及房碼
- **輸入**：B 用原 join ID2 及暱稱小華，改為 C 的有效房碼
- **觀測通道**：回應後首讀兩房 members
- **預期輸出**：409 / OPERATION_CONFLICT
- **必須不變**：原房恰好 A、B，新房恰好 C
- **預期 Red**：取得新席或任一房席表遭修改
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
- **觀測通道**：兩前景頁畫面及每手成功 HTTP 確認的單調時鐘
- **預期輸出**：
  1. 顯示房碼與「等待朋友加入」。
  2. 顯示同房與不同座位。
  3. 顯示同一空盤、手數0，只有先手可選欄。
  4. 逐手從成功確認計到對手看見該手與新回合，每次 ≤2 秒，觀測完成後才走下一手。第七手以對手看到末手與終局為終點，雙頁同一先手勝方、七手、鎖盤。
- **必須不變**：已建房碼及雙席保留
- **預期 Red**：兩頁看見不同勝方
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 第三頁看到加入拒絕

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止第三頁無法辨識加入失敗原因
- **前置條件**：環境「頁面」；依 FE-01 步驟1–2 建雙席，另開 C 頁；獨立無效碼組使用格式有效且未分配的 K7M4PX 或 FULL22
- **輸入**：C 輸入小美與房碼，點「加入房間」；兩組各用雙席房碼或無效房碼
- **觀測通道**：C 表單及原房雙頁
- **預期輸出**：滿房組顯示「房間已滿」；無效碼組顯示「找不到房間，或房碼已失效」
- **必須不變**：C 仍在加入表單，原 A、B 座位保留
- **預期 Red**：C 取得席位或顯示錯誤原因
- **需求依據**：FR-002、US1-2

#### FE-03 等候房清準備並補位

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止新玩家沿用離房前的準備
- **前置條件**：環境「頁面」；依 FE-01 步驟1–2 建雙席，A 點「準備」；另開 C 頁
- **輸入**：B 在等候房點「離開房間」；A 看見等候畫面後，C 用原房碼加入
- **觀測通道**：A 的等候畫面、A/C 座位及準備狀態
- **預期輸出**：B 離開後只剩 A 且準備清除，顯示「等待朋友加入」；C 取得第二席，雙頁仍顯示等待準備
- **必須不變**：A 原席及原房碼保留
- **預期 Red**：A 保留已準備或 C 無法補位
- **需求依據**：FR-007、US1-7

#### FE-04 舊快照晚到

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤
- **意圖**：防止舊快照覆寫新棋
- **前置條件**：環境「頁面」；依 FE-01 步驟1–3 建立雙頁空盤
- **輸入**：先捕捉並暫緩 B 收到的同房空盤回應，A 選欄1，等 B 顯示手1和自己回合才交付較舊的空盤回應
- **觀測通道**：B 收到舊回應後首次畫面；在完成觀測前暫緩其他同步回應
- **預期輸出**：保留 1 手及 B 的回合
- **必須不變**：原房與（1,1）保留
- **預期 Red**：回到空盤
- **需求依據**：FR-004、US1-4

#### FE-05 同機雙人

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止既有模式無法繼續
- **前置條件**：環境「頁面」
- **輸入**：點「同機雙人」，依序選欄1、2
- **觀測通道**：盤面及欄按鈕
- **預期輸出**：欄1紅、欄2黃，下一手紅
- **必須不變**：先落的欄1保留
- **預期 Red**：第二手欄2仍為紅棋，未輪回紅方
- **需求依據**：FR-017、US1-8

#### FE-06 人機對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止既有模式無法繼續
- **前置條件**：環境「頁面」
- **輸入**：點「人機對戰」，玩家走欄1
- **觀測通道**：盤面及欄按鈕
- **預期輸出**：電腦走棋期間欄位停用，確認後有電腦棋並輪回玩家
- **必須不變**：先落的欄1保留
- **預期 Red**：玩家確認首手後仍只顯示一顆棋
- **需求依據**：FR-017、US1-8

#### FE-07 線上配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上桌遊呈現偏離規劃
- **前置條件**：Fixture「雙頁一手局」；B 選欄2
- **輸入**：觀察雙頁已確認的紅黃棋
- **觀測通道**：雙頁棋盤座標及瀏覽器計算樣式
- **預期輸出**：背景 #0B1630、棋色 #F76472 與 #FFD15C，字體 system-ui, -apple-system, BlinkMacSystemFont, sans-serif
- **必須不變**：欄1、欄2的底列確認落點保留
- **預期 Red**：棋色與規劃不同
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### Seams

| 介面 | 公開 seam（最早可用） | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D2、D3 | OnlineRoomStore.play、leave、sync、assessRooms 及 savedGame、moves、members（DB-05 起） | 首讀的裁定、棋步、最後在線和部分歸因 | HTTP 映射與線上排程接線 |
| B2、B3 | moves、sync、leave（BE-23 起）；候選 OnlineRoomService.play/leave/sync 未有完整可隔離接線 | 實際身分及裁定回應 | 排程先提交時的獨立歸因 |
| F3 | 原頁面重整、斷線、確認離開（FE-08 起） | 暫停與合法原位恢復提示 | 誰先提交 |

對於下列期限案例，每個列出的同步完成後才推進時鐘。A 最後在線 T，B=T+26 表示在 +30 在線，B=T+10 表示在 +30 暫離、+40 到期。HTTP 不開前景頁或其他寫入客戶，命令一回應即由獨立連線讀 savedGame、members、moves，讀完前不做其他操作。Store 組遷移後關閉 online HTTP context 並保留容器，以公開建構子和連線來源建立 Store。play 傳指定 Instant，leave、sync、assessRooms 傳指定 Clock。

| 候選公開邊界 | 可重現的效果與選擇 |
| --- | --- |
| UI 選欄、確認離開、原頁重整 | 保留互動與第一個可見結果。前景同步可能先裁定，不能識別命令的提交。 |
| HTTP moves、leave、sync 及 create/join/ready/play 原請求重播 | 保留 Bearer、目標、回應及保存結果。其他同步、發訊、落子、離房、適用的重播或定時評估可能先完成裁定。 |
| OnlineRoomService 的 play、leave、sync、create、join、ready | 接收原 authorization，缺完整建構與隔離接線的證據。 |
| Store play、leave、sync | 選來隔離原席雜湊、房局、輪手或離房資格、時間及交易結果。play 可另驗原收據重播。registerRoom、joinRoom、ready 有憑證與收據參數，跨期限是否同交易裁定仍待實作驗證。 |
| Store assessRooms | 可隔離定時裁定，不能代替原命令、釋席或續期；B 暫離且尚未到期的同步能改為 B 勝。 |
| Domain play/resign/finish/evaluate/checkIn 及 Store addMove/createGame/addMember/createRoom | 只有部分效果，缺少同一資格、命令、收據或提交，無法承接完整驗證。 |
| savedGame、moves、members | SELECT 保存值。in_progress 只證明尚無終局，members 只提供仍在席者。Store 成功回傳可驗可見狀態，HTTP 錯誤後才送的 sync 只證明當時快照。 |

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 資料一手局 | 小明手1欄1，輪 B | 資料空局，A play(原房, 原雜湊, ID16, 請求雜湊, 原局, 1, 1, T) | US1 DB-04 之後 |
| 資料錯開期限 | A=0，B=10 或 26，最後在線相差 | 資料一手局；各獨立組只在 +10 或 +26 由 B 以原雜湊呼叫 sync(原房, 原雜湊, 指定時間) | US2 DB-05 之後 |
| HTTP 錯開期限 | A=0，B=10 或 26 | 一手局；各獨立組只在 +10 或 +26 由 B POST sync | US2 BE-23 之後 |
| 資料 B 首手錯開期限 | B 首手欄1，輪 A；A=T，B=T+10 或 T+26 | 資料雙席，兩席在 T 準備（ID13/14），指定 B 先手；B 在 T 以原雜湊 play 手1欄1 ID16，之後只由 B 在指定時間 sync | US2 DB-05 之後 |
| HTTP B 首手錯開期限 | B 首手欄1，輪 A；A=T，B=T+10 或 T+26 | 雙席在 T 準備（ID3/4），指定 B 先手，B 在 T move(1,1,5)，之後只由 B 在指定時間 sync | US2 BE-23 之後 |

#### DB-05 同步只續本人期限

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members
- **意圖**：防止同步更新對手期限
- **前置條件**：Fixture「資料一手局」；環境「資料庫、時間」的無排程環境
- **輸入**：B 原雜湊於 T+10、T+26 各獨立組 sync(原房, 原雜湊, 對應時鐘)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：B lastSeenAt 分別為 T+10 或 T+26；A lastSeenAt=T
- **必須不變**：原局、手1欄1、兩原席及 A 時鐘不變
- **預期 Red**：A lastSeenAt 也被更新
- **需求依據**：FR-010、FR-015

#### DB-06 延後評估保留已生效勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、savedGame
- **意圖**：防止延後評估用現在狀態改判
- **前置條件**：Fixture「資料錯開期限」B=26；無排程環境
- **輸入**：直至 +56 才以該時鐘 assessRooms，先讀後於 +60 再評估
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首次讀 timeout、勝 B，因 A 在 +30 時 B 仍在線（4秒）；+60 同裁定
- **必須不變**：手1欄1、原局及最後在線不變
- **預期 Red**：+56 首讀錯判作廢，或 +60 覆蓋已保存的 B 勝
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-07 雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、savedGame
- **意圖**：防止兩席都逾時後仍等待
- **前置條件**：Fixture「資料錯開期限」B=10；同時到期組用「資料一手局」，兩席時間 T；均無排程
- **輸入**：+30 assessRooms 並首讀；+40 再 assessRooms 並首讀；兩席皆 T 的獨立組 +30 評估
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：B=10 組 +30 in_progress、+40 void；同時到期組 +30 void；皆無勝方
- **必須不變**：棋步一手、原局與時間不變
- **預期 Red**：+30 過早終局、+40 仍未裁定，或同時到期時產生勝方
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 A 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止到期原席的落子遭拒時遺漏逾時裁定
- **前置條件**：Fixture「資料 B 首手錯開期限」B=26，無排程、無其他寫入客戶。輪 A。
- **輸入**：+30 由原 A 呼叫 play(原房, 原雜湊, ID40, 請求雜湊, 原局, 2, 2, +30)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout、B 勝；兩原席仍在
- **必須不變**：A、B 均在席，最後在線分別 T、T+26；原局與 B 手1欄1 保留
- **預期 Red**：首讀仍 in_progress，或拒絕後仍多一手
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-09 B 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止仍在線者的落子遺漏已生效的終局
- **前置條件**：Fixture「資料錯開期限」B=26，無排程、無其他寫入客戶。輪 B。
- **輸入**：+30 由原 B 呼叫 play(原房, 原雜湊, ID40, 請求雜湊, 原局, 2, 2, +30)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout、B 勝；兩原席仍在
- **必須不變**：A、B 均在席，最後在線分別 T、T+26；原局與 A 手1欄1 保留
- **預期 Red**：首讀仍 in_progress，或終局後仍多一手
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-10 A 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止到期離房遭拒時遺漏逾時裁定
- **前置條件**：Fixture「資料錯開期限」B=26，無排程、無其他寫入客戶。
- **輸入**：+30 由原 A 呼叫 leave(原房, 原雜湊, ID40, 請求雜湊, +30 時鐘)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout、B 勝；兩原席仍在
- **必須不變**：A、B 均在席，最後在線分別 T、T+26；原局與 A 手1欄1 保留
- **預期 Red**：首讀仍 in_progress，或 A 被誤釋席
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-11 B 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止期限生效後的離房覆寫勝方
- **前置條件**：Fixture「資料錯開期限」B=26，無排程、無其他寫入客戶。
- **輸入**：+30 由原 B 呼叫 leave(原房, 原雜湊, ID40, 請求雜湊, +30 時鐘)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout、B 勝；只剩 A 在席
- **必須不變**：A=T；原局與 A 手1欄1 保留
- **預期 Red**：改判 B 認輸、移除 B 後錯判或 B 未釋席
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-12 A 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止到期者的離房破壞等待條件
- **前置條件**：Fixture「資料錯開期限」B=10，無排程、無其他寫入客戶。
- **輸入**：+30 由原 A 呼叫 leave(原房, 原雜湊, ID40, 請求雜湊, +30 時鐘)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 in_progress、無勝方；兩原席仍在
- **必須不變**：A、B 均在席，最後在線分別 T、T+10；原局與 A 手1欄1 保留
- **預期 Red**：誤判終局、釋出 A 或續期
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-13 B 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止暫離者合法離房後漏判認輸
- **前置條件**：Fixture「資料錯開期限」B=10，無排程、無其他寫入客戶。
- **輸入**：+30 由原 B 呼叫 leave(原房, 原雜湊, ID40, 請求雜湊, +30 時鐘)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 resignation、A 勝；只剩 A 在席
- **必須不變**：A=T；原局與 A 手1欄1 保留
- **預期 Red**：仍等待、錯判 timeout 且 B 勝，或 B 未釋席
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-14 B 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止把暫離者的落子當成返回
- **前置條件**：Fixture「資料錯開期限」B=10，無排程、無其他寫入客戶。輪 B。
- **輸入**：+30 由原 B 呼叫 play(原房, 原雜湊, ID40, 請求雜湊, 原局, 2, 2, +30)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 in_progress、無勝方；兩原席仍在
- **必須不變**：A、B 均在席，最後在線分別 T、T+10；原局與 A 手1欄1 保留
- **預期 Red**：落子使 B 續期、錯判 B 勝或增加棋步
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-15 A 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止到期原席的落子破壞等待條件
- **前置條件**：Fixture「資料 B 首手錯開期限」B=10，無排程、無其他寫入客戶。輪 A。
- **輸入**：+30 由原 A 呼叫 play(原房, 原雜湊, ID40, 請求雜湊, 原局, 2, 2, +30)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 in_progress、無勝方；兩原席仍在
- **必須不變**：A、B 均在席，最後在線分別 T、T+10；原局與 B 手1欄1 保留
- **預期 Red**：接受 A 的落子、續期或錯判終局
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-16 未到期對手返回後獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止返回仍有資格者被判作廢
- **前置條件**：Fixture「資料錯開期限」，各組獨立、無排程
- **輸入**：B=10 返回組在 +30 assessRooms 後由 B 於 +39 sync，首讀後 A 再於 +39 sync；B=10 到期組由 B 於 +40 首次返回 sync；B=26 組由 A 於 +30 首次返回 sync；另用 B=10 組由 A 於 +30 首次返回 sync
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：B=10 返回組首次即 timeout、B 勝，B 最後在線 +39，A 再同步維持裁定；B=10 到期組首讀 void、無勝方，B 時間 +10；B=26 組首讀 timeout、B 勝，B 時間 +26；B=10 且 A 首次返回組首讀 in_progress、無勝方，B 時間 +10
- **必須不變**：每次首讀原兩席、原局、手1欄1及 A 時間 T 保留
- **預期 Red**：B 返回後仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-17 原操作重播也提交到期裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止重播捷徑略過應有裁定
- **前置條件**：Fixture「資料錯開期限」B=26、B=10 各一房；保存 A 原手1收據；無排程
- **輸入**：+30 重送 A 的原 play(原房,原雜湊,ID16,請求雜湊,原局,1,1,+30)
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令及重播收據
- **預期輸出**：逐欄相同原收據；B=26 首讀 timeout、B 勝，B=10 首讀 in_progress、無勝方
- **必須不變**：兩原席、A=T、B 最後在線為該組準備值，原局及手1欄1不變
- **預期 Red**：收據正確但首讀 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-23 5 秒暫停

- **類型**：TDD Slice
- **介面／seam**：B3、B2／sync、moves
- **意圖**：防止暫離門檻後仍接受落子
- **前置條件**：Fixture「一手局」；B 於 +4 同步
- **輸入**：B 在 +4.999999 或 +5 同步，再 move(2,2,40)，各獨立房
- **觀測通道**：同步與落子回應；各組落子後先讀 moves、savedGame，再允許其他同步
- **預期輸出**：門檻前 playing、落子 200 且保存手2欄2；門檻時 paused、409 / GAME_PAUSED，仍恰好手1
- **必須不變**：暫停組原盤、回合、棋步與結果保留
- **預期 Red**：+5 後手2仍成功
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-24 主動離房認輸

- **類型**：TDD Slice
- **介面／seam**：B3／leave、sync
- **意圖**：防止離房漏判認輸
- **前置條件**：Fixture「一手局」
- **輸入**：+1 A leave ID40；首讀後才由 B sync
- **觀測通道**：離房回應後先讀 savedGame、members、moves，再觀察 B 快照
- **預期輸出**：leave 200；首讀 resignation、B 勝、只剩 B 在席；B 快照 status finished，同結果，currentMemberId 與 turnNumber 為 null
- **必須不變**：原局、手1欄1、B 席與首讀 B=T 保留
- **預期 Red**：B 仍讀到進行中
- **需求依據**：FR-008、FR-015、US2-1

#### BE-25 期限內原位復原

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止重啟返回原棋局時遺失已確認狀態
- **前置條件**：Fixture「HTTP 錯開期限」B=26；停止後端、保留資料庫
- **輸入**：+29.999999 重啟後 A 原憑證首個 sync；重啟前後同庫
- **觀測通道**：重啟前後保存值及 A 的 sync 回應
- **預期輸出**：A 200、原房原局原席、playing、一手且輪 B
- **必須不變**：上一手、房、局、A 席及結果保留
- **預期 Red**：A 得到新席或空盤
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-26 房碼無法接管對局原席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止只有房碼者接管尚可重連的原席
- **前置條件**：Fixture「HTTP 錯開期限」B=26，第三人 C 使用獨立憑證
- **輸入**：在 +29.999999 由 C 以原 code、ID41、nickname 小美送 join
- **觀測通道**：HTTP 回應及首讀 members、savedGame、moves
- **預期輸出**：C 加入遭拒，沒有原 A 或 B 的席位
- **必須不變**：原兩席、原局及棋步保留
- **預期 Red**：C 取得 A 的席
- **需求依據**：FR-011、US2-3

#### BE-27 到期交錯 A move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／moves、savedGame、members、moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP B 首手錯開期限」B=26、10，各獨立房、輪 A；依本節的 HTTP 首讀隔離
- **輸入**：+30 由 A 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後先讀 savedGame、members、moves；提交歸因依 DB-08、DB-15
- **預期輸出**：403 / RECONNECT_EXPIRED；B=26 首讀 timeout、B 勝，B=10 首讀 in_progress、無勝方
- **必須不變**：原局與首手保留；A、B 原席均保留，最後在線分別為 T 及該組 B 原時間
- **預期 Red**：回應走錯分支、首讀錯判、棋步增加、釋席或續期
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-28 到期交錯 B move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／moves、savedGame、members、moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=26，輪 B；依本節的 HTTP 首讀隔離
- **輸入**：+30 由 B 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後先讀 savedGame、members、moves；提交歸因依 DB-09
- **預期輸出**：409 / GAME_FINISHED；首讀 timeout、B 勝
- **必須不變**：原局與首手保留；A、B 原席均保留，最後在線分別為 T 及該組 B 原時間
- **預期 Red**：回應走錯分支、首讀錯判、棋步增加、釋席或續期
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-29 到期交錯 A leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leave、savedGame、members、moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=26；依本節的 HTTP 首讀隔離
- **輸入**：+30 由 A 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後先讀 savedGame、members、moves；提交歸因依 DB-10
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 timeout、B 勝
- **必須不變**：原局與首手保留；A、B 原席均保留，最後在線分別為 T 及該組 B 原時間
- **預期 Red**：回應走錯分支、首讀錯判、棋步增加、釋席或續期
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-30 到期交錯 B leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leave、savedGame、members、moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=26；依本節的 HTTP 首讀隔離
- **輸入**：+30 由 B 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後先讀 savedGame、members、moves；提交歸因依 DB-11
- **預期輸出**：200，收據對應原 B、原房及 ID40；首讀 timeout、B 勝且只剩 A 在席
- **必須不變**：原局與首手保留；A 保留原席及 T
- **預期 Red**：錯判勝方或 B 未離席
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-31 到期交錯 A leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leave、savedGame、members、moves、sync
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=10；依本節的 HTTP 首讀隔離
- **輸入**：+30 由 A 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後先讀 savedGame、members、moves；提交歸因依 DB-12；A 後續 sync 只補可見狀態
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 in_progress、無勝方；首讀後由已到期的 A sync，看到 paused、canAct=false
- **必須不變**：原局與首手保留；A、B 原席均保留，最後在線分別為 T 及該組 B 原時間
- **預期 Red**：回應走錯分支、首讀錯判、棋步增加、釋席或續期
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-32 到期交錯 B leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leave、savedGame、members、moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=10；依本節的 HTTP 首讀隔離
- **輸入**：+30 由 B 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後先讀 savedGame、members、moves；提交歸因依 DB-13
- **預期輸出**：200，收據對應原 B、原房及 ID40；首讀 resignation、A 勝且只剩 A 在席
- **必須不變**：原局與首手保留；A 保留原席及 T
- **預期 Red**：錯判勝方或 B 未離席
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-33 到期交錯 B move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／moves、savedGame、members、moves
- **意圖**：防止到期與命令交錯時回傳錯誤結果
- **前置條件**：Fixture「HTTP 錯開期限」B=10，輪 B；依本節的 HTTP 首讀隔離
- **輸入**：+30 由 B 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後先讀 savedGame、members、moves；提交歸因依 DB-14
- **預期輸出**：409 / GAME_PAUSED；首讀 in_progress、無勝方
- **必須不變**：原局與首手保留；A、B 原席均保留，最後在線分別為 T 及該組 B 原時間
- **預期 Red**：回應走錯分支、首讀錯判、棋步增加、釋席或續期
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-34 到期重播收據

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1、D2、D3／create、join、ready、moves、保存值讀回
- **意圖**：防止到期重播以當前快照代替原收據
- **前置條件**：每個原操作逐一用獨立房準備。create、ready、moves 用「HTTP 錯開期限」B=26 或 10，保存 A 的 create ID1 小明、ready ID3、move(1,1,5) 各原收據。join 用空局，B 最後在線 T，僅 A 於 +26 或 +10 同步，保存 B 的 join ID2、小華及原 code 的收據。
- **輸入**：+30 由已到期的原憑證重送各自的原請求，欄位與原目標逐值相同
- **觀測通道**：重播狀態碼、收據及當前快照；回應後首讀 savedGame、members、moves
- **預期輸出**：create 與 join 原 201，ready 與 moves 原 200；逐欄相同原收據。對手偏移 +26 的快照 finished 且首讀 timeout、對手勝。對手偏移 +10 的快照 paused 且首讀未終局。皆 room.canAct=false、messages=[]
- **必須不變**：無新席、新局或棋步；兩原席、各自最後在線及原手1 保留
- **預期 Red**：重播拒絕或快照可操作
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### FE-08 斷線後返回或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3／原頁面重整及棋盤
- **意圖**：防止有已確認棋步的雙頁無法續接裁定
- **前置條件**：Fixture「雙頁一手局」；環境「時間」
- **輸入**：
  1. 各用獨立房。A 在 T 落首手後斷線，不再同步；B 於 +4、+5 同步，於 +5 首次讀等待畫面。
  2. 復原組及逾期組之後均只允許 B 在 +26 同步。復原組 A 到 +29.999999 才連線並重整原頁；逾期組 A 到 +30 才重整原頁。先讀各場景的首張確認畫面，再開放持續同步。
- **觀測通道**：兩頁狀態、席、回合與已確認盤面
- **預期輸出**：
  1. B 看到「等待重連」、原盤及鎖盤。
  2. 復原組 A 保留原席，雙頁仍一手且只有 B 可選欄。逾期組第一個確認畫面顯示同一原房與席、B 獲勝和重連逾時，兩頁鎖盤。
- **必須不變**：已確認手1保留
- **預期 Red**：復原組換了席或逾期組仍可落子
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-09 離房後對手勝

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
| B4、D4 | GET/POST messages（BE-35 起）、保留 DB 重啟（BE-43） | 存取、順序、重送與重啟 | 單獨請求與排程的寫入歸因 |
| B3 | sync（US1 BE-06 起） | 過期快照的 messages 過濾 | 瀏覽器文字節點 |
| F4 | 聊天輸入與清單（FE-10 起） | 暱稱、順序、純文字、房外與錯誤提示 | 資料層交易中斷點 |

UI 傳送保留實際互動。HTTP POST messages 承擔原 Bearer、發訊、原收據及保存狀態。服務與 Store 宣告沒有發訊入口，Domain 也缺該命令。沿用 US2 首讀與時間控制；GET messages 是有權者的唯讀觀測，讀取不更新最後在線或棋局。定時評估、同步或其他適用操作仍可能先完成裁定。+30 且 B=T+10 時只靠保存的 in_progress 無法確認等待已保存，成功的 POST 快照可驗當下 paused 及兩席狀態。

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 有訊息局 | 一手盤與 A 的「先走」 | 一手局，A POST messages ID50、messageText 先走 | US3 BE-35 之後 |
| HTTP 雙訊息局 | A「先走」，B「收到」 | 有訊息局，B 於 T POST messages ID51、messageText 收到 | US3 BE-35 之後 |
| 雙頁雙訊息局 | A「先走」，B「收到」 | 雙頁一手局，雙方依序各傳一則 | US3 FE-10 之後 |

#### BE-35 房內發訊與讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止發訊未保存原文
- **前置條件**：Fixture「一手局」
- **輸入**：A 送 ID50、messageText 先走；A、B 各 GET messages
- **觀測通道**：POST 回應與其中的原局回合；首先讀 savedGame、moves，再由 A、B GET
- **預期輸出**：POST 200；GET 200 且恰好一則，nickname 小明、messageText 先走、原 A senderMemberId、兩頁序號相同
- **必須不變**：保存的原局、手1及結果保留，POST 快照仍為一手盤及輪 B
- **預期 Red**：B 讀到空清單
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-36 房外GET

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

#### BE-37 房外POST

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

#### BE-38 空白

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止 Unicode 字數邊界判錯
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 送 ID51、messageText 為兩個空白
- **觀測通道**：POST 回應後首讀 savedGame、moves，再由 B GET
- **預期輸出**：400 / MESSAGE_BLANK
- **必須不變**：清單恰好原 A 一則，內容、序號及原棋局不變
- **預期 Red**：拒絕後仍新增或替換原訊息
- **需求依據**：FR-013、US3-2

#### BE-39 超長

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止 Unicode 字數邊界判錯
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 用 ID51，獨立組分別發送 101 個「好」及 101 個 😀
- **觀測通道**：POST 回應後首讀 savedGame、moves，再由 B GET
- **預期輸出**：400 / MESSAGE_TOO_LONG
- **必須不變**：清單恰好原 A 一則，內容、序號及原棋局不變
- **預期 Red**：拒絕後仍新增或替換原訊息
- **需求依據**：FR-013、US3-2

#### BE-40 合法字數

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止 Unicode 字數邊界判錯
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 送 ID51、messageText 為各一組 1、99、100 個 😀
- **觀測通道**：POST 回應及 B GET
- **預期輸出**：200，各組清單增加一條原樣字串
- **必須不變**：A 原訊息內容、序與棋局保留
- **預期 Red**：100 個 😀 被算成超過 100 碼位並回 400 / MESSAGE_TOO_LONG
- **需求依據**：FR-012、FR-013

#### BE-41 重播同一訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止訊息重播新增重複列
- **前置條件**：Fixture「有訊息局」
- **輸入**：A 同時兩次重送 ID50、messageText 先走
- **觀測通道**：兩次收據、回應後首讀保存值及 A、B GET
- **預期輸出**：兩次皆 200、逐欄同原收據；A、B GET 均恰好原一則
- **必須不變**：原訊息序號與棋步不變
- **預期 Red**：第一次重播後有第二條先走
- **需求依據**：FR-012、FR-016、US3-1

#### BE-42 並行新訊息的房內順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止並行新訊息破壞房內一致的保存順序
- **前置條件**：Fixture「有訊息局」
- **輸入**：A ID51 發「再來」、B ID52 發「收到」，並行
- **觀測通道**：兩次收據、回應後首讀保存值及 A、B GET
- **預期輸出**：兩次 200；兩席各讀到恰好三則，每個原發者及內容各一次，兩席序號唯一且順序相同，原「先走」仍在首位
- **必須不變**：原訊息序號與棋步不變
- **預期 Red**：少一則、重複序號或兩席順序不同
- **需求依據**：FR-012、FR-016、US3-1

#### BE-43 重啟後原訊息順序

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D1、D2、D4／GET messages、sync、members、savedGame、moves
- **意圖**：防止重啟遺失已確認訊息
- **前置條件**：Fixture「HTTP 雙訊息局」；記下 A、B 重啟前 GET 清單及原席與保存棋局
- **輸入**：於 +1 停止後端後在同一庫啟動，A、B 原憑證先各 GET messages，讀完保存值後才各送原房 sync
- **觀測通道**：先比較兩份 GET，再讀 members、savedGame、moves，最後比較兩席 sync
- **預期輸出**：GET 與重啟後兩份原席快照均依序小明先走、小華收到，兩序號同重啟前；同步保留原房、原局、原席、手1欄1及輪 B
- **必須不變**：席、局、先前的已確認棋步與結果保留
- **預期 Red**：重啟後訊息清單空
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-44 到期界線發訊 A

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止到期者發訊被當成有權操作
- **前置條件**：Fixture「有訊息局」；僅 B 在 +26 sync
- **輸入**：+30 由 A 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應；立即 savedGame、members、moves；有讀取資格的 B GET 查新增或拒絕後清單
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 timeout、B 勝。B GET 恰好原 A 的「先走」，序號與發者保持。
- **必須不變**：原訊息內容與序號、原棋步、兩原席及 A=T、B=T+26 保留
- **預期 Red**：發訊結果或清單錯誤、落子狀態改變，或最後在線被刷新
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-45 到期界線發訊 B

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止在線者於逾時生效時的合法發訊結果錯誤
- **前置條件**：Fixture「有訊息局」；僅 B 在 +26 sync
- **輸入**：+30 由 B 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應；立即 savedGame、members、moves；有讀取資格的 B GET 查新增或拒絕後清單
- **預期輸出**：200；首讀 timeout、B 勝。B GET 依序恰好原「先走」及新「還在嗎」，後者為原 B 的 senderMemberId、暱稱小華及較大的唯一序號。
- **必須不變**：原訊息內容與序號、原棋步、兩原席及 A=T、B=T+26 保留
- **預期 Red**：發訊結果或清單錯誤、落子狀態改變，或最後在線被刷新
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-46 到期界線發訊 A

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止到期者在等待期間發訊被當成有權操作
- **前置條件**：Fixture「有訊息局」；僅 B 在 +10 sync
- **輸入**：+30 由 A 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應；立即 savedGame、members、moves；有讀取資格的 B GET 查新增或拒絕後清單
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 in_progress、無勝方。B GET 恰好原 A 的「先走」，序號與發者保持。
- **必須不變**：原訊息內容與序號、原棋步、兩原席及 A=T、B=T+10 保留
- **預期 Red**：發訊結果或清單錯誤、落子狀態改變，或最後在線被刷新
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-47 到期界線發訊 B

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止暫離席發訊被當成返回
- **前置條件**：Fixture「有訊息局」；僅 B 在 +10 sync
- **輸入**：+30 由 B 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應；立即 savedGame、members、moves；有讀取資格的 B GET 查新增或拒絕後清單
- **預期輸出**：200；首讀 in_progress、無勝方。B GET 依序恰好原「先走」及新「還在嗎」，後者為原 B 的 senderMemberId、暱稱小華及較大的唯一序號。 POST 快照 paused、A expired、B away。
- **必須不變**：原訊息內容與序號、原棋步、兩原席及 A=T、B=T+10 保留
- **預期 Red**：發訊結果或清單錯誤、落子狀態改變，或最後在線被刷新
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-48 到期遮蔽訊息及原收據

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST/GET messages、保存值讀回
- **意圖**：防止到期的原發訊者重播取得超出權限的快照
- **前置條件**：Fixture「HTTP 雙訊息局」；保存 A 原發訊收據，僅 B +26 或 +10 同步，各組獨立
- **輸入**：+30 由 A 原憑證重播 ID50、messageText 先走
- **觀測通道**：重播回應後先讀 savedGame、members、moves，再由具資格 B GET
- **預期輸出**：200、完整原收據含 A 的原訊息；room.canAct=false、messages=[]。B=26 之快照 finished，首讀 timeout、B 勝；B=10 之快照 paused，首讀 in_progress、無勝方。B GET 按原順序恰好原兩則
- **必須不變**：A 最後在線 T、B 為該組原時間；原房、席、棋步、原訊息順序與序號不變
- **預期 Red**：原收據缺本人訊息、快照洩漏他人訊息或重做發訊
- **需求依據**：FR-010、FR-013、FR-016

#### BE-49 到期 GET 拒絕讀取聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／GET messages、保存值讀回
- **意圖**：防止到期者透過 GET 讀取房內訊息
- **前置條件**：Fixture「HTTP 雙訊息局」；B 在 +26 sync，A 於 +30 sync 安排 timeout、B 勝，讀取並記下裁定、棋步及兩席時間
- **輸入**：固定 +30，由 A 以原憑證 GET 原房 messages
- **觀測通道**：A 的 GET 回應、操作後首讀 savedGame、members、moves，才由 B GET
- **預期輸出**：403 / ROOM_FORBIDDEN；整份回應不含原兩則，B GET 依原順序恰好原兩則
- **必須不變**：前後裁定、時間、兩席、棋步與訊息保持
- **預期 Red**：A 取得聊天清單或 GET 改變已保存的資料
- **需求依據**：FR-010、FR-013

#### BE-50 到期同步遮蔽聊天

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D3／sync、保存值讀回、GET messages
- **意圖**：防止到期同步傳回完整可操作快照
- **前置條件**：Fixture「HTTP 雙訊息局」；保存 A 原發訊收據，僅 B +26 或 +10 同步，各組獨立
- **輸入**：+30 由原 A POST sync
- **觀測通道**：sync 回應後先讀 savedGame、members、moves，再由 B GET
- **預期輸出**：兩組均 200、canAct=false、messages=[]；B=26 顯示 finished、timeout 且 B 勝；B=10 顯示 paused，首讀仍 in_progress。B GET 恰好原兩則
- **必須不變**：A 最後在線 T、B 為該組原時間；原房、席、棋步、原訊息順序與序號不變
- **預期 Red**：到期同步回傳聊天清單或續 A 時鐘
- **需求依據**：FR-010、FR-013

#### FE-10 雙頁與房外訪客驗證聊天

- **類型**：Acceptance Journey
- **介面／seam**：F4／聊天
- **意圖**：防止重整破壞聊天順序
- **前置條件**：Fixture「雙頁一手局」及 C 獨立頁
- **輸入**：
  1. A 傳「先走」，B 收到後才傳「收到」。
  2. A 原頁重整。
  3. C 以獨立頁及獨立憑證開啟線上模式並使用原房碼嘗試進入；觀察訪客可達畫面。原 roomId 的訪客讀寫由 BE-36、BE-37 驗證。
- **觀測通道**：兩個成員頁的聊天清單及第三頁可見內容
- **預期輸出**：
  1. 兩頁依序顯示小明先走、小華收到。
  2. 重整後同樣發者、內容與順序。
  3. 第三頁顯示入房拒絕且不顯示原房聊天，兩個成員頁恰好原兩條。
- **必須不變**：手1與 B 回合保留
- **預期 Red**：重整後兩頁順序不同
- **需求依據**：FR-002、FR-012、FR-013、FR-015、SC-005、US3-1、US3-2

#### FE-11 純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止把純文字標記當成 HTML
- **前置條件**：Fixture「雙頁雙訊息局」
- **輸入**：A 傳送字串 `<b>將軍</b>`
- **觀測通道**：B 清單文字與呈現
- **預期輸出**：顯示字面文字 `<b>將軍</b>`
- **必須不變**：原兩筆與棋盤不變
- **預期 Red**：只顯示粗體的將軍
- **需求依據**：FR-014、US3-3

#### FE-12 不合法聊天保留草稿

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
| FR-002 | DB-02、BE-03、BE-04、BE-19、FE-02、FE-10 |
| FR-003 | DB-03、BE-05、BE-06、FE-01 |
| FR-004 | BE-06、BE-07、FE-01、FE-04 |
| FR-005 | DB-04、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、DB-08、DB-09、DB-14、DB-15、BE-23、BE-27、BE-28、BE-33 |
| FR-006 | BE-16、BE-17、FE-01 |
| FR-007 | BE-18、BE-19、FE-03 |
| FR-008 | DB-10、DB-11、DB-12、DB-13、BE-24、BE-29、BE-30、BE-31、BE-32、FE-09 |
| FR-009 | BE-23、FE-08 |
| FR-010 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-23、BE-25、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、FE-08、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50 |
| FR-011 | BE-25、BE-26、FE-08 |
| FR-012 | BE-35、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、FE-10 |
| FR-013 | BE-34、BE-36、BE-37、BE-38、BE-39、BE-40、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50、FE-10、FE-12 |
| FR-014 | FE-11 |
| FR-015 | DB-01、DB-04、BE-16、BE-17、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-24、BE-25、BE-35、BE-43、FE-10 |
| FR-016 | DB-01、DB-02、DB-03、DB-04、BE-01、BE-02、BE-05、BE-14、BE-18、BE-20、BE-21、BE-22、DB-06、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-41、BE-42、BE-44、BE-45、BE-46、BE-47、BE-48 |
| FR-017 | FE-05、FE-06 |
| FR-018 | FE-07 |
| NFR-001 | FE-01 |
| SC-001 | FE-01 |
| SC-002 | FE-01 |
| SC-003 | DB-04 |
| SC-004 | BE-25、FE-08、BE-43 |
| SC-005 | BE-35、BE-36、BE-37、FE-10 |
| US1-1 | BE-01、BE-02、FE-01 |
| US1-2 | DB-02、BE-03、BE-04、BE-19、FE-02 |
| US1-3 | DB-03、BE-05、BE-06、FE-01 |
| US1-4 | BE-07、FE-01、FE-04 |
| US1-5 | BE-08、BE-09、BE-10、BE-11、BE-12、BE-13、BE-15 |
| US1-6 | BE-16、BE-17、FE-01 |
| US1-7 | BE-18、BE-19、FE-03 |
| US1-8 | FE-05、FE-06、FE-07 |
| US2-1 | BE-24、FE-09 |
| US2-2 | BE-23、FE-08 |
| US2-3 | BE-25、BE-26、FE-08 |
| US2-4 | DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、FE-08 |
| US3-1 | BE-35、BE-41、BE-42、BE-43、FE-10 |
| US3-2 | BE-36、BE-37、BE-38、BE-39、FE-10、FE-12 |
| US3-3 | FE-11 |

畫面配色、文字渲染、既有模式與雙頁效能由前端驗證，後端無可對應畫面。錯誤代碼、競態提交、期限精度及收據逐欄對照由後端驗證，瀏覽器不能可靠安排相同的請求交錯。頁面旅程仍斷言實際可見結果。

## 風險與未涵蓋

- research §3–4 只證實 MySQL 測試入口、時鐘與 SELECT 摘錄。HTTP 排程可能先提交，凍結時鐘不能排除該寫入。獨立資料層案例對應 HTTP 之外的持久化保護，HTTP 案保留身分、回應、可見狀態與整合路由。
- 沒有足夠證據可在不啟動排程的條件下單獨建立完整 OnlineRoomService。OnlineRoom 的 evaluate/checkIn/resign 只測領域，無原憑證與提交，不能承接原交易保護。GET messages 只能觀察有權者的清單；訊息寫入目前只有 HTTP 合約，BE-44 至 BE-48 的裁定來源尚不能可靠分離。
- 尚無可公開控制的 SQL 中間失敗或提交中斷點，也未證明背景評估交易的故障注入，因此只規劃已提交結果與重送，原子回滾的故障分支待可控條件。
- API 錯誤 message 未提供所有精確文案，使用回應 code 和有意義提示。人機的完整既有策略未見來源，只驗規格所述入口、電腦應手與輸入鎖。
- DB-12、DB-14、DB-15 與對應 HTTP 案能辨識錯終局、錯釋席、錯續期及多寫棋步。保存的 in_progress 無法分辨跳過評估與已保存等待，BE-31 後續 sync 只補可見狀態。BE-46、BE-48 的等待保存也受此限制。members 無法直接驗已離席者原 lastSeenAt，DB-11、DB-13 與對應 HTTP 案驗離席效果、勝方及仍在席者時間。
- DB-17 隔離 play 重播的提交，create、join、ready 及聊天重播仍缺等價隔離邊界。BE-34、BE-44 至 BE-48、BE-50 保留 HTTP 結果，+30 的背景逾時提交可能遮蓋漏評估。排程實際啟用、觸發、失敗重試與各命令時鐘接線需在可執行應用驗證。
- 測試環境參考提供隨機 HTTP 埠及固定 A 首手；B 首手、雙頁業務時鐘、限定同步與舊回應交付的實際控制仍需接線。BE-19 的 join 可寫入，房碼是否關閉以 404 和原 members 空表觀察，缺公開唯讀房碼查詢。FE-10 的第三頁只能驗訪客可達畫面，BE-36、BE-37 驗針對同 roomId 的房外讀寫。
