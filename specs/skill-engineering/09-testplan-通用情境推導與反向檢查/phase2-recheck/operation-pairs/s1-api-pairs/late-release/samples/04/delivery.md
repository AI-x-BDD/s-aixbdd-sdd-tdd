# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md` 與本專案 `reference/` 的公開宣告及讀取摘錄。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、再戰與重開、跨裝置接管與歷史對局清單均在規格範疇之外。所有已編號 FR、NFR、SC 均有規劃案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 先提供建房、席位、開局、落子與雙頁操作。 |
| 2 | US2 離線後在期限內續局 | US1 | 以上一故事的同房與已確認棋步建立續局前提。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 重用已開局雙頁、原分頁重連及時計邊界。 |

- 房間與對局先交付，續局及裁定其次，聊天及其到期權限最後。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3 O1、O3、O5；§4–5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3 O2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot 真 HTTP、Testcontainers MySQL 8.4、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 真雙頁與本機真後端 | `npm --prefix connect-four/frontend run test:e2e` |

D1～D3 另直接呼叫公開 Store。D4 目前由公開 HTTP 發訊後重啟同庫再讀回，參考文件未宣告可直接呼叫的訊息 Repository。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 公開邊界

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| `OnlineRoomStore.createRoom`、`addMember`、`members` | D1、D3 | US1、US2 | 席位競爭、有效席位與 lastSeenAt 保存 | HTTP Bearer、已離房者的 lastSeenAt |
| `OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame` | D2 | US1、US2 | 棋步順序、終局保存的首次唯讀 | 前端、用戶層授權 |
| `OnlineRoomStore.play`、`leave`、`sync`、`assessRooms` | D1、D2、D3、B3 | US2 | 排除其他寫入者後的命令或評估結果與提交 | HTTP 接線、定時器註冊 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | US1、US2 | 房碼、席位、準備及原收據 | 畫面提示、內部競爭的實際鎖順序 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | US1、US2 | 回合、合法行棋、連四及當次裁定合約 | 排程介入時指認保存者 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D3 | US1、US2、US3 | 暫離、重連、離開、授權與重啟後快照 | 排程介入時指認保存者 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | US3 | 授權、重播、排序、持久恢復 | 原收據底層是否重寫相同值 |
| 模式選單、等候、雙頁棋盤 | F1、F2 | US1 | 席位、可操作欄、舊回應、棋子外觀 | 收據原子性 |
| 原頁重整、斷線與離房顯示 | F3 | US2 | 原席恢復、等待、結果及鎖盤 | 精確提交者與微秒級邊界 |
| 房內聊天及房外流程 | F4 | US3 | 純文字、順序與權限提示 | 底層排序鍵及提交者 |

候選依據取自 [research.md §2–4](./research.md)、[API 合約](./contracts/openapi.yaml)、[Store 宣告及唯讀實作](../../reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)、[Service 宣告](../../reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java.txt)、[Domain 宣告](../../reference/connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java.txt)、[測試環境](../../reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java) 及 [排程宣告](../../reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)。

| 情境 | 案例 | 公開候選、選用與排除依據 |
| ---- | ---- | ---- |
| 到期落子（原操作者到期／在線勝方落子） | DB-06、BE-24、BE-25 | HTTP 與 Service.play 為命令候選。Store.play 具原席、手數、時間及收據參數，可隔離到期操作者的交易。勝方的 HTTP 案走不同資格分支，未由該 Store 案抵用。OnlineRoom.play/evaluate 只驗記憶體規則。 |
| 離房（原操作者到期／在線勝方／暫離仍具資格） | BE-26、BE-27、DB-07、BE-28 | HTTP、Service.leave、Store.leave 可執行；暫離仍具資格且尚未終局時可用 Store 原席命令隔離並觀察認輸。另兩角色以各自 HTTP 及首讀覆蓋回應與可見結果，排程會掩蓋誰保存。OnlineRoom.resign/finish 繞過原身分與 MySQL。 |
| 同步（到期讀取／對手在期限內返回／對手也到期／停機跨期限） | DB-09、BE-23、BE-29、BE-30、BE-31 | Service.sync、Store.sync 與同步 HTTP 都可能改寫結果及在線時間。Store 原席在 30 秒命令直接取證。其他三個情境的 HTTP 證明各結果與當次視角，沒有同角色同時點的隔離案例。Domain.checkIn/evaluate 不能證明持久化。 |
| 到期重播（原落子／原發訊） | DB-08、BE-32、BE-46 | Store.play 用原操作識別、摘要、棋局及原參數隔離落子重播。Service.play 可能等價，但缺脫離排程且走同庫交易的建構證據。發訊無已宣告的相同下層命令，採 HTTP 回應及首讀。 |
| 聊天（到期拒絕／在線勝方成功／暫離仍具資格成功） | BE-43、BE-47、BE-44、BE-45 | POST 是唯一具同一操作及授權證據的公開入口。GET 消息不續期，不能執行發訊；Store.savedGame/members 可先判裁定及時間。仍無證據排除排程或別的同步先保存。 |
| 排程與首讀 | DB-05 | 定時器呼叫 Service.assessRooms，Store.assessRooms(Clock) 可在無 context 環境明確觸發一次。`savedGame`、`moves`、`members` 參考實作為 SELECT，先讀它們。任何其他玩家、輪詢、手動同步、落子、離房、發訊與評估均可能改寫當時結果，隔離 Store 案皆排除。 |

## 測試資料與環境

### 環境

