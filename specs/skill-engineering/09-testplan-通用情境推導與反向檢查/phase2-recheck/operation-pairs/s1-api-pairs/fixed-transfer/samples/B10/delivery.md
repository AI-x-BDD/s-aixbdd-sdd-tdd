# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`research.md` §1–4、`techstack.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
- 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單，依規格首版範疇排除。
  - FR-001～FR-018、NFR-001 與 SC-001～SC-005 均有案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先驗准入、開局、落子、基本同步與棋盤。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已驗證的一手棋局與雙頁操作，擴充在線和裁定。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用已驗證的原位重整、持久化和時限前提，加入訊息。 |

- 順序與優先序一致。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.2–5 模式、入房與等候 | US1 | 畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3.3 O2、§4–5 棋盤與終局 | US1、US2 | 畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4–5 斷線、恢復與離開 | US1、US2、US3 | 畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§4–5 聊天與錯誤 | US3 | 畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、info.description | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、MySQL Testcontainers，公開規則、Store 交易及 HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 畫面 | F1、F2、F3、F4 | Playwright Chromium 雙頁與真後端；Node 狀態協調單元測試補充 | `npm --prefix connect-four/frontend run test:e2e`；狀態層 `npm --prefix connect-four/frontend test` |

命令依 research.md §4；HTTP 斷言取當前 OpenAPI，參考 Java 宣告用於判斷可呼叫邊界。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.createRoom/addMember/registerRoom/joinRoom/ready/members` | D1 | 席位限制、失敗交易的殘留、重送收據一致性 | HTTP Bearer 驗證與提示 |
| `OnlineRoomStore.createGame/addMove/moves/savedGame/play/leave/sync/assessRooms` | D2、D3 | 棋步與裁定提交、時限原值及重試後的結果 | HTTP 接線、實際排程註冊 |
| `OnlineRoomStore.members(roomId)` | D1、D3 | 首次唯讀的有效席位與最後在線時間 | 暫停房間狀態的單獨持久化 |
| 建房、加入、準備 POST | B1 | 房碼與席位授權、開局判定、重送 | 瀏覽器控件 |
| 落子 POST；`OnlineRoom.play/snapshot` | B2 | 重力、回合、禁止落子與連四和局 | 領域方法本身無法證明授權和提交 |
| 同步、離開 POST | B3 | 舊憑證的續局與離房、等待及裁定快照 | 有其他寫入者時的裁定來源 |
| 訊息 GET／POST | B4、D4 | 權限、順序、讀回持久資料 | GET 看不到裁定與在線時間；無已確認的公開聊天 Store |
| 模式選單、表單、等候與準備 | F1 | 入房與模式的可操作性、錯誤提示 | 收據交易 |
| 對局棋盤及狀態回應 | F2 | 雙頁同步、舊快照覆蓋、合法欄及終局鎖定 | 排程和交易歸因 |
| 離房確認、斷線、原頁重整 | F3 | 鎖盤、續回座位和終局呈現 | 毫秒精度與首位寫入者 |
| 該房聊天操作及文字呈現 | F4 | 草稿、權限提示、純文字與排序 | 資料庫交易中斷點 |

**時限操作的候選比對**（research.md §2–4、OpenAPI `info.description`、plan.md B3、參考 Java 宣告）：

- 落子、離房和訊息各有自己的已授權 HTTP 發起者，不更新在線時間。同步既可觸發裁定，也能讓未到期的原席位真正返回。排程可補做裁定，但沒有原命令的授權、動作效果與錯誤回應。兩個候選都會掩蓋目標漏寫，歸因案例禁止它們先執行。前端輪詢、雙席另一分頁、新操作與重送同樣在首次取證前排除。
- 落子及離房另外有 `OnlineRoomService.play/leave` 公開宣告，仍須核對服務依賴、授權及排程隔離；沒有獨立建立服務且驗證交易接線的證據。選擇 Store 的 `play/leave` 做隔離，使用原席位雜湊、原遊戲與正確輪次、合法欄和新操作 ID，直接確認交易結果與首次持久讀取。服務和 HTTP 路徑仍用後端案例，因此 Store 證據限於原席位雜湊至資料提交。
- 同步使用原席位雜湊與同一時鐘的 Store `sync` 可以隔離；`OnlineRoomService.sync` 有原授權入口但無已證實的獨立接線。到期席與尚可返回席分別驗證；一方在線、仍在期限內離線和兩席皆已到期有不同效果。使用 `assessRooms` 可以證明背景評估交易本身；程式的定時回呼並非可獨立呼叫的公開 seam。
- `OnlineRoom.play/resign/evaluate/checkIn/finish` 只提供領域行為或直接指定結果；無實際憑證與持久提交。 `addMove` 只存棋步。兩者都無法替代到期命令。 `savedGame/moves/members` 是有摘錄證實的唯讀首讀，GET 訊息只用於觀測訊息；有狀態的 POST 同步留到取證後。
- 聊天 POST 無可確認的等價 Service 或 Store。GET 不確認在線也無法產生裁定；唯一可用的整合入口是有資格條件的原 POST。HTTP 排程隔離、寫入者與回應前的提交順序若無法驗證，依「風險與未涵蓋」限縮歸因。
- 進行中的認輸、逾時前暫停房認輸、已到期拒絕和終局後離房分開比較。仍具資格的離房可能另寫認輸，已到期時必須先適用逾時；不能用認輸勝方恰好相同證明原因及提交順序。先落成的連四及先提交的逾時都由已保存的結果和勝方作比較，確保後來的合法成員操作無法改寫。

## 測試資料與環境

### 環境

- **資料庫**：每個案例用新 MySQL 8.4 `connect_four_test`，先套用遷移；重啟案例只重啟 HTTP 並沿用該資料庫。獨立容器在案例結束後關閉。依 research.md §3–4，直接 Store 可連新容器。首次可用在遷移與公開 Store 實作後。
- **分頁**：測試服務 8194、5194，兩位或三位用獨立 Chromium 情境，同一頁重整保留其原憑證。後端 HTTP 隔離環境可用分配埠。功能案例安排下一事件前停住業務時鐘；NFR 使用本機真實經過時間。
- **時間**：T0 是 `2026-12-13T00:00:00Z`，T+n 為再過 n 秒。商業時鐘以 research.md §3–4 的注入能力規劃；直接 Store 以入參時間或時鐘控制，HTTP 使用注入的業務時鐘。零背景寫入的案例只啟動遷移後的 Store，無 HTTP、排程和分頁。HTTP 歸因需要另行證實能控制排程並排除其他寫入，未確認時以風險所列範圍為準。畫面時間案例在送出指定請求前須確認上一請求已完成。
- **先手**：小明先手。先手選擇另驗證兩個注入結果，依 research.md §4。
- **識別**：A、B、C 分別為小明、小華、小美的獨立分頁身分。HTTP 取各分頁所產生的 Bearer；R、K、G、各席位 ID 取同案建房、加入或開局回應。本文 `o(n)` 是 `00000000-0000-4000-8000-` 加 12 位零填補十進位 n 的 UUID，除明示重送外各操作不同。Store 建立資料使用 R=o(901)、A=o(902)、B=o(903)、C=o(904)、G=o(905)、K=K7M4PX；其 tokenHash 為 32 bytes 全部 01、02、03，requestHash 為 32 bytes 反覆填入操作序號的單一 byte；同一請求重放用原雜湊。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 空庫分頁 | 小明、小華、小美及空資料庫 | 依環境「資料庫」「分頁」「識別」建立 | US1 首案 |
| Store 單席 | R 只有小明，T0 | `createRoom(R,K,A,"小明",A 的 tokenHash,T0)` | US1 DB-01 後 |
| Store 雙席空局 | R、A 紅先手、B 黃，兩席最後在線 T0，G 無棋步 | Store 單席加 `addMember(R,B,"小華",YELLOW,B 的 tokenHash,T0)`、`createGame(R,G,A,T0)` | US1 DB-02 後 |
| Store 已下一手 | 第 1 手 A 第 1 欄，輪到 B | Store 雙席空局加 `addMove(G,1,1)` | US1 DB-03 後 |
| HTTP 單席 | 小明等待 | A POST `/api/online/rooms`，`{operationId:o(1),nickname:"小明"}` | US1 BE-01 後 |
| HTTP 雙席 | 小明、小華在 R | HTTP 單席，B POST `/api/online/rooms/join`，`{operationId:o(2),code:K,nickname:"小華"}` | US1 BE-02 後 |
| HTTP 空棋局 | 已開局，T0，A 先手 | HTTP 雙席，A、B 依序 POST `/api/online/rooms/{roomId}/ready`，`{operationId:o(3)}`、`{operationId:o(4)}` | US1 BE-05 後 |
| HTTP 已下一手 | 第 1 手 A 第 1 欄，輪到 B | HTTP 空棋局送 M(A,10,1,1) | US1 BE-06 後 |
| 雙頁一手 | 小明、小華連線，盤面 1 手，輪到小華 | 依 FE-01 步驟 1–4 各重建一間新房 | US1 FE-01 後 |
| 房內一則訊息 | HTTP 已下一手，原順序只有小明的「你好」 | A POST `/api/online/rooms/{roomId}/messages`，`{operationId:o(60),messageText:"你好"}` | US3 BE-36 後 |

**輸入記法**：M(席,n,手,欄) 是該席對 `POST /api/online/rooms/{roomId}/moves` 送 `{operationId:o(n),gameId:G,turnNumber:手,columnNumber:欄}`。序列回放以 A、B 交替，手數從 1 起，每手用 o(100+手數)。棋盤從頂列往底列；棋步列號從底部往上。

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

- 「等於／為」比對所列欄位或文字值；「同／仍／不變」比對輸入前所列值。「恰好／只有」比對項目及數量；序列逐項依序比對。「不含」搜尋整份回應或指定畫面。
- 「盤面不變」對勝負可另斷言；盤面比較 42 格、手數及最後一手。Store 棋步以有序的手數與欄比對，棋盤由同一先手依重力重建。回合以成員 ID 比對，玩家顏色取指派席位。
- 「停用」表示該欄無法操作；「2 秒內」用同一單調時鐘比對發起方收到成功確認到對手畫面出現新盤與回合，差值 ≤ 2000 ms。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003
- **Independent Test**：由 FE-01 驗證。

#### DB-01 建立席位後可從新連線讀回

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.createRoom/members`
- **意圖**：防止建房遺漏首席。
- **前置條件**：Fixture「空庫分頁」
- **輸入**：`createRoom(R,K,A,"小明",A 的 tokenHash,T0)`
- **觀測通道**：`OnlineRoomStore.members(R)`
- **預期輸出**：恰好一席，ID A、暱稱小明、紅、未準備、最後在線 T0。
- **必須不變**：無，輸入前沒有同房資料可比。
- **預期 Red**：查回空清單。
- **需求依據**：FR-001、FR-015

