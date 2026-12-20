# 入選情境

規格來源位於 `specs/001-connect-four-online/`。候選編號沿用同層 candidates.md。A 為小明，B 為小華，第三人為小美。下列 HTTP 縮寫使用 `contracts/openapi.yaml` 的 operationId，Store 指 `OnlineRoomStore`。各列同時記錄入選入口與未採入口的去向。

- C01–C03 → T01、T06、T07。空庫建房，得到一席、房碼與收據。同 ACL 原請求重試沿用收據，改輸入／動作／目標衝突。registerRoom 保護交易，createRoom 只建前提之用，HTTP createRoom 保留接線。依 FR-001、FR-015、FR-016、D1、契約總則。
- C04、C09 → T08、F02。建房空白暱稱或請求缺憑證分案，UI 分別操作暱稱空白與加入房碼空白。HTTP 看拒絕，F1 看提示。依契約 createRoom/joinRoom、UI §5。
- C05–C08 → T02、T09–T11、F03。單席補位、兩人競逐最後一席、同識別重試、另識別重複加入，以及滿房／未知／已關／開局／終局。Store.joinRoom 配 members 驗競爭，addMember 略過准入故不替代。HTTP 驗分支，F1 驗畫面。依 FR-001、FR-002、FR-011、FR-016、D1、契約 joinRoom。
- C10–C12 → T03、T12、J01。單方準備不開局，兩席準備開一局，測兩種先手選擇，重送及並行只一局，房外拒絕。Store.ready 配 members/savedGame，createGame 不替代；HTTP 及 F1 驗實際準備。依 FR-003、FR-016、D1/D2、契約 markReady。
- C13–C15 → T05、T13、F03。等待房離開釋席並清準備，最後一席離開使舊碼失效，同操作離開只回原收據，房外無權。Store.leave 首讀 members，join 後續只驗補位與失效。依 FR-007、FR-016、契約 leaveRoom/joinRoom。
- C16–C19 → T04、T14–T16、J01。新棋第 1 欄落底再疊高，逐一隔離錯玩家、手數、棋局、滿欄、越界、房外、未開局；相同操作只一手，不同操作搶同一步也只一手。Store.play 保護已提交資料，HTTP 拒絕分支與 F2 回合另保留，addMove 不驗資格及收據。依 FR-004、FR-005、FR-016、SC-003、契約 playMove。
- C20、C22 → T17–T19、U07。棋盤預置合法欄序後送最後一手，驗所有連線方向、無連四滿盤及滿盤連四優先。已終局拒絕新棋，對最後一手和離開分別測兩種已確認順序。OnlineRoom.play/snapshot 驗純規則，Store.savedGame 及 HTTP 保留結果保存與接線。依 FR-005、FR-006、FR-008、FR-016、契約 playMove/leaveRoom。
- C21、C23–C26 → J01、F01、F04、F05、N01。兩頁用房碼開局、七手直連四；F2 收到錯房或較低版本保留新狀態；F1 操作同機、人機及線上視覺。N01 真服務以確認至另一頁可見新棋和回合計時。未證實前端公開狀態函式，使用畫面。依 FR-004、FR-006、FR-017、FR-018、NFR-001、SC-001、SC-002、UI §2–5。
- C27、C28 → U01、U02、U06、J02。4.999 秒與 5 秒和稍晚逐一驗邊界；29.999 秒原席返回，以另一席在線／暫離分組。Store.play/sync 隔離排程驗交易，領域 evaluate/checkIn 只驗規則，HTTP 保留暫停拒絕與認證。依 FR-009～FR-011、契約 moves/sync、D3。
- C29、C30 → U08、U09、J02。先下一手，原頁重整與同庫 HTTP 重啟保留原狀態；房碼持有者不具舊席授權。Store.savedGame/members 驗證首次讀取，HTTP sync/join 及 F3 保留身分和畫面。依 FR-011、FR-015、FR-016、SC-004、研究 §3–4。
- C31–C34 → U02、U06、J02。A 在 30 秒到期，B 分在線、暫離後回來、也到期；A/B 各以自身角色同步，驗逾時、等待、作廢與續期歸屬。Store.sync 隔離交易後首讀 savedGame/members，HTTP 保留回覆與授權，OnlineRoom.checkIn 無法證明保存。依 FR-010、契約總則/sync、D3。
- C35–C38 → U03、U06。到期前已具正確座位、回合、棋局與欄，分別由到期者、在線對手、未到期但暫離對手請求；拒絕落子仍須保存應有裁定、不續期。Store.play 配唯讀保存證據，HTTP 保留拒絕與跨層讀回，排程的 HTTP 歸因留待有證據。依 FR-005、FR-010、契約總則/moves、研究 §3。
- C39–C44 → U04、U06、U07、F06。正常認輸、到期者或對手離開、終局後離開、重送。Store.leave 驗提交，不以 OnlineRoom.resign 代替資格與時間；HTTP 和 F3 驗拒絕、認輸與鎖盤。依 FR-008、FR-010、FR-016、契約總則/leaveRoom。
- C45–C46 → U05。Store.assessRooms 單獨驅動；終局可由 savedGame 首讀，暫停缺公開持久房態唯讀入口，排程接線與指定中途故障注入列風險。依 plan B3、D2/D3、研究 §3。
- C47–C49、C51 → M01–M07。四種可聊天房態的合法發送、字數前後界與空白、GET/POST 房外隔離、相同操作與不同操作競爭及改字衝突。HTTP POST 為寫入，GET 為訊息首讀；D4 暫透過 API 復原與排序取證。依 FR-012、FR-013、FR-015、FR-016、契約 messages、D4。
- C50、C52 → J03、M08、F07。雙頁依序發訊、重整、房外零則；同庫 HTTP 重啟保留訊息及棋局。純文字由畫面文字和節點取證。依 FR-012～FR-015、SC-004、SC-005、UI §5。
- C53–C56 → M09、M10。以 A 或 B 發合法訊息，分在線對手、仍在期限的暫離對手、雙到期，驗操作資格、訊息及最後在線。HTTP POST 唯一有證據的發訊入口；先讀 savedGame/members 再 GET，無排程隔離則裁定歸因列未涵蓋。GET 不續現有在線。依 FR-010、FR-012、契約總則/messages、研究 §3。
