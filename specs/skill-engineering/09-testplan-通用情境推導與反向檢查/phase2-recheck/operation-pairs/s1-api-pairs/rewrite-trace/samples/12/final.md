# 測試計劃：四子棋線上雙人對戰

依據為同目錄 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。文件中的路徑以專案根為基準。下列測試為待實作規劃。

## 測試範疇

- 納入：FR-001～FR-018、NFR-001、SC-001～SC-005。
- 不納入：公開配對、會員、排行、對戰技能、線上再戰與單方重開、跨裝置接管、歷史對局清單，依 spec.md 的 Out of Scope。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1/O5、§4–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3 O2、§4–5 | US1、US2、US3 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom/joinRoom/markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove/GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom/leaveRoom/RoomSnapshot | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage/listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端 |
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
- **直接資料邊界**：按 research.md §3–4 以各案隔離 MySQL 庫建構 OnlineRoomStore。獨立 Store 案不啟動 HTTP context、瀏覽器或定時程序。前置操作完成後，以 savedGame、members、moves 取可用的唯讀基線，確認原棋局、手數、有效席及實際保存的最後在線時間。固定 Clock，僅放行案例指定的原角色與目標寫入，於回應或拒絕後立即以同一庫首讀；補充同步、GET 或重播依個案安排於首讀後。
- **期限整合**：HTTP 使用原 Bearer 及 online context；凍結 Clock 並不停止排程。同房其他前端同步在基線建立後暫緩到指定首讀完成，雙頁旅程依實際請求完成事件放行。HTTP 的保存歸因以同場隔離或可辨識寫入者的順序證據為準。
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
| Store 空局黃席 T+26 | 空局，輪小明 | Store 空局，小華原摘要 Store.sync，Clock=T+26，members 確認 T/T+26 | US2 DB-04 之後 |
| Store 一手黃席 T+26 | 一手，輪小華 | Store 一手，小華原摘要 Store.sync，Clock=T+26，members 確認 T/T+26 | US2 DB-04 之後 |
| Store 一手黃席 T+10 | 一手，輪小華 | Store 一手，小華原摘要 Store.sync，Clock=T+10，members 確認 T/T+10 | US2 DB-04 之後 |
| HTTP 空局黃席 T+26 | 空局，輪小明 | HTTP 空局，小華原 Bearer POST sync 於 T+26 完成，members 確認 T/T+26 | US2 BE-19 之後 |
| HTTP 一手黃席 T+26 | 一手，輪小華 | HTTP 一手，小華原 Bearer POST sync 於 T+26 完成，members 確認 T/T+26 | US2 BE-19 之後 |
| HTTP 一手黃席 T+10 | 一手，輪小華 | HTTP 一手，小華原 Bearer POST sync 於 T+10 完成，members 確認 T/T+10 | US2 BE-19 之後 |
| HTTP 訊息黃席 T+26 | 小明「你好」，一手，輪小華 | HTTP 有訊息，小華原 Bearer POST sync 於 T+26 完成，members 確認 T/T+26 | US3 BE-33 之後 |
| HTTP 訊息黃席 T+10 | 小明「你好」，一手，輪小華 | HTTP 有訊息，小華原 Bearer POST sync 於 T+10 完成，members 確認 T/T+10 | US3 BE-33 之後 |

## 測試案例

### 比對方式

數值、字串、空值與布林逐值相等。棋盤按頂列至底列、每列由左至右逐格比較；落點列號自底列 1 起算。列表按指定順序逐項相等。收據按合約欄位比較，快照另行比較；必須不變比較輸入前已觀察的指定欄位。未顯示或回應不含指查無該文字、元素或資料。次序依指定可觀測事件，門檻含等號。下文除同步外的 HTTP 寫入均帶上述 operationId；落子帶開局 gameId 及指定 turnNumber、columnNumber，準備與離開 body 只含 operationId。簡寫 create/join/ready/moves/sync/leave/messages 對應合約同名操作，除 GET messages 外均 POST。Store 命令使用各公開方法宣告的入參，有收據的新命令傳新 UUID，重播傳原操作 UUID 及對應 requestHash，席位命令傳原 tokenHash。首讀以原 roomId 讀 savedGame 和 members、原 gameId 讀 moves；比較已保存棋局 ID、先手、結果、勝方及依手數排序的欄序列，members 按席比較 ID、暱稱、準備及 lastSeenAt。從棋步依重力重建盤面；有終局的案例另比較勝方 ID，釋出席位後 members 只可比對仍有效的席。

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
- **觀測通道**：各拒絕前後對原房取 members、savedGame，拒絕後先取 HTTP 回應及唯讀結果；遇回應帶房／席識別時與原建立回應比對
- **預期輸出**：兩例各 409 OPERATION_CONFLICT
- **必須不變**：原房有效席集合、席 ID、暱稱及 ready，原房仍無已保存棋局
- **預期 Red**：回應接受改動或誤重播另一請求，或拒絕後原房出現額外席、準備或棋局
- **需求依據**：FR-016

#### BE-05 確認落子依重力且換手

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／moves、sync、savedGame
- **意圖**：防止合法棋步落在錯列
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：第一樣本小明第 1 手第 1 欄；第二樣本小明同樣先落第 1 手第 1 欄，首讀後小華第 2 手仍第 1 欄；各樣本完成目標手數的保存觀測後兩席 sync
- **觀測通道**：各手 HTTP 回應後立即以 savedGame、moves 確認原棋局、已保存手數與欄序；確認後才做雙方同步比對畫面所用快照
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
- **觀測通道**：辨識新與舊回應的同房 revision；舊回應實際交付後、下一個新回應交付前，讀兩頁棋盤、手數、回合與欄可用性
- **預期輸出**：兩頁維持紅棋欄1列1、手數1，小華「輪到你了」
- **必須不變**：新版本已顯示的棋盤、手數與回合
- **預期 Red**：畫面變回空盤或紅方回合
- **需求依據**：FR-004、US1-4

