# 四子棋線上雙人對戰測試規劃初稿

Phase 2 步驟 5。輸入為 [spec](project/specs/001-connect-four-online/spec.md)、[plan](project/specs/001-connect-four-online/plan.md)、[合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI](project/specs/001-connect-four-online/ui/plan.md) 與 [研究](project/specs/001-connect-four-online/research.md)。候選角色、來源及去向見 [selected.md](selected.md)。

## 測試範疇

納入建房至終局、原身分續局與期限裁定、房內聊天、資料復原、授權與重送，以及既有模式和線上外觀回歸。不納入 spec Out of Scope 中的對戰技能、公開配對、會員、排行、再戰、單方重開、跨裝置接管及歷史清單。

30 秒含等於。合約 info 要求受期限約束的操作回應前保存應有裁定，拒絕亦同。拒絕的落子保留棋步與手數，裁定用期限規則。只有同步會續期；過期的原玩家只可同步讀等待或裁定。仍具資格者離開未裁定暫停局判認輸，離開已裁定房則只離席。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md O1、O5、§4–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md O2、§4–5 | US1、US2 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md O3、§4–5 | US1、US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml rooms、join、ready | US1、US2、US3 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml moves、GameSnapshot | US1、US2、US3 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml info、sync、leave | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml messages、MessageList | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端 |

## 測試組與開發順序

