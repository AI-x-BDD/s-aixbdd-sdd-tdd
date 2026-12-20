# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。語意核對以 FR-005、FR-008～FR-011、FR-016 與 OpenAPI info.description、moves、sync、leave、messages 為準。落子被拒時原棋步及手數不動；獨立的到期裁定必須於受影響命令回應前保存，即使拒絕。只靠後續同步或排程才保存，不符合合約。期限中的對手尚離線時先等待；只有同步能讓他返回，逾期同步只讀等待或裁定。裁定後離房依終局規則釋席。必要業務結果可判定。實際接線和可得觀測的限制見末節。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單。首版排除，理由與來源見 `spec.md` Out of Scope。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先提供准入、準備、行棋與可重建的已確認棋局 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用 US1 一手棋局與雙頁建局 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用 US1 房間棋盤與 US2 同步及原身分恢復 |

- 依賴順序恰與規格優先順序一致。案例 Fixture 均每案重建。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3 O1、O5；§4 等候與模式 | US1、US2、US3 | 畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §3 O2；§4 回合與終局；§5 舊盤 | US1、US2、US3 | 畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3；§4 等待、恢復及裁定 | US2、US3 | 畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4；§5 字數與純文字 | US3 | 畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1、US2、US3 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1、US2、US3 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom 及期限總則；`data/data-model.dbml` D3 | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages；`contracts/openapi.yaml` MessageList | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4，公開儲存函式和 HTTP；JaCoCo 收集覆蓋 | `mvn -f connect-four/backend/pom.xml verify` |
| 畫面測試 | F1、F2、F3、F4 | Playwright Chromium 真雙頁，透過 HTTP 和隔離 MySQL；Node 狀態測試可補純協調分支 | `npm --prefix connect-four/frontend run test:e2e`（本組）；另可 `npm --prefix connect-four/frontend test` 驗前端單元 |

- 介面來源為 `plan.md`；測試層與命令取自 `techstack.md` 及 `research.md` §4。D4 缺公開 Repository 聊天操作宣告，以 HTTP 發送搭配唯讀 GET 及同庫重啟取證。規劃中的服務、端點和命令須待相應案例實作後才可執行。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 公開觀測

| 公開 seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`addMember`、`members`、`ready`、`play`、`moves`、`savedGame` | D1、D2、D3 | US1、US2 | 一席／一局保證、落子及在線保存；`research.md` §3 證實後三種讀取無業務寫入 | 原 Bearer 的 HTTP 授權、畫面、聊天保存寫入來源 |
| `OnlineRoomStore.sync`、`leave`、`play`、`assessRooms` | B2、B3、D1、D2、D3 | US2 | 按相同會員與時間在獨立持久化交易驗證裁定；可將評估排在命令前後 | 傳輸驗證、實際排程註冊與 HTTP 當場保存來源 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1、D2 | US1 | 准入、準備、開局、營業效果重送 | 使用者畫面 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | US1、US2 | 授權、行棋、落子收據、回合與各勝法 | 時序未隔離時的逾時寫入來源 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | US1、US2 | 繫結身分、重整、重啟、等待、裁定及釋席 | 輪詢更新速度；同步本身可改寫結果，不能當唯讀證據 |
| `GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages` | B4、D4 | US3 | 同房權限、訊息順序、字數、重送、資料復原；GET 依合約與 D4 唯讀 | HTML 是否以純文字呈現；唯讀訊息不能證明棋局裁定 |
| 首頁 → 線上房間 → 座位 → 棋盤，及同機、人機入口 | F1、F2、B1、B2、B3 | US1 | 建房、回合、外觀、落子速度與舊回應防回退 | 獨立資料交易、回應遺失歸因 |
| 對局 → 離房、斷線與原頁重整 | F3、B3 | US2 | 鎖盤、等待、回席與結局顯示 | 排程與 HTTP 哪一方率先提交 |
| 房內聊天、頁面重整、未入房情境 | F4、F3、B4 | US3 | 訊息順序、原樣文字、訪客隔離 | 裁定寫入者及資料寫入順序 |

### 受干擾情境的候選比較

| 情境與必要效果 | 全部已知候選與選擇 | 反向檢查與首次觀測 |
| --- | --- | --- |
| 到期發生，而原當前玩家或仍在線當前玩家落子 | 目標是 F2→B2、OnlineRoomService.play、Store.play；OnlineRoom.play 可處理記憶體行棋，但 evaluate 不能替相同會員提交。B3 sync／定時 assess、B3 leave、B4 send 都可先保存到期，可能掩蓋 play 漏存；D2 savedGame、moves、D3 members 為唯讀，GET 聊天只讀訊息。 | 先以隔離 Store.play 保留同一原憑證摘要、輪次、時間及交易，獨立首讀。DB-06 的拒絕仍為成功斷言時，若保存 in_progress 即失敗；HTTP 案另驗 Bearer、傳輸、錯誤碼。後到 play 專案先讓 assess 提交，斷言原結果與棋步保持。 |
| A 到期、B 尚可返回但離線；B 落子或發訊，A 逾期同步 | F2／B2／service.play／Store.play 和 F4／B4 POST 是目標。只有 F3／B3 sync、service.sync、Store.sync 及較小的 OnlineRoom.checkIn 能把 B 算作返回；checkIn 沒有保存。定時評估可等候或作廢，不續期；A 的同步可裁定但不得續期。leave 可另行寫入；GET 及儲存查詢只讀。 | B 的角色仍輪到本人，直接 Store.play 案第一讀須保持進行中與時間。訊息案讀 members/savedGame；若 B 被默默當作返回，會讀到更新時間或 timeout。A 同步的隔離案例須讀到時間保持 T0，並在 B 真正返回的另一案確認 timeout 已保存。 |
| A 到期且 B 在線；A 或 B 離房；期限前 B 主動敗北 | 前端確認、B3 leave、service.leave、Store.leave 為同一業務操作；OnlineRoom.resign／finish 不保存，不能代替。B3 sync／assess、B2 play、B4 send 可另存逾時；B3 sync 同時可能續期。D2 savedGame 和 D3 members 首讀。 | 隔離 Store.leave 分開 A 過期拒絕及 B 可離開；拒絕若漏存或把結果寫成 resignation，首讀分辨。期限前 B 離開先保存 resignation，後跑評估若改判則第二讀失敗。HTTP 去除瀏覽器輪詢，另驗權限、收據與路由；排程仍可能完成相同裁定。 |
| 定時評估與同步競合；兩席逾期與僅一席逾期，或已裁定 | 目標分別為定時 scheduler→service 參考接線→Store.assessRooms 與 F3→B3 sync→service.sync→Store.sync。OnlineRoom.evaluate／checkIn 能暴露純判定差異，無持久交易；Store 的落子、離開和 B4 POST 同樣可能寫入終局；唯讀取證不可改寫結果。 | 用無排程容器的 Store.assessRooms 隔離定時交易，分界兩次首讀先等待、雙到期保存 void。Store.sync 單獨驗尚有期限的 B 真的返回才提交；原玩家重啟旅程仍驗 HTTP 與瀏覽器。已確認連四或認輸後，評估若覆蓋，第二次獨立首讀失敗。 |
| A 到期且 B 在線；A 或 B 發訊應處理裁定，並且不可續期 | 目標 F4→B4 POST。研究及公開宣告沒有等價的獨立送訊儲存／服務入口，GET 只讀訊息；play、leave、sync、assess 能寫入相同裁定但不送訊；members/savedGame 可讀時間與結果且不補寫。 | 保留 HTTP A 拒絕及 B 合法終局聊天兩組；拒絕後先讀保存，任何換成同步的觀測都會補判。排程仍可能搶先保存，因此不主張送訊本身完成裁定；不續期以無其他同步的 members 首讀驗證。 |
| 實際同步先後、準備／落子／聊天重送、拒絕副作用 | F1 準備和 B1 ready、service.ready、Store.ready 可開局；createGame 不保留準備授權。F2 點欄、B2 play、service.play、Store.play 會加棋；addMove／領域 play 只保存或處理部分效果。F4→B4 send 改訊息，GET、savedGame、members 只讀各自的結果。F2 顯示由寫入回應或 B3 sync 驅動，修改已取樣回應的交付順序才可辨識回退。 | 本案對同一鍵收據及獨立首讀核對，排除另一落子或準備重試修復；前端舊快照同房先新後舊，直接讀畫面，避免後續同步將棋盤推回正常。聊天先讀原訊息和棋步，拒絕後直接 GET 取證。 |

## 測試資料與環境

### 環境

