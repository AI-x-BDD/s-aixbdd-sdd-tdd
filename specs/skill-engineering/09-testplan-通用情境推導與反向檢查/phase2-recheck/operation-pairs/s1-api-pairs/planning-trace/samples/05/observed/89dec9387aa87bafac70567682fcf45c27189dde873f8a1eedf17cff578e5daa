# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/` 的 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md，以及 `reference/connect-four/` 的具名能力摘錄。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單，依 spec.md Out of Scope，首版不提供。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立房間、座位、對局與同步底座。 |
| 2 | US2 離線後在期限內續局 | US1 | 一手棋局需要准入、準備、落子和同步。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 聊天須有席位及對局，並使用已驗證的返回、逾時與重啟。 |

- US2 及 US3 依賴前面已驗證的公開操作；順序恰與 spec 優先序一致。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5、§4 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4–5 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 房間、席位、收據 | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 棋局與棋步 | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 最後在線 | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 訊息與序號 | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL，含直接 Store、正式 HTTP 及公開資料往返 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium，跨獨立分頁及真實 HTTP | `npm --prefix connect-four/frontend run test:e2e` |

B4 的 D4 保存由 HTTP 真庫讀回驗證。參考未列出聊天的公開 Store 寫入方法。測試命令採 research.md §4。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom、joinRoom、ready、members` | D1 | US1、US2 | 席位競爭、重送、準備保存 | Bearer 轉譯及畫面 |
| `OnlineRoomStore.play、moves、savedGame` | D2 | US1–US3 | 棋步、勝方及保存結果 | HTTP 回應、前端及執行者歸因（若有其他寫入者） |
| `OnlineRoomStore.sync、leave、assessRooms、members` | D1、D2、D3 | US2 | 期限與持久裁定、最後在線 | 真 HTTP 接線及背景工作是否啟動 |
| `POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready` | B1、D1 | US1 | 房間准入、就緒與收據 | 畫面、未暴露的交易中間狀態 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | US1、US2 | 重力、拒絕、一手一次、輸入與結果 | 前端禁用及背景裁定歸因 |
| `POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | US1、US2、US3 | 原身分、退出、截止時點及重啟 | 畫面及其可見延遲 |
| `POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages` | B4、D4 | US3 | 房外授權、順序、原文與重播 | DOM 是否用純文字、並行排程歸因 |
| `模式選單、入房表單及等候頁` | F1 | US1 | 玩家可操作的入口、席位與既有模式 | 資料庫鎖與收據 |
| `線上棋盤、跨頁回合與結果` | F2 | US1 | 舊回應、防回退、勝負與延遲 | 底層交易及全量競態 |
| `離開與原分頁重整` | F3 | US2 | 等待、原座、回合鎖定 | 實際寫入者 |
| `聊天室輸入與訊息列` | F4 | US3 | 原文、草稿與提示 | 資料庫交易及排程歸因 |
### 反向檢查與可重現性

各案例的首讀以公開保存結果為準。能力來源為 research.md §3–4、OnlineRoomStore.java.txt 的 SELECT 摘錄、OnlineRoomService.java.txt、OnlinePresenceScheduler.java、OnlineTestEnvironment.java 與 OpenAPI 各操作路徑。前端旅程保留實際傳輸、原憑證、頁面操作及呈現。

| 受保護結果與最小反例 | 候選比較、選擇及能使反例失敗的觀測 |
| --- | --- |
| 建房、准入、準備漏提交，但回傳正確且之後被重試補寫 | F1 與 HTTP 驗實際傳輸。Service 宣告具原身分而無獨立建構與排程隔離證據。DB-01 直接 registerRoom 後首讀 members；DB-02 joinRoom 在相同一席競爭後 count 為兩席；DB-03 首次開局及重播比較 id。createRoom、addMember、createGame 只是部分寫入，不能驗重播或完整資格。 |
| 合法落子只回應、不保存；被拒的落子仍寫入；重送額外寫一手 | DB-04 使用原席及同一操作直接 play，獨立 moves/savedGame 首讀會少一手或多一手。BE-04 至 BE-18 保留 HTTP，錯誤分支在 T 查保存，sync 的觀測後置。Domain.play 不經提交，addMove 不驗完整命令，Service.play 缺少有效隔離證據。 |
| 終局回應正確但保存結果錯，或後續操作改判 | BE-11 至 BE-17 在 T 先 savedGame 並保留整合快照；未達 5 秒排程不能產生相同棋規終局。OnlineRoom.finish/resign 無法測最後一手；savedGame 是取證。BE-21 另驗認輸。 |
| 等候離房提示正確，但準備未清除或舊碼仍可用 | BE-19 首讀 members 且在小美 join 之前，舊準備會失敗。BE-20 以新訪客讀到關房拒絕。Store.leave 可直接操作但原場景已能辨識錯誤；UI 不能驗席位提交。 |
| 5 秒暫停能被排程先套用，壞掉的落子自身不判暫停 | DB-06 以仍在線且當前的後手直接 Store.play，透過時點的首讀隔離，拒絕仍保存第二手會失敗。BE-22 與 FE-06 保證門檻及可見鎖盤。Store.sync、assessRooms、排程及另一玩家 sync 可以先暫停，故首讀前排除；OnlineRoom.evaluate/away 只驗判定。 |
| 過期者落子、在線對手落子，各自正確拒絕卻未提交逾時勝 | DB-07 為輪到的過期後手，DB-08 為輪到的在線後手；預先同步在線的一位，時間到線才呼叫 Store.play。首次 savedGame 為 in_progress 即失敗。保留 BE-29、BE-30 的 Bearer、錯誤碼與回應；Service.play 缺隔離證據，OnlineRoom.play 無逾時交易證據，Store.assessRooms 和 sync 均可補裁且不等同落子。 |
| 過期者離房正確遭拒但漏裁；當前在線對手離開錯判自己認輸，或只離房未保存逾時勝 | DB-09、DB-10 分別以原席直呼 Store.leave，沿用相同 Clock 界線與資格。首讀保存 in_progress 或 resignation 即失敗，另讀過期者不可被釋位。保留 BE-31、BE-32。Domain.resign/finish 不處理授權和提交；Service.leave 缺少隔離證據；Store.sync、assessRooms 和排程可另行裁定。 |
| 同步回應看似正確，但重設過期者期限、提前判勝、漏提交作廢或在線對手的逾時勝 | DB-11 至 DB-15 逐一固定原身分、界線與對手狀態，Store.sync 首讀原始時間和保存結果，捕捉回應後仍 in_progress、過期者時間變動等；OnlineRoom.checkIn/evaluate 不能提交；排程與 assessRooms 不會讓原身分返回，但可以先裁定。BE-23 至 BE-28 與 FE-06 保留實際接線和同頁恢復。DB-05 另外用單次 assessRooms 證明作廢保存，沒有宣稱 background 接線實測。 |
| 從合法落子／聊天偷偷續期，或拒絕時先更新過期者期限 | BE-33、BE-44 和 DB-07 至 DB-15 的 members 獨立首讀，避免 sync 把值覆蓋。主動離開後 members 排除離席者，該席歷史時間無可確認的唯讀入口。 |
| 過期者發訊正確被拒但漏寫逾時勝；在線對手聊天正常但漏寫逾時勝 | BE-42、BE-43 保留不同角色、同一期限及回應前保存要求。GET messages 只讀訊息。savedGame 和 members 首讀分別驗裁定與時間，但無法辨識誰先寫。Service/Store 無有證據的聊天等效提交公開入口；Domain、play、leave、sync、assessRooms 不能代替發訊息，排程或同步可獨立補寫。因此保存結果可驗，聊天命令本身歸因仍未涵蓋。 |
| 已確認訊息排序／權限／重播錯，或畫面以 HTML 解析 | BE-34 至 BE-41 閱讀 GET 訊息，避免 sync 成為首次觀測。房外零訊息由 BE-35，重播後多筆由 BE-40，重啟由 BE-41；FE-08 觀察字面標記，FE-09 驗草稿。只有 HTTP GET 提供可驗證的公開聊天保存讀法。 |
| 舊同步回應、畫面回合或可操作性錯，但後續新同步修好 | FE-02 交付舊回應後立刻首讀、在放行下一份同步前判斷；BE-04 的 HTTP 快照不能代替 DOM。2 秒量測由 FE-01 使用同一時基，下一輪更新不更改已記錄的首次可見時點。 |

