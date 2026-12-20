C01 空資料庫、兩名獨立訪客；建房並以產生的房碼加入；同房、不同席位、暱稱正確；FR-001、FR-015、US1-1；F1 建房／加入、B1 POST /api/online/rooms 與 /api/online/rooms/join、Service.create/join、Store.registerRoom/joinRoom，Store.members 可唯讀取證。
C02 尚未建房、原憑證；相同建房操作在回應遺失後重送；仍是原房碼、席位及收據；FR-001、FR-016、OpenAPI 共用規則；B1 POST /api/online/rooms、Service.create、Store.registerRoom。
C03 等候房已滿；第三位用有效房碼加入；拒絕且原兩席不變；FR-002、US1-2；F1 加入、B1 POST /api/online/rooms/join、Service.join、Store.joinRoom，Store.members 取證。
C04 房碼不存在；訪客加入；回報房碼無效；FR-002、US1-2；F1 加入、B1 POST /api/online/rooms/join、Service.join、Store.joinRoom。
C05 輸入空白暱稱或缺少房碼；在適用表單送出；顯示對應欄位錯誤；FR-001、UI §5；F1 建房／加入、B1 POST /api/online/rooms 或 /api/online/rooms/join。
C06 僅剩一席；兩個不同訪客同時加入；恰一獲席，另一方被拒；FR-002、FR-016、D1；B1 POST /api/online/rooms/join、Service.join、Store.joinRoom，Store.members 首讀。
C07 最後空席的加入回應遺失；原憑證重送同一操作；原席位與原收據，沒有第三席；FR-016、OpenAPI /join；B1 POST /api/online/rooms/join、Service.join、Store.joinRoom，Store.members 首讀。
C08 已保存操作收據；同憑證同操作識別改內容、動作或目標；拒絕衝突且原操作不改；FR-016、OpenAPI 共用規則、D1；相應 B1～B4 命令，Store 的具名收據交易可覆蓋已宣告操作。
C09 原憑證同一操作識別、兩個不同目標房皆有空位；同時加入；只能一個交易提交，另一房仍有空位且回衝突；FR-016、D1；B1 POST /api/online/rooms/join、Service.join、Store.joinRoom，Store.members 分別讀兩房。
C10 等候房有兩人；僅小明準備；只有小明 ready、沒有棋局；FR-003、US1-3；F1 準備、B1 POST /api/online/rooms/{roomId}/ready、Service.ready、Store.ready，Store.members/savedGame 取證。
C11 兩席皆未準備；同時準備並重送；只建立一局，空盤，先手是受控選中的席位；FR-003、FR-016、US1-3；F1 準備、B1 POST /api/online/rooms/{roomId}/ready、Service.ready、Store.ready，Store.savedGame 取證。
C12 已開局；原玩家以新操作識別再準備；原棋局與先手不變；FR-003、OpenAPI /api/online/rooms/{roomId}/ready；B1 POST /api/online/rooms/{roomId}/ready、Service.ready、Store.ready，Store.savedGame 取證。
C13 等候房一席已準備且另有一席；一人離開後小美加入；原房可補位且清除準備；FR-007、US1-7；F1/O3、B3 POST /api/online/rooms/{roomId}/leave 與 B1 /api/online/rooms/join、Service.leave/join、Store.leave/joinRoom，Store.members 取證。
C14 等候房只剩最後一人；離開後另一訪客以舊房碼加入；舊碼無效；FR-007、US1-7；F1/O3、POST /api/online/rooms/{roomId}/leave 與 /api/online/rooms/join、Service.leave/join、Store.leave/joinRoom。
C15 已離開；原訪客重送同一離開操作；原離開收據且 room 為 null；FR-016、OpenAPI /api/online/rooms/{roomId}/leave；B3 POST /api/online/rooms/{roomId}/leave、Service.leave、Store.leave。
C16 未開局、已加入成員；送出落子；拒絕且無新棋局；FR-005、OpenAPI /api/online/rooms/{roomId}/moves；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play，Store.savedGame 唯讀。
C17 固定小明先手、已有同欄一顆；小華合法下同欄；在最低空格、只增加一手、換回小明；FR-004、FR-005、US1-4；F2 落子、B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play、OnlineRoom.play，Store.moves/savedGame 或 OnlineRoom.snapshot 首讀。
C18 輪到小明；小華用正確手數與欄落子；拒絕錯誤玩家且盤、手數與結果不變；FR-005、US1-5；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play、OnlineRoom.play，Store.savedGame 首讀。
C19 活躍對局、正確玩家；用舊手數或不同 gameId；拒絕過時請求並保留盤與回合；FR-005、US1-5、OpenAPI /api/online/rooms/{roomId}/moves；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play，領域 play 可驗手數，Store.savedGame 首讀。
C20 欄 3 已有六顆且本局未終局；下欄 3；拒絕滿欄並保留盤與回合；FR-005、US1-5；F2 滿欄控制、B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play、OnlineRoom.play，Store.savedGame 首讀。
C21 活躍對局且輪次正確；下欄 0 或 8；拒絕越界並保留盤與回合；FR-005、US1-5；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play、OnlineRoom.play，Store.savedGame 首讀。
C22 可行棋且只有下一手待確認；同棋步操作識別同時送兩次或遺失回應後重送；一筆棋步、換手一次、回原收據；FR-016、SC-003；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play，Store.moves/savedGame 唯讀。
C23 可行棋且只有下一手待確認；同一席用不同操作識別競爭同一手；僅一筆棋步，輸家拒絕；FR-005、FR-016、D2；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play，Store.moves/savedGame 唯讀。
C24 有可交替的雙頁；小明和小華建房、加入、各準備並交替下欄 1、2 共七手；兩頁同房、同盤、同先手、同一位直連四勝方並鎖盤；US1 Independent Test、FR-001、FR-003、FR-004、FR-006、SC-001；F1/F2 真實雙頁、B1～B3 支撐。
C25 橫向勝局前綴；再下一手完成橫四；只有落子方獲勝；FR-006、US1-6；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play、OnlineRoom.play。
C26 上升斜線勝局前綴；再下一手完成斜四；只有落子方獲勝；FR-006、US1-6；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play、OnlineRoom.play。
C27 下降斜線勝局前綴；再下一手完成反向斜四；只有落子方獲勝；FR-006、US1-6；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play、OnlineRoom.play。
C28 41 手無連四的和局前綴；填最後一格；結果 draw，勝方空且鎖盤；FR-006、US1-6；F2 終局、B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play、OnlineRoom.play。
C29 41 手無連四且最後一格能連四；填最後一格；滿盤仍判最後一手者勝；FR-006、US1-6；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play、OnlineRoom.play。
C30 終局已保存、原席位仍有效；再送合法欄的落子；拒絕且盤、手數、勝方不變；FR-005、FR-006、FR-016、US1-5；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play、OnlineRoom.play，Store.savedGame 首讀。
C31 頁面已套用同房 revision 9；收到 revision 8 的同步或命令回應；保持新盤、手數及回合；FR-004、US1-4、UI §3.4；F2 公開對局畫面，透過 B2/B3 HTTP 回應到達順序控制。
C32 已顯示目前房間；舊房間回應晚到；保留當前房與盤；FR-004、UI §3.4；F1/F2 畫面及 B2/B3 HTTP 回應。
C33 模式選單；分別進同機雙人與人機並落子；同機紅黃輪替，人機各下一手且電腦回合停手；FR-017、US1-8；F1 模式選單及相應公開棋盤。
C34 已進入線上對局；查看背景、棋色、字體與可操作欄；反映深藍、紅黃、系統 sans-serif 及可聚焦欄；FR-018、US1-8、UI §2；F1/F2 線上頁。
C35 本機兩前景頁無加延遲；合法落子確認後計至對手看到該手和新回合；≤2 秒；NFR-001、SC-002；F2 真實雙頁、B2 確認、B3 同步。
C36 進行中且兩席未過期；小明確認離房；小華勝、結果 resignation、盤鎖定；FR-008、US2-1；F3 確認離房、B3 POST /api/online/rooms/{roomId}/leave、Service.leave、Store.leave、OnlineRoom.resign，Store.savedGame 首讀。
C37 已暫停、原離房者仍具資格且兩席皆未到期；離開；仍判認輸且不動既有棋步；FR-008、FR-010、OpenAPI /api/online/rooms/{roomId}/leave；B3 POST /api/online/rooms/{roomId}/leave、Service.leave、Store.leave，領域 resign 缺離線授權，Store.savedGame 首讀。
C38 終局已有勝方；以仍具權限的原席位離場；只退出，既有裁定不變；FR-016、OpenAPI /api/online/rooms/{roomId}/leave、D2；F3 離開、B3 POST /api/online/rooms/{roomId}/leave、Service.leave、Store.leave，Store.savedGame 首讀。
C39 對手最後在線差 1 微秒才到 5 秒，發起者在線；原席位同步；對手仍在線，己方可依原回合落子；FR-009、OpenAPI /api/online/rooms/{roomId}/sync、D3；F3、B3 POST /api/online/rooms/{roomId}/sync、Service.sync、Store.sync、OnlineRoom.evaluate/checkIn，Store.members 取證。
C40 恰 5 秒，輪到在線者且對手沒回來；在線者送有效落子；拒絕暫停，棋步、結果、兩席最後在線時間保留；FR-009、FR-010、US2-2；F3/B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play，Store.savedGame/members 首讀；sync 與排程另能評估暫離。
C41 恰 5 秒，觀察者在線；同步並讀畫面；paused、對手暫離、盤與回合保留；FR-009、US2-2；F3、B3 POST /api/online/rooms/{roomId}/sync、Service.sync、Store.sync、Store.assessRooms、OnlineRoom.evaluate/checkIn；排程也能先造成暫停。
C42 本局已下一手後原頁離線至 29.999999 秒，對手保持在線；原憑證同步返回；同房同席、同棋局同一手及原回合，恢復 playing，僅原席更新在線時間；FR-010、FR-011、FR-015、SC-004；F3 重整、B3 POST /api/online/rooms/{roomId}/sync、Service.sync、Store.sync、OnlineRoom.checkIn，Store.members/savedGame 首讀。
C43 兩席暫離但皆未到期，先回來的一席為原身分；同步；只更新來訪者，保留 paused 及棋步，另一席返回後才恢復；FR-009、FR-010、OpenAPI /api/online/rooms/{roomId}/sync；F3、B3 POST /api/online/rooms/{roomId}/sync、Service.sync、Store.sync、OnlineRoom.checkIn，Store.members 取證。
C44 已下一手且原席斷線；在期限內重啟服務並由原瀏覽器重整同步；同房、席位、盤、回合及原期限；FR-011、FR-015、US2-3、SC-004；F3、B3 POST /api/online/rooms/{roomId}/sync、同一資料庫重啟、Store.members/savedGame 只讀。
C45 原席暫離而房外訪客只知房碼；嘗試加入及以外人憑證同步；不能接管舊座位或讀房；FR-011、FR-016、US2-3；F1/F3、B1 POST /api/online/rooms/join、B3 POST /api/online/rooms/{roomId}/sync、Service.join/api/online/rooms/{roomId}/sync、Store.joinRoom/api/online/rooms/{roomId}/sync。
C46 恰 30 秒且對手在線，逾期原席以原憑證同步；回終局 timeout／對手勝，canAct=false，確認保存且逾期席未續期；FR-010、US2-4、OpenAPI 共用規則；F3、B3 POST /api/online/rooms/{roomId}/sync、Service.sync、Store.sync、OnlineRoom.checkIn；Store.savedGame/members 首讀，排程、其他同步或命令可先裁定。
C47 恰 30 秒且對手在線，來訪者是在線席；同步；保存 timeout／來訪者勝，逾期席不續期；FR-010、US2-4、OpenAPI /api/online/rooms/{roomId}/sync；B3 POST /api/online/rooms/{roomId}/sync、Service.sync、Store.sync、OnlineRoom.checkIn；排程及兩席同步可先裁定，Store.savedGame/members 首讀。
C48 一席恰 30 秒、對手暫離仍未到期；逾期者同步；只能看到等待且無操作資格，兩席時間照舊、本局仍未裁定；FR-010、US2-4；F3、B3 POST /api/online/rooms/{roomId}/sync、Service.sync、Store.sync、OnlineRoom.checkIn；Store.members/savedGame 首讀，assessRooms 能另外評估但不代表返回。
C49 一席已逾期、另一席暫離且仍有期限；後者同步返回；回應前保存 timeout／返回者勝，逾期席時間不改；FR-010、US2-4；F3、B3 POST /api/online/rooms/{roomId}/sync、Service.sync、Store.sync、OnlineRoom.checkIn；Store.members/savedGame 首讀，排程可評估但不能替該席回來。
C50 兩席都達 30 秒、尚無裁定；逾期原席同步；回應前保存 void，無勝方，兩席都未續期；FR-010、US2-4；F3、B3 POST /api/online/rooms/{roomId}/sync、Service.sync、Store.sync、OnlineRoom.checkIn；Store.savedGame/members 首讀，排程與其他合格命令可先裁定。
C51 一席恰 30 秒且對手在線，無 HTTP context；主動執行房間定時評估交易一次；保存 timeout 與對手勝，兩席時間不變；FR-010、plan B3、D2/D3；Store.assessRooms(Clock) 寫入，Store.savedGame/members 首讀；排程包裝宣告非公開，OnlineRoom.evaluate 可驗計算。
C52 一席已逾期、對手暫離仍有期限，無 HTTP context；執行定時評估交易；對局仍未裁定、兩席不續期；FR-010、plan B3；Store.assessRooms(Clock)、OnlineRoom.evaluate，Store.savedGame/members 首讀；已提交 paused 缺 Store 唯讀房況入口。
C53 兩席都達 30 秒且尚無裁定，無 HTTP context；執行定時評估交易；保存 void、無勝方、兩席不續期；FR-010、plan B3；Store.assessRooms(Clock)、OnlineRoom.evaluate，Store.savedGame/members 首讀。
C54 一席恰 30 秒、另一席在線，輪到逾期席；逾期席送正確一手；拒絕落子、期限不延，回應前保存 timeout／在線席勝；FR-005、FR-010、FR-016、OpenAPI 共用規則；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play，Store.savedGame/members 首讀；OnlineRoom.play 僅落子，sync/排程會另裁定。
C55 一席恰 30 秒、另一席在線，輪到在線席；在線席送正確一手；拒絕落子、回應前保存 timeout／在線席勝且不續期；FR-005、FR-010、FR-016、OpenAPI 共用規則；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play，Store.savedGame/members 首讀；sync/排程會另裁定。
C56 一席恰 30 秒且對手在線；逾期席送離開；拒絕離房、未釋原席、未續期，回應前保存 timeout／在線席勝；FR-008、FR-010、FR-016、OpenAPI 共用規則；B3 POST /api/online/rooms/{roomId}/leave、Service.leave、Store.leave，Store.savedGame/members 首讀；OnlineRoom.resign 缺資格與持久化，sync/排程可先裁定。
C57 一席恰 30 秒且對手在線；在線席送離開；回應前須已保存 timeout／在線席勝，按終局離場，不能改判認輸；FR-008、FR-010、FR-016、OpenAPI /api/online/rooms/{roomId}/leave；B3 POST /api/online/rooms/{roomId}/leave、Service.leave、Store.leave，Store.savedGame/members 首讀；sync/排程可先裁定。
C58 一席恰 30 秒且對手在線；逾期席送合規文字；拒絕新增且不續期，回應前保存 timeout／在線席勝；FR-010、FR-013、FR-016、OpenAPI 共用規則；B4 POST /api/online/rooms/{roomId}/messages，GET /api/online/rooms/{roomId}/messages、Store.savedGame/members 首讀；sync/排程可先裁定。
C59 一席恰 30 秒且對手在線；在線席送合規文字；保存 timeout／在線席勝，依終局會籍送訊且不延長期限；FR-010、FR-012、FR-016、OpenAPI 共用規則；B4 POST /api/online/rooms/{roomId}/messages，GET /api/online/rooms/{roomId}/messages、Store.savedGame/members 首讀；sync/排程可先裁定。
C60 一席已達 30 秒、對手仍在期限內但暫離；對手為當前玩家，送合法落子；拒絕且不把對手當作返回，既有棋步、期限與未裁定結果照舊；FR-009、FR-010、OpenAPI /api/online/rooms/{roomId}/moves；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play，Store.savedGame/members 首讀。
C61 一席已達 30 秒、對手仍在期限內但暫離；具資格對手離房；按暫停中認輸處理且不先以返回判對手逾時；FR-008、FR-010、OpenAPI /api/online/rooms/{roomId}/leave；B3 POST /api/online/rooms/{roomId}/leave、Service.leave、Store.leave，Store.savedGame/members 首讀。
C62 一席已達 30 秒、對手仍在期限內但暫離；具資格對手發合規訊息；既有棋步與未裁定結果不改，亦不以發訊息續期或判勝；FR-010、FR-012、OpenAPI /api/online/rooms/{roomId}/messages；B4 POST /api/online/rooms/{roomId}/messages，GET /api/online/rooms/{roomId}/messages、Store.savedGame/members 首讀。
C63 雙方均已達 30 秒、尚未裁定；任一原席分別在獨立對局送有效落子、離開、訊息；各命令拒絕且回應前保存 void，棋步、會籍、訊息及期限無命令副作用；FR-010、FR-016、OpenAPI 共用規則；B2 /api/online/rooms/{roomId}/moves、B3 /api/online/rooms/{roomId}/leave、B4 POST /api/online/rooms/{roomId}/messages；Store.play/api/online/rooms/{roomId}/leave 可單獨比較，Store.savedGame/members 與 GET /api/online/rooms/{roomId}/messages 首讀。
C64 對局已有一手；獨立隔離一頁，控制最後在線，分別演練期限內返回及逾時；合格時恢復原席與盤，逾時鎖盤並顯示裁定；US2 Independent Test、FR-009～FR-011、SC-004；F2/F3 真後端雙頁、B3 POST /api/online/rooms/{roomId}/sync。
C65 終局已確定後時間推過兩席期限；逾期原席再次同步及執行定時評估；結果與勝方保留，逾期席未續期；FR-010、FR-015、FR-016；B3 POST /api/online/rooms/{roomId}/sync、Service.sync、Store.sync/assessRooms，Store.savedGame/members 首讀。
C66 進行中、未碰時間門檻；輪到原席時合法落子；棋步被確認，兩席最後在線時間仍原值；FR-010、D3；B2 POST /api/online/rooms/{roomId}/moves、Service.play、Store.play，Store.members 首讀。
C67 兩席合法且有一手棋；兩人送「你好」「換你」；按原序、暱稱與原文讀回，盤與回合保留；FR-012、FR-015、US3-1；F4、B4 POST/GET /api/online/rooms/{roomId}/messages、B3 sync 可顯示但會續期。
C68 保留一則房內訊息、第三人只有房碼；第三人讀、寫及嘗試從同步讀；拒絕且無房內訊息、原房清單不增；FR-013、FR-016、US3-2、SC-005；B4 GET/POST /api/online/rooms/{roomId}/messages、B3 POST /api/online/rooms/{roomId}/sync、F4 房外限制。
C69 已有訊息；成員送兩個空格、空字串和 101 個碼位；各自拒絕，清單原序與草稿保持；FR-013、US3-2、OpenAPI /api/online/rooms/{roomId}/messages、UI §5；F4、B4 POST /api/online/rooms/{roomId}/messages 及 GET 首讀。
C70 聊天可用；分別送 1、99、100 個 Unicode 碼位，含補充平面字元；接受且原文字串完整；FR-013、OpenAPI /api/online/rooms/{roomId}/messages、D4；B4 POST/GET /api/online/rooms/{roomId}/messages，F4 可驗字數提示。
C71 兩位成員；送出「<b>將軍</b>」；對手讀到原字串，無對應 HTML 元素；FR-014、US3-3；F4 訊息呈現、B4 POST/GET 保留字串。
C72 合法訊息已提交或兩次送出競爭同操作識別；重送同操作；一筆訊息、相同原序號和收據；FR-016、OpenAPI /api/online/rooms/{roomId}/messages、D4；B4 POST/GET /api/online/rooms/{roomId}/messages。
C73 同房兩位成員各用獨立操作識別；同時送不同文字；兩則各一次、序號唯一且兩席按相同順序讀；FR-012、FR-016、D4；B4 POST/GET /api/online/rooms/{roomId}/messages。
C74 對局未到期且最後在線時間早於讀寫時點；在獨立對局分別 GET 與合法 POST 聊天；均無在線續期或棋步變更；FR-010、FR-012、OpenAPI /api/online/rooms/{roomId}/messages；B4 GET/POST /api/online/rooms/{roomId}/messages，Store.members/savedGame 首讀；B3 sync 會續期。
C75 等候與終局會籍仍有效；分別讀寫訊息；合法內容成功且終局不改；FR-012、FR-015、spec 入房前提、OpenAPI /api/online/rooms/{roomId}/messages；F4、B4 POST/GET /api/online/rooms/{roomId}/messages，Store.savedGame 取證。
C76 兩席和房外訪客、獨立棋局；房內依序送兩則、按原身分重整且房外讀寫；房內同序同暱稱及內容、棋盤不動、房外讀到零筆；US3 Independent Test、FR-012、FR-013、FR-015、SC-005；F4 真後端、B4 POST/GET、B3 同步。
C77 已確認棋步、終局和訊息；同資料庫重啟後原身分讀回；識別、棋步、勝方及訊息原序保存；FR-015、SC-004、D2～D4；B3 POST /api/online/rooms/{roomId}/sync、B4 GET /api/online/rooms/{roomId}/messages、Store.savedGame/members，F3/F4 原頁。
C78 有效原席與正確房識別；改用缺少、無效或其他房憑證提交準備、落子、離開與聊天，在活躍房內觀測；拒絕且沒有目標命令效果或房內資料；FR-016、OpenAPI 各命令；B1～B4 HTTP、具名 Service/Store 可核對相應授權層，Store 的 tokenHash 無法替代 Bearer 接線。
C79 一步即可連四且離房者具資格；以兩種已確認的順序執行終局落子與離場；先連四則保留勝局，先離開則保留認輸且無新增棋步；FR-006、FR-008、FR-016；B2/B3 HTTP、Store.play/api/online/rooms/{roomId}/leave，Store.savedGame 首讀；領域只保留純規則。
C80 房間可合法寫入；在寫入或收據交易中斷、再以相同操作重送；若交易未成須無殘留，若已提交重播原結果；FR-015、FR-016、research §3、D1～D4；各 HTTP 命令與具名 Store 交易；回應遺失可控，部分提交的故障時點無可證控制。
C81 一席恰 5 秒且未到期，無 HTTP context；執行定時評估交易；房間暫停且棋步及期限照舊；FR-009、plan B3；Store.assessRooms、OnlineRoom.evaluate；Store.savedGame/members 唯讀可見盤與期限，沒有 Store 唯讀房況。
C82 等候房、只剩最後空席，第二席和另一方準備競合；以生效先後觀測；只有兩個有效席位均準備才開局；FR-002、FR-003、FR-016；B1 /api/online/rooms/join 與 /api/online/rooms/{roomId}/ready、Store.joinRoom/api/online/rooms/{roomId}/ready，Store.members/savedGame 首讀。
C83 已有合法回應但盤面仍落後；收到較低 revision 的命令收據和當前房間快照；收據只確認原操作，畫面依最新同房快照；FR-004、FR-016、OpenAPI 共用規則；F2、B2/B3 HTTP；Store 的原收據只能檢核重播值。
C84 有兩席且對手剛滿 30 秒；兩席不同終局路徑存在，先完成合法連四或認輸後再定時評估，另取時間先到再要落子或離開；按實際生效順序保留唯一結果；FR-006、FR-008、FR-010、FR-016；B2/B3 HTTP、Service.play/api/online/rooms/{roomId}/leave、Store.play/leave/assessRooms，Store.savedGame 首讀。
C85 一席恰 30 秒、對手仍在期限內但暫離；逾期席以正確有效輸入分別嘗試落子、離開、發訊息；拒絕且既不續期也不提前裁定；FR-010、FR-016、OpenAPI 共用規則；B2 /api/online/rooms/{roomId}/moves、B3 /api/online/rooms/{roomId}/leave、B4 POST /api/online/rooms/{roomId}/messages；Store.play/api/online/rooms/{roomId}/leave、Store.savedGame/members 與 GET /api/online/rooms/{roomId}/messages；同步與排程也可能評估等待。
C86 房內原席在等待對手或已終局，房外訪客仍只有房碼；分別讀 GET 訊息；具會籍原席可讀，讀取不更改在線時間和裁定；FR-010、FR-012、FR-013、OpenAPI GET /api/online/rooms/{roomId}/messages；B4 GET /api/online/rooms/{roomId}/messages，Store.members/savedGame 取證。
C87 一局已滿 30 秒且對手狀態可決定終局，排程在執行交易時讀寫出錯；下一次獨立評估；以既有時間重新裁定，無半完成終局；plan B3、FR-010、FR-015、FR-016；Store.assessRooms(Clock)，Store.savedGame/members 首讀，實際交易中斷控制尚無證據。
