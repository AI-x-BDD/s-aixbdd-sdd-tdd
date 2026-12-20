# 四子棋線上雙人對戰 — P2-7 查核後完整規劃

## 測試範疇

spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md

  - 無 FR、NFR、SC 整項排除。
  - 對戰技能依產品決定排除；公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單依 spec 首版範圍排除。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 房間、席位、開局及落子提供後續對局。 |
| 2 | US2 離線後在期限內續局 | US1 | 使用 US1 的空盤、一手局、終局與同步。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 使用 US1 的棋局與座位及 US2 的原席恢復和期限裁定。 |

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1、O5、§4–5 | US1 | 前端畫面與真服務 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3.3 O2、§4–5 | US1 | 前端畫面與真服務 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4–5 | US2 | 前端畫面與真服務 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§4–5 | US3 | 前端畫面與真服務 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI rooms、join、ready | US1、US2 | 後端服務與資料層 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI moves、GameSnapshot | US1、US2 | 後端服務與資料層 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI sync、leave、RoomSnapshot、info.description | US1、US2、US3 | 後端服務與資料層 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI messages、MessageList | US2、US3 | 後端服務與資料層 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1、US2、US3 | 後端服務與資料層 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2、US3 | 後端服務與資料層 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | 後端服務與資料層 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | 後端服務與資料層 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| --- | --- | --- | --- |
| 前端畫面與真服務 | F1、F2、F3、F4 | Playwright Chromium 雙頁及整合 | npm --prefix connect-four/frontend run test:e2e |
| 後端服務與資料層 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4 | mvn -f connect-four/backend/pom.xml verify |

## Seams

| 介面 | 公開邊界及最早可用 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D1 | OnlineRoomStore.registerRoom、members、addMember；US1 DB-01 起 | 席次、成員識別與保存 | Bearer 解析及畫面 |
| D2 | OnlineRoomStore.createGame、addMove、moves、savedGame；US1 DB-02 起 | 已提交棋步順序、棋局及終局 | 畫面、HTTP，單憑唯讀值無法辨別寫入者 |
| D1、D2、D3 | OnlineRoomStore.assessRooms（DB-03）、sync（DB-04）、play（DB-06）、leave（DB-07）；各案首讀 savedGame、moves、members | 同一原席下的資料交易、結果和時戳 | HTTP 接線、排程是否啟用、瀏覽器 |
| B1 | POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready；US1 BE-01、BE-02、BE-05 起 | 房碼、准入、收據及唯一開局 | 前端欄位與原頁恢復 |
| B2 | POST /api/online/rooms/{roomId}/moves；US1 BE-06 起 | 按回合落子、錯誤代碼和連四裁定 | 雙頁更新速度 |
| B3 | POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/{roomId}/sync；US1 BE-03、BE-21 起 | 原身分、離房、期限與結果 | 頁籤控制、排程與命令各自的寫入歸因 |
| B4、D4 | POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages；US3 BE-44 起 | 發送、排序、拒絕、重啟後訊息恢復 | 逾時交易寫入者 |
| F1、F2 | 模式選單、房間表單、棋盤與雙頁網路回應；US1 FE-01 起 | 從房碼到終局、可操作欄及顏色 | 伺服器提交來源 |
| F3 | 兩頁、原頁重整與離房；US2 FE-09 起 | 等待、續局、認輸及逾時結果 | 命令與掃描各自的提交 |
| F4 | 房內聊天、房外頁及文字節點；US3 FE-11 起 | 可見訊息、原字串、重整及拒絕 | 持久化交易細部 |

Store 公開方法、讀取無業務更新、Connections 與測試時鐘能力來源為 research.md §3–4。HTTP 及畫面取自當前合約與 UI 規劃。

## 測試資料與環境

### 環境

- **資料庫**：每案例、每組獨立資料列建全新的 Testcontainers MySQL 8.4 connect_four_test，跑 Flyway。資料存取經公開 Store 呼叫。重啟案例保持同一容器及資料；測試結束關閉。來源 research.md §3–4。
- **身分**：小明、小華、小美各自用獨立高熵 Bearer 憑證，H明、H華、H美 是對應身分雜湊。U1～U46 為測試端送出的 UUID，末 12 位為該數的十進位補零，前段固定為 00000000-0000-4000-8000-；Q1～Q46 為對應固定命令摘要，重送保留。R0、M0、M1、G0 是 Store 公開命令輸入 UUID，分別採 U31～U34。C0 是空資料庫未配置的 NONE123。
- **回應引用**：R、C 取自建房的 room.id、room.code；M明、M華取各自入房回應的 receipt.memberId；G 取第二次準備的 room.game.id。HTTP body 的 C、G 代入前述回傳值。欄從左到右 1–7，列從底到頂 1–6。首手來源固定選房主小明為 red，次手小華為 yellow。
- **時間**：T0 = 2026-12-13T00:00:00Z，業務鐘可跳到案例時間，兩席入房與首手在 T0。5 秒含等於為 away，30 秒含等於為 expired。T0+0 s 即 T0，不必要同步省略。25.001 s 的同步在 30 s 時差 4.999 s，10 s 的同步在 30 s 時差 20 s。來源 research.md §3–4。
- **隔離交易**：完成 Fixture 後關閉 HTTP 與其 online context，保留同一資料庫及連線入口。以公開 OnlineRoomStore(Connections) 對該庫直接命令。時間分列的前置同步也使用 Store.sync。除了評估案例明列的單次呼叫，從設定時戳到首讀期間只有本案目標命令，HTTP context 已關閉，沒有前景輪詢、其他操作者或背景評估。Store 端從控制的業務時點取得 now 或 Clock。以獨立連線的 savedGame、moves、members 取第一批已提交狀態。依 research.md §3–4，OnlineTestEnvironment 能獨立建立容器並提供 connect 與選擇啟動 HTTP，Store 接受 Connections。資料層資格與提交仍須實作驗證。
- **瀏覽器**：Playwright Chromium，各人用獨立 BrowserContext，後端與前端隔離測試埠 8194、5194；服務重啟案例用環境分配的獨立 HTTP 埠。除指定隔離或回應控制均保持前景。原頁重整保有自己的 sessionStorage，最後成功同步為斷線基準。
- **延遲量測**：同一單調時間軸、真前後端、本機無額外網路延遲、兩前景頁皆連線，業務時間正常進行。來源 research.md §2、§4。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 已註冊原席 | R0 的小明 M0，H明，未準備 | T0 用 registerRoom(R0,"K7M4PX",M0,"小明",H明,U1,Q1,T0) | US1 DB-01 之後 |
| 單席等候房 | 小明與房碼 C | 小明用 U1 與暱稱「小明」POST /api/online/rooms | US1 BE-01 之後 |
| 雙席等候房 | 小明、小華，未準備 | 在「單席等候房」由小華以 U2、暱稱「小華」、code=C POST /api/online/rooms/join | US1 BE-02 之後 |
| 空盤 | 原席、G、空 7×6，小明先手 | 「雙席等候房」分別以 U3、U4 POST /api/online/rooms/{roomId}/ready | US1 BE-05 之後 |
| 一手局 | 第 1 欄底格紅棋、下一手小華 | 「空盤」的小明以 U5、gameId=G、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves | US1 BE-06 之後 |
| 七手終局 | 小明紅勝，欄 1 四紅棋、欄 2 三黃棋 | 「空盤」以 U5–U11 交替 POST /api/online/rooms/{roomId}/moves，逐手欄序 1、2、1、2、1、2、1 | US1 BE-08 之後 |
| 瀏覽器空盤 | 小明、小華原頁、房碼 C、空盤 | 「線上雙人」小明以暱稱建房並抄畫面房碼；小華以暱稱及房碼「加入房間」，兩人各按「準備」 | US1 FE-01 之後 |
| 瀏覽器一手局 | 小明、小華原頁，第 1 欄一紅棋，輪到小華 | 「瀏覽器空盤」小明點第 1 欄並等兩頁確認 | US1 FE-01 之後 |
| 已有一則訊息 | 一手局、小明「你好」序號 1 | 「一手局」小明以 operationId=U20、messageText=「你好」POST /api/online/rooms/{roomId}/messages | US3 BE-44 之後 |
| 已關房 | 原 R、C 保留，無有效席或棋局 | 「單席等候房」小明以 operationId=U2 呼叫 POST /api/online/rooms/{roomId}/leave，保留離開前 R、C | US1 BE-03 之後 |
| 期限用一手局 | 五個獨立資料列，原小明與小華，首手 (1,1)，下一手小華 | 各由「一手局」建立，再依下表同步；HTTP 案用 B3，同步只送指定請求；隔離案先關閉 HTTP context 並以原憑證雜湊直接 Store.sync | HTTP：US1 BE-21 之後；Store：US2 DB-04 之後 |

| 資料列（T0+30 s 的角色） | 小明最後在線 | 小華最後在線 |
| --- | --- | --- |
| A：小明在線，小華到期 | T0+25.001 s | T0 |
| B：小明暫離，小華到期 | T0+10 s | T0 |
| C：兩席同時到期 | T0 | T0 |
| D：小明到期，小華在線 | T0 | T0+25.001 s |
| E：小明到期，小華暫離 | T0 | T0+10 s |

從「一手局」的 T0 時戳起，只於上表超過 T0 的時點以指定原席無 body POST /api/online/rooms/{roomId}/sync，或以 Store.sync(R,原席憑證雜湊,Clock) 建立對應時間。小華是所有到期矩陣的目標操作者；落子請求均使用 G、手數 2、第 2 欄，避免在期限分支前遭棋局識別、手數或欄位拒絕。A、D 的 4.999 秒仍在線；B、E 的 20 秒仍可返回；C 兩席均剛到 30 秒。

直連四為第 7 手。和局及滿盤勝資料皆逐手依 7 欄、每欄至多 6 顆、交替顏色及四方向連線核對。訊息以 Unicode 碼位計數。

## 測試案例

**比對方式**

