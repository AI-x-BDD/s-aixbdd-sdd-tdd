# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md` 系統介面、`techstack.md`、`research.md` §1–4、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史清單。spec 的 Out of Scope 排除這些能力；原頁面原身分復原屬本計畫。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 提供房間、棋局與已確認棋步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 從 US1 的原席棋局推進時間並重啟。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 與 US1 已確認棋步並行，沿用 US2 的期限資料及同資料庫重啟。 |

- US1 建立原席與確認棋局，US2 據此驗證續局，US3 用已確認棋局及可控期限資料驗證聊天。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1/O5、§4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4/5 | US1、US2 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4/5 | US2、US3 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4/5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom/joinRoom/markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom/leaveRoom；data/data-model.dbml D3 | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage/listMessages | US2、US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1，rooms/members/receipts | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2，games/moves | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3，presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4，messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | 直接 Store 真 MySQL、HTTP + 真 MySQL；JUnit 5、Spring Boot Test、Testcontainers、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 雙頁連真服務與 MySQL | `npm --prefix connect-four/frontend run test:e2e` |

- D1～D3 由 Store 與 HTTP 觀測；研究未提供 D4 的公開 Store 方法宣告，D4 由已知 B4 合約觀測。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| Store.createRoom/registerRoom/joinRoom/addMember/ready/members | D1 | US1、US2 | 准入、唯一席、席位資料 | 實際 HTTP Bearer 接線 |
| Store.createGame/addMove/play/moves/savedGame | D2 | US1、US2 | 落子交易與首讀結果 | UI、HTTP、手動 addMove 不代表已執行行棋授權 |
| Store.sync/leave/assessRooms/members/savedGame | D3、B3 | US2 | 在隔離服務下原身分與期限可歸因 | 排程接線、HTTP 映射 |
| POST /api/online/rooms；POST /api/online/rooms/join；POST /api/online/rooms/{roomId}/ready | B1 | US1 | 准入、準備、收據、介面授權 | 頁面與精確競爭先後 |
| POST /api/online/rooms/{roomId}/moves | B2 | US1、US2 | 行棋、錯誤與終局的 HTTP 行為 | 排程重疊時首寫來源 |
| POST /api/online/rooms/{roomId}/sync；POST /api/online/rooms/{roomId}/leave | B3 | US1、US2 | 身分、暫離、離開、續局和重啟 | sync 會寫入；不能當作一般唯讀 |
| POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages | B4、D4 | US3 | 授權、持久排序、結果回應 | GET 僅有訊息；HTTP 和排程共存時無法證明首次裁定者 |

### 前端畫面測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| 兩獨立頁的模式、棋盤、續局、聊天 | F1、F2、F3、F4 | US1、US2、US3 | 按鈕、實際同步與房外顯示 | 交易先後、資料列寫入來源 |

- Store 與領域宣告依 `research.md` §3 及所引用的 reference 檔案；MySQL 隔離、時鐘與先手依 §4。HTTP 契約待實作後可用；F1–F4 待正式頁面及接線後可用。Store 命令及唯讀觀察依各 DB 案例交付後可用。D4 現有公開能力由 B4 的 HTTP 觀測。

### 規劃來源與執行能力

- 本文件中的 spec 短路徑以 `specs/001-connect-four-online/` 為起點。產品與時間規則見 `specs/001-connect-four-online/spec.md`，分組見同目錄 `plan.md`，預期輸出依同目錄 `contracts/openapi.yaml`、`data/data-model.dbml` 與 `ui/plan.md`。
- `specs/001-connect-four-online/research.md` §3 的 Store 和領域方法只由宣告及讀取摘錄支持，§4 支持同一測試資料庫、注入業務時鐘及 online context 停啟。用途為安排待驗證的 seam。HTTP、畫面、被拒操作是否完成交易及排程派發均須在實作後測試。

### 受干擾情境的公開候選與首次觀測

角色以原憑證及房間辨識，小明末次在線 t0。「乙」指小華。t30 時乙的末次 t26、t20、t0 分別代表在線、暫離未過期、逾期。欄序 [1,2] 由甲行棋，欄序 [1] 由乙行棋。每列是獨立房間。依 FR-008～FR-011、FR-012、FR-015～FR-016、REST 合約各操作與總則、資料規劃 D1～D4、研究 §2～4。下表所稱 Store 是待驗證的公開邊界。參考宣告顯示對應身分和時間入參，無法證明真的保存其效果。

- **原整合入口**：合約 HTTP 操作是目標，驗證 Bearer 映射、回應及實際接線。F2～F4 操作同一路徑或觸發前景同步，保留使用者流程；頁面可能造成額外輪詢，不能隔離請求本身。關閉兩頁與 HTTP context 後，直接 Store 環境不啟動 online 排程；建好前提後才跨越關鍵時點。HTTP 中停頁不能停排程，時鐘精確不等於處理順序精確。
- **候選代號**：「服務」是對應同身分的 `OnlineRoomService.sync/play/leave`，保留 authorization 入參，但參考缺少完整建構及隔離接線，也無服務層進入、提交或寫入者訊號。不可假設脫離 online context 便保持整合授權與交易。「領域」是 `OnlineRoom.evaluate/checkIn/play/resign/finish/snapshot`，只保留同場棋規或時間計算，沒有房內憑證驗證、正式會員保存或獨立交易提交；`away/expired` 是時間判斷。`addMove/createGame/addMember/createRoom/registerRoom/joinRoom/ready` 會在各自前提下寫入，但不具本列的原身分到期業務效果；不能手動造出相同存檔即視為替代。
- **其他寫入者**：「評估」指 online scheduler 經服務呼叫與獨立 `Store.assessRooms`，可另寫超時或暫停，不代替玩家請求及其授權、回合、續期、離席或送訊。「同步」含 HTTP、服務、Store 和兩頁前景輪詢，可另評估期限；原身分符合條件時還可續期。「其他指令」含其他席位可達的 moves、leave、POST messages，可先評估期限，並依自身條件落子、離席或新增訊息；ready 和 join 無同一對局的資格；本案全部停止。
- **首次唯讀**：對棋局、棋步與仍具席位者的時間，使用 `Store.savedGame(R)`、`moves(G)`、`members(R)` 的獨立連線查詢。它們據參考讀取實作只讀資料。已離位者不在 members 列表，無法回查其在線時間。savedGame 的 `in_progress` 可證明尚無終局；它沒有 room.status，不能證明已寫入 paused。若適用，只用目標同步的同次回傳觀測 paused；不可補發 sync 後回推先前狀態。GET messages 唯讀訊息，不提供棋局或寫入者資訊。

