# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[規格](./spec.md)、[系統分析](./plan.md)、[技術研究](./research.md)、[技術堆疊](./techstack.md)、[REST 合約](./contracts/openapi.yaml)、[資料規劃](./data/data-model.dbml)與 [UI 規劃](./ui/plan.md)。
- **不納入**：對戰技能依使用者決定排除。公開配對、會員及排行榜超出訪客邀請模式。線上再戰與單方重開超出單局流程。跨裝置接管與歷史對局清單超出原頁續局。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 先有席位、房間與合法對局。 |
| 2 | US2 離線後在期限內續局 | US1 | 用已確認一手的棋局驗證續局與裁定。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 用原頁重整與獨立席位驗證訊息保留。 |

每個故事依資料庫 TDD Slice、後端 TDD Slice、Acceptance Journey、前端 TDD Slice、NFR 驗證的順序開發。各案重新建立 Fixture。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5、§4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US2、US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、真 MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Node test runner、Playwright Chromium | `npm --prefix connect-four/frontend test`、`npm --prefix connect-four/frontend run test:e2e` |

## Seams

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| `OnlineRoomStore` 的 `createRoom`、`addMember`、`createGame`、`addMove`、`members`、`moves`、`savedGame` | D1、D2、D3 | 低階建立及唯讀觀測能否重現席位、棋步、結果、最後在線 | 低階寫入不能替代授權命令與收據 |
| `OnlineRoomStore` 的 `play`、`leave`、`sync`、`assessRooms` | D1、D2、D3 | 真 MySQL 中單一公開命令的保存與歸因 | HTTP Bearer 接線、排程啟動、畫面；參考宣告缺少 chat Store 命令 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、授權、操作收據與開局 | 畫面渲染 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 棋步拒絕、實際回應與原收據 | 程序是否由此端點獨自保存裁定 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 重連、認輸、裁定、對錯誤身分拒絕 | 有排程時僅憑最終結果無法辨別寫入來源 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 訊息送出、隔離、序號、唯讀重取，及跨重啟復原 | 無公開資料存取方法可直接測量訊息交易；GET 不觀測棋局 |
| 「線上雙人」房間、準備、欄按鈕、重整與聊天室 | F1、F2、F3、F4 | 實際操作、雙頁同步、外觀、斷線提示與純文字 | 不能只憑畫面歸因後端交易 |
| 「同機雙人」、「人機對戰」 | F1 | 既有模式基本操作 | 原 AI 選步細節 |

## 測試資料與環境

### 環境

- **隔離資料**：依 research.md §3–4，每案用新的 MySQL 8.4 Testcontainers 與 Flyway。用 `OnlineTestEnvironment.connect()` 建立 `OnlineRoomStore(env::connect)`。資料存取試驗準備已套用遷移的資料庫，且關閉啟動遷移所需的 context 後重建該案資料，再操作 Store。Store 隔離案從建立前提到首讀都不啟動 HTTP、排程或瀏覽器；需要重啟的案例在同案保持同一容器。
- **時間**：`OnlineTestEnvironment` 起點 T0 為 `2026-12-13T00:00:00Z`。HTTP 用 `advance(Duration)`，直接 Store 的時間參數用 T0 加案例所列秒數，Clock 參數取同一明定時點。另用單調時鐘量測 NFR。排程參考為 online profile 的 1 秒 fixed delay。凍結 Clock 只固定業務時點。
- **先手**：HTTP 快照用 `firstMemberId` 辨識先手 A，另一席為 B。雙頁也依「輪到你了」辨識先手並以其暱稱判定勝方。直接 Store 案指定「小明」先手。
- **操作資料**：HTTP 用各獨立分頁自行生成的 Bearer。直接 Store 以固定測試憑證的雜湊 A、B、C 綁定席位，請求摘要對應該案的指定操作及參數。HTTP 與 Store 當案第一次操作生成 UUID，除明示重送外使用新的 operationId。所有 roomId、gameId、memberId 引用建立時的值。
- **隔離頁面**：Chromium 每玩家獨立 BrowserContext。隔離服務使用 8194、5194，或依 `startHttp()` 取得該案實際 HTTP 埠。HTTP 案不啟動頁面輪詢；驗收旅程只用預定的兩頁。每次開始重建頁面與房間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 雙席棋局 | 小明、小華，房碼 K7M4PX | T0 用 Store `createRoom(roomId,"K7M4PX",A,"小明",hashA,T0)`、`addMember(roomId,B,"小華",YELLOW,hashB,T0)`、`createGame(roomId,gameId,A,T0)`。 | US1 DB-02 之後 |
| Store 一手棋局 | 小明的先手在第 1 欄 | 用 Store 雙席棋局，T0 呼叫 `addMove(gameId,1,1)`。 | US1 DB-02 之後 |
| HTTP 單席等候房 | 小明等候 | T0 以小明憑證 `POST /api/online/rooms`，`nickname="小明"`。使用回傳房碼。 | US1 BE-01 之後 |
| HTTP 雙席等候房 | 小明、小華 | HTTP 單席等候房。T0 以小華憑證帶回傳房碼與 `nickname="小華"` 呼叫 `POST /api/online/rooms/join`。 | US1 BE-02 之後 |
| HTTP 空盤 | A 先手、B 後手 | HTTP 雙席等候房，兩席依序用各自憑證 `POST /api/online/rooms/{roomId}/ready`。 | US1 BE-05 之後 |
| HTTP 一手棋局 | A 已落第 1 欄 | HTTP 空盤，A 用 `POST /api/online/rooms/{roomId}/moves`，`gameId` 用開局值、`turnNumber=1,columnNumber=1`。 | US1 BE-06 之後 |
| 雙頁七手資料 | 空盤起 [1,2,1,2,1,2,1] | 在「線上雙人」輸入小明，小華按房碼加入，兩頁點「準備」。依回合操作指定欄位。 | US1 FE-01 之後 |
| 雙頁一手 | 兩席在線，A 第 1 欄落子 | 用雙頁七手資料的建房及準備步驟，只落第 1 手。 | US1 FE-01 之後 |
| HTTP 一則訊息 | A 發「你好」 | HTTP 一手棋局，A 對房間 `POST /messages`、`messageText="你好"`。 | US3 BE-19 之後 |

