# 四子棋線上雙人對戰 — P2-6、P2-7 核對後完整規劃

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
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI messages、MessageList | US3 | 後端服務與資料層 |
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
| D2、D3 | OnlineRoomStore.assessRooms、sync、play、leave；分別自 US2 DB-03、DB-04、DB-05、DB-06 | 同一原席下的資料交易、結果和時戳 | HTTP 接線、排程是否啟用、瀏覽器 |
| B1 | POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready；US1 BE-01、BE-02、BE-05 起 | 房碼、准入、收據及唯一開局 | 前端欄位與原頁恢復 |
| B2 | POST /api/online/rooms/{roomId}/moves；US1 BE-06 起 | 按回合落子、錯誤代碼和連四裁定 | 雙頁更新速度 |
| B3 | POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/{roomId}/sync；US1 BE-03、BE-21 起 | 原身分、離房、期限與結果 | 頁籤控制、排程與命令各自的寫入歸因 |
| B4、D4 | POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages；US3 BE-43 起 | 發送、排序、拒絕、重啟後訊息恢復 | 逾時交易寫入者；資料層未有可確認的直接公開訊息方法 |
| F1、F2 | 模式選單、房間表單、棋盤與雙頁網路回應；US1 FE-01 起 | 從房碼到終局、可操作欄及顏色 | 伺服器提交來源 |
| F3 | 兩頁、原頁重整與離房；US2 FE-08 起 | 等待、續局、認輸及逾時結果 | 命令與掃描各自的提交 |
| F4 | 房內聊天、房外頁及文字節點；US3 FE-10 起 | 可見訊息、原字串、重整及拒絕 | 持久化交易細部 |

Store 公開方法、讀取無業務更新、Connections 與測試時鐘能力來源為 research.md §3–4。HTTP 及畫面取自當前合約與 UI 規劃。

## 測試資料與環境

### 環境

- **資料庫**：每案例、每組獨立資料列建全新的 Testcontainers MySQL 8.4 connect_four_test，跑 Flyway。資料存取經公開 Store 呼叫。重啟案例保持同一容器及資料；測試結束關閉。來源 research.md §3–4。
- **身分**：小明、小華、小美各自用獨立高熵 Bearer 憑證，H明、H華、H美 是對應身分雜湊。U1～U46 為測試端送出的 UUID，末 12 位為該數的十進位補零，前段固定為 00000000-0000-4000-8000-；Q1～Q46 為對應固定命令摘要，重送保留。R0、M0、M1、G0 是 Store 公開命令輸入 UUID，分別採 U31～U34。C0 是空資料庫未配置的 NONE123。
- **回應引用**：R、C 取自建房的 room.id、room.code；M明、M華取各自入房回應的 memberId；G 取第二次準備的 room.game.id。HTTP body 的 C、G 代入前述回傳值。欄從左到右 1–7，列從底到頂 1–6。首手來源固定選房主小明為 red，次手小華為 yellow。
- **時間**：T0 = 2026-12-13T00:00:00Z，業務鐘可跳到案例時間，兩席入房與首手在 T0。5 秒含等於為 away，30 秒含等於為 expired。T0+0 s 即 T0，不必要同步省略。25.001 s 的同步在 30 s 時差 4.999 s，10 s 的同步在 30 s 時差 20 s。來源 research.md §3–4。
- **隔離交易**：完成 Fixture 後關閉 HTTP 與其 online context，保留同一資料庫及連線入口。以公開 OnlineRoomStore(Connections) 對該庫直接命令，不啟動 HTTP、前景輪詢或定時評估。用獨立連線讀取已提交狀態。依 research.md §3–4，OnlineTestEnvironment 能獨立建立容器並提供 connect 與選擇啟動 HTTP，Store 接受 Connections。資料層資格與提交仍須實作驗證。關閉前記錄指定 Fixture 最後一次同步的回應，關閉後先於獨立連線比對原時間、原席、已保存棋步及 in_progress；再用指定 Instant／固定 Clock 執行唯一目標命令。命令返回或拒絕後先由獨立連線唯讀，直到觀測完成才可送其他命令。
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
| 期限時序的一手局 | 原席小明、小華，首手 (1,1)，小華下一手，欄 2 空 | 複製「一手局」；依案例以 B3 POST sync 在所列時點更新各席，未列更新者維持 T0。時間不同的資料各用自己的房間。最後一筆前置同步後停止前端及其他房內請求；隔離案再關閉 HTTP，依「隔離交易」核對兩席時點 | US1 BE-21 之後 |
| 七手終局 | 小明紅勝，欄 1 四紅棋、欄 2 三黃棋 | 「空盤」以 U5–U11 交替 POST /api/online/rooms/{roomId}/moves，逐手欄序 1、2、1、2、1、2、1 | US1 BE-08 之後 |
| 瀏覽器空盤 | 小明、小華原頁、房碼 C、空盤 | 「線上雙人」小明以暱稱建房並抄畫面房碼；小華以暱稱及房碼「加入房間」，兩人各按「準備」 | US1 FE-01 之後 |
| 瀏覽器一手局 | 小明、小華原頁，第 1 欄一紅棋，輪到小華 | 「瀏覽器空盤」小明點第 1 欄並等兩頁確認 | US1 FE-01 之後 |
| 已有一則訊息 | 一手局、小明「你好」序號 1 | 「一手局」小明以 operationId=U20、messageText=「你好」POST /api/online/rooms/{roomId}/messages | US3 BE-43 之後 |

直連四為第 7 手。和局及滿盤勝資料皆逐手依 7 欄、每欄至多 6 顆、交替顏色及四方向連線核對。訊息以 Unicode 碼位計數。

## 測試案例

- 「等於」「相同」「維持」以已保存或當前前值逐欄結構比對。旗標、代碼、字串與時點為精確值。請求相關的 youMemberId 分別比對原席。
- 「恰為」「只有」「唯一」檢查計數與內容；棋步、棋盤各列和訊息按序，座位集合不計順序。「無」「null」「不含」依契約區分清單空、空值與不揭露該資料。
- 欄序第 n 值對應第 n 手，每欄已佔格數加一為落點，盤面排列由頂到底。顏色取原席，回合比對會員 ID。
- Store 分別比對公開回傳可見結果與獨立連線的提交值。保存裁定以 savedGame 的 result、winner 與棋步為準，members 只包含活躍席。HTTP 的狀態碼與錯誤碼只適用 HTTP 案；Store 依公開完成或拒絕訊號判定。
- 「≤」含等於；延遲若先看到則是零。重疊提交以同時在途及最終結果驗證，具體先後以可觀察事件為準。

### US1 與朋友從建房玩到終局

#### DB-01 保存房間與原席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止註冊成功後讀不到原席
- **前置條件**：環境「資料庫」「身分」「時間」
- **輸入**：小明呼叫 registerRoom(R0, "K7M4PX", M0, "小明", H明, U1, Q1, T0)。
- **觀測通道**：Admission、獨立連線 members(R0)。
- **預期輸出**：Admission 為指定房間 R0、房碼 K7M4PX，members 恰好一筆 M0，暱稱小明、未準備、最後在線 T0。
- **必須不變**：無，起始無房間。
- **預期 Red**：Admission 成功但 members(R0) 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 持久棋步與局面

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、addMove、moves、savedGame
- **意圖**：防止讀回已提交棋步時遺失順序
- **前置條件**：Fixture「已註冊原席」；同一公開資料層另加入小華 M1（Seat.YELLOW、H華、T0）。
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
- **必須不變**：全程無棋局；閉房後有效席維持空。
- **預期 Red**：小美以同一房碼獲得席位。
- **需求依據**：FR-002、FR-007、US1-7