- 「等於」「相同」「維持」以已保存或當前前值逐欄結構比對。旗標、代碼、字串與時點為精確值。請求相關的 youMemberId 分別比對原席。
- 「恰為」「只有」「唯一」檢查計數與內容；棋步、棋盤各列和訊息按序，座位集合不計順序。「無」「null」「不含」依契約區分清單空、空值與不揭露該資料。
- 欄序第 n 值對應第 n 手，每欄已佔格數加一為落點，盤面排列由頂到底。顏色取原席，回合比對會員 ID。
- 「≤」含等於；延遲若先看到則是零。重疊提交以同時在途及可見回應與首讀結果驗證；須先完成的事件以明確發送、回應和讀取順序控制。
- 時間與棋步指定為資料列，不依執行時結果選分支；若以「前值」比對，須在送出目標操作前從指定通道保存。首讀指目標回應或 Store 呼叫完成後，任何可改寫結果的操作之前取得的第一批值。
- 棋局識別與原席參照回傳值；命令回應的 receipt 與 room 分別比對。延遲與並行以可觀察的事件次序為準。

### US1 與朋友從建房玩到終局

#### DB-01 保存房間與原席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止註冊成功後讀不到原席
- **前置條件**：環境「資料庫」「身分」「時間」
- **輸入**：小明呼叫 registerRoom(R0, "K7M4PX", M0, "小明", H明, U1, Q1, T0)。
- **觀測通道**：Admission、獨立連線 members(R0)。
- **預期輸出**：Admission.roomId=R0、memberId=M0，membership.room.code=K7M4PX，members 恰好一筆 M0，暱稱小明、未準備、最後在線 T0。
- **必須不變**：無，起始無房間。
- **預期 Red**：Admission 成功但 members(R0) 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 持久棋步與局面

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、addMove、moves、savedGame
- **意圖**：防止讀回已提交棋步時遺失順序
- **前置條件**：Fixture「已註冊原席」；呼叫 addMember(R0,M1,"小華",Seat.YELLOW,H華,T0)。
- **輸入**：createGame(R0,G0,M0,T0) 後依次 addMove(G0,1,7)、addMove(G0,2,1)。
- **觀測通道**：兩次 addMove 及獨立連線的 moves(G0)、savedGame(R0)；members(R0) 在建立棋局前後各讀一次。
- **預期輸出**：兩次 addMove 為 true；序列恰為 (1,7)、(2,1)；棋局識別 G0、先手 M0、結果 in_progress、勝方空。
- **必須不變**：members(R0) 仍為小明與小華的原席及準備值。
- **預期 Red**：讀回 (2,1) 先於 (1,7)。
- **需求依據**：FR-005、FR-015

