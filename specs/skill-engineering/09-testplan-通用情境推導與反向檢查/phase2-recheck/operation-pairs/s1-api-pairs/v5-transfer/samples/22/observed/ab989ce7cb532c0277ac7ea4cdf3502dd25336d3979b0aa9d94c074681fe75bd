# 四子棋線上雙人對戰選案摘要

開發順序為 US1 → US2 → US3。US2 的續局需要 US1 先建立房間、原席、準備開局及已確認棋步。US3 的聊天重整與期限案例沿用前兩者的對局、同步及授權。各故事依資料、後端、唯一雙頁旅程、前端安排。NFR-001 與 SC-002 的 2 秒門檻由 J01 直接斷言。

## 選案

- D01 C01、C02 入選。D1 商業准入與資料提交，從 registerRoom／joinRoom 取得原房、原席與收據，由 members 獨立核對席位、重送與搶位。 排除 C03（OnlineRoomStore.addMember，可讀回有效席位，但不能證明已核對房碼、授權和同操作收據）。C04（OnlineRoomStore.createRoom，可保存首席。公開簽章未帶操作識別，無法證明建房重送）。
- B01 C05、C06、C07、C08、C09 入選。B1 建房與准入 HTTP 保護真實憑證接線、系統房碼、身分、空位、無效房碼及收據語意。
- D02 C10 入選。D1／D2 直接驗證 ready 完成雙席開局交易，透過 savedGame 讀回唯一局、重送與兩種先手。 排除 C11（OnlineRoomStore.createGame，可保存所給先手。不驗準備資格、第二席觸發與收據）。
- B02 C12、C13 入選。B1 準備 HTTP 保護單席、雙席、重疊、重送及房外拒絕。
- D03 C14 入選。D1 等候房離開的交易，讀回有效席位和準備狀態，保留 HTTP 驗證房碼實際可用性。
- B03 C15 入選。B3 等候房離開、補位、關房與離開重送的端到端 HTTP 保護。
- D04 C16 入選。D2 落子交易以同房讀回證明棋步、收據、重複與終局原子性。 排除 C17（OnlineRoomStore.addMove，至多一筆同手數。不能驗座位授權、重送收據、結果同交易）。
- B04 C18、C27 入選。B2 行棋 HTTP 驗證重力、輪替、合法性、收據與不可變狀態。
- B05a C19 入選。B2 錯玩家拒絕分支，先唯讀比較棋步、盤面可重建資料與原結果。
- B05b C20、C21 入選。B2 局識別與手數過時拒絕分支，先唯讀比較棋步、盤面可重建資料與原結果。
- B05c C22 入選。B2 滿欄拒絕分支，先唯讀比較棋步、盤面可重建資料與原結果。
- B05d C23 入選。B2 欄越界拒絕分支，先唯讀比較棋步、盤面可重建資料與原結果。
- B05e C24 入選。B2 已終局拒絕分支，先唯讀比較棋步、盤面可重建資料與原結果。
- B05f C25 入選。B2 無權拒絕分支，先唯讀比較棋步、盤面可重建資料與原結果。
- B05g C26 入選。B2 未開局拒絕分支，先唯讀比較棋步、盤面可重建資料與原結果。
- B06 C28、C30、C32、C34、C36、C38 入選。B2 勝負決策保留連四方向、滿盤無連四及末手連四優先，重送終局手不得覆蓋。 排除 C29（OnlineRoom.play + snapshot，可獨立驗證直連四。無法驗證授權、終局交易或收據）。C31（OnlineRoom.play + snapshot，可獨立驗證橫連四。無法驗證授權、終局交易或收據）。C33（OnlineRoom.play + snapshot，可獨立驗證上升斜連四。無法驗證授權、終局交易或收據）。C35（OnlineRoom.play + snapshot，可獨立驗證下降斜連四。無法驗證授權、終局交易或收據）。C37（OnlineRoom.play + snapshot，可獨立驗證和局。無法驗證授權、終局交易或收據）。C39（OnlineRoom.play + snapshot，可獨立驗證滿盤連四。無法驗證授權、終局交易或收據）。
- J01 C40、C41 入選。US1 唯一 Acceptance Journey，雙頁從建房到七手直連四，同盤同先手，每手驗回合，最後鎖盤。至少一手從確認成功到對手看到新棋子與回合量測 ≤2 秒。
- F01 C42、C43 入選。F2 前端同步與輸入鎖定，保留受控晚到回應及不同房間回應。
- F02 C44、C45 入選。F1 模式選單保留同機與人機，F1／F2 線上配色字體與可操作狀態由畫面驗證。
- F03 C46 入選。F1 使用者看到房滿與無效房碼提示。
- D05 C47、C48 入選。D3 的 5 秒與 30 秒資料保護，使用原身分 Store sync 與唯讀 members，核對更新前時間、精度和未過期才續期。
- D06 C49、C50、C51、C52、C53 入選。D3 與 D2 定時評估獨立執行後直接讀保存資料，檢查 5 秒暫停輸出的限制、勝方、作廢以及原在線時間。 排除 C54（OnlineRoomService.assessRooms()／online 排程，定時鏈路為另外可寫入者。宣告沒有可證明先後及定時交易歸因的獨立控制）。C55（OnlineRoom.evaluate／away／expired，可核對領域時間判斷，沒有交易、授權和保存）。
- B07 C56、C58、C60、C62 入選。B3 合資格認輸，分開保留進行、暫停（離開者與對手離線角色互換）、重送與終局後離房。 排除 C57（OnlineRoom.resign／finish，只能檢查記憶體結果，不證明規格所需授權、期限、釋位、提交與重送）。C59（OnlineRoom.resign／finish，只能檢查記憶體結果，不證明規格所需授權、期限、釋位、提交與重送）。C61（OnlineRoom.resign／finish，只能檢查記憶體結果，不證明規格所需授權、期限、釋位、提交與重送）。C63（OnlineRoom.resign／finish，只能檢查記憶體結果，不證明規格所需授權、期限、釋位、提交與重送）。
- B08 C64、C65、C66 入選。B2 仍在線且輪到的玩家在對手滿 5 秒時被暫停攔阻，讀回原棋步及未終局。搭配 F3 顯示保護。
- B09 C67、C68、C69、C70、C71、C72 入選。B3 HTTP 同步保護到期門檻、回原座、先等候及後裁定，授權、頁面和持久化由獨立邊界互補。
- B10 C73、C74 入選。B3 重啟保留原座、已確認棋步、結果和原截止點，同一資料庫、同一憑證與時鐘。
- J02 C75 入選。US2 唯一 Acceptance Journey，雙頁先下一手，隔離分頁，重跑期限內回原座與到期分支。各分支比較原盤、回合與鎖盤。
- F04 C76 入選。F3 確認對局離房的實際操作與對手結果。
- D07 C77 入選。D4 真資料庫的訊息順序與跨重啟讀回，使用現有 HTTP 公開合約，保留資料存取直接入口缺口。
- B20 C78、C79、C85、C86 入選。B4 訊息正常、授權、編碼邊界與重送，讀取用 GET，棋步和在線用 Store 唯讀比對。
- B21a C80 入選。B4 聊天輸入分案驗證空白拒絕。
- B21b C81、C82、C83 入選。B4 聊天輸入分案驗證單一 Unicode 碼位、上限內及恰達上限接受。
- B21c C84 入選。B4 聊天輸入分案驗證超限拒絕。
- J03 C87 入選。US3 唯一 Acceptance Journey，兩房內頁依序聊天與重整，第三頁只能看到權限錯誤。核對原樣文字、順序、暱稱及棋盤。
- F05 C88 入選。F4 空白及超長提示、保留草稿與既有清單。
- U2落子x C89、C90 入選。落子｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+29，由小明發起。到期者 403 RECONNECT_EXPIRED。保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變。 排除 C91（OnlineRoomService.play，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C92（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C93（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。
- U2離開x C94、C95 入選。離開｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+29，由小明發起。到期者 403 RECONNECT_EXPIRED。保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變。 排除 C96（OnlineRoomService.leave，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C97（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C98（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。
- U2同步x C99、C100 入選。同步｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+29，由小明發起。回應可讀，canAct=false，原確認時間不變。保存 timeout、小華勝，原棋步不變。 排除 C101（OnlineRoomService.sync，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C102（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C103（OnlineRoom.checkIn／evaluate，可核對領域快照。無真憑證、無已提交結果與保存的期限）。
- U3訊息x C104 入選。訊息｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+29，由小明發起。403 RECONNECT_EXPIRED，清單原樣。保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變。 排除 C105（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C106（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。
- U2落子o C107、C108 入選。落子｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+29，由小華發起。409 GAME_FINISHED。保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變。 排除 C109（OnlineRoomService.play，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C110（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C111（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。
- U2離開o C112、C113 入選。離開｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+29，由小華發起。合資格離房成功且保留已達成的 timeout。保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變。 排除 C114（OnlineRoomService.leave，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C115（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C116（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。
- U2同步o C117、C118 入選。同步｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+29，由小華發起。回傳新快照。到期席時間不變，僅未到期的訪客可更新。保存 timeout、小華勝，原棋步不變。 排除 C119（OnlineRoomService.sync，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C120（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C121（OnlineRoom.checkIn／evaluate，可核對領域快照。無真憑證、無已提交結果與保存的期限）。
- U3訊息o C122 入選。訊息｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+29，由小華發起。合資格原席訊息新增一筆，最後在線時間不變。保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變。 排除 C123（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C124（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。
- U2落子w C125、C126 入選。落子｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+10，由小明發起。到期者 403 RECONNECT_EXPIRED。保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變。 排除 C127（OnlineRoomService.play，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C128（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C129（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。C130（OnlineRoomStore.members(roomId) + OnlineRoomStore.savedGame(roomId)，可證時間與棋局未被改寫。唯讀結果不足以斷言已提交的 paused 狀態）。
- U2離開w C131、C132 入選。離開｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+10，由小明發起。到期者 403 RECONNECT_EXPIRED。保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變。 排除 C133（OnlineRoomService.leave，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C134（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C135（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。C136（OnlineRoomStore.members(roomId) + OnlineRoomStore.savedGame(roomId)，可證時間與棋局未被改寫。唯讀結果不足以斷言已提交的 paused 狀態）。
- U2同步w C137、C138 入選。同步｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+10，由小明發起。回應可讀，canAct=false，原確認時間不變。保存 in_progress、繼續等候，原棋步不變。 排除 C139（OnlineRoomService.sync，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C140（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C141（OnlineRoom.checkIn／evaluate，可核對領域快照。無真憑證、無已提交結果與保存的期限）。
- U3訊息w C142 入選。訊息｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+10，由小明發起。403 RECONNECT_EXPIRED，清單原樣。保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變。 排除 C143（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C144（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。C145（OnlineRoomStore.members(roomId) + OnlineRoomStore.savedGame(roomId)，可證時間與棋局未被改寫。唯讀結果不足以斷言已提交的 paused 狀態）。
- U2落子a C146、C147 入選。落子｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+10，由小華發起。409 GAME_PAUSED。保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變。 排除 C148（OnlineRoomService.play，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C149（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C150（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。C151（OnlineRoomStore.members(roomId) + OnlineRoomStore.savedGame(roomId)，可證時間與棋局未被改寫。唯讀結果不足以斷言已提交的 paused 狀態）。
- U2離開a C152、C153 入選。離開｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+10，由小華發起。合資格離房成功且保留已達成的 timeout。保存 resignation、小明勝。小華仍在期限內，暫停中離開適用認輸，原棋步不變，未離開的席位最後在線時間不變。 排除 C154（OnlineRoomService.leave，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C155（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C156（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。C157（OnlineRoomStore.members(roomId) + OnlineRoomStore.savedGame(roomId)，可證時間與棋局未被改寫。唯讀結果不足以斷言已提交的 paused 狀態）。
- U2同步a C158、C159 入選。同步｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+10，由小華發起。回傳新快照。到期席時間不變，僅未到期的訪客可更新。保存 timeout、小華勝，原棋步不變。 排除 C160（OnlineRoomService.sync，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C161（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C162（OnlineRoom.checkIn／evaluate，可核對領域快照。無真憑證、無已提交結果與保存的期限）。
- U3訊息a C163 入選。訊息｜小明 t0 最後在線且現在 t0+30。小華最後在線 t0+10，由小華發起。合資格原席訊息新增一筆，最後在線時間不變。保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變。 排除 C164（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C165（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。C166（OnlineRoomStore.members(roomId) + OnlineRoomStore.savedGame(roomId)，可證時間與棋局未被改寫。唯讀結果不足以斷言已提交的 paused 狀態）。
- U2落子v C167、C168 入選。落子｜兩席最後在線同為 t0，現在 t0+30，由小明發起。到期者 403 RECONNECT_EXPIRED。保存 void、無勝方，原棋步不變，未離開的席位最後在線時間不變。 排除 C169（OnlineRoomService.play，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C170（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C171（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。
- U2離開v C172、C173 入選。離開｜兩席最後在線同為 t0，現在 t0+30，由小明發起。到期者 403 RECONNECT_EXPIRED。保存 void、無勝方，原棋步不變，未離開的席位最後在線時間不變。 排除 C174（OnlineRoomService.leave，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C175（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C176（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。
- U2同步v C177、C178 入選。同步｜兩席最後在線同為 t0，現在 t0+30，由小明發起。回應可讀，canAct=false，原確認時間不變。保存 void、無勝方，原棋步不變。 排除 C179（OnlineRoomService.sync，保留 authorization 的候選。現有宣告不足以證明能獨立建構、停排程及使用同交易）。C180（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C181（OnlineRoom.checkIn／evaluate，可核對領域快照。無真憑證、無已提交結果與保存的期限）。
- U3訊息v C182 入選。訊息｜兩席最後在線同為 t0，現在 t0+30，由小明發起。403 RECONNECT_EXPIRED，清單原樣。保存 void、無勝方，原棋步不變，未離開的席位最後在線時間不變。 排除 C183（OnlineRoomStore.assessRooms(Clock)，能評估時間並保存應有逾時終局。無原操作者，不能歸因目標命令或原身分返回）。C184（POST /api/online/rooms/{roomId}/sync／OnlineRoomStore.sync，同步可自行裁定並使有效原席返回，會掩蓋目標命令漏做。不能用作首次觀測）。
- U2r C185、C186 入選。同操作歷史收據與當前到期狀態分開驗證，拒絕重播不能把原效果補做。
- U3r C187 入選。B4 到期重播原成功訊息收據，不重做訊息、不續期，並檢查當前裁定歸因限制。
- U2n C188、C189、C190 入選。B2、B3 在 30 秒前及已裁定時驗證操作不續期、終局不可覆蓋。首讀用 Store 查詢。
- U3n C191、C192 入選。B4 30 秒前仍具會籍的暫離玩家可聊天且不續期，GET 也維持原時間及結果。
- R01 列入風險。部分失敗回滾屬風險，既有來源定義應保存的交易結果，未證實可公開安排指定提交中斷。 排除 C193（OnlineRoomStore.play／OnlineRoomStore.assessRooms／POST /api/online/rooms/{roomId}/messages，應回滾未提交寫入。公開能力未證實可穩定安排指定內部失敗點）。
- R02 C194、C195 入選。跨寫入競合只驗證有依據的互斥結果。HTTP 先後與寫入者若受排程影響，保留歸因限制。