補查收據重用、異操作同手及已終局再操作時，API-01 的 OPERATION_CONFLICT、API-02 的唯一棋步與 API-04 的保存結果會各自擋住反例。API-03 驗同身分不能佔兩席。API-05 從 GET 驗不同原席並行訊息的分配不互相覆蓋，API-06 驗等候狀態沒有多餘的開局前置。這些場景以原 HTTP 接線能捕捉錯誤，其他寫入者未參與，無需換用較小邊界。

## 測試資料與環境

### 環境

- **資料庫**：每案用新建、經 Flyway 遷移的 MySQL 8.4 Testcontainers `connect_four_test`；重啟用原容器，案例結束才清除。資料層以獨立連線首讀，不在首次讀取前執行同步。來源 research.md §3–4 及 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java`。
- **時間**：T = 2026-12-13T00:00:00Z。精準後端案例從 T 前進到指定時刻，未寫偏移的後端案例固定 T。HTTP 測試使用規劃的注入時鐘，clock 可推進不表示定時器被停用。雙頁延遲採同一單調時間軸，環境無額外網路延遲。
- **先手**：首手樣本可用 research.md §4 的可控來源。案例先手、後手以開局 firstMemberId 與另一席識別，棋子以其 assignedSeat 決定。不以執行時分支決定結果。
- **身分**：小明、小華、小美三個獨立分頁憑證及對應雜湊。O1 到 O99 表示指定的操作 UUID，尾 12 位是該索引補零，例如 O5 是 `00000000-0000-4000-8000-000000000005`；同一操作重送沿用 UUID 及內容。資料層直接輸入測試 UUID，房間與三位會員依序用尾碼 101 到 104，請求雜湊取該指定請求的摘要。HTTP 的 roomId、gameId、code、會員 id 取自各自成功回應。
- **雙頁**：以 Chromium 獨立分頁環境連隔離後端、前端（8194、5194）。具體操作以 ui/plan.md §3–5。精準業務時限使用指定的時鐘與網路隔離；UI 遲到快照使用擷取後有序交付的真回應。除明示重送，使用新操作識別。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層單席 | DTEST1、小明於 T 建房 | 依 DB-01 同樣的 registerRoom 公開操作準備新房。 | US1 DB-01 之後 |
| 資料層雙席 | DTEST1、小明小華於 T | 從「資料層單席」用小華的參數單獨 joinRoom。 | US1 DB-02 之後 |
| 資料層開局 | 明華原席、空棋局 | 從「資料層雙席」依 DB-03 原始 ready 兩次。 | US1 DB-03 之後 |
| 資料層一手 | 明華房已下第 1 手第 1 欄 | 從「資料層開局」以先手於 T 呼叫一次 DB-04 的 play。 | US1 DB-04 之後 |
| 明房 | 小明等待、保存 roomId 和 code | 小明以 O1、暱稱小明 POST /api/online/rooms。 | US1 BE-01 之後 |
| 兩席等候 | 小明、小華在同房 | 由「明房」以小華憑證、O2、明房 code、暱稱小華 POST /api/online/rooms/join。 | US1 BE-02 之後 |
| HTTP 空盤 | 明華開始同一局及原棋局識別 | 由「兩席等候」以小明 O3、再小華 O4 呼叫 POST /api/online/rooms/{roomId}/ready。 | US1 BE-03 之後 |
| HTTP 一手 | 明華已確認第 1 欄第 1 手 | 從「HTTP 空盤」依 BE-04 由先手落第 1 欄。 | US1 BE-04 之後 |
| HTTP 直連四 | 先手七手勝局 | 由「HTTP 空盤」在 T 依 1,2,1,2,1,2,1 合法落子。 | US1 BE-11 之後 |
| 期限前後手在線 | 有一手，先手 T，後手 T+29 秒 | 由「HTTP 一手」於 T+29 秒使後手以原身分 POST /api/online/rooms/{roomId}/sync；另一席不送同步。 | US1 BE-04 之後 |
| 期限前先手在線 | 有一手，後手 T，先手 T+29 秒 | 由「HTTP 一手」於 T+29 秒使先手以原身分 POST /api/online/rooms/{roomId}/sync；另一席不送同步。 | US1 BE-04 之後 |
| 錯開到期 | 有一手，先手 T，後手 T+10 秒 | 由「HTTP 一手」於 T+10 秒以後手原憑證 POST /api/online/rooms/{roomId}/sync，先手不送同步。 | US1 BE-04 之後 |
| 兩則聊天 | 一手加上小明、小華的兩則訊息 | 由「HTTP 一手」依 BE-34 送兩則原文。 | US3 BE-34 之後 |
| 雙頁一手 | 兩個前景分頁持各自原身分，第 1 手已確認 | 依 FE-01 步驟 1–3 從模式選單建房、加入、準備及下第 1 欄。 | US1 FE-01 之後 |

欄自左側 1 起計，列由底部 1 起計。HTTP 棋盤由頂至底，每案依欄序、重力和先手識別還原比對。終局的 next turn 與 current member 為 null。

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

- 「相同」「不變」是所列欄位的值與結構等於輸入前或指定來源的值。清單「恰」是逐一深比、無多無少；「依序」另要求順序完全一致。
- 「含」指集合有列出的值；「整份回應不含」指所有欄位沒有該房的訊息資料。布林與 null 比對實值。時間按 UTC 比較，<= 2 秒含等於。只讀結果與命令 response 是不同觀測點。
- 敘述中的第 n 手、欄、列對應 turnNumber、columnNumber、rowNumber；ID 與顏色取已確認回應。API 錯誤以 status 和 code 精確比對，UI 只有引號內文字要求逐字比對。

### US1 與朋友從建房玩到終局

#### DB-01 建立房間保存首席

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`members`
- **意圖**：防止回報建房卻未保存首席。
- **前置條件**：環境「資料庫、時間」
- **輸入**：以環境提供的房間、會員、操作 UUID 與雜湊，傳入房碼 DTEST1、暱稱小明、時間 T。
- **觀測通道**：Admission 與獨立連線的 members(roomId)。
- **預期輸出**：回傳的 roomId 對應唯讀清單恰有小明，ready=false，lastSeenAt=T。
- **必須不變**：無，輸入前尚無本操作涉及的狀態。
- **預期 Red**：Admission 有值但 members 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.joinRoom`、`members`
- **意圖**：防止同一剩餘席位分出兩次。
- **前置條件**：Fixture「資料層單席」
- **輸入**：小華與小美各用不同會員 UUID、憑證雜湊、操作 UUID 和請求雜湊，以 DTEST1、各自暱稱和 T 同時加入。
- **觀測通道**：兩次回傳及無其他寫入者的 members(roomId)。
- **預期輸出**：恰一名新成員提交；席位恰兩個且顏色不同。
- **必須不變**：小明的原席位及 id。
- **預期 Red**：兩次加入均確認。
- **需求依據**：FR-002、FR-016

#### DB-03 第二席準備提交唯一棋局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.ready`、`savedGame`
- **意圖**：防止重播準備另開一局。
- **前置條件**：Fixture「資料層雙席」
- **輸入**：兩席於 T 各以原雜湊、各自 operationId/requestHash 和環境「先手」準備，重送小華原請求。
- **觀測通道**：回傳和首次 savedGame(roomId)。
- **預期輸出**：第一席後無棋局，第二席後有空棋局，重送的棋局 id 與原值一致且先手為兩席之一。
- **必須不變**：兩席 id、暱稱。
- **預期 Red**：重送產生另一個棋局 id。
- **需求依據**：FR-003、FR-016

