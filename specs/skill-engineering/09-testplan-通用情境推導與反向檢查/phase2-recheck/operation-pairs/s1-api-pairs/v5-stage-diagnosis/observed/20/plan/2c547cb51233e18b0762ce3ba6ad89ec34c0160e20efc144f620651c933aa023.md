# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/spec.md`、`specs/001-connect-four-online/plan.md`、`specs/001-connect-four-online/techstack.md`、`specs/001-connect-four-online/research.md`、`specs/001-connect-four-online/contracts/openapi.yaml`、`specs/001-connect-four-online/data/data-model.dbml`、`specs/001-connect-four-online/ui/plan.md`。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單依 spec.md Out of Scope 排除。這些項目不屬於 FR、NFR 或 SC。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 提供建房、入房、準備、落子與瀏覽器棋局的建立方式。 |
| 2 | US2 離線後在期限內續局 | US1 | 續局、認輸與逾時需要已確認棋步、原憑證和隔離雙頁。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 聊天在房內測試；透過已驗證的重啟與原席同步核對恢復結果。 |

- 建立 Fixture 時透過更早案例已驗證的公開入口。資料的唯讀觀測依研究摘錄。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | specs/001-connect-four-online/ui/plan.md §2、§3.3 O1/O5、§4–5 | US1、US2 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | specs/001-connect-four-online/ui/plan.md §3.3 O2、§4–5 | US1–US3 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | specs/001-connect-four-online/ui/plan.md §3.3 O3、§4–5 | US1–US3 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | specs/001-connect-four-online/ui/plan.md §3.3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | specs/001-connect-four-online/contracts/openapi.yaml createRoom、joinRoom、markReady | US1–US3 | 後端及持久化 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | specs/001-connect-four-online/contracts/openapi.yaml playMove、GameSnapshot | US1–US3 | 後端及持久化 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | specs/001-connect-four-online/contracts/openapi.yaml syncRoom、leaveRoom 及 info.description | US1–US3 | 後端及持久化 |
| B4 | 房內訊息 | 後端（前端 → 後端） | specs/001-connect-four-online/contracts/openapi.yaml sendMessage、listMessages 及 info.description | US2、US3 | 後端及持久化 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | specs/001-connect-four-online/data/data-model.dbml d1_room_membership | US1–US3 | 後端及持久化 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | specs/001-connect-four-online/data/data-model.dbml d2_game | US1–US3 | 後端及持久化 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | specs/001-connect-four-online/data/data-model.dbml d3_presence | US2 | 後端及持久化 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | specs/001-connect-four-online/data/data-model.dbml d4_messages | US2、US3 | 後端及持久化 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 前端 | F1–F4 | Node test runner 狀態、Playwright Chromium 雙頁 | `npm --prefix connect-four/frontend test`；`npm --prefix connect-four/frontend run test:e2e` |
| 後端及持久化 | B1–B4、D1–D4 | JUnit 5 公開規則、Spring Boot Test HTTP、Testcontainers MySQL 8.4、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |

D4 的已知公開入口是訊息 HTTP 合約。沒有獨立 Store 訊息函式可採用。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

合約端點依 specs/001-connect-four-online/contracts/openapi.yaml；公開 Java 方法及控制能力依 specs/001-connect-four-online/research.md §2–4 和其參考宣告。這些入口按各案例排程完成後可用。

### 公開入口

| Seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 模式選單、建房／加入／準備畫面 | F1 | 席位、回饋與既有模式入口 | 收據保存與鎖 |
| 雙頁的棋盤、欄按鈕、回合與結果；依契約交付版本 9 後交付版本 8 | F2 | 晚到回應、回合和呈現 | 伺服器權限和資料提交 |
| 確認離開的畫面、斷線頁面及原分頁重整 | F3 | 鎖盤、續局或裁定呈現 | 哪一個請求或排程先提交裁定 |
| 兩個原分頁和房外頁面的聊天操作 | F4 | 房外洩漏、錯誤回饋、純文字呈現 | 提交順序歸因 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、收據、只有一局 | 瀏覽器呈現 |
| `POST /api/online/rooms/{roomId}/moves`；公開 `OnlineRoom.play/snapshot` | B2 | HTTP 授權、棋步、拒絕；領域入口獨立檢查勝負 | 領域入口缺授權、交易、接線；HTTP 回應本身不證明拒絕後保存 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave`；公開 `OnlineRoom.evaluate/checkIn` | B3 | 續期、認輸或裁定；領域入口可驗數值門檻 | 領域入口缺授權和保存；HTTP 同步可能寫入 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4 | 授權、發訊、唯讀的排序與內容 | 畫面呈現；讀取訊息不能證明棋局已裁定 |
| `OnlineRoomStore.registerRoom/joinRoom/ready/members` | D1 | 只分配一次席位、原收據與原成員保存 | HTTP 授權轉換 |
| `OnlineRoomStore.play/leave/savedGame/moves` | D2 | 棋步與終局保存；唯讀結果取證 | HTTP 中介層、原交易實際從哪個入口觸發 |
| `OnlineRoomStore.sync/assessRooms/members` | D3 | 基於可控時間續期、定時交易與原時間 | HTTP 回應組裝、真實排程啟用 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`＋同一 DB 重啟 | D4 | 訊息保存、遞增順序與可回讀 | 直接訊息 Store 函式沒有可見宣告 |

### 反查：會改寫期限結果的公開邊界

依 `specs/001-connect-four-online/spec.md` FR-005、FR-008～FR-011、FR-015～FR-016，`specs/001-connect-four-online/contracts/openapi.yaml` info.description、playMove、syncRoom、leaveRoom、sendMessage、listMessages，及 `specs/001-connect-four-online/research.md` §2～4。單案先用相同房間、原席及最後在線時間建立前提，再於目標請求前從唯讀入口確認原棋步與無終局。HTTP 案只送表列的目標及安排前提的請求，並且用不同連線首讀。HTTP 的定時評估仍可能先提交。頁面的自動同步與提前重試也會改寫結果，所以不在這些定點 HTTP 案中開啟頁面。

| 候選 | 可執行的操作及限制 |
| --- | --- |
| F2 欄按鈕、F3 頁面重整／確認離房、F4 傳送 | 會走對應公開 HTTP，但頁面可先鎖控制，且每秒同步可能先續期、判定或保存。保留 FE-05、FE-06 及 FE-07 驗使用者可見結果。 |
| B2 moves、B3 sync／leave、B4 POST messages | 各操作以自身原 Bearer 驗實際授權、傳輸與回應。HTTP 上這四類操作與定時評估都會執行期限規則，但不同操作各自有行棋、報到、釋位或發訊副作用。只能用同一目標操作核對歸因。B1 建房、入房、準備用於建立前提，沒有對已開局的同席執行這些目標操作的合約。 |
| `OnlineRoomService.play/sync/leave` | 異於 HTTP，但同樣收原 Bearer 並有對應命令。現有服務建構宣告不完整，未證實可脫離含排程的 context 獨立建立及提交，故不選。不同 Service 命令也不可替代。Controller 摘錄無可用宣告。 |
| `OnlineRoomStore.play/sync/leave` | 對應原房、原席摘要、棋局/手數/欄位、離開/同步角色及受控時間。可用公開建構子在只有相同隔離 MySQL 的環境執行。藉由另連線的 `savedGame` 與 `members` 驗實際提交、原棋步及在線狀態。此層保留資料操作身分，不驗 Bearer 解析或 HTTP 錯誤映射。沒有可對等執行訊息的 Store 宣告。 |
| `OnlineRoomStore.assessRooms(Clock)`，及參考檔的排程 → `rooms.assessRooms()` | 可在無使用者命令時另寫暫停或終局，是 HTTP 各期限案例的競爭寫入者。僅 DB-04 以直接 Store 操作驗定時交易邏輯。Service 排程接線與啟用只有靜態證據，DB-04 不驗實際排程。 |
| `OnlineRoom.play/resign/finish/evaluate/checkIn`、`snapshot`、`away/expired`；Store `createGame/addMove` | 可算出狀態或直接寫棋步，但缺原命令的完整資格、時間、授權／收據及交易，不能用來證明同一效果。snapshot 只讀記憶體，away/expired 只算時間。 |
| Store `members/savedGame/moves`；B4 GET messages | 公開唯讀觀測。members 提供有效席位與最後在線，savedGame 提供終局、勝方和既有棋步，moves 提供棋步，GET 只提供訊息。全部不能代執行原命令。B3 sync 可能更新兩類結果，僅用於前提、目標同步或後續畫面／回應驗證。 |

