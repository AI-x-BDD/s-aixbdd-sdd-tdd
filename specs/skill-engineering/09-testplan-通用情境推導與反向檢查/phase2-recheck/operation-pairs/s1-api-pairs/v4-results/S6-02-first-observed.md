# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：spec.md、plan.md、research.md §1–4、techstack.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。沒有規劃獨立通知端點。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單均由 spec.md 排除。
  - 沒有 FR、NFR 或 SC 整條排除；未能獨立觀測的效果見「風險與未涵蓋」。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立對局、座位及第一手 |
| 2 | US2 離線後在期限內續局 | US1 | 使用已驗證原席與棋步建立可續局房 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 沿用房間、棋步與同頁返回及服務重啟 |

- US1 的雙頁同步時間可直接斷言，在七手旅程量測。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1、O5 與 §4 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3.3 O2、§4–5 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4–5 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml 建房、加入、準備 | US1 | 後端與 MySQL |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml 提交落子與 GameSnapshot | US1 | 後端與 MySQL |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml 同步、離開與 RoomSnapshot | US1、US2 | 後端與 MySQL |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml 房內訊息與 MessageList | US3 | 後端與 MySQL |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml 房間、席位、操作收據 | US1、US2、US3 | 後端與 MySQL |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml 棋局與落子 | US1、US2 | 後端與 MySQL |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml 最後在線與期限 | US2 | 後端與 MySQL |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml 訊息與排序 | US3 | 後端與 MySQL |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與 MySQL | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium 雙頁整合；Node test runner 前端狀態 | `npm --prefix connect-four/frontend run test:e2e`；`npm --prefix connect-four/frontend test` |

測試命令與分層沿用 research.md §4。隔離根的 reference 是能力證據，應用入口須隨案例開發。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| 公開 seam（均待相應案例建成後可執行） | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、joinRoom、members（DB-01、DB-02）；createGame、play、savedGame、moves（DB-03） | D1、D2 | 房間席位與棋步實際提交、重入 | Bearer 解析與 UI |
| OnlineRoomStore.assessRooms、sync、savedGame、members（DB-04～DB-07） | D2、D3 | 獨立交易的到期裁定、已逾期原身分不更新時間 | 排程自動接線及 HTTP 授權 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready`（BE-01～BE-07） | B1 | 憑證、房碼、準備、收據 | 兩頁顯示 |
| `POST /api/online/rooms/{roomId}/moves`（BE-10 起） | B2 | 輪次、拒絕、交易結果與重送 | 畫面同步 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave`（離房 BE-08；時間同步從 US2 起） | B3 | 原憑證續局、離開與認輸 | 同步和排程都能寫狀態，需要獨立唯讀才能歸因 |
| POST 與 GET `/api/online/rooms/{roomId}/messages`（US3 起） | B4、D4 | 認證、順序、去重與重啟持久化 | 純文字渲染 |
| 首頁「線上雙人」「同機雙人」「人機對戰」，等候房、棋盤及對局結果（FE-01 起） | F1、F2 | 操作、同步與鎖盤、配色、原模式 | 未進過 HTTP 的交易分支 |
| 離房與原頁重整（US2 Journey 起），聊天欄與清單（US3 Journey 起） | F3、F4 | 續局原席、結果、房外保護與標記呈現 | 寫入交易的歸因 |

### 受干擾情境的公開候選與首讀

| 受保護結果 | 候選、干擾與取證決定 |
| --- | --- |
| 最後席與重送加入、準備、落子 | 畫面經 HTTP 傳送，HTTP 與授權 Service.create／join／ready／play 為目標命令；Store.registerRoom／joinRoom／ready／play 可處理資料交易。Store.createRoom／addMember／createGame／addMove 只建資料或棋步，省略完整准入、準備、授權或收據。選 HTTP 檢驗原角色和收據，選 DB-01～DB-03 檢驗提交；回應與首次唯讀比對，後來重試不得補寫首輪應提交效果。 |
| 等候離開的準備清除、空房失效 | UI、HTTP leave、Service.leave、Store.leave 都屬離開的候選。join 可補位並掩蓋原準備清除漏寫；members 取證在加入前，另透過舊碼加入驗證是否關閉。createRoom 或 addMember 不能代表離開。 |
| 5 秒暫停、未到期返回、過期返回 | UI 重整與 HTTP sync 透過 Service.sync，Store.sync 帶原雜湊和 Clock；Domain.evaluate／checkIn／away／expired 可算判定，無提交保證。排程或其他席同步可以補做暫停與裁定，不能代表原席續期；選 Store.sync 獨立測試過期原席不續期及仍可返回者的裁定，HTTP 保留原身分與回應，members 首讀核對 lastSeenAt；公開唯讀結果不能核對同步首次保存 paused 的寫入者。 |
| 一席已過期而對手在線、對手仍離線、兩席均到期 | HTTP sync、Service.sync、Store.sync 可評估，排程經 Service.assessRooms／Store.assessRooms 評估；頁面重整只觸發 sync。排程於 DB-04、DB-07 用不啟動服務的 Store 呼叫，第一次 savedGame 證明評估交易提交；尚可返回席的角色及事件序列另由 DB-06 保留。OnlineRoom.evaluate／finish 僅代表規則或局內改變；B4 GET、members、moves、savedGame 只能取證。過期席先返回用 DB-05 核對不續期；不能用另一人返回的成功抵用。 |
| 先認輸、先逾時和先連四 | UI／HTTP leave、Service.leave、Store.leave 是認輸候選；Domain.resign／finish 可算終局但無交易。HTTP／Service／Store play 是合法連四候選；addMove 與 Domain.play 不能代表真實 HTTP 或收據。HTTP／Service／Store sync 與 assessRooms 會造成逾時；先凍結仍具資格時鐘驗證離開的第一次保存與結果，逾時已確認後用首讀核對返回不能改判，兩種終局前提分開。未證明真正同時競爭的提交順序。 |
| 訊息拒絕、重送與重啟 | POST 訊息是提交；GET 訊息唯讀而 sync 會改在線資訊。Store 摘錄未提供訊息的公開提交或獨立方法，採 GET 首讀並另外保留原頁純文字 Journey。初次讀取之前禁止重送、補種、另一人發訊息。 |
| 舊畫面、純文字及雙頁傳輸 | 只用 API 能提供輸入，不能觀測渲染；F2 先看到較新同房快照才交付較舊者，F4 檢查可見文字及訊息結構，保留真實 HTTP 接線。 |