#### FE-02 同機與人機入口可用

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止同機雙人失去原有輪替
- **前置條件**：環境「瀏覽器」
- **輸入**：從模式選單選「同機雙人」，依次選欄 1、2，回模式選單
- **觀測通道**：同機畫面棋盤與模式選單
- **預期輸出**：欄 1 底格紅、欄 2 底格黃，兩手完成且可回模式選單
- **必須不變**：首手紅棋的落點在第二手完成後相同
- **預期 Red**：兩棋同色、第二手未寫入或無法回選單
- **需求依據**：FR-017、US1-8

#### FE-03 保留人機行棋

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單及人機棋盤
- **意圖**：防止人機一局無法按既有輪替完成一輪
- **前置條件**：環境「瀏覽器」
- **輸入**：選「人機對戰」，玩家選欄 1；電腦行棋期間嘗試再選欄 2
- **觀測通道**：棋盤、玩家與電腦席及行棋控制
- **預期輸出**：玩家首手落在欄 1 底格；電腦行棋時拒絕額外玩家輸入，完成一手合法回應後輪到玩家
- **必須不變**：電腦完成回應後玩家首手仍在原落點
- **預期 Red**：電腦行棋期間可多下，或沒有一手合法電腦回應便跳回玩家
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤沿用指定視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／對局畫面
- **意圖**：防止線上模式缺少指定棋色識別
- **前置條件**：環境「瀏覽器」；依 AJ-01 開局
- **輸入**：小明點欄 1、確認紅棋已顯示後，小華點欄 2、等待黃棋顯示，再讀兩顆棋子的計算色值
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
- **觀測通道**：同一計時時鐘上的起始頁 moves 成功回應，以及對手頁同一棋局顯示對應棋步與下一席回合的首次事件
- **預期輸出**：對手欄1列1為紅、手數1且顯示「輪到你了」，自確認起在 2 秒內完成
- **必須不變**：原房碼、雙方原席
- **預期 Red**：2 秒時對手頁仍為手數0或未換回合
- **需求依據**：FR-004、NFR-001、SC-002、US1-4

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 | 最早可用 |
| --- | --- | --- | --- | --- |
| Store.savedGame/members/moves（research.md §3 SELECT） | D1、D2、D3 | 首讀的棋局 ID、結果、勝方、棋步、有效席與在線時間 | 無唯讀房間狀態；in_progress 只表示棋局尚無終局 | DB-01～03 |
| Store.play/leave/sync（research.md §3–4） | B2、B3、D1、D2、D3 | 原操作、原憑證摘要、真庫及首讀，可辨識拒絕或重播有無提交成果 | HTTP 授權轉換、狀態碼、整合接線 | DB-04 |
| Store.assessRooms(Clock)（research.md §3–4） | B3、D2、D3 | 單獨定時評估可保存的裁定 | 特定玩家的命令效果、定時元件接線 | DB-05 |
| OnlineRoomService.play/leave/sync（research.md §3） | B2、B3 | 接受原 Authorization 的對應候選 | 摘錄欠獨立建構與真庫交易接線證據 | 待確認 |
| OnlineRoom.evaluate/checkIn/away/expired/play/resign/finish/snapshot（research.md §3） | B2、B3 | 領域計算、checkIn 的返回效果、領域狀態與快照 | 成員授權、交易與收據；領域結果無提交證據 | BE-08、BE-31 |
| Store.addMove/createGame（research.md §3） | D2 | 底層寫入 | 跳過原命令的期限、角色及收據條件 | 不採用於期限命令 |
| POST sync/moves/leave（OpenAPI）、離房及重整 UI（§3 O3、§4） | B2、B3、F3 | HTTP 原 Bearer、狀態碼、錯誤碼、快照及收據；雙頁操作與鎖盤 | HTTP 保存來源依「期限整合」；房間暫停的保存欠唯讀觀測 | BE-18、AJ-02 |

#### DB-04 同步才更新最後在線時間

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync、savedGame、members、moves
- **意圖**：防止合法同步漏保存原席續期
- **前置條件**：Fixture「Store 一手」；小明、小華最後確認皆 T
- **輸入**：T+2，小明以原紅席摘要與 Clock 呼叫 Store.sync
- **觀測通道**：sync 回傳後首次 savedGame、members、moves
- **預期輸出**：sync 成功，首讀小明 lastSeenAt=T+2
- **必須不變**：原棋局 ID、紅先、in_progress、第 1 手第 1 欄及小華 T
- **預期 Red**：小明快照已同步，首讀 lastSeenAt 仍為 T
- **需求依據**：FR-010

