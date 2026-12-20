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

- 直接 Store 與 HTTP 案例先建立公開行為。建立 Fixture 時透過更早案例已驗證的公開入口；資料的唯讀觀測依研究摘錄。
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

D4 透過 HTTP 公開讀寫及重啟驗保存。具名的 D1～D3 Store 函式保持直接測試；D4 研究無獨立訊息 Store 宣告。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

合約端點依 specs/001-connect-four-online/contracts/openapi.yaml；公開 Java 方法及控制能力依 specs/001-connect-four-online/research.md §2–4 和其參考宣告。這些入口按各案例排程完成後可用。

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

### 期限反查與公開候選

判定依 specs/001-connect-four-online/spec.md FR-008～FR-011、specs/001-connect-four-online/contracts/openapi.yaml info.description 與各操作、specs/001-connect-four-online/plan.md B3、specs/001-connect-four-online/research.md §2–4。只有同步能續期。各合法期限命令與定時評估都可能補寫期限結果。對受干擾的 HTTP 案例先取消其他客戶端的同步，返回後直接讀同一資料庫的 Store members、moves、savedGame。GET messages 也只讀，但不回傳棋局或期限。Store 的底層讀取使用 SELECT。下面證據範圍依實際可隔離的候選決定。

| 情境與保留舊斷言可見的錯誤 | 候選比較與選用 |
| --- | --- |
| 5 秒時，小華仍在線且輪到她。落子被拒，但暫停是稍後同步或排程補寫。 | HTTP move、Service play、Store play 保留原憑證或摘要、手數與欄位。Store 可獨立運行，但 members/savedGame 不回傳持久化的 room.status。Domain play/evaluate 只算狀態。sync/assessRooms 可先寫 paused；另一次有效離房可判認輸，不能代替目標落子。BE-25 的 5 秒前、等於及後仍驗 HTTP 拒絕、原盤與畫面可見的 paused；後續同步的 paused 不證明當初落子已提交。 |
| 小明 30 秒前或到期時以原憑證返回，小華在線。錯誤依舊回正確快照但偷偷續期，或由排程補寫終局。 | HTTP sync、Service sync、Store sync 可執行同一身分的返回。Store 可單獨執行並唯讀核對。Domain checkIn/evaluate 缺身分授權與持久化。assessRooms 以及期限後的落子、離房、發訊可先裁定，不能續期。DB-05 即刻讀 members、savedGame，能區分續期和終局；BE-26 保留原 HTTP 連線與身份。 |
| 小明到期先同步，小華尚可重連但離線。若錯誤續期、提前裁定，甚至只在對手同步後補寫，最終畫面都可能看似合理。 | HTTP/Service/Store sync 維持小明角色。小華的有效 sync 會令等待轉為 timeout 勝，是不同角色；assessRooms 可判等待或在兩席都到期時作廢，但不能讓小華返回。其他期限命令也可寫結果，不能續期。DB-10 獨立執行小明先讀、小華再返回；首讀各自可見回傳和保存，第三種雙方到期由 DB-04 驗獨立評估、BE-28 保留 HTTP。沒有從 savedGame 推定 paused 已提交。 |
| 已過期且輪到的小明送正常棋步，拒絕但漏存 timeout 或 void。 | HTTP move、Service play、Store play 都使用原玩家、房與回合。OnlineRoom.play/evaluate/finish 沒有 API 授權與提交；Store addMove 只有棋局、手數及欄，不能驗期限。sync、assessRooms 與其他期限命令可補寫結果而無原棋步；唯讀方法只取證。DB-06 讓小華依序為在線、尚可重連但離線、已到期，隔離首讀辨識結果。BE-29 保留 HTTP 的拒絕與可見保存。 |
| 小華在線且輪到她，但對手小明到期。只為逾期發起者執行裁定的錯誤仍可在 DB-06 通過。 | HTTP move、Service play、Store play 可維持不同的有效發起者。Domain play/evaluate、Store addMove 不含該房的授權與完整交易。背景評估或同步可先寫 timeout、另一次期限命令也可先寫；只讀入口不能提交。DB-07 選隔離 Store；BE-33 保留同角色的 HTTP 請求。 |
| 到期者小明離開。拒絕正確但少了應保存結果，或錯誤釋出席位。 | HTTP/Service/Store leave 能維持原身分。Domain resign/finish 無期限授權與保存。其他期限命令、同步、評估可寫勝負但不能驗拒絕離開與活動席。DB-08 保留三種對手資格並首讀；BE-30 保留 403。 |
| 小華在線、對手小明已到期。若先由排程補寫，小華的合法離房看似正確，卻可能在隔離時被誤判認輸。 | HTTP/Service/Store leave 保留小華原身分和釋席。Domain resign/finish 只能改棋局運算；已到期者的 DB-08 發起資格不同。sync/assessRooms／其他期限命令可先保存 timeout，但不執行小華釋位。DB-09 用直接 Store 同時取證勝方與釋席，BE-30 保留 HTTP。 |
| 小明已到期時發訊。HTTP 403 且不新增，終局卻由排程或之後的同步補寫。 | 只有 HTTP sendMessage 有合約上的發訊身分、內容與交易。已知 Service、Store、領域沒有等價入口。sync、assessRooms、落子及離開可處理期限但沒有發訊授權或結果；GET messages、members、savedGame 只取證。BE-31 保留三種對手資格下的拒絕、時間、清單及可見終局；仍無法歸因排程與發訊，也無讀出持久化 paused 的入口。 |
| 未過期的暫離者發訊（BE-40），或有權成員成功落子。命令偷偷延期，之後正常同步掩蓋副作用。 | HTTP sendMessage、play 各維持原操作。同步可更新時間，必須延到首讀後。assessRooms 不更新在線。members 先取證，savedGame 比棋步；BE-06 與 BE-40 首讀若時間已更新便失敗。 |
| 只依請求處理，定時評估沒有保存；或已確認終局重啟後被改寫。 | 排程呼叫 assessRooms，以直接 Store 呼叫可同時控制時鐘與寫入者。Service 排程接線與啟用未證實。同步與其他期限命令可能先寫相同結果；領域 evaluate 無保存。DB-04 的首讀隔離背景工作；BE-32 在重啟後、原席同步前先唯讀核對終局。FE-06 保留頁面旅程。 |

