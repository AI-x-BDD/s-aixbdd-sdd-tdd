建房與入房 C01 小明建房、小華用回傳房碼加入 → 同房各有席位 ｜ FR-001；F1、B1 create/join、Service create/join、Store registerRoom/joinRoom；
C02 第三人加入已滿等候房 → 房滿拒絕 ｜ FR-002；F1、B1 join、Service join、Store joinRoom；
C03 加入不存在或關閉的房碼 → 無效拒絕 ｜ FR-002/007；F1、B1 join、Service join、Store joinRoom；
C04 兩名訪客競爭唯一空位 → 一人加入 ｜ FR-002/016；B1 join、Service join、Store joinRoom；
C05 建房或加入的成功回應遺失，以相同識別重送 → 原房原席原收據 ｜ FR-016、合約；B1 create/join、Service create/join、Store registerRoom/joinRoom；
C06 原憑證與原操作 ID 改送不同動作、目標或輸入 → 拒絕且無新效果 ｜ FR-016、合約；B1～B4 有收據命令、同名 Service/Store 宣告；
C07 等候房兩個空格暱稱、加入時空房碼 → 依欄提示 ｜ UI §5；F1 表單；
C08 房外身份或缺憑證呼叫受保護操作 → 拒絕並不揭露房況 ｜ FR-016、合約；B1 ready、B2 moves、B3 sync/leave、B4 GET/POST；有宣告之 Service/Store，GET messages 唯讀
準備 C09 只有小明準備 → 等候且未開局 ｜ FR-003；F1、B1 ready、Service ready、Store ready；Store members/savedGame 唯讀；
C10 雙方準備，含兩種首手 → 同一空盤，雙方首手一致 ｜ FR-003；F1、B1 ready、Service ready、Store ready；
C11 相同 ID 重送、不同 ID 重按及雙方同時準備 → 只建立一局 ｜ FR-003/016；F1、B1 ready、Service ready、Store ready；savedGame 唯讀，createGame 另可寫局
等候離開 C12 雙方已入席、留守者已準備，另一人離開 → 空席釋出且清準備，新人可補位 ｜ FR-007；F1/F3、B3 leave、Service leave、Store leave；members 唯讀，B1 join 可另改席；
C13 最後一人離開，重送後再以原碼加入 → 原收據無房況且原碼失效 ｜ FR-007/016；F1/F3、B3 leave、Service leave、Store leave；B1 join 驗拒絕
落子 C14 當前席以正確棋局與手數在 1 或 7 欄落子，含已有棋子的欄 → 最低空格新增一顆並換手 ｜ FR-004/005；F2、B2 moves、Service play、Store play、Domain play；moves/savedGame 唯讀，addMove 可另寫；
C15 非當前席送當手 → 拒絕不落子 ｜ FR-005；同 C14 執行與首讀；
C16 當前席用非當前局 ID、舊手數或未來手數 → 拒絕不落子 ｜ FR-005、合約；B2/Service/Store play；
C17 第六顆入同欄後再落同欄 → 第六顆成功、第七顆拒絕 ｜ FR-005；同 C14；
C18 欄 0、8 → 拒絕不落子 ｜ FR-005；F2、B2/Service/Store/Domain play；
C19 在等候房或終局後落子 → 拒絕且不動已確認狀態 ｜ FR-005、合約；B2/Service/Store play；
C20 同一手同 ID 同時送出或遺失回應後重送 → 同收據且只增加一手 ｜ FR-016、SC-003；B2/Service/Store play；
C21 同一手兩個不同 ID 同時提交兩欄 → 只確認一手 ｜ FR-005/016；B2/Service/Store play；
C22 連四最後手和有效對手離開競合 → 第一確定終局保留 ｜ FR-006/008/016；B2 play、B3 leave 及對應 Service/Store；savedGame 首讀
終局 C23 直、橫、兩種斜向連四 → 勝方為成線玩家 ｜ FR-006；F2、B2/Service/Store/Domain play；
C24 41 手尚無連四，42 手不成線或成線 → 分別和局或連四 ｜ FR-006；F2、B2/Service/Store/Domain play；
C25 已結束後再離開、同步或定時評估 → 原結果不改 ｜ FR-016；F3、B3 leave/sync，Service/Store leave/sync、Store assessRooms、Domain evaluate/resign/finish；savedGame 唯讀
雙頁同步與模式 C26 比較有效落子後兩頁 → 盤面、手數、回合一致且只當前席可下 ｜ FR-004；F2、B2 moves、B3 sync、Service/Store sync；
C27 新版 9 後交付舊版 8 或異房較高版本 → 畫面留在當前房版本 9 ｜ FR-004、UI §3.4/5；F2 瀏覽器，Node runner 待公開狀態入口；
C28 本機前景兩頁無額外延遲，量成功確認到對手見棋步與新回合 → 每手 ≤2 秒 ｜ NFR-001、SC-002；F2/B2/B3；
C29 模式選單分別進同機雙人或人機並走棋；線上查看桌遊樣式 → 既有玩法可操作且線上指定色與字體 ｜ FR-017/018；F1/F2
5 秒與續局 C30 停止小明同步，小華在 4.999 秒和 5 秒同步、之後當前席小華落子 → 界線前行棋、界線起暫停拒絕 ｜ FR-009；F3、B3 sync、B2 moves、Service/Store sync/play、Store assessRooms、Domain away/evaluate/checkIn；members/savedGame 唯讀；
C31 小明 29.999 秒原憑證同步，小華在線 → 原位復局且只同步者續期 ｜ FR-010/011；F3、B3 sync、Service/Store sync、Domain checkIn；members/savedGame 首讀；
C32 同一原頁重整或重啟 HTTP 後重連 → 原房席盤回合和結果 ｜ FR-011/015、SC-004；F3、B3/Service/Store sync；
C33 房外小美持碼加入已開局房或自行同步 → 無法接管席位 ｜ FR-011/016；F1/F3、B1 join、B3 sync、同名 Service/Store；
C34 小明仍具資格時分別在正常對局及暫停對局離開 → 小華勝且鎖盤 ｜ FR-008；F3、B3/Service/Store leave、Domain resign；savedGame 首讀
30 秒同步及定時 C35 小明剛到期、小華在線，小明同步或小華同步 → 完成小華逾時勝，小明不續期，僅合格同步者可續期 ｜ FR-010、合約；F3、B3/Service/Store sync、Store assessRooms、Domain evaluate/checkIn；members/savedGame 唯讀；
C36 小明剛到期、小華離線但未到期，小明同步或定時評估 → 等待且不得重設小明期限 ｜ FR-010；F3、B3/Service/Store sync 或 Store assessRooms、Domain evaluate/checkIn；members/savedGame 唯讀；
C37 延續等待，合格小華在其 30 秒前同步 → 小華勝 ｜ FR-010；F3、B3/Service/Store sync、Domain checkIn；savedGame 唯讀；
C38 等待至小華剛到期或兩人同時到期 → 作廢；逾期回來只讀維持裁定 ｜ FR-010；F3、B3/Service/Store sync、Store assessRooms、Domain evaluate/checkIn；savedGame/members 唯讀；
C39 沒有同步或其他寫請求，定時評估跨 5 或 30 秒 → 按門檻與雙方資格提交應有狀態 ｜ plan B3、FR-009/010；Store assessRooms、B3 定時處理、Domain evaluate；members/savedGame 唯讀，前者僅能讀時間，後者僅能讀終局；
C40 房交易資料存取失敗，後續用原在線時間重新評估 → 該房回滾，重試提交應有狀態 ｜ plan B3、DBML；Store assessRooms/sync、B3 sync；無公開故障注入證據
30 秒其他命令 C41 小明當前回合剛到期、小華在線；小明送正確手 → 拒絕且盤手不變，回應前保存小華逾時勝 ｜ FR-005/010、合約；F2、B2/Service/Store play、Domain play/evaluate；Store savedGame/moves/members 唯讀、GET messages 只讀訊息；其他同步、離開、發訊息及定時評估可另裁定；
C42 小華當前回合且在線，小明剛到期；小華送正確手 → 不新增棋步且保存小華逾時勝 ｜ 同 C41 來源與候選；
C43 小明到期，小華尚離線但未到期；輪到小明或小華的一方送正確手 → 拒絕、仍等待且兩方均未續期 ｜ FR-009/010、合約；同 C41 候選；
C44 雙方剛到期，當前席送正確手 → 拒絕且保存作廢 ｜ 同 C41 來源與候選；
C45 小明到期、小華在線；小明離開或小華離開 → 先保存小華逾時勝，小明離開拒絕，小華離開不得改判 ｜ FR-008/010/016、合約；F3、B3/Service/Store leave、Domain resign/evaluate；savedGame/members 唯讀，同步、落子、發訊息及定時評估可另裁定；
C46 小明到期而小華未到期但離線；小明離開 → 拒絕、維持等待與兩個期限 ｜ FR-010、同 C45 候選；
C47 相同等待前提下小華離開 → 仍具資格者認輸，無在線續期 ｜ FR-008/010、leave 合約；同 C45 候選；
C48 雙方已到期，任一原玩家離開 → 拒絕且保存作廢 ｜ FR-010、同 C45 候選；
C49 小明剛到期、小華在線，小明送合法文字 → 拒絕、不新增訊息、不續期且保存小華逾時勝 ｜ FR-010/013/016、合約；F4、B4 POST；GET messages 和 Store savedGame/members 唯讀；同步、落子、離開、定時評估可另裁定；
C50 小華在線送合法文字、小明剛到期 → 保存小華逾時勝且有權席訊息成功 ｜ FR-010/012、聊天及終局會籍；同 C49 候選；
C51 小明到期，小華離線未到期，分由兩人送合法文字 → 逾期方拒絕、有資格方可聊天，維持等待且兩者均不續期 ｜ FR-010/012、合約；同 C49 候選；
C52 雙方到期，原玩家發合法訊息 → 拒絕、不新增且保存作廢 ｜ FR-010、同 C49 候選；
C53 未到期時合法落子、離開、聊天或讀聊天 → 均不刷新最後在線時間 ｜ FR-010、合約；B2 moves、B3 leave、B4 POST/GET，宣告的 play/leave、members 唯讀，sync 可另刷新
房內聊天與復原 C54 兩席先後送「你好」與「換你了」後同頁重整 → 兩人同序同發訊者，棋盤回合不動 ｜ FR-012/015、SC-004/005；F4、B4 POST/GET、B3 sync；
C55 小美持房碼帶自己的憑證 GET 或 POST → 拒絕且無訊息外洩或新增 ｜ FR-013/016、SC-005；F4、B4 POST/GET、B3 sync；
C56 兩空格、101 碼位 → 拒絕且保留已確認訊息 ｜ FR-013；F4、B4 POST，GET 首讀；
C57 1、99、100 個碼位含補充平面字元 → 接受且原文保留 ｜ FR-013、合約；F4、B4 POST/GET；
C58 送 <b>將軍</b> → 畫面文字原樣且沒有 b 元素 ｜ FR-014；F4、B4 POST/GET；
C59 相同 ID 重送或同時發同一操作；兩不同成員各送一則 → 一操作一筆，獨立訊息共享遞增順序 ｜ FR-012/016；B4 POST/GET；
C60 終局原身分重啟後讀同房結果與訊息 → 同席同盤同結果同序 ｜ FR-015、合約；F3/F4、B3 sync、B4 GET；Store savedGame/moves/members 可唯讀部分結果，未有聊天 Store 宣告