| 原操作與時序、案例 | 守住的效果與可能補寫者 | 逐一比較後選用 |
| --- | --- | --- |
| 無玩家請求，甲到期、乙 t26（DB-04） | t30 應存 timeout／乙。任何有資格要求評估的同步或其他指令都可能救回存檔。 | 直接 assessRooms 與唯讀首查；所有玩家請求停用。服務排程沒有已證實的獨立觸發方式。玩家請求、服務指令及領域均不等價。 |
| 無玩家請求，甲到期、乙 t20，t30 後至 t50（DB-05） | t30 尚無終局、t50 才 void。乙在 t30 至 t50 同步會改寫期限；另一請求可先作廢。 | 同一資料庫僅兩次 assessRooms，各次完成後首讀。保留兩個時點；不據無終局證明 paused 保存。 |
| 甲 sync、乙 t26（DB-06／BE-31） | timeout／乙、甲不續期；評估、同步或其他指令可先寫同一終局。 | Store.sync 保留甲雜湊、t30、存檔及末次時間；服務缺隔離、領域缺持久與授權。評估可補裁定但無法驗甲的 sync。HTTP 保留同步快照與 canAct。 |
| 甲 sync、乙 t20（DB-07／BE-32） | 回 paused、尚無終局，甲不續期；評估可先暫停，若乙自行同步可先結局。 | Store.sync 觀同次 Room.status 與首讀時間；服務、領域、評估各缺前述能力。首讀 in_progress 只證無終局。HTTP 保留 paused 與 canAct。 |
| 甲 sync、乙 t0（DB-08／BE-33） | void、兩席不續期；評估、另一逾期同步或其他指令可先作廢。 | Store.sync 驗同一甲在 t30 的交易及時間；服務無隔離、領域缺交易，評估不驗原身分。HTTP 保留同步快照。 |
| 乙 sync、乙 t20（DB-09／BE-34） | 乙仍有資格且須續期至 t30，改為在線，timeout／乙。評估單獨只能維持等待，另一乙 sync 可以補寫。 | Store.sync 用乙原身分，首讀必查 t30 與 timeout；服務無隔離、領域不能存檔。其他指令不得將乙視為返回。 |
| 甲 moves 第 3 手、乙 t26（DB-10／BE-35） | 已過期的甲無棋步，保存 timeout／乙；評估、同步與其他指令可先寫終局。 | Store.play 保留甲、原次序與交易首讀；服務無隔離、領域／addMove 跳過會員與期限，assessRooms 跳過行棋拒絕。 |
| 乙 moves 第 2 手、乙 t26（DB-11／BE-36） | 原本輪到乙，但 timeout／乙先於落子且不續期；評估等可先寫 timeout。 | Store.play 使用乙而非甲，獨立查無第 2 手及 t26；服務、領域、addMove、評估各缺上述控制或授權。 |
| 甲 moves 第 3 手、乙 t20（DB-12／BE-37） | 甲逾期拒絕；尚無終局且原時間不變。評估可先暫停，乙同步會終局。 | Store.play 檢保存不變；服務、領域及評估不等價。保留 HTTP 403；沒有當下 paused 的獨立存檔查詢。 |
| 乙 moves 第 2 手、乙 t20（DB-13／BE-38） | 乙有資格且輪到乙；仍等待，不能靠落子續期。乙同步會把等待改成 timeout。 | Store.play 首讀存檔與 t20；保留 HTTP GAME_PAUSED。服務無隔離，領域／addMove／評估均缺玩家交易效果；沒有 paused 的唯讀確認。 |
| 甲 moves 第 3 手、乙 t0（DB-14／BE-39） | 甲逾期拒絕並存 void；評估、同步或其他命令可先作廢。 | Store.play 首讀 void、原棋步與時間；服務缺控制，領域、addMove、評估缺同一操作。 |
| 甲 leave、乙 t26（DB-15／BE-40） | 甲逾期不可離席，應存 timeout／乙；其他評估可先存。 | Store.leave 保留甲雜湊與原會員；首讀驗甲仍在。服務缺隔離，領域 resign/finish 跳過會籍與優先序，評估不離席。 |
| 乙 leave、乙 t26（DB-16／BE-41） | 先終局 timeout／乙，乙正常離席；其他評估可先存 timeout，不能代乙離席。 | Store.leave 使用乙原身分，首讀結果及乙已離席；服務缺隔離、領域無交易；members 無法觀測已離席的時間。 |
| 甲 leave、乙 t20（DB-17／BE-42） | 甲逾期不可離席，尚未終局；乙同步可先改判，評估可能已暫停。 | Store.leave 首讀雙席仍在且無終局；服務缺隔離、領域及評估不等價。HTTP 403 保留；不主張已觀測 paused 保存。 |
| 乙 leave、乙 t20（DB-18／BE-43） | 乙仍具資格且未在線，不靠離開確認在線，原暫停局應判 resignation／甲且乙離席；若乙先 sync，則會改判 timeout／乙。 | Store.leave 單獨執行，首讀勝方及席位；評估不會判認輸，領域不完成離席交易，服務缺隔離。 |
| 甲 leave、乙 t0（DB-19／BE-44） | 甲逾期不可離席並存 void；評估等可能先作廢。 | Store.leave 使用甲，首讀雙席與 void；服務缺隔離，領域／評估不驗離席資格。 |
| 甲 sync、乙 t26，t29.999（DB-20／BE-46） | 甲尚能續期且原棋局恢復；另一甲同步會掩蓋漏續期，其他指令不得更新。 | Store.sync 首讀甲原席續期與原棋局，同次 Room.status；HTTP 維持重啟流程。評估只反映既有時間，服務與領域不提供隔離交易證據。 |
| 乙 moves 第 2 手、甲 t0 乙 t4，t4.999／t5／t5.001（DB-21／BE-28～BE-30） | 恰逾 5 秒前成功，達門檻起暫停，永不藉落子續期。排程可先暫停；甲頁 sync 可恢復。 | 保留 HTTP 同次回應及首讀棋步時間，停兩頁。DB-21 用 Store.play 以同等角色、輪次、時鐘和一次提交首讀劃出 5 秒邊界；HTTP 保留回應映射，HTTP 首次暫停寫入者仍未證明。領域只驗規則，服務缺隔離，評估不行棋。 |
| 甲 sync、乙 t26，t30.001（BE-45） | 甲不得延長期限或改裁定，評估可先達成終局，不能移除甲誤寫的已保存時間。 | 保留 HTTP 和唯讀甲時間。DB-06 分別直接在 t30 與 t30.001 規劃獨立寫入取證；BE-45 驗 t30.001 HTTP 接線；服務缺隔離，領域與評估不能驗此原身分。 |
| 甲 send、乙 t26（BE-58） | timeout／乙，拒絕甲且不得增訊息或刷新時間；評估或其他請求可先寫 timeout。 | 只有 HTTP 發送有已知命令契約；服務、Store、領域沒有等價送訊宣告。Store.savedGame 與乙 GET 首讀；寫入者未確定。 |
| 乙 send、乙 t26（BE-59） | timeout／乙；有效原席可新增一則，t26 不改。評估可先寫終局；其他送訊不能視為乙這次送訊。 | HTTP 保留原操作與收據，乙 GET、Store 首讀；無已確認較小送訊邊界。只證呼叫後存檔，不能證明是 POST 先裁定。 |
| 甲 send、乙 t20（BE-60） | 等待且拒絕甲；評估可能先暫停，乙同步可先勝且續期。 | HTTP、乙 GET 及 Store 首讀；沒有等價較小送訊入口。in_progress 只證尚無終局；獨立 paused 保存無法取證。 |
| 乙 send、乙 t20（BE-61） | 仍等待但有效會籍可送訊，乙 t20 不變；若當同步將得不同終局。 | HTTP、乙 GET 及 Store 觀測同一訊息和時間；沒有等價較小送訊入口。驗回應快照 paused，未獨立證明保存 paused。 |
| 甲 send、乙 t0（BE-62） | void、拒絕甲且無訊息副作用；評估可能先作廢。 | HTTP 與 Store 始終保留；小明、小華各自已到期，GET 以既有權限回應為限。無公開訊息 DAO 或確定有權的獨立讀者時只驗拒絕、回應無訊息、棋局和時間。 |

### 其他受干擾結果的反查

| 案例 | 最小錯誤、候選比較與保護 |
| --- | --- |
| DB-01～DB-03；BE-01～BE-06 | 正常回應卻未保存原席／棋步。Store 的公開准入命令和 HTTP 都可新增資料；`createRoom/addMember` 沒有收據；讀 members/savedGame/moves 不會重建。DB-01～DB-03 已驗持久，BE-05 首讀 members 識別額外席；BE-02 若暗建另一房卻回原收據，公開邊界沒有按憑證列房，無法證明不存在無法從相同操作查到的額外房間。 |
| BE-07～BE-11 | 晚發準備掩蓋未開局，或補位才清除原準備。ready 是原動作，缺第二名與回合前提的 Store.createGame 不能代替；另一次 ready/補位能改寫結果。BE-09 在重播之前先查原局，BE-10 在補位之前查剩餘席，BE-11 查離席後實際拒絕舊碼。 |
| BE-12～BE-25、FE-01 | 行棋回應正確而未保存、拒絕後卻新增棋步、終局後被改判，或重播用原收據掩蓋重複提交。Store.play 保留原角色和輪次；領域 play 與 Store.addMove 無等價授權和交易。固定 t0 禁止其他請求造成修復，以 Store 首讀驗原序列與裁定；BE-24 在第三次重送前先讀；BE-25 保留同步確認實際整合，首次獨立存檔在兩席 sync 之前。 |
| FE-02、FE-06 | 舊版回退後被例行同步修正，或僅在最後量到新回合。封住之後的輸入，觀舊回應到達後首次畫面及過渡。HTTP 只證回應版本，不能驗前端套用；FE-06 從確認回應到首次可見共用同一單調時計。由小明的其他公開入口「落子」取得較新回應，無需假設同頁輪詢支援重疊。若畫面無法在舊回應被扣住時受理落子，缺少可控制送達先後的入口，不能證明回退防護。 |
| BE-26～BE-27、FE-08 | 離開只回正確收據，後續同步或評估才存結果。固定 t0 排除到期裁定，先查原棋局及席位，後續才允許頁面同步。Store.leave 可測原會員層；沒有必要以領域 resign 或其他身分替代。 |
| BE-46～BE-47、FE-07、FE-09 | 先以別的憑證或頁面確認而掩蓋原身分失敗。固定原頁與原房，除明示的對手同步外先停所有可改寫的請求，保存進程重啟不重置資料；測重啟讀原棋局前不得預先讓甲重連。Join、管理式 Store 建房或別頁憑證都不等價。 |
| BE-48～BE-57、FE-10～FE-12 | POST 回應正確但未保存、排序回退、拒絕仍寫入、重播重複追加，或後續渲染覆蓋一閃而過的標記解讀。GET 只讀，sync 會刷新期限；重播可能補寫，先觀測 GET；FE 從首次顯示檢查文字節點及保留原草稿。房外只用自身認證；房內合法頁只做驗結果。缺少公開 Store/Service 聊天命令。 |
| FE-03～FE-05 | 模式或配色只由畫面呈現，單頁輸入不受房內排程或其他席位操作干擾。前端 seam 保留；API 或存放庫不能觀察當時的玩家控制、棋色或字體。 |

## 測試資料與環境

### 環境

- **資料庫**：空的 MySQL 8.4 Testcontainers `connect_four_test`，各案例使用隔離資料庫和新房，先套用 Flyway。服務重啟保留本案同資料庫，跨案例重新建立空資料庫。來源 `techstack.md`、`research.md` §3/4。
- **時間**：t0 = 2026-12-13T00:00:00Z。tN 為 t0 加 N 秒，保存以 UTC 微秒觀測。除了明示移時，業務時鐘維持 t0。隔離 Store 案例持有同一測試資料源，關閉 HTTP context 並停止頁面請求才推進時間，保證當時無 online 排程；只有指定同步或評估可以寫入。HTTP 使用相同業務時鐘，透過真請求檢查接線；該 context 啟動時可能有排程。來源 `research.md` §3/4。
- **先手**：除兩個抽籤資料組外，固定小明是先手；角色比對引用實際分配的棋色與會員 ID。來源 `research.md` §4。
- **瀏覽器**：Playwright Chromium 獨立 BrowserContext，甲頁小明、乙頁小華、第三頁小美，原頁重整保留同一 context 與分頁；隔離測試服務 8194/5194，開發埠 8193/5193。來源 `research.md` §2/4。
- **本機同步**：兩頁前景、連線，無額外延遲。以同一單調時鐘記錄落子成功及對方頁首次同時可見新棋步與回合，一次操作即可斷言門檻，不需要以多次量測的統計比例代替。
- **識別**：HTTP 各人使用自身分頁 Bearer 憑證，路徑的 `{roomId}` 與輸入的 `{code}` 取自成功准入回應；`{gameId}` 取自成功開局回應的 game.id。Store 時限案例 R/G 由該次准入與開局回應取得，A/B 為小明/小華原會員 ID，甲乙雜湊是各自同一憑證摘要。存放庫直接建房用固定測試 UUID R/A/B/G = 00000000-0000-4000-8000-000000000001 至末位 4。C 末位 5。J1/J2 分別是末三位 092/093 的操作 UUID。每次命令摘要對應具體輸入，重播沿用原摘要。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 存放庫等候房 | R/K7M4PX；小明 A | 使用 DB-01 具體 `createRoom` 操作。 | US1 DB-01 之後 |
| 存放庫雙席 | 小明 A、小華 B | 存放庫等候房，單獨送出 DB-02 的小華 joinRoom。 | US1 DB-02 之後 |
| HTTP 等候房 | 小明一席 | 環境資料庫，小明送出 `POST /api/online/rooms`，body `{"operationId":"00000000-0000-4000-8000-000000000101","nickname":"小明"}`。 | US1 BE-01 之後 |
| HTTP 雙席等候 | 小明、小華原席 | HTTP 等候房後 小華送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000102","code":"{code}","nickname":"小華"}`。 | US1 BE-03 之後 |
| HTTP 小明已準備 | 小明 ready=true，小華尚未 | HTTP 雙席等候後 小明送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000103"}`。 | US1 BE-07 之後 |
| HTTP 空盤 | 小明先手，第 1 手 | HTTP 小明已準備後 小華送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000104"}`。 | US1 BE-08 之後 |
| HTTP 一手 | 第 1 欄底一顆，小華下一手 | HTTP 空盤後 小明送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000121","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`。 | US1 BE-12 之後 |
| HTTP 小明直連四 | 7 手、connect_four、小明勝 | HTTP 空盤，以各手的唯一操作識別，由小明起交替送第 1 至 7 手欄序 [1,2,1,2,1,2,1]。 | US1 BE-17 之後 |
| 雙頁新局 | 同房空棋盤，小明先手 | 以獨立兩頁執行 FE-01 第 1–3 步。 | US1 FE-01 之後 |
| 隔離時限棋局 | 原會員、已確認棋步、t0 開局 | HTTP 空盤後於 t0 按案例放 1 或 2 手（欄 1、再欄 2）。在指定 t4/t20/t26 只讓小華同步，見回應後立即關閉 HTTP；雙 t0 不需再次同步。保留同一資料源，首次觀測使用 Store。 | US1 BE-25 之後 |
| HTTP 時限棋局 | 同隔離時限棋局的前提，保留或重啟 HTTP | HTTP 空盤後於 t0 放案例指定棋步。指定 t20/t26 只讓小華同步，後續精確推移業務時鐘並不發頁面同步。 | US1 BE-25 之後 |
| HTTP 兩則訊息 | 小明 1「你好」、小華 2「下一手」 | HTTP 一手後 小明送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000401","messageText":"你好"}`；小華送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000402","messageText":"下一手"}`。 | US3 BE-48 之後 |

