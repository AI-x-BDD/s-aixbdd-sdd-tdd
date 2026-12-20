# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[spec.md](spec.md)、[plan.md](plan.md)、[techstack.md](techstack.md)、[research.md](research.md)、[OpenAPI](contracts/openapi.yaml)、[資料模型](data/data-model.dbml) 與 [UI 規劃](ui/plan.md)。
- **不納入**：
  - spec.md 的對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。首版範疇未包含這些功能。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房間、座位、開局與落子的共同前提 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已有座位與已確認棋步，驗證期限與原位恢復 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 共享房與棋局，使用 US2 的原位恢復與期限控制驗證聊天 |

- US2 驗證棋局與身份的續接，含訊息的完整 SC-004 由 US3 補足。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5，§4、§5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2，§4、§5 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3，§4、§5 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4，§4、§5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml → createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml → playMove、Move、GameSnapshot | US1 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml → syncRoom、leaveRoom、RoomSnapshot | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml → sendMessage、listMessages、Message | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml → d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml → d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml → d3_presence | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml → d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5／Spring Boot Test，領域公開 API、真 HTTP、Testcontainers MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Chromium 雙頁與真 HTTP；針對畫面時序控制回應交付 | `npm --prefix connect-four/frontend run test:e2e` |

測試命令及工具取自 research.md §4。隔離根只有摘錄及規劃，各 seam 最早在下列首個案例實作時可用。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 最早可用 | 能抓到 | 抓不到 |
| ---- | ---- | ---- | ---- | ---- |
| `OnlineRoomStore.registerRoom`、`members` | D1 | DB-01 | 收據重播與席位保存 | HTTP 授權與格式 |
| `OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame` | D2 | DB-02 | 已提交棋步及局況讀回 | HTTP 路由、領域勝負判定 |
| `OnlineRoomStore.play`、`leave`、`sync`、`assessRooms` ＋ SELECT 讀取 `members`、`savedGame`、`moves` | D1、D2、D3、B3 | US2 DB-03 起 | 單一命令或定時評估的交易結果、有無續期 | HTTP 接線、實際定時排程的註冊；讀方法只取證 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1、D2 | BE-01 至 BE-07 各自建置 | 房碼、權限、最後一席、唯一開局及收據 | 按鈕呈現 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D1、D2、D3 | BE-08 | 合法行棋、拒絕、收據與盤面保存 | 對手顯示時間 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | US1 BE-06、BE-13 起 | 會員檢查、已提交狀態、期限與退出 | sync 會寫入，不能當命令效果的首次唯讀證據 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D1、D2、D3、D4 | US3 DB-08 起 | 純文字、字數、收據、排序及耐久性；GET 只讀訊息 | GET 看不到棋局或期限；未有公開聊天 Store 宣告 |
| 線上入房、準備、落子、同步及結果畫面 | F1、F2 | FE-01 | 雙頁接線、回合與終局、回應排序 | 精確交易寫入者 |
| 同機雙人／人機模式、等待重連及原頁重整、聊天室 | F1、F3、F4 | 對應首個 FE 案 | 既有入口、身分復原、提示與文字節點 | 精確時間邊界與資料庫鎖 |

**受干擾操作的比較。** 依 research.md §2–4、OpenAPI 全域規則與各操作、plan.md B3，前景同步與定時評估都能掩蓋期限命令漏寫。DB-03～DB-07 以直接建構的 Store、相同 tokenHash／輪次／Clock 或 Instant、真交易及首次 SELECT 分別歸因於定時評估、落子、離開、同步。無 HTTP 應用及排程的 Store 環境依 research.md §3 的 Connections 建構入口建立。Service.play／leave／sync 保留授權參數，其依賴的啟動接線與排程隔離未證實。OnlineRoom.play／resign／evaluate／checkIn／finish、Store.addMove／createGame 只能比較部分效果，無法同時證明同一授權與已提交裁定。Store.assessRooms 能評估期限，但不能代表玩家的落子、認輸或同步續期。成功回應中的收據只證明原操作；有命令競爭時，以同一初始狀態與首次獨立讀取為準。HTTP 體驗及實際授權保留於 BE、FE 案例。

**各角色的期限前提。** A 恰好到期、B 在線時，A 的新命令應拒絕且保存 B 逾時勝；B 處於應落子方時，落子仍不應改掉逾時勝；B 離房不得改為認輸。A 到期、B 暫離且在期限內時，A 的返回只能讀等待，B 的同步能結束等待；B 的非同步命令無法把 B 變成在線，若 B 另有資格離房，可依 leave 明文認輸。兩人都到期時為作廢。已提交的終局須保存，不受晚來命令或回應影響。按 [合約全域規則](contracts/openapi.yaml) 驗證時，錯誤回應與裁定保存可同時成立。

**其他可寫入者。** 准入、準備、離房、落子、聊天以新房及獨立參與者限制寫入順序，刻意競爭時只送指定請求，等指定的請求完成後首次唯讀。FE-02 明確送達新版後才交付保留的舊回應，於下一次輪詢交付前讀畫面。只讀結果的 Store 方法、GET 訊息、DOM 與原回應各保留其觀察範圍。

## 測試資料與環境

### 環境