### 其他受保護結果反查

| 最小反例 | 斷言或限制 |
| --- | --- |
| 准入或準備回應正確但多寫席位、提前開局或另開一局。 | DB-01、BE-03、BE-20 先讀活動席。DB-02、BE-05 各步首讀 savedGame。額外建立無人使用的孤房而原收據仍正確，缺公開房間枚舉。 |
| 回應棋步或勝方正確但漏存，或只在重送時補存。 | DB-03 首次完成後立即讀保存；BE-06、BE-14～BE-19 對照保存與回應，BE-07～BE-13 逐案檢查拒絕的副作用；FE-01 斷言雙頁鎖盤。 |
| 先釋位、在新人入房時才清除舊準備；最後一席離開後仍能加入。 | BE-22 在新人加入前先讀 ready，BE-23 嘗試舊碼。 |
| 畫面被陳舊或其他房間回應短暫蓋過，下一次同步才修回。 | FE-02 於交付後觀察首次渲染，再放行後續同步。 |
| 發訊回應有收據但只在重送時才寫入，或房外錯誤仍帶私房內容。 | BE-35 在重送前以唯讀 GET 取證；BE-36、BE-37 讀完整房外回應和原房內資料。 |
| 標記被渲染或對手頁面過了門檻才更新。 | FE-09 斷言原字串及元素，FE-05 記錄首次完整顯示。 |

## 測試資料與環境

### 環境

