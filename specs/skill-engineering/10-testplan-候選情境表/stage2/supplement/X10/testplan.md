# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md` §1–4、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md` §§2–5。公開資料存取簽章與可控時鐘以 `reference/connect-four` 摘錄核對。
- **不納入**：
  - 對戰技能、公開配對、會員與排行榜屬首版排除，無對應交付。
  - 線上再戰、單方重開、跨裝置接管及歷史對局清單屬首版排除。以原頁原身分恢復與終局保留驗證首版範圍。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立准入、準備、行棋及同步公開入口 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 需要已落一手的獨立棋局、同房同步與離開 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 需兩席、已確認盤面，以及原頁恢復供重整後讀取訊息 |

- 每案從隔離資料庫與具名 Fixture 重建。US3 重用 US2 已驗證的原頁恢復，驗證棋局與訊息一致性。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | [UI §3–5](ui/plan.md#3-畫面與流程) O1、O3、O5 | US1、US2、US3 | 前端測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | [UI §2–5](ui/plan.md#2-視覺風格) O2、回合與終局 | US1、US2、US3 | 前端測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | [UI §3–5](ui/plan.md#3-畫面與流程) O3、等待重連與結果 | US2、US3 | 前端測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | [UI §3–5](ui/plan.md#3-畫面與流程) O4、聊天錯誤 | US3 | 前端測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | [OpenAPI](contracts/openapi.yaml) createRoom、joinRoom、markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | [OpenAPI](contracts/openapi.yaml) playMove、GameSnapshot | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | [OpenAPI](contracts/openapi.yaml) syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | [OpenAPI](contracts/openapi.yaml) sendMessage、listMessages、Message | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | [DBML](data/data-model.dbml) d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | [DBML](data/data-model.dbml) d2_game | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | [DBML](data/data-model.dbml) d3_presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | [DBML](data/data-model.dbml) d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 公開 Store 整合、Spring Boot Test 真 HTTP 與 Testcontainers MySQL，JaCoCo 隨建置 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端測試 | F1、F2、F3、F4 | Playwright Chromium 操作前端；一般案例接真後端，FE-02 控制同步回應到達順序 | `npm --prefix connect-four/frontend run test:e2e` |

- D1～D3 直接測已記載的 Store 公開方法。D4 透過重啟後的房內讀寫驗證真 MySQL 的持久化，參考宣告未提供訊息 Store 公開方法。
- `research.md` §4 為測試命令依據。前端狀態也有 Node test runner 可用，計畫以畫面公開路徑斷言舊回應與實際回合。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ---- | ---- |
| `OnlineRoomStore.createRoom`、`addMember`、`members` | D1 | 席位保存或併發空席唯一性錯誤 | HTTP 憑證核對與畫面 |
| `OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame` | D2 | 手數唯一性、棋步順序、持久結果 | HTTP 行棋拒絕碼與同步延遲 |
| `OnlineRoomStore.sync`、`assessRooms`、`members`、`savedGame` | D3、D2 | 在線時間更新、無同步裁定、失敗回滾與逾期不續期 | 定時工作實際接線與頁面提示 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | 准入、操作重播、準備及開局錯誤 | 入口提示與欄位可用狀態 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | 落點、重複提交與裁定錯誤 | 另一頁何時更新 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | 同步、離開、暫離、到期、重啟及權限錯誤 | 瀏覽器重整是否保留憑證 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 房內權限、訊息原文、順序、重送及重啟保存錯誤 | DOM 將訊息解讀為標記 |

### 前端測試

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ---- | ---- |
| 模式選單、入房、準備、同機棋盤、人機棋盤 | F1 | 入口、同房、席位、房碼錯誤提示與既有模式行棋失靈 | MySQL 鎖的交易順序 |
| 棋盤、回合、同步與終局 | F2 | 晚到快照回退、棋色字體、回合鎖、對手可見延遲 | 伺服器過期請求拒絕與資料表約束 |
| 離開、等待重連、原頁重整 | F3 | 認輸提示、暫停鎖盤、原分頁恢復與裁定顯示錯誤 | 未在線時最後在線欄位是否被錯改 |
| 房內聊天 | F4 | 原文呈現、錯誤提示、跨頁及重整後排序錯誤 | 房外憑證直接打 API 時的拒絕 |

## 測試資料與環境

### 環境

- **資料庫**：Testcontainers MySQL 8.4 InnoDB、utf8mb4，啟動套用 Flyway，使用 `connect_four_test`。每案新建測試資料庫或完整重建該案隔離 schema，房間、席位、在線、棋局、落子、訊息及收據起始皆空；跨重啟案例內保留同一資料庫。並發案例讓指定呼叫共同開始，各用獨立連線，兩方完成後才讀最終狀態。
- **訪客**：小明、小華、小美各用獨立的測試用有效分頁憑證。HTTP 每次送對應 Bearer，房碼使用建房回應 `room.code`，房間與棋局識別用回應的 `room.id`、`room.game.id`，原成員由 `room.youMemberId` 或已核對的成員項取得。
- **時間**：T = 2026-12-13T00:00:00Z。除指定推進的案例，後端業務時鐘固定 T。精準邊界案例以指定的同步或定時評估推進，背景評估在本案的觀測點間靜止；瀏覽器斷線案例保持在線方前景同步。未安排的同步不能刷新離線頁的最後在線時間。
- **先手**：可控的先手來源指定紅席或黃席；所有未指定的 API／瀏覽器案例使用紅席組，小明建房、小華加入，故小明為首位落子者。黃席組指定小華。資料層直接建局時先手參數明列 A。
- **資料存取值**：R、A、B、C、G 是測試提供的 UUID，依序取 U(801) 到 U(805)。HA、HB、HC 分別是 32 位元組全為 01、02、03 的測試資料，僅供 Store 公開方法的 tokenHash 參數；無需推導任何憑證。
- **操作值**：U(n) 是測試輸入 UUID，固定前段 `00000000-0000-4000-8000-`，後段為補至 12 位的十進位 n。例如 U(101) 為 `00000000-0000-4000-8000-000000000101`。案例指明重送時，憑證、路徑及所有欄位相同。建／加房參數「暱稱、房碼、U」分別映射 `nickname`、`code`、`operationId`，準備與離開送 `operationId`，落子送 `operationId`、`gameId`、`turnNumber`、`columnNumber`，送訊息送 `operationId` 與 `messageText`。同步無請求內容。
- **重啟**：停止服務及原連線，保留 MySQL、原憑證及可控業務時鐘，重新啟動服務或資料存取實例。重啟前後比較觀測的業務狀態，避開自動重置資料。
- **資料庫故障**：D-07 僅第一次評估的裁定寫入在提交前回傳資料來源錯誤，讀取與下一次寫入可用。
- **瀏覽器**：Playwright Chromium，每案用獨立情境開小明、小華與需要時的第三頁；測試後端 8194、前端 5194，與開發埠 8193、5193 隔離。實際走模式選單及公開表單。
- **回應順序**：FE-02 先在測試連線留住同房 revision 8 的一手快照，再送達 revision 9 的兩手快照，最後釋放 8。只控制前端接收先後；使用合約形狀與兩個一致的棋局快照。
- **瀏覽器斷線**：只隔離小明頁對服務的流量；恢復同一分頁及原憑證。T+10 s 回來後，以實際最後成功同步為第二次斷線計時基準。
- **延遲量測**：兩個同時可見的前景頁連真後端與真 MySQL，無額外網路延遲、回應扣留或背景頁節流；以同一單調時基取得發送方 200 完成與接收方畫面可見事件，不以按鈕點擊、API 快照抵達或測試結束時間代替。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層單席房 | R 及紅席 A 小明 | 依 D-01 的公開 createRoom 呼叫，保存 R/TEST01/A/小明/HA/T | US1 D-01 之後 |
| 資料層雙席房 | 紅席 A 小明、黃席 B 小華 | 從資料層單席房，以 addMember(R, B, "小華", YELLOW, HB, T) 補黃席 | US1 D-02 之後 |
| 資料層兩手棋 | 棋局 G，A 先手，前兩手同在第 4 欄 | 資料層雙席房，createGame(R, G, A, T)，再 addMove(G, 1, 4)、addMove(G, 2, 4) | US1 D-03 之後 |
| 資料層逾期前房 | A 最後在線 T，B 最後在線 T+29 s | 資料層兩手棋，時鐘推至 T+29 s，B 經 sync(R, HB, Clock) 更新最後在線 | US2 D-05 之後 |
| API 單席房 | 小明為房主，另有小華及小美的分頁憑證 | T 時小明 POST /api/online/rooms，暱稱小明、U(1)，捕捉回傳的房碼、房間與成員識別 | US1 BE-01 之後 |
| API 雙席房 | 小明與小華同房，未準備 | API 單席房，小華 POST /api/online/rooms/join，輸入原房碼、暱稱小華、U(2) | US1 BE-02 之後 |
| API 單方準備房 | 只有小明已準備 | API 雙席房，小明 POST /api/online/rooms/{roomId}/ready，U(4) | US1 BE-08 之後 |
| API 已釋位房 | 小明仍在等候，小華原黃席釋出 | API 單方準備房，小華 POST /api/online/rooms/{roomId}/leave，U(7) | US1 BE-11 之後 |
| API 空盤 | 兩席已開局，小明先手，0 手 | API 單方準備房，小華 POST /api/online/rooms/{roomId}/ready，U(5)，保存棋局識別 | US1 BE-10 之後 |
| API 一手棋 | 小明落第 1 手第 4 欄，小華待落第 2 手 | API 空盤，小明 POST /api/online/rooms/{roomId}/moves，第 1 手、第 4 欄、U(101) | US1 BE-14 之後 |
| API 第三欄滿盤柱 | 第 3 欄紅黃交替 6 顆，輪到小明 | API 空盤，透過 POST /api/online/rooms/{roomId}/moves 交替送第 1～6 手，全部第 3 欄，U(101)～U(106) | US1 BE-14 之後 |
| API 終局前棋譜 | 下表六組合法棋譜的最後一手之前 | API 空盤，以凍結時鐘逐手 POST /api/online/rooms/{roomId}/moves，前 n−1 手取下表欄序、奇手小明偶手小華，第 i 手 U(100+i)；最後一欄保留給案例 | US1 BE-14 之後 |
| API 直連四終局 | 7 手，小明直勝 | API 終局前棋譜「直」再由小明送第 7 手、第 1 欄、U(107) 至 POST /api/online/rooms/{roomId}/moves | US1 BE-20 之後 |
| 瀏覽器雙席房 | 兩情境各有一頁，小明、小華同房未準備 | 依 FE-01 前兩步，以「線上雙人」建房及原房碼加入，各使用自己的暱稱 | US1 FE-01 之後 |
| 瀏覽器空盤 | 小明先手、兩頁空盤 | 瀏覽器雙席房，各按一次「準備」 | US1 FE-01 之後 |
| 瀏覽器一手棋 | 小明第 1 手在第 4 欄底格，小華當前回合 | 瀏覽器空盤，小明點第 4 欄，兩頁等到畫面顯示 1 手 | US1 FE-01 之後 |
| API 等重連房 | 小明最後在線 T、小華為 T+5 s，暫停 | API 一手棋，T+5 s 小華 POST /api/online/rooms/{roomId}/sync；小明不更新 | US2 BE-29 之後 |
| API 錯開在線房 | 小明最後在線 T、小華最後在線 T+4 s | API 一手棋，T+4 s 小華 POST /api/online/rooms/{roomId}/sync，之後兩席靜止 | US2 BE-29 之後 |
| API 先到期仍等待 | 小明已到期，小華最後在線 T+4 s，尚在期限 | API 錯開在線房，T+30 s 讓小明 POST /api/online/rooms/{roomId}/sync。小華仍離線 | US2 BE-34 之後 |
| API 一則訊息房 | 小明「換你了」序號 1，有一手棋 | API 一手棋，小明 POST /api/online/rooms/{roomId}/messages，文字「換你了」、U(201) | US3 BE-39 之後 |
| 瀏覽器兩則訊息房 | 小明「換你了」、小華「收到」兩則依序可見 | 瀏覽器一手棋，依 FE-11 前兩步從各自聊天區輸入並送出 | US3 FE-11 之後 |

**棋譜**。第 1 欄在左，列從底往上。每個欄號代表下一手。以下序列均以合法重力及交替驗算，最後一手前無連四。

| 棋譜 | 欄序 | 最後一手 | 結果 |
| ---- | ---- | -------- | ---- |
| 直 | 1、2、1、2、1、2、1 | 第 7 手，第 1 欄底起第 4 列 | 小明連四 |
| 橫 | 1、7、2、7、3、6、4 | 第 7 手，第 4 欄底起第 1 列 | 小明連四 |
| 右上 | 6、6、4、3、5、6、5、6、6、5、1、4 | 第 12 手，第 4 欄底起第 2 列 | 小華連四 |
| 右下 | 3、3、6、2、3、1、2、4、4、2、5、6、2 | 第 13 手，第 2 欄底起第 4 列 | 小明連四 |
| 和局 | 2、1、1、5、5、3、3、1、7、3、6、2、7、1、2、5、3、6、6、1、2、6、1、5、2、7、3、4、4、2、5、5、3、4、4、4、4、7、6、6、7、7 | 第 42 手，第 7 欄底起第 6 列 | 滿 42 格無連四 |
| 滿盤連四 | 5、1、3、6、1、3、7、5、4、4、4、3、5、2、6、1、7、4、5、5、5、6、1、3、4、4、3、3、6、6、6、1、2、1、7、2、2、7、7、2、7、2 | 第 42 手，第 2 欄底起第 6 列 | 小華連四 |

- 直為第一欄底起四顆，橫為底列第 1 至 4 欄。兩個斜向按左至右的列高度升、降區分。滿盤連四的第 42 手須先判連四。
- 錯開在線房的到期時刻為小明 T+30 s、小華 T+34 s。T+32 s 小華尚有 2 秒；T+34 s 已到期。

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

- **等於、=、維持、不變、相同、完全相等**：以來源欄位的型別和語意比較；物件遞迴比較全部列明欄位，陣列逐項保序；成員集合按 id 對應，棋盤按格比較。比較兩個請求者的房間快照只比案例列出的共用欄位。
- **恰好、唯一、兩席、兩筆、前後順序**：同時核對筆數與所列值；有指定順序時逐項比對。只列席位集合時不限定回傳排序。
- **有值、非空、沒有、空盤、停用**：識別非 null 且有值、訊息或欄位沒有洩露、棋盤每格為 null，或控制在輸入後不可操作。空清單須為零項。畫面引號內文字按顯示內容比較，訊息文字要逐碼位相等。
- **成對落在集合**：實際結果與手數必須同時等於同一組合法配對。色碼以等價 RGB 比對，字體以有序家族清單比對，≤ 是含等號的毫秒上限。

### US1 與朋友從建房玩到終局

#### D-01 建房保存有效席位

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止建房後無法讀回房主席位
- **前置條件**：環境段「資料庫」「資料存取值」
- **輸入**：呼叫 createRoom(R, "TEST01", A, "小明", HA, T)，再以新的資料存取實例讀取 members(R)。
- **觀測通道**：members(R) 回傳
- **預期輸出**：恰好一席，識別 A、暱稱小明、紅席、未準備、最後在線 T。
- **必須不變**：無，房間新建。
- **預期 Red**：成員清單為空。
- **需求依據**：FR-001、FR-015

#### D-02 競爭同一空席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.addMember、members
- **意圖**：防止同一黃席被同時分給兩位玩家
- **前置條件**：Fixture「資料層單席房」
- **輸入**：兩次呼叫在獨立連線同時開始，addMember(R, B, "小華", YELLOW, HB, T) 和 addMember(R, C, "小美", YELLOW, HC, T)。
- **觀測通道**：兩次回傳；members(R)
- **預期輸出**：恰好一次回 true，成員恰好兩席，黃席識別等於成功呼叫的成員參數。
- **必須不變**：紅席維持小明及識別 A。
- **預期 Red**：兩次均回 true。
- **需求依據**：FR-002、FR-016

#### D-03 棋局與棋步可重讀

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、addMove、moves、savedGame
- **意圖**：防止新資料存取實例讀不到已提交的棋步
- **前置條件**：Fixture「資料層雙席房」
- **輸入**：createGame(R, G, A, T) 後 addMove(G, 1, 4)、addMove(G, 2, 4)，再換連線與資料存取實例讀取。
- **觀測通道**：moves(G)、savedGame(R) 回傳
- **預期輸出**：棋步依序等於 (G,1,4)、(G,2,4)，讀回棋局識別 G、先手 A，棋局回傳的棋步等於 moves(G)。
- **必須不變**：無，棋局新建。
- **預期 Red**：重新讀取時棋步清單為空。
- **需求依據**：FR-015

#### D-04 手數唯一

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.addMove、moves
- **意圖**：防止相同手數被寫入兩次
- **前置條件**：Fixture「資料層兩手棋」
- **輸入**：addMove(G, 2, 5)。
- **觀測通道**：addMove 回傳；moves(G)
- **預期輸出**：回 false，仍恰好兩筆。
- **必須不變**：原手數與欄仍依序等於 (1,4)、(2,4)。
- **預期 Red**：回 true，第二手被改成第 5 欄。
- **需求依據**：FR-016

#### BE-01 以暱稱建房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房回應缺少可用的邀請房碼
- **前置條件**：環境段「資料庫」「訪客」
- **輸入**：小明建房，暱稱小明，操作編號 U(1)。
- **觀測通道**：建房回應
- **預期輸出**：201，room.code 為系統生成的非空房碼，room.status 等於 waiting，唯一成員暱稱小明且其 id 等於 room.youMemberId。
- **必須不變**：無，首次建房。
- **預期 Red**：201 但 room.code 為空。
- **需求依據**：FR-001

#### BE-02 依房碼加入原房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加入時另建房間
- **前置條件**：Fixture「API 單席房」
- **輸入**：小華用原房碼與暱稱小華加入，U(2)。
- **觀測通道**：加入回應
- **預期輸出**：201，room.id 和 room.code 等於原房，兩席分別是小明、小華，席色相異，小華 id 等於 room.youMemberId。
- **必須不變**：小明的 id 與席色不變。
- **預期 Red**：201 回不同 room.id。
- **需求依據**：FR-001、US1-1

#### BE-03 兩席同步同一房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止兩個受權頁面初始快照分歧
- **前置條件**：Fixture「API 雙席房」
- **輸入**：小明、小華各同步同房一次。
- **觀測通道**：同步回應
- **預期輸出**：兩個 200 的 id、code、members 完全相等，各自的 youMemberId 分別等於其建房、入房時的成員 id。
- **必須不變**：兩席識別、席色、暱稱與加入後一致。
- **預期 Red**：兩方看到不同成員集合。
- **需求依據**：FR-001

#### BE-04 房滿拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止第三人取得房滿房間的席位
- **前置條件**：Fixture「API 雙席房」
- **輸入**：小美以原房碼、暱稱小美加入，U(3)。
- **觀測通道**：加入回應；小明同步回應
- **預期輸出**：409，code 等於 ROOM_FULL。
- **必須不變**：仍是小明和小華的原席位。
- **預期 Red**：201，加入回傳小美的席位。
- **需求依據**：FR-002、US1-2

#### BE-05 未知房碼拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止未知房碼被當成有效房間
- **前置條件**：環境段「資料庫」「訪客」
- **輸入**：小美以房碼 UNKNOWN、暱稱小美加入，U(3)。
- **觀測通道**：加入回應
- **預期輸出**：404，code 等於 ROOM_NOT_FOUND。
- **必須不變**：無，資料庫內沒有房間。
- **預期 Red**：201 並給小美席位。
- **需求依據**：FR-002、US1-2

#### BE-06 同一加入同步重送

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止並發重送加入改變原操作結果
- **前置條件**：Fixture「API 單席房」
- **輸入**：小華在兩個 HTTP 請求同時開始時提交同一房碼、暱稱小華及 U(2)。
- **觀測通道**：兩個回應；小明同步回應
- **預期輸出**：兩個 201 的 receipt 完全相等，room.id 等於原房，確認小華恰好一席且其識別等於 receipt.memberId。
- **必須不變**：小明的原席位不變。
- **預期 Red**：第二個回 ROOM_FULL 或兩個成功回不同席位識別。
- **需求依據**：FR-016

#### BE-07 同識別異輸入拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重用操作識別以不同輸入覆寫原加入
- **前置條件**：Fixture「API 雙席房」
- **輸入**：小華仍以原憑證及房碼，用 U(2) 送暱稱小芳。
- **觀測通道**：加入回應；小明同步回應
- **預期輸出**：409，code 等於 OPERATION_CONFLICT。
- **必須不變**：小華仍持有原席，暱稱小華。
- **預期 Red**：201 仍為 U(2) 回成功。
- **需求依據**：FR-016

#### BE-08 一方準備仍等候

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止單方準備提前開局
- **前置條件**：Fixture「API 雙席房」
- **輸入**：小明準備 U(4)。
- **觀測通道**：準備回應
- **預期輸出**：200，room.status=waiting、game=null，小明 ready=true。
- **必須不變**：小華 ready=false，兩人原席不變。
- **預期 Red**：room.status=playing 且 game 有值。
- **需求依據**：FR-003

#### BE-09 雙方準備後選先手

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止開局一律選同一個席位
- **前置條件**：Fixture「API 單方準備房」；環境段「先手」黃席組
- **輸入**：小華準備 U(5)，小明隨即同步。
- **觀測通道**：小華準備與小明同步回應
- **預期輸出**：兩方 status=playing、同一 game.id，棋盤六列七欄全 null，moveCount=0、turnNumber=1，firstMemberId 和 currentMemberId 等於小華原 id。
- **必須不變**：兩席識別不變。
- **預期 Red**：選了小明為先手。
- **需求依據**：FR-003、US1-3

#### BE-10 雙方準備重送只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止併發準備與重送產生第二個棋局
- **前置條件**：Fixture「API 雙席房」；環境段「先手」紅席組
- **輸入**：並發提交小明 U(4)、小華 U(5) 及小華同 U(5) 的副本；再以小華 U(6) 準備，兩席同步。
- **觀測通道**：四次準備回應；兩席同步回應
- **預期輸出**：兩次 U(5) 均為 200 且 receipt 相等；U(6) 後不論有無當前快照，兩席同步皆為同一場初次啟動的 game.id 與小明先手，moveCount=0。初次啟動由原始準備回應中非空的 game.id 捕捉。
- **必須不變**：成員與紅黃席位不變。
- **預期 Red**：兩次準備成功回傳相異的非空 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-11 等候離開清準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止等候玩家離開後殘留準備
- **前置條件**：Fixture「API 單方準備房」
- **輸入**：未準備的小華離開 U(7)，小明同步。
- **觀測通道**：離開回應；小明同步回應
- **預期輸出**：離開 200 且 room=null；同步顯示原房仍 waiting，恰好小明一席，ready=false。
- **必須不變**：小明識別、席色與房碼不變。
- **預期 Red**：小明仍 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-12 等候房可補位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止已離開的等候席位無法補位
- **前置條件**：Fixture「API 已釋位房」
- **輸入**：小美以房碼、暱稱小美加入 U(8)。
- **觀測通道**：加入回應
- **預期輸出**：201，小美取得原空席，members 恰好小明與小美，小美的 id 與離開的小華不同。
- **必須不變**：小明的 id 與未準備狀態不變。
- **預期 Red**：409 ROOM_FULL，無法補位。
- **需求依據**：FR-007、US1-7

#### BE-13 最後離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止已關閉的房碼仍可加入
- **前置條件**：Fixture「API 單席房」
- **輸入**：小明離開 U(9)，小美用該房碼、暱稱小美加入 U(3)。
- **觀測通道**：離開與加入回應
- **預期輸出**：離開 200，加入 404 且 code=ROOM_NOT_FOUND。
- **必須不變**：無，房間因最後一席離開而關閉。
- **預期 Red**：小美獲 201 加入原房。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-14 合法落子按重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已確認落子未更新共同棋局
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明送第 1 手第 4 欄 U(101)；小華送第 2 手第 4 欄 U(102)，雙方同步。
- **觀測通道**：落子回應；雙方同步回應
- **預期輸出**：兩個落子均 200，receipt.move 的列依序為 1、2；兩席 game 相等，第 4 欄底起兩格為小明、小華席色，其餘 40 格為 null，moveCount=2、turnNumber=3、currentMemberId 等於小明 id。
- **必須不變**：game.id、firstMemberId、result=in_progress 不變。
- **預期 Red**：第 2 手覆寫第 1 手底格。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-15 並發重送只落一手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同一手的並發重送再次生效
- **前置條件**：Fixture「API 空盤」
- **輸入**：同時以小明憑證發兩份相同 U(101)、game.id、第 1 手、第 4 欄。
- **觀測通道**：兩個落子回應；小華同步回應
- **預期輸出**：兩個 200 的 receipt 相等，棋盤恰好一顆，moveCount=1、turnNumber=2 且 currentMemberId 等於小華 id。
- **必須不變**：game.id、先手及進行中結果不變。
- **預期 Red**：兩次生效，moveCount=2。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-16 後手不能搶先

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止非當前席位落子
- **前置條件**：Fixture「API 空盤」
- **輸入**：小華送第 1 手、第 4 欄 U(101)。
- **觀測通道**：落子回應；小明同步回應
- **預期輸出**：409，code=WRONG_TURN。
- **必須不變**：棋盤、moveCount、currentMemberId、result 及 winnerMemberId 等於輸入前快照。
- **預期 Red**：回 200，moveCount=1。
- **需求依據**：FR-005、US1-5

#### BE-17 舊手數拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已過時的手數再落一次
- **前置條件**：Fixture「API 一手棋」
- **輸入**：小華送第 1 手、第 4 欄 U(102)。
- **觀測通道**：落子回應；小明同步回應
- **預期輸出**：409，code=STALE_TURN。
- **必須不變**：棋盤、moveCount、currentMemberId、result 及 winnerMemberId 等於輸入前快照。
- **預期 Red**：回 200，moveCount=2。
- **需求依據**：FR-005、US1-5

#### BE-18 滿欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止第七顆棋進入滿欄
- **前置條件**：Fixture「API 第三欄滿盤柱」
- **輸入**：小明送第 7 手、第 3 欄 U(107)。
- **觀測通道**：落子回應；小明同步回應
- **預期輸出**：409，code=COLUMN_FULL。
- **必須不變**：棋盤、moveCount、currentMemberId、result 及 winnerMemberId 等於輸入前快照。
- **預期 Red**：回 200，moveCount=7。
- **需求依據**：FR-005、US1-5

#### BE-19 越界拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止超出七欄的要求被接受
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明送第 1 手、第 8 欄 U(101)。
- **觀測通道**：落子回應；小明同步回應
- **預期輸出**：400，code=INVALID_COLUMN。
- **必須不變**：棋盤、moveCount、currentMemberId、result 及 winnerMemberId 等於輸入前快照。
- **預期 Red**：回 200，手數增為 1。
- **需求依據**：FR-005、US1-5

#### BE-20 直裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止最後一手的直未判勝
- **前置條件**：Fixture「API 終局前棋譜」的直資料列
- **輸入**：小明送第 7 手、第 1 欄、U(107)。
- **觀測通道**：落子回應；兩席同步回應
- **預期輸出**：200，兩席 game 相等，status=finished，game.moveCount=7、currentMemberId=null、turnNumber=null，lastMove 等於第 7 手第 1 欄底起第 4 列及小明席色，result=connect_four、winnerMemberId 等於小明原 id。
- **必須不變**：最後落點以外的所有盤格與原快照相同。
- **預期 Red**：result=in_progress。
- **需求依據**：FR-006、US1-6

#### BE-21 橫裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止最後一手的橫未判勝
- **前置條件**：Fixture「API 終局前棋譜」的橫資料列
- **輸入**：小明送第 7 手、第 4 欄、U(107)。
- **觀測通道**：落子回應；兩席同步回應
- **預期輸出**：200，兩席 game 相等，status=finished，game.moveCount=7、currentMemberId=null、turnNumber=null，lastMove 等於第 7 手第 4 欄底起第 1 列及小明席色，result=connect_four、winnerMemberId 等於小明原 id。
- **必須不變**：最後落點以外的所有盤格與原快照相同。
- **預期 Red**：result=in_progress。
- **需求依據**：FR-006、US1-6

#### BE-22 右上裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止最後一手的右上未判勝
- **前置條件**：Fixture「API 終局前棋譜」的右上資料列
- **輸入**：小華送第 12 手、第 4 欄、U(112)。
- **觀測通道**：落子回應；兩席同步回應
- **預期輸出**：200，兩席 game 相等，status=finished，game.moveCount=12、currentMemberId=null、turnNumber=null，lastMove 等於第 12 手第 4 欄底起第 2 列及小華席色，result=connect_four、winnerMemberId 等於小華原 id。
- **必須不變**：最後落點以外的所有盤格與原快照相同。
- **預期 Red**：result=in_progress。
- **需求依據**：FR-006、US1-6

#### BE-23 右下裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止最後一手的右下未判勝
- **前置條件**：Fixture「API 終局前棋譜」的右下資料列
- **輸入**：小明送第 13 手、第 2 欄、U(113)。
- **觀測通道**：落子回應；兩席同步回應
- **預期輸出**：200，兩席 game 相等，status=finished，game.moveCount=13、currentMemberId=null、turnNumber=null，lastMove 等於第 13 手第 2 欄底起第 4 列及小明席色，result=connect_four、winnerMemberId 等於小明原 id。
- **必須不變**：最後落點以外的所有盤格與原快照相同。
- **預期 Red**：result=in_progress。
- **需求依據**：FR-006、US1-6

#### BE-24 和局裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止無連四的滿盤未判和
- **前置條件**：Fixture「API 終局前棋譜」的和局資料列
- **輸入**：小華送第 42 手、第 7 欄、U(142)。
- **觀測通道**：落子回應；兩席同步回應
- **預期輸出**：200，兩席 game 相等，status=finished，game.moveCount=42、currentMemberId=null、turnNumber=null，lastMove 等於第 42 手第 7 欄底起第 6 列及小華席色，result=draw、winnerMemberId = null。
- **必須不變**：最後落點以外的所有盤格與原快照相同。
- **預期 Red**：result=in_progress。
- **需求依據**：FR-006、US1-6

#### BE-25 滿盤連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止最後一手的滿盤連四未判勝
- **前置條件**：Fixture「API 終局前棋譜」的滿盤連四資料列
- **輸入**：小華送第 42 手、第 2 欄、U(142)。
- **觀測通道**：落子回應；兩席同步回應
- **預期輸出**：200，兩席 game 相等，status=finished，game.moveCount=42、currentMemberId=null、turnNumber=null，lastMove 等於第 42 手第 2 欄底起第 6 列及小華席色，result=connect_four、winnerMemberId 等於小華原 id。
- **必須不變**：最後落點以外的所有盤格與原快照相同。
- **預期 Red**：result=draw。
- **需求依據**：FR-006、US1-6

#### BE-26 終局拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止終局後盤面繼續改寫
- **前置條件**：Fixture「API 直連四終局」
- **輸入**：小華送第 8 手、第 2 欄 U(108)。
- **觀測通道**：落子回應；小明同步回應
- **預期輸出**：409，code=GAME_FINISHED。
- **必須不變**：棋盤、moveCount、currentMemberId、result 及 winnerMemberId 等於輸入前快照。
- **預期 Red**：回 200，moveCount=8。
- **需求依據**：FR-005、US1-5

#### FE-01 從建房玩到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、入房、準備、棋盤
- **意圖**：防止雙頁無法完成同一局七手直連四
- **前置條件**：環境段「瀏覽器」「先手」紅席組
- **輸入**：
  1. 小明與小華各開獨立頁，選「線上雙人」，小明填暱稱小明並按「建立房間」。
  2. 小華填暱稱小華及小明頁面上的房碼，按「加入房間」。
  3. 小明按「準備」，再由小華按「準備」。
  4. 小明、小華交替選第 1、2、1、2、1、2 欄；每一步等兩頁確認後才做下一步。
  5. 小明選第 1 欄落第 7 手。
- **觀測通道**：兩頁房碼、暱稱與席位、棋盤格、手數、回合文字、欄可用狀態、終局文字
- **預期輸出**：
  1. 小明看到非空房碼、自己的席位及「等待朋友加入」。
  2. 兩頁顯示相同房碼及小明與小華的相異席位。
  3. 兩頁六列七欄空盤、0 手；小明顯示「輪到你了」、空欄可用，小華顯示「等待對手落子」、各欄停用。
  4. 每手後兩頁的盤面、手數及行棋者一致；棋子落在該欄最底空格，只有輪到的一頁可落子；第 6 手後兩欄底起各三顆，輪到小明。
  5. 兩頁均顯示「小明獲勝」、7 手、第一欄底起四顆小明席色、第二欄三顆小華席色，所有欄均停用。
- **必須不變**：步驟 2 後房碼與兩人的原席位直到步驟 5 維持相同。
- **預期 Red**：第 7 手後一頁仍顯示「等待對手落子」且未出現勝方。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、US1-1、US1-3、US1-4、US1-6、SC-001

#### FE-02 較舊同步回應不能回退

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤
- **意圖**：防止版本 8 晚於版本 9 到達時回退畫面
- **前置條件**：Fixture「瀏覽器一手棋」；環境段「回應順序」
- **輸入**：先讓版本 9（小明第 1 手第 4 欄、小華第 2 手第 5 欄，新回合為小明）送達，再釋放版本 8（只有第 1 手，回合為小華）的同房同步回應。
- **觀測通道**：小明頁棋盤、手數、回合文字與欄可用狀態
- **預期輸出**：處理版本 8 之後，仍顯示 2 手、「輪到你了」，兩顆棋都在原底格，空欄可用。
- **必須不變**：房碼、席位、以及已顯示的版本 9 盤面、手數和回合不變。
- **預期 Red**：回到 1 手並顯示「等待對手落子」。
- **需求依據**：FR-004、US1-4

#### FE-03 房滿顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、入房
- **意圖**：防止第三頁對房滿缺乏可理解的回饋
- **前置條件**：Fixture「瀏覽器雙席房」
- **輸入**：第三頁選「線上雙人」，填暱稱小美、同房房碼，按「加入房間」。
- **觀測通道**：第三頁表單；原有兩頁的房碼與席位
- **預期輸出**：第三頁顯示「房間已滿」，仍停在入房表單。
- **必須不變**：原兩頁的房碼及兩個席位不變。
- **預期 Red**：第三頁沒有「房間已滿」。
- **需求依據**：FR-002、US1-2

#### FE-04 失效房碼顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、入房
- **意圖**：防止失效房碼缺乏可理解的回饋
- **前置條件**：環境段「瀏覽器」；小明在「線上雙人」以暱稱小明按「建立房間」，記下房碼後按「離開房間」
- **輸入**：小美在第三頁選「線上雙人」，填暱稱小美及記下的舊房碼，按「加入房間」。
- **觀測通道**：小美的入房表單
- **預期輸出**：顯示「找不到房間，或房碼已失效」，未顯示原房及席位。
- **必須不變**：小美仍在原來的入房表單。
- **預期 Red**：顯示舊房的等候畫面。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-05 同機雙人保留交替落子

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、同機棋盤
- **意圖**：防止線上入口使既有同機模式無法行棋
- **前置條件**：環境段「瀏覽器」的首頁
- **輸入**：選「同機雙人」，依序點第 1、2 欄。
- **觀測通道**：同機棋盤與回合顯示
- **預期輸出**：底列第 1、2 欄各出現一顆相異席色棋子，第二手後回到第一個行棋者。
- **必須不變**：其餘棋盤格仍空。
- **預期 Red**：第二手後仍只有一顆棋。
- **需求依據**：FR-017、US1-8

#### FE-06 人機模式保留電腦走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、人機棋盤
- **意圖**：防止線上入口使既有人機模式失去電腦回應
- **前置條件**：環境段「瀏覽器」的首頁
- **輸入**：選「人機對戰」，在玩家回合點第 4 欄。
- **觀測通道**：人機席位、棋盤與欄位
- **預期輸出**：玩家棋落入第 4 欄最低空格，電腦行棋時欄位停用，完成後恰好增加一顆電腦棋並將回合交還玩家。
- **必須不變**：兩個原有席位保留。
- **預期 Red**：只剩玩家棋且回合一直停在電腦。
- **需求依據**：FR-017、US1-8

#### FE-07 線上桌遊配色及字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／棋盤
- **意圖**：防止線上棋盤失去約定的視覺辨識
- **前置條件**：Fixture「瀏覽器一手棋」
- **輸入**：小華落第 2 手第 5 欄，等待兩頁確認。
- **觀測通道**：兩頁可見棋盤、棋色、背景與瀏覽器計算字體
- **預期輸出**：背景色等價於 #0B1630，棋子色等價於 #F76472 與 #FFD15C，字體族順序為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif。
- **必須不變**：原來的小明棋子落點不變。
- **預期 Red**：兩種席位以相同棋色顯示。
- **需求依據**：FR-018、US1-8

#### FE-08 對手兩秒內看到確認落子

- **類型**：TDD Slice
- **介面／seam**：F2、B3／棋盤、前景同步
- **意圖**：防止確認後的對手畫面超過兩秒才更新
- **前置條件**：Fixture「瀏覽器空盤」；環境段「延遲量測」
- **輸入**：小明點第 4 欄；以小明落子 HTTP 200 確認的完成時刻為起點，讀取小華頁面第一次同時顯示第 4 欄底格、1 手、「輪到你了」的時刻。
- **觀測通道**：小明落子的回應完成事件與小華頁面狀態，採同一單調時基
- **預期輸出**：小華首次同時滿足三個畫面條件的時間距確認完成 ≤ 2,000 ms；已在起點可見記 0 ms。
- **必須不變**：房碼與兩席不變。
- **預期 Red**：確認後 2,000 ms 結束仍缺第 1 手畫面或新回合。
- **需求依據**：NFR-001、SC-002、US1-4

### US2 離線後在期限內續局

#### D-05 同步前後的在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members
- **意圖**：防止同步改寫對方最後在線時間
- **前置條件**：Fixture「資料層兩手棋」；環境段「時間」
- **輸入**：時鐘推至 T+4 s，小華用 sync(R, HB, Clock) 同步一次。
- **觀測通道**：sync 回傳；members(R)
- **預期輸出**：小華最後在線等於 T+4 s。
- **必須不變**：小明最後在線仍為 T，原兩席不變。
- **預期 Red**：小明與小華最後在線均變成 T+4 s。
- **需求依據**：FR-009、FR-015

#### D-06 定時評估無同步也裁定

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.assessRooms、members、savedGame
- **意圖**：防止沒人同步時漏掉定時逾期裁定
- **前置條件**：Fixture「資料層逾期前房」；環境段「時間」
- **輸入**：推至 T+30 s，直接 assessRooms(Clock)，期間兩席不送同步。
- **觀測通道**：savedGame(R)、members(R)
- **預期輸出**：讀到 timeout，勝方識別 B。
- **必須不變**：原棋局識別 G、兩筆棋步和小明 T、小華 T+29 s 的最後在線時間不變。
- **預期 Red**：savedGame(R) 仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### D-07 定時寫入失敗可重試

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.assessRooms、members、savedGame
- **意圖**：防止逾時裁定寫入失敗後留下部分提交
- **前置條件**：Fixture「資料層逾期前房」；環境段「資料庫故障」
- **輸入**：時鐘推至 T+30 s，第一次 assessRooms(Clock) 遇裁定寫入失敗；解除故障後同一時刻重試，再評估一次。
- **觀測通道**：第一次呼叫的失敗；每階段的 savedGame(R)、members(R)
- **預期輸出**：第一次失敗後裁定維持 in_progress；解除後結果為 timeout，勝方 B；再評估讀到相同結果與勝方。
- **必須不變**：三次評估中兩席最後在線與原棋步不變。
- **預期 Red**：第一次失敗後即讀到 timeout，或解除後仍讀不到裁定。
- **需求依據**：FR-010、FR-015、FR-016

#### D-08 逾期原身分同步不續期

- **類型**：TDD Slice
- **介面／seam**：D3、D2／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止逾期者的同步改寫最後在線
- **前置條件**：Fixture「資料層逾期前房」
- **輸入**：推至 T+30 s，先 assessRooms(Clock)，接著小明以 sync(R, HA, Clock) 讀取。
- **觀測通道**：同步回傳；members(R)；savedGame(R)
- **預期輸出**：小明仍可讀回原房的裁定，小明最後在線等於 T。
- **必須不變**：timeout、勝方 B、兩筆棋步及小華的最後在線時間不變。
- **預期 Red**：小明最後在線更新為 T+30 s。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-27 對局主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、B2／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止對局離開後仍可繼續落子
- **前置條件**：Fixture「API 一手棋」
- **輸入**：小明離開 U(7)，小華同步，再以 U(102) 送第 2 手第 5 欄。
- **觀測通道**：離開、同步、落子回應
- **預期輸出**：離開 200；同步 status=finished、result=resignation、winnerMemberId 等於小華 id，currentMemberId 與 turnNumber 為 null；落子 409 GAME_FINISHED。
- **必須不變**：棋盤、moveCount=1、game.id 不變。
- **預期 Red**：小華仍拿到下一回合，落子 200。
- **需求依據**：FR-008、US2-1

#### BE-28 重送離開保留首次收據

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已離開玩家重送時失去已確認結果
- **前置條件**：Fixture「API 一手棋」
- **輸入**：小明送離開 U(7)，小華同步；小明用原憑證重送完全相同的 U(7)，小華再同步。
- **觀測通道**：兩次離開與同步回應
- **預期輸出**：兩次離開均 200、room=null，receipt 完全相等。
- **必須不變**：後一次同步的棋局與首次確認的 resignation、勝方及手數完全相同。
- **預期 Red**：重送回 403 而原收據無法重播。
- **需求依據**：FR-016

#### BE-29 五秒暫停並拒絕在線方

- **類型**：TDD Slice
- **介面／seam**：B3、B2／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止剛達 5 秒暫離仍接受在線玩家落子
- **前置條件**：Fixture「API 一手棋」
- **輸入**：小華先在 T+4.999 s 同步，再推至 T+5.000 s，小華同步並送第 2 手第 5 欄 U(102)，再同步。
- **觀測通道**：門檻前後同步與落子回應
- **預期輸出**：門檻前 playing、小明 presence=online；門檻整點小明 presence=away、status=paused；落子回 409 GAME_PAUSED，拒絕後仍 paused。
- **必須不變**：game.id、盤面、moveCount=1、result 從門檻前到拒絕後不變。
- **預期 Red**：5 秒整仍 playing 且落子 200。
- **需求依據**：FR-009、US2-2

#### BE-30 未到期原憑證恢復

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 30 秒前原身分無法回原座續局
- **前置條件**：Fixture「API 等重連房」；小華於 T+29 s 同步
- **輸入**：T+29.999 s 小明以原憑證同步。
- **觀測通道**：小明同步回應；小華同步回應
- **預期輸出**：兩方 200、status=playing，小明 canAct=true、presence=online，兩方的 game 與暫停前同局同盤且仍輪到小華落第 2 手。
- **必須不變**：小明原 room.id、youMemberId、席色維持。
- **預期 Red**：小明在期滿前被判 expired。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-31 重啟仍以最後確認棋局續局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止後端重啟後遺失已確認的棋局
- **前置條件**：Fixture「API 等重連房」；環境段「重啟」
- **輸入**：T+6 s 停止舊後端並啟動連到同一 MySQL 的新程序，同時鐘推到 T+7 s，小華確認在線，小明以原憑證同步。
- **觀測通道**：重啟前及新程序的同步回應
- **預期輸出**：200、playing，同一房碼、房間、棋局、成員識別和席位，盤面仍只有小明第 1 手在第 4 欄、小華仍為當前玩家、moveCount=1、result=in_progress。
- **必須不變**：原棋局和原席位不變。
- **預期 Red**：重啟後快照顯示空盤或新成員。
- **需求依據**：FR-011、FR-015、US2-3

#### BE-32 房碼不能接管原席

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/join`
- **意圖**：防止房外憑證靠房碼取代暫離玩家
- **前置條件**：Fixture「API 等重連房」
- **輸入**：小美用自己憑證以原房碼、暱稱小美加入 U(3)，再以原房 id 同步。
- **觀測通道**：加入及同步回應；小華同步回應
- **預期輸出**：加入回 409 ROOM_UNAVAILABLE；同步回 403 ROOM_FORBIDDEN，回應無房間快照。
- **必須不變**：小華仍看到原來兩席與原盤。
- **預期 Red**：小美加入後得到小明原席或同步回 200。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-33 30 秒整在線對手獲勝

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止達 30 秒時仍允許暫離者續局
- **前置條件**：Fixture「API 一手棋」；小華於 T+29 s 同步
- **輸入**：T+30.000 s 小明原憑證先同步，小華再同步。
- **觀測通道**：兩個同步回應
- **預期輸出**：200，兩方 status=finished、game.result=timeout、winnerMemberId 相同且等於小華 id；小明 canAct=false、presence=expired。
- **必須不變**：game.id、盤面和 moveCount=1 不變。
- **預期 Red**：小明被標為 online 且棋局恢復。
- **需求依據**：FR-010、US2-4

#### BE-34 對手尚在期限內保持等待

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止一方先到期時替仍離線的對手提早判勝
- **前置條件**：Fixture「API 錯開在線房」
- **輸入**：T+30.000 s 小明以原憑證同步。
- **觀測通道**：小明同步回應
- **預期輸出**：200，status=paused，原小明 presence=expired，原小華 presence=away，canAct=false，game.result=in_progress、winnerMemberId=null。
- **必須不變**：原棋局識別、盤面與手數不變。
- **預期 Red**：小華還沒返回就被判為 timeout 勝方。
- **需求依據**：FR-010、US2-4

#### BE-35 尚有期限的對手回來獲勝

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止等候狀態在合資格對手返回後未裁定
- **前置條件**：Fixture「API 先到期仍等待」
- **輸入**：T+32 s 小華以原憑證同步。
- **觀測通道**：小華同步回應
- **預期輸出**：200，status=finished、game.result=timeout，winnerMemberId 等於小華 id。
- **必須不變**：原棋局識別、盤面與手數不變。
- **預期 Red**：status 仍 paused，無勝方。
- **需求依據**：FR-010、US2-4

#### BE-36 等到第二席到期判作廢

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止第二席到期後仍等待
- **前置條件**：Fixture「API 先到期仍等待」
- **輸入**：兩席不再續期，T+34.000 s 以小華原憑證同步。
- **觀測通道**：小華同步回應
- **預期輸出**：200，status=finished、game.result=void、winnerMemberId=null、兩席 presence=expired，小華 canAct=false。
- **必須不變**：原棋局識別、盤面與手數不變。
- **預期 Red**：小華仍可用原憑證恢復而成為勝方。
- **需求依據**：FR-010、US2-4

#### BE-37 終局優先於後到的競爭操作

- **類型**：TDD Slice
- **介面／seam**：B3、B2／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止競爭中的離開與致勝棋步各自確認不同終局
- **前置條件**：Fixture「API 終局前棋譜」的直資料列
- **輸入**：小明第 7 手第 1 欄 U(107)，同時小華離開 U(7)；兩命令結束後小明同步，將時鐘推至 T+30 s 再同步。
- **觀測通道**：兩命令收據或錯誤；小明兩次同步回應
- **預期輸出**：最終 status=finished 且勝方等於小明 id。game.result 與 moveCount 恰好成對落在 {(connect_four,7),(resignation,6)}，命令回應裡任何已確認的終局等於同步所見。第二次同步完整 game 等於第一次。
- **必須不變**：前六手的棋格、game.id 及先手不變。
- **預期 Red**：先收到 connect_four 收據，最後同步卻為 resignation。
- **需求依據**：FR-006、FR-008、FR-016

#### BE-38 逾期原身分仍不能送出操作

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已逾期者離開時重判勝負
- **前置條件**：Fixture「API 先到期仍等待」
- **輸入**：T+31 s 小明以原憑證離開 U(7)，接著同步。
- **觀測通道**：離開及同步回應
- **預期輸出**：離開 403 RECONNECT_EXPIRED；同步 200、paused、canAct=false。
- **必須不變**：無勝方、in_progress、棋盤及手數維持先前等候狀態。
- **預期 Red**：離開 200 並把等候改成 resignation。
- **需求依據**：FR-010、FR-016、US2-4

#### FE-09 第一手後斷線、續局與到期

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／棋盤、等待重連、原頁重整
- **意圖**：防止斷線後無法續局或無法收斂至逾時結果
- **前置條件**：Fixture「瀏覽器一手棋」；環境段「時間」「瀏覽器斷線」
- **輸入**：
  1. 隔離小明頁面，在 T+5 s 讓仍在線的小華更新頁面。
  2. T+10 s 恢復小明同一分頁連線，重整原頁，兩頁等待原房呈現。
  3. 隔離小明頁，小華保持在線，每隔 1 秒同步，到小明上次確認在線後滿 30 秒。
  4. 恢復小明的原頁連線並重整。
- **觀測通道**：兩頁房碼、席位、棋盤、手數、回合與終局；時鐘與網路控制時刻
- **預期輸出**：
  1. 小華看見「等待重連」且落子欄停用。
  2. 兩頁回原房及原席位，原棋盤為 1 手，輪到小華，第 4 欄底格仍有小明棋。
  3. 小華看見自己獲勝及對手重連逾時，欄位停用。
  4. 小明同樣看見小華逾時獲勝，欄位停用。
- **必須不變**：兩頁可見的已確認棋盤與手數維持 1 手。
- **預期 Red**：小明在期限內重整後停在入房表單。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-10 離房確認後顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離開、棋盤
- **意圖**：防止留在房內的玩家看不到對手認輸
- **前置條件**：Fixture「瀏覽器一手棋」
- **輸入**：小明按「離開房間」，在「離開將判為認輸」確認離開。
- **觀測通道**：小華頁面結果、棋盤與欄可用狀態
- **預期輸出**：小華顯示「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**：小華頁面仍是原已確認棋盤及 1 手。
- **預期 Red**：小華仍顯示「輪到你了」。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### D-09 重建服務後按序讀訊息

- **類型**：TDD Slice
- **介面／seam**：D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` 經真 MySQL
- **意圖**：防止新服務失去已保存的訊息順序
- **前置條件**：Fixture「API 直連四終局」；環境段「重啟」
- **輸入**：小明與小華在 T 依序送「好局」U(201) 及「再見」U(202)，讀原清單；重新啟動連同一 MySQL 的後端，以原身分讀清單並同步。
- **觀測通道**：送出收據；重啟前後兩席的 GET messages 與同步回應
- **預期輸出**：兩次送出均 200；新程序兩席讀出恰好兩筆並與原清單完全相同，序號依序 1、2，暱稱及內容分別為小明／好局、小華／再見。同步讀回相同的訊息順序、房碼、成員原席、原手數、棋盤、結果及勝方。
- **必須不變**：game 與原來的 7 手 connect_four 快照完全相等，兩席識別不變。
- **預期 Red**：重啟後 messages 成為空陣列。
- **需求依據**：FR-012、FR-015

#### BE-39 送出訊息保持棋局

- **類型**：TDD Slice
- **介面／seam**：B4、B3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止訊息提交改變棋局
- **前置條件**：Fixture「API 一手棋」
- **輸入**：小明送「換你了」U(201)，小明與小華讀訊息、小華同步。
- **觀測通道**：送出收據；兩席 GET messages；小華同步回應
- **預期輸出**：200，receipt.message 與兩方清單唯一項完全相等，序號 1、發訊者為小明 id、暱稱小明、內容「換你了」。
- **必須不變**：game 與送出前完全相等。
- **預期 Red**：訊息被保存但 moveCount 或 currentMemberId 改變。
- **需求依據**：FR-012、US3-1、SC-005

#### BE-40 聊天併發重送只存一筆

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一聊天操作在併發重送時獲兩個序號
- **前置條件**：Fixture「API 一則訊息房」
- **輸入**：小華同時提交兩份相同「收到」和 U(202)。
- **觀測通道**：兩個送出回應；兩席 GET messages
- **預期輸出**：兩次 200 且 receipt 完全相等，兩席清單等於 [小明的序號 1「換你了」，小華的序號 2「收到」]。
- **必須不變**：序號 1 的原發訊者與原文字不變。
- **預期 Red**：小華的訊息出現兩筆、序號 2 和 3。
- **需求依據**：FR-012、FR-016

#### BE-41 房外讀取拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客讀到有訊息的房間
- **前置條件**：Fixture「API 一則訊息房」
- **輸入**：小美帶自己的憑證讀原 room.id 的 GET messages。
- **觀測通道**：小美 HTTP 回應；小明 GET messages
- **預期輸出**：403、code=ROOM_FORBIDDEN，整份回應沒有房間快照或任何原房訊息，小美看到 0 則。
- **必須不變**：小明原訊息清單完全相同。
- **預期 Red**：小美得到 200 且 messages 含小明訊息。
- **需求依據**：FR-013、US3-2、SC-005

#### BE-42 房外送出拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客寫入房內訊息
- **前置條件**：Fixture「API 一則訊息房」
- **輸入**：小美用自己憑證送「外面」U(203)。
- **觀測通道**：小美回應；小明 GET messages
- **預期輸出**：403、code=ROOM_FORBIDDEN，回應沒有房間快照與原房訊息。
- **必須不變**：小明原訊息清單完全相同。
- **預期 Red**：小美回 200，清單多一筆。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-43 拒絕純空白

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白訊息佔用順序
- **前置條件**：Fixture「API 一則訊息房」
- **輸入**：小華送兩個 U+0020 空格 U(202)。
- **觀測通道**：小華回應；小明 GET messages
- **預期輸出**：400，code=MESSAGE_BLANK。
- **必須不變**：原訊息清單完全相同。
- **預期 Red**：回 200，第二筆只有空格。
- **需求依據**：FR-013、US3-2

#### BE-44 拒絕第 101 碼位

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止超過 100 個碼位的訊息被保存
- **前置條件**：Fixture「API 一則訊息房」
- **輸入**：小華送 101 個「好」組成的字串 U(202)。
- **觀測通道**：小華回應；小明 GET messages
- **預期輸出**：400，code=MESSAGE_TOO_LONG。
- **必須不變**：原訊息清單完全相同。
- **預期 Red**：回 200，清單新增超長訊息。
- **需求依據**：FR-013、US3-2

#### BE-45 100 個補充平面碼位可送

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止字數以 UTF-16 碼元誤算
- **前置條件**：Fixture「API 一則訊息房」
- **輸入**：小華送 100 個「🙂」組成的字串 U(202)。
- **觀測通道**：小華回應；小明 GET messages
- **預期輸出**：200，序號 2 的 messageText 等於輸入原字串，100 個 Unicode 碼位且內容完整。
- **必須不變**：序號 1 的訊息不變。
- **預期 Red**：回 400 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013

#### BE-46 標記字串完整保存

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息在儲存或序列化時被改寫
- **前置條件**：Fixture「API 一則訊息房」
- **輸入**：小華送「<b>將軍</b>」U(202)。
- **觀測通道**：小華回應；小明 GET messages
- **預期輸出**：200，訊息序號 2，messageText 等於原字串「<b>將軍</b>」。
- **必須不變**：序號 1 的訊息不變。
- **預期 Red**：回讀的 messageText 只剩「將軍」。
- **需求依據**：FR-014

#### BE-47 等候房聊天

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止未開局的兩席無法交換訊息
- **前置條件**：Fixture「API 雙席房」
- **輸入**：小明送「準備好了」U(201)，小華讀訊息。
- **觀測通道**：小明送出回應；小華 GET messages
- **預期輸出**：200，小華可讀唯一一筆序號 1、暱稱小明、內容「準備好了」。
- **必須不變**：room.status=waiting 且 game=null，從送出回應觀察。
- **預期 Red**：送出回 409。
- **需求依據**：FR-012

#### BE-48 另一房會員也不能跨房讀聊天

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止另一房的有效會員讀取指定房訊息
- **前置條件**：Fixture「API 一則訊息房」；小美以暱稱小美與 U(301) 透過 POST /api/online/rooms 另建房
- **輸入**：小美用自己的有效分頁憑證讀取原 room.id 的 GET messages。
- **觀測通道**：小美讀取回應；小明 GET messages
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含原房訊息。
- **必須不變**：原房清單仍為小明的唯一一則「換你了」。
- **預期 Red**：200 且回傳原房訊息。
- **需求依據**：FR-013、FR-016

#### FE-11 兩席交換消息並在重整後保留順序

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／房內聊天、原頁重整
- **意圖**：防止同房聊天在另一頁或重整後失去訊息
- **前置條件**：Fixture「瀏覽器一手棋」
- **輸入**：
  1. 小明在房內聊天輸入「換你了」並傳送。
  2. 小華輸入「收到」並傳送，兩頁等待畫面確認。
  3. 小華重整原分頁，小明留在同房。
  4. 小美開第三個獨立頁，選「線上雙人」，以該房碼填暱稱小美、按「加入房間」。
- **觀測通道**：三頁的聊天清單、暱稱、房碼、席位、棋盤、手數與回合
- **預期輸出**：
  1. 兩個房內頁都顯示恰好一則「小明／換你了」（分別比較暱稱與內容）。
  2. 兩頁一致顯示「小明／換你了」、「小華／收到」依此順序。
  3. 小華頁回到原座；兩房內頁重讀相同兩則及順序，原房、原兩席、棋盤與手數相同。
  4. 小美無法進房、畫面看見 0 則原房訊息，兩房內頁仍有原兩則。
- **必須不變**：房內兩頁已確認盤面、1 手與小華回合從步驟 1 到 4 不變。
- **預期 Red**：小華重整後只看到第二則或兩則順序交換。
- **需求依據**：FR-012、FR-013、FR-015、US3-1、SC-004、SC-005

#### FE-12 聊天標記顯示為文字

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止字串標記被畫成子元素
- **前置條件**：Fixture「瀏覽器兩則訊息房」
- **輸入**：小明輸入「<b>將軍</b>」並傳送。
- **觀測通道**：小華頁聊天清單的新訊息節點、文字與元素結構
- **預期輸出**：最後一筆的內容文字等於「<b>將軍</b>」，內容內沒有 b 子元素。
- **必須不變**：原兩則的順序、發訊者與內容不變。
- **預期 Red**：最後一筆只顯示「將軍」且出現 b 子元素。
- **需求依據**：FR-014、US3-3

#### FE-13 空白聊天提示

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止純空白輸入沒有錯誤回饋
- **前置條件**：Fixture「瀏覽器兩則訊息房」
- **輸入**：小華在聊天欄輸入兩個 U+0020 空格並傳送。
- **觀測通道**：小華頁聊天輸入區與兩席訊息清單
- **預期輸出**：小華看見「請輸入訊息」。
- **必須不變**：兩頁的原順序、兩則內容與小華草稿不變。
- **預期 Red**：沒有提示且畫面多出一列空白聊天。
- **需求依據**：FR-013、US3-2

#### FE-14 超長聊天提示

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止超長草稿沒有錯誤回饋
- **前置條件**：Fixture「瀏覽器兩則訊息房」
- **輸入**：小華在聊天欄輸入 101 個「好」並傳送。
- **觀測通道**：小華頁聊天輸入區與兩席訊息清單
- **預期輸出**：小華看見「訊息最多 100 字」。
- **必須不變**：兩頁的原順序、兩則內容與小華草稿不變。
- **預期 Red**：沒有提示且畫面多出一則超長訊息。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機前景雙頁在落子確認成功後 2 秒內同步棋子及新回合 | 前端 TDD Slice 的單次時間斷言 | FE-08 | 規格給每次上限，無百分位門檻 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 邀請建房與同房加入 | US1 | D-01、BE-01、BE-02、BE-03、FE-01 |
| FR-002 容量與無效房碼 | US1 | D-02、BE-04、BE-05、BE-13、FE-03、FE-04 |
| FR-003 準備與單次開局 | US1 | BE-08、BE-09、BE-10、FE-01 |
| FR-004 雙頁同步、回合與舊快照 | US1 | BE-14、FE-01、FE-02 |
| FR-005 合法落子與拒絕不改盤 | US1 | BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、BE-26、FE-01 |
| FR-006 四方向連線與滿盤結果 | US1、US2 | BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、FE-01、BE-37 |
| FR-007 離開釋位與關房 | US1 | BE-11、BE-12、BE-13、FE-04 |
| FR-008 主動離開認輸 | US2 | BE-27、BE-37、FE-10 |
| FR-009 5 秒暫停 | US2 | D-05、BE-29、FE-09 |
| FR-010 30 秒門檻與逾期裁定 | US2 | D-06、D-07、D-08、BE-30、BE-33、BE-34、BE-35、BE-36、BE-38、FE-09 |
| FR-011 原席重整與服務重啟 | US2 | BE-30、BE-31、BE-32、FE-09 |
| FR-012 房內訊息與棋局隔離 | US3 | D-09、BE-39、BE-40、BE-45、BE-47、FE-11 |
| FR-013 房外限制及文字邊界 | US3 | BE-41、BE-42、BE-43、BE-44、BE-45、BE-48、FE-11、FE-13、FE-14 |
| FR-014 純文字 | US3 | BE-46、FE-12 |
| FR-015 房間、棋局、結果與聊天保存 | US1、US2、US3 | D-01、D-03、D-05、D-06、D-07、D-08、BE-30、BE-31、FE-09、D-09、FE-11 |
| FR-016 操作權限、競態與重送 | US1、US2、US3 | D-02、D-04、BE-06、BE-07、BE-10、BE-15、D-07、BE-28、BE-32、BE-37、BE-38、BE-40、BE-42、BE-48 |
| FR-017 既有同機與人機對戰 | US1 | FE-05、FE-06 |
| FR-018 線上桌遊視覺 | US1 | FE-07 |
| NFR-001 本機雙頁 2 秒同步 | US1 | FE-08 |
| SC-001 兩頁七手直勝 | US1 | FE-01 |
| SC-002 新棋子與回合在 2 秒內顯示 | US1 | FE-08 |
| SC-003 雙送只落一手 | US1 | BE-15 |
| SC-004 回原房原座與原棋局、訊息 | US3 | FE-11 |
| SC-005 房內共見、房外不可見 | US3 | BE-39、BE-41、FE-11 |

- FR-016、SC-003 由後端控制並發、比對原收據與交易結果。畫面不提供操作識別和精準的併發控制。
- FR-017、FR-018、NFR-001、SC-001、SC-002 由前端驗證。既有模式入口、配色字體、雙頁完成同局及畫面可見時間，均需從頁面觀察。
- US1-5 的五個拒絕分支各自核對棋盤、手數與裁定。畫面層用 FE-01 的回合、鎖盤與 FE-02 的舊回應斷言呈現規則。
- FR-015 的跨故事情境由 BE-31、D-09、FE-11 串起。D-09 同一份已終局房間重啟前後比對席位、已確認棋局、結果和訊息次序。
- US2 的 FE-09 只使用 US1 的行棋環境。精確的 5 秒與 30 秒邊界、單方到期後等待、雙方到期及晚回來不續期，由後端公開邊界分別驗證。

## 風險與未涵蓋

- 時鐘與先手的參考入口已記載，黃席來源、瀏覽器可控時間與背景評估隔離需實作時接線驗證。D-06 直接驅動定時評估，未證明實際排程已啟用或準點。D-07 的可恢復寫入故障須能在公開資料來源邊界建立。
- D4 的參考宣告未提供公開訊息 Store 簽章，D-09 以重啟前後的 HTTP 回應驗證同一 MySQL 的持久化與排序。它無法單獨定位 Store 內部。
- UI §3.3 未固定聊天送出按鈕名稱和棋欄的定位屬性。FE-09、FE-11～FE-14 依使用者可見的操作與狀態斷言。FE-07 驗證指定的顏色與字體，整體可讀性仍需人工觀察。
- FR-017 的舊人機策略細節無可執行的基準。FE-05、FE-06 驗證模式入口、合法落子及輪替。先手兩個輸出由 BE-09、BE-10 驗證，未規定或抽驗先手機率分布。
- FE-08 的 2 秒門檻適用本機、雙前景頁及無額外延遲。真實網路、背景節流、負載或硬體差異超出該證據。
- 全部案例是待開發的測試規劃。專案目前提供規格與參考摘錄，實際 HTTP、資料持久化和瀏覽器行為需在應用可執行後驗證。