- **資料庫**：Testcontainers MySQL 8.4，`connect_four_test`，套用 Flyway，後端各案例使用新空資料庫。瀏覽器各案例也使用獨立乾淨的資料庫。重啟案例只換後端程序，保留該案原資料庫。Store 直測從同一案容器開 JDBC 連線，不啟動 Spring context 或背景排程。
- **時間**：T0 為 2026-12-13T00:00:00Z；期限案以可控 UTC 時鐘推進到指定時間。只有安排好的原身分快照請求可更新最後在線。HTTP 案隔離其他客戶端，瀏覽器旅程只放行案例指定的玩家流量。固定時鐘本身不會停用排程。同步量測使用真實經過時間。
- **先手**：小明固定先手，按房內回應識別顏色。棋子用每席 `assignedSeat` 比對。注入 Clock／先手能力取自研究與參考環境，接線須在第一個實際執行的時間或亂數案例核對。
- **識別值**：每席在分頁獨立產生有效高熵 Bearer；Store 案以相應的雜湊實例代表原席。每次新操作使用不同 UUID，重試重用首次識別與輸入。直接 Store 建立的房、成員及棋局 UUID 由該案選定；HTTP 的 roomId、房碼、gameId、會員 id 由成功回應取得。Store 的 requestHash 取同一動作、目標與參數的正規化摘要。
- **瀏覽器**：Chromium，兩名參與者各用獨立瀏覽情境，第三名訪客再用一個獨立情境。重整原頁保留原分頁身分。真 HTTP 與 Vite 隔離埠為 8194、5194；參考測試工廠以臨時埠建立後端整合測試。
- **同步量測**：兩個前景頁都連線，本機無注入網路延遲，以同一單調時基記 HTTP 確認與對手頁可見狀態。若對手先看到該手，延遲記為 0。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席 | 小明，房碼 STORE1，保存時間 T0 | `OnlineRoomStore.createRoom(roomId, "STORE1", hostId, "小明", tokenHash, T0)`，識別值見環境段。 | US1 DB-01 之後 |
| Store 一手對局 | 小明與小華、原座位及棋局，第 1 手第 1 欄已保存 | 「Store 單席」；`addMember` 以小華 id、原 tokenHash、剩餘席位、T0 加入；`createGame(roomId, gameId, 小明 id, T0)`；以小明 tokenHash、新 operationId、對應 requestHash、原 gameId、turn=1、column=1、T0 走 `OnlineRoomStore.play` 並保留收據。US1 可先用 DB 案例已驗證的 `addMove(gameId,1,1)` 準備非重播的前提。 | US1 BE-05 之後 |
| 小明等候房 | 小明一席，本房 ID 與房碼取建房成功回應 | 小明以獨立憑證 POST `/api/online/rooms`，body 為 `{operationId, nickname:"小明"}`。 | US1 BE-01 之後 |
| 雙席等候 | 同房的小明、小華 | 「小明等候房」；小華 POST `/api/online/rooms/join`，送 `{operationId, code:本房碼, nickname:"小華"}`。 | US1 BE-02 之後 |
| 小明已準備 | 雙席等候，只有小明 ready | 「雙席等候」；小明 POST `/api/online/rooms/{roomId}/ready`，送 `{operationId}`。 | US1 BE-04 之後 |
| 已開局空盤 | 小明先手；gameId、會員識別與顏色取成功快照 | 「小明已準備」；小華 POST `/api/online/rooms/{roomId}/ready`，送 `{operationId}`。 | US1 BE-04 之後 |
| 首手已確認 | 一手 (1,1)，小華下一手；保留首手輸入、回應、原收據 | 「已開局空盤」；小明 POST `/api/online/rooms/{roomId}/moves`，送 `{operationId, gameId:本局 id, turnNumber:1, columnNumber:1}`。 | US1 BE-05 之後 |
| 第 3 欄已滿 | 六手，棋子交替，無連四，小明輪到第 7 手 | 「已開局空盤」；每手交替 POST `/api/online/rooms/{roomId}/moves`，依序手數 1–6，每手獨立 operationId、同一 gameId、columnNumber=3。 | US1 BE-05 之後 |
| 小明七手連四 | 第 7 手已終局，勝方小明 | 「已開局空盤」；兩席輪流 POST `/api/online/rooms/{roomId}/moves`，各手原 gameId、新 operationId、手數 1–7，依序欄 1,2,1,2,1,2,1。 | US1 BE-13 之後 |
| 雙頁已開局 | 兩個獨立瀏覽情境，小明先手、空盤 | 兩頁各選「線上雙人」。小明輸入「小明」與「建立房間」，小華輸入「小華」和成功畫面房碼，按「加入房間」，兩席各按「準備」。 | US1 FE-01 之後 |
| 判逾時前對手在線 | 小明 T0、小華 T0+28s；T0+30s 小明到期時小華仍在線 | 「首手已確認」；不再同步小明，小華在 T0+28s 以原身分 POST `/api/online/rooms/{roomId}/sync`，不送 body。 | US1 BE-06 之後 |
| 判逾時前對手暫離 | 小明 T0、小華 T0+20s；T0+30s 小明到期時小華已暫離，T0+50s 小華到期 | 「首手已確認」；不再同步小明，小華在 T0+20s 以原身分 POST `/api/online/rooms/{roomId}/sync`，不送 body。 | US1 BE-06 之後 |
| 兩則訊息 | 有棋步 (1,1)；小明「你好」、小華「將軍」 | 「首手已確認」；兩位依上述順序以原憑證、不同 operationId POST `/api/online/rooms/{roomId}/messages`，messageText 各為上述文字。 | US3 BE-34 之後 |
| 雙頁有兩則訊息 | 原房雙頁與兩筆同序文字 | 「雙頁已開局」；小明先落第 1 欄，再傳「你好」，小華在另一頁看到首筆後傳送「將軍」。 | US3 FE-07 之後 |

**驗算**：棋盤為頂列至底列；落點 rowNumber 從底列編號。七手樣本第 7 手在 (欄 1, 列 4)。六手滿欄交替不成四。四組非垂直勝負資料與滿盤和局已按重力、輪流及四方向逐手核對。T0+28s 的在線者在 T0+30s 距上次確認 2 秒，至 T0+58s 自身到期；T0+20s 的席位在 T0+30s 已暫離，T0+50s 才到期。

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

- `欄位=值` 及「等於」比對精確值。「相同」逐欄比較已指出的狀態。兩個收據比對整個物件，忽略 JSON 物件欄位排列。棋盤陣列及棋步、訊息的順序必須相符。
- 「恰」表示指定集合和筆數均相符，未指順序的成員集合忽略排列。HTTP 狀態碼與具名錯誤碼精確相符。「整份回應不含」搜尋敘述指定的文字，並確認無相應房間資料結構。
- 「顯示」以頁面可見文字或可操作性判斷。棋盤比對指定位置、手數與當前席位。≤ 包含等於門檻。T0 與增加的秒數按 UTC 微秒比對。

### US1 與朋友從建房玩到終局（開發順序 1）



#### DB-01 Store 保存成員

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.createRoom`、`members`
- **意圖**：防止建房後沒有保存房主席位。
- **前置條件**：環境段「資料庫」、「時間」與「識別值」
- **輸入**：直接建房，roomId、hostId、tokenHash 依環境段「識別值」，房碼 `STORE1`、暱稱小明、時間 T0。新連線讀該房成員。
- **觀測通道**：`members(roomId)`
- **預期輸出**：恰一位小明，id 為輸入 hostId，ready=false，lastSeenAt=T0。
- **必須不變**：無，原本沒有房間。
- **預期 Red**：清單為空。
- **需求依據**：FR-001、FR-015

#### DB-02 Store 第三席無法覆蓋

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.addMember`、`members`
- **意圖**：防止同房有效座位被新成員覆蓋。
- **前置條件**：Fixture「Store 單席」。
- **輸入**：以互異 memberId、tokenHash 與 T0 為小華呼叫 `addMember` 指定剩餘席，再以小美身分請求同一席。
- **觀測通道**：回傳值與 `members(roomId)` 首讀
- **預期輸出**：首筆 true，次筆 false；恰有小明、小華，兩位有效席位相異。
- **必須不變**：小明原 id、暱稱及席位。
- **預期 Red**：讀回小美佔據小華原席。
- **需求依據**：FR-002、FR-015

#### DB-03 Store 按手數讀回落子

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`createGame`、`addMove`
- **意圖**：防止保存成功的棋步讀回順序錯亂。
- **前置條件**：Fixture「Store 單席」
- **輸入**：以該房 ID、小明 ID、新 gameId、T0 呼叫 `createGame`，依序提交 `(gameId,1,3)`、`(gameId,2,4)` 給 `addMove`。
- **觀測通道**：首次由新連線讀 `savedGame(roomId)` 與 `moves(gameId)`
- **預期輸出**：兩次查詢所見棋步依序為 (1,3)、(2,4)，savedGame 的 id 為 gameId，firstMemberId 為小明。
- **必須不變**：無，棋局由本案建立。
- **預期 Red**：查詢只有一筆棋步。
- **需求依據**：FR-015

#### BE-01 建房重送保留房與席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止重送建房建立第二房。
- **前置條件**：環境段「資料庫」、「時間」與「識別值」
- **輸入**：小明連送兩次同一 `{operationId, nickname:"小明"}`。
- **觀測通道**：兩次回應；D1、D3／`OnlineRoomStore.members(roomId)`
- **預期輸出**：兩次均 201。首筆 room.status=waiting，恰一位小明，room.id/code 與會員 id 為有效識別，重送的 room.id/code、youMemberId 與 receipt 等於首次。
- **必須不變**：首次的已確認席位仍在原房，原憑證未出現在回應。
- **預期 Red**：重送回傳不同 room.id。
- **需求依據**：FR-001、FR-015、FR-016、US1-1

#### BE-02 持房碼加入同房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加入時分配到另一房間。
- **前置條件**：Fixture「小明等候房」
- **輸入**：小華送 `{operationId, code:本房碼, nickname:"小華"}`。
- **觀測通道**：回應與 `members(roomId)`
- **預期輸出**：201，room.id/code 等於建房所得，恰有小明與小華兩個不同顏色席位，youMemberId 為小華 id。
- **必須不變**：原小明的 id、暱稱及 assignedSeat。
- **預期 Red**：201 但 room.id 不同。
- **需求依據**：FR-001、FR-002、US1-1