- **資料庫**：每案使用新隔離 MySQL 8.4，先套用應用遷移。重啟案例保留同一資料庫，僅停啟 HTTP。後端直連取證遵循 research.md §3，無背景寫入者時才用於命令歸因。
- **時間**：確定性案例以 UTC 的 2026-12-13 00:00:00 為 T0。除期限案外，對局操作固定在 T0；期限案依指明時點前進。Store 案不啟動 HTTP／排程及瀏覽器；HTTP 期限案例保留執行環境原有排程，首讀前不另發同步。前景輪詢只在雙頁驗收啟用，需精準安排時按案控制請求交付。依 research.md §3–4。
- **先手**：固定小明先手，先手分支案另指定小華。小明、小華的紅黃座位從各自加入回應取得。用戶端測試埠 5194，服務測試埠 8194；實時間驗收不使用凍結時鐘。
- **識別**：小明、小華、小美使用獨立分頁憑證／BrowserContext。HTTP 以各席位原 Bearer 送出；生成的房、席、棋局識別及房碼取成功回應。新命令用測試端新 UUID 為 operationId；同一操作重送保留全部參數及同 UUID。直連以相同憑證所對應的 tokenHash 及請求摘要呼叫已宣告的 Store 方法。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 小明房 | 小明及固定提案碼 CF101 | T0 以 registerRoom 登記小明、房碼 CF101、新提案識別與新操作識別 | US1 DB-01 後 |
| Store 一手盤 | 小明先手，第 1 欄一棋，小華下一手，末次在線均為 T0 | Store 小明房，以 addMember(roomId, 小華的會員識別, 小華, 空席, 原 tokenHash, T0) 補位，createGame 指定新局及小明先手，addMove 傳第 1 手第 1 欄。需要輪到小明的個別子案省略最後 addMove | US1 DB-02 後 |
| HTTP 小明房 | 原房碼與小明席位 | 小明以新 operationId、nickname=小明呼叫 POST /api/online/rooms | US1 BE-01 後 |
| HTTP 雙席房 | 同房小明、小華 | HTTP 小明房，小華以新 operationId、nickname=小華、原房碼呼叫 POST /api/online/rooms/join | US1 BE-02 後 |
| HTTP 空盤 | 兩席就緒、小明先手、手數 0 | HTTP 雙席房，兩位各以新 operationId 呼叫 POST /api/online/rooms/{roomId}/ready | US1 BE-07 後 |
| HTTP 一手盤 | 第 1 欄底列一棋、小華下一手 | HTTP 空盤，小明以原 gameId、turnNumber=1、columnNumber=1、新 operationId 呼叫 POST /api/online/rooms/{roomId}/moves | US1 BE-08 後 |
| 雙頁空盤 | 兩個前景頁、同房、小明先手 | 從兩個新頁執行 FE-01 的輸入步驟 1 至 3 | US1 FE-01 後 |
| Store 小華仍在線 | 小明最後在線 T0，小華 T0+28 秒，固定第 2 手待小華 | Store 一手盤；T0+28 秒僅小華以原 tokenHash 呼叫 Store.sync(roomId, tokenHash, Clock) | US2 DB-03 後 |
| HTTP 小華仍在線 | 小明最後在線 T0，小華 T0+28 秒 | HTTP 一手盤；T0+28 秒僅由小華 POST /api/online/rooms/{roomId}/sync | US2 BE-17 後 |
| HTTP 小華暫離 | 小明最後在線 T0，小華 T0+10 秒 | HTTP 一手盤；T0+10 秒由小華 POST /api/online/rooms/{roomId}/sync | US2 BE-17 後 |
| HTTP 雙訊息 | 一手盤與兩筆訊息 | HTTP 一手盤，小明 POST /api/online/rooms/{roomId}/messages 送「你好」，小華同端點送「收到」，各用新 operationId | US3 DB-08 後 |

**欄序與落點。** 欄 1～7 由左至右，列 1～6 由底至頂。以下各序從空盤逐手按重力重播，前綴沒有終局。兩條斜向欄序分別在第 15 手及第 16 手首次連四。最後兩組均填滿 42 格。

- 上斜：6,6,4,5,6,7,5,4,7,6,7,1,3,1,7。
- 下斜：3,7,2,3,4,3,6,5,2,7,6,4,3,3,2,2。
- 滿盤連四：5,3,7,1,5,5,7,4,5,5,6,6,4,5,3,3,2,3,3,4,6,3,4,4,6,4,1,2,2,1,6,7,1,1,2,2,1,7,2,7,7,6。
- 滿盤無四：4,5,2,1,6,4,5,3,4,5,4,2,6,6,6,6,2,7,1,6,4,1,2,3,3,4,2,2,1,7,7,5,7,3,1,5,1,7,5,3,3,7。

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

- 「相同」「等於」「維持」為精確值比較；時間精確至資料模型的微秒。比較盤面時逐格比較 6 列 × 7 欄，棋步比對順序、手數、欄及適用的列、色。
- 「只有」「恰好」按指定基數與內容比對；訊息清單逐筆按 sequenceNumber 比對暱稱與原字串。UUID／房碼引用建立時回應。如為排定兩個合法競爭者之一，比對結果集合與回應關聯。
- 「不含」在指定回應或 DOM 全域搜尋相關值；沒有指定原文的提示僅比對可見且可理解的原因；指定引號文案使用 UI 規劃。數值門檻含等號。

### US1 與朋友從建房玩到終局

#### DB-01 建房收據重播

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止同一建房輸入重送多分一個有效席位
- **前置條件**：環境「資料庫」「時間」「識別」
- **輸入**：以小明暱稱及 T0 呼叫 registerRoom，原憑證、摘要、operationId 相同，第二次提案用不同房與會員 UUID、房碼 CF102，首次房碼 CF101
- **觀測通道**：兩次 Admission 及 members(兩次各提案的房識別)
- **預期輸出**：兩次取得首次的 Admission 房與會員；首次房 members 只有小明，第二提案房 members 為空
- **必須不變**：首次取得的席位、暱稱及其 lastSeenAt 為 T0
- **預期 Red**：第二次返回第二提案房且可讀到另一席小明
- **需求依據**：FR-015、FR-016

#### DB-02 已提交棋步可獨立讀回

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、addMove、moves、savedGame
- **意圖**：防止已確認棋步只存在寫入連線
- **前置條件**：Fixture「Store 小明房」；以 addMember 傳小華識別、暱稱小華及空席、本人 tokenHash 與 T0，再透過 createGame 指定新的棋局識別、小明為先手與 T0
- **輸入**：以 addMove 寫入該棋局第 1 手第 7 欄
- **觀測通道**：在新連線讀 members、moves、savedGame
- **預期輸出**：棋步有且只有第 1 手第 7 欄；兩種讀法同一棋步，members 讀得小明及小華
- **必須不變**：同一棋局識別、先手小明、in_progress、勝方空
- **預期 Red**：addMove 完成但另一連線讀到零手
- **需求依據**：FR-005、FR-015

#### BE-01 建房取得房碼

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建房漏分配原席位
- **前置條件**：環境「資料庫」「識別」
- **輸入**：小明送 nickname=小明、新 operationId
- **觀測通道**：201 回應
- **預期輸出**：room.code 非空，room.status=waiting，單一 member 暱稱小明且等於 youMemberId，game 為 null
- **必須不變**：無，原先沒有房
- **預期 Red**：201 的 members 為空
- **需求依據**：FR-001、US1-1