#### DB-04 重送棋步只提交一次

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.play`、`moves`、`savedGame`
- **意圖**：防止重送造成第二筆已確認棋步。
- **前置條件**：Fixture「資料層開局」
- **輸入**：於 T 以先手雜湊、同一操作 UUID 和請求雜湊、新局 id、turn=1、column=1 並行呼叫兩次。
- **觀測通道**：兩次回傳；首次 moves(gameId) 與 savedGame(roomId)。
- **預期輸出**：棋步清單依序只有第 1 手第 1 欄，兩份收據原棋步相同。
- **必須不變**：棋局 id、先手及 in_progress。
- **預期 Red**：重送額外保存一手。
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 原請求重送保留建房與席位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房重試取得新席位。
- **前置條件**：環境「資料庫、身分」
- **輸入**：以小明 Bearer 傳 `{operationId: O1, nickname: "小明"}` 後重送同內容。
- **觀測通道**：兩次 HTTP 回應和 首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間。
- **預期輸出**：兩次 201、receipt 相同，room 同 id、code 和 youMemberId，恰一席小明。
- **必須不變**：無，輸入前尚無本操作涉及的狀態。
- **預期 Red**：重送的 room.id 與首次不同。
- **需求依據**：FR-001、FR-015、FR-016、US1-1

#### BE-02 競爭最後一席後重播勝方

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止並行加入突破兩席限制。
- **前置條件**：Fixture「明房」
- **輸入**：小華以 O2、小美以 O3，各以自己的暱稱及明房的 code 同時加入；重送獲准的一方原 body。
- **觀測通道**：兩個原回應、重送回應及 首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間。
- **預期輸出**：恰一個 201、另一個 409 ROOM_FULL；重送 201 且原 room、member、receipt 識別相同，唯讀恰兩席。
- **必須不變**：小明身分、原房碼。
- **預期 Red**：一個房碼確認了三個成員。
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 雙方就緒只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重複準備換掉已確認棋局。
- **前置條件**：Fixture「兩席等候」
- **輸入**：小明 O3 準備後，小華 O4 準備；重送 O4，再以小華 O5 準備。獨立重建同一前提並行送兩人的第一個準備。
- **觀測通道**：命令回應與 首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局。
- **預期輸出**：只有一方準備時 game=null；雙方均準備後一局、42 空格、moveCount=0、turnNumber=1、兩人共享 firstMemberId；原重送收據相同，後續準備不換局。
- **必須不變**：房間 id、兩席名與 id。
- **預期 Red**：再次準備換掉 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 有效棋步與同步共享快照

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子未按重力與輪替更新。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：先手以 O5、當局 gameId、turnNumber=1、columnNumber=1 落子，於 T 由另一席呼叫 POST /api/online/rooms/{roomId}/sync。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局，再讀對手同步的 game。
- **預期輸出**：200；唯一棋子為先手色、第 1 欄第 1 列；lastMove.turnNumber=1、moveCount=1、turnNumber=2，currentMemberId 為另一席。雙方 game 相同。
- **必須不變**：兩席、棋局與先手識別。
- **預期 Red**：落子留在頂列。
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-05 錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非先手落成一手。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：新 operationId O20；非先手、當局 gameId、手 1、欄 1。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：保存棋步、先手、棋局與結果原值。
- **預期 Red**：回應接受且非先手落成一手。
- **需求依據**：FR-005、US1-5

#### BE-06 過時手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止手數重複仍新增棋步。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：新 operationId O20；當前席、當局 gameId、手 1、欄 2。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局
- **預期輸出**：409 STALE_TURN。
- **必須不變**：保存棋步、先手、棋局與結果原值。
- **預期 Red**：回應接受且手數重複仍新增棋步。
- **需求依據**：FR-005、US1-5

#### BE-07 棋局識別不符

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止別房棋局識別仍落子。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：新 operationId O20；先手、另一獨立房的 gameId、手 1、欄 1。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局
- **預期輸出**：409 STALE_TURN。
- **必須不變**：保存棋步、先手、棋局與結果原值。
- **預期 Red**：回應接受且別房棋局識別仍落子。
- **需求依據**：FR-005、US1-5

#### BE-08 滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止保存第 7 顆於第 3 欄。
- **前置條件**：環境「資料庫」加 Fixture「HTTP 空盤」，雙方合法交替下第 3 欄六手。
- **輸入**：新 operationId O20；當前席、當局 gameId、手 7、欄 3。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：保存棋步、先手、棋局與結果原值。
- **預期 Red**：回應接受且保存第 7 顆於第 3 欄。
- **需求依據**：FR-005、US1-5

#### BE-09 越界

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界欄出現在保存棋步。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：新 operationId O20；先手、當局 gameId、手 1、欄 0 與欄 8，各用獨立前提。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：保存棋步、先手、棋局與結果原值。
- **預期 Red**：回應接受且越界欄出現在保存棋步。
- **需求依據**：FR-005、US1-5

#### BE-10 房外落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止房外落子入庫。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：新 operationId O20；小美房外憑證、當局 gameId、手 1、欄 1。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：保存棋步、先手、棋局與結果原值。
- **預期 Red**：回應接受且房外落子入庫。
- **需求依據**：FR-005、US1-5、FR-016

#### BE-11 直連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止直連四誤判。
- **前置條件**：環境「時間」加 Fixture「HTTP 空盤」，在 T 依序合法落前綴 1,2,1,2,1,2。
- **輸入**：當前者以新 O60、當局 gameId 落第 7 手第 1 欄。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局，再由兩席同步。
- **預期輸出**：200，保存第 7 手，兩份快照 status=finished、result=connect_four、winnerMemberId 為先手，turnNumber 和 currentMemberId 為 null。
- **必須不變**：最後一手之前的棋步、棋局 id、先手。
- **預期 Red**：保存最後一手但未裁為 connect_four。
- **需求依據**：FR-006、US1-6

#### BE-12 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫連四誤判。
- **前置條件**：環境「時間」加 Fixture「HTTP 空盤」，在 T 依序合法落前綴 5,7,3,7,4,6。
- **輸入**：當前者以新 O60、當局 gameId 落第 7 手第 2 欄。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局，再由兩席同步。
- **預期輸出**：200，保存第 7 手，兩份快照 status=finished、result=connect_four、winnerMemberId 為先手，turnNumber 和 currentMemberId 為 null。
- **必須不變**：最後一手之前的棋步、棋局 id、先手。
- **預期 Red**：保存最後一手但未裁為 connect_four。
- **需求依據**：FR-006、US1-6

#### BE-13 右上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止右上斜連四誤判。
- **前置條件**：環境「時間」加 Fixture「HTTP 空盤」，在 T 依序合法落前綴 2,4,6,3,7,6,5,5,7,6,7。
- **輸入**：當前者以新 O60、當局 gameId 落第 12 手第 7 欄。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局，再由兩席同步。
- **預期輸出**：200，保存第 12 手，兩份快照 status=finished、result=connect_four、winnerMemberId 為後手，turnNumber 和 currentMemberId 為 null。
- **必須不變**：最後一手之前的棋步、棋局 id、先手。
- **預期 Red**：保存最後一手但未裁為 connect_four。
- **需求依據**：FR-006、US1-6

#### BE-14 右下斜連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止右下斜連四誤判。
- **前置條件**：環境「時間」加 Fixture「HTTP 空盤」，在 T 依序合法落前綴 6,4,5,2,3,4,6,5,5,4,7,3。
- **輸入**：當前者以新 O60、當局 gameId 落第 13 手第 4 欄。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局，再由兩席同步。
- **預期輸出**：200，保存第 13 手，兩份快照 status=finished、result=connect_four、winnerMemberId 為先手，turnNumber 和 currentMemberId 為 null。
- **必須不變**：最後一手之前的棋步、棋局 id、先手。
- **預期 Red**：保存最後一手但未裁為 connect_four。
- **需求依據**：FR-006、US1-6

#### BE-15 滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤和局誤判。
- **前置條件**：環境「時間」加 Fixture「HTTP 空盤」，在 T 依序合法落前綴 2,4,4,1,7,3,6,5,1,3,4,5,1,1,2,4,1,1,7,7,7,4,4,3,7,7,5,6,6,5,3,6,6,6,5,3,5,3,2,2,2。
- **輸入**：當前者以新 O60、當局 gameId 落第 42 手第 2 欄。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局，再由兩席同步。
- **預期輸出**：200，保存第 42 手，兩份快照 status=finished、result=draw、winnerMemberId 為null，turnNumber 和 currentMemberId 為 null。
- **必須不變**：最後一手之前的棋步、棋局 id、先手。
- **預期 Red**：保存最後一手但未裁為 draw。
- **需求依據**：FR-006、US1-6

#### BE-16 滿盤連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤連四優先誤判。
- **前置條件**：環境「時間」加 Fixture「HTTP 空盤」，在 T 依序合法落前綴 3,6,1,2,6,7,5,5,7,4,7,6,7,7,5,1,7,2,1,5,1,1,3,5,6,2,2,4,6,3,1,5,4,6,4,3,4,3,2,4,2。
- **輸入**：當前者以新 O60、當局 gameId 落第 42 手第 3 欄。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局，再由兩席同步。
- **預期輸出**：200，保存第 42 手，兩份快照 status=finished、result=connect_four、winnerMemberId 為後手，turnNumber 和 currentMemberId 為 null。
- **必須不變**：最後一手之前的棋步、棋局 id、先手。
- **預期 Red**：保存最後一手但未裁為 connect_four。
- **需求依據**：FR-006、US1-6

#### BE-17 終局拒絕新棋步

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局再接收落子。
- **前置條件**：Fixture「HTTP 直連四」
- **輸入**：以後手 O61、當局 gameId、手 8、欄 2 落子。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：直連四勝方與 7 手原棋步。
- **預期 Red**：第 8 手保存。
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-18 同一棋步並行重送

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止正式端點重送造成重複落子。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：先手同時用 O5、當局 gameId、手 1、欄 7 送兩次。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局
- **預期輸出**：兩次 200 及同一首手收據，保存一手且回合切後手一次。
- **必須不變**：棋局 id 及先手。
- **預期 Red**：新增兩顆棋或回合回到先手。
- **需求依據**：FR-005、FR-016、SC-003、US1-4

#### BE-19 等候離開清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止補位沿用離房前準備。
- **前置條件**：環境「資料庫」加 Fixture「兩席等候」，小明先以 O3 準備。
- **輸入**：小華以 O5 離開，再重送 O5；首次唯讀後小美以 O6、原房碼加入。
- **觀測通道**：離開與重送回應，補位前 首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間，再觀察加入回應。
- **預期輸出**：首次與重送 200 同收據，重送 room=null；小明仍在且 ready=false，小美可加入同房且 game=null。
- **必須不變**：小明 id、房碼。
- **預期 Red**：小明仍 ready=true。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-20 末席離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止關房後仍可加入。
- **前置條件**：Fixture「明房」
- **輸入**：小明以 O5 離開，小美以 O6 及原 code、暱稱小美加入。
- **觀測通道**：命令回應與 首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間。
- **預期輸出**：離開 200，席位清單空，加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，末席與房碼有效性均預期改變。
- **預期 Red**：加入 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### API-01 操作識別改內容必須衝突

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止同一操作識別可用來提交另一個命令。
- **前置條件**：Fixture「明房」
- **輸入**：小明重用 O1 送 `{operationId: O1, nickname: "小美"}`。
- **觀測通道**：原建房與本次回應，首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：原房間、原席小明及原暱稱。
- **預期 Red**：重用 O1 時又確認一間房或改名成功。
- **需求依據**：FR-016

#### API-02 兩個不同操作提交同一手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不同操作識別確認同一回合兩次。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：同一先手用 O90、O91 分別送當局 gameId、turnNumber=1、columnNumber=1 與 7，並行提交。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局
- **預期輸出**：恰一個 200；另一個 409，code 為 STALE_TURN 或 WRONG_TURN；保存恰一手，欄等於獲准回應的欄，後手取得第 2 手。
- **必須不變**：棋局及先手識別。
- **預期 Red**：兩份不同操作均確認。
- **需求依據**：FR-005、FR-016、US1-5

#### API-03 已入房憑證不可再佔席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止已入房成員用新操作取得第二席。
- **前置條件**：Fixture「明房」
- **輸入**：小明使用原 Bearer、O92、原房碼和暱稱「小明」要求加入。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間。
- **預期輸出**：409 ALREADY_JOINED，仍恰一席。
- **必須不變**：原 id、暱稱、席位及房碼。
- **預期 Red**：席位清單出現第二個小明。
- **需求依據**：FR-002、FR-016

#### FE-01 雙頁完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／模式選單、等候、棋盤
- **意圖**：防止雙方在完整對局看到分歧。
- **前置條件**：環境「雙頁、資料庫」
- **輸入**：
  1. 小明選「線上雙人」，輸入小明，按「建立房間」；小華輸入小華及顯示的房碼，按「加入房間」。
  2. 小明與小華分別按「準備」。
  3. 從開局顯示辨認先後手。先手點第 1 欄，從成功回應時刻開始觀測後手頁。
  4. 依顯示回合再下 2、1、2、1、2、1。
- **觀測通道**：兩頁座位、棋盤、回合、結果與第 1 手成功回應及對手可見時間。
- **預期輸出**：
  1. 兩頁同一房碼，各顯示小明與小華各自席位。
  2. 只一個空盤，兩頁同一先手；只有先手各未滿欄可用。
  3. 兩頁一顆同色棋在欄 1 底，手數 1，切換後手。後手在確認成功起 2 秒內看見該棋子及新回合。
  4. 第 1 欄底起四子先手色，第 2 欄三子後手色；兩頁恰 7 手，同一先手勝並停用全部欄。
- **必須不變**：同一房間及兩人席位。
- **預期 Red**：兩頁不同勝方或首手超過 2 秒才可見。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊回應不得回退棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／對局棋盤
- **意圖**：防止晚到舊版本覆蓋新盤。
- **前置條件**：Fixture「雙頁一手」，保留先前實際收到的同房空盤快照。
- **輸入**：讓小華頁先收同房一手的新快照，再釋放早先擷取的同房空盤舊快照，先觀測畫面再放行任何下一份同步；另以另一房快照重跑。
- **觀測通道**：兩頁棋盤、回合與手數。
- **預期輸出**：新快照後始終第 1 欄底 1 子、手數 1、後手回合。
- **必須不變**：目前房間及席位。
- **預期 Red**：空盤快照晚到後手數回到 0。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人保留

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、棋盤
- **意圖**：防止線上模式破壞同機雙人。
- **前置條件**：環境「雙頁」的一個新頁面。
- **輸入**：從模式選單開啟「同機雙人」，在玩家首個可用回合選第 1 欄。
- **觀測通道**：頁面棋盤、席位及回合。
- **預期輸出**：紅黃席依本機規則輪替。
- **必須不變**：無，輸入前尚未進入該模式。
- **預期 Red**：無法進入或第 1 欄合法點選無法走棋。
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰保留

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、棋盤
- **意圖**：防止線上模式破壞人機對戰。
- **前置條件**：環境「雙頁」的一個新頁面。
- **輸入**：從模式選單開啟「人機對戰」，在玩家首個可用回合選第 1 欄。
- **觀測通道**：頁面棋盤、席位及回合。
- **預期輸出**：玩家首個可用回合落第 1 欄，電腦走棋期間停用欄，電腦回應一手合法棋。
- **必須不變**：無，輸入前尚未進入該模式。
- **預期 Red**：無法進入或第 1 欄合法點選無法走棋。
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤失去規定色彩及字體。
- **前置條件**：環境「雙頁」，依 US1 Journey 操作至雙方各落一手。
- **輸入**：觀察深藍背景和盤上紅、黃棋；依序以鍵盤移到未滿欄。
- **觀測通道**：瀏覽器呈現色與字體、焦點及可讀座位。
- **預期輸出**：背景 #0B1630，紅 #F76472，黃 #FFD15C，字體宣告含 system-ui 與 sans-serif；欄可聚焦且座位有文字。
- **必須不變**：已確認盤面。
- **預期 Red**：紅黃棋之一無對應規定色。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### DB-05 定時評估可保存雙方逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`
- **意圖**：防止雙方到期仍沒有保存作廢。
- **前置條件**：環境「直接 Store 模式」及 Fixture「資料層一手」
- **輸入**：雙席最後在線 T，於 T+30 秒以該時鐘執行 assessRooms。
- **觀測通道**：首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局；首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間。
- **預期輸出**：result=void、winner 為 null。
- **必須不變**：第 1 手第 1 欄、兩席最後在線 T。
- **預期 Red**：保存結果仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 滿五秒由落子邊界判斷暫停

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止五秒時仍寫入第 2 手。
- **前置條件**：環境「資料庫、時間」的直接 Store 模式，從 Fixture「資料層一手」出發。於 T+4 秒同步後手。
- **輸入**：後手在 T+5 秒呼叫 play，O71、合法手 2、欄 2、原局及原席雜湊。
- **觀測通道**：命令結束後立即於獨立連線首次讀取 savedGame(roomId) 和 members(roomId)，之前沒有 sync、assessRooms、背景排程或其他請求。
- **預期輸出**：落子拒絕；保存仍只有手 1 欄 1。
- **必須不變**：棋局 id、先手、結果及兩席最後在線。
- **預期 Red**：五秒時仍寫入第 2 手。
- **需求依據**：FR-005、FR-009、US2-2

