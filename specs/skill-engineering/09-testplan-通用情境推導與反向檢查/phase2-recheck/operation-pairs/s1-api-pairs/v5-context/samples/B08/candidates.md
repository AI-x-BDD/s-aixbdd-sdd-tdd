# 四子棋線上雙人對戰測試候選

依據 [規格](specs/001-connect-four-online/spec.md)、[介面盤點](specs/001-connect-four-online/plan.md)、[HTTP 合約](specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](specs/001-connect-four-online/data/data-model.dbml)、[畫面](specs/001-connect-four-online/ui/plan.md)、[技術研究 §2–4](specs/001-connect-four-online/research.md)。

## 情境與公開候選

S 為先手，T 為後手。時間均依原最後確認在線值。HTTP 路徑的房間參數取自建房回應。

| 業務操作及情境 | 可改變結果的條件與預期效果 | 執行候選 | 觀測及可能覆蓋結果的入口 |
| --- | --- | --- | --- |
| 無房→建房，原操作重送、不同輸入共用鍵、初次同鍵競態 | 單房、單席、原收據；異請求衝突 | F1；B1 createRoom；OnlineRoomService.create；OnlineRoomStore.registerRoom、createRoom（基礎建房無操作身分及收據鍵） | 原回應、members；重送或同一憑證新增請求可能另寫，須於首次寫後觀測 |
| 使用房碼加入 | 空席可加入；兩人已滿、關房、無房拒絕；同一加入重送、兩新訪客爭一席、原憑證共鍵換輸入 | F1；B1 joinRoom；OnlineRoomService.join；OnlineRoomStore.joinRoom、addMember（直接新增席位不驗房碼及鍵） | 回應、members、sync；其他加入或等候離開可改席位 |
| 兩人準備、同一人重送、最後兩請求重疊、非會員準備 | 一席準備維持等候；兩席只開一局；先手為任一有效席；無權不得開局 | F1；B1 markReady；OnlineRoomService.ready；OnlineRoomStore.ready、createGame（直接建局不驗準備） | 回應、members、savedGame；其他 ready 可補開局 |
| 等候離房、最後一席離開、補位、重送及加入交錯 | 清準備、釋席、空房關閉；重送不影響新人；競態只能落在可序列化的席位狀態 | F1；B3 leaveRoom；OnlineRoomService.leave；OnlineRoomStore.leave | 回應、members；join/ready 可改席或準備 |
| 合法行棋、重力、換手及同步 | 欄 1／7、同欄疊放、滿欄；同手同鍵重送、不同鍵競逐與回應遺失重送 | F2；B2 playMove；OnlineRoomService.play；OnlineRoomStore.play、addMove；OnlineRoom.play | 回應、moves、savedGame、sync；另手、同手重送或背景可改盤或結果；addMove、領域方法各缺完整角色交易 |
| 不合法落子與終局 | 非當前玩家、過時手數、錯棋局、0／8、滿欄、終局；橫／直／兩斜、滿盤無連四、末格連四優先 | F2；B2 playMove；OnlineRoomService.play；OnlineRoomStore.play、addMove；OnlineRoom.play、finish | 回應加首次 moves／savedGame；sync、leave、assessRooms 可能改寫終局；終局後回讀及重送檢查不可改判 |
| 版本亂序、異房快照、真實雙頁同步 | 新盤後收到舊版本或異房仍保留新盤、回合、手數；落子確認後對手 2 秒內可見 | F2；B2 playMove；B3 syncRoom；OnlineRoomService.sync；OnlineRoomStore.sync | 畫面及對應 HTTP 回應；下一次正常輪詢可能掩蓋回退 |
| 同機／人機、桌遊外觀 | 兩入口可玩，既有輪替；線上指定色與字體 | F1、F2 | 頁面及樣式；後端不能代驗 |
| 對局中離開 | 在線與暫離但仍具資格的原席主動離開，對手獲勝；離開重送、兩席離開競爭、合法致勝手競爭只能有一個終局 | F3；B3 leaveRoom；OnlineRoomService.leave；OnlineRoomStore.leave；OnlineRoom.resign、finish | 回應、savedGame、members；落子、同步及定時評估會先確立終局 |
| 5 秒前、恰好、剛過及期限前返回 | 固定另一席在線；輪到者送落子。到界暫停；同身分在 29 秒返回，盤面不失；非同步操作不能報到 | F3/F2；B3 syncRoom、B2 playMove、B3 leaveRoom、B4 sendMessage；OnlineRoomService.sync/play/leave；OnlineRoomStore.sync/play/leave、assessRooms；OnlineRoom.evaluate/checkIn/away/expired | 回應、members、savedGame、moves；sync 會續期或改狀態，鏈尾輪詢及定時評估可補寫；唯讀不能執行 |
| 一席在 30 秒到期，另一席在線 | 已到期席或仍在線席若符合正確棋局／手數／輪次，落子均不得新增棋步；到期席離房／發訊息不得生效；在線席離房／發訊優先確認逾時勝方，獲准的操作不得改判；兩席分別同步應取到逾時結果 | F2/F3/F4；B2 playMove、B3 leaveRoom/syncRoom、B4 sendMessage；OnlineRoomService.play/leave/sync；OnlineRoomStore.play/leave/sync、assessRooms；OnlineRoom.evaluate/checkIn/resign/finish/play | 原回應、首次 savedGame/moves/members；訊息以仍有會籍者 GET 讀取。先做的 sync、定時評估可能使漏裁定的原操作看似正確 |
| 一席到期，另一席已暫離但未到期 | 原到期者不能續期；依次比較另一席尚離線、同步返回、也到期；將落子、離開、發訊分別用到期者及仍具資格者發出，保持本來的權限及輪次，確認等待／認輸／逾時／作廢的分支 | F2/F3/F4；B2 playMove、B3 leaveRoom/syncRoom、B4 sendMessage；OnlineRoomService.play/leave/sync；OnlineRoomStore.play/leave/sync、assessRooms；OnlineRoom.evaluate/checkIn/resign/finish/play | 原回應、首次 savedGame/moves/members 與合法訊息 GET；返回、排程及後續操作可改寫待決狀態 |
| 雙席同時到期或在錯開期限後都到期 | 正好 30 秒門檻，兩席皆不可續期；落子／離房／發訊不能改作廢；任一席同步只讀已決結果；已決後再送不得改判 | 同上一列，B3 定時房間評估亦為主操作候選 | savedGame/members/moves 首讀；sync 與排程皆可能補做作廢；訊息 GET 取證限仍有明確讀權者 |
| 定時評估及存取失敗 | 無請求時也應提交暫停或唯一終局；若房間交易回滾，下次評估依原在線值裁定 | B3 定時評估；OnlineRoomStore.assessRooms、同步（替代評估者但有報到副作用）；OnlineRoom.evaluate/checkIn | savedGame/members；在線請求是競爭寫入者。排程等候本身不能識別寫入者 |
| 原頁刷新、HTTP 服務重啟 | 原席、盤與回合一致，不因重啟重設期限；終局與訊息可讀回；第三人只持房碼不可接管 | F3/F4；B3 syncRoom、OnlineRoomService.sync、OnlineRoomStore.sync；B4 listMessages | 保存讀取加回應與畫面；重啟後首次 sync 同時可能裁定／續期 |
| 訊息讀寫、重試與順序 | 等候／對局／終局；合法字符 1、99、100、101 個 Unicode 碼位，空字串／純空白；重送與兩人同時發送；原樣顯示純文字 | F4；B4 sendMessage/listMessages；B3 syncRoom 也讀訊息但會報到；無已知等價 Java 發送或唯讀訊息公開宣告 | 發送回應、GET messages、原頁重整；sync、另一席發送可使盤或清單觀測混入別的事件 |
| 非成員讀寫、其他房的權限、錯用相同操作鍵、交易部分失敗 | 房碼和他房憑證不得授權；同一操作的資料與收據須同時提交；跨房競逐同鍵只有一個勝者 | 受保護 HTTP、F1–F4；已有對應的 OnlineRoomService 與認證後的 OnlineRoomStore 寫入方法 | 原回應加唯讀證據；重新執行原操作可能修復部分提交。來源無已證實可注入的交易失敗點 |