#### BE-02 以房碼加入空席並重送

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止加入重送多占一席
- **前置條件**：Fixture「HTTP 小明房」
- **輸入**：小華送 nickname=小華、該房 code、新 operationId，並重送同一請求
- **觀測通道**：兩份 201 及 Store.members
- **預期輸出**：房間同一識別、兩個唯一有效席位；小華兩次 memberId 及 receipt 相同
- **必須不變**：房碼、小明的席位、暱稱
- **預期 Red**：第二次分配不同 memberId
- **需求依據**：FR-001、FR-002、FR-016、US1-1

#### BE-03 最後空席競爭

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止同房並行加入突破兩席
- **前置條件**：Fixture「HTTP 小明房」
- **輸入**：小華及小美同時各送本人暱稱、相同 room.code、各新 operationId；再用另一人新識別嘗試加入同房
- **觀測通道**：競爭回應、再加入回應、Store.members
- **預期輸出**：恰一個 201；另一個及事後加入都為 409 ROOM_FULL；席位是小明加成功者
- **必須不變**：小明的有效席位與房碼
- **預期 Red**：兩份 201 或同房出現第三個有效席位
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 不存在的房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止陌生房碼被當成有效邀請
- **前置條件**：環境「資料庫」「識別」
- **輸入**：小美送 code=CF404、nickname=小美、新 operationId
- **觀測通道**：錯誤回應
- **預期輸出**：404 ROOM_NOT_FOUND，回應不含房內內容
- **必須不變**：無，庫中沒有可讀的既有房
- **預期 Red**：201 並出現小美席位
- **需求依據**：FR-002、US1-2

#### BE-05 單席準備仍待另一席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止一位就能開局
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小明送新 operationId
- **觀測通道**：200 房快照、Store.savedGame
- **預期輸出**：小明 ready=true，小華 ready=false，room.status=waiting，game=null，無已保存棋局
- **必須不變**：同房、同雙席
- **預期 Red**：單次準備後 game 非空
- **需求依據**：FR-003、US1-3

#### BE-06 原身分同步讀取快照

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同步回傳非當前的房或席位
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小明、小華各以原憑證同步同一 roomId；另以小美原憑證同步同一 roomId
- **觀測通道**：同步回應
- **預期輸出**：小明與小華各 200、同房碼、同雙席、各自 youMemberId；小美 403 ROOM_FORBIDDEN 且無房內資料
- **必須不變**：盤為空的等候狀態、原席位
- **預期 Red**：小美取得房快照
- **需求依據**：FR-004、FR-015、FR-016

#### BE-07 雙席同時準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止第二席生效或重送時額外開局
- **前置條件**：Fixture「HTTP 雙席房」；各用全新專案環境，先手來源分別指定小明及小華
- **輸入**：雙方同時各送新 operationId；雙方各重送其原請求；已開局後各送新的準備 operationId
- **觀測通道**：成功回應、兩席同步、Store.savedGame
- **預期輸出**：雙席最終 playing 且恰一個同棋局識別，6×7 全 null，moveCount=0、turnNumber=1、firstMemberId=currentMemberId=該案指定先手；成功重播各得原 receipt
- **必須不變**：同房、同雙席；開局後棋局識別不變
- **預期 Red**：第二次收到不同 game.id，或兩回先手來源設定都得到小明
- **需求依據**：FR-003、FR-016、US1-3

#### BE-08 合法落子遵守重力與換手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法棋子落在錯列
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明第 1 手第 7 欄，小華第 2 手第 7 欄，小明第 3 手第 1 欄，各用新 operationId 與原 gameId
- **觀測通道**：三次回應及兩席同步
- **預期輸出**：各 200；依次落第 1、2、1 底列，手數為 1、2、3，回合依次為小華、小明、小華；最終兩份同步盤相同
- **必須不變**：同棋局，已提交的先前棋子不移位
- **預期 Red**：第 2 手仍落底列，覆蓋第 1 手
- **需求依據**：FR-004、FR-005、US1-4

#### BE-09 同一手並行重送只生效一次

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止同操作重複加棋或換手
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明以相同 gameId、turnNumber=1、columnNumber=1、operationId 發送兩份並行請求；再重送一次
- **觀測通道**：各回應、首次 Store.moves、雙席快照
- **預期輸出**：各 200，同一 receipt.move；恰一棋在第 1 欄底列，moveCount=1、currentMemberId=小華、turnNumber=2
- **必須不變**：原棋局、先手及 in_progress
- **預期 Red**：盤上多一棋或後續收據記載另一手
- **需求依據**：FR-004、FR-016、SC-003

#### BE-10 不合棋局條件的落子完整拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止不符合行棋條件的命令寫入棋盤
- **前置條件**：Fixture「HTTP 一手盤」；滿欄子案另由空盤交替在第 3 欄下 6 手；未開局子案用雙席房；終局子案由空盤交替下 1、2、1、2、1、2、1
- **輸入**：每組新房與 operationId。順序為小明第 2 手第 2 欄、小華第 1 手第 2 欄、小華用別房真 gameId 第 2 手第 2 欄、小華第 2 手第 0 或 8 欄、滿欄案小明第 7 手第 3 欄、未開局案小明第 1 手第 1 欄、終局案小華第 8 手第 2 欄、訪客小美第 2 手第 2 欄
- **觀測通道**：原回應、Store.moves、savedGame 首讀
- **預期輸出**：依序為 409 WRONG_TURN、409 STALE_TURN、409 STALE_TURN、400 INVALID_COLUMN、409 COLUMN_FULL、409 GAME_UNAVAILABLE、409 GAME_FINISHED、403 ROOM_FORBIDDEN；失敗案不新增棋步
- **必須不變**：已保存棋步、已確認盤面與結果維持；時間固定 T0
- **預期 Red**：回正確錯誤但保存的棋步多一筆
- **需求依據**：FR-005、FR-016、US1-5

#### BE-11 各方向連四確認勝方

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法連四漏判
- **前置條件**：Fixture「HTTP 空盤」；每組欄序先落除末手外的各手
- **輸入**：到各欄序最後一手，以當前玩家送原 gameId、序號及新 operationId。直 1,2,1,2,1,2,1；橫 1,1,2,2,3,3,4；斜向用環境列的兩序；滿盤連四用環境對應欄序
- **觀測通道**：原回應、Store.savedGame、兩席同步
- **預期輸出**：各 200 後 finished、connect_four、勝方為最後落子者、moveCount 等於序列長、currentMemberId 及 turnNumber 都為 null。最後一格連四同樣保存勝方
- **必須不變**：同棋局、先前棋步逐一相同
- **預期 Red**：滿盤連四回 draw 或任一斜向仍是 in_progress
- **需求依據**：FR-006、US1-6

