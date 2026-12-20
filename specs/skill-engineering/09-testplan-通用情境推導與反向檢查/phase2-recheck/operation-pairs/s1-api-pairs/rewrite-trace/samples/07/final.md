# 測試計劃：四子棋線上雙人對戰

本規劃依據 project/specs/001-connect-four-online/ 的 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。來源及執行命令中的其餘專案路徑以 project/ 為根。下列測試為待實作規劃。

## 測試範疇

- 納入：FR-001～FR-018、NFR-001、SC-001～SC-005。
- 不納入：公開配對、會員、排行、對戰技能、線上再戰與單方重開、跨裝置接管、歷史對局清單，依 spec.md 的 Out of Scope。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1/O5、§4–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3 O2、§4–5 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom/joinRoom/markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove/GameSnapshot | US1 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom/leaveRoom/RoomSnapshot | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage/listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端 |

## 測試組

| 測試組 | 介面 | 層級、工具與位置 | 執行命令 |
| --- | --- | --- | --- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4、JaCoCo，connect-four/backend/src/test/java | mvn -f connect-four/backend/pom.xml verify |
| 前端 | F1、F2、F3、F4 | Node test runner 及 Playwright Chromium，connect-four/frontend/tests | npm --prefix connect-four/frontend test；npm --prefix connect-four/frontend run test:e2e |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房間、座位與棋局入口 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已驗證的入房、準備、行棋與同步 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用雙席棋局、重啟續局與期限情境 |

## 測試資料與環境

### 環境

- **資料庫**：以空白 MySQL 8.4 容器 connect_four_test 執行 Flyway，每案使用新資料庫。重啟案只重啟服務，沿用該案容器。
- **時間**：後端固定 T=2026-12-13T00:00:00Z，T+n 是之後 n 秒，微秒精度。每案按指定時間推進。雙頁速度案使用真實單調時間及無額外網路延遲的本機前景頁面。
- **先手**：固定小明（紅）先手；先手分組另測小華（黃）分支。
- **身分**：小明、小華、小美、小安各用獨立高熵 Bearer 或瀏覽器分頁。對應 tokenHash 經各自憑證計算。新操作使用不同格式合法 UUID，重送使用已送的 UUID 與同一 body。重啟保留原頁憑證。房碼、房間／席位／棋局 ID 取首份成功回應；Store 建立時的 ID 由測試呼叫者預先產生。
- **直接資料邊界**：按 research.md §3–4 使用 MySQL 連線建構 OnlineRoomStore；獨立 Store 案不啟動 HTTP context。以 research.md §3–4 的測試環境啟動容器並套用同一遷移，直接透過其 JDBC 連線建立 Store；每案只保留該 Store 呼叫者，另用獨立連線首讀。HTTP 整合的 online context 註冊 Clock 與先手來源；參考排程每次結束後延遲 1000 毫秒再次執行，現有環境未證明可以停用、阻擋或確認其交易次序。
- **瀏覽器**：本機測試埠 8194、5194，Chromium 分開的 BrowserContext，雙頁從模式選單開始。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| Store 等候雙席 | 小明紅、小華黃 | T 透過 registerRoom 建房及 joinRoom，以原憑證摘要與新操作 UUID | US1 DB-01 之後 |
| Store 空局 | Store 等候雙席，紅先 | T 以兩個原身分 ready，首手選紅 | US1 DB-02 之後 |
| HTTP 單席 | 小明建房 | T POST /api/online/rooms，nickname=小明 | US1 BE-01 之後 |
| HTTP 雙席 | 小明和小華 | HTTP 單席，T 小華 POST /api/online/rooms/join，nickname=小華，code=原房碼 | US1 BE-02 之後 |
| HTTP 空局 | 兩人已準備、小明先手 | HTTP 雙席，T 各 POST /api/online/rooms/{roomId}/ready | US1 BE-03 之後 |
| HTTP 一手 | 首手小明下第 1 欄，小華下一手 | HTTP 空局，T 小明 POST /api/online/rooms/{roomId}/moves，gameId=開局所得、turnNumber=1、columnNumber=1，保留原 HTTP 狀態及收據 | US1 BE-05 之後 |
| Store 一手 | 小明首手第 1 欄，小華下一手 | Store 空局，T 原紅席 Store.play，棋局 ID 取 ready 結果、手數 1、欄 1 | US1 DB-03 之後 |
| 瀏覽器雙席空局 | 小明紅先、小華黃、同房空盤 | 各自在獨立前景頁選「線上雙人」；小明輸入暱稱後點「建立房間」；小華輸入原房碼和暱稱後點「加入房間」；兩席點「準備」，確認同一局空盤 | US1 AJ-01 之後 |
| HTTP 有訊息 | HTTP 一手，小明已送「你好」 | T 以原紅席 POST /api/online/rooms/{roomId}/messages，messageText=你好，保留原發訊 UUID、狀態和收據 | US3 BE-35 之後 |

## 測試案例

### 比對方式

數值、字串、空值與布林逐值相等。棋盤按頂列至底列、每列由左至右逐格比較；落點列號自底列 1 起算。列表按指定順序逐項相等。收據按合約欄位比較，快照另行比較；必須不變比較輸入前已觀察的指定欄位。未顯示或回應不含指查無該文字、元素或資料。次序依指定可觀測事件，門檻含等號；「只有」及「恰好」比對完整集合或指定總數，HTTP 錯誤碼與 Error.code 逐值相等。畫面樣式比對計算值，將十六進位色值換算成等值 RGB，字族按順序比對。下文 HTTP 寫入均帶上述 operationId；落子帶開局 gameId 及指定 turnNumber、columnNumber，準備與離開 body 只含 operationId。HTTP 簡寫 create 為 POST /api/online/rooms、join 為 POST /api/online/rooms/join；ready、moves、sync、leave、messages 是 /api/online/rooms/{roomId}/ 下同名路徑，除明列 GET messages 外均 POST。Store 的命令附相同語意的 requestHash、tokenHash、ID 與時間。

### US1 與朋友從建房玩到終局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 | 最早可用 |
| --- | --- | --- | --- | --- |
| OnlineRoomStore.registerRoom/joinRoom/members；ready/savedGame；play/moves（research.md §3） | D1、D2 | 真 MySQL 席位唯一、開局、持久棋步與回滾 | HTTP 授權接線、畫面 | DB-01～03 |
| OnlineRoom.play/snapshot（research.md §3） | B2 | 重力與連四判定 | 交易、授權、畫面 | BE-08 |
| POST rooms、join、ready、moves、sync、leave（OpenAPI） | B1、B2、B3 | HTTP 權限與命令契約、收據及當前快照 | 首寫來源須另取證，不能驗 DOM | BE-01～07 |
| 模式選單、等候、棋盤（UI §3–5） | F1、F2 | 模式可用、回合、結果、版面、舊回應與延遲 | 不證明交易歸因 | AJ-01 及其後前端案例 |

#### DB-01 最後一席只能分配一次

- **類型**：TDD Slice
- **介面／seam**：D1／Store.registerRoom、joinRoom、members
- **意圖**：防止最後一席被重複分配
- **前置條件**：環境「資料庫」「時間」「身分」
- **輸入**：T 使用 registerRoom 以小明建房，之後小華、小安各以不同憑證與 operationId 同時對原碼 joinRoom
- **觀測通道**：兩次結果與第一次 members
- **預期輸出**：只有一人取得黃席；members 只有小明及成功加入者
- **必須不變**：小明的紅席與暱稱
- **預期 Red**：兩次均成功分配，或首讀出現第三個有效成員
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### DB-02 同一棋局只保存一次

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready、savedGame
- **意圖**：防止重送準備重建空局
- **前置條件**：Fixture「Store 等候雙席」
- **輸入**：T 小明 ready，接著小華以同鍵同輸入並行送兩次 ready；兩組各固定抽籤紅及黃
- **觀測通道**：ready 和首次 savedGame，不經 sync
- **預期輸出**：同組只有一個棋局 ID，先手是指定席位，棋步空；黃先組先手為小華
- **必須不變**：雙方原席
- **預期 Red**：重送產生不同棋局 ID
- **需求依據**：FR-003、FR-015、FR-016、US1-3

