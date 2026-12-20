# 測試計劃：四子棋線上雙人對戰

依據為同目錄 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。文件中的路徑以專案根為基準。下列測試為待實作規劃。

## 測試範疇

- 納入：FR-001～FR-018、NFR-001、SC-001～SC-005，涵蓋程度見需求表及風險。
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
- **先手**：固定小明（紅）先手；先手專案另測小華（黃）分支。
- **身分**：小明、小華、小美、小安各用獨立高熵 Bearer 或瀏覽器分頁。對應 tokenHash 經各自憑證計算。新操作使用不同格式合法 UUID，重送使用已送的 UUID 與同一 body。重啟保留原頁憑證。房碼、房間／席位／棋局 ID 取首份成功回應；Store 建立時的 ID 由測試呼叫者預先產生。
- **直接資料邊界**：按 research.md §3–4 使用 MySQL 連線建構 OnlineRoomStore；獨立 Store 案不啟動 HTTP context。Store 案逐案使用隔離 MySQL，不啟動 online context、瀏覽器或任何背景寫入者。最後一個前提操作完成後，先以公開唯讀查詢取得基線。推進 Clock 並執行指定目標操作，完成即首讀，再放行其他操作。HTTP 參考環境可共用資料庫重啟與注入 Clock，online 排程以固定延遲運行，尚無確證可控制。HTTP 首讀前禁止其他測試請求，同場能排除排程或獨立辨識其先後及寫入者時才歸因。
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
| HTTP 有訊息 | HTTP 一手，小明已送「你好」 | T 以原紅席 POST /api/online/rooms/{roomId}/messages，messageText=你好，保留原發訊 UUID、狀態和收據 | US3 BE-33 之後 |

| Store 一手・對手在線 | 小明最後確認 T，小華 T+26 | Store 一手；T+26 僅小華用原席同步，完成後保持兩方靜止至目標操作 | US2 DB-06 之後 |
| Store 一手・對手暫離 | 小明最後確認 T，小華 T+10 | Store 一手；T+10 僅小華用原席同步，完成後保持兩方靜止至目標操作 | US2 DB-06 之後 |
| HTTP 一手・對手在線 | 小明最後確認 T，小華 T+26 | HTTP 一手；T+26 僅小華用原席同步，完成後保持兩方靜止至目標操作 | US2 BE-19 之後 |
| HTTP 一手・對手暫離 | 小明最後確認 T，小華 T+10 | HTTP 一手；T+10 僅小華用原席同步，完成後保持兩方靜止至目標操作 | US2 BE-19 之後 |

## 測試案例

### 比對方式

數值、字串、空值與布林逐值相等。棋盤按頂列至底列、每列由左至右逐格比較；落點列號自底列 1 起算。列表按指定順序逐項相等。收據按合約欄位比較，快照另行比較；必須不變比較輸入前已觀察的指定欄位。未顯示或回應不含指查無該文字、元素或資料。次序依指定可觀測事件，門檻含等號。下文 HTTP 寫入均帶上述 operationId；落子帶開局 gameId 及指定 turnNumber、columnNumber，準備與離開 body 只含 operationId。簡寫 create/join/ready/moves/sync/leave/messages 對應合約同名操作，除 GET messages 外均 POST。Store 的命令附相同語意的 requestHash、tokenHash、ID 與時間。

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
- **必須不變**：首次建立的房與席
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
- **觀測通道**：HTTP 回應；savedGame
- **預期輸出**：第一人準備後 game=null，兩人準備後 playing、空盤、一局、紅先；原鍵取原收據
- **必須不變**：重送後 game.id、firstMemberId、moveCount=0
- **預期 Red**：重送後 game.id 改變
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 同鍵異動作拒絕

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／create、join、members、savedGame
- **意圖**：防止同一操作 ID 被當作新操作
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小華重用 join 的原鍵改 nickname=小安；小明重用 create 的原鍵改為 join 原碼、nickname=小明
- **觀測通道**：每組衝突前後的 HTTP 回應及首次 members、savedGame
- **預期輸出**：兩例各 409 OPERATION_CONFLICT
- **必須不變**：各組原房有效席位、準備及棋局狀態
- **預期 Red**：回 409 OPERATION_CONFLICT，但首讀見暱稱、席位、準備或棋局變動。
- **需求依據**：FR-016

#### BE-05 確認落子依重力且換手

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／moves、sync、savedGame
- **意圖**：防止合法棋步落在錯列
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：小明第 1 手第 1 欄；該手確認後小華第 2 手仍第 1 欄。每手先讀已提交棋步，再由兩席同步。
- **觀測通道**：每手回應後先 savedGame 和 moves，確認已提交該手才取雙方同步快照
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
- **預期輸出**：200；首讀只剩小明且 ready=false；小美 201，雙方未準備且 game=null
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
- **前置條件**：環境「瀏覽器」「先手」；按 AJ-01 步驟 1–2 建立雙頁
- **輸入**：保存同房空盤的同步回應；小明點第 1 欄；畫面接受新版本後才交付先前保留的回應
- **觀測通道**：舊回應實際交付後，在放行下一份同房回應前讀棋盤、手數、回合與欄位可用性
- **預期輸出**：兩頁維持紅棋欄1列1、手數1，小華「輪到你了」
- **必須不變**：新版本已顯示的棋盤、手數與回合
- **預期 Red**：畫面變回空盤或紅方回合
- **需求依據**：FR-004、US1-4

