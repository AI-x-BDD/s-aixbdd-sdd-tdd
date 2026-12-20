# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。同步依 B3 REST 合約。
- **不納入**：
  - 對戰技能、公開配對、會員與排行、線上再戰與單方重開、跨裝置接管與歷史對局清單。這些功能不在 `spec.md` 首版範疇。所有編號需求均有對應案例，部分驗證限制見「風險與未涵蓋」。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立席位、開局與落子，供後續故事建立有效棋局 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 以同房一手建立重連前狀態 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 聊天不改棋局，並沿用原身分重整及逾期裁定的前提 |

- 排序同時符合依賴與優先序。US2 先驗證盤面續接，SC-004 的訊息續接在 US3 驗證。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O1、O5、§4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O2、§4–5 | US1、US2 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` `createRoom`、`joinRoom`、`markReady` | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` `playMove`、`GameSnapshot` | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` `syncRoom`、`leaveRoom` | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` `sendMessage`、`listMessages` | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` `d1_room_membership` | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` `d2_game` | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` `d3_presence` | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` `d4_messages` | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、真 HTTP、Testcontainers MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 雙頁與真後端，本機同步量測 | `npm --prefix connect-four/frontend run test:e2e` |

命令依 `research.md` §4。規劃中的 seam 於表列首案實作後可供後案使用。D4 未有公開 Store 聊天宣告，經訊息 HTTP 端點與重啟取證。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 | 最早可用 |
| --- | --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`members`、`addMember` | D1、D3 | 席位及在線時間存讀錯誤 | HTTP Bearer 解析 | DB-01 起 |
| `OnlineRoomStore.createGame`、`savedGame`、`moves`、`play` | D2、D3 | 棋步及裁定漏存、落子誤續期 | HTTP 授權及回應碼 | DB-02 起 |
| `OnlineRoomStore.assessRooms`、`sync`、`leave` | B3、D1、D2、D3 | 到期裁定漏存、報到誤續期、離房覆蓋裁定 | 排程與 controller 實際接線 | DB-04 起 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1、D2 | 房碼入房、重複准入、重複開局、收據 | 畫面提示 | BE-01 起 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2、D3 | 角色、手數、合法棋步、重播及棋局終止 | 棋盤是否鎖定 | BE-09 起 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | 續局、權限、逾期及離房結果 | HTTP 有排程時的寫入歸因 | BE-08 起 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 聊天排序、重播、持久化與權限 | HTML 渲染及 POST 寫入者歸因 | BE-29 起 |
| 模式選單、建房、加入與準備 | F1 | 正常准入、提示及原模式入口 | 真實競爭的資料交易 | FE-01 起 |
| 欄按鈕、盤面、回合及結果 | F2 | 錯版回應覆蓋、不同步、非法操作可用 | MySQL 交易原子性 | FE-01 起 |
| 等待重連、重整與離房確認 | F3 | 續局畫面及終局呈現錯誤 | 裁定由哪一路徑先提交 | FE-04 起 |
| 聊天區的發送與閱讀 | F4 | 草稿遺失、排序顛倒、標記成為元素 | 儲存交易是否完整 | FE-06 起 |

表中 HTTP 與畫面 seam 由下列各自的首個案例起可用。依 `research.md` §3–4，無 HTTP 的 Store 環境只啟用獨立資料庫並套用專案遷移，單次目標呼叫結束後，由另一連線的 `savedGame`、`members`、`moves` 首讀。這三個讀取路徑有 SELECT 摘錄。同步具評估與報到副作用，訊息 GET 只驗聊天資格及內容。

候選比對以 `research.md` §3 的宣告、REST 合約及 DBML 的交易規則為準。Store 的等價範圍以案例確認相同 tokenHash、角色、房局資格、相關交易與首讀結果為限。完整 HTTP Bearer、路由、狀態碼、重播形狀及瀏覽器接線保留在 BE／FE 案例。

| 受保護結果 | 目標入口、可能改寫者及採用理由 |
| --- | --- |
| DB-03、DB-07、DB-08：合格落子、到期者落子、對手在到期後落子 | HTTP moves、Service.play 與 Store.play 都是候選。依角色分開，分別固定小明與小華為當前玩家，命令帶同一已存在房局與正確手數。Store.play 有 tokenHash、收據及交易邊界，可獨立首讀；HTTP 與 Service 參考缺獨立停用排程的證據。Domain.play 與 addMove 缺資格與房間交易。同步、assessRooms、離房、發訊均可能先裁定，隔離環境全數不執行。 |
| DB-05、DB-06：定時評估、延後評估 | 排程、Service.assessRooms 的參考呼叫與 Store.assessRooms 按效果屬候選。Store 可獨立控制時鐘及觸發，並首讀交易結果。Domain.evaluate 可驗時點推算，沒有持久化或授權。同步、落子、離房及發訊也能觸發裁定，但無法證明由定時評估完成。 |
| DB-09～DB-11：未到期返回、到期者返回、暫離對手返回 | HTTP sync、Service.sync、Store.sync 屬候選。Store 保留同一原席位、時間及報到交易。Domain.checkIn 缺原憑證、提交與跨重啟證據。評估、落子、離房、發訊可另行決定結果，均不具備同步的續期效果。先讀唯讀 Store 狀態，避免觀測者報到造成勝負或恢復。 |
| DB-12～DB-14：在線或暫離對手離房，以及到期者離房 | HTTP leave、Service.leave、Store.leave 屬候選，採 Store 核對房局、原 tokenHash、席位及終局。Domain.resign／finish 缺授權、席位釋放、提交。暫離者直接離房前若先同步，會觸發 timeout；在線對手遇到既已生效的期限時應保留 timeout。由首讀分辨，禁止第二席同步及任何其他命令。 |
| DB-15、BE-27：到期重播落子 | HTTP moves、Service.play 與 Store.play 為候選。原操作重播沿用 A 的 tokenHash、房局、手數及請求摘要，即使目前輪到 B 亦比對原收據。Store 案能控制其他寫入者及首次唯讀保存證據；REST 案驗原 HTTP 狀態及受限快照。Domain.play 無原操作收據，sync 會報到，assessRooms 只做裁定。 |
| BE-25、BE-26、BE-27、BE-28、BE-35、BE-36、BE-37、BE-38：到期新操作／重播 | HTTP 為整合入口。Store.play／leave 僅於同角色、同輸入且保存效果相同時提供相應 D 層證據。聊天、到期重播的完整資格、訊息收據及限制形狀沒有可獨立執行的替代宣告。同步、排程及其他合約命令可先完成裁定，GET messages 與 Store 唯讀方法不會補寫。保留 HTTP 回應及首次唯讀資料取證，寫入歸因限制見風險。 |

## 測試資料與環境

### 環境

