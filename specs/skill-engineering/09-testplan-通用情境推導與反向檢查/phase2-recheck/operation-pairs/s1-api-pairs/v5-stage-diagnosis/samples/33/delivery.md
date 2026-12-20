# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/` 下的 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。
- **不納入**：
  - 公開配對、會員、排行榜、對戰技能、線上再戰或單方重開、跨裝置接管、歷史對局清單，均依 spec.md 的 Out of Scope 排除。沒有排除任何 FR、NFR 或 SC。未能驗證的行為部分列在風險段。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房、席、棋局、實際棋步和快照入口 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已驗證的入房、準備、棋步、離房及首讀 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用既有棋局與原身分續局，重啟後驗同房聊天 |

- US2 使用 US1 建立的房席與棋局。US3 使用 US1 的對局及 US2 的原身分恢復。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |


| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3–5 模式、入房、準備與視覺 | US1 | 前端畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3–5 棋盤、回合、終局、舊快照 | US1 | 前端畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3–5 暫離、續局、裁定 | US2 | 前端畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3–5 聊天、權限及原文 | US3 | 前端畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml → createRoom、joinRoom、markReady | US1 | 後端和資料 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml → playMove、GameSnapshot | US1、US2 | 後端和資料 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml → syncRoom、leaveRoom、info.description | US1、US2、US3 | 後端和資料 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml → sendMessage、listMessages、MessageList | US3 | 後端和資料 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端和資料 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端和資料 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2 | 後端和資料 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端和資料 |
| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| --- | --- | --- | --- |
| 後端和資料 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 整合與持久化 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面 | F1、F2、F3、F4 | Playwright Chromium，與真服務整合 | `npm --prefix connect-four/frontend run test:e2e` |

- B1～B4 的回應和錯誤取自 OpenAPI。D1～D4 的保存結果依 DBML，F1～F4 的可見狀態取自 UI 規劃。B2、B3 的適用故事包含跨故事的期限操作。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### US1

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom/joinRoom/ready/play/members/moves/savedGame` | D1、D2 | MySQL 席位、棋步、重送一致性、首讀保存結果 | HTTP 憑證解析、畫面 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 房碼、房滿、唯一開局、錯誤和原收據 | 真實頁面呈現 |
| `POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B2、B3 | 行棋授權、切換、裁定、舊快照來源、釋位 | 舊快照到達後的頁面處理 |
| 「線上雙人」「同機雙人」「人機對戰」至等候和對局畫面 | F1、F2 | 模式、配色、走棋限制、對手頁面延時 | 落子交易先後和確切儲存路徑 |

### US2

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.play/leave/sync/assessRooms`、首讀 `savedGame/moves/members` | D2、D3 | 單一操作在相同憑證摘要、時間、原輪次及真 MySQL 下的已提交效果；獨立定時動作；禁止落子／離開續期 | HTTP 接線、Bearer 解析、排程實際掛載、聊天寫入；members 只讀有效席，無 room.status 唯讀入口 |
| `POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B2、B3 | 角色資格、到期回應、重啟恢復、原收據與裁定可見 | 排程當時先寫仍可能使斷言通過；同步不是唯讀 |
| 「離開房間」及原頁回復流程 | F3 | 等待／逾時提示、原席重整、鎖盤、認輸確認 | 裁定精確寫入者 |

### US3

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 真 MySQL 經 HTTP 保存、權限、排序、重啟、提交與重送；GET 為訊息唯讀 | 排程也可能先提交裁定，無獨立聊天寫入口宣告 |
| 房內聊天、原頁重整及房外嘗試 | F4 | 暱稱和順序、以純文字呈現、無權回饋 | 真資料庫寫入順序或先前被同步改寫的裁定 |

公開入口依 plan.md 盤點、contracts/openapi.yaml、research.md §2–4 與對應參考宣告規劃，尚待實作。定時動作依 `OnlineRoomStore.assessRooms(Clock)` 公開規劃。Domain 的 `OnlineRoom.play/resign/evaluate/checkIn` 可驗記憶體規則，對應交易證據取自 Store 或 HTTP。


#### 會被其他寫入掩蓋的情境

比較以 `specs/001-connect-four-online/spec.md` 的 FR-009、FR-010、FR-016、`contracts/openapi.yaml` 的 info.description 及各操作、`data/data-model.dbml` D1～D4，以及 `research.md` §2–4 的參考宣告為據。各列固定原房、原憑證、既有合法棋局及到期前最後在線時間。小明 t0，目標在 t+30。小華最後在線 t+28 代表在線，t+24 代表暫離但未到期，t0 代表同時到期。落子固定目標是當前玩家。離房、同步及聊天無輪次資格，額外第二手不影響比較。雙席同時到期時，操作仍用有效的原摘要。落子選當前玩家，其他操作交換紅黃不改資格或裁定。

所有列都先讀 `savedGame`、`moves`、`members`，以公開 SELECT 查看首個已提交狀態與仍有席者的時間。另以 GET 訊息讀訊息，該 GET 不改在線或棋局。這些只讀入口不能執行目標。不得在取證前以另一個 sync 補寫；非 sync 也不得當成返回。

| 目標與原角色 | 關鍵順序及最小可見錯誤 | 選用的公開入口與首讀 | 保留的 HTTP 或頁面案例 |
| --- | --- | --- | --- |
| 在線時，小明落子 | 小明到期且輪到他；回正確拒絕但沒存小華 timeout | DB-07 原摘要的 Store.play，首讀仍 in_progress 即失敗 | BE-20 驗 Bearer 與到期拒絕 |
| 在線時，小華落子 | 小明到期、輪到小華；回終局拒絕但沒存 timeout | DB-08 Store.play，首讀缺 timeout 或勝方即失敗 | BE-21 驗終局拒絕 |
| 暫離時，小明落子 | 到期的當前玩家遭拒；不可提前裁定小華勝 | DB-09 Store.play，首讀錯存終局即失敗；看不出漏存 paused | BE-22 驗到期拒絕 |
| 暫離時，小華落子 | 輪到尚可返回的小華；回暫停但更新時間或放進一棋 | DB-10 Store.play，首讀的時間或棋步錯誤即失敗；看不出漏存 paused | BE-23 驗暫停拒絕 |
| 同時到期，小華落子 | 當前玩家遭到期拒絕；可能只拒絕、未作廢 | DB-11 Store.play，首讀缺 void 即失敗 | BE-24 驗到期拒絕 |
| 在線時，小明離房 | 原成員到期；回到期拒絕但可能先把認輸寫成終局 | DB-12 Store.leave，首讀違反 timeout 或釋錯席即失敗 | BE-25 驗到期拒絕 |
| 在線時，小華離房 | 小華仍合格；正常釋席但可能寫成小明因認輸而勝 | DB-13 Store.leave，首讀不是小華 timeout 即失敗 | BE-26 驗接受、離房與終局保留 |
| 暫離時，小明離房 | 小明到期不具離房資格；正確拒絕但可能釋席 | DB-14 Store.leave，首讀缺小明席即失敗；看不出漏存 paused | BE-27 驗到期拒絕 |
| 暫離時，小華離房 | 小華可離房；先依期限得到等待，離房才使小明因認輸勝 | DB-15 Store.leave，首讀驗釋席與 resignation；只跳過中間等待仍可能通過 | BE-28 驗接受及保存 |
| 同時到期，小華離房 | 兩席先到期；回拒絕卻可能已釋席或未作廢 | DB-16 Store.leave，首讀缺席或缺 void 即失敗 | BE-29 驗到期拒絕 |
| 在線時，小明同步 | 到期身分可看結果但不得續期 | DB-17 Store.sync，首讀缺 timeout、或小明時間變更即失敗 | BE-30 驗只可讀的權限與快照 |
| 在線時，小華同步 | 小華仍在線；回正確快照但逾時裁定未提交 | DB-18 Store.sync，首讀缺 timeout 即失敗 | BE-31 驗合法同步與快照 |
| 暫離時，小明同步 | 到期者可讀等待；無權把自己變回在線 | DB-19 Store.sync，回傳非 paused 或小明首讀時間被刷新即失敗 | BE-32 驗等待快照及 canAct |
| 暫離時，小華同步 | 小華在自己期限內返回，才由等待轉為小華獲勝 | DB-20 Store.sync，首讀缺 timeout 或小華仍為原在線時間即失敗 | BE-33 驗合法返回及快照 |
| 同時到期，小華同步 | 到期者可讀作廢；回正確時仍可能漏存 | DB-21 Store.sync，首讀缺 void 或時間刷新即失敗 | BE-34 驗只讀作廢 |
| 在線時，小明聊天 | 應存小華 timeout，但回 403 的錯誤可能掩蓋漏存 | BE-43 首讀保存、時間與原訊息，排程仍可能補寫 | 保留 BE-43 實際 Bearer 及拒絕 |
| 在線時，小華聊天 | 小華合格且是勝方，訊息成功但 timeout 可能晚存 | BE-44 首讀保存及 GET 順序，排程仍可能補寫 | 保留 BE-44 實際接受及收據 |
| 暫離時，小明聊天 | 403 可正確而漏建等待，或誤更新自己的時間 | BE-45 首讀時間與棋局，GET 驗未新增；未證明等待已持久化 | 保留 BE-45 實際拒絕 |
| 暫離時，小華聊天 | 小華仍具資格，發話不得算返回；可能寫出 timeout 並更新小華時間 | BE-46 首讀時間與非終局；成功回應核對 paused，GET 核對新訊息；未證明持久化 paused | 保留 BE-46 實際接受及收據 |
| 同時到期，小華聊天 | 403 可正確而漏存 void | BE-47 首讀保存與時間，排程仍可能補寫 | 保留 BE-47 實際拒絕 |
| 在線時，小華重送到期前被拒的落子 | t+29 回暫停，t+30 同原操作；可原樣重播卻漏存 timeout | DB-26 同一 Store.play 原摘要及原請求，比對原拒絕，獨立首讀 timeout | BE-35 驗原 HTTP 狀態與錯誤碼 |
| 定時評估：仍在線 | 記錄落後不該延到另一個房內請求；未提交仍 in_progress | DB-22 只呼叫 Store.assessRooms，直接首讀驗 timeout | FE-06 保留使用者可見結果，不辨別寫入者 |
| 定時評估：尚可返回 | 小華未過期時不能提前裁定；未發生終局仍可能漏存 paused | DB-23 只呼叫 Store.assessRooms，首讀驗不誤判且不續期 | BE-32、FE-06 保留可見等待 |
| 定時評估：稍後才到期 | 先在 t+30 不得終局，t+54 才可作廢；錯誤實作可能一直等待 | DB-23、DB-24 各驗對應時點，DB-24 第二次首讀缺 void 即失敗 | 頁面流程未主張排程歸因 |
| 定時評估：同時到期 | 兩席皆到期，不可任選勝方或由同步補寫 | DB-25 只呼叫 Store.assessRooms，首讀非 void 或有勝方即失敗 | BE-34 保留只讀作廢的 HTTP 可見結果 |

