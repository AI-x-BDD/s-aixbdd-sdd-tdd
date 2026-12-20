# 選案摘要

- **US1 資料層：房、席與唯一開局**（C01, C02, C10, C11, C81）
  以公開 Store 的建房、入房及準備命令建立狀態。members 讀回兩席與各自準備，savedGame 確認第二席準備時才出現唯一空局。建房至開局的 HTTP 證據另由後端與雙頁路徑提供。

- **US1 資料層：棋規與儲存**（C17, C26, C27, C28, C29, C30, C31）
  重力、換手、各連線方向、滿盤和局與滿盤連四優先。合併四種獲勝棋譜成同一行為的資料組，和局與滿盤勝優先各保留獨立判定。OnlineRoom.play 保護規則，Store.play 搭配 savedGame／moves 保護已確認棋步與裁定，雙頁旅程保護實際顯示。

- **US1 後端：准入和席位界線**（C03, C04, C08）
  房滿、不存在、同一憑證使用新 ID 不得重配席。後端檢查拒絕與原席，前端檢查已定義的房滿與無效房碼提示。舊房碼因關閉失效由等候離房保護。

- **US1 後端：最後一席競爭**（C05）
  兩個有效訪客爭最後一席，接受集合恰好一勝一負。members 讀回兩席，不指定哪一位加入者獲勝。

- **US1 後端：准入重送與收據用途**（C06, C07, C09, C82）
  建房、加入各自檢查原收據及席位。收據識別的同憑證變更輸入、目標、動作，以及不同憑證可使用同字面 ID，依差異分案。跨房收據鍵競爭另驗輸家房的準備副作用回滾。

- **US1 後端：準備重送與權限**（C12, C13, C14）
  並行準備、原 ID 重送、新 ID 再準備均保護同一棋局。已落子後檢查盤面與棋局 ID。房外準備獨立驗證拒絕且不更改席位。

- **US1 後端：等候離房**（C15, C16）
  保留有剩餘玩家的等候房且清除準備，先讀有效席再驗證補位。最後一席離開另驗零席及舊房碼失效。

- **US1 後端：拒絕不合法落子**（C18, C19, C20, C21, C22, C23）
  依角色、舊局或錯誤手數、越界、滿欄、終局與無權資格選獨立拒絕，固定其他條件。直接比較 savedGame／moves 保存的棋步、手數、結果；UI 只驗可見提示與欄位鎖定。

- **US1 後端：落子競合與重播**（C24, C25）
  同 ID 並發只確認一手，之後重送保留原收據並回當前盤。不同 ID 同時爭同一手另驗至多一次接受。用保存棋步、對手回合與收據保護每種效果。

- **US1 Acceptance Journey：建房到七手終局**（C32, C33）
  兩獨立前景頁、受控先手，從建房、加入、準備到七手直連四。將同一手從確認成功到對頁看見棋步及新回合的 2 秒上限納入旅程，門檻是逐手可斷言的時間，沒有比例要求。

- **US1 前端：同步失序、模式及樣式**（C34, C35, C36, C37）
  先套用新盤再交付晚到舊盤，另用其他房回應檢查房間識別。由模式選單分別驗同機、人機與線上操作，保留設計列出的色碼、字體與棋盤操作。既有 AI 策略細節缺少可核對實作。

- **US1 後端與前端：請求缺漏**（C83）
  前端沿用空白暱稱與房碼提示，API 保護缺少有效憑證的狀態、落子與聊天請求；與持有其他身分的 403 分開。

- **US2 資料層與後端：認輸和既有終局**（C38, C39, C40）
  保留進行中與暫停期間仍有資格離房、重送、終局只退席及房外離房拒絕。認輸先由 savedGame 和 members 取證，對頁再驗鎖盤。終局維持及拒絕房外離房分別觀測。

- **US2 資料層與後端：5 秒及落子不續期**（C41, C42, C43, C44）
  保留 4.999 秒與正好 5 秒比較，分開在線當前者試落與暫離當前者自己試落。另驗未暫停的成功落子也不刷新兩席在線時間。棋步與在線時間於任何 sync 前先讀。