#### DB-07 過期者落子時提交期限裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止命令回覆預期結果但保存仍為 in_progress。
- **前置條件**：環境「資料庫、時間」的直接 Store 模式，從 Fixture「資料層一手」出發。於 T+29 秒以先手原席雜湊呼叫 sync(roomId, tokenHash, Clock)，另一席最後確認仍為 T。
- **輸入**：後手以原席雜湊、新 O72 與對應請求雜湊呼叫 play(roomId, tokenHash, operationId, requestHash、原局、手 2、欄 2、Instant T+30 秒)。
- **觀測通道**：命令結束後立即於獨立連線首次讀取 savedGame(roomId) 和 members(roomId)，之前沒有 sync、assessRooms、背景排程或其他請求。
- **預期輸出**：拒絕本命令；保存 result=timeout，winner 為先手。
- **必須不變**：第 1 手欄 1、棋局 id、先手及仍有效席位的時間原值。
- **預期 Red**：命令回覆預期結果但保存仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-08 在線對手落子時提交期限裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止命令回覆預期結果但保存仍為 in_progress。
- **前置條件**：環境「資料庫、時間」的直接 Store 模式，從 Fixture「資料層一手」出發。於 T+29 秒以後手原席雜湊呼叫 sync(roomId, tokenHash, Clock)，另一席最後確認仍為 T。
- **輸入**：後手以原席雜湊、新 O72 與對應請求雜湊呼叫 play(roomId, tokenHash, operationId, requestHash、原局、手 2、欄 2、Instant T+30 秒)。
- **觀測通道**：命令結束後立即於獨立連線首次讀取 savedGame(roomId) 和 members(roomId)，之前沒有 sync、assessRooms、背景排程或其他請求。
- **預期輸出**：拒絕本命令；保存 result=timeout，winner 為後手。
- **必須不變**：第 1 手欄 1、棋局 id、先手及仍有效席位的時間原值。
- **預期 Red**：命令回覆預期結果但保存仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-09 過期者離房時提交期限裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止命令回覆預期結果但保存仍為 in_progress。
- **前置條件**：環境「資料庫、時間」的直接 Store 模式，從 Fixture「資料層一手」出發。於 T+29 秒以後手原席雜湊呼叫 sync(roomId, tokenHash, Clock)，另一席最後確認仍為 T。
- **輸入**：先手以原席雜湊、新 O72 與對應請求雜湊呼叫 leave(roomId, tokenHash, operationId, requestHash、時鐘 T+30 秒)。
- **觀測通道**：命令結束後立即於獨立連線首次讀取 savedGame(roomId) 和 members(roomId)，之前沒有 sync、assessRooms、背景排程或其他請求。
- **預期輸出**：拒絕本命令；保存 result=timeout，winner 為後手。 過期離房者仍在唯讀席位清單中。
- **必須不變**：第 1 手欄 1、棋局 id、先手及仍有效席位的時間原值。
- **預期 Red**：命令回覆預期結果但保存仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 在線對手離房時提交期限裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止命令回覆預期結果但保存仍為 in_progress。
- **前置條件**：環境「資料庫、時間」的直接 Store 模式，從 Fixture「資料層一手」出發。於 T+29 秒以後手原席雜湊呼叫 sync(roomId, tokenHash, Clock)，另一席最後確認仍為 T。
- **輸入**：後手以原席雜湊、新 O72 與對應請求雜湊呼叫 leave(roomId, tokenHash, operationId, requestHash、時鐘 T+30 秒)。
- **觀測通道**：命令結束後立即於獨立連線首次讀取 savedGame(roomId) 和 members(roomId)，之前沒有 sync、assessRooms、背景排程或其他請求。
- **預期輸出**：離開者釋位且只保留逾時裁定；保存 result=timeout，winner 為後手。
- **必須不變**：第 1 手欄 1、棋局 id、先手及仍有效席位的時間原值。
- **預期 Red**：命令回覆預期結果但保存仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-11 同步到期前續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止期限內同步不更新在線值。
- **前置條件**：環境「資料庫、時間」的直接 Store 模式，從 Fixture「資料層一手」出發。先於 T+29 秒同步後手。
- **輸入**：先手於 T+29.999 秒以原席雜湊與該時鐘呼叫 sync(roomId, tokenHash, Clock)。
- **觀測通道**：同步回傳；命令結束後立即於獨立連線首次讀取 savedGame(roomId) 和 members(roomId)，之前沒有 sync、assessRooms、背景排程或其他請求。
- **預期輸出**：快照 playing，原席，先手最後在線等於 T+29.999 秒。
- **必須不變**：已確認的一手、先手與棋局識別。
- **預期 Red**：期限內同步不更新在線值。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 同步過期者只讀逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止過期者時間被推進或逾時勝未保存。
- **前置條件**：環境「資料庫、時間」的直接 Store 模式，從 Fixture「資料層一手」出發。先於 T+29 秒同步後手。
- **輸入**：先手於 T+30 秒以原席雜湊與該時鐘呼叫 sync(roomId, tokenHash, Clock)。
- **觀測通道**：同步回傳；命令結束後立即於獨立連線首次讀取 savedGame(roomId) 和 members(roomId)，之前沒有 sync、assessRooms、背景排程或其他請求。
- **預期輸出**：快照 finished，保存 timeout、後手勝，先手最後在線仍 T。
- **必須不變**：已確認的一手、先手與棋局識別。
- **預期 Red**：過期者時間被推進或逾時勝未保存。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 同步過期者等候未過期離線者

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止提前判勝或續期過期者。
- **前置條件**：環境「資料庫、時間」的直接 Store 模式，從 Fixture「資料層一手」出發。先於 T+10 秒同步後手。
- **輸入**：先手於 T+30 秒以原席雜湊與該時鐘呼叫 sync(roomId, tokenHash, Clock)。
- **觀測通道**：同步回傳；命令結束後立即於獨立連線首次讀取 savedGame(roomId) 和 members(roomId)，之前沒有 sync、assessRooms、背景排程或其他請求。
- **預期輸出**：快照 paused，保存 in_progress，先手最後在線仍 T。
- **必須不變**：已確認的一手、先手與棋局識別。
- **預期 Red**：提前判勝或續期過期者。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 仍在期限內的離線者同步即獲勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止同步回應等待且未保存勝方。
- **前置條件**：環境「資料庫、時間」的直接 Store 模式，從 Fixture「資料層一手」出發。先於 T+10 秒同步後手。
- **輸入**：後手於 T+39 秒以原席雜湊與該時鐘呼叫 sync(roomId, tokenHash, Clock)。
- **觀測通道**：同步回傳；命令結束後立即於獨立連線首次讀取 savedGame(roomId) 和 members(roomId)，之前沒有 sync、assessRooms、背景排程或其他請求。
- **預期輸出**：快照 finished，保存 timeout、後手勝。
- **必須不變**：已確認的一手、先手與棋局識別。
- **預期 Red**：同步回應等待且未保存勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 同步遇雙方到期提交作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止同步回應作廢但保存仍 in_progress。
- **前置條件**：環境「資料庫、時間」的直接 Store 模式，從 Fixture「資料層一手」出發。先於 T+10 秒同步後手。
- **輸入**：後手於 T+40 秒以原席雜湊與該時鐘呼叫 sync(roomId, tokenHash, Clock)。
- **觀測通道**：同步回傳；命令結束後立即於獨立連線首次讀取 savedGame(roomId) 和 members(roomId)，之前沒有 sync、assessRooms、背景排程或其他請求。
- **預期輸出**：快照 finished，保存 void，無勝方，後手最後在線仍 T+10 秒。
- **必須不變**：已確認的一手、先手與棋局識別。
- **預期 Red**：同步回應作廢但保存仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-21 仍有資格的玩家離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止主動離開未保存認輸。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：先手用 O70 離開。獨立重建，在 T+5 秒由後手同步使先手暫離，其仍未到期時用同一前提測先手離開。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局；再由後手同步。
- **預期輸出**：200，保存 resignation、勝方為後手；後手快照 finished、無下一手。
- **必須不變**：棋局識別、1 手棋步及原先手。
- **預期 Red**：離房成功但保存結果仍為 in_progress。
- **需求依據**：FR-008、FR-015、US2-1