#### BE-03 最後空席同時競爭

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止同時加入讓房間超額。
- **前置條件**：Fixture「小明等候房」
- **輸入**：小華、小美以不同憑證同時各送一筆 `{operationId, code:本房碼, nickname:自己的暱稱}`，勝方原請求再重送。
- **觀測通道**：三筆回應；`members(roomId)`
- **預期輸出**：首兩筆無序為 201 與 409 ROOM_FULL，勝方重送 201 且 receipt 相同；保存恰為小明與勝方。
- **必須不變**：小明席位及準備原值。
- **預期 Red**：兩人皆得 201 且各自佔席。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 雙席準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重送準備建立第二局。
- **前置條件**：Fixture「雙席等候」
- **輸入**：小明送 `{operationId}` 並重送一次，接著小華送 `{operationId}` 並重送一次，再以另一 operationId 送準備。
- **觀測通道**：各回應；`savedGame(roomId)`
- **預期輸出**：首席準備後 game=null、只有小明 ready=true；小華確認後為 playing，空盤、moveCount=0、turnNumber=1，firstMemberId=currentMemberId=小明；原請求重送保留 receipt，後續準備仍指同一局。
- **必須不變**：兩名會員及席位。
- **預期 Red**：首席已啟動棋局，或重送後 game.id 改變。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 合法落子依重力換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止首次合法落子沒有換手。
- **前置條件**：Fixture「已開局空盤」
- **輸入**：小明 `{operationId, gameId:本局 id, turnNumber:1, columnNumber:1}`。
- **觀測通道**：回應；`savedGame(roomId)`
- **預期輸出**：200，底列第 1 欄為小明顏色、其餘格為 null，lastMove=(1,1,1,小明顏色)，moveCount=1、turnNumber=2、currentMemberId=小華；保存 (1,1)。
- **必須不變**：game.id、firstMemberId、result=in_progress。
- **預期 Red**：棋子出現但 currentMemberId 仍為小明。
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-06 同步回傳雙方同盤

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同房玩家收到不同的已確認棋步。
- **前置條件**：Fixture「首手已確認」
- **輸入**：T0 小明及小華各同步一次，請求無 body。
- **觀測通道**：兩次同步回應
- **預期輸出**：200；同一房、同一 game，moveCount=1、currentMemberId=小華、turnNumber=2；youMemberId 各為本人。
- **必須不變**：已確認第 1 手。
- **預期 Red**：小華的 game.moveCount=0。
- **需求依據**：FR-004、FR-015、US1-4

#### BE-07 同一手併送只提交一次

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一操作重複保存棋步。
- **前置條件**：Fixture「已開局空盤」
- **輸入**：小明同時送兩筆相同 `{operationId, gameId:本局 id, turnNumber:1, columnNumber:1}`；再以同一 operationId 改為 columnNumber:2。
- **觀測通道**：回應；首次 `savedGame(roomId)`
- **預期輸出**：前兩筆均 200、receipt 相同，盤面恰一顆且輪到小華；第三筆 409 OPERATION_CONFLICT，保存恰一手 (1,1)。
- **必須不變**：席位、game.id、結果 in_progress。
- **預期 Red**：保存兩手或改欄重送回 200。
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-08 非當前玩家拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非當前玩家時仍保存新棋步。
- **前置條件**：Fixture「已開局空盤」
- **輸入**：小華送 {operationId, gameId:本局 id, turnNumber:1, columnNumber:1}。
- **觀測通道**：回應；第一個後續讀取為 `savedGame(roomId)`；T0 兩席在線時同步檢查棋盤。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：棋步清單、棋盤、手數、結果、勝方與輸入前逐項相同。
- **預期 Red**：新棋步出現在 `savedGame`。
- **需求依據**：FR-005、US1-5

#### BE-09 舊手數拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊手數時仍保存新棋步。
- **前置條件**：Fixture「首手已確認」
- **輸入**：小華送 {operationId, gameId:本局 id, turnNumber:1, columnNumber:2}。
- **觀測通道**：回應；第一個後續讀取為 `savedGame(roomId)`；T0 兩席在線時同步檢查棋盤。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：棋步清單、棋盤、手數、結果、勝方與輸入前逐項相同。
- **預期 Red**：新棋步出現在 `savedGame`。
- **需求依據**：FR-005、US1-5

#### BE-10 越界欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界欄時仍保存新棋步。
- **前置條件**：Fixture「已開局空盤」
- **輸入**：小明送 {operationId, gameId:本局 id, turnNumber:1, columnNumber:0 或 8（各獨立一局）}。
- **觀測通道**：回應；第一個後續讀取為 `savedGame(roomId)`；T0 兩席在線時同步檢查棋盤。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：棋步清單、棋盤、手數、結果、勝方與輸入前逐項相同。
- **預期 Red**：新棋步出現在 `savedGame`。
- **需求依據**：FR-005、US1-5

#### BE-11 滿欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄時仍保存新棋步。
- **前置條件**：Fixture「第 3 欄已滿」
- **輸入**：小明送 {operationId, gameId:本局 id, turnNumber:7, columnNumber:3}。
- **觀測通道**：回應；第一個後續讀取為 `savedGame(roomId)`；T0 兩席在線時同步檢查棋盤。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：棋步清單、棋盤、手數、結果、勝方與輸入前逐項相同。
- **預期 Red**：新棋步出現在 `savedGame`。
- **需求依據**：FR-005、US1-5

#### BE-12 終局後落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後落子時仍保存新棋步。
- **前置條件**：Fixture「小明七手連四」
- **輸入**：小華送 {operationId, gameId:本局 id, turnNumber:8, columnNumber:1}。
- **觀測通道**：回應；第一個後續讀取為 `savedGame(roomId)`；T0 兩席在線時同步檢查棋盤。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：棋步清單、棋盤、手數、結果、勝方與輸入前逐項相同。
- **預期 Red**：新棋步出現在 `savedGame`。
- **需求依據**：FR-005、US1-5

#### BE-13 直連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止直連四時保存錯誤結果。
- **前置條件**：Fixture「已開局空盤」
- **輸入**：雙方逐手交替，turnNumber 自 1 起，columnNumber 依序 1,2,1,2,1,2,1，每手為不同 operationId。
- **觀測通道**：每手回應，末手後 `savedGame(roomId)` 與雙方同步。
- **預期輸出**：末手之前 result=in_progress。最後一手 200，moveCount 為指定序列長度、room.status=finished，第 7 手在第 1 欄第 4 列，result=connect_four、winnerMemberId=小明，currentMemberId 與 turnNumber 均為 null；雙方同步及保存結果一致。
- **必須不變**：game.id、先手、已確認的早先棋步。
- **預期 Red**：最後一手沒有保存規定的 result 或勝方。
- **需求依據**：FR-005、FR-006、FR-015、US1-6

#### BE-14 橫向與兩斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫向與兩斜向連四時保存錯誤結果。
- **前置條件**：Fixture「已開局空盤」
- **輸入**：雙方逐手交替，turnNumber 自 1 起，columnNumber 依序 3,3,2,2,7,3,1,1,4（第 9 手，小明）；3,6,6,5,7,4,4,6,4,1,6,5,5（第 13 手，小明）；4,3,3,3,4,3,5,4,2,6,2,5（第 12 手，小華），三局獨立，每手為不同 operationId。
- **觀測通道**：每手回應，末手後 `savedGame(roomId)` 與雙方同步。
- **預期輸出**：末手之前 result=in_progress。最後一手 200，moveCount 為指定序列長度、room.status=finished，result=connect_four、winnerMemberId 為該資料的末手玩家，currentMemberId 與 turnNumber 均為 null；雙方同步及保存結果一致。
- **必須不變**：game.id、先手、已確認的早先棋步。
- **預期 Red**：最後一手沒有保存規定的 result 或勝方。
- **需求依據**：FR-006、US1-6

#### BE-15 滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤和局時保存錯誤結果。
- **前置條件**：Fixture「已開局空盤」
- **輸入**：雙方逐手交替，turnNumber 自 1 起，columnNumber 依序 7,7,4,5,6,6,1,5,2,3,4,2,2,2,6,6,7,3,7,4,4,3,7,7,1,6,2,4,3,3,6,2,4,5,5,1,3,1,1,1,5,5，每手為不同 operationId。
- **觀測通道**：每手回應，末手後 `savedGame(roomId)` 與雙方同步。
- **預期輸出**：末手之前 result=in_progress。最後一手 200，moveCount 為指定序列長度、room.status=finished，result=draw、winnerMemberId=null，currentMemberId 與 turnNumber 均為 null；雙方同步及保存結果一致。
- **必須不變**：game.id、先手、已確認的早先棋步。
- **預期 Red**：最後一手沒有保存規定的 result 或勝方。
- **需求依據**：FR-006、US1-6