## 測試案例

每個 TDD Slice 與 Acceptance Journey 使用紅燈 → 綠燈 → 重構，NFR 量測交由 `tasks` 排成 [非 TDD]。

比對方式：

- 「等於」逐值或逐欄位比較。「恰好」同時比較列舉內容與數量。「一致」比較指定欄位，陣列按原順序。
- 「包含」只要求指定欄位或文字存在。「不含」檢查指定資料未在回應或可見畫面出現。「鎖盤」指七個落子欄都不可用。
- 房間子路徑 `/ready`、`/moves`、`/sync`、`/leave`、`/messages` 接在 `/api/online/rooms/{roomId}`。棋步記法 `手數:欄` 即送具體 `turnNumber,columnNumber` 與該房 `gameId,operationId`。時點 T+n 均以 T0 加 n 秒計算。

### US1 與朋友從建房玩到終局（開發順序 1）

#### DB-01 保存房主席位

- **類型**：TDD Slice
- **介面／seam**：D1／Store createRoom、members
- **意圖**：防止建房後讀不到房主。
- **前置條件**：隔離資料、時間。
- **輸入**：T0 用 createRoom(roomId,"K7M4PX",A,"小明",hashA,T0)，隨即呼叫 members(roomId)。
- **觀測通道**：members 回傳。
- **預期輸出**：恰好一列，id=A、nickname=小明、ready=false、lastSeenAt=T0。
- **必須不變**：無，房間在本案建立。
- **預期 Red**：members 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 確認棋步可從新連線讀回

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store addMember、createGame、addMove、savedGame、moves
- **意圖**：防止確認的棋步未保存。
- **前置條件**：隔離資料、時間。T0 建立小明、K7M4PX。
- **輸入**：T0 加小華 B 至 YELLOW，建立 gameId 由 A 先手。addMove(gameId,1,1)；以新的 Store 連線來源立即查 savedGame(roomId) 及 moves(gameId)。
- **觀測通道**：savedGame 與 moves 回傳。
- **預期輸出**：savedGame.id=gameId、firstMemberId=A、result=in_progress；兩種讀取恰好一手 (gameId,1,1)。
- **必須不變**：房主身分 A 維持先手。
- **預期 Red**：moves 為空。
- **需求依據**：FR-003、FR-015

#### BE-01 建房重送保留原房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止重送建立第二間房。
- **前置條件**：隔離資料、操作資料。
- **輸入**：小明以同一 Bearer、operationId、nickname="小明" 呼叫兩次建房。
- **觀測通道**：兩次回應。
- **預期輸出**：兩次都是 201，兩份 receipt 相同，room.id、code、youMemberId 相同且存在。
- **必須不變**：無，房間在本案建立。
- **預期 Red**：第二次回傳不同 room.id。
- **需求依據**：US1-1、FR-001、FR-016

#### BE-02 最後空席只能分給一位訪客

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join、Store members
- **意圖**：防止兩位訪客同時取得最後一席。
- **前置條件**：HTTP 單席等候房。
- **輸入**：小華、小美以不同 Bearer、各自 operationId、原房碼同時加入；成功者用原請求重送。
- **觀測通道**：三個回應及完成後唯讀 members(roomId)。
- **預期輸出**：兩個競爭請求恰好一個 201、一個 409 ROOM_FULL；重送回同席原收據；members 恰好兩席。
- **必須不變**：原房主 A 不變。
- **預期 Red**：兩個競爭請求均 201。
- **需求依據**：US1-1、US1-2、FR-001、FR-002、FR-016

#### BE-03 等候房離開後原準備清除

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST /leave、Store members
- **意圖**：防止剩餘玩家帶著舊準備等待下位。
- **前置條件**：HTTP 雙席等候房。T0 小明以自己的 Bearer 送 POST /ready 一次。
- **輸入**：小華以自己 Bearer 送 POST /leave，重送同 operationId。完成後小美用回傳房碼加入。
- **觀測通道**：離開收據、離開後與補位後各一次 members(roomId)。
- **預期輸出**：原收據重播且 room=null；離開後恰好小明，ready=false；補位後恰好小明、小美。
- **必須不變**：小明 id 不變。
- **預期 Red**：離開後小明仍 ready=true。
- **需求依據**：US1-7、FR-007、FR-016

#### BE-04 空房房碼拒絕再次入房

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /leave、POST /api/online/rooms/join
- **意圖**：防止空房碼繼續接受入房。
- **前置條件**：HTTP 單席等候房。
- **輸入**：小明離開；小華用原房碼與 nickname="小華" 加入。
- **觀測通道**：加入回應。
- **預期輸出**：404、code=ROOM_NOT_FOUND。
- **必須不變**：無，房間應關閉。
- **預期 Red**：加入回 201。
- **需求依據**：US1-2、US1-7、FR-002、FR-007

#### BE-05 雙方準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /ready、Store savedGame
- **意圖**：防止準備重送取代開局。
- **前置條件**：HTTP 雙席等候房。
- **輸入**：兩席以各自 Bearer 送準備，小華用同 operationId 重送兩次；以兩案分別驗證抽籤來源挑第一席或第二席。
- **觀測通道**：回應的 game、receipt 與唯讀 savedGame。
- **預期輸出**：開局 6×7 全空、moveCount=0、firstMemberId 指向受控抽籤指定成員；重送 game id 和原收據一致，savedGame 指向該局。
- **必須不變**：原成員 id 與席色不變。
- **預期 Red**：重送獲得第二個 game id。
- **需求依據**：US1-3、FR-003、FR-016

#### BE-06 同一手同時提交只落一顆

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、Store moves
- **意圖**：防止重複應用已確認棋步。
- **前置條件**：HTTP 空盤。
- **輸入**：A 用同 operationId 同時送兩次 1:1。
- **觀測通道**：兩次回應與首次唯讀 moves(gameId)。
- **預期輸出**：兩次 200、同一 receipt.move；rowNumber=1，room.game.moveCount=1、currentMemberId=B；moves 恰好一手 1:1。
- **必須不變**：firstMemberId 與原 gameId 不變。
- **預期 Red**：讀到兩手或換回 A。
- **需求依據**：US1-4、FR-004、FR-005、FR-016、SC-003