同列的 HTTP 與畫面之間可介入前景輪詢、另一分頁原身分同步、任一合格房內命令，及每 1000 毫秒嘗試一次的排程。可限制其他使用者與頁面請求，但參考 HTTP 啟動會載入 online profile；參考 `OnlinePresenceScheduler` 沒有公開可確認的開關或寫入者資料。固定 Clock 只能固定業務時間。資料案例在到期前關閉 HTTP context，既不開頁面也不在首讀前呼叫 assessRooms，唯獨定時評估案例有指定的 assessRooms。這能讓原操作者在原資格及時間下走 Store 交易，不能由同名領域方法取代 HTTP 接線覆蓋。

- `OnlineRoomService.play/leave/sync` 使用原 Authorization，屬於同效候選。它們在真應用中可到同一類交易，但參考只提供公開宣告；缺少獨立組裝依賴及不啟動排程的證據，保留 HTTP 並選有 JDBC 工廠證據的 Store。定時呼叫鏈從排程至服務，但參考未列公開服務評估入口或可手動觸發 HTTP，採公開 Store.assessRooms。
- `OnlineRoom.play/resign/checkIn/evaluate` 可計算部分同類結果，缺原憑證與提交；`OnlineRoom.finish` 可直接寫記憶體終局但跳過期限及授權，`OnlineRoom.snapshot` 只讀記憶體。Store.addMove/createGame 可能改資料但沒有同一資格和到期交易，不能代替有授權的操作。建房、加入及準備無法在同一有效對局執行這些操作；合約未列其為到期裁定入口。
- `Store.assessRooms` 能另行補寫期限狀態，缺原發起者及原操作，不能替代落子、離房、同步或聊天。原小華同步可另行返回並促成勝負，不能代替原小明命令或小華非同步命令。反之，離房另可改會籍或造成認輸、落子可改棋局、傳訊可寫訊息；這些皆不替代 sync 的續期。只有 B4 POST 有帶原玩家憑證的聊天寫入證據，沒有可獨立安排的 Store 或服務聊天方法，GET 也不能代送。
- 其餘正常時間的拒絕、終局、重送與聊天不經過期限門檻，首讀前禁額外改寫。現有 DB-01～DB-03、BE-01～BE-18、BE-36～BE-42 保護房席、棋步、裁定和訊息保存。FE-01、FE-06、FE-08 保留雙頁流程；FE-02 以指定舊回應交付後的第一畫面防止後續正常輪詢掩蓋回退。

## 測試資料與環境

### 環境

- **資料隔離**：每個案例及每個資料列重建獨立 MySQL 8.4 Testcontainers `connect_four_test`，用專案 Flyway 遷移。重啟案例保留該案例資料庫。開發資料與測試資料獨立。
- **時間**：業務時鐘 t0 = 2026-12-13T00:00:00Z。文中 t+N 指同一時基加 N 秒。一般非期限案例維持 t0；期限案例只有列出的事件更新時鐘或玩家最後確認時間。前端以兩個獨立、連線中且無額外網路延遲的前景瀏覽器情境驗收；晚到舊回應案例另外扣留指定舊回應。
- **先手**：依 research.md §4 固定小明為先手，檢查兩頁一致。隨機性分布未定義。必要時依首手回應取得身分，不將回傳房碼或 UUID 寫死。
- **角色與操作識別**：小明、小華、小美使用獨立生成的分頁 Bearer；小明紅、小華黃。O1～O9 表示同一操作者的不同 UUID，可按案例指定的符號取用，重送沿用原值。同一身分、房間及案例中已用過的 UUID 只用於重送。Store 傳同一原 Bearer 的摘要及同一命令有效輸入摘要，按 DBML D1；不同 payload 產生不同摘要。SEQ 欄序的每手使用該名玩家尚未使用的 operationId、最新 gameId、1 起算的下一手。
- **分層控制**：research.md §3–4 的參考環境可重用同一資料庫並控制 Clock。資料案例完成遷移與具名 Fixture 後關閉 HTTP context，且不啟動頁面與輪詢；獨立 Store 公開方法使用該環境 MySQL 連線。HTTP 案例不假設有排程開關。前端保留真 HTTP 與獨立身分。
- **首次取證**：唯讀 Store 成員、棋步及已保存棋局依摘錄 SELECT。先取依法受保護的資料，再送會續期或改判的同步。GET 訊息只取證訊息且不改棋局或在線時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 一席資料房 | 小明在 CFTEST 紅席，未準備 | 以 OnlineRoomStore.registerRoom(測試房 UUID, CFTEST, 小明 UUID, 小明, 原摘要, O1, 請求摘要, t0) | US1 DB-01 之後 |
| 一席 HTTP 房 | 小明紅席，未準備，原房碼 | 小明 POST /api/online/rooms，nickname=小明、O1 | US1 BE-01 之後 |
| 雙席等候 | 原房小明紅、小華黃，兩人未準備 | 從一席 HTTP 房，另用小華原 Bearer POST /api/online/rooms/join，nickname=小華、原 code、O1 | US1 BE-01 之後 |
| 空盤對戰 | 同房兩人已準備、先手小明、0 手 | 從雙席等候，兩人以各自 O2 POST /api/online/rooms/{roomId}/ready | US1 BE-03 之後 |
| 一手對戰 | 欄 1 底紅、手數 1、輪到小華 | 從空盤對戰，小明以 O3 POST /api/online/rooms/{roomId}/moves，gameId 為開局回傳值、turnNumber=1、columnNumber=1 | US1 BE-06 之後 |
| 期限房 | 開局後一手，玩家的 t0 在線時基可讀 | 從一手對戰，原小明及原小華在 t0 各 POST /api/online/rooms/{roomId}/sync | US1 BE-06 之後 |
| 在線對手期限房 | 小明 t0，小華 t+28；目標發生於 t+30 | 從期限房，在 t+28 只以小華原身分 POST /api/online/rooms/{roomId}/sync | US1 BE-06 之後 |
| 暫離對手期限房 | 小明 t0，小華 t+24；目標發生於 t+30 | 從期限房，在 t+24 只以小華原身分 POST /api/online/rooms/{roomId}/sync | US1 BE-06 之後 |
| 有一則訊息 | 一手對戰內小明已發「你好」 | 小明用 O8 POST /api/online/rooms/{roomId}/messages，messageText=你好 | US3 BE-36 之後 |
| 兩頁空盤 | 小明紅席先手，小華黃席，雙方在同房的獨立頁面 | 小明於「線上雙人」輸入小明並按「建立房間」。小華輸入小華與該房碼，按「加入房間」。雙方各按「準備」 | US1 FE-01 之後 |
| 兩頁一手 | 兩頁均確認欄 1 底為小明紅棋，輪到小華 | 從兩頁空盤，小明在合法輪次按欄 1，待兩頁顯示第 1 手 | US1 FE-01 之後 |
| 兩頁有一則訊息 | 兩頁一手，原小明訊息「你好」 | 從兩頁一手，小明在房內聊天輸入「你好」並傳送，雙方清單讀回第一則 | US3 FE-08 之後 |
| 七手直連四 | 小明七手直連四勝 | 自空盤對戰以合法操作按 1,2,1,2,1,2,1 順序提交七手 | US1 BE-06 之後 |

**驗算**：t+30 時，t0 距 30 秒，t+28 距 2 秒，t+24 距 6 秒。小華最後在 t+24 確認，滿 30 秒是 t+54。欄 1、2 交替七手時，紅在欄 1 的底部連續四格，黃在欄 2 的底部連續三格。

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

- 「等於」「相同」「維持」「原」指以已取得的相應值逐一比對，清單依明示順序，盤面依指定列欄。
- 「恰好」「只有」「空」「無」「不含」分別比對數量與成員、null 或空集合，以及欄位與內容均未回傳。布林值使用 true／false，整數手數精確比較。
- 「更晚」「≤」以同一單調時基，落子確認到對手兩個畫面條件同時成立的時間差以秒比較。期限以時間戳相減；t+29.999 距 t0 為 29.999 秒，t+30 含等號。暫離 5 秒，重連 30 秒。
- 房與棋局 ID、席 ID、回傳房碼引用相應建房、加入或準備回應。棋盤自頂至底，欄左到右；落點列從底開始。逐碼位比較原文字、不做 Unicode 正規化。
- 狀態、錯誤碼及顯示文字按 OpenAPI 和 UI 文件原文。未逐字指定的提示只核對走到相應狀態。目標落子拒絕的棋步不變與獨立到期結果各自取證。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：兩個獨立頁面建房、準備後完成七手直連四（FE-01）。

