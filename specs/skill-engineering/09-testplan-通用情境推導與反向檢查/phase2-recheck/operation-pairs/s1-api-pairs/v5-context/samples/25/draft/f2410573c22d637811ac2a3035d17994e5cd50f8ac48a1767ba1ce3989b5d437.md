# 四子棋線上雙人對戰測試規劃

目標為 `specs/001-connect-four-online/spec.md`。案例依同層 selected.md。下文的規格路徑皆相對專案根，表內文件短名皆指 `specs/001-connect-four-online/` 下的檔案。

## 測試範疇

涵蓋建房、准入、等待與開局、行棋、唯一終局、同步／斷線／續局、持久化、聊天、既有模式及線上視覺。專案規格排除技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管與歷史清單。時序歸因和能力限制見文末。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md O1、O5、§4–5 | US1 | 畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md O2、§2、§3.4、§4–5 | US1 | 畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md O3、§3.4、§4–5 | US2 | 畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md O4、§4–5 | US3 | 畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml 總則、syncRoom、leaveRoom | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages、Message | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | 後端 |

| 測試組 | 層級及工具 | 命令 |
| --- | --- | --- |
| 後端 | JUnit 5 規則、Spring Boot Test HTTP、Testcontainers 真 MySQL | `mvn -f connect-four/backend/pom.xml verify` |
| 畫面 | Playwright Chromium 畫面切片與雙頁驗收 | `npm --prefix connect-four/frontend run test:e2e` |

命令及工具依 research.md §4。畫面狀態測試採可見操作和回應次序，公開匯出函式有證據時才另採該入口。

## 開發順序

| 順序 | 故事 | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立房間、席位、行棋與同步基礎。 |
| 2 | US2 離線後在期限內續局 | US1 | 已開局和已確認棋步使用 US1 的入口。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 使用房內身分、棋局及已驗證的原席恢復。 |

## Seams

| 介面 | 公開邊界和最早用例 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D1、D2 | `OnlineRoomStore.registerRoom/joinRoom/ready/play/leave` 與 `members/moves/savedGame`，T01–T05 | 席位、收據、棋局與交易結果。三個查詢從已提交資料讀出，作為首次讀取。 | Bearer 解碼、傳輸與畫面。 |
| B1、B2、B3 | `POST /api/online/rooms`、`POST /api/online/rooms/join`、同房 `POST /ready`、`/moves`、`/sync`、`/leave`，T06 起按案例啟用 | 身分、JSON、錯誤、回應與實際接線。Service 有同類命令宣告，Store 有接收 tokenHash 的命令。 | 有排程時無獨立寫入順序證據。 |
| B2 | `OnlineRoom.play/snapshot`，T17 | 重力、勝負方向與滿盤優先。 | 真實身分、HTTP、收據及提交。 |
| D2、D3 | `OnlineRoomStore.play/sync/leave/assessRooms` 與 `members/moves/savedGame`，U01–U05 | 以無 HTTP context 的真庫環境觀察命令提交後的棋步、裁定、有效席位時間。 | HTTP 排程接線及透過請求型態才發生的錯誤。 |
| B3 | `POST /api/online/rooms/{roomId}/sync`、`/leave`，T13/T20，U06–U09 擴及期限 | 原憑證、期限、原盤與重啟後狀態。 | 單憑快照無法將寫入歸因給某一交易。 |
| F1、F2 | 模式選單、入房、準備、各欄按鈕與結果，J01 | 同房同盤、操作者限制、狀態回退、視覺與既有模式入口。 | 儲存原始資料與競逐寫入者。 |
| F3 | 離開房間、等待重連、原頁重整，J02 | 真實頁面鎖盤、恢復、認輸及逾時呈現。 | 精準交易歸因。 |
| B4、D4 | 同房 `POST /messages`、`GET /messages`，M01；D4 的復原由 M08 跨重啟觀察 | 訊息權限、提交可見性、順序、重送與跨重啟一致。 | 公開直接聊天 Store 入口未見證據，HTTP 首次寫入歸因亦受排程限制。 |
| F4 | 聊天輸入、傳送及渲染，J03 | 真頁顯示、人物、順序、純文字與錯誤。 | 收據及底層交易。 |

公開 Store/Service/領域宣告及唯讀實作見 `reference/connect-four/backend/src/main/java/tw/connectfour/` 下各摘錄與 research.md §3。排程可呼叫 Service 進行定時評估。定時評估、同步及期限內的落子、離開、發訊皆可能保存裁定。首次讀取用 `savedGame` 和 `members`，落子另讀 `moves`，聊天另用唯讀 GET。同步另有寫入效果，僅在首讀之後用來驗證整合快照。領域 `evaluate/checkIn` 及 `addMove/createGame/addMember` 只覆蓋規則或低階寫入。

## 環境及 Fixtures