#### BE-12 滿盤無連四判和

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止無連四滿盤繼續等待
- **前置條件**：Fixture「HTTP 空盤」；先落環境「滿盤無四」前 41 手
- **輸入**：小華以原 gameId、turnNumber=42、columnNumber=7、新 operationId 落子
- **觀測通道**：最後回應、Store.savedGame、兩席同步
- **預期輸出**：finished、draw、winnerMemberId=null、moveCount=42、盤上零空格，currentMemberId 和 turnNumber 為 null
- **必須不變**：前 41 手
- **預期 Red**：末手已存，但結果仍 in_progress
- **需求依據**：FR-006、US1-6

#### BE-13 等候離房釋位並清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止新加入者繼承上一組的準備
- **前置條件**：Fixture「HTTP 雙席房」；小明、小華各另建立兩案，僅一席以 ready 表示準備
- **輸入**：每案準備者或未準備者離房；原樣重送；小美以原房碼和 nickname=小美加入
- **觀測通道**：離房兩份回應、新加入快照、Store.members
- **預期輸出**：離房第一次及重送的 receipt 相同且重送 room=null；新成員使用空席，快照兩位會員 ready 均為 false、game=null
- **必須不變**：房識別、房碼及未離者席位
- **預期 Red**：小美加入後，留下的小明仍 ready=true
- **需求依據**：FR-007、FR-016、US1-7

#### BE-14 最後一人離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止空房舊碼仍可用
- **前置條件**：Fixture「HTTP 小明房」
- **輸入**：小明送新 operationId 離房，隨後小美以其房碼、nickname=小美、新 operationId 加入
- **觀測通道**：離房回應與加入回應
- **預期輸出**：離房成功；小美 404 ROOM_NOT_FOUND
- **必須不變**：小明離開前已取得的房碼值，加入使用同值
- **預期 Red**：小美持舊碼回 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-15 同一操作識別禁止異動

- **類型**：TDD Slice
- **介面／seam**：B1、B2／建房、加入、準備、行棋 HTTP
- **意圖**：防止同一憑證及識別被解釋為第二個命令
- **前置條件**：Fixture「HTTP 一手盤」；另建第二個可加入房
- **輸入**：取原建房識別改暱稱為小美、改動作為 join；取原落子識別改 columnNumber=2；取原 join 識別改第二房碼，各用同一原發起者
- **觀測通道**：錯誤回應與 Store.members、moves
- **預期輸出**：各 409 OPERATION_CONFLICT；無新增席位或棋步
- **必須不變**：原先房與第 1 欄底列原棋步
- **預期 Red**：改欄後新增第二筆或回當成新請求成功
- **需求依據**：FR-016

#### FE-01 雙頁建房至七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單至結果；B2、B3 HTTP
- **意圖**：防止雙頁流程未共用同一棋局與結果
- **前置條件**：環境「資料庫」「先手」；兩個新前景頁連真服務，無額外網路延遲
- **輸入**：
  1. 小明選「線上雙人」，填暱稱「小明」並按「建立房間」。
  2. 小華選「線上雙人」，填暱稱「小華」及原房碼，按「加入房間」。
  3. 小明按「準備」，確認後小華按「準備」。
  4. 小明與小華按 1、2、1、2、1、2、1 交替落子；每手等對手頁呈現該手狀態再送下一手。
- **觀測通道**：兩頁房碼、席位、DOM 棋盤、可用欄與結果；同一單調時鐘記每手成功確認回應送達發起頁及對手 DOM 呈現的時間
- **預期輸出**：
  1. 小明看到房碼、本人席與「等待朋友加入」。
  2. 兩頁房碼一致，同見小明與小華兩席。
  3. 兩頁同一空盤、同手數 0；小明先手，只有小明可落子。
  4. 每手兩頁棋步及手數一致，前六手只有新當前玩家可落；最後一手兩頁顯示「小明獲勝」、7 手、鎖盤。各手從成功確認到對手對應棋步及新回合／終局顯示 ≤2 秒，保留每手計時紀錄。
- **必須不變**：開房後原房碼及兩席；落子前已確認棋子保留其位置
- **預期 Red**：第七手只有小明看到勝方，或對手在成功確認滿 2 秒時仍見上一手
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊盤不回退

- **類型**：TDD Slice
- **介面／seam**：F2／對局盤面與回合
- **意圖**：防止晚到較低 revision 還原新盤
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：保留小華收到的 0 手同步回應；交付小明第 1 欄落子後的新同步回應，等小華看到第 1 手再交付保留回應
- **觀測通道**：小華回應交付序及每次交付之後的 DOM；首讀隔在下一個回應前
- **預期輸出**：新版出現後盤底第 1 欄有小明棋、手數 1，「輪到你了」；交付舊版後仍相同
- **必須不變**：新版盤、手數、回合
- **預期 Red**：舊版一到，盤清空且手數回 0
- **需求依據**：FR-004、US1-4

#### FE-03 模式選單保有既有玩法

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人、人機
- **意圖**：防止線上模式破壞既有對戰入口
- **前置條件**：環境「資料庫」；開首頁
- **輸入**：分別開「同機雙人」第 1 欄落子、返回後開「人機對戰」第 1 欄落子
- **觀測通道**：DOM 棋盤與席位、行棋狀態
- **預期輸出**：同機底格一棋且換給另一顏色；人機顯示玩家及電腦席位，玩家落子後電腦行棋時停用輸入，完成後見第二棋
- **必須不變**：原棋子位置
- **預期 Red**：人機入口打開後顯示同機的第二位玩家
- **需求依據**：FR-017、US1-8

#### FE-04 線上桌遊介面

- **類型**：TDD Slice
- **介面／seam**：F1、F2／棋盤外觀
- **意圖**：防止線上盤失去指定視覺或控制辨識
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明按可用第 1 欄，小華按可用第 2 欄
- **觀測通道**：瀏覽器計算樣式、鍵盤可達的欄、棋子及座位可讀文字
- **預期輸出**：背景 #0B1630、紅 #F76472、黃 #FFD15C，font-family 含 system-ui 與 sans-serif；欄有文字名稱且當前玩家可聚焦
- **必須不變**：同房雙席識別
- **預期 Red**：兩種棋子呈現相同顏色
- **需求依據**：FR-018、US1-8