#### DB-03 重送同一落子只寫一手

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.play、moves、savedGame
- **意圖**：防止同一操作重複保存棋步
- **前置條件**：Fixture「Store 空局」
- **輸入**：T 小明同鍵同本文並行送第 1 手第 1 欄兩次
- **觀測通道**：play 結果；立即 moves、savedGame
- **預期輸出**：兩次回原棋步；保存清單只有第 1 手第 1 欄；小華下一手
- **必須不變**：棋局 ID、先手及 in_progress
- **預期 Red**：出現第二手或不同收據棋步
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建房重取原席

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止首次成功回應遺失後重建房
- **前置條件**：環境「資料庫」「身分」
- **輸入**：小明送 nickname=小明，丟棄首次回應的客戶端交付，再用原鍵及本文重送
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：均 201，原收據、房碼、房與小明席 ID 相同；初次只有一席
- **必須不變**：重送前已取得的房碼、房 ID 與小明席 ID
- **預期 Red**：重送取得另一個房碼或新席
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 只能使用可用席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止滿房仍准入
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小華以原碼與暱稱小華加入，再以同鍵重送；小美以原碼和暱稱小美發新請求
- **觀測通道**：HTTP 回應與 members
- **預期輸出**：小華兩次 201 且同收據及席位；小美 409 ROOM_FULL
- **必須不變**：房碼與小明、小華的原席
- **預期 Red**：小美得到 201 或小華重送改席
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 第二席準備開局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／ready、savedGame
- **意圖**：防止重複準備改寫開局
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小明按原席 ready；小華 ready 後原鍵重送，再以新鍵送準備
- **觀測通道**：每次 HTTP 回應及各自隨後的 savedGame
- **預期輸出**：第一席準備後 game=null，第二席準備後 playing、空盤、一局、紅先；同鍵重播原收據；同鍵與新鍵完成後各首讀仍為同一局
- **必須不變**：從第二席首次準備起，重送前後 game.id、firstMemberId 與 moveCount=0
- **預期 Red**：重送後 game.id 改變
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 同鍵異動作拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／create、join
- **意圖**：防止同一操作 ID 被當作新操作
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小華重用 join 的原鍵改 nickname=小安；小明重用 create 的原鍵改為 join 原碼、nickname=小明
- **觀測通道**：HTTP 回應及 members
- **預期輸出**：兩例各 409 OPERATION_CONFLICT
- **必須不變**：兩原席的暱稱與席位
- **預期 Red**：回應接受改動或誤重播另一請求
- **需求依據**：FR-016

#### BE-05 確認落子依重力且換手

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／moves、sync、savedGame
- **意圖**：防止合法棋步落在錯列
- **前置條件**：Fixture「HTTP 空局」；各操作固定在 T，不跨在線界線
- **輸入**：小明第 1 手第 1 欄；首讀保存值後兩席 sync；小華第 2 手仍第 1 欄，再首讀後兩席 sync
- **觀測通道**：回應、首次 savedGame、雙方快照
- **預期輸出**：200，首手紅在欄1列1，第二手黃在欄1列2；各手 moveCount=1/2 且換到下一席，雙方值一致
- **必須不變**：game.id、firstMemberId 及已落棋子的落點
- **預期 Red**：第一手懸空或第二手覆蓋第一手
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-06 離開等候房清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／leave、members
- **意圖**：防止候補者帶入已準備歷史
- **前置條件**：Fixture「HTTP 雙席」；小明 ready
- **輸入**：小華 leave；先讀 members；小美用原碼、暱稱小美 join
- **觀測通道**：各 HTTP 回應及首讀 members
- **預期輸出**：200；首讀只剩小明且 ready=false；小美 201，雙方未準備且 game=null，原房碼與小明席保留
- **必須不變**：原房碼與小明席
- **預期 Red**：小明仍 ready 或補位即開局
- **需求依據**：FR-007、US1-7

#### BE-07 空房關閉後舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止已關閉的房碼再准入
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小明 leave 並同鍵重送，小美以舊碼及暱稱小美 join
- **觀測通道**：HTTP 回應、members
- **預期輸出**：離開兩次 200 且同收據、room=null；小美 404 ROOM_NOT_FOUND
- **必須不變**：重送前後有效席位皆空
- **預期 Red**：小美 201 或離房重送可讀房狀態
- **需求依據**：FR-002、FR-007、FR-016、US1-2、US1-7

#### BE-08 四個方向的直線判勝

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止合法連四被漏判
- **前置條件**：環境「先手」「身分」；OnlineRoom 以空欄序列、紅先建構
- **輸入**：交替從第 1 手起送欄序列：直 1,2,1,2,1,2,1；橫 1,7,2,7,3,6,4；斜 1,2,2,3,4,3,3,4,5,4,4；反斜將該序列各欄以 8 減原欄
- **觀測通道**：每手 snapshot
- **預期輸出**：末手前 in_progress；末手 connect_four、winnerMemberId=小明、下一手兩欄位為 null
- **必須不變**：此前各棋子位置
- **預期 Red**：任一方向完成後仍 in_progress
- **需求依據**：FR-006、US1-6

#### BE-09 滿盤無連四才和局

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止滿盤無勝方時仍可落子
- **前置條件**：環境「先手」；空盤紅先
- **輸入**：交替送欄 7,7,4,5,7,6,4,2,3,2,5,7,6,2,1,3,5,4,2,7,3,1,3,4,5,2,6,7,4,5,1,2,1,6,4,6,6,1,1,3,5,3，手數 1～42
- **觀測通道**：每手 snapshot
- **預期輸出**：第 41 手 in_progress；42 手 draw、winnerMemberId=null、下一手欄位均 null
- **必須不變**：前 41 顆的落點
- **預期 Red**：42 手仍 in_progress
- **需求依據**：FR-006、US1-6

#### BE-10 滿盤最後一手連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止最後一手連四被滿盤覆蓋
- **前置條件**：環境「先手」；空盤紅先
- **輸入**：交替送欄 6,2,6,2,1,5,1,4,2,2,6,7,7,6,7,7,2,2,5,5,6,5,5,1,1,1,7,4,5,1,4,6,4,7,3,4,3,4,3,3,3,3，手數 1～42
- **觀測通道**：每手 snapshot
- **預期輸出**：第 41 手 in_progress；第 42 手黃方第 3 欄第 6 列落子，connect_four、winnerMemberId=小華
- **必須不變**：前 41 顆的落點
- **預期 Red**：回傳 draw
- **需求依據**：FR-006、US1-6

#### BE-11 錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止錯誤玩家改變已確認棋局
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：小華送第 1 手第 1 欄
- **觀測通道**：HTTP 回應；不經 sync，立即以 savedGame/moves 查已提交結果
- **預期輸出**：409 WRONG_TURN
- **必須不變**：棋局 ID、棋步順序和落點、結果及勝方
- **預期 Red**：拒絕回應正確但首讀多一手，或終局被改寫
- **需求依據**：FR-005、US1-5

#### BE-12 過時手數

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止過時手數改變已確認棋局
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小華送第 1 手第 2 欄
- **觀測通道**：HTTP 回應；不經 sync，立即以 savedGame/moves 查已提交結果
- **預期輸出**：409 STALE_TURN
- **必須不變**：棋局 ID、棋步順序和落點、結果及勝方
- **預期 Red**：拒絕回應正確但首讀多一手，或終局被改寫
- **需求依據**：FR-005、US1-5

#### BE-13 滿欄落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止滿欄落子改變已確認棋局
- **前置條件**：Fixture「HTTP 空局」；雙席交替第 1～6 手皆第 3 欄，首讀確認該欄已滿
- **輸入**：小明送第 7 手第 3 欄
- **觀測通道**：HTTP 回應；不經 sync，立即以 savedGame/moves 查已提交結果
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：棋局 ID、棋步順序和落點、結果及勝方
- **預期 Red**：拒絕回應正確但首讀多一手，或終局被改寫
- **需求依據**：FR-005、US1-5

#### BE-14 越界落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止越界落子改變已確認棋局
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：小明送第 1 手第 0 欄及第 8 欄，各用新局樣本
- **觀測通道**：HTTP 回應；不經 sync，立即以 savedGame/moves 查已提交結果
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：棋局 ID、棋步順序和落點、結果及勝方
- **預期 Red**：拒絕回應正確但首讀多一手，或終局被改寫
- **需求依據**：FR-005、US1-5

#### BE-15 終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止終局後落子改變已確認棋局
- **前置條件**：Fixture「HTTP 空局」；雙席交替第 1～7 手欄 1,2,1,2,1,2,1 已裁定紅勝
- **輸入**：小華送第 8 手第 2 欄
- **觀測通道**：HTTP 回應；不經 sync，立即以 savedGame/moves 查已提交結果
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：棋局 ID、棋步順序和落點、結果及勝方
- **預期 Red**：拒絕回應正確但首讀多一手，或終局被改寫
- **需求依據**：FR-005、US1-5

