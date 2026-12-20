# 四子棋線上雙人對戰：未合併情境候選

規劃輸入：唯一規格為 `specs/001-connect-four-online/spec.md`。同目錄有 plan、techstack、research、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md，無 notification/plan.md 或既有 testplan.md。以下引用其檔名均指該功能目錄。版本皆為待建。

## 語意基線

FR-005 的拒絕維持盤、手數及結果用於行棋錯誤。續局期限是獨立規則：合約 info 與 moves 明定，應有裁定須在受影響操作回應前保存，即使操作遭拒。以相同合法原席、已開局、滿 30 秒、對手在線、欄與手數合法為例，拒絕並保持棋盤是兩個處理方式的共同點。拒絕後仍保存 in_progress 的處理違反合約，僅拒絕且保存 timeout 合規。尚可返回的對手若仍離線，先等待；其同步返回後勝出，兩人皆到期則作廢。只有同步更新最後在線。單一拒絕同時碰到多個錯誤時，文件未指定所有錯誤碼優先序，保留可確定的拒絕及保存斷言。UI 錯誤訊息以已規劃文字核對。未發現阻礙必要斷言的未決項目。

## 候選公開邊界

代號保留 plan 的介面 IDs。下表在選案前保存各情境，不因後續合併而省略其他角色。W 為依同一業務操作執行，R 為唯讀取證，I 為其他可能寫入者，P 為部分效果或授權證據不足。

