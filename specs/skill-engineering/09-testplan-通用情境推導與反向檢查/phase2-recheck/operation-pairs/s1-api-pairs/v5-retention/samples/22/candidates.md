# 四子棋線上雙人對戰：合併前情境候選

依 [testplan SOP Phase 2 步驟 5](project/.agents/skills/testplan/SKILL.md) 及 [Rule 3、5、6](project/.agents/skills/testplan/rules/測試計劃-格式規範.md) 記錄原始候選。以下為依文件推導的預期，實際應用接線與執行效果尚未驗證。

## 依據與共用前提

- S＝[spec.md](project/specs/001-connect-four-online/spec.md)，P＝[plan.md](project/specs/001-connect-four-online/plan.md)，C＝[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)，D＝[資料規劃](project/specs/001-connect-four-online/data/data-model.dbml)，U＝[UI 規劃](project/specs/001-connect-four-online/ui/plan.md)。
- R＝[技術研究](project/specs/001-connect-four-online/research.md)，T＝[技術堆疊](project/specs/001-connect-four-online/techstack.md)。公開能力來源為 [Service](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java.txt)、[Store](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)、[Domain](project/reference/connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java.txt)、[排程](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)、[隔離環境](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java)。
- 小明、小華各持可用的獨立座位憑證與分頁。小美為另一個有效憑證的訪客，無目標房會籍，除非情境指定加入。房、席位、棋局與房碼引用建立或入房回應。命令提及新操作時使用新 UUID，重送則重用原憑證、UUID、路徑與內容。除明示競合外，每個情境從獨立資料起點執行。
- 棋局用雙方入房並準備建立。落子依回應指定先手、棋局 ID、下一手及欄。以欄從左起 1～7、列從底起 1～6 表示落點。需固定先手時使用研究所列可控抽籤；受現有參考環境支援情形見邊界表。
- 計時情境以 `2026-12-13T00:00:00Z` 為 0 秒。兩席的最後確認時間由各自在指定時間成功同步建立。門檻測點使用 4.999999、5、5.000001 秒及 29.999999、30、30.000001 秒；D3 儲存精度為微秒。

## 候選公開邊界

以下縮寫供各候選逐一引用。HTTP 路徑中的 `R` 為 `/api/online/rooms/{roomId}`。HTTP 與畫面為 C、U 所規劃的整合入口。

| 邊界 | 操作、取證或干擾能力 |
| --- | --- |
| F1、F2、F3、F4 | 模式選單、房間表單、棋盤、離開／續局、聊天；驗使用者可見狀態和操作接線。前景自動同步可能先評估期限、裁定或續期。 |
| HC、HJ、HR | B1 `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST R/ready`；使用原憑證建立、加入、準備並回收據。 |
| HP、HS、HL | B2 `POST R/moves`、B3 `POST R/sync`、`POST R/leave`；HS 可評估及寫入期限或裁定，故已有保存結果由唯讀邊界先取證。 |
| HM、HG | B4 `POST R/messages`、`GET R/messages`；HG 是有會籍限制的讀取，依 C 不更新在線時間或棋局；它能取證訊息，無法取證棋局或在線時間。 |
| SC、SJ、SR、SP、SS、SL | Service `create`、`join`、`ready`、`play`、`sync`、`leave`；均有 `authorization` 參數，實際接線、授權檢查及提交未驗。未見完整獨立建構子；未見發送或讀取聊天方法宣告。 |
| DC、DJ、DR、DP、DS、DL | Store `registerRoom`、`joinRoom`、`ready`、`play`、`sync`、`leave`；公開方法接受座位 tokenHash。命令依宣告另有 operationId、requestHash。接同一 MySQL 作交易候選，HTTP 認證、轉碼或 C 的錯誤格式需另外觀測。各命令的交易與裁定效果仍須驗證。 |
| DV、DM、DG | Store `members(roomId)` 讀有效座位、ready、lastSeenAt；`moves(gameId)` 讀有序手數與欄；`savedGame(roomId)` 讀棋局、棋步、已保存結果與勝方。參考實作皆用 SELECT。DG 以交易包裝讀取；讀不到房間 status，故單靠 DG 無法區分已保存 paused 與仍為 playing 的未終局棋局；DV 提供有效席位時間，無法取證已釋出的歷史席位。 |
| DA | Store `assessRooms(Clock)` 是直接觸發定時業務效果的候選。參考排程每次執行後延遲 1000 ms，呼叫 `rooms.assessRooms()`。後者的公開宣告和排程開關均未提供。DA 可獨立裁定但沒有該請求的操作者、授權、收據或操作效果，可掩蓋 HP、HS、HL、HM 漏裁定的錯誤。 |
| DW | Store `createRoom`、`addMember`、`createGame`、`addMove` 可寫相應資料，能當底層建置或約束檢查候選。宣告未顯示這四個方法能完成准入、同一操作收據、輪次、期限或完整命令的全部效果。 |
| G | Domain `play`、`evaluate`、`checkIn`、`away`、`expired`、`resign`、`finish`、`snapshot`；分別可驗行棋、時間判斷、返回與裁定的領域效果或記憶體快照。無 MySQL 保存、HTTP 授權或操作收據。`finish` 直接指定結果，僅能作終局狀態候選，無法證明哪個事件應裁定。 |
| E | 隔離環境建構時啟 MySQL 8.4，`connect()` 可供 Store 建構子使用。以同一容器停啟 HTTP 並保留時間與資料。可前推註冊的時鐘，參考首手來源回傳 0。只啟容器而不啟 HTTP context 可避開這份 Spring 排程；遷移、直接命令等價性、各元件時鐘注入及 HTTP 排程控制未經執行驗證。已啟 HTTP 時，單憑凍結或前推時鐘無法排除排程，來源也未證實可控制請求的鎖取得順序。 |

## 房間、開局與棋局

