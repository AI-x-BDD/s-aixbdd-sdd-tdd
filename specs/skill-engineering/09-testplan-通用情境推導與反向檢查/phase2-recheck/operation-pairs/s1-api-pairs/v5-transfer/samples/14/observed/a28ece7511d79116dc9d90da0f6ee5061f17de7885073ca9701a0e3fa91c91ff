# 四子棋線上雙人對戰選案摘要

Phase 2 步驟 5 共推導 79 個候選，77 個來源由入選案例保護，2 個列入未涵蓋。下列為選案及合併去向，案例群中的獨立錯誤、操作者和時序仍保留各自案例或資料列。

## 開發順序與測試組

1. US1 先驗房、席、棋局及同步，提供已確認棋局給 US2、US3。
2. US2 沿用 US1 棋局驗續局、可控時鐘及重啟，提供原身分恢復給 US3。
3. US3 驗房內訊息、權限及與棋局共同恢復。聊天觸發到期依賴 US2 的時間與裁定前提。

F1 模式與房間等候、F2 對局棋盤與結果、F3 斷線、返回與離開、F4 房內聊天依 UI 規劃歸瀏覽器組，使用 `npm --prefix connect-four/frontend run test:e2e`。其中 F2 的回應次序還可由 `npm --prefix connect-four/frontend test` 補強，前提是有證據支持可觀察的公開前端入口。

B1 房間准入與準備、B2 行棋及結果、B3 同步、離開與續局、B4 房內訊息依 OpenAPI 歸後端組，與 D1 房間、席位與操作結果、D2 棋局、落子與裁定、D3 最後在線與重連期限、D4 訊息恢復及排序共用 `mvn -f connect-four/backend/pom.xml verify`。D1～D3 直接選用已宣告的公開 Store 操作；D4 依 B4 GET/POST 和重啟觀測保存與序號。採用真 MySQL 8.4、JUnit 5、Spring Boot Test 和 Testcontainers。HTTP 保護傳輸、接線、身分、錯誤格式；Store 保護交易回讀與命令效果；UI 保護呈現、操作與實際同步時間。依據為 plan 的系統介面盤點，以及研究第 3、4 節。

## 入選與合併去向

- C01 — 建房與原收據。
- C02 — 入房與原席重播。
- C03 — 等候房滿。
- C04, C10 — 無效房碼，含關房後舊碼。
- C05 — 最後一席競爭。
- C06, C73 — 重用操作 ID 的請求衝突。
- C07 — 單席準備不開局。
- C08 — 同時準備只開一局。
- C09, C78 — 等候離房清準備、釋位及舊身分隔離。
- C11, C21 — US1 驗收旅程，七手直連四。
- C12 — 重力、手數與輪替。
- C13 — 拒絕錯誤玩家。
- C14 — 拒絕錯誤手數；另驗錯誤棋局。
- C15 — 滿欄拒絕。
- C16 — 欄位上下界。
- C17 — 終局後落子不改保存狀態。
- C18, C72 — 同一手重送與原棋步收據。
- C19 — 同一回合兩個操作各自競爭。
- C20, C22, C23 — 連四方向，橫與兩個斜向資料列。
- C24, C25 — 滿盤無連四才判和局；第 42 手連四優先另案。
- C26, C77 — 晚到及異房回應，保留新版盤面。
- C27 — 兩頁確認後 2 秒同步門檻。
- C28, C29 — 同機雙人及人機模式，各用原生畫面。
- C30 — 線上棋盤視覺與鍵盤操作。
- C31 — 各受保護端點獨立拒絕房外操作者。
- C32, C33 — 進行中認輸、重送；暫停時合資格席位離開亦認輸。
- C34, C60 — 終局後離開仍維持原裁定。
- C35, C36, C37 — 5 秒前可下，恰到與越界後鎖盤；在線方與原暫離的當前玩家分列。
- C38, C62 — US2 驗收旅程，原分頁重整、等待、續局及逾時分支。
- C39 — 重啟保留房間、棋局及期限，房碼不能接管。
- C40, C47, C51, C52, C59 — 到期同步只讀資格、裁定及不續期。
- C41, C42, C48, C53 — 到期落子依操作者與對手狀態分列，檢查拒絕後的保存。
- C43, C44, C49, C54 — 到期離房依操作者與對手狀態分列，檢查先裁定和不當認輸。
- C45, C46, C50, C55 — 到期訊息依操作者與對手狀態分列，查無寫入或具資格者可聊天。
- C56, C57 — 一次定時評估的持久化，依在線、仍可返回及均過期分列。
- C58, C79 — 對局中落子、訊息及收據重播均不更新在線時間。
- C61 — 認輸先於最後一手時凍結原盤。
- C63 — US3 驗收旅程，雙頁收送、重整、房外無資料。
- C64 — 合法訊息與棋局隔離、序號及原文。
- C65, C66 — 空白拒絕；碼位 99/100/101 邊界與既有順序。
- C67 — B4 房外讀寫拒絕分別取證。
- C68 — B4 讀取不改在線與棋局。
- C69 — 純文字在畫面保持原樣。
- C70 — 訊息競爭、重送和遺失回應後的原收據。
- C71 — 跨 US2/US3 重啟保存訊息與盤面。
- C76 — D1/D2 公開資料存取與重讀。

