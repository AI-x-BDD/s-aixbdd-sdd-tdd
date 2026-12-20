# 四子棋測試情境候選

規格根為 `specs/001-connect-four-online/`。預期依 `spec.md` FR-001～018、NFR-001、SC-001～005；操作、錯誤與快照依 `contracts/openapi.yaml`；提交及保存依 `data/data-model.dbml`；畫面依 `ui/plan.md`。能力依 `research.md` §2～4、`plan.md` B3 及 `reference/connect-four/` 的宣告。這些是待建功能的規劃依據。

## 語意核對

- 同一合法玩家、同一可達時點送出合法形狀的指令，仍須區分命令資格及獨立裁定。FR-005 拒絕落子不改盤或手數，OpenAPI info 及 moves 明訂期限裁定要在回應前保存，即使原指令被拒。不得以整個交易回滾取消已必須生效的裁定。到期者的 sync 可讀不可續期，非 sync 一律不確認在線。完成的終局不改寫。FR-008 的仍具資格離房可在暫停時認輸，已到期者沒有該資格；已裁定後的有效離房不能改判。暫停快照可保留下一手欄位，依 RoomSnapshot 的狀態決定是否開放落子，無須指定該欄是否為空。
- 同時合法爭席允許任一人勝出。同一憑證及操作 ID 重送取原收據，變更輸入為衝突。只要求確認一次，固定順序的文字依實際排序序號。先手依控制來源，推論不採固定房主作產品規則。業務斷言可決定。錯誤檢查的多重競合以合法形狀及正確角色、手數隔離。排程隔離、可控制的提交中斷與舊回應釋放屬能力待證。

## 准入、棋局、聊天候選

| 來源與情境 | 公開操作、觀測與預期 | 選用或排除 |
| --- | --- | --- |
| FR-001、002、007、011、016，建房與房碼：未有房、1席、2席、離房補位、關房後 | F1 建房／加入、B1 POST rooms／join、Service create/join、Store registerRoom/joinRoom；新身分競爭 1 個空席只取 1 席，重送同憑證取原席，房滿 409，已關閉 404；Store members 讀有效席 | HTTP 驗真授權；Store 讀持久狀態；UI 驗文字；低階 addMember 可作資料準備但不能代替認證或收據。房碼單獨不能續局 |
| FR-003、016，第一人準備、第二人準備、同一人並送／重送、另一先手 | F1 準備、B1 ready、Service ready、Store ready；第二人前沒有 SavedGame，第二人後唯一棋局、空盤、相同先手；兩種抽籤結果各一 | Store savedGame 唯讀；createGame 跳過準備，不能證明開局資格 |
| FR-004～006、016，首／後手、手數舊值、同手並送、欄 0／1／7／8、第五／第六／第七顆、未開局、終局 | F2 欄按鈕、B2 moves、Service play、Store play、OnlineRoom.play；HTTP 回傳盤與輪次，savedGame/moves 獨立讀棋步與結果；第六顆成功，第七顆拒絕，邊界 1 和 7 可用、0 和 8 拒絕，原值不變；同一手收據與保存只一次 | Domain 適合純算盤面，不代替交易或授權；低階 addMove 不保護行棋；同步會修改在線，不當作首次唯讀 |
| FR-006、016，連四與和局 | 同一 play 候選；垂直、水平、兩斜向、末格滿盤無連四、末格同時連四，用合法欄序列及確定先手；完賽後其他指令不能覆蓋 | 合併同一勝負規則的方向資料。和局及最後一格連四優先有各自可區分效果 |
| FR-004、NFR-001、SC-002，對手看見新盤、舊版晚到 | F2 兩頁，B2 moves 回應成功作時點，B3 sync 回應帶 revision；先放 revision 9 的新盤，再放 revision 8 的舊盤，確認盤面、手數、回合未退 | 保留真雙頁；若無法確定回應釋放順序，不用終值冒稱驗證了時序；2 秒是單次可斷言 |
| FR-012～016、SC-005，合法聊天室、空白、99/100/101 Unicode 碼位、標記字面、同操作重送、訪客讀寫 | F4 輸入及讀清單；B4 POST/GET messages；同房與房外分別讀取，GET 無續期或裁定；保存原字面與序號，拒絕前後清單一致；兩指令以新 ID 屬獨立訊息 | GET 與 sync 快照可讀訊息，但 sync 會改在線；研究未證實等價的 Store/chat Service 公開寫入口。重啟以同庫 HTTP GET、sync 驗恢復 |

## 時間與競合候選

共同起點 T0=`2026-12-13T00:00:00Z`。小明紅先手、小華黃。讓目標的合法角色在測前處於應有回合。預先留下 1、2 手，可選小華或小明的回合。以下兩人的最後在線用各自 sync 安排；若以 Store 安排則使用相同原 hash 對應席位。T+5 秒進入暫離；T+30 秒恰好到期。每種先讀均在任何後續 sync、落子、離房、傳訊、定時評估之前；B4 GET 只讀訊息，Store members 與 savedGame 只讀在線、席位、棋步、結果。三者均不能替代待測寫入。

