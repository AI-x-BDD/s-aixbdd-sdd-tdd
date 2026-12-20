# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[spec.md](project/specs/001-connect-four-online/spec.md)、[plan.md](project/specs/001-connect-four-online/plan.md)、[techstack.md](project/specs/001-connect-four-online/techstack.md)、[research.md](project/specs/001-connect-four-online/research.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[DBML](project/specs/001-connect-four-online/data/data-model.dbml)、[UI 規劃](project/specs/001-connect-four-online/ui/plan.md) 及 [專案參考](project/reference/connect-four/backend/)。
- **不納入**：
  - 對戰技能依使用者決定排除。
  - 公開配對、會員、排行榜、線上再戰與單方重開、跨裝置接管與歷史對局清單依 spec 的首版範圍排除。FR、NFR 與 SC 編號全部配置案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

無相依關係的故事依 spec.md 的優先序排列。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建房、開局、落子及基礎同步建立存取與雙頁 Fixture。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 以已確認的一手驗證離線、續局和裁定。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用原房原局、原頁續接及期限前後，驗證聊天內容與不更新在線。 |

- 先以公開 Store 驗保存，接著驗 REST 整合，再以雙頁驗使用者看得到的狀態。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O1、O3、O5、§4–5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O2、§2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot、info.description | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom、RoomSnapshot、info.description | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages、MessageList、info.description | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership、online_operation_receipts | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game、online_moves、online_games | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence、online_room_presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages、online_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、MySQL 8.4 Testcontainers，Maven verify；Store 和 REST 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 雙頁，Vite 與實際後端 | `npm --prefix connect-four/frontend run test:e2e` |

- 測試命令來自 research §4；實作與執行時再查證環境及指令。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端與資料存取

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`members`（research §3–4；遷移及 Store 接通後） | D1 | US1 | 席位與準備未提交，既有收據重做 | Bearer 解析與畫面 |
| `OnlineRoomStore.play`、`savedGame`（research §3–4；Store 與棋步可寫後） | D2 | US1、US2 | 重送棋步、裁定未提交 | HTTP 狀態或先手呈現 |
| `OnlineRoomStore.sync`、`leave`、`assessRooms`、`members`（research §3–4；在線資料和 Store 可寫後） | D1、D2、D3 | US2、US3 | 最後在線誤寫、逾時裁定未保存 | 定時接線、HTTP 身分驗證 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready`（合約 B1 接通後） | B1 | US1 | 房碼、有效席、準備與重送的外部效果 | 瀏覽器錯誤提示 |
| `POST /api/online/rooms/{roomId}/moves`（合約 B2 接通後） | B2 | US1、US2 | 授權、重力、回合與終局 | 顯示舊回應、背景評估歸因 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave`（合約 B3 接通後） | B3 | US1、US2、US3 | 原席恢復、拒絕房外、離開效果 | 不能以 sync 當唯讀；併發背景寫入可能遮蔽提交者 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`（合約 B4 接通後） | B4、D4 | US3 | 排序、字幕原文、長度及權限，恢復時讀回保存內容 | 缺公開 D4 存取宣告，不能直接識別聊天交易內部寫入者 |


### 期限與終局的公開邊界比較

同一業務時間的角色依請求前的最後在線判定。以下全部使用原席憑證或該席在 Store 的 tokenHash，行棋者須輪到本人。各子例從新房開始；除明列的 T+20 秒或 T+26 秒前置同步外，推進至測試時點後只執行目標操作。HTTP 組保留真 Bearer、路由、錯誤、回應和後續畫面。Store 組從空的已遷移資料庫、獨立連線和指定時鐘建立，啟動線上應用作遷移時尚無房；關閉應用後才建房。提交後第一個資料庫觀測用另一連線的公開 SELECT 讀取，期間只保留一個寫入者。能力來源為 research §3–4、Store 宣告及讀取摘錄、定時參考與測試環境宣告。

| 情境與案例 | 可執行同一業務操作的候選與選用 | 其他會改寫結果的候選及首次觀測限制 |
| --- | --- | --- |
| 合法的當前玩家在 5 秒前後落子或於暫停後遭拒（DB-05、DB-08、DB-09、BE-27） | HTTP moves、Service.play、Store.play。Store 可使用同一原席 tokenHash、正確棋局與輪次，固定最後在線，在一次操作後讀棋步與在線時間。 | sync 可以刷新任一未到期原席，暫停時可能在取證前恢復；定時只可暫停，不能加棋或續期。HTTP 暫停畫面與第一個落子拒絕仍由 BE-27／FE-08 檢查。 |
| 到期者仍輪到本人，對手在線／暫離未到期／同時到期；反向由在線或暫離未到期的當前席落子（DB-10、BE-31–BE-35） | 同三個行棋入口。DB-10 對五個角色時序獨立執行 Store.play，證明該邊界的 timeout、void 或維持無勝方與原棋步。 | assessRooms、另一席同步、同房後續 play/leave/sendMessage 都可能先做期限裁定。同步也可能改變誰在線；晚到的有效認輸可另產生終局。首次 savedGame 可驗裁定及棋步，members 驗在線；等待組無房況唯讀。 |
| 雙在線或暫離未到期者認輸；到期者遇在線／暫離未到期／同時到期；反向由在線或暫離未到期席離開（DB-11、BE-28–BE-29、BE-36–BE-40） | HTTP leave、Service.leave、Store.leave。DB-11 保留原身分、資格及 Clock，首讀核對裁定、有效席及留席時間。BE-28 另檢查原收據重送；BE-28／29 發生在 30 秒前，排程無法補寫認輸，這兩個基準直接用既有 HTTP 案歸因。 | assessRooms 或其他命令可先完成 timeout/void，不能釋放發起者席位或認輸。對手同步可移轉等待的狀態，故隔離。members 只回仍佔用有效席者；離房者時間無法在離開後從中讀回。 |
| 到期者同步遇在線／暫離未到期／同時到期；反向由在線或暫離未到期席同步；已等待後返回或另一席也到期（DB-06、DB-12、DB-14、BE-41–BE-47） | HTTP sync、Service.sync、Store.sync。DB-12 以原席 tokenHash 與 Clock 逐列驗首讀；返回者未滿期限的分支驗其續期，過期者的兩席時間保持原值。 | assessRooms 不續期；靜止時可補寫 timeout/void。其他命令也可補寫；另一個 sync 還會改變最後在線。等待時從 sync 自己的公開回傳看 paused，SELECT 只證明無勝方及其他保存值。BE-46／46 保留跨請求流程。 |
| 定時評估先完成或重評既有終局（DB-07、DB-13） | 定時參考在 online 每 1000 毫秒呼叫 Service.assessRooms，Store.assessRooms 在無線上 context 時可直接用給定 Clock 執行。依 plan B3 預期走同一業務交易；實際排程呼叫仍待接線驗證。 | HTTP sync 會續期，其他命令有各自的授權與業務效果。首讀可驗 timeout/void；缺房況唯讀時，無法證明純定時首次保存 paused。 |
| 發訊息的五個期限角色（BE-61–BE-65） | 合約 POST messages 是唯一可確認的對等入口。原席 GET 能確認訊息及順序，DB SELECT 先取棋局與在線。 | 排程、sync、play、leave 仍可補寫裁定。這些入口無發訊者、原字串、序號與訊息收據的同筆提交；沒有公開聊天 Service／Store 宣告或 HTTP 排程隔離，故逐角色保留整合效果，裁定寫入者未證明。 |
| 連四與認輸先後、已確認連四再遇期限（BE-48–BE-50、DB-13） | moves/play 與 leave 各有 HTTP、Service 及 Store；BE-49／49 保持業務時鐘在 T，前一請求回應後即用 savedGame 確認提交才送下一請求，已能判定順序。BE-48 在同一終局跨到期做原席同步；DB-13 只對定時重評取證。 | T 時沒有到期可供背景補判，且無其他用戶及請求。鎖內真重疊的順序仍缺控制；不以同時送出推定先後。 |
| 新舊回應與重送（FE-02、BE-26、BE-58） | 所有回應的畫面入口可收同房 revision；只交付指定兩份回應，排除較新輪詢修復。HTTP 原操作重送回原收據；獨立先讀已提交的棋步或訊息，再驗重送。 | sync/read 不重送原操作；sync 會續期。Store.play 可驗收據及棋步但缺 HTTP 現況映射；只有公開 HTTP 可重送 chat。 |

上述表中的 Service 候選接受 Bearer，但公開資料未提供可確立時鐘、排程隔離及持久化接線的完整建構方式；Service 的 room 欄位也不等同 OpenAPI。Store 仍需交付其命令層的實際交易效果；直接呼叫跳過 HTTP/Bearer 解析。OnlineRoom.evaluate/checkIn 可比較原時序的狀態計算，play/resign 可看記憶體棋局；snapshot、away、expired 只觀測或計算。它們無原席憑證檢查及交易提交，不能替代上述命令。OnlineRoom.finish 直接提供裁定，createGame/addMove 直接造棋局或棋步，registerRoom/createRoom/joinRoom/addMember/ready 只建立資格或準備，均不能作同一命令的替代入口。savedGame/members/moves 是唯讀證據，GET messages 只讀訊息。瀏覽器是整合入口，前景輪詢下不能單以最後畫面判定寫入者。

### 畫面

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| 「線上雙人」到等候、準備、既有模式（UI O1/O5 實作後） | F1 | US1 | 同房顯示、模式、房碼與操作 | 准入執行緒是否重疊 |
| 棋盤欄、回合、確認及結果（UI O2 與同步接通後） | F2 | US1 | 雙頁一致、延遲、破壞舊快照順序 | SQL 交易內部次序 |
| 離開確認、等待重連、原頁重整（UI O3 與 B3 接通後） | F3 | US2 | 重連、逾時與認輸呈現 | 由哪個寫入者最早完成裁定 |
| 聊天輸入、清單與房外限制（UI O4、B4 接通後） | F4 | US3 | 文字、草稿、順序及原頁重整 | 序號分配使用何種鎖 |


## 測試資料與環境

### 環境

- **資料庫**：MySQL 8.4 Testcontainers，connect_four_test，以已套用遷移的獨立資料庫開始每個案例及參數子例。服務重啟案只停應用，沿用同一資料庫。
- **資料存取**：依 research §3–4，使用已遷移且獨立的 JDBC 連線。需要單一寫入者時，在新資料庫完成遷移後關閉線上應用才建房；每次命令後從另一連線先讀。Store 固定以 20000000-0000-4000-8000-000000000001、20000000-0000-4000-8000-000000000011、20000000-0000-4000-8000-000000000012 作 R、M1、M2。H1、H2 為 32 位元組，前 31 個位元組皆為 00、末位元組分別為 01、02。Store 的 O1 至 O9 為 20000000-0000-4000-8000-00000000010n（n 依序 1 至 9）；Q1 至 Q9 為各命令的 32 位元組固定摘要，前 31 個位元組皆為 00、末位元組依序為 01 至 09；Store 重送沿用原摘要。HTTP 案中的識別皆取回應。
- **HTTP**：後端整合啟用 online；使用測試服務回報的實際埠、獨立 HTTP 連線。A、B、X 為隔離的測試用高熵分頁憑證，分別對應小明、小華、小美，只放 Authorization。C、R、G、M1、M2 的字樣是要以實際回傳代入的值。新操作使用明列 operationId；未特別標記的棋譜逐手以新的 UUID，尾碼用 100 加手數，照每步的當前身分送出。
- **時間**：T = 2026-12-13T00:00:00Z。未指定時鐘推進的整合案例保持 T；微秒精度。5 秒與 30 秒均含門檻。斷線情境以時鐘與明示的同步時點安排，不用實際睡眠替代。建立與準備全在 T；在計時案例推進時鐘前，先由公開 members(R) 確認兩席的 lastSeenAt 皆為 T。後續只在案例列出的時點同步。
- **先手**：HTTP 與雙頁依參考中的固定抽籤來源指定小明；Store.ready 用公開的先手來源，0 為小明、1 為小華，DB-03 的獨立子例驗兩種先手。在應用接線後核對固定來源確實生效。
- **雙頁**：Vite 5194 與隔離後端 8194，Playwright Chromium 開啟各自獨立 BrowserContext；每例使用乾淨資料庫與新頁面。FR-017 的起點為模式選單。
- **斷線**：指定頁面的網路隔離可保持原分頁身分；用公開同步請求及其結果確認最後在線基準，控制伺服器業務時鐘。斷線案以回應與畫面事件判定何時讀取。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 存取等候房 | R、M1、小明、紅席、K7M4PX，時間 T | 以 `OnlineRoomStore.registerRoom(R,"K7M4PX",M1,"小明",H1,O1,Q1,T)` 建房。 | US1 DB-01 之後 |
| 存取雙人房 | 小明與小華，初始準備皆 false | 「存取等候房」由 `OnlineRoomStore.joinRoom("K7M4PX",M2,"小華",H2,O2,Q2,T)` 加入。 | US1 DB-02 之後 |
| 存取空局 | 小明先手；G 取雙方準備後公開的棋局識別 | 「存取雙人房」依序 `OnlineRoomStore.ready(R,H1,O3,Q3,T,回傳 0 的先手來源)`、`OnlineRoomStore.ready(R,H2,O4,Q4,T,回傳 0 的先手來源)`。 | US1 DB-03 之後 |
| 存取一手 | 小明在第 1 欄底列有紅棋，小華下一手 | 「存取空局」由小明 `OnlineRoomStore.play(R,H1,O5,Q5,G,1,1,T)`。 | US1 DB-04 之後 |
| 單人等候房 | 小明獨坐紅席；C、R、M1 取建房 201 的 room.code、room.id、room.youMemberId | 小明持 A 送 `POST /api/online/rooms` `{"operationId":"10000000-0000-4000-8000-000000000011","nickname":"小明"}`。 | US1 BE-01 之後 |
| 雙人等候房 | 小明、小華均未準備；M2 取小華加入回應的 room.youMemberId | 「單人等候房」，小華持 B 呼叫 `POST /api/online/rooms/join` `{"operationId":"10000000-0000-4000-8000-000000000012","code":"C","nickname":"小華"}`。 | US1 BE-02 之後 |
| 小明已準備 | 只有小明準備，棋局尚未建立 | 「雙人等候房」，小明送 `POST /api/online/rooms/{roomId}/ready` `{"operationId":"10000000-0000-4000-8000-000000000013"}`。 | US1 BE-06 之後 |
| HTTP 空局 | 小明先手，手數 0，G 取準備確認的 game.id | 「小明已準備」，小華送 `POST /api/online/rooms/{roomId}/ready` `{"operationId":"10000000-0000-4000-8000-000000000014"}`。 | US1 BE-07 之後 |
| HTTP 一手 | 小明在第 1 欄底列有紅棋，小華下一手 | 「HTTP 空局」，小明送 `POST /api/online/rooms/{roomId}/moves` `{"operationId":"10000000-0000-4000-8000-000000000015","gameId":"G","turnNumber":1,"columnNumber":1}`。 | US1 BE-08 之後 |
| HTTP 六手未終局 | 欄 1、2 各三顆，下一手小明 | 「HTTP 空局」以公開落子按 1,2,1,2,1,2 完成六手並確認仍在進行。 | US1 BE-10 之後 |
| HTTP 直四終局 | 7 手，勝方小明 | 「HTTP 空局」按棋譜 1,2,1,2,1,2,1 落子。 | US1 BE-10 之後 |
| 兩頁一手 | 不同前景頁的小明、小華；小明在第 1 欄底列有紅棋 | 開兩個獨立頁面。小明在線上雙人以「小明」建房，小華以他的房碼和「小華」加入。各按「準備」，小明點第 1 欄，等雙頁都顯示手數 1。 | US1 FE-01 之後 |
| 存取六手未終局 | 欄 1、2 各三顆，下一手小明 | 「存取空局」用 O1 至 O6 以外的六個新操作 UUID 20000000-0000-4000-8000-000000000201 至 206，分別對應 Q1 至 Q6，依序以 H1、H2 交替呼叫 Store.play，G 固定為該局識別，手數 1 至 6，欄 1、2 交替，時間 T。 | US1 DB-04 之後 |
| 存取計時局 | 「存取一手」，小明最後在線 T，小華最後在線 T+26 秒，小華輪到 | T+26 秒小華用 `OnlineRoomStore.sync(R,H2,T+26 秒的 Clock)`。當時小明未到期。 | US2 DB-05 之後 |
| 存取一席到期仍等待 | 小明已到期，小華仍可返回，棋局保持一手 | 「存取一手」在 T+20 秒由小華 H2 以該時點 Clock 呼叫 `OnlineRoomStore.sync(R,H2,Clock)`；T+30 秒由小明 H1 以該時點 Clock 同步，確認 paused 且 savedGame 的 result 為 in_progress。 | US2 DB-12 之後 |
| HTTP 小華到期的計時局 | 小華是當前玩家，小華最後在線 T，小明最後在線 T+26 或 T+20 秒 | 「HTTP 一手」各自重建，在指定時點只由小明持 A 同步一次；同時點到期組直接使用兩席 T 的「HTTP 一手」。 | US2 BE-27 之後 |
| HTTP 暫離對手計時局 | 小明最後在線 T；小華 T+20 秒、是下一手 | 「HTTP 一手」在 T+20 秒僅小華持 B 呼叫 `POST /api/online/rooms/{roomId}/sync`，無 body。 | US2 BE-27 之後 |
| HTTP 計時局 | 「HTTP 一手」，小明最後在線 T，小華最後在線 T+26 秒，小華輪到 | T+26 秒小華送 `POST /api/online/rooms/{roomId}/sync`，當時小明未到期。 | US2 BE-27 之後 |
| HTTP 一則訊息 | 「HTTP 一手」，序號 1 是小明的「你好」 | 小明送 `POST /api/online/rooms/{roomId}/messages` `{"operationId":"10000000-0000-4000-8000-000000000051","messageText":"你好"}`。 | US3 BE-51 之後 |

**驗算**：棋譜依重力逐手加至最低空列，偶數手屬後手。直四前 6 手兩欄各 3 顆；第 7 手落欄 1 第 4 列。兩斜線棋譜的第 15 手均落在第 4 列。兩個 42 手棋譜前 41 手均無連四，末手填至第 6 列，只有滿盤連四組出現勝線。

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

- 欄位和值以型別和值比對；清單「恰好」只容許列出的項目，寫明有序者按項比對。盤面從最頂列到最底列，座標由左、由底各從 1 開始。棋步用 (手數,欄) 與觀測到的識別對照；兩個房間快照依房間識別與 revision 比對。
- 「保持」以輸入前先讀得的同一欄位與輸入後首個指定通道比對；未列欄位不檢查。「回應不含」檢查任何欄位名稱和值均未揭露指定資料；「沒有」或「看到」對應指定呈現面。
- HTTP 代碼與 code 的值以合約比較；文字逐字比對（勝方及敗方替換實際姓名），沒有固定文案則核對對應原因。座位與會員以實際 ID 綁定。
- 「≤ 2,000 ms」使用同一單調時鐘的實測差。回應接收與兩項狀態呈現各自記時。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：開兩個獨立頁面，建房、準備並交替落子到七手直連四。 由 FE-01 驗證。

#### DB-01 建房後讀回房主席位


- **類型**：TDD Slice

- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`OnlineRoomStore.members(R)`

- **意圖**：防止建房確認後房主席位沒有保存

- **前置條件**：環境段「資料庫」與「資料存取」

- **輸入**：`OnlineRoomStore.registerRoom(R,"K7M4PX",M1,"小明",H1,O1,Q1,T)`

- **觀測通道**：公開 Admission 及另一連線讀取 `OnlineRoomStore.members(R)`

- **預期輸出**：Admission 房間與成員識別為 R、M1；有效席恰好 M1、小明、紅席，ready 為 false。

- **必須不變**：無。此操作前沒有該房的可讀狀態。

- **預期 Red**：Admission 含 M1，成員清單卻空。

- **需求依據**：FR-001、FR-015



#### DB-02 補入空席後讀回兩個席位


- **類型**：TDD Slice

- **介面／seam**：D1／`OnlineRoomStore.joinRoom`、`OnlineRoomStore.members(R)`

- **意圖**：防止准入確認只出現在回應

- **前置條件**：Fixture「存取等候房」

- **輸入**：`OnlineRoomStore.joinRoom("K7M4PX",M2,"小華",H2,O2,Q2,T)`

- **觀測通道**：公開 Admission 與提交後 `OnlineRoomStore.members(R)`

- **預期輸出**：Admission 為房 R、會員 M2；席位恰好 M1 紅席、M2 黃席，兩人均未準備。

- **必須不變**：小明仍是 R 的紅席。

- **預期 Red**：回來的是 M2，但只有小明有席。

- **需求依據**：FR-001、FR-002、FR-015



#### DB-03 兩人準備只保存一個空局


- **類型**：TDD Slice

- **介面／seam**：D1、D2／`OnlineRoomStore.ready`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止準備重送產生第二個棋局

- **前置條件**：Fixture「存取雙人房」

- **輸入**：各自重建兩組，先手來源在一組回傳 0，另一組回傳 1。小明送 `OnlineRoomStore.ready(R,H1,O3,Q3,T,該來源)`，小華送 `OnlineRoomStore.ready(R,H2,O4,Q4,T,該來源)`，再原樣重送 O4。

- **觀測通道**：三個公開回傳；每步後讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`。