#### BE-01 建房與相同操作重送

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms`、members
- **意圖**：防止建房重送產生另一間房
- **前置條件**：環境「資料庫」「身分」「時間」
- **輸入**：小明送 `{"operationId":"U1","nickname":"小明"}`，遺失首次回應後重送同一請求。
- **觀測通道**：兩次 HTTP 回應及 members(R)；首次回應以傳輸紀錄捕捉，發起者未收到後才重送。
- **預期輸出**：兩次等於 201，receipt 完全相同，room 指向同一房碼、等候狀態；members 恰為一個有效席，小明且未準備；回應不含憑證。
- **必須不變**：首次取得的房間、原席及房碼在重送後相同。
- **預期 Red**：重送得到另一個房間識別值。
- **需求依據**：FR-001、FR-015、FR-016、US1-1

#### BE-02 最後空席的競爭

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`、members
- **意圖**：防止最後一席被同時分配兩次
- **前置條件**：Fixture「單席等候房」
- **輸入**：小華以 `{"operationId":"U2","nickname":"小華","code":"C"}`、小美以 `{"operationId":"U3","nickname":"小美","code":"C"}` 重疊加入；回應後勝方重送原請求。
- **觀測通道**：各加入回應及立即唯讀 members(R)。
- **預期輸出**：首次兩回應恰為一個 201、一個 409 ROOM_FULL；重送回 201 與原 receipt；成員精確為小明與取得 201 的人，顏色分別 red、yellow，房碼相同。
- **必須不變**：小明原席及未準備狀態相同。
- **預期 Red**：兩位請求者取得不同的成功席位。
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 最後一席離房失效

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`、members、加入
- **意圖**：防止最後一席離開後房碼仍能使用
- **前置條件**：Fixture「單席等候房」。
- **輸入**：小明以 `{"operationId":"U2"}` 離開；觀測離開回應與有效席後，小美送 `{"operationId":"U3","code":"C","nickname":"小美"}`。
- **觀測通道**：離房及加入回應，兩次皆立即唯讀 members(R)、savedGame(R)。
- **預期輸出**：離房 200，有效席為空，無 G；其後小美加入 404 ROOM_NOT_FOUND。
- **必須不變**：離房前後均無棋局；閉房後有效席在嘗試入房後維持空。
- **預期 Red**：小美以同一房碼獲得席位。
- **需求依據**：FR-002、FR-007、US1-7

#### BE-04 拒絕不存在或已關房碼

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止無效房碼獲得席位
- **前置條件**：環境「資料庫」「身分」「時間」；獨立資料列為無房時用 C0，以及 Fixture「已關房」的 C。
- **輸入**：小美分別送 `{"operationId":"U3","nickname":"小美","code":"C0"}` 與 `{"operationId":"U3","nickname":"小美","code":"C"}`。
- **觀測通道**：HTTP 錯誤；已關房的 members(R) 與 savedGame(R)。
- **預期輸出**：兩組皆 404 ROOM_NOT_FOUND、回應無房間快照；已關房沒有有效席或棋局。
- **必須不變**：已關房的空成員與空棋局維持。
- **預期 Red**：使用 C0 或已關房的 C 取得 201 及任何有效席位。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-05 一局空盤

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／`POST /api/online/rooms/{roomId}/ready`、savedGame、members
- **意圖**：防止準備重送再次開局
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小明送 `{"operationId":"U3"}`；小華送 `{"operationId":"U4"}` 兩次重疊送出；小華再送新 `{"operationId":"U5"}`。
- **觀測通道**：準備回應及各步後立即唯讀 savedGame(R)、members(R)。
- **預期輸出**：小明首送只標記自己、尚無棋局；小華首送與其重送為 200 且原 receipt 一致；最後兩席都準備，單一 G，6×7 全空、moveCount=0，firstMemberId=currentMemberId=先手、turnNumber=1、lastMove=null、in_progress，勝方空。
- **必須不變**：開局後各次準備保持 G、先手與空盤。
- **預期 Red**：重送後 savedGame(R) 的 G 改變。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 同一落子只增加一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame、moves
- **意圖**：防止同一操作重疊送出後重複落子
- **前置條件**：Fixture「空盤」
- **輸入**：小明同時送兩次同一請求 `{"operationId":"U5","gameId":"G","turnNumber":1,"columnNumber":7}`。
- **觀測通道**：兩個 HTTP 回應與第一批獨立唯讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：兩個 200 的 receipt 完全相同，皆記第 1 手、欄 7、底列 1；兩個 room 的 moveCount 均為 1、回合為初始次手、turnNumber=2。保存序列恰為 (1,7)。
- **必須不變**：原房間與原席位識別值、暱稱及顏色 與先手不變。
- **預期 Red**：兩次提交後保存了兩手，或任一回應將行棋權錯誤換回先手。
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-07 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止橫連四被錯判
- **前置條件**：Fixture「空盤」；自 U5 起逐手遞增操作識別，以先手開始交替提交合法欄序列 1,1,2,2,3,3，存下局面。
- **輸入**：先手送 `{"operationId":"U11","gameId":"G","turnNumber":7,"columnNumber":4}`。
- **觀測通道**：回應中的 room；隨即唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)。
- **預期輸出**：200，moveCount=7，status=finished，result=connect_four、勝方先手，currentMemberId 與 turnNumber 均 null；保存完整欄序列 1,1,2,2,3,3,4。
- **必須不變**：已確認的 6 手與原席不變。
- **預期 Red**：回應或存值出現 draw 或 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-08 直連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止直連四被錯判
- **前置條件**：Fixture「空盤」；自 U5 起逐手遞增操作識別，以先手開始交替提交合法欄序列 1,2,1,2,1,2，存下局面。
- **輸入**：先手送 `{"operationId":"U11","gameId":"G","turnNumber":7,"columnNumber":1}`。
- **觀測通道**：回應中的 room；隨即唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)。
- **預期輸出**：200，moveCount=7，status=finished，result=connect_four、勝方先手，currentMemberId 與 turnNumber 均 null；保存完整欄序列 1,2,1,2,1,2,1。
- **必須不變**：已確認的 6 手與原席不變。
- **預期 Red**：回應或存值出現 draw 或 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-09 上升斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止上升斜連四被錯判
- **前置條件**：Fixture「空盤」；自 U5 起逐手遞增操作識別，以先手開始交替提交合法欄序列 1,2,2,3,7,3,3,4,7,4,6,4，存下局面。
- **輸入**：先手送 `{"operationId":"U17","gameId":"G","turnNumber":13,"columnNumber":4}`。
- **觀測通道**：回應中的 room；隨即唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)。
- **預期輸出**：200，moveCount=13，status=finished，result=connect_four、勝方先手，currentMemberId 與 turnNumber 均 null；保存完整欄序列 1,2,2,3,7,3,3,4,7,4,6,4,4。
- **必須不變**：已確認的 12 手與原席不變。
- **預期 Red**：回應或存值出現 draw 或 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-10 下降斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止下降斜連四被錯判
- **前置條件**：Fixture「空盤」；自 U5 起逐手遞增操作識別，以先手開始交替提交合法欄序列 7,6,6,5,1,5,5,4,1,4,2,4，存下局面。
- **輸入**：先手送 `{"operationId":"U17","gameId":"G","turnNumber":13,"columnNumber":4}`。
- **觀測通道**：回應中的 room；隨即唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)。
- **預期輸出**：200，moveCount=13，status=finished，result=connect_four、勝方先手，currentMemberId 與 turnNumber 均 null；保存完整欄序列 7,6,6,5,1,5,5,4,1,4,2,4,4。
- **必須不變**：已確認的 12 手與原席不變。
- **預期 Red**：回應或存值出現 draw 或 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-11 滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止滿盤和局被錯判
- **前置條件**：Fixture「空盤」；自 U5 起逐手遞增操作識別，以先手開始交替提交合法欄序列 7,1,7,2,2,7,1,6,1,2,6,1,2,7,3,6,2,7,4,4,2,1,7,3,3,1,6,4,5,6,3,5,3,4,4,6,5,3,5,5,5，存下局面。
- **輸入**：次手送 `{"operationId":"U46","gameId":"G","turnNumber":42,"columnNumber":4}`。
- **觀測通道**：回應中的 room；隨即唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)。
- **預期輸出**：200，moveCount=42，status=finished，result=draw、勝方空，currentMemberId 與 turnNumber 均 null；保存完整欄序列 7,1,7,2,2,7,1,6,1,2,6,1,2,7,3,6,2,7,4,4,2,1,7,3,3,1,6,4,5,6,3,5,3,4,4,6,5,3,5,5,5,4。
- **必須不變**：已確認的 41 手與原席不變。
- **預期 Red**：滿盤無連四，回應或存值仍為 in_progress，或錯報 connect_four。
- **需求依據**：FR-006、US1-6

#### BE-12 滿盤末手連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止滿盤末手連四被錯判
- **前置條件**：Fixture「空盤」；自 U5 起逐手遞增操作識別，以先手開始交替提交合法欄序列 2,1,1,4,3,4,6,4,7,2,7,1,1,7,7,1,1,3,3,6,7,5,5,6,5,6,3,5,6,7,3,2,4,5,5,2,2,4,6,2,4，存下局面。
- **輸入**：次手送 `{"operationId":"U46","gameId":"G","turnNumber":42,"columnNumber":3}`。
- **觀測通道**：回應中的 room；隨即唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)。
- **預期輸出**：200，moveCount=42，status=finished，result=connect_four、勝方次手，currentMemberId 與 turnNumber 均 null；保存完整欄序列 2,1,1,4,3,4,6,4,7,2,7,1,1,7,7,1,1,3,3,6,7,5,5,6,5,6,3,5,6,7,3,2,4,5,5,2,2,4,6,2,4,3。
- **必須不變**：已確認的 41 手與原席不變。
- **預期 Red**：回應或存值出現 draw 或 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-13 錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame、moves
- **意圖**：防止錯誤玩家寫入棋步
- **前置條件**：Fixture「空盤」；T0 內完成，保存前值。
- **輸入**：次手送 `{"operationId":"U19","gameId":"G","turnNumber":1,"columnNumber":1}`。
- **觀測通道**：首次唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)，並讀操作回應。
- **預期輸出**：409 WRONG_TURN；保存棋步仍為空盤。
- **必須不變**：持久棋局 G、棋步序列與勝方、席位及最後在線值與前值相同。
- **預期 Red**：HTTP 拒絕但資料層讀到新增的棋步。
- **需求依據**：FR-005、US1-5

#### BE-14 過期手數

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame、moves
- **意圖**：防止過期手數寫入棋步
- **前置條件**：Fixture「一手局」；T0 內完成，保存前值。
- **輸入**：次手送 `{"operationId":"U19","gameId":"G","turnNumber":1,"columnNumber":5}`。
- **觀測通道**：首次唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)，並讀操作回應。
- **預期輸出**：409 STALE_TURN；保存棋步仍為一手局。
- **必須不變**：持久棋局 G、棋步序列與勝方、席位及最後在線值與前值相同。
- **預期 Red**：HTTP 拒絕但資料層讀到新增的棋步。
- **需求依據**：FR-005、US1-5

#### BE-15 第七顆棋

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame、moves
- **意圖**：防止第七顆棋寫入棋步
- **前置條件**：Fixture「空盤」；交替下第 3 欄六手；T0 內完成，保存前值。
- **輸入**：先手送 `{"operationId":"U19","gameId":"G","turnNumber":7,"columnNumber":3}`。
- **觀測通道**：首次唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)，並讀操作回應。
- **預期輸出**：409 COLUMN_FULL；保存棋步仍為六顆交錯棋。
- **必須不變**：持久棋局 G、棋步序列與勝方、席位及最後在線值與前值相同。
- **預期 Red**：HTTP 拒絕但資料層讀到新增的棋步。
- **需求依據**：FR-005、US1-5

#### BE-16 欄號越界

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame、moves
- **意圖**：防止欄號越界寫入棋步
- **前置條件**：Fixture「空盤」；T0 內完成，保存前值。
- **輸入**：先手送 `{"operationId":"U19","gameId":"G","turnNumber":1,"columnNumber":0}`；獨立資料列為 `{"operationId":"U19","gameId":"G","turnNumber":1,"columnNumber":8}`。
- **觀測通道**：首次唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)，並讀操作回應。
- **預期輸出**：400 INVALID_COLUMN；保存棋步仍為空盤。
- **必須不變**：持久棋局 G、棋步序列與勝方、席位及最後在線值與前值相同。
- **預期 Red**：HTTP 拒絕但資料層讀到新增的棋步。
- **需求依據**：FR-005、US1-5

#### BE-17 終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame、moves
- **意圖**：防止終局後落子寫入棋步
- **前置條件**：Fixture「七手終局」；T0 內完成，保存前值。
- **輸入**：次手送 `{"operationId":"U19","gameId":"G","turnNumber":8,"columnNumber":3}`。
- **觀測通道**：首次唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)，並讀操作回應。
- **預期輸出**：409 GAME_FINISHED；保存棋步仍為七手連四。
- **必須不變**：持久棋局 G、棋步序列與勝方、席位及最後在線值與前值相同。
- **預期 Red**：HTTP 拒絕但資料層讀到新增的棋步。
- **需求依據**：FR-005、US1-5

#### BE-18 房外落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame、moves
- **意圖**：防止房外落子寫入棋步
- **前置條件**：Fixture「空盤」；T0 內完成，保存前值。
- **輸入**：小美送 `{"operationId":"U19","gameId":"G","turnNumber":1,"columnNumber":1}`。
- **觀測通道**：首次唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)，並讀操作回應。
- **預期輸出**：403 ROOM_FORBIDDEN；保存棋步仍為空盤。
- **必須不變**：持久棋局 G、棋步序列與勝方、席位及最後在線值與前值相同。
- **預期 Red**：HTTP 拒絕但資料層讀到新增的棋步。
- **需求依據**：FR-016

#### BE-19 等候離房釋位並清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`、members
- **意圖**：防止離房後留下舊席準備
- **前置條件**：Fixture「雙席等候房」；小明以 U3 準備。
- **輸入**：小華以 `{"operationId":"U4"}` 離開後重送；再讓小美以 `{"operationId":"U5","code":"C","nickname":"小美"}` 補位。
- **觀測通道**：離房及加入回應、每次離房後立即唯讀 members(R)、savedGame(R)。
- **預期輸出**：離房 200，重送回原 receipt 且 room=null；離房後只有小明且未準備；補位後小美取得空席，兩人都未準備，無棋局。
- **必須不變**：小明原席及房間識別不變。
- **預期 Red**：小明仍是已準備，補位後可能直接開局。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-20 原操作識別不得換輸入

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1、D2／`POST /api/online/rooms/{roomId}/ready`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止操作識別衝突被接受
- **前置條件**：Fixture「空盤」；先手用 U5 在第 7 欄落第一手。
- **輸入**：同一憑證以 `{"operationId":"U5","gameId":"G","turnNumber":1,"columnNumber":6}` 改欄，另在乾淨相同前提用 `{"operationId":"U5"}` 改做準備。
- **觀測通道**：HTTP 錯誤與 首次唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)，並讀操作回應。
- **預期輸出**：409 OPERATION_CONFLICT；第 7 欄原棋步仍是唯一一手。
- **必須不變**：持久棋局 G、棋步序列與勝方及席位時間維持。
- **預期 Red**：以 U5 的新輸入取得成功回應或留下新棋步。
- **需求依據**：FR-016

#### BE-21 取得當前同房狀態

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止雙席讀到不一致的已確認棋局
- **前置條件**：Fixture「一手局」
- **輸入**：T0 時原小明與小華分別同步同一 R。
- **觀測通道**：兩個 HTTP 回應。
- **預期輸出**：兩者 200，id、code、revision、status=playing、members、game 相同；youMemberId 分別為自己的會員識別，canAct=true；盤面只有欄 1 底格，moveCount=1，本輪次手，turnNumber=2。
- **必須不變**：原房間與原席位識別值、暱稱及顏色、同一棋局與已確認棋步。
- **預期 Red**：其中一個同步回傳空盤或錯誤回合。
- **需求依據**：FR-004、FR-015、US1-4

#### BE-22 舊操作重送仍回當前盤面

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、savedGame、moves
- **意圖**：防止重送舊操作時以原收據的舊棋盤代替當前快照
- **前置條件**：Fixture「空盤」；在 T0 讓小明以 operationId=U5、gameId=G、turnNumber=1、columnNumber=7 落子並保存首次回應。小華再以 operationId=U6、gameId=G、turnNumber=2、columnNumber=7 落子，確認第二手落在第 2 列並保存兩手。
- **輸入**：小明重送 operationId=U5、gameId=G、turnNumber=1、columnNumber=7。
- **觀測通道**：重送回應的 receipt 與 room；立即唯讀 savedGame(R)、moves(G)。
- **預期輸出**：200，receipt 等於 U5 原收據，仍為第 7 欄底格的第 1 手；room.game.moveCount=2，第 7 欄底兩格由下而上為紅、黃，輪到 M明，turnNumber=3。
- **必須不變**：G、先手、未終局且無勝方；保存棋步仍恰為 (1,7)、(2,7)。
- **預期 Red**：回原收據，保存棋步仍正確，但 room.game.moveCount=1 且輪到 M華。
- **需求依據**：FR-004、FR-005、FR-016

#### FE-01 建房至七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／「線上雙人」到終局
- **意圖**：防止兩個頁面得到不同的對局結果
- **前置條件**：環境「瀏覽器」；小明、小華獨立頁面；先手來源選小明。
- **輸入**：
  1. 小明點「線上雙人」，輸入暱稱小明，點「建立房間」。
  2. 小華輸入暱稱小華與小明頁取得的房碼，點「加入房間」。
  3. 兩頁各按「準備」，小華再送同一次。
  4. 小明、小華按 1、2、1、2、1、2、1 欄，每手等待兩頁確認後再下。