- **資料庫**：每案以全新 MySQL 8.4 `connect_four_test` 套用 Flyway 遷移。重啟案在案例內續用同一容器。獨立 Store 案只啟用資料庫，無 HTTP、排程服務或其他客戶端；建立前提後到首讀不執行其他寫入。HTTP 案在測試服務使用獨立資料庫，僅發送該案列出的請求。瀏覽器案用隔離的測試服務 8194、5194，頁面各自從空身分開始（`research.md` §2–4）。
- **時間**：後端案例固定 T0 = `2026-12-13T00:00:00Z`，其後用 T+秒數表示 UTC；每次推進後先執行列出的單一操作及指定的首次觀測。獨立 Store 沒有背景程序。瀏覽器 NFR 用真實單調時鐘；續局旅程以受控業務時鐘設定期限，隔離指定頁面連線。
- **先手**：預設固定小明；BE-07 的第二組固定小華，驗證兩種抽籤結果（`research.md` §4，第二組需要可選先手接線）。
- **請求值**：小明、小華、小美各使用獨立分頁產生的 Bearer。文中 A＝小明、B＝小華、C＝小美。命令的 operationId 以 `00000000-0000-4000-8000-000000000001` 起按步驟遞增，每案重置；重送保留原值，變更輸入測試另有說明。Room ID、房碼、Member ID、Game ID 引用本案建立時的輸出。Store fixture 的 room、A、B、game 由輸入 UUID `10000000-0000-4000-8000-000000000001` 至尾碼 `0004` 依序指定，房碼 `TEST42`。A、B 使用兩個不同的 32 位元組 tokenHash（分別全 `01`、全 `02`），Store 命令以其合約所用的正規請求摘要綁定同一輸入。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 空資料庫與空白頁 | 無線上房間，A、B、C 獨立身分 | 環境段「資料庫」、「請求值」 | US1 第一案 |
| Store 房與雙席 | TEST42，A 紅 B 黃 | `createRoom(room, "TEST42", A, "小明", A tokenHash, T0)`，`addMember(room, B, "小華", YELLOW, B tokenHash, T0)` | US1 DB-01 之後 |
| Store 空盤 | A 先手，兩席時間 T0 | Store 房與雙席，`createGame(room, game, A, T0)` | US1 DB-02 之後 |
| Store 一手 | A 落第 1 欄，B 當前 | Store 空盤，`play(room, A tokenHash, operationId, requestHash, game, 1, 1, T0)` | US1 DB-03 之後 |
| A 等候房 | A 已入房，B、C 未入房 | A `POST /api/online/rooms`，body 暱稱「小明」及當步 operationId | US1 BE-01 之後 |
| HTTP 雙席等候 | A、B 已入房，均未準備 | A 等候房，B `POST /api/online/rooms/join`，body 房碼、暱稱「小華」及當步 operationId | US1 BE-03 之後 |
| HTTP 空盤 | A 先手 | HTTP 雙席等候，A、B 各 `POST /api/online/rooms/{roomId}/ready`，body 當步 operationId | US1 BE-07 之後 |
| HTTP 一手 | A 在第 1 欄，B 當前 | HTTP 空盤，A `POST /api/online/rooms/{roomId}/moves`，body gameId、turnNumber=1、columnNumber=1 及當步 operationId | US1 BE-09 之後 |
| HTTP 已終局 | 第 7 手 A 直連四 | HTTP 空盤，依次在第 1、2、1、2、1、2、1 欄送合法落子 | US1 BE-16 之後 |
| 雙頁一手 | 原分頁身分，A 在第 1 欄 | 從線上雙人建房／使用回傳房碼加入，兩人各按「準備」，A 點第 1 欄 | US1 FE-01 之後 |
| Store 期限前提 | A 最後在線 T0、B 最後在線 T+10、T+25 或 T+26 | 由案例指定的 Store 空盤／一手建立，於案例所定時間 B 用原 tokenHash 呼叫 sync(room, B tokenHash, Clock)，隨即讀 members | US1 DB-04 之後 |
| HTTP 期限前提 | A 最後在線 T0、B 最後在線 T+10 或 T+26 | 由案例指定的 HTTP 空盤／一手建立，於指定時點 B 原 Bearer 呼叫 POST /api/online/rooms/{roomId}/sync；保留原成功准入、準備或落子收據 | US1 BE-09 之後 |
| HTTP 有兩則訊息 | A「你好」、B「開始吧」 | HTTP 一手，A、B 依序各 POST 房內 messages，body messageText 與當步 operationId | US3 BE-29 之後 |

棋譜以第 1～7 欄表示，兩席輪流，列由底部起算。1、2 交替七手的勝方為 A，第 7 手落在第 1 欄自底第 4 格。各終局資料組逐手依重力及四方向驗算，首次連四只在該組最後一手。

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

- 欄位等於指定值即逐欄精確比對；「不變」比對輸入前後快照中的列明欄位。清單「依序」逐項及比對筆數；空陣列恰好零筆。整份回應不含某值，表示任何欄位均未揭露該值。
- HTTP 錯誤比對狀態及 `code`；文字依畫面可見內容比對。啟用或停用指實際可否操作。2 秒內含等於，由成功落子回應到對手首次同時看到該手與新回合狀態。未指定欄位不作精確比對。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-010、FR-011、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證

#### DB-01 房間席位存讀

- **類型**：TDD Slice
- **介面／seam**：D1、D3／Store.createRoom、addMember、members
- **意圖**：防止交易後漏存有效席位
- **前置條件**：空資料庫與空白頁
- **輸入**：按「Store 房與雙席」所列參數建立房間與兩席
- **觀測通道**：新連線的 members(room)
- **預期輸出**：恰好 A 紅 B 黃，暱稱小明、小華，兩席 ready=false，lastSeenAt=T0
- **必須不變**：無，目標狀態於本案建立
- **預期 Red**：members 只有 A
- **需求依據**：FR-001、FR-015

#### DB-02 開局保存先手

- **類型**：TDD Slice
- **介面／seam**：D2／Store.createGame、savedGame
- **意圖**：防止開局未持久化先手
- **前置條件**：Store 房與雙席
- **輸入**：createGame(room, game, A, T0)
- **觀測通道**：新連線 savedGame(room)、members(room)
- **預期輸出**：game 與 firstMemberId=A，棋步為空，result=in_progress
- **必須不變**：兩席識別與暱稱
- **預期 Red**：savedGame 為空
- **需求依據**：FR-003、FR-015

#### DB-03 合法落子提交且不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、moves、members
- **意圖**：防止合法落子更新最後在線時間
- **前置條件**：Store 空盤，兩席 T0 時間已讀出
- **輸入**：T+1，A 用原 tokenHash 送 play(room, A tokenHash, operationId, requestHash, game, 1, 1, T+1)
- **觀測通道**：命令回傳後首讀 members 與 moves
- **預期輸出**：一筆棋步，turn=1、column=1
- **必須不變**：A、B 的 lastSeenAt 都等於 T0
- **預期 Red**：棋步雖保存，A 最後在線變成 T+1
- **需求依據**：FR-005、FR-010、FR-015

#### DB-04 同步只更新原席在線

- **類型**：TDD Slice
- **介面／seam**：B3、D3／Store.sync、members
- **意圖**：防止同步漏存 B 的在線時間
- **前置條件**：Store 一手，兩席 T0
- **輸入**：T+1，sync(room, B tokenHash, Clock=T+1)
- **觀測通道**：回傳 Membership；另一連線首讀 members(room)、savedGame(room)
- **預期輸出**：B 原 memberId、playing，B lastSeenAt=T+1
- **必須不變**：A lastSeenAt=T0 與原棋步
- **預期 Red**：B lastSeenAt 仍 T0
- **需求依據**：FR-010、FR-011、FR-015

#### BE-01 建房取得原席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止用暱稱建房卻無法取得席位與房碼
- **前置條件**：空資料庫與空白頁
- **輸入**：A 送 nickname=小明、operationId
- **觀測通道**：HTTP 回應
- **預期輸出**：201，room.code 非空，房間 waiting，恰好 A 一席；youMemberId 等於收據 memberId，整份回應不含 Bearer
- **必須不變**：無，目標狀態於本案建立
- **預期 Red**：201，room.code 空白
- **需求依據**：FR-001、US1-1