#### BE-16 房外落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止房外落子改變已確認棋局
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：小美以有效房外憑證送此局第 1 手第 1 欄
- **觀測通道**：HTTP 回應；不經 sync，立即以 savedGame/moves 查已提交結果
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：棋局 ID、棋步順序和落點、結果及勝方
- **預期 Red**：拒絕回應正確但首讀多一手，或終局被改寫
- **需求依據**：FR-005、US1-5、FR-016

#### BE-17 不同鍵不能提交同一手兩次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止不同 operationId 規避手數檢查
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：小明以兩個不同鍵並行送同一局第 1 手第 1 欄
- **觀測通道**：兩次回應，首次 savedGame 及雙席後續 sync
- **預期輸出**：恰好一個 200；另一請求拒絕；只增加紅棋一顆、moveCount=1，輪小華
- **必須不變**：原棋局 ID、先手與未下棋欄
- **預期 Red**：兩次 200 或儲存兩手
- **需求依據**：FR-005、FR-016、SC-003

#### AJ-01 建房到七手紅方直勝

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、等候與棋盤
- **意圖**：防止兩個分頁無法共用同一局
- **前置條件**：環境「瀏覽器」「先手」
- **輸入**：
  1. 小明選「線上雙人」，輸入「小明」，點「建立房間」；小華在獨立頁選同模式、輸入「小華」及原房碼並點「加入房間」。
  2. 兩人點「準備」。
  3. 兩頁交替點欄 1,2,1,2,1,2,1，每手確認後再出下一手。
- **觀測通道**：兩頁的等候區、棋盤、手數、回合、可用欄和結果
- **預期輸出**：
  1. 兩頁同房碼各有紅小明與黃小華。
  2. 兩頁同空盤，同為小明先手。
  3. 每手同棋盤與手數，只有當前席能下；末手紅方第 1 欄列 1～4、黃第 2 欄列 1～3，兩頁「小明獲勝」，欄均停用。
- **必須不變**：各自原席及房碼
- **預期 Red**：末手兩頁勝方不一致
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-01 較舊版本不能回退棋局

- **類型**：TDD Slice
- **介面／seam**：F2／對局畫面
- **意圖**：防止晚到回應覆蓋已確認棋步
- **前置條件**：Fixture「瀏覽器雙席空局」
- **輸入**：保存同房空盤的同步回應；小明點第 1 欄；兩頁顯示較新版本後交付先前保留的舊回應，至首次呈現檢查前不交付其他回應
- **觀測通道**：在舊回應交付後的首次呈現讀兩頁棋盤、手數、回合及欄位可用性
- **預期輸出**：兩頁維持紅棋欄1列1、手數1，小華「輪到你了」
- **必須不變**：新版本已顯示的棋盤、手數與回合
- **預期 Red**：畫面變回空盤或紅方回合
- **需求依據**：FR-004、US1-4

#### FE-02 同機與人機入口可用

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止新增線上模式使原有玩法無法操作
- **前置條件**：環境「瀏覽器」
- **輸入**：在「同機雙人」依次選欄 1、2；回模式選單，選「人機對戰」並選欄 1
- **觀測通道**：模式與棋盤
- **預期輸出**：同機紅黃各一顆；人機顯示玩家和電腦席，電腦行棋時禁止再次輸入，完成電腦合法回應後可繼續
- **必須不變**：無；依序開啟兩個獨立棋局，驗證其各自的操作結果
- **預期 Red**：人機局無法完成一輪
- **需求依據**：FR-017、US1-8

#### FE-03 線上棋盤沿用指定視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／對局畫面
- **意圖**：防止線上模式缺少指定棋色識別
- **前置條件**：Fixture「瀏覽器雙席空局」
- **輸入**：兩席分別點欄 1、2
- **觀測通道**：頁面計算樣式和棋子位置
- **預期輸出**：背景 #0B1630，紅 #F76472，黃 #FFD15C，字族 system-ui, -apple-system, BlinkMacSystemFont, sans-serif
- **必須不變**：兩席及棋步識別
- **預期 Red**：紅黃棋使用相同色值
- **需求依據**：FR-018、US1-8

#### FE-04 兩秒內見到已確認的一手

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙頁畫面與 moves 成功回應
- **意圖**：防止對手看到落子及新回合超過兩秒
- **前置條件**：環境「時間」；Fixture「瀏覽器雙席空局」，兩前景頁均已連線
- **輸入**：小明下第 1 欄；以同一測量時鐘記錄伺服器成功回應抵達起始頁及對手頁顯示棋步和新回合時刻
- **觀測通道**：成功落子回應，對手頁畫面
- **預期輸出**：對手欄1列1為紅、手數1且顯示「輪到你了」，自確認起在 2 秒內完成
- **必須不變**：原房碼、雙方原席
- **預期 Red**：2 秒時對手頁仍為手數0或未換回合
- **需求依據**：FR-004、NFR-001、SC-002、US1-4

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 | 最早可用 |
| --- | --- | --- | --- | --- |
| OnlineRoomStore.members、moves、savedGame（research.md §3 SELECT 摘錄） | D1、D2、D3 | 首次只讀事件證據、席位、棋步、裁定、最後在線 | 不執行同步與裁定 | DB-01～03 |
| OnlineRoomStore.sync、play、leave、assessRooms（research.md §3–4） | D2、D3、B3 | 各原角色的交易入口及獨立定時評估候選 | HTTP 映射、UI、排程實際啟用 | DB-04～18 |
| OnlineRoom.evaluate/checkIn/away/expired/resign/snapshot（research.md §3） | B2、B3 | 基於時間的判定與領域狀態 | 持久性、完整授權與 HTTP | BE-31 |
| POST sync/moves/leave（OpenAPI）；房內離房及重整（UI §3 O3、§4） | B2、B3、F3 | 實際原憑證與畫面、鎖盤、期限回應 | online context 的排程可能先保存裁定 | BE-18、AJ-02 |

時間樣本均從 T 累算，原棋步在 T 保存。表示在線的 T+26 同步是小華；等待樣本改成小華最後確認 T+10。每案指定的最後確認完成後，只發該案明列的請求。

同房可能改寫裁定的公開候選及其取證範圍（research.md §2–4、plan.md「系統介面盤點」、OpenAPI 各操作說明）：

- UI 每秒 POST sync，離房走 POST leave，點欄走 POST moves。HTTP 下的公開 Service.sync/play/leave 各接受同一原 Bearer 並保留對象、資格與操作輸入，但參考摘錄未證明可組出等同正式授權及交易且無排程的服務，因此保留原 HTTP 與 AJ-02。Service.create/join/ready 及其 HTTP／Store 准入入口以建立或準備為主，不能代替指定原席的同步、落子或離席。其成功操作的逾期重播另受 FR-016 約束。
- Store.sync/play/leave 分別接收同一席位的 tokenHash 與同一房；play、leave 保留原鍵、請求摘要與操作參數。獨立 Store 能用固定時間及單一呼叫者隔離交易，以 members、moves、savedGame 從新連線首讀；其證據涵蓋下表的保存、席位、棋步與續期效果。HTTP 負責 Bearer 識別、實際路由、回應碼與收據／快照欄位。OnlineRoom.evaluate/checkIn 只驗時間判定；play/resign/finish 可改領域結果，但無席位認證、交易或持久提交；snapshot、away、expired 只讀或計算。
- 背景定時回呼會透過服務觸發評估；公開 Store.assessRooms(Clock) 可隔離執行相同房間評估並首讀已提交結果（DB-05、DB-06）。它沒有玩家身分、無法續期、下棋、離席或重播；若先執行會代寫逾時或作廢。其他席的 sync 也可能代寫或更新自己的在線時間；合法離房能另立認輸，合法落子能寫入棋步或連四。POST messages 也適用合約的期限裁定，但不能替代這些原操作。GET messages 只讀聊天；Store.members/moves/savedGame 可取證，沒有觸發裁定的效果。Store.createGame/addMove 是直接資料操作，沒有原操作者與完整裁定資格。