- **資料隔離**：依 `research.md` §3–4，從已遷移的專用 MySQL 8.4 Testcontainers 資料庫開始，每案和每組矩陣資料各重新初始化房、席、棋局、在線、收據與訊息。重啟案例保留同一份資料，只重啟服務。同場比對的讀取用另一連線，待目標命令回傳或拋錯才首次讀取。服務及測試依賴尚待初始化。
- **身分**：小明 A、小華 B、小美 C 代表各自預先生成的高熵分頁 Bearer 憑證；儲存公開命令的 A／B 則取同一憑證的雜湊。房碼、房間、席位、棋局識別由建立或加入回應取得；直接建房用測試預先生成的 UUID 與 TEST01，採研究列出的公開參數。每個動作使用相應的請求摘要；只有重送才重用相同識別及摘要。JSON 的 $房碼、$棋局使用實得值。
- **時間**：T0 固定為 2026-12-13T00:00:00Z，依 `research.md` §3–4 控制注入的業務 Clock，邊界對應 D3 的 UTC 微秒。未指定時定在 T0。表列 T0+n 的在線實驗以最後確認值計算 5／30 秒，暫留網路回應以控制交付順序。NFR 使用同一瀏覽器執行環境單調計時，與業務 Clock 各自取值。
- **先手**：兩頁及復原預設指定小明紅方先手；準備案例用兩份資料，分別指定紅方或黃方。依 `research.md` §4 待接上可控先手來源。
- **隔離儲存**：依 `research.md` §3–4，用可公開建構的 OnlineRoomStore 與環境的獨立 JDBC 連線，不啟動 online HTTP context、排程、輪詢或其他寫入者。需要評估時只明確呼叫一次評估，先讀取持久狀態再做任何會更新的操作。建構、時間注入、直接建局及提交效果須於相關案例開始前在待開發入口確認。
- **雙頁**：依 `research.md` §2、§4 開啟獨立的 Playwright Chromium BrowserContext。第三人獨立情境。E2E 走真前後端與該案資料庫，隔離驗收服務依規劃使用 5194、8194；後端整合環境可取實際分配埠。2 秒驗收兩頁都在前景、連線且無額外延遲。時間案例凍結業務時間直至指定的同步與畫面結果完成；斷線情境暫停指定頁的請求，其他頁照預定事件同步。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 房主等候 | 小明紅席 A，未準備 | 小明以 `POST /api/online/rooms` 送 {"operationId":"00000000-0000-4000-8000-000000000101","nickname":"小明"}；保存回應房間、房碼、原席 | US1 BE-01 之後 |
| 同房等候 | 小明紅席 A、小華黃席 B | 以「房主等候」為起點，小華以 `POST /api/online/rooms/join` 送 {"operationId":"00000000-0000-4000-8000-000000000102","code":"$房碼","nickname":"小華"} | US1 BE-02 之後 |
| 紅方先手空盤 | 雙席、空盤，小明先手 | 「同房等候」兩席依序向 `POST /api/online/rooms/{roomId}/ready` 送 {"operationId":"00000000-0000-4000-8000-000000000103"}、{"operationId":"00000000-0000-4000-8000-000000000104"}；環境段「先手」固定紅 | US1 BE-05 之後 |
| 已確認一手 | 小明欄 1 底格，輪到小華 | 「紅方先手空盤」中小明於 T0 用 `POST /api/online/rooms/{roomId}/moves` 送 {"operationId":"00000000-0000-4000-8000-000000000105","gameId":"$棋局","turnNumber":1,"columnNumber":1} | US1 BE-08 之後 |
| 七手終局 | 小明勝，欄 1、2 交替共 7 手 | 「紅方先手空盤」重放 BE-15 的直向欄序 | US1 BE-15 之後 |
| 開局雙頁 | 小明與小華獨立頁，同房空盤 | 依 FE-01 前 3 步由首頁建房、加入及準備 | US1 FE-01 之後 |
| 隔離空盤 | 無 HTTP 的雙席空盤，兩席最後在線 T0 | 以 `OnlineRoomStore.createRoom` 在 T0 建 TEST01（小明 A），`OnlineRoomStore.addMember` 加小華黃席 B；兩人各以摘要、操作識別 106／107 及其請求摘要在 T0 呼叫 `OnlineRoomStore.ready`，指定紅先手；保存回傳棋局識別 | US1 DB-03 之後 |
| 隔離一手棋局 | 無 HTTP，第一手欄 1，輪小華；兩席最後在線 T0 | 用「隔離空盤」在 T0 走 `play(roomId, A, 00000000-0000-4000-8000-000000000201, 該請求的摘要, gameId, 1, 1, T0+0s)`；以 savedGame、members 確認棋步和時間 | US1 DB-04 之後 |
| 黃方於 27 秒同步 | 小明最後在線 T0，小華最後在線 T0+27s | 用「隔離一手棋局」，只允許小華依序於 4、8、12、16、20、24、27 秒單獨同步；讀回確認兩個最後在線時間 | US2 DB-05 之後 |
| 黃方於 4 秒同步 | 小明最後在線 T0，小華最後在線 T0+4s | 用「隔離一手棋局」，小華在 4 秒呼叫 `sync(roomId, B, Clock(T0+4s))`，再用 members 確認時間 | US2 DB-05 之後 |
| 一則確認訊息 | 紅一手、輪小華；序號 1 為小明的先走 | 用「已確認一手」在 T0 以 `POST /api/online/rooms/{roomId}/messages` 送 {"operationId":"00000000-0000-4000-8000-000000000312","messageText":"先走"}，從合約 GET 讀回 | US3 DB-20 之後 |

- **驗算**：直連四欄序 1、2、1、2、1、2、1，紅方欄 1 底部第 1～4 列；橫連四紅方底列欄 1～4。兩斜向及滿盤最後一手組按欄序重力回放，終局前無四連線。和局欄序 1、2、4、2、2、5、3、1、3、4、6、1、3、5、7、3、3、7、4、1、6、2、1、1、4、2、6、5、7、4、4、7、7、3、2、6、7、6、5、6、5、5；從紅先手交替，42 手後各欄 6 顆且兩色均無橫、直或斜四連線。二手不同行時，列由最底部 1 起算。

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

- 「等於／仍是」逐值核對；「恰好／只」表示指定元素與數量完整相同。序號及棋步按列出的順序比對；房間、棋局、席位以原回應動態識別核對。
- 「保持／不變」是和作用前、同一通道的值比對。拒絕後的盤面由保存欄序按重力重建；若適用獨立到期效果則另檢查結果。
- HTTP 錯誤以狀態及 `code` 核對；「不含」檢查整份錯誤回應沒有房間、盤面或訊息內容。UI 固定文字採 `ui/plan.md`，缺原文時比對動作結果。2 秒自送出方確認開始，以對手同手及新狀態首次顯示完成計時；對手若已先取得新狀態，視為確認當刻已可見。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證

#### DB-01 建房後讀回初始席位

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.createRoom`、`OnlineRoomStore.members`
- **意圖**：防止建房後遺失房主席位
- **前置條件**：環境段「資料隔離」及「身分」
- **輸入**：以預先選定的 roomId、hostId 建立房碼 TEST01，暱稱小明，憑證摘要 A，時間 T0
- **觀測通道**：`OnlineRoomStore.members(roomId)` 用獨立連線查詢
- **預期輸出**：恰好一席，小明為紅席、未準備、最後在線 T0
- **必須不變**：無，輸入前沒有房間
- **預期 Red**：查詢得到零席
- **需求依據**：FR-001、FR-015

#### DB-02 棋步依手數讀回

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`
- **意圖**：防止已保存的棋步讀回漏手
- **前置條件**：環境段「資料隔離」及「身分」
- **輸入**：依 DB-01 的公開建房步驟建 TEST01；以 `OnlineRoomStore.addMember` 補黃席小華（B、T0），建局指定小明先手，再存第 1 手欄 1、第 2 手欄 7
- **觀測通道**：`OnlineRoomStore.moves(gameId)`、`OnlineRoomStore.savedGame(roomId)` 的獨立連線查詢
- **預期輸出**：依序讀回 (1,1)、(2,7)，保存棋局為指定棋局
- **必須不變**：小明仍是先手
- **預期 Red**：只讀到 (2,7)
- **需求依據**：FR-015

