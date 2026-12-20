# 四子棋線上雙人對戰｜選案前候選

## 規劃輸入與語意檢查

目標為 `specs/001-connect-four-online/spec.md`，同目錄的 plan、techstack、research、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md 均已核對。無通知規劃與既有 testplan。下文的規格、合約、UI、資料與研究均指上述目錄內文件。

- FR-009、FR-010 與 OpenAPI info.description、syncRoom、playMove、leaveRoom、sendMessage 共同決定時間競合。在操作前已滿 30 秒且對手仍在線，回應前須保存 timeout，即使落子或離開因到期遭拒。排程後補與回應前保存會得出不同的首次保存結果，合約只允許後者。若對手尚可續局但仍離線，維持等待，其後由對手返回或雙方到期決定。只有同步能更新期限。FR-005 的拒絕維持盤面與手數，結果受期限例外約束。有效離房可使尚未裁定的對局認輸；已因時間門檻裁定時只離房。受保護角色與狀態可決定，沒有需上游選政策的必要斷言。
- 保存、接線及事件歸因依研究 §3–4 與 `reference/connect-four/backend` 的參考摘錄評估。Store 的 members、moves、savedGame 是已見只讀入口。HTTP 環境註冊時鐘與先手、共享同一 MySQL；online 參考有每 1000 ms 執行的排程。參考沒有保證可停用單一排程，也未證明服務建構所需依賴或 B4 的等價公開寫入方法。

## 合併前業務情境及公開候選