**驗算**：t30 時距 t0、t20、t26 分別 30、10、4 秒。t50 時距 t20 恰為 30 秒。BE-17～BE-22 的欄序均按重力重播，終局前無連四。BE-51～BE-53 的輸入長度分別為 99、100、101 個 Unicode 碼位。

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

- 「等於／相同／維持」逐值比對；「有值」要求欄位存在且非空；「不含」表示沒有該欄位或資料；「增加一手／一則」比對首次唯讀的整體筆數與原資料；清單標示「依序」時逐項比對順序；「恰好」檢查集合內容與筆數；「同房」比對 room.id 與房碼；「首讀」是目標操作返回後第一個不改寫所保護資料的讀取；「空」代表 null、空列表或空盤中表明的形式；「可用」指可聚焦或可觸發的操作控制；≤ 含等於。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：FE-01

#### DB-01 新房保存原席

- **類型**：TDD Slice
- **介面／seam**：D1／Store.createRoom、members
- **意圖**：防止建房遺漏房主席位
- **前置條件**：環境「資料庫」、「時間」
- **輸入**：以測試房間 R、房碼 K7M4PX、會員 A、小明、甲雜湊與 t0 呼叫 `createRoom`。
- **觀測通道**：回傳及獨立連線的首次唯讀結果
- **預期輸出**：`members(R)` 恰好是小明 A 一席，ready=false，lastSeenAt=t0。
- **必須不變**：無，空資料庫沒有既存房間。
- **預期 Red**：建房後 `members(R)` 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 唯一空席在准入競爭中只分配一次

- **類型**：TDD Slice
- **介面／seam**：D1／Store.joinRoom、members
- **意圖**：防止兩個競爭方同時分到唯一空席
- **前置條件**：Fixture「存放庫等候房」
- **輸入**：小華 B、小美 C 以各自雜湊及不同操作 ID J1/J2 並發呼叫 `joinRoom(K7M4PX, memberId, nickname, tokenHash, operationId, requestHash, t0)`。
- **觀測通道**：回傳及獨立連線的首次唯讀結果
- **預期輸出**：恰有一個准入成功，`members(R)` 恰好 2 席，新增 ID 對應成功者。
- **必須不變**：小明席位 A 保留。
- **預期 Red**：兩次都准入成功。
- **需求依據**：FR-002、FR-016

#### DB-03 讀回已提交棋步

- **類型**：TDD Slice
- **介面／seam**：D2／Store.createGame、addMove、moves、savedGame
- **意圖**：防止棋步寫入後讀回遺漏
- **前置條件**：Fixture「存放庫雙席」
- **輸入**：`createGame(R,G,A,t0)`，依序 `addMove(G,1,1)`、`addMove(G,2,1)`。
- **觀測通道**：回傳及獨立連線的首次唯讀結果
- **預期輸出**：`savedGame(R)` 的 G 先手 A、in_progress、勝方空；`moves(G)` 恰好是第 1、2 手第 1 欄且依序。
- **必須不變**：原雙席及分配顏色維持。
- **預期 Red**：`moves(G)` 只有第 2 手。
- **需求依據**：FR-015

#### BE-01 建房可取得房碼

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止建房回傳無法邀請的房間
- **前置條件**：環境「資料庫」、「時間」
- **輸入**：小明送出 `POST /api/online/rooms`，body `{"operationId":"00000000-0000-4000-8000-000000000101","nickname":"小明"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：201，room.id、room.code 與小明會員 ID 有值，status=waiting，只有小明一席。
- **必須不變**：無，空資料庫沒有既存房間。
- **預期 Red**：201 但 room.code 為空。
- **需求依據**：FR-001、US1-1

#### BE-02 重送建房回原收據

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止相同建房操作產生兩間房
- **前置條件**：Fixture「HTTP 等候房」
- **輸入**：小明送出 `POST /api/online/rooms`，body `{"operationId":"00000000-0000-4000-8000-000000000101","nickname":"小明"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：201，原 room.id、code、youMemberId 與 receipt。
- **必須不變**：原小明席位保留。
- **預期 Red**：第二次回應的新房 ID 不同。
- **需求依據**：FR-016

#### BE-03 房碼准入空席

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止房碼把新訪客配往別房
- **前置條件**：Fixture「HTTP 等候房」
- **輸入**：小華送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000102","code":"{code}","nickname":"小華"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：201，同一 room.id 與 code，小明、小華為不同 ID、不同顏色。
- **必須不變**：小明 ID 及席位保留。
- **預期 Red**：201 但 room.id 不同。
- **需求依據**：FR-001、US1-1

#### BE-04 重送加入回原席

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止加入操作重播分配新席
- **前置條件**：Fixture「HTTP 雙席等候」
- **輸入**：小華送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000102","code":"{code}","nickname":"小華"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：201，原加入 receipt 與 youMemberId 不變。
- **必須不變**：members 仍恰好小明、小華兩席。
- **預期 Red**：重送變成 ROOM_FULL。
- **需求依據**：FR-016

#### BE-05 第三人不能入滿房

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止滿房出現第三席
- **前置條件**：Fixture「HTTP 雙席等候」
- **輸入**：小美送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000105","code":"{code}","nickname":"小美"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`members(roomId)`
- **預期輸出**：409，code=ROOM_FULL。
- **必須不變**：Store.members 仍恰好原兩席。
- **預期 Red**：201 或可讀到第三個席位。
- **需求依據**：FR-002、US1-2

#### BE-06 未知房碼不能加入

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止不存在的房碼使訪客入房
- **前置條件**：環境「資料庫」、「時間」
- **輸入**：小美送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000106","code":"MISS66","nickname":"小美"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：404，code=ROOM_NOT_FOUND。
- **必須不變**：無，原本沒有房間。
- **預期 Red**：201 並傳回 room。
- **需求依據**：FR-002、US1-2

#### BE-07 準備屬於單一席位

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止只有一人準備就開局
- **前置條件**：Fixture「HTTP 雙席等候」
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000103"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：200，status=waiting，game=null，只有小明 ready=true。
- **必須不變**：原兩席保留。
- **預期 Red**：room.game 有值。
- **需求依據**：FR-003、US1-3

#### BE-08 雙方準備開一局空盤

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止第二位準備未建立一致空盤
- **前置條件**：Fixture「HTTP 小明已準備」；環境「先手」，分別固定小明、小華獨立執行。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000104"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：200，status=playing，棋盤 6 列各 7 空格，moveCount=0、turnNumber=1；firstMemberId 與 currentMemberId 為此列指定席。
- **必須不變**：原雙席保留。
- **預期 Red**：先手忽略指定結果或初始棋盤不空。
- **需求依據**：FR-003、US1-3

#### BE-09 相同準備不多開一局

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止同時或重播準備更換唯一棋局
- **前置條件**：Fixture「HTTP 雙席等候」；先手固定小明。
- **輸入**：併發 小明送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000103"}` 與 小華送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000104"}`；兩回應完成後先以 savedGame 唯讀取得第一次開局的 ID，再重送上述小華請求，再以新 ID 小明送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000109"}`。
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`members(roomId)`
- **預期輸出**：第一次 savedGame 即讀得開局，先手小明；後續讀得 game.id 與首次相同，重播 receipt 與原次相同。
- **必須不變**：雙席仍是原兩位。
- **預期 Red**：後續成功回應的 game.id 不同。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-10 等候時離開清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／leave、join
- **意圖**：防止補位時沿用前一席組合的準備
- **前置條件**：Fixture「HTTP 小明已準備」
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000111"}`，首讀成員後 小美送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000112","code":"{code}","nickname":"小美"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`members(roomId)`
- **預期輸出**：離開 200；首讀 members(R) 只見小明且 ready=false；補位 201，兩席小明與小美皆未準備。
- **必須不變**：小明 ID、顏色及房碼保留。
- **預期 Red**：補位前小明仍 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-11 最後離開關閉房碼

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止已關閉的空房被同房碼再次加入
- **前置條件**：Fixture「HTTP 等候房」
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000113"}`；首次讀完後 小美送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000114","code":"{code}","nickname":"小美"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`members(roomId)`
- **預期輸出**：離開 200，首讀無有效會員；以舊碼加入 404 ROOM_NOT_FOUND。
- **必須不變**：離開前無棋局，之後仍無局。
- **預期 Red**：退出後舊碼可加入。
- **需求依據**：FR-007、FR-002、US1-7

