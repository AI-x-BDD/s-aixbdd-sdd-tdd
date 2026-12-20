# 入選情境

沿用 [candidates.md](candidates.md) 的 78 個候選。每列列出實際保留的前提、操作及結果，最後一欄是 [draft.md](draft.md) 中的實際去向。介面編號沿用 [plan.md](project/specs/001-connect-four-online/plan.md)，FR、NFR、SC 見 [spec.md](project/specs/001-connect-four-online/spec.md)。

到期後的拒絕依 [OpenAPI 全域說明](project/specs/001-connect-four-online/contracts/openapi.yaml#L5) 分開斷言命令效果與期限裁定。Store 可隔離 HTTP 與線上排程，保留有 tokenHash 的完整命令；原語 Room、低階 create/add 操作只適合局部效果，Service 宣告欠缺獨立裝配證據。GET messages、members、moves、savedGame 為觀測；sync、assessRooms 與受期限約束的其他命令可能寫入，不能作為歸因首讀。B4 未確認有同等的非 HTTP 寫入入口，B4 的時序歸因依草稿列為限制。失敗注入亦以可控條件為界。

| 候選 | 入選情境及來源 | 去向及選用入口 |
| --- | --- | --- |
| C01 | 小明用新身分及暱稱建房 → 只分配一席並取得可分享的房碼、房與席位識別。FR-001/015，建房表單、B1 POST rooms、Service.create、Store.registerRoom/createRoom，members 首讀 | D01/B01 · registerRoom + members；B1 建房 |
| C02 | 建房成功回應遺失後以同一憑證及請求重送 → 原 201、收據、房與席位。FR-016，B1、Service.create、Store.registerRoom | D01/B02 · 同鍵原子重播併 D01；B1 保留遺失回應 |
| C03 | 同一憑證及操作識別同時送不同目標或輸入 → 一個交易提交，另一個衝突且無額外房席。FR-016、D1 收據複合鍵，B1、Service.create/join、Store.registerRoom/joinRoom，members 首讀 | B03 · B1 建／加入競爭；兩候選房的 members |
| C04 | 暱稱空白或房碼未填 → 對應驗證提示，表單不入房。FR-001、UI §5，建房及加入表單、B1 | F01a/b · F1 表單；缺暱稱及缺房碼分案 |
| C05 | 小華持有效碼加入一席房 → 兩頁同房、各自座位相異。FR-001，加入表單、B1 POST rooms/join、Service.join、Store.joinRoom/addMember，members 首讀 | D02/B04/J1 · joinRoom + members；B1 及雙頁 |
| C06 | 已兩席的等候房遭第三人加入 → 房滿，兩席原值。FR-002，B1、Service.join、Store.joinRoom、F1 | B05/F02 · B1 房滿；F1 提示 |
| C07 | 查無的有效格式碼或已關房碼 → 拒絕並提示無效。FR-002/007，B1、Service.join、Store.joinRoom、F1 | B06/F02 · B1 查無；已閉由 C13；F1 提示 |
| C08 | 小華及小美同時搶最後一席 → 一人成功一人房滿，最多兩席。FR-002/016，B1、Service.join、Store.joinRoom/addMember，members 首讀 | D03 · joinRoom + members，兩人重疊 |
| C09 | 同一加入操作重送及回應遺失 → 同席位及原收據。FR-016，B1、Service.join、Store.joinRoom | B07 · B1 加入重送；members 首讀 |
| C10 | 成員以新操作再次加入 → 拒絕且無額外席位。B1 ALREADY_JOINED、FR-016，B1、Service.join、Store.joinRoom | B08 · B1 同會員新鍵 |
| C11 | 打到暫停或終局時房外訪客以房碼替代原人 → 拒絕且不得取回舊座位。FR-011、B1，加入表單、Service.join、Store.joinRoom | B31 · B1 暫停／終局；房碼不能取原席 |
| C12 | 等候房有人離開，剩餘成員已準備 → 清除準備，下一位只補一席。FR-007，F1、B3 leave、Service.leave、Store.leave，members 首讀 | D07 · Store.leave + members + joinRoom |
| C13 | 等候房最後一位離開 → 舊碼失效。FR-007，B3 leave 後 B1 join、Service.leave、Store.leave | D08 · Store.leave → joinRoom |
| C14 | 離開等候室成功後原請求重送或舊憑證嘗試操作 → 原離開收據及空快照，舊身分拒絕。FR-007/016，B3 leave/sync、Service.leave/sync、Store.leave/sync | B09 · B3 leave 重送及舊憑證 sync 分案 |
| C15 | 雙人房一方準備 → 僅該席 ready，仍等候且無棋局。FR-003，F1、B1 ready、Service.ready、Store.ready，members/savedGame 首讀 | D04 · Store.ready + members／savedGame |
| C16 | 第二席準備，分別控制兩位為先手 → 各執行只建立一局空盤，雙頁先手一致。FR-003，F1、B1 ready/sync、Service.ready、Store.ready/createGame，savedGame 首讀 | D05/J1 · Store.ready + savedGame 兩種先手；雙頁開局 |
| C17 | 準備同時、重送或合法新操作再準備 → 不開第二局、不洗掉已確認落子。FR-003/016，B1、Service.ready、Store.ready，moves/savedGame 首讀 | D06a/b/c · Store.ready 重疊／同鍵／新鍵分支；savedGame、moves |
| C18 | 房外身分試準備 → 拒絕且原狀。FR-016，B1、Service.ready、Store.ready | B10 · B1 ready 原身分驗證 |
| C19 | 當前玩家在空欄及非滿欄落子 → 最低空格、手數連續、換手一次。FR-004/005，F2、B2 moves、Service.play、Store.play/addMove、OnlineRoom.play，moves 首讀 | D09/B11 · Store.play + moves；B2 落點及回合 |
| C20 | 同一手同時提交兩次或成功未收到後重送 → 一顆、只換一次、原收據。FR-016/SC-003，B2、Service.play、Store.play，moves 首讀 | D10/B12 · Store.play 競爭；B2 重試 |
| C21 | 同一先手同時送不同操作識別但同一手、不同欄 → 一手成功，另一手拒絕，持久化僅一筆。FR-005/016，B2、Service.play、Store.play，moves 首讀 | D11 · Store.play + moves；不同鍵競爭 |
| C22 | 非當前玩家送合法欄與下一手 → WRONG_TURN，盤手結果原值。FR-005，B2、Service.play、Store.play、OnlineRoom.play、F2 | B13 · B2 錯回合；savedGame |
| C23 | 當前玩家送舊手或舊局 → STALE_TURN，盤手結果原值。FR-005、B2，Service.play、Store.play、OnlineRoom.play 可測手數，F2 | B14a/b · B2 當前玩家的舊手／舊局分案；savedGame |
| C24 | 第 3 欄已有 5 顆而當前人再下第 3 欄 → 第 6 列成功，下一手再下同欄拒絕且不加手。FR-005，B2、Service.play、Store.play、OnlineRoom.play、F2 | B15a/b · B2 第六格與滿欄拒絕分案；savedGame |
| C25 | 當前玩家送欄 0 或 8 → INVALID_COLUMN，盤手結果原值。FR-005，B2、Service.play、Store.play、OnlineRoom.play、F2 | B16 · B2 欄 0／8；savedGame |
| C26 | 終局後嘗試新落子 → 拒絕且原結果不變。FR-005/006/016，B2、Service.play、Store.play、OnlineRoom.play、F2 | B17 · B2 終局拒絕；savedGame |
| C27 | 房外有效憑證送棋 → 拒絕且無房內資料。FR-016，B2、Service.play、Store.play | B18 · B2 房外；savedGame |
| C28 | 送出落子但成功回應延遲，對手先收到較高 revision 後再收到同房舊盤 → 顯示新手數、棋盤與回合，僅當前可走。FR-004、UI §3.4–5，F2/B3 sync 與瀏覽器回應時序 | F03 · F2 同房較舊回應受控交付 |
| C29 | 已切換到新房才收到前一房回應 → 保留當前房。UI §3.4，F1/F2/B3 | F04 · F1/F2 前一房回應受控交付 |
| C30 | 本機兩頁前景，一方成功確認非終局落子 → 對手 2 秒內看到落點和新回合。NFR-001/SC-002，F2、B2/B3 | N01 · 雙頁前景；確認至對手畫面 |
| C31 | 雙頁從建房到欄 1/2 交替七手 → 先手直連四，雙頁同勝方並鎖盤。US1 Independent Test、FR-001/003/004/006、SC-001，F1/F2、B1–B3 | J1 · F1/F2 真服務雙頁七手 |
| C32 | 橫向連四、兩個方向的斜連四 → 各局獲勝且停止落子。FR-006，OnlineRoom.play/snapshot、B2、Service.play、Store.play，savedGame 首讀 | D12 · Store.play 三種連線向；savedGame |
| C33 | 第 42 手滿盤且無連四 → 和局、無勝方。FR-006，OnlineRoom.play/snapshot，B2、Service.play、Store.play | D13 · Store.play 第 42 手和局 |
| C34 | 第 42 手同時滿盤及連四 → 勝負優先。FR-006，OnlineRoom.play/snapshot，B2、Service.play、Store.play | D14 · Store.play 第 42 手勝優先 |
| C35 | 終局棋步與離開競爭，先落子或先離開 → 第一個完成的裁定保留，落子只在前者生效。FR-006/008/016，B2/B3、Service.play/leave、Store.play/leave、OnlineRoom.play/resign | D28a/b · Store.play／leave 兩順序；真正重疊時只驗結果集合 |
| C36 | 落子和收據提交中斷，或提交後失去回應 → 未提交全無，已提交重送只讀既有效果。FR-015/016、D1/D2，B2、Service.play、Store.play，moves/savedGame 首讀 | D15/B12 · Store.play 提交中斷待控制；已提交遺失回應併 B12 |
| C37 | 服務重啟後原身分讀終局 → 還原同盤、手數與勝方。FR-011/015/016，F3、B3、Service.sync、Store.sync，savedGame 首讀 | B19 · 同庫重啟 B3 sync 原終局 |
| C38 | 正在下棋或暫停且雙方未過期時，仍具資格成員主動離開 → 認輸，對手獲勝且盤手原值。FR-008、B3 leave，F3、Service.leave、Store.leave、OnlineRoom.resign | D16/J2 · Store.leave 行進／暫停；雙頁認輸 |
| C39 | 已終局主動離開、重送或另一席也離開 → 原終局保留，重送原收據及空快照。FR-008/016、B3 leave，Service.leave、Store.leave，savedGame 首讀 | D17/B20 · Store.leave 終局不可改；B3 同鍵原收據 |
| C40 | 同一對局對手未同步至 4.999 秒，當前在線者嘗試走棋 → 尚未達暫停門檻，可落子。FR-009，B2、Service.play、Store.play、OnlineRoom.away/evaluate | D18 · Store.play 4.999 秒 |
| C41 | 同前提至 5 秒或 5.001 秒，當前在線者送有效落子 → 暫停拒絕，盤與手不變。FR-009，F3、B2、Service.play、Store.play、OnlineRoom.evaluate，B3 sync/Store.assessRooms 也可暫停 | D19/J2 · Store.play 5／5.001 秒，B2/B3 與 F3 留旅程 |
| C42 | 暫離且未到期的原人送合法落子或發訊息，或在仍有資格時離開 → 不視為返回且不續期，個別動作按規則處理。FR-008–010/012，B2/B3 leave/B4、Service.play/leave、Store.play/leave，members 首讀 | D20a/D16/B42 · 暫離落子／離開／聊天分案 |
| C43 | 在線未過期的成員各自正常落子或發訊息 → 值得接受但 lastSeenAt 不變。FR-010/012，B2/B4、Service.play、Store.play，members 首讀 | D20b/B43a · 有效落子及傳訊各自讀 members |
| C44 | 明確兩席最後在線時間，Clock 到門檻而無其他請求，定時評估失敗後下一次重判 → 每房失敗回滾，按同一基準重評。plan B3、D2/D3、FR-010/015，Store.assessRooms，排程器為另一寫入者，members/savedGame 首讀 | D21 · Store.assessRooms 隔離；失敗注入有條件 |
| C45 | 先前落一手後隔離對手，兩席皆未過期，原人 29.999 秒同步且對手在線 → 原房席、盤手、回合恢復。FR-009–011、SC-004，F3、B3 sync、Service.sync、Store.sync、OnlineRoom.checkIn | D22/J2 · Store.sync 29.999 秒；原頁返回旅程 |
| C46 | 兩席皆 away 未過期，一方先同步 → 該席續期、仍暫停，另一席也同步後才恢復。FR-009/010，B3、Service.sync、Store.sync、OnlineRoom.checkIn | D23 · Store.sync 兩暫離者順序返回 |
| C47 | HTTP 停止後同庫重啟，分別在期限內及期限已屆後以原人同步 → 期限內續原局，到期不更新自己的時間或改裁定。FR-010/011/015、SC-004，F3、B3、Service.sync、Store.sync，members/savedGame 首讀 | B21a/b · 同庫重啟 B3 sync，期限前後分案 |
| C48 | 正好 tA+30 秒已過期者同步，對手在線 → 原身分可讀 timeout、對手獲勝，舊 lastSeenAt 保留。FR-010、B3 sync、Service.sync、Store.sync、OnlineRoom.checkIn/evaluate，savedGame/members 首讀，Store.assessRooms 也可裁定 | D24 · Store.sync 逾期者、對手在線；唯讀首查 |
| C49 | 正好 tA+30 秒逾期者同步，對手仍 away 且未到期 → 等待、無終局、原期限不動。FR-010，B3、Service.sync、Store.sync、OnlineRoom.checkIn，首讀 savedGame/members | D25 · Store.sync 逾期者、對手暫離；唯讀首查 |
| C50 | A 已到期且 B 尚可返回的等待狀態，B 原身分同步 → B 勝，A 不續期、棋步原值。FR-010，B3、Service.sync、Store.sync、OnlineRoom.checkIn，savedGame/members 首讀 | D26 · Store.sync 尚可返回者成為勝方 |
| C51 | 雙席同時到期或等待至最後一席到期 → void，無勝方，任何後續返回皆保留。FR-010/016，B3、Service.sync、Store.sync/assessRooms、OnlineRoom.evaluate/checkIn，savedGame/members 首讀 | D27a/b/J2 · Store.sync 同時／先後到期；雙頁作廢 |
| C52 | Online A 到期而另一席已藉同步維持在線的瞬間，輪到已過期者送有效棋 → 拒絕，回應前已保存 timeout、另一席勝且盤手未動。FR-005/010、OpenAPI info/moves，B2、Service.play、Store.play、OnlineRoom.evaluate/play，B3 sync/assessRooms 可寫，savedGame/members/moves 首讀 | D29/B22 · Store.play 逾期當手；B2 合約補層 |
| C53 | 同前提改由仍在線且輪到的對手發同類棋 → 不能趁舊 playing 多下一手，已保存 timeout 且對手勝。FR-005/010、OpenAPI info/moves，B2、Service.play、Store.play、OnlineRoom.evaluate/play，B3 sync/assessRooms 可寫，savedGame/members/moves 首讀 | D30/B23 · Store.play 在線當手；B2 合約補層 |
| C54 | 到期者離開，對手在線 → 拒絕舊身分操作，已保存 timeout 且沒有認輸替換或釋位。FR-008/010、OpenAPI info/leave，B3、Service.leave、Store.leave、OnlineRoom.evaluate/resign，sync/assessRooms 可寫，savedGame/members 首讀 | D31/B24 · Store.leave 逾期發起者；B3 合約補層 |
| C55 | 到期瞬間由仍在線的對手離開 → 先保存自己逾時勝，終局離開不能變成認輸。FR-008/010、OpenAPI info/leave，B3、Service.leave、Store.leave、OnlineRoom.evaluate/resign，sync/assessRooms 可寫，savedGame/members 首讀 | D32/B25 · Store.leave 在線發起者；B3 合約補層 |
| C56 | 已到期者送合法訊息且對手在線 → 拒絕、無新訊息，回應前保存 timeout。FR-010/012/016、OpenAPI info/messages，B4 POST、B4 GET 可讀訊息，savedGame/members 首讀，sync/assessRooms 可寫 | B44a · B4 POST 逾期者拒絕；首讀 savedGame 等 |
| C57 | 另一席在線且合法傳訊，對手剛到期 → timeout 先保存，仍可送終局聊天，lastSeenAt 不續期。FR-010/012、OpenAPI info/messages、spec 入房前提，B4 POST/GET，savedGame/members 首讀，sync/assessRooms 可寫 | B44b · B4 POST 在線者終局聊天；同上 |
| C58 | 尚未反映的雙席到期，以落子、離房或傳訊先觸發 → 操作拒絕且回應前保存 void，無續期。FR-010、OpenAPI info，B2/B3/B4、Service.play/leave、Store.play/leave、OnlineRoom.evaluate，savedGame/members 首讀 | D33a/b/B26a/b/B44c · 同到期三類命令；已知 Store 直呼落子及離開，各保留 HTTP |
| C59 | A 過期而 B 仍在重連期限內離線，已過期 A 先落子、離開或傳訊 → 拒絕、維持等待，無棋步/離席/訊息，期限不動。FR-010、OpenAPI info，B2/B3/B4、Service.play/leave、Store.play/leave、OnlineRoom.evaluate，members/savedGame/moves 或 GET messages 首讀 | D34a/b/B27a/b/B44d · 逾期者、對方 away；已知 Store 直呼落子及離開，各保留 HTTP |
| C60 | 等待另一席返回期間，B 離線尚未逾期，送落子、傳訊或主動離開 → 動作不構成返回，棋拒絕、聊天仍可發、合格離開判認輸。FR-008–010/012、B2/B3/B4，Service.play/leave、Store.play/leave、OnlineRoom.evaluate/resign，savedGame/members 首讀 | D35a/b/B28a/b/B42 · 尚可返回的 away 發起；落子、離開、聊天分案 |
| C61 | 未裁定狀態剛到期時單獨定時評估 → 視對手在線、待返或同到期所決定的 timeout、等待或 void。plan B3、FR-009/010，Store.assessRooms、OnlineRoom.evaluate | D36a/b/c/J2 · 獨立 Store.assessRooms 三結果；真服務旅程驗接線整合結果 |
| C62 | 一手已裁定勝負後進到第 30 秒再同步或操作 → 保留原勝負、盤與手。FR-006/010/016，B3、Store.assessRooms/sync、Service.sync、OnlineRoom.evaluate，savedGame 首讀 | D37a/b/c/B29/B44e · 原終局不可覆寫；Store 評估、同步、操作；HTTP 同步及傳訊 |
| C63 | 原憑證失去後以房碼加入或以房外 Bearer 同步 → 不取得原座、房內盤或訊息。FR-011/016、B1/B3、F3，Service.join/sync、Store.joinRoom/sync | B30/B31/J2 · 房外 sync 與不准以碼接管分案；保留原頁旅程 |
| C64 | 等候、對局及終局的原席合法發送 → 保留文字、暱稱與遞增序號且不改盤回合。FR-012–015、spec 入房前提，F4、B4 POST/GET、B3 sync | B40 · B4 POST/GET 三生命週期 |
| C65 | 1／99／100 個 Unicode 碼位且非純空白與含補充平面字的第 100 碼位 → 成功且原字串。FR-013、B4 POST/GET、F4 | B45 · B4 Unicode 門檻接受；F4 基本可送走 J3 |
| C66 | 101 個碼位、純空白或空字串 → 拒絕且有可理解提示，既有清單順序原值。FR-013，B4 POST/GET、F4 | B46a/b/F08a/b · B4 不合規兩類；F4 對應提示 |
| C67 | 不同房成員與第三頁持房碼 GET 或 POST 目標房 → 禁止且不洩漏、不新增。FR-013/016、SC-005，B4、B3 sync、F4，原席 GET 首讀 | B47a/b/J3 · B4 讀／寫隔離各自驗；房外頁 0 |
| C68 | 兩個合法送出重疊 → 各出現一次，雙方讀到相同的升序。FR-012/016、D4，B4 POST/GET | B48 · B4 不同訊息重疊；兩人 GET |
| C69 | 同一訊息同時送兩次或回應遺失後同鍵重送 → 原收據與序號，唯讀只一筆。FR-016、B4 POST/GET | B49 · B4 同鍵重疊／遺失；GET 首讀一次 |
| C70 | 相同憑證及鍵改送不同正文 → 明確衝突且原訊息原序。FR-016、B4 POST/GET | B50 · B4 同鍵不同內容 |
| C71 | 有效成員送出後 GET 訊息 → 讀取不續期或改盤，排序一致。FR-010/012/015、B4 GET，members/savedGame 首讀 | B43b · B4 GET；先讀 members／savedGame |
| C72 | 小明與小華各送一則，第三頁驗隔離，原頁重整 → 兩頁排序、暱稱、內容一致，盤回合原值，房外 0 則。US3 Independent Test、FR-012/013/015、SC-004/005，F4、B4、B3 | J3 · F4 原頁重整、順序及房外隔離 |
| C73 | 送出 <b>將軍</b> → 另一頁讀到逐字原文，顯示為文字節點。FR-014，F4、B4 | F07 · F4 顯示文字節點 |
| C74 | 同庫重啟讀回有棋步及終局的房內聊天 → 原順序、發訊者、盤與終局一致。FR-015、SC-004，B4 GET、B3 sync、F3/F4，savedGame 首讀 | B51 · B4 GET 同庫重啟；再 B3 |
| C75 | 訊息與收據提交中斷 → 共同回滾，原請求重試只出現一次。FR-015/016、D1/D4，B4 POST/GET | B52 · B4 共同回滾待控制；B49 保留重播效果 |
| C76 | 選同機雙人落兩手 → 紅黃輪流且重力照既有規則。FR-017，F1 既有模式選單及棋盤 | F05a · F1 同機 |
| C77 | 選人機並下第一手 → 電腦席完成一手，電腦思考中停用輸入。FR-017，F1 既有模式選單及棋盤 | F05b · F1 人機 |
| C78 | 開線上房及雙人棋盤 → 深藍背景、紅黃棋、系統 sans-serif，按鍵可操作。FR-018、UI §2，F1/F2 | F06 · F1/F2 線上視覺及操作 |