| 候選 | 依據 | 前提 | 操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- | --- |
| R01 建房 | FR-001、015、016、US1-1；C create、D1、U O1 | 小明新分頁 | 暱稱小明建房 | 201；新房碼、一有效席、原身分可讀回該房；回應無憑證 | F1、HC、SC、DC、DV；DW 可檢查底層建房 |
| R02 加入空席 | FR-001、002、US1-1；C join、D1 | 小明房僅一席 | 小華用該碼加入 | 201；兩人同房，座位不同，暱稱分別正確 | F1、HJ、SJ、DJ、DV；DW 可檢查席位約束 |
| R03 滿房 | FR-002、US1-2；C join、U §4 | 雙席仍在等候 | 小美用房碼加入 | 409 `ROOM_FULL`；原兩席不變；顯示「房間已滿」 | F1、HJ、SJ、DJ、DV |
| R04 找不到房碼 | FR-002、US1-2；C join、U §4 | 獨立環境無該碼 | 小美用語法有效但未發配的碼加入 | 404 `ROOM_NOT_FOUND`；畫面提示房碼無效 | F1、HJ、SJ、DJ |
| R05 關閉的舊碼 | FR-002、007、US1-7；C join/leave、D1 | 小明為等候房最後一席 | 小明離開後小美用原碼加入 | 舊碼無法入房，回 `ROOM_NOT_FOUND`；有效席位歸零 | F1、HL、SL、DL、HJ、SJ、DJ、DV |
| R06 開始後補入 | FR-002、011、016；C join、D1 | 對局已終局且有玩家離開，表面有空位 | 小美用原碼加入 | 409 `ROOM_UNAVAILABLE`；不接管原席、不建第二局 | HJ、SJ、DJ、DV、DG |
| R07 同憑證新加入請求 | FR-002、016；C join、D1 | 小明已在單席等候房且尚有空位 | 小明沿用憑證、新 UUID 加入同房 | 409 `ALREADY_JOINED`；一席不變 | HJ、SJ、DJ、DV |
| R08 同搶末席 | FR-002、016、US1-2；C join、D1 | 一席空著；小華、小美各持有效獨立憑證 | 同時提交不同加入操作；另分別保留小華先和小美先的順序 | 恰一個 201；另一個 `ROOM_FULL`；共兩個有效席 | HJ、SJ、DJ、DV；DW 只觀察底層唯一性 |
| R09 第一人準備 | FR-003、US1-3；C ready、D2 | 等候房有雙席且均未準備 | 只由小明準備 | 小明 ready，另一席未 ready；無 game | F1、HR、SR、DR、DV、DG |
| R10 一席準備 | FR-003、US1-3；C ready | 等候房只一席 | 小明準備 | 未開局，等待另一席準備 | F1、HR、SR、DR、DG |
| R11 第二人準備 | FR-003、US1-3；C ready、D2 | 雙席且小明已準備 | 小華準備；另取可控來源選小明、選小華的資料點 | 只得到一個共用棋局，42 格空、手數 0，兩頁同一先手與下一手 1 | F1/F2、HR、SR、DR、DG、HS；E 的摘錄僅固定來源回 0 |
| R12 準備競合 | FR-003、016；C ready、D2 | 雙席均未準備 | 雙方各自的準備重疊提交 | 雙席 ready、同一棋局；兩席的操作各只生效一次 | HR、SR、DR、DV、DG |
| R13 新 UUID 再準備 | FR-003、016；C ready、D2 | 已開局並下一手 | 原席以新 UUID 再準備 | 原棋局、先手與棋步保留；無第二個棋局 | HR、SR、DR、DG |
| R14 等候房離開與補位 | FR-007、US1-7；C leave、D1 | 雙席等候，小明 ready，小華未 ready | 小華離開，小美補入；另測已準備者離開 | 先釋出正確座位，剩席未 ready；新人可入，未因原準備開局 | F1/F3、HL、SL、DL、DV、HJ、SJ、DJ、DG；先讀 DV 再補位 |
| R15 準備先於離開 | FR-003、007、008、016；C ready/leave、D1–2 | 雙席等候，小明已 ready | 小華準備，確認開局後小明離開；另在競合時辨認同一相對順序 | 原棋局為認輸終局，小華獲勝，棋盤鎖定 | HR、HL、SR、SL、DR、DL、DG、F3 |
| R16 離開先於準備 | FR-003、007、016；C ready/leave、D1–2 | 同 R15 | 小明先離開，再由尚在席的小華準備；另在競合時辨認同一相對順序 | 剩一席，小華可等待另一席，未開局 | HL、HR、SL、SR、DL、DR、DV、DG、F1 |
| R17 輸入界線 | FR-001、002；C CreateRoom/JoinRoom、U §5 | 合法分頁憑證；測 nickname 或 code 時其餘欄位合法 | 暱稱用 0、1、99、100、101 字及兩個空格；建房和加入分開。房碼用 0、1、31、32、33 字格式值；有無房間另驗 | 合法長度通過格式檢查，空白暱稱畫面提示「請輸入暱稱」；房碼長度合法仍須查房；越界不得准入 | F1、HC/HJ、SC/SJ；DW 只觀察欄位約束 |
| R18 無憑證與房外權限 | FR-011、016；C 全域、D1 | 無憑證或無效憑證；另由持有效獨立憑證的小美只有房碼 | 前者各送合法格式的建房、加入、準備、落子、同步、離開、訊息讀寫；後者送有目標房的受保護操作 | 前者 401 `UNAUTHORIZED`；後者 `ROOM_FORBIDDEN`，無可讀房間或操作效果，不能接管 | HC/HJ/HR/HP/HS/HL/HM/HG；SC/SJ/SR/SP/SS/SL；DR/DP/DS/DL、DV/DG 取證 |
| G01 雙頁七手 | FR-001、003、004、006、SC-001、US1 Independent Test；U §3–4、C | 兩獨立分頁、首手依開局回應 | 建房、入房、雙準備，交替下 `1,2,1,2,1,2,1` | 兩頁從同房同一空盤到相同七手棋盤；先手直連四、兩頁同勝方、不能再下 | F1/F2、HC/HJ/HR/HP/HS；SP/DP/G 可驗行棋；DG 可驗保存 |
| G02 重力與輪替 | FR-004、005、US1-4；C moves/Move | 空盤，兩席在線 | 先手欄 1、後手欄 1 | 棋分別落欄 1 列 1、列 2；每次一手，下一人對應；僅当前席可落子 | F2、HP、SP、DP、G、DM、DG |
| G03 欄位邊界 | FR-005、US1-5；C PlayMove、U §5 | 獨立空盤、正確棋局和輪次 | 當前玩家分別下欄 0、1、7、8 | 0、8 被拒且盤面、手數、結果維持；1、7 各落入底列 | F2、HP、SP、DP、G、DM、DG |
| G04 已滿欄 | FR-005、US1-5；C moves、U §5 | 欄 3 交替已有 6 顆，尚未終局 | 當前玩家下第 7 手到欄 3 | `COLUMN_FULL`；沒有第 7 手、結果不變 | F2、HP、SP、DP、G、DM、DG |
| G05 錯玩家 | FR-004、005、US1-5；C moves、U §5 | 兩席在線、盤面可下 | 非當前席用正確棋局、手數、欄 1 | `WRONG_TURN`；棋步、輪次與結果原值 | F2、HP、SP、DP、G、DG |
| G06 錯手數 | FR-005、US1-5；C moves | 合法兩手後，輪到首手席 | 該席分別送第 1 手及第 4 手，正確棋局與合法欄 | `STALE_TURN`；棋步與結果原值 | HP、SP、DP、G、DM、DG |
| G07 錯棋局 | FR-005、016；C moves | 同時有另一房的合法棋局 ID | 當前席把另一房 gameId 送至本房，手數及欄均有效 | `STALE_TURN`；兩房棋步與結果維持 | HP、SP、DP、DM、DG |
| G08 未開局落子 | FR-003、005；C moves/GameSnapshot | 已入等候房，雙方未準備 | 原席用合法格式 UUID、手數 1、欄 1 落子 | 拒絕未開局落子；無棋步、無遊戲可保存 | HP、SP、DP、DG |
| G09 已終局落子 | FR-005、006、016、US1-5；C moves | 在線、合法連四終局 | 原席以新 UUID、原棋局和合法欄送新落子 | `GAME_FINISHED`；盤面、手數、結果與勝方維持 | F2、HP、SP、DP、G、DM/DG |
| G10 唯一同手，不同操作 | FR-005、016、SC-003；C moves、D2 | 正確當前席、正確棋局與手數 | 同時用不同 UUID 在欄 1 和欄 2 下同一手；另測兩種提交順序 | 一筆棋步、一手、只換手一次；其餘落子無效果 | HP、SP、DP、DM/DG；DW 可驗同一棋局手數唯一 |
| G11 橫連四 | FR-006、US1-6；C moves | 空盤 | `1,1,2,2,3,3,4` | 第 7 手首手席於底列橫勝；雙頁終局、同勝方 | HP、SP、DP、G、DG、F2/HS |
| G12 直連四 | FR-006、US1-6；C moves | 空盤 | `1,2,1,2,1,2,1` | 第 7 手首手席欄 1 直勝，棋局終止且保存勝方 | HP、SP、DP、G、DG、F2/HS |
| G13 斜升連四 | FR-006、US1-6；C moves | 空盤 | `1,2,2,3,4,3,3,4,5,4,4` | 第 11 手首手席以底部 `(1,1)` 至 `(4,4)` 連四，先前未終局 | HP、SP、DP、G、DG、F2/HS |
| G14 斜降連四 | FR-006、US1-6；C moves | 空盤 | `7,6,6,5,4,5,5,4,3,4,4` | 第 11 手首手席以 `(4,4)` 至 `(7,1)` 連四，先前未終局 | HP、SP、DP、G、DG、F2/HS |
| G15 滿盤和局 | FR-006、US1-6；C moves | 空盤 | 依序下 `7,7,4,5,6,6,1,5,2,3,4,2,2,2,6,6,7,3,7,4,4,3,7,7,1,6,2,4,3,3,6,2,4,5,5,1,3,1,1,1,5,5` | 無連四；第 42 手 `draw`、勝方空、兩頁鎖盤 | HP、SP、DP、G、DG、F2/HS |
| G16 最後一格連四 | FR-006、US1-6；C moves | 空盤 | 依序下 `6,7,1,4,5,3,3,4,1,4,4,6,4,4,1,5,3,3,2,3,3,5,6,2,2,2,7,7,7,7,2,1,6,5,1,2,1,7,5,5,6,6` | 前 41 手未終局；第 42 手後手席連四勝，滿盤但結果為 `connect_four` | HP、SP、DP、G、DG、F2/HS |
| G17 較舊盤晚到 | FR-004、US1-4；C revision、U §5 | 同房兩份已確認狀態，新 snapshot 有下一手 | 先交付較高 revision 再交付較低者；分別取晚到的同步和命令快照 | 棋盤、已確認手數、當前席與可操作欄均保留新狀態 | F2、HS/HP、前端狀態邊界待建；R 未提供匯出函式 |
| G18 他房快照晚到 | FR-004、016；U §3.4、C revision | 回到選單後以同頁進另一房，前房回應仍在途 | 先顯示目前房間，再交付前房回應 | 顯示與可操作欄仍屬目前房；不可用 revision 跨房覆蓋 | F1/F2、HC/HJ/HS；前端狀態邊界待建 |
| G19 等候確認 | FR-004、016；U §4 | 當前席正落子，回應仍在途 | 按欄 1，延後確認 | 「確認落子中…」，盤面保留，欄停用；成功確認後才顯示棋與新回合 | F2、HP/HS |
| G20 同步時限 | NFR-001、SC-002、US1-4；P F2/B3、R §2/4 | 本機雙獨立前景頁在線，無注入延遲 | 先手合法下一手，以落子確認成功為起點，對手顯示該手與新回合為終點 | 經過時間 ≤ 2 秒，對手看見同一手且可下新回合 | F2、HP/HS、E；前端孤立狀態無法量到整合延遲 |
| G21 同機模式 | FR-017、US1-8；U O5/§4 | 模式選單 | 點「同機雙人」，兩席依序下欄 1、2 | 本機盤顯示兩手，紅黃依原規則輪替、可回選單 | F1/F2；R §1 僅有既有模式規格摘要 |
| G22 人機模式 | FR-017、US1-8；U O5/§4 | 模式選單 | 點「人機對戰」，玩家下欄 1 | 有人與電腦席、電腦行棋時停輸入、合法回手後輪玩家 | F1/F2；R §1 未提供 AI 詳細規則 |
| G23 線上桌遊呈現 | FR-018、US1-8；U §2 | 開線上房及已開局棋盤 | 觀察等候區、棋盤、雙方棋與聚焦欄 | 深藍背景 `#0B1630`，紅黃 `#F76472`、`#FFD15C`，系統 sans-serif 字體；欄可聚焦且棋色有文字名稱 | F1/F2 |