可操作及唯讀證據見 research.md §3–4 和其中所列公開宣告與 SELECT 摘錄。該資料只證明邊界形狀與唯讀路徑，完整接線仍需執行測試。

## 測試資料與環境

### 環境

- **資料庫**：每案及每組參數使用全新 MySQL 8.4 容器或乾淨隔離資料庫，經 Flyway 遷移。跨重啟案例保留同一資料庫至案例結束。
- **獨立 Store**：只有測試明列的公開呼叫，使用獨立 JDBC 連線來源直接建立 OnlineRoomStore，不啟動 HTTP context、排程、瀏覽器或自動重試。research.md §3–4 已提供建構子、連線來源與唯讀查詢能力；正式順序仍待實作驗證。
- **HTTP**：隔離測試服務 8194，線上 HTTP 正常接線。跨重啟重用時鐘及資料庫；HTTP 環境可能有排程，故其觀測主張不含排程與同步各自的寫入歸因。
- **時間**：T 為 2026-12-14T00:00:00Z。用可控業務 Clock，依案例推進，其他時候凍結。首次讀取須先於能改寫結果的下一動作。雙頁 2 秒的延遲差使用獨立單調時間，非業務 Clock。
- **先手**：依案例固定小明先手，只有指定驗證的兩組資料另切換小華，座色取首次入房分配。用 research.md §4 的可控先手來源。
- **識別**：HTTP 的小明、小華、小美各以其獨立頁的合法原憑證作 Bearer；房間 id、房碼、game id、席位 id 取前項回應。Store 測資 R、G、H、Y、V 為固定且不同的 UUID，分別為 10000000-0000-4000-8000-000000000001 至 10000000-0000-4000-8000-000000000005，另給小華與小美的暱稱。hashH、hashY、hashV 分別為 32 位元組重複 01、02、03；digest(i) 是位元組值 i 循環至 32 位元組，在單案內相同操作重用原摘要。op(i) 為 `00000000-0000-4000-8000-` 加上十進位 i 左補零至 12 碼。
- **瀏覽器**：隔離測試前端 5194 與後端 8194；每案重新開互相隔離的 Chromium 前景頁，無額外網路延遲。斷線情境只隔離指定頁。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席 | 小明 H，K7M4PX | registerRoom(R,K7M4PX,H,小明,hashH,op(1),digest(1),T) | US1 DB-01 之後 |
| Store 雙席 | 小明 H、小華 Y，K7M4PX | Store 單席；joinRoom(K7M4PX,Y,小華,hashY,op(2),digest(2),T) | US1 DB-02 之後 |
| Store 一手 | 原雙席與 G，1 手 | Store 雙席；createGame(R,G,H,T)，play(R,hashH,op(4),digest(4),G,1,1,T) | US1 DB-03 之後 |
| HTTP 單席 | 小明與回傳房碼 | 小明用原憑證建房，op(10)、nickname 小明 | US1 BE-01 之後 |
| HTTP 雙席 | 小明、小華，等候且皆未準備 | HTTP 單席；小華以回傳 code、op(11)、nickname 小華加入 | US1 BE-02 之後 |
| HTTP 單準備 | 小明準備、小華未準備 | HTTP 雙席；小明送 op(12) 準備 | US1 BE-03 之後 |
| HTTP 空盤 | 小明先手、第 1 手待落 | HTTP 單準備；小華送 op(13) 準備 | US1 BE-04 之後 |
| HTTP 一手 | 小明第 1 欄底格，小華第 2 手待落 | HTTP 空盤；小明送 op(21)、turnNumber=1、columnNumber=1 | US1 BE-10 之後 |
| HTTP 滿欄 | 第 3 欄有 6 顆 | HTTP 空盤；兩人交替送第 3 欄共六手，op(100+手數) | US1 BE-10 之後 |
| HTTP 七手終局 | 小明 7 手直連四 | HTTP 空盤；依序送欄 1,2,1,2,1,2,1，op(100+手數) | US1 BE-17 之後 |
| 雙頁空盤 | 小明先手、兩頁同房 | 小明從線上入口填暱稱建房，小華用房碼加入，雙方依序按準備 | US1 FE-01 之後 |
| 雙頁一手 | 小明第 1 欄、小華回合 | 雙頁空盤；小明點第 1 欄並確認兩頁都有第 1 手 | US1 FE-01 之後 |
| HTTP 兩則 | 已開一手，兩則聊天 | HTTP 一手；小明用 op(601) 送第一則；確認後小華用 op(602) 送第二則 | US3 BE-32 之後 |

滿欄六顆同欄交替無直連四。各勝和資料依重力逐手檢查，滿盤資料為 42 手。第 7 手直連四在第 1 欄底部。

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

- 相同、等於和維持指前後值逐項相等；棋步、訊息與盤面依保存／呈現順序逐項比對。恰好指沒有額外項目。空盤指所有 42 格為空。
- 回應不含訊息時，結構和內容皆無房內訊息。時間界線含等於；首次唯讀是指定操作完成後第一個不改業務狀態的查詢。

### US1 與朋友從建房玩到終局

#### DB-01 房間提交後可讀回房主席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止已建房但未保存房主席
- **前置條件**：環境段「資料庫」「獨立 Store」「識別」
- **輸入**：呼叫 registerRoom(R,K7M4PX,H,小明,hashH,op(1),digest(1),T) 後用新連線呼叫 members(R)
- **觀測通道**：登記回傳與新連線首次 members(R)
- **預期輸出**：可讀回房碼 K7M4PX、唯一席位 H、小明、未準備
- **必須不變**：無，該資源尚未存在
- **預期 Red**：登記成功但 members(R) 為空
- **需求依據**：FR-015

#### DB-02 兩個加入競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.joinRoom、members
- **意圖**：防止同一空席重複分配
- **前置條件**：Fixture「Store 單席」
- **輸入**：小華與小美在 T 並行呼叫 joinRoom(K7M4PX,各自 id,各自暱稱,各自雜湊,op(2)／op(3),digest(2)／digest(3),T)
- **觀測通道**：兩個回傳及完成後第一次 members(R)
- **預期輸出**：僅一個加入成功，勝方取得第二席，房間恰好雙席
- **必須不變**：小明仍是原席
- **預期 Red**：兩個加入均回報成功
- **需求依據**：FR-002、FR-016