| 情境及原入口 | 可能掩蓋的錯誤 | 等價保存證據及首次有效讀取 |
| --- | --- | --- |
| BE-18 小明有效主動離開 | 定時評估不能釋席或替這個仍在線的角色判認輸；後續重播可能掩蓋首次漏寫 | 原 HTTP 後先讀 resignation、小華勝及小明席已釋出，再重播 |
| BE-19、BE-26 小華當前手暫停拒絕 | 顯示暫停但寫入棋步或變更期限；後續 sync 能改在線基準 | 原 HTTP 拒絕後先讀棋步與最後在線，BE-26 的 DB-14 另檢查滿 30 秒待返回時的提交結果。排程不能補寫或刪去落子 |
| BE-20 小明於期限前返回 | 另一席輪詢可能讓房看似已恢復，無法替小明寫入其原席時間 | 原 HTTP 與 members 比對小明精確最後在線；DB-10 固定相同角色與微秒界線 |
| BE-21 已到期小明同步 | 排程先判小華勝可掩蓋 sync 漏裁定；第二次 sync 可補寫 | DB-11 同一原紅席及小華 T+26，首次 sync 後直接讀終局及未續期，再重試 |
| BE-22 到期小明送原本合法的新手 | 排程可代寫 timeout，拒絕交易可能先回滾 | DB-08 同為紅先空盤，原紅席新鍵，拒絕後首讀 timeout 與空棋步 |
| BE-23 到期小明新離房 | 排程可代寫 timeout；拒絕可能錯釋席 | DB-12 同一原紅席，以新鍵離房後首讀 timeout、未續期及紅席 |
| BE-24 小華在線且為當前手 | 排程可先裁定，掩蓋合法角色的落子入口漏裁定 | DB-13 同一原黃席、手數與時點，首讀 timeout 且仍只一手；DB-08 的已到期角色不抵用 |
| BE-25 小華在線且在界線離房 | 排程可先寫對自己有利的逾時勝，掩蓋 leave 先釋席才裁定 | DB-15 原黃席、無先前處理，到界線只離房，首讀終局與席位；DB-18 另驗在界線前已有認輸時，後續評估不可改判 |
| BE-27 小華尚可回來但暫離時離房 | 同步小華會使其返回取得逾時勝，或等至其到期被作廢；排程在原時點只能維持等待 | DB-07 只發黃席 leave，首讀 resignation、小明勝與只剩紅席；在線的 DB-15 不抵用 |
| BE-28 暫離小華在自己期限前同步 | 背景評估不能代替黃席返回；其他黃席輪詢能先返回並裁定 | DB-16 先讀紅席到期後仍 in_progress，再發唯一黃席同步，首讀 timeout、黃席續期、紅席未續期 |
| BE-29 到期小明在等待時同步 | 錯續期後僅看當時 paused 可能通過；T+40 的排程可代寫 void | DB-17 首次同步後直接讀未續期；T+40 單獨再同步後首讀 void |
| BE-30 到期小明重播成功棋步 | 即使提早回原收據，排程仍可代寫 timeout | DB-09 只重播原 Store.play，首讀 timeout、原棋步且未續期 |
| BE-32、AJ-02、FE-05 重啟／瀏覽器觀察 | 重啟後排程與兩頁輪詢可能先裁定；只等最終畫面會掩蓋初次錯誤 | BE-32、BE-33 重啟前後分別查看保存狀態，AJ-02 先等待後恢復或顯示裁定；保留瀏覽器與 HTTP，儲存歸因採上列同角色的獨立案 |

#### DB-04 同步才更新最後在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／Store.sync、members
- **意圖**：防止同步以外的行棋延長期限
- **前置條件**：Fixture「Store 空局」
- **輸入**：小明於 T+1 送第 1 手欄 1，讀取 members；於 T+2 以原紅席 sync，再讀 members
- **觀測通道**：兩次 SELECT 首讀及棋步回應
- **預期輸出**：落子後小明仍為 T；同步後小明為 T+2
- **必須不變**：小華的 T、棋步落點
- **預期 Red**：落子時 lastSeenAt 改為 T+1
- **需求依據**：FR-009、FR-010、FR-015

#### DB-05 排程補算依歷史時刻

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.assessRooms、savedGame、members
- **意圖**：防止延後評估用目前在線取代到期時在線
- **前置條件**：Fixture「Store 一手」；獨立 Store；小華各樣本於 T+26 原席 sync，首讀 in_progress
- **輸入**：獨立樣本分別只在 T+30、T+35、T+56 以各自固定 Clock 呼叫一次 assessRooms
- **觀測通道**：第一次呼叫完成立即 savedGame、members，不先 sync
- **預期輸出**：三樣本均保存 timeout、小華勝。T+30 時小華距確認僅 4 秒；T+35 處理時其已暫離，T+56 處理時兩席均到期
- **必須不變**：首手、雙方在線時間 T/T+26
- **預期 Red**：T+35 保持等待或 T+56 作廢
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-06 雙到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.assessRooms、savedGame
- **意圖**：防止兩席逾時時任選勝方
- **前置條件**：Fixture「Store 一手」；各樣本獨立 Store；小華末次同步分別為 T、T+10、T+25，小明均為 T
- **輸入**：三個樣本各於 T+30、T+40、T+55 首次且只呼叫一次 assessRooms，第三樣本在小明到期時小華剛好暫離 5 秒
- **觀測通道**：評估完成後馬上以新連線 savedGame、members
- **預期輸出**：兩樣本結果 void、勝方 null
- **必須不變**：原棋步、先手與各樣本兩席原確認時間
- **預期 Red**：保存 timeout 及任一勝方
- **需求依據**：FR-010、US2-4

#### DB-07 暫離未到期的玩家可直接認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members
- **意圖**：防止離房被當成恢復在線而判逾時
- **前置條件**：Fixture「Store 一手」；小華 T+10 原席 sync；獨立 Store 到 T+30，無先前終局
- **輸入**：小華以原認證摘要、不重送的 leave 操作 ID 於 T+30 離房
- **觀測通道**：leave 結果後，首次 savedGame 與 members
- **預期輸出**：棋局已保存 resignation，小明獲勝；小華席位已釋出
- **必須不變**：小明最後在線 T、首手
- **預期 Red**：小華成為逾時勝方或首讀仍為 in_progress
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1、US2-4