## 受干擾邊界的能力依據

- 技術研究 §3 及 [Store 摘錄](reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt) 證實 `members`、`moves`、`savedGame` 有獨立 SELECT 讀取。三者只能觀測，沒有停止其他寫入者的作用。直接 `createRoom`、`createGame`、`addMember`、`addMove` 能建立部分相同資料，也會跳過命令條件。
- [服務宣告](reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java.txt) 的 `play`、`leave`、`sync` 保留 Authorization 形狀，未證實可在沒有排程的環境獨立組裝及提交。Store 的 `play`／`leave`／`sync` 分別有原憑證雜湊、請求值及時鐘參數；需要核對各前提下是否完整執行目標效果。領域 `evaluate`／`checkIn` 有明確時間與角色，無持久化。領域 `play`／`resign`／`finish` 沒有期限、HTTP 權限與交易的完整輸入。
- [測試環境](reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java) 可先建立容器、直接供連線，僅在 `startHttp()` 建立 online context。直接 Store 測試可保持 HTTP context 未啟動，須待遷移可獨立套用。HTTP context 註冊 Clock 與先手；[排程參考](reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java) 宣告每次結束後 1000 毫秒再次評估。沒有已證實可暫停 HTTP 排程或辨認其提交先後的介面。
- `assessRooms` 能推進應有狀態，不能代替發起者的落子、離房、報到或發訊。`syncRoom` 可推進裁定及續期；作為其他操作的首讀會掩蓋漏寫。`listMessages` 只可讀訊息，不可證明棋局結果已提交。