#### DB-03 確認棋步保存並可重讀

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、play、savedGame、moves
- **意圖**：防止已確認落子只存在記憶體
- **前置條件**：Fixture「Store 雙席」
- **輸入**：createGame(R,G,H,T)，play(R,hashH,op(4),digest(4),G,1,1,T)，再以新連線唯讀
- **觀測通道**：play 回傳；新連線 savedGame(R)、moves(G)
- **預期輸出**：保存棋局為 G、先手 H；恰好手數 1、欄 1 的一筆棋步，result=in_progress
- **必須不變**：兩席識別維持
- **預期 Red**：落子回成功但新連線棋步為空
- **需求依據**：FR-015

#### BE-01 建房取得房碼與原席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建立房間後未分配席位
- **前置條件**：環境段「HTTP」「識別」
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000010","nickname":"小明"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：201，room.code 非空，members 恰好一筆且 nickname=小明、id 同 youMemberId
- **必須不變**：無，該資源尚未存在
- **預期 Red**：201 但 members 為空
- **需求依據**：FR-001、US1-1

#### BE-02 有效房碼加入第二席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止加入被分到不同房間
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小華送 `{"operationId":"00000000-0000-4000-8000-000000000011","code":"<建房 code>","nickname":"小華"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：201，room.id、code 等於建房回應；members 恰好小明及小華，youMemberId 為小華
- **必須不變**：小明原席維持
- **預期 Red**：201 回傳不同房間 id
- **需求依據**：FR-001、US1-1

#### BE-03 首位準備未開棋局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止只有一席準備即開局
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000012"}`
- **觀測通道**：HTTP 回應及首次 members(roomId)
- **預期輸出**：200，room.status=waiting、game=null，小明 ready=true、小華 ready=false
- **必須不變**：雙席維持
- **預期 Red**：game 已有棋局
- **需求依據**：FR-003、US1-3

#### BE-04 第二位準備按抽籤開局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止忽略抽籤先手
- **前置條件**：Fixture「HTTP 單準備」；每組重建房間，逐組指定小明或小華先手
- **輸入**：小華送 `{"operationId":"00000000-0000-4000-8000-000000000013"}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：200，room.status=playing；firstMemberId 與 currentMemberId 等於指定席；moveCount=0、turnNumber=1，42 格空；保存棋局與回應 game.id 相等
- **必須不變**：原房與雙席維持
- **預期 Red**：指定小華但 firstMemberId 為小明
- **需求依據**：FR-003、US1-3

#### BE-05 同時準備及重送維持唯一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止準備重入另開棋局
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小明、小華並行送 `{"operationId":"00000000-0000-4000-8000-000000000012"}` 與 `{"operationId":"00000000-0000-4000-8000-000000000013"}`；各用自己的原憑證重送同一份，小華再送新 op(14)
- **觀測通道**：兩輪回應及首次開局後、最後一次操作後的 savedGame(roomId)
- **預期輸出**：重送 200 且與各自首次 receipt 相同；所有已取得的 game.id 均等於首次開局 id
- **必須不變**：首次開局的先手、空盤維持
- **預期 Red**：兩輪讀到不同 game.id
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 加入重送維持原席和收據

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止首次回應未收到後重送被視為新加入
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小華送 `{"operationId":"00000000-0000-4000-8000-000000000011","code":"<建房 code>","nickname":"小華"}`，擷取首回應而不交付給客戶端後重送同一份
- **觀測通道**：兩次回應和 members(roomId)
- **預期輸出**：兩次均為 201 且 receipt 相同，小華只保有原席
- **必須不變**：小明原席維持
- **預期 Red**：重送回 ALREADY_JOINED
- **需求依據**：FR-016

#### BE-07 滿房拒絕第三位

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止滿房分配第三席
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小美送 `{"operationId":"00000000-0000-4000-8000-000000000015","code":"<建房 code>","nickname":"小美"}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：409、code=ROOM_FULL
- **必須不變**：原雙席維持
- **預期 Red**：回 201 或保存小美席位
- **需求依據**：FR-002、US1-2

#### BE-08 等候房離開清除準備並補位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave；POST /api/online/rooms/join
- **意圖**：防止清除準備被後續補位掩蓋
- **前置條件**：Fixture「HTTP 單準備」
- **輸入**：小華送 `{"operationId":"00000000-0000-4000-8000-000000000016"}`；離開後先唯讀，再由小美送 `{"operationId":"00000000-0000-4000-8000-000000000015","code":"<建房 code>","nickname":"小美"}`
- **觀測通道**：離開 200；補位前首次 members(roomId)；加入回應
- **預期輸出**：補位前小明 ready=false，小美加入 201 且 room.game=null
- **必須不變**：小明仍是原席
- **預期 Red**：補位前小明仍已準備，即使補位後顯示未準備
- **需求依據**：FR-007、US1-7

#### BE-09 空房關閉後舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave；POST /api/online/rooms/join
- **意圖**：防止空房仍能入房
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000017"}` 離開；小美送 `{"operationId":"00000000-0000-4000-8000-000000000015","code":"<建房 code>","nickname":"小美"}`
- **觀測通道**：兩次回應
- **預期輸出**：小明離開回 200，小美加入回 404、code=ROOM_NOT_FOUND
- **必須不變**：無，原席已離開
- **預期 Red**：舊碼仍回 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-10 落子落底並換手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法落子沒有依重力換手
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000021","gameId":"<本局 id>","turnNumber":1,"columnNumber":1}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：200；第 1 欄底格為小明座色，moveCount=1、turnNumber=2、currentMemberId=小華 id；恰好 1 筆第 1 手第 1 欄
- **必須不變**：雙席、result=in_progress 維持
- **預期 Red**：成功但棋子未落在底格或未換手
- **需求依據**：FR-004、FR-005、US1-4

