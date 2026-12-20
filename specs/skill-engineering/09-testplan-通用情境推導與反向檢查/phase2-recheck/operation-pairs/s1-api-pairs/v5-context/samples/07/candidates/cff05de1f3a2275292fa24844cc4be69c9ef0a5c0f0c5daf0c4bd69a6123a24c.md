C01 小明首次建房 → 取得房碼及一席 ｜ FR-001/015，F1、B1 create、Service.create、Store.registerRoom/createRoom，members 取證；
C02 同憑證同建房並送或遺失回應後重送 → 原收據且只有一房 ｜ FR-016，B1 create、Service.create、Store.registerRoom；
C03 純空白暱稱或空白房碼 → 拒絕提示 ｜ FR-001、UI §5，F1、B1 create/join
C04 小華用正確房碼加入單席房 → 同房不同席 ｜ FR-001/002，F1、B1 join、Service.join、Store.joinRoom/addMember，members 取證；
C05 不存在或已關閉的房碼 → 拒絕加入 ｜ FR-002/007，F1、B1 join、Service.join、Store.joinRoom；
C06 滿席等候房第三人加入 → 房滿 ｜ FR-002，同 C05；
C07 已開局第三人持碼加入 → 不取得原席 ｜ FR-011，同 C05；
C08 兩個訪客並行搶一空席 → 只有一人加入 ｜ FR-002/016，同 C04；
C09 同一加入並送或遺失回應後重試 → 原收據及唯一席位 ｜ FR-016，同 C04 的命令入口；
C10 已有席位者用新 ID 加入 → 不獲第二席 ｜ FR-016，同 C04
C11 第一位準備 → 只記其準備且無棋局 ｜ FR-003，F1、B1 ready、Service.ready、Store.ready，members/savedGame 取證；
C12 第二位準備，固定首手選紅／選黃 → 一局空盤且雙方同見指定先手 ｜ FR-003，同 C11；
C13 雙人並行準備、同席重送、開局後新 ID 再準備 → 仍一局且重送回原收據 ｜ FR-003/016，同 C11；
C14 房外準備 → 拒絕不開局 ｜ FR-016，同 C11
C15 等候房有人離開且另一席已準備 → 清除準備、可補位 ｜ FR-007，F1/F3、B3 leave、Service.leave、Store.leave，members 取證；
C16 最後一位離開 → 舊房碼失效 ｜ FR-007，同 C15，join 取證；
C17 同一離房重送 → 仍只離開一次，回原收據、room 為 null ｜ FR-016，同 C15；
C18 房外離房 → 拒絕且席位不變 ｜ FR-016，同 C15；
C19 同憑證同 ID 改輸入、動作或房間 → 衝突且原效果保留 ｜ FR-016、合約 info、D1，B1～B4 命令、Service 及有收據之 Store 命令
C20 合法落欄 1、7 或疊在半滿欄 → 落最低空格,手數加一且輪替 ｜ FR-004/005，F2、B2 moves、Service.play、Store.play、Domain.play，moves/savedGame 取證；
C21 原操作並送或重試 → 同收據、只一手及一次換手 ｜ FR-016/SC-003，同 C20 的收據入口；
C22 同一手不同 ID 並送 → 只有一手成功 ｜ FR-005/016，同 C20；
C23 非當前席 → 拒絕、棋局不變 ｜ FR-005，同 C20；
C24 舊手數或異棋局 ID → 拒絕、棋局不變 ｜ FR-005，同 C20（Domain 無棋局 ID 參數）；
C25 欄滿 → 拒絕、棋局不變 ｜ FR-005，同 C20；
C26 欄 0 或 8 → 拒絕、棋局不變 ｜ FR-005，同 C20；
C27 終局後落子 → 拒絕、終局與棋步不變 ｜ FR-005/006/016，同 C20；
C28 未開局落子 → 拒絕、不開局 ｜ 合約 playMove，B2 moves、Service.play、Store.play；
C29 房外落子 → 拒絕且不洩漏棋局 ｜ FR-016，同 C28
C30 直、橫、兩種斜向連四 → 宣告正確勝方、鎖盤 ｜ FR-006，F2、B2 moves、Service.play、Store.play、Domain.play，savedGame 首讀；
C31 42 手填滿無連四 → 和局 ｜ FR-006，同 C30；
C32 42 手最後才成線 → 連四優先 ｜ FR-006，同 C30
C33 雙頁建房準備並交替七手 → 共用一局並同見直連四勝方 ｜ US1 Independent Test、SC-001，F1/F2、B1/B2/B3；
C34 版本 9 先到版本 8 後到 → 新盤不回退 ｜ FR-004，F2、B2 命令與 B3 同步快照；
C35 切房後才收上一房回應 → 維持本房 ｜ UI §3.4，同 C34；
C36 同機及人機模式各下一手 → 既有入口可對戰 ｜ FR-017，F1；
C37 顯示線上棋盤 → 深藍背景、紅黃棋、系統 sans-serif ｜ FR-018，F1/F2；
C38 本機兩前景頁落子成功 → 對手 2 秒內見新盤新回合 ｜ NFR-001/SC-002，F2、B2 成功與 B3 同步
C39 尚具資格者在對局進行或暫停時離開 → 判認輸、對手勝、停盤 ｜ FR-008，F3、B3 leave、Service.leave、Store.leave、Domain.resign/finish，savedGame 首讀；
C40 連四後再離房或到期 → 不改已確認終局 ｜ FR-008/010/016，B3 leave/sync/定時、B2 moves、B4 POST、Service.leave/sync、Store.leave/sync/assessRooms，savedGame 首讀；
C41 連四最後一手和有資格者認輸並送 → 只保留先確認的終局 ｜ FR-006/008/016，B2 moves、B3 leave、Service.play/leave、Store.play/leave、Domain.play/resign，savedGame 首讀
C42 A 未滿 5 秒未回、B 同步 → 仍行棋 ｜ FR-009，F3、B3 sync、Service.sync、Store.sync/assessRooms、Domain.away/evaluate/checkIn；
C43 A 恰 5 秒、B 是在線當前席且下合法手 → 暫停、拒落且不續期 ｜ FR-009/010，B2 moves、Service.play、Store.play；B3 sync/定時亦可暫停，moves/members 首讀；
C44 A 恰 5 秒定時評估 → 暫停 ｜ FR-009、plan B3，排程、Store.assessRooms、Domain.evaluate；B3 sync 等其他評估亦可寫；
C45 A 恰 5 秒時 A 同步且 B 在線 → A 續期且可行棋 ｜ FR-009/010，B3 sync、Service.sync、Store.sync、Domain.checkIn，members 首讀
C46 A 暫離且未滿 30 秒、B 在線，A 重整返回 → 原席原盤原回合 ｜ FR-010/011，F3、B3 sync、Service.sync、Store.sync、Domain.checkIn；
C47 同 C46 但先重啟 HTTP 且保留資料庫 → 原席原盤原回合 ｜ FR-011/015，同 C46；
C48 A 未到期且 B 仍暫離，A 同步 → 只續 A 且仍等 B ｜ FR-010，同 C46，members 首讀；
C49 A 恰 30 秒 B 在線，由 A 同步 → 200 可讀 B 逾時勝，A 不續期 ｜ FR-010，B3 sync、Service.sync、Store.sync、Domain.checkIn；其他評估寫入者為定時、moves、leave、POST messages，savedGame/members 首讀；
C50 同 C49 由 B 同步 → 保存 B 勝並只續 B ｜ FR-010，同 C49；
C51 A 恰 30 秒 B 暫離未到期，由 A 同步 → 可讀等待，無人續期 ｜ FR-010，同 C49；
C52 同 C51 由 B 在自身期限前同步 → B 仍可返回且勝 ｜ FR-010，同 C49；
C53 雙席恰到期任一席同步 → 保存作廢且不續期 ｜ FR-010，同 C49；
C54 已超過 30 秒的 A 同步既定終局 → 終局和時間不變 ｜ FR-010/016，同 C49；
C55 定時遇 A 到期而 B 在線／暫離／到期 → 分別保存逾時勝／持續等候／作廢，不續期 ｜ FR-010、plan B3，排程、Store.assessRooms、Domain.evaluate；其他評估可另寫，savedGame/members 首讀
C56 A 恰到期且是當前席、B 在線，A 送合法手 → 拒絕、保存 B 逾時勝、手數時間不變 ｜ FR-005/010，B2 moves、Service.play、Store.play；B3 sync/定時、B3 leave、B4 POST 可另行裁定，Domain.evaluate 無提交，savedGame/moves/members 首讀；
C57 同 C56 由在線當前席 B 落子 → 手不落盤、保存 B 逾時勝、不續期 ｜ 同 C56；
C58 A 到期且是當前席，B 暫離未到期，A 落子 → 拒絕、等待、不更改棋步或在線時間 ｜ 同 C56；
C59 同 C58 由未到期但暫離的當前席 B 落子 → 拒絕、仍等待、不當作返回 ｜ 同 C56；
C60 雙席到期由當前席落子 → 拒絕、作廢、不更改棋步或時間 ｜ 同 C56；
C61 期限內合法落子 → 不更新任一席最後在線 ｜ FR-010，同 C56
C62 A 到期 B 在線，A 離房 → 拒絕且保存 B 逾時勝、無續期 ｜ FR-008/010/016，B3 leave、Service.leave、Store.leave；定時、sync、moves、POST messages 可另裁定，Domain.resign/evaluate 無提交，savedGame/members 首讀；
C63 同 C62 由在線 B 離房 → 先保存 B 逾時勝，再離房不改裁定 ｜ 同 C62；
C64 A 到期 B 暫離未到期，A 離房 → 拒絕、等待、無續期 ｜ 同 C62；
C65 同 C64 由仍具資格 B 離房 → 認輸而由 A 勝 ｜ 合約 leaveRoom、FR-008，同 C62；
C66 雙席到期由 A 離房 → 拒絕且保存作廢 ｜ 同 C62；
C67 合格席成功離房 → 離房不更新最後在線 ｜ FR-010，B3 leave、Service.leave、Store.leave；members 只讀有效席，無離房者時間觀測
C68 一手後隔離一席並依情境返回／逾時 → 雙頁顯示等待及續盤／逾期 ｜ US2 Independent Test，F3/B3/B2；
C69 第三人僅持房碼或他房有效憑證同步 → 拒絕、取不到原席 ｜ FR-011/016，B3 sync、Service.sync、Store.sync、F3；
C70 評估寫入發生資料存取錯誤 → 回滾，下一次依原時間判定 ｜ plan B3、D1/D2/D3，Store 交易及合約命令，公開故障控制未知
C71 原席在等候、對局、終局傳送 1 字 → 按序寫入且棋盤回合不變 ｜ FR-012/015，F4、B4 POST/GET、B3 同步快照、D4，無 Store 聊天公開宣告；
C72 99 或 100 個非 BMP 碼位 → 原文全數保存 ｜ FR-013，同 C71；
C73 101 個碼位 → 拒絕且列表不變 ｜ FR-013，同 C71；
C74 純空白 → 拒絕且列表不變 ｜ FR-013，同 C71；
C75 房外 GET 或 sync → 拒絕、不洩漏訊息 ｜ FR-013/SC-005，B4 GET、B3 sync、F4；
C76 房外 POST → 拒絕且列表不變 ｜ FR-013/016，B4 POST、GET 首讀；
C77 同一訊息並送或重播 → 同收據同序號且只一筆 ｜ FR-016，B4 POST/GET；
C78 不同訊息並送 → 兩筆不同序號，兩席次序一致 ｜ FR-012/016，同 C77；
C79 傳 <b>將軍</b> → 接收畫面可見原字串 ｜ FR-014，F4、B4 POST/GET；
C80 雙席依次傳、房外讀寫、原頁重整 → 原次序、身分、盤面及回合保留，房外零資料 ｜ US3 Independent Test，F4/B4/B3；
C81 重啟服務再恢復 → 保留訊息次序、已確認棋局及終局 ｜ FR-015/SC-004，F3/F4、B4 GET、B3 sync
C82 A 到期 B 在線，A 送合法訊息 → 拒發，保存 B 勝且不續期 ｜ FR-010/013/016，B4 POST、GET 只讀訊息；定時、sync、moves、leave 可另裁定，savedGame/members 首讀，聊天 Store 宣告缺；
C83 同 C82 由在線 B 送 → 先裁 B 勝，原成員訊息成功且不續期 ｜ FR-010/012，同 C82；
C84 A 到期 B 暫離未到期，A 送 → 拒發且等待，不續期 ｜ 同 C82；
C85 同 C84 由 B 送 → 訊息成功但仍等待，B 不因發訊回房 ｜ FR-010/012，同 C82；
C86 雙席到期 A 送 → 拒發且保存作廢 ｜ FR-010，同 C82；
C87 正常送訊息 → 不更新在線 ｜ FR-010，B4 POST、members 首讀；
C88 合格原席在另一席到期時 GET 訊息 → 讀取不評估裁定也不續期 ｜ 合約 listMessages，B4 GET、savedGame/members 首讀