#### BE-12 合法落子依重力換手

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止合法落子落錯重力格
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000121","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`，其後 小華送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000122","gameId":"{gameId}","turnNumber":2,"columnNumber":1}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：依序 200；紅／黃按原席顏色分別出現在第 1 欄底列及其上一列；moveCount 依序 1、2，currentMemberId 依序小華、小明。
- **必須不變**：game.id、firstMemberId 與原桌兩席相同。
- **預期 Red**：第二子未堆在第一子上方。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-13 錯玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止非當前玩家有棋步
- **前置條件**：Fixture「HTTP 空盤」。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000127","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：409，code=WRONG_TURN；首次保存讀取未新增棋步。
- **必須不變**：相同房間、棋局、棋步欄序、手數與結果；兩席最後在線仍為輸入前值
- **預期 Red**：觀測到新棋步，或錯誤 code 不符。
- **需求依據**：FR-005、US1-5

#### BE-14 過時手數

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止舊手數寫入新局面
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000127","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：409，code=STALE_TURN；首次保存讀取未新增棋步。
- **必須不變**：相同房間、棋局、棋步欄序、手數與結果；兩席最後在線仍為輸入前值
- **預期 Red**：觀測到新棋步，或錯誤 code 不符。
- **需求依據**：FR-005、US1-5

#### BE-15 越界欄

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止越界欄成為棋步
- **前置條件**：Fixture「HTTP 空盤」。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000134","gameId":"{gameId}","turnNumber":1,"columnNumber":8}`；另在乾淨空盤以第 0 欄重做。
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：400，code=INVALID_COLUMN；首次保存讀取未新增棋步。
- **必須不變**：相同房間、棋局、棋步欄序、手數與結果；兩席最後在線仍為輸入前值
- **預期 Red**：觀測到新棋步，或錯誤 code 不符。
- **需求依據**：FR-005、US1-5

#### BE-16 已滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止第七顆棋寫進同一欄
- **前置條件**：Fixture「HTTP 空盤」。兩人依先後落 6 手，欄序 [3,3,3,3,3,3]。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000129","gameId":"{gameId}","turnNumber":7,"columnNumber":3}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：409，code=COLUMN_FULL；首次保存讀取未新增棋步。
- **必須不變**：相同房間、棋局、棋步欄序、手數與結果；兩席最後在線仍為輸入前值
- **預期 Red**：觀測到新棋步，或錯誤 code 不符。
- **需求依據**：FR-005、US1-5

#### BE-17 直連四

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止最後一手產生錯誤的棋局結果
- **前置條件**：Fixture「HTTP 空盤」；從小明起依序交替送出 6 手，欄序 [1,2,1,2,1,2]，全程時間 t0。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000207","gameId":"{gameId}","turnNumber":7,"columnNumber":1}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，room.status=finished，moveCount=7，第 1 欄自底第 1–4 列；result=connect_four、winnerMemberId=小明 原 ID；終局下一手及當前玩家為 null；首讀存檔結果同回應。
- **必須不變**：既有棋步仍保留原欄序與落點。
- **預期 Red**：最後一手的回應或保存裁定仍為 in_progress 或錯判結果。
- **需求依據**：FR-006、US1-6

#### BE-18 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止最後一手產生錯誤的棋局結果
- **前置條件**：Fixture「HTTP 空盤」；從小明起依序交替送出 6 手，欄序 [1,7,2,7,3,6]，全程時間 t0。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000207","gameId":"{gameId}","turnNumber":7,"columnNumber":4}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，room.status=finished，moveCount=7，底列第 1–4 欄；result=connect_four、winnerMemberId=小明 原 ID；終局下一手及當前玩家為 null；首讀存檔結果同回應。
- **必須不變**：既有棋步仍保留原欄序與落點。
- **預期 Red**：最後一手的回應或保存裁定仍為 in_progress 或錯判結果。
- **需求依據**：FR-006、US1-6

#### BE-19 右上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止最後一手產生錯誤的棋局結果
- **前置條件**：Fixture「HTTP 空盤」；從小明起依序交替送出 17 手，欄序 [5,5,3,5,7,5,1,2,6,4,3,6,7,6,4,7,1]，全程時間 t0。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000218","gameId":"{gameId}","turnNumber":18,"columnNumber":7}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，room.status=finished，moveCount=18，最後一子使小華佔第（欄，底起列）(4,1)、(5,2)、(6,3)、(7,4)；result=connect_four、winnerMemberId=小華 原 ID；終局下一手及當前玩家為 null；首讀存檔結果同回應。
- **必須不變**：既有棋步仍保留原欄序與落點。
- **預期 Red**：最後一手的回應或保存裁定仍為 in_progress 或錯判結果。
- **需求依據**：FR-006、US1-6

#### BE-20 右下斜連四

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止最後一手產生錯誤的棋局結果
- **前置條件**：Fixture「HTTP 空盤」；從小明起依序交替送出 14 手，欄序 [5,2,6,4,7,3,5,4,5,7,4,2,4,7]，全程時間 t0。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000215","gameId":"{gameId}","turnNumber":15,"columnNumber":6}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，room.status=finished，moveCount=15，最後一子使小明佔第（欄，底起列）(4,4)、(5,3)、(6,2)、(7,1)；result=connect_four、winnerMemberId=小明 原 ID；終局下一手及當前玩家為 null；首讀存檔結果同回應。
- **必須不變**：既有棋步仍保留原欄序與落點。
- **預期 Red**：最後一手的回應或保存裁定仍為 in_progress 或錯判結果。
- **需求依據**：FR-006、US1-6

#### BE-21 滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止最後一手產生錯誤的棋局結果
- **前置條件**：Fixture「HTTP 空盤」；從小明起依序交替送出 41 手，欄序 [2,1,5,6,5,7,3,6,3,3,5,6,1,1,7,4,2,4,4,4,4,2,6,7,3,1,2,7,4,2,3,7,3,2,1,6,7,1,6,5,5]，全程時間 t0。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000242","gameId":"{gameId}","turnNumber":42,"columnNumber":5}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，room.status=finished，moveCount=42，滿盤 42 顆；result=draw、winnerMemberId=null；終局下一手及當前玩家為 null；首讀存檔結果同回應。
- **必須不變**：既有棋步仍保留原欄序與落點。
- **預期 Red**：最後一手的回應或保存裁定仍為 in_progress 或錯判結果。
- **需求依據**：FR-006、US1-6

#### BE-22 滿盤仍優先連四

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止最後一手產生錯誤的棋局結果
- **前置條件**：Fixture「HTTP 空盤」；從小明起依序交替送出 41 手，欄序 [5,4,3,1,5,7,7,7,2,5,2,3,7,6,5,7,2,6,3,7,3,5,4,4,1,5,3,3,1,2,6,6,1,1,4,2,1,4,6,2,6]，全程時間 t0。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000242","gameId":"{gameId}","turnNumber":42,"columnNumber":4}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，room.status=finished，moveCount=42，滿盤 42 顆且最後一子完成連四；result=connect_four、winnerMemberId=小華 原 ID；終局下一手及當前玩家為 null；首讀存檔結果同回應。
- **必須不變**：既有棋步仍保留原欄序與落點。
- **預期 Red**：最後一手的回應或保存裁定仍為 in_progress 或錯判結果。
- **需求依據**：FR-006、US1-6

#### BE-23 終局棋步拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止終局後改寫棋盤與勝方
- **前置條件**：Fixture「HTTP 小明直連四」
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000229","gameId":"{gameId}","turnNumber":8,"columnNumber":2}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：409，code=GAME_FINISHED。
- **必須不變**：相同房間、棋局、棋步欄序、手數與結果；兩席最後在線仍為輸入前值
- **預期 Red**：保存變成八手或終局改判。
- **需求依據**：FR-005、FR-016、US1-5

#### BE-24 同一手併發重送只提交一次

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止同一操作增加第二顆棋
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：同時兩次 小明送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000230","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`；兩次回應完成後先以 moves 獨立首讀，再以原 ID 重送一次並複查 moves。
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：三次 200 且 receipt 等於原收據；重送前後各只存一手第 1 欄，成功回應 moveCount=1、下一手小華。
- **必須不變**：原棋局、先手、席位保留。
- **預期 Red**：保存出現第二手或重送取得不同收據。
- **需求依據**：FR-016、SC-003

#### BE-25 雙席取得同一手棋

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止兩位原玩家讀到分歧棋盤
- **前置條件**：Fixture「HTTP 一手」；兩席首次同步前先以 savedGame 獨立讀回原一手。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/sync`（無 body），小華送出 `POST /api/online/rooms/{roomId}/sync`（無 body）
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：雙方 200；同房同 game.id、棋盤、moveCount=1、小華下一手；各自 youMemberId 符合其原 ID。
- **必須不變**：已保存一手及原席。
- **預期 Red**：一頁 moveCount=0 或各自 turnNumber 不同。
- **需求依據**：FR-004、US1-4

#### FE-01 兩頁同房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上房間及棋盤
- **意圖**：防止獨立頁面無法共同完成一局
- **前置條件**：環境「瀏覽器」、「先手」固定小明。
- **輸入**：
  1. 小明選「線上雙人」，輸入暱稱「小明」，按「建立房間」。
  2. 小華獨立頁輸入暱稱「小華」及小明畫面房碼，按「加入房間」。
  3. 小明按「準備」，小華按「準備」。
  4. 自小明起兩頁輪流點欄 [1,2,1,2,1,2,1]；每手看到上一手確認再點。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：
  1. 看到系統房碼、小明第一席及「等待朋友加入」。
  2. 兩頁看到相同房碼，兩個不同席位。
  3. 兩頁同一空盤、0 手，小明可落子、小華等待。
  4. 每一手後兩頁手數和棋子一致、只允許下一位；第七手兩頁看到「小明獲勝」及相同棋盤，兩端各欄均不可用。