#### DB-02 雙席只建立一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.addMember/createGame/savedGame`
- **意圖**：防止雙席開出無法讀回的棋局。
- **前置條件**：Fixture「Store 單席」
- **輸入**：`addMember(R,B,"小華",YELLOW,B 的 tokenHash,T0)` 後 `createGame(R,G,A,T0)`。
- **觀測通道**：`OnlineRoomStore.members(R)` 與 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：恰好 A、B 兩席；棋局 G、先手 A、空棋步、進行中。
- **必須不變**：A 的原席位 ID、暱稱與最後在線 T0。
- **預期 Red**：小華未讀回或棋局缺失。
- **需求依據**：FR-001、FR-003、FR-015

#### DB-03 棋步由新連線依手數讀回

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.addMove/moves/savedGame`
- **意圖**：防止確認棋步只留在記憶體。
- **前置條件**：Fixture「Store 雙席空局」
- **輸入**：`addMove(G,1,1)`。
- **觀測通道**：新連線的 `moves(G)`、`OnlineRoomStore.savedGame(R)`
- **預期輸出**：棋步恰為 [(1,1)]，棋局 G。
- **必須不變**：先手 A、結果進行中。
- **預期 Red**：讀回棋步數 0。
- **需求依據**：FR-015

#### BE-01 建房得到唯一首席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止合法建房未回傳可分享房碼。
- **前置條件**：Fixture「空庫分頁」
- **輸入**：A 送 `{operationId:o(1),nickname:"小明"}`。
- **觀測通道**：HTTP 回應
- **預期輸出**：201，房碼非空；房間 waiting，恰好小明一席、回應的 youMemberId 為該席；整份回應不含 Bearer 值。
- **必須不變**：無，輸入前沒有同房資料可比。
- **預期 Red**：201 但房碼為空。
- **需求依據**：FR-001、US1-1

#### BE-02 以房碼占用另一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止成功加入卻沒有原房中的第二席。
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：B 送 `{operationId:o(2),code:K,nickname:"小華"}`。
- **觀測通道**：HTTP 回應
- **預期輸出**：201，R 恰好小明、小華兩異色席，youMemberId 為小華。
- **必須不變**：房碼 K 與小明原席。
- **預期 Red**：201 卻仍只有小明一席。
- **需求依據**：FR-001、FR-002、US1-1

#### BE-03 完整等候房拒絕第三人

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止第三人占用已滿房的席位。
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：C 送 `{operationId:o(5),code:K,nickname:"小美"}`。
- **觀測通道**：回應後先讀 `OnlineRoomStore.members(R)`
- **預期輸出**：409 ROOM_FULL。
- **必須不變**：恰好 A、B 原席。
- **預期 Red**：409 ROOM_FULL 但唯讀看到小美取代原席。
- **需求依據**：FR-002、US1-2

#### BE-04 同時加入爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止二人各自確認同一個空席。
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：B、C 同時送 `{operationId:o(2),code:K,nickname:"小華"}` 和 `{operationId:o(5),code:K,nickname:"小美"}`。讓成功者以原輸入重送一次。
- **觀測通道**：兩份首次回應，重送前後的 `OnlineRoomStore.members(R)`，重送回應
- **預期輸出**：首次一份 201、另一份 409 ROOM_FULL，唯讀只有兩席；重送仍為 201 和成功者原收據、相同會員 ID。
- **必須不變**：A 的席位與暱稱。
- **預期 Red**：兩份都回 201，或重送另建新席。
- **需求依據**：FR-002、FR-016

#### BE-05 第二席準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重送準備重新開局。
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：A 送 `{operationId:o(3)}`；B 同時送兩次 `{operationId:o(4)}`，再以 `{operationId:o(6)}` 準備。
- **觀測通道**：各回應、首次開局後的 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：A 準備後仍 waiting 且 game=null；兩份 B 首次收據相同，後續回應及保存皆為同一 G、moveCount=0；分別注入兩個先手結果，空盤與 firstMemberId 對應所選席。
- **必須不變**：原房及兩席。
- **預期 Red**：重送後 game.id 更換。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 合法落子採重力及輪替

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止確認落子沒有保存正確一手。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：M(A,10,1,1)。
- **觀測通道**：回應及 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：200，紅棋為欄 1 底列，moveCount=1、turnNumber=2、currentMemberId=B；保存棋步恰為 [(1,1)]。
- **必須不變**：G、先手 A、其他 41 格為空。
- **預期 Red**：回應正確但 savedGame 無棋步。
- **需求依據**：FR-004、FR-005、FR-015

#### BE-07 拒絕非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非法落子留下新棋步。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：M(B,11,1,1)；固定 T0。
- **觀測通道**：回應後先讀 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：已確認的有序棋步、結果與勝方維持輸入前的值。
- **預期 Red**：錯誤碼正確但保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-08 拒絕舊手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非法落子留下新棋步。
- **前置條件**：Fixture「HTTP 已下一手」
- **輸入**：M(B,11,1,2)；固定 T0。
- **觀測通道**：回應後先讀 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已確認的有序棋步、結果與勝方維持輸入前的值。
- **預期 Red**：錯誤碼正確但保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-09 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非法落子留下新棋步。
- **前置條件**：Fixture「HTTP 空棋局」；依序落子 [3,3,3,3,3,3]。
- **輸入**：M(A,11,7,3)；固定 T0。
- **觀測通道**：回應後先讀 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：已確認的有序棋步、結果與勝方維持輸入前的值。
- **預期 Red**：錯誤碼正確但保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕越界

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非法落子留下新棋步。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：分開測 M(A,11,1,0) 與 M(A,11,1,8)；固定 T0。
- **觀測通道**：回應後先讀 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：已確認的有序棋步、結果與勝方維持輸入前的值。
- **預期 Red**：錯誤碼正確但保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非法落子留下新棋步。
- **前置條件**：Fixture「HTTP 空棋局」；依序落子 [1,2,1,2,1,2,1]。
- **輸入**：M(B,11,8,2)；固定 T0。
- **觀測通道**：回應後先讀 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：已確認的有序棋步、結果與勝方維持輸入前的值。
- **預期 Red**：錯誤碼正確但保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕房外落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非法落子留下新棋步。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：M(C,11,1,1)；固定 T0。
- **觀測通道**：回應後先讀 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：已確認的有序棋步、結果與勝方維持輸入前的值。
- **預期 Red**：錯誤碼正確但保存多一手。
- **需求依據**：FR-016

#### BE-13 同一手同時提交一次生效

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止相同操作 ID 造成第二次換手。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：同時送兩份 M(A,10,1,1)，並以 M(A,10,1,2) 驗證同 ID 不同內容。
- **觀測通道**：兩份首次回應，存檔 `OnlineRoomStore.savedGame(R)`；衝突回應。
- **預期輸出**：兩份 200 的原收據相同，保存恰好 [(1,1)]，最新回合為 B、手數 1；變更輸入回 409 OPERATION_CONFLICT。
- **必須不變**：G 與先手 A。
- **預期 Red**：多出棋步、回到 A 回合或變更輸入被接受。
- **需求依據**：FR-016、SC-003

#### BE-14 橫直與兩種斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手產生錯誤的終局。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：各用新房依序落欄：[1, 2, 1, 2, 1, 2, 1]、[1, 1, 2, 2, 3, 3, 4]、[1, 2, 2, 3, 7, 3, 3, 4, 7, 4, 6, 4, 4]、[7, 6, 6, 5, 1, 5, 5, 4, 1, 4, 2, 4, 4]。
- **觀測通道**：逐手回應及末手後的 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：末手前都是 in_progress，末手 moveCount 等於序列長度、result=connect_four、winnerMemberId=A、currentMemberId 與 turnNumber 為 null；保存相同結果及勝方。
- **必須不變**：原先手與前面已確認的棋步。
- **預期 Red**：末手保存的結果仍為 in_progress、或勝方／和局與指定結果不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-15 滿盤沒有連四判和

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手產生錯誤的終局。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：各用新房依序落欄：[5, 4, 3, 2, 6, 4, 6, 6, 2, 1, 2, 1, 1, 3, 6, 3, 6, 7, 6, 1, 2, 1, 3, 5, 1, 3, 5, 3, 7, 7, 4, 2, 2, 5, 4, 5, 7, 5, 4, 4, 7, 7]。
- **觀測通道**：逐手回應及末手後的 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：末手前都是 in_progress，末手 moveCount 等於序列長度、result=draw、winnerMemberId=null、currentMemberId 與 turnNumber 為 null；保存相同結果及勝方。
- **必須不變**：原先手與前面已確認的棋步。
- **預期 Red**：末手保存的結果仍為 in_progress、或勝方／和局與指定結果不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-16 滿盤連四優先判勝

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一手產生錯誤的終局。
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：各用新房依序落欄：[5, 5, 6, 6, 3, 5, 3, 5, 2, 7, 6, 1, 6, 7, 1, 1, 1, 2, 1, 1, 6, 2, 5, 2, 7, 4, 3, 6, 2, 7, 4, 7, 7, 4, 5, 3, 4, 4, 2, 3, 3, 4]。
- **觀測通道**：逐手回應及末手後的 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：末手前都是 in_progress，末手 moveCount 等於序列長度、result=connect_four、winnerMemberId=B、currentMemberId 與 turnNumber 為 null；保存相同結果及勝方。
- **必須不變**：原先手與前面已確認的棋步。
- **預期 Red**：末手保存的結果仍為 in_progress、或勝方／和局與指定結果不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 等候房離開清準備並可補位

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止前隊友的準備狀態帶入新隊伍。
- **前置條件**：Fixture「HTTP 雙席」；A 送準備 o(3)。
- **輸入**：B 離開 `{operationId:o(20)}`，先讀席位；C 再以 K、暱稱小美、o(21) 加入。
- **觀測通道**：離開與加入回應、加入前的 `OnlineRoomStore.members(R)`
- **預期輸出**：離開 200；首次席位唯讀恰好 A 且未準備；C 加入 201，保留 R、替補 B 的色席、game=null。
- **必須不變**：A 席位 ID、暱稱與房碼。
- **預期 Red**：離開成功但 A 仍準備。
- **需求依據**：FR-007、US1-7

#### BE-18 空房的房碼立即失效

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止空房能被舊房碼重新進入。
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：A 離開 `{operationId:o(20)}`，C 用 K、暱稱小美、o(21) 加入。
- **觀測通道**：兩份回應與 `OnlineRoomStore.members(R)`
- **預期輸出**：離開 200，members 空；加入 404 ROOM_NOT_FOUND，回應不含 R 的房內內容。
- **必須不變**：無，最後一個座位在離開時釋出。
- **預期 Red**：加入舊房碼回 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-19 兩席同步讀同一確認盤

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止兩位合法席同步到不同的盤面。
- **前置條件**：Fixture「HTTP 已下一手」
- **輸入**：A、B 各 POST 同步；使用原 Bearer，無請求 body。
- **觀測通道**：HTTP 回應
- **預期輸出**：兩份 200 的 game 都是 G，欄 1 底列紅棋、手數 1、下一手 2、currentMemberId=B；youMemberId 各為自己。
- **必須不變**：房碼與已確認棋步、比賽結果。
- **預期 Red**：A 看到第 1 手而 B 仍見空盤。
- **需求依據**：FR-004、US1-4

#### FE-01 兩位訪客從建房完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／雙頁建房與對局
- **意圖**：防止雙頁流程無法得到同一勝方。
- **前置條件**：Fixture「空庫分頁」；環境「先手」。
- **輸入**：
  1. 小明選「線上雙人」，暱稱填小明，按「建立房間」。
  2. 小華另頁選「線上雙人」，暱稱填小華、房碼填畫面 K，按「加入房間」。
  3. 兩頁各按「準備」。
  4. 小明選第 1 欄。
  5. 依序小華 2、小明 1、小華 2、小明 1、小華 2。
  6. 小明選第 1 欄。
- **觀測通道**：兩頁房碼、座位、盤面、已確認手數、回合文字與欄按鈕；第一手落子成功回應的接收時點。
- **預期輸出**：
  1. 顯示 K、小明座位及「等待朋友加入」。
  2. 雙頁同 K，兩位暱稱與各自相異席位。
  3. 雙頁同一空盤，只有小明欄位可落子。
  4. 小明確認成功後 2 秒內，小華同見底列紅棋、手數 1 與「輪到你了」，小明見「等待對手落子」且各欄停用。
  5. 每手均同盤同手數，只有下一席能落子；第 6 手後第 1 欄三顆紅、第 2 欄三顆黃。
  6. 第 7 手後第 1 欄直連四，雙頁皆見「小明獲勝」且全部欄停用。
- **必須不變**：加入後兩席與房碼維持。
- **預期 Red**：一頁顯示「小明獲勝」，另一頁仍顯示輪到下一手。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-4、US1-6

#### FE-02 舊狀態晚到不回盤

- **類型**：TDD Slice
- **介面／seam**：F2／對局同步畫面
- **意圖**：防止晚到的舊同步覆蓋確認盤。
- **前置條件**：Fixture「雙頁一手」；保留手數 1 的同房同步回應（revision v）；小華第 2 欄確認第 2 手（revision >v）。
- **輸入**：於畫面確認手數 2 後，送達原先保留的舊回應。
- **觀測通道**：小明頁面棋盤、手數、回合及可用欄
- **預期輸出**：舊回應處理後仍是 2 手、欄 2 底列黃棋、小明顯示「輪到你了」。
- **必須不變**：送達前的兩手盤、回合與欄控制。
- **預期 Red**：手數退回 1、黃棋消失。
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式能繼續走棋

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人與人機入口
- **意圖**：防止線上功能破壞既有走棋入口。
- **前置條件**：Fixture「空庫分頁」
- **輸入**：分開開「同機雙人」與「人機對戰」；同機選第 1 欄及第 2 欄；人機玩家選第 1 欄。
- **觀測通道**：棋盤、席位、欄位可用性
- **預期輸出**：同機兩手分屬紅黃且位於欄底；人機顯示玩家與電腦，電腦回合暫停玩家輸入，完成應手後可繼續。
- **必須不變**：已放的棋子留在原位置。
- **預期 Red**：進入任一既有模式後無法落第一手。
- **需求依據**：FR-017、US1-8

#### FE-04 線上盤面採指定視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上模式畫面
- **意圖**：防止線上對局缺少約定的棋色及對比。
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小華點第 2 欄；檢視兩席畫面。
- **觀測通道**：棋盤與棋子的計算樣式、欄按鈕
- **預期輸出**：背景 #0B1630、棋盤 #15294B、紅棋 #F76472、黃棋 #FFD15C；使用 ui/plan.md §2 的系統字體組；欄按鈕有可讀名稱且合法欄能操作。
- **必須不變**：首手紅棋位置。
- **預期 Red**：紅黃兩棋使用同色。
- **需求依據**：FR-018、US1-8

#### FE-05 房滿與關閉提示可見

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止加入失敗時沒有可辨識的原因。
- **前置條件**：Fixture「空庫分頁」；分開以雙頁依 FE-01 前兩步建立滿房、以單席建房後離開取得已關房碼。
- **輸入**：小美在各新頁填「暱稱」小美、「房碼」為相應 K，按「加入房間」。
- **觀測通道**：小美表單下方
- **預期輸出**：滿房顯示「房間已滿」；已關閉顯示「找不到房間，或房碼已失效」。
- **必須不變**：原房碼輸入與未入房的頁面狀態。
- **預期 Red**：兩個失敗都只見通用提示。
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-006、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、SC-004
- **Independent Test**：由 FE-06 驗證。

#### DB-04 五秒前未離線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync/savedGame/members`
- **意圖**：防止同步在指定角色及門檻算錯在線裁定。
- **前置條件**：Fixture「Store 已下一手」；環境「時間」，只啟動 Store。 
- **輸入**：用 B 原雜湊於 T+4.999999 呼叫 `sync(R,B 的 tokenHash,Clock)`。
- **觀測通道**：同步回傳及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：回傳狀態 playing；首次保存結果 in_progress、勝方 null；成員最後在線 B=T+4.999999、A=T0。
- **必須不變**：G、棋步 [(1,1)]、先手與原席 ID。
- **預期 Red**：提早進入 paused。
- **需求依據**：FR-009、US2-2

