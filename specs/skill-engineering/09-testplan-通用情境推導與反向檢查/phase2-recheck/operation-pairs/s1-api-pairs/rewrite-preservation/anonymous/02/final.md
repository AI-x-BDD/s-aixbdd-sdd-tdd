# 測試計劃：四子棋線上雙人對戰

## 測試範疇

- **納入**：FR-001 至 FR-018、NFR-001、SC-001 至 SC-005。
- **不納入**：spec 的 Out of Scope 禁用線上技能，首版排除公開配對、會員、排行、再戰、單方重開、跨裝置接管及歷史清單。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1/O5、§4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4 | US1、US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml online_rooms、online_room_members、online_operation_receipts | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml online_games、online_moves | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml online_room_presence.last_seen_at；online_games.result、winner_member_id | US2、US3 | 後端測試 |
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

- **資料庫**：每案及每組獨立參數使用空的已遷移 MySQL 8.4 `connect_four_test`。重啟保持同一容器及資料。獨立資料層測試在遷移完成後關閉 online context，再使用 MySQL，不啟動背景排程。依 research §3–4 與 OnlineTestEnvironment 參考，遷移後停 HTTP context、保留容器，以公開 OnlineRoomStore 建構子及測試連線來源建立獨立入口。HTTP 整合使用參考環境的隨機埠。
- **時間**：T 固定為 2026-12-13T00:00:00Z，未指定時間均於 T。秒數相對 T，精度微秒；效能用真實經過時間。兩頁前景、連線且沒有人工延遲。
- **身分與亂數**：小明 A、小華 B、小美 C、阿仁 D；各用獨立原分頁 Bearer，重整保留。資料層直接輸入 UUID（尾碼 901 房、902 A、903 B、904 C）及 32 bytes 重複的 01、02、03 身分雜湊，操作 requestHash 用 32 bytes 重複的操作 ID 末兩個十進字元所代表的十六進位。預設 A 先手，資料層另傳 B 先手，HTTP 的 B 先手組需接通可控先手來源。真實瀏覽器若未固定，依已顯示的先手與後手映射 A、B。
- **頁面**：兩個隔離 Chromium BrowserContext，本機雙頁驗收前後端使用固定 5194、8194。雙頁時間邊界需接通服務業務時鐘並能限制各頁同步，延遲案例只延遲指定快照。

## 測試案例

### 比對方式

等於、同一與不變指欄位逐值相等且陣列順序相同。恰好指只有列出的項目。不含指整個指定回應未揭露，空清單為 []，空識別為 null。鎖盤指七欄皆不可落子。座標以（欄、列）表示，左起欄 1，底列 1。保存值以前後公開讀取對照。首讀指目標回應或拒絕後，任何會重新評估或更新的操作之前，由獨立連線讀保存值。依序比對包括數量、每項欄位和順序。
除另有指定，ID 是 body 的 operationId，ready 與 leave 的 body 僅有 operationId。B=+26 表示 B 最後在線 T+26 秒，依此類推。create 與 join 分別指 POST /api/online/rooms 與 POST /api/online/rooms/join；其他 HTTP 簡寫均以 /api/online/rooms/{roomId}/ 加上端點名稱，除 GET messages 外均為 POST。ID n 指 UUID 前綴 00000000-0000-4000-8000- 加十二位 n，重播使用原憑證和原請求。move(n,c,id) 指原 gameId、turnNumber n、columnNumber c 及 operationId id。未另寫 body 的 sync 無 body。正式生成的房碼、局及席位識別只取自建立回應。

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
| 雙頁一手局 | 頁面 A 先下欄 1 | 依 FE-01 步驟 1–3，然後先手頁選欄 1 並等兩頁確認；時間案例固定在 T 建立並確認兩席在線及首手 | US1 FE-01 之後 |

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
- **觀測通道**：兩個並行回傳均結束後先讀 members(房901)，獨發組同樣先讀
- **預期輸出**：並行組恰好一方回傳准入，members 恰好 A 與該受准入者；獨發組 B 取得新席903，members 恰好 A、B
- **必須不變**：A 原席不變
- **預期 Red**：兩次都回傳准入，即使保存只有兩席，或首讀共有三席
- **需求依據**：FR-002、US1-2

#### DB-03 準備只開一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.ready、savedGame
- **意圖**：防止同時準備多開一局
- **前置條件**：Fixture「資料雙席」
- **輸入**：各獨立房分別指定 A 或 B 先手。A、B 並送原房、原雜湊、ID13/14、請求雜湊、T、指定先手；首讀後重播 B，再以 B 新 ID24 準備並各次讀回
- **觀測通道**：各次回傳，兩人提交完成後及每次重送後立即 savedGame(原房)、moves(原局)
- **預期輸出**：每組首次保存唯一一局、先手等於該組指定席、棋步空；重播 B 有原收據
- **必須不變**：首次取得的局 ID、先手及空盤在兩種重送後仍相同
- **預期 Red**：重播後局 ID 改變
- **需求依據**：FR-003、FR-016、US1-3

#### DB-04 同手只存一棋

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.play、moves、savedGame
- **意圖**：防止同時重送重複保存棋步
- **前置條件**：Fixture「資料空局」；B 先手組使用同樣步驟但指定 B 先手
- **輸入**：各組由指定先手以原房、其原雜湊、ID16、請求雜湊、原局、手1、欄1、T 並送兩次
- **觀測通道**：回傳、moves(原局)、savedGame(原房)
- **預期輸出**：每組兩次回傳同收據及原棋局，公開回應的下一手為 2，輪到未落子的另一原席；moves 恰好保存手1欄1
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
- **輸入**：C 送 ID10、nickname 小美、已知未分配且格式合規的 K7M4PX；前提房若取到該碼，改用已知未分配的 FULL22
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
- **觀測通道**：A、B ready 回應；第二位準備完成後立即 savedGame、moves，再比較每次重送後首讀
- **預期輸出**：首席準備時無局；雙方準備後 200、0 手、空盤，savedGame 的先手為本組指定值，原 ID4 重播回原收據。兩席各自看到同一局由 BE-06 核對
- **必須不變**：雙方準備完成後首次保存的局 ID、先手與空盤在兩種重送後相同
- **預期 Red**：重送導致另一局
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 同步開局

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止雙席看到不同回合
- **前置條件**：Fixture「空局」
- **輸入**：A、B 各 POST sync
- **觀測通道**：回應
- **預期輸出**：兩原憑證各 200、同房同局、相同 6×7 空盤；moveCount=0、turnNumber=1、currentMemberId=A、youMemberId 為各自原席；只有 A 的 canAct=true
- **必須不變**：原盤不變
- **預期 Red**：兩席 currentMemberId 不同
- **需求依據**：FR-003、FR-004、US1-3

#### BE-07 合法落子

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止首手落點不在底列
- **前置條件**：Fixture「空局」；B 先手組使用同樣步驟但固定 B 先手
- **輸入**：各組由先手以原憑證送 move(1,1,5)
- **觀測通道**：回應、先讀 moves，再雙方 sync
- **預期輸出**：200；（1,1）為指定先手色，其餘空、moveCount=1、turnNumber=2、輪另一席；雙方同盤
- **必須不變**：局與先手不變
- **預期 Red**：棋在（1,2）
- **需求依據**：FR-004、FR-005、US1-4