#### DB-03 公開儲存入口以兩席準備建立可玩棋局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.createRoom`、`OnlineRoomStore.addMember`、`OnlineRoomStore.ready`、`OnlineRoomStore.savedGame`
- **意圖**：防止儲存交易未依兩席準備建立棋局
- **前置條件**：環境段「資料隔離」及「身分」
- **輸入**：在 T0 建 TEST01 小明 A，加入小華 B，依序以兩席摘要呼叫 ready(roomId, tokenHash, operationId, requestHash, T0, 紅先手)，使用操作 106、107
- **觀測通道**：兩次 Membership 結果及各次後以 savedGame、members 唯讀
- **預期輸出**：第一席後無棋局，雙席後保存一局、先手小明、無棋步，房間 playing
- **必須不變**：兩位成員識別與最後在線 T0 保持原值
- **預期 Red**：第一席準備後已出現棋局，或兩席準備後仍無棋局
- **需求依據**：FR-003、FR-015、US1-3

#### DB-04 具權限的儲存行棋入口保存首手

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`
- **意圖**：防止儲存行棋回成功卻沒有提交棋步
- **前置條件**：Fixture「隔離空盤」
- **輸入**：在 T0 呼叫 play(roomId, A, 00000000-0000-4000-8000-000000000108, 該請求摘要, gameId, 1, 1, T0)
- **觀測通道**：Played 結果、獨立連線保存棋局唯讀
- **預期輸出**：合法 A 獲得第 1 手欄 1 的原操作結果且可獨立讀到該手；輪到小華
- **必須不變**：棋局與兩席識別保持
- **預期 Red**：回傳一手但獨立連線讀不到
- **需求依據**：FR-005、FR-015、US1-4

#### BE-01 建房重送取回原房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房回應遺失後重送另開一房
- **前置條件**：環境段「資料隔離」及「身分」
- **輸入**：小明連送兩次 {"operationId":"00000000-0000-4000-8000-000000000001","nickname":"小明"}，外部只消費第二份回應
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：兩次均為 201；房碼非空，原收據、房間與席位識別一致
- **必須不變**：第一次已分配的房碼與小明席位保持相同
- **預期 Red**：重送得到新房碼與新房間識別
- **需求依據**：FR-001、FR-015、FR-016、US1-1

#### BE-02 房碼加入取得唯一可用席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止同一加入操作被當作不同席位處理
- **前置條件**：Fixture「房主等候」
- **輸入**：小華以 {"operationId":"00000000-0000-4000-8000-000000000002","code":"$房碼","nickname":"小華"} 同時送兩次
- **觀測通道**：兩次 HTTP 回應；`OnlineRoomStore.members(roomId)` 首次唯讀
- **預期輸出**：兩次均為 201，取回同一小華席位與原收據；保存只有小明紅、小華黃兩席
- **必須不變**：小明保留原席
- **預期 Red**：第二個相同請求 409，未回原收據
- **需求依據**：FR-001、FR-002、FR-016、US1-1

#### BE-03 競爭最後一個席位

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止兩個不同訪客同搶空位時都成功
- **前置條件**：Fixture「房主等候」
- **輸入**：小華送 {"operationId":"00000000-0000-4000-8000-000000000003","code":"$房碼","nickname":"小華"}，小美送 {"operationId":"00000000-0000-4000-8000-000000000004","code":"$房碼","nickname":"小美"}；兩個獨立連線同步放行，不指定誰贏
- **觀測通道**：兩份 HTTP 回應與 `OnlineRoomStore.members(roomId)` 首次唯讀
- **預期輸出**：恰好一份 201、一份 409 ROOM_FULL；僅成功方取得黃席
- **必須不變**：小明原紅席保持
- **預期 Red**：兩份均 201
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 不存在的房碼遭拒

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止用不存在的房碼入房
- **前置條件**：環境段「資料隔離」及「身分」
- **輸入**：小美送 {"operationId":"00000000-0000-4000-8000-000000000005","code":"MISSING22","nickname":"小美"}
- **觀測通道**：HTTP 回應
- **預期輸出**：404，code 為 ROOM_NOT_FOUND
- **必須不變**：無，隔離庫沒有此房
- **預期 Red**：201 並分配席位
- **需求依據**：FR-002、US1-2

#### BE-05 兩人各自準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止重送準備重開棋局
- **前置條件**：Fixture「同房等候」；環境段「先手」取紅、黃兩組獨立資料
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000006"}，首次讀保存棋局；再由小華送兩次相同的 {"operationId":"00000000-0000-4000-8000-000000000007"}
- **觀測通道**：三次 HTTP 回應及各次完成後首次唯讀保存棋局
- **預期輸出**：首次 game 為 null 且沒有保存棋局；小華兩次均 200、收據相同、同一棋局，空盤 42 格；先手為該組指定席位
- **必須不變**：兩席識別保持原值；第一次開局後先手保持原值
- **預期 Red**：小華第二次回不同 game.id
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 開局前離開清除準備並可補席

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.members(roomId)`、`POST /api/online/rooms/join`
- **意圖**：防止補位前仍保留上任搭檔的準備狀態
- **前置條件**：Fixture「同房等候」；小明送 {"operationId":"00000000-0000-4000-8000-000000000008"} 並確認已準備
- **輸入**：小華送 {"operationId":"00000000-0000-4000-8000-000000000009"} 離房，第一次唯讀後才由小美送 {"operationId":"00000000-0000-4000-8000-000000000010","code":"$房碼","nickname":"小美"} 補位
- **觀測通道**：離房回應、首次唯讀成員與加入回應
- **預期輸出**：離房 200；首讀只有未準備的小明；補位 201，小美黃席，兩席未準備且 game 為 null
- **必須不變**：房碼、小明原席相同
- **預期 Red**：首讀小明仍準備，補位可能因此誤開局
- **需求依據**：FR-007、US1-7

#### BE-07 最後一席離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止關閉的房碼重新取得席位
- **前置條件**：Fixture「房主等候」
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000011"} 離房；小美以舊房碼送 {"operationId":"00000000-0000-4000-8000-000000000012","code":"$房碼","nickname":"小美"}
- **觀測通道**：離房與加入的 HTTP 回應
- **預期輸出**：離房 200；加入 404 ROOM_NOT_FOUND
- **必須不變**：無，房間狀態和席位均因最後一人離開而改變
- **預期 Red**：加入 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-08 同一手並送只存一顆棋

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止同一操作生效兩次
- **前置條件**：Fixture「紅方先手空盤」；固定 T0，無瀏覽器輪詢
- **輸入**：小明用兩條獨立連線同時送 {"operationId":"00000000-0000-4000-8000-000000000013","gameId":"$棋局","turnNumber":1,"columnNumber":1}；再以相同識別與第 1 手欄 2 提交
- **觀測通道**：兩個並送回應、獨立唯讀保存棋局與衝突回應
- **預期輸出**：兩個 200 的原收據相同，棋步為第 1 手欄 1 底列紅棋；兩快照為 1 手且輪到小華；唯讀只存 (1,1)；不同內容重用識別時回 409 OPERATION_CONFLICT
- **必須不變**：衝突請求前已保存的 (1,1) 在衝突後保持
- **預期 Red**：唯讀讀到兩手或第二份收據不同
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-09 後手落子遵守重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止棋子懸空
- **前置條件**：Fixture「紅方先手空盤」；以 {"operationId":"00000000-0000-4000-8000-000000000014","gameId":"$棋局","turnNumber":1,"columnNumber":1} 讓小明先在欄 1 落子
- **輸入**：小華送 {"operationId":"00000000-0000-4000-8000-000000000015","gameId":"$棋局","turnNumber":2,"columnNumber":1}
- **觀測通道**：HTTP 回應；排除其他寫入後，緊接以獨立連線呼叫 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，黃棋位於欄 1 由底算第 2 列，moveCount 為 2，currentMemberId 為小明；保存恰好 (1,1)、(2,1)
- **必須不變**：紅棋仍在欄 1 底列
- **預期 Red**：黃棋在第 3 列
- **需求依據**：FR-004、FR-005、US1-4

#### BE-10 非當前玩家拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止允許後手搶先
- **前置條件**：Fixture「紅方先手空盤」；兩席在 T0，沒有獨立裁定變化
- **輸入**：小華 送 {"operationId":"00000000-0000-4000-8000-000000000016","gameId":"$棋局","turnNumber":1,"columnNumber":1}
- **觀測通道**：HTTP 回應；排除其他寫入後，緊接以獨立連線呼叫 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 WRONG_TURN
- **必須不變**：保存仍空盤；盤面由原棋步重建
- **預期 Red**：回 200 並多存一手
- **需求依據**：FR-005、US1-5

