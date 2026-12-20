# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/` 的 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml 與 ui/plan.md。
- **不納入**：
 - 對戰技能、公開配對、會員及排行榜、線上再戰與單方重開、跨裝置接管與歷史清單。規格 Out of Scope 明確排除這些功能。沒有排除任何已編號需求。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 首先建立既有席位、開局與棋步的前提。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 空盤與已下一手由 US1 提供。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 保證聊天不改棋局，並使用已核對的重整、續局及期限行為。 |

- 各故事以公開行為建立後續測試要用的前提。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3 O1、O5、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3 O2、§4–5 | US1、US2 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3、§4–5 | US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1、US3 | 後端與資料 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1、US2 | 後端與資料 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom、info；`data/data-model.dbml` D3 | US1、US2、US3 | 後端與資料 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages、info | US3 | 後端與資料 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端與資料 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2、US3 | 後端與資料 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2、US3 | 後端與資料 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端與資料 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與資料 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4，直接公開資料層與真 HTTP 測試 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium，獨立前景頁與真 HTTP 服務 | `npm --prefix connect-four/frontend run test:e2e` |

測試工具、層級與命令沿用 `research.md` §4、`techstack.md` 及 `plan.md` Source Code。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam 與最早可用 | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`members`、`savedGame`，US1 DB-01 至 DB-02 實作後 | D1、D2 | 跨交易讀回原席及棋局、唯一開局 | Bearer 解析與 HTTP 合約 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready`，US1 BE-01 至 BE-04 待建 | B1、D1 | 房碼准入、獨立準備、收據及競爭 | 真實雙頁畫面 |
| `POST /api/online/rooms/{roomId}/moves`，US1 BE-05 待建 | B2、D2 | 合法行棋、拒絕理由、收據、終局 | 對手顯示延遲 |
| `POST /api/online/rooms/{roomId}/leave`，US1 BE-12 待建；`POST /api/online/rooms/{roomId}/sync`，US2 續局案例待建 | B3、D1、D2、D3 | 授權、離開、續局與逾時狀態 | 有排程時的提交歸因，除非另有控制證據 |
| `OnlineRoomStore.sync`、`play`、`leave`、`assessRooms`，US2 DB-03 至 DB-10 待建；`moves`、`savedGame`、`members` 為唯讀取證 | D2、D3 | 隔離同房其他寫入者，驗提交及最早可讀結果 | HTTP 負載、Bearer 轉換、瀏覽器操作及實際排程接線 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`，US3 BE-22 待建 | B4、D4 | 合規文字、序位、授權與服務重啟持久化；GET 不續期 | 排程與 POST 的獨立歸因、DOM 純文字呈現 |
| 模式選單、同房準備、落子、舊快照與終局流程，US1 FE-01 待建 | F1、F2 | 同房、版本、手數與回合、兩頁實際操作 | HTTP 拒絕與資料層競態的所有分支 |
| 原頁重連及離房，US2 FE-05 待建；房內聊天，US3 FE-07 待建 | F3、F4 | 原席重整、顯示逾時及認輸、純文字與訊息隔離 | 僅靠畫面不能識別是哪一個交易寫入 |

- 公開方法能力依 research.md §3–4 及 `reference/connect-four/backend/` 中的 OnlineRoomStore、OnlineRoomService、OnlineRoom、OnlinePresenceScheduler 和 OnlineTestEnvironment 摘錄。HTTP 依當前 OpenAPI，欄位與摘錄不同時採用當前合約。資料層摘錄沒有聊天公開寫入或查詢，故透過契約中的 GET 核對持久層；待取得公開宣告再考慮直接分案。任何入口仍需實作驗證。

### 可能受干擾情境的公開邊界與首讀

共同依據為 `specs/001-connect-four-online/spec.md` FR-009、FR-010、FR-016、當前 `contracts/openapi.yaml` 的 info 與各操作、`research.md` §2–4、`data/data-model.dbml` D2–D4、`reference/connect-four/backend/src/main/java/tw/connectfour/` 的 Store、Service、Controller、Domain 宣告及排程摘錄。以同房同一時序比較，保留真 HTTP 的路由、Bearer、欄位映射及雙頁結果。

| 情境與案例 | 執行目標及取證 | 其他候選與排除理由 |
| --- | --- | --- |
| 5 秒邊界小華以原身分同步，DB-03 | 等於和前一微秒各單獨呼叫 `Store.sync`（即 `OnlineRoomStore.sync`），以 Membership 看 room.status，跨連線唯讀 members 看最後在線 | F3 前景輪詢、B3 POST sync、`OnlineRoomService.sync` 都是同步路徑，但在 HTTP context 有定時評估，而且 Service 的建構及隔離所需接線未查證。Domain `checkIn` 依原資料做決策，沒有憑證核對、續期提交。排程能產生 paused，但不能替小華續期。 |
| 已到期小明同步；在線小華同步，DB-04、DB-05、BE-19、FE-05 | 同一房在 T0+26 秒只同步小華，T0+30 秒以 TA 或 TB 分開呼叫 `Store.sync`。房仍未裁定時先唯讀確認，呼叫結束後跨連線先 `savedGame`、後 `members`。保留 HTTP 過期小明持原憑證讀終局，以及雙頁可見結果 | 同步的完整路徑為 F3、B3 POST sync、Service.sync、Store.sync。Domain checkIn/evaluate/snapshot 不能證明保存或原角色授權。排程、對方分頁同步、合法落子／離房／發訊息皆可完成裁定，但不等於目標同步或其續期，會掩蓋漏裁定。以唯讀 Store/SavedGame 查詢取證，不用第二次 sync 修復。 |
| 到期時小明仍是原當前玩家；小華在線且是原當前玩家，DB-06、DB-07、BE-17、BE-18 | 在各自可達的空盤改用不同先手，避免 WRONG_TURN 掩蓋錯誤。以原角色雜湊、合法棋局／手數／欄呼叫 `Store.play`，完成後獨立連線首讀保存結果，並核對零棋步及兩席最後在線；HTTP 保留可見拒絕和保存結果 | F2 落子操作、B2 POST moves、Service.play 同屬完整路徑，不能靠只管制頁面來排除後端 scheduler。Domain play 沒有續局的交易、角色憑證與裁定提交。Store.addMove 雖可改棋步，並未顯示有身份、輪替、逾時及收據交易。任何 sync、leave、chat、assessRooms 可另行裁定而掩蓋 play 漏做；都從 Store 樣本排除。 |
| 到期小明離房；仍在線小華離房，DB-08、DB-09、BE-21 | 隔離後以原角色呼叫 `Store.leave`，先跨連線查 timeout／勝方／原棋步，再用 members 確認過期者未續期及在線離房者釋席。前者拒絕但須提交裁定，後者可離房且不得翻成對手勝 | F3 離房確認、B3 POST leave、Service.leave 同為整合路徑，沿用 BE-21、FE-06。Domain resign/finish 可改記憶體結果，未處理時效、席位與提交；其他有期限操作及排程能先裁定，同樣排除。唯讀結果不證明已離開者保存的時間。 |
| 沒有玩家請求的到期；一人到期且另一人尚離線，DB-10、DB-11 | 分庫直接呼叫 `Store.assessRooms` 或 `Store.sync`。DB-10 的雙到期只能有一次評估；DB-11 首讀必須在小華返回前。跨連線取證 | 實際排程包裝呼叫 Service.assessRooms，參考類別及方法非公開 seam，且啟用、時點與寫入者未查證。Domain evaluate 只可證明狀態決策。DB-10 不證明 Spring 排程接線。同步、落子、離房、聊天雖可造成到期結果，會引入玩家請求，無法替代排程情境。 |
| 到期小明發訊息；小華仍在線合法發訊息，BE-29、BE-30 | 保留 F4／B4 POST messages，先讀 `savedGame` 和 `members`，再由小華 GET messages（讀取不更新遊戲及在線）。可驗寫入權限、訊息及應可見的裁定 | Controller/Service/Store/Domain 摘錄未提供可獨立呼叫、具相同角色與提交效果的聊天入口。F4 經相同 HTTP 路徑。B4 GET 僅讀，不能當送出；B3 sync、B2 移動、B3 leave 及 `Store.assessRooms` 可能先補裁定但不會執行原聊天。無可靠排程隔離或寫入者證據，不能把首讀的終局歸因給聊天交易。 |
| 正常操作、拒絕、重送、晚到、重啟與雙頁（US1、US2、US3） | 固定有效在線時間，避免排程造成不同時間狀態。正常輸入後使用 `members`、`savedGame`、`moves` 或 GET messages。FE-02 要讀到特意延後的回應處理完成後、下一次同步交付前的畫面。BE-20、BE-31 首讀分別在同步前及以唯讀聊天作觀測 | `createRoom`、`addMember`、`createGame`、`addMove` 能部分建立資源，會略過准入、準備、棋局／收據限制，不能替代 registerRoom／joinRoom／ready／play。第二次操作或下次輪詢可能修復首次錯誤，使用首操作後的唯讀值與回應；整合案例保留公開 HTTP 與 UI。共同起跑只定義重疊輸入，無法證明資料庫內哪個請求先得鎖。 |