#### BE-07 錯誤玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、Store savedGame、moves
- **意圖**：防止錯誤玩家落子被接受。
- **前置條件**：HTTP 一手棋局
- **輸入**：A 重用自己的憑證，用新 operationId 送 2:2。
- **觀測通道**：錯誤回應；請求前與回傳後立即唯讀 savedGame(roomId)、moves(gameId)。
- **預期輸出**：回應 409 WRONG_TURN。
- **必須不變**：原棋步序列、手數、結果及勝方一致。
- **預期 Red**：回應成功或首次唯讀結果已有額外棋步。
- **需求依據**：US1-5、FR-005

#### BE-08 錯誤手數落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、Store savedGame、moves
- **意圖**：防止錯誤手數落子被接受。
- **前置條件**：HTTP 一手棋局
- **輸入**：B 用新 operationId 送 1:2。
- **觀測通道**：錯誤回應；請求前與回傳後立即唯讀 savedGame(roomId)、moves(gameId)。
- **預期輸出**：回應 409 STALE_TURN。
- **必須不變**：原棋步序列、手數、結果及勝方一致。
- **預期 Red**：回應成功或首次唯讀結果已有額外棋步。
- **需求依據**：US1-5、FR-005

#### BE-09 滿欄落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、Store savedGame、moves
- **意圖**：防止滿欄落子被接受。
- **前置條件**：HTTP 空盤。先交替完成第 3 欄 6 手。
- **輸入**：A 送 7:3。
- **觀測通道**：錯誤回應；請求前與回傳後立即唯讀 savedGame(roomId)、moves(gameId)。
- **預期輸出**：回應 409 COLUMN_FULL。
- **必須不變**：原棋步序列、手數、結果及勝方一致。
- **預期 Red**：回應成功或首次唯讀結果已有額外棋步。
- **需求依據**：US1-5、FR-005

#### BE-10 欄位越界

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、Store savedGame、moves
- **意圖**：防止欄位越界被接受。
- **前置條件**：HTTP 一手棋局
- **輸入**：B 送 2:8。
- **觀測通道**：錯誤回應；請求前與回傳後立即唯讀 savedGame(roomId)、moves(gameId)。
- **預期輸出**：回應 400 INVALID_COLUMN。
- **必須不變**：原棋步序列、手數、結果及勝方一致。
- **預期 Red**：回應成功或首次唯讀結果已有額外棋步。
- **需求依據**：US1-5、FR-005

#### BE-11 終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、Store savedGame、moves
- **意圖**：防止終局後落子被接受。
- **前置條件**：HTTP 空盤。先完成 [1,2,1,2,1,2,1]。
- **輸入**：B 送 8:2。
- **觀測通道**：錯誤回應；請求前與回傳後立即唯讀 savedGame(roomId)、moves(gameId)。
- **預期輸出**：回應 409 GAME_FINISHED。
- **必須不變**：原棋步序列、手數、結果及勝方一致。
- **預期 Red**：回應成功或首次唯讀結果已有額外棋步。
- **需求依據**：US1-5、FR-005、FR-016

#### BE-12 辨識橫直與兩種斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、Store savedGame
- **意圖**：防止合法連四結束後欠缺勝方。
- **前置條件**：每個向量各自使用 HTTP 空盤。
- **輸入**：A、B 依序提交欄序列：直 [1,2,1,2,1,2,1]；橫 [1,1,2,2,3,3,4]；斜 [1,2,2,3,7,3,3,4,7,4,6,4,4]；反斜為斜向量逐欄 c 改為 8-c。
- **觀測通道**：最後一手回應、唯讀 savedGame(roomId)。
- **預期輸出**：四組最後一手均為 connect_four、勝方 A，status=finished、currentMemberId 與 turnNumber 均為 null。
- **必須不變**：前綴棋步維持原順序。
- **預期 Red**：指定一種連四後仍 in_progress。
- **需求依據**：US1-6、FR-006

#### BE-13 第 42 手先檢查連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /moves、Store savedGame
- **意圖**：防止有勝方的滿盤被判和。
- **前置條件**：各向量重新使用 HTTP 空盤。
- **輸入**：交替走完 [7,3,4,5,1,5,5,7,4,1,3,3,2,4,1,2,7,1,5,2,1,4,5,7,3,2,2,5,4,2,1,3,6,7,4,3,7,6,6,6,6,6] 與 [3,5,7,5,3,6,2,7,1,3,2,5,2,1,3,3,7,3,1,1,1,1,5,4,4,4,7,6,4,7,4,4,6,2,7,2,2,6,5,5,6,6]。
- **觀測通道**：第 42 手回應、savedGame。
- **預期輸出**：兩盤 moveCount=42、status=finished。第一組 result=draw、winnerMemberId=null。第二組 result=connect_four、winnerMemberId=B。
- **必須不變**：確認的前 41 手不變。
- **預期 Red**：第二組被判 draw。
- **需求依據**：US1-6、FR-006

#### FE-01 雙頁完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人、欄按鈕
- **意圖**：防止兩頁無法共同完成並確認一局。
- **前置條件**：隔離頁面。
- **輸入**：
  1. 小明進「線上雙人」，用暱稱「小明」建房。
  2. 小華進「線上雙人」，用暱稱「小華」及小明頁房碼加入。
  3. 雙方各點一次「準備」。
  4. 依畫面辨識先手 A，A、B 交替點欄 [1,2,1,2,1,2,1]，每手等待雙頁確認。
- **觀測通道**：兩頁房碼、暱稱、棋盤、回合及欄按鈕。
- **預期輸出**：
  1. 小明看見房碼與「等待朋友加入」。
  2. 兩頁同房碼，分別可辨識自己的席位，兩席暱稱一致。
  3. 兩頁都顯示同一空棋盤和先手，只有 A 的可用欄開啟。
  4. 每手雙頁棋盤、手數與回合一致。第 7 手後兩頁均顯示 A 暱稱獲勝，第一欄底部四個 A 色棋子，且鎖盤。
