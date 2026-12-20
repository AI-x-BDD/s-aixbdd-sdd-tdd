# 四子棋線上雙人對戰｜合併前情境候選

功能來源為 `specs/001-connect-four-online/` 下的 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。沒有 notification/plan.md 或既有 testplan.md。

## 選案前語意核對

- FR-005 的拒絕保護棋盤與手數。OpenAPI info.description、moves.description 明確指定 30 秒裁定為獨立效果，受期限約束的操作返回前必須保存應有狀態，含失敗回應。未跨期限的普通拒絕仍保留原結果。FR-010 與 DBML D3 提供同步前原時間、5 秒暫離及 30 秒到期的基準。只凍結 Clock 仍可能有排程先寫入，屬觀測控制問題。
- FR-010、OpenAPI sync 與 D3 指定屆期者只能讀且不續期，原身分未屆期才可透過同步續期。落子、離開、訊息只執行各自業務操作。OpenAPI leave 明定有資格的玩家可在暫停對局認輸，已裁定者不可改判。
- OpenAPI 對操作收據與當前 room 分開定義。有效同憑證同操作同輸入重送回原收據與 HTTP 狀態，當前快照另行讀取。不同操作／目標／輸入拒絕。拒絕格式、權限錯誤及時間裁定先後若同時觸發，只對明定的共同效果斷言。
- 房滿且已開局允許契約列出的適用拒絕理由，房滿案例固定在等候階段，防止把房滿和不可加入混為一談。棋局結果、重連鑑別、訊息字數、Unicode 純文字及 2 秒單次上限均可斷言。FR-017 原電腦策略未提供足夠細節，案例可驗模式入口、交替與合法棋步，策略精度列風險。未識別出會阻礙必要行為斷言的待決項目。

## 能力、前提與觀測

A 小明紅、B 小華黃、C 小美房外，各持獨立身分。對局先手 A。時間候選以 A 最後同步 t0 = 2026-12-13T00:00:00Z 起算，B 依列所述在 t0、t+24 或 t+28 同步。先下 A 欄 1 後輪到 B。需 A 為當前玩家時再由 B 下欄 2。所有合法落子根據公開回應組出 roomId、gameId、turnNumber 和原身分，正確欄位與全新 operationId。

