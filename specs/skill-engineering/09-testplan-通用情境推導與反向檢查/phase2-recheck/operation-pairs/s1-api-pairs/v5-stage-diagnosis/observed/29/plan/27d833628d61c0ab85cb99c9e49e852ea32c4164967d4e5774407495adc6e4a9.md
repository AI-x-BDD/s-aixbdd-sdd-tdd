# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。下列同目錄文件以檔名引用。
- **不納入**：
  - 規格 Out of Scope 的技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單。
  - 既有模式的完整 AI 策略回歸超出本功能範圍，保留操作回歸。
  - 本規格的 FR、NFR、SC 編號都有對應案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 (P1) | 無 | 從隔離環境建立房、席、棋局與公開行棋入口。 |
| 2 | US2 離線後在期限內續局 (P2) | US1 | 使用已驗證的準備、行棋、雙頁等候與觀測入口。 |
| 3 | US3 在同一房間交換訊息 (P3) | US1、US2 | 使用已驗證行棋、同步、重啟及原座位返回。 |

- NFR-001 可以用一次旅程中的明確秒數斷言。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O1、O5、§4、§5 | US1、US2 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3.3 O2、§4、§5 | US1、US2 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O3、§4、§5 | US2、US3 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O4、§4、§5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1、US2、US3 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot、Move | US1、US2、US3 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom、info.description；`data/data-model.dbml` online_room_presence | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages、Message | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、HTTP 與直接 Store、Testcontainers MySQL 8.4、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium，獨立 BrowserContext 接真 HTTP 和 MySQL | `npm --prefix connect-four/frontend run test:e2e` |

命令取自 research.md §4。D4 未找到可直接讀寫訊息的公開 Store 方法，以 B4 跨資料庫驗證，直接 Store 唯讀另檢查同局狀態。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`joinRoom`、`ready`、`members` | D1、D3 | US1、US2 | 席位持久性、準備狀態與公開在線時間 | HTTP 授權格式與畫面 |
| `OnlineRoomStore.play`、`moves`、`savedGame` | D2 | US1～US3 | 掉棋步、重複棋步、裁定保存錯誤 | UI 內容與 HTTP 資格拒絕 |
| `OnlineRoomStore.sync`、`leave`、`assessRooms` 即時或定時處理 | B3、D2、D3 | US2 | 到期、續期、離房、定時評估的交易結果 | HTTP 壓線接線、排程實際啟停與 UI |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | US1、US2 | 憑證、座位資格、重送與開局 | 瀏覽器身分保存 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D1、D2 | US1、US2 | 合法落子、拒絕、重送及結果 | 回應渲染先後 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | US1、US2、US3 | 實際原身分、同步及離房結果、重啟 | 只讀歸因；sync 本身可寫在線與裁定 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | US3 | 認證、保存順序、原文及重送 | 文字節點呈現，或定時器與 POST 的寫入歸因 |
| 模式選單、暱稱與房碼表單、準備、欄按鈕 | F1、F2 | US1 | 使用者操作、配色、勝負、同步耗時與畫面回退 | 內部保存值與交易提交位置 |
| 原頁重整、離開與等待重連畫面 | F3 | US2、US3 | 續局、勝負、實際持久性可見結果 | 另一個定時寫入者是否先介入 |
| 同房聊天室與訪客畫面 | F4 | US3 | 雙頁順序、純文字、提示與可見隔離 | 直接證明哪個交易完成逾時裁定 |

Store 公開宣告與唯讀行為依 research.md §3。測試環境能分開建同一個連線來源及啟動 HTTP 的依據見 §3～4。實體系統均為待建，最早可用見 Fixtures 及下方第一個對應案例。領域 OnlineRoom.evaluate/checkIn/play 及低階 Store 寫入可模擬部分效果，不能保留授權和交易。GET messages 僅讀訊息，members/moves/savedGame 用於首讀，不能執行裁定。各受干擾情境的候選、等價範圍及首讀見下表。

**公開候選的反向檢查**

- `contracts/openapi.yaml` 的 `info.description`、`syncRoom`、`playMove`、`leaveRoom`、`sendMessage`、`listMessages` 定義請求的資格、時點及效果。`research.md` §3～4 與 `reference/connect-four/backend/src/main/java/tw/connectfour/` 的 `service/OnlineRoomService.java.txt`、`service/OnlinePresenceScheduler.java`、`persistence/OnlineRoomStore.java.txt`、`domain/OnlineRoom.java.txt` 確認公開候選及觀測能力。`OnlineTestEnvironment` 可在沒有 HTTP context 或排程的情況提供同一個資料庫的連線。實際 HTTP context 使用 `online` profile，公開測試入口沒有獨立關閉排程的證據。
- `members`、`moves`、`savedGame` 只讀已提交資料。`GET /api/online/rooms/{roomId}/messages` 只讀有權成員的訊息。`POST /api/online/rooms/{roomId}/sync` 本身會評估期限和續期，不能當作證明先前請求已保存結果的首讀。只有單一 Store 命令、獨立真 MySQL、無 HTTP context 或第二寫入者時，才能從首次獨立讀取判定該命令是否保存。

| 情境與案例 | 實際公開入口及可替代候選 | 選擇、排除與反例 |
| --- | --- | --- |
| 尚未到期的離線原席返回，DB-04、BE-20、FE-06 | 原身分頁面、HTTP sync、`OnlineRoomService.sync`、Store `sync`；背景工作和其他原席的同步、落子、離房、發訊息可能評估，但只能本人 sync 刷新自己的時間 | DB-04 用本人相同原席 hash、有效期限及同一交易，於未啟排程環境首讀自己的新時間。移除續期仍可回正常快照，DB-04 首讀會失敗。保留 HTTP 重啟、原憑證與畫面流程。 |
| 到期的本人同步，DB-06、BE-21 | 原頁／HTTP sync、Service `sync`、Store `sync`；排程 `assessRooms` 及任何有效同期請求可先寫終局 | DB-06 先由對手同步完成並建立未終局基準，再呼叫同一原席的 Store `sync`；它保留原 hash、期限資格、交易和不續期約束。排程不代表原席返回，也無法驗證不續期；領域 `checkIn` 不足以證明保存。若先前寫入者已保存 timeout，BE-21 仍可通過；隔離 DB-06 的首次保存查詢會失敗。 |
| 一方已到期、另一方仍在自己期限但仍離線，DB-08、FE-06 | 兩人原身分各自 sync（頁面／HTTP／Service／Store），`assessRooms` 可維持等候或在另一席到期時作廢，其他受期限約束的操作可評估，不能代替返回 | DB-08 用到期本人的 Store sync 首讀仍在進行，再由可續期的對手 Store sync 首讀 timeout，固定不同發起者及各自期限。若第一次就誤判作廢，或第二次回對手獲勝卻漏保存，對應首讀會失敗。DB-05 用未返回的替代情境獨立驗定時作廢。 |
| 到期本人以正確輪次落子，DB-07、BE-22 | 棋盤、HTTP moves、Service `play`、Store `play`；背景 `assessRooms`、同步、離房與送訊能先寫同結果 | DB-07 保留合法原 hash、當前手、合法欄及真交易，先讀未終局，操作後以 `savedGame`（含棋步）及 `members` 首讀。直接 `OnlineRoom.play`、`addMove`、`createGame`、定時評估或 sync 無法同時驗證原席落子資格及保存。HTTP 仍驗 403、回應契約及跨層接線。 |
| 在線行棋者遇到另一席到期，DB-09、BE-24 | 棋盤、HTTP moves、Service `play`、Store `play`；同樣的其他寫入者可先改結果 | 分開安排真正輪到在線者，否則錯輪可提早拒絕而掩蓋期限。DB-09 先證明未裁定，再由在線者落合法手；保存若仍在進行或多一手即失敗。用已到期的落子者或單跑評估不能檢驗在線發起者的請求。 |
| 有效成員於期限內主動離房，BE-19、FE-07 | 畫面離開、HTTP leave、Service `leave`、Store `leave`；`OnlineRoom.resign`、`finish` 只改領域狀態 | 固定在 T0 與 T+5s，期間沒有其他離房或落子；定時工作在兩組前提不會製造 resignation。不另加 Store 案，沿用 HTTP 後首次唯讀來排除漏保存，另保留畫面鎖盤。 |
| 到期本人離房，DB-10、BE-23 | 畫面離開、HTTP leave、Service `leave`、Store `leave`；排程、sync、落子或聊天可能先寫 timeout | DB-10 同 hash、到期資格及期限，Store `leave` 保留交易；已終局下的普通離房、在線者離房以及 `resign` 都不等價。若拒絕後漏提交，首次唯讀仍 in_progress；移除到期席也會被 members 發現。 |
| 在線者離房時對手已到期，DB-11、BE-25 | 畫面離開、HTTP leave、Service `leave`、Store `leave`；其他期限評估入口可能先終局 | 由仍具資格者退出，先確認未裁定並隔離競爭者；先保存在線者的 timeout 勝方，已終局離房照原合約處理。若先判認輸，首次唯讀讀到對手勝，無法以到期者遭拒案例代替。 |
| 定時評估，DB-05、DB-12、FE-06 | 定時器呼叫 `rooms.assessRooms()`、公開 Store `assessRooms`；sync、落子、離房或傳訊能先寫同結果 | 可用 Store 評估以相同業務時間、資料及單房交易單獨執行。分開驗雙到期作廢以及在線對手勝；請求入口沒有定時工作身分，不能取代。若定時操作沒保存，唯讀仍 in_progress。編排層實際定時觸發有獨立缺口。 |
| 發訊者到期／對手到期但發訊者在線，BE-32、BE-34 | 房內傳送與 HTTP POST messages。公開參考未見 Service 或 Store 等價送訊函式。GET messages 只讀。其他期限入口可先裁定；另一玩家還能寫聊天 | 保留有效憑證、合法字串和兩種發起者；首讀分別核對訊息是否實際新增及棋局結果。若背景先寫 timeout，可遮掩 POST 未提交裁定。沒有證據排除背景時不以該結果宣稱由 POST 寫入，不借 sync 或 assessRooms 代替。 |
| 回應遺失／晚到與之後修復，BE-03、BE-08、BE-26、FE-02 | HTTP 重送走相同命令及收據，Store 同命令可執行；晚到畫面由 HTTP 回應及 UI 可見狀態提供，後續輪詢可能修復 | 相同請求保存值用唯讀首觀測；重送只驗其自身效果。FE-02 必須證明交付順序且在後續新快照前觀察；僅見最終畫面不計。較小邊界沒有畫面接線。 |
| 拒絕後誤寫、有效聊天誤改棋局，BE-09～BE-13、BE-17、DB-14、BE-27～BE-32 | 目標 HTTP、已有 Store 落子；唯讀 `savedGame`／`moves`／成員 GET；同步、後續落子及訊息可改結果 | 直接首讀已有保護。兩種錯誤變更只要仍發生，即使拒絕回應正確也被保存棋局、或原訊息完整清單抓到。正常時鐘及無競爭固定其他條件，不為相同行為加測重複公開層。 |
| 落子或送訊暗中延長最後在線，DB-13、BE-35；有效離房、DB-04 | Store `play`、HTTP moves、HTTP POST messages，sync 唯一可合法續期；Store leave／HTTP leave 移除有效席 | 在相異且合法時點取首次 `members`，避免 T0 寫回 T0 或之後同步遮掩。有效離房後已無可從 `members` 讀取的有效席位，保留退出效果，未聲稱已驗保留的時間欄。 |