- **必須不變**：房碼與雙方席位保持一致。
- **預期 Red**：第 7 手後任一頁看不到先手獲勝。
- **需求依據**：US1-1、US1-3、US1-4、US1-6、FR-001、FR-003、FR-004、FR-006、SC-001

#### FE-02 先看新版再收到舊回應

- **類型**：TDD Slice
- **介面／seam**：F2／線上雙人棋盤
- **意圖**：防止舊回應回退畫面。
- **前置條件**：雙頁一手。時間凍結，對手頁只送一個在途同步，攔截該回應並留存。
- **輸入**：令 A/B 按輪次完成第 2 手欄 2，先讓受測頁收到真後端新版，再交付留存的較低 revision 回應。
- **觀測通道**：攔截回應的 revision、受測頁棋盤、手數、回合與欄按鈕。
- **預期輸出**：兩回應確為同房且較低 revision 最後交付。
- **必須不變**：新版確認後的兩棋子、手數 2、當前玩家 A 及其操作狀態不變。
- **預期 Red**：舊回應交付後手數變回 1。
- **需求依據**：US1-4、FR-004

#### FE-03 既有模式還能落子

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人、人機對戰
- **意圖**：防止模式入口改壞既有對戰。
- **前置條件**：隔離頁面。
- **輸入**：各用新頁從模式選單進「同機雙人」或「人機對戰」；同機紅方點欄 1 黃方點欄 2，人機玩家點欄 1 並等待電腦一手。
- **觀測通道**：模式與棋盤、欄按鈕。
- **預期輸出**：同機底列第 1、2 欄各一顆紅、黃棋；人機看到人與電腦各一顆棋且電腦回合停用落子。兩模式皆可回模式選單。
- **必須不變**：無，棋局在本案建立。
- **預期 Red**：人機玩家落子後電腦一直不落子。
- **需求依據**：US1-8、FR-017

#### FE-04 線上採指定配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房間及棋盤
- **意圖**：防止畫面缺少指定棋子辨識方式。
- **前置條件**：雙頁七手資料。
- **輸入**：在 A 與 B 頁讀取外觀和棋子文字名稱。
- **觀測通道**：瀏覽器可見樣式、棋子文字名稱。
- **預期輸出**：背景 #0B1630、紅棋 #F76472、黃棋 #FFD15C，font-family 以 system-ui 起首並含 sans-serif。棋子有文字名稱。
- **必須不變**：原棋盤保持七手。
- **預期 Red**：兩種棋子顯示同色。
- **需求依據**：US1-8、FR-018

#### NV-01 兩前景頁同步一手最多兩秒

- **類型**：NFR 驗證
- **介面／seam**：F2、B2、B3／雙頁棋盤、POST /moves 與 POST /sync
- **意圖**：防止對手看見新棋盤與回合的時間超過兩秒。
- **前置條件**：隔離頁面，兩頁均前景且正常連線，無額外人工網路延遲。
- **量測步驟**：重建 10 間雙頁空盤。每局由先手點第 1 欄，以單調時鐘記錄成功落子回應確認時間，到對手畫面可見第 1 欄底列棋子、手數 1 與新回合的時間差。若畫面早於本端確認，視作已同步，記 0。
- **觀測通道**：落子成功回應的時間標記、對手頁面盤面及「輪到你了」首次可見時間。
- **通過門檻**：10 次均 ≤ 2 秒。
- **執行時機**：US1 TDD Slices 與 Acceptance Journey 都通過後。
- **需求依據**：US1-4、NFR-001、SC-002

### US2 離線後在期限內續局（開發順序 2）

#### DB-03 有效席位主動離開保存認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store leave、savedGame
- **意圖**：防止僅回報認輸但未提交結果。
- **前置條件**：Store 一手棋局；T0 雙方仍在線，沒有 HTTP 或排程。
- **輸入**：A 用 hashA、新 operationId、離開摘要及固定 T0 Clock 呼叫 leave；用同參數重送。
- **觀測通道**：第一次命令完成後立即 savedGame(roomId)，再重送並讀 savedGame；不呼叫 sync。
- **預期輸出**：首次 savedGame.result=resignation、winner=B；重送留住首次結果。
- **必須不變**：原棋步 1:1 與 gameId 不變。
- **預期 Red**：首次 savedGame.result=in_progress。
- **需求依據**：US2-1、FR-008、FR-015、FR-016

#### DB-04 Store 同步於 30 秒內恢復原資格

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync、members、savedGame
- **意圖**：防止期限內原玩家不能續期。
- **前置條件**：Store 一手棋局。T+26 用 B 憑證 sync(roomId,hashB,固定 T+26 Clock)，兩人上次時間為 A=T0、B=T+26。
- **輸入**：T+29 由 A 用 hashA 呼叫 sync(roomId,hashA,固定 T+29 Clock)。
- **觀測通道**：sync 的 Membership、以及其後立即 members(roomId)、savedGame(roomId)。
- **預期輸出**：回原 memberId=A，room.status=playing；A.lastSeenAt=T+29。
- **必須不變**：B.lastSeenAt=T+26、原一步棋與 in_progress 不變。
- **預期 Red**：回傳沒有 A 或 A.lastSeenAt 仍為 T0。
- **需求依據**：US2-3、FR-010、FR-011、FR-015

#### DB-05 到期的落子仍保存逾時終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync、play、savedGame、members
- **意圖**：防止超時落子拒絕時回滾應保存的終局。
- **前置條件**：Store 雙席棋局，A 先手。T+26 只由 B sync；T+30 前唯讀確認 A=T0、B=T+26，savedGame.result=in_progress。
- **輸入**：在 T+30 由到期且原輪到的 A 用 hashA、gameId、手數 1、欄 1、新 operationId 和該請求摘要呼叫 play；捕捉拒絕後首讀，沒有 HTTP、排程或任何後續命令。
- **觀測通道**：play 的拒絕結果與立即唯讀 savedGame(roomId)、moves(gameId)、members(roomId)。
- **預期輸出**：play 不確認棋步；首次 savedGame.result=timeout、winner=B；moves 為空。
- **必須不變**：A.lastSeenAt=T0、B.lastSeenAt=T+26；gameId 不變。
- **預期 Red**：play 遭拒，首讀仍是 in_progress。
- **需求依據**：US2-4、FR-005、FR-010、FR-015、FR-016