| 前提與目標操作 | 反例、首次可判別斷言與選擇 |
| --- | --- |
| 定時評估：t+30 秒一人到期，另一人在線／暫離未到期／同時到期 | 若定時交易漏寫，後續 sync 仍可能補成 timeout 或 void。選 DB-04 的直接 assessRooms 與唯讀首查，以結果、勝方及原時間的前後差異識別漏寫或誤判；暫離未到期的分組只取證沒有過早終局。 |
| 同步：原小明未到期、剛到期、到期後；小華在線 | 排程可先裁定，且下一次 sync 可掩蓋前次沒有續期。DB-05 選 Store sync 加首讀，29.999999 秒的時間更新、30 秒起的時間不變及已提交的 timeout 可區分。BE-26 保留 HTTP 續局接線。 |
| 同步：到期者先讀，而對手仍暫離；對手稍後在期限內返回或亦到期 | DB-11 直接以原身分的 Store sync 驗先讀不續期、返回得勝及雙方到期作廢。以錯誤續期的 lastSeenAt、未保存／過早保存的 result/winner 區分。BE-28 驗 HTTP 回應。FE-05 驗使用者旅程。 |
| 落子：在線當前玩家、對手剛達 5 秒 | 排程可先暫停而掩蓋命令未套用界線。BE-25 驗 HTTP 回應，DB-10 以等價 Store play 且首讀不變的棋步判別。後續 sync 僅驗暫停可見，沒有當作原寫入的證據。 |
| 落子：當前玩家到期，對手在線／暫離未到期／已到期 | 拒絕本身可正常而漏存裁定。DB-06 只呼叫資格相當的 Store play，在沒有排程時從 savedGame 首讀區分 timeout、等待中的 in_progress、void；members 取證未續期。BE-29 保留 HTTP。 |
| 落子：對手已到期，而當前玩家在線；同一合法當前玩家暫離但未到期 | DB-07 以同一憑證及正確輪次分別驗對手逾時獲勝及仍等待；若錯把落子當連線確認，members 或提早終局的首讀會失敗。BE-33 保留在線者路徑的 HTTP 回應及保存觀測。逾期發起者的 DB-06 先失去行棋資格，不能替代 DB-07。 |
| 離房：未到期本人從進行或暫停棋局離開 | BE-24 的首讀在重送及同步前。時點皆在未到期區段，只有離開可判認輸，排程只可能評估暫離，故沿用 HTTP。 |
| 離房：到期本人操作，對手在線／暫離未到期／已到期 | DB-08 選同角色 Store leave，若先回拒絕、漏寫期限勝負，首讀 savedGame 會失敗；若錯釋位，members 會失敗。BE-30 驗真正 HTTP 拒絕與狀態。 |
| 離房：仍在線勝方在對手剛到期時操作 | DB-09 選同角色 Store leave，保留資格、先期限裁定、再釋位。若先判認輸、漏存或只裁定而漏釋位，首讀 savedGame/members 會失敗。BE-30 保留該角色 HTTP，DB-08 的已到期角色不能代替。 |
| 發訊：合法原席暫離但未到期 | BE-41 採原 HTTP 與唯讀 members；寫入錯誤的 lastSeenAt 可直接識別。安排 t+6 秒後無其他同步，定時評估不會刷新在線，GET 也不會。 |
| 發訊：已到期原席遭拒，對手在線／暫離未到期／已到期 | BE-31 維持原 HTTP。若發訊漏存而排程先完成，首讀可被掩蓋。GET 與 Store 查詢只能取證，其他操作會另外執行裁定；研究缺發訊 Service/Store 公開宣告，也缺可證的 HTTP 排程控制，因此保留最早讀取與未證歸因。 |
| 發訊：發起人仍在線，對方剛到期 | BE-32 保留合法原席的 HTTP。發送有效文字可增加訊息，但不能代替應已提交的小華逾時勝。首讀 savedGame、members 再 GET；若錯誤是只新增訊息，且尚未被排程補存，首讀會讀到 in_progress。此角色和 BE-31 的拒絕不同，歸因限制相同。 |
| 終局後重啟及返回 | BE-34 在重啟後、同步前即首讀 savedGame，避免同步回傳原快取掩蓋資料已遺失；原連四、勝方與 7 手再次比對。 |

### 反查：其他受保護結果

| 受保護結果 | 沿用或補強的可判別斷言 |
| --- | --- |
| 建房及重送只確認原房與原席；加入只取空席；房碼不能接管 | DB-01、BE-01～BE-04、BE-20、BE-21、BE-27。相同收據可能掩蓋額外房間／會員，DB-01 重送提供不同候選房及原收據識別，於首讀確認候選房沒有活動席；BE-03、BE-20、BE-27 以唯讀 members 對照。遊戲中的有效會員只能依原憑證保有席位。 |
| 準備滿兩席才開一局；補位清除準備；空房關閉 | DB-02、BE-05 比對第一席時無棋局、第二席首存與重送原棋局；BE-22 先用 members 查清除標記再加入，避免新成員寫入掩蓋；BE-23 用回應、members 與舊房碼拒絕。 |
| 合法落子只寫一手且重力與回合正確；非法請求留原盤；連四與滿盤裁定 | DB-03、BE-06～BE-19。只回正確畫面但漏存或多存，首讀 savedGame/moves 的確切棋步及結果會失敗；拒絕案例時鐘 t0 或既定終局，無期限裁定能解釋多寫。FE-01、FE-02 分別驗兩頁確認盤與舊版本不得覆蓋；NV-01 由對手畫面計量。 |
| 已確認認輸／期限裁定與原位置存留 | BE-24、DB-04～DB-11、BE-29～BE-34、FE-05～FE-06。正確勝方畫面不能代替交易首讀；重啟前後及同步前後對照原棋局。 |
| 訊息正確保存且只增加一則；被拒的發訊不新增；訪客不見內容 | BE-31、BE-32、BE-35～BE-42、FE-07～FE-09。合法/重送用唯讀 GET 驗既有順序與原發送者。若拒絕卻保存，GET 的原清單比對會失敗；僅回拒絕但洩漏訊息則房外回應的全文條件失敗。GET 可用原有會籍且未到期的分組先取證。 |
| 本機模式及視覺 | FE-03 核對同機輪替、電腦合法回手；FE-04 直接比對畫面樣式與座位文字。沒有其他寫入者掩蓋這兩項效果。 |

## 測試資料與環境

### 環境