正常 T0 建房、準備、落子及棋局終局的公開寫入皆由案例指定；獨立環境不放其他玩家或 UI 請求。唯讀首觀測能揭露回 2xx 卻沒保存的錯誤。單席爭用與同操作重送只判斷合法結果集合；不依兩個請求啟動的先後宣稱資料庫鎖順序。

## 測試資料與環境

### 環境

- **資料庫**：依 research.md §3～4 每次使用獨立 MySQL 8.4 Testcontainers `connect_four_test` 實例，Flyway 初始化。直接 Store 測試僅開資料連線，準備結構後關閉 HTTP 應用，從建立案例前提起不啟動排程或前端，不另送會寫入的請求。重啟案例才保留同一個案例的資料庫。
- **時鐘**：T0 固定 2026-12-13T00:00:00Z；`T+n` 表示從 T0 增加指定秒數，指定的相對時點精度為微秒。在沒有壓線條件的測試維持 T0；同步及期限案例依 research.md §3～4 控制。連同資料庫重新啟動時沿用同一業務時間。HTTP 環境的注入接線與排程控制能力須以實作查證。
- **識別**：原憑證分屬小明、小華、小美，DB 的 H明、H華 是各自固定、不同的 32-byte 雜湊，可取重複位元組 01、02。O1～O142 是 `00000000-0000-4000-8000-` 加 12 位十進位流水號，Q1～Q142 固定為同號十進位數字補足為 32-byte 的相異摘要。A、B、C 憑證用於 HTTP，分屬小明、小華、小美，和 Store 的 A、B 席位 UUID 各依其用途引用。R、A、B 分別是 Store 建立房、紅席、黃席所傳的固定不同 UUID，尾段 101、102、103 且其餘與操作 UUID 同格式；HTTP 的房碼、roomId、gameId 與席位 ID 來自實際回應，以 `{code}`、`{roomId}`、`{gameId}` 引用。
- **先手**：依 research.md §4 可控先手；常態指定紅席小明，另以黃席驗證選擇確由來源控制。2 秒量測用單調時間，業務時鐘與量測時間獨立。
- **雙頁**：Chromium 的獨立前景 BrowserContext，Vite 與真 HTTP 走本機、無額外網路延遲。每次新建兩個原身分及必要的第三身分，服務與資料庫隔離。開發使用 8193、5193，驗收服務使用 8194、5194，依 research.md §2、§4。HTTP 請求測試可由 `OnlineTestEnvironment` 指派獨立連接埠。對 seq 先後的測試等待明確回應和畫面訊號。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 空盤 | K7M4PX，小明紅先與小華黃席 | 同 DB-01/DB-02 的公開 Store 建房、加入、依序 ready；以 savedGame 回傳 id | US1 DB-02 之後 |
| Store 一手局 | 小明在欄 1 有紅棋，輪小華 | Store 空盤上，小明按 DB-03 參數以 play 確認第 1 手 | US1 DB-03 之後 |
| Store 小華到期、小明在線 | 一手局、小華當前行棋，小明 T+29s、小華 T0 | Store 一手局於 T+29s 呼叫 `sync(R,H明,時鐘 T+29s)`；獨立讀回仍 in_progress、棋步一手、成員如左，推時鐘至 T+30s | US2 DB-04 之後 |
| Store 小華到期、輪小明 | 兩手，T+30s 輪在線的小明 | Store 一手局於 T0 由小華 `play(R,H華,O60,Q60,原棋局 id,2,2,T0)`；T+29s 小明原席同步，獨立唯讀確認 2 手、in_progress 及兩人時間如上一組，再推至 T+30s | US2 DB-04 之後 |
| API 單席房 | 小明一席 | 以小明憑證用 POST /api/online/rooms，暱稱小明、O1；記下房碼 | US1 BE-01 之後 |
| API 雙席等候房 | 小明與小華 | API 單席房後，小華用 POST /api/online/rooms/join，暱稱小華、O2 及回應房碼 | US1 BE-02 之後 |
| API 空盤 | 兩席並已開局 | API 雙席等候房後，原身分依序 POST /api/online/rooms/{roomId}/ready，小明 O4、小華 O5，先手紅 | US1 BE-03 之後 |
| API 一手局 | 第 1 欄、第 1 列紅棋，輪小華 | API 空盤上，小明 POST /api/online/rooms/{roomId}/moves，O10、手數 1、欄 1 | US1 BE-07 之後 |
| API 第三欄滿盤 | 第 3 欄有六顆紅黃交替，輪小明 | API 空盤上，兩原身分交替 POST /api/online/rooms/{roomId}/moves，第 1～6 手皆欄 3，O101～O106 | US1 BE-07 之後 |
| API 直連四終局 | 7 手，紅勝 | API 空盤上依「棋步驗算」直連四序列交替 POST /api/online/rooms/{roomId}/moves，O101～O107 | US1 BE-14 之後 |
| API 小華到期、小明在線 | 一手局，小明 T+29s、小華 T0 | API 一手局於 T+29s 小明帶原身分 POST /api/online/rooms/{roomId}/sync；讀 `savedGame(roomId)` 與 `members(roomId)` 確認仍 in_progress、兩席時間及一手；推時鐘至 T+30s | US1 BE-07 之後 |
| API 小華到期、輪小明 | 兩手局，小明 T+29s、小華 T0 | API 一手局於 T0 小華送下手 2、欄 2、O61；T+29s 小明帶原身分 POST /api/online/rooms/{roomId}/sync，讀 `savedGame(roomId)`、`members(roomId)` 確認 in_progress、兩席時間及兩手；推至 T+30s | US1 BE-07 之後 |
| 瀏覽器同房等候 | 小明建房，小華已入房 | 小明輸入暱稱後點「建立房間」。小華用自己的暱稱及小明頁取得的房碼點「加入房間」，兩個獨立頁面 | US1 FE-01 之後 |
| 瀏覽器一手局 | 原頁面小明與小華開局，小明已下欄 1 | 瀏覽器同房等候。各自按「準備」，小明按第 1 欄 | US1 FE-01 之後 |
| API 一則訊息 | 一手盤、小華「輪到我」 | API 一手局中小華 POST /api/online/rooms/{roomId}/messages，O41、messageText 為「輪到我」 | US3 DB-14 之後 |