#### BE-16 滿盤最後一手連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤最後一手連四時保存錯誤結果。
- **前置條件**：Fixture「已開局空盤」
- **輸入**：雙方逐手交替，turnNumber 自 1 起，columnNumber 依序 6,7,1,4,5,3,3,4,1,4,4,6,4,4,1,5,3,3,2,3,3,5,6,2,2,2,7,7,7,7,2,1,6,5,1,2,1,7,5,5,6,6，每手為不同 operationId。
- **觀測通道**：每手回應，末手後 `savedGame(roomId)` 與雙方同步。
- **預期輸出**：末手之前 result=in_progress。最後一手 200，moveCount 為指定序列長度、room.status=finished，result=connect_four、winnerMemberId=小華，currentMemberId 與 turnNumber 均為 null；雙方同步及保存結果一致。
- **必須不變**：game.id、先手、已確認的早先棋步。
- **預期 Red**：最後一手沒有保存規定的 result 或勝方。
- **需求依據**：FR-006、US1-6

#### BE-17 等候房離席清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`；B1／`POST /api/online/rooms/join`
- **意圖**：防止補位沿用前一位成員的準備。
- **前置條件**：Fixture「小明已準備」
- **輸入**：小華以新 `{operationId}` 離席並重送，小美以本房碼、暱稱小美及新操作識別加入。
- **觀測通道**：回應；每步後 `members(roomId)`
- **預期輸出**：離房及重送為 200、receipt 相同、room=null；離房後僅小明且 ready=false；補位 201，小美佔原空位，兩席 ready=false。
- **必須不變**：房碼、小明會員 id 與原來席位。
- **預期 Red**：小美加入後小明仍 ready=true。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-18 最後玩家離開令房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`；B1／`POST /api/online/rooms/join`
- **意圖**：防止已關閉房碼仍可進房。
- **前置條件**：Fixture「小明等候房」
- **輸入**：小明送 `{operationId}` 離開，確認後小華以該房碼嘗試加入。
- **觀測通道**：回應及 `members(roomId)`
- **預期輸出**：離房 200，已無有效成員；加入 404 ROOM_NOT_FOUND。
- **必須不變**：原碼未授予小華任何座位。
- **預期 Red**：小華加入獲回 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-19 房外憑證不能操作對局

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／準備、走棋、離房與同步 HTTP
- **意圖**：防止房碼持有人取得原玩家寫入或讀取資格。
- **前置條件**：Fixture「已開局空盤」；小美獨立憑證。
- **輸入**：小美向同房依次 POST `/api/online/rooms/{roomId}/ready`、`/api/online/rooms/{roomId}/moves`、`/api/online/rooms/{roomId}/leave`、`/api/online/rooms/{roomId}/sync`；準備和離房各送 `{operationId}`，落子送 `{operationId, gameId:本局 id, turnNumber:1, columnNumber:1}`，同步無 body。
- **觀測通道**：各回應；`members(roomId)` 與 `savedGame(roomId)`
- **預期輸出**：各為 403 ROOM_FORBIDDEN。
- **必須不變**：兩個原席位、最後在線及空棋局均保留。
- **預期 Red**：外人獲得 200 或原席位消失。
- **需求依據**：FR-011、FR-016

#### FE-01 雙頁從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人首頁
- **意圖**：防止兩頁完成同一局後顯示不同勝方。
- **前置條件**：環境段「瀏覽器」與「先手」
- **輸入**：
  1. 小明在「線上雙人」輸入暱稱「小明」，按「建立房間」。
  2. 小華在另一頁填「小華」與小明頁房碼，按「加入房間」。
  3. 兩頁各按「準備」。
  4. 兩席依序選第 1、2、1、2、1、2、1 欄，每手等待雙頁顯示該手。
- **觀測通道**：兩頁的房間、棋盤、手數、回合、欄按鈕及結果
- **預期輸出**：
  1. 小明頁顯示房碼、小明與「等待朋友加入」。
  2. 兩頁房碼相同，各顯示小明、小華及各自席位。
  3. 同一 7×6 空盤，小明頁「輪到你了」，小華頁「等待對手落子」。
  4. 每手兩頁一致、非當前玩家欄按鈕停用。第 7 手兩頁均顯示「小明獲勝」、四顆棋在第 1 欄底部相連、手數 7、各欄停用。
- **必須不變**：從加入到終局保持各自席位。
- **預期 Red**：第七手之後小華只看到六手或不同結果。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照晚到不回退

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙頁棋盤及同步回應
- **意圖**：防止較低 revision 覆蓋新盤。
- **前置條件**：Fixture「雙頁已開局」
- **輸入**：保留小華頁第一手前的同房同步回應；小明選第 1 欄；小華頁已呈現第 1 手與「輪到你了」後，再交付被保留的舊回應。
- **觀測通道**：小華頁已確認手數、盤面、回合及欄位可用性
- **預期輸出**：仍為第 1 手，底列第 1 欄為小明色，顯示「輪到你了」，第 2 欄可用。
- **必須不變**：房間與座位。
- **預期 Red**：舊回應後盤面恢復空盤。
- **需求依據**：FR-004、US1-4

#### FE-03 兩種原模式仍可落子

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口破壞原有模式。
- **前置條件**：環境段「瀏覽器」
- **輸入**：各開新頁選「同機雙人」或「人機對戰」，第 1 欄落子；同機再落第 2 欄。
- **觀測通道**：棋盤、模式、玩家及輪替顯示
- **預期輸出**：同機底列第 1、2 欄為不同顏色；人機顯示玩家與電腦席，玩家棋後電腦能合法回應，電腦行棋期間不接收玩家落子。
- **必須不變**：各頁維持選定模式。
- **預期 Red**：選人機後電腦不回應合法落子。
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤視覺與操作

- **類型**：TDD Slice
- **介面／seam**：F1、F2／雙頁棋盤
- **意圖**：防止線上模式失去指定的視覺辨識。
- **前置條件**：Fixture「雙頁已開局」
- **輸入**：小明以鍵盤選第 1 欄，小華以鍵盤選第 2 欄。
- **觀測通道**：兩頁渲染樣式、棋盤與焦點
- **預期輸出**：背景 #0B1630、盤面 #15294B、紅黃棋 #F76472 與 #FFD15C、字體採 system-ui, -apple-system, BlinkMacSystemFont, sans-serif，欄位可聚焦，兩顆棋有座位文字。
- **必須不變**：同一房間及原席位。
- **預期 Red**：紅黃棋顏色相同。
- **需求依據**：FR-018、US1-8

#### NV-01 本機前景雙頁落子同步

- **類型**：NFR 驗證
- **介面／seam**：F2、B3／真 HTTP 與雙頁棋盤
- **意圖**：防止本機無額外延遲時同步超過 2 秒。
- **前置條件**：Fixture「雙頁已開局」，環境段「同步量測」
- **量測步驟**：獨立三局，各送欄序 1,2,1,2,1,2 六手；每手從發送頁收到成功落子回應，到對手頁同時呈現該盤面與新回合為止，以同一單調時基記錄 18 筆時間。
- **觀測通道**：發送方 HTTP 成功事件；對手頁棋盤與回合呈現事件
- **通過門檻**：每筆 ≤2 秒，共 18 筆全部通過。
- **執行時機**：US1 前端 TDD Slice 與 Acceptance Journey 完成後。
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局（開發順序 2）



#### DB-04 Store 同步只續期來訪者

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`members`
- **意圖**：防止同步替未來訪的對手續期。
- **前置條件**：Fixture「Store 一手對局」，無 HTTP context。
- **輸入**：小華用原 tokenHash 與 T0+3s 時鐘呼叫 `sync(roomId, tokenHash, clock)`。
- **觀測通道**：同步回傳；新連線 `members(roomId)`
- **預期輸出**：小華 lastSeenAt=T0+3s。
- **必須不變**：小明 lastSeenAt=T0、兩人原 id 及座位。
- **預期 Red**：小明也被續期到 T0+3s。
- **需求依據**：FR-010、FR-015

#### DB-05 定時評估保存已生效逾時

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止定時評估以處理當下重算已生效勝負。
- **前置條件**：Fixture「Store 一手對局」，無 HTTP context；小明最後在線 T0，小華經 Store sync 最後在線 T0+28s。
- **輸入**：以 T0+58s 的 Clock 直接執行一次 `assessRooms`。
- **觀測通道**：唯讀 `savedGame(roomId)`、`members(roomId)` 首讀
- **預期輸出**：result=timeout、winner=小華。小明 T0+30s 到期時小華距最後在線 2 秒，勝負當時已生效。
- **必須不變**：保存的 (1,1)、game.id、firstMemberId 及未離席成員的最後在線時間。
- **預期 Red**：已保存 result=void。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 過期落子拒絕仍提交裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止落子被拒時一併回滾逾時裁定。
- **前置條件**：Fixture「Store 一手對局」，無 HTTP context；小明 T0，小華透過 Store sync 於 T0+28s 最後在線；為讓小明輪到，T0 由小華再於第 2 欄下第 2 手。
- **輸入**：小明 tokenHash、新 operationId、對應 requestHash、本局 gameId、turn=3、column=1、T0+30s 呼叫 `play`。
- **觀測通道**：命令回傳或拒絕；第一個後續觀測為新連線 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：落子遭拒，已保存 result=timeout、winner=小華。
- **必須不變**：兩手 (1,1)、(2,2)；小明 T0、小華 T0+28s。
- **預期 Red**：已拒絕落子，但首次保存結果仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-07 未到期暫離席離開直接判認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止另一席已到期時把暫離者的主動離房當成返回。
- **前置條件**：Fixture「Store 一手對局」，無 HTTP context；小明 T0、小華透過 Store sync 於 T0+20s 最後在線。
- **輸入**：在 T0+30s 由小華以原 tokenHash、新 operationId 及對應 requestHash 離房。
- **觀測通道**：`leave` 回應；立即由新連線讀 `savedGame(roomId)` 與 `members(roomId)`
- **預期輸出**：成功離席，已保存 result=resignation、winner=小明，小華不再是有效席位。
- **必須不變**：保存棋步 (1,1)；小明 lastSeenAt=T0。
- **預期 Red**：保存 result=timeout 且小華獲勝。
- **需求依據**：FR-008、FR-010、FR-015、US2-1、US2-4

#### DB-08 逾時重播於查收據前仍提交裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止成功收據直接返回而跳過裁定寫入。
- **前置條件**：Fixture「Store 一手對局」，無 HTTP context；小明原第 1 手的完整輸入與成功收據已保存，小華經 Store sync 最後在線 T0+28s。
- **輸入**：T0+30s 以原 `play` 的 roomId、tokenHash、operationId、requestHash、gameId、turn=1、column=1 重新提交。
- **觀測通道**：重播回傳；第一個後續觀測為新連線 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：回原收據；首次讀即為 timeout、小華勝。
- **必須不變**：保存的 (1,1)、game.id、firstMemberId 及未離席成員的最後在線時間。
- **預期 Red**：收據正確但首次已存結果仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-09 Store 同步於門檻首讀即見裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止到期同步回傳裁定卻未提交。
- **前置條件**：Fixture「Store 一手對局」，無 HTTP context；小明 T0、小華經 Store sync 最後在線 T0+28s。
- **輸入**：T0+30s 以小明原 tokenHash 呼叫 `sync`。
- **觀測通道**：同步回傳及新連線 `savedGame(roomId)`、`members(roomId)` 首讀
- **預期輸出**：同步及保存均為 timeout、小華勝。
- **必須不變**：保存的 (1,1)、game.id、firstMemberId 及未離席成員的最後在線時間。
- **預期 Red**：回傳 timeout，保存仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-20 在線時離房判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`；B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止對局離房後對手得不到勝利。
- **前置條件**：Fixture「首手已確認」，兩席仍在 T0。
- **輸入**：小明送新 `{operationId}` 離房及重送；小華在首次唯讀後同步。
- **觀測通道**：回應後立即在新連線讀 `savedGame(roomId)`、`members(roomId)`，首次讀前沒有後續同步或其他請求；其後小華同步
- **預期輸出**：兩次 200、同收據、room=null；保存及小華快照均為 resignation、小華勝、終局不可落子；有效席位只剩小華。
- **必須不變**：既有 (1,1) 與小華 id。
- **預期 Red**：小華同步仍為 playing。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-21 五秒前可下、恰五秒鎖盤

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止離線門檻提早或延後一個時鐘刻度。
- **前置條件**：Fixture「首手已確認」；兩個獨立對局，小華在目標時間以原憑證同步，小明自 T0 未同步。
- **輸入**：小華在 T0+4.999999s、T0+5s 分別以新 operationId、同局 gameId、turnNumber=2、columnNumber=2 落子。
- **觀測通道**：回應後立即在新連線讀 `savedGame(roomId)`、`members(roomId)`，首次讀前沒有後續同步或其他請求；操作前的小華快照
- **預期輸出**：前者快照 playing 且 200、保存 (2,2)；後者快照 paused 且 409 GAME_PAUSED，保存仍恰一手。
- **必須不變**：兩局原第 1 手、原身分與最後在線時間。
- **預期 Red**：恰五秒仍保存第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-22 未到三十秒重啟後返回原位

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟遺失原座位或最後確認棋步。
- **前置條件**：Fixture「首手已確認」；小明 T0、小華 T0+28s 同步。終止 HTTP 服務，保留隔離 MySQL。
- **輸入**：在 T0+29.999999s 以相同資料庫重啟服務，小明用原憑證同步。小美另持同一房碼送加入。
- **觀測通道**：回應與 `members(roomId)`、`savedGame(roomId)`
- **預期輸出**：小明同步 200，room.id/code、youMemberId 為原值，status=playing、canAct=true；小明的 lastSeenAt 更新至 T0+29.999999s。小美未獲准入或原席位。
- **必須不變**：game.id、棋盤、手數 1、下一手 2、小華下一位、result=in_progress。
- **預期 Red**：小明被當成新席或棋盤為空。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-23 到期原身分同步只能讀裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止到期後同步重新開始期限。
- **前置條件**：Fixture「判逾時前對手在線」
- **輸入**：小明於 T0+30s 首次同步，T0+31s 原身分再次同步。
- **觀測通道**：回應後立即在新連線讀 `savedGame(roomId)`、`members(roomId)`，首次讀前沒有後續同步或其他請求；兩次同步
- **預期輸出**：第 1 手、棋局 id、先手、兩人最後在線時間；第二次確認時維持首次的 result 及勝方。
- **必須不變**：小明 lastSeenAt 變為 T0+30s 或 T0+31s。
- **預期 Red**：小明 lastSeenAt 變為 T0+30s 或 T0+31s。
- **需求依據**：FR-010、FR-013、FR-015、US2-4