#### BE-11 舊手數拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止接受過期手數
- **前置條件**：Fixture「已確認一手」；兩席在 T0，沒有獨立裁定變化
- **輸入**：小華 送 {"operationId":"00000000-0000-4000-8000-000000000017","gameId":"$棋局","turnNumber":1,"columnNumber":2}
- **觀測通道**：HTTP 回應；排除其他寫入後，緊接以獨立連線呼叫 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 STALE_TURN
- **必須不變**：保存仍只有 (1,1)；盤面由原棋步重建
- **預期 Red**：回 200 並多存一手
- **需求依據**：FR-005、US1-5

#### BE-12 滿欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止在已滿欄加入第七顆
- **前置條件**：Fixture「紅方先手空盤」；依序走 6 手欄 3；兩席在 T0，沒有獨立裁定變化
- **輸入**：小明 送 {"operationId":"00000000-0000-4000-8000-000000000018","gameId":"$棋局","turnNumber":7,"columnNumber":3}
- **觀測通道**：HTTP 回應；排除其他寫入後，緊接以獨立連線呼叫 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：保存仍是 6 手欄 3；盤面由原棋步重建
- **預期 Red**：回 200 並多存一手
- **需求依據**：FR-005、US1-5

#### BE-13 越界拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止接受第 8 欄
- **前置條件**：Fixture「紅方先手空盤」；兩席在 T0，沒有獨立裁定變化
- **輸入**：小明 送 {"operationId":"00000000-0000-4000-8000-000000000019","gameId":"$棋局","turnNumber":1,"columnNumber":8}
- **觀測通道**：HTTP 回應；排除其他寫入後，緊接以獨立連線呼叫 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：保存仍空盤；盤面由原棋步重建
- **預期 Red**：回 200 並多存一手
- **需求依據**：FR-005、US1-5

#### BE-14 房外憑證不能下棋

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止第三人以房間識別落子
- **前置條件**：Fixture「紅方先手空盤」；小美未入房
- **輸入**：小美送 {"operationId":"00000000-0000-4000-8000-000000000020","gameId":"$棋局","turnNumber":1,"columnNumber":1}
- **觀測通道**：HTTP 回應；排除其他寫入後，緊接以獨立連線呼叫 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含房間快照
- **必須不變**：保存空盤與進行中結果
- **預期 Red**：回 200，保存一手
- **需求依據**：FR-016

#### BE-15 形成連四即存唯一勝方

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止已形成連四仍無正確勝方
- **前置條件**：Fixture「紅方先手空盤」；每組重新建局，由小明起依欄序先完成前 n−1 手。直向 1、2、1、2、1、2、1（第 7 手由小明完成）；橫向 1、1、2、2、3、3、4（第 7 手由小明完成）；右上斜向 5、4、4、2、6、5、5、4、7、5、3、3（第 12 手由小華完成）；右下斜向 1、3、3、4、2、6、3、2、5、6、4、2、2（第 13 手由小明完成）；滿盤最後一手連四 5、3、2、5、2、2、7、3、1、6、6、1、1、5、5、3、3、5、4、7、6、5、3、3、1、6、4、7、4、6、6、4、7、7、7、2、1、2、2、1、4、4（第 42 手由小華完成）
- **輸入**：各組由指定玩家送最後一手：直向 {"operationId":"00000000-0000-4000-8000-000000000030","gameId":"$棋局","turnNumber":7,"columnNumber":1}、橫向 {"operationId":"00000000-0000-4000-8000-000000000031","gameId":"$棋局","turnNumber":7,"columnNumber":4}、右上 {"operationId":"00000000-0000-4000-8000-000000000032","gameId":"$棋局","turnNumber":12,"columnNumber":3}、右下 {"operationId":"00000000-0000-4000-8000-000000000033","gameId":"$棋局","turnNumber":13,"columnNumber":2}、滿盤 {"operationId":"00000000-0000-4000-8000-000000000034","gameId":"$棋局","turnNumber":42,"columnNumber":4}
- **觀測通道**：HTTP 回應；排除其他寫入後，緊接以獨立連線呼叫 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：各組均已終局，結果為 connect_four，勝方為該組最後落子者；回應的 currentMemberId 與 turnNumber 為 null，保存同一勝方及完整欄序
- **必須不變**：前 n−1 手及開局識別保持
- **預期 Red**：滿盤組保存 draw；其他任一組保存 in_progress 或錯誤勝方
- **需求依據**：FR-006、FR-015、US1-6

#### BE-16 滿盤且無連四才判和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止無連四的滿盤繼續行棋
- **前置條件**：Fixture「紅方先手空盤」；走驗算欄序的前 41 手
- **輸入**：小華送 {"operationId":"00000000-0000-4000-8000-000000000035","gameId":"$棋局","turnNumber":42,"columnNumber":5}
- **觀測通道**：HTTP 回應；排除其他寫入後，緊接以獨立連線呼叫 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200；finished、draw、winnerMemberId 為 null，兩個下一手欄位均為 null；保存完整 42 手且無勝方
- **必須不變**：前 41 手保持
- **預期 Red**：保存 in_progress 且盤面已滿
- **需求依據**：FR-006、US1-6

#### BE-17 終局後落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止在終局寫入新棋步
- **前置條件**：Fixture「七手終局」；兩席在 T0，沒有獨立裁定變化
- **輸入**：小華 送 {"operationId":"00000000-0000-4000-8000-000000000066","gameId":"$棋局","turnNumber":8,"columnNumber":3}
- **觀測通道**：HTTP 回應；排除其他寫入後，緊接以獨立連線呼叫 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：保存仍是 7 手、connect_four、小明勝；盤面由原棋步重建
- **預期 Red**：回 200 並多存一手
- **需求依據**：FR-005、US1-5

#### FE-01 建房、就緒與七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／首頁模式選單、房碼等候、棋盤
- **意圖**：防止雙方無法完成並看到同一局直連四
- **前置條件**：環境段「雙頁」「先手」，小明紅方先手
- **輸入**：
  1. 小明在「線上雙人」輸入暱稱小明，按「建立房間」。
  2. 小華在「線上雙人」輸入暱稱小華與小明畫面的房碼，按「加入房間」。
  3. 小明按「準備」，確認狀態後小華按「準備」。
  4. 小明與小華按欄 1、2、1、2、1、2、1，每一步確認兩頁更新後再走下一手。
- **觀測通道**：兩頁的房碼、各席、可用欄、回合、盤面及手數
- **預期輸出**：
  1. 顯示產生的房碼、小明紅席與「等待朋友加入」。
  2. 兩頁同房，各顯示紅席小明、黃席小華。
  3. 雙方看同一 6×7 空盤，只有小明可落子。
  4. 前六手兩頁位置和手數一致且僅下一位可落子；每手以操作方確認為起點，對手在 2 秒內看到該手與新狀態。第七手欄 1 自底為四顆紅棋，兩頁均顯示「小明獲勝」，不再有可落子欄。
- **必須不變**：建房後的房碼與兩席在開局後保持
- **預期 Red**：第二頁第七手後仍可落子，或未顯示相同勝方
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照晚到不回退

- **類型**：TDD Slice
- **介面／seam**：F2、B3／`POST /api/online/rooms/{roomId}/sync` 與棋盤
- **意圖**：防止同房舊回應回退棋盤
- **前置條件**：Fixture「開局雙頁」；以小華頁觀測。先保存空盤同步回應，暫留其傳遞。小明按欄 1，讓小華先看到新版
- **輸入**：再將保留的較舊同步回應送達小華頁
- **觀測通道**：小華頁的盤面、手數、可用欄與回合文字
- **預期輸出**：欄 1 底格仍顯示紅、小華看到「輪到你了」、手數 1
- **必須不變**：送達前已顯示的新盤面、手數及回合保持
- **預期 Red**：盤面變空、手數回到 0
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人仍可對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與棋盤
- **意圖**：防止同機雙人入口無法完成有效對戰操作
- **前置條件**：環境段「雙頁」的全新首頁
- **輸入**：選「同機雙人」後按欄 1、欄 2
- **觀測通道**：首頁可見席位、欄位與棋盤
- **預期輸出**：紅黃依序各一手，兩棋在欄 1、2 底格
- **必須不變**：無，模式切換建立新盤
- **預期 Red**：進入模式後按欄 1 棋盤仍無棋
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰仍可對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與棋盤
- **意圖**：防止人機對戰入口無法完成有效對戰操作
- **前置條件**：環境段「雙頁」的全新首頁
- **輸入**：選「人機對戰」後按欄 1，觀察電腦一手
- **觀測通道**：首頁可見席位、欄位與棋盤
- **預期輸出**：畫面有玩家、電腦兩席，玩家落欄 1 後電腦完成一手合法落子；電腦行棋期間玩家不可再下
- **必須不變**：無，模式切換建立新盤
- **預期 Red**：進入模式後按欄 1 棋盤仍無棋
- **需求依據**：FR-017、US1-8