- **隔離**：後端每案新建空的 MySQL 8.4 `connect_four_test` 並執行資料遷移；前端每案以新房、新分頁情境及新憑證建立。服務重啟案例保留該案同一 MySQL。先確認參考環境能完成遷移後才執行 Store 案例。依 specs/001-connect-four-online/research.md §3–4 及 specs/001-connect-four-online/data/data-model.dbml。
- **瀏覽器**：Chromium，兩個或三個獨立 BrowserContext，服務在 5194、8194；延遲驗證期間各方前景連線，沒有額外的網路延遲。僅在陳舊回應分支控制交付順序。
- **時間**：t0 為 2026-12-13T00:00:00Z，依案例單調移至記錄的相對秒數。MySQL 在線時間使用 UTC 微秒。鎖定未指定的時鐘前進，除表列的操作外不續期。Store 案例在完成遷移、關閉任何 HTTP context 後才建測試房，只把隔離容器的連線交給公開 Store 建構入口；不啟動 HTTP context、瀏覽器及排程。將同一固定時間作為 play 的 Instant 或 sync、leave、assessRooms 的 Clock。HTTP 案例的排程仍可能在時鐘推進後先觸發。依 specs/001-connect-four-online/research.md §3–4、specs/001-connect-four-online/data/data-model.dbml D3，以及 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java`。
- **先手**：通常注入小明為先手；準備分支另用小華為先手。隨機房碼、資料庫或服務產生的識別一律取自原成功回應。
- **身分**：小明、小華、小美輸入獨立分頁生成的高熵不透明憑證。HTTP 以各自憑證的 Bearer header 送出；認證案例從服務的原回應取 roomId、gameId 及會員識別。此計畫中的 operationId NN 指 UUID `00000000-0000-4000-8000-0000000000NN`，NN 為表列的兩位十進位字元；棋局識別 90 是測試輸入的無效 UUID。
- **Store 值**：以測試方提供的識別 71、72、73 作為 STORE1 房、主持人小明、第二席小華的 UUID；小明及小華使用由各自測試憑證產生的摘要，重送使用原摘要，requestHash 取同一標準化請求內容。固定 t0 與首席。Store 回傳的 gameId 取自原準備回傳；只在建房重送分支傳入使用者未見的候選房及會員 UUID 74、75。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 新房 A | 小明紅、只有一席，版本取自成功回應 | 小明用 `POST /api/online/rooms` 暱稱小明，操作識別 01。 | US1 BE-01 之後 |
| 等候雙席 | 新房 A 加入小華黃，皆未準備 | 用「新房 A」，小華用 `POST /api/online/rooms/join` 填 A 房碼、暱稱小華，識別 02。 | US1 BE-02 之後 |
| 對局空盤 | 小明先手；小華後手，兩位同在 t0 | 用「等候雙席」，小明、小華依序用 `POST /api/online/rooms/{roomId}/ready`，識別 03、04。 | US1 BE-05 之後 |
| 已一步的活局 | 小明紅在第 1 欄底格，手數 1，輪小華 | 用「對局空盤」，小明用 `POST /api/online/rooms/{roomId}/moves`，棋局識別取自準備回應，手數 1、欄 1、識別 05。 | US1 BE-06 之後 |
| 滿三欄 | 欄 3 恰有六顆，仍未終局，下一手小明 | 用「對局空盤」，交替用 `POST /api/online/rooms/{roomId}/moves` 以手數 1 到 6、欄 3、識別 11 至 16。 | US1 BE-06 之後 |
| 直連四終局 | 手數 7，小明獲勝 | 用「對局空盤」，交替用 `POST /api/online/rooms/{roomId}/moves`，手數 1 到 7，欄 1、2、1、2、1、2、1，識別 11 至 17。 | US1 BE-06 之後 |
| 已一步的雙頁 | 獨立小明、小華原分頁，保留第 1 欄一棋 | 兩頁各點「線上雙人」。小明輸入小明按「建立房間」，小華填取得的房碼與小華按「加入房間」。兩人按「準備」後由小明點第 1 欄。 | US1 FE-01 之後 |
| Store 的對局 | 房碼 STORE1，小明紅、小華黃，空盤，小明先手，時間 t0 | 由公開 registerRoom、joinRoom、ready 依環境 Store 值分別建房、入房與準備（識別 01～04）。 | US1 DB-02 之後 |
| Store 錯開的活局 | 小明已落欄 1，輪小華，兩席在 t0；各案另排小華同步 | 用「Store 的對局」，小明呼叫 Store play 手數 1、欄 1、識別 05。 | US1 DB-03 之後 |
| 已有一句話 | 小明「你好」序號 1，盤面仍為「已一步的活局」 | 用「已一步的活局」，小明用 `POST /api/online/rooms/{roomId}/messages` 送 `messageText="你好"`，識別 21。 | US3 BE-35 之後 |

欄由左數，列由底數；rowNumber 1 是最底。相對期限以案例固定 t0 算，30 秒含等於。首席交替落於奇數手，次席交替落於偶數手。可重播棋譜的前置操作以手數 n=1～41 配操作識別 50+n（51～91），末手用 92。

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

- 「同一／原」是比較同一次建立或輸入前的識別及欄位值。
- 「為／等於」是精確比對值。HTTP 狀態碼、錯誤 code、文字、座位、UUID 與時間以合約值或明列來源比對。
- 「恰好」比數量與內容；棋步、盤陣列及訊息「依序」同時比順序；只列會員時比集合。
- 「不包含」指全文沒有原訊息或憑證；「無值／空」依合約區分 null 與空清單。
- 「維持／不變」逐項比輸入前與首讀。棋盤比全部格子；Store 棋步與先手可重建盤面與回合。停用指使用者不能用該欄按鈕落子。
- 「≤」比較兩個觀測時點相減所得的秒數。
- 「沒有／不顯示」表示在指定回應或面板內找不到該資料或文字。「可／不可」以觀測的控制狀態或命令結果判定。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：FE-01 以兩個獨立頁面完成建房、準備與七手直連四。

#### DB-01 原建房收據只分配一次

- **類型**：TDD Slice
- **介面／seam**：D1／Store registerRoom、members
- **意圖**：防止同一建房重送又分一席
- **前置條件**：環境「Store 值」及「隔離」。
- **輸入**：小明在 t0 用 registerRoom 登記 STORE1、識別 01；用原 tokenHash、操作識別、requestHash 和輸入重送，第二次提供本次登記候選的不同房 UUID 74、房碼 STORE2 與候選會員 UUID 75。候選分配值不屬於原客戶請求內容。
- **觀測通道**：兩次 Admission；以各房識別分別呼叫唯讀 members，首讀在重送後。
- **預期輸出**：兩次 Admission 的房間及成員識別相同；STORE1 的 members 恰好小明一席；候選房 74 的 members 為空。
- **必須不變**：重送前確認的房間及會員相同。
- **預期 Red**：雖然回原識別，但候選房 74 仍新增小明活動席。
- **需求依據**：FR-001、FR-015、FR-016

#### DB-02 第二席準備只保存一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store joinRoom、ready、savedGame
- **意圖**：防止重送第二次準備覆蓋已確認棋局
- **前置條件**：環境「Store 值」及「隔離」。
- **輸入**：依 Store 值建房並加入小華；小明、小華用識別 03、04 準備。小華重送 04。
- **觀測通道**：ready 回傳；各次 savedGame(房間識別)。
- **預期輸出**：第一席準備時 savedGame 無值；第二席後為同一棋局且無棋步，小明先手。
- **必須不變**：重送前確認的棋局識別、先手及收據相同。
- **預期 Red**：第二次準備重送後棋局識別換掉。
- **需求依據**：FR-003、FR-015、FR-016

#### DB-03 同手收據與棋步一併提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store play、moves、savedGame
- **意圖**：防止同一請求出現第二筆已提交棋步
- **前置條件**：Fixture「Store 的對局」。
- **輸入**：小明同時兩次呼叫 play，房間、憑證摘要、棋局、識別 05、手數 1、欄 1、t0 全相同。
- **觀測通道**：兩次 play 回傳；同一 MySQL 的 savedGame、moves 與 members 首讀，先不執行任何同步。
- **預期輸出**：兩次收據中的棋步相同。moves 恰好是手數 1、欄 1；savedGame 仍同棋局，結果 in_progress。
- **必須不變**：房間兩席及棋局識別。
- **預期 Red**：moves 有第二步或收據遺失。
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建立房間並保留原收據

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房重送建立另一間房
- **前置條件**：環境「隔離」及「身分」。
- **輸入**：小明送 `{operationId:01,nickname:"小明"}`，在忽略首次回應的情境重送。
- **觀測通道**：兩次 HTTP 回應。
- **預期輸出**：兩次 201。同一房碼、房間、會員及收據；room 是 waiting，恰好小明。
- **必須不變**：第一次已確認的房間與席位識別。
- **預期 Red**：第二次 201 返回其他房碼。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 持正確房碼只分配一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止重送加入又分配一席
- **前置條件**：Fixture「新房 A」。
- **輸入**：小華以 `{operationId:02,code:A 的房碼,nickname:"小華"}` 送兩次。
- **觀測通道**：兩次 HTTP 回應、room.members。
- **預期輸出**：兩次 201，房碼與 A 相同，皆為同一小華席位及收據；成員恰好小明與小華。
- **必須不變**：小明原會員與座位。
- **預期 Red**：重送回不同席位或 ROOM_FULL。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-03 滿房拒絕第三人

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止兩席皆已占仍加入
- **前置條件**：Fixture「等候雙席」。
- **輸入**：小美以 `{operationId:23,code:A 的房碼,nickname:"小美"}` 加入。
- **觀測通道**：拒絕回應；Store members 首讀。
- **預期輸出**：409 ROOM_FULL。
- **必須不變**：兩席仍是小明與小華。
- **預期 Red**：201 或讀到小美占原座位。
- **需求依據**：FR-002、US1-2

#### BE-04 未分配房碼不可加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止錯房碼另建一房
- **前置條件**：環境「隔離」。
- **輸入**：小美送 `{operationId:23,code:"MISSING001",nickname:"小美"}`。
- **觀測通道**：HTTP 回應。
- **預期輸出**：404 ROOM_NOT_FOUND。
- **必須不變**：無。環境起初無同一操作可保存的結果。
- **預期 Red**：201 並附新房。
- **需求依據**：FR-002、US1-2

#### BE-05 兩席完成準備才開唯一一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`，D2／savedGame
- **意圖**：防止第一席準備且重試時提前開局
- **前置條件**：Fixture「等候雙席」；用環境「先手」兩次獨立跑小明、小華先手。
- **輸入**：小明送 03 並重送，小華送 04 並重送。各次 body 只有 operationId。
- **觀測通道**：HTTP room；各回應後 savedGame。
- **預期輸出**：兩次 03 的 room.game 為 null；兩次 04 同一局，盤 6×7 全空、手數 0、firstMemberId 為本輪固定先手。
- **必須不變**：04 重送前確認的先手與棋局不變。
- **預期 Red**：第二次 03 已有棋局，或重送 04 改為另一局。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 合法棋步落入最低空列並換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同欄第二顆棋覆蓋第一顆
- **前置條件**：Fixture「對局空盤」。
- **輸入**：小明送識別 05、正確 gameId、手數 1 欄 1；小華送識別 06、手數 2 欄 1。另以欄 7 跑相同兩步。
- **觀測通道**：HTTP room.game 與 receipt.move；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：兩步均 200；兩步 rowNumber 依序 1、2。各步的 moveCount 依序 1、2，當前會員依序小華、小明；兩棋位置及顏色依序 red、yellow。
- **必須不變**：棋局識別，及第二手前已確認的第一顆棋。首讀保存的欄序恰好是兩手同欄。
- **預期 Red**：第二手 rowNumber=1，或盤覆蓋原棋。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-07 非輪次會員拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非輪次會員的請求改寫棋局
- **前置條件**：Fixture「對局空盤」。 時鐘停在 t0。
- **輸入**：小華送 `operationId=30`、gameId 為當前棋局、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：收到 409 WRONG_TURN。
- **必須不變**：原棋盤、手數、當前玩家及結果。 保存棋步欄序與勝方相同。
- **預期 Red**：HTTP 接受非法請求或 savedGame 顯示改動。
- **需求依據**：FR-005、US1-5

#### BE-08 過時手數拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止過時手數的請求改寫棋局
- **前置條件**：Fixture「已一步的活局」。 時鐘停在 t0。
- **輸入**：小華送 `operationId=30`、gameId 為當前棋局、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：收到 409 STALE_TURN。
- **必須不變**：原棋盤、手數、當前玩家及結果。 保存棋步欄序與勝方相同。
- **預期 Red**：HTTP 接受非法請求或 savedGame 顯示改動。
- **需求依據**：FR-005、US1-5