## 測試資料與環境

### 環境

- **資料庫**：MySQL 8.4 InnoDB，隔離容器 `connect_four_test`，每案例新庫套用 Flyway，重啟案例唯獨重用同一庫。瀏覽器案例各自使用測試資料庫與服務，使用 research.md §2 的測試埠 8194／5194。
- **資料層隔離**：只建構 `OnlineRoomStore(Connections)` 指向該容器，不啟動 HTTP context、排程或分頁。用另一線的唯讀公開方法觀測提交。research.md §3 證實直接建構能力與 SELECT 摘錄。
- **時間**：固定 T0=2026-12-13 00:00:00 UTC。資料層輸入指定 Instant 或同一固定 Clock，HTTP 及瀏覽器預計用注入業務時鐘，精度到微秒。背景處理與時鐘共用的接線要在實作時確認。
- **先手**：固定小明，除明列小華先手的案例。抽籤來源能注入，見 research.md §4。
- **識別值**：測試輸入的 R、A、B 為 UUID `00000000-0000-4000-8000-000000000101`、`00000000-0000-4000-8000-000000000102`、`00000000-0000-4000-8000-000000000103`。TA、TB 為長度 32、分別由 0x11 和 0x22 重複組成的測試憑證雜湊，H1 至 H6 分別為 32 個 0x31 至 0x36。操作 n 一律為 `00000000-0000-4000-8000-` 加前補零至 12 位的 n。HTTP 分頁各自提供高熵 Bearer，以建立房與入房回應擷取 roomId、code、成員 ID，開局回應擷取 gameId。〈房碼〉、〈原棋局 ID〉各代入這些值。
- **瀏覽器斷線控制**：各頁獨立 Chromium 情境，隔離單頁網路。時間邊界案例按步只放行明列的同步請求，舊回應案例保留已取得的原 HTTP 快照再交付。
- **本機同步量測**：兩個前景頁面均連線，無額外網路延遲且背景資料庫隔離。不啟用瀏覽器斷線及人為回應暫留。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層單席 | R、CF01、小明 A | 環境「資料庫」；`registerRoom(R, CF01, A, 小明, TA, 操作 1, H1, T0)` | US1 DB-01 後 |
| 資料層空盤 | R 雙席、小明 A、小華 B、零手 | 資料層單席；`joinRoom(CF01, B, 小華, TB, 操作 2, H2, T0)`；`ready(R, TA, 操作 3, H3, T0, 首手 0)` 再以 TB、操作 4、H4、T0、首手 0 準備 | US1 DB-02 後 |
| API 單席等候房 | 小明已開房 | 空庫；小明 Bearer 送 `POST /api/online/rooms`，暱稱「小明」、操作 11 | US1 BE-01 後 |
| API 雙席等候房 | 小明與小華尚未準備 | API 單席等候房；小華 Bearer 送 `POST /api/online/rooms/join`，暱稱「小華」、操作 12、原房碼 | US1 BE-02 後 |
| API 空盤 | 雙席、小明先手，next turn=1 | API 雙席等候房；小明、小華分別向 `POST /api/online/rooms/{roomId}/ready` 送操作 15、16 | US1 BE-04 後 |
| API 一手盤 | 小明已落第 1 欄底列，輪小華 | API 空盤；小明送 `POST /api/online/rooms/{roomId}/moves`，原棋局 ID、操作 17、手數 1、欄 1 | US1 BE-05 後 |
| API 七手終局 | 小明直連四 | API 空盤；同一 moves 端點交替送 1、2、1、2、1、2、1 欄，各手依欄序編號，操作 201–207 | US1 BE-05 後 |
| 獨立首頁 | 小明、小華或小美看見模式選單 | 環境「瀏覽器斷線控制」；各自開四子棋首頁 | US1 FE-01 後 |
| 瀏覽器空盤 | 小明、小華在同一房，已開局 | 獨立首頁；小明選「線上雙人」，以「小明」建房；小華以「小華」與該房碼加入。雙方按「準備」 | US1 FE-01 後 |
| 資料層小華第 26 秒在線 | 原棋局無裁定；小明最後在線 T0，小華最後在線 T0 + 26 秒，環境「資料層隔離」 | 由「資料層空盤」建立，第一次只讓小華用 `sync(R, TB, Clock)` 同步（時鐘 T0 + 26 秒），首讀 savedGame 和 members | US2 DB-03 後 |
| API 一則訊息 | 一手盤與第 1 則「<b>將軍</b>」 | API 一手盤；小明 Bearer 向 `POST /api/online/rooms/{roomId}/messages` 送文字及操作 90 | US3 BE-22 後 |

**棋步資料**（列座標依合約由底至頂，所列每組的終局均需驗算）：

