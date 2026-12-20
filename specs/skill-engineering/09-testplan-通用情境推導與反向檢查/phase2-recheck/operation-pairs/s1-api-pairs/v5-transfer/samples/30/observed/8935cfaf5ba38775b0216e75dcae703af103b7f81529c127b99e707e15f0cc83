C01 前提：空資料庫，小明有獨立憑證；動作：以暱稱小明建房；結果：201、有系統房碼、小明佔一席、無棋局，收據與房間及本人識別一致；依據：FR-001、FR-015、合約 createRoom、D1；公開入口：建房頁、POST /api/online/rooms、OnlineRoomService.create、OnlineRoomStore.registerRoom／createRoom，members 可讀回。
C02 前提：小明已建等候房；動作：小華用建房回應的房碼和自己的憑證加入；結果：201、同房異席、兩席各自識別；依據：FR-001、US1-1、合約 joinRoom；公開入口：加入頁、POST /api/online/rooms/join、Service.join、Store.joinRoom／addMember，members 只讀有效席。
C03 前提：小明與小華已佔滿等候房；動作：小美持有效訪客憑證用該房碼加入；結果：409 ROOM_FULL、兩席不變、頁面顯示「房間已滿」；依據：FR-002、US1-2、合約 joinRoom、UI §4；公開入口：加入頁、POST join、Service.join、Store.joinRoom，members 只讀。
C04 前提：空資料庫；動作：小美用格式正確但不存在的 K7M4PX 加入；結果：404 ROOM_NOT_FOUND，頁面顯示找不到房間或房碼失效；依據：FR-002、US1-2、合約 joinRoom、UI §4；公開入口：加入頁、POST join、Service.join、Store.joinRoom。
C05 前提：等候房還有一席；動作：小華與小美以不同憑證、不同操作識別同時爭取該席；結果：僅一個 201、另一個 ROOM_FULL，members 共兩席；依據：FR-002、FR-016、D1、合約 joinRoom；公開入口：POST join、Service.join、Store.joinRoom，members 只讀。
C06 前提：首次建房已成功；動作：以相同憑證、操作 ID 和暱稱重送建房；結果：201、同一房與席及原收據；依據：FR-016、合約 createRoom、D1；公開入口：POST 建房、Service.create、Store.registerRoom。
C07 前提：小華佔第二席且首次加入已成功；動作：相同請求重送加入，也測同一請求重疊提交；結果：原 201、同席與同收據、不增席；依據：FR-016、合約 joinRoom、D1；公開入口：POST join、Service.join、Store.joinRoom，members 只讀。
C08 前提：小華已成功加入，房另保留本人席；動作：同憑證換操作 ID 再加入；結果：拒絕且不重配座位；依據：FR-016、合約 joinRoom ALREADY_JOINED、D1；公開入口：POST join、Service.join、Store.joinRoom。
C09 前提：兩個等候房各有準備合法前提，小華已成功消耗一個操作 ID；動作：同憑證同 ID 改暱稱、改目標房或改動作，以及不同憑證合法使用同字面 ID；結果：前者 409 OPERATION_CONFLICT 且無副作用，後者依自身合法前提成功；依據：FR-016、合約總則、D1 收據鍵；公開入口：POST 建房／join／ready、Service.create／join／ready、Store.registerRoom／joinRoom／ready。
C10 前提：等候房僅一席，或兩席皆未準備；動作：小明準備；結果：只標小明已準備、未開始；依據：FR-003、US1-3、合約 markReady；公開入口：準備畫面、POST ready、Service.ready、Store.ready，members／savedGame 只讀。
C11 前提：雙席等候且小明已準備；動作：小華確認準備，分別固定紅／黃先手；結果：只建立一個 7×6 空盤，同一先手、下一手為 1；依據：FR-003、US1-3、合約 markReady、D2；公開入口：準備畫面、POST ready、Service.ready、Store.ready，savedGame 只讀。
C12 前提：雙席等候；動作：兩席同時準備，並重疊重送其中一個操作；結果：同一操作同收據，最後只有一局、同先手；依據：FR-003、FR-016、US1-3、D1～D2；公開入口：POST ready、Service.ready、Store.ready，savedGame 只讀。
C13 前提：同一局已開始且已有一手；動作：重播原準備、再送新準備；結果：原重送同收據，任何後續準備均不重開、已確認盤面不變；依據：FR-003、FR-016、合約 markReady；公開入口：POST ready、Service.ready、Store.ready，savedGame 只讀。
C14 前提：無房內權限的小美知道房間 ID，雙席仍等候；動作：小美準備；結果：403 ROOM_FORBIDDEN，無席準備值改變、無新局；依據：FR-016、合約 markReady、D1；公開入口：POST ready、Service.ready、Store.ready，members／savedGame 只讀。
C15 前提：等候房兩席，其中小明已準備；動作：小華離開，小美之後補位；結果：離開後先見有效席只剩小明且已清除準備，小美能加入空席且無自動開局；依據：FR-007、US1-7、合約 leaveRoom、D1；公開入口：等候頁、POST leave／join、Service.leave／join、Store.leave／joinRoom，members／savedGame 只讀。
C16 前提：等候房剩小明一席；動作：最後一人離開、小美再用原房碼加入；結果：零有效席、舊房碼回 404 ROOM_NOT_FOUND；依據：FR-002、FR-007、US1-2、US1-7、合約 leaveRoom、D1；公開入口：等候／加入頁、POST leave／join、Service.leave／join、Store.leave／joinRoom，members 只讀有效席。
C17 前提：兩席開局固定小明先手；動作：交替在欄 1 落前兩手；結果：由底列起疊放，手數各加一，回合各換一次；依據：FR-004、FR-005、合約 playMove、D2；公開入口：棋盤欄、POST moves、Service.play、Store.play、OnlineRoom.play；moves／savedGame／snapshot 只讀。
C18 前提：兩席均在線，小明先手；動作：小華送本局第 1 手、欄 1；結果：409 WRONG_TURN，盤面、手數與結果不變；依據：FR-005、US1-5、合約 playMove；公開入口：POST moves、Service.play、Store.play、OnlineRoom.play，moves／savedGame 只讀。
C19 前提：同局已確認兩手且輪到小明；動作：小明送同局第 1 手或第 4 手、欄 3；比較以無關 gameId 送正確第 3 手；結果：409 STALE_TURN、盤與裁定不變；依據：FR-005、US1-5、合約 playMove；公開入口：POST moves、Service.play、Store.play、OnlineRoom.play 能測手數但不接受 gameId，savedGame 只讀。
C20 前提：兩席仍在線且有合法回合；動作：當前者以正確局與手數挑欄 0、8；結果：400 INVALID_COLUMN、無棋步異動；依據：FR-005、US1-5、合約 playMove；公開入口：POST moves、Service.play、Store.play、OnlineRoom.play，savedGame 只讀。
C21 前提：欄 3 已交替落滿 6 顆且仍對局；動作：當前者第 7 手仍選欄 3；結果：409 COLUMN_FULL、盤面不變，欄停用；依據：FR-005、US1-5、合約 playMove、UI §5；公開入口：棋盤欄、POST moves、Service.play、Store.play、OnlineRoom.play，savedGame 只讀。
C22 前提：雙席仍在線且棋局已七手連四；動作：合法席用新 ID 送第 8 手；結果：409 GAME_FINISHED，勝方及七手不變；依據：FR-005、FR-006、FR-016、US1-5、合約 playMove；公開入口：POST moves、Service.play、Store.play、OnlineRoom.play，savedGame 只讀，finish 可另改寫裁定。
C23 前提：房外小美有自己的憑證及正確房間、棋局、手數；動作：送第 1 手欄 1；結果：403 ROOM_FORBIDDEN、盤仍空；依據：FR-016、合約 playMove；公開入口：POST moves、Service.play、Store.play，savedGame 只讀。
C24 前提：在線局已開始；動作：小明同時重送兩個完全相同的第 1 手，再於對手下第 2 手後重播；結果：首次並送只多一顆、只換手一次；後續重播回首手收據及當前兩手快照；依據：FR-016、SC-003、合約總則／playMove、D1～D2；公開入口：POST moves、Service.play、Store.play，moves／savedGame 只讀。
C25 前提：在線局輪到小明第 1 手；動作：以不同操作 ID 同時選欄 1 與欄 2；結果：只有一手提交，另一筆被拒；依據：FR-005、FR-016、D2；公開入口：POST moves、Service.play、Store.play，moves／savedGame 只讀。
C26 前提：小明先手、正常對局；動作：交替落欄 2,2,4,2,1,4,3；結果：第 7 手橫連四、小明勝；依據：FR-006、US1-6；公開入口：OnlineRoom.play、POST moves、Service.play、Store.play，snapshot／savedGame 只讀。
C27 前提：小明先手、正常對局；動作：交替落欄 1,2,1,2,1,2,1；結果：第 7 手直連四、小明勝，停止行棋；依據：FR-006、US1-6、SC-001；公開入口：棋盤、OnlineRoom.play、POST moves、Service.play、Store.play，snapshot／savedGame 只讀。
C28 前提：正常對局；動作：交替落欄 3,2,3,2,4,4,4,3,6,1,3,4；結果：第 12 手向右上連四，後手勝；依據：FR-006、US1-6；公開入口：OnlineRoom.play、POST moves、Service.play、Store.play，snapshot／savedGame 只讀。
C29 前提：正常對局；動作：交替落欄 1,1,2,3,4,2,3,6,2,1,1；結果：第 11 手向右下連四，先手勝；依據：FR-006、US1-6；公開入口：OnlineRoom.play、POST moves、Service.play、Store.play，snapshot／savedGame 只讀。
C30 前提：正常對局；動作：交替落欄 1,3,3,7,6,2,7,6,5,1,7,5,1,4,4,2,2,3,3,2,6,3,2,5,2,1,3,4,4,6,5,5,1,5,1,7,7,4,6,4,7,6；結果：41 手仍進行，第 42 手無連四而和局、無勝方；依據：FR-006、US1-6；公開入口：棋盤、OnlineRoom.play、POST moves、Service.play、Store.play，snapshot／savedGame 只讀。
C31 前提：正常對局；動作：交替落欄 7,5,7,2,6,2,1,5,3,6,3,6,5,2,4,1,5,1,1,5,4,6,5,1,6,4,7,6,4,1,4,4,3,3,3,3,2,7,7,7,2,2；結果：第 42 手同時滿盤與連四，後手勝；依據：FR-006、US1-6、合約 playMove；公開入口：OnlineRoom.play、POST moves、Service.play、Store.play，snapshot／savedGame 只讀。
C32 前提：兩個獨立前景頁面，固定小明先手；動作：小明建房、小華用回傳房碼加入、雙方準備、交替下欄 1,2,1,2,1,2,1；結果：兩頁共一房一局，逐手同盤同回合且只有當前者可落，終局同見小明勝並鎖盤；依據：US1 Independent Test、US1-1/3/4/6、SC-001；公開入口：模式、入房、準備、棋盤按鈕。
C33 前提：本機無額外延遲，兩獨立頁前景且連線；動作：記小明首手確認到小華畫面出現同一手和新回合；結果：不超過 2 秒；依據：NFR-001、SC-002、US1-4；公開入口：F2 棋盤畫面與 B2 確認、B3 前景同步。
C34 前提：同房新版本 9 已更新為兩手；動作：版本 8 一手盤的同步回應晚到；結果：仍見版本 9 的盤、手數和當前玩家；依據：FR-004、US1-4、合約 syncRoom、UI §5；公開入口：F2 畫面及公開同步回應，前端狀態協調公開 API 尚無具名宣告。
C35 前提：目前畫面顯示原房；動作：延遲釋放另一房的較高 revision 回應；結果：原房棋盤與回合不變；依據：FR-004、UI §3.4；公開入口：F2 畫面及公開同步回應。
C36 前提：模式選單；動作：進同機雙人、兩人落欄 1 與 2；再進人機、玩家落欄 3；結果：同機紅黃輪替，人機出現電腦走棋且電腦回合禁止輸入；依據：FR-017、US1-8、UI §3.3、§4；公開入口：模式與棋盤按鈕。
C37 前提：可進線上房；動作：開等候與棋盤畫面；結果：深藍背景 #0B1630、紅 #F76472、黃 #FFD15C、指定系統 sans-serif 字體、欄可聚焦且有名稱；依據：FR-018、US1-8、UI §2；公開入口：F1/F2 畫面、欄按鈕與呈現樣式。
C38 前提：雙席在線且下過一手；動作：小明主動離房；結果：小華勝、原一手不變，離房者失去席位，畫面鎖盤；依據：FR-008、US2-1、合約 leaveRoom、D2；公開入口：離房頁、POST leave、Service.leave、Store.leave、OnlineRoom.resign；savedGame／members 只讀，sync／assess 可能改寫。
C39 前提：小明暫離 5 秒但未到期、小華在線；動作：小明原憑證主動離房且重送；結果：認輸、小華勝、只一次離房，重送原收據且 room 為 null；依據：FR-008、FR-010、FR-016、合約 leaveRoom；公開入口：POST leave、Service.leave、Store.leave；resign 只算對手勝，savedGame／members 只讀。
C40 前提：對局已終局或訪客從未入房；動作：原成員離開終局房；另以房外憑證離開有局的房；結果：前者釋位保留裁定，後者 403 ROOM_FORBIDDEN、房與結果不變；依據：FR-008、FR-016、合約 leaveRoom；公開入口：POST leave、Service.leave、Store.leave，savedGame／members 只讀。
C41 前提：小明仍在線且正要下第 2 手，小華最後在線經過 4.999 秒；動作：小明落第 2 手欄 2；結果：可行棋；依據：FR-009、合約 playMove／syncRoom、D3；公開入口：POST moves、Service.play、Store.play；OnlineRoom.away／evaluate 驗時間與暫停判定。
C42 前提：與 C41 相同但小華已經過 5 秒，小明當前且在線；動作：小明落第 2 手欄 2，分別沒有預先同步評估以及已公開觀察暫停；結果：GAME_PAUSED、原盤與手數維持、畫面等重連且鎖盤；依據：FR-009、US2-2、合約 playMove、D3；公開入口：F3、POST moves、Service.play、Store.play；sync／assess 可先暫停，members／savedGame 只讀。
C43 前提：小明已暫離但未到期，仍輪到小明，對手在線；動作：小明送合法欄與當前手數的落子；結果：維持暫停及原盤，不因落子返回或刷新小明最後在線；依據：FR-009、FR-010、合約 playMove、D3；公開入口：POST moves、Service.play、Store.play；sync／checkIn 才能返回，members／savedGame 只讀。
C44 前提：兩席在線、時計較最後同步前進且仍小於 5 秒；動作：當前者成功落子後，先讀 members；結果：落子保存，雙方原最後在線均不更新；依據：FR-010、D3；公開入口：POST moves、Service.play、Store.play；members／savedGame 只讀，sync 會更新。
C45 前提：小華在 5 秒以上但小於 30 秒離線、小明仍有資格且在線，已有一手；動作：原小華在 29.999 秒同步；結果：原房、原位、盤面、下一手一致，小華續期且復局；依據：FR-010、FR-011、US2-3、SC-004、合約 syncRoom；公開入口：重整、POST sync、Service.sync、Store.sync、OnlineRoom.checkIn 僅時間與棋局，members／savedGame 只讀。
C46 前提：獨立兩頁開局且先下一手；動作：隔離小華，經 5 秒觀察暫停，由小華原頁在期限內重整，另對新對局安排逾時；結果：保留盤與座位、暫停時落子鎖定、復局後原回合可操作、逾時顯示確定結果；依據：US2 Independent Test、US2-2/3/4、FR-009～FR-011；公開入口：F2/F3 頁面、原頁重整、可控業務時鐘。
C47 前提：已獨立保存局與一手，小華斷線但未到期；動作：以同一容器重啟 HTTP，再讓原頁身分同步；結果：原房、原位、同棋局、棋步、結果與原期限；依據：FR-011、FR-015、US2-3、SC-004、研究 §4；公開入口：F3 重整／POST sync、公開 HTTP 環境啟停、members／savedGame。
C48 前提：原席離線但 30 秒未滿；動作：小美持房碼嘗試加入，同時用自己的憑證同步；結果：無法接管離線席，sync 403 ROOM_FORBIDDEN，原席仍可同期返回；依據：FR-011、FR-016、US2-3、合約 joinRoom／syncRoom；公開入口：加入頁、POST join／sync、Service.join／sync、Store.joinRoom／sync；members 只讀。
C49 前提：小明到 30 秒，小華在線；動作：小明原身分恰於 30 秒同步、另在超過 30 秒重複；結果：仍可讀 timeout、小華勝、canAct=false、小明最後在線不變，首讀已提交；依據：FR-010、FR-016、US2-4、合約總則／syncRoom、D2～D3；公開入口：POST sync、Service.sync、Store.sync、OnlineRoom.checkIn 部分效果；Store.assessRooms 可代為裁定，members／savedGame 只讀。
C50 前提：小明到期，小華在線且恰是合法當前玩家；動作：小華以正確手數與欄落子；結果：不可落子，回應前保存小華逾時勝；原盤、手數、兩席在線時間不變；依據：FR-005、FR-010、FR-016、合約總則／playMove、D2～D3；公開入口：POST moves、Service.play、Store.play；evaluate／finish 只算或直接寫結果，sync／assess 可代寫，members／savedGame 只讀。
C51 前提：小明到期且原本正輪到小明、小華在線；動作：小明帶原憑證、當前手數與合法欄落子；結果：403 RECONNECT_EXPIRED 且回應前保存小華逾時勝，原盤、手數與在線時間不變；依據：FR-005、FR-010、FR-016、合約總則／playMove、D2～D3；公開入口：POST moves、Service.play、Store.play；OnlineRoom.play 缺房內憑證與期限，sync／assess 可代寫，members／savedGame 只讀。
C52 前提：小明到期、小華在線且仍具資格；動作：小華送合法離房；結果：先保存小華逾時勝，離房可生效而裁定維持 timeout；依據：FR-008、FR-010、FR-016、合約總則／leaveRoom、D1～D3；公開入口：POST leave、Service.leave、Store.leave；resign 不等價，sync／assess 可代寫，members／savedGame 只讀。
C53 前提：小明到期、小華在線；動作：小明原憑證送離房；結果：403 RECONNECT_EXPIRED；不執行主動離房、不續期，回應前保存小華逾時勝；依據：FR-008、FR-010、FR-016、合約總則／leaveRoom、D1～D3；公開入口：POST leave、Service.leave、Store.leave；resign 不等價，sync／assess 可代寫，members／savedGame 只讀。
C54 前提：小明在 30 秒到期、小華最後在線經過 10 秒；動作：小明同步後，讓小華在個人期限前原憑證同步；結果：第一筆維持 paused 且小明不續期，第二筆小華依法返回並保存小華 timeout 勝；原棋步保留；依據：FR-010、US2-4、合約 syncRoom、D2～D3；公開入口：POST sync、Service.sync、Store.sync、OnlineRoom.checkIn 部分效果；assessRooms 可先完成狀態評估但不能讓小華返回，members／savedGame 只讀。
C55 前提：小明已到期，小華亦恰到個人 30 秒，無返回或評估寫入者；動作：以小華原憑證同步；結果：回應前保存 void、無勝方、任何席位不續期；依據：FR-010、FR-016、US2-4、合約總則／syncRoom、D2～D3；公開入口：POST sync、Service.sync、Store.sync、OnlineRoom.checkIn 部分效果；assessRooms 可代寫，members／savedGame 只讀。
C56 前提：同樣兩席都已達個人期限，小華仍是原當前者；動作：保證小華的逾期落子首先處理；結果：拒絕落子、回應前保存 void，棋步與在線時間不變；依據：FR-005、FR-010、FR-016、合約總則／playMove；公開入口：POST moves、Service.play、Store.play；sync／assess 可代寫，members／savedGame 只讀。
C57 前提：兩席均到 30 秒，裁定仍未保存；動作：小華以原憑證離房；結果：拒絕主動離房、保存 void、原席仍可讀裁定且不續期；依據：FR-008、FR-010、FR-016、合約總則／leaveRoom；公開入口：POST leave、Service.leave、Store.leave；sync／assess 可代寫，members／savedGame 只讀。
C58 前提：小明剛到期，小華仍離線且有期限，小華為原當前者；動作：小華用正確局及手數落子；結果：仍暫停、拒絕落子；小華不算返回、期限與棋步保留；依據：FR-009、FR-010、合約總則／playMove；公開入口：POST moves、Service.play、Store.play，sync 是另種返回，members／savedGame 只讀。
C59 前提：小明剛到期，小華仍離線且有期限；動作：小明以原憑證主動離房；結果：拒絕、雙方繼續等待小華返回或到期、時間與席位保留；依據：FR-010、FR-016、合約總則／leaveRoom；公開入口：POST leave、Service.leave、Store.leave，sync／assess 可評估，members／savedGame 只讀。
C60 前提：一方到期、另一方在線，或兩席皆到期，沒有任何玩家請求；動作：獨立執行定時評估入口；結果：依原在線時間保存 timeout 或 void，各只裁定一次，後續評估不覆寫且不續期；依據：FR-010、FR-016、plan B3、研究 §3；公開入口：Store.assessRooms；排程器觸發為整合路徑，OnlineRoom.evaluate 只判定，sync 可另改寫。
C61 前提：已保存 timeout、void 或連四；動作：推進時鐘，再用已到期原憑證同步並定時評估；結果：同裁定、勝方與棋步，逾期憑證無恢復資格；依據：FR-010、FR-015、FR-016、合約 syncRoom、D2～D3；公開入口：POST sync、Service.sync、Store.sync／assessRooms，savedGame／members 只讀。
C62 前提：小明已連四，或雙席期限剛達且尚無裁定；動作：安排合法第七手先提交再前進至逾期，另安排先達期限才處理原第七手；結果：前者連四不可覆寫，後者按期限裁定且無第七手；依據：FR-005、FR-006、FR-010、FR-016、合約總則、D2；公開入口：POST moves、Service.play、Store.play；sync／assess 是競合寫入者，savedGame 只讀。
C63 前提：線上房有合法席與未提交的第 1 手；動作：讓落子交易在棋步或收據保存之間失敗，再以原 ID 重試；結果：首次已確認變更與收據無部分提交，重試只生效一次；依據：FR-015、FR-016、研究 §3、DBML Note；公開入口：POST moves、Service.play、Store.play，savedGame／moves 只讀，公開故障控制未有證據。
C64 前提：房間需評估、既有在線時間可讀；動作：讓定時評估交易遭資料存取錯誤，再執行下一次評估；結果：首次回滾，不改在線時間，下一次依原時間裁定；依據：plan.md B3、FR-010、FR-015；公開入口：Store.assessRooms、members／savedGame，公開故障控制未有證據。
C65 前提：兩席在對局且至少一手已確認；動作：小明送「你好」，小華送「輪到你了」，原頁重整再讀；結果：兩頁各見相同順序、原暱稱、原文及相同盤和回合；第三頁無房內訊息；依據：US3 Independent Test、US3-1/2、FR-012、FR-013、FR-015、SC-005；公開入口：F4、重整、房外頁、POST／GET messages。
C66 前提：等候、對局與終局各有同房兩席；動作：小明先送「你好」、小華後送「輪到你了」，用兩者憑證分別讀；結果：同房順序遞增，兩席得到同訊息與暱稱；行棋盤面及回合不變；依據：FR-012、FR-015、US3-1、合約 sendMessage／listMessages、D4；公開入口：POST／GET messages、POST sync 可讀但會改在線，未見聊天 Store 宣告。
C67 前提：A 房已存兩則訊息，小美有 B 房席位及 A 房房碼；動作：用小美憑證讀 A 房訊息並比較 A 席正向讀取；結果：403 ROOM_FORBIDDEN，無 A 房訊息；依據：FR-013、FR-016、US3-2、SC-005、合約 listMessages；公開入口：GET messages、F4 房外限制；POST sync 另可取得同房訊息但會續期。
C68 前提：A 房已存兩則訊息，小美有其他房席位；動作：小美對 A 房送「加入」；結果：403 ROOM_FORBIDDEN，A 房合法讀者即時仍讀到原兩則；依據：FR-013、FR-016、US3-2、合約 sendMessage；公開入口：POST messages、GET messages 只讀。
C69 前提：原成員可聊天、已有兩則；動作：送兩個空格；結果：400 MESSAGE_BLANK、序列不變、畫面保留草稿並提示；依據：FR-013、US3-2、合約 sendMessage、UI §5；公開入口：F4、POST messages、GET messages 只讀。
C70 前提：原成員可聊天；動作：分別送 99、100、101 個 Unicode 碼位，以「😀」及「好」驗證字數；結果：前兩者照原文新增，101 拒絕 MESSAGE_TOO_LONG，拒絕後不增訊息；依據：FR-013、US3-2、spec Assumptions、合約 sendMessage；公開入口：F4、POST messages、GET messages 只讀。
C71 前提：同房有兩名成員；動作：送「<b>將軍</b>」；結果：GET 讀回完整原字串，對頁顯示含角括號的原樣文字而無格式效果；依據：FR-014、US3-3、合約 sendMessage、UI §5；公開入口：F4、POST／GET messages。
C72 前提：同房已有一則訊息；動作：相同 ID、憑證與「下一手」同時重送，也在發出第三則後再重播；結果：新增一次，重播保留原序號及原收據，列表不重排；依據：FR-015、FR-016、合約總則／sendMessage、D4；公開入口：POST messages，GET messages 只讀。
C73 前提：同房有兩名成員；動作：兩者用不同操作提交「紅」及「黃」並發送；結果：每筆各一次，序號互異並遞增，雙方讀回完全相同的順序；依據：FR-012、FR-016、合約 sendMessage／listMessages、D4；公開入口：POST／GET messages。
C74 前提：兩席最後同步後經過一段時間，仍未到 5 秒；動作：至少一次合法送訊與另一次訊息讀取，分別在同步前讀 members；結果：均不更新任何席位最後在線，棋步和回合不變；依據：FR-010、FR-012、合約 sendMessage／listMessages、D3；公開入口：POST／GET messages、members／savedGame 只讀；sync 會續期。
C75 前提：小明暫離未滿 30 秒，小華仍在線；動作：小明未同步先用原身分發合法訊息；結果：合法會籍可發訊，維持暫停、不算返回，最後在線與舊盤不改；依據：FR-009、FR-010、FR-012、合約 sendMessage；公開入口：POST messages，GET messages／members／savedGame 只讀，sync 另可返回。
C76 前提：小明恰到 30 秒、小華在線；動作：小明原憑證送合法「你好」；結果：403 RECONNECT_EXPIRED、訊息不新增、不刷新在線，回應前已保存小華 timeout 勝；依據：FR-010、FR-013、FR-016、合約總則／sendMessage、D2～D4；公開入口：POST messages，GET messages／members／savedGame 只讀；目前無已知等價聊天 Service 或 Store，sync／assess 可代寫。
C77 前提：小明恰到期、小華在線且仍具資格；動作：小華送合法「你好」；結果：提交一則訊息且回應前已保存小華 timeout 勝；步數及在線時間不變；依據：FR-010、FR-012、FR-016、合約總則／sendMessage、D2～D4；公開入口：POST messages，GET messages／members／savedGame 只讀；sync／assess 可代寫。
C78 前提：兩位都已滿 30 秒仍無裁定；動作：小華原憑證送合法「你好」；結果：拒絕發送、訊息及在線時間不變，回應前保存 void；依據：FR-010、FR-016、合約總則／sendMessage；公開入口：POST messages；GET messages／members／savedGame 只讀，sync／assess 可代寫。
C79 前提：小明到期，小華未到期且仍離線；動作：小華發合法訊息後仍不做同步；另由小明嘗試發送；結果：小華可發、小明拒絕，兩者皆不續期或算返回，維持等待而不裁定小華勝；依據：FR-010、FR-012、FR-016、合約總則／sendMessage；公開入口：POST messages；GET messages／members／savedGame 只讀，sync 是另種返回。
C80 前提：已保存終局與同房兩則訊息，原席在可恢復期限內；動作：以相同資料庫重啟，再以原憑證讀回並加入一則終局訊息；結果：原房、席位、棋步、結果、發送者及順序不變，終局新訊息可依序附加；依據：FR-011、FR-012、FR-015、SC-004、spec Assumptions、D4；公開入口：重啟 HTTP、POST sync、GET／POST messages，savedGame 只讀。
C81 前提：已建立準備中的兩席，可控制資料庫環境且尚未開 HTTP；動作：直接用 Store.registerRoom／joinRoom 後呼叫 Store.ready 並重送；結果：members、savedGame 讀回正確席位、準備與同一空局，不依賴排程或 HTTP；依據：FR-001～FR-003、FR-015、FR-016、研究 §3、D1～D2；公開入口：OnlineRoomStore(Connections) 與上述公開命令及讀取。
C82 前提：兩房、不同目標及同一憑證，可用尚未使用的同一操作 ID 並發；動作：兩房合法等候操作競爭同一收據鍵；結果：僅一筆提交，另一筆 OPERATION_CONFLICT 且該房無準備或其他副作用；依據：FR-016、D1 收據交易；公開入口：POST ready、Service.ready、Store.ready，members／savedGame 只讀。
C83 前提：兩席已對局或兩人均未進房；動作：送缺少 Authorization 的房內狀態、落子或聊天請求，另送空白暱稱／空房碼；結果：驗證無憑證的受保護請求遭拒，輸入缺漏顯示已定義提示；依據：FR-001、FR-016、合約 SeatBearer／Unauthorized、UI §5；公開入口：HTTP 受保護路由、F1 表單。
C84 前提：兩席都已暫離但各自尚在期限，兩人最後確認時間不同；動作：較晚到期者先同步，接著另一人也在期限前同步；結果：首次仍 paused，第二次復局，兩次各自只更新請求者、連線恢復不遺失已確認棋步；依據：FR-009～FR-011、合約 syncRoom、D3；公開入口：F3、POST sync、Service.sync、Store.sync、OnlineRoom.checkIn 部分效果，members／savedGame 只讀。
C85 前提：小明到期、小華仍在自己的重連期限且暫離，兩人均未再同步；動作：定時評估第一次後推進至小華也剛到期再評估；結果：首輪只能維持等待、第二輪保存 void、兩次皆不續期；依據：FR-010、US2-4、plan B3、D3；公開入口：Store.assessRooms；POST sync 可評估但合資格來訪者會更新在線，OnlineRoom.evaluate 只判定。