## 離開、暫停與返回

除明示其他時點外，時間情境都保留已有的一手，並使各入口的原憑證、棋局、玩家輪次、輸入與操作 UUID 適格。比較截止時間前後時保持相同操作及角色。對每一個可能裁定的操作，第一次有效保存觀測候選是操作回應後立即 DG、DM、DV，然後才讓其他人同步。判斷等待狀態可用該次有快照的回應；未查得公開唯讀房況入口。

| 候選 | 依據 | 前提 | 操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- | --- |
| T01 對局中認輸 | FR-008、US2-1；C leave、D2、U O3 | 兩席在線、已下一手 | A 於畫面確認「離開將判為認輸」或直接用原憑證離開 | 原盤鎖定，B 勝、結果 `resignation`，A 席釋出 | F3、HL/SL/DL、G.resign、DG/DV/DM；HS 後驗對手畫面 |
| T02 暫停時有效席位認輸 | FR-008、009、010；C leave、D2 | 兩席仍未過期，至少一席離線；分別由在線席及離線但有效席發起 | 當事人原憑證離開 | 均為對手勝的 `resignation`，釋出發起席；仍離線的一方離開也不構成返回 | HL/SL/DL、F3、G.resign/evaluate、DG/DV/DM；HS、DA 可能先寫入 |
| T03 已裁定後離開 | FR-008、010、016；C leave、D2 | 連四或逾時終局，操作席仍具資格 | 該席以新 UUID 離開，另重送原操作 | 可離開，原勝方與結果保持，原離開重送回原收據且無快照 | F3、HL/SL/DL、DG/DV；G.finish/snapshot 僅領域狀態 |
| T04 暫離門檻前 | FR-009、US2-2；C sync、D3 | A 為當前席，B 從 0 秒未同步，A 持續在線 | 在 4.999999 秒由 A 同步及合法落子，兩動作分次重置 | 對手仍在線，合法落子可進盤；同步由 A 續期，不更新 B | F2/F3、HS/SS/DS、HP/SP/DP、G.away/evaluate、DV/DM/DG |
| T05 恰好 5 秒暫停 | FR-009、US2-2；C sync/moves、D3 | A 當前且在線，B 從 0 秒未同步 | 5 秒 A 同步或由定時評估後，A 以合法輸入落子 | B `away`、`paused`、提示「等待重連」；落子 `GAME_PAUSED`，盤面、步數與 B 在線時間維持 | F3、HS/SS/DS、DA、HP/SP/DP、G.evaluate/away/checkIn、DV/DM/DG |
| T06 5 秒後仍暫停 | FR-009、US2-2；C sync/moves、D3 | 同 T05，無 B 返回 | 5.000001 秒評估或同步，再由在線的正確席落子 | 仍暫停、拒絕落子、棋步不變 | F3、HS/SS/DS、DA、HP/SP/DP、G.evaluate/away、DV/DM/DG |
| T07 一方期限內返回 | FR-009～011、US2-3、SC-004；C sync、D3 | A 從 0 秒離線，B 保持在線，已暫停；原頁有原憑證 | A 於 29.999999 秒使用原憑證同步 | 原座位、棋盤、下一手維持，恢復 `playing`；只更新 A 的在線時間 | F3、HS/SS/DS、G.checkIn/evaluate、DV/DM/DG；DA 只能評估 |
| T08 兩方仍可返回，先一人 | FR-009、010；C sync、D3 | 最近 A、B 均已暫離，但兩人均未滿 30 秒 | A 先同步；首個回應及在線資料在 B 同步前讀取 | A 上線並續期，B 仍 away，棋局仍 paused | F3、HS/SS/DS、G.checkIn/evaluate、DV/DG；另一分頁 HS 能恢復 |
| T09 兩方仍可返回，再一人 | FR-009、010；C sync、D3 | T08 後，A 仍在線；B 期限未到 | B 同步 | B 原席上線、盤面及回合原值，恢復 playing | F3、HS/SS/DS、G.checkIn/evaluate、DV/DM/DG |
| T10 期限內重整原頁 | FR-010、011、015、SC-004、US2-3；C sync、U §3.4 | 原頁已下一手並有聊天，對手在線，重整距最後確認未滿 30 秒 | 重整原頁，以原憑證首次同步 | 恢復原房、座位、盤面、回合與訊息順序 | F3/F4、HS/SS/DS、HG、DV/DM/DG |
| T11 期限內重啟服務 | FR-010、011、015、SC-004、US2-3；C sync、R §3–4 | 一手已確認，兩席有聊天且知道自己憑證，同一 MySQL | 停 HTTP，時間仍在期限內再啟 HTTP，由原頁同步 | 同房同席、已確認棋步和回合、原訊息及順序；停啟本身未延長期限 | E、F3/F4、HS/SS/DS、HG、DV/DM/DG；重啟後排程亦可評估 |
| T12 重啟跨越期限 | FR-010、011、015；C sync、R §3–4 | 停 HTTP 前兩席同秒最後確認，已下一手 | 同庫重啟時兩席均達 30 秒；原分頁同步 | 棋局作廢，棋步不變，原在線時間未續期，期限未被重啟重設 | E、F3、HS/SS/DS、DA、DV/DM/DG、G.evaluate；保存來源可能是重啟後排程 |
| T13 原碼無法恢復 | FR-011、013、016、US2-3；C join/sync、U §5 | A 暫離，原席仍綁 A | 無原憑證的小美持房碼嘗試加入及同步 | 不能變成 A、取回該局或收到房內資料 | F1/F3、HJ/HS、SJ/SS、DJ/DS、DV、HG |
| T14 過期返回不可改判 | FR-010、016、US2-4；C sync、D3 | 已保存 timeout 或 void | 原過期席在 30.000001 秒或更晚同步，另重複同步 | 可見已有裁定，`canAct=false`；無續期、勝方與棋步保持 | F3、HS/SS/DS、G.checkIn/evaluate、DV/DG；DA 亦須保持 |
| T15 過期一席，對手返回 | FR-010、US2-4；C sync、D3 | A 最後 0 秒，B 最後 10 秒，30 秒時已確認等待 | B 於 39.999999 秒以原身分同步 | B 取得 timeout 勝；A 時間維持，局面停在原盤；不經可落子的中間結果 | F3、HS/SS/DS、G.checkIn/evaluate、DV/DG；DA 只可按當時已在線狀態評估 |
| T16 過期一席，對手也到期 | FR-010、US2-4；C sync、D3 | 同 T15，但 B 從未返回 | 到 40 秒由排程評估；另由 B 正好 40 秒首次同步 | 皆到期，`void`、無勝方、盤面維持，B 無續期 | DA、HS/SS/DS、F3、G.evaluate/checkIn、DG/DV |
| T17 排程先處理暫離 | FR-009、010；P B3、R §3、D3 | 至少一席達 5 秒且未到 30 秒，無頁面同步 | 目標房接受定時評估 | 必要的暫離狀態生效，兩席時間與棋步維持 | DA、G.evaluate、DV/DM/DG；HS/F3 可見 paused 但也能寫 |
| T18 排程先處理單方逾期 | FR-010、016；P B3、R §3、D3 | A 到期，B 在線，沒有前景同步或命令 | 執行定時評估，首次從 DG 讀 | 已提交 timeout、B 勝；盤面、手數、兩席在線時間維持 | DA、G.evaluate、DG/DM/DV；HS/F3 晚於首次保存觀測 |
| T19 排程處理仍可返回的對手 | FR-010；P B3、R §3、D3 | A 到期，B 暫離且未到期 | 定時評估 | 等待 B，無已保存勝方或作廢；B 時間不延長 | DA、G.evaluate、DG/DV；HS 可見 paused 但可能改寫 |
| T20 排程先處理雙到期 | FR-010、016；P B3、R §3、D3 | 兩席皆到期，無其他請求 | 執行定時評估 | 已保存 void、無勝方，期限與棋步維持 | DA、G.evaluate、DG/DV/DM |
| T21 定時處理失敗後重評 | FR-010、015、016；P B3、D3 | A 到期、B 在線；業務交易遇可辨識資料存取失敗 | 執行評估，先唯讀，再移除故障，以當時狀態再評估或同步 | 失敗房交易回滾，沒有部分裁定或時間偏移；再評依原在線時間完成所需唯一終局 | DA、DG/DV/DM、E；連線介面存在，特定交易中斷點及故障控制仍待證 |
| T22 正常勝手先於到期 | FR-006、010、016；C moves/sync、D2–3 | A 可下第七手致勝，B 尚在線；下一個時段可到期 | A 確認第七手後，推進時間再同步或評估 | 七手、`connect_four`、A 勝保持；新的時間事件不可覆蓋終局 | HP/SP/DP、DA、HS/SS/DS、G.play/evaluate、DG/DM |
| T23 同步先於玩家操作 | FR-009、010、016；C moves/sync/leave/messages、D3 | 一席暫離未到期；若測落子，發起席為當前席 | 分別驗成功返回確認後操作，以及先操作、後由原席同步 | 先返回可恢復相應操作；先落子於暫停時拒絕，先離開／發送均不構成返回，後續同步按當時已保存狀態處理 | HS/SS/DS、HP/SP/DP、HL/SL/DL、HM、DA、G、DG/DV/DM、HG |

