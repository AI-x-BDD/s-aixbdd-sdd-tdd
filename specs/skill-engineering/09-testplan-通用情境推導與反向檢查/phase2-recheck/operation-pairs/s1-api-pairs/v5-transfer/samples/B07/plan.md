# Test Plan: {{FEATURE_TITLE}}

## 測試範疇

- **規劃依據**：{{PLANNING_SOURCES}}
- **不納入**：
{{OUT_OF_SCOPE_ITEMS}}

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
{{DEVELOPMENT_ORDER_ROWS}}

- {{DEVELOPMENT_ORDER_NOTE}}
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
{{INTERFACE_ROWS}}

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
{{TEST_GROUP_ROWS}}

{{INTERFACE_NOTES}}

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

{{SEAM_GROUP_BLOCKS}}

## 測試資料與環境

### 環境

{{ENVIRONMENT_ITEMS}}

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
{{FIXTURE_ROWS}}

{{FIXTURE_CALCULATIONS}}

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

{{COMPARISON_ITEMS}}

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：US1-1～US1-8、FR-001～FR-007、FR-015～FR-018、NFR-001、SC-001～SC-003
- **Independent Test**：由 FE-01 驗證

#### DB-01 以原席位讀回建房成員

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`members`
- **意圖**：防止建房回傳成功卻未保存有效房主席位
- **前置條件**：環境「資料庫」
- **輸入**：小明以 `registerRoom(R,"K7M4PX",M,"小明",H明,O,Q,T0)` 建立房間，再呼叫 `members(R)`
- **觀測通道**：建房的 Admission 與另一讀取交易的成員清單
- **預期輸出**：Admission 對應 R、M；成員只有 M、小明、未準備，最後在線為 T0
- **必須不變**：無，R 在本案例才建立
- **預期 Red**：Admission 對應 M，成員清單為空
- **需求依據**：FR-001、FR-015

#### DB-02 原棋步由新讀取交易保存

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.joinRoom`、`ready`、`play`、`savedGame`、`moves`
- **意圖**：防止確認落子後讀不回該棋步
- **前置條件**：Fixture「資料存取單席房」
- **輸入**：小華以 `joinRoom("K7M4PX",W,"小華",H華,O,Q,T0)` 加入；明、華分別以各自憑證摘要、O、Q 在 T0 呼叫 `ready`，先手選明；明以 `play(R,H明,O,Q,G,1,1,T0)` 下第 1 手；呼叫 `savedGame(R)`、`moves(G)`
- **觀測通道**：加入、準備及落子的公用回傳，另交易讀回的 SavedGame 與棋步
- **預期輸出**：加入後席位為明、華，最後一位準備取得 G 與空棋步；落子後兩種讀法都回 G 的第 1 手第 1 欄，先手 M，`result=in_progress`
- **必須不變**：原房 R 與席位 M 仍在
- **預期 Red**：落子回第 1 手第 1 欄，但另讀棋步為空
- **需求依據**：FR-003、FR-005、FR-015

#### BE-01 同一建房重送保留原席位

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms`、`members`
- **意圖**：防止建房重送分配另一席位
- **前置條件**：環境「識別值」與「時間」
- **輸入**：明以同一 O 送兩次 `{"operationId":O,"nickname":"小明"}`
- **觀測通道**：兩次 HTTP 回應與 `members(roomId)`
- **預期輸出**：兩次 201 與同一 receipt；room 的 id、code、youMemberId 相同；成員只有小明；整份回應不含明的 Bearer
- **必須不變**：第二次回應的房間識別與有效席位等於首次值
- **預期 Red**：第二次 201 回不同 room.id
- **需求依據**：FR-001、FR-016