#### BE-08 錯玩家

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止接受錯玩家的落子
- **前置條件**：Fixture「空局」
- **輸入**：B move(1,1,40)
- **觀測通道**：落子回應；先讀 savedGame、moves 的原局、結果與棋步，再同步查看可見盤面、手數及勝方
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
- **觀測通道**：落子回應；先讀 savedGame、moves 的原局、結果與棋步，再同步查看可見盤面、手數及勝方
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
- **觀測通道**：落子回應；先讀 savedGame、moves 的原局、結果與棋步，再同步查看可見盤面、手數及勝方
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
- **觀測通道**：落子回應；先讀 savedGame、moves 的原局、結果與棋步，再同步查看可見盤面、手數及勝方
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
- **觀測通道**：落子回應；先讀 savedGame、moves 的原局、結果與棋步，再同步查看可見盤面、手數及勝方
- **預期輸出**：409 / GAME_FINISHED
- **必須不變**：原棋步、盤面、moveCount、結果勝方均保留
- **預期 Red**：保存額外棋步
- **需求依據**：FR-005、US1-5

#### BE-13 房外憑證不能落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止正確棋局參數越過房席授權
- **前置條件**：Fixture「一手局」；C 持有效獨立 Bearer，無原房席
- **輸入**：C 對原房送 move(2,2,40)
- **觀測通道**：HTTP 回應及 savedGame、moves、members 首讀
- **預期輸出**：403 / ROOM_FORBIDDEN
- **必須不變**：原雙席、局、A 的手1欄1及結果保留
- **預期 Red**：C 得 200 或首讀新增手2
- **需求依據**：FR-005、FR-016

#### BE-14 舊局識別不可落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止用其他局的識別改動本局
- **前置條件**：Fixture「一手局」；另建獨立房開局，取其 gameId
- **輸入**：當前玩家 B 向原房送新 ID40、另一局 gameId、turnNumber=2、columnNumber=2
- **觀測通道**：HTTP 回應及兩局 savedGame、moves 首讀
- **預期輸出**：409 / STALE_TURN
- **必須不變**：兩局原棋步與結果不變
- **預期 Red**：原局首讀多了手2
- **需求依據**：FR-005

#### BE-15 新 ID 不能再落同一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止已保存的手以新操作 ID 再生效
- **前置條件**：Fixture「一手局」
- **輸入**：A 用新 ID40 重送同局手1欄1
- **觀測通道**：HTTP 回應和 moves、savedGame 首讀
- **預期輸出**：拒絕新操作
- **必須不變**：仍只有原手1欄1，原局、先手與結果不變
- **預期 Red**：第二次成功或首讀多出棋步
- **需求依據**：FR-005、FR-016

#### BE-16 橫直與斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止錯判橫直與斜向連四
- **前置條件**：Fixture「空局」
- **輸入**：每組獨立，A、B 輪流 move(序號,欄,100加序號)，欄序 1,2,1,2,1,2,1；1,1,2,2,3,3,4；2,7,4,4,3,2,3,5,7,3,2,2；3,2,4,4,3,3,4,1,6,4,4,2
- **觀測通道**：逐手回應及末手後 savedGame、moves 首讀；首讀後兩席才 sync
- **預期輸出**：末手前 in_progress，末手 前兩組 A 第7手勝，後兩組 B 第12手勝；均 connect_four；終局 currentMemberId 及 turnNumber 為 null；首讀勝方及結果與落子回應一致，兩席同步同結果且 canAct=false
- **必須不變**：原局與先手不變
- **預期 Red**：終局分類或勝方與指定值不同
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 滿盤終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止錯判滿盤終局
- **前置條件**：Fixture「空局」
- **輸入**：每組獨立，A、B 輪流 move(序號,欄,100加序號)，欄序 1,2,7,4,5,6,7,1,1,1,5,7,6,3,1,3,2,1,7,6,6,6,2,4,6,5,2,2,4,2,7,7,4,3,4,4,3,3,3,5,5,5；6,6,6,6,5,1,6,1,7,7,1,7,1,3,2,2,1,1,3,7,5,3,2,4,4,4,6,5,7,7,4,3,4,3,4,2,3,5,2,5,2,5
- **觀測通道**：逐手回應及末手後 savedGame、moves 首讀；首讀後兩席才 sync
- **預期輸出**：末手前 in_progress，末手 第一組第42手 draw、勝方 null，第二組第42手 connect_four、B 勝；終局 currentMemberId 及 turnNumber 為 null；首讀勝方及結果與落子回應一致，兩席同步同結果且 canAct=false
- **必須不變**：原局與先手不變
- **預期 Red**：終局分類或勝方與指定值不同
- **需求依據**：FR-006、FR-015、US1-6

#### BE-18 離房清準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／leave、members
- **意圖**：防止剩餘席沿用準備
- **前置條件**：Fixture「雙席」；A ready ID3
- **輸入**：B leave ID20，首讀後 C join ID21、暱稱小美、原 code；再由 B 重播
- **觀測通道**：leave 後先讀 members，再准 C 加入；B 重播後再次首讀 members
- **預期輸出**：200；先只剩 A、ready=false；C 201 取得空席；B 重播 200，原收據逐欄相同且 room=null，members 恰好 A、C
- **必須不變**：原房碼、A 原席及重播前已確認的 C 席保留
- **預期 Red**：A 仍準備完成
- **需求依據**：FR-007、FR-016、US1-7

#### BE-19 空房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止已關房碼被接受
- **前置條件**：Fixture「單席」
- **輸入**：A leave ID20；B join ID21、原 code、nickname 小華
- **觀測通道**：leave 回應後 members 首讀，再用可能寫入的 join 觀察原房碼是否仍可用，join 後再讀 members
- **預期輸出**：leave 200，原房席為空；join 404 / ROOM_NOT_FOUND，原房仍無成員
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

#### BE-21 同 ID 換動作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／moves、leave
- **意圖**：防止收據鍵未區分動作
- **前置條件**：Fixture「一手局」；A 原 ID5 已用於落子
- **輸入**：A 持原 Bearer 對原房送 leave ID5
- **觀測通道**：HTTP 回應與 members、savedGame、moves 首讀
- **預期輸出**：409 / OPERATION_CONFLICT
- **必須不變**：A、B 原席、原結果及原手1欄1保留
- **預期 Red**：A 釋席或結果變 resignation
- **需求依據**：FR-016

#### BE-22 跨房准入共用收據鍵

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止同一收據鍵使兩房都准入
- **前置條件**：Fixture「單席」；另由 D 以 ID22、暱稱阿仁建獨立單席房
- **輸入**：C 用同一 Bearer、ID21、暱稱小美，並行向兩個不同原 code 發 join；回應後先讀兩房，再各重播
- **觀測通道**：兩回應、兩房 members 首讀及重播回應
- **預期輸出**：恰好一個 201、一個 409 / OPERATION_CONFLICT；僅獲准房多一席；成功重送同收據、另房仍衝突
- **必須不變**：兩位原房主與原房保留
- **預期 Red**：兩個 201 或失敗房亦新增 C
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
- **觀測通道**：兩頁畫面與各手確認成功時的單調時鐘，記錄對方首次看到該手及回合的時刻
- **預期輸出**：
  1. 顯示房碼與「等待朋友加入」。
  2. 顯示同房與不同座位。
  3. 顯示同一空盤、手數0，只有先手能選欄。
  4. 每手均從成功確認起至對手看到該手及新回合狀態 ≤2 秒，前六手兩頁同盤與輪替，只有輪到者能選欄；第七手兩頁顯示同一先手勝方、七手、終局鎖盤。