## 合約與入口選擇

- FR-005 的拒絕保護盤面與手數。OpenAPI 總則第 11 行和 moves 的說明明定，達 30 秒的獨立裁定須在回應前完成並保存，即使命令被拒。期限由最後一次已確認同步起算。固定 A 的最後在線為 2026-12-13 00:00:00 UTC，在 A 恰到期時分別安排 B 的最後在線為 00:00:29（在線）、00:00:10（仍可回來）、00:00:00（也到期），以同一盤面及本來合法的動作比對。落子的發起席必須正好是當前玩家，並使用該局識別與當前手數，避免被不相干的條件遮蔽。
- C41/C42/C48/C53 逐案保留 B2 HTTP，並選 D2/D3 的 `OnlineRoomStore.play` 作直接交易邊界，傳入原座位 tokenHash、有效手數與固定 Instant。C43/C44/C49/C54 保留 B3 HTTP，另選 `OnlineRoomStore.leave` 與固定 Clock。直接組合 Store 與隔離資料庫，從建立前提到目標命令首讀全程不啟動 HTTP context。命令返回或拋出拒絕後，先查 `savedGame`、`moves`、`members` 再進任何會重判或續期的操作。C41 和 C42 固定相反輪次，分別辨識身份過期與仍有資格卻不可再下。C43 是過期席的拒絕，C44 是勝方離房且維持 timeout，C49 是對方仍可回來但尚未在線時，依暫停狀態接受仍有資格者離房並判認輸。Store 寫入效果及 auth/HTTP 接線待建成時分別核對。
- C40/C47/C51/C52/C59 同樣保留 B3 並選 `OnlineRoomStore.sync` 直接觀測，使用原身分與固定 Clock。A 到期同步、B 在期限前才返回、雙席均到期同步各有不同資格與效果。C56/C57 只執行一次 `OnlineRoomStore.assessRooms`，首讀辨識該次評估的持久化。排程、兩頁自動同步與其他到期命令可能另行完成裁定。非目標命令全程停送；直接 Store 路徑沒有 online 排程，HTTP 路徑是否能隔離排程仍待查。
- `OnlineRoomService.play/leave/sync` 有 authorization 宣告，完整接線及排程隔離未有證據。領域 `OnlineRoom.play/resign/evaluate/checkIn` 可補強計算，但無法驗原身分、收據與已提交效果。`addMove`、`createGame` 只保護低階存取。`savedGame`、`members`、`moves` 已有 SELECT 實作摘錄，僅用來取證。`assessRooms` 可改同一終局，不能代行原玩家的動作；POST sync 可裁定及續期，不能當成命令拒絕後的唯讀檢查。GET messages 只查訊息，其會籍限制仍依合約，無法取代棋局及在線時間證據。
- C45/C46/C50/C55 保留 B4 HTTP，首讀分別透過 Store 觀察裁定、棋步和在線時間，以具資格者的 GET messages 查訊息。雙席都到期時，若無法透過具資格席查該訊息，保留拒絕及裁定，並註明缺直接具名的唯讀訊息存取。現有宣告沒有具同效果的公開聊天寫入方法。HTTP context 使用 online 設定，研究未證實可以停排程或辨認寫入者；固定 Clock 本身也無法排除排程搶先裁定。這些 HTTP 案保護接線、回應、合法訊息或拒絕與可讀終態，對每個到期命令的寫入歸因保留驗證缺口。落子、離房與同步透過直接 Store 另保護可歸因的交易效果，聊天待有排程控制或寫入來源證據再確認歸因。
- C60/C61 保留兩種實際可安排的順序，以前一命令完成提交或回應作下一操作的界點。C05/C08/C18/C19/C70/C73 保留同時提交，只斷言勝出數、唯一效果及重播，不從同時開始推定處理順序。