#### DB-05 排程補算依歷史時刻

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.assessRooms、savedGame、members
- **意圖**：防止延後評估用目前在線取代到期時在線
- **前置條件**：Fixture「Store 一手黃席 T+26」
- **輸入**：在獨立 Store 持續以同一庫，分樣本到 T+35、T+56 才以 Clock 呼叫一次 assessRooms
- **觀測通道**：assessRooms 完成後首次 savedGame、members、moves
- **預期輸出**：兩樣本均 timeout、小華勝。T+30 當時小華只經過 4 秒
- **必須不變**：首手、雙方在線時間 T/T+26
- **預期 Red**：T+35 保持等待或 T+56 作廢
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 雙到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.assessRooms、savedGame
- **意圖**：防止兩席逾時時任選勝方
- **前置條件**：分別以 Fixture「Store 一手」和「Store 一手黃席 T+10」建兩局
- **輸入**：兩席 T 的組於 T+30 首次 assessRooms；T/T+10 組於 T+40 首次 assessRooms
- **觀測通道**：評估後首次 savedGame、members、moves
- **預期輸出**：兩樣本結果 void、勝方 null
- **必須不變**：原棋局與首手、先手；兩組各保留 T/T、T/T+10
- **預期 Red**：保存 timeout 及任一勝方
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 暫離未到期的玩家可直接認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members
- **意圖**：防止離房被當成恢復在線而判逾時
- **前置條件**：Fixture「Store 一手黃席 T+10」
- **輸入**：小華以原認證摘要、不重送的 leave 操作 ID 於 T+30 離房
- **觀測通道**：leave 回應後首次 savedGame、members、moves
- **預期輸出**：棋局已保存 resignation，小明獲勝；小華席位已釋出
- **必須不變**：小明最後在線 T、首手
- **預期 Red**：小華成為逾時勝方或首讀仍為 in_progress
- **需求依據**：FR-008、FR-010、FR-015、US2-1、US2-4

#### DB-08 拒絕到期落子仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、savedGame、moves、members
- **意圖**：防止拒絕分支回滾應保存的逾時結果
- **前置條件**：Fixture「Store 空局黃席 T+26」
- **輸入**：T+30 由小明以原紅席摘要送第 1 手第 1 欄
- **觀測通道**：落子拒絕後首次 savedGame/moves/members
- **預期輸出**：落子未寫入，timeout 已保存且小華勝
- **必須不變**：小明最後確認 T、小華 T+26、空盤
- **預期 Red**：落子確遭拒，首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-09 重播舊棋步須先保存新裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3、B2／Store.play、savedGame、members、moves
- **意圖**：防止重播捷徑跳過應保存的裁定
- **前置條件**：Fixture「Store 一手黃席 T+26」；保留原 play 回傳的收據、操作 UUID 及本文
- **輸入**：T+30 小明以同摘要、同鍵重送第 1 手第 1 欄
- **觀測通道**：Store.play 結果、首次 savedGame、members、moves
- **預期輸出**：原棋步收據；首次 savedGame 為原棋局 timeout，winner 為小華 ID
- **必須不變**：第 1 手第 1 欄、紅先、原兩席及 T/T+26
- **預期 Red**：舊收據正確但首讀仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 落子的五秒暫離邊界

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play、savedGame、members、moves
- **意圖**：驗明由 play 自行評估暫離
- **前置條件**：Fixture「Store 一手」；小華 T+4 以原席 sync，首讀 T/T+4
- **輸入**：各獨立局在 T+4.999999、T+5、T+5.000001 由原小華送第 2 手第 2 欄
- **觀測通道**：目標 Store 回傳或拒絕後，立即 savedGame、members、moves；有多次操作時逐次首讀
- **預期輸出**：門檻前接受，首讀增加第 2 手第 2 欄；其餘兩案拒絕且首讀只有首手；三案均 in_progress、無勝方
- **必須不變**：第 1 手第 1 欄、原棋局 ID、紅先、兩原席與 T/T+4
- **預期 Red**：T+5 仍寫第 2 手，或門檻前提早拒絕
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-11 到期者同步保存裁定且不續期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync、savedGame、members、moves
- **意圖**：抓到只計算回傳、漏提交或誤續期
- **前置條件**：Fixture「Store 一手黃席 T+26」
- **輸入**：T+30 小明原席 sync，首讀後 T+31 小明再 sync
- **觀測通道**：目標 Store 回傳或拒絕後，立即 savedGame、members、moves；有多次操作時逐次首讀
- **預期輸出**：首次 savedGame 已為 timeout、小華勝；第二次回傳及首讀仍為同一裁定
- **必須不變**：第 1 手第 1 欄、原棋局 ID、紅先、兩原席與 T/T+26
- **預期 Red**：第一次只回終局、首讀仍 in_progress，或小明時間被更新
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 到期者離房拒絕仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave、savedGame、members、moves
- **意圖**：抓到拒絕時回滾裁定或暗中刪席
- **前置條件**：Fixture「Store 一手黃席 T+26」
- **輸入**：T+30 小明原席以新鍵離房
- **觀測通道**：目標 Store 回傳或拒絕後，立即 savedGame、members、moves；有多次操作時逐次首讀
- **預期輸出**：離房被拒，首讀已為 timeout、小華勝
- **必須不變**：第 1 手第 1 欄、原棋局 ID、紅先、兩原席與 T/T+26
- **預期 Red**：拒絕後小明席消失或首讀無終局
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 在線下一手遇已生效逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play、savedGame、members、moves
- **意圖**：抓到拒絕在線玩家卻沒有提交結果
- **前置條件**：Fixture「Store 一手黃席 T+26」
- **輸入**：T+30 小華原席送第 2 手第 2 欄
- **觀測通道**：目標 Store 回傳或拒絕後，立即 savedGame、members、moves；有多次操作時逐次首讀
- **預期輸出**：拒絕，首讀只有一手，結果 timeout、小華勝
- **必須不變**：第 1 手第 1 欄、原棋局 ID、紅先、兩原席與 T/T+26
- **預期 Red**：拒絕後首讀 in_progress 或多一手
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-14 在線勝方離房仍保存逾時勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave、savedGame、members、moves
- **意圖**：抓到離開先判認輸或跳過期限
- **前置條件**：Fixture「Store 一手黃席 T+26」；操作前無終局
- **輸入**：T+30 小華原席以新鍵離房
- **觀測通道**：目標 Store 回傳或拒絕後，立即 savedGame、members、moves；有多次操作時逐次首讀
- **預期輸出**：離房成功，首讀 timeout、小華勝、只剩有效紅席
- **必須不變**：第 1 手第 1 欄、原棋局 ID、紅先、小明席與最後在線 T
- **預期 Red**：只回成功但首讀無終局，或保存 resignation
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### DB-15 暫離未到期的下一手不能落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play、savedGame、members、moves
- **意圖**：抓到暫離者落子被視為返回或被寫成裁定
- **前置條件**：Fixture「Store 一手黃席 T+10」
- **輸入**：T+30 小華原席送第 2 手第 2 欄
- **觀測通道**：目標 Store 回傳或拒絕後，立即 savedGame、members、moves；有多次操作時逐次首讀
- **預期輸出**：拒絕，首讀仍只有首手，in_progress、無勝方
- **必須不變**：第 1 手第 1 欄、原棋局 ID、紅先、兩原席與 T/T+10
- **預期 Red**：多一手、續期至 T+30 或錯誤保存終局
- **需求依據**：FR-005、FR-010、US2-4

