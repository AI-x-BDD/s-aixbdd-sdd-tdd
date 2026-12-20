# 四子棋線上雙人對戰｜選案前公開邊界候選

依據：`specs/001-connect-four-online/` 下的 spec.md（FR、SC、US 情境）、plan.md（B3 評估與 12 個介面）、contracts/openapi.yaml（info.description、各路由、Schemas）、data/data-model.dbml（D1–D4）、ui/plan.md（§2–5）、research.md（§2–4）與 techstack.md。以下為合併前情境候選。所有期望均為規劃斷言。專案內 Java 宣告和摘錄為能力證據。

## 選案前語意核對

- 30 秒含等號。FR-010、合約 info.description 及 moves 明定，被拒的合法身分命令仍須在回應前保存其應有的期限裁定。拒絕落子保護舊棋步與手數，獨立的逾時裁定可以更新結果。據此區分各操作的拒絕、等待與裁定，沒有阻礙這些必要斷言的待決項目。
- 評估同步前的在線時間。若對手已到期、發起者仍暫離且未到期，只有該發起者同步會確認返回並使其獲勝。發訊或落子不確認返回。仍具資格的原席位主動離開則適用 leave 對暫停對局的認輸條款。若期限規則已決出終局，只保留既有勝方。理由分別見 FR-008–011、sync、leave、moves、messages 與 D3。
- 同一請求沿用原收據和 HTTP 狀態，成功重送的房間資料取當前快照，已離開則為 null。可見差異同時驗收據、快照、持久效果。規格允許隨機先手為兩原席位任一人，並透過受控抽籤驗兩分支。依 FR-003、FR-016、合約 info.description、Receipt。
- 聊天以 Unicode 碼位計數。空白、100 及 101 個碼位、原樣符號、權限及重播排序都有來源。錯誤繁中提示依 UI 或只驗能指出拒絕原因。依 FR-012–014、messages、ui/plan.md §5。

## 候選公開邊界

以下 HTTP 路徑相對於 `/api/online/rooms`，R 為原房 ID。S 代表 `OnlineRoomService`，P 代表 `OnlineRoomStore`，G 代表 `OnlineRoom`。S、P、G 以 research.md §3 與 reference/connect-four/backend/src/main/java/tw/connectfour/ 的摘錄為準。P.members、P.savedGame、P.moves 為唯讀 SELECT，即使用交易包裝也沒有業務寫入。S.sync、P.sync、POST /R/sync、頁面輪詢與排程評估均可能補做狀態；G.snapshot 只見記憶體。

