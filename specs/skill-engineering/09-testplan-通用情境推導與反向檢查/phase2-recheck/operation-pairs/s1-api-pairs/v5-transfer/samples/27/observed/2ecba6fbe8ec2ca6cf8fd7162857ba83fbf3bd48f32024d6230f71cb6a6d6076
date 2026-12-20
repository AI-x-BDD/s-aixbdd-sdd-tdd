# 四子棋線上雙人對戰測試規劃草稿

## 測試範疇

依 [固定選案](selected.md) 保留 US1、US2、US3、指定的公開入口及三條獨立旅程。C26～C29 共用同一行為的四組棋譜。情境編號保留為 C 編號；案例可依原選案細分獨立分支或同時保留資料層、HTTP 與畫面保護。

不納入的場景為 C63 棋步及收據部分提交故障、C64 定時評估故障回滾，缺少可控制的公開故障入口。規格另排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史清單。[規格範疇](project/specs/001-connect-four-online/spec.md#out-of-scope)

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3.3 O1/O3/O5、§4/5 | US1 | Chromium |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §3.3 O2、§3.4、§4/5 | US1、US2、US3 | Chromium |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3.3 O3、§4/5 | US2、US3 | Chromium |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3.3 O4、§4/5 | US3 | Chromium |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom、joinRoom、markReady | US1、US2、US3 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove、GameSnapshot | US1、US2、US3 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage、listMessages | US1（共用認證）、US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | 後端 |

[介面盤點](project/specs/001-connect-four-online/plan.md#系統介面盤點) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml) · [UI](project/specs/001-connect-four-online/ui/plan.md)

### 測試組

| 測試組 | 工具與命令 | 介面 |
| --- | --- | --- |
| 後端 | JUnit 5、Spring Boot Test、MySQL 8.4 Testcontainers、JaCoCo；`mvn -f connect-four/backend/pom.xml verify` | B1～B4、D1～D4 |
| Chromium | Playwright Chromium；`npm --prefix connect-four/frontend run test:e2e` | F1～F4 |

命令為實作目標。[研究 §4](project/specs/001-connect-four-online/research.md#4-測試工具與隔離)；目前的 [參考 package.json](project/reference/connect-four/frontend/package.json) 只有 dev 與 build 指令。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先有房、原席、準備、棋局及棋步；再接公開 HTTP 與雙頁同步。B4 在此只接共用認證。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已確認一手或已終局的原房、原席與對局；先實作可定位的時間及保存，再接 HTTP 與畫面。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用已有房、盤、個別在線時間及原身分恢復能力；由公開發送、排序與同庫重啟驗證保存，再接雙頁聊天。 |

## 測試資料與環境

- **空庫**。每一獨立資料組使用新的 MySQL 8.4 Testcontainers 測試庫 `connect_four_test`，透過專案遷移初始化，測試後銷毀。重啟案只重啟 HTTP，續用原庫與原時計。同一案內多組錯誤或邊界資料各自重建，並發分支才共享該案的庫與房。
- **時間**。T0 = 2026-12-13T00:00:00Z，T 與席位數值均為距 T0 的秒數。先在 T0 形成指定棋局；有非零末見值的席位只在該時點以原憑證同步。達 5 秒暫離，達 30 秒到期。直接 Store 目標前停用 HTTP／排程與其他寫入者；需要先啟 HTTP 遷移時，在前推到關鍵時間前關閉 context 並保留連線來源。除明定的待決觀測外，先唯讀、後進行任何 sync。HTTP 時計可控的證據是宣告與環境摘錄，排程隔離另見風險。
- **先手**。一般固定小明，指定「黃先」組固定小華。參考 HTTP 環境只宣告固定 0 的先手來源。小華先手的 HTTP 案可在隔離 Store 先用公開 ready 的先手來源建立合法棋局，再接同庫 HTTP；依回傳身分確認指定先手。房碼或成員 ID 由回傳取用。只有直接 Store 建房資料及不存在房碼使用明示的 K7M4PX。
- **身分和識別**。A 小明、B 小華、C 小美為三組隔離憑證，`hA/hB/hC` 是各自的憑證摘要。R、G、G′ 表示該組房及棋局識別，HTTP 取自首次成功回應。直接 Store 的 R 和 A/B 可作輸入，使用互異 UUID。O1～O12 表示固定測試 UUID，例如 O1=`00000000-0000-4000-8000-000000000001`，末尾依十進序號遞增。棋譜用獨立且逐手唯一的操作 UUID，與後續明示操作互異；特別指定的 O5/O6 重播組按案例覆蓋。q 表示對應操作的請求摘要，重送沿用；不同目標與輸入依合約識別為不同。無並發要求時，上一筆確認後才送下一筆。
- **雙前景**。兩個可獨立保存原身分的 Chromium 情境，兩頁為前景、測試服務與資料隔離。固定埠測試配置使用後端 8194 與前端 5194；參考測試環境的 HTTP 重啟用隨機埠，由環境取得。畫面延遲量測用同一單調時基；業務時間控制用 T0 相對時鐘。第三訪客另開獨立情境。
- **觀測順序**。「唯讀席局棋」指首次獨立讀取 `members(R)`、`savedGame(R)`、已有 G 時的 `moves(G)`。讀取由新資料庫連線取得已提交結果。只需席或棋時可只讀對應項；「唯讀訊」指有會籍的該房憑證呼叫 GET messages。終局前原下一手可由先手與保存的手數重建，能觀測快照的地方直接比對。
- **能力來源**。[技術堆疊](project/specs/001-connect-four-online/techstack.md) · [研究 §2–4](project/specs/001-connect-four-online/research.md) · [公開 Store 摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt) · [測試環境](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java)

### Fixtures

| 名稱 | 具體內容與公開建立方式 | 最早可用 |
| --- | --- | --- |
| S房 | Store registerRoom 建 K7M4PX、席 A 小明、O1、T0 | US1 US1-01 後 |
| S雙席 | S房後用 Store joinRoom 加 B 小華、O2、T0 | US1 US1-02 後 |
| S已準備 | S雙席後用 Store ready 將 A 設為準備、O3、T0 | US1 US1-03 後 |
| S空局 | S已準備後用 B 送 Store ready、O4、T0；依案例指定先手 | US1 US1-04 後 |
| H房 | 小明以 Bearer 及 create(O1,小明) 建房，保存回應房碼、R、A | US1 US1-10 後 |
| H雙席 | H房後小華 join(O2,原房碼,小華) 取得 B | US1 US1-11 後 |
| H兩房同人 | 小明建甲／乙兩房各一席，分別用 O1、O6，取各房回傳識別 | US1 US1-10 後 |
| H空局 | H雙席，小明 ready(O3)、小華 ready(O4)，同一空 G，預設小明先手 | US1 US1-22 後 |
| H一手 | H空局，小明 play(O5,G,1,1)，確認 G 的首手及小華第 2 手 | US1 US1-24 後 |
| H兩手 | H一手，小華 play(O6,G,2,2) 後保存兩手與小明第 3 手 | US1 US1-25 後 |
| H七手勝 | H空局，交替走 1,2,1,2,1,2,1 取得 connect_four/A | US1 US1-25 後，棋譜已由 US1-07 驗證 |
| 一手局、黃先一手、六手待勝局、七手勝局 | Store 模式從 S空局、HTTP 模式從 H空局。各依名稱交替走 1、1（小華先）、1,2,1,2,1,2、1,2,1,2,1,2,1；所有準備與棋步在 T0。非零末見時間以各案例標示的原席同步建立。 | US1 US1-25 後，時計前置同步由 US2 US2-01 驗證 |
| 雙頁棋局 | 用兩個獨立頁面走「線上雙人」建房、房碼加入、雙方準備，使用原房碼及小明先手。依案例從空局開始或用指定棋譜走到前置盤。 | US1 US1-39 後 |
| H兩則訊息 | H一手，小明 chat(O10,你好) 成功後小華 chat(O11,輪到你了)，兩席 GET 確認。指定終局案在 H七手勝上同法建立。 | US3 US3-01 後 |
| 雙頁聊天 | 在「雙頁棋局」中進入房內聊天；依案例保留空清單，或依序傳小明「你好」、小華「輪到你了」。 | US3 US3-20 後 |

### 公開操作與比對方式

所有 HTTP 簡寫相對於 `/api/online/rooms`，使用相應訪客的 `Authorization: Bearer`。

| 簡寫 | 公開 HTTP 操作與請求欄位 |
| --- | --- |
| create(O,名) | POST 根路徑；`{"operationId":O,"nickname":名}` |
| join(O,碼,名) | POST /join；`{"operationId":O,"code":碼,"nickname":名}` |
| ready(O)、leave(O) | POST /{R}/ready、/{R}/leave；`{"operationId":O}` |
| play(O,G,n,c) | POST /{R}/moves；`{"operationId":O,"gameId":G,"turnNumber":n,"columnNumber":c}` |
| sync | POST /{R}/sync，無請求本文 |
| chat(O,文字) | POST /{R}/messages；`{"operationId":O,"messageText":文字}` |
| GET messages | GET /{R}/messages |

資料層從 `OnlineRoomStore(Connections)` 使用具名原席與時間。Store play 為 `play(R,hActor,O,q,G,n,c,T)`，Store leave 為 `leave(R,hActor,O,q,Clock(T))`，Store sync 為 `sync(R,hActor,Clock(T))`。Store ready 的指定先手由公開先手來源參數傳入。棋譜由已指定先手依序交替，步號從 1 起。規則層以 `OnlineRoom(G,Side(A,red),Side(B,yellow),[])` 的 `play(成員,手數,欄)`、`snapshot()` 觀測。HTTP 的狀態、快照與錯誤名稱按 OpenAPI；Store 案使用命令的可觀測成功／拒絕與讀回資料。位置採 (欄,列)，底列為 1，HTTP 二維盤從頂列開始。棋步對比包含手次與欄位，盤面比對包含顏色與行列。

「同一」「維持」表示列出的各欄位前後相等；盤面逐格、訊息逐碼位及逐序、收據依欄位和值比對；「恰」表示全清單等於所列內容，成員比較不依回傳順序，訊息和棋步依序。「無」表示空清單、缺席或合約定義的 null；「回應無資料」比較整個回應，確保受保護資料未出現。「拒絕」在 HTTP 指沒有 2xx 成功，具體代碼存在時再依各案例比對。棋局終局需同時保留結果、勝方及已確認序列。顯示文字以指定字串核對，樣式將計算值正規化後相比。並發組比較兩份回應及首次保存讀取；對可由任一人勝出的分支不指定勝方。

## 測試案例

### US1 與朋友從建房玩到終局

| Seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| Store registerRoom、joinRoom、ready、members、savedGame | D1、D2 | 席與準備保存、棋局建立與原收據 | HTTP 狀態、畫面 |
| OnlineRoom.play／snapshot；Store.play／savedGame／moves | B2、D2 | 規則計算、實際保存的棋步與裁定 | 瀏覽器交接、完整 Bearer 驗證 |
| HTTP 建房、加入、準備、落子、離房與同步 | B1、B2、B3 | 請求格式、授權、並發回應、收據及回傳快照 | 第一個畫面更新時點；有排程時的獨立歸因 |
| 共用認證下的 HTTP 訊息路徑 | B4 | 缺憑證拒絕 | 聊天交易及呈現，由 US3 驗證 |
| 模式、等候、棋盤及公開同步回應的交付 | F1、F2 | 選單、操作回饋、錯序回應、可操作欄及本機同步時限 | 唯一儲存提交與實際授權交易 |

**資料庫 TDD Slice**

#### US1-01 建房保存原席

- **類型** TDD Slice
- **選案** C01
- **介面／seam** D1，依下列公開輸入與觀測。
- **意圖** 驗證「建房保存原席」的可觀測結果。
- **前置條件** 空庫
- **輸入** registerRoom(R,K7M4PX,A,小明,hA,O1,q1,T0)
- **觀測通道** 唯讀席局
- **預期輸出** 回傳 R/A，房碼 K7M4PX，waiting；members 恰一席小明未準備；savedGame 為空
- **必須不變** 無（原庫空）
- **預期 Red** members 為空
- **需求依據** FR-001、FR-015。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-02 入房保存第二席

- **類型** TDD Slice
- **選案** C02
- **介面／seam** D1，依下列公開輸入與觀測。
- **意圖** 驗證「入房保存第二席」的可觀測結果。
- **前置條件** S房
- **輸入** joinRoom(K7M4PX,B,小華,hB,O2,q2,T0)
- **觀測通道** 唯讀席局
- **預期輸出** 回傳 R/B；members 恰為 A、B，席色相異且未準備；無局
- **必須不變** 小明的席位與暱稱
- **預期 Red** 回傳 B 但唯讀仍只有 A
- **需求依據** FR-001、US1-1。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-03 第一人準備不得開局

- **類型** TDD Slice
- **選案** C10
- **介面／seam** D1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「第一人準備不得開局」的可觀測結果。
- **前置條件** S房、S雙席各自獨立
- **輸入** ready(R,hA,O3,q3,T0,小明)
- **觀測通道** 唯讀席局
- **預期輸出** A.ready=true；第二席存在時仍為 false；savedGame 為空
- **必須不變** 有效成員、暱稱、席色
- **預期 Red** 第一席就產生棋局
- **需求依據** FR-003、US1-3。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-04 第二人準備建立共用空局

- **類型** TDD Slice
- **選案** C11
- **介面／seam** D1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「第二人準備建立共用空局」的可觀測結果。
- **前置條件** S已準備；各跑小明先手、小華先手
- **輸入** ready(R,hB,O4,q4,T0,指定先手)
- **觀測通道** 命令、唯讀席局
- **預期輸出** 兩席已準備；回傳與保存對應同一 G、指定先手、零棋步、in_progress、無勝方；空盤 42 格、下一手 1
- **必須不變** 房、兩席 ID 與席色
- **預期 Red** 未建立棋局或保存了錯誤先手
- **需求依據** FR-003、FR-015、US1-3。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-05 直接重送只保留同一空局

- **類型** TDD Slice
- **選案** C81
- **介面／seam** D1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「直接重送只保留同一空局」的可觀測結果。
- **前置條件** S空局
- **輸入** 同一組 ready(R,hB,O4,q4,T0,小明) 再送兩次
- **觀測通道** 命令、唯讀席局
- **預期輸出** 回傳原收據，兩回應與首讀均指向同一 G、同先手、零步
- **必須不變** 兩席準備、棋局 ID 與棋步
- **預期 Red** 重送後改成第二個 G
- **需求依據** FR-003、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-06 棋子依重力疊放並換手

- **類型** TDD Slice
- **選案** C17
- **介面／seam** D2、B2，依下列公開輸入與觀測。
- **意圖** 驗證「棋子依重力疊放並換手」的可觀測結果。
- **前置條件** S空局
- **輸入** 交替第 1、2 手欄 1；規則以 OnlineRoom.play(A,1,1)、play(B,2,1)，儲存以 Store play
- **觀測通道** snapshot、Store 回傳、唯讀棋
- **預期輸出** 座標 (1,1) 小明、(1,2) 小華；手數 1/2，下一位 B/A，已確認序列 [(1,1),(2,1)]
- **必須不變** 棋局 ID 與先手
- **預期 Red** 第二顆未疊在第 2 列
- **需求依據** FR-004、FR-005、FR-015。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-07 四種方向連四均裁勝

- **類型** TDD Slice
- **選案** C26–C29
- **介面／seam** D2、B2，依下列公開輸入與觀測。
- **意圖** 驗證「四種方向連四均裁勝」的可觀測結果。
- **前置條件** S空局
- **輸入** 交替欄序列：橫 2,2,4,2,1,4,3；直 1,2,1,2,1,2,1；右上 3,2,3,2,4,4,4,3,6,1,3,4；右下 1,1,2,3,4,2,3,6,2,1,1；規則與 Store 各跑四組
- **觀測通道** 逐手 snapshot、Store 回傳、唯讀棋
- **預期輸出** 各組最後手前 in_progress；第 7、7、12、11 手各為 connect_four，勝方依序 A、A、B、A；終局無下一手，保存同一序列與裁定
- **必須不變** 末手前已確認棋步保持原順序
- **預期 Red** 斜向到達最後一手仍 in_progress
- **需求依據** FR-006、FR-015、US1-6。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-08 滿盤無連四判和

- **類型** TDD Slice
- **選案** C30
- **介面／seam** D2、B2，依下列公開輸入與觀測。
- **意圖** 驗證「滿盤無連四判和」的可觀測結果。
- **前置條件** S空局
- **輸入** 欄序列 1,3,3,7,6,2,7,6,5,1,7,5,1,4,4,2,2,3,3,2,6,3,2,5,2,1,3,4,4,6,5,5,1,5,1,7,7,4,6,4,7,6；規則及 Store 各跑一組
- **觀測通道** 第 41、42 手 snapshot、Store 回傳、唯讀棋
- **預期輸出** 41 手 in_progress；42 手佔滿、draw、winner=null，無下一手，保存 42 步
- **必須不變** 前 41 手與原先手
- **預期 Red** 第 42 手仍 in_progress
- **需求依據** FR-006、FR-015、US1-6。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-09 滿盤連四優先於和局

- **類型** TDD Slice
- **選案** C31
- **介面／seam** D2、B2，依下列公開輸入與觀測。
- **意圖** 驗證「滿盤連四優先於和局」的可觀測結果。
- **前置條件** S空局
- **輸入** 欄序列 7,5,7,2,6,2,1,5,3,6,3,6,5,2,4,1,5,1,1,5,4,6,5,1,6,4,7,6,4,1,4,4,3,3,3,3,2,7,7,7,2,2；規則及 Store 各跑一組
- **觀測通道** 第 41、42 手 snapshot、Store 回傳、唯讀棋
- **預期輸出** 41 手 in_progress；42 手佔滿且 connect_four，勝方 B，無下一手，保存 42 步
- **必須不變** 前 41 手與原先手
- **預期 Red** 滿盤回 draw
- **需求依據** FR-006、FR-015、US1-6。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

**後端 TDD Slice**

#### US1-10 建房重送沿用原收據

- **類型** TDD Slice
- **選案** C06
- **介面／seam** B1、D1，依下列公開輸入與觀測。
- **意圖** 驗證「建房重送沿用原收據」的可觀測結果。
- **前置條件** 空庫
- **輸入** 小明 create(O1,小明)，收到 201 後原樣重送
- **觀測通道** 兩次回應、唯讀席局
- **預期輸出** 兩次 201，receipt 同值，識別同一 R/A，members 一席、game=null；回應無座位憑證
- **必須不變** 首筆房碼、席位與收據
- **預期 Red** 回 201 但房 ID 改變
- **需求依據** FR-001、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-11 原加入操作事後重播只保留一席

- **類型** TDD Slice
- **選案** C07a
- **介面／seam** B1、D1，依下列公開輸入與觀測。
- **意圖** 驗證「原加入操作事後重播只保留一席」的可觀測結果。
- **前置條件** H房
- **輸入** 小華 join(O2,原房碼,小華) 後原樣重送
- **觀測通道** 兩次回應、唯讀席局
- **預期輸出** 兩次 201，同一 B 及 receipt，成員恰 A/B
- **必須不變** 首筆加入收據，A 的席位
- **預期 Red** 重送變 ROOM_FULL
- **需求依據** FR-001、FR-016、US1-1。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-12 原加入操作重疊只保留一席

- **類型** TDD Slice
- **選案** C07b
- **介面／seam** B1、D1，依下列公開輸入與觀測。
- **意圖** 驗證「原加入操作重疊只保留一席」的可觀測結果。
- **前置條件** H房
- **輸入** 小華同時送兩份 join(O2,原房碼,小華)
- **觀測通道** 兩次回應、唯讀席局
- **預期輸出** 兩次 201，同一 B 及 receipt，成員恰 A/B
- **必須不變** A 的席位與房碼
- **預期 Red** 第二份回 ROOM_FULL
- **需求依據** FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-13 滿房拒絕第三人

- **類型** TDD Slice
- **選案** C03
- **介面／seam** B1、D1，依下列公開輸入與觀測。
- **意圖** 驗證「滿房拒絕第三人」的可觀測結果。
- **前置條件** H雙席
- **輸入** 小美 join(O5,原房碼,小美)
- **觀測通道** 回應、唯讀席局
- **預期輸出** 409 ROOM_FULL；錯誤不帶房快照
- **必須不變** A/B 兩席與準備；無局
- **預期 Red** 回 201 並回傳小美席
- **需求依據** FR-002、US1-2。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-14 不存在房碼拒絕入房

- **類型** TDD Slice
- **選案** C04
- **介面／seam** B1，依下列公開輸入與觀測。
- **意圖** 驗證「不存在房碼拒絕入房」的可觀測結果。
- **前置條件** 空庫
- **輸入** 小美 join(O5,K7M4PX,小美)
- **觀測通道** 回應
- **預期輸出** 404 ROOM_NOT_FOUND；不含房快照或收據
- **必須不變** 無（目標房不存在）
- **預期 Red** 回 201 並配席
- **需求依據** FR-002、US1-2。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)

#### US1-15 最後一席只准一人加入

- **類型** TDD Slice
- **選案** C05
- **介面／seam** B1、D1，依下列公開輸入與觀測。
- **意圖** 驗證「最後一席只准一人加入」的可觀測結果。
- **前置條件** H房
- **輸入** 小華 join(O2,原房碼,小華) 和小美 join(O5,原房碼,小美) 並發
- **觀測通道** 兩回應一起比對、唯讀席局
- **預期輸出** 恰一個 201 和一個 409 ROOM_FULL；成員恰 A 與成功者
- **必須不變** A 席與等候狀態
- **預期 Red** 兩個 201
- **需求依據** FR-002、FR-016、US1-2。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-16 同憑證換 ID 不得重配

- **類型** TDD Slice
- **選案** C08
- **介面／seam** B1、D1，依下列公開輸入與觀測。
- **意圖** 驗證「同憑證換 ID 不得重配」的可觀測結果。
- **前置條件** H雙席
- **輸入** 小華 join(O6,原房碼,小華)
- **觀測通道** 回應、唯讀席局
- **預期輸出** 409 ALREADY_JOINED
- **必須不變** A/B 席 ID、顏色及準備值
- **預期 Red** 回 201 或小華換席
- **需求依據** FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-17 同鍵變更暱稱視為衝突

- **類型** TDD Slice
- **選案** C09a
- **介面／seam** B1、D1，依下列公開輸入與觀測。
- **意圖** 驗證「同鍵變更暱稱視為衝突」的可觀測結果。
- **前置條件** H房；小明建房已用 O1
- **輸入** 小明 create(O1,小美)
- **觀測通道** 回應、唯讀席局
- **預期輸出** 409 OPERATION_CONFLICT
- **必須不變** 原房 A 仍名小明且只有一席
- **預期 Red** 回 201 並接受更名輸入
- **需求依據** FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-18 同鍵變更房間視為衝突

- **類型** TDD Slice
- **選案** C09b
- **介面／seam** B1、D1，依下列公開輸入與觀測。
- **意圖** 驗證「同鍵變更房間視為衝突」的可觀測結果。
- **前置條件** H兩房同人；小明已在甲房 ready(O7)
- **輸入** 小明對乙房 ready(O7)
- **觀測通道** 回應、兩房唯讀席局
- **預期輸出** 409 OPERATION_CONFLICT
- **必須不變** 甲房準備、乙房小明未準備，兩房無局
- **預期 Red** 乙房小明被標準備
- **需求依據** FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-19 同鍵變更操作種類視為衝突

- **類型** TDD Slice
- **選案** C09c
- **介面／seam** B1、D1，依下列公開輸入與觀測。
- **意圖** 驗證「同鍵變更操作種類視為衝突」的可觀測結果。
- **前置條件** H房；小明建房已用 O1
- **輸入** 小明於原房 ready(O1)
- **觀測通道** 回應、唯讀席局
- **預期輸出** 409 OPERATION_CONFLICT
- **必須不變** A 未準備，無局
- **預期 Red** 回 200 且 A 已準備
- **需求依據** FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-20 操作 ID 可由不同憑證各自使用

- **類型** TDD Slice
- **選案** C09d
- **介面／seam** B1、D1，依下列公開輸入與觀測。
- **意圖** 驗證「操作 ID 可由不同憑證各自使用」的可觀測結果。
- **前置條件** H雙席
- **輸入** 小明 ready(O7) 成功後小華也 ready(O7)
- **觀測通道** 兩回應、唯讀席局
- **預期輸出** 兩筆 200，收據 memberId 各為 A/B；第二筆開同房一局
- **必須不變** 兩人原席
- **預期 Red** 第二筆誤回 OPERATION_CONFLICT
- **需求依據** FR-003、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-21 單一收據鍵競爭的輸家不提交準備

- **類型** TDD Slice
- **選案** C82
- **介面／seam** B1、D1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「單一收據鍵競爭的輸家不提交準備」的可觀測結果。
- **前置條件** H兩房同人
- **輸入** 小明對甲、乙房同時 ready(O7)
- **觀測通道** 兩回應、兩房唯讀席局
- **預期輸出** 恰一 200、一 409 OPERATION_CONFLICT；唯成功房小明已準備
- **必須不變** 失敗房準備值、兩房席位與無局
- **預期 Red** 輸家回衝突但小明已準備
- **需求依據** FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-22 並發準備只開一局

- **類型** TDD Slice
- **選案** C12
- **介面／seam** B1、D1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「並發準備只開一局」的可觀測結果。
- **前置條件** H雙席
- **輸入** 同時送小明 ready(O3) 兩份、小華 ready(O4) 一份
- **觀測通道** 三回應、唯讀席局
- **預期輸出** 三筆 200；小明兩回應收據一致；已開局的快照與首讀同一 G 和先手，兩席 ready=true、零步
- **必須不變** 兩席 ID 與顏色
- **預期 Red** 確認到兩種 G
- **需求依據** FR-003、FR-016、US1-3。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-23 房外不能準備

- **類型** TDD Slice
- **選案** C14
- **介面／seam** B1、D1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「房外不能準備」的可觀測結果。
- **前置條件** H雙席
- **輸入** 小美 ready(O5)
- **觀測通道** 回應、唯讀席局
- **預期輸出** 403 ROOM_FORBIDDEN
- **必須不變** 兩席未準備、無局
- **預期 Red** 小美令任一席準備
- **需求依據** FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-24 同一手並送只生效一次

- **類型** TDD Slice
- **選案** C24a
- **介面／seam** B2、D1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「同一手並送只生效一次」的可觀測結果。
- **前置條件** H空局
- **輸入** 小明同時送兩份 play(O5,G,1,1)
- **觀測通道** 兩回應、第二手前唯讀棋、回合取回應
- **預期輸出** 兩筆 200 同收據，保存恰 [(1,1)]，next=B/2
- **必須不變** G、先手與進行中
- **預期 Red** 多保存一手或回到小明回合
- **需求依據** FR-005、FR-016、SC-003。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-25 舊棋步重播回原收據及現盤

- **類型** TDD Slice
- **選案** C24b
- **介面／seam** B2、D1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「舊棋步重播回原收據及現盤」的可觀測結果。
- **前置條件** H兩手；第 1 手小明用 O5 欄 1，第 2 手小華用 O6 欄 2
- **輸入** 小明重送 play(O5,G,1,1)
- **觀測通道** 回應與唯讀棋
- **預期輸出** 200；原首手收據，room.game.moveCount=2，下一手 A/3
- **必須不變** 兩步、G、裁定
- **預期 Red** 回原第一手快照
- **需求依據** FR-004、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-26 舊準備重播不回退棋局

- **類型** TDD Slice
- **選案** C13a
- **介面／seam** B1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「舊準備重播不回退棋局」的可觀測結果。
- **前置條件** H一手
- **輸入** 小華重播原 ready(O4)
- **觀測通道** 回應、唯讀棋
- **預期輸出** 200 且原準備收據，room.game 指向 G、moveCount=1
- **必須不變** 首手、G、先手與回合
- **預期 Red** 回傳開局空盤
- **需求依據** FR-003、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-27 新操作再準備不重開

- **類型** TDD Slice
- **選案** C13b
- **介面／seam** B1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「新操作再準備不重開」的可觀測結果。
- **前置條件** H一手
- **輸入** 小華送 ready(O8)
- **觀測通道** 回應、唯讀棋
- **預期輸出** 200 及當前同局一手快照
- **必須不變** G、首手、先手與回合
- **預期 Red** 回應或保存的 G 被重建
- **需求依據** FR-003。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-28 等候離房清準備並可補位

- **類型** TDD Slice
- **選案** C15
- **介面／seam** B1、B3、D1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「等候離房清準備並可補位」的可觀測結果。
- **前置條件** H雙席；小明 ready(O3)
- **輸入** 小華 leave(O9)，先首讀；小美 join(O5,原房碼,小美)
- **觀測通道** 兩回應、離房後補位前與補位後的唯讀席局
- **預期輸出** 先 200 且只剩小明、ready=false；後 201，恰小明及小美、兩人未準備、無棋局
- **必須不變** 原房碼、小明席
- **預期 Red** 離房成功但首讀仍 ready=true
- **需求依據** FR-007、US1-7。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-29 最後一席離開使原碼失效

- **類型** TDD Slice
- **選案** C16
- **介面／seam** B1、B3、D1，依下列公開輸入與觀測。
- **意圖** 驗證「最後一席離開使原碼失效」的可觀測結果。
- **前置條件** H房
- **輸入** 小明 leave(O9)，先首讀；小美 join(O5,原房碼,小美)
- **觀測通道** 兩回應，離開後讀 members
- **預期輸出** 先 200 且零席；後 404 ROOM_NOT_FOUND
- **必須不變** 無棋局
- **預期 Red** 小美使用舊碼成功
- **需求依據** FR-002、FR-007、US1-2、US1-7。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-30 錯誤玩家不得落子

- **類型** TDD Slice
- **選案** C18
- **介面／seam** B2、D2，依下列公開輸入與觀測。
- **意圖** 驗證「錯誤玩家不得落子」的可觀測結果。
- **前置條件** H空局
- **輸入** 小華 play(O5,G,1,1)
- **觀測通道** 回應、唯讀棋
- **預期輸出** 409 WRONG_TURN
- **必須不變** 空盤、0 手、G、進行中、A 先手
- **預期 Red** 回 200 且首步為小華
- **需求依據** FR-005、US1-5。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-31 錯誤手數不得落子

- **類型** TDD Slice
- **選案** C19a
- **介面／seam** B2、D2，依下列公開輸入與觀測。
- **意圖** 驗證「錯誤手數不得落子」的可觀測結果。
- **前置條件** H兩手
- **輸入** 小明分別 play(O5,G,1,3)、play(O5,G,4,3)，各重建
- **觀測通道** 回應、唯讀棋
- **預期輸出** 各 409 STALE_TURN
- **必須不變** 兩手、G、當前 A、in_progress
- **預期 Red** 接受第 4 手
- **需求依據** FR-005、US1-5。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-32 舊局識別不得落子

- **類型** TDD Slice
- **選案** C19b
- **介面／seam** B2、D2，依下列公開輸入與觀測。
- **意圖** 驗證「舊局識別不得落子」的可觀測結果。
- **前置條件** H兩手；另一路徑建其他房並取得 G′
- **輸入** 小明 play(O5,G′,3,3)
- **觀測通道** 回應、兩局唯讀棋
- **預期輸出** 409 STALE_TURN
- **必須不變** 兩局 G/G′、棋步與裁定
- **預期 Red** 新棋步寫入任一局
- **需求依據** FR-005、US1-5。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-33 越界欄不得落子

- **類型** TDD Slice
- **選案** C20
- **介面／seam** B2、D2，依下列公開輸入與觀測。
- **意圖** 驗證「越界欄不得落子」的可觀測結果。
- **前置條件** H空局
- **輸入** 小明分別 play(O5,G,1,0)、play(O5,G,1,8)，各重建
- **觀測通道** 回應、唯讀棋
- **預期輸出** 各 400 INVALID_COLUMN
- **必須不變** G、0 手、in_progress
- **預期 Red** 欄 8 被接受
- **需求依據** FR-005、US1-5。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-34 滿欄不得再落子

- **類型** TDD Slice
- **選案** C21
- **介面／seam** B2、D2，依下列公開輸入與觀測。
- **意圖** 驗證「滿欄不得再落子」的可觀測結果。
- **前置條件** H空局；按交替順序走 3,3,3,3,3,3
- **輸入** 小明 play(O8,G,7,3)
- **觀測通道** 回應、唯讀棋
- **預期輸出** 409 COLUMN_FULL
- **必須不變** 同欄六手，第 7 手仍輪到 A，in_progress
- **預期 Red** 第 7 手被保存
- **需求依據** FR-005、US1-5。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-35 連四後禁止再落子

- **類型** TDD Slice
- **選案** C22
- **介面／seam** B2、D2，依下列公開輸入與觀測。
- **意圖** 驗證「連四後禁止再落子」的可觀測結果。
- **前置條件** H七手勝
- **輸入** 小華 play(O8,G,8,2)
- **觀測通道** 回應、唯讀棋
- **預期輸出** 409 GAME_FINISHED
- **必須不變** 原七手、G、connect_four、勝方 A
- **預期 Red** 回 200 多一手
- **需求依據** FR-005、FR-006、FR-016、US1-5。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-36 房外不得落子

- **類型** TDD Slice
- **選案** C23
- **介面／seam** B2、D2，依下列公開輸入與觀測。
- **意圖** 驗證「房外不得落子」的可觀測結果。
- **前置條件** H空局
- **輸入** 小美 play(O5,G,1,1)
- **觀測通道** 回應、唯讀棋
- **預期輸出** 403 ROOM_FORBIDDEN
- **必須不變** G、0 手、in_progress、原回合
- **預期 Red** 回 200 且多一手
- **需求依據** FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-37 不同操作競爭同回合只收一手

- **類型** TDD Slice
- **選案** C25
- **介面／seam** B2、D2，依下列公開輸入與觀測。
- **意圖** 驗證「不同操作競爭同回合只收一手」的可觀測結果。
- **前置條件** H空局
- **輸入** 小明同時 play(O5,G,1,1) 和 play(O6,G,1,2)
- **觀測通道** 兩回應、唯讀棋
- **預期輸出** 恰一 200 及一拒絕；恰一棋步且欄為成功請求的欄，下一手 B/2
- **必須不變** G、先手、in_progress
- **預期 Red** 兩份都接受或保存兩手
- **需求依據** FR-005、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US1-38 漏憑證的受保護請求被拒

- **類型** TDD Slice
- **選案** C83a
- **介面／seam** B2、B3、B4，依下列公開輸入與觀測。
- **意圖** 驗證「漏憑證的受保護請求被拒」的可觀測結果。
- **前置條件** H空局；B4 僅需接上共用 Bearer 拒絕路徑
- **輸入** 逐次無 Authorization 地同步、送 play(O5,G,1,1)、GET messages、送 chat(O6,你好)
- **觀測通道** 各回應與唯讀棋
- **預期輸出** 各 401 UNAUTHORIZED；回應不含房、棋局或訊息
- **必須不變** G、空盤及 0 手
- **預期 Red** 無 Authorization 讀到房或收到落子確認
- **需求依據** FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)

**Acceptance Journey**

#### US1-39 兩個獨立頁面從建房走到七手直連四

- **類型** Acceptance Journey
- **選案** C32 C33
- **介面／seam** F1、F2、B1、B2、B3，依下列公開輸入與觀測。
- **意圖** 驗證「兩個獨立頁面從建房走到七手直連四」的可觀測結果。
- **前置條件** 環境「雙前景」與「先手」；兩頁從模式選單開始，相異分頁憑證，無額外網路延遲。
- **輸入**
  1. 小明點「線上雙人」，填「暱稱」為小明，按「建立房間」。
  2. 小華點「線上雙人」，填小華及小明畫面給出的房碼，按「加入房間」。
  3. 小明按「準備」，確認後由小華按「準備」，重送小華的同一準備操作。
  4. 逐手由當前玩家交替點欄 1,2,1,2,1,2,1；每次先取得出手頁成功確認，再在對頁等到該手與新回合可見後才出下一手。用同一單調時基記下每手成功確認到對頁同手及新回合狀態可見的時間。
- **觀測通道** 雙頁的房碼、席與棋盤；公開建房、準備、行棋回應和對頁第一次顯示該手與新回合的時間。
- **預期輸出**
  1. 小明頁顯示系統房碼、自己的座位與「等待朋友加入」。
  2. 兩頁同房碼、同兩席，己方身分各自正確。
  3. 第一席準備後仍等候；雙準備後兩頁共一 G，兩次小華請求同收據，42 格皆空、0 手、小明先手。
  4. 每手兩頁同棋步、手數與回合，非當前頁欄位停用；小明在欄 1 的第 4 顆棋完成第 7 手，兩頁均見「小明獲勝」並鎖盤。第 1～6 手每手均 ≤2,000 毫秒；第 7 手的新狀態為終局及無下家，對頁同樣在 ≤2,000 毫秒呈現。
- **必須不變** 從建房確認後保留相同房及席位；從開局確認後保留同一 G；每手保留此前棋步。
- **預期 Red** 小華看到第一手或新回合的時間超過 2,000 毫秒，或兩頁第七手勝方不一致。
- **需求依據** FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [UI](project/specs/001-connect-four-online/ui/plan.md)

**前端 TDD Slice**

#### US1-40 滿房頁顯示原因

- **類型** TDD Slice
- **選案** C03-F
- **介面／seam** F1，依下列公開輸入與觀測。
- **意圖** 驗證「滿房頁顯示原因」的可觀測結果。
- **前置條件** H雙席；小美獨立頁
- **輸入** 選「線上雙人」，輸入暱稱小美和原房碼，按「加入房間」
- **觀測通道** 畫面
- **預期輸出** 顯示「房間已滿」，留在入房表單
- **必須不變** 房外頁無房內盤與訊息
- **預期 Red** 顯示已入房或缺少提示
- **需求依據** FR-002、US1-2。[規格](project/specs/001-connect-four-online/spec.md) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-41 無效碼頁顯示原因

- **類型** TDD Slice
- **選案** C04-F
- **介面／seam** F1，依下列公開輸入與觀測。
- **意圖** 驗證「無效碼頁顯示原因」的可觀測結果。
- **前置條件** 空庫；小美獨立頁
- **輸入** 輸入小美及 K7M4PX，按「加入房間」
- **觀測通道** 畫面
- **預期輸出** 顯示「找不到房間，或房碼已失效」
- **必須不變** 房外頁依舊未入房
- **預期 Red** 缺少提示
- **需求依據** FR-002、US1-2。[規格](project/specs/001-connect-four-online/spec.md) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-42 顯示錯誤回合提示

- **類型** TDD Slice
- **選案** C18-F
- **介面／seam** F2、B2，依下列公開輸入與觀測。
- **意圖** 驗證「顯示錯誤回合提示」的可觀測結果。
- **前置條件** H空局；已套用空盤
- **輸入** 交付同房公開落子拒絕回應 409 WRONG_TURN
- **觀測通道** 錯誤回應後第一個可見畫面
- **預期輸出** 顯示「還沒輪到你」
- **必須不變** 原已確認盤、手數；原終局鎖定
- **預期 Red** 對應的拒絕提示未出現，或已確認棋盤被回退。
- **需求依據** FR-004、FR-005、US1-5。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-43 顯示過時手數提示

- **類型** TDD Slice
- **選案** C19-F
- **介面／seam** F2、B2，依下列公開輸入與觀測。
- **意圖** 驗證「顯示過時手數提示」的可觀測結果。
- **前置條件** H兩手；已套用兩手盤
- **輸入** 交付同房公開落子拒絕回應 409 STALE_TURN
- **觀測通道** 錯誤回應後第一個可見畫面
- **預期輸出** 顯示「棋局已更新，請確認目前回合」
- **必須不變** 原已確認盤、手數；原終局鎖定
- **預期 Red** 對應的拒絕提示未出現，或已確認棋盤被回退。
- **需求依據** FR-004、FR-005、US1-5。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-44 顯示越界提示

- **類型** TDD Slice
- **選案** C20-F
- **介面／seam** F2、B2，依下列公開輸入與觀測。
- **意圖** 驗證「顯示越界提示」的可觀測結果。
- **前置條件** H空局；已套用空盤
- **輸入** 交付同房公開落子拒絕回應 400 INVALID_COLUMN
- **觀測通道** 錯誤回應後第一個可見畫面
- **預期輸出** 顯示「請選擇第 1 到第 7 欄」
- **必須不變** 原已確認盤、手數；原終局鎖定
- **預期 Red** 對應的拒絕提示未出現，或已確認棋盤被回退。
- **需求依據** FR-004、FR-005、US1-5。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-45 顯示已終局提示

- **類型** TDD Slice
- **選案** C22-F
- **介面／seam** F2、B2，依下列公開輸入與觀測。
- **意圖** 驗證「顯示已終局提示」的可觀測結果。
- **前置條件** H七手勝；已套用終局盤
- **輸入** 交付同房公開落子拒絕回應 409 GAME_FINISHED
- **觀測通道** 錯誤回應後第一個可見畫面
- **預期輸出** 顯示「對局已結束」
- **必須不變** 原已確認盤、手數；原終局鎖定
- **預期 Red** 對應的拒絕提示未出現，或已確認棋盤被回退。
- **需求依據** FR-004、FR-005、US1-5。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-46 滿欄停用

- **類型** TDD Slice
- **選案** C21-F
- **介面／seam** F2，依下列公開輸入與觀測。
- **意圖** 驗證「滿欄停用」的可觀測結果。
- **前置條件** H空局；六手皆下欄 3 並呈現在當前頁
- **輸入** 聚焦或點「第 3 欄」對應控制
- **觀測通道** 棋盤按鈕狀態與可見原因
- **預期輸出** 欄 3 不可選且理由為「這一欄已滿」，其他空欄仍可選
- **必須不變** 原盤與 6 手
- **預期 Red** 欄 3 可送出落子
- **需求依據** FR-005、US1-5。[規格](project/specs/001-connect-four-online/spec.md) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-47 同房舊同步不倒退畫面

- **類型** TDD Slice
- **選案** C34
- **介面／seam** F2、B3，依下列公開輸入與觀測。
- **意圖** 驗證「同房舊同步不倒退畫面」的可觀測結果。
- **前置條件** 雙頁棋局；原房同步第 8 版一手，第 9 版兩手（1,2）
- **輸入** 待第 9 版第 2 手可見後，再交付第 8 版完整同步回應
- **觀測通道** 目標回應交付後首個可見畫面
- **預期輸出** 畫面維持兩手、小明回合與相應欄可用狀態
- **必須不變** 兩手棋子、已確認手數及同一房
- **預期 Red** 晚到後畫面退回一手／小華回合
- **需求依據** FR-004、US1-4。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-48 其他房同步不得污染當前房

- **類型** TDD Slice
- **選案** C35
- **介面／seam** F2、B3，依下列公開輸入與觀測。
- **意圖** 驗證「其他房同步不得污染當前房」的可觀測結果。
- **前置條件** 雙頁棋局；甲房版 9、兩手 1,2，乙房版 10、一手欄 4
- **輸入** 待甲房畫面顯示兩手，交付乙房完整已確認快照
- **觀測通道** 回應後首個畫面
- **預期輸出** 仍顯示甲房與原兩手、目前小明回合
- **必須不變** 甲房座位、盤及手數
- **預期 Red** 畫面多出欄 4 或換成乙房
- **需求依據** FR-004。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-49 同機模式維持紅黃輪替

- **類型** TDD Slice
- **選案** C36a
- **介面／seam** F1、F2，依下列公開輸入與觀測。
- **意圖** 驗證「同機模式維持紅黃輪替」的可觀測結果。
- **前置條件** 新瀏覽器首頁
- **輸入** 選「同機雙人」，依序落欄 1、2，再回模式選單
- **觀測通道** 棋盤與選單
- **預期輸出** 欄 1 底列紅、欄 2 底列黃、輪回紅方；可回選單
- **必須不變** 無（由選單開新盤）
- **預期 Red** 第二手仍紅
- **需求依據** FR-017、US1-8。[規格](project/specs/001-connect-four-online/spec.md) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-50 人機模式完成電腦回合

- **類型** TDD Slice
- **選案** C36b
- **介面／seam** F1、F2，依下列公開輸入與觀測。
- **意圖** 驗證「人機模式完成電腦回合」的可觀測結果。
- **前置條件** 新瀏覽器首頁
- **輸入** 選「人機對戰」，玩家落欄 3，觀察電腦回合後回選單
- **觀測通道** 棋盤、回合與按鈕
- **預期輸出** 玩家先在欄 3 底列下棋；電腦回合禁止玩家落子，電腦合法下一手，回到玩家；可回選單
- **必須不變** 玩家原棋步
- **預期 Red** 電腦回合欄仍可操作
- **需求依據** FR-017、US1-8。[規格](project/specs/001-connect-four-online/spec.md) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-51 線上桌遊樣式與欄控制

- **類型** TDD Slice
- **選案** C37
- **介面／seam** F1、F2，依下列公開輸入與觀測。
- **意圖** 驗證「線上桌遊樣式與欄控制」的可觀測結果。
- **前置條件** 新瀏覽器首頁與雙頁棋局
- **輸入** 選「線上雙人」，用小明、小華建房入房；看等候與棋盤，用鍵盤聚焦可用欄
- **觀測通道** 計算樣式、文字名稱、鍵盤焦點
- **預期輸出** 背景 #0B1630、棋盤 #15294B、紅 #F76472、黃 #FFD15C；字體 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；可用欄可聚焦且有名稱
- **必須不變** 原席位與已確認盤
- **預期 Red** 有色棋子但欄無可讀名稱
- **需求依據** FR-018、US1-8。[規格](project/specs/001-connect-four-online/spec.md) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-52 空白暱稱顯示缺欄

- **類型** TDD Slice
- **選案** C83b
- **介面／seam** F1，依下列公開輸入與觀測。
- **意圖** 驗證「空白暱稱顯示缺欄」的可觀測結果。
- **前置條件** 新瀏覽器首頁
- **輸入** 選「線上雙人」，「暱稱」輸入兩個空格，按「建立房間」
- **觀測通道** 表單
- **預期輸出** 顯示「請輸入暱稱」
- **必須不變** 維持未入房
- **預期 Red** 無提示或進入等候房
- **需求依據** FR-001。[規格](project/specs/001-connect-four-online/spec.md) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US1-53 空房碼顯示缺欄

- **類型** TDD Slice
- **選案** C83c
- **介面／seam** F1，依下列公開輸入與觀測。
- **意圖** 驗證「空房碼顯示缺欄」的可觀測結果。
- **前置條件** 新瀏覽器首頁
- **輸入** 選「線上雙人」，暱稱小華、房碼留空，按「加入房間」
- **觀測通道** 表單
- **預期輸出** 顯示「請輸入房碼」
- **必須不變** 維持未入房
- **預期 Red** 無提示或進入等候房
- **需求依據** FR-001。[規格](project/specs/001-connect-four-online/spec.md) · [UI](project/specs/001-connect-four-online/ui/plan.md)

### US2 離線後在期限內續局

| Seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 獨立 Store.sync、play、leave、assessRooms；members、savedGame、moves 首讀 | D1、D2、D3 | 期限點、保留原角色、寫入裁定、未續期與棋步不變 | HTTP Bearer 解析、排程啟用及瀏覽器 |
| HTTP sync、moves、leave、join；同庫服務啟停 | B1、B2、B3 | 正式請求授權、延續原身分、回應結果與同庫重啟 | 背景程序可能先提交裁定 |
| 原分頁續局、看對手、離房與鎖盤 | F2、F3 | 使用者所見原席、等待、認輸、逾時與保留盤 | 資料提交與排程寫入者 |

**資料庫 TDD Slice**

#### US2-01 29.999 秒以原席復局

- **類型** TDD Slice
- **選案** C45
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「29.999 秒以原席復局」的可觀測結果。
- **前置條件** 一手局，末見 B=0、A=29，T=29.999。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 原小華 Store.sync
- **觀測通道** 命令快照、立即唯讀席局棋
- **預期輸出** playing，B 在線改為 29.999，原席、G、下一手 B/2
- **必須不變** A=29、棋步 [(1,1)]、原房碼、席位、結果
- **預期 Red** 29.999 秒被判逾期或重開空盤
- **需求依據** FR-010、FR-011、FR-015、SC-004、US2-3。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-02 進行中離房保存認輸

- **類型** TDD Slice
- **選案** C38
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「進行中離房保存認輸」的可觀測結果。
- **前置條件** 一手局，T=0，兩席在線。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小明 Store.leave(O9)
- **觀測通道** 回應後立即唯讀席局棋
- **預期輸出** 已保存 resignation，勝方 B，僅剩 B 有效席
- **必須不變** G、棋步 [(1,1)]；仍在房的小華原在線時間
- **預期 Red** 離房後棋局仍 in_progress
- **需求依據** FR-008、FR-010、FR-015、US2-1。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-03 尚可返回的暫離成員可認輸

- **類型** TDD Slice
- **選案** C39a
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「尚可返回的暫離成員可認輸」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=5，T=5。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小明 Store.leave(O9)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 成功退 A 席、保存 resignation 與 B 勝
- **必須不變** G、原一手、小華 lastSeenAt=5
- **預期 Red** 維持等待而未保存認輸
- **需求依據** FR-008、FR-010。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-04 認輸離房可重播原收據

- **類型** TDD Slice
- **選案** C39b
- **介面／seam** D1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「認輸離房可重播原收據」的可觀測結果。
- **前置條件** 重建 C39a 的設定與原請求，先取得首筆成功收據。 使用隔離 Store。
- **輸入** 小明用原憑證再送 Store.leave(O9)
- **觀測通道** 兩筆收據、重播後唯讀席局棋
- **預期輸出** 重播拿原收據
- **必須不變** 已保存的 resignation、勝方、棋步、小華在線時間
- **預期 Red** 重播改成 403 或改判
- **需求依據** FR-008、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-05 終局離房只退席

- **類型** TDD Slice
- **選案** C40a
- **介面／seam** D2，依下列公開輸入與觀測。
- **意圖** 驗證「終局離房只退席」的可觀測結果。
- **前置條件** 七手勝局，兩席在線。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小華 Store.leave(O9)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 成功；有效席只剩 A
- **必須不變** G、七手、connect_four、勝方 A
- **預期 Red** 裁定改成 resignation
- **需求依據** FR-008、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-06 房外離房不可退席或改判

- **類型** TDD Slice
- **選案** C40b
- **介面／seam** D1、D2，依下列公開輸入與觀測。
- **意圖** 驗證「房外離房不可退席或改判」的可觀測結果。
- **前置條件** 一手局，雙席在線，小美從未加入。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小美 Store.leave(O9)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕
- **必須不變** 兩席、G、既有棋步及進行結果
- **預期 Red** 小美讓一席離開
- **需求依據** FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-07 4.999 秒仍可落子

- **類型** TDD Slice
- **選案** C41
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「4.999 秒仍可落子」的可觀測結果。
- **前置條件** 黃先一手（欄 1，原當前 A）；末見 B=0、A=4，T=4.999。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小明 Store.play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀棋與席
- **預期輸出** 接受第 2 手欄 2，仍 in_progress，下手為小華
- **必須不變** G、前一手、兩席最後在線
- **預期 Red** 4.999 秒就拒絕
- **需求依據** FR-005、FR-009。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-08 滿 5 秒拒絕在線對手落子

- **類型** TDD Slice
- **選案** C42
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「滿 5 秒拒絕在線對手落子」的可觀測結果。
- **前置條件** 黃先一手（欄 1，原當前 A）；末見 B=0、A=4，T=5；兩組資料：無評估；先由 A 同步看見暫停。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小明 Store.play(O5,G,2,2)
- **觀測通道** 命令結果及立即唯讀棋與席；已觀察組用前置 Store.sync 快照記錄 paused，落子後不追加同步觀測。
- **預期輸出** 拒絕
- **必須不變** G、原一手、原當前 A、操作前兩席最後在線
- **預期 Red** 剛滿 5 秒仍保存第 2 手
- **需求依據** FR-005、FR-009、US2-2。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-09 暫離者落子不構成返回

- **類型** TDD Slice
- **選案** C43
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「暫離者落子不構成返回」的可觀測結果。
- **前置條件** 黃先一手；末見 A=0、B=5，T=5，原當前 A。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小明 Store.play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀棋與席
- **預期輸出** 拒絕；原一手及進行中、維持暫停
- **必須不變** A=0、B=5、G、原當前 A
- **預期 Red** 落子被拒卻把 A 續期到 5
- **需求依據** FR-009、FR-010。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-10 成功落子也不續期

- **類型** TDD Slice
- **選案** C44
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「成功落子也不續期」的可觀測結果。
- **前置條件** 一手局，末見 A=B=0，T=2。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小華 Store.play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀棋與席
- **預期輸出** 保存第 2 手；棋局輪到 A/3
- **必須不變** 兩席仍為 T0，G 與首手
- **預期 Red** 多一手同時改寫 B 在線時間
- **需求依據** FR-005、FR-010。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-11 到期原席同步只讀逾時勝

- **類型** TDD Slice
- **選案** C49
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「到期原席同步只讀逾時勝」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=29，T=30 和 T=30.001 各重建；無前置評估。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小明 Store.sync
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 已保存 timeout、勝方 B
- **必須不變** A=0、B=29、G、原一手
- **預期 Red** 同步回 200 卻未保存逾時勝或 A 續期
- **需求依據** FR-010、FR-016、US2-4。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-12 到期同步等待尚可返回的對手

- **類型** TDD Slice
- **選案** C54
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「到期同步等待尚可返回的對手」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=20。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** T=30 小明 Store.sync 後首讀；T=31 小華 Store.sync 後再首讀
- **觀測通道** 每次回應、立即唯讀席局棋
- **預期輸出** 先 paused、保存結果仍 in_progress、時戳 0/20；後 finished、已保存 timeout/B、時戳 0/31。
- **必須不變** 原棋步、G 與原席，A=0
- **預期 Red** 第一步就判小華勝，或真正返回後仍沒保存裁定
- **需求依據** FR-010、FR-016、US2-4。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-13 雙到期的原席同步保存作廢

- **類型** TDD Slice
- **選案** C55
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「雙到期的原席同步保存作廢」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=1，T=31，尚無裁定。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小華 Store.sync
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 已保存 void、無勝方
- **必須不變** 原席與 0/1 時間、G、原一手
- **預期 Red** 首讀仍 in_progress
- **需求依據** FR-010、FR-016、US2-4。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-14 合資格的當前者遇對手到期先裁定

- **類型** TDD Slice
- **選案** C50
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「合資格的當前者遇對手到期先裁定」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=29，T=30，原當前 B。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小華 Store.play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕且已保存 timeout、勝方 B
- **必須不變** 原一步、G、兩席 0/29
- **預期 Red** 回拒絕但沒有保存勝方
- **需求依據** FR-005、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-15 到期當前玩家無法落子且應裁定

- **類型** TDD Slice
- **選案** C51
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「到期當前玩家無法落子且應裁定」的可觀測結果。
- **前置條件** 黃先一手；末見 A=0、B=29，T=30，原當前 A。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小明 Store.play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕且保存 timeout、勝方 B
- **必須不變** 原一步、G、兩席 0/29
- **預期 Red** 回 403 但 savedGame 仍進行中
- **需求依據** FR-005、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-16 雙到期落子拒絕並保存作廢

- **類型** TDD Slice
- **選案** C56
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「雙到期落子拒絕並保存作廢」的可觀測結果。
- **前置條件** 一手局，兩席末見 0，T=30，原當前 B，無預先評估。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小華 Store.play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕並已保存 void、winner=null
- **必須不變** 原一手、G、時戳 0/0
- **預期 Red** 拒絕但無 void
- **需求依據** FR-005、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-17 仍可返回的暫離操作者落子不打破等待

- **類型** TDD Slice
- **選案** C58
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「仍可返回的暫離操作者落子不打破等待」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=20，T=30，原當前 B。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小華 Store.play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕；仍 in_progress，沒有勝方或新增棋步
- **必須不變** G、原一手、原當前 B、時戳 0/20
- **預期 Red** 提前 timeout，或 B 被視為返回
- **需求依據** FR-009、FR-010。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-18 合資格者退席前保存逾時勝

- **類型** TDD Slice
- **選案** C52
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「合資格者退席前保存逾時勝」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=29，T=30。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小華 Store.leave(O9)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 已保存 timeout、B 勝；B 的有效席釋放
- **必須不變** G、原一手、未退席者 A=0
- **預期 Red** 成功退席但把裁定改為 resignation
- **需求依據** FR-008、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-19 逾期者退出被拒仍須裁定

- **類型** TDD Slice
- **選案** C53
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「逾期者退出被拒仍須裁定」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=29，T=30。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小明 Store.leave(O9)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕，仍留原席，且已保存 timeout/B
- **必須不變** G、原一手、時戳 0/29
- **預期 Red** 回 403 但裁定未保存
- **需求依據** FR-008、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-20 雙到期離房被拒仍保存作廢

- **類型** TDD Slice
- **選案** C57
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「雙到期離房被拒仍保存作廢」的可觀測結果。
- **前置條件** 一手局，雙席末見 0，T=30，尚無裁定。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小華 Store.leave(O9)，回應後首讀保存結果與有效席。
- **觀測通道** 離房回應、立即唯讀席局棋
- **預期輸出** 拒絕離房，已保存 void、無勝方
- **必須不變** G、原一手、兩席與時戳 0/0
- **預期 Red** 回 403 但未保存 void
- **需求依據** FR-008、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-21 到期者離房不得中止尚可重連的等待

- **類型** TDD Slice
- **選案** C59
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「到期者離房不得中止尚可重連的等待」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=20，T=30。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小明 Store.leave(O9)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕；原有暫停等待，仍 in_progress、無勝方
- **必須不變** 兩席、時戳 0/20、G、原一手
- **預期 Red** 錯判認輸或讓 B 提前勝
- **需求依據** FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-22 獨立定時評估確認應有終局

- **類型** TDD Slice
- **選案** C60
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「獨立定時評估確認應有終局」的可觀測結果。
- **前置條件** 一手局，T=30；兩組末見 A/B=0/29 和 0/0，沒有前景或 HTTP 請求。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** Store.assessRooms(固定 T=30)，首讀後再以 T=31 評估一次
- **觀測通道** 每次後讀 savedGame、moves、members
- **預期輸出** 第一組 timeout/B、第二組 void/null；第 2 次裁定逐欄同值
- **必須不變** 兩席時間、G、原一手，第二次前之終局
- **預期 Red** 首次未保存或重評後勝方／時間改變
- **需求依據** FR-010、FR-016、US2-4。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-23 定時評估等待對手自己的期限

- **類型** TDD Slice
- **選案** C85
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「定時評估等待對手自己的期限」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=20，無 HTTP 或前景請求。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** Store.assessRooms(T=30) 後首讀，Store.assessRooms(T=50) 再首讀
- **觀測通道** 每次後讀 savedGame、moves、members
- **預期輸出** 第一輪仍 in_progress、無勝方；第二輪 void、無勝方
- **必須不變** 原席、G、原一手、時戳 0/20
- **預期 Red** 第一輪就裁定終局
- **需求依據** FR-010、US2-4。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-24 已提交終局不受逾期同步和評估推翻

- **類型** TDD Slice
- **選案** C61
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「已提交終局不受逾期同步和評估推翻」的可觀測結果。
- **前置條件** 七手連四、C60 逾時勝、C60 作廢各一局，先保存並首讀；至少一原席未主動離開。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 原席在其 +30 秒後 Store.sync 並首讀，再 Store.assessRooms 並首讀。
- **觀測通道** 命令快照、每次之後唯讀席局棋
- **預期輸出** 各維持原 connect_four、timeout 或 void 及相應勝方
- **必須不變** 首筆終局、棋步、G、到期席原時間
- **預期 Red** 連四勝改為逾時或作廢
- **需求依據** FR-006、FR-010、FR-015、FR-016、US2-4。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-25 致勝手先提交則後續期限不能改判

- **類型** TDD Slice
- **選案** C62a
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「致勝手先提交則後續期限不能改判」的可觀測結果。
- **前置條件** 六手待勝局，末見均 0，T=0。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 小明 Store.play(O8,G,7,1)，唯讀證實後才前進到 T=30，執行 Store.assessRooms(T=30)。
- **觀測通道** 先讀保存第 7 手及結果，再讀期限後結果
- **預期輸出** 先保存 connect_four/A 及 7 步，後仍完全一致
- **必須不變** G、前六手；期限操作前已保存的終局及第 7 手
- **預期 Red** 期限操作後勝局變 void
- **需求依據** FR-005、FR-006、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-26 期限先生效則致勝手不得提交

- **類型** TDD Slice
- **選案** C62b
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「期限先生效則致勝手不得提交」的可觀測結果。
- **前置條件** 六手待勝局，末見均 0；尚無裁定；原當前 A。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** 先前進到 T=30，再小明 Store.play(O8,G,7,1)，沒有中間寫入
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕，保存 void/null，恰六手
- **必須不變** G、前六手、兩席 0/0
- **預期 Red** 第七手理論上連四而被提交
- **需求依據** FR-005、FR-006、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-27 兩暫離席都返回才復局

- **類型** TDD Slice
- **選案** C84
- **介面／seam** D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「兩暫離席都返回才復局」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=2；兩席各自原身分。使用隔離 Store；在目標操作前維持無其他寫入者。
- **輸入** T=7 小華 Store.sync 並首讀；T=8 小明 Store.sync 並首讀
- **觀測通道** 每次回應及立即唯讀席局棋
- **預期輸出** 第一次 paused，時間 0/7；第二次 playing，時間 8/7，下一手 B/2
- **必須不變** G、原一手、原席與原下一手
- **預期 Red** 首次只一人上線即復局或更新 A 的時間
- **需求依據** FR-009、FR-010、FR-011、US2-3。[規格](project/specs/001-connect-four-online/spec.md) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

**後端 TDD Slice**

#### US2-28 29.999 秒以原席復局

- **類型** TDD Slice
- **選案** C45
- **介面／seam** D2、D3、B3，依下列公開輸入與觀測。
- **意圖** 驗證「29.999 秒以原席復局」的可觀測結果。
- **前置條件** 一手局，末見 B=0、A=29，T=29.999。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 原小華 sync
- **觀測通道** 命令快照、立即唯讀席局棋
- **預期輸出** playing，B 在線改為 29.999，原席、G、下一手 B/2；HTTP 200 且 canAct=true
- **必須不變** A=29、棋步 [(1,1)]、原房碼、席位、結果
- **預期 Red** 29.999 秒被判逾期或重開空盤
- **需求依據** FR-010、FR-011、FR-015、SC-004、US2-3。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-29 進行中離房保存認輸

- **類型** TDD Slice
- **選案** C38
- **介面／seam** D2、D3、B3、F3，依下列公開輸入與觀測。
- **意圖** 驗證「進行中離房保存認輸」的可觀測結果。
- **前置條件** 一手局，T=0，兩席在線。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小明在原頁按「離開房間」，確認「離開將判為認輸」，觀測送出的 POST leave（O9 代表該請求的操作 ID）。
- **觀測通道** 回應後立即唯讀席局棋；HTTP 組再由對頁看畫面
- **預期輸出** 已保存 resignation，勝方 B，僅剩 B 有效席；HTTP 200、對頁顯示「小華獲勝。小明已認輸」並鎖盤
- **必須不變** G、棋步 [(1,1)]；仍在房的小華原在線時間
- **預期 Red** 離房後棋局仍 in_progress
- **需求依據** FR-008、FR-010、FR-015、US2-1。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-30 尚可返回的暫離成員可認輸

- **類型** TDD Slice
- **選案** C39a
- **介面／seam** D2、D3、B3，依下列公開輸入與觀測。
- **意圖** 驗證「尚可返回的暫離成員可認輸」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=5，T=5。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小明 leave(O9)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 成功退 A 席、保存 resignation 與 B 勝；HTTP 200
- **必須不變** G、原一手、小華 lastSeenAt=5
- **預期 Red** 維持等待而未保存認輸
- **需求依據** FR-008、FR-010。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-31 認輸離房可重播原收據

- **類型** TDD Slice
- **選案** C39b
- **介面／seam** D1、D2、B3，依下列公開輸入與觀測。
- **意圖** 驗證「認輸離房可重播原收據」的可觀測結果。
- **前置條件** 重建 C39a 的設定與原請求，先取得首筆成功收據。
- **輸入** 小明用原憑證再送 leave(O9)
- **觀測通道** 兩筆收據、重播後唯讀席局棋
- **預期輸出** 重播拿原收據，HTTP 200 且 room=null，仍僅小華有效
- **必須不變** 已保存的 resignation、勝方、棋步、小華在線時間
- **預期 Red** 重播改成 403 或改判
- **需求依據** FR-008、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-32 終局離房只退席

- **類型** TDD Slice
- **選案** C40a
- **介面／seam** D2、B3，依下列公開輸入與觀測。
- **意圖** 驗證「終局離房只退席」的可觀測結果。
- **前置條件** 七手勝局，兩席在線。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小華 leave(O9)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 成功，HTTP 200；有效席只剩 A
- **必須不變** G、七手、connect_four、勝方 A
- **預期 Red** 裁定改成 resignation
- **需求依據** FR-008、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-33 房外離房不可退席或改判

- **類型** TDD Slice
- **選案** C40b
- **介面／seam** D1、D2、B3，依下列公開輸入與觀測。
- **意圖** 驗證「房外離房不可退席或改判」的可觀測結果。
- **前置條件** 一手局，雙席在線，小美從未加入。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小美 leave(O9)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕；HTTP 403 ROOM_FORBIDDEN
- **必須不變** 兩席、G、既有棋步及進行結果
- **預期 Red** 小美讓一席離開
- **需求依據** FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-34 4.999 秒仍可落子

- **類型** TDD Slice
- **選案** C41
- **介面／seam** D2、D3、B2，依下列公開輸入與觀測。
- **意圖** 驗證「4.999 秒仍可落子」的可觀測結果。
- **前置條件** 黃先一手（欄 1，原當前 A）；末見 B=0、A=4，T=4.999。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小明 play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀棋與席
- **預期輸出** 接受第 2 手欄 2，仍 in_progress，下手為小華；HTTP 200
- **必須不變** G、前一手、兩席最後在線
- **預期 Red** 4.999 秒就拒絕
- **需求依據** FR-005、FR-009。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-35 滿 5 秒拒絕在線對手落子

- **類型** TDD Slice
- **選案** C42
- **介面／seam** D2、D3、B2、F3，依下列公開輸入與觀測。
- **意圖** 驗證「滿 5 秒拒絕在線對手落子」的可觀測結果。
- **前置條件** 黃先一手（欄 1，原當前 A）；末見 B=0、A=4，T=5；兩組資料：無評估；先由 A 同步看見暫停。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小明 play(O5,G,2,2)
- **觀測通道** 落子回應、立即唯讀棋與席；已觀察組讀頁面
- **預期輸出** 拒絕；HTTP 409 GAME_PAUSED；已觀察組顯示「等待重連」且棋盤鎖定
- **必須不變** G、原一手、原當前 A、操作前兩席最後在線
- **預期 Red** 剛滿 5 秒仍保存第 2 手
- **需求依據** FR-005、FR-009、US2-2。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US2-36 暫離者落子不構成返回

- **類型** TDD Slice
- **選案** C43
- **介面／seam** D2、D3、B2，依下列公開輸入與觀測。
- **意圖** 驗證「暫離者落子不構成返回」的可觀測結果。
- **前置條件** 黃先一手；末見 A=0、B=5，T=5，原當前 A。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小明 play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀棋與席
- **預期輸出** 拒絕，HTTP 409 GAME_PAUSED；原一手及進行中、維持暫停
- **必須不變** A=0、B=5、G、原當前 A
- **預期 Red** 落子被拒卻把 A 續期到 5
- **需求依據** FR-009、FR-010。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-37 成功落子也不續期

- **類型** TDD Slice
- **選案** C44
- **介面／seam** D2、D3、B2，依下列公開輸入與觀測。
- **意圖** 驗證「成功落子也不續期」的可觀測結果。
- **前置條件** 一手局，末見 A=B=0，T=2。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小華 play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀棋與席
- **預期輸出** 保存第 2 手，HTTP 200；棋局輪到 A/3
- **必須不變** 兩席仍為 T0，G 與首手
- **預期 Red** 多一手同時改寫 B 在線時間
- **需求依據** FR-005、FR-010。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-38 到期原席同步只讀逾時勝

- **類型** TDD Slice
- **選案** C49
- **介面／seam** D2、D3、B3，依下列公開輸入與觀測。
- **意圖** 驗證「到期原席同步只讀逾時勝」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=29，T=30 和 T=30.001 各重建；無前置評估。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小明 sync
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 已保存 timeout、勝方 B；HTTP 200、finished、canAct=false，無下一手
- **必須不變** A=0、B=29、G、原一手
- **預期 Red** 同步回 200 卻未保存逾時勝或 A 續期
- **需求依據** FR-010、FR-016、US2-4。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-39 到期同步等待尚可返回的對手

- **類型** TDD Slice
- **選案** C54
- **介面／seam** D2、D3、B3，依下列公開輸入與觀測。
- **意圖** 驗證「到期同步等待尚可返回的對手」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=20。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** T=30 小明 sync 後首讀；T=31 小華 sync 後再首讀
- **觀測通道** 每次回應、立即唯讀席局棋
- **預期輸出** 先 paused、仍 in_progress，時戳 0/20；後 finished、已保存 timeout/B，時戳 0/31；HTTP 均 200，A 不可操作
- **必須不變** 原棋步、G 與原席，A=0
- **預期 Red** 第一步就判小華勝，或真正返回後仍沒保存裁定
- **需求依據** FR-010、FR-016、US2-4。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-40 雙到期的原席同步保存作廢

- **類型** TDD Slice
- **選案** C55
- **介面／seam** D2、D3、B3，依下列公開輸入與觀測。
- **意圖** 驗證「雙到期的原席同步保存作廢」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=1，T=31，尚無裁定。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小華 sync
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 已保存 void、無勝方；HTTP 200、finished、canAct=false
- **必須不變** 原席與 0/1 時間、G、原一手
- **預期 Red** 首讀仍 in_progress
- **需求依據** FR-010、FR-016、US2-4。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-41 合資格的當前者遇對手到期先裁定

- **類型** TDD Slice
- **選案** C50
- **介面／seam** D2、D3、B2，依下列公開輸入與觀測。
- **意圖** 驗證「合資格的當前者遇對手到期先裁定」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=29，T=30，原當前 B。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小華 play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕且已保存 timeout、勝方 B；HTTP 409 GAME_FINISHED
- **必須不變** 原一步、G、兩席 0/29
- **預期 Red** 回拒絕但沒有保存勝方
- **需求依據** FR-005、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-42 到期當前玩家無法落子且應裁定

- **類型** TDD Slice
- **選案** C51
- **介面／seam** D2、D3、B2，依下列公開輸入與觀測。
- **意圖** 驗證「到期當前玩家無法落子且應裁定」的可觀測結果。
- **前置條件** 黃先一手；末見 A=0、B=29，T=30，原當前 A。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小明 play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕且保存 timeout、勝方 B；HTTP 403 RECONNECT_EXPIRED
- **必須不變** 原一步、G、兩席 0/29
- **預期 Red** 回 403 但 savedGame 仍進行中
- **需求依據** FR-005、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-43 雙到期落子拒絕並保存作廢

- **類型** TDD Slice
- **選案** C56
- **介面／seam** D2、D3、B2，依下列公開輸入與觀測。
- **意圖** 驗證「雙到期落子拒絕並保存作廢」的可觀測結果。
- **前置條件** 一手局，兩席末見 0，T=30，原當前 B，無預先評估。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小華 play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕並已保存 void、winner=null；HTTP 403 RECONNECT_EXPIRED
- **必須不變** 原一手、G、時戳 0/0
- **預期 Red** 拒絕但無 void
- **需求依據** FR-005、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-44 仍可返回的暫離操作者落子不打破等待

- **類型** TDD Slice
- **選案** C58
- **介面／seam** D2、D3、B2，依下列公開輸入與觀測。
- **意圖** 驗證「仍可返回的暫離操作者落子不打破等待」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=20，T=30，原當前 B。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小華 play(O5,G,2,2)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕，HTTP 409 GAME_PAUSED；仍 in_progress，沒有勝方或新增棋步
- **必須不變** G、原一手、原當前 B、時戳 0/20
- **預期 Red** 提前 timeout，或 B 被視為返回
- **需求依據** FR-009、FR-010。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-45 合資格者退席前保存逾時勝

- **類型** TDD Slice
- **選案** C52
- **介面／seam** D2、D3、B3，依下列公開輸入與觀測。
- **意圖** 驗證「合資格者退席前保存逾時勝」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=29，T=30。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小華 leave(O9)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 已保存 timeout、B 勝；B 的有效席釋放；HTTP 200
- **必須不變** G、原一手、未退席者 A=0
- **預期 Red** 成功退席但把裁定改為 resignation
- **需求依據** FR-008、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-46 逾期者退出被拒仍須裁定

- **類型** TDD Slice
- **選案** C53
- **介面／seam** D2、D3、B3，依下列公開輸入與觀測。
- **意圖** 驗證「逾期者退出被拒仍須裁定」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=29，T=30。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小明 leave(O9)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕，仍留原席，且已保存 timeout/B；HTTP 403 RECONNECT_EXPIRED
- **必須不變** G、原一手、時戳 0/29
- **預期 Red** 回 403 但裁定未保存
- **需求依據** FR-008、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-47 雙到期離房被拒仍保存作廢

- **類型** TDD Slice
- **選案** C57
- **介面／seam** D2、D3、B3，依下列公開輸入與觀測。
- **意圖** 驗證「雙到期離房被拒仍保存作廢」的可觀測結果。
- **前置條件** 一手局，雙席末見 0，T=30，尚無裁定。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小華 leave(O9)，先首讀；HTTP 組事後用小華原憑證同步讀結果
- **觀測通道** 離房回應、立即唯讀席局棋、事後 HTTP 快照
- **預期輸出** 拒絕離房，已保存 void、無勝方；HTTP 403 RECONNECT_EXPIRED，原席仍可讀 void
- **必須不變** G、原一手、兩席與時戳 0/0
- **預期 Red** 回 403 但未保存 void
- **需求依據** FR-008、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-48 到期者離房不得中止尚可重連的等待

- **類型** TDD Slice
- **選案** C59
- **介面／seam** D2、D3、B3，依下列公開輸入與觀測。
- **意圖** 驗證「到期者離房不得中止尚可重連的等待」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=20，T=30。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小明 leave(O9)
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕，HTTP 403 RECONNECT_EXPIRED；原有暫停等待，仍 in_progress、無勝方
- **必須不變** 兩席、時戳 0/20、G、原一手
- **預期 Red** 錯判認輸或讓 B 提前勝
- **需求依據** FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-49 已提交終局不受逾期同步和評估推翻

- **類型** TDD Slice
- **選案** C61
- **介面／seam** D2、D3、B3，依下列公開輸入與觀測。
- **意圖** 驗證「已提交終局不受逾期同步和評估推翻」的可觀測結果。
- **前置條件** 七手連四、C60 逾時勝、C60 作廢各一局，先保存並首讀；至少一原席未主動離開。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 由原席在其 +30 秒後送 POST sync，立即讀回保存狀態。
- **觀測通道** 命令快照、每次之後唯讀席局棋
- **預期輸出** 各維持原 connect_four、timeout 或 void 及相應勝方；HTTP 200、canAct=false
- **必須不變** 首筆終局、棋步、G、到期席原時間
- **預期 Red** 連四勝改為逾時或作廢
- **需求依據** FR-006、FR-010、FR-015、FR-016、US2-4。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-50 致勝手先提交則後續期限不能改判

- **類型** TDD Slice
- **選案** C62a
- **介面／seam** D2、D3、B2，依下列公開輸入與觀測。
- **意圖** 驗證「致勝手先提交則後續期限不能改判」的可觀測結果。
- **前置條件** 六手待勝局，末見均 0，T=0。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小明 play(O8,G,7,1)，唯讀證實後才前進到 T=30，再以原憑證同步。
- **觀測通道** 先讀保存第 7 手及結果，再讀期限後結果
- **預期輸出** 先保存 connect_four/A 及 7 步，後仍完全一致；HTTP 落子 200
- **必須不變** G、前六手；期限操作前已保存的終局及第 7 手
- **預期 Red** 期限操作後勝局變 void
- **需求依據** FR-005、FR-006、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-51 期限先生效則致勝手不得提交

- **類型** TDD Slice
- **選案** C62b
- **介面／seam** D2、D3、B2，依下列公開輸入與觀測。
- **意圖** 驗證「期限先生效則致勝手不得提交」的可觀測結果。
- **前置條件** 六手待勝局，末見均 0；尚無裁定；原當前 A。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 先前進到 T=30，再小明 play(O8,G,7,1)，沒有中間寫入
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 拒絕，保存 void/null，恰六手；HTTP 403 RECONNECT_EXPIRED
- **必須不變** G、前六手、兩席 0/0
- **預期 Red** 第七手理論上連四而被提交
- **需求依據** FR-005、FR-006、FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-52 兩暫離席都返回才復局

- **類型** TDD Slice
- **選案** C84
- **介面／seam** D2、D3、B3，依下列公開輸入與觀測。
- **意圖** 驗證「兩暫離席都返回才復局」的可觀測結果。
- **前置條件** 一手局，末見 A=0、B=2；兩席各自原身分。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** T=7 小華 sync 並首讀；T=8 小明 sync 並首讀
- **觀測通道** 每次回應及立即唯讀席局棋
- **預期輸出** 第一次 paused，時間 0/7；第二次 playing，時間 8/7，下一手 B/2；HTTP 均 200
- **必須不變** G、原一手、原席與原下一手
- **預期 Red** 首次只一人上線即復局或更新 A 的時間
- **需求依據** FR-009、FR-010、FR-011、US2-3。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-53 房碼不能接管暫離席

- **類型** TDD Slice
- **選案** C48a
- **介面／seam** B1、B3、D1，依下列公開輸入與觀測。
- **意圖** 驗證「房碼不能接管暫離席」的可觀測結果。
- **前置條件** H一手；末見 A=0、B=6，T=6，小美房外。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小美 join(O5,原房碼,小美)
- **觀測通道** 回應、立即唯讀席局棋；事後小明同期 sync
- **預期輸出** 小美加入被拒；有效席仍 A/B；原小明在期限內可讀原席
- **必須不變** G、原一手；首讀時原席與時間
- **預期 Red** 小美被指派 A 的暫離席
- **需求依據** FR-011、FR-016、US2-3。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-54 房外憑證不能讀暫離房

- **類型** TDD Slice
- **選案** C48b
- **介面／seam** B3、D3，依下列公開輸入與觀測。
- **意圖** 驗證「房外憑證不能讀暫離房」的可觀測結果。
- **前置條件** H一手；末見 A=0、B=6，T=6，小美房外。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 小美 sync 原房
- **觀測通道** 回應、立即唯讀席局棋
- **預期輸出** 403 ROOM_FORBIDDEN，不含快照；原席仍可在期限內返回
- **必須不變** G、原一手、雙席及 0/6 時間
- **預期 Red** 小美取得盤、座位或本人身分
- **需求依據** FR-011、FR-016、US2-3。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US2-55 同庫 HTTP 重啟保存原期限和棋局

- **類型** TDD Slice
- **選案** C47
- **介面／seam** B3、D1、D2、D3，依下列公開輸入與觀測。
- **意圖** 驗證「同庫 HTTP 重啟保存原期限和棋局」的可觀測結果。
- **前置條件** H一手；末見 A=0、B=29，時間 29；先讀唯讀基線。HTTP 分支先停止瀏覽器背景同步（具名畫面觀測依案例開啟），排程歸因見風險。
- **輸入** 關閉 HTTP，保留容器，維持同時計於 29.999 啟動；小明原憑證 sync
- **觀測通道** 重啟先讀席局棋、同步回應，再讀席局棋
- **預期輸出** 同步前 A 仍是 0、B 仍是 29，原一手；同步 200、A 原席、同 R/G、B/2、playing；之後僅 A=29.999
- **必須不變** 原房碼、兩席原 ID、棋步、首手、結果；B 的時間
- **預期 Red** 重啟重設期限或看見新 G／空盤
- **需求依據** FR-010、FR-011、FR-015、SC-004、US2-3。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

**Acceptance Journey**

#### US2-56 原頁重整續局與逾時結果

- **類型** Acceptance Journey
- **選案** C46
- **介面／seam** F2、F3、B2、B3，依下列公開輸入與觀測。
- **意圖** 驗證「原頁重整續局與逾時結果」的可觀測結果。
- **前置條件** Fixture「雙頁棋局」，先由小明落第 1 手欄 1 的獨立棋局兩份。每份起點末見 A=B=0，隔離小華頁期間 A 持續有效同步。
- **輸入**
  1. 第一局隔離小華，業務時鐘進到 T=5，讓小明頁同步並嘗試點欄 2。
  2. T=29.999 讓原小華頁恢復連線並重整，允許原憑證同步。
  3. 第二局隔離小華，小明在 T=29 成功同步，進至 T=30 再讓小明頁取得確定狀態。
- **觀測通道** 兩個原頁的席位、棋盤及回合文字；同步快照；離線前與逾時後之局識別。
- **預期輸出**
  1. 小明頁顯示「等待重連」，各欄停用，仍僅一手。
  2. 小華回到原黃席，兩頁仍見欄 1 底列紅棋與 1 手；仍是小華第 2 手，欄 2 對小華可用。
  3. 小明頁顯示「小明獲勝。對手重連已逾時」，各欄停用，棋盤仍一手。
- **必須不變** 每個分支原房、棋局、原首步；重整分支保留原席及下一手。
- **預期 Red** 原頁重整後棋盤成空或換席；逾時頁仍可落子。
- **需求依據** FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [UI](project/specs/001-connect-four-online/ui/plan.md)

### US3 在同一房間交換訊息

| Seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| POST／GET messages、同庫重啟、Store 席與棋步首讀 | B4、D4、D2、D3 | 同房授權、訊息排序、回送與可觀測期限結果 | 缺少公開聊天 Store，無法隔離 HTTP 內部期限寫入者 |
| 房內聊天、原頁重整和房外頁 | F4、F3、F2 | 原樣文字、提示、草稿、重整排序、第三頁隔離 | 寫入交易的順序和訊息列持久化來源 |

**後端 TDD Slice**

#### US3-01 三種房態都讀到同樣排序的聊天

- **類型** TDD Slice
- **選案** C66
- **介面／seam** B4、D4、D2，依下列公開輸入與觀測。
- **意圖** 驗證「三種房態都讀到同樣排序的聊天」的可觀測結果。
- **前置條件** H雙席等候、H一手、H七手勝各一局；兩席在線且零訊息
- **輸入** 小明 chat(O10,你好)，成功後小華 chat(O11,輪到你了)，再用 A/B 各 GET
- **觀測通道** 兩筆回應、唯讀訊與棋
- **預期輸出** 兩次 200；同房兩份清單都恰 [(1,A,小明,你好),(2,B,小華,輪到你了)]
- **必須不變** 前後各狀態的 G、棋步、原回合與原結果；等候房仍無局
- **預期 Red** 兩身分讀出不同順序
- **需求依據** FR-012、FR-015。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-02 他房成員無法讀本房訊息

- **類型** TDD Slice
- **選案** C67
- **介面／seam** B4、D4，依下列公開輸入與觀測。
- **意圖** 驗證「他房成員無法讀本房訊息」的可觀測結果。
- **前置條件** H兩則訊息；小美另建乙房並持乙房合法憑證及甲房房碼
- **輸入** 以小美憑證 GET 甲房，再由小明正向 GET 甲房
- **觀測通道** 兩份回應
- **預期輸出** 小美 403 ROOM_FORBIDDEN，回應無甲房訊息；小明 200 且兩則完整
- **必須不變** 小明仍見原序號和原內容
- **預期 Red** 小美讀到任一甲房訊息
- **需求依據** FR-013、FR-016、SC-005、US3-2。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-03 房外憑證不能在本房發訊

- **類型** TDD Slice
- **選案** C68
- **介面／seam** B4、D4，依下列公開輸入與觀測。
- **意圖** 驗證「房外憑證不能在本房發訊」的可觀測結果。
- **前置條件** H兩則訊息；小美只在乙房
- **輸入** 小美向甲房 chat(O12,加入)
- **觀測通道** 回應、合法席立即唯讀訊
- **預期輸出** 403 ROOM_FORBIDDEN，回應不帶房內資料
- **必須不變** 清單恰是原兩則
- **預期 Red** 回 403 但清單多出「加入」
- **需求依據** FR-013、FR-016、US3-2。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-04 純空白訊息拒絕且不入列

- **類型** TDD Slice
- **選案** C69
- **介面／seam** B4、D4，依下列公開輸入與觀測。
- **意圖** 驗證「純空白訊息拒絕且不入列」的可觀測結果。
- **前置條件** H兩則訊息
- **輸入** 小明 chat(O12,兩個 U+0020)
- **觀測通道** 回應、唯讀訊
- **預期輸出** 400 MESSAGE_BLANK；錯誤有繁中提示
- **必須不變** 原兩則訊息及順序
- **預期 Red** 拒絕但清單有第三則
- **需求依據** FR-013、US3-2。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-05 99 與 100 碼位均可保存原文字串

- **類型** TDD Slice
- **選案** C70a
- **介面／seam** B4、D4，依下列公開輸入與觀測。
- **意圖** 驗證「99 與 100 碼位均可保存原文字串」的可觀測結果。
- **前置條件** H兩則訊息；每組獨立
- **輸入** 小明 chat(O12,「😀」重複 99 次) 和獨立的「😀」重複 99 次加「好」
- **觀測通道** 回應、唯讀訊
- **預期輸出** 兩組皆 200，各清單恰多 1 筆、序號 3、文字逐碼位等於輸入
- **必須不變** 首兩則內容、作者與順序
- **預期 Red** 100 碼位因 UTF-16 計數被拒
- **需求依據** FR-012、FR-013。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-06 101 碼位不入列

- **類型** TDD Slice
- **選案** C70b
- **介面／seam** B4、D4，依下列公開輸入與觀測。
- **意圖** 驗證「101 碼位不入列」的可觀測結果。
- **前置條件** H兩則訊息
- **輸入** 小明 chat(O12,「😀」重複 100 次加「好」)
- **觀測通道** 回應、唯讀訊
- **預期輸出** 400 MESSAGE_TOO_LONG；錯誤有繁中提示
- **必須不變** 原兩則與順序
- **預期 Red** 回 200 且寫入第三筆
- **需求依據** FR-013、US3-2。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-07 含標記文字完整保存

- **類型** TDD Slice
- **選案** C71
- **介面／seam** B4、D4，依下列公開輸入與觀測。
- **意圖** 驗證「含標記文字完整保存」的可觀測結果。
- **前置條件** H雙席等候
- **輸入** 小明 chat(O12,<b>將軍</b>)，小華 GET
- **觀測通道** 回應、唯讀訊
- **預期輸出** 200，唯一文字逐碼位等於 <b>將軍</b>，作者 A、小明
- **必須不變** 兩席、無棋局
- **預期 Red** GET 只讀到「將軍」
- **需求依據** FR-012、FR-014、US3-3。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-08 同操作並發只新增一則

- **類型** TDD Slice
- **選案** C72a
- **介面／seam** B4、D4、D1，依下列公開輸入與觀測。
- **意圖** 驗證「同操作並發只新增一則」的可觀測結果。
- **前置條件** H一手，已有小明的「你好」一則
- **輸入** 小華同時送兩份 chat(O11,下一手)
- **觀測通道** 兩回應、唯讀訊
- **預期輸出** 兩筆 200、相同 receipt 與 sequenceNumber=2，清單只新增一次「下一手」
- **必須不變** 首則內容、序號、作者
- **預期 Red** 清單出現兩則相同文字
- **需求依據** FR-012、FR-015、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-09 已被後續訊息超過的重播維持舊收據

- **類型** TDD Slice
- **選案** C72b
- **介面／seam** B4、D4、D1，依下列公開輸入與觀測。
- **意圖** 驗證「已被後續訊息超過的重播維持舊收據」的可觀測結果。
- **前置條件** H兩則訊息；再由小明 chat(O12,第三則)
- **輸入** 小華以原憑證重播 chat(O11,輪到你了)
- **觀測通道** 回應、唯讀訊
- **預期輸出** 200、仍同原收據及 sequenceNumber=2，清單序號 1、2、3
- **必須不變** 三則既有訊息、作者及其順序
- **預期 Red** 重播成為第 4 則
- **需求依據** FR-012、FR-015、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-10 不同操作同時發訊各提交一次

- **類型** TDD Slice
- **選案** C73
- **介面／seam** B4、D4，依下列公開輸入與觀測。
- **意圖** 驗證「不同操作同時發訊各提交一次」的可觀測結果。
- **前置條件** H一手且零訊息
- **輸入** 小明 chat(O10,紅) 與小華 chat(O11,黃) 並發，之後各自 GET
- **觀測通道** 兩回應及兩份唯讀訊
- **預期輸出** 兩筆 200；清單恰兩則、序號 1/2 且相異，A/紅、B/黃各一份；兩人讀回相同順序
- **必須不變** 原棋步、回合
- **預期 Red** 兩筆有同序號或清單掉一則
- **需求依據** FR-012、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-11 在線者成功發訊不續期

- **類型** TDD Slice
- **選案** C74a
- **介面／seam** B4、D3、D4，依下列公開輸入與觀測。
- **意圖** 驗證「在線者成功發訊不續期」的可觀測結果。
- **前置條件** H一手；末見 A=B=0，T=2
- **輸入** 小明 chat(O10,你好)
- **觀測通道** 回應後先唯讀席局棋再讀訊
- **預期輸出** 200、恰新一則「你好」；時戳 0/0
- **必須不變** G、首手、回合 B/2
- **預期 Red** 新訊息保存但 A 時戳變為 2
- **需求依據** FR-010、FR-012。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-12 唯讀聊天不續期

- **類型** TDD Slice
- **選案** C74b
- **介面／seam** B4、D3、D4，依下列公開輸入與觀測。
- **意圖** 驗證「唯讀聊天不續期」的可觀測結果。
- **前置條件** H兩則訊息；末見 A=B=0，T=2
- **輸入** 小明 GET messages
- **觀測通道** 回應、隨即唯讀席局棋
- **預期輸出** 200、原兩則完整；時戳 0/0
- **必須不變** G、首手、回合 B/2、兩則順序
- **預期 Red** 讀清單後 A 時戳變為 2
- **需求依據** FR-010、FR-012。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-13 暫離成員發訊仍維持暫停

- **類型** TDD Slice
- **選案** C75
- **介面／seam** B4、D2、D3、D4，依下列公開輸入與觀測。
- **意圖** 驗證「暫離成員發訊仍維持暫停」的可觀測結果。
- **前置條件** H一手；末見 A=0、B=5，T=5；事前同步已見 paused
- **輸入** 小明用原憑證 chat(O10,你好)
- **觀測通道** 回應、立即唯讀席局棋及訊
- **預期輸出** 200、只增一則；room.status=paused，時戳 0/5
- **必須不變** 原一手、原回合 B/2、原席
- **預期 Red** 發訊使 A 上線或復局
- **需求依據** FR-009、FR-010、FR-012。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-14 到期發訊者被拒且應有對手逾時勝

- **類型** TDD Slice
- **選案** C76
- **介面／seam** B4、D2、D3、D4，依下列公開輸入與觀測。
- **意圖** 驗證「到期發訊者被拒且應有對手逾時勝」的可觀測結果。
- **前置條件** H一手；末見 A=0、B=29，T=30；停止前景同步
- **輸入** 小明 chat(O10,你好)
- **觀測通道** 拒絕回應後立即唯讀席局棋與訊；適用期限歸因限制
- **預期輸出** 403 RECONNECT_EXPIRED，零新增；首讀 timeout、勝方 B
- **必須不變** 兩席時間 0/29、首手、G
- **預期 Red** 回 403 但訊息入列；首讀仍無裁定亦為失敗
- **需求依據** FR-010、FR-013、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-15 合資格席發訊並見逾時終局

- **類型** TDD Slice
- **選案** C77
- **介面／seam** B4、D2、D3、D4，依下列公開輸入與觀測。
- **意圖** 驗證「合資格席發訊並見逾時終局」的可觀測結果。
- **前置條件** H一手；末見 A=0、B=29，T=30；停止前景同步
- **輸入** 小華 chat(O11,你好)
- **觀測通道** 回應後立即唯讀席局棋與訊；適用期限歸因限制
- **預期輸出** 200 且只增一則由 B 發的原文；首讀 timeout/B，且成功快照同裁定
- **必須不變** 兩席時間 0/29、首手、G
- **預期 Red** 合法訊息沒提交或首讀未見應有逾時勝
- **需求依據** FR-010、FR-012、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-16 雙到期發訊被拒並應見作廢

- **類型** TDD Slice
- **選案** C78
- **介面／seam** B4、D2、D3、D4，依下列公開輸入與觀測。
- **意圖** 驗證「雙到期發訊被拒並應見作廢」的可觀測結果。
- **前置條件** H一手，兩席末見 0，T=30；停止前景同步
- **輸入** 小華 chat(O11,你好)
- **觀測通道** 拒絕回應後立即唯讀席局棋，由仍有會籍的原席 GET 訊；適用期限歸因限制
- **預期輸出** 403 RECONNECT_EXPIRED；仍有會籍的原席 GET 清單維持零新增；首讀已保存 void、無勝方
- **必須不變** 0/0 時戳、G、原一手
- **預期 Red** 首讀有錯誤勝方，或可驗的清單新增一則
- **需求依據** FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-17 對方到期時暫離但有資格者發訊仍等待

- **類型** TDD Slice
- **選案** C79a
- **介面／seam** B4、D2、D3、D4，依下列公開輸入與觀測。
- **意圖** 驗證「對方到期時暫離但有資格者發訊仍等待」的可觀測結果。
- **前置條件** H一手；末見 A=0、B=20，T=30；停止前景同步
- **輸入** 小華 chat(O11,你好)
- **觀測通道** 回應、立即唯讀席局棋及訊
- **預期輸出** 200、恰新一則；room.status=paused，仍 in_progress
- **必須不變** 0/20 時戳、原席、G、原一手
- **預期 Red** 把小華當成返回而一併判逾時勝
- **需求依據** FR-010、FR-012。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-18 到期發訊者被拒但另一席仍可等待

- **類型** TDD Slice
- **選案** C79b
- **介面／seam** B4、D2、D3、D4，依下列公開輸入與觀測。
- **意圖** 驗證「到期發訊者被拒但另一席仍可等待」的可觀測結果。
- **前置條件** H一手；末見 A=0、B=20，T=30；停止前景同步
- **輸入** 小明 chat(O10,你好)
- **觀測通道** 回應、立即唯讀席局棋及由小華 GET 訊
- **預期輸出** 403 RECONNECT_EXPIRED，零新增；仍 in_progress、無勝方
- **必須不變** 0/20 時戳、原席、G、原一手
- **預期 Red** 被拒卻將小華判勝或寫入訊息
- **需求依據** FR-010、FR-016。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

#### US3-19 同庫重啟保留終局聊天順序

- **類型** TDD Slice
- **選案** C80
- **介面／seam** B4、B3、D4、D2，依下列公開輸入與觀測。
- **意圖** 驗證「同庫重啟保留終局聊天順序」的可觀測結果。
- **前置條件** H七手勝，已保存兩則訊息，末見 A=B=0，T=2
- **輸入** 保存基線後關閉並以同庫重啟 HTTP；原小明 sync；兩席 GET；小華 chat(O12,終局好棋) 再 GET
- **觀測通道** 保存首讀、同步快照及前後訊息清單
- **預期輸出** 原房、原席、相同 G/七手/connect_four/A；前兩則完整；後新增第 3 則、小華、終局好棋
- **必須不變** 原兩則作者、文字、順序及終局
- **預期 Red** 盤可恢復但訊息清單清空或重排
- **需求依據** FR-011、FR-012、FR-015、SC-004。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [DBML](project/specs/001-connect-four-online/data/data-model.dbml)

**Acceptance Journey**

#### US3-20 兩席聊天、原頁重整與房外隔離

- **類型** Acceptance Journey
- **選案** C65
- **介面／seam** F2、F3、F4、B4，依下列公開輸入與觀測。
- **意圖** 驗證「兩席聊天、原頁重整與房外隔離」的可觀測結果。
- **前置條件** Fixture「雙頁棋局」，小明已落欄 1 第 1 手；小美開第三獨立房外頁，未加入；聊天空清單。
- **輸入**
  1. 小明在聊天區輸入「你好」並按傳送，等這則可見後，小華輸入「輪到你了」並按傳送。
  2. 重整原小明頁，兩頁各讀聊天、棋盤與回合。
  3. 小美保留房外身分，嘗試取得同房聊天並觀察房外頁；使用小美本人的憑證。
- **觀測通道** 兩房內頁及房外頁的聊天清單、棋盤與手數；房外公開讀取回應。
- **預期輸出**
  1. 兩頁均完整顯示「小明／你好」後接「小華／輪到你了」。
  2. 重整後兩頁仍是同兩則、同順序與發訊者；欄 1 底列原棋、1 手及小華回合保持。
  3. 小美頁可見的該房訊息數是 0；房外讀取回應 403 ROOM_FORBIDDEN、無訊息內容。
- **必須不變** 原房、兩席、原棋局、欄 1 第 1 手與小華回合；重整前已確認的兩則訊息。
- **預期 Red** 小明重整後兩則訊息倒序，或小美看見一則房內訊息。
- **需求依據** FR-012、FR-013、FR-015、SC-005、US3-1、US3-2。[規格](project/specs/001-connect-four-online/spec.md) · [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [UI](project/specs/001-connect-four-online/ui/plan.md)

**前端 TDD Slice**

#### US3-21 純空白提示保留草稿

- **類型** TDD Slice
- **選案** C69-F
- **介面／seam** F4，依下列公開輸入與觀測。
- **意圖** 驗證「純空白提示保留草稿」的可觀測結果。
- **前置條件** 雙頁聊天；已顯示兩則原訊息
- **輸入** 小明輸入兩個空格後按傳送
- **觀測通道** 小明聊天輸入與兩頁清單
- **預期輸出** 顯示「請輸入訊息」，輸入仍有兩個空格
- **必須不變** 原兩則與順序
- **預期 Red** 顯示錯誤卻清空草稿
- **需求依據** FR-013、US3-2。[規格](project/specs/001-connect-four-online/spec.md) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US3-22 超長提示保留草稿

- **類型** TDD Slice
- **選案** C70-F
- **介面／seam** F4，依下列公開輸入與觀測。
- **意圖** 驗證「超長提示保留草稿」的可觀測結果。
- **前置條件** 雙頁聊天；已顯示兩則原訊息
- **輸入** 小明輸入 101 個「好」後按傳送
- **觀測通道** 小明聊天輸入與兩頁清單
- **預期輸出** 顯示「訊息最多 100 字」，草稿仍為 101 個「好」
- **必須不變** 原兩則與順序
- **預期 Red** 顯示錯誤卻刪掉第 101 字
- **需求依據** FR-013、US3-2。[規格](project/specs/001-connect-four-online/spec.md) · [UI](project/specs/001-connect-four-online/ui/plan.md)

#### US3-23 標記符號以文字顯示

- **類型** TDD Slice
- **選案** C71-F
- **介面／seam** F4，依下列公開輸入與觀測。
- **意圖** 驗證「標記符號以文字顯示」的可觀測結果。
- **前置條件** 雙頁聊天，原清單空
- **輸入** 小明輸入 <b>將軍</b> 後按傳送
- **觀測通道** 小華聊天清單呈現與文字節點
- **預期輸出** 唯一訊息文字恰為 <b>將軍</b>，無由該字串產生的 b 元素
- **必須不變** 原棋盤及回合
- **預期 Red** 只見粗體「將軍」
- **需求依據** FR-014、US3-3。[規格](project/specs/001-connect-four-online/spec.md) · [UI](project/specs/001-connect-four-online/ui/plan.md)

## NFR 涵蓋

| NFR | 斷言 | 案例 | 執行條件 |
| --- | --- | --- | --- |
| NFR-001 | 每手成功確認到對手看到同一手與新的回合狀態 ≤2,000 毫秒 | US1-39 | 兩個獨立前景頁、本機無額外網路延遲，逐手記錄；規格採單次上限。 |

## 需求涵蓋

| 需求 | 案例 |
| --- | --- |
| FR-001 | US1-01、US1-02、US1-10、US1-11、US1-39、US1-52、US1-53 |
| FR-002 | US1-13、US1-14、US1-15、US1-29、US1-40、US1-41 |
| FR-003 | US1-03、US1-04、US1-05、US1-20、US1-22、US1-26、US1-27、US1-39 |
| FR-004 | US1-06、US1-25、US1-39、US1-42、US1-43、US1-44、US1-45、US1-47、US1-48 |
| FR-005 | US1-06、US1-24、US1-30、US1-31、US1-32、US1-33、US1-34、US1-35、US1-37、US1-39、US1-42、US1-43、US1-44、US1-45、US1-46、US2-07、US2-08、US2-10、US2-14、US2-15、US2-16、US2-25、US2-26、US2-34、US2-35、US2-37、US2-41、US2-42、US2-43、US2-50、US2-51 |
| FR-006 | US1-07、US1-08、US1-09、US1-35、US1-39、US2-24、US2-25、US2-26、US2-49、US2-50、US2-51 |
| FR-007 | US1-28、US1-29 |
| FR-008 | US2-02、US2-03、US2-04、US2-05、US2-18、US2-19、US2-20、US2-29、US2-30、US2-31、US2-32、US2-45、US2-46、US2-47 |
| FR-009 | US2-07、US2-08、US2-09、US2-17、US2-27、US2-34、US2-35、US2-36、US2-44、US2-52、US2-56、US3-13 |
| FR-010 | US2-01、US2-02、US2-03、US2-09、US2-10、US2-11、US2-12、US2-13、US2-14、US2-15、US2-16、US2-17、US2-18、US2-19、US2-20、US2-21、US2-22、US2-23、US2-24、US2-25、US2-26、US2-27、US2-28、US2-29、US2-30、US2-36、US2-37、US2-38、US2-39、US2-40、US2-41、US2-42、US2-43、US2-44、US2-45、US2-46、US2-47、US2-48、US2-49、US2-50、US2-51、US2-52、US2-55、US2-56、US3-11、US3-12、US3-13、US3-14、US3-15、US3-16、US3-17、US3-18 |
| FR-011 | US2-01、US2-27、US2-28、US2-52、US2-53、US2-54、US2-55、US2-56、US3-19 |
| FR-012 | US3-01、US3-05、US3-07、US3-08、US3-09、US3-10、US3-11、US3-12、US3-13、US3-15、US3-17、US3-19、US3-20 |
| FR-013 | US3-02、US3-03、US3-04、US3-05、US3-06、US3-14、US3-20、US3-21、US3-22 |
| FR-014 | US3-07、US3-23 |
| FR-015 | US1-01、US1-04、US1-06、US1-07、US1-08、US1-09、US2-01、US2-02、US2-24、US2-28、US2-29、US2-49、US2-55、US2-56、US3-01、US3-08、US3-09、US3-19、US3-20 |
| FR-016 | US1-05、US1-10、US1-11、US1-12、US1-15、US1-16、US1-17、US1-18、US1-19、US1-20、US1-21、US1-22、US1-23、US1-24、US1-25、US1-26、US1-35、US1-36、US1-37、US1-38、US2-04、US2-05、US2-06、US2-11、US2-12、US2-13、US2-14、US2-15、US2-16、US2-18、US2-19、US2-20、US2-21、US2-22、US2-24、US2-25、US2-26、US2-31、US2-32、US2-33、US2-38、US2-39、US2-40、US2-41、US2-42、US2-43、US2-45、US2-46、US2-47、US2-48、US2-49、US2-50、US2-51、US2-53、US2-54、US3-02、US3-03、US3-08、US3-09、US3-10、US3-14、US3-15、US3-16、US3-18 |
| FR-017 | US1-49、US1-50 |
| FR-018 | US1-51 |
| NFR-001 | US1-39 |
| SC-001 | US1-39 |
| SC-002 | US1-39 |
| SC-003 | US1-24 |
| SC-004 | US2-01、US2-28、US2-55、US2-56、US3-19 |
| SC-005 | US3-02、US3-20 |
| US1-1 | US1-02、US1-11、US1-39 |
| US1-2 | US1-13、US1-14、US1-15、US1-29、US1-40、US1-41 |
| US1-3 | US1-03、US1-04、US1-22、US1-39 |
| US1-4 | US1-39、US1-47 |
| US1-5 | US1-30、US1-31、US1-32、US1-33、US1-34、US1-35、US1-42、US1-43、US1-44、US1-45、US1-46 |
| US1-6 | US1-07、US1-08、US1-09、US1-39 |
| US1-7 | US1-28、US1-29 |
| US1-8 | US1-49、US1-50、US1-51 |
| US2-1 | US2-02、US2-29 |
| US2-2 | US2-08、US2-35、US2-56 |
| US2-3 | US2-01、US2-27、US2-28、US2-52、US2-53、US2-54、US2-55、US2-56 |
| US2-4 | US2-11、US2-12、US2-13、US2-22、US2-23、US2-24、US2-38、US2-39、US2-40、US2-49、US2-56 |
| US3-1 | US3-20 |
| US3-2 | US3-02、US3-03、US3-04、US3-06、US3-20、US3-21、US3-22 |
| US3-3 | US3-07、US3-23 |

跨故事驗收情境 1 由 US2-55 同庫續回原席、棋步及手數，US3-19 同庫確認終局、訊息與順序。跨故事驗收情境 2 由 US1-12、US1-15、US1-22、US1-23、US1-24、US1-36、US2-31、US2-49、US3-03 及 US3-08 保護無權、重播、重疊與終局唯一的效果。

- 只有 Chromium 直接量測 NFR-001、SC-002，後端的回應時間不能代表對頁呈現時點。FR-017、FR-018 與 US1-8 的操作、樣式依使用者畫面取證。
- SC-003、收據鍵競爭、時鐘邊界及首讀交易效果由後端驗證，畫面缺乏獨立的持久化與寫入方證據。US2 的瀏覽器旅程仍有暫停／續局與確定結果；US3 的瀏覽器旅程仍有房內外顯示及原頁重整。

## 風險與未涵蓋

| 範圍 | 目前可規劃的證據 | 證據缺口 |
| --- | --- | --- |
| C41～C44、C50、C51、C56、C58、C62 | 原輪次與原身分由 Store.play 固定；第一次用唯讀席局棋確認。HTTP 保留實際傳輸及授權。 | OnlineRoom.play／evaluate 缺少完整資格、收據及交易；finish 可另指定結果；同步、前景輪詢與 assessRooms 均可能先寫入。Store 公開命令只有宣告，實作後要核對每個時間分支是否以該次命令保存。 |
| C38～C40、C52、C53、C57、C59 | Store.leave 使用原憑證摘要及指定時間；先讀結果與有效席，才用對頁確認畫面。 | OnlineRoom.resign 無法覆蓋期限、退席與保存。HTTP 排程或同步可能先完成裁定。已退席的 lastSeenAt 無公開有效席讀回，C52/認輸退席者的舊值無法由 members 單獨驗證。 |
| C45、C49、C54、C55、C61、C84 | Store.sync 在無排程環境中安排首筆原席同步與唯讀；HTTP 保留授權與回傳快照。 | OnlineRoom.checkIn 只涵蓋領域轉換；assessRooms 能先裁定但不能代席返回。Clock 注入與應用實際接線待實作查證。 |
| C60、C85 | 獨立呼叫 Store.assessRooms，逐次確認保存裁定與在線時間，與玩家請求切隔。 | OnlineRoom.evaluate 只做計算。參考排程器宣告每秒觸發，啟用與時計接線待實作檢查。C85 首次確定無終局且未續期；若要獨立證明無請求時的已儲存房態為 paused，仍缺唯讀房態入口，後續 sync 本身會寫入。 |
| C74～C79，特別是 C76～C78 | POST messages 驗證原資格、接受／拒絕、訊息效果；GET 及 Store 讀取直接確認可觀測狀態。 | 沒有公開且已確認的聊天 Service／Store；GET 只讀、領域方法缺聊天交易。即使凍結時計，後端 assessRooms 仍可能先保存。發訊案例首讀確認可見裁定，不足以辨識寫入者。須確認 HTTP 排程控制或取得可獨立觀測的寫入順序，方可歸因至該次 POST。 |
| C63 | US1-21、US1-24、US1-25 保護已可公開觀測的收據競爭、重送與原子效果。 | 缺少介於棋步與收據間的公開故障入口，未能規劃故障時的成對回滾。 |
| C64 | US2-22、US2-23 保護正常評估的結果、不續期與反覆評估。 | 缺少可重現的定時評估交易故障入口，未能規劃故障後重新評估的回滾證據。 |
| C09、C82 | HTTP 與受影響房的唯讀資料保護收據區分及副作用。 | 尚需確認完整 Service／Store 接線，摘錄只有方法宣告與唯讀實作。 |
| C34、C35 | 在公開同步回應送達後直接讀已呈現的盤面；觀測期間控制其他更新。 | 沒有已知具名的前端同步匯出；需等實作建立可安排公開回應交付的驗收環境。 |
| C36、C37 | 驗證模式入口、合法輪替、指定樣式及可操作欄。 | 既有 AI 策略缺乏原始程式或既有規則細節，策略本身未涵蓋。 |
| 錯誤回覆與畫面提示 | 合約和 UI 有明文的錯誤碼、訊息與畫面字串依原文驗證。 | C25 的競速輸家、C48a 的暫離席加入拒絕保留可觀測拒絕與無副作用，合約缺少該前提下的唯一拒絕碼。一般錯誤 message 只要求使用者可理解的繁中，沒有指定原文時不做字串相等。 |
| 指令與環境 | 規劃依研究所列 Maven 及 Playwright 命令、測試環境公開宣告。 | 隔離根沒有可執行產品；前端參考 package.json 尚無驗收 script。案例均為規劃，實作後才能取得執行證據。 |

[公開規則摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java.txt) · [公開服務摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java.txt) · [公開 Store 摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt) · [定時處理參考](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java) · [選案限制](selected.md)