#### BE-24 已到期席落子拒絕並保存勝負

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 HTTP 拒絕逾時落子後漏掉裁定。
- **前置條件**：Fixture「判逾時前對手在線」；另在 T0 由小華合法下第 2 欄第 2 手，以使小明原本輪到。
- **輸入**：T0+30s 小明送新 operationId、原 gameId、turnNumber=3、columnNumber=1。
- **觀測通道**：回應後立即在新連線讀 `savedGame(roomId)`、`members(roomId)`，首次讀前沒有後續同步或其他請求
- **預期輸出**：403 RECONNECT_EXPIRED，已保存 timeout、小華勝。
- **必須不變**：保存兩手 (1,1)、(2,2)，小明 T0、小華 T0+28s。
- **預期 Red**：拒絕後首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### BE-25 已有生效裁定優先於在線對手落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止勝方在逾期裁定後仍多下一手。
- **前置條件**：Fixture「判逾時前對手在線」
- **輸入**：T0+30s 小華送新 operationId、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即在新連線讀 `savedGame(roomId)`、`members(roomId)`，首次讀前沒有後續同步或其他請求
- **預期輸出**：409 GAME_FINISHED，已保存 timeout、小華勝。
- **必須不變**：保存的 (1,1)、game.id、firstMemberId 及未離席成員的最後在線時間。
- **預期 Red**：200 並保存第 2 手。
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### BE-26 已到期席離房不能改成認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止已到期操作者以離房覆蓋超時終局。
- **前置條件**：Fixture「判逾時前對手在線」
- **輸入**：T0+30s 小明送新 `{operationId}` 離開。
- **觀測通道**：回應後立即在新連線讀 `savedGame(roomId)`、`members(roomId)`，首次讀前沒有後續同步或其他請求
- **預期輸出**：403 RECONNECT_EXPIRED，已保存 timeout、小華勝，小明仍是逾時的原席位。
- **必須不變**：保存的 (1,1)、game.id、firstMemberId 及未離席成員的最後在線時間。
- **預期 Red**：保存 result=resignation。
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### BE-27 在線勝方離房保留先發生的裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止仍具資格的勝方離房覆蓋已生效終局。
- **前置條件**：Fixture「判逾時前對手在線」
- **輸入**：T0+30s 小華送新 `{operationId}` 離開。
- **觀測通道**：回應後立即在新連線讀 `savedGame(roomId)`、`members(roomId)`，首次讀前沒有後續同步或其他請求
- **預期輸出**：200，已保存 timeout、小華勝，小華有效席位釋出。
- **必須不變**：棋步、原棋局識別、小明最後在線 T0。
- **預期 Red**：保存 resignation 且小明勝。
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### BE-28 尚可重連的暫離者離房判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止暫離席藉離房先恢復在線取得逾時勝利。
- **前置條件**：Fixture「判逾時前對手暫離」
- **輸入**：T0+30s 小華送新 `{operationId}` 離開。
- **觀測通道**：回應後立即在新連線讀 `savedGame(roomId)`、`members(roomId)`，首次讀前沒有後續同步或其他請求
- **預期輸出**：200，小華席位釋出，已保存 resignation、小明勝。
- **必須不變**：原棋步及小明最後在線 T0。
- **預期 Red**：保存 timeout 且小華勝。
- **需求依據**：FR-008、FR-010、FR-015、US2-1、US2-4