#### BE-09 錯棋局拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯棋局的請求改寫棋局
- **前置條件**：Fixture「對局空盤」。 時鐘停在 t0。
- **輸入**：小明送 `operationId=30`、gameId 為環境識別 90、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：收到 409 STALE_TURN。
- **必須不變**：原棋盤、手數、當前玩家及結果。 保存棋步欄序與勝方相同。
- **預期 Red**：HTTP 接受非法請求或 savedGame 顯示改動。
- **需求依據**：FR-005、US1-5

#### BE-10 滿欄拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄的請求改寫棋局
- **前置條件**：Fixture「滿三欄」。 時鐘停在 t0。
- **輸入**：小明送 `operationId=30`、gameId 為當前棋局、turnNumber=7、columnNumber=3。
- **觀測通道**：HTTP 回應；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：收到 409 COLUMN_FULL。
- **必須不變**：原棋盤、手數、當前玩家及結果。 保存棋步欄序與勝方相同。
- **預期 Red**：HTTP 接受非法請求或 savedGame 顯示改動。
- **需求依據**：FR-005、US1-5

#### BE-11 欄位越界拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止欄位越界的請求改寫棋局
- **前置條件**：Fixture「對局空盤」。 時鐘停在 t0。
- **輸入**：小明送 `operationId=30`、gameId 為當前棋局、turnNumber=1、columnNumber=0 及 8（分開重置）。
- **觀測通道**：HTTP 回應；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：收到 400 INVALID_COLUMN。
- **必須不變**：原棋盤、手數、當前玩家及結果。 保存棋步欄序與勝方相同。
- **預期 Red**：HTTP 接受非法請求或 savedGame 顯示改動。
- **需求依據**：FR-005、US1-5

#### BE-12 已確定終局拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止已確定終局的請求改寫棋局
- **前置條件**：Fixture「直連四終局」。 時鐘停在 t0。
- **輸入**：小華送 `operationId=30`、gameId 為當前棋局、turnNumber=8、columnNumber=2。
- **觀測通道**：HTTP 回應；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：收到 409 拒絕；終局原因依 playMove 的已終局分支。
- **必須不變**：原棋盤、手數、當前玩家及結果。 保存棋步欄序與勝方相同。
- **預期 Red**：HTTP 接受第 8 手，或保存結果遭改寫。
- **需求依據**：FR-005、US1-5

#### BE-13 房外訪客拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止房外訪客的請求改寫棋局
- **前置條件**：Fixture「對局空盤」。 時鐘停在 t0。
- **輸入**：小美送 `operationId=30`、gameId 為當前棋局、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：收到 403 ROOM_FORBIDDEN。
- **必須不變**：原棋盤、手數、當前玩家及結果。 保存棋步欄序與勝方相同。
- **預期 Red**：HTTP 接受非法請求或 savedGame 顯示改動。
- **需求依據**：FR-005、US1-5、FR-016

#### BE-14 同一手重疊送出只落一次

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 HTTP 重送多落一顆棋
- **前置條件**：Fixture「對局空盤」；時間 t0；兩份請求由同一原席使用獨立連線，在任一回應之前都送出。
- **輸入**：小明重疊送兩次識別 31、當前 gameId、手數 1 欄 1，等待兩個回應。
- **觀測通道**：兩次 HTTP 回應；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：兩次 200 且原棋步收據相同，盤上只有 (1,1) 紅棋，手數 1、輪小華。首讀 savedGame 只有第 1 手欄 1。
- **必須不變**：棋局與先手識別。
- **預期 Red**：盤增至兩顆，或重送回 STALE_TURN。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-15 橫向正確裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫向的末手被錯誤裁定
- **前置條件**：Fixture「對局空盤」；小明先手，兩席交替從手數 1 送欄序 [1, 1, 2, 2, 3, 3]，操作識別依環境的可重播棋譜約定。
- **輸入**：小明送識別 92、手數 7 欄 4、當前 gameId。
- **觀測通道**：前一手及末手的 room.game；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：前一手 in_progress；末手 200、connect_four、winnerMemberId 為小明，moveCount=7、currentMemberId 及 turnNumber 為 null。 首讀 savedGame 保留相同結果、勝方及全部欄序。
- **必須不變**：既有棋子位置、棋局識別。
- **預期 Red**：末手仍 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-16 正斜正確裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止正斜的末手被錯誤裁定
- **前置條件**：Fixture「對局空盤」；小明先手，兩席交替從手數 1 送欄序 [5, 7, 5, 7, 2, 7, 7, 6, 4, 6]，操作識別依環境的可重播棋譜約定。
- **輸入**：小明送識別 92、手數 11 欄 6、當前 gameId。
- **觀測通道**：前一手及末手的 room.game；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：前一手 in_progress；末手 200、connect_four、winnerMemberId 為小明，moveCount=11、currentMemberId 及 turnNumber 為 null。 首讀 savedGame 保留相同結果、勝方及全部欄序。
- **必須不變**：既有棋子位置、棋局識別。
- **預期 Red**：末手仍 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-17 反斜正確裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止反斜的末手被錯誤裁定
- **前置條件**：Fixture「對局空盤」；小明先手，兩席交替從手數 1 送欄序 [3, 1, 3, 1, 6, 1, 1, 2, 4, 2]，操作識別依環境的可重播棋譜約定。
- **輸入**：小明送識別 92、手數 11 欄 2、當前 gameId。
- **觀測通道**：前一手及末手的 room.game；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：前一手 in_progress；末手 200、connect_four、winnerMemberId 為小明，moveCount=11、currentMemberId 及 turnNumber 為 null。 首讀 savedGame 保留相同結果、勝方及全部欄序。
- **必須不變**：既有棋子位置、棋局識別。
- **預期 Red**：末手仍 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-18 滿盤和局正確裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤和局的末手被錯誤裁定
- **前置條件**：Fixture「對局空盤」；小明先手，兩席交替從手數 1 送欄序 [6, 2, 1, 4, 1, 2, 6, 1, 2, 2, 6, 4, 3, 3, 3, 5, 5, 5, 3, 4, 4, 3, 5, 4, 1, 7, 2, 6, 3, 7, 2, 7, 5, 5, 1, 6, 4, 6, 7, 1, 7]，操作識別依環境的可重播棋譜約定。
- **輸入**：小華送識別 92、手數 42 欄 7、當前 gameId。
- **觀測通道**：前一手及末手的 room.game；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：前一手 in_progress；末手 200、draw、winnerMemberId 為 null，moveCount=42、currentMemberId 及 turnNumber 為 null。 首讀 savedGame 保留相同結果、勝方及全部欄序。
- **必須不變**：既有棋子位置、棋局識別。
- **預期 Red**：末手仍 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-19 最後一格連四正確裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一格連四的末手被錯誤裁定
- **前置條件**：Fixture「對局空盤」；小明先手，兩席交替從手數 1 送欄序 [4, 6, 7, 4, 5, 4, 3, 6, 1, 2, 5, 6, 5, 5, 7, 4, 5, 5, 1, 7, 7, 2, 3, 1, 3, 7, 6, 3, 6, 2, 7, 3, 2, 3, 1, 2, 1, 6, 4, 2, 1]，操作識別依環境的可重播棋譜約定。
- **輸入**：小華送識別 92、手數 42 欄 4、當前 gameId。
- **觀測通道**：前一手及末手的 room.game；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：前一手 in_progress；末手 200、connect_four、winnerMemberId 為小華，moveCount=42、currentMemberId 及 turnNumber 為 null。 首讀 savedGame 保留相同結果、勝方及全部欄序。
- **必須不變**：既有棋子位置、棋局識別。
- **預期 Red**：末手仍 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-20 只分配餘下的一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止兩訪客競爭取得同一空位
- **前置條件**：Fixture「新房 A」。
- **輸入**：小華、小美各用本身憑證，以 A 房碼及各自暱稱同時送識別 32。
- **觀測通道**：兩個 HTTP 回應及 Store members。
- **預期輸出**：恰好一個 201，另一個 409 ROOM_FULL；房內只有小明和成功者。
- **必須不變**：小明的席位與身分。
- **預期 Red**：兩個 201 或小明被取代。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-21 同一操作識別禁止改內容

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止變更輸入後覆寫原收據
- **前置條件**：Fixture「新房 A」。
- **輸入**：小明仍用識別 01，將暱稱改「小美」。
- **觀測通道**：HTTP 拒絕及 Store members。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：房 A 與小明原暱稱、原會員。
- **預期 Red**：201 表示接受變更。
- **需求依據**：FR-016

#### BE-22 等候房離開清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`，D1／members
- **意圖**：防止補位承接舊人的準備狀態
- **前置條件**：Fixture「等候雙席」；小明以識別 03 準備。
- **輸入**：小華送 `{operationId:33}` 離開。
- **觀測通道**：HTTP 收據；members 首讀，之後小美依 34 加入。
- **預期輸出**：小華收到 200 且 room=null；首讀小明 ready=false、活動席只餘小明；小美收到 201，game=null。
- **必須不變**：小明原會員與房碼。
- **預期 Red**：小明 ready=true 或無法補位。
- **需求依據**：FR-007、US1-7

#### BE-23 最後一人離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`，B1／`POST /api/online/rooms/join`
- **意圖**：防止空房仍能加入
- **前置條件**：Fixture「新房 A」。
- **輸入**：小明以識別 33 離開，另由小美用識別 34 嘗試加入 A。
- **觀測通道**：離開及加入 HTTP 回應；members 首讀。
- **預期輸出**：離開 200 且 room=null、活動席為空；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無。唯一的有效席位會解除。
- **預期 Red**：小美加入 201。
- **需求依據**：FR-002、FR-007、US1-7