#### DB-01 房與原席一起保存

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`OnlineRoomStore.members`
- **意圖**：防止第一次登記表面成功但沒有保存原席。
- **前置條件**：環境「資料隔離、時間」
- **輸入**：小明用原憑證摘要、房 UUID、房碼 CFTEST、小明席 UUID、操作 O1 與請求摘要，在 t0 登記，隨即以同一組參數再登記。
- **觀測通道**：第一次 Admission 返回後，先用 OnlineRoomStore.members 讀取。再重送並比對第二次 Admission 與第二次唯讀。
- **預期輸出**：第一次讀取時恰有原小明紅席。重送回傳相同房與席，第二次唯讀仍恰有原小明一席。
- **必須不變**：無。第一次登記前沒有房或席；重送仍須符合預期輸出的原席一致性。
- **預期 Red**：第一次 Admission 看似正確，第一次唯讀卻未找到小明。
- **需求依據**：FR-001、FR-015、FR-016

#### DB-02 補最後一席只提交一名

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.joinRoom`、`OnlineRoomStore.members`
- **意圖**：防止並發加入超過兩席
- **前置條件**：Fixture「一席資料房」
- **輸入**：小華以 O1、小美以 O2，帶各自席 UUID、原摘要、對應請求摘要與 t0 同時請求 CFTEST。
- **觀測通道**：兩個回傳或拒絕；第一個終止事件後待兩請求均完結，再單獨讀 `OnlineRoomStore.members`。
- **預期輸出**：一個成功且一個被拒；席集合恰為小明與成功者，有不同席色。
- **必須不變**：小明原席、暱稱與未準備狀態。
- **預期 Red**：兩個 Admission 皆成功。
- **需求依據**：FR-002、FR-016、US1-2

#### DB-03 落子重送只保存一手

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.ready`、`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`
- **意圖**：防止相同操作提交兩個棋步
- **前置條件**：Fixture「一席資料房」；小華以原摘要、原席 UUID、O1、請求摘要及 t0 經 OnlineRoomStore.joinRoom 加入 CFTEST。雙方以各自 O2 及同一 t0 準備，先手固定為小明。
- **輸入**：小明 O3 以同憑證、同摘要、同 gameId、turn=1、column=1、t0 同時提交兩份。
- **觀測通道**：兩份 Played 的收據和 Room、GameSnapshot；兩操作都結束後首讀 OnlineRoomStore.savedGame、OnlineRoomStore.moves。
- **預期輸出**：原收據相同；保存棋步恰為 (1,1)，遊戲 ID 單一，下一回合為小華。
- **必須不變**：已存在的房、兩席、棋局 ID 及小明先手保持。
- **預期 Red**：回兩份相同收據卻保存了第二顆。
- **需求依據**：FR-005、FR-015、FR-016、SC-003


#### BE-01 建房與加入公開身分

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`、`POST /api/online/rooms/join`
- **意圖**：防止新訪客加入時取得錯誤的房席身分。
- **前置條件**：環境「資料隔離、時間」
- **輸入**：小明用 O1、nickname=小明建立，再由小華用 O1、nickname=小華和回傳 code 加入，重送小華原加入。
- **觀測通道**：三個 HTTP 回應。
- **預期輸出**：三次皆為 201。房間 ID 同，兩席 ID 不同，原建房快照只見小明、加入後快照見同房兩席。重送取得原加入收據、同兩席。
- **必須不變**：無。建立第一個房之前沒有房或席；加入和重送的識別一致性寫在預期輸出。
- **預期 Red**：小華加入回小明的席 ID。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 拒絕等候房第三人

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止第三個訪客擠掉原成員
- **前置條件**：Fixture「雙席等候」
- **輸入**：小美以 O1、nickname=小美、同房 code 加入。
- **觀測通道**：HTTP 回應；獨立唯讀 `OnlineRoomStore.members`。
- **預期輸出**：409 ROOM_FULL，已保存成員恰為原兩席。
- **必須不變**：兩個原席與暱稱；兩席未準備。
- **預期 Red**：201 且一個原席被替換。
- **需求依據**：FR-002、US1-2

#### BE-03 第二準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重複準備另開空局
- **前置條件**：Fixture「雙席等候」
- **輸入**：小明用 O2 準備；小華用 O2 同時重送兩份；小華另用 O3 再準備。
- **觀測通道**：HTTP 回應；首讀 `OnlineRoomStore.savedGame`。
- **預期輸出**：小明先準備後 status=waiting，ready 只有小明為 true，game=null。第二席準備後 status=playing，雙席 ready，皆是同一局空盤、0 手，先手小明。原 O2 重送收據相同，首讀保存棋局與原開局 ID 相同。
- **必須不變**：原兩席身分。
- **預期 Red**：重複準備後 game.id 改變。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 未開局離開可補位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止補位繼承前一輪準備
- **前置條件**：Fixture「雙席等候」；小明用 O2 準備，小華仍未準備。
- **輸入**：小華用 O2 離開；原請求重送；小美用 O1、nickname=小美、原房碼加入。
- **觀測通道**：第一次離開回應後先讀 OnlineRoomStore.members；再比對重送收據與小美加入快照。
- **預期輸出**：小華首次與重送回相同收據；剩小明且 ready 為 false；小美得釋出的黃席。
- **必須不變**：小明席 ID、房 ID 與房碼。
- **預期 Red**：小美進房時小明仍為已準備。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-05 最後成員離開淘汰房碼

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止空房舊碼再次入房
- **前置條件**：Fixture「一席 HTTP 房」
- **輸入**：小明 O2 離開；小美 O1、nickname=小美 與原房碼嘗試加入；小華 O1、nickname=小華 與不同且從未建立的 NOCODE 嘗試加入。
- **觀測通道**：HTTP 回應、`OnlineRoomStore.members`。
- **預期輸出**：兩個加入皆 404 ROOM_NOT_FOUND；原房無有效席。
- **必須不變**：無。最後離房改變原席集合；預期輸出直接檢查關房後拒絕使用原碼。
- **預期 Red**：舊碼加入回 201 且產生新席。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-06 落子依重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止確認的合法落子未按重力落到最低空格。
- **前置條件**：Fixture「空盤對戰」
- **輸入**：小明用 O3、原 gameId、turnNumber=1、columnNumber=1；小華用 O3、原 gameId、turnNumber=2、columnNumber=1；然後小明同步。
- **觀測通道**：各次落子確認的 HTTP 回應與隨後的 OnlineRoomStore.moves；最後讀小明同步快照。
- **預期輸出**：兩手分別在欄 1 自底第 1、2 列；先由小明換小華，再換小明；第二手確認與最新同步的棋盤、手數 2、下一手 3 及當前行棋者小明一致。
- **必須不變**：其他六欄皆空，原先手與房席維持。
- **預期 Red**：黃色棋子與紅棋重疊在底列。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-07 HTTP 同手競爭與遺失回應重送

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止回應重送後再落一次
- **前置條件**：Fixture「空盤對戰」
- **輸入**：小明以 O3、原 gameId、turnNumber=1、columnNumber=1 同時提交兩次。保留伺服器完成的第二份回應供觀測，但讓原客戶端未收到它；兩份提交完成且先唯讀後，再用原成員和同一請求重送。
- **觀測通道**：記錄兩次 HTTP 回應；先讀 OnlineRoomStore.savedGame 與 OnlineRoomStore.moves，再記錄重送回應並重讀。
- **預期輸出**：三份回應皆 200，原收據相同。首次唯讀與重送後唯讀都只有欄 1 底格紅、手數 1。重送快照仍輪小華。
- **必須不變**：原房、棋局與兩席。
- **預期 Red**：第三份收據相同但棋步變成 2。
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-08 拒絕錯玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯玩家錯誤請求改寫已確認盤面
- **前置條件**：Fixture「空盤對戰」
- **輸入**：小華 用新 O9 與原 gameId，turnNumber=1，columnNumber=3。
- **觀測通道**：HTTP 錯誤；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`。
- **預期輸出**：409 WRONG_TURN；無新增棋步。
- **必須不變**：原棋局 ID、先手、逐手欄序、手數及未觸發獨立裁定時的原結果與勝方。
- **預期 Red**：回傳拒絕，但保存棋步多了一筆。
- **需求依據**：FR-005、US1-5

#### BE-09 拒絕過時手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止過時手數錯誤請求改寫已確認盤面
- **前置條件**：Fixture「一手對戰」
- **輸入**：小華 用新 O9 與原 gameId，turnNumber=1，columnNumber=3。
- **觀測通道**：HTTP 錯誤；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`。
- **預期輸出**：409 STALE_TURN；無新增棋步。
- **必須不變**：原棋局 ID、先手、逐手欄序、手數及未觸發獨立裁定時的原結果與勝方。
- **預期 Red**：回傳拒絕，但保存棋步多了一筆。
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄錯誤請求改寫已確認盤面
- **前置條件**：Fixture「空盤對戰」；依序合法下欄 1 六次。
- **輸入**：小明 用新 O9 與原 gameId，turnNumber=7，columnNumber=1。
- **觀測通道**：HTTP 錯誤；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`。
- **預期輸出**：409 COLUMN_FULL；無新增棋步。
- **必須不變**：原棋局 ID、先手、逐手欄序、手數及未觸發獨立裁定時的原結果與勝方。
- **預期 Red**：回傳拒絕，但保存棋步多了一筆。
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕越界欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界欄錯誤請求改寫已確認盤面
- **前置條件**：Fixture「空盤對戰」
- **輸入**：小明 用新 O9 與原 gameId，turnNumber=1，columnNumber=8。
- **觀測通道**：HTTP 錯誤；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`。
- **預期輸出**：400 INVALID_COLUMN；無新增棋步。
- **必須不變**：原棋局 ID、先手、逐手欄序、手數及未觸發獨立裁定時的原結果與勝方。
- **預期 Red**：回傳拒絕，但保存棋步多了一筆。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後落子錯誤請求改寫已確認盤面
- **前置條件**：Fixture「七手直連四」
- **輸入**：小華 用新 O9 與原 gameId，turnNumber=8，columnNumber=3。
- **觀測通道**：HTTP 錯誤；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`。
- **預期輸出**：409 GAME_FINISHED；無新增棋步。
- **必須不變**：原棋局 ID、先手、逐手欄序、手數及未觸發獨立裁定時的原結果與勝方。
- **預期 Red**：回傳拒絕，但保存棋步多了一筆。
- **需求依據**：FR-005、US1-5