- **必須不變**：本流程開始後房碼與原席位維持。
- **預期 Red**：第七手後任一頁無勝方、不同勝方或仍可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照延遲不回復棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤同步
- **意圖**：防止晚到舊版本覆寫新棋步
- **前置條件**：Fixture「雙頁新局」；截留小明頁 0 手同步回應，暫停兩頁接收其餘後續同步回應。
- **輸入**：小明點第 1 欄；小明頁收到落子成功並顯示同房 1 手後，釋放該頁先前的 0 手同步回應。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：在舊回應送達小明頁後，首次可見狀態仍是第 1 欄底棋、1 手和「等待對手落子」，且未出現 0 手畫面。
- **必須不變**：第 1 欄棋子、當前玩家及手數維持釋放前值。
- **預期 Red**：釋放後畫面回到 0 手。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人仍可輪替

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止同機雙人模式失去本機輪替
- **前置條件**：環境「瀏覽器」。
- **輸入**：按「同機雙人」，依序點第 1、2 欄。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：棋盤第 1、2 欄底各一顆，交替紅黃。
- **必須不變**：無，開始前沒有棋局。
- **預期 Red**：棋盤只出現一顆棋或兩顆同色。
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰仍可走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止玩家走棋後電腦沒有回應
- **前置條件**：環境「瀏覽器」。
- **輸入**：按「人機對戰」，玩家點第 4 欄。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：玩家第 4 欄落棋；電腦走棋期間停止輸入，完成後看到一顆電腦棋。
- **必須不變**：已落下的玩家棋保留。
- **預期 Red**：只顯示玩家一手，沒有電腦棋。
- **需求依據**：FR-017、US1-8

#### FE-05 正確顯示線上桌遊配色

- **類型**：TDD Slice
- **介面／seam**：F1、F2／棋盤
- **意圖**：防止線上棋色與畫面混淆
- **前置條件**：Fixture「雙頁新局」。
- **輸入**：小明點第 1 欄，小華點第 2 欄。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：可見背景 #0B1630、紅棋 #F76472、黃棋 #FFD15C；字體順序以 system-ui 開頭並含 sans-serif；可讀出座位文字。
- **必須不變**：既有背景與字體從空盤到落子相同。
- **預期 Red**：兩棋色相同或背景改為非指定顏色。
- **需求依據**：FR-018、US1-8

#### FE-06 對手在兩秒內看到已確認的一手

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙頁同步
- **意圖**：防止已確認棋步延遲超過兩秒
- **前置條件**：Fixture「雙頁新局」；環境「本機同步」。
- **輸入**：小明點第 1 欄一次。記成功落子回應與小華首次同時可見棋步及新回合的時間。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：從小明成功回應起至小華看到第 1 欄底棋、手數 1 及「輪到你了」，耗時 ≤ 2 秒。
- **必須不變**：同一房碼及棋局。
- **預期 Red**：小華在兩秒後才看到兩項結果。
- **需求依據**：NFR-001、SC-002


### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、SC-004、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：FE-07

#### DB-04 定時評估獨立保存逾時

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.assessRooms
- **意圖**：防止沒有玩家請求時漏寫逾時
- **前置條件**：Fixture「隔離時限棋局」；棋步 [1]，小華 t26 同步，關閉 HTTP 與頁面後移至 t30。
- **輸入**：直接呼叫 `OnlineRoomStore.assessRooms(時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：首次 savedGame result=timeout，winner=小華；未以同步補寫。
- **必須不變**：棋步 [1]，最後在線仍為小明 t0、小華 t26。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 無請求下第二個期限到達作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.assessRooms
- **意圖**：防止兩席均到期仍等待
- **前置條件**：Fixture「隔離時限棋局」；棋步 [1]，小華 t20 同步，關閉 HTTP 與頁面。令時鐘 t30。
- **輸入**：先 `assessRooms(時鐘 t30)` 並唯讀，再 `assessRooms(時鐘 t50)` 並唯讀。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：t30 savedGame=in_progress 無勝方，t50 savedGame=void 無勝方。
- **必須不變**：[1] 與小明 t0、小華 t20 維持。
- **預期 Red**：t50 仍為 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-06 sync｜小明逾期，乙末次 t26，保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync
- **意圖**：防止 sync 漏掉該席位條件所要求的 timeout 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t26，停用所有頁面請求。用兩個獨立房間，分別令目標操作恰於 t30、t30.001 執行。
- **輸入**：分別直接呼叫 `OnlineRoomStore.sync(R, 小明雜湊, 時鐘 t30)` 或 `OnlineRoomStore.sync(R, 小明雜湊, 時鐘 t30.001)`，每房只做一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=timeout、winner=小華。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 sync｜小明逾期，乙末次 t20，保存 in_progress

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync
- **意圖**：防止 sync 漏掉該席位條件所要求的 in_progress 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t20，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.sync(R, 小明雜湊, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=in_progress、winner=null。同次回傳的 Room.status=paused，甲最後在線仍 t0。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀出現終局，或同次同步快照仍為 playing。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 sync｜小明逾期，乙末次 t0，保存 void

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync
- **意圖**：防止 sync 漏掉該席位條件所要求的 void 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t0，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.sync(R, 小明雜湊, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=void、winner=null。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 sync｜小華可返回，乙末次 t20，保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync
- **意圖**：防止 sync 漏掉該席位條件所要求的 timeout 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1]。小明最後在線 t0，小華最後在線 t20，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.sync(R, 小華雜湊, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=timeout、winner=小華。同步完成後小華末次在線 t30，原會員不變。
- **必須不變**：棋步依序仍為 [1]；小明最後在線仍是 t0。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-10 moves｜小明逾期，乙末次 t26，保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play
- **意圖**：防止 play 漏掉該席位條件所要求的 timeout 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t26，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.play(R, 小明雜湊, 00000000-0000-4000-8000-000000000310, 摘要 M310, G, 3, 2, t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=timeout、winner=小華。原棋步不增。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 moves｜小華有效，乙末次 t26，保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play
- **意圖**：防止 play 漏掉該席位條件所要求的 timeout 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1]。小明最後在線 t0，小華最後在線 t26，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.play(R, 小華雜湊, 00000000-0000-4000-8000-000000000311, 摘要 M311, G, 2, 2, t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=timeout、winner=小華。原棋步不增。
- **必須不變**：棋步保持欄序 [1]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 moves｜小明逾期，乙末次 t20，保存 in_progress

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play
- **意圖**：防止 play 漏掉該席位條件所要求的 in_progress 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t20，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.play(R, 小明雜湊, 00000000-0000-4000-8000-000000000312, 摘要 M312, G, 3, 2, t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=in_progress、winner=null。原棋步不增。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀提早終局、刷新不應續期的席位，或棋步多一手。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 moves｜小華有效，乙末次 t20，保存 in_progress

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play
- **意圖**：防止 play 漏掉該席位條件所要求的 in_progress 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1]。小明最後在線 t0，小華最後在線 t20，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.play(R, 小華雜湊, 00000000-0000-4000-8000-000000000313, 摘要 M313, G, 2, 2, t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=in_progress、winner=null。原棋步不增。
- **必須不變**：棋步保持欄序 [1]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀提早終局、刷新不應續期的席位，或棋步多一手。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 moves｜小明逾期，乙末次 t0，保存 void

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play
- **意圖**：防止 play 漏掉該席位條件所要求的 void 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t0，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.play(R, 小明雜湊, 00000000-0000-4000-8000-000000000314, 摘要 M314, G, 3, 2, t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=void、winner=null。原棋步不增。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 leave｜小明逾期，乙末次 t26，保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止 leave 漏掉該席位條件所要求的 timeout 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t26，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.leave(R, 小明雜湊, 00000000-0000-4000-8000-000000000320, 摘要 L320, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=timeout、winner=小華。首讀原席位仍在。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 leave｜小華有效，乙末次 t26，保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止 leave 漏掉該席位條件所要求的 timeout 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1]。小明最後在線 t0，小華最後在線 t26，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.leave(R, 小華雜湊, 00000000-0000-4000-8000-000000000321, 摘要 L321, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=timeout、winner=小華。首讀小華已離席，裁定仍屬小華。
- **必須不變**：棋步保持欄序 [1]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-17 leave｜小明逾期，乙末次 t20，保存 in_progress

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止 leave 漏掉該席位條件所要求的 in_progress 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t20，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.leave(R, 小明雜湊, 00000000-0000-4000-8000-000000000322, 摘要 L322, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=in_progress、winner=null。首讀原兩席仍在。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀提早終局、刷新不應續期的席位，或棋步多一手。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-18 leave｜小華有效，乙末次 t20，保存 resignation

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止 leave 漏掉該席位條件所要求的 resignation 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1]。小明最後在線 t0，小華最後在線 t20，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.leave(R, 小華雜湊, 00000000-0000-4000-8000-000000000323, 摘要 L323, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=resignation、winner=小明。首讀小華已離席。
- **必須不變**：棋步保持欄序 [1]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-19 leave｜小明逾期，乙末次 t0，保存 void

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止 leave 漏掉該席位條件所要求的 void 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t0，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.leave(R, 小明雜湊, 00000000-0000-4000-8000-000000000324, 摘要 L324, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，目標命令完成（含拒絕）後才以獨立連線首讀，查詢前不再發出其他指令。
- **預期輸出**：首次 savedGame 的 result=void、winner=null。首讀原兩席仍在。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-20 期限前最後一瞬可回原席

- **類型**：TDD Slice
- **介面／seam**：B3、D3／Store.sync
- **意圖**：防止把未達 30 秒當成逾時
- **前置條件**：Fixture「隔離時限棋局」；[1]，小華 t26 同步，切斷頁面並關 HTTP。
- **輸入**：在 t29.999 小明雜湊直接呼叫 `OnlineRoomStore.sync(R, 小明雜湊, 時鐘 t29.999)`。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：首讀小明原席 lastSeenAt=t29.999；同步回傳 playing。
- **必須不變**：小華 t26、原棋步 [1] 及棋局 R/G 未改。
- **預期 Red**：小明 lastSeenAt 仍 t0 或回傳逾時終局。
- **需求依據**：FR-010、FR-011、US2-3

#### DB-21 存放庫行棋跨 5 秒門檻

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止落子結論倚賴排程先處理暫離
- **前置條件**：Fixture「隔離時限棋局」；欄序 [1]，小明 t0、小華 t4 以原身分同步；關閉 HTTP 與所有頁面後才推進時鐘。每個時點使用新房。
- **輸入**：以小華原憑證摘要、操作 ID `00000000-0000-4000-8000-000000000308`、欄 2 第 2 手的請求摘要與原 R/G 呼叫 `OnlineRoomStore.play`。三個房間分別指定 t4.999、t5、t5.001，各房僅呼叫一次。
- **觀測通道**：待目標命令完成（含拒絕），在任何同步或評估之前以獨立連線讀 `OnlineRoomStore.moves(G)`、`savedGame(R)`、`members(R)`。Store 失敗不以 HTTP 代碼斷言。
- **預期輸出**：t4.999 首讀棋步欄序為 [1,2]；t5、t5.001 兩個首讀均為 [1]。三個房間都尚無終局。
- **必須不變**：同一房內先手、第 1 手、原棋局及雙席身分保留；小明仍 t0、小華仍 t4。
- **預期 Red**：無排程時 t5 完成後讀到新存第 2 手，或 t4.999 已錯誤擋住第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-26 自願離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止對局離開未留下認輸裁定
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000301"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，receipt.result=resignation、winnerMemberId=小華，首讀保存同結果。
- **必須不變**：原棋步 [1]、手數 1。
- **預期 Red**：200 但首讀仍 in_progress。
- **需求依據**：FR-008、US2-1

#### BE-27 重送離開維持原裁定

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止離開重送重新裁定
- **前置條件**：Fixture「HTTP 一手」；小明已送離開（操作 00000000-0000-4000-8000-000000000301）且收到原收據。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000301"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，原 receipt，room=null；savedGame 仍為 resignation、小華勝。
- **必須不變**：唯一原勝方及棋步。
- **預期 Red**：重送改判或不回原收據。
- **需求依據**：FR-016、FR-008

#### BE-28 4.999 秒的落子邊界

- **類型**：TDD Slice
- **介面／seam**：B2、B3／moves
- **意圖**：防止暫離門檻在錯誤時點禁止行棋
- **前置條件**：Fixture「HTTP 一手」；小明 t0、小華 t4 同步，之後無頁面請求。固定時鐘 t4.999。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000308","gameId":"{gameId}","turnNumber":2,"columnNumber":2}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：落子成功（200），首讀棋步增至 2，小明仍 t0、小華仍 t4。
- **必須不變**：兩席既有最後在線時間不更新；第 1 步保留。
- **預期 Red**：回應為 GAME_PAUSED，與該門檻應有結果不同。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-29 5 秒的落子邊界

- **類型**：TDD Slice
- **介面／seam**：B2、B3／moves
- **意圖**：防止暫離門檻在錯誤時點禁止行棋
- **前置條件**：Fixture「HTTP 一手」；小明 t0、小華 t4 同步，之後無頁面請求。固定時鐘 t5。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000308","gameId":"{gameId}","turnNumber":2,"columnNumber":2}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：409，code=GAME_PAUSED，不增加棋步。
- **必須不變**：兩席既有最後在線時間不更新；第 1 步保留。
- **預期 Red**：回應為 200，與該門檻應有結果不同。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-30 5.001 秒的落子邊界

- **類型**：TDD Slice
- **介面／seam**：B2、B3／moves
- **意圖**：防止暫離門檻在錯誤時點禁止行棋
- **前置條件**：Fixture「HTTP 一手」；小明 t0、小華 t4 同步，之後無頁面請求。固定時鐘 t5.001。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000308","gameId":"{gameId}","turnNumber":2,"columnNumber":2}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：409，code=GAME_PAUSED，不增加棋步。
- **必須不變**：兩席既有最後在線時間不更新；第 1 步保留。
- **預期 Red**：回應為 200，與該門檻應有結果不同。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-31 HTTP sync｜小明逾期，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止 HTTP sync 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t26。停用頁面請求，目標時鐘 t30。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/sync`（無 body）
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 200；首讀 result=timeout，winner=小華。同步快照 status=finished；小明 canAct=false。
- **必須不變**：棋步原欄序 [1,2] 保留；小明 t0、小華 t26，雙席保留。
- **預期 Red**：回應錯誤授予小明 canAct，或首讀尚無 timeout。
- **需求依據**：FR-010、US2-4

