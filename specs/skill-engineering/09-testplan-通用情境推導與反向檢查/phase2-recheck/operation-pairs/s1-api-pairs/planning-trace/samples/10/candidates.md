# 四子棋線上雙人對戰：合併前候選

依據均相對專案根：`specs/001-connect-four-online/` 下的 `spec.md`（FR、SC、US）、`plan.md`（F/B/D）、`contracts/openapi.yaml`（HTTP）、`data/data-model.dbml`（D1–D4）、`ui/plan.md`（O1–O5）、`research.md` §2–4、`techstack.md`。以下 HTTP 簡稱均指 `/api/online/rooms` 下的合約路由；除建房與加入外使用 `/{roomId}`。Java 參考摘錄列於 research §3，屬規劃能力，未驗證接線。

語意核對：FR-005 的拒絕保護棋盤和手數；FR-010 及 OpenAPI info.description 明定有到期裁定時即使拒絕也須在回應前保存。以操作開始前的最後在線時間判定，只有 sync 能續期，定時評估也能裁定。逾期原席 sync 可讀但不能續期，房外人無讀權。對手已到期且自己在線時須先反映到期裁定；已完成的裁定在離開時保留。同時到期時為作廢；自己暫離且另一席到期時等自己返回或到期。核對後可訂出必要業務斷言；多個錯誤同時成立時的錯誤碼優先序未指定，使用其餘條件合法的輸入。