- **必須不變**：已建房碼及雙席保留
- **預期 Red**：兩頁看見不同勝方
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 第三頁入房錯誤

- **類型**：TDD Slice
- **介面／seam**：F1／房碼表單
- **意圖**：防止拒絕加入時畫面沒有原因
- **前置條件**：環境「頁面」；用第一、第二頁依 FE-01 步驟1–2 建滿等候房
- **輸入**：第三頁輸入小美及原房碼點「加入房間」；獨立組改送已知未分配的合規房碼
- **觀測通道**：第三頁表單與原兩頁座位
- **預期輸出**：依組顯示「房間已滿」或「找不到房間，或房碼已失效」
- **必須不變**：原兩席不變
- **預期 Red**：第三頁未顯示原因或取得座位
- **需求依據**：FR-002、US1-2

#### FE-03 等候房清準備並可補位

- **類型**：TDD Slice
- **介面／seam**：F1、F3／等候與離開
- **意圖**：防止有人離開後沿用原準備
- **前置條件**：環境「頁面」；依 FE-01 步驟1–2 建等候房，A 點「準備」
- **輸入**：B 點「離開房間」；先看 A，再由第三頁小美輸入原碼點「加入房間」
- **觀測通道**：A 等候畫面及第三頁
- **預期輸出**：先見一席及「等待朋友加入」，A 準備已清；小美可補位，雙席等候準備
- **必須不變**：原房碼與 A 席保留
- **預期 Red**：A 仍顯示已準備或小美無法補位
- **需求依據**：FR-007、US1-7

#### FE-04 舊快照晚到

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤
- **意圖**：防止舊快照覆寫新棋
- **前置條件**：環境「頁面」；按 FE-01 步驟 1–3 開局，先手映射 A
- **輸入**：捕捉並暫緩送達 B 的原房空盤同步回應。A 選欄1，讓 B 先顯示新盤，再交付暫緩回應；交付後的首次檢查前不讓後續同步回應抵達
- **觀測通道**：交付前後 B 的首次可見盤面、手數及回合
- **預期輸出**：保留 1 手及 B 的回合
- **必須不變**：原房與（1,1）保留
- **預期 Red**：回到空盤
- **需求依據**：FR-004、US1-4

#### FE-05 錯房快照不得覆盤

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤
- **意圖**：防止另一房的快照跨房更新畫面
- **前置條件**：Fixture「雙頁一手局」；獨立兩頁另建一房、準備並確認兩手（欄3、欄4），取得其快照
- **輸入**：把另一房快照交付給原 B 頁的同步回應，首次觀察前沒有下一筆回應
- **觀測通道**：原 B 頁第一個畫面
- **預期輸出**：原房、原一手、輪 B
- **必須不變**：原棋子仍在欄1底列
- **預期 Red**：B 顯示他房棋步或房碼
- **需求依據**：FR-004

#### FE-06 同機雙人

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

#### FE-07 人機對戰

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

#### FE-08 線上配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上桌遊呈現偏離規劃
- **前置條件**：Fixture「雙頁一手局」；B 選欄2
- **輸入**：觀察雙頁已確認的紅黃棋
- **觀測通道**：兩頁可見盤面與瀏覽器計算樣式
- **預期輸出**：背景 #0B1630，棋色 #F76472 與 #FFD15C，字體 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；紅黃棋各一且在已確認欄1、2的底列
- **必須不變**：已確認落點保留
- **預期 Red**：棋色與規劃不同
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### Seams

| 介面 | 公開 seam（最早可用） | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D2、D3 | OnlineRoomStore.play、leave、sync、assessRooms 及 savedGame、moves、members（DB-05 起） | 首讀的裁定、棋步、最後在線和部分歸因 | HTTP 映射與線上排程接線 |
| B2、B3 | moves、sync、leave（BE-23 起）；候選 OnlineRoomService.play/leave/sync 未有完整可隔離接線 | 實際身分及裁定回應 | 排程先提交時的獨立歸因 |
| F3 | 原頁面重整、斷線、確認離開（FE-09 起） | 暫停與合法原位恢復提示 | 誰先提交 |

在到期案例中，UI 選欄、確認離開、傳送及原頁重整保留實際整合證據。HTTP moves、leave、sync、POST messages 各用原 Bearer，核對路由、回應及首讀。OnlineRoomService 的 play、leave、sync 和 create、join、ready 重播有原 authorization，但摘錄缺少可隔離接線。Store 的 play、leave、sync 保留原席雜湊、原房局、命令資格及交易讀回。以指定 Instant 執行 play，其餘 leave、sync、assessRooms 使用指定 Clock。DB-08 至 DB-17 各按原操作與角色核對提交。registerRoom、joinRoom、ready 保留雜湊及收據參數，尚缺跨期限重播在同一交易裁定的證據。領域 play、resign、finish、evaluate、checkIn 及較低階 addMove、createGame、addMember、createRoom 各只保留部分效果，缺原憑證資格、完整命令、收據或提交。依 research §2–4、Store／Service 摘錄與 API 全域 FR-010。