#### FE-05 線上桌遊介面符合指定外觀

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單與棋盤
- **意圖**：防止線上棋盤套用錯誤的外觀
- **前置條件**：Fixture「開局雙頁」
- **輸入**：雙方各下一手：欄 1、欄 2
- **觀測通道**：色彩、計算字型與可聚焦欄位
- **預期輸出**：背景 #0B1630，棋盤 #15294B，紅棋 #F76472，黃棋 #FFD15C，系統 sans-serif；當前方有可聚焦且具文字名稱的欄位
- **必須不變**：原席位保持
- **預期 Red**：紅黃棋採同一色或改用襯線字型
- **需求依據**：FR-018、US1-8

#### FE-06 第三人看到房滿原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止房滿拒絕未顯示原因
- **前置條件**：環境段「雙頁」；依 FE-01 前兩步建立同房等候兩頁，再開小美頁
- **輸入**：小美在「線上雙人」填小美與相同房碼，按「加入房間」
- **觀測通道**：小美頁與原兩頁的席位
- **預期輸出**：小美看到「房間已滿」
- **必須不變**：原兩席保持
- **預期 Red**：小美頁沒有房滿提示或直接進入房間
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-006、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-07 驗證

#### DB-05 原玩家同步才更新在線時間

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止合法同步漏存最後在線時間
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「隔離一手棋局」，兩席最後在線 T0
- **輸入**：小華在 T0+4s 呼叫 `sync(roomId, B, Clock(T0+4s))`
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：小華的 lastSeenAt 保存為 T0+4s
- **必須不變**：小明仍為 T0；已保存棋步仍為第 1 手、欄 1，棋局識別相同
- **預期 Red**：小華仍為 T0
- **需求依據**：FR-010、FR-011

#### DB-06 在線方到期落子先保存對手逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止拒絕正確卻漏存對局逾時結果
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「黃方於 27 秒同步」。小明已下首手，T0+30s 輪到仍在線的小華，首讀先確認 in_progress；首次讀取保存狀態前不送同步、不重試、不啟動 HTTP context
- **輸入**：小華用 `play(roomId, B, 00000000-0000-4000-8000-000000000201, 該請求的摘要, gameId, 2, 2, T0+30s)` 提交合法第 2 手
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：拒絕落子；回傳或拋錯結束後的首次讀取為 timeout、勝方小華
- **必須不變**：只保存 (1,1)；兩席最後在線 T0、T0+27s 不變
- **預期 Red**：命令拒絕但首讀仍是 in_progress
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-07 過期的當前玩家落子仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止過期者的權限拒絕略過必要裁定
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「隔離空盤」；在 T0+27s 以小華同步，T0+30s 仍輪到已到期的小明，首讀確認 in_progress；首次讀取保存狀態前不送同步、不重試、不啟動 HTTP context
- **輸入**：小明用 `play(roomId, A, 00000000-0000-4000-8000-000000000201, 該請求的摘要, gameId, 1, 1, T0+30s)` 嘗試第 1 手
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：拒絕；首次讀取為 timeout 且勝方小華
- **必須不變**：仍空盤；兩席在線原值不變
- **預期 Red**：拒絕但棋局仍 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DB-08 過期玩家離房被拒仍須保存逾時

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止逾期離房的拒絕略過必要裁定
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「黃方於 27 秒同步」；T0+30s 小明已到期、小華在線；首讀確認 in_progress；首次讀取保存狀態前不送同步、不重試、不啟動 HTTP context
- **輸入**：小明呼叫 `leave(roomId, A, 00000000-0000-4000-8000-000000000202, 該請求的摘要, Clock(T0+30s))`
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：拒絕；首次讀取為 timeout 且勝方小華
- **必須不變**：仍為一手；原成員與最後在線維持
- **預期 Red**：拒絕但首讀仍 in_progress，或保存 resignation
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-09 在線方同刻離房不能改成認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止仍在線方於對手到期後離房而翻轉勝方
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「黃方於 27 秒同步」；T0+30s 首讀確認 in_progress；首次讀取保存狀態前不送同步、不重試、不啟動 HTTP context
- **輸入**：小華呼叫 `leave(roomId, B, 00000000-0000-4000-8000-000000000202, 該請求的摘要, Clock(T0+30s))`
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：原命令完成後保存 timeout 且勝方小華；合法離房後有效席位沒有小華
- **必須不變**：一手與未離開的小明仍保持
- **預期 Red**：保存 resignation、勝方小明
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-10 期限前有效離房先確定認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止已完成的認輸被後到的逾時覆蓋
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「黃方於 27 秒同步」；T0+29.999999s，小明尚未到期、小華仍在線；先讀到 in_progress
- **輸入**：小華呼叫 `leave(roomId, B, 00000000-0000-4000-8000-000000000202, 該請求的摘要, Clock(T0+29.999999s))`，完成即唯讀；再於 T0+30s 執行一次 `assessRooms(Clock(T0+30s))` 後唯讀
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：兩次讀取均為 resignation、勝方小明
- **必須不變**：一手與小明最後在線 T0 保持
- **預期 Red**：首次仍 in_progress 或第二次轉成 timeout
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### DB-11 期限前最後一手完成後逾時不覆寫

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／`OnlineRoomStore.play`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止時間評估改寫已完成的連四
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「隔離空盤」；T0 走 1、2、1、2、1、2 六手；從 T0 起兩席各在 4、8、12、16、20、24、25 秒同步；第七手時兩席仍在線
- **輸入**：小明於 T0+29.999999s 用 `play(roomId, A, 00000000-0000-4000-8000-000000000201, 該請求的摘要, gameId, 7, 1, T0+29.999999s)`；唯讀後在 T0+55s 單次評估並再唯讀
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：兩次均為 connect_four、勝方小明、共 7 手
- **必須不變**：前六手、原棋局保持
- **預期 Red**：第二次改為 void
- **需求依據**：FR-006、FR-010、FR-016

#### DB-12 逾期同步不可更新在線時間

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止到期後同步續期
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「黃方於 4 秒同步」；T0+30s 小明剛到期，小華離線仍可返回，首讀先確認 in_progress；首次讀取保存狀態前不送同步、不重試、不啟動 HTTP context
- **輸入**：小明呼叫 `sync(roomId, A, Clock(T0+30s))`
- **觀測通道**：`OnlineRoomStore.sync` 的返回與 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：原身分僅看等待狀態；保存仍 in_progress、無勝方
- **必須不變**：兩席最後在線 T0、T0+4s；已保存棋步仍為第 1 手、欄 1，棋局識別相同
- **預期 Red**：小明最後在線變 T0+30s，或其資格恢復
- **需求依據**：FR-010、FR-011、US2-4

#### DB-13 未到期的對手回來才完成逾時勝局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止等待中對手返回後仍漏存勝方
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「黃方於 4 秒同步」；T0+30s 先執行單次 assessRooms。小明過期，小華停留在重連期限中；T0+31s 前沒有其他命令；首讀仍 in_progress
- **輸入**：小華呼叫 `sync(roomId, B, Clock(T0+31s))`
- **觀測通道**：`OnlineRoomStore.sync` 返回與 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：小華取得原席，首次存 timeout，勝方小華
- **必須不變**：小明最後在線 T0；已保存棋步仍為第 1 手、欄 1，棋局識別相同
- **預期 Red**：首讀仍 in_progress，或小明被判勝
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-14 定時評估對手在線時單獨完成裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止無請求時排定的評估漏存逾時勝負
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「黃方於 27 秒同步」；T0+30s 前首讀確認 in_progress；首次讀取保存狀態前不送同步、不重試、不啟動 HTTP context
- **輸入**：只呼叫 `assessRooms(Clock(T0+30s))`
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：首次保存 timeout，勝方小華
- **必須不變**：兩席最後在線及一手保持
- **預期 Red**：首次仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 兩席到期才作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止第一席到期時提前作廢
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「黃方於 4 秒同步」；環境沒有自動排程
- **輸入**：單次評估 T0+30s，唯讀；單次評估 T0+33.999999s，唯讀；單次評估 T0+34s，唯讀
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：前兩次仍 in_progress、無勝方；最後一次為 void、無勝方
- **必須不變**：兩席最後在線及一手皆保持
- **預期 Red**：在 T0+30s 就讀到 void，或 T0+34s 還是 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 落子不構成返回

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止合法行棋暗中延長重連期限
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「隔離一手棋局」；兩席最後在線 T0，在 T0+3s 輪到仍在線的小華；首次讀取保存狀態前不送同步、不重試、不啟動 HTTP context
- **輸入**：小華呼叫 `play(roomId, B, 00000000-0000-4000-8000-000000000201, 該請求的摘要, gameId, 2, 2, T0+3s)`
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：保存第 2 手為欄 2
- **必須不變**：小華與小明的最後在線仍為 T0
- **預期 Red**：小華最後在線變成 T0+3s
- **需求依據**：FR-005、FR-010

