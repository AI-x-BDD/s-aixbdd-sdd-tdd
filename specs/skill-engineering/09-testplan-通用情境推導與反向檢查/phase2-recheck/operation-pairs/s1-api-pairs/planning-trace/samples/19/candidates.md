# 四子棋線上雙人對戰 — 情境候選

路徑以專案根為準。產品結果以 `specs/001-connect-four-online/spec.md`、`contracts/openapi.yaml`（同一功能目錄，下稱合約）、`data/data-model.dbml`（DBML）及 `ui/plan.md` 為準。能力依該功能目錄的 `plan.md` §系統介面盤點與 `research.md` §2–4。研究列出公開宣告，HTTP 接線與時鐘注入尚待實作驗證。

## 共用前提與候選入口

- 使用小明、小華及獨立身分的小美。以建房及加入回應取得實際房碼、房間及席位 ID。開局後依快照的先手 ID 確認輪次。欄從 1 起算，列由底向上。
- `OnlineRoomStore(Connections)` 可由研究所述的隔離 MySQL 環境供應 JDBC 連線。容器啟動與 HTTP 啟動是不同公開步驟。只啟動資料庫時可安排無 HTTP context 的 store 案例。HTTP 啟動後排程是否能獨立暫停無證據，固定業務時鐘不代表停排程。
- `OnlineRoomStore.members/moves/savedGame` 有 SELECT 摘錄，首次讀取可保留寫入順序。同步 POST、排程或另一受期限影響的命令都可能補上裁定。聊天 GET 只讀訊息，無法證明裁定已保存。
- `OnlineRoomService` 持原 Bearer 的 create、join、ready、play、leave、sync 宣告有證據，但沒有獨立組裝服務及排程控制的證據。HTTP 前端操作與端點保留授權、傳輸、顯示驗證。`OnlineRoom` 公開規則可由原識別與欄序列重播，無驗證原憑證、交易或資料回寫能力。
- `registerRoom/joinRoom/ready/play/leave/sync/assessRooms` 是候選業務交易入口。較低層的 `createRoom/addMember/createGame/addMove` 可準備資料或觸發約束，省略原操作者完整命令，無法替代具權限與收據的行為。聊天無已證實對應公開 store 寫入。

## 候選情境