assessRooms 可獨立提交定時逾時勝或作廢，無原玩家命令、離席、發訊或續時效果。HTTP 不開前景頁或其他寫入客戶端，前提同步逐步完成才推時鐘。排程、瀏覽器輪詢、兩席同步、下一次落子／離房／發訊及適用重播都可能先改寫結果，B 暫離尚可返回時同步還會改成 B 勝。歸因首讀前不得插入這些操作，HTTP 排程的限制見風險。savedGame、members、moves 的 SELECT 讀首筆保存值；in_progress 只證明未終局，members 僅回仍在席者和時間。成功 Store 回傳的 Room 可顯示當時狀態。HTTP 拒絕之後另做 sync 只能證明該次同步可見的狀態。

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 資料一手局 | 小明手1欄1，輪 B | 資料空局，A play(原房, 原雜湊, ID16, 請求雜湊, 原局, 1, 1, T) | US1 DB-04 之後 |
| 資料錯開期限 | A=0，B=10 或 26，最後在線相差 | 資料一手局；各獨立組只在 +10 或 +26 由 B 以原雜湊呼叫 sync(原房, 原雜湊, 指定時間) | US2 DB-05 之後 |
| 資料 B 首手局 | B 手1欄1，輪 A | 資料雙席，A、B 以資料空局的原 ready 參數，但指定 B 先手，B play(原房, B 雜湊, ID16, 請求雜湊, 原局, 1, 1, T) | US1 DB-04 之後 |
| 資料 B 首手錯開期限 | B 首手，A=T、B=+10 或 +26 | 資料 B 首手局，僅 B 在各組指定時間 sync | US2 DB-05 之後 |
| HTTP B 首手局 | B 手1欄1，輪 A | 雙席，A ready ID3、B ready ID4，固定 B 先手；B move(1,1,5) | US1 BE-07 之後 |
| HTTP B 首手錯開期限 | B 首手，A=T、B=+10 或 +26 | HTTP B 首手局，僅 B 在各組指定時間 POST sync | US2 BE-23 之後 |
| HTTP 錯開期限 | A=0，B=10 或 26 | 一手局；各獨立組只在 +10 或 +26 由 B POST sync | US2 BE-23 之後 |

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
- **預期 Red**：+56 首讀若用當下兩席皆到期誤判會得 void；+60 若覆蓋原終局，第二次讀到的裁定不同
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、savedGame
- **意圖**：防止兩席都逾時後仍等待
- **前置條件**：Fixture「資料錯開期限」B=+10；同時到期獨立組用「資料一手局」，兩席皆 T；無排程
- **輸入**：+30 assessRooms 並首讀；+40 再 assessRooms 並首讀；兩席皆 T 的獨立組 +30 評估
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：B=10 組 +30 in_progress、+40 void；同時到期組 +30 void；皆無勝方
- **必須不變**：棋步一手、原局與時間不變
- **預期 Red**：+30 錯誤提前終局、+40 仍 in_progress，或兩席同時到期仍留下勝方
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 A 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止此命令在 A 到期時留下錯誤的保存結果
- **前置條件**：Fixture「資料 B 首手錯開期限」B=+26；無排程、無其他客戶端，輪 A
- **輸入**：+30 由 A 以原房、原雜湊、新 ID40 及對應請求雜湊呼叫 play，原局、手2、欄2、Instant T+30
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout、B 勝
- **必須不變**：B 的手1欄1與原局不變；A、B 均仍在原席，lastSeenAt 分別為 T、T+26
- **預期 Red**：漏提交時仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-09 B 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止此命令在 A 到期時留下錯誤的保存結果
- **前置條件**：Fixture「資料錯開期限」B=+26；無排程、無其他客戶端，輪 B
- **輸入**：+30 由 B 以原房、原雜湊、新 ID40 及對應請求雜湊呼叫 play，原局、手2、欄2、Instant T+30
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout、B 勝
- **必須不變**：A 的手1欄1與原局不變；A、B 均仍在原席，lastSeenAt 分別為 T、T+26
- **預期 Red**：首讀保存了手2，或漏提交時仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-10 A 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止此命令在 A 到期時留下錯誤的保存結果
- **前置條件**：Fixture「資料錯開期限」B=+26；無排程、無其他客戶端，離房無輪次資格
- **輸入**：+30 由 A 以原房、原雜湊、新 ID40 及對應請求雜湊呼叫 leave，Clock 固定 T+30
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout、B 勝
- **必須不變**：A 的手1欄1與原局不變；A、B 均仍在原席，lastSeenAt 分別為 T、T+26
- **預期 Red**：仍 in_progress 或 A 席被錯誤釋出
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 B 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止 B 離席改寫已生效的逾時勝
- **前置條件**：Fixture「資料錯開期限」B=+26；無排程、無其他客戶端，離房無輪次資格
- **輸入**：+30 由 B 以原房、原雜湊、新 ID40 及對應請求雜湊呼叫 leave，Clock 固定 T+30
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 timeout、B 勝，且 B 已離席
- **必須不變**：A 的手1欄1與原局不變；A 仍在席且 lastSeenAt=T
- **預期 Red**：首讀成為 resignation/A 勝、作廢或仍留 B 席
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### DB-12 A 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止此命令在 A 到期時留下錯誤的保存結果
- **前置條件**：Fixture「資料錯開期限」B=+10；無排程、無其他客戶端，離房無輪次資格
- **輸入**：+30 由 A 以原房、原雜湊、新 ID40 及對應請求雜湊呼叫 leave，Clock 固定 T+30
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 in_progress、無勝方
- **必須不變**：A 的手1欄1與原局不變；A、B 均仍在原席，lastSeenAt 分別為 T、T+10
- **預期 Red**：錯判終局、錯釋 A 席或錯續期
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 B 在 +30 的 leave 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止仍具資格的暫離 B 離房漏判認輸
- **前置條件**：Fixture「資料錯開期限」B=+10；無排程、無其他客戶端，離房無輪次資格
- **輸入**：+30 由 B 以原房、原雜湊、新 ID40 及對應請求雜湊呼叫 leave，Clock 固定 T+30
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 resignation、A 勝，且 B 已離席
- **必須不變**：A 的手1欄1與原局不變；A 仍在席且 lastSeenAt=T
- **預期 Red**：仍 in_progress、錯判 timeout/B 勝、或 B 仍在席
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### DB-14 B 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止此命令在 A 到期時留下錯誤的保存結果
- **前置條件**：Fixture「資料錯開期限」B=+10；無排程、無其他客戶端，輪 B
- **輸入**：+30 由 B 以原房、原雜湊、新 ID40 及對應請求雜湊呼叫 play，原局、手2、欄2、Instant T+30
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 in_progress、無勝方
- **必須不變**：A 的手1欄1與原局不變；A、B 均仍在原席，lastSeenAt 分別為 T、T+10
- **預期 Red**：錯增手2、B 時間變 +30 或變成 timeout/B 勝
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-15 A 在 +30 的 play 保存應有結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止此命令在 A 到期時留下錯誤的保存結果
- **前置條件**：Fixture「資料 B 首手錯開期限」B=+10；無排程、無其他客戶端，輪 A
- **輸入**：+30 由 A 以原房、原雜湊、新 ID40 及對應請求雜湊呼叫 play，原局、手2、欄2、Instant T+30
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：首讀 in_progress、無勝方
- **必須不變**：B 的手1欄1與原局不變；A、B 均仍在原席，lastSeenAt 分別為 T、T+10
- **預期 Red**：錯增手2、A 時間變 +30 或出現勝方
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-16 未到期對手返回後獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止返回仍有資格者被判作廢
- **前置條件**：Fixture「資料錯開期限」B=+10 或 +26；各獨立房，無排程
- **輸入**：分組操作：
  1. B=+10，+30 先由 assessRooms 確認未終局，B +39 sync 並首讀，才由 A +39 sync 並再首讀。
  2. B=+10，+30 以同樣方式先確認未終局，B 在自身 +40 才首次 sync 並首讀。
  3. B=+26 或 +10，各獨立房在 +30 由 A 首次 sync，不先評估。
- **觀測通道**：命令回傳後立即由獨立連線 savedGame(原房)、moves(原局)、members(原房)，首讀前不執行其他命令
- **預期輸出**：各組：
  1. B 同步後首讀 timeout、B 勝，B 續到 +39；A 再同步仍同一勝方。
  2. 首讀 void、無勝方，B 時間仍 +10。
  3. B=+26 首讀 timeout、B 勝；B=+10 回傳 Room.status=paused，首讀 in_progress、無勝方。兩組 B 時間均保持原值。
- **必須不變**：原棋及 A 最後在線 T 不變
- **預期 Red**：B +39 返回後仍等待、B +40 過期卻續期，或 A 過期同步後仍沒提交應有 B 勝
- **需求依據**：FR-010、FR-015、US2-4

#### DB-17 原操作重播也提交到期裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止重播捷徑略過應有裁定
- **前置條件**：Fixture「資料錯開期限」B=+26 或 +10，各獨立房；A 保存原先手1回傳及收據，無排程
- **輸入**：+30 重送 A 的原 play(原房,原雜湊,ID16,請求雜湊,原局,1,1,+30)
- **觀測通道**：原回傳與重播回傳，重播後立即由獨立連線 savedGame、members、moves
- **預期輸出**：逐欄同原收據；B=+26 首讀 timeout、B 勝；B=+10 回傳 Room.status=paused，首讀 in_progress、無勝方
- **必須不變**：A、B 原席和時鐘 T／各組偏移，原局與 A 的手1欄1
- **預期 Red**：B=+26 收據正確但首讀仍 in_progress，或 B=+10 重播後錯有勝方
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-23 5 秒暫停