## 30 秒門檻與請求處理候選

S FR-010、FR-016 及 C 全域期限段落規定：期限在 30 秒生效，落子、同步、離開及發訊息均須在回應前完成當時應有的裁定，即使命令遭拒。落子拒絕不增棋步，期限裁定可以改變結果。P B3 提供定時評估的獨立寫入來源，D2–3 定義結果與截止基準。以下各列各自從同一基準重建，禁止以前一列的同步或裁定當作前提。

- A 最後確認為 0 秒，目標請求發出前仍未有 30 秒裁定，已確認一手。執行時間以操作判定時鐘為準。操作為落子時，發起者是該局下一手，請求帶該局 ID、第 2 手、合法欄 3 和新 UUID。離開用新 UUID；發訊用新 UUID 與「到期前後」；同步用原分頁憑證。
- 30 秒的四種前提分別為「B 在線」（B 最後 26 秒）、「B 暫離」（B 最後 10 秒）、「雙到期」（B 最後 0 秒），以及 40 秒「B 後到期」（B 最後 10 秒、此前等待且未返回）。A、B 使用各自原憑證，A 與 B 發起的列分開列出。4 秒內的 B 在門檻前後仍在線。
- 所有拒絕落子與逾時裁定保留已確認的棋步及手數。除未逾期同步可更新自己的在線時間，命令本身不得續期。終局用 DG 查提交的結果和勝方，DV 查尚有效席位的時間，DM 查盤。HM 用有權原席的 HG 查首讀訊息副作用，也用 DG/DV 另查裁定和在線時間。成功離開後用 DV 查有效席位。DA、其他玩家同步、其他受期限約束操作、瀏覽器輪詢與重啟排程均可能先裁定；HS 讀快照時自身也可能裁定或改變在線時間。
- 邊界表的 SP/DP、SS/DS、SL/DL 為保留原操作的公開候選，按實際授權、規則及提交能力查證。任一列改從 G 驗時間邏輯時，只能取領域結果。B4 未有相應已宣告 Java 公開命令。HM 的畫面候選限 UI 允許發出的操作，已到期座位應被限制，故到期憑證的 API 分支須直接送 HTTP 檢查。

