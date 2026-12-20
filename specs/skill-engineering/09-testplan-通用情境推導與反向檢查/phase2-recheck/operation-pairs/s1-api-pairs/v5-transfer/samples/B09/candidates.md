# 四子棋線上雙人對戰測試候選

依據為 [規格](project/specs/001-connect-four-online/spec.md)、[分工](project/specs/001-connect-four-online/plan.md)、[研究 §2–4](project/specs/001-connect-four-online/research.md)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)與[畫面規劃](project/specs/001-connect-four-online/ui/plan.md)。以下是合併前的候選。服務、領域及 Store 只取得參考宣告與部分查詢實作。

| 情境與受保護效果 | 執行目標操作的候選 | 首次觀測候選 | 其他寫入／可能掩蓋 |
| --- | --- | --- | --- |
| 訪客建房、建房回應遺失後原身分重送 | F1 建立房間；B1 POST /api/online/rooms；OnlineRoomService.create；OnlineRoomStore.registerRoom；createRoom 僅建房及席位 | 建房回應、F1、members | 原操作重送可補上未完成的建立；第二次查詢無法證明首筆收據 |
| 有空位加入、無效、已關、已滿、已開局、第三人競爭最後空位、同 ID 重送、改輸入衝突 | F1 加入房間；B1 POST /api/online/rooms/join；OnlineRoomService.join；OnlineRoomStore.joinRoom；addMember 只新增席位 | 加入回應、F1、members | 另一入房者可填空位；離房可釋放席位；sync 回傳當前快照 |
| 首次準備、雙方準備的先後或重疊、重送與僅一次開局 | F1 準備；B1 POST /api/online/rooms/{roomId}/ready；OnlineRoomService.ready；OnlineRoomStore.ready；createGame 只建局 | 準備回應、F1/F2、members、savedGame | 另一人的準備或後續重送可開局；等候離房可清除準備 |
| 有剩餘者的等候離房、補位及最後離房 | F1/F3 離開房間；B3 POST /api/online/rooms/{roomId}/leave；OnlineRoomService.leave；OnlineRoomStore.leave | 離房收據、members、F1、舊房碼加入的拒絕 | 再離房可關房；join 可填回空席；sync 為有狀態操作 |
| 合法落點、錯誤玩家／手數／棋局、滿欄、越界、終局、各方向連四、滿盤和局、滿盤同時連四 | F2 欄按鈕；B2 POST /api/online/rooms/{roomId}/moves；OnlineRoomService.play；OnlineRoomStore.play；OnlineRoom.play；addMove 僅保存棋步，finish 僅設定結果 | 原回應、F2、OnlineRoom.snapshot、moves、savedGame | 另一手、重送、離房、sync、assessRooms 能改寫局面或結果 |
| 同手的相同 ID／不同 ID、終局手回應遺失、落子與離房競合 | F2/F3；B2 moves／B3 leave 的上述完整路徑；OnlineRoom.play／resign 只有記憶體 | 雙原回應、moves、savedGame、可歸屬原操作的收據 | 最後一個命令、同步、排程、重送；只看最終結果無法證明處理次序 |
| 版本新舊、跨房回應、對手同步 2 秒 | F2 雙頁與前景同步；B2 moves 寫入，B3 POST /api/online/rooms/{roomId}/sync 取得新快照並報到；Vue 畫面可接收控制順序的 HTTP 回應 | 原頁面實際盤面、手數與回合；到達和渲染時間 | 後續輪詢可把錯誤回退蓋掉 |
| 5 秒前、恰好及超過；5 秒後仍未達 30 秒，合法在線行棋者落子應暫停 | F2/F3；B2 moves 的 HTTP、service、store；B3 sync 的 HTTP、service、store；OnlineRoom.evaluate／checkIn；定時 assessRooms | moves、savedGame、members；原回應及 F3 | 原分頁輪詢、對手 sync 或排程可先暫停；sync 可能續期恢復 |
| 30 秒前回來／重啟、恰好或已逾期的原席位同步 | F3 重整；B3 sync 的 HTTP、service、store；OnlineRoom.checkIn（只有領域）；定時 assessRooms／OnlineRoom.evaluate 只評估 | 原 sync 回應、members、savedGame、F3 | 原分頁輪詢可先續期；對手 sync 或排程可先寫 timeout 或 void；晚到的 sync 可掩蓋漏寫 |
| 到期者為當回合操作者，moves 首先處理，對手在線 | F2（畫面可能先鎖）；B2 moves HTTP、OnlineRoomService.play、OnlineRoomStore.play；OnlineRoom.play 與 evaluate 分開 | 拒絕回應後立即 savedGame、members、moves | sync、leave、chat 或定時 assessRooms 先／事後完成 timeout；sync 還可能續期 |
| 到期者為對手，在線且輪到自己的席位以 moves 首先處理 | 同上；在線者操作者與逾期者交換，權限仍有效 | 拒絕回應後立即 savedGame、members、moves | 同上 |
| 到期者本人以 leave 首先處理；在線對手以 leave 首先處理 | F3 確認；B3 leave HTTP、OnlineRoomService.leave、OnlineRoomStore.leave；OnlineRoom.resign／evaluate 分開 | 拒絕或離房收據；立即 savedGame、members | sync 或 assessRooms 可先寫 timeout，後續 leave 不能曲解成完成裁定；任一方先離開可先寫 resignation |
| 到期者本人以 chat 首先處理；在線對手以 chat 首先處理 | F4 傳送；B4 POST /api/online/rooms/{roomId}/messages；現有參考沒有等效公開 chat 命令 | 原回應、立即 savedGame、members、GET /api/online/rooms/{roomId}/messages | sync／assessRooms 可先後補裁定；其他房內成員可新增訊息 |
| 一席過期、另一席暫離，等待其同步返回成為勝方；其不回且到期則作廢 | B3 sync HTTP、OnlineRoomService.sync、OnlineRoomStore.sync；定時 OnlineRoomStore.assessRooms；OnlineRoom.evaluate／checkIn；F3 | 原回應、members、savedGame；F3；savedGame 只讀局的裁定 | sync 本身續期；定時掃描可先寫 void；不能以最後一個讀取者歸因 |
| 暫離席位的 leave、chat 嘗試不得更新最後在線；終局後的操作不得改判 | F3/F4；HTTP leave／messages／sync／moves；已知的 service 和 store leave／sync／play；assessRooms；domain evaluate/checkIn/finish | members、savedGame、moves、訊息清單、原回應 | sync 或自然進時、離房造成活動席位不可再從 members 讀出；排程可先寫終局 |
| 訊息順序、跨頁讀取、重整、重啟、99／100／101 碼位、空白、房外讀寫、重送、標記字面 | F4 傳送與讀取；B4 POST／GET /api/online/rooms/{roomId}/messages；B3 sync 僅為快照兼報到；沒有具名的 D4 公開資料方法 | GET 訊息為唯讀；原回應、雙方 F4 文字、savedGame 的棋步及結果 | sync 可推進棋局生命週期；合法其他玩家可插入一筆訊息；重送可掩飾首筆未保存 |
| 保留同機、人機與線上外觀 | F1 選單、F2 棋盤；沒有已知同機／人機公開後端入口 | 真頁的色值、字體、棋步及回合 | 無其他目標寫入者；人機下法依原有規則 |