#### BE-13 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止橫連四被裁定為其他結果
- **前置條件**：Fixture「空盤對戰」；按以下欄序交替提交前 6 手，仍在對局中：1,7,2,7,3,6。
- **輸入**：小明 用新操作 ID、原 gameId、turnNumber=7、columnNumber=4 提交。
- **觀測通道**：HTTP 快照與收據；`OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：200；手數 7；result=connect_four；winnerMemberId=小明原席，currentMemberId 與 turnNumber 為 null，保存相同唯一結果。
- **必須不變**：原先手、原棋局及前 6 手。
- **預期 Red**：末手已確認，結果與指定裁定不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-14 左低右高斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止左低右高斜連四被裁定為其他結果
- **前置條件**：Fixture「空盤對戰」；按以下欄序交替提交前 12 手，仍在對局中：1,2,2,3,7,3,3,4,7,4,6,4。
- **輸入**：小明 用新操作 ID、原 gameId、turnNumber=13、columnNumber=4 提交。
- **觀測通道**：HTTP 快照與收據；`OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：200；手數 13；result=connect_four；winnerMemberId=小明原席，currentMemberId 與 turnNumber 為 null，保存相同唯一結果。
- **必須不變**：原先手、原棋局及前 12 手。
- **預期 Red**：末手已確認，結果與指定裁定不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-15 左高右低斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止左高右低斜連四被裁定為其他結果
- **前置條件**：Fixture「空盤對戰」；按以下欄序交替提交前 12 手，仍在對局中：7,6,6,5,1,5,5,4,1,4,2,4。
- **輸入**：小明 用新操作 ID、原 gameId、turnNumber=13、columnNumber=4 提交。
- **觀測通道**：HTTP 快照與收據；`OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：200；手數 13；result=connect_four；winnerMemberId=小明原席，currentMemberId 與 turnNumber 為 null，保存相同唯一結果。
- **必須不變**：原先手、原棋局及前 12 手。
- **預期 Red**：末手已確認，結果與指定裁定不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-16 滿盤無連四為和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止滿盤無連四為和局被裁定為其他結果
- **前置條件**：Fixture「空盤對戰」；按以下欄序交替提交前 41 手，仍在對局中：4,7,1,5,1,1,5,5,6,1,1,1,2,2,7,5,2,6,7,4,7,2,5,3,4,3,3,7,7,6,4,3,5,2,3,4,2,4,6,6,3。
- **輸入**：小華 用新操作 ID、原 gameId、turnNumber=42、columnNumber=6 提交。
- **觀測通道**：HTTP 快照與收據；`OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：200；手數 42；result=draw；winnerMemberId=null，currentMemberId 與 turnNumber 為 null，保存相同唯一結果。
- **必須不變**：原先手、原棋局及前 41 手。
- **預期 Red**：末手已確認，結果與指定裁定不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 滿盤連四勝於和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止滿盤連四勝於和局被裁定為其他結果
- **前置條件**：Fixture「空盤對戰」；按以下欄序交替提交前 41 手，仍在對局中：3,6,1,4,2,5,1,4,5,1,4,5,4,4,5,4,2,5,5,6,7,3,1,6,7,2,2,3,1,1,7,7,6,6,7,3,7,6,2,2,3。
- **輸入**：小華 用新操作 ID、原 gameId、turnNumber=42、columnNumber=3 提交。
- **觀測通道**：HTTP 快照與收據；`OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：200；手數 42；result=connect_four；winnerMemberId=小華原席，currentMemberId 與 turnNumber 為 null，保存相同唯一結果。
- **必須不變**：原先手、原棋局及前 41 手。
- **預期 Red**：末手已確認，結果與指定裁定不同。
- **需求依據**：FR-006、FR-015、US1-6

#### FE-01 兩個獨立頁面完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／線上雙人→對局
- **意圖**：防止房間共用至直連四的流程中斷
- **前置條件**：環境「資料隔離、時間」
- **輸入**：
  1. 小明在「線上雙人」輸入暱稱小明並按「建立房間」，小華在另一頁填原房碼與暱稱小華，按「加入房間」。
  2. 小明、小華各按「準備」。
  3. 按 1,2,1,2,1,2,1 交替在有操作權的頁面按欄。前六手各記錄落子成功確認時點，並等到對手頁面同時看見該手和「輪到你了」才操作下一手。
- **觀測通道**：兩個前景瀏覽器畫面、每手成功回應、同一單調量測時基。
- **預期輸出**：
  1. 雙方看到同一生成房碼與相異的原座位。
  2. 雙方看到同一空盤、手數 0，僅小明可落子。
  3. 前六手各自確認至對手同時看見該手及「輪到你了」均 ≤ 2 秒。第七手後，雙方顯示相同 7 手終盤、欄 1 底起四紅、欄 2 底起三黃、「小明獲勝」，各欄停用。
- **必須不變**：無。測試前沒有已存在的房或席。建房後原房及原席的延續以各步驟輸出比對。
- **預期 Red**：雙方顯示相異勝方，或同盤但超過 2 秒才更換回合。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 扣留的舊快照不能回退畫面

- **類型**：TDD Slice
- **介面／seam**：F2、B3／對局畫面與 `POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止晚到舊回應回退棋盤
- **前置條件**：Fixture「兩頁空盤」；以小華原身分實際發出同步，扣留該空盤回應。
- **輸入**：小明按欄 1；先讓小華頁顯示手數 1，再交付扣留的空盤舊回應。從舊回應交付到首次畫面取證，暫不交付其他後續同步回應。
- **觀測通道**：小華頁在新與舊回應交付後各讀一次盤面、手數、回合與欄按鈕。
- **預期輸出**：交付舊回應後手數 1、欄 1 底紅、「輪到你了」、有空位的欄可用。
- **必須不變**：交付前後新盤、手數、當前回合皆相同。
- **預期 Red**：畫面回到手數 0，或顯示等待對手。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人交替走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單→同機雙人
- **意圖**：防止同機模式改成單色落子
- **前置條件**：環境「資料隔離、時間」
- **輸入**：點「同機雙人」，按欄 1、欄 2。
- **觀測通道**：同機棋盤與回合。
- **預期輸出**：欄 1 底紅，欄 2 底黃，再輪紅。
- **必須不變**：未點的五欄為空。
- **預期 Red**：第二顆仍為紅色。
- **需求依據**：FR-017、US1-8

#### FE-04 人機模式完成電腦回合

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單→人機對戰
- **意圖**：防止電腦回合未走棋
- **前置條件**：環境「資料隔離、時間」
- **輸入**：點「人機對戰」，在玩家合法輪次按欄 1。
- **觀測通道**：畫面玩家與電腦席位、盤面與可操作欄。
- **預期輸出**：玩家落子後停止輸入，電腦回合在合法最低空格加入恰一顆，再開放玩家輸入。
- **必須不變**：玩家已放置棋子的位置不變。
- **預期 Red**：電腦輪次結束後盤面仍只有玩家棋子。
- **需求依據**：FR-017、US1-8

#### FE-05 線上盤面用指定配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上對局畫面
- **意圖**：防止套用錯誤的桌遊樣式
- **前置條件**：Fixture「兩頁一手」；小華在自己的頁面按欄 2，下第二手。
- **輸入**：查看線上棋盤與可聚焦欄按鈕。
- **觀測通道**：畫面計算樣式及鍵盤焦點。
- **預期輸出**：背景 #0B1630、盤面 #15294B、棋色 #F76472/#FFD15C，使用 system-ui, -apple-system, BlinkMacSystemFont, sans-serif 字體序列，棋欄可受焦點且提供文字辨別。
- **必須不變**：已確認同兩手。
- **預期 Red**：紅黃兩棋在盤面使用同一顏色。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：隔離一位玩家連線，控制期限後分別驗證重連與逾時（FE-06）。

#### DB-04 未滿 5 秒可落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止未達門檻提前暫停
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+4 原身分同步，隨即關 HTTP。
- **輸入**：在 t+4.999 以小華原摘要、O8 及請求摘要呼叫 play，原 gameId、turn=2、column=2、now=t+4.999。
- **觀測通道**：Store 回傳或拒絕；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：收據新增欄 2 底的第二手，換小明。
- **必須不變**：原首手、原席與最後在線時間。
- **預期 Red**：小華取得暫停拒絕，合法欄 2 無棋。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-05 5 秒門檻暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止門檻等號仍接受落子
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+4 原身分同步，隨即關 HTTP。
- **輸入**：在 t+5.000 以小華原摘要、O8 及請求摘要呼叫 play，原 gameId、turn=2、column=2、now=t+5.000。
- **觀測通道**：Store 回傳或拒絕；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：GamePaused；保存 1 手、in_progress、無勝方。
- **必須不變**：原首手、原席與最後在線時間。
- **預期 Red**：第二手被保存。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-06 屆期前同步才能更新原在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members`
- **意圖**：防止期限前的原身分返回不續期
- **前置條件**：Fixture「在線對手期限房」；在到期前關閉 HTTP context。
- **輸入**：Clock 固定 t+29.999，呼叫 sync(原 roomId, 小明原摘要, Clock)。
- **觀測通道**：Store Membership；`OnlineRoomStore.members`、`OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：恢復原席雙方可續局；小明 lastSeenAt=t+29.999，小華仍 t+28；盤仍一手且小華下一手。
- **必須不變**：原房、原席、原棋局、原欄序及原結果，小華仍 t+28。
- **預期 Red**：小明看似恢復，但第一個成員讀取仍是 t0。
- **需求依據**：FR-010、FR-011、FR-015、US2-3


