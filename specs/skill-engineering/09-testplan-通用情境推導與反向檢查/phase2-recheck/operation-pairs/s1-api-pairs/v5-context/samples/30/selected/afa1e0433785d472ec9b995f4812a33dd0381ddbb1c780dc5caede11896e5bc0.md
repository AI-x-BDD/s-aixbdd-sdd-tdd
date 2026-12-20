# Phase 2 步驟 5 選案

候選來源為同層 `candidates.md`。規格來源均相對專案根 `project`，以下「契約」「UI」「D1–D4」分別指 `specs/001-connect-four-online/contracts/openapi.yaml`、`ui/plan.md`、`data/data-model.dbml`（後兩者同 spec 目錄）。測試案例以候選編號定位，分案以小寫字母區分。

- **C01–C04 建房**：新憑證建房保留 HTTP 和 Store.registerRoom，首讀 members；同憑證同 ID 的重送、遺失回應、並行共用冪等斷言，改暱稱、改動作、改目標按不同衝突來源分列；空白和缺憑證分案，畫面提示另驗。依 FR-001/015/016、createRoom、契約總則、D1。Store.createRoom 只可準備資料。
- **C05–C09 加入**：一席加入、最後一席競爭、同 ID 重送與新 ID 已在房內均入選，使用 HTTP、Store.joinRoom、members。房滿、缺房、開局、終局的拒絕按契約錯誤分列；關房合併 C14，開局與終局各用可達狀態。空房碼以 HTTP 及 F1 提示驗證。依 FR-001/002/011/016、joinRoom、UI §5、D1。addMember 僅寫席位。
- **C10–C12 準備**：雙席房從第一席準備至第二席開局，固定先手兩種輸出；並行唯一開局、原收據重送、開局後新準備、房外拒絕分列。HTTP、Store.ready，members/savedGame 首讀。依 FR-003/016、markReady、D1–D2；createGame 只可直接建局。
- **C13–C15 等候離開**：準備過的房先驗釋席和清除準備，再驗小美補位。最後一席離開後用舊碼加入遭拒，合併 C06 的關房分支。重送原離開收據和房外拒絕分列；Store.leave/members 與 HTTP leave/join。依 FR-007/016、契約 leaveRoom/joinRoom、D1。
- **C16–C19 行棋**：兩手同欄驗重力及換手。保持其他行棋條件合法，分列輪次、手數／棋局、滿欄、越界、房外及未開局。相同操作重送及遺失回應共用冪等案例，不同操作競爭另驗。HTTP moves、Store.play/moves/savedGame；OnlineRoom.play 可驗規則，addMove 僅寫棋步。依 FR-004/005/016、SC-003、playMove、D2。
- **C20–C22 終局**：保留終局後的新落子及連四手與認輸各個先提交的順序，首讀 savedGame；同時起跑只驗唯一且合法終局。七手直連四合併 C21 的雙頁旅程與 C22 直向資料，無額外同層直向分案。橫、兩斜向按方向參數化，滿盤和局及第 42 手連四優先各自分案。依 FR-005/006/008/016、SC-001、moves/leave、D2、F2。
- **C23–C26 顯示**：同房亂序和另一房快照分案，F2 從對應回應到畫面觀測。真服務雙頁確認一手於 2 秒內更新。F1 同機、人機分案；F2 驗深藍、紅黃及字族。依 FR-004/017/018、NFR-001、SC-002、UI §2–5。前端匯出宣告待證。
- **C27–C30 暫停與返回**：B 在線，A 距最後在線 4.999／5／5.001 秒，驗 B 合法落子及同步快照；A 在 29.999 秒返回，B 在線或暫離分案。選 Store.play/sync、members/savedGame/moves 及真 HTTP／F3。重整與同庫重啟分別驗證，房外 sync 與 join 各自拒絕，後者沿用 C06 的已開局驗證。依 FR-009/010/011/015/016、SC-004、moves/sync、D3。
- **C31–C34 同步到期**：以原憑證驗 A 到期／B 在線時兩種發起者；A 到期／B 暫離時 A 來訪維持等候、B 回來勝出；錯開或同時雙到期作廢。以 Store.sync 作獨立寫入者，members/savedGame 首讀，保留 HTTP sync 對外資格、回應及狀態。依 FR-010、契約總則/sync、D3。
- **C35–C38 落子到期**：輪到發起者且棋局、手數、欄位合法。A 到期／B 在線時，A 與 B 分案並皆存 B 勝；B 暫離時角色不同分案並皆維持等候；兩人皆到期用發起者換席驗作廢。Store.play 首讀 savedGame/members/moves，另保留 HTTP 拒絕及整合可見狀態。依 FR-005/010、契約總則/moves、D2–D3。
- **C39–C44 離開**：未到期者在線或暫離仍判認輸；A 到期／B 在線時按發起者分開驗拒絕或只釋席，皆保存 B 逾時勝。B 暫離時 A 拒絕且等候，B 可離開並判 A 勝。兩人到期皆拒絕並作廢；先已裁定時維持原結果並可重播首次收據。Store.leave 首讀 savedGame/members，保留 HTTP 和 F3。依 FR-008/010/016、契約總則/leave、D2–D3。
- **C45–C46 定時評估**：沒有客戶端請求時呼叫 Store.assessRooms，分列在線對手勝、對手暫離等候、雙到期作廢。5 秒暫停保留排程對接及 UI/HTTP 結果觀測，Store 現有唯讀入口只能證明棋局及在線值；缺房況唯讀與排程事件證據，保存暫停及接線歸因列風險。交易中途故障注入待證，C46 排除可執行回滾案例並保留缺口。依 FR-009/010、plan B3、research §3、D3。
- **C47–C52 聊天**：等候、正常對局、暫停中有資格、終局共用合法文字資料；長度 1/99/100、超長、空白分案。房外三種身分的讀、寫分案，sync 額外驗無外洩。文字標記由 F4 驗字面。原操作重送、不同合法訊息並送、同 ID 改字串分列。重整合併 US3 旅程，另留同庫重啟。使用 HTTP messages 的唯讀 GET、POST、F4 及 savedGame；缺聊天 Store。依 FR-012–016、SC-004/005、契約 messages、UI §5、D4。
- **C53–C56 聊天到期**：A 到期時分開測 A 與仍有資格的 B；B 在線要求保存 B 逾時勝，B 暫離維持等候；雙到期拒絕並要求保存作廢。未到期暫離者的 GET、POST 分案驗不續期。保留 HTTP POST/GET，第一時間用 savedGame/members 比較，排程仍可能先寫裁定，因果歸屬列風險。依 FR-010/012/013、契約總則/messages、D3–D4。

期限操作以帶原角色及真庫交易的 Store 命令作分離驗證，HTTP 中仍測授權、回應和真服務接線。其他已知寫入者是 sync、play、leave、發訊及排程／assessRooms。members、moves、savedGame 與 GET messages 為唯讀觀測。Service 有命令宣告，但缺少可確認的獨立啟動接線，Controller 宣告檔沒有可用內容，領域方法沒有授權及保存效果。