#### DB-05 恰五秒進入暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync/savedGame/members`
- **意圖**：防止同步在指定角色及門檻算錯在線裁定。
- **前置條件**：Fixture「Store 已下一手」；環境「時間」，只啟動 Store。 
- **輸入**：用 B 原雜湊於 T+5 呼叫 `sync(R,B 的 tokenHash,Clock)`。
- **觀測通道**：同步回傳及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：回傳狀態 paused；首次保存結果 in_progress、勝方 null；成員最後在線 B=T+5、A=T0。
- **必須不變**：G、棋步 [(1,1)]、先手與原席 ID。
- **預期 Red**：仍回 playing。
- **需求依據**：FR-009、US2-2

#### DB-06 原席在三十秒前返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync/savedGame/members`
- **意圖**：防止同步在指定角色及門檻算錯在線裁定。
- **前置條件**：Fixture「Store 已下一手」；環境「時間」，只啟動 Store。 先於 T+26 以 B 同步並確認暫停。
- **輸入**：用 A 原雜湊於 T+29.999999 呼叫 `sync(R,A 的 tokenHash,Clock)`。
- **觀測通道**：同步回傳及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：回傳狀態 playing；首次保存結果 in_progress、勝方 null；成員最後在線 A=T+29.999999、B=T+26。
- **必須不變**：G、棋步 [(1,1)]、先手與原席 ID。
- **預期 Red**：有效原席仍無法恢復。
- **需求依據**：FR-010、FR-011、US2-3