#### DB-07 在線情境的小明落子先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標落子結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小華於 t0 以 O4 合法下欄 2 為第 2 手，使小明成為當前玩家。小華在 t+28 作最後一次同步；到期前關閉 HTTP context，再推時至 t+30。
- **輸入**：小明首先用 原房、原憑證摘要、O8、請求摘要、原局、turn=3、column=3、now=t+30 執行落子。
- **觀測通道**：`OnlineRoomStore.play` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 timeout，勝方 小華，棋步數 2。原操作遭拒，棋步及應保留的席位未因命令生效。
- **必須不變**：原局、先手與 2 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：操作回傳或拒絕看似正確，卻首讀到錯誤裁定、勝方或額外棋步。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-08 在線情境的小華落子先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標落子結束後缺少應有的保存結果
- **前置條件**：Fixture「在線對手期限房」；在到期前關閉 HTTP context。將時鐘推進至 t+30。
- **輸入**：小華首先用 原房、原憑證摘要、O8、請求摘要、原局、turn=2、column=3、now=t+30 執行落子。
- **觀測通道**：`OnlineRoomStore.play` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 timeout，勝方 小華，棋步數 1。原落子遭拒。
- **必須不變**：原局、先手與 1 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：操作回傳或拒絕看似正確，卻首讀到錯誤裁定、勝方或額外棋步。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-09 暫離情境的小明落子先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標落子結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小華於 t0 以 O4 合法下欄 2 為第 2 手，使小明成為當前玩家。小華在 t+24 作最後一次同步；到期前關閉 HTTP context，再推時至 t+30。
- **輸入**：小明首先用 原房、原憑證摘要、O8、請求摘要、原局、turn=3、column=3、now=t+30 執行落子。
- **觀測通道**：`OnlineRoomStore.play` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 in_progress，勝方 空，棋步數 2。首讀棋局未終局，勝方為空。原操作遭拒，棋步及應保留的席位未因命令生效。
- **必須不變**：原局、先手與 2 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：操作回傳或拒絕看似正確，卻首讀到錯誤裁定、勝方或額外棋步。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-10 暫離情境的小華落子先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標落子結束後缺少應有的保存結果
- **前置條件**：Fixture「暫離對手期限房」；在到期前關閉 HTTP context。將時鐘推進至 t+30。
- **輸入**：小華首先用 原房、原憑證摘要、O8、請求摘要、原局、turn=2、column=3、now=t+30 執行落子。
- **觀測通道**：`OnlineRoomStore.play` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 in_progress，勝方 空，棋步數 1。首讀棋局未終局，勝方為空。原落子遭拒。
- **必須不變**：原局、先手與 1 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：操作回傳或拒絕看似正確，卻首讀到錯誤裁定、勝方或額外棋步。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-11 同時到期情境的小華落子先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標落子結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；在到期前關閉 HTTP context。將時鐘推進至 t+30。
- **輸入**：小華首先用 原房、原憑證摘要、O8、請求摘要、原局、turn=2、column=3、now=t+30 執行落子。
- **觀測通道**：`OnlineRoomStore.play` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 void，勝方 空，棋步數 1。原操作遭拒，棋步及應保留的席位未因命令生效。
- **必須不變**：原局、先手與 1 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：操作回傳或拒絕看似正確，卻首讀到錯誤裁定、勝方或額外棋步。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-12 在線情境的小明離房先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標離房結束後缺少應有的保存結果
- **前置條件**：Fixture「在線對手期限房」；在到期前關閉 HTTP context，再將時鐘推進至 t+30。
- **輸入**：小明首先用 原房、原憑證摘要、O8、請求摘要、Clock=t+30 執行離房。
- **觀測通道**：`OnlineRoomStore.leave` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 timeout，勝方 小華，棋步數 1。原操作遭拒，棋步及應保留的席位未因命令生效。
- **必須不變**：原局、先手與 1 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：回到期拒絕，但首讀為 resignation、小華勝，或原小明席被清除。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-13 在線情境的小華離房先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標離房結束後缺少應有的保存結果
- **前置條件**：Fixture「在線對手期限房」；在到期前關閉 HTTP context。將時鐘推進至 t+30。
- **輸入**：小華首先用 原房、原憑證摘要、O8、請求摘要、Clock=t+30 執行離房。
- **觀測通道**：`OnlineRoomStore.leave` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 timeout，勝方 小華，棋步數 1。離開只釋自己的席。
- **必須不變**：原局、先手與 1 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：操作回傳或拒絕看似正確，卻首讀到錯誤裁定、勝方或額外棋步。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-14 暫離情境的小明離房先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標離房結束後缺少應有的保存結果
- **前置條件**：Fixture「暫離對手期限房」；在到期前關閉 HTTP context，再將時鐘推進至 t+30。
- **輸入**：小明首先用 原房、原憑證摘要、O8、請求摘要、Clock=t+30 執行離房。
- **觀測通道**：`OnlineRoomStore.leave` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 in_progress，勝方 空，棋步數 1。首讀棋局未終局，勝方為空。原操作遭拒，棋步及應保留的席位未因命令生效。
- **必須不變**：原局、先手與 1 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：回到期拒絕，但首讀不見小明原席，或已保存終局。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-15 暫離情境的小華離房先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標離房結束後缺少應有的保存結果
- **前置條件**：Fixture「暫離對手期限房」；在到期前關閉 HTTP context。將時鐘推進至 t+30。
- **輸入**：小華首先用 原房、原憑證摘要、O8、請求摘要、Clock=t+30 執行離房。
- **觀測通道**：`OnlineRoomStore.leave` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 resignation，勝方小明，棋步數 1。有效席只剩小明。
- **必須不變**：原局、先手與 1 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：操作回傳或拒絕看似正確，卻首讀到錯誤裁定、勝方或額外棋步。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-008

#### DB-16 同時到期情境的小華離房先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標離房結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；在到期前關閉 HTTP context。將時鐘推進至 t+30。
- **輸入**：小華首先用 原房、原憑證摘要、O8、請求摘要、Clock=t+30 執行離房。
- **觀測通道**：`OnlineRoomStore.leave` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 void，勝方 空，棋步數 1。原操作遭拒，棋步及應保留的席位未因命令生效。
- **必須不變**：原局、先手與 1 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：操作回傳或拒絕看似正確，卻首讀到錯誤裁定、勝方或額外棋步。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-17 在線情境的小明同步先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標同步結束後缺少應有的保存結果
- **前置條件**：Fixture「在線對手期限房」；在到期前關閉 HTTP context，再將時鐘推進至 t+30。
- **輸入**：小明首先用 原房、原憑證摘要與 Clock=t+30 執行同步。
- **觀測通道**：`OnlineRoomStore.sync` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 timeout，勝方 小華，棋步數 1。原小明的 Membership 回傳應有終局，兩席時間不續期。
- **必須不變**：原局、先手與 1 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：操作回傳或拒絕看似正確，卻首讀到錯誤裁定、勝方或額外棋步。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-18 在線情境的小華同步先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標同步結束後缺少應有的保存結果
- **前置條件**：Fixture「在線對手期限房」；在到期前關閉 HTTP context。將時鐘推進至 t+30。
- **輸入**：小華首先用 原房、原憑證摘要與 Clock=t+30 執行同步。
- **觀測通道**：`OnlineRoomStore.sync` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 timeout，勝方 小華，棋步數 1。原小華的 Membership 回傳應有終局，至少小明原時間不變。
- **必須不變**：原局、先手與 1 手位置。未發起同步者的最後確認時間。
- **預期 Red**：操作回傳或拒絕看似正確，卻首讀到錯誤裁定、勝方或額外棋步。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-19 暫離情境的小明同步先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標同步結束後缺少應有的保存結果
- **前置條件**：Fixture「暫離對手期限房」；在到期前關閉 HTTP context，再將時鐘推進至 t+30。
- **輸入**：小明首先用 原房、原憑證摘要與 Clock=t+30 執行同步。
- **觀測通道**：`OnlineRoomStore.sync` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 in_progress，勝方 空，棋步數 1。首讀棋局未終局，勝方為空。原小明的 Membership 之 room.status=paused。不改兩席原時間。
- **必須不變**：原局、先手與 1 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：回傳 room.status=playing，或首讀小明 lastSeenAt 變成 t+30。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-20 暫離情境的小華同步先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標同步結束後缺少應有的保存結果
- **前置條件**：Fixture「暫離對手期限房」；在到期前關閉 HTTP context。將時鐘推進至 t+30。
- **輸入**：小華首先用 原房、原憑證摘要與 Clock=t+30 執行同步。
- **觀測通道**：`OnlineRoomStore.sync` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 timeout，勝方 小華，棋步數 1。原小華的 Membership 回傳應有終局。首讀小華 lastSeenAt=t+30，小明仍為 t0。
- **必須不變**：原局、先手與 1 手位置。未發起同步者的最後確認時間。
- **預期 Red**：同步回應仍等待，或首讀沒有保存 timeout、小華勝和小華的新最後在線時間。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-21 同時到期情境的小華同步先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標同步結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；在到期前關閉 HTTP context。將時鐘推進至 t+30。
- **輸入**：小華首先用 原房、原憑證摘要與 Clock=t+30 執行同步。
- **觀測通道**：`OnlineRoomStore.sync` 的回傳或拒絕；結束後讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：首讀保存 void，勝方 空，棋步數 1。原小華的 Membership 回傳應有作廢終局，不改兩席原時間。
- **必須不變**：原局、先手與 1 手位置。仍在位的玩家之原最後確認時間。
- **預期 Red**：操作回傳或拒絕看似正確，卻首讀到錯誤裁定、勝方或額外棋步。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-22 獨立定時評估：在線對手勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止定時評估漏存依期限應有的結果
- **前置條件**：Fixture「在線對手期限房」；在到期前關閉 HTTP context。
- **輸入**：在 t+30 只執行 assessRooms(Clock)。
- **觀測通道**：定時方法返回後首讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`；無房內請求。
- **預期輸出**：已保存 result=timeout、勝方 小華；維持一手。
- **必須不變**：小明 t0 與小華原最後確認時間。
- **預期 Red**：呼叫返回後所保存結果與期限分支不符。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-23 獨立定時評估：另一席仍可返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止尚有合法重連時間時定時評估提前裁定終局
- **前置條件**：Fixture「暫離對手期限房」；在到期前關閉 HTTP context。
- **輸入**：在 t+30 只執行 assessRooms(Clock)。
- **觀測通道**：定時方法返回後首讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`；無房內請求。
- **預期輸出**：已保存 result=in_progress、勝方 空；維持一手。
- **必須不變**：小明 t0 與小華原最後確認時間。
- **預期 Red**：首讀已變為 timeout 或 void。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-24 獨立定時評估：另一席其後亦屆期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止定時評估漏存依期限應有的結果
- **前置條件**：Fixture「暫離對手期限房」；在到期前關閉 HTTP context。在 t+30 先獨立評估，再唯讀確認 result=in_progress、無勝方。
- **輸入**：在 t+54 只執行 assessRooms(Clock)。
- **觀測通道**：定時方法返回後首讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`；無房內請求。
- **預期輸出**：已保存 result=void、勝方 空；維持一手。
- **必須不變**：小明 t0 與小華原最後確認時間。
- **預期 Red**：呼叫返回後所保存結果與期限分支不符。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-25 獨立定時評估：同時到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止定時評估漏存依期限應有的結果
- **前置條件**：Fixture「期限房」；在到期前關閉 HTTP context。
- **輸入**：在 t+30 只執行 assessRooms(Clock)。
- **觀測通道**：定時方法返回後首讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`；無房內請求。
- **預期輸出**：已保存 result=void、勝方 空；維持一手。
- **必須不變**：小明 t0 與小華原最後確認時間。
- **預期 Red**：呼叫返回後所保存結果與期限分支不符。
- **需求依據**：FR-010、FR-015、US2-4