| 可達情境與具體前提 | 候選公開邊界與初步結論 | 保護結果與來源 |
| --- | --- | --- |
| 新訪客小明建立空房 | W F1 建房、B1 createRoom、Service.create、Store.registerRoom；P Store.createRoom 缺收據；R members、savedGame | 產生房碼、一席、waiting、重播不增房；FR-001/016，OpenAPI createRoom，D1 |
| 小華持有效房碼，小美爭唯一剩餘席 | W F1 加入、B1 joinRoom、Service.join、Store.joinRoom；P addMember 不含房碼及收據；R members；I leave 可釋位 | 只能一筆成功、另一筆拒絕、兩席；FR-002/016，D1 active_seat |
| 不存在房碼、閉房碼、已滿等候房及已開局房 | 同上；F1 顯示理由；以獨立房或單一狀態對比，不以房外訪客替合法原席 | 404 或 409 與合法席位不變；FR-002/007/011，OpenAPI joinRoom |
| 同一加入操作重送，或同操作 ID 改內容 | B1、Service.join、Store.joinRoom；R members；I leave 與其他 join；F1 僅顯示 | 原收據及席位，改 payload 拒絕；FR-016，D1 收據鍵與摘要 |
| 小明先準備及小華次準備，重複小華請求 | W F1 準備、B1 markReady、Service.ready、Store.ready；P createGame 只開局；R members、savedGame；I 其他準備與離房 | 兩個旗標獨立、唯一空盤及共同先手；FR-003/016，D1/D2 |
| 等候房兩席，一位已準備，另一位離開後小美加入 | W F1 離開、B3 leaveRoom、Service.leave、Store.leave；I join、ready；R members、savedGame | 清準備、可補位；FR-007，D1 |
| 最後一人離開已存在的房 | 同上；後續 join 僅驗房碼失效；members 可看釋位 | 關房、舊碼失效、相同操作回原收據；FR-007/016 |
| 合法空盤第一手及同欄第二手 | W F2 落子、B2 playMove、Service.play、Store.play；P OnlineRoom.play 限規則、Store.addMove 缺公開資格及收據；R moves、savedGame、members；I sync、assessRooms、leave、其他落子及聊天 | 最低空格、唯一手序、換手；FR-004/005，D2 |
| 錯玩家、錯手數、滿欄、越界、已終局，各自固定其他欄位 | 同上；F2 停用控件，直接 B2 可發實際拒絕請求；R moves、savedGame | 拒絕且盤面/手數/既有終局不變；FR-005，OpenAPI playMove |
| 共享一手的同 operationId 重疊；不同 ID 競爭同一手 | W B2、Service.play、Store.play；F2 防重按；P domain、addMove；R moves、savedGame；I 額外落子與續局 | 相同 ID 重播一筆、不同行為只一方有效；FR-016、SC-003，D1/D2 |
| 七手直線、橫線、左右斜線、無連四滿盤、有連四且滿盤 | 同上；P domain 可驗純計算；I leave、期限、其他晚到落子都可與終局競合 | 唯一正確結果及一致兩頁；FR-006、SC-001 |
| 同房 revision 9 晚收到 revision 8；其他房晚到快照 | W F2 公開頁面及 HTTP 回應；I 同步、操作回應、前端重整；B3 只產生快照；Store 不驗畫面 | 保留盤、手數及回合；FR-004、UI §3.4 |
| 兩前景頁面本機無延遲 | W F2、B2、B3 的真實兩頁；Store/domain 不能量時間 | 確認後 2 秒看到對手盤及新回合；NFR-001/SC-002 |
| 原房兩席在玩，距上線 4.999999 秒及 5 秒 | W B3 sync、Service.sync、Store.sync；獨立時間處理 Store.assessRooms，P OnlineRoom.evaluate/checkIn；I F3 輪詢、排程及手動同步；R members、savedGame | 未滿可行棋，達門檻暫停，留原盤；FR-009/010，D3 |
| 仍在線的當前玩家於對手正好暫離時落子 | W B2、Service.play、Store.play；P domain eval/play、addMove；I B3 sync 可展開/修復暫停，定時 assess、leave；R moves、savedGame、members | 拒絕不行棋亦不續期；FR-009/010，OpenAPI playMove |
| 原離線者於 29.999999 秒同身分同步返回；另測服務重啟 | W F3 原頁返回、B3、Service.sync、Store.sync；P OnlineRoom.checkIn；I 排程只評估、自動輪詢可能先返回；R members、savedGame；join 不能取代 | 兩席仍合資格時恢復原位、盤、回合，只有來訪者續期；FR-010/011/015，D3 |
| A 達 30 且 B 在線，A 自己回房同步 | W B3、Service.sync、Store.sync；P domain checkIn；I assess、其他人的 sync、play、leave、chat；R savedGame/members；GET messages 只讀訊息 | 保存 B 的 timeout，A 不續期，A canAct=false；FR-010/016、D3 |
| A 達 30 且 B 在線，B 同步 | 同上候選；固定位為 B，在 B 入內時需判已到期 A 並可續期 B | 同上結果，只有 B lastSeen 更新；FR-010，OpenAPI sync |
| A 達 30，B 暫離但未到期，A 回房同步；B 隨後回房，同前提另案讓 B 也到期 | 同上 W；B 返回唯有 sync；assessRooms W 僅時間裁定；I 上述所有寫入；R savedGame/members | 先 in_progress/paused、A 不續期；B 合法返回勝，雙方到期 void；FR-010，D3 |
| A 達 30 且 B 在線、輪 A，A 用有效棋步請求 | W B2、Service.play、Store.play(Instant)；P OnlineRoom.play/evaluate、addMove；I scheduler/assessRooms、B3 sync（任一原席）、其他 B2/B3 leave/B4 chat；R savedGame/moves/members | 拒絕且在回應前保存 B timeout，無棋步、無續期；FR-010，OpenAPI info/playMove |
| A 達 30 且 B 在線、輪 B，B 用有效棋步請求 | 同上但不能用輪錯 A 代替；同樣 timeout，B 棋步不得入帳 | FR-009/010/016，OpenAPI info/playMove |
| A 達 30、B 在線，A 發 Leave；同前提 B 發 Leave | W F3 確認、B3、Service.leave、Store.leave(Clock)；P Domain.resign/finish/evaluate、addMember 釋席替代不成立；I assess、sync、play、chat；R savedGame/members | A 拒絕仍須保存 B timeout；B 可退出，既有 timeout 勝方保留；FR-008/010，OpenAPI leave |
| A 離線但未到期，B 在線，A 發 Leave；另正常對局 A 發 Leave | 同上但資格及時間不同；需保留認輸整合；R savedGame/members | B resignation，無續期；FR-008/010，OpenAPI leave |
| A 達 30 且 B 在線，A 發合法文字；同前提 B 發合法文字 | W F4（自動同步干擾）、B4 POST；未列 Store/Service chat 公開命令；R GET messages、members、savedGame；I scheduler、sync、play、leave 及第二個聊天請求 | 到期 A 被拒，必要 timeout 已保存；B 隔離驗可確定部分，合約允許有權席終局聊天；FR-010/012/013/016，OpenAPI info/messages |
| A 最後在線尚未達期限，合法聊天；合法落子、離房分別不得續期，測 lastSeen 原值 | 聊天 B4，落子及離房上列 W；以 members 直接讀有保留席位的最後在線；I sync、排程；離房釋席後目前 members 只回仍有效席位，無法讀離房者舊值 | 對可讀的原席紀錄驗 lastSeen，不把釋席等同續期；FR-010 |
| 無任何玩家送請求而自動暫離、到期、回滾後重評 | W Store.assessRooms；P OnlineRoom.evaluate、排程透過未提供公開評估方法的 Service；I sync/play/leave/chat；R savedGame/members；應用啟用排程可觀察結果但不憑最終態歸因 | 無使用者仍按同一時間規則提交、終局不改；plan B3，FR-009/010，research §3 |
| 合法純文字兩方向、99/100/101 Unicode 碼位、純空白、標記字元 | W F4、B4 POST；R GET messages；I 同房並行聊天、sync/leave/期限；無聊天 Store/Service 宣告 | 身分、內容、序位、盤及輪替不變；FR-012/013/014/015，D4 |
| 房外 visitor 持房碼但無席位，GET 或 POST 聊天、同步、加入已開局房 | W B4 讀寫、B3 sync、B1 join、F4 房外頁；R 成員 GET 的原清單；I 合法成員聊天 | 不洩漏、不追加、不接管；FR-011/013，SC-005 |
| 聊天重送同操作、兩合法成員同時發送、已確認後重啟 | W B4，F4 顯示；R GET messages；I 原頁重整會運行 sync，不能用它在首次持久化觀測前代替 GET | 單次生效、有序、不掉訊息；FR-015/016，D4 |
| 同機/人機入口、深藍系統字體及紅黃棋 | W F1/F2 的使用者操作；API 不能證明原模式或樣式；參考僅有依賴和聲明 | 可進入及落子、指定樣式；FR-017/018，UI §2/3 |