#### FE-02 同機雙人可輪流落子

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止同機雙人模式失去紅黃輪替
- **前置條件**：環境「瀏覽器」
- **輸入**：選「同機雙人」，依次操作欄 1、2，再回模式選單
- **觀測通道**：模式與棋盤
- **預期輸出**：第 1 欄底列一顆紅棋、第 2 欄底列一顆黃棋；返回後可見模式選單
- **必須不變**：無，前置條件尚未開啟棋局
- **預期 Red**：第 2 手仍是紅棋
- **需求依據**：FR-017、US1-8

#### FE-03 人機模式可完成一輪

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單、棋盤
- **意圖**：防止人機模式無法完成一輪行棋
- **前置條件**：環境「瀏覽器」
- **輸入**：選「人機對戰」，選欄 1
- **觀測通道**：原頁棋盤、玩家與電腦席及可用欄
- **預期輸出**：畫面顯示玩家及電腦席。首手進入第 1 欄底列，電腦行棋中不能輸入，電腦完成一手合法回應後可再次落子。
- **必須不變**：無，前置條件尚未開啟棋局
- **預期 Red**：電腦完成回應後玩家仍不能落子
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤沿用指定視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／對局畫面
- **意圖**：防止線上模式缺少指定棋色識別
- **前置條件**：環境「瀏覽器」；依 AJ-01 前兩步開局
- **輸入**：小明點欄 1，確認後由小華點欄 2，兩手均顯示後檢查樣式
- **觀測通道**：頁面計算樣式和棋子位置
- **預期輸出**：背景 #0B1630，紅 #F76472，黃 #FFD15C，字族 system-ui, -apple-system, BlinkMacSystemFont, sans-serif
- **必須不變**：兩席及棋步識別
- **預期 Red**：紅黃棋使用相同色值
- **需求依據**：FR-018、US1-8

#### FE-05 兩秒內見到已確認的一手

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙頁畫面與 moves 成功回應
- **意圖**：防止對手看到落子及新回合超過兩秒
- **前置條件**：環境「瀏覽器」「時間」；按 AJ-01 步驟 1–2 開局，兩前景頁均已連線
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

時間樣本均從 T 累算，原棋步在 T 保存。每案最後確認完成後，只發明列的請求。

| 原情境 | 可以執行目標操作的公開候選與選擇 | 其他可能寫入者及首次觀測 |
| --- | --- | --- |
| BE-19、BE-22、BE-24、BE-26、BE-30：當前小華、到期小明、在線小華、暫離小華及原棋步重播 | 保留 moves HTTP。Service.play 接受 Authorization，但獨立建構與交易接線無完整證據。Store.play 以同原席摘要、房局、手數、欄與鍵執行，依序由 DB-11、DB-09、DB-14、DB-16、DB-10 驗證各自已提交的效果。 | sync 及 assessRooms 可先寫期限結果，未保存的操作因此可能通過整合檢查。領域 play/evaluate 只證明棋步或判定；addMove 會跳過授權與收據。隔離後先以 moves/savedGame/members 讀棋步、結果及時間。 |
| BE-18、BE-23、BE-25、BE-27：進行中認輸、到期拒絕、在線離房、暫離仍有資格的離房 | 保留 leave HTTP。Service.leave 接受 Authorization，但交易證據有限。進行中認輸由 BE-18 首讀直接辨識，其餘由 Store.leave 的 DB-13、DB-15、DB-08 使用各自原身分摘要與時間。 | sync/assessRooms 能寫逾時但不能替原席離房或產生認輸。領域 resign/finish 沒有釋位與持久提交。首讀 savedGame/members，已離席者不再出現在 members。 |
| BE-20、BE-21、BE-28、BE-29：原席續期、在線對手勝、暫離對手返回、雙到期 | 保留 sync HTTP。Service.sync 接受 Authorization，但未證實能獨立接真庫。BE-20 由原席最後在線首讀證明續期。其餘用 Store.sync 原身分摘要及 Clock，對應 DB-12、DB-17、DB-18。 | 定時 assessRooms 可寫已生效裁定，不能確認原席在線。另一同房同步可寫裁定，但不能代原席續期。領域 checkIn/evaluate 不證明授權與提交；首讀 members/savedGame。 |
| DB-06/06 定時評估與 BE-31 領域判定 | Store.assessRooms 接受 Clock，可在同庫獨立執行評估。參考排程是 online 內部元件，無已證實的公開獨立控制。 | sync、play、leave、發訊可在各自條件下寫同一裁定。隔離 Store 後只呼叫一次評估，再首讀 savedGame/members；BE-31 保留純規則證據。 |

savedGame、members、moves 皆是 SELECT。savedGame 透過交易包裝讀取，仍無業務更新。它們能看出尚無終局，但沒有可唯讀核對持久房狀態 paused 的欄位。Store 驗證原角色摘要與提交效果，HTTP 驗證 Bearer 傳輸、實際授權與回應映射。

#### DB-04 合法落子不更新最後在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／Store.play、members
- **意圖**：防止同步以外的行棋延長期限
- **前置條件**：Fixture「Store 空局」
- **輸入**：小明於 T+1 以原紅席摘要及新鍵，送第 1 手第 1 欄一次
- **觀測通道**：play 結果與首次 members、moves
- **預期輸出**：棋步已提交，小明最後確認仍為 T
- **必須不變**：小華最後確認 T、原棋局與先手
- **預期 Red**：落子時 lastSeenAt 改為 T+1
- **需求依據**：FR-010、FR-015