#### DB-26 重送原先拒絕的落子仍保存期限裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止重播原拒絕時跳過應即時保存的到期裁定。
- **前置條件**：Fixture「期限房」；在到期前關閉 HTTP context。小華在 t+29 以原房、原憑證摘要、O8、原請求摘要、原 gameId、turn=2、column=3 呼叫 play，取得暫停拒絕。
- **輸入**：於 t+30，按原參數再次呼叫 `OnlineRoomStore.play`，只把 now 改為 t+30。
- **觀測通道**：比對兩次 Store 拒絕；第二次返回後首讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：第二次仍重播原暫停拒絕；首讀保存 result=timeout，勝方為小華。
- **必須不變**：原局與先手、原欄 1 的唯一棋步、兩席及 t0／t+28 原最後在線時間。
- **預期 Red**：第二次重播原拒絕，但首讀仍是 in_progress、沒有勝方。
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### BE-18 有效離開判認輸，重送不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止主動離開未保存對手勝
- **前置條件**：Fixture「一手對戰」
- **輸入**：小明以 O8 離房；待第一次回應及保存首讀完成才以同 O8 重送；之後由仍在線小華以原身分同步。
- **觀測通道**：第一次 200 回應後首讀 `OnlineRoomStore.savedGame`，再比對重送收據與小華同步快照。
- **預期輸出**：首次已保存 resignation、小華勝；重送回首次收據、room=null。小華快照 finished 且 game.result 為 resignation。
- **必須不變**：第一手欄 1、棋局 ID、先手。
- **預期 Red**：兩次回成功，首讀仍是 in_progress。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-19 原頁重開服務續回資料

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`
- **意圖**：防止重啟後找不回有效原席
- **前置條件**：Fixture「在線對手期限房」；關閉 HTTP，保留同資料庫。
- **輸入**：在 t+29.999 重啟 HTTP，小明用原 Bearer 同步。完成首次唯讀後，小美持原 code 用自己的 Bearer 與 O1、nickname=小美 嘗試加入。
- **觀測通道**：同步快照，立即首讀 OnlineRoomStore.savedGame 和 OnlineRoomStore.members，再觀測小美加入回應。
- **預期輸出**：同步 200，status=playing，同 room、youMemberId、gameId、原棋步，下一手屬小華；首讀保存原棋局與兩席。小美加入被拒、沒有小明席。
- **必須不變**：小明紅、小華黃、欄 1 底紅及一手。
- **預期 Red**：小明只能建立新局，原 gameId 取不回。
- **需求依據**：FR-010、FR-011、FR-015、US2-3


#### BE-20 HTTP 在線情境的小明落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的落子 回傳錯誤的期限結果
- **前置條件**：Fixture「期限房」；小華於 t0 以 O4 合法下欄 2 為第 2 手，使小明成為當前玩家。小華在 t+28 作最後一次同步；停用頁面流量和額外房內命令。
- **輸入**：t+30，小明以原 Bearer、原 roomId 送 `{"operationId":O8,"gameId":原局,"turnNumber":3,"columnNumber":3}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 result=timeout，勝方 小華。
- **必須不變**：原棋步與仍有席玩家的原最後在線時間。
- **預期 Red**：回 200 且棋步多一手，或回 403 但首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-21 HTTP 在線情境的小華落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的落子 回傳錯誤的期限結果
- **前置條件**：Fixture「在線對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小華以原 Bearer、原 roomId 送 `{"operationId":O8,"gameId":原局,"turnNumber":2,"columnNumber":3}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：409 GAME_FINISHED；首讀保存 result=timeout，勝方 小華。
- **必須不變**：原棋步與仍有席玩家的原最後在線時間。
- **預期 Red**：回 200 且確認第 2 手，或回 409 但首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-22 HTTP 暫離情境的小明落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的落子 回傳錯誤的期限結果
- **前置條件**：Fixture「期限房」；小華於 t0 以 O4 合法下欄 2 為第 2 手，使小明成為當前玩家。小華在 t+24 作最後一次同步；停用頁面流量和額外房內命令。
- **輸入**：t+30，小明以原 Bearer、原 roomId 送 `{"operationId":O8,"gameId":原局,"turnNumber":3,"columnNumber":3}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 result=in_progress，勝方 空。
- **必須不變**：原棋步與仍有席玩家的原最後在線時間。
- **預期 Red**：回 403，但首讀已提早寫成 timeout 或新增第 3 手。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-23 HTTP 暫離情境的小華落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的落子 回傳錯誤的期限結果
- **前置條件**：Fixture「暫離對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小華以原 Bearer、原 roomId 送 `{"operationId":O8,"gameId":原局,"turnNumber":2,"columnNumber":3}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：409 GAME_PAUSED；首讀保存 result=in_progress，勝方 空。
- **必須不變**：原棋局、先手、第一手及兩席；小明最後在線 t0，小華最後在線 t+24。
- **預期 Red**：回 409，但小華原最後在線時間已變成 t+30，或出現第 2 手。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-24 HTTP 同時到期情境的小華落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的落子 回傳錯誤的期限結果
- **前置條件**：Fixture「期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小華以原 Bearer、原 roomId 送 `{"operationId":O8,"gameId":原局,"turnNumber":2,"columnNumber":3}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 result=void，勝方 空。
- **必須不變**：原棋步與仍有席玩家的原最後在線時間。
- **預期 Red**：回 403，但首讀仍為 in_progress 或已有勝方。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-25 HTTP 在線情境的小明離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的離房 回傳錯誤的期限結果
- **前置條件**：Fixture「在線對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小明以原 Bearer、原 roomId 送 `{"operationId":O8}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 result=timeout、勝方小華，原兩席均仍有效於資料層。
- **必須不變**：原棋步與仍有席玩家的原最後在線時間。
- **預期 Red**：回 403，但首讀為 resignation 或不見原小明席。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-26 HTTP 在線情境的小華離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的離房 回傳錯誤的期限結果
- **前置條件**：Fixture「在線對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小華以原 Bearer、原 roomId 送 `{"operationId":O8}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200，原成員的 leave 收據；首讀保存 result=timeout、勝方小華，有效席只剩小明。
- **必須不變**：原棋步與仍有席玩家的原最後在線時間。
- **預期 Red**：回 200，但首讀為 resignation、小明獲勝。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-27 HTTP 暫離情境的小明離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的離房 回傳錯誤的期限結果
- **前置條件**：Fixture「暫離對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小明以原 Bearer、原 roomId 送 `{"operationId":O8}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 result=in_progress、沒有勝方，原兩席均仍有效於資料層。
- **必須不變**：原棋步與仍有席玩家的原最後在線時間。
- **預期 Red**：回 403，但首讀不見小明原席或已有勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-28 HTTP 暫離情境的小華離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的離房 回傳錯誤的期限結果
- **前置條件**：Fixture「暫離對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小華以原 Bearer、原 roomId 送 `{"operationId":O8}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200，原成員的 leave 收據；首讀保存 result=resignation、勝方小明，有效席只剩小明。
- **必須不變**：原棋步與仍有席玩家的原最後在線時間。
- **預期 Red**：回 200，但首讀仍為 in_progress 或小華席仍有效。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-29 HTTP 同時到期情境的小華離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的離房 回傳錯誤的期限結果
- **前置條件**：Fixture「期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小華以原 Bearer、原 roomId 送 `{"operationId":O8}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 result=void、沒有勝方，原兩席均仍有效於資料層。
- **必須不變**：原棋步與仍有席玩家的原最後在線時間。
- **預期 Red**：回 403，但首讀仍為 in_progress 或已有勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-30 HTTP 在線情境的小明同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的同步 回傳錯誤的期限結果
- **前置條件**：Fixture「在線對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小明以原 Bearer、原 roomId 送出無 body 的請求。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200；快照的 result=timeout、canAct=false；首讀保存 result=timeout，勝方 小華。
- **必須不變**：原棋步與仍有席玩家的原最後在線時間。
- **預期 Red**：回 200，但快照 canAct=true，或首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-31 HTTP 在線情境的小華同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的同步 回傳錯誤的期限結果
- **前置條件**：Fixture「在線對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小華以原 Bearer、原 roomId 送出無 body 的請求。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200；快照的 result=timeout；首讀保存 result=timeout，勝方 小華。
- **必須不變**：原棋步、原房席、先手及未發起同步的小明最後在線時間 t0。
- **預期 Red**：回 200，但快照仍為 in_progress，或首讀沒有保存 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-32 HTTP 暫離情境的小明同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的同步 回傳錯誤的期限結果
- **前置條件**：Fixture「暫離對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小明以原 Bearer、原 roomId 送出無 body 的請求。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200；快照 status=paused、result=in_progress、canAct=false；首讀保存 result=in_progress，勝方 空。
- **必須不變**：原棋步與仍有席玩家的原最後在線時間。
- **預期 Red**：回 200，但快照 status=playing 或小明原時間已變成 t+30。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-33 HTTP 暫離情境的小華同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的同步 回傳錯誤的期限結果
- **前置條件**：Fixture「暫離對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小華以原 Bearer、原 roomId 送出無 body 的請求。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200；快照 status=finished、game.result=timeout、勝方小華。首讀保存同一裁定，小華 lastSeenAt=t+30。
- **必須不變**：原棋步、原房席、先手及未發起同步的小明最後在線時間 t0。
- **預期 Red**：回 200，但快照仍為 paused，或首讀沒有保存小華 timeout 勝。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-34 HTTP 同時到期情境的小華同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的同步 回傳錯誤的期限結果
- **前置條件**：Fixture「期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小華以原 Bearer、原 roomId 送出無 body 的請求。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200；快照的 result=void、canAct=false；首讀保存 result=void，勝方 空。
- **必須不變**：原棋步與仍有席玩家的原最後在線時間。
- **預期 Red**：回 200，但快照 canAct=true，或首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-35 過期前拒絕落子的回應重送

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`
- **意圖**：防止重送原拒絕時期限裁定延後
- **前置條件**：Fixture「在線對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。小華在 t+29 用 O8、原 gameId、turnNumber=2、columnNumber=3 取得 409 GAME_PAUSED。
- **輸入**：小華 t+30 以相同原請求再送一次。
- **觀測通道**：HTTP 原拒絕狀態；首讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：仍為原 409 GAME_PAUSED；保存 timeout、小華勝。
- **必須不變**：只有原第 1 手，原兩席最後在線時間未更新。
- **預期 Red**：回原錯誤正確，首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### FE-06 兩頁離線後原位續局與到期

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／隔離頁面、同步、回原席
- **意圖**：防止同一分頁的續局行為忽略原席重連期限。
- **前置條件**：環境「資料隔離、時間」
- **輸入**：
  1. 小明、小華分別開獨立頁面。小明在「線上雙人」填小明、按「建立房間」，小華填小華和原房碼、按「加入房間」。雙方各按「準備」。小明按欄 1。以小明最後一次成功同步的業務時間記為 t0，同時隔離小明頁，只保留小華連線。
  2. 推時至 t+5，讓小華取得原房的新同步快照，再查看畫面。
  3. 小華持續連線；在 t+29 解除小明網路隔離並重整原頁，等第一個成功同步。
  4. 重置環境，按第 1 步重建另一個獨立房。小華同步保持在線，小明隔離至 t+30。小華取得裁定後，小明解除隔離並重整原頁。