**棋步驗算**：欄從左到右編號 1～7，列從底部往上 1～6。序列為依序入欄的欄號，奇手小明紅、偶手小華黃。序列用 O101 起依手數遞增請求識別。
- 直連四：[1,2,1,2,1,2,1]，第 7 手連欄 1 列 1～4。橫連四：[1,7,2,7,3,7,4]，第 7 手連底列欄 1～4。
- 兩斜向：[4,3,6,5,6,3,2,4,1,3,4,4,6,5,7,7,2,6,1,5]，第 20 手黃斜連四；[4,3,6,5,6,3,2,4,1,3,4,4,6,5,7,7,2,6,1,7,2,2]，第 22 手黃反方向斜連四。
- 和局：[5,4,3,2,3,3,4,4,6,7,4,2,2,4,5,3,2,2,7,2,7,1,4,5,3,3,1,1,1,1,5,7,7,5,1,6,7,5,6,6,6,6]。
- 滿盤連四：[5,5,5,6,3,7,1,4,4,5,1,4,7,2,5,6,3,3,7,7,5,2,1,2,2,1,1,7,6,2,4,1,4,4,3,6,7,6,6,2,3,3]。至第 41 手無連四；第 42 手由小華落欄 3 並形成連四。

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

- 「相同」「等於」為欄位值相等，棋盤與棋步依列欄與手數順序逐格比對。「恰好」為項目全集，訊息依序號比對順序與值，席位按識別而不依回傳順序。「不含」為整份回應不包含受保護文字或資料。「仍」「不變」指與操作前保存的值一致。「空」依合約為空清單、全 null 棋盤或欄位 null。「拒絕」依所列 HTTP 狀態與 code，欠缺固定文案時驗可見提示及結果。「2 秒內」指同一單調時鐘的兩次觀測差小於或等於 2 秒。相對時點均以 UTC 比對。「包含」是指定項目可見。「看到」是畫面有該文字或控制項。「拒絕」若未指定固定錯誤碼，以未確認目標效果及清楚的拒絕回應判定。CSS 色值將 RGB 及十六進位正規化後比對。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證。

#### DB-01 房間席位寫入後可讀

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.createRoom`、`members`
- **意圖**：防止已建房的席位未保存。
- **前置條件**：環境段「資料庫」與「時鐘」
- **輸入**：`createRoom(R, K7M4PX, A, 小明, H明, T0)`，R、A、H明取環境段「識別」。
- **觀測通道**：`members(R)` 第一次回傳。
- **預期輸出**：恰好一席，小明、A、red、未準備、T0。
- **必須不變**：無，操作前沒有該項資料。
- **預期 Red**：回傳空清單。
- **需求依據**：FR-001、FR-015

#### DB-02 雙席各自準備才保存棋局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.joinRoom`、`ready`、`savedGame`
- **意圖**：防止尚未有雙方準備就保存棋局。
- **前置條件**：環境段「資料庫」與「識別」。以 DB-01 的值和公開操作建小明房，呼叫 `joinRoom(K7M4PX, B, 小華, H華, O1, Q1, T0)`。
- **輸入**：小明 `ready(R,H明,O2,Q2,T0,先手紅)`，再由小華 `ready(R,H華,O3,Q3,T0,先手紅)`。第一人及第二人每次完成後立即唯讀觀測。
- **觀測通道**：`members(R)`、`savedGame(R)`。
- **預期輸出**：第一步只小明 ready 且沒有棋局；第二步兩人 ready 且只回一局，先手 A，0 棋步，in_progress、無勝方。
- **必須不變**：席位與暱稱相同。
- **預期 Red**：第一步已讀到空棋局。
- **需求依據**：FR-003、FR-015、US1-3

#### DB-03 合法手與棋步一起保存

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.play`、`moves`、`savedGame`
- **意圖**：防止成功回傳卻沒有保存棋步。
- **前置條件**：Fixture「Store 空盤」。
- **輸入**：小明 `play(R,H明,O4,Q4,已讀棋局 id,1,1,T0)`。
- **觀測通道**：play 回傳後，在獨立連線首次 `moves(已讀棋局 id)`、`savedGame(R)`。
- **預期輸出**：已確認輸出含第 1 手第 1 欄第 1 列紅棋；兩個讀取都恰好是第 1 手第 1 欄。
- **必須不變**：棋局 ID、先手與 in_progress 結果相同。
- **預期 Red**：回傳有第 1 手，唯讀的棋步為空。
- **需求依據**：FR-005、FR-015

#### BE-01 建立房並取回可分享房碼

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房沒有交付可用的房碼。
- **前置條件**：環境段「資料庫」與「時鐘」。已啟動本案的 HTTP 應用。
- **輸入**：小明用 A 憑證送 `{"operationId":"00000000-0000-4000-8000-000000000001", "nickname":"小明"}`。
- **觀測通道**：建立回應。
- **預期輸出**：201，room.code 非空，room.members 恰好有小明的 red 席，`youMemberId` 是該席。
- **必須不變**：無，操作前沒有該項資料。
- **預期 Red**：201 但沒有房碼。
- **需求依據**：FR-001

#### BE-02 同時競爭同一空位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止同一空席被分配兩次。
- **前置條件**：Fixture「API 單席房」。
- **輸入**：小華（B）、小美（C）並送 `{"operationId":"00000000-0000-4000-8000-000000000002", "code":"{code}", "nickname":"小華"}`、`{"operationId":"00000000-0000-4000-8000-000000000003", "code":"{code}", "nickname":"小美"}`。兩回應後，成功者原樣重送。
- **觀測通道**：兩份首次回應均到齊後、重送之前，以 `members(roomId)` 首讀；重送後讀重送回應及再次讀取席位。
- **預期輸出**：成功者 201，失敗者 409 ROOM_FULL；重送仍 201 且原收據和原座位相同；保存恰好小明與成功者。
- **必須不變**：小明仍是原席。
- **預期 Red**：兩名訪客都收到 201。
- **需求依據**：FR-001、FR-002、FR-016、US1-1

#### BE-03 同操作重送不另開局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止準備重送會另建棋局。
- **前置條件**：Fixture「API 雙席等候房」
- **輸入**：小明先送 `{"operationId":"00000000-0000-4000-8000-000000000004"}`；小華先送一次，收到首個回應立即讀已保存棋局；再重送相同的 `{"operationId":"00000000-0000-4000-8000-000000000005"}` 。分資料固定紅先、黃先。
- **觀測通道**：每次 ready 回應、下一個命令前的 `savedGame(roomId)`。
- **預期輸出**：小明先送 200，game null；小華兩回應均 200、相同 receipt 及同一 0 手空盤，首次與重送前後，保存遊戲識別均相同；兩種資料的 firstMemberId 各等於控制指定的座位。
- **必須不變**：等待時的兩席身分不變。
- **預期 Red**：兩份回應的 game.id 不同。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 同步取得本房快照

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步回傳錯房或他人的請求身分。
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明、小華各一次 `POST /api/online/rooms/{roomId}/sync`，兩請求均在 T0。
- **觀測通道**：兩個 200 回應。
- **預期輸出**：同一 room.id、code、game 和兩席，相同空盤與先手；youMemberId 分別小明及小華。
- **必須不變**：同一 game.id 及 0 手。
- **預期 Red**：小華收到小明的 youMemberId。
- **需求依據**：FR-004、FR-015

#### BE-05 等候房離開後可補位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止離開後等候房沒有釋出可用席。
- **前置條件**：Fixture「API 雙席等候房」。小明以原憑證 `POST /api/online/rooms/{roomId}/ready`、`operationId` O62，等到確認。
- **輸入**：小華送 `{"operationId":"00000000-0000-4000-8000-000000000006"}` 離房，先讀成員；小美帶 C 送 `{"operationId":"00000000-0000-4000-8000-000000000007", "code":"{code}", "nickname":"小美"}` 填空位。
- **觀測通道**：離房與入房回應、首次 `members(roomId)`。
- **預期輸出**：離房 200 後恰好小明且 ready false；入房 201 的另一席是小美，兩人均未準備。
- **必須不變**：房間 id 與原房碼不變。
- **預期 Red**：首次仍讀到小華，或小美收到 ROOM_FULL。
- **需求依據**：FR-007、US1-7

#### BE-06 空房關閉使原房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止最後一人離開後舊房又因加入而開啟。
- **前置條件**：Fixture「API 單席房」。
- **輸入**：小明離開送 `{"operationId":"00000000-0000-4000-8000-000000000008"}`，小華隨後以同房碼送 `{"operationId":"00000000-0000-4000-8000-000000000009", "code":"{code}", "nickname":"小華"}`。
- **觀測通道**：離房與加入回應、首次 `members(roomId)`。
- **預期輸出**：離房 200 且讀不到有效席；小華收到 404 ROOM_NOT_FOUND。
- **必須不變**：無，該房唯一有效席會釋出，房碼也應失效。
- **預期 Red**：小華收到 201。
- **需求依據**：FR-002、FR-007、US1-7

#### BE-07 合法落子更新回合

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法落子確認後仍輪到同一人。
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000010", "gameId":"{gameId}", "turnNumber":1, "columnNumber":1}`。
- **觀測通道**：回應與 `savedGame(roomId)`。
- **預期輸出**：200，room.game 的底列欄 1 為紅棋，moveCount 1，下手 2 且 currentMemberId 是小華，保存恰好第 1 手欄 1。
- **必須不變**：原房及棋局識別相同。
- **預期 Red**：已回 200 但 currentMemberId 仍為小明。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-08 並送相同棋步只換一次手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一手並送增加第二顆棋。
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明並送完全相同的 `{"operationId":"00000000-0000-4000-8000-000000000011", "gameId":"{gameId}", "turnNumber":1, "columnNumber":7}`。
- **觀測通道**：兩回應；兩回應均到齊後首次 `moves(gameId)`。
- **預期輸出**：兩回應均 200、原收據中的 Move 相同；盤面只第 7 欄底列有紅棋，下手為 2 且輪小華；保存恰好第 1 手第 7 欄。
- **必須不變**：先手與兩席不變。
- **預期 Red**：保存有 2 手或回應已輪回小明。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-09 非當前玩家不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 WRONG_TURN 情境接受落子。
- **前置條件**：Fixture「API 空盤」
- **輸入**：小華送 `{"operationId":"00000000-0000-4000-8000-000000000012", "gameId":"{gameId}", "turnNumber":1, "columnNumber":1}`。
- **觀測通道**：回應及首次 `savedGame(roomId)`。
- **預期輸出**：409 WRONG_TURN；不確認棋步。
- **必須不變**：既有棋步、手數、結果不變。
- **預期 Red**：收到拒絕但首讀仍讀到新增棋步。
- **需求依據**：FR-005、US1-5

