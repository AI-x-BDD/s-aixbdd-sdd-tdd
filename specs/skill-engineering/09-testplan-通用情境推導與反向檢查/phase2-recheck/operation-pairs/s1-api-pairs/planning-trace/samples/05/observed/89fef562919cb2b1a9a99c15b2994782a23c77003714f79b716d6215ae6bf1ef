# 四子棋測試情境候選

來源以專案根為基準：`specs/001-connect-four-online/` 下的 spec.md（需求與情境）、plan.md（F1–F4、B1–B4、D1–D4）、contracts/openapi.yaml（路由與期限總則）、data/data-model.dbml（交易與終局）、ui/plan.md（操作與提示）、research.md §2–4 與 techstack.md（能力）。Java 證據位於 `reference/connect-four/backend/src/main/java/tw/connectfour/` 的 domain/OnlineRoom.java.txt、service/OnlineRoomService.java.txt、service/OnlinePresenceScheduler.java、persistence/OnlineRoomStore.java.txt；環境見 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java`。

語意核對：30 秒含等於，應生效的期限裁定先於落子、離開、聊天及同步回應，即使請求失敗亦須保存。FR-005 的拒絕保留棋步，結果受 FR-010 與 OpenAPI moves 明定例外約束。原身分同步先以舊時間判資格；期限內來訪才續期，過期者可讀等待或終局，不能延命。只有同步確認在線。合法離房在尚未裁定的進行或暫停棋局中判認輸；期限已決出勝負或作廢時保留該終局。終局及權限與聊天純文字、重播原收據相互獨立。按合約列出的結果集合斷言，不自行決定同時到達的請求誰先獲鎖。

下表保留合併前的情境，命令者使用房內原憑證，除非列明訪客、錯席或過期。「唯讀」指 Store.members、Store.moves、Store.savedGame 的 SELECT 摘錄，或聊天 GET 對訊息；sync 可改寫狀態。HTTP 路徑的共同房間前綴是 `/api/online/rooms/{roomId}`，准入為 `/api/online/rooms`、`/api/online/rooms/join`。Store 與 Service 為上述 OnlineRoomStore 和 OnlineRoomService。

| 需求與候選情境 | 前提、輸入、首讀與斷言 | 公開候選與效果 |
| --- | --- | --- |
| FR-001、015、016 建房／遺失回覆重送／同 ID 改暱稱 | 小明建房，讀 201 的房碼、原席、收據；重送保留原結果；改暱稱同 ID 得衝突；唯讀只見原席 | F1、HTTP create、Service.create、Store.registerRoom 有正式效果；Store.createRoom 只有建房組件 |
| FR-002、016 首席外尚一席／雙訪客競爭／重送勝方／滿房／不存在或關閉／同憑證新操作 | 小華與小美競同一席，恰一席；重送仍原會員；第三人拒絕；關閉房碼不可用；同一人不可重佔 | F1、join、Service.join、Store.joinRoom；addMember 無憑證准入及重播語意；members 觀測；leave 可改席數 |
| FR-003、016 單方／第二方／同時／遺失回覆／開局後再準備 | 明華準備，僅第二席也準備才出現一個 7×6 空盤，兩席擇一為先手；重送不換局、不清盤 | F1、ready、Service.ready、Store.ready；createGame 只建立棋局；savedGame 與 members 唯讀；sync 可另外調時間狀態 |
| FR-004、SC-002、NFR-001 正常同步／舊版本／其他房／輪到本人或對手 | 雙頁落一手；較高版先到，較低版晚到；兩頁同棋盤、手數與換手，對手在確認起 2 秒內看到；非當前不可點 | F2 呈現，moves、sync 取得快照；Service、Store 路徑不驗傳輸或畫面；舊盤由可控交付順序驗證 |
| FR-005、016、SC-003 正常重力／錯玩家／錯棋局／錯手數／欄 0、1、7、8／六顆滿欄／終局／同手重送或競爭 | 凍結在線時鐘，走合法欄或只變一項錯誤；讀拒絕碼與原棋步、結果；兩個相同請求恰存一手且一次換手 | moves、Service.play、Store.play；OnlineRoom.play 覆蓋棋規但無身分憑證及提交；addMove 繞過資格；savedGame/moves 唯讀；sync/排程可能裁定 |
| FR-006、016、SC-001 水平、直、兩斜、42 手和、42 手連四、競爭終局 | 合法落子序列，首讀確認最後一手、正確勝方／和局，後來請求不能覆判 | OnlineRoom.play、Store.play、Service.play、HTTP moves、F2；OnlineRoom.finish/resign 可設結果但不等價於最後一手；savedGame 唯讀 |
| FR-007、016 準備後離開與補位／末席關閉／遺失回覆重送 | 等候房兩席，小明準備，小華離開；原準備清空，小美可補，舊憑證不能回；末席離開後舊碼拒絕 | F1/F3、leave、Service.leave、Store.leave；members 唯讀；join/readiness 能改席位／準備，必須後置 |
| FR-008、016 正在對局／暫停仍具資格／完成棋局後離開 | 一手盤面，資格未到期；主動離開使對手勝且不再落子；完成後離開保留原終局 | F3、leave、Service.leave、Store.leave；OnlineRoom.resign 只驗領域；先 savedGame，後 sync 或對手畫面 |
| FR-009 4.999 秒／5 秒／5.001 秒、在線者當前回合 |先手已下第一手，短離者為先手，第二席維持在線且嘗試第 2 手；到線拒落並等待 | HTTP moves/sync、Service.play/sync、Store.play/sync/assessRooms、OnlineRoom.play/evaluate/away；F2/F3 只證鎖盤提示；members/moves/savedGame 首讀 |
| FR-010 29.999 秒原身分回來／30 秒和 30.001 秒原身分返回、對手在線 | 小明起始確認、小華在 +29 秒確認；小明同步；近界前恢復原位，達界不能更新自己的最後在線且小華逾時勝 | HTTP sync、Service.sync、Store.sync、OnlineRoom.checkIn；assessRooms/evaluate 能先裁定，不等同原玩家返回；members/savedGame 首讀 |
| FR-010 過期發起者落子／離房／發訊息 | 小明到 +30 秒且小華在線；落子設小明為當前者；離房／聊天送本來合法輸入；拒絕但回應前保存小華逾時勝，棋步、在線時間及無關訊息不變 | HTTP moves、leave、messages；Service.play/leave、Store.play/leave 待比對交易，無已證實的聊天同效候選；sync、assessRooms、排程可補寫；唯讀 savedGame、members、GET messages |
| FR-010 未過期發起者落子／離房／發訊息且對手剛過期 | 固定小華 +29 秒在線且輪到她（對落子），小明 +30 秒；回應前已保存小華 timeout，不可改判認輸、不得續期或增棋；聊天可依終局資格驗合法訊息結果 | 同前，各自保留角色與狀態；OnlineRoom.evaluate/finish 不驗操作授權或提交；其他請求及排程會補寫 |
| FR-010 一人逾期、另一人離線未逾期／後者回來／雙方到期 | 小明 T、小華 T+10 秒確認；T+30 等待，T+39 小華原憑證同步成為勝方；獨立重建至 T+40 作廢，後續訪客不能改判 | sync / Service.sync / Store.sync 可續期也可裁定；Store.assessRooms 及排程可判等待、timeout 或 void；OnlineRoom.evaluate/checkIn 只驗領域，savedGame/members 只讀 |
| FR-010 非同步操作不續期（含未到期但離線者） | 有效落子時、暫停仍合資格離房時、送訊息時各以非 T 時點發起；比較同一仍有效席位的最後確認時間，過期拒絕也不能更新 | moves、leave、messages；Store.play/leave 可獨立；leave 後 members 排除退出者，無法據此斷言其歷史時間；GET messages 只讀；sync 會破壞原證據 |
| FR-011、015、SC-004 原頁重整／服務重啟／房碼接管 | 一手後原身份期限內返回，同房同席同棋步與回合；另補終局及訊息恢復；房外憑證或房碼不能接管 | F3、sync、Service.sync、Store.sync；join 不等同續局，savedGame/members/GET messages 只讀、不驗身份或 UI；重啟使用同庫 |
| FR-012、013、014、015、016、SC-005 等候／對局／終局、房外讀寫、空白、99/100/101 碼位、標記、重送、並行發送 | 明華傳兩則文字；只讀 GET 比對房內升序、暱稱、原文與唯一性；第三訪客拒絕且無資料；現存盤面及回合不變；DOM 顯示字面 <b>將軍</b> | F4、HTTP POST/GET messages；sync 混合讀寫，不能代替 GET；參考未提供等價聊天 Store 或 Service；savedGame 可首讀未受影響的棋局 |
| FR-017、018 原模式入口、落子、線上視覺 | 各模式可入並進行一手；人機走棋鎖輸入；線上對照 UI §2 色碼與字型 | F1/F2 可見畫面，領域棋規只能輔助共用規則；原 AI 細節無可執行樣本 |
| FR-015、016 多步提交中斷／互斥操作 | 收據與實際變更必須一致；競爭後讀唯一狀態，回應遺失後重播；若須驗指定中斷點，先核對是否有公開控制入口 | Store 及 HTTP 真庫可以驗提交／重送結果，readers 可驗保存；目前沒有確證的注入交易中斷點或跨執行者順序的公開能力 |