| 候選 | 依據 | 前提 | 目標操作 | 可觀察結果與首次取證 | 候選公開邊界 |
| --- | --- | --- | --- | --- | --- |
| X01 | FR-010、016、US2-4；C 全域、C moves、D2–3 | 29.999999 秒，B 在線 | A 落子 | 暫停，拒絕落子；DG 仍進行中，DV 的 A 不續期 | HP/SP/DP、F2、G.play/evaluate、DM/DG/DV；DA 或其他 HS 可搶先裁定 |
| X02 | FR-010、016、US2-4；C 全域、C sync、D3 | 29.999999 秒，B 在線 | A 同步 | A 未逾期，回到原席並恢復 playing；DV 只見 A 續期 | HS/SS/DS、F3、G.checkIn/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X03 | FR-010、016、US2-4；C 全域、C leave、D1–3 | 29.999999 秒，B 在線 | A 離開 | A 可離開；DG 為 resignation、B 勝，DV 中 A 席已釋出 | HL/SL/DL、F3、G.resign/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X04 | FR-010、016、US2-4；C 全域、C messages、D3–4 | 29.999999 秒，B 在線 | A 發訊 | 仍有資格的 A 可傳，HG 有一個新序號；DG 仍未裁定，DV 的 A 不續期 | HM、F4、HG、DG/DV；G.evaluate 僅裁定；DA 或其他 HS 可搶先裁定 |
| X05 | FR-010、016、US2-4；C 全域、C moves、D2–3 | 29.999999 秒，B 在線 | B 落子 | A 仍在期限內但離線，拒絕落子，DG 無終局，DV 的 A、B 不續期 | HP/SP/DP、F2、G.play/evaluate、DM/DG/DV；DA 或其他 HS 可搶先裁定 |
| X06 | FR-010、016、US2-4；C 全域、C sync、D3 | 29.999999 秒，B 在線 | B 同步 | B 同步後仍等待 A，DV 只見 B 續期 | HS/SS/DS、F3、G.checkIn/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X07 | FR-010、016、US2-4；C 全域、C leave、D1–3 | 29.999999 秒，B 在線 | B 離開 | B 可離開；DG 為 resignation、A 勝，DV 中 B 席已釋出 | HL/SL/DL、F3、G.resign/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X08 | FR-010、016、US2-4；C 全域、C messages、D3–4 | 29.999999 秒，B 在線 | B 發訊 | B 可傳，HG 有一個新序號；DG 無終局，DV 的 A、B 不續期 | HM、F4、HG、DG/DV；G.evaluate 僅裁定；DA 或其他 HS 可搶先裁定 |
| X09 | FR-010、016、US2-4；C 全域、C moves、D2–3 | 恰好 30 秒，B 在線 | A 落子 | A 遭拒；回應後 DG 已保存 timeout、B 勝；DM 無新棋步，DV 的 A 不續期 | HP/SP/DP、F2、G.play/evaluate、DM/DG/DV；DA 或其他 HS 可搶先裁定 |
| X10 | FR-010、016、US2-4；C 全域、C sync、D3 | 恰好 30 秒，B 在線 | A 同步 | 200，finished、canAct=false、timeout、B 勝；DG 已保存同結果，DV 的 A 不續期 | HS/SS/DS、F3、G.checkIn/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X11 | FR-010、016、US2-4；C 全域、C leave、D1–3 | 恰好 30 秒，B 在線 | A 離開 | A 遭拒且未主動釋席；DG 已保存 timeout、B 勝，DV 的 A 不續期 | HL/SL/DL、F3、G.resign/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X12 | FR-010、016、US2-4；C 全域、C messages、D3–4 | 恰好 30 秒，B 在線 | A 發訊 | A 遭拒，HG 保持原列表；DG 已保存 timeout、B 勝，DV 的 A 不續期 | HM、F4、HG、DG/DV；G.evaluate 僅裁定；DA 或其他 HS 可搶先裁定 |
| X13 | FR-010、016、US2-4；C 全域、C moves、D2–3 | 恰好 30 秒，B 在線 | B 落子 | 棋局已需裁定，B 的新棋步遭拒；DG 已保存 timeout、B 勝，DV 的 B 不續期 | HP/SP/DP、F2、G.play/evaluate、DM/DG/DV；DA 或其他 HS 可搶先裁定 |
| X14 | FR-010、016、US2-4；C 全域、C sync、D3 | 恰好 30 秒，B 在線 | B 同步 | 200，finished、timeout、B 勝；DG 已保存同結果，A 不續期 | HS/SS/DS、F3、G.checkIn/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X15 | FR-010、016、US2-4；C 全域、C leave、D1–3 | 恰好 30 秒，B 在線 | B 離開 | B 可在已裁定狀態離開；DG 保存 timeout、B 勝，DV 中 B 已釋席，結果未改成認輸 | HL/SL/DL、F3、G.resign/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X16 | FR-010、016、US2-4；C 全域、C messages、D3–4 | 恰好 30 秒，B 在線 | B 發訊 | B 仍具終局聊天資格，可新增一筆；DG 已保存 timeout、B 勝，DV 的 A、B 不續期 | HM、F4、HG、DG/DV；G.evaluate 僅裁定；DA 或其他 HS 可搶先裁定 |
| X17 | FR-010、016、US2-4；C 全域、C moves、D2–3 | 恰好 30 秒，B 暫離未到期 | A 落子 | A 遭拒；應等待 B，DG 無勝方，DM 無新棋步，DV 的 A 不續期 | HP/SP/DP、F2、G.play/evaluate、DM/DG/DV；DA 或其他 HS 可搶先裁定 |
| X18 | FR-010、016、US2-4；C 全域、C sync、D3 | 恰好 30 秒，B 暫離未到期 | A 同步 | 200，paused、canAct=false；DG 無勝方，DV 的 A、B 均不續期 | HS/SS/DS、F3、G.checkIn/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X19 | FR-010、016、US2-4；C 全域、C leave、D1–3 | 恰好 30 秒，B 暫離未到期 | A 離開 | A 遭拒，未釋席且無認輸勝方；應等待 B，DV 的 A、B 均不續期 | HL/SL/DL、F3、G.resign/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X20 | FR-010、016、US2-4；C 全域、C messages、D3–4 | 恰好 30 秒，B 暫離未到期 | A 發訊 | A 遭拒，HG 原列表維持；應等待 B，DG 無勝方，A 不續期 | HM、F4、HG、DG/DV；G.evaluate 僅裁定；DA 或其他 HS 可搶先裁定 |
| X21 | FR-010、016、US2-4；C 全域、C moves、D2–3 | 恰好 30 秒，B 暫離未到期 | B 落子 | B 未同步回來，棋局仍等待且落子遭拒；DG 未裁定，DV 的 B 不續期 | HP/SP/DP、F2、G.play/evaluate、DM/DG/DV；DA 或其他 HS 可搶先裁定 |
| X22 | FR-010、016、US2-4；C 全域、C sync、D3 | 恰好 30 秒，B 暫離未到期 | B 同步 | B 在期限內以原身分返回並獲 timeout 勝；DG 已提交 B 勝，DV 的 A 時間不變 | HS/SS/DS、F3、G.checkIn/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X23 | FR-010、016、US2-4；C 全域、C leave、D1–3 | 恰好 30 秒，B 暫離未到期 | B 離開 | B 仍具資格，可在暫停時離開，DG 保存 resignation、A 勝，DV 中 B 已釋席；此操作本身未使 B 返回 | HL/SL/DL、F3、G.resign/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X24 | FR-010、016、US2-4；C 全域、C messages、D3–4 | 恰好 30 秒，B 暫離未到期 | B 發訊 | B 仍具資格，可新增一筆；DG 無勝方且仍應等待，DV 的 B 不續期 | HM、F4、HG、DG/DV；G.evaluate 僅裁定；DA 或其他 HS 可搶先裁定 |
| X25 | FR-010、016、US2-4；C 全域、C moves、D2–3 | 兩席恰好 30 秒 | A 或 B 各自重建 落子 | 發起者遭拒；DG 已保存 void、無勝方，DM 無新棋步、DV 的兩席皆無續期 | HP/SP/DP、F2、G.play/evaluate、DM/DG/DV；DA 或其他 HS 可搶先裁定 |
| X26 | FR-010、016、US2-4；C 全域、C sync、D3 | 兩席恰好 30 秒 | A 或 B 各自重建 同步 | 200、finished、canAct=false、void、無勝方；DG 已提交，DV 無續期 | HS/SS/DS、F3、G.checkIn/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X27 | FR-010、016、US2-4；C 全域、C leave、D1–3 | 兩席恰好 30 秒 | A 或 B 各自重建 離開 | 發起者遭拒且未主動釋席；DG 已保存 void，無認輸勝方，DV 無續期 | HL/SL/DL、F3、G.resign/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X28 | FR-010、016、US2-4；C 全域、C messages、D3–4 | 兩席恰好 30 秒 | A 或 B 各自重建 發訊 | 發起者遭拒；DG 已保存 void，原訊息清單保留，DV 兩席皆無續期 | HM、F4、HG、DG/DV；G.evaluate 僅裁定；無仍具資格席位可透過 HG 直接讀取原清單，未見其他公開訊息唯讀入口；DA 或其他 HS 可搶先裁定 |
| X29 | FR-010、016、US2-4；C 全域、C moves、D2–3 | 40 秒，B 正好達自己的 30 秒且 A 已過期 | B 落子 | 遭拒；DG 即時保存 void、無勝方，DV 的 B 未續期 | HP/SP/DP、F2、G.play/evaluate、DM/DG/DV；DA 或其他 HS 可搶先裁定 |
| X30 | FR-010、016、US2-4；C 全域、C sync、D3 | 40 秒，B 正好達自己的 30 秒且 A 已過期 | B 同步 | 看到已保存 void，B 過期而不可返回，DV 的 B 未續期 | HS/SS/DS、F3、G.checkIn/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X31 | FR-010、016、US2-4；C 全域、C leave、D1–3 | 40 秒，B 正好達自己的 30 秒且 A 已過期 | B 離開 | 遭拒且未主動釋席；DG 已保存 void，不可改認輸 | HL/SL/DL、F3、G.resign/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X32 | FR-010、016、US2-4；C 全域、C messages、D3–4 | 40 秒，B 正好達自己的 30 秒且 A 已過期 | B 發訊 | 遭拒且無新增；DG 已保存 void，DV 的 B 未續期 | HM、F4、HG、DG/DV；G.evaluate 僅裁定；DA 或其他 HS 可搶先裁定 |
| X33 | FR-010、016、US2-4；C 全域、C moves、D2–3 | 30.000001 秒，B 在線，尚無裁定 | A 落子 | 遭拒，DG 已保存 timeout、B 勝，A 未續期 | HP/SP/DP、F2、G.play/evaluate、DM/DG/DV；DA 或其他 HS 可搶先裁定 |
| X34 | FR-010、016、US2-4；C 全域、C sync、D3 | 30.000001 秒，B 在線，尚無裁定 | A 同步 | 可見已保存 timeout、B 勝，canAct=false，A 未續期 | HS/SS/DS、F3、G.checkIn/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X35 | FR-010、016、US2-4；C 全域、C leave、D1–3 | 30.000001 秒，B 在線，尚無裁定 | A 離開 | 遭拒，未主動釋席且 DG 已保存 timeout、B 勝 | HL/SL/DL、F3、G.resign/evaluate、DG/DV；DA 或其他 HS 可搶先裁定 |
| X36 | FR-010、016、US2-4；C 全域、C messages、D3–4 | 30.000001 秒，B 在線，尚無裁定 | A 發訊 | 遭拒、無新增訊息，DG 已保存 timeout、B 勝，A 未續期 | HM、F4、HG、DG/DV；G.evaluate 僅裁定；DA 或其他 HS 可搶先裁定 |