#### DB-05 合法同步只更新原席時間

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members、moves
- **意圖**：防止同步未保存原席確認在線的時間
- **前置條件**：Fixture「Store 一手」
- **輸入**：T+2 小明用原紅席摘要與 Clock 同步一次
- **觀測通道**：目標命令完成立即以 savedGame、members、moves 首次唯讀
- **預期輸出**：members 小明最後確認 T+2
- **必須不變**：小華最後確認 T、原棋步及先手
- **預期 Red**：回傳成功，但首讀仍是 T
- **需求依據**：FR-010、FR-015

#### DB-06 排程補算依歷史時刻

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.assessRooms、savedGame、members
- **意圖**：防止延後評估用目前在線取代到期時在線
- **前置條件**：Fixture「Store 一手・對手在線」
- **輸入**：在獨立 Store 持續以同一庫，分樣本到 T+35、T+56 才以 Clock 呼叫一次 assessRooms
- **觀測通道**：第一次呼叫完成立即 savedGame、members，不先 sync
- **預期輸出**：兩樣本均 timeout、小華勝。T+30 當時小華只經過 4 秒
- **必須不變**：首手、雙方在線時間 T/T+26
- **預期 Red**：T+35 保持等待或 T+56 作廢
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-07 雙到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.assessRooms、savedGame
- **意圖**：防止兩席逾時時任選勝方
- **前置條件**：同時到期樣本用 Fixture「Store 一手」，兩席最後確認均 T；先後到期樣本用 Fixture「Store 一手・對手暫離」。
- **輸入**：同時到期樣本到 T+30、先後到期樣本到 T+40，各首次以 Clock 呼叫 assessRooms 一次
- **觀測通道**：評估完成立即 savedGame、members、moves
- **預期輸出**：兩樣本結果 void、勝方 null
- **必須不變**：原落子及先手，各樣本的 T/T 或 T/T+10
- **預期 Red**：保存 timeout 及任一勝方
- **需求依據**：FR-010、US2-4

#### DB-08 暫離未到期的玩家可直接認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members
- **意圖**：防止離房被當成恢復在線而判逾時
- **前置條件**：Fixture「Store 一手・對手暫離」；獨立 Store 到 T+30，尚無終局。
- **輸入**：小華以原認證摘要、不重送的 leave 操作 ID 於 T+30 離房
- **觀測通道**：leave 結果後，首次 savedGame 與 members
- **預期輸出**：棋局已保存 resignation，小明獲勝；小華席位已釋出
- **必須不變**：小明最後在線 T、首手
- **預期 Red**：小華成為逾時勝方或首讀仍為 in_progress
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1、US2-4

#### DB-09 拒絕到期落子仍保存裁定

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