- **觀測通道**：兩個前景頁面的房、席、棋盤、回合／結果文字與欄按鈕。
- **預期輸出**：
  1. 雙方手數 1，欄 1 底紅，小華是下一手。
  2. 小華看到「等待重連」、保留原盤且各欄停用。
  3. 小明看到原房、原紅席與原棋局；兩頁仍只有一手、小華下一手且可操作。
  4. 小華勝，原因為對手重連已逾時；小明返回無法改變裁定，雙方盤面鎖住。
- **必須不變**：無。流程開始前沒有既存棋局；各步的預期輸出比對已確認的原棋盤。
- **預期 Red**：原小明重整進入新席，或已逾時返回恢復了行棋。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4


#### FE-07 畫面確認離開後對手獲勝

- **類型**：TDD Slice
- **介面／seam**：F3／「離開房間」
- **意圖**：防止認輸後仍允許對手落子
- **前置條件**：Fixture「兩頁一手」
- **輸入**：小明按「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁面終局文字與欄按鈕。
- **預期輸出**：顯示「小華獲勝。小明已認輸」，全欄停用。
- **必須不變**：保持原欄 1 紅棋。
- **預期 Red**：畫面顯示勝方，但欄可繼續使用。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：兩位玩家與房外訪客驗證訊息及重整後順序（FE-08）。

#### BE-36 兩則訊息原順序保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止保存後讀回的訊息順序錯誤
- **前置條件**：Fixture「一手對戰」
- **輸入**：先由小明 O8 送 messageText=你好，再由小華 O8 送 messageText=收到。保留資料庫重啟 HTTP，再由雙方各讀一次。
- **觀測通道**：兩個送出 HTTP 收據與其快照、重開後兩席各自的 GET、OnlineRoomStore.savedGame 首讀。
- **預期輸出**：雙方 GET 200，恰好兩則依 1、2 值排序，暱稱與發訊者 ID 分別原小明、小華，文字逐碼位為你好、收到。
- **必須不變**：原房、先手、欄 1 紅棋及小華下一手。
- **預期 Red**：重開後首列先顯示小華，或失去其中一列。
- **需求依據**：FR-012、FR-015、US3-1


#### BE-37 合法訊息重送只留一則

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止兩個同一傳送操作各新增一則
- **前置條件**：Fixture「一手對戰」
- **輸入**：讓小明同 O8、messageText=你好 同時送兩次；兩次都完成後再重送一次。
- **觀測通道**：三次 HTTP 收據及快照、兩席各 GET messages；第一批回應完成後先 GET 再重送。
- **預期輸出**：三次都是 200，收據的訊息與序號相同。第一批完成及重送後，兩席清單都恰一則原小明的「你好」。
- **必須不變**：原棋局、盤面、回合。
- **預期 Red**：重送回原收據但讀得兩筆。
- **需求依據**：FR-012、FR-016、SC-005

#### BE-38 拒絕房外讀

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外讀破壞房內訊息保障
- **前置條件**：Fixture「有一則訊息」
- **輸入**：小美以原 Bearer 送出無 body 的請求。
- **觀測通道**：HTTP 錯誤，房內小華 GET 既有訊息。
- **預期輸出**：403 ROOM_FORBIDDEN；錯誤回應無房間、盤面、訊息或其他玩家資料。
- **必須不變**：GET 仍只有小明原訊息、原暱稱與原順序。
- **預期 Red**：回 403，但錯誤回應帶出原訊息。
- **需求依據**：FR-013、US3-2、SC-005

#### BE-39 拒絕房外寫

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外請求遭拒仍改寫房內訊息。
- **前置條件**：Fixture「有一則訊息」
- **輸入**：小美以原 Bearer 送 你好 及新 O9。
- **觀測通道**：HTTP 錯誤，房內小華 GET 既有訊息。
- **預期輸出**：403 ROOM_FORBIDDEN；錯誤回應無房間、盤面、訊息或其他玩家資料。
- **必須不變**：GET 仍只有小明原訊息、原暱稱與原順序。
- **預期 Red**：回 403，但小華首次 GET 多出小美的訊息。
- **需求依據**：FR-013、US3-2

#### BE-40 拒絕純空白

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白訊息遭拒仍被保存。
- **前置條件**：Fixture「有一則訊息」
- **輸入**：小明以原 Bearer 送 兩個 U+0020 及新 O9。
- **觀測通道**：HTTP 錯誤，房內小華 GET 既有訊息。
- **預期輸出**：400 MESSAGE_BLANK；錯誤回應無房間、盤面、訊息或其他玩家資料。
- **必須不變**：GET 仍只有小明原訊息、原暱稱與原順序。
- **預期 Red**：回 400，但小華首次 GET 多出被拒的訊息。
- **需求依據**：FR-013、US3-2

#### BE-41 拒絕超長

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止超長訊息遭拒仍被保存。
- **前置條件**：Fixture「有一則訊息」
- **輸入**：小明以原 Bearer 送 101 個 😀（U+1F600） 及新 O9。
- **觀測通道**：HTTP 錯誤，房內小華 GET 既有訊息。
- **預期輸出**：400 MESSAGE_TOO_LONG；錯誤回應無房間、盤面、訊息或其他玩家資料。
- **必須不變**：GET 仍只有小明原訊息、原暱稱與原順序。
- **預期 Red**：回 400，但小華首次 GET 多出被拒的訊息。
- **需求依據**：FR-013、US3-2

#### BE-42 恰好 100 個 Unicode 碼位可送

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止把 100 個非 BMP 碼位誤判為超過上限
- **前置條件**：Fixture「一手對戰」
- **輸入**：在獨立資料重置中，小明 O8 分別送 99 個、100 個 😀（U+1F600）。
- **觀測通道**：HTTP 收據及 RoomSnapshot、小華 GET。
- **預期輸出**：兩個獨立分支各為 200，收據與 GET 逐碼位等於原訊息，字數分別 99 與 100。
- **必須不變**：房、席、原棋步。
- **預期 Red**：100 碼位被拒為 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、US3-2

#### BE-43 HTTP 在線情境的小明聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`
- **意圖**：防止傳送訊息回應後留下錯誤的期限裁定
- **前置條件**：Fixture「在線對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小明以原 Bearer 對原房送 `{"operationId":O8,"messageText":"收到"}`。
- **觀測通道**：HTTP 回應後首讀 OnlineRoomStore.savedGame、OnlineRoomStore.members，再由合格原席小華 GET 訊息。
- **預期輸出**：首讀保存 result=timeout、勝方 小華。403 RECONNECT_EXPIRED，回應無訊息與房間。
- **必須不變**：原棋步、先手、原最後在線時間；小華的 GET 清單仍空。
- **預期 Red**：回 403，但首讀仍為 in_progress 或可讀到新訊息。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、US2-4