| 情境與時點 | 發起操作與具體可觀察結果 | 每種邊界候選及選用 |
| --- | --- | --- |
| 暫離前、等於、超過；黃最後 T0，紅仍在線 | T+4.999999 仍 playing；T+5、5.000001 紅同步看 paused，正確輪次落第 3 手欄 3 用 GAME_PAUSED；棋步不增 | F3 看提示；B3 sync 看快照；B2 moves 驗拒絕；Store sync 同效待驗，members/savedGame 只讀；assessRooms 可另寫 paused；OnlineRoom.evaluate 只算；離房另能裁定，無法代替暫離 |
| 黃最後 T0、紅最後 T+29；黃於 T+29.999999 重連 | 原黃身分回原位，恢復 playing；盤、手、輪、結果仍為已確認值；紅黃顛倒保留同身分與時間 | F3 原頁重整、B3 sync、Service sync、Store sync、Domain checkIn；只有同步是回來。Domain 不保存或認證，定時評估不續期；先記 members 再讀其是否更新 |
| 黃最後 T0、紅最後 T+29；T+30 黃或紅發起 sync | 黃到期 sync 200 canAct false，存 timeout 紅勝且黃時間 T0；紅同步仍需保存紅勝並只續期紅。T+30.000001 重送黃 sync 不能改判 | 保留 F3/HTTP；Service sync 無獨立工廠證據；用獨立 Store sync 比較雙角色、並先讀 savedGame 與 members；排除 assessRooms，因無同步來訪者；Domain checkIn 不提交 |
| 黃最後 T0、紅最後 T+10；T+30 黃 sync | 等待、canAct false、in_progress，黃時間 T0、紅 T+10；紅於 T+31 返回才成 timeout 紅勝，若始終不回，T+40 變 void | B3、Service、Store sync 都可能產生同效，需各角色的最後在線及首次保存； assessRooms 可在 T+40 獨立作廢但 T+31 不能代為返回；GET/members/savedGame 只讀 |
| 黃最後 T0、紅最後 T+10；T+30 已到期黃用正確輪次落子 | 403 RECONNECT_EXPIRED，當下仍等待、棋步不增、兩個在線時間不動；紅在線變體立即 timeout 紅勝；T+40 無任何返回變體立即 void | F2 通常停用，保留 B2 HTTP；Service play 接受 Authorization 但環境未證；Store play 同角色及 game/turn/column，先由 savedGame/members 取證；addMove、domain play 跳過要求；sync／評估可掩蓋漏裁定 |
| 黃最後 T0；紅最後 T+29 或 T+10；T+30 紅為合法輪次落子 | 紅在線時先 timeout 紅勝、落子拒絕；紅暫離時走 paused 且不能因落子被當成返回 | 同 play 候選，Store play 需分開核對資格而非沿用黃的失效錯誤；首讀 savedGame/members；紅暫離時 savedGame 證明無終局，paused 只從支持的可見輸出驗證 |
| 黃最後 T0，紅於 T+29 在線或 T+10 暫離；T+30 黃 leave | 403 RECONNECT_EXPIRED；在線紅勝、暫離紅仍等待、到 T+40 雙方到期則 void，且黃席位不釋出、不續期；已裁定後重送不可翻成 resignation | F3、B3 leave、Service leave、Store leave（原身分、同交易）；Domain resign 不具席位與期限資格。同步／定時可先存應有結果；Store savedGame／members 先讀 |
| 同上，仍具資格紅 leave | 紅在線且黃到期時不得把 timeout 紅勝改成認輸；紅暫離但未過期時可正式認輸，對手勝，輸入不續期 | 同 leave 候選，須獨立保留紅角色及先後。離房會去除紅的有效席，members 無法讀已離成員的 lastSeenAt |
| 黃最後 T0，紅 T+29 或 T+10；T+30 黃傳「到期」 | 拒絕、無新增、無續期；紅在線立即 timeout；紅離線但仍有期限維持等待；T+40 雙到期應 void | F4、HTTP POST；GET 查無新增、Store savedGame/members 查保存；無公開聊天等價入口；排程及同步可能先完成裁定，保留 HTTP 可見證據並揭露歸因缺口 |
| 同上，紅傳「仍在」 | 紅在線時先保存紅勝，終局仍有會籍可聊天；紅暫離時有效會員可聊，但不得因聊天被當作重連或裁定紅勝 | 同聊天候選，檢查快照、第一個 GET messages、members。FR-010 的角色不同，不能沿用逾期者的驗證；排程仍可掩蓋裁定責任 |
| 紅黃均在期限內，已開局或暫停 | 仍有效的成員明確離房才生 resignation；紅黃同一操作重送只一份裁定。另一人的定時評估到期後不可覆寫結果 | Store leave、HTTP leave、F3，另有 domain resign 等內存效果但不覆蓋交易。保存首讀後才可讓排程或同房其他操作介入 |
| 無玩家送出任何請求，排程單獨跨 5、30、40 秒；或者資料存取失敗後重評 | B3 plan 的時鐘及未裁定房；assessRooms 為公開 Store 寫入口；保存的 timeout/void 首次讀；在一房資料存取失敗時原值回滾，下一次按原值重判 | 可規劃 Store 單獨呼叫；真定時器遞送控制及可重現交易故障未證實，保留未涵蓋。HTTP sync 不能證明排程做過 |
| 已保存的 timeout、void、連四、認輸 | 後續到期同步、排程、離房或訊息不能改終局；服務重啟原有效身分讀同席與同畫面 | Store savedGame 首讀，後加唯一可能寫入者再讀；HTTP/F3 走認證和重啟。並送只斷言共有結果；依賴特定先後需使用確認屏障 |
