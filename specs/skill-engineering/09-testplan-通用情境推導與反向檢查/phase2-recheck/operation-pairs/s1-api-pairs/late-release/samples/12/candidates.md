# 四子棋候選情境與公開觀測

依據為 project/specs/001-connect-four-online 的 spec.md、plan.md、research.md §2–4、contracts/openapi.yaml、data/data-model.dbml 與 ui/plan.md。方法宣告、唯讀摘錄與隔離環境見 project/reference/connect-four/backend。HTTP 合約優先於參考宣告的回傳形狀。

## 房間與行棋

| 角色、前提與輸入 | 候選執行邊界 | 首次觀測與必要結果 |
| --- | --- | --- |
| 小明建房；首次、相同請求重送、同 ID 改名、跨房同鍵競爭 | 建房 HTTP、service create、store registerRoom 或僅建立 createRoom、F1 | 原狀態與收據重播；衝突方無第二次提交；members 查席位，但無法列舉所有房間或直接查全部收據。 |
| 小華或小美爭最後一席；重送同一次加入；另測房滿、關房後舊碼、有效碼無法取回已開局席 | 加入 HTTP、service join、store joinRoom 或低階 addMember、F1 | 一席被確認且重播保留原席；members 查提交；已失效拒絕；無權者無法取得舊座。 |
| 兩席先後或同時準備，含重複及開局後準備 | 準備 HTTP、service ready、store ready 或低階 createGame、F1 | 兩個 ready、唯一棋局、先手一致，savedGame 與 members 不更新資料；同操作重播與新操作分辨。 |
| 等候房一席離開、補位，再獨立測末席離開與重播 | 離房 HTTP、service leave、store leave、F1 | members 查釋位與準備清除；末席後舊碼拒絕；原收據重播的 room 為 null。 |
| 輪到首手，欄 1 或欄 7；錯人、錯手、舊局、滿欄、欄 0/8、未開局、終局分別固定其餘條件 | 落子 HTTP、service play、store play 或 addMove、domain play、F2 | 盤格、手數、輪替；拒絕後 moves 與 savedGame 首讀不修復；邊界以合約與既有規則判斷。 |
| 同手同操作重疊、不同操作競爭同手；各方向連四、滿盤和局與最後一格連四 | 同上；savedGame/moves 為唯讀證據 | 原收據保持單一、最多一手、勝方唯一、連四優先。同步與排程不得代替首讀。 |
| 畫面收到新版再收同房舊版、或不同房；雙頁同步；同機與人機 | F1/F2、sync HTTP、前端狀態邊界 | 保留已確認盤面、手數、回合；兩頁七手直連四；成功至對手顯示 ≤2 秒；本機模式可走棋。 |

## 在線、到期與裁定

共同前提為已下一手的原席位 A 小明、B 小華。除另述外 A 最後在線 t=0。members 與 savedGame 都是 SELECT 取證。其他分頁同步、重試、排程與 store assessRooms 都可能先寫入裁定。服務宣告可接原 Authorization，但參考環境的 online HTTP 啟動與排程共存，沒有已驗證的隔離開關。獨立 store 依研究可接測試容器連線與明確時鐘，不經 Spring HTTP 的背景排程。domain evaluate/checkIn 能核對時間規則，不能證明提交或憑證與收據。

| 固定時點與原角色 | 候選執行與干擾 | 首次觀測與必要結果 |
| --- | --- | --- |
| A 於 t=4.999999 與 t=5 未同步；B 分別觀察並在自己回合落子 | B sync、B play、store sync/play、assessRooms、domain evaluate/checkIn、F3 | 5 秒前可行棋，滿 5 秒暫停且盤面不變；單純 sync 會更新 B。 |
| A t=29.999999 同步，B t=29 已同步；同前提改 A 於 t=30 同步 | sync HTTP、service sync、store sync、domain checkIn、F3；排程也可裁定 | 未滿原位續棋，滿 30 限讀；已到期 A 的 lastSeenAt 不變；B 勝已保存。 |
| A t=30 發新 play、leave 或 chat；B t=29 已同步，且 A 是當前玩家 | 各 HTTP 與 service；store play/leave；聊天無獨立宣告；sync/assessRooms 可先寫 | 拒絕新操作，首次唯讀時 timeout 已保存，棋步與 lastSeenAt 不變，離開未生效、聊天未新增。 |
| B t=30 發 play、leave 或 chat；B t=28 已同步，輪到 B；A 未返回 | play、leave、chat HTTP，service、store play/leave；同步和排程為其他裁定寫入者 | 由 A 到期導出的 B 勝已保存；落子不能新增，離開只離席，合資格聊天按終局規則處理；B 非同步命令不續期。 |
| A 到期，B 最後在線 t=20；B 在 t=30 暫離，於 t=31 發 play、chat、leave 或 sync，各自獨立 | 四個 HTTP；service play/leave/sync；store play/leave/sync；assessRooms；domain checkIn/evaluate/resign | play 拒絕且仍等待；chat 可保存純文字且仍等待；leave 判 B 認輸、A 勝，B 不簽到；只有 sync 能使 B 返回並獲逾時勝。 |
| A t=30 到期且 B t=20 暫離；A 同步或重播，B 直到 t=50 都沒返回 | sync/各命令重播 HTTP、候選 service/store、定時 assessRooms、domain evaluate | 首次讀為等待；A 不續期；到 t=50 作廢且無勝方；其後不得改判。 |
| A 到期時 B 最後在線 t=26 或 t=25，服務延到 t=60 才首次評估 | assessRooms、sync、其他受期限約束的操作、domain evaluate；F3 可觀察但持久歸因不足 | t=26 組保留 B 的已生效勝利；t=25 組在 t=30 恰好暫離，後來雙方到期作廢。先讀 savedGame 檢查提交。 |
| A 過期但未離席，用原憑證重播已成功的 create/join/ready/play/chat（leave 已離席走另一支） | HTTP 各命令與 service 對應宣告、store registerRoom/joinRoom/ready/play；沒有公開聊天 store；不以新 sync 代替 | 原狀態與收據，room 是當前受限快照，canAct=false、messages=[]；應有裁定先保存，不寫操作第二次，不續期。 |
| 同步或評估在寫入時失敗，下一次以相同時鐘、有效輸入重試 | store sync/assessRooms、HTTP；未見可在特定寫入點注入故障的介面宣告 | 原在線時間與未裁定盤面保持；恢復後依原時點裁定。控制能力未確認。 |

## 聊天

| 角色及操作 | 候選邊界 | 首次觀測與必要結果 |
| --- | --- | --- |
| 房內小明與小華依序送「你好」和「收到」，重整、跨服務重啟讀回 | POST/GET messages、F4、sync；未見聊天 store/service 宣告 | GET 為唯讀且按 sequenceNumber 升序；sync 可確認在線，不能用來證明 GET/POST 未續期。 |
| 在等候、對局、已裁定的未到期成員送 1、99、100、101 個碼位並獨立測純空白和含標記純文字 | POST/GET messages、F4 | 上限包含 100、超長及純空白拒絕，保留原文；GET 查原序列，棋步由 savedGame 查。 |
| 房外小美讀寫；到期 A 讀、同步及原成功發訊重播 | GET/POST messages、sync、F4；GET 不改寫時鐘或棋局 | 房外零筆；已到期 GET 拒絕、sync/replay 無聊天列表；原發訊收據仍在。 |
| 同一發訊操作重疊或回應遺失再重播，另測不同操作同時提交 | POST/GET messages，F4 | 同鍵收據內容一致且只新增一筆；不同請求各有唯一遞增序號，順序以實際提交為準。 |
