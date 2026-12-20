# 四子棋線上雙人對戰選案摘要

開發順序為 US1 → US2 → US3。US2 先依賴 US1 的雙席、開局和合法落子；US3 使用同房權限、已開局棋盤與 US2 的原身分恢復。各故事先建立所需的持久化和後端保護，再跑旅程與額外畫面檢查。

## US1 建房、開局與七手終局

- C01、C02　建房和加入分開驗證，保存兩個原席並向兩瀏覽器顯示同一房碼。
- C03　滿房與無效房碼分為兩個拒絕原因；不存在與已關閉的房碼共用失效檢查，與離房狀態串接。
- C04　兩名新訪客同爭最後一席，只能分配一次。
- C05、C06　建房與加入分別保留其重送案例；同 ID 改輸入時沿用跨操作衝突案例。
- C07、C08　第一席準備不開局；兩席準備才開一局。先手兩個可控結果、雙方準備交錯、重送與後續準備共用同一開局保護。
- C09、C10　等候房離房依仍有他人與空房分案。先讀席位及準備，再補位；空房以原碼確認已失效。
- C11　合法落子的重力、手數與輪替。
- C12、C13、C14、C15、C16　錯誤角色、棋局或手數、滿欄、越界及終局後落子各保留。合法欄界併入合法落子；錯棋局與舊手數共用拒絕案例的兩組資料。
- C17、C18　相同操作的並行與重送共用一次落子／同收據檢查。不同操作競爭同一手各自受行棋資格限制，獨立保留。
- C19、C20、C21　橫、直及兩斜向共用連四資料組。無連四滿盤與末手連四優先各保留，經公開規則判定並用 HTTP 驗證可見結果。
- C22　D1/D2 直接測公開存取。分別驗證房與席位，以及排序的棋步、已保存棋局及裁定；同庫重建以 members、moves、savedGame 讀取。
- C23　唯一 US1 Acceptance Journey。兩個瀏覽器分頁從建房、加入到準備，依實際先手落七手直連四，逐手驗證 UI 最終狀態與終局鎖盤。
- C24　棋盤收過最新狀態後再交付舊盤及他房快照，用 F2 的盤、手數與回合辨識回退。採既有 HTTP 回應點控制交付順序。
- C25　同機輪替與人機一輪各從公開模式選單進入。
- C26　線上畫面的指定配色、棋子、字體和欄位控制。
- C27　獨立保留本機雙頁同步門檻。US1 旅程後另以至少一次已確認的非終局落子，量測確認到對手見該手與新回合，單次合約上限為 2 秒。
- C77　滿房、失效房碼、重送、非法落子與終局鎖盤的畫面檢查。依各行為併入准入、準備、落子或旅程相應的前端檢查，保留使用者可見回饋。

## US2 離線、返回與終局