#### BE-11 非當前人拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止非當前人輸入寫入棋步
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小華 送 `{"operationId":"00000000-0000-4000-8000-000000000031","gameId":"<本局 id>","turnNumber":1,"columnNumber":1}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：409、code=WRONG_TURN
- **必須不變**：房間、棋局與原有保存棋步不變，保存的結果、勝方維持
- **預期 Red**：回應拒絕但首次唯讀多出棋步
- **需求依據**：FR-005、US1-5

#### BE-12 舊手數拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止舊手數輸入寫入棋步
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小華 送 `{"operationId":"00000000-0000-4000-8000-000000000031","gameId":"<本局 id>","turnNumber":1,"columnNumber":1}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：409、code=STALE_TURN
- **必須不變**：房間、棋局與原有保存棋步不變，保存的結果、勝方維持
- **預期 Red**：回應拒絕但首次唯讀多出棋步
- **需求依據**：FR-005、US1-5

#### BE-13 滿欄拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿欄輸入寫入棋步
- **前置條件**：Fixture「HTTP 滿欄」
- **輸入**：小明 送 `{"operationId":"00000000-0000-4000-8000-000000000031","gameId":"<本局 id>","turnNumber":7,"columnNumber":3}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：409、code=COLUMN_FULL
- **必須不變**：房間、棋局與原有保存棋步不變，保存的結果、勝方維持
- **預期 Red**：回應拒絕但首次唯讀多出棋步
- **需求依據**：FR-005、US1-5

#### BE-14 越界 8拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止越界 8輸入寫入棋步
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明 送 `{"operationId":"00000000-0000-4000-8000-000000000031","gameId":"<本局 id>","turnNumber":1,"columnNumber":8}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：400、code=INVALID_COLUMN
- **必須不變**：房間、棋局與原有保存棋步不變，保存的結果、勝方維持
- **預期 Red**：回應拒絕但首次唯讀多出棋步
- **需求依據**：FR-005、US1-5

#### BE-15 越界 0拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止越界 0輸入寫入棋步
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明 送 `{"operationId":"00000000-0000-4000-8000-000000000031","gameId":"<本局 id>","turnNumber":1,"columnNumber":0}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：400、code=INVALID_COLUMN
- **必須不變**：房間、棋局與原有保存棋步不變，保存的結果、勝方維持
- **預期 Red**：回應拒絕但首次唯讀多出棋步
- **需求依據**：FR-005、US1-5

#### BE-16 同一手並行提交一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止並行重送增加第二顆棋
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明同一原憑證並行送兩次 `{"operationId":"00000000-0000-4000-8000-000000000021","gameId":"<本局 id>","turnNumber":1,"columnNumber":1}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：兩個 200 且 receipt 同一；moves 恰好一筆第 1 手第 1 欄；moveCount=1、turnNumber=2、currentMemberId=小華 id
- **必須不變**：結果 in_progress 維持
- **預期 Red**：保存出現第二筆或換回小明
- **需求依據**：FR-016、SC-003

#### BE-17 辨識四方向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止最後一手裁定錯誤
- **前置條件**：Fixture「HTTP 空盤」；各資料一房。依所列欄序列交替送至倒數第二手，每手用 op(100+手數) 且確認 in_progress
- **輸入**：橫：1,1,3,5,4,3,2，預期勝方 小明；直：1,2,1,2,1,2,1，預期勝方 小明；升斜：5,4,6,3,5,4,6,5,6,6，預期勝方 小華；降斜：1,1,2,4,2,2,1,1,3,3，預期勝方 小華。當前席位用 op(100+手數)、序列最後的欄及手數送出最後一手
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：200、room.status=finished，回應與保存結果均為 connect_four，勝方依逐組指定，無勝方時 winnerMemberId=null，game.currentMemberId=null、canAct=false
- **必須不變**：之前確認的棋步維持原順序
- **預期 Red**：首次保存結果仍 in_progress 或與該組勝和不同
- **需求依據**：FR-006、US1-6

#### BE-18 滿盤無連四判和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止最後一手裁定錯誤
- **前置條件**：Fixture「HTTP 空盤」；各資料一房。依所列欄序列交替送至倒數第二手，每手用 op(100+手數) 且確認 in_progress
- **輸入**：滿盤：5,5,1,7,7,6,6,7,1,3,4,7,4,4,4,4,4,5,6,6,6,7,6,3,7,1,5,3,5,5,3,2,2,1,3,3,2,2,2,2,1,1，預期勝方 無。當前席位用 op(100+手數)、序列最後的欄及手數送出最後一手
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：200、room.status=finished，回應與保存結果均為 draw，勝方依逐組指定，無勝方時 winnerMemberId=null，game.currentMemberId=null、canAct=false
- **必須不變**：之前確認的棋步維持原順序
- **預期 Red**：首次保存結果仍 in_progress 或與該組勝和不同
- **需求依據**：FR-006、US1-6

#### BE-19 滿盤最後一手連四優先

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止最後一手裁定錯誤
- **前置條件**：Fixture「HTTP 空盤」；各資料一房。依所列欄序列交替送至倒數第二手，每手用 op(100+手數) 且確認 in_progress
- **輸入**：滿盤連四：3,3,7,7,7,1,1,5,2,1,1,6,5,7,7,5,7,1,5,1,3,5,4,3,3,2,5,2,6,3,6,2,6,6,4,6,2,2,4,4,4,4，預期勝方 小華。當前席位用 op(100+手數)、序列最後的欄及手數送出最後一手
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：200、room.status=finished，回應與保存結果均為 connect_four，勝方依逐組指定，無勝方時 winnerMemberId=null，game.currentMemberId=null、canAct=false
- **必須不變**：之前確認的棋步維持原順序
- **預期 Red**：首次保存結果仍 in_progress 或與該組勝和不同
- **需求依據**：FR-006、US1-6