#### BE-32 HTTP sync｜小明逾期，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止 HTTP sync 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t20。停用頁面請求，目標時鐘 t30。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/sync`（無 body）
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 200；首讀 result=in_progress，winner=null。同步快照 status=paused；小明 canAct=false。
- **必須不變**：棋步原欄序 [1,2] 保留；小明 t0、小華 t20，雙席保留。
- **預期 Red**：回應為 playing、canAct=true，或首讀已有勝方。
- **需求依據**：FR-010、US2-4

#### BE-33 HTTP sync｜小明逾期，乙末次 t0

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止 HTTP sync 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t0。停用頁面請求，目標時鐘 t30。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/sync`（無 body）
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 200；首讀 result=void，winner=null。同步快照 status=finished；小明 canAct=false。
- **必須不變**：棋步原欄序 [1,2] 保留；兩席均 t0，雙席保留。
- **預期 Red**：回應未 finished，或首讀未保存 void。
- **需求依據**：FR-010、US2-4

#### BE-34 HTTP sync｜小華有效，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止 HTTP sync 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1]，小明最後在線 t0，小華 t20。停用頁面請求，目標時鐘 t30。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/sync`（無 body）
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 200；首讀 result=timeout，winner=小華。同步快照 status=finished；原小華會員仍在，且最後在線為 t30。
- **必須不變**：棋步原欄序 [1] 保留；小明仍 t0、原兩席 ID 保留。
- **預期 Red**：首讀小華仍 t20 或結果尚未 timeout。
- **需求依據**：FR-010、US2-4

#### BE-35 HTTP moves｜小明逾期，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止 HTTP moves 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t26。停用頁面請求，目標時鐘 t30。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000340","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 result=timeout，winner=小華。
- **必須不變**：棋步原欄序 [1,2] 保留；小明 t0、小華 t26、原兩席保留。
- **預期 Red**：以 403 拒絕卻首讀尚無 timeout，或出現第 3 手。
- **需求依據**：FR-010、US2-4

#### BE-36 HTTP moves｜小華有效，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止 HTTP moves 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1]，小明最後在線 t0，小華 t26。停用頁面請求，目標時鐘 t30。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000340","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 409 GAME_FINISHED；首讀 result=timeout，winner=小華。
- **必須不變**：棋步原欄序 [1] 保留；小明 t0、小華 t26、原兩席保留。
- **預期 Red**：先接受第 2 手，或只回 GAME_FINISHED 而首讀尚無 timeout。
- **需求依據**：FR-010、US2-4

#### BE-37 HTTP moves｜小明逾期，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止 HTTP moves 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t20。停用頁面請求，目標時鐘 t30。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000340","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 result=in_progress，winner=null。
- **必須不變**：棋步原欄序 [1,2] 保留；小明 t0、小華 t20、原兩席保留。
- **預期 Red**：過期的甲得到 200 或首讀多第 3 手。
- **需求依據**：FR-010、US2-4

#### BE-38 HTTP moves｜小華有效，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止 HTTP moves 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1]，小明最後在線 t0，小華 t20。停用頁面請求，目標時鐘 t30。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000340","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 409 GAME_PAUSED；首讀 result=in_progress，winner=null。
- **必須不變**：棋步原欄序 [1] 保留；小明 t0、小華 t20、原兩席保留。
- **預期 Red**：落子被誤當返回，小華最後在線更新至 t30 並判 timeout。
- **需求依據**：FR-010、US2-4

#### BE-39 HTTP moves｜小明逾期，乙末次 t0

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止 HTTP moves 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t0。停用頁面請求，目標時鐘 t30。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000340","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 result=void，winner=null。
- **必須不變**：棋步原欄序 [1,2] 保留；兩席均 t0、原兩席保留。
- **預期 Red**：HTTP 拒絕但首讀尚未作廢。
- **需求依據**：FR-010、US2-4

#### BE-40 HTTP leave｜小明逾期，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止 HTTP leave 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t26。停用頁面請求，目標時鐘 t30。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000341"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 result=timeout，winner=小華。
- **必須不變**：棋步原欄序 [1,2] 保留；小明 t0、小華 t26、原兩席保留。
- **預期 Red**：拒絕回應後小明已離席，或首讀仍未裁定。
- **需求依據**：FR-010、US2-4

#### BE-41 HTTP leave｜小華有效，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止 HTTP leave 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1]，小明最後在線 t0，小華 t26。停用頁面請求，目標時鐘 t30。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000341"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 200；首讀 result=timeout，winner=小華。 首讀小華已離席，回應 room=null。
- **必須不變**：棋步原欄序 [1] 保留；小明仍 t0 且席位保留。
- **預期 Red**：將先發生的逾時覆蓋為 resignation，或未實際離席。
- **需求依據**：FR-010、US2-4

#### BE-42 HTTP leave｜小明逾期，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止 HTTP leave 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t20。停用頁面請求，目標時鐘 t30。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000341"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 result=in_progress，winner=null。
- **必須不變**：棋步原欄序 [1,2] 保留；小明 t0、小華 t20、原兩席保留。
- **預期 Red**：小明已離席，或首讀錯判 resignation。
- **需求依據**：FR-010、US2-4

#### BE-43 HTTP leave｜小華有效，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止 HTTP leave 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1]，小明最後在線 t0，小華 t20。停用頁面請求，目標時鐘 t30。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000341"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 200；首讀 result=resignation，winner=小明。 首讀小華已離席，回應 room=null。
- **必須不變**：棋步原欄序 [1] 保留；小明仍 t0 且席位保留。
- **預期 Red**：先把離開當作返回，令小華勝；或已回應卻無已提交認輸。
- **需求依據**：FR-010、US2-4

#### BE-44 HTTP leave｜小明逾期，乙末次 t0

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止 HTTP leave 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t0。停用頁面請求，目標時鐘 t30。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000341"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不准補發同步；排程可能已先評估，歸因另見風險）。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 result=void，winner=null。
- **必須不變**：棋步原欄序 [1,2] 保留；兩席均 t0、原兩席保留。
- **預期 Red**：拒絕回應後小明已離席，或首讀尚未作廢。
- **需求依據**：FR-010、US2-4