- **類型**：TDD Slice
- **介面／seam**：B3、B2／sync、moves
- **意圖**：防止暫離門檻後仍接受落子
- **前置條件**：Fixture「一手局」；B 於 +4 同步
- **輸入**：B 在 +4.999999 或 +5 同步，再 move(2,2,40)，各獨立房
- **觀測通道**：sync 與落子回應；落子後先讀 moves、savedGame，再做任何同步
- **預期輸出**：+4.999999 為 playing，落子 200 且保存手2欄2；+5 為 paused，落子 409 / GAME_PAUSED，首讀仍只有手1欄1、in_progress 且勝方空
- **必須不變**：暫停組原盤、回合、棋步與結果保留
- **預期 Red**：+5 後手2仍成功
- **需求依據**：FR-005、FR-009、US2-2

#### BE-24 主動離房認輸

- **類型**：TDD Slice
- **介面／seam**：B3／leave、sync
- **意圖**：防止離房漏判認輸
- **前置條件**：Fixture「一手局」
- **輸入**：+1 A leave ID40，首讀後才 B sync
- **觀測通道**：leave 回應；savedGame、moves、members 首讀；B sync 回應
- **預期輸出**：leave 200；首讀 resignation、B 勝且 A 釋席；B 同步看到 status=finished、winnerMemberId 為 B、canAct=false
- **必須不變**：一手盤與原局保留
- **預期 Red**：首讀仍 in_progress，即使 B 同步後顯示勝方
- **需求依據**：FR-008、FR-015、US2-1

#### BE-25 期限內原位復原

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止重啟後遺失棋步或重連資格
- **前置條件**：Fixture「HTTP 錯開期限」B=+26；停止前先讀 members、savedGame、moves，保留同一庫
- **輸入**：+29.999999 重啟後 A 原憑證首個 sync
- **觀測通道**：重啟前後 members、savedGame、moves 與 A 首個 sync
- **預期輸出**：200、原房原局原席、playing、一手且輪 B
- **必須不變**：上一手、房、局、A 席及結果保留
- **預期 Red**：A 得到新席或空盤
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-26 房碼不能接管既有席

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止持房碼者取得他人的座位
- **前置條件**：Fixture「HTTP 錯開期限」B=+26；已開局且 A 尚未到期
- **輸入**：+29.999999，C 用自己的 Bearer，以原 code、ID41、nickname 小美送 join
- **觀測通道**：join 及 members、moves、savedGame 首讀
- **預期輸出**：409 / ROOM_UNAVAILABLE，無原席或房內內容
- **必須不變**：雙原席、原局、手1及結果不變
- **預期 Red**：C 回應 201 且取得 A 席
- **需求依據**：FR-011、FR-016、US2-3

#### BE-27 到期交錯 A move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止此席在到期界線取得錯誤的命令結果
- **前置條件**：Fixture「HTTP B 首手錯開期限」各獨立房 B=+26、+10，輪 A；僅允許前提指定同步
- **輸入**：+30 由 A 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 B=+26 為 timeout、B 勝，B=+10 為 in_progress、無勝方。隔離效果見 DB-08／DB-15
- **必須不變**：B 的手1欄1與原局不變；A、B 都保留原席和時間（A=T，B 為該組偏移）
- **預期 Red**：漏提交時仍 in_progress
- **需求依據**：FR-005、FR-010、US2-4

#### BE-28 到期交錯 B move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止此席在到期界線取得錯誤的命令結果
- **前置條件**：Fixture「HTTP 錯開期限」B=+26，輪 B；僅允許前提指定同步
- **輸入**：+30 由 B 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：409 / GAME_FINISHED；首讀 timeout、B 勝。隔離效果見 DB-09
- **必須不變**：A 的手1欄1與原局不變；A、B 都保留原席和時間（A=T，B 為該組偏移）
- **預期 Red**：首讀保存了手2，或漏提交時仍 in_progress
- **需求依據**：FR-005、FR-010、US2-4

#### BE-29 到期交錯 A leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止此席在到期界線取得錯誤的命令結果
- **前置條件**：Fixture「HTTP 錯開期限」B=+26，離房無輪次資格；僅允許前提指定同步
- **輸入**：+30 由 A 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 timeout、B 勝。隔離效果見 DB-10
- **必須不變**：A 的手1欄1與原局不變；A、B 都保留原席和時間（A=T，B 為該組偏移）
- **預期 Red**：仍 in_progress 或 A 席被錯誤釋出
- **需求依據**：FR-010、US2-4

#### BE-30 到期交錯 B leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止此席在到期界線取得錯誤的命令結果
- **前置條件**：Fixture「HTTP 錯開期限」B=+26，離房無輪次資格；僅允許前提指定同步
- **輸入**：+30 由 B 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：200，取得離開操作收據；首讀 timeout、B 勝且 B 已離席。隔離效果見 DB-11
- **必須不變**：A 的手1欄1與原局不變；A 仍在席且 lastSeenAt=T
- **預期 Red**：首讀成為 resignation/A 勝、作廢或仍留 B 席
- **需求依據**：FR-008、FR-010、US2-4

#### BE-31 到期交錯 A leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止此席在到期界線取得錯誤的命令結果
- **前置條件**：Fixture「HTTP 錯開期限」B=+10，離房無輪次資格；僅允許前提指定同步
- **輸入**：+30 由 A 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：403 / RECONNECT_EXPIRED；首讀 in_progress、無勝方；保存值首讀後，由 A sync 看見 paused、canAct=false。隔離效果見 DB-12
- **必須不變**：A 的手1欄1與原局不變；A、B 都保留原席和時間（A=T，B 為該組偏移）
- **預期 Red**：錯判終局、錯釋 A 席或錯續期
- **需求依據**：FR-010、US2-4

#### BE-32 到期交錯 B leave ID40

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止此席在到期界線取得錯誤的命令結果
- **前置條件**：Fixture「HTTP 錯開期限」B=+10，離房無輪次資格；僅允許前提指定同步
- **輸入**：+30 由 B 以原憑證送 leave ID40
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：200，取得離開操作收據；首讀 resignation、A 勝且 B 已離席。隔離效果見 DB-13
- **必須不變**：A 的手1欄1與原局不變；A 仍在席且 lastSeenAt=T
- **預期 Red**：仍 in_progress、錯判 timeout/B 勝、或 B 仍在席
- **需求依據**：FR-008、FR-010、US2-4

#### BE-33 到期交錯 B move(2,2,40)

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止此席在到期界線取得錯誤的命令結果
- **前置條件**：Fixture「HTTP 錯開期限」B=+10，輪 B；僅允許前提指定同步
- **輸入**：+30 由 B 以原憑證送 move(2,2,40)
- **觀測通道**：HTTP 回應後立即 savedGame、members、moves，期間不 sync；背景裁定歸因見風險
- **預期輸出**：409 / GAME_PAUSED；首讀 in_progress、無勝方。隔離效果見 DB-14
- **必須不變**：A 的手1欄1與原局不變；A、B 都保留原席和時間（A=T，B 為該組偏移）
- **預期 Red**：錯增手2、B 時間變 +30 或變成 timeout/B 勝
- **需求依據**：FR-005、FR-010、US2-4