#### BE-22 達五秒即暫停當前玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止對手暫離後仍接收合法輪次的棋步。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：獨立房各以後手於 T+4 秒先同步，再於 T+4.999、+5、+5.001 秒，以 O71、當局 gameId、手 2、欄 2 落子。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局；再由後手同步觀察狀態。
- **預期輸出**：界線前 200、兩手；界線及之後 409 GAME_PAUSED、一手，後手同步見 paused。
- **必須不變**：先前棋步、先手、未達 30 秒的 in_progress 結果。
- **預期 Red**：恰五秒時第二手被保存。
- **需求依據**：FR-005、FR-009、US2-2

#### BE-23 原身分在到期前重啟續局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已確認棋局在重啟後遺失。
- **前置條件**：Fixture「期限前後手在線」
- **輸入**：於 T+29.999 秒停止並重啟同庫服務；先手以原 Bearer 同步首個請求。
- **觀測通道**：同步回應及唯讀保存棋局／席位。
- **預期輸出**：200、playing，原 youMemberId、原局、棋盤一手欄 1、turnNumber=2、currentMemberId 為後手、result=in_progress。先手最後在線更新為請求時點。
- **必須不變**：房間 id、棋局 id、兩席 id、棋步及後手時間。
- **預期 Red**：重啟後回到空盤或換席。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-24 到期身分不能續期

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已過期先手時間被更新。
- **前置條件**：Fixture「期限前後手在線」
- **輸入**：先手於 T+30 秒、+30.001 秒（獨立房）用原 Bearer 同步，無 body。
- **觀測通道**：同步回應、首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局及 首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間。
- **預期輸出**：200，finished、timeout、勝方後手；canAct=false，先手在線時間仍 T；快照與保存結果吻合。
- **必須不變**：同房同席、第 1 手及先手原值；到期席位時間不變。
- **預期 Red**：已過期先手時間被更新。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-25 另一席仍可重連時保持等待

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止提前判勝或作廢。
- **前置條件**：Fixture「錯開到期」
- **輸入**：先手於 T+30 秒用原 Bearer 同步，無 body。
- **觀測通道**：同步回應、首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局及 首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間。
- **預期輸出**：200，paused、in_progress、winnerMemberId=null、canAct=false；快照與保存結果吻合。
- **必須不變**：同房同席、第 1 手及先手原值；到期席位時間不變。
- **預期 Red**：提前判勝或作廢。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-26 尚未過期的對手返回取得逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止返回仍為 paused。
- **前置條件**：Fixture「錯開到期」
- **輸入**：後手於 T+39 秒用原 Bearer 同步，無 body。
- **觀測通道**：同步回應、首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局及 首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間。
- **預期輸出**：200，finished、timeout、勝方後手；快照與保存結果吻合。
- **必須不變**：同房同席、第 1 手及先手原值；到期席位時間不變。
- **預期 Red**：返回仍為 paused。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-27 雙方到期後返回只讀作廢

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止雙方到期仍允許恢復。
- **前置條件**：Fixture「錯開到期」
- **輸入**：後手於 T+40 秒用原 Bearer 同步，無 body。
- **觀測通道**：同步回應、首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局及 首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間。
- **預期輸出**：200，finished、void、winnerMemberId=null、canAct=false，後手時間仍 T+10 秒；快照與保存結果吻合。
- **必須不變**：同房同席、第 1 手及先手原值；到期席位時間不變。
- **預期 Red**：雙方到期仍允許恢復。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-28 房碼不能接管原席

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證接管續局。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小美以原房碼嘗試加入，再以自己 Bearer 同步現有 roomId。
- **觀測通道**：加入與同步回應及 首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間。
- **預期輸出**：加入 409 且不得取得任何原席，同步 403 ROOM_FORBIDDEN。
- **必須不變**：兩席及其原身分。
- **預期 Red**：小美同步讀得房內盤面。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-29 過期者觸發期限裁定：落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止命令回應時尚未保存已生效的逾時勝。
- **前置條件**：Fixture「期限前先手在線」
- **輸入**：後手於 T+30 秒用原 Bearer 送 O72、當局 gameId、turnNumber=2、columnNumber=2；本次是推進時鐘後第一個請求。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局、首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間，首次保存讀取之前不做同步。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 result=timeout、勝方先手。
- **必須不變**：第 1 手欄 1、棋局 id、先手；仍列席的成員最後在線值不變。
- **預期 Red**：HTTP 回應保持預期，但首次保存結果仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### BE-30 在線對手觸發期限裁定：落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止命令回應時尚未保存已生效的逾時勝。
- **前置條件**：Fixture「期限前後手在線」
- **輸入**：後手於 T+30 秒用原 Bearer 送 O72、當局 gameId、turnNumber=2、columnNumber=2；本次是推進時鐘後第一個請求。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局、首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間，首次保存讀取之前不做同步。
- **預期輸出**：409 GAME_FINISHED；保存 result=timeout、勝方後手。
- **必須不變**：第 1 手欄 1、棋局 id、先手；仍列席的成員最後在線值不變。
- **預期 Red**：HTTP 回應保持預期，但首次保存結果仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### BE-31 過期者觸發期限裁定：離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止命令回應時尚未保存已生效的逾時勝。
- **前置條件**：Fixture「期限前後手在線」
- **輸入**：先手於 T+30 秒用原 Bearer 送 O73；本次是推進時鐘後第一個請求。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局、首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間，首次保存讀取之前不做同步。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 result=timeout、勝方後手。
- **必須不變**：第 1 手欄 1、棋局 id、先手；仍列席的成員最後在線值不變。
- **預期 Red**：HTTP 回應保持預期，但首次保存結果仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-32 在線對手觸發期限裁定：離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止命令回應時尚未保存已生效的逾時勝。
- **前置條件**：Fixture「期限前後手在線」
- **輸入**：後手於 T+30 秒用原 Bearer 送 O73；本次是推進時鐘後第一個請求。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局、首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間，首次保存讀取之前不做同步。
- **預期輸出**：200，按已終局離房；保存 result=timeout、勝方後手。
- **必須不變**：第 1 手欄 1、棋局 id、先手；仍列席的成員最後在線值不變。
- **預期 Red**：HTTP 回應保持預期，但首次保存結果仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-33 合法落子不確認在線

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子偷偷重設重連期限。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：後手在 T+4 秒以新 O75、當局 id、手 2、欄 2 落子。
- **觀測通道**：回應，首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間，期間不做同步。
- **預期輸出**：200 且手數 2。
- **必須不變**：兩位最後在線均 T。
- **預期 Red**：後手最後在線變成 T+4 秒。
- **需求依據**：FR-010、US2-3