- **資料庫**：每個案例及參數列用新的 `connect_four_test` MySQL 8.4 隔離庫並準備遷移。重啟案例只重啟 HTTP，保留同一庫。直接 Store 使用同隔離庫的公開 JDBC 連線來源，整個案例不啟 HTTP context 及排程。證據為 research.md §3–4、`reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java`。
- **時間**：固定 UTC `2026-12-13T00:00:00Z` 為 t0。未標時間的後端操作都在 t0。時間案例只依其列出的時點前進。HTTP 測試環境可注入 Clock，組件採用與排程隔離待確認。畫面功能期限案例用可控制服務時間配合獨立頁面的連線；N01 用真實經過時間。
- **亂數**：需要固定先手的 Store 測試讓公開參數返回指向小明的席位選擇，T03 另跑選小華的值。HTTP 以參考啟動環境的首席選擇並查證實際接線。畫面用回應／回合指示辨認首手，欄序依先手、後手交替。
- **頁面**：獨立 Chromium 瀏覽器情境，姓名小明、小華、小美，各自保存原頁憑證。畫面與規則測試獨立開房。
- **請求記法**：A=小明、B=小華、C=小美，各自使用獨立憑證。R、K、G 分別取建房的房間 ID、房碼和準備確認的棋局 ID。每個新命令使用獨立 UUID `operationId`，重送沿用首個 UUID 和原輸入。直接 Store 的新命令另外傳入對應的固定測試 tokenHash 與請求摘要，各人 tokenHash 為不同 32 位元組值，各不同操作輸入以不同 32 位元組值代表摘要，同請求保留原值。Store 方法需要來源提供的 roomId/memberId 時，在測試建立 UUID 並沿用。HTTP 只送契約指定欄位，`P(玩家,手,欄)` 表示 `POST /api/online/rooms/{R}/moves` 的 `gameId=G,turnNumber=手,columnNumber=欄` 及新操作 ID，除非明示異動。`S(X)` 表示原憑證同步，`L(X)` 表示原憑證及新操作 ID 離開，`M(X,文字)` 表示原憑證及新操作 ID 的 `messageText`。
- **時序前提**：同一欄位序列內請求按列出的回應確認再執行後續步驟。「並行」在兩個獨立啟動方同時釋放送出並觀測兩個確認結果，兩個提交的實際順序由收據及已提交狀態判定。期限案例於每筆目標操作後做首次唯讀觀察，中間不發其他使用者請求。

| Fixture | 內容與公開建立方式 | 最早可用 |
| --- | --- | --- |
| Store 單席 | A 用 registerRoom 建暱稱小明、測試房碼 K7M4PX；R 為該次傳入 ID | US1 T01 後 |
| Store 雙席 | Store 單席加 joinRoom(K7M4PX, B 的 ID, 小華, B 憑證摘要) | US1 T02 後 |
| Store 空局 | Store 雙席各用 ready，先手選 A | US1 T03 後 |
| Store 一手 | Store 空局用 play(A, G, 1, 1, t0)，B 下一手 | US1 T04 後 |
| HTTP 單席 | A 用 createRoom，nickname=小明；取回 R/K/席位 | US1 T06 後 |
| HTTP 雙席 | HTTP 單席，B 用 joinRoom，code=K、nickname=小華 | US1 T09 後 |
| HTTP 空局 | HTTP 雙席各用 markReady，取 G 與首手 | US1 T12 後 |
| HTTP 一手 | HTTP 空局，首手操作第 1 欄，取得 `lastMove` 與新回合 | US1 T14 後 |
| HTTP 七手終局 | HTTP 空局，按先後手交替走 1,2,1,2,1,2,1 | US1 T18 後 |
| 畫面空局 | A/B 在獨立情境打開線上雙人，A 暱稱建房、B 用顯示房碼加入、各按準備 | US1 J01 後 |
| Store 期限局 | Store 空局／Store 一手，A 保持 t0。依資料列，B 於 t+26 秒、t+25 秒單獨 sync，或維持 t0。目標時間前未確認終局。 | US2 U02 後 |
| HTTP 期限局 | HTTP 空局／一手，A 保持 t0；B 依資料列在 t+26 秒或 t+25 秒同步，雙到期時兩人均留 t0；若要求排程前狀態，以首次唯讀查詢佐證已否裁定 | US2 U06 後 |
| 聊天一筆 | HTTP 一手，A 原憑證 POST 訊息「你好」，記錄收據與順序 | US3 M01 後 |
| 聊天兩筆 | 聊天一筆，B 原憑證 POST 訊息「下一手見」 | US3 M01 後 |

## 測試案例

**比對方式**。「等於」比較指定值或逐欄相等；棋盤按由頂列到底列、左至右位置比對，列號自底列起算；「不變」比較輸入前已記錄值和輸入後首次可用讀值；名單按身分集合比較，棋步及訊息按指定順序比較；「一筆」指確切筆數。「原收據」指操作識別、身分及適用的棋步、結果或訊息序號逐欄相同，當前快照可變。「無訊息」指回應未洩露任何該房訊息資料。合法輸入與應回錯誤以契約為斷言來源；同時有多個拒絕理由而契約未指定優先級時，僅比較有依據的不接受行為及已保存結果。以下各子編號為獨立 TDD Slice；資料列共享同一意圖時各自使用新前提。

### US1 與朋友從建房玩到終局