## 資料、環境與量測

- 隔離 MySQL 每案從空資料開始，重啟案例讓同案內的 HTTP 服務重連同一資料庫。門檻案自 2026-12-13 00:00:00 UTC 控時，達邊界即生效。首手以可控來源設定，UI 旅程依實際回傳先手操作。受控時鐘注入的實際接線需在服務完成後驗證。
- 「小明等候房」由 C01 建房後可用。「小明小華雙席」由 C02 加入後可用。「雙席空盤」由 C07/C08 準備後可用。「已確認一手」由 C12 的落子能力建立，再於 US2 加上分別保存的最後確認時間。「兩則已確認訊息」在 C64/C70 的 B4 能力可建立後供聊天恢復。每組在自身已驗的公開入口建立資料，實際 UUID、房碼與座位沿用成功回應。
- SC-001 對應 C11；SC-002 及 NFR-001 只在真雙頁 C27 量測，取 4 局各前三手，共 12 次，從請求者確認成功起算至對手顯示該手與新回合，每次不超過 2 秒。SC-003 對應 C18；SC-004 對應 C38/C39/C62/C71；SC-005 對應 C63/C67。FR-001～FR-018 及三個故事各情境由上列候選對應保護。瀏覽器組負責畫面、重整與延遲；各命令的原收據、精確時間門檻和儲存狀態由後端組取證，兩組各自保留獨有觀測。
- 直接 Store 與後端公開操作是規劃入口。原有 AI 策略細節和未宣告的前端匯出入口無法由現有資料驗證。C77 於瀏覽器控制回應交付，待真接線時驗證可按順序放行。計畫範圍沿用規格排除技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管與歷史清單。

## 未涵蓋的候選

- C74 — 儲存與重播仍有入選案例。受控交易中斷要有可指定在棋步或訊息變更之後、連同收據提交之前失敗的公開控制，否則無法證明無部分提交。
- C75 — 已入選 C56/C57 保護正常評估的保存與唯一裁定。受控失敗及重試缺少可指定評估交易中斷時點的控制，故無法單獨證明失敗後沿用原在線時間。


