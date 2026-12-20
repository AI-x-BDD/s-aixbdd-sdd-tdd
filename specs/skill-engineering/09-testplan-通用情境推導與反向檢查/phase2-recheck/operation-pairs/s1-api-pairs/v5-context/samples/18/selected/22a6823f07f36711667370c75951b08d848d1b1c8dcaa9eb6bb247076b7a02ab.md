# Phase 2 步驟 5 選案

以 [candidates.md](candidates.md) 的 C01–C78 為母集。原文箭頭後的 1,361 個「□」是檔案中的實際字元。以下依 [spec](project/specs/001-connect-four-online/spec.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[UI](project/specs/001-connect-four-online/ui/plan.md)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[技術研究](project/specs/001-connect-four-online/research.md) 補足可核實的預期。介面 ID 沿用 [plan](project/specs/001-connect-four-online/plan.md)。

入口縮寫 S 為 OnlineRoomService、D 為 OnlineRoomStore、R 為 OnlineRoom。B1–B4 表示待接線的 HTTP，F1–F4 表示待建畫面。S、D、R 僅有參考摘錄，D 的 members、moves、savedGame 有唯讀實作證據。候選入口按業務效果列出。低階寫入另有資料層價值，整合案例仍保留合約入口。A 為小明，B 為小華。

| 候選 | 入選前提、操作及預期 | 公開入口及來源 | 去向 |
| --- | --- | --- | --- |
| C01 | 新 A 建房，取得房碼及唯一原席 | F1、B1 create、S.create、D.registerRoom；D.createRoom 只驗持久化，members 首讀。FR-001/015 | D01、B01、J01 |
| C02 | A 首次建房回應遺失，同鍵重送回原席、原房及原收據 | B1 create、S.create、D.registerRoom。FR-016 | B02 |
| C03 | A 同鍵同時改建房輸入、改動作或跨房加入，只一筆可提交，其他衝突 | B1 create/join、S.create/join、D.registerRoom/joinRoom；members 首讀。FR-016、D1 | B03a–c，C70 保留聊天專屬效果 |
| C04 | 空白暱稱及空房碼，表單各顯示缺欄 | F1、B1 create/join。UI §5、FR-001 | F04a/b |
| C05 | B 以房碼加入 A 的單席房，取得不同席 | F1、B1 join、S.join、D.joinRoom；D.addMember 只證保存，members 首讀。FR-001 | D02、B05、J01 |
| C06 | 第三人加入雙席等候房，房滿 | F1、B1 join、S.join、D.joinRoom。FR-002 | B06、F06 |
| C07 | 第三人持查無碼或關房碼，拒絕 | F1、B1 join、S.join、D.joinRoom。FR-002/007 | B07、F07，關房後查碼合 C13 |
| C08 | 兩個新身分搶同一空席，恰一位成功 | B1 join、S.join、D.joinRoom；D.addMember 只驗唯一席，members 首讀。FR-002/016 | B08 |
| C09 | B 加入回應遺失後同鍵再送，原席與收據相同 | B1 join、S.join、D.joinRoom。FR-016 | B09 |
| C10 | B 已入房，以新鍵加入遭拒 | B1 join、S.join、D.joinRoom。OpenAPI ALREADY_JOINED、FR-016 | B10 |
| C11 | 第三人對暫停或終局房嘗試取席，拒絕 | F1、B1 join、S.join、D.joinRoom。FR-011、OpenAPI | B63a，合 C63 的房碼分支 |
| C12 | 等候中 A 已準備，B 離開後清準備，小美可補位 | F1、B3 leave、S.leave、D.leave；B1 join、members 首讀。FR-007 | B12a/b |
| C13 | A 最後離開，A 原房碼失效 | B3 leave、B1 join、S.leave/join、D.leave/joinRoom。FR-007 | B13 |
| C14 | 已離席同鍵重送仍得原收據，舊憑證同步遭拒 | B3 leave/sync、S.leave/sync、D.leave/sync。FR-007/016 | B14a/b |
| C15 | 雙席房只有 A 準備，僅 A ready、沒有棋局 | F1、B1 ready、S.ready、D.ready、members/savedGame 首讀。FR-003 | B15 |
| C16 | B 也準備，指定 A 或 B 為先手，單一空盤 | F1、B1 ready、S.ready、D.ready；D.createGame 僅直接存取。FR-003 | D03、B16、J01 |
| C17 | 雙席同時準備及原鍵或新鍵再準備，只一局 | B1 ready、S.ready、D.ready、savedGame 首讀。FR-003/016 | B17a/b |
| C18 | 房外有效身分送準備，拒絕 | B1 ready、S.ready、D.ready。FR-016 | B18 |
| C19 | 合法空欄及非滿欄，落最低空格並換手 | F2、B2 moves、S.play、D.play、R.play；D.addMove 只驗順序保存。FR-004/005 | D04、B19 |
| C20 | 同鍵同手重疊或回應遺失後再送，只落一顆及換手一次 | B2 moves、S.play、D.play、moves 首讀。FR-016、SC-003 | B20，提交後失回應合 C36 |
| C21 | 同一玩家不同鍵對同一手選不同欄，只有一個成功 | B2 moves、S.play、D.play、moves 首讀。FR-005/016 | B21 |
| C22 | 非當前玩家送合法下一手，棋步不增 | F2、B2 moves、S.play、D.play、R.play。FR-005 | B22，J01 驗停用欄 |
| C23 | 當前成員送舊手或舊局，棋步不增 | B2 moves、S.play、D.play；R.play 只驗手數。FR-005、OpenAPI | B23a/b |
| C24 | 第 3 欄五顆時第六顆合法，滿六顆後才拒絕 | F2、B2 moves、S.play、D.play、R.play。FR-005、UI §5 | B19 併入六顆前，B24 留滿六後 |
| C25 | 當前成員送欄 0 或 8，越界 | B2 moves、S.play、D.play、R.play、F2。FR-005 | B25 兩組資料 |
| C26 | 終局後新操作落子，棋盤和勝方不變 | B2 moves、S.play、D.play、R.play、F2。FR-005/006 | B26 |
| C27 | 第三人持有效房外憑證送棋，拒絕 | B2 moves、S.play、D.play。FR-016 | B27 |
| C28 | 待確認舊盤留存，先收新 revision 再收同房舊回應，無倒退 | F2、B2 moves、B3 sync、瀏覽器可控回應。FR-004、UI §3.4–5 | F28a/b |
| C29 | 切到新房後收前一房回應，新房畫面不變 | F1/F2、B3 sync。UI §3.4 | F29 |
| C30 | 同機前景雙頁，成功確認至對手見新手及新回合 ≤2 秒 | F2、B2/B3。NFR-001、SC-002 | F30 |
| C31 | 雙頁建房、加入、準備，1/2 交替七手直連四 | F1/F2、B1–B3。US1 Independent Test、FR-001/003/004/006、SC-001 | J01 |
| C32 | 橫及兩斜合法棋譜末手連四 | R.play/snapshot、B2、S.play、D.play、savedGame 首讀。FR-006 | B32 三組 |
| C33 | 滿 42 手且無連四，和局 | R.play/snapshot、B2、S.play、D.play。FR-006 | B33 |
| C34 | 第 42 手同時滿盤及連四，連四優先 | R.play/snapshot、B2、S.play、D.play。FR-006 | B34 |
| C35 | 同一終局棋步及另一成員離開，先完成哪一個就保留哪一個 | B2/B3、S.play/leave、D.play/leave、R.play/resign。FR-006/008/016 | B35a/b；重疊時僅主張合法結果集合 |
| C36 | 未提交棋步及收據一起回滾；已提交失回應重送原棋步 | B2、S.play、D.play、moves/savedGame 首讀。D1/D2、FR-015/016 | D36 保留待建立故障窗口，已提交合 B20 |
| C37 | 終局同庫重啟，原身分讀回盤、起手及勝方 | F3、B3 sync、S.sync、D.sync、savedGame 首讀。FR-011/015/016 | B37，聊天資料另見 B74 |
| C38 | 未逾期成員於進行或暫停時主動離開，對手勝 | F3、B3 leave、S.leave、D.leave、R.resign。FR-008、OpenAPI | B38、F38；等待對方逾期分支留 B60c |
| C39 | 終局後離開、重送、另一人也離開，原裁定留存 | B3 leave、S.leave、D.leave、savedGame 首讀。FR-008/016 | B39a/b |
| C40 | B 最近確認在線，A 距最後同步 4.999 秒，B 合法落子 | B2、S.play、D.play、R.away/evaluate。FR-009 | B40 |
| C41 | 相同前提在 5.000 或 5.001 秒拒絕 B 落子，保留盤 | F3、B2、S.play、D.play；R.evaluate 判定，sync/assessRooms 另可寫。FR-009 | B41、J02 |
| C42 | A 暫離未到期，落子拒絕；傳訊不算返回；仍可主動離開 | B2/B3/B4、S.play/leave、D.play/leave；members 首讀。FR-008–010/012 | B42a/b；離開合 B38 |
| C43 | 在線成員合法落子或發訊息，最後在線不變 | B2/B4、S.play、D.play；members 首讀。FR-010/012 | D43、B43 |
| C44 | 手動評估遇資料失敗回滾，下一次依原在線時間判定 | D.assessRooms、members/savedGame；排程另可寫。plan B3、FR-010/015 | D44 待建立故障窗口，成功評估合 D61 |
| C45 | 一手棋後，A 29.999 秒原身分同步，B 在線，恢復原盤 | F3、B3 sync、S.sync、D.sync、R.checkIn。FR-009–011、SC-004 | B45、J02 |
| C46 | 兩人均暫離未到期，僅 A 同步，等待 B | B3 sync、S.sync、D.sync、R.checkIn。FR-009/010 | B46 |
| C47 | 停 HTTP 保留庫，原 A 分別在期限內與到期重啟同步 | F3、B3 sync、S.sync、D.sync、members/savedGame 首讀。FR-010/011/015 | B47a/b |
| C48 | A 正好 30 秒先同步，B 在線，B 超時勝、A 不續期 | B3 sync、S.sync、D.sync、R.checkIn/evaluate；D.assessRooms 另可寫；savedGame/members 首讀。FR-010 | D48、B48 |
| C49 | A 正好 30 秒同步，B 暫離但未到期，仍等待、A 不續期 | B3 sync、S.sync、D.sync、R.checkIn、savedGame/members 首讀。FR-010 | D49、B49 |
| C50 | A 已到期且房在等待，B 期限內原身分先同步，B 超時勝 | B3 sync、S.sync、D.sync、R.checkIn、savedGame/members 首讀。FR-010 | D50、B50 |
| C51 | 兩席同時到期，或等待到 B 也到期，作廢 | B3 sync、S.sync、D.sync/assessRooms、R.evaluate/checkIn、savedGame/members 首讀。FR-010/016 | B51、D61 |
| C52 | A 達 30 秒且原輪 A，B 在線，A 棋步拒絕且保存 B 超時勝 | B2、S.play、D.play、R.evaluate/play；sync/assessRooms 另可寫，savedGame/members/moves 首讀。FR-005/010、OpenAPI info/moves | D52、B52 |
| C53 | A 達 30 秒且原輪 B，仍在線的 B 送合法落子；拒絕且保存 B 超時勝 | 同 C52 入口，原輪和角色分開。FR-005/010 | D53、B53 |
| C54 | 逾期 A 發離開，拒絕但保存 B 超時勝、A 仍在原席 | B3 leave、S.leave、D.leave、R.evaluate/resign；sync/assessRooms 另可寫，savedGame/members 首讀。FR-008/010、OpenAPI | D54、B54 |
| C55 | 在線 B 在 A 到期時離開，先保存 B 超時勝，B 正常離席 | 同 C54 入口，成功離席分開。FR-008/010、OpenAPI | D55、B55 |
| C56 | 逾期 A 送合法訊息，拒絕且保存 B 超時勝 | B4 POST、GET 讀訊息，savedGame/members 首讀；sync/assessRooms 另可寫。FR-010/012/016、OpenAPI | B56 |
| C57 | 在線 B 於 A 到期傳合法訊息，保存 B 超時勝且新增一筆 | B4 POST/GET、savedGame/members 首讀；sync/assessRooms 另可寫。FR-010/012、OpenAPI、spec 入房前提 | B57 |
| C58 | 兩席已到期未裁定，分別由原輪落子、離開、聊天先觸發，拒絕且保存作廢 | B2/B3/B4、S.play/leave、D.play/leave、R.evaluate；savedGame/members 首讀。FR-010、OpenAPI info | D58a/b、B58a–c |
| C59 | A 到期，B 還在期限內且暫離；A 先落子、離開或傳訊，拒絕且等待 | 同 C58 入口，加 moves/GET messages 首讀。FR-010、OpenAPI info | D59a/b、B59a–c |
| C60 | 相同等待條件，未逾期暫離的 B 落子仍拒，傳訊不續期，主動離開照認輸 | 同 C59 入口，R.resign；savedGame/members 首讀。FR-008–010/012、OpenAPI leave/messages | D60a/c、B60a–c |
| C61 | 僅定時評估觸發 5 秒暫離、逾時勝、等待及雙逾期作廢 | D.assessRooms、R.evaluate；同步和相關命令也可寫，members/savedGame 首讀。plan B3、FR-009/010 | D61a–d；排程接線同庫風險保留 |
| C62 | 連四已裁定，跨 30 秒再同步、操作或評估，原結果不變 | B3、S.sync、D.sync/assessRooms、R.evaluate；savedGame 首讀。FR-006/010/016 | D62、B62；離房合 B39 |
| C63 | 原憑證遺失，房碼不能補入暫停或終局房，房外 Bearer 同步遭拒 | F3、B1/B3、S.join/sync、D.joinRoom/sync。FR-011/016 | B63a/b，入房合 C11 |
| C64 | 等候、對局、終局原席都能送讀，棋步和回合不變 | F4、B4 POST/GET；B3 sync 留整合。FR-012–015、入房前提 | B64、J03 |
| C65 | 非純白 1、99、100 碼位，含第 100 碼位是補充平面字的資料，接受並原樣保存 | F4、B4 POST/GET。FR-013、OpenAPI | B65 |
| C66 | 101 碼位、純白、空字串拒絕，原清單留存 | F4、B4 POST/GET。FR-013 | B66a/b、F66 |
| C67 | 其他房成員與只持房碼的第三頁讀、寫都拒絕，原房清單不變 | B4 GET/POST、F4、B3 sync（其他房狀態）。FR-013/016、SC-005 | B67a/b、J03 |
| C68 | A、B 合法訊息重疊，各一筆並共用一個嚴格遞增順序 | B4 POST/GET。FR-012/016、D4 | B68 |
| C69 | 同鍵同訊息重疊或丟回應後重送只留一筆 | B4 POST/GET。FR-016 | B69 |
| C70 | 同鍵改正文遭衝突，原文留存 | B4 POST/GET。FR-016 | B70 |
| C71 | 成員讀訊息不續期、不改棋局 | B4 GET、members/savedGame 首讀。FR-010/012/015 | B71 |
| C72 | 雙頁各一則、第三頁不能讀寫、原頁重整，雙方看到同序原文 | F4、B4、B3。US3 Independent Test、FR-012/013/015、SC-005 | J03 |
| C73 | 傳 <b>將軍</b>，對手顯示整段原文 | F4、B4。FR-014 | F73 |
| C74 | 同庫 HTTP 重啟，讀回已有棋步、終局及訊息 | B4 GET、B3 sync、F3/F4、savedGame 首讀。FR-015 | B74 |
| C75 | 未提交時訊息與收據一同回滾 | B4 POST/GET；無可確認的聊天 Store 指令。D1/D4、FR-015/016 | B75 待建立故障窗口 |
| C76 | 同機雙人落兩手，紅黃輪替 | F1。FR-017 | F76 |
| C77 | 人機玩家落首手，電腦回應，思考期間停用欄位 | F1。FR-017、UI §4 | F77 |
| C78 | 線上房及雙人棋盤呈現指定背景、棋色、字體 | F1/F2。FR-018、UI §2 | F78 |