- **預期輸出**：首步無棋局；各組第二步和重送均讀到同一 G、零棋步、結果 in_progress；兩組的 firstMemberId 分別為 M1 和 M2。

- **必須不變**：兩個成員識別與席位保持。

- **預期 Red**：最後一次讀出不同 G。

- **需求依據**：FR-003、FR-015、FR-016



#### DB-04 同一手同時提交只寫入一棋


- **類型**：TDD Slice

- **介面／seam**：D1、D2／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同一操作識別在重疊落子中生效兩次

- **前置條件**：Fixture「存取空局」

- **輸入**：以兩個連線並發提交兩次 `OnlineRoomStore.play(R,H1,O5,Q5,G,1,1,T)`，兩次均完成後讀取。

- **觀測通道**：兩個 Played 收據及另一連線 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：兩個收據的原始棋步均為第 1 手、第 1 欄、第 1 列、紅棋；保存棋步清單恰好 [(1,1)]，回傳現況手數 1、由 M2 下一手。

- **必須不變**：G、先手 M1、結果 in_progress 保持。

- **預期 Red**：同一收據看似成功，但保存有第 2 棋或多換一次手。

- **需求依據**：FR-005、FR-015、FR-016、SC-003



#### BE-01 建房回傳可分享房碼


- **類型**：TDD Slice

- **介面／seam**：B1／`POST /api/online/rooms`

- **意圖**：防止建房確認沒有可分享的房碼

- **前置條件**：環境段「資料庫」與「HTTP」

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000011","nickname":"小明"}`，以相同 A 與 body 重送。

- **觀測通道**：兩次 HTTP 201 的 room、receipt。

- **預期輸出**：room.code 符合 1 至 32 字；初次 status 為 waiting、只有小明及其座位；重送回原房、原席、相等收據；回應不含 A。

- **必須不變**：無。此操作前沒有該房的可讀狀態。

- **預期 Red**：重送回第二個房間，或初次沒有房碼。

- **需求依據**：FR-001、FR-016



#### BE-02 朋友以房碼加入原房


- **類型**：TDD Slice

- **介面／seam**：B1／`POST /api/online/rooms/join`

- **意圖**：防止以朋友房碼加入卻分到另一房

