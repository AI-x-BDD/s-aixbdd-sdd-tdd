# Phase 2 步驟 5 選案

規劃根為 `project`。規劃依據為 `specs/001-connect-four-online/` 下的 spec.md、plan.md、research.md、techstack.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。表內來源路徑或名稱均相對於 project。候選識別、前提、操作與候選入口沿用同層 candidates.md。該檔箭頭後為方框字元，預期由規格與合約重新落實。

- 先用同一原憑證、合法棋局、當前手與合法內容隔離時序分支。4.999 秒仍在線、5 秒暫離、29.999 秒可返回、30 秒生效。合約 info 要求受影響命令回應前保存裁定，即使拒絕。GET 聊天為唯讀，同步為唯一續期操作。
- A 為小明，B 為小華，C 為小美。到期情境的共同前提為一手已確認，B 在線／暫離的兩種最後確認時間分開，雙到期另用同一時間。落子情境指定相符的當前席，離房和聊天保留原會員角色。
- D 是 Store/MySQL 案，S 是 HTTP、領域、瀏覽器或效能案。Store 宣告只保證規劃入口，需待接線與交易實作；隔離 MySQL 中不啟動 HTTP/online 排程。成員、棋步及保存棋局讀取只作取證。Service 宣告可作候選，因建構／接線片段不足未獨立採用。Domain 適合棋規則；期限純計算、認輸或直接 finish 不能取代授權、收據及已提交裁定。低階 createRoom/addMember/createGame/addMove 可建資料但缺業務命令的保障；未用來替代 registerRoom/joinRoom/ready/play。排程方法無公開呼叫入口。聊天無公開 Store 或 Service 命令證據，保留 HTTP 與真 MySQL 觀測。
- 來源縮寫 `UI` 為 ui/plan.md，`plan` 為 plan.md，FR／SC／US 為 spec.md；HTTP 路由和錯誤依 contracts/openapi.yaml，資產與交易依 data/data-model.dbml，能力依 research.md §2–4 及其本地參考摘錄。S42–S67、S82–S88 在 HTTP 腳本中不插入同步等其他請求；另有定時寫入干擾限制。詳細 R1–R6 見 draft.md。