#### FE-01 兩位朋友從建房走到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／雙頁模式、準備、棋盤
- **意圖**：防止房間至終局的完整流程中斷
- **前置條件**：環境「瀏覽器」「先手」，兩個獨立分頁，小明固定先手。
- **輸入**：
  1. 小明進入「線上雙人」，輸入暱稱小明後按「建立房間」。
  2. 小華用獨立頁面進「線上雙人」，輸入小華及小明的房碼，按「加入房間」。
  3. 小明按「準備」，小華按「準備」。
  4. 小明和小華交替點第 1、2、1、2、1、2 欄。
  5. 小明點第 1 欄完成第 7 手。
- **觀測通道**：兩頁各步的房碼、玩家、盤面、有效欄按鈕、手數、結果。
- **預期輸出**：
  1. 小明看到系統產生的房碼及「等待朋友加入」。
  2. 兩頁同房，顯示小明紅、小華黃及各自席位。
  3. 兩頁同一盤 6×7 空棋盤、手數 0，只有小明可選欄。
  4. 每次確認後雙方一致看到該手及新回合；第 6 手後欄 1 紅、欄 2 黃各自從底到頂 3 顆，輪小明。
  5. 兩頁皆顯示「小明獲勝」，恰好 7 顆，第 1 欄紅 4 顆，第 2 欄黃 3 顆，欄按鈕皆停用。
- **必須不變**：開局前已確認的房、座位及已確認的一至六手的位置。
- **預期 Red**：第七手後另頁顯示仍可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊回應不能回退棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤、同步回應的畫面輸入
- **意圖**：防止畫面接受不適用於目前棋局的同步快照。
- **前置條件**：Fixture「已一步的雙頁」。令畫面先接受同房 revision 9，內容為小明欄 1 底格紅棋、小華欄 2 底格黃棋、手數 2、輪小明；以 UI 規劃 §5 的 8、9 作畫面邊界輸入。
- **輸入**：原頁依次在重新建立相同前提後收到同房 revision 8（只有欄 1 的紅棋、手數 1、輪小華）及另房 revision 10（空盤、手數 0），每組只送一份被拒的快照。兩房識別取自各自公開建房回應。
- **觀測通道**：同一原分頁確認的房碼、手數、盤和回合。
- **預期輸出**：兩組皆保留版本 9 的兩棋與手數 2，輪小明，房間識別仍是原房。
- **必須不變**：新盤各格與可操作欄不變。
- **預期 Red**：回到 1 手或顯示別房盤。
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式可從選單開始對戰

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人、人機對戰
- **意圖**：防止線上入口使既有模式無法對戰
- **前置條件**：環境「瀏覽器」。
- **輸入**：點「同機雙人」，依序選欄 1、2。回選單點「人機對戰」，玩家選欄 1。
- **觀測通道**：模式及兩種棋盤的棋子與回合。
- **預期輸出**：同機盤先後出現兩色底棋並輪替；人機盤保留玩家一步且接收電腦合法的一步。
- **必須不變**：無。此案從空棋盤建立各模式。
- **預期 Red**：選人機後進入線上加入表單。
- **需求依據**：FR-017、US1-8

#### FE-04 線上配色、棋子與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房與棋盤
- **意圖**：防止線上棋盤未套用指定桌遊視覺
- **前置條件**：Fixture「已一步的雙頁」。
- **輸入**：小華點第 2 欄，等雙頁確認。
- **觀測通道**：兩頁背景、棋子顏色與文字、實際 CSS 字體堆疊。
- **預期輸出**：背景 #0B1630；原欄 1 紅棋 #F76472，新增欄 2 黃棋 #FFD15C；兩席及棋子有可讀的顏色名稱；字體堆疊 system-ui、-apple-system、BlinkMacSystemFont、sans-serif。
- **必須不變**：原欄 1 紅棋的位置與顏色。
- **預期 Red**：落下的小華棋子與原棋同色。
- **需求依據**：FR-018、US1-8

#### NV-01 雙頁兩秒內同步

- **類型**：NFR 驗證
- **介面／seam**：F2、B3／雙頁落子與同步
- **意圖**：防止正常本機連線時對手晚於 2 秒看見新步
- **前置條件**：Fixture「已一步的雙頁」及環境「瀏覽器」。
- **量測步驟**：獨立建立 10 個「已一步的雙頁」房間，每局由小華點欄 2。記錄小華確認成功至小明看見欄 2 黃棋、手數 2 與輪到小明的時間。
- **觀測通道**：小華成功回應時點、小明首次完整顯示時點、逐局耗時。
- **通過門檻**：10 次皆 ≤ 2.000 秒。
- **執行時機**：US1 FE-04 完成後；發版前以相同條件重跑。
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：FE-05 建立獨立棋局並先確認一手，按不同最後在線時間驗原席續局、單方逾時與雙方作廢。

#### DB-04 定時評估獨立保存到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms(Clock)、savedGame、members
- **意圖**：防止背景評估漏存已到期的勝負
- **前置條件**：Fixture「Store 錯開的活局」；各組使用環境的隔離 Store。小明 t0。各重置的小華依序於 t+26 秒、沒有再更新、t+1 秒確認在線。前置同步結束後唯讀 savedGame，確認 in_progress、無勝方、原第 1 步。
- **輸入**：各組 t+30 秒只呼叫 OnlineRoomStore.assessRooms(固定於 t+30 秒的 Clock)。
- **觀測通道**：等 assessRooms 返回，從獨立連線首讀 savedGame 的結果、勝方與棋步，以 members 讀兩席時間，不先同步。
- **預期輸出**：在線組已提交 timeout、小華勝；雙到期組已提交 void、無勝方；未到期但暫離組仍 in_progress、無勝方。
- **必須不變**：原已確認棋步及兩席 lastSeenAt。
- **預期 Red**：在線或雙到期組仍 in_progress，或把仍在期限內的暫離組提早判作廢。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 原身分續期界線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync、members、savedGame
- **意圖**：防止已達 30 秒的同步續期
- **前置條件**：Fixture「Store 錯開的活局」；除寫出的動作，不啟動 HTTP 及排程，也沒有其他寫入者。 小華於 t+26 秒同步。
- **輸入**：各自重置後，由小明只在 t+29.999999 秒、t+30 秒、t+30.000001 秒呼叫 sync，保留原憑證。
- **觀測通道**：單次 Store sync 的回傳狀態；回傳後用獨立連線首讀 members 的 lastSeenAt、savedGame 的棋步／結果／勝方；沒有執行另一個 sync。
- **預期輸出**：依序是 playing 且小明時間更新至該時點；finished、timeout、小華，原小明時間 t0；finished、timeout、小華，原小明時間 t0。
- **必須不變**：原盤、原座與手數、小華 lastSeenAt；後兩組小明 lastSeenAt 保持 t0。
- **預期 Red**：30 秒回 playing 且小明 lastSeenAt 更新，或 response 已是 timeout 但 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-011、FR-015、US2-3、US2-4

