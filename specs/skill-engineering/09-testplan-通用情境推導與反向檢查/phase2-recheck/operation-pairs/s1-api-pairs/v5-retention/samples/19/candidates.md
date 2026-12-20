# 四子棋線上雙人對戰｜合併前情境候選

依 [testplan SOP](project/.agents/skills/testplan/SKILL.md) 執行至 Phase 2 步驟 5 的情境推導及公開邊界盤點。下列列號用來引用情境，尚未合併或選定測試案例、seam 或覆蓋主張。本文各代碼的路徑均相對於專案根 `project/`。

## 規格及能力依據

| 代碼 | 路徑及適用部位 |
| --- | --- |
| S | `specs/001-connect-four-online/spec.md`，US1–US3、FR-001–018、NFR-001、SC-001–005、Edge Cases、跨故事驗收與 Assumptions |
| P | `specs/001-connect-four-online/plan.md:52–71`，F1–F4、B1–B4、D1–D4、同步與定時評估的交易責任 |
| H | `specs/001-connect-four-online/contracts/openapi.yaml`，info.description（7–11 行）、paths（23–266 行）、components.schemas（279–399 行） |
| D | `specs/001-connect-four-online/data/data-model.dbml`，房鎖及提交（7 行）、成員與收據（59–92 行）、棋局（94–115 行）、在線時間（117–123 行）、訊息（125–137 行） |
| U | `specs/001-connect-four-online/ui/plan.md`，§2、§3.3–3.4、§4–5 |
| R | `specs/001-connect-four-online/research.md` §1–4 與 `specs/001-connect-four-online/techstack.md` |
| J | `reference/connect-four/backend/src/main/java/tw/connectfour/` 下的 `service/OnlineRoomService.java.txt`、`service/OnlinePresenceScheduler.java`、`domain/OnlineRoom.java.txt`、`persistence/OnlineRoomStore.java.txt`、`controller/OnlineRoomController.java.txt` |
| E | `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java` |

語意檢查的現有決定：

- H 11 行明訂達 30 秒的效果即生效，落子、同步、離開、發訊受到拘束。受影響請求回應前須完成並保存當時應有的結果，即使拒絕亦然。FR-005 所保留的棋盤及手數仍須斷言。H 落子條文另明定結果適用 FR-010，故未裁定房間可能在拒絕落子時形成逾時或作廢。先前已確認的終局維持原值。依據 S FR-005、FR-010、FR-016，H 11、128、165、187、219 行及 D。
- 5 秒含等於時視為暫離。30 秒含等於時喪失續期資格。滿 30 秒且另一人在線時裁定在線者勝，另一人仍在期限內但暫離時保持等待，兩人均到期作廢。仍具資格的玩家可透過同步返回，並依同步前資格與對手狀態決定結果。落子、離開、發訊不確認在線。合約未要求暫停快照的下一手欄位必須清空，保留原回合也可接受，對外須鎖住行棋。依據 S FR-008–011，H sync、leave、GameSnapshot，D3，U §4。
- 同 ID 同請求重播原回應狀態及收據，成功回應中的房間以讀取時為準，已離房例外為空。僅原憑證與同摘要可重播。操作遭拒與獨立裁定分別取證。多種拒絕條件同時成立而來源未定義碼的優先序時，分開驗證單條件；交錯案仍驗拒絕及可確定的副作用。依據 S FR-016、H info.description 與各路由，D1。
- GET 訊息的會籍規則及唯讀效果依 H listMessages。原身分到期可由 sync 讀等待或已確定裁定。以這個讀取權限測試到期狀態時，仍須把 sync 當成有評估能力的操作。對已終局才經過時間的房間，依終局和有效會籍規則安排操作，避免把僅經過 30 秒當作所有後續命令必然拒絕的依據。
- 參考資料提供 Java 宣告、唯讀摘錄及環境入口。授權接線、交易方法本體、排程控制及前端程式未獲執行證實。這些是可重現性限制。HTTP 以 H 為準，J 的回傳欄位或介面清單不補寫 H。

## 公開邊界索引

候選欄引用本表。表中的 store、service 及 domain 是既有介面責任下的公開候選，介面編號沿用 P。GUI、HTTP 與規劃中的訊息持久化入口須待實作；Java 宣告本身只證明可見的簽章。