#### BE-02 建房重播

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms
- **意圖**：防止建房重送得到另一間房
- **前置條件**：A 等候房，已保存原回應
- **輸入**：A 原建房 body 及原憑證重送
- **觀測通道**：HTTP 回應
- **預期輸出**：201，原收據相同
- **必須不變**：room.id、code 和 A 的 memberId
- **預期 Red**：重送獲得另一個 room.id
- **需求依據**：FR-016

#### BE-03 原房碼加入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止有效房碼加入到另一間房
- **前置條件**：A 等候房
- **輸入**：B 送 code=本房碼、nickname=小華、operationId
- **觀測通道**：HTTP 回應
- **預期輸出**：201，room.id 等於 A 的房間，名單恰好 A、B，youMemberId=B
- **必須不變**：A 原本的 memberId 與席色
- **預期 Red**：room.id 改變
- **需求依據**：FR-001、US1-1

#### BE-04 末席競爭與重送

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止兩個同時的不同加入都取得末席
- **前置條件**：A 等候房
- **輸入**：B、C 分別用暱稱小華、小美，同時送同房碼及各自 operationId；勝出的原請求重送一次
- **觀測通道**：兩次初次 HTTP 回應及重送回應
- **預期輸出**：初次恰好一個 201 和一個 409 ROOM_FULL；重送 201 且原收據相同，仍只有 A 與勝出者
- **必須不變**：A 的 memberId
- **預期 Red**：兩者均 201 且取得不同新席位
- **需求依據**：FR-002、FR-016、US1-2

#### BE-05 房碼不存在

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止無效房碼被接受
- **前置條件**：空資料庫與空白頁
- **輸入**：C 送 code=NO42、nickname=小美、operationId
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND；message 說明找不到房間
- **必須不變**：無，目標狀態於本案建立
- **預期 Red**：201 且取得席位
- **需求依據**：FR-002、US1-2

#### BE-06 首位準備

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止一個準備就開局
- **前置條件**：HTTP 雙席等候
- **輸入**：A 送 operationId
- **觀測通道**：HTTP 回應
- **預期輸出**：200，A ready=true；room.status=waiting，game=null
- **必須不變**：B ready=false
- **預期 Red**：A 點準備後出現棋局
- **需求依據**：FR-003、US1-3

#### BE-07 第二席準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止重複準備開出第二局
- **前置條件**：HTTP 雙席等候，A 已準備；分兩個新房執行「先手」的兩組抽籤
- **輸入**：B 同時送兩次同 operationId；收到兩個回應後 B 再用新 ID 準備
- **觀測通道**：三個 HTTP 回應與 savedGame 首讀
- **預期輸出**：同 ID 均 200 且原收據相同；回傳狀態及首讀僅有同一個棋局，空盤，moveCount=0，先手等於各組指定席位
- **必須不變**：A、B 識別
- **預期 Red**：重送後 game.id 改變
- **需求依據**：FR-003、FR-016、US1-3

#### BE-08 雙席同步同一棋局

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止兩位原玩家同步看到不同狀態
- **前置條件**：HTTP 空盤
- **輸入**：T0，A、B 依序以原 Bearer 送空 body 的同步
- **觀測通道**：兩個 HTTP 回應
- **預期輸出**：各 200，youMemberId 各自正確；同房、同棋局與相同先手及盤面
- **必須不變**：兩席身分、空盤與第 1 手
- **預期 Red**：B 同步讀到不同 game.id
- **需求依據**：FR-003、FR-004、US1-3、US1-4

#### BE-09 合法落子輪替

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止已確認落子後未換手
- **前置條件**：HTTP 空盤
- **輸入**：A 送 gameId、turnNumber=1、columnNumber=1、operationId
- **觀測通道**：HTTP 回應與 moves(game)
- **預期輸出**：200，moveCount=1，lastMove 在第 1 欄底部，currentMemberId=B，turnNumber=2，已保存 (1,1)
- **必須不變**：game.id 與先手
- **預期 Red**：moveCount=1 但仍輪 A
- **需求依據**：FR-004、FR-005、US1-4

#### BE-10 同手競爭只生效一次

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止同手重複提交多落一顆
- **前置條件**：HTTP 空盤
- **輸入**：A 同時兩次送同一個 operationId、gameId、turnNumber=1、columnNumber=1；再用相同 ID 改送 columnNumber=2
- **觀測通道**：各 HTTP 回應；獨立 moves(game) 首讀，最後再讀一次
- **預期輸出**：前兩份 200 與相同原收據，currentMemberId=B；後一份 409 OPERATION_CONFLICT；兩次讀取皆恰好 (1,1)
- **必須不變**：房局 ID
- **預期 Red**：盤上兩手或重送造成兩次輪替
- **需求依據**：FR-016、SC-003

#### BE-11 錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止錯誤玩家仍可落子
- **前置條件**：HTTP 空盤
- **輸入**：B，turnNumber=1、columnNumber=1，送本房 gameId、新 operationId
- **觀測通道**：命令回應，隨即以獨立連線讀 savedGame、moves，期間無其他操作
- **預期輸出**：409 WRONG_TURN
- **必須不變**：輸入前記錄的棋步、棋盤、手數與終局；棋盤依已保存棋步和先手重建
- **預期 Red**：回 200 且棋步增加 1 筆
- **需求依據**：FR-005、US1-5

#### BE-12 錯誤手數

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止錯誤手數仍可落子
- **前置條件**：HTTP 一手
- **輸入**：B，turnNumber=1、columnNumber=2，送本房 gameId、新 operationId
- **觀測通道**：命令回應，隨即以獨立連線讀 savedGame、moves，期間無其他操作
- **預期輸出**：409 STALE_TURN
- **必須不變**：輸入前記錄的棋步、棋盤、手數與終局；棋盤依已保存棋步和先手重建
- **預期 Red**：回 200 且棋步增加 1 筆
- **需求依據**：FR-005、US1-5

#### BE-13 滿欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿欄仍可落子
- **前置條件**：HTTP 空盤，依序在第 3 欄合法落六手
- **輸入**：A，turnNumber=7、columnNumber=3，送本房 gameId、新 operationId
- **觀測通道**：命令回應，隨即以獨立連線讀 savedGame、moves，期間無其他操作
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：輸入前記錄的棋步、棋盤、手數與終局；棋盤依已保存棋步和先手重建
- **預期 Red**：回 200 且棋步增加 1 筆
- **需求依據**：FR-005、US1-5

#### BE-14 欄號越界

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止欄號越界仍可落子
- **前置條件**：HTTP 空盤
- **輸入**：A，turnNumber=1、columnNumber 各用 0、8（各新案），送本房 gameId、新 operationId
- **觀測通道**：命令回應，隨即以獨立連線讀 savedGame、moves，期間無其他操作
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：輸入前記錄的棋步、棋盤、手數與終局；棋盤依已保存棋步和先手重建
- **預期 Red**：回 200 且棋步增加 1 筆
- **需求依據**：FR-005、US1-5

#### BE-15 房外身分

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止房外身分仍可落子
- **前置條件**：HTTP 空盤
- **輸入**：C，turnNumber=1、columnNumber=1，送本房 gameId、新 operationId
- **觀測通道**：命令回應，隨即以獨立連線讀 savedGame、moves，期間無其他操作
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：輸入前記錄的棋步、棋盤、手數與終局；棋盤依已保存棋步和先手重建
- **預期 Red**：回 200 且棋步增加 1 筆
- **需求依據**：FR-016