#### BE-20 終局後不能再落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局被新操作覆蓋
- **前置條件**：Fixture「HTTP 七手終局」
- **輸入**：小華用新操作送 `{"operationId":"00000000-0000-4000-8000-000000000221","gameId":"<本局 id>","turnNumber":8,"columnNumber":2}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：409、code=GAME_FINISHED
- **必須不變**：房間、棋局與原有保存棋步不變，connect_four 與小明勝維持
- **預期 Red**：多出第 8 手或原勝方消失
- **需求依據**：FR-005、FR-016、US1-5

#### BE-21 其他憑證不能代替原席準備

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止房外訪客代準備
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小美以自己的原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000230"}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：403、code=ROOM_FORBIDDEN
- **必須不變**：雙席 ready=false 維持
- **預期 Red**：雖 403 但席位被設為已準備
- **需求依據**：FR-016

#### FE-01 兩頁七手完成直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、等候房、棋盤
- **意圖**：防止兩獨立頁無法共同完成一局
- **前置條件**：環境段「瀏覽器」「先手」，指定小明先手
- **輸入**：
  1. 兩人各選「線上雙人」。小明填暱稱小明後按「建立房間」。小華填小華與建房房碼後按「加入房間」。
  2. 兩人依序點「準備」。
  3. 交替點第 1、2、1、2、1、2 欄，每手比對成功回應到對手頁顯示該手及新回合的時間。
  4. 小明點第 1 欄完成第 7 手，量測成功回應到對手頁顯示終局的時間。
- **觀測通道**：兩頁房碼、座位、棋盤、控制狀態及文字；落子成功 HTTP 回應收訖到對手頁顯示的同一單調時基
- **預期輸出**：
  1. 兩頁房碼相同，雙席為小明和小華。
  2. 雙頁同一空盤且為 0 手，小明先手，只有小明可操作。
  3. 每手成功確認起 2 秒內對手看見該手及「輪到你了」；兩頁棋盤與手數相同，只有當前玩家可落子。
  4. 成功確認起 2 秒內對手看見第 7 手及終局；雙頁顯示「小明獲勝」且欄按鈕停用。
- **必須不變**：每手之前已確認的棋格位置及顏色維持
- **預期 Red**：第 7 手對手頁仍顯示第 6 手或可落子
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊同步晚到時保留新盤

- **類型**：TDD Slice
- **介面／seam**：F2、B3／棋盤與同步
- **意圖**：防止同房較舊快照覆蓋新盤
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：截留小華下一份仍為 0 手的同步回應，小明點第 1 欄，待小華看到第 1 手後再送達舊回應
- **觀測通道**：兩個快照 revision 和小華頁
- **預期輸出**：晚到 revision 較低，小華仍見第 1 手及「輪到你了」
- **必須不變**：送達前棋盤與欄可用狀態維持
- **預期 Red**：回到空盤或等待對手
- **需求依據**：FR-004、US1-4

#### FE-03 滿房在表單顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止房滿時缺少明確回饋
- **前置條件**：環境段「瀏覽器」；兩個頁面以小明建房、小華加入且都不準備
- **輸入**：小美第三頁填暱稱及相同房碼，按「加入房間」
- **觀測通道**：小美的表單與兩頁原席位
- **預期輸出**：顯示「房間已滿」
- **必須不變**：原雙席維持
- **預期 Red**：小美頁無房滿提示
- **需求依據**：FR-002、US1-2

#### FE-04 同機雙人仍能交替落子

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人
- **意圖**：防止線上入口阻斷同機玩法
- **前置條件**：環境段「瀏覽器」
- **輸入**：選「同機雙人」，點第 1、2 欄
- **觀測通道**：棋盤與回合文字
- **預期輸出**：兩棋落至各欄底格，呈紅黃輪替
- **必須不變**：無，剛開始同機模式
- **預期 Red**：第二顆棋無法落下
- **需求依據**：FR-017、US1-8

#### FE-05 人機模式電腦正常回應

- **類型**：TDD Slice
- **介面／seam**：F1／人機對戰
- **意圖**：防止電腦回合不執行
- **前置條件**：環境段「瀏覽器」
- **輸入**：選「人機對戰」，玩家可操作時點第 1 欄
- **觀測通道**：棋盤與兩席；電腦走棋期間欄控制
- **預期輸出**：顯示玩家與電腦；玩家確認後電腦落下一顆棋；電腦走棋期間停用控制
- **必須不變**：玩家棋格維持
- **預期 Red**：電腦不回應而棋局不能繼續
- **需求依據**：FR-017、US1-8

#### FE-06 線上介面套用指定樣式

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤使用錯誤樣式
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：兩位玩家各點第 1、2 欄一次
- **觀測通道**：畫面計算樣式、棋子和座位文字
- **預期輸出**：背景 #0B1630，紅 #F76472、黃 #FFD15C，字族 system-ui, -apple-system, BlinkMacSystemFont, sans-serif
- **必須不變**：雙席文字名稱維持可讀
- **預期 Red**：顏色偏離指定色碼
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### DB-04 排程獨立提交逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止背景評估漏存逾時結果
- **前置條件**：Fixture「Store 一手」；小華 T+26 秒同步一次，小明無活動；第一次保存結果為 in_progress；未啟動 HTTP 與背景程序
- **輸入**：T+30 秒只呼叫一次 assessRooms(Clock)
- **觀測通道**：交易完成後第一次獨立 savedGame(R)、members(R)，在任何同步、離房或另一輪評估前
- **預期輸出**：首次保存 result=timeout、小華勝
- **必須不變**：兩人最後在線時間和棋步維持
- **預期 Red**：結果仍 in_progress，直至同步才變成 timeout
- **需求依據**：FR-010、US2-4

#### DB-05 已到期原席先返回不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止等待回應正確但過期時間被重設
- **前置條件**：Fixture「Store 一手」；小華 T+1 秒以原雜湊同步，之後他與小明均無活動；未啟動 HTTP 與背景程序
- **輸入**：T+30 秒只有小明以 hashH 呼叫 sync(R,hashH,Clock)
- **觀測通道**：回傳與交易完成後第一次獨立 savedGame(R)、members(R)，在任何同步、離房或另一輪評估前
- **預期輸出**：回傳 paused；小明 lastSeenAt=T；保存棋局仍 in_progress 且無勝方
- **必須不變**：小華 lastSeenAt=T+1 秒及既有棋步維持
- **預期 Red**：返回仍 paused 但 lastSeenAt 變成 T+30 秒
- **需求依據**：FR-010、US2-4

#### DB-06 尚未到期的對手返回時保存勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止返回只改快照而未提交勝負
- **前置條件**：Fixture「Store 一手」；小華 T+1 秒同步，之後雙方無活動；T+30 秒首讀仍 in_progress；未啟動 HTTP 與背景程序
- **輸入**：T+30.5 秒小華用 hashY 呼叫 sync(R,hashY,Clock) 一次
- **觀測通道**：回傳與交易完成後第一次獨立 savedGame(R)、members(R)，在任何同步、離房或另一輪評估前
- **預期輸出**：回傳 finished；首次保存 result=timeout、勝方小華
- **必須不變**：小明 lastSeenAt=T 與原棋步維持
- **預期 Red**：回傳顯示已裁定但首次唯讀仍 in_progress
- **需求依據**：FR-010、US2-4

#### DB-07 到期兩席由評估作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame
- **意圖**：防止雙方到期仍未作廢
- **前置條件**：Fixture「Store 一手」；小華 T+1 秒同步；無 HTTP 與背景程序
- **輸入**：T+30 秒評估並讀取，再於 T+31 秒只呼叫一次 assessRooms(Clock)
- **觀測通道**：兩次評估後各自首次 savedGame(R)，在任何 sync 前
- **預期輸出**：第一次 in_progress 無勝方；第二次 result=void 無勝方
- **必須不變**：原棋步維持
- **預期 Red**：第二次仍 in_progress，等同步才作廢
- **需求依據**：FR-010、US2-4

#### BE-22 暫離門檻含 5 秒

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止 5 秒邊界偏移
- **前置條件**：Fixture「HTTP 一手」；各時點重建房間，小明 T 起離線，小華持續在線
- **輸入**：小華用原憑證分別在 T+4.999、T+5.000、T+5.001 秒同步
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：三組皆 200；小明依序 online、away、away；房間依序 playing、paused、paused，後兩組 canAct=false
- **必須不變**：小明 lastSeenAt=T、原棋步維持
- **預期 Red**：T+5.000 秒仍在 playing
- **需求依據**：FR-009、US2-2

#### BE-23 在線當前席暫停時不能下棋

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止暫停棋局接納合法輪次的落子
- **前置條件**：Fixture「HTTP 一手」；小明停止活動，小華 T+5 秒同步取到 paused
- **輸入**：小華送 `{"operationId":"00000000-0000-4000-8000-000000000501","gameId":"<本局 id>","turnNumber":2,"columnNumber":2}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：409、code=GAME_PAUSED
- **必須不變**：房間、棋局與原有保存棋步不變
- **預期 Red**：回應拒絕但首次唯讀出現第 2 手
- **需求依據**：FR-009、US2-2