#### DB-07 到期本人同步留下等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync/savedGame/members`
- **意圖**：防止同步在指定角色及門檻算錯在線裁定。
- **前置條件**：Fixture「Store 已下一手」；環境「時間」，只啟動 Store。 先於 T+10 以 B 同步。
- **輸入**：用 A 原雜湊於 T+30 呼叫 `sync(R,A 的 tokenHash,Clock)`。
- **觀測通道**：同步回傳及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：回傳狀態 paused；首次保存結果 in_progress、勝方 null；成員最後在線 A=T0、B=T+10。
- **必須不變**：G、棋步 [(1,1)]、先手與原席 ID。
- **預期 Red**：A 的最後在線變成 T+30。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 在線對手由到期者同步觸發勝局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync/savedGame/members`
- **意圖**：防止同步在指定角色及門檻算錯在線裁定。
- **前置條件**：Fixture「Store 已下一手」；環境「時間」，只啟動 Store。 先於 T+29 以 B 同步。
- **輸入**：用 A 原雜湊於 T+30 呼叫 `sync(R,A 的 tokenHash,Clock)`。
- **觀測通道**：同步回傳及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：回傳狀態 finished；首次保存結果 timeout、勝方 B；成員最後在線 A=T0、B=T+29。
- **必須不變**：G、棋步 [(1,1)]、先手與原席 ID。
- **預期 Red**：先讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 可返回對手同步後裁定勝局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync/savedGame/members`
- **意圖**：防止同步在指定角色及門檻算錯在線裁定。
- **前置條件**：Fixture「Store 已下一手」；環境「時間」，只啟動 Store。 先於 T+10 以 B 同步。
- **輸入**：用 B 原雜湊於 T+30 呼叫 `sync(R,B 的 tokenHash,Clock)`。
- **觀測通道**：同步回傳及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：回傳狀態 finished；首次保存結果 timeout、勝方 B；成員最後在線 A=T0。
- **必須不變**：G、棋步 [(1,1)]、先手與原席 ID。
- **預期 Red**：先讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-10 雙席恰到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync/savedGame/members`
- **意圖**：防止同步在指定角色及門檻算錯在線裁定。
- **前置條件**：Fixture「Store 已下一手」；環境「時間」，只啟動 Store。 
- **輸入**：用 B 原雜湊於 T+30 呼叫 `sync(R,B 的 tokenHash,Clock)`。
- **觀測通道**：同步回傳及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：回傳狀態 finished；首次保存結果 void、勝方 null；成員最後在線 A=T0、B=T0。
- **必須不變**：G、棋步 [(1,1)]、先手與原席 ID。
- **預期 Red**：同步讓 B 續期或判 B 獲勝。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 一方先逾期再等到另一方逾期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync/savedGame/members`
- **意圖**：防止同步在指定角色及門檻算錯在線裁定。
- **前置條件**：Fixture「Store 已下一手」；環境「時間」，只啟動 Store。 T+10 由 B 同步，T+30 由 A 同步得到等待。
- **輸入**：用 A 原雜湊於 T+40 呼叫 `sync(R,A 的 tokenHash,Clock)`。
- **觀測通道**：同步回傳及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：回傳狀態 finished；首次保存結果 void、勝方 null；成員最後在線 A=T0、B=T+10。
- **必須不變**：G、棋步 [(1,1)]、先手與原席 ID。
- **預期 Red**：第一個到期者續期或末次讀回仍無作廢。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 背景評估獨立提交逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms/savedGame/members`
- **意圖**：防止背景評估只計算結果而漏提交。
- **前置條件**：Fixture「Store 已下一手」；環境「時間」，只啟動 Store。；T+29 用 B 同步後讀到等待、A=T0、B=T+29。
- **輸入**：T+30 只執行 `assessRooms(Clock)`。
- **觀測通道**：操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：首次讀取的結果為 timeout、勝方 B。
- **必須不變**：A=T0、B=T+29、原棋步與先手。
- **預期 Red**：評估返回後的第一次唯讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 play 原席 A 於 T+30 的 timeout（過期拒絕）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/savedGame/members`
- **意圖**：防止原操作回到呼叫端時仍未保存本情境應有的結果。
- **前置條件**：Fixture「Store 雙席空局」；只啟動 Store。T0 起手數 0，T+29 由 B 同步。 送出前唯讀保存最後在線及 in_progress。
- **輸入**：`play(R,A 的 tokenHash,o(40),o(40) 的 requestHash,G,1,2,T+30)`。
- **觀測通道**：收據或拒絕，以及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：操作結果為過期拒絕；首次讀到 result=timeout、勝方 B。如果應認輸則按離房釋席；拒絕時原席仍保留。
- **必須不變**：G、先手、棋步 []，仍可讀的原席 lastSeenAt 仍等於送出前記錄。
- **預期 Red**：命令拒絕或成功後，首次讀到的結果與指定結果不同，或原席被續期。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 play 原席 B 於 T+30 的 timeout（終局拒絕）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/savedGame/members`
- **意圖**：防止原操作回到呼叫端時仍未保存本情境應有的結果。
- **前置條件**：Fixture「Store 已下一手」；只啟動 Store。已有第一手，T+29 由 B 同步。 送出前唯讀保存最後在線及 in_progress。
- **輸入**：`play(R,B 的 tokenHash,o(40),o(40) 的 requestHash,G,2,2,T+30)`。
- **觀測通道**：收據或拒絕，以及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：操作結果為終局拒絕；首次讀到 result=timeout、勝方 B。如果應認輸則按離房釋席；拒絕時原席仍保留。
- **必須不變**：G、先手、棋步 [(1,1)]，仍可讀的原席 lastSeenAt 仍等於送出前記錄。
- **預期 Red**：命令拒絕或成功後，首次讀到的結果與指定結果不同，或原席被續期。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 play 原席 A 於 T+30 的 in_progress（過期拒絕）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/savedGame/members`
- **意圖**：防止原操作回到呼叫端時仍未保存本情境應有的結果。
- **前置條件**：Fixture「Store 雙席空局」；只啟動 Store。T0 起手數 0，T+10 由 B 同步。 送出前唯讀保存最後在線及 in_progress。
- **輸入**：`play(R,A 的 tokenHash,o(40),o(40) 的 requestHash,G,1,2,T+30)`。
- **觀測通道**：收據或拒絕，以及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：操作結果為過期拒絕；首次讀到 result=in_progress、勝方 null。如果應認輸則按離房釋席；拒絕時原席仍保留。
- **必須不變**：G、先手、棋步 []，仍可讀的原席 lastSeenAt 仍等於送出前記錄。
- **預期 Red**：命令拒絕或成功後，首次讀到的結果與指定結果不同，或原席被續期。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 play 原席 B 於 T+30 的 in_progress（暫停拒絕）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/savedGame/members`
- **意圖**：防止原操作回到呼叫端時仍未保存本情境應有的結果。
- **前置條件**：Fixture「Store 已下一手」；只啟動 Store。已有第一手，T+10 由 B 同步。 送出前唯讀保存最後在線及 in_progress。
- **輸入**：`play(R,B 的 tokenHash,o(40),o(40) 的 requestHash,G,2,2,T+30)`。
- **觀測通道**：收據或拒絕，以及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：操作結果為暫停拒絕；首次讀到 result=in_progress、勝方 null。如果應認輸則按離房釋席；拒絕時原席仍保留。
- **必須不變**：G、先手、棋步 [(1,1)]，仍可讀的原席 lastSeenAt 仍等於送出前記錄。
- **預期 Red**：命令拒絕或成功後，首次讀到的結果與指定結果不同，或原席被續期。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-17 play 原席 B 於 T+30 的 void（逾期拒絕）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/savedGame/members`
- **意圖**：防止原操作回到呼叫端時仍未保存本情境應有的結果。
- **前置條件**：Fixture「Store 已下一手」；只啟動 Store。已有第一手，兩席 T0 後均未同步。 送出前唯讀保存最後在線及 in_progress。
- **輸入**：`play(R,B 的 tokenHash,o(40),o(40) 的 requestHash,G,2,2,T+30)`。
- **觀測通道**：收據或拒絕，以及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：操作結果為逾期拒絕；首次讀到 result=void、勝方 null。如果應認輸則按離房釋席；拒絕時原席仍保留。
- **必須不變**：G、先手、棋步 [(1,1)]，仍可讀的原席 lastSeenAt 仍等於送出前記錄。
- **預期 Red**：命令拒絕或成功後，首次讀到的結果與指定結果不同，或原席被續期。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-18 leave 原席 A 於 T+30 的 in_progress（過期拒絕）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止原操作回到呼叫端時仍未保存本情境應有的結果。
- **前置條件**：Fixture「Store 已下一手」；只啟動 Store。已有第一手，T+10 由 B 同步。 送出前唯讀保存最後在線及 in_progress。
- **輸入**：`leave(R,A 的 tokenHash,o(40),o(40) 的 requestHash,Clock=T+30)`。
- **觀測通道**：收據或拒絕，以及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：操作結果為過期拒絕；首次讀到 result=in_progress、勝方 null。如果應認輸則按離房釋席；拒絕時原席仍保留。
- **必須不變**：G、先手、棋步 [(1,1)]，仍可讀的原席 lastSeenAt 仍等於送出前記錄。
- **預期 Red**：命令拒絕或成功後，首次讀到的結果與指定結果不同，或原席被續期。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-19 leave 原席 A 於 T+30 的 timeout（過期拒絕）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止原操作回到呼叫端時仍未保存本情境應有的結果。
- **前置條件**：Fixture「Store 已下一手」；只啟動 Store。已有第一手，T+29 由 B 同步。 送出前唯讀保存最後在線及 in_progress。
- **輸入**：`leave(R,A 的 tokenHash,o(40),o(40) 的 requestHash,Clock=T+30)`。
- **觀測通道**：收據或拒絕，以及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：操作結果為過期拒絕；首次讀到 result=timeout、勝方 B。如果應認輸則按離房釋席；拒絕時原席仍保留。
- **必須不變**：G、先手、棋步 [(1,1)]，仍可讀的原席 lastSeenAt 仍等於送出前記錄。
- **預期 Red**：命令拒絕或成功後，首次讀到的結果與指定結果不同，或原席被續期。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-20 leave 原席 B 於 T+30 的 timeout（離房可成功，原裁定維持）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止原操作回到呼叫端時仍未保存本情境應有的結果。
- **前置條件**：Fixture「Store 已下一手」；只啟動 Store。已有第一手，T+29 由 B 同步。 送出前唯讀保存最後在線及 in_progress。
- **輸入**：`leave(R,B 的 tokenHash,o(40),o(40) 的 requestHash,Clock=T+30)`。
- **觀測通道**：收據或拒絕，以及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：操作結果為離房可成功，原裁定維持；首次讀到 result=timeout、勝方 B。如果應認輸則按離房釋席；拒絕時原席仍保留。
- **必須不變**：G、先手、棋步 [(1,1)]，仍可讀的原席 lastSeenAt 仍等於送出前記錄。
- **預期 Red**：命令拒絕或成功後，首次讀到的結果與指定結果不同，或原席被續期。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-21 leave 原席 B 於 T+30 的 resignation（成功，仍具資格的暫停房認輸）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止原操作回到呼叫端時仍未保存本情境應有的結果。
- **前置條件**：Fixture「Store 已下一手」；只啟動 Store。已有第一手，T+10 由 B 同步。 送出前唯讀保存最後在線及 in_progress。
- **輸入**：`leave(R,B 的 tokenHash,o(40),o(40) 的 requestHash,Clock=T+30)`。
- **觀測通道**：收據或拒絕，以及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：操作結果為成功，仍具資格的暫停房認輸；首次讀到 result=resignation、勝方 A。如果應認輸則按離房釋席；拒絕時原席仍保留。
- **必須不變**：G、先手、棋步 [(1,1)]，仍可讀的原席 lastSeenAt 仍等於送出前記錄。
- **預期 Red**：命令拒絕或成功後，首次讀到的結果與指定結果不同，或原席被續期。
- **需求依據**：FR-008、FR-010、US2-1

