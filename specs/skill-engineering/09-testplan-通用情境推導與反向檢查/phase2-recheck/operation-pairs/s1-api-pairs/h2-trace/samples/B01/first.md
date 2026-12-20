# P2-7 首次核對

**未通過。** 按 Rules 1–8 核對 `after.md`，並與 `before.md` 比較。上游已明定期限、拒絕時仍須完成應有裁定，以及只有同步可續期。本輪未發現需要上游決定才能核對的必要斷言。以下差異為文件反例，未執行應用。

## 問題、依據與可觀測差異

1. **BE-24 移除了唯一「兩席皆未到期、離線的當前玩家本人落子」資料列。** 修前小明最後在線於 T、小華於 T+1 秒同步，T+29 秒由輪到第 2 手的小華落子，此時兩席距最後在線 29/28 秒。修後兩列為 30/29 秒及 31/19 秒，小明在兩列都已過期，小華都仍可重連但離線。兩列的 `409 GAME_PAUSED`、`in_progress`、空勝方和不變時間皆符合該兩列前提。若實作只在「兩席皆未到期」時把這個離線當前玩家的落子誤當同步，會將小華的 `lastSeenAt` 從 T+1 秒改為 T+29 秒，即使仍回 `409 GAME_PAUSED` 且棋盤未變。修前的唯讀時間斷言會失敗，修後兩列都會通過。BE-31 先同步小華，發起者在線。BE-36 的小華也仍在線。BE-22、BE-23、BE-30 各有不同的到期者或發起者資格。這些案例均無法替代修前資料列。新增 T+31 秒資料列也讓小華的最後同步從 T+1 秒移至 T+12 秒，與 T+30 秒列同屬「對手已到期、自己已離線但未到期」，尚未指出能區分的錯誤。保留 30 秒前、當下及之後各自要辨識的效果。依據為 Rules 4、6，[修前 BE-24](before.md#be-24-尚未到期的離線當前玩家落子)、[修後 BE-24](after.md#be-24-尚未到期的離線當前玩家落子)、[FR-009、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) 與 [落子合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L120)。

2. **期限裁定仍可由另一寫入者補做，且缺少定時評估本身的獨立驗證。** BE-21～27、BE-44～46 以 HTTP 後首次唯讀確認結果，但環境只排除其他客戶端。若落子、離房或送訊漏做應有裁定，定時評估可能在請求前已提交，或在回應與首讀間補做，`timeout/小華` 或 `void/空勝方` 仍可使相關斷言通過。BE-24 第一列的首次持久讀只能看到棋局 `in_progress`、空勝方與席位時間。若命令回正確的 `GAME_PAUSED` 卻漏保存等待狀態，這些讀值仍相同。第二列的 T+12 秒同步已可建立暫停，不能證明 T+31 秒落子處理更新後的期限。相反地，若排程根本沒呼叫評估，FE-07/09 可由同步補判，BE-34 又把「已保存 void」當前提，無法用這些案例證明是排程提交。依 Rules 3、4，[全域回應前保存合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L11)、[plan.md 定時評估](project/specs/001-connect-four-online/plan.md#L71)、[研究 §3–4](project/specs/001-connect-four-online/research.md) 及 [環境](after.md#環境)。

   - HTTP 與 UI 操作保留傳輸、Bearer、接線及呈現的檢查。前景輪詢或事後同步會更新時間或補判，無法作為其他命令的首讀。`savedGame`、`moves`、`members` 是 SELECT，只能取證已提交棋局、棋步及席位時間。GET messages 只取證訊息。
   - [Store 公開宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt) 支援同庫、不起 HTTP 與排程，只以原席位摘要、同局、同手與明確時間呼叫 `play` 或 `leave`；這是待驗證的交易邊界，可檢查回傳或拒絕後首讀的棋局、棋步與時間。現有 DB-04 只驗 T 時合法同手重送。Store `sync` 的 DB-05/06 可驗同步，且同步會續期，無法替代落子、離房或送訊。Store `assessRooms(Clock)` 可單獨觸發時間評估，無法替代玩家命令，也無法證明 Spring 排程接線。
   - [Service 公開宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java.txt) 有 `play`、`leave`、`sync`，但未證實能脫離排程建構或提交同一交易，也未列出公開送訊方法。領域層 `play`、`resign`、`evaluate`、`checkIn` 頂多驗記憶體規則，缺少同等授權、持久提交與回應。B4 未找到更小的同效送訊入口，`savedGame` 也沒有房間狀態欄位。需揭露 HTTP 寫入者、送訊裁定歸因與首次保存 paused 的未證明範圍及所缺能力。[排程宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java) 與[測試環境](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java) 只支持辨識可能干擾來源，未證明可停用或逐步驅動 HTTP 的背景排程。

3. **同步首發邊界與兩類後續結果缺少可歸因的斷言。** DB-05/06 只測 5 秒、到期前可重連。BE-34 要求雙方已保存作廢，FE-09 允許排程先做。因而「只在同步才遇到雙方 30 秒到期，卻把其中一席續期」可被預先作廢掩蓋。另缺少先固定一方逾期、另一方仍離線有期限，再由後者同步返回，及等後者也到期兩條前提可核對的路徑。應可分別看到原逾期身分仍不能續期、返回者獲勝，或兩席到期後保存 `void`。若同步錯把已逾期前者加入重連，或在後者仍離線時提前判勝，既有先讓對手在線的 FE-07 與同時到期的 FE-09 無法揭露。Store `sync` 是可保留同席認證和首次提交觀測的候選，須保留 HTTP 驗證原憑證、`canAct` 和對外快照。依 Rules 3、4、6、[US2 情境 4、FR-010](project/specs/001-connect-four-online/spec.md#L67) 與 [syncRoom 合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L157)。

4. **BE-46 的訊息副作用無法從現有斷言判定。** 「再由仍具資格的小華 GET」與同案雙席到期前提不一致，也未提供可用的唯讀訊息首讀。若實作回 `403 RECONNECT_EXPIRED` 且保存正確 `void`，卻加寫第三則「到點」，現在的 HTTP 回應、棋局、席位及時間均可通過。GET 僅限仍有會籍的原席，公開 Store 摘錄只有房間成員及棋局查詢。若無可達的合法唯讀觀測，應記錄未能證明拒絕後無訊息寫入；亦不能靠會改寫狀態的同步代做首讀。依 Rules 3、4、8、[BE-46](after.md#be-46-兩席到期的發訊)、[sendMessage、listMessages 合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L211)。

5. **部分案例的可達前提、獨立意圖和需求涵蓋仍不一致。** 依 Rules 1、2、4、6、7、8。
   - BE-14 預期 `409 GAME_FINISHED`，但 Fixture 將「七手紅方勝局」標成 BE-07 後即有，終局分支要到較後的 BE-16 才驗證。若前置第 7 手漏判勝，執行時可能仍走第 8 手而無法定位終局後防改寫。BE-34 同樣未交代如何用已驗證 seam 建立第一次持久作廢。見 [Fixtures](after.md#fixtures)、[BE-14](after.md#be-14-終局後落子)、[BE-34](after.md#be-34-31-秒才回來不能重設原結局)。
   - BE-31 把同步暫停與落子防寫合併。同步回正確的 `paused` 仍可能接受並保存第 2 手，反之也可能同步錯報 `playing` 卻拒絕落子。DB-05 已保護資料層的同步暫停，HTTP 的 presence 與落子拒絕仍須各自對應意圖與 Red。BE-43 同時驗 POST 與 GET，GET 讀後續期與 POST 成功後續期亦是可各自發生的錯誤。見 [BE-31](after.md#be-31-5-秒暫停拒絕合法輪次的落子)、[BE-43](after.md#be-43-聊天不構成確認在線)。
   - BE-38 只有房內兩方讀取，無法偵測房外讀到訊息，SC-005 的完整保護見 FE-10。BE-43 只驗回 200 和時間、棋步等不變，故成功回應卻沒保存訊息仍會通過，FR-012 應引用有訊息內容及順序斷言的案例。介面表 D3 只列 US2，但 US3 BE-43～48 實際使用 D3。見 [需求涵蓋](after.md#需求涵蓋)。
   - BE-19 的等待前提可觀察清準備；但 US1 旅程順序中的 FE-03 重複使用已關房和雙席等候房，未指定如何由公開環境或具名瀏覽器 Fixture 建立。BE-16～18 前置棋序也未指定各前置落子的操作識別，可能與終手重用。以同一 ID 送不同手會先得到 `OPERATION_CONFLICT`，無法驗終手。已驗算所列四向連四、42 手和局與第 42 手連四，以及聊天字串的 100／101 碼位，這些輸入值未見錯誤。見 [Fixtures](after.md#fixtures)、[測試案例](after.md#測試案例)。

其餘核對：12 個介面編號、名稱、端點類型及分組與 plan 相符，測試命令有來源。三個 User Story 各有一條 Acceptance Journey，NFR-001 單次 ≤2 秒斷言有原規格依據。未使用正式文件產出或格式查核階段。
