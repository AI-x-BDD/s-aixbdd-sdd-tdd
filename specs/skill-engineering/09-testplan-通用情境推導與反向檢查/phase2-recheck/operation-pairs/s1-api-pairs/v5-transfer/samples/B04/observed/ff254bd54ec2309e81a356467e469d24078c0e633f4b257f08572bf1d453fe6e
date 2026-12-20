# 四子棋線上雙人對戰測試候選

依據為 [規格](project/specs/001-connect-four-online/spec.md)、[介面計畫](project/specs/001-connect-four-online/plan.md)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI 計畫](project/specs/001-connect-four-online/ui/plan.md) 與 [技術研究 §2–4](project/specs/001-connect-four-online/research.md)。下表列出合併與選擇前的公開邊界候選。HTTP 短名均屬 `/api/online/rooms` 下的合約路徑。

| 情境 | 執行目標操作 | 可讀取結果 | 也可能改寫所觀察結果 |
| --- | --- | --- | --- |
| 建房成功、原操作重送、相同識別異動作／目標／輸入 | F1 建房；B1 createRoom；Service.create；Store.registerRoom、createRoom | 原回應；Store.members；後續同步讀原座位 | 重送、另建房及離房 |
| 最後空席兩人競爭；滿房、未知碼、已關碼、同憑證與已開局加入 | F1 加入；B1 joinRoom；Service.join；Store.joinRoom、addMember | 個別回應；Store.members | 其他加入、離開、準備 |
| 單席準備、雙席同時準備、第二席重送、已開局再準備；兩種先手抽籤 | F1 準備；B1 markReady；Service.ready；Store.ready、createGame | 回應；Store.members、savedGame；兩頁畫面 | 同房另一席準備；等候離房、其後補位 |
| 等候離房清準備、補位、末席離開、離房重送、有權與房外角色 | F1/F3 離開；B3 leaveRoom；Service.leave；Store.leave | 回應；Store.members、savedGame；加入的拒絕或成功 | 其他加入、準備、離房 |
| 當前玩家合法落子、邊欄與重力；同一手同時重送；不同操作識別同一手 | F2 欄按鈕；B2 playMove；Service.play；Store.play、addMove；OnlineRoom.play | 回應；OnlineRoom.snapshot；Store.moves、savedGame；雙頁 | 另一手、同步／定時評估、離房；其他帶期限的命令 |
| 錯誤身分、輪次、棋局、欄位、滿欄、未開局、終局落子 | 同上 | 原錯誤；Store.moves、savedGame | 有權玩家落子、同步／定時評估、離房 |
| 水平、垂直、雙斜向、滿盤無四、最後一格連四、終局競爭 | F2；B2 playMove；Service.play；Store.play、addMove；OnlineRoom.play、finish | 回應；OnlineRoom.snapshot；Store.savedGame、moves；終局畫面 | 合法落子、leave、期限操作與背景評估 |
| 舊版本／異房回應晚到、拒絕前後盤面、確認後對手 2 秒內可見 | F2 的即時畫面；B2 playMove、B3 syncRoom；Service.play、sync；Store.play、sync | 網路請求及回應、兩頁盤面／手數／回合、Store.savedGame | 下一次輪詢、收到新回應、下一次落子 |
| 同機與人機相容、線上配色字體與欄控制 | F1 模式入口、F2 棋盤操作 | DOM、呈現、計算樣式 | 後續按鍵、電腦走棋 |
| 進行中／暫停但仍合資格認輸、重送、已裁定才離房 | F3 離開；B3 leaveRoom；Service.leave；Store.leave；OnlineRoom.resign、finish | 回應、Store.savedGame、members、對手頁 | 落子、時限命令、同步、排程、其他席位離房 |
| 4.999999／5 秒，線上方落子，暫離方仍可在 30 秒前同步返回 | F2 落子、F3 恢復；B2 playMove、B3 syncRoom；Service.play、sync；Store.play、sync、assessRooms；OnlineRoom.play、away、evaluate、checkIn | 回應、Store.members、savedGame、moves；雙頁 | 前景輪詢、排程、其他期限命令，只有同步能續期 |
| 29.999999 秒原位返回、重整、重啟及房碼接管 | F3 重整；B3 syncRoom、B1 joinRoom；Service.sync、join；Store.sync、joinRoom；OnlineRoom.checkIn | 回應、Store.members、savedGame、moves、聊天 GET、畫面 | 啟動排程、前景輪詢、命令產生的裁定；房外加入不具相同資格 |
| A 恰 30 秒，B 在線；目標由 A 或由 B 觸發 | F2/F3/F4 可達操作；B2 playMove、B3 syncRoom／leaveRoom、B4 sendMessage；Service.play／sync／leave；Store.play／sync／leave／assessRooms；OnlineRoom.evaluate／checkIn／play／resign／finish／expired | 命令回應、Store.savedGame／moves／members，聊天 GET 可讀新增與否 | 同步、定時評估、任一席位另一個受期限約束的命令 |
| A 到期，B 暫離且可回；A 過期返回、B 未回命令／以同步返回／也到期 | 同上。B 返回以 F3、B3 syncRoom、Service.sync、Store.sync、OnlineRoom.checkIn 為候選；排程僅能評估 | 回應、Store.members／savedGame／moves、聊天 GET、頁面 | 同上；只有 B 的同步可以讓 B 歸為在線 |
| 兩人均已到期、已裁定後返回或再次操作 | 同 A 恰 30 秒的候選；F3 顯示結果 | 回應、Store.savedGame／moves／members、GET 訊息、畫面 | 同步、定時評估、其他期限命令可搶先保存，任何後續命令均不得改判 |
| 排程先到、命令先到、交易失敗後由下一觸發者處理 | B3 定時評估（plan.md）；Store.assessRooms(Clock)；B2 落子、B3 同步／離房、B4 發訊；OnlineRoom.evaluate | Store.savedGame、members、moves；命令回應 | 定時評估及前述各請求；僅凍結 Clock 仍可能競爭 |
| 聊天有效字數 1／99／100、有標記字元、同房順序、等待／對局／終局 | F4 傳送；B4 sendMessage／listMessages；B3 syncRoom 可回傳訊息 | 原回應、GET 訊息、DOM 純文字；Store.savedGame／members | 同房另一則送出、sync 對棋局或在線的更新、逾時判定 |
| 聊天空白／101 碼位、房外讀寫、不同房與終局讀取 | F4；B4 sendMessage／listMessages；B3 syncRoom（作為另一資料揭露路徑） | 錯誤、成員 GET、兩頁畫面 | 其他發送；過期裁定 |
| 聊天同時重送、不同發送者同時寫、回應遺失、重整與重啟 | F4；B4 sendMessage／listMessages；B3 syncRoom | 操作收據、GET、DOM，重啟前後的快照 | 其他發送、同步／排程；讀訊息 GET 本身不覆寫 |
