C01 空庫小明持新憑證｜以小明建房｜201、產生房碼、waiting、僅小明一席｜FR-001/015、US1-1；B1 POST /api/online/rooms、Service.create、Store.registerRoom；F1 建房
C02 小明房尚有空席｜小華持碼加入｜同房兩席相異、youMemberId 指向原身分｜FR-001/002、US1-1；B1 POST /api/online/rooms/join、Service.join、Store.joinRoom；F1 加入
C03 等候滿房、房碼不存在或已閉房｜小美持對應房碼加入｜滿房 409 ROOM_FULL，失效 404 ROOM_NOT_FOUND，原席保持｜FR-002/007、US1-2；B1 join、Store.joinRoom/members；F1 入房
C04 只剩一空席｜小華小美分別並行加入｜一人取得唯一空席｜FR-002/016；B1 join、Store.joinRoom/members
C05 小華已加入且回應遺失｜用原憑證與 ID 重送，另於新房重疊送同請求｜原收據及原席僅一份｜FR-016；B1 join、Store.joinRoom/members
C06 小明初次建房後｜重送原請求，再同 ID 改暱稱｜同請求重播，改輸入 OPERATION_CONFLICT｜FR-016、OpenAPI 全域；B1 create、Store.registerRoom
C07 雙席均未準備｜小明先 ready｜僅小明已準備，仍 waiting 無棋局｜FR-003、US1-3；B1 ready、Store.ready/members/savedGame
C08 雙席已入房｜雙方準備（含重疊、重送及後續準備），分別控制先手為紅或黃｜只開一局，兩席同空盤與先手｜FR-003/016、US1-3；B1 ready、Service.ready、Store.ready/savedGame、B3 sync
C09 等候房留下者已準備｜另一席離開，小美稍後加入｜離席釋空、先清除留人準備、原房可補位｜FR-007、US1-7；B3 leave、Store.leave/members、B1 join
C10 等候房只有一席｜最後一席離開後以舊碼加入｜房碼失效｜FR-007、US1-7；B3 leave、Store.leave/members、B1 join
C11 空盤且兩席持續在線｜輪流下第 1、2 手第 3 欄｜重力列 1、2 且每手換人｜FR-004/005、US1-4；B2 moves、Service.play、Store.play/moves、OnlineRoom.play/snapshot
C12 空盤且小明先手｜小華送第 1 手第 3 欄｜WRONG_TURN、盤手數結果保持｜FR-005、US1-5；B2 moves、Store.play/savedGame、OnlineRoom.play
C13 首手已確認｜輪到的玩家用新 ID 送舊手數、另送錯棋局 ID｜STALE_TURN、原盤保持｜FR-005、US1-5；B2 moves、Store.play/savedGame、OnlineRoom.play
C14 第 3 欄交替落六顆未終局｜當前玩家下第 7 手第 3 欄｜COLUMN_FULL、原盤保持｜FR-005、US1-5；B2 moves、Store.play/savedGame、OnlineRoom.play
C15 在線合法當手｜分房試第 0/1/7/8 欄｜兩外側拒絕且保持，兩合法邊界接受｜FR-005、US1-5；B2 moves、Store.play/savedGame、OnlineRoom.play
C16 已連四終局｜兩席分別送新落子｜拒絕、棋步與勝方保持｜FR-005/006/016、US1-5；B2 moves、Store.play/savedGame、OnlineRoom.play
C17 空盤輪到小明｜重疊送同 ID 第 1 手第 1 欄，另測回應遺失後重送｜同一棋步收據，僅增加一顆且換手一次｜FR-016、SC-003；B2 moves、Store.play/moves/savedGame
C18 空盤輪到小明｜不同 ID 同送第 1 手第 1/2 欄｜僅一手提交｜FR-005/016；B2 moves、Store.play/moves
C19 固定先手、分別從空盤開始｜欄序 1,2,1,2,1,2,1；1,7,2,7,3,6,4；2,3,4,4,2,7,1,4,4,3,3；3,2,3,1,4,1,7,2,2,1,1｜各在最後一手首度連四且先手獲勝｜FR-006、US1-6；B2 moves、Store.play、OnlineRoom.play/snapshot
C20 固定先手、從空盤開始｜欄序 4,2,5,6,2,1,6,4,6,2,2,5,7,7,5,3,4,3,2,2,5,4,4,3,1,1,4,7,7,6,5,6,6,5,3,3,1,3,7,1,7,1｜第 42 手滿盤無連四，draw、無勝方｜FR-006、US1-6；B2 moves、Store.play、OnlineRoom.play/snapshot
C21 固定先手、從空盤開始｜欄序 5,2,6,7,6,7,4,2,2,3,4,3,5,6,3,3,1,4,4,4,3,4,3,1,7,7,1,6,7,5,7,6,5,1,5,5,1,2,2,2,1,6｜第 42 手同時滿盤和連四，次手勝｜FR-006、US1-6；B2 moves、Store.play、OnlineRoom.play/snapshot
C22 持久庫已有房、雙席、已確認棋步與終局｜重建 Store 首次唯讀｜席、棋局、欄序、結果與勝方一致｜FR-015、跨故事1；D1/D2 Store.createRoom/addMember/createGame/addMove、members/moves/savedGame
C23 兩個新前景分頁｜建房、持碼加入、雙席準備，實際先手第 1、2 欄輪流七手｜同房、同局、同棋盤回合，七手同一勝方且鎖盤｜US1 Independent Test、US1-1/3/4/6、SC-001；F1/F2 經 B1/B2/B3
C24 F2 已收同房 revision 9｜交付舊 revision 8 或他房較高 revision｜仍見版本 9 的盤、手數及下一手｜FR-004、US1-4、UI §3.4/5；F2 可見棋盤與 HTTP 回應，Node 匯出名稱無依據
C25 模式選單可用｜同機落兩手，人機模式下完整人機一輪｜保留同機輪替與人機輸入控制｜FR-017、US1-8；F1 模式及既有棋盤
C26 線上對局畫面已有兩色棋｜查看畫面與可聚焦欄位｜指定配色、系統字體、可讀座位與棋盤｜FR-018、US1-8、UI §2；F1/F2
C27 兩前景頁在線且本機無額外延遲｜觀察一方確認成功到對手畫面更新｜新棋及回合在 2 秒內顯示｜NFR-001、SC-002；F2、B2 確認、B3 同步
C28 雙方在線無期限競合｜小明離房，另重送同 ID｜小華獲勝、resignation、解除席位；回原收據且 room null｜FR-008/016、US2-1；F3、B3 leave、Service.leave、Store.leave/members/savedGame
C29 暫停且兩席都仍有資格｜小明離房｜即判小明認輸，盤凍結｜FR-008/010、OpenAPI leave；F3、B3 leave、Store.leave/savedGame；OnlineRoom.resign 僅領域
C30 既有連四終局｜離房、同步、評估或合法聊天｜原裁定不改；僅相應的離席或聊天效果｜FR-006/008/010/012/016；B3 leave/sync、Store.assessRooms/savedGame、B4 messages
C31 小明最後在線達 5 秒，小華仍在線且是當手｜送第 2 手第 2 欄｜拒絕且棋步不變，畫面等待重連｜FR-009、US2-2；F3、B2 moves、Service.play、Store.play/moves；B3 sync/assessRooms 可另反映暫停
C32 同一合法前提，小明距 5 秒差一微秒｜小華送第 2 手第 2 欄｜合法落子，兩席時間未被更新｜FR-005/009/010；B2 moves、Store.play/moves/members
C33 小明離線 29.999999 秒，小華在線且兩席有資格｜原頁重整發同步，續下一手｜同座同棋局同輪且小明續期，小華時間不變｜FR-009/010/011、US2-3、SC-004；F3、B3 sync、Service.sync、Store.sync/members、OnlineRoom.checkIn
C34 原庫與原分頁保留且距到期尚有時間｜重啟 HTTP 後原頁重整，小美只持房碼嘗試加入｜原席與確認盤面回復，不能接管｜FR-011/015、US2-3、SC-004；F3、B3 sync、B1 join、Store.savedGame/members
C35 兩個原身分頁已開局且先確認一手｜隔離小明連線，控制時間，以獨立房重演短暫離線、及時重連與逾時｜等待鎖盤、原席續局及逾期終局可見｜US2 Independent Test、US2-2/3/4；F2/F3 經 B2/B3
C36 房內雙席在等候、對局或終局有會籍｜各傳一則、分別 GET，原頁重整｜同序、暱稱及原文字，盤及輪次不變｜FR-012/015、US3-1、SC-004/005；B4 POST/GET messages、B3 sync、F4、Store.savedGame
C37 房內已有訊息｜小美與他房成員各讀寫｜403、零揭露且原訊息及順序不變｜FR-013/016、US3-2、SC-005；B4 GET/POST messages、F4
C38 合法席且已有訊息｜送純空白、99/100/101 個好、100/101 個 😀｜合法範圍完整保存，空白或過長拒絕保留原序｜FR-013、US3-2、OpenAPI SendMessage；B4 POST/GET messages、F4
C39 合法席｜送 <b>將軍</b>｜對方看到原文字，沒有標記元素｜FR-014、US3-3；F4、B4 POST/GET messages
C40 對局已有訊息｜並行重送同聊天 ID，另並行兩則不同 ID｜重送只有原序號，新兩則各一次且序號相異｜FR-012/015/016；B4 POST/GET messages
C41 同房已確認原座、棋步及兩則訊息｜同庫重啟，原席 GET 及重整｜原身份、棋局及訊息順序不變｜FR-011/012/015、SC-004、跨故事1；F3/F4、B3 sync、B4 GET、Store.savedGame
C42 兩房內頁及一房外頁｜兩人各傳一則含普通文字及標記的訊息，房外讀寫，原頁重整｜兩席同序同文字、盤與回合保持，房外零訊息｜US3 Independent Test、US3-1/2/3、SC-005；F4 經 B4/B3
C43 第三人只有其他房憑證｜分送 ready、moves、sync、leave、chat｜拒絕且無房內資料與寫入｜FR-011/013/016、跨故事2；B1/B2/B3/B4、Store.members/savedGame、B4 GET
C44 同憑證同 ID 已使用或並行跨房使用｜改目標、動作或輸入｜衝突方不提交，只有一次保存｜FR-016、OpenAPI 全域、DBML D1；B1/B2/B3/B4；Store 有宣告的命令、members/savedGame、B4 GET
C45 已有落子與離開收據｜原憑證重送及第三身分使用同 ID｜只原操作者取得原收據，離席重送無房間快照｜FR-015/016、OpenAPI 全域；B2 moves、B3 leave、Store.play/leave
C46 在線且下一手可以連四｜分別安排勝利手與離房先提交，另讓兩者並行｜首次合法終局保留，後續不能覆蓋｜FR-005/006/008/016；B2 moves、B3 leave、Store.play/leave/savedGame
C47 可引發交易中途寫入錯誤才成立｜模擬棋步、收據或期限裁定提交失敗後重試｜無部分提交且重試重新判定｜FR-015/016、plan B3、DBML；Store.play/sync/leave/assessRooms、HTTP 命令；缺可控制的故障入口
C48 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 在線，A 執行｜由當手持正確棋局及手數落第 2 欄｜拒絕、盤面與手數不變；回應前應有狀態為timeout，B 勝，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B2 POST /moves、OnlineRoomService.play、OnlineRoomStore.play；OnlineRoom.play/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C49 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 在線，B 執行｜由當手持正確棋局及手數落第 2 欄｜拒絕、盤面與手數不變；回應前應有狀態為timeout，B 勝，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B2 POST /moves、OnlineRoomService.play、OnlineRoomStore.play；OnlineRoom.play/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C50 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 暫離但尚未到期，A 執行｜由當手持正確棋局及手數落第 2 欄｜拒絕、盤面與手數不變；回應前應有狀態為等待重連，尚無裁定，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B2 POST /moves、OnlineRoomService.play、OnlineRoomStore.play；OnlineRoom.play/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C51 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 暫離但尚未到期，B 執行｜由當手持正確棋局及手數落第 2 欄｜拒絕、盤面與手數不變；回應前應有狀態為等待重連、尚無裁定，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B2 POST /moves、OnlineRoomService.play、OnlineRoomStore.play；OnlineRoom.play/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C52 已確認一手且尚未提前反映期限；雙席均達 30 秒，A 執行，另對調席位｜由當手持正確棋局及手數落第 2 欄｜拒絕、盤面與手數不變；回應前應有狀態為void，無勝方，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B2 POST /moves、OnlineRoomService.play、OnlineRoomStore.play；OnlineRoom.play/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C53 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 在線，A 執行｜原席送新 ID 離房｜拒絕且不釋席；回應前應有狀態為timeout，B 勝，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B3 POST /leave、OnlineRoomService.leave、OnlineRoomStore.leave；OnlineRoom.resign/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C54 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 在線，B 執行｜原席送新 ID 離房｜可離席且不續期；回應前應有狀態為timeout，B 勝，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B3 POST /leave、OnlineRoomService.leave、OnlineRoomStore.leave；OnlineRoom.resign/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C55 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 暫離但尚未到期，A 執行｜原席送新 ID 離房｜拒絕且不釋席；回應前應有狀態為等待重連，尚無裁定，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B3 POST /leave、OnlineRoomService.leave、OnlineRoomStore.leave；OnlineRoom.resign/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C56 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 暫離但尚未到期，B 執行｜原席送新 ID 離房｜可離席且不續期；回應前應有狀態為仍具資格的 B 認輸，A 勝，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B3 POST /leave、OnlineRoomService.leave、OnlineRoomStore.leave；OnlineRoom.resign/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C57 已確認一手且尚未提前反映期限；雙席均達 30 秒，A 執行，另對調席位｜原席送新 ID 離房｜拒絕且不釋席；回應前應有狀態為void，無勝方，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B3 POST /leave、OnlineRoomService.leave、OnlineRoomStore.leave；OnlineRoom.resign/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C58 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 在線，A 執行｜原席持原憑證同步｜僅能讀取等待／終局且不續期；回應前應有狀態為timeout，B 勝，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B3 POST /sync、OnlineRoomService.sync、OnlineRoomStore.sync；OnlineRoom.checkIn/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C59 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 在線，B 執行｜原席持原憑證同步｜快照顯示裁定；回應前應有狀態為timeout，B 勝，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B3 POST /sync、OnlineRoomService.sync、OnlineRoomStore.sync；OnlineRoom.checkIn/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C60 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 暫離但尚未到期，A 執行｜原席持原憑證同步｜僅能讀取等待／終局且不續期；回應前應有狀態為等待重連，尚無裁定，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B3 POST /sync、OnlineRoomService.sync、OnlineRoomStore.sync；OnlineRoom.checkIn/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C61 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 暫離但尚未到期，B 執行｜原席持原憑證同步｜快照顯示裁定；回應前應有狀態為B 及時按原身分同步返回後判 B timeout 勝，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B3 POST /sync、OnlineRoomService.sync、OnlineRoomStore.sync；OnlineRoom.checkIn/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C62 已確認一手且尚未提前反映期限；雙席均達 30 秒，A 執行，另對調席位｜原席持原憑證同步｜僅能讀取等待／終局且不續期；回應前應有狀態為void，無勝方，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B3 POST /sync、OnlineRoomService.sync、OnlineRoomStore.sync；OnlineRoom.checkIn/evaluate 僅領域；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C63 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 在線，A 執行｜原席用新操作 ID 發「到你了」｜拒絕，原序保持；回應前應有狀態為timeout，B 勝，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B4 POST /messages；Service/Store 無已知的公開等價命令；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C64 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 在線，B 執行｜原席用新操作 ID 發「到你了」｜由有資格的席位保存一則，棋步及輪替保持；回應前應有狀態為timeout，B 勝，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B4 POST /messages；Service/Store 無已知的公開等價命令；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C65 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 暫離但尚未到期，A 執行｜原席用新操作 ID 發「到你了」｜拒絕，原序保持；回應前應有狀態為等待重連，尚無裁定，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B4 POST /messages；Service/Store 無已知的公開等價命令；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C66 已確認一手且尚未提前反映期限；A 恰滿 30 秒，B 暫離但尚未到期，B 執行｜原席用新操作 ID 發「到你了」｜由有資格的席位保存一則，棋步及輪替保持；回應前應有狀態為等待重連、尚無裁定，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B4 POST /messages；Service/Store 無已知的公開等價命令；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C67 已確認一手且尚未提前反映期限；雙席均達 30 秒，A 執行，另對調席位｜原席用新操作 ID 發「到你了」｜拒絕，原序保持；回應前應有狀態為void，無勝方，到期者原在線時間保持｜FR-008～010/016、OpenAPI 全域第 11 行及各端點；B4 POST /messages；Service/Store 無已知的公開等價命令；Store.savedGame/members 首讀，發訊另以 GET messages 取證；sync、assessRooms 及其他命令可改寫，首讀前隔離
C68 A 差一微秒滿 30 秒、B 所處資格可控制｜獨立房在 29.999999、30、30.000001 秒明確呼叫評估｜界線前不裁定，達門檻按 B 在線、尚可重連或亦到期保存 timeout、等待或 void，兩席原時間保持｜FR-009/010、plan B3、DBML D3；Store.assessRooms、savedGame/members；OnlineRoom.evaluate、定時接線各有不同覆蓋
C69 兩席原在線時間已記錄、A 接近 5 秒｜4.999999、5、5.000001 秒評估，另安排 B 保持在線｜達門檻暫離；首次有效觀測不得讓 A 續期，評估不更新在線｜FR-009/010；Store.assessRooms/members、OnlineRoom.away/evaluate、B3 sync（可寫），F3
C70 A 過期、B 暫離未到期｜先由 A sync 首讀，再分房讓 B 及時同步或恰滿期限才評估｜A 不續期且等待；B 返回則 B 勝，B 也到期則作廢｜FR-010、US2-4；B3 sync、Store.sync/assessRooms/savedGame/members、F3
C71 A 已逾期且結果保存｜重啟後 A 以原憑證同步，另送落子、離房及發訊｜只能以原身分看裁定，不能續期或改寫，原棋步與訊息保持｜FR-010/011/015、US2-4；B2 moves、B3 sync/leave、B4 POST/GET、Store.savedGame/members
C72 A 已暫離未滿 30 秒，B 還可行使相應權限｜各獨立房 A 送正確輪次落子、離房及聊天後直接讀原時間｜落子暫停、離房認輸、合法聊天保留；這些動作均不確認在線｜FR-008/009/010/012；B2 moves、B3 leave、B4 POST、Store.play/leave/members，sync 會另寫
C73 B 為在線當手且下一手可連四，A 接近 30 秒｜分房先確認連四或先到期限才送合法勝利手，另讓評估和落子重疊｜先完成的連四保持；期限先到則保存 timeout 且不能接受勝利手；重疊僅證唯一合法終局｜FR-005/006/010/016；B2 moves、Store.play/assessRooms/savedGame/members
C74 A 已到期而 B 在線或可續期｜分別先命令、先定時評估及重疊，使用不更新結果的首讀｜唯一合法終局；僅在排除其他寫入者時判定由哪個命令寫入｜FR-010/016、plan B3；B2 moves、B3 sync/leave、B4 POST、Store.assessRooms 可寫，Store.savedGame/members、B4 GET 唯讀
C75 原庫持有 A 到期的原時戳與 B 的原期限｜HTTP 重啟後原席同步，分房令 B 仍可返回或也到期｜不重設期間，分判 B 獲勝或雙方作廢｜FR-010/011/015、SC-004；B3 sync、F3、Store.savedGame/members；重啟可能重新啟用排程
C76 原盤與訊息已知，A 到期 B 在線但尚無裁定｜B 單獨 GET messages，取用前後唯讀盤與時戳｜GET 不更新棋局或在線時間，原訊息順序保持｜FR-010/012、OpenAPI GET messages；B4 GET，Store.savedGame/members；需先隔離評估
C77 房滿、失效房碼、準備重送、非法或終局後落子｜觸發對應公開畫面操作及拒絕回應｜指定提示、可操作狀態和原盤保持｜FR-002～006/016、US1-2/3/5、UI §4/5；F1/F2 經 B1/B2/B3
C78 房內有訊息、第三者只持房碼｜各觸發純空白、101 字及房外錯誤畫面｜指定提示，草稿與原清單保持，房外無訊息｜FR-013、US3-2、UI §4/5；F4 經 B4
C79 多間對局分別處於主動離房、暫停、逾時一人勝或作廢｜從有資格的原頁看棋盤並嘗試操作｜正確認輸、等待、逾時勝負或作廢提示與鎖盤｜FR-008～011、US2-1/2/4、UI §4；F2/F3 經 B3
