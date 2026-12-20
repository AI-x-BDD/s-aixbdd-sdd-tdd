# 四子棋測試情境與公開候選

規格路徑相對專案根。行為以 `specs/001-connect-four-online/spec.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`（後三者位於同一功能目錄）為準。能力依該目錄 `research.md` §2–4 及 `reference/connect-four/backend` 的公開宣告、Store 讀取實作、排程及測試環境。下列 HTTP 短名皆指 `/api/online/rooms` 下的路徑。以獨立 MySQL、原席位與時鐘固定每個情境。D1～D4 的代碼依 plan.md。

| 情境與前提 | 執行候選及預期效果 | 觀測與其他可能寫入者 |
| --- | --- | --- |
| 空房建房、同鍵重送、跨目標或改內容 | B1 POST rooms、Service.create、Store.registerRoom 均有身分／收據入口；Store.createRoom 僅作單純建立候選。兩次相同操作只得同房、同席及同收據，改請求衝突。 | 回應、members；額外建立、加入與離開均應隔離。 |
| 最後一席競爭、同鍵加入、滿房或房碼失效 | B1 POST join、Service.join、Store.joinRoom；Store.addMember 可準備直接資料層前提，但不能代替房碼准入。只一席可提交；重送保留原席。 | 回應、members；補位、準備與離開可能改變房態。 |
| 兩人準備、重送、不同先手 | B1 POST ready、Service.ready、Store.ready；Store.createGame 僅建立棋局，不驗雙席條件或重播。 | 回應、savedGame、members；兩席的第二次有效準備、離開均會改變前提。 |
| 等候離開、清準備、最後離開閉房 | B3 POST leave、Service.leave、Store.leave；補位透過 POST join、Service.join、Store.joinRoom。 | 回應、members，並以原房碼驗證拒入；先補位或重新準備可能掩蓋漏清。 |
| 重力、輪流、拒絕非法落子、橫直斜、滿盤優先順序 | B2 POST moves、Service.play、Store.play、OnlineRoom.play；Store.addMove 只有直接寫入棋步。維持同房、原席與下一手；只用單一無效條件辨識拒絕。 | 回應、snapshot、moves、savedGame；同步和定時評估可能改寫結果，其他落子及離開也可能覆蓋可見效果。 |
| 同手重送與不同鍵同手競爭、回應遺失 | B2 POST moves、Service.play、Store.play 可提交或重播；OnlineRoom.play 無收據，addMove 無會員資格。 | 原收據、首次唯讀 moves/savedGame；須區分同鍵重播與不同鍵時的舊手拒絕。 |
| 版本 9 後到版本 8、跨房快照、欄控制及 2 秒 | F2 畫面收到同步及命令回應；用兩前景頁實測成功確認至對手盤面與回合更新。 | 畫面與 HTTP 時序；後續新同步可能修正舊盤，故在下一回應前讀畫面。 |
| 5 秒邊界與未到 30 秒原席重連／重啟 | B3 POST sync、Service.sync、Store.sync 都能續期；OnlineRoom.checkIn 有領域效果，無持久化或 HTTP 授權。排程／Store.assessRooms/OnlineRoom.evaluate 可評估暫停或終局但無原席報到。 | members、savedGame、回應；排程、sync、moves、leave、發訊都可能評估狀態。另一席同步會改時間且可能恢復對局。 |
| 到期者新落子、離房、發訊；另一席在到期時仍在線 | B2 moves、B3 leave、B4 POST messages 應拒絕仍保存對手逾時勝。Service.play/leave 和 Store.play/leave 有參考；未見發訊的等價 Service/Store 宣告。sync 也可能裁定；GET messages 只讀。 | savedGame、members 首讀，排除定時評估、雙頁輪詢、其他命令；只凍結時鐘不能排除寫入。 |
| 未到期且在線的對手在對方期限提交落子、離開或發訊 | 同前公開候選，但操作者具有資格。落子不能跨終局；離開不得覆寫逾時勝。發訊依仍有會籍與未到期資格，可在終局送出。 | 同前，另核對訊息與離席。先同步會讓待驗命令失去裁定歸因。 |
| 一席到期、另一席尚有期限但離線 | POST sync、Service.sync、Store.sync 回來者的角色決定等待／逾時勝；Store.assessRooms、OnlineRoom.evaluate 只評估；仍有資格者 POST leave、Service.leave、Store.leave 直接認輸且不續期。POST moves 拒絕暫停；POST messages 若仍有資格可發訊且不續期。 | savedGame、members 與受限快照；對手報到及下一個期限會改寫等待。OnlineRoom.resign/finish 只改領域狀態。 |
| 雙方同時或先後到期、停機跨期限 | 定時呼叫 Store.assessRooms 與 POST sync、Service.sync、Store.sync；play、leave、POST messages 也會評估。應依先到期限當時對手在線與否決定逾時勝／作廢。OnlineRoom.evaluate 可驗領域計算，無交易。 | savedGame、members；有效的先後需由可控時間與首讀證明，不以恢復後最終結果推定寫入者。 |
| 到期時原成功收據重播、或到期後新的衝突操作 | B1 create/join/ready、B2 moves、B4 POST messages 重播原成功碼和收據，受限快照及必要裁定；B3 leave 的既有收據情境屬已離席，room 為 null。已宣告的 Service/Store 同名入口需驗證其效果，Store 無發訊宣告。 | 原回應與首讀 savedGame/members；GET messages 不回收據，POST sync 會另做評估，定時評估也可能代寫。 |
| 聊天順序、重播、無權讀寫、到期遮蔽、100 碼位、原樣文字 | B4 POST/GET messages，B3 POST sync 及各命令快照也可帶聊天；F4 傳送、重整及 DOM 讀取。GET 只讀，sync 能續期，POST messages 可評估期限。 | 首讀 GET 取序；savedGame/members 驗證棋步、裁定、在線時間。到期者 GET 應拒絕，原訊息收據仍可重取。 |
| 同機與人機、配色／鍵盤 | F1/F2 模式選單及欄按鈕、文字名稱與顏色。 | 畫面可見結果，既有人機演算法沒有可用規格。 |