#### BE-10 舊手數拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 STALE_TURN 情境接受落子。
- **前置條件**：Fixture「API 一手局」
- **輸入**：小華送 `{"operationId":"00000000-0000-4000-8000-000000000013", "gameId":"{gameId}", "turnNumber":1, "columnNumber":1}`。
- **觀測通道**：回應及首次 `savedGame(roomId)`。
- **預期輸出**：409 STALE_TURN；不確認棋步。
- **必須不變**：既有棋步、手數、結果不變。
- **預期 Red**：收到拒絕但首讀仍讀到新增棋步。
- **需求依據**：FR-005、US1-5

#### BE-11 欄位越界拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 INVALID_COLUMN 情境接受落子。
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000014", "gameId":"{gameId}", "turnNumber":1, "columnNumber":0}`；新局再用 8 取代欄 0。
- **觀測通道**：回應及首次 `savedGame(roomId)`。
- **預期輸出**：400 INVALID_COLUMN；不確認棋步。
- **必須不變**：既有棋步、手數、結果不變。
- **預期 Red**：收到拒絕但首讀仍讀到新增棋步。
- **需求依據**：FR-005、US1-5

#### BE-12 第七顆棋不得落入滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 COLUMN_FULL 情境接受落子。
- **前置條件**：Fixture「API 第三欄滿盤」。
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000015", "gameId":"{gameId}", "turnNumber":7, "columnNumber":3}`。
- **觀測通道**：回應及首次 `savedGame(roomId)`。
- **預期輸出**：409 COLUMN_FULL；不確認棋步。
- **必須不變**：既有棋步、手數、結果不變。
- **預期 Red**：收到拒絕但首讀仍讀到新增棋步。
- **需求依據**：FR-005、US1-5

#### BE-13 未開局不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 GAME_UNAVAILABLE 情境接受落子。
- **前置條件**：Fixture「API 雙席等候房」
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000016", "gameId":"00000000-0000-4000-8000-000000000098", "turnNumber":1, "columnNumber":1}`。
- **觀測通道**：回應及首次 `savedGame(roomId)`。
- **預期輸出**：409 GAME_UNAVAILABLE；不確認棋步。
- **必須不變**：操作前未開局，首次 `savedGame(roomId)` 仍無棋局。
- **預期 Red**：收到 200 且保存新增棋步。
- **需求依據**：FR-005、US1-5

#### BE-14 各連四方向都裁定勝方

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止斜線、橫線或直線四顆相連未裁定勝方。
- **前置條件**：Fixture「API 空盤」。每筆資料先以「棋步驗算」的指定序列確認至倒數一手。
- **輸入**：由序列對應輪次的原玩家送最後一手，欄及手數見「棋步驗算」，各用新 operationId。
- **觀測通道**：落子回應及首次 `savedGame(roomId)`。
- **預期輸出**：200，result connect_four，winnerMemberId 等於最後落子的原玩家，狀態 finished，下一手與玩家為 null；同一結果已保存。
- **必須不變**：已確認的較早棋步原樣保留。
- **預期 Red**：四顆連線出現後仍 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-15 滿盤無連四判和局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止無連四的滿盤未裁定和局。
- **前置條件**：Fixture「API 空盤」，依「棋步驗算」的和局序列先確認 41 手。
- **輸入**：小華送和局序列的第 42 手。
- **觀測通道**：落子回應及首次 `savedGame(roomId)`。
- **預期輸出**：200，moveCount 42，result draw，winnerMemberId null，finished，下一手與玩家為 null，保存結果 draw。
- **必須不變**：前 41 手不變。
- **預期 Red**：最後一格已填，結果仍 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-16 滿盤連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止末格連四被判和局。
- **前置條件**：Fixture「API 空盤」，依「棋步驗算」的滿盤連四序列先確認 41 手。
- **輸入**：小華送滿盤連四序列的第 42 手。
- **觀測通道**：落子回應及首次 `savedGame(roomId)`。
- **預期輸出**：200，moveCount 42，finished，connect_four，小華勝，已保存。
- **必須不變**：前 41 手不變。
- **預期 Red**：第 42 手連四卻得到 draw。
- **需求依據**：FR-006、US1-6

#### BE-17 終局拒絕重開棋步

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後的請求更新已確認結果。
- **前置條件**：Fixture「API 直連四終局」。
- **輸入**：小華送 `{"operationId":"00000000-0000-4000-8000-000000000022", "gameId":"{gameId}", "turnNumber":8, "columnNumber":3}`。
- **觀測通道**：回應與首次 `savedGame(roomId)`。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：7 手棋步、connect_four 和小明勝方不變。
- **預期 Red**：收到 200，保存 8 手。
- **需求依據**：FR-005、FR-016、US1-5

#### FE-01 朋友建房至七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／建房、加入、準備及欄按鈕
- **意圖**：防止朋友透過邀請開局後無法共享終局。
- **前置條件**：環境段「雙頁」；先手固定小明。
- **輸入**：
  1. 小明在「線上雙人」輸入「暱稱」小明並按「建立房間」。
  2. 小華在另一頁以小華及第一步房碼按「加入房間」。
  3. 兩人依序按「準備」。
  4. 由小明開始，以欄 1、2、1、2、1、2、1 交替落子，每手獲確認後再進行下一手。