#### DB-16 等待中的對手合法返回時保存逾時勝利

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync、savedGame、members、moves
- **意圖**：抓到等待分支續期或返回只計算結果
- **前置條件**：Fixture「Store 一手黃席 T+10」
- **輸入**：T+30 小明原席 sync，首讀後 T+39 只放行小華原席 sync
- **觀測通道**：目標 Store 回傳或拒絕後，立即 savedGame、members、moves；有多次操作時逐次首讀
- **預期輸出**：首個回傳房狀態 paused，首次讀仍 in_progress、T/T+10；第二次首讀 timeout、小華勝且小華更新至 T+39
- **必須不變**：第 1 手第 1 欄、原棋局 ID、紅先、兩原席與小明 T
- **預期 Red**：到期小明續期、等待提前終局，或小華返回後首讀無結果
- **需求依據**：FR-010、FR-015、US2-4

#### DB-17 等待至第二席到期的同步保存作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync、savedGame、members、moves
- **意圖**：抓到先誤續期或最終同步未提交作廢
- **前置條件**：Fixture「Store 一手黃席 T+10」；建立兩份獨立樣本
- **輸入**：小明分別於 T+30、T+30.000001 原席 sync；各首讀後均由小明於 T+40 再 sync
- **觀測通道**：目標 Store 回傳或拒絕後，立即 savedGame、members、moves；有多次操作時逐次首讀
- **預期輸出**：首個回傳房狀態 paused、首讀 in_progress；T+40 首讀 void、勝方 null
- **必須不變**：第 1 手第 1 欄、原棋局 ID、紅先、兩原席與 T/T+10
- **預期 Red**：首次續期，或 T+40 首讀未作廢、出現勝方
- **需求依據**：FR-010、FR-015、US2-4

#### DB-18 合法落子不延長原席期限

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play、savedGame、members、moves
- **意圖**：防止合法落子更新最後在線時間
- **前置條件**：Fixture「Store 空局」；兩席最後確認均 T
- **輸入**：T+1，小明以原席摘要和新鍵 play，原 gameId、第 1 手第 1 欄
- **觀測通道**：Store.play 回傳後首次 savedGame、members、moves
- **預期輸出**：落子成功，首讀第 1 手第 1 欄
- **必須不變**：原棋局、紅先、in_progress、有效雙席與 T/T
- **預期 Red**：棋步正確，但小明 lastSeenAt 變 T+1
- **需求依據**：FR-010

#### BE-18 進行中離房裁定認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／leave、savedGame、members、moves
- **意圖**：防止進行中離開無終局
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明 T+1 以新鍵 leave，再重送同鍵
- **觀測通道**：首次 leave 回應後先讀 savedGame、members、moves；再重播並比對回應及讀值
- **預期輸出**：首次 200，首讀保存 resignation、小華勝、小明已離席；同鍵仍為原 HTTP 狀態與原收據、room=null
- **必須不變**：原棋局及首手、小華原席且在線時間 T；重送前後結果一致
- **預期 Red**：首次接受離房卻未保存勝方或未釋座位，或重播不回原收據
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-19 剛滿五秒拒絕在線當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／moves、sync、savedGame、members、moves 讀取
- **意圖**：防止暫離門檻差一個時鐘單位
- **前置條件**：Fixture「HTTP 一手」；小華於 T+4 原席 sync，members 確認 T/T+4
- **輸入**：分獨立局於 T+4.999999、T+5、T+5.000001，小華送第 2 手欄 2
- **觀測通道**：HTTP 回應及 savedGame、members、moves 首讀；後兩樣本再由小華 sync 觀察 paused；DB-10 提供孤立交易證據
- **預期輸出**：T+4.999999 為 200，增加第 2 手第 2 欄；達門檻兩組皆 409 GAME_PAUSED，只有一手，後續 sync 為 paused
- **必須不變**：三組原棋局、先手、in_progress 及首手；目標落子之後兩席時間維持 T/T+4
- **預期 Red**：等於 T+5 時落子仍寫入
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-20 原席在三十秒前可返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／sync、members
- **意圖**：防止排除最後一微秒內回來的原席
- **前置條件**：Fixture「HTTP 一手」；小華 T+28 以原席 sync，members 確認 T/T+28
- **輸入**：T+29.999999 小明原憑證 sync，首讀 members
- **觀測通道**：HTTP playing 快照；立即 savedGame、members、moves，原小明在線時間可歸因於他的同步
- **預期輸出**：200，playing，小明原席；小明最後在線 T+29.999999；小華仍為下一手
- **必須不變**：同房 ID、game.id、首手及小華最後在線 T+28
- **預期 Red**：回原席仍 paused，或首讀小明最後在線仍為 T
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-21 逾期者同步僅能讀裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP sync、savedGame、members、moves
- **意圖**：驗證到期同步只能讀裁定且不續期
- **前置條件**：Fixture「HTTP 一手黃席 T+26」
- **輸入**：小明於 T+30 原席 sync，首讀後於 T+31 再 sync
- **觀測通道**：各次 HTTP 回應後立即 savedGame、members、moves；首讀前只放行所列操作；對應獨立交易見 DB-11
- **預期輸出**：兩次 200、finished、timeout 小華勝、canAct=false、messages=[]；首讀同一 timeout、小華勝
- **必須不變**：原兩席及 T/T+26；原棋局 ID 及先手
- **預期 Red**：小明快照可落子、暴露聊天或原時間被續期
- **需求依據**：FR-010、FR-013、FR-015、US2-4

