建房：C01 小明持新憑證以暱稱建房 → 新房碼、唯一席位、等候 ｜ FR-001、FR-015、契約 createRoom；F1、Controller HTTP、Service.create、Store.registerRoom，createRoom 僅作持久化前提，members 首讀；
C02 小明同一建房操作重送、回應遺失後重試或並行 → 同房與原收據 ｜ FR-016、契約總則；HTTP、Service.create、Store.registerRoom；
C03 小明同操作識別改暱稱或改動作／目標 → 操作衝突，既有成果不變 ｜ FR-016、契約總則、D1；HTTP、Service.create/join/ready/play/leave、Store 有收據的命令；
C04 小明暱稱空白，或未帶憑證 → 分別拒絕且不建房 ｜ FR-001、契約 createRoom、UI §5；F1、HTTP，Service.create 候選
加入：C05 小華對一席房輸入房碼 → 取得唯一空位 ｜ FR-001、FR-002、契約 joinRoom；F1、HTTP、Service.join、Store.joinRoom（addMember 只寫席位），members 首讀；
C06 房滿第三人、已關房碼、不存在房碼、已開局與已終局的加入 → 拒絕相應資格，舊席不變 ｜ FR-002、FR-011、契約 joinRoom；F1、HTTP、Service.join、Store.joinRoom；
C07 小華與小美競爭最後一席 → 一個新席、另一人拒絕 ｜ FR-002、FR-016、D1；HTTP、Service.join、Store.joinRoom、members 首讀；
C08 小華同憑證同 ID 重送／並送加入及另 ID 再加入 → 原席收據／已在房內 ｜ FR-016、契約 joinRoom；HTTP、Service.join、Store.joinRoom；
C09 小華房碼空白 → 缺少提示 ｜ FR-001、UI §5、契約 joinRoom；F1、HTTP
準備：C10 首席準備、次席準備及先手兩種抽樣 → 一席不開局、雙席一局空盤及一致先手 ｜ FR-003、契約 markReady；F1、HTTP、Service.ready、Store.ready，createGame 不等於準備，members/savedGame 首讀；
C11 雙席同時準備、同命令重送及開局後新準備 → 只一局，重送原收據 ｜ FR-003、FR-016、D1–D2；同 C10；
C12 房外對真房準備 → 拒絕且無準備變更 ｜ FR-016、契約 markReady；HTTP、Service.ready、Store.ready、members 首讀
等候離開：C13 已準備雙席一方離開並由小美補位 → 釋席、清除準備、同房可補位 ｜ FR-007、契約 leaveRoom；F1、HTTP、Service.leave、Store.leave，members 首讀、join 會改席；
C14 最後一席離開後重入舊碼 → 舊碼不可加入 ｜ FR-007、契約 joinRoom/leaveRoom；F1、HTTP、Service.leave/join、Store.leave/joinRoom；
C15 等候離開同 ID 重試或房外離開 → 原收據且無快照／拒絕且不釋位 ｜ FR-016、契約 leaveRoom；HTTP、Service.leave、Store.leave、members 首讀
行棋：C16 先手第 1 手第 1 欄、次手同欄 → 重力到底與疊高，逐手換人 ｜ FR-004、FR-005；F2、HTTP、Service.play、Store.play、OnlineRoom.play，addMove 不含完整業務，moves/savedGame 首讀；
C17 活棋單獨改落子者、手數、棋局識別、滿欄、欄 0／8、場外身分或未開局 → 對應拒絕且無新棋 ｜ FR-005、FR-016、契約 playMove；HTTP、Service.play、Store.play、OnlineRoom.play 僅規則子集，F2 也可驗禁用，moves/savedGame 首讀；
C18 相同第 1 手並行／遺失回應後重送 → 原棋步、只存一手 ｜ FR-016、SC-003；HTTP、Service.play、Store.play、moves/savedGame 首讀；
C19 第 1 手相同玩家、不同 ID 合法競爭 → 一手成功、另一拒絕 ｜ FR-005、FR-016；HTTP、Service.play、Store.play、moves 首讀；
C20 終局後送新操作，或終局手與認輸先後交錯 → 鎖盤且唯一終局 ｜ FR-005、FR-006、FR-008、FR-016；F2、HTTP moves/leave、Service.play/leave、Store.play/leave、OnlineRoom.play/resign，savedGame 首讀
棋局終止：C21 七手直連四、同房同勝方 → 共用唯一棋局且鎖盤 ｜ FR-001、FR-003、FR-004、FR-006、SC-001；F1/F2 雙頁、HTTP moves/sync、Service.play/sync、Store.play/sync、OnlineRoom.play；
C22 橫連四、兩斜向、直連四、無連四的第 42 手、同時填滿有連四的第 42 手 → 各方向獲勝／和局／連四優先 ｜ FR-006；OnlineRoom.play、HTTP moves、Service.play、Store.play，snapshot/savedGame 首讀
同步顯示與模式：C23 同房先收 revision 9 再收 8，或收到另一房較新快照 → 保留同房新盤、手數及回合 ｜ FR-004、UI §3.4、§5；F2 畫面、前端狀態（未見匯出宣告），HTTP sync 產生狀態；
C24 兩個本機前景頁面確認一手 → 對手兩秒內見棋與回合 ｜ NFR-001、SC-002；F2 與 B3 真服務；
C25 同機雙人落子與人機走棋 → 原輪替與人機輸入限制 ｜ FR-017、UI §4；F1 模式入口；
C26 線上初局與前兩手 → 深藍背景、紅黃棋與指定字族 ｜ FR-018、UI §2；F1/F2 畫面
5 秒暫停與 30 秒前返回：C27 A 最後在線經過 4.999 秒、5 秒、5.001 秒且 B 在線，B 行棋或同步 → 門檻前可走、達門檻後等候且拒絕落子 ｜ FR-009、契約 moves/sync、D3；F2/F3、HTTP、Service.play/sync、Store.play/sync/assessRooms、OnlineRoom.evaluate/checkIn/play，members/savedGame 只讀，排程可搶先；
C28 A 暫離後在 29.999 秒原憑證同步，B 在線或仍暫離 → 續期，同時在線才續局 ｜ FR-010、FR-011、契約 sync；F3、HTTP、Service.sync、Store.sync、OnlineRoom.checkIn，評估／排程可改裁定，members/savedGame 首讀；
C29 已下一手，原頁重整及同庫 HTTP 重啟後原憑證同步 → 原席、棋局、棋步、回合及尚存的期限 ｜ FR-011、FR-015、SC-004、研究 §3–4；F3、HTTP、Service.sync、Store.sync，members/savedGame 首讀；
C30 房外只有房碼向原房同步或加入 → 不得接管原席 ｜ FR-011、FR-016、契約 joinRoom/sync；F1/F3、HTTP、Service.join/sync、Store.joinRoom/sync
30 秒到期並裁定：C31 A 在 30 秒到期、B 在線且尚未裁定，A 或 B 同步 → B 逾時勝，A 可讀但不續期，B 同步可確認自己的在線 ｜ FR-010、契約總則/sync、D3；HTTP、Service.sync、Store.sync，Store.assessRooms／排程及其他期限命令也是寫入者，OnlineRoom.checkIn/evaluate 只驗狀態規則，savedGame/members 首讀；
C32 A 已到期、B 暫離未到期，A 於 30 秒及之後同步 → 等候，A 時間不變，尚無勝方 ｜ 同 C31；
C33 A 已到期、B 暫離未到期，B 同步回來 → B 續時且 B 逾時勝 ｜ 同 C31；
C34 A 已到期、B 也在 30 秒到期或雙方同時到期 → 作廢、無勝方、返回不改判 ｜ 同 C31，Store.assessRooms 也可獨立執行，savedGame/members 首讀；
C35 未提交逾時裁定，A 到期且 B 在線，A 發出原本輪到自己的合法落子 → 拒絕且仍須在回應前存 B 逾時勝，不增棋、不續時 ｜ FR-005、FR-010、契約總則/moves；HTTP、Service.play、Store.play，sync/assessRooms/其他期限命令可另寫，savedGame/members/moves 首讀；
C36 未提交裁定，A 到期且 B 在線，輪到 B 合法落子 → 拒絕落子並存 B 逾時勝，不增棋、不續時 ｜ 同 C35；
C37 A 到期且 B 暫離未到期，原本輪到 A 或 B，合法落子 → 不落棋、不續時，仍等候 ｜ 同 C35，依角色分辨資格拒絕與暫停拒絕；
C38 兩人皆到期且未裁定，原本輪到的成員合法落子 → 拒絕並存作廢 ｜ 同 C35
離開與期限：C39 未到期對局成員在線或暫離時主動離開 → 認輸、對手獲勝、鎖盤，離開不確認在線 ｜ FR-008、FR-010、契約 leaveRoom；F3、HTTP、Service.leave、Store.leave、OnlineRoom.resign，members/savedGame 首讀；
C40 A 到期 B 在線尚未裁定，A 或 B 送離開 → A 無權離開，B 可離開，逾時勝者 B 均須已保存，不能改判認輸 ｜ FR-008、FR-010、契約總則/leaveRoom；HTTP、Service.leave、Store.leave；sync/assessRooms/其他期限命令亦能裁定，savedGame/members 首讀；
C41 A 到期 B 暫離未到期，A 離開 → 否決且仍等候 ｜ 同 C40；
C42 A 到期 B 暫離未到期，B 主動離開 → 依仍具資格離開規則認輸並存對手勝，B 未以離開恢復在線 ｜ 同 C40；
C43 雙方皆到期，任一人離開 → 拒絕且保存作廢 ｜ 同 C40；
C44 先前已有勝負後離開和重送離開 → 只釋位、重送原收據、原裁定不變 ｜ FR-008、FR-016、契約 leaveRoom；HTTP、Service.leave、Store.leave，savedGame/members
定時評估：C45 沒有客戶端請求，時間跨 5 秒／30 秒且對手在線、暫離或亦到期 → 依時點保存暫停／逾時勝／等候／作廢 ｜ FR-009、FR-010、plan B3、研究 §3；排程→Service.assessRooms 呼叫證據、Store.assessRooms，OnlineRoom.evaluate 僅規則，sync/其他期限命令可另寫，savedGame/members 首讀；
C46 定時評估寫入錯誤後再評估 → 失敗交易回滾，下次按原在線時間裁定 ｜ plan B3、D3；Store.assessRooms，下游 JDBC 故障控制未證實，savedGame/members
聊天與權限：C47 房內原成員等候、對局、暫停且仍有資格、終局送合法文字，房內讀回 → 原文、暱稱及遞增順序，棋局不動 ｜ FR-012、FR-015、契約 messages；F4、HTTP POST/GET（GET 不寫在線），sync 也讀但可續期／裁定，未見聊天 Service/Store 方法；
C48 發送 1、99、100（含補充平面碼位）及 101 個碼位、純空白 → 合法邊界保存，無效各自拒絕且順序不動 ｜ FR-013、契約 messages、UI §5；F4、HTTP POST/GET；
C49 房外持房碼、其他房憑證或已離席舊憑證讀／寫 → 拒絕且零房內訊息 ｜ FR-013、FR-016、SC-005；F4、HTTP GET/POST，sync 可能洩漏，GET 亦可唯讀取證；
C50 原訊息字面含 <b>將軍</b> → 顯示為文字 ｜ FR-014、UI §5；F4、HTTP POST/GET；
C51 同訊息並送／回應遺失重試、不同合法訊息並送、同 ID 改字串 → 同操作一筆、不同操作各一筆且全房同序、衝突不增訊息 ｜ FR-016、D1/D4、契約 messages；HTTP POST/GET，無已確認聊天 Store 寫入口；
C52 兩人聊天後原頁重整或同庫重啟 → 兩人同順序、暱稱、內容及棋局，房外零則 ｜ FR-012、FR-013、FR-015、SC-004、SC-005；F4、HTTP GET/sync、Store.savedGame 首讀棋局，未見訊息 Store 公開邊界
發訊與期限：C53 A 到期 B 在線且尚未裁定，A 或 B 發合法訊息 → A 拒絕，B 可發，均須在回應前存 B 逾時勝，無人因發訊續期 ｜ FR-010、FR-012、契約總則/messages；HTTP POST，GET 只讀訊息，savedGame/members 只讀，sync/assessRooms/其他期限操作可另寫，無已確認較小發訊入口；
C54 A 到期 B 暫離未到期，A 或 B 發合法訊息 → A 拒絕，B 可發但仍等待且不續期 ｜ 同 C53；
C55 雙方皆到期尚未裁定時任一方發合法訊息 → 拒絕且保存作廢 ｜ 同 C53；
C56 未到期暫離者發訊或讀訊，另一人在線 → 發訊仍不續期，讀訊也不續期 ｜ FR-010、契約 messages；HTTP POST/GET，members 首讀