- **觀測通道**：兩頁房碼、自己座位、棋盤、回合、落子按鈕及結果文字。
- **預期輸出**：
  1. 顯示房碼、紅方小明及「等待朋友加入」。
  2. 同房兩席，暱稱一致，各自顯示正確座位。
  3. 同一局空盤，小明顯示「輪到你了」、小華顯示「等待對手落子」，只有小明可落。
  4. 前六手每次兩頁棋盤與手數相同、僅輪到者可落；第七手第 1 欄底部四顆紅棋及第 2 欄底部三顆黃棋，兩頁均顯示「小明獲勝」、七手，各欄停用。
- **必須不變**：兩頁確認同房後，房碼、座位與開局者維持到終局。
- **預期 Red**：第七手僅送出者看見小明獲勝，另一頁仍可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊盤

- **類型**：TDD Slice
- **介面／seam**：F2／兩頁棋盤
- **意圖**：防止較舊的同步回應倒退棋盤
- **前置條件**：環境「瀏覽器」；Fixture「瀏覽器空盤」。
- **輸入**：留置小華第 0 手的同步回應，讓小明落第 1 欄，交付小華較高 revision 的真同步回應並等第 1 手呈現。從舊回應交付前開始觀察畫面變動；只交付留置的舊回應，其他小華回應留置到本案觀測結束。
- **觀測通道**：舊回應交付時序、交付前後小華頁面的盤、手數、回合文字與欄按鈕，以及期間任何可見的盤面或回合變動。
- **預期輸出**：舊回應交付後仍顯示第 1 欄底格紅棋、1 手、「輪到你了」，有空位欄可用。
- **必須不變**：房碼、座位、棋盤、手數、回合與可落欄維持交付前值。
- **預期 Red**：舊回應交付後恢復空盤或顯示「等待對手落子」。
- **需求依據**：FR-004、US1-4

#### FE-03 保留同機雙人

- **類型**：TDD Slice
- **介面／seam**：F1／「同機雙人」
- **意圖**：防止模式選單無法繼續本機輪替
- **前置條件**：環境「瀏覽器」
- **輸入**：開啟「同機雙人」；按第 1 欄兩次。
- **觀測通道**：模式選單、棋盤及兩次落子後的回合。
- **預期輸出**：進入同機棋盤，第 1 欄底部兩顆依序紅、黃，再回到紅方。
- **必須不變**：兩手間同一棋盤及席色維持。
- **預期 Red**：第 2 手仍落紅。
- **需求依據**：FR-017、US1-8

#### FE-04 保留人機對戰

- **類型**：TDD Slice
- **介面／seam**：F1／「人機對戰」
- **意圖**：防止人機入口無法完成電腦回合
- **前置條件**：環境「瀏覽器」
- **輸入**：開啟「人機對戰」；玩家按第 4 欄，觀察電腦確認落子。
- **觀測通道**：玩家及電腦席位、盤面及欄控制。
- **預期輸出**：玩家棋與恰一顆合法電腦棋可見，電腦應手後輪到玩家。
- **必須不變**：先前確認的玩家棋位置保留。
- **預期 Red**：玩家棋已顯示，但整個回合沒有電腦棋，或多出兩顆電腦棋。
- **需求依據**：FR-017、US1-8

#### FE-05 人機應手期間停用欄位

- **類型**：TDD Slice
- **介面／seam**：F1／「人機對戰」與各欄操作
- **意圖**：防止電腦走棋尚未確認時玩家仍可提交第二手
- **前置條件**：環境「瀏覽器」；從模式選單開啟「人機對戰」空盤。
- **輸入**：玩家按第 4 欄；從按下前開始觀察控制狀態，在盤面顯示玩家棋而尚無電腦棋的區間嘗試以第 5 欄追加一手。
- **觀測通道**：兩席、每次可見棋盤與各欄按鈕狀態；觀察由玩家落子到電腦棋確認的過程。
- **預期輸出**：等待電腦走棋的畫面中所有欄停用；第 5 欄嘗試未形成第二顆玩家棋；電腦棋確認後才重新開放可用欄。
- **必須不變**：第 4 欄原玩家棋的位置不變。
- **預期 Red**：畫面仍在等電腦棋時有欄可用，或已顯示第二顆玩家棋。
- **需求依據**：FR-017、US1-8

#### FE-06 線上畫面設計

- **類型**：TDD Slice
- **介面／seam**：F1、F2／等候房及棋盤
- **意圖**：防止線上棋盤不採用指定視覺
- **前置條件**：環境「瀏覽器」；Fixture「瀏覽器空盤」。
- **輸入**：在小明頁落第 1 欄、小華頁落第 2 欄後查看棋盤。
- **觀測通道**：兩頁可見棋盤、背景與棋子的呈現樣式、有效字型與欄可聚焦狀態。
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C，字體堆疊為 system-ui、-apple-system、BlinkMacSystemFont、sans-serif；欄可鍵盤聚焦。
- **必須不變**：兩頁房碼與原席不變。
- **預期 Red**：線上模式缺指定紅黃棋、深藍背景或系統字型。
- **需求依據**：FR-018、US1-8

#### FE-07 已滿與失效的進房回饋

- **類型**：TDD Slice
- **介面／seam**：F1／「加入房間」
- **意圖**：防止無法入房時缺少原因
- **前置條件**：環境「瀏覽器」；兩個獨立資料列分別用 Fixture「雙席等候房」與「已關房」。
- **輸入**：小美填暱稱與該房 C，按「加入房間」。
- **觀測通道**：小美表單及房間資訊區；原房另以唯讀 members(R) 核對有效席。
- **預期輸出**：房滿顯示「房間已滿」；已關房顯示「找不到房間，或房碼已失效」。兩列均沒有小美的房內席位。
- **必須不變**：只觀察原房的有效座位集合，分別維持兩席與空。
- **預期 Red**：其中一個拒絕沒有對應提示。
- **需求依據**：FR-002、US1-2

#### FE-08 本機第一手同步門檻

- **類型**：TDD Slice
- **介面／seam**：F2、B3／兩頁真服務落子
- **意圖**：防止已確認第一手超過 2 秒才同步
- **前置條件**：環境「瀏覽器」；Fixture「瀏覽器空盤」；環境「延遲量測」。
- **輸入**：小明按第 1 欄一次，記錄其落子成功回應完整到達與小華出現該手和新回合的時點。
- **觀測通道**：同一單調時間軸的 200 回應、對手頁棋盤與回合。
- **預期輸出**：對手顯示第 1 欄底格紅棋、1 手及「輪到你了」，時間差 ≤ 2,000 ms；若頁面已同步，延遲為 0。
- **必須不變**：房碼、席位、先手不變。
- **預期 Red**：2,000 ms 時對手仍缺棋子或新回合。
- **需求依據**：NFR-001、SC-002、FR-004、US1-4

### US2 離線後在期限內續局

#### DB-03 定時評估先等候後作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止無請求時兩席到期仍未保存裁定
- **前置條件**：Fixture「一手局」；環境「隔離交易」；先由小明在 T0+10 s 呼叫 sync(R,H明,Clock)，小華保持 T0。
- **輸入**：在 T0+30 s 與 T0+40 s 依序執行 assessRooms(Clock)。
- **觀測通道**：每次呼叫後以獨立連線先讀 savedGame(R) 與 members(R)，各步之間無其他命令。
- **預期輸出**：30 秒仍為 in_progress、勝方空；40 秒已保存 void、勝方空，棋步完整。
- **必須不變**：兩席最後在線時間（UTC）分別為 T0+10 s 與 T0；G、先手及首手不變。
- **預期 Red**：40 秒評估後獨立讀取仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-04 準時原席同步才續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止期限內原席成功同步卻未保存新的在線時間
- **前置條件**：Fixture「一手局」；環境「隔離交易」；小明先在 T0+25.001 s 呼叫 sync(R,H明,Clock)，小華保持 T0；把時間推到 T0+29.999 s。
- **輸入**：小華呼叫 sync(R,H華,Clock)。
- **觀測通道**：sync 回傳及立即獨立查 members(R)、savedGame(R)。
- **預期輸出**：Membership.memberId 是小華，Membership.room.status=playing。savedGame(R) 仍為 G、先手小明、唯一棋步 (1,1)、in_progress，依此重建為下一手小華；members(R) 的小華最後在線等於 T0+29.999 s。
- **必須不變**：小明最後在線仍為 T0+25.001 s；棋局、首手及結果不變。
- **預期 Red**：已成功回到房間但最後在線仍是 T0。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-3