- **US2 資料層與後端：回房資格及續局**（C45, C48, C84）
  保留 29.999 秒原席返回、兩席暫離時依序續局、房碼與其他憑證不可讀房或接管。合法同步只更新發起席位；兩席未同時在線時先保持暫停，觀測已確認棋步及原回合。

- **US2 資料層與後端：同步觸發的期限裁定**（C49, C54, C55）
  分開已到期席同步且對方在線、先等待後由仍有期限的對手返回、兩席到期後任何原席只讀裁定。Store.sync 隔離定時評估，回應後先讀保存裁定與兩席在線時間。HTTP 路徑另保護原身分授權與結果快照。

- **US2 資料層與後端：落子遇到期限**（C50, C51, C56, C58）
  分開仍在線且輪到的對手、已逾期且原本輪到的一方、雙方均超過期限、只有對方過期且原當前者暫離未到期。保留各分支是否允許行棋、既定的等待或保存裁定，以及棋步與在線時間不變。Store.play 各用可達的原角色與正確手數；另保留 HTTP 拒絕與授權。

- **US2 資料層與後端：離房遇到期限**（C52, C53, C57, C59）
  分開在線且合資格者、已到期者、雙方均到期、另一位暫離且仍有期限。用 Store.leave 隔離排程，分別驗退席或拒絕、既定逾時勝或作廢或維持等待，確認原在線時間；HTTP 另驗錯誤與憑證。

- **US2 資料層：定時評估**（C60, C85）
  無請求時直接呼叫 Store.assessRooms。覆蓋一方到期對手在線、另一方尚有期限而等待、雙方到期作廢，重跑評估也不得續期或覆寫。在 HTTP 環境實際啟用及觸發的時序證據待實作查證。

- **US2 資料層與後端：終局只確定一次**（C61, C62）
  先連四後逾期保留連四、先到期再送合法致勝手時棋步不提交，逾時勝及作廢亦保持。以已提交的首讀和可控時鐘建立兩種處理順序；同期競合不從相同起跑時間推斷先後。

- **US2 Acceptance Journey：暫離、重整及逾期**（C46）
  兩頁先下一手，隔離原頁並以業務時鐘達暫離門檻，檢查仍在線者看見等待及鎖盤，控制期限內重整回到原位與棋步。逾期使用獨立對局，保護對手看到確定結果。

- **US2 後端：同庫重啟續局**（C47）
  關閉後端再用同一測試資料庫啟動，於原期限內用原憑證同步；保護房、席位、棋步、回合與裁定。另由 US3 的同庫重啟保護訊息。

- **US3 後端：保存訊息、排序及對局不變**（C66, C72, C73, C80）
  合法訊息於等候、對局、終局可讀寫。依序傳送、同操作重送及不同操作並發各驗其效果；清單固定按序號，重啟重讀保護訊息、作者及盤面。以 GET 讀清單、savedGame 讀棋步與結果，不假設有可直接呼叫的聊天 Store。

- **US3 後端：訊息准入、格式與純文字**（C67, C68, C69, C70, C71）
  房外讀與寫各自驗證，拒絕後 GET 不見新增；空白、99／100／101 碼位及帶角括號內容依據各分支。前端保留原樣文字和草稿提示，避免用只有 API 內容的斷言代替畫面。

- **US3 後端：聊天不續期**（C74, C75, C79）
  分開合法發送、唯讀清單、暫離原席發訊、對方已到期但自己仍暫離及已到期原席發訊。確認不更新最後在線、不讓暫離者返回，合資格席可發送且結果維持等待。

- **US3 後端：發訊遇到期限**（C76, C77, C78）
  分開到期發訊者被拒、合資格在線對手仍可發、雙方到期後發訊被拒。各保留訊息與在線時間的可驗證效果、應有裁定及 GET／savedGame 首讀。只有 HTTP 發訊入口有證據，裁定是否由該次發訊提交受排程干擾，依下述限制保留。