#### BE-02 最後一席只分配一次

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`、`members`
- **意圖**：防止競逐最後一席時兩個訪客都成功
- **前置條件**：Fixture「單席等候房」
- **輸入**：華與美各以自己的 Bearer 及 O 同時送 `{"operationId":O,"code":C,"nickname":"小華"}` 與小美的同格式請求；成功者再原樣重送
- **觀測通道**：兩個競逐回應、重播回應及 `members(roomId)`
- **預期輸出**：恰有一個 201，取得與明同房的空席；另一個 409 ROOM_FULL；勝方重送 201 且收據相同；只讀清單僅明與勝方，且各一不同席
- **必須不變**：房主席位與暱稱等於競逐前
- **預期 Red**：兩個競逐請求均回 201
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 找不到的房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止不存在的房碼取得席位
- **前置條件**：環境「資料庫」
- **輸入**：美以 `{"operationId":O,"code":"NOPE42","nickname":"小美"}` 加入
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND，無房間或席位收據
- **必須不變**：無，資料庫無房間
- **預期 Red**：201 並配給席位
- **需求依據**：FR-002、US1-2

#### BE-04 兩席準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`、`savedGame`
- **意圖**：防止重送與交疊準備建立第二局
- **前置條件**：Fixture「雙席等候房」
- **輸入**：明先送 `{"operationId":O}`；讀其結果後，同時送華的第一個準備與明的同操作重播；華再送原請求與另取 O 的準備。分別以先手來源選明、選華執行
- **觀測通道**：HTTP 回應與 `savedGame(roomId)`
- **預期輸出**：明首次成功只標明 ready，game 為 null；雙席 ready 後，所有帶棋局的快照與首次讀取的 G 相同，棋盤 42 格 null、moveCount=0；firstMemberId、currentMemberId 為本組指定的明或華，turnNumber=1；華的重播收據等於原收據
- **必須不變**：雙席成員與座位等於準備前
- **預期 Red**：華重播後的 game.id 與首次取得的不同
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 無權身分不能準備

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/{roomId}/ready`、`members`
- **意圖**：防止房外身分變更準備狀態
- **前置條件**：Fixture「雙席等候房」
- **輸入**：美帶自己的 Bearer 送 `{"operationId":O}`
- **觀測通道**：HTTP 回應與 `members(roomId)`
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：只有明華且均未準備
- **預期 Red**：回應 403，明的 ready 卻變為 true
- **需求依據**：FR-016

#### BE-06 棋子沉底並輪替

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`moves`
- **意圖**：防止合法落子沒有形成正確棋步
- **前置條件**：Fixture「明先手空盤」
- **輸入**：明送 `{"operationId":O,"gameId":G,"turnNumber":1,"columnNumber":1}`；華送 `{"operationId":O,"gameId":G,"turnNumber":2,"columnNumber":1}`，各用新 O
- **觀測通道**：每次 HTTP 回應的 room.game 與 `moves(G)`
- **預期輸出**：每次 200；第 1 手在第 1 欄第 1 列屬明，moveCount=1 且輪到華；第 2 手在同欄第 2 列屬華，moveCount=2 且輪到明；讀回棋步按該手數順序排列
- **必須不變**：棋局 G、先手明及第二手前的第一顆棋保持原值
- **預期 Red**：第 2 手停在第 3 列
- **需求依據**：FR-004、FR-005、FR-015

#### BE-07 同時重送只確認一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止同一手在競態中生效兩次
- **前置條件**：Fixture「明先手空盤」
- **輸入**：明以同一 Bearer、同一 O 同時發兩個 `{"operationId":O,"gameId":G,"turnNumber":1,"columnNumber":1}`；兩個完成後先讀保存值，再晚送一次原請求
- **觀測通道**：各 HTTP 回應、兩個競逐請求完成後以及晚送後的唯讀 `savedGame(roomId)`
- **預期輸出**：皆為 200 且 receipt 相同，只有第 1 手第 1 欄；可見盤面僅一顆棋，moveCount=1，下一手 2 輪到華
- **必須不變**：棋局與先手等於輸入前；晚送前已保存的棋步與收到晚送後一致
- **預期 Red**：兩個收據都回成功，但唯讀看到兩筆棋步
- **需求依據**：FR-005、FR-016、SC-003

#### BE-08 操作 ID 衝突不再執行

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止舊操作 ID 配新輸入再次落子
- **前置條件**：Fixture「一手對局」
- **輸入**：明使用第一手的同一 O，但把第 1 欄改為第 2 欄後送 `{"operationId":O,"gameId":G,"turnNumber":1,"columnNumber":2}`
- **觀測通道**：HTTP 回應與 回應完成後、任何下一筆業務請求之前的 `savedGame(roomId)`
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：唯讀棋步、勝負與先手等於原值
- **預期 Red**：200 回第 2 欄收據
- **需求依據**：FR-016

#### BE-09 非當前玩家時拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止非當前玩家的請求改變棋局
- **前置條件**：Fixture「明先手空盤」
- **輸入**：華在明的首回合送 `{"operationId":O,"gameId":G,"turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 回應與 回應完成後、任何下一筆業務請求之前的 `savedGame(roomId)`
- **預期輸出**：409 WRONG_TURN
- **必須不變**：棋局 ID、先手、盤面、手數與結果保持輸入前的快照值
- **預期 Red**：華首回合可落子
- **需求依據**：FR-005、US1-5

#### BE-10 手數過時時拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止手數過時的請求改變棋局
- **前置條件**：Fixture「一手對局」
- **輸入**：華送 `{"operationId":O,"gameId":G,"turnNumber":1,"columnNumber":2}`
- **觀測通道**：HTTP 回應與 回應完成後、任何下一筆業務請求之前的 `savedGame(roomId)`
- **預期輸出**：409 STALE_TURN
- **必須不變**：棋局 ID、先手、盤面、手數與結果保持輸入前的快照值
- **預期 Red**：第 2 顆棋仍被確認
- **需求依據**：FR-005、US1-5

#### BE-11 欄已滿時拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止欄已滿的請求改變棋局
- **前置條件**：Fixture「第 3 欄六顆」
- **輸入**：明將第 7 手下在第 3 欄：`{"operationId":O,"gameId":G,"turnNumber":7,"columnNumber":3}`
- **觀測通道**：HTTP 回應與 回應完成後、任何下一筆業務請求之前的 `savedGame(roomId)`
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：棋局 ID、先手、盤面、手數與結果保持輸入前的快照值
- **預期 Red**：第 7 手仍被保存
- **需求依據**：FR-005、US1-5

#### BE-12 欄越界時拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止欄越界的請求改變棋局
- **前置條件**：Fixture「明先手空盤」
- **輸入**：明分別在獨立新局送 `{"operationId":O,"gameId":G,"turnNumber":1,"columnNumber":0}` 與 `{"operationId":O,"gameId":G,"turnNumber":1,"columnNumber":8}`
- **觀測通道**：HTTP 回應與 回應完成後、任何下一筆業務請求之前的 `savedGame(roomId)`
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：棋局 ID、先手、盤面、手數與結果保持輸入前的快照值
- **預期 Red**：越界請求增加一手
- **需求依據**：FR-005、US1-5

#### BE-13 已有終局時拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止已有終局的請求改變棋局
- **前置條件**：Fixture「七手終局」
- **輸入**：華送 `{"operationId":O,"gameId":G,"turnNumber":8,"columnNumber":2}`
- **觀測通道**：HTTP 回應與 回應完成後、任何下一筆業務請求之前的 `savedGame(roomId)`
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：棋局 ID、先手、盤面、手數與結果保持輸入前的快照值
- **預期 Red**：保存在勝局後的第 8 手
- **需求依據**：FR-005、FR-016、US1-5

#### BE-14 房外玩家時拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止房外玩家的請求改變棋局
- **前置條件**：Fixture「明先手空盤」
- **輸入**：美帶自己的 Bearer 送 `{"operationId":O,"gameId":G,"turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 回應與 回應完成後、任何下一筆業務請求之前的 `savedGame(roomId)`
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：棋局 ID、先手、盤面、手數與結果保持輸入前的快照值
- **預期 Red**：房外請求被保存為第 1 手
- **需求依據**：FR-016

#### BE-15 不同方向的連四都判勝

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止完成連四後漏判勝方
- **前置條件**：Fixture「明先手空盤」
- **輸入**：逐手送「欄序」的直、橫、右上斜、右下斜四組；每手由該手合法玩家帶 O、G、手數與欄號提交
- **觀測通道**：各手的 HTTP room.game 與末手後的 `savedGame(roomId)`
- **預期輸出**：末手前皆 in_progress；末手 200、finished、result=connect_four、winnerMemberId=明、moveCount 分別為 7、7、11、11，currentMemberId 與 turnNumber 皆 null；唯讀結果相同
- **必須不變**：棋局 G、先手與末手前盤上棋子維持原值
- **預期 Red**：右下斜最後一手確認後仍 in_progress
- **需求依據**：FR-006、US1-6

#### BE-16 無連四的滿盤判和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止整盤落滿且無連四仍可行棋
- **前置條件**：Fixture「明先手空盤」
- **輸入**：依「欄序」和局組提交第 1 至 42 手
- **觀測通道**：各手 HTTP room.game 與末手後 `savedGame(roomId)`
- **預期輸出**：第 41 手仍 in_progress；第 42 手 200、finished、moveCount=42、result=draw、winnerMemberId 與下一手欄位皆 null；唯讀結果為 draw
- **必須不變**：既有 41 顆位置與先手保持原值
- **預期 Red**：第 42 手後 result=in_progress
- **需求依據**：FR-006、US1-6

#### BE-17 第 42 手連四判勝

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止滿盤優先於同一手形成的連四
- **前置條件**：Fixture「明先手空盤」
- **輸入**：依「欄序」滿盤勝組提交第 1 至 42 手
- **觀測通道**：各手 HTTP room.game 與末手後 `savedGame(roomId)`
- **預期輸出**：第 41 手仍 in_progress；第 42 手 200、finished、moveCount=42、result=connect_four、winnerMemberId=華，下一手欄位皆 null；唯讀結果為 connect_four、勝方華
- **必須不變**：既有 41 顆位置與先手保持原值
- **預期 Red**：第 42 手被判 draw
- **需求依據**：FR-006、US1-6

#### BE-18 等候離開取消準備並可補位

- **類型**：TDD Slice
- **介面／seam**：B1、B3、D1／`POST /api/online/rooms/{roomId}/leave`、`members`、join
- **意圖**：防止等候房離席留下已準備狀態
- **前置條件**：Fixture「雙席等候房」
- **輸入**：明、華分組作離開者；每組讓留下的人先準備；離開者送 `{"operationId":O}`，立即唯讀，再原樣重送後由美用 C 加入
- **觀測通道**：leave 和 join 回應；leave 完成後補位前的 `members(roomId)`
- **預期輸出**：離開與重播均為 200，receipt 相同且 room=null；首次唯讀只有留下者且 ready=false；美 201 取得釋出席位，同房仍 waiting
- **必須不變**：原房識別及留下者席位保持原值
- **預期 Red**：補位成功，但離開後首次唯讀留下者 ready=true
- **需求依據**：FR-007、FR-016、US1-7

#### BE-19 最後離開關閉房碼

- **類型**：TDD Slice
- **介面／seam**：B1、B3、D1／`POST /api/online/rooms/{roomId}/leave`、`members`、join
- **意圖**：防止空房的房碼仍可使用
- **前置條件**：Fixture「單席等候房」
- **輸入**：明送 `{"operationId":O}`；立即讀 members，再由美用原 C 加入
- **觀測通道**：leave 與 join HTTP、補位前 `members(roomId)`
- **預期輸出**：leave 200；members 為空；join 404 ROOM_NOT_FOUND
- **必須不變**：無，唯讀可見的唯一有效席位被釋出
- **預期 Red**：清單為空但舊房碼 join 回 201
- **需求依據**：FR-002、FR-007、US1-7

#### FE-01 雙頁建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1～B3／建房、入房、準備與落子
- **意圖**：防止兩頁無法共用一局走到同一勝方
- **前置條件**：環境「瀏覽器」；先手固定明
- **輸入**：
  1. 小明在「線上雙人」輸入暱稱小明，點「建立房間」。
  2. 小華在另一獨立頁填小華及實際房碼 C，點「加入房間」。
  3. 兩人各按「準備」。
  4. 依回合逐手點第 1、2、1、2、1、2 欄。
  5. 小明點第 1 欄。
- **觀測通道**：兩頁房碼、座位、盤面、手數、回合提示與欄位控制；每手先觀察確認，再操作下一手
- **預期輸出**：
  1. 顯示 C、小明席位及「等待朋友加入」。
  2. 兩頁顯示同一 C、相同雙席名單並辨識各自座位。
  3. 兩頁顯示同一局的空盤、0 手；明看到「輪到你了」，華看到「等待對手落子」。
  4. 每手兩頁顯示同一棋步、手數和下一位，只有下一位能選未滿欄。
  5. 兩頁顯示 7 手、「小明獲勝」，各欄停用。
- **必須不變**：進入同房後，兩頁的房碼與兩席歸屬至終局保持一致
- **預期 Red**：第 7 手後華頁還顯示第 6 手，沒有小明獲勝
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到快照不回退

- **類型**：TDD Slice
- **介面／seam**：F2／雙頁棋盤的同房同步回應
- **意圖**：防止晚到的舊快照覆蓋新盤
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：於明下第 1 手第 1 欄前截留華的真實空盤同步回應；讓明完成第 1 手，讓華先收到帶第 1 手的新版本，再釋放帶空盤的低版本；同法另組釋放另一房的舊同步回應
- **觀測通道**：華頁每筆回應釋放後的棋盤、手數、回合與可用欄
- **預期輸出**：每次釋放後仍顯示同房第 1 手、1 手、「輪到你了」
- **必須不變**：新版本已呈現的盤面及可用欄保持不變
- **預期 Red**：釋放舊回應後華頁變成 0 手
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人繼續走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單和同機棋盤
- **意圖**：防止加入線上功能後同機玩家不能繼續輪替
- **前置條件**：環境「瀏覽器」
- **輸入**：點「同機雙人」，依序點第 1、2 欄
- **觀測通道**：同機棋盤和回合
- **預期輸出**：先後在兩欄底部出現紅、黃棋各一顆，輪回第一位
- **必須不變**：第一顆棋在第二手後仍是原位
- **預期 Red**：第二手無法放置黃棋
- **需求依據**：FR-017、US1-8

#### FE-04 人機模式可以走完一輪

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單和人機棋盤
- **意圖**：防止新增線上入口後電腦對手不再走棋
- **前置條件**：環境「瀏覽器」
- **輸入**：點「人機對戰」，玩家點第 4 欄並觀察電腦完成一手
- **觀測通道**：棋盤、席位及輸入控制
- **預期輸出**：玩家的第 4 欄底部有一顆棋，電腦另下一顆合法棋；電腦走棋期間停用輸入，完成後玩家可下
- **必須不變**：電腦落子後玩家原棋仍在第 4 欄底部
- **預期 Red**：一直只有一顆棋，沒有電腦棋
- **需求依據**：FR-017、US1-8

#### FE-05 線上桌遊樣式符合設計

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房畫面
- **意圖**：防止線上房套用錯誤的外觀
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：明點第 1 欄、華點第 2 欄後觀察棋盤與文字
- **觀測通道**：線上房畫面的渲染樣式與棋色
- **預期輸出**：背景為 #0B1630、紅棋 #F76472、黃棋 #FFD15C，字型採 UI 規格的系統 sans-serif 字體堆疊
- **必須不變**：兩手前後背景與字體等於規格值
- **預期 Red**：紅黃棋皆呈同一顏色
- **需求依據**：FR-018、US1-8

#### FE-06 房滿或關閉時顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1、B1、B3／加入房間
- **意圖**：防止加入遭拒後畫面漏報原因
- **前置條件**：Fixture「雙頁等候房」
- **輸入**：美以 C 加入滿房；另組讓明、華按「離開房間」關房後，美再用原 C 加入
- **觀測通道**：美頁入房表單及兩頁席位
- **預期輸出**：滿房顯示「房間已滿」；舊房碼顯示「找不到房間，或房碼已失效」；美留在入房表單
- **必須不變**：滿房組的原兩席未換人
- **預期 Red**：美留在表單但沒有錯誤訊息
- **需求依據**：FR-002、US1-2

#### NV-01 本機雙頁同步上限

- **類型**：NFR 驗證
- **介面／seam**：F2、B2、B3／落子確認與對手界面
- **意圖**：防止對手畫面在本機同步超過 2 秒
- **前置條件**：Fixture「雙頁空盤」；環境「效能」
- **量測步驟**：每局明、華交替下 1、2、1、2、1、2，使用 10 個獨立新局，共 60 手。以同一量測時基，從提交頁收到成功落子回應起到對手頁同一手棋與新回合皆出現；若畫面已更新，記 0 毫秒。
- **觀測通道**：有效的成功回應、對手頁棋盤手數及回合、60 筆時間
- **通過門檻**：60 筆均在 2,000 毫秒內；缺任一筆或任一筆超時即失敗
- **執行時機**：US1 全部案例完成後，以及上線前
- **需求依據**：NFR-001、SC-002、US1-4

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
{{NFR_COVERAGE_ROWS}}

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
{{COVERAGE_ROWS}}

{{COVERAGE_NOTES}}

## 風險與未涵蓋

{{RISK_ITEMS}}