C01 新訪客小明、無房；以暱稱建房；回 201、新房碼和第一席，重送同一請求保留同房同席同收據；FR-001/016、B1 合約；F1 建房、POST /api/online/rooms、OnlineRoomService.create、OnlineRoomStore.registerRoom（createRoom 僅建置資料）。
C02 小明等候；小華以產生的房碼加入；兩個不同席，同一加入重送回小華原席及原收據；FR-001/002/016、US1-1；F1 加入、POST /api/online/rooms/join、OnlineRoomService.join、OnlineRoomStore.joinRoom。
C03 已兩席的等候房；小美持正確房碼加入；409 ROOM_FULL，不新增成員；FR-002、US1-2、B1 合約；F1 加入、POST /api/online/rooms/join、OnlineRoomService.join、OnlineRoomStore.joinRoom。
C04 房碼格式合法但不存在，或來自已關閉房；小美加入；兩種都 404 ROOM_NOT_FOUND，UI 顯示房碼無效；FR-002/007、US1-2；F1 加入、POST /api/online/rooms/join、OnlineRoomService.join、OnlineRoomStore.joinRoom。
C05 房只剩一空席；小華和小美持各自憑證同時加入；僅一位取得空席，另一位房滿，唯讀確認兩席；FR-002/016、D1；POST /api/online/rooms/join、OnlineRoomService.join、OnlineRoomStore.joinRoom，members 唯讀。
C06 同一加入已成功；用同憑證與 ID 改暱稱、目標房或操作類型；409 OPERATION_CONFLICT，原席與新目標房不變；FR-016、合約總則、D1 收據；POST join/ready、Service 對應命令、Store 對應收據命令。
C07 兩人等候且無人準備；小明準備並重送；只有小明準備且 game 為空；FR-003/016、B1；F1 準備、POST ready、OnlineRoomService.ready、OnlineRoomStore.ready，members/savedGame 唯讀。
C08 兩人已加入；雙方準備交錯，第二份確認請求重送；恰一局空盤、同先手同 game.id；FR-003/016、US1-3；F1 準備、POST ready、OnlineRoomService.ready、OnlineRoomStore.ready，savedGame 唯讀；createGame 僅低階建置。
C09 已準備兩人等待的可達前提為一人已準備、另一人尚未準備；任一方離開，重送後才由小美加入；空席可補、留下的準備被清除，重送不影響新席；FR-007/016、US1-7；F1/F3 離開與加入、POST leave/join、Service.leave、Store.leave（members 首讀）。
C10 只剩一位等候成員；離開再用舊房碼加入；房已關閉且舊碼失效；FR-007/016、US1-7；F1/F3、POST leave/join、Service.leave、Store.leave。
C11 兩獨立頁尚未進房；小明建房、小華加入、雙方準備、依先手交替選欄 1,2,1,2,1,2,1；兩頁同房同局、各自座位不同、同盤同勝方，勝後全欄停用；US1 Independent Test、SC-001；F1→F2 原生操作，串接 B1/B2/B3。
C12 空盤由先手開始；第 1 手第 1 欄、次手同欄；棋子分別位於列 1 和 2、手數逐次加一、輪替一次每手；FR-004/005、US1-4；F2 欄位、POST moves、Service.play、Store.play、OnlineRoom.play，moves/savedGame 唯讀。
C13 空盤輪到先手；另一位送第 1 手第 1 欄；409 WRONG_TURN，未新增棋步、結果不變；FR-005、US1-5；POST moves、Service.play、Store.play、OnlineRoom.play，savedGame 唯讀。
C14 已下兩手且輪到請求者；同一正確棋局送第 1 手，另以曾未屬此房的 gameId 送正確手數；各自 409 STALE_TURN，盤面、手數及結果不變；FR-005、US1-5、B2；POST moves、Service.play、Store.play；領域 play 無跨棋局驗證。
C15 第 3 欄合法交替疊滿六顆；當前玩家下第 7 手第 3 欄；409 COLUMN_FULL，保存盤面與結果不變；FR-005、US1-5；POST moves、Service.play、Store.play、OnlineRoom.play，F2 滿欄停用可觀測。
C16 合法當前玩家及手數；送第 0 欄、第 8 欄，並比對第 1 與第 7 欄的合法邊界；越界 400 INVALID_COLUMN 且盤、手數與結果不變；FR-005、US1-5、B2；POST moves、Service.play、Store.play、OnlineRoom.play。
C17 已七手直連四，兩席在線；下一位送新 ID 的第 8 手；409 GAME_FINISHED，保存原盤、原手數及勝方；FR-005/006/016、US1-5；POST moves、Service.play、Store.play、OnlineRoom.play，savedGame 唯讀。
C18 進行中第 1 手；同一人同時送兩次同 ID 同欄同手數；同收據、只增加 1 顆且只換手一次；FR-016、SC-003；POST moves、Service.play、Store.play（moves/savedGame 首讀）。
C19 進行中當前手；同一合法玩家以不同 ID 向兩欄同時送同手數；只確認一手，另一請求拒絕，盤面只出現勝出欄位；FR-005/016、D2；POST moves、Service.play、Store.play（moves 首讀）。
C20 首手可控；以欄序 1,1,2,2,3,3,4 落子；第 7 手橫連四判先手勝；FR-006、US1-6；POST moves、Service.play、Store.play、OnlineRoom.play，F2 結果。
C21 首手可控；依序下 1,2,1,2,1,2,1；第 7 手立即直連四、同一結果鎖盤；FR-006、US1-6、SC-001；F2 及 POST moves、Service.play、Store.play、OnlineRoom.play。
C22 首手可控；依序下 5,5,5,4,4,6,6,6,3,1,2,1,6；第 13 手形成上升斜線，先手勝；FR-006、US1-6；POST moves、Service.play、Store.play、OnlineRoom.play。
C23 首手可控；依序下 4,4,4,1,6,3,3,3,7,5,3,2,5；第 13 手形成下降斜線，先手勝；FR-006、US1-6；POST moves、Service.play、Store.play、OnlineRoom.play。
C24 已依欄序 4,7,7,5,1,7,6,1,6,4,4,6,1,5,6,7,7,6,1,7,6,1,1,4,5,5,5,4,2,3,2,5,3,3,3,2,3,4,2,2,3 填 41 格；第 42 手下第 2 欄；滿盤無連四、draw 且無勝方；FR-006、US1-6；POST moves、Service.play、Store.play、OnlineRoom.play，F2 和局。
C25 已依欄序 1,3,3,1,5,5,6,4,4,3,5,4,2,5,1,6,4,1,1,1,4,7,2,6,3,7,3,2,6,5,6,6,3,2,5,7,7,7,7,2,4 填 41 格；第 42 手下第 2 欄；滿盤同時連四，connect_four、後手勝；FR-006、US1-6；POST moves、Service.play、Store.play、OnlineRoom.play。
C26 同房回應已到 revision 9；再交付 revision 8 並另驗不同房的回應；畫面保留新版棋盤、手數、回合及欄位權限；FR-004、US1-4、UI §3.4/5；F2 畫面、同步與命令回應接收路徑，無已具名的前端模組入口。
C27 兩頁前景同機連線且無附加延遲；確認一手成功後量至對手呈現該手與新回合；每次都在 2 秒內；NFR-001、SC-002；F2 雙頁、POST moves/sync。
C28 模式選單；進入同機雙人並各下一手；同機紅黃輪替仍可用；FR-017、US1-8；F1 選單→同機棋盤。
C29 模式選單；進入人機並下一手；電腦行棋期間停用輸入並完成其回合；FR-017、US1-8；F1 選單→人機棋盤。
C30 兩位玩家已開局；觀察雙色席位和棋盤、用鍵盤選欄；深藍、紅黃、系統無襯線及可聚焦欄位；FR-018、US1-8、UI §2；F1/F2。
C31 同房有合法席位及房外憑證；房外人嘗試 ready/moves/leave/sync；拒絕、無房內快照、狀態不變；FR-011/016、各合約；對應 POST、Service/Store 命令供各自層級驗證。
C32 對局至少一手，兩席在線；一人確認離開再重送；對手獲勝、棋步不變，重送回原收據與空 room；FR-008/016、US2-1；F3、POST leave、Service.leave、Store.leave，savedGame 唯讀；OnlineRoom.resign 僅領域。
C33 已因 5 秒未確認而暫停，離開者仍在 30 秒期限內；離線席據原憑證直接離開；判認輸給另一席、棋步不變、且離開不當作同步；FR-008/010、B3 leave；POST leave、Service.leave、Store.leave，savedGame/members 唯讀；OnlineRoom.resign 無期限與交易。
C34 已連四終局；仍具會籍者以新操作 ID 離開；離開生效、原終局與勝方不變，重送仍原收據；FR-008/016、B3 leave；POST leave、Service.leave、Store.leave，members/savedGame 唯讀。
C35 輪到在線席；對手離最後確認為 4.999999 秒；在線席送合法落子；仍可行棋；FR-005/009、D3；F2、POST moves、Service.play、Store.play；OnlineRoom.away 僅時間判斷，members/savedGame 唯讀。
C36 輪到在線席；對手離最後確認恰 5 秒或 5.000001 秒；在線席送合法落子；409 GAME_PAUSED、盤面與手數不增；FR-009、US2-2；F3 等待、POST moves、Service.play、Store.play；sync/assessRooms/OnlineRoom.evaluate 可得暫離，非拒絕該命令。
C37 輪到剛暫離且未到期的席；原憑證在 5 秒後直接下合法的一手；盤棋不增加、命令不當成回房；FR-009/010；POST moves、Service.play、Store.play，members/savedGame 唯讀；sync 是真正確認在線。
C38 B 在線、A 已暫離但 29.999999 秒；A 用原分頁先隔離、再重整同步；原席原盤原回合恢復，B 可見相同變化；FR-009–011/015、US2 Independent Test、SC-004；F3→POST sync、Service.sync、Store.sync；OnlineRoom.checkIn 僅領域。
C39 有已確認落子，A 離線而 B 續期；關閉並重啟同一隔離資料庫上的 HTTP 服務，A 在期限內以原憑證同步；房間、席、棋步、輪替及結果保存，房碼不能接管；FR-011/015、US2-3、SC-004；F3、POST sync/join、Service.sync、Store.sync（savedGame 與 members 先唯讀）。
C40 A 到期、B 在線；T=30 秒 A 原憑證 POST sync，另試剛越界；確定 timeout、B 勝，A 可讀但不續期與行棋；FR-010、US2-4、B3 sync；F3、POST sync、Service.sync、Store.sync；assessRooms 另可寫終局，OnlineRoom.checkIn 僅領域，members/savedGame 首讀。
C41 A 到期、B 在線輪到 A；A 在 30 秒提交本來合法的落子；拒絕、棋步不增、HTTP 回應前持久化 B 的 timeout 勝，A 未續期；FR-005/010/016、OpenAPI 總則及 moves；POST moves、Service.play、Store.play；sync/assessRooms 競寫，savedGame/members 首讀，OnlineRoom.play 無逾期與提交證據。
C42 A 到期、B 在線且輪到 B；B 在邊界送合法落子；拒絕、盤面不變，回應前已保存 B 的 timeout 勝；FR-005/010/016、OpenAPI moves；POST moves、Service.play、Store.play；sync/assessRooms 競寫，savedGame/members 首讀。
C43 A 到期、B 在線；A 在 30 秒送新離開；拒絕、席位與時間未因離開變更，先保存 B 的 timeout 勝；FR-008/010/016、OpenAPI leave；POST leave、Service.leave、Store.leave；sync/assessRooms 競寫，savedGame/members 首讀。
C44 A 到期、B 在線；B 在同一邊界用原身分主動離開；回應前保存 B 的 timeout 勝，離開不能反轉為 A 因 B 認輸而獲勝；FR-008/010/016、OpenAPI leave；POST leave、Service.leave、Store.leave；sync/assessRooms 競寫，savedGame/members 首讀；OnlineRoom.resign 非同效果。
C45 A 到期、B 在線；A 在 30 秒傳 1 個合法字；403 RECONNECT_EXPIRED，無新訊息、未續期，保存 B 的 timeout 勝；FR-010/012/016、OpenAPI messages/總則；POST messages、F4 傳送、savedGame/members 與 GET messages 取證；sync/assessRooms 競寫，無已宣告同效訊息寫入方法。
C46 A 到期、B 在線；B 在同一邊界送合法訊息；保存既定裁定且未更新 B 上次在線，合法在房身分可於終局聊天；FR-010/012、spec 入房前提、OpenAPI messages；F4/POST messages，GET messages、savedGame/members 觀測；sync/assessRooms 競寫。
C47 A 到期且 B 暫離、但 B 仍在期限內；A 用原身分同步；維持等待，A 不續期；FR-010、US2-4；F3、POST sync、Service.sync、Store.sync；assessRooms 可評估，members/savedGame 首讀。
C48 A 到期且 B 已暫離但未到期；B 提交符合輪次和手數的落子；保持等待、無棋步、B 未被視為返回，之後可獨立測試同步返回；FR-005/009/010、OpenAPI moves；POST moves、Service.play、Store.play；sync 是另一次寫入，assessRooms 競寫，members/savedGame 首讀。
C49 A 到期且 B 已暫離但未到期；仍具資格的 B 不同步而送 leave；按暫停對局主動離開判認輸，保留原棋步；FR-008/010、OpenAPI leave；POST leave、Service.leave、Store.leave；sync 可改成 timeout，assessRooms 不確認 B 在線，savedGame/members 首讀。
C50 A 到期且 B 暫離但仍有期限；B 在期限前送合法訊息；B 沒有返回，已確認棋步不變、維持等待；FR-009/010/012、OpenAPI messages；F4/POST messages、GET messages、members/savedGame，sync 可改成 timeout。
C51 A 到期且 B 離線仍有期限；B 用原憑證同步；B 恢復在線並獲 timeout 勝，終局唯一；FR-010、US2-4；F3、POST sync、Service.sync、Store.sync；OnlineRoom.checkIn 僅領域，assessRooms 無法替 B 確認在線，savedGame/members 首讀。
C52 A 到期而 B 剛從仍可返回跨到恰好 30 秒；第一個請求由任一原席 POST sync；保存 void、勝方空、原盤不變、無任何續期；FR-010/016、US2-4；F3、POST sync、Service.sync、Store.sync；assessRooms 競寫，members/savedGame 首讀。
C53 雙席剛都到期、原輪次玩家持原憑證；首次有效命令為合法欄位手數的落子；拒絕但回應前保存 void、棋步不增、不續期；FR-005/010/016、OpenAPI 總則；POST moves、Service.play、Store.play；sync/assessRooms 競寫，members/savedGame 首讀。
C54 雙席剛都到期；首次命令為原席 leave；拒絕但回應前保存 void，無認輸勝方、無續期；FR-008/010/016、OpenAPI 總則；POST leave、Service.leave、Store.leave；sync/assessRooms 競寫，members/savedGame 首讀。
C55 雙席剛都到期；首次命令為原席送合法訊息；拒絕但保存 void、不新增訊息、不續期；FR-010/012/016、OpenAPI 總則；POST messages；sync/assessRooms 競寫，members/savedGame 首讀，GET messages 只讀訊息且受會籍規則。
C56 A 恰 30 秒而 B 仍在線；不啟動 HTTP，以固定時鐘執行一次房間評估；提交 timeout(B)，在線時間及棋步不變；FR-010、plan B3、research §3；OnlineRoomStore.assessRooms，members/savedGame 唯讀；排程、sync 及到期命令同樣可寫終局。
C57 A 到期、B 暫離未到期，之後 B 也剛到期；兩個時點分別評估；第一時點不裁定、第二時點提交 void，重跑不改；FR-010/016、plan B3；OnlineRoomStore.assessRooms，savedGame/members 唯讀；OnlineRoom.evaluate 驗領域分支，sync 和命令可能另寫。
C58 雙席在 5 秒內，一次成功落子已被確認；重送落子或發訊息在原時間基準下執行；收據或訊息可成立，最後在線不更動；FR-010/016、D3；POST moves/messages、Service.play、Store.play；members 唯讀，sync 會續期。
C59 原結果已提交為 timeout 或 void；讓時鐘再進並由到期身分重複同步；期限、棋步、結果、勝方保留；FR-010/016；F3、POST sync、Service.sync、Store.sync；members/savedGame 唯讀，assessRooms 可能讀寫。
C60 最終獲勝棋步與主動離開均原合法、雙席在線；使最後一手先提交，再以仍具資格者離開；保留連四與第 7 手、離房不改判；FR-006/008/016、B2/B3；POST moves/leave、Service.play/leave、Store.play/leave；savedGame 首讀。
C61 同樣的最後一步與認輸前提；由將落子的那位先主動離開，再延遲交付其已送出的落子；保存對手認輸勝、遲到落子不能加棋或改判；FR-005/008/016；POST leave/moves、Service/Store 對應操作；savedGame/moves 首讀。
C62 對手在 30 秒期限前可重連、已有已確認一步；兩頁演練斷線、等待、續局與獨立逾時分支；可見盤面回合保持、回到原位或看到相符勝負/作廢；US2 Independent Test、FR-008–011、SC-004；F3 與 F2、POST sync/leave/moves。
C63 兩席與一個無權頁面、已有一手；兩席依序送「先手」和「輪你」，原頁重整且房外頁要求讀寫；同順序暱稱原文、板與輪替不變、房外零訊息；US3 Independent Test、FR-012/013/015、SC-005；F4→F3、POST/GET messages、POST sync。
C64 房內合法席、棋局已有一步；送一則訊息；GET 讀回一次加號遞增的序號與暱稱原文，盤面與回合不變；FR-012/014/015、B4/D4；POST/GET messages、F4，savedGame/moves 唯讀棋盤取證。
C65 合法會籍且已有一則；各送兩個空格及 101 個「好」；分別 400 MESSAGE_BLANK、MESSAGE_TOO_LONG，原序列不變；FR-013、US3-2；F4、POST messages，GET messages 唯讀。
C66 兩個合法席，一席發送由 99、100 個補充平面碼位「😀」組成的各一則，另送 101 個；99 及 100 依序接受並保留字串，101 拒絕；FR-013、規格 Assumptions、B4；F4、POST/GET messages。
C67 房外只有房碼且房內已有訊息；分別 GET messages 和 POST messages（合法文字）；各 403 ROOM_FORBIDDEN、無訊息外洩，成員 GET 確認原清單；FR-013/016、US3-2、SC-005；B4 GET/POST、F4。
C68 對局中或終局的原席可讀；GET messages 後唯讀成員與存檔；訊息按原順序回傳且未刷新最後在線、未動棋局；FR-010/012/015、GET 合約；GET messages，members/savedGame 唯讀；sync 非唯讀。
C69 合法成員送本來會被當成標記的 <b>將軍</b>；對手在畫面讀到完整原字串且以文字呈現；FR-014、US3-3；F4 聊天與 POST/GET messages。
C70 兩席同時送不同訊息，每則操作 ID 固定且其中一則重送；確認兩個不同的遞增序號、兩讀者同順序，重送取得原收據而無第三則；FR-012/015/016、D4；POST/GET messages、F4。
C71 原房已確認兩則訊息、一步棋、仍可重連、最後時間各自保存；重啟服務後 B4 讀再由原頁恢復；順序、暱稱、原文字、棋步、原座位一致；FR-011/015、SC-004；GET messages（先）、POST sync（後）、F3/F4，members/savedGame 唯讀。
C72 原出手或發訊息已提交但客戶端未接到回應，之後有更新操作；原憑證以原 ID 重送；原收據為原棋步或序號，room 為當前快照，無重播副作用；FR-015/016、OpenAPI 總則；POST moves/messages、Store.play、GET messages/savedGame 取證。
C73 兩個異房准入交易用同憑證、同操作 ID 與不同目標；同時提交；只有一個收據與效應成功，另一房不殘留席位；FR-016、D1 收據；POST join、Service.join、Store.joinRoom，members 兩房唯讀。
C76 資料存取新環境可建立房及席；以公開低階方法建房、加第二席、建局與寫一步，分別查成員和棋步；重複有效席位/手數不新增資料，同房局唯一；D1/D2、FR-002/003/005/015；OnlineRoomStore.createRoom/addMember/createGame/addMove/members/moves/savedGame，僅測存取約束。
C77 兩席都在線、B 是當前玩家，A 的成功同步回應被延遲；先讓 B 同步及落子，再交付 A 的低 revision 舊回應；A 畫面不回退；FR-004、US1-4、UI §5；F2 真雙頁、POST sync/moves，需可控回應交付。
C78 原持有人因離開已無有效席位，等候房讓小美補入；原持有人持憑證嘗試讀訊息/同步；拒絕且無資料、舊命令重送不再釋出新席；FR-007/011/013/016；GET messages、POST sync/leave、Store.leave、members 唯讀。
C79 預設合法首次成功發訊息且 A/B 都尚在線；兩人都停止同步，以恰距 A 最後同步 5 或 30 秒的時點觀察；仍以原最後同步時間進入暫停或裁定；FR-009/010，FR-012；POST messages、members 先唯讀，另用 Store.assessRooms 評估；不以後續 sync 取首次證據。