#### BE-04 拒絕不存在或已關房碼

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止無效房碼獲得席位
- **前置條件**：環境「資料庫」「身分」「時間」；獨立資料列為無房時用 C0，以及 Fixture「單席等候房」由小明先以 operationId=U2 呼叫 `POST /api/online/rooms/{roomId}/leave`後擷取原 C。
- **輸入**：小美分別送 `{"operationId":"U3","nickname":"小美","code":"C0"}` 與 `{"operationId":"U3","nickname":"小美","code":"C"}`。
- **觀測通道**：HTTP 錯誤；已關房的 members(R) 與 savedGame(R)。
- **預期輸出**：兩組皆 404 ROOM_NOT_FOUND、回應無房間快照；已關房沒有有效席或棋局。
- **必須不變**：已關房的空成員與空棋局維持。
- **預期 Red**：原房碼仍可換到席位。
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
- **輸入**：先手同時送兩次 `{"operationId":"U5","gameId":"G","turnNumber":1,"columnNumber":7}`，再送次手 `{"operationId":"U6","gameId":"G","turnNumber":2,"columnNumber":7}` 後由先手重送 U5。
- **觀測通道**：各 HTTP 回應與每批後 回應中的 room；隨即唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)。
- **預期輸出**：首批兩個 200 為同一 receipt（第 1 手、欄 7、底列 1），moveCount=1 且輪到次手；次手落第 2 列後，舊重送仍回原 receipt，room 則為 2 手、先手下一手 3；保存序列只包含 (1,7)、(2,7)。
- **必須不變**：原房間與原席位識別值、暱稱及顏色 與先手不變。
- **預期 Red**：兩次首手造成兩顆棋，或重送回應把舊收據當成當前快照。
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-07 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止橫連四被錯判
- **前置條件**：Fixture「空盤」；以先手開始交替提交合法欄序列 1,1,2,2,3,3，存下局面。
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
- **前置條件**：Fixture「空盤」；以先手開始交替提交合法欄序列 1,2,1,2,1,2，存下局面。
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
- **前置條件**：Fixture「空盤」；以先手開始交替提交合法欄序列 1,2,2,3,7,3,3,4,7,4,6,4，存下局面。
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
- **前置條件**：Fixture「空盤」；以先手開始交替提交合法欄序列 7,6,6,5,1,5,5,4,1,4,2,4，存下局面。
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
- **前置條件**：Fixture「空盤」；以先手開始交替提交合法欄序列 7,1,7,2,2,7,1,6,1,2,6,1,2,7,3,6,2,7,4,4,2,1,7,3,3,1,6,4,5,6,3,5,3,4,4,6,5,3,5,5,5，存下局面。
- **輸入**：次手送 `{"operationId":"U46","gameId":"G","turnNumber":42,"columnNumber":4}`。
- **觀測通道**：回應中的 room；隨即唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)。
- **預期輸出**：200，moveCount=42，status=finished，result=draw、勝方空，currentMemberId 與 turnNumber 均 null；保存完整欄序列 7,1,7,2,2,7,1,6,1,2,6,1,2,7,3,6,2,7,4,4,2,1,7,3,3,1,6,4,5,6,3,5,3,4,4,6,5,3,5,5,5,4。
- **必須不變**：已確認的 41 手與原席不變。
- **預期 Red**：回應或存值出現 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-12 滿盤末手連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止滿盤末手連四被錯判
- **前置條件**：Fixture「空盤」；以先手開始交替提交合法欄序列 2,1,1,4,3,4,6,4,7,2,7,1,1,7,7,1,1,3,3,6,7,5,5,6,5,6,3,5,6,7,3,2,4,5,5,2,2,4,6,2,4，存下局面。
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

#### BE-14 過期手數或棋局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame、moves
- **意圖**：防止不屬於當前手次的請求寫入棋步
- **前置條件**：Fixture「一手局」；T0 內完成，保存前值。
- **輸入**：依獨立資料列，次手以 U19 落第 5 欄，分別用原 G、手數 1，以及尚未配置的測試 UUID U46、手數 2。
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
- **輸入**：同一憑證以 `{"operationId":"U5","gameId":"G","turnNumber":1,"columnNumber":6}` 改欄，另在乾淨相同前提用 `{"operationId":"U5"}` 改做準備。第三列採同一前提，次手先用 U6 對 G 下第 2 手第 1 欄並確認，先手回合用 U5 對 G 送第 3 手第 6 欄。
- **觀測通道**：HTTP 錯誤與 首次唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)，並讀操作回應。
- **預期輸出**：409 OPERATION_CONFLICT；前兩列只保留 (1,7)，第三列只保留 (1,7)、(2,1)。
- **必須不變**：各列目標請求前的 G、棋步序列、勝方及席位時間維持。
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
- **必須不變**：無；輸入前兩頁尚未建立房間或棋局。
- **預期 Red**：第七手僅送出者看見小明獲勝，另一頁仍可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊盤

- **類型**：TDD Slice
- **介面／seam**：F2／兩頁棋盤
- **意圖**：防止較舊的同步回應倒退棋盤
- **前置條件**：環境「瀏覽器」；Fixture「瀏覽器空盤」。
- **輸入**：留置小華第 0 手的同步回應，讓小明落第 1 欄並先讓小華接受顯示第 1 手、revision 較高的同步回應，才交付留置回應。
- **觀測通道**：小華頁面在舊回應交付前後的盤、手數、回合文字與欄按鈕。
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
- **預期輸出**：玩家棋與恰一顆合法電腦棋可見；電腦走棋期間欄控制停用，走完後可繼續。
- **必須不變**：先前確認的玩家棋位置保留。
- **預期 Red**：電腦未應手，或電腦期間仍可追加人類落子。
- **需求依據**：FR-017、US1-8

#### FE-05 線上畫面設計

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

#### FE-06 已滿與失效的進房回饋

- **類型**：TDD Slice
- **介面／seam**：F1／「加入房間」
- **意圖**：防止無法入房時缺少原因
- **前置條件**：環境「瀏覽器」；兩個獨立資料列為雙席等候及已關房。
- **輸入**：小美填暱稱與該房 C，按「加入房間」。
- **觀測通道**：小美表單及房間資訊區；原房另以唯讀 members(R) 核對有效席。
- **預期輸出**：房滿顯示「房間已滿」；已關房顯示「找不到房間，或房碼已失效」。兩列均沒有小美的房內席位。
- **必須不變**：只觀察原房的有效座位集合，分別維持兩席與空。
- **預期 Red**：其中一個拒絕沒有對應提示。
- **需求依據**：FR-002、US1-2

#### FE-07 本機第一手同步門檻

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
- **前置條件**：Fixture「一手局」；環境「隔離交易」；小明於 T0+10 s 同步，小華保持 T0。
- **輸入**：在 T0+30 s 與 T0+40 s 依序執行 assessRooms(Clock)。
- **觀測通道**：每次呼叫後以獨立連線先讀 savedGame(R) 與 members(R)，各步之間無其他命令。
- **預期輸出**：30 秒仍為 in_progress、勝方空（此讀取只證明尚未終局）；40 秒已保存 void、勝方空，棋步完整。
- **必須不變**：兩席最後在線時間（UTC）分別為 T0+10 s 與 T0；G、先手及首手不變。
- **預期 Red**：40 秒評估後獨立讀取仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-04 準時原席同步才續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止仍在期限內的原席同步後未保存新在線時間
- **前置條件**：Fixture「一手局」；於 T0+25.001 s 令小明同步，於 T0+0 s 令小華同步；此前兩席仍在期限內。環境「隔離交易」；把時間推到 T0+29.999 s。
- **輸入**：小華呼叫 sync(R,H華,Clock)。
- **觀測通道**：sync 回傳及立即獨立查 members(R)、savedGame(R)。
- **預期輸出**：Membership 回傳小華原 memberId，Room.status=playing，獨立讀取最後在線等於 T0+29.999 s、保存棋步恰為 (1,1)。回合的 HTTP 欄位由 BE-40 驗證。
- **必須不變**：小明最後在線仍為 T0+25.001 s；棋局、首手及結果不變。
- **預期 Red**：已成功回到房間但最後在線仍是 T0。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-3