#### BE-22 已到期的當前玩家落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／HTTP moves、savedGame、members、moves
- **意圖**：驗證到期操作者仍為當前玩家時的拒絕
- **前置條件**：Fixture「HTTP 空局黃席 T+26」
- **輸入**：T+30 小明原 Bearer 送第 1 手第 1 欄
- **觀測通道**：各次 HTTP 回應後立即 savedGame、members、moves；首讀前只放行所列操作；對應獨立交易見 DB-08
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝、零手
- **必須不變**：原空盤、原兩席及 T/T+26；原棋局 ID 及先手
- **預期 Red**：拒絕由錯誤回合分支產生、寫入第 1 手，或首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### BE-23 逾期者離房遭拒但保存裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP leave、savedGame、members、moves
- **意圖**：驗證到期者離房遭拒且維持有效席
- **前置條件**：Fixture「HTTP 一手黃席 T+26」
- **輸入**：T+30 小明原 Bearer 發新 leave
- **觀測通道**：各次 HTTP 回應後立即 savedGame、members、moves；首讀前只放行所列操作；對應獨立交易見 DB-12
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝、兩原席仍有效
- **必須不變**：首手及 T/T+26；原棋局 ID 及先手
- **預期 Red**：回 403 後原紅席消失或首讀缺裁定
- **需求依據**：FR-010、FR-015、US2-4

#### BE-24 在線者落子前須落實對手逾時

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／HTTP moves、savedGame、members、moves
- **意圖**：驗證在線當前玩家落子遇已生效終局
- **前置條件**：Fixture「HTTP 一手黃席 T+26」
- **輸入**：T+30 原小華送第 2 手第 2 欄
- **觀測通道**：各次 HTTP 回應後立即 savedGame、members、moves；首讀前只放行所列操作；對應獨立交易見 DB-13
- **預期輸出**：409 GAME_FINISHED；首讀 timeout、小華勝、只有首手
- **必須不變**：首手、原兩席及 T/T+26；原棋局 ID 及先手
- **預期 Red**：回 409 卻增加棋步或首讀缺裁定
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### BE-25 在線對手離房保留已生效逾時勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP leave、savedGame、members、moves
- **意圖**：驗證在線勝方離房不改已生效逾時結果
- **前置條件**：Fixture「HTTP 一手黃席 T+26」
- **輸入**：T+30 原小華發新 leave
- **觀測通道**：各次 HTTP 回應後立即 savedGame、members、moves；首讀前只放行所列操作；對應獨立交易見 DB-14
- **預期輸出**：200；首讀 timeout、小華勝且有效黃席消失
- **必須不變**：首手、原紅席及其在線時間 T；原棋局 ID 及先手
- **預期 Red**：誤存 resignation 或有效黃席仍在
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### BE-26 唯一尚未到期但暫離的對手落子遭暫停

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／HTTP moves、savedGame、members、moves
- **意圖**：驗證暫離未到期的當前玩家不能用落子返回
- **前置條件**：Fixture「HTTP 一手黃席 T+10」
- **輸入**：T+30 原小華送第 2 手第 2 欄
- **觀測通道**：各次 HTTP 回應後立即 savedGame、members、moves；首讀前只放行所列操作；對應獨立交易見 DB-15
- **預期輸出**：409 GAME_PAUSED；首讀 in_progress、勝方 null、還是一手
- **必須不變**：首手、原兩席及 T/T+10；原棋局 ID 及先手
- **預期 Red**：拒絕但新增棋步、續期或暗存終局
- **需求依據**：FR-005、FR-010、US2-4

#### BE-27 唯一尚未到期但暫離的對手離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP leave、savedGame、members、moves
- **意圖**：驗證暫離未到期者主動離房是認輸
- **前置條件**：Fixture「HTTP 一手黃席 T+10」
- **輸入**：T+30 原小華發新 leave
- **觀測通道**：各次 HTTP 回應後立即 savedGame、members、moves；首讀前只放行所列操作；對應獨立交易見 DB-07
- **預期輸出**：200；首讀 resignation、小明勝且有效黃席消失
- **必須不變**：首手、原紅席及其在線時間 T；原棋局 ID 及先手
- **預期 Red**：離開被視為返回、小華被判獲勝或黃席未釋
- **需求依據**：FR-008、FR-010、FR-015、US2-1、US2-4