#### BE-34 到期重播收據

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／create、join、ready、moves、sync
- **意圖**：防止到期重播以當前快照代替原收據
- **前置條件**：Fixture「HTTP 錯開期限」B=+26 或 +10；留 A 的原建房、準備、手1成功狀態與收據。join 各組對調最後在線，B=T，只同步 A 至 +26 或 +10，B 仍在原席。各操作及時序用獨立房
- **輸入**：+30 以到期者原 Bearer、原目標及原內容分別重播：A create ID1 暱稱小明、B join ID2 原 code 暱稱小華、A ready ID3、A move(1,1,5)。首讀後由該到期者 sync
- **觀測通道**：重播回應後先讀 savedGame、members、moves，再 sync
- **預期輸出**：create／join 原 201，ready／play 原 200；逐欄比對 receipt 的所有欄位含空值。偏移 +26 組首讀 timeout、未到期者勝，room.status=finished；+10 組首讀 in_progress 且無勝方，room.status=paused。重播與同步皆 canAct=false、messages=[]；同步 200。play 的歸因見 DB-17；已離席的 leave 重播另由 BE-18 驗 room=null 和原收據
- **必須不變**：A、B 原席、原局、首手及各組的最後在線時間均保留，無額外棋步
- **預期 Red**：原成功重播改回拒絕、原收據任一欄改變、快照可行棋或揭露訊息
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### FE-09 斷線後返回或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3／原頁面重整及棋盤
- **意圖**：防止有已確認棋步的雙頁無法續接裁定
- **前置條件**：Fixture「雙頁一手局」；環境「時間」
- **輸入**：
  1. 一手確認後 A 停止同步，B 僅於 +4 同步，+5 再同步並觀察棋盤。各分支各用獨立房。
  2. 兩組都只再允許 B +26 同步；恢復組 A 於 +29.999999 恢復連線並原頁重整；逾期組 A 於 +30 原頁重整。先看重整後首次所見快照，再讓 B 同步觀察結果。
- **觀測通道**：兩頁狀態、席、回合與已確認盤面
- **預期輸出**：
  1. B 顯示「等待重連」，原手數及棋盤保留，鎖盤。
  2. 恢復組 A 先顯示「正在恢復原座位…」，確認後回到原房、原席、原局與原盤，輪 B，僅 B 可落子。逾期組 A 仍見原席及原盤，兩頁顯示 B 獲勝及對手重連逾時原因，鎖盤。
- **必須不變**：已確認手1保留
- **預期 Red**：復原組換了席或逾期組仍可落子
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-10 離房後對手勝

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止對手未看到認輸結果
- **前置條件**：Fixture「雙頁一手局」
- **輸入**：A 點「離開房間」、確認「離開將判為認輸」；B 看到終局後點欄2
- **觀測通道**：B 畫面
- **預期輸出**：B 獲勝、顯示 A 認輸、七欄鎖定；B 點欄2後原盤不加棋
- **必須不變**：B 原一手盤不變
- **預期 Red**：B 仍可選欄
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### Seams

| 介面 | 公開 seam（最早可用） | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| B4、D4 | GET/POST messages（BE-35 起）、保留 DB 重啟（BE-43） | 存取、順序、重送與重啟 | 單獨請求與排程的寫入歸因 |
| B3 | sync（BE-50 核對到期訊息遮蔽） | 過期快照的 messages 過濾 | 瀏覽器文字節點 |
| F4 | 聊天輸入與清單（FE-11 起） | 暱稱、順序、純文字、房外與錯誤提示 | 資料層交易中斷點 |

沿用 US2 的獨立房與首讀順序。到期的發訊與本人重播只有 HTTP POST 保留原席、內容與收據；Store、Service 參考沒有發訊入口。UI 傳送仍驗實際互動。GET messages 只按原席資格讀清單，合約明定不續時、不改棋局；B 的 GET 可驗新增或漏插，不能替 A 的目標命令完成裁定。定時評估、兩席同步及其他寫入可能改寫到期結果，首讀前不得另做；DB-17 的落子重播不證明聊天重播提交。

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 有訊息局 | 一手盤與 A 的「先走」 | 一手局，A POST messages ID50、messageText 先走 | US3 BE-35 之後 |
| HTTP 雙訊息局 | A「先走」及 B「收到」 | 有訊息局；B POST messages ID52、messageText 收到；各留原收據及依序兩則的 GET 回應 | US3 BE-35 之後 |
| 雙頁雙訊息局 | A「先走」，B「收到」 | 雙頁一手局，雙方依序各傳一則 | US3 FE-11 之後 |

#### BE-35 房內發訊與讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止發訊未保存原文
- **前置條件**：Fixture「一手局」
- **輸入**：A 送 ID50、messageText 先走；A、B 各 GET messages
- **觀測通道**：POST 回應、savedGame 及 moves 首讀，兩席有權 GET；輪次從 POST 當前盤面快照比對
- **預期輸出**：POST 200、receipt.message 為原樣「先走」，原 A senderMemberId、nickname 小明、sequenceNumber=1；A、B GET 200 且都恰好讀到這一則
- **必須不變**：盤、手數、回合及結果保留
- **預期 Red**：B 讀到空清單
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-36 房外GET

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止房外身分取得聊天權限
- **前置條件**：Fixture「有訊息局」
- **輸入**：C 憑有效獨立身分，向原 roomId GET
- **觀測通道**：C 回應及 A 再 GET
- **預期輸出**：403 / ROOM_FORBIDDEN，整份回應不含原訊息或房內狀態
- **必須不變**：A 的 GET 恰好原一則，訊息內容、身分及序號一致
- **預期 Red**：C 回應 200
- **需求依據**：FR-013、SC-005、US3-2

#### BE-37 房外POST

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止房外身分取得聊天權限
- **前置條件**：Fixture「有訊息局」
- **輸入**：C 憑有效獨立身分，向原 roomId POST，body ID51、messageText 闖入
- **觀測通道**：C 回應及 A 再 GET
- **預期輸出**：403 / ROOM_FORBIDDEN，整份回應不含原訊息或房內狀態
- **必須不變**：A 的 GET 恰好原一則，訊息內容、身分及序號一致
- **預期 Red**：C 回應 200
- **需求依據**：FR-013、SC-005、US3-2

#### BE-38 空白

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止純空白訊息被寫入
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 送 ID51、messageText 為兩個空白
- **觀測通道**：POST 回應、moves 和 savedGame 首讀、B 的 GET
- **預期輸出**：400 / MESSAGE_BLANK
- **必須不變**：B 只讀到原 A 一則，原內容、發者及序號相同；棋局及棋步不變
- **預期 Red**：回應雖拒絕卻能讀到空白新訊息
- **需求依據**：FR-013、US3-2

#### BE-39 超長

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止 Unicode 字數邊界判錯
- **前置條件**：Fixture「有訊息局」
- **輸入**：B 用 ID51，在獨立房分別送 101 個「好」或 101 個 😀
- **觀測通道**：POST 回應、moves 和 savedGame 首讀、B 的 GET
- **預期輸出**：400 / MESSAGE_TOO_LONG
- **必須不變**：B 只讀到原 A 一則，原內容、發者及序號相同；棋局及棋步不變
- **預期 Red**：超長訊息成功或出現在 GET 清單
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
- **預期 Red**：回應拒絕 100 個 😀，或截短已保存訊息
- **需求依據**：FR-012、FR-013