#### DB-08 拒絕到期落子仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、savedGame、moves、members
- **意圖**：防止拒絕分支回滾應保存的逾時結果
- **前置條件**：Fixture「Store 空局」；輪小明；小華於 T+26 以原席 sync
- **輸入**：T+30 由小明以原紅席摘要送第 1 手第 1 欄
- **觀測通道**：落子拒絕後首次 savedGame/moves/members
- **預期輸出**：落子未寫入，timeout 已保存且小華勝
- **必須不變**：小明最後確認 T、小華 T+26、空盤
- **預期 Red**：落子確遭拒，首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-09 重播舊棋步須先保存新裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.play、savedGame、members
- **意圖**：防止重播捷徑跳過應保存的裁定
- **前置條件**：Fixture「Store 一手」；獨立 Store，保留小明原 play 收據與輸入；小華 T+26 原席 sync，首讀尚未終局
- **輸入**：在兩個同前提獨立樣本，小明於 T+30 或 T+56 以同摘要、同鍵重送第 1 手第 1 欄。在 T+56 樣本，此前未做任何評估
- **觀測通道**：Store.play 結果與第一次 savedGame、members
- **預期輸出**：兩樣本均為原棋步收據，首讀均已保存 timeout、小華勝
- **必須不變**：落子仍只有一手，小明最後確認 T
- **預期 Red**：原收據正確，但首讀仍 in_progress，或延後樣本被改判 void
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 原席在期限前一微秒可返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members、moves
- **意圖**：防止未到期的原席被當成逾期
- **前置條件**：Fixture「Store 一手」；獨立 Store，無 HTTP context 或其他呼叫者；小華 T+28 同步，小明最後確認 T
- **輸入**：T+29.999999 以小明原 tokenHash 同步指定房一次
- **觀測通道**：命令完成（含拒絕）後立即用新連線 savedGame、members、moves，首讀前無其他命令
- **預期輸出**：原小明席，playing；members 小明為 T+29.999999
- **必須不變**：首手、先手及棋局 ID；小華最後確認 T+28，結果 in_progress
- **預期 Red**：紅席未更新在線時間，仍為 T
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-11 已到期的同步保存歷史勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members、moves
- **意圖**：防止已到期同步只讀到計算結果卻漏存
- **前置條件**：Fixture「Store 一手」；獨立 Store，無 HTTP context 或其他呼叫者；小華 T+26 同步；在首次命令前 savedGame 為 in_progress
- **輸入**：小明以原 tokenHash T+30 同步；完成首讀後 T+31 再同步並首讀
- **觀測通道**：命令完成（含拒絕）後立即用新連線 savedGame、members、moves，首讀前無其他命令
- **預期輸出**：兩次首讀皆為 timeout、小華勝
- **必須不變**：首手、先手及棋局 ID；雙席最後確認 T/T+26
- **預期 Red**：同步後首讀仍為 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 拒絕已到期離房仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.leave、savedGame、members、moves
- **意圖**：防止到期拒絕離房時丟失應提交的裁定
- **前置條件**：Fixture「Store 一手」；獨立 Store，無 HTTP context 或其他呼叫者；小華 T+26 同步；首讀已確認仍 in_progress
- **輸入**：小明於 T+30 以原 tokenHash、新 operationId 及其 leave 摘要呼叫離房
- **觀測通道**：命令完成（含拒絕）後立即用新連線 savedGame、members、moves，首讀前無其他命令
- **預期輸出**：新離房被拒，首讀 timeout、小華勝
- **必須不變**：首手、先手及棋局 ID；兩原席及其最後確認 T/T+26
- **預期 Red**：離房遭拒但首讀仍為 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 在線當前玩家落子前保存已生效裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、savedGame、members、moves
- **意圖**：防止對手已到期時拒絕落子卻漏存終局
- **前置條件**：Fixture「Store 一手」；獨立 Store，無 HTTP context 或其他呼叫者；小華 T+26 同步且輪到小華；首讀仍 in_progress
- **輸入**：小華於 T+30 以原 tokenHash、新鍵及本文摘要送此局第 2 手第 2 欄
- **觀測通道**：命令完成（含拒絕）後立即用新連線 savedGame、members、moves，首讀前無其他命令
- **預期輸出**：拒絕落子，首讀 timeout、小華勝，仍只有一手
- **必須不變**：首手、先手及棋局 ID；雙席最後確認 T/T+26
- **預期 Red**：落子遭拒且無新棋步，但首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-14 尚可重連的暫離者落子不能確認返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、savedGame、members、moves
- **意圖**：防止嘗試落子被當成返回並改變裁定
- **前置條件**：Fixture「Store 一手」；獨立 Store，無 HTTP context 或其他呼叫者；小華 T+10 同步且輪到小華
- **輸入**：小華於 T+30 以原 tokenHash、新鍵及摘要送此局第 2 手第 2 欄
- **觀測通道**：命令完成（含拒絕）後立即用新連線 savedGame、members、moves，首讀前無其他命令
- **預期輸出**：拒絕落子，首讀 in_progress、勝方空、一手
- **必須不變**：首手、先手及棋局 ID；雙席最後確認 T/T+10
- **預期 Red**：首讀 timeout 小華勝，或小華最後確認變為 T+30
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-15 在線勝方離房保留已生效裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.leave、savedGame、members、moves
- **意圖**：防止離房先判認輸蓋掉到期勝負
- **前置條件**：Fixture「Store 一手」；獨立 Store，無 HTTP context 或其他呼叫者；小華 T+26 同步；首讀仍 in_progress
- **輸入**：小華於 T+30 以原 tokenHash、新鍵及其 leave 摘要離房
- **觀測通道**：命令完成（含拒絕）後立即用新連線 savedGame、members、moves，首讀前無其他命令
- **預期輸出**：離房成功且有效席只剩小明；首讀 timeout、小華勝
- **必須不變**：首手、先手及棋局 ID；小明最後確認 T
- **預期 Red**：首讀 resignation、小明勝
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### DB-16 暫離的未到期玩家同步才取得逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members、moves
- **意圖**：防止未到期對手在返回前即被判勝，或返回沒有落實勝負
- **前置條件**：Fixture「Store 一手」；獨立 Store，無 HTTP context 或其他呼叫者；小華 T+10 同步
- **輸入**：小明 T+30 用原 tokenHash 同步並首讀；小華 T+39 用原 tokenHash 同步並首讀
- **觀測通道**：命令完成（含拒絕）後立即用新連線 savedGame、members、moves，首讀前無其他命令
- **預期輸出**：首次 paused、首讀 in_progress；第二次 finished、首讀 timeout、小華勝，黃席最後確認 T+39
- **必須不變**：首手、先手及棋局 ID；紅席最後確認 T
- **預期 Red**：首次已判小華勝，或第二次仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-17 等待中的逾期返回不延長期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members、moves
- **意圖**：防止到期但尚未裁定的原席被同步續期
- **前置條件**：Fixture「Store 一手」；獨立 Store，無 HTTP context 或其他呼叫者；小華 T+10 同步
- **輸入**：獨立樣本小明 T+30 或 T+30.000001 用原 tokenHash 同步並首讀；T+40 小明再同步並首讀
- **觀測通道**：命令完成（含拒絕）後立即用新連線 savedGame、members、moves，首讀前無其他命令
- **預期輸出**：首次 paused，首讀 in_progress；第二次首讀 void、勝方空
- **必須不變**：首手、先手及棋局 ID；雙席最後確認 T/T+10
- **預期 Red**：首次紅席最後確認變成呼叫時間，或第二次仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-18 先於到期的認輸不得被之後的評估改寫

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.leave、assessRooms、savedGame、members
- **意圖**：防止已落實的認輸被事後逾時改判
- **前置條件**：Fixture「Store 一手」；獨立 Store、小華 T+26 以原席 sync
- **輸入**：小華以原 tokenHash、新鍵於 T+29.999999 離房；首讀後才以 T+30 的 Clock 呼叫 assessRooms，再於 T+56 呼叫一次，每次完成先讀
- **觀測通道**：每個命令返回立即以新連線 savedGame、members，首讀前無其他命令
- **預期輸出**：離房後已保存 resignation、小明勝且黃席已釋出；後續兩次評估仍為同一終局
- **必須不變**：棋局 ID、先手、首手與小明最後確認 T；三次觀測的勝方相同
- **預期 Red**：第一次首讀是 resignation、小明勝，但評估後覆蓋為 timeout 或 void
- **需求依據**：FR-008、FR-010、FR-015、FR-016

#### BE-18 進行中離房裁定認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／leave、savedGame
- **意圖**：防止進行中離開無終局
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明 T+1 以新鍵 leave，再重送同鍵
- **觀測通道**：HTTP 回應先取；savedGame 與 members；其後重播
- **預期輸出**：首次 200；首讀已保存 resignation、小華勝且只有小華席有效；同鍵 200 原收據且 room=null
- **必須不變**：同一棋盤及首手；重送前後結果
- **預期 Red**：首次接受離房卻未保存勝方或未釋出小明席
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-19 剛滿五秒拒絕在線當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／moves、sync、savedGame
- **意圖**：防止暫離門檻差一個時鐘單位
- **前置條件**：Fixture「HTTP 一手」；小華於 T+4 sync、小明維持 T
- **輸入**：分獨立局於 T+4.999999、T+5、T+5.000001，小華送第 2 手欄 2
- **觀測通道**：HTTP 回應及首讀 savedGame、moves、members；然後小華 sync
- **預期輸出**：T+4.999999 為 200 且兩手；等於及超過皆 409 GAME_PAUSED，只有一手，後續 sync 為 paused
- **必須不變**：拒絕樣本的首手和 in_progress；首讀所有樣本的兩席最後確認 T/T+4
- **預期 Red**：等於 T+5 時落子仍寫入
- **需求依據**：FR-005、FR-009、US2-2