| 案例／seam | 意圖 | 前置、具體輸入 | 觀測通道、預期輸出與必須不變 | 預期 Red | 需求依據 |
| --- | --- | --- | --- | --- | --- |
| T01 D1 registerRoom | 建房須保存初始席位 | 空庫，A 以 K7M4PX、小明、t0 建房 | 收據及 members(R) 只有小明且未準備，收據指向新房；無舊資料 | 收據成功但 members 為空 | FR-001、FR-015、US1-1 |
| T02 D1 joinRoom | 競爭最後空位時最多補一席 | Store 單席，B 與 C 同時以 K7M4PX、小華／小美加入 | 只有一個成功，members 有原 A 與勝出的新身分，A 席位不變 | 第二個請求也取得席位 | FR-002、FR-016、US1-2 |
| T03a D1/D2 ready | 準備達兩人時只保存一局 | Store 雙席，A 單獨 ready 後 B ready，再重送 B，另案 A/B 併送 | 第一案首次 members：僅 A 準備、savedGame 空。雙方完成後 savedGame 僅同一 G、零步，重送與首回相符；兩席不變 | 單方先開局，或重送出現不同 G | FR-003、FR-016、US1-3 |
| T03b D2 ready | 先手須按輸入選擇 | Store 雙席，各 ready，分別選第一、第二席 | savedGame.firstMemberId 對應 A、B；空盤 | 兩個選擇都回 A | FR-003、US1-3 |
| T04 D1/D2 play | 同一落子收據只提交一手 | Store 空局，A 對 G 送手 1 欄 1，同操作並送，另列丟棄首回再重送 | 兩回原棋步一致，moves 只有 (1,1)，回合為 B、結果仍 in_progress | 兩筆棋步或回合多換一次 | FR-005、FR-016、SC-003 |
| T05 D1 leave | 等候離開要釋席並清準備 | Store 雙席，A ready，B leave；離開後首讀，再讓 C 加入 K7M4PX | members 首讀只有 A 且 ready=false；C 佔原空位，A 身分及原房不變 | A 還是 ready=true | FR-007、US1-7 |
| T06a B1 createRoom | 成功建房要回可邀請的房碼 | 空庫，A 送 nickname=小明 | 201、room.code 為生成值，room.members 唯一 A，room.status=waiting；無原房 | 成功回覆無房碼 | FR-001、US1-1 |
| T06b B1 createRoom | 重送建房須重播原結果 | HTTP 單席，原 UUID 同時重送兩次，另列捨棄原結果再重送 | 皆 201 且同 R、K、A 及原收據；members 一席 | 重試回新 R | FR-016 |
| T07 B1/B3 createRoom／joinRoom／markReady | 原憑證同識別改內容不得再生效 | HTTP 單席。以原建房 ID 改 nickname=小美；另列重用為加入或第二房的 ready，後者先以新識別建第二房取得有效資格 | 各 409 OPERATION_CONFLICT，兩房既有席位及準備狀態不變 | 重用後出現新房或準備變更 | FR-016 |
| T08a B1 createRoom | 空暱稱不得入房 | 空庫，A 送 nickname=空字串 | 400 INVALID_NICKNAME；無舊房 | 回 201 | FR-001、US1-1 |
| T08b B1 createRoom | 無憑證不得建立席位 | 空庫，無 Bearer，nickname=小明 | 401 UNAUTHORIZED；無舊房 | 回 201 且取得席位 | FR-016 |
| T09 B1 joinRoom | 有空席的真房要可加入 | HTTP 單席，B 送 code=K、nickname=小華 | 201；兩席是 A、B 且雙方指向 R；A ID 不變 | 房碼有效卻未取得席位 | FR-001、FR-002、US1-1 |
| T10a B1 joinRoom | 等候滿房與無效碼不得分配席位 | HTTP 雙席由 C 加 K，或空庫由 C 加未分配 ZZZZZZ | 滿房 409 ROOM_FULL，未知 404 ROOM_NOT_FOUND；滿房的 members 不變 | C 進入已滿房 | FR-002、US1-2 |
| T10b B1 joinRoom | 同一加入重送須保留原席位 | HTTP 雙席，B 並送原 code、nickname、ID，另列首回遺失後重送 | 原 201、收據及成員 ID 一致；房內仍兩席 | 重播改發另一席 | FR-016 |
| T10c B1 joinRoom | 已入席憑證的新加入不可再配一席 | HTTP 雙席，B 換新 ID 再用 K、小華加入 | 拒絕，不分配席位；原 B 身分不變 | B 得第二個身分 | FR-016 |
| T11 B1 joinRoom | HTTP 競逐最後一席只能一筆成功 | HTTP 單席，B/C 並送 code=K、小華／小美 | 只有一個 201，另一受容量拒絕；A 保留 | 兩個均回 201 | FR-002、FR-016、US1-2 |
| T12a B1 markReady | 雙方準備才可開局 | HTTP 雙席，先 A 再 B 各送唯一 operationId | A 成功回 waiting 且 game=null；B 成功回 playing、6×7 均空、moveCount=0、首手識別為兩席之一；成員不變 | 單方即回 game 或兩方完成仍無 game | FR-003、US1-3 |
| T12b B1 markReady | 重送或後續準備不可開第二局 | HTTP 空局，重送原 B ID 兩次，另送 A 的新 ID | 重送原收據，savedGame 保持同一 G、同一先手及空棋盤 | G 或先手變了 | FR-003、FR-016、US1-3 |
| T12c B1 markReady | 房外準備不改席位 | HTTP 雙席，C 憑證對 R 送新 operationId | 403 ROOM_FORBIDDEN；members 兩人 ready 不變 | C 令 A/B 變成 ready | FR-016 |
| T13a B3 leaveRoom | 等候房有人離開須允許補位 | HTTP 雙席，A 先 ready，L(B)，再以 C 和 K 加入 | 離開 200 且 room=null，首讀只有 A 且未準備；C 得 B 釋出的座；A ID 不變 | B 仍佔席 | FR-007、US1-7 |
| T13b B3/B1 leaveRoom／joinRoom | 關房應使舊碼失效 | HTTP 單席，L(A) 後 C 用 K | 離開 200 且 room=null；加入 404 ROOM_NOT_FOUND；無其他舊席 | 舊碼可加入 | FR-002、FR-007、US1-2、US1-7 |
| T13c B3 leaveRoom | 離開重送須保留原收據 | HTTP 單席，L(A) 後用原 ID 重送 | 200 原收據、room=null；舊房無有效席 | 重送改回房間快照 | FR-016 |
| T13d B3 leaveRoom | 房外離開不得釋位 | HTTP 雙席，L(C) | 403 ROOM_FORBIDDEN；members 不變 | B 的席位被清空 | FR-016 |
| T14 B2 playMove | 落子須由底部逐格堆疊並換手 | HTTP 空局，先手 P(1,1)、後手 P(2,1)，依序確認 | 200；lastMove 先 (1,1,1)、再 (2,1,2)，括號為手欄列；moveCount 1 再 2，currentMemberId 逐手交替；結果 in_progress | 同欄第二顆覆寫第一顆，或回合同人 | FR-004、FR-005、US1-4 |
| T15a–h B2 playMove | 每列防止指定非法請求落棋 | HTTP 空局／一手。a 未輪到者送第 1 手第 2 欄；b 當前者在一手後送第 1 手第 2 欄；c 當前者用另一個有效 UUID 當 G；d 先交替填第 3 欄 6 顆再第 7 手送欄 3；e/f 新局欄 0、8；g C 對真 G 送手 1 欄 2；h HTTP 雙席未 ready，送唯一 UUID 作 gameId、手 1 欄 2 | 各觀測回應及 savedGame／moves；a 409 WRONG_TURN，b/c 409 STALE_TURN，d 409 COLUMN_FULL，e/f 400 INVALID_COLUMN，g 403 ROOM_FORBIDDEN，h 拒絕未開局落棋；各棋步、手數、結果不變 | 該列回成功或保存新步 | FR-005、FR-016、US1-5 |
| T16a B2 playMove | 相同合法 HTTP 命令並送只能落一顆 | HTTP 空局，同一首手 P(1,1) 並送兩次 | 兩回 200 同棋步收據，moves 恰好一筆，下一手輪到後手；仍 in_progress | 同一手回兩種不同棋步 | FR-005、FR-016、SC-003 |
| T16b B2 playMove | 不同操作識別不可同時佔用同一手 | HTTP 空局，先手並送手 1 欄 1、手 1 欄 2，各新 ID | 一個 200、另一拒絕，savedGame 只有成功欄、下一手為後手；結果不變 | 兩個均確認 | FR-005、FR-016 |
| T17a–c B2 OnlineRoom.play | 每列辨認指定的連四方向 | 時間環境，OnlineRoom 用 A/B IDs、紅黃與前段欄序建局，餘最後一步。橫：3,5,4,4,2,6,1；上斜：7,5,7,3,5,4,2,2,4,7,4,5,5,4,3；下斜：4,1,6,7,1,1,1,3,2,2,3,1,4,7,2 | snapshot 及 play 回傳，最後一步 A 勝、各手既有落點不變 | 指定方向最後一手仍 in_progress | FR-006、US1-6 |
| T17d B2 OnlineRoom.play | 滿盤無連四要判和局 | 預置下列「和局序列」前 41 手，B 送第 42 手第 1 欄 | snapshot 共 42 手、draw、無勝方及下一手；前 41 手不變 | 滿盤仍可走或出現勝方 | FR-006、US1-6 |
| T17e B2 OnlineRoom.play | 滿盤與連四同時發生應以連四優先 | 預置「滿盤連四序列」前 41 手，B 送第 42 手第 6 欄 | snapshot 共 42 手、connect_four，勝方 B、無下一手；前 41 手不變 | 結果為 draw | FR-006、US1-6 |
| T18 B2 playMove | 確認直連四須保存唯一勝方 | HTTP 空局交替 1,2,1,2,1,2,1 | 最後回 200，game 七手、勝方先手、connect_four、currentMemberId/turnNumber 為空；savedGame 對應七手及勝方 | 回應獲勝但保存結果仍 in_progress | FR-006、FR-015、US1-6 |
| T19 B2 playMove | 終局後新棋不可覆寫結果 | HTTP 七手終局，原先手以新 ID 送第 8 手欄 1 | 409 GAME_FINISHED；savedGame 棋步、手數、原勝方和結果不變 | 終局增加第八手 | FR-005、FR-006、FR-016、US1-5 |
| T20 B3 syncRoom | 原席同步應看到最新合法棋步 | HTTP 一手，原 A/B 分別 S(A)、S(B) | 200 同 R/G/board/moveCount/currentMemberId；各自 youMemberId；棋步不變 | B 看到空盤或別人的 youMemberId | FR-004、FR-015、US1-4 |
| T21 B1 joinRoom | 已開局／終局不可補原席 | HTTP 空局及 HTTP 七手終局各一房，C 用 K 加入 | 409，無 C 席位，原席與棋局不變 | C 取得席位 | FR-002、FR-011 |
 