- 橫線：[1, 7, 7, 5, 2, 4, 4, 6]。第 8 手終局 connect_four、勝方小華。
- 右下斜線：[4, 7, 1, 2, 5, 6, 6, 2, 4, 6, 3, 2, 2, 3, 3]。第 15 手終局 connect_four、勝方小明。
- 右上斜線：[2, 2, 2, 4, 5, 1, 4, 1, 4, 6, 3, 5, 3, 4, 1, 3]。第 16 手終局 connect_four、勝方小華。
- 無連四滿盤：[1, 7, 7, 5, 2, 4, 4, 4, 3, 2, 7, 7, 5, 1, 2, 3, 7, 2, 4, 4, 3, 2, 5, 2, 4, 7, 6, 5, 3, 3, 1, 1, 5, 5, 3, 6, 1, 1, 6, 6, 6, 6]。第 42 手終局 draw、勝方空值。
- 有連四滿盤：[5, 2, 1, 5, 1, 1, 2, 1, 5, 2, 4, 6, 7, 4, 2, 3, 3, 5, 1, 2, 7, 6, 6, 3, 3, 2, 1, 5, 4, 3, 3, 4, 4, 5, 4, 6, 6, 7, 7, 7, 7, 6]。第 42 手終局 connect_four、勝方小華。
- 七手直線為 1、2、1、2、1、2、1，小明第 7 手占第 1 欄底 4 列。
- 滿欄前綴交替同欄六手，因此第七手無合法空格且前六手沒有連四。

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

- 「等於」指同一欄位值；「恰好」指集合無更多成員。訊息及棋步清單以明列順序逐欄比對。
- 「原值／維持」與輸入前公開讀值比對。「無」表示輸入前沒有可觀測的指定狀態。
- 「首讀」是目標操作完成後經另一連線讀到的第一筆，同時按案例列出的隔離環境判定歸因範圍。
- 「沒有／不含」指指定項目的筆數為 0。頁面文字用可見文字比較。
- 「包含」與「顯示」分別指回應結構或畫面有列出的值；「非空」指有值且不是空字串；「停止落子」指所有欄操作停用。集合未要求排序時逐項比對成員。
- 「2 秒內」以成功確認與預期可見結果的單調時間差判斷，包含等於 2 秒。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證。