- **隔離**：後端每案新建空的 MySQL 8.4 `connect_four_test` 並執行資料遷移；前端每案以新房、新分頁情境及新憑證建立。服務重啟案例保留該案同一 MySQL。先確認參考環境能完成遷移後才執行 Store 案例。依 specs/001-connect-four-online/research.md §3–4 及 specs/001-connect-four-online/data/data-model.dbml。
- **直接 Store 隔離**：使用每案獨立連線來源。若由 HTTP 啟動完成遷移，先關閉該 context，再建立 Fixture。由建立前提到首次讀取期間沒有 HTTP context、排程、其他客戶端。目標若為 assessRooms，只同步呼叫該一次。來源為 specs/001-connect-four-online/research.md §3–4 和 reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java。此環境待建。HTTP 參考啟動使用 online profile，尚無可證實的排程停用或寫入來源觀測。
- **瀏覽器**：Chromium，兩個或三個獨立 BrowserContext，瀏覽器驗收使用 5194、8194；研究的 Java HTTP 測試參考環境可分配隔離後端埠；延遲驗證期間各方前景連線，沒有額外的網路延遲。僅在陳舊回應分支控制交付順序。
- **時間**：t0 為 2026-12-13T00:00:00Z，依案例單調移至記錄的相對秒數。MySQL 在線時間使用 UTC 微秒。鎖定未指定的時鐘前進，除表列的操作外不續期。Store 案例沒有 HTTP context，故沒有 HTTP 同步或排程；HTTP 案例的排程仍可能在時鐘推進後先觸發。依 specs/001-connect-four-online/research.md §3–4、specs/001-connect-four-online/data/data-model.dbml D3，以及 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java`。
- **先手**：通常注入小明為先手。準備分支依兩個控制值分開驗證小明、小華先手。參考環境只提供固定首席，目前要由待建測試接線提供第二種先手。隨機房碼、資料庫或服務產生的識別一律取自原成功回應。
- **身分**：小明、小華、小美輸入獨立分頁生成的高熵不透明憑證。HTTP 以各自憑證的 Bearer header 送出；認證案例從服務的原回應取 roomId、gameId 及會員識別。此計畫中的 operationId NN 指 UUID `00000000-0000-4000-8000-0000000000NN`，NN 為表列的兩位十進位字元；棋局識別 90 是格式合法、未在該房建立的棋局 UUID。
- **Store 值**：以測試方提供的識別 71、72、73 作為 STORE1 房、主持人小明、第二席小華的 UUID；小明及小華使用由各自測試憑證產生的摘要，重送使用原摘要，requestHash 取同一標準化請求內容。固定 t0 與首席。Store 回傳的 gameId 取自原準備回傳。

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
| Store 的對局 | 房碼 STORE1，小明紅、小華黃，小明先手，時間 t0 | 由公開 registerRoom、joinRoom、ready 依環境 Store 值分別建房、入房與準備（識別 01～04）。 | US1 DB-02 之後 |
| Store 錯開的活局 | 小明已落欄 1，兩席在 t0 | 用「Store 的對局」，小明呼叫 Store play 手數 1、欄 1、識別 05。 | US1 DB-03 之後 |
| 已有一句話 | 小明「你好」序號 1，盤面仍為「已一步的活局」 | 用「已一步的活局」，小明用 `POST /api/online/rooms/{roomId}/messages` 送 `messageText="你好"`，識別 21。 | US3 BE-34 之後 |

欄由左數，列由底數；rowNumber 1 是最底。相對期限以案例固定 t0 算，30 秒含等於。首席交替落於奇數手，次席交替落於偶數手。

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
- 「任何一個」「各」逐個比對列出的分組，不合併成總數。畫面可見與停用同時以外顯文字及可操作狀態核對。字數以 Unicode 碼位計。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-010、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證

#### DB-01 原建房收據只分配一次

- **類型**：TDD Slice
- **介面／seam**：D1／Store registerRoom、members
- **意圖**：防止同一建房重送又分一席
- **前置條件**：環境「Store 值」及「隔離」。
- **輸入**：小明以環境「Store 值」的 UUID 71、72、STORE1、小明、原 tokenHash、識別 01、對應 requestHash 和 t0 呼叫 registerRoom，然後完全相同重送。
- **觀測通道**：兩次 Admission；members(房間識別)。
- **預期輸出**：兩次房間及成員識別相同；members 恰好小明一席。
- **必須不變**：重送前確認的房間及會員相同。
- **預期 Red**：回第二組識別或 members 多一席。
- **需求依據**：FR-001、FR-015、FR-016

#### DB-02 第二席準備只保存一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store joinRoom、ready、savedGame
- **意圖**：防止重送第二次準備覆蓋已確認棋局
- **前置條件**：環境「Store 值」及「隔離」。
- **輸入**：依 Store 值建房並加入小華；小明、小華用識別 03、04 準備。小華重送 04。
- **觀測通道**：joinRoom、ready 回傳，先唯讀 members 確認小華加入，比較各次獨立 savedGame。
- **預期輸出**：joinRoom 回小華原席，members 恰有兩席。首席準備後 savedGame 無值。第二席準備與重送回同一局且無棋步，小明先手。
- **必須不變**：重送前確認的棋局識別、先手及收據相同。
- **預期 Red**：第二次準備重送後棋局識別換掉。
- **需求依據**：FR-003、FR-015、FR-016

#### DB-03 同手收據與棋步一併提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store play、moves、savedGame
- **意圖**：防止同一請求出現第二筆已提交棋步
- **前置條件**：Fixture「Store 的對局」。
- **輸入**：小明以同一房間、原摘要、棋局、識別 05、手數 1、欄 1、t0 提交一次，觀測後重送。另開一個重置房讓兩次重疊提交。
- **觀測通道**：play 回傳；首次完成和重送後各唯讀 savedGame、moves。重疊組等兩次返回後先唯讀。各組皆不呼叫 sync。
- **預期輸出**：首次完成即已保存恰好第 1 手欄 1。重送與重疊組收據保持原手，所有首讀都只有原手、同棋局且 in_progress。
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
- **觀測通道**：每手的 HTTP room.game、receipt.move；立即唯讀 savedGame 後才送下一手。兩步之後另讀 members。
- **預期輸出**：兩步均 200。各自首讀依序保存恰好第 1 手、恰好第 1 至 2 手。rowNumber 依序 1、2，moveCount 依序 1、2，當前會員依序小華、小明；紅在最底列、黃在第二列。
- **必須不變**：棋局識別、第二手之前已確認的第一顆棋、兩席最後在線時間。
- **預期 Red**：第二手 rowNumber=1，或盤覆蓋原棋。
- **需求依據**：FR-004、FR-005、FR-010、US1-4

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
- **預期輸出**：收到 409 GAME_FINISHED。
- **必須不變**：原棋盤、手數、當前玩家及結果。 保存棋步欄序與勝方相同。
- **預期 Red**：HTTP 接受非法請求或 savedGame 顯示改動。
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
- **前置條件**：Fixture「對局空盤」。
- **輸入**：小明重疊送兩次識別 31、當前 gameId、手數 1 欄 1，等待兩個回應。
- **觀測通道**：兩次 HTTP 回應；同一 MySQL 的 `OnlineRoomStore.savedGame`／`moves` 首讀；沒有先同步。
- **預期輸出**：兩次 200 且原棋步收據相同，最後回應盤上只有 (欄 1, 列 1) 紅棋，手數 1、輪小華。首讀 savedGame 只有第 1 手欄 1。
- **必須不變**：棋局與先手識別。
- **預期 Red**：盤增至兩顆，或重送回 STALE_TURN。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-15 橫向正確裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫向的末手被錯誤裁定
- **前置條件**：Fixture「對局空盤」。 以小明先手交替從手數 1 送欄序 [1, 1, 2, 2, 3, 3]，前置棋步的操作識別為手數加 10（11 起），末手固定 62。
- **輸入**：小明送識別 62、手數 7 欄 4、當前 gameId。
- **觀測通道**：前一手、末手 room.game；末手回應後立即唯讀 savedGame。
- **預期輸出**：前一手 in_progress；末手 200、connect_four、小明勝、moveCount=7、currentMemberId 與 turnNumber 均為 null。savedGame 的結果、勝方和棋步欄序與確認結果一致。
- **必須不變**：既有棋子位置、棋局識別。
- **預期 Red**：末手仍 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-16 正斜正確裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止正斜的末手被錯誤裁定
- **前置條件**：Fixture「對局空盤」。 以小明先手交替從手數 1 送欄序 [4, 1, 3, 4, 2, 2, 3, 3, 4]，前置棋步的操作識別為手數加 10（11 起），末手固定 62。
- **輸入**：小華送識別 62、手數 10 欄 4、當前 gameId。
- **觀測通道**：前一手、末手 room.game；末手回應後立即唯讀 savedGame。
- **預期輸出**：前一手 in_progress；末手 200、connect_four、小華勝、moveCount=10、currentMemberId 與 turnNumber 均為 null。savedGame 的結果、勝方及棋步欄序與確認結果一致。
- **必須不變**：既有棋子位置、棋局識別。
- **預期 Red**：末手仍 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-17 反斜正確裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止反斜的末手被錯誤裁定
- **前置條件**：Fixture「對局空盤」。 以小明先手交替從手數 1 送欄序 [3, 1, 3, 1, 6, 1, 1, 2, 4, 2]，前置棋步的操作識別為手數加 10（11 起），末手固定 62。
- **輸入**：小明送識別 62、手數 11 欄 2、當前 gameId。
- **觀測通道**：前一手、末手 room.game；末手回應後立即唯讀 savedGame。
- **預期輸出**：前一手 in_progress；末手 200、connect_four、小明勝、moveCount=11、currentMemberId 與 turnNumber 均為 null。savedGame 的結果、勝方及棋步欄序與確認結果一致。
- **必須不變**：既有棋子位置、棋局識別。
- **預期 Red**：末手仍 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-18 滿盤和局正確裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤和局的末手被錯誤裁定
- **前置條件**：Fixture「對局空盤」。 以小明先手交替從手數 1 送欄序 [6, 2, 1, 4, 1, 2, 6, 1, 2, 2, 6, 4, 3, 3, 3, 5, 5, 5, 3, 4, 4, 3, 5, 4, 1, 7, 2, 6, 3, 7, 2, 7, 5, 5, 1, 6, 4, 6, 7, 1, 7]，前置棋步的操作識別為手數加 10（11 起），末手固定 62。
- **輸入**：小華送識別 62、手數 42 欄 7、當前 gameId。
- **觀測通道**：前一手、末手 room.game；末手回應後立即唯讀 savedGame。
- **預期輸出**：前一手 in_progress；末手 200、draw、winnerMemberId=null、moveCount=42、currentMemberId 與 turnNumber 均為 null。savedGame 的結果、勝方及棋步欄序與確認結果一致。
- **必須不變**：既有棋子位置、棋局識別。
- **預期 Red**：末手仍 in_progress 或判成另一結果。
- **需求依據**：FR-006、US1-6

#### BE-19 最後一格連四正確裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止最後一格連四的末手被錯誤裁定
- **前置條件**：Fixture「對局空盤」。 以小明先手交替從手數 1 送欄序 [4, 6, 7, 4, 5, 4, 3, 6, 1, 2, 5, 6, 5, 5, 7, 4, 5, 5, 1, 7, 7, 2, 3, 1, 3, 7, 6, 3, 6, 2, 7, 3, 2, 3, 1, 2, 1, 6, 4, 2, 1]，前置棋步的操作識別為手數加 10（11 起），末手固定 62。
- **輸入**：小華送識別 62、手數 42 欄 4、當前 gameId。
- **觀測通道**：前一手、末手 room.game；末手回應後立即唯讀 savedGame。
- **預期輸出**：前一手 in_progress；末手 200、connect_four、小華勝、moveCount=42、currentMemberId 與 turnNumber 均為 null。savedGame 的結果、勝方及棋步欄序與確認結果一致。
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
- **預期輸出**：小華收到 200；首讀小明 ready=false、活動席只餘小明；小美收到 201，game=null。
- **必須不變**：小明原會員與房碼。
- **預期 Red**：小明 ready=true 或無法補位。
- **需求依據**：FR-007、US1-7

#### BE-23 最後一人離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`，B1／`POST /api/online/rooms/join`
- **意圖**：防止空房仍能加入
- **前置條件**：Fixture「新房 A」。
- **輸入**：小明以識別 33 離開，另由小美用識別 34 嘗試加入 A。
- **觀測通道**：離開回應後先唯讀 members，再送小美的加入；觀察兩次 HTTP 回應。
- **預期輸出**：離開 200，活動席為空；加入 404 ROOM_NOT_FOUND。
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
- **意圖**：防止低版本或別房高版本覆蓋目前盤
- **前置條件**：Fixture「已一步的雙頁」。保留同房只包含第 1 手的有效舊回應。先交付小華欄 2 的第 2 手已確認回應。畫面已顯示較新回應；以原回應取得版本號，UI 文件的 9 與 8 是範例。
- **輸入**：交付已留存、版本較低且只有第 1 手的同房回應。另一個獨立分組，交付不同房的完整回應，其中版本比目前房高。
- **觀測通道**：交付後同一分頁首次渲染的手數、棋盤及回合，尚未交付下一次正常同步。
- **預期輸出**：兩組首次渲染都保留本房新版的兩顆棋、手數 2，輪小明。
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
- **輸入**：小華點第 2 欄；等待兩頁確認第二手。
- **觀測通道**：兩頁顯示的背景、紅黃棋子與計算後的 CSS 字體堆疊。
- **預期輸出**：背景 #0B1630，棋色 #F76472/#FFD15C，字體堆疊 system-ui、-apple-system、BlinkMacSystemFont、sans-serif。
- **必須不變**：第 1 顆紅棋的位置及顏色。
- **預期 Red**：畫面中紅黃兩棋使用相同顏色。
- **需求依據**：FR-018、US1-8