#### API-04 先確定的連四不被到期或離房覆寫

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止後來操作覆寫已保存連四。
- **前置條件**：Fixture「HTTP 直連四」
- **輸入**：到 T+30 秒，後手以 O93 請求離房；之後由仍有有效原席的一方同步。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局，並與輸入前保存值比較。
- **預期輸出**：保存結果仍為 connect_four、原先手獲勝；同步有資格讀取者取得相同終局。
- **必須不變**：7 手棋、棋局 id 和勝方。
- **預期 Red**：終局變成 timeout、void 或 resignation。
- **需求依據**：FR-006、FR-008、FR-010、FR-016、US2-4

#### FE-06 一手後隔離，返回或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／原頁與同步
- **意圖**：防止斷線後棋局無法依期限恢復或裁定。
- **前置條件**：Fixture「雙頁一手」及環境「時間」。
- **輸入**：
  1. 隔離先手頁的連線；將最後確認在線移至 5 秒前，後手保持連線並在可見暫停前送第 2 手欄 2。
  2. 在獨立重建的同一情境，先手在 29 秒時於原頁解除隔離並重新整理；後手保持在線。
  3. 再獨立重建第 1 步，先手保持隔離達 30 秒，後手仍在線；最後解除先手的隔離。
- **觀測通道**：兩頁棋盤、等待提示、結果與欄位狀態；以受控業務時間及原席確認回應。
- **預期輸出**：
  1. 後手見「等待重連」，第 2 手未生效，停用各欄。
  2. 回到原席、原一手盤與後手回合；兩頁同時可見原棋局。
  3. 後手獲逾時勝，棋盤鎖定；先手回來看到相同結果且不能落子。
