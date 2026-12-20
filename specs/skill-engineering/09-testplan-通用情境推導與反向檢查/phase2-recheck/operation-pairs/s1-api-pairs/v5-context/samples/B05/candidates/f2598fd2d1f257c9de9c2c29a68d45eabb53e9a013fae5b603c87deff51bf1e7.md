# 四子棋線上雙人對戰｜合併前的情境候選

依據為 `specs/001-connect-four-online/spec.md`、`specs/001-connect-four-online/plan.md`、`specs/001-connect-four-online/research.md` §2–4、`specs/001-connect-four-online/contracts/openapi.yaml`、`specs/001-connect-four-online/data/data-model.dbml`、`specs/001-connect-four-online/ui/plan.md` 及 `reference/connect-four/backend` 的公開宣告。HTTP 一律採最新合約，參考檔僅證明已知候選及讀取能力。API 表中 create、join、ready、play、leave、sync、chat、list 指合約 operationId 對應操作。執行指目標操作，取證指結果觀測，干擾指可能提前評估或改寫結果的操作。

| 效果與未合併情境 | 執行候選 | 取證候選 | 干擾候選 |
| --- | --- | --- | --- |
| 初次建房、原請求重送、相同 ID 不同輸入、跨房共享收據鍵 | 建房 UI、HTTP create、Service.create、Store.registerRoom；Store.createRoom 僅建立基礎資料 | create 收據、Store.members | 其他建房／加入使用同憑證與操作 ID |
| 首次佔用第二席、房滿、未知碼、閉房碼、已在房、已開局第三人、兩人搶同一席、同一加入重送 | 加入 UI、HTTP join、Service.join、Store.joinRoom；Store.addMember 只直接新增指定席 | join 收據、Store.members | 其他 join、等候房 leave |
| 單方已準備、第二方準備／兩方交錯、第二方重送、先手各席、新操作再次準備、房外準備 | 準備 UI、HTTP ready、Service.ready、Store.ready；Store.createGame 只直接建立棋局 | ready 收據、Store.savedGame / members | 其他 ready、等候房 leave |
| 等候房有剩餘席清準備、補位、空房失效、離房重送 | 離開 UI、HTTP leave、Service.leave、Store.leave | leave 收據、Store.members、之後的 join | join、ready |
| 合法落子、重力、切換回合；錯玩家、舊手數、不同局、滿欄、欄 0/8、終局後再落、房外落子、同一手重送及同手不同 ID | 落子 UI、HTTP play、Service.play、Store.play、OnlineRoom.play；Store.addMove 僅寫棋步 | 原回應、Store.moves / savedGame、盤面 | 另一 play、leave、sync、定時評估 |
| 直、橫、雙斜勝、滿盤和局、滿盤最後一手連四、終局與後續操作 | 落子候選同上；OnlineRoom.finish 是指定裁定，並不執行該手 | 兩頁、HTTP 收據、Store.savedGame | leave、sync、定時評估 |
| 同房舊 revision 晚到、切換房後另一房舊回應到達、對手 2 秒內看見單手；同機／人機玩法入口及視覺 | F1／F2 模式與棋盤、任何房間快照回應、前景 sync | 畫面狀態、兩端共享的單調計時 | 其他輪詢或命令回應覆蓋畫面 |
| 對局或暫停時由有資格成員認輸、重送、已裁定後離開 | 離房 UI、HTTP leave、Service.leave、Store.leave、OnlineRoom.resign | Store.savedGame / members、收據、對手頁 | play、sync、定時評估、另一席 leave |
| 4.999 秒仍可行棋／5 秒暫停／超過 5 秒仍暫停；暫停中在線回合者落子 | HTTP sync、Service.sync、Store.sync、OnlineRoom.checkIn；定時入口 Store.assessRooms、領域 evaluate；HTTP play／Service.play／Store.play 可拒絕行棋並處理到期 | 首次回應、Store.members（只看最後確認時間）、棋盤 | UI 背景輪詢、排程、其他房內命令 |
| 未滿 30 秒原席返回、只一方返回／另一方仍離線、兩方未到期先後返回、重整、HTTP 重啟、房碼嘗試接管 | 返回 UI、HTTP sync、Service.sync、Store.sync、OnlineRoom.checkIn；join 只能嘗試准入 | sync 回應、Store.members / savedGame | 另一方 sync、排程、其他房內命令 |
| 一席正好 30 秒／超過 30 秒且對手在線，已到期的本人或具資格對手先操作；按 play、sync、leave、chat 分開，play 另區分可輪次及已到期輪次 | HTTP 四操作；Service.play / sync / leave；Store.play / sync / leave；Store.assessRooms 可單獨裁定；OnlineRoom.evaluate / checkIn 僅領域結果；無已證實聊天 service/store | Store.savedGame / members，原操作回應，消息 GET | browser poll、scheduler、其餘三個可提交裁定的操作 |
| 一席正好 30 秒、另一席 5–29.999 秒：等待；到期者 sync 無續期、落子／離房／聊天拒絕；未到期但仍離線者非 sync 操作不續期；其後該方 sync 返回或也到期 | 同上，需依各角色的資格與各動作自己的效果比較 | 同上；等待狀態看原回應，兩個唯讀 Store 無房間狀態欄 | 同上，尤其剩餘一方的 sync 能改成 timeout |
| 雙方同時達 30 秒、先後達 30 秒且無返回、逾期重試、結果已確認後再有其他命令 | 同上；離線兩方原身分均需測，定時判作廢分開 | Store.savedGame / members、原回應 | 同上；逾期同步若錯誤續期可把 void 改成 timeout |
| 尚未逾期的落子、離房、發訊、唯讀訊息不確認在線，只有同步能更新 | HTTP 各操作、已知 Service／Store 對應入口、OnlineRoom.checkIn 僅領域 | Store.members；離房後檢查仍在席者，離席自身公開查詢不再返回 | 任一頁的 sync、排程 |
| 聊天可在等候、對局、終局；消息有序、跨玩家同步、重整／重啟；純空白、1/99/100/101 碼位、標記字串、房外讀寫、重送及不同玩家並行送出 | F4、HTTP chat、HTTP list、HTTP sync 帶回訊息（同時可能改寫 presence）；沒有已知公開 D4 Store | list（唯讀訊息）、chat 收據、Store.savedGame / members、畫面 | 其他 chat、sync、排程 |
| 原收據與業務更新一同提交；競爭同一資源及已確認結果在重啟後可讀 | 前列各提交操作；底層 createRoom / createGame / addMove 單寫入不等價 | 公開唯讀查詢、原請求重播、重啟後同步 | 跨房／同房其他命令、排程；無有據的交易中斷控制入口 |