#### FE-05 兩秒內顯示對手新步和回合

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙頁落子與同步
- **意圖**：防止正常本機連線時對手晚於 2 秒看到新步與新回合
- **前置條件**：Fixture「已一步的雙頁」及環境「瀏覽器」。兩頁均前景連線且沒有額外網路延遲。
- **輸入**：小華點第 2 欄提交第 2 手。
- **觀測通道**：同一量測時間來源記錄小華確認成功及小明首次完整顯示第 2 欄黃棋、手數 2、輪到小明的時點。
- **預期輸出**：小明從小華確認成功起 ≤ 2.000 秒看見第 2 手及新回合。
- **必須不變**：小明原第 1 手在欄 1 底格。
- **預期 Red**：小明在成功確認後已超過 2.000 秒仍看不到第 2 手與新回合。
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-06 驗證

#### DB-04 定時評估獨立保存到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store assessRooms、savedGame
- **意圖**：防止背景評估漏存已到期的勝負
- **前置條件**：Fixture「Store 錯開的活局」；除寫出的動作，不啟動 HTTP 及排程，也沒有其他寫入者。
- **輸入**：三個獨立局的小華最後在線機會依序為 t+26 秒、t0、t+1 秒。用她的原 tokenHash 與該時鐘呼叫 Store sync（t0 組沿用原值），前提同步後確認 members 的時點、savedGame 仍 in_progress。各局到 t+30 秒只呼叫一次 assessRooms，傳入該時點的 Clock。
- **觀測通道**：目標前唯讀 savedGame 為 in_progress。呼叫 assessRooms 後立即唯讀 members、savedGame，不先執行 sync。
- **預期輸出**：三組依序為 timeout、小華；void、null；in_progress、null（沒有提前判定終局）。第三組的首讀沒有 room.status。
- **必須不變**：原已確認棋步及兩席 lastSeenAt。
- **預期 Red**：小華在線的局評估結束後仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 原身分續期界線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync、members、savedGame
- **意圖**：防止已達 30 秒的同步續期
- **前置條件**：Fixture「Store 錯開的活局」；除寫出的動作，不啟動 HTTP 及排程，也沒有其他寫入者。小華於 t+26 秒同步。
- **輸入**：各自重置後，由小明只在 t+29.999999 秒、t+30 秒、t+30.000001 秒呼叫 sync，保留原憑證。
- **觀測通道**：Store sync 回傳狀態及首讀 Store members 的 lastSeenAt、savedGame 的 moves/result/winner；不得先呼叫 sync。
- **預期輸出**：依序是 playing 且小明時間更新至該時點；finished、timeout、小華，原小明時間 t0；finished、timeout、小華，原小明時間 t0。
- **必須不變**：原盤、原座與手數；後兩組小明 lastSeenAt 保持 t0。
- **預期 Red**：30 秒回 playing 且小明 lastSeenAt 更新。
- **需求依據**：FR-010、FR-011、FR-015、US2-3、US2-4