#### FE-05 加入錯誤對使用者可見

- **類型**：TDD Slice
- **介面／seam**：F1／加入表單
- **意圖**：防止拒絕加入只留在 HTTP
- **前置條件**：Fixture「HTTP 雙席房」；另從環境新房取得已關房碼
- **輸入**：小美輸入人名及已滿房碼後按「加入房間」；另開新頁輸入同名及已關碼按同按鈕
- **觀測通道**：表單及提示
- **預期輸出**：各見「房間已滿」或「找不到房間，或房碼已失效」且留在入房表單
- **必須不變**：原房雙席與房碼
- **預期 Red**：回應拒絕但表單沒有相應提示
- **需求依據**：FR-002、US1-2

#### FE-06 拒絕落子保留已確認畫面

- **類型**：TDD Slice
- **介面／seam**：F2／非法落子提示
- **意圖**：防止已確認盤被拒絕回應覆寫
- **前置條件**：Fixture「雙頁空盤」；小明先按第 1 欄，保留小華所見第 1 手與第 2 手控制
- **輸入**：使小華第 2 欄操作抵達時伺服器已確認小華憑證的第 2 手第 3 欄（用真 B2，控制已發送的落子順序），先交付新版盤，再交付第 2 欄的拒絕
- **觀測通道**：新版盤與錯誤回應交付後、下次輪詢前讀小華 DOM
- **預期輸出**：新版為第 1、3 欄各一棋、手數 2；顯示「棋局已更新，請確認目前回合」且第 2 欄仍空
- **必須不變**：新版棋盤與回合
- **預期 Red**：錯誤回應後盤顯示第 2 欄的未確認棋
- **需求依據**：FR-004、FR-005、US1-4、US1-5

### US2 離線後在期限內續局

#### DB-03 同步是原席續期的入口

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members
- **意圖**：防止同步成功卻沒有保存確認在線時間
- **前置條件**：Fixture「Store 一手盤」；鐘從 T0 前進至 T0+4 秒
- **輸入**：以小華原 tokenHash、roomId 及該 Clock 執行 sync
- **觀測通道**：原回傳，首讀 members 及 savedGame
- **預期輸出**：小華 lastSeenAt=T0+4 秒；小明 lastSeenAt=T0；同一棋局維持 in_progress
- **必須不變**：原雙席與唯一棋步
- **預期 Red**：sync 成功而新連線仍讀小華 lastSeenAt=T0
- **需求依據**：FR-010、FR-011、FR-015

#### DB-04 定時評估提交到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止獨立定時評估漏存截止狀態
- **前置條件**：Fixture「Store 一手盤」；新房分別使用雙席 T0 基準，以及 Fixture「Store 小華仍在線」；後者在 T0+29.999999 秒已驗證 in_progress，期間無 HTTP、其他命令或排程
- **輸入**：Clock 精確前進到 T0+30 秒後僅呼叫一次 assessRooms
- **觀測通道**：返回後首讀 Store.savedGame、members、moves
- **預期輸出**：雙席 T0 案結果 void 且無勝方；另一案結果 timeout 且勝方小華
- **必須不變**：兩案均保留原落子與在線時間
- **預期 Red**：評估返回後、在任何 sync 前仍讀到 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-05 期限落子的拒絕仍提交裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止落子被拒後一併回滾應有的期限裁定
- **前置條件**：Fixture「Store 小華仍在線」；小華是第 2 手合法發起者；另用空盤反轉當前角色，讓已到期的小明持原憑證輪到第 1 手，雙案基線在 29.999999 秒為 in_progress；無 HTTP、排程或其他寫入
- **輸入**：在 T0+30 秒分別令小華送原 gameId、第 2 手第 2 欄、小明送原 gameId、第 1 手第 1 欄，均為各自新操作識別及正確摘要。以相同方式另建小華最後在線 T0+10 秒及 T0 的新房，由原輪次的小明各送一手
- **觀測通道**：play 拒絕結果；同步前第一次從獨立連線讀 savedGame、moves、members
- **預期輸出**：在線對手兩案落子皆遭拒，savedGame 立即為 timeout，勝方小華；將原輪次的小明案另以小華最後在線 T0+10 秒及 T0 各重建重試，兩案分別維持 in_progress 及立即保存 void 無勝方
- **必須不變**：各案已有的盤面及在線時間，逾期小明仍為 T0
- **預期 Red**：命令被拒但首讀為 in_progress；其後 sync 才有 timeout
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-06 期限離房保存應有裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離房以認輸改寫應成立的期限結果
- **前置條件**：Fixture「Store 小華仍在線」；兩案各有一手且最後一次小華同步 T0+28 秒；另用 Fixture「Store 一手盤」兩席均為 T0，及以小華僅於 T0+10 秒同步建立其尚在等待期限的兩案；無 HTTP、排程或其他寫入
- **輸入**：在 T0+30 秒，以新操作識別分別執行小明離房、小華離房、雙到期案小明離房，以及小華尚在等待期限的兩案分別由小明、小華離房
- **觀測通道**：原回傳及首次獨立 savedGame、moves、members；第四案完成首讀後於同一 Clock 由小華同步，另讀 savedGame
- **預期輸出**：第一案小明逾期遭拒且保存 timeout、小華勝；第二案小華仍具資格離房，裁定同為 timeout、小華勝；第三案拒絕且保存 void、無勝方；第四案拒絕、仍 in_progress、小華原在線時間，且後續小華同步可贏逾時勝；第五案為仍有資格的暫離小華主動離開，保存 resignation、小明勝
- **必須不變**：原確認棋步；仍留在房的席位 lastSeenAt 不延長
- **預期 Red**：小華離房後保存 resignation，勝方小明
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-07 等待分支只由合資格同步返回結束

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止已到期返回被當成重新在線
- **前置條件**：Fixture「Store 一手盤」；小華只於 T0+10 秒用原身分同步一次。各案前進到 T0+30 秒，兩席最後時間分別為 T0、T0+10；無其他寫入
- **輸入**：第一案只由小明在 T0+30 秒同步；第二案同一前提改由小華在 T0+30 秒同步；第三案將 Clock 前進到 T0+40 秒再由小明同步
- **觀測通道**：原同步回傳與首讀 members、savedGame、moves
- **預期輸出**：第一案仍 paused、in_progress，小明 lastSeenAt=T0；第二案 timeout、小華勝，小華 lastSeenAt=T0+30；第三案 void、無勝方，最後在線時間仍是原值
- **必須不變**：原棋局、棋步、到期玩家的最後在線時間
- **預期 Red**：小明的同步把 lastSeenAt 推到 30 秒並恢復 playing
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-4

