# 入選情境

沿用同層 [candidates.md](candidates.md) 全部 56 筆。合約與 UI 均位於專案相對路徑 `specs/001-connect-four-online/` 下的 `contracts/openapi.yaml` 及 `ui/plan.md`。D1～D4 見同目錄 `data/data-model.dbml`。Store、Domain 見 `reference/connect-four/backend/src/main/java/tw/connectfour/` 的公開參考宣告；HTTP、畫面屬待實作入口。

| 候選 | 前提、操作及預期 | 採用入口與案例或排除去向 | 來源 |
|---|---|---|---|
| C01 | 新憑證小明建房得新碼、等候及唯一席位 | Store.registerRoom＋members DS01；HTTP／F1 BE01、AJ01 | FR-001/015、createRoom、D1 |
| C02 | 同 ID 建房並送／回應遺失後重試，原房席和收據 | HTTP BE02，Store 首次建立併 DS01 | FR-016、合約總則 |
| C03 | 建房後同憑證同 ID 改暱稱、動作、目標，各報衝突且舊成果保留 | HTTP BE03a–c | FR-016、合約總則、D1 |
| C04 | 小明空白暱稱或 HTTP 無憑證，拒絕建房 | HTTP BE04a–b、F1 FE01 | FR-001、createRoom、UI §5 |
| C05 | 小華憑一席房碼加入唯一空席 | Store.joinRoom＋members DS02；HTTP／F1 BE05、AJ01 | FR-001/002、joinRoom |
| C06 | 第三人試滿席等候、關房、不存在碼、已開局、已終局，各拒且留舊席 | HTTP BE06a–e，關房併 DS05c，F1 FE03 | FR-002/011、joinRoom |
| C07 | 小華和小美同爭末席，僅一人得席 | Store.joinRoom＋members DS03、HTTP BE07 | FR-002/016、D1 |
| C08 | 小華同憑證同 ID 並送／重試原收據，新 ID 則已加入 | HTTP BE08a–b | FR-016、joinRoom |
| C09 | 小華填空房碼，提示缺少 | HTTP BE09、F1 FE02 | FR-001、joinRoom、UI §5 |
| C10 | 首席準備維持等候，次席準備後唯一空盤、兩種抽樣先手 | Store.ready＋members／savedGame DS04a–b、HTTP／F1 BE10、AJ01 | FR-003、markReady、D1/D2 |
| C11 | 雙席並準備只開一局，同命令重送原收據，開局後新準備無新局 | Store.ready DS06、HTTP BE11a–b | FR-003/016、markReady |
| C12 | 房外對真房準備，拒絕且準備不變 | HTTP＋Store.members BE12 | FR-016、markReady |
| C13 | 雙席等候且留守方已準備，另一席離開清準備，小美補位 | Store.leave／joinRoom＋members DS05a–b、F1 FE04 | FR-007、leaveRoom |
| C14 | 末席離開後舊碼不可加入 | Store.leave／joinRoom DS05c；HTTP、F1 併 BE06b、FE03 | FR-007、leaveRoom/joinRoom |
| C15 | 等候房離開同 ID 原收據且空快照；房外離開拒絕 | HTTP＋members BE13a–b | FR-016、leaveRoom |
| C16 | 前兩手同第 1 欄，按重力疊高且逐手換人 | Store.play＋moves／savedGame DS07；HTTP／F2 BE14、AJ01 | FR-004/005、playMove |
| C17 | 活棋單改角色、手數、棋局、滿欄、欄界、房外，另以等候房驗未開局；均拒且零新棋 | HTTP＋Store 唯讀 BE15a–h；F2 FE05 | FR-005/016、playMove |
| C18 | 同一手並送／遺失回應重試，原收據且只存一手 | Store.play＋moves DS08、HTTP BE16 | FR-016、SC-003、playMove |
| C19 | 先手同手數不同 ID 競爭，僅一手成功 | Store.play＋moves DS09 | FR-005/016、D2 |
| C20 | 終局新落子遭拒；合法勝手與當前玩家認輸交錯，只保留首裁 | HTTP BE17、Store.play／leave DS10，F2 併 AJ01 | FR-005/006/008/016 |
| C21 | 雙頁建房準備七手直連四，共房一局同勝方並鎖盤 | F1/F2 AJ01，底層直連併 DS11a | FR-001/003/004/006、SC-001 |
| C22 | 合法序列橫直雙斜連四、滿盤無連四、滿盤同時連四 | Domain.play／snapshot DS11a–b；持久化與雙頁併 DS10、AJ01 | FR-006 |
| C23 | 同房先收 9 再收 8、另一房較新回應均不能覆蓋當前盤面 | F2 FE06a–b；前端狀態匯出未證實 | FR-004、UI §3.4/5 |
| C24 | 兩前景頁確認一手至對頁新棋和回合不超過 2 秒 | F2＋B3 FE07 | NFR-001、SC-002 |
| C25 | 進入既有同機雙人及人機，紅黃輪替、電腦走棋時停用 | F1 FE08a–b | FR-017、UI §4 |
| C26 | 線上初局與前兩手呈現深藍、紅黃和指定字族 | F1/F2 FE09 | FR-018、UI §2 |
| C27 | A 末次確認後 4.999／5／5.001 秒，B 在線行棋或同步，界前可走，界後暫停 | Store.play／sync DS12a–b；HTTP BE18、F3 AJ02 | FR-009、D3 |
| C28 | A 於 29.999 秒以原憑證同步續期，B 在線續局，B 暫離等候 | Store.sync／members DS13a–b；F3 併 AJ02 | FR-010/011、sync |
| C29 | 已下一手，原頁重整與同庫重啟恢復原席棋步回合及期限；已裁定亦可重讀 | HTTP BE19a–b、F3 AJ02 | FR-011/015、SC-004、研究 §3–4 |
| C30 | 持房碼訪客同步／加入原房不得接管 | HTTP BE20a–b、F3 AJ02 | FR-011/016、joinRoom/sync |
| C31 | A 30 秒到期 B 在線且未裁定，A／B 各同步須存 B 逾時勝，僅 B 可續自己的時間 | Store.sync DS14a–b、HTTP BE21 | FR-010、合約總則/sync、D3 |
| C32 | A 已到期、B 暫離未到期，A 在 30 秒及之後同步皆等候且不續時 | Store.sync DS14c、HTTP 併 BE21 | 同 C31 |
| C33 | A 已到期、B 暫離未到期，B 同步續時並保存 B 逾時勝 | Store.sync DS14d、HTTP 併 BE21、F3 併 AJ02 | 同 C31 |
| C34 | B 隨後到期或雙方同時到期，原身分同步處理作廢，返回不改判 | Store.sync DS14e–f、HTTP 併 BE21、F3 併 AJ02 | 同 C31 |
| C35 | A 到期 B 在線未裁定，輪到 A 的合法落子被拒並在回應前存 B 逾時勝，不增棋或續期 | Store.play DS15a、HTTP BE22 | FR-005/010、合約總則/moves |
| C36 | 同 C35，當前玩家改 B，拒絕並存 B 逾時勝 | Store.play DS15b、HTTP 併 BE22 | 同 C35 |
| C37 | A 到期 B 暫離未到期，A 或 B 輪到時落子皆拒、仍等候，區分資格和暫停 | Store.play DS15c–d、HTTP 併 BE22 | 同 C35 |
| C38 | 雙方皆到期未裁定，當前成員落子被拒並存作廢 | Store.play DS15e、HTTP 併 BE22 | 同 C35 |
| C39 | 成員仍有資格且在線／暫離時離開，皆認輸鎖盤，不續時 | Store.leave DS16a–b、HTTP BE23a、F3 FE10 | FR-008/010、leaveRoom |
| C40 | A 到期 B 在線未裁定，A 離開遭拒、B 可離開，皆保存 B 逾時勝 | Store.leave DS16c–d、HTTP BE23b | FR-008/010、合約總則/leaveRoom |
| C41 | A 到期 B 暫離未到期，A 離開遭拒並等候 | Store.leave DS16e、HTTP 併 BE23b | 同 C40 |
| C42 | 同 C41，具資格的 B 離開則認輸、存 A 勝；自身不續時 | Store.leave DS16f、HTTP 併 BE23b；離席者時間列觀測缺口 | 同 C40 |
| C43 | 雙方皆到期且未裁定，任一方離開遭拒並存作廢 | Store.leave DS16g、HTTP 併 BE23b | 同 C40 |
| C44 | 先前已具勝負，再離開僅釋位、重送原收據 | Store.leave DS16h、HTTP BE23c | FR-008/016、leaveRoom |
| C45 | 無客戶端請求，時間跨 5／30 秒，獨立評估暫停、等待、逾時勝、作廢 | Store.assessRooms＋savedGame／members DS17；暫停／等待保存與排程接線列觀測缺口 | FR-009/010、plan B3、研究 §3 |
| C46 | 評估中途寫入錯誤回滾、再評估依原時間 | 列風險；Store.assessRooms 可呼叫，Connections 未證實可可靠注入部分寫入後故障 | plan B3、D3 |
| C47 | 有資格成員在等候、對局、暫停、終局送讀合法文字，暱稱、順序正確，盤面不動 | HTTP POST/GET BE24、F4 AJ03 | FR-012/015、messages |
| C48 | 1／99／100 Unicode 碼位（含補充平面）成功，101 與純空白各拒 | HTTP BE25a–c、F4 FE11 | FR-013、messages、UI §5 |
| C49 | 房外僅有房碼、其他房憑證、已離席舊憑證讀寫遭拒，零訊息 | HTTP POST/GET/sync BE26a–c、F4 AJ03 | FR-013/016、SC-005 |
| C50 | 成員送 <b>將軍</b>，另一頁顯示字面 | F4 FE12；原文併 BE24 | FR-014、UI §5 |
| C51 | 同訊息並送／遺失回應重試一筆；不同訊息並送各存一筆全房同序；同 ID 改字串衝突 | HTTP POST/GET BE27a–c；無已確認聊天 Store 寫入口 | FR-016、D1/D4、messages |
| C52 | 兩人交換訊息後原頁重整、同庫重啟，順序暱稱內容棋局一致，房外零則 | F4 AJ03、HTTP BE28；房外併 BE26 | FR-012/013/015、SC-004/005 |
| C53 | A 到期 B 在線未裁定，A 發訊拒、B 可發，均應保存 B 逾時勝且不續時 | HTTP POST/GET＋Store 唯讀 BE29a–b；保存歸因列限制 | FR-010/012、合約總則/messages |
| C54 | A 到期 B 暫離未到期，A 拒絕、B 可發且仍等候、不續時 | HTTP＋Store 唯讀 BE29c–d | 同 C53 |
| C55 | 兩人皆到期未裁定，任一方發合法訊息遭拒且應保存作廢 | HTTP＋Store 唯讀 BE29e；保存歸因列限制 | 同 C53 |
| C56 | 未到期 A 暫離、B 在線，A 發訊或讀訊各自均不得續時 | HTTP POST/GET＋Store.members BE30a–b | FR-010、messages |