#### BE-20 原席在三十秒前可返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／sync、members
- **意圖**：防止排除最後一微秒內回來的原席
- **前置條件**：Fixture「HTTP 一手」；小華 T+28 sync
- **輸入**：T+29.999999 小明原憑證 sync，首讀 members
- **觀測通道**：HTTP 快照與 members
- **預期輸出**：200，playing，小明原席；小明最後在線 T+29.999999；小華仍為下一手
- **必須不變**：同房 ID、game.id、首手及小華最後在線 T+28
- **預期 Red**：回原席卻停在 paused 或縮短期限
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-21 逾期者同步僅能讀裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST sync、savedGame、members、moves
- **意圖**：防止逾期者同步重設自己的期限
- **前置條件**：Fixture「HTTP 一手」；小華 T+26 sync
- **輸入**：小明於 T+30 sync，再於 T+31 原憑證 sync
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：兩次 200、canAct=false、status=finished、game.result=timeout 且小華勝、messages=[]；兩次首讀均保存相同 timeout
- **必須不變**：既有棋步、先手及首讀兩席最後確認 T/T+26
- **預期 Red**：回應正確但首讀小明最後確認 T+30，或首讀仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-22 已到期的當前玩家落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST moves、savedGame、members、moves
- **意圖**：防止到期當前玩家的合法形狀落子改變空盤
- **前置條件**：Fixture「HTTP 空局」；小明是下一手，小華 T+26 sync
- **輸入**：小明 T+30 送第 1 手欄 1
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝、零手
- **必須不變**：先手小明、零手及兩席最後確認 T/T+26
- **預期 Red**：403 但首讀多一手，或 timeout 尚未保存
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-23 逾期者離房遭拒但保存裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST leave、savedGame、members、moves
- **意圖**：防止逾期離房遭拒仍釋出原席
- **前置條件**：Fixture「HTTP 一手」；小華 T+26 sync
- **輸入**：小明 T+30 發新 leave
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝；兩席仍有效
- **必須不變**：原兩席、先手、首手與 T/T+26
- **預期 Red**：403 但小明席消失，或首讀仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-24 在線者落子前須落實對手逾時

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST moves、savedGame、members、moves
- **意圖**：防止小華在線落子越過已生效的終局
- **前置條件**：Fixture「HTTP 一手」；小華 T+26 sync 且是下一手
- **輸入**：小華 T+30 送第 2 手欄 2
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：409 GAME_FINISHED；首讀 timeout、小華勝，仍只有一手
- **必須不變**：首手、先手及兩席最後確認 T/T+26
- **預期 Red**：409 但首讀多一手，或首讀仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-25 在線對手離房保留已生效逾時勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST leave、savedGame、members、moves
- **意圖**：防止已生效的逾時勝被後續離房改判
- **前置條件**：Fixture「HTTP 一手」；小華 T+26 sync
- **輸入**：小華 T+30 leave
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：200；首讀 timeout、小華勝；小華有效席消失
- **必須不變**：首手、先手與小明最後確認 T
- **預期 Red**：200 但首讀 resignation、小明勝
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-26 唯一尚未到期但暫離的對手落子遭暫停

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST moves、savedGame、members、moves
- **意圖**：防止暫離者透過落子恢復在線
- **前置條件**：Fixture「HTTP 一手」；小華 T+10 sync 且是下一手
- **輸入**：小華 T+30 送第 2 手欄 2
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：409 GAME_PAUSED；首讀 in_progress、仍一手，小華未續期
- **必須不變**：首手、先手及兩席最後確認 T/T+10
- **預期 Red**：409 但首讀小華為 T+30，或已保存 timeout
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-27 唯一尚未到期但暫離的對手離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST leave、savedGame、members、moves
- **意圖**：防止在等待中用離房讓暫離對手成為逾時勝方
- **前置條件**：Fixture「HTTP 一手」；小華 T+10 sync
- **輸入**：小華 T+30 leave
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：200；首讀 resignation、小明勝、小華已離席
- **必須不變**：首手、先手及小明最後確認 T
- **預期 Red**：200 但首讀 timeout、小華勝，或小華席仍在
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-28 尚在期限的對手同步返回取得逾時勝利

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST sync、savedGame、members、moves
- **意圖**：防止尚可重連的對手同步後仍無逾時裁定
- **前置條件**：Fixture「HTTP 一手」；小華 T+10 sync
- **輸入**：T+30 小明 sync；T+39 小華 sync
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：第一次 200 paused、canAct=false、messages=[]，首讀 in_progress；第二次 200 finished，首讀 timeout、小華勝、黃席 T+39
- **必須不變**：首手、先手及兩次首讀小明最後確認 T
- **預期 Red**：T+30 首讀已有勝方，或 T+39 首讀仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-29 等待中的到期玩家不能續期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST sync、savedGame、members、moves
- **意圖**：防止等待中的到期玩家重設期限
- **前置條件**：Fixture「HTTP 一手」；小華 T+10 sync
- **輸入**：以不同樣本在 T+30、T+30.000001 小明原憑證 sync，不操作小華，至 T+40 小明再 sync
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：第一次 200 paused、canAct=false、messages=[]，首讀 in_progress；T+40 首讀 void、winnerMemberId=null
- **必須不變**：首手、先手及兩次首讀兩席最後確認 T/T+10
- **預期 Red**：首次 paused 但小明已續期，或 T+40 首讀未作廢
- **需求依據**：FR-010、FR-015、US2-4

#### BE-30 逾期重播仍回原棋步收據

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST moves、savedGame、members、moves
- **意圖**：防止逾期棋步重播執行新落子
- **前置條件**：Fixture「HTTP 一手」；小華 T+26 sync
- **輸入**：小明 T+30 以原 operationId 和同本文重送 T 的第 1 手欄 1
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：200 原收據；room 為 finished、timeout、小華勝、canAct=false、messages=[]；首讀已保存相同裁定
- **必須不變**：首手、先手及兩席最後確認 T/T+26
- **預期 Red**：200 但首讀多一手、最後在線已更新或裁定尚未保存
- **需求依據**：FR-010、FR-015、US2-4、FR-016

#### BE-31 不同到期先後使用生效瞬間

- **類型**：TDD Slice
- **介面／seam**：B3／OnlineRoom.evaluate、checkIn
- **意圖**：防止延後評估只看處理當下的在線狀態
- **前置條件**：環境「時間」「先手」；OnlineRoom 以紅先及欄序列 1 建構
- **輸入**：以小明紅先、第 1 手第 1 欄的棋局呼叫 evaluate(T,T+26,T+56)
- **觀測通道**：RoomState 及 GameSnapshot
- **預期輸出**：timeout、小華勝
- **必須不變**：一手的落點與先手
- **預期 Red**：回傳 void，勝方空
- **需求依據**：FR-010、US2-4

#### BE-32 手數跨重啟保存且房碼不能接管

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D2、D3／sync、join、savedGame
- **意圖**：防止重啟後原席無法恢復已提交的棋局
- **前置條件**：Fixture「HTTP 一手」；在 T+1 停服務，保留同資料庫，以 T+6 啟動；獨立終局樣本於停服務前小華在 T+1 主動離房
- **輸入**：重啟後先讀保存值；進行中樣本以小華原憑證先 sync、小明再 sync；終局樣本只由小明原席 sync
- **觀測通道**：停機前 savedGame/members；重啟後先查 savedGame/members，再送任何 join 或 sync；最後讀各 HTTP 回應
- **預期輸出**：進行中樣本首讀保留兩個原席、先手與一手；雙方原席同步後小華仍為下一手。終局樣本重啟前後保存相同 resignation 及小明勝，小明 sync 仍讀到該終局
- **必須不變**：原房碼、原第一手位置、已提交終局
- **預期 Red**：首讀有原棋局 ID 但沒有已確認首手，或認輸終局被重設
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### BE-33 重啟後持有原房碼仍不能接管席位

- **類型**：TDD Slice
- **介面／seam**：B1、D2、D3／join、savedGame、members
- **意圖**：防止房碼取代原席認證
- **前置條件**：Fixture「HTTP 一手」；T+1 停服務，以同一庫在 T+6 啟動
- **輸入**：小美以獨立有效 Bearer、新鍵、原房碼與 nickname=小美加入
- **觀測通道**：HTTP 回應、立即唯讀 members、savedGame；首讀前不發其他請求
- **預期輸出**：拒絕加入且不提供原席身分；有效席只有原小明、小華
- **必須不變**：兩席 ID、先手、棋步及最後在線時間
- **預期 Red**：小美取得原有席位，或拒絕回應但首讀新增小美
- **需求依據**：FR-002、FR-011、US2-3

#### BE-34 逾期後仍可重播准入及準備收據

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／create、join、ready、savedGame、members
- **意圖**：防止准入與準備重播用舊快照恢復到期的會員資格
- **前置條件**：Fixture「HTTP 一手」；保留建立房間、加入與兩席準備的成功請求與原收據。在 join 分組，小明 T+26 sync；其餘分組小華 T+26 sync
- **輸入**：三個獨立樣本於 T+30 各重播一個原成功操作：小明建房、小華加入、小明準備；每組使用對應原 Bearer、原 operationId 及原本文
- **觀測通道**：原 HTTP 回應與重送回應；重送後立即唯讀 savedGame、members、moves，不再 sync
- **預期輸出**：各組取得原狀態及原收據，room.finished、canAct=false、messages=[]。首讀保存 timeout，勝方是另一席；三組均只有原房席及一手
- **必須不變**：兩席與棋局 ID、首手、先手、兩席重送前的最後確認時間
- **預期 Red**：回原收據但 room 仍顯示可操作，或首讀原席在線時間被更新
- **需求依據**：FR-010、FR-015、FR-016