#### BE-28 尚在期限的對手同步返回取得逾時勝利

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP sync、savedGame、members、moves
- **意圖**：驗證等待中的另一席合法返回才成為逾時勝方
- **前置條件**：Fixture「HTTP 一手黃席 T+10」
- **輸入**：T+30 小明原席 sync，首讀完成後 T+39 小華原席 sync
- **觀測通道**：各次 HTTP 回應後立即 savedGame、members、moves；首讀前只放行所列操作；對應獨立交易見 DB-16
- **預期輸出**：第一次 200 paused、canAct=false、messages=[]，首讀 in_progress、T/T+10；第二次 200 finished、timeout 小華勝，首讀 timeout、小華勝且小華 T+39
- **必須不變**：首手、原兩席與小明 T；原棋局 ID 及先手
- **預期 Red**：小明讀等待即觸發終局、續期，或小華返回後保存結果缺失
- **需求依據**：FR-010、FR-013、FR-015、US2-4

#### BE-29 等待中的到期玩家不能續期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP sync、savedGame、members、moves
- **意圖**：驗證等待中的到期者不能續期、雙到期作廢
- **前置條件**：Fixture「HTTP 一手黃席 T+10」
- **輸入**：獨立樣本於 T+30、T+30.000001 小明原席 sync；首讀後不操作小華，T+40 小明再 sync
- **觀測通道**：各次 HTTP 回應後立即 savedGame、members、moves；首讀前只放行所列操作；對應獨立交易見 DB-17
- **預期輸出**：第一次 200 paused、canAct=false、messages=[]，首讀 in_progress；T+40 快照及首讀均為 void、勝方 null
- **必須不變**：首手、原兩席及 T/T+10；原棋局 ID 及先手
- **預期 Red**：小明在首次等待後續期，或 T+40 仍未作廢
- **需求依據**：FR-010、FR-013、FR-015、US2-4

#### BE-30 逾期重播仍回原棋步收據

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／HTTP moves、savedGame、members、moves
- **意圖**：分別驗證原收據與重播當下的受限快照
- **前置條件**：Fixture「HTTP 一手黃席 T+26」
- **輸入**：T+30 小明原 Bearer 及原 operationId 重送 T 的第 1 手第 1 欄
- **觀測通道**：各次 HTTP 回應後立即 savedGame、members、moves；首讀前只放行所列操作；對應獨立交易見 DB-09
- **預期輸出**：HTTP 狀態等於原 200、收據逐欄等於原收據；room finished、timeout 小華勝、canAct=false、messages=[]；首讀原棋局 timeout、小華勝
- **必須不變**：首手且未增加棋步、原兩席及 T/T+26；原棋局 ID 及先手
- **預期 Red**：原收據正確但快照未遮蔽或首讀漏存裁定
- **需求依據**：FR-010、FR-013、FR-015、FR-016、US2-4

#### BE-31 不同到期先後使用生效瞬間

- **類型**：TDD Slice
- **介面／seam**：B3／OnlineRoom.evaluate、checkIn
- **意圖**：防止只看評估當下是否在線
- **前置條件**：環境「時間」「先手」；OnlineRoom 以紅先及欄序列 1 建構
- **輸入**：evaluate(T,T+26,T+56)；另起同局 evaluate(T,T+10,T+30)，接著以黃席 checkIn(T,T+10,T+39)
- **觀測通道**：RoomState 及 GameSnapshot；結果為領域判定，等待轉勝的提交證據見 DB-16
- **預期輸出**：第一組 timeout 小華勝；第二組先 paused 再 timeout 小華勝
- **必須不變**：一手的落點與先手
- **預期 Red**：第一組作廢，或第二組等待中提前裁定
- **需求依據**：FR-010、US2-4

#### BE-32 手數跨重啟保存且房碼不能接管

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1、D2、D3／sync、join、savedGame、members、moves
- **意圖**：防止重啟後丟失原位或已確認棋步
- **前置條件**：Fixture「HTTP 一手」；T+1 停服務並保留原庫；終局分組在停服務前由小華 leave 並先確認 resignation、小明勝
- **輸入**：T+6 啟動後，在任何同步前唯讀原棋局、席位及棋步；小美以原房碼及暱稱「小美」join；小華原席先 sync、小明再 sync；終局分組僅由仍有效的小明 sync
- **觀測通道**：啟動後第一個同步前的 savedGame、members、moves；join 拒絕及原席各次 HTTP 快照
- **預期輸出**：啟動後首讀原棋局、原有效席與首手；終局分組首讀原 resignation、小明勝且黃席已釋。小美在原雙席分組 join 得 409（ROOM_FULL 或 ROOM_UNAVAILABLE）；兩原席同步後仍同房同局、輪小華；終局分組小明仍見原結果與勝方
- **必須不變**：原房碼、原第一手位置、已提交終局
- **預期 Red**：首次同步前查無原棋步、原席或終局，或小美能藉房碼接管原席
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### AJ-02 隔離後恢復或到期裁決

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／原頁重整、等待重連及終局
- **意圖**：防止斷線後無法原位續局或看不到裁定
- **前置條件**：環境「瀏覽器」「時間」；按 AJ-01 前兩步兩頁開局，紅先
- **輸入**：
  1. T 小明點欄 1 並確認；隔離小明頁連線，保持小華可同步。
  2. 兩個獨立樣本均在 T+5 將小華最後同步設為 T+5，觀察並嘗試欄 2。
  3. 兩個樣本均等待小華 T+29 的同步回應完成，暫緩其他同步；續局樣本於 T+29.999999 放行小明恢復連線並重整，逾時樣本在 T+30 放行。看到小明首次同步回應後才放行小華刷新盤面，依 Clock 及回應完成事件推進。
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
- **前置條件**：環境「瀏覽器」「時間」；按 AJ-01 前兩步開局，兩席在 T 確認在線
- **輸入**：T+1 小明點「離開房間」並確認「離開將判為認輸」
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
| POST messages 原請求及重播；GET messages（OpenAPI） | B4 | 原 Bearer 下的成功、拒絕、收據、遮蔽及有權清單；GET 只讀 | GET 無發訊或裁定效果；POST 的裁定提交歸因依「期限整合」 | BE-33、BE-40～44 |
| POST sync 與 Store.assessRooms（research.md §3） | B3、D2、D3 | 分別可續期或評估裁定；唯讀 savedGame/members/moves 可觀察原資料 | 同步與定時評估皆可能補寫裁定，不能替代 B4；現有 Service、Store 宣告及領域層欠等價發訊與收據交易入口 | BE-21、DB-05 |
| 畫面聊天室（UI §3 O4、§4–5） | F4 | 文字節點、順序、原頁重整、房外不可見 | 資料寫入來源 | AJ-03 |