#### DB-10 重播舊棋步須先保存新裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.play、savedGame、members
- **意圖**：防止重播捷徑跳過應保存的裁定
- **前置條件**：Fixture「Store 一手・對手在線」；保留小明原 play 的收據與輸入。
- **輸入**：T+30 小明以同摘要、同鍵重送第 1 手第 1 欄
- **觀測通道**：Store.play 結果與第一次 savedGame、members
- **預期輸出**：原棋步收據，當前已保存 timeout 且小華勝
- **必須不變**：落子仍只有一手，兩席時間 T/T+26。
- **預期 Red**：舊收據正確但首讀仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-11 當前在線者在對手剛暫離時不能落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、savedGame、members、moves
- **意圖**：防止 Store 行棋略過五秒暫離門檻
- **前置條件**：Fixture「Store 一手」；小華 T+4 以原席同步
- **輸入**：分獨立局，由小華以原席摘要在 T+4.999999、T+5、T+5.000001 各送第 2 手第 2 欄
- **觀測通道**：目標命令完成立即以 savedGame、members、moves 首次唯讀
- **預期輸出**：界線前提交第 2 手；等於與超過時拒絕，只保留第 1 手
- **必須不變**：首手、首手玩家與 in_progress；兩席最後確認 T/T+4
- **預期 Red**：恰滿五秒仍保存第 2 手
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-12 到期成員同步須保存既有裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members、moves
- **意圖**：防止到期同步只回計算結果而漏提交
- **前置條件**：Fixture「Store 一手・對手在線」
- **輸入**：小明以原紅席摘要及 Clock 於 T+30 同步一次，首讀完畢再於 T+31 同步
- **觀測通道**：目標命令完成立即以 savedGame、members、moves 首次唯讀，各次分開觀察
- **預期輸出**：每次首讀均為 timeout、小華勝
- **必須不變**：時間 T/T+26、原棋步與先手
- **預期 Red**：回傳終局，但首次 savedGame 仍為 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 拒絕到期者離房仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members、moves
- **意圖**：防止到期離房的拒絕回滾逾時裁定
- **前置條件**：Fixture「Store 一手・對手在線」
- **輸入**：小明 T+30 以原席摘要與新鍵 leave
- **觀測通道**：目標命令完成立即以 savedGame、members、moves 首次唯讀
- **預期輸出**：拒絕離房，首讀已保存 timeout、小華勝
- **必須不變**：兩席仍在，時間 T/T+26，原棋步及先手
- **預期 Red**：離房遭拒，但 savedGame 仍為 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 在線當前者落子先保存對手逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、savedGame、members、moves
- **意圖**：防止在線當前席被拒絕時裁定未提交
- **前置條件**：Fixture「Store 一手・對手在線」；小華為下一手
- **輸入**：小華 T+30 以原席摘要、新鍵送第 2 手第 2 欄
- **觀測通道**：目標命令完成立即以 savedGame、members、moves 首次唯讀
- **預期輸出**：拒絕落子，首讀 timeout、小華勝
- **必須不變**：仍只有第 1 手，時間 T/T+26，原先手
- **預期 Red**：拒絕正確但首讀仍為 in_progress
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-15 在線勝方離房保留已生效逾時

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members、moves
- **意圖**：防止先認輸而覆蓋已生效的逾時勝負
- **前置條件**：Fixture「Store 一手・對手在線」
- **輸入**：小華 T+30 以原席摘要與新鍵 leave
- **觀測通道**：目標命令完成立即以 savedGame、members、moves 首次唯讀
- **預期輸出**：離房成功，小華不再出現在有效席；已保存 timeout、小華勝
- **必須不變**：首手、原先手與小明最後確認 T
- **預期 Red**：已離席但保存 resignation 或勝方改為小明
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### DB-16 暫離未到期的對手落子不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、savedGame、members、moves
- **意圖**：防止暫離者用落子恢復資格
- **前置條件**：Fixture「Store 一手・對手暫離」；小華為下一手
- **輸入**：小華 T+30 以原席摘要與新鍵送第 2 手第 2 欄
- **觀測通道**：目標命令完成立即以 savedGame、members、moves 首次唯讀
- **預期輸出**：落子遭拒，首讀仍為 in_progress、一手
- **必須不變**：最後確認 T/T+10、原棋步與先手
- **預期 Red**：首讀小華在線時間變 T+30 或增加第 2 手
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-17 尚未到期的對手同步返回取得勝利

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members、moves
- **意圖**：防止合法返回得到勝方卻未提交逾時裁定
- **前置條件**：Fixture「Store 一手・對手暫離」
- **輸入**：T+30 小明以原席同步，首讀完成後 T+39 小華以原席同步
- **觀測通道**：兩次 Store.sync 公開結果；各命令完成立即以 savedGame、members、moves 首次唯讀
- **預期輸出**：首次公開結果可確認等待時，房狀態為 paused；首讀無終局，兩席時間 T/T+10。第二次首讀 timeout、小華勝，且小華最後確認 T+39。
- **必須不變**：小明最後確認 T、原棋步與先手
- **預期 Red**：第一次同步即有勝方，或第二次回終局卻仍讀到 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-18 兩席都到期時同步保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members、moves
- **意圖**：防止兩席到期時同步只回作廢卻漏提交
- **前置條件**：Fixture「Store 一手・對手暫離」
- **輸入**：各獨立樣本小明於 T+30 或 T+30.000001 原席同步，首讀完成後 T+40 小明再原席同步
- **觀測通道**：目標命令完成立即以 savedGame、members、moves 首次唯讀，兩步各自觀察；不操作小華
- **預期輸出**：前次無終局，T+40 首讀保存 void、勝方為空
- **必須不變**：時間 T/T+10、原棋步與先手
- **預期 Red**：前次時間被更新，或 T+40 首讀仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-18 進行中離房裁定認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2／leave、savedGame、members
- **意圖**：防止進行中離開無終局
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明 T+1 以新鍵 leave，再重送同鍵
- **觀測通道**：HTTP 回應先取；savedGame 與 members；其後重播
- **預期輸出**：首次 200，首讀已保存 resignation、小華勝，members 只剩小華；同鍵重送 200 原收據且 room=null
- **必須不變**：原棋盤、首手與小華最後確認 T；重送前後結果相同
- **預期 Red**：首次接受離房卻未保存勝方
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-19 剛滿五秒拒絕在線當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／moves、sync、savedGame
- **意圖**：防止暫離門檻差一個時鐘單位
- **前置條件**：Fixture「HTTP 一手」；小華於 T+4 sync、小明維持 T
- **輸入**：分獨立局於 T+4.999999、T+5、T+5.000001，小華送第 2 手欄 2
- **觀測通道**：HTTP 回應後首讀 savedGame 與 moves，再由小華同步看 paused；落子判定的獨立交易見 DB-11。
- **預期輸出**：T+4.999999 為 200 且兩手；等於及超過皆 409 GAME_PAUSED，只有一手，後續 sync 為 paused
- **必須不變**：拒絕樣本的首手和 in_progress 結果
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
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「逾期者同步僅能讀裁定」
- **前置條件**：Fixture「HTTP 一手・對手在線」
- **輸入**：小明於 T+30 sync，再於 T+31 原憑證 sync
- **觀測通道**：每次 HTTP 回應後立即 savedGame、members、moves；首讀前不另發同房請求。相同交易前提的寫入歸因見 DB-12，HTTP 另受排程限制。
- **預期輸出**：兩次 200、canAct=false、status=finished、game.result=timeout 且小華勝，messages=[]；各次首讀均為同一終局
- **必須不變**：時間 T/T+26、原棋步與先手
- **預期 Red**：快照回 timeout，但首讀仍是 in_progress 或小明時間變 T+30
- **需求依據**：FR-010、FR-015、US2-4