| 情境與必要結果 | 目標操作候選 | 首讀／可另改寫結果的入口 | 初選 |
| --- | --- | --- | --- |
| 建房、有效房碼入唯一空席、兩個新人爭最後一席、滿房、未知碼、已關房碼、已開局、同憑證新操作 | F1、B1 create/join、Service create/join、Store registerRoom/joinRoom；Store createRoom/addMember 是較小的建立／加席效果 | members 只讀有效席；join、leave 可改席，重送可掩蓋首次回應遺失 | 保留 B1 與 F1，D1 選可保存收據的 Store 寫入；低階加席限建立前提 |
| 兩人分別準備、同操作重送、不同操作再準備、同時準備 | F1、B1 ready、Service ready、Store ready；Store createGame 只建立棋局 | savedGame 只讀；第二 ready 可補第一次漏開局 | 兩 ready 回應與首讀，核對同局 |
| 等候房釋位與清準備、最後一席關房、離開重送 | F1/F3、B3 leave、Service leave、Store leave | members、savedGame；新人 join、另一席 ready 或 leave 會改狀態 | 補位前先讀剩下一席未準備；查舊碼是否失效 |
| 正常落子重力、錯玩家、舊棋局或手數、上下界、滿欄、終局拒絕、同一手重送與重疊、新操作競爭手數 | F2、B2 play、Service play、Store play、OnlineRoom.play；addMove 只保存棋步 | OnlineRoom.snapshot、moves、savedGame；其他落子可改盤，sync／排程可裁定 | 依違反條件分資料；收據與棋步分開讀 |
| 橫直兩斜、42 手無連四、末手同時滿盤連四、後續操作不得改判 | B2 play、Service play、Store play、OnlineRoom.play；OnlineRoom.finish 只施加結果 | savedGame、snapshot；同步、離開、排程或重試可動結果 | 保留最後合法手及 UI 終局，後續裁定競合另列 |
| 兩頁一致、非當前回合禁用、版本 9 後送達 8、異房快照 | F2 使用者畫面；B3 sync 產生快照並更新在線 | DOM 只讀；合法新回應能掩蓋回退 | 控制回應交付，首讀在再同步前 |
| 兩頁確認至對手可見 ≤2 秒；模式、外觀 | F1/F2 UI | 兩頁 DOM 與同一單調時計；後續快照可能補正顯示 | NFR 實測每筆，保留模式與色彩 |
| 離房認輸，進行或暫停、離開重送與另一操作競合 | F3、B3 leave、Service leave、Store leave、OnlineRoom.resign | savedGame、members；評估、sync、play 或 chat 可能先裁定 | 離開前的時間資格分開；域規則僅輔助 |
| 5 秒前／正好／之後；尚未到期時在線對手嘗試落子 | F3、B3 sync、B2 play、Service sync/play、Store sync/play、Store assessRooms、Service assessRooms、排程、OnlineRoom.evaluate/checkIn/away | members、savedGame、moves；同步會續期，排程可先暫停 | 暫停顯示與合法輪次上的拒絕各有斷言 |
| 29.999 秒原身分返回、等候另一席、重啟保留、房碼冒充 | F3 重整、B3 sync、Service sync、Store sync、OnlineRoom.checkIn；B1 join 可嘗試入房但不能續期舊席 | members/savedGame/moves；其它 sync 可提前恢復或續期 | 保持同資料庫，核對原識別、棋盤、手數、訊息與原在線時間 |
| 30 秒到期後 sync：到期者讀取；有效對手在線／已離線仍可返回／雙方到期；有效對手在自己期限內回來；既有終局保持 | F3、B3 sync、Service sync、Store sync；Store/Service assessRooms、排程與 evaluate/expired 能先判期限，域 checkIn 可模擬返回 | members 不續期，savedGame 讀結果，moves 讀棋步；HTTP sync 可裁定與更新時間 | 分離等待、回來勝、雙到期作廢、已有終局的前提 |
| 30 秒到期後 play：到期者仍是原當前席、有效對手是當前席且在線、有效輪次但對手仍在等待；雙到期 | F2、B2 play、Service play、Store play；域 play 只查棋局、evaluate 只算時效，沒有同一授權交易證據 | savedGame、members、moves；sync、leave、sendMessage、assessRooms 與排程可能補判 | HTTP 留授權及拒絕碼，候選較小交易驗首讀 |
| 30 秒到期後 leave：到期者有效會員憑證但操作資格已失；在線者離開前對手已到期；仍合資格但離線的對手離房 | F3、B3 leave、Service leave、Store leave、OnlineRoom.resign | savedGame、members、moves；排程、sync、play、sendMessage 可能先裁定，sync 還會改在線 | 兩個角色分開；驗釋位與正確先裁定，等待狀態仍許可合資格者認輸 |
| 30 秒到期後 sendMessage：到期者拒絕，仍在線對手可在已裁定房合法發送，仍離線具資格者與已過期對手仍待定；雙到期 | F4、B4 POST；無可確認的等價 Service／Store；域 evaluate 只算結果，排程／Store assessRooms 可保存期限裁定但不發送與核對操作者 | B4 GET 只讀訊息；savedGame、members 讀保存；sync、play、leave、排程可補裁定 | 分角色驗收回應及訊息；HTTP 歸因待反查 |
| 落子、離房、發訊息、讀訊息不續在線；舊憑證重返不續期 | B2/B3/B4、已見 Service/Store 對應操作；B4 無較低已證實寫入 | members 讀原時間，離房後只列有效席；sync 可掩蓋時間錯誤，排程可改結果 | 成員仍在房時首讀原時間；離房者時間不可直接驗 |
| 聊天 1／99／100／101 個碼位、全空白、保留標記、等候／進行／終局、雙席提交不同操作、同操作重送、訪客讀寫 | F4、B4 POST/GET；D4 以 B4 加同庫重啟觀察 | GET 只讀；POST 可追加，sync 附訊息但會續期；其他房可檢查隔離 | 以 Unicode 非 BMP 字元區分碼位與 UTF-16；原序與棋局單獨查 |
| 已確認資料跨重啟；請求回應遺失、操作 ID 與不同動作／目標／輸入衝突、交易部分失敗 | B1–B4；Store 對應已宣告准入／落子／離開／同步；D4 經 B4；F2/F3/F4 重整 | savedGame/members/moves、GET messages；同步可修復狀態；重送可誤作新操作 | 保留原收據及首次持久觀測；沒有交易失敗注入入口時不臆定可控 |
