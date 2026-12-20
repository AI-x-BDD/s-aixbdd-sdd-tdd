# 測試情境候選

專案相對路徑以 `specs/001-connect-four-online/` 為基準。業務依據為該目錄的 spec.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。能力依據為 plan.md 介面盤點、research.md §1–4、techstack.md 及其引用的 reference/connect-four 摘錄。方法存在與已能運行分別判定。

## 語意結論

- FR-005 及落子合約保護棋盤與手數，拒絕仍須先完成合約 info.description 所要求的 FR-010 到期裁定。孤立的非法行棋維持結果，遇獨立到期事件時結果按時間規則改變。即使回應只有錯誤，提交仍須在回應前完成。
- FR-009、FR-010、同步合約與 D3 都含等於。5 秒暫離、30 秒到期。到期者同步只讀結果，具資格者同步才更新本人時間。具資格者尚暫離，對方到期時先等待，返回後判其勝，未返且也到期則作廢。
- 暫停中的具資格者仍可主動認輸。先完成到期規則要求的裁定，若已有終局便保留。合法發訊息不更新在線時間，終局聊天依會籍及已到期身分的操作限制判定。衝突的錯誤碼排序欠明時僅斷言拒絕與必要狀態。相同請求重播原收據屬讀取既有操作結果。

## 前提與候選邊界

共同前提用小明、小華及獨立訪客小美。以公開入口建立席位、準備及合法棋步。以 T0=2026-12-13T00:00:00Z 起算；每個時點用獨立房。B1～B4 下稱 HTTP 對應端點。Store 為 OnlineRoomStore，Service 為 OnlineRoomService，Room 為 OnlineRoom。下表是合併之前的操作情境與全部已知相關公開入口。