#### BE-22 已到期的當前玩家落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「已到期的當前玩家落子遭拒」
- **前置條件**：Fixture「HTTP 空局」；小華 T+26 以原席同步，小明仍是當前席
- **輸入**：小明 T+30 送第 1 手欄 1
- **觀測通道**：每次 HTTP 回應後立即 savedGame、members、moves；首讀前不另發同房請求。相同交易前提的寫入歸因見 DB-09，HTTP 另受排程限制。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝，零手
- **必須不變**：棋局及先手、兩席時間 T/T+26
- **預期 Red**：拒絕正確但首次 savedGame 仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-23 逾期者離房遭拒但保存裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「逾期者離房遭拒但保存裁定」
- **前置條件**：Fixture「HTTP 一手・對手在線」
- **輸入**：小明 T+30 發新 leave
- **觀測通道**：每次 HTTP 回應後立即 savedGame、members、moves；首讀前不另發同房請求。相同交易前提的寫入歸因見 DB-13，HTTP 另受排程限制。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝，兩席仍在
- **必須不變**：原棋步、先手、兩席與時間 T/T+26
- **預期 Red**：回 403 但原小明離席，或首讀仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-24 在線者落子前須落實對手逾時

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「在線者落子前須落實對手逾時」
- **前置條件**：Fixture「HTTP 一手・對手在線」；小華是下一手
- **輸入**：小華 T+30 送第 2 手欄 2
- **觀測通道**：每次 HTTP 回應後立即 savedGame、members、moves；首讀前不另發同房請求。相同交易前提的寫入歸因見 DB-14，HTTP 另受排程限制。
- **預期輸出**：409 GAME_FINISHED；首讀 timeout、小華勝，只一手
- **必須不變**：原首手及時間 T/T+26
- **預期 Red**：拒絕正確但首讀仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-25 在線對手離房保留已生效逾時勝方

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「在線對手離房保留已生效逾時勝方」
- **前置條件**：Fixture「HTTP 一手・對手在線」
- **輸入**：小華 T+30 leave
- **觀測通道**：每次 HTTP 回應後立即 savedGame、members、moves；首讀前不另發同房請求。相同交易前提的寫入歸因見 DB-15，HTTP 另受排程限制。
- **預期輸出**：200；首讀 timeout、小華勝，小華有效席消失
- **必須不變**：原首手、先手及小明最後確認 T
- **預期 Red**：離席卻保存 resignation 且小明勝
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-26 唯一尚未到期但暫離的對手落子遭暫停

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「唯一尚未到期但暫離的對手落子遭暫停」
- **前置條件**：Fixture「HTTP 一手・對手暫離」；小華是下一手
- **輸入**：小華 T+30 送第 2 手欄 2
- **觀測通道**：每次 HTTP 回應後立即 savedGame、members、moves；首讀前不另發同房請求。相同交易前提的寫入歸因見 DB-16，HTTP 另受排程限制。
- **預期輸出**：409 GAME_PAUSED；首讀 in_progress，只有一手
- **必須不變**：原首手、先手及時間 T/T+10
- **預期 Red**：回暫停但增加第 2 手，小華時間被改成 T+30 時也失敗
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-27 唯一尚未到期但暫離的對手離房

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「唯一尚未到期但暫離的對手離房」
- **前置條件**：Fixture「HTTP 一手・對手暫離」
- **輸入**：小華 T+30 leave
- **觀測通道**：每次 HTTP 回應後立即 savedGame、members、moves；首讀前不另發同房請求。相同交易前提的寫入歸因見 DB-08，HTTP 另受排程限制。
- **預期輸出**：200；首讀 resignation、小明勝，小華已離席
- **必須不變**：原首手及小明最後確認 T
- **預期 Red**：離席卻保存 timeout 且小華勝
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-28 尚在期限的對手同步返回取得逾時勝利

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「尚在期限的對手同步返回取得逾時勝利」
- **前置條件**：Fixture「HTTP 一手・對手暫離」
- **輸入**：T+30 小明 sync；T+39 小華 sync
- **觀測通道**：每次 HTTP 回應後立即 savedGame、members、moves；首讀前不另發同房請求。相同交易前提的寫入歸因見 DB-17，HTTP 另受排程限制。
- **預期輸出**：第一次 200 paused、canAct=false、messages=[]，首讀仍 in_progress；第二次 200 finished、timeout 小華勝，首讀同一終局且小華最後確認 T+39
- **必須不變**：原首手與小明最後確認 T
- **預期 Red**：小華返回得到 timeout 勝方但首讀仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-29 等待中的到期玩家不能續期

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「等待中的到期玩家不能續期」
- **前置條件**：Fixture「HTTP 一手・對手暫離」
- **輸入**：以不同樣本在 T+30、T+30.000001 小明原憑證 sync，不操作小華，至 T+40 小明再 sync
- **觀測通道**：每次 HTTP 回應後立即 savedGame、members、moves；首讀前不另發同房請求。相同交易前提的寫入歸因見 DB-18，HTTP 另受排程限制。
- **預期輸出**：第一次 200 paused、canAct=false、messages=[]，首讀無終局；T+40 為 void、winnerMemberId=null，首讀亦保存 void
- **必須不變**：時間 T/T+10、既有棋步及先手
- **預期 Red**：到期小明第一次同步後的最後確認時間不再是 T
- **需求依據**：FR-010、FR-015、US2-4