#### BE-16 對局離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止在期限內的主動離開未記認輸
- **前置條件**：Fixture「HTTP 一手盤」；一案固定 T0，另一案在 T0+5 秒使小明暫離、小華於 T0+4 秒同步
- **輸入**：各案小明用新 operationId 離房，再原樣重送
- **觀測通道**：原回應及收據、首讀 Store.savedGame、對手隨後 sync
- **預期輸出**：兩案皆 resignation、勝方小華；離開重送原收據且 room=null；對手快照 finished，不能行棋
- **必須不變**：原棋步及手數 1
- **預期 Red**：離房後仍 in_progress 或以 timeout 取代認輸
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1

#### BE-17 五秒整暫停

- **類型**：TDD Slice
- **介面／seam**：B2、B3／HTTP move、sync
- **意圖**：防止五秒整仍接受在線方的第 2 手
- **前置條件**：Fixture「HTTP 一手盤」；小華在 T0+4 秒同步；各案只變最後命令時間
- **輸入**：小華於 T0+4.999999 秒與 T0+5 秒各在新房送原 gameId、turnNumber=2、columnNumber=2、新 operationId，完成首讀後再同步該案
- **觀測通道**：落子回應、首讀 Store.moves／members，之後的 sync 只驗 HTTP 顯示狀態
- **預期輸出**：界線前 200，兩手；界線整 409 GAME_PAUSED、仍一手、後續快照 paused，暫停不能下棋；兩案首讀小華 lastSeenAt 都為 T0+4
- **必須不變**：原第 1 手、小明最後在線時間
- **預期 Red**：恰好五秒仍回 200 且第二手被保存
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-18 重啟後以期限前原身分恢復

- **類型**：TDD Slice
- **介面／seam**：B3、B1／HTTP sync、join
- **意圖**：防止重啟取不到期限內原位及已確認盤
- **前置條件**：Fixture「HTTP 小華仍在線」；控制時鐘停啟 HTTP 且保留原庫，先讀 Store.savedGame／members
- **輸入**：T0+29.999999 秒小明帶原憑證 POST sync；小美另持該房碼、同暱稱「小明」及新憑證用 join 嘗試接管
- **觀測通道**：重啟前後唯讀快照、兩個 HTTP 回應
- **預期輸出**：同房及同 youMemberId、同 game.id，playing、moveCount=1、第 1 欄底列原棋，當前小華，結果 in_progress；小美不得取得該席，409 ROOM_UNAVAILABLE
- **必須不變**：原座位、棋步、結果及小華 lastSeenAt
- **預期 Red**：重啟後原鑰取得新席或小美獲原座位
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-19 期限落子 HTTP 回應及提交後狀態

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止 REST 接線允許期限後再落子
- **前置條件**：Fixture「HTTP 小華仍在線」；另用空盤保留合法輪到小明的新房；第三案雙席 T0；不在首次讀取前送 sync
- **輸入**：T0+30 秒各送合法第 2 欄，分別由原小華送第 2 手、已到期小明送第 1 手、雙到期案原小華送第 2 手；均使用相符 gameId 及新 operationId
- **觀測通道**：原拒絕及首讀 Store.savedGame／moves／members
- **預期輸出**：三案均拒絕；第一案已終局 GAME_FINISHED，第二及第三案為 RECONNECT_EXPIRED；保存結果依次為 timeout 小華勝、timeout 小華勝、void 無勝方
- **必須不變**：既有棋步與原最後在線時間
- **預期 Red**：任一案回 200 或保存多一棋
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### BE-20 期限離房 HTTP 接線保留期限結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止期限後離房產生不應有的認輸
- **前置條件**：Fixture「HTTP 小華仍在線」；另保留雙席 T0 案；無額外同步
- **輸入**：T0+30 秒分別由小明、小華以各自新 operationId 離房；雙到期案由小明以新 operationId 離房
- **觀測通道**：原回應及首讀 Store.savedGame／moves／members
- **預期輸出**：小明到期兩案 403 RECONNECT_EXPIRED；小華離房 200；保存分別為 timeout 小華勝、timeout 小華勝、void 無勝方
- **必須不變**：棋步；到期者在線時間
- **預期 Red**：仍合資格的小華離房後，結果變為小明因 resignation 勝
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### BE-21 另一席暫離時，期限交由返回或到期

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止當另一席仍暫離時提前裁定
- **前置條件**：Fixture「HTTP 小華暫離」；分開建立兩房
- **輸入**：T0+30 秒由小明同步，之後 A 案於 T0+39.999999 秒由小華同步；B 案於 T0+40 秒由小明同步；各案裁定後小明再同步
- **觀測通道**：依時間的各回應，首次 Store.members、savedGame
- **預期輸出**：初次為 paused、小明 expired、canAct=false、in_progress；A 結果 timeout 小華勝；B 為 void 無勝方；晚來同步讀同一裁定且小明永不續期
- **必須不變**：既有棋盤、席位及小明的 T0
- **預期 Red**：小明第一次同步預先判小華勝；或 B 遲到同步把作廢改為續局
- **需求依據**：FR-009、FR-010、FR-015、FR-016、US2-4

#### BE-22 終局競爭僅有一項裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3／落子及離房 HTTP
- **意圖**：防止後到命令覆蓋競爭中已確定的終局
- **前置條件**：Fixture「HTTP 空盤」；依序下 1,2,1,2,1,2，時間為 T0，兩席均有資格；小華先離可判小明勝，小明先落亦可判本人勝
- **輸入**：小明第 7 手第 1 欄與小華離房以不同操作識別併發；首讀後再原樣重送兩者
- **觀測通道**：兩份回應、首讀及重送後 Store.savedGame、moves
- **預期輸出**：若第 7 手提交，結果 connect_four、7 手；若離房先確定，結果 resignation、6 手且落子拒絕；保存結果只取可接受集合中與回應一致的一項，勝方小明，之後重送相同已保存結果
- **必須不變**：原六手及同一棋局識別
- **預期 Red**：先成功連四，重送後保存成 resignation
- **需求依據**：FR-006、FR-008、FR-016

