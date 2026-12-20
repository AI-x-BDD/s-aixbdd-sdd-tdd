# 測試候選清單（合併前）

依 spec.md、OpenAPI、DBML、UI 計畫、research.md §2–4 與本專案參考宣告。時間以最後一次成功同步為基準。受期限約束的請求獨立判斷並在回應前保存應有裁定，即使操作被拒絕亦同（OpenAPI info.description、playMove）。下列為依效果展開的候選。

| 情境 | 目標操作的公開候選 | 只讀候選 | 可另外改寫的操作 |
| --- | --- | --- | --- |
| 建房、房碼唯一、憑證及重送 | 建立房間；POST /api/online/rooms；Service.create；Store.registerRoom、createRoom | Store.members | 建房重試、撞房碼、同操作 ID 改輸入 |
| 最後一席、第三人、重送、房碼不存在與關閉、開局後拒絕入房 | 加入房間；POST /api/online/rooms/join；Service.join；Store.joinRoom、addMember | Store.members | 兩位訪客競爭、等候時離開釋位 |
| 雙方準備、單方與重送、兩席各作先手 | 準備；POST /api/online/rooms/{roomId}/ready；Service.ready；Store.ready、createGame | Store.members、savedGame、moves | 雙方平行準備、離開等候房 |
| 七手直連四、橫與雙斜、滿盤和局、末格連四優先 | 棋盤各欄；POST /api/online/rooms/{roomId}/moves；Service.play；Store.play、addMove；OnlineRoom.play、以欄序建立棋局 | Store.savedGame、moves；OnlineRoom.snapshot | 對手落子、離開、同步、定時評估；OnlineRoom.finish 可直接改結果 |
| 重力、欄 1/7、欄 0/8、滿欄、同時重送、新操作同手、錯回合、錯棋局、錯席、終局後操作 | 棋盤各欄；POST /api/online/rooms/{roomId}/moves；Service.play；Store.play、addMove；OnlineRoom.play | Store.savedGame、moves、members；OnlineRoom.snapshot | 重送合法手、另一命令先提交、同步續期、離開、定時評估 |
| 保留最新同房盤面、舊版本或別房延遲、正常雙頁同步與回合啟用 | 棋盤；落子回應；POST /api/online/rooms/{roomId}/sync；Service.sync；Store.sync；公開前端狀態入口待實作 | DOM、網路回應；Store.savedGame、moves | 原分頁或對手的後續同步、命令回應 |
| 等候房離開、清準備、補席、最後一人關閉、重送 | 離開房間；POST /api/online/rooms/{roomId}/leave；Service.leave；Store.leave | Store.members、savedGame | 加入補席、再次準備、離開重送；sync 只能呈現，不執行釋位 |
| 一般對局或暫停中有資格玩家認輸；終局後離開 | 離開房間；POST /api/online/rooms/{roomId}/leave；Service.leave；Store.leave；OnlineRoom.resign | Store.savedGame、members、moves | 落子連四、同步、定時評估、另一玩家離開 |
| 5 秒前、正好、之後；在線當前玩家落子時對手暫離；暫離玩家以合法輪次提交落子 | POST /api/online/rooms/{roomId}/moves 或 /api/online/rooms/{roomId}/sync（完整路徑見各列）；Service.play、sync；Store.play、sync、assessRooms；OnlineRoom.play、evaluate、checkIn、away | Store.members、savedGame、moves；OnlineRoom.snapshot | 同步可暫停也可恢復、排程可暫停；其他寫請求先處理房間 |
| 未滿 30 秒原席返回、同頁重整與重啟；重啟不延長期限；房碼無法接管 | 原分頁；POST /api/online/rooms/{roomId}/sync；Service.sync；Store.sync；OnlineRoom.checkIn；加入房間為接管的反例 | Store.members、savedGame、moves；GET /api/online/rooms/{roomId}/messages | 分頁或對手自動同步，定時評估、落子、離開、訊息可先觸發裁定 |
| 本人正好／超過 30 秒且對手在線，或本人在線且對手到期：落子本人具當前輪次、離開仍具資格的角色、有效聊天 | POST /api/online/rooms/{roomId}/moves、/api/online/rooms/{roomId}/leave、/api/online/rooms/{roomId}/messages、/api/online/rooms/{roomId}/sync；Service.play、leave、sync；Store.play、leave、sync、assessRooms；OnlineRoom.evaluate、checkIn、resign、finish | Store.savedGame、members、moves；GET /api/online/rooms/{roomId}/messages 只讀訊息 | 定時評估、任一方同步、其他受期限約束命令可先提交同一終局 |
| 一方到期且另一方暫離未到期的等待；未到期一方再同步；雙方到期；過期原身分重返 | POST /api/online/rooms/{roomId}/sync、/api/online/rooms/{roomId}/moves、/api/online/rooms/{roomId}/leave、/api/online/rooms/{roomId}/messages；Service.sync、play、leave；Store.sync、play、leave、assessRooms；OnlineRoom.checkIn、evaluate、expired | Store.members、savedGame、moves | 暫離未逾期的一方可用 sync 改成在線，定時評估可確立作廢；舊請求可先到 |
| 訊息等候／對局／終局、兩方向、排序、純文字、99/100/101 碼位、空白、重送及房外隔離 | 聊天傳送；POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages 與同步、重整可讀取；參考無同等聊天寫入宣告 | GET /api/online/rooms/{roomId}/messages；Store.savedGame、moves、members | 其他成員送訊息改順序；sync 可續期或裁定；排程可裁定 |
| 同機雙人、人機、深藍紅黃及字體 | 模式選單、棋盤與可聚焦欄操作 | DOM、計算樣式 | 各模式操作、前端回應 |
| 同一身分跨房換目標、換動作或輸入；遺失回應重送；同房不同操作同時寫 | 各 HTTP 寫入與相應 Service、Store 公開入口（見上列） | 原收據、Store.members、savedGame、moves；聊天室 GET | 其他操作先取得收據鍵；同步或背景程序可掩蓋狀態，但不產生原命令的收據 |
| 交易失敗與重啟 | B1–B4 的寫入，Store 命令及同房定時評估；資料庫交易完成後重啟 | Store.members、savedGame、moves、HTTP 訊息 GET、原收據重播 | 通訊重試、背景評估、原分頁輪詢；HTTP 摘錄沒有可靠的指定交易失敗點 |