#### DB-01 建房提交後保存原席

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`members`
- **意圖**：防止開房回傳成功卻沒有提交成員。
- **前置條件**：環境「資料庫、時間、識別值」
- **輸入**：小明以房碼 CF01、環境中的 R、A、TA、H1、時間 T0 及操作 1 呼叫 `registerRoom`。
- **觀測通道**：回傳及另一連線首次 `members(R)`。
- **預期輸出**：回傳的房與席 ID 是 R、A。成員恰好小明一席，未準備，最後在線為 T0。
- **必須不變**：無，輸入前沒有此房的可讀狀態。
- **預期 Red**：回傳已分配 A，但 members 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 開局只提交一個空盤

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.joinRoom`、`ready`、`savedGame`
- **意圖**：防止開局結果未持久化。
- **前置條件**：Fixture「資料層單席」。
- **輸入**：用 CF01、B、TB、H2、操作 2、T0 加入小華。小明與小華各用 TA、TB、H3、H4、操作 3、4、T0 依序準備，先手來源固定 0。
- **觀測通道**：小華成功加入後先從另一連線查 `members(R)` 確認 A、B，然後執行準備。第一次、第二次準備後分別由另一條連線讀取 `savedGame(R)` 及 `members(R)`。
- **預期輸出**：第一次讀不到棋局。第二次讀得唯一遊戲 ID、先手 A、無棋步、in_progress、勝方空值。
- **必須不變**：從小華加入、雙方開始準備前算起，該房席位恰好 A、B。
- **預期 Red**：第二次準備成功後 savedGame 仍空。
- **需求依據**：FR-003、FR-015

#### BE-01 Bearer 建房分配原席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房回傳未綁定原分頁的席位。
- **前置條件**：環境「資料庫、時間、識別值」
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000011", "nickname":"小明"}。
- **觀測通道**：HTTP 回應。
- **預期輸出**：201，房碼非空，狀態 waiting，房內只有小明紅席，youMemberId 等於小明的成員 ID。
- **必須不變**：無，輸入前沒有此房的可讀狀態。
- **預期 Red**：201，但 youMemberId 與唯一席位 ID 不同。
- **需求依據**：FR-001、US1-1

#### BE-02 競爭最後可用席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止同房第三席被接受。
- **前置條件**：Fixture「API 單席等候房」
- **輸入**：小華、小美以各自 Bearer 同時用回傳房碼送 {"operationId":"00000000-0000-4000-8000-000000000012", "code":"〈房碼〉", "nickname":"小華"}、{"operationId":"00000000-0000-4000-8000-000000000013", "code":"〈房碼〉", "nickname":"小美"}。
- **觀測通道**：兩份 HTTP 回應；完成後首次 `members(roomId)`。
- **預期輸出**：恰好一個 201，另一個 409 ROOM_FULL。保存恰好兩席。
- **必須不變**：原小明 ID 與紅席維持。
- **預期 Red**：兩份皆 201。
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 加入重送回原收據

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止回應遺失後重送重新分配席位。
- **前置條件**：Fixture「API 單席等候房」
- **輸入**：小華用原房碼送 {"operationId":"00000000-0000-4000-8000-000000000014", "code":"〈房碼〉", "nickname":"小華"}，丟棄第一次客戶端收到的回應後，原 Bearer 重送同請求。
- **觀測通道**：收集兩份 HTTP 回應及唯讀 members。
- **預期輸出**：兩次 201 且 receipt 完全相同，兩次 B 席 ID 相同，存量只有二席。
- **必須不變**：小明席位不變。
- **預期 Red**：重送回 ROOM_FULL。
- **需求依據**：FR-016

#### BE-04 兩席準備只建立一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重複準備換掉已確認的棋局。
- **前置條件**：Fixture「API 雙席等候房」
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000015"}；小華以 {"operationId":"00000000-0000-4000-8000-000000000016"} 重疊送兩次。
- **觀測通道**：三份 HTTP 回應及唯讀 savedGame。
- **預期輸出**：小明回應只有自己準備且 game 為空；小華兩次取得同收據，同一個已保存的 game ID；空盤、下一手 1、先手小明。
- **必須不變**：兩人暱稱與席位不變。
- **預期 Red**：兩次準備回不同 game ID。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 合法落子保存且換手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法棋子未按重力及回合保存。
- **前置條件**：Fixture「API 空盤」 合法落子的時間固定為 T0 + 4 秒，期間無同步。
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000017", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":1}。
- **觀測通道**：HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。 另從 members 讀兩席最後在線。
- **預期輸出**：200，lastMove 為紅第 1 欄底列第 1 手，moveCount=1，turnNumber=2，輪到小華，持久層只有第 1 手第 1 欄。
- **必須不變**：game.id、先手與原結果 in_progress 相同。 兩席最後在線均仍為 T0。
- **預期 Red**：200 且回應顯示第 1 手，但首次唯讀 moves 仍為空。
- **需求依據**：FR-004、FR-005、FR-010、FR-015、US1-4

#### BE-06 相同棋步重疊只確認一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同操作雙提交重複入帳。
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明以相同原 Bearer 重疊送兩次 {"operationId":"00000000-0000-4000-8000-000000000018", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":3}。
- **觀測通道**：兩份 HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：兩份皆 200，receipt 等同；棋步恰好第 1 手第 3 欄；moveCount=1 且輪到小華。
- **必須不變**：game.id 與先手相同。
- **預期 Red**：持久層手數為 2。
- **需求依據**：FR-016、SC-003

#### BE-07 拒絕錯玩家的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止接受錯玩家的落子。
- **前置條件**：Fixture「API 空盤」
- **輸入**：小華 送 {"operationId":"00000000-0000-4000-8000-000000000027", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":1}。
- **觀測通道**：HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：已確認棋步及手數維持前置值。 原結果及勝方不變。
- **預期 Red**：200 且保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-08 拒絕錯手數的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止接受錯手數的落子。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小華 送 {"operationId":"00000000-0000-4000-8000-000000000028", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":2}。
- **觀測通道**：HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已確認棋步及手數維持前置值。 原結果及勝方不變。
- **預期 Red**：200 且保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-09 拒絕滿欄的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止接受滿欄的落子。
- **前置條件**：Fixture「API 空盤」。依序交替合法落第 1 欄 6 手
- **輸入**：小明 送 {"operationId":"00000000-0000-4000-8000-000000000029", "gameId":"〈原棋局 ID〉", "turnNumber":7, "columnNumber":1}。
- **觀測通道**：HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：已確認棋步及手數維持前置值。 原結果及勝方不變。
- **預期 Red**：200 且保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕越界的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止接受越界的落子。
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明 送 {"operationId":"00000000-0000-4000-8000-000000000030", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":8}。
- **觀測通道**：HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：已確認棋步及手數維持前置值。 原結果及勝方不變。
- **預期 Red**：200 且保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕已終局的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止接受已終局的落子。
- **前置條件**：Fixture「API 七手終局」。
- **輸入**：小華 送 {"operationId":"00000000-0000-4000-8000-000000000031", "gameId":"〈原棋局 ID〉", "turnNumber":8, "columnNumber":2}。
- **觀測通道**：HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：已確認棋步及手數維持前置值。 原結果及勝方不變。
- **預期 Red**：200 且保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-12 等候離房清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止等候離房後沿用舊準備狀態。
- **前置條件**：Fixture「API 雙席等候房」。小明用操作 40 準備。
- **輸入**：小華送 {"operationId":"00000000-0000-4000-8000-000000000041"}。
- **觀測通道**：離房回應及首次唯讀 members；確認後小美由原房碼加入。
- **預期輸出**：200，離房快照為 null，離房後只留小明且 ready=false；小美以同碼取得已釋席。
- **必須不變**：小明仍保有原 ID 與紅席。
- **預期 Red**：小華離房成功但小明仍 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-13 最後一席離房使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止舊房碼讓其他人重開舊房。
- **前置條件**：Fixture「API 單席等候房」
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000042"}；小美送 {"operationId":"00000000-0000-4000-8000-000000000043", "code":"〈房碼〉", "nickname":"小美"}。
- **觀測通道**：離房與加入 HTTP 回應。
- **預期輸出**：離房 200 且 room=null；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，原席位正是要移除的對象。
- **預期 Red**：離房成功後小美以舊碼得到 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-14 連四方向與滿盤優先序

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局結果與最後一手達成的條件不符。
- **前置條件**：Fixture「API 空盤」
- **輸入**：各組重建空盤。依「棋步資料」的欄序交替送出，奇數手小明、偶數手小華，operationId 末 12 位為 200 加手數，各組隔離。
- **觀測通道**：每手 HTTP 回應，最後一手後首次唯讀 savedGame。
- **預期輸出**：前綴各手 in_progress；最後一手的手數、result 與勝方等於「棋步資料」，終局回應的 currentMemberId、turnNumber 皆 null。
- **必須不變**：每組的既有棋步前綴保持原欄序。
- **預期 Red**：最後一手已連四且滿盤，卻保存 draw。
- **需求依據**：FR-006、US1-6

#### FE-01 兩頁從建房玩到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／線上雙人公開路徑
- **意圖**：防止兩個獨立頁面無法共同完成同一棋局。
- **前置條件**：環境「瀏覽器斷線控制」。小明、小華各在獨立首頁看到模式選單。
- **輸入**：
 1. 小明選「線上雙人」，輸入暱稱「小明」並按「建立房間」。
 2. 小華選「線上雙人」，輸入「小華」及小明看到的房碼，按「加入房間」。
 3. 小明、小華依序按「準備」。
 4. 按確認次序，小明點第 1 欄，小華點第 2 欄，交替直到第 7 手。每手等對方讀到該手後才走下一手。
- **觀測通道**：雙頁可見座位、房碼、盤面、手數、行棋提示、勝方、各欄可用性；真 HTTP 往返。
- **預期輸出**：
 1. 小明以紅席等候，看到非空房碼。
 2. 兩頁房碼一致，顯示小明及小華，自己的席位不同。
 3. 雙頁同一個 7 欄 × 6 列空盤，只有小明可落子。
 4. 每手兩頁新棋與手數相同，行棋者輪換；第 7 手小明在第 1 欄底列至第 4 列直連四，兩頁顯示「小明獲勝」，所有欄均停用。
- **必須不變**：入房後兩人暱稱及座位在開局及終局時維持原值。
- **預期 Red**：最終小明已下第 7 手時，小華仍看到進行中。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到較舊快照不能覆蓋新盤

- **類型**：TDD Slice
- **介面／seam**：F2／同房棋盤公開同步路徑
- **意圖**：防止舊回應覆蓋已確認第 2 手。
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：各組先記錄同房較低 revision 的空盤回應。小明點第 1 欄，小華點第 2 欄。兩頁確認第 2 手後依序向各頁交付各自暫留的回應；到下一個更新回應送達前完成首次畫面取證。
- **觀測通道**：暫留回應交付前後的 HTTP revision 及兩頁公開棋盤、手數、回合；觀測在下一個新版回應交付之前。
- **預期輸出**：兩頁第 1 欄底列紅、第 2 欄底列黃、已下 2 手，輪到小明。
- **必須不變**：舊回應抵達前的確認盤與回合不變。
- **預期 Red**：收到舊回應後出現空盤或誤顯示手數。
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式仍可落子

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單
- **意圖**：防止線上模式讓既有模式不可行棋。
- **前置條件**：Fixture「獨立首頁」
- **輸入**：在各自新頁分別進入「同機雙人」和「人機對戰」，首手按第 1 欄。
- **觀測通道**：兩頁模式、盤面與操作可用性。
- **預期輸出**：同機第 1 欄底列落一紅棋並輪到黃方；人機模式先收下玩家第 1 欄底列紅棋，電腦行棋期間停用玩家欄，首次電腦回應確認後換回玩家。
- **必須不變**：無。輸入前第 1 欄為空，測試操作會改變盤面。
- **預期 Red**：其中一個模式按第 1 欄後沒有玩家棋子。
- **需求依據**：FR-017、US1-8

#### FE-04 線上盤採用設計配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上盤失去可辨識的桌遊外觀。
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：小明按第 1 欄，小華按第 2 欄。
- **觀測通道**：可見棋盤、棋色、背景與已計算的字體。
- **預期輸出**：背景 #0B1630，紅棋 #F76472，黃棋 #FFD15C，系統 sans-serif 字族；欄位可聚焦，座位有文字名稱。
- **必須不變**：兩頁確認後各自暱稱仍相同。
- **預期 Red**：黃色棋以紅色呈現。
- **需求依據**：FR-018、US1-8

#### NV-01 確認成功後對手兩秒內看見

- **類型**：NFR 驗證
- **介面／seam**：F2、B2、B3／兩前景頁面真實落子及同步
- **意圖**：防止本機雙頁在確認後超過 2 秒才同步盤和回合。
- **前置條件**：Fixture「瀏覽器空盤」及環境「本機同步量測」。
- **量測步驟**：在 3 間獨立房中各交替落 6 手，欄序 1、2、1、2、1、2。共同單調時間來源記錄落子方成功確認時刻，以及對手首次同時看到該手與新回合的時刻。等待該手完成才提交下一手。
- **觀測通道**：落子成功確認及對手可見棋子、手數與回合，18 筆時間差。
- **通過門檻**：18 筆全部小於或等於 2.000 秒；缺一筆視為失敗。
- **執行時機**：US1 的前端案例完成後。
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-05 驗證。

#### DB-03 單獨同步在 5 秒前後判定暫離

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`members`
- **意圖**：防止暫離門檻把等於 5 秒排除。
- **前置條件**：Fixture「資料層空盤」。環境「資料層隔離」。
- **輸入**：各自重建後讓小華在 T0 + 4.999999 秒及 T0 + 5 秒同步，固定小明最後在線為 T0。
- **觀測通道**：sync 回傳的 Membership 與唯讀 members、savedGame。
- **預期輸出**：前者 playing，後者 paused；兩次均只把小華的最後在線分別改成該次同步時刻。
- **必須不變**：小明的 lastSeenAt=T0；原盤與結果相同。
- **預期 Red**：恰好 5 秒仍回 playing。
- **需求依據**：FR-009、FR-010、US2-2

#### DB-04 已到期小明同步的到期效果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止同步漏掉應在本交易保存的到期處理。
- **前置條件**：Fixture「資料層小華第 26 秒在線」。確認 savedGame 仍為 in_progress，推進到 T0 + 30 秒。期間沒有 HTTP、分頁、排程及其他房間寫入。
- **輸入**：已到期小明於 T0 + 30 秒以 `sync(R, TA, Clock)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：小明首次送出的同步完成後保存 timeout、勝方 B，原身分讀到該終局。
- **必須不變**：A 最後在線 T0，B 是 T0 + 26 秒，棋步不變。
- **預期 Red**：同步回應顯示 timeout，但另一條連線首次保存結果仍為 in_progress；若錯誤將到期當返回，members 會讀到 A 被續期至 T0 + 30 秒。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 仍在線小華同步的到期效果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止同步漏掉應在本交易保存的到期處理。
- **前置條件**：Fixture「資料層小華第 26 秒在線」。確認 savedGame 仍為 in_progress，推進到 T0 + 30 秒。期間沒有 HTTP、分頁、排程及其他房間寫入。
- **輸入**：仍在線小華於 T0 + 30 秒以 `sync(R, TB, Clock)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：同步結束後首次 savedGame 是 timeout、勝方 B；Membership 同時呈現已確定的同一棋局。
- **必須不變**：A 最後在線 T0，棋步不變。
- **預期 Red**：小華同步回房時 savedGame 仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 已到期小明落子仍須提交到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止拒絕落子同時遺漏應提交的到期裁定。
- **前置條件**：Fixture「資料層小華第 26 秒在線」。確認 savedGame 仍為 in_progress，推進到 T0 + 30 秒。期間沒有 HTTP、分頁、排程及其他房間寫入。
- **輸入**：已到期小明呼叫 `play(R, TA, 操作 66, H5, 原棋局 ID, 1, 1, T0 + 30 秒)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：提交後首次端點讀得 timeout 且勝方 B，沒有成功棋步。
- **必須不變**：棋步仍空，A 與 B 的最後在線分別是 T0 與 T0 + 26 秒。
- **預期 Red**：落子被拒，但另連線首先讀到 in_progress。
- **需求依據**：FR-009、FR-010、FR-016、US2-4