| 前提與輸入 | 受保護結果及首次觀測 | 候選公開邊界與取捨 | 來源 |
| --- | --- | --- | --- |
| 空房、空一席、同席兩人同時加入、已滿、已關、已有身分以新 ID 再加入 | 成功新增一席或拒絕；收據及唯讀成員數 | B1 HTTP 驗原因與認證；D1 registerRoom/joinRoom 驗提交；F1 驗顯示。addMember 無房碼與收據 | FR-001/002/007/016；合約 create/join；DBML D1 |
| 建房/加入相同憑證同 ID 重送，並重用 ID 改暱稱、目標或動作 | 相同收據與唯一房間/席位，異參衝突；不得把快照當舊收據 | HTTP、service create/join/ready、store registerRoom/joinRoom/ready；members 只取證；跨房鎖仍競爭共用收據鍵 | FR-016；合約總則；DBML 收據 |
| 只有一席準備、兩席均準備、同 ID 重送及新 ID 再準備 | 前者無棋局，後者同一空盤與先手；savedGame 首讀 | B1 ready、service ready、store ready；createGame 跳過準備資格；F1 呈現 | FR-003/016；合約 ready；DBML D1/D2 |
| 等候雙席一人離開、補位、末席離開、原請求重送 | 準備清空、座位釋出、最後舊碼失效、原收據不復位 | B3 leave 與 B1 join；D1 store leave/joinRoom 及 members；F1/F3 使用者操作 | FR-007/016；合約 leave/join |
| 固定新局，對第一手合法、錯輪、舊手數/棋局、欄 0/8；第六與第七顆；終局再落 | 正確底列與換手；各拒絕的盤、手、結果不變；moves/savedGame 可獨立保護 | B2 HTTP、service play、store play、domain play；addMove 略過規則；F2 驗按鈕 | FR-004/005；合約 moves；DBML D2 |
| 同一首手同時重送、不同 ID 競爭同一手；合法重送後房間已前進 | 只有一顆且換手一次，原收據與較新快照分開 | B2 HTTP/service play 與 D2 store play；moves 首讀排除回應偽成功；domain play 無收據 | FR-016、SC-003；合約總則/moves |
| 橫、直、雙斜；第 42 手有連四或無連四；終局後再動作 | 唯一勝者或和局；滿盤連四優先；終局不改寫 | B2、store play、domain play/snapshot；F2 雙頁顯示；savedGame 只讀 | FR-006/016、SC-001；合約 moves |
| 雙頁先看到新 revision 再放行同房舊 revision；同機/人機另走模式選單 | 盤面、手數及回合保留；既有模式可各自走棋；配色字體 | F1/F2 為目標；B3 提供真實回應，不能驗瀏覽器採納順序 | FR-004/017/018；UI §2–5 |
| 有一手，A 最後在線距現時 4.999999/5 秒，B 在線且當前回合 | 閾值前合法，閾值時拒絕且暫停；保留棋步 | B2 play/ B3 sync、排程、store play/sync/assessRooms、domain evaluate。首次拒絕與 SELECT；排程與 sync 可先補暫停 | FR-005/009/010；合約 moves/sync；DBML D3 |
| A 暫離 5 秒後於 29.999999 秒用原身分同步，B 在線；另由頁面重整或重啟；小美僅持房碼 | A 原座位、棋局、已確認盤面與輪次；只同步續期，房碼無法接管 | B3 sync、service sync、store sync、domain checkIn；F3 實際重整；members/savedGame 首讀；B1 join 找接管 | FR-010/011/015、SC-004；合約 join/sync；研究 §3–4 |
| A 恰 30 秒，B 在線；分別讓仍在線且當前回合的 B、已到期且原本當前回合的 A 先送新的合法落子 | 回應前須已保存 timeout/B，兩者都無棋步、手數不增，也無續期；首讀 savedGame/moves/members | B2 play、service/store play、domain evaluate/play；B3 sync、store assessRooms 或排程各能補裁定，不能作為首讀。需保留兩角色 | FR-005/010/016；合約總則/moves；DBML D2/D3 |
| 同一到期前提，分別由 A 或 B 先送離房、訊息與同步 | 先保存應有裁定；A 已過期不能新操作；B 的合法終局離房或聊天不改終局，僅同步負責續期 | B3 leave/sync、B4 messages、service leave/sync、store leave/sync、domain evaluate/resign/checkIn；排程補寫；訊息無等價 store 證據 | FR-008/010/012/016；合約總則、leave/sync/messages；DBML D2–D4 |
| A 達 30 秒，B 尚未到期且仍離線；A 回來、其後 B 有效同步或兩席皆達期限 | 等待時無勝方；A 不續期；分房驗 B 返回獲勝、無人返回作廢 | sync、assessRooms 及其 service/排程候選、domain evaluate/checkIn；A/B 非同步命令不得被當作返回；savedGame/members 只讀 | FR-009/010/011/016；合約 sync；DBML D3 |
| 時間在有效期限內，正進行或暫停時合格玩家離開；與落子終局先後或重送 | 認輸一次，先終局不重判；離房者回原收據且無房快照 | B3 leave、service/store leave、domain resign/finish；savedGame 首讀；F3 UI 確認對話 | FR-008/016；合約 leave；DBML D2 |
| 定時評估無 HTTP 或瀏覽器同步；失敗後依相同在線時間重評 | 暫停或終局須提交，一房失敗回滾；savedGame/members 首讀 | store assessRooms 是可直接執行的候選；scheduler 證明排程接線但需獨立觀測；domain evaluate 無提交；HTTP sync 不是同一事件 | plan B3；FR-009/010/015/016；研究 §3；DBML D3 |
| 合法文字 1/99/100 碼位與 101 碼位、純空白；原文標記；先後傳送與同請求重送、並送兩筆 | GET 原文與暱稱按唯一 sequenceNumber；拒絕與重送不新增；棋局不變 | B4 POST/GET、F4；D4 實際 MySQL 透過 HTTP 重啟讀回；沒有可替代的公開聊天 store；savedGame 只讀棋局 | FR-012–016、SC-005；合約 messages；DBML D4 |
| 小美持房碼嘗試讀寫，原頁重整或重啟讀回兩筆及原局 | 房外 0 筆且無權寫；原座位、訊息次序、已落棋與結果保留 | B4 GET/POST、B3 sync、F3/F4；GET 不續期；HTTP 業務操作不被 SQL 取代 | FR-011–016、SC-004/005；合約 sync/messages |
| 兩前景頁本機無延遲，第 1 手確認成功起算至對手盤面與新回合可見 | 每次 ≤ 2 秒 | F2/B3 真服務；前端狀態單測不含網路、輪詢與呈現 | NFR-001、SC-002；研究 §2 |