#### BE-44 HTTP 在線情境的小華聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`
- **意圖**：防止傳送訊息回應後留下錯誤的期限裁定
- **前置條件**：Fixture「在線對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小華以原 Bearer 對原房送 `{"operationId":O8,"messageText":"收到"}`。
- **觀測通道**：HTTP 回應後首讀 OnlineRoomStore.savedGame、OnlineRoomStore.members，再由合格原席小華 GET 訊息。
- **預期輸出**：首讀保存 result=timeout、勝方 小華。200，原收據及房內排序帶此訊息。
- **必須不變**：原棋步、先手、原最後在線時間。
- **預期 Red**：回 200 且有訊息收據，但首讀仍為 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、US2-4


#### BE-45 HTTP 暫離情境的小明聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`
- **意圖**：防止傳送訊息回應後留下錯誤的期限裁定
- **前置條件**：Fixture「暫離對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小明以原 Bearer 對原房送 `{"operationId":O8,"messageText":"收到"}`。
- **觀測通道**：HTTP 回應後首讀 OnlineRoomStore.savedGame、OnlineRoomStore.members，再由合格原席小華 GET 訊息。
- **預期輸出**：首讀保存 result=in_progress、勝方 空。403 RECONNECT_EXPIRED，回應無訊息與房間。
- **必須不變**：原棋步、先手、原最後在線時間；小華的 GET 表示清單仍空。
- **預期 Red**：回 403，但首讀已有勝方、刷新小明時間或可讀到新訊息。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、US2-4

#### BE-46 HTTP 暫離情境的小華聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`
- **意圖**：防止傳送訊息回應後留下錯誤的期限裁定
- **前置條件**：Fixture「暫離對手期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小華以原 Bearer 對原房送 `{"operationId":O8,"messageText":"收到"}`。
- **觀測通道**：HTTP 回應後首讀 OnlineRoomStore.savedGame、OnlineRoomStore.members，再由合格原席小華 GET 訊息。
- **預期輸出**：首讀保存 result=in_progress、勝方 空。200，room.status=paused，原收據及房內排序帶此訊息。
- **必須不變**：原棋步、先手、原最後在線時間。
- **預期 Red**：回 200 且有訊息收據，但首讀已將小華時間刷新或將棋局裁為 timeout。
- **需求依據**：FR-010、FR-012、FR-015、US2-4


#### BE-47 HTTP 同時到期情境的小華聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`
- **意圖**：防止傳送訊息回應後留下錯誤的期限裁定
- **前置條件**：Fixture「期限房」；停用頁面流量與額外房內命令，HTTP context 保持啟動。
- **輸入**：t+30，小華以原 Bearer 對原房送 `{"operationId":O8,"messageText":"收到"}`。
- **觀測通道**：HTTP 回應後首讀 OnlineRoomStore.savedGame、OnlineRoomStore.members。兩席均到期，無合格成員可另證明訊息未入列。
- **預期輸出**：首讀保存 result=void、勝方 空。403 RECONNECT_EXPIRED，回應無訊息與房間。
- **必須不變**：原棋步、先手、原房席及原最後在線時間。
- **預期 Red**：回 403，但首讀仍為 in_progress 或已有勝方。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、US2-4

#### FE-08 房內兩頁與房外頁面驗證聊天

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4、B3／聊天、原頁重整
- **意圖**：防止重整、權限與顯示破壞同房聊天
- **前置條件**：Fixture「兩頁一手」；小美另開獨立頁，僅知原房碼，沒有原席憑證。
- **輸入**：
  1. 小明送「你好」，確認後小華再送「<b>將軍</b>」。
  2. 小華重整原分頁。
  3. 小美在「線上雙人」填小美與原房碼嘗試加入。同一小美頁以自己的 Bearer 對原 roomId 送 GET messages，再送 POST messages，body 為 O1 與 messageText=你好。原 roomId 取自建房回應，供第三頁提出同房請求。
- **觀測通道**：三個隔離頁面聊天清單及房內盤、回合；房外讀寫回應。
- **預期輸出**：
  1. 雙方有相同兩則，暱稱依序小明、小華；「<b>將軍</b>」以可見純文字完整呈現。兩頁仍同一手及小華回合。
  2. 小華恢復原席，兩則順序、暱稱、內容、盤面及回合均相同。
  3. 小美無原房席，兩個請求均為 403 ROOM_FORBIDDEN，沒有回傳任何房內訊息，小美頁看到 0 則。兩原頁訊息順序、盤面與回合未變。
- **必須不變**：原房、兩房內席、欄 1 紅棋與小華下一手。
- **預期 Red**：重整後順序反轉，或小美讀到任一則。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-09 輸入錯誤保留原清單與草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止拒絕非法輸入時清掉原內容
- **前置條件**：Fixture「兩頁有一則訊息」
- **輸入**：分別在資料重置後輸入兩個空格、101 個「好」，按傳送。
- **觀測通道**：輸入區、提示、兩頁聊天清單。
- **預期輸出**：兩空格顯示「請輸入訊息」；101 個好顯示「訊息最多 100 字」。各分支原草稿保留。
- **必須不變**：兩頁仍只有小明原訊息。
- **預期 Red**：顯示提示但刪掉原清單或草稿。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁落子確認後對手 ≤ 2 秒顯示手與新回合 | Acceptance Journey | FE-01 | 落子確認和畫面達標都有可直接量測的單次門檻 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、FE-01 |
| FR-002 | US1 | DB-02、BE-02、BE-05 |
| FR-003 | US1 | BE-03、FE-01 |
| FR-004 | US1 | BE-06、BE-07、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-03、BE-06、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、DB-04、DB-05、DB-07、DB-08、DB-09、DB-10、DB-11、DB-26、BE-20、BE-21、BE-22、BE-23、BE-24 |
| FR-006 | US1 | BE-13、BE-14、BE-15、BE-16、BE-17、FE-01 |
| FR-007 | US1 | BE-04、BE-05 |
| FR-008 | US2 | DB-15、BE-18、FE-07 |
| FR-009 | US2 | DB-04、DB-05、FE-06 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、DB-23、DB-24、DB-25、DB-26、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、FE-06、BE-43、BE-44、BE-45、BE-46、BE-47 |
| FR-011 | US2 | DB-06、BE-19、FE-06 |
| FR-012 | US3 | BE-36、BE-37、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、FE-08 |
| FR-013 | US3 | BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-45、BE-47、FE-08、FE-09 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、BE-13、BE-14、BE-15、BE-16、BE-17、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、DB-23、DB-24、DB-25、DB-26、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、FE-06、BE-36、BE-43、BE-44、BE-45、BE-46、BE-47、FE-08 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-01、BE-03、BE-04、BE-07、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-26、BE-18、BE-35、BE-37 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-03、BE-07 |
| SC-004 | US3 | FE-08 |
| SC-005 | US3 | BE-37、BE-38、FE-08 |

NFR-001、SC-002、FR-017、FR-018 由前端畫面組驗證，後端無法斷言頁面延時、模式或樣式。FR-005 的合法行棋及拒絕分支由後端斷言，畫面操作會先停用，不一定能送出同一組非法請求。FR-016 的重送與競爭由後端驗證，按鈕停用和輪詢不能替代同時提交。SC-003 由後端驗實際落子及提交次數，兩頁終局僅補充使用結果。

## 風險與未涵蓋

- 只有後端和資料組獨立觀測 FR-002、FR-007、FR-016、SC-003 的競爭、釋位或重送提交結果。頁面停用可能擋住原請求，頁面成功結果也無法辨識實際寫入次數。

- 落子、離房或聊天只留下 in_progress 時，若它沒有保存 room.status=paused，而另一個同步稍後補寫，仍可能通過。可由同步返回值檢查 DB-19 及 BE-32 的等待狀態，並用 BE-46 成功回應檢查聊天時頁面可見狀態。這些資料無法證明其它操作在回應前保存了 paused；缺少直接唯讀房間狀態或可歸因的提交觀測。DB-15 對合法離房驗最終認輸、勝方及釋席，公開觀測無法辨別交易中只跳過等待分支但終局一致的做法。
- DB-22～DB-25 驗直接定時評估的資料效果。缺少實際排程開始／提交的可歸因能力；使用者旅程沒辦法單獨證明排程掛載或當次寫入者。

- OpenAPI 將期限裁定要求與請求拒絕分開。保存證據用公開唯讀方法。HTTP 測試環境的 Clock 不隔離 `OnlinePresenceScheduler`。實際注入接線、定時註冊及鎖行為待 TDD。
- `savedGame` 不回 room.status；`members` 只返回仍有效的席。第一個唯讀觀測可證明棋局仍 in_progress、棋步及席時間，等待畫面和狀態由 sync／前端斷言。未主張「等待」狀態自身的持久化已獨立取證。
- 參考能力未提供帶原玩家身分的獨立聊天寫入入口、可證明排程未介入的 HTTP 時序、或確定裁定寫入者的證據。聊天期限案例保留 HTTP 回應、首讀保存結果與不續期，無法歸因裁定到該聊天操作。
- BE-47 的 403 只能驗拒絕、無訊息回傳及棋局與在線時間。兩席同時到期，沒有可確認為仍有訊息讀取權的原席，也無公開 D4 資料讀取宣告，無法證明該訊息未被誤存。
- FE-08 可從第三頁執行同源的 HTTP 請求並檢查房外清單；UI 規劃未指定房外訪客可抵達的聊天頁入口，故不斷言小美能在聊天面板觸發表單錯誤。
- 沒有查證真 MySQL 交易指定語句失敗的控制入口。暫未規劃對該中斷點注入錯誤，避免以資料庫替身證明真交易。同房正常交易的保存結果、競爭、重送、同資料庫重啟仍列案例。
- 既有應用在隔離專案無可執行來源。FR-017 驗可進入雙模式、同機輪替，及電腦在合法欄下一手。原電腦策略、其局面選點與效能基線缺資料，暫無精度斷言。
