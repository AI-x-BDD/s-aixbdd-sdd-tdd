# 四子棋線上雙人對戰測試候選

依據為專案的 spec.md、OpenAPI、UI、DBML、research.md §2–4 與所附公開宣告。以下依操作與條件列出合併前的候選。Store、Service、領域物件是宣告可見的入口，執行能力仍待實作確認。

| 操作／情境 | 可產生目標效果的公開候選 | 首讀與可能改寫者 |
| --- | --- | --- |
| 建房：合法、暱稱缺少、憑證無效、同操作重送、同識別異輸入、跨目標同識別競爭 | F1 建房、B1 POST rooms、Service.create、Store.registerRoom。Store.createRoom 可寫前提，未帶原操作識別 | 回應、Store.members。另一建房或加入可先寫成員 |
| 加入：空席、滿房、不存在、關房、已開局、同憑證與操作重送、兩人爭一席、同識別異請求 | F1 加入、B1 POST join、Service.join、Store.joinRoom。Store.addMember 可寫前提，未帶原操作識別 | 回應、Store.members。並發加入、離開均會改變座位 |
| 準備：第一席、第二席、抽籤兩個結果、同席重送、新識別再準備、雙方同時、房外 | F1 準備、B1 POST ready、Service.ready、Store.ready。Store.createGame 或領域建構可產生棋局前提 | 回應、Store.members/savedGame。另一個 ready 可開局，離開可清準備 |
| 等候離開：釋席、清準備、補位、最後人離開、原操作重送、房外 | F1/F3 離開、B3 POST leave、Service.leave、Store.leave | 回應、Store.members；關閉後的 join 為邀請有效性探查，若錯誤成功會寫入。補位前先讀 |
| 落子：合法重力、換手、欄 1/7、越界 0/8、滿欄、錯誤手數、錯誤棋局、他席、房外、未開局、終局後 | F2 落子、B2 POST moves、Service.play、Store.play、OnlineRoom.play。Store.addMove 只寫棋步 | 回應、Store.moves/savedGame。後續落子、leave、sync、定時評估可改變可見狀態 |
| 同手：同 ID 同時、遺失回應重送、異 ID 同手、同 ID 異欄、同步晚到 | F2 操作及回應接收、B2 POST moves、Service.play、Store.play。OnlineRoom.play 可驗輪次，無操作收據 | 回應、Store.moves/savedGame。其他寫入與舊回應可能掩蓋 |
| 終局：直、橫、兩斜、42 手和局、42 手連四優先、終手重送、終局後其他命令 | F2 終手、B2 POST moves、Service.play、Store.play、OnlineRoom.play。Store.addMove、OnlineRoom.finish 不能代替具授權的終手 | 回應、Store.savedGame/moves。leave、sync、定時評估是其他可能裁定者 |
| UI：房滿、無效、舊 revision、異房快照、雙頁速度、同機與人機、外觀 | F1/F2 真頁；前端狀態入口待建；B1/B2/B3 可供回應及時間起點 | 前景頁面；舊回應後下一次同步可能修復畫面 |
| 認輸：進行、5 秒後暫停但未到期、重送、已終局、房外 | F3 離開、B3 POST leave、Service.leave、Store.leave、OnlineRoom.resign。OnlineRoom.finish 僅可直接給定結果 | 回應、Store.savedGame/members/moves。對手 leave、sync、定時評估可先裁定 |
| 暫離／返回：4.999/5 秒、29.999/30 秒、原頁重整、服務重啟、房碼接管、房外 | F3 重整與同步、B3 POST sync、Service.sync、Store.sync、OnlineRoom.checkIn。OnlineRoom.evaluate、Store.assessRooms 與排程可評估，不能讓玩家返回 | Store.members/savedGame。另一次 sync 可續期；排程可先改狀態 |
| 到期：原先手先到期、原後手先到期；對手在線、離線未到期後回來、雙方均到期、到期座位重返、已裁定 | B3 sync、Service.sync、Store.sync、OnlineRoom.checkIn；Store.assessRooms、排程、OnlineRoom.evaluate；到期後 B2 moves、B3 leave、B4 POST messages 都須完成應有裁定 | 首個命令後立即 Store.savedGame/members/moves；F3、下一次 sync、其他命令、排程可掩蓋漏寫 |
| 到期時落子：在線合資格當前玩家對上已到期者；當前玩家本身到期、另一席在線；本人到期但另一席還離線；雙到期；在期限內暫停 | F2、B2 POST moves、Service.play、Store.play、OnlineRoom.play/evaluate | Store.savedGame/members/moves；sync、leave、POST messages、定時評估可代為裁定。固定合法手、棋局、欄與認證 |
| 到期時離開：在線合資格者離開、到期本人離開、雙到期、另席仍可返回；暫離未到期者離開 | F3、B3 POST leave、Service.leave、Store.leave、OnlineRoom.resign/evaluate | Store.savedGame/members/moves；其他可裁定命令與排程均可干擾 |
| 到期時傳訊：在線合資格者、過期本人、過期且另席離線、雙到期，或合法未到期但已暫離 | F4、B4 POST messages；Service、Store 與領域宣告無等價發送。B4 GET 只讀 | GET messages、Store.savedGame/members/moves；sync、leave、moves、排程可裁定，另一發送可寫訊息 |
| 聊天：一般傳送、1/99/100/101 個 Unicode 碼位、空白、標記原文、房外讀／寫、等候／對局／終局、兩人同時、重送、重啟恢復、跨房隔離 | F4、B4 POST/GET messages；B3 sync 可讀但也續期；Service/Store 無已知等價訊息公開方法 | GET messages、Store.savedGame/members/moves；另一發送、同步、排程可掩蓋附帶變更 |
| 一致提交：收據競爭回滾、棋步與裁定、收據與訊息、定時評估儲存失敗再評估 | 具原業務操作的 HTTP/Service/Store；直接輔助寫入僅可建立前提 | 回應遺失後重送、Store 讀取及 GET messages 可見結果；資料存取失敗注入及排程接線待證 |