| 組 | 介面 | 層級與命令 |
| --- | --- | --- |
| 後端 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL、JaCoCo。 `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1–F4 | Node 狀態測試 `npm --prefix connect-four/frontend test`，Playwright Chromium `npm --prefix connect-four/frontend run test:e2e` |

US1（P1）先驗准入、棋局與基本快照。US2（P2）依賴 US1 的雙席與棋步。US3（P3）依賴 US1 棋局與 US2 的期限及恢復行為。命令沿用 research.md §1–4 的目標應用目錄。

## Seams

| 公開邊界 | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| POST rooms、join、ready | B1 | Bearer、准入、準備及收據接線 | 畫面及部分寫入故障點 |
| POST moves；OnlineRoom.play、snapshot | B2 | HTTP 行棋授權與收據；領域重力、終局及方向 | 領域方法沒有交易或傳輸證據 |
| POST sync、leave | B3 | 原身分、期限回應、授權與離席接線 | online context 的排程寫入者歸因 |
| POST／GET messages | B4、D4 | 持久化、隔離、排序、驗證與收據 | DOM 渲染與期限裁定歸因 |
| OnlineRoomStore.registerRoom、joinRoom、ready、leave、members | D1 | 唯一席、準備、收據、離席及提交 | Bearer 解析及 HTTP JSON |
| OnlineRoomStore.play、savedGame、moves | D2 | 獨立行棋與首次唯讀棋局 | HTTP 與畫面 |
| OnlineRoomStore.sync、assessRooms、members | D2、D3 | 無排程的時間控制、續期、個別裁定提交 | 排程 bean 實際啟動及服務接線 |
| 首頁模式、等候、棋盤；前端公開狀態協調入口（待建） | F1、F2 | 使用者操作、版本與房間選擇、顏色與控制 | 交易與寫入來源 |
| 原頁重整、離開與提示 | F3 | 保留原席、返回與終局鎖盤 | 精確 lastSeenAt |
| 聊天輸入與清單 DOM | F4 | 原文、副作用、提示 | 交易與排程 |

Service.create／join／ready／play／leave／sync 有直接宣告，未見可獨立接線的證據。OnlineRoom.resign、finish、evaluate、checkIn、away、expired 是領域計算候選，缺保存或原憑證授權。Store.createRoom、addMember、createGame、addMove 不取代完整命令。Store(Connections) 和另開 HTTP context 的環境能力取自 research.md §3–4 與本地摘錄。以 Store 取證仍保留對應 HTTP 及畫面案例。

## 測試資料與環境

- **庫**：每案例及資料組使用新 MySQL 8.4 容器的 connect_four_test，Flyway 建 schema，重啟案在案內保持同庫，執行後清除。雙前景頁使用獨立 Chromium BrowserContext、本機 8194／5194；HTTP 整合環境使用其配置埠。
- **身分**：A/B/C/D 暱稱小明／小華／小美／阿珍，HTTP 使用各自不透明 Bearer，測試值取 a／b／c／d 各重複 32 次；重送沿用原值。Store 使用對應憑證雜湊。O(n) 為 UUID 00000000-0000-4000-8000- 加 12 位十進數，H(n) 為 n 的 32-byte 大端表示，作 Store 公開參數的測試摘要，與原請求一致的重送沿用原值。房碼與 ID 取公開回傳，只有 Store 入參使用指定 ID。
- **時間**：T0＝2026-12-13T00:00:00Z，一般後端案固定 T0。時間案標為 +秒。Store 獨立連同庫且不啟 HTTP，期間無背景排程、輪詢、其他命令。HTTP 案只開指定呼叫者，停止頁面輪詢；參考環境能註冊 Clock 與首手，沒有已知停用排程的能力。Browser 旅程時間由隔離服務的可控時鐘驅動，實際接線待建。
- **先手**：Store／HTTP 時序案固定 A 先；可控先手來源以 C11 補 A、B 兩組。畫面旅程用開局宣告的實際先手 P 與另一席 Q。
- **首次唯讀**：savedGame(R)、moves(G)、members(R) 均為 SELECT。依各案先讀棋局、席位、lastSeenAt；GET messages 只讀訊息。禁止在首讀前 sync、另外送命令或等待排程。在確定先後案先讀第一個提交再送第二個；重疊案只斷言涵蓋合法集合及唯一提交，不由起跑時點推定提交順序。
- **輸入**：HTTP 根為 /api/online/rooms，建房直接 POST 根，join 為 POST 根/join，其他操作為 根/{R}/{suffix}。建房 body 為 nickname、operationId，join 加 code。ready 和 leave body 僅有 operationId。moves(k,t,c) 表示 {"operationId":O(k),"gameId":G,"turnNumber":t,"columnNumber":c}。messages(k,s) 表示 {"operationId":O(k),"messageText":s}。sync 無 body。Store 使用同一序列的鍵、H(k)、雜湊及指定時間，詳見各案。
- **比對方式**：相同表示指定欄位逐項同值同型別；同收據比較所有欄位；「恰」表示沒有額外項目；「依序」比較整列順序；「無房內資料」比對整個回應無房內快照、盤或訊息。盤由頂列開始，底數列 r、欄 c 對應 board[6-r][c-1]。錯誤比較合約 status、code 及可讀繁中 message；逐字回饋只使用 UI 或合約指定文字。

| Fixture | 內容及公開建立方式 | 最早可用 |
| --- | --- | --- |
| S1 首席房 | Store.registerRoom(O(901),T4ST01,O(902),小明,A 雜湊,O(1),H(1),T0)，回傳房 R | US1 DS-01 後 |
| S2 雙席房 | S1 後 Store.joinRoom(T4ST01,O(903),小華,B 雜湊,O(2),H(2),T0) | US1 DS-02 後 |
| SG 空局 | S2 以 A/B 的雜湊、O(3)/O(4)、H(3)/H(4)、T0 與固定首手呼叫 ready，取得 G | US1 DS-03 後 |
| S盤 | SG 依標明欄序呼叫 Store.play(R,玩家雜湊,O(100+t),H(100+t),G,t,欄,T0) | US1 DS-04 後 |
| H1 首席房 | A POST 根，小明及 O(1)，保存回應的房碼、R 與 A ID | US1 C01 後 |
| H2 雙席房 | B 用 H1 房碼、小華及 O(2) POST join | US1 C03 後 |
| HG 空局 | H2 兩席按序 ready O(3)、O(4)，取 G | US1 C11 後 |
| H盤 | HG 按明列欄序輪流送 moves(100+t,t,c)，時間 T0 | US1 C14 後 |
| U 雙頁 | 兩個前景頁執行 AJ-01 步驟 1–4 | US1 AJ-01 後 |
| L 期限局 | SG／HG 或各案指定的已行棋版本，兩席於 T0 各 sync；B 只按案例所列時刻 sync。Store 的 sync(R,雜湊,Clock) 以當次時刻傳入 | US2 DS-20／C46H 首次驗證相應異動後 |
| M 有訊息 | HG，A POST messages(201,你好)，雙席 GET 有序號 1 | US3 C66 後 |

## 測試案例

### US1 與朋友從建房玩到終局



#### DS-01 保存第一席

- **類型**：TDD Slice
- **介面／seam**：D1／registerRoom、members
- **意圖**：防止保存第一席的規則失效。
- **前置條件**：庫、時間、身分
- **輸入**：S1 列出的 registerRoom 入參
- **觀測通道**：Admission、members
- **預期輸出**：房碼 T4ST01，R=O(901)，一筆成員 O(902)、小明、未準備。
- **必須不變**：無，為新房。
- **預期 Red**：成功回傳但首讀無有效首席。
- **需求依據**：FR-001、FR-015


#### DS-02 保存補位

- **類型**：TDD Slice
- **介面／seam**：D1／joinRoom、members
- **意圖**：防止保存補位的規則失效。
- **前置條件**：S1
- **輸入**：S2 列出的 joinRoom 入參
- **觀測通道**：Admission、members
- **預期輸出**：同 R、恰 A/B 兩席，B 為 O(903)。
- **必須不變**：A 原席與暱稱。
- **預期 Red**：B 覆蓋 A。
- **需求依據**：FR-001、FR-002、FR-015


#### DS-03 雙席就緒只建一盤

- **類型**：TDD Slice
- **介面／seam**：D1、D2／ready、savedGame
- **意圖**：防止雙席就緒只建一盤的規則失效。
- **前置條件**：S2
- **輸入**：SG 列出的兩次 ready
- **觀測通道**：回傳及 savedGame
- **預期輸出**：首次無棋局，第二次一個空局、先手 A。
- **必須不變**：成員 ID 及席位。
- **預期 Red**：第一席準備即建局。
- **需求依據**：FR-003


#### DS-04 保存已確認一手

- **類型**：TDD Slice
- **介面／seam**：D2／play、savedGame、moves
- **意圖**：防止保存已確認一手的規則失效。
- **前置條件**：SG
- **輸入**：A play(R,A 雜湊,O(101),H(101),G,1,1,T0)
- **觀測通道**：Played 及首次 savedGame、moves
- **預期輸出**：欄 1 底列、恰一手、下一位 B。
- **必須不變**：棋局與先手。
- **預期 Red**：成功回傳後唯讀仍是空盤。
- **需求依據**：FR-004、FR-005、FR-015


#### C78 跨房同鍵只有一份准入提交

- **類型**：TDD Slice
- **介面／seam**：D1／joinRoom、members
- **意圖**：防止跨房同鍵只有一份准入提交的規則失效。
- **前置條件**：S1；A 另 registerRoom(O(911),T4ST02,O(912),小明,A 雜湊,O(11),H(11),T0)
- **輸入**：C 重疊以 O(30) 加入兩房，兩會員 ID O(921)、O(922)，各用 H(31)、H(32)，小美、C 雜湊、T0
- **觀測通道**：兩回傳及兩房首次 members
- **預期輸出**：恰一成功，另一操作衝突，兩房合計僅一位 C。
- **必須不變**：兩房原首席。
- **預期 Red**：敗方拒絕但亦留席。
- **需求依據**：FR-016；D1


#### C77a 連線故障後同鍵重試

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.play、savedGame
- **意圖**：防止連線故障後同鍵重試的規則失效。
- **前置條件**：SG；公開 Connections 首次取得不可用
- **輸入**：A play(R,A 雜湊,O(101),H(101),G,1,1,T0)，恢復供應並首讀後重送同一請求
- **觀測通道**：故障、前後 savedGame
- **預期輸出**：首次失敗且回復連線讀 0 手，重試後恰一手。
- **必須不變**：原局、先手。
- **預期 Red**：首次故障占用操作鍵而阻礙重試。
- **需求依據**：FR-015、FR-016；D1、D2


#### C01 建房取得房碼與首席

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms
- **意圖**：防止建房取得房碼與首席的規則失效。
- **前置條件**：庫、身分
- **輸入**：A 送小明、O(1)
- **觀測通道**：HTTP 回應
- **預期輸出**：201，非空房碼、waiting、一位小明、game=null。
- **必須不變**：無，房間新建。
- **預期 Red**：無房碼或無首席。
- **需求依據**：FR-001、US1-1


#### C02 遺失建房回應後重送回原收據

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms
- **意圖**：防止遺失建房回應後重送回原收據的規則失效。
- **前置條件**：H1；首次回應由觀測端保留，客戶端未收到
- **輸入**：A 原樣再送小明、O(1)
- **觀測通道**：HTTP 回應
- **預期輸出**：原 201、receipt、房碼及首席 ID。
- **必須不變**：原首席和房碼。
- **預期 Red**：重送分配另一房。
- **需求依據**：FR-016


#### C03 房碼補入原房第二席

- **類型**：TDD Slice
- **介面／seam**：B1／POST join
- **意圖**：防止房碼補入原房第二席的規則失效。
- **前置條件**：H1
- **輸入**：B 送小華、H1 房碼、O(2)
- **觀測通道**：HTTP 回應後首次讀取 members(R)
- **預期輸出**：201，原房兩個不同席。
- **必須不變**：A 原席與暱稱。
- **預期 Red**：取代 A。
- **需求依據**：FR-001、US1-1


#### C04 滿房拒絕第三席

- **類型**：TDD Slice
- **介面／seam**：B1／POST join
- **意圖**：防止滿房拒絕第三席的規則失效。
- **前置條件**：H2
- **輸入**：C 送小美、H2 房碼、O(30)
- **觀測通道**：HTTP 回應後首次讀取 members(R)
- **預期輸出**：409 ROOM_FULL，仍恰兩席。
- **必須不變**：原兩席。
- **預期 Red**：多第三席。
- **需求依據**：FR-002、US1-2


#### C05 不存在房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／POST join
- **意圖**：防止不存在房碼拒絕加入的規則失效。
- **前置條件**：庫
- **輸入**：C 送小美、NEVER26、O(30)
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND。
- **必須不變**：無，指定房不存在。
- **預期 Red**：回傳 201。
- **需求依據**：FR-002、US1-2


#### C06 兩人競爭僅取得一空席

- **類型**：TDD Slice
- **介面／seam**：B1／POST join
- **意圖**：防止兩人競爭僅取得一空席的規則失效。
- **前置條件**：H1
- **輸入**：C/D 同時用同一房碼、O(30)/O(31)、小美/阿珍
- **觀測通道**：HTTP 回應後首次讀取 members(R)
- **預期輸出**：恰一 201，另一 409 ROOM_FULL，房內恰兩席。
- **必須不變**：A 原席。
- **預期 Red**：兩人都成功。
- **需求依據**：FR-002、FR-016


#### C07 同一入房操作重疊保持一席

- **類型**：TDD Slice
- **介面／seam**：B1／POST join
- **意圖**：防止同一入房操作重疊保持一席的規則失效。
- **前置條件**：H1
- **輸入**：B 重疊兩次送小華、H1 房碼、O(2)
- **觀測通道**：HTTP 回應後首次讀取 members(R)
- **預期輸出**：均 201，同 receipt 與席位，只有一位 B。
- **必須不變**：A 原席。
- **預期 Red**：第二次另生 ID 或拒絕。
- **需求依據**：FR-016


#### C08a 同鍵改輸入拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms
- **意圖**：防止同鍵改輸入拒絕的規則失效。
- **前置條件**：H1
- **輸入**：A 用 O(1)、改暱稱小明二
- **觀測通道**：HTTP 回應後首次讀取 members(R)
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：A 原暱稱。
- **預期 Red**：新語義生效。
- **需求依據**：FR-016；合約 info、D1


#### C08b 同鍵改動作拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready
- **意圖**：防止同鍵改動作拒絕的規則失效。
- **前置條件**：H2
- **輸入**：B 以入房用過的 O(2) 準備
- **觀測通道**：HTTP 回應後首次讀取 members(R)、savedGame
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：B 未準備及無棋局。
- **預期 Red**：新語義生效。
- **需求依據**：FR-016；合約 info、D1


#### C08c 同鍵改房間拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／POST join
- **意圖**：防止同鍵改房間拒絕的規則失效。
- **前置條件**：H2，D 另用 O(90)、阿珍建一席房
- **輸入**：B 以 O(2)、小華及 D 房碼加入
- **觀測通道**：HTTP 回應後首次讀取 兩房 members
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：兩房原席。
- **預期 Red**：新語義生效。
- **需求依據**：FR-016；合約 info、D1


#### C10 只有第一席準備仍等候

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready
- **意圖**：防止只有第一席準備仍等候的規則失效。
- **前置條件**：H2
- **輸入**：A ready O(3)
- **觀測通道**：HTTP 回應後首次讀取 members(R)、savedGame
- **預期輸出**：200，A ready=true、B false、game=null。
- **必須不變**：兩席。
- **預期 Red**：第一席即開局。
- **需求依據**：FR-003


#### C11 同時準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready
- **意圖**：防止同時準備只開一局的規則失效。
- **前置條件**：H2；先手注入 A、B 各一組
- **輸入**：A/B 重疊 ready O(3)/O(4)
- **觀測通道**：HTTP 回應後首次讀取 members(R)、savedGame
- **預期輸出**：兩個 200，savedGame 與已開局的回應同一空盤及指定先手。
- **必須不變**：原席位。
- **預期 Red**：出現兩個 ID 或先手被覆蓋。
- **需求依據**：FR-003、FR-016、US1-3


#### C12a 原準備鍵重送保持原收據

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready
- **意圖**：防止原準備鍵重送保持原收據的規則失效。
- **前置條件**：HG
- **輸入**：B 用 O(4) 重送 ready
- **觀測通道**：HTTP 回應後首次讀取 members(R)、savedGame
- **預期輸出**：200、同 receipt、原局 G。
- **必須不變**：先手、棋盤。
- **預期 Red**：原收據被重新計算。
- **需求依據**：FR-003、FR-016、US1-3


#### C12b 開局後另鍵準備保持原局

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready
- **意圖**：防止開局後另鍵準備保持原局的規則失效。
- **前置條件**：HG
- **輸入**：A ready O(35)
- **觀測通道**：HTTP 回應後首次讀取 members(R)、savedGame
- **預期輸出**：savedGame 仍為同一 G。
- **必須不變**：棋盤、先手。
- **預期 Red**：另開一局。
- **需求依據**：FR-003


#### C13 房外準備遭拒

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready
- **意圖**：防止房外準備遭拒的規則失效。
- **前置條件**：H2
- **輸入**：C ready O(36)
- **觀測通道**：HTTP 回應後首次讀取 members(R)、savedGame
- **預期輸出**：403 ROOM_FORBIDDEN，回應無房內快照。
- **必須不變**：原兩席未準備、無棋局。
- **預期 Red**：C 令一席準備。
- **需求依據**：FR-016


#### C14 落入最低空格並換手

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止落入最低空格並換手的規則失效。
- **前置條件**：HG；先在本案確認 A/B 各落欄 1，第 1、2 手
- **輸入**：A moves(103,3,1)
- **觀測通道**：HTTP 回應後首次讀取 savedGame(R)、moves(G)
- **預期輸出**：200，rowNumber=3、board[3][0] 為 A、moveCount=3、下一席 B、turnNumber=4。
- **必須不變**：前兩棋子的位置和顏色。
- **預期 Red**：第 3 手懸空或仍輪到 A。
- **需求依據**：FR-004、FR-005、US1-4


#### C15 錯誤玩家遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止錯誤玩家遭拒的規則失效。
- **前置條件**：HG
- **輸入**：B moves(38,1,1)
- **觀測通道**：HTTP 回應後首次讀取 savedGame；有局時讀 moves
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：原棋局、棋步、手數和結果；未開局仍無局。
- **預期 Red**：拒絕後仍有新增棋步。
- **需求依據**：FR-005、US1-5


#### C16 過時棋局或手數遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止過時棋局或手數遭拒的規則失效。
- **前置條件**：H盤 [1,2]
- **輸入**：A moves(38,2,3)；另一組送第 3 手但 gameId=O(999)
- **觀測通道**：HTTP 回應後首次讀取 savedGame；有局時讀 moves
- **預期輸出**：409 STALE_TURN。
- **必須不變**：原棋局、棋步、手數和結果；未開局仍無局。
- **預期 Red**：拒絕後仍有新增棋步。
- **需求依據**：FR-005、US1-5


#### C17 滿欄遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止滿欄遭拒的規則失效。
- **前置條件**：H盤 [3,3,3,3,3,3]
- **輸入**：A moves(38,7,3)
- **觀測通道**：HTTP 回應後首次讀取 savedGame；有局時讀 moves
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：原棋局、棋步、手數和結果；未開局仍無局。
- **預期 Red**：拒絕後仍有新增棋步。
- **需求依據**：FR-005、US1-5


#### C18 越界欄遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止越界欄遭拒的規則失效。
- **前置條件**：HG
- **輸入**：A moves(38,1,0)／moves(38,1,8)，各一組
- **觀測通道**：HTTP 回應後首次讀取 savedGame；有局時讀 moves
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：原棋局、棋步、手數和結果；未開局仍無局。
- **預期 Red**：拒絕後仍有新增棋步。
- **需求依據**：FR-005、US1-5


#### C19 終局後新落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止終局後新落子遭拒的規則失效。
- **前置條件**：H盤 [1,2,1,2,1,2,1]
- **輸入**：B moves(38,8,3)
- **觀測通道**：HTTP 回應後首次讀取 savedGame；有局時讀 moves
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：原棋局、棋步、手數和結果；未開局仍無局。
- **預期 Red**：拒絕後仍有新增棋步。
- **需求依據**：FR-005、FR-006、FR-016、US1-5


#### C20 房外落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止房外落子遭拒的規則失效。
- **前置條件**：HG
- **輸入**：C moves(38,1,1)
- **觀測通道**：HTTP 回應後首次讀取 savedGame；有局時讀 moves
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：原棋局、棋步、手數和結果；未開局仍無局。
- **預期 Red**：拒絕後仍有新增棋步。
- **需求依據**：FR-016


#### C24 未開局落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止未開局落子遭拒的規則失效。
- **前置條件**：H2
- **輸入**：A moves(38,1,1)，gameId=O(999)
- **觀測通道**：HTTP 回應後首次讀取 savedGame；有局時讀 moves
- **預期輸出**：409 GAME_UNAVAILABLE。
- **必須不變**：原棋局、棋步、手數和結果；未開局仍無局。
- **預期 Red**：拒絕後仍有新增棋步。
- **需求依據**：FR-005


#### C21a 同手重送只算一步

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止同手重送只算一步的規則失效。
- **前置條件**：HG
- **輸入**：A moves(40,1,1)，重疊送兩次
- **觀測通道**：HTTP 回應後首次讀取 savedGame(R)、moves(G)
- **預期輸出**：兩次 200、同 receipt、第 1 欄底列一顆、moveCount=1、換到 B。
- **必須不變**：原局、先手。
- **預期 Red**：第二次多一手或換回 A。
- **需求依據**：FR-016、SC-003


#### C21b 同手重送只算一步

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止同手重送只算一步的規則失效。
- **前置條件**：HG
- **輸入**：A moves(40,1,1)，保留首次回應供觀測，客戶端遺失後重送
- **觀測通道**：HTTP 回應後首次讀取 savedGame(R)、moves(G)
- **預期輸出**：兩次 200、同 receipt、第 1 欄底列一顆、moveCount=1、換到 B。
- **必須不變**：原局、先手。
- **預期 Red**：第二次多一手或換回 A。
- **需求依據**：FR-016、SC-003


#### C22 同回合異鍵只有一手

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止同回合異鍵只有一手的規則失效。
- **前置條件**：HG
- **輸入**：A 重疊 moves(41,1,1)、moves(42,1,2)
- **觀測通道**：HTTP 回應後首次讀取 savedGame(R)、moves(G)
- **預期輸出**：恰一 200，另一為回合失效拒絕；首讀一手，欄位對應成功回應。
- **必須不變**：原局、先手。
- **預期 Red**：兩份收據都確認棋步。
- **需求依據**：FR-005、FR-016


#### C23a 同一終局手重送保留原裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止同一終局手重送保留原裁定的規則失效。
- **前置條件**：H盤 [1,2,1,2,1,2]
- **輸入**：A 重疊二次 moves(43,7,1)
- **觀測通道**：HTTP 回應後首次讀取 savedGame(R)、moves(G)
- **預期輸出**：同收據，恰 7 手、connect_four、A 勝。
- **必須不變**：前六手。
- **預期 Red**：另一個收據改裁定或追加棋步。
- **需求依據**：FR-006、FR-016


#### C30 兩原席同步相同棋局

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST sync
- **意圖**：防止兩原席同步相同棋局的規則失效。
- **前置條件**：H盤 [1]
- **輸入**：A/B 各 POST sync
- **觀測通道**：HTTP 回應
- **預期輸出**：相同 G、board[5][0] 為 A、moveCount=1、currentMemberId=B、turnNumber=2。
- **必須不變**：原棋步、各自 youMemberId。
- **預期 Red**：一方讀到空盤或行棋者錯誤。
- **需求依據**：FR-004、US1-4


#### C25 直連四

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止直連四的規則失效。
- **前置條件**：時間；OnlineRoom(O(904),A O(902) red,B O(903) yellow,欄序除末手)；前序仍 in_progress
- **輸入**：完整欄序 [1,2,1,2,1,2,1]；以末手奇數 A、偶數 B、位置為手數、末值為欄呼叫 play
- **觀測通道**：Move 與 snapshot
- **預期輸出**：第 7 手 A 勝，欄 1 底數第 4 列；result=connect_four；終局的 currentMemberId、turnNumber 為 null。
- **必須不變**：原棋子位置與席色。
- **預期 Red**：顯示進行中、錯誤勝方或錯誤裁定。
- **需求依據**：FR-006、US1-6


#### C26 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止橫連四的規則失效。
- **前置條件**：時間；OnlineRoom(O(904),A O(902) red,B O(903) yellow,欄序除末手)；前序仍 in_progress
- **輸入**：完整欄序 [6,2,6,1,4,1,3,1,5]；以末手奇數 A、偶數 B、位置為手數、末值為欄呼叫 play
- **觀測通道**：Move 與 snapshot
- **預期輸出**：第 9 手 A 勝；result=connect_four；終局的 currentMemberId、turnNumber 為 null。
- **必須不變**：原棋子位置與席色。
- **預期 Red**：顯示進行中、錯誤勝方或錯誤裁定。
- **需求依據**：FR-006、US1-6


#### C27 兩方向斜連四

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止兩方向斜連四的規則失效。
- **前置條件**：時間；OnlineRoom(O(904),A O(902) red,B O(903) yellow,欄序除末手)；前序仍 in_progress
- **輸入**：完整欄序 [5,2,5,7,7,4,3,6,5,3,7,1,4,4,3,5 ／ 5,2,3,3,4,3,1,1,2,6,4,5,2,4,6,3]；以末手奇數 A、偶數 B、位置為手數、末值為欄呼叫 play
- **觀測通道**：Move 與 snapshot
- **預期輸出**：兩組均第 16 手 B 勝；result=connect_four；終局的 currentMemberId、turnNumber 為 null。
- **必須不變**：原棋子位置與席色。
- **預期 Red**：顯示進行中、錯誤勝方或錯誤裁定。
- **需求依據**：FR-006、US1-6


#### C28 滿盤無連四判和

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止滿盤無連四判和的規則失效。
- **前置條件**：時間；OnlineRoom(O(904),A O(902) red,B O(903) yellow,欄序除末手)；前序仍 in_progress
- **輸入**：完整欄序 [4,5,2,4,5,3,6,5,4,6,2,4,2,1,1,4,5,5,4,3,3,6,5,2,7,2,2,3,6,1,6,6,1,7,1,1,7,7,3,3,7,7]；以末手奇數 A、偶數 B、位置為手數、末值為欄呼叫 play
- **觀測通道**：Move 與 snapshot
- **預期輸出**：第 42 手 draw、winnerMemberId=null；終局的 currentMemberId、turnNumber 為 null。
- **必須不變**：原棋子位置與席色。
- **預期 Red**：顯示進行中、錯誤勝方或錯誤裁定。
- **需求依據**：FR-006、US1-6


#### C29 第 42 手連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止第 42 手連四優先的規則失效。
- **前置條件**：時間；OnlineRoom(O(904),A O(902) red,B O(903) yellow,欄序除末手)；前序仍 in_progress
- **輸入**：完整欄序 [3,4,6,2,5,4,6,2,1,1,3,1,5,1,5,2,3,7,7,4,4,6,1,5,1,3,6,3,2,6,7,3,6,2,2,7,4,5,4,7,5,7]；以末手奇數 A、偶數 B、位置為手數、末值為欄呼叫 play
- **觀測通道**：Move 與 snapshot
- **預期輸出**：第 42 手 B 勝；result=connect_four；終局的 currentMemberId、turnNumber 為 null。
- **必須不變**：原棋子位置與席色。
- **預期 Red**：顯示進行中、錯誤勝方或錯誤裁定。
- **需求依據**：FR-006、US1-6


#### C33 等候離開後可補位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／leave、join
- **意圖**：防止等候離開後可補位的規則失效。
- **前置條件**：H2；A ready O(3)
- **輸入**：B leave O(50)，首讀後 C 以原碼、小美、O(51) join
- **觀測通道**：HTTP 回應後首次讀取 members(R)
- **預期輸出**：leave 200，首讀僅 A 且未準備；C 加入同房並取得空席。
- **必須不變**：A 原席、房碼及無局。
- **預期 Red**：A 保持準備，或空席無法補。
- **需求依據**：FR-007、US1-7


#### C34 空房關閉後舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B1、B3／leave、join
- **意圖**：防止空房關閉後舊碼失效的規則失效。
- **前置條件**：H1
- **輸入**：A leave O(50)，首讀後 C 以原碼、小美、O(51) join
- **觀測通道**：HTTP 回應後首次讀取 members(R)
- **預期輸出**：leave 200，首讀無有效成員，join 404 ROOM_NOT_FOUND。
- **必須不變**：無，最後一個有效席已離開。
- **預期 Red**：用舊碼仍能入房。
- **需求依據**：FR-002、FR-007、US1-2、US1-7


#### C35 離開重送保持收據和補位者

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止離開重送保持收據和補位者的規則失效。
- **前置條件**：H2，依 C33 完成 B 離開及 C 補位
- **輸入**：B 重送 leave O(50)
- **觀測通道**：HTTP 回應後首次讀取 members(R)
- **預期輸出**：200、原 receipt、room=null，A/C 仍在。
- **必須不變**：C 的 ID 及席位。
- **預期 Red**：重送移除 C。
- **需求依據**：FR-016


#### C09 舊房碼不能接管已開局席位

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止舊房碼不能接管已開局席位的規則失效。
- **前置條件**：HG 或 H盤 [1,2,1,2,1,2,1]
- **輸入**：C 用該碼、小美、O(52) join
- **觀測通道**：HTTP 回應後首次讀取 members(R)、savedGame
- **預期輸出**：409 ROOM_UNAVAILABLE。
- **必須不變**：原兩席和棋局。
- **預期 Red**：C 取回任一原席。
- **需求依據**：FR-011、FR-016


#### AJ-01 兩頁從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1–B3／首頁真後端
- **意圖**：完成故事的獨立驗收流程。
- **前置條件**：庫、時間、身分；A/B 各自開首頁
- **輸入**：
  1. A 點「線上雙人」，填暱稱小明，點「建立房間」。
  2. B 選線上雙人，填暱稱小華與 A 的房碼，點「加入房間」。
  3. A 點「準備」。
  4. B 點「準備」，取共同先手 P，另一席 Q。
  5. 第 1 手由 P 點第 1 欄。
  6. 第 2 手由 Q 點第 2 欄。
  7. 第 3 手由 P 點第 1 欄。
  8. 第 4 手由 Q 點第 2 欄。
  9. 第 5 手由 P 點第 1 欄。
  10. 第 6 手由 Q 點第 2 欄。
  11. 第 7 手由 P 點第 1 欄。
- **觀測通道**：各頁顯示、操作控制與 HTTP 回應。
- **預期輸出**：
  1. A 看到房碼、暱稱及「等待朋友加入」。
  2. 雙頁同房，小明與小華各有座位。
  3. 雙頁顯示 A 已準備、B 未準備，尚未開局。
  4. 同一空局、0 手、同一先手 P，只有 P 可落子。
  5. 兩頁均確認 1 手，新增棋子落第 1 欄底數第 1 列，僅 Q 可下手。
  6. 兩頁均確認 2 手，新增棋子落第 2 欄底數第 1 列，僅 P 可下手。
  7. 兩頁均確認 3 手，新增棋子落第 1 欄底數第 2 列，僅 Q 可下手。
  8. 兩頁均確認 4 手，新增棋子落第 2 欄底數第 2 列，僅 P 可下手。
  9. 兩頁均確認 5 手，新增棋子落第 1 欄底數第 3 列，僅 Q 可下手。
  10. 兩頁均確認 6 手，新增棋子落第 2 欄底數第 3 列，僅 P 可下手。
  11. 兩頁 7 手、第 1 欄 4 顆 P 直連，顯示同一勝方 P，兩頁棋盤鎖定。
- **必須不變**：既有席位、房碼、已確認棋子的位置。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-4、US1-6


#### C31a 忽略同房舊版本

- **類型**：TDD Slice
- **介面／seam**：F2／前端狀態協調
- **意圖**：防止忽略同房舊版本的規則失效。
- **前置條件**：U；可注入快照的公開入口待建
- **輸入**：先收到同房 revision 9 的兩手 [1,2]，再收 revision 8 的一手 [1]
- **觀測通道**：盤面、手數與控制
- **預期輸出**：仍是兩手、A 回合、A 欄位可用。
- **必須不變**：當前房。
- **預期 Red**：盤面退到一手。
- **需求依據**：FR-004、US1-4


#### C31b 忽略舊房回應

- **類型**：TDD Slice
- **介面／seam**：F2／前端狀態協調
- **意圖**：防止忽略舊房回應的規則失效。
- **前置條件**：U；切換目前房 R2
- **輸入**：先收 R2 revision 2 空盤，再收 R1 revision 9 兩手盤
- **觀測通道**：公開狀態、欄按鈕
- **預期輸出**：仍是 R2 空盤及其回合控制。
- **必須不變**：R2 當前選擇。
- **預期 Red**：舊房盤面覆蓋新房。
- **需求依據**：FR-004、US1-4


#### C74 保留同機紅黃輪替

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式與棋盤
- **意圖**：防止保留同機紅黃輪替的規則失效。
- **前置條件**：前端新首頁
- **輸入**：點「同機雙人」、第 1、2 欄
- **觀測通道**：棋盤、回合
- **預期輸出**：第 1、2 欄底格各一顆不同顏色，回到首位玩家。
- **必須不變**：首手棋子。
- **預期 Red**：連下兩顆同色。
- **需求依據**：FR-017、US1-8


#### C75 保留電腦應手

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式與棋盤
- **意圖**：防止保留電腦應手的規則失效。
- **前置條件**：前端新首頁
- **輸入**：點「人機對戰」、第 4 欄
- **觀測通道**：棋盤、回合以及欄位
- **預期輸出**：電腦走棋時停用，完成後紅黃各一顆，回玩家。
- **必須不變**：玩家第 4 欄棋子。
- **預期 Red**：未應手或走棋時能下子。
- **需求依據**：FR-017、US1-8


#### C76 線上房使用指定外觀

- **類型**：TDD Slice
- **介面／seam**：F1、F2／房與棋盤
- **意圖**：防止線上房使用指定外觀的規則失效。
- **前置條件**：U
- **輸入**：依序點第 1、2 欄
- **觀測通道**：實際樣式、焦點與欄位名稱
- **預期輸出**：深藍 #0B1630、紅 #F76472、黃 #FFD15C，字型堆疊以 system-ui 起頭，欄位可聚焦與識別。
- **必須不變**：房碼與座位。
- **預期 Red**：使用錯誤色碼或欄位無法操作。
- **需求依據**：FR-018、US1-8


#### C32 雙頁在兩秒內顯示確認手與回合

- **類型**：TDD Slice
- **介面／seam**：F2、B3／真雙頁
- **意圖**：防止雙頁在兩秒內顯示確認手與回合的規則失效。
- **前置條件**：U，本機、雙前景且均連線、無額外延遲
- **輸入**：先手按第 1 欄一次；由發起方第 1 手確認起算
- **觀測通道**：同一單調時基及雙頁已確認狀態
- **預期輸出**：對手同時看到第 1 手和新回合耗時 ≤ 2000ms，若起算時已看到正確狀態則為 0。
- **必須不變**：房與兩席。
- **預期 Red**：有棋子但新回合超過 2000ms 才顯示。
- **需求依據**：NFR-001、SC-002、US1-4


### US2 離線後在期限內續局


#### DS-20 同步保存確認在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／Store.sync、members
- **意圖**：防止同步保存確認在線時間的規則失效。
- **前置條件**：S盤 [1]、時間 +1.000 秒
- **輸入**：B sync(R,B 雜湊,Clock +1.000)
- **觀測通道**：Membership 與首讀 members
- **預期輸出**：B lastSeenAt=T0+1.000，A lastSeenAt=T0，仍 playing。
- **必須不變**：棋局 ID、已確認的棋步與先手。
- **預期 Red**：回應更新但資料仍是 T0。
- **需求依據**：FR-010、FR-011；D3


#### DS-21 離開交易保存離席與認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.leave、members、savedGame
- **意圖**：防止離開交易保存離席與認輸的規則失效。
- **前置條件**：S盤 [1]，T0
- **輸入**：A leave(R,A 雜湊,O(55),H(55),Clock T0)
- **觀測通道**：Membership、首讀 members 與 savedGame
- **預期輸出**：A 釋位，保留第 1 手，resignation、B 勝。
- **必須不變**：B 原席與第 1 手。
- **預期 Red**：回應判認輸但資料仍進行中。
- **需求依據**：FR-008、FR-015


#### C46D A 到期同步且 B 在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止A 到期同步且 B 在線的規則失效。
- **前置條件**：SG；兩席於 T0 同步，A=T0、B=+26.000；操作 +30.000。
- **輸入**：A sync(R,原雜湊,Clock 取前提的目標時刻)
- **觀測通道**：Membership 房狀態與首次 savedGame、members
- **預期輸出**：timeout、B 勝，A 不續期。Membership.room.status=finished。
- **必須不變**：棋局 ID、已確認的棋步與先手。
- **預期 Red**：仍 in_progress 或 A 被續期。
- **需求依據**：FR-010；合約 info、sync


#### C47D A 到期且對手暫離時等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止A 到期且對手暫離時等待的規則失效。
- **前置條件**：L 空盤；A=T0、B=+10.000；操作 +30.000。
- **輸入**：A sync(R,原雜湊,Clock 取前提的目標時刻)
- **觀測通道**：Membership 房狀態與首次 savedGame、members
- **預期輸出**：棋局 in_progress、無勝方、A 不續期。Membership.room.status=paused。
- **必須不變**：棋局 ID、已確認的棋步與先手。
- **預期 Red**：A 被續期或先裁定任一方勝。
- **需求依據**：FR-010；合約 info、sync


#### C48D 到期後由仍合資格的 B 返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止到期後由仍合資格的 B 返回的規則失效。
- **前置條件**：L 空盤；A=T0、B=+10.000；+30.000 由 A sync 建立等待，目標是 +39.999 的 B sync。
- **輸入**：B sync(R,原雜湊,Clock 取前提的目標時刻)
- **觀測通道**：Membership 房狀態與首次 savedGame、members
- **預期輸出**：timeout、B 勝，A 時間保持 T0。Membership.room.status=finished。
- **必須不變**：棋局 ID、已確認的棋步與先手。
- **預期 Red**：B 回來仍等待，或錯判作廢。
- **需求依據**：FR-010；合約 info、sync


#### C49D 兩席均到期同步作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止兩席均到期同步作廢的規則失效。
- **前置條件**：L 空盤；兩席=T0，操作 +30.000；另跑 B=+10.000、操作 +40.000。錯開組在 +30.000 先由 A sync 看到等待。
- **輸入**：A sync(R,原雜湊,Clock 取前提的目標時刻)
- **觀測通道**：Membership 房狀態與首次 savedGame、members
- **預期輸出**：void、無勝方、A 不續期。Membership.room.status=finished。
- **必須不變**：棋局 ID、已確認的棋步與先手。
- **預期 Red**：比賽未作廢或出現勝方。
- **需求依據**：FR-010；合約 info、sync


#### C50D 終局後原憑證可讀原裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止終局後原憑證可讀原裁定的規則失效。
- **前置條件**：L 空盤；A=T0、B=+26.000；+30.000 同環境內先由 A sync 確認 timeout/B，目標操作 +31.000。
- **輸入**：A sync(R,原雜湊,Clock 取前提的目標時刻)
- **觀測通道**：Membership 房狀態與首次 savedGame、members
- **預期輸出**：timeout、B 勝，A 不續期。Membership.room.status=finished。
- **必須不變**：棋局 ID、已確認的棋步與先手。
- **預期 Red**：原裁定被重置或 A 重新續期。
- **需求依據**：FR-010；合約 info、sync


#### C52D 到期的當前玩家落子須拒絕並裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止到期的當前玩家落子須拒絕並裁定的規則失效。
- **前置條件**：L 欄序 []；A=T0、B=+26.000；操作 +30.000，請求者為既有當前席。
- **輸入**：A play(R,原雜湊,O(212),H(212),G,1,3,目標時刻)
- **觀測通道**：公開拒絕結果及第一次唯讀 savedGame、moves、members
- **預期輸出**：拒絕命令；timeout、B 勝。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt 與手數。
- **預期 Red**：正確拒絕卻仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016；合約 info、moves


#### C53D 在線的當前玩家須先讓到期裁定生效

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止在線的當前玩家須先讓到期裁定生效的規則失效。
- **前置條件**：L 欄序 [1]；A=T0、B=+26.000；操作 +30.000，請求者為既有當前席。
- **輸入**：B play(R,原雜湊,O(213),H(213),G,2,3,目標時刻)
- **觀測通道**：公開拒絕結果及第一次唯讀 savedGame、moves、members
- **預期輸出**：拒絕命令；timeout、B 勝。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt 與手數。
- **預期 Red**：接受第 2 手，或拒絕但漏保存裁定。
- **需求依據**：FR-005、FR-010、FR-016；合約 info、moves


#### C54aD A 到期而 B 尚在期限內時拒絕 A

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止A 到期而 B 尚在期限內時拒絕 A的規則失效。
- **前置條件**：L 欄序 []；A=T0、B=+10.000；操作 +30.000，請求者為既有當前席。
- **輸入**：A play(R,原雜湊,O(214),H(214),G,1,3,目標時刻)
- **觀測通道**：公開拒絕結果及第一次唯讀 savedGame、moves、members
- **預期輸出**：拒絕命令；保持 in_progress、無勝方。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt 與手數。
- **預期 Red**：A 落子或提前裁定。
- **需求依據**：FR-005、FR-010、FR-016；合約 info、moves


#### C54bD 暫離未到期的 B 落子不得返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止暫離未到期的 B 落子不得返回的規則失效。
- **前置條件**：L 欄序 [1]；A=T0、B=+10.000；操作 +30.000，請求者為既有當前席。
- **輸入**：B play(R,原雜湊,O(214),H(214),G,2,3,目標時刻)
- **觀測通道**：公開拒絕結果及第一次唯讀 savedGame、moves、members
- **預期輸出**：拒絕命令；保持 in_progress、無勝方。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt 與手數。
- **預期 Red**：B 落子或刷新在線時間。
- **需求依據**：FR-005、FR-010、FR-016；合約 info、moves


#### C55D 兩席到期的合法原回合落子須作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止兩席到期的合法原回合落子須作廢的規則失效。
- **前置條件**：L 欄序 []；兩席=T0，操作 +30.000；另跑 B=+10.000、操作 +40.000，請求者為既有當前席。
- **輸入**：A play(R,原雜湊,O(215),H(215),G,1,3,目標時刻)
- **觀測通道**：公開拒絕結果及第一次唯讀 savedGame、moves、members
- **預期輸出**：拒絕命令；void、無勝方。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt 與手數。
- **預期 Red**：有拒絕但資料未作廢。
- **需求依據**：FR-005、FR-010、FR-016；合約 info、moves


#### C56D 到期 A 拒絕離席並保存 B 勝

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave
- **意圖**：防止到期 A 拒絕離席並保存 B 勝的規則失效。
- **前置條件**：L 欄序 [1]；A=T0、B=+26.000；操作 +30.000。
- **輸入**：A leave(R,原雜湊,O(216),H(216),Clock 目標時刻)
- **觀測通道**：原操作回傳、首次 savedGame、members；未離席者讀 lastSeenAt
- **預期輸出**：拒絕；timeout、B 勝、A 未離席。
- **必須不變**：棋局 ID、已確認的棋步與先手。未離席者的原 lastSeenAt。
- **預期 Red**：拒絕但漏寫 timeout，或移除 A。
- **需求依據**：FR-008、FR-010、FR-016；合約 info、leave


#### C57D 尚在線 B 離席前先保存逾時勝

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave
- **意圖**：防止尚在線 B 離席前先保存逾時勝的規則失效。
- **前置條件**：L 欄序 [1]；A=T0、B=+26.000；操作 +30.000。
- **輸入**：B leave(R,原雜湊,O(217),H(217),Clock 目標時刻)
- **觀測通道**：原操作回傳、首次 savedGame、members；未離席者讀 lastSeenAt
- **預期輸出**：成功；timeout、B 勝，B 離席。
- **必須不變**：棋局 ID、已確認的棋步與先手。未離席者的原 lastSeenAt。
- **預期 Red**：B 離席被誤判為認輸。
- **需求依據**：FR-008、FR-010、FR-016；合約 info、leave


#### C58D 等待中的過期 A 離席遭拒

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave
- **意圖**：防止等待中的過期 A 離席遭拒的規則失效。
- **前置條件**：L 欄序 [1]；A=T0、B=+10.000；操作 +30.000。
- **輸入**：A leave(R,原雜湊,O(218),H(218),Clock 目標時刻)
- **觀測通道**：原操作回傳、首次 savedGame、members；未離席者讀 lastSeenAt
- **預期輸出**：拒絕；仍 in_progress、無勝方、A 未離席。
- **必須不變**：棋局 ID、已確認的棋步與先手。未離席者的原 lastSeenAt。
- **預期 Red**：拒絕卻更換裁定或移除 A。
- **需求依據**：FR-008、FR-010、FR-016；合約 info、leave


#### C59D 尚具資格 B 離開等待局判認輸

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave
- **意圖**：防止尚具資格 B 離開等待局判認輸的規則失效。
- **前置條件**：L 欄序 [1]；A=T0、B=+10.000；操作 +30.000。
- **輸入**：B leave(R,原雜湊,O(219),H(219),Clock 目標時刻)
- **觀測通道**：原操作回傳、首次 savedGame、members；未離席者讀 lastSeenAt
- **預期輸出**：成功；resignation、A 勝，B 離席。
- **必須不變**：棋局 ID、已確認的棋步與先手。未離席者的原 lastSeenAt。
- **預期 Red**：B 已離席但裁定逾時或未裁定。
- **需求依據**：FR-008、FR-010、FR-016；合約 info、leave


#### C60D 雙方到期離席先保存作廢

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave
- **意圖**：防止雙方到期離席先保存作廢的規則失效。
- **前置條件**：L 欄序 [1]；兩席=T0，操作 +30.000；另跑 B=+10.000、操作 +40.000。
- **輸入**：A／B 各一組 leave(R,原雜湊,O(220),H(220),Clock 目標時刻)
- **觀測通道**：原操作回傳、首次 savedGame、members；未離席者讀 lastSeenAt
- **預期輸出**：拒絕；void、無勝方，發起者未離席。
- **必須不變**：棋局 ID、已確認的棋步與先手。未離席者的原 lastSeenAt。
- **預期 Red**：只拒絕但未保存作廢。
- **需求依據**：FR-008、FR-010、FR-016；合約 info、leave


#### C79D 逾期重播原棋步結果並保存期限裁定

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.play
- **意圖**：防止逾期重播原棋步結果並保存期限裁定的規則失效。
- **前置條件**：L 欄序 [1]，A 原先 O(101)；A=T0、B=+26.000；操作 +30.000。
- **輸入**：A 原樣 play(R,A 雜湊,O(101),H(101),G,1,1,目標時刻)
- **觀測通道**：原結果、首次 savedGame、moves、members
- **預期輸出**：同一原棋步收據，同時保存 timeout、B 勝。
- **必須不變**：仍一手、A lastSeenAt=T0。
- **預期 Red**：回原收據卻未裁定，或新建棋步。
- **需求依據**：FR-010、FR-016；合約 info、moves


#### C51a 無玩家呼叫時評估 timeout

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms
- **意圖**：防止無玩家呼叫時評估 timeout的規則失效。
- **前置條件**：L [1]；A=T0、B=+26.000；操作 +30.000。HTTP 未啟動。
- **輸入**：在目標時刻只呼叫 assessRooms(Clock) 一次
- **觀測通道**：首次 savedGame、members，無其他寫操作
- **預期輸出**：應保存 timeout、B 勝。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt。
- **預期 Red**：應寫裁定卻仍 in_progress，或等待時提早寫入勝方。
- **需求依據**：FR-010；plan B3；D2、D3


#### C51b 無玩家呼叫時評估 等待，savedGame 仍 in_progress 且無勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms
- **意圖**：防止無玩家呼叫時評估 等待，savedGame 仍 in_progress 且無勝方的規則失效。
- **前置條件**：L [1]；A=T0、B=+10.000；操作 +30.000。HTTP 未啟動。
- **輸入**：在目標時刻只呼叫 assessRooms(Clock) 一次
- **觀測通道**：首次 savedGame、members，無其他寫操作
- **預期輸出**：應保存 等待，savedGame 仍 in_progress 且無勝方。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt。
- **預期 Red**：應寫裁定卻仍 in_progress，或等待時提早寫入勝方。
- **需求依據**：FR-010；plan B3；此案只斷言等待無終局，公開首讀沒有房狀態


#### C51c 無玩家呼叫時評估 void

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms
- **意圖**：防止無玩家呼叫時評估 void的規則失效。
- **前置條件**：L [1]；兩席=T0，操作 +30.000；另跑 B=+10.000、操作 +40.000。HTTP 未啟動。
- **輸入**：在目標時刻只呼叫 assessRooms(Clock) 一次
- **觀測通道**：首次 savedGame、members，無其他寫操作
- **預期輸出**：應保存 void、無勝方。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt。
- **預期 Red**：應寫裁定卻仍 in_progress，或等待時提早寫入勝方。
- **需求依據**：FR-010；plan B3；D2、D3


#### C80 定時裁定跨同庫服務重啟保留

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／assessRooms、savedGame、POST sync
- **意圖**：防止定時裁定跨同庫服務重啟保留的規則失效。
- **前置條件**：L [1]；A=T0、B=+26.000；操作 +30.000。先依 C51a 評估並唯讀保存結果。
- **輸入**：同容器結束並重新建立 HTTP context；啟動前以新連線讀同庫，啟動後 B POST sync
- **觀測通道**：新連線 savedGame、啟動後快照
- **預期輸出**：首次重讀即為 G、一手、timeout 且 B 勝；上線後相同。
- **必須不變**：棋局 ID、已確認的棋步與先手。
- **預期 Red**：重啟前讀到正確裁定，新連線讀回進行中。
- **需求依據**：FR-010、FR-015；plan B3


#### C41 期限前原憑證同步續局

- **類型**：TDD Slice
- **介面／seam**：D3、D2／Store.sync
- **意圖**：防止期限前原憑證同步續局的規則失效。
- **前置條件**：L [1]；A=T0、B=+26.000；操作 +29.999。
- **輸入**：A sync(R,A 雜湊,Clock +29.999)
- **觀測通道**：回傳與首次 members、savedGame
- **預期輸出**：原 A ID、A lastSeenAt=+29.999，playing，棋局仍 in_progress，B 為下一手。
- **必須不變**：棋局 ID、已確認的棋步與先手。B lastSeenAt=+26.000。
- **預期 Red**：原憑證回來仍不可行棋或 A 原席被換。
- **需求依據**：FR-010、FR-011、SC-004


#### C39 4.999 秒仍可行棋

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止4.999 秒仍可行棋的規則失效。
- **前置條件**：L 空盤；兩席=T0，操作 +4.999；兩席均未跨暫離界線。
- **輸入**：A play(R,A 雜湊,O(165),H(165),G,1,1,+4.999)
- **觀測通道**：回傳與首讀 savedGame、members
- **預期輸出**：合法落子，儲存恰一手，換到 B。
- **必須不變**：兩席 lastSeenAt=T0、原局。
- **預期 Red**：提早以 GAME_PAUSED 拒絕。
- **需求依據**：FR-005、FR-009、FR-010


#### C77b 半套寫入中斷後保持原狀並可重試

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store 公開命令、Connections
- **意圖**：防止半套寫入中斷後保持原狀並可重試的規則失效。
- **前置條件**：S1／S2／SG 或 L，按目標命令選下列資料；具可證明「首項寫入已執行、交易尚未提交」的故障窗口時可執行
- **輸入**：各用獨立資料案在窗口斷線：registerRoom 用 DS-01；joinRoom 用 DS-02；ready 用 DS-03 第二席；play 用 DS-04；leave 用 DS-21；sync 用 DS-20；assessRooms 用 C51a。恢復後先唯讀，再重試原命令。
- **觀測通道**：錯誤回應及首次 members／savedGame／moves（依案），再讀重試結果與原鍵回傳
- **預期輸出**：只有完整提交可見。未提交的房、會員、棋步、裁定、時間或收據不留下半套；重試同鍵只生效一次。
- **必須不變**：故障前已確認的會員、棋步及時間。
- **預期 Red**：拒絕後留下已增手數或占用原鍵。
- **需求依據**：FR-015、FR-016；plan B3、research §3


#### C46H A 到期同步且 B 在線

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止A 到期同步且 B 在線的規則失效。
- **前置條件**：HG；在本案用同一同步入口建立初始狀態，A=T0、B=+26.000；操作 +30.000。
- **輸入**：A POST sync
- **觀測通道**：200 的 RoomSnapshot 與首次 savedGame、members
- **預期輸出**：timeout、B 勝，A 不續期。finished、canAct=false、game.result=timeout、winnerMemberId=B。
- **必須不變**：棋局 ID、已確認的棋步與先手。
- **預期 Red**：仍 in_progress 或 A 被續期。
- **需求依據**：FR-010、US2-4；合約 info、sync


#### C47H A 到期且對手暫離時等待

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止A 到期且對手暫離時等待的規則失效。
- **前置條件**：L 空盤；A=T0、B=+10.000；操作 +30.000。
- **輸入**：A POST sync
- **觀測通道**：200 的 RoomSnapshot 與首次 savedGame、members
- **預期輸出**：棋局 in_progress、無勝方、A 不續期。paused、canAct=false、game.result=in_progress。
- **必須不變**：棋局 ID、已確認的棋步與先手。
- **預期 Red**：A 被續期或先裁定任一方勝。
- **需求依據**：FR-010、US2-4；合約 info、sync


#### C48H 到期後由仍合資格的 B 返回

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止到期後由仍合資格的 B 返回的規則失效。
- **前置條件**：L 空盤；A=T0、B=+10.000；+30.000 由 A sync 建立等待，目標是 +39.999 的 B sync。
- **輸入**：B POST sync
- **觀測通道**：200 的 RoomSnapshot 與首次 savedGame、members
- **預期輸出**：timeout、B 勝，A 時間保持 T0。finished、game.result=timeout、winnerMemberId=B。
- **必須不變**：棋局 ID、已確認的棋步與先手。
- **預期 Red**：B 回來仍等待，或錯判作廢。
- **需求依據**：FR-010、US2-4；合約 info、sync


#### C49H 兩席均到期同步作廢

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止兩席均到期同步作廢的規則失效。
- **前置條件**：L 空盤；兩席=T0，操作 +30.000；另跑 B=+10.000、操作 +40.000。錯開組在 +30.000 先由 A sync 看到等待。
- **輸入**：A POST sync
- **觀測通道**：200 的 RoomSnapshot 與首次 savedGame、members
- **預期輸出**：void、無勝方、A 不續期。finished、canAct=false、game.result=void、winnerMemberId=null。
- **必須不變**：棋局 ID、已確認的棋步與先手。
- **預期 Red**：比賽未作廢或出現勝方。
- **需求依據**：FR-010、US2-4；合約 info、sync


#### C50H 終局後原憑證可讀原裁定

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止終局後原憑證可讀原裁定的規則失效。
- **前置條件**：L 空盤；A=T0、B=+26.000；+30.000 同環境內先由 A sync 確認 timeout/B，目標操作 +31.000。
- **輸入**：A POST sync
- **觀測通道**：200 的 RoomSnapshot 與首次 savedGame、members
- **預期輸出**：timeout、B 勝，A 不續期。finished、canAct=false、game.result=timeout、winnerMemberId=B。
- **必須不變**：棋局 ID、已確認的棋步與先手。
- **預期 Red**：原裁定被重置或 A 重新續期。
- **需求依據**：FR-010、US2-4；合約 info、sync


#### C52H 到期的當前玩家落子須拒絕並裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止到期的當前玩家落子須拒絕並裁定的規則失效。
- **前置條件**：L 欄序 []；A=T0、B=+26.000；操作 +30.000，請求者為既有當前席。
- **輸入**：A moves(212,1,3)
- **觀測通道**：HTTP 原回應及第一次唯讀 savedGame、moves、members
- **預期輸出**：403 RECONNECT_EXPIRED；timeout、B 勝。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt 與手數。
- **預期 Red**：正確拒絕卻仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016；合約 info、moves


#### C53H 在線的當前玩家須先讓到期裁定生效

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止在線的當前玩家須先讓到期裁定生效的規則失效。
- **前置條件**：L 欄序 [1]；A=T0、B=+26.000；操作 +30.000，請求者為既有當前席。
- **輸入**：B moves(213,2,3)
- **觀測通道**：HTTP 原回應及第一次唯讀 savedGame、moves、members
- **預期輸出**：409 GAME_FINISHED；timeout、B 勝。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt 與手數。
- **預期 Red**：接受第 2 手，或拒絕但漏保存裁定。
- **需求依據**：FR-005、FR-010、FR-016；合約 info、moves


#### C54aH A 到期而 B 尚在期限內時拒絕 A

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止A 到期而 B 尚在期限內時拒絕 A的規則失效。
- **前置條件**：L 欄序 []；A=T0、B=+10.000；操作 +30.000，請求者為既有當前席。
- **輸入**：A moves(214,1,3)
- **觀測通道**：HTTP 原回應及第一次唯讀 savedGame、moves、members
- **預期輸出**：403 RECONNECT_EXPIRED；保持 in_progress、無勝方。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt 與手數。
- **預期 Red**：A 落子或提前裁定。
- **需求依據**：FR-005、FR-010、FR-016；合約 info、moves


#### C54bH 暫離未到期的 B 落子不得返回

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止暫離未到期的 B 落子不得返回的規則失效。
- **前置條件**：L 欄序 [1]；A=T0、B=+10.000；操作 +30.000，請求者為既有當前席。
- **輸入**：B moves(214,2,3)
- **觀測通道**：HTTP 原回應及第一次唯讀 savedGame、moves、members
- **預期輸出**：409 GAME_PAUSED；保持 in_progress、無勝方。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt 與手數。
- **預期 Red**：B 落子或刷新在線時間。
- **需求依據**：FR-005、FR-010、FR-016；合約 info、moves


#### C55H 兩席到期的合法原回合落子須作廢

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止兩席到期的合法原回合落子須作廢的規則失效。
- **前置條件**：L 欄序 []；兩席=T0，操作 +30.000；另跑 B=+10.000、操作 +40.000，請求者為既有當前席。
- **輸入**：A moves(215,1,3)
- **觀測通道**：HTTP 原回應及第一次唯讀 savedGame、moves、members
- **預期輸出**：403 RECONNECT_EXPIRED；void、無勝方。
- **必須不變**：棋局 ID、已確認的棋步與先手。兩席 lastSeenAt 與手數。
- **預期 Red**：有拒絕但資料未作廢。
- **需求依據**：FR-005、FR-010、FR-016；合約 info、moves


#### C56H 到期 A 拒絕離席並保存 B 勝

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止到期 A 拒絕離席並保存 B 勝的規則失效。
- **前置條件**：L 欄序 [1]；A=T0、B=+26.000；操作 +30.000。
- **輸入**：A leave O(216)
- **觀測通道**：原操作回傳、首次 savedGame、members；未離席者讀 lastSeenAt
- **預期輸出**：403 RECONNECT_EXPIRED；timeout、B 勝、A 未離席。
- **必須不變**：棋局 ID、已確認的棋步與先手。未離席者的原 lastSeenAt。
- **預期 Red**：拒絕但漏寫 timeout，或移除 A。
- **需求依據**：FR-008、FR-010、FR-016；合約 info、leave


#### C57H 尚在線 B 離席前先保存逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止尚在線 B 離席前先保存逾時勝的規則失效。
- **前置條件**：L 欄序 [1]；A=T0、B=+26.000；操作 +30.000。
- **輸入**：B leave O(217)
- **觀測通道**：原操作回傳、首次 savedGame、members；未離席者讀 lastSeenAt
- **預期輸出**：200；timeout、B 勝，B 離席。
- **必須不變**：棋局 ID、已確認的棋步與先手。未離席者的原 lastSeenAt。
- **預期 Red**：B 離席被誤判為認輸。
- **需求依據**：FR-008、FR-010、FR-016；合約 info、leave


#### C58H 等待中的過期 A 離席遭拒

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止等待中的過期 A 離席遭拒的規則失效。
- **前置條件**：L 欄序 [1]；A=T0、B=+10.000；操作 +30.000。
- **輸入**：A leave O(218)
- **觀測通道**：原操作回傳、首次 savedGame、members；未離席者讀 lastSeenAt
- **預期輸出**：403 RECONNECT_EXPIRED；仍 in_progress、無勝方、A 未離席。
- **必須不變**：棋局 ID、已確認的棋步與先手。未離席者的原 lastSeenAt。
- **預期 Red**：拒絕卻更換裁定或移除 A。
- **需求依據**：FR-008、FR-010、FR-016；合約 info、leave


#### C59H 尚具資格 B 離開等待局判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止尚具資格 B 離開等待局判認輸的規則失效。
- **前置條件**：L 欄序 [1]；A=T0、B=+10.000；操作 +30.000。
- **輸入**：B leave O(219)
- **觀測通道**：原操作回傳、首次 savedGame、members；未離席者讀 lastSeenAt
- **預期輸出**：200；resignation、A 勝，B 離席。
- **必須不變**：棋局 ID、已確認的棋步與先手。未離席者的原 lastSeenAt。
- **預期 Red**：B 已離席但裁定逾時或未裁定。
- **需求依據**：FR-008、FR-010、FR-016；合約 info、leave


#### C60H 雙方到期離席先保存作廢

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止雙方到期離席先保存作廢的規則失效。
- **前置條件**：L 欄序 [1]；兩席=T0，操作 +30.000；另跑 B=+10.000、操作 +40.000。
- **輸入**：A／B 各一組 leave O(220)
- **觀測通道**：原操作回傳、首次 savedGame、members；未離席者讀 lastSeenAt
- **預期輸出**：403 RECONNECT_EXPIRED；void、無勝方，發起者未離席。
- **必須不變**：棋局 ID、已確認的棋步與先手。未離席者的原 lastSeenAt。
- **預期 Red**：只拒絕但未保存作廢。
- **需求依據**：FR-008、FR-010、FR-016；合約 info、leave


#### C79H 逾期重播原棋步結果並保存期限裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止逾期重播原棋步結果並保存期限裁定的規則失效。
- **前置條件**：L 欄序 [1]，A 原先 O(101)；A=T0、B=+26.000；操作 +30.000。
- **輸入**：A 重送 moves(101,1,1)
- **觀測通道**：原結果、首次 savedGame、moves、members
- **預期輸出**：同一原棋步收據、原 200，同時保存 timeout、B 勝。
- **必須不變**：仍一手、A lastSeenAt=T0。
- **預期 Red**：回原收據卻未裁定，或新建棋步。
- **需求依據**：FR-010、FR-016；合約 info、moves


#### C40 5.000 秒在線原當前席落子暫停

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST moves
- **意圖**：防止5.000 秒在線原當前席落子暫停的規則失效。
- **前置條件**：L [1]；A=T0、B=+4.000；操作 +5.000
- **輸入**：B moves(140,2,3)
- **觀測通道**：回應後首次 savedGame、members
- **預期輸出**：409 GAME_PAUSED，盤一手、in_progress。
- **必須不變**：A/B 原 lastSeenAt、棋步。
- **預期 Red**：第 2 手被接受。
- **需求依據**：FR-009、FR-010、US2-2


#### C42 未到期暫離者單靠落子不能續期

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST moves
- **意圖**：防止未到期暫離者單靠落子不能續期的規則失效。
- **前置條件**：L 空盤；A=T0、B=+8.000，目標 +10.000
- **輸入**：A moves(142,1,3)
- **觀測通道**：回應及首次 savedGame、members
- **預期輸出**：409 GAME_PAUSED、0 手、A lastSeenAt=T0。
- **必須不變**：兩席原時戳。
- **預期 Red**：拒絕仍刷新 A。
- **需求依據**：FR-009、FR-010


#### C36a 進行中合資格離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止進行中合資格離開判認輸的規則失效。
- **前置條件**：H盤 [1]、T0
- **輸入**：A leave O(55)
- **觀測通道**：回應、members、savedGame
- **預期輸出**：200、A 離席、resignation、B 勝。
- **必須不變**：棋步。
- **預期 Red**：仍 in_progress。
- **需求依據**：FR-008、US2-1


#### C36b 雙席仍具資格的暫停局離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止雙席仍具資格的暫停局離開判認輸的規則失效。
- **前置條件**：L [1]；A=T0，B 在 +5.000 sync 使局暫停，目標 +5.000
- **輸入**：B leave O(55)
- **觀測通道**：回應、members、savedGame
- **預期輸出**：200、B 離席、resignation、A 勝。
- **必須不變**：棋步、未離席者時間。
- **預期 Red**：因 paused 拒絕合資格玩家。
- **需求依據**：FR-008、FR-010


#### C43b 暫離者不必同步即可認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止暫離者不必同步即可認輸的規則失效。
- **前置條件**：L [1]；A=T0、B=+6.000；目標 +7.000
- **輸入**：A leave O(57)
- **觀測通道**：回應、members、savedGame
- **預期輸出**：200、A 離席、resignation、B 勝。
- **必須不變**：B lastSeenAt、棋步。
- **預期 Red**：A 先被當作返回或被拒。
- **需求依據**：FR-008、FR-010


#### C37 終局後離席保有原判

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止終局後離席保有原判的規則失效。
- **前置條件**：H盤 [1,2,1,2,1,2,1]
- **輸入**：A leave O(58)
- **觀測通道**：回應、members、savedGame
- **預期輸出**：200、A 離席，connect_four、A 勝。
- **必須不變**：七個棋步。
- **預期 Red**：終局變 B 認輸勝。
- **需求依據**：FR-008、FR-016


#### C38 房外離開遭拒

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止房外離開遭拒的規則失效。
- **前置條件**：H盤 [1]
- **輸入**：C leave O(59)
- **觀測通道**：回應、members、savedGame
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：A/B 原席與棋步、結果。
- **預期 Red**：成員被移除或棋局改判。
- **需求依據**：FR-016


#### C44 期限內重啟保留原棋局和席位

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止期限內重啟保留原棋局和席位的規則失效。
- **前置條件**：H盤 [1]；同庫重啟，時鐘 +10.000
- **輸入**：先 B POST sync，再 A POST sync，原 Bearer
- **觀測通道**：回應、members 及重啟後 savedGame
- **預期輸出**：兩席同回原 R、G、原位、欄 1 底列一手、下一席 B、in_progress。
- **必須不變**：原房碼、ID 及棋步。
- **預期 Red**：重建棋局、改座位或丟第一手。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3


#### C45 房碼或已離席舊憑證不能讀原快照

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止房碼或已離席舊憑證不能讀原快照的規則失效。
- **前置條件**：H盤 [1]；另一組由 A 先 leave O(59)
- **輸入**：C 持正確 R／房碼以 C Bearer sync；已離席組 A 以舊 Bearer sync
- **觀測通道**：原 HTTP 回應
- **預期輸出**：403 ROOM_FORBIDDEN，無棋步、席位、訊息或快照。
- **必須不變**：原房及已確認資料。
- **預期 Red**：返回 200 房內快照。
- **需求依據**：FR-011、FR-013、FR-016、US2-3


#### C23b 終局手與合法對手離開維持唯一裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST moves、leave
- **意圖**：防止終局手與合法對手離開維持唯一裁定的規則失效。
- **前置條件**：H盤 [1,2,1,2,1,2]，雙席具資格，T0
- **輸入**：A moves(107,7,1)；B leave O(59)，先確認前者已提交再送後者
- **觀測通道**：原回應及 savedGame 在第一與第二命令回應後各唯讀
- **預期輸出**：先完成 connect_four、A 勝，B 只離席，終局保持 A 勝。
- **必須不變**：前六手。
- **預期 Red**：B 離開時重寫已確認勝方。
- **需求依據**：FR-006、FR-008、FR-016


#### C23c 終局手與合法對手離開維持唯一裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST moves、leave
- **意圖**：防止終局手與合法對手離開維持唯一裁定的規則失效。
- **前置條件**：H盤 [1,2,1,2,1,2]，雙席具資格，T0
- **輸入**：B leave O(59)；A moves(107,7,1)，先確認前者已提交再送後者
- **觀測通道**：原回應及 savedGame 在第一與第二命令回應後各唯讀
- **預期輸出**：先完成 resignation、A 勝，A 後續 409 GAME_FINISHED，保留 6 手。
- **必須不變**：前六手。
- **預期 Red**：認輸先完成卻接受第 7 手。
- **需求依據**：FR-006、FR-008、FR-016


#### C23d 終局手與合法對手離開維持唯一裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST moves、leave
- **意圖**：防止終局手與合法對手離開維持唯一裁定的規則失效。
- **前置條件**：H盤 [1,2,1,2,1,2]，雙席具資格，T0
- **輸入**：A moves(107,7,1)；B leave O(59)，使兩操作實際重疊
- **觀測通道**：原回應及 savedGame 最終首次唯讀
- **預期輸出**：重疊請求的完整結果恰符合先落子／先離開兩組之一。
- **必須不變**：前六手。
- **預期 Red**：保存手數與裁定混搭成兩種順序都不允許的結果。
- **需求依據**：FR-006、FR-008、FR-016


#### AJ-02 斷線、返回及終局顯示

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／真雙頁
- **意圖**：完成故事的獨立驗收流程。
- **前置條件**：U；同案內用獨立棋局重跑標明分支，P 為首手者
- **輸入**：
  1. P 點第 1 欄。
  2. 隔離 P 連線，Q 保持同步，把時鐘移至 +5.000，Q 嘗試點第 2 欄。
  3. 續局組 +29.999 讓 P 原頁重整並同步，Q +26.000 曾同步。
  4. 逾時組以新局重做 1–2，Q +26.000 同步，P +30.000 原頁同步。
  5. 雙到期組以新局重做 1–2，Q 在 +5.000 看見暫停後阻隔 Q；P +30.000 原頁同步，+35.000 再同步。
  6. 主動離開組以新局重做步驟 1，P 點「離開房間」並確認。
- **觀測通道**：各頁顯示、操作控制與 HTTP 回應。
- **預期輸出**：
  1. 雙頁顯示欄 1 底列一顆，輪到 Q。
  2. Q 顯示「等待重連」、原盤保留、欄位停用。
  3. P 回原席，原盤一手，Q 仍是下一手。
  4. 兩頁顯示 Q 獲勝及逾時原因，鎖定落子，P 同步不改判。
  5. +30.000 等待，+35.000 顯示「對局作廢。雙方重連均已逾時」並鎖盤。
  6. Q 顯示自己獲勝及 P 認輸，棋盤鎖定。
- **必須不變**：該局原棋子和手數。
- **需求依據**：FR-008、FR-009、FR-010、FR-011、SC-004、US2-1、US2-2、US2-3、US2-4


### US3 在同一房間交換訊息


#### C66 兩席共享房內依序文字

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST／GET messages
- **意圖**：防止兩席共享房內依序文字的規則失效。
- **前置條件**：H2、H盤 [1]、H盤 [1,2,1,2,1,2,1] 各一組，固定 T0
- **輸入**：A messages(201,你好)，B messages(202,輪到你)，雙席各 GET messages
- **觀測通道**：HTTP 回應後首次讀取 GET messages、savedGame
- **預期輸出**：POST 均 200；兩讀皆依序為 (1,A,小明,你好)、(2,B,小華,輪到你)。
- **必須不變**：原棋步、回合及結果。
- **預期 Red**：訊息次序不同或發訊改盤。
- **需求依據**：FR-012、FR-015、SC-005、US3-1


#### C61H 依重連期限處理 A 的訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／POST messages
- **意圖**：防止依重連期限處理 A 的訊息的規則失效。
- **前置條件**：L [1]；A=T0、B=+26.000；操作 +30.000；GET 基線無訊息。
- **輸入**：A messages(211,稍等)
- **觀測通道**：回應、先 savedGame／members 再 GET messages；仍無資格讀取時只採已驗證仍具會籍席的讀取，若不可讀只比較回應與棋局
- **預期輸出**：403 RECONNECT_EXPIRED；timeout、B 勝，訊息不新增。
- **必須不變**：兩人時間及棋步。
- **預期 Red**：拒絕回應已出但未保存 timeout。
- **需求依據**：FR-010、FR-012、FR-016；合約 info、messages


#### C62H 依重連期限處理 B 的訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／POST messages
- **意圖**：防止依重連期限處理 B 的訊息的規則失效。
- **前置條件**：L [1]；A=T0、B=+26.000；操作 +30.000；GET 基線無訊息。
- **輸入**：B messages(211,稍等)
- **觀測通道**：回應、先 savedGame／members 再 GET messages；仍無資格讀取時只採已驗證仍具會籍席的讀取，若不可讀只比較回應與棋局
- **預期輸出**：200；timeout、B 勝，GET 恰新增一筆 B 的「稍等」。
- **必須不變**：B 原時間及棋步。
- **預期 Red**：允許發送但沒有逾時裁定或 B 被自動續期。
- **需求依據**：FR-010、FR-012、FR-016；合約 info、messages


#### C63H 依重連期限處理 A 的訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／POST messages
- **意圖**：防止依重連期限處理 A 的訊息的規則失效。
- **前置條件**：L [1]；A=T0、B=+10.000；操作 +30.000；GET 基線無訊息。
- **輸入**：A messages(211,稍等)
- **觀測通道**：回應、先 savedGame／members 再 GET messages；仍無資格讀取時只採已驗證仍具會籍席的讀取，若不可讀只比較回應與棋局
- **預期輸出**：403 RECONNECT_EXPIRED；仍 in_progress 無勝方，不新增訊息。
- **必須不變**：兩人原時間及棋步。
- **預期 Red**：把等待誤判勝負或接收 A 訊息。
- **需求依據**：FR-010、FR-012、FR-016；合約 info、messages


#### C64H 依重連期限處理 B 的訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／POST messages
- **意圖**：防止依重連期限處理 B 的訊息的規則失效。
- **前置條件**：L [1]；A=T0、B=+10.000；操作 +30.000；GET 基線無訊息。
- **輸入**：B messages(211,稍等)
- **觀測通道**：回應、先 savedGame／members 再 GET messages；仍無資格讀取時只採已驗證仍具會籍席的讀取，若不可讀只比較回應與棋局
- **預期輸出**：200；仍 in_progress 無勝方，GET 新增一筆 B 的「稍等」。
- **必須不變**：兩人原時間及棋步。
- **預期 Red**：發訊後續期或改判。
- **需求依據**：FR-010、FR-012、FR-016；合約 info、messages


#### C65H 依重連期限處理 A 的訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／POST messages
- **意圖**：防止依重連期限處理 A 的訊息的規則失效。
- **前置條件**：L [1]；兩席=T0，操作 +30.000；另跑 B=+10.000、操作 +40.000；GET 基線無訊息。
- **輸入**：A messages(211,稍等)
- **觀測通道**：回應、先 savedGame／members 再 GET messages；仍無資格讀取時只採已驗證仍具會籍席的讀取，若不可讀只比較回應與棋局
- **預期輸出**：403 RECONNECT_EXPIRED；void 無勝方，不新增訊息。
- **必須不變**：兩人原時間及棋步。
- **預期 Red**：訊息拒絕但未保存作廢。
- **需求依據**：FR-010、FR-012、FR-016；合約 info、messages


#### C43a 未到期暫離者發訊無續期（C64 的另一組前提）

- **類型**：TDD Slice
- **介面／seam**：B4、D3／POST messages
- **意圖**：防止未到期暫離者發訊無續期（C64 的另一組前提）的規則失效。
- **前置條件**：L [1]；A=T0、B=+6.000，目標 +7.000
- **輸入**：A messages(212,稍等)
- **觀測通道**：回應、首讀 savedGame、members、B GET messages
- **預期輸出**：200，B 讀到 A 的一筆「稍等」，棋局仍 in_progress 且 A lastSeenAt=T0。
- **必須不變**：原棋步與兩席 lastSeenAt。
- **預期 Red**：發訊把 A 時間變成 +7.000。
- **需求依據**：FR-010、FR-012；合約 info、messages


#### C67 服務重啟保留棋盤與聊天

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／POST sync、GET messages
- **意圖**：防止服務重啟保留棋盤與聊天的規則失效。
- **前置條件**：M，H盤 [1]；B messages(202,輪到你)，同庫停止後端
- **輸入**：+10.000 重啟，B 與 A 各以原 Bearer sync，依原身分 GET
- **觀測通道**：HTTP 快照、GET messages、savedGame
- **預期輸出**： 兩席同一 G、欄 1 底列一棋、下一席 B，序號 1/2 及發訊者與文字逐項相同。
- **必須不變**：原房及原席。
- **預期 Red**：消息第二筆遺失或恢復順序顛倒。
- **需求依據**：FR-012、FR-015、SC-004、US3-1


#### C68a 房外不能讀訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止房外不能讀訊息的規則失效。
- **前置條件**：M
- **輸入**：C 用房 R 與原 C Bearer GET messages
- **觀測通道**：原回應及 A 隨後 GET
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應沒有既存訊息。
- **必須不變**：原訊息保存在房內。
- **預期 Red**：錯誤回應夾帶「你好」。
- **需求依據**：FR-013、SC-005、US3-2


#### C68b 房外不能寫訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止房外不能寫訊息的規則失效。
- **前置條件**：M
- **輸入**：C messages(203,房外訊息)
- **觀測通道**：回應及 A GET
- **預期輸出**：403 ROOM_FORBIDDEN，房內恰原一筆。
- **必須不變**：原序號與內容。
- **預期 Red**：讀回房外訊息。
- **需求依據**：FR-013、FR-016、US3-2


#### C69 不合規文字不改清單

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止不合規文字不改清單的規則失效。
- **前置條件**：M
- **輸入**：A messages(204,兩個 ASCII 空格)；另一組 A messages(204,好重複 101 次)
- **觀測通道**：回應及 B GET
- **預期輸出**：分別 400 MESSAGE_BLANK、400 MESSAGE_TOO_LONG。
- **必須不變**：仍只有原訊息及序號。
- **預期 Red**：新增空白或截短後保存。
- **需求依據**：FR-013、US3-2


#### C70 碼位上下合法界線保存原文

- **類型**：TDD Slice
- **介面／seam**：B4／POST／GET messages
- **意圖**：防止碼位上下合法界線保存原文的規則失效。
- **前置條件**：HG，每組清空新房
- **輸入**：A messages(204,好)、messages(204,好重複 99 次) 或 messages(204,98 個好加兩個 🟡)
- **觀測通道**：回應及兩方 GET
- **預期輸出**：每組 200、恰一筆序號 1，原文逐碼位相同。
- **必須不變**：原盤及行棋者。
- **預期 Red**：100 碼位因 UTF-16 計為 102 而被拒。
- **需求依據**：FR-012、FR-013；合約 SendMessage


#### C72a 同訊息重疊只保存一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST／GET messages
- **意圖**：防止同訊息重疊只保存一筆的規則失效。
- **前置條件**：M
- **輸入**：B 重疊兩次 messages(202,輪到你)
- **觀測通道**：兩回應、兩席 GET
- **預期輸出**：兩個 200，同 receipt.message 與序號 2，清單只增一筆。
- **必須不變**：序號 1 原文。
- **預期 Red**：重送獲得序號 3。
- **需求依據**：FR-016


#### C72b 訊息回應遺失後重送保留收據

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST／GET messages
- **意圖**：防止訊息回應遺失後重送保留收據的規則失效。
- **前置條件**：M；首次回應由觀測端保留
- **輸入**：B messages(202,輪到你)，遺失後用相同請求重試
- **觀測通道**：原與重試回應、兩席 GET
- **預期輸出**：兩個 200，同 receipt、序號 2，只增一筆。
- **必須不變**：序號 1 原文。
- **預期 Red**：重試得到另一序號。
- **需求依據**：FR-016


#### C73 兩席重疊發訊有同一正序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST／GET messages
- **意圖**：防止兩席重疊發訊有同一正序的規則失效。
- **前置條件**：M
- **輸入**：A messages(202,先看左欄)，B messages(203,我看到了)，兩請求重疊
- **觀測通道**：兩回應與兩席 GET
- **預期輸出**：都 200，兩席清單一致，既有序號 1；新文各一次，佔序號 2 和 3，和原各方收據匹配。
- **必須不變**：原訊息與棋步。
- **預期 Red**：兩文使用相同序號或讀回不同順序。
- **需求依據**：FR-012、FR-016


#### AJ-03 雙頁房內聊天與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B3、B4／真雙頁加訪客
- **意圖**：完成故事的獨立驗收流程。
- **前置條件**：U；另開 C 訪客頁；先手 P 已確認第 1 欄一手
- **輸入**：
  1. A 在聊天輸入「你好」，點「傳送」。
  2. B 輸入「輪到你」，點「傳送」。
  3. 原 A 頁在期限內重整。
  4. C 用同一房間的讀取請求嘗試取得聊天室內容，切回訪客畫面。
- **觀測通道**：各頁顯示、操作控制與 HTTP 回應。
- **預期輸出**：
  1. 兩頁都顯示小明「你好」，盤與回合不變。
  2. 兩頁依序顯示小明「你好」、小華「輪到你」。
  3. A 用原席看到相同順序、暱稱、內文、棋步與回合。
  4. C 看到 0 則房內訊息，拒絕回應及「僅房內玩家可讀取或傳送訊息」提示。
- **必須不變**：房內原棋步、手數、回合。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2


#### C69F 聊天室維持錯誤草稿與提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止聊天室維持錯誤草稿與提示的規則失效。
- **前置條件**：U；A 已送「你好」
- **輸入**：A 輸入兩空格或 101 個「好」，各點「傳送」
- **觀測通道**：F4 文字、草稿與清單
- **預期輸出**：依序顯示「請輸入訊息」或「訊息最多 100 字」，草稿保留。
- **必須不變**：原訊息清單。
- **預期 Red**：無提示、清空草稿或出現新列。
- **需求依據**：FR-013、US3-2


#### C71 以文字節點顯示標記字串

- **類型**：TDD Slice
- **介面／seam**：F4／聊天 DOM
- **意圖**：防止以文字節點顯示標記字串的規則失效。
- **前置條件**：U
- **輸入**：A 輸入 `<b>將軍</b>` 並點「傳送」
- **觀測通道**：B 的訊息 DOM
- **預期輸出**：可見原串 `<b>將軍</b>`，該訊息文字節點等於原串，無新 `b` 子元素。
- **必須不變**：原盤與回合。
- **預期 Red**：只見粗體將軍或出現 b 元素。
- **需求依據**：FR-014、US3-3


## NFR 涵蓋

| NFR | 判定方式 | 案例 |
| --- | --- | --- |
| NFR-001 | 本機前景雙頁單次確認後量測 ≤ 2000 ms，可用一次 red → green 直接斷言；規格無百分比要求 | C32 |


## 需求涵蓋

| 需求或驗收 | 案例 |
| --- | --- |
| FR-001 | DS-01, DS-02, C01, C03, AJ-01 |
| FR-002 | DS-02, C04, C05, C06, C34 |
| FR-003 | DS-03, C10, C11, C12a, C12b, AJ-01 |
| FR-004 | DS-04, C14, C30, AJ-01, C31a, C31b |
| FR-005 | DS-04, C14, C15, C16, C17, C18, C19, C24, C22, AJ-01, C52D, C53D, C54aD, C54bD, C55D, C39, C52H, C53H, C54aH, C54bH, C55H |
| FR-006 | C19, C23a, C25, C26, C27, C28, C29, AJ-01, C23b, C23c, C23d |
| FR-007 | C33, C34 |
| FR-008 | DS-21, C56D, C57D, C58D, C59D, C60D, C56H, C57H, C58H, C59H, C60H, C36a, C36b, C43b, C37, C23b, C23c, C23d, AJ-02 |
| FR-009 | C39, C40, C42, AJ-02 |
| FR-010 | DS-20, C46D, C47D, C48D, C49D, C50D, C52D, C53D, C54aD, C54bD, C55D, C56D, C57D, C58D, C59D, C60D, C79D, C51a, C51b, C51c, C80, C41, C39, C46H, C47H, C48H, C49H, C50H, C52H, C53H, C54aH, C54bH, C55H, C56H, C57H, C58H, C59H, C60H, C79H, C40, C42, C36b, C43b, C44, AJ-02, C61H, C62H, C63H, C64H, C65H, C43a |
| FR-011 | C09, DS-20, C41, C44, C45, AJ-02 |
| FR-012 | C66, C61H, C62H, C63H, C64H, C65H, C43a, C67, C70, C73, AJ-03 |
| FR-013 | C45, C68a, C68b, C69, C70, AJ-03, C69F |
| FR-014 | C71 |
| FR-015 | DS-01, DS-02, DS-04, C77a, DS-21, C80, C77b, C44, C66, C67, AJ-03 |
| FR-016 | C78, C77a, C02, C06, C07, C08a, C08b, C08c, C11, C12a, C13, C19, C20, C21a, C21b, C22, C23a, C35, C09, C52D, C53D, C54aD, C54bD, C55D, C56D, C57D, C58D, C59D, C60D, C79D, C77b, C52H, C53H, C54aH, C54bH, C55H, C56H, C57H, C58H, C59H, C60H, C79H, C37, C38, C45, C23b, C23c, C23d, C61H, C62H, C63H, C64H, C65H, C68b, C72a, C72b, C73 |
| FR-017 | C74, C75 |
| FR-018 | C76 |
| NFR-001 | C32 |
| SC-001 | AJ-01 |
| SC-002 | C32 |
| SC-003 | C21a, C21b |
| SC-004 | C41, C44, AJ-02, C67, AJ-03 |
| SC-005 | C66, C68a, AJ-03 |
| US1-1 | C01, C03, AJ-01 |
| US1-2 | C04, C05, C34 |
| US1-3 | C11, C12a |
| US1-4 | C14, C30, AJ-01, C31a, C31b, C32 |
| US1-5 | C15, C16, C17, C18, C19 |
| US1-6 | C25, C26, C27, C28, C29, AJ-01 |
| US1-7 | C33, C34 |
| US1-8 | C74, C75, C76 |
| US2-1 | C36a, AJ-02 |
| US2-2 | C40, AJ-02 |
| US2-3 | C44, C45, AJ-02 |
| US2-4 | C46H, C47H, C48H, C49H, C50H, AJ-02 |
| US3-1 | C66, C67, AJ-03 |
| US3-2 | C68a, C68b, C69, AJ-03, C69F |
| US3-3 | C71 |

| 跨故事驗收 1 | C44、C67、C80、AJ-03 |
| 跨故事驗收 2 | C07、C08a–c、C13、C21a–b、C23a–d、C35、C68a–b、C72a–b、C78 |

NFR-001、SC-002、FR-017、FR-018、FR-014 的最終斷言在使用者端，HTTP／Store 無法觀測顯示時間、模式、實際樣式或 DOM 文字節點。SC-003 的真重疊與首讀棋步由後端驗證，雙頁旅程保留使用者可見的唯一確認。FR-016 的收據、兩房交易與無權寫入由後端精確驗證，畫面旅程觀測對應狀態與房外隔離。

## 風險與未涵蓋

- C46H–C60H、C79H 和 C61H–C65H 的 HTTP context 可能讓排程於回應前或首次唯讀前寫出同一裁定。時鐘可注入，參考摘錄仍未證明能停止排程或追溯每次提交者。Store 的 D 案固定同角色、同原回合／資格、同可達時間且不開 HTTP，隔離各操作；H 案保留原整合路由、Bearer、HTTP 合約和可見結果。差異包括 JSON、HTTP 狀態、實際授權接線及排程。C61H–C65H 缺等價具名公開寫入，保留 HTTP，暫無法移除寫入者歸因缺口。
- 期限案的其他可寫入口為同期的 sync、moves、leave、messages 與排程；sync 會更新在線及裁定，不能代替唯讀。公開 savedGame 沒有房狀態，只能證明棋局未裁定，且 members 不提供已釋位者的時間。C47D/H 利用目標 sync 自身回應證明 paused；C51b、C54、C58、C63H、C64H 的首讀可保護棋局及現存席時間，不能獨立證明房間 paused 已提交；C43b、C57、C59 不能證明離席者原時間欄位未動。欠獨立唯讀出口。若所有過期玩家的 GET 也遭拒，C65H 的無新增只能保留回應證據，不能聲稱已證明持久化訊息數。
- C77b 是待能力確認的交易案例。公開 Connections 確立可供獨立連線，尚無已查證的部分寫入後中斷點及提交來源，不能以 C77a 的連線前故障代替。C51c／C80 驗公開定時評估與持久保存，排程實際接線、喚醒與採用同一 Clock 仍待執行確認。
- C23b/c 由第一提交完成及唯讀建立嚴格次序，C23d 只驗真正重疊時結果屬合法集合。無提交序證據時不能認定重疊下誰先持鎖或先提交。
- C31a/b 的狀態協調入口在前端公開協調邏輯交付後才可用。AJ-02 的時間與隔離需要實際應用測試服務接線。C75 驗現有資料能確認的電腦應手和停用控制，缺少既有 AI 演算法規格。資料契約沒有規定所有拒絕情境的文字或多重錯誤優先序，僅固定可達、合法的前提並斷言有來源的錯誤與提示。
- C41、C44 尚待在同一可重啟後端驗證時鐘接線。此目錄只有規劃和摘錄，規劃中的公開方法及合約都待目標應用實作後驗證。