和局序列：4,5,2,5,4,4,5,7,5,5,5,1,1,3,6,2,4,7,7,7,1,2,2,1,4,4,3,7,2,7,2,6,3,6,6,1,6,3,6,3,3,1。
滿盤連四序列：4,7,7,7,2,5,7,3,2,3,7,1,4,4,7,5,2,4,5,5,6,1,4,5,4,1,1,3,3,2,6,3,1,1,2,5,2,3,6,6,6,6。

#### J01 與朋友從建房到七手直連四

- **類型**：Acceptance Journey，F1/F2。
- **前置**：頁面環境，兩個獨立情境。
- **輸入及對應預期**：
  1. 小明選「線上雙人」，填暱稱按「建立房間」。畫面顯示生成房碼、自己的座位與「等待朋友加入」。
  2. 小華填暱稱與該房碼按「加入房間」。兩頁同房、同兩席，分別辨認自己。
  3. 小明、小華各按「準備」。兩頁顯示同一空盤及同一先手，只有先手欄位可用。
  4. 依回合交替點欄 1、2、1、2、1、2、1，每次以兩頁可見的新盤為下一次操作前提。每手兩頁盤面與手數相同，對手等待時欄位停用，第七手雙方顯示同一先手獲勝且鎖盤。
- **觀測**：兩頁房碼、座位、棋盤、回合及結果。
- **需求**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6。