- **前置條件**：Fixture「單人等候房」

- **輸入**：小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000012","code":"C","nickname":"小華"}`，嘗試以原操作重送。

- **觀測通道**：兩次 HTTP 201 及 `OnlineRoomStore.members(R)`

- **預期輸出**：兩次均為 R、C、小華的 M2 與原收據；有效席只有小明紅席、小華黃席。

- **必須不變**：房主 M1 和紅席維持。

- **預期 Red**：加入動作產生另一房或另一個會員識別。

- **需求依據**：FR-001、FR-002、FR-016、US1-1



#### BE-03 房滿拒絕第三人


- **類型**：TDD Slice

- **介面／seam**：B1／`POST /api/online/rooms/join`

- **意圖**：防止 ROOM_FULL 情境錯誤分配席位

- **前置條件**：Fixture「雙人等候房」

- **輸入**：房外小美持 X 送 `{"operationId":"10000000-0000-4000-8000-000000000016","code":"C","nickname":"小美"}`

- **觀測通道**：HTTP 回應與 `OnlineRoomStore.members(R)`

- **預期輸出**：409，code 等於 ROOM_FULL，有可理解的繁中原因且沒有房內快照。

- **必須不變**：R 的原有效席位維持。

- **預期 Red**：回 201 且新增第三席。

- **需求依據**：FR-002、US1-2



#### BE-04 不存在房碼拒絕加入


- **類型**：TDD Slice

- **介面／seam**：B1／`POST /api/online/rooms/join`

- **意圖**：防止 ROOM_NOT_FOUND 情境錯誤分配席位

- **前置條件**：Fixture「單人等候房」；NONE77 是全新資料庫中未建的房碼，若 C 恰為 NONE77，改用 NONE78。

- **輸入**：房外小美持 X 送 `{"operationId":"10000000-0000-4000-8000-000000000017","code":"未用房碼","nickname":"小美"}`

- **觀測通道**：HTTP 回應與 `OnlineRoomStore.members(R)`

- **預期輸出**：404，code 等於 ROOM_NOT_FOUND，有可理解的繁中原因且沒有房內快照。

- **必須不變**：R 的原有效席位維持。

- **預期 Red**：回 201 且小美獲分配席位。

- **需求依據**：FR-002、US1-2



#### BE-05 競爭最後一席只有一人成功


- **類型**：TDD Slice

- **介面／seam**：B1、D1／`POST /api/online/rooms/join`、`OnlineRoomStore.members(R)`

- **意圖**：防止兩份並發准入同時取得最後一席

- **前置條件**：Fixture「單人等候房」

- **輸入**：小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000018","code":"C","nickname":"小華"}`，小美持 X 送 `{"operationId":"10000000-0000-4000-8000-000000000019","code":"C","nickname":"小美"}`，並發送出，各自等回應。

- **觀測通道**：兩個 HTTP 回應，兩者完成後 `OnlineRoomStore.members(R)`

- **預期輸出**：狀態碼恰好 201、409，409 code 為 ROOM_FULL；兩個有效席恰好是小明與 201 的加入者。

- **必須不變**：小明的成員識別與紅席保持。

- **預期 Red**：兩次都回 201 且各自取得有效會員。

- **需求依據**：FR-002、FR-016、US1-2



#### BE-06 單方準備只更新本人


- **類型**：TDD Slice

- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`

- **意圖**：防止單方準備提前開局

- **前置條件**：Fixture「雙人等候房」

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000013"}`

- **觀測通道**：HTTP 回應、`OnlineRoomStore.savedGame(R)`

- **預期輸出**：200；小明 ready 為 true、小華為 false，status 為 waiting、game 為 null；保存查無棋局。

- **必須不變**：兩個原席保持。

- **預期 Red**：僅小明準備已讀到 playing 與 G。

- **需求依據**：FR-003、US1-3



#### BE-07 第二席準備後開出同一個空局


- **類型**：TDD Slice

- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`

- **意圖**：防止雙人準備建立的開局不一致

- **前置條件**：Fixture「小明已準備」；環境段「先手」固定小明。兩種先手的存取層對照見 DB-03。

- **輸入**：小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000014"}`；小華重送原請求；小明以新操作 `{"operationId":"10000000-0000-4000-8000-000000000020"}` 再送準備。

- **觀測通道**：HTTP 200 的 room、receipt；各次後 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：恰有一 G、空 6×7 盤、moveCount=0、turnNumber=1；firstMemberId、currentMemberId 均等於 M1。原請求重送的收據同初次，後續準備的棋局仍為 G。

- **必須不變**：兩席與所屬成員保持。

- **預期 Red**：重送出現第二個 G。

- **需求依據**：FR-003、FR-016、US1-3



#### BE-08 合法落子符合重力並換手


- **類型**：TDD Slice

- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`

- **意圖**：防止合法落子確認後盤面未反映有效棋步

- **前置條件**：Fixture「HTTP 空局」

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000015","gameId":"G","turnNumber":1,"columnNumber":1}`，再由小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000021","gameId":"G","turnNumber":2,"columnNumber":1}`。

- **觀測通道**：兩個 HTTP 回應及各次已提交棋步 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：皆 200；第 1 手落 (欄1,列1,紅)，第 2 手落 (欄1,列2,黃)，moveCount 依序 1、2，下一手依序 M2、M1；保存順序同回應。

- **必須不變**：G、先手、結果 in_progress 不變。

- **預期 Red**：黃棋覆蓋底列紅棋。

- **需求依據**：FR-004、FR-005



#### BE-09 雙方同步同一已確認棋局


- **類型**：TDD Slice

- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`

- **意圖**：防止另一成員同步取得不同棋盤

- **前置條件**：Fixture「HTTP 一手」

- **輸入**：T 由 A、B 分別同步；X 隨後以同 R 同步。

- **觀測通道**：兩個原成員快照與訪客 HTTP 錯誤。

- **預期輸出**：兩次 200 同 R、G、盤面，moveCount=1、currentMemberId=M2；youMemberId 分別 M1、M2。X 得 403 ROOM_FORBIDDEN，無盤面或訊息。

- **必須不變**：既有棋局識別、盤面、手數、下一手及結果維持前置值。

- **預期 Red**：小華仍看到 0 手，或 X 回應帶上棋盤。

- **需求依據**：FR-004、FR-016、US1-4



#### BE-10 直連四的終局裁定


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止直連四判成其他結果

- **前置條件**：Fixture「HTTP 空局」；按棋譜先完成 1,2,1,2,1,2，確認尚未終局。

- **輸入**：小明送 `{"operationId":"10000000-0000-4000-8000-000000000022","gameId":"G","turnNumber":7,"columnNumber":1}`。

- **觀測通道**：命令 HTTP 回應、`OnlineRoomStore.savedGame(R)`，再由雙方同步。

- **預期輸出**：200；最後一棋在欄 1、列 4；moveCount=7、status=finished、result=connect_four、winnerMemberId=M1、currentMemberId 與 turnNumber 皆 null。保存棋譜與雙方結果相同。

- **必須不變**：先前棋步順序及 G 不變。

- **預期 Red**：最後一手後仍為 in_progress 或結果與勝方不同。

- **需求依據**：FR-005、FR-006、FR-015、US1-6



#### BE-11 橫連四的終局裁定


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止橫連四判成其他結果

- **前置條件**：Fixture「HTTP 空局」；按棋譜先完成 1,1,2,2,3,3，確認尚未終局。

- **輸入**：小明送 `{"operationId":"10000000-0000-4000-8000-000000000022","gameId":"G","turnNumber":7,"columnNumber":4}`。

- **觀測通道**：命令 HTTP 回應、`OnlineRoomStore.savedGame(R)`，再由雙方同步。

- **預期輸出**：200；最後一棋在欄 4、列 1；moveCount=7、status=finished、result=connect_four、winnerMemberId=M1、currentMemberId 與 turnNumber 皆 null。保存棋譜與雙方結果相同。

- **必須不變**：先前棋步順序及 G 不變。

- **預期 Red**：最後一手後仍為 in_progress 或結果與勝方不同。

- **需求依據**：FR-005、FR-006、FR-015、US1-6



#### BE-12 右上斜連四的終局裁定


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止右上斜連四判成其他結果

- **前置條件**：Fixture「HTTP 空局」；按棋譜先完成 4,5,3,6,5,1,4,6,6,3,4,1,5,3，確認尚未終局。

- **輸入**：小明送 `{"operationId":"10000000-0000-4000-8000-000000000022","gameId":"G","turnNumber":15,"columnNumber":6}`。

- **觀測通道**：命令 HTTP 回應、`OnlineRoomStore.savedGame(R)`，再由雙方同步。

- **預期輸出**：200；最後一棋在欄 6、列 4；moveCount=15、status=finished、result=connect_four、winnerMemberId=M1、currentMemberId 與 turnNumber 皆 null。保存棋譜與雙方結果相同。

- **必須不變**：先前棋步順序及 G 不變。

- **預期 Red**：最後一手後仍為 in_progress 或結果與勝方不同。

- **需求依據**：FR-005、FR-006、FR-015、US1-6



#### BE-13 右下斜連四的終局裁定


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止右下斜連四判成其他結果

- **前置條件**：Fixture「HTTP 空局」；按棋譜先完成 3,2,2,3,5,1,1,4,4,5,2,1,3,7，確認尚未終局。

- **輸入**：小明送 `{"operationId":"10000000-0000-4000-8000-000000000022","gameId":"G","turnNumber":15,"columnNumber":2}`。

- **觀測通道**：命令 HTTP 回應、`OnlineRoomStore.savedGame(R)`，再由雙方同步。

- **預期輸出**：200；最後一棋在欄 2、列 4；moveCount=15、status=finished、result=connect_four、winnerMemberId=M1、currentMemberId 與 turnNumber 皆 null。保存棋譜與雙方結果相同。

- **必須不變**：先前棋步順序及 G 不變。

- **預期 Red**：最後一手後仍為 in_progress 或結果與勝方不同。

- **需求依據**：FR-005、FR-006、FR-015、US1-6



#### BE-14 滿盤無連四的終局裁定


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止滿盤無連四判成其他結果

- **前置條件**：Fixture「HTTP 空局」；按棋譜先完成 2,5,6,1,4,7,5,2,4,2,5,5,3,4,2,4,4,2,2,1,6,6,4,6,6,7,5,6,5,7,7,7,7,3,3,1,3,3,1,1,1，確認尚未終局。

- **輸入**：小華送 `{"operationId":"10000000-0000-4000-8000-000000000022","gameId":"G","turnNumber":42,"columnNumber":3}`。

- **觀測通道**：命令 HTTP 回應、`OnlineRoomStore.savedGame(R)`，再由雙方同步。

- **預期輸出**：200；最後一棋在欄 3、列 6；moveCount=42、status=finished、result=draw、winnerMemberId=null、currentMemberId 與 turnNumber 皆 null。保存棋譜與雙方結果相同。

- **必須不變**：先前棋步順序及 G 不變。

- **預期 Red**：最後一手後仍為 in_progress 或結果與勝方不同。

- **需求依據**：FR-005、FR-006、FR-015、US1-6



#### BE-15 滿盤最後一手連四的終局裁定


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止滿盤最後一手連四判成其他結果

- **前置條件**：Fixture「HTTP 空局」；按棋譜先完成 1,5,6,3,7,3,6,7,6,3,5,5,5,2,3,7,1,7,4,2,7,5,2,5,7,3,3,1,1,2,4,4,2,6,4,2,6,1,1,4,6，確認尚未終局。

- **輸入**：小華送 `{"operationId":"10000000-0000-4000-8000-000000000022","gameId":"G","turnNumber":42,"columnNumber":4}`。

- **觀測通道**：命令 HTTP 回應、`OnlineRoomStore.savedGame(R)`，再由雙方同步。

- **預期輸出**：200；最後一棋在欄 4、列 6；moveCount=42、status=finished、result=connect_four、winnerMemberId=M2、currentMemberId 與 turnNumber 皆 null。保存棋譜與雙方結果相同。

- **必須不變**：先前棋步順序及 G 不變。

- **預期 Red**：最後一手後仍為 in_progress 或結果與勝方不同。

- **需求依據**：FR-005、FR-006、FR-015、US1-6



#### BE-16 錯誤玩家被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止錯誤玩家造成未授權的棋局變更

- **前置條件**：Fixture「HTTP 一手」；使用小明 A，當前玩家是小華。

- **輸入**：`{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":2,"columnNumber":2}`

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：409，code 等於 WRONG_TURN，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5



#### BE-17 錯誤手數被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止錯誤手數造成未授權的棋局變更

- **前置條件**：Fixture「HTTP 一手」；使用小華 B。

- **輸入**：`{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":1,"columnNumber":2}`

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：409，code 等於 STALE_TURN，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5



#### BE-18 錯誤棋局被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止錯誤棋局造成未授權的棋局變更

- **前置條件**：Fixture「HTTP 一手」；使用小華 B，輸入未建立的棋局識別。

- **輸入**：`{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"20000000-0000-4000-8000-000000000099","turnNumber":2,"columnNumber":2}`

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：409，code 等於 STALE_TURN，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5



#### BE-19 滿欄被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止滿欄造成未授權的棋局變更

- **前置條件**：Fixture「HTTP 空局」；先在第 3 欄輪流下六手，再用小明 A。

- **輸入**：`{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":7,"columnNumber":3}`

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：409，code 等於 COLUMN_FULL，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5



#### BE-20 欄號超出 1–7 被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同一 1–7 欄位界線的越界輸入造成行棋變更

- **前置條件**：Fixture「HTTP 一手」；使用小華 B。

- **輸入**：獨立重建後各送 `{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":2,"columnNumber":0}` 與 `{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":2,"columnNumber":8}`。

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：400，code 等於 INVALID_COLUMN，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5



#### BE-21 終局後落子被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止終局後落子造成未授權的棋局變更

- **前置條件**：Fixture「HTTP 直四終局」；使用小華 B。

- **輸入**：`{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":8,"columnNumber":2}`

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：409，code 等於 GAME_FINISHED，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5



#### BE-22 訪客落子被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止訪客落子造成未授權的棋局變更

- **前置條件**：Fixture「HTTP 一手」；使用小美 X，僅知道 R、G。

- **輸入**：`{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":2,"columnNumber":2}`

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：403，code 等於 ROOM_FORBIDDEN，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5、FR-016



#### BE-23 等候時離開可由新人補位


- **類型**：TDD Slice

- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.members(R)`

- **意圖**：防止原準備狀態流入新人入房

- **前置條件**：Fixture「小明已準備」；小華另送準備前保持未準備。

- **輸入**：小華持 B 離開 `{"operationId":"10000000-0000-4000-8000-000000000024"}`；讀取首次席位後，小美持 X 送 `POST /api/online/rooms/join` `{"operationId":"10000000-0000-4000-8000-000000000025","code":"C","nickname":"小美"}`。

- **觀測通道**：離開回應，加入前 `OnlineRoomStore.members(R)`，小美加入回應與 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：200、room=null；補位前只剩小明且 ready=false；小美 201，成員與席位為小明紅、小美黃，雙方未準備，沒有棋局。

- **必須不變**：R、C 和小明的會員識別、紅席維持。

- **預期 Red**：小明仍 ready=true，補位後讀到原準備。

- **需求依據**：FR-007、FR-016、US1-7



#### BE-24 最後一人離開後舊房碼失效


- **類型**：TDD Slice

- **介面／seam**：B3、B1、D1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`

- **意圖**：防止空房仍能以舊房碼加入

- **前置條件**：Fixture「單人等候房」

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000026"}`；小美持 X 以 `{"operationId":"10000000-0000-4000-8000-000000000027","code":"C","nickname":"小美"}` 加入。

- **觀測通道**：離開 HTTP 回應、`OnlineRoomStore.members(R)`、准入 HTTP 回應。

- **預期輸出**：離開 200、room=null；有效席清單恰好為空；加入 404 ROOM_NOT_FOUND。

- **必須不變**：無。原房主的有效席位在本步釋出。

- **預期 Red**：空房接受小美，回 201。

- **需求依據**：FR-002、FR-007、US1-2、US1-7



#### BE-25 同一識別換內容不得再行棋


- **類型**：TDD Slice

- **介面／seam**：B2、D1／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止重用操作識別讓另一份請求取代已確認棋步

- **前置條件**：Fixture「HTTP 一手」

- **輸入**：小明持 A 用原操作識別送 `{"operationId":"10000000-0000-4000-8000-000000000015","gameId":"G","turnNumber":1,"columnNumber":2}`。

- **觀測通道**：HTTP 回應及 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：409 OPERATION_CONFLICT。

- **必須不變**：唯一棋步仍是 (1,1)，沒有新棋步。

- **預期 Red**：回 200 且先前欄 1 被欄 2 覆寫。

- **需求依據**：FR-016



#### BE-26 重送同一手保留原收據並回傳目前棋局

- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止原操作已完成後，HTTP 重送未重播原結果及目前快照。

- **前置條件**：Fixture「HTTP 一手」；小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000073","gameId":"G","turnNumber":2,"columnNumber":2}`，等第二手回 200，再由 savedGame 確認兩手已提交。

- **輸入**：小明持 A 原樣重送 `{"operationId":"10000000-0000-4000-8000-000000000015","gameId":"G","turnNumber":1,"columnNumber":1}`。

- **觀測通道**：Fixture 的第 1 手原 HTTP 收據、此次 HTTP 回應，以及回應後任何後續命令前的 `OnlineRoomStore.savedGame(R)`。

- **預期輸出**：200；receipt 與小明第 1 手的原收據相同，room.game.moveCount=2、currentMemberId=M1、棋局為 G。

- **必須不變**：提交的 (1,1)、(2,2) 和原順序、原結果 in_progress 保持。

- **預期 Red**：HTTP 回 409，或雖回原收據卻附 moveCount=1 的舊快照。

- **需求依據**：FR-004、FR-015、FR-016

#### FE-01 兩個獨立頁面建房到七手直連四


- **類型**：Acceptance Journey

- **介面／seam**：F1、F2、B1、B2、B3／建房、加入、準備、棋盤與終局

- **意圖**：防止兩位玩家無法從邀請完成同一局四子棋

- **前置條件**：環境段「雙頁」；兩個空白獨立頁面，先手小明。

- **輸入**：
  1. 小明選「線上雙人」，暱稱填小明，按「建立房間」。
  2. 小華選「線上雙人」，暱稱填小華，使用小明畫面的房碼按「加入房間」。
  3. 小明、小華依序按「準備」。
  4. 依小明欄 1、小華欄 2 交替，完成前六手。每步等兩頁確認才走下一步。
  5. 小明再點第 1 欄。

- **觀測通道**：兩個前景頁的房碼、席位、棋盤、手數、回合提示與欄按鈕狀態。

- **預期輸出**：
  1. 小明可見房碼、紅席與「等待朋友加入」。
  2. 兩頁顯示同一房碼、相同兩個席位及各自身分。
  3. 兩頁進入同一個空盤、手數 0，小明見「輪到你了」，小華欄按鈕不可用。
  4. 手數每次加 1；同一棋盤上欄 1 依序疊紅、欄 2 疊黃；每步只有下一手者可操作。
  5. 兩頁手數 7、紅棋連成第 1 欄底部四格，顯示「小明獲勝」，所有欄按鈕停用。

- **必須不變**：入房後房碼與兩席持續相同；新棋子不覆蓋舊棋。

- **預期 Red**：第七手後小華仍顯示 6 手且可落子。

- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6



#### FE-02 舊房況晚到時畫面不倒退


- **類型**：TDD Slice

- **介面／seam**：F2、B3／棋盤公開網路邊界與欄按鈕

- **意圖**：防止較低 revision 快照覆蓋新盤

- **前置條件**：Fixture「兩頁一手」；建立該 Fixture 時先記下小華頁於第 1 手前的空盤同步回應，再記下同一房的第 1 手確認回應。核對兩者 revision 依序增加。

- **輸入**：向小華頁面先交付高 revision 快照，再交付低 revision；各次均等回應被送達，暫不送其他快照。

- **觀測通道**：送達順序及每次送達後的手數、棋盤、回合指示。

- **預期輸出**：較低 revision 到達後仍一手，底列第 1 欄為紅，小華仍看到「輪到你了」。

- **必須不變**：高 revision 所呈現的房、棋盤、回合與欄按鈕狀態維持。

- **預期 Red**：舊回應覆蓋後手數顯示 0。

- **需求依據**：FR-004、US1-4



#### FE-03 同機雙人仍可在原模式輪替


- **類型**：TDD Slice

- **介面／seam**：F1／模式選單與同機雙人棋盤

- **意圖**：防止線上入口破壞同機雙人

- **前置條件**：環境段「雙頁」

- **輸入**：選「同機雙人」，紅方點欄 1，黃方點欄 1。

- **觀測通道**：棋盤與回合、模式選單。

- **預期輸出**：兩次落子依序疊在欄 1 第 1、2 列，顏色紅、黃，回到紅方。

- **必須不變**：無。進入模式前沒有同機棋盤。

- **預期 Red**：兩次皆做紅棋。

- **需求依據**：FR-017、US1-8



#### FE-04 人機對戰仍可走完一人一機回合


- **類型**：TDD Slice

- **介面／seam**：F1／模式選單與人機棋盤

- **意圖**：防止線上入口讓人機模式沒有電腦接手

- **前置條件**：環境段「雙頁」

- **輸入**：選「人機對戰」；玩家在第 1 欄落子，等待電腦確認一手。

- **觀測通道**：棋盤、回合指示及電腦回合的欄按鈕。

- **預期輸出**：玩家先有一顆棋；電腦走棋期間不能再下；電腦落一個合法棋子後回交玩家。

- **必須不變**：電腦落子後玩家首棋仍在原格。

- **預期 Red**：玩家可連下第二顆，未看到電腦下棋。

- **需求依據**：FR-017、US1-8



#### FE-05 線上外觀符合房間及棋盤樣式


- **類型**：TDD Slice

- **介面／seam**：F1、F2／房間及棋盤的公開渲染

- **意圖**：防止線上棋盤失去指定的可辨識外觀

- **前置條件**：Fixture「兩頁一手」

- **輸入**：小華點第 2 欄；讀兩個不同顏色的棋子與欄按鈕。

- **觀測通道**：頁面實際計算樣式、按鈕鍵盤焦點、座位與棋子名稱。

- **預期輸出**：深藍背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C；字體宣告為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；可用欄可聚焦且有欄名，棋子與座位可辨文字。

- **必須不變**：第一顆紅棋保持原格與紅色。

- **預期 Red**：兩種棋子都渲染成相同顏色。

- **需求依據**：FR-018、US1-8



#### FE-06 入房失敗時顯示房滿或房碼失效原因

- **類型**：TDD Slice

- **介面／seam**：F1／線上雙人加入房間

- **意圖**：防止後端拒絕入房後，表單遺漏對應原因。

- **前置條件**：環境段「雙頁」。房滿組由 Fixture「雙人等候房」取得房碼 C；失效組由 Fixture「單人等候房」取得另一房碼並按 BE-24 關房後保留該碼。各組另開小美的新頁。

- **輸入**：兩組小美皆選「線上雙人」，填「暱稱」為小美，分別填入該組房碼，點「加入房間」。

- **觀測通道**：小美頁入房表單與加入 HTTP 回應。

- **預期輸出**：房滿組回 409 ROOM_FULL，表單顯示「房間已滿」；失效組回 404 ROOM_NOT_FOUND，顯示「找不到房間，或房碼已失效」。小美均停留在入房表單。

- **必須不變**：無。送出前小美未進任何房間，沒有該房資料可作輸入前後比對。

- **預期 Red**：伺服器回 ROOM_FULL 但表單只維持載入狀態，或把 ROOM_NOT_FOUND 顯示為「房間已滿」。

- **需求依據**：FR-002、US1-2

#### FE-07 對手在 2 秒內看到已確認落子與新回合


- **類型**：TDD Slice

- **介面／seam**：F2、B3／兩個前景頁與同步 HTTP

- **意圖**：防止單次合法落子確認後對手顯示逾時

- **前置條件**：Fixture「兩頁一手」；本機隔離雙頁，沒有額外網路延遲。

- **輸入**：小華點第 2 欄，以 HTTP 成功確認該手的時間為起點，使用同一單調時鐘記錄小明頁面首次同時顯示該棋與新回合的時間。

- **觀測通道**：成功落子回應及小明頁面棋盤與回合。

- **預期輸出**：小明兩項狀態同時成立的時間減成功確認時間 ≤ 2,000 ms；顯示手數 2、底列欄 2 黃棋及「輪到你了」。

- **必須不變**：原紅棋維持底列欄 1。

- **預期 Red**：2,001 ms 時才同時出現黃棋和新回合。

- **需求依據**：NFR-001、SC-002、FR-004



### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：先下一手，隔離一方、控制最後在線時間，依情境返回或逾時。 由 FE-08 驗證。

#### DB-05 首次離線門檻由公開同步依原時鐘判定


- **類型**：TDD Slice

- **介面／seam**：D3、D2／`OnlineRoomStore.sync`、`OnlineRoomStore.members(R)`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止少於 5 秒即暫停

- **前置條件**：Fixture「存取一手」；每組重建且兩人在 T 最後在線。

- **輸入**：獨立子例由小華持 H2 在 T+4.999999 秒、T+5 秒、T+5.000001 秒各呼叫 `OnlineRoomStore.sync(R,H2,該時點的 Clock)`。

- **觀測通道**：Membership 與命令後 `OnlineRoomStore.members(R)`、`OnlineRoomStore.savedGame(R)`

- **預期輸出**：三組依序為 playing、paused、paused。僅小華 lastSeenAt 更新為呼叫時間，小明仍為 T。

- **必須不變**：既有棋局識別、棋步及手數維持前置值。 原結果 in_progress、勝方空。

- **預期 Red**：4.999999 秒時已 paused，或 5 秒時仍 playing。

- **需求依據**：FR-009、FR-010、US2-2



#### DB-06 未滿 30 秒原成員續期並回到原局


- **類型**：TDD Slice

- **介面／seam**：D3、D2／`OnlineRoomStore.sync`、`OnlineRoomStore.members(R)`

- **意圖**：防止未滿 30 秒的原席同步回傳已續局卻沒有保存續期。

- **前置條件**：Fixture「存取計時局」

- **輸入**：T+29.999999 秒小明以 `OnlineRoomStore.sync(R,H1,T+29.999999 秒的 Clock)` 返回。

- **觀測通道**：Membership 與 `OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：房間 playing；再取得原成員 M1；小明 lastSeenAt 為 T+29.999999 秒。

- **必須不變**：既有 G、棋步順序及長度保持，結果仍為 in_progress、勝方空；小華 lastSeenAt 仍為 T+26 秒。

- **預期 Red**：回應 playing 但原成員最後在線仍為 T。

- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3



#### DB-07 定時評估本身提交適當狀態


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止定時載入到期期限後漏存應有裁定。

- **前置條件**：Fixture「存取一手」 各組獨立；在線對手組採「存取計時局」，等待組於 T+20 秒僅小華同步，雙到期組兩人最後在線皆 T。

- **輸入**：各組於 T+30 秒只呼叫一次 `OnlineRoomStore.assessRooms(T+30 秒的 Clock)`。

- **觀測通道**：每次評估完成即讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **預期輸出**：在線組首次保存 timeout、勝方 M2；等待組保存 in_progress、勝方空；雙到期組首次保存 void、勝方空。

- **必須不變**：棋步、兩人最後在線時間和成員識別保持。

- **預期 Red**：在線組唯讀仍見 in_progress，待後續同步才有勝方。

- **需求依據**：FR-010、FR-015、FR-016、US2-4



#### DB-08 正常落子本身不更新最後在線


- **類型**：TDD Slice

- **介面／seam**：D3、D2／`OnlineRoomStore.play`、`OnlineRoomStore.members(R)`

- **意圖**：防止成功落子被當成同步續期

- **前置條件**：Fixture「存取一手」；T+4 秒仍雙方在線。

- **輸入**：小華送 `OnlineRoomStore.play(R,H2,O6,Q6,G,2,2,T+4秒)`。

- **觀測通道**：Played 及 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`；以獨立連線於任何後續同步或寫入前讀取。

- **預期輸出**：第 2 手確認，位置為欄 2 第 1 列、黃，下一手為小明。

- **必須不變**：兩人 lastSeenAt 仍為 T，席位與原棋步保持。

- **預期 Red**：棋步正確但小華 lastSeenAt 寫成 T+4 秒。

- **需求依據**：FR-005、FR-010



#### DB-09 當前席達暫離門檻後不能以落子推進

- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止未經同步預先暫停時，對手剛達 5 秒仍允許合法輪次落子。

- **前置條件**：Fixture「存取一手」；環境段「資料存取」的單一寫入者。T+1 秒只有小華持 H2 用 `OnlineRoomStore.sync(R,H2,T+1 秒的 Clock)` 續期，房間仍 playing。

- **輸入**：T+5 秒小華呼叫 `OnlineRoomStore.play(R,H2,O6,Q6,G,2,2,T+5 秒)`。

- **觀測通道**：命令回傳或拒絕；完成後、任何後續命令或定時評估之前，由另一連線依序讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`。

- **預期輸出**：本次未接受第 2 手。

- **必須不變**：同一 G、第 1 手 (1,1) 及其原順序保持。 結果仍 in_progress、勝方空，小明 lastSeenAt 為 T，小華為 T+1 秒。

- **預期 Red**：第一次唯讀已見第 2 手，或對外回已接受。

- **需求依據**：FR-009、FR-010、US2-2

#### DB-10 落子依兩席期限提交應有裁定

- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子拒絕時把應獨立提交的期限裁定一併漏存。

- **前置條件**：Fixture「存取一手」；使用環境段「資料存取」的單一寫入者。所有子例重建，兩席最初最後在線皆 T，命令在 T+30 秒。下列五列中，把指定在線席的最後在線設為 T+26 秒、指定暫離未到期席設為 T+20 秒，僅由該原席在指定時點呼叫 `OnlineRoomStore.sync(R,該席H1或H2,該時點的 Clock)`；另一席維持 T。 五列都由第 2 手的當前席小華 H2 發起；第 3 列無前置同步。

- **輸入**：各列只執行 `OnlineRoomStore.play(R,H2,O6,Q6,G,2,2,T+30 秒)`。
  1. 發起者到期，對手在線。
  2. 發起者到期，對手暫離且未到期。
  3. 雙方均到期。
  4. 發起者在線，對手到期。
  5. 發起者暫離且未到期，對手到期。

- **觀測通道**：命令回傳或拒絕；完成後、任何後續命令或定時評估之前，由另一連線依序讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`。

- **預期輸出**：五列依序首次保存 timeout／M1、in_progress／空、void／空、timeout／M2、in_progress／空。五列均無確認的新棋步。

- **必須不變**：同一 G、第 1 手 (1,1) 及其原順序保持。 兩席仍在且兩個 lastSeenAt 保持各列原值。

- **預期 Red**：對外未接受落子，但第 1、3 或 4 列首次唯讀仍是 in_progress；第 2、5 列首次出現勝方也會違反對應斷言。

- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-11 離房依原席資格及期限保存認輸或逾時

- **類型**：TDD Slice

- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **意圖**：防止離房只處理席位而略過該時點應有的期限或認輸裁定。

- **前置條件**：Fixture「存取一手」；使用環境段「資料存取」的單一寫入者，各列重建。第 1–3 列發起者為小明 H1，第 4–5 列為小華 H2。第 1、4 列在 T+26 秒只讓小華以 H2 呼叫 Store.sync；第 2、5 列在 T+20 秒只讓小華以 H2 呼叫 Store.sync，兩者皆使用房 R 與該時點的 Clock；第 3 列無中間操作。小明的 lastSeenAt 始終為 T。

- **輸入**：各列於 T+30 秒呼叫一次 `OnlineRoomStore.leave(R,發起者的H1或H2,O6,Q6,T+30 秒的 Clock)`。
  1. 發起者小明到期，小華在線。
  2. 發起者小明到期，小華暫離且未到期。
  3. 發起者小明與小華均到期。
  4. 發起者小華在線，小明到期。
  5. 發起者小華暫離且未到期，小明到期。

- **觀測通道**：命令回傳或拒絕；完成後、任何後續命令或定時評估之前，由另一連線依序讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`。

- **預期輸出**：五列依序首次保存 timeout／M2、in_progress／空、void／空、timeout／M2、resignation／M1。第 1–3 列拒絕且有效席仍為 M1、M2；第 4、5 列接受且只剩 M1。

- **必須不變**：同一 G、第 1 手 (1,1) 及其原順序保持。 留席者最後在線時間保持各組原值。拒絕列可讀的兩席時間均保持。

- **預期 Red**：第 1 或 3 列回拒絕但首次仍為 in_progress；第 4 列錯存 resignation；第 5 列接受並釋位但首次仍為 in_progress。

- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1、US2-4

#### DB-12 原席同步按期限單獨提交裁定

- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **意圖**：防止同步只回算出的房況而未提交應有的期限裁定。

- **前置條件**：Fixture「存取一手」；使用環境段「資料存取」的單一寫入者，各列重建。第 1–3 列發起者為小明 H1，第 4–5 列為小華 H2。第 1、4 列在 T+26 秒只讓小華以 H2 呼叫 Store.sync；第 2、5 列在 T+20 秒只讓小華以 H2 呼叫 Store.sync，兩者皆使用房 R 與該時點的 Clock；第 3 列無中間操作。小明的 lastSeenAt 始終為 T。

- **輸入**：各列於 T+30 秒呼叫一次 `OnlineRoomStore.sync(R,發起者的H1或H2,T+30 秒的 Clock)`。
  1. 發起者小明到期，小華在線。
  2. 發起者小明到期，小華暫離且未到期。
  3. 發起者小明與小華均到期。
  4. 發起者小華在線，小明到期。
  5. 發起者小華暫離且未到期，小明到期。

- **觀測通道**：命令回傳或拒絕；完成後、任何後續命令或定時評估之前，由另一連線依序讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`。

- **預期輸出**：第 1、3、4、5 列回 finished，原席依序為 M1、M1、M2、M2，首次保存依序為 timeout／M2、void／空、timeout／M2、timeout／M2。第 2 列回 M1 與 paused，保存 in_progress、勝方空。第 5 列小華 lastSeenAt 更新至 T+30 秒，該次返回構成勝方已上線的條件。

- **必須不變**：同一 G、第 1 手 (1,1) 及其原順序保持。 小明的 lastSeenAt 保持；第 1–3 列發起者已到期，兩席最後在線均不變。

- **預期 Red**：回傳 finished 但第 1、3、4 或 5 列首次唯讀仍為 in_progress；第 2 列若回 finished，等待分支失敗。

- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-13 定時重評保留已提交的連四與逾時結果

- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止定時重評已確認終局時覆寫其原裁定。

- **前置條件**：環境段「資料存取」的單一寫入者；分三組。連四組由 Fixture「存取六手未終局」在 T 以 `OnlineRoomStore.play(R,H1,O7,Q7,G,7,1,T)` 先提交連四。逾時組與作廢組依 DB-07 的在線與雙到期子例在 T+30 秒先提交原終局。每組先讀 savedGame 確認前提。

- **輸入**：各組於 T+56 秒只執行 `OnlineRoomStore.assessRooms(T+56 秒的 Clock)`。

- **觀測通道**：命令回傳或拒絕；完成後、任何後續命令或定時評估之前，由另一連線依序讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`。

- **預期輸出**：三組首次讀回結果依序為 connect_four／M1、timeout／M2、void／空。

- **必須不變**：原終局、G、棋步與兩席最後在線保持前置值。

- **預期 Red**：任一原勝局被改成 void，或作廢被寫入勝方。

- **需求依據**：FR-006、FR-010、FR-015、FR-016

#### DB-14 第一席已到期後由第二席的同步完成裁定

- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **意圖**：防止曾等待另一席的房間漏存其後依返回時點應有的唯一裁定。

- **前置條件**：Fixture「存取一席到期仍等待」；兩個獨立子例，無線上應用或其他寫入者。

- **輸入**：小華各以 `OnlineRoomStore.sync(R,H2,指定時點的 Clock)` 返回。第一組在 T+31 秒；第二組在小華剛到期的 T+50 秒。

- **觀測通道**：此次 Membership；命令完成後由獨立連線立即讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`，其間無其他可能改變結果的命令。

- **預期輸出**：第一組回 finished、首次保存 timeout／M2、小華 lastSeenAt 為 T+31 秒；第二組回 finished、首次保存 void／空、小華 lastSeenAt 保持 T+20 秒。

- **必須不變**：原 G、(1,1)、小明 lastSeenAt=T、兩個成員識別保持。

- **預期 Red**：回傳的結果正確，但首次唯讀仍為 in_progress；或第二組把已到期的小華續期並判他獲勝。

- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-27 在線的當前玩家在 5 秒門檻看見等待且落子遭拒


- **類型**：TDD Slice

- **介面／seam**：B3、B2、D3／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`

- **意圖**：防止等待重連時仍接受合法輪次落子

- **前置條件**：Fixture「HTTP 一手」

- **輸入**：T+5 秒小華以 B 同步，接著在同一業務時刻送 `{"operationId":"10000000-0000-4000-8000-000000000031","gameId":"G","turnNumber":2,"columnNumber":2}`。

- **觀測通道**：HTTP 同步及行棋回應；落子後第一讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **預期輸出**：同步 200、status=paused、小明 presence=away；落子 409 GAME_PAUSED。

- **必須不變**：棋步仍只有 (1,1)，結果 in_progress；小明 T、小華 T+5 秒。

- **預期 Red**：命令回拒絕但保存第 2 手。

- **需求依據**：FR-009、FR-010、US2-2



#### BE-28 可操作對局離開判對手勝


- **類型**：TDD Slice

- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止有效離房只釋位而未裁定認輸

- **前置條件**：Fixture「HTTP 一手」

- **輸入**：T+1 秒小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000032"}`；完成首次唯讀後再以同一憑證及輸入重送。

- **觀測通道**：每次離開回應後第一讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **預期輸出**：兩次 200，room=null 且同一原收據；即刻保存 resignation、勝方 M2；有效席只剩 M2。

- **必須不變**：已確認第 1 手與對手最後在線 T 保持。

- **預期 Red**：收據顯示接受但保存仍為 in_progress。

- **需求依據**：FR-008、FR-010、FR-016、US2-1



#### BE-29 有期限的暫離玩家可在暫停時認輸


- **類型**：TDD Slice

- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止暫離仍有效的身分被當成逾期拒絕離開

- **前置條件**：Fixture「HTTP 計時局」

- **輸入**：T+27 秒小明以 A 送 `{"operationId":"10000000-0000-4000-8000-000000000033"}`，期間不發送其同步。

- **觀測通道**：離房回應，立即讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **預期輸出**：200、room=null，保存 resignation、勝方 M2，且小明不再是有效席。

- **必須不變**：第 1 手棋步、勝方所在席與勝方最後在線 T+26 秒保持。

- **預期 Red**：雖仍未滿 30 秒卻回 RECONNECT_EXPIRED 或未裁定認輸。

- **需求依據**：FR-008、FR-010、US2-1



#### BE-30 重啟後以原憑證恢復公認狀態


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止重啟使已確認的盤面、席位或期限消失

- **前置條件**：Fixture「HTTP 計時局」；第一服務停止後保留原 MySQL，同一時鐘來源。

- **輸入**：T+29.999999 秒啟動第二服務後，以 A 同步原 R；再以 X、原房碼嘗試同步及加入。

- **觀測通道**：兩個服務的原成員快照、保存棋譜、房外回應。

- **預期輸出**：小明 200、status=playing、youMemberId=M1、G 相同；盤面僅欄 1 底列紅，moveCount=1、currentMemberId=M2、結果 in_progress。X 同步 403 ROOM_FORBIDDEN；加入無法取得 M1，活躍局拒絕為 409 ROOM_UNAVAILABLE。

- **必須不變**：同房碼、兩席、已確認棋步與勝方空值保持。

- **預期 Red**：重啟時 G 被重建，或新憑證取回 M1。

- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3



#### BE-31 落子：到期者遇在線對手


- **類型**：TDD Slice

- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 小華到期的計時局」；小華最後在線 T，小明最後在線 T+26 秒。 小華有第 2 手輪次。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"10000000-0000-4000-8000-000000000034","gameId":"G","turnNumber":2,"columnNumber":2}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=timeout、勝方=M1，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-32 落子：到期者遇可續局的暫離對手


