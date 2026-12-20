# 公開候選與可達情境

來源位於 `specs/001-connect-four-online/`。產品效果取 `spec.md` 的 FR-004～016 與 `contracts/openapi.yaml` 的全域 description、moves、sync、leave、messages。保存取 `data/data-model.dbml` 的 D1～D4，候選能力取 `research.md` §2～4。測試以 2026-12-13 00:00:00 UTC 為 T0，小明 A 為先手，落子後輪到小華 B。兩人稱謂與時間角色依各列明定。

## 選案前語意核對

- 到期先裁定。固定 A 最後在線 T0，B 在 T+29 同步，T+30 時 A 已到期，B 在線。原 A 請求可能被拒絕，但 timeout/B 應於回應前提交，棋步保持。僅在下一次同步或排程補裁定違反全域 description。若由 B 合法送出行棋或離開，期限已先生效，不能以該手成立或認輸改寫終局。B 送聊天是否可提交另依終局會籍，仍需保存相同裁定。FR-005 的原盤與手數保護落子副作用，結果的獨立到期規則由 moves 敘述明確保留。
- 改 B 最後在線 T+24，T+30 時 B 尚有期限且離線，此時只等待。由 B 同步才算返回並獲勝。改兩人均最後在線 T0，T+30 時作廢，包括 A 或 B 傳來同步。FR-010、sync 與 D3 排除已到期者續期及非同步命令續期。
- 恰好 T+5 是暫離。由任一尚有資格的原席返回且兩席都在線才恢復。定時評估只能依已記錄時間判定，無法替原席返回。主動離開在未裁定且操作者仍具資格時判認輸，既有終局不改判。房碼不能授權，原逾期身分的 sync 可讀而不得續期。
- 拒絕行棋的互斥資料用合法輪次、目標及合法欄位，只變更案例目標；不依同時觸發多項錯誤的優先順序。房滿拒絕採等候中雙席，避免與已開局的獨立條件混淆。聊天長度採碼位，純空白與超限分開。必要結果皆有來源。

## 時間情境候選

共用觀測候選為 `OnlineRoomStore.members(roomId)`（席位、最後在線）、`moves(gameId)`（棋步）、`savedGame(roomId)`（保存結果及勝方）；三者為 SELECT，不能執行被測操作。B4 GET 只讀訊息，無法揭露 D3 或裁定。HTTP sync、Service.sync、Store.sync 會更新具資格者在線，不能當作首讀。瀏覽器 O2/O3/O4 是整合入口，背景同步及定時評估可能先改寫結果。定時評估候選含排程呼叫與公開 `Store.assessRooms(Clock)`，能寫暫離及裁定，不能完成角色授權或發出玩家命令。Domain `evaluate` 及 `checkIn` 能驗純時間結果，`snapshot` 可讀領域狀態，但都無法證明真交易已提交。下列各列另記可完成目標操作的候選及其首讀結果。