#### DB-06 當前可用席位落子先結算逾期對手

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync、play、savedGame
- **意圖**：防止在線玩家在對手到期後偷走一手。
- **前置條件**：Store 一手棋局，原輪到 B。T+26 只由 B sync；T+30 前唯讀確認 A=T0、B=T+26，棋局進行中。
- **輸入**：T+30 由 B 用 hashB、新 operationId 及該請求摘要呼叫 play(gameId,2,2,T+30)。
- **觀測通道**：拒絕結果及立即唯讀 savedGame、moves。
- **預期輸出**：首讀 savedGame.result=timeout、winner=B；moves 恰好 1:1。
- **必須不變**：原已確認棋步不變。
- **預期 Red**：首讀已多一手或結果仍 in_progress。
- **需求依據**：US2-4、FR-005、FR-010、FR-015、FR-016

#### DB-07 到期原席離開不能取代逾時

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store leave、savedGame、members
- **意圖**：防止到期席離開覆寫先到的逾時。
- **前置條件**：Store 一手棋局。T+26 只由 B sync；T+30 前唯讀確認 A=T0、B=T+26，result=in_progress。
- **輸入**：T+30 由到期的 A 用 hashA、新 operationId、離開摘要和固定 Clock 呼叫 leave。
- **觀測通道**：leave 的拒絕結果、立即 savedGame(roomId)、members(roomId)。
- **預期輸出**：沒有確認主動離開；首讀 result=timeout、winner=B。
- **必須不變**：仍保留原席位及 A.lastSeenAt=T0，原棋步不變。
- **預期 Red**：首讀 result=resignation 或 in_progress。
- **需求依據**：US2-4、FR-008、FR-010、FR-015、FR-016

#### DB-08 合資格席位離開也先結算對手逾時

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store leave、savedGame
- **意圖**：防止合資格玩家離開把自己的逾時勝改成對手的認輸勝。
- **前置條件**：Store 一手棋局。T+26 只由 B sync；T+30 前唯讀確認 A=T0、B=T+26，result=in_progress。
- **輸入**：T+30 由仍在線的 B 用 hashB、新 operationId、離開摘要和固定 Clock 呼叫 leave。
- **觀測通道**：leave 回傳及立即 savedGame(roomId)。
- **預期輸出**：首讀 result=timeout、winner=B。
- **必須不變**：原棋步不變。
- **預期 Red**：首讀 result=resignation、winner=A。
- **需求依據**：US2-4、FR-008、FR-010、FR-015、FR-016

#### DB-09 到期席同步回等待且不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync、members、savedGame
- **意圖**：防止已到期的原玩家重新取得期限。
- **前置條件**：Store 一手棋局。T+10 以 B 的 hashB 同步，A=T0、B=T+10。唯讀確認 in_progress。
- **輸入**：T+30 由 A 呼叫 sync(roomId,hashA,固定 T+30 Clock)。
- **觀測通道**：同步回傳及立即 members、savedGame。
- **預期輸出**：room.status=paused、result=in_progress；A.lastSeenAt=T0。
- **必須不變**：B.lastSeenAt=T+10，原棋步不變。
- **預期 Red**：A.lastSeenAt=T+30 或房間已恢復。
- **需求依據**：US2-4、FR-009、FR-010、FR-015

#### DB-10 定時評估保存雙方均到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store assessRooms、savedGame
- **意圖**：防止雙方均到期時猜測勝方。
- **前置條件**：Store 一手棋局，兩人均 T0；沒有 HTTP 或排程。
- **輸入**：唯讀確認 in_progress；T+30 呼叫 assessRooms(固定 T+30 Clock)，立即唯讀。
- **觀測通道**：savedGame 與 members，首讀前不送其他命令。
- **預期輸出**：result=void、winner=null。
- **必須不變**：原棋步與兩人最後在線時間不變。
- **預期 Red**：保存 timeout 或仍 in_progress。
- **需求依據**：US2-4、FR-010、FR-015、FR-016

#### DB-11 合資格的另一席返回確定逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync、savedGame、members
- **意圖**：防止另一位仍有資格玩家返回後不結算勝負。
- **前置條件**：Store 一手棋局。T+10 由 B sync；T+30 由 A sync 後立即觀測仍 paused 且原在線時間未變。
- **輸入**：T+31 由 B 用 hashB 和固定 T+31 Clock 呼叫 sync。
- **觀測通道**：sync 後立即 savedGame、members。
- **預期輸出**：首讀 result=timeout、winner=B。
- **必須不變**：原棋步、A.lastSeenAt=T0。
- **預期 Red**：首讀 result=in_progress，仍在等待。
- **需求依據**：US2-4、FR-010、FR-015

#### BE-14 五秒界線開始暫停

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／POST /sync、POST /moves、Store savedGame
- **意圖**：防止五秒門檻的前後判定相同。
- **前置條件**：各子案 HTTP 一手棋局；B 原輪到，A 不送續期請求。
- **輸入**：各在 T+4.999 與 T+5 由 B 同步，然後送 2:2。兩案各自固定時間。
- **觀測通道**：同步、落子回應及首讀 savedGame、moves。
- **預期輸出**：4.999 秒案同步為 playing、落子 200；5 秒案同步為 paused，落子 409 GAME_PAUSED。
- **必須不變**：暫停案保存原手數 1 與 in_progress。
- **預期 Red**：5 秒仍接受落子，或 4.999 秒提前暫停。
- **需求依據**：US2-2、FR-009

#### BE-15 真 HTTP 重啟返回原席位

