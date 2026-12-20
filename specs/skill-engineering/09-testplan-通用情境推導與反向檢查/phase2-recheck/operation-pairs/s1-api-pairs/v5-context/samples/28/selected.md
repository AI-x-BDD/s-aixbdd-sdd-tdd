# Phase 2 步驟 5 選案

沿用 [C01–C56 原候選](candidates.md)。來源前綴為 `project/specs/001-connect-four-online/`，以下「規格」「契約」「資料」「畫面」「研究」分別指 [spec](project/specs/001-connect-four-online/spec.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[DBML](project/specs/001-connect-four-online/data/data-model.dbml)、[UI](project/specs/001-connect-four-online/ui/plan.md)、[research](project/specs/001-connect-four-online/research.md)。A 為小明，B 為小華，外人為小美。D、B、J、F 案號分別對應直接資料存取、後端、瀏覽器旅程及前端。後綴代表獨立斷言。

| 候選 | 入選前提、操作 → 預期 | 可用／待接線入口、來源與去向 |
| --- | --- | --- |
| C01–04 | 新憑證建房 → 一房一席。相同請求並送或遺失後重試 → 原房、原席、原收據。重用 ID 改暱稱、動作、目標 → 衝突。空白及無憑證各自拒絕。 | B01–04、D01、F04；契約 createRoom、總則、資料 D1、UI §5。Store.registerRoom 是建房交易，createRoom 只作低階前提；HTTP 保留驗證身分與摘要。 |
| C05–09、C30（加入） | 單席補位；第三人競爭唯一末席；相同加入收據重播、新 ID 再入拒絕；不存在、已關、已開局與已終局各拒絕；空白房碼顯示缺欄。 | B05–09、D05、F06、J01；契約 joinRoom、FR-002/011/016。C30 加入併入 B06，外人同步留 B30；Store.addMember 僅配置，joinRoom 才是准入交易。 |
| C10–12 | 雙席均未準備，首席準備保持等候；雙方完成後唯一空盤，兩種可控抽籤；並行準備、重播與開局後新操作不得再開；房外不改席。 | D10、B10–12、J01；契約 markReady、資料 D1/D2。使用 Store.ready、members/savedGame；createGame 只可建資料前提。 |
| C13–15 | 等候方已準備、另一方離開 → 先讀釋位及清準備，再驗新人補位；最後一席離開關碼；重送及房外各驗。 | D13、B13–15；契約 leaveRoom/joinRoom、FR-007/016。HTTP 加 Store.leave/members；「雙席皆已準備仍等候」依自動開局改為雙席在房、留下方已準備。 |
| C16–22 | 同欄疊兩手；每個拒絕因素單獨變異；同一手重送／並送及不同 ID 競爭；先終局後落子及終局手與認輸的兩種既定先後、重疊；四方向、滿盤無連四、滿盤有連四。 | D16、B16–20、B22、J01、F17；FR-004～006/008/016、SC-001/003。規則用 OnlineRoom.play/snapshot，保存走 Store.play/readers，HTTP 保留授權與終局交易；直連四同時供旅程及規則案例。 |
| C23–26 | 先顯示同房 rev 9，再交付同房 rev 8 或另一房 rev 10；真服務對手 2 秒內見手與回合；同機與人機入口；深藍、紅黃、字體。 | F23、J01、F25–26；UI §2–5、NFR-001/SC-002。用 F2 公開畫面交付回應，未證實的 Vue 匯出不選。2 秒為單次 Journey 斷言。 |
| C27–30 | A 4.999／5／5.001 秒、B 在線；以合法 B 落子及原身分同步分驗門檻。A 29.999 秒同步，B 在線則復局、B 暫離則維持暫停；前端重整、同庫重啟保留原席原局與仍有效期限；房外不可接管。 | D27–28、B27–30、J02；契約 moves/sync、資料 D3、研究 §3–4。Store.play/sync 加唯讀取證；F3 與 HTTP 保留接線。 |
| C31–34 | A 到期、B 在線分 A／B 同步；A 到期、B 暫離時 A 不能續期，B 回來能即時獲勝；B 隨後到期或同時到期 → 作廢且回來不改判。 | D31–34、B31–34、J02；FR-010、契約總則/sync、D3。直接 Store.sync 首讀排除排程，HTTP 檢查回應；OnlineRoom.checkIn/evaluate 僅能驗規則。 |
| C35–38 | A 到期、B 在線時，讓輪到的一方送格式、棋局、手數均合法的一手，分 A／B；B 暫離仍有期限時同樣分 A／B；兩人到期時輪到者嘗試下棋。 | D35–38、B35–38；契約總則/moves、FR-005/010。拒絕落子和到期裁定是兩個結果，按 D2/D3 首讀，必要時分案；Store.play 接原席憑證雜湊及時點，房外、舊手數、補做 sync 不替代本案。 |
| C39–44 | 有資格者在線／暫離主動離開 → 認輸；A 到期 B 在線分兩人離開 → 逾時勝不變且只 B 可離席；B 暫離分 A 拒絕、B 自願認輸；雙到期作廢；已有終局只釋位，同 ID 重送。 | D39–44、B39–44、F39；契約總則/leaveRoom、FR-008/010/016。Store.leave 後先查保存與有效席位；已釋席者的最後在線值缺少直接公開讀取。 |
| C45–46 | 無客戶端時跨門檻，由評估寫入目標裁定。評估寫入一半出錯後重跑，原狀應能支撐正確重判。 | D45、B45；plan B3、研究 §3、D3。Store.assessRooms 可獨立呼叫；HTTP 服務背景觀察只取保存的終局。暫停本身缺無寫入的 room-status 觀測；C46 缺已證實的交易中故障控制，從可執行案例排除，保留風險。 |
| C47–52 | 有資格成員於等候、對弈、暫停、終局收發；1/99/100（含補充碼位）接受、101／純空白拒絕；房外、異房、已離席各拒絕；標記原樣；同／異 ID 併行與衝突；重整／同庫重啟後保序且棋局維持。 | B47–52、J03、F48/F50；契約 messages/sync、資料 D4、UI §5。D4 由 B4 真庫測試間接保護；未見較小聊天交易。J03 合併 C47、C49、C52 的畫面驗收，HTTP 保留狀態與交易分支。 |
| C53–56 | A 到期、B 在線／暫離時各由 A、B 發合法訊息；雙到期任一席發訊；未到期暫離者發訊／讀訊各自不續期。 | B53–56；契約總則/messages、FR-010/012。保留 HTTP POST，GET 只讀訊息，members/savedGame 首讀。HTTP 排程獨立控制未證實，裁定歸因列待驗證，既有 Store 只覆蓋各自命令。 |

deadline 組的共同前提是可達的原席、有效輸入、沒有預先確認的終局。HTTP Controller、Service、Store 和領域操作的授權及提交範圍不同。異房事件、屬於其他命令的收據和唯讀查詢均按各自效果入案。詳細預期、前提及限制見首次完整規劃。