#### BE-24 期限內原席可以重連

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止尚未滿 30 秒即拒絕重連
- **前置條件**：Fixture「HTTP 一手」；小明 T 後離線，小華維持在線，先看到 paused
- **輸入**：T+29.999 秒小明用原憑證同步
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：200、小明原 youMemberId、room.status=playing、lastSeenAt=T+29.999 秒
- **必須不變**：原棋步與小華回合維持
- **預期 Red**：回傳 expired 或仍為 paused
- **需求依據**：FR-010、FR-011、US2-3

#### BE-25 重啟後以原席取得保存盤面

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟丟失最近確認盤面
- **前置條件**：Fixture「HTTP 一手」；停止 HTTP，保留 MySQL、原憑證；重啟前唯讀並將時鐘推進 4 秒
- **輸入**：重啟相同資料庫，原小明送首次同步
- **觀測通道**：新 HTTP 回應、重啟前 savedGame(roomId) 和 members(roomId)
- **預期輸出**：200，同房、原席、原局 id；第 1 欄底格、有 1 手、currentMemberId=小華、result=in_progress
- **必須不變**：座位與暱稱維持
- **預期 Red**：同憑證取得空盤或原席不存在
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### BE-26 房碼和原暱稱不能接管

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/join；POST /api/online/rooms/{roomId}/sync
- **意圖**：防止持碼訪客取得離線席
- **前置條件**：Fixture「HTTP 一手」；小明離線 5 秒，小華在線
- **輸入**：小美用自己的原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000502","code":"<建房 code>","nickname":"小明"}`，再以同身分同步該房
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：加入 409、code=ROOM_UNAVAILABLE；同步 403、code=ROOM_FORBIDDEN，回應無原席快照
- **必須不變**：小明身分與原 lastSeenAt 維持
- **預期 Red**：小美得到小明的 youMemberId
- **需求依據**：FR-011、FR-016、US2-3

#### BE-27 對局中離開立即保存認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止離開回成功卻漏存認輸
- **前置條件**：Fixture「HTTP 一手」；雙方在線，時鐘凍結 T，下次同步前首讀
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000503"}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：200，receipt.result=resignation，唯讀亦為 resignation，勝方小華
- **必須不變**：第 1 手維持
- **預期 Red**：回應顯示認輸但唯讀仍 in_progress
- **需求依據**：FR-008、US2-1

#### BE-28 暫停時具資格者離開保存認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止暫離席主動離開卻未裁定
- **前置條件**：Fixture「HTTP 一手」；小明無活動而小華 T+5 秒同步取得 paused；凍結 T+5 秒
- **輸入**：小明用仍具資格的原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000504"}`
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：200；第一次保存 result=resignation，勝方小華
- **必須不變**：第 1 手維持
- **預期 Red**：回 200 但首次保存仍 in_progress
- **需求依據**：FR-008、US2-1

#### BE-29 同一離開重送保留收據

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止離開重送重新裁定
- **前置條件**：Fixture「HTTP 一手」；時鐘固定 T
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000503"}`；讀取首次裁定後原樣重送
- **觀測通道**：各次回應與各自之後首次 savedGame(roomId)
- **預期輸出**：兩次 200、原 receipt 相同，重送 room=null
- **必須不變**：已保存勝方、結果及棋步維持
- **預期 Red**：重送拒絕或原結果被改寫
- **需求依據**：FR-016

#### BE-30 過期原席的同步只讀且不續期

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止到期者返房刷新期限
- **前置條件**：Fixture「HTTP 一手」；小華 T+1 秒同步，其後雙方暫離；不啟動瀏覽器
- **輸入**：T+30 秒只有小明用原憑證同步，立即取證
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：200，status=paused、canAct=false，小明 presence=expired、lastSeenAt=T，保存仍 in_progress
- **必須不變**：小華時間與棋步維持
- **預期 Red**：回應顯示等候但 lastSeenAt 變為 T+30 秒
- **需求依據**：FR-010、US2-4

