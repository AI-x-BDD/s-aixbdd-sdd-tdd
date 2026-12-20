# 四子棋線上雙人對戰測試情境候選

Phase 2 步驟 5 的合併前快照。各列保留獨立的輸入、角色、事件順序或可觀察結果，供後續比較。下列入口與控制能力是規劃或參考宣告，需待實作與接線後驗證。

## 依據

| 簡稱 | 專案文件 |
| --- | --- |
| 規格 | [spec.md](project/specs/001-connect-four-online/spec.md)，US1～US3、FR-001～018、NFR-001、SC-001～005、跨故事驗收與 Assumptions |
| 介面盤點 | [plan.md](project/specs/001-connect-four-online/plan.md#系統介面盤點)，F1～F4、B1～B4、D1～D4，以及 B3 定時評估與回滾 |
| HTTP | [openapi.yaml](project/specs/001-connect-four-online/contracts/openapi.yaml#L6)，包含回覆前保存到期狀態、快照與收據的差異 |
| 持久化 | [data-model.dbml](project/specs/001-connect-four-online/data/data-model.dbml)，房鎖、收據原子提交、讀回與終態約束 |
| 畫面 | [ui/plan.md](project/specs/001-connect-four-online/ui/plan.md)，§2～5 |
| 能力 | [research.md](project/specs/001-connect-four-online/research.md#L18) §2～4、[techstack.md](project/specs/001-connect-four-online/techstack.md)，以及下列參考宣告 |

## 候選公開邊界

HTTP 表內的尾碼接在 `/api/online/rooms` 後，`R` 為建房回傳的房間 ID。各列的公開邊界欄可引用本節。Store 的 `now` 取同一測試時間，`tokenHash` 對應原角色的憑證，識別與請求摘要按原請求傳入。

| 介面 | 執行目標效果的公開候選 | 觀測與能力限制 |
| --- | --- | --- |
| F1、B1、D1 | F1 選模式、建房、加入、準備。HTTP `POST /`、`POST /join`、`POST /R/ready`。Service `create`、`join`、`ready`。Store `registerRoom`、`joinRoom`、`ready`。 | `createRoom`、`addMember`、`createGame` 可分別建立底層狀態，公開參數缺少對應的操作收據或準備流程。Store `members(R)` 可讀有效座位、準備及最後在線，`savedGame(R)` 可讀已保存局。 |
| F2、B2、D2 | F2 按欄。HTTP `POST /R/moves`。Service `play`。Store `play`。Domain `OnlineRoom.play` 可驗行棋、重力、輪替與終局規則。 | Store `addMove` 是可寫入棋步的較小邊界，沒有同一授權、裁定或收據效果。`moves(G)`、`savedGame(R)` 可讀已保存的棋步與結果。Domain `snapshot()` 讀記憶體狀態。F2 的畫面同步與防倒退另走 UI，前端公開狀態函式名稱未提供。 |
| F3、B3、D1、D2、D3 | F3 原分頁重整／前景同步、「離開房間」及認輸確認。HTTP `POST /R/sync`、`POST /R/leave`。Service `sync`、`leave`。Store `sync(R, tokenHash, Clock)`、`leave(R, tokenHash, operationId, requestHash, Clock)`。 | `sync` 可評估、裁定、保存及續期。Domain `checkIn` 可比對原身分返回的規則，但無 Bearer、交易與持久化證據。Domain `resign`、`finish` 可改寫記憶體結果，不能代替離房及其收據。 |
| B3、D2、D3 | Store `assessRooms(Clock)` 是定時評估的公開交易候選。Domain `evaluate(firstSeen, secondSeen, now)` 及 `away`、`expired` 可驗時間及裁定規則。 | 排程參考在 `online` profile 每 1000 ms 固定延遲呼叫 `rooms.assessRooms()`，屬可另外裁定的寫入者，排程 callback 為 package-private。Service 摘錄未證實 `assessRooms()` 的公開性。評估沒有玩家請求的角色、授權或續期效果。 |
| F4、B4、D4 | F4 輸入並送出／閱讀。HTTP `POST /R/messages` 送出，`GET /R/messages` 讀取。 | GET 合約只讀訊息。未找到聊天對應的公開 Service、Domain 或 Store 操作，D4 暫從 B4 的收據、GET 讀回及跨重啟路徑觀測。 |

Store `members`、`moves` 及 `savedGame` 的參考實作使用 SELECT。這些入口可先讀最後在線、棋步及裁定，無法單獨讀出已保存的房間 `paused` 狀態。成功命令可看當下快照與原收據。拒絕錯誤及歷史收據無法證明本次呼叫已保存應有裁定。畫面更新、B3 同步與定時評估均可能先補寫，故不以同步作為歸因候選的首讀。參考 [Store 宣告與讀取摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)、[Service 宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java.txt)、[Domain 宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java.txt)、[排程參考](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)。

## 共用前提

- 各情境獨立重建房間。小明 A、小華 B、小美 C 各使用獨立分頁與憑證。房碼、房間、棋局 G 與會員識別取自公開回應。需要重送時同一原角色帶同一操作 ID 與相同輸入，獨立操作使用新 ID。
- 「雙席」由 A 建房、B 用回傳房碼加入。「開局」為雙席各準備，先手從回應辨識，必要時使用可控先手。「一手」為先手下欄 1，第 1 手在底列，其後輪到第二席。行棋情境保持雙方在線，時間情境則明列最後確認在線。
- 時間情境以 `T0 = 2026-12-13T00:00:00Z` 作基準。角色 A、B 可指定為首手或次手，用合法走棋或控制先手使指定操作者恰逢正確回合。用相同資料庫跨 HTTP 重新啟動。參考的 [OnlineTestEnvironment](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java) 支援時鐘、首手、連線與 HTTP 啟動。Store 候選可另以容器連線建立，不呼叫 `startHttp()`。HTTP 時鐘接線及獨立停排程能力仍需從可執行專案驗證。

## 建房、準備與行棋

| 候選 | 依據 | 前提與操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- |
| R01 | US1-1、FR-001、FR-015、FR-016 | 空環境，A 以小明建房 | 201，產生房碼、A 的有效席位；等待 B | F1、B1 create、D1 registerRoom；members |
| R02 | US1-1、FR-001 | A 已建房，B 以小華及房碼加入 | 201，同房且 A/B 佔不同有效座位 | F1、B1 join、D1 joinRoom；members、同步 |
| R03 | US1-2、FR-002 | 雙席仍等候，C 持正確房碼加入 | 409 `ROOM_FULL`；原席位保留，畫面顯示「房間已滿」 | F1、B1 join、D1 joinRoom；members |
| R04 | US1-2、FR-002 | C 以符合格式但未分配的房碼加入 | 404 `ROOM_NOT_FOUND`；顯示「找不到房間，或房碼已失效」 | F1、B1 join、D1 joinRoom |
| R05 | FR-001、FR-002、UI §5 | 建房填兩個空格；加入時留空房碼 | 分別顯示「請輸入暱稱」「請輸入房碼」；不入房 | F1；B1 create/join 的輸入拒絕 |
| R06 | FR-002、FR-016 | A 在房，B、C 各以獨立操作爭取最後一席 | 恰一人加入，另一人房滿；各有效席位唯一 | B1 join、D1 joinRoom；members |
| R07 | FR-016、HTTP 共用規則 | A 建房或 B 加入後遺失成功回應再重送；另重疊送兩份相同請求 | 同原 HTTP 狀態及收據，無第二房或第二席 | F1 重送、B1 create/join、D1 registerRoom/joinRoom；members |
| R08 | FR-016、HTTP 共用規則 | 原憑證與 ID 已用於一次操作；改輸入、操作類型或目標房；另測兩房重疊競用同一鍵 | 衝突端 `OPERATION_CONFLICT`；只有原操作或一個勝方交易留下業務效果 | 各已列寫入 HTTP/Service/Store；members、moves、savedGame、訊息 GET |
| R09 | US1-3、FR-003 | 雙席，A 準備；新局另測 B 先準備 | 只有該角色 ready，仍等待，game 為 null | F1、B1 ready、D1 ready；members、savedGame |
| R10 | US1-3、FR-003、FR-016 | 雙席依序或重疊準備；第二份確認後以原 ID 重送，再用新 ID 準備；先手兩種各驗 | 只有一局，空盤、手數 0，兩席讀同一局與同一先手；重送回原收據 | F1、B1 ready、D1 ready；savedGame、同步 |
| R11 | 跨故事驗收 2、FR-016 | C 有分頁憑證但不在房內，提交 ready、moves、leave、messages；另測缺失或無效憑證 | 受保護動作拒絕，無開局、棋步、離房或訊息副作用；依 HTTP 區分無會籍與無有效憑證 | B1～B4 的對應 HTTP/Service，Store 有成員檢查的命令；唯讀觀察各結果 |
| R12 | US1-7、FR-007、FR-016 | 雙席等候且 A 已準備，分別讓 A 或 B 離開，C 以原房碼補位 | 離開者釋位、留者準備清除，C 補位；原離開者重送只取原收據 | F1/F3、B3 leave、D1 leave、B1/D1 join；members |
| R13 | US1-7、FR-002、FR-007 | 唯一有效席位離開，C 用該房碼加入；另測 B 加入與 A 離開依序及重疊 | 最後一人先離開時舊碼無效；B 先加入時房保留、A 釋位；重疊結果與實際提交順序一致 | F1/F3、B3 leave、B1 join、D1 leave/joinRoom；收據、members |
| G01 | US1-4、FR-004、FR-005 | 開局，先手欄 1、次手同欄；後續試欄 7 | 同欄依序落底列與第 2 列，每手恰換一次回合，左右邊界合法。雙頁同盤、手數及回合，另一席欄按鈕停用 | F2、B2 play、D2 play、Domain play；moves、savedGame、同步 |
| G02 | US1-4、FR-004 | 在同房先交付 revision 9，再交付先前留置的 revision 8；另送不同房間的較高版本 | 畫面保留同房版本 9 的盤、手數與回合 | F2；B3 同步和 B2 確認回應作輸入來源 |
| G03 | US1-5、FR-005 | 有效局內分別送錯誤玩家、正確玩家但錯誤手數、正確回合但舊棋局識別 | 分別拒絕 `WRONG_TURN`、`STALE_TURN`、`STALE_TURN`；已保存盤、手數與結果相同 | B2 HTTP/Service、D2 play；Domain play 可驗角色與手數；moves、savedGame |
| G04 | US1-5、FR-005 | 欄 3 已合法疊 6 顆，正確角色再下欄 3；新棋局分別送欄 0、8；另在未開局及已終局各送一次 | 分別拒絕滿欄、越界、未開局與已終局；沒有新增棋步或改判 | F2、B2 play、D2 play、Domain play；moves、savedGame |
| G05 | FR-016、SC-003 | 有效下一手同一 ID 同時提交兩次；另依序重送及回應遺失後重送 | 原收據同一棋步；只增一顆棋、只換手一次 | B2、D2 play；moves、savedGame，F2 驗顯示 |
| G06 | FR-005、FR-016 | 同一當前玩家用兩個 ID 把同一手送到欄 1 與欄 2 | 只有一手提交，另一請求遭拒；實際勝出的欄位與收據相符 | B2、D2 play；moves、savedGame |
| G07 | US1 Independent Test、US1-1/3/4/6、FR-001/003/004/006、SC-001 | 兩個獨立頁面由模式選單建房、加入、準備，依先手交替下 `1,2,1,2,1,2,1` | 各步雙頁逐一讀同房、同局、同盤、同手數與回合；第 7 手欄 1 第 4 列，先手直連四，雙方同勝者且鎖盤 | F1/F2；B1 建／加／準備、B2 落子、B3 同步；Domain play、D2 另觀察規則及保存 |
| G08 | US1-6、FR-006 | 使用下表橫連四、右上斜、右下斜三份獨立欄序列 | 分別在第 12、15、26 手取對應勝者，雙頁鎖盤 | F2、B2、D2 play、Domain play；savedGame |
| G09 | US1-6、FR-006 | 使用下表滿盤無連四與末手連四兩份獨立欄序列 | 第 42 手分別為 `draw`、`connect_four`；前者無勝方，後者次手方勝，雙頁鎖盤 | F2、B2、D2 play、Domain play；savedGame |
| G10 | US1-4、NFR-001、SC-002 | 兩個前景 Chromium 情境皆連線且無額外網路延遲；一方確認欄 1 第 1 手 | 從一方落子確認成功到對手顯示該手及新回合 ≤ 2 秒 | F2、B2 落子回應、B3 真實輪詢；時間取雙頁可見事件 |
| G11 | US1-8、FR-017、FR-018 | 由模式選單各進同機、人機、線上；同機下欄 1、2，人機下欄 1 後等電腦確認，線上檢視棋盤 | 同機紅黃輪替；人機顯示電腦席位並在電腦走棋時禁止輸入；線上深藍 #0B1630、紅 #F76472、黃 #FFD15C 與系統 sans-serif。原模式更多規則細節未有執行證據 | F1/F2，UI §2、§3.3 O5、§4 |

| G08～G09 欄序列，由先手開始輪替 | 末手結果 |
| --- | --- |
| `6,5,7,3,7,6,3,5,1,2,6,4` | 次手方橫連四，欄 4 第 1 列 |
| `4,6,4,4,6,5,5,7,6,1,5,1,3,4,6` | 先手方右上斜連四，欄 6 第 4 列 |
| `2,7,1,2,5,6,7,4,5,7,4,1,3,1,3,5,1,4,2,2,1,4,3,5,4,6` | 次手方右下斜連四，欄 6 第 2 列 |
| `1,2,7,4,6,1,2,6,5,3,2,5,5,1,6,7,4,3,5,4,3,4,4,7,7,3,5,6,1,5,1,2,7,3,4,6,2,3,7,1,6,2` | 滿盤無連四，和局，欄 2 第 6 列 |
| `5,4,3,4,6,6,1,4,5,7,7,1,4,7,7,4,4,2,3,6,6,2,2,1,5,3,6,7,6,3,7,3,3,5,5,5,2,2,1,2,1,1` | 滿盤且次手方右下斜連四，欄 1 第 6 列 |

## 離線、到期與回覆前保存

各列分別建立自己的前提。A 是先到期者，B 的期限及輪次按該列安排。A 最後同步 T0。需要 B 在線時，讓 B 在目標時點前 1 秒完成同步；若該次同步會提前裁定，須由同一前提的 Store 建局與準備、較早同步，或調整兩人同步時點建立可達順序。B 尚未到期但離線時，B 最後同步 T0+10 秒。雙方同時到期時，兩人的最後同步都在 T0。這些比較在尚未有對應裁定的獨立局進行。同步前不存在自動輪詢的測試可使用無瀏覽器 HTTP 或直接 Store。排程是否先寫入另需獨立證據。

| 候選 | 依據 | 前提與操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- |
| T01 | US2-2、FR-009 | 一手後 A 不同步，B 確保仍在線且輪到 B；各於 4.999 秒、5 秒、5.001 秒比較同步及合法落子 | 門檻前可行棋；自門檻起 B 看到「等待重連」且合法落子遭 `GAME_PAUSED`，盤與手數保留 | F2/F3、B3 sync、B2 play，Store sync/play；Domain evaluate/away；排程/assessRooms 可另先暫停 |
| T02 | US2-1、FR-008、FR-016 | 雙方在線，分別由當前與非當前玩家離開；另用同一 ID 重送 | 對手成為勝方 `resignation`，鎖盤、無新增棋步；重送原離房收據，room 為 null | F3、B3/Store leave；Domain resign 僅記憶體；savedGame、moves |
| T03 | FR-008～010 | 未達兩人期限但已暫停；分別由在線者與尚未到期的暫離者離開 | 仍具資格的離開者認輸；對手勝，原棋步不變，離房不續期 | B3/Store leave；Domain resign、evaluate；savedGame、members、moves |
| T04 | US2 Independent Test、US2-3、FR-009～011、FR-015、SC-004 | 開獨立局，先下一手；A 斷線，B 同步看暫停；A 於 29.999 秒以原分頁重整並同步，B 保持在線 | 恢復同房、原席、原局、原盤與回合；A 續期，原始棋步與既有訊息讀回順序一致 | F3、B3/Store sync；Domain checkIn；members、savedGame、moves、B4 GET |
| T05 | US2-3、FR-010/011/015、SC-004 | 重做 T04，在 A 返回前重啟 HTTP，保留同一資料庫；C 只持房碼先嘗試加入或同步 | A 仍以原憑證續局；C 無法接管；最後在線、棋局、回合與訊息跨重啟 | F3、B1 join、B3 sync、D1 joinRoom、D3 sync/members、D2 savedGame、B4 GET |
| T06 | US2-4、FR-010、HTTP sync | B 在線，各自於 A 恰滿 30 秒及剛超過時發起 A 的已過期同步；另在獨立局改由 B 的同步為首操作 | A 的同步仍可讀終局但無法操作，A 的最後在線不更新；B 獲勝 `timeout`、盤與手數不變。B 發起時再核對 A 的期限不被更新 | F3、B3/Store sync；排程/assessRooms 與任一受時限約束命令可另先寫；Domain checkIn/evaluate；members、savedGame |
| T07 | US2-4、FR-010 | A 正好到期，B 已離線但還有期限；A 先同步。另於 B 同樣離線且未到期時以單次定時評估處理 | 維持等待、`in_progress`，A 讀得到等待但無操作權；兩人最後在線保持原值 | B3/Store sync、Store assessRooms；Domain checkIn/evaluate；members、savedGame；同步與其他受約束命令可另先評估 |
| T08 | US2-4、FR-010 | A 已到期，B 仍離線且未滿自己的 30 秒；B 於距自己的門檻 1 ms 時原身分同步 | B 先具備返回資格，B 上線並勝出 `timeout`，A 不續期；原盤及手數不變 | F3、B3/Store sync；Domain checkIn；savedGame、members；純評估在 B 返回前仍只能等待 |
| T09 | US2-4、FR-010 | A 已到期，B 在自己的 30 秒整才發起同步；另由定時評估在此刻先處理，並測兩人同時到期 | 雙方作廢 `void`，沒有勝方；過期返回不續期，不覆寫已作廢結果 | F3、B3/Store sync、Store assessRooms；Domain checkIn/evaluate/expired；members、savedGame |
| T10 | FR-009/010、plan B3 | A、B 於同時或先後離線，分別推進至 5 秒、單方到期且對手在線、單方到期且對手離線但未到期、雙方到期。每次以定時評估為唯一目標操作 | 分別應保存暫停、在線者逾時勝、繼續等待、作廢；無續期，終局只提交一次 | B3 的定時處理、Store assessRooms、Domain evaluate；savedGame 可讀裁定，持久化暫停的獨立公開讀取待確認 |
| T11 | FR-005/010/016、HTTP moves 與共用規則 | A 到期、B 在線。由 A 以正確回合與欄送出落子；新局改由 B 在自己的正確回合送合法落子，亦驗原可連四的末手 | A 無資格、B 因已裁定而不能下；均不增棋步，回覆前已保存 B 的 `timeout`，末手不能改成連四 | F2、B2 HTTP/Service play、D2 Store play；首次 savedGame、moves、members；B3 sync/assessRooms、離房或發訊可另先裁定，Domain play/evaluate 僅規則 |
| T12 | FR-005/009/010、HTTP moves 與共用規則 | A 到期、B 離線但未到期；獨立局由輪到的 A 或輪到的 B 送合法欄；另在兩方到期由仍持原憑證的當前玩家送 | 等待分支均拒絕、不落子、不續期，B 未因發出落子而獲勝；雙到期分支拒絕且回覆前作廢，原盤保留 | B2 HTTP/Service play、D2 Store play；members、moves、savedGame；B3 sync/assessRooms、leave、發訊是其他寫入者 |
| T13 | FR-008/010/016、HTTP leave 與共用規則 | A 到期、B 在線；A 以原憑證離開；新局改由 B 離開，兩者均為新操作 | A 的離房遭拒，B 仍逾時勝；B 的離房可釋位但不改成認輸；期限裁定回覆前保存，原棋步不變 | F3、B3 HTTP/Service leave、Store leave；members、savedGame、moves；B3 sync/assessRooms、B2 play、B4 發訊可先裁定 |
| T14 | FR-008/010、HTTP leave | A 已到期，B 離線但仍具資格；分別由 A 或 B 離房。另測兩人均到期後由原席離房 | A 被拒時繼續等待；B 主動離房可判認輸、A 獲勝，B 離房不算返回；雙到期離房遭拒，已保存作廢，原棋步不變 | B3 HTTP/Service leave、Store leave；members、savedGame、moves；Domain resign/finish 及評估只提供部分效果 |
| T15 | FR-010/012/016、HTTP messages 與共用規則 | A 到期、B 在線；由 A、B 各在獨立局送「你好」；另同時到期時由原席送出 | A 被拒且訊息不新增，B 逾時勝已保存；B 可在終局送一筆，保存相同裁定；雙到期送出拒絕且已保存作廢 | F4、B4 POST；GET 驗訊息，savedGame、moves、members 驗裁定與不續期；B3 sync/assessRooms、B2 play、B3 leave 可先裁定 |
| T16 | FR-010/012/016、HTTP messages | A 到期、B 離線但仍具資格；分開由 A、B 發「你好」；讀訊息前後比較最後在線與棋局 | A 不得新增；B 的合法訊息依序保存但不能當作返回，仍等待；GET 也不續期或改棋局 | B4 POST、GET；members、savedGame；B3 sync/assessRooms 可另改寫結果 |
| T17 | FR-009/010/016、HTTP 共用規則 | 5 秒至 30 秒間，A 暫離且 B 仍具資格，依不同角色與獨立局嘗試落子、離開、發訊；另對既有成功或拒絕操作在跨門檻後重送 | 三類非 sync 操作均不得刷新原最後在線；仍依本身的暫停、認輸或聊天規則；重送保留原收據及原狀態碼，棋步、裁定及訊息無重複效果，當下狀態仍適用期限 | B2 play、B3 leave、B4 POST，各已知 Service/Store 候選；members、savedGame、moves、GET；B3 sync 可另外續期 |
| T18 | FR-006/008/010/016 | 兩個獨立順序：門檻前合法連四與到期評估，門檻前合資格認輸與到期評估；再分別讓拒絕操作、同步或排程在終局後處理 | 先確認的合法終局、勝方與棋步保持，後操作不能改判；若門檻先到，連四或認輸不能覆寫已應保存的逾時或作廢 | F2/F3、B2 play、B3 leave/sync/assessRooms、B4 POST、D2 Store 對應命令；savedGame、moves、members |
| T19 | FR-010/015/016、plan B3 回滾 | 未裁定房到期，評估交易中資料存取失敗；另一次在成功回覆後重啟，並以原身分讀回 | 失敗交易回滾，不偷改最後在線或留下部分裁定；後續評估依原時點重判；已提交裁定、勝方與棋步重啟後保持 | B3/Store assessRooms、sync 與其他已知命令；savedGame、members、moves；精準中斷點的公開控制待確認 |

## 房內訊息、保存與競合

| 候選 | 依據 | 前提與操作 | 可觀察結果 | 候選公開邊界 |
| --- | --- | --- | --- | --- |
| M01 | US3 Independent Test、US3-1、FR-012/015、SC-004/005 | 雙席，A 送「你好」、B 送「換你了」，原頁重整，C 嘗試閱讀；含已有一手的變體 | 雙方順序、暱稱與原字串相同；C 看不到訊息；盤與輪替不改 | F4/F3、B4 POST/GET、B3 sync；D2 savedGame、moves；D4 由 B4 讀回 |
| M02 | US3-2、FR-013、SC-005 | C 分別帶房碼及有效外人憑證讀、寫；另以不同房合法成員的憑證操作 | 拒絕且無任何訊息外洩，合法成員讀回原有順序 | F4、B4 GET/POST；GET 獨立首讀 |
| M03 | US3-2、FR-013 | 成員分別送空字串、兩個空格、1 字、99、100、101 個「好」；另以 100 個「🙂」核對碼位計數 | 可接受 1 至 100 非純空白碼位；空白及 101 拒絕，錯誤符合 UI，原列表與草稿保留 | F4、B4 POST/GET |
| M04 | US3-3、FR-014 | A 送 `<b>將軍</b>`，B 讀 | B 顯示完整原字串，以文字呈現；回傳相同內容 | F4、B4 POST/GET |
| M05 | FR-012、規格 Assumptions | 分別於等候、正常對局、暫停、終局由具資格的房內原席送出一筆並讀 | 正常發訊而不推進棋局；有到期裁定的交叉效果另見 T15/T16 | F4、B4 POST/GET、D2 savedGame/moves、D3 members |
| M06 | FR-012/015/016 | 同一訊息相同 ID 先後重送、回應遺失後重送、重疊送出；再用不同 ID 送同內容 | 同 ID 原序號只存一筆；新 ID 是新訊息並按提交序號遞增 | F4、B4 POST/GET |
| M07 | FR-012/015/016 | A/B 同時發不同訊息；另讓發訊與合法落子重疊、及發訊與離房依兩種次序處理 | 同一房序號唯一、兩頁排序相同；聊天不丟棋步；離開前有權的發訊可保存，離開後的新操作遭拒 | F4、B4 POST/GET、B2 play、B3 leave、D2 moves、D1 members |
| M08 | 跨故事驗收 1、FR-015、SC-004 | 原房保存有效席位、最後棋步、終局與兩筆訊息；同庫重啟，原身分返回 | 同房、原席、棋步位置與手數、終局、勝方與訊息順序均保持 | F3/F4、B3 sync、B4 GET；D1/D3 members、D2 savedGame/moves |
| X01 | 持久化交易約束、FR-015/016、SC-003 | 對於建／加入、落子、離開、訊息，在回覆失聯和交易未能提交的兩種前提分別送同 ID；交易中斷點按效果分開 | 已提交者可重播收據且無重複效果；未提交者查無部分狀態，合法重試只完成一次 | 各正式寫入入口、已知 Store 命令；members、moves、savedGame、GET；可精準觸發交易失敗的公開能力待驗證 |

## 首讀與可能改寫結果的來源

- 對 T01、T06～T19，分別保留該列的角色、時點和目標入口。跨期限的合法命令需要期限裁定時，以命令回覆後的 `savedGame(R)`、`moves(G)`、`members(R)` 或訊息 GET 作首次對應讀取。安排在新的同步、其他寫入或背景評估之前。暫停狀態本身若缺乏獨立讀取，保留命令拒絕、棋步、最後在線、終局等各自可讀的證據。
- T11～T17 的 HTTP、Service、Store 候選按操作分開保留。Store `play`、`leave`、`sync` 能接收原角色對應的資料和受控時間，但需查證同一業務交易的實際效果。B4 僅有 HTTP 或 UI 等已知入口，聊天的回覆前歸因受排程控制或寫入者證據限制。
- 影響歸因的其他寫入包含雙頁每秒同步、重整時的同步、定時評估、其他成員的合法命令，以及帶原憑證的過期返回。單獨調整 Clock 仍可能讓排程先寫；成功快照與最後結果也可能來自另一操作。離房與訊息 GET 分別是寫入或唯讀，GET 只可觀測訊息。前端可見結果保留端到端候選，持久化是否由單一請求完成留待獨立首讀與控制能力驗證。
