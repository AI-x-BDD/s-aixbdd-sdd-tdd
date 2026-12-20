# 四子棋線上雙人對戰測試候選

## 房間、對局與訊息

| 候選情境 | 執行目標的公開入口 | 只讀或另可改寫結果的入口 |
| --- | --- | --- |
| 建房成功、原操作重送、同 ID 異輸入、建房與跨房操作爭收據 | F1 建房，B1 POST rooms，OnlineRoomService.create，OnlineRoomStore.registerRoom | Store.createRoom 只建資料，members 唯讀；其他同憑證命令會爭用收據 |
| 正常加入、兩人搶末席、滿房、陌生碼、關房舊碼、重送加入、同憑證再加入或試圖接管 | F1 加入，B1 POST rooms/join，Service.join，Store.joinRoom | Store.addMember 只寫席位；members 唯讀；離房釋位後可改變結果 |
| 一席準備、第二席準備、同時準備、同操作重送、新操作重準備、房外準備 | F1 準備，B1 POST ready，Service.ready，Store.ready | Store.createGame 只建棋局；members、savedGame 唯讀；離開可清除準備 |
| 等候房有餘席後清除準備、補位、最後一人離開、重送、房外離開 | F1/F3 離房，B3 POST leave，Service.leave，Store.leave | members 唯讀；join 可補位；sync 可評估狀態 |
| 開局後合法欄下子、兩邊界欄、錯席、錯手、錯棋局、滿欄、越界、終局後下子、房外下子、同一手重送或兩個操作搶同一手 | F2 欄操作，B2 POST moves，Service.play，Store.play，OnlineRoom.play | Store.addMove 僅落子資料寫入；snapshot、savedGame、moves 唯讀；sync、leave、assessRooms 可改寫狀態或結果 |
| 橫直兩斜勝、滿盤和局、最後一格連四、終局重送或後續命令不得改判 | 同行棋入口 | OnlineRoom.finish 直接指定結果；savedGame 唯讀；leave、sync、assessRooms 可生成其他終局 |
| 版本 9 後到版本 8、其他房版本、兩頁落子同步與回合鎖定 | F2 公開畫面操作，B2 確認、B3 同步回應 | 後續同步可掩蓋舊畫面回退；於下一次新回應前觀測 |
| 同機輪替、人機回應、線上配色字體 | F1/F2 選單及棋盤 | 無等效的 REST 入口 |
| 發送、依序讀取、重整、終局保留、同訊息重送、兩次不同操作、房外讀與寫、標記文字、空白、99/100/101 碼位 | F4 聊天，B4 POST/GET messages，B3 sync 可讀訊息 | GET 唯讀；POST messages 可增加訊息，sync 另會更新在線；無可確認的 B4 Service/Store 命令簽名 |

## 時間與寫入者候選

A、B 均持原席位憑證。A 最後確認於 0 秒。B 的最後確認按情境為 0 秒、10 秒或 29 秒。行棋以當前席位、正確棋局與手數及合法欄測試，離房和聊天使用全新操作識別，除指定重送情境。

| 候選情境 | 可執行目標操作的已知入口 | 可能先寫或修復、以及唯讀觀測 |
| --- | --- | --- |
| A 未滿 5 秒仍可行棋，恰 5 秒與越界時 B 見暫停並被拒；A 暫離後於 29.999 秒返回 | F2/F3、POST moves/sync、Service.play/sync、Store.play/sync；OnlineRoom.play/checkIn/evaluate 可覆核領域狀態 | Store.assessRooms、B 同步及其他狀態命令可能先評估；members、savedGame、moves 唯讀 |
| A 到 30 秒，B 在線；A 或 B 分別先送落子、離房、同步、訊息 | F2/F3/F4，POST moves/leave/sync/messages；前 3 項有相應 Service 與 Store 方法；領域 play、resign、checkIn/evaluate 只能證明部分效果 | assessRooms、兩席同步與其餘受期限約束的命令均可能先提交同一終局；members、savedGame、moves 首讀 |
| A 到 30 秒，B 暫離但未到期；A 或 B 分別先送落子、離房、同步、訊息 | 同前。B 同步是返回；B 離房依暫停對局的認輸規則；B 落子及發訊息均不可刷新在線 | 同前。GET messages 僅讀聊天，不能證明裁定與在線；同步可改寫結果 |
| A 已到期且 B 恰到 30 秒，及兩席同秒到期；任一席先送落子、離房、同步、訊息 | 同上各命令的原席位入口；Store.assessRooms 是獨立定時入口，OnlineRoom.evaluate 可算作廢 | 同上；對稱角色僅在輪到操作者及期限前提相同時可合併 |
| A 先逾期讀取、B 稍後返回得勝；A 逾期讀取後 B 也到期作廢 | F3、POST sync、Service.sync、Store.sync、OnlineRoom.checkIn/evaluate；Store.assessRooms 可在第二席未返回而到期時計算 | 先讀 members、savedGame，再執行下一次會寫入的同步或命令 |
| 剛過期已先裁定後再送上述命令、以及將已確認的命令在到期前後原樣重送 | 各原命令、原 HTTP 身分與 Store 入口如上；Service 在已知宣告範圍內 | 比較回應前後的 members、savedGame、moves；同時保留收據與當前結果的不同語義 |
| 合法主動離開對到期、落子終局對離房、兩席同時離房 | POST leave/moves、Service.leave/play、Store.leave/play；OnlineRoom.resign/play 僅領域效果 | sync/assessRooms 可搶先寫；唯讀先取已提交結果，交錯須靠明確次序或證據 |
| 無請求的定時暫停、逾時勝負與作廢；交易失敗再判；重啟原時鐘與盤面復原 | Store.assessRooms；Service 排程接線；OnlineRoom.evaluate；重啟後 F3/HTTP sync、Service.sync、Store.sync | 停止頁面及其他請求後首讀 members/savedGame/moves；定時執行與接線、交易故障時點須分別取證 |