#### DB-22 leave 原席 B 於 T+29.999999 的 resignation（成功，暫停房認輸）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止原操作回到呼叫端時仍未保存本情境應有的結果。
- **前置條件**：Fixture「Store 已下一手」；只啟動 Store。已有第一手，T+10 由 B 同步。 送出前唯讀保存最後在線及 in_progress。
- **輸入**：`leave(R,B 的 tokenHash,o(40),o(40) 的 requestHash,Clock=T+29.999999)`。
- **觀測通道**：收據或拒絕，以及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：操作結果為成功，暫停房認輸；首次讀到 result=resignation、勝方 A。如果應認輸則按離房釋席；拒絕時原席仍保留。
- **必須不變**：G、先手、棋步 [(1,1)]，仍可讀的原席 lastSeenAt 仍等於送出前記錄。
- **預期 Red**：命令拒絕或成功後，首次讀到的結果與指定結果不同，或原席被續期。
- **需求依據**：FR-008、FR-010、US2-1

#### DB-23 leave 原席 B 於 T+30 的 void（逾期拒絕）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止原操作回到呼叫端時仍未保存本情境應有的結果。
- **前置條件**：Fixture「Store 已下一手」；只啟動 Store。已有第一手，兩席 T0 後均未同步。 送出前唯讀保存最後在線及 in_progress。
- **輸入**：`leave(R,B 的 tokenHash,o(40),o(40) 的 requestHash,Clock=T+30)`。
- **觀測通道**：收據或拒絕，以及 操作返回後先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；無同步、評估或其他寫入介入。
- **預期輸出**：操作結果為逾期拒絕；首次讀到 result=void、勝方 null。如果應認輸則按離房釋席；拒絕時原席仍保留。
- **必須不變**：G、先手、棋步 [(1,1)]，仍可讀的原席 lastSeenAt 仍等於送出前記錄。
- **預期 Red**：命令拒絕或成功後，首次讀到的結果與指定結果不同，或原席被續期。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-20 五秒暫停拒絕仍在線的當前玩家

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步的可見狀態與指定時限及身分不一致。
- **前置條件**：Fixture「HTTP 已下一手」，T+4 由 B 同步；A 停止同步。
- **輸入**：T+5 由 B 同步後送 M(B,40,2,2)。
- **觀測通道**：HTTP 回應及各操作後立即 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`
- **預期輸出**：同步 200，status=paused；落子 409 GAME_PAUSED。
- **必須不變**：保存 [(1,1)]，結果 in_progress。
- **預期 Red**：仍接受第二手。
- **需求依據**：FR-009、FR-005、US2-2

#### BE-21 原位重啟恢復

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步的可見狀態與指定時限及身分不一致。
- **前置條件**：Fixture「HTTP 已下一手」，T+10 由 B 同步，保留該回應和兩位原 Bearer。
- **輸入**：保留 MySQL、重啟 HTTP；T+12 由 B 同步再由 A 同步。
- **觀測通道**：HTTP 回應及各操作後立即 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`
- **預期輸出**：B 第一次回 paused；A 回 playing、youMemberId=A；兩次原座位及已確認棋步可讀回。
- **必須不變**：R、G、兩位 ID、棋盤、手數 1、輪到 B、結果 in_progress。
- **預期 Red**：恢復時得到新的會員 ID 或空盤。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-22 有房碼也不能接管

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步的可見狀態與指定時限及身分不一致。
- **前置條件**：Fixture「HTTP 已下一手」
- **輸入**：C 用 K、小美、o(55) 加入，再以自己的 Bearer 同步 R。
- **觀測通道**：HTTP 回應及各操作後立即 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`
- **預期輸出**：加入遭拒；同步 403 ROOM_FORBIDDEN，回應不含棋盤或成員狀態。
- **必須不變**：原席與棋步。
- **預期 Red**：C 同步回 200 且得到原座位資料。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-23 到期本人只能讀等待及終局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步的可見狀態與指定時限及身分不一致。
- **前置條件**：Fixture「HTTP 已下一手」，T+10 B 同步。
- **輸入**：T+30 A 同步，先唯讀；T+31 B 同步，先唯讀；T+32 A 再同步。
- **觀測通道**：HTTP 回應及各操作後立即 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`
- **預期輸出**：第一次 200、paused、canAct=false；B 看到 timeout 且勝方 B；A 重返仍讀到同一 timeout，canAct=false。
- **必須不變**：A lastSeenAt=T0、既有盤面與手數。
- **預期 Red**：A 首次返回後 lastSeenAt 被推後，或後續裁定被覆蓋。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-24 HTTP play 由 A 觸發 timeout

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止命令端點漏掉應有的裁定或回錯拒絕。
- **前置條件**：Fixture「HTTP 空棋局」；T+29 B 同步；空局且 A 當前手。排程介入及其他請求歸因依環境「時間」及風險。
- **輸入**：T+30 送 M(A,41,1,2)。
- **觀測通道**：HTTP 回應；回應完成立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`，期間不主動同步、重送或評估。
- **預期輸出**：403 RECONNECT_EXPIRED；首次持久結果為 timeout、勝方 B。
- **必須不變**：先手和已確認棋步；還可讀的原席在線時間維持命令前的值。
- **預期 Red**：回應有預期的拒絕碼，首次持久結果卻仍是 in_progress（若應終局）；或已有棋步被改寫。
- **需求依據**：FR-010、US2-4

#### BE-25 HTTP play 由 B 觸發 timeout

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止命令端點漏掉應有的裁定或回錯拒絕。
- **前置條件**：Fixture「HTTP 已下一手」；T+29 B 同步；已有第一手且 B 當前手。排程介入及其他請求歸因依環境「時間」及風險。
- **輸入**：T+30 送 M(B,41,2,2)。
- **觀測通道**：HTTP 回應；回應完成立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`，期間不主動同步、重送或評估。
- **預期輸出**：409 GAME_FINISHED；首次持久結果為 timeout、勝方 B。
- **必須不變**：先手和已確認棋步；還可讀的原席在線時間維持命令前的值。
- **預期 Red**：回應有預期的拒絕碼，首次持久結果卻仍是 in_progress（若應終局）；或已有棋步被改寫。
- **需求依據**：FR-010、US2-4

