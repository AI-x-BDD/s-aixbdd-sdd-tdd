# P2-5 合併前自然候選

- **隔離與時間**：每個案例與資料列使用全新 MySQL 8.4 Testcontainers 的 connect_four_test，先以 Flyway 遷移。重啟僅停服務，保留同庫。T0 為 2026-12-13T00:00:00Z，只有案例列出偏移才移動業務 Clock。需要隔離的 Store 案例先關閉用於安排前提的 HTTP context 再移動時間，由獨立 Store 連同庫。唯讀觀測使用獨立連線。依 research.md §3–4 與 OnlineTestEnvironment。
- **雙頁**：Playwright Chromium，A、B、C 各獨立 BrowserContext，Vite 同源接真 HTTP 及 MySQL，測試埠 5194、8194。每案重開頁面及 DB。同步效能使用正常連線與前景頁、無額外網路延遲，從成功回應到對手畫面以同一單調時間軸量測。
- **先手**：預設先手小明。抽籤另一分支固定小華。欄由左 1 起，列從底 1 起，HTTP board 由頂列開始。與方向、和局及滿盤連四有關的序列已逐手檢核。
- **身分與操作**：A、B、C 是各頁獨立生成的憑證，對應小明、小華、小美。HTTP 為 Authorization Bearer；Store 使用相應雜湊及正規化請求摘要。O<n> 表示尾數對應標號的測試 UUID，例如 O1 為 00000000-0000-4000-8000-000000000001。重送沿用原值。R、G、房碼及會員識別取自成功回應，唯 Store 初建的 R、M 由測試給定不同 UUID。

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| Store 單席房 | 小明與 K7M4PX | 以 DB 首案的測試 UUID、A 雜湊及 T0 呼叫 registerRoom | US1 CA-01 之後 |
| 單席等候房 | 小明是唯一席位 | A 送 POST /api/online/rooms {operationId: O1, nickname: 小明} | US1 CA-03 之後 |
| 雙席等候房 | 小明、小華各一席 | 用「單席等候房」，B 送 POST /api/online/rooms/join {operationId: O2, code: 房碼, nickname: 小華} | US1 CA-04 之後 |
| 空盤對局 | 雙方已準備，空 6×7 盤 | 用「雙席等候房」，A、B 依序 POST /api/online/rooms/{roomId}/ready {operationId: O4} 與 {operationId: O5} | US1 CA-07 之後 |
| 已確認一手 | 欄1列1為先手，後手待下第2手 | 用「空盤對局」，先手 POST /api/online/rooms/{roomId}/moves {operationId: O8, gameId: G, turnNumber: 1, columnNumber: 1} | US1 CA-12 之後 |
| 滿三欄 | 欄3六顆交替 | 用「空盤對局」，依序同欄3由雙方合法送第1至6手，操作 ID O8 至 O13 | US1 CA-12 之後 |
| 七手終局 | 先手直連四 | 用「空盤對局」，透過 moves 按手數選欄1、2、1、2、1、2、1，操作 ID O8 至 O14 | US1 CA-19 之後 |
| 瀏覽器雙席等候房 | 小明及小華各一頁 | A 選線上雙人、暱稱小明、建立房間；B 選線上雙人、暱稱小華、填 A 顯示的房碼、加入房間 | US1 CA-27 之後 |
| 瀏覽器空盤 | 兩頁開同一局空盤 | 用「瀏覽器雙席等候房」，依次按 A、B 的「準備」 | US1 CA-27 之後 |
| 房內已有兩則 | 第1手欄1；小明你好、小華好棋 | 用「已確認一手」，依次 POST /api/online/rooms/{roomId}/messages，A {operationId: O30, messageText: 你好}、B {operationId: O31, messageText: 好棋} | US3 CA-54 之後 |
| 瀏覽器有兩則 | A、B 同房同序 | 用「瀏覽器空盤」，A 落欄1，再依序由 A 發你好、B 回好棋 | US3 CA-67 之後 |

#### CA-01 提交房間與房主席位

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止建房成功後讀不回原房主席位
- **前置條件**：環境「隔離與時間」
- **輸入**：以新測試 UUID R、M、O，房碼 K7M4PX、暱稱小明、M 的測試雜湊、該命令摘要與 T0 呼叫 registerRoom，再讀 members(R)。
- **觀測通道**：Admission 回傳及獨立連線的 members(R)
- **預期輸出**：Admission 的房及會員識別為 R、M。會員清單只有 M，暱稱小明、準備為假。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：Admission 成功但讀回的會員清單為空。
- **需求依據**：FR-001、FR-015

#### CA-02 公開資料層接續保存棋步

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.joinRoom、ready、play、moves、savedGame
- **意圖**：防止公開交易回成功後棋步無法讀回
- **前置條件**：Fixture「Store 單席房」。
- **輸入**：小華用房碼 K7M4PX、測試身分 B、O2 加入。A、B 在 T0 以 O4、O5 準備，先手固定 A；A 以 O8、原 gameId、第1手、欄7 呼叫 play，憑證雜湊及內容摘要使用各原請求值。
- **觀測通道**：Played、獨立連線的 moves 及 savedGame
- **預期輸出**：回傳僅第1手欄7列1。moves 為該局第1手欄7一筆，savedGame 同 gameId、firstMemberId 為 A、result=in_progress。
- **必須不變**：既有房識別、原席位及暱稱不變。
- **預期 Red**：Played 有一手但 moves 為空。
- **需求依據**：FR-003、FR-005、FR-015

#### CA-03 原建房操作只建立一次

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建房回應遺失後重送配置第二組房碼及座位
- **前置條件**：環境「隔離與時間」
- **輸入**：小明以憑證 A 送兩次 {operationId: O1, nickname: 小明}，第二次重送前丟棄第一次回應給呼叫者，獨立記錄第一次原始回應。
- **觀測通道**：兩次 HTTP 回應及第一次 roomId 的 members
- **預期輸出**：兩次 201，原收據、room.id、room.code、room.youMemberId 一致。
- **必須不變**：首次提交後的房主席位仍只有小明。
- **預期 Red**：第二次 201 回另一個 room.id。
- **需求依據**：FR-001、FR-015、FR-016

#### CA-04 加入重送保留原席位

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止重送加入取得另一座位
- **前置條件**：Fixture「單席等候房」
- **輸入**：小華 B 以 {operationId: O2, code: 房碼, nickname: 小華} 加入並重送同一請求。
- **觀測通道**：兩次回應及 members
- **預期輸出**：兩次 201 且原收據相同，兩名會員同房、席色互異，B 的 youMemberId 為原收據的 memberId。
- **必須不變**：小明的原房、席位、暱稱不變。
- **預期 Red**：第二次拒絕或回新 memberId。
- **需求依據**：FR-001、FR-002、FR-016、US1-1

#### CA-05 兩人同搶最後一席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止最後一席分給兩個人
- **前置條件**：Fixture「單席等候房」
- **輸入**：B 小華與 C 小美，各用獨立 operationId O2、O3，以原房碼並行加入。
- **觀測通道**：兩次回應及寫入完成後的 members
- **預期輸出**：一個 201、另一個 409 ROOM_FULL。停在等候階段，會員恰為房主及成功者。
- **必須不變**：房主仍在原座位。
- **預期 Red**：兩次皆 201。
- **需求依據**：FR-002、FR-016、US1-2

#### CA-06 不存在的房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止查無房碼時配置席位
- **前置條件**：環境「隔離與時間」
- **輸入**：C 送 {operationId: O3, code: NONE22, nickname: 小美}，資料庫無房。
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND，無房間資料。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：201 並建立席位。
- **需求依據**：FR-002、US1-2

#### CA-07 準備重送仍開同一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止第二席準備重送建立兩局
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小明送 {operationId: O4}，小華並行兩次送 {operationId: O5}。各獨立資料列以環境「先手」抽籤兩個輸出各執行一次。
- **觀測通道**：各回應、獨立連線的 members 及 savedGame
- **預期輸出**：第一回應僅小明 ready、game=null。小華兩回應 200，原收據一致，同一 game.id、6×7 空盤、moveCount=0、turnNumber=1，firstMemberId 與 currentMemberId 均為該資料列指定席位。
- **必須不變**：暱稱與席位不變。
- **預期 Red**：小華重送回另一個 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### CA-08 房外身分無權修改或讀取房間

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／ready、moves、leave、sync
- **意圖**：防止房碼被當成受保護操作的身分
- **前置條件**：Fixture「空盤對局」
- **輸入**：各獨立樣本由 C 携原房碼作 Bearer，以房間 id 呼叫 ready {operationId: O6}、moves {operationId: O6, gameId: G, turnNumber: 1, columnNumber: 1}、leave {operationId: O6} 或 sync（無主體）。
- **觀測通道**：HTTP 回應、members、savedGame
- **預期輸出**：拒絕且不回傳房間快照、收據、棋盤或訊息；若以 C 合法的房外憑證送同樣請求，403 ROOM_FORBIDDEN。
- **必須不變**：會員、棋局與棋步不變。
- **預期 Red**：房碼憑證可操控或讀回該房。
- **需求依據**：FR-011、FR-016