| 案例／seam | 意圖 | 前置、具體輸入 | 觀測通道、預期輸出與必須不變 | 預期 Red | 需求依據 |
| --- | --- | --- | --- | --- | --- |
| F01a–b F2 棋盤 | 排除不屬於當前新狀態的回應 | 畫面空局，確認第 1 手。安排同房真回應先交付含一步的新版本，再交付先前空盤回應；另一列延遲舊房合法回應至切換新房後才交付 | 畫面保留新房盤面、手數、回合及欄位資格 | 舊回應使手數回零或換房 | FR-004、US1-4 |
| F02a–b F1 表單 | 缺少必要入房輸入要提示 | 頁面環境，暱稱填兩空格按建立；或填小華、房碼留白按加入 | 分別「請輸入暱稱」「請輸入房碼」，仍在表單 | 無錯誤或進入房間 | FR-001、US1-1 |
| F03a–c F1 等候與加入 | 每列顯示正確等候房結果 | HTTP 雙席讓 C 用 K 加；HTTP 單席關房後 C 用 K 加；另列畫面雙席未開局，A 準備、B 按「離開房間」、C 加入 | 依序看到「房間已滿」、「找不到房間，或房碼已失效」、A 保留原房但準備清除及 C 可補位 | 對應提示不符或 A 保持準備 | FR-002、FR-007、US1-2、US1-7 |
| F04a–b F1 模式 | 既有模式在入口可操作 | 頁面環境，選「同機雙人」點欄 1、2；另列選「人機對戰」點欄 1 | 同機兩顆紅黃輪替；人機顯示電腦席位、等待時停用輸入並走一手；無舊對局 | 人機不走棋或同機仍由同色落子 | FR-017、US1-8 |
| F05 F1/F2 外觀 | 線上模式須呈現規定棋盤外觀 | 畫面空局，前兩手欄 1、2 | 畫面背景 #0B1630、棋盤 #15294B、棋子 #F76472/#FFD15C、計算樣式對應 UI §2 字族；兩席文字可辨 | 第二顆棋無黃棋配色或畫面失去指定字族 | FR-018、US1-8 |

#### N01 本機雙頁同步

- **類型**：NFR 驗證，F2/B3。
- **前置及時機**：J01 及 US1 畫面案例完成後。隔離測試前後端 8194／5194，兩頁獨立且均前景連線，無人工額外網路延遲。
- **量測**：用 10 個新房各依首手、後手走 1、2、1、2，共 40 手。每手用同一量測時基記錄落子請求成功確認與對方畫面同時有新增棋子和新回合的時間差。
- **通過門檻**：40 次均不超過 2 秒，不以平均值代替單次門檻。
- **需求**：NFR-001、SC-002、US1-4。

### US2 離線後在期限內續局

期限資料列共同前提：A 最後在線 t0；B 在線列的最後確認為 t+26，暫離未到期列為 t+25，雙方到期列為 t0。主要觸發在 t+30，重測到期後用 t+30.001。若由暫離 B 返回，使用 t+30 的 B 同步；驗 B 也剛到期時用 t+55（B 最後確認 t+25）。保護原盤以一手局為預設；需要輪 A 時使用空局，送第 1 手欄 2，輪 B 時用一手局送第 2 手欄 2。所有直接 Store 首讀均在目標操作完成（含拒絕）後、其他業務請求前。