#### BE-26 HTTP play 由 A 觸發 in_progress

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止命令端點漏掉應有的裁定或回錯拒絕。
- **前置條件**：Fixture「HTTP 空棋局」；T+10 B 同步；空局且 A 當前手。排程介入及其他請求歸因依環境「時間」及風險。
- **輸入**：T+30 送 M(A,41,1,2)。
- **觀測通道**：HTTP 回應；回應完成立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`，期間不主動同步、重送或評估。
- **預期輸出**：403 RECONNECT_EXPIRED；首次持久結果為 in_progress、勝方 null。
- **必須不變**：先手和已確認棋步；還可讀的原席在線時間維持命令前的值。
- **預期 Red**：回應有預期的拒絕碼，首次持久結果卻仍是 in_progress（若應終局）；或已有棋步被改寫。
- **需求依據**：FR-010、US2-4

#### BE-27 HTTP play 由 B 觸發 in_progress

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止命令端點漏掉應有的裁定或回錯拒絕。
- **前置條件**：Fixture「HTTP 已下一手」；T+10 B 同步；已有第一手且 B 當前手。排程介入及其他請求歸因依環境「時間」及風險。
- **輸入**：T+30 送 M(B,41,2,2)。
- **觀測通道**：HTTP 回應；回應完成立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`，期間不主動同步、重送或評估。
- **預期輸出**：409 GAME_PAUSED；首次持久結果為 in_progress、勝方 null。
- **必須不變**：先手和已確認棋步；還可讀的原席在線時間維持命令前的值。
- **預期 Red**：回應有預期的拒絕碼，首次持久結果卻仍是 in_progress（若應終局）；或已有棋步被改寫。
- **需求依據**：FR-010、US2-4

#### BE-28 HTTP play 由 B 觸發 void

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止命令端點漏掉應有的裁定或回錯拒絕。
- **前置條件**：Fixture「HTTP 已下一手」；兩席最後在線 T0；已有第一手且 B 當前手。排程介入及其他請求歸因依環境「時間」及風險。
- **輸入**：T+30 送 M(B,41,2,2)。
- **觀測通道**：HTTP 回應；回應完成立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`，期間不主動同步、重送或評估。
- **預期輸出**：403 RECONNECT_EXPIRED；首次持久結果為 void、勝方 null。
- **必須不變**：先手和已確認棋步；還可讀的原席在線時間維持命令前的值。
- **預期 Red**：回應有預期的拒絕碼，首次持久結果卻仍是 in_progress（若應終局）；或已有棋步被改寫。
- **需求依據**：FR-010、US2-4

#### BE-29 HTTP leave 由 A 觸發 in_progress

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止命令端點漏掉應有的裁定或回錯拒絕。
- **前置條件**：Fixture「HTTP 已下一手」；T+10 B 同步；已有第一手。排程介入及其他請求歸因依環境「時間」及風險。
- **輸入**：T+30 送 A 的原 Bearer 送 `{operationId:o(41)}`。
- **觀測通道**：HTTP 回應；回應完成立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`，期間不主動同步、重送或評估。
- **預期輸出**：403 RECONNECT_EXPIRED；首次持久結果為 in_progress、勝方 null。
- **必須不變**：先手和已確認棋步；還可讀的原席在線時間維持命令前的值。
- **預期 Red**：回應有預期的拒絕碼，首次持久結果卻仍是 in_progress（若應終局）；或已有棋步被改寫。
- **需求依據**：FR-010、US2-4

#### BE-30 HTTP leave 由 A 觸發 timeout

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止命令端點漏掉應有的裁定或回錯拒絕。
- **前置條件**：Fixture「HTTP 已下一手」；T+29 B 同步；已有第一手。排程介入及其他請求歸因依環境「時間」及風險。
- **輸入**：T+30 送 A 的原 Bearer 送 `{operationId:o(41)}`。
- **觀測通道**：HTTP 回應；回應完成立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`，期間不主動同步、重送或評估。
- **預期輸出**：403 RECONNECT_EXPIRED；首次持久結果為 timeout、勝方 B。
- **必須不變**：先手和已確認棋步；還可讀的原席在線時間維持命令前的值。
- **預期 Red**：回應有預期的拒絕碼，首次持久結果卻仍是 in_progress（若應終局）；或已有棋步被改寫。
- **需求依據**：FR-010、US2-4

#### BE-31 HTTP leave 由 B 觸發 timeout

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止命令端點漏掉應有的裁定或回錯拒絕。
- **前置條件**：Fixture「HTTP 已下一手」；T+29 B 同步；已有第一手。排程介入及其他請求歸因依環境「時間」及風險。
- **輸入**：T+30 送 B 的原 Bearer 送 `{operationId:o(41)}`。
- **觀測通道**：HTTP 回應；回應完成立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`，期間不主動同步、重送或評估。
- **預期輸出**：200；首次持久結果為 timeout、勝方 B。
- **必須不變**：先手和已確認棋步；還可讀的原席在線時間維持命令前的值。
- **預期 Red**：回應有預期的拒絕碼，首次持久結果卻仍是 in_progress（若應終局）；或已有棋步被改寫。
- **需求依據**：FR-010、US2-4

#### BE-32 HTTP leave 由 B 觸發 resignation

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止命令端點漏掉應有的裁定或回錯拒絕。
- **前置條件**：Fixture「HTTP 已下一手」；T+10 B 同步；已有第一手。排程介入及其他請求歸因依環境「時間」及風險。
- **輸入**：T+30 送 B 的原 Bearer 送 `{operationId:o(41)}`。
- **觀測通道**：HTTP 回應；回應完成立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`，期間不主動同步、重送或評估。
- **預期輸出**：200；首次持久結果為 resignation、勝方 A。
- **必須不變**：先手和已確認棋步；還可讀的原席在線時間維持命令前的值。
- **預期 Red**：回應有預期的拒絕碼，首次持久結果卻仍是 in_progress（若應終局）；或已有棋步被改寫。
- **需求依據**：FR-008、FR-010、US2-1

#### BE-33 HTTP leave 由 B 觸發 void

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止命令端點漏掉應有的裁定或回錯拒絕。
- **前置條件**：Fixture「HTTP 已下一手」；兩席最後在線 T0；已有第一手。排程介入及其他請求歸因依環境「時間」及風險。
- **輸入**：T+30 送 B 的原 Bearer 送 `{operationId:o(41)}`。
- **觀測通道**：HTTP 回應；回應完成立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`，期間不主動同步、重送或評估。
- **預期輸出**：403 RECONNECT_EXPIRED；首次持久結果為 void、勝方 null。
- **必須不變**：先手和已確認棋步；還可讀的原席在線時間維持命令前的值。
- **預期 Red**：回應有預期的拒絕碼，首次持久結果卻仍是 in_progress（若應終局）；或已有棋步被改寫。
- **需求依據**：FR-010、US2-4

#### BE-34 主動認輸的重送保留原裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離房重送覆寫認輸結果。
- **前置條件**：Fixture「HTTP 已下一手」；T+1 雙席在線。
- **輸入**：A 送 `{operationId:o(41)}` 並讀取保存結果，再以相同請求重送一次。
- **觀測通道**：兩份回應及每次操作後的 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：第一次即保存 resignation、勝方 B；兩份都是 200，收據相同、room=null。
- **必須不變**：原 G、棋步、先手。
- **預期 Red**：第二次因原席已離開拿不到收據，或存檔改成不同終局。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-35 先確認的連四保持到離房後

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止後續離房把連四改為認輸。
- **前置條件**：Fixture「HTTP 空棋局」；以 [1,2,1,2,1,2,1] 取得已提交的 A 勝，先唯讀確認。
- **輸入**：T+1 A 送 `{operationId:o(41)}`。
- **觀測通道**：離房回應與首次 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：200，保存仍為 connect_four、勝方 A。
- **必須不變**：七手盤、G、先手與裁定。
- **預期 Red**：離房後結果改成 resignation，勝方變 B。
- **需求依據**：FR-006、FR-008、FR-016

#### FE-06 隔離原分頁後重連及逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／雙頁斷線與恢復
- **意圖**：防止權限或時鐘狀態讓原分頁接不回對局。
- **前置條件**：Fixture「雙頁一手」；每條分支另開相同一手局，使用環境「時間」。
- **輸入**：
  1. 隔離小明分頁連線，小華 T+5 完成同步。
  2. 返回分支：小華於 T+25 完成同步，小明於 T+29 恢復連線並重整原頁。
  3. 逾時分支：新的一手局隔離小明；小華在 T+29 與 T+30 依序同步，小明到 T+31 才恢復原頁。
  4. 作廢分支：新的一手局隔離雙頁；T+30 恢復小華頁面，完成第一次同步。
