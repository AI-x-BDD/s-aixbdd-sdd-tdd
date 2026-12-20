C01 新訪客小明、無房；以暱稱建房；回 201、新房碼和第一席，重送同一請求保留同房同席同收據；FR-001/016、B1 合約；F1 建房、POST /api/online/rooms、OnlineRoomService.create、OnlineRoomStore.registerRoom（createRoom 僅建置資料）。
C02 小明等候；小華以產生的房碼加入；兩個不同席，同一加入重送回小華原席及原收據；FR-001/002/016、US1-1；F1 加入、POST /api/online/rooms/join、OnlineRoomService.join、OnlineRoomStore.joinRoom。
C03 已兩席的等候房；小美持正確房碼加入；409 ROOM_FULL，不新增成員；FR-002、US1-2、B1 合約；F1 加入、POST /api/online/rooms/join、OnlineRoomService.join、OnlineRoomStore.joinRoom。
C04 房碼格式合法但不存在，或來自已關閉房；小美加入；兩種都 404 ROOM_NOT_FOUND，UI 顯示房碼無效；FR-002/007、US1-2；F1 加入、POST /api/online/rooms/join、OnlineRoomService.join、OnlineRoomStore.joinRoom。
C05 房只剩一空席；小華和小美持各自憑證同時加入；僅一位取得空席，另一位房滿，唯讀確認兩席；FR-002/016、D1；POST /api/online/rooms/join、OnlineRoomService.join、OnlineRoomStore.joinRoom，members 唯讀。
C06 同一加入已成功；用同憑證與 ID 改暱稱、目標房或操作類型；409 OPERATION_CONFLICT，原席與新目標房不變；FR-016、合約總則、D1 收據；POST join/ready、Service 對應命令、Store 對應收據命令。
C07 兩人等候且無人準備；小明準備並重送；只有小明準備且 game 為空；FR-003/016、B1；F1 準備、POST ready、OnlineRoomService.ready、OnlineRoomStore.ready，members/savedGame 唯讀。
C08 兩人已加入；雙方準備交錯，第二份確認請求重送；恰一局空盤、同先手同 game.id；FR-003/016、US1-3；F1 準備、POST ready、OnlineRoomService.ready、OnlineRoomStore.ready，savedGame 唯讀；createGame 僅低階建置。
C09 已準備兩人等待的可達前提為一人已準備、另一人尚未準備；任一方離開，重送後才由小美加入；空席可補、留下的準備被清除，重送不影響新席；FR-007/016、US1-7；F1/F3 離開與加入、POST leave/join、Service.leave、Store.leave（members 首讀）。
C10 只剩一位等候成員；離開再用舊房碼加入；房已關閉且舊碼失效；FR-007/016、US1-7；F1/F3、POST leave/join、Service.leave、Store.leave。
C11 兩獨立頁尚未進房；小明建房、小華加入、雙方準備、依先手交替選欄 1,2,1,2,1,2,1；兩頁同房同局、各自座位不同、同盤同勝方，勝後全欄停用；US1 Independent Test、SC-001；F1→F2 原生操作，串接 B1/B2/B3。
C12 空盤由先手開始；第 1 手第 1 欄、次手同欄；棋子分別位於列 1 和 2、手數逐次加一、輪替一次每手；FR-004/005、US1-4；F2 欄位、POST moves、Service.play、Store.play、OnlineRoom.play，moves/savedGame 唯讀。
C13 空盤輪到先手；另一位送第 1 手第 1 欄；409 WRONG_TURN，未新增棋步、結果不變；FR-005、US1-5；POST moves、Service.play、Store.play、OnlineRoom.play，savedGame 唯讀。
C14 已下兩手且輪到請求者；同一正確棋局送第 1 手，另以曾未屬此房的 gameId 送正確手數；各自 409 STALE_TURN，盤面、手數及結果不變；FR-005、US1-5、B2；POST moves、Service.play、Store.play；領域 play 無跨棋局驗證。
C15 第 3 欄合法交替疊滿六顆；當前玩家下第 7 手第 3 欄；409 COLUMN_FULL，保存盤面與結果不變；FR-005、US1-5；POST moves、Service.play、Store.play、OnlineRoom.play，F2 滿欄停用可觀測。
C16 合法當前玩家及手數；送第 0 欄、第 8 欄，並比對第 1 與第 7 欄的合法邊界；越界 400 INVALID_COLUMN 且盤、手數與結果不變；FR-005、US1-5、B2；POST moves、Service.play、Store.play、OnlineRoom.play。
C17 已七手直連四，兩席在線；下一位送新 ID 的第 8 手；409 GAME_FINISHED，保存原盤、原手數及勝方；FR-005/006/016、US1-5；POST moves、Service.play、Store.play、OnlineRoom.play，savedGame 唯讀。
C18 進行中第 1 手；同一人同時送兩次同 ID 同欄同手數；同收據、只增加 1 顆且只換手一次；FR-016、SC-003；POST moves、Service.play、Store.play（moves/savedGame 首讀）。
C19 進行中當前手；同一合法玩家以不同 ID 向兩欄同時送同手數；只確認一手，另一請求拒絕，盤面只出現勝出欄位；FR-005/016、D2；POST moves、Service.play、Store.play（moves 首讀）。
C20 首手可控；以欄序 1,1,2,2,3,3,4 落子；第 7 手橫連四判先手勝；FR-006、US1-6；POST moves、Service.play、Store.play、OnlineRoom.play，F2 結果。
C21 首手可控；依序下 1,2,1,2,1,2,1；第 7 手立即直連四、同一結果鎖盤；FR-006、US1-6、SC-001；F2 及 POST moves、Service.play、Store.play、OnlineRoom.play。
C22 首手可控；依序下 5,5,5,4,4,6,6,6,3,1,2,1,6；第 13 手形成上升斜線，先手勝；FR-006、US1-6；POST moves、Service.play、Store.play、OnlineRoom.play。
C23 首手可控；依序下 4,4,4,1,6,3,3,3,7,5,3,2,5；第 13 手形成下降斜線，先手勝；FR-006、US1-6；POST moves、Service.play、Store.play、OnlineRoom.play。
C24 已依欄序 4,7,7,5,1,7,6,1,6,4,4,6,1,5,6,7,7,6,1,7,6,1,1,4,5,5,5,4,2,3,2,5,3,3,3,2,3,4,2,2,3 填 41 格；第 42 手下第 2 欄；滿盤無連四、draw 且無勝方；FR-006、US1-6；POST moves、Service.play、Store.play、OnlineRoom.play，F2 和局。
C25 已依欄序 1,3,3,1,5,5,6,4,4,3,5,4,2,5,1,6,4,1,1,1,4,7,2,6,3,7,3,2,6,5,6,6,3,2,5,7,7,7,7,2,4 填 41 格；第 42 手下第 2 欄；滿盤同時連四，connect_four、後手勝；FR-006、US1-6；POST moves、Service.play、Store.play、OnlineRoom.play。
C26 同房回應已到 revision 9；再交付 revision 8 並另驗不同房的回應；畫面保留新版棋盤、手數、回合及欄位權限；FR-004、US1-4、UI §3.4/5；F2 畫面、同步與命令回應接收路徑，無已具名的前端模組入口。
C27 兩頁前景同機連線且無附加延遲；確認一手成功後量至對手呈現該手與新回合；每次都在 2 秒內；NFR-001、SC-002；F2 雙頁、POST moves/sync。
C28 模式選單；進入同機雙人並各下一手；同機紅黃輪替仍可用；FR-017、US1-8；F1 選單→同機棋盤。
C29 模式選單；進入人機並下一手；電腦行棋期間停用輸入並完成其回合；FR-017、US1-8；F1 選單→人機棋盤。
C30 兩位玩家已開局；觀察雙色席位和棋盤、用鍵盤選欄；深藍、紅黃、系統無襯線及可聚焦欄位；FR-018、US1-8、UI §2；F1/F2。
C31 同房有合法席位及房外憑證；房外人嘗試 ready/moves/leave/sync；拒絕、無房內快照、狀態不變；FR-011/016、各合約；對應 POST、Service/Store 命令供各自層級驗證。
C32 對局至少一手，兩席在線；一人確認離開再重送；對手獲勝、棋步不變，重送回原收據與空 room；FR-008/016、US2-1；F3、POST leave、Service.leave、Store.leave，savedGame 唯讀；OnlineRoom.resign 僅領域。
C33 已因 5 秒未確認而暫停，離開者仍在 30 秒期限內；離線席據原憑證直接離開；判認輸給另一席、棋步不變、且離開不當作同步；FR-008/010、B3 leave；POST leave、Service.leave、Store.leave，savedGame/members 唯讀；OnlineRoom.resign 無期限與交易。
C34 已連四終局；仍具會籍者以新操作 ID 離開；離開生效、原終局與勝方不變，重送仍原收據；FR-008/016、B3 leave；POST leave、Service.leave、Store.leave，members/savedGame 唯讀。
C35 輪到在線席；對手離最後確認為 4.999999 秒；在線席送合法落子；仍可行棋；FR-005/009、D3；F2、POST moves、Service.play、Store.play；OnlineRoom.away 僅時間判斷，members/savedGame 唯讀。
C36 輪到在線席；對手離最後確認恰 5 秒或 5.000001 秒；在線席送合法落子；409 GAME_PAUSED、盤面與手數不增；FR-009、US2-2；F3 等待、POST moves、Service.play、Store.play；sync/assessRooms/OnlineRoom.evaluate 可得暫離，非拒絕該命令。
C37 輪到剛暫離且未到期的席；原憑證在 5 秒後直接下合法的一手；盤棋不增加、命令不當成回房；FR-009/010；POST moves、Service.play、Store.play，members/savedGame 唯讀；sync 是真正確認在線。
C38 B 在線、A 已暫離但 29.999999 秒；A 用原分頁先隔離、再重整同步；原席原盤原回合恢復，B 可見相同變化；FR-009–011/015、US2 Independent Test、SC-004；F3→POST sync、Service.sync、Store.sync；OnlineRoom.checkIn 僅領域。
C39 有已確認落子，A 離線而 B 續期；關閉並重啟同一隔離資料庫上的 HTTP 服務，A 在期限內以原憑證同步；房間、席、棋步、輪替及結果保存，房碼不能接管；FR-011/015、US2-3、SC-004；F3、POST sync/join、Service.sync、Store.sync（savedGame 與 members 先唯讀）。
C40 A 到期、B 在線；T=30 秒 A 原憑證 POST sync，另試剛越界；確定 timeout、B 勝，A 可讀但不續期與行棋；FR-010、US2-4、B3 sync；F3、POST sync、Service.sync、Store.sync；assessRooms 另可寫終局，OnlineRoom.checkIn 僅領域，members/savedGame 首讀。
C41 A 到期、B 在線輪到 A；A 在 30 秒提交本來合法的落子；拒絕、棋步不增、HTTP 回應前持久化 B 的 timeout 勝，A 未續期；FR-005/010/016、OpenAPI 總則及 moves；POST moves、Service.play、Store.play；sync/assessRooms 競寫，savedGame/members 首讀，OnlineRoom.play 無逾期與提交證據。
C42 A 到期、B 在線且輪到 B；B 在邊界送合法落子；拒絕、盤面不變，回應前已保存 B 的 timeout 勝；FR-005/010/016、OpenAPI moves；POST moves、Service.play、Store.play；sync/assessRooms 競寫，savedGame/members 首讀。
C43 A 到期、B 在線；A 在 30 秒送新離開；拒絕、席位與時間未因離開變更，先保存 B 的 timeout 勝；FR-008/010/016、OpenAPI leave；POST leave、Service.leave、Store.leave；sync/assessRooms 競寫，savedGame/members 首讀。
C44 A 到期、B 在線；B 在同一邊界用原身分主動離開；回應前保存 B 的 timeout 勝，離開不能反轉為 A 因 B 認輸而獲勝；FR-008/010/016、OpenAPI leave；POST leave、Service.leave、Store.leave；sync/assessRooms 競寫，savedGame/members 首讀；OnlineRoom.resign 非同效果。
C45 A 到期、B 在線；A 在 30 秒傳 1 個合法字；403 RECONNECT_EXPIRED，無新訊息、未續期，保存 B 的 timeout 勝；FR-010/012/016、OpenAPI messages/總則；POST messages、F4 傳送、savedGame/members 與 GET messages 取證；sync/assessRooms 競寫，無已宣告同效訊息寫入方法。
C46 A 到期、B 在線；B 在同一邊界送合法訊息；保存既定裁定且未更新 B 上次在線，合法在房身分可於終局聊天；FR-010/012、spec 入房前提、OpenAPI messages；F4/POST messages，GET messages、savedGame/members 觀測；sync/assessRooms 競寫。
C47 A 到期且 B 暫離、但 B 仍在期限內；A 用原身分同步；維持等待，A 不續期；FR-010、US2-4；F3、POST sync、Service.sync、Store.sync；assessRooms 可評估，members/savedGame 首讀。
C48 A 到期且 B 已暫離但未到期；B 提交符合輪次和手數的落子；保持等待、無棋步、B 未被視為返回，之後可獨立測試同步返回；FR-005/009/010、OpenAPI moves；POST moves、Service.play、Store.play；sync 是另一次寫入，assessRooms 競寫，members/savedGame 首讀。
C49 A 到期且 B 已暫離但未到期；仍具資格的 B 不同步而送 leave；按暫停對局主動離開判認輸，保留原棋步；FR-008/010、OpenAPI leave；POST leave、Service.leave、Store.leave；sync 可改成 timeout，assessRooms 不確認 B 在線，savedGame/members 首讀。
C50 A 到期且 B 暫離但仍有期限；B 在期限前送合法訊息；B 沒有返回，已確認棋步不變、維持等待；FR-009/010/012、OpenAPI messages；F4/POST messages、GET messages、members/savedGame，sync 可改成 timeout。
C51 A 到期且 B 離線仍有期限；B 用原憑證同步；B 恢復在線並獲 timeout 勝，終局唯一；FR-010、US2-4；F3、POST sync、Service.sync、Store.sync；OnlineRoom.checkIn 僅領域，assessRooms 無法替 B 確認在線，savedGame/members 首讀。
C52 A 到期而 B 剛從仍可返回跨到恰好 30 秒；第一個請求由任一原席 POST sync；保存 void、勝方空、原盤不變、無任何續期；FR-010/016、US2-4；F3、POST sync、Service.sync、Store.sync；assessRooms 競寫，members/savedGame 首讀。
C53 雙席剛都到期、原輪次玩家持原憑證；首次有效命令為合法欄位手數的落子；拒絕但回應前保存 void、棋步不增、不續期；FR-005/010/016、OpenAPI 總則；POST moves、Service.play、Store.play；sync/assessRooms 競寫，members/savedGame 首讀。
C54 雙席剛都到期；首次命令為原席 leave；拒絕但回應前保存 void，無認輸勝方、無續期；FR-008/010/016、OpenAPI 總則；POST leave、Service.leave、Store.leave；sync/assessRooms 競寫，members/savedGame 首讀。
C55 雙席剛都到期；首次命令為原席送合法訊息；拒絕但保存 void、不新增訊息、不續期；FR-010/012/016、OpenAPI 總則；POST messages；sync/assessRooms 競寫，members/savedGame 首讀，GET messages 只讀訊息且受會籍規則。
C56 A 恰 30 秒而 B 仍在線；不啟動 HTTP，以固定時鐘執行一次房間評估；提交 timeout(B)，在線時間及棋步不變；FR-010、plan B3、research §3；OnlineRoomStore.assessRooms，members/savedGame 唯讀；排程、sync 及到期命令同樣可寫終局。
C57 A 到期、B 暫離未到期，之後 B 也剛到期；兩個時點分別評估；第一時點不裁定、第二時點提交 void，重跑不改；FR-010/016、plan B3；OnlineRoomStore.assessRooms，savedGame/members 唯讀；OnlineRoom.evaluate 驗領域分支，sync 和命令可能另寫。
C58 雙席在 5 秒內，一次成功落子已被確認；重送落子或發訊息在原時間基準下執行；收據或訊息可成立，最後在線不更動；FR-010/016、D3；POST moves/messages、Service.play、Store.play；members 唯讀，sync 會續期。
C59 原結果已提交為 timeout 或 void；讓時鐘再進並由到期身分重複同步；期限、棋步、結果、勝方保留；FR-010/016；F3、POST sync、Service.sync、Store.sync；members/savedGame 唯讀，assessRooms 可能讀寫。
C60 最終獲勝棋步與主動離開均原合法、雙席在線；使最後一手先提交，再以仍具資格者離開；保留連四與第 7 手、離房不改判；FR-006/008/016、B2/B3；POST moves/leave、Service.play/leave、Store.play/leave；savedGame 首讀。
C61 同樣的最後一步與認輸前提；由將落子的那位先主動離開，再延遲交付其已送出的落子；保存對手認輸勝、遲到落子不能加棋或改判；FR-005/008/016；POST leave/moves、Service/Store 對應操作；savedGame/moves 首讀。
C62 對手在 30 秒期限前可重連、已有已確認一步；兩頁演練斷線、等待、續局與獨立逾時分支；可見盤面回合保持、回到原位或看到相符勝負/作廢；US2 Independent Test、FR-008–011、SC-004；F3 與 F2、POST sync/leave/moves。
C63 兩席與一個無權頁面、已有一手；兩席依序送「先手」和「輪你」，原頁重整且房外頁要求讀寫；同順序暱稱原文、板與輪替不變、房外零訊息；US3 Independent Test、FR-012/013/015、SC-005；F4→F3、POST/GET messages、POST sync。
C64 房內合法席、棋局已有一步；送一則訊息；GET 讀回一次加號遞增的序號與暱稱原文，盤面與回合不變；FR-012/014/015、B4/D4；POST/GET messages、F4，savedGame/moves 唯讀棋盤取證。
C65 合法會籍且已有一則；各送兩個空格及 101 個「好」；分別 400 MESSAGE_BLANK、MESSAGE_TOO_LONG，原序列不變；FR-013、US3-2；F4、POST messages，GET messages 唯讀。
C66 兩個合法席，一席發送由 99、100 個補充平面碼位「😀」組成的各一則，另送 101 個；99 及 100 依序接受並保留字串，101 拒絕；FR-013、規格 Assumptions、B4；F4、POST/GET messages。
C67 房外只有房碼且房內已有訊息；分別 GET messages 和 POST messages（合法文字）；各 403 ROOM_FORBIDDEN、無訊息外洩，成員 GET 確認原清單；FR-013/016、US3-2、SC-005；B4 GET/POST、F4。
C68 對局中或終局的原席可讀；GET messages 後唯讀成員與存檔；訊息按原順序回傳且未刷新最後在線、未動棋局；FR-010/012/015、GET 合約；GET messages，members/savedGame 唯讀；sync 非唯讀。
C69 合法成員送本來會被當成標記的 <b>將軍</b>；對手在畫面讀到完整原字串且以文字呈現；FR-014、US3-3；F4 聊天與 POST/GET messages。
C70 兩席同時送不同訊息，每則操作 ID 固定且其中一則重送；確認兩個不同的遞增序號、兩讀者同順序，重送取得原收據而無第三則；FR-012/015/016、D4；POST/GET messages、F4。
C71 原房已確認兩則訊息、一步棋、仍可重連、最後時間各自保存；重啟服務後 B4 讀再由原頁恢復；順序、暱稱、原文字、棋步、原座位一致；FR-011/015、SC-004；GET messages（先）、POST sync（後）、F3/F4，members/savedGame 唯讀。
C72 原出手或發訊息已提交但客戶端未接到回應，之後有更新操作；原憑證以原 ID 重送；原收據為原棋步或序號，room 為當前快照，無重播副作用；FR-015/016、OpenAPI 總則；POST moves/messages、Store.play、GET messages/savedGame 取證。
C73 兩個異房准入交易用同憑證、同操作 ID 與不同目標；同時提交；只有一個收據與效應成功，另一房不殘留席位；FR-016、D1 收據；POST join、Service.join、Store.joinRoom，members 兩房唯讀。
C74 交易已開始新增棋步或訊息，但收據或其更新未能提交；讓可控制的持久化失敗發生並重送；無部分結果，同一 ID 可重新確認一次；FR-015/016、D1–D4 同交易；POST moves/messages、Store.play、moves/savedGame/GET messages 觀測，來源未提供可用的具名中斷控制。
C75 到期狀態可判定，但評估交易發生儲存失敗；再以原時間同步或重新評估；失敗餘留原在線時間與棋局，後續交易只裁定一次；FR-010/015/016、plan B3；Store.assessRooms、Store.sync、POST sync；members/savedGame，來源未提供可用的具名中斷控制。
C76 資料存取新環境可建立房及席；以公開低階方法建房、加第二席、建局與寫一步，分別查成員和棋步；重複有效席位/手數不新增資料，同房局唯一；D1/D2、FR-002/003/005/015；OnlineRoomStore.createRoom/addMember/createGame/addMove/members/moves/savedGame，僅測存取約束。
C77 兩席都在線、B 是當前玩家，A 的成功同步回應被延遲；先讓 B 同步及落子，再交付 A 的低 revision 舊回應；A 畫面不回退；FR-004、US1-4、UI §5；F2 真雙頁、POST sync/moves，需可控回應交付。
C78 原持有人因離開已無有效席位，等候房讓小美補入；原持有人持憑證嘗試讀訊息/同步；拒絕且無資料、舊命令重送不再釋出新席；FR-007/011/013/016；GET messages、POST sync/leave、Store.leave、members 唯讀。
C79 預設合法首次成功發訊息且 A/B 都尚在線；兩人都停止同步，以恰距 A 最後同步 5 或 30 秒的時點觀察；仍以原最後同步時間進入暫停或裁定；FR-009/010，FR-012；POST messages、members 先唯讀，另用 Store.assessRooms 評估；不以後續 sync 取首次證據。