#### DB-07 仍在線小華落子仍須提交到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止拒絕落子同時遺漏應提交的到期裁定。
- **前置條件**：Fixture「資料層小華第 26 秒在線」。確認 savedGame 仍為 in_progress，推進到 T0 + 30 秒。期間沒有 HTTP、分頁、排程及其他房間寫入。開局時將同一 Fixture 的先手來源設為 1，輪到小華。
- **輸入**：仍在線小華呼叫 `play(R, TB, 操作 67, H5, 原棋局 ID, 1, 1, T0 + 30 秒)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：提交後首次端點讀得 timeout 且勝方 B，沒有成功棋步。
- **必須不變**：棋步仍空，A 與 B 的最後在線分別是 T0 與 T0 + 26 秒。
- **預期 Red**：落子被拒，但另連線首先讀到 in_progress。
- **需求依據**：FR-009、FR-010、FR-016、US2-4

#### DB-08 已到期小明離房時保存到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止主動離房覆蓋同時應確定的逾時勝負。
- **前置條件**：Fixture「資料層小華第 26 秒在線」。確認 savedGame 仍為 in_progress，推進到 T0 + 30 秒。期間沒有 HTTP、分頁、排程及其他房間寫入。
- **輸入**：已到期小明呼叫 `leave(R, TA, 操作 68, H6, Clock)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：小明命令遭拒，首次讀得 timeout、勝方 B。
- **必須不變**：棋步仍空，小明仍在有效席位且 lastSeenAt=T0，小華 lastSeenAt=T0 + 26 秒。
- **預期 Red**：首讀 result=resignation 且勝方為離房者的對手。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-09 仍在線小華離房時保存到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止主動離房覆蓋同時應確定的逾時勝負。
- **前置條件**：Fixture「資料層小華第 26 秒在線」。確認 savedGame 仍為 in_progress，推進到 T0 + 30 秒。期間沒有 HTTP、分頁、排程及其他房間寫入。
- **輸入**：仍在線小華呼叫 `leave(R, TB, 操作 69, H6, Clock)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：小華離開成功，首次讀得 timeout、勝方 B；members 只顯示小明的席位。
- **必須不變**：原棋步仍空，小明身份與 T0 最後在線值不變。
- **預期 Red**：首讀 result=resignation 且勝方為離房者的對手。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-10 定時評估單獨裁定兩人到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`、`members`
- **意圖**：防止沒人同步時無法保存作廢。
- **前置條件**：Fixture「資料層空盤」。使用兩房的獨立樣本並隔離排程及玩家流量。樣本一的兩席最後在線均為 T0。樣本二小華只在 T0 + 10 秒同步一次，兩席最後在線各為 T0、T0 + 10 秒。兩房均先讀得 in_progress。
- **輸入**：樣本一在 T0 + 30 秒單獨呼叫一次 `assessRooms(Clock)`。樣本二在 T0 + 30 秒先呼叫一次，首讀完成後，在 T0 + 40 秒再呼叫一次。兩次之間無玩家操作。
- **觀測通道**：各次呼叫返回後，用另一條連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：樣本一在 T0 + 30 秒首讀為 void、無勝方。樣本二在 T0 + 30 秒首讀仍未終局，無勝方，T0 + 40 秒才首讀到 void 且無勝方。
- **必須不變**：各樣本兩席維持各自原最後在線值，原棋步保持空。
- **預期 Red**：樣本二在第二人 T0 + 40 秒到期時，首讀仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 一人逾時後等待對手返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止仍可重連但未返回的席位提早獲勝。
- **前置條件**：Fixture「資料層空盤」。小華只在 T0 + 10 秒以 TB 同步一次。環境「資料層隔離」。
- **輸入**：T0 + 30 秒由小明 TA 同步；首次唯讀後，在 T0 + 31 秒由小華 TB 同步。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。 每次 sync 後各讀一次。
- **預期輸出**：小明同步回 paused，尚無勝方；其後小華同步保存 timeout、勝方 B。
- **必須不變**：小明 lastSeenAt 保持 T0，原棋步清單保持空。
- **預期 Red**：小明同步後首次唯讀已出現 timeout。
- **需求依據**：FR-010、US2-4