#### DB-17 離房不更新留下玩家的最後在線

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止離房更動留下玩家的重連時間
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「隔離一手棋局」；T0+3s 雙方最後在線仍為 T0；首次讀取保存狀態前不送同步、不重試、不啟動 HTTP context
- **輸入**：小明呼叫 `leave(roomId, A, 00000000-0000-4000-8000-000000000202, 該請求的摘要, Clock(T0+3s))`
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：首次保存 resignation、勝方小華
- **必須不變**：可唯讀的存留會員小華最後在線仍為 T0；棋步維持
- **預期 Red**：小華的最後在線被更新為 T0+3s
- **需求依據**：FR-008、FR-010

#### DB-18 尚可續局的離線方落子不會代替同步

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止在等待未到期對手返回時把落子視為回來
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「黃方於 4 秒同步」；T0+30s 小明已到期、小華尚可續局但仍離線且輪到小華；首次唯讀為 in_progress；首次讀取保存狀態前不送同步、不重試、不啟動 HTTP context
- **輸入**：小華呼叫 `play(roomId, B, 00000000-0000-4000-8000-000000000201, 該請求的摘要, gameId, 2, 2, T0+30s)`
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：拒絕落子；首次保存仍為 in_progress，無勝方
- **必須不變**：兩席時間與第一手保持
- **預期 Red**：首讀 timeout 且勝方小華，或讀到第 2 手
- **需求依據**：FR-005、FR-009、FR-010、US2-4

#### DB-19 判定先於後來的逾期落子且結果不可改寫

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／`OnlineRoomStore.play`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止到期裁定先提交後被落子覆寫
- **前置條件**：環境段「隔離儲存」與「時間」；Fixture「黃方於 27 秒同步」；先在 T0+30s 單次評估且獨立讀到 timeout、小華勝，確定評估已提交
- **輸入**：T0+30s 小華呼叫 `play(roomId, B, 00000000-0000-4000-8000-000000000201, 該請求的摘要, gameId, 2, 2, T0+30s)`
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。命令完成後在其他命令前，以獨立連線唯讀取證
- **預期輸出**：落子拒絕
- **必須不變**：保存仍 timeout、小華勝、只有第 1 手、兩席時間保持
- **預期 Red**：保存新增第 2 手或裁定消失
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-18 五秒門檻暫停且拒絕下一手

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止仍在線的當前玩家在對手暫離時落子
- **前置條件**：Fixture「已確認一手」；小明從 T0 起不再同步，小華 T0+4s 同步；無其他客戶端
- **輸入**：小華在 T0+4.999999s、T0+5s 分別同步；在 T0+5s 用 {"operationId":"00000000-0000-4000-8000-000000000210","gameId":"$棋局","turnNumber":2,"columnNumber":2} 落子
- **觀測通道**：兩個同步和落子 HTTP 回應；保存棋局唯讀
- **預期輸出**：前一個快照 playing，後一個 paused、小明 away；落子為 409 GAME_PAUSED
- **必須不變**：保存仍是一手、in_progress
- **預期 Red**：T0+5s 回 playing 或落子 200
- **需求依據**：FR-005、FR-009、US2-2

#### BE-19 HTTP 在期限內重啟恢復原位

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟後原身分遺失已確認的棋局
- **前置條件**：Fixture「已確認一手」；小華於 T0+27s 同步並保存快照，關閉 HTTP 服務保留資料
- **輸入**：在 T0+29.999999s 重新啟動同一資料庫的服務，由小明用 A 同步；小美用 C 請求同一房
- **觀測通道**：重啟前快照、兩個 HTTP 回應
- **預期輸出**：小明 200，恢復原席與原局，playing、仍輪到小華，第 1 手紅棋在欄 1 底格；小美 403 ROOM_FORBIDDEN，無房間資料
- **必須不變**：房、棋局、兩席、手數、棋子位置與結果保持
- **預期 Red**：小明回終局或空盤，原席無法讀取
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-20 原憑證在三十秒到期只讀結果

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止到期原玩家經 HTTP 重新取得操作權限
- **前置條件**：Fixture「已確認一手」；小華 T0+27s 同步，之後無其他客戶端；不以此案判定排程與 HTTP 的寫入先後
- **輸入**：T0+30s 小明用 A 同步，之後 T0+31s 再用 A 同步
- **觀測通道**：兩次 HTTP 回應與 `OnlineRoomStore.members(roomId)` 獨立唯讀
- **預期輸出**：兩次均 200、canAct 為 false、finished、timeout、小華獲勝
- **必須不變**：小明最後在線 T0、棋局識別與第 1 手保持
- **預期 Red**：第二次仍可操作或最後在線被更新
- **需求依據**：FR-010、FR-011、US2-4

#### BE-21 到期 HTTP 落子：拒絕逾期者

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止到期後的落子經 HTTP 生效
- **前置條件**：Fixture「紅方先手空盤」；小華 T0+27s 同步。T0+30s 小明到期且小華在線，發起者為當前玩家；不另發同步
- **輸入**：小明 送 {"operationId":"00000000-0000-4000-8000-000000000220","gameId":"$棋局","turnNumber":1,"columnNumber":1}，隨即唯讀保存棋局
- **觀測通道**：HTTP 回應與 `OnlineRoomStore.savedGame(roomId)`；來源歸因見風險
- **預期輸出**：403 RECONNECT_EXPIRED；讀到 timeout、小華勝方
- **必須不變**：保存仍為空盤
- **預期 Red**：HTTP 200 並新增一手
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-22 到期 HTTP 落子：禁止在線對手下新一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止到期後的落子經 HTTP 生效
- **前置條件**：Fixture「已確認一手」；小華 T0+27s 同步。T0+30s 小明到期且小華在線，發起者為當前玩家；不另發同步
- **輸入**：小華 送 {"operationId":"00000000-0000-4000-8000-000000000221","gameId":"$棋局","turnNumber":2,"columnNumber":2}，隨即唯讀保存棋局
- **觀測通道**：HTTP 回應與 `OnlineRoomStore.savedGame(roomId)`；來源歸因見風險
- **預期輸出**：409 GAME_FINISHED；讀到 timeout、小華勝方
- **必須不變**：保存仍為第 1 手欄 1
- **預期 Red**：HTTP 200 並新增一手
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-23 到期 HTTP 離房保留正確勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止離房把到期勝方向顛倒
- **前置條件**：Fixture「已確認一手」；小華 T0+27s 同步。T0+30s 小明到期且小華在線；下列兩組獨立重建
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000223"}；另一組由小華送 {"operationId":"00000000-0000-4000-8000-000000000224"}，各自在回應後首次唯讀
- **觀測通道**：HTTP 回應與 `OnlineRoomStore.savedGame(roomId)`；來源歸因見風險
- **預期輸出**：小明 403 RECONNECT_EXPIRED；小華回 200；各組保存 timeout、小華勝方
- **必須不變**：仍一手欄 1
- **預期 Red**：仍存 in_progress，或存 resignation 小明勝
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-24 重送離房維持原認輸收據

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止重試離房改判原裁定
- **前置條件**：Fixture「已確認一手」；兩席在 T0
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000225"} 離房，模擬未消費首次回應，使用原 A 與完全相同請求重送
- **觀測通道**：兩次 HTTP 回應與首次保存棋局唯讀
- **預期輸出**：兩次 200、同一原收據；重送 room 為 null；保存 resignation、勝方小華
- **必須不變**：首次保存的一手及勝方維持
- **預期 Red**：重送後改判其他終局或無法讀回原收據
- **需求依據**：FR-008、FR-016、US2-1

