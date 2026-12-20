# 四子棋測試情境與候選公開邊界

依據：project/specs/001-connect-four-online/{spec.md,plan.md,contracts/openapi.yaml,data/data-model.dbml,ui/plan.md,research.md}，以及 project/reference/connect-four/backend 內的 Store、Service、Domain、排程及測試環境參考。下文 HTTP 房內路徑均以 /api/online/rooms/{roomId} 為前綴。小明、小華是合法原席，小美是第三人。時鐘從 2026-12-13T00:00:00Z 起算，以下數值為經過秒數。

| 情境與依據 | 同前提下的輸入與必要結果 | 執行候選及首讀 | 其他可能寫入及限制 |
| --- | --- | --- | --- |
| 建房、首次加入、最後一席競爭（FR-001/002/016，B1、D1） | 小明建房，小華和小美在兩席房只剩一席時同時加入；恰有一人取得最後一席。原命令重送只重取收據。 | HTTP create/join、Service create/join、Store registerRoom/joinRoom；members 讀回有效席。 | Store createRoom/addMember 可建前提，宣告未證實走同樣收據與准入；瀏覽器前景無法單靠畫面證明交易。 |
| 同一收據鍵競爭（FR-016，D1 Note） | 同一原憑證與 operationId 同時建不同內容或跨房執行，僅一方提交；落敗交易無殘留。 | HTTP、Service、Store registerRoom/ready/play 等具摘要的操作；回應及公開讀取。 | 只有同步可變動在線時間；同時送出可驗唯一性，無法據此聲稱任一固定順序。 |
| 雙方準備（FR-003/016，B1、D1/D2） | 小明先準備、小華重疊送兩次相同準備；一局空盤、同一先手及收據。 | HTTP ready、Service ready、Store ready；savedGame/members 只讀。 | createGame 可另寫棋局，沒有準備或授權語意。 |
| 合法落子與重送（FR-004/005/016，B2、D2） | 小明第 1 手欄 1，同時送兩次，只有底列一顆、換手一次；相同鍵改欄拒絕。 | HTTP moves、Service play、Store play、Domain play；moves/savedGame 只讀。 | addMove、Domain play 各只涵蓋部分效果；不可代替操作交易。 |
| 拒絕落子（FR-005，B2） | 固定在線與原資格，分別改玩家、棋局、手數、滿欄、欄界、終局；拒絕後盤面、手數、結果維持。 | HTTP moves、Service play、Store play、Domain play；moves/savedGame 首讀。 | 到期分支另列；避免 sync 先行裁定。 |
| 行棋裁定（FR-006、SC-001，B2、D2） | 合法交替欄序形成直、橫、兩斜、滿盤無連四、末格連四；結果與勝方正確且唯一。 | Domain play/snapshot、Store play/savedGame、Service play、HTTP moves、雙頁。 | finish 可直接另寫終局，不能代替行棋；同步可能寫逾時終局，固定在線。 |
| 等候離席（FR-007/016，B3、D1） | 小明已準備，小華離房，準備清除，小美補位；最後席離房後原房碼無效；離房重送原收據並回 null。 | HTTP leave、Service leave、Store leave；members 唯讀。 | join 可改會員，須在首次讀後；Domain resign 不具備離席效果。 |
| 晚到回應與既有模式（FR-004/017/018，F1/F2） | 新 revision 先到，舊 revision 隨後到；維持新盤與回合；同機交替及電腦落子，線上配色與字體。 | 瀏覽器操作與畫面；版本可由受控同房 HTTP 交付次序驗證。 | 後端驗證不能證明 Vue 繪製或輸入限制。 |
| 5 秒邊界（FR-009，B2/B3、D3） | 小明最後確認 t=0，小華 t=4；t=4.999 可落子，t=5 另房由當前小華送相同合法手，拒絕且停盤。 | HTTP moves、Service play、Store play；Domain evaluate/play 能核對判定但無保存；savedGame/moves/members 唯讀。 | sync、定時 assessRooms 都可能先暫停；先前不存在的 paused 需獨立證據。 |
| 準時返回與重啟（FR-010/011/015，B3、D3） | 原小明在 29.999 同步、對手在線，保留座位、棋局與先前一手；同資料庫重啟；小美持房碼不可接管。 | HTTP sync、Service sync、Store sync；Domain checkIn 只有判定；members 首讀最後在線時間，savedGame 首讀棋局。 | 只有 sync 能續期；關閉其餘頁面輪詢，排程仍可裁定，不能更新受測席的時間。 |
| 兩席期限重疊（FR-008/010，B3、D2/D3） | 小明 t=0、小華 t=4；t=30 兩者已暫離，先保持等待；小華 t=31 同步則得勝、新案例直接離房則判認輸由小明勝；兩者都未返回至 t=34 作廢。 | HTTP sync/leave、Service sync/leave、Store sync/leave；Store assessRooms 另可執行期限評估；savedGame/members 讀結果。 | Domain evaluate/checkIn/resign 不寫入；leave 不能當 checkIn；sync 可改小華在線及結果，必須在原案首讀後才送。 |
| 在線對手跨期限與延後評估（FR-010，B3、D2/D3） | 小明 t=0、小華 t=26；t=30 時小華在線；服務停止跨 t=30、t=56，t=57 才評估仍為小華 timeout 獲勝。 | Store assessRooms 是排程交易候選，HTTP sync、Service sync、Store sync 也可評估；savedGame/members 只讀。 | 還原 HTTP 時排程可能先處理；直接 Store 加獨立時鐘可驗歷史裁定，不能證明 HTTP 接線。 |
| 到期拒絕及保存（FR-005/010/016，合約總述） | 小明 t=0，小華 t=26；t=30 小明首次新 moves/leave/messages，分案核對拒絕、保存小華 timeout、原手數與時間。另案 t=30 小華仍暫離，原小明請求後保持等待；小華仍在線或暫離時發新合法 moves/leave/messages，按其資格與當前裁定分案。 | HTTP 與 Service play/leave；Store play/leave 有憑證雜湊與命令摘要；聊天僅有 HTTP 宣告；savedGame/moves/members 首讀。 | sync、排程與其它命令均可能補裁定。Domain 無授權與提交。獨立 Store 是否等價，須分角色、時點、反應與效果核對。 |
| 到期原收據重播（FR-013/016，合約總述） | 同一原小明的 create/join/ready/play/chat 各用已成功原輸入，在 t=30 重播；原狀態與收據、快照限權且 messages=[]、保存適用裁定、時間不續。已離席 leave 重播獨立核對 room=null。 | HTTP 重播保有外部合約；Service/Store 宣告依各命令分別查證；savedGame/members 立即讀。 | 無獨立聊天寫入宣告；Store registerRoom/joinRoom/ready 的到期重播等價不可由名稱認定，sync/排程有補裁定風險。 |
| 聊天授權、長度、純文字及重整（FR-012–016，B4、D4、F4） | 小明、小華送兩則訊息並重整，順序、暱稱、原文保留；小美讀寫被拒；空白、100 和 101 個 Unicode 碼位分案；原訊息重送不新增；到期者 list 拒絕、sync 快照無訊息。 | HTTP messages GET/POST、sync 及雙頁；GET 對聊天唯讀且不續期；members/moves/savedGame 可取證在線與盤面。 | 同步能續期與裁定，排程可裁定，沒有證據顯示可補寫聊天或有獨立 Store 聊天入口。 |
| 前景同步延遲（NFR-001、SC-002） | 無額外延遲的本機兩頁連線，自成功確認到對手顯示同一手與新回合 ≤2 秒。 | Playwright Chromium 雙頁、成功回應及畫面共同計時。 | 注入時間不能證明實時同步，兩者分開。 |