#### BE-41 重播同一訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止訊息重播新增重複列
- **前置條件**：Fixture「有訊息局」
- **輸入**：A 同時兩次重送原 ID50、messageText 先走；兩回應後立即 GET，尚未傳任何新訊息
- **觀測通道**：原收據與重播收據、棋步首讀、A 和 B 的 GET
- **預期輸出**：皆 200，逐欄原收據，兩席的 GET 都恰好原一則
- **必須不變**：原訊息序號與棋步不變
- **預期 Red**：第一次重播後有第二條先走
- **需求依據**：FR-012、FR-016

#### BE-42 新訊息並行仍依序各存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止並行的不同訊息取得相同序號
- **前置條件**：Fixture「有訊息局」
- **輸入**：A ID51 送「再來」與 B ID52 送「收到」並行；兩回應後兩席各 GET
- **觀測通道**：各 POST 收據、棋步首讀及兩席 GET
- **預期輸出**：各 200；兩新增訊息各一則、發者正確、序號恰為2與3且各對應其收據；兩席看見同樣遞增次序
- **必須不變**：第1則及原棋步保留
- **預期 Red**：兩新訊息共用序號或有一則遺失
- **需求依據**：FR-012、FR-016

#### BE-43 重啟後原訊息順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止重啟遺失已確認訊息
- **前置條件**：Fixture「HTTP 雙訊息局」；重啟前記錄 members、savedGame、moves 及原清單
- **輸入**：於 +1 停止後端並在同一庫啟動，期間不重新發訊。A、B 原憑證先各 GET，再讀 members、savedGame、moves，然後 A 以原憑證 sync
- **觀測通道**：重啟前後兩席 GET、members、savedGame、moves，及原 A 同步快照
- **預期輸出**：兩席依序讀到小明「先走」、小華「收到」，兩序號同重啟前。A 同步回到原房、原席、原局，仍為一手及 B 回合，快照 messages 也是同兩則、同順序
- **必須不變**：席、局、先前的已確認棋步與結果保留
- **預期 Red**：重啟後訊息清單空
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-44 到期界線發訊 A

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止到期席的發訊寫入訊息
- **前置條件**：Fixture「有訊息局」；僅 B 在 +26 sync
- **輸入**：+30 由 A 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應；先由獨立連線讀 savedGame、members、moves，再由仍有權的 B GET；首讀前無同步
- **預期輸出**：403 / RECONNECT_EXPIRED；B GET 恰好原「先走」一則。首讀 timeout、B 勝，提交來源受 HTTP 排程限制。
- **必須不變**：原訊息全欄、原棋步與原局；A、B 仍在席，時間 T／T+26
- **預期 Red**：雖回 403，B 卻讀到新增訊息，或首讀 A 被續期
- **需求依據**：FR-010、FR-013

#### BE-45 到期界線發訊 B

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止發訊隱含變更在線狀態
- **前置條件**：Fixture「有訊息局」；僅 B 在 +26 sync
- **輸入**：+30 由 B 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應；先由獨立連線讀 savedGame、members、moves，再由仍有權的 B GET；首讀前無同步
- **預期輸出**：200；B GET 恰好原「先走」加一筆「還在嗎」，新則暱稱小華、發者 B 原席、sequenceNumber=2，與收據一致。首讀 timeout、B 勝，提交來源受 HTTP 排程限制。
- **必須不變**：原訊息全欄、原棋步與原局；A、B 仍在席，時間 T／T+26
- **預期 Red**：清單少了新訊息，或 B 的最後在線錯變 +30
- **需求依據**：FR-010、FR-012、FR-013

#### BE-46 到期界線發訊 A

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止到期席的發訊寫入訊息
- **前置條件**：Fixture「有訊息局」；僅 B 在 +10 sync
- **輸入**：+30 由 A 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應；先由獨立連線讀 savedGame、members、moves，再由仍有權的 B GET；首讀前無同步
- **預期輸出**：403 / RECONNECT_EXPIRED；B GET 恰好原「先走」一則。首讀 in_progress、無勝方。
- **必須不變**：原訊息全欄、原棋步與原局；A、B 仍在席，時間 T／T+10
- **預期 Red**：雖回 403，B 卻讀到新增訊息，或首讀 A 被續期
- **需求依據**：FR-010、FR-013

#### BE-47 到期界線發訊 B

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止發訊隱含變更在線狀態
- **前置條件**：Fixture「有訊息局」；僅 B 在 +10 sync
- **輸入**：+30 由 B 送 ID51、messageText 還在嗎
- **觀測通道**：POST 回應；先由獨立連線讀 savedGame、members、moves，再由仍有權的 B GET；首讀前無同步
- **預期輸出**：200；B GET 恰好原「先走」加一筆「還在嗎」，新則暱稱小華、發者 B 原席、sequenceNumber=2，與收據一致。首讀 in_progress、無勝方。 POST room.status=paused，成員 A presence=expired、B presence=away。
- **必須不變**：原訊息全欄、原棋步與原局；A、B 仍在席，時間 T／T+10
- **預期 Red**：雖收到 200，GET 未新增原文，或 B 時間錯變 +30、錯判 B 勝
- **需求依據**：FR-010、FR-012、FR-013

#### BE-48 到期遮蔽訊息及原收據

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages
- **意圖**：防止本人重播遮蔽不全或再次發訊
- **前置條件**：Fixture「HTTP 雙訊息局」；各獨立房僅 B 在 +26 或 +10 sync
- **輸入**：+30 由 A 以原 Bearer、原 roomId 重播 ID50、messageText 先走；首讀後由仍有權的 B GET
- **觀測通道**：原 POST 和重播回應；savedGame、members、moves 首讀；B GET
- **預期輸出**：原 200、完整原 receipt（含本人原 message），當前 room.canAct=false、messages=[]，整份回應不含 B 訊息。B=+26 首讀 timeout、B 勝且房間 finished；B=+10 首讀 in_progress、無勝方且快照 paused。B GET 恰好原兩則、順序一致
- **必須不變**：原兩席、時鐘 T／原偏移、原先的棋步及訊息保留
- **預期 Red**：重播洩漏 B 的訊息、原收據被替換或 B 讀到重複的「先走」
- **需求依據**：FR-010、FR-013、FR-016

#### BE-49 到期原席不能 GET 訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止到期原席直接讀到清單
- **前置條件**：Fixture「HTTP 雙訊息局」；僅 B 在 +26 或 +10 sync，各獨立房；到 +30 先以 A sync 使 timeout/B 勝或公開等待就位，再讀保存值
- **輸入**：A 原 Bearer 向原房 GET messages；首讀後 B 用原 Bearer GET
- **觀測通道**：A 回應及前後 savedGame、members、moves，B GET
- **預期輸出**：403 / ROOM_FORBIDDEN，整份回應無房內訊息；B 仍依序讀到原兩則
- **必須不變**：A、B 時鐘 T／原偏移、原席、原局、原裁定與棋步不變
- **預期 Red**：A 得到清單或讀取動到時鐘
- **需求依據**：FR-010、FR-013