#### BE-15 對局離房認輸並保留收據

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止主動離開未記錄對手勝出。
- **前置條件**：Fixture「API 一手盤」 固定離房命令於 T0 + 4 秒，不放行玩家同步。
- **輸入**：小明同一 Bearer 先後兩次送 {"operationId":"00000000-0000-4000-8000-000000000080"}。
- **觀測通道**：兩份離房回應；首次離房完成先唯讀 savedGame 再送第二次。 首讀另以 members 查對手最後在線及有效席位。
- **預期輸出**：兩次 200、room=null 且同一收據；首次 savedGame 結果 resignation、勝方小華。 首次 members 只有小華。
- **必須不變**：已確認棋步及手數維持前置值。 小華最後在線維持 T0。
- **預期 Red**：離房成功，首次 savedGame 結果仍為 in_progress。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### BE-16 對手正好暫離時拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止仍在線當前玩家趁對手暫離行棋。
- **前置條件**：Fixture「API 一手盤」。小華為當前玩家，兩人最後在線均為 T0。於 T0 + 4 秒僅小華同步，先確認同步回 200、playing，members 中小華最後在線為 T0 + 4 秒。固定 T0 + 5 秒，關閉所有分頁輪詢；HTTP 定時評估仍可能已先暫停，這個整合案驗可見拒絕與不變狀態。
- **輸入**：小華送 {"operationId":"00000000-0000-4000-8000-000000000081", "gameId":"〈原棋局 ID〉", "turnNumber":2, "columnNumber":2}。
- **觀測通道**：HTTP 回應、唯讀 savedGame、members。
- **預期輸出**：409 GAME_PAUSED。
- **必須不變**：已確認棋步及手數維持前置值。 結果原為 in_progress 不變，小華 lastSeenAt=T0 + 4 秒。
- **預期 Red**：回應 200，保存新棋步。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-17 到期邊界由小明送出合法棋步

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限已生效時仍接受原本合法的棋步。
- **前置條件**：Fixture「API 空盤」。輪到小明，兩席最後在線 T0。小華只在 T0 + 26 秒同步。到 T0 + 30 秒只允許目標 HTTP 請求。 僅隔離其他玩家請求。HTTP 排程仍可能先處理，保存結果只當作整合結果。
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000082", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":1}。
- **觀測通道**：HTTP 回應；先以 savedGame、members 取首筆唯讀。
- **預期輸出**：403 RECONNECT_EXPIRED 或 409 GAME_FINISHED，依實際到期與終局的判定先後。沒有新增棋步，首次讀得 timeout、勝方小華。
- **必須不變**：棋步仍空，兩人不因落子續期。
- **預期 Red**：200 且保存新棋步。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-18 到期邊界由小華送出合法棋步

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限已生效時仍接受原本合法的棋步。
- **前置條件**：Fixture「API 一手盤」。小明在 T0 已經合法落第一手，輪到小華，且兩人最後在線仍為 T0。小華只在 T0 + 26 秒同步。到 T0 + 30 秒只允許目標 HTTP 請求。排程仍可能先處理，保存結果只當作整合結果。
- **輸入**：小華送 {"operationId":"00000000-0000-4000-8000-000000000083", "gameId":"〈原棋局 ID〉", "turnNumber":2, "columnNumber":2}。
- **觀測通道**：HTTP 回應；先以 savedGame、members 取首筆唯讀。
- **預期輸出**：409 GAME_FINISHED，沒有新增棋步；首次保存的結果 timeout，勝方小華。
- **必須不變**：僅保留小明第 1 手第 1 欄，兩人不因落子續期。
- **預期 Red**：200 且保存新棋步。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-19 到期身分不能續期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止正好到期的原分頁被重新授予操作資格。
- **前置條件**：Fixture「API 空盤」。小明最後在線 T0，小華僅於 T0 + 26 秒同步。到 T0 + 30 秒只允許小明同步。 僅隔離其他玩家請求。HTTP 排程仍可能先處理，保存結果只當作整合結果。
- **輸入**：小明使用原 Bearer 送無 body 同步。
- **觀測通道**：回應及首次 savedGame、members。
- **預期輸出**：200，canAct=false、小明 presence=expired，返回並保存 timeout，勝方小華。
- **必須不變**：小明 lastSeenAt=T0，棋步不變。
- **預期 Red**：200 且 canAct=true。
- **需求依據**：FR-010、US2-4

#### BE-20 重啟後期限內回原棋局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟遺失最後確認棋局。
- **前置條件**：Fixture「API 一手盤」。T0 + 26 秒只讓小華同步，使用原資料庫重啟。固定時鐘直到服務可接受請求。
- **輸入**：在 T0 + 29.999999 秒小明用原 Bearer 送無 body 同步。
- **觀測通道**：重啟後先唯讀 savedGame、members；再讀小明的 HTTP 回應。
- **預期輸出**：小明 200 且原 ID、原席與 game ID 相同，playing、moveCount=1、currentMemberId=小華。
- **必須不變**：棋步第 1 欄底列紅棋，先手，結果 in_progress 與原值相同。
- **預期 Red**：原玩家重啟後拿到空盤。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-21 到期離房不覆蓋勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止同時應確定逾時時，被離房操作覆寫為認輸。
- **前置條件**：Fixture「API 空盤」。小明最後在線 T0，小華在 T0 + 26 秒同步一次。於 T0 + 30 秒建立各自獨立樣本，分別由小明和小華送請求。 僅隔離其他玩家請求。HTTP 排程仍可能先處理，保存結果只當作整合結果。
- **輸入**：兩組各用本人原 Bearer 送 {"operationId":"00000000-0000-4000-8000-000000000087"}。
- **觀測通道**：HTTP 回應；首次 savedGame、members。
- **預期輸出**：逾期小明受拒；在線小華離房可成功；兩組保存的結果均為 timeout，勝方小華。
- **必須不變**：棋步仍空，逾期小明沒有更新最後在線。
- **預期 Red**：在線小華離房被記為 resignation，且小明反而獲勝。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### FE-05 一手後斷線、原席續局及到期

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2、B3、D3／原分頁斷線與返回
- **意圖**：防止兩名玩家無法在可重連情境保持同一盤。
- **前置條件**：Fixture「瀏覽器空盤」。環境「時間」及「瀏覽器斷線控制」。
- **輸入**：
 1. 兩組獨立房中小明都點第 1 欄。兩頁確認後，以 T0 為小明最後在線，隔離小明分頁。
 2. 兩組在 T0 + 5 秒讓小華同步。
 3. 第一組讓小華在 T0 + 26 秒同步，於 T0 + 29 秒恢復小明連線並重整原頁。
 4. 第二組只讓小華於 T0 + 26 秒同步，到 T0 + 30 秒由小華同步，再恢復並重整小明原頁。