- **必須不變**：同一輪分支中的已確認第 1 手。
- **預期 Red**：29 秒原頁無法續局，或 30 秒仍可返回落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-07 主動離房呈現對手勝

- **類型**：TDD Slice
- **介面／seam**：F3／「離開房間」
- **意圖**：防止對手看不到認輸裁定。
- **前置條件**：Fixture「雙頁一手」。
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁的結果與各欄。
- **預期輸出**：顯示「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**：棋盤維持一手。
- **預期 Red**：小華仍看到可下棋的進行中狀態。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-34 讀回純文字與房內順序

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止正式訊息取回變造原文或次序。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明以 O80 送 "先下吧"，小華以 O81 送 "<b>將軍</b>"。
- **觀測通道**：每次回應；兩名原玩家的 `GET /api/online/rooms/{roomId}/messages`；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局。
- **預期輸出**：兩次 200；兩席 GET 清單依序恰兩筆，序號 1、2，分別配對小明／先下吧、小華／<b>將軍</b> 與對應發訊者。
- **必須不變**：棋步、先手、回合。
- **預期 Red**：第二筆文字被轉成 HTML 或排序顛倒。
- **需求依據**：FR-012、FR-014、FR-015、SC-005、US3-1、US3-3

#### BE-35 房外不能讀

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外讀到任一筆原訊息。
- **前置條件**：Fixture「兩則聊天」
- **輸入**：小美以自己的 Bearer 送 GET messages。
- **觀測通道**：目標回應，隨即由小華 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含房內訊息。
- **必須不變**：原訊息恰兩則及其順序、發訊者與內容。
- **預期 Red**：房外讀到任一筆原訊息。
- **需求依據**：FR-013、US3-2、SC-005

#### BE-36 房外不能寫

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外文字入列。
- **前置條件**：Fixture「兩則聊天」
- **輸入**：小美以自己的 Bearer 送 O82、messageText="你們好"。
- **觀測通道**：目標回應，隨即由小華 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：原訊息恰兩則及其順序、發訊者與內容。
- **預期 Red**：房外文字入列。
- **需求依據**：FR-013、US3-2

#### BE-37 純空白不得入列

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止空白文字入列。
- **前置條件**：Fixture「兩則聊天」
- **輸入**：小明以自己的 Bearer 送 O82、messageText="  "。
- **觀測通道**：目標回應，隨即由小華 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：原訊息恰兩則及其順序、發訊者與內容。
- **預期 Red**：空白文字入列。
- **需求依據**：FR-013、US3-2

#### BE-38 超過一百碼位不得入列

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止101 碼位入列。
- **前置條件**：Fixture「兩則聊天」
- **輸入**：小明以自己的 Bearer 送 O82、messageText 為 101 個 😀。
- **觀測通道**：目標回應，隨即由小華 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：原訊息恰兩則及其順序、發訊者與內容。
- **預期 Red**：101 碼位入列。
- **需求依據**：FR-013、US3-2

#### BE-39 一百 Unicode 碼位可接受

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止用 UTF-16 單元誤算訊息長度。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明以 O82 送 99 個 😀、另重建送 100 個 😀。
- **觀測通道**：命令回應與 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：200，原樣保留 99 或 100 個 Unicode 碼位的單筆訊息。
- **必須不變**：已確認第 1 手。
- **預期 Red**：100 個 😀 被拒為超長。
- **需求依據**：FR-012、FR-013

#### BE-40 同一聊天只入列一次

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送複寫聊天記錄。
- **前置條件**：Fixture「兩則聊天」
- **輸入**：小明同時兩次以 O83 送 "再一則"；遺失其中首次回應後重送同請求。
- **觀測通道**：命令回應及 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：每次 200，同一收據與 sequenceNumber=3；只新增一則。
- **必須不變**：最早兩則內容與相對次序。
- **預期 Red**：讀回清單含兩則「再一則」。
- **需求依據**：FR-012、FR-016