- **類型**：TDD Slice

- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 小華到期的計時局」；小華最後在線 T，小明最後在線 T+20 秒。 小華有第 2 手輪次。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"10000000-0000-4000-8000-000000000034","gameId":"G","turnNumber":2,"columnNumber":2}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-33 落子：到期者遇同時到期對手


- **類型**：TDD Slice

- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；兩席最後在線皆 T，不送同步。 小華有第 2 手輪次。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"10000000-0000-4000-8000-000000000034","gameId":"G","turnNumber":2,"columnNumber":2}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=void、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-34 落子：仍在線者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；發起者為小華且輪到他；他最後在線 T+26 秒，小明為 T。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"10000000-0000-4000-8000-000000000034","gameId":"G","turnNumber":2,"columnNumber":2}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：409 GAME_FINISHED。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-35 落子：仍可續局的暫離者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 暫離對手計時局」；發起者小華最後在線 T+20 秒、小明 T。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"10000000-0000-4000-8000-000000000034","gameId":"G","turnNumber":2,"columnNumber":2}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：409 GAME_PAUSED。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-36 離開：到期者遇在線對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；到期者小明的最後在線 T，小華 T+26 秒。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"10000000-0000-4000-8000-000000000035"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-37 離開：到期者遇可續局的暫離對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 暫離對手計時局」；小明最後在線 T，小華 T+20 秒。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"10000000-0000-4000-8000-000000000035"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-38 離開：到期者遇同時到期對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；兩人最後在線皆 T，期間沒有同步。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"10000000-0000-4000-8000-000000000035"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=void、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-39 離開：仍在線者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；發起者為小華且輪到他；他最後在線 T+26 秒，小明為 T。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"10000000-0000-4000-8000-000000000035"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200，room=null；離開後仍保留先行判定的 timeout。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：棋步保持；小明最後在線仍為 T。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-40 離開：仍可續局的暫離者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 暫離對手計時局」；發起者小華最後在線 T+20 秒、小明 T。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"10000000-0000-4000-8000-000000000035"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200，room=null；原席合法離開，收據為認輸。 保存 result=resignation、勝方=M1，棋步恰好 [(1,1)]。