- **觀測通道**：雙頁可見狀態、盤、手數、回合、座位、按鈕及勝方。
- **預期輸出**：
 1. 兩頁同一手，第 1 欄底列紅，輪到小華。
 2. 小華顯示「等待重連」，棋盤鎖定。
 3. 小明仍在原紅席、原房且盤保持一手；兩頁恢復對局且只可由小華行棋。
 4. 小華顯示「小華獲勝。對手重連已逾時」所代表的逾時勝方及鎖盤結果。原逾時頁只能讀原裁定，沒有操作資格。
- **必須不變**：各組已落定的第 1 手在暫停、續局、到期後保持。
- **預期 Red**：第一組小明提早返回卻在原房看到空盤；第二組小明逾時原頁回來後仍可落第一手之後的棋步。
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-06 主動離開顯示認輸勝方

- **類型**：TDD Slice
- **介面／seam**：F3、F2、B3／離開確認及對手結果
- **意圖**：防止認輸未顯示在仍留房玩家的棋盤。
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華頁面可見勝方及欄位可用性。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，各欄停止落子。
- **必須不變**：原空棋盤保留。
- **預期 Red**：小華頁仍顯示輪到玩家並可落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-07 驗證。

#### BE-22 合法聊天保存原文和發訊者

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法聊天未以發訊者原樣保存。
- **前置條件**：Fixture「API 一手盤」 設定發訊息時鐘於 T0 + 4 秒，從落子後不再同步。
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000090", "messageText":"<b>將軍</b>"}，小華送 {"operationId":"00000000-0000-4000-8000-000000000091", "messageText":"收到"}。
- **觀測通道**：每次 POST 完成後先以小華 GET messages，再唯讀 members、savedGame，才放行下一次 POST。
- **預期輸出**：兩次 200。首次讀到恰好一則，序號 1 小明原字串。第二次讀到兩則，依序為序號 1 小明原字串與序號 2 小華「收到」。
- **必須不變**：第一手及 in_progress 不變；以兩次 POST 的房間快照核對都輪到小華，members 顯示兩席 lastSeenAt 皆 T0。
- **預期 Red**：讀回內容為「將軍」且標記被剝除。
- **需求依據**：FR-010、FR-012、FR-014、FR-015、US3-1、US3-3

#### BE-23 拒絕純空白訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規內容寫入聊天。
- **前置條件**：Fixture「API 一則訊息」。
- **輸入**：小華以操作 123 傳 messageText 為兩個 ASCII 空白。
- **觀測通道**：HTTP 回應；小明先 GET。
- **預期輸出**：400 MESSAGE_BLANK，沒有新增訊息。
- **必須不變**：原清單恰好仍只有序號 1 的小明原訊息。
- **預期 Red**：200 且清單多一筆。
- **需求依據**：FR-013、US3-2

#### BE-24 拒絕超過 100 碼位訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規內容寫入聊天。
- **前置條件**：Fixture「API 一則訊息」。
- **輸入**：小華以操作 124 傳 messageText 為101 個 😀。
- **觀測通道**：HTTP 回應；小明先 GET。
- **預期輸出**：400 MESSAGE_TOO_LONG，沒有新增訊息。
- **必須不變**：原清單恰好仍只有序號 1 的小明原訊息。
- **預期 Red**：200 且清單多一筆。
- **需求依據**：FR-013、US3-2

#### BE-25 允許恰好 100 Unicode 碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止字數上限依 UTF-16 單元誤拒合法文字。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小華用操作 125 送 messageText 為 100 個 😀；以獨立房另測 99 個。
- **觀測通道**：HTTP 回應；小明先 GET，再唯讀 savedGame。
- **預期輸出**：兩份各自為 200 且只保存一筆，原字串長度分別為 100 與 99 個碼位。
- **必須不變**：原第 1 手的手數及欄位、先手與 in_progress 保持。
- **預期 Red**：100 個 😀 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-013

#### BE-26 房外無法讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止持房碼的房外訪客取得房內聊天能力。
- **前置條件**：Fixture「API 一則訊息」。小美只有房碼和自己的 Bearer。
- **輸入**：小美送請求，不含 body。
- **觀測通道**：訪客 HTTP 回應；小明立即 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含原房訊息。
- **必須不變**：小明查到的訊息恰好維持原有的一筆。
- **預期 Red**：訪客回 200。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-27 房外無法寫取訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止持房碼的房外訪客取得房內聊天能力。
- **前置條件**：Fixture「API 一則訊息」。小美只有房碼和自己的 Bearer。
- **輸入**：小美送請求，{"operationId":"00000000-0000-4000-8000-000000000127", "messageText":"房外寫入"}。
- **觀測通道**：訪客 HTTP 回應；小明立即 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含原房訊息。
- **必須不變**：小明查到的訊息恰好維持原有的一筆。
- **預期 Red**：訪客回 200。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-28 聊天重送只保存一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同步重送產生重複聊天訊息。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小華以原 Bearer 重疊送兩次 {"operationId":"00000000-0000-4000-8000-000000000128", "messageText":"同一則"}。
- **觀測通道**：兩份 HTTP 回應；小明首先 GET，再唯讀 savedGame。
- **預期輸出**：兩份原收據相同、序號 1；小明讀到恰好一筆「同一則」。
- **必須不變**：原第 1 手的手數及欄位、先手與 in_progress 保持。
- **預期 Red**：讀到 2 筆「同一則」。
- **需求依據**：FR-016