#### FE-07 雙頁斷線後的返回與逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／棋盤、等待和原頁重整
- **意圖**：防止對手斷線後無法續原局或看到裁定
- **前置條件**：Fixture「雙頁空盤」；控制時鐘，返回分支與逾時分支各建獨立房
- **輸入**：
  1. 小明按第 1 欄落一手；兩頁確認後封住小明頁網路。
  2. 讓小華在 T0+4 秒完成同步，T0+5 秒小華同步；嘗試選第 2 欄。
  3. 返回分支於 T0+20 秒先讓小華完成同房同步，再恢復小明網路並重整原頁；逾時分支保持小明隔離，於 T0+28 秒小華同步，T0+30 秒再同步。
- **觀測通道**：雙頁 DOM、原分頁回到相同座位的同步回應、可用欄
- **預期輸出**：
  1. 第 1 欄底列一棋且手數 1。
  2. 小華顯示「等待重連」且第 2 欄停用。
  3. 返回時小明以原席讀一手盤，兩頁回到原回合且只有小華可落；逾時時小華看見勝方為自己及對手逾時，欄位全鎖。
- **必須不變**：房、棋局、原棋步與手數
- **預期 Red**：重整後清成空盤，或到期後小華仍可落子
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 離房確認後對手看見認輸終局

- **類型**：TDD Slice
- **介面／seam**：F3／離房確認與對手結果
- **意圖**：防止對手仍可操作已認輸的棋盤
- **前置條件**：Fixture「雙頁空盤」；小明先在第 1 欄下一手，兩頁確認
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華 DOM 的結果、欄按鈕及棋盤
- **預期輸出**：小華見「小華獲勝。小明已認輸」，各欄停用
- **必須不變**：已確認的一手盤
- **預期 Red**：顯示已認輸但合法欄仍可落子
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### DB-08 訊息順序跨重啟保存

- **類型**：TDD Slice
- **介面／seam**：D4、B4／HTTP POST/GET /api/online/rooms/{roomId}/messages；D2 Store.savedGame
- **意圖**：防止訊息只存在服務記憶體
- **前置條件**：Fixture「HTTP 一手盤」；同一案例保留資料庫，時鐘固定 T0
- **輸入**：小明送 messageText=你好，小華送 messageText=收到，各用新 operationId；等兩份成功後停啟 HTTP，小明先 GET messages
- **觀測通道**：兩份 200 收據、重啟後唯讀 GET 與 Store.savedGame
- **預期輸出**：依次返回序號 1、2；發訊人為小明、小華，原文為「你好」「收到」，與重啟前收據逐筆相同
- **必須不變**：原棋局、盤面、回合、結果及手數
- **預期 Red**：兩次回應成功，重啟後清單為空
- **需求依據**：FR-012、FR-015、US3-1

#### BE-23 房外身分無法接觸該房聊天

- **類型**：TDD Slice
- **介面／seam**：B4、B3／訊息 HTTP 與同步
- **意圖**：防止持房碼的訪客讀寫聊天
- **前置條件**：Fixture「HTTP 雙訊息」；小美另在另一個房中，仍持原房碼但無原憑證
- **輸入**：小美分別 GET messages、POST messages 送「偷看」與新 operationId、POST sync 指向同一房；各房成員再唯讀各自訊息
- **觀測通道**：訪客回應及成員 GET messages
- **預期輸出**：三項均 403 ROOM_FORBIDDEN，訪客得到零則原房訊息，沒有原文或發訊資料；本人房無新訊息
- **必須不變**：原房兩則訊息與順序
- **預期 Red**：讀取被拒，錯誤內容卻帶「你好」或成員看到「偷看」
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-24 聊天字數的邊界

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止以非 Unicode 碼位計數誤判合法訊息
- **前置條件**：Fixture「HTTP 雙訊息」；各組獨立建房
- **輸入**：小明以新 operationId 送 1、99、100、101 個 😀；另送兩個空格，空白案保留既有兩則
- **觀測通道**：POST 回應及立即唯讀 GET
- **預期輸出**：1、99、100 個均 200 且原字串當第 3 則；101 為 400 MESSAGE_TOO_LONG；兩空格為 400 MESSAGE_BLANK；兩錯誤均有可理解提示、沒有第 3 筆
- **必須不變**：前兩則原訊息、順序與既有序號
- **預期 Red**：100 個 😀 被以超長拒絕，或 101 個被保存
- **需求依據**：FR-012、FR-013、US3-2

#### BE-25 重送的訊息只有一則

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止確認回應遺失或併發重送造成重複訊息
- **前置條件**：Fixture「HTTP 雙訊息」
- **輸入**：小明同時用同一 operationId 送兩份「再一手」；交付結果前視為第一份回應遺失；小華另用新 operationId 送「好」，小明再重送原操作
- **觀測通道**：成功回應、兩位各自 GET messages；Store.savedGame
- **預期輸出**：最終只有序號 1、2、3、4；3、4 各有一份對應發送者與原文，次序按保存序號，重送取得首次相同的 receipt.message
- **必須不變**：前兩則、既有棋盤及回合
- **預期 Red**：小明重送取得新序號且最終有 5 則
- **需求依據**：FR-012、FR-015、FR-016

#### BE-26 聊天維持線上與盤面狀態

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／消息 POST、Store.members、savedGame
- **意圖**：防止合法聊天被當成在線確認
- **前置條件**：Fixture「HTTP 小華暫離」；在 T0+25 秒雙席暫離、皆未逾期；另有等候中、進行中、已連四各一房
- **輸入**：小華於每個狀態以新 operationId 送「仍在」；暫停案首讀完成後在 T0+30 秒由小明同步
- **觀測通道**：POST 回應、第一次 Store.members／savedGame／moves、GET messages，之後另驗同步
- **預期輸出**：合資格座位每案都保存「仍在」一次；暫停案小華 lastSeenAt 保持 T0+10，到 T0+30 仍為 paused、in_progress
- **必須不變**：原兩席在線時間、棋局、棋步和既有訊息順序
- **預期 Red**：聊天成功使小華 lastSeenAt 變 T0+25，之後 A 到期被誤判小華在線獲勝
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-27 逾期發訊拒絕仍適用裁定

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET /api/online/rooms/{roomId}/messages；Store.savedGame、members
- **意圖**：防止過期發訊改變聊天或延後逾期裁定
- **前置條件**：Fixture「HTTP 小華仍在線」；另建「HTTP 小華暫離」及雙席 T0 三房，前三案由小明發；再用在線房由小華發同樣內容，均無額外 sync
- **輸入**：T0+30 秒以各自憑證送 messageText=到期、各新 operationId
- **觀測通道**：POST 回應、首讀 Store.savedGame／members、合法成員的訊息 GET
- **預期輸出**：前三案 403 RECONNECT_EXPIRED、零新增；棋局依次 timeout 小華勝、in_progress 等待、void 無勝方。小華案有資格發送，保存「到期」一次及 timeout 小華勝
- **必須不變**：原在線時間、已確認棋步與此前訊息
- **預期 Red**：小明取得新序號，或拒絕後仍需另一個 sync 才保存應有終局
- **需求依據**：FR-010、FR-012、FR-013、FR-015、FR-016、US2-4