| 原始候選情境 | 具體前提、輸入與首次欲觀測結果 | 執行同一效果或部分效果的公開候選 | 取證與可能改寫者 |
| --- | --- | --- | --- |
| 建房、重送 | 小明以原憑證建房，重送相同 UUID，或改暱稱、換操作。應僅一房一席及原收據，變更輸入遭拒 | 建房畫面、POST 根路徑、S.create、P.registerRoom；P.createRoom 只保存房間與首席，沒有收據 | 回應、P.members。另發建房會產生新房，重送不能充作第一筆提交的唯一證據 |
| 加入上限、重送、跨房操作鍵 | 小明一席，小華／小美同時搶末席；小華同操作重送；另以同憑證及 UUID 競爭不同房。同房最多兩席，跨房只提交一筆。同憑證新操作不得重複取得席位 | 加入畫面、POST /join、S.join、P.joinRoom；P.addMember 只分配席位，缺房碼及收據 | P.members、回應；leave 可釋位造成錯誤滿房看似恢復，隔離其他請求 |
| 房滿、無房、關房 | 小美使用雙席等候房碼、未知房碼或已關閉房碼，分別拒絕並保持有效席 | 同加入候選 | 回應、頁面提示、P.members；他人補位或離開會改讀值 |
| 準備、重送與競態 | 兩原席位分別準備，兩請求重疊，先手各受控一次，重送仍同一空局。外人使用已知 R 仍被拒 | 準備畫面、POST /R/ready、S.ready、P.ready；P.createGame 只建空局，跳過雙席準備和收據 | P.members、P.savedGame 與回應。第二個 ready 可補做開局，首讀前固定送出集合 |
| 等候房離開、補位、關房 | 小明已準備，小華離開後小明準備清除，小美補位；最後離開使碼失效；重送舊離開不能影響新席 | 離開畫面、POST /R/leave、S.leave、P.leave；加入候選核對釋位及舊碼 | 首讀 P.members、離開收據；再加入可遮住清除與釋位錯誤 |
| 合法落子、同手重送與同回合競爭 | 原輪到者用第 1 手欄 1，重送同操作或以新鍵重疊競爭，僅一棋一換手、保留原收據 | 棋盤、POST /R/moves、S.play、P.play；G.play 核對合法性；P.addMove 只儲存棋步 | P.moves、P.savedGame、回應；其他落子會改變棋步，禁止在第一筆讀取前送額外棋步 |
| 非法落子 | 錯誤人、錯誤手、舊棋局、滿欄、0／8 欄、已終局、外人分別驗，時鐘固定無到期。盤面、手數、結果保持 | 同落子候選；G.play 缺 HTTP 授權、持久與收據 | 回應與 P.moves、P.savedGame 先讀；同步和背景可改裁定，因此固定在期限內 |
| 連四、滿盤 | 直向、橫向、兩斜向、滿盤無連四、滿盤末步連四；末步唯一終局 | 同落子候選。G.finish 可另寫記憶體結果，沒有送棋語意 | P.savedGame、P.moves、終局畫面；隔離離開、其他落子及逾時評估 |
| 較舊快照 | 對手已見第 2 手，再收到第 1 手同房較低 revision；另測舊房回應 | 棋盤與前端同步狀態的公開入口，依 plan.md Source Code 待建；sync 提供資料但不負責 DOM 套用順序 | 先讀雙頁後立即送舊回應並讀 DOM。後續輪詢可修正，控制至首讀 |
| 主動認輸 | 小明在 playing／paused 仍具資格送 leave，第一讀見小華勝、舊盤及手數保存。已裁定後 leave 保留終局 | 離開畫面、POST /R/leave、S.leave、P.leave、G.resign（只記憶體） | P.savedGame、P.moves；sync 與 assess 可以另裁定，分開固定期限內與到期時的前提 |
| 五秒暫停、29.999999 秒返回 | 已落一手；小明未同步，固定在 4.999999、5、29.999999 秒，依情境各用新房。小華同步或送棋，小明原身分回來 | 頁面、POST /R/sync、S.sync、P.sync；P.assessRooms／排程會計算暫離但不能替原玩家報到；G.evaluate／checkIn／away 只運算 | P.members 與 P.savedGame；首讀前不追加 sync。暫停狀態用目標同步的回應 |
| 30 秒：到期者操作、對手在線 | 小明末在線 t0，小華 t+28 在線。t+30 僅小明各自送落子／離開／聊天／同步，回應前保存小華 timeout。前三者拒絕，sync 只讀情況且不續期 | 各自頁面與 HTTP；S.play、S.leave、S.sync；P.play、P.leave、P.sync。聊天只有 B4 合約，無公開等價持久寫入摘錄。G.play／resign／checkIn 缺提交。評估是替代寫入者 | 首讀 P.savedGame、P.moves、P.members。聊天另用 GET /R/messages 查內容；P.assessRooms、排程、任一 sync 可能補做 |
| 30 秒：仍在線者送命令 | 上列相同時間，小華為唯一請求者。小華落子遭終局拒絕，leave 在確定終局後只離開，聊天依終局會籍可傳送，sync 回小華勝 | 各路由與各自 S、P 候選如上；無直接查證的聊天替代。G 不涵蓋交易 | 同上；沒有其他使用者請求，先取證再做人為同步 |
| 30 秒：另一人仍暫離 | 小明 t0，小華 t+10 末確認。t+30 尚未有結果。到期小明的 play／leave／chat 拒絕、sync 能讀等待且不續期。輪到但暫離的小華 play 拒絕、chat 可傳且不續期；小華同步返回裁為小華勝，或無人返回到 t+40 作廢。仍具資格的小華此時主動 leave 適用暫停局認輸 | 各自 HTTP、S、P 候選如上；G.away／expired／evaluate、P.assessRooms 只見評估，缺命令本身效果 | 目標 sync 回應、P.members／savedGame／moves；聊天以 GET 加讀。不可藉下一次 sync 證明先前命令的效果 |
| 30 秒：雙方均到期 | 兩席均 t0，t+30 分房讓合法席位憑證各送 play／leave／chat／sync。終局 void、無勝方、不加棋或訊息、不續期 | 各自候選同上；P.assessRooms 是排程路徑的公開評估入口，獨立驗無請求也裁定 | 同上。可能另寫者含任何 sync、排程及仍競爭的命令 |
| 已裁定、遺失回應重送、重啟 | 原操作成功而回應遺失；用原憑證及 UUID 在期限邊界重送；終局從相同資料庫以原身分讀回。新舊收據與新快照分別比對 | 各原動作；P.registerRoom／joinRoom／ready／play／leave 可比收據，P.sync／S.sync／HTTP sync 用於恢復。房碼加入另驗不能接管 | 首讀 P.savedGame／moves／members；GET messages 可讀排序。重啟時開 HTTP 可起排程，不能用重啟後看到終局歸因給舊命令 |
| 評估競態與部分失敗 | 終局步、主動離開、到期評估、原身分同步、訊息重送皆有房鎖。互換可達次序；失敗後不可留下單邊寫入，下一次重新評估 | 採各命令原候選及 P.assessRooms；G.finish／evaluate 無持久交易 | 首讀獨立 P 查詢與 GET。沒有已查證的逐步故障或房鎖順序控制，不以同時起跑推論誰先寫 |
| 訊息內容、權限、跨頁與恢復 | 小明「先手」、小華「收到」、符號原樣、1／99／100／101 碼位與全空白。房外不讀不寫；重送同收據；兩位重疊送出共同按序 | 聊天畫面、POST /R/messages 寫入、GET /R/messages 讀取、sync 返回列表；摘錄無 D4 公開方法可證 | GET 首讀訊息、P.savedGame／moves／members 查不該變動的項目；其他發訊可增列，sync 可更新在線及裁定 |
| 模式與視覺、2 秒 | 同機、人機可走棋；線上深藍、紅黃、系統 sans-serif。兩前景分頁從成功確認到對方見棋與新回合 ≤2 秒 | F1/F2 實頁；HTTP 和狀態單元不能驗呈現及實際時間 | 頁面控制、計算樣式和同一單調時基；計時案例維持正常輪詢 |

資料能力證據見 `reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt` 的查詢與公開宣告，以及 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java` 的容器、時鐘及 HTTP 啟動入口。後者用 online profile。 `reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 的排程在同 profile 每隔約 1 秒觸發，推進業務時鐘無法決定排程先後。
