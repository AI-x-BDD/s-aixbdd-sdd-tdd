# 測試情境候選

依據為 `specs/001-connect-four-online/{spec.md,plan.md,research.md,techstack.md,contracts/openapi.yaml,data/data-model.dbml,ui/plan.md}`。下表分別保留合併前的可達條件及可區分結果。時間以最後在線為原點；「首讀」指命令回應後、沒有其他寫入者介入的第一次公開唯讀觀察。

| 故事／來源 | 候選情境、輸入與觀察 | 候選公開邊界 |
| --- | --- | --- |
| US1 FR-001/002/016 | 小明建房及同操作重送，保留房碼、席位與原收據；小華加入後原操作重送，保留原席；小美及阿仁搶一空席，只准一人；已滿等候房拒絕；關閉房碼及庫中不存在的房碼皆拒絕；沿用操作 ID 換輸入得衝突 | 建房與加入 HTTP、service create/join、store registerRoom/joinRoom；members 首讀；createRoom/addMember 可造資料但略過完整准入／收據 |
| US1 FR-003/016 | 一席準備仍無局；雙席準備僅一局；同操作及新操作重送不換棋局／先手；兩席準備交錯；可選紅或黃先手 | ready HTTP、service ready、store ready；savedGame 首讀；createGame 只寫棋局 |
| US1 FR-004/005/006/016 | 第 1 手欄 1 落底；同欄重力；兩份第 1 手同 ID 只一棋；異 ID 同回合至多一棋；錯玩家、舊手數、舊局、滿欄、欄 0/8、未開局及終局，各固定其他條件 | moves HTTP、service play、store play、OnlineRoom.play；moves/savedGame 首讀；addMove 只寫資料 |
| US1 FR-006 | 直、橫、兩種斜向、42 手和局、42 手連四優先；終局之後拒絕第 8 手，保留結果 | moves、OnlineRoom.play/snapshot；兩頁終局；finish 直接指定結果不驗規則 |
| US1 FR-004 SC-002 | 同房 rev9 後送 rev8；另房回應晚至；兩前景頁由 HTTP 成功至對手見新棋與回合 ≤2 秒 | 瀏覽器、真 HTTP；sync 只驗伺服器快照，無法驗畫面丟棄 |
| US1 FR-007/016 | 等候小明已準備、小華離開，清準備，小美補位；最後離房使原碼 404；相同離開重送不釋放新席 | leave HTTP、service leave、store leave；members 首讀；join 核對房碼 |
| US1 FR-017/018 | 同機紅黃輪替、人機應手與鎖輸入；線上棋盤、深藍背景、紅黃、系統字體 | 瀏覽器 |
| US2 FR-009/010 | A 最後 0 秒，B 4 秒同步：4.999999 秒可動，5 秒拒落倚且暫停；A 29.999999 秒可由原憑證返回，30 秒只能讀裁定；房碼無法接管 | sync、moves、service sync/play、store sync/play、OnlineRoom.evaluate/checkIn；members/moves/savedGame 首讀 |
| US2 FR-008/010 | 雙方在線 B 離開由 A 勝；A=0、B=10，30 秒 B 尚未到期但離線，B 直接 leave 判 B 認輸，A 獲勝且 B 未刷新；若 A=0、B=26，30 秒 B 已有逾時勝，離房保留 timeout | leave、service leave、store leave；savedGame 首讀；resign 可判但缺期限與授權；members 只能讀有效席 |
| US2 FR-010/011/015 | A=0、B=26，在 56 秒才評估，仍為 B 逾時勝；A=0、B=10，30 秒先等待，B 在 39 秒同步後 B 勝，沒有同步在 40 秒作廢；同時到期作廢；重啟保留原已確認棋、回合與時間 | sync、service sync、store sync、store assessRooms、OnlineRoom.evaluate/checkIn；savedGame 首讀；雙頁重整與服務重啟 |
| US2 FR-010/016 | A=0（到期發起者）B=26（在線且下一手），30 秒 A 新 play/leave/chat 拒絕仍須保存 B timeout；交換為 B 發起各合法命令（play 仍拒、leave 成功不改判、chat 仍具權限）；A=0、B=10 分別由 A 或尚未到期 B 操作，仍等待，B 的 chat 或 play 不會使其返回；B leave 適用認輸 | HTTP、service play/leave、store play/leave；chat 只證實 HTTP；sync/assessRooms 可改寫；savedGame/members/moves 首讀 |
| US2/3 FR-013/016 | 保存原成功 ready、join、create、play、chat 的回應，A 到期後用原憑證重送，原狀態／收據、受限現況、未刷新；A 到期 30 秒時 B 暫離或在線的差別；離席重送 leave 只回收據；另一憑證不能重取 A 的收據 | 原 HTTP 命令、適用的 service/store 重送入口；savedGame/members 首讀；未證實 store 暴露訊息與受限快照 |
| US3 FR-012/013/014/015/016 | 兩份訊息順序與發者跨重整／重啟；等候、對局、暫離、終局仍有權者讀寫；外人 GET/POST 分別拒絕；空白、1、99、100、101 碼位（含補充平面字元）；重送、兩個不同訊息同時寫；原樣顯示標記；到期後 GET 禁讀，sync/重播空清單 | GET/POST messages、sync、瀏覽器；GET 對有權者唯讀；未有 B4/D4 公開服務或 store 寫入宣告 |
| 跨故事 FR-015/016 | 已提交棋步、狀態或訊息跨重啟；若收據或受保護寫入其一失敗，回滾兩者再試；評估提交遇錯可重做；未證實故障注入與競賽中的請求順序控制 | HTTP、store 公開讀取、同容器重啟、獨立 store 評估；不能用等待重試結果推斷原交易已提交 |
 
B3 定時排程、同步與合約要求於回應前裁定的命令都可能成為寫入者。公開讀取是 `OnlineRoomStore.members/moves/savedGame`，依 research §3 的 SELECT 摘錄可首先取證；GET messages 只查聊天。HTTP context 啟用 online 排程，advance 只改時鐘。直接 store 可在不啟動 HTTP context 的隔離環境使用相同 MySQL；需先完成遷移且關閉啟動遷移用的 context。OnlineRoomService 無完整建構與交易接線證據，OnlineRoom 領域無提交及憑證。可選 store 的同角色命令測資料效果，另保留 HTTP 與 UI 保護；不能據此宣稱已證明 HTTP 單請求寫入，B4 亦沒有已證明的等價寫入入口。
