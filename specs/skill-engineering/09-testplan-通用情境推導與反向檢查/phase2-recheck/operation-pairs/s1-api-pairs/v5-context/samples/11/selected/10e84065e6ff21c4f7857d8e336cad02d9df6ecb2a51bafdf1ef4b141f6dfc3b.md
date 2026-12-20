# Phase 2 步驟 5 選案

沿用 [合併前候選](candidates.md) 的 C01–C88。產品依據為 [spec](project/specs/001-connect-four-online/spec.md)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml) 與 [UI](project/specs/001-connect-four-online/ui/plan.md)。公開能力依 [research §2–4](project/specs/001-connect-four-online/research.md)。合約已指定到期先判定、回應前保存，拒絕只阻止原命令效果。到期錯誤的細分優先序只斷言明文可判定的拒絕與保存效果。

## US1 房間與棋局

| 候選 | 前提、操作與預期 | 入口、來源及去向 |
| --- | --- | --- |
| C01、C02 | 新訪客小明建房得房碼與一席；同 ID 並送或丟棄首回應後重送得原收據 | B1 create／Service.create／Store.registerRoom；createRoom 僅建置；members 唯讀。FR-001/015/016，建房與重播分案 |
| C03 | 建房暱稱兩空格、加入空房碼分開驗欄位提示 | B1 與 F1；合約 createRoom/joinRoom、UI §5；依欄位及入口保留 |
| C04–C10 | 單席加入成第二席；未分配／閉房、滿席、開局、已加入分別拒絕；兩訪客搶位只一人成功；同操作重送得原席 | B1 join／Service.join／Store.joinRoom；addMember 僅建置；members 唯讀。FR-001/002/011/016，閉房合入 C16，其他依拒絕、競爭與重播分案 |
| C11–C14 | 首位準備無棋局；兩種先手各建一空盤；再次或並行準備保持單局；外人拒絕 | B1 ready／Service.ready／Store.ready，members/savedGame 唯讀。FR-003/016，開始與重複／並行分案 |
| C15–C18 | 雙席等候時離房清準備可補位；末席離房停用房碼；同離房重播無快照；外人不能離房 | F1/F3、B3 leave／Service.leave／Store.leave，members 唯讀，join 用於驗證可補位及房碼失效。FR-007/016 |
| C19 | 同人同 ID 更改輸入、動作或房間得衝突，首筆效果保存 | B1–B4 合約 info；Service／Store 收據命令為較小候選；按三種改動各跑新房 |
| C20–C22 | 當前席落 1、7 或半滿欄時遵循重力；同 ID／不同 ID 同手競爭各驗一手；同 ID 亦驗收據與輪替 | B2 moves／Service.play／Store.play／Domain.play，moves/savedGame 唯讀。FR-004/005/016、SC-003 |
| C23–C29 | 非當前、舊手數、異局、滿欄、越界、終局、等候及外人各驗拒絕與相關原狀 | B2／Service.play／Store.play；Domain.play 只適用盤內規則。FR-005/006/016、playMove；舊手數與異局獨立 |
| C30–C32 | 四方向連四、滿盤無線、末手滿盤成線 | B2／Service.play／Store.play／Domain.play，F2 看終局，savedGame 唯讀。FR-006，四方向合為同一規則的資料列，其餘分案 |
| C33–C38 | 雙頁七手直連四；同房舊版、舊房各自晚到；兩既有模式、配色字體及確認後 2 秒 | F1/F2、B1/B2/B3；FR-004/017/018、NFR-001、SC-001/002、UI §3–5；C33 入旅程，C38 為單次可斷言的雙頁案例 |

## US2 時間與終局

A、B 為同房原席。以下門檻以請求處理時的原最後在線時間計算。D2/D3 首讀用 Store.savedGame/moves/members，其中 members 只含有效席。直接 Store 案採沒有運行 HTTP context 的資料庫，保留交易與成員 tokenHash。HTTP 案保留 bearer、路由與使用者效果。Service 宣告無可獨立啟動和排除排程的接線證據；Domain 可驗純規則，缺少提交及 HTTP 授權。這些邊界各自支撐不同斷言。