#### DB-05 無請求時保存在線者逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止獨立評估漏存在線對手的 timeout 勝局
- **前置條件**：Fixture「期限用一手局」資料列 A（Store）；環境「隔離交易」。T0+25.001 s 同步後先唯讀確認 G 仍為 in_progress。
- **輸入**：在各自新房內，將 Clock 推至 T0+30 s 或 T0+30.000001 s，單獨執行 assessRooms(Clock) 一次。
- **觀測通道**：呼叫完成後第一批獨立唯讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：兩個時點均已保存 G 的 timeout，勝方 M明。
- **必須不變**：先手 M明、唯一棋步 (1,1) 與兩席原身分及在線時間 T0+25.001 s、T0。
- **預期 Red**：首讀仍為 in_progress、無勝方，或保存 void。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 到期時落子命令的獨立保存

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止落子交易拒絕後漏存適用的期限裁定
- **前置條件**：Fixture「期限用一手局」資料列 A～E（Store）；環境「隔離交易」。最後一次前置同步後唯讀確認仍無終局。
- **輸入**：各資料列在 T0+30 s 由小華呼叫 play(R,H華,U20,Q20,G,2,2,T0+30 s)。
- **觀測通道**：命令是否接受新棋步、首批獨立唯讀 savedGame(R)、moves(G)、members(R)。HTTP 拒絕代碼由 BE-23、BE-26、BE-29、BE-32、BE-35 驗證。
- **預期輸出**：各列均無新的落子。A 為 timeout、M明勝；B 為 in_progress、勝方空；C 為 void、勝方空；D 為 timeout、M華勝；E 為 in_progress、勝方空。
- **必須不變**：G、先手、唯一棋步 (1,1)、兩位原席及各列最後在線時間維持前值。
- **預期 Red**：命令拒絕而 A、C 或 D 首讀仍為 in_progress；B、E 若誤存勝負或第二手亦會失敗。
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-07 到期時離房命令的獨立保存

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、moves、members
- **意圖**：防止離房交易漏掉應先完成的期限判定
- **前置條件**：Fixture「期限用一手局」資料列 A～E（Store）；環境「隔離交易」。最後一次前置同步後唯讀確認仍無終局。
- **輸入**：各資料列在 T0+30 s 由小華呼叫 leave(R,H華,U20,Q20,Clock)。
- **觀測通道**：命令回傳與首批獨立唯讀 savedGame(R)、moves(G)、members(R)。HTTP 授權、離開回應及錯誤由 BE-24、BE-27、BE-30、BE-33、BE-36 驗證。
- **預期輸出**：A、B、C 小華沒有離席，保存結果各為 timeout 且 M明勝、in_progress 且無勝方、void 且無勝方。D 小華離席，保存 timeout、M華勝。E 小華離席，保存 resignation、M明勝。
- **必須不變**：G、先手、唯一棋步 (1,1)、小明原席及其各列在線時間。A、B、C 的小華原席及在線時間也不變。
- **預期 Red**：A 或 C 拒絕後仍保存 in_progress；D 離開後保存 resignation 且 M明勝；E 離開後保存 timeout 且 M華勝。
- **需求依據**：FR-008、FR-010、FR-015、US2-1、US2-4

#### DB-08 到期時同步命令的獨立保存

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、moves、members
- **意圖**：防止期限邊界原席同步漏存適用的終局
- **前置條件**：Fixture「期限用一手局」資料列 A～E（Store）；環境「隔離交易」。最後一次前置同步後唯讀確認仍無終局。
- **輸入**：各資料列於 T0+30 s 由小華呼叫 sync(R,H華,Clock)。
- **觀測通道**：Membership.memberId、room.status、game 與首批獨立唯讀 savedGame(R)、moves(G)、members(R)。資格和快照欄位另由 BE-25、BE-28、BE-31、BE-34、BE-37 驗證。
- **預期輸出**：回傳原 M華，回傳與首讀的棋局結果及勝方一致。A 為 finished、timeout、M明；B 為 paused、in_progress、無勝方；C 為 finished、void、無勝方；D、E 為 finished、timeout、M華。E 由原暫離席同步返回時應勝，先以舊時間判定其仍具資格。
- **必須不變**：G、先手、唯一棋步 (1,1)、兩原席；小明時戳各列維持前值。A、B、C 已過期的小華保持 T0。
- **預期 Red**：E 的 Membership 或首讀仍是 in_progress、無勝方，A、C 或 D 的首讀漏存已回傳的終局，或過期 A～C 的小華時戳刷新為 T0+30 s。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 無掃描時五秒落子邊界

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、play、savedGame、moves、members
- **意圖**：防止落子交易依賴掃描才能拒絕剛滿五秒的對手路徑
- **前置條件**：Fixture「一手局」；環境「隔離交易」；小華以 sync(R,H華,Clock) 在 T0+1 s 同步，小明維持 T0。
- **輸入**：各用獨立房間，在 T0+4.999 s 與 T0+5 s 呼叫 play(R,H華,U20,Q20,G,2,2,該時點)。
- **觀測通道**：命令回傳或拒絕；各自首批獨立唯讀 savedGame(R)、moves(G)、members(R)；HTTP 代碼由 BE-38 驗證。
- **預期輸出**：4.999 s 接受並保存 (1,1)、(2,2)；5 s 拒絕且只保存 (1,1)。兩列均為 G、in_progress、無勝方。
- **必須不變**：先手、第一手、兩原席，以及小明 T0、小華 T0+1 s。
- **預期 Red**：5 s 第一次讀取已保存 (2,2)。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-23 在線對手／落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止資料列 A 的原席落子忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 A（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華送 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}` 到 `POST /api/online/rooms/{roomId}/moves`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED。首次讀取保存的 G、唯一棋步 (1,1)、result=timeout、勝方小明。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+25.001 s、T0+0 s。
- **預期 Red**：回應仍是 403，但保存結果為 in_progress、無勝方，或錯誤接受而保存 (2,2)。
- **需求依據**：FR-010、US2-4、FR-005

#### BE-24 在線對手／離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止資料列 A 的原席離房忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 A（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華送 `{"operationId":"U20"}` 到 `POST /api/online/rooms/{roomId}/leave`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED，兩位原席仍由 members(R) 讀到。首次讀取保存的 G、唯一棋步 (1,1)、result=timeout、勝方小明。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+25.001 s、T0+0 s。
- **預期 Red**：回應仍是 403，但保存結果為 in_progress、無勝方，或成員清單已失去小華。
- **需求依據**：FR-010、US2-4

#### BE-25 在線對手／同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止資料列 A 的原席同步忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 A（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華以無 body 請求 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：200，回應 id=R、youMemberId=M華、canAct=false、status=finished。game.id=G、moveCount=1、唯一棋子為第 1 欄底格紅棋，game.result=timeout、winnerMemberId=M明；獨立首讀保存同一 G、棋步 (1,1) 與相同結果及勝方。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+25.001 s、T0+0 s。
- **預期 Red**：回應或首讀仍為 in_progress、無勝方，或小華的最後在線已改為 T0+30 s。
- **需求依據**：FR-010、US2-4

#### BE-26 仍離線對手／落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止資料列 B 的原席落子忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 B（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華送 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}` 到 `POST /api/online/rooms/{roomId}/moves`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED。首次讀取保存的 G、唯一棋步 (1,1)、result=in_progress、勝方空。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+10 s、T0+0 s。
- **預期 Red**：回應為 409 GAME_PAUSED 取代 403 RECONNECT_EXPIRED，或首次讀取多了 (2,2)。
- **需求依據**：FR-010、US2-4、FR-005

#### BE-27 仍離線對手／離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止資料列 B 的原席離房忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 B（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華送 `{"operationId":"U20"}` 到 `POST /api/online/rooms/{roomId}/leave`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED，兩位原席仍由 members(R) 讀到。首次讀取保存的 G、唯一棋步 (1,1)、result=in_progress、勝方空。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+10 s、T0+0 s。
- **預期 Red**：回應為 200，首次讀取為 resignation 且勝方小明，或小華已不在成員清單。
- **需求依據**：FR-010、US2-4

#### BE-28 仍離線對手／同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止資料列 B 的原席同步忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 B（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華以無 body 請求 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：200，回應 id=R、youMemberId=M華、canAct=false、status=paused。game.id=G、moveCount=1、唯一棋子為第 1 欄底格紅棋，game.result=in_progress、winnerMemberId=null；獨立首讀保存同一 G、棋步 (1,1) 與相同結果及勝方。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+10 s、T0+0 s。
- **預期 Red**：回應 status=playing、canAct=true，或小華的最後在線已改為 T0+30 s。
- **需求依據**：FR-010、US2-4

#### BE-29 兩席同到期／落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止資料列 C 的原席落子忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 C（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華送 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}` 到 `POST /api/online/rooms/{roomId}/moves`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED。首次讀取保存的 G、唯一棋步 (1,1)、result=void、勝方空。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+0 s、T0+0 s。
- **預期 Red**：回應仍是 403，但保存結果為 in_progress、無勝方。
- **需求依據**：FR-010、US2-4、FR-005

#### BE-30 兩席同到期／離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止資料列 C 的原席離房忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 C（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華送 `{"operationId":"U20"}` 到 `POST /api/online/rooms/{roomId}/leave`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：403 RECONNECT_EXPIRED，兩位原席仍由 members(R) 讀到。首次讀取保存的 G、唯一棋步 (1,1)、result=void、勝方空。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+0 s、T0+0 s。
- **預期 Red**：回應仍是 403，但保存結果為 in_progress、無勝方，或成員清單已失去小華。
- **需求依據**：FR-010、US2-4

#### BE-31 兩席同到期／同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止資料列 C 的原席同步忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 C（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華以無 body 請求 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：200，回應 id=R、youMemberId=M華、canAct=false、status=finished。game.id=G、moveCount=1、唯一棋子為第 1 欄底格紅棋，game.result=void、winnerMemberId=null；獨立首讀保存同一 G、棋步 (1,1) 與相同結果及勝方。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+0 s、T0+0 s。
- **預期 Red**：回應或首讀仍為 in_progress，或小華的最後在線已改為 T0+30 s。
- **需求依據**：FR-010、US2-4

#### BE-32 在線原席面對到期／落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止資料列 D 的原席落子忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 D（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華送 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}` 到 `POST /api/online/rooms/{roomId}/moves`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：409 GAME_FINISHED。首次讀取保存的 G、唯一棋步 (1,1)、result=timeout、勝方小華。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+0 s、T0+25.001 s。
- **預期 Red**：回應為 409 GAME_PAUSED，或首讀結果仍為 in_progress、無勝方。
- **需求依據**：FR-010、US2-4、FR-005

#### BE-33 在線原席面對到期／離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止資料列 D 的原席離房忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 D（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華送 `{"operationId":"U20"}` 到 `POST /api/online/rooms/{roomId}/leave`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：200，members(R) 只剩小明，receipt 的 roomId=R、memberId=M華、operationId=U20。首次讀取保存的 G、唯一棋步 (1,1)、result=timeout、勝方小華。
- **必須不變**：G、先手、首手及手數相同；仍在房的原席及其最後在線值維持 T0。
- **預期 Red**：原席離開且回 200，但保存的是 resignation、小明勝，或保存結果仍為 in_progress。
- **需求依據**：FR-010、US2-4

#### BE-34 在線原席面對到期／同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止資料列 D 的原席同步忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 D（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華以無 body 請求 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：200，回應 id=R、youMemberId=M華、canAct=true、status=finished。game.id=G、moveCount=1、唯一棋子為第 1 欄底格紅棋，game.result=timeout、winnerMemberId=M華；獨立首讀保存同一 G、棋步 (1,1) 與相同結果及勝方。
- **必須不變**：G、先手、第一手、手數及已到期小明最後在線 T0 相同。
- **預期 Red**：回應或首讀仍為 in_progress、無勝方，或錯誤更新小明至 T0+30 s。
- **需求依據**：FR-010、US2-4