- **觀測通道**：兩個前景頁面的房碼、座位、棋盤、回合與結果；移動確認與對手畫面使用同一時間基準。
- **預期輸出**：
  1. 小明看到房碼、「等待朋友加入」與自己一席。
  2. 兩頁看到同一房與兩個不同席位。
  3. 兩頁看到同局空盤；小明顯示「輪到你了」，小華顯示「等待對手落子」。
  4. 前六手從確認成功起算對手均在 2 秒內看到同盤及換手，非當前玩家的欄停用；第七手兩頁看到「小明獲勝」，直線 4 顆、7 手且欄停用。
- **必須不變**：直到終局仍在原房、原座位。
- **預期 Red**：兩頁第七手勝方不同。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊回應不回退棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／前景同步畫面
- **意圖**：防止較低 revision 的同房回應回退已確認狀態。
- **前置條件**：Fixture「瀏覽器一手局」。先控制一份已送出的第 1 手快照回應保持未交付；無其他舊回應。
- **輸入**：小華再落欄 2，先讓小明頁收到第 2 手快照並確認畫面，再交付原已捕獲的第 1 手快照。
- **觀測通道**：兩份同房回應的 revision 確認交付順序，以及小明頁面交付舊回應後、下一個更新可介入前的首次渲染。
- **預期輸出**：第 1 手快照晚到後仍有 2 顆棋、手數 2、小明「輪到你了」。
- **必須不變**：原房與紅黃席位不變。
- **預期 Red**：畫面回到手數 1 或顯示「等待對手落子」。
- **需求依據**：FR-004、US1-4

#### FE-03 房滿或失效顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／入房表單
- **意圖**：防止拒絕加入時沒有解釋。
- **前置條件**：Fixture「瀏覽器同房等候」。另開獨立頁面，以暱稱「小勝」建房；小勝點「離開房間」，記得該房房碼。
- **輸入**：小美在獨立頁面輸入小美，分別對兩個已記錄房碼按「加入房間」。
- **觀測通道**：小美頁面表單的文字。
- **預期輸出**：滿房顯示「房間已滿」；已關閉房顯示「找不到房間，或房碼已失效」。
- **必須不變**：小美仍在入房表單。
- **預期 Red**：兩種拒絕都沒有提示。
- **需求依據**：FR-002、US1-2

#### FE-04 既有模式可由選單進入

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與既有棋盤
- **意圖**：防止線上入口阻斷既有模式。
- **前置條件**：環境段「雙頁」
- **輸入**：分別選「同機雙人」及「人機對戰」，第一手按欄 1；每次從模式選單開始。
- **觀測通道**：兩次畫面的棋盤、可用欄及席位文字。
- **預期輸出**：同機紅黃輪替並放第 1 顆棋；人機有玩家及電腦席並完成電腦回合。
- **必須不變**：無，操作前沒有該項資料。
- **預期 Red**：任一選項開啟後無法落子。
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤採指定外觀

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上對局畫面
- **意圖**：防止線上棋盤沿用錯誤的配色與字體。
- **前置條件**：Fixture「瀏覽器一手局」
- **輸入**：小華按欄 2。
- **觀測通道**：兩頁的可見棋色、實際背景與字體。
- **預期輸出**：背景 #0B1630，棋盤可見紅色 #F76472 與黃色 #FFD15C，字體使用 UI §2 的 system sans-serif 字型串。
- **必須不變**：棋盤仍能用欄按鈕操作。
- **預期 Red**：頁面採明色主背景，或棋子沒有紅黃可辨識。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-06 驗證。

#### DB-04 原席續期保存期限

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`members`
- **意圖**：防止未滿 30 秒的合法同步沒有保存新的在線時間。
- **前置條件**：Fixture「Store 一手局」
- **輸入**：`sync(R,H明,時鐘 T+26s)`；完成並唯讀後，`sync(R,H華,時鐘 T+29.999999s)`，再唯讀。
- **觀測通道**：目標回傳後，同一房首次獨立唯讀 `savedGame(R)` 與 `members(R)`。
- **預期輸出**：先讀小明的 lastSeenAt 為 T+26s；第二步回 playing，小華為 T+29.999999s，小明仍 T+26s。
- **必須不變**：棋局 ID、先手、已確認棋步與席位身分相同。
- **預期 Red**：小華同步後 lastSeenAt 仍為 T0。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-05 單獨定時評估保存雙方逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`
- **意圖**：防止兩席到期後定時工作沒有保存作廢。
- **前置條件**：Fixture「Store 一手局」。時鐘 T+10s 讓小明呼叫 `sync(R,H明,時鐘 T+10s)`；小華最後在線仍 T0。小明這次同步完成後將時鐘推至 T+40s，不安排其他請求。
- **輸入**：`assessRooms(時鐘 T+40s)` 一次。
- **觀測通道**：目標回傳後，同一房首次獨立唯讀 `savedGame(R)` 與 `members(R)`。
- **預期輸出**：SavedGame result void、winner null。
- **必須不變**：棋步仍只第 1 手欄 1，小華 lastSeenAt T0、小明 T+10s。
- **預期 Red**：首次唯讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 到期本人同步須保存對手逾時勝

- **類型**：TDD Slice
- **介面／seam**：D3、D2／`OnlineRoomStore.sync`、`savedGame`
- **意圖**：防止到期同步回傳終局但未保存。
- **前置條件**：Fixture「Store 小華到期、小明在線」
- **輸入**：`sync(R,H華,時鐘 T+30s)`。
- **觀測通道**：回傳或拒絕後的首個獨立唯讀 `savedGame(R)`、`members(R)`；沒有其他命令。
- **預期輸出**：首次唯讀為 timeout、勝方 A；同步未更新小華的時間。
- **必須不變**：原棋局、原席、小華最後在線 T0 與已確認棋步不變。
- **預期 Red**：同步回應已顯示 timeout，獨立查詢仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 到期落子拒絕後仍須保存逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`
- **意圖**：防止到期落子被拒時一起回滾應有裁定。
- **前置條件**：Fixture「Store 小華到期、小明在線」；第 2 手輪到小華。
- **輸入**：`play(R,H華,O51,Q51,原棋局 id,2,2,T+30s)`。
- **觀測通道**：回傳或拒絕後的首個獨立唯讀 `savedGame(R)`、`members(R)`；沒有其他命令。
- **預期輸出**：沒有確認第 2 手；首次已保存 timeout、勝方 A。
- **必須不變**：原棋局、原席、小華最後在線 T0 與已確認棋步不變。
- **預期 Red**：未確認棋步，棋局卻仍為 in_progress。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DB-08 對手仍在期限內就等待他返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止一方到期、另一方只是暫離時提早結案。
- **前置條件**：Fixture「Store 一手局」。T+10s 由小明以原 hash 同步，首讀確認小明 T+10s、小華 T0、1 手、in_progress；推時鐘到 T+30s。
- **輸入**：小華 `sync(R,H華,時鐘 T+30s)`。先完成首讀，再由小明 `sync(R,H明,時鐘 T+39s)`；兩次之間無別的命令。
- **觀測通道**：各步回傳及首個獨立唯讀 `savedGame(R)`、`members(R)`。
- **預期輸出**：第一步呼叫回 paused，棋局尚無勝方且仍 in_progress；第二步保存 timeout、勝方 A。
- **必須不變**：始終保留兩人座位及原棋步；小華最後在線始終 T0。
- **預期 Red**：第一步已讀到 timeout 或 void，或者第二步回傳勝方但仍讀到 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 在線輪到者落子須先保存對手逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`
- **意圖**：防止仍在線的合法落子越過已生效的對手期限。
- **前置條件**：Fixture「Store 小華到期、輪小明」。
- **輸入**：`play(R,H明,O52,Q52,原棋局 id,3,3,T+30s)`。
- **觀測通道**：回傳或拒絕後的首個獨立唯讀 `savedGame(R)`、`members(R)`；沒有其他命令。
- **預期輸出**：沒有確認第 3 手；首次唯讀已保存 timeout、勝方 A。
- **必須不變**：原棋局、原席、小華最後在線 T0 與已確認棋步不變。小明最後在線仍 T+29s。
- **預期 Red**：第 3 手被保存，或拒絕後仍讀到 in_progress。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DB-10 到期者離房不可覆蓋裁定或移除席位

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止到期離房代替應有的逾時處理。
- **前置條件**：Fixture「Store 小華到期、小明在線」
- **輸入**：`leave(R,H華,O53,Q53,時鐘 T+30s)`。
- **觀測通道**：回傳或拒絕後的首個獨立唯讀 `savedGame(R)`、`members(R)`；沒有其他命令。
- **預期輸出**：首次唯讀已保存 timeout、勝方 A。
- **必須不變**：原棋局、原席、小華最後在線 T0 與已確認棋步不變。
- **預期 Red**：保存 resignation、終局仍未保存，或小華原席被移除。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-11 在線者離房須保留應有的對手逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止先處理在線者離房而把勝方改成對手。
- **前置條件**：Fixture「Store 小華到期、小明在線」
- **輸入**：`leave(R,H明,O54,Q54,時鐘 T+30s)`。
- **觀測通道**：回傳或拒絕後的首個獨立唯讀 `savedGame(R)`、`members(R)`；沒有其他命令。
- **預期輸出**：首次唯讀 timeout、勝方 A。
- **必須不變**：小華仍為原席及 T0，保留已確認棋步。
- **預期 Red**：首次唯讀為 resignation、勝方 B。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-12 定時評估獨立保存在線對手獲勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`
- **意圖**：防止定時管理只處理雙到期而漏掉在線對手的勝局。
- **前置條件**：Fixture「Store 小華到期、小明在線」
- **輸入**：`assessRooms(時鐘 T+30s)` 一次。
- **觀測通道**：回傳或拒絕後的首個獨立唯讀 `savedGame(R)`、`members(R)`；沒有其他命令。
- **預期輸出**：首次唯讀 timeout、勝方 A。
- **必須不變**：原棋局、原席、小華最後在線 T0 與已確認棋步不變。小明時間仍 T+29s。
- **預期 Red**：沒有任何 HTTP 活動且仍讀到 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 合法落子不能重設最後在線時間

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`members`
- **意圖**：防止成功落子暗中延長原玩家的期限。
- **前置條件**：Fixture「Store 一手局」，輪小華，兩席最終在線均為 T0。
- **輸入**：`play(R,H華,O55,Q55,原棋局 id,2,2,T+1s)`。
- **觀測通道**：回傳或拒絕後的首個獨立唯讀 `savedGame(R)`、`members(R)`；沒有其他命令。
- **預期輸出**：已確認第 2 手、第 2 欄。
- **必須不變**：小華與小明的最後在線均仍為 T0。
- **預期 Red**：第 2 手正常保存，但小華最後在線變成 T+1s。
- **需求依據**：FR-005、FR-010