#### BE-45 超過期限返回不更新

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止 30 秒後返回重設期限
- **前置條件**：Fixture「HTTP 時限棋局」；原棋步欄序 [1]，小明 t0、小華 t26，時鐘 t30.001。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/sync`（無 body）
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，status=finished，result=timeout，小華勝，canAct=false；首讀小明仍 t0。
- **必須不變**：一手棋與現有原席 ID。
- **預期 Red**：小明 lastSeenAt=t30.001 或 game 未終局。
- **需求依據**：FR-010、US2-4

#### BE-46 HTTP 重啟沿用原房原時間

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止重啟把原席和棋局換掉
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1]；小明 t0、小華 t26。關後端，保留同一資料庫與時鐘。
- **輸入**：在 t29.999 重啟後端並固定時鐘。放行小明首個原憑證操作，送出 `POST /api/online/rooms/{roomId}/sync`（無 body） 返回。
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，原 room.id、youMemberId、game.id、棋步 [1]、moveCount=1、下一手小華、in_progress。
- **必須不變**：小華最後在線 t26、原先手和棋局。
- **預期 Red**：重啟回傳未知會員、空盤或新棋局 ID。
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### BE-47 新憑證不能接管原位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／join、sync
- **意圖**：防止房碼被當成原座位憑證
- **前置條件**：Fixture「HTTP 時限棋局」；小明暫離，時鐘 t10。
- **輸入**：小美送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000359","code":"{code}","nickname":"小美"}`，小美以自身憑證送出 `POST /api/online/rooms/{roomId}/sync`（無 body）。
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：加入遭拒，不能取得小明 ID；同步 403 ROOM_FORBIDDEN。
- **必須不變**：小明原 ID 與 t0 保存值不變。
- **預期 Red**：小美取得小明原席或原盤快照。
- **需求依據**：FR-011、US2-3

#### FE-07 一手後暫離、返回及逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3／雙頁續局
- **意圖**：防止原頁重連不能續接已確認棋局
- **前置條件**：Fixture「雙頁新局」；環境「時間」。
- **輸入**：
  1. 小明點第 1 欄。
  2. 阻止小明頁面發送同步。小華於 t4 成功同步；令時鐘到 t5，讓小華下一次同步完成。
  3. 在 t29 前重整小明原頁；先讓小華同步保持在線，再放行小明首次原身分同步。
  4. 另建獨立新局並下一手，第 1 位停止頁面同步，使其末次 t0；對手於 t26 同步，在 t30 觀察裁定。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：
  1. 兩頁見 1 手，小華可落子。
  2. 小華看到「等待重連」、原盤 1 手，欄位停用。
  3. 小明原席和一手盤回來，小華仍輪到下一手。
  4. 在線存活者看到對手重連已逾時、自己獲勝且棋盤鎖定。
- **必須不變**：各組內已確認棋步與原席識別維持。
- **預期 Red**：重整取得另一席，或到期畫面仍允許落子。
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-08 對手看見主動離開的認輸

- **類型**：TDD Slice
- **介面／seam**：F3／離開確認
- **意圖**：防止認輸未通知對手可見結果
- **前置條件**：Fixture「雙頁新局」。
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：小華畫面顯示「小華獲勝。小明已認輸」，欄位鎖定。
- **必須不變**：原局盤面保留。
- **預期 Red**：小華仍可落子。
- **需求依據**：FR-008、US2-1


### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US2-4、US3-1、US3-2、US3-3
- **Independent Test**：FE-09

#### BE-48 同房訊息依順序讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止同樣兩筆訊息在兩席讀成不同順序
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000401","messageText":"你好"}`；小華送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000402","messageText":"下一手"}`；分別讀取訊息。
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由案例指定的仍具會籍觀察者查詢；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：小明和小華的 GET 都是 200；兩席相同清單恰好是 (1,小明,你好)、(2,小華,下一手)，含原發訊者 ID；savedGame 原一手。
- **必須不變**：棋盤與下一手小華。
- **預期 Red**：任一席顛倒順序、漏訊息或改寫棋步。
- **需求依據**：FR-012、SC-005、US3-1

#### BE-49 服務重啟後原房訊息及終局一致

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D4／GET messages、sync
- **意圖**：防止重啟只復原棋局卻遺失訊息
- **前置條件**：Fixture「HTTP 小明直連四」；環境「時間」；小華送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000411","messageText":"下次見"}`。
- **輸入**：關閉再重啟後端保留資料庫與 t0；兩席以原憑證 GET 訊息，再以 sync 讀原局。
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由案例指定的仍具會籍觀察者查詢；sync 回應及 首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：兩席皆 200，同樣一筆 (1,小華,下次見)，同樣保存 7 手 connect_four、小明勝。
- **必須不變**：原房、棋局、會員 ID、已確認欄序、結果與訊息順序。
- **預期 Red**：任一原席讀回空清單。
- **需求依據**：FR-012、FR-015、US3-1

#### BE-50 純空白的訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止空白被當成一則房內訊息
- **前置條件**：Fixture「HTTP 兩則訊息」。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000412","messageText":"  "}`
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由案例指定的仍具會籍觀察者查詢；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：400，code=MESSAGE_BLANK；首讀仍只有原 2 則。
- **必須不變**：原兩則內容與順序、原棋步。
- **預期 Red**：HTTP 200 或清單多一則。
- **需求依據**：FR-013、US3-2

#### BE-51 99 Unicode 碼位的訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止聊天字數門檻使用錯誤字串單位
- **前置條件**：Fixture「HTTP 兩則訊息」。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000412","messageText":"😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀"}`
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由案例指定的仍具會籍觀察者查詢；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200；首讀多一筆第 3 則，內容逐碼位相同。
- **必須不變**：原兩則內容與順序、原棋步。
- **預期 Red**：長度合法的文字遭拒。
- **需求依據**：FR-013、US3-2

#### BE-52 100 Unicode 碼位的訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止聊天字數門檻使用錯誤字串單位
- **前置條件**：Fixture「HTTP 兩則訊息」。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000412","messageText":"😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀"}`
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由案例指定的仍具會籍觀察者查詢；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200；首讀多一筆第 3 則，內容逐碼位相同。
- **必須不變**：原兩則內容與順序、原棋步。
- **預期 Red**：長度合法的文字遭拒。
- **需求依據**：FR-013、US3-2

#### BE-53 101 Unicode 碼位的訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止聊天字數門檻使用錯誤字串單位
- **前置條件**：Fixture「HTTP 兩則訊息」。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000412","messageText":"好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好"}`
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由案例指定的仍具會籍觀察者查詢；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：400，code=MESSAGE_TOO_LONG；首讀仍只有原 2 則。
- **必須不變**：原兩則內容與順序、原棋步。
- **預期 Red**：HTTP 200 或清單多一則。
- **需求依據**：FR-013、US3-2

#### BE-54 房外訪客不得讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止房外憑證取得聊天室權限
- **前置條件**：Fixture「HTTP 兩則訊息」；小美只有房碼及自己憑證。
- **輸入**：小美以自身憑證送出 `GET /api/online/rooms/{roomId}/messages`。
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由案例指定的仍具會籍觀察者查詢；房外 HTTP 回應
- **預期輸出**：403，code=ROOM_FORBIDDEN，回應無訊息資料。
- **必須不變**：由小明合法 GET 首讀，原 2 則依序存在。
- **預期 Red**：房外回應含任一筆或房內新增小美訊息。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-55 房外訪客不得傳訊

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止房外憑證取得聊天室權限
- **前置條件**：Fixture「HTTP 兩則訊息」；小美只有房碼及自己憑證。
- **輸入**：小美送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000413","messageText":"不在房"}`
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由案例指定的仍具會籍觀察者查詢；房外 HTTP 回應
- **預期輸出**：403，code=ROOM_FORBIDDEN，回應無訊息資料。
- **必須不變**：由小明合法 GET 首讀，原 2 則依序存在。
- **預期 Red**：房外回應含任一筆或房內新增小美訊息。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-56 同一訊息操作重送只留一則

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止重複訊息增加新的順序號
- **前置條件**：Fixture「HTTP 兩則訊息」。
- **輸入**：併發兩次 小明送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000414","messageText":"確認"}`，兩次回應完成後先由小華 GET 訊息，再原樣重送一次。
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由案例指定的仍具會籍觀察者查詢；HTTP 收據
- **預期輸出**：三次 200、receipt.message 等於第 3 則同一序號；重送前後的 GET 均恰好增加同一則。
- **必須不變**：原兩則順序與原棋局。
- **預期 Red**：清單有第 4 則重複訊息。
- **需求依據**：FR-016、FR-012

#### BE-57 操作識別不能改內容

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止使用同一操作 ID 改寫原訊息
- **前置條件**：Fixture「HTTP 兩則訊息」。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000401","messageText":"改寫"}`
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由案例指定的仍具會籍觀察者查詢；HTTP 回應
- **預期輸出**：409，code=OPERATION_CONFLICT，首讀仍兩則。
- **必須不變**：首筆仍是「你好」。
- **預期 Red**：收到 200 或原文字變成「改寫」。
- **需求依據**：FR-016