- **類型**：TDD Slice
- **介面／seam**：B1、B3、D2、D3／POST /sync、POST /api/online/rooms/join、Store savedGame
- **意圖**：防止服務重啟後丟失原席位與棋步。
- **前置條件**：HTTP 一手棋局；同一容器。
- **輸入**：關閉第一個 startHttp() context，在 T+3 開第二個；A 用原憑證同步。C 使用自己的憑證與同房碼嘗試加入；另以 C 憑證同步。
- **觀測通道**：HTTP 回應與重啟前後各次 savedGame。
- **預期輸出**：A 回 200、原 room id、youMemberId、game id、原席色及原輪到 B；C 不能取得原席也無快照。
- **必須不變**：第 1 手與 in_progress 不變。
- **預期 Red**：A 回 403 或讀到空盤。
- **需求依據**：US2-3、FR-011、FR-015、SC-004

#### BE-16 到期落子 HTTP 合約保護終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /moves、Store savedGame、members
- **意圖**：防止到期落子仍被當成合法的新命令。
- **前置條件**：各子案 HTTP 空盤或一手棋局，分別讓到期角色 A 或在線的 B 是當前行棋者。T+26 B 同步、A=T0。
- **輸入**：T+30 A 送 1:1，或另一房由 B 送 2:2；等目標回應後立即唯讀，不送任何 sync。
- **觀測通道**：各回應、首次 savedGame、members。
- **預期輸出**：到期者拒絕 403 RECONNECT_EXPIRED；合資格者已有應確定終局時拒絕 GAME_FINISHED；首讀均 timeout、勝方 B。
- **必須不變**：各案的棋步序列不變，A 不續期。
- **預期 Red**：落子成功且多一手，或首讀未保存 timeout。
- **需求依據**：US2-4、FR-005、FR-010、FR-015、FR-016

#### BE-17 到期離開 HTTP 合約保護終局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /leave、Store savedGame、members
- **意圖**：防止到期競合被誤當成新認輸。
- **前置條件**：兩個獨立 HTTP 一手棋局；T+26 B 同步、A=T0。
- **輸入**：T+30 一案由 A 送離開，另一案由 B 送離開。
- **觀測通道**：離開回應、首次 savedGame、members。
- **預期輸出**：A 收 403 RECONNECT_EXPIRED；B 可離席；兩案首讀均 timeout、勝方 B。
- **必須不變**：原棋步不變；A 不能以逾時離開刷新最後在線時間。
- **預期 Red**：首讀錯判 resignation。
- **需求依據**：US2-4、FR-008、FR-010、FR-015、FR-016

#### BE-18 到期玩家同步只讀等待或裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /sync、Store savedGame、members
- **意圖**：防止已過期的同步重新取得行棋資格。
- **前置條件**：HTTP 一手棋局，T+10 僅 B 同步一次。
- **輸入**：T+30 A 用原憑證同步，首讀後分兩個房跑 T+31 B 返回，或雙方持續離線至 T+40 由 A 讀取。
- **觀測通道**：同步回應、每個步驟後 savedGame、members。
- **預期輸出**：T+30 回 200、status=paused、canAct=false；T+31 B 返回房為 timeout、勝方 B；T+40 雙方到期房為 void、winnerMemberId=null。
- **必須不變**：A.lastSeenAt=T0、盤面手數 1；終局一旦確定，即使 A 再同步也維持原結果。
- **預期 Red**：A 的同步使期限重新起算，或兩種分支得到相同結果。
- **需求依據**：US2-4、FR-010、FR-015、FR-016

#### FE-05 雙頁從斷線走到原位續局或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／棋盤、等待重連、原頁重整
- **意圖**：防止原玩家斷線後失去正確的續局或逾時路徑。
- **前置條件**：雙頁一手；各分支重建新房，T0 均在線。
- **輸入**：
  1. 隔離 A 的頁面連線，到 T+5 讓 B 同步。
  2. 在續局分支，到 T+26 讓 B 同步；T+29 恢復 A 連線並重整同一頁。
  3. 在逾時分支，不恢復 A；到 T+26 讓 B 同步，T+30 讓 B 讀取結果，再讓 A 返回。
- **觀測通道**：兩個頁面的房碼、席位、棋盤、回合、提示與欄按鈕。
- **預期輸出**：
  1. B 顯示「等待重連」，保留一手並鎖盤。
  2. 兩頁顯示原房、原席、原一手與 B 回合，只有 B 可落子。
  3. B 見自己獲勝及對手重連逾時，A 返回仍見同一裁定且鎖盤。
- **必須不變**：每個分支的房碼與原第 1 手保持。
- **預期 Red**：原頁重整後回到新房或丟失已落棋子。
- **需求依據**：US2-2、US2-3、US2-4、FR-009、FR-010、FR-011、FR-015、SC-004

#### FE-06 對局主動離開顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F3／「離開房間」確認
- **意圖**：防止主動離開後對手看不到終局。
- **前置條件**：雙頁一手，兩席均在線。
- **輸入**：A 點「離開房間」並確認告知認輸的對話框。
- **觀測通道**：B 頁棋盤、勝方文字與欄按鈕。
- **預期輸出**：B 看到自己的暱稱獲勝、A 已認輸並鎖盤。
- **必須不變**：先前第 1 手仍可見。
- **預期 Red**：B 繼續看見可以落子的回合。
- **需求依據**：US2-1、FR-008

### US3 在同一房間交換訊息（開發順序 3）

#### BE-19 訊息提交重送保留唯一序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D2／POST /messages、GET /messages、Store savedGame
- **意圖**：防止同訊息操作重送產生第二筆。
- **前置條件**：HTTP 一手棋局。
- **輸入**：A 用同 operationId 同時送兩次 messageText="你好"。兩次結束立即由 A、B 分別 GET /messages。
- **觀測通道**：兩個送出回應、兩個唯讀 GET 與 savedGame。
- **預期輸出**：兩次 200，receipt.message 相同；兩份讀取均恰好一則，sequenceNumber=1、nickname 為 A 暱稱、messageText=你好。
- **必須不變**：原棋步和結果不變；room.game.currentMemberId=B。
- **預期 Red**：兩份結果出現不同序號或 GET 讀到兩筆。
- **需求依據**：US3-1、FR-012、FR-015、FR-016、SC-005