| 案例／seam | 意圖 | 前置、具體輸入 | 觀測通道、預期輸出與必須不變 | 預期 Red | 需求依據 |
| --- | --- | --- | --- | --- | --- |
| U01 D2/D3 Store.play | 5 秒界線要阻止仍在線者落子 | Store 一手。B 於 t+4 同步，資料列分別在 t+4.999、5、5.001 送第 2 手欄 2 | 前列保存第 2 步，後兩列不增加；moves/savedGame 首讀，兩人 members.lastSeenAt 不因 play 而變，裁定仍 in_progress | 5 秒仍存第 2 步 | FR-005、FR-009、FR-010、US2-2 |
| U02a D3 Store.sync | 期限前只由原同步者續時 | Store 一手，A t0，B 於 t+26 或 B 自 t0 暫離但仍未到期，A 在 t+29.999 同步 | 回傳依兩席在線與否為 playing 或 paused，members 首讀只有 A 更新至 t+29.999，原一步及回合不變 | 期限前拒絕，或 B 也被重設 | FR-009～FR-011、US2-3 |
| U02b D2/D3 Store.sync | 到期且對手在線必須保存對手勝 | Store 期限局 B 在線列，t+30 由 A 或 B 作為第一個觸發，A 另測 t+30.001 | savedGame 首讀 timeout、勝 B，moves 不變，A 仍 t0；只有 B 是同步者時 B 時間更新 | A 得到新期限或首讀無裁定 | FR-010、US2-4 |
| U02c D2/D3 Store.sync | 到期者同步不得使仍暫離的對手勝或讓自己續期 | Store 期限局 B 暫離，A t+30 及 t+30.001 分別作首同步 | 回 paused，savedGame in_progress 無勝方；members 仍 t0、t+25，棋步不變 | A 回到 playing 或先判 B 勝 | FR-010、US2-4 |
| U02d D2/D3 Store.sync | 尚有期限者同步返回須完成應有逾時勝 | Store 期限局 B 暫離，t+30 由 B 同步 | savedGame timeout 勝 B，members A=t0、B=t+30；原棋步不變 | B 被記為在線但 savedGame 未裁定 | FR-010、US2-4 |
| U02e D2/D3 Store.sync | 兩席期限到達時應保存作廢 | Store 期限局雙到期 t+30；另列 B 最後 t+25，A 到期後等到 t+55 再由 B 同步 | savedGame void、無勝方，members 原值、棋步不變；另一原席再同步仍同裁定 | 判其中一方獲勝或延長期限 | FR-010、US2-4 |
| U03a–c D2/D3 Store.play | 拒絕落子要獨立保存應有裁定 | Store 期限局，分 A／B 輪到時合法 P。資料列為 B 在線、B 暫離未到期、雙到期，依上表共用時間與棋步前提 | 各 play 拒絕且 moves、最後在線不變；savedGame 首讀依列為 timeout 勝 B、仍 in_progress 無勝方、void 無勝方 | 拒絕之後應有的 timeout/void 尚未寫入，或應等待卻增加一手 | FR-005、FR-009、FR-010、US2-2、US2-4 |
| U04a D2/D3 Store.leave | 仍具資格在對局離開要保存認輸 | Store 一手，A 在 t+1 或 t+5 離開，暫離列 B 在 t+4 先同步 | savedGame 首讀 resignation 勝 B，moves 不變，members 只餘 B，B 時間不變 | 已釋 A 但仍 in_progress | FR-008、FR-010、US2-1 |
| U04b D2/D3 Store.leave | 離開不可覆蓋到期給在線對手的勝利 | Store 期限局 B 在線，t+30 分 A、B 送 leave | A 拒絕、B 允許離開；兩列 savedGame 首讀 timeout 勝 B；棋步不變，任何仍有效席位時間不變 | 保存成 resignation 或仍無裁定 | FR-008、FR-010、US2-4 |
| U04c D2/D3 Store.leave | 已到期者不可用離開推進待決棋局 | Store 期限局 B 暫離，t+30 A 離開 | 拒絕，savedGame 仍 in_progress，兩位最後在線與棋步不變 | A 離開被接受或提前裁定勝方 | FR-010、US2-4 |
| U04d D2/D3 Store.leave | 仍有資格的暫離者主動離開要認輸 | Store 期限局 B 暫離，t+30 B 離開 | savedGame resignation 勝 A，B 釋位，A 時間及棋步不變；無 B 最新時間的唯讀證據 | 留在等待或以 B 在線判逾時勝 | FR-008、FR-010 |
| U04e D2/D3 Store.leave | 雙到期的離開不可遺漏作廢 | Store 期限局雙到期，t+30 任一席離開 | 拒絕；savedGame void 無勝方，棋步與兩席時間不變 | 回拒絕但棋局仍 in_progress | FR-010、US2-4 |
| U05a D2/D3 Store.assessRooms | 無請求的到期要產生應有裁定 | Store 期限局，t+30 只呼叫 assessRooms；以 B 在線／暫離／雙到期三列重建 | savedGame 首讀依序 timeout 勝 B、仍 in_progress、void 無勝方；members 時間與 moves 不變 | 以同步補寫前一直沒有應有裁定 | FR-010、US2-4 |
| U05b D3 Store.assessRooms | 定時評估暫離時不應改寫棋局或在線時間 | Store 一手，B t+4 同步，t+5 呼叫 assessRooms | 首讀 savedGame 仍 in_progress、moves 為原一步、members 為 t0/t+4；房間已保存 paused 欄位列為待觀測 | 單純 5 秒暫離已裁定勝負或續期 | FR-009、FR-010 |
| U06a B3 syncRoom | HTTP 回應要表現門檻及資格 | HTTP 一手，按期限資料在 t+29.999、30、30.001 以各角色 S，採 U02 各資料列 | 200，playing/paused/finished 符合資料列；到期 A 的 canAct=false，適用結局分別 timeout 或 void；棋步不變，A 到期不續時 | 到期 A 仍 canAct=true 或回錯勝方 | FR-009～FR-011、US2-2、US2-3、US2-4 |
| U06b B2 moves | HTTP 期限要拒絕合法格式行棋 | HTTP 一手／空局，重用 U01 與 U03 的時間、角色和欄位 | 5 秒起拒絕、棋步未增；B 暫停時 GAME_PAUSED；A 已到期以權限拒絕；已終結且仍有資格時不接受；保存與時間讀回符合 U03，HTTP 歸因見風險 | 回 200 且多一手，或讀回錯裁定 | FR-005、FR-009、FR-010、US2-2、US2-4 |
| U06c B3 leaveRoom | HTTP 離開應核對期限與認輸資格 | HTTP 一手，用 U04 各列原憑證和時點送 L | 仍有資格可離開並返回無快照收據；到期者 403 RECONNECT_EXPIRED；讀回相應 resignation、timeout、void 或等待，原棋步不變 | 到期者成功認輸，或在線 B 的逾時勝被改判 | FR-008、FR-010、US2-1、US2-4 |
| U07 B2/B3 moves／leave | 後到命令不得覆寫先確認終局 | HTTP 空局，先交替走 1,2,1,2,1,2。兩列先 P(首手,7,1) 再由首手 L，或先首手 L 再由另一席送其新操作，另重送原 L | 首列保留 connect_four 及七手；次列保留 resignation 及六手、後手勝；離開重送保留收據；savedGame 首讀 | 晚命令改寫勝方或手數 | FR-005、FR-008、FR-016、US2-1 |
| U08 B3 syncRoom | 同庫服務重啟後應保留原席與棋步 | HTTP 一手，t+4 同步 B，關閉並重開 HTTP 而保留 MySQL，在 t+6 B 同步後 A 原憑證同步；另列保留 A 到 t+30 再讀期限 | 首讀 savedGame 與 members 保有原來的一手及兩席時間；回原 R、G、A 席、B 下一手，逾期列 A 不能續時；盤與棋步不變 | 重啟清掉棋步或重置 A 期限 | FR-010、FR-011、FR-015、SC-004、US2-3 |
| U09 B3/B1 syncRoom／joinRoom | 房碼持有者不可冒用席位 | HTTP 一手，C 持 K 對 R 同步、以 K 作憑證、以自身憑證加 K，各列獨立 | 分別會員拒絕、憑證拒絕或入房拒絕；無原席身分及房內狀態洩漏；兩席不變 | C 得到 A 或 B 的 youMemberId | FR-011、FR-016、US2-3 |

#### J02 離線後在期限內續局

- **類型**：Acceptance Journey，F2/F3。
- **前置**：畫面空局。每個參數列用獨立棋局，服務時鐘從 t0 算起。
- **輸入及對應預期**：
  1. 讓首手走第 1 欄，確認另一頁顯示一手。兩頁回合為後手。
  2. 隔離首手頁的連線，保持後手可連線並同步，前進到首手最後確認後 5 秒。後手見「等待重連」，盤面保留、欄位停用。
  3. 分列在 t+29.999 恢復原頁並重整、t+30 保持後手在線、或使後手也到期。第一列原席看到同一顆棋及原回合並可續局；第二列看到後手逾時勝與鎖盤；第三列雙方原身分返回後可見作廢且不能行棋。