#### AJ-02 隔離後恢復或到期裁決

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／原頁重整、等待重連及終局
- **意圖**：防止斷線後無法原位續局或看不到裁定
- **前置條件**：環境「時間」；Fixture「瀏覽器雙席空局」
- **輸入**：
  1. T 小明點欄 1 並確認；隔離小明頁連線，保持小華可同步；確認小明最後成功同步為 T。
  2. 兩個獨立樣本均在 T+5 由小華送一個成功同步，觀察並嘗試欄 2。
  3. 續局樣本 T+29 小華同步後，小明恢復連線並重整；逾時樣本 T+29 小華同步，小明到 T+30 才原頁重整。
- **觀測通道**：兩頁房碼、席位、畫面棋盤、手數、回合及可用欄
- **預期輸出**：
  1. 紅棋欄1列1、手數1。
  2. 小華見「等待重連」，欄停用，手數仍1。
  3. 前一樣本原頁恢復同房同席、輪到小華；後一樣本兩頁小華獲勝，棋盤鎖定。
- **必須不變**：首手確認後的原棋子、手數與原席
- **預期 Red**：斷線可落子，或重整盤面遺失／逾期換勝方
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-05 主動離房提示並鎖定勝負

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止對手在認輸後仍能落子
- **前置條件**：Fixture「瀏覽器雙席空局」
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」
- **觀測通道**：小明模式頁與小華棋盤
- **預期輸出**：小華見「小華獲勝。小明已認輸」，欄停用
- **必須不變**：終局前盤面
- **預期 Red**：小華仍見可行棋棋盤
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### Seams

| seam | 介面 | 能抓到 | 抓不到 | 最早可用 |
| --- | --- | --- | --- | --- |
| POST/GET messages（OpenAPI、D4 DBML） | B4、D4 | 房內認證、Unicode 上限、順序、收據及重啟恢復 | 無已宣告的聊天 Store 方法；GET 無棋局裁定證據 | BE-35 |
| POST sync 及原成功操作重播（OpenAPI） | B3、B4 | 期限權限和快照訊息遮蔽 | 同步會續期或裁定，不能替代只讀 GET 或 savedGame | BE-43 |
| 畫面聊天室（UI §3 O4、§4–5） | F4 | 文字節點、順序、原頁重整、房外不可見 | 資料寫入來源 | AJ-03 |

| B4 受干擾情境 | 候選及首次觀測 |
| --- | --- |
| BE-42 逾期紅席讀取清單 | GET messages 只讀，使用原紅席與有權黃席分別檢查授權，先後唯讀檢查最後在線。POST sync／POST messages 會處理期限，無法保留只讀前提；savedGame 和 members 不含訊息。 |
| BE-43 到期紅席重播原成功發訊，黃席在線或暫離 | 兩種時間各用原 Bearer、原本文及原鍵，首看重播回應與會員／棋局，之後由黃席 GET 查無重複訊息。排程可代寫在線樣本的終局；原席 sync 可補寫裁定或改期限，所以在首次觀測之後才送。棋步重播 DB-09 無法證明發訊收據、訊息順序或聊天交易的裁定。 |
| BE-44 到期紅席以新鍵發訊 | 首讀保存 timeout 及後續 GET 原清單，可發現拒絕卻寫入訊息；排程可代寫 timeout。DB-08、DB-12 的同角色拒絕屬不同命令，不能證明發訊的提交。 |
| BE-45 在線黃席合法發訊 | 首讀已提交裁定、未續期與 GET 新訊息；排程可提供相同 timeout。Store.play/leave 可改裁定但其資格及副作用不同，無法替代新增訊息。 |
| BE-46 暫離且仍有期限的黃席合法發訊 | 首讀 in_progress、雙席原時間及 GET 新訊息；只有指定黃席 sync 能確認返回，也可能趕在觀測前造成 timeout，因此不送同步。定時評估被允許維持等待，無法以最終 paused 證明發訊入口自行評估。 |

research.md §3 及公開宣告未提供服務或 Store 的聊天寫入方法。B4 的已知等價入口只有 POST messages（UI 傳送最終走該路徑）；GET messages 只讀，OnlineRoom 的領域方法無法保存聊天。維持 HTTP／AJ-03 驗證傳輸、實際授權、收據及畫面。首讀保存值若正確，B4 尚無可隔離排程的等價交易證據，見「風險與未涵蓋」。

#### BE-35 兩席同序讀到純文字

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D2／POST/GET messages、savedGame
- **意圖**：防止房內發訊改變棋局
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明送 messageText=你好；小華送 messageText=收到
- **觀測通道**：兩次 HTTP 發訊回應、兩人 GET、savedGame
- **預期輸出**：兩次 200；雙方讀序號 1 小明「你好」、2 小華「收到」
- **必須不變**：首手、先手、結果與回合；兩次回應 game.currentMemberId 仍為小華
- **預期 Red**：訊息清單正確，但 savedGame 已變更棋步
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-36 字數以 Unicode 碼位計算

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止非 BMP 字元被算成兩字
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：在不同樣本小華分別送 1、99、100、101 個「😀」
- **觀測通道**：HTTP 回應與 GET
- **預期輸出**：1、99、100 皆 200，新增序號2與原字串；101 為 400 MESSAGE_TOO_LONG 無新增
- **必須不變**：序號1小明「你好」
- **預期 Red**：100 個表情被拒絕或 101 個被接受
- **需求依據**：FR-013、US3-2

#### BE-37 純空白發訊拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止空白訊息進入清單
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小華送兩個空格
- **觀測通道**：HTTP 回應、小明 GET
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：清單仍只有原第 1 則
- **預期 Red**：拒絕回應正確但清單多出空白一則
- **需求依據**：FR-013、US3-2

#### BE-38 房外讀取無內容

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止有房碼的訪客讀到訊息
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小美有效房外憑證對原房 GET messages
- **觀測通道**：HTTP 回應，小明後續 GET
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應無該房訊息
- **必須不變**：成員可讀原第 1 則
- **預期 Red**：房外回應含「你好」
- **需求依據**：FR-013、SC-005、US3-2

#### BE-39 房外發訊不寫入

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止有房碼的訪客新增訊息
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小美有效房外憑證送 messageText=旁觀
- **觀測通道**：HTTP 回應、小明立即 GET
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：原清單只有第 1 則
- **預期 Red**：回應拒絕但清單已有「旁觀」
- **需求依據**：FR-013、FR-016、US3-2

#### BE-40 發訊重送只保存一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止發訊回應遺失後多新增一筆
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小華並行兩次用同鍵送 messageText=收到；把一次回應視為未交付再重試
- **觀測通道**：各次 HTTP 及首次 GET
- **預期輸出**：均 200 同收據，序號2只出現一次
- **必須不變**：GET messages 顯示原序號 1 及原內容；兩次命令回應 game 棋步相同
- **預期 Red**：同一則訊息多了一個序號
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-41 純文字保存並跨重啟排序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止重啟後訊息純文字或順序變動
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小華送 messageText=<b>將軍</b>；兩人 GET；T+1 重啟同庫後以原憑證再 GET
- **觀測通道**：重啟前後 GET
- **預期輸出**：序號1小明「你好」，序號2小華原字串 <b>將軍</b>，發送者 ID 各是原席
- **必須不變**：兩次重啟前後讀取的已確認順序、文字與發訊者
- **預期 Red**：重啟後倒序或標記字元被剝除
- **需求依據**：FR-012、FR-014、FR-015、SC-004、US3-1、US3-3

#### BE-42 到期讀取不能讀聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D3／GET messages、members
- **意圖**：防止到期者從只讀路徑洩漏訊息
- **前置條件**：Fixture「HTTP 有訊息」；小華 T+26 sync
- **輸入**：小明恰在 T+30 GET，小華同時段 GET
- **觀測通道**：兩次 GET 回應與每次後的 members、savedGame；不先 sync 或發訊
- **預期輸出**：小明 403 ROOM_FORBIDDEN、無訊息；小華 200 讀原清單
- **必須不變**：兩人最後確認 T/T+26、先手、既有棋步與訊息清單。若首讀終局已有排程競合，適用風險段落的限制
- **預期 Red**：到期者取得舊聊天或查詢續期
- **需求依據**：FR-010、FR-013