#### BE-30 逾期重播仍回原棋步收據

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「逾期重播仍回原棋步收據」
- **前置條件**：Fixture「HTTP 一手・對手在線」；保留原棋步操作鍵、狀態與收據
- **輸入**：小明 T+30 以原 operationId 和同本文重送 T 的第 1 手欄 1
- **觀測通道**：每次 HTTP 回應後立即 savedGame、members、moves；首讀前不另發同房請求。相同交易前提的寫入歸因見 DB-10，HTTP 另受排程限制。
- **預期輸出**：200 原收據，room 為 finished、timeout、小華勝、canAct=false、messages=[]；首讀為同一終局
- **必須不變**：原首手、先手、雙席時間 T/T+26
- **預期 Red**：回原棋步收據且顯示終局，但首讀仍是 in_progress
- **需求依據**：FR-010、FR-015、US2-4、FR-016

#### BE-31 不同到期先後使用生效瞬間

- **類型**：TDD Slice
- **介面／seam**：B3／OnlineRoom.evaluate、checkIn
- **意圖**：防止只看評估當下是否在線
- **前置條件**：環境「時間」「先手」；OnlineRoom 以紅先及欄序列 1 建構
- **輸入**：evaluate(T,T+26,T+56)；另起同局 evaluate(T,T+10,T+30)，接著以黃席 checkIn(T,T+10,T+39)
- **觀測通道**：RoomState 及 GameSnapshot
- **預期輸出**：第一組 timeout 小華勝；第二組先 paused 再 timeout 小華勝
- **必須不變**：一手的落點與先手
- **預期 Red**：第一組作廢，或第二組等待中提前裁定
- **需求依據**：FR-010、US2-4

#### BE-32 手數跨重啟保存且房碼不能接管

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D2、D3／sync、join、savedGame
- **意圖**：防止重啟後丟失原位或已確認棋步
- **前置條件**：各樣本用 Fixture「HTTP 一手」。進行中樣本於 T+1 停服務；認輸樣本先於 T+1 由小華原席離房並唯讀確認小明勝，再停服務。兩樣本都保留同庫，以 T+6 啟動。
- **輸入**：各樣本先唯讀同一庫。進行中樣本小美以舊房碼及暱稱小美加入，再由小華原憑證同步、小明原憑證同步。認輸樣本由小明原憑證同步。
- **觀測通道**：首個同房同步前，以 savedGame、moves、members 唯讀既存棋步、席位及終局；再讀 join 與 sync 回應
- **預期輸出**：進行中樣本於同步前保存原棋局、一手及兩個有效席；小美遭 409 拒絕，兩原席同步後仍是小華下一手。認輸樣本於同步前保存原 resignation 且小明獲勝，原小明同步仍見同一結果。
- **必須不變**：原房碼、原第一手位置、已提交終局
- **預期 Red**：重啟回空盤或房外取得舊席位
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### AJ-02 隔離後恢復或到期裁決

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／原頁重整、等待重連及終局
- **意圖**：防止斷線後無法原位續局或看不到裁定
- **前置條件**：環境「瀏覽器」「時間」；按 AJ-01 前兩步兩頁開局，紅先
- **輸入**：
  1. T 小明點欄 1 並確認；隔離小明頁連線，保持小華可同步。
  2. 兩個獨立樣本均在 T+5 將小華最後同步設為 T+5，觀察並嘗試欄 2。
  3. 在 T+29 確認小華的同步回應後，暫留後續同步。續局樣本同時點讓小明恢復連線並重整；逾時樣本推進 T+30 才讓小明原頁重整。收到小明此次同步回應後，放行小華接下來的同步，確認兩頁畫面。
- **觀測通道**：兩頁房碼、席位、畫面棋盤、手數、回合及可用欄
- **預期輸出**：
  1. 紅棋欄1列1、手數1。
  2. 小華見「等待重連」，欄停用，手數仍1。
  3. 前一樣本原頁恢復同房同席、輪到小華；後一樣本兩頁小華獲勝，棋盤鎖定。
- **必須不變**：原棋子、手數與原席
- **預期 Red**：斷線可落子，或重整盤面遺失／逾期換勝方
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-06 主動離房提示並鎖定勝負

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止對手在認輸後仍能落子
- **前置條件**：環境「瀏覽器」；按 AJ-01 前兩步開局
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
| POST/GET messages（OpenAPI、D4 DBML） | B4、D4 | 房內認證、Unicode 上限、順序、收據及重啟恢復 | 無已宣告的聊天 Store 方法；GET 無棋局裁定證據 | BE-33 |
| POST sync 及原成功操作重播（OpenAPI） | B3、B4 | 期限權限和快照訊息遮蔽 | 同步會續期或裁定，不能替代只讀 GET 或 savedGame | BE-41 |
| 畫面聊天室（UI §3 O4、§4–5） | F4 | 文字節點、順序、原頁重整、房外不可見 | 資料寫入來源 | AJ-03 |

POST messages（含原操作重播）是 BE-41～44 的原角色入口。對 BE-41 的到期重播（在線／暫離對手）、BE-42 到期新發訊、BE-43 在線合法發訊、BE-44 暫離尚有資格發訊，均保留 HTTP 原操作。Service 與 Store 公開宣告沒有發訊方法，領域邊界亦無聊天收據或提交效果。GET messages 為有權原席的唯讀清單，savedGame、members、moves 各讀真庫已提交結果；sync、排程或其他同房命令可能先處理裁定，其中只有 sync 會續期。無足夠同場控制時保留回應及首讀證據，不能從結果歸因給發訊本身。