#### DB-06 當前玩家已到期時拒絕並保存對手勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store play、members、savedGame
- **意圖**：防止因拒絕落子而未提交已生效裁定
- **前置條件**：Fixture「Store 的對局」及環境「直接 Store 隔離」。小明仍輪到，停留在 t0。各組重置，小華最後在線依序為 t+26、t+1、t0；目標命令前確認 savedGame 為 in_progress。
- **輸入**：t+30 秒由小明使用原 tokenHash、識別 45、當前 gameId、手數 1、欄 1 呼叫 Store play。
- **觀測通道**：Store play 的拒絕結果；首讀 Store members 的 lastSeenAt、savedGame 的 moves/result/winner；不得先呼叫 sync。
- **預期輸出**：三組都拒絕落子且 moves 仍空。savedGame 依序為 timeout、小華；in_progress、無勝方；void、無勝方。第二組只斷言沒有提前終局。
- **必須不變**：兩席 lastSeenAt，棋局識別和空盤。
- **預期 Red**：第 1 或第 3 組拒絕但首讀仍 in_progress，或第 2 組提前裁定。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-07 仍在線的當前玩家不能把對手逾時當作可落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store play、members、savedGame
- **意圖**：防止在線者的合法輪次掩蓋對手逾時
- **前置條件**：Fixture「Store 錯開的活局」；除寫出的動作，不啟動 HTTP 及排程，也沒有其他寫入者。小明 A t0；小華 B 是當前玩家，於 t+26 秒先只同步小華。
- **輸入**：t+30 秒由小華用原 tokenHash、識別 45、當前 gameId、手數 2、欄 2 呼叫 Store play。
- **觀測通道**：Store play 的拒絕結果；首讀 Store members 的 lastSeenAt、savedGame 的 moves/result/winner；不得先呼叫 sync。
- **預期輸出**：拒絕落子且首讀 savedGame 為 timeout、小華勝、moves 仍恰好第 1 步欄 1。
- **必須不變**：兩席的 lastSeenAt 與原棋步。
- **預期 Red**：拒絕了小華的新步，但首讀仍未保存小華逾時勝。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-08 已到期的主動離開只生效應有期限裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store leave、members、savedGame
- **意圖**：防止到期拒絕離開時漏存逾時終局
- **前置條件**：Fixture「Store 錯開的活局」及環境「直接 Store 隔離」。各組重置，小華最後在線為 t+26、t+1、t0，小明一直 t0。目標前 savedGame 為 in_progress。
- **輸入**：t+30 秒小明以原 tokenHash、識別 46 呼叫 leave。
- **觀測通道**：Store leave 的拒絕結果；首讀 Store members 的 lastSeenAt、savedGame 的 moves/result/winner；不得先呼叫 sync。
- **預期輸出**：三組均拒絕離開且首讀依序為 timeout、小華；in_progress、無勝方；void、無勝方。
- **必須不變**：原兩席活動座位、lastSeenAt 及原棋步。
- **預期 Red**：拒絕後第一或第三組仍 in_progress，或第二組提前終局。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-09 有效對手離開前保存逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store leave、members、savedGame
- **意圖**：防止有效成員離開時把本應先確定的逾時勝改判成認輸
- **前置條件**：Fixture「Store 錯開的活局」、環境「直接 Store 隔離」。小華 t+26 秒以原摘要同步，目標前 savedGame 為 in_progress。
- **輸入**：t+30 秒，仍在線的小華使用原 tokenHash、原房、識別 46、對應 requestHash 及該時刻 Clock 呼叫 Store leave。
- **觀測通道**：leave 回傳後立即從獨立連線首讀 savedGame 和活動 members。
- **預期輸出**：小華離開成功，活動席只餘小明；保存 timeout、小華勝。
- **必須不變**：原棋局與第 1 手，小明最後在線維持 t0。
- **預期 Red**：成功釋席後首讀仍是 in_progress，或保存 resignation、小明勝。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-10 等待中的對手返回並保存逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync、members、savedGame
- **意圖**：防止仍有資格的對手已續期卻未保存應有勝負
- **前置條件**：Fixture「Store 錯開的活局」、環境「直接 Store 隔離」。小華 t+1 秒同步。t+30 秒小明先以原摘要同步，回傳 paused。首讀 savedGame 為 in_progress、members 中小明 t0 與小華 t+1 秒。
- **輸入**：小華以原 tokenHash 及 t+30.5 秒的 Clock 呼叫 Store sync。
- **觀測通道**：sync 回傳後立即從獨立連線讀取 members、savedGame。
- **預期輸出**：回傳 finished，savedGame 保存 timeout、小華勝，小華最後在線等於 t+30.5 秒。
- **必須不變**：原兩席、原棋局、第 1 手以及小明最後在線 t0。
- **預期 Red**：小華已續期但 savedGame 仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-24 主動離開判認輸並重送原收據

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、D2／savedGame
- **意圖**：防止對局離開保存錯誤勝方
- **前置條件**：Fixture「已一步的活局」。第一組固定 t0；第二組小華 t+4 秒先同步，t+5 秒小明暫離但未到期。無其他客戶端請求。
- **輸入**：t0 小明以識別 35 離開，等首讀保存結果後重送。另以小明 t+5 秒暫離且未到期、小華在線的獨立局使用同一動作。
- **觀測通道**：HTTP 收據、首讀 savedGame。
- **預期輸出**：兩組首次離開均為 200，首讀為 resignation 且唯一勝方小華。重送回同一收據且 room=null。
- **必須不變**：首次離開保留原棋步。重送前已確認的勝方保持。
- **預期 Red**：回成功而保存 in_progress 或勝方小明。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-25 五秒邊界拒絕仍在線者落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止玩家在對手已暫離時仍可落子
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。小華在 t+4 秒單獨同步，仍輪小華。
- **輸入**：在不同房的 t+4.999999、t+5、t+5.000001 秒，小華先送識別 36、手數 2 欄 2、正確 gameId，再依觀測讀取。
- **觀測通道**：HTTP；首讀 Store members 的 lastSeenAt、savedGame 的 moves/result/winner；不得先呼叫 sync。 之後由小華 sync 驗證可見暫停。
- **預期輸出**：第一組 200、手數 2；後兩組 409 GAME_PAUSED，首讀仍只有第 1 手，後續同步顯示 paused。
- **必須不變**：三組落子前已確認的第 1 手與雙方時間，後兩組棋仍輪小華。
- **預期 Red**：五秒恰到仍接受第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-26 對手未滿期限時原席可以返回

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止原身分的合法重連失去棋局
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。小華在 t+26 秒同步，取得 paused。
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
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。t+6 秒小華同步、小明暫離。
- **輸入**：小美用自己憑證、識別 37、原房碼與暱稱小明加入；再用小美憑證向原 roomId 同步。
- **觀測通道**：被拒絕的加入回應後先獨立唯讀 members 及 savedGame，再執行小美的同步。
- **預期輸出**：加入受拒；小美同步 403 ROOM_FORBIDDEN，不給座位或快照。
- **必須不變**：原兩席、已確認棋步及原小明在線時間。
- **預期 Red**：小美用房碼取得小明 youMemberId。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-28 到期者先讀仍等待其對手

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、D3／members
- **意圖**：防止逾期原身分讀取時偷偷續期
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。小華於 t+1 秒最後同步。
- **輸入**：三個獨立房於 t+30 秒先由小明以原憑證同步；第一組只讀。第二組於 t+30.5 秒讓小華以原憑證同步。第三組於 t+31 秒再由小明以原憑證同步。
- **觀測通道**：每次 sync 回應後立即唯讀 members 與 savedGame；兩次 sync 之間不得有其他客戶端請求。
- **預期輸出**：三組小明首次皆 200、paused、canAct=false、in_progress。第二組後續是 timeout、小華勝；第三組後續是 void、winnerMemberId=null。
- **必須不變**：小明仍 t0；棋步及座位保持；直到小華合法返回前，小華仍 t+1 秒。
- **預期 Red**：小明第一次同步後最後在線變為 t+30 秒，或讀到提早裁定。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### BE-29 到期當前玩家落子被拒且盤不變

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、D2、D3／savedGame、members
- **意圖**：防止 HTTP 接受已逾期的當前玩家所送落子
- **前置條件**：Fixture「對局空盤」；小明原為當前，時間 t0；小華在 t+26 秒同步。
- **輸入**：t+30 秒小明送識別 45、當前 gameId、手數 1、欄 1。
- **觀測通道**：HTTP 回應後立即唯讀 members、savedGame。DB-06 隔離查核相同角色與提交。
- **預期輸出**：403 RECONNECT_EXPIRED、原盤仍空。首讀的應有結果為 timeout、小華勝；若首讀已正確仍可能由排程先寫，不能據此歸因 HTTP 請求。
- **必須不變**：兩席最後在線與原棋局識別。
- **預期 Red**：收到 200 或已保存第 1 手；若首讀仍 in_progress，觀測時應有終局尚未保存。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-30 期限已決定勝負時離房不能改判

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、D2、D3／savedGame、members
- **意圖**：防止期限終局被較晚離開覆蓋
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。小華在 t+26 秒最後同步。t+30 秒前無已確定終局。
- **輸入**：t+30 秒小華（仍在線）送識別 46 主動離開，另一獨立房由小明（已到期）送相同操作。
- **觀測通道**：兩個獨立 HTTP 案例各在回應後首讀 members、savedGame，期間無其他客戶端請求。DB-08 與 DB-09 分別隔離同角色的 Store 交易。
- **預期輸出**：小華組 200 且她的活動席釋出，小明組 403 RECONNECT_EXPIRED 且保留小明席位。兩組首讀都應為 timeout、小華勝；排程仍可能先寫。
- **必須不變**：兩組原棋步；已到期操作不得更新小明最後在線。
- **預期 Red**：首讀變成 resignation、小明勝，或逾期小明被釋位。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-31 期限後發訊遭拒也須保存終局

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、D2、D3／savedGame、members
- **意圖**：防止逾期成員發訊遭拒後仍新增訊息或更新在線時間
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。 分開三局，小華最後在線依序為 t+26、t+1、t0。
- **輸入**：t+30 秒小明向三間對應房送識別 47、`messageText="你好"`。
- **觀測通道**：HTTP 回應後立即獨立唯讀 members、savedGame，再以仍有會籍者小華 GET messages，期間無其他客戶端請求。
- **預期輸出**：三組均 403 RECONNECT_EXPIRED，訊息沒有新增。各組首讀應依序為 timeout、小華勝；in_progress、無勝方；void、無勝方。結果正確也不能排除排程先保存。
- **必須不變**：兩席最後在線、原棋步與原訊息。
- **預期 Red**：403 但 GET 有新增的「你好」，或小明最後在線更新。若第 1 或第 3 組首讀仍為 in_progress，當下應有終局尚未保存。
- **需求依據**：FR-010、US2-4