#### BE-58 到期時傳訊｜小明逾期，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST/GET messages
- **意圖**：防止送訊時套用錯誤期限與棋局結果
- **前置條件**：Fixture「HTTP 時限棋局」；已有棋步 [1]，小明最後在線 t0、小華 t26；環境「時間」 t30。停用兩頁同步與其他指令，原訊息為空清單。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000420","messageText":"到期檢查"}`
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首次 `GET /api/online/rooms/{roomId}/messages`，以小華原憑證查詢；同步不得作首次讀取。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；savedGame result=timeout，winner=小華。拒絕回應不得有訊息收據；小華 GET 200，訊息仍空。
- **必須不變**：原棋步 [1]、原兩席最後在線值保留。
- **預期 Red**：HTTP 403 正確但首讀仍 in_progress，或小華 GET 讀到一則訊息。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-59 到期時傳訊｜小華有效，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST/GET messages
- **意圖**：防止送訊時套用錯誤期限與棋局結果
- **前置條件**：Fixture「HTTP 時限棋局」；已有棋步 [1]，小明最後在線 t0、小華 t26；環境「時間」 t30。停用兩頁同步與其他指令，原訊息為空清單。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000420","messageText":"到期檢查"}`
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首次 `GET /api/online/rooms/{roomId}/messages`，以小華原憑證查詢；同步不得作首次讀取。
- **預期輸出**：HTTP 200；savedGame result=timeout，winner=小華。同次 room.status=finished；小華 GET 200 恰好一則序號 1、原小華 ID、「到期檢查」。
- **必須不變**：原棋步 [1]、原兩席最後在線值保留。
- **預期 Red**：HTTP 200 但首讀仍 in_progress，或小華末次在線被寫成 t30。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-60 到期時傳訊｜小明逾期，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST/GET messages
- **意圖**：防止送訊時套用錯誤期限與棋局結果
- **前置條件**：Fixture「HTTP 時限棋局」；已有棋步 [1]，小明最後在線 t0、小華 t20；環境「時間」 t30。停用兩頁同步與其他指令，原訊息為空清單。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000420","messageText":"到期檢查"}`
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首次 `GET /api/online/rooms/{roomId}/messages`，以小華原憑證查詢；同步不得作首次讀取。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；savedGame result=in_progress，winner=null。拒絕回應不得有訊息收據；小華 GET 200，訊息仍空。
- **必須不變**：原棋步 [1]、原兩席最後在線值保留。
- **預期 Red**：HTTP 403 正確但小華 GET 讀到一則訊息；或尚應等待卻已裁定。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-61 到期時傳訊｜小華有效，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST/GET messages
- **意圖**：防止送訊時套用錯誤期限與棋局結果
- **前置條件**：Fixture「HTTP 時限棋局」；已有棋步 [1]，小明最後在線 t0、小華 t20；環境「時間」 t30。停用兩頁同步與其他指令，原訊息為空清單。
- **輸入**：小華送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000420","messageText":"到期檢查"}`
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首次 `GET /api/online/rooms/{roomId}/messages`，以小華原憑證查詢；同步不得作首次讀取。
- **預期輸出**：HTTP 200；savedGame result=in_progress，winner=null。同次 room.status=paused；小華 GET 200 恰好一則序號 1、原小華 ID、「到期檢查」。
- **必須不變**：原棋步 [1]、原兩席最後在線值保留。
- **預期 Red**：發訊被視為同步，小華 t30 且錯判 timeout。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-62 到期時傳訊｜小明逾期，乙末次 t0

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST/GET messages
- **意圖**：防止送訊時套用錯誤期限與棋局結果
- **前置條件**：Fixture「HTTP 時限棋局」；已有棋步 [1]，小明最後在線 t0、小華 t0；環境「時間」 t30。停用兩頁同步與其他指令，原訊息為空清單。
- **輸入**：小明送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000420","messageText":"到期檢查"}`
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；另觀測該 POST 的 HTTP 狀態與錯誤回應；同步不得作首次讀取。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；savedGame result=void，winner=null。拒絕回應不含訊息或訊息收據；雙席逾期時無已知獨立有權的讀者，訊息副作用見風險。
- **必須不變**：原棋步 [1]，小明 t0、小華 t0，原兩席保留。
- **預期 Red**：HTTP 403 正確但首讀仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### FE-09 雙頁訊息、房外限制與重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天與原頁重整
- **意圖**：防止房內兩頁和原頁重整後訊息不一致
- **前置條件**：Fixture「雙頁新局」；小明已落第 1 欄，環境「瀏覽器」另開第三個獨立情境。原頁重整在已確認棋步與兩則訊息後，令業務時鐘在重連期限內；重整前記錄原房碼、原席名稱與手數。
- **輸入**：
  1. 小明在聊天室填「你好」並送出，小華看到後填「下一手」並送出。
  2. 小明重整原頁後返回。
  3. 第三頁小美只有相同房碼、無原房席憑證，嘗試加入及讀取聊天。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：
  1. 兩頁同樣順序顯示小明「你好」及小華「下一手」。
  2. 重整頁回到原房碼、原座位，同順序和同發訊者；第 1 欄底格仍一顆棋、手數 1，輪到小華。
  3. 第三頁沒有房內聊天室及 0 則訊息，也取不到原座位。
- **必須不變**：棋盤與回合全程保持，原房席位保持。
- **預期 Red**：重整後少一則、倒序或第三頁看到內容。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-10 標記字元只顯示文字

- **類型**：TDD Slice
- **介面／seam**：F4／訊息清單
- **意圖**：防止將含標記訊息當成 HTML
- **前置條件**：Fixture「雙頁新局」。
- **輸入**：小明在訊息欄輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：小華畫面顯示整個原字串 `<b>將軍</b>`，訊息內容為文字且無由原字串建立的 b 元素。
- **必須不變**：棋盤仍空，先手與當前回合保留。
- **預期 Red**：小華只看到粗體「將軍」。
- **需求依據**：FR-014、US3-3

#### FE-11 空白聊天保留清單

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止無效草稿送出後消失
- **前置條件**：Fixture「雙頁新局」。
- **輸入**：小明輸入兩個空格，按送出。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：顯示「請輸入訊息」，保留原草稿。
- **必須不變**：原清單無新訊息。
- **預期 Red**：沒有錯誤提示或空白成為一則。
- **需求依據**：FR-013、US3-2

#### FE-12 超長聊天提示上限

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止超長訊息沒有錯誤回饋
- **前置條件**：Fixture「雙頁新局」。
- **輸入**：小明輸入 101 個「好」，按送出。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：顯示「訊息最多 100 字」，保留草稿。
- **必須不變**：原清單無新訊息。
- **預期 Red**：超長草稿消失或加入訊息清單。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙頁 ≤ 2 秒可見 | 前端 TDD Slice | FE-06 | 每次有效落子有可直接斷言的硬門檻。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | DB-02、BE-05、BE-06、BE-11 |
| FR-003 | US1 | BE-07、BE-08、BE-09、FE-01 |
| FR-004 | US1 | BE-12、BE-25、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-12、BE-13、BE-14、BE-15、BE-16、BE-23、DB-21、BE-28、BE-29、BE-30 |
| FR-006 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01 |
| FR-007 | US1 | BE-10、BE-11 |
| FR-008 | US2 | BE-26、BE-27、FE-08 |
| FR-009 | US2 | DB-21、BE-28、BE-29、BE-30、FE-07 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、FE-07、BE-58、BE-59、BE-60、BE-61、BE-62 |
| FR-011 | US2 | DB-20、BE-46、BE-47、FE-07 |
| FR-012 | US3 | BE-48、BE-49、BE-56、BE-58、BE-59、BE-60、BE-61、BE-62、FE-09 |
| FR-013 | US3 | BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、FE-09、FE-11、FE-12 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-04、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-46、BE-49、FE-09 |
| FR-016 | US1、US2、US3 | DB-02、BE-02、BE-04、BE-09、BE-23、BE-24、BE-27、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-06 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-06 |
| SC-003 | US1 | BE-24 |
| SC-004 | US2、US3 | BE-46、FE-07、FE-09 |
| SC-005 | US3 | BE-48、BE-54、BE-55、FE-09 |

- FR-002、FR-005、FR-007、FR-015、FR-016 由後端直接檢查各表列的拒絕、保存及交易行為。不同情境下瀏覽器只驗涵蓋表中的可見效果，無法安排部分命令或辨識交易寫入者。FR-014 的文字節點、FR-017 的模式、FR-018 的配色、NFR-001、SC-001 的雙頁流程與 SC-002 的同步門檻由前端觀測。後端無法檢查最終可見畫面或端到端時間。FR-013 在 HTTP 驗證權限及合約錯誤，在畫面驗提示。

## 風險與未涵蓋

- 排程參考每 1 秒在 online profile 呼叫服務。測試環境證明可固定業務時鐘及停啟 HTTP，但沒有已證明的獨立停排程控制、實際順序事件或寫入來源觀察。直接 Store 下進行期限歸因，HTTP 保留接線與真實身分整合驗證；HTTP 中拒絕後終局同樣正確時，不代表一定由該請求率先保存。
- 聊天沒有已確認的公開 Store/Service 命令；GET 只觀察訊息。首次讀裁定使用已確認唯讀 savedGame，訊息使用 GET。排程可能先裁定；聊天觸發裁定的單一寫入歸因尚未證明。雙到期時若合約拒絕兩席 GET，沒有可證明的獨立訊息唯讀入口；該案僅能檢查拒絕、回應無訊息、原盤及裁定。
- 保存失敗與請求同時起跑不證明取得鎖的先後。資料規劃有回滾要求，資料來源沒有可驗證的故障注入點與實際先後訊號。以競爭的不變量為證據，精確故障切點、排序與回滾歸因尚未驗證。
- OnlineRoomService、OnlineRoomStore 與 OnlineRoom 僅有參考宣告及三種唯讀摘錄。執行能力須完成對應 seam；線上接線與安全錯誤碼以最新 REST 合約為準。參考摘錄欠缺本需求的完整訊息介面、實作及測試環境真實接線。既有 AI 的策略細節未提供，僅以 O5 可落子及電腦回合驗證 FR-017。
- API 錯誤 message 只斷言繁體中文可理解。本文的逐字畫面期待只取 ui/plan.md；合約未定義的裝飾、錯誤文字及同時請求的優勝者不固定。


- 無房間狀態唯讀入口。DB-05、DB-12、DB-13、DB-17、BE-37、BE-38、BE-42、BE-60 能證明原棋步、原席或最後在線及尚無終局，不能僅依 savedGame=in_progress 證明在首次結果後已保存 paused。DB-07、BE-32、BE-61 另有同次回傳的暫停狀態，仍不等同獨立的持久化查詢。
- BE-41、BE-43 與 DB-16、DB-18 用 members 驗證原行動者確已離席；此讀取只含有效席位，無法證明該人離開之前沒有更新自己的最後在線。兩案仍驗現有席位時間、裁定與離席結果。
- BE-02 回原收據與原房碼的合約可驗證。沒有可用的公開按憑證列房入口，無法識別未洩露在回應中的額外無人房。

- 開局前先手控制只見參考環境的固定值。BE-08 規劃使用研究 §4 的可控抽籤來源驗兩個輸入，這個入口需在待開發測試環境可用。未取得第二個輸入時，不據單一測試聲稱兩席都可成為先手。