#### BE-29 一席已到期時對手同步返回獲勝

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止對手合法返回時開放只有一位有資格的棋局。
- **前置條件**：Fixture「判逾時前對手暫離」
- **輸入**：T0+30s 先由到期的小明同步；T0+49.999999s 再由小華用原憑證同步。
- **觀測通道**：每次同步與緊接 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：首筆 200 paused、canAct=false、result=in_progress；小華返回後 200 finished、timeout、小華勝，已保存該終局，小華 lastSeenAt=T0+49.999999s。
- **必須不變**：一手 (1,1) 及小明 lastSeenAt=T0。
- **預期 Red**：小華返回後房間變 playing。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### BE-30 第二席恰到期則作廢

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止第二席恰好到期仍續期而取得勝利。
- **前置條件**：Fixture「判逾時前對手暫離」
- **輸入**：T0+30s 由小明同步看到等待；T0+50s 小華以原憑證同步。
- **觀測通道**：每次同步和緊接的 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：前者為 paused，後者 200 finished、result=void、winnerMemberId=null、canAct=false，已保存相同結果。
- **必須不變**：保存的 (1,1)、game.id、firstMemberId 及未離席成員的最後在線時間。
- **預期 Red**：第二席同步後變成 timeout、小華勝。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-31 停機跨雙期限保留先在場勝方

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止停機使先前生效的勝負改成雙方作廢。
- **前置條件**：Fixture「判逾時前對手在線」；在 T0+28s 最後一次同步完成後立即停止 HTTP 服務，資料庫保留。
- **輸入**：T0+58s 重啟後由小明原憑證首次同步。
- **觀測通道**：回應後立即在新連線讀 `savedGame(roomId)`、`members(roomId)`，首次讀前沒有後續同步或其他請求
- **預期輸出**：200 finished、timeout、小華勝；保存結果一致。小明到期瞬間小華在線。
- **必須不變**：保存的 (1,1)、game.id、firstMemberId 及未離席成員的最後在線時間。
- **預期 Red**：結果改為 void。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-32 到期後重取落子收據仍讀當前裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止已到期席重送成功落子時丟失原收據或恢復權限。
- **前置條件**：Fixture「判逾時前對手在線」；保留小明第 1 手成功回應與原輸入。
- **輸入**：T0+30s 小明以同憑證、operationId、gameId、turnNumber=1、columnNumber=1 重送。
- **觀測通道**：回應後立即在新連線讀 `savedGame(roomId)`、`members(roomId)`，首次讀前沒有後續同步或其他請求
- **預期輸出**：原 HTTP 200 與原 receipt；room 為 finished、canAct=false、messages=[]、timeout、小華勝；保存結果相同。
- **必須不變**：保存的 (1,1)、game.id、firstMemberId 及未離席成員的最後在線時間。
- **預期 Red**：取得 403，或仍回原 playing 快照，或首讀裁定仍未保存。
- **需求依據**：FR-010、FR-013、FR-015、FR-016、US2-4

#### BE-33 合法落子不續在線期限

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止成功落子被算作在線報到。
- **前置條件**：Fixture「首手已確認」；小明、小華最後在線皆 T0。
- **輸入**：T0+4s 小華送第 2 手第 2 欄，gameId 原值、新 operationId。
- **觀測通道**：回應後立即在新連線讀 `savedGame(roomId)`、`members(roomId)`，首次讀前沒有後續同步或其他請求
- **預期輸出**：200，確認第 2 手。
- **必須不變**：兩個 lastSeenAt 仍為 T0。
- **預期 Red**：小華 lastSeenAt 改為 T0+4s。
- **需求依據**：FR-010、FR-015

#### FE-05 斷線後原頁返回或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2、B3／雙頁對局及重整
- **意圖**：防止原頁續局或逾時後顯示錯誤狀態。
- **前置條件**：Fixture「雙頁已開局」，環境段「時間」；三個獨立對局。
- **輸入**：
  1. 小明選第 1 欄並等兩頁確認第 1 手。
  2. 隔離小華連線，讓其實際最後確認時間滿 5 秒，小明繼續同步。
  3. 第一局於小華最後在線後 29 秒還原連線並重整其原分頁。第二局讓小明在線至小華滿 30 秒，然後重整小華原分頁。第三局在小華滿 30 秒前也隔離小明，讓兩席過各自期限，並確保小華到期瞬間小明已暫離。
- **觀測通道**：兩頁的棋盤、房碼、席位、回合、等待文字及欄控制
- **預期輸出**：
  1. 同一個底列棋子且手數 1，輪到小華。
  2. 小明看到「等待重連」，原盤保留，各欄停用。
  3. 第一局小華回到原房原席，兩頁仍有該手、輪到小華。第二局兩頁均顯示「小明獲勝。對手重連已逾時」並鎖盤。第三局恢復連線查看原房，兩頁均顯示「對局作廢。雙方重連均已逾時」並鎖盤。
- **必須不變**：三局原房與第一手在暫停、返回或終局後仍可見。
- **預期 Red**：第一局重整變空盤，或第二局逾時頁重新開放落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-06 對局離房提示並鎖盤

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離開房間
- **意圖**：防止離房後留在房內的玩家仍可落子。
- **前置條件**：Fixture「雙頁已開局」
- **輸入**：小明先落第 1 欄，按「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：離房確認及小華原頁
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**：第 1 手仍在第 1 欄底列。
- **預期 Red**：小華仍看到可落子的棋盤。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）



#### BE-34 房內聊天依確認順序復原

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止保存訊息重啟後遺失順序或發訊者。
- **前置條件**：Fixture「首手已確認」；業務時鐘固定 T0。
- **輸入**：小明送 `{operationId, messageText:"你好"}`，小華再送 `{operationId, messageText:"將軍"}`；保留原資料庫重啟 HTTP，各用本人憑證 GET。
- **觀測通道**：POST 收據、GET 回應及 `savedGame(roomId)`
- **預期輸出**：兩次發訊 200，雙方 GET 均為 200；序號 1 小明「你好」、2 小華「將軍」，senderMemberId 對應原席位；兩方陣列同序同值。
- **必須不變**：棋步 (1,1)、原棋局、回合與結果。
- **預期 Red**：重啟後訊息少一筆或順序顛倒。
- **需求依據**：FR-012、FR-015、SC-004、SC-005、US3-1