#### DB-06 當前玩家已到期時拒絕並保存對手勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store play、members、savedGame
- **意圖**：防止因拒絕落子而未提交已生效裁定
- **前置條件**：Fixture「Store 的對局」；沒有 HTTP、排程或其他寫入者。當前玩家小明最後在線 t0。三組分開重置，小華分別在 t+26 秒、t+1 秒同步，或只保留 t0。目標前唯讀核對棋局 in_progress、兩席時間及原空盤。
- **輸入**：t+30 秒由小明使用原 tokenHash、識別 45、當前 gameId、手數 1、欄 1 呼叫 OnlineRoomStore.play，now=t+30 秒。
- **觀測通道**：Store play 的拒絕結果；首讀 Store members 的 lastSeenAt、savedGame 的 moves/result/winner；不得先呼叫 sync。
- **預期輸出**：三組都拒絕落子。savedGame 首讀依次為 timeout、小華勝；in_progress、無勝方；void、無勝方。三組原棋步皆為空。
- **必須不變**：兩席 lastSeenAt，棋局識別和空盤。
- **預期 Red**：回拒絕但應有終局的分組仍為 in_progress，或暫離未到期的分組過早有勝方或被作廢。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-07 尚有資格的當前玩家落子不能重設對手逾時效果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store play、members、savedGame
- **意圖**：防止將同一合法輪次的落子當成確認在線。
- **前置條件**：Fixture「Store 錯開的活局」；沒有 HTTP、排程或其他寫入者。小明 t0、小華是當前玩家。兩局各自重置，小華分別在 t+26 秒與 t+1 秒先同步。目標前唯讀核對兩席原時間和棋局 in_progress。
- **輸入**：t+30 秒由小華用原 tokenHash、識別 45、當前 gameId、手數 2、欄 2 呼叫 OnlineRoomStore.play，now=t+30 秒。
- **觀測通道**：Store play 的拒絕結果；首讀 Store members 的 lastSeenAt、savedGame 的 moves/result/winner；不得先呼叫 sync。
- **預期輸出**：兩局都拒絕，不寫第 2 手；首讀 savedGame 在線組為 timeout、小華勝，暫離未到期組為 in_progress、無勝方。
- **必須不變**：兩席的 lastSeenAt 與原棋步。
- **預期 Red**：在線組拒絕後仍 in_progress，或暫離組變 timeout、小華勝，或小華最後在線被更新為 t+30 秒。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-08 已到期的主動離開只生效應有期限裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store leave、members、savedGame
- **意圖**：防止到期拒絕離開時漏存逾時終局
- **前置條件**：Fixture「Store 錯開的活局」；不啟動 HTTP 及排程，沒有其他寫入者。三組分開重置，小明在 t0；小華分別於 t+26 秒、t+1 秒同步或同為 t0。目標前唯讀確認 in_progress、原第 1 手及兩席。
- **輸入**：t+30 秒小明以原 tokenHash、識別 46 呼叫 OnlineRoomStore.leave，Clock 固定在 t+30 秒。
- **觀測通道**：Store leave 的拒絕結果；首讀 Store members 的 lastSeenAt、savedGame 的 moves/result/winner；不得先呼叫 sync。
- **預期輸出**：三組皆拒絕離開，首讀依次保存 timeout、小華勝；維持 in_progress、無勝方；保存 void、無勝方。
- **必須不變**：原兩席活動座位、lastSeenAt 及原棋步。
- **預期 Red**：回拒絕但應裁定的房仍 in_progress，或將到期身分釋位並改判 resignation。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-09 在線勝方離開時先保存逾時勝

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止仍具資格的主動離開覆蓋應保存的逾時勝。
- **前置條件**：Fixture「Store 錯開的活局」；不啟動 HTTP 或排程。小華於 t+26 秒用原身分同步；小明最後在線 t0。唯讀先確認還是 in_progress、原兩席與原第 1 手。
- **輸入**：在 t+30 秒由仍在線的小華用原 tokenHash、識別 46 呼叫 OnlineRoomStore.leave，設定 Clock 為 t+30 秒。無其他命令。
- **觀測通道**：leave 的回傳；在任何同步、重送或定時評估前，以獨立連線首讀 savedGame 和 members。
- **預期輸出**：離開確認；savedGame 為 timeout、小華勝；活動席只餘小明。
- **必須不變**：原棋局、原第 1 手與小明活動席及 t0 時間。
- **預期 Red**：離開成功但 savedGame 為 resignation、小明勝，或仍 in_progress；若只裁定卻漏釋位，members 仍列小華。
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### DB-10 當前玩家落子遵守五秒暫離線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止在尚未經背景評估時放行暫離對手的棋步。
- **前置條件**：Fixture「Store 錯開的活局」；隔離 Store。小明 t0；小華是當前玩家，於 t+4 秒同步，確認仍可行棋。三組分開重置。
- **輸入**：小華以原 tokenHash、識別 36、當前 gameId、手數 2、欄 2，在 t+4.999999 秒、t+5 秒、t+5.000001 秒各呼叫一次 OnlineRoomStore.play。
- **觀測通道**：play 結果；回傳後用獨立連線首讀 savedGame、members，沒有先同步或定時評估。
- **預期輸出**：第一組接受且 savedGame 恰有欄 1、欄 2 兩手；後兩組拒絕，首讀仍只一手欄 1，三組結果仍 in_progress。
- **必須不變**：原第 1 手、原房原席與兩席最後在線時間。
- **預期 Red**：恰好 t+5 秒接受第 2 手，或拒絕但已寫入該手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-11 到期者先同步不會替等待中的席位定局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止到期者同步改變對手仍有資格的等待狀態。
- **前置條件**：Fixture「Store 錯開的活局」；隔離 Store。小明 t0；小華只在 t+1 秒同步。兩局分開重置，目標前唯讀確認原在席及 in_progress。
- **輸入**：兩局都在 t+30 秒由已到期小明用原 tokenHash 同步；首讀後，第一局由小華在 t+30.5 秒同步返回，第二局由小明於 t+31 秒同步，當時兩席都到期。每次傳入該時刻的 Clock。
- **觀測通道**：每次 sync 回傳；每次回傳後先從獨立連線首讀 savedGame 和 members，再執行下一步。
- **預期輸出**：首次 sync 回 paused，首讀仍 in_progress、無勝方且小明時間維持 t0。其後第一局已保存 timeout、小華勝，小華時間為 t+30.5 秒；第二局已保存 void、無勝方，小華仍 t+1 秒。
- **必須不變**：小明最後在線 t0；原兩席識別及棋局的第 1 手。
- **預期 Red**：到期者第一次同步後已被續期，或仍有資格的對手未返回便被判輸，或第二次同步只回裁定而 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-24 主動離開判認輸並重送原收據

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、D2／savedGame
- **意圖**：防止對局離開保存錯誤勝方
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。
- **輸入**：t0 小明以識別 35 離開，等首讀保存結果後重送。另以小明 t+5 秒暫離且未到期、小華在線的獨立局使用同一動作。
- **觀測通道**：HTTP 收據、首讀 savedGame。
- **預期輸出**：兩組均得到 200 和 room=null；小華是 resignation 的唯一勝方；第二次回同收據。
- **必須不變**：原已確認棋步；首次離開確立的勝方在重送後相同。
- **預期 Red**：回成功而保存 in_progress 或勝方小明。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-25 五秒邊界拒絕仍在線者落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止玩家在對手已暫離時仍可落子
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。 小華在 t+4 秒單獨同步，仍輪小華。
- **輸入**：在不同房的 t+4.999999、t+5、t+5.000001 秒，小華先送識別 36、手數 2 欄 2、正確 gameId，再依觀測讀取。
- **觀測通道**：HTTP；首讀 Store members 的 lastSeenAt、savedGame 的 moves/result/winner；不得先呼叫 sync。 之後由小華 sync 驗證可見暫停。
- **預期輸出**：第一組 200、手數 2，首讀恰好第 1 手欄 1、第 2 手欄 2；後兩組 409 GAME_PAUSED，首讀仍只有第 1 手，後續同步顯示 paused。原落子命令在無排程時的界線行為由 DB-10 分別取證。
- **必須不變**：三組落子前已確認的第 1 手與兩席最後在線值；後兩組棋步仍只一手。
- **預期 Red**：五秒恰到仍接受第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-26 對手未滿期限時原席可以返回

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止原身分的合法重連失去棋局
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。 小華在 t+26 秒同步，取得 paused。
- **輸入**：t+29.999999 秒小明用原憑證同步。
- **觀測通道**：HTTP 快照；Store members 首讀。
- **預期輸出**：200，原小明 youMemberId、canAct=true、playing，moveCount=1，欄 1 紅棋，currentMemberId 為小華。小明 lastSeenAt 更新為這次同步時點。
- **必須不變**：小華原會員、在線時間與兩席、棋局及第 1 手。
- **預期 Red**：重連後回一個空盤或原會員被換掉。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-27 房碼不能接管原席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`、B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止僅持房碼取代原座位
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。 t+6 秒小華同步、小明暫離。
- **輸入**：小美用自己憑證、識別 37、原房碼與暱稱小明加入；再用小美憑證向原 roomId 同步。
- **觀測通道**：HTTP；Store members 與 savedGame 首讀於加入拒絕後、同步前。
- **預期輸出**：加入受拒；小美同步 403 ROOM_FORBIDDEN，不給座位或快照。
- **必須不變**：原兩席、已確認棋步及原小明在線時間。
- **預期 Red**：小美用房碼取得小明 youMemberId。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-28 到期者先讀仍等待其對手

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、D3／members
- **意圖**：防止逾期原身分讀取時偷偷續期
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。 小華於 t+1 秒最後同步。
- **輸入**：t+30 秒小明先用原憑證同步；另兩次獨立局分別讓仍有效的小華在 t+30.5 秒返回，以及 t+31 秒兩位都到期後才讀。
- **觀測通道**：每次同步回應；每次同步後立即 首讀 Store members 的 lastSeenAt、savedGame 的 moves/result/winner；不得先呼叫 sync。
- **預期輸出**：小明第一次 200、paused、canAct=false、in_progress；小華提早返回時 timeout 且小華勝；兩席到期後 void、winnerMemberId=null。
- **必須不變**：小明仍 t0；棋步及座位保持；直到小華合法返回前，小華仍 t+1 秒。
- **預期 Red**：小明第一次讀後 lastSeenAt 變成 t+30 秒，讓後續錯判。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### BE-29 到期當前玩家落子被拒且盤不變

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、D2、D3／savedGame、members
- **意圖**：防止落子拒絕回應隱藏未提交期限裁定
- **前置條件**：Fixture「對局空盤」；小明原為當前，時間 t0；小華在 t+26 秒同步。
- **輸入**：t+30 秒小明送識別 45、當前 gameId、手數 1、欄 1。
- **觀測通道**：HTTP 回應；首讀 Store members 的 lastSeenAt、savedGame 的 moves/result/winner；不得先呼叫 sync。
- **預期輸出**：403 RECONNECT_EXPIRED，首讀 timeout、小華勝、無棋步。DB-06 同前提的 Store 案例核對沒有排程時的保存。
- **必須不變**：兩席最後在線與原棋局識別。
- **預期 Red**：403 正確，但獨立首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-30 期限已決定勝負時離房不能改判

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、D2、D3／savedGame、members
- **意圖**：防止期限終局被較晚離開覆蓋
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。 小華在 t+26 秒最後同步。 t+30 秒前無已確定終局。
- **輸入**：t+30 秒小華（仍在線）送識別 46 主動離開，另一獨立房由小明（已到期）送相同操作。
- **觀測通道**：HTTP 回應；回應後立即以唯讀 savedGame、members 首讀。不先同步或重送。歸因另見 DB-08、DB-09。
- **預期輸出**：兩房都保存 timeout、小華勝；在線小華送出時 200、room 為 null，活動席只餘小明。到期小明送出時 403 RECONNECT_EXPIRED，兩席維持。
- **必須不變**：兩組原第 1 棋步與小明 t0；拒絕組小華最後在線亦維持 t+26 秒。
- **預期 Red**：合法離房把結果變成 resignation 或過期者釋位。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-31 期限後發訊遭拒也須保存終局

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、D2、D3／savedGame、members
- **意圖**：防止發訊遭拒時漏存已到期的終局
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。 分開三局，小華最後在線依序為 t+26、t+1、t0。
- **輸入**：t+30 秒小明向三間對應房送識別 47、`messageText="你好"`。
- **觀測通道**：HTTP 拒絕；每組回應後立即用 Store savedGame、members 首讀；沒有先同步。前兩組小華仍在重連期內，由小華唯讀 GET。第三組兩席都過期，只核對拒絕、棋局及在線時間。
- **預期輸出**：三組皆 403 RECONNECT_EXPIRED。首讀依次是 timeout、小華勝；in_progress、無勝方；void、無勝方。可合法 GET 的分組仍是原空清單。
- **必須不變**：兩席最後在線、原棋步及可合法唯讀的原訊息清單。
- **預期 Red**：拒絕正確，但原應 timeout 或 void 的房首讀是 in_progress。沒有排程先保存時才可將此差異歸於發訊。
- **需求依據**：FR-010、FR-013、US2-4

#### BE-32 在線原席發訊時保存對手逾時勝

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST、GET `/api/online/rooms/{roomId}/messages`、savedGame、members
- **意圖**：防止仍具發訊資格的玩家收到成功回應，但未保存已生效的對手逾時勝。
- **前置條件**：Fixture「已一步的活局」；小明 t0，小華在 t+26 秒用原身分同步後停止額外請求。首讀確認此前無終局且訊息清單為空。使用環境「時間」。
- **輸入**：t+30 秒小華用原 Bearer 送 operationId 48、messageText="我還在"。
- **觀測通道**：HTTP POST 回應，立即由獨立連線首讀 savedGame 和 members，最後小華唯讀 GET。沒有先同步。
- **預期輸出**：200；原房保存 timeout、小華勝，GET 依序只有小華的原文字，序號 1。
- **必須不變**：原第 1 手、原兩席與最後在線時間。
- **預期 Red**：200 且訊息存在，但首讀棋局仍 in_progress。若排程先寫，這項反例可能被掩蓋。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-33 在線當前玩家落子不能越過對手到期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、savedGame、members
- **意圖**：防止仍在線的合法輪次掩蓋已經生效的期限裁定。
- **前置條件**：Fixture「已一步的活局」；小明 t0，仍輪小華。小華在 t+26 秒用自己的原憑證同步，其後停止額外請求。目標前唯讀確認 in_progress 及原第 1 手。
- **輸入**：t+30 秒小華以原 Bearer 送 operationId 49、正確 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：HTTP 回應；回應後立即用獨立連線首讀 savedGame、members。不先同步；獨立交易驗證見 DB-07。
- **預期輸出**：409 GAME_FINISHED；已保存 timeout、小華勝，棋步恰好為第 1 手欄 1。
- **必須不變**：原兩席、原棋局與最後在線時間。
- **預期 Red**：接受第 2 手，或 HTTP 已拒絕但首讀還是 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-34 已確認終局跨重啟不覆蓋

- **類型**：TDD Slice
- **介面／seam**：B3／同步，D2、D3／savedGame、members
- **意圖**：防止重啟後同步重算已確認終局
- **前置條件**：Fixture「直連四終局」，先首讀保存的 7 手與小明連四；保留同一 MySQL 及原憑證。
- **輸入**：重啟 HTTP 並前進至 t+31 秒，小明同步。
- **觀測通道**：重新啟動後同步前的 Store savedGame；HTTP 回應；首讀 Store savedGame。
- **預期輸出**：首讀和回應都保持小明連四、原 gameId 及同一 7 手，winnerMemberId 為小明。
- **必須不變**：原終局、房間、座位及棋步。
- **預期 Red**：重啟後的同步把連四改成 void。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### FE-05 從暫停恢復原座並裁定另一個逾時對局

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／雙頁斷線、重整與續局
- **意圖**：防止暫離後不能原位續局
- **前置條件**：Fixture「已一步的雙頁」；每支分支在新房開始，環境「時間」。
- **輸入**：
  1. 從 t0 隔離小明的連線，維持小華前景與同步至 t+5 秒；小華嘗試第 2 欄。
  2. 在 t+29 秒恢復小明連線並重整原頁。
  3. 用另一個新建且同樣已一步的房，隔離小華至 t+30 秒；小明保持前景。
  4. 再次開獨立的已一步房，隔離兩頁至 t+30 秒，再以原頁返回。
- **觀測通道**：小華與小明的房碼、座位、棋盤、手數、回合、欄可用與裁定文字。
- **預期輸出**：
  1. 小華顯示「等待重連」，保留第 1 手並禁止第 2 欄。
  2. 小明取得原房、原紅席；兩頁手數 1、欄 1 紅棋，輪小華且只有她可下。
  3. 小明顯示「小明獲勝。對手重連已逾時」，各欄停用。
  4. 顯示「對局作廢。雙方重連均已逾時」，原棋步留在盤上。
- **必須不變**：每個獨立房原已確認的第 1 手及原房座識別。
- **預期 Red**：重整變空盤或顯示房外頁面。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-06 主動認輸時對手看見終局

- **類型**：TDD Slice
- **介面／seam**：F2、F3／離開確認和終局
- **意圖**：防止主動離開後對手仍能下棋
- **前置條件**：Fixture「已一步的雙頁」。
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華畫面及欄位。
- **預期輸出**：小華顯示「小華獲勝。小明已認輸」，欄按鈕皆停用。
- **必須不變**：第 1 手仍在欄 1 底格。
- **預期 Red**：小華仍顯示可下棋。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：FE-07 以兩個房內頁面與一個房外頁面驗原順序及重整後保留。

#### BE-35 合法訊息保存發送者與純文字

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法訊息寫成不同的發送者或內容
- **前置條件**：Fixture「已一步的活局」；時間 t0。
- **輸入**：小明送識別 21、`messageText="你好"`；小華用自己憑證讀訊息。
- **觀測通道**：POST 收據、唯讀 GET；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：200；序號 1、暱稱小明、senderMemberId 是小明，內容「你好」；清單恰好此筆。
- **必須不變**：原棋盤、回合、手數與結果。
- **預期 Red**：GET 的暱稱是小華或清單為空。
- **需求依據**：FR-012、FR-015、US3-1

#### BE-36 回應遺失再送保留一次訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一操作重送多增訊息
- **前置條件**：Fixture「已有一句話」。
- **輸入**：小華同時兩次送識別 22、`messageText="換你了"`；其中一份回應視為遺失，再用相同資料重送。
- **觀測通道**：各次收據及唯讀 GET。
- **預期輸出**：全部 200，同一 sequenceNumber=2；清單依次只有小明「你好」、小華「換你了」。
- **必須不變**：原第一則文字、順序與發送者。
- **預期 Red**：第三次送出後額外有序號 3。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-37 房外讀取被拒

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止只持房碼的訪客讀出既有訊息。
- **前置條件**：Fixture「已有一句話」；小美只持房碼，沒有原會員的憑證。
- **輸入**：小美用自己憑證讀既有房的訊息。
- **觀測通道**：房外 HTTP 回應；小華獨立 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；回應不包含原訊息。
- **必須不變**：小華仍只讀到小明「你好」序號 1。
- **預期 Red**：房外回應含小明的「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-38 房外傳送被拒

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止只持房碼的訪客新增訊息。
- **前置條件**：Fixture「已有一句話」；小美只持房碼，沒有原會員的憑證。
- **輸入**：小美用自己憑證送識別 24、messageText="偷看"。
- **觀測通道**：房外 HTTP 回應；小華獨立 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；回應不包含原訊息。
- **必須不變**：小華仍只讀到小明「你好」序號 1。
- **預期 Red**：合法小華 GET 時看到小美送出的「偷看」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-39 純空白訊息拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白成為已保存訊息
- **前置條件**：Fixture「已有一句話」。
- **輸入**：小華送識別 24、messageText 為兩個空格。
- **觀測通道**：HTTP；由小華唯讀 GET。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：只有原訊息「你好」，順序與發送者相同。
- **預期 Red**：200 或 GET 多一則空白。
- **需求依據**：FR-013、US3-2

#### BE-40 依 Unicode 碼位應用 100 字上限

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止把 100 碼位以 UTF-16 代理對誤算
- **前置條件**：Fixture「已有一句話」；每組重置。
- **輸入**：小華以識別 24 各送 99、100、101 個「😀」。
- **觀測通道**：HTTP、訊息收據及 GET。
- **預期輸出**：99、100 皆 200，保存原碼位數；101 為 400 MESSAGE_TOO_LONG，沒有新增。
- **必須不變**：原訊息「你好」及序號 1。
- **預期 Red**：恰好 100 字就回 MESSAGE_TOO_LONG。
- **需求依據**：FR-013、US3-2

#### BE-41 發訊不延後暫離及逾時期限

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、members
- **意圖**：防止成功發訊被當成重連
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。 小明 t0、小華 t+4 秒同步。
- **輸入**：t+6 秒小明用原憑證送識別 24、messageText="我還在"；此時小明暫離未到期。
- **觀測通道**：HTTP；首讀 Store members 與 savedGame，再由小華唯讀 GET。
- **預期輸出**：200；訊息原樣可讀；小明 lastSeenAt 仍 t0，原棋步及輪次保留。
- **必須不變**：兩席最後在線、原棋步及輪次。
- **預期 Red**：小明最後在線被加到 t+6 秒。
- **需求依據**：FR-010、FR-012、US3-1

#### BE-42 重啟後恢復棋局與訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／sync、GET、savedGame
- **意圖**：防止只恢復棋盤卻遺失訊息
- **前置條件**：Fixture「已有一句話」；小華再送識別 22、messageText="換你了"；時間固定 t0，保留同一 MySQL。
- **輸入**：t+2 秒重啟 HTTP，小明透過原身分讀訊息再同步。
- **觀測通道**：GET 回應；sync 快照；重啟後首讀 savedGame。
- **預期輸出**：GET 仍依序兩則；sync 是同一 roomId、youMemberId、欄 1 紅棋及 moveCount=1、currentMemberId 小華，兩則訊息一致。
- **必須不變**：會員、房間、已保存棋步與訊息順序。
- **預期 Red**：棋盤恢復但 GET 為空。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### FE-07 兩個房內頁面和一個房外頁面的聊天流程

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天室與原頁重整
- **意圖**：防止房內對話在跨頁、原席重整及房外存取流程中失去一致性或揭露權限。
- **前置條件**：Fixture「已一步的雙頁」；小美以獨立情境進線上入口，持有房碼。
- **輸入**：
  1. 小明在聊天室輸入「你好」並傳送。
  2. 小華在聊天室輸入「換你了」並傳送。
  3. 重整小明原分頁。
  4. 小美在外頁只有原房碼時嘗試進入房間與讀取房內聊天。
- **觀測通道**：原雙頁的聊天與棋局、房外頁面與拒絕回應。
- **預期輸出**：
  1. 兩位房內頁面都看到發訊者小明與唯一一句「你好」。
  2. 兩頁皆依序看見小明「你好」、小華「換你了」。
  3. 小明原席與兩則訊息順序相同，棋盤欄 1 紅、手數 1、輪小華。
  4. 小美房外頁面 0 則，不顯示房內聊天，雙方既有內容仍在。
- **必須不變**：原第 1 棋、回合、席位與已顯示的先前訊息順序。
- **預期 Red**：重整後訊息逆序，或房外可見原訊息。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-08 標記內容以純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／發訊和對手畫面
- **意圖**：防止文字被當成標記渲染
- **前置條件**：Fixture「已一步的雙頁」。
- **輸入**：小明輸入並傳送 `<b>將軍</b>`。
- **觀測通道**：小華可見的文字及聊天內容 DOM。
- **預期輸出**：看到作者小明及原樣字串 `<b>將軍</b>`；內容中沒有由訊息新增的 b 元素。
- **必須不變**：棋步與回合。
- **預期 Red**：只看見粗體「將軍」，看不到標記字元。
- **需求依據**：FR-014、US3-3

#### FE-09 聊天室顯示各項字數拒絕

- **類型**：TDD Slice
- **介面／seam**：F4／輸入及訊息清單
- **意圖**：防止介面把非法訊息當成送出成功
- **前置條件**：Fixture「已一步的雙頁」，兩分支從空訊息清單開始。
- **輸入**：小華分別送兩個空格、101 個「好」。
- **觀測通道**：聊天室提示、草稿及兩頁清單。
- **預期輸出**：前者顯示「請輸入訊息」，後者顯示「訊息最多 100 字」，都留草稿且不出現在兩頁清單。
- **必須不變**：既有訊息清單。
- **預期 Red**：清單顯示 101 字已傳送。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 正常本機雙頁 2 秒內新步及回合 | NFR 驗證 | NV-01 | 量測多場的本機雙頁同步，每場必須通過門檻。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-03、BE-04、BE-20、BE-23 |
| FR-003 | US1 | DB-02、BE-05、FE-01 |
| FR-004 | US1 | BE-06、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-03、BE-06、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、FE-01、DB-06、DB-07、DB-10、BE-25、BE-29、BE-33 |
| FR-006 | US1 | BE-15、BE-16、BE-17、BE-18、BE-19、FE-01 |
| FR-007 | US1 | BE-22、BE-23 |
| FR-008 | US2 | DB-08、DB-09、BE-24、BE-30、FE-06 |
| FR-009 | US2 | DB-10、BE-25、BE-28、FE-05 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、BE-25、BE-26、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、FE-05、BE-41 |
| FR-011 | US2、US3 | DB-05、BE-26、BE-27、BE-34、FE-05、BE-42 |
| FR-012 | US2、US3 | BE-32、BE-35、BE-36、BE-41、BE-42、FE-07 |
| FR-013 | US2、US3 | BE-31、BE-37、BE-38、BE-39、BE-40、FE-07、FE-09 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-05、DB-09、DB-11、BE-26、BE-28、BE-32、BE-34、FE-05、BE-35、BE-36、BE-42、FE-07 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-01、BE-02、BE-05、BE-13、BE-14、BE-20、BE-21、BE-24、BE-27、BE-36、BE-38 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | DB-03、BE-14 |
| SC-004 | US3 | BE-42、FE-07 |
| SC-005 | US3 | BE-37、FE-07 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-04、BE-20 |
| US1-3 | US1 | BE-05、FE-01 |
| US1-4 | US1 | BE-06、FE-01、FE-02 |
| US1-5 | US1 | BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13 |
| US1-6 | US1 | BE-15、BE-16、BE-17、BE-18、BE-19、FE-01 |
| US1-7 | US1 | BE-22、BE-23 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | BE-24、FE-06 |
| US2-2 | US2 | DB-10、BE-25、FE-05 |
| US2-3 | US2 | DB-05、BE-26、BE-27、BE-34、FE-05 |
| US2-4 | US2 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-11、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、FE-05 |
| US3-1 | US3 | BE-35、BE-36、BE-41、BE-42、FE-07 |
| US3-2 | US3 | BE-37、BE-38、BE-39、BE-40、FE-07、FE-09 |
| US3-3 | US3 | FE-08 |

- FR-002、FR-007、FR-016 的精確准入錯誤／收據／並行、FR-005 的非法手數與越界，及 SC-003 的落子去重以後端及持久化測試取證。瀏覽器一般停用不合法的控制，也不能可靠閱讀原收據。
- NFR-001、SC-002 由前端端到端測試量測，後端單獨不能觀測對方首次顯示。FR-014、FR-017、FR-018 的文字渲染、既有入口與實際樣式只由畫面驗證。其他只在前端的個別情境也需要實際介面才能觀測。

## 風險與未涵蓋

- **期限歸因**：HTTP sync 與定時評估會保存期限結果。單獨看到最終 timeout、void 或 paused 不能證明原落子、離房或訊息回應前已保存。使用 Store 的已知唯讀取證，並由獨立 Store 執行可確認的對等交易；HTTP 保留認證與回應驗證。實際排程停用、屏障或來源標記尚無驗證。依 specs/001-connect-four-online/research.md §3–4。
- **聊天交易邊界**：研究沒有公開的發訊 Service／Store 宣告。GET messages 可證明訊息清單、不能讀出裁定，且不能替發訊觸發。沒有已證實的隔離 HTTP 環境時，確認逾期發訊拒絕與訊息不增；對發訊唯一歸因的保存裁定保留未涵蓋。雙方都到期而無法合法唯讀訊息時，僅取證拒絕、期限結果與原棋步；未證明該分支的訊息表內容。依 specs/001-connect-four-online/contracts/openapi.yaml `sendMessage`、`listMessages`。
- **狀態觀測限制**：唯讀 members 回傳席位與在線時間，savedGame 回傳棋步與結果；兩者沒有 room.status，且 members 看不到已釋出的席位在線時間。若仍應等待，只能以沒有終局、沒有續期及原憑證同步可見 paused 分別取證。後續同步能補寫 paused，無法僅據它認定先前操作自己已提交 paused。
- **參考宣告與合約**：HTTP 欄位依最新合約。Store 的授權摘要、實際鎖房、錯誤映射和資料提交要由待建測試驗證。已有 MySQL 容器與業務時鐘入口參考；能否啟動隔離 Store 且成功遷移一併驗證。沒有額外推定可用的公開訊息 Store 方法。
- **既有模式與文案**：目前研究只支持同機輪替、人機合法回手的規則。沒有既有 AI 精確選欄或策略的可執行證據。HTTP 錯誤 message 欄僅要求可讀，案例只比狀態碼、code 或 UI 文件提供的文字。大於一種拒絕條件時不鎖定未定的代碼優先順序。
- **故障與精密時序**：有交易回滾設計；沒有可確認的公開中斷／追蹤入口來逐一鎖定寫入與收據提交之間的失敗點。重送與首讀可抓多寫、漏寫，未證明寫入中間失敗的各種回滾交錯。