| 情境與來源 | 操作候選 | 首讀、具體斷言 | 干擾與選擇 |
| --- | --- | --- | --- |
| 建房首次、回應遺失重送、同 ID 換暱稱/動作/房間，FR-001/016、D1 | F1、B1 rooms、Service.create、Store.registerRoom；Store.createRoom 僅建立原始房 | 同原房與席位，原收據，改值拒絕 | B1 驗 Bearer 與回應。registerRoom 驗收據提交；createRoom 不等價 |
| 加入不存在、關閉、空一席、雙席、開局、兩訪客爭一席、同請求重送，FR-002/007/011/016 | F1、B1 join、Service.join、Store.joinRoom、Store.addMember | Store.members 首讀；只有兩席，輸者無成員，舊房碼失效 | leave 會釋出席位，隔離其他訪客。addMember 僅資料準備 |
| 準備第一席、並行兩席、同 ID 重送、新 ID 再準備、先手兩種，FR-003/016 | F1、B1 ready、Service.ready、Store.ready、Store.createGame | Store.members/savedGame；第一席後無棋局，其後唯一空盤，兩人同先手 | 勿以 createGame 代替兩席準備 |
| 等候有剩席的離房、補位、最後離開、重送與舊憑證，FR-007/016 | F1、B3 leave、Service.leave、Store.leave | members 無離席者且剩席未準備；join 證明失效或可補位 | 應先讀狀態再補位；補位不能證明離房時已清準備 |
| 欄 1/7、0/8，欄高度 5→6→拒絕，錯方、錯手、錯局、終局後；FR-004/005 | F2、B2 moves、Service.play、Store.play、Room.play；Store.addMove 僅寫棋步 | moves/savedGame 確認拒絕前後保存棋步；合法落到底、換手一次 | 合法新步可掩蓋拒絕漏寫判定，不先同步；Room 無持久化與授權 |
| 直、橫、兩斜向、滿盤和局、滿盤同時連四、同手並行重送及不同 ID 競爭；FR-006/016、SC-001/003 | F2、B2 moves、Service.play、Store.play、Room.play | savedGame 精確手序、勝方；原收據一致；合法競爭至多增加一手 | 勿用 Room.finish 或 Store.addMove 取代實際裁定 |
| 較低 revision、他房回應及正常同步 2 秒，FR-004、NFR-001、SC-002 | F2、B3 sync、Service.sync、Store.sync | 兩個前景頁已確認手數與行棋方；晚到回應不能回退 | HTTP 無法單獨證明 DOM。控制回應順序，效能案使用無額外延遲 |
| 5 秒前、正好 5 秒、之後；對手已暫離，輪到在線者，FR-009 | F2/F3、B2 moves、Service.play、Store.play；B3 sync、Service.sync、Store.sync、Store.assessRooms、排程；Room.evaluate/checkIn | moves/savedGame；須拒絕且棋步保留；可見 paused 與提示 | 同步及排程可先暫停；獨立 Store.play 驗交易，HTTP 驗接線，領域僅驗時間計算 |
| 30 秒前回返、正好達限才回返、到期後回返；對手在線／暫離未到期／也到期，FR-010/011/015 | F3、B3 sync、Service.sync、Store.sync；Store.assessRooms 與排程；Room.checkIn/evaluate | members 首讀時間，savedGame 首讀結果；未到期得原位，已到期不得續期；依對手狀態 timeout/等待/void | 用同資料庫跨 HTTP 重啟查恢復；排程可先裁，Store.sync 單獨呼叫隔離 |
| 合法當前在線者在對手 30 秒時落子；到期者持有效原憑證且原是當前玩家落子；另一方暫離未到期需保持等待；FR-005/009/010/016 | F2、B2 moves、Service.play、Store.play、Room.play/evaluate；另可改寫者為 B3 sync、Service.sync、Store.sync、Store.assessRooms、排程及合法 leave/chat | 拒絕後首讀 savedGame+members；有在線對手則 timeout，兩方到期 void，尚無在線對手時先等；舊棋步、在線時間照舊 | 優先隔離 Store.play；有 tokenHash、原角色、關鍵手數與真交易。Room 無保存能力；HTTP 可能被排程掩蓋 |
| 仍具資格者在對手 30 秒時離房（在線或暫離），及到期者試離房（對手在線/暫離/到期）；FR-008/010/016 | F3、B3 leave、Service.leave、Store.leave；Room.resign/finish；同上改寫者 | savedGame+members；在線者的超時勝負優先於離房認輸，暫離仍具資格者離房按認輸；到期者拒絕且不釋席，保留正確裁定 | Store.leave 帶原身分可隔離。Room.resign 不能讀期限及保存 |
| 對手到期時發訊息：在線的發訊者、暫離但未到期的發訊者；到期發訊者且對手在線／暫離／也到期；FR-010/012/016 | F4、B4 messages POST；參考 Service/Store 無同義發送方法；GET messages 只觀測，sync/assessRooms/排程/其他命令可改寫 | GET 首讀訊息，Store.savedGame+members 首讀保存；合法發訊者按會籍，拒絕者不新增訊息，均不續期，應有裁定在回應前提交 | 保留 HTTP；排程無可靠隔離證據，不能歸因回應前裁定。GET 不可替代發送 |
| 早於期限的實際行棋、拒絕行棋、離房、發訊息（含暫離時仍具資格）及 GET 不續期；同步續期僅本人；FR-010 | B2/B3/B4、Service.play/leave/sync、Store.play/leave/sync；F2/F3/F4 | members 的 lastSeenAt 首讀；離房使該席不再由 members 可見，只能直接比仍在房者 | 排程與同步不得充當觀測。離席者時間缺可讀管道 |
| 正常認輸、暫停認輸、完成後離房、落子與裁定先後，FR-008/010/016 | F3、B3 leave、Service.leave、Store.leave、Room.resign；B2/Store.play、Store.assessRooms、sync 可另寫 | savedGame；先提交結果不可覆蓋，拒絕寫入維持原棋步 | 用公開操作控制提交次序，並行驗至多一個終局 |
| 主動評估 5 秒暫離、30 秒裁定、雙到期、評估交易錯誤後重試，plan.md 及 D3 | scheduler → Service.assessRooms → Store.assessRooms；Room.evaluate；另有 sync及命令可能先裁 | savedGame/members 先讀。成員紀錄給時間，並無唯讀房間狀態查詢能直接讀暫停；錯誤後不應留下半完成裁定 | Store.assessRooms 可隔離驗終局。排程啟用、實際順序及確定性故障注入尚無證據 |
| 訊息 1/99/100/101 個 Unicode 碼位、純空白、標記、錯房和無權讀寫、限房排序、重送及並行、重整／重啟，FR-012–016、SC-004/005 | F4、B4 POST/GET、B3 sync 為讀回及續局；參考無訊息 Store/Service | GET 順序/內容/暱稱，savedGame 首讀棋局不變，原頁確認純文字；同操作只一筆 | GET 不會重寫訊息或時間。sync 可能重作時間判斷；只在續局操作使用 |
| 既有模式及指定外觀，FR-017/018 | F1/F2 入口與畫面 | 完成同機輪替、人機回應、深藍 #0B1630、紅 #F76472、黃 #FFD15C、指定字體 | 無完整舊版人機行為基準，只做已公布回歸斷言 |