| 候選 | 前提、操作與預期 | 入口、來源及去向 |
| --- | --- | --- |
| C39 | 進行或暫停、仍具資格者離房；判對手勝並鎖盤 | F3、B3 leave／Service.leave／Store.leave；Domain.resign/finish 僅規則。FR-008 |
| C40 | 已連四後合資格者離房、推時評估或回房，終局留存 | Store.leave/assessRooms/sync 分資料驗終局；B2、B4 仍可觸發評估，落子拒絕併入 C27，終局發訊併 C71。FR-008/010/016 |
| C41 | 六手後當前席落勝手、對手離房；兩確定先後及並送，保存首個終局 | B2/B3、Service.play/leave、Store.play/leave；Domain 無交易；獨立首讀。FR-006/008/016；並送只接受合法結果集合 |
| C42、C43、C44、C45 | 另一席未滿 5 秒，B 同步仍行棋；恰 5 秒 B 合法落子被拒且暫停；恰 5 秒評估暫停；A 恰 5 秒以同步返回且 B 在線則續局 | FR-009/010。分別 Store.sync/play/assessRooms/sync；B2、B3 HTTP／Service 與定時可評估，Domain.evaluate/checkIn 僅規則 |
| C46、C47 | 原頁 29.999999 秒以原身分重整，含重啟服務的獨立資料，回原棋局與輪次 | F3、B3 sync／Service.sync／Store.sync／Domain.checkIn。FR-010/011/015；C46 併旅程並保留精確 Store 資料；C47 保留重啟 |
| C48 | A 未到期返回，B 仍暫離，A 續期但仍暫停 | Store.sync、members，FR-010；HTTP 與 Service 可操作；Domain.checkIn 無提交 |
| C49、C50 | A 恰 30 秒、B 在線：A 同步只能讀 B 勝且不續期；B 同步保存自身勝，只續 B | Store.sync、savedGame/members 分角色；HTTP sync 保留到期原席讀取；FR-010、syncRoom |
| C51、C52 | A 恰 30 秒、B 暫離：A 同步可讀等待且不續期；B 在自身期限前同步，B 勝 | Store.sync 分角色，FR-010、syncRoom |
| C53、C54 | 雙席恰 30 秒任一席同步，保存作廢；超過 30 秒讀既定終局，裁定與時間維持 | Store.sync 分首次與既定終局；C54 持久終局斷言與 C40 共用。FR-010/016 |
| C55 | A 恰到期，B 在線／尚可回／亦到期，直接評估得逾時勝／等待／作廢，無續期 | Store.assessRooms 為公開評估入口；排程及其他命令可另寫。FR-010、plan B3 |
| C56–C60 | 當前席送正確手：到期 A、在線 B 各遇單席到期且另一席在線；A 已到期時由 A 或仍暫離 B 送；雙到期。手皆不落，依角色得到保存 B 勝／等待／作廢，時間維持 | Store.play 分五列，B2 moves 與 Service.play 保留原角色整合；Domain.evaluate 無提交。FR-005/010 |
| C61 | 正常合法落子，兩席在線時間不變 | Store.play／members；合入正常落子的持久化觀測，FR-010 |
| C62–C66 | 單到期且 B 在線，A 離房遭拒、B 離房保留先裁 B 勝；B 暫離未到期時 A 離房拒絕並等待、B 離房判 A 勝；雙到期拒絕且作廢 | Store.leave 分五列、B3 leave／Service.leave；Domain.resign/evaluate 無提交。FR-008/010/016、leaveRoom |
| C67 | 合格席成功離房 | 釋位及裁定併 C39/C63/C65。離房者最後在線時間不可由 members 讀，該斷言留風險。FR-010 |
| C68、C69 | 先下一手，隔離單席，驗等待、返回及逾時；訪客持房碼或他房憑證皆不得取原席 | F3、B3 sync、B2 與 Store.sync／Service.sync；C68 為旅程，C69 分兩種憑證。FR-009/010/011/016 |
| C70 | 資料存取失敗時回滾，後續按原時間評估 | plan B3；Connections 提供連線，欠缺可定點觸發部分寫入失敗的證據。保留風險 |

## US3 訊息與期限

| 候選 | 前提、操作與預期 | 入口、來源及去向 |
| --- | --- | --- |
| C71、C72 | 原席於等候、對局、終局送一字；99、100 個非 BMP 碼位可原樣讀回 | B4 POST/GET、B3 同步及 F4；D4 藉 HTTP 觀測，無公開聊天 Store 宣告。FR-012/013/015 |
| C73、C74 | 101 碼位與純空白分案，拒絕而列表不變 | B4 POST 後 GET，F4 驗提示。FR-013 |
| C75、C76 | 房外讀 GET／sync 得零資料，房外 POST 不添訊息 | B4 GET/POST、B3 sync、F4；各外部入口留獨立斷言。FR-013/016、SC-005 |
| C77、C78 | 相同操作並送／重播，只一筆；不同操作並送兩筆增序，兩席順序一致 | B4 POST 後 GET；FR-012/016，重播與排序分案 |
| C79–C81 | 標記原樣呈現；雙席互傳、房外讀寫及原頁重整；重啟保留棋局、終局與順序 | F3/F4、B4 GET/POST、B3 sync。FR-014/015、SC-004/005；C79 併 C80 的旅程；C81 獨立留重啟 |
| C82–C86 | 恰到期 A／另席在線或暫離、雙席恰到期；A 拒發，B 可發；獨立期限結果依序 B 勝、B 勝、等待、等待、作廢 | B4 POST 是發訊入口，GET、savedGame、members 首讀；定時、sync、moves、leave 可能另寫。各角色／前提保留，保存結果可觀察，寫入歸因留風險。FR-010/012/013/016 |
| C87、C88 | 正常送訊息不續期；合格原席在對方已到期時讀訊息，GET 不續期亦不裁定 | B4 POST/GET、savedGame/members；FR-010、listMessages，分讀寫。GET 的非裁定因果受排程限制 |