- **觀測**：兩頁 DOM、棋盤、座位、回合與結果。
- **需求**：FR-009～FR-011、FR-015、US2-2、US2-3、US2-4。

| 案例／seam | 意圖 | 前置、具體輸入 | 觀測通道、預期輸出與必須不變 | 預期 Red | 需求依據 |
| --- | --- | --- | --- | --- | --- |
| F06 F3 離開房間 | 主動離開應在對手頁呈現認輸 | 畫面空局，小明點「離開房間」並確認「離開將判為認輸」 | 小華見「小華獲勝。小明已認輸」，欄位鎖定；原盤不變 | 小華看到等待重連或仍可落子 | FR-008、US2-1 |

### US3 在同一房間交換訊息

D4 的公開直接寫讀方法無證據，先透過已規劃 B4 HTTP 驗證資料結果。以下 B4 列照命令可用順序，GET 只讀取訊息。在合法訊息需要觀察棋局不變時使用 savedGame，不能以同步充當期限前第一個觀測。

| 案例／seam | 意圖 | 前置、具體輸入 | 觀測通道、預期輸出與必須不變 | 預期 Red | 需求依據 |
| --- | --- | --- | --- | --- | --- |
| M01 B4/D4 messages | 合法訊息須保存原文字、作者與房內順序 | HTTP 一手，M(A,你好) 再 M(B,下一手見)，雙方 GET 同房訊息 | 每次 200 且收據有訊息，GET 恰好按這兩則順序，nickname 分別小明、小華、senderMemberId 對應本人，sequenceNumber 為 1、2；savedGame 保持原盤與回合 | 訊息反序、錯作者或聊天使棋步變更 | FR-012、FR-015、US3-1 |
| M02 B4 messages | 合法房態的原席須能聊天 | HTTP 雙席、HTTP 期限局未到期暫停、HTTP 七手終局各一列，A 送「你好」，B GET | 各 200 且讀回原文字與作者；各原棋局狀態、棋步不變 | 終局或暫停的合法成員不能發訊 | FR-012、FR-015、US3-1 |
| M03a–c B4 messages | 各驗合法界線、超長及空白 | 聊天一筆，B 分列送一個「好」、99 個「好」、100 個 U+1F642，或 101 個「好」，或兩空格 | 合法各 200 原文字且下一序號；超長 400 MESSAGE_TOO_LONG、空白 400 MESSAGE_BLANK；原訊息順序不變 | 100 個碼位被誤拒或 101 個字被保存 | FR-013、US3-2 |
| M04a–b B4 messages | 房外讀寫須拒絕 | 聊天一筆，C 持 K、或持另一房席位、或 B 主動離開後用舊憑證；各列分 GET 與 POST「你好」 | 403 ROOM_FORBIDDEN，回應無任何消息內容；A GET 仍只有原一筆 | C GET 讀到「你好」或 POST 增加一筆 | FR-013、FR-016、SC-005、US3-2 |
| M05 B4/D4 messages | 同一聊天操作只保存一則 | 聊天一筆，B 送「下一手見」同 ID 併送；另一列首回遺失後重送 | 原收據與序號一致，GET 恰好兩筆、第一筆不變 | GET 出現兩筆「下一手見」 | FR-016 |
| M06 B4/D4 messages | 並行不同訊息須各有一個全房順序 | 聊天一筆，A/B 並送「小明第二句」／「小華第二句」 | 兩回 200，序號互異且為 2、3，GET 雙方按同序號讀回且各一筆；原「你好」仍第一 | 序號衝突或雙方排序不同 | FR-012、FR-016、US3-1 |
| M07 B4 messages | 同操作識別修改文字仍須拒絕 | 聊天一筆，A 原「你好」的 ID 改發「再見」 | 409 OPERATION_CONFLICT；GET 仍只有「你好」 | 「再見」追加或覆寫 | FR-016 |
| M08 B4/D4 GET messages | 重啟應可復原已確認聊天 | 聊天兩筆，重啟 HTTP 保留庫，t+4 用原 A/B GET 再各自 sync | 兩頁身分的訊息順序、暱稱與內容等於原兩筆；回原 R/G 且原一步與回合不變 | 重啟後訊息少一筆或錯序 | FR-011、FR-015、SC-004、US3-1 |
| M09a–c B4 POST messages | 發訊受期限限制且觸發應有裁定 | HTTP 期限局，t+30 由 A 或 B 各送「等你」，依 B 在線／暫離／雙到期分列 | A 或雙到期的請求是 403 RECONNECT_EXPIRED，仍有資格 B 可以成功。先讀 savedGame/members，再 GET：依列 timeout 勝 B、等待無勝方、void 無勝方；兩方時間與棋步不變，只有成功列增加一則。HTTP 目標寫入歸因見風險 | 拒絕後漏存裁定、到期者寫入或發訊延長期限 | FR-010、FR-012、FR-016、US2-4 |
| M10a–b B4 messages | 讀寫聊天不可冒充重連 | HTTP 一手，A t0，B t+4 S(B)，A 於 t+5 各列發「等你」或讀原列表 | 發／讀可依資格成功；members 首讀 A 仍 t0、B 仍 t+4；savedGame 原棋步及結果相同 | A 最後在線成 t+5 | FR-010、FR-012 |

#### J03 同房聊天、重整與房外隔離