- C28、C29　在線及暫停兩種仍具資格的離房共用認輸保護，重送檢查首筆收據和無快照回應。以未離席方顯示裁定。
- C30　先有連四時，離房、同步、定時評估或聊天均不更改終局。依仍可執行的操作角色區分，與跨操作競合案共用終局不變檢查。
- C31、C32、C69　5 秒門檻。公開領域判定補齊門檻前、恰好到達及到達後的時間值；當手的合法落子與暫停拒絕由 HTTP 驗證，公開存取驗棋步和在線時間；定時入口另保留 D3 運行路徑。
- C33　原身分在 30 秒前同步，保留席位與原盤；以公開讀取比較兩席時間，確認只更新返回者。
- C34、C75　同庫跨 HTTP 重啟及原頁原身分恢復。未到期、到期後另一席可返回及雙席過期分開保留；第三頁只持房碼的接管拒絕沿用准入和權限檢查。
- C35　唯一 US2 Acceptance Journey。先確認一手，隔離一頁，按獨立分支驗暫停、期限內回同席和逾期裁定，保留端到端畫面與認證。
- C48、C49　到期與在線對手的落子分角色情境。分房令到期者或仍在線者為合法當手，目標操作的第一個持久結果都應是在線者 timeout 勝。各保留 HTTP，另比較無排程 Store.play。
- C50、C51　到期與尚可重連但暫離的對手，各自作合法當手。落子拒絕且未裁定，兩個角色都不延長期限；等待呈現交由 B3/F3。
- C52　雙席已到期的落子。在任一有輪次資格的原角色送合法欄後，拒絕落子且保存 void；首讀先看棋步、結果及原時間。
- C53、C54　到期與在線對手的離房分角色保留。到期者拒絕且不釋席；在線者可離席，但已到點的 timeout 勝不變為認輸。以 Store.leave 及非離席方的結果檢查和 HTTP 分別納入。
- C55　到期者離房、對手尚可重連但暫離。到期者拒絕、尚無終局、原席及時間保持。
- C56　暫離但仍具期限的成員離房，對手已到期。離房不視為返回，按暫停時有資格者離房判認輸，保留和在線勝方離房不同的結果。
- C57　雙席均到期的離房。拒絕且先保存 void，不釋席、不續期。
- C58、C59　到期者與在線對手分別單獨呼叫同步，均取得在線對手 timeout 勝的結果；到期者不得續期。
- C60、C61、C62、C70　將等待、返回及雙方到期收進同一條裁定分支的獨立資料房。A 到期後先同步只讀等待且不續期；B 在自己期限內返回判 B 勝；兩人到期由原身分同步仍可讀 void。另保留由定時評估形成雙方逾期的路徑。
- C68　D3 單獨執行公開評估。比較 29.999999、30、30.000001 秒及另一席在線、暫離、到期分支，終局由 savedGame 首讀，members 驗兩席時間。與前台排程接線分開取證。
- C71　終局形成後舊身分跨重啟讀終局及命令受限。期限內恢復與這個已到期前提各保留。
- C72　5 秒後、30 秒前的非同步動作分成落子、離房、發訊三種。落子和發訊後直接看兩席時間；離房確認釋位與認輸或等待的適用結果，公開 members 在離席後僅能讀存續席，離席者已保存時間列不作斷言。
- C73、C74　到期評估、合法勝利手與相關命令的順序控制併入先提交終局、期限先到及重疊不變量檢查。重疊案例只宣稱一個合法保存終局，單獨歸因沿用各命令的隔離案例或列風險。
- C79　離房、等待重連、逾時與作廢的畫面結果併入 US2 旅程和 F3 狀態檢查；保留認輸與作廢兩種不同結果。

## US3 房內訊息

- C36　房內讀寫按序、識別發送者，聊天在等候、對局、終局可用。對局中保留棋盤與回合的不變檢查。
- C37　房外讀與寫分開驗證，另一房成員不能跨房存取；原清單可由成員唯讀比較。
- C38　純空白與超長各驗相應拒絕，99、100、101 碼位及非 BMP 字元共用長度界線資料。
- C39　含標記字樣時驗 F4 文字顯示，HTTP 保真併入訊息傳輸。
- C40　相同 ID 重送共用原收據且只保存一則；不同 ID 並行驗證各一且序號唯一、雙方同序。
- C41　同庫重啟後讀回原身分、棋步與訊息順序。驗收使用 B4 GET 和 B3 原身分同步，D4 直接存取僅待有公開宣告時可規劃。
- C42　唯一 US3 Acceptance Journey。兩位玩家與房外訪客依序驗訊息、外部限制及重整後順序。
- C63、C64　A 到期、B 在線時分別由 A 和 B 合法原身分發訊。A 拒絕且不新增，B 照常保存訊息；兩者都應在回應前保存 B 勝。保留 HTTP，裁定寫入者尚待隔離能力。
- C65、C66　A 到期、B 暫離未到期時分別發訊。A 拒絕，B 尚具資格可新增一則，兩者均不讓 B 變成返回者，未出現提早終局。以 GET 及持久時間和棋步取證。
- C67　雙席均到期發訊。拒絕且維持原訊息，應同時保存 void；保留 HTTP，另列寫入歸因限制。
- C76　GET 訊息的業務唯讀檢查，前後比較棋局和在線時間。若執行環境仍有排程寫入，保留讀取與順序驗證，暫不判定 GET 的期限副作用。
- C78　空白、超長及房外的畫面回饋，併入格式拒絕、房外拒絕及 US3 旅程的前端檢查。