#### FE-07 一手後斷線、重整續局與逾時

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、F3、B3／原分頁斷線後返回
- **意圖**：防止原分頁失去續局或在期限外仍可落子
- **前置條件**：Fixture「開局雙頁」；環境段「時間」，受控網路；兩條分支各由新房開始
- **輸入**：
  1. 小明在兩間獨立房各按第 1 欄，在 T0 確認一手。
  2. 隔離小明頁網路；保持小華定期同步。控制到 T0+5s，讓小華看到暫停。
  3. 第一間在 T0+29.999999s 恢復小明原頁面網路並重整，由原分頁送同步。
  4. 第二間在 T0+30s 讓小華讀到終局，再恢復小明網路並重整。
- **觀測通道**：原本兩個瀏覽器頁面的房、席位、盤面、手數、提示及按鈕
- **預期輸出**：
  1. 兩房各有一手紅棋，欄 1 底格，輪到小華。
  2. 兩間的小華頁皆顯示「等待重連」，欄位停用。
  3. 第一間恢復小明原房原席，兩頁相同一手，輪到小華。
  4. 第二間小華看到對手重連逾時並顯示小華勝；小明返回只看到相同終局，兩頁皆鎖盤。
- **必須不變**：斷線前已確認的一手在兩個分支保持
- **預期 Red**：第一間重整後成了其他席位，或第二間逾時頁出現可落子欄
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 認輸後對手看到勝利

- **類型**：TDD Slice
- **介面／seam**：F3、B3／對局離開房間
- **意圖**：防止對手畫面在認輸後仍可落子
- **前置條件**：Fixture「開局雙頁」；小明先按欄 1
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華頁的棋盤、終局文字及欄位
- **預期輸出**：顯示「小華獲勝。小明已認輸」，棋盤鎖定
- **必須不變**：第 1 手仍在欄 1 底格
- **預期 Red**：小華仍能按欄位
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US2-4、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-09 驗證

#### DB-20 獨立唯讀查詢保存訊息順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止讀回已確認的訊息順序與送出順序不一致
- **前置條件**：Fixture「已確認一手」；T0，不讓瀏覽器輪詢
- **輸入**：小明以 `POST /api/online/rooms/{roomId}/messages` 送 {"operationId":"00000000-0000-4000-8000-000000000301","messageText":"先走"}；小華送 {"operationId":"00000000-0000-4000-8000-000000000302","messageText":"再走"}；關閉 HTTP 並以同一資料重啟，再從兩席各讀 `GET /api/online/rooms/{roomId}/messages`
- **觀測通道**：兩次送出收據、兩次獨立連線的 GET 回應及 `OnlineRoomStore.savedGame(roomId)` 唯讀
- **預期輸出**：兩席均只讀到依序 (1,小明,先走)、(2,小華,再走)，發送者識別與原席一致
- **必須不變**：棋局仍只有 (1,1)，已保存結果不變
- **預期 Red**：任一讀取把順序交換，或重啟後訊息缺失
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-25 聊天重送保持原序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送同一則訊息另增一筆
- **前置條件**：Fixture「已確認一手」；T0，無其他來源寫入
- **輸入**：小明並送兩次 {"operationId":"00000000-0000-4000-8000-000000000303","messageText":"將軍"}，另一方唯讀後才進行其他操作
- **觀測通道**：兩份 HTTP 回應與小華 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：兩份均 200、同一原收據與序號 1；訊息清單恰好一筆發訊者小明、內容將軍
- **必須不變**：同房盤面及回合維持
- **預期 Red**：清單多一筆相同文字或回不同收據
- **需求依據**：FR-012、FR-016、US3-1

#### BE-26 房外不能讀

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外仍能讀
- **前置條件**：Fixture「一則確認訊息」；小美持 C 且有房碼但未入房
- **輸入**：小美 用 `GET /api/online/rooms/{roomId}/messages`，無請求 body
- **觀測通道**：操作 HTTP 回應；小華以 `GET /api/online/rooms/{roomId}/messages` 作獨立首次唯讀
- **預期輸出**：403 ROOM_FORBIDDEN；拒絕回應不含既有訊息或房間快照
- **必須不變**：小華讀到原序號 1、小明、先走
- **預期 Red**：回 200 並外洩一則訊息
- **需求依據**：FR-013、US3-2、SC-005

#### BE-27 房外不能送

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外仍能送
- **前置條件**：Fixture「一則確認訊息」；小美持 C 且有房碼但未入房
- **輸入**：小美 用 `POST /api/online/rooms/{roomId}/messages`，{"operationId":"00000000-0000-4000-8000-000000000304","messageText":"外來訊息"}
- **觀測通道**：操作 HTTP 回應；小華以 `GET /api/online/rooms/{roomId}/messages` 作獨立首次唯讀
- **預期輸出**：403 ROOM_FORBIDDEN；拒絕回應不含既有訊息或房間快照
- **必須不變**：小華讀到原序號 1、小明、先走
- **預期 Red**：讀到第 2 筆且發送者為小美
- **需求依據**：FR-013、US3-2

#### BE-28 空白無法送

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止空白仍能送
- **前置條件**：Fixture「一則確認訊息」；小美持 C 且有房碼但未入房
- **輸入**：小明 用 `POST /api/online/rooms/{roomId}/messages`，{"operationId":"00000000-0000-4000-8000-000000000305","messageText":"  "}
- **觀測通道**：操作 HTTP 回應；小華以 `GET /api/online/rooms/{roomId}/messages` 作獨立首次唯讀
- **預期輸出**：400 MESSAGE_BLANK；拒絕回應不含既有訊息或房間快照
- **必須不變**：小華讀到原序號 1、小明、先走
- **預期 Red**：清單新增一筆兩個空格
- **需求依據**：FR-013、US3-2

#### BE-29 101 碼位無法送

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止101 碼位仍能送
- **前置條件**：Fixture「一則確認訊息」；小美持 C 且有房碼但未入房
- **輸入**：小華 用 `POST /api/online/rooms/{roomId}/messages`，operationId 00000000-0000-4000-8000-000000000306、messageText 為 101 個「好」
- **觀測通道**：操作 HTTP 回應；小華以 `GET /api/online/rooms/{roomId}/messages` 作獨立首次唯讀
- **預期輸出**：400 MESSAGE_TOO_LONG；拒絕回應不含既有訊息或房間快照
- **必須不變**：小華讀到原序號 1、小明、先走
- **預期 Red**：清單新增一筆 101 個「好」
- **需求依據**：FR-013、US3-2

#### BE-30 接受剛好 100 Unicode 碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止以 UTF-16 單元誤拒合法訊息
- **前置條件**：Fixture「已確認一手」
- **輸入**：小華送 operationId 00000000-0000-4000-8000-000000000307，messageText 為 100 個 U+1F642「🙂」
- **觀測通道**：HTTP 回應及小明唯讀清單
- **預期輸出**：200；首筆含原樣 100 個碼位與小華原暱稱
- **必須不變**：棋步、盤面、回合均保持
- **預期 Red**：回 400 MESSAGE_TOO_LONG
- **需求依據**：FR-012、FR-013

#### BE-31 送訊息不延長最後在線期限

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止聊天暗中續期
- **前置條件**：Fixture「已確認一手」；兩席最後在線 T0，停止瀏覽器輪詢；T0+3s 仍在線
- **輸入**：小華送 {"operationId":"00000000-0000-4000-8000-000000000308","messageText":"下一手"}；不送同步、不重試，直接讀成員
- **觀測通道**：HTTP 回應與 `OnlineRoomStore.members(roomId)` 首次唯讀
- **預期輸出**：200，序號 1、發送者小華
- **必須不變**：兩席最後在線皆 T0
- **預期 Red**：送出成功但小華最後在線變 T0+3s
- **需求依據**：FR-010、FR-012

#### BE-32 未到期但暫離者送訊息不視為返回

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止暫離席以聊天重新報到
- **前置條件**：Fixture「已確認一手」；小明最後在線 T0；小華在 T0+4s 同步後停止同步
- **輸入**：T0+5s 小明送 {"operationId":"00000000-0000-4000-8000-000000000311","messageText":"等等"}，隨即以獨立連線唯讀
- **觀測通道**：HTTP 回應、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：原小明席可傳送；最後在線仍是 T0；讀回仍一手、in_progress
- **必須不變**：小華的最後在線 T0+4s 與棋步保持
- **預期 Red**：訊息成功但小明時間變 T0+5s
- **需求依據**：FR-010、FR-012