- HTTP 路徑是使用者操作接線；B2 moves、B3 sync／leave、B4 POST messages 都可能在原請求內寫期限裁定，定時評估另可改寫同一結果。F2／F3／F4 前景輪詢、重整及另一席同步仍可在首讀前寫入，均須區別。GET messages 不續期也不評估棋局，僅取證訊息。
- `OnlineRoomService.play/leave/sync` 有 Authorization 宣告，沒有完整可獨立裝配的服務能力或聊天宣告。控制器路徑只有契約可供規劃。實際框架接線一律保留 HTTP 驗證。
- `OnlineRoomStore.play/leave/sync` 有原玩家 tokenHash，再依各方法傳入 Clock 或 Instant，以及原命令資料；直接在 MySQL 遷移完成後關閉 HTTP context、無頁面與其他寫入者時使用。這提供候選隔離條件。實際商業授權、同房鎖與提交由待建直接案例驗證。Store `assessRooms(Clock)` 只執行獨立定時評估，無原請求者，不是玩家命令替代。資料建構的 `createGame/addMove/addMember` 跳過完整玩家操作，僅是較低層建構候選。
- Store `savedGame/moves/members` 摘錄只有 SELECT，可首讀保存裁定、棋步與最後在線。它們不執行待測命令。Domain `OnlineRoom.play/resign/evaluate/checkIn` 可直接驗相應記憶體規則，缺憑證、保存及提交。其中 `finish` 只設定給定裁定，`snapshot` 只觀測記憶體。
- 來源見 research.md §2–4、plan.md B3，以及 `reference/connect-four/backend/src/main/java/tw/connectfour/` 下的 OnlineRoomStore、OnlineRoom、OnlineRoomService 宣告和 OnlinePresenceScheduler.java。測試環境參考 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java`，註冊可控時鐘並以同資料庫重開 HTTP。參考並未證實可停用 HTTP context 裡的排程或識別寫入來源。

## 入房、盤面與訊息候選

| 擬驗行為與前提、輸入 | 可觀測結果與最小區分 | 公開候選與來源 |
| --- | --- | --- |
| 小明建房，小華用回傳房碼加入，重送原加入，兩名新訪客競逐最後一席 | 原房與原席；恰有一位新訪客拿末席；已滿／無效拒絕，無權加入既有席；競逐不以起跑順序判勝者 | F1，B1 create/join，Service create/join，Store registerRoom/joinRoom＋members，只讀 members 不替代操作；FR-001/002/011/016 |
| 等候兩席分別準備，重送第二準備；一人離開補位；最後一人離開 | 每席獨立準備、唯一開局；補位時剩餘者 ready=false；舊碼 404 | F1，B1 ready，B3 leave，Service ready/leave，Store ready/leave＋members/savedGame；FR-003/007/016 |
| 空盤先下欄 1；兩頁先收到新盤再交付已扣留的舊盤；同一合法手重疊與遺失回應後重試 | 底格、只增加一手、正確轉手，舊盤不復原，收據相同；來源與觀測分開 | F2，B2 moves，Service play，Store play/moves，Domain play/snapshot；同步只能取得現況且有寫入；FR-004/005/016、SC-003 |
| 當前小明送第 1 手後分別改身分、手數、欄界；在滿欄、終局分別重試新操作 | 錯誤拒絕，其餘盤、手數和當時結果不動；滿欄需六顆且未結束；終局試第 8 手 | B2 moves，Service／Store play＋首讀 moves/savedGame，Domain play/snapshot；FR-005 |
| 欄序垂直、水平、兩斜向、42 格無連四、42 手首次連四 | 五種方向／結果資料及滿盤優先；最後一手後棋局只確定一次 | F2，B2 moves，Store play/savedGame，Domain play/snapshot；FR-006、SC-001 |
| 模式選單進同機、人機、線上；本機無人為網路延時下送欄 1 | 既有兩入口可完成操作、畫面配色字體、對手於落子確認成功後 ≤2 秒同時看到手與回合 | F1/F2、B3 輪詢；內層 seam 無法驗實際畫面／時間；FR-017/018、NFR-001、SC-002 |
| 開局中 A、B 依序發「你好」「收到」，B 原頁重整；C 直接讀／發；A 試空白、99／100／101 碼位、字面標記、同操作送兩次 | 順序、暱稱、字面文字、成員限定、上限含等號，拒絕後讀原訊息，未新增第二筆且盤／回合保持 | F4、B4 POST/GET、B3 sync 或重開服務；GET 為訊息首讀，savedGame 取證棋步，無證據支持獨立聊天 Service/Store；FR-012～016、SC-004/005 |

## 期限與其他寫入者候選

| 固定情境及目標輸入 | 首次斷言 | 候選用途 |
| --- | --- | --- |
| A t0、B t+4 同步；B 輪到，在 t+4.999 或 t+5 單獨送欄 2／手 2 | 界線前合法落子；恰 5 秒拒絕且盤不增加，B 最後確認仍 t+4；F3 顯示等待 | moves、Service play、Store play；Domain play 與 evaluate 只做部分；sync／定時評估會先暫停，savedGame/members/moves 首讀 |
| A t0、B t+28，A 在 t+29.999 秒原身分 sync | 恢復 playing，原房、席、手數、棋盤；A 續期至當時；可跨重啟 | F3、HTTP sync、Service sync、Store sync；Domain checkIn 不能保存，排程只能判定，members 首讀 |
| A t0、B t+28；t+30 邊界由到期 A 或在線 B 各自首先送合法輪次 moves | A 拒絕到期，B 拒絕已終局；各自返回前保存 timeout、勝方 B、棋步及最後在線不變 | HTTP moves、Service play、Store play；Domain play/evaluate 部分；其他會寫入的 sync/leave/chat/定時評估必須隔離；savedGame/moves/members 首讀 |
| 同上 t+30 分別由 A 或 B 單獨 leave | A 無資格離開；B 以已裁定離開、不得寫認輸給 A；返回前保存 timeout/B | HTTP leave、Service leave、Store leave；Domain resign/evaluate 部分；sync/moves/chat/排程競寫；savedGame、members 首讀 |
| 同上 t+30 分別由 A 或 B 單獨 send messageText「收到」 | A 403 與訊息不新增；B 自己有資格，保留合約規定的純文字，兩分支均須保存 timeout/B、棋步與原確認時間 | POST messages；F4 或 HTTP 回應驗可見結果；無可獨立聊天寫入宣告；GET messages、savedGame/members 只讀；排程與其他命令競寫 |
| 同上 t+30 分別由 A 或 B 首先 sync | A 僅讀、不可續期；B 看到 timeout/B；首次裁定已保存 | HTTP sync、Service sync、Store sync；Domain checkIn/evaluate 無保存；savedGame/members 首讀。第二次 sync 可改寫結果，不能作為首讀 |
| A t0、B t+24；t+30 A 已到期、B 仍暫離有期限。以 A/B 原角色分別觸發 moves、leave、chat 或 sync | 等待分支：盤不變、A 不續期；B 非 sync 不續期。B 同步返回確認勝方 B；有資格 B 在仍暫停時主動離房依 leave 合約判認輸 | 與各操作同列候選，依角色個別安排事件。保存等待時 savedGame 可證明未終局，尚無獨立 room status 唯讀證據；不得用會重做判定的 sync 補證 |
| A、B 均 t0；t+30 兩席同時到期，分別由合法原角色的 moves／leave／chat／sync 或定時評估先觸發 | 各先行事件需維持原盤與期限且保存 void、勝方空；原席 sync 只讀 | 同操作特定候選重比；assessRooms 是定時情境的目標，任何命令替代都失去寫入歸因；savedGame/members 首讀 |
| A t0、B t+24；首事件已建立等待，B 分別在 t+30 同步返回、或到 t+54 前均未回來 | B 回來贏，兩人均滿 30 秒作廢；不能用先給兩個事件再只看最後狀態 | Store sync／assessRooms＋savedGame/members，HTTP 保留對應同步可見效果；同一試驗僅一個寫入者 |
| A、B 皆在線，A 以新 ID 離開，重送同 ID；終局之後另有落子、離開或續局 | 一次認輸，B 勝出；後續不改終局 | F3、B3 leave、Service／Store leave、B2 moves、B3 sync、Store savedGame/moves；Domain resign 只算記憶體結果 |
| 評估期前成功命令後丟失回應再以同 ID 於 t+30 重送，另比較新 ID | 原收據、同一次業務效果；可見快照與保存期限按獨立規則；當原收據先確認時重送不得重做命令 | B2/B3/B4、Store play/leave、HTTP chat；savedGame/members/moves、GET messages 首讀；其他請求可先裁定 |
| 受影響交易在落子、訊息、收據或裁定寫入之間儲存失敗 | 未承諾前不得部分保存；下一操作依尚未變更的時間與棋步評估 | 只知 Store 建構可注入連線來源與參考回滾包裝；未確認可按指定寫入點注入故障而維持真 MySQL 認證與交易，列限制 |