#### BE-16 四方向先連四即終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止最後一手連四時棋局仍持續
- **前置條件**：HTTP 空盤，每組棋譜獨立起局
- **輸入**：A、B 依序送本棋局識別、對應手數、欄號及各自新 operationId。直向 `1,2,1,2,1,2,1`；橫向 `1,7,6,6,3,6,4,4,5`；升斜 `3,6,7,3,3,4,4,5,6,6,7,5,5,6,7,7`；降斜 `4,5,3,1,2,3,3,7,4,4,4,6,7,5,1,3`；第 42 手同時滿盤且連四 `1,6,3,7,5,5,7,2,1,5,2,7,1,2,7,5,2,1,7,1,4,1,6,7,5,2,4,5,4,3,2,4,6,3,4,4,3,6,3,6,3,6`
- **觀測通道**：命令回應，隨即以獨立連線讀 savedGame、moves，期間無其他操作
- **預期輸出**：每組末手前皆 in_progress，末手 200、finished、connect_four，winnerMemberId 為最後一手的發起者，turnNumber、currentMemberId 皆 null。首讀保存同一勝方與棋譜
- **必須不變**：先手與原有棋步
- **預期 Red**：最後一手回 in_progress，滿盤連四組回 draw
- **需求依據**：FR-006、US1-6

#### BE-17 滿盤無四才是和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤無連四仍未裁定和局
- **前置條件**：HTTP 空盤
- **輸入**：依序送棋譜各手 `5,1,1,2,4,7,1,7,1,6,6,5,6,5,2,3,7,6,7,7,6,6,4,3,7,4,4,4,4,1,5,3,2,1,5,5,3,2,3,2,3,2`，每手使用本 gameId、當前手數與新 operationId
- **觀測通道**：命令回應，隨即以獨立連線讀 savedGame、moves，期間無其他操作
- **預期輸出**：第 41 手 in_progress；第 42 手 200、finished、draw，winnerMemberId=null，兩個回合欄位皆 null，首讀棋步恰好 42 手
- **必須不變**：已有 41 手原順序
- **預期 Red**：42 手回 in_progress
- **需求依據**：FR-006、US1-6

#### BE-18 終局拒絕再走

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局被後手改寫
- **前置條件**：HTTP 已終局
- **輸入**：B 送本 gameId、turnNumber=8、columnNumber=2、新 operationId
- **觀測通道**：命令回應，隨即以獨立連線讀 savedGame、moves，期間無其他操作
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：輸入前記錄的棋步、棋盤、手數與終局；棋盤依已保存棋步和先手重建
- **預期 Red**：回 200 且增加第 8 手
- **需求依據**：FR-005、FR-016、US1-5

#### BE-19 等候一席離房後清準備並補席

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止等候房釋出席位後仍攜帶舊準備
- **前置條件**：HTTP 雙席等候，A 先按準備
- **輸入**：B 送離房 operationId；首讀 members，C 隨後用舊房碼、暱稱小美、新 operationId 加入
- **觀測通道**：離房回應、首次唯讀 members、加入回應
- **預期輸出**：離房 200；首讀只見 A 且 ready=false；C 入同房 201、雙席為 A 與 C，game=null
- **必須不變**：A 原 memberId
- **預期 Red**：首讀 A 仍 ready=true
- **需求依據**：FR-007、US1-7

#### BE-20 最後一人離開令房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止空房仍能按舊房碼加入
- **前置條件**：A 等候房
- **輸入**：A 送離房 operationId；C 以原房碼與暱稱小美加入
- **觀測通道**：兩個 HTTP 回應與首次 members
- **預期輸出**：A 200，members 為空；C 404 ROOM_NOT_FOUND
- **必須不變**：原離房收據的 roomId 等於原房
- **預期 Red**：C 獲 201
- **需求依據**：FR-007、US1-7

#### FE-01 兩頁建房直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B3／雙頁對局
- **意圖**：防止從邀請到終局的雙頁流程不同步
- **前置條件**：空資料庫與空白頁；先手 A；網路無額外延遲且兩頁前景
- **輸入**：
  1. A 選「線上雙人」，輸入小明，按「建立房間」。
  2. B 選「線上雙人」，輸入小華及 A 頁房碼，按「加入房間」。
  3. A、B 各按「準備」。
  4. 依 A、B、A、B、A、B、A 順序按欄 1、2、1、2、1、2、1，每手等確認和對手更新再送下手。
- **觀測通道**：兩頁房碼、席位、棋盤、手數、結果、欄按鈕；成功落子回應與對手更新的時間差
- **預期輸出**：
  1. A 見房碼與「等待朋友加入」。
  2. 雙方見同房碼和小明、小華兩席。
  3. 雙方見同一空盤且小明先手，僅 A 可操作欄位。
  4. 每手從成功回應起 2 秒內對手見該棋及新回合，前六手只有當前玩家欄位可用；第七手兩頁皆見「小明獲勝」、7 手與鎖盤。
- **必須不變**：同一房碼、席位與已確認棋子位置
- **預期 Red**：第 7 手已回成功，但 B 在 2 秒後仍是 6 手
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到快照不回退

- **類型**：TDD Slice
- **介面／seam**：F2／回合畫面
- **意圖**：防止舊狀態覆蓋新盤
- **前置條件**：雙頁一手，保留舊同步回應；由 B 正常按第 2 欄取得 revision 較高的快照，兩個版號均取自各自回應
- **輸入**：先讓 B 頁收到新快照，緊接著送達同房先前已保留的舊回應，首次畫面讀取前不再完成其他回應
- **觀測通道**：B 的棋盤、手數、回合與欄按鈕
- **預期輸出**：B 仍見 2 手、等待對手落子、欄按鈕停用
- **必須不變**：1、2 欄原棋與 2 手
- **預期 Red**：B 回到 1 手且可落子
- **需求依據**：FR-004、US1-4

#### FE-03 三模式保留與線上樣式

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單與對局畫面
- **意圖**：防止模式選單更新後原模式不能繼續行棋
- **前置條件**：空資料庫與空白頁；各模式獨立開始
- **輸入**：同機雙人連點第 1、2 欄便返回；人機按第 1 欄等待對手走棋再返回；線上以小明、小華建房、加入、準備後在第 1、2 欄各下一手
- **觀測通道**：模式入口、棋子、回合、線上頁面可見配色及字體
- **預期輸出**：同機紅黃手交替；人機可見玩家及電腦回應；線上深藍 #0B1630、紅 #F76472、黃 #FFD15C，系統 sans-serif
- **必須不變**：無，目標狀態於本案建立
- **預期 Red**：同機模式無法完成第二手
- **需求依據**：FR-017、FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-008、FR-009、FR-010、FR-011、FR-013、FR-015、FR-016、SC-004、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-04 驗證

#### DB-05 時鐘正好到期保存作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.assessRooms
- **意圖**：防止兩人同時到期時漏存作廢
- **前置條件**：Store 一手，兩席 T0，各組新房
- **輸入**：各只觸發一次 assessRooms(Clock=T+29.999、T+30、T+30.001)
- **觀測通道**：目標命令返回後且無其他寫入，獨立連線首讀 savedGame(room)、members(room)、moves(game)，並比對命令回傳
- **預期輸出**：29.999 組 in_progress；其餘 void、無勝方
- **必須不變**：仍留席者原最後在線時間、原先手及原棋步
- **預期 Red**：T+30 首讀仍 in_progress
- **需求依據**：FR-010、US2-4