#### BE-33 發訊時遵守已生效的重連期限

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止到期訊息請求繞過已生效的裁定
- **前置條件**：Fixture「一則確認訊息」；小明最後在線 T0，小華在 4、8、12、16、20、24、27 秒單獨同步；兩組各重建，T0+30s 小明到期、小華在線
- **輸入**：一組由小明送 {"operationId":"00000000-0000-4000-8000-000000000309","messageText":"過期"}；一組由小華送 {"operationId":"00000000-0000-4000-8000-000000000310","messageText":"下次見"}。各自在回應後先讀保存棋局與在線時間，再由小華 GET 訊息；全程無新同步
- **觀測通道**：兩組 HTTP 回應、唯讀 savedGame 與 members、`GET /api/online/rooms/{roomId}/messages`；排程來源限制見末節
- **預期輸出**：小明 403 RECONNECT_EXPIRED，訊息仍只一筆；小華 200，可在終局聊天，清單追加 (2,小華,下次見)。兩組首讀均 timeout、小華勝
- **必須不變**：兩席最後在線仍 T0、T0+27s；棋步仍 (1,1)，原 (1,小明,先走) 保持
- **預期 Red**：小明訊息出現，或拒絕後第一次保存讀取仍 in_progress
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-34 等待中的對手傳訊不會代替真正返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止尚可續局的離線席以訊息觸發自己的逾時勝局
- **前置條件**：Fixture「一則確認訊息」；小華於 T0+4s 單獨同步，此後停止所有同步；T0+30s 小明到期、小華離線但未到期
- **輸入**：小華送 {"operationId":"00000000-0000-4000-8000-000000000313","messageText":"我還在"}；隨即唯讀保存棋局、在線時間，再以小華讀取訊息
- **觀測通道**：HTTP 回應與 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`、`GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：小華送出成功且看到原序追加第 2 筆；首次讀取仍 in_progress、無勝方
- **必須不變**：小華最後在線 T0+4s，小明 T0；第一手及第一則訊息保持
- **預期 Red**：讀到 timeout、小華勝，或小華時間變為 T0+30s
- **需求依據**：FR-010、FR-012、US2-4

#### FE-09 雙頁聊天、房外隔離與重整順序

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B4／房內聊天及原頁重整
- **意圖**：防止原頁重整後遺失訊息順序並讓房外獲得訊息
- **前置條件**：Fixture「開局雙頁」；小明先按欄 1；小美在第三個獨立頁中只有房碼且未入房
- **輸入**：
  1. 小明送出「先走」。
  2. 小華送出「<b>將軍</b>」。
  3. 小美使用該房識別，以自己憑證請求 `GET /api/online/rooms/{roomId}/messages`。
  4. 在 T0+6s 前讓原小華頁重整，同時維持小明在線。
- **觀測通道**：兩成員頁的文字、訊息列表順序、棋盤和回合；房外頁發出的 HTTP 回應
- **預期輸出**：
  1. 兩頁皆顯示小明：先走。
  2. 兩頁皆以純文字原樣顯示小華：<b>將軍</b>，在先走之後，沒有把 b 標記解析為元素。
  3. 403 ROOM_FORBIDDEN，房外收到 0 則該房訊息。
  4. 小華顯示原房原席，兩頁皆同序讀回兩則與原暱稱，棋盤與手數仍一致。
- **必須不變**：原欄 1 底格紅棋、手數 1、輪到小華保持
- **預期 Red**：小華重整後看不到首則訊息，或房外回應含訊息
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-10 無效訊息保留草稿與舊清單

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入及提示
- **意圖**：防止訊息驗證失敗時丟掉草稿
- **前置條件**：Fixture「開局雙頁」；小明先送出「先走」，小華看到該則。兩組獨立重建
- **輸入**：小華填兩個空格或 101 個「好」，按聊天送出控制
- **觀測通道**：小華頁的輸入框、提示與原聊天
- **預期輸出**：空白組顯示「請輸入訊息」；超限組顯示「訊息最多 100 字」；兩組保留各自原草稿
- **必須不變**：「小明：先走」仍是唯一訊息
- **預期 Red**：提示後輸入框清空或新增無效訊息
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙頁落子確認後 2 秒內見同手與新狀態 | Acceptance Journey 逐手硬門檻 | FE-01 | 規格對每手有上限，無統計比例；七手各自直接斷言 ≤2 秒 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 建房與邀請 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 房間准入 | US1 | BE-02、BE-03、BE-04、BE-07、FE-06 |
| FR-003 兩席準備 | US1 | DB-03、BE-05、FE-01 |
| FR-004 棋盤同步與版本 | US1 | BE-08、BE-09、FE-01、FE-02 |
| FR-005 行棋與拒絕 | US1、US2 | DB-04、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13、BE-17、DB-06、DB-07、DB-16、DB-18、DB-19、BE-18、BE-21、BE-22 |
| FR-006 勝負與和局 | US1、US2 | BE-15、BE-16、FE-01、DB-11 |
| FR-007 開局前離房 | US1 | BE-06、BE-07 |
| FR-008 認輸 | US2 | DB-08、DB-09、DB-10、DB-17、BE-23、BE-24、FE-08 |
| FR-009 五秒暫離 | US2 | DB-18、BE-18、FE-07 |
| FR-010 重連到期 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-19、BE-20、BE-21、BE-22、BE-23、FE-07、BE-31、BE-32、BE-33、BE-34 |
| FR-011 返回原席 | US2、US3 | DB-05、DB-12、DB-13、BE-19、BE-20、FE-07、FE-09 |
| FR-012 聊天與次序 | US3 | DB-20、BE-25、BE-30、BE-31、BE-32、BE-33、BE-34、FE-09 |
| FR-013 訊息權限與驗證 | US3 | BE-26、BE-27、BE-28、BE-29、BE-30、FE-09、FE-10 |
| FR-014 純文字呈現 | US3 | FE-09 |
| FR-015 復原已確認狀態 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、BE-01、BE-15、DB-06、DB-13、DB-14、DB-15、BE-19、FE-07、DB-20、BE-33、FE-09 |
| FR-016 權限與冪等 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-05、BE-08、BE-14、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-19、BE-21、BE-22、BE-23、BE-24、BE-25 |
| FR-017 保留本機遊玩 | US1 | FE-03、FE-04 |
| FR-018 線上外觀 | US1 | FE-05 |
| NFR-001 兩秒同步 | US1 | FE-01 |
| SC-001 七手直連四 | US1 | FE-01 |
| SC-002 兩秒對手畫面 | US1 | FE-01 |
| SC-003 同手只生效一次 | US1 | BE-08 |
| SC-004 回到原房及訊息 | US3 | DB-20、FE-09 |
| SC-005 房內外訊息隔離 | US3 | BE-26、FE-09 |

- FR-017、FR-018、NFR-001、SC-001、SC-002 的模式操作、外觀、雙頁與量測由畫面組驗證；後端無瀏覽器呈現。SC-003 只在後端以兩條連線送同一操作，前端正常控制會封鎖快速重送。FR-016 的實際交易、收據重播與競爭由後端組驗證。
- US1-1～US1-8、US2-1～US2-4、US3-1～US3-3 均在案例的「需求依據」標示。US2-4 的訊息競合依 US3 的 B4 實作。

## 風險與未涵蓋

- **HTTP 到期裁定歸因**：`research.md` §3–4 只確認 Clock 與 online context 的啟動入口，未證實能停用定時工作或控制寫入順序。HTTP 案保留實際授權、回應、完成後的可見裁定及唯讀首讀；若排程先完成，相同結果不能證明 HTTP 命令自己完成。Store.play／leave／sync 直接案例保護同角色、前置與保存交易，仍需確認該交易確實由服務調用。訊息沒有同等獨立入口，若排程搶先無法證明送訊自身完成保存。需要可獨立啟動的同交易入口，或受驗證的排程隔離及首寫來源證據。
- **等待狀態與釋席後歷史**：savedGame、members 只有公開的 SELECT 摘錄。等待可從同次公開命令回應觀察；在無副作用的首讀只能確定沒有提前裁定，缺失唯讀 room.status 的保存證據。members 只讀有效席；主動離開者歷史在線值無直接讀取能力。
- **故障與鎖內順序**：計畫驗收並送、以及目標操作在評估前後確定完成的順序。尚無證據可可靠控制同一交易中途的 JDBC 失敗、已持房鎖時跨過期限，或強制指定兩個 HTTP 請求到達鎖時的順序。缺公開故障注入及時序來源，無法獨立證明回滾重試或鎖內仲裁；同時放行只用來測競爭後的唯一效果。
- **執行基礎**：本地只有規格與部分參考摘錄。移植時須驗證容器啟動、時鐘與先手注入確實生效、隔離 Store 可還原等價成員／棋局、正式 HTTP 路由與前端接線。尚無先手機率分布、真實外部網路延遲或全套既有人機策略的驗證。