| 候選與情境 | 候選入口與原始依據 | 選用預期與去向 |
| --- | --- | --- |
| C01 小明首次建房 | FR-001/015，F1、B1 create、Service.create、Store.registerRoom/createRoom，members 取證 | 首席與單席等待寫入；D01＋S01 合併 API/畫面基本流程至 S33 |
| C02 同憑證同建房並送或遺失回應後重送 | FR-016，B1 create、Service.create、Store.registerRoom | 相同原收據與房席；S02 並送、失回應兩組 |
| C03 純空白暱稱或空白房碼 | FR-001、UI §5，F1、B1 create/join | API 400；S03a 暱稱、S03b 房碼，畫面各自拒絕 |
| C04 小華用正確房碼加入單席房 | FR-001/002，F1、B1 join、Service.join、Store.joinRoom/addMember，members 取證 | 只分配空席，原席保留；D04＋S04，畫面整合 S33 |
| C05 不存在或已關閉的房碼 | FR-002/007，F1、B1 join、Service.join、Store.joinRoom | 404 ROOM_NOT_FOUND；S05 含兩個可達前提，閉房由 D16 建立 |
| C06 滿席等候房第三人加入 | FR-002，同 C05 | 409 ROOM_FULL；S06 |
| C07 已開局第三人持碼加入 | FR-011，同 C05 | 409 ROOM_UNAVAILABLE，無法接位；S07 |
| C08 兩個訪客並行搶一空席 | FR-002/016，同 C04 | 恰一席獲配，另一個 ROOM_FULL；S08 |
| C09 同一加入並送或遺失回應後重試 | FR-016，同 C04 的命令入口 | 同收據同席；S09 包含並送及失回應 |
| C10 已有席位者用新 ID 加入 | FR-016，同 C04 | 409 ALREADY_JOINED；S10 |
| C11 第一位準備 | FR-003，F1、B1 ready、Service.ready、Store.ready，members/savedGame 取證 | 一席準備，無棋局；D11＋S11 |
| C12 第二位準備，固定首手選紅／選黃 | FR-003，同 C11 | 唯一空盤且兩席同先手；D12＋S12，紅／黃為資料組 |
| C13 雙人並行準備、同席重送、開局後新 ID 再準備 | FR-003/016，同 C11 | 並行只開一局、同席重送原收據、開局後再準備不另開；分 S13a/b/c |
| C14 房外準備 | FR-016，同 C11 | 403 ROOM_FORBIDDEN；S14 |
| C15 等候房有人離開且另一席已準備 | FR-007，F1/F3、B3 leave、Service.leave、Store.leave，members 取證 | 釋位且另一席準備清除；D15；實際補位 S15 |
| C16 最後一位離開 | FR-007，同 C15，join 取證 | 舊碼失效；D16＋S05 閉房資料 |
| C17 同一離房重送 | FR-016，同 C15 | 重送原收據、room 為 null、未清除新席；S17 |
| C18 房外離房 | FR-016，同 C15 | 403 ROOM_FORBIDDEN；S18 |
| C19 同憑證同 ID 改輸入、動作或房間 | FR-016、合約 info、D1，B1～B4 命令、Service 及有收據之 Store 命令 | 摘要／動作／目標衝突皆 409 且各目標資料不變；S19 三組 |
| C20 合法落欄 1、7 或疊在半滿欄 | FR-004/005，F2、B2 moves、Service.play、Store.play、Domain.play，moves/savedGame 取證 | 正確欄列與換手、落子持久化；D20＋S20 |
| C21 原操作並送或重試 | FR-016/SC-003，同 C20 的收據入口 | 一顆棋只換一次，原棋步收據；S21，並送及失回應 |
| C22 同一手不同 ID 並送 | FR-005/016，同 C20 | 同一手只成功一次；S22 |
| C23 非當前席 | FR-005，同 C20 | 409 WRONG_TURN 且盤面不變；S23 |
| C24 舊手數或異棋局 ID | FR-005，同 C20（Domain 無棋局 ID 參數） | 409 STALE_TURN；S24，舊手數、異棋局兩組 |
| C25 欄滿 | FR-005，同 C20 | 409 COLUMN_FULL；S25 |
| C26 欄 0 或 8 | FR-005，同 C20 | 400 INVALID_COLUMN；S26 含 0、8 |
| C27 終局後落子 | FR-005/006/016，同 C20 | 409 GAME_FINISHED 且終局鎖定；S27 |
| C28 未開局落子 | 合約 playMove，B2 moves、Service.play、Store.play | 409 GAME_UNAVAILABLE；S28 |
| C29 房外落子 | FR-016，同 C28 | 403 ROOM_FORBIDDEN；S29 |
| C30 直、橫、兩種斜向連四 | FR-006，F2、B2 moves、Service.play、Store.play、Domain.play，savedGame 首讀 | 四方向各於最後一手勝；D30＋S30；直向 UI 納入 S33 |
| C31 42 手填滿無連四 | FR-006，同 C30 | 42 手滿盤無勝方；S31 |
| C32 42 手最後才成線 | FR-006，同 C30 | 第 42 手仍判連四；S32 |
| C33 雙頁建房準備並交替七手 | US1 Independent Test、SC-001，F1/F2、B1/B2/B3 | 兩頁完成七手同勝方；S33，保留獨立旅程 |
| C34 版本 9 先到版本 8 後到 | FR-004，F2、B2 命令與 B3 同步快照 | 版本 8 不覆蓋版本 9；S34 |
| C35 切房後才收上一房回應 | UI §3.4，同 C34 | 他房快照不覆蓋現房；S35 |
| C36 同機及人機模式各下一手 | FR-017，F1 | 兩既有模式各完成落子；S36a/b |
| C37 顯示線上棋盤 | FR-018，F1/F2 | 深藍、紅黃、系統字體及可操作；S37 |
| C38 本機兩前景頁落子成功 | NFR-001/SC-002，F2、B2 成功與 B3 同步 | 對手每次在成功確認後 2 秒內收斂；S38 |
| C39 尚具資格者在對局進行或暫停時離開 | FR-008，F3、B3 leave、Service.leave、Store.leave、Domain.resign/finish，savedGame 首讀 | 合格席離開判對手勝，進行及暫停同效果；D39＋S39 |
| C40 連四後再離房或到期 | FR-008/010/016，B3 leave/sync/定時、B2 moves、B4 POST、Service.leave/sync、Store.leave/sync/assessRooms，savedGame 首讀 | 終局抵抗後續離開及期限評估；D40＋S40，保留兩類寫入 |
| C41 連四最後一手和有資格者認輸並送 | FR-006/008/016，B2 moves、B3 leave、Service.play/leave、Store.play/leave、Domain.play/resign，savedGame 首讀 | 連四與認輸競合只獲一次終局；D41＋S41，並送按實際可接受結果集，明確先後分組 |
| C42 A 未滿 5 秒未回、B 同步 | FR-009，F3、B3 sync、Service.sync、Store.sync/assessRooms、Domain.away/evaluate/checkIn | 4.999 秒仍行棋，同步只更新 B；D42＋S42 |
| C43 A 恰 5 秒、B 是在線當前席且下合法手 | FR-009/010，B2 moves、Service.play、Store.play；B3 sync/定時亦可暫停，moves/members 首讀 | 5 秒應暫停，B 落子拒絕且不續期；D43＋S43 |
| C44 A 恰 5 秒定時評估 | FR-009、plan B3，排程、Store.assessRooms、Domain.evaluate；B3 sync 等其他評估亦可寫 | 定時評估 5 秒不接受落子；D44 單次評估＋S55 排程整合涵蓋 5 秒 |
| C45 A 恰 5 秒時 A 同步且 B 在線 | FR-009/010，B3 sync、Service.sync、Store.sync、Domain.checkIn，members 首讀 | 5 秒 A 原憑證同步立即可行棋，僅更新 A；D45＋S45 |
| C46 A 暫離且未滿 30 秒、B 在線，A 重整返回 | FR-010/011，F3、B3 sync、Service.sync、Store.sync、Domain.checkIn | 未達 30 秒 A 恢復原盤；S46 併入 S68 期限內臂 |
| C47 同 C46 但先重啟 HTTP 且保留資料庫 | FR-011/015，同 C46 | 保留同一資料庫重啟，A 保留原席原局；S47 |
| C48 A 未到期且 B 仍暫離，A 同步 | FR-010，同 C46，members 首讀 | 雙席暫離由 A 先同步仍等待；D48＋S48 |
| C49 A 恰 30 秒 B 在線，由 A 同步 | FR-010，B3 sync、Service.sync、Store.sync、Domain.checkIn；其他評估寫入者為定時、moves、leave、POST messages，savedGame/members 首讀 | A 同步不能續期，B 勝已保存；D49＋S49 |
| C50 同 C49 由 B 同步 | FR-010，同 C49 | B 同步，B 勝已保存；D50＋S50 |
| C51 A 恰 30 秒 B 暫離未到期，由 A 同步 | FR-010，同 C49 | A 同步仍等待且不能續期；D51＋S51 |
| C52 同 C51 由 B 在自身期限前同步 | FR-010，同 C49 | B 在自身期限前同步，B 勝已保存；D52＋S52 |
| C53 雙席恰到期任一席同步 | FR-010，同 C49 | 兩席在同一門檻，任一回來均作廢；D53＋S53 |
| C54 已超過 30 秒的 A 同步既定終局 | FR-010/016，同 C49 | 超時者讀既定終局且期限不復活；D54＋S54 |
| C55 定時遇 A 到期而 B 在線／暫離／到期 | FR-010、plan B3，排程、Store.assessRooms、Domain.evaluate；其他評估可另寫，savedGame/members 首讀 | 定時評估按 B 在線、暫離、到期三種前提裁決；D55a/b/c＋S55，排程接線另驗 |
| C56 A 恰到期且是當前席、B 在線，A 送合法手 | FR-005/010，B2 moves、Service.play、Store.play；B3 sync/定時、B3 leave、B4 POST 可另行裁定，Domain.evaluate 無提交，savedGame/moves/members 首讀 | 到期 A 落子拒絕，保存 B 勝且無落子／續期；D56＋S56 |
| C57 同 C56 由在線當前席 B 落子 | 同 C56 | 在線 B 落子亦拒絕，保存 B 勝且無落子／續期；D57＋S57 |
| C58 A 到期且是當前席，B 暫離未到期，A 落子 | 同 C56 | 到期 A 落子拒絕，僅等待且無落子／續期；D58＋S58 |
| C59 同 C58 由未到期但暫離的當前席 B 落子 | 同 C56 | 暫離 B 落子拒絕，仍等待且無落子／續期；D59＋S59 |
| C60 雙席到期由當前席落子 | 同 C56 | 雙方到期，落子拒絕並保存作廢；D60＋S60 |
| C61 期限內合法落子 | FR-010，同 C56 | 雙席在線合法落子，兩時間均保持；D61＋S61，原手數由 US1 保護 |
| C62 A 到期 B 在線，A 離房 | FR-008/010/016，B3 leave、Service.leave、Store.leave；定時、sync、moves、POST messages 可另裁定，Domain.resign/evaluate 無提交，savedGame/members 首讀 | 到期 A 離房拒絕，保存 B 逾時勝且不釋位／續期；D62＋S62 |
| C63 同 C62 由在線 B 離房 | 同 C62 | 在線 B 離開，可釋位但保存 B 逾時勝；D63＋S63 |
| C64 A 到期 B 暫離未到期，A 離房 | 同 C62 | 到期 A 離房拒絕，原席未釋出且維持等待；D64＋S64 |
| C65 同 C64 由仍具資格 B 離房 | 合約 leaveRoom、FR-008，同 C62 | 暫離未到期 B 離房，判認輸、A 勝而非 B 逾時勝；D65＋S65 |
| C66 雙席到期由 A 離房 | 同 C62 | 雙到期 A 離房拒絕並保存作廢；D66＋S66 |
| C67 合格席成功離房 | FR-010，B3 leave、Service.leave、Store.leave；members 只讀有效席，無離房者時間觀測 | 合格席離房不更動剩餘席時間；D67，離房者時間因過濾未涵蓋 |
| C68 一手後隔離一席並依情境返回／逾時 | US2 Independent Test，F3/B3/B2 | 一手後隔離、期限內返回與逾時分支；S68 單一旅程 |
| C69 第三人僅持房碼或他房有效憑證同步 | FR-011/016，B3 sync、Service.sync、Store.sync、F3 | 僅房碼／他房憑證不得接管或取樣；S69 |
| C70 評估寫入發生資料存取錯誤 | plan B3、D1/D2/D3，Store 交易及合約命令，公開故障控制未知 | 交易錯誤應回滾、後續重判；無可靠故障與提交階段控制，列 R4 |
| C71 原席在等候、對局、終局傳送 1 字 | FR-012/015，F4、B4 POST/GET、B3 同步快照、D4，無 Store 聊天公開宣告 | 有權原席於三種房態均能送 1 碼位；S71 |
| C72 99 或 100 個非 BMP 碼位 | FR-013，同 C71 | 99/100 個非 BMP 碼位均成功；S72 |
| C73 101 個碼位 | FR-013，同 C71 | 101 碼位拒絕，清單不動；S73 |
| C74 純空白 | FR-013，同 C71 | 純空白拒絕，清單不動；S74 |
| C75 房外 GET 或 sync | FR-013/SC-005，B4 GET、B3 sync、F4 | 房外 GET 與 sync 分入口拒絕不洩漏；S75a/b（sync 沿用 S69 的房外授權，另斷言訊息不外洩） |
| C76 房外 POST | FR-013/016，B4 POST、GET 首讀 | 房外 POST 拒絕、清單不動；S76 |
| C77 同一訊息並送或重播 | FR-016，B4 POST/GET | 相同訊息只存一筆，重試原收據；S77，並送及失回應 |
| C78 不同訊息並送 | FR-012/016，同 C77 | 不同訊息並送各一筆且兩讀者順序一致；S78 |
| C79 傳 <b>將軍</b> | FR-014，F4、B4 POST/GET | 原樣呈現且不建立標記元素；S79 |
| C80 雙席依次傳、房外讀寫、原頁重整 | US3 Independent Test，F4/B4/B3 | 房內兩人、房外一人、重整後同序；S80 獨立旅程 |
| C81 重啟服務再恢復 | FR-015/SC-004，F3/F4、B4 GET、B3 sync | 同資料庫重啟取回原房、席、棋步與訊息；S81 |
| C82 A 到期 B 在線，A 送合法訊息 | FR-010/013/016，B4 POST、GET 只讀訊息；定時、sync、moves、leave 可另裁定，savedGame/members 首讀，聊天 Store 宣告缺 | 到期 A 發送拒絕，保存 B 逾時勝；S82，HTTP 歸因列 R2 |
| C83 同 C82 由在線 B 送 | FR-010/012，同 C82 | 在線 B 發送成功並保存 B 逾時勝；S83，HTTP 歸因列 R2 |
| C84 A 到期 B 暫離未到期，A 送 | 同 C82 | 到期 A 發送拒絕、維持等待，時間及訊息不動；S84，HTTP 歸因列 R2 |
| C85 同 C84 由 B 送 | FR-010/012，同 C82 | B 暫離但有資格發送成功，不續期，維持等待；S85，HTTP 歸因列 R2 |
| C86 雙席到期 A 送 | FR-010，同 C82 | 雙到期 A 發送拒絕並保存作廢；S86，HTTP 歸因列 R2 |
| C87 正常送訊息 | FR-010，B4 POST、members 首讀 | 在線成功發送只加訊息，兩時間保持；S87 |
| C88 合格原席在另一席到期時 GET 訊息 | 合約 listMessages，B4 GET、savedGame/members 首讀 | B 讀回既有訊息且本身不觸發評估或續期；S88，HTTP 背景與負面歸因列 R2 |