#### BE-35 暫離原席面對到期／落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止資料列 E 的原席落子忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 E（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華送 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}` 到 `POST /api/online/rooms/{roomId}/moves`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：409 GAME_PAUSED。首次讀取保存的 G、唯一棋步 (1,1)、result=in_progress、勝方空。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+0 s、T0+10 s。
- **預期 Red**：回應為 200 且多寫 (2,2)，或未經同步即把小華更新至 T0+30 s。
- **需求依據**：FR-010、US2-4、FR-005

#### BE-36 暫離原席面對到期／離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止資料列 E 的原席離房忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 E（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華送 `{"operationId":"U20"}` 到 `POST /api/online/rooms/{roomId}/leave`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：200，members(R) 只剩小明，receipt 的 roomId=R、memberId=M華、operationId=U20。首次讀取保存的 G、唯一棋步 (1,1)、result=resignation、勝方小明。
- **必須不變**：G、先手、首手及手數相同；仍在房的原席及其最後在線值維持 T0。
- **預期 Red**：回應為 200 且小華已離開，但保存為 timeout、小華勝，或未保存 resignation、小明勝。
- **需求依據**：FR-010、US2-4、FR-008

#### BE-37 暫離原席面對到期／同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止資料列 E 的原席同步忽略到期後應有的結果
- **前置條件**：Fixture「期限用一手局」資料列 E（HTTP）；時鐘到 T0+30 s 前不送其他請求。
- **輸入**：小華以無 body 請求 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：目標 HTTP 回應；回應後先以獨立連線唯讀 savedGame(R)、moves(G)、members(R)，觀測前不執行同步、重試或其他命令。
- **預期輸出**：200，回應 id=R、youMemberId=M華、canAct=true、status=finished。game.id=G、moveCount=1、唯一棋子為第 1 欄底格紅棋，game.result=timeout、winnerMemberId=M華；獨立首讀保存同一 G、棋步 (1,1) 與相同結果及勝方。
- **必須不變**：G、先手、第一手、手數及已到期小明最後在線 T0 相同。
- **預期 Red**：回應或首批已提交讀值仍是 in_progress、無勝方，或錯誤更新小明至 T0+30 s。
- **需求依據**：FR-010、US2-4

#### BE-38 五秒門檻拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／`POST /api/online/rooms/{roomId}/moves`、savedGame、members
- **意圖**：防止剛滿五秒時在線對手仍能行棋
- **前置條件**：Fixture「一手局」；於 T0+0 s 令小明同步，於 T0+1 s 令小華同步；此前兩席仍在期限內。本案分開建房，在 T0+4.999 s、T0+5 s 各測一次。
- **輸入**：小華送 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：首次唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)，並讀操作回應。
- **預期輸出**：4.999 秒 200，保存第二手即欄 2 底格黃棋；5 秒 409 GAME_PAUSED，仍一手、in_progress，無勝方；兩列落子均沒有續期。
- **必須不變**：G、先手、第一手及時戳（小明 T0、小華 T0+1 s）不變。
- **預期 Red**：5 秒時保存第二手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-39 主動認輸及重播

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、savedGame
- **意圖**：防止對局中離房未保存對手獲勝
- **前置條件**：Fixture「一手局」；兩席在線；T0。
- **輸入**：小明送 `{"operationId":"U20"}`，讀取後再重送同一請求。
- **觀測通道**：兩次 HTTP 回應與各次後首讀 savedGame(R)、members(R)。
- **預期輸出**：首次為 200，對手小華勝、resignation 已保存，原席退房；重送回原 receipt 且 room=null。
- **必須不變**：G、首手、先手、首次裁定在重送後不變。
- **預期 Red**：回應 200 但保存結果仍 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-40 已裁定的結果不被改寫

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止後續離房或時間判定覆寫連四結果
- **前置條件**：Fixture「七手終局」。
- **輸入**：小華在 T0 送 `{"operationId":"U20"}` 離房；推至 T0+40 s 由小明原身分同步。
- **觀測通道**：每步後獨立讀 savedGame(R)、moves(G)，另讀同步回應。
- **預期輸出**：依序可見小明 connect_four、七手及無下一回合。
- **必須不變**：首次裁定、勝方及七手完整序列不變。
- **預期 Red**：變成 resignation、timeout 或 void。
- **需求依據**：FR-006、FR-010、FR-015、FR-016

#### BE-41 服務重啟保留期限與棋局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、savedGame、members
- **意圖**：防止重啟消除已確認棋局與重連期限
- **前置條件**：Fixture「一手局」；小華在 T0+25.001 s 用原身分同步，小明維持 T0；T0+26 s 關閉 HTTP context，同一資料庫保留。
- **輸入**：在獨立資料列於 T0+29.999 s、T0+30 s 重啟，原小明帶原憑證同步。
- **觀測通道**：關閉前、重啟後首個同步前、首個同步回應後分別以獨立連線讀 savedGame(R)、moves(G)、members(R)；另讀同步回應。重啟後先等服務可用並完成唯讀，再送原小明同步。
- **預期輸出**：兩列的首個同步前，兩席最後在線仍為 T0、T0+25.001 s，保存 G 與 (1,1)。29.999 s 的同步回原座位、第一手、下一手小華、playing，小明更新至 T0+29.999 s。30 s 的同步回原座位、canAct=false、finished、timeout、小華獲勝；首次讀取亦見 timeout、小華勝，小明時戳仍為 T0。
- **必須不變**：G、第一手、先手及小華的在線值 T0+25.001 s 不變。
- **預期 Red**：30 s 過期者獲得新的有效期限，或原棋步消失。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-42 房碼不授權接回席位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／加入、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房碼持有人取得離線原席位
- **前置條件**：Fixture「一手局」；小明暫離 5 秒、小華仍在線。
- **輸入**：小美以 `{"operationId":"U20","code":"C","nickname":"小美"}` 嘗試加入，再以小美身分同步 R。
- **觀測通道**：兩次 HTTP 回應，並在操作前與各回應後獨立唯讀 members(R)、savedGame(R)。
- **預期輸出**：加入 409 且被拒絕，沒有原席；同步 403 ROOM_FORBIDDEN，回應無房間快照。
- **必須不變**：原房兩席、棋局及最後在線值不變。
- **預期 Red**：第三席取得小明的 youMemberId 或任何原棋局快照。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-43 只有同步更新在線時間

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`、members
- **意圖**：防止合法落子被當成重新確認在線
- **前置條件**：Fixture「一手局」；兩席原最後在線為 T0，將時間推到 T0+4 s。
- **輸入**：小華以 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}` 落子；首次讀取後小華才同步。
- **觀測通道**：落子及同步 HTTP 回應；兩次後分別立即唯讀 members(R)、moves(G)。
- **預期輸出**：落子 200 且保存 (2,2)，小華仍為 T0；之後同步成功，小華才變為 T0+4 s。
- **必須不變**：小明在線時間維持 T0，兩手棋步在同步前後一致。
- **預期 Red**：一落子就把小華時戳寫成 T0+4 s。
- **需求依據**：FR-005、FR-010

#### FE-09 隔離連線後續局或逾期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／原頁斷線與重整
- **意圖**：防止斷線回復時丟失既有盤面
- **前置條件**：環境「瀏覽器」；兩個獨立房間各用 Fixture「瀏覽器一手局」。
- **輸入**：
  1. 兩組房間各隔離下一手小華的連線；小明到 T0+5 s 同步後觀察等待；兩組再於 T0+25.001 s 確認小明成功同步。在相應返回請求前凍結受控業務時間。
  2. 第一組讓小華在 T0+29.999 s 恢復連線並重整原分頁。
  3. 第二組直到 T0+30 s 才恢復小華連線與重整。
- **觀測通道**：原頁雙席、盤面、操作控制及可見結果；以小華斷開前最後一次成功同步的受控時點為 T0；確認小明末次同步在 T0+25.001 s。
- **預期輸出**：
  1. 小明在兩組均看到「等待重連」、一手棋盤及欄位停用。
  2. 兩頁取回同房原席、同一手棋盤，只有小華顯示「輪到你了」並可落子。
  3. 兩頁都顯示「小明獲勝。對手重連已逾時」，棋盤為一手且停用所有欄。
- **必須不變**：兩組各自房碼、座位、紅棋落點與已確認的手數保持。
- **預期 Red**：29.999 秒重整後成為新席，或 30 秒回到可行棋。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-10 認輸提示與鎖盤

- **類型**：TDD Slice
- **介面／seam**：F3、F2／「離開房間」
- **意圖**：防止對手看不到認輸裁定
- **前置條件**：環境「瀏覽器」；Fixture「瀏覽器一手局」。
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小明的確認提示、小華結果及各欄操作狀態。
- **預期輸出**：小華顯示「小華獲勝。小明已認輸」並停用各欄。
- **必須不變**：小華的原席與已確認一手不變。
- **預期 Red**：小華仍在等落子且欄可操作。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-44 訊息上限內按碼位保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法的 100 碼位被當成超長
- **前置條件**：Fixture「一手局」；時間 T0+4 s；該房無訊息。
- **輸入**：小明送 messageText 分別為一個「好」、99 個「🙂」、100 個「🙂」，每列各用新房與 `{"operationId":"U20"}` 的操作識別。
- **觀測通道**：發送回應、兩席 GET 及 POST 之後、任何同步之前用 members(R)、savedGame(R)；POST room.game 比對回合。
- **預期輸出**：200，首筆 sequenceNumber=1，兩席 GET 的唯一一筆含原全文、小明及原 memberId；無時戳變更。
- **必須不變**：持久棋局 G、棋步序列與勝方、兩席最後在線均為 T0，原回合仍為小華。
- **預期 Red**：100 個「🙂」被誤以 UTF-16 單位計數而遭拒。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、US3-1

