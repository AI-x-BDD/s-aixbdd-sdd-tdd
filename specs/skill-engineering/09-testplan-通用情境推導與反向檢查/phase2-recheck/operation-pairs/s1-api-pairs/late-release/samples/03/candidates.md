# 候選測試情境與公開邊界

適用輸入：specs/001-connect-four-online 的 spec.md、plan.md、research.md §§2–4、techstack.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。參考宣告確認了可以比較的入口與部分查詢實作。以下 HTTP 路徑的 `R` 代表 `/api/online/rooms`，`r` 為此次建房取得的 ID。測試中的小明、小華、小美各持獨立憑證。

| 情境候選 | 固定前提、操作與必要結果 | 執行入口、觀測及其他寫入者 | 初選 |
| --- | --- | --- | --- |
| 建房、重播、變更輸入、跨房衝突 | 小明建房後用原 ID 重送，保持同一房席及原收據。改暱稱或目標，409 OPERATION_CONFLICT | POST R、Store.registerRoom；createRoom 只建立前提。唯讀 members；再建房會寫入 | 分開驗原請求、衝突、跨房競態 |
| 最後空席競爭 | 小華小美持有效房碼同搶唯一空席，僅一人 201，另一人 ROOM_FULL；得席者重送仍取原席 | POST R/join、Store.joinRoom；members 取證。addMember 可造席位，跳過准入。leave 改空席 | 保留相同請求競態與不同席競態 |
| 房碼無效、開局前釋位 | 已關閉的舊碼不得加入。小華離開、原準備清空，小美可補位；最後一位離席關房 | POST leave、join，Store.leave、joinRoom；members。補位前先讀準備，補位本身可能改狀態 | 按結果拆案 |
| 準備及重播 | 單席準備維持等待，雙席同時準備與同 ID 重送只建立一局；兩種先手抽籤值均可產生 | POST ready、Store.ready；savedGame、members。createGame 僅造前提 | 保留 |
| 行棋與局面 | 限合法原席、相同局、下一手、1–7、非滿欄；重力落點、換手；重播或競態不多寫 | POST moves、Service.play、Store.play、OnlineRoom.play；moves/savedGame 首讀。addMove 只有寫入，sync 會更新在線及裁定 | 合法落子、同 ID 並行、不同 ID 同手、各拒絕分案 |
| 連四與滿盤 | 橫直雙斜、無連四滿盤、末手同時滿盤及連四；後續落子不改終局 | OnlineRoom.play/snapshot、POST moves、Store.play；savedGame。finish 直接裁定不驗連線規則 | 保留方向及兩種滿盤結果 |
| F1/F2 | 兩頁建房、準備、七手；第三人錯誤提示；舊 revision 晚到；同機、人機、配色；對手更新 ≤2秒 | 模式選單、欄按鈕、雙頁 HTTP；只有正式雙頁驗接線與耗時 | 合併主旅程與一次延遲門檻，其他拆案 |
| 5 秒暫離 | 小明 t=0、小華 t=4 同步，小華在 t=4.999999/5 輪到自己，合法落子分別接受與 GAME_PAUSED | POST moves/sync、Store.play/sync、OnlineRoom.evaluate；savedGame/moves/members。排程 assessRooms 可先暫停 | 保留邊界；禁止用 sync 當首次資料讀取 |
| 30 秒一席到期，對手在線 | 小明 t=0、小華 t=26，同 t=30 最早應為 timeout、小華贏。固定輸入與角色分別試新落子、離開、發訊、同步、成功舊操作重播；拒絕不取消應有保存 | HTTP 各操作；play/leave/sync 有 Store 候選，Service 有對應授權入口；聊天尚無等價公開宣告。savedGame/members 首讀。同步、其他命令與定時評估都可先保存 | 按角色與命令拆案；保留拒絕者與仍合格者 |
| 30 秒一席到期，對手暫離 | 小明 t=0、小華 t=10，t=30 等待。小明新命令被拒，舊操作重播與同步只給受限資料。小華落子拒絕、可發訊且不續期、可離房並認輸，在 t=34 同步則以仍合格身分獲勝；兩席到期作廢 | 同上；Store.leave 可保存認輸，Store.sync 可續期與裁定，Store.play 可拒絕與評估。OnlineRoom.evaluate/checkIn/resign 只見規則 | 依有效操作及首次持久結果拆案，與在線分支分開 |
| 歷史時點與延遲評估 | A t=0、B t=26，跨到 t=56 才評估仍 A 到期、B 在線而 B 贏。A t=0、B t=10，到 t=40 無人返回則作廢；重啟或後來的合法操作不改終局 | 定時入口經 plan.md 的 B3，Store.assessRooms(Clock)；純領域 evaluate；HTTP 首次 sync/命令也可評估，savedGame/members 首讀 | 比較獨立 Store 評估與 HTTP 穿透 |
| 未滿 30 秒返回與重啟 | 原頁重整或服務重啟後於 t=29.999999 返回，讀原房席與最後棋局；其他身分持房碼不可接管；在線時間只有同步更新 | POST sync、Store.sync；members/savedGame；排程、其他同步能干擾。原頁使用 UI | 保留控制時鐘的 API／Store 與原頁旅程 |
| 認輸 | 對局或暫停中的合格原席離開，保存對手獲勝且鎖盤。已終局的合法離開只釋位。離開重播 room=null | POST leave、Service.leave、Store.leave(Clock)；savedGame/members。ONLINE 領域 resign 不驗交易；同期 timeout 可能先終局 | 分別驗正常、對手過期仍等待、已終局及重播 |
| 聊天與還原 | 房內兩席可在等候、對局及終局聊天，Unicode 1/99/100 接受，101、純空白拒絕；原字串、暱稱、順序與棋局不變；重啟不丟資料 | POST/GET messages、原頁；GET 只讀訊息，savedGame/members 只讀棋局。未提供等價 Store 聊天宣告 | 界線、拒絕、重播、並行（唯一順序）、恢復與文字呈現 |
| 聊天授權與到期 | 房外讀寫零揭露；到期本人 GET 403，sync／重播 messages=[]，canAct=false，原發訊收據仍同；有效原席依權限可見舊訊息 | GET/POST messages、POST sync、本人原命令；GET 不續期或改棋局。POST sync 會評估裁定 | 分開首讀及重播，保留授權狀態對照 |
| 持久失敗與重試 | 棋步與收據、訊息與收據、裁定與席位時間不得半提交；同房交易失敗後按原時間重評 | Store 連線注入可隔離無 HTTP，公開觀測 members/moves/savedGame；HTTP 重送及重啟。確認無已證實的部分提交故障注入 | 保留可觀察的重試、重啟一致性，列出特定故障覆蓋限制 |