- **US3 Acceptance Journey：兩席聊天與原頁重整**（C65）
  兩玩家送兩則訊息，原頁重整後和對頁各見原順序、暱稱、文字與未改棋局，第三獨立身分取得零訊息。


## 暫列未涵蓋

- **C63** 部分提交故障場景暫列未涵蓋。來源沒有介於棋步與收據間可控制的公開故障入口，保留收據重送、並發與跨房競爭的可執行原子效果。

- **C64** 定時評估故障回滾與下一次重新判定暫列未涵蓋。缺少可重現的評估交易故障點；保留定時入口無故障的裁定、等候與不續期。


## 開發順序、公開邊界與環境

1. US1 先建立房、席、棋局和已確認棋步。後端先有 D1、D2 的儲存與規則，再有 B1、B2、B3 的入房、落子和基本同步，隨後完成 F1、F2 的旅程與畫面分支。
2. US2 使用 US1 的對局和一手棋譜。先驗 D2、D3 的時間與保存，接 B2、B3 的 HTTP 資格和重啟，再驗 F3。
3. US3 使用 US1 房、盤與 US2 原位恢復。D4 的保存與排序經 B4 的 HTTP 寫入、唯讀清單及同庫重啟取證；F4 檢查文字及使用者能看到的順序。

| 編號 | 介面 | 端點類型 | 斷言來源與公開邊界 | 故事 | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3.3 O1/O3/O5、§4 等候 | US1 | Chromium |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §3.3 O2、§4 棋局、§5 舊回應 | US1、US2、US3 | Chromium |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3.3 O3、§4 等待／認輸／逾時 | US2、US3 | Chromium |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3.3 O4、§4 房外及 §5 訊息 | US3 | Chromium |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom、joinRoom、markReady；POST 建房、加入、準備 | US1、US2、US3 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove；POST moves、OnlineRoom.play | US1、US2、US3 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI syncRoom、leaveRoom；POST sync／leave | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage、listMessages；POST／GET messages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership；Store.registerRoom、joinRoom、ready、members | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game；Store.play、savedGame、moves | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence；Store.sync、leave、assessRooms、members | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages；公開 POST／GET messages 後同庫重啟 | US3 | 後端 |

後端用研究 §4 的 JUnit 5、Spring Boot Test、MySQL 8.4 Testcontainers 與 `mvn -f connect-four/backend/pom.xml verify`。直接 Store 驗持久化與受控操作，HTTP 驗 Bearer、傳輸、錯誤碼、收據及接線，純棋規入口只保護計算。Chromium 用 `npm --prefix connect-four/frontend run test:e2e`，保護實際畫面、跨頁更新、原頁重整與呈現。現有輸入沒有可對應到前端同步狀態的具名匯出函式，失序以公開 HTTP 回應與畫面取證。

每案使用乾淨隔離庫，重啟檢查才續用同庫。時間起點 2026-12-13T00:00:00Z，邊界依各席最後成功同步而非伺服器啟動計算。一般先手固定小明，先手分支另取小華。房碼與成員／棋局 ID 引用建房、入房及開局回應。雙頁使用獨立瀏覽器情境，房外小美使用第三獨立憑證。規劃中的接線、測試命令與依賴需待實作才可執行。

| Fixture | 公開建立方式 | 最早可用 |
| --- | --- | --- |
| 小明的等候房 | 小明以分頁憑證和暱稱「小明」建房 | US1 建房可讀回後 |
| 小明與小華雙席 | 小華以獨立分頁身分和暱稱「小華」用上列回傳房碼加入 | US1 合法加入驗證後 |
| 一局空盤 | 雙席透過 ready 準備，受控先手小明 | US1 唯一開局驗證後 |
| 一手待續局 | 空盤由小明在欄 1 確認首手 | US1 合法行棋驗證後 |
| 分開的在線時間 | 以一手棋局為起點，在相應時點分別用原憑證同步，再停止其他會更新時間的請求 | US2 同步時鐘與成員讀回驗證後 |
| 同房兩則訊息 | 小明先發「你好」，小華再發「輪到你了」 | US3 合法發訊與唯讀順序驗證後 |