## 跨故事保護

- C43　用合法的其他房憑證驗證同房資格。各端點跟隨首次可用的故事，搭配公開唯讀手段驗證拒絕沒有業務資料外洩或無權寫入。
- C44　跨房、跨動作及改輸入競爭同一憑證的操作 ID。以公開命令驗衝突，持久讀取檢查失敗操作沒有部分副作用。
- C45　原操作者的落子及離房收據重播併入各自的重送檢查。額外保留不同憑證不取得同 ID 原收據的授權案例。
- C46　連四與認輸的先提交勝出與並行不變量。分角色控制合法行棋與離房，先後用顯式順序驗證，並行僅驗最終合法集合。

## 排除與驗證限制

- C47　排除故障注入案例。輸入沒有公開控制點可讓錯誤穩定發生在指定提交階段。C44 與 C73 仍保護規格化的衝突、期限及終局結果，故障回滾仍未驗證。
- 到期情境先取 Store.members／moves／savedGame 的公開 SELECT，發訊另由 GET messages 讀取。禁止在首次取證前發同步請求或讓別的命令介入。非終局等待的落盤狀態目前沒有公開 Store 唯讀介面，savedGame 只證尚無終局；等待呈現以 B3/F3 驗證。
- 落子、離房、同步保留 HTTP 授權、回應與接線檢查。另選有相應作用的 Store.play、leave、sync，使用同一個遷移完成的隔離容器與不啟動 HTTP 或定時工作者的 Store 連線；待確認各方法實際採用對應席位 tokenHash、Clock／傳入時間、房鎖及提交語意後，才能主張命令本身保存了裁定。OnlineRoom 只證規則；assessRooms 可獨立改寫裁定，不能代替玩家命令；members、moves、savedGame 與 GET messages 只用來觀察。
- B4 發訊無公開的服務或 Store 等價入口。現有 HTTP 環境宣告使用 online profile，帶有 fixedDelay 排程；只推進 Clock 不能證明排程先後。保留 C63～C67 的 HTTP 責任與可見結果。隔離排程或取得可獨立證明順序與寫入者的公開能力前，尚無法把首次觀察的期限裁定歸因於發訊。此限制同樣適用無法排除排程的 HTTP 落子、離房與同步，較小邊界不取代 HTTP 整合保護。
- D3 定時案例使用明確呼叫 Store.assessRooms(Clock)，排程實際啟用、注入時鐘是否被各元件採用及排程控制均待實作核對。重啟環境可沿用資料庫，HTTP 啟動後首次可能有背景評估，重啟旅程只主張看見正確的恢復結果。
- 房間與操作 ID 引用建立或首次提交的值。具名資料從「空白隔離庫」起步；「小明等候房」在建房驗證後可用，「小明小華雙席房」在加入後可用，「可行棋空盤」在準備後可用，「已有一手棋局」從合法首手後可用，「已有兩筆訊息」從雙方合法發訊後可用。時間基準為 2026-12-13T00:00:00Z；新案例各置於新庫或乾淨資料狀態，跨重啟案沿用原容器。到期測試分別控制兩席時戳及指定當手，未到期一方在線須離上次確認少於 5 秒，暫離可續期須達 5 秒且少於 30 秒。
- 測試層依 plan、research、techstack。F1～F4 使用 Playwright Chromium；若公開狀態模組後續可確認，Node test runner 可補狀態判定。B1～B4 使用 JUnit/Spring Boot HTTP；D1～D4 使用 JUnit/Testcontainers MySQL，合併於 Maven verify。D1 對應房／席／收據、D2 對應棋局／棋步／結果、D3 對應最後在線、D4 對應訊息序。D4 目前由 B4 公開 GET 跨重啟間接取證。既有同機／人機以可見操作回歸為限，參考資料缺完整舊規則。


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
