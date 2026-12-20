# 四子棋線上雙人對戰測試候選

依據為功能的 [規格](project/specs/001-connect-four-online/spec.md)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI 規劃](project/specs/001-connect-four-online/ui/plan.md)、[系統分析](project/specs/001-connect-four-online/plan.md) 與 [研究 §3–4](project/specs/001-connect-four-online/research.md)。下列是依操作和受影響結果整理、尚未合併的候選。服務、領域、資料存取名稱依本專案參考宣告，須待實作確認行為；HTTP 與畫面為待建介面。

| 情境 | 執行目標操作的候選 | 唯讀證據候選 | 可另行產生、修復或遮蔽結果的候選 |
| --- | --- | --- | --- |
| 新房及同憑證同操作重送；不同內容或跨房沿用 ID | 建房表單、POST rooms、Service.create、Store.registerRoom | Store.members；回傳收據 | Store.createRoom 可寫房與原席；不同房的建房或准入可競逐同一收據鍵 |
| 最後一席競爭、相同加入重送、房滿、房碼已關或不存在、對局中不能接管 | 入房表單、POST rooms/join、Service.join、Store.joinRoom | Store.members；回傳原收據 | Store.addMember 可分配席；leave 可釋位；ready 可改變准入狀態 |
| 首席準備、第二席開局、同時準備、重送、兩種先手 | 準備按鈕、POST ready、Service.ready、Store.ready | Store.members、Store.savedGame；回傳原收據 | Store.createGame 可建局；等候 leave 可重設準備；sync 可能回傳或改寫後續狀態 |
| 未開局離開、重送、清除準備與補位、關房 | 離開房間、POST leave、Service.leave、Store.leave | Store.members；授權回應與已失效房碼的後續加入 | 加入會重新分配席；其他離開會再次清除準備或關房 |
| 合法落子、換手、重力、連四各方向、和局及滿盤連四優先 | 棋盤欄位、POST moves、Service.play、Store.play、OnlineRoom.play | Store.moves、Store.savedGame、OnlineRoom.snapshot | Store.addMove、Store.createGame、OnlineRoom.finish；leave、期限評估亦可產生其他終局 |
| 錯人、手數、棋局 ID、滿欄、越界、終局落子、房外落子 | POST moves、Service.play、Store.play、OnlineRoom.play（棋局內規則）；畫面只能操作啟用欄位 | Store.moves、Store.savedGame；回應 | sync、排程、評估、leave 可先改變局勢；其他玩家可落下一手 |
| 同時落同一手：相同操作 ID；不同 ID 同一手；終局重送 | POST moves、Service.play、Store.play | Store.moves、Store.savedGame；兩份回應與收據 | Store.addMove 的棋步約束、其他玩家落子或定時裁定；OnlineRoom.play 只驗記憶體規則 |
| 雙頁同步、晚到版本、跨房回應、2 秒門檻 | 棋盤與同步回應套用、POST sync、Service.sync、Store.sync | 兩頁實際盤面與回合、各回應版本；Store.savedGame | 較新輪詢可能修復錯誤畫面；操作回應可帶快照 |
| 4.999999 秒仍在線、5 秒暫離及停走、期限前原頁返回、重啟 | 原頁重整及輪詢、POST sync、Service.sync、Store.sync、OnlineRoom.checkIn；OnlineRoom.away、expired、evaluate 提供規則比較 | Store.members、Store.savedGame；原頁及各自快照 | 排程 → Service.assessRooms → Store.assessRooms；後續兩席 sync；moves、leave、POST messages 受 30 秒裁定規則約束 |
| 30 秒：先到期者發 moves／leave／messages，對手在線、仍離線有期限、雙方到期 | POST moves、leave、messages；Service.play、leave；Store.play、leave；messages 的服務與 store 宣告未提供 | Store.members、Store.savedGame、Store.moves、GET messages | sync、另一席命令、排程與 Store.assessRooms 可補裁定；OnlineRoom.evaluate／finish 可算或設記憶體結果 |
| 30 秒：仍有資格者發 moves／leave／messages，對手到期；仍在線與暫離分開 | POST moves、leave、messages；Service.play、leave；Store.play、leave | Store.savedGame、Store.moves、Store.members、GET messages；命令回應 | sync 可使角色回到在線，定時或其他受約束命令會另行保存應有裁定；OnlineRoom.resign、finish 會產生其他局面 |
| 30 秒：過期原席 sync、在線席 sync、尚可返回對手先回來、另一席到期、雙方到期 | 原頁輪詢、POST sync、Service.sync、Store.sync、OnlineRoom.checkIn；背景裁定另有 Store.assessRooms、OnlineRoom.evaluate | Store.members、Store.savedGame、回應 | 任一同步會補裁定且可能續期；排程、受期限約束的命令也可先裁定 |
| 遊戲中主動離開、暫停但仍合格時離開、離開重送及終局保留 | 離開確認、POST leave、Service.leave、Store.leave、OnlineRoom.resign | Store.savedGame、Store.moves、Store.members；原離開收據 | play 可連四、sync 或定時評估可先終局，OnlineRoom.finish 可設定記憶體結果 |
| 終局與合法落子／認輸／到期競合 | POST moves、leave、sync、messages；Service.play、leave、sync；Store.play、leave、sync、assessRooms；OnlineRoom.play、resign、evaluate、finish | Store.savedGame、Store.moves、Store.members；各命令回應 | 排程、重送、另一席同步或命令會補狀態；由第一份唯讀證據和各命令回應區分 |
| 聊天成功、碼位 99／100／101、空白、原樣字串、重送及順序、跨頁及重啟 | 聊天畫面、POST messages（未有聊天服務或 Store 公開宣告） | GET messages；Store.savedGame、Store.members 讀棋局及時限；sync 快照可讀消息但可改房 | 另一席 POST messages 可加訊息；同步可補裁定、掩蓋先前未保存的期限效果 |
| 房外聊天讀、寫及透過 sync 繞過 | 第三個頁面、GET／POST messages、POST sync、Service.sync、Store.sync | HTTP 錯誤、原兩席 GET messages | 任何仍有會籍的席可以合法讀寫；以獨立憑證防止把原席操作當成房外 |
| 既有模式與線上外觀 | 模式選單的同機雙人、人機對戰、線上雙人與棋盤 | 畫面文字、盤面、控制狀態、計算樣式 | 雛形狀態可改顯示，不能提供正式應用的整合證據 |