#### CA-09 重用同一操作識別但更改請求

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止同一憑證以原識別執行不同建房命令
- **前置條件**：Fixture「單席等候房」
- **輸入**：A 用建房已確認的 O1 改送 {operationId: O1, nickname: 小美}。
- **觀測通道**：HTTP 回應與原房 members
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：原會員仍是小明，席位不變。
- **預期 Red**：201 並建立新房。
- **需求依據**：FR-016

#### CA-10 等候離房釋放席位並清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止等候離房後舊準備隨補位帶入新組合
- **前置條件**：Fixture「雙席等候房」，小明先送準備 O4。
- **輸入**：小華送 leave {operationId: O6}，首讀後小美以 {operationId: O7, code: 房碼, nickname: 小美} 加入。
- **觀測通道**：leave 回應；離房後補位前讀 members，加入回應。
- **預期輸出**：leave 為 200、room=null；首次讀只有小明且 ready=false；加入為 201，兩席為小明與小美，game=null。
- **必須不變**：小明的會員 id 和席色不變。
- **預期 Red**：補位前小明仍是 ready=true。
- **需求依據**：FR-007、US1-7

#### CA-11 最後離開使舊房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止空房的房碼仍能分配座位
- **前置條件**：Fixture「單席等候房」
- **輸入**：小明送 leave {operationId: O6}，C 以 {operationId: O7, code: 原房碼, nickname: 小美} 加入。
- **觀測通道**：兩回應、離開後立即讀 members
- **預期輸出**：200 且 leave 的 room=null；原房活躍會員 0；再加入回 404 ROOM_NOT_FOUND。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：C 收到 201 並取得席位。
- **需求依據**：FR-002、FR-007、US1-7