#### BE-32 已確認終局跨重啟不覆蓋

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

#### BE-33 對手已到期時拒絕在線者落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves，D2、D3／savedGame、members
- **意圖**：防止 HTTP 接受仍在線但對手已到期的落子
- **前置條件**：Fixture「已一步的活局」。小華在 t+26 秒用原身份同步，仍輪小華。t+30 秒前無已確定終局。
- **輸入**：小華用原 Bearer 於 t+30 秒送識別 45、正確 gameId、手數 2、欄 2。
- **觀測通道**：HTTP 回應後立即唯讀 members、savedGame，不另發客戶端同步。DB-07 隔離查核同角色的 Store。
- **預期輸出**：落子遭拒，首讀為 timeout、小華勝；首讀正確時仍不能排除排程先寫入。
- **必須不變**：原棋局、唯一第 1 手欄 1 和兩席在線時間。
- **預期 Red**：HTTP 接受請求或首讀多出第 2 手欄 2。
- **需求依據**：FR-005、FR-010、US2-4

#### FE-06 從暫停恢復原座並裁定另一個逾時對局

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

#### FE-07 主動認輸時對手看見終局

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

- **涵蓋需求**：FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-08 驗證

#### BE-34 合法訊息保存發送者與純文字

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

#### BE-35 回應遺失再送保留一次訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一操作重送多增訊息
- **前置條件**：Fixture「已有一句話」。
- **輸入**：小華送識別 22、messageText=「換你了」，忽略已完成的首次回應，先唯讀 GET 再重送。另以一個重置房重疊送兩次相同請求。
- **觀測通道**：重送前的獨立 GET，各次可見收據及完成後的獨立 GET。
- **預期輸出**：重送前 GET 已依序只有小明「你好」、小華「換你了」。重送及重疊情境維持同一序號 2 及原訊息順序。
- **必須不變**：原第一則文字、順序與發送者。
- **預期 Red**：重送前少一筆，或重送後多出序號 3。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-36 房外讀取被拒

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房碼讓訪客取得房內訊息操作權
- **前置條件**：Fixture「已有一句話」；小美只持房碼，沒有原會員的憑證。
- **輸入**：小美用自己憑證讀既有房的訊息。
- **觀測通道**：房外 HTTP 回應；小華獨立 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；回應不包含原訊息。
- **必須不變**：小華仍只讀到小明「你好」序號 1。
- **預期 Red**：房外回 200 或合法成員讀到小美的資料。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-37 房外傳送被拒

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房碼讓訪客取得房內訊息操作權
- **前置條件**：Fixture「已有一句話」；小美只持房碼，沒有原會員的憑證。
- **輸入**：小美用自己憑證送識別 24、messageText="偷看"。
- **觀測通道**：房外 HTTP 回應；小華獨立 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；回應不包含原訊息。
- **必須不變**：小華仍只讀到小明「你好」序號 1。
- **預期 Red**：房外回 200 或合法成員讀到小美的資料。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-38 純空白訊息拒絕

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