#### BE-43 到期重播收據仍遮蔽快照聊天

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D2、D3／POST messages、sync、savedGame、members
- **意圖**：防止重播讓到期者讀到其他訊息
- **前置條件**：Fixture「HTTP 有訊息」；小華 T+26 sync 並送「收到」
- **輸入**：兩個獨立樣本，小華原席最後同步分別為 T+26、T+10，再於該時點發訊「收到」。小明於 T+30 以原鍵及本文重播「你好」；先完成首讀及小華 GET，最後才小明 sync
- **觀測通道**：原回應、首次 savedGame/members、有權的小華 GET、小明 sync
- **預期輸出**：原 HTTP 200 及原收據含本人「你好」；重播回應及後續 sync 的兩種快照皆 canAct=false、messages=[]；首讀在線樣本 timeout、小華勝，暫離樣本 in_progress 且重播快照 paused；小華 GET 只含原序號 1、2
- **必須不變**：原兩則訊息與雙席最後確認 T/T+26 或 T/T+10
- **預期 Red**：重播原收據但 room.messages 殘留「收到」或漏保存逾時結果
- **需求依據**：FR-010、FR-013、FR-015、FR-016

#### BE-44 到期者新發訊遭拒仍要裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST/GET messages、savedGame、members
- **意圖**：防止拒絕發訊漏掉應保存的裁定
- **前置條件**：Fixture「HTTP 有訊息」；小華 T+26 sync
- **輸入**：小明 T+30 以新鍵送 messageText=新訊息
- **觀測通道**：HTTP 回應後先 savedGame/members，再小華 GET
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 timeout，小華勝；清單只一則
- **必須不變**：棋步、小明最後在線 T 及原訊息
- **預期 Red**：HTTP 拒絕正確，但首次 savedGame 仍 in_progress
- **需求依據**：FR-010、FR-013、FR-015、FR-016

#### BE-45 在線成員發訊也要保存已生效勝負

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止合法聊天跳過已生效的逾時裁定
- **前置條件**：Fixture「HTTP 有訊息」；小華 T+26 sync
- **輸入**：小華 T+30 發 messageText=收到
- **觀測通道**：HTTP 快照、首次 savedGame/members 和小華 GET
- **預期輸出**：200，新增序號2；room.finished 及已保存 timeout、小華勝
- **必須不變**：首手、兩人最後確認 T/T+26
- **預期 Red**：聊天成功但裁定仍 in_progress
- **需求依據**：FR-010、FR-012、FR-015

#### BE-46 仍可重連的暫離者發訊不算返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止聊天恢復在線並誤裁定
- **前置條件**：Fixture「HTTP 有訊息」；小華最後確認 T+10，小明 T
- **輸入**：小華 T+30 發 messageText=收到
- **觀測通道**：HTTP 回應後首讀 savedGame/members，之後小華 GET
- **預期輸出**：200，序號2，room.status=paused、game.result=in_progress；兩人在線時間保存為 T/T+10
- **必須不變**：既有棋步、序號1及兩人期限
- **預期 Red**：發訊後小華被標在線或保存 timeout
- **需求依據**：FR-010、FR-012、FR-015

#### AJ-03 房內交換文字並重整

- **類型**：Acceptance Journey
- **介面／seam**：F2、F4、B4／聊天室與有權讀取
- **意圖**：防止使用者重整後看到不一致訊息
- **前置條件**：Fixture「瀏覽器雙席空局」，小明先點欄 1；另開獨立小美頁
- **輸入**：
  1. 小明在聊天輸入「你好」並傳送。
  2. 小華輸入「<b>將軍</b>」並傳送，原小華頁重整。
  3. 小美只持房碼，嘗試由房外讀取該房訊息。
- **觀測通道**：兩原頁聊天室、棋盤、回合；房外頁及 GET messages 回應
- **預期輸出**：
  1. 兩頁收到小明「你好」。
  2. 兩頁皆按小明、小華排序；小華原字串完整可見且無 b 標記元素，重整後保持同序。
  3. 小美取得 0 則房內訊息；403 ROOM_FORBIDDEN。
- **必須不變**：手數1、首手落點和輪到小華
- **預期 Red**：重整後倒序、標記被當成元素，或房外讀到任一則
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 落子確認到對手新盤與回合，2 秒內 | TDD Slice | FE-04 | 固定本機條件下可逐次用 2 秒直接斷言 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | DB-01、BE-01、BE-02、AJ-01 |
| FR-002 | US1 | DB-01、BE-02、BE-07、BE-33 |
| FR-003 | US1 | DB-02、BE-03、AJ-01 |
| FR-004 | US1 | BE-05、AJ-01、FE-01、FE-04 |
| FR-005 | US1、US2 | DB-03、BE-05、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、DB-08、DB-13、DB-14、BE-19、BE-22、BE-24、BE-26 |
| FR-006 | US1 | BE-08、BE-09、BE-10、AJ-01 |
| FR-007 | US1 | BE-06、BE-07 |
| FR-008 | US2 | DB-07、DB-15、DB-18、BE-18、BE-25、BE-27、FE-05 |
| FR-009 | US2 | DB-04、BE-19、AJ-02 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-34、AJ-02、BE-42、BE-43、BE-44、BE-45、BE-46 |
| FR-011 | US2 | DB-10、BE-20、BE-32、BE-33、AJ-02 |
| FR-012 | US3 | BE-35、BE-40、BE-41、BE-45、BE-46、AJ-03 |
| FR-013 | US3 | BE-36、BE-37、BE-38、BE-39、BE-42、BE-43、BE-44、AJ-03 |
| FR-014 | US3 | BE-41、AJ-03 |
| FR-015 | US1、US2、US3 | DB-02、DB-03、BE-05、DB-04、DB-05、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-18、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-32、BE-34、BE-35、BE-40、BE-41、BE-43、BE-44、BE-45、BE-46、AJ-03 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-01、BE-02、BE-03、BE-04、BE-07、BE-16、BE-17、DB-05、DB-07、DB-08、DB-09、DB-18、BE-18、BE-30、BE-34、BE-39、BE-40、BE-43、BE-44 |
| FR-017 | US1 | FE-02 |
| FR-018 | US1 | FE-03 |
| NFR-001 | US1 | FE-04 |
| SC-001 | US1 | AJ-01 |
| SC-002 | US1 | FE-04 |
| SC-003 | US1 | DB-03、BE-17 |
| SC-004 | US2、US3 | BE-20、BE-32、AJ-02、BE-41、AJ-03 |
| SC-005 | US3 | BE-35、BE-38、AJ-03 |

情境對照見各案例的需求依據。FR-017、FR-018、NFR-001、SC-001、SC-002 由前端組驗證實際雙頁、模式或畫面輸出。FR-002、FR-005、FR-007、FR-016、SC-003 的拒絕、交易或併發保證由後端組驗證，瀏覽器操作難以精確定位個別交易。其他需求由上表列出的公開邊界提供互補證據。

## 風險與未涵蓋

- 各測試 seam 為規劃。research.md §1 的隔離根無可執行原應用，FE-02 僅驗文件確認的同機與人機行為，缺既有 AI 策略細節。
- HTTP 整合的 online context 可能使排程先寫結果。BE-21～BE-25、BE-27～BE-30 的 HTTP 首次 savedGame 證明讀取時已提交，對應 DB 案證明原席 Store 入口可單獨保存；HTTP 路由是否確實在回應前觸發該提交，仍缺排程隔離、提交時點或獨立寫入者證據。BE-43～BE-45 無公開的等價聊天交易入口，故也無法把已保存的 timeout 歸因給指定聊天請求。BE-46 能驗證無錯誤終局、未續期及訊息已保存，不能證明等待狀態由聊天命令寫入。BE-42 若在兩次唯讀之間出現 timeout，缺乏隔離無法判定是 GET 違反唯讀合約或排程正常寫入，僅主張 GET 授權、棋步及在線紀錄保護。
- DB-05、DB-06 控制評估呼叫和時鐘，可驗證定時處理使用的 Store 交易。排程啟用、注入時鐘的實際接線、回呼延遲期間與玩家提交的實際先後，仍缺公開控制或獨立事件證據。DB-05、DB-09 的延後情境可驗證歷史裁定，BE-32 驗證跨重啟保存；HTTP 重啟穿越到期且首次請求先於排程的提交歸因尚無法證明。
- BE-34 保留建房、加入、準備逾期重播的原身分、原鍵與收據，首看受限快照再唯讀保存狀態。Store.registerRoom/joinRoom/ready 的宣告提供原摘要與開／入房、開局參數，但未明示當前期限評估是否由該命令的交易完成；缺少無排程的同效果證據，且先做 Store.assessRooms 或 sync 可代寫 timeout。已主動離席的離房重播依 BE-07、BE-18，與逾期仍在席的原角色不同。
- 交易中斷回滾的精準故障時點、各 read/write 在真實環境的競合順序，須確認對應控制能力。無公開聊天 Store 宣告，D4 透過 HTTP 及真庫重啟觀察。