| 情境與前提 | 操作候選及角色 | 另可改寫者、預期首讀與選案依據 |
| --- | --- | --- |
| 4.999 秒／5 秒，A 為對手，B 合法輪次 | B2 HTTP moves、F2 O2、Service.play、Store.play、Domain.play | sync／assessRooms 先改寫暫離，故兩邊界以獨立 Store.play 對照，查棋步和在線；5 秒無新棋步，另保留 HTTP 暫停拒絕；Domain.play 無法驗期限和提交。 |
| A 在 29.999 秒回來，B 在 T+29 同步 | B3 HTTP sync、F3 原分頁重整、Service.sync、Store.sync、Domain.checkIn | 其他同步能將房先恢復；隔離 Store.sync 以 A tokenHash 同步並首讀 members，A 更新至 29.999，回傳同盤同席；HTTP 保留授權、重啟與畫面。 |
| A 或 B 應到期，另一席在線，目標落子 | B2 HTTP moves、F2 O2、Service.play、Store.play；Domain.play 僅棋規 | assessRooms、其他命令及 sync 可先保存同裁定。分為 A 已過期而 A 操作，及 A 已過期而 B 在合法輪次操作。隔離 Store.play 後首讀 savedGame 得 timeout/B，moves 原值，members 期限不動；HTTP 保留授權與拒絕碼。 |
| A 到期，B 尚可返回且離線，目標落子 | 同落子候選；A 到期可用 A 身分請求，另由仍具資格且合法輪次 B 發請求 | 首讀不應有終局，原棋步及兩個時間不動；由 B 送出非同步命令不能補做返回。Store 回傳的暫離狀態可觀察時直接比對；最終等待在 HTTP／UI 觀測。 |
| 雙方同時到期，目標落子 | 同落子候選；B 使用正確輪次與合法欄 | 隔離 Store.play，首讀 void／無勝方；sync 與評估都可能另寫 void。 |
| A 到期 B 在線，目標離房 | B3 HTTP leave、F3 O3、Service.leave、Store.leave；Domain.resign 只算認輸 | A 原身分應拒絕且不得釋位；B 仍有資格，不能把 timeout/B 改為 resignation/A。隔離 Store.leave 後首讀 savedGame；A 的拒絕另查席位。 |
| A 到期而 B 離線有資格，目標離房 | 同離房候選；已到期 A 請求，以及仍具資格 B 請求分開 | A 不能釋位或續期，維持等待。B 在等待中離開仍適用合約的暫停中認輸，不能先被視為返回而勝出。Store.leave 首讀各自結果。 |
| 雙方到期，目標離房 | 同離房候選；用原 A 憑證 | A 不得釋位，先保存 void。首讀 savedGame 和 members。 |
| A 到期，B 在線／B 仍可返回但暫離／雙方到期，目標聊天 | B4 HTTP POST messages、F4 O4；研究無獨立聊天 Service 或 Store 寫入宣告 | 已到期 A 各狀態不得新增訊息或續期；B 仍有效時須個別驗證無續期及聊天規則，B 離線期間送合法訊息不可視為返回和勝出。HTTP 回應後先查 savedGame、members 與唯讀 GET。排程及同步可改寫結果，若無排程隔離或寫入者證據，保存由命令本身完成仍有缺口。 |
| A 到期，B 在線，目標同步 | HTTP sync、F3 重整、Service.sync、Store.sync、Domain.checkIn | A 原身分讀 timeout/B，不續期；B 原身分可見同一終局。隔離 Store.sync 首讀 savedGame、members；Domain 無提交。 |
| A 到期、B 離線尚具資格，A 先返回；B 在 30 秒前後返回 | 同同步候選，維持兩位原身分不同角色 | A 同步只讀等待且不續期；B 在自己的 30 秒前 sync 應獲勝，恰好 30 秒應作廢；隔離 Store.sync 排除評估先提交，分別首讀 savedGame、members。 |
| 雙方同時到期，目標同步 | 同同步候選，由 A 原身分直接 sync | 首讀 void；先 assessRooms 會掩蓋 sync 漏裁定。 |
| 5 秒暫離、到期等待、超時勝出、雙過期、已終局 | 排程、`Store.assessRooms(Clock)`；Domain.evaluate 只算結果 | HTTP sync／其他玩家命令皆可能先裁定，同步還會改最後在線時間。以獨立 assessRooms 且首讀保存結果及成員時間證明資料層評估；HTTP 等待再裁定保留可見結果，排程實際接線另列證據缺口。 |
| 一手連四或認輸已提交，後續同步／離房／評估 | 上述相關寫入候選，原身分及定時角色分開 | 讀到既有勝方和連四／認輸原因，不能只比勝方。由獨立 Store 後首讀 savedGame；HTTP 終局與 UI 保留。 |

## 其他共用結果候選

| 情境 | 目標操作候選 | 觀測與排除 |
| --- | --- | --- |
| 建房首次與回應遺失重送 | F1 O1、B1 POST rooms、Service.create、Store.registerRoom；Store.createRoom 只建房，不足以驗收據重播 | 已確認房與席位識別、重播原收據。Store.members 讀席位。原操作與重播前無其他玩家。 |
| 兩訪客競爭最後一席；原操作者重播；已失效房碼 | F1 O1、B1 join、Service.join、Store.joinRoom；addMember 只寫指定席位 | `members` 首讀僅兩席。以 HTTP 保留 Bearer、回應碼與房碼找房；可接受合法的一勝一拒結果集合。 |
| 兩席準備或同席重送 | F1 O1、B1 ready、Service.ready、Store.ready；createGame 缺雙方準備與收據 | savedGame 只有一局且身分、棋步一致。sync 能讀房但會改在線；第一手前先讀保存。 |
| 合法／非法／同時重送落子 | F2 O2、B2 moves、Service.play、Store.play、Domain.play；addMove 只寫一手 | `moves` 與 `savedGame` 先讀。純棋規 Domain 可用於棋形，提交與收據保留真 HTTP/MySQL。下一次合法落子可能掩蓋少寫，先觀測再允許下一手。 |
| 等候離房、補位與關房 | F1 離開、B3 leave、Service.leave、Store.leave | members 先比準備與空席；先補位會掩蓋釋位；關房以原房碼的拒絕觀測。 |
| 先到新 revision、晚到舊 revision | F2 可見畫面與真 HTTP 更新、F2 Node 規劃中的公開狀態協調入口 | 單測狀態能證拒絕晚到結果，真雙頁保留接線；沒有參考宣告證明可用函式名稱。 |
| 聊天送出／重送／無權、長度與順序 | F4 O4、B4 POST messages；GET messages 只讀；sync 會續期 | 先讀 GET 及 savedGame，房外各讀寫角色獨立；重送前不讓另一人發送來掩蓋結果。 |
| 原頁恢復／服務重啟 | F3 重整、B3 HTTP sync、Service.sync、Store.sync；F4 O4+GET 查訊息 | 同資料庫，固定時間，原房原憑證。先查 D2/D3 後才 sync，原席、盤面與排序分別斷言；房碼持有人無法取代。 |