## 聊天與跨故事保存

| 候選 | 依據 | 前提 | 操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- | --- |
| C01 兩席收發與重整 | FR-012、015、SC-005、US3-1、US3 Independent Test；C messages、U O4、D4 | 雙方有會籍，已確認一手；小美無會籍 | 小明送「你好」，小華送「換你了」，重整小華原頁，另由小美讀寫 | 原兩頁可讀兩筆同序、原暱稱與文字，重整一致，棋步與輪替維持；小美回應無訊息 | F4、HM/HG、HS、DG/DM；未見獨立聊天 Store 或 Service 宣告 |
| C02 等候房聊天 | FR-012、015；S Assumptions、C messages、D4 | 雙席等候，尚未開局 | 兩席各送一筆並讀取 | 依序保存兩筆，兩席可讀，尚未建立遊戲 | F4、HM/HG、DG |
| C03 暫停時聊天 | FR-009、010、012；C messages/sync、D3–4 | 一方暫離但兩席均未過期；現有一手，棋局 paused | 以在線席送合法訊息；另用未到期暫離席送同類合法新請求 | 訊息能保存，棋步原值，暫離席最後確認時間原值，未用訊息恢復棋局 | F4、HM/HG、DV/DM/DG；HS、DA 可改寫存在狀態 |
| C04 終局聊天 | FR-012、015、016；S Assumptions、C messages、D4 | 已確定終局，原兩席仍具資格 | 小明送合法訊息，小華讀取 | 新訊息可讀且按序，勝方、盤面與結果維持 | F4、HM/HG、DG/DM |
| C05 同房外訪客讀 | FR-013、SC-005、US3-2；C GET messages、U §4 | 房已有一則，訪客持房碼與有效但無會籍的憑證 | 小美 GET 目標房訊息 | 403 `ROOM_FORBIDDEN`，整份回應無房內訊息 | F4、HG；HS 另驗外人無法由快照取得訊息 |
| C06 同房外訪客寫 | FR-013、SC-005、US3-2；C POST messages | 同 C05 | 小美送「你好」 | 403 `ROOM_FORBIDDEN`，有權席 HG 首讀仍只有原訊息 | F4、HM/HG |
| C07 過期席位讀寫與返回快照 | FR-010、013；C sync、messages、U §3.4、D3 | A 過期，B 在線並有先前聊天；A 仍可用原身分請求裁定 | 分別由 A 讀訊息、送合法文字及同步 | A 不能使用聊天室或以操作續期；同步只授予當前等待或裁定的可見結果；B 仍可讀原訊息 | F3/F4、HG/HM、HS/SS/DS、DV/DG |
| C08 空白訊息 | FR-013、US3-2；C SendMessage、U §5 | 有權成員且已有兩則訊息 | 送空字串、兩個空格，另送一個定位字元 | 拒絕空白或不合格式，非空純空白為 `MESSAGE_BLANK`；原順序不變，畫面保留草稿並提示 | F4、HM/HG |
| C09 碼位最小長度 | FR-013；C SendMessage | 有權席 | 送「好」 | 成功保存一碼位、原樣讀回 | F4、HM/HG |
| C10 碼位上界前 | FR-013；C SendMessage | 同 C09 | 送 99 個「好」 | 成功保存全部 99 碼位 | F4、HM/HG |
| C11 正好 100 碼位 | FR-013；S Assumptions、C SendMessage、D4 | 同 C09 | 分別送 100 個「好」及 100 個「😀」 | 均成功保存全部 100 碼位，後者能區分 Unicode 碼位與 UTF-16 單元 | F4、HM/HG |
| C12 超過 100 碼位 | FR-013、US3-2；C SendMessage、U §5 | 同 C09，原訊息已存在 | 送 101 個「好」；另送 100 個「好」加「😀」 | `MESSAGE_TOO_LONG`，原序列和內容不變；畫面「訊息最多 100 字」且草稿保留 | F4、HM/HG |
| C13 純文字顯示 | FR-014、US3-3；C messages、D4、U §5 | 雙席可聊天 | 送 `<b>將軍</b>` | B 看完整原字串，沒有粗體元素來代替文字內容，HG 也讀回原字串 | F4、HM/HG |
| C14 保留有效文字的空白 | FR-012、014；C messages、D4 | 雙席可聊天 | 送 ` 好 ` | 訊息包含兩側空格，原樣保存與讀回 | F4、HM/HG |
| C15 兩筆不同訊息競合 | FR-012、015、016；C messages、D4 | 雙席已知上一序號，兩席有權 | 兩席同時送「左」「右」；另測已確認的兩種送達順序 | 保存兩筆不同連續序號，兩頁以同一順序讀回，各自暱稱對應；棋步維持 | F4、HM/HG、DG/DM |
| C16 同文兩個新操作 | FR-012、016；C messages、D4 | 同房、同憑證 | 用不同 UUID 依序送兩次「可以」 | 兩筆同文各有獨立序號 | HM/HG |
| C17 讀取不續期 | FR-010、012；C GET messages、D3 | 已下一手，A 暫離但未逾期，仍有權讀訊息 | A 事先只讀 `GET R/messages`，先 DV 再走後續時間評估 | 能讀原列表，DG/DM 與 DV 的時間不變，到原期限照常裁定 | HG、DV/DM/DG；DA/HS 為後續裁定候選 |
| C18 保留已承諾資料 | FR-015、US 跨故事情境 1、SC-004；C sync/messages、D1–4 | 同一房有兩席、合法棋步、已確定終局和先前訊息 | 獨立來源首次讀回後，同一 MySQL 停啟 HTTP 由有權原分頁再讀 | 房碼、座位、棋局 ID、棋子位置、手數、結果與訊息順序全同 | E、F2/F3/F4、HS/SS/DS、HG、DG/DM/DV；HS 可更新在線狀態 |