#### BE-45 拒絕純空白

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白形成一筆訊息
- **前置條件**：Fixture「已有一則訊息」；兩席在線。
- **輸入**：小華送 `{"operationId":"U21","messageText":"  "}`。
- **觀測通道**：POST 錯誤與立即由原成員 GET。
- **預期輸出**：400 MESSAGE_BLANK，訊息仍只有第 1 則，順序、文字與暱稱同前。
- **必須不變**：原訊息內容與序號相同。
- **預期 Red**：錯誤回應後 GET 有空白項目。
- **需求依據**：FR-013、US3-2

#### BE-46 拒絕 101 碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止超長訊息被截斷後保存
- **前置條件**：Fixture「已有一則訊息」；兩席在線。
- **輸入**：小華送 messageText 為 101 個「好」、operationId=U21。
- **觀測通道**：POST 錯誤與立即由小明 GET。
- **預期輸出**：400 MESSAGE_TOO_LONG，原訊息清單維持。
- **必須不變**：第 1 則訊息的序號、文字和暱稱不變。
- **預期 Red**：GET 多出被截成 100 個字的訊息。
- **需求依據**：FR-013、US3-2

#### BE-47 房外讀取無資料

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證讀到聊天室
- **前置條件**：Fixture「已有一則訊息」。
- **輸入**：小美持自己憑證與 R 讀取訊息，另以無憑證讀同一 R。
- **觀測通道**：兩個 GET 錯誤及小明原身分 GET。
- **預期輸出**：房外 403 ROOM_FORBIDDEN，缺憑證 401 UNAUTHORIZED；回應完全不含房間及訊息資料。
- **必須不變**：小明仍讀到原清單。
- **預期 Red**：小美回應含原訊息文字或發訊者。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-48 房外寫入無新訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證寫入聊天室
- **前置條件**：Fixture「已有一則訊息」。
- **輸入**：小美送 `{"operationId":"U21","messageText":"房外"}`。
- **觀測通道**：POST 錯誤及小明立即 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，清單仍僅原成員的第 1 則。
- **必須不變**：原訊息完整值不變。
- **預期 Red**：POST 遭拒時小明仍讀到「房外」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-49 訊息重送與同房排序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止相同訊息請求占用第二筆序號
- **前置條件**：Fixture「已有一則訊息」。
- **輸入**：小華送 `{"operationId":"U21","messageText":"收到"}` 兩次重疊請求；其後小明送 `{"operationId":"U22","messageText":"開始吧"}`。
- **觀測通道**：各操作回應的 receipt、room.game、room.members；兩原席各 GET；發送前後的 savedGame(R)。
- **預期輸出**：兩個小華回應都為 200，receipt 相同，receipt.message.sequenceNumber=2；兩席 GET 順序精確為小明「你好」(1)、小華「收到」(2)、小明「開始吧」(3)。
- **必須不變**：持久棋局 G、棋步序列與勝方、第一則訊息與房間席位不變。
- **預期 Red**：「收到」出現兩次，或兩席排序不同。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-50 重啟讀回終局及已保存訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`、savedGame
- **意圖**：防止重啟後只恢復棋局而失去訊息順序
- **前置條件**：Fixture「七手終局」；依次小明送 U20「你好」、小華送 U21「收到」並確認讀取；在 T0 停止服務。
- **輸入**：保留同一資料庫在 T0+1 s 重啟，以原憑證先 GET 訊息，然後雙方同步。
- **觀測通道**：重啟後首次 GET、同步回應與 savedGame(R)。
- **預期輸出**：訊息為小明「你好」(1)、小華「收到」(2)；兩席取回自己原座位、7 手盤、connect_four、小明勝、回合空。
- **必須不變**：原房間與原席位識別值、暱稱及顏色、已確認的七手、裁定、原訊息與排序。
- **預期 Red**：重啟後訊息為空或順序顛倒。
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-51 在線對手／發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止資料列 A 的發訊息請求繞過期限裁定
- **前置條件**：Fixture「期限用一手局」資料列 A（HTTP）；房間尚無訊息，時鐘到 T0+30 s 才送目標發送請求。
- **輸入**：小華送 `{"operationId":"U20","messageText":"還在嗎？"}` 到 `POST /api/online/rooms/{roomId}/messages`。
- **觀測通道**：目標回應；回應後第一批獨立唯讀 savedGame(R)、moves(G)、members(R)；接著以仍有會籍的原席小明 GET /api/online/rooms/{roomId}/messages。期間不執行同步、重試、離房或落子。
- **預期輸出**：403 RECONNECT_EXPIRED，錯誤回應不含房間快照或訊息。獨立首讀保存 G、唯一棋步 (1,1)、result=timeout、勝方 M明。原席 GET 為 200，messages 為空。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+25.001 s、T0+0 s。
- **預期 Red**：即使 POST 回 403，首讀尚未保存 timeout 或勝方錯誤，或 GET 讀到小華新增的「還在嗎？」。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-52 仍離線對手／發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止資料列 B 的發訊息請求繞過期限裁定
- **前置條件**：Fixture「期限用一手局」資料列 B（HTTP）；房間尚無訊息，時鐘到 T0+30 s 才送目標發送請求。
- **輸入**：小華送 `{"operationId":"U20","messageText":"還在嗎？"}` 到 `POST /api/online/rooms/{roomId}/messages`。
- **觀測通道**：目標回應；回應後第一批獨立唯讀 savedGame(R)、moves(G)、members(R)；接著以仍有會籍的原席小明 GET /api/online/rooms/{roomId}/messages。期間不執行同步、重試、離房或落子。
- **預期輸出**：403 RECONNECT_EXPIRED，錯誤回應不含房間快照或訊息。獨立首讀保存 G、唯一棋步 (1,1)、result=in_progress、勝方 null。原席 GET 為 200，messages 為空。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+10 s、T0+0 s。
- **預期 Red**：即使 POST 回 403，首讀錯把暫離小明判為 timeout 勝方，或 GET 讀到小華新增的「還在嗎？」。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-53 兩席同到期／發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止資料列 C 的發訊息請求繞過期限裁定
- **前置條件**：Fixture「期限用一手局」資料列 C（HTTP）；房間尚無訊息，時鐘到 T0+30 s 才送目標發送請求。
- **輸入**：小華送 `{"operationId":"U20","messageText":"還在嗎？"}` 到 `POST /api/online/rooms/{roomId}/messages`。
- **觀測通道**：目標回應；回應後第一批獨立唯讀 savedGame(R)、moves(G)、members(R)；接著以仍有會籍的原席小明 GET /api/online/rooms/{roomId}/messages。期間不執行同步、重試、離房或落子。
- **預期輸出**：403 RECONNECT_EXPIRED，錯誤回應不含房間快照或訊息。獨立首讀保存 G、唯一棋步 (1,1)、result=void、勝方 null。原席 GET 為 200，messages 為空。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+0 s、T0+0 s。
- **預期 Red**：即使 POST 回 403，首讀仍保存 in_progress，或 GET 讀到小華新增的「還在嗎？」。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-54 在線原席面對到期／發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止資料列 D 的發訊息請求繞過期限裁定
- **前置條件**：Fixture「期限用一手局」資料列 D（HTTP）；房間尚無訊息，時鐘到 T0+30 s 才送目標發送請求。
- **輸入**：小華送 `{"operationId":"U20","messageText":"還在嗎？"}` 到 `POST /api/online/rooms/{roomId}/messages`。
- **觀測通道**：目標回應；回應後第一批獨立唯讀 savedGame(R)、moves(G)、members(R)；接著以仍有會籍的原席小華 GET /api/online/rooms/{roomId}/messages。期間不執行同步、重試、離房或落子。
- **預期輸出**：200，room.status=finished、game.result=timeout、winnerMemberId=M華、moveCount=1，盤面只有第 1 欄底格紅棋，currentMemberId 與 turnNumber 皆為 null。獨立首讀保存 G、唯一棋步 (1,1)、result=timeout、勝方 M華。receipt.message 與房間快照及 GET 的唯一一筆相同：sequenceNumber=1、senderMemberId=M華、nickname=小華、messageText=還在嗎？。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+0 s、T0+25.001 s。
- **預期 Red**：發送回 200，但首讀仍保存 in_progress、勝方空，或 GET 清單少了第 1 則訊息。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-55 暫離原席面對到期／發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止資料列 E 的發訊息請求繞過期限裁定
- **前置條件**：Fixture「期限用一手局」資料列 E（HTTP）；房間尚無訊息，時鐘到 T0+30 s 才送目標發送請求。
- **輸入**：小華送 `{"operationId":"U20","messageText":"還在嗎？"}` 到 `POST /api/online/rooms/{roomId}/messages`。
- **觀測通道**：目標回應；回應後第一批獨立唯讀 savedGame(R)、moves(G)、members(R)；接著以仍有會籍的原席小華 GET /api/online/rooms/{roomId}/messages。期間不執行同步、重試、離房或落子。
- **預期輸出**：200，room.status=paused、game.result=in_progress、winnerMemberId=null、moveCount=1，盤面只有第 1 欄底格紅棋；暫停回合欄位允許空值，保留原回合時為 M華、第 2 手。獨立首讀保存 G、唯一棋步 (1,1)、result=in_progress、勝方 null。receipt.message 與房間快照及 GET 的唯一一筆相同：sequenceNumber=1、senderMemberId=M華、nickname=小華、messageText=還在嗎？。
- **必須不變**：G、先手、首手及手數相同；兩席最後在線時間（UTC）仍各為 T0+0 s、T0+10 s。
- **預期 Red**：發送回 200，但首讀出現 timeout 或回應 status=playing，或 GET 清單少了第 1 則訊息。
- **需求依據**：FR-010、FR-012、FR-015

#### FE-11 同房聊天及原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／兩個房內頁及房外頁
- **意圖**：防止聊天及重整破壞已確認的棋局與訊息順序
- **前置條件**：環境「瀏覽器」；Fixture「瀏覽器一手局」，小美用第三個獨立頁。
- **輸入**：
  1. 小明輸入「你好」並傳送，兩頁看到後小華再輸入「收到」並傳送。
  2. 小美只持房碼嘗試加入並讀訊息。
  3. 小華重整自己的原頁，等待原席恢復。
- **觀測通道**：兩原頁聊天清單、房外頁及讀取回應、兩頁棋盤與回合。
- **預期輸出**：
  1. 兩頁同序顯示小明「你好」、小華「收到」。
  2. 小美無席位，讀取被拒，房外頁和回應均顯示 0 則該房訊息。
  3. 小華同步的 id、youMemberId 與重整前相同，兩頁仍顯示同序兩則與原一手棋盤，手數為 1，小華可下下一手。
- **必須不變**：原房間與原席位識別值、暱稱及顏色、第一手盤面及輪替相同。
- **預期 Red**：重整後對話順序或回合不同，或房外看到房內文字。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-12 以文字顯示標記

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止標記符號被渲染成元素
- **前置條件**：環境「瀏覽器」；Fixture「瀏覽器一手局」。
- **輸入**：小華輸入並傳送 `<b>將軍</b>`。
- **觀測通道**：小明聊天清單的可見文字及該筆的文字節點。
- **預期輸出**：發訊者小華，訊息文字逐字等於 `<b>將軍</b>`，沒有由訊息生成的 b 元素。
- **必須不變**：兩頁同一盤面、手數與回合。
- **預期 Red**：清單只呈現粗體「將軍」而沒有標記符號。
- **需求依據**：FR-012、FR-014、US3-3

#### FE-13 聊天拒絕提示與草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入區
- **意圖**：防止訊息無效時丟失草稿
- **前置條件**：環境「瀏覽器」；Fixture「瀏覽器一手局」，小明先發「你好」。
- **輸入**：獨立資料列由小華輸入兩個空格、101 個「好」並嘗試送出。
- **觀測通道**：輸入區、提示、兩頁聊天清單。
- **預期輸出**：分別顯示「請輸入訊息」、「訊息最多 100 字」；草稿逐字保留。
- **必須不變**：兩頁原清單維持僅有小明「你好」。
- **預期 Red**：提示出現但草稿被清空。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 本機對手兩秒內看到棋步與新回合 | TDD Slice | FE-08 | 單次確認即可按數值門檻斷言，規格未要求統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03、BE-04、FE-07 |
| FR-003 | US1 | BE-05、FE-01 |
| FR-004 | US1 | BE-06、BE-21、BE-22、FE-01、FE-02、FE-08 |
| FR-005 | US1、US2 | DB-02、BE-06、BE-13、BE-14、BE-15、BE-16、BE-17、BE-22、DB-06、DB-09、BE-23、BE-26、BE-29、BE-32、BE-35、BE-38、BE-43 |
| FR-006 | US1、US2 | BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、FE-01、BE-40 |
| FR-007 | US1 | BE-03、BE-04、BE-19 |
| FR-008 | US2 | DB-07、BE-36、BE-39、FE-10 |
| FR-009 | US2 | DB-04、DB-09、BE-38、FE-09 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-40、BE-41、BE-43、FE-09、BE-44、BE-51、BE-52、BE-53、BE-54、BE-55 |
| FR-011 | US2、US3 | DB-04、BE-41、BE-42、FE-09、FE-11 |
| FR-012 | US3 | BE-44、BE-49、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、FE-11、FE-12 |
| FR-013 | US3 | BE-44、BE-45、BE-46、BE-47、BE-48、FE-11、FE-13 |
| FR-014 | US3 | FE-12 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-01、BE-21、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、BE-40、BE-41、FE-09、BE-44、BE-49、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、FE-11 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-05、BE-06、BE-18、BE-19、BE-20、BE-22、BE-39、BE-40、BE-42、BE-47、BE-48、BE-49 |
| FR-017 | US1 | FE-03、FE-04、FE-05 |
| FR-018 | US1 | FE-06 |
| NFR-001 | US1 | FE-08 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-08 |
| SC-003 | US1 | BE-06 |
| SC-004 | US2、US3 | BE-41、FE-09、BE-50、FE-11 |
| SC-005 | US3 | FE-11 |

- 只有後端覆蓋的 FR-005 拒絕／提交、FR-007 釋位／舊房碼失效、FR-016 授權／重送及 SC-003 同手競爭，須讀獨立保存結果或控制同時在途；前端旅程驗可見流程。FR-003、FR-008、FR-010～FR-013、FR-015 跨兩組，後端驗收據、資格、時間、棋步與訊息，前端驗使用者可操作的狀態和顯示。
- FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-005 依使用者頁面、視覺、前景同步時間或文字節點判定，後端無這些觀測。

## 風險與未涵蓋

- 期限以 FR-009、FR-010、OpenAPI info.description 與各操作條文、data-model.dbml D1～D3 判定。操作完成前應保存適用結果；進行或暫停中仍有資格者主動離開判認輸，已先有確定終局時只離開。發送訊息可新增純文字及序號，獨立的期限評估仍須完成，訊息寫入本身不改棋步與回合。
- **候選與干擾**。research.md §2–4、OnlineRoomStore 與 OnlinePresenceScheduler 的參考宣告顯示，從一手局建立、前置同步、時鐘推進到首次觀測，可能有前景每秒同步、其他原席的同步、落子、離房、發訊息，以及 online context 的每秒掃描。前置同步於到期前完成；各 HTTP 案封住額外請求，仍可能有掃描。首讀選 savedGame、moves、members，其 SELECT 路徑無業務寫入；聊天另採合約不更新期限或棋局的 GET。POST sync 即使是取快照仍可能續期或裁定，故禁止當首讀。
- **落子 BE-23、26、29、32、35、38**。原 HTTP 路徑保留 Bearer、拒絕代碼及回應；DB-06 逐列保留原席雜湊、合法 G、手數 2、欄 2，以及呼叫者到期／仍在線／可續的資格與時間。DB-09 保留五秒前及到點。OnlineRoomService.play 接受原 Authorization，但現有宣告未證可脫離 online context 建立同一服務；Store.play 可用單獨 Connections 及明確時點完成命令，並以獨立連線取證。OnlineRoom.play/evaluate 只有規則及狀態，未證原席授權或交易提交；Store.addMove 只寫棋步。assessRooms、sync、leave、發訊息可以另外改寫期限結果，皆不具原落子效果。
- **離房 BE-24、27、30、33、36**。HTTP 保留實際授權、錯誤和收據。DB-07 逐列以原小華及對應時點呼叫 Store.leave，兼驗命令後資料的裁定與離席；D 先有小華的 timeout 終局，E 小華仍可離房認輸。OnlineRoomService.leave 未證可獨立建立同一接線；OnlineRoom.resign/finish 只改領域狀態，缺少保存、離席及身分；assessRooms、sync、play、發訊息均不能代行離席。members 只讀有效席，D、E 離開者的時戳未涵蓋。
- **同步 BE-25、28、31、34、37、41**。HTTP 保留原 Bearer、實際快照、資格與重啟接線；DB-04 驗期限前返回，DB-08 逐列驗在線者、可返回暫離者、到期者和雙到期者的同一 Store.sync，隔離先前設定後的其他交易。重啟只在 HTTP 驗證。OnlineRoomService.sync 未證可獨立建立接線；OnlineRoom.checkIn/evaluate 可比較領域時間結果但未證保存或授權；掃描、落子、離房與發送不能代原席確認在線。有效席遇既定終局時其自身時戳是否更新，未作必要斷言；到期者不得更新。
- **單獨評估 DB-03、DB-05**。Store.assessRooms 能使用同一持久化環境和受控 Clock 並從原時戳判定，隔離後驗無請求時等待、在線者勝與雙人作廢。OnlinePresenceScheduler 可能在真服務中經 service 呼叫掃描，但不是可獨立呼叫的公開 seam，排程啟用及其是否讀取注入時鐘仍待執行證據。OnlineRoom.evaluate 無提交，原席操作各有額外副作用，皆不能證明掃描自己完成交易。資料存取故障須回滾、後續仍依原時間判定；plan.md 與資料模型有依據，現有宣告缺可控制且可公開觀察的部分寫入故障點。
- **發送 BE-51～55**。各列保留原發訊者、期限資格、POST 訊息與首次 GET。在仍有會籍的原席讀取，驗三個拒絕分支皆無新增；有效席在線或暫離的兩種成功保留相同訊息內容及棋局觀測。參考 controller、service、domain、store 未提供能保留同一原席資格、發送、收據與裁定提交的獨立入口；GET、savedGame、moves、members 只取證；掃描、同步、落子及離房可先改裁定但無訊息效果。欠缺可停用或獨立取證背景掃描的證據，故未涵蓋發訊息命令本身於回應前提交裁定的歸因。
- **等待與拒絕**。savedGame 的 in_progress、空勝方在 playing 與 paused 都可能成立，members 也不回房間狀態。DB-03、DB-06～08 保護可保存的終局、棋步與在線值；DB-08 資料列 B、BE-28、BE-55 和 FE-09 驗公開回傳或畫面的等待狀態；未涵蓋首次獨立唯讀可證實 paused 已保存。離房在同一操作完成認輸後只觀測終局及離席。
- **其餘限制**。容器、接線、業務時鐘注入、瀏覽器的可控傳輸與畫面變動取證仍待實作驗證。前端測試命令來自 research.md §4 的規劃，參考 package.json 尚無 test:e2e。FE-05 若電腦應手與人類棋在同一畫面更新完成，無公開可見的等待區間，該次只能驗證合法應手，鎖定待有可觀察等待的輸入。BE-01 驗證兩次回應與同一原房的有效席，公開查詢無法枚舉某憑證的所有房間。BE-45～48 的訊息拒絕依原席可讀的清單取證，跨重啟用 BE-50 驗證已確認的訊息。未定的錯誤文案與 UI 選擇器按有來源的文字、代碼及可見行為驗證。人機策略缺可執行的既有基準，FE-04 驗人機入口與合法應手。
- **反例重查**。隔離後，漏掉掃描在線勝、拒絕落子時漏寫 timeout／void、在線者離房錯寫認輸及暫離者同步只回傳未保存的勝局，分別使 DB-05、DB-06、DB-07、DB-08 的首讀失敗；剛滿五秒多寫一手由 DB-09 的棋步首讀辨識。403 後暗寫訊息使 BE-51～53 的 GET 清單非空，與裁定寫入者無關。FE-02 的空盤回閃在下一個回應交付前即可觀察。