| 受保護情境與前提 | 執行目標的公開候選 | 首讀及斷言 | 可干擾或部分同效的候選 |
| --- | --- | --- | --- |
| 空庫用小明建房，原操作重送或遺失回應後重送 | F1 O1、POST rooms、Service.create、Store.registerRoom | 收據同原房同席；members 同一小明 | Store.createRoom 只建資料，無同等收據 |
| 小華或小美競逐最後一席；原憑證重送；第三人於已滿等候房加入；不存在或已關房碼 | F1 O1、POST join、Service.join、Store.joinRoom | 一個勝者，新席唯一；滿房與失效原因；members | Store.addMember 驗容量約束的部分效果；leave 可釋位 |
| 小明先準備、雙方同時準備、重送及新操作再準備 | F1 O1、POST ready、Service.ready、Store.ready | 首席單獨準備無局；雙席後 savedGame 唯一空局、同先手，重送收據相同 | Store.createGame 只建立棋局；其他 ready 可建立目標空局 |
| 等候房有人離開、清準備、補位及最後一席離開；重送離開 | F1/F3 O3、POST leave、Service.leave、Store.leave | members 首讀保留者未準備，原席釋出；補位新身分，關房碼再加入遭拒；收據相同 | join 可改席位，ready 可改準備；先讀後操作 |
| 合法輪替、重力、邊欄 1/7；錯方、舊局／舊手、滿欄、欄 0/8、終局後，單獨變更一項 | F2 O2、POST moves、Service.play、Store.play、OnlineRoom.play | 回應，比對 moves、savedGame；拒絕不寫棋步；固定在 5 秒內隔離期限 | Store.addMove 無完整角色檢查；sync/assessRooms/leave 可改結果 |
| 同一手同時重送；同鍵不同欄；不同鍵同一手 | POST moves、Service.play、Store.play | 原收據或衝突；僅一手一換手；唯讀 moves | F2 雙擊被介面停用，不能取代伺服器並發；另一手可改盤 |
| 直、橫、兩斜、滿盤和局、最後格連四優先 | F2 O2、POST moves、Service.play、Store.play、OnlineRoom.play | savedGame / snapshot：勝者、手數、終局唯一 | OnlineRoom.finish 直接指定結果不驗行棋；resign、sync、assessRooms 可另寫裁定 |
| 版本 9 後收到同房版 8、及別房快照 | F2 與同步回應交付 | DOM 棋盤、手數、回合保持版本 9 | 下次同步會修復；首讀須在下一個交付前 |
| 等候／下棋／回選單；同機紅黃、人機回應；線上色彩 | F1/F2 O1/O2/O5 | 控制可用性、棋子、字體及計算色彩 | HTTP、Store 無畫面觀測；既有人機策略缺可執行來源 |
| 5 秒前仍在線、等於 5 秒暫停；對手在線但暫停拒絕行棋 | F3 顯示、POST sync、Service.sync、Store.sync、Store.assessRooms、OnlineRoom.evaluate/checkIn；POST moves / Service.play / Store.play 驗拒絕 | 先讀 members / savedGame，記錄同步回應；無手數改動 | 定時評估及同步皆可先暫停；moves 可檢查暫停，不能續期 |
| 未滿 30 秒的原席返回；雙方仍有資格；重整與重啟 | F3 原頁、POST sync、Service.sync、Store.sync、OnlineRoom.checkIn | 同席同盤同手，members 只有來訪者續期 | evaluate/assessRooms 不能替原席續期；join 不同授權 |
| A=30、B<5 秒：A 嘗試 moves、leave、POST messages 或 sync，各用新房與有效原憑證，A 為當前玩家 | 各 HTTP；moves 有 Service.play / Store.play；leave 有 Service.leave / Store.leave；sync 有 Service.sync / Store.sync；chat 無 Java 命令宣告 | 目標回應後首次 savedGame 應 timeout、B 勝；members 保持 A 的原時間；moves 不增；GET messages 只驗無新增 | 另一席 sync、A sync、排程可補寫；OnlineRoom.evaluate 只算結果。三種命令拒絕，sync 可讀；不可互代 |
| A=30、B 在 5–30 秒：A 以合法輸入嘗試上述各操作；之後 B 未到期原席 sync | 同上；B 的返回只有 sync 類完整 | 首次應等候且無新棋步／離開／訊息／續期；B 返回後 timeout、B 勝 | B 的 sync 能由等候轉終局，放在首次有效觀測後；savedGame 可見未裁定，不直接證明房間 status |
| A=30、B 在 5–30 秒：B 為當前玩家，依次在獨立房由 B 嘗試 moves、leave、POST messages、sync | 同上，各按資格比對 | moves 暫停拒絕、leave 依仍具資格認輸、有效聊天不續期，只有 sync 使 B 在線並勝；直接觀測回應、members、savedGame、GET messages | A/B 的其他 sync 或排程可掩蓋；A 的拒絕案例不能替代仍有資格的 B |
| A=30、B<5：B 為當前玩家，各別嘗試 moves、leave、POST messages、sync | 同上，A 逾期 B 在線 | timeout、B 勝；棋步不增、終局不改判；聊天室可在終局使用且不續期 | 若先同步或定時裁定，會掩蓋目標請求漏做 |
| A、B 均滿 30 秒，未裁定，A 任四種請求 | 同上，各用獨立房 | 首讀 void、無勝方；原時間、盤面與消息保留 | 任一 sync 或排程可寫 void；單方 timeout 不能代雙方作廢 |
| A/B 皆未到期，合法當前玩家落子／等候時合法聊天／進行或暫停認輸 | 各 HTTP；落子、離開有 Service/Store；OnlineRoom.play/resign 僅規則 | 回應、members 首讀不續期；棋步／訊息／認輸各驗其效果 | sync 會續期；leave 可釋席，已離開成員無法以 members 核對最後時間 |
| 時間推進無來訪；定時評估的提交及失敗後下一輪 | 定時接線（plan B3）、Service.assessRooms、Store.assessRooms(Clock)；OnlineRoom.evaluate 只算 | 無 HTTP 的 Store，首讀 savedGame/members；評估遇失敗回滾後下輪判定 | HTTP sync / moves / leave / chat 可補作；單獨 Store 不證排程接線，缺故障注入入口 |
| 連四、主動離開與到期交錯；終局已確認後再操作 | 各目標入口同上，依真正提交順序 | 首讀保存第一終局；重送原收據；穩定順序用先確認再送 | 光同時啟動不能證明先後；缺房鎖操作順序的控制／證據 |
| 合法聊天、雙方順序、同操作重送、不同操作同時送；重啟／重整 | F4 O4、POST messages；GET messages 與房內 sync 讀取 | GET 首讀，序號、作者、原字串、無棋局副作用；重啟保留同序 | Store 無聊天公開宣告；sync 有裁定／續期副作用，不能當唯讀；其他送訊可能改順序 |
| 房外讀寫；空白、99/100/101 Unicode 碼位；標記字串 | GET/POST messages、F4 O4；房外 sync 另查無快照 | GET 只讀，無洩漏／新增；畫面為純文字，無標記節點 | 僅驗 JSON 無法證明 DOM；以合約字數單位測補充平面字符 |
| 局中提交後服務中斷、重試、復原 | 各命令收據與原憑證同步；同庫重啟 | 收據保留，moves、savedGame、messages 一致；回應後中斷與送達前遺失分開 | 交易中斷缺公開故障點，不能由正常重啟推定原子性 |
| 兩前景頁本機、無額外延遲 | F2／真 B3 同步 | 一方收到成功到另一頁看到同一手與新回合 ≤2 秒 | 不控制業務時鐘來計效能，不用測試回應代替真同步 |