#### BE-20 房外訪客不能讀訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET /messages
- **意圖**：防止僅持房碼的外人讀到房內訊息。
- **前置條件**：HTTP 一則訊息。
- **輸入**：C Bearer 對房間 GET /messages。
- **觀測通道**：C 回應、A 的唯讀 GET。
- **預期輸出**：C 回 403 ROOM_FORBIDDEN 且不含訊息；A 仍見「你好」。
- **必須不變**：A 的訊息序號與文字不變。
- **預期 Red**：C 回 200 且讀到「你好」。
- **需求依據**：US3-2、FR-013、SC-005

#### BE-21 房外訪客不能送訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST /messages、GET /messages
- **意圖**：防止房外訪客寫入房內序列。
- **前置條件**：HTTP 一則訊息。
- **輸入**：C Bearer 送 messageText="外人"。
- **觀測通道**：C 回應及 A 隨後唯讀 GET。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：A 唯讀清單恰好原一則。
- **預期 Red**：A 讀到「外人」。
- **需求依據**：US3-2、FR-013、FR-016

#### BE-22 純空白訊息不耗用序號

- **類型**：TDD Slice
- **介面／seam**：B4／POST /messages、GET /messages
- **意圖**：防止空白訊息進入清單。
- **前置條件**：HTTP 一則訊息。
- **輸入**：B 送 messageText="  "。
- **觀測通道**：回應與 A 隨後唯讀 GET。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：A 唯讀清單恰好原一則且 sequenceNumber=1。
- **預期 Red**：GET 可讀到空白訊息。
- **需求依據**：US3-2、FR-013

#### BE-23 訊息長度依 Unicode 碼位判定

- **類型**：TDD Slice
- **介面／seam**：B4／POST /messages、GET /messages
- **意圖**：防止 100 碼位的限制發生邊界偏移。
- **前置條件**：兩房各自建立 HTTP 一則訊息。
- **輸入**：B 在第一間送 100 個「😀」，在第二間送 101 個「😀」。
- **觀測通道**：各回應及 A 隨後唯讀 GET。
- **預期輸出**：第一間 200 且序號 2 的內容有 100 個相同碼位；第二間 400 MESSAGE_TOO_LONG。
- **必須不變**：第一間原訊息仍為序號 1；第二間恰好保留原清單。
- **預期 Red**：100 個遭拒，或 101 個成功。
- **需求依據**：US3-2、FR-013

#### BE-24 到期發訊息時按席位資格處理

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /messages、GET /messages、Store savedGame、members
- **意圖**：防止聊天繞過重連期限裁定。
- **前置條件**：兩間 HTTP 一手棋局，T+26 僅 B 同步；A=T0。各案確認原訊息序列為空、結果進行中及棋步 1:1。
- **輸入**：T+30 在一案由 A 送「到期訊息」，另一案由 B 送「在線訊息」。回應後先唯讀 savedGame、members，再用 B 讀 GET /messages；中間不送同步或離開。
- **觀測通道**：送出回應、首次 savedGame、members 與唯讀訊息清單。
- **預期輸出**：到期 A 收 403 RECONNECT_EXPIRED 且清單空；合資格 B 在終局可送訊息，200 且序號 1；兩案首讀 result=timeout、winner=B。
- **必須不變**：兩案 A.lastSeenAt=T0，原棋步 1:1。
- **預期 Red**：A 的訊息進入清單，或首讀仍是 in_progress。
- **需求依據**：US2-4、FR-010、FR-012、FR-015、FR-016

#### BE-25 聊天順序跨 HTTP 重啟保存

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D4／POST /messages、GET /messages、Store savedGame
- **意圖**：防止訊息依程序記憶體排序並隨重啟遺失。
- **前置條件**：HTTP 一手棋局，雙方在線。
- **輸入**：A 發「你好」，確認後 B 發「該你了」。同容器 T+3 重啟 HTTP；兩席以原憑證各讀 GET /messages。
- **觀測通道**：重啟後兩份清單與 savedGame。
- **預期輸出**：兩份恰好 [序號 1、A 暱稱、你好；序號 2、B 暱稱、該你了]。
- **必須不變**：原棋步 1:1、原結果不變。
- **預期 Red**：重啟後少訊息或順序顛倒。
- **需求依據**：US3-1、FR-012、FR-015、SC-004

#### FE-07 雙頁聊天及房外不可見

- **類型**：Acceptance Journey
- **介面／seam**：F3、F4／聊天室與原頁重整
- **意圖**：防止原頁重整或房外訪客看到錯誤的聊天內容。
- **前置條件**：雙頁一手與第三個獨立 BrowserContext。
- **輸入**：
  1. A 在聊天送「你好」，B 看見後送「該你了」。
  2. A 用原頁重整，B 保持原頁。
  3. C 以暱稱「小美」與相同房碼嘗試加入及讀取。
- **觀測通道**：A、B、C 畫面，聊天室發送者、內容、排序與棋盤。
- **預期輸出**：
  1. A、B 順序一致，先 A 的「你好」再 B 的「該你了」。
  2. A、B 訊息內容順序一致，原回合仍為 B。
  3. C 入房遭拒，畫面看不到任何房內訊息。
- **必須不變**：雙頁的一手盤面、回合與訊息順序保持。
- **預期 Red**：A 重整後清空聊天或 C 見到「你好」。
- **需求依據**：US3-1、US3-2、FR-012、FR-013、FR-015、SC-004、SC-005