## 操作收據、競合與部分失敗

本節各列依 S FR-016、C 全域收據規則及 D1；成功案例同時依各操作的規格。六個操作各自保留第一次、完全相同重送、競合和回應遺失候選。成功收據的原效果與快照分別觀察。對同一收據鍵的競合，僅同時起跑不能證明勝方取得交易的順序。

| 候選 | 依據 | 前提 | 操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- | --- |
| I01 建房／首次與順序重送 | FR-016、FR-001、015；C create；C 全域、D1 | 小明未入房 | 暱稱小明；先確認首次回應，再原樣重送 | 重送沿用原 HTTP 狀態及原收據，單一房碼和小明席位 | F1、HC/SC/DC、DV；底層 DW |
| I02 建房／重疊重送 | FR-016、FR-001、015；C create；C 全域、D1 | 小明未入房 | 暱稱小明；原請求尚在途時，以相同憑證、UUID 與內容再發一次 | 重送沿用原 HTTP 狀態及原收據，單一房碼和小明席位 | F1、HC/SC/DC、DV；底層 DW |
| I03 建房／提交後回應遺失 | FR-016、FR-001、015；C create；C 全域、D1 | 小明未入房 | 暱稱小明；首次確已提交但客戶未收到回應時原樣重送 | 重送沿用原 HTTP 狀態及原收據，單一房碼和小明席位 | F1、HC/SC/DC、DV；底層 DW |
| I04 加入／首次與順序重送 | FR-016、FR-001、002；C join；C 全域、D1 | 小明房只剩一席，小華未加入 | 小華用原房碼及暱稱小華；先確認首次回應，再原樣重送 | 重送沿用原 HTTP 狀態及原收據，小華同一原成員識別，房間只增加一席 | F1、HJ/SJ/DJ、DV |
| I05 加入／重疊重送 | FR-016、FR-001、002；C join；C 全域、D1 | 小明房只剩一席，小華未加入 | 小華用原房碼及暱稱小華；原請求尚在途時，以相同憑證、UUID 與內容再發一次 | 重送沿用原 HTTP 狀態及原收據，小華同一原成員識別，房間只增加一席 | F1、HJ/SJ/DJ、DV |
| I06 加入／提交後回應遺失 | FR-016、FR-001、002；C join；C 全域、D1 | 小明房只剩一席，小華未加入 | 小華用原房碼及暱稱小華；首次確已提交但客戶未收到回應時原樣重送 | 重送沿用原 HTTP 狀態及原收據，小華同一原成員識別，房間只增加一席 | F1、HJ/SJ/DJ、DV |
| I07 準備／首次與順序重送 | FR-016、FR-003；C ready；C 全域、D1 | 小明已準備，輪到小華準備 | 小華確認準備；先確認首次回應，再原樣重送 | 重送沿用原 HTTP 狀態及原收據，單一棋局和先手，保持原 gameId | F1、HR/SR/DR、DV/DG |
| I08 準備／重疊重送 | FR-016、FR-003；C ready；C 全域、D1 | 小明已準備，輪到小華準備 | 小華確認準備；原請求尚在途時，以相同憑證、UUID 與內容再發一次 | 重送沿用原 HTTP 狀態及原收據，單一棋局和先手，保持原 gameId | F1、HR/SR/DR、DV/DG |
| I09 準備／提交後回應遺失 | FR-016、FR-003；C ready；C 全域、D1 | 小明已準備，輪到小華準備 | 小華確認準備；首次確已提交但客戶未收到回應時原樣重送 | 重送沿用原 HTTP 狀態及原收據，單一棋局和先手，保持原 gameId | F1、HR/SR/DR、DV/DG |
| I10 落子／首次與順序重送 | FR-016、FR-005、SC-003；C moves；C 全域、D1 | 兩席在線，輪到首手席 | 當前席以原棋局下第 1 手、欄 1；先確認首次回應，再原樣重送 | 重送沿用原 HTTP 狀態及原收據，原第 1 手收據、棋盤增加一顆且只換手一次 | F2、HP/SP/DP、DM/DG、G.play 只驗領域 |
| I11 落子／重疊重送 | FR-016、FR-005、SC-003；C moves；C 全域、D1 | 兩席在線，輪到首手席 | 當前席以原棋局下第 1 手、欄 1；原請求尚在途時，以相同憑證、UUID 與內容再發一次 | 重送沿用原 HTTP 狀態及原收據，原第 1 手收據、棋盤增加一顆且只換手一次 | F2、HP/SP/DP、DM/DG、G.play 只驗領域 |
| I12 落子／提交後回應遺失 | FR-016、FR-005、SC-003；C moves；C 全域、D1 | 兩席在線，輪到首手席 | 當前席以原棋局下第 1 手、欄 1；首次確已提交但客戶未收到回應時原樣重送 | 重送沿用原 HTTP 狀態及原收據，原第 1 手收據、棋盤增加一顆且只換手一次 | F2、HP/SP/DP、DM/DG、G.play 只驗領域 |
| I13 離開／首次與順序重送 | FR-016、FR-007、008；C leave；C 全域、D1 | 已開始且在線，小明離開將判認輸 | 小明以原憑證退出；先確認首次回應，再原樣重送 | 重送沿用原 HTTP 狀態及原收據，首次離開收據、退出後快照為 null、只釋一席且小華唯一獲勝 | F3、HL/SL/DL、DG/DV |
| I14 離開／重疊重送 | FR-016、FR-007、008；C leave；C 全域、D1 | 已開始且在線，小明離開將判認輸 | 小明以原憑證退出；原請求尚在途時，以相同憑證、UUID 與內容再發一次 | 重送沿用原 HTTP 狀態及原收據，首次離開收據、退出後快照為 null、只釋一席且小華唯一獲勝 | F3、HL/SL/DL、DG/DV |
| I15 離開／提交後回應遺失 | FR-016、FR-007、008；C leave；C 全域、D1 | 已開始且在線，小明離開將判認輸 | 小明以原憑證退出；首次確已提交但客戶未收到回應時原樣重送 | 重送沿用原 HTTP 狀態及原收據，首次離開收據、退出後快照為 null、只釋一席且小華唯一獲勝 | F3、HL/SL/DL、DG/DV |
| I16 發訊／首次與順序重送 | FR-016、FR-012、015；C messages；C 全域、D1 | 小明仍具會籍，聊天室已有一筆 | 小明送「確認」；先確認首次回應，再原樣重送 | 重送沿用原 HTTP 狀態及原收據，同一原訊息序號與內容，房內只增加一筆 | F4、HM/HG、DG/DM |
| I17 發訊／重疊重送 | FR-016、FR-012、015；C messages；C 全域、D1 | 小明仍具會籍，聊天室已有一筆 | 小明送「確認」；原請求尚在途時，以相同憑證、UUID 與內容再發一次 | 重送沿用原 HTTP 狀態及原收據，同一原訊息序號與內容，房內只增加一筆 | F4、HM/HG、DG/DM |
| I18 發訊／提交後回應遺失 | FR-016、FR-012、015；C messages；C 全域、D1 | 小明仍具會籍，聊天室已有一筆 | 小明送「確認」；首次確已提交但客戶未收到回應時原樣重送 | 重送沿用原 HTTP 狀態及原收據，同一原訊息序號與內容，房內只增加一筆 | F4、HM/HG、DG/DM |
| I19 拒絕的准入重送 | FR-002、007、016；C join/leave、D1 | 小美在滿房送准入遭拒後，小華退掉等候席 | 小美先用原 UUID 重送，再用新 UUID 加入 | 原拒絕重送仍是原狀態和原因；新 UUID 可取得已釋座位 | HJ/SJ/DJ、HL/SL/DL、DV |
| I20 拒絕的落子重送 | FR-005、016；C moves、D1 | 小華非當前席，原手被拒；小明合法落子使小華成當前 | 小華重送原錯誤請求，再用新 UUID 和當前手數落子 | 原拒絕重送保持原狀態；合法新請求只增加一手 | HP/SP/DP、DG/DM |
| I21 舊成功收據配新快照 | FR-004、015、016；C 全域、U §3.4 | 先手第 1 手確認，對手第 2 手也已確認 | 先手原樣重送第 1 手 | 收據仍是第 1 手；若仍在房，room 顯示第 2 手後的狀態，兩頁不回退 | HP/SP/DP、F2、DM/DG；HS 後查最新狀態 |
| I22 離開後舊成功重送 | FR-007、008、016；C 全域、D1 | 取原加入或落子成功的原請求，該席已主動離開 | 原席用舊憑證、原 UUID 與原內容重送 | 原收據保留且 room 為 null；不重新佔位或影響勝方和棋步 | HJ/HP、SJ/SP、DJ/DP、DV/DG |
| I23 操作 ID 相同改輸入 | FR-016；C 全域、D1 | 同一憑證已有原收據 | 原 UUID 分別改暱稱、改合法落子欄、改訊息；重疊與先提交均保留 | 409 `OPERATION_CONFLICT`，首次成功的內容及效果維持，無額外寫入 | HC/HJ/HP/HM、SC/SJ/SP、DC/DJ/DP、DV/DG/DM/HG |
| I24 操作 ID 相同改動作 | FR-016；C 全域、D1 | 同一原身分可準備及聊天 | 同 UUID 先準備再發訊；另測先發訊再準備，再考慮重疊 | 只可提交一種效果，另一請求 `OPERATION_CONFLICT`；無敗方寫入 | HR/HM、SR/DR、DV/DG/HG |
| I25 操作 ID 相同改目標 | FR-016；C 全域、D1 | 同一原身分在兩房各具有效會籍 | 用同 UUID 給兩間不同目標房各送準備；另測兩房的重疊 | 一個房間提交，另一 409，敗方沒有部分 ready 或開局 | HR/SR/DR、DV/DG；重新讀勝方收據的行為由回應核對 |
| I26 最初准入跨目標競合 | FR-001、016；C 全域、D1 | 同一原憑證尚未入兩間均有空位的房 | 使用同 UUID 同時加入不同房碼；另以同 UUID 發建房與合法加入 | 唯一收據勝方；敗方回 `OPERATION_CONFLICT` 且相應的席位或房寫入回滾 | HC/HJ、SC/SJ、DC/DJ、DV、以原房碼再查；直接建房方法只查資料層 |
| I27 同 UUID 不同憑證 | FR-016；C 全域、D1 | 雙席均可準備或發訊 | 各自用相同 UUID 執行同類合法操作 | 同 UUID 由憑證作用域分開，兩個合法效果均可提交 | HR/HM、SR/DR、DV/HG |
| I28 到期前舊成功重送遇到期限 | FR-010、016；C 全域、D1–3 | A 已成功落子或發訊後停止同步，至 A 過期、B 在線，尚未評估 | A 原樣重送那筆成功操作 | 原狀態和收據代表已承諾效果，不新增棋步或訊息；首次 DG 顯示期限裁定已保存，DV 的 A 不續期 | HP/HM、SP/DP、DG/DV/DM/HG；DA/HS 可先裁定 |
| I29 離開與勝手競合 | FR-005、006、008、016；C moves/leave、D2 | 下一手可勝，兩席有效；由非當前席發起離開 | 分別讓勝手先確認、讓離開先確認，另保留重疊 | 勝手先則七手連四與原勝方維持；離開先則認輸終局維持在六手，後續落子拒絕 | HP/SP/DP、HL/SL/DL、G.play/resign、DG/DM/DV |
| I30 期限與勝手交錯 | FR-005、006、010、016；C moves、D2–3 | 已六手，B 可下致勝手且在線，A 接近到期，確保第 7 手適格的盤面與時鐘 | 對照尚可行棋時先確認勝手，以及 A 到期、原盤未裁定時才由 B 送勝手 | 第一順序維持連四；到期順序之 DG 先取得 timeout、B 勝且盤仍六手，禁止以相同勝方掩蓋結果、棋步差異 | HP/SP/DP、DA、HS/SS/DS、G.play/evaluate、DG/DM/DV；未證實可控制共用房鎖 |
| I31 兩個終局事件競合 | FR-008、010、016；C leave/sync、D2–3 | 一方已暫離，對手仍具資格 | 一軌在離線者到期前，由有效席先離開；另一軌到期先裁定，再由仍具資格席離開 | 第一軌為認輸且原勝方維持；第二軌為逾時且原勝方維持，兩軌都沒有第二次裁定 | HL/SL/DL、HS/SS/DS、DA、G.resign/evaluate、DG/DV |
| I32 加入與等候離開 | FR-002、007、016；C join/leave、D1 | 等候房已滿或房只剩最後一席 | 比較先離開後加入、先加入後離開及重疊 | 滿房先釋才可補位；單席房若先關閉則舊碼失效，先加入則房保留且準備清除 | HJ/SJ/DJ、HL/SL/DL、DV；重疊需可觀察確認順序 |
| I33 落子與收據未共同提交 | FR-005、015、016、SC-003；C 全域、D1–2、R §3 | 合法落子，交易在棋步與收據皆確認前中斷 | 使操作失敗，首讀棋步，再以同 UUID 重試 | 無部分已確認棋步；若第一次回滾，重試只保存一顆及一次輪替；若已提交則重播原收據 | HP/SP/DP、DM/DG、E；現有摘錄未證特定中斷點 |
| I34 聊天與收據或 revision 未共同提交 | FR-004、012、015、016；C 全域、D1/D4、R §3 | 原聊天室存在，合法新發訊交易中斷 | 使提交前中斷，有權席先 HG，再以同 UUID 重試 | 無半筆訊息、沒有孤立已確認收據，重試後只增加一個序號；有快照可查時與版本所代表的可見狀態一致 | HM/HG、後續 HS；E 尚無可確認聊天故障注入與唯讀 revision |
| I35 結果寫入中斷 | FR-010、015、016；C 全域、D1–3、P B3 | 有待逾時裁定及一個適格命令，交易在可見提交前發生資料存取錯誤 | 發起命令；首讀結果、棋步、席位時間後清除故障並重試 | 同一交易無部分提交；重新評估仍按原在線時間，提交唯一應有裁定 | HP/HS/HL/HM、SP/SS/SL、DP/DS/DL、DG/DV/DM；DA 可先修復，E 未提供已驗的故障觸發點 |
| I36 準備與建立空盤部分失敗 | FR-003、015、016；C ready、D1–2 | 只差小華準備即開局 | 第二席準備交易在提交前失敗，讀保存狀態再原樣重試 | 首讀無第二席準備與開局不一致；重試後共用唯一空盤和先手 | HR/SR/DR、DV/DG；E 中斷點未查證 |

## 保存取證與控制缺口

- `members`、`moves`、`savedGame` 是本地證據已確認的唯讀觀測。HTTP 版的同步會更新在線或觸發裁定，僅適用於自身就是被測操作或在首次保存取證後觀察 UI。B4 的 HG 可取證授權後的訊息順序，沒有有權席位時缺少可確認的獨立唯讀入口。未見直接唯讀已保存的房間 status、revision 或收據查詢。
- 對 HP、HS、HL 的每個期限候選，Store 命令加僅啟 MySQL 的環境可能隔離其他寫入者；須查清遷移、憑證雜湊、時鐘、授權與相同持久化規則才能證明該命令等價。Service 的獨立組裝與聊天公開寫入方法未提供。不能由排程呼叫 `rooms.assessRooms()` 推定有可直接建構或呼叫的公開 Service 邊界。
- 直接 DA 可候選驗定時交易的保存，無法驗到玩家命令回應前的提交責任。驗 HTTP 的候選仍需接線、憑證、回應與可見效果。固定時間、等一輪輪詢或事後最終狀態，均無法單獨歸因；排程控制、請求先後、同時進入交易及故障點須有證據才能主張。