#### BE-31 對手已勝時原逾期席不得改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止晚回來改寫已確認的終局
- **前置條件**：Fixture「HTTP 一手」；小華 T+1 秒同步，T+30.5 秒返回，先讀到 timeout 及小華勝
- **輸入**：仍在 T+30.5 秒，小明以自己的原憑證同步
- **觀測通道**：操作回應，以及下一個同步或其他寫入前首次獨立唯讀 savedGame(roomId)、moves(gameId)、members(roomId)
- **預期輸出**：200，status=finished、game.result=timeout、canAct=false，勝方仍小華
- **必須不變**：逾期席 lastSeenAt=T；勝方與棋步維持
- **預期 Red**：棋局變回 playing 或勝方消失
- **需求依據**：FR-010、FR-016、US2-4

#### FE-07 原頁恢復與雙方逾期兩條流程

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／等待重連、原頁重整及終局
- **意圖**：防止斷線後顯示錯誤的座位或結果
- **前置條件**：Fixture「雙頁一手」；兩種情境各建一房，不主動離開
- **輸入**：
  1. 兩房小明 T 起失聯。第二房小華在 T+1 秒最後一次同步後失聯；第一房小華繼續同步，T+5 秒觀察該頁。
  2. 第一房 T+8 秒恢復小明連線並重整原頁。
  3. 第二房推進至 T+31 秒，兩頁恢復連線，用原分頁讀裁定。
- **觀測通道**：兩頁畫面房間、座位、棋盤、手數、可用欄與結果文字
- **預期輸出**：
  1. 第一房小華顯示「等待重連」，欄停用。
  2. 第一房小明回原席，兩頁原第 1 手維持，小華可落第 2 手。
  3. 第二房兩頁均顯示「對局作廢。雙方重連均已逾時」，欄停用。
- **必須不變**：兩房原座位與已確認的第 1 手維持
- **預期 Red**：第一房丟失原席，或第二房作廢後可落子
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-08 主動離開後對手畫面鎖盤

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離開房間
- **意圖**：防止留房者看不到認輸結果
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華的畫面及欄按鈕
- **預期輸出**：顯示「小華獲勝。小明已認輸」，全部欄停用
- **必須不變**：第 1 手維持
- **預期 Red**：小華仍可落子
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-32 房內讀回同序文字與暱稱

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房內保存的順序與送出順序不同
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000601","messageText":"第一則"}`，確認後小華送 `{"operationId":"00000000-0000-4000-8000-000000000602","messageText":"第二則"}`，各自 GET 一次
- **觀測通道**：兩次 POST 回應、雙方 GET 回應及首次唯讀保存棋局
- **預期輸出**：雙方各回 200，messages 恰好依序為小明第一則、小華第二則，其 sequenceNumber 為 1、2、senderMemberId 為各自 id
- **必須不變**：棋步、回合與結果維持；GET 前後最後在線紀錄維持
- **預期 Red**：兩份 GET 回應順序不同
- **需求依據**：FR-012、SC-005、US3-1

#### BE-33 聊天同一操作重送提交一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天重送多一筆
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明並行送兩次 `{"operationId":"00000000-0000-4000-8000-000000000603","messageText":"同一則"}`，兩者完成後小華 GET，再由小明原樣重送
- **觀測通道**：各回應與首次、重送後小華 GET
- **預期輸出**：POST 均為 200、receipt 相同；兩次 GET 均恰好序號 1 的同一則
- **必須不變**：原棋步維持
- **預期 Red**：GET 出現兩筆同一則
- **需求依據**：FR-016

#### BE-34 空白拒絕並保留歷史

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止回應拒絕但仍保存空白訊息
- **前置條件**：Fixture「HTTP 兩則」
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000610","messageText":"  "}`
- **觀測通道**：POST 回應及其他寫入前小華首次 GET
- **預期輸出**：400、code=MESSAGE_BLANK
- **必須不變**：原兩筆文字、暱稱、順序維持
- **預期 Red**：雖為 400，GET 卻有第三則
- **需求依據**：FR-013、US3-2

#### BE-35 101 碼位拒絕並保留歷史

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止回應拒絕但仍保存101 碼位訊息
- **前置條件**：Fixture「HTTP 兩則」
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000610","messageText":"好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好"}`
- **觀測通道**：POST 回應及其他寫入前小華首次 GET
- **預期輸出**：400、code=MESSAGE_TOO_LONG
- **必須不變**：原兩筆文字、暱稱、順序維持
- **預期 Red**：雖為 400，GET 卻有第三則
- **需求依據**：FR-013、US3-2

#### BE-36 恰好 100 Unicode 碼位可送

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止以 UTF-16 單元誤拒有效上限
- **前置條件**：Fixture「HTTP 兩則」
- **輸入**：小明用 op(611) 送 messageText 為 100 個「😀」
- **觀測通道**：POST 回應及小華首個 GET
- **預期輸出**：200，序號 3 的文字為恰好 100 個「😀」
- **必須不變**：原兩則順序維持
- **預期 Red**：400、code=MESSAGE_TOO_LONG
- **需求依據**：FR-013

#### BE-37 房外訪客持碼讀不到訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止未入房憑證讀到聊天
- **前置條件**：Fixture「HTTP 兩則」
- **輸入**：小美以獨立身分並使用已知 roomId 讀房間 messages
- **觀測通道**：小美回應與小華獨立 GET
- **預期輸出**：403、code=ROOM_FORBIDDEN，小美回應不含任何房內訊息
- **必須不變**：小華仍讀取原兩筆
- **預期 Red**：403 但附了既有訊息
- **需求依據**：FR-013、SC-005、US3-2

#### BE-38 房外訪客持碼不能寫訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 與 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房外憑證寫入房內
- **前置條件**：Fixture「HTTP 兩則」
- **輸入**：小美用自己的憑證送 `{"operationId":"00000000-0000-4000-8000-000000000612","messageText":"房外訊息"}`
- **觀測通道**：POST 回應及任何寫入前第一次小華 GET
- **預期輸出**：403、code=ROOM_FORBIDDEN
- **必須不變**：原兩筆維持
- **預期 Red**：403 但 GET 有第三筆
- **需求依據**：FR-013、FR-016、US3-2