- **觀測通道**：雙頁棋盤、回合、座位、提示與欄按鈕。
- **預期輸出**：
  1. 小華看見「等待重連」，原盤 1 手、所有欄停用。
  2. 同一房間、原座位、手數 1、紅棋欄 1 底列，輪到小華且恢復落子。
  3. 兩頁裁定小華因對手逾時而勝，鎖盤；小明重整未恢復行棋。
  4. 顯示「對局作廢。雙方重連均已逾時」，鎖盤。
- **必須不變**：各新局首手紅棋、原房碼與手數。
- **預期 Red**：原位重整後手數變 0，或逾時分支仍開放落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-07 確認離房後對手見認輸

- **類型**：TDD Slice
- **介面／seam**：F3／離開確認
- **意圖**：防止主動認輸後對手仍可落子。
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華頁面結果文字、盤面與欄按鈕
- **預期輸出**：顯示「小華獲勝。小明已認輸」，全部欄停用。
- **必須不變**：原盤 1 手。
- **預期 Red**：對手仍可在第 2 欄提交。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005
- **Independent Test**：由 FE-08 驗證。

#### BE-36 合法訊息保存為可排序純文字

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止已確認的訊息在重新讀取時遺失。
- **前置條件**：Fixture「HTTP 已下一手」
- **輸入**：A 送 `{operationId:o(60),messageText:"你好"}`；B 送 `{operationId:o(61),messageText:"<b>將軍</b>"}`；同資料庫重啟服務再由 A、B GET。
- **觀測通道**：POST 收據；重啟前後各席 GET；`OnlineRoomStore.savedGame(R)`
- **預期輸出**：200，訊息第一筆小明「你好」，第二筆小華「<b>將軍</b>」，序號依序為 1、2，兩席原順序一致。
- **必須不變**：原 G、先手、原棋步與結果。
- **預期 Red**：收據正確但重啟後訊息不見、順序反轉或原文被改。
- **需求依據**：FR-012、FR-014、FR-015、SC-004、US3-1、US3-3

#### BE-37 房外訪客不能讀

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天室在指定權限或字數門檻做錯准入判定。
- **前置條件**：Fixture「房內一則訊息」
- **輸入**：C 以原分頁 Bearer 發出 GET，無 body。
- **觀測通道**：回應、A 的唯讀 GET /api/online/rooms/{roomId}/messages 及 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含房內訊息；仍只有原訊息一筆。
- **必須不變**：原第一筆的序號、文字與發訊者；原棋步及結果。
- **預期 Red**：回應與指定門檻不同，或拒絕後合法席已讀到新訊息。
- **需求依據**：FR-013、US3-2、SC-005

#### BE-38 房外訪客不能寫

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天室在指定權限或字數門檻做錯准入判定。
- **前置條件**：Fixture「房內一則訊息」
- **輸入**：C 以原分頁 Bearer 發出 POST，`{operationId:o(62),messageText:"偷看"}`。
- **觀測通道**：回應、A 的唯讀 GET /api/online/rooms/{roomId}/messages 及 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含房內訊息；仍只有原訊息一筆。
- **必須不變**：原第一筆的序號、文字與發訊者；原棋步及結果。
- **預期 Red**：回應與指定門檻不同，或拒絕後合法席已讀到新訊息。
- **需求依據**：FR-013、US3-2

#### BE-39 純空白拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天室在指定權限或字數門檻做錯准入判定。
- **前置條件**：Fixture「房內一則訊息」
- **輸入**：A 以原分頁 Bearer 發出 POST，`{operationId:o(62),messageText:"  "}`。
- **觀測通道**：回應、A 的唯讀 GET /api/online/rooms/{roomId}/messages 及 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：400 MESSAGE_BLANK，回應不含房內訊息；仍只有原訊息一筆。
- **必須不變**：原第一筆的序號、文字與發訊者；原棋步及結果。
- **預期 Red**：回應與指定門檻不同，或拒絕後合法席已讀到新訊息。
- **需求依據**：FR-013、US3-2

#### BE-40 101 個 Unicode 碼位拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天室在指定權限或字數門檻做錯准入判定。
- **前置條件**：Fixture「房內一則訊息」
- **輸入**：A 以原分頁 Bearer 發出 POST，`operationId:o(62)` 與由 101 個「😀」 組成的 messageText。
- **觀測通道**：回應、A 的唯讀 GET /api/online/rooms/{roomId}/messages 及 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：400 MESSAGE_TOO_LONG，回應不含房內訊息；仍只有原訊息一筆。
- **必須不變**：原第一筆的序號、文字與發訊者；原棋步及結果。
- **預期 Red**：回應與指定門檻不同，或拒絕後合法席已讀到新訊息。
- **需求依據**：FR-013、US3-2

#### BE-41 100 個 Unicode 碼位接受

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天室在指定權限或字數門檻做錯准入判定。
- **前置條件**：Fixture「房內一則訊息」
- **輸入**：A 以原分頁 Bearer 發出 POST，`operationId:o(62)` 與由 100 個「😀」 組成的 messageText。
- **觀測通道**：回應、A 的唯讀 GET /api/online/rooms/{roomId}/messages 及 `OnlineRoomStore.savedGame(R)`
- **預期輸出**：200，序號 2 原樣保存 100 個碼位。
- **必須不變**：原第一筆的序號、文字與發訊者；原棋步及結果。
- **預期 Red**：回應與指定門檻不同，或拒絕後合法席已讀到新訊息。
- **需求依據**：FR-013、US3-2

#### BE-42 送訊重送只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送相同操作造成訊息重複。
- **前置條件**：Fixture「房內一則訊息」
- **輸入**：B 同時送兩份 `{operationId:o(61),messageText:"收到"}`。
- **觀測通道**：兩份回應與 A 的 GET /api/online/rooms/{roomId}/messages
- **預期輸出**：兩份 200 原收據相同，序號 2；訊息恰好依序為「你好」「收到」。
- **必須不變**：第一筆小明訊息及序號 1。
- **預期 Red**：列出第 3 筆相同的「收到」。
- **需求依據**：FR-012、FR-016

#### BE-43 A 於 T+29.999999 發訊（B 於 T+29 同步）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、D2、D3／公開首次唯讀
- **意圖**：防止發訊在時限界線漏保存裁定或被當成重新報到。
- **前置條件**：Fixture「房內一則訊息」；B 於 T+29 同步；送出前先確認已保存棋局及最後在線。排程介入依環境「時間」及風險。
- **輸入**：T+29.999999 以 A 原 Bearer 送 `{operationId:o(65),messageText:"我在"}`。
- **觀測通道**：HTTP 回應後立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；再由仍有會籍的原席唯讀 GET 訊息，期間無同步、重送或主動評估。
- **預期輸出**：200；首次保存 result=in_progress、勝方 null。訊息恰好多一筆，收據序號 2。
- **必須不變**：各席最後在線原值、棋步 [(1,1)]、第一筆訊息。
- **預期 Red**：訊息被拒且結果仍未按時提交，或送訊後 lastSeenAt 變成送出時間。
- **需求依據**：FR-010、FR-012

#### BE-44 A 於 T+30 發訊（B 於 T+29 同步）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、D2、D3／公開首次唯讀
- **意圖**：防止發訊在時限界線漏保存裁定或被當成重新報到。
- **前置條件**：Fixture「房內一則訊息」；B 於 T+29 同步；送出前先確認已保存棋局及最後在線。排程介入依環境「時間」及風險。
- **輸入**：T+30 以 A 原 Bearer 送 `{operationId:o(65),messageText:"我在"}`。
- **觀測通道**：HTTP 回應後立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；再由仍有會籍的原席唯讀 GET 訊息，期間無同步、重送或主動評估。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存 result=timeout、勝方 B。拒絕回應不含訊息，仍只有第一筆。
- **必須不變**：各席最後在線原值、棋步 [(1,1)]、第一筆訊息。
- **預期 Red**：訊息被拒且結果仍未按時提交，或送訊後 lastSeenAt 變成送出時間。
- **需求依據**：FR-010、FR-013

#### BE-45 B 於 T+30 發訊（B 於 T+29 同步）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、D2、D3／公開首次唯讀
- **意圖**：防止發訊在時限界線漏保存裁定或被當成重新報到。
- **前置條件**：Fixture「房內一則訊息」；B 於 T+29 同步；送出前先確認已保存棋局及最後在線。排程介入依環境「時間」及風險。
- **輸入**：T+30 以 B 原 Bearer 送 `{operationId:o(65),messageText:"我在"}`。
- **觀測通道**：HTTP 回應後立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；再由仍有會籍的原席唯讀 GET 訊息，期間無同步、重送或主動評估。
- **預期輸出**：200；首次保存 result=timeout、勝方 B。訊息恰好多一筆，收據序號 2。
- **必須不變**：各席最後在線原值、棋步 [(1,1)]、第一筆訊息。
- **預期 Red**：訊息被拒且結果仍未按時提交，或送訊後 lastSeenAt 變成送出時間。
- **需求依據**：FR-010、FR-012