## 期限情境的邊界選擇與限制

- 期限裁定需在目標操作回應前保存，包括拒絕。OpenAPI 總則與 playMove、syncRoom、leaveRoom、sendMessage 共同界定結果，FR-010 要求同步才可認定玩家返回。候選依角色、原輪次、兩席各自時點及效果決定，不以某一角色的成功代替另一角色。
- **落子 C41～C44、C50、C51、C56、C58、C62。** HTTP 與 Service.play 保留授權及整合，Store.play 有同房、憑證雜湊、局、手數、欄及時間，可規劃為同一交易的隔離入口。OnlineRoom.play／evaluate 不具完整資格、收據與提交，finish 可直接指定結果。Store.sync、assessRooms 或前景輪詢可另完成裁定。第一個讀取用 members 與 savedGame／moves，沒有先同步。
- **離房 C38～C40、C52、C53、C57、C59。** Store.leave 可保留原操作者資格、退席及唯一裁定。OnlineRoom.resign 無法覆蓋期限、席位與持久化。HTTP／Service.leave 保留原入口；同步和定時評估可先寫入裁定。先觀測 savedGame 和 members，之後才用對手同步驗畫面。
- **同步 C45、C49、C54、C55、C61、C84。** Store.sync 接受原身分及 Clock，可安排跨門檻後的首筆同步、續期與提交。OnlineRoom.checkIn 只涵蓋領域變化。Store.assessRooms 與 OnlineRoom.evaluate 不代玩家返回，assessRooms 卻可能先裁定。原 HTTP 仍驗回應、原憑證及重啟；隔離分支不啟動前景輪詢或排程。
- **定時評估 C60、C85。** 用獨立 Store.assessRooms 作為目標，OnlineRoom.evaluate 只計算，玩家同步和其他逾期操作可以另行寫結果。用 Clock 安排先等待後到期，逐次讀取 savedGame／members。參考排程器宣告每秒觸發，但研究未實測啟用狀態及時鐘注入的完整接線。
- **發訊 C74～C79。** 合約的 POST messages 是已知能執行發訊與其期限效果的公開入口，GET messages 只讀訊息，members／savedGame 只讀業務資料。sync、assessRooms、排程及同房其他玩家可能代為完成期限裁定；GET 及領域方法不具發訊交易與授權，參考宣告也沒有較小的聊天命令。保留 HTTP 的拒絕／接受、訊息是否提交、在線時間及首次唯讀所見結果。缺少 HTTP 排程隔離或可獨立證明寫入者的證據，不能由已保存裁定歸因於該次發訊。
- 隔離 Store 分支依研究 §3 的公開建構及環境連線。若需 HTTP 初始化資料庫，須在時間前進及目標操作前關閉服務，維持同一測試庫，目標後才作唯讀查詢。研究只有宣告與讀取摘錄，仍須在實作後核對各 Store 命令是否保留預期的資格與交易；HTTP 的 Clock 固定本身不代表排程已隔離。完整交易回滾另見 C63、C64。

## 需求對應

- FR-001～FR-003、FR-007、FR-017、FR-018 見 US1 的房、席、準備、離房、模式與樣式。FR-004～FR-006、SC-001、SC-003 見棋步與裁定、拒絕落子、重送及雙頁旅程。NFR-001、SC-002 由雙頁旅程觀測對頁的落子及新回合；API 單獨無法量到呈現時點。
- FR-008～FR-011、SC-004 見 US2 的認輸、暫離、原位恢復及期限裁定，SC-004 的訊息由 US3 同庫重啟補齊。FR-012～FR-014、SC-005 見 US3 的聊天順序、准入、格式、純文字及雙頁旅程。
- FR-015、FR-016 橫跨三故事，由保存棋步、終局、原席、訊息、操作收據與競合路徑保護。真庫交易、收據鍵競爭、期限讀寫及第一手保存狀態由後端檢查，因瀏覽器畫面無法獨立證明交易提交與寫入來源。三個 Independent Test 各保留一條旅程。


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