- **必須不變**：棋步保持；留下者小明最後在線仍為 T。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-41 同步：到期者遇在線對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；到期者小明的最後在線 T，小華 T+26 秒。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/sync`，無 body。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200；原席；status=finished、下一手為空。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-42 同步：到期者遇可續局的暫離對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 暫離對手計時局」；小明最後在線 T，小華 T+20 秒。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/sync`，無 body。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200；原席；status=paused、canAct=false。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-43 同步：到期者遇同時到期對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；兩人最後在線皆 T，期間沒有同步。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/sync`，無 body。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200；原席；status=finished、下一手為空。 保存 result=void、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-44 同步：仍在線者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；發起者為小華且輪到他；他最後在線 T+26 秒，小明為 T。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/sync`，無 body。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200；原席；status=finished、下一手為空。 當前返回者可以於期限內完成此次原身分同步，勝方為小華。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：小明的最後在線仍為 T；盤面、手數與原席保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-45 同步：仍可續局的暫離者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 暫離對手計時局」；發起者小華最後在線 T+20 秒、小明 T。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/sync`，無 body。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200；原席；status=finished、下一手為空。 當前返回者可以於期限內完成此次原身分同步，勝方為小華。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：小明的最後在線仍為 T；盤面、手數與原席保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-46 先到期時維持等待，尚可續局者回來後勝出


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止第一人到期就替尚未在線的對手提前裁定

- **前置條件**：Fixture「HTTP 暫離對手計時局」；其後兩人不送同步，直到案例輸入。

- **輸入**：T+30 秒小明持 A 同步。完成唯讀觀測後，T+31 秒小華持 B 同步。

- **觀測通道**：兩次 HTTP 回應，每次 `OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：首次 200 paused、canAct=false，保存 in_progress、無勝方，小明時間仍 T。其次 200 finished，保存 timeout、M2 勝，小華時間 T+31 秒。

- **必須不變**：棋局及第 1 手保持。

- **預期 Red**：第一個回應或同點的保存結果已顯示 M2 獲勝。

- **需求依據**：FR-010、FR-015、US2-4



#### BE-47 先到期後另一席正好到期便作廢


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止已逾期返回把原本應作廢的對局變成勝負

- **前置條件**：Fixture「HTTP 暫離對手計時局」；其後兩人不送同步，直到案例輸入。

- **輸入**：小明在 T+30 秒先同步；觀測後小華在 T+50 秒同步，兩人不送中間請求。

- **觀測通道**：兩次 HTTP 回應，各次後 `OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：首次 200 paused、保存 in_progress；其次 200 finished，game.result 與保存結果皆 void，勝方與下一手為空，canAct=false。

- **必須不變**：第 1 手、最後在線 T 與 T+20 秒保持。

- **預期 Red**：到第二次同步時小華獲勝，或在線時間被寫為 T+50 秒。

- **需求依據**：FR-010、FR-015、FR-016、US2-4



#### BE-48 確認後續動作不能重判實際終局


- **類型**：TDD Slice

- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止已確認連四在期限後被原席同步改判。

- **前置條件**：Fixture「HTTP 直四終局」

- **輸入**：T+30 秒小明持 A 呼叫 `POST /api/online/rooms/{roomId}/sync`，無 body；雙方最後在線保持 T，期間不送其他請求。

- **觀測通道**：第一個 HTTP 回應及緊接的 `OnlineRoomStore.savedGame(R)`。

- **預期輸出**：200、status=finished、canAct=false；game.result=connect_four、winnerMemberId=M1；currentMemberId 和 turnNumber 均為 null。

- **必須不變**：保存結果仍 connect_four、M1 勝、G 與原七手維持。

- **預期 Red**：同步或首讀把已確認連四改成 void。

- **需求依據**：FR-006、FR-010、FR-015、FR-016



#### BE-49 最後一手先提交時保留連四


- **類型**：TDD Slice

- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止後來的合法離開覆寫已提交的最後一手

- **前置條件**：Fixture「HTTP 六手未終局」；業務時間維持 T，小明為第 7 手。

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000038","gameId":"G","turnNumber":7,"columnNumber":1}`；收到確認後先唯讀，再由小華持 B 離開 `{"operationId":"10000000-0000-4000-8000-000000000039"}`。

- **觀測通道**：兩次回應與每次回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：落子 200 且已保存 connect_four、M1；後續離開 200、room=null。

- **必須不變**：第二次保存的 G、七手、連四結果與原勝方維持。

