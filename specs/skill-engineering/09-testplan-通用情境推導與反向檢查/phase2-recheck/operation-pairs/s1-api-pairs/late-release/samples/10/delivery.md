# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：spec.md 的需求與驗收情境、plan.md 的介面、techstack.md 與 research.md 的能力、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。參考宣告與查詢摘錄只用於判斷公開入口及觀測能力。
- **不納入**：
  - 線上技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管及歷史清單均為規格排除項目。
  - NFR-001 的量測使用本機無注入延遲的前景雙頁。真實網路延遲及背景分頁效能在其適用條件之外。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立准入、開局、行棋與同步的共用前提 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 從已確認一手的原房、原棋局及原憑證開始 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用已開局雙席、原頁重整，以及已確認的到期安排 |

- 順序與本功能的優先序一致。NFR-001 可用旅程中的單次上限斷言。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5、§4–5 | US1 | 前端畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3 O2、§4–5 | US1、US2 | 前端畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2、US3 | 前端畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot、Receipt | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、RoomSnapshot、info.description | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages、MessageList | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 公開規則、Testcontainers MySQL 新連線讀回、Spring Boot Test 真 HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面 | F1、F2、F3、F4 | Playwright Chromium 獨立頁面接真 HTTP 與 MySQL | `npm --prefix connect-four/frontend run test:e2e` |

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.createRoom/addMember/members`、`createGame/addMove/moves/savedGame` | D1、D2、D3 | 跨連線席位、最後在線、棋步與已提交裁定缺失 | HTTP 授權、狀態碼、顯示 |
| `OnlineRoomStore.sync/play/leave/assessRooms`，配合唯讀 `members/savedGame/moves` | D1、D2、D3 | 單一目標交易漏掉裁定、錯續期、錯增棋步、時間回放改判 | Bearer 解析、HTTP 接線、排程自動啟動、完整回應 |
| `OnlineRoom.play/snapshot/evaluate/checkIn/resign/finish` | B2、B3 | 棋盤運算及純領域時間分支（如實作採用此層） | 提交、授權與實際寫入者 |
| `POST /api/online/rooms`、`/join`、`/{roomId}/ready` | B1、D1、D2 | 准入、雙方準備、開局與重送 | 分頁身分保存 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D1、D2、D3 | 原 Bearer 的行棋權限、原收據及拒絕回應 | 單憑 HTTP 最終盤無法辨識裁定寫入者 |
| `POST /api/online/rooms/{roomId}/sync`、`/leave` | B3、D1、D2、D3 | 續局、等待、裁定、離房、原身分與回應 | 首讀若用 sync，可能自行補裁定或續期 |
| `POST/GET /api/online/rooms/{roomId}/messages` | B4、D1、D4 | 訊息准入、排序、重送、恢復，GET 可獨立讀訊息 | GET 讀不到棋局裁定、POST 缺已查證的較小等價入口 |
| O1–O5 與原分頁重整 | F1、F2、F3、F4 | 操作、提示、視覺、分頁隔離、回合、真雙頁同步與純文字呈現 | MySQL 首次寫入歸因及所有 HTTP 拒絕分支 |

候選公開操作以 research.md §2–4、參考宣告、最新 OpenAPI 及 DBML 比對。

- **發起者與效果**：HTTP 與 `OnlineRoomService.play/leave/sync` 吃原 Bearer。Service 宣告不足以建立無背景寫入的執行環境。Store 的 `play/leave/sync` 以原席的 tokenHash 執行對應業務交易，直接建立 Store，使用同一隔離 MySQL 且不啟動 HTTP context。各案用同一角色、棋局／回合、操作鍵與時間，逐一核對預期的保存結果；此層無法證明原 Bearer 解析、HTTP 狀態或 JSON，整合案保留。若實作的 Store 邊界缺少同一交易效果，對應歸因仍待驗證。
- **其他結果寫入者**：排程呼叫房間評估，`assessRooms` 可持久化同樣裁定，但沒有原操作者、授權或收據，只作明確觸發評估的目標。另一席 sync 可判定期限且使該席回來；leave 可認輸，play 可提交棋步，POST 訊息及操作重播亦可能先保存裁定。這些入口不能互代。create/join/ready 的原成功操作也可重播，只有同一原操作、身份與輸入才享原收據。原始准入、開局或獨立新增操作都不能代表過期重播。
- **讀取及較小邊界**：`savedGame`、`moves`、`members` 首讀走 SELECT。GET 訊息唯讀，但只返回訊息或拒絕。sync 會評估並可能續期。領域 evaluate、checkIn、resign、finish、play 及低階 createGame/addMove 可改領域或資料片段，缺少完整業務交易效果。聊天沒有已宣告的 Store 或 Service 發訊方法；不虛構較小入口。
- **最早可用**：Store 基礎讀寫自 DB-01–04，直接交易自 US2 的 DB-05 起。HTTP 與畫面各自待同名案例標示的首個入口建好後才可執行。參考程式提供宣告及部分 SELECT，尚無已執行的接線證據。

## 測試資料與環境

### 環境

- **資料庫**：每例獨立空白 MySQL 8.4 隔離資料庫，以 Flyway 準備。重啟案例保留同一資料庫及時鐘，完成後丟棄資料庫。唯讀觀測使用獨立連線。
- **時間**：業務時鐘 T0 = 2026-12-13T00:00:00Z，T+n 表示 T0 後 n 秒。測試明確推進時鐘。直接 Store 場景只啟動資料庫，所有變更依測試輸入順序提交，無 HTTP、輪詢或排程。HTTP 整合用隔離服務。原頁控制連線時抑制指定頁面的同步請求，其餘請求按步驟放行。HTTP 時鐘固定不能排除排程先寫入。
- **先手**：預設以可控先手來源選小明。雙方先手案例另選小華；NFR 以實際畫面和單調計時量測，業務 Clock 可保持固定。
- **身分與識別**：小明 A、小華 B、小美 C 各持獨立頁面憑證。Store 用各原憑證的雜湊。R、G、K 是建房回應的 `room.id`、開局回應的 `game.id`、建房回應的 `room.code`。直接業務 Store 案例的 R、G 與席位 ID 取自公開回傳，底層建置案例用測試提供的 UUID。每次新操作使用不同合法 UUID；`O(n)` 等於 `00000000-0000-4000-8000-` 加 n 的 12 位十進位補零。Store 的請求摘要按同一輸入取得，重送用原摘要。HTTP 簡寫以 create/join/ready/play/sync/leave/send/list 表示上表各公開路徑，play(g,t,c,o) 表示 `gameId=g, turnNumber=t, columnNumber=c, operationId=o`。準備與離房 body 僅 `operationId`。
- **資料庫輸入**：低階 Store 建置的測試 UUID 使用 O(901) 房、O(902) 棋局、O(903–905) 席位。底層建房使用房碼 K7M4PX。HTTP 的 K 始終由回應取值。
- **瀏覽器**：各用獨立前景 Chromium BrowserContext，測試服務規劃 8194／5194，驗收從首頁開始。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 等候房 | 小明，紅，未準備 | `createRoom(O(901), "K7M4PX", O(903), "小明", A 的雜湊, T0)` | US1 DB-01 後 |
| Store 雙席 | 小明與小華，未準備 | Store 等候房；`addMember(O(901), O(904), "小華", YELLOW, B 的雜湊, T0)` | US1 DB-02 後 |
| Store 棋局 | 雙席空棋盤，小明先手 | Store 雙席；`createGame(O(901), O(902), O(903), T0)` | US1 DB-03 後 |
| Store 一手 | 小明第 1 手第 1 欄，小華行第 2 手 | Store 棋局；`addMove(O(902), 1, 1)` | US1 DB-04 後 |
| Store 對局一手 | 真實原席、已提交第 1 手，A、B 最後在線均 T0 | 依 DB-05 的 registerRoom、joinRoom、雙方 ready 和 T0 sync；A 以 O(5) 行第 1 手第 1 欄；省略 DB-05 最後 T+4 的觀測用 sync | US2 DB-05 後 |
| HTTP 等候房 | 小明持 K 和紅席 | 小明 create `{"nickname":"小明","operationId":O(1)}` | US1 BE-01 後 |
| HTTP 雙席 | 小明、小華已入房 | HTTP 等候房；小華 join `{"nickname":"小華","code":K,"operationId":O(2)}` | US1 BE-02 後 |
| HTTP 單準備 | 小明已準備、小華未準備 | HTTP 雙席；小明 ready O(3) | US1 BE-03 後 |
| HTTP 空盤 | T0 開局，小明先手 | HTTP 單準備；小華 ready O(4)，兩席在 T0 各 sync 一次 | US1 BE-05 後 |
| HTTP 一手 | 第一手紅子落在欄 1 底，小華下一手 | HTTP 空盤；小明 play(G,1,1,O(5)) | US1 BE-06 後 |
| HTTP 六手 | 盤面欄 1、2 各三子，輪小明 | HTTP 空盤；按欄序 1,2,1,2,1,2，交替原席送第 1–6 手，操作 O(11–16) | US1 BE-06 後 |
| HTTP 直連四終局 | 小明七手直連四 | HTTP 六手；小明 play(G,7,1,O(17)) | US1 BE-11 後 |
| 雙頁空盤 | 兩頁已開局，小明先手 | 小明在「線上雙人」填暱稱建房，小華填暱稱及 K 加入，兩人按「準備」 | US1 FE-01 後 |
| 雙頁一手 | 小明第 1 手第 1 欄，小華下一手 | 雙頁空盤；小明按第 1 欄 | US1 FE-01 後 |
| HTTP 過期線 | 一手，小明最後在線 T0，小華在線至 T+28 | HTTP 一手；只放行小華於 T+4、8、12、16、20、24、28 的 sync，小明停在 T0，最後把時鐘推至 T+30 | US2 BE-20 後 |
| HTTP 首則訊息 | 小明「你好」，序號 1 | HTTP 一手；小明 send `{"operationId":O(61),"messageText":"你好"}`，保留回應 | US3 BE-29 後 |

## 測試案例

每個 TDD Slice 與 Acceptance Journey 是一個紅燈 → 綠燈 → 重構循環。`tasks` 把每個案例拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例不屬於 TDD 循環，由 `tasks` 排成 `[非 TDD]` 任務。

各欄位的用法：

- **前置條件** → Arrange：依「Fixtures」表的建立方式建立引用的 Fixture，再做本案例列出的步驟。TDD Slice 不以「接續」引用其他案例。
- **輸入** → Act：使用寫出的具體值。
- **觀測通道**：Assert 只從這裡列出的回應、回傳值或畫面讀值。
- **預期輸出** → Assert：本案例要驗證的一個行為結果。Acceptance Journey 的第 n 條對應輸入的第 n 步。
- **必須不變** → Assert：輸入前已經存在、輸入後必須相同的狀態。只從觀測通道讀取，不另做會改變狀態的操作。沒有這種狀態時寫「無」並寫出原因。
- **意圖**、**預期 Red** → 意圖驗證：意圖只寫一個要防止的錯誤；預期 Red 寫這個錯誤發生時，從觀測通道會讀到的值。功能還沒實作時的失敗（例如路由不存在的 404）不寫在預期 Red。
- **需求依據**：意圖被破壞時會違反的需求。流程經過、但沒有斷言的需求不列。
- **量測步驟**、**通過門檻**、**執行時機**：只用在 NFR 驗證。量測步驟寫重複的操作與次數，使用具體值；通過門檻寫可以直接判定通過或失敗的數值條件；執行時機寫在哪個案例或 User Story 之後執行。NFR 驗證的類型、介面／seam、意圖、前置條件、觀測通道與需求依據，用法同 TDD Slice。

比對方式：

- 「等於／仍是」比較實值。結構與「不變」逐欄比較指定基準，陣列保留順序，誤差門檻另列。沒指定的欄位不比對。
- 「恰好」限制成員、棋步、訊息數量，盤面未列棋子的位置皆空。盤面陣列由頂到底，棋步列號由底往上。
- 「整份回應不含」檢查回應標頭及內容無指定秘密或資料，畫面「顯示」比對可見文字，停用檢查按鈕實際不可操作。
- 「首次」指目標回傳後，在其他操作前的第一個獨立唯讀結果。「2 秒內」指伺服器落子確認到對手頁面兩項皆出現，差值 ≤ 2,000 ms；若確認時已顯示該已確認狀態，延遲記為 0。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：US1-1～US1-8、FR-001～FR-007、FR-015～FR-018、NFR-001、SC-001～SC-003
- **Independent Test**：由 FE-01 驗證

#### DB-01 房間席位跨連線讀回

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止建房漏存原席位
- **前置條件**：環境「資料庫」及「資料庫輸入」
- **輸入**：createRoom(O(901), "K7M4PX", O(903), "小明", A 的雜湊, T0)
- **觀測通道**：另一連線 members(O(901))
- **預期輸出**：恰好一席 O(903)，暱稱小明、RED、ready=false、lastSeenAt=T0
- **必須不變**：無，房間於本案建立
- **預期 Red**：members 回空清單
- **需求依據**：FR-001、FR-015

#### DB-02 補席持久化

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.addMember、members
- **意圖**：防止加入成功卻讀不到新席位
- **前置條件**：Fixture「Store 等候房」
- **輸入**：addMember(O(901),O(904),"小華",YELLOW,B 的雜湊,T0)
- **觀測通道**：回傳與另一連線 members(O(901))
- **預期輸出**：true，成員恰好小明、小華，小華 id=O(904)、YELLOW、ready=false、lastSeenAt=T0
- **必須不變**：小明席位讀值維持原值
- **預期 Red**：true 但只有小明
- **需求依據**：FR-002、FR-015

#### DB-03 讀回已提交棋局

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、savedGame
- **意圖**：防止棋局建立後讀不到原先手
- **前置條件**：Fixture「Store 雙席」
- **輸入**：createGame(O(901),O(902),O(903),T0)
- **觀測通道**：另一連線 savedGame(O(901))
- **預期輸出**：id=O(902)，firstMemberId=O(903)，moves=[]，result=in_progress，winner=null
- **必須不變**：無，棋局於本案建立
- **預期 Red**：讀到空 Optional
- **需求依據**：FR-003、FR-015

#### DB-04 讀回已提交棋步

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.addMove、moves、savedGame
- **意圖**：防止底層落子寫入後遺失棋步
- **前置條件**：Fixture「Store 棋局」
- **輸入**：addMove(O(902),1,1)
- **觀測通道**：另一連線 moves(O(902))、savedGame(O(901))
- **預期輸出**：moves 恰好 (O(902),1,1)
- **必須不變**：原棋局 ID、先手及進行中結果不變
- **預期 Red**：moves 為空
- **需求依據**：FR-005、FR-015

#### BE-01 建立可分享的原房

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止建房未出具可用房碼
- **前置條件**：環境「身分與識別」及「資料庫」
- **輸入**：小明 create {nickname:"小明",operationId:O(1)}
- **觀測通道**：HTTP 回應
- **預期輸出**：201，room.status=waiting，唯一席位小明且紅席，room.youMemberId 指向小明，code 非空、整份回應不含 Bearer
- **必須不變**：無，原房於本案建立
- **預期 Red**：201 但 code 空白
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 朋友加入原房

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止房碼加入錯配房間
- **前置條件**：Fixture「HTTP 等候房」
- **輸入**：小華 join {nickname:"小華",code:K,operationId:O(2)}
- **觀測通道**：HTTP 回應
- **預期輸出**：201，room.id=R，members 恰好小明、小華，小華為黃席且 youMemberId 指向小華
- **必須不變**：小明原 ID 與紅席不變
- **預期 Red**：201 但 room.id 不等於 R
- **需求依據**：FR-001、FR-002、US1-1

#### BE-03 一人準備仍在等候

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止一人準備就開局
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小明 ready O(3)
- **觀測通道**：HTTP 回應
- **預期輸出**：200，小明 ready=true，room.status=waiting，game=null
- **必須不變**：小華 ready=false
- **預期 Red**：room.status=playing
- **需求依據**：FR-003、US1-3

#### BE-04 第二人準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／ready、savedGame
- **意圖**：防止開局重送產生第二局
- **前置條件**：Fixture「HTTP 單準備」，分別以小明及小華為固定先手各重做一次
- **輸入**：小華 ready O(4)，再重送 O(4)，再以 O(8) 準備
- **觀測通道**：三個 HTTP 回應及首次 savedGame(R)
- **預期輸出**：三次 200，首回 room.status=playing、盤面 42 格空、moveCount=0、turnNumber=1，firstMemberId=currentMemberId=指定先手；兩次後續回應與資料保存均為首回的 G；O(4) 原收據相同
- **必須不變**：小明小華的 ID 與席位不變
- **預期 Red**：任一後續回應的 G 和首回不同
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 原席同步同一快照

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止同步傳回錯誤棋局
- **前置條件**：Fixture「HTTP 單準備」；小華 ready O(4)
- **輸入**：小明及小華各於 T0 sync R
- **觀測通道**：兩份 HTTP 回應
- **預期輸出**：200；兩份各辨識正確 youMemberId，room ID=R，game.id=G，盤面、手數、先手與當前玩家相同
- **必須不變**：原席位及 G 等於開局回應
- **預期 Red**：有一端的 game.id 不同
- **需求依據**：FR-004、FR-015、US1-4

#### BE-06 合法落子依重力換手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／play、moves
- **意圖**：防止合法落子存成錯誤位置
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明 play(G,1,1,O(5))
- **觀測通道**：HTTP、首次 moves(G)、小華 sync
- **預期輸出**：200，receipt.move=(1,1,1,red)，盤底第 1 欄紅棋，moveCount=1、currentMemberId=小華、turnNumber=2；保存恰好 (G,1,1)；兩席同盤
- **必須不變**：G 與先手不變
- **預期 Red**：receipt.move.rowNumber=6 或持久棋步為空
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-07 同操作併送和遺失重試

- **類型**：TDD Slice
- **介面／seam**：B2、D2／play、moves
- **意圖**：防止同一手多生效一次
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明併送兩份 play(G,1,1,O(5))；保留服務端首份回應，模擬客戶端未收到後重送原請求
- **觀測通道**：HTTP、首次 moves(G)
- **預期輸出**：三次 200，三份 receipt 相同且回應 moveCount=1、currentMemberId=小華；保存恰好 (G,1,1)
- **必須不變**：原房、原席、G、先手皆不變
- **預期 Red**：回 200 卻多存一筆，或重送被當成新的手數遭拒
- **需求依據**：FR-016、SC-003

#### BE-08 等候房第三人不能搶席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止席滿後仍加入
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小美 join {nickname:"小美",code:K,operationId:O(9)}
- **觀測通道**：HTTP 與首次 members(R)
- **預期輸出**：409 ROOM_FULL
- **必須不變**：兩席逐欄同輸入前
- **預期 Red**：409 同時替換了原黃席
- **需求依據**：FR-002、US1-2

#### BE-09 等候離房清準備與釋位

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／leave、members、join
- **意圖**：防止等候退出留下過時的準備資格
- **前置條件**：Fixture「HTTP 單準備」
- **輸入**：小華 leave O(9)，先讀 members(R)，再由小美 join {nickname:"小美",code:K,operationId:O(10)}
- **觀測通道**：離房及加入回應、首次 members(R)
- **預期輸出**：離房 200，首次只剩小明且 ready=false；加入 201，小美占釋出的黃席，仍 waiting 且 game=null
- **必須不變**：小明的原身分與席位不變
- **預期 Red**：離房 200 但小明仍 ready=true
- **需求依據**：FR-007、US1-7

#### BE-10 末席離開關房

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止空房舊房碼可重新使用
- **前置條件**：Fixture「HTTP 等候房」
- **輸入**：小明 leave O(9)；小美 join {nickname:"小美",code:K,operationId:O(10)}
- **觀測通道**：HTTP、首次 members(R)
- **預期輸出**：離房 200，members 為空，join 404 ROOM_NOT_FOUND
- **必須不變**：無，唯一席位由本案移除
- **預期 Red**：join 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-11 第七手直連四立即裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／play、savedGame
- **意圖**：防止第七手成線後沒有裁定
- **前置條件**：Fixture「HTTP 六手」
- **輸入**：小明 play(G,7,1,O(17))
- **觀測通道**：HTTP、首次 savedGame(R)
- **預期輸出**：200，room.status=finished，game.result=connect_four、winnerMemberId=小明、moveCount=7、turnNumber=currentMemberId=null；保存相同結果與勝方
- **必須不變**：前 6 手不變
- **預期 Red**：回應顯示勝利但 savedGame 仍為 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### BE-12 底列橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／play、savedGame
- **意圖**：防止末手裁定為錯誤的結果
- **前置條件**：Fixture「HTTP 空盤」；依本案欄序交替送出末手之前的各手，從 1 起算，用 O(100+手數)，逐手確認仍 in_progress
- **輸入**：末手按欄序送出。完整欄序 1,1,2,2,3,3,4
- **觀測通道**：HTTP 與首次 savedGame(R)
- **預期輸出**：200，room.status=finished，game.result=connect_four、winnerMemberId=小明、moveCount 等於欄序長度、下一手為 null；保存結果與勝方一致
- **必須不變**：前序棋步不變
- **預期 Red**：game.result 或保存裁定與本例指定結果不同
- **需求依據**：FR-006、US1-6

#### BE-13 向右上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／play、savedGame
- **意圖**：防止末手裁定為錯誤的結果
- **前置條件**：Fixture「HTTP 空盤」；依本案欄序交替送出末手之前的各手，從 1 起算，用 O(100+手數)，逐手確認仍 in_progress
- **輸入**：末手按欄序送出。完整欄序 1,2,2,3,7,3,3,4,7,4,6,4,4
- **觀測通道**：HTTP 與首次 savedGame(R)
- **預期輸出**：200，room.status=finished，game.result=connect_four、winnerMemberId=小明、moveCount 等於欄序長度、下一手為 null；保存結果與勝方一致
- **必須不變**：前序棋步不變
- **預期 Red**：game.result 或保存裁定與本例指定結果不同
- **需求依據**：FR-006、US1-6

#### BE-14 向左上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／play、savedGame
- **意圖**：防止末手裁定為錯誤的結果
- **前置條件**：Fixture「HTTP 空盤」；依本案欄序交替送出末手之前的各手，從 1 起算，用 O(100+手數)，逐手確認仍 in_progress
- **輸入**：末手按欄序送出。完整欄序 7,6,6,5,1,5,5,4,1,4,2,4,4
- **觀測通道**：HTTP 與首次 savedGame(R)
- **預期輸出**：200，room.status=finished，game.result=connect_four、winnerMemberId=小明、moveCount 等於欄序長度、下一手為 null；保存結果與勝方一致
- **必須不變**：前序棋步不變
- **預期 Red**：game.result 或保存裁定與本例指定結果不同
- **需求依據**：FR-006、US1-6

#### BE-15 滿盤無連四才和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／play、savedGame
- **意圖**：防止末手裁定為錯誤的結果
- **前置條件**：Fixture「HTTP 空盤」；依本案欄序交替送出末手之前的各手，從 1 起算，用 O(100+手數)，逐手確認仍 in_progress
- **輸入**：末手按欄序送出。完整欄序 6,3,2,2,1,6,1,7,7,6,1,4,7,6,2,2,4,2,3,2,7,7,3,1,1,1,5,4,4,5,3,4,4,7,6,3,5,5,3,6,5,5
- **觀測通道**：HTTP 與首次 savedGame(R)
- **預期輸出**：200，room.status=finished，game.result=draw、winnerMemberId=null、moveCount 等於欄序長度、下一手為 null；保存結果與勝方一致
- **必須不變**：前序棋步不變
- **預期 Red**：game.result 或保存裁定與本例指定結果不同
- **需求依據**：FR-006、US1-6

#### BE-16 滿盤末手連四優先

- **類型**：TDD Slice
- **介面／seam**：B2、D2／play、savedGame
- **意圖**：防止末手裁定為錯誤的結果
- **前置條件**：Fixture「HTTP 空盤」；依本案欄序交替送出末手之前的各手，從 1 起算，用 O(100+手數)，逐手確認仍 in_progress
- **輸入**：末手按欄序送出。完整欄序 3,7,3,1,4,2,1,7,1,5,1,1,7,4,4,2,3,5,6,2,7,1,2,3,5,7,4,5,5,3,2,7,4,4,6,6,6,6,3,5,2,6
- **觀測通道**：HTTP 與首次 savedGame(R)
- **預期輸出**：200，room.status=finished，game.result=connect_four、winnerMemberId=小華、moveCount 等於欄序長度、下一手為 null；保存結果與勝方一致
- **必須不變**：前序棋步不變
- **預期 Red**：game.result 或保存裁定與本例指定結果不同
- **需求依據**：FR-006、US1-6

#### BE-17 非法落子分支保持已確認棋局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／play、savedGame
- **意圖**：防止非法請求寫成有效棋步
- **前置條件**：Fixture「HTTP 空盤」、「HTTP 一手」或「HTTP 直連四終局」，每列重建；滿欄用 HTTP 空盤下 3,3,3,3,3,3，手數 1–6 用 O(101–106)
- **輸入**：空盤小華 play(G,1,1,O(80))；一手時小華 play(G,1,1,O(80))；滿欄小明 play(G,7,3,O(80))；空盤小明 play(G,1,8,O(80))；終局小華 play(G,8,3,O(80))
- **觀測通道**：HTTP、首次 savedGame(R)，後續原席 sync 核對完整盤面
- **預期輸出**：依序 409 WRONG_TURN、409 STALE_TURN、409 COLUMN_FULL、400 INVALID_COLUMN、409 GAME_FINISHED
- **必須不變**：各例保存棋步、結果、勝方及同步讀到的盤面、手數維持基準
- **預期 Red**：回正確拒絕但保存棋步增加一筆
- **需求依據**：FR-005、US1-5

#### BE-18 已用操作鍵換內容會衝突

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2／play、moves
- **意圖**：防止同操作鍵覆寫已確認棋步
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明以 O(5) 再送 play(G,1,2,O(5))
- **觀測通道**：HTTP、首次 moves(G)
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：棋步仍恰好 (G,1,1)
- **預期 Red**：請求被當成成功重播或棋子換欄
- **需求依據**：FR-016

#### FE-01 兩頁建房並完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／O1、O2
- **意圖**：防止雙方從邀請到終局看見分歧棋局
- **前置條件**：環境「瀏覽器」「先手」
- **輸入**：
  1. 小明開「線上雙人」，輸入「小明」，按「建立房間」。
  2. 小華獨立頁開「線上雙人」，輸入「小華」和小明畫面的房碼，按「加入房間」。
  3. 小明按「準備」，再由小華按「準備」。
  4. 小明點第 1 欄；其餘由當前玩家交替點 2,1,2,1,2,1，每手先觀察再送下一手。
- **觀測通道**：雙頁同房房碼、席位、棋盤、手數、回合及欄位按鈕；落子成功確認和對側同房同手畫面之時間
- **預期輸出**：
  1. 顯示房碼、小明紅席及「等待朋友加入」。
  2. 同房碼；兩頁都顯示同一雙席。
  3. 單人準備時無可行棋盤；雙方準備後見同一空盤，小明「輪到你了」，小華「等待對手落子」。
  4. 雙方每手顯示相同手數與盤面，非終局只有當前玩家可行棋，對側在確認後 2 秒內顯示每手及新回合或終局。第七手欄 1 底部四紅、欄 2 底部三黃，兩頁顯示「小明獲勝」及鎖盤。
- **必須不變**：房碼、兩席及其棋色維持相同
- **預期 Red**：第七手一頁仍顯示 6 手或兩頁勝方不同
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到快照不回退棋局

- **類型**：TDD Slice
- **介面／seam**：F2／O2、同房 revision
- **意圖**：防止晚到的空盤覆蓋已確認的一手
- **前置條件**：Fixture「雙頁空盤」；先取得小華頁同房舊同步回應並延後送達
- **輸入**：小明點欄 1；小華顯示新盤後交付剛才留置的舊回應
- **觀測通道**：小華頁的盤面、手數、回合與可行欄
- **預期輸出**：交付後仍見底列欄 1 紅棋、1 手、輪到小華
- **必須不變**：交付前的新盤與按鈕狀態不變
- **預期 Red**：回退為 0 手，或失去行棋資格
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人仍可進行

- **類型**：TDD Slice
- **介面／seam**：F1／O5
- **意圖**：防止模式入口無法繼續落子
- **前置條件**：環境「瀏覽器」
- **輸入**：首頁按「同機雙人」後操作第 1 欄、第 2 欄
- **觀測通道**：首頁選單及棋盤
- **預期輸出**：進入該模式，小明連點欄 1、欄 2 後有紅黃各一子並輪回紅方
- **必須不變**：無，盤面在本案中建立
- **預期 Red**：點操作後棋盤仍空
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰仍可進行

- **類型**：TDD Slice
- **介面／seam**：F1／O5
- **意圖**：防止模式入口無法繼續落子
- **前置條件**：環境「瀏覽器」
- **輸入**：首頁按「人機對戰」後操作第 1 欄
- **觀測通道**：首頁選單及棋盤
- **預期輸出**：進入該模式，玩家點欄 1 後，電腦回應一手並將操作交回玩家
- **必須不變**：無，盤面在本案中建立
- **預期 Red**：點操作後棋盤仍空
- **需求依據**：FR-017、US1-8

#### FE-05 線上房採指定桌遊配色

- **類型**：TDD Slice
- **介面／seam**：F1、F2／O1、O2
- **意圖**：防止線上盤缺少可辨識的指定樣式
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小華點欄 2
- **觀測通道**：兩頁計算樣式、棋盤及席位文字
- **預期輸出**：背景 #0B1630，棋盤 #15294B，欄 1 紅 #F76472，欄 2 黃 #FFD15C，字體為 system-ui 系統 sans-serif 字體堆疊，棋色另有座位文字
- **必須不變**：小明原紅棋與兩席文字不變
- **預期 Red**：兩顆棋同色
- **需求依據**：FR-018、US1-8

#### FE-06 房滿與失效提示

- **類型**：TDD Slice
- **介面／seam**：F1／O1
- **意圖**：防止加入失敗時未顯示可理解的原因
- **前置條件**：環境「瀏覽器」；分別以 HTTP 雙席和已完成最後一席離開的 HTTP 等候房做前提
- **輸入**：小美填暱稱和各房 K，點「加入房間」
- **觀測通道**：小美頁的入房表單
- **預期輸出**：分別顯示「房間已滿」與「找不到房間，或房碼已失效」
- **必須不變**：填寫的暱稱及房碼保留於原表單
- **預期 Red**：任一情境無正確提示
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：US2-1～US2-4、FR-008～FR-011、FR-015、FR-016、SC-004
- **Independent Test**：由 FE-07 驗證

#### DB-05 直接交易建出可續期的一手棋局

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／registerRoom、joinRoom、ready、play、sync、members、savedGame
- **意圖**：防止獨立交易使用的原身分無法保存最後在線
- **前置條件**：環境「資料庫」「資料庫輸入」「時間」，只有對應 Store 公開操作
- **輸入**：registerRoom(O(901),"K7M4PX",O(903),"小明",A雜湊,O(1),原摘要,T0)；joinRoom("K7M4PX",O(904),"小華",B雜湊,O(2),原摘要,T0)；A 與 B 依序 ready(R,原雜湊,O(3)或O(4),原摘要,T0,小明先手)；A 與 B 各 sync(R,原雜湊,T0 的 Clock)；A play(R,A雜湊,O(5),原摘要,G,1,1,T0)；B 在 T+4 sync
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：最後一次 sync 回同一 R、G 與小華原席；savedGame 存恰好 (G,1,1)，members 的 A=T0、B=T+4
- **必須不變**：席位、棋局與 sync 前的那一手在 sync 後不變
- **預期 Red**：小華 sync 後最後在線仍為 T0
- **需求依據**：FR-010、FR-011、FR-015

#### DB-06 仍在線的行棋者觸發到期裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／OnlineRoomStore.play
- **意圖**：防止落子被拒時漏存已生效的逾時勝負
- **前置條件**：Fixture「Store 對局一手」；小華每 4 秒 sync 至 T+28；小明維持 T0；T+30 之前停止其他呼叫；小華為正確第 2 手行棋者
- **輸入**：T+30 小華 play(R,B雜湊,O(21),原摘要,G,2,2,T+30)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：第 2 手未受理；savedGame.result=timeout，winner=小華
- **必須不變**：保存的棋步、原先手與兩席最後在線等於目標操作前的值
- **預期 Red**：拒絕且首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DB-07 到期的行棋者被拒仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／OnlineRoomStore.play
- **意圖**：防止原憑證到期拒絕跳過已生效裁定
- **前置條件**：Fixture「Store 對局一手」；T0 先用小華 play(R,B雜湊,O(22),原摘要,G,2,2,T0)，使小明為正確第 3 手行棋者；小華每 4 秒 sync 至 T+28；小明維持 T0；T+30 之前停止其他呼叫
- **輸入**：T+30 小明 play(R,A雜湊,O(21),原摘要,G,3,2,T+30)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：第 3 手未受理；savedGame.result=timeout，winner=小華
- **必須不變**：保存的棋步、原先手與兩席最後在線等於目標操作前的值
- **預期 Red**：拒絕且首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DB-08 已到期的離房者不得以認輸改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.leave
- **意圖**：防止因離房者到期而漏存既生效裁定
- **前置條件**：Fixture「Store 對局一手」；小華每 4 秒 sync 至 T+28；小明維持 T0；T+30 之前停止其他呼叫
- **輸入**：T+30 小明 leave(R,A雜湊,O(21),原摘要,T+30 的 Clock)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：不接受新離房；savedGame.result=timeout，winner=小華；小明席位仍可由 members 讀到
- **必須不變**：保存的棋步、原先手與兩席最後在線等於目標操作前的值
- **預期 Red**：拒絕但首讀仍 in_progress，或已保存 resignation
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-09 仍在線者離房保留已生效勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.leave
- **意圖**：防止在線勝方在對手到期後離房把勝方改為對手
- **前置條件**：Fixture「Store 對局一手」；小華每 4 秒 sync 至 T+28；小明維持 T0；T+30 之前停止其他呼叫
- **輸入**：T+30 小華 leave(R,B雜湊,O(21),原摘要,T+30 的 Clock)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：小華離房；savedGame.result=timeout，winner=小華
- **必須不變**：棋步與先手不變；小明仍在原席且最後在線=T0
- **預期 Red**：保存 resignation 且 winner=小明
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-10 仍在期限內但暫離者直接離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.leave
- **意圖**：防止直接離房被當作返回並讓離房人獲勝
- **前置條件**：Fixture「Store 對局一手」；小華每 4 秒 sync 至 T+24；小明維持 T0；T+30 之前停止其他呼叫
- **輸入**：T+30 小華 leave(R,B雜湊,O(21),原摘要,T+30 的 Clock)；記錄離房結果後立即唯讀
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：小華離房，savedGame.result=resignation、winner=小明
- **必須不變**：棋步、先手、小明席位及其時間不變；已離席者時間無法由 members 讀取
- **預期 Red**：savedGame.result=timeout 且 winner=小華
- **需求依據**：FR-008、FR-010、FR-016、US2-1、US2-4

#### DB-11 到期席同步只能看到裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.sync
- **意圖**：防止到期同步替自己續期或漏存終局
- **前置條件**：Fixture「Store 對局一手」；小華每 4 秒 sync 至 T+28；小明維持 T0；T+30 之前停止其他呼叫
- **輸入**：T+30 小明 sync(R,A雜湊,T+30 的 Clock)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：回同一房的 finished 裁定；savedGame.result=timeout，winner=小華
- **必須不變**：保存的棋步、原先手與兩席最後在線等於目標操作前的值
- **預期 Red**：回 finished 但 A 的 lastSeenAt 被續至 T+30
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-12 到期時對手仍暫離就維持等待

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.sync
- **意圖**：防止已到期返回提前裁定尚未返回的對手獲勝
- **前置條件**：Fixture「Store 對局一手」；小華每 4 秒 sync 至 T+24；小明維持 T0；T+30 之前停止其他呼叫
- **輸入**：T+30 小明 sync(R,A雜湊,T+30 的 Clock)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：回同一房 paused；savedGame.result=in_progress，winner=null
- **必須不變**：保存的棋步、原先手與兩席最後在線等於目標操作前的值
- **預期 Red**：回 finished，保存小華獲勝
- **需求依據**：FR-010、US2-4

#### DB-13 同一等待狀態的合法返回者獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.sync
- **意圖**：防止對手在自己期限內返回卻未裁定其勝利
- **前置條件**：Fixture「Store 對局一手」；小華每 4 秒 sync 至 T+24；小明維持 T0；T+30 之前停止其他呼叫；小明 T+30 sync 建立等待並唯讀確認
- **輸入**：T+31 小華 sync(R,B雜湊,T+31 的 Clock)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：回 finished；savedGame.result=timeout，winner=小華
- **必須不變**：原棋步與小明最後在線 T0 不變
- **預期 Red**：回 finished 但首讀 in_progress
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-14 等到剩餘席也到期即作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止雙方逾期仍維持等待
- **前置條件**：Fixture「Store 對局一手」；小華每 4 秒 sync 至 T+24；小明維持 T0；T+30 之前停止其他呼叫；小明 T+30 sync 建立等待並唯讀確認
- **輸入**：T+54 assessRooms(T+54 的 Clock)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：savedGame.result=void，winner=null
- **必須不變**：保存的棋步、原先手與兩席最後在線等於目標操作前的值
- **預期 Red**：savedGame.result=in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 同時到期由明確評估作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止同時到期依席位先後給出勝方
- **前置條件**：Fixture「Store 對局一手」；兩席最後在線皆 T0
- **輸入**：T+30 assessRooms(T+30 的 Clock)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：savedGame.result=void，winner=null
- **必須不變**：保存的棋步、原先手與兩席最後在線等於目標操作前的值
- **預期 Red**：result=timeout 且有某一席勝方
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 晚評估重現較早生效的勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止使用處理當時雙逾期狀態覆蓋較早確定的勝方
- **前置條件**：Fixture「Store 對局一手」；小華每 4 秒 sync 至 T+28；小明維持 T0；T+30 之前停止其他呼叫；T+30 到 T+60 無操作
- **輸入**：T+60 第一次 assessRooms(T+60 的 Clock)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：雖兩席此時已逾期，savedGame.result=timeout，winner=小華
- **必須不變**：保存的棋步、原先手與兩席最後在線等於目標操作前的值
- **預期 Red**：首讀為 void
- **需求依據**：FR-010、FR-015、US2-4

#### DB-17 到期重播原合法棋步仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2、D3／OnlineRoomStore.play
- **意圖**：防止成功重播早退而漏存逾時終局
- **前置條件**：Fixture「Store 對局一手」；小華每 4 秒 sync 至 T+28；小明維持 T0；T+30 之前停止其他呼叫
- **輸入**：T+30 以 A 原雜湊重送 play(R,A雜湊,O(5),原摘要,G,1,1,T+30)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：回原棋步收據；savedGame.result=timeout，winner=小華
- **必須不變**：保存的棋步、原先手與兩席最後在線等於目標操作前的值
- **預期 Red**：原棋步收據正確但首讀 result=in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### DB-18 對手暫離時到期重播只保持等待

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2、D3／OnlineRoomStore.play
- **意圖**：防止原棋步重送被當作到期玩家重返
- **前置條件**：Fixture「Store 對局一手」；小華每 4 秒 sync 至 T+24；小明維持 T0；T+30 之前停止其他呼叫
- **輸入**：T+30 以 A 原雜湊重送 play(R,A雜湊,O(5),原摘要,G,1,1,T+30)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：原棋步收據不變，回當前等待，savedGame.result=in_progress，winner=null，members 沒有任何續期
- **必須不變**：保存的棋步、原先手與兩席最後在線等於目標操作前的值
- **預期 Red**：原棋步收據正確但房態變為 playing 或 A 的 lastSeenAt=T+30
- **需求依據**：FR-010、FR-016、US2-4

#### DB-19 暫離時輪到的在線玩家不能靠落子續期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／OnlineRoomStore.play
- **意圖**：防止暫停拒絕的行棋刷新操作者的最後在線
- **前置條件**：Fixture「Store 對局一手」；T+4 小華 sync，小明維持 T0
- **輸入**：T+5 小華 play(R,B雜湊,O(21),原摘要,G,2,2,T+5)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：第 2 手被拒，savedGame.result=in_progress，winner=null
- **必須不變**：保存的棋步、原先手與兩席最後在線等於目標操作前的值
- **預期 Red**：棋步未增但小華最後在線由 T+4 改為 T+5
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-20 另一席暫離時保留已確定的終局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止後續評估覆蓋已提交的單方逾時
- **前置條件**：Fixture「Store 對局一手」；小華每 4 秒 sync 至 T+28；小明維持 T0；T+30 之前停止其他呼叫；T+30 由小明 sync 並立即唯讀確認 timeout/小華
- **輸入**：其後無同步，T+60 assessRooms(T+60 的 Clock)
- **觀測通道**：目標回傳或拒絕；隨即先用獨立連線 savedGame(R)、moves(G)、members(R) 讀取，期間無其他寫入者
- **預期輸出**：仍為 savedGame.result=timeout，winner=小華
- **必須不變**：保存的棋步、原先手與兩席最後在線等於目標操作前的值
- **預期 Red**：保存結果由 timeout 改為 void
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-19 暫離門檻在滿 5 秒

- **類型**：TDD Slice
- **介面／seam**：B3、B2、D2／sync、play、savedGame
- **意圖**：防止以錯誤的邊界暫停棋局
- **前置條件**：Fixture「HTTP 一手」；小明停止同步，小華在 T+4 sync
- **輸入**：小華 T+4.999 sync，T+5 sync，再 play(G,2,2,O(21))
- **觀測通道**：兩次 sync、落子 HTTP、首次 savedGame(R)
- **預期輸出**：先 200 playing，再 200 paused，小明 presence=away；落子 409 GAME_PAUSED，保存仍 in_progress
- **必須不變**：同一手、棋盤與勝方不變
- **預期 Red**：在 T+4.999 提前暫停，或 T+5 落子仍成功
- **需求依據**：FR-005、FR-009、US2-2

#### BE-20 期限前歸來恢復原棋局

- **類型**：TDD Slice
- **介面／seam**：B3、D3／sync、members
- **意圖**：防止尚未滿 30 秒的原席被拒絕
- **前置條件**：Fixture「HTTP 一手」；讓小華在 T+4、8、12、16、20、24、28 sync，小明離線
- **輸入**：T+29.999 小明以原憑證 sync
- **觀測通道**：HTTP、首次 members(R)
- **預期輸出**：200，room.status=playing、youMemberId=小明、canAct=true；A lastSeenAt=T+29.999
- **必須不變**：R、G、兩席、盤面、moveCount=1、輪小華及 in_progress 不變
- **預期 Red**：回終局或小明得到新席位
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-21 原分頁身分跨 HTTP 重啟

- **類型**：TDD Slice
- **介面／seam**：B3、D2／sync、savedGame
- **意圖**：防止重啟遺失原席或最後一手
- **前置條件**：Fixture「HTTP 一手」；停止 HTTP，在 T+8 重啟且沿用同一資料庫
- **輸入**：T+9 小明、小華依序各用原 Bearer sync 同一 R
- **觀測通道**：首個 HTTP 前的 savedGame 與兩份 HTTP 回應
- **預期輸出**：保存恰好原第 1 手；回應 200 且兩席原 ID、G、棋盤與輪小華相符，第二份 room.status=playing
- **必須不變**：第一手及原先手不變
- **預期 Red**：重啟後查到空盤或新的 ID
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### BE-22 僅房碼無法接管原席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／join、sync
- **意圖**：防止新頁使用房碼取得原席身分
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小美拿 K 送 join {nickname:"小明",code:K,operationId:O(22)}，以 C 憑證對 R sync
- **觀測通道**：兩個 HTTP 回應及首次 members(R)
- **預期輸出**：join 409，code 為 ROOM_UNAVAILABLE 或 ROOM_FULL；sync 403 ROOM_FORBIDDEN，不含盤面、訊息或原憑證
- **必須不變**：同房兩席原身分不變
- **預期 Red**：sync 200 且 youMemberId=小明
- **需求依據**：FR-011、FR-016、US2-3

#### BE-23 進行中主動離房與已離席重送

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leave、savedGame、members
- **意圖**：防止認輸重送重做離房或改裁定
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：T0 小明 leave O(21)，在無其他客戶請求下先唯讀；再以同憑證重送 O(21)
- **觀測通道**：兩個 HTTP 回應及兩次首次 savedGame、members
- **預期輸出**：均為 200、原收據一致；保存結果 resignation、winner=小華；重送 room=null；members 只剩小華
- **必須不變**：原第一手與小華最後在線 T0 均不變
- **預期 Red**：首次或重送後 winner 不是小華，或重送附房間快照
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1

#### BE-24 逾時影響的落子保留 HTTP 拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／play、savedGame、members
- **意圖**：防止逾時後仍接受一手
- **前置條件**：Fixture「HTTP 過期線」；兩列各重建，第二列在 T0 小華先行第 2 手第 2 欄 O(22)，此時小明為正確第 3 手
- **輸入**：在線小華 play(G,2,2,O(21))；另例到期小明 play(G,3,2,O(21))
- **觀測通道**：兩個獨立案例的 HTTP，回應之後首次 savedGame、moves、members；不先 sync
- **預期輸出**：小華 409 GAME_FINISHED，小明 403 RECONNECT_EXPIRED，savedGame.result=timeout，winner=小華；交易歸因各由 DB-06、DB-07 驗證
- **必須不變**：原棋步及最後在線時間不變
- **預期 Red**：任一操作回 200 或保存多一手
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-25 到期交錯的離房保留角色資格

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leave、savedGame、members
- **意圖**：防止到期交錯時用錯離房者資格
- **前置條件**：Fixture「HTTP 過期線」；第三列改只同步小華至 T+24；各列重建
- **輸入**：T+30 分別由到期小明、在線小華、暫離但有資格小華 leave O(21)
- **觀測通道**：HTTP、首次 savedGame、moves、members，不先 sync
- **預期輸出**：依序 403 RECONNECT_EXPIRED、200、200；保存裁定依序 timeout/小華、timeout/小華、resignation/小明；DB-08、DB-09、DB-10 分別保護同一角色的交易歸因
- **必須不變**：棋步及仍在房席位最後在線不變
- **預期 Red**：在線小華離房改判小明勝，或暫離小華離房被判自己勝
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-26 到期同步僅可讀受限裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／sync、savedGame、members
- **意圖**：防止到期回房重新取得操作資格
- **前置條件**：Fixture「HTTP 過期線」；等待分支改只同步小華至 T+24
- **輸入**：T+30 小明 sync；等待分支首次讀完後獨立重建兩次，T+31 由小華 sync 返回，或 T+54 由小華 sync 到期返回
- **觀測通道**：HTTP；每一目標回應之後先 savedGame、members
- **預期輸出**：在線分支 200 finished、timeout、小華勝；暫離分支 200 paused，無勝方；小華返回回 finished、timeout、小華勝，或到期回 finished、void、winner=null。各到期者 canAct=false、messages=[]；DB-11～DB-15 驗對應獨立交易與評估分支；T+54 同步回應仍由本案驗證
- **必須不變**：小明最後在線 T0、盤面與手數不變
- **預期 Red**：已過期小明取得 canAct=true 或時間重設
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-27 較早生效的逾時跨服務重啟

- **類型**：TDD Slice
- **介面／seam**：B3、D2／sync、savedGame
- **意圖**：防止重啟後依當下時間錯判雙方作廢
- **前置條件**：Fixture「HTTP 一手」；小華 sync 至 T+28，停止 HTTP，兩席無請求，於 T+60 用同資料庫重啟
- **輸入**：小明以原憑證在 T+60 sync
- **觀測通道**：HTTP 與隨即 savedGame，不再 sync
- **預期輸出**：200 finished，timeout、小華勝，canAct=false；savedGame 結果及勝方相同；DB-16 驗單次延後評估
- **必須不變**：同一局、原先手與棋步不變
- **預期 Red**：回 void
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-28 到期重取已成功的操作收據

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1、D2、D3／create、join、ready、play、members、savedGame
- **意圖**：防止到期重送把原成功結果當作新操作拒絕
- **前置條件**：Fixture「HTTP 過期線」；另一組小華只同步至 T+24；每種操作獨立重建，測 join 時互換誰停止同步並令小華到期、小明維持同等在線或暫離狀態
- **輸入**：T+30 由到期原操作者原樣重送 create O(1)、join O(2)、ready O(3) 或 play(G,1,1,O(5))
- **觀測通道**：HTTP、首次 savedGame、moves、members；不先 sync
- **預期輸出**：依序 201、201、200、200，receipt 完整等於原值，room 是當前有權讀取的 paused 等待或 finished/timeout、canAct=false、messages=[]。在線分支保存逾時勝負，仍暫離分支無勝方；DB-17、DB-18 分別保護 play 的兩個寫入前提
- **必須不變**：原棋局、手數、座位、最後在線時間不變
- **預期 Red**：舊收據正確但 room 可操作；或應已生效裁定未保存
- **需求依據**：FR-010、FR-016、US2-4

#### FE-07 離線後在期限內返回或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／O2、O3
- **意圖**：防止斷線後原頁無法續局或顯示裁定
- **前置條件**：Fixture「雙頁一手」；業務時間 T0；下列兩條分支各從獨立同樣棋局開始
- **輸入**：
  1. 暫停小明頁連線，小華每 4 秒成功同步一次；推至 T+5，放行小華同步並查看欄 2。
  2. 返回分支在 T+29 重啟小明原頁連線並重整原頁。小華於 T+28 已成功同步。
  3. 逾時分支維持小明離線至 T+30，小華於 T+28 已成功同步，T+30 允許小華再同步；之後小明重開原頁。
- **觀測通道**：兩頁的房碼、棋盤、席位、提示及欄按鈕
- **預期輸出**：
  1. 小華看見「等待重連」，第 2 欄不能落子，盤面維持 1 手。
  2. 兩頁同房同席，保留 1 手紅棋，輪小華且小華可落子。
  3. 小華見自己獲勝和重連逾時原因。小明返回見同一裁定且不能落子。
- **必須不變**：各分支的原棋子及手數不變
- **預期 Red**：小明重整後變第三席，或 T+30 後任一頁仍可落子
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 離房認輸提示及終局

- **類型**：TDD Slice
- **介面／seam**：F3／O3
- **意圖**：防止確認離房後對手仍看到進行中
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小明選「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華的畫面、棋盤與欄按鈕
- **預期輸出**：顯示「小華獲勝。小明已認輸」，所有欄位鎖定
- **必須不變**：維持原一手棋盤
- **預期 Red**：小華頁仍可落子
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：US3-1～US3-3、FR-010、FR-012～FR-016、SC-004、SC-005
- **Independent Test**：由 FE-09 驗證

#### BE-29 原席純文字可讀且棋局不變

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／send、list、savedGame、members
- **意圖**：防止合法聊天附帶改寫棋局或在線時間
- **前置條件**：Fixture「HTTP 一手」；小明維持 T0，小華 T+4、T+8 sync，小明實際暫離但仍具資格
- **輸入**：T+8 小明 send {operationId:O(61),messageText:"你好"}；小明與小華各 list
- **觀測通道**：HTTP、首次 savedGame、moves、members 與雙方 GET
- **預期輸出**：200，首則 sequenceNumber=1、nickname=小明、senderMemberId=小明、messageText=你好；兩份 GET 同一訊息；聊天室仍能使用且棋局維持合法暫離狀態
- **必須不變**：相較於 T+8 送出前的唯讀基準，棋步、回合、結果、勝方及最後在線均不變
- **預期 Red**：發訊成功但小明最後在線變成 T+8
- **需求依據**：FR-010、FR-012、FR-015、US3-1

#### BE-30 兩人訊息排序跨重啟保存

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D4／send、list、sync
- **意圖**：防止已確認的訊息只留在記憶體
- **前置條件**：Fixture「HTTP 首則訊息」；小華在 T0 send {operationId:O(62),messageText:"收到"}，確認序號 2 後停 HTTP
- **輸入**：同資料庫在 T+2 重啟，原兩席各 list；小華再 sync
- **觀測通道**：重啟前發送收據、重啟後兩份 GET 與 sync
- **預期輸出**：均為 200，messages 精確依序為 1 小明「你好」、2 小華「收到」，senderMemberId 對應原席；sync 仍同房同局同一手
- **必須不變**：順序、內容、暱稱、棋步與回合保留
- **預期 Red**：重啟後 messages=[] 或顛倒
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-31 發訊併送只入列一次

- **類型**：TDD Slice
- **介面／seam**：B4、D1、D4／send、list
- **意圖**：防止相同操作重送重複新增訊息
- **前置條件**：Fixture「HTTP 首則訊息」
- **輸入**：小華併送兩份 {operationId:O(62),messageText:"收到"}，再原樣重送；小明 list
- **觀測通道**：三個 HTTP 回應及第一份後續 GET
- **預期輸出**：三次 200、同一收據，第二則 sequenceNumber=2，GET 恰好兩則
- **必須不變**：第 1 則逐欄不變
- **預期 Red**：三次 200 但 GET 有第 3 筆
- **需求依據**：FR-012、FR-016

#### BE-32 Unicode 碼位上限允許 100 字

- **類型**：TDD Slice
- **介面／seam**：B4、D4／send、list
- **意圖**：防止把多單元字符誤算超長
- **前置條件**：Fixture「HTTP 首則訊息」
- **輸入**：分別以 O(63)、O(64) 送重複 99、100 次的「😀」
- **觀測通道**：兩個 HTTP 回應及 list
- **預期輸出**：均為 200；結果第 2、3 則精確保留 99、100 個 Unicode 碼位
- **必須不變**：第 1 則不變
- **預期 Red**：100 碼位遭 MESSAGE_TOO_LONG
- **需求依據**：FR-013、FR-014

#### BE-33 拒絕不合規文字後清單不變

- **類型**：TDD Slice
- **介面／seam**：B4、D4／send、list
- **意圖**：防止拒絕回應仍偷偷保存不合規訊息
- **前置條件**：Fixture「HTTP 首則訊息」，兩例各重建
- **輸入**：小華 send O(63) 的 messageText 分別為兩個空格及 101 個「好」
- **觀測通道**：HTTP 與回應後首次由小華 list
- **預期輸出**：分別 400 MESSAGE_BLANK、400 MESSAGE_TOO_LONG
- **必須不變**：GET 仍只有第 1 則，內容、暱稱與序號完全相同
- **預期 Red**：回 400 但 GET 清單新增一則
- **需求依據**：FR-013、US3-2

#### BE-34 房外讀寫無法取得房訊

- **類型**：TDD Slice
- **介面／seam**：B4、D4／list、send
- **意圖**：防止只有房碼的第三者接觸房訊
- **前置條件**：Fixture「HTTP 首則訊息」
- **輸入**：小美知道 R、K，以自己 Bearer list 並 send {operationId:O(63),messageText:"房外"}，原席小華隨即 list
- **觀測通道**：小美兩份 HTTP、原席 GET
- **預期輸出**：小美兩份 403 ROOM_FORBIDDEN，整份回應不含房內訊息或盤面
- **必須不變**：小華所讀第 1 則逐欄不變且恰好一則
- **預期 Red**：小美看到「你好」或房內出現「房外」
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-35 到期後訊息讀取受限且不裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／list、savedGame、members
- **意圖**：防止唯讀聊天端點造成續期或擅改裁定
- **前置條件**：Fixture「HTTP 首則訊息」；各組按 HTTP 過期線的同步節奏至 T+30；比較 T+29.999 與 T+30，先取得 savedGame 及 members 基準
- **輸入**：到期的人小明 list；對照為門檻前小明 list
- **觀測通道**：HTTP、各次之後首次 savedGame、members
- **預期輸出**：門檻前 200 且仍可讀第 1 則；到期 403 ROOM_FORBIDDEN，回應無訊息
- **必須不變**：在具備無其他裁定寫入證據的執行環境下，GET 前後棋局與最後在線不變。一般 HTTP 整合只斷言拒絕及未洩漏；排程可合法改變結果
- **預期 Red**：到期取得 200 與既有聊天，或可歸因的最後在線被更新
- **需求依據**：FR-010、FR-013、US3-2

#### BE-36 聊天遇到重連到期的角色與副作用

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／send、savedGame、members、list
- **意圖**：防止發訊在到期時延長時限或漏掉應生效裁定
- **前置條件**：Fixture「HTTP 首則訊息」；小明停同步在 T0，小華各取 T+28 在線及 T+24 暫離；每種身份與狀態用新房重建
- **輸入**：T+30 分別由到期小明及仍具資格的小華 send {operationId:O(64),messageText:"界線"}
- **觀測通道**：原 HTTP 回應；隨即首次 savedGame、members，最後小華 list；不先 sync
- **預期輸出**：到期小明 403 RECONNECT_EXPIRED，清單仍只有「你好」；小華 200 且只增序號 2「界線」，若仍在線即 timeout/小華勝，若暫離仍等待、savedGame in_progress 且無勝方；保留 HTTP 端到端效果，裁定寫入歸因見風險
- **必須不變**：原棋步與兩席 lastSeenAt 不變；原訊息逐欄不變
- **預期 Red**：拒絕卻新增訊息、暫離小華因發訊變在線，或在線小華在回應後首讀仍無應有裁定
- **需求依據**：FR-010、FR-012、FR-013、FR-015、FR-016、US3-2

#### BE-37 到期發訊重播不洩漏聊天清單

- **類型**：TDD Slice
- **介面／seam**：B4、D1、D2、D3、D4／send、savedGame、members、list
- **意圖**：防止過期重播原收據時錯誤返回整房訊息
- **前置條件**：Fixture「HTTP 首則訊息」；小華在 T0 已送「收到」O(62)；小明 T0 後不再同步；小華各取 T+28 在線及 T+24 暫離，兩列獨立重建
- **輸入**：T+30 小明重送原 {operationId:O(61),messageText:"你好"}
- **觀測通道**：HTTP；回應後首次 savedGame、members；最後小華 list
- **預期輸出**：200，原 receipt 包含自己的原序號 1 及「你好」；room.messages=[]、canAct=false；在線分支 finished、保存 timeout/小華，暫離分支 paused、保存 in_progress；小華 GET 恰好原兩則
- **必須不變**：棋局步數、兩席最後在線及完整兩則清單不變
- **預期 Red**：原收據正確卻洩漏小華「收到」於 room，或新增第 3 筆，或回應後首讀仍缺應有效裁定
- **需求依據**：FR-010、FR-013、FR-015、FR-016、US3-2

#### FE-09 兩位玩家和房外頁可見性及重整

- **類型**：Acceptance Journey
- **介面／seam**：F3、F4／O4、原分頁重整
- **意圖**：防止房訊排序重整後遺失或洩漏給房外
- **前置條件**：Fixture「雙頁一手」；另開小美的獨立訪客頁且僅取得 K
- **輸入**：
  1. 小明輸入「你好」按傳送，雙方確認後小華輸入「<b>將軍</b>」按傳送。
  2. 小美使用房碼嘗試加入已開局的房間，查看聊天區。
  3. 小華在期限內重整原頁，小明維持連線。
- **觀測通道**：三頁可見內容、發訊暱稱、聊天項目順序、棋盤與回合
- **預期輸出**：
  1. 兩席依序顯示小明「你好」、小華「<b>將軍</b>」；標記字元原樣顯示，訊息未產生 b 元素。
  2. 小美看見 0 則此房訊息，無房內聊天清單。
  3. 小華回到原座位，仍見同順序、暱稱與完整文字，兩頁一致。
- **必須不變**：原第一手與小華回合保留
- **預期 Red**：重整後兩則反序，或房外頁看到任一則
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-10 無效聊天保留草稿與提示

- **類型**：TDD Slice
- **介面／seam**：F4／O4
- **意圖**：防止使用者送出不合規文字後失去可修正的草稿
- **前置條件**：Fixture「雙頁一手」；小明先送「你好」且兩席都已看到，每例重置
- **輸入**：小華分別輸入兩個空格、101 個「好」按傳送
- **觀測通道**：小華輸入區、提示及兩頁訊息清單
- **預期輸出**：依序顯示「請輸入訊息」、「訊息最多 100 字」，輸入區保留對應草稿
- **必須不變**：兩頁都只保留原第 1 則「你好」
- **預期 Red**：錯誤後草稿被清除，或清單出現無效文字
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機無額外延遲、兩頁前景連線時，對手在落子確認後 2 秒內看到該手和新狀態 | Acceptance Journey | FE-01 | 七手分別斷言 ≤ 2,000 ms，規格沒有百分位門檻 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 線上建房與加入 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 房碼與雙席上限 | US1 | DB-02、BE-02、BE-08、BE-10、FE-06 |
| FR-003 各自準備與唯一開局 | US1 | DB-03、BE-03、BE-04、FE-01 |
| FR-004 同步、回合及舊版防護 | US1 | BE-05、BE-06、FE-01、FE-02 |
| FR-005 合法落子與拒絕保護 | US1、US2 | DB-04、BE-06、BE-17、DB-06、DB-07、DB-19、BE-19、BE-24 |
| FR-006 連四優先與和局 | US1 | BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、FE-01 |
| FR-007 等候離房 | US1 | BE-09、BE-10 |
| FR-008 對局離房認輸 | US2 | DB-08、DB-09、DB-10、BE-23、BE-25、FE-08 |
| FR-009 暫離 5 秒 | US2 | DB-19、BE-19、FE-07 |
| FR-010 重連、期限及裁定 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、BE-20、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、FE-07、BE-29、BE-35、BE-36、BE-37 |
| FR-011 原席復原 | US2 | DB-05、DB-11、DB-13、BE-20、BE-21、BE-22、BE-26、BE-27、FE-07 |
| FR-012 房內聊天與棋局獨立 | US3 | BE-29、BE-30、BE-31、BE-36、FE-09 |
| FR-013 聊天限制及到期可見性 | US3 | BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、FE-09、FE-10 |
| FR-014 純文字 | US3 | BE-32、FE-09 |
| FR-015 保存與復原 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、BE-05、BE-06、BE-11、DB-05、DB-11、DB-13、DB-14、DB-15、DB-16、DB-20、BE-20、BE-21、BE-23、BE-26、BE-27、FE-07、BE-29、BE-30、BE-36、BE-37、FE-09 |
| FR-016 授權、併發及重播 | US1、US2、US3 | BE-01、BE-04、BE-07、BE-18、DB-06、DB-07、DB-08、DB-09、DB-10、DB-17、DB-18、DB-20、BE-22、BE-23、BE-24、BE-25、BE-28、BE-31、BE-34、BE-36、BE-37 |
| FR-017 既有模式 | US1 | FE-03、FE-04 |
| FR-018 指定桌遊樣式 | US1 | FE-05 |
| NFR-001 本機雙頁確認到呈現 ≤ 2 秒 | US1 | FE-01 |
| SC-001 雙頁七手直連四 | US1 | FE-01 |
| SC-002 對手同步 2 秒 | US1 | FE-01 |
| SC-003 同手併送只生效一次 | US1 | BE-07 |
| SC-004 原席棋局與訊息復原 | US2、US3 | BE-20、BE-21、BE-30、FE-09 |
| SC-005 合法兩頁可見，房外零訊息 | US3 | BE-34、FE-09 |

- NFR-001、SC-001、SC-002 與 FR-017、FR-018 由前端畫面驗證。HTTP 或 Store 無從觀測對手頁呈現、既有模式入口和實際樣式。
- FR-005、FR-007、FR-016、SC-003 由後端驗證核心效果。直接提交非法落子、讀回釋位及準備值、核對交易收據與併送棋步，需要 HTTP 或 Store 的公開結果。使用者旅程另核對正常行棋、顯示與關盤。FR-005 的常規拒絕維持原結果，DB-06、DB-07 與 BE-24 另外保護同一拒絕下獨立生效的終局。
- Global 驗收 1 由 BE-21、BE-30 與 FE-09 驗證；Global 驗收 2 由 BE-04、BE-07、BE-18、BE-22 至 BE-28、BE-31、BE-34、BE-37 與 DB-20 驗證各對應斷言。

## 風險與未涵蓋

- **HTTP 裁定歸因**：真 HTTP 的 online 排程可能先評估；固定業務 Clock 不能證明誰先寫。停送其他玩家請求，回應後先從新連線讀 savedGame、moves、members；同步會寫狀態，留到首次讀取後。BE-24、BE-25、BE-26、BE-27 的傳輸與資格保留。DB-06／07 對應有效輪次下在線者與逾期者的落子，各自以 Store play 首讀對照拒絕但漏保存。DB-08／09／10 對應到期者、在線者、暫離仍有期限者三種離房；交換角色會改變效果，故各存獨立案例。DB-11／12／13 分別保護到期席同步時的裁定、等待和另一席真正返回。DB-14／15／16／20 保護後續到期、同時到期、延後第一次評估及已提交終局，不能用同一次雙到期讀值代替。DB-17／18 保護原棋步重播的在線及等待分支。直接交易均使用原時序與資格，無排程或他人覆寫，且保留整合驗證。排程實際啟動、接線與全部元件採同一注入時鐘仍待實作驗證。
- **聊天與其他重播的持久化歸因**：BE-36、BE-37 分別驗證首次發訊與發訊重播的角色、回應及首次唯讀所見，兩列依對手在線與暫離分開。排程、sync、具同一房的 play／leave 或另一受期限約束的命令都可先保存該房裁定；它們沒有本人的訊息授權與原訊息收據，無等價公開替代入口。GET 聊天僅可讀訊息，無法揭示裁定寫入者。BE-28 的 create、join、ready 亦缺少等同原重播和期限處理的獨立能力證據；Store registerRoom、joinRoom、ready 的宣告不足以確認完整的到期重播交易，不能借用 DB-17 的 play 證據。若排程先補寫，仍可能漏掉個別目標操作的提交。要證明歸因須有測試環境的排程隔離、獨立寫入者與處理順序的證據，或有保留同一交易效果的公開邊界。
- **離席後的時間**：DB-10 的公開 members 只讀有效席，離席者最後在線不可直接讀。此案以保存 resignation／小明勝攔截「當成返回而先給小華 timeout 勝」的反例，但無法排除隱藏的多餘最後在線寫入。合法 leave 成功已離席，重送走 room=null（BE-23），不同於尚未離席的到期成功重播。
- **競爭與回滾**：BE-07、BE-31 可辨識同操作重複寫入；併發結果本身無法證明房鎖取得順序。資料來源沒有可控制操作收據與棋步之間失敗、或跨房收據鍵爭用的公開注入／觀測能力，部分失敗回滾與精確提交次序待驗。獨立終局分支已有 DB-20 的唯讀保存斷言，後續操作不能靠重新同步補成正確結果。
- **契約與執行差距**：以本功能 OpenAPI 的 code、canAct、Receipt.message 等為斷言，參考 DTO 宣告較舊。顯示錯誤提示只固定 UI 文件提供的文字，沒有文字的拒絕依錯誤代碼和可觀察意義驗證。先手用兩個固定輸入驗證分支，沒有量測抽籤分布。既有人機策略細節沒有參考規格，FE-04 驗證可繼續對戰。