#### BE-39 終局房重啟保留訊息與結果

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／POST /api/online/rooms/{roomId}/sync；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止終局重啟丟失訊息歷史
- **前置條件**：Fixture「HTTP 兩則」；小明 T 時用 op(620) 離開，先確認小華勝及原兩則
- **輸入**：原資料庫及原身分在 T+4 秒重啟，原小華先 GET 後同步
- **觀測通道**：重啟前後 GET、savedGame 與首同步回應
- **預期輸出**：GET 200 且原兩筆內容與順序維持；同步為原房原小華席，resignation、小華勝
- **必須不變**：原棋步與勝方維持
- **預期 Red**：GET 成功卻回空清單
- **需求依據**：FR-015、SC-004

#### FE-09 兩頁收發重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B4／聊天面板、同分頁重整與房間訊息
- **意圖**：防止雙方重整後無法取得同一訊息順序
- **前置條件**：Fixture「雙頁一手」；另開小美獨立頁
- **輸入**：
  1. 小明輸入並傳送第一則，確認後小華傳送第二則。
  2. 原小華頁重整並在期限內返回。
  3. 小美在第三頁以房外身分持房碼前往線上入口，對該房送 GET 訊息請求。
- **觀測通道**：三頁畫面、聊天清單、盤面及小美的房外響應
- **預期輸出**：
  1. 兩頁恰好依序呈現小明第一則、小華第二則。
  2. 小華恢復原座位與兩則原順序。
  3. 小美頁看見 0 則，GET 回 403、code=ROOM_FORBIDDEN。
- **必須不變**：已確認第 1 手、盤面與小華回合維持
- **預期 Red**：重整後第一則消失或房外頁收到一則
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-10 標記符號按文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止呈現訊息時解析 HTML
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小明傳送 `<b>將軍</b>`
- **觀測通道**：小華聊天文字與該訊息的畫面結構
- **預期輸出**：呈現原字串 `<b>將軍</b>`；沒有由訊息內容產生的 b 元素
- **必須不變**：原盤面與回合維持
- **預期 Red**：只出現粗體將軍
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁 2 秒內同步已確認棋步與回合 | Acceptance Journey 可斷言 | FE-01 | 每手以落子確認成功到對手畫面的同一單調時間基準判定，沒有比例目標 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-07、BE-09、FE-03 |
| FR-003 | US1 | BE-03、BE-04、BE-05、FE-01 |
| FR-004 | US1 | BE-10、FE-01、FE-02 |
| FR-005 | US1 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-20 |
| FR-006 | US1 | BE-17、BE-18、BE-19、FE-01 |
| FR-007 | US1 | BE-08、BE-09 |
| FR-008 | US2 | BE-27、BE-28、FE-08 |
| FR-009 | US2 | BE-22、BE-23、FE-07 |
| FR-010 | US2 | DB-04、DB-05、DB-06、DB-07、BE-24、BE-30、BE-31、FE-07 |
| FR-011 | US2 | BE-24、BE-25、BE-26、FE-07 |
| FR-012 | US3 | BE-32、FE-09 |
| FR-013 | US3 | BE-34、BE-35、BE-36、BE-37、BE-38、FE-09 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、BE-25、BE-39、FE-09 |
| FR-016 | US1、US2、US3 | DB-02、BE-05、BE-06、BE-16、BE-20、BE-21、BE-26、BE-29、BE-31、BE-33、BE-38 |
| FR-017 | US1 | FE-04、FE-05 |
| FR-018 | US1 | FE-06 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-16 |
| SC-004 | US2、US3 | BE-25、FE-07、BE-39、FE-09 |
| SC-005 | US3 | BE-32、BE-37、FE-09 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-07、BE-09、FE-03 |
| US1-3 | US1 | BE-03、BE-04、BE-05、FE-01 |
| US1-4 | US1 | BE-10、FE-01、FE-02 |
| US1-5 | US1 | BE-11、BE-12、BE-13、BE-14、BE-15、BE-20 |
| US1-6 | US1 | BE-17、BE-18、BE-19、FE-01 |
| US1-7 | US1 | BE-08、BE-09 |
| US1-8 | US1 | FE-04、FE-05、FE-06 |
| US2-1 | US2 | BE-27、BE-28、FE-08 |
| US2-2 | US2 | BE-22、BE-23、FE-07 |
| US2-3 | US2 | BE-24、BE-25、BE-26、FE-07 |
| US2-4 | US2 | DB-04、DB-05、DB-06、DB-07、BE-30、BE-31、FE-07 |
| US3-1 | US3 | BE-32、FE-09 |
| US3-2 | US3 | BE-34、BE-35、BE-37、BE-38、FE-09 |
| US3-3 | US3 | FE-10 |

- FR-005、FR-016 與 SC-003 的拒絕副作用及重疊操作主要由公開 HTTP、獨立 Store 首讀驗證，瀏覽器一般旅程無法精確控制並行提交。
- FR-017、FR-018、NFR-001、SC-001、SC-002 需要畫面、使用者操作或畫面時間，因此由瀏覽器組驗證。
- FR-014 的標記渲染需瀏覽器驗證；GET 讀回原文字獨立驗證資料輸出。
- SC-004 的棋步與席位在 US2，訊息順序與終局跨重啟在 US3。跨故事驗收情境分別由 FR-015、FR-016 的案例保護。

## 風險與未涵蓋

- **排程接線及獨立歸因**：參考只確認 online profile 的 1 秒排程宣告及注入時鐘入口，未證明實際啟用或可暫停排程。較低邊界的 Store 取證只覆蓋交易效果。HTTP 中同步及排程可能互相補寫，尤其是首次 paused 持久狀態；members/savedGame 可讀時間與結果，無公開唯讀房間狀態證據。保留時間門檻和畫面驗收，未宣稱證明首次 paused 由何者保存。
- **相鄰或重疊的有權終局寫入**：未證明兩個請求同時起跑後的實際交易次序，或 HTTP 排程與操作的提交來源。已覆蓋固定先後、到期角色不續期與第一次唯讀裁定。缺公開交易排程控制、阻塞點或提交來源。缺少可驗證的交易故障注入證據，也無法保證中途故障後收據、棋步的獨立回滾。
- **既有模式**：FR-017 從入口驗同機輪替及人機回應；隔離資料未提供完整舊行為及電腦強度基準，未宣稱完整回歸。
- **訊息讀寫**：參考未列 D4 Store 公開方法。以合約保證唯讀的 GET 觀測首個已保存清單，再以同資料庫重啟驗證資料還在。
- **本機量測**：2 秒只涵蓋規格指定本機條件，不外推至真實網路。能力尚未執行驗證。