#### BE-39 依 Unicode 碼位應用 100 字上限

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

#### BE-40 發訊不延後暫離及逾時期限

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、members
- **意圖**：防止成功發訊被當成重連
- **前置條件**：Fixture「已一步的活局」；以公開同步安排在線時間，隨後停止額外請求，避免另一個同步先改寫。小明 t0、小華 t+4 秒同步。
- **輸入**：t+6 秒小明用原憑證送識別 24、messageText="我還在"；此時小明暫離未到期。
- **觀測通道**：HTTP；先讀 Store members、savedGame，再以 GET 讀訊息。期間不執行同步。
- **預期輸出**：200，原訊息可讀；小明 lastSeenAt 仍 t0；savedGame 保留唯一第 1 手且 in_progress。
- **必須不變**：兩席最後在線、原棋步及輪次。
- **預期 Red**：小明最後在線被加到 t+6 秒。
- **需求依據**：FR-010、FR-012、US3-1

#### BE-41 重啟後恢復棋局與訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／sync、GET、savedGame
- **意圖**：防止只恢復棋盤卻遺失訊息
- **前置條件**：Fixture「已有一句話」；小華再送識別 22、messageText="換你了"；時鐘 t0，同一 DB。
- **輸入**：t+2 秒重啟 HTTP，小明透過原身分讀訊息再同步。
- **觀測通道**：GET 回應；sync 快照；重啟後首讀 savedGame。
- **預期輸出**：GET 仍依序兩則；sync 是同一 roomId、youMemberId、欄 1 紅棋及 moveCount=1、currentMemberId 小華，兩則訊息一致。
- **必須不變**：會員、房間、已保存棋步與訊息順序。
- **預期 Red**：棋盤恢復但 GET 為空。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### FE-08 兩個房內頁面和一個房外頁面的聊天流程

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天室與原頁重整
- **意圖**：防止對話在跨頁或重整後丟失或外洩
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

#### FE-09 標記內容以純文字顯示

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