| 候選 | 對照介面與公開操作 | 可觀察範圍、能力證據 |
| --- | --- | --- |
| UI1 | F1 模式選單、入房、準備、等候及補位 | U O1、O5。可觀察實際座位、狀態、提示及模式入口 |
| UI2 | F2 欄按鈕、兩盤、手數、行棋者、終局 | U O2、§4–5。可觀察新舊回應呈現、防舊盤、鎖盤；版本注入須待前端公開狀態入口或可控的 HTTP 回應到達順序 |
| UI3 | F3 離開確認、重整、斷線、前景同步、結果 | U O3、§4–5。重整和前景輪詢會觸發 sync；畫面表示結果但無法單獨證明由哪條請求提交 |
| UI4 | F4 發送、閱覽訊息 | U O4、§4–5。同房顯示者、次序與純文字；傳送會寫入，畫面更新可能經 sync |
| HTTP1 | B1 POST `/api/online/rooms`、`/api/online/rooms/join`、`/api/online/rooms/{roomId}/ready` | H createRoom、joinRoom、markReady。驗證 Bearer、傳輸、格式、收據及當前快照 |
| HTTP2 | B2 POST `/api/online/rooms/{roomId}/moves` | H playMove。行棋與裁定的目標入口，逾期時也是狀態的潛在改寫者 |
| HTTP3S | B3 POST `/api/online/rooms/{roomId}/sync` | H syncRoom。在線續期、返回及到期評估的目標入口。對其他命令可改寫狀態，包含過期玩家的 sync 評估 |
| HTTP3L | B3 POST `/api/online/rooms/{roomId}/leave` | H leaveRoom。釋位、認輸及到期評估的目標入口；仍具資格才能認輸，既有終局維持 |
| HTTP4W | B4 POST `/api/online/rooms/{roomId}/messages` | H sendMessage。訊息寫入及到期評估的目標入口，J 沒有相應的公開 service 或 store 宣告 |
| HTTP4R | B4 GET `/api/online/rooms/{roomId}/messages` | H listMessages。只讀有權會籍的訊息序列，讀取不更新棋局或在線時間；只能用來觀察訊息 |
| SV1 | B1 `OnlineRoomService.create`、`join`、`ready` | J、R §2–3，簽章接收 authorization。可作為業務候選，授權、交易及回傳效果仍須查證 |
| SV2 | B2 `OnlineRoomService.play` | J、R §3。接收同角色 authorization、操作 ID、棋局、手數及欄；可否保留到期裁定交易須查證 |
| SV3S | B3 `OnlineRoomService.sync` | J、R §3。接收 authorization 及房間，可能評估、續期及提交；完整建構和排除排程能力未證實 |
| SV3L | B3 `OnlineRoomService.leave` | J、R §3。接收 authorization、房與操作 ID，可作認輸或期限效果的業務候選 |
| ST1 | D1 `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`leave` | J、D1。帶 tokenHash 的資料命令候選；`createRoom`、`addMember` 可代表建房或席位保存的部分效果，公開簽章未含收據識別，僅能用於對應保存或建立前提 |
| ST2 | D1/D2/D3 `OnlineRoomStore.play` | J、D、P。簽章含 tokenHash、操作與請求摘要、棋局、手數、欄、時間；可能涵蓋資料交易。可用獨立連線建構，不足以證明命令確實執行、完成業務授權或提交 |
| ST3S | D1/D2/D3 `OnlineRoomStore.sync` | J、P、D3。以 tokenHash、房與 Clock 呼叫；可能涵蓋具資格返回、只評估過期及持久化。須查證等價與交易 |
| ST3L | D1/D2/D3 `OnlineRoomStore.leave` | J、D、P。以 tokenHash、操作與摘要、房及 Clock 呼叫；可能涵蓋等待釋位、認輸、到期裁定與必要提交 |
| ST3T | D2/D3 `OnlineRoomStore.assessRooms(Clock)` | J、P、R §3。無玩家發起的定時評估候選。P 要求提交狀態，J 只有命令宣告；與請求相同的裁定可比較，無法代替該請求的角色、資格檢查、拒絕或續期 |
| ST-R | D1/D2/D3 `OnlineRoomStore.members(roomId)`、`moves(gameId)`、`savedGame(roomId)` | J 有 SELECT 讀取摘錄。分別觀察有效席位/準備/lastSeenAt、手數/欄、棋局/先手/棋序/結果/勝方；savedGame 的交易包裝只提交讀取。缺少獨立唯讀的整房 `status`，不能以棋局尚無勝方推定已確認 `paused` |
| ST-D | D2 `OnlineRoomStore.createGame`、`addMove` | J、D2。公開保存命令。可驗證單局／同手持久化及資料準備，缺少原玩家操作識別與完整行棋責任 |
| DOM | B2/B3 `OnlineRoom.play`、`resign`、`finish`、`evaluate`、`checkIn`、`away`、`expired`、`snapshot` | J、R §3。可觀察領域計算及棋盤；`checkIn` 表示成員返回，`evaluate` 表示時間評估，`finish` 指定結果，`resign` 表示認輸，`snapshot` 讀取領域快照。由宣告無法證明彼此交易或持久化等價 |
| JOB | B3 online profile 定時接線，實際進入點是背景事件 | J 的 scheduler 類別與方法皆為套件可見，呼叫同套件 `rooms.assessRooms()`，未見後者為公開 service 方法的證據。以整合觀察排程效果，以 ST3T 作直接命令候選；不把套件入口列為公開 seam |
| CHAT-D | D4 規劃中的訊息保存及排序 | D4、P。無已知具名公開 store 讀寫方法；HTTP4W/R 候選能觀察提交及重啟結果的範圍。HTTP3S 可見訊息快照但有時間副作用 |

每一個可能受期限干擾的情境均需比較共同改寫者：HTTP2／SV2／ST2、HTTP3L／SV3L／ST3L、HTTP4W、HTTP3S／SV3S／ST3S、JOB／ST3T。只有同步可由原玩家確認返回及續期，另一方同步可能改變後續裁定的前提。落子、認輸及送訊可觸發應有的期限裁定，但只有各自的目標命令能驗證該請求回應前做對了事。域層 `evaluate` 等候選只比較各自可觀察的規則。受保護操作前的最後一次觀測若是 sync，要把它算成前提的一次寫入；受保護操作後首讀優先採 ST-R 或 HTTP4R 的適用欄位，再讀會觸發評估的快照。

## 共用可達前提與觀測記號

- **雙席**：獨立分頁／Bearer 代表小明 A、小華 B；小美 X、阿志 Y 為獨立訪客。以 HTTP1 取得房間 ID、房碼、原成員與開局 ID。每個新操作分配不同 UUID，同操作重送沿用；對新建房使用回傳的實際房碼、ID、座位及先手。用可控先手時預定 A 先手；瀏覽器驗收也可依實際回傳的先手代入。資料驗證各用隔離 MySQL，重啟候選保留同庫。
- **開局**：雙席各準備一次。有棋步時預設先下欄 1 一手，B 當前。需要 A 為當前時先下欄 1、2 兩手。設定時間前完成這些合法棋步，預設結果 `in_progress`。時間案使用 E 所示起點 `T0=2026-12-13T00:00:00Z`。T0 是 A 最後一次同步，B 也從 T0 起算，除非情境另列 B 的有效同步。有效同步的時間須在 B 自己未到期時。排程、頁面輪詢、同房其他寫入是否可隔離必須查證。
- **時間讀法**：5 秒與 30 秒均使用界前 1 微秒、等於、界後 1 微秒。先查實際 Clock 與 MySQL 精度，區分新門檻已生效與已保存的結果。若缺乏穩定時序，只留可觀察結果候選，歸因另待有排程控制或可獨立證實寫入者的能力。
- **保存讀法**：`members` 取得舊在線時間及公開席位資料，`savedGame`／`moves` 取得已提交的棋序、先手、結果及勝方，GET messages 取得已提交的訊息。適用時在目標請求回應後且其他寫入者介入前取樣。拒絕回應只有錯誤內容，不能由其推定沒有獨立狀態效應。
- **重疊類別**：各列的「先」表示能獨立確認先完成的處理順序。「重疊」指兩個已送達的請求／事件得到符合可達序列的結果。共同起跑、凍結業務時間或最終快照皆不足以證實特定處理順序。

## US1 房間、開局與落子

| 情境 | 依據 | 前提與操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- |
| A01 建房 | S US1-1、FR-001/015，H createRoom | 獨立 A 以小明建房 | 201，回傳單一有效席位、房碼、等候狀態及原收據。外部回應無憑證 | UI1、HTTP1、SV1、ST1；ST-R 席位 |
| A02 房碼加入 | S US1-1、FR-001/002，H joinRoom | 房有 A，B 以小華及實際房碼加入 | 201，原房同碼，不同席；雙頁各辨識本人 | UI1、HTTP1、SV1、ST1；ST-R |
| A03 無效輸入與憑證 | H createRoom/joinRoom，U §5 | 固定其餘有效，暱稱空白建房、加入；房碼空白加入；缺無效 Bearer 對建房及加入各發一次 | 合約各自 400 或 401，房界面相關提示、既有有效席位不變 | UI1、HTTP1、SV1；ST1 不驗 Bearer 傳輸；ST-R |
| A04 不存在碼 | S US1-2、FR-002，H joinRoom | X 使用未發過且格式合法的碼 | 404 ROOM_NOT_FOUND，無身分或席位產生 | UI1、HTTP1、SV1、ST1 |
| A05 房滿／不可加入 | S US1-2、FR-002/011，H joinRoom | A/B 雙席等候，X 嘗試加入；另在對局中／已結束時加入 | 等候滿房 409 ROOM_FULL；不可加入狀態仍拒絕且不給舊席。單獨符合不可加入條件時核對 ROOM_UNAVAILABLE | UI1、HTTP1、SV1、ST1；ST-R |
| A06 同憑證新操作 | H joinRoom | A 有原席，在有空位的同房用同憑證及新 UUID 加入 | 409 ALREADY_JOINED，仍一席 | HTTP1、SV1、ST1；ST-R |
| A07 末席競爭 | S FR-002/016、跨故事-2，D1 | 只剩一席，B 和 X 皆合法，分別先完成及重疊提交 | 最多一人獲末席，另一人滿房拒絕；有效席恰兩席 | UI1、HTTP1、SV1、ST1；ST-R |
| A08 等候中各自準備 | S US1-3、FR-003，H markReady | 雙席，第一人準備，交換順序各做一次 | 只有送出者準備，仍等候，無棋局 | UI1、HTTP1、SV1、ST1；ST-R |
| A09 準備會合 | S US1-3、FR-003/016，H markReady，D2 | 雙席各準備；A 先、B 先、重疊；可控先手分別落在兩種合法座位 | 雙方相同開局 ID、空 6×7、零手、同一先手，只建一局 | UI1/UI2、HTTP1、SV1、ST1；ST-R，ST-D 僅保存 |
| A10 準備重送 | S US1-3、FR-003/016，H markReady | A 首次準備重送；雙方開局後用同 ID 或新 ID 再準備，先下一手再重送 | 同 ID 原收據；後續準備均無第二局，不清掉已落棋步 | UI1、HTTP1、SV1、ST1；ST-R |
| A11 等候釋位與補位 | S US1-7、FR-007，H leaveRoom | 兩席等候 A 已準備，未準備的 B 先離開；另以 A 離開、B 留下做一次。X 加入空席 | 房碼不變，原留席及新席各未準備，X 不接管舊身分；舊憑證失去操作資格 | UI1/UI3、HTTP3L、SV3L、ST3L；補位 HTTP1/SV1/ST1；ST-R |
| A12 等候最後一人離開 | S US1-7、FR-002/007，H leaveRoom/joinRoom | 單席 A 先離開，再讓 X 用舊碼加入；另比較 X 加入先完成及兩者重疊 | 關房先完成時 404，沒有有效席。加入先完成時 X 留房且準備清除；無幽靈席 | UI1/UI3、HTTP3L、SV3L、ST3L、HTTP1/SV1/ST1；ST-R |
| A13 準備和離開競合 | S FR-003/007/008/016，H ready/leave | A 已準備，B 準備可開局，A 可以合法離開，分別排 A 先與 B 先及重疊 | 離開先則等候且清準備；準備先則一局，後續離開判認輸；結果及席位同相應序列 | HTTP1/SV1/ST1、HTTP3L/SV3L/ST3L、UI1/UI3；ST-R |
| A14 合法重力及換手 | S US1-4/5、FR-004/005，H playMove | A 先手，A/B 依序投欄 1，另把合法邊界欄取 7 | 列由下起 1、2，兩手手數／顏色正確，輪替且雙盤一致；非當前玩家欄停用 | UI2、HTTP2、SV2、ST2、DOM play；ST-R、HTTP3S 可同步 |
| A15 舊狀態與串房 | S US1-4、FR-004，H revision，U §3.4/5 | 同房版本 9 先到、8 後到；再送其他房較新版本；在確認落子期間交錯頁面更新 | 最新同房棋盤、手數、回合不回退，等確認時保留已知盤並停用輸入 | UI2/UI3；可控 HTTP 回應送達，前端公開狀態入口待證 |
| A16 非法棋手 | S US1-5、FR-005，H playMove | 雙方在線，非當前成員以正確棋局、手數和合法欄落子；另以房外 X、無 Bearer 各送同值 | 409 WRONG_TURN；房外 403 ROOM_FORBIDDEN；無憑證 401。棋盤、手數和結果不變 | UI2、HTTP2、SV2、ST2、DOM play 僅回合；ST-R |
| A17 棋局識別與手數 | S US1-5、FR-005，H playMove | 固定有權當前棋手，分別代入有效但別房的 gameId、舊手數、新於應有手數的值；其餘合法 | 409 STALE_TURN，原盤、手數和結果不變 | HTTP2、SV2、ST2；DOM play 涵蓋手數；ST-R |
| A18 欄位與容量 | S US1-5、FR-005，H PlayMove | 當前成員對欄 0、8 各送一次；另以欄 3 六次交替堆滿，驗第六顆合法後第七次仍選欄 3 | 越界拒絕 400 INVALID_COLUMN；滿欄 409 COLUMN_FULL；拒絕不改盤，UI 停用滿欄 | UI2、HTTP2、SV2、ST2、DOM play；ST-R |
| A19 狀態拒絕 | S US1-5、FR-005/006，H playMove | 未開局送格式合法命令；另一房七手已終局，再送形式合法的下一手 | 分別 GAME_UNAVAILABLE、GAME_FINISHED，拒絕不追加棋步，終局原結果不變 | UI2、HTTP2、SV2、ST2、DOM play；ST-R |
| A20 同一手的重送與競爭 | S FR-005/016、SC-003，H playMove | 合法當前成員同時送兩次同 UUID 同手；另做不同 UUID 同手同欄及同手異欄；另在首次確認回應遺失後重送 | 同操作同原棋步收據，只增一顆、換手一次。不同操作最多一個確認，另一個拒絕，勝出欄符合先提交者 | UI2、HTTP2、SV2、ST2；ST-D 只檢查同手保存；ST-R |
| A21 七手直連四 | S US1 Independent Test、US1-6、FR-006、SC-001 | 兩個獨立頁面建房加入、各準備，先手從欄 1 起，依序 1,2,1,2,1,2,1 | 只一局；每一手雙方顯示同盤及同回合；第七手先手直連四勝，兩頁鎖盤 | UI1/UI2、HTTP1、HTTP2、HTTP3S、SV1/SV2/ST1/ST2/DOM；ST-R |
| A22 橫與斜連四 | S FR-006，H playMove | 從空盤分別依欄序橫 `1,1,2,2,3,3,4`；斜一 `3,6,5,7,5,3,4,6,6,7,7,4,7`；斜二 `4,1,4,4,7,5,4,5,5,6,6` | 各序列只在最後一步連四，皆先手勝，雙席看到結果，無下一手 | UI2、HTTP2、SV2、ST2、DOM play；ST-R、HTTP3S |
| A23 滿盤無連四 | S US1-6、FR-006，H playMove | 初始空盤依欄序 `6,4,3,6,5,4,2,1,1,1,3,2,2,5,1,1,6,7,2,1,5,4,3,3,4,6,2,2,3,3,7,6,5,4,6,5,7,7,4,5,7,7` | 第 41 手仍進行中，第 42 手滿盤和局、無勝方、鎖盤 | UI2、HTTP2、SV2、ST2、DOM play；ST-R、HTTP3S |
| A24 滿盤且連四 | S FR-006，H playMove | 初始空盤依欄序 `1,4,4,6,7,2,2,7,7,1,3,5,5,7,6,6,5,2,7,4,1,7,5,3,2,5,1,1,5,4,4,4,1,3,3,3,2,6,3,2,6,6` | 第 42 手同時滿盤及連四，後手勝、結果 connect_four、鎖盤 | UI2、HTTP2、SV2、ST2、DOM play；ST-R |
| A25 既有遊戲與線上呈現 | S US1-8、FR-017/018，U §2/3.3/4 | 各從模式選單進同機雙人、人機、線上；本機模式各操作合法欄 | 同機紅黃輪流；人機顯示電腦席並走棋、思考期間鎖輸入；線上深藍 #0B1630、紅 #F76472／黃 #FFD15C、系統 sans-serif | UI1/UI2，原模式細節僅有 R §1 與 U，公開前端程式待實作 |
| A26 同步延遲 | S US1-4、NFR-001、SC-002，R §2/4 | 本機兩頁同時前景且無額外網路延遲，雙方各確認一手、各從本人確認時計對手畫面 | 每個已量測的對手所見新棋子及回合從確認起 ≤2 秒 | UI2、HTTP2、HTTP3S；瀏覽器與真後端整合 |

## US2 暫離、認輸、續局與逾時

時間案指定有效成員且用合法 Bearer、目標房、操作 UUID 及適當棋局／手數。特別是被保護的落子，發起人必須是當前棋手，欄 2 或欄 3 有空位。以 1 手或 2 手前提對換可行棋者。發訊固定合法字串「我還在」，留在原席的觀測者可 GET，以及先讀不會改寫結果的資料邊界。

| 情境 | 依據 | 前提與操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- |
| B01 在線認輸 | S US2-1、FR-008/016，H leaveRoom | 對局進行且雙方在線。當前棋手離開；另由非當前棋手離開 | 兩種皆為對手勝、resignation、棋步維持、鎖盤。重送同離開收據、room 為 null | UI3、HTTP3L、SV3L、ST3L、DOM resign；ST-R、之後 HTTP3S |
| B02 暫離者仍具資格時認輸 | S FR-008–010，H leaveRoom | A 最後在線 T0、B 於 T0+3s 同步。T0+5s、5s+1us 或 30s−1us，A 暫離且未過期。若取近 30 秒值，先將 B 於 T0+26s 同步。A 主動離開 | A 認輸，B 勝，保留盤面；離開不把 A 當成返回。ST-R 的有效席讀可能已無 A，因此不能以該讀取證 A 離開前後的在線值 | UI3、HTTP3L、SV3L、ST3L、DOM resign；ST-R |
| B03 在線者向暫離對手認輸 | S FR-008–010，H leaveRoom | 同前提但由仍在線的 B 離開，A 暫離且未過期 | B 認輸，勝方 A，不須等待 A 返回；盤面不變 | UI3、HTTP3L、SV3L、ST3L、DOM resign；ST-R |
| B04 5 秒前、恰好、之後行棋 | S US2-2、FR-009，H playMove/sync | 已有一手且 B 當前，B 最終在線時間 T0+3s。各在 T0+4.999999s、5s、5.000001s 由 B 下欄 2 | 第一個可落子；後兩個拒絕 GAME_PAUSED，棋步及未裁定結果維持，UI 顯示「等待重連」。B 的在線時間未被落子續期 | UI2/UI3、HTTP2、SV2、ST2、DOM away/evaluate 作規則候選；ST-R。HTTP3S、JOB/ST3T 可先觸發暫停 |
| B05 5 秒時暫離者落子 | S FR-009/010，H playMove | 已有兩手、A 當前；A 自 T0 未同步、B 在線。分別在 5 秒等於／之後嘗試合法落子 | 拒絕且不把 A 恢復在線，不增棋步；獨立讀 A 的最後在線仍 T0 | HTTP2、SV2、ST2、DOM away/evaluate；ST-R。HTTP3S 可修復這個前提 |
| B06 5 秒才首次看見暫停 | S US2-2、FR-009，H syncRoom，P B3 | 保持 A 不同步，B 在線。各在 5 秒界前、恰好、界後由 B 首次同步；另保持無請求讓定時處理 | 界前可行棋，恰好及界後顯示暫停和 A 暫離、無新棋步；B 同步可更新自己。定時評估只改應有狀態，A/B 都不續期 | UI3、HTTP3S/SV3S/ST3S、JOB/ST3T、DOM away/evaluate；ST-R 只觀察棋步及在線值 |
| B07 兩席皆暫離，依序返回 | S FR-009/010，H syncRoom | 兩人 T0 同步後都斷開。T0+6s A 用原憑證 sync，T0+7s B 用原憑證 sync；另對換返回順序 | 首位返回自己在線，另一席仍暫離，盤保留且仍等待。第二個有效返回後恢復原盤、原行棋者；原兩席各更新自己的時間 | UI3、HTTP3S、SV3S、ST3S、DOM checkIn/evaluate；ST-R |
| B08 原分頁重整與 30 秒界前返回 | S US2-3、FR-010/011/015、SC-004，H syncRoom | 已有一手，B 於 T0+26s 同步，A 的原分頁暫離後在 T0+29.999999s 用原憑證返回；另用 X 持房碼嘗試 join 或 sync | A 保留原房、座位、棋局及已確認的一手、B 回合，原身分恢復；X 無權取舊席。A 的有效期限從此次有效同步續期 | UI3/UI1、HTTP3S、SV3S、ST3S、DOM checkIn；HTTP1/SV1/ST1 為房碼反例；ST-R |
| B09 重啟及原期限 | S US2-3/4、FR-010/011/015、SC-004，H syncRoom，D，E | 同 DB 停止再啟 HTTP。A 最後在線 T0，已有已確認棋步/訊息，B 於 T0+26s 同步。A 分別在 T0+29.999999s、30s、30.000001s 始以原身分回來 | 界前恢復舊座位、棋序、回合及訊息；等於或超過不能續期，B 勝，舊棋步與訊息可讀。重啟不重設最後在線；另用已確認終局驗重啟後結果仍相同 | UI3/UI4、HTTP3S、HTTP4R、ST-R；重啟的 JOB 也可能在首讀前裁定 |
| B10 A 到期同步，B 在線 | S US2-4、FR-010，H 11/165 行，D3 | A 最後 T0，B 最後 T0+26s。A 於 T0+30s 及 30.000001s 首次送 sync。另先由 B 發 sync，在兩案分別取首讀 | A 仍是原身分但到期、canAct=false、最後在線仍 T0。B 在線所以逾時勝且已保存，盤/手數不變；主動同步的 B 仍可續期 | UI3、HTTP3S、SV3S、ST3S、DOM checkIn/evaluate/expired；ST-R。JOB/其他寫入可能先保存同一 timeout |
| B11 A 到期、B 在 5 秒線兩側 | S FR-009/010、H syncRoom，D3 | 固定 A 的年齡 30 秒，令 B 的上次同步在 T0+25s+1us、25s、25s−1us，無 B 返回；先由 A sync，比較背景評估 | B 年齡在 5 秒前則 B 逾時勝；恰好及之後 B 暫離但還可返回，保持等待無勝方；A 不續期 | HTTP3S/SV3S/ST3S、JOB/ST3T、DOM away/expired/evaluate；ST-R 可區分是否提交裁定，暫停由快照觀察 |
| B12 A 到期，B 暫離未到期 | S US2-4、FR-010，H syncRoom | A 最後 T0，B 最後 T0+10s。A 在 T0+30s／30s+1us sync，B 不返回。A 再 sync | A 過期不續期，B 仍在期限內，持續等待，無勝方，舊盤與兩時間不變；反覆 A sync 不拖延 B 的期限 | UI3、HTTP3S、SV3S、ST3S、DOM checkIn/evaluate；ST-R |
| B13 A 到期後 B 有效返回 | S US2-4、FR-010，H syncRoom | A 最後 T0，B 最後 T0+10s；在 T0+30s 先評估等待，B 在 T0+30s+1us 或 T0+39.999999s 以原身分返回；另 B 的 sync 作為 A 到期以來第一個請求 | B 單次合法返回即產生已保存 timeout、B 勝；棋步不變。A 之後的同步不能延長期限或改判 | UI3、HTTP3S、SV3S、ST3S、DOM checkIn/evaluate；ST-R。其他評估者只有在 B 已在線或返回先處理時才會得相同勝方 |
| B14 B 到期及雙方同時到期 | S US2-4、FR-010，H 11/165，P B3 | A 最後 T0、B 最後 T0+10s。在 T0+39.999999s 保持無返回；於 40s、40s+1us 分別用 A 或 B sync、或只定時評估。另 A/B 均 T0 最後在線，在 30s 比較兩個原角色 | B 界前無返回仍等待；界線起作廢，無勝方、不續期、保存舊盤。原身分到期同步只取得等待／作廢，作廢後重複同步不改判 | UI3、HTTP3S/SV3S/ST3S、JOB/ST3T、DOM checkIn/evaluate/expired；ST-R |
| B15 自己剛到期仍是棋手 | S FR-005/010，H 11/128、playMove | A 當前且 A 最後 T0，B 最後 T0+26s。A 在 29.999999s、30s、30s+1us 送同樣合法棋局/手數/欄的新落子 | 界前 A 暫離，拒絕暫停且不得續期；界線起拒絕過期操作，回應前保存 timeout、B 勝。三個分支棋步不增加，A 時間仍 T0 | HTTP2、SV2、ST2；ST-R 首讀期界結果及在線值。HTTP3S、JOB/ST3T、HTTP3L、HTTP4W 均可先寫同一 timeout |
| B16 對手到期，當前棋手仍在線 | S FR-005/009/010，H 11/128、playMove | B 當前且 B 最後 T0+26s，A 最後 T0。B 在 29.999999s、30s、30s+1us 送合法落子 | 界前暫停，界線起 B 的落子被拒且回應前保存 B 逾時勝，不能多下一手；A/B 時間不因落子更新 | HTTP2、SV2、ST2；ST-R。共用改寫者同 B15，須保持發起者及當前回合角色 |
| B17 到期者與仍可重連者的落子 | S FR-005/009/010，H 11/128 | A 到期、B 最後 T0+10s 暫離但未到期，現在 T0+30s。分別讓有合法下一手的 A 或 B 發出落子；再以 T0+40s 雙方到期、各自為當前者重做 | 第一組皆拒絕，仍等待、無勝方、兩時間及棋步不變。第二組拒絕且回應前保存作廢，無勝方 | HTTP2、SV2、ST2、DOM evaluate 只規則；ST-R。共用改寫者同 B15 |
| B18 自己到期離開 | S FR-008/010，H 11/187、leaveRoom | A 最後 T0，B 最後 T0+26s，A 在 29.999999s、30s、30s+1us 離開；另令 B 最後 T0+10s 分別在 A 到期與兩人到期離開 | 界前具資格的 A 判認輸；界線起 A 無資格，B 在線時回應前保存 B 逾時勝而非認輸；B 暫離未到期時等待，兩人到期則保存作廢。拒絕分支不釋 A 的有效席或續期，不改盤 | UI3、HTTP3L、SV3L、ST3L、DOM resign/evaluate 分別只覆蓋規則；ST-R。共用改寫者同 B15 |
| B19 對手到期，具資格者離開 | S FR-008/010/016，H 11/187、leaveRoom | B 在線至 T0+26s，A 最後 T0。B 在 29.999999s、30s、30s+1us 離開；另用 B 最後 T0+10s 且 30s 時仍具資格但暫離作對照 | 界前 B 認輸、A 勝；B 在線且 A 已到期時應有逾時結果先成立，B 勝，離開不能改判為 A 勝。B 仍暫離時不算返回，未曾形成逾時勝方；具資格的 B 可認輸。盤面均維持 | UI3、HTTP3L、SV3L、ST3L；ST-R。HTTP3S 或 JOB 可能先判；DOM resign/evaluate 只覆蓋規則 |
| B20 自己到期發訊 | S FR-010/012/013/016，H 11/219、sendMessage | A 最後 T0，B 最後 T0+26s，A 於 29.999999s、30s、30s+1us 發新訊息；另 B 最後 T0+10s，在 A 到期、雙方到期分別送 | 界前原席可送且不續期；界線起拒絕 A，B 在線保存 B 逾時勝，B 暫離未到期仍等待，雙方到期保存作廢；拒絕不增訊息、不續期、不添棋步 | UI4、HTTP4W；ST-R 先讀棋局與在線時間、HTTP4R 讀訊息。CHAT-D 待證；HTTP2、HTTP3L、HTTP3S、JOB/ST3T 可先裁定 |
| B21 對手到期，具資格者發訊 | S FR-010/012–016，H 11/219、sendMessage | B 在線至 T0+26s，A 最後 T0；B 在 29.999999s、30s、30s+1us 發新訊息。另 B 最後 T0+10s 在 30s 暫離但未到期時發同一內容 | B 界前合格訊息只新增一次；界線起 B 在線須先確定並保存 B 逾時勝，仍具會籍可聊天；B 暫離仍具資格時，發訊不算返回，不會使 B 因 A 到期而獲勝。所有分支均保留舊棋步及兩人的最後在線 | UI4、HTTP4W、HTTP4R、ST-R；CHAT-D 待證。共用改寫者同 B20 |
| B22 命令與有效返回的先後 | S FR-008–010/016，H 11 及 playMove/leaveRoom/sendMessage/syncRoom | A 已到期、B 暫離且未滿 30 秒。依次讓 B 對同一房的合法落子、離開、發訊各自與 B 的有效 sync 排兩種先後及重疊。落子固定 B 為當前 | B sync 先完成則 B 已逾時勝，落子不能增加棋步、離開不改判、發訊仍按會籍。落子／發訊先時 B 未被當作返回，等待維持，隨後 sync 才可能決勝；離開先時 B 認輸、有效席釋出，後續 sync 不得恢復。第一次有效讀需區分兩個時點 | HTTP2/SV2/ST2、HTTP3L/SV3L/ST3L、HTTP4W、HTTP3S/SV3S/ST3S；ST-R/HTTP4R。其他角色 sync、JOB/ST3T 是競爭評估者 |
| B23 有效返回與最後期限的先後 | S US2-4、FR-010/016，H 11/165，P B3 | 固定 A 已到期，B 自 T0+10s 尚未返回。在 B 的 30 秒邊界以 B 的 sync 與 JOB 共同競爭。比較 B 在 39.999999s 成功處理、及首個 B 處理達 40s 的可達序列 | 界前返回 B 可先保存逾時勝且後續定時評估不可改判；界線已生效時 B 不續期，兩人作廢。排程先後只在合乎各自時間條件時有意義 | HTTP3S/SV3S/ST3S、JOB/ST3T、DOM checkIn/evaluate、ST-R；UI3 另證實顯示 |
| B24 一方仍在線與獨立背景裁定 | P B3，S FR-009/010/015/016，J scheduler | 不送同步、離開、落子或發訊，在 A 年齡 30s、B 年齡 4s 讓定時評估發生；另保持 B 暫離未到期，再令 B 達 30s，評估兩次 | 第一房已保存 timeout、B 勝；第二房先等待、後保存 void；兩人時間不更新、已終局只確認一次。只讀後再接 UI／HTTP 觀察結果 | JOB/ST3T、DOM evaluate；ST-R 是提交證據，HTTP3S 需置於首讀之後 |
| B25 期限命令與定時評估重疊 | S FR-010/016，H 11，P B3 | 依 B10–B24 各自的發起者與前提，分別讓目標請求先處理、定時先處理或兩個事件重疊；另讓同房其他受期限約束請求在首讀前到達 | 固定事件條件時提交狀態一致且唯一。目標命令先時必須單靠該命令就能在回應前完成其應有部分。定時先時請求不能覆蓋終局；只觀察終局相同無法證明歸因 | 逐列比較 HTTP/SV/ST 命令、HTTP4W、JOB/ST3T、DOM 局部規則，ST-R/HTTP4R 首讀。無已知公開排程停用或提交屏障 |
| B26 終局與其他終止操作競合 | S FR-006/008/010/016，H playMove/leaveRoom，D2 | 雙方在線且輪到先手可下第七手直連四；合法離開與勝手比較兩種先後及重疊。另比較已確認勝局或認輸後向前推時間與再次同步、離開、行棋或發訊 | 先提交的終局只確認一次；終局後保留其勝方、理由和已確認棋步，後至行棋拒絕，聊天依會籍，離開只作會籍效果 | HTTP2/SV2/ST2、HTTP3L/SV3L/ST3L、HTTP3S/SV3S/ST3S、HTTP4W、JOB/ST3T、DOM play/resign/finish；ST-R |
| B27 受期限約束命令重送 | S FR-010/016，H 7–11、各命令、Receipt | 先確認一手、訊息，保留原 UUID；再從有權但受期限影響的原身分，於適用時間重送。另重送已確認認輸的離開；A 的過期落子／離開／發訊拒絕同請求再重送 | 原收據及原 HTTP 狀態保持，無第二顆棋、訊息或認輸。仍受時限影響的房間應在回應前保存當時應有結果；已離房重送 room 為 null。拒絕重送同樣不得延長時間或覆寫裁定 | 全部相應 HTTP/SV/ST 命令，HTTP4R、ST-R，JOB/ST3T 比較先到與未到 |
| B28 評估交易失敗後重試 | P 71 行、D 7/117–123 行，S FR-010/015/016 | 對逾時或作廢的評估，在時間已生效且原狀態未裁定時若能安排單一房間的資料存取失敗，先觀察回滾，連線恢復後分別由 sync 或定時入口重試 | 不留下部分結果，不改原在線時間、不增棋步；重試依原時間完成一次應有裁定。故障注入控制及首次讀的可達性待證 | HTTP3S/SV3S/ST3S 或 JOB/ST3T；ST-R，MySQL 隔離環境及公開連線來源 |

## US3 訊息與跨故事收據

| 情境 | 依據 | 前提與操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- |
| C01 兩席交換並重整 | S US3 Independent Test、US3-1、FR-012/015、SC-004/005 | 已有一手，A 送「你好」，B 送「輪到你」，A 原分頁重整；X 嘗試讀取 | 兩頁訊息順序 1、2，暱稱小明、小華，內容原樣，重整不遺失；雙盤與行棋者如前；X 看見 0 則 | UI4/UI3、HTTP4W/R、HTTP3S、CHAT-D；ST-R |
| C02 可聊天狀態 | S FR-012、Assumptions，H sendMessage/listMessages | 等候房、對局、暫停但具資格及終局保有會籍時，原成員各送一則 | 各狀態照會籍讀寫成功；不開局、不落子、不改已確定結果；不變更最後在線。到期交叉情境見 B20–21 | UI4、HTTP4W/R、CHAT-D；ST-R；HTTP3S 是可見狀態候選 |
| C03 房外與舊資格 | S US3-2、FR-011/013/016、SC-005，H listMessages/sendMessage | 已有訊息，X 持房碼或別房有效 Bearer，分別 GET/POST；無憑證另測；另取已主動離房身分，嘗試讀與寫 | 房外或無會籍拒絕，無憑證 401；不揭露訊息、既有序列無增。到期原身分與主動離房分開處理 | UI4、HTTP4R/W、CHAT-D，HTTP3S 是另一有權讀取快照的入口但會評估在線 |
| C04 字數與純空白 | S US3-2、FR-013、Assumptions，H SendMessage | 原席送空字串、兩空格、單字「好」、「好」重複 99/100/101 次；另以一個非 BMP 字元重複 100/101 次測碼位；保留舊訊息 | 空白及超長拒絕，空字串按格式／內容規定拒絕；101 碼位拒絕。1、99、100 合法，100 個非 BMP 字元合法；序列只因合法訊息增加 | UI4、HTTP4W/R、CHAT-D；UI 文案依 U §5 |
| C05 純文字 | S US3-3、FR-014、H sendMessage，U §5 | A 送 `<b>將軍</b>` | B 看見原字串，未渲染標記；公開訊息欄值相同 | UI4、HTTP4W/R、CHAT-D；HTTP3S 可觀察訊息快照 |
| C06 訊息順序、重送與競合 | S FR-012/015/016，H info.description/sendMessage，D4 | A 首次送訊息回應丟失後重送；同一請求重疊重送；A/B 各合法送一則，交換先後並重疊 | 同操作只一筆、原 sequenceNumber；不同操作各一筆、順序依已提交序號，同房兩頁及重啟後的順序一致 | UI4、HTTP4W/R、CHAT-D、HTTP3S；ST-R 可讀棋步不變 |
| C07 訊息與其他操作的交錯 | S FR-012/015/016，H 11/219，D 7/136 | 保持在線，原席發訊與合法落子比較先後、重疊；另發訊與本人離房比較先後、重疊 | 與落子交錯各提交一次，聊天本身不改棋盤或回合；離開先則發訊失去權限，發訊先則原訊息保留且離開後不得再次寫入 | HTTP4W/R、HTTP2/SV2/ST2、HTTP3L/SV3L/ST3L、UI2/UI3/UI4；ST-R |
| C08 同操作的跨命令重送 | S FR-016、跨故事-2，H 7–9、D1 | 建房、加入、準備、落子、離開、訊息分別以相同原憑證、UUID 和輸入重送；各取重疊重送和成功後回應遺失再送，另跨重啟重送 | 原操作 HTTP 狀態及收據；各只一次效果。當前快照隨房間變更，原收據不變；已離房回 null 快照 | 相應 UI、HTTP1/2/3L/4W、SV1/2/3L、ST1/2/3L、CHAT-D；ST-R、HTTP4R |
| C09 操作識別衝突 | S FR-016，H 9 行、D1 | 同一憑證及 UUID 分別改動作、改房、改輸入，如把落子第 2 欄改第 3 欄；同一收據鍵在跨房或初次准入競爭；其他各條件有效 | OPERATION_CONFLICT，只有初次成功提交的請求保留原收據及效果，失去競爭一方不留下部分席位／棋步／訊息 | 相應 HTTP1/2/3L/4W、SV1/2/3L、ST1/2/3L、CHAT-D；ST-R/HTTP4R |
| C10 授權在回放之前 | S FR-011/013/016、跨故事-2，H 9 行、D1 | X 使用與 A 同操作 UUID，以 X 的憑證送 A 的受保護準備、落子、離開、發訊；同時讓 A 送合法請求。另試錯房原身分 | X 不獲原收據或房內資料，A 的合法操作正常至多一次，原席、盤、訊息沒有未授權的效果 | HTTP1/2/3L/4W、SV1/2/3L、ST1/2/3L、UI 只證實可見拒絕；ST-R/HTTP4R |
| C11 已確認全房跨重啟讀回 | S FR-015、跨故事-1、SC-004，H syncRoom/listMessages，D1–D4 | 保存席位、已落欄序、終局、雙方訊息；同一資料庫重啟後由兩原憑證返回 | 原房及座位、棋步與手數、結果／勝方、訊息與順序一致。只讀證據先於會評估的同步 | UI3/UI4、HTTP3S、HTTP4R、ST-R，CHAT-D |
| C12 多步提交中斷 | P 71 行、D 7/91/136 行，S FR-015/016 | 以公開命令執行落子、發訊、准入或裁定，各考慮提交前資料存取失敗，以及已提交但回應遺失；使用同 UUID 重送適用命令 | 提交前失敗無半筆業務結果或成功收據，重試能確認一次；提交後失去回應仍從原收據重播，首讀判別原提交與重試 | 相應 HTTP/SV/ST、CHAT-D，ST-R/HTTP4R；已知環境尚無相應的公開失敗時點控制證據 |

## 能力限制

- E 中 `startHttp()` 以 online profile 啟動並註冊 Clock、先手，容器連線可獨立提供。J 的背景評估以 1000ms 固定延遲宣告。測試鐘和啟動宣告不能證明排程何時執行、先用哪個鐘，或如何暫停排程。對 B10–B28，若要斷言「目標請求回應前已自行保存」，需安排首讀前排除背景、其他寫入請求、另一頁輪詢，或取得能獨立確證寫入者及順序的證據。
- Store 透過獨立連線構造候選可與 HTTP context 分開，但提供的摘錄沒有資料庫遷移獨立啟用、命令本體或完整授權接線的證據。直接命令所見的保存、領域狀態或部分效果，各自保留驗證範圍；HTTP 與 UI 仍是原角色、傳輸、完整接線及對外呈現的候選。
- B06、B11–B12 的等待狀態缺乏已知獨立唯讀整房狀態。可獨立觀察棋步、裁定及在線時間，待有公開唯讀房間狀態或可證明寫入者的能力才能歸因等待已由指定入口保存。聊天有 GET 訊息的唯讀能力，仍欠缺具名的 D4 寫入宣告。Java service 的公開入口清單也沒有聊天寫入方法。