#### BE-18 兩頁暫離門檻與正確輪次落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B3、B2／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 5 秒暫離未鎖住棋盤。
- **前置條件**：Fixture「API 空盤」。空盤由小明當前行棋；只安排小明同步。
- **輸入**：從同一新局各以 T+4.999999s、T+5s、T+5.000001s 執行小明 `POST /api/online/rooms/{roomId}/sync`；達 5 秒的兩局由小明送 `{"operationId":"00000000-0000-4000-8000-000000000031", "gameId":"{gameId}", "turnNumber":1, "columnNumber":1}`。
- **觀測通道**：首次同步回應、落子回應及 `savedGame(roomId)`。5 秒前的分支無落子請求。
- **預期輸出**：界線前為 playing；等於及超過為 paused，落子回 409 GAME_PAUSED。
- **必須不變**：原局仍是空棋盤、0 手且結果 in_progress。
- **預期 Red**：到 5 秒仍 playing 或合法輪次落子獲確認。
- **需求依據**：FR-009、US2-2

#### BE-19 主動離房立即保存認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止合法離開只移除席位而未保存認輸。
- **前置條件**：Fixture「API 一手局」。同一資料分兩局，時鐘取 T0 對局中及 T+5s 暫停中，兩人仍未過期。
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000032"}` 離房，首次唯讀後由小明重送同 body，再唯讀。
- **觀測通道**：兩個 HTTP 回應及 `savedGame(roomId)` 兩次唯讀。
- **預期輸出**：離房 200；第一次即保存 resignation 且小華勝；重送為原收據、room null，裁定相同。
- **必須不變**：1 手原棋步及棋局 ID 不變。
- **預期 Red**：離房回 200，首次唯讀仍 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-20 原身分跨服務重啟續局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟後把原玩家配到另一個席位。
- **前置條件**：Fixture「API 一手局」；原服務與新服務連相同的隔離資料庫。記錄小華原會員識別與小明首手後的房、局及回合。
- **輸入**：停止原服務。T+4s 啟新服務後由小華帶原憑證 `POST /api/online/rooms/{roomId}/sync`，小美另外以原房碼送 `{"operationId":"00000000-0000-4000-8000-000000000033", "code":"{code}", "nickname":"小美"}`。
- **觀測通道**：重啟前的落子回應、新服務首次同步及加入回應。
- **預期輸出**：同步 200 仍是原房、原座位小華、同局，1 手、原紅棋落點及原小華輪次；小美遭拒，無法取代小華。
- **必須不變**：最後確認棋盤、回合與結果同原服務。
- **預期 Red**：小華被分配新席位，或小美取得原席。
- **需求依據**：FR-011、FR-015、US2-3

#### BE-21 到期同步保留原期限並回傳裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止剛到期的同步當成重連。
- **前置條件**：Fixture「API 小華到期、小明在線」。從目標操作前到首次唯讀不送出其他請求。
- **輸入**：小華以原憑證 `POST /api/online/rooms/{roomId}/sync`；第一次唯讀後，在另一個相同初始案例以 T+30.000001s 執行同一操作。
- **觀測通道**：同步回應及首次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：兩次均 200、canAct false、finished、timeout、小明勝；第一次同步後可讀已保存終局，小華 lastSeenAt T0。
- **必須不變**：已確認 1 手與原席身分相同。
- **預期 Red**：同步可操作、覆寫時間，或回應後仍未保存 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-22 到期落子不延長期限

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期者以合法落子請求刷新自己的期限。
- **前置條件**：Fixture「API 小華到期、小明在線」。從目標操作前到首次唯讀不送出其他請求。
- **輸入**：輪到小華；小華用原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000034", "gameId":"{gameId}", "turnNumber":2, "columnNumber":2}`。
- **觀測通道**：落子 HTTP 回應及首次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：403 RECONNECT_EXPIRED；首次唯讀已有 timeout、小明勝。
- **必須不變**：1 手、原席、小華 lastSeenAt T0。
- **預期 Red**：收到 403 但未保存裁定，或小華 lastSeenAt 改為 T+30s。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-23 到期離房不得替代逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止到期者離房把逾時改為認輸。
- **前置條件**：Fixture「API 小華到期、小明在線」。從目標操作前到首次唯讀不送出其他請求。
- **輸入**：小華用原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000035"}` 離房。
- **觀測通道**：離房 HTTP 回應及首次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：403 RECONNECT_EXPIRED；唯讀已有 timeout、小明勝。
- **必須不變**：小華仍有原席，lastSeenAt 為 T0；棋步 1 手。
- **預期 Red**：讀到 resignation，或小華席被移除。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-24 在線行棋者仍受對手到期時的鎖盤裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止在線的當前玩家在對手到期後仍可確認一手。
- **前置條件**：Fixture「API 小華到期、輪小明」。
- **輸入**：小明以原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000056","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`。
- **觀測通道**：目標 HTTP 回應及首次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：409 GAME_FINISHED 且不確認第 3 手；首讀保存 timeout、小明勝。
- **必須不變**：同一棋局前 2 手不變，兩人最後在線 T+29s、T0 不變。
- **預期 Red**：仍可確認第 3 手，或排除其他寫入後拒絕卻未保存裁定。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-25 在線者離開不能把對手逾時改成認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止另一席期限屆滿後離房反而把勝局判給逾時者。
- **前置條件**：Fixture「API 小華到期、小明在線」。
- **輸入**：小明以原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000057"}`。
- **觀測通道**：目標 HTTP 回應後首次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：200；小明已離開且首讀 timeout、小明勝。
- **必須不變**：已確認 1 手與小華原席、T0 不變。
- **預期 Red**：首次保存為 resignation、小華勝。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### FE-06 隔離一位玩家後續局或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／雙頁暫停、重整與裁定
- **意圖**：防止原頁面在重連期限邊界看到錯誤的續局能力。
- **前置條件**：Fixture「瀏覽器一手局」。小明一手後輪小華，兩個獨立局分別走返回、逾時；控制時鐘及頁面連線。
- **輸入**：
  1. 隔離小明的連線；到他最後確認在線後第 5 秒，保持小華在線，讓小華觀看並嘗試第 2 欄。
  2. 返回局在小明最後確認在線後第 29 秒恢復網路，重整小明原頁。
  3. 逾時局維持小明離線至第 30 秒，保持小華在線；小華看到結果後讓小明重連。