- **類型**：Acceptance Journey，F4。
- **前置**：畫面空局，首手走第 1 欄。另開小美的獨立情境。
- **輸入及對應預期**：
  1. 小明輸入「你好」並送出；小華見小明與原文字，棋仍一手。同一房雙方可見一則。
  2. 小華輸入「下一手見」並送出；兩位都看見「小明／你好」在「小華／下一手見」之前，棋盤與輪替維持。
  3. 小華重整原頁；以原席再見同序、作者、內容、棋盤及回合。
  4. 小美持房碼進入加入流程，嘗試查看該房；畫面不洩露該房任何訊息，原兩頁仍有同兩則。房外 API 讀寫由 M04 直接驗證。
- **觀測**：兩頁聊天區、順序、棋盤、回合及房外畫面。
- **需求**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2。

| 案例／seam | 意圖 | 前置、具體輸入 | 觀測通道、預期輸出與必須不變 | 預期 Red | 需求依據 |
| --- | --- | --- | --- | --- | --- |
| F07a F4 訊息渲染 | 有角括號的文字須逐字顯示 | 畫面空局，小明輸入 `<b>將軍</b>` 送出 | 小華聊天訊息文本恰為原字串，該訊息無 b 內容節點；棋盤不變 | 只出現粗體「將軍」 | FR-014、US3-3 |
| F07b–c F4 聊天輸入 | 無效輸入要保留草稿及原訊息 | 畫面空局先送「你好」，再分列送兩空格或 101 個「好」 | 分別「請輸入訊息」「訊息最多 100 字」，原一則及草稿保持 | 提示錯誤或草稿丟失 | FR-013、US3-2 |

## NFR 涵蓋

| 需求 | 涵蓋方式 | 案例 |
| --- | --- | --- |
| NFR-001 | 本機真服務、雙前景頁面逐手量測，確認成功至對手可見棋步及回合均不超過兩秒 | N01 |

## 需求涵蓋

| 需求 | 案例 |
| --- | --- |
| FR-001 | T01、T06a、T08a、T09、J01、F02 |
| FR-002 | T02、T09–T11、T13b、T21、F03 |
| FR-003 | T03、T12、J01 |
| FR-004 | T14、T20、J01、F01 |
| FR-005 | T04、T14–T16、T19、U01、U03、U06b、U07 |
| FR-006 | T17–T19、J01 |
| FR-007 | T05、T13a–b、F03 |
| FR-008 | U04、U06c、U07、F06 |
| FR-009 | U01–U03、U05b、U06、J02 |
| FR-010 | U01–U06、U08、J02、M09–M10 |
| FR-011 | T21、U02a、U06a、U08–U09、J02、M08 |
| FR-012 | M01–M02、M06、M09–M10、J03 |
| FR-013 | M03–M04、J03、F07b–c |
| FR-014 | F07a |
| FR-015 | T01、T18、T20、U08、J02、M01–M02、M08、J03 |
| FR-016 | T02–T04、T06b–T08b、T10b–T12、T13c–d、T15g、T16、T19、U07、U09、M04–M07 |
| FR-017 | F04 |
| FR-018 | F05 |
| NFR-001／SC-002 | N01 |
| SC-001 | J01 |
| SC-003 | T04、T16a |
| SC-004 | U08（棋局與身分）、M08／J03（含訊息） |
| SC-005 | M04、J03 |

FR-005 的非法請求及 FR-016 的競態、重送與原憑證授權由後端送出精確負載，畫面只行使一般操作，無法穩定製造非法輸入與精確重疊。FR-011 的房碼接管拒絕由後端驗，F3 另驗原頁恢復。SC-003 由並行 HTTP/Store 量出提交手數；畫面的按鈕停用會阻止同樣兩筆請求。FR-014 原文以畫面節點斷言，HTTP 的字串相符無法驗證渲染。FR-017、FR-018 屬模式入口與視覺。SC-001 與 NFR-001/SC-002 需要兩頁共同觀測，單獨後端成績無法證明頁面行為。跨故事 FR-015 的兩種復原用 U08、M08；FR-016 的兩席、準備、棋步、離開、訊息分別由 T02/T11、T03/T12、T04/T16、T13/U07、M05–M07 驗證。

## 風險與未涵蓋

- HTTP 在 `online` profile 啟動時，定時評估可能先於請求保存同一裁定。以相同隔離 MySQL 的直接 Store 命令驗 play/leave/sync 評估及提交，且用明確寫入前提與唯讀首讀。保留 HTTP 行為案例，但欠缺排程停用或獨立順序／寫入者證據時，U06、M09 的測試結果只能證明該觀測時點已保存。僅凍結業務時鐘、檢查過一次前置資料或在拒絕後再同步，均不足以歸因。
- B4 未見能獨立保留相同會籍、發訊和期限裁定交易的 Store/Service 入口。GET 只適合讀訊息，不可代替 POST 觸發裁定。M09 保留有證據的 HTTP；排程隔離或可信提交來源未建立前，發訊請求在回應前自行完成裁定仍未證明。
- Store.members 只列有效席位。成功離席後該成員時間無法從此入口讀取。U04a/d 斷言保留席位的最後在線值及正確結果；離席者資料是否被先續期再釋位缺公開唯讀證據。
- 無已知 Store 唯讀房態入口能直接證明定時評估保存 paused，U05b 限於棋局與時間不變；J02、U06 觀測等待行為。排程實際註冊與注入時鐘使用待執行確認。B3 中途寫入失敗與回滾（C46）缺乏可控故障點，未加推測性故障案例。
- 終局不變性驗兩種已確認先後。精準交錯的寫入順序及失去競爭一方的中間寫入，需要獨立交易證據；並行請求同時送出不證明交易順序。
- HTTP 合約優先於舊宣告的 DTO 命名。參考摘錄不含完整應用；HTTP/瀏覽器時鐘、先手注入、網路回應交付順序與既有人機規格細節待實作驗證。相同錯誤條件重疊時只比對拒絕和狀態，不把未定義的優先級或成功 outcomeCode 加成斷言。