#### CA-12 重力落子並換手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止落子跳過該欄最低空格
- **前置條件**：Fixture「空盤對局」
- **輸入**：先手送 {operationId: O8, gameId: G, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，盤只有先手席色在欄1列1，lastMove 對應手數1、欄1、列1。moveCount=1、turnNumber=2、currentMemberId=後手，保存棋步只有第1手欄1。
- **必須不變**：先手、會員與 in_progress 結果不變。
- **預期 Red**：棋子出現在頂列，或目前玩家仍是先手。
- **需求依據**：FR-004、FR-005、US1-4

#### CA-13 同手同時重送只落一子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止重送落子額外加一手
- **前置條件**：Fixture「空盤對局」
- **輸入**：先手並行兩次送 {operationId: O8, gameId: G, turnNumber: 1, columnNumber: 7}。兩回應後再重送同一請求。
- **觀測通道**：三次回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：三次 200，收據為同一棋步，只有欄7列1有先手棋子，moveCount=1、turnNumber=2，後手可動，保存棋步恰一筆。
- **必須不變**：先手及 in_progress 結果不變。
- **預期 Red**：保存兩筆棋步或換手兩次。
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### CA-14 錯誤玩家不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止錯誤玩家的請求存成有效棋步
- **前置條件**：Fixture「空盤對局」；時間仍 T0。
- **輸入**：後手送 {operationId: O40, gameId: G, turnNumber: 1, columnNumber: 2}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### CA-15 錯誤手數不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止錯誤手數的請求存成有效棋步
- **前置條件**：Fixture「已確認一手」；時間仍 T0。
- **輸入**：後手送 {operationId: O40, gameId: G, turnNumber: 1, columnNumber: 2}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 STALE_TURN。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### CA-16 滿欄不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿欄的請求存成有效棋步
- **前置條件**：Fixture「滿三欄」；時間仍 T0。
- **輸入**：先手送 {operationId: O40, gameId: G, turnNumber: 7, columnNumber: 3}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### CA-17 欄號 0 低於下界

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止欄號低於下界的請求存成有效棋步
- **前置條件**：Fixture「空盤對局」；時間仍 T0。
- **輸入**：先手送 {operationId: O40, gameId: G, turnNumber: 1, columnNumber: 0}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### CA-18 欄號 8 高於上界

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止欄號高於上界的請求存成有效棋步
- **前置條件**：Fixture「空盤對局」；時間仍 T0。
- **輸入**：先手送 {operationId: O40, gameId: G, turnNumber: 1, columnNumber: 8}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### CA-19 直連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止直連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 1、2、1、2、1、2 逐手送合法落子，前綴無終局。
- **輸入**：第 7 手由先手送 {operationId: O90, gameId: G, turnNumber: 7, columnNumber: 1}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄1列4第7手。status=finished、result=connect_four、winnerMemberId=先手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 6 手的棋步及席色不變。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6、SC-001

#### CA-20 橫連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止橫連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 1、1、2、2、3、3 逐手送合法落子，前綴無終局。
- **輸入**：第 7 手由先手送 {operationId: O90, gameId: G, turnNumber: 7, columnNumber: 4}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄4列1第7手。status=finished、result=connect_four、winnerMemberId=先手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 6 手的棋步及席色不變。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### CA-21 右上斜連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止右上斜連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 4、4、5、3、7、6、6、1、5、7、4、5、6、4、2 逐手送合法落子，前綴無終局。
- **輸入**：第 16 手由後手送 {operationId: O90, gameId: G, turnNumber: 16, columnNumber: 6}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄6列4第16手。status=finished、result=connect_four、winnerMemberId=後手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 15 手的棋步及席色不變。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### CA-22 右下斜連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止右下斜連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 6、7、2、5、2、6、5、4、6、5、2、5、4、7、4 逐手送合法落子，前綴無終局。
- **輸入**：第 16 手由後手送 {operationId: O90, gameId: G, turnNumber: 16, columnNumber: 4}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄4列4第16手。status=finished、result=connect_four、winnerMemberId=後手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 15 手的棋步及席色不變。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### CA-23 滿盤和局裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤和局被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 3、6、1、2、3、7、6、5、3、5、1、6、2、3、3、2、4、4、4、5、3、6、2、6、1、1、6、2、5、7、2、7、5、5、7、4、4、4、7、7、1 逐手送合法落子，前綴無終局。
- **輸入**：第 42 手由後手送 {operationId: O90, gameId: G, turnNumber: 42, columnNumber: 1}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄1列6第42手。status=finished、result=draw、winnerMemberId=null；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 41 手的棋步及席色不變。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### CA-24 滿盤連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 5、6、6、3、7、5、7、6、2、4、5、7、2、3、3、1、1、2、1、3、5、6、1、1、1、6、7、2、2、3、7、3、6、2、5、7、4、5、4、4、4 逐手送合法落子，前綴無終局。
- **輸入**：第 42 手由後手送 {operationId: O90, gameId: G, turnNumber: 42, columnNumber: 4}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄4列6第42手。status=finished、result=connect_four、winnerMemberId=後手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 41 手的棋步及席色不變。
- **預期 Red**：最終棋步保存但 result 為 draw。
- **需求依據**：FR-006、US1-6

#### CA-25 終局後拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局後再落一子
- **前置條件**：Fixture「七手終局」
- **輸入**：後手以 {operationId: O91, gameId: G, turnNumber: 8, columnNumber: 2} 送出。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；connect_four 與先手勝方不變。
- **預期 Red**：加入第八手。
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### CA-26 兩席同步同一最新棋盤

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同步回傳已確認手數之前的快照
- **前置條件**：Fixture「已確認一手」
- **輸入**：T0 下 A、B 分別以原憑證同步無主體。
- **觀測通道**：兩個 HTTP 回應
- **預期輸出**：均 200，同 room、同 game、同盤同手，moveCount=1、turnNumber=2、currentMemberId=後手；youMemberId 各對應本人。
- **必須不變**：會員、先手及 in_progress 結果不變。
- **預期 Red**：其中一頁收到空盤。
- **需求依據**：FR-004、FR-015、US1-4

#### CA-27 雙頁從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、入房、準備及棋盤
- **意圖**：防止兩頁無法共用同一局並看到同一勝方
- **前置條件**：環境「雙頁」與「先手」，小明 A、小華 B 從首頁出發。
- **輸入**：
  1. 小明選「線上雙人」，填「暱稱」小明，按「建立房間」。
  2. 小華選「線上雙人」，填「暱稱」小華與小明頁上的「房碼」，按「加入房間」。
  3. 小明先按「準備」，等兩頁顯示小明已準備，小華再按「準備」。
  4. 從顯示「輪到你了」者開始交替點欄 1、2、1、2、1、2，在每手雙頁更新後才點下一手。
  5. 先手點欄1完成第7手。
- **觀測通道**：兩頁房碼、暱稱、席色、準備、棋盤、輪替提示與終局。第 1 至 6 手記錄伺服器成功回應與對手畫面更新時間。
- **預期輸出**：
  1. 小明看到新房碼與「等待朋友加入」。
  2. 兩頁同房碼，看到不同且各自正確的席位。
  3. 第一次準備後尚未開局，第二次後雙頁同一 6×7 空盤，同一人先手。
  4. 每步按重力落子，雙頁手數及輪替相同，只有當前玩家可落子。自每手成功確認至對手看到該手與新回合 ≤2.000 秒。
  5. 兩頁七手、欄1底部四顆先手棋、同一勝方，欄全停用。
- **必須不變**：建房後房碼及原席位保持一致。
- **預期 Red**：一頁終局顯示先手勝，另一頁仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### CA-28 舊同步回應不能回退

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤畫面
- **意圖**：防止舊房間版本回退已確認棋盤
- **前置條件**：Fixture「瀏覽器空盤」；保留 B 開局的真實同步回應，先完成 A 的欄1落子並顯示新版於 B。
- **輸入**：向 B 交付先前保留的同房較低 revision 回應。
- **觀測通道**：交付前及交付後首個畫面的盤、手數、提示、欄可用性
- **預期輸出**：交付後仍顯示欄1列1有第1手、手數1、B「輪到你了」。
- **必須不變**：首個新版畫面的盤與可選欄維持一樣。
- **預期 Red**：舊回應把盤清空並停用 B 的欄。
- **需求依據**：FR-004、US1-4

#### CA-29 同機雙人入口仍可玩

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止同機雙人既有落子流程失效
- **前置條件**：環境「雙頁」之一開首頁。
- **輸入**：選「同機雙人」，在空盤點欄1。
- **觀測通道**：棋盤、席位及輪替畫面
- **預期輸出**：欄1底部出現先手棋，另一席輪到，待走欄可用。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：點欄後棋盤不更新。
- **需求依據**：FR-017、US1-8

#### CA-30 人機對戰入口仍可玩

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止人機對戰既有落子流程失效
- **前置條件**：環境「雙頁」之一開首頁。
- **輸入**：選「人機對戰」，在空盤點欄1。
- **觀測通道**：棋盤、席位及輪替畫面
- **預期輸出**：欄1底部出現玩家棋，電腦行棋期間停用輸入，電腦合法走一手後輪回玩家。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：點欄後棋盤不更新。
- **需求依據**：FR-017、US1-8

#### CA-31 線上對局使用指定視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤失去指定棋色與配色
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：依回合在欄1、2各確認一手，聚焦可用的欄3。
- **觀測通道**：兩頁渲染樣式、棋子和欄按鈕
- **預期輸出**：深藍 #0B1630，紅 #F76472、黃 #FFD15C，字體配置為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif，欄3可聚焦且回合有文字。
- **必須不變**：盤面仍為 7 欄×6列。
- **預期 Red**：紅黃同色。
- **需求依據**：FR-018、US1-8

#### CA-32 第三人看到房滿

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止加入被拒時沒有原因
- **前置條件**：Fixture「瀏覽器雙席等候房」；環境「雙頁」增第三獨立頁。
- **輸入**：小美選「線上雙人」，填暱稱小美、已滿房碼，按「加入房間」。
- **觀測通道**：小美表單及可用的房內畫面
- **預期輸出**：小美仍在表單，顯示「房間已滿」。
- **必須不變**：兩原席位及房碼不變。
- **預期 Red**：小美入房或表單沒有原因。
- **需求依據**：FR-002、US1-2

#### CA-33 第三人看到房碼失效

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止加入被拒時沒有原因
- **前置條件**：環境「隔離與時間」無房；環境「雙頁」增第三獨立頁。
- **輸入**：小美選「線上雙人」，填暱稱小美、NONE22，按「加入房間」。
- **觀測通道**：小美表單及可用的房內畫面
- **預期輸出**：小美仍在表單，顯示「找不到房間，或房碼已失效」。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：小美入房或表單沒有原因。
- **需求依據**：FR-002、US1-2

#### CA-34 Store 同步保存本人在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止讀取並返回時沒有保存本人在線時間
- **前置條件**：Fixture「已確認一手」；關閉建立前提用的 HTTP context 後才推進時鐘。
- **輸入**：以後手的原雜湊呼叫 sync(R, 後手雜湊, T0+29.999999 秒的 Clock)，先手在 T0+28 秒剛同步。
- **觀測通道**：同步回傳，隨即 於獨立連線讀 `OnlineRoomStore.members(roomId)`；操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：同步回傳 playing；後手 lastSeenAt 等於 T0+29.999999 秒。
- **必須不變**：先手的 lastSeenAt 恰為 T0+28 秒，棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：回傳 playing 但後手讀回仍是 T0。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-3

#### CA-35 定時評估自行保存逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止定時掃描漏存已到期結果
- **前置條件**：Fixture「已確認一手」；後手 B 在 T0+29 秒同步，A 自 T0 未同步。關掉 HTTP context，獨立 Store 連同庫。
- **輸入**：在 T0+30 秒呼叫 assessRooms(Clock) 一次。
- **觀測通道**：操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：savedGame 的 result=timeout，winner 為 B。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；A、B 的 lastSeenAt 不變。
- **預期 Red**：savedGame 仍為 in_progress，直到另一次同步才裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### CA-36 對局成員離開只認輸一次

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止主動離房重送破壞已保存的認輸結果
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：小明以 {operationId: O20} 離開，首讀後重送。
- **觀測通道**：兩回應；首次回應後、重送前及重送後各讀 savedGame、members。
- **預期輸出**：兩次 200、原收據相同、room=null；第一次首讀 result=resignation，winner=小華，且活躍席位只剩小華。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；重送前後裁定與小華 lastSeenAt 相同。
- **預期 Red**：第一次首讀仍在下棋，或重送覆寫勝方。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### CA-37 5 秒正好暫停並拒絕在線玩家

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/moves
- **意圖**：防止把 5 秒離線門檻作成大於 5 秒
- **前置條件**：Fixture「已確認一手」；A 未再同步，後手 B 於 T0+4 秒同步。
- **輸入**：各獨立樣本在 T0+4.999999 秒、T0+5 秒及 T0+5.000001 秒，由 B 先同步，再送 {operationId: O21, gameId: G, turnNumber: 2, columnNumber: 2}。
- **觀測通道**：B 的同步／落子回應與落子後 savedGame
- **預期輸出**：界線前 playing、A online，落子 200。到達及越過時 paused、A away，落子 409 GAME_PAUSED。
- **必須不變**：拒絕列維持第1手、原先手、in_progress、無勝方。
- **預期 Red**：在 5 秒正好仍接受第2手。
- **需求依據**：FR-005、FR-009、US2-2

#### CA-38 重啟同資料庫保有原席和棋步

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟後遺失棋局及原座位
- **前置條件**：Fixture「已確認一手」；A 自 T0 未同步，B 在 T0+28 秒同步。
- **輸入**：停止 HTTP 服務，以同 MySQL 重啟，T0+29 秒 A 用原憑證同步。
- **觀測通道**：重啟前參照與新服務第一個 A 同步回應
- **預期輸出**：200，room、youMemberId、game.id、棋盤與先手與原值相同，第1手欄1列1、moveCount=1、目前後手、下一手2、playing、in_progress、無勝方。
- **必須不變**：原房碼與兩席的顏色、名稱不變。
- **預期 Red**：回到新房、空盤或錯誤席位。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### CA-39 一人到期後等另一人返回

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止一人到期時把仍可回來的離線對手提前裁成輸贏
- **前置條件**：Fixture「已確認一手」；A 最後 T0，B 最後 T0+2 秒，無其他同步。
- **輸入**：A 在 T0+30 秒同步；B 在 T0+31 秒以原憑證同步。
- **觀測通道**：兩個同步回應及各回應後 savedGame、members
- **預期輸出**：A 得 200，paused、A expired、B away、canAct=false，無勝方。B 同步後得 200、finished、timeout、B 獲勝。
- **必須不變**：初次同步後兩席 lastSeenAt 仍為 T0、T0+2 秒；棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：A 首次讀到 B 勝或 A 的期限被刷新。
- **需求依據**：FR-010、FR-015、US2-4

#### CA-40 雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止雙方同於門檻到期仍分出勝方
- **前置條件**：Fixture「已確認一手」；雙方最後 T0。
- **輸入**：A 在 T0+30 秒及 T0+31 秒各以原身分同步。
- **觀測通道**：兩個回應及各回應後 savedGame、members
- **預期輸出**：兩次 200，狀態 finished、result=void、winnerMemberId=null、canAct=false，首次保存已為 void。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；兩席 lastSeenAt 不變。
- **預期 Red**：第一個回應顯示發出請求的一方獲勝。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### CA-41 合法落子不確認在線

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST /api/online/rooms/{roomId}/moves、members
- **意圖**：防止落子延長行棋者的重連期限
- **前置條件**：Fixture「空盤對局」；兩席最後時間 T0。
- **輸入**：T0+4 秒先手送 {operationId: O22, gameId: G, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：HTTP 回應及 於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：200、確認第1手，A 與 B 的 lastSeenAt 仍為 T0。
- **必須不變**：原房席與先手不變。
- **預期 Red**：200 且 A 的 lastSeenAt 變成 T0+4 秒。
- **需求依據**：FR-010、US2-4

#### CA-42 move 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。互換先手設定，Fixture 的第1手改由 B，A 是原當前玩家。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：403 RECONNECT_EXPIRED，應先保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-43 move 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：409 GAME_FINISHED，應已保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-44 move 在 30 秒時由可續局的離線席發出

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：409 GAME_PAUSED，仍待 B 回來，無人獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：錯誤實作會把 B 的落子當成返回並增加第2手。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-45 sync 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：200，finished、result=timeout，B 獲勝、A canAct=false。首讀的結果與回應一致。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-46 sync 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：200，finished、result=timeout，B 獲勝。首讀的結果與回應一致。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-47 leave 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：403 RECONNECT_EXPIRED，應先保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-48 leave 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：200，離開回應 room=null，保存 timeout、B 獲勝，沒有改判認輸。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-49 leave 在 30 秒時由可續局的離線席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：200，離開回應 room=null，保存 resignation、A 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤實作會將仍有資格的 B 拒絕或先判 B 逾時勝。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### CA-50 雙方到期的move不能產生新效果

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25, gameId: G, turnNumber: 1, columnNumber: 1}，之後不發同步。
- **觀測通道**：首個 HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`、於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、winner=null。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：首讀仍 in_progress 或誤判 resignation。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-51 雙方到期的leave不能產生新效果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25}，之後不發同步。
- **觀測通道**：首個 HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`、於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、winner=null。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：首讀仍 in_progress 或誤判 resignation。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-52 斷線、原位返回和到期的雙頁流程

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／棋盤及等待重連
- **意圖**：防止頁面在暫離後遺失原席或顯示錯誤裁定
- **前置條件**：Fixture「瀏覽器空盤」，環境「隔離與時間」與「雙頁」。
- **輸入**：
  1. A 在欄1落第1手，保持兩頁原憑證。
  2. 隔離 A 的同步，B 的最後同步為 T0+4 秒，推時鐘到 T0+5 秒，B 保持同步並點欄2。
  3. 保持 B 前景並在 T0+28 秒同步，T0+29 秒讓原 A 頁恢復連線並重整。
  4. 獨立一局重走第1、2步，讓 A 持續隔離到 T0+30 秒，B 在 T0+29 秒同步後再於門檻同步。
- **觀測通道**：兩頁原房碼、座位、手數、回合及欄按鈕，觀察 B 的等待及勝方提示。
- **預期輸出**：
  1. 兩頁第1手落欄1列1，B 是當前玩家。
  2. B 顯示「等待重連」且無法點出第2手。
  3. A 回到原房與原位，兩頁保留第1手與 B 的原回合，B 可落子。
  4. B 顯示自己因對手重連逾時而獲勝，全部欄鎖定。
- **必須不變**：同一局的原席位、房碼與第1手落點在暫停及返回後保持相同。
- **預期 Red**：原頁重整後回到線上入口，無法取回原座位。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### CA-53 原對手畫面顯示認輸勝利

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止主動離開後對手畫面仍能落子
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華的結果、棋盤與欄按鈕
- **預期輸出**：顯示「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**：空盤不變。
- **預期 Red**：小華畫面仍顯示可落子。
- **需求依據**：FR-008、US2-1

#### CA-54 訊息按確認順序、跨服務保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息快照看似正確但重啟後順序或內容遺失
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：A 送 {operationId: O30, messageText: 你好}，B 收到成功後再送 {operationId: O31, messageText: 好棋}；立即以兩原憑證各讀 GET，續以同資料庫重啟再讀。
- **觀測通道**：兩 POST 收據、各 GET 回應、savedGame、members
- **預期輸出**：兩 POST 200，兩 GET 均 200，排序為 sequenceNumber 1 小明 你好、2 小華 好棋，senderMemberId 為相應原會員；重啟仍相同。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 與兩席 lastSeenAt 不變。
- **預期 Red**：重啟後清單為空或第2則排在第1則前。
- **需求依據**：FR-010、FR-012、FR-015、SC-004、US3-1

#### CA-55 同一聊天操作重送只存一則

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息成功重送取得第二個序號
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：A 以同一 {operationId: O30, messageText: 好棋} 並行送兩次。
- **觀測通道**：兩回應與其後原身分唯讀 GET
- **預期輸出**：兩次 200，收據訊息序號同為1，GET 恰有 1 則小明的好棋。
- **必須不變**：第1手及原回合由成功快照保持。
- **預期 Red**：GET 出現兩則同文訊息。
- **需求依據**：FR-012、FR-016

#### CA-56 同房不同訊息並行仍有唯一順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止不同合法訊息並行分得同一序號
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：A 送 {operationId: O30, messageText: 先看這欄}，B 並行送 {operationId: O31, messageText: 收到}。
- **觀測通道**：兩收據與完成後雙方 GET
- **預期輸出**：兩次 200，各得不同序號；兩 GET 均按 1、2 升序，序號與原發送收據及發訊者配對。
- **必須不變**：第1手及原回合由成功快照保持。
- **預期 Red**：一則訊息遭覆蓋或兩收據序號相同。
- **需求依據**：FR-012、FR-016

#### CA-57 房外讀取被拒

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼持有人獲得聊天權限
- **前置條件**：Fixture「房內已有兩則」；C 只知道房碼和房 id。
- **輸入**：GET 以 C 的獨立憑證與指定 roomId，無主體。
- **觀測通道**：C 的 HTTP 回應，其後 A 的唯讀 GET
- **預期輸出**：C 回 403 ROOM_FORBIDDEN，整份回應不含房間快照、訊息、發訊者及會員資料。
- **必須不變**：A 的清單仍為第1則小明你好、第2則小華好棋。
- **預期 Red**：C 取得任一則訊息或 A 的清單新增打擾。
- **需求依據**：FR-013、SC-005、US3-2

#### CA-58 房外傳送被拒

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼持有人獲得聊天權限
- **前置條件**：Fixture「房內已有兩則」；C 只知道房碼和房 id。
- **輸入**：POST 以 C 的獨立憑證與指定 roomId，{operationId: O32, messageText: 打擾}。
- **觀測通道**：C 的 HTTP 回應，其後 A 的唯讀 GET
- **預期輸出**：C 回 403 ROOM_FORBIDDEN，整份回應不含房間快照、訊息、發訊者及會員資料。
- **必須不變**：A 的清單仍為第1則小明你好、第2則小華好棋。
- **預期 Red**：C 取得任一則訊息或 A 的清單新增打擾。
- **需求依據**：FR-013、SC-005、US3-2

#### CA-59 純空白的內容

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天內容的純空白條件判斷錯誤
- **前置條件**：Fixture「房內已有兩則」；每個長度使用獨立房況。
- **輸入**：A 送 {operationId: O32, messageText: 兩個 ASCII 空格}。
- **觀測通道**：回應及 A 的唯讀 GET
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：原第1、2則的序號、暱稱與文字不變。總數恰為 2。
- **預期 Red**：回 200 且保存第3則。
- **需求依據**：FR-013、US3-2

#### CA-60 長度合規的內容

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天內容的長度合規條件判斷錯誤
- **前置條件**：Fixture「房內已有兩則」；每個長度使用獨立房況。
- **輸入**：A 送 {operationId: O32, messageText: 單碼位 😀 重複 99 或 100 次}。
- **觀測通道**：回應及 A 的唯讀 GET
- **預期輸出**：200，原文逐碼位相同並分配序號3。
- **必須不變**：原第1、2則的序號、暱稱與文字不變。
- **預期 Red**：100 個碼位因被算為 200 個 UTF-16 單位而遭拒。
- **需求依據**：FR-013、US3-2

#### CA-61 超出上限的內容

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天內容的超出上限條件判斷錯誤
- **前置條件**：Fixture「房內已有兩則」；每個長度使用獨立房況。
- **輸入**：A 送 {operationId: O32, messageText: 單碼位 😀 重複 101 次}。
- **觀測通道**：回應及 A 的唯讀 GET
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：原第1、2則的序號、暱稱與文字不變。總數恰為 2。
- **預期 Red**：回 200 且保存第3則。
- **需求依據**：FR-013、US3-2

#### CA-62 期限交會時到期席送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+29 秒，目標 T0+30 秒。
- **輸入**：A 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 HTTP 回應，立即唯讀 savedGame、members，其後由仍有會籍的席位 GET messages。
- **預期輸出**：403 RECONNECT_EXPIRED，訊息總數仍2。 已保存 result=timeout、winner 為 B。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：命令返回時 保存結果仍 in_progress，待背景同步才修正。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### CA-63 期限交會時在線席送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+29 秒，目標 T0+30 秒。
- **輸入**：B 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 HTTP 回應，立即唯讀 savedGame、members，其後由仍有會籍的席位 GET messages。
- **預期輸出**：200，訊息總數3，新增末筆原文仍在嗎。 已保存 result=timeout、winner 為 B。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：命令返回時 保存結果仍 in_progress，待背景同步才修正。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### CA-64 期限交會時可續局離線席送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+2 秒，目標 T0+30 秒。
- **輸入**：B 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 HTTP 回應，立即唯讀 savedGame、members，其後由仍有會籍的席位 GET messages。
- **預期輸出**：200，訊息總數3，新增末筆原文仍在嗎。 已保存 result=in_progress、無勝方。 回應 room.status=paused。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：命令返回時 B 已被視為返回或提前獲勝。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### CA-65 期限交會時雙方均到期送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+0 秒，目標 T0+30 秒。
- **輸入**：A 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 HTTP 回應，立即唯讀 savedGame、members，其後由仍有會籍的席位 GET messages。
- **預期輸出**：403 RECONNECT_EXPIRED，訊息總數仍2。 已保存 result=void、無勝方。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：命令返回時 保存結果仍 in_progress，待背景同步才修正。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### CA-66 同一終局與訊息跨重啟讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／POST /api/online/rooms/{roomId}/sync、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止恢復同房只讀回棋步或訊息其中一項
- **前置條件**：Fixture「房內已有兩則」；在 T0 補完欄序 2、1、2、1、2、1 至七手，由先手 A 獲勝。
- **輸入**：同 MySQL 重啟，T0+1 秒原 A 同步後讀 GET。
- **觀測通道**：重啟前的最後落子回應、重啟後同步與 GET
- **預期輸出**：仍是原 room、member、game，七手、欄1有4顆 A 棋，result=connect_four、勝方 A、無下一手；兩則原文、作者與順序相同。
- **必須不變**：原房碼、席色、盤及結果不變。
- **預期 Red**：有盤但找不到舊訊息，或訊息齊全但終局變 in_progress。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### CA-67 三頁交換訊息、驗證房外限制及重整

- **類型**：Acceptance Journey
- **介面／seam**：F2、F4、B4／聊天與原頁返回
- **意圖**：防止房內訊息不能按原順序跨頁及重整取回
- **前置條件**：Fixture「瀏覽器空盤」；環境「雙頁」增獨立小美頁；A 先下欄1。
- **輸入**：
  1. 小明的聊天輸入區送「你好」，等小華讀到。
  2. 小華送「好棋」。
  3. 小美獨立頁在僅知房碼及房 id 下讀取該房訊息。
  4. 小明原分頁重整，回到聊天室。
- **觀測通道**：A、B 的聊天清單、棋盤與輪替，小美頁的確切 GET 回應。
- **預期輸出**：
  1. 兩房內頁列出小明的「你好」。
  2. 兩頁清單依序是小明「你好」、小華「好棋」。
  3. 小美收到 403 ROOM_FORBIDDEN 且訊息數為 0。
  4. 小明回原房，清單的兩則作者、內容及排序保持。
- **必須不變**：第1手在欄1列1，輪到小華，聊天室操作期間保持。
- **預期 Red**：小明重整後順序顛倒，或小美收到一則房內訊息。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### CA-68 聊天標記以文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止聊天標記被當成畫面指令
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：A 在聊天區傳送 `<b>將軍</b>`。
- **觀測通道**：B 聊天清單的文字與元素
- **預期輸出**：字面顯示 `<b>將軍</b>`，該訊息只有字元文本，沒有由內容建立的粗體元素。
- **必須不變**：原盤與回合不變。
- **預期 Red**：B 只看到被格式化的將軍。
- **需求依據**：FR-014、US3-3

#### CA-69 聊天驗證顯示「請輸入訊息」

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止拒絕訊息時沒有對應提示
- **前置條件**：Fixture「瀏覽器有兩則」。
- **輸入**：A 輸入兩個空格並送出。
- **觀測通道**：原清單、輸入內容與錯誤區
- **預期輸出**：顯示「請輸入訊息」。
- **必須不變**：草稿仍是原輸入，清單保持原兩則及順序。
- **預期 Red**：未顯示錯誤或清掉原草稿。
- **需求依據**：FR-013、US3-2

#### CA-70 聊天驗證顯示「訊息最多 100 字」

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止拒絕訊息時沒有對應提示
- **前置條件**：Fixture「瀏覽器有兩則」。
- **輸入**：A 輸入101 個「好」並送出。
- **觀測通道**：原清單、輸入內容與錯誤區
- **預期輸出**：顯示「訊息最多 100 字」。
- **必須不變**：草稿仍是原輸入，清單保持原兩則及順序。
- **預期 Red**：未顯示錯誤或清掉原草稿。
- **需求依據**：FR-013、US3-2

#### CA-71 兩席同步同一最新棋盤 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.sync
- **意圖**：防止同步回傳已確認手數之前的快照
- **前置條件**：Fixture「已確認一手」
- **輸入**：T0 下 A、B 分別以原憑證同步無主體。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：兩個 公開回傳／Rejected
- **預期輸出**：均 同 room、同 game、同盤同手，moveCount=1、turnNumber=2、currentMemberId=後手；youMemberId 各對應本人。
- **必須不變**：會員、先手及 in_progress 結果不變。
- **預期 Red**：其中一頁收到空盤。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-004、FR-015、US1-4

#### CA-72 兩席同步同一最新棋盤 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止同步回傳已確認手數之前的快照
- **前置條件**：Fixture「已確認一手」
- **輸入**：T0 下 A、B 分別以原憑證同步無主體。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：均 同 room、同 game、同盤同手，moveCount=1、turnNumber=2、currentMemberId=後手；youMemberId 各對應本人。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：會員、先手及 in_progress 結果不變。
- **預期 Red**：其中一頁收到空盤。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-004、FR-015、US1-4

#### CA-73 兩席同步同一最新棋盤 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止同步回傳已確認手數之前的快照
- **前置條件**：Fixture「已確認一手」
- **輸入**：T0 下 A、B 分別以原憑證同步無主體。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：會員、先手及 in_progress 結果不變。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-004、FR-015、US1-4

#### CA-74 兩席同步同一最新棋盤 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止同步回傳已確認手數之前的快照
- **前置條件**：Fixture「已確認一手」
- **輸入**：T0 下 A、B 分別以原憑證同步無主體。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-004、FR-015、US1-4

#### CA-75 兩席同步同一最新棋盤 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同步回傳已確認手數之前的快照
- **前置條件**：Fixture「已確認一手」
- **輸入**：T0 下 A、B 分別以原憑證同步無主體。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：均 200，同 room、同 game、同盤同手，moveCount=1、turnNumber=2、currentMemberId=後手；youMemberId 各對應本人。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：會員、先手及 in_progress 結果不變。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-004、FR-015、US1-4

#### CA-76 定時評估自行保存逾時裁定 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止定時掃描漏存已到期結果
- **前置條件**：Fixture「已確認一手」；後手 B 在 T0+29 秒同步，A 自 T0 未同步。關掉 HTTP context，獨立 Store 連同庫。
- **輸入**：在 T0+30 秒呼叫 assessRooms(Clock) 一次。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：既有棋步、席位與盤面不變，持久時間不在此候選斷言內。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### CA-77 對局成員離開只認輸一次 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.leave
- **意圖**：防止主動離房重送破壞已保存的認輸結果
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：小明以 {operationId: O20} 離開，首讀後重送。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：兩回應；首次回應後、重送前及重送後各讀 savedGame、members。
- **預期輸出**：兩次 原收據相同、room=null；第一次首讀 result=resignation，winner=小華，且活躍席位只剩小華。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；重送前後裁定與小華 lastSeenAt 相同。
- **預期 Red**：第一次首讀仍在下棋，或重送覆寫勝方。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### CA-78 對局成員離開只認輸一次 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止主動離房重送破壞已保存的認輸結果
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：小明以 {operationId: O20} 離開，首讀後重送。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：兩次 原收據相同、room=null；第一次首讀 result=resignation，winner=小華，且活躍席位只剩小華。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；重送前後裁定與小華 lastSeenAt 相同。
- **預期 Red**：第一次首讀仍在下棋，或重送覆寫勝方。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### CA-79 對局成員離開只認輸一次 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止主動離房重送破壞已保存的認輸結果
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：小明以 {operationId: O20} 離開，首讀後重送。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：既有棋步、席位與盤面不變，持久時間不在此候選斷言內。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### CA-80 對局成員離開只認輸一次 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止主動離房重送破壞已保存的認輸結果
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：小明以 {operationId: O20} 離開，首讀後重送。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### CA-81 對局成員離開只認輸一次 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止主動離房重送破壞已保存的認輸結果
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：小明以 {operationId: O20} 離開，首讀後重送。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：兩次 200、原收據相同、room=null；第一次首讀 result=resignation，winner=小華，且活躍席位只剩小華。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；重送前後裁定與小華 lastSeenAt 相同。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### CA-82 5 秒正好暫停並拒絕在線玩家 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.sync
- **意圖**：防止把 5 秒離線門檻作成大於 5 秒
- **前置條件**：Fixture「已確認一手」；A 未再同步，後手 B 於 T0+4 秒同步。
- **輸入**：各獨立樣本在 T0+4.999999 秒、T0+5 秒及 T0+5.000001 秒，由 B 先同步，再送 {operationId: O21, gameId: G, turnNumber: 2, columnNumber: 2}。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：B 的同步／落子回應與落子後 savedGame
- **預期輸出**：界線前 playing、A online，落子 。到達及越過時 paused、A away，落子 GAME_PAUSED。
- **必須不變**：拒絕列維持第1手、原先手、in_progress、無勝方。
- **預期 Red**：在 5 秒正好仍接受第2手。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-005、FR-009、US2-2

#### CA-83 5 秒正好暫停並拒絕在線玩家 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止把 5 秒離線門檻作成大於 5 秒
- **前置條件**：Fixture「已確認一手」；A 未再同步，後手 B 於 T0+4 秒同步。
- **輸入**：各獨立樣本在 T0+4.999999 秒、T0+5 秒及 T0+5.000001 秒，由 B 先同步，再送 {operationId: O21, gameId: G, turnNumber: 2, columnNumber: 2}。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：界線前 playing、A online，落子 。到達及越過時 paused、A away，落子 GAME_PAUSED。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：拒絕列維持第1手、原先手、in_progress、無勝方。
- **預期 Red**：在 5 秒正好仍接受第2手。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-005、FR-009、US2-2

#### CA-84 5 秒正好暫停並拒絕在線玩家 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止把 5 秒離線門檻作成大於 5 秒
- **前置條件**：Fixture「已確認一手」；A 未再同步，後手 B 於 T0+4 秒同步。
- **輸入**：各獨立樣本在 T0+4.999999 秒、T0+5 秒及 T0+5.000001 秒，由 B 先同步，再送 {operationId: O21, gameId: G, turnNumber: 2, columnNumber: 2}。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：拒絕列維持第1手、原先手、in_progress、無勝方。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-005、FR-009、US2-2

#### CA-85 5 秒正好暫停並拒絕在線玩家 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止把 5 秒離線門檻作成大於 5 秒
- **前置條件**：Fixture「已確認一手」；A 未再同步，後手 B 於 T0+4 秒同步。
- **輸入**：各獨立樣本在 T0+4.999999 秒、T0+5 秒及 T0+5.000001 秒，由 B 先同步，再送 {operationId: O21, gameId: G, turnNumber: 2, columnNumber: 2}。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-005、FR-009、US2-2

#### CA-86 5 秒正好暫停並拒絕在線玩家 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止把 5 秒離線門檻作成大於 5 秒
- **前置條件**：Fixture「已確認一手」；A 未再同步，後手 B 於 T0+4 秒同步。
- **輸入**：各獨立樣本在 T0+4.999999 秒、T0+5 秒及 T0+5.000001 秒，由 B 先同步，再送 {operationId: O21, gameId: G, turnNumber: 2, columnNumber: 2}。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：界線前 playing、A online，落子 200。到達及越過時 paused、A away，落子 409 GAME_PAUSED。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：拒絕列維持第1手、原先手、in_progress、無勝方。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-005、FR-009、US2-2

#### CA-87 重啟同資料庫保有原席和棋步 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.sync
- **意圖**：防止重啟後遺失棋局及原座位
- **前置條件**：Fixture「已確認一手」；A 自 T0 未同步，B 在 T0+28 秒同步。
- **輸入**：停止 HTTP 服務，以同 MySQL 重啟，T0+29 秒 A 用原憑證同步。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：重啟前參照與新服務第一個 A 同步回應
- **預期輸出**：room、youMemberId、game.id、棋盤與先手與原值相同，第1手欄1列1、moveCount=1、目前後手、下一手2、playing、in_progress、無勝方。
- **必須不變**：原房碼與兩席的顏色、名稱不變。
- **預期 Red**：回到新房、空盤或錯誤席位。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### CA-88 重啟同資料庫保有原席和棋步 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止重啟後遺失棋局及原座位
- **前置條件**：Fixture「已確認一手」；A 自 T0 未同步，B 在 T0+28 秒同步。
- **輸入**：停止 HTTP 服務，以同 MySQL 重啟，T0+29 秒 A 用原憑證同步。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：room、youMemberId、game.id、棋盤與先手與原值相同，第1手欄1列1、moveCount=1、目前後手、下一手2、playing、in_progress、無勝方。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：原房碼與兩席的顏色、名稱不變。
- **預期 Red**：回到新房、空盤或錯誤席位。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### CA-89 重啟同資料庫保有原席和棋步 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止重啟後遺失棋局及原座位
- **前置條件**：Fixture「已確認一手」；A 自 T0 未同步，B 在 T0+28 秒同步。
- **輸入**：停止 HTTP 服務，以同 MySQL 重啟，T0+29 秒 A 用原憑證同步。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：原房碼與兩席的顏色、名稱不變。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### CA-90 重啟同資料庫保有原席和棋步 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止重啟後遺失棋局及原座位
- **前置條件**：Fixture「已確認一手」；A 自 T0 未同步，B 在 T0+28 秒同步。
- **輸入**：停止 HTTP 服務，以同 MySQL 重啟，T0+29 秒 A 用原憑證同步。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### CA-91 重啟同資料庫保有原席和棋步 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟後遺失棋局及原座位
- **前置條件**：Fixture「已確認一手」；A 自 T0 未同步，B 在 T0+28 秒同步。
- **輸入**：停止 HTTP 服務，以同 MySQL 重啟，T0+29 秒 A 用原憑證同步。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：200，room、youMemberId、game.id、棋盤與先手與原值相同，第1手欄1列1、moveCount=1、目前後手、下一手2、playing、in_progress、無勝方。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：原房碼與兩席的顏色、名稱不變。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### CA-92 一人到期後等另一人返回 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.sync
- **意圖**：防止一人到期時把仍可回來的離線對手提前裁成輸贏
- **前置條件**：Fixture「已確認一手」；A 最後 T0，B 最後 T0+2 秒，無其他同步。
- **輸入**：A 在 T0+30 秒同步；B 在 T0+31 秒以原憑證同步。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：兩個同步回應及各回應後 savedGame、members
- **預期輸出**：A 得 paused、A expired、B away、canAct=false，無勝方。B 同步後得 finished、timeout、B 獲勝。
- **必須不變**：初次同步後兩席 lastSeenAt 仍為 T0、T0+2 秒；棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：A 首次讀到 B 勝或 A 的期限被刷新。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-015、US2-4

#### CA-93 一人到期後等另一人返回 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止一人到期時把仍可回來的離線對手提前裁成輸贏
- **前置條件**：Fixture「已確認一手」；A 最後 T0，B 最後 T0+2 秒，無其他同步。
- **輸入**：A 在 T0+30 秒同步；B 在 T0+31 秒以原憑證同步。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：A 得 paused、A expired、B away、canAct=false，無勝方。B 同步後得 finished、timeout、B 獲勝。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：初次同步後兩席 lastSeenAt 仍為 T0、T0+2 秒；棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：A 首次讀到 B 勝或 A 的期限被刷新。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-015、US2-4

#### CA-94 一人到期後等另一人返回 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止一人到期時把仍可回來的離線對手提前裁成輸贏
- **前置條件**：Fixture「已確認一手」；A 最後 T0，B 最後 T0+2 秒，無其他同步。
- **輸入**：A 在 T0+30 秒同步；B 在 T0+31 秒以原憑證同步。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：既有棋步、席位與盤面不變，持久時間不在此候選斷言內。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-015、US2-4

#### CA-95 一人到期後等另一人返回 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止一人到期時把仍可回來的離線對手提前裁成輸贏
- **前置條件**：Fixture「已確認一手」；A 最後 T0，B 最後 T0+2 秒，無其他同步。
- **輸入**：A 在 T0+30 秒同步；B 在 T0+31 秒以原憑證同步。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-015、US2-4

#### CA-96 一人到期後等另一人返回 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止一人到期時把仍可回來的離線對手提前裁成輸贏
- **前置條件**：Fixture「已確認一手」；A 最後 T0，B 最後 T0+2 秒，無其他同步。
- **輸入**：A 在 T0+30 秒同步；B 在 T0+31 秒以原憑證同步。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：A 得 200，paused、A expired、B away、canAct=false，無勝方。B 同步後得 200、finished、timeout、B 獲勝。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：初次同步後兩席 lastSeenAt 仍為 T0、T0+2 秒；棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-015、US2-4

#### CA-97 雙方到期作廢 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.sync
- **意圖**：防止雙方同於門檻到期仍分出勝方
- **前置條件**：Fixture「已確認一手」；雙方最後 T0。
- **輸入**：A 在 T0+30 秒及 T0+31 秒各以原身分同步。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：兩個回應及各回應後 savedGame、members
- **預期輸出**：兩次 狀態 finished、result=void、winnerMemberId=null、canAct=false，首次保存已為 void。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；兩席 lastSeenAt 不變。
- **預期 Red**：第一個回應顯示發出請求的一方獲勝。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### CA-98 雙方到期作廢 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止雙方同於門檻到期仍分出勝方
- **前置條件**：Fixture「已確認一手」；雙方最後 T0。
- **輸入**：A 在 T0+30 秒及 T0+31 秒各以原身分同步。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：兩次 狀態 finished、result=void、winnerMemberId=null、canAct=false，首次保存已為 void。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；兩席 lastSeenAt 不變。
- **預期 Red**：第一個回應顯示發出請求的一方獲勝。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### CA-99 雙方到期作廢 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止雙方同於門檻到期仍分出勝方
- **前置條件**：Fixture「已確認一手」；雙方最後 T0。
- **輸入**：A 在 T0+30 秒及 T0+31 秒各以原身分同步。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：既有棋步、席位與盤面不變，持久時間不在此候選斷言內。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### CA-100 雙方到期作廢 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止雙方同於門檻到期仍分出勝方
- **前置條件**：Fixture「已確認一手」；雙方最後 T0。
- **輸入**：A 在 T0+30 秒及 T0+31 秒各以原身分同步。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### CA-101 雙方到期作廢 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止雙方同於門檻到期仍分出勝方
- **前置條件**：Fixture「已確認一手」；雙方最後 T0。
- **輸入**：A 在 T0+30 秒及 T0+31 秒各以原身分同步。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：兩次 200，狀態 finished、result=void、winnerMemberId=null、canAct=false，首次保存已為 void。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；兩席 lastSeenAt 不變。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### CA-102 合法落子不確認在線 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.play
- **意圖**：防止落子延長行棋者的重連期限
- **前置條件**：Fixture「空盤對局」；兩席最後時間 T0。
- **輸入**：T0+4 秒先手送 {operationId: O22, gameId: G, turnNumber: 1, columnNumber: 1}。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：公開回傳／Rejected及 於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：確認第1手，A 與 B 的 lastSeenAt 仍為 T0。
- **必須不變**：原房席與先手不變。
- **預期 Red**：200 且 A 的 lastSeenAt 變成 T0+4 秒。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、US2-4

#### CA-103 合法落子不確認在線 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止落子延長行棋者的重連期限
- **前置條件**：Fixture「空盤對局」；兩席最後時間 T0。
- **輸入**：T0+4 秒先手送 {operationId: O22, gameId: G, turnNumber: 1, columnNumber: 1}。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：確認第1手，A 與 B 的 lastSeenAt 仍為 T0。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：原房席與先手不變。
- **預期 Red**：200 且 A 的 lastSeenAt 變成 T0+4 秒。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、US2-4

#### CA-104 合法落子不確認在線 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止落子延長行棋者的重連期限
- **前置條件**：Fixture「空盤對局」；兩席最後時間 T0。
- **輸入**：T0+4 秒先手送 {operationId: O22, gameId: G, turnNumber: 1, columnNumber: 1}。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：原房席與先手不變。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、US2-4

#### CA-105 合法落子不確認在線 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止落子延長行棋者的重連期限
- **前置條件**：Fixture「空盤對局」；兩席最後時間 T0。
- **輸入**：T0+4 秒先手送 {operationId: O22, gameId: G, turnNumber: 1, columnNumber: 1}。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、US2-4

#### CA-106 合法落子不確認在線 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止落子延長行棋者的重連期限
- **前置條件**：Fixture「空盤對局」；兩席最後時間 T0。
- **輸入**：T0+4 秒先手送 {operationId: O22, gameId: G, turnNumber: 1, columnNumber: 1}。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：200、確認第1手，A 與 B 的 lastSeenAt 仍為 T0。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：原房席與先手不變。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、US2-4

#### CA-107 move 在 30 秒時由到期席發出 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.play
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。互換先手設定，Fixture 的第1手改由 B，A 是原當前玩家。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：首個 公開回傳／Rejected；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：RECONNECT_EXPIRED，應先保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-108 move 在 30 秒時由到期席發出 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。互換先手設定，Fixture 的第1手改由 B，A 是原當前玩家。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：RECONNECT_EXPIRED，應先保存 timeout、B 獲勝。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-109 move 在 30 秒時由到期席發出 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。互換先手設定，Fixture 的第1手改由 B，A 是原當前玩家。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：既有棋步、席位與盤面不變，持久時間不在此候選斷言內。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-110 move 在 30 秒時由到期席發出 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。互換先手設定，Fixture 的第1手改由 B，A 是原當前玩家。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-111 move 在 30 秒時由到期席發出 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。互換先手設定，Fixture 的第1手改由 B，A 是原當前玩家。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：403 RECONNECT_EXPIRED，應先保存 timeout、B 獲勝。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-112 move 在 30 秒時由在線席發出 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.play
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：首個 公開回傳／Rejected；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：GAME_FINISHED，應已保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-113 move 在 30 秒時由在線席發出 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：GAME_FINISHED，應已保存 timeout、B 獲勝。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-114 move 在 30 秒時由在線席發出 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：既有棋步、席位與盤面不變，持久時間不在此候選斷言內。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-115 move 在 30 秒時由在線席發出 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-116 move 在 30 秒時由在線席發出 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：409 GAME_FINISHED，應已保存 timeout、B 獲勝。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-117 move 在 30 秒時由可續局的離線席發出 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.play
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：首個 公開回傳／Rejected；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：GAME_PAUSED，仍待 B 回來，無人獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：錯誤實作會把 B 的落子當成返回並增加第2手。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-118 move 在 30 秒時由可續局的離線席發出 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：GAME_PAUSED，仍待 B 回來，無人獲勝。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：錯誤實作會把 B 的落子當成返回並增加第2手。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-119 move 在 30 秒時由可續局的離線席發出 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：既有棋步、席位與盤面不變，持久時間不在此候選斷言內。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-120 move 在 30 秒時由可續局的離線席發出 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-121 move 在 30 秒時由可續局的離線席發出 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：409 GAME_PAUSED，仍待 B 回來，無人獲勝。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### CA-122 sync 在 30 秒時由到期席發出 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.sync
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：首個 公開回傳／Rejected；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：finished、result=timeout，B 獲勝、A canAct=false。首讀的結果與回應一致。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-123 sync 在 30 秒時由到期席發出 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：finished、result=timeout，B 獲勝、A canAct=false。首讀的結果與回應一致。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-124 sync 在 30 秒時由到期席發出 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：既有棋步、席位與盤面不變，持久時間不在此候選斷言內。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-125 sync 在 30 秒時由到期席發出 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-126 sync 在 30 秒時由到期席發出 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：200，finished、result=timeout，B 獲勝、A canAct=false。首讀的結果與回應一致。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-127 sync 在 30 秒時由在線席發出 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.sync
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：首個 公開回傳／Rejected；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：finished、result=timeout，B 獲勝。首讀的結果與回應一致。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-128 sync 在 30 秒時由在線席發出 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：finished、result=timeout，B 獲勝。首讀的結果與回應一致。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-129 sync 在 30 秒時由在線席發出 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-130 sync 在 30 秒時由在線席發出 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-131 sync 在 30 秒時由在線席發出 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：200，finished、result=timeout，B 獲勝。首讀的結果與回應一致。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-132 leave 在 30 秒時由到期席發出 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：首個 公開回傳／Rejected；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：RECONNECT_EXPIRED，應先保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-133 leave 在 30 秒時由到期席發出 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：RECONNECT_EXPIRED，應先保存 timeout、B 獲勝。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-134 leave 在 30 秒時由到期席發出 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：既有棋步、席位與盤面不變，持久時間不在此候選斷言內。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-135 leave 在 30 秒時由到期席發出 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-136 leave 在 30 秒時由到期席發出 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：403 RECONNECT_EXPIRED，應先保存 timeout、B 獲勝。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-137 leave 在 30 秒時由在線席發出 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：首個 公開回傳／Rejected；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：離開回應 room=null，保存 timeout、B 獲勝，沒有改判認輸。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-138 leave 在 30 秒時由在線席發出 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：離開回應 room=null，保存 timeout、B 獲勝，沒有改判認輸。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-139 leave 在 30 秒時由在線席發出 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-140 leave 在 30 秒時由在線席發出 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-141 leave 在 30 秒時由在線席發出 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：200，離開回應 room=null，保存 timeout、B 獲勝，沒有改判認輸。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-142 leave 在 30 秒時由可續局的離線席發出 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：首個 公開回傳／Rejected；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：離開回應 room=null，保存 resignation、A 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤實作會將仍有資格的 B 拒絕或先判 B 逾時勝。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### CA-143 leave 在 30 秒時由可續局的離線席發出 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：離開回應 room=null，保存 resignation、A 獲勝。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤實作會將仍有資格的 B 拒絕或先判 B 逾時勝。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### CA-144 leave 在 30 秒時由可續局的離線席發出 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### CA-145 leave 在 30 秒時由可續局的離線席發出 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### CA-146 leave 在 30 秒時由可續局的離線席發出 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：200，離開回應 room=null，保存 resignation、A 獲勝。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### CA-147 雙方到期的move不能產生新效果 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.play
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25, gameId: G, turnNumber: 1, columnNumber: 1}，之後不發同步。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：首個 公開回傳／Rejected與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`、於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：RECONNECT_EXPIRED；首讀 result=void、winner=null。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：首讀仍 in_progress 或誤判 resignation。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-148 雙方到期的move不能產生新效果 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25, gameId: G, turnNumber: 1, columnNumber: 1}，之後不發同步。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：RECONNECT_EXPIRED；首讀 result=void、winner=null。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：首讀仍 in_progress 或誤判 resignation。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-149 雙方到期的move不能產生新效果 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25, gameId: G, turnNumber: 1, columnNumber: 1}，之後不發同步。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：既有棋步、席位與盤面不變，持久時間不在此候選斷言內。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-150 雙方到期的move不能產生新效果 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25, gameId: G, turnNumber: 1, columnNumber: 1}，之後不發同步。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-151 雙方到期的move不能產生新效果 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25, gameId: G, turnNumber: 1, columnNumber: 1}，之後不發同步。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、winner=null。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-152 雙方到期的leave不能產生新效果 · 服務操作

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoomService.leave
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25}，之後不發同步。 由原角色在同一時點傳原 Authorization 與命令參數至公開服務函式。
- **觀測通道**：首個 公開回傳／Rejected與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`、於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：RECONNECT_EXPIRED；首讀 result=void、winner=null。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：首讀仍 in_progress 或誤判 resignation。 此候選無 HTTP 映射，接線及排程隔離待證。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-153 雙方到期的leave不能產生新效果 · 直接資料交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25}，之後不發同步。 改傳同一角色的原憑證雜湊、既有操作識別與摘要，以 Clock 或 now 納入相同時點；前提完成後關閉 HTTP context。
- **觀測通道**：直接交易回傳／拒絕，獨立連線首讀 savedGame、members。
- **預期輸出**：RECONNECT_EXPIRED；首讀 result=void、winner=null。 公開資料交易只能主張已證實的持久效果。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：首讀仍 in_progress 或誤判 resignation。 若直接交易未實作與 HTTP 相同規則，不能證明角色的完整命令。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-154 雙方到期的leave不能產生新效果 · 純領域候選