#### FE-10 聊天室顯示各項字數拒絕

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
| NFR-001 | 正常本機雙頁 2 秒內新步及回合 | TDD Slice | FE-05 | 規格對單次同步有數值門檻。以單一端到端案例直接斷言。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-03、BE-04、BE-20、BE-23 |
| FR-003 | US1 | DB-02、BE-05、FE-01 |
| FR-004 | US1 | BE-06、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-03、BE-06、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、FE-01、DB-06、DB-07、BE-25、BE-29、BE-33 |
| FR-006 | US1 | BE-15、BE-16、BE-17、BE-18、BE-19、FE-01 |
| FR-007 | US1 | BE-22、BE-23 |
| FR-008 | US2 | DB-08、DB-09、BE-24、BE-30、FE-07 |
| FR-009 | US2 | BE-25、BE-28、FE-06 |
| FR-010 | US1、US2、US3 | BE-06、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、BE-25、BE-26、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、FE-06、BE-40 |
| FR-011 | US2、US3 | DB-05、BE-26、BE-27、BE-32、FE-06、BE-41 |
| FR-012 | US3 | BE-34、BE-35、BE-40、BE-41、FE-08 |
| FR-013 | US3 | BE-36、BE-37、BE-38、BE-39、FE-08、FE-10 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-05、DB-10、BE-26、BE-28、BE-32、FE-06、BE-34、BE-35、BE-41、FE-08 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-01、BE-02、BE-05、BE-13、BE-14、BE-20、BE-21、BE-24、BE-27、BE-35、BE-37 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | DB-03、BE-14 |
| SC-004 | US3 | BE-41、FE-08 |
| SC-005 | US3 | BE-36、FE-08 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-04、BE-20 |
| US1-3 | US1 | BE-05、FE-01 |
| US1-4 | US1 | BE-06、FE-01、FE-02 |
| US1-5 | US1 | BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13 |
| US1-6 | US1 | BE-15、BE-16、BE-17、BE-18、BE-19、FE-01 |
| US1-7 | US1 | BE-22、BE-23 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | BE-24、FE-07 |
| US2-2 | US2 | BE-25、FE-06 |
| US2-3 | US2 | DB-05、BE-26、BE-27、BE-32、FE-06 |
| US2-4 | US2 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、BE-28、BE-29、BE-30、BE-31、BE-33、FE-06 |
| US3-1 | US3 | BE-34、BE-35、BE-40、BE-41、FE-08 |
| US3-2 | US3 | BE-36、BE-37、BE-38、BE-39、FE-08、FE-10 |
| US3-3 | US3 | FE-09 |

- FR-002、FR-007、FR-016 的精確准入錯誤／收據／並行、FR-005 的非法手數與越界，及 SC-003 的落子去重以後端及持久化測試取證。瀏覽器一般停用不合法的控制，也不能可靠閱讀原收據。US2 的特定逾時寫入者與 US3 的 Unicode 上限、房外原回應由後端案例檢查；畫面沒有公開這些觀測。
- NFR-001、SC-002 由前端端到端測試量測，後端單獨不能觀測對方首次顯示。FR-014、FR-017、FR-018 的文字渲染、既有入口與實際樣式只由畫面驗證。其他只在前端的個別情境也需要實際介面才能觀測。

## 風險與未涵蓋

- **可用時點**：必須先讓對應案例的公開邊界按開發順序可用。研究只提供參考宣告、唯讀摘錄和測試環境入口。設計時鐘、雙首手與資料遷移仍待接線，未執行應用測試。
- **期限歸因**：HTTP sync 與定時評估會保存期限結果。單獨看到最終 timeout、void 或 paused 不能證明原落子、離房或訊息回應前已保存。使用 Store 的已知唯讀取證，並由獨立 Store 執行可確認的對等交易；HTTP 保留認證與回應驗證。實際排程停用、屏障或來源標記尚無驗證。依 specs/001-connect-four-online/research.md §3–4。
- **聊天交易邊界**：研究沒有公開的發訊 Service／Store 宣告。GET messages 可證明訊息清單、不能讀出裁定，且不能替發訊觸發。沒有已證實的隔離 HTTP 環境時，確認逾期發訊拒絕與訊息不增；對發訊唯一歸因的保存裁定保留未涵蓋。依 specs/001-connect-four-online/contracts/openapi.yaml `sendMessage`、`listMessages`。
- **狀態觀測限制**：唯讀 members 回傳席位與在線時間，savedGame 回傳棋步與結果；兩者沒有 room.status。若仍應等待，只能以沒有終局、沒有續期及原憑證同步可見 paused 分別取證。後續同步能補寫 paused，無法僅據它認定先前操作自己已提交 paused。
- **參考宣告與合約**：HTTP 欄位依最新合約。Store 的授權摘要、實際鎖房、錯誤映射和資料提交要由待建測試驗證。已有 MySQL 容器與業務時鐘入口參考；能否啟動隔離 Store 且成功遷移一併驗證。沒有額外推定可用的公開訊息 Store 方法。
- **既有模式與文案**：目前研究只支持同機輪替、人機合法回手的規則。沒有既有 AI 精確選欄或策略的可執行證據。HTTP 錯誤 message 欄僅要求可讀，案例只比狀態碼、code 或 UI 文件提供的文字。大於一種拒絕條件時不鎖定未定的代碼優先順序。
- **故障與精密時序**：有交易回滾設計；沒有可確認的公開中斷／追蹤入口來逐一鎖定寫入與收據提交之間的失敗點。重送與首讀可抓多寫、漏寫，未證明寫入中間失敗的各種回滾交錯。
- **仍缺的公開取證**：已知排程啟動含 online profile，但無可證實的排程屏障、停用入口或寫入來源標記。DB-04 獨立證明評估交易，FE-06 證明可見結果，兩者都不能獨立證明真實排程接線在沒有請求時執行。房間枚舉沒有公開合約，無法排除建房重送回原收據卻另建孤房。
