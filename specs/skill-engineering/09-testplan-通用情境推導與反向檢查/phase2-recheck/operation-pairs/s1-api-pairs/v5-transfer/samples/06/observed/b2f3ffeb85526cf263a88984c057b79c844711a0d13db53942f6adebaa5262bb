# 四子棋線上雙人對戰選案摘要

入選 86 個候選來源，其中 C80 的回應遺失情境由既有案例保護。開發順序 US1 → US2 → US3。續局依賴 US1 的建房、雙席與已確認棋步，聊天重整與重啟依賴原身分恢復。各故事依資料庫、後端、雙頁驗收、前端補充排序。

- F1 模式與房間等候、F2 對局棋盤與結果、F3 斷線、返回與離開、F4 房內聊天，走 Playwright 真實雙頁。NFR-001 放入 US1 驗收，使用已確認落子到對手可見棋步與回合的 2 秒門檻。
- B1 房間准入與準備、B2 行棋及結果、B3 同步、離開與續局、B4 房內訊息，走 Maven verify 的 HTTP 組，純棋規可走 OnlineRoom.play/snapshot。
- D1 房間、席位與操作結果、D2 棋局、落子與裁定、D3 最後在線與重連期限、D4 訊息恢復及排序，走 Maven verify 的 Testcontainers 真 MySQL 組。直接測 D1～D3 的公開 Store 方法，D4 無公開 Store 方法證據，用訊息 POST/GET 真庫整合。HTTP 保護 Bearer 授權、傳輸及回應，Store 保護已提交的棋步、勝方、席位與最後在線時間。

依 [規格](project/specs/001-connect-four-online/spec.md)、[介面盤點](project/specs/001-connect-four-online/plan.md)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI 規劃](project/specs/001-connect-four-online/ui/plan.md) 與 [研究 §2–4](project/specs/001-connect-four-online/research.md)。

## 前置資料與觀測

- 使用每案重置的隔離 MySQL。時鐘從 2026-12-13T00:00:00Z 起算，分別建立並保留兩席的最後在線時間。固定小明先手，另用可控的另一抽籤結果驗先手可為小華。重啟保留原庫與時鐘。兩個瀏覽器頁面使用獨立身分。
- 「小明的等候房」在建房已驗後可用，「小明與小華的雙席房」在加入已驗後可用，「小明先手空盤」在準備已驗後可用，「小明已在欄 1 下一手」在合法落子已驗後可用。各層使用對應層已驗證的建立入口。「一席暫離」及「兩席暫離」依 US2 已驗的時間與同步邊界重建，「已保存房內訊息」依 US3 已驗的送出操作建立。
- 滿欄用欄 3 連下六手。兩組滿盤欄序在第 42 手前均未終局。和局為 5、4、6、1、5、7、1、4、2、2、3、5、7、3、2、4、4、1、4、1、3、2、6、3、4、3、3、5、2、6、6、2、7、5、5、1、1、7、6、6、7、7。最後一格連四為 1、2、2、2、5、4、4、3、3、5、2、3、5、7、4、2、2、5、3、4、6、5、3、3、6、5、4、1、1、4、1、1、7、6、7、1、7、7、7、6、6、6。
- Store 隔離案例先完成資料遷移，停止 HTTP context 後才建立前提。直接呼叫命令後先用 members、moves、savedGame 唯讀取證。HTTP 案例先看回應與唯讀通道，再同步。同步會續期或裁定，定時程序及其他命令也可能先裁定。現有 online context 有排程宣告及可控時鐘，缺單獨暫停排程或識別寫入者的證據。Store 直接執行的完整交易效果待實作核對。[Store 摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt) · [測試環境摘錄](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java) · [排程摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)

## 入選與去向