#### DB-05 已到期，對手在線／落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止落子在此條件下結束時漏保存 timeout
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync，小華是下一手且欄 2 空；環境「隔離交易」。確認兩席最後在線分別為小明 T0+25.001 s、小華 T0，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 play(R,H華,U20,Q20,G,2,2,T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M明。命令拒絕，未接受落子。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0+25.001 s、小華 T0。
- **預期 Red**：即使回傳或拒絕訊號符合預期，首次保存仍是 in_progress、勝方空。
- **需求依據**：FR-010、US2-4、FR-005

#### DB-06 已到期，對手在線／離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3、D1／OnlineRoomStore.leave、savedGame、moves、members
- **意圖**：防止離房在此條件下結束時漏保存 timeout
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync；環境「隔離交易」。確認兩席最後在線分別為小明 T0+25.001 s、小華 T0，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 leave(R,H華,U20,Q20,Clock 固定 T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M明。命令拒絕，未接受離房。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0+25.001 s、小華 T0。
- **預期 Red**：即使回傳或拒絕訊號符合預期，首次保存仍是 in_progress、勝方空。
- **需求依據**：FR-010、US2-4

#### DB-07 已到期，對手在線／同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、moves、members
- **意圖**：防止同步在此條件下結束時漏保存 timeout
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync；環境「隔離交易」。確認兩席最後在線分別為小明 T0+25.001 s、小華 T0，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 sync(R,H華,Clock 固定 T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。 Membership 的 Room.status、memberId 和 SavedGame 為本次回應。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M明。小華讀回原會員及原棋局，Room.status=finished。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0+25.001 s、小華 T0。
- **預期 Red**：即使回傳或拒絕訊號符合預期，首次保存仍是 in_progress、勝方空。
- **需求依據**：FR-010、US2-4

#### DB-08 已到期，對手仍可續局／落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止落子在此條件下提前裁定
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync，小華是下一手且欄 2 空；環境「隔離交易」。確認兩席最後在線分別為小明 T0+10 s、小華 T0，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 play(R,H華,U20,Q20,G,2,2,T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=in_progress、勝方無。命令拒絕，未接受落子。此處僅判定尚無終局；保存的房間 status 缺獨立唯讀入口。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0+10 s、小華 T0。
- **預期 Red**：首次保存讀到 timeout 且勝方為仍暫離的原席。
- **需求依據**：FR-010、US2-4、FR-005

#### DB-09 已到期，對手仍可續局／離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3、D1／OnlineRoomStore.leave、savedGame、moves、members
- **意圖**：防止離房在此條件下提前裁定
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync；環境「隔離交易」。確認兩席最後在線分別為小明 T0+10 s、小華 T0，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 leave(R,H華,U20,Q20,Clock 固定 T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=in_progress、勝方無。命令拒絕，未接受離房。此處僅判定尚無終局；保存的房間 status 缺獨立唯讀入口。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0+10 s、小華 T0。
- **預期 Red**：首次保存讀到 timeout 且勝方為仍暫離的原席。
- **需求依據**：FR-010、US2-4

#### DB-10 已到期，對手仍可續局／同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、moves、members
- **意圖**：防止同步在此條件下提前裁定
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync；環境「隔離交易」。確認兩席最後在線分別為小明 T0+10 s、小華 T0，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 sync(R,H華,Clock 固定 T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。 Membership 的 Room.status、memberId 和 SavedGame 為本次回應。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=in_progress、勝方無。小華讀回原會員及原棋局，Room.status=paused。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0+10 s、小華 T0。
- **預期 Red**：回傳 Room.status=playing，或首次保存讀到 timeout 而仍沒有在線勝方。
- **需求依據**：FR-010、US2-4

#### DB-11 兩席同時到期／落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止落子在此條件下結束時漏保存 void
- **前置條件**：Fixture「期限時序的一手局」；兩席最後在線均為 T0，小華是下一手且欄 2 空；環境「隔離交易」。確認兩席最後在線分別為小明 T0、小華 T0，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 play(R,H華,U20,Q20,G,2,2,T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=void、勝方無。命令拒絕，未接受落子。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0、小華 T0。
- **預期 Red**：即使回傳或拒絕訊號符合預期，首次保存仍是 in_progress、勝方空。
- **需求依據**：FR-010、US2-4、FR-005

#### DB-12 兩席同時到期／離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3、D1／OnlineRoomStore.leave、savedGame、moves、members
- **意圖**：防止離房在此條件下結束時漏保存 void
- **前置條件**：Fixture「期限時序的一手局」；兩席最後在線均為 T0；環境「隔離交易」。確認兩席最後在線分別為小明 T0、小華 T0，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 leave(R,H華,U20,Q20,Clock 固定 T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=void、勝方無。命令拒絕，未接受離房。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0、小華 T0。
- **預期 Red**：即使回傳或拒絕訊號符合預期，首次保存仍是 in_progress、勝方空。
- **需求依據**：FR-010、US2-4

#### DB-13 兩席同時到期／同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、moves、members
- **意圖**：防止同步在此條件下結束時漏保存 void
- **前置條件**：Fixture「期限時序的一手局」；兩席最後在線均為 T0；環境「隔離交易」。確認兩席最後在線分別為小明 T0、小華 T0，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 sync(R,H華,Clock 固定 T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。 Membership 的 Room.status、memberId 和 SavedGame 為本次回應。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=void、勝方無。小華讀回原會員及原棋局，Room.status=finished。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0、小華 T0。
- **預期 Red**：即使回傳或拒絕訊號符合預期，首次保存仍是 in_progress、勝方空。
- **需求依據**：FR-010、US2-4

#### DB-14 在線且具資格，對手到期／落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止落子在此條件下結束時漏保存 timeout
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync，小華是下一手且欄 2 空；環境「隔離交易」。確認兩席最後在線分別為小明 T0、小華 T0+25.001 s，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 play(R,H華,U20,Q20,G,2,2,T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M華。命令拒絕，未接受落子。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0、小華 T0+25.001 s。
- **預期 Red**：即使回傳或拒絕訊號符合預期，首次保存仍是 in_progress、勝方空。
- **需求依據**：FR-010、US2-4、FR-005

#### DB-15 在線且具資格，對手到期／離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3、D1／OnlineRoomStore.leave、savedGame、moves、members
- **意圖**：防止離房在此條件下把逾時勝方改判為認輸
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync；環境「隔離交易」。確認兩席最後在線分別為小明 T0、小華 T0+25.001 s，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 leave(R,H華,U20,Q20,Clock 固定 T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M華。命令確認離開，members(R) 恰好只剩小明的原席。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；小明原席及最後在線 T0 不變。
- **預期 Red**：保存結果為 resignation 且勝方是小明，或原房仍有小華的有效席。
- **需求依據**：FR-010、US2-4

#### DB-16 在線且具資格，對手到期／同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、moves、members
- **意圖**：防止同步在此條件下結束時漏保存 timeout
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync；環境「隔離交易」。確認兩席最後在線分別為小明 T0、小華 T0+25.001 s，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 sync(R,H華,Clock 固定 T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。 Membership 的 Room.status、memberId 和 SavedGame 為本次回應。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M華。小華讀回原會員及原棋局，Room.status=finished。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，小明最後在線 T0 不變。
- **預期 Red**：即使回傳或拒絕訊號符合預期，首次保存仍是 in_progress、勝方空。
- **需求依據**：FR-010、US2-4

#### DB-17 暫離且具資格，對手到期／落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止落子在此條件下提前裁定
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync，小華是下一手且欄 2 空；環境「隔離交易」。確認兩席最後在線分別為小明 T0、小華 T0+10 s，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 play(R,H華,U20,Q20,G,2,2,T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=in_progress、勝方無。命令拒絕，未接受落子。此處僅判定尚無終局；保存的房間 status 缺獨立唯讀入口。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0、小華 T0+10 s。
- **預期 Red**：首次保存讀到 timeout 且勝方為仍暫離的原席。
- **需求依據**：FR-010、US2-4、FR-005

#### DB-18 暫離且具資格，對手到期／離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3、D1／OnlineRoomStore.leave、savedGame、moves、members
- **意圖**：防止離房在此條件下結束時漏保存 resignation
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync；環境「隔離交易」。確認兩席最後在線分別為小明 T0、小華 T0+10 s，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 leave(R,H華,U20,Q20,Clock 固定 T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=resignation、勝方為M明。命令確認離開，members(R) 恰好只剩小明的原席。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；小明原席及最後在線 T0 不變。
- **預期 Red**：已離席但首次保存仍是 in_progress，或錯把離房視作返回而保存 timeout、小華勝。
- **需求依據**：FR-010、US2-4、FR-008

#### DB-19 暫離且具資格，對手到期／同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、moves、members
- **意圖**：防止同步在此條件下結束時漏保存 timeout
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync；環境「隔離交易」。確認兩席最後在線分別為小明 T0、小華 T0+10 s，原保存結果仍是 in_progress、勝方空。
- **輸入**：小華以原身分雜湊呼叫 sync(R,H華,Clock 固定 T0+30 s)。
- **觀測通道**：目標命令的公開回傳或拒絕訊號；其後第一個保存觀測由獨立連線讀 savedGame(R)、moves(G)、members(R)。 Membership 的 Room.status、memberId 和 SavedGame 為本次回應。
- **預期輸出**：獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M華。小華讀回原會員及原棋局，Room.status=finished。members(R) 的小華最後在線等於 T0+30 s。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，小明最後在線 T0 不變。
- **預期 Red**：即使回傳或拒絕訊號符合預期，首次保存仍是 in_progress、勝方空。若結果正確但小華最後在線仍為 T0+10 s，同一案也失敗。
- **需求依據**：FR-010、US2-4

#### DB-20 無請求時評估在線對手勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止只有一位到期且對手仍在線時，定時評估漏判勝方。
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+25.001 s 同步，小華維持 T0；環境「隔離交易」。首讀結果 in_progress。
- **輸入**：時鐘固定在 T0+30 s，僅呼叫 assessRooms(Clock)。
- **觀測通道**：評估結束後立即以獨立連線讀取 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：保存 timeout，勝方原小明。
- **必須不變**：兩席最後在線分別為 T0+25.001 s 和 T0；G、先手及唯一棋步 (1,1) 不變。
- **預期 Red**：評估結束後首次保存仍為 in_progress，勝方空。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-21 尚未到期的兩位暫離者依序返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止僅一席返回就提早開放棋局。
- **前置條件**：Fixture「期限時序的一手局」；兩席均維持 T0，環境「隔離交易」。
- **輸入**：T0+10 s 小華呼叫 sync(R,H華,Clock)，取證後於 T0+11 s 小明呼叫 sync(R,H明,Clock)。
- **觀測通道**：每次回傳的 Membership、Room.status 及獨立連線的 members(R)、savedGame(R)。
- **預期輸出**：第一次回傳小華原會員、paused，唯讀時小華時戳為 T0+10 s、小明仍為 T0；第二次回傳小明原會員、playing，小明才更新為 T0+11 s。
- **必須不變**：兩席原會員、G、首手 (1,1)、先手及 in_progress 不變；第二次不更改小華時戳。
- **預期 Red**：第一次回傳 playing，但小明仍暫離。
- **需求依據**：FR-009、FR-010、FR-011、US2-3

#### DB-22 逾時及作廢終局禁止逾期返回翻案

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、sync、savedGame、members
- **意圖**：防止過期原席同步改寫既有期限終局。
- **前置條件**：Fixture「期限時序的一手局」、環境「隔離交易」。資料一：小明於 T0+25.001 s 同步，小華維持 T0；資料二：兩席均維持 T0。各於 T0+30 s 單獨執行 assessRooms(Clock)，先以獨立唯讀核對資料一 timeout、小明勝，資料二 void、勝方空。
- **輸入**：獨立兩列都固定於 T0+31 s，由小華呼叫 sync(R,H華,Clock)。
- **觀測通道**：各 sync 回傳的 Room.status、memberId 與 SavedGame；回傳後以獨立連線首次讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：原小華可讀原房結果，status=finished；資料一仍為 timeout、小明勝，資料二仍為 void、勝方空。
- **必須不變**：兩列各自的 G、首手 (1,1)、結果、勝方、兩席識別及各自最後在線時間維持。
- **預期 Red**：資料二回應或首次保存由 void 變成 timeout、小華勝；或資料一回到 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-22 在線對手／落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync，小華是下一手且欄 2 空；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}` 到 `POST /api/online/rooms/{roomId}/moves`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-05 的首次讀取。
- **預期輸出**：403 RECONNECT_EXPIRED，回應無房間快照；獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M明。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0+25.001 s、小華 T0。
- **預期 Red**：HTTP 回傳成功且保存新增棋步。 保存結果的反例見 DB-05。
- **需求依據**：FR-010、US2-4、FR-005

#### BE-23 在線對手／離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離房在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 `{"operationId":"U20"}` 到 `POST /api/online/rooms/{roomId}/leave`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-06 的首次讀取。
- **預期輸出**：403 RECONNECT_EXPIRED，回應無房間快照；獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M明。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0+25.001 s、小華 T0。
- **預期 Red**：已過期小華獲得成功離房回應且 members 已移除其原席。 保存結果的反例見 DB-06。
- **需求依據**：FR-010、US2-4

#### BE-24 在線對手／同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 無 body 到 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-07 的首次讀取。
- **預期輸出**：200，youMemberId=M華、canAct=false、status=finished，原盤一手；獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M明。快照 currentMemberId、turnNumber 均為 null。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0+25.001 s、小華 T0。
- **預期 Red**：同步回傳 canAct=true 給過期的小華。 保存結果的反例見 DB-07。
- **需求依據**：FR-010、US2-4

#### BE-25 仍離線對手／落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync，小華是下一手且欄 2 空；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}` 到 `POST /api/online/rooms/{roomId}/moves`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-08 的首次讀取。
- **預期輸出**：403 RECONNECT_EXPIRED，回應無房間快照；獨立讀取同一 G 及唯一棋步 (1,1)，result=in_progress、勝方無。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0+10 s、小華 T0。
- **預期 Red**：HTTP 回傳成功且保存新增棋步。 保存結果的反例見 DB-08。
- **需求依據**：FR-010、US2-4、FR-005

#### BE-26 仍離線對手／離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離房在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 `{"operationId":"U20"}` 到 `POST /api/online/rooms/{roomId}/leave`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-09 的首次讀取。
- **預期輸出**：403 RECONNECT_EXPIRED，回應無房間快照；獨立讀取同一 G 及唯一棋步 (1,1)，result=in_progress、勝方無。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0+10 s、小華 T0。
- **預期 Red**：已過期小華獲得成功離房回應且 members 已移除其原席。 保存結果的反例見 DB-09。
- **需求依據**：FR-010、US2-4

#### BE-27 仍離線對手／同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 無 body 到 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-10 的首次讀取。
- **預期輸出**：200，youMemberId=M華、canAct=false、status=paused，原盤一手；獨立讀取同一 G 及唯一棋步 (1,1)，result=in_progress、勝方無。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0+10 s、小華 T0。
- **預期 Red**：同步回傳 canAct=true 給過期的小華。 保存結果的反例見 DB-10。
- **需求依據**：FR-010、US2-4

#### BE-28 兩席同到期／落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；兩席最後在線均為 T0，小華是下一手且欄 2 空；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}` 到 `POST /api/online/rooms/{roomId}/moves`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-11 的首次讀取。
- **預期輸出**：403 RECONNECT_EXPIRED，回應無房間快照；獨立讀取同一 G 及唯一棋步 (1,1)，result=void、勝方無。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0、小華 T0。
- **預期 Red**：HTTP 回傳成功且保存新增棋步。 保存結果的反例見 DB-11。
- **需求依據**：FR-010、US2-4、FR-005

#### BE-29 兩席同到期／離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離房在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；兩席最後在線均為 T0；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 `{"operationId":"U20"}` 到 `POST /api/online/rooms/{roomId}/leave`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-12 的首次讀取。
- **預期輸出**：403 RECONNECT_EXPIRED，回應無房間快照；獨立讀取同一 G 及唯一棋步 (1,1)，result=void、勝方無。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0、小華 T0。
- **預期 Red**：已過期小華獲得成功離房回應且 members 已移除其原席。 保存結果的反例見 DB-12。
- **需求依據**：FR-010、US2-4

#### BE-30 兩席同到期／同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；兩席最後在線均為 T0；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 無 body 到 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-13 的首次讀取。
- **預期輸出**：200，youMemberId=M華、canAct=false、status=finished，原盤一手；獨立讀取同一 G 及唯一棋步 (1,1)，result=void、勝方無。快照 currentMemberId、turnNumber 均為 null。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0、小華 T0。
- **預期 Red**：同步回傳 canAct=true 給過期的小華。 保存結果的反例見 DB-13。
- **需求依據**：FR-010、US2-4

#### BE-31 在線原席面對到期／落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync，小華是下一手且欄 2 空；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}` 到 `POST /api/online/rooms/{roomId}/moves`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-14 的首次讀取。
- **預期輸出**：409 GAME_FINISHED，回應無房間快照；獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M華。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0、小華 T0+25.001 s。
- **預期 Red**：HTTP 回傳成功且保存新增棋步。 保存結果的反例見 DB-14。
- **需求依據**：FR-010、US2-4、FR-005

#### BE-32 在線原席面對到期／離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離房在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 `{"operationId":"U20"}` 到 `POST /api/online/rooms/{roomId}/leave`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-15 的首次讀取。
- **預期輸出**：200；members(R) 恰好只剩小明原席；獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M華。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；小明原席及最後在線 T0 不變。
- **預期 Red**：已確認離開但 members 仍列有小華。 保存結果的反例見 DB-15。
- **需求依據**：FR-010、US2-4

#### BE-33 在線原席面對到期／同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 無 body 到 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-16 的首次讀取。
- **預期輸出**：200，youMemberId=M華、canAct=true、status=finished，原盤一手；獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M華。快照 currentMemberId、turnNumber 均為 null。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，小明最後在線 T0 不變。
- **預期 Red**：同步快照仍回傳 paused 且無勝方。 保存結果的反例見 DB-16。
- **需求依據**：FR-010、US2-4

#### BE-34 暫離原席面對到期／落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止落子在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync，小華是下一手且欄 2 空；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}` 到 `POST /api/online/rooms/{roomId}/moves`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-17 的首次讀取。
- **預期輸出**：409 GAME_PAUSED，回應無房間快照；獨立讀取同一 G 及唯一棋步 (1,1)，result=in_progress、勝方無。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，最後在線分別為小明 T0、小華 T0+10 s。
- **預期 Red**：HTTP 回傳成功且保存新增棋步。 保存結果的反例見 DB-17。
- **需求依據**：FR-010、US2-4、FR-005

#### BE-35 暫離原席面對到期／離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離房在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 `{"operationId":"U20"}` 到 `POST /api/online/rooms/{roomId}/leave`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-18 的首次讀取。
- **預期輸出**：200；members(R) 恰好只剩小明原席；獨立讀取同一 G 及唯一棋步 (1,1)，result=resignation、勝方為M明。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；小明原席及最後在線 T0 不變。
- **預期 Red**：已確認離開但 members 仍列有小華。 保存結果的反例見 DB-18。
- **需求依據**：FR-010、US2-4、FR-008

#### BE-36 暫離原席面對到期／同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步在此期限條件下回傳與已確認狀態不符的整合結果
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync；在 T0+30 s 送目標請求，至首次取證不送其他命令。
- **輸入**：小華送 無 body 到 `POST /api/online/rooms/{roomId}/sync`。
- **觀測通道**：目標 HTTP 回應；回應後先由獨立連線唯讀 savedGame(R)、moves(G)、members(R)。相同時序、角色與操作的提交歸因見 DB-19 的首次讀取。
- **預期輸出**：200，youMemberId=M華、canAct=true、status=finished，原盤一手；獨立讀取同一 G 及唯一棋步 (1,1)，result=timeout、勝方為M華。快照 currentMemberId、turnNumber 均為 null。小華最後在線等於 T0+30 s。
- **必須不變**：原局 G、先手小明和首手 (1,1) 不變；兩席仍是原會員，小明最後在線 T0 不變。
- **預期 Red**：同步快照仍回傳 paused 且無勝方。 保存結果的反例見 DB-19。
- **需求依據**：FR-010、US2-4

#### BE-37 五秒門檻拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／`POST /api/online/rooms/{roomId}/moves`、savedGame、members
- **意圖**：防止剛滿五秒時在線對手仍能行棋
- **前置條件**：Fixture「一手局」；於 T0+0 s 令小明同步，於 T0+1 s 令小華同步；此前兩席仍在期限內。本案分開建房，在 T0+4.999 s、T0+5 s、T0+5.001 s 各測一次。
- **輸入**：小華送 `{"operationId":"U20","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：首次唯讀 OnlineRoomStore.savedGame(R)、moves(G)、members(R)，並讀操作回應。
- **預期輸出**：4.999 秒 200，保存第二手即欄 2 底格黃棋；5 秒及 5.001 秒 409 GAME_PAUSED，仍一手、in_progress，無勝方；三列落子均沒有續期。
- **必須不變**：G、先手、第一手及時戳（小明 T0、小華 T0+1 s）不變。
- **預期 Red**：5 秒時保存第二手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-38 主動認輸及重播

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

#### BE-39 已裁定的結果不被改寫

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

#### BE-40 服務重啟保留期限與棋局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、savedGame、members
- **意圖**：防止重啟消除已確認棋局與重連期限
- **前置條件**：Fixture「一手局」；小明最後在線 T0、小華 T0+25.001 s；確認小華在 T0+25.001 s 的 POST sync 已回應，關閉其他流量，在 T0+26 s 關閉 HTTP 服務，同一資料庫。
- **輸入**：在獨立資料列於 T0+29.999 s、T0+30 s、T0+30.001 s 重啟。各列業務鐘停在該時點至原小明首次帶原憑證同步完成。
- **觀測通道**：重啟前後各取保存棋局、席位時間；HTTP 回應。
- **預期輸出**：29.999 s 為原座位、原棋局、第一手與下一手=小華，playing；30 s 和 30.001 s 為原座位可讀、canAct=false，timeout、小華獲勝。
- **必須不變**：G、第一手、先手及小華的在線值 T0+25.001 s 不變。
- **預期 Red**：30 s 過期者獲得新的有效期限，或原棋步消失。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-41 房碼不授權接回席位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／加入、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房碼持有人取得離線原席位
- **前置條件**：Fixture「一手局」；小明暫離 5 秒、小華仍在線。
- **輸入**：小美以 `{"operationId":"U20","code":"C","nickname":"小美"}` 嘗試加入，再以小美身分同步 R。
- **觀測通道**：加入及同步 HTTP 回應；兩次後首讀 members(R)、savedGame(R)、moves(G)。
- **預期輸出**：加入 409 且被拒絕，沒有原席；同步 403 ROOM_FORBIDDEN，回應無房間快照。
- **必須不變**：原房兩席、棋局及最後在線值不變。
- **預期 Red**：第三席取得小明的 youMemberId 或任何原棋局快照。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-42 只有同步更新在線時間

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

#### FE-08 隔離連線後續局或逾期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／原頁斷線與重整
- **意圖**：防止斷線回復時丟失既有盤面
- **前置條件**：環境「瀏覽器」；兩個獨立房間各用 Fixture「瀏覽器一手局」。
- **輸入**：
  1. 以各房小華最後成功同步為 T0，兩組房間各隔離小華的連線；時鐘到 T0+5 s 等到小明讀到更新。
  2. 第一組先確認小明在 T0+25.001 s 已同步，再讓小華在 T0+29.999 s 恢復連線並重整原分頁，業務鐘停在該時點直到首次同步完成。
  3. 第二組同樣確認小明的 T0+25.001 s 同步，固定在 T0+30 s 才恢復小華連線與重整，維持時間至首次同步完成。
- **觀測通道**：原頁雙席、盤面、操作控制及可見結果；受控時間以最後一次成功同步為 T0。
- **預期輸出**：
  1. 小明在兩組均看到「等待重連」、一手棋盤及欄位停用。
  2. 兩頁取回同房原席、同一手棋盤，只有小華顯示「輪到你了」並可落子。
  3. 兩頁都顯示「小明獲勝。對手重連已逾時」，棋盤為一手且停用所有欄。
- **必須不變**：兩組各自房碼、座位、紅棋落點與已確認的手數保持。
- **預期 Red**：29.999 秒重整後成為新席，或 30 秒回到可行棋。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-09 認輸提示與鎖盤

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

#### BE-43 訊息上限內按碼位保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法的 100 碼位被當成超長
- **前置條件**：Fixture「一手局」；時間 T0+4 s；該房無訊息。
- **輸入**：小明送 messageText 分別為一個「好」、99 個「🙂」、100 個「🙂」，每列各用新房與 `{"operationId":"U20"}` 的操作識別。
- **觀測通道**：發送回應及回應後、兩席 GET 及任何同步之前立即讀 members(R)、savedGame(R)；另由兩席 GET 讀訊息，並從 POST room.game 比對回合。
- **預期輸出**：200，首筆 sequenceNumber=1，兩席 GET 的唯一一筆含原全文、小明及原 memberId；無時戳變更。
- **必須不變**：持久棋局 G、棋步序列與勝方、兩席最後在線均為 T0，原回合仍為小華。
- **預期 Red**：100 個「🙂」被誤以 UTF-16 單位計數而遭拒。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、SC-005、US3-1

#### BE-44 拒絕純空白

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

#### BE-45 拒絕 101 碼位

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

#### BE-46 房外讀取無資料

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證讀到聊天室
- **前置條件**：Fixture「已有一則訊息」。
- **輸入**：小美持自己憑證與 R 讀取訊息，另以無憑證讀同一 R。
- **觀測通道**：兩個 GET 錯誤及小明原身分 GET。
- **預期輸出**：房外 403 ROOM_FORBIDDEN，缺憑證 401 UNAUTHORIZED；回應完全不含房間及訊息資料。
- **必須不變**：小明仍讀到原清單。
- **預期 Red**：小美回應含原訊息文字或發訊者。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-47 房外寫入無新訊息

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

#### BE-48 訊息重送與同房排序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止相同訊息請求占用第二筆序號
- **前置條件**：Fixture「已有一則訊息」。
- **輸入**：小華送 `{"operationId":"U21","messageText":"收到"}` 兩次重疊請求；其後小明送 `{"operationId":"U22","messageText":"開始吧"}`。
- **觀測通道**：各操作回應；兩原席各 GET；savedGame(R)。
- **預期輸出**：兩個小華回應都為 200，receipt 相同且編號 2；兩席 GET 順序精確為小明「你好」(1)、小華「收到」(2)、小明「開始吧」(3)。
- **必須不變**：持久棋局 G、棋步序列與勝方、第一則訊息與房間席位不變。
- **預期 Red**：「收到」出現兩次，或兩席排序不同。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-49 重啟讀回終局及已保存訊息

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

#### BE-50 在線對手／發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發送命令拒絕後仍寫入已逾期席位的訊息
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync。以原席 GET 確認空訊息清單；至目標 T0+30 s 的發送及首讀，不另送 Sync 或其他房內寫命令。
- **輸入**：小華送 `{"operationId":"U20","messageText":"還在嗎？"}` 到 `POST /api/online/rooms/{roomId}/messages`。
- **觀測通道**：POST 回應；其後立即透過獨立連線唯讀 savedGame(R)、moves(G)、members(R)，再用原會員小明 GET /api/online/rooms/{roomId}/messages 查保存清單。小明在原房仍具會籍且未離房；兩席已到期時先記錄 Store 所見，再讀原席清單。
- **預期輸出**：首次保存讀取為原局 G、唯一棋步 (1,1)、result=timeout、勝方為小明。 403 RECONNECT_EXPIRED，回應無房間快照及訊息，原席 GET 的 messages 仍為空。
- **必須不變**：原局 G、先手、唯一棋步 (1,1) 與原席不變；最後在線分別為小明 T0+25.001 s、小華 T0。原有空訊息清單維持。
- **預期 Red**：POST 回 403 RECONNECT_EXPIRED，但原席 GET 讀到小華「還在嗎？」。
- **需求依據**：FR-010、US2-4、FR-016

#### BE-51 仍離線對手／發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發送命令拒絕後仍寫入已逾期席位的訊息
- **前置條件**：Fixture「期限時序的一手局」；小明在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync。以原席 GET 確認空訊息清單；至目標 T0+30 s 的發送及首讀，不另送 Sync 或其他房內寫命令。
- **輸入**：小華送 `{"operationId":"U20","messageText":"還在嗎？"}` 到 `POST /api/online/rooms/{roomId}/messages`。
- **觀測通道**：POST 回應；其後立即透過獨立連線唯讀 savedGame(R)、moves(G)、members(R)，再用原會員小明 GET /api/online/rooms/{roomId}/messages 查保存清單。小明在原房仍具會籍且未離房；兩席已到期時先記錄 Store 所見，再讀原席清單。
- **預期輸出**：首次保存讀取為原局 G、唯一棋步 (1,1)、result=in_progress、勝方空。 403 RECONNECT_EXPIRED，回應無房間快照及訊息，原席 GET 的 messages 仍為空。
- **必須不變**：原局 G、先手、唯一棋步 (1,1) 與原席不變；最後在線分別為小明 T0+10 s、小華 T0。原有空訊息清單維持。
- **預期 Red**：POST 回 403 RECONNECT_EXPIRED，但原席 GET 讀到小華「還在嗎？」。
- **需求依據**：FR-010、US2-4、FR-016

#### BE-52 兩席同到期／發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發送命令拒絕後仍寫入已逾期席位的訊息
- **前置條件**：Fixture「期限時序的一手局」；兩席最後在線均為 T0。以原席 GET 確認空訊息清單；至目標 T0+30 s 的發送及首讀，不另送 Sync 或其他房內寫命令。
- **輸入**：小華送 `{"operationId":"U20","messageText":"還在嗎？"}` 到 `POST /api/online/rooms/{roomId}/messages`。
- **觀測通道**：POST 回應；其後立即透過獨立連線唯讀 savedGame(R)、moves(G)、members(R)，再用原會員小明 GET /api/online/rooms/{roomId}/messages 查保存清單。小明在原房仍具會籍且未離房；兩席已到期時先記錄 Store 所見，再讀原席清單。
- **預期輸出**：首次保存讀取為原局 G、唯一棋步 (1,1)、result=void、勝方空。 403 RECONNECT_EXPIRED，回應無房間快照及訊息，原席 GET 的 messages 仍為空。
- **必須不變**：原局 G、先手、唯一棋步 (1,1) 與原席不變；最後在線分別為小明 T0、小華 T0。原有空訊息清單維持。
- **預期 Red**：POST 回 403 RECONNECT_EXPIRED，但原席 GET 讀到小華「還在嗎？」。
- **需求依據**：FR-010、US2-4、FR-016

#### BE-53 在線原席面對到期／發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發送命令在確認訊息時顯示錯誤的期限結果
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+25.001 s 完成 POST /api/online/rooms/{roomId}/sync。以原席 GET 確認空訊息清單；至目標 T0+30 s 的發送及首讀，不另送 Sync 或其他房內寫命令。
- **輸入**：小華送 `{"operationId":"U20","messageText":"還在嗎？"}` 到 `POST /api/online/rooms/{roomId}/messages`。
- **觀測通道**：POST 回應；其後立即透過獨立連線唯讀 savedGame(R)、moves(G)、members(R)，再用原會員小華 GET /api/online/rooms/{roomId}/messages 查保存清單。小明在原房仍具會籍且未離房；兩席已到期時先記錄 Store 所見，再讀原席清單。
- **預期輸出**：首次保存讀取為原局 G、唯一棋步 (1,1)、result=timeout、勝方為小華。 200，回應 room.status=finished，room.game.result=timeout，勝方為小華；收據、快照與 GET 恰有序號 1 的小華「還在嗎？」。
- **必須不變**：原局 G、先手、唯一棋步 (1,1) 與原席不變；最後在線分別為小明 T0、小華 T0+25.001 s。
- **預期 Red**：即使新訊息正確，快照卻是 paused、in_progress，或勝方不是小華。
- **需求依據**：FR-010、US2-4、FR-012

#### BE-54 暫離原席面對到期／發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發送命令以聊天取代原席同步而提前結束等待
- **前置條件**：Fixture「期限時序的一手局」；小華在 T0+10 s 完成 POST /api/online/rooms/{roomId}/sync。以原席 GET 確認空訊息清單；至目標 T0+30 s 的發送及首讀，不另送 Sync 或其他房內寫命令。
- **輸入**：小華送 `{"operationId":"U20","messageText":"還在嗎？"}` 到 `POST /api/online/rooms/{roomId}/messages`。
- **觀測通道**：POST 回應；其後立即透過獨立連線唯讀 savedGame(R)、moves(G)、members(R)，再用原會員小華 GET /api/online/rooms/{roomId}/messages 查保存清單。小明在原房仍具會籍且未離房；兩席已到期時先記錄 Store 所見，再讀原席清單。
- **預期輸出**：首次保存讀取為原局 G、唯一棋步 (1,1)、result=in_progress、勝方空。 200，回應 room.status=paused，room.game.result=in_progress，勝方空；收據、快照與 GET 恰有序號 1 的小華「還在嗎？」。
- **必須不變**：原局 G、先手、唯一棋步 (1,1) 與原席不變；最後在線分別為小明 T0、小華 T0+10 s。
- **預期 Red**：即使新訊息正確，快照卻是 finished、timeout 且小華勝，或小華時戳變成 T0+30 s。
- **需求依據**：FR-010、US2-4、FR-012

#### BE-55 訊息讀取不確認在線

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／GET /api/online/rooms/{roomId}/messages、members、savedGame
- **意圖**：防止讀取訊息延長原席重連期限。
- **前置條件**：Fixture「已有一則訊息」；最後在線均為 T0，時鐘停在 T0+4 s，兩席均在線；兩頁暫停輪詢，唯讀取得兩席和原局前值。
- **輸入**：小華以原憑證 GET /api/online/rooms/{roomId}/messages 一次。
- **觀測通道**：GET 回應；其後且任何同步或其他請求之前，獨立唯讀 members(R)、savedGame(R)、moves(G)。
- **預期輸出**：200，清單只含小明「你好」，序號 1。
- **必須不變**：兩席最後在線維持 T0；原局 G、先手、唯一棋步 (1,1)、in_progress 與空勝方不變。
- **預期 Red**：GET 回正確清單，但 members(R) 讀到小華最後在線為 T0+4 s。
- **需求依據**：FR-010、FR-012

#### FE-10 同房聊天及原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／兩個房內頁及房外頁
- **意圖**：防止聊天及重整破壞已確認的棋局與訊息順序
- **前置條件**：環境「瀏覽器」；Fixture「瀏覽器一手局」，小美用第三個獨立頁；小華原頁在原期限內重整。
- **輸入**：
  1. 小明輸入「你好」並傳送，兩頁看到後小華再輸入「收到」並傳送。
  2. 小美只持房碼嘗試加入並讀訊息。
  3. 小華重整自己的原頁，等待原席恢復。
- **觀測通道**：兩原頁聊天清單、房外頁及讀取回應、兩頁棋盤與回合。
- **預期輸出**：
  1. 兩頁同序顯示小明「你好」、小華「收到」。
  2. 小美無席位，讀取被拒，房外頁和回應均顯示 0 則該房訊息。
  3. 小華取得原席，兩頁仍顯示同序兩則與原一手棋盤，小華可下下一手。
- **必須不變**：原房間與原席位識別值、暱稱及顏色、第一手盤面及輪替相同。
- **預期 Red**：重整後對話順序或回合不同，或房外看到房內文字。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-11 以文字顯示標記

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

#### FE-12 聊天拒絕提示與草稿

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
| NFR-001 | 本機對手兩秒內看到棋步與新回合 | TDD Slice | FE-07 | 單次確認即可按數值門檻斷言，規格未要求統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03、BE-04、FE-06 |
| FR-003 | US1 | BE-05、FE-01 |
| FR-004 | US1 | BE-06、BE-21、FE-01、FE-02、FE-07 |
| FR-005 | US1、US2 | DB-02、BE-06、BE-13、BE-14、BE-15、BE-16、BE-17、DB-05、DB-08、DB-11、DB-14、DB-17、BE-22、BE-25、BE-28、BE-31、BE-34、BE-37、BE-42 |
| FR-006 | US1、US2 | BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、FE-01、BE-39 |
| FR-007 | US1 | BE-03、BE-04、BE-19 |
| FR-008 | US2 | DB-18、BE-35、BE-38、FE-09 |
| FR-009 | US2 | DB-04、DB-21、BE-37、FE-08 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-39、BE-40、BE-42、FE-08、BE-43、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55 |
| FR-011 | US2、US3 | DB-04、DB-21、BE-40、BE-41、FE-08、FE-10 |
| FR-012 | US3 | BE-43、BE-48、BE-49、BE-53、BE-54、BE-55、FE-10、FE-11 |
| FR-013 | US3 | BE-43、BE-44、BE-45、BE-46、BE-47、FE-10、FE-12 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-01、BE-21、DB-03、DB-04、DB-20、DB-22、BE-39、BE-40、FE-08、BE-43、BE-48、BE-49、FE-10 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-05、BE-06、BE-18、BE-19、BE-20、DB-22、BE-38、BE-39、BE-41、BE-46、BE-47、BE-48、BE-50、BE-51、BE-52 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-07 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-07 |
| SC-003 | US1 | BE-06 |
| SC-004 | US2、US3 | BE-40、FE-08、BE-49、FE-10 |
| SC-005 | US3 | BE-43、BE-46、FE-10 |

- FR-005、FR-007、FR-016、SC-003 由後端保護可重現的拒絕、競爭及提交；前端案例驗證主要流程與可見狀態，未承擔交易競爭斷言。
- FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 依使用者頁面、視覺、前景同步時間或文字節點判定，後端無這些觀測。

- 期限矩陣中的等待與保存範圍依「風險與未涵蓋」解讀。各案只有需求依據所列的斷言計入映射；跨故事恢復的訊息部分由 BE-49、FE-10 驗證。

## 風險與未涵蓋

- 參考宣告支援規劃，應用接線、可依賴的時鐘注入、容器及瀏覽器尚待實作驗證。正式 UI 選擇器與未定的錯誤文案只按有來源的按鈕文字、合約代碼及可觀察拒絕驗證。人機策略無可執行的既有基準，FE-04 驗證入口、合法應手與鎖定。
- HTTP 與 UI 案無法單獨證明是哪個交易保存逾時結果。online context 的每秒定時評估、其他來客同步或合法命令可能先保存；即使凍結時鐘或快速讀取亦然。控制測試頁避免干擾流量，第一個保存觀測用 savedGame、members、moves。真排程接線待可驗證的執行證據。
- 發訊息的到期情境保留 HTTP：逾期者面對在線、暫離或同時到期的對手，以及有資格者面對逾期對手的在線或暫離路徑。參考未提供保留相同發訊者資格、訊息寫入及裁定的獨立 service/store 命令。GET 只驗清單，Store 讀取只驗保存；評估、同步、離房及落子可另寫結果而無法替代發訊息。發訊息回應前裁定的寫入歸因未涵蓋。
- 暫停時下一手欄位可保留原回合，以 status 與能否落子判定。同步遇到終局時驗證裁定、資格及逾期席位無續期；有效席終局後時戳的額外變化未明定。
- 定時評估資料存取故障應回滾、後續依原時間判定（plan.md）。目前公開宣告尚無證實可控的部分寫入故障點，回滾歸因未涵蓋。

- **逐情境選擇。** 期限矩陣保留 BE-22～BE-36，且各用同一列的 DB-05～DB-19 檢查原操作的可歸因效果。五列為到期者遇在線、遇暫離、雙方到期，以及有資格的在線者、暫離者遇到期對手。以下逐列列出覆核作用與剩餘限制。

| 前提及案例 | 原公開交易及可區分的結果 | 首讀或現存限制 |
| --- | --- | --- |
| 小華到期，小明在線（DB-05～07、BE-22～24、BE-50） | play、leave 依原小華資格拒絕，sync 以同一到期席位只讀；相同出手前提下，目標交易應保存小明 timeout 勝 | 先查保存結果、棋步及原時戳。背景評估會替三個 HTTP 請求補寫同一勝方，直接 Store 案隔離該寫入者。發訊息維持 HTTP，403 後另讀原訊息清單。 |
| 小華到期，小明暫離（DB-08～10、BE-25～27、BE-51） | play、leave 拒絕且不能產生勝方；sync 回 paused，原小華不續期；聊天拒絕且不寫訊息 | 先查保存結果與時戳，可揭露誤判勝方、誤作廢、誤續期。回傳 paused 可驗，唯讀值無法證明 paused 已保存；其他前置同步可能已寫 paused。 |
| 兩席同時到期（DB-11～13、BE-28～30、BE-52） | play、leave 拒絕，sync 只讀；目標操作應保存 void、勝方空 | 獨立 Store 首讀能驗證漏寫 void；HTTP 評估可補寫。小明未主動離開，仍以其會籍讀原訊息，GET 的判準是會籍而非行棋資格。 |
| 小華在線，小明到期（DB-14～16、BE-31～33、BE-53） | 原小華仍是合法下一手、可離房或同步；play 拒絕，leave 釋席但小華仍是已確認勝方，sync 回可讀終局；發訊息可保留且必須顯示終局 | 先查保存勝方與棋步。離房可區分誤判認輸及未釋席；原小華已退席的最後在線沒有唯讀入口。排程可先寫 timeout，HTTP 快照或 Store 讀取無法回溯寫入者。 |
| 小華暫離、小明到期（DB-17～19、BE-34～36、BE-54） | play 拒絕並等待；leave 可認輸，勝方小明；sync 使小華在線並保存小華 timeout 勝；發訊息保留但並未返回 | play 的持久 paused 無首讀，leave 的時戳受退席限制，sync 先核小華新時戳和勝方，直接 Store 可排除排程補寫；若只觀察 HTTP，sync 先續期再由排程補寫可全數通過。 |

- 同情境候選比較取自 research.md §2–4、OpenAPI、DBML D1–D4 與參考公開宣告。HTTP/Bearer 驗接線與整合，雙頁驗顯示。OnlineRoomService.play、leave、sync 接同一 Bearer，但缺獨立建構／排程控制與提交證據；OnlineRoom 的 evaluate、checkIn、play、resign、finish 可涵蓋領域計算，但不承諾資料、身分授權及交易。assessRooms(Clock) 是可能獨立寫入者，DB-03、DB-20 驗直接定時評估效果，沒有原操作角色及拒絕路徑，不能代替命令。savedGame、moves、members 只取證。對 play、leave、sync 採同一原席與同一資料庫，但在關閉 HTTP 後單獨呼叫每一種原交易候選；不沿用另一方法對該分支的成功。發送則沒有等價的公開服務或 Store 簽章。
- 仍缺可靠的真 HTTP 排程啟停、提交來源、任意鎖交錯或中途故障證據。合法非終局棋步先確認且其後才到期，原棋步應保留；若試圖在同一席接近 30 秒且另一席未確認其返回時安排合法落子，會先受 5 秒暫停限制。勿用不可達的「30 秒前一瞬合法行棋」宣稱已驗競合。BE-37 驗兩側門檻與命令拒絕，DB-03、DB-20、DB-22 驗隔離之後的評估與終局，既有 BE-39 保護連四終局。
- BE-55 能獨立辨識 GET 偷更新在線時間，因時點兩位都在線且該期間沒有同步；GET 若只在到期後偷做裁定，真 HTTP 排程可先寫相同結果，現有證據不能可靠區分其寫入者。聊天未提供可確認的直接 Store seam，D4 依 B4 GET 與重啟讀回驗證。
