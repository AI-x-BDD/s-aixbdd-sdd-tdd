# 四子棋線上雙人對戰｜合併前的情境候選

本檔停在 Phase 2 步驟 5 的情境推導與公開候選盤點。每列保留該前提的操作與預期效果。候選入口仍待比較、選用及合併，所列產物是設計依據與參考摘錄，尚未執行應用測試。以下來源路徑以 `project/` 為根。

## 依據與判定

| 簡稱 | 專案相對路徑和部位 |
| --- | --- |
| 規格 | `specs/001-connect-four-online/spec.md`，US1–US3、FR-001–018、NFR-001、SC-001–005、Edge Cases、Assumptions |
| 合約 | `specs/001-connect-four-online/contracts/openapi.yaml`，`info.description`、各路由、`RoomSnapshot`、`GameSnapshot`、`Receipt`、`Error` |
| 介面 | `specs/001-connect-four-online/plan.md`，F1–F4、B1–B4、D1–D4、B3 定時評估段落 |
| 資料 | `specs/001-connect-four-online/data/data-model.dbml`，Project Note、D1–D4 |
| 畫面 | `specs/001-connect-four-online/ui/plan.md`，§2、§3.3–3.4、§4–5 |
| 能力 | `specs/001-connect-four-online/research.md` §§1–4、`specs/001-connect-four-online/techstack.md` |
| 參考摘錄 | `reference/connect-four/backend/src/main/java/tw/connectfour/` 下的 `service/OnlineRoomService.java.txt`、`service/OnlinePresenceScheduler.java`、`domain/OnlineRoom.java.txt`、`persistence/OnlineRoomStore.java.txt`，以及 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java` |

語意核對採用合約明列的期限例外。FR-005 的拒絕保留棋盤及手數，FR-010 與合約 `info.description`、`playMove` 共同決定結果例外。到期時，受影響的落子、同步、離房與發訊須在回應前保存應有裁定，即使該操作被拒。同步依原時間判資格，也是唯一可確認在線的操作。定時評估可獨立提交期限結果。已裁定的終局保持原結果。仍可操作的成員可在終局離房或聊天。合約列出多項拒絕理由時，各一般拒絕候選以單一違規條件觸發。組合情境斷言有明文依據的期限效果、動作結果和保存狀態。

## 共用前提與公開候選

- A 小明、B 小華、C 小美使用各自獨立分頁及憑證。房碼、房間、會員與棋局識別由成功回應取得。除重送與衝突候選外，每次命令使用新的操作 UUID。先手分支可依能力文件注入指定席位，一般棋序例以 A 先手。棋盤座標以左至右欄 1–7、底向上列 1–6 表示。
- 未說明期限的候選使用新建隔離房並固定業務時間於兩席最後確認在線當下。期限候選以 UTC `T0 = 2026-12-13T00:00:00Z` 為基準。「年齡」是操作生效時距該成員上次成功同步的秒數，5 與 30 秒均含等於。兩席於 T0 建立棋局，先行一手後以合法同步形成各自時間。除情境所列操作，關閉測試端輪詢及其他客戶端請求。跨 HTTP、定時工作與資料層的共用時鐘接線仍待驗證。
- 期限候選中的「首讀」是目標回應後立即由獨立連線讀取可觀察的持久狀態。D2 的 `savedGame` 提供棋序、結果與勝方，D3 的 `members` 提供有效席位和最後在線時間，D2 的 `moves` 提供有序手數及欄。參考摘錄證明這三條讀取路徑使用 SELECT。`savedGame` 的讀取交易有提交／回滾，摘錄未見業務寫入。這三條查詢不直接回傳保存的房間 `status`、聊天或收據。B4 GET 可首讀訊息，合約明列不更新在線或棋局。B3 POST 同步可能自行寫入期限裁定或續期，只能在完成首讀後用來驗證當前快照。對只有 `paused` 與 `in_progress` 的差別，D2 只可見仍未終局，無法獨立證明保存的房間狀態。
- 可達的期限交錯必須分別確認「時間已達門檻」、「定時處理尚未提交」與「目標先處理」。Clock 只控制業務時間。參考測試環境提供隔離 MySQL、可推進 Clock、可重新啟動同資料庫的 HTTP context，未提供抑制或暫停已啟動排程的公開控制。只建構 `OnlineRoomStore(Connections)` 並使用 `env::connect` 可避開啟動 HTTP context 及其排程註冊，資料初始化和寫入語意仍待實作驗證。同時發出兩個請求只建立競爭，不能證明誰先進入交易。
- 參考的 `OnlinePresenceScheduler` 在 online profile 以 1000 ms fixed delay 呼叫 `rooms.assessRooms()`。它是背景觸發來源，排程類別及其方法未公開。服務的 `assessRooms()` 出現在呼叫點，摘錄未證明它是公開入口。可直接列作公開候選的是 Store 的 `assessRooms(Clock)`。背景實際啟用、使用同一時鐘與提交時點都待驗證。
- `OnlineRoomService` 的幾個方法只證明名稱與 Bearer 參數。Store 的參數是已解析的憑證雜湊、請求摘要、時間等，可能保留房內資格與交易效果，確切實作待查，不涵蓋 HTTP 認證、序列化、錯誤映射和 UI。領域方法可檢查盤面與時間規則的輸出，無法證明座位授權、續期保存、收據或交易。B4 的 GET／POST 合約與 F4 有候選，摘錄未宣告公開的 Service／Store 聊天方法。

| 介面 | 執行目標操作的公開候選 | 只讀或部分效果候選 |
| --- | --- | --- |
| F1、B1、D1 | F1 建房、加入、準備 → `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST …/{roomId}/ready` → `OnlineRoomService.create/join/ready` → `OnlineRoomStore.registerRoom/joinRoom/ready` | Store `createRoom`、`addMember`、`createGame` 可建立資料或前提，缺完整准入、準備或收據效果。Store `members` 可查有效席位和準備，`savedGame` 查有無棋局。 |
| F2、B2、D2 | F2 以欄按鈕或鍵盤落子 → `POST …/{roomId}/moves` → `OnlineRoomService.play` → `OnlineRoomStore.play` | `OnlineRoom.play` 具行棋規則，`snapshot` 讀目前領域盤面。Store `addMove` 僅資料寫入候選，未證明重力、角色、期限、結果與收據。Store `moves/savedGame` 可讀保存棋步與終局。 |
| F3、B3、D1–D3（同步） | F3 前景同步／原頁重整 → `POST …/{roomId}/sync` → `OnlineRoomService.sync` → `OnlineRoomStore.sync` | `OnlineRoom.checkIn` 是原席位返回的領域候選，`evaluate` 是時間評估候選，`away/expired` 是門檻判定候選。D2、D3 首讀證明部分持久效果。 |
| B3、D2–D3（定時） | 背景排程路徑及公開 `OnlineRoomStore.assessRooms(Clock)` | `OnlineRoom.evaluate/away/expired` 證明計算部分。D2、D3 首讀。同步、落子、離房和送訊息可另觸發裁定，但各有操作者及自己的命令效果。 |
| F1／F3、B3、D1–D3（離房） | F1 等候房或 F3 對局的「離開房間」 → `POST …/{roomId}/leave` → `OnlineRoomService.leave` → `OnlineRoomStore.leave` | `OnlineRoom.resign` 具領域認輸，`finish` 可寫入指定結果，缺角色、時序及保存證據。Store `members` 查釋位和時間，`savedGame` 查勝負。 |
| F4、B4、D4 | F4 傳送 → `POST …/{roomId}/messages` | `GET …/{roomId}/messages` 只讀有序訊息。同步及成功命令的房間快照也可能顯示訊息，兩者可有額外寫入效果。無具名 D4 公開讀寫方法證據。 |

表中 `…/{roomId}` 是 `/api/online/rooms/{roomId}`。以下以介面加操作引用此表的完整候選鏈。

## US1｜房間、準備、棋局與模式

| 情境 | 依據 | 前提與操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- |
| 房主建房 | FR-001、015、016，createRoom | A 輸入「小明」建房 | 201，取得房碼、房間與 A 席位，等候朋友，無棋局 | F1／B1／D1 建房；members、savedGame |
| 合法加入 | FR-001、002，joinRoom | A 等候；B 用「小華」和 A 回應的房碼加入 | 201，同房兩個不同席位，雙方可讀原暱稱 | F1／B1／D1 加入；F1 顯示、members；同步另可寫 |
| 空白暱稱 | FR-001，createRoom／joinRoom，畫面 §5 | A 建房輸入兩空格；另一前提為 B 用有效房碼及兩空格加入 | 各拒絕並提示暱稱，加入前後成員相同 | F1、B1 各自的命令；members（加入） |
| 缺房碼 | FR-001，joinRoom，畫面 §5 | B 暱稱「小華」，房碼空白，按加入 | 拒絕並提示房碼 | F1、B1 加入 |
| 未知房碼 | FR-002，joinRoom | C 用從本案例隔離資料中確認未分配的有效格式房碼 | 404 ROOM_NOT_FOUND | F1、B1／D1 加入 |
| 關房碼 | FR-002、007，joinRoom | 單人等候房的 A 離開後，B 用原房碼加入 | 404 ROOM_NOT_FOUND，不再分配該房碼 | B3 離房 → F1、B1／D1 加入 |
| 房滿 | FR-002，joinRoom | 等候房已有 A、B，C 用正確房碼進房 | 409 ROOM_FULL，仍為 A、B | F1、B1／D1 加入；members |
| 開局與終局拒絕加入 | FR-002、011，joinRoom | C 用正確房碼，分別對進行中房與已裁定房加入 | 409 ROOM_UNAVAILABLE，舊位與棋局保持 | F1、B1／D1 加入；members、savedGame |
| 同憑證另送加入 | FR-016，joinRoom | B 已入等候房，以相同憑證和新操作 ID 再加入 | 409 ALREADY_JOINED，原會員識別不變 | B1／D1 加入；members |
| 兩訪客爭最後一席 | FR-002、016，joinRoom，資料 D1 | A 等候；B、C 各用自己的憑證及不同 ID 同時加入 | 恰一個 201、一個房滿，保存 A 與勝出者 | B1／D1 加入；members；F1 可見但交錯需證據 |
| 單席準備 | FR-003，markReady | 等候房 A、B 均未準備，A 先準備 | 200，只有 A 準備，仍無棋局 | F1、B1／D1 準備；members、savedGame |
| 第二席準備 | FR-003，markReady | A 已準備，B 準備；分別以可控抽籤選 A、B | 各只開一局，雙方同 ID、同先手和 42 格空盤 | F1／F2、B1／D1 準備；savedGame；同步另可寫 |
| 同時準備與開局後再次準備 | FR-003、016，markReady、資料 D1–D2 | A、B 俱未準備同時送不同命令；另一前提是遊戲已開，A 再送新 ID 準備 | 只開一局；後續準備保持原棋局、手數和先手 | B1／D1 準備；savedGame、members |
| 等候房補位 | FR-007，leaveRoom、joinRoom | A、B 等候；A 已準備，B 離開；首讀後 C 加入 | B 原位釋出，A 準備清除，原房碼可讓 C 補位，舊 B 不可同步 | F1、B3／D1 離房、B1／D1 加入；members、savedGame；B3 舊 B 同步 |
| 最後一席離開 | FR-007，leaveRoom | 單人等候房的 A 離開 | 房間關閉且無有效成員；原碼不可再次加入 | F1、B3／D1 離房；members；B1 加入驗效 |
| 正常落子及換手 | FR-004、005，playMove | A 先手，第 1 手欄 3；B 第 2 手同欄 | 各回 200。落點列依序 1、2，棋色依序 A、B，兩頁棋盤一致，只有當前席可落子 | F2、B2／D2 落子；moves、savedGame；B3 同步另可寫 |
| 非當前席 | FR-005，playMove | 雙席在線、輪到 A，第 1 手 B 送有效欄 3 | 409 WRONG_TURN，盤面、手數、結果原值 | B2／D2 落子、領域 play；F2 也顯示 B 欄位停用 |
| 已過時手數 | FR-005，playMove | A 第 1 手後輪到 B，B 送舊手數 1、欄 3 | 409 STALE_TURN，原已知棋步與結果不變 | B2／D2 落子、領域 play；moves、savedGame；F2 錯誤 |
| 錯棋局識別 | FR-005，playMove | A 當前可走，以另一局有效 UUID 送第 1 手欄 3 | 409 STALE_TURN，本局棋步維持空，另一局亦不受影響 | B2／D2 落子；兩局的 moves、savedGame。領域 play 沒有請求 gameId |
| 滿欄 | FR-005，playMove | 欄 3 已連下 6 手且未終局，A 第 7 手再送欄 3 | 409 COLUMN_FULL，仍 6 手，棋局維持；第 6 手成功是界線 | F2、B2／D2 落子、領域 play；moves、savedGame |
| 欄位界線 | FR-005，playMove | A 第 1 手的獨立房分別送欄 0、1、7、8 | 0、8 拒絕越界；1、7 各可落底列 | B2／D2 落子、領域 play；moves、savedGame |
| 未開局、已終局落子 | FR-003、005–006，playMove | 未開局的有效席嘗試落子；另以完成連四且仍具資格的席位再送下一手 | 拒絕，前者無可落棋局，後者終局與棋序不變；以合約狀態映射為準 | B2／D2 落子、領域 play 的已終局分支；F2 控制、savedGame |
| 七手直連四完整旅程 | US1 Independent Test、FR-001、003–006、SC-001 | A、B 兩頁建房、加入、準備，按先手與後手依序送欄 1、2、1、2、1、2、1 | 同房、唯一空局、雙頁跟進各棋步。第 6 手仍進行，第 7 手先手直連四，雙頁同勝方並鎖盤 | F1＋F2 真雙頁，B1、B2、B3；D2 首讀可觀察持久結果 |
| 橫勝、兩方向斜勝、滿盤 | FR-006，playMove | 用下表欄序重播至最後一手，每列各自建房 | 各指定勝方或和局；最後一手前繼續行棋；終局回合為空 | F2、B2／D2 落子、領域 play；savedGame |
| 較舊回應晚到 | FR-004，合約 revision，畫面 §3.4、§5 | F2 已接受同房 revision 9、2 手，再到達 revision 8、1 手 | 棋盤、手數、回合與可用欄維持 revision 9 | F2 使用者畫面、規劃中的前端狀態公開入口；B3 回應是資料來源。輸出順序須有控制證據 |
| 另一房回應晚到 | FR-004，畫面 §3.4 | 已轉入新的房間，再收到舊房的快照，即使其 revision 較大 | 仍顯示目前房間及其棋局 | F1／F2、規劃中的前端狀態公開入口；B3 回應 |
| 同機雙人 | FR-017，畫面 O5 | 由模式選單按「同機雙人」，先手欄 1、後手欄 2，再回選單 | 顯示兩色、輪替及可回模式選單 | F1／F2 模式畫面；原模式的其餘細節以提供證據為限 |
| 人機 | FR-017，畫面 O5、§4 | 由選單按「人機對戰」，玩家選可用欄 | 玩家和電腦席位、電腦走棋時停用輸入，完成後可繼續，能返回選單 | F1／F2 模式畫面；未指定棋力及走哪欄 |
| 線上視覺與操作 | FR-018，畫面 §2–4 | 新局分別以常規及窄視窗進入，檢查鍵盤可聚焦的欄按鈕 | 深藍背景、紅黃棋子、系統 sans-serif、回合文字，窄畫面座位及聊天位於棋盤後方 | F1／F2 線上畫面及樣式 |
| 本機確認後同步 | NFR-001、SC-002，畫面 §1、能力 §§2、4 | 兩獨立前景頁面、無額外延遲。對每手從落子成功確認起算，觀察對手該手與新回合 | 每次確認至對手可見均 ≤ 2 秒 | F2 雙頁＋B2 回應＋B3 輪詢；單獨 Store 或領域輸出缺畫面與傳輸量測 |

可重播的欄序與最後一手結果。時間保持於在線前提，兩席交替，A 為先手。以下序列依重力與四方向逐手驗算，前綴沒有先行終局。

| 情境 | 欄序 | 結果 |
| --- | --- | --- |
| 橫連四 | 2,5,4,2,3,7,1 | 第 7 手 A，底列欄 1–4 |
| 右上斜連四 | 6,6,1,7,7,7,4,5,6,3,5,3,7 | 第 13 手 A，最後落欄 7 列 4 |
| 右下斜連四 | 5,2,6,7,2,3,2,3,2,4,3,3,4 | 第 13 手 A，最後落欄 4 列 2 |
| 滿盤和局 | 2,6,5,2,3,4,7,3,2,2,3,3,4,3,5,7,2,4,7,3,2,5,5,7,7,7,1,1,4,6,6,5,1,1,1,6,6,6,5,1,4,4 | 第 42 手，draw，勝方空 |
| 滿盤同時連四 | 1,4,2,5,7,5,7,2,5,4,2,5,1,7,6,1,1,7,2,6,6,3,3,7,2,3,4,2,3,1,6,1,6,6,3,3,5,4,7,4,5,4 | 第 42 手 B，connect_four，最後落欄 4 列 6 |

## US2｜時間、原位續局、各命令的期限裁定

US2 續局旅程從獨立房與一手已確認棋開始。隔離其中一頁，分別控制 5 秒暫停、30 秒前重整與到期裁定。原頁保留分頁身分。下列時間候選保留背景與請求來源的差異。

| 情境 | 依據 | 前提與操作 | 可觀察結果 | 候選公開邊界及可能干擾 |
| --- | --- | --- | --- | --- |
| 主動認輸 | FR-008，leaveRoom | playing、兩席均有資格，B 確認「離開將判為認輸」 | A 勝，保存 resignation，鎖盤及保留原棋步，B 舊席不能續局 | F3、B3／D1–D3 離房、領域 resign；D2／D3 首讀；A 之後同步顯示 |
| 暫停中合資格者離房 | FR-008、010，leaveRoom | B 年齡 5–29.999999 秒，A 離線未到期或在線，B 不先同步而離房 | B 認輸，A 勝，B 席釋出；無需先續期 | B3／D1–D3 離房，領域 resign；F3 能否在斷線時發起需查 UI 能力，HTTP 合約可直接表達 |
| 5 秒邊界的背景評估 | FR-009，資料 D3，介面 B3 | B 年齡 4.999999、5、5.000001 秒，各自重建；A 在線，由定時或獨立評估先處理 | 界線前仍可行棋，恰達及超過時暫停，最後時間未更新、棋局未裁定 | Store assessRooms、排程、領域 evaluate/away；B3 sync 可顯示也可自行暫停；缺已保存 paused 的獨立公開讀取 |
| 5 秒邊界的在線同步 | FR-004、009，syncRoom | 同上，各自在定時評估前由 A 同步 | 界線前 playing；恰達與越界 paused，B 為 away，盤面不變 | B3／D3 同步、領域 checkIn/evaluate、F3；排程也可能先暫停，A 的同步仍可獨立證明其時間是否續期 |
| 未經暫停處理即落子 | FR-005、009，playMove | B 剛到 5 秒，A 在線且下一手為 A，未先同步或評估。A 送正確手數欄 3 | 409 GAME_PAUSED，無新棋步，仍 in_progress，兩人最後在線均不動 | B2／D2 play、D2/D3 首讀、F2/F3 顯示；排程和其他同步可先使其等待。領域 play 的輸入無在線時間 |
| 30 秒前本人返回 | FR-009–011、SC-004，syncRoom | B 已 away，B 年齡 29.999999 秒，A 在線且房已 paused，B 原分頁同步 | 保留房、座位、棋局、盤面與下一回合，更新 B 時間並恢復 playing | F3、B3／D3 sync、領域 checkIn；members 首讀；另一個 B 同步可掩蓋漏續期，多餘輪詢要排除 |
| 30 秒前回來但另一人仍暫離 | FR-009、010，syncRoom | B 年齡 29.999999，A 年齡 10，兩席原有資格；B 先回，A 稍後在期限內回 | 首次回應 B 已續期但房仍 paused；A 回後才恢復，盤面不動 | F3、B3／D3 sync、checkIn；各次分別讀 members；排程或對方提早回會改變結果 |
| 早於 30 秒重啟返回 | FR-011、015、SC-004，syncRoom、能力 §4 | 原房已確認一手和一則訊息，服務停止後同資料庫重啟；原頁在期限內回來 | 原房、原會員、原棋局識別、棋步、回合和訊息一致，按兩席現況恢復 | F3／F4＋B3 真 HTTP 重啟；D1–D4 觀測，D2/D3 首讀與 B4 GET。分開保留聊天依賴，US2 無聊天的旅程仍成立 |
| 背景先見對手在線 | FR-010，介面 B3，資料 D2–D3 | B 年齡恰 30 及已超 30，A 在線；不同房逐一觸發評估 | 立即保存 timeout、A 勝、原棋步保留、兩席時間不動 | Store assessRooms、排程；領域 evaluate、D2/D3 首讀。A/B 同步以及合約所列其他受影響命令都可能先寫同一結果 |
| 逾期本人同步，對手在線 | FR-010、011，syncRoom | B 年齡恰 30 或 30.000001，A 在線，原棋局未裁定，B 本人先同步 | 200，B 不可操作也不續期，回報已保存 timeout、A 勝；盤與手數原值 | F3、B3／D3 sync、checkIn、首讀。背景或別的受影響命令可先寫 timeout，B 本身錯誤續期可由 members 識別 |
| 在線者同步，對手逾期 | FR-010，syncRoom | 同一時間配置，改由 A 先同步 | A 更新自己的最後在線。保存 timeout、A 勝。B 時間不動 | B3／D3 sync、checkIn、D2/D3 首讀。背景只能補裁定，無法替 A 續期 |
| 一過期、另一仍可回，先做定時評估 | FR-010，介面 B3 | B 年齡 30，A 年齡 10，原局未裁定，先由定時評估處理 | 維持等待、結果 in_progress、無勝方，兩時間不變 | Store assessRooms、排程、evaluate；D2/D3 首讀部分效果；B3 sync 可能使 A 回來並裁定 |
| 一過期、另一仍可回，先由逾期者返 | FR-010，syncRoom | 同上，改由 B 用原憑證先 sync | 200、paused、B 不可操作且無續期。保留 in_progress、原盤 | F3、B3／D3 sync、checkIn、D2/D3 首讀；GET messages 無法取證裁定 |
| 一過期、另一仍可回，合資格側返回 | FR-010、011，syncRoom | B 已過期，A 年齡 10，原局等待。此時 A 本人 sync | 保存 timeout、A 勝，只有 A 續期，B 保持原期限 | F3、B3／D3 sync、checkIn、D2/D3 首讀；背景在 A 未回時只能繼續等待 |
| 一過期、另一也過期 | FR-010，syncRoom、介面 B3 | B 先到期，A 曾離線且未到期，兩人均不回，時間推進至 A 恰 30。另留兩席同時恰 30 的房 | 保存 void、無勝方，兩席時間不動，棋步保留 | Store assessRooms、排程、領域 evaluate；A 原憑證 sync 與 B 原憑證 sync 都是獨立觸發候選，依各發起者分開；兩造的落子／離房／發訊另見下表 |
| 終局後逾時或原席返回 | FR-006、010、016，syncRoom | 已保存 connect_four、draw、resignation、timeout、void 的房，各推到時間邊界。未主動離席的原席嘗試同步 | 原終局、勝方、棋步不變，逾期者不能重設資格 | B3 sync、Store assessRooms、排程、領域 evaluate/checkIn；D2/D3 首讀。另驗原席已離房的 403 |
| 重啟後逾時不展延 | FR-010、011、015，syncRoom | B 於 T0 最後確認，重啟後其年齡恰 30，A 在線 | 原期限仍有效，timeout、A 勝；B 不能續期 | 真 HTTP 重啟、B3 sync、D2/D3 首讀；啟動時排程也可能先裁定 |
| 房碼接管與離席舊憑證 | FR-007、011、013、016，joinRoom、syncRoom | C 僅有房碼或自己的有效憑證對已開局房加入及同步；另一分支由已主動離席 B 用舊憑證同步 | C 不獲得原座位或房內資料，B 主動離席後同步 403 ROOM_FORBIDDEN | F1／F3、B1 join、B3 sync、Service／Store 同名操作；members、savedGame |

### 期限命令的獨立候選

每列從一局仍未裁定的狀態起算。為 A 在線的案例在 T0+26 秒同步 A，B 自 T0 起無同步。時間到 T0+30 秒時，A 年齡 4，B 年齡 30。為 A 暫離但可回的案例，最後同步 A 改於 T0+20 秒，使 A 年齡 10。兩席同時到期的案例於 T0 後都不再同步。落子輸入固定有效欄 3、原棋局識別和正確下一手，依發起者建立其真實輪次。離房使用新 operationId，發訊固定「到期檢查」及新 operationId。expired 方仍用原憑證，沒有先主動離席。候選保留「第一次命令前尚未處理門檻」與「排程或前一請求已決定終局」兩個不同前提。

| 情境 | 依據 | 操作與前提差異 | 首次可觀察結果 | 執行候選、首讀及其他寫入者 |
| --- | --- | --- | --- | --- |
| 落子遇對手到期，操作者在線 | FR-005、010、016，playMove、info | A 在線、當前席，B 剛到期，A 落子 | 拒絕且沒有新棋步；回應前保存 timeout、A 勝，A 時間也不續期 | F2 的可送出畫面或 B2 HTTP、Service play、Store play。D2/D3 首讀；排程、sync、leave、發訊可補裁定。領域 evaluate 只有時間效果，play 只有行棋分支 |
| 落子遇本人到期，對手在線 | FR-005、010、016，playMove、info | B 剛到期且是當前席，A 在線，B 落子 | 拒絕；回應前保存 timeout、A 勝，無新步或續期 | B2 HTTP、Service play、Store play；同上首讀與干擾。已離線 UI 不一定能送出 |
| 落子遇對手到期，操作者暫離可回 | FR-005、009、010，playMove、syncRoom、info | A 當前席、年齡 10，B 年齡 30，A 未同步直接落子 | 拒絕，維持等待、無新步、無續期或勝方 | B2／D2 play；D2/D3 首讀。若 A 的 sync 先做，會回來並保存 timeout，兩前提不得互換 |
| 落子遇本人到期，對手暫離可回 | FR-005、010，playMove、info | B 剛到期、當前席，A 年齡 10 | 拒絕、維持等待、無新步、無續期或勝方 | B2／D2 play；D2/D3 首讀，A 的同步可使等待轉為勝負 |
| 落子遇兩人皆到期 | FR-005、010，playMove、info | 兩席均恰 30，由當前席先落子 | 拒絕，保存 void、無勝方，棋序與時間不動 | B2／D2 play；D2/D3 首讀；背景、sync、leave、發訊可另寫 void |
| 離房遇對手到期，操作者在線 | FR-008、010、016，leaveRoom、info | A 在線、B 剛到期，A 先離房 | 回應前保存 timeout、A 勝。若仍具資格依已裁定房離開，無 resignation 或續期 | F3／B3／D1–D3 leave；D2/D3 首讀。排程或其他命令可先裁定，純 resign 不能保留期限語意 |
| 離房遇本人到期，對手在線 | FR-008、010、016，leaveRoom、info | B 在恰 30 以原憑證先離房，A 在線 | 拒絕逾期者離房；回應前保存 timeout、A 勝，B 未因這個命令釋位或續期 | B3／D1–D3 leave；D2/D3 首讀，其他期限寫入者同上 |
| 離房遇對手到期，操作者暫離可回 | FR-008、010，leaveRoom、info | A 年齡 10，B 年齡 30，A 不同步便主動離房 | A 仍具資格，對局若尚等待則以認輸終局，B 勝；A 釋位，沒有續期。A 先同步會改成 timeout、A 勝 | B3／D1–D3 leave、領域 resign 部分效果，D2/D3 首讀；A sync 可改寫前提，排程單獨不能讓 A 返回 |
| 離房遇本人到期，對手暫離可回 | FR-008、010，leaveRoom、info | B 年齡 30，A 年齡 10，B 先離房 | 禁止逾期者操作；等待、無終局、無釋位或續期 | B3／D1–D3 leave；D2/D3 首讀；A sync 或後續到期可改結果 |
| 離房遇兩人皆到期 | FR-008、010，leaveRoom、info | 任一原席在兩人恰 30 時先離房 | 拒絕；回應前保存 void，原棋步不動，沒有認輸勝方或續期 | B3／D1–D3 leave；D2/D3 首讀；排程、sync、play、發訊可寫 void |
| 發訊遇對手到期，操作者在線 | FR-010、012、015、016，sendMessage、info | A 在線、B 剛到期，A 先送合法訊息 | 保存 timeout、A 勝。A 仍可傳送，訊息只一筆且回原序號，盤面不變，A 未續期 | F4/B4 POST；B4 GET 首讀訊息，D2/D3 首讀裁定／時間。排程、sync、play、leave 可補裁定。缺等價 Java 聊天公開候選 |
| 發訊遇本人到期，對手在線 | FR-010、013，sendMessage、info | B 剛逾期、A 在線，B 用原憑證先送合法訊息 | 拒絕、無新增訊息或續期，回應前保存 timeout、A 勝 | B4 POST；以有權席位的 GET 讀原訊息，D2/D3 首讀；其他受影響命令或排程可補裁定 |
| 發訊遇對手到期，操作者暫離可回 | FR-010、012–013，sendMessage、info | A 年齡 10，B 年齡 30，A 未同步直接發訊 | 保持等待與原棋步，A 具房內資格可發訊且不續期。A 若先同步則會裁定為 A 勝 | B4 POST／GET、D2/D3 首讀；A sync 是可能掩蓋時間副作用的寫入者 |
| 發訊遇本人到期，對手暫離可回 | FR-010、013，sendMessage、info | B 年齡 30，A 年齡 10，B 先發訊 | 拒絕，維持等待及訊息清單，無續期 | B4 POST／GET，D2/D3 首讀；不得讓 A 同步充當取證 |
| 發訊遇兩人皆到期 | FR-010、013，sendMessage、info | 兩席恰 30，任一先發合法訊息 | 拒絕並保存 void；無新增訊息、勝方或續期 | B4 POST、D2/D3 首讀。B4 GET 的讀取角色必須仍有會籍，另可看逾期者允許查看的同步快照，但該同步可能補寫裁定。無可確認的 D4 首讀時只保留可知效果 |
| 首次期限命令前已終局 | FR-006、008、010、012、016，info、各路由 | 定時或其他命令已保存 timeout 或 void；以仍有資格者走落子、leave、發訊及 sync，各自建立前提，另保留其逾期方的各命令拒絕 | 終局不改，落子無棋步，合法離房及發訊只做自己的效果，逾期 sync 可讀而不得續期。不能以這些案例證明命令自己裁定 | B2／B3／B4 全部個別入口，Service/Store 的具名等效候選與 D2/D3 首讀；B4 GET 訊息首讀 |

### 同步專屬的在線更新與操作交錯

| 情境 | 依據 | 前提與操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- |
| 落子不確認在線 | FR-010，playMove | A 下一手、兩席都在線，A 最後確認為 T0，T0+4 秒合法落子 | 一手保存，A 時間仍 T0。另保留 T0+5 的拒絕與期限後續效果 | F2／B2／D2 play，D3 members 首讀；同頁輪詢可在首讀前改 A 時間 |
| 發訊不確認在線 | FR-010，sendMessage、listMessages | T0+4 由原 A 發訊；在獨立相同前提，以 A GET 訊息 | 發訊入列、讀取按序。兩條各自保持 A 的 T0；棋盤和回合不動 | B4 POST 與 GET 分開，D3 members、D2 savedGame；F4 的輪詢可能掩蓋時間觀測 |
| 離房不確認在線 | FR-008、010，leaveRoom | 原 A 尚有資格，年齡 4 或 10；A 直接離房 | 認輸、A 離席。仍有效的 B 時間不動。參考 members 過濾離席者，不能藉它證明 A 已保存時間沒有續期 | B3／D1–D3 leave、D2 savedGame、D3 members；A 未離席的拒絕分支可以觀察 A 時間，與成功離房分開 |
| 回來先於到期 | FR-010、016，syncRoom、介面 B3 | B 於 29.999999 秒完成續期。再推至原 30 秒，由評估處理 | 同一原房仍未裁定，後續以 B 新時間計算 | B3／D3 sync → Store assessRooms 或排程，D3/D2 首讀；需證明續期已提交再推時 |
| 到期先於回來 | FR-010、016，syncRoom、介面 B3 | B 恰 30 且 A 在線時，評估已提交，再讓 B 回 | timeout、A 勝、不續期，審查同一結果對排程與同步來源的區別 | Store assessRooms／排程 → B3 sync；D2/D3 首讀應在 B 回來前 |
| 過期後另一方的非同步命令早於其返回 | FR-008、010、012，info | B 已到期，A 年齡介於 5 與 30。各房先由 A 落子、發訊或離房，再讓原 A sync。另各房令 A sync 先完成 | 落子無法讓 A 回來；發訊可成功但不能讓 A 回來；具資格離房已成認輸時後續 sync 不能改判。若 sync 先完成，timeout、A 勝保留 | B2 play、B4 發訊、B3 leave 與 sync 須按業務目標分開比對；D2/D3 首讀，B4 GET 訊息；排程不能代表人的返回 |
| 最終落子與主動認輸競爭 | FR-006、008、016，playMove、leaveRoom、資料 D1–D2 | A 即將第 7 手直連四。各房控制 A 的最後落子先於 B 離房、B 離房先於 A 落子，另同時發出 | 落子先保存 connect_four、A 勝及 7 手。離房先保存 resignation、A 勝及 6 手。重疊只允許與其中一種交易順序一致 | B2＋B3、Service play/leave、Store play/leave、D2 savedGame；領域 play/resign 只保護先寫守則 |
| 連四可提交時點與對手到期 | FR-005、006、009、010、016，playMove、info | A 下一手可直連四。以獨立房分別在 B 仍在線、B 年齡 29.999999 秒且仍暫離、B 恰到期尚未評估、B 到期已被裁定的前提落子。後三者維持 A 在線 | 依序為連四第 7 手成功；拒絕且等待；拒絕且在回應前保存 timeout、A 勝；拒絕且原 timeout 不動。拒絕三案保留原 6 手 | B2 play、Store play、領域 play/evaluate 的各自部分效果；D2/D3 首讀。定時評估與 B3 sync、B3 leave、B4 POST 可競爭期限寫入 |
| 認輸先於到期或到期先於認輸 | FR-008、010、016，leaveRoom、info、資料 D1–D3 | A 在線，分別在 B 年齡 29.999999 秒時完成離房、B 恰 30 尚未評估時離房、定時評估已保存 timeout 後才離房 | 前者 resignation、B 勝；後兩者 timeout、A 勝，自己的離房效果依已裁定房處理。棋步維持，無人因離房續期 | B3 leave、Service/Store leave、領域 resign 部分效果；D2/D3 首讀；排程、sync、play、發訊可能先寫期限結果 |

## US3｜聊天、重啟與隔離

| 情境 | 依據 | 前提與操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- |
| 雙頁聊天完整旅程 | US3 Independent Test、FR-012、013、015、SC-004–005 | A、B 同房。A 傳「你好」，B 傳「輪到你了」，B 原頁重整，C 獨立頁嘗試讀寫 | A、B 看到同樣的兩筆序號 1、2、發訊暱稱與原文，重整後順序一致，C 得 0 則該房訊息；既有棋步和回合保持 | F4 真雙頁＋第三頁，B4 POST／GET、B3 sync。GET 是聊天首讀，D2 savedGame 查棋步 |
| 等候、對局和終局聊天 | FR-012、013、015，Assumptions、sendMessage、listMessages | 分別在雙席等候、已下一手、已終局且 A/B 仍具權限的三個獨立房，由兩席讀寫 | 各狀態相同房內兩席看見訊息，棋局與回合不受聊天改寫 | F4、B4 POST／GET、D2 savedGame；sync 作另行快照驗證 |
| 房外讀取 | FR-013、SC-005，listMessages | 有 1 則房內訊息，C 有自己的憑證或只有房碼，向 A 的房嘗試讀取；另以另一房的有效成員憑證讀 | 無該房會籍的有效憑證 403 ROOM_FORBIDDEN，缺有效憑證走 401，不含該房訊息 | B4 GET、F4／F3 可見結果；B3 sync 也是另一條可能回訊息的讀取／寫入邊界，應分開檢核隔離 |
| 房外寫入 | FR-013、016，sendMessage | C 用自身憑證對 A 房傳「外部訊息」，另用別房的有效憑證，或缺有效憑證 | 403 ROOM_FORBIDDEN 或缺憑證 401；合法 A 的 GET 仍讀原訊息 | B4 POST＋GET、F4；D2 savedGame 另觀察棋局 |
| 會員身分與有效席位 | FR-011–013，listMessages、syncRoom，資料 D1/D3 | A 主動離開後，原 A 讀寫，B 仍在房。另用原 A 未離席但重連到期的前提，觀察 B3 的終局／等待只讀行為和 B4 GET 會籍條件 | 主動離開的 A 不再取得房內訊息；到期方只能依各端點明文的會籍／快照限制判定，不能以 B3 可讀裁定推定任何候選可續期、寫入或具有 B4 GET 權限 | B3、B4 GET／POST、F3／F4，D3 members；精確到期會籍的露出範圍以合約定義為準 |
| 空白和缺少文字 | FR-013，sendMessage、畫面 §5 | 合資格 A 分別輸入兩空格、空字串；另用缺少 messageText 的 JSON | 空白／空字串拒絕，缺欄位屬請求錯誤，原訊息列表與盤面維持；UI 有空白提示 | F4、B4 POST／GET、D2 savedGame |
| 99、100、101 碼位 | FR-013、Assumptions，sendMessage | 各房分別傳 99、100、101 個「好」，以及 100 個單碼位「😀」 | 99 與恰 100 成功，101 以 MESSAGE_TOO_LONG 拒絕，補充字元的 100 個仍成功 | F4、B4 POST／GET；查命令收據和保存訊息 |
| 標記符號及原始空格 | FR-012、FR-014，sendMessage、畫面 §5 | A 傳「 <b>將軍</b> 」含首尾空格 | 讀回原字串，「將軍」在 B 畫面為原樣文字而無 b 元素；保留發訊人與序號 | F4 渲染，B4 POST／GET 原文；領域或 API 文字等同不能單獨證明 UI 呈現 |
| 兩成員同時發訊 | FR-012、015、016，sendMessage、資料 D4 | A 傳「甲」，B 傳「乙」，不同 ID 同時發；分別再保留 A 先提交、B 先提交 | 兩則唯一且按資料實際分配的連續序號顯示，所有讀者順序一致。已控制提交順序的前提分別核對各自的第一則 | B4 POST 與 GET、F4，查收據和雙方訊息；不可由同時起跑推斷序號 |
| 重啟保留訊息和終局 | FR-011、012、015，SC-004，資料 D2–D4 | 兩則已確認訊息與已確認棋步或終局，同資料庫重啟；原席在有效前提讀取 | 讀回原房、座位、棋步、已保存結果及原序號、原人、原文 | 真 HTTP 重啟、B4 GET 首讀、D2/D3 首讀、B3 sync、F3／F4 |

## 跨故事｜重送、授權、交易與部分失敗

| 情境 | 依據 | 前提與操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- |
| 建房同 ID 重送 | FR-001、015、016，createRoom、info | A 首次建立，另故意不使用首個成功 HTTP 回應，再以相同憑證、暱稱和 ID 重送；另保留兩次同時提交 | 原 201、同房碼、房間、席位與收據，僅一個建立效果 | F1／B1、Service create、Store registerRoom。Store createRoom 缺收據操作參數 |
| 加入同 ID 重送 | FR-002、016，joinRoom、info | B 初次加入，序列重送與同時提交各獨立執行；另在 A/B 已開局後再送初次成功請求 | 原 201、原會員和原收據，沒有額外占位，成功快照可為最新房間狀態 | B1、Service join、Store joinRoom，D1 members；F1 的按鈕防雙擊只能驗前端控制 |
| 準備同 ID 重送 | FR-003、016，markReady、info | A 已準備，B 同 ID 先後或同時送兩次；另一前提為第一次回應遺失後才重送 | 原 200 及原收據，只開一局並維持先手 | B1、Service ready、Store ready，savedGame、members；F1 重試 |
| 同一手同時提交 | FR-005、016、SC-003，playMove | A 的第 1 手欄 3，以同憑證同 ID 同時送兩次 | 原 200 與相同棋步收據、只有一顆且換手一次 | B2、Service play、Store play，moves/savedGame。領域 play 缺 operationId |
| 落子成功回應遺失，之後才重送 | FR-015、016，playMove、info | A 第 1 手已提交但未收回應，B 第 2 手已確認，再重送 A 第 1 手同 ID | A 回原棋步收據，快照可反映 B 第 2 手，棋步仍恰為兩手 | B2、Service/Store play，D2 首讀。F2 另觀察新快照不倒退 |
| 同一玩家兩個 ID 爭同一手 | FR-005、016，playMove | A 對下一手用新 ID 分送欄 3、4，含兩種可控順序及重疊 | 恰一手落子，另一請求因已失去原行棋資格被拒，棋子屬於實際先提交的操作 | B2、Service/Store play；moves、savedGame。拒絕原因可能涉及複數已失資格，核對合約可接受集合 |
| 離房同 ID 重送 | FR-007、008、016，leaveRoom、info | 等候房及對局各用原憑證同 ID 重送；對局另同時送兩次、遺失首次回應後再試 | 原 200 收據、重送 room 為 null，原位釋放一次；若認輸則原勝方和結果不變 | F1／F3、B3、Service/Store leave，members、savedGame；舊席一般命令 403 與合法原收據重送分開 |
| 聊天同 ID 重送 | FR-012、015、016，sendMessage、info | A 先傳「甲」，B 確認「乙」，A 以同 ID 重送；另同時送兩次與遺失首次回應重送 | 原訊息的收據、序號與原文，列表只各保留一筆，快照可更新 | B4 POST／GET、F4；沒有具名公開 Store 聊天候選 |
| 原成功命令在期限邊界重送 | FR-010、016，info、各路由 | 前一手棋、離房或訊息已有收據，原發起者以原 ID 重送。分別保留兩席在線、對手剛到期尚未處理、房間已終局；離房重送固定已釋席前提 | 原 HTTP 狀態與收據保持一致，既有棋步、離席或訊息只確認一次。若仍是受期限影響的對局操作，依 info 在回應前保存應有裁定；已終局不得改判，原離房重送沒有房間快照 | B2 play、B3 leave、B4 POST 各自保留同一操作；具名 Service/Store 候選限 play/leave，D2/D3 首讀、B4 GET；各期限寫入者須另比對 |
| 重播原拒絕 | FR-016，info、資料 D1 | B 初次非當前席送落子被拒。稍後 A 合法落子使 B 取得回合，再送 B 原請求；另以房滿加入拒絕後補位為另一操作分支 | 重送保留原拒絕 HTTP 狀態及原操作結果，沒有新棋步或取得席位。合法新 ID 的後續操作應走當前前提 | B2／B1、Service/Store play/join，D2 moves、D1 members；舊手數時同時斷言原錯誤映射以區分重判 |
| 同 ID 改輸入／目標／動作 | FR-016，info、資料 D1 | A 對同一憑證的既有 ID 改欄、改房間、改命令類型；各自保持新操作若獨立提交有合法身分與狀態。另以已提交 ID 的新請求和第一筆重疊競爭 | OPERATION_CONFLICT；既有收據和首次效果維持。競爭只能提交其中一筆，敗方不得留下房間、席位、棋步或訊息 | B1–B4 涉及的原操作與重用操作，具名 Service/Store 命令；members、moves、savedGame、B4 GET。另無公開收據唯讀查詢 |
| 相同 ID 不同憑證 | FR-016，info、資料 D1 | A、B 各合法替各自座位準備或發訊，剛好使用相同 UUID | 依兩份憑證分別確認，A 不能讀 B 收據，兩人的合法效果各有一次 | B1／B4、Store ready、members、B4 GET |
| 無效／房外身分操作 | FR-011、013、016，各路由 | 各自缺失 Bearer、帶與該房無關的 C 憑證、主動離席後帶原憑證。對準備、落子、離房、同步、發訊分開，固定其餘輸入合法 | 缺有效憑證 401；房外原席資格不成立時 403，無房內快照、棋步或訊息洩漏，也不得確認操作 | B1–B4 HTTP，Service 有 authorization 的具名方法，Store 同類命令僅驗雜湊所代表的資格，F1–F4 各畫面；D1/D2/B4 GET 觀察原值 |
| 回應中斷與重啟後重送 | FR-015、016，info、資料 Project Note、能力 §4 | 首次命令已提交，回應遺失並重啟，以原身分原 ID 重送。保留加入、準備、落子、離房、發訊及建立各類型 | 首次確認資料與收據均可恢復。暫時離線後操作資格依原期限與保留收據規則判定。成功已離席重送只含原收據 | 真 HTTP 重啟＋原 B1–B4 命令，具名 Store 命令可驗隔離資料效果；D1–D4 各公開讀取 |
| 部分寫入後交易失敗 | FR-015、016，資料 Project Note、D1–D4，介面 B3 | 分別在建房／入房、第二席準備、落子含最後裁定、離房認輸、期限評估及寫訊息嘗試造成交易中途失敗，另保留失敗後重試 | 首讀維持原房、成員、棋步、結果或訊息，無部分寫入留下；重試只確認一次，期限評估沿用尚未改變的在線時間 | B1–B4、Store registerRoom/joinRoom/ready/play/leave/sync/assessRooms，D1–D4 各公開讀取。Connections 提供隔離來源，未見可指定中斷點或可驗寫入時序的能力，B4 無具名 Store 寫入 |
| 跨房收據鍵競爭 | FR-016，資料 D1 | 同一憑證在各自可操作的兩房，用同一 ID 送兩筆有不同目標的合法請求；另讓兩筆初次准入競爭同一鍵 | 只有一方提交，另一方回滾並依勝方收據得到衝突；兩房讀回各自狀態 | 對應的 B1–B4、Store registerRoom/joinRoom/ready/play/leave 的適用路徑、兩房的公開唯讀；與同房座位競爭分開 |
| 成功／拒絕回應的傳輸保護 | FR-011、013、016，合約 info、Error、SeatBearer | 合法命令、同 ID 重送、同步、聊天 GET、無權命令，各觀察回應 | 回應不含憑證、停用快取，無權回應不含房內資料，拒絕帶可理解的錯誤提示 | B1–B4 HTTP；Service／Store 不能驗 HTTP headers，F1–F4 可驗可見提示 |

## 待後續比較的能力限制

- 證明回應前由目標命令提交裁定，至少需要首讀和排除／辨別其他寫入者。B2/B3/B4 操作、定時評估與其他頁面同步可在同一房寫入相同結果。只有 HTTP 成功或拒絕加上事後快照，無法歸因。Store 直呼有隔離候選，須證明該方法確實執行同一房鎖、判資格、時間判定及提交，整合路徑仍保留。
- 無具名只讀的保存房間狀態、收據查詢、公共 D4 Store 入口或已離席者最後在線讀取證據。B4 GET 的到期會籍映射、終局後會籍與錯誤優先序的精細斷言應依實際合約支持範圍保留，若要更強斷言需核對對應契約。已知純讀不能代替實際命令，領域分支不能代替已提交的副作用。
- 服務實際重啟復原、定時評估是否啟用、業務時鐘接線及交易精確中斷點均不得由參考片段直接推定。開發前無可執行正式畫面或已驗證應用。此處記錄可比較的候選及其前提。