- **C01、C24、C35｜US1 雙頁驗收**。兩個獨立頁面建房、加入、準備後交替下欄 1、2 至七手直連四。核對兩頁的同房、席位、盤面、回合與勝方，並在本機雙前景、無額外延遲下量測每手確認至對手顯示該手及新回合的時間，每手 ≤2 秒。C01 保留在旅程並由准入資料存取案例驗證持久席位。
- **C02、C07｜US1 准入操作重送**。建房與加入各保留一個重送行為，固定原憑證、操作識別和內容，比對原收據與有效座位。
- **C03、C04｜US1 准入拒絕**。滿房和未知房碼分案。滿房同時保護原兩席，未知房碼核對拒絕原因。
- **C05｜US1 入房欄位**。分別保留缺暱稱與缺房碼的對應欄位提示。
- **C06、C09｜US1 准入交易競爭**。最後空席競爭與跨房共用收據鍵競爭分案。使用 Store 及兩房唯讀席位核對提交結果。HTTP 保留原身分、輸入與回應，但不以同時起跑推定誰先。
- **C08｜US1 收據衝突**。選同憑證同操作識別，分別改內容、動作或目標，比對衝突及原操作未遭改寫，含可達的跨命令組合。
- **C10、C11、C12、C82｜US1 準備與唯一開局**。分別保護單席準備、雙席準備只開一局、已開局再次準備不開第二局。C82 以入房前嘗試準備、雙席在位後再準備的可達順序併入，先入房成功才可用第二席原憑證。Store 檢查持久棋局及席位，HTTP 核對角色與空盤。
- **C13、C14、C15｜US1 等候房離開**。保留釋位清準備、末席離場使房碼失效、同操作重送原收據三個獨立行為。先讀 Store.members 再補位，避免補位掩蓋離場後的準備狀態。
- **C16、C18、C19、C20、C21、C30｜US1 拒絕落子**。未開局、錯誤玩家、舊手或棋局、滿欄、越界、終局後分案。欄 0 和 8 併為越界資料組，舊棋局與舊手數保留各值。第一個持久讀取走 Store.savedGame，確認拒絕時保留原棋步和已定結果。
- **C17｜US1 確認合法一手**。用已占一格的欄核對最低空格、手數和換手。Store 讀回棋步，HTTP 驗欄列與回合，雙頁驗使用者所見。
- **C22、C23｜US1 重送與同手競爭**。同操作重播原收據與不同操作識別競爭下一手分案。各核對只有一筆新增棋步且只換手一次。
- **C25、C26、C27｜US1 連四方向**。合併為落子判勝的資料組，橫與兩種斜向保留各自序列，直向由雙頁驗收保護。用公開 OnlineRoom.play/snapshot 驗規則，真 HTTP 旅程保留序列化、授權和終局 UI。
- **C28、C29｜US1 滿盤結果**。分別保護無連四滿盤為和局與最後一格連四優先。前者的畫面驗和局與鎖盤。
- **C31、C32、C83｜US1 晚到回應**。以畫面驗同房新快照不被低版本同步或命令回退。跨房另保護房間身分。收據只確認原命令，和快照的新舊判定保留在同一公開畫面保護。
- **C33、C34｜US1 模式和桌遊畫面**。分別從模式選單驗同機與人機能繼續走棋，線上頁驗指定視覺及欄控制。人機策略細節缺既有可執行應用與規格，列未涵蓋。
- **C36、C37、C38｜US2 離房與已定結果**。進行中認輸及未逾期暫停時認輸覆蓋兩種可達狀態，終局後離場只保留既有裁定另案。HTTP 驗原憑證，Store 留下首讀結果，F3 驗提示與鎖盤。
- **C39、C40、C41、C81｜US2 五秒邊界**。保留 4.999999 秒仍可行棋、恰 5 秒同步顯示等待、恰 5 秒有效回合落子遭拒。落子以 Store.play 配合唯讀棋步與時間，避免同步代做在線更新。C81 可證定時交易未改棋步或期限及領域計算為暫停，已提交的 paused 缺公開唯讀房況，該部分進入風險。
- **C42、C43｜US2 續局資格**。保留期限內恢復原席並續期，以及雙方暫離只有一方返回仍等待兩種結果。Store.sync 可單獨執行並查看時間與已確認棋局，HTTP 核對同房同席和回合；領域 checkIn 只保留時間計算的輔助證據。
- **C44、C45｜US2 重啟和原席位權限**。同庫重啟以原身分返回，另驗第三人僅持房碼不能接管或讀取房間；前者與聊天故事的終局及訊息重啟讀回互補。
- **C46、C47、C48、C49、C50｜US2 同步觸發逾期**。以 Store.sync 分別保留逾期來訪者／在線來訪者、逾期者只能等候、仍具資格一方返回確定勝方、雙逾期作廢。配對原憑證的雜湊，單獨執行後立即讀 savedGame/members，驗證已保存裁定和未續期。等候另看同步回傳狀態，已保存的房況缺單獨唯讀入口。HTTP 仍保留原授權與可見結果。
- **C51、C52、C53｜US2 定時評估交易**。直接執行 Store.assessRooms 檢查單席逾期且對手在線、對手尚可返回、雙席逾期三種分支。savedGame/members 判定裁定和期限，Store 宣告缺房況唯讀；定時接線、啟用及交易失敗後重試皆有待實際驗證。
- **C54、C55、C56、C57、C60、C61｜US2 具資格角色的命令與逾期競合**。各保留有效輪次的逾期／在線落子、逾期／在線離場，以及對手仍有時限但暫離時的落子／離場。以 HTTP 驗憑證、拒絕與可見結果。另以 Store.play/leave 在相同房況、席位、輪次及輸入執行，固定時鐘與原 tokenHash，無 HTTP context 時首讀 savedGame/members。比較 timeout 及勝方與是否保留棋步、時間、會籍。直接 Store 的交易效果待實作核對；領域 play/resign/finish 缺同等授權與提交，assessRooms 與 sync 是可能先完成裁定的其他寫入者。
- **C58、C59、C62｜US3 發訊息與逾期競合**。保留逾期發訊拒絕、在線方送出時須已裁定，以及未到期暫離者發訊不得返回三種角色結果。先讀 GET 訊息與 Store 保存結果、時間，HTTP 保護狀態及訊息權限。現有宣告只有 POST 可發訊，背景程序仍可能先裁定，無法把逾期裁定獨立歸因於 POST。
- **C63、C85｜US2／US3 命令遇到等待或雙逾期**。依落子、離場、發訊途徑分別保留等待時禁止逾期方操作、雙逾期在回應前保存作廢。直接 Store.play/leave 保護可獨立比較的交易效果。聊天保留 HTTP 與首次唯讀觀測，排程歸因同發訊競合。
- **C64｜US2 雙頁驗收**。每種續局結果以獨立房先下一手，隔離一位原玩家、控制最後在線時間，驗證期限內取得原盤與回合、逾時顯示與鎖盤。HTTP 時序使用實際生效條件，畫面驗收不承擔交易寫入者歸因。
- **C65、C84｜US2 終局不可覆蓋**。先確認連四、認輸或逾時結果才推進時鐘及返回，並保留先到時間門檻再送命令的相應競合案例。以逐步完成事件的已知順序和唯一裁定檢查；未證明真正重疊的提交順序。
- **C66｜US2 成功落子不續期**。用尚未到門檻且會成功的一手驗證兩席最後在線時間照舊，補足拒絕分支無法證明的行為。
- **C67、C76｜US3 雙頁驗收**。兩位玩家與一位房外訪客，在同房依序送兩則訊息及原頁重整，核對相同訊息順序、發訊者、內容與不變的棋盤回合。C67 的資料與同房行為併入旅程，房外讀寫與空清單另外走 HTTP。
- **C68、C78、C86｜原身分及讀寫權限**。保留讀、寫與同步的房外拒絕，以及缺少／無效／其他房憑證的各公開命令；仍具會籍的原席對照 GET 聊天可讀且不續期。外人當下的拒絕與房內持久資料使用唯讀通道核對。
- **C69、C70｜US3 聊天內容邊界**。至少一個非空白碼位、上限 100 及超限各保留，1/99/100 個碼位共用成功行為並包含補充平面字元，空白和超長保留各自錯誤。F4 順帶驗草稿與提示。
- **C71｜US3 文字呈現**。使用公開 UI 驗標記樣式輸入顯示原文字串，DOM 無對應元素。
- **C72、C73｜US3 訊息重送與並發順序**。同操作重播比對原序號與唯一訊息；不同原席並發保留每筆唯一及兩席同序。GET 訊息為唯讀通道。
- **C74、C75｜US3 聊天不改棋步及在線時間**。將合法讀取和發送各自檢查最後在線時間，並保護等候／終局會籍可聊天、已定結果不可改。
- **C77｜US3 同庫重啟讀回**。保留發訊者、原序、座位與持久棋步及結果的讀回。與 US2 期限內恢復旅程共用啟動環境，各用獨立房資料。
- **C79｜US2 終局落子與離場先後**。分別令合法連四或仍合格離場先完成，再提交另一操作。檢查棋步與持久終局一經確認即維持。重疊時誰先提交無公開順序證據。
- **C80｜交易中斷風險**。回應遺失後重播的分支併入 C02、C07、C22、C72；排除指定交易中斷點的測試，只有交易設計及連線工廠宣告，尚缺可驗證的故障時點。
- **C87｜定時交易失敗風險**。排除可重現部分交易失敗的斷言，參考摘錄沒有可驗證的故障注入時點；C51～C53 保留無故障的獨立評估交易與首讀。

## 涵蓋與限制

- US1-1～8 由雙頁驗收、准入拒絕、準備、合法與非法落子、終局、等候房離開及模式／外觀案例保護。US2-1～4 由離房、五秒邊界、原席／重啟及逾期分支保護。US3-1～3 由聊天旅程、HTTP 權限及內容邊界、純文字呈現保護。
- FR-001～FR-007 與 FR-017～FR-018 落在 US1。FR-008～FR-011 落在 US2 及受期限影響的聊天案例。FR-012～FR-014 落在 US3。FR-015、FR-016 由各故事的持久回讀、權限、重播、競合及唯一終局保護。SC-001／002 對應 US1 雙頁，SC-003 對應同手重送，SC-004 對應 US2 續局與 US3 同庫重啟，SC-005 對應聊天旅程與房外拒絕。
- 精準邊界與資料庫競爭由後端驗證。視覺、回合控制、渲染和 2 秒本機門檻由瀏覽器驗證。對戰技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管與歷史清單依規格排除。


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