- **類型**：TDD Slice
- **介面／seam**：B2、B3／OnlineRoom.evaluate、checkIn、play、resign、finish、snapshot
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25}，之後不發同步。 以原席 UUID、已確認欄序、兩人原在線時間和同一時點套用領域公開函式。
- **觀測通道**：RoomState 或 snapshot，僅觀察盤、結果及適用的在記憶體資格。
- **預期輸出**：盤面、手數、輪次或裁定的可計算部分符合相同條件；此候選沒有原憑證、收據或保存觀測。
- **必須不變**：既有棋步、席位與盤面不變，持久時間不在此候選斷言內。
- **預期 Red**：在純規則回傳即可讀到錯誤盤面或裁定。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-155 雙方到期的leave不能產生新效果 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25}，之後不發同步。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-156 雙方到期的leave不能產生新效果 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25}，之後不發同步。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、winner=null。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-016、US2-4

#### CA-157 期限交會時到期席送訊息 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+29 秒，目標 T0+30 秒。
- **輸入**：A 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### CA-158 期限交會時到期席送訊息 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+29 秒，目標 T0+30 秒。
- **輸入**：A 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：403 RECONNECT_EXPIRED，訊息總數仍2。 已保存 result=timeout、winner 為 B。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### CA-159 期限交會時在線席送訊息 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+29 秒，目標 T0+30 秒。
- **輸入**：B 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### CA-160 期限交會時在線席送訊息 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+29 秒，目標 T0+30 秒。
- **輸入**：B 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：200，訊息總數3，新增末筆原文仍在嗎。 已保存 result=timeout、winner 為 B。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### CA-161 期限交會時可續局離線席送訊息 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+2 秒，目標 T0+30 秒。
- **輸入**：B 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### CA-162 期限交會時可續局離線席送訊息 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+2 秒，目標 T0+30 秒。
- **輸入**：B 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：200，訊息總數3，新增末筆原文仍在嗎。 已保存 result=in_progress、無勝方。 回應 room.status=paused。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### CA-163 期限交會時雙方均到期送訊息 · 定時可能產生相同裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+0 秒，目標 T0+30 秒。
- **輸入**：A 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。 的時間及既有在線紀錄不變，先不送命令，讓定時評估成為第一個寫入者。
- **觀測通道**：獨立連線的 savedGame、members。
- **預期輸出**：若原在線紀錄單獨觸發到期，首個定時交易可保存同樣的 timeout 或 void。若仍需對手本人同步續期，則維持等待。
- **必須不變**：定時不能刷新玩家在線時間、增加棋步、釋出主動離開席位或新增訊息。
- **預期 Red**：定時回傳後仍未保存已達的終局。不能把定時造成的正確結果歸給未送的原命令。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### CA-164 期限交會時雙方均到期送訊息 · 同步後觀測

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+0 秒，目標 T0+30 秒。
- **輸入**：A 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。 再讓具原身分的另一席在同一時點同步。
- **觀測通道**：後續同步回應、savedGame、members。
- **預期輸出**：403 RECONNECT_EXPIRED，訊息總數仍2。 已保存 result=void、無勝方。 後續同步可呈現業務狀態，但可能自己判定或改寫在線時間。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：錯誤命令可被後續同步補做而漏掉。
- **需求依據**：FR-010、FR-012、FR-015、FR-016