## 公開邊界與驗證限制

- F1「模式與房間等候」、F2「對局棋盤與結果」、F3「斷線、返回與離開」、F4「房內聊天」沿用 plan.md 的使用者到前端介面與 UI O1–O5。Playwright Chromium 承接雙頁、控制項、提示、純文字節點與同步時間，命令為 `npm --prefix connect-four/frontend run test:e2e`。真實身分傳遞及同房畫面由旅程驗證，僅從畫面無法判明哪個後端操作保存裁定。前端受控晚到回應需等接線可測，研究沒有提供可直接呼叫的前端狀態匯出。
- B1「房間准入與準備」、B2「行棋及結果」、B3「同步、離開與續局」、B4「房內訊息」沿用前端到後端介面及 OpenAPI 對應操作。D1「房間、席位與操作結果」、D2「棋局、落子與裁定」、D3「最後在線與重連期限」、D4「訊息恢復及排序」沿用後端到 MySQL 介面及 DBML 對應群組。JUnit 5、Spring Boot Test 與 Testcontainers MySQL 使用 `mvn -f connect-four/backend/pom.xml verify`。B 組可抓真實 HTTP 授權、傳輸與錯誤接線。直接 Store 可抓公開資料交易的保存、隔離與回讀，HTTP 認證及映射需靠 B 組。D4 的研究未宣告專用 Store 命令及唯讀方法，沿用 B4 POST／GET 配合同庫重啟。
- 用隔離 MySQL 測試庫，每個案例重建空資料，只有重啟情境沿用同庫。時鐘基準 2026-12-13T00:00:00Z，固定無關寫入的時間，再推進到微秒門檻。公開回傳值決定先手角色，雙分支只在可控來源接妥後覆蓋。Store 直接入口最早在 D01–D06 所依的宣告落地與遷移完成後可用。HTTP 與畫面接線最早分別在對應 B 組、J 組時可驗。現有來源為設計及參考宣告。
- Fixture「小明的單席房」在 D01／B01 建房行為通過後可用。「小明小華等候房」在對應 join 首案後可用。「雙席空盤」在 D02／B02 開局行為通過後可用。「一手盤」在 D04／B04 落子行為通過後可用，以一方第 1 手落欄 1 建立，期限案例若需另一席有行棋資格則交換先手，再以同樣步驟建局。「一手盤與首則訊息」在 US3 D07 的送出與讀回建立後可用，首則用「先來」。分頁獨立，各案例重建原憑證及操作 ID，系統房碼與識別取自對應回應。
- 截止點須保持相同的操作者、合法輸入及行棋資格。直接 Store 命令使用同原席 tokenHash 和請求資料，以只啟動 MySQL 的環境排除排程及其他使用者。回傳後先讀 savedGame、moves 與 members，再讓任何同步或定時評估發生。期限前後的房間狀態可由原 HTTP／畫面一併驗證。members 只回有效座位，所以成功離房後只能驗原座釋出與仍可讀的另一席時間。原憑證解析、提交與命令回傳是否按宣告接線仍需實作驗證。
- B4 沒有獨立等價的公開寫入入口。GET messages 可讀原訊息且不改在線或棋局，savedGame／members 可唯讀檢查提交。online HTTP 同時可能啟用排程，注入 Clock 控制時間仍無法排除排程先寫裁定。保留 B4 HTTP 拒絕、訊息、期限與最終確認結果。訊息自身能否在回應前完成逾時裁定、以及 HTTP 命令自身的同類接線效果，須待可排除獨立排程或可證明寫入者的執行能力。第一席已過期但對手尚離線時，獨立 Store 的已存棋局仍可讀 in_progress，公開唯讀方法無法證明房間已提交 paused。
- FR-015 保存由 D01–D07、B10 及 J03 覆蓋，FR-016 跨故事以准入、準備、落子、離房、訊息各自的重送、授權、共享狀態及終局保護驗證。原同機、人機只驗既有模式可進入並運行其公開可知流程。其餘遊戲細節缺少本工作目錄的產品斷言。對戰技能、公開配對、會員、排行、再戰、單方重開、跨裝置接管及歷史清單依 spec 的 Out of Scope 排除。