#### BE-33 兩席同序讀到純文字

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D2／POST/GET messages、savedGame
- **意圖**：防止房內發訊改變棋局
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明送 messageText=你好；小華送 messageText=收到
- **觀測通道**：兩次 HTTP 發訊回應、各席有權 GET；首讀 savedGame 逐手比對既有棋步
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
- **觀測通道**：各次 HTTP 及首次 GET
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
- **觀測通道**：重啟前後原 Bearer GET，重啟後首次 GET 在其他同步或發訊前
- **預期輸出**：序號1小明「你好」，序號2小華原字串 <b>將軍</b>，發送者 ID 各是原席
- **必須不變**：已確認順序、文字與發訊者
- **預期 Red**：重啟後倒序或標記字元被剝除
- **需求依據**：FR-012、FR-014、FR-015、SC-004、US3-1、US3-3

#### BE-40 到期讀取不能讀聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／GET messages、savedGame、members、moves
- **意圖**：防止到期者從只讀路徑洩漏訊息
- **前置條件**：Fixture「HTTP 訊息黃席 T+26」；T+30 首次 GET 前唯讀棋局、席位及棋步作為比對基線；基線至兩次 GET 的首讀只安排這兩個讀取請求
- **輸入**：小明恰在 T+30 GET，小華同時段 GET
- **觀測通道**：兩次 HTTP GET 回應及各次立即 savedGame、members、moves；不插入 sync
- **預期輸出**：小明 403 ROOM_FORBIDDEN、無訊息；小華 200 讀原清單
- **必須不變**：兩席最後確認 T/T+26、既有棋步、基線棋局結果及勝方；如有可辨識的排程寫入，另記時點及歸因
- **預期 Red**：小明讀到房內清單，或 GET 本身續期、改棋步或補寫裁定
- **需求依據**：FR-010、FR-013

#### BE-41 到期重播收據仍遮蔽快照聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、GET messages、savedGame、members、moves
- **意圖**：防止重播讓到期者讀到其他訊息
- **前置條件**：分別用 Fixture「HTTP 訊息黃席 T+26」和「HTTP 訊息黃席 T+10」；保留小明原收據，各組在小華同步後由小華送「收到」，以有權 GET 確認有兩則不同作者訊息
- **輸入**：T+30 由小明以原 Bearer、原鍵及原本文重送「你好」。讀完原回應及 Store 首讀後，才由有權小華 GET；任何 sync 均在上述觀測之後
- **觀測通道**：原發訊重播狀態及收據、當前 room、首次 savedGame、members、moves，接著有權 GET
- **預期輸出**：兩組 HTTP 狀態皆等於原 200、原收據包含本人「你好」；兩組 room.canAct=false、messages=[]；在線組快照 finished，首讀 timeout、小華勝；暫離組快照 paused，首讀 in_progress、無勝方；兩組 GET 仍為序號 1 小明「你好」、2 小華「收到」
- **必須不變**：同棋局、首手、兩有效席；在線組 T/T+26、暫離組 T/T+10
- **預期 Red**：原收據仍正確但快照洩漏「收到」、重播新增訊息、錯續期或在線組首讀缺裁定
- **需求依據**：FR-010、FR-013、FR-015、FR-016

#### BE-42 到期者新發訊遭拒仍要裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST/GET messages、savedGame、members、moves
- **意圖**：防止拒絕發訊漏掉應保存的裁定
- **前置條件**：Fixture「HTTP 訊息黃席 T+26」
- **輸入**：小明 T+30 以新鍵送 messageText=新訊息
- **觀測通道**：HTTP 回應後先 savedGame、members、moves，再由小華 GET
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝；GET 只有序號 1 小明「你好」
- **必須不變**：原棋局 ID、首手、兩席 T/T+26 及原訊息
- **預期 Red**：HTTP 拒絕正確，但首次 savedGame 仍 in_progress 或清單多一則
- **需求依據**：FR-010、FR-013、FR-015、FR-016

#### BE-43 在線成員發訊也要保存已生效勝負

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST/GET messages、savedGame、members、moves
- **意圖**：防止合法聊天跳過已生效的逾時裁定
- **前置條件**：Fixture「HTTP 訊息黃席 T+26」
- **輸入**：小華原 Bearer 於 T+30 用新鍵發 messageText=收到
- **觀測通道**：HTTP 快照及收據；首次 savedGame、members、moves；最後小華 GET
- **預期輸出**：200，新增序號 2 小華「收到」；room.status=finished；首讀 timeout、小華勝；GET 順序為小明、小華
- **必須不變**：原棋局 ID、首手、兩人最後確認 T/T+26 及原序號 1
- **預期 Red**：聊天成功但首讀仍 in_progress，或小華被發訊續期
- **需求依據**：FR-010、FR-012、FR-015