#### FE-09 雙頁聊天、原頁重整及訪客隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天清單、重整與房外限制
- **意圖**：防止重整使聊天脫離原座位或失去既有次序
- **前置條件**：Fixture「雙頁空盤」；另開小美獨立頁；使用同一服務，時鐘可維持在 T0
- **輸入**：
  1. 小明於第 1 欄落棋後送「你好」，小華送「收到」。
  2. 小華保持期限內重整原頁。
  3. 小美只持房碼，用該頁的訪客憑證對同房 GET messages，並 POST messageText=旁觀、新 operationId。
- **觀測通道**：兩個成員頁的聊天室及棋盤；小美頁面與房外錯誤回應
- **預期輸出**：
  1. 雙頁順序恰為小明「你好」、小華「收到」，手數 1、輪到小華。
  2. 小華恢復原座位、同序同內容、同盤及回合。
  3. 小美見零則該房訊息，原清單仍兩則。
- **必須不變**：房識別、原席位及第 1 欄原確認棋子
- **預期 Red**：重整後順序反轉，或房外頁讀到「你好」
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-10 標記字元以原純文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室文字
- **意圖**：防止聊天室把訊息解讀為標記
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明輸入 `<b>將軍</b>`，點「傳送」
- **觀測通道**：小華訊息文字節點和其子元素
- **預期輸出**：訊息文字逐字等於 `<b>將軍</b>`，沒有從訊息生成的 b 子元素，發訊人小明
- **必須不變**：既有棋局、回合及此前訊息
- **預期 Red**：清單只顯示粗體「將軍」且有 b 子元素
- **需求依據**：FR-012、FR-014、US3-3

#### FE-11 無效聊天顯示原因

- **類型**：TDD Slice
- **介面／seam**：F4／聊天驗證提示
- **意圖**：防止使用者看不到送訊失敗原因
- **前置條件**：Fixture「雙頁空盤」；小華先送「你好」
- **輸入**：小明輸入兩個空格及另案 101 個「好」，各嘗試傳送
- **觀測通道**：輸入及雙頁訊息清單
- **預期輸出**：依次看見「請輸入訊息」及「訊息最多 100 字」；保留草稿
- **必須不變**：原一筆「你好」，沒有新訊息
- **預期 Red**：101 字時介面無提示或插入未確認訊息
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 無額外延遲的本機前景雙頁，確認成功後 2 秒內顯示棋步及新回合 | Acceptance Journey 計時斷言 | FE-01 | 逐手時限，可直接判定 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03、BE-04、BE-14、FE-05 |
| FR-003 | US1 | BE-05、BE-07、FE-01 |
| FR-004 | US1 | BE-06、BE-08、BE-09、FE-01、FE-02、FE-06 |
| FR-005 | US1、US2 | DB-02、BE-08、BE-10、FE-01、FE-06、DB-05、BE-17、BE-19 |
| FR-006 | US1、US2 | BE-11、BE-12、FE-01、BE-22 |
| FR-007 | US1 | BE-13、BE-14 |
| FR-008 | US2 | DB-06、BE-16、BE-20、BE-22、FE-08 |
| FR-009 | US2 | DB-07、BE-17、BE-21、FE-07 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、FE-07、BE-26、BE-27 |
| FR-011 | US2、US3 | DB-03、DB-07、BE-18、FE-07、FE-09 |
| FR-012 | US3 | DB-08、BE-24、BE-25、BE-26、BE-27、FE-09、FE-10 |
| FR-013 | US3 | BE-23、BE-24、BE-27、FE-09、FE-11 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-06、DB-03、DB-04、DB-05、DB-06、DB-07、BE-16、BE-18、BE-19、BE-20、BE-21、FE-07、DB-08、BE-25、BE-26、BE-27、FE-09 |
| FR-016 | US1、US2、US3 | DB-01、BE-02、BE-03、BE-06、BE-07、BE-09、BE-10、BE-13、BE-15、DB-04、DB-05、DB-06、BE-16、BE-21、BE-22、BE-23、BE-25、BE-27 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-09 |
| SC-004 | US3 | FE-09 |
| SC-005 | US3 | BE-23、FE-09 |

FR-017、FR-018、NFR-001、SC-002 由瀏覽器驗證，需從使用者的畫面與計時觀察。SC-003 的受控並行與收據保存由後端案例驗證，瀏覽器旅程驗證單次落子及輪替。各表只列有明確斷言的案例。

## 風險與未涵蓋

- **HTTP 命令與排程先後**：目前只有 Clock／先手入口及定時呼叫的摘錄，欠缺可證實在真 HTTP 環境關閉、單步驅動排程的介面或可歸因的事件紀錄。HTTP 首次讀到終局可能由排程搶先保存。DB-03～DB-07 保護能直接呼叫的提交效果，保留整合案例檢查傳輸與授權。聊天沒有有據可查的 Service／Store 直接命令，HTTP POST 到期寫入的歸因仍待確認。發送及離房的部分期限分支也受 HTTP 排程限制。
- **交易故障／競合重疊**：後端可發出並行請求並斷言唯一結果。參考未證實能使特定交易卡在讀寫中間，或只讓定時交易提交失敗。尚無法證明兩事務實際在關鍵區段重疊，也無法按特定中斷點驗證回滾後的下一次評估。需要可控制的交易邊界或提交事件證據。
- **環境與既有規則**：參考沒有完整接線。依 research.md §4 在待建應用中確認注入時鐘、首手、正式排程與啟動遷移。人機覆蓋入口及單回合，未驗證未提供規格的策略；可控分支檢查抽籤來源能產生兩種先手，機率分布未驗。
- **同步時效**：NFR-001 只適用於規格指定的本機前景雙頁。未涵蓋網路延遲、載入量與背景分頁。