#### BE-33 兩席同序讀到純文字

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D2／POST/GET messages、savedGame
- **意圖**：防止房內發訊改變棋局
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明送 messageText=你好；小華送 messageText=收到
- **觀測通道**：兩次 HTTP 發訊回應、兩人 GET、savedGame
- **預期輸出**：兩次 200；雙方讀序號 1 小明「你好」、2 小華「收到」
- **必須不變**：棋步、先手、結果；回應 game 的回合仍為小華
- **預期 Red**：訊息清單正確，但 savedGame 已變更棋步
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-34 字數以 Unicode 碼位計算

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

#### BE-35 純空白發訊拒絕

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

#### BE-36 房外讀取無內容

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

#### BE-37 房外發訊不寫入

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

#### BE-38 發訊重送只保存一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止發訊回應遺失後多新增一筆
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小華並行兩次用同鍵送 messageText=收到；把一次回應視為未交付再重試
- **觀測通道**：各次 HTTP、首次有權 GET 及 savedGame
- **預期輸出**：均 200 同收據，序號2只出現一次
- **必須不變**：序號1與既有棋步
- **預期 Red**：同一則訊息多了一個序號
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-39 純文字保存並跨重啟排序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止重啟後訊息純文字或順序變動
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小華送 messageText=<b>將軍</b>；兩人 GET；T+1 重啟同庫後以原憑證再 GET
- **觀測通道**：重啟前後 GET
- **預期輸出**：序號1小明「你好」，序號2小華原字串 <b>將軍</b>，發送者 ID 各是原席
- **必須不變**：已確認順序、文字與發訊者
- **預期 Red**：重啟後倒序或標記字元被剝除
- **需求依據**：FR-012、FR-015、US3-1

#### BE-40 到期讀取不能讀聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D3／GET messages、members
- **意圖**：防止到期者從只讀路徑洩漏訊息
- **前置條件**：Fixture「HTTP 有訊息」；小華 T+26 sync
- **輸入**：小明恰在 T+30 GET，小華同時段 GET
- **觀測通道**：兩次 GET 回應，前後以 members、moves、savedGame 唯讀；讀取本身不裁定
- **預期輸出**：小明 403 ROOM_FORBIDDEN、無訊息；小華 200 讀原清單
- **必須不變**：兩席時間 T/T+26、原棋步及棋局結果。若排程可能另寫裁定，僅以同場寫入證據判定 GET 是否改結果。
- **預期 Red**：到期者取得舊聊天或查詢續期
- **需求依據**：FR-010、FR-013

#### BE-41 到期重播收據仍遮蔽快照聊天

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D2、D3／POST messages、sync、savedGame、members
- **意圖**：防止重播讓到期者讀到其他訊息
- **前置條件**：各用 Fixture「HTTP 有訊息」；兩個樣本小華各於 T+26 或 T+10 以原席同步並發「收到」，保留小明 T 的原狀態及收據，以小華 GET 確認兩筆。
- **輸入**：各樣本小明於 T+30 同鍵同本文重送「你好」一次
- **觀測通道**：原 HTTP 回應；立即 savedGame、members、moves；再由仍有權小華 GET；最後才由小明 sync
- **預期輸出**：原 HTTP 200、原收據含本人「你好」。重播與同步快照均 canAct=false、messages=[]；在線樣本首讀 timeout 小華勝，暫離樣本快照 paused 且首讀仍 in_progress。
- **必須不變**：既有兩則清單、原棋步、兩席最後時間分別 T/T+26 或 T/T+10
- **預期 Red**：重播原收據正確但 room.messages 仍有「收到」，或在線樣本首讀仍 in_progress
- **需求依據**：FR-010、FR-013、FR-015、FR-016

#### BE-42 到期者新發訊遭拒仍要裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST/GET messages、savedGame、members
- **意圖**：防止拒絕發訊漏掉應保存的裁定
- **前置條件**：Fixture「HTTP 有訊息」；小華 T+26 sync
- **輸入**：小明 T+30 以新鍵送 messageText=新訊息
- **觀測通道**：HTTP 回應後先 savedGame/members，再小華 GET
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 timeout，小華勝；清單只一則
- **必須不變**：原棋步、時間 T/T+26 與原訊息
- **預期 Red**：HTTP 拒絕正確，但首次 savedGame 仍 in_progress
- **需求依據**：FR-010、FR-013、FR-015、FR-016

#### BE-43 在線成員發訊也要保存已生效勝負

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止合法聊天跳過已生效的逾時裁定
- **前置條件**：Fixture「HTTP 有訊息」；小華 T+26 sync
- **輸入**：小華 T+30 發 messageText=收到
- **觀測通道**：HTTP 回應後先 savedGame、members、moves，再小華 GET
- **預期輸出**：200，新增序號 2 的小華「收到」，room.status=finished，首讀已保存 timeout、小華勝
- **必須不變**：首手、兩人最後確認 T/T+26
- **預期 Red**：聊天成功但裁定仍 in_progress
- **需求依據**：FR-010、FR-012、FR-015