#### DB-06 延後評估沿用首個到期時的勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.assessRooms
- **意圖**：防止延後評估改判已在首個期限生效的勝負
- **前置條件**：Store 期限前提，一手；分組 B 最後在線 T+26、T+26、T+25
- **輸入**：無其他寫入，各只觸發一次 assessRooms，Clock 依次為 T+30、T+56、T+30
- **觀測通道**：目標命令返回後且無其他寫入，獨立連線首讀 savedGame(room)、members(room)、moves(game)，並比對命令回傳
- **預期輸出**：前兩組 timeout、勝方 B；第三組 in_progress、無勝方（B 在 A 到期時剛好暫離）
- **必須不變**：仍留席者原最後在線時間、原先手及原棋步
- **預期 Red**：T+56 改判 void，或 T+25 組提前裁定
- **需求依據**：FR-009、FR-010、US2-4

#### DB-07 A 落子遭拒仍保存已生效逾時

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play
- **意圖**：防止期限拒絕 A 落子時漏存裁定
- **前置條件**：Store 期限前提，空盤，B 最後 T+26；A 是當前玩家
- **輸入**：T+30，由 A 用原 tokenHash、當前 game、turn=1、column=2、新 operationId 與對應 requestHash 呼叫 play
- **觀測通道**：目標命令返回後且無其他寫入，獨立連線首讀 savedGame(room)、members(room)、moves(game)，並比對命令回傳
- **預期輸出**：落子遭拒；首讀 timeout、勝方 B，沒有新增棋步
- **必須不變**：仍留席者原最後在線時間、原先手及原棋步
- **預期 Red**：落子遭拒，首讀仍 in_progress
- **需求依據**：FR-005、FR-010、US2-4

#### DB-08 B 落子遭拒仍保存已生效逾時

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play
- **意圖**：防止期限拒絕 B 落子時漏存裁定
- **前置條件**：Store 期限前提，一手，B 最後 T+26；B 是當前玩家
- **輸入**：T+30，由 B 用原 tokenHash、當前 game、turn=2、column=2、新 operationId 與對應 requestHash 呼叫 play
- **觀測通道**：目標命令返回後且無其他寫入，獨立連線首讀 savedGame(room)、members(room)、moves(game)，並比對命令回傳
- **預期輸出**：落子遭拒；首讀 timeout、勝方 B，沒有新增棋步
- **必須不變**：仍留席者原最後在線時間、原先手及原棋步
- **預期 Red**：落子遭拒，首讀仍 in_progress
- **需求依據**：FR-005、FR-010、US2-4

#### DB-09 原席在時間界線前返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／Store.sync
- **意圖**：防止 A 未到期即失去續局權
- **前置條件**：Store 期限前提，一手，B 最後 T+26
- **輸入**：T+29.999，A 以原 tokenHash 呼叫 sync(room, A tokenHash, Clock)
- **觀測通道**：目標命令返回後且無其他寫入，獨立連線首讀 savedGame(room)、members(room)、moves(game)，並比對命令回傳
- **預期輸出**：回 A 原席及 playing，A lastSeenAt=T+29.999，保存 in_progress
- **必須不變**：B lastSeenAt=T+26、原棋局與棋步
- **預期 Red**：A 返回後得到 timeout
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-10 到期同步不續期

- **類型**：TDD Slice
- **介面／seam**：B3、D3／Store.sync
- **意圖**：防止 A 到期後報到重設期限
- **前置條件**：Store 期限前提，一手，B 最後 T+10
- **輸入**：T+30，由 A 用原 tokenHash 呼叫 sync(room, A tokenHash, Clock)
- **觀測通道**：目標命令返回後且無其他寫入，獨立連線首讀 savedGame(room)、members(room)、moves(game)，並比對命令回傳
- **預期輸出**：回 paused，首讀 in_progress、無勝方
- **必須不變**：仍留席者原最後在線時間、原先手及原棋步
- **預期 Red**：A lastSeenAt 變 T+30
- **需求依據**：FR-010、FR-011、US2-4

#### DB-11 可返回的暫離者同步即裁定勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync
- **意圖**：防止 B 返回後未提交其逾時勝利
- **前置條件**：Store 期限前提，一手，B 最後 T+10；未執行定時評估
- **輸入**：T+31，由 B 用原 tokenHash 呼叫 sync(room, B tokenHash, Clock)
- **觀測通道**：目標命令返回後且無其他寫入，獨立連線首讀 savedGame(room)、members(room)、moves(game)，並比對命令回傳
- **預期輸出**：回終局；首讀 timeout、B 勝
- **必須不變**：A lastSeenAt=T0，原先手與棋步
- **預期 Red**：首讀 in_progress
- **需求依據**：FR-010、US2-4