#### BE-41 重啟後終局聊天留存

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟丟失已提交的聊天。
- **前置條件**：Fixture「兩則聊天」
- **輸入**：於 T 讓先手以 O84 認輸，停止並重啟同一資料庫上的服務；由後手以原 Bearer GET messages，再同步。
- **觀測通道**：GET 清單、保存棋局和最後的同步快照。
- **預期輸出**：訊息等於重啟前順序與發訊者；保有認輸結果、後手勝、棋盤一手與原後手席。
- **必須不變**：兩則訊息及已確認棋局最後結果。
- **預期 Red**：重啟後訊息清單為空。
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-42 過期者觸發期限裁定：發訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止命令回應時尚未保存已生效的逾時勝。
- **前置條件**：Fixture「期限前後手在線」
- **輸入**：先手於 T+30 秒用原 Bearer 送 O74、messageText="還在嗎"；本次是推進時鐘後第一個請求。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局、首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間，首次保存讀取之前不做同步。 另讀同房 GET messages 確認訊息增量。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 result=timeout、勝方後手。拒絕無新訊息。
- **必須不變**：第 1 手欄 1、棋局 id、先手；仍列席的成員最後在線值不變。
- **預期 Red**：HTTP 回應保持預期，但首次保存結果仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-43 在線對手觸發期限裁定：發訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止命令回應時尚未保存已生效的逾時勝。
- **前置條件**：Fixture「期限前後手在線」
- **輸入**：後手於 T+30 秒用原 Bearer 送 O74、messageText="還在嗎"；本次是推進時鐘後第一個請求。
- **觀測通道**：命令回應；首次以 `OnlineRoomStore.savedGame(roomId)` 唯讀保存棋局、首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間，首次保存讀取之前不做同步。 另讀同房 GET messages 確認訊息增量。
- **預期輸出**：200，按有會籍的終局聊天接收文字；保存 result=timeout、勝方後手。
- **必須不變**：第 1 手欄 1、棋局 id、先手；仍列席的成員最後在線值不變。
- **預期 Red**：HTTP 回應保持預期，但首次保存結果仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-44 發訊息不更新最後在線

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天延長重連期限。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明在 T+4 秒以 O85 送 messageText="下得好"。
- **觀測通道**：命令回應，`GET /api/online/rooms/{roomId}/messages`，首次以 `OnlineRoomStore.members(roomId)` 唯讀席位與最後在線時間，期間不做同步。
- **預期輸出**：200 且小明的訊息恰一筆。
- **必須不變**：兩席最後在線 T。
- **預期 Red**：小明最後在線變為 T+4 秒。
- **需求依據**：FR-010、FR-012

#### API-05 不同玩家並行訊息各有唯一序號

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止並行送出覆蓋訊息順序。
- **前置條件**：Fixture「兩則聊天」
- **輸入**：小明以 O94 送「再一局」，小華以 O95 送「好」；並行送。
- **觀測通道**：兩個回應與兩席 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：各 200，新增的序號集合恰為 3、4；每筆回應的發訊者、內容及序號和兩頁清單一致，清單按序號排列。
- **必須不變**：前兩筆內容、順序與發訊者。
- **預期 Red**：兩筆取得同一序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### API-06 有權原席在等候房可聊天

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天錯誤依賴已開局。
- **前置條件**：Fixture「兩席等候」
- **輸入**：小明以 O96 送 messageText="準備了"；小華讀同房。
- **觀測通道**：命令回應與小華 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：200，清單恰一筆小明「準備了」，成功回應 room.game=null。
- **必須不變**：兩個席位與原準備值。
- **預期 Red**：尚無棋局而拒絕合法聊天。
- **需求依據**：FR-012、FR-015

#### FE-08 雙頁聊天、房外限制與原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B4／聊天室與原頁
- **意圖**：防止房內訊息在恢復時遺失或對房外可見。
- **前置條件**：Fixture「雙頁一手」加第三獨立頁。
- **輸入**：
  1. 小明在聊天輸入「先下吧」並傳送，小華輸入「<b>將軍</b>」並傳送。
  2. 由房外小美以相同房碼與自己的分頁身分發起對該房的訊息讀取及送出「你們好」。
  3. 於合法期限內重整小華的原頁。
- **觀測通道**：兩個房內聊天清單、房外回應及重整前後棋盤與回合。
- **預期輸出**：
  1. 兩頁順序均為小明「先下吧」、小華「<b>將軍</b>」，標記字元以純文字出現。
  2. 房外顯示或取得對應拒絕原因，0 則該房訊息。房內仍只有上述兩筆。
  3. 原頁恢復原席，雙頁仍以相同順序顯示這兩則文字。
- **必須不變**：已確認棋步及原後手回合。
- **預期 Red**：房外讀到一則訊息，或重整後兩則次序顛倒。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-09 草稿驗證保留歷史

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止無效字串清掉草稿或已確認清單。
- **前置條件**：環境「雙頁」依 US3 Journey 的雙頁聊天步驟建立兩則訊息。
- **輸入**：分別送兩個空格、101 個「好」，獨立重建前提。
- **觀測通道**：聊天輸入區及清單。
- **預期輸出**：前者顯示「請輸入訊息」，後者顯示「訊息最多 100 字」；草稿保留。
- **必須不變**：兩則原訊息及順序。
- **預期 Red**：錯誤時清掉歷史。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 兩個前景頁面本機連線、無額外延遲，確認成功後 2 秒內對手見棋步及回合 | Acceptance Journey | FE-01 | 規格給的是單手可直接斷言門檻，未要求統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-02、BE-20、API-03 |
| FR-003 | US1 | DB-03、BE-03、FE-01 |
| FR-004 | US1 | BE-04、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-04、BE-05、BE-06、BE-07、BE-08、BE-09、BE-10、BE-17、BE-18、FE-01、BE-22、BE-29、BE-30、DB-06、API-02 |
| FR-006 | US1、US2 | BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、FE-01、API-04 |
| FR-007 | US1 | BE-19、BE-20 |
| FR-008 | US2 | BE-21、FE-07、API-04 |
| FR-009 | US2 | BE-22、FE-06、DB-06 |
| FR-010 | US2、US3 | DB-05、BE-23、BE-24、BE-25、BE-26、BE-27、BE-29、BE-30、BE-31、BE-32、BE-33、FE-06、BE-42、BE-43、BE-44、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、API-04 |
| FR-011 | US2 | BE-23、BE-28、FE-06 |
| FR-012 | US3 | BE-34、BE-39、BE-40、BE-41、BE-44、FE-08、API-05、API-06 |
| FR-013 | US3 | BE-35、BE-36、BE-37、BE-38、BE-39、FE-08、FE-09 |
| FR-014 | US3 | BE-34、FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-04、BE-01、BE-04、DB-05、BE-21、BE-23、BE-24、BE-25、BE-26、BE-27、BE-29、BE-30、BE-31、BE-32、FE-06、BE-34、BE-41、BE-42、BE-43、FE-08、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、API-05、API-06 |
| FR-016 | US1、US2、US3 | DB-02、DB-03、DB-04、BE-01、BE-02、BE-03、BE-10、BE-17、BE-18、BE-19、BE-28、BE-29、BE-30、BE-31、BE-32、BE-40、BE-42、BE-43、DB-07、DB-08、DB-09、DB-10、API-01、API-02、API-03、API-04、API-05 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-04、BE-18 |
| SC-004 | US2、US3 | FE-06、BE-41、FE-08 |
| SC-005 | US3 | BE-34、BE-35、FE-08 |

NFR-001、SC-002、SC-001、FR-017、FR-018 涉及使用者所見或實際瀏覽器時間，純後端不能驗證。FR-016 與 SC-003 的並行重播及入庫唯一性由後端驗證，雙頁的可視結果不能識別實際寫入次數。

## 風險與未涵蓋

- 參考目錄只有摘錄；HTTP、分頁與交易接線待實作。JS 較低 revision、網路隔離與雙頁計時由瀏覽器驗證。
- 原人機規則只有模式宣告與畫面規劃，故驗入口、合法回應與輸入鎖，無法斷言 AI 選欄策略。
- HTTP online profile 的背景排程可能先補裁。BE-22、BE-24 至 BE-27、BE-29 至 BE-32 的 HTTP 斷言驗傳輸與當下可見的保存結果，DB-06 至 DB-15 在直接 Store 模式驗指定命令的歸因。未證明實際 HTTP 接線在無排程時仍於回應前保存。BE-42、BE-43 無可證實的聊天等效公開邊界或 HTTP 排程隔離證據，故不主張已證明觸發裁定者。
- MySQL 真庫用於唯讀及提交結果。資料庫參考沒有公開且可證實的部分提交故障注入入口，未驗任意交易中斷點，也未從同時起跑推定處理順序。
- 仍未證明主動離房後退出者自己的歷史最後在線時間，members 排除已釋席成員。既有規則以仍列席者不延命、已過期不可釋席與終局不變驗證可見效果。
