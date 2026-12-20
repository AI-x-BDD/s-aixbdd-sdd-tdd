# 四子棋測試情境候選

來源：`specs/001-connect-four-online/spec.md` FR-001～018、US1～3、NFR-001、SC-001～005；同目錄 `plan.md` B1～4、D1～4、F1～4、`contracts/openapi.yaml` 共同說明及路由、`data/data-model.dbml` D1～4、`ui/plan.md` §3～5、`research.md` §2～4、`techstack.md`。公開能力以 `reference/connect-four/backend/src/main/java/tw/connectfour/{domain/OnlineRoom.java.txt,persistence/OnlineRoomStore.java.txt,service/OnlineRoomService.java.txt,service/OnlinePresenceScheduler.java}` 與 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java` 為依據。

## 入房、行棋與訊息候選

| 情境與前提 | 發動及候選公開邊界 | 觀測及必要斷言 | 選用或排除 |
| --- | --- | --- | --- |
| 小明先建房，小華加入；第三人小美加入等候雙席房；小美與小華競爭最後一席 | F1 建立／加入；B1 create/join；Service.create/join；Store.registerRoom/joinRoom；Store.createRoom/addMember 是直接寫入 | 201 房碼、兩席及原身分；雙席再加入 409 ROOM_FULL；競爭恰一人成功；Store.members 只能讀席位 | B1 驗原授權與回應；D1 驗直接建房；基本同房用雙頁；直接寫入不證明准入、競爭或收據 |
| 建立／加入回應遺失，原憑證同 operationId 重送或換內容 | B1、Service.create/join、Store.registerRoom/joinRoom；Store.createRoom/addMember 沒有操作收據參數 | 原狀態和收據只成功一次；換參數 OPERATION_CONFLICT；房碼、席位留原值 | HTTP 原路徑；重送與新加入競爭分案 |
| 原玩家一人準備、兩人準備、兩人重疊、同操作重送 | F1 準備；B1 ready；Service.ready；Store.ready；Store.createGame 可另建局 | 同一 game.id、空盤、先手確屬雙席、兩席準備狀態；終局次數可藉局識別及已保存局檢查 | B1/雙頁；createGame 缺授權與兩席條件；Store.ready 用於無排程前提 |
| 等候已準備時一方離房；新人補位；最後一位離房；離房重送 | F1 離開；B3 leave；Service.leave；Store.leave；Store.members 唯讀 | 空席僅補原空位，剩餘玩家清除準備；最後離房的舊房碼 404；重送保留原收據 | B3、B1；補位和關房分案；已離開的舊同步不能當收據證據 |
| 正常落子、同一手並送兩次、同一手不同操作識別競合 | F2 棋盤；B2 moves；Service.play；Store.play；OnlineRoom.play；Store.addMove | 回應正確棋色、欄與由底起列；恰增加 1 手；相同操作回原收據；新識別不覆寫；Store.moves 唯讀 | B2 保留授權、手數與收據；D2 Store.play 壓低依賴；領域與 addMove 不證明權限、收據及整筆提交 |
| 日常拒絕：非輪到、舊手數、舊棋局、滿欄、0／8 欄、未開局、終局、外人及無憑證 | 同上；觀測 Store.savedGame/moves 與 B3 sync | 合約對應錯誤；固定其餘條件有效；盤、已確認手數及結果維持 | 分行為；時間未跨期限才以 B3 讀回；到期情境另列 |
| 直、橫、兩斜連四；42 手無連四；42 手達連四 | B2、Service.play、Store.play、OnlineRoom.play；F2 終局；Store.savedGame 唯讀 | chess 回放的確切最後一手、結果、勝者；沒有下一手；滿盤勝優先 | 方向可用資料列；和局與滿盤勝分案；七手兩頁 Journey 保留 |
| 先顯示 revision 9，再收到同房 8 或其他房回應；正常雙頁同步 | F2 畫面、B3 sync 及 B2 回應；前端模組尚無可確認匯出 | 保留新盤、手數與回合；雙頁自成功確認起 2 秒內可見 | F2 觀察；單獨 B3 無法證明 UI 合併與時間 |
| 同機與人機模式、桌遊配色字體 | F1/F2 模式選單、棋盤 | 一手後保留各模式行為；深藍背景與指定紅黃、系統 sans-serif | 畫面。既有 AI 決策細節欠來源 |
| 訊息有效、空白、100/101 Unicode 碼位、房外讀/寫、原樣標記、同請求並送 | F4、B4 POST/GET messages、B3 sync 含 messages；無已知公開 Store 訊息寫入候選 | GET 不改在線及棋局；長度依碼位；順序與暱稱、文字完全一致；無第二筆；房外 0 筆 | GET 首讀保存，後續重整 Journey；POST 回傳和 GET 可捕捉多寫；sync 可改寫在線，不作逾時歸因首讀 |
| 完成後恢復房、座位、棋步和結果；訊息經同頁重整及服務重啟保留 | F3/F4；B3 sync、B4 GET；Store.members/moves/savedGame | 同識別、原盤手數與結果、序號及內容，原房碼不可取代原憑證 | 真 MySQL 加同一資料庫重啟；軟重整與服務重啟各保留證據 |

## 期限、定時處理與候選公開邊界

共用初始時間 T0=2026-12-13T00:00:00Z。小明先落第 1 手欄 1，小華應落第 2 手；若要令小明為當前玩家，在隔離前由小華合法完成第 2 手欄 2。除表列同步外兩席不另送請求。以同一案件的目標操作前一個唯讀結果和目標回應後第一個唯讀結果取證。HTTP 的背景排程可能已完成裁定，故即使錯誤 HTTP handlers 漏掉寫入，回應及最終狀態仍可能正確；不能以固定 Clock、完畢後再 sync、輪詢或同時啟動兩件事消除風險。

| 情境及資格 | 可產生效果的候選／干擾 | 可觀測結果 | 選用或排除依據 |
| --- | --- | --- | --- |
| T+4.999、5、5.001 小明停止同步，小華維持在線且輪到小華 | B2 moves、Service.play、Store.play；B3 sync／Service.sync／Store.sync、Store.assessRooms 與排程可能先反映暫停；OnlineRoom.evaluate/away | 界線前合法落子；界線起拒絕且棋步不變；F3 顯示等待 | B2/F3 保留；Store.play 小邊界可代表原成員加棋局資格，D2 唯讀不改盤；純領域不能證明保存 |
| T+29.999 小明離線但未到期，小華在線，原身分同步 | B3 sync、Service.sync、Store.sync；F3 重整；OnlineRoom.checkIn/evaluate；Store.assessRooms 只可判定，不更新返席 | 續原局並更新小明最後在線；原棋步不動；房碼加新身分仍無法接管 | 直接 Store.sync 可驗資料保存與角色資格；B3/F3 驗 Bearer 與原頁；唯讀 members/savedGame；Store.assessRooms 與領域不足以代表續期 |
| T+30 或 30.001 到期小明為當前玩家且小華在線：小明送原本合法的第 3 手 | B2 moves、Service.play、Store.play；OnlineRoom.play/evaluate/finish 只有部分效果；sync、assessRooms／排程可能先存 timeout；Store.addMove 只直寫棋步 | 403 RECONNECT_EXPIRED，首讀保存 timeout/小華，原兩手不變、兩席時間不變 | 保留 B2；Store.play 無 HTTP／排程及其他寫入者，首讀 savedGame/members/moves；Service 建構接線不足以斷言可獨立啟動 |
| T+30 小明到期、小華在線且輪到小華：由小華送原本合法的第 2 手 | 同上，發起者改為仍有效的在線對手 | 409 GAME_FINISHED；首讀保存 timeout/小華；手數及時間不變 | 與上一列的授權、回應不同；獨立 Store.play 案 |
| T+30 小明到期、小華自 T+10 後暫離且仍在期限，小華送輪到自己的第 2 手 | 同上，合法原身分但未在線；同期 sync 會把小華變成勝方 | 409 GAME_PAUSED；等候，in_progress、原棋步及時間；首讀不得用 sync | Store.play 隔離對手同步，savedGame/moves/members；HTTP 加可驗證的等候回應 |
| T+30 小明到期同步，小華在線／仍暫離可返回；兩席均於 T+30 到期 | B3 sync、Service.sync、Store.sync；F3；OnlineRoom.checkIn/evaluate/expired；Store.assessRooms／排程可先存終局 | 200，canAct=false；在線對手獲勝或仍等待；雙方到期 void，無勝方；到期者時間不變 | 依各同一前提個別驗證，首讀 savedGame/members；切勿把 B3 自己當無副作用讀取；保留 UI/HTTP |
| 小明 T+30 到期、小華最後在線 T+10；原本暫離的小華於 T+31 同步，或第二席 T+40 才由排程判定 | B3 sync、Service.sync、Store.sync／OnlineRoom.checkIn；Store.assessRooms／排程主動評估；其他同步可能搶先 | 小華同步後 timeout/小華且合法續期；無任何返回且到第二期限 void | 兩個觸發分案，直接 Store.sync/assessRooms + savedGame/members；獨立評估不是 HTTP 或背景接線證據 |
| T+30 小明到期、小華仍在線、由小明離房；或由小華離房 | B3 leave、Service.leave、Store.leave／OnlineRoom.resign/finish；sync、assessRooms／排程可先存 timeout | 小明 403，原座位仍在；小華 200 只離房、不認輸；同樣首讀 timeout/小華，棋步不變 | 兩角色分案；Store.leave 可維持資格、時間、交易及首讀；只測先前已被冠 timeout 不能證明本次離房寫入 |
| T+30 小明到期、小華暫離仍有期限；小明離房／小華離房 | 同上，離房不是返回 | 小明被拒，仍暫停並保留席位；小華仍具資格，離房令小明以 resignation 勝，不視為返回 | 維持各先前條件，在隔離 Store.leave 觀察首讀 result/席位與時間；OnlineRoom.resign 本身不能驗授權或保存 |
| T+30 小明到期、小華仍在線；小明發新訊息／小華發新訊息 | B4 POST messages；B3 sync、Store.assessRooms／排程可先存 timeout；GET messages 只讀訊息，Store.savedGame/members 唯讀 | 小明 403 且無新訊息；小華具操作資格，合法終局聊天可新增一次；timeout/小華、棋步與在線時點不變 | B4 保留 HTTP 並先讀 savedGame/members、GET；缺無排程且具相同授權／送訊息交易的服務或 Store 建構入口、缺獨立順序證據，因此不能單獨證明 B4 寫入歸因 |
| T+30 小明到期；小華仍暫離可返回時發訊息，或兩人同時到期時由任一人發訊息 | 同上；B4 GET 只有讀取；F4 會伴隨頁面輪詢 | 前者合法原席位新增訊息但仍暫停，沒有續期，棋步不變；後者拒絕且 void，無訊息 | 保留兩路 HTTP，首讀不允許下一個 sync；期限歸因缺口同上 |
| 正常兩席在線的主動認輸；連四和離房、逾時的事件先後 | B3 leave/Service.leave/Store.leave、B2 moves/Service.play/Store.play、B3 sync、Store.assessRooms、OnlineRoom.resign/finish | 第一個合法終局固定；已完成結果不被另一操作覆寫；按確定順序兩方向資料 | 先等第一個回應和唯讀保存證明，再送下一個；同時起跑不足以證明先後 |
| 排程交易失敗後的下次評估 | Store.assessRooms(Clock)；B3 sync；排程引用實際被呼叫的 service assessRooms | 規劃要求保留既有時間並回滾，後續才重新判定 | 直接評估可驗正常交易；沒有已證明的精準交易失敗注入點與實際調度控制，列為未證明 |