#### BE-50 到期同步只回受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／sync、GET messages
- **意圖**：防止到期原席藉同步看見訊息
- **前置條件**：Fixture「HTTP 雙訊息局」；各獨立房僅 B +26 或 +10 sync
- **輸入**：A 原 Bearer 在 +30 首次 sync；首讀後 B GET
- **觀測通道**：sync 回應、savedGame、members、moves 首讀及 B GET
- **預期輸出**：200，messages=[]、canAct=false；+26 組 finished、timeout 且 B 勝；+10 組 paused，保存棋局 in_progress、無勝方；B 依序取得原兩則
- **必須不變**：原兩席、棋步、時鐘 T／原偏移及兩則訊息保留
- **預期 Red**：A 看見任一訊息或 A 處於可操作狀態
- **需求依據**：FR-010、FR-013

#### FE-11 雙頁與房外訪客驗證聊天

- **類型**：Acceptance Journey
- **介面／seam**：F4／聊天
- **意圖**：防止重整破壞聊天順序
- **前置條件**：Fixture「雙頁一手局」及 C 獨立頁
- **輸入**：
  1. A 傳送「先走」，確認後 B 傳送「收到」。
  2. A 原頁重整。
  3. C 以獨立頁停留房外，僅持原房碼；觀察其頁面及原雙頁。以同一種房外身分向相同 roomId 讀寫，由 BE-36、BE-37 驗證。
- **觀測通道**：兩個成員頁的聊天清單及第三頁可見內容
- **預期輸出**：
  1. 兩頁依序顯示小明「先走」、小華「收到」。
  2. 兩成員頁發者、內容與順序相同，A 為原席。
  3. C 頁無可用的原房聊天清單，不顯示原房訊息；成員兩頁仍恰好原兩則。
- **必須不變**：手1與 B 回合保留
- **預期 Red**：重整後兩頁順序不同
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-12 純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止把純文字標記當成 HTML
- **前置條件**：Fixture「雙頁雙訊息局」
- **輸入**：A 傳送 `<b>將軍</b>`
- **觀測通道**：A、B 清單文字與呈現
- **預期輸出**：兩頁均顯示字面 `<b>將軍</b>`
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
- **必須不變**：草稿逐字保留，兩頁清單仍恰好原兩則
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
| FR-002 | DB-02、BE-03、BE-04、BE-19、FE-02 |
| FR-003 | DB-03、BE-05、BE-06、FE-01 |
| FR-004 | BE-06、BE-07、FE-01、FE-04、FE-05 |
| FR-005 | DB-04、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、DB-08、DB-09、DB-14、DB-15、BE-23、BE-27、BE-28、BE-33 |
| FR-006 | BE-16、BE-17、FE-01 |
| FR-007 | BE-18、BE-19、FE-03 |
| FR-008 | DB-11、DB-13、BE-24、BE-30、BE-32、FE-10 |
| FR-009 | BE-23、FE-09 |
| FR-010 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-25、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、FE-09、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50 |
| FR-011 | BE-25、BE-26、FE-09 |
| FR-012 | BE-35、BE-40、BE-41、BE-42、BE-43、BE-45、BE-47、FE-11 |
| FR-013 | BE-34、BE-36、BE-37、BE-38、BE-39、BE-40、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50、FE-11、FE-13 |
| FR-014 | FE-12 |
| FR-015 | DB-01、DB-04、BE-16、BE-17、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-24、BE-25、BE-35、BE-43、FE-11 |
| FR-016 | DB-01、DB-03、DB-04、BE-01、BE-02、BE-05、BE-13、BE-15、BE-18、BE-20、BE-21、BE-22、DB-17、BE-26、BE-34、BE-41、BE-42、BE-48 |
| FR-017 | FE-06、FE-07 |
| FR-018 | FE-08 |
| NFR-001 | FE-01 |
| SC-001 | FE-01 |
| SC-002 | FE-01 |
| SC-003 | DB-04 |
| SC-004 | BE-25、FE-09、BE-43、FE-11 |
| SC-005 | BE-35、BE-36、BE-37、FE-11 |
| US1-1 | BE-01、BE-02、FE-01 |
| US1-2 | DB-02、BE-03、BE-04、BE-19、FE-02 |
| US1-3 | DB-03、BE-05、BE-06、FE-01 |
| US1-4 | BE-07、FE-01、FE-04 |
| US1-5 | BE-08、BE-09、BE-10、BE-11、BE-12 |
| US1-6 | BE-16、BE-17、FE-01 |
| US1-7 | BE-18、BE-19、FE-03 |
| US1-8 | FE-06、FE-07、FE-08 |
| US2-1 | BE-24、FE-10 |
| US2-2 | BE-23、FE-09 |
| US2-3 | BE-25、BE-26、FE-09 |
| US2-4 | DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、FE-09 |
| US3-1 | BE-35、BE-43、FE-11 |
| US3-2 | BE-36、BE-37、BE-38、BE-39、FE-11、FE-13 |
| US3-3 | FE-12 |

畫面配色、文字渲染、既有模式與雙頁效能由前端驗證，後端無可對應畫面。錯誤代碼、競態提交、期限精度及收據逐欄對照由後端驗證，瀏覽器不能可靠安排相同的請求交錯。頁面旅程仍斷言實際可見結果。

## 風險與未涵蓋

- research §3–4 只證實 MySQL 測試入口、時鐘與 SELECT 摘錄。HTTP 排程可能先提交，凍結時鐘不能排除該寫入。獨立資料層案例對應 HTTP 之外的持久化保護，HTTP 案保留身分、回應、可見狀態與整合路由。
- 沒有足夠證據可在不啟動排程的條件下單獨建立完整 OnlineRoomService。OnlineRoom 的 evaluate/checkIn/resign 只測領域，無原憑證與提交，不能承接原交易保護。GET messages 只能觀察有權者的清單；訊息寫入目前只有 HTTP 合約，BE-44 至 BE-48 的 HTTP 發訊路由可能被排程提前補判。同步或其餘命令也可能補判，已排除於歸因首讀之前。HTTP 仍可驗發訊拒絕、精確清單、時鐘與角色；B=+10 的誤續時／錯判 B 勝可由首讀辨識。
- 尚無可公開控制的 SQL 中間失敗或提交中斷點，也未證明背景評估交易的故障注入，因此只規劃公開可見的互斥、已提交結果與重送。BE-22 檢查敗方未留下可見席位，未能強制重現交易中斷及勝方收據重讀。
- DB-12、DB-14、DB-15 及對應 HTTP／聊天案的 savedGame=in_progress 只能證明沒有保存終局；缺少公開唯讀房間狀態，不能以該值斷言已保存 paused 或由哪個操作寫入。成功快照可驗等待，拒絕後另做 sync 只證明同步時的可見狀態。離席後 members 不再回傳該席，故 DB-11、DB-13 與其 HTTP 案只驗離席、原裁定及留下者時鐘。
- BE-34 的 create／join／ready 缺同前提的隔離重播提交證據，DB-17 僅歸因 play。定時處理的實際啟動、注入時鐘、排程失敗重試，以及瀏覽器 B 先手、雙頁同步控制與指定快照延遲的整合接線仍需落地驗證。測試環境參考及 SELECT 摘錄無法確認寫入實作。
- FE-11 的房外頁缺可操作的原房聊天室入口，畫面僅驗房外看不到訊息；相同 roomId 的 GET／POST 拒絕由 BE-36、BE-37 直接驗證。BE-19 的關房碼由 join 拒絕與 members 空清單觀察，缺房碼的獨立唯讀入口。
- API 錯誤 message 未提供所有精確文案，使用回應 code 和有意義提示。人機的完整既有策略未見來源，只驗規格所述入口、電腦應手與輸入鎖。