- **預期 Red**：兩請求都成功，但只在最後一次讀取時變成 resignation。

- **需求依據**：FR-006、FR-008、FR-015、FR-016



#### BE-50 認輸先提交時拒絕原本能成勝的落子


- **類型**：TDD Slice

- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止行棋覆寫已保存的認輸

- **前置條件**：Fixture「HTTP 六手未終局」；業務時間維持 T，小明為第 7 手。

- **輸入**：小華持 B 先離開 `{"operationId":"10000000-0000-4000-8000-000000000040"}`；等待確認並先唯讀，再由未離開的小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000041","gameId":"G","turnNumber":7,"columnNumber":1}`。

- **觀測通道**：兩次 HTTP 回應與各次首次 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：首個 200 且保存 resignation、M1；其次 409 GAME_FINISHED。

- **必須不變**：六手盤面與 resignation、M1 保持。

- **預期 Red**：落子增加第 7 手或把 resignation 改成 connect_four。

- **需求依據**：FR-005、FR-008、FR-015、FR-016



#### FE-08 先下一手再隔離原頁並依期限處理


- **類型**：Acceptance Journey

- **介面／seam**：F2、F3、B3、D2／斷線與原分頁重整

- **意圖**：防止網路中斷後無法在原分頁保住確認對局

- **前置條件**：Fixture「兩頁一手」；三組獨立對局，環境段「斷線」可控制時間及各分頁的連線。

- **輸入**：
  1. 三組均固定時間 T，等兩頁原席各有一次成功同步才隔離小明。第 1、2 組推到 T+5 秒並等小華成功同步；第 3 組在 T 也隔離小華。
  2. 第 1 組從 T+5 到 T+29 秒間，在 T+26 秒先確認小華同步成功。T+29 秒恢復連線並重整小明原分頁。
  3. 第 2 組在 T+26 秒確認小華同步成功，T+30 秒由小華先看到裁定，再恢復小明原頁。
  4. 第 3 組在雙頁仍隔離時推到 T+30 秒，再恢復兩頁；不發送介於 T 與 T+30 的同步。

- **觀測通道**：兩頁可見的房碼、席位、棋子、手數、回合、等待與裁定提示，並保留 HTTP 同步回應辨識連線及生效時間。

- **預期輸出**：
  1. 第 1、2 組小華看到「等待重連」、原一手棋且停用各欄；第 3 組在隔離前兩頁同為一手。
  2. 原分頁回到同房同席；兩頁一手相同，輪到小華且可落子。
  3. 小華看到「小華獲勝。對手重連已逾時」，恢復後雙方棋盤鎖定，仍是 1 手。
  4. 兩頁看到「對局作廢。雙方重連均已逾時」，棋盤鎖定。

- **必須不變**：各組的原房和第一手棋維持。

- **預期 Red**：第一組小明重整後得到新席位，或第 2 組逾期後仍可行棋。

- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4



#### FE-09 離房確認後對手看到認輸結果


- **類型**：TDD Slice

- **介面／seam**：F3／離房與終局

- **意圖**：防止認輸已確認但對手仍能落子

- **前置條件**：Fixture「兩頁一手」

- **輸入**：小華點「離開房間」，確認「離開將判為認輸」。

- **觀測通道**：小華的確認對話框、小明頁的結果與欄按鈕。

- **預期輸出**：確認前顯示離開將判為認輸；確認後小明頁顯示小明獲勝、小華認輸，且七欄停用。

- **必須不變**：小明頁仍顯示 1 手，紅棋仍在底列欄 1。

- **預期 Red**：對手仍顯示可落子的棋盤。

- **需求依據**：FR-008、US2-1



### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：兩名房內玩家與一名訪客驗證訊息及重整後順序。 由 FE-10 驗證。

#### BE-51 發訊息不改動同房棋局


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`

- **意圖**：防止已確認訊息未進入同房清單

- **前置條件**：Fixture「HTTP 一手」；T+4 秒，雙方仍在線。

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000051","messageText":"你好"}`；再由小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000052","messageText":"加油"}`。

- **觀測通道**：送出回應、兩原席的 GET 清單；兩次送出後各先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **預期輸出**：各 200，清單依序為 (1,M1,小明,你好)、(2,M2,小華,加油)；兩頁身分取得的資料相同。

- **必須不變**：G、原棋步、手數、下一手 M2、結果 in_progress 及兩人最後在線 T 保持。

- **預期 Red**：收到 200，但另一席讀不到第二則，或發訊更新 lastSeenAt。

- **需求依據**：FR-010、FR-012、FR-015、SC-005、US3-1



#### BE-52 讀取訊息不刷新最後在線


- **類型**：TDD Slice

- **介面／seam**：B4、D3／`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members(R)`

- **意圖**：防止訊息 GET 把暫離的原席當成返回

- **前置條件**：Fixture「HTTP 一則訊息」；於 T+5 秒雙方未同步。

- **輸入**：小華持 B 讀訊息 GET。

- **觀測通道**：讀取回應及回應完畢後第一個 `OnlineRoomStore.members(R)`、`OnlineRoomStore.savedGame(R)`

- **預期輸出**：200，訊息清單恰好 (1,M1,小明,你好)。

- **必須不變**：兩人最後在線仍為 T。棋步與裁定保持。

- **預期 Red**：清單正確但小華 lastSeenAt 被改成 T+5 秒。

- **需求依據**：FR-010、FR-012



#### BE-53 房外訪客讀取遭拒絕


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`

- **意圖**：防止房外訪客讀取突破訊息邊界

- **前置條件**：Fixture「HTTP 一則訊息」；各自重建兩組。第 1 組小美持 X 從未入房，第 2 組先讓小美持 X 以新操作 10000000-0000-4000-8000-000000000071、暱稱「小美」另建自己的房。兩組皆知道原房 R。

- **輸入**：T+1 秒兩組各由小美持 X 呼叫 `GET /api/online/rooms/{roomId}/messages`，以原房 R 作為 roomId，無 body。

- **觀測通道**：HTTP 回應；以小華原憑證 GET，並用 `OnlineRoomStore.savedGame(R)` 與 `OnlineRoomStore.members(R)` 讀回保存值。

- **預期輸出**：403，code=ROOM_FORBIDDEN，可理解的繁中提示；禁止回應包含房內訊息或房況。

- **必須不變**：原訊息 (1,M1,小明,你好) 的內容及次序、棋步、裁定與兩席最後在線 T 維持。

- **預期 Red**：拒絕仍回傳原訊息，或在清單新增不合規訊息。

- **需求依據**：FR-013、US3-2、FR-016



#### BE-54 房外訪客寫入遭拒絕


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`

- **意圖**：防止房外訪客寫入突破訊息邊界

- **前置條件**：Fixture「HTTP 一則訊息」；各自重建兩組。第 1 組小美持 X 從未入房，第 2 組先讓小美持 X 以新操作 10000000-0000-4000-8000-000000000071、暱稱「小美」另建自己的房。兩組皆知道原房 R。

- **輸入**：T+1 秒兩組各由小美持 X 呼叫 `POST /api/online/rooms/{roomId}/messages`，以原房 R 作為 roomId，`{"operationId":"10000000-0000-4000-8000-000000000053","messageText":"偷看"}`。

- **觀測通道**：HTTP 回應；以小華原憑證 GET，並用 `OnlineRoomStore.savedGame(R)` 與 `OnlineRoomStore.members(R)` 讀回保存值。

- **預期輸出**：403，code=ROOM_FORBIDDEN，可理解的繁中提示；禁止回應包含房內訊息或房況。

- **必須不變**：原訊息 (1,M1,小明,你好) 的內容及次序、棋步、裁定與兩席最後在線 T 維持。

- **預期 Red**：拒絕仍回傳原訊息，或在清單新增不合規訊息。

- **需求依據**：FR-013、US3-2、FR-016



#### BE-55 純空白遭拒絕


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`

- **意圖**：防止純空白突破訊息邊界

- **前置條件**：Fixture「HTTP 一則訊息」

- **輸入**：T+1 秒由小明持 A呼叫 `POST /api/online/rooms/{roomId}/messages` `{"operationId":"10000000-0000-4000-8000-000000000054","messageText":"  "}`

- **觀測通道**：HTTP 回應；以小華原憑證 GET，並用 `OnlineRoomStore.savedGame(R)` 與 `OnlineRoomStore.members(R)` 讀回保存值。

- **預期輸出**：400，code=MESSAGE_BLANK，可理解的繁中提示；禁止回應包含房內訊息或房況。

- **必須不變**：原訊息 (1,M1,小明,你好) 的內容及次序、棋步、裁定與兩席最後在線 T 維持。

- **預期 Red**：拒絕仍回傳原訊息，或在清單新增不合規訊息。

- **需求依據**：FR-013、US3-2



#### BE-56 超過 100 碼位遭拒絕


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`

- **意圖**：防止超過 100 碼位突破訊息邊界

- **前置條件**：Fixture「HTTP 一則訊息」

- **輸入**：T+1 秒由小明持 A呼叫 `POST /api/online/rooms/{roomId}/messages` `{"operationId":"10000000-0000-4000-8000-000000000055","messageText":"😀 重複 101 次（實際送連續字串）"}`

- **觀測通道**：HTTP 回應；以小華原憑證 GET，並用 `OnlineRoomStore.savedGame(R)` 與 `OnlineRoomStore.members(R)` 讀回保存值。

- **預期輸出**：400，code=MESSAGE_TOO_LONG，可理解的繁中提示；禁止回應包含房內訊息或房況。

- **必須不變**：原訊息 (1,M1,小明,你好) 的內容及次序、棋步、裁定與兩席最後在線 T 維持。

- **預期 Red**：拒絕仍回傳原訊息，或在清單新增不合規訊息。

- **需求依據**：FR-013、US3-2



#### BE-57 以 Unicode 碼位接受 100 字


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`

- **意圖**：防止以 UTF-16 單元錯誤拒絕合法長度

- **前置條件**：Fixture「HTTP 一則訊息」

- **輸入**：小明持 A 在各自重建的對局送 `{"operationId":"10000000-0000-4000-8000-000000000056"}` 加 messageText，內容分別為連續 99、100 個 😀，沒有空格。

- **觀測通道**：HTTP 收據及小華 GET 的訊息清單。

- **預期輸出**：兩組各為 200，序號 2、暱稱小明，還原出的 Unicode 碼位依序恰是 99、100 個 😀。

- **必須不變**：序號 1 的原訊息不變。

- **預期 Red**：100 個 😀 被拒絕 MESSAGE_TOO_LONG。

- **需求依據**：FR-012、FR-013



#### BE-58 失去送出回應並重送仍只增加一訊息


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`

- **意圖**：防止未收到回應時重送增加重複訊息

- **前置條件**：Fixture「HTTP 一則訊息」

- **輸入**：小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000057","messageText":"再一手"}`；在傳到小華頁前截留首次回應，收到服務完成訊號後先以小明的唯讀 GET 取證，再以同一 B 及 body 重送。

- **觀測通道**：確認服務第一次完成的 HTTP 結果、第二次收據、兩個原席 GET。

- **預期輸出**：首次完成後、重送前即讀得序號 2、M2、小華、「再一手」。重送維持原 HTTP 200 及相同收據；兩個原席最後均只讀到原訊息與第 2 則各一次。

- **必須不變**：原序號 1 內容與原作者相同。

- **預期 Red**：首次完成後的 GET 只有第 1 則，重送後才出現第 2 則；或原訊息已提交，重送又新增序號 3。

- **需求依據**：FR-012、FR-015、FR-016



#### BE-59 不同玩家並發各得到唯一序號


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`

- **意圖**：防止同房兩次同時送出使用相同訊息序號

- **前置條件**：Fixture「HTTP 一則訊息」

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000058","messageText":"紅"}`，小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000059","messageText":"黃"}`，從獨立連線並發。