#### BE-44 仍可重連的暫離者發訊不算返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止聊天恢復在線並誤裁定
- **前置條件**：Fixture「HTTP 有訊息」；小華最後確認 T+10，小明 T
- **輸入**：小華 T+30 發 messageText=收到
- **觀測通道**：HTTP 回應後首次 savedGame、members、moves，再小華 GET
- **預期輸出**：200，序號2，room.status=paused、game.result=in_progress；兩人在線時間保存為 T/T+10
- **必須不變**：既有棋步、序號1及兩人期限
- **預期 Red**：發訊後小華被標在線或保存 timeout
- **需求依據**：FR-010、FR-012、FR-015

#### AJ-03 房內交換文字並重整

- **類型**：Acceptance Journey
- **介面／seam**：F2、F4、B4／聊天室與有權讀取
- **意圖**：防止使用者重整後看到不一致訊息
- **前置條件**：環境「瀏覽器」；按 AJ-01 前兩步開局，小明先點欄 1；另開獨立小美頁
- **輸入**：
  1. 小明在聊天輸入「你好」並傳送。
  2. 小華輸入「<b>將軍</b>」並傳送，兩頁看到後讀順序與棋局，再重整原小華頁，讀同一順序與棋局。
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
| NFR-001 | 落子確認到對手新盤與回合，2 秒內 | TDD Slice | FE-05 | 固定本機條件下可逐次用 2 秒直接斷言 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | DB-01、BE-01、BE-02、AJ-01 |
| FR-002 | US1 | DB-01、BE-02、BE-07 |
| FR-003 | US1 | DB-02、BE-03、AJ-01 |
| FR-004 | US1 | BE-05、AJ-01、FE-01、FE-05 |
| FR-005 | US1、US2 | DB-03、BE-05、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、DB-09、DB-11、DB-14、DB-16、BE-19、BE-22、BE-24、BE-26 |
| FR-006 | US1 | BE-08、BE-09、BE-10、AJ-01 |
| FR-007 | US1 | BE-06、BE-07 |
| FR-008 | US2 | DB-08、DB-15、BE-18、BE-25、BE-27、FE-06 |
| FR-009 | US2 | DB-04、DB-11、BE-19、AJ-02 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、AJ-02、BE-40、BE-41、BE-42、BE-43、BE-44 |
| FR-011 | US2 | BE-20、BE-32、AJ-02 |
| FR-012 | US3 | BE-33、BE-38、BE-39、BE-43、BE-44、AJ-03 |
| FR-013 | US3 | BE-34、BE-35、BE-36、BE-37、BE-40、BE-41、BE-42、AJ-03 |
| FR-014 | US3 | AJ-03 |
| FR-015 | US1、US2、US3 | DB-02、DB-03、BE-05、DB-04、DB-05、DB-06、DB-08、DB-09、DB-10、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-18、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-32、BE-33、BE-38、BE-39、BE-41、BE-42、BE-43、BE-44、AJ-03 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-01、BE-02、BE-03、BE-04、BE-07、BE-16、BE-17、DB-06、DB-08、DB-09、DB-10、BE-18、BE-30、BE-37、BE-38、BE-41、BE-42 |
| FR-017 | US1 | FE-02、FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | AJ-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | DB-03、BE-17 |
| SC-004 | US2、US3 | BE-20、BE-32、AJ-02、AJ-03 |
| SC-005 | US3 | BE-33、BE-36、AJ-03 |

情境對照見各案例的需求依據。FR-017、FR-018、NFR-001、SC-001、SC-002 由前端組驗證實際雙頁、模式或畫面輸出。FR-002、FR-005、FR-007、FR-016、SC-003 的拒絕、交易或併發保證由後端組驗證，瀏覽器操作難以精確定位個別交易。其他需求由上表列出的公開邊界提供互補證據。

## 風險與未涵蓋

- 各測試 seam 為規劃。research.md §1 的隔離根無可執行原應用，FE-02、FE-03 僅驗文件確認的同機與人機行為，缺既有 AI 策略細節。
- HTTP online context 的定時評估可能先於請求，亦可在回應至首讀之間補存。Clock 控制時間不證明先後。BE-19、BE-21～30、BE-40～44 只在有同場隔離或順序與寫入者證據時，才能把保存或無更新歸因給該 HTTP 操作。獨立 Store 各對應案識別相同交易效果，HTTP 授權、映射、瀏覽器與實際排程接線各保留原測試範圍。
- BE-41 的在線及暫離重播、BE-42～44 的拒絕及合法發訊共用上述限制，且無已宣告的等價聊天 Store 或 Service。仍驗原 HTTP 授權、收據、當前快照、清單及首次已保存結果。無同場控制時，無法判定是哪個入口寫入裁定。BE-40 的只讀不更新可由原時間與清單驗證，棋局結果若可受排程干擾，歸因仍須同場證據。
- savedGame/members/moves 沒有唯讀的持久 room.status 欄位。DB-16～18、BE-20/26/28/29、BE-41/44 的等待與恢復，依公開回應和終局有無分開斷言。當下快照 paused/playing 不證明該房狀態欄已提交。已離席者的最後在線時間亦不可由 members 讀取。
- FE-01 需可控制舊回應交付及後續新回應放行，才能排除畫面已倒退又被修復。真服務的交付控制尚待實作驗證。
- 交易中斷回滾的精準故障時點、各 read/write 在真實環境的競合順序，須確認對應控制能力。無公開聊天 Store 宣告，D4 透過 HTTP 及真庫重啟觀察。
