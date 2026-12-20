建房 C01 新分頁以暱稱建房 →□□□□□□□□□□□｜ FR-001、FR-015；F1、POST rooms、Service.create、Store.registerRoom／createRoom（後者只做資料前置）；
C02 同憑證同建房請求重送含遺失回應 →□□□□□□□□□□□□□□□｜ FR-016、合約 info；POST rooms、Service.create、Store.registerRoom
入房 C03 第二名用有效碼補位 →□□□□□□｜ FR-001；F1、POST join、Service.join、Store.joinRoom／addMember（後者無准入等價證據）；
C04 等候房兩席已有第三人加入 →□□□□□□□□□□□□□□□□□｜ FR-002；同 C03；
C05 不存在或已關房碼加入 →□□□□□□□□□□□□□□□□｜ FR-002、007；同 C03；
C06 同一空位兩個不同人競爭 →□□□□□□｜ FR-002、016；POST join、Service.join、Store.joinRoom；Store.members 唯讀；
C07 同一入房操作同時送兩次 →□□□□□□□□□｜ FR-016；同 C06；
C08 同憑證同 operationId 改動作、房間或輸入 →□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ FR-016、D1；寫入 HTTP、對應 Service／Store；members、savedGame、moves、GET messages 按效果唯讀；
C09 進行中或終局以房碼加入 →□□□□□□□□□□□｜ FR-011；F1／F3、POST join、Service.join、Store.joinRoom
準備 C10 第一席準備 →□□□□□□□□□□｜ FR-003；F1、POST ready、Service.ready、Store.ready；
C11 第二席準備或兩席同時準備 →□□□□□□□□□□□□□□□□□□｜ FR-003、016；同 C10；Store.savedGame 唯讀；Store.createGame 僅資料前置；
C12 準備重送或開局後再次準備 →□□□□□□□□□□□□□□□｜ FR-003、016；同 C11；
C13 房外人準備 →□□□□□□□□□□□□｜ FR-016；同 C10
落子 C14 當前玩家於有空位欄下棋 →□□□□□□□□□□□□□｜ FR-004、005；F2、POST moves、Service.play、Store.play、OnlineRoom.play（領域）；moves／savedGame 唯讀，addMove 僅資料前置；
C15 非當前房內玩家落子 →□□□□□□□□□□□□□□□□□｜ FR-005；同 C14；
C16 手數不符或棋局識別不符 →□□□□□□□□□□□□□□□□□｜ FR-005、合約；同 C14；
C17 已有六顆的欄 →□□□□□□□□□□□□□｜ FR-005；同 C14；
C18 欄 0 或 8 →□□□□□□□□□□□□□□□□｜ FR-005；F2、POST moves、Service.play、Store.play、OnlineRoom.play；
C19 終局後新落子 →□□□□□□□□□□□□□□□□□□□□□｜ FR-005、006、016；同 C14；
C20 房外身分落子 →□□□□□□□□□□□□□□□□□□□□｜ FR-016；POST moves、Service.play、Store.play；
C21 同一落子重疊或回應遺失後重送 →□□□□□□□□□□｜ FR-016、SC-003；同 C20；
C22 同回合不同 operationId 競爭 →□□□□□□□□｜ FR-005、016；同 C20；
C23 同一終局手重送，或終局手與仍具資格對手的離開交錯 →□□□□□□□□□□□□｜ FR-006、008、016；POST moves／leave、對應 Service、Store.play／leave；savedGame 唯讀；
C24 未開局落子 →□□□□□□□□□□□□□□□□□□｜ 合約；POST moves、Service.play、Store.play
終局 C25 直連四 →□□□□□□□□□｜ FR-006、SC-001；F2、POST moves、Service.play、Store.play、OnlineRoom.play；savedGame 唯讀，sync 或 assessRooms 可能另外裁定；
C26 橫連四 →□□□□□□｜ FR-006；同 C25；
C27 兩方向斜連四 →□□□□□□｜ FR-006；同 C25；
C28 第 42 手無四連 →□□□□□□□｜ FR-006；同 C25；
C29 第 42 手也連四 →□□□□□□｜ FR-006；同 C25
同步顯示 C30 正常同步後雙方同棋盤、手數、當前席，僅該席可操作 →□□□□□□｜ FR-004；F2、POST sync 及帶 room 的命令快照、Service.sync、Store.sync；savedGame 只讀棋局；
C31 同房版本 9 先於 8，或舊房回應較晚 →□□□□□□□□□□□｜ FR-004、UI §3.4、§5；F2、待建可測前端狀態協調；
C32 本機雙前景頁確認第 1 手 →□□□□□□□□□□□□□□□□□□□□□□｜ NFR-001、SC-002；F2／B3 真雙頁
離開 C33 等候房一人離開 →□□□□□□□□□□□□□□□｜ FR-007；F1／F3、POST leave／join、Service.leave／join、Store.leave／joinRoom；members 唯讀；
C34 等候房最後一人離開 →□□□□□□｜ FR-007；同 C33；
C35 已生效離開重送 →□□□□□□□□□□□□□□□□□□□□□□□｜ FR-016；POST leave、Service.leave、Store.leave、members 唯讀；
C36 進行或雙方仍具資格的暫停局中原玩家離開 →□□□□□□□□｜ FR-008；F3、POST leave、Service.leave、Store.leave、OnlineRoom.resign（只驗領域）；savedGame 唯讀、sync／assessRooms 可另裁定；
C37 已有終局具資格者離開 →□□□□□□□□□□｜ FR-008、016、合約；同 C36；
C38 房外訪客離開 →□□□□□□□□□□□□｜ FR-016；POST leave、Service.leave、Store.leave；members／savedGame 唯讀
暫離與返回 C39 最後在線 4.999 秒且另一人在線 →□□□□□□｜ FR-009；POST sync／moves、Service.sync／play、Store.sync／play／assessRooms、OnlineRoom.away／evaluate；members／savedGame 部分唯讀；
C40 正好 5 秒或已暫離，仍在線的當前玩家落子 →□□□□□□□□□□□□□□□□□□｜ FR-009；POST moves、Service.play、Store.play；F3／sync／assessRooms／evaluate 可反映暫離；
C41 29.999 秒原身分同步且對手在線 →□□□□□□□□□□□□□｜ FR-010、011；F3、POST sync、Service.sync、Store.sync；OnlineRoom.checkIn 只驗領域；members／savedGame 唯讀；
C42 未到期但暫離者不做同步，送落子 →□□□□□□□□□□□□□□□｜ FR-009、010；POST moves、Service.play、Store.play；members／savedGame 唯讀；
C43 未到期但暫離者發訊息或離開 →□□□□□□□□□□□□□□□□□□｜ FR-008、010、012；POST messages／leave、Service.leave、Store.leave；members 可讀有效席，離席者原時間無此讀取出口；GET messages 唯讀訊息；
C44 原分頁重整恢復一手，或服務重啟後在原期限內同步 →□□□□□□□□□□□□□□□｜ FR-011、015、SC-004；F3、POST sync、Service.sync、Store.sync；members／savedGame 唯讀；
C45 房外只持房碼或已主動離開的舊憑證同步 →□□□□□□□｜ FR-011、016；F3、POST sync、Service.sync、Store.sync
期限裁定 C46 A 正好 30 秒而 B 在線，A 同步 →□□□□□□□□□□□□□□□□□□□｜ FR-010、合約；F3、POST sync、Service.sync、Store.sync；assessRooms／其他受期限命令可提前裁定；savedGame／members 唯讀；
C47 A 到期且 B 暫離未到期，A 同步 →□□□□□□□□□□□□□□□□｜ 同 C46；
C48 承 C47，B 於自身到期前同步 →□□□□□□□□□□□□□□□｜ 同 C46，checkIn 僅領域候選；
C49 B 也滿 30 秒（同時或先後） →□□□□□□□□□□｜ 同 C46；assessRooms 是無玩家操作的執行入口，evaluate 僅領域；
C50 原玩家在裁定後同步 →□□□□□□□□□□□□□□□□｜ 同 C46；
C51 無玩家呼叫，定時評估 A 到期且 B 在線／暫離／到期 →□□□□□□□□□□□□□□□□□｜ plan B3、FR-010；Store.assessRooms(Clock)、排程；OnlineRoom.evaluate 無保存；savedGame／members 唯讀
到期落子 C52 A 正好到期、B 在線，A 用原憑證與正確回合落子 →□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ FR-005、010、016、合約 info；POST moves、Service.play、Store.play；sync／assessRooms／其他命令可代寫；savedGame／members 唯讀；
C53 同前提、當前玩家為 B 且由 B 落子 →□□□□□□□□□□□□□□□□□□□□□□□□｜ 同 C52；
C54 A 到期、B 暫離未到期，由 A／B 分別在其原回合落子 →□□□□□□□□□□□□□□□□□□□□□□□□□｜ 同 C52；
C55 兩席均到期、原當前玩家落子 →□□□□□□□□□□□□□｜ 同 C52
到期離開 C56 A 到期、B 在線，A 要離開 →□□□□□□□□□□□□□□□□□□□□□□□□□□｜ FR-008、010、016、合約 info／leave；POST leave、Service.leave、Store.leave；sync／assessRooms／其他命令可代寫；savedGame／members 唯讀；
C57 同前提 B 主動離開 →□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ 同 C56；
C58 A 到期、B 暫離未到期，A 離開 →□□□□□□□□□｜ 同 C56；
C59 A 到期、B 暫離未到期，B 離開 →□□□□□□□□□□□□□□□□□□□□｜ 同 C56；
C60 兩席均到期，任一原身分離開 →□□□□□□□□□□□□□｜ 同 C56
到期訊息 C61 A 到期、B 在線，A 發合法訊息 →□□□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ FR-010、012、016、合約 info／messages；POST messages，未見等價具名公開寫入方法；sync／assessRooms／moves／leave 可代寫；savedGame／members／GET messages 唯讀；
C62 同前提 B 發合法訊息 →□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□□｜ 同 C61；
C63 A 到期、B 暫離未到期，A 發訊息 →□□□□□□□□□□□□｜ 同 C61；
C64 同前提 B 發訊息 →□□□□□□□□□□□□□□□□□□□｜ 同 C61；
C65 兩席均到期，原成員發訊息 →□□□□□□□□□□□□□｜ 同 C61
聊天 C66 等候、對局或終局的兩席傳送與讀取 →□□□□□□□□□□□□□□□□□□□□｜ FR-012、015、SC-005；F4、POST／GET messages，sync 有訊息但可寫在線，savedGame 只讀棋局；
C67 重整或重啟仍讀到相同順序及最後棋局 →□□□□□□□□□｜ FR-015、SC-004；F3／F4、POST sync、GET messages、savedGame；
C68 房外身分讀寫或同步 →□□□□□□□□□□□□□｜ FR-013、016、SC-005；F4、POST／GET messages、POST sync；
C69 純空白或 101 碼位 →□□□□□□□□□□□□｜ FR-013；F4、POST／GET messages；
C70 合法 1／99／100 個 Unicode 碼位 →□□□□□□□□□□□□□□□□□□｜ FR-013、合約；POST／GET messages、F4；
C71 標記符號字串顯示 →□□□□□□□｜ FR-014；F4、POST／GET messages（只保證傳輸）；
C72 同訊息同時重送或遺失後重送 →□□□□□□□□□□｜ FR-016；POST／GET messages；
C73 兩席各送一則且重疊 →□□□□□□□□□□□□□□｜ FR-012、016；POST／GET messages
既有模式與外觀 C74 同機雙人完成落子 →□□□□□□□□｜ FR-017；F1／F2 模式選單與棋盤；
C75 人機模式完成落子 →□□□□□□□□□□□□□□□｜ FR-017；F1／F2 模式選單與棋盤；
C76 線上房間與棋盤 →□□□□□□□□□□□□□□□□□□□□□□□｜ FR-018；F1／F2 畫面
交易與恢復 C77 公開 Store 的同房操作遇到資料存取中斷，稍後重試 →□□□□□□□□□□□□□□□□□□｜ D1～D3、plan B3、research §3；Store.registerRoom／joinRoom／ready／play／leave／sync／assessRooms、Connections、members／savedGame／moves 首讀；
C78 跨房同憑證同操作鍵但不同目標競爭 →□□□□□□□□□□□□□□□｜ FR-016、D1；HTTP 命令、Service、Store 命令及唯讀查詢；
C79 已截止的棋步請求重送舊成功回應 →□□□□□□□□□□□□□□□□□｜ 合約 info、FR-010、016；POST moves、Service.play、Store.play、savedGame 唯讀；
C80 定時裁定提交後服務重啟 →□□□□□□□｜ FR-010、015、plan B3；Store.assessRooms、savedGame、POST sync（會計算）、F3