#### BE-35 相同訊息命令併送只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送同一操作分配第二個訊息序號。
- **前置條件**：Fixture「首手已確認」
- **輸入**：小明同時送兩筆相同 `{operationId, messageText:"你好"}`；再以同一 operationId 改送「再見」。
- **觀測通道**：三筆 POST 回應、雙方 GET 與 `savedGame(roomId)`
- **預期輸出**：前兩筆 200 且 receipt 相同，GET 恰一筆序號 1、小明、「你好」；改送 409 OPERATION_CONFLICT。
- **必須不變**：棋步 (1,1)、回合與結果。
- **預期 Red**：GET 出現第二筆。
- **需求依據**：FR-012、FR-016、SC-005

#### BE-36 訪客 GET 不取得房內訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外身分經 GET 取得房內訊息。
- **前置條件**：Fixture「兩則訊息」；小美只有房碼及房間識別。
- **輸入**：小美以自己憑證用 GET 存取此房 messages，無 body。
- **觀測通道**：小美 HTTP 回應；小華再唯讀 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；整份回應不含「你好」或「將軍」，無房內清單或收據。
- **必須不變**：小華仍讀回相同兩則訊息。
- **預期 Red**：小美得到 200 或回應含房內訊息。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-37 訪客 POST 不取得房內訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外身分經 POST 取得房內訊息。
- **前置條件**：Fixture「兩則訊息」；小美只有房碼及房間識別。
- **輸入**：小美以自己憑證用 POST 存取此房 messages，body 為 `{operationId, messageText:"小美"}`。
- **觀測通道**：小美 HTTP 回應；小華再唯讀 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；整份回應不含「你好」或「將軍」，無房內清單或收據。
- **必須不變**：小華仍讀回相同兩則訊息。
- **預期 Red**：小美得到 200 或回應含房內訊息。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-38 純空白訊息拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止兩個半形空格被保存成有效訊息。
- **前置條件**：Fixture「兩則訊息」。
- **輸入**：小明以新 operationId 送 messageText 為兩個半形空格。
- **觀測通道**：POST 回應；小華 GET 與 `savedGame(roomId)`。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：原兩則訊息同序同值、原棋步、回合與結果。
- **預期 Red**：GET 新增第 3 筆。
- **需求依據**：FR-013、US3-2

#### BE-39 超過 100 碼位拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止101 個「好」被保存成有效訊息。
- **前置條件**：Fixture「兩則訊息」。
- **輸入**：小明以新 operationId 送 messageText 為101 個「好」。
- **觀測通道**：POST 回應；小華 GET 與 `savedGame(roomId)`。
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：原兩則訊息同序同值、原棋步、回合與結果。
- **預期 Red**：GET 新增第 3 筆。
- **需求依據**：FR-013、US3-2

#### BE-40 恰好 100 個 Unicode 碼位可送出

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止以 UTF-16 單元錯判 100 碼位超長。
- **前置條件**：Fixture「首手已確認」
- **輸入**：小明以新 operationId 送出 100 個「😀」。
- **觀測通道**：POST 回應；小華 GET。
- **預期輸出**：200，訊息序號 1，messageText 等於原本 100 個「😀」，發送者小明。
- **必須不變**：原棋步、回合、結果由回應快照確認。
- **預期 Red**：400 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013

#### BE-41 過期成員不能讀取聊天清單

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期者取得原房聊天列表。
- **前置條件**：Fixture「判逾時前對手在線」；T0 小明先成功傳送「你好」。
- **輸入**：T0+30s 小明用原憑證 GET；小華再用自己的原憑證 GET。
- **觀測通道**：兩筆 GET 回應及 `members(roomId)`
- **預期輸出**：小明 403 ROOM_FORBIDDEN、整份回應不含「你好」；小華 200、仍看得到序號 1。
- **必須不變**：小明的 lastSeenAt=T0、小華 T0+28s。
- **預期 Red**：小明收到 200 且附聊天內容。
- **需求依據**：FR-010、FR-013、SC-005、US3-2