- **觀測通道**：兩頁同房資訊、可操作欄、棋盤、手數、結果與原頁面座位。
- **預期輸出**：
  1. 小華看到「等待重連」，欄停用，仍 1 手。
  2. 小明回原房及原座、同樣 1 手及紅棋，原小華回合恢復。
  3. 小華看到自己贏與對手重連逾時，棋盤鎖定；小明晚回只讀同一裁定。
- **必須不變**：兩個分支均保留第 1 手、第 1 欄紅棋。
- **預期 Red**：原頁在第 29 秒不能使用原位，或逾時局的小明晚回令行棋重開。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-07 對手看到認輸並鎖盤

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離開確認、結果
- **意圖**：防止主動離開後對手的畫面仍可落子。
- **前置條件**：Fixture「瀏覽器一手局」
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁面結果及欄按鈕。
- **預期輸出**：顯示「小華獲勝。小明已認輸」，停用各欄。
- **必須不變**：小華原棋盤仍有第 1 欄紅棋與 1 手。
- **預期 Red**：小華頁面仍可按第 2 欄落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-08 驗證。

#### DB-14 公開唯讀可核對聊天前後棋局

- **類型**：TDD Slice
- **介面／seam**：D4、D2／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`
- **意圖**：防止訊息交易混入棋步變更。
- **前置條件**：Fixture「API 一手局」
- **輸入**：先讀 `savedGame(roomId)`，小華用原憑證 `POST /api/online/rooms/{roomId}/messages` `{"operationId":"00000000-0000-4000-8000-000000000041", "messageText":"輪到我"}`。
- **觀測通道**：首次唯讀 `savedGame(roomId)`，兩位原成員各自 `GET /api/online/rooms/{roomId}/messages`。
- **預期輸出**：兩個清單各恰好一筆，小華及「輪到我」，兩邊看到同一原序號。
- **必須不變**：SavedGame 棋局識別、先手、棋步與結果不變。
- **預期 Red**：聊天成功卻多保存一手棋。
- **需求依據**：FR-012、FR-015

#### BE-26 重送同一訊息不重複入列

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一訊息操作在回應遺失後重送新增兩次。
- **前置條件**：Fixture「API 一則訊息」。
- **輸入**：小明送 `{"operationId":"00000000-0000-4000-8000-000000000042", "messageText":"第二則"}`，丟棄第一次的回應後以同身分重送原 body；第一回應仍由測試觀測。
- **觀測通道**：兩回應與兩名成員的 GET。
- **預期輸出**：兩次均 200，收據的 message 及 sequenceNumber 相同；兩份 GET 清單依序恰好「輪到我」、「第二則」。
- **必須不變**：既有第一則的序號、暱稱、內容不變。
- **預期 Red**：讀到兩則「第二則」。
- **需求依據**：FR-012、FR-016、US3-1

#### BE-27 房外不能讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外成員讀取已保存訊息。
- **前置條件**：Fixture「API 一則訊息」。
- **輸入**：小美用自身憑證呼叫 `GET /api/online/rooms/{roomId}/messages`。
- **觀測通道**：目標 HTTP 回應，接著以原成員 `GET /api/online/rooms/{roomId}/messages` 取證。
- **預期輸出**：403 ROOM_FORBIDDEN，錯誤提示可理解，回應不含已存在訊息。
- **必須不變**：原成員的整份清單仍恰好一則「輪到我」，序號與發訊者不變。
- **預期 Red**：收到 200 且含「輪到我」。
- **需求依據**：FR-013、US3-2、SC-005

#### BE-28 房外不能寫入訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外成員插入一則訊息。
- **前置條件**：Fixture「API 一則訊息」。
- **輸入**：小美用自身憑證呼叫 `POST /api/online/rooms/{roomId}/messages` `{"operationId":"00000000-0000-4000-8000-000000000044", "messageText":"您好"}`。
- **觀測通道**：目標 HTTP 回應，接著以原成員 `GET /api/online/rooms/{roomId}/messages` 取證。
- **預期輸出**：403 ROOM_FORBIDDEN，錯誤提示可理解，回應不含已存在訊息。
- **必須不變**：原成員的整份清單仍恰好一則「輪到我」，序號與發訊者不變。
- **預期 Red**：即使收到 403，原成員仍讀到額外的「您好」。
- **需求依據**：FR-013、US3-2

#### BE-29 空白訊息不寫入

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白訊息通過驗證並保存。
- **前置條件**：Fixture「API 一則訊息」。
- **輸入**：小華用自身憑證呼叫 `POST /api/online/rooms/{roomId}/messages` `{"operationId":"00000000-0000-4000-8000-000000000045", "messageText":"  "}`。
- **觀測通道**：目標 HTTP 回應，接著以原成員 `GET /api/online/rooms/{roomId}/messages` 取證。
- **預期輸出**：400 MESSAGE_BLANK，錯誤提示可理解，回應不含已存在訊息。
- **必須不變**：原成員的整份清單仍恰好一則「輪到我」，序號與發訊者不變。
- **預期 Red**：收到 400 後原成員仍讀到額外一則純空白訊息。
- **需求依據**：FR-013、US3-2

#### BE-30 第 101 字不寫入

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止 101 碼位的訊息寫入。
- **前置條件**：Fixture「API 一則訊息」。
- **輸入**：小華用自身憑證呼叫 `POST /api/online/rooms/{roomId}/messages` `{"operationId":"00000000-0000-4000-8000-000000000046", "messageText":"好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好"}`。
- **觀測通道**：目標 HTTP 回應，接著以原成員 `GET /api/online/rooms/{roomId}/messages` 取證。
- **預期輸出**：400 MESSAGE_TOO_LONG，錯誤提示可理解，回應不含已存在訊息。
- **必須不變**：原成員的整份清單仍恰好一則「輪到我」，序號與發訊者不變。
- **預期 Red**：收到 400 後原成員仍讀到額外一則 101 字的訊息。
- **需求依據**：FR-013、US3-2

#### BE-31 在 Unicode 碼位上限內保留原文

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止系統用 UTF-16 單元把 100 個 Unicode 碼位誤當超長。
- **前置條件**：Fixture「API 一手局」
- **輸入**：小華在兩份新局分別送 99、100 個「😀」，`messageText` 為 99 或 100 個完整的「😀」；兩份請求各使用 O47。
- **觀測通道**：送出回應與小明的 GET。
- **預期輸出**：兩次均 200；各局讀到一則、小華、原樣 99 或 100 個 Unicode 碼位。
- **必須不變**：對局棋步與回合不變，以送出快照讀取。
- **預期 Red**：100 個「😀」收到 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013

#### BE-32 到期傳訊不得掩蓋應有逾時

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止傳訊拒絕時回滾應已完成的逾時裁定。
- **前置條件**：Fixture「API 小華到期、小明在線」。從目標操作前到首次唯讀不送出其他請求。
- **輸入**：到期小華用原憑證 `POST /api/online/rooms/{roomId}/messages` `{"operationId":"00000000-0000-4000-8000-000000000048", "messageText":"到期"}`。
- **觀測通道**：HTTP 回應；在任何同步之前由 `savedGame(roomId)`、`members(roomId)` 與小明 GET 首讀。
- **預期輸出**：403 RECONNECT_EXPIRED，首次唯讀 timeout、小明勝，小明的 GET 清單仍空，沒有「到期」。
- **必須不變**：已確認棋步與小華 lastSeenAt T0。
- **預期 Red**：403 正確但 SavedGame 仍 in_progress。
- **需求依據**：FR-010、FR-016

#### BE-33 同庫重啟後復原訊息與既有棋局

- **類型**：TDD Slice
- **介面／seam**：B4、B3／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟後房間僅恢復棋盤而遺失原訊息。
- **前置條件**：Fixture「API 一則訊息」。T0 由小明以 O49 送「收到」並確認。兩名玩家均未到期。
- **輸入**：停止 HTTP 服務並在 T+4s 以同一資料庫重啟。由小華以原席 `GET /api/online/rooms/{roomId}/messages`，再 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：重啟前由兩次成功的送出回應確認訊息及原盤面。重啟後先 GET，才用原憑證 sync，唯讀訊息不會被 sync 修復。
- **預期輸出**：兩則按原 sequenceNumber、原暱稱及原內容讀回；同一房、原席、原手數及棋子位置。
- **必須不變**：重啟前後已確認的棋局 id、回合及結果相同。
- **預期 Red**：房及一手盤面恢復，GET 只回空清單。
- **需求依據**：FR-011、FR-012、FR-015、SC-004

#### BE-34 在線原席送訊須保留對手逾時勝負

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法聊天跳過已生效的對手逾時裁定。
- **前置條件**：Fixture「API 小華到期、小明在線」；本房尚無訊息。
- **輸入**：小明帶原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000058","messageText":"仍在房內"}`。
- **觀測通道**：回應後首次 `savedGame(roomId)`、`members(roomId)` 及小明 GET 訊息。
- **預期輸出**：訊息 200 且只新增小明「仍在房內」；首讀已保存 timeout、小明勝。
- **必須不變**：已確認棋步與兩席上次在線時間不變。
- **預期 Red**：聊天與 GET 正常但首次查詢仍為 in_progress。
- **需求依據**：FR-010、FR-012、FR-016