#### DB-12 暫離者直接離房判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止離房後首次保存結果為 timeout 且 B 勝
- **前置條件**：Store 期限前提，一手，B 最後 T+10；無前置評估或後續報到
- **輸入**：T+31，B 用原 tokenHash、新 operationId、對應 requestHash 與 Clock 呼叫 leave
- **觀測通道**：目標命令返回後且無其他寫入，獨立連線首讀 savedGame(room)、members(room)、moves(game)，並比對命令回傳
- **預期輸出**：保存 resignation、勝方 A；離房成功，首次唯讀成員只剩 A
- **必須不變**：仍留席者原最後在線時間、原先手及原棋步
- **預期 Red**：timeout 且 B 勝
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-13 在線對手離房保留已生效終局

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止離房後首次保存結果為 resignation 且 A 勝
- **前置條件**：Store 期限前提，一手，B 最後 T+26；無前置評估或後續報到
- **輸入**：T+30，B 用原 tokenHash、新 operationId、對應 requestHash 與 Clock 呼叫 leave
- **觀測通道**：目標命令返回後且無其他寫入，獨立連線首讀 savedGame(room)、members(room)、moves(game)，並比對命令回傳
- **預期輸出**：保存 timeout、勝方 B；離房成功，首次唯讀成員只剩 A
- **必須不變**：仍留席者原最後在線時間、原先手及原棋步
- **預期 Red**：resignation 且 A 勝
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-14 到期者離房遭拒仍要保存裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止離房後首次保存結果為 拒絕離房但仍 in_progress
- **前置條件**：Store 期限前提，一手，B 最後 T+26；無前置評估或後續報到
- **輸入**：T+30，A 用原 tokenHash、新 operationId、對應 requestHash 與 Clock 呼叫 leave
- **觀測通道**：目標命令返回後且無其他寫入，獨立連線首讀 savedGame(room)、members(room)、moves(game)，並比對命令回傳
- **預期輸出**：保存 timeout、勝方 B；拒絕離房且保持兩席
- **必須不變**：仍留席者原最後在線時間、原先手及原棋步
- **預期 Red**：拒絕離房但仍 in_progress
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-15 到期的落子重播保存裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`、`moves`
- **意圖**：防止重播已成功的落子時略過期限前應保存的裁定
- **前置條件**：Store 期限前提，一手，B 最後 T+26；保留 A 於 T0 落第 1 手、第 1 欄的回傳收據。
- **輸入**：T+30，A 以原 tokenHash、operationId、requestHash、game、turn=1、column=1 再呼叫 play。
- **觀測通道**：回傳的原收據；在沒有排程、其他請求或同步的環境，用獨立連線立即首讀 savedGame，再讀 moves 與 members。
- **預期輸出**：原收據的 gameId、move、outcomeCode 與原值相同；首次 savedGame 已保存 timeout、勝方 B。
- **必須不變**：棋步清單只有原 (1,1)，A lastSeenAt=T0，B lastSeenAt=T+26。
- **預期 Red**：取回原收據，但 savedGame 首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016

#### BE-21 暫離門檻阻止當前玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止 A 已暫離時 B 仍可落子
- **前置條件**：HTTP 一手，A 最後 T0，T+4 只由 B 同步；各組新房
- **輸入**：T+4.999、T+5、T+5.001 分別由 B 嘗試第 2 手第 2 欄，帶本 gameId、新 operationId
- **觀測通道**：HTTP 回應；其他同步、重送或命令前，首讀 savedGame、moves、members
- **預期輸出**：4.999 組 200 且保存第 2 手；另兩組 409 GAME_PAUSED、仍 1 手
- **必須不變**：原棋局、原棋步與留席者最後在線時間
- **預期 Red**：T+5 回 200 且保存第 2 手
- **需求依據**：FR-009、FR-010、US2-2

#### BE-22 服務重啟後原席回到棋局

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止服務重新啟動後原席遺失已確認棋步
- **前置條件**：HTTP 期限前提，一手，B 最後 T+26；保存重啟前快照
- **輸入**：T+27 停止並重啟連同一資料庫的服務；T+29.999 A 用原 Bearer 同步
- **觀測通道**：重啟前快照、重啟後 A 首次同步回應
- **預期輸出**：200、原 room.id、youMemberId=A、canAct=true、playing
- **必須不變**：原 game.id、盤面、手數和 B 的當前回合
- **預期 Red**：原憑證返回時盤面變成空盤
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-23 房碼不能接管原席

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止持有房碼的訪客取回他人席位
- **前置條件**：HTTP 一手，C 有房碼與已知 roomId
- **輸入**：C 以自己 Bearer 向房間同步
- **觀測通道**：回應與唯讀 members、savedGame
- **預期輸出**：403 ROOM_FORBIDDEN、無房間或棋步揭露
- **必須不變**：A、B 最後在線與棋局資料
- **預期 Red**：C 得 200 且取得 A 的 youMemberId
- **需求依據**：FR-011、FR-016、US2-3

#### BE-24 正常離房保存認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止正在行棋者離開後未提交認輸
- **前置條件**：HTTP 一手，兩席 T0
- **輸入**：T+1 B 送離房 operationId，完成首次唯讀驗證後重送同請求
- **觀測通道**：HTTP 回應；其他同步、重送或命令前，首讀 savedGame、moves、members；重送回應
- **預期輸出**：首回 200，首讀 resignation、A 勝，B 已離；重播 200、原收據、room=null
- **必須不變**：原棋局、原棋步與留席者最後在線時間
- **預期 Red**：首回 200，首讀仍 in_progress
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### BE-25 逾期落子 HTTP 回應

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止拒絕逾期落子時沒有應有終局
- **前置條件**：HTTP 期限前提，B 最後 T+26；第 1 組空盤，輪 A；第 2 組一手，輪 B
- **輸入**：T+30，兩組各由當前玩家送正確手數、gameId、第 2 欄及新 operationId
- **觀測通道**：HTTP 回應；其他同步、重送或命令前，首讀 savedGame、moves、members
- **預期輸出**：A 回 403 RECONNECT_EXPIRED，B 回 409 GAME_FINISHED；各組首讀 timeout、B 勝；保存歸因對應 DB-07、DB-08
- **必須不變**：原棋局、原棋步與留席者最後在線時間
- **預期 Red**：拒絕落子但首讀仍 in_progress
- **需求依據**：FR-005、FR-010、US2-4

#### BE-26 逾期離房 HTTP 回應

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止離房覆寫期限生效時應有的裁定
- **前置條件**：HTTP 期限前提，一手；各組獨立設 B 最後 T+26、T+26、T+10；A 最後 T0
- **輸入**：前兩組 T+30 分別由 A、B 嘗試離房；末組 T+31 由 B 直接離房；均用新 operationId
- **觀測通道**：HTTP 回應；其他同步、重送或命令前，首讀 savedGame、moves、members
- **預期輸出**：A 回 403 RECONNECT_EXPIRED，未退出；B 兩組均 200，退出。前兩組 timeout、B 勝，末組 resignation、A 勝；保存歸因對應 DB-12、DB-13、DB-14
- **必須不變**：原棋局、原棋步與留席者最後在線時間
- **預期 Red**：末組首讀 timeout 且 B 勝
- **需求依據**：FR-008、FR-010、US2-4

#### BE-27 到期重播取得原收據與當前裁定

- **類型**：TDD Slice
- **介面／seam**：B1、B2／原建房、加入、準備或落子 POST
- **意圖**：防止到期重播恢復資格或漏存已生效裁定
- **前置條件**：HTTP 期限前提；建房、準備、落子組的 A 到期，B 最後 T+26；加入組是 B 到期，A 在 T+26 同步。各組保存該操作者首次成功 body 與收據
- **輸入**：T+30 到期原操作者以原 Bearer、原路由、原 operationId 和 body 重送
- **觀測通道**：HTTP 回應；其他同步、重送或命令前，首讀 savedGame、moves、members
- **預期輸出**：各組取得原 201 或 200 及原收據，room.status=finished、canAct=false、messages=[]；首讀 timeout，勝方為仍在線的另一席
- **必須不變**：所有原席、棋步及 lastSeenAt
- **預期 Red**：回原收據，但首讀仍 in_progress 或逾期席 lastSeenAt 變 T+30
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-28 到期同步不重設期限或改判

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止到期返回重設資格
- **前置條件**：HTTP 期限前提，一手；第一房 B 最後 T+10；第二房 B 最後 T+26
- **輸入**：第一房 T+30 A 首次返回，T+31 B 返回；第二房不報到，T+56 由 A 以原 Bearer 首次返回
- **觀測通道**：各步 HTTP 回應，第一房 A 返回後及各次裁定後首讀 savedGame、members
- **預期輸出**：第一房 A 200 paused、canAct=false、messages=[]；接著 B 200 finished、timeout、B 勝。第二房 A 200 finished、timeout、B 勝（依 T+30 上的在線狀態）；原席均未被替換。歸因對應 DB-06、DB-10、DB-11
- **必須不變**：已確認棋步與 A 的最後在線時間
- **預期 Red**：第一房 A 返回呈 playing 或第二房改判 void
- **需求依據**：FR-010、FR-011、FR-013、FR-016、US2-4

#### FE-04 一手後斷線、重整與逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／雙頁斷線到續局
- **意圖**：防止期限內重整遺失原盤面
- **前置條件**：兩間獨立「雙頁一手」房，A 最後 T0，B 持續同步；環境段「時間」
- **輸入**：
  1. 兩房隔離 A 的網路，推進業務時間到 T+5。
  2. 第一房 T+20 恢復 A 網路並重整原頁，B 維持在線。
  3. 第二房 A 維持離線，到 T+30；B 最後同步落在 T+26 到 T+29。
  4. 恢復第二房 A 網路，重整原頁。
- **觀測通道**：兩房兩頁的狀態、座位、盤面、手數與可操作欄位
- **預期輸出**：
  1. 兩房 B 均見「等待重連」，一手盤面保留，欄位停用。
  2. A 回原房原席，兩頁都見 1 手及只允許 B 落子。
  3. B 看到自己勝、對手重連已逾時，欄位停用。
  4. A 看到相同裁定，原盤及鎖盤保留。
- **必須不變**：原席位與一手盤面
- **預期 Red**：第一房 A 重整後回到模式選單或拿到空盤
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-05 離房後顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F2、F3／離房確認與結果
- **意圖**：防止離房判認輸後畫面未更新
- **前置條件**：雙頁一手
- **輸入**：B 點「離開房間」，確認「離開將判為認輸」
- **觀測通道**：A 頁結果文字、棋盤與欄位
- **預期輸出**：A 見小明獲勝、小華認輸，欄位全部停用
- **必須不變**：原有一手
- **預期 Red**：A 仍顯示等待對手落子
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-06 驗證

#### BE-29 發訊者、保存及次序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止同房讀回的訊息次序或發訊者錯亂
- **前置條件**：HTTP 一手
- **輸入**：T+1 A POST messageText=你好；T+2 B POST messageText=開始吧，均用新 operationId；A、B 讀清單
- **觀測通道**：成功後立即由合法房內者 GET /api/online/rooms/{roomId}/messages，另讀 savedGame、moves、members
- **預期輸出**：兩份 200 收據分別指序號 1、2；兩份清單同樣恰好 (1,小明,你好)、(2,小華,開始吧)
- **必須不變**：已確認棋步、輪替與兩席最後在線時間
- **預期 Red**：B 讀到反序或錯誤暱稱
- **需求依據**：FR-010、FR-012、FR-015、SC-005、US3-1

#### BE-30 Unicode 上限含 100 碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止依 UTF-16 長度錯拒合法訊息
- **前置條件**：HTTP 有兩則訊息，每組重新建房
- **輸入**：A 用新 operationId 分組送『😀』、99 個『😀』、100 個『😀』
- **觀測通道**：成功後立即由合法房內者 GET /api/online/rooms/{roomId}/messages，另讀 savedGame、moves、members
- **預期輸出**：每組 200 且恰新增原字串第 3 筆
- **必須不變**：已確認棋步、輪替與兩席最後在線時間
- **預期 Red**：100 碼位組被拒絕
- **需求依據**：FR-012、FR-013

#### BE-31 拒絕純空白

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止不合規訊息進入清單
- **前置條件**：HTTP 有兩則訊息
- **輸入**：A 用新 operationId 送 messageText=兩個 ASCII 空格
- **觀測通道**：成功後立即由合法房內者 GET /api/online/rooms/{roomId}/messages，另讀 savedGame、moves、members
- **預期輸出**：400 MESSAGE_BLANK，message 說明原因
- **必須不變**：清單保持原兩則與順序；已確認棋步、輪替與兩席最後在線時間
- **預期 Red**：回 400 但清單多出一則
- **需求依據**：FR-013、US3-2

#### BE-32 拒絕 101 碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止不合規訊息進入清單
- **前置條件**：HTTP 有兩則訊息
- **輸入**：A 用新 operationId 送 messageText=101 個『好』
- **觀測通道**：成功後立即由合法房內者 GET /api/online/rooms/{roomId}/messages，另讀 savedGame、moves、members
- **預期輸出**：400 MESSAGE_TOO_LONG，message 說明原因
- **必須不變**：清單保持原兩則與順序；已確認棋步、輪替與兩席最後在線時間
- **預期 Red**：回 400 但清單多出一則
- **需求依據**：FR-013、US3-2

#### BE-33 房外訪客無讀權

- **類型**：TDD Slice
- **介面／seam**：B4、D4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止知道房碼的訪客讀到訊息
- **前置條件**：HTTP 有兩則訊息，C 持房碼且知道 roomId
- **輸入**：C 以自己 Bearer 讀取清單
- **觀測通道**：HTTP 回應；A 隨即 GET 同房清單
- **預期輸出**：C 403 ROOM_FORBIDDEN，無訊息資料；A 仍可取回兩則
- **必須不變**：原兩則及順序
- **預期 Red**：C 得 200 或錯誤 body 含任一訊息
- **需求依據**：FR-013、SC-005、US3-2

#### BE-34 房外訪客無寫權

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止房外發訊寫入有效房
- **前置條件**：HTTP 有兩則訊息，C 持房碼且知道 roomId
- **輸入**：C 以自己 Bearer 送 messageText=插隊、新 operationId
- **觀測通道**：成功後立即由合法房內者 GET /api/online/rooms/{roomId}/messages，另讀 savedGame、moves、members
- **預期輸出**：403 ROOM_FORBIDDEN，不揭露任何訊息
- **必須不變**：原兩則及順序；已確認棋步、輪替與兩席最後在線時間
- **預期 Red**：回 403 但清單多出「插隊」
- **需求依據**：FR-013、SC-005、US3-2

#### BE-35 到期者新發訊遭拒且應存裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止到期新發訊遭拒卻漏存已生效終局
- **前置條件**：HTTP 有兩則訊息；訊息在 T0 發送。B 在 T+26 同步，A 最後 T0；完成前提後停止其他發訊、同步與離房
- **輸入**：T+30 A 用新 operationId 送 messageText=最後一則
- **觀測通道**：HTTP 回應；立即獨立首讀 savedGame、members、moves；B 用 GET 讀清單，無寫入或同步
- **預期輸出**：403 RECONNECT_EXPIRED，首讀 result=timeout、B 勝；B 只見原兩則
- **必須不變**：原訊息順序、棋步、兩席 lastSeenAt
- **預期 Red**：回 403 但首讀仍 in_progress，或 B 讀到第三則
- **需求依據**：FR-010、FR-013、FR-016

#### BE-36 到期者讀訊息遭拒

- **類型**：TDD Slice
- **介面／seam**：B4、D4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止到期者查清單取得既有訊息
- **前置條件**：HTTP 有兩則訊息，均於 T0 發送；B 在 T+26 同步，停止背景以外的客戶端寫入
- **輸入**：T+30，A 用原 Bearer GET 清單
- **觀測通道**：A 回應、members 和 moves 首讀，B GET 對照
- **預期輸出**：A 403 ROOM_FORBIDDEN、不含原訊息；B 200 依序讀原兩則
- **必須不變**：已確認棋步、輪替與兩席最後在線時間
- **預期 Red**：A 403 回應含「你好」
- **需求依據**：FR-010、FR-013、SC-005

#### BE-37 到期重播聊天取得原收據

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止到期重播錯誤重新發訊或洩露訊息清單
- **前置條件**：HTTP 有兩則訊息，於 T0 發送；保存 A 的『你好』成功收據及原 body；分組 B 最後在線 T+26 或 T+10
- **輸入**：各組 T+30，A 用原 Bearer 及原 operationId 重播『你好』
- **觀測通道**：HTTP、首讀 savedGame、members、moves；B 以 GET 唯讀原清單
- **預期輸出**：兩組原 200 及原收據含序號 1 與『你好』、room.canAct=false、room.messages=[]；T+26 組 finished 且首讀 timeout、B 勝；T+10 組 paused 且首讀 in_progress；B 只見原兩則
- **必須不變**：原順序、棋步及兩席 lastSeenAt
- **預期 Red**：回原收據但快照洩露第二則，或終局組首讀仍 in_progress
- **需求依據**：FR-010、FR-013、FR-016

#### BE-38 未到期的暫離者發訊不當成報到

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止暫離但可發訊的 B 刷新在線並提前裁定自己勝利
- **前置條件**：HTTP 有兩則訊息，均於 T0 發送；B 在 T+10 同步。A 到期時 B 仍暫離；其後不再同步
- **輸入**：T+31 B 送 messageText=還在、新 operationId
- **觀測通道**：HTTP；隨即首讀 savedGame、members、moves；以 B GET 清單
- **預期輸出**：200 且序號 3，room.status=paused，首讀 in_progress、無勝方；GET 原兩則後接『還在』
- **必須不變**：A T0、B T+10、棋步與輪替
- **預期 Red**：B lastSeenAt 變 T+31，或已判 B 勝
- **需求依據**：FR-010、FR-012、FR-016

#### BE-39 聊天重送只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止同一訊息重送多寫一筆
- **前置條件**：HTTP 有兩則訊息
- **輸入**：T+1 A 同時兩次送 messageText=再來、新且相同 operationId
- **觀測通道**：成功後立即由合法房內者 GET /api/online/rooms/{roomId}/messages，另讀 savedGame、moves、members
- **預期輸出**：兩個 200 均回同一收據、序號 3；清單恰好新增一筆『再來』
- **必須不變**：已確認棋步、輪替與兩席最後在線時間
- **預期 Red**：清單出現兩則『再來』
- **需求依據**：FR-012、FR-016

#### BE-40 同一資料庫重啟後恢復聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止重啟後遺失原訊息及順序
- **前置條件**：HTTP 有兩則訊息，於 T0 發送；先保存兩席讀到的清單
- **輸入**：T+1 停止服務並以原容器重啟；T+2 A、B 用原 Bearer GET
- **觀測通道**：兩席 HTTP 及 savedGame、members 首讀
- **預期輸出**：兩份 200 的清單逐項等於重啟前
- **必須不變**：已確認棋步、輪替與兩席最後在線時間
- **預期 Red**：重啟後清單為空
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### FE-06 雙方聊天、重整與訪客對照

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4／雙頁聊天及房外讀寫
- **意圖**：防止聊天室重整後遺失相同順序及存取隔離
- **前置條件**：雙頁一手，C 獨立頁且有房碼、無房內席位
- **輸入**：
  1. A 於聊天輸入並傳送「<b>將軍</b>」。
  2. B 讀到後再傳送「下一手」。
  3. A 在期限內重整原頁。
  4. C 從獨立頁以房碼嘗試加入已開局的房，以其獨立身分嘗試讀寫該房訊息（messageText=插隊）。
- **觀測通道**：兩房內頁聊天列、畫面節點、席位、回合；C 頁及其 GET／POST 回應
- **預期輸出**：
  1. 兩房內頁讀到小明及原字串，DOM 文字節點無 b 子元素。
  2. 兩頁依序見小明的原字串及小華的「下一手」。
  3. A 回原席，仍以原發訊者和順序看到這兩則。
  4. C 無席位、看見 0 則，讀寫皆 403 ROOM_FORBIDDEN，原兩頁維持兩則。
- **必須不變**：原棋盤及 B 的當前回合
- **預期 Red**：A 重整後兩則訊息的順序顛倒
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-07 聊天無效草稿保留

- **類型**：TDD Slice
- **介面／seam**：F4／聊天表單
- **意圖**：防止拒絕空白或超長草稿後清除原內容
- **前置條件**：雙頁一手；A 傳送「你好」且 B 已看到
- **輸入**：A 分別嘗試傳送兩個 ASCII 空格與 101 個『好』
- **觀測通道**：A 聊天輸入與兩頁清單
- **預期輸出**：各見「請輸入訊息」、「訊息最多 100 字」
- **必須不變**：送出前的草稿與單一訊息清單
- **預期 Red**：顯示錯誤時草稿被清空
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機前景雙頁在確認成功後 2 秒內同步棋步和回合 | Acceptance Journey 逐手斷言 | FE-01 | 每手硬門檻，可一次 red → green，無統計比例需求 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-04、BE-05 |
| FR-003 | US1 | DB-02、BE-06、BE-07、BE-08、FE-01 |
| FR-004 | US1 | BE-08、BE-09、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-03、BE-09、BE-11、BE-12、BE-13、BE-14、BE-18、DB-07、DB-08、BE-25 |
| FR-006 | US1 | BE-16、BE-17、FE-01 |
| FR-007 | US1 | BE-19、BE-20 |
| FR-008 | US2 | DB-12、DB-13、DB-14、BE-24、BE-26、FE-05 |
| FR-009 | US2 | DB-06、BE-21、FE-04 |
| FR-010 | US1、US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、BE-21、BE-22、BE-24、BE-25、BE-26、BE-27、BE-28、FE-04、BE-29、BE-35、BE-36、BE-37、BE-38 |
| FR-011 | US1、US2 | DB-04、DB-09、DB-10、BE-22、BE-23、BE-28、FE-04 |
| FR-012 | US3 | BE-29、BE-30、BE-38、BE-39、BE-40、FE-06 |
| FR-013 | US2、US3 | BE-27、BE-28、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、FE-06、FE-07 |
| FR-014 | US3 | FE-06 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-09、BE-22、FE-04、BE-29、BE-40、FE-06 |
| FR-016 | US1、US2、US3 | BE-02、BE-04、BE-07、BE-10、BE-15、BE-18、DB-12、DB-13、DB-14、DB-15、BE-23、BE-24、BE-27、BE-28、BE-35、BE-37、BE-38、BE-39 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-03 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-10 |
| SC-004 | US2、US3 | BE-22、FE-04、BE-40、FE-06 |
| SC-005 | US3 | BE-29、BE-33、BE-34、BE-36、FE-06 |

FR-009、FR-010、FR-016 的時點、交易與競爭主要在後端控制，畫面驗證可見狀態。FR-017、FR-018、NFR-001、SC-001、SC-002 由瀏覽器驗證，依賴模式、視覺或雙頁時間。SC-003 在後端識別同一操作及一次提交，瀏覽器旅程驗證一般行棋。聊天授權走 HTTP，畫面驗證純文字呈現與隔離。

## 風險與未涵蓋

- **HTTP 寫入歸因**：排程在參考環境的 online profile 每秒觸發，時鐘可控不代表排程可控。HTTP 案可驗狀態碼、原收據、快照與首次唯讀保存值。若排程先寫入，無法單憑這些觀測證明該請求本身完成裁定。獨立 Store 案補到各自同角色、同前提的保存效果，接線依然由 HTTP 案保護。
- **聊天／重播與排程**：目前缺聊天 Store、原收據的獨立公開查詢、端點停排程或可取得寫入者的證據。對逾期 POST messages、到期重播，先讀 savedGame／members 與 GET messages 可辨識漏存、續期及內容洩露，無法排除排程補寫。HTTP 請求與最後一手／排程真正重疊時，除已控制的順序外，無法聲稱已驗證先後。實際定時排程是否啟用、接線及週期需有執行證據；直接 assessRooms 僅驗定時入口的業務效果。
- **交易失敗**：現有資料有交易約束，欠缺可獨立觸發指定中斷點的公開能力；目前驗證可見提交、重試及競爭結果，中途寫入失敗的逐點回滾仍待觀測能力。
- **前端條件**：FE-02 需要能控制兩個有效回應先後，FE-04 需要業務時鐘與瀏覽器斷線控制接線。NFR 量測限兩個目標頁均為前景的本機環境，既有模式以入口與可行棋為驗收，進階電腦策略缺少可核對的行為來源。所有案例均為規劃。
- **離席者在線時間**：DB-12 的認輸與勝方可首讀分辨。公開 members 只讀在席成員，若離開回傳也沒有 B 的最後在線欄位，無法直接讀回已離席 B 的歷史時間。
- **等待與逾時的獨立取證**：幾組 HTTP 對照的第一次資料庫讀取發生在收到回應後，無法排除排程在回應與首讀之間提交；回應所攜快照可直接驗證該回應的內容。