#### BE-29 到期玩家聊天遭拒且保留裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止過期席位仍能發送訊息。
- **前置條件**：Fixture「API 一則訊息」。小明最後在線 T0，小華只在 T0 + 26 秒同步。T0 + 30 秒關閉分頁輪詢。 僅隔離其他玩家請求。HTTP 排程仍可能先處理，保存結果只當作整合結果。
- **輸入**：到期小明用原 Bearer 送 {"operationId":"00000000-0000-4000-8000-000000000129", "messageText":"過期後送出"}。
- **觀測通道**：HTTP 回應，先讀 savedGame、members，再以小華做唯讀 GET。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 timeout、勝方小華；一則訊息仍存。
- **必須不變**：雙方原 lastSeenAt、已確認首手與原訊息清單維持。
- **預期 Red**：回 200 且聊天新增一則。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-30 在線玩家到期時聊天不覆蓋裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止有合法席位發訊息時遺漏已應保存的到期裁定。
- **前置條件**：Fixture「API 一則訊息」。小明最後在線 T0，小華僅於 T0 + 26 秒同步。T0 + 30 秒關閉分頁輪詢。 僅隔離其他玩家請求。HTTP 排程仍可能先處理，保存結果只當作整合結果。
- **輸入**：仍在線小華送 {"operationId":"00000000-0000-4000-8000-000000000130", "messageText":"先到此為止"}。
- **觀測通道**：HTTP 回應，先讀 savedGame、members，再以小華做唯讀 GET。
- **預期輸出**：首次唯讀保存 timeout、勝方小華；有會籍的小華可以聊天，GET 新增其序號 2。
- **必須不變**：雙方原 lastSeenAt、已確認棋步及原序號 1 保持。
- **預期 Red**：收到合法聊天後首讀仍是 in_progress。
- **需求依據**：FR-010、FR-012、FR-016

#### BE-31 重啟後讀回聊天序位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止服務重啟讓已確認訊息遺失或順序改變。
- **前置條件**：Fixture「API 一則訊息」。小華用操作 131 送「收到」。同資料庫重啟，維持 T0。
- **輸入**：重啟後小華以原 Bearer GET，同一時間不執行同步。
- **觀測通道**：HTTP 回應及原確認訊息回應。
- **預期輸出**：200，兩則依序號 1 小明、2 小華，內容等於重啟前。
- **必須不變**：原序位、發訊者與內容逐欄相等。
- **預期 Red**：重啟後 GET 只有一筆。
- **需求依據**：FR-015、SC-004、US3-1

#### FE-07 雙方聊天、訪客隔離與原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B3、B4／三個獨立頁面
- **意圖**：防止同房聊天在原分頁重整後無法一致讀回。
- **前置條件**：Fixture「瀏覽器空盤」；小明在第 1 欄已落第一手；小美另外開新首頁。
- **輸入**：
 1. 小明在聊天輸入「<b>將軍</b>」並送出。
 2. 小華看到第一則後輸入「收到」並送出。
 3. 小美以原訪客身分讀聊天；同時小華在未滿 30 秒重整原頁。
- **觀測通道**：三個獨立頁面可見訊息、發訊者及盤面回合，並觀察訪客 GET 的拒絕回應。
- **預期輸出**：
 1. 兩頁首筆均由小明發出，原字串是可見純文字，沒有新粗體元素。
 2. 兩頁依序顯示小明「<b>將軍</b>」、小華「收到」。
 3. 小美 HTTP 403 且頁面看到該房 0 則；小華重整後與小明的序位、發訊者、文字一致，原席與手數一致。
- **必須不變**：已確認第一手、輪到小華及背景棋局不因聊天而改變。
- **預期 Red**：小華重整後只看見自己的訊息；若純文字被當成 HTML，畫面將出現粗體節點而失去原字串。
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機確認落子後 2 秒內對手看到棋步及新回合 | NFR 驗證 | NV-01 | 真雙頁逐手量測門檻，無人為延遲。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-13 |
| FR-003 | US1 | DB-02、BE-04、FE-01 |
| FR-004 | US1 | BE-05、FE-01、FE-02 |
| FR-005 | US1 | BE-05、BE-07、BE-08、BE-09、BE-10、BE-11、FE-01 |
| FR-006 | US1 | BE-14、FE-01 |
| FR-007 | US1 | BE-12、BE-13 |
| FR-008 | US2 | DB-08、DB-09、BE-15、BE-21、FE-06 |
| FR-009 | US2 | DB-03、DB-06、DB-07、BE-16、FE-05 |
| FR-010 | US1、US2、US3 | BE-05、BE-15、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、FE-05、BE-22、BE-29、BE-30 |
| FR-011 | US2、US3 | BE-20、FE-05、FE-07 |
| FR-012 | US3 | BE-22、BE-30、FE-07 |
| FR-013 | US3 | BE-23、BE-24、BE-25、BE-26、BE-27、BE-29、FE-07 |
| FR-014 | US3 | BE-22、FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-05、DB-04、DB-05、DB-10、BE-20、BE-22、BE-31、FE-07 |
| FR-016 | US1、US2、US3 | BE-02、BE-03、BE-04、BE-06、DB-06、DB-07、DB-08、DB-09、BE-15、BE-17、BE-18、BE-21、BE-28、BE-29、BE-30 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | BE-06 |
| SC-004 | US2、US3 | BE-20、FE-05、BE-31、FE-07 |
| SC-005 | US3 | BE-26、BE-27、FE-07 |

- FR-002、FR-007、FR-016、SC-003 的房碼錯誤、清席或重送及競爭細節由後端直接取證，便於首讀提交狀態與比較兩份回應。畫面案例驗證同房及正常操作。
- FR-017、FR-018、SC-001、NFR-001、SC-002 由真瀏覽器保護，後端無法觀測使用者模式、樣式或畫面同步延遲。NFR-001 與 SC-002 同用 NV-01。

## 風險與未涵蓋

- research.md §3–4 的參考紀錄沒有完整應用，精密注入時鐘、HTTP 排程啟用及交易接線尚待驗證。測試執行結果不能由規劃推定。
- BE-16～BE-19、BE-21 和 FE-05 保留整合，但不能單靠它們證明先暫停／先裁定的是該請求。DB-03～DB-09、DB-11 只證明所列公開 Store seam 的決策與提交。實際排程接線、HTTP 中介與資料層之間的目標交易歸因未驗證。
- B4 的公開入口僅有 HTTP；沒有證據可獨立叫出等價聊天命令，也未查證 HTTP context 可禁止排程。BE-29、BE-30 首讀只證明當下已保存的結果，排程可能先寫。要證明聊天自己的交易確實先裁定，需要排程控制或寫入來源證據。保留聊天與逾時整合。
- `OnlineRoomStore.members` 只回有效席位；離房成功後無從以該讀取路徑證明已釋席成員時間確切未變。可觀察結果為對手紀錄、原棋步及唯一終局。
- 參考沒有既有人機的選棋細節。FE-03 核對既有公開模式、合法落子及回合，尚無法驗證原策略的完整等價。
- B2 合約列出 RECONNECT_EXPIRED 與 GAME_FINISHED，未指定兩者重疊時的優先序。BE-17 接受這兩種合約回覆，同時要求逾時終局與零新增棋步。BE-18 為仍在線且當前的玩家，終局拒絕不以過期身分為理由。DB-05 只驗實際需要的裁定、未續期的小明與保留原盤，未指定小華同步跨終局時最後在線欄位的更新時機。
- DB-10 將兩次評估與觀測分隔，已涵蓋先後到期；排程未經驗證。BE-02、BE-06、BE-28 的共享提交會重疊，使用回應與提交狀態檢查限制，未證明固定的資料庫內部交錯。
- 真 MySQL、HTTP、頁面及 NFR 測試均為待實作。測試計劃格式查核不能驗證這些行為。