#### BE-44 仍可重連的暫離者發訊不算返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST/GET messages、savedGame、members、moves
- **意圖**：防止聊天恢復在線並誤裁定
- **前置條件**：Fixture「HTTP 訊息黃席 T+10」
- **輸入**：小華 T+30 發 messageText=收到
- **觀測通道**：HTTP 回應後首讀 savedGame、members、moves；之後小華 GET
- **預期輸出**：200，序號 2 小華「收到」，room.status=paused；首讀 in_progress、勝方 null，兩席在線時間 T/T+10；清單仍按小明、小華排列
- **必須不變**：原棋局 ID、首手、序號 1 小明「你好」及兩席期限
- **預期 Red**：發訊後小華被標在線或保存 timeout
- **需求依據**：FR-010、FR-012、FR-015

#### AJ-03 房內交換文字並重整

- **類型**：Acceptance Journey
- **介面／seam**：F2、F4、B4／聊天室與有權讀取
- **意圖**：防止使用者重整後看到不一致訊息
- **前置條件**：環境「瀏覽器」；按 AJ-01 前兩步開局，小明先點欄 1；另開獨立小美頁
- **輸入**：
  1. 小明在聊天輸入「你好」並傳送。
  2. 小華輸入「<b>將軍</b>」並傳送，原小華頁重整。
  3. 小美只持房碼，嘗試由房外讀取該房訊息。
- **觀測通道**：同一原小華頁重整前及原頁返回後各讀聊天室順序、棋盤及回合，不另發訊；小明原頁及房外 GET 回應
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
| FR-005 | US1、US2 | DB-03、BE-05、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、DB-08、DB-10、DB-13、DB-15、BE-19、BE-22、BE-24、BE-26 |
| FR-006 | US1 | BE-08、BE-09、BE-10、AJ-01 |
| FR-007 | US1 | BE-06、BE-07 |
| FR-008 | US2 | DB-07、DB-14、BE-18、BE-25、BE-27、FE-06 |
| FR-009 | US2 | DB-10、BE-19、AJ-02 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、AJ-02、BE-40、BE-41、BE-42、BE-43、BE-44 |
| FR-011 | US2 | BE-20、BE-32、AJ-02 |
| FR-012 | US3 | BE-33、BE-38、BE-39、BE-43、BE-44、AJ-03 |
| FR-013 | US2、US3 | BE-21、BE-28、BE-29、BE-30、BE-34、BE-35、BE-36、BE-37、BE-40、BE-41、BE-42、AJ-03 |
| FR-014 | US3 | BE-39、AJ-03 |
| FR-015 | US1、US2、US3 | DB-02、DB-03、BE-05、DB-05、DB-06、DB-07、DB-08、DB-09、DB-11、DB-12、DB-13、DB-14、DB-16、DB-17、BE-18、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-27、BE-28、BE-29、BE-30、BE-32、BE-33、BE-38、BE-39、BE-41、BE-42、BE-43、BE-44、AJ-03 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-01、BE-02、BE-03、BE-04、BE-07、BE-16、BE-17、DB-08、DB-09、BE-18、BE-30、BE-37、BE-38、BE-41、BE-42 |
| FR-017 | US1 | FE-02、FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | AJ-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | DB-03、BE-17 |
| SC-004 | US2、US3 | BE-20、BE-32、AJ-02、BE-39、AJ-03 |
| SC-005 | US3 | BE-33、BE-36、AJ-03 |

情境對照見各案例的需求依據。FR-017、FR-018、NFR-001、SC-001、SC-002 的既有模式、實際畫面或雙頁延遲由前端組驗證，後端回應無法觀察。FR-002、FR-005、FR-007、FR-016、SC-003 的拒絕、交易或併發保證由後端組驗證，單靠瀏覽器畫面無法定位個別交易。裁定、席位和棋步的歸因範圍見下節。

## 風險與未涵蓋

- 各測試 seam 為規劃。research.md §1 的隔離根無可執行原應用，FE-02、FE-03 僅驗文件確認的同機與人機行為，缺既有 AI 策略細節。
- HTTP online context 中的定時評估或同房同步可在目標請求前、回應前或首讀前保存裁定。固定 Clock 已有參考入口，暫停、排空、辨識寫入順序或實際啟用排程仍待確認。無同場控制或獨立寫入順序證據時，首讀只表明該時點的資料，HTTP 的命令提交歸因仍待驗證。對應 Store 案提供原角色、原操作與真庫交易級證據；實際排程接線、HTTP 交易映射及 Bearer 至摘要的授權轉換仍需整合證據。
- savedGame、members、moves 可讀棋局結果及有效席，沒有唯讀房狀態欄位。paused 或 playing 只取自公開回傳，in_progress 只表示尚未保存終局。members 查不到已釋出席的最後在線時間；BE-04 也只能比對原房公開可讀資料，欠缺獨立的房間全集讀取。
- BE-40 的 GET 可單獨確認聊天權限；若排程無法隔離，棋局結果的變化不能直接歸給 GET。BE-41 的在線重播、BE-42 的到期拒絕及 BE-43 的在線發訊均缺等價的獨立 B4 寫入 seam，保存 timeout 的時點與來源仍受排程干擾。BE-41 暫離組及 BE-44 可觀察等待快照與尚無終局，房狀態保存及排程下的寫入歸因仍待取證。
- 精準交易故障注入與競合時序控制待確認，現況只規劃可觀察的拒絕、並行及首讀。FE-01 若無法控制舊回應交付並在新回應前讀畫面，無法排除新同步修復回退。