#### FE-08 標記字元以純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止訊息被渲染成 HTML 元素。
- **前置條件**：雙頁一手。
- **輸入**：A 送 <b>將軍</b>。
- **觀測通道**：B 的聊天列文字及該列可見 DOM。
- **預期輸出**：可見訊息文字恰好 <b>將軍</b>，訊息節點下沒有由該字串渲染的 b 元素。
- **必須不變**：盤面及輪到 B 的狀態不變。
- **預期 Red**：畫面只看到渲染加粗的「將軍」。
- **需求依據**：US3-3、FR-014

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 對手前景頁在 2 秒內看見落子與新回合 | NFR 驗證 | NV-01 | 需要真後端和可見畫面做時間量測。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-04 |
| FR-003 | US1 | DB-02、BE-05、FE-01 |
| FR-004 | US1 | BE-06、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-06、BE-07、BE-08、BE-09、BE-10、BE-11、DB-05、DB-06、BE-16 |
| FR-006 | US1 | BE-12、BE-13、FE-01 |
| FR-007 | US1 | BE-03、BE-04 |
| FR-008 | US2 | DB-03、DB-07、DB-08、BE-17、FE-06 |
| FR-009 | US2 | DB-09、BE-14、FE-05 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、BE-16、BE-17、BE-18、FE-05、BE-24 |
| FR-011 | US2 | DB-04、BE-15、FE-05 |
| FR-012 | US3 | BE-19、BE-24、BE-25、FE-07 |
| FR-013 | US3 | BE-20、BE-21、BE-22、BE-23、FE-07 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、BE-15、BE-16、BE-17、BE-18、FE-05、BE-19、BE-24、BE-25、FE-07 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-05、BE-06、BE-11、DB-03、DB-05、DB-06、DB-07、DB-08、DB-10、BE-16、BE-17、BE-18、BE-19、BE-21、BE-24 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | BE-06 |
| SC-004 | US2、US3 | BE-15、FE-05、BE-25、FE-07 |
| SC-005 | US3 | BE-19、BE-20、FE-07 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-02、BE-04 |
| US1-3 | US1 | BE-05、FE-01 |
| US1-4 | US1 | BE-06、FE-01、FE-02 |
| US1-5 | US1 | BE-07、BE-08、BE-09、BE-10、BE-11 |
| US1-6 | US1 | BE-12、BE-13、FE-01 |
| US1-7 | US1 | BE-03、BE-04 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | DB-03、FE-06 |
| US2-2 | US2 | BE-14、FE-05 |
| US2-3 | US2 | DB-04、BE-15、FE-05 |
| US2-4 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、BE-16、BE-17、BE-18、FE-05、BE-24 |
| US3-1 | US3 | BE-19、BE-25、FE-07 |
| US3-2 | US3 | BE-20、BE-21、BE-22、BE-23、FE-07 |
| US3-3 | US3 | FE-08 |


- FR-002、FR-007 與 FR-016 的房間競態與收據以後端回應及保存狀態為準。前端驗收確認兩頁流程或房外畫面。FR-014、FR-017、FR-018 由前端檢查渲染、模式操作及樣式，後端無法提供這些證據。NFR-001 與 SC-002 需要前端觀測與後端確認時間。

## 風險與未涵蓋

- **到期歸因與候選**：info.description 與 B2、B3、B4 合約要求先處理並保存應有的裁定再回操作結果，包含遭拒。FR-005 保護棋步及一般拒絕時的原結果。到期裁定由 FR-010 獨立生效。DB-05、DB-06、DB-07、DB-08 對各自所有必要角色維持真 MySQL、原成員雜湊、原回合資格及精確 T+30。各案先以 members 與 savedGame 確認尚未另寫，再在唯一命令回傳後立即唯讀；缺少保存會在其他寫入介入前失敗。這些 Store 命令是各自 HTTP 提交、離開的較小對應候選。B2、B3 HTTP 案保留實際 Bearer、驗證與回應。Store 邊界直接證明資料效果，HTTP 至 Store 的接線及排程控制須在實際實作中查證。
- **同步與定時評估**：DB-04、DB-09、DB-11 各自測原 A 期限內返回、到期 A 只讀等待、合資格 B 返回才裁定。HTTP /sync、Service.sync 和 Store.sync 能執行原身分返回。DB-10 的 Store.assessRooms 能單獨促成雙方到期作廢，但不具成員返回身分，不能抵用同步或原命令的證據。HTTP 或瀏覽器輪詢、Store.assessRooms 及 online 排程能先後裁定；另一次 /moves、/leave、POST /messages 或對手 /sync 也能觸發。HTTP case 儘量移除其他客戶端，受控 Clock 仍無法排除背景排程。
- **首讀選擇與其他候選**：只有 Store.members、moves、savedGame 摘錄是無業務寫入的狀態觀測。GET /messages 也是合約唯讀，但只能觀察聊天。POST /sync、Service.sync 與 Store.sync 會評估及可能續期，不能作命令後的首個裁定觀測。OnlineRoom 的 evaluate、finish、checkIn、play、resign 等公開方法能改記憶體，缺原命令認證、收據與持久化；相關房間低階 createGame、addMove、addMember 只供建立前提，不能完成同一業務效果。Service.play 與 Service.leave 的公開簽章保有 Authorization，已有聲明不足以證明可用獨立配置啟動且停掉排程，也缺直接建構證據，故保留 HTTP 加隔離 Store。
- **聊天到期**：BE-24 可證明 HTTP 可見拒絕或送出、留言未新增或正確新增、首讀有保存終局。到期 A 與可操作 B 均可能在排程先裁定後產生同樣結果。無已知聊天服務或 Store 公開發送宣告，GET /messages 也不執行發送，故無法以較小邊界補歸因。缺能隔離 online 排程的控制或可證明寫入來源及順序的公開觀測。若漏了命令自身評估，排程可能讓這兩案通過。5 秒 HTTP 暫停及合資格 B 返回案同樣不能單憑終態證明哪一處先寫；對應 Store 部分證據以上列案例為準。
- **交易中斷和時序**：plan.md 的交易錯誤回滾可用整合資料庫驗證，但未提供可精確斷在寫入與提交之間的公開入口。無法判定故障時是否只保存半筆或重試時是否重判。BE-02、BE-06、BE-19 以兩個請求競爭及重送觀測一致性，不能證明特定交易交錯。
- **參考與執行限制**：快照合約優先使用 code、canAct 與訊息收據，Java 摘錄不代表目前所有路由及資料映射已建好。測試環境參考固定先手來源為 0，另一分支需依 research.md 指定的可控抽籤來源完成接線後驗證。現有隔離根缺可執行應用。人機策略細節缺既有規格，FE-03 只驗可進入、輪到電腦及基本對戰。實際 MySQL、雙頁與 NFR 仍待實作後執行。