#### BE-42 同步對已到期原席遮蔽訊息

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`；B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期同步回應洩露既有聊天。
- **前置條件**：Fixture「判逾時前對手在線」；T0 小明先成功傳送「你好」。
- **輸入**：T0+30s 小明原憑證首次同步。
- **觀測通道**：同步回應；先讀 `savedGame(roomId)`、`members(roomId)`，不先同步；再以有權席 GET 訊息
- **預期輸出**：200，room 快照為 finished、game.result=timeout、canAct=false、messages=[]；小華仍能讀到「你好」。
- **必須不變**：原棋步 (1,1) 與兩人最後在線時間。
- **預期 Red**：到期者快照內仍有「你好」。
- **需求依據**：FR-010、FR-013、FR-015、US3-2

#### BE-43 逾期新訊息拒絕並保存裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止拒絕逾時發訊時一併漏存已生效裁定。
- **前置條件**：Fixture「判逾時前對手在線」；T0 已有小華送出的「你好」。
- **輸入**：T0+30s 小明用原憑證送新 `{operationId, messageText:"再見"}`。
- **觀測通道**：POST 回應；先讀 `savedGame(roomId)`、`members(roomId)`，不先同步；再以有權席 GET 訊息
- **預期輸出**：403 RECONNECT_EXPIRED；首次唯讀得 timeout、小華勝；小華 GET 仍恰一則「你好」。
- **必須不變**：棋步 (1,1)；小明 T0、小華 T0+28s。
- **預期 Red**：拒絕正常，但首次保存結果仍是 in_progress。
- **需求依據**：FR-010、FR-013、FR-015、US3-2

#### BE-44 尚可重連者發訊不視為返回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止暫離者成功發訊使對局恢復或使本人取得逾時勝利。
- **前置條件**：Fixture「判逾時前對手暫離」
- **輸入**：T0+30s 小華以原憑證送 `{operationId, messageText:"等等"}`。
- **觀測通道**：POST 回應；先讀 `savedGame(roomId)`、`members(roomId)`，不先同步；再以有權席 GET 訊息
- **預期輸出**：200 且有一則「等等」，room.status=paused、room.game.result=in_progress；首讀保存結果仍 in_progress。
- **必須不變**：既有棋步、下一行棋者及雙方最後在線 T0、T0+20s。
- **預期 Red**：小華 lastSeenAt 變為 T0+30s，或房間已終局且小華勝。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-45 成功發訊不更新在線時間

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法發訊延長在線期限。
- **前置條件**：Fixture「首手已確認」
- **輸入**：T0+4s 小明送新 `{operationId, messageText:"你好"}`。
- **觀測通道**：POST 回應；先讀 `savedGame(roomId)`、`members(roomId)`，不先同步；再以有權席 GET 訊息
- **預期輸出**：200，GET 恰一筆訊息。
- **必須不變**：兩席 lastSeenAt 仍為 T0，棋步與結果相同。
- **預期 Red**：小明 lastSeenAt 改為 T0+4s。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-46 過期發訊重播僅保留本人收據

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`；`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重取本人訊息收據時重寫訊息或洩露房內清單。
- **前置條件**：Fixture「判逾時前對手在線」；T0 小明送「你好」，小華再送「將軍」；保存小明原收據。
- **輸入**：T0+30s 小明以原憑證及原 `{operationId, messageText:"你好"}` 重送。
- **觀測通道**：重播回應；先讀 `savedGame(roomId)`、`members(roomId)`，不先同步；再以有權席 GET 訊息
- **預期輸出**：原 HTTP 200、receipt 完整相同（僅其原訊息及原序號），room.status=finished、canAct=false、messages=[]，room.game.result=timeout、小華勝，首次唯讀與回應一致。
- **必須不變**：小華 GET 恰原兩則同序，原棋步及最後在線時間相同。
- **預期 Red**：直接 403、room 洩露「將軍」、保存裁定缺失或出現第 3 筆。
- **需求依據**：FR-010、FR-013、FR-015、FR-016、US3-2

#### BE-47 在線對手發訊當次保留自然逾時

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法發訊成功卻延後已生效的裁定。
- **前置條件**：Fixture「判逾時前對手在線」。
- **輸入**：T0+30s 小華送新 `{operationId, messageText:"你好"}`。
- **觀測通道**：POST 回應；首讀 `savedGame(roomId)`、`members(roomId)`；小華 GET
- **預期輸出**：200，收據有小華的「你好」、room 為 finished、timeout、小華勝；首讀保存同一勝負，GET 恰一筆。
- **必須不變**：棋步 (1,1)；兩人最後在線時間不變。
- **預期 Red**：訊息成功但首讀結果仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-015

#### FE-07 雙頁聊天與重整保留雙訊息

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／兩位玩家與房外訪客畫面
- **意圖**：防止原頁重整後聊天順序不同或訪客看見同房訊息。
- **前置條件**：Fixture「雙頁已開局」，小美使用第三個獨立瀏覽情境。
- **輸入**：
  1. 小明先落第 1 欄，再在聊天傳送「你好」。
  2. 小華看見首筆後傳送「將軍」。
  3. 小華在期限內重整原頁。小美輸入同房房碼嘗試加入，且不提供兩席的憑證。
- **觀測通道**：兩個房內頁面與房外頁面上的聊天列、棋盤、手數與行棋者
- **預期輸出**：
  1. 雙頁第一筆為小明「你好」，都顯示第 1 手及小華回合。
  2. 兩頁追加小華「將軍」，順序一致。
  3. 原頁仍依同序顯示兩筆並保留同一棋局、小華席、下一手。小美看不到任何同房訊息。
- **必須不變**：聊天過程與重整後同一顆棋、手數 1、仍輪到小華。
- **預期 Red**：重整後顛倒兩筆，或房外看到「你好」。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-08 訊息中的標記是純文字

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止聊天將標記當成 HTML 元素。
- **前置條件**：Fixture「雙頁已開局」。
- **輸入**：小明送出 `<b>將軍</b>`。
- **觀測通道**：兩頁的聊天文字、該列渲染節點及遊戲狀態
- **預期輸出**：訊息顯示文字 `<b>將軍</b>`，無由這段訊息建立的 b 元素，發訊者小明。
- **必須不變**：空盤、手數 0、輪到小明。
- **預期 Red**：只顯示加粗的「將軍」。
- **需求依據**：FR-012、FR-014、US3-3

#### FE-09 聊天室顯示具體輸入錯誤

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止無效訊息送出時清掉草稿。
- **前置條件**：Fixture「雙頁有兩則訊息」。
- **輸入**：分別在獨立房間送出兩個半形空格及 101 個「好」。
- **觀測通道**：發送頁草稿、聊天清單及輸入區提示
- **預期輸出**：純空白顯示「請輸入訊息」；101 字顯示「訊息最多 100 字」。
- **必須不變**：輸入保留原草稿，兩頁仍是原兩則同序。
- **預期 Red**：提示出現但草稿清空。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙頁 2 秒內顯示確認棋步及新回合 | NFR 驗證 | NV-01 | 真 HTTP、輪詢與畫面端共同決定延遲，18 次逐筆使用 2 秒硬上限。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| NFR-001 | US1 | NV-01 |
| SC-002 | US1 | NV-01 |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-02、BE-03、BE-18 |
| FR-003 | US1 | BE-04、FE-01 |
| FR-004 | US1 | BE-05、BE-06、BE-07、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-05、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13、DB-06、BE-21、BE-24、BE-25 |
| FR-006 | US1 | BE-13、BE-14、BE-15、BE-16、FE-01 |
| FR-007 | US1 | BE-17、BE-18 |
| FR-008 | US2 | DB-07、BE-20、BE-26、BE-27、BE-28、FE-06 |
| FR-009 | US2 | BE-21、BE-29、FE-05 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、FE-05、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47 |
| FR-011 | US1、US2、US3 | BE-19、BE-22、BE-31、FE-05、FE-07 |
| FR-012 | US3 | BE-34、BE-35、BE-40、BE-44、BE-45、BE-47、FE-07、FE-08 |
| FR-013 | US2、US3 | BE-23、BE-32、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-46、FE-07、FE-09 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-01、BE-05、BE-06、BE-13、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、BE-20、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、FE-05、BE-34、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、FE-07 |
| FR-016 | US1、US2、US3 | BE-01、BE-03、BE-04、BE-07、BE-17、BE-19、DB-08、BE-20、BE-32、BE-35、BE-36、BE-37、BE-46 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| SC-001 | US1 | FE-01 |
| SC-003 | US1 | BE-07 |
| SC-004 | US2、US3 | BE-22、FE-05、BE-34、FE-07 |
| SC-005 | US3 | BE-34、BE-35、BE-36、BE-37、BE-41、FE-07 |

- FR-017、FR-018、FR-014、NFR-001、SC-002 由畫面或量測驗證。API 不提供對應渲染或實際視覺更新時間。
- SC-003 與 FR-016 的併發、版本鎖定、原收據由後端驗證，雙頁案例核對合約最終呈現。FR-005 的非法輸入走公開 API，瀏覽器會阻擋正常使用者送出其中多項輸入。
- 跨故事 FR-015 以棋局、席位及訊息重啟讀回案例合併取證。FR-016 的每個操作家族有原席位、無權限、重播或競爭案例，具體證據依上表與 Seams。

## 風險與未涵蓋

- **HTTP 裁定歸因**。`OnlineTestEnvironment.startHttp()` 使用 `online` profile，會帶到 `OnlinePresenceScheduler` 宣告的每秒評估候選。`advance` 能控制業務時點，無證據可關閉、暫停或觀察該排程的交易順序。HTTP 回應後首讀可以抓到當下仍未提交，以及線上契約錯誤。排程若在首讀前補登，仍可能掩蓋 HTTP 命令漏寫。直到取得排程隔離或可辨識提交者的事件，HTTP 的逐端點寫入歸因未涵蓋。
- **直接 Store 案例的證據界線**。DB-09、DB-06、DB-08、DB-07、DB-05 規劃使用沒有啟動任何 Spring／HTTP context 的 MySQL 容器及公開 Store 命令，指定同一原席 tokenHash、請求摘要、棋局與生效時點，以另一條連線首次唯讀。實作時須核對各命令確實保有該角色的房內授權、收據比對、期限評估及房內交易。參考摘錄給的是宣告，沒有提供命令本體。若 Store 只保存上層已算出的結果，該案只能證明其公開寫入效果，HTTP 端到端的提交者仍無法確定。
- **發訊與受限快照**。參考 Service、Store 未提供相同授權、發訊及裁定交易的公開下層入口。保留真 HTTP 發訊、查詢、重播和獨立唯讀棋局觀測。GET 訊息只證明有權視角仍見預期訊息，不用它推定哪個操作保存了棋局裁定。重播收據可證明可取回的原操作結果。未取得唯讀收據介面，無法分辨內部重寫成同值的收據。
- **離席時間證據**。`members(roomId)` 實作只列有效席位，成功離房後讀不到離席者自己的 lastSeenAt。剩餘者時間與保存勝負可驗證，暫離者被錯當成返回並因此改判也會失敗。若錯誤只更新已離席者的時間而勝負恰相同，現有公開讀取無法發現。
- **定時接線與回滾**。`OnlinePresenceScheduler` 的外部排程啟動、注入時鐘及可控故障點未查證。直接 `assessRooms` 可驗邏輯及保存。正式排程被漏註冊、某房中途交易失敗後由下一輪正確恢復，需有可驗證的啟動及故障控制才可獨立取證。
- **相同生效時點的先後**。以明確完成的準備事件及固定時鐘安排邊界。HTTP 重啟過程中排程可先完成裁定，重啟案例證明結果與恢復，無法證明首次同步是提交者。相同請求併送案例驗證唯一可見結果，未規定特定交易先取得鎖。
- **既有模式與同步量測範圍**。既有人機策略的完整規格和可執行既有應用未提供，覆蓋模式可進入、合法落子與電腦回應。兩秒量測限定本機兩個前景頁及真後端，未涵蓋廣域網路、背景頁和瀏覽器節流。