#### BE-35 合法送訊不得更新最後在線時間

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members`
- **意圖**：防止有效聊天暗中延長重連期限。
- **前置條件**：Fixture「API 一手局」，兩席最後在線 T0。
- **輸入**：T+1s 以小華原憑證送 `{"operationId":"00000000-0000-4000-8000-000000000059","messageText":"還在"}`。
- **觀測通道**：送出回應之後的首次 `members(roomId)` 及小明 GET。
- **預期輸出**：200；GET 恰好有小華「還在」一則。
- **必須不變**：兩席最後在線仍為 T0。
- **預期 Red**：訊息保存成功但小華最後在線改為 T+1s。
- **需求依據**：FR-010、FR-012

#### FE-08 兩名房內玩家重整後仍讀到原訊息

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天及原頁重整
- **意圖**：防止訊息跨頁與重整後的順序不一致。
- **前置條件**：Fixture「瀏覽器一手局」；小美為第三個獨立身分。
- **輸入**：
  1. 小華在聊天室輸入「輪到我」並傳送。
  2. 小明輸入「<b>將軍</b>」並傳送。
  3. 小華原頁重整；小美使用已知房碼嘗試進房及讀取聊天室。
- **觀測通道**：三頁的聊天室列表、作者、盤面與操作；以小美身分讀房內訊息的公開 GET 回應。
- **預期輸出**：
  1. 兩頁看到小華「輪到我」。
  2. 兩頁清單依序為小華「輪到我」、小明「<b>將軍</b>」，第二項保持字面，沒有將將軍轉為粗體元素。
  3. 小華回原席、相同順序及內容，小美畫面看到 0 則該房訊息；同身分 GET 拒絕且無訊息。
- **必須不變**：兩名房內玩家的一手棋盤與小華回合不變。
- **預期 Red**：小華重整後兩則反序，或小美能看見任何房內訊息。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-3

#### FE-09 不合規訊息呈現對應提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止同一個提示無法解釋不同的無效訊息。
- **前置條件**：Fixture「瀏覽器一手局」。小華在聊天欄輸入「輪到我」並傳送，等兩頁各出現同一則。
- **輸入**：小華分別輸入兩個空格及 101 個「好」，觸發送出或欄位驗證。
- **觀測通道**：輸入區提示及兩頁訊息列表。
- **預期輸出**：純空白顯示「請輸入訊息」；過長顯示「訊息最多 100 字」。
- **必須不變**：兩頁整份清單仍恰好原訊息「輪到我」。
- **預期 Red**：輸入 101 個「好」沒有訊息過長提示。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 符合本機前景連線環境時對手 2 秒內看到已確認落子與新回合 | Acceptance Journey | FE-01 | 每次合法非終局落子各有單次數值門檻，規格未定義統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-06、FE-03 |
| FR-003 | US1 | DB-02、BE-03、FE-01 |
| FR-004 | US1 | BE-04、BE-07、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-03、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13、BE-17、DB-07、DB-09、DB-13、BE-22、BE-24 |
| FR-006 | US1 | BE-14、BE-15、BE-16、FE-01 |
| FR-007 | US1 | BE-05、BE-06 |
| FR-008 | US2 | DB-10、DB-11、BE-19、BE-23、BE-25、FE-07 |
| FR-009 | US2 | BE-18、FE-06 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、BE-21、BE-22、BE-23、BE-24、BE-25、FE-06、BE-32、BE-34、BE-35 |
| FR-011 | US2、US3 | DB-04、BE-20、FE-06、BE-33 |
| FR-012 | US3 | DB-14、BE-26、BE-31、BE-33、BE-34、BE-35、FE-08 |
| FR-013 | US3 | BE-27、BE-28、BE-29、BE-30、BE-31、FE-08、FE-09 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-04、DB-04、DB-05、DB-06、DB-08、DB-12、BE-20、BE-21、FE-06、DB-14、BE-33、FE-08 |
| FR-016 | US1、US2、US3 | BE-02、BE-03、BE-08、BE-17、DB-07、DB-09、DB-10、DB-11、BE-19、BE-22、BE-23、BE-24、BE-25、BE-26、BE-32、BE-34 |
| FR-017 | US1 | FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-08 |
| SC-004 | US3 | BE-33、FE-08 |
| SC-005 | US3 | BE-27、FE-08 |

- FR-005、FR-016、SC-003 的完整錯誤分支與同操作競合由後端驗證，畫面只使用合約允許的控制與顯示。FR-014 的純文字渲染、FR-017、FR-018 的模式與外觀、NFR-001、SC-001、SC-002 的雙頁及時間屬前端，後端無法觀察。FR-007 的交易回讀與空房失效由後端驗證，畫面由同一入房提示覆蓋失效結果。

## 風險與未涵蓋

- 規劃核對依八條格式規範完成。接口編號、名稱、端點類型逐項與 `plan.md` 相符。依賴順序由具名 Fixture 的第一個已驗證入口決定。公開候選依角色、前提、時序、交易、首次讀取，以及保留的整合範圍比對。已驗算六組重力序列的首次終局及兩種聊天長度。每個故事各有一條 Journey，每個 Acceptance Scenario 至少有一條斷言。精準時點以 `spec.md` FR-009／FR-010 及 `contracts/openapi.yaml` 的門檻與回應前保存要求為準。待查的工具控制、公開觀察缺口和測試範圍列於本節。

- 待建應用：research.md §3～4 的參考僅證實宣告、讀取摘錄與環境入口。正式交易接線、時鐘實際生效、背景排程控制、套件及隔離容器均要待實作驗證。
- 排程與 HTTP 都可先確定同一結果。HTTP 凍結業務時間無法排除定時評估，另有玩家同步、落子、離房與傳訊會裁定或續期。先用不改狀態的公開首讀；DB-06～DB-12 用無排程 Store 測試保護可重現的保存效果。BE-21～BE-25、BE-32、BE-34 規劃保留實際角色授權、HTTP 回應與首讀的結果。若沒有可靠的排程隔離或可獨立取證的寫入者資訊，HTTP 壓線的首次寫入者仍未涵蓋。DB-05、DB-12 證明的是隔離的評估交易，排程在實際服務是否自行觸發仍待獨立可觀測證據。暫停保存缺無副作用的公開狀態查詢，savedGame 只證明未終局及棋步。
- 研究無訊息等價公開寫入口，B4 須保留真 HTTP。到期拒絕與在線發訊者的到期分支由 BE-32、BE-34 規劃；兩案的 HTTP 裁定歸因仍受前述限制。另缺可控制的資料存取錯誤注入，暫不主張已覆蓋部分交易失敗及自動重試歸因。
- 舊回應案例需要可驗證的回應送達順序。只有畫面最終值時無法判斷是否測過逆序。
- 伺服器業務碼依 OpenAPI，未定義的中文文案只驗可理解提示。未見公開唯讀可查主動離開者已移除席位的最後在線時間。實際瀏覽器長時間背景節流、跨裝置、真實網路延遲及隨機先手機率分布不在現有驗收證據。