#### BE-46 B 於 T+30 發訊（B 於 T+10 同步）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、D2、D3／公開首次唯讀
- **意圖**：防止發訊在時限界線漏保存裁定或被當成重新報到。
- **前置條件**：Fixture「房內一則訊息」；B 於 T+10 同步；送出前先確認已保存棋局及最後在線。排程介入依環境「時間」及風險。
- **輸入**：T+30 以 B 原 Bearer 送 `{operationId:o(65),messageText:"我在"}`。
- **觀測通道**：HTTP 回應後立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；再由仍有會籍的原席唯讀 GET 訊息，期間無同步、重送或主動評估。
- **預期輸出**：200；首次保存 result=in_progress、勝方 null。訊息恰好多一筆，收據序號 2。
- **必須不變**：各席最後在線原值、棋步 [(1,1)]、第一筆訊息。
- **預期 Red**：訊息被拒且結果仍未按時提交，或送訊後 lastSeenAt 變成送出時間。
- **需求依據**：FR-010、FR-012

#### BE-47 A 於 T+30 發訊（B 於 T+10 同步）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、D2、D3／公開首次唯讀
- **意圖**：防止發訊在時限界線漏保存裁定或被當成重新報到。
- **前置條件**：Fixture「房內一則訊息」；B 於 T+10 同步；送出前先確認已保存棋局及最後在線。排程介入依環境「時間」及風險。
- **輸入**：T+30 以 A 原 Bearer 送 `{operationId:o(65),messageText:"我在"}`。
- **觀測通道**：HTTP 回應後立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；再由仍有會籍的原席唯讀 GET 訊息，期間無同步、重送或主動評估。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存 result=in_progress、勝方 null。拒絕回應不含訊息，仍只有第一筆。
- **必須不變**：各席最後在線原值、棋步 [(1,1)]、第一筆訊息。
- **預期 Red**：訊息被拒且結果仍未按時提交，或送訊後 lastSeenAt 變成送出時間。
- **需求依據**：FR-010、FR-013

#### BE-48 B 於 T+30 發訊（兩席最後在線 T0）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、D2、D3／公開首次唯讀
- **意圖**：防止發訊在時限界線漏保存裁定或被當成重新報到。
- **前置條件**：Fixture「房內一則訊息」；兩席最後在線 T0；送出前先確認已保存棋局及最後在線。排程介入依環境「時間」及風險。
- **輸入**：T+30 以 B 原 Bearer 送 `{operationId:o(65),messageText:"我在"}`。
- **觀測通道**：HTTP 回應後立即先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；再由仍有會籍的原席唯讀 GET 訊息，期間無同步、重送或主動評估。
- **預期輸出**：403 RECONNECT_EXPIRED；首次保存 result=void、勝方 null。拒絕回應不含訊息，仍只有第一筆。
- **必須不變**：各席最後在線原值、棋步 [(1,1)]、第一筆訊息。
- **預期 Red**：訊息被拒且結果仍未按時提交，或送訊後 lastSeenAt 變成送出時間。
- **需求依據**：FR-010、FR-013

#### FE-08 兩位玩家與訪客驗證聊天室

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／交換訊息與重整
- **意圖**：防止登入原分頁後看見錯序或外洩訊息。
- **前置條件**：Fixture「雙頁一手」；另開房外小美頁面。
- **輸入**：
  1. 小明在聊天輸入「你好」，傳送。
  2. 小華輸入「<b>將軍</b>」，傳送。
  3. 小華以原分頁重整並等待恢復。
  4. 小美持有同一房碼，在房外頁面嘗試讀寫 R 的聊天室。
- **觀測通道**：兩頁聊天清單、暱稱、棋盤與回合，房外頁面及房外 GET／POST 回應。
- **預期輸出**：
  1. 兩個房內頁面都見小明的「你好」。
  2. 兩個房內頁面順序均為小明「你好」、小華「<b>將軍</b>」，標記以原文字呈現。
  3. 小華仍是原座位，兩則訊息內容、暱稱與次序不變。
  4. 房外可讀訊息為 0；以小美 Bearer GET／POST 各回 403 ROOM_FORBIDDEN，房內清單維持原兩筆。
- **必須不變**：房間、兩席、首手紅棋、手數 1、輪到小華。
- **預期 Red**：房外讀到訊息，或重整後原文／順序變動。
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-09 無效訊息保留草稿與原清單

- **類型**：TDD Slice
- **介面／seam**：F4／聊天欄位驗證
- **意圖**：防止驗證失敗時清空玩家草稿。
- **前置條件**：Fixture「雙頁一手」；小明傳送「你好」。
- **輸入**：小華分別輸入兩個空格、101 個「好」並傳送。
- **觀測通道**：小華聊天提示、輸入欄及雙頁訊息
- **預期輸出**：依序顯示「請輸入訊息」、「訊息最多 100 字」，輸入欄仍是當次草稿。
- **必須不變**：原清單恰好一筆小明「你好」；棋盤與手數。
- **預期 Red**：提示正確但草稿被清除。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機兩個前景頁面，對方在成功確認後 2 秒內看到棋步及新回合 | Acceptance Journey 的逐次上限斷言 | FE-01 | 單次有明確上限，無統計門檻。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、DB-02、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03、BE-04、BE-18、FE-05 |
| FR-003 | US1 | DB-02、BE-05、FE-01 |
| FR-004 | US1 | BE-06、BE-19、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-06、BE-07、BE-08、BE-09、BE-10、BE-11、FE-01、BE-20 |
| FR-006 | US1、US2 | BE-14、BE-15、BE-16、FE-01、BE-35 |
| FR-007 | US1 | BE-17、BE-18 |
| FR-008 | US2 | DB-21、DB-22、BE-32、BE-34、BE-35、FE-07 |
| FR-009 | US2 | DB-04、DB-05、BE-20、FE-06 |
| FR-010 | US2、US3 | DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、DB-23、BE-21、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、FE-06、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48 |
| FR-011 | US2、US3 | DB-06、BE-21、BE-22、FE-06、FE-08 |
| FR-012 | US3 | BE-36、BE-42、BE-43、BE-45、BE-46、FE-08 |
| FR-013 | US3 | BE-37、BE-38、BE-39、BE-40、BE-41、BE-44、BE-47、BE-48、FE-08、FE-09 |
| FR-014 | US3 | BE-36、FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-06、BE-14、BE-15、BE-16、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-23、BE-21、BE-23、BE-34、FE-06、BE-36、FE-08 |
| FR-016 | US1、US2、US3 | BE-04、BE-05、BE-12、BE-13、BE-22、BE-34、BE-35、BE-42 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-13 |
| SC-004 | US2、US3 | FE-06、BE-36、FE-08 |
| SC-005 | US3 | BE-37、FE-08 |

- NFR-001、SC-001、SC-002、FR-017、FR-018 由前端證明使用者旅程、時延、原模式與視覺，後端不產生畫面。
- SC-003 與 FR-016 的收據、併發和終局唯一性由後端驗證，畫面不具獨立交易觀測。FR-005、FR-010、FR-013 的錯誤碼與持久副作用由後端取證；畫面驗代表流程及提示。

## 風險與未涵蓋

- **HTTP 歸因**：研究只確認業務時鐘注入與排程宣告，沒有確認能停用定時工作、封住同房其他寫入，或觀察每個交易的寫入者與回應先後。時鐘在門檻固定時，排程仍可用同一時刻代寫。HTTP cases 以原授權、錯誤碼、回應及首次讀取作整合保護；要驗證回應前由原請求保存，須能封住排程，並獨立確認回應之時交易已完成。隔離 Store 案驗證落子、離房、同步、評估的提交與原角色，無法證明 HTTP 接線或正式排程頻率。
- **聊天裁定及暫停保存**：聊天室沒有證據支持另一個可隔離且保留授權、訊息交易的公開寫入入口；聊天 HTTP 在到期、對手仍在線／等待／兩席到期的情境，仍保留拒絕、序號、首讀結果及在線值，但排程未可控前無法判定是哪個寫入者先提交。錯誤反例是 POST 照常拒絕、排程先行補判，回應與末態皆看似正確；Store play／leave 的首次 savedGame 分別會在逾時勝及作廢案讀出漏寫。等待分支則以首次 members 的原期限攔截誤續期，無法由棋局仍 in_progress 推定 paused 已保存。Store 的唯讀僅可確認未終局、不續期及棋步，未能獨立讀回房間的已提交暫停狀態。同步能看到暫停，也能首次產生暫停。
- **交錯重現**：同時送出證明唯一生效；不據此認定誰先取得房鎖。逾時、認輸、連四的指定先後以完成前一操作並且立刻唯讀確認作證據。交易中途故障、排程與命令實際重疊的提交／回滾順序，缺少公開的中斷點及寫入歸因訊號；保留重送、真資料庫首讀及背景評估的可觀測斷言。
- **終局後訊息與復原**：D4 依 HTTP 訊息與重啟後唯讀取證；參考資料無直接訊息 Store 可用。服務接線、依賴與容器尚未執行驗證。
- **既有玩法與範圍**：人機只驗入口、能應手與繼續遊玩，既有 AI 強度及原始策略細節未提供。2 秒門檻只適用本機前景雙頁。產品抽籤驗兩種輸出路徑，規格未定抽樣分布門檻。