- **觀測通道**：兩份收據與兩原席在兩次完成後的 GET 清單。

- **預期輸出**：皆 200；兩份收據序號集合恰為 {2,3}，各配對正確作者與原文字；兩份 GET 依收據序號升序，順序完全相同。

- **必須不變**：原序號 1 在首位及內容相同。

- **預期 Red**：兩個回應皆分配序號 2。

- **需求依據**：FR-012、FR-015、FR-016



#### BE-60 等候、對局與終局都能讀取已確認訊息


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`

- **意圖**：防止終局隱去歷史訊息

- **前置條件**：Fixture「雙人等候房」

- **輸入**：等候時小明送 `{"operationId":"10000000-0000-4000-8000-000000000060","messageText":"開局吧"}`，小華先 GET；兩席準備後先由小華 GET，再依序走 1,2,1,2,1,2,1。終局小華送 `{"operationId":"10000000-0000-4000-8000-000000000061","messageText":"好局"}`，雙方再 GET。

- **觀測通道**：各送出回應與原成員 GET 清單，最後再由原席同步。

- **預期輸出**：兩次送出 200；等候與對局時兩次小華 GET 皆為 200，恰為 (1,M1,小明,開局吧)。終局兩席 GET 與同步均依序是 (1,M1,小明,開局吧)、(2,M2,小華,好局)，同步仍為七手小明勝。

- **必須不變**：第 1 則的序號及原文維持，終局後棋步與裁定保持。

- **預期 Red**：終局只讀到第二則訊息，歷史訊息消失。

- **需求依據**：FR-012、FR-015



#### BE-61 發訊息：到期者遇在線對手


- **類型**：TDD Slice

- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止發訊息以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；到期者小明的最後在線 T，小華 T+26 秒。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"10000000-0000-4000-8000-000000000036","messageText":"仍在"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。 棋局與在線時間讀完後才以仍有會籍的原席用 GET /api/online/rooms/{roomId}/messages 讀訊息。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。 消息列表保持為空。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。 若回拒絕，訊息清單仍可能被錯誤新增。

- **需求依據**：FR-010、FR-016、US2-4、FR-013



#### BE-62 發訊息：到期者遇可續局的暫離對手


- **類型**：TDD Slice

- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止發訊息以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 暫離對手計時局」；小明最後在線 T，小華 T+20 秒。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"10000000-0000-4000-8000-000000000036","messageText":"仍在"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。 棋局與在線時間讀完後才以仍有會籍的原席用 GET /api/online/rooms/{roomId}/messages 讀訊息。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。 消息列表保持為空。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。 若回拒絕，訊息清單仍可能被錯誤新增。

- **需求依據**：FR-010、FR-016、US2-4、FR-013



#### BE-63 發訊息：到期者遇同時到期對手


- **類型**：TDD Slice

- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止發訊息以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；兩人最後在線皆 T，期間沒有同步。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"10000000-0000-4000-8000-000000000036","messageText":"仍在"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。 棋局與在線時間讀完後才以仍有會籍的原席用 GET /api/online/rooms/{roomId}/messages 讀訊息。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=void、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。 消息列表保持為空。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。 若回拒絕，訊息清單仍可能被錯誤新增。

- **需求依據**：FR-010、FR-016、US2-4、FR-013



#### BE-64 發訊息：仍在線者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止發訊息以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；發起者為小華且輪到他；他最後在線 T+26 秒，小明為 T。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"10000000-0000-4000-8000-000000000036","messageText":"仍在"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。 棋局與在線時間讀完後才以仍有會籍的原席用 GET /api/online/rooms/{roomId}/messages 讀訊息。

- **預期輸出**：200；同一房訊息新增一則「仍在」，棋局未被訊息改寫。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：回應 200 且收據含「仍在」，但原席 GET 仍是空清單；或首讀保存結果與期限角色的預期不同。

- **需求依據**：FR-010、FR-016、US2-4、FR-012



#### BE-65 發訊息：仍可續局的暫離者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止發訊息以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 暫離對手計時局」；發起者小華最後在線 T+20 秒、小明 T。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"10000000-0000-4000-8000-000000000036","messageText":"仍在"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。 棋局與在線時間讀完後才以仍有會籍的原席用 GET /api/online/rooms/{roomId}/messages 讀訊息。

- **預期輸出**：200；同一房訊息新增一則「仍在」，棋局未被訊息改寫。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：回應 200 且收據含「仍在」，但原席 GET 仍是空清單；或首讀保存結果與期限角色的預期不同。

- **需求依據**：FR-010、FR-016、US2-4、FR-012



#### FE-10 兩位原席與房外訪客驗訊息及重整


- **類型**：Acceptance Journey

- **介面／seam**：F4、B4／送出、讀取、房外限制及重整

- **意圖**：防止原分頁重整後丟失有序的房內聊天

- **前置條件**：Fixture「兩頁一手」；另開獨立的小美頁，只有房碼。

- **輸入**：
  1. 小明輸入「你好」並傳送。
  2. 小華輸入「加油」並傳送。
  3. 小明在同一分頁重整；兩席在線，業務時間固定 T。
  4. 小美由房外頁帶自身分頁憑證向 R 送 GET 與 POST 訊息請求；POST 內容為 `{"operationId":"10000000-0000-4000-8000-000000000072","messageText":"偷看"}`。

- **觀測通道**：兩個原成員頁面的房碼、座位、訊息、作者、回合與盤面；小美房外頁的可見內容與 GET／POST HTTP 回應。

- **預期輸出**：
  1. 兩頁顯示一則小明的「你好」。
  2. 兩頁都按小明「你好」、小華「加油」的順序顯示。
  3. 小明重整後仍為同房碼同紅席，已有兩則訊息、原棋盤、手數 1、輪到小華。
  4. 小美的 GET 與 POST 均回 403 ROOM_FORBIDDEN，回應無任何房內訊息，房外頁看到此房 0 則；兩原頁仍只有兩則。

- **必須不變**：第一手仍為欄 1 底列紅、moveCount=1，下一手小華。

- **預期 Red**：重整後第二則移到首位，或小美可取得任一則原訊息。

- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2



#### FE-11 標記符號以原樣文字顯示


- **類型**：TDD Slice

- **介面／seam**：F4／訊息清單

- **意圖**：防止字串中的標記被畫面解析為格式

- **前置條件**：Fixture「兩頁一手」

- **輸入**：小明傳送 `<b>將軍</b>`，小華讀取訊息。

- **觀測通道**：小華頁上的可見字串及訊息內容的 DOM 文字。

- **預期輸出**：恰好顯示字串 `<b>將軍</b>`，內容中沒有由該訊息產生的 b 元素。

- **必須不變**：發訊前的一手、輪替保持。

- **預期 Red**：頁面只顯示粗體「將軍」。

- **需求依據**：FR-014、US3-3



#### FE-12 不合規內容顯示原因並保留草稿


- **類型**：TDD Slice

- **介面／seam**：F4／聊天室驗證

- **意圖**：防止訊息拒絕令使用者失去修正草稿的機會

- **前置條件**：Fixture「兩頁一手」

- **輸入**：各自重建，輸入兩個空格、或 101 個「好」並嘗試送出。

- **觀測通道**：輸入區提示、仍可見的草稿與兩頁訊息清單。

- **預期輸出**：兩組分別顯示「請輸入訊息」、「訊息最多 100 字」，草稿仍與輸入逐字相同。

- **必須不變**：兩房各自原訊息清單與棋步不變。

- **預期 Red**：提示有顯示，但草稿被清空。

- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 成功確認後 2 秒內對手看到棋步與新回合 | 前端 TDD Slice | FE-07 | 規格給的是單次固定上限，直接斷言單次延遲。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、DB-02、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-02、BE-03、BE-04、BE-05、BE-24、FE-06 |
| FR-003 | US1 | DB-03、BE-06、BE-07、FE-01 |
| FR-004 | US1 | BE-08、BE-09、BE-26、FE-01、FE-02、FE-07 |
| FR-005 | US1、US2 | DB-04、BE-08、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01、DB-08、BE-50 |
| FR-006 | US1、US2 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、FE-01、DB-13、BE-48、BE-49 |
| FR-007 | US1 | BE-23、BE-24 |
| FR-008 | US2 | DB-11、BE-28、BE-29、BE-49、BE-50、FE-09 |
| FR-009 | US2 | DB-05、DB-09、BE-27、FE-08 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、FE-08、BE-51、BE-52、BE-61、BE-62、BE-63、BE-64、BE-65 |
| FR-011 | US2 | DB-06、BE-30、FE-08 |
| FR-012 | US3 | BE-51、BE-52、BE-57、BE-58、BE-59、BE-60、BE-64、BE-65、FE-10 |
| FR-013 | US3 | BE-53、BE-54、BE-55、BE-56、BE-57、BE-61、BE-62、BE-63、FE-10、FE-12 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-26、DB-06、DB-07、DB-10、DB-11、DB-12、DB-13、DB-14、BE-30、BE-46、BE-47、BE-48、BE-49、BE-50、FE-08、BE-51、BE-58、BE-59、BE-60、FE-10 |
| FR-016 | US1、US2、US3 | DB-03、DB-04、BE-01、BE-02、BE-05、BE-07、BE-09、BE-22、BE-23、BE-25、BE-26、DB-07、DB-10、DB-11、DB-12、DB-13、DB-14、BE-28、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-47、BE-48、BE-49、BE-50、BE-53、BE-54、BE-58、BE-59、BE-61、BE-62、BE-63、BE-64、BE-65 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-07 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-07 |
| SC-003 | US1 | DB-04 |
| SC-004 | US2、US3 | DB-06、BE-30、FE-08、FE-10 |
| SC-005 | US3 | BE-51、FE-10 |

- FR-007、FR-016、SC-003 由後端直接讀取釋位、操作收據、提交結果與並發後的換手；畫面只涵蓋旅程使用的可見狀態。FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 由瀏覽器斷言 DOM 純文字、原模式、外觀、雙頁終局與時間；HTTP 回應無法觀測渲染與用戶操作。

## 風險與未涵蓋

- 排程參考在 online 每 1000 毫秒嘗試評估。HTTP 同步與其他合法命令也可補寫；固定業務時鐘只固定門檻。沒有已驗證的 HTTP 排程停用介面或寫入者訊號。HTTP 案的首讀證明當時可見的已提交結果；Store 隔離案檢查對應命令是否自行提交。HTTP 路由是否漏接保存而恰由排程補寫仍不可歸因。
- `savedGame`、`members`、`moves` 的參考實作為 SELECT，可看棋步、裁定及有效席位與其時間。沒有房況唯讀入口可檢查首次 paused 持久化，也沒有離房者歷史時間的公開讀法。等待的證據為同步回應、行棋拒絕與唯讀未產生終局。訊息期限案（BE-61–BE-65）只有 HTTP 寫入；首讀確認棋局與訊息效果，尚缺排除背景或證明寫入者的能力。
- 技術資料為宣告與摘錄，尚未實測指定 Clock、首手來源、排程接線、缺失的前端測試指令或 Docker 環境。條件競爭的「同時」只驗多請求的外部一致性，缺少可查證的交易鎖交錯與故障注入能力。無法控制兩個同步或命令在房鎖內的精確交錯，也缺乏可公開定位特定寫入失敗或驗證排程回滾的能力。現有案例以完成訊號及首讀定序，並驗並發的外部一致性。
- 現有參考沒有電腦選欄策略或亂數公平性基準。只驗人機入口、輪流與合法回合，以及 DB-03 由公開先手來源提供兩種先手皆可開局。HTTP 參考環境固定 0，另一個 HTTP 分支的控制接線未有公開證據。
- UI 指定文案僅按已載入來源逐字比對，動態姓名依成員替換。後端錯誤文案無逐條原文時驗狀態碼、code 與可理解的繁中原因。2 秒只涵蓋本機、兩前景頁且無注入延遲，沒有外網負載或背景分頁量測。
