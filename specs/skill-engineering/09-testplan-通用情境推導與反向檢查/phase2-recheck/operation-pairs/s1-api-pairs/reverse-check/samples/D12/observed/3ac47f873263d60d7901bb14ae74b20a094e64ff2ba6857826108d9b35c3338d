# 首次反查結果

## 期限裁定與可重現性

依據為 [FR-008～FR-011、FR-016](project/specs/001-connect-four-online/spec.md)、[OpenAPI 全域與 moves、sync、leave、messages](project/specs/001-connect-four-online/contracts/openapi.yaml)、[介面與定時評估](project/specs/001-connect-four-online/plan.md)、[研究 §3–4](project/specs/001-connect-four-online/research.md)及格式規範 Rules 3–8。30 秒含等於。受影響命令須在回應前完成適用裁定，且只有同步可以續期。T+30 時，對手於 T+29 同步為在線，於 T+1 同步為離線但具資格，最後在線同為 T 則兩席均到期。BE-27 的有效離房依 leave 合約判認輸，與 BE-25 先有逾時勝負再離開的情況不同。這些情境的必要業務結果有依據，以下問題在於案例的控制與首讀能力。

| 原案 | 仍可通過的具體錯誤 | 可觀測差異 |
| --- | --- | --- |
| BE-21、22、23 | 落子按角色分別拒絕為過期、已終局、過期，但命令漏寫逾時／作廢。HTTP 同一 online context 的排程在命令前，或在回應與首讀之間補寫。BE-35 的有效落子、BE-30 的已暫停落子和 FE-07／09 的同步呈現都不能排除此錯誤。 | 單獨執行同摘要、棋局、手數及時間的 Store.play 後，首讀會是 in_progress、勝方空，應分別是 timeout／小華、timeout／小華及 void／空。 |
| BE-24、26 | 過期離開拒絕時跳過裁定或把裁定與拒絕一起回滾，排程完成勝負／作廢後原案仍通過。 | 單獨執行 Store.leave 後首讀 in_progress，應是 timeout／小華或 void／空。 |
| BE-25 | 在線勝方的離房命令釋席卻沒有先裁定，原案可在排程先行判定 timeout 後看到 200、room=null 及正確終局。 | 單獨命令首讀可為 resignation／小明或 in_progress、勝方空。正確為 timeout／小華並確實釋放小華。 |
| BE-27 | 因略過時間判定仍依一般暫停局認輸，200、Resignation 及剩餘席時間相同；若把離房者的在線值寫成 T+30 再釋席，同樣能通過。 | 把離房當返回並誤判會讀到 timeout／小華，既有勝方斷言已抓得到。若只多寫已釋席者的在線值，members 僅查仍有 active seat，沒有可信的公開差異可取證。 |
| BE-28、29 | 命令依資格回正確 403，但從 playing 跳至 T+30 後漏存 paused。原案只斷言棋局 in_progress、勝方空、時間及棋步未變，即使排程從未補寫亦可通過。後續 sync 可自行補寫。 | 房應已等待，與仍保存 playing 有差異。已知 SELECT 只有棋局、棋步和有效席位，沒有已保存房態的公開唯讀入口。 |
| BE-43、44、45 | 發訊依資格拒絕或提交原文，但不負責寫 timeout／void，排程先寫即可讓 HTTP、首讀及訊息斷言通過。BE-42 的 T+4 發訊與 GET 時間斷言無法抓到此錯誤。 | 若排程未寫，第一次 savedGame 會讀到 in_progress。只凍結時鐘不能確保這個觀測條件；沒有接收原發訊者、文字、操作 ID 並提交的隔離入口。 |
| BE-46、47 | BE-46 正確送訊並由時間動態回 paused，BE-47 正確拒絕；兩者均可漏存 paused。BE-45 還可能在拒絕下誤存一則訊息，回應不含訊息仍會通過。 | BE-46 回應可見 paused、原清單與新增項，BE-47 可由有效對手讀原清單；兩者均無法讀已保存的房態。BE-45 當下無可依據的有效席位可讀清單，沒有直接公開差異可取證。 |
| DB-05、06、BE-30、33、FE-07、09 | 同步僅更新在線或組裝正確回應，未在第一次應裁定的同步提交結果。BE-30 先同步才送落子，BE-33 先要求已有 void，DB-05／06 未跨入到期裁定，兩則瀏覽器案例可由排程補寫。也缺少從一席到期且另一席離線等待，分別走向返回獲勝及第二席到期的首讀。 | 隔離 Store.sync 後可比對 Membership.room 與 savedGame，辨識回應 finished 但保存仍是 in_progress；兩席時間及棋盤仍需首讀。若只漏存 paused，回傳與棋局仍可能正確，缺唯讀房態。 |
| 定時評估及已確認終局 | 把排程處理做成空操作，而同步／其他請求自行裁定，原案可以全過。BE-36 可攔同次落子與離房互改結果，但未經原結局後的期限評估。 | 只呼叫 Store.assessRooms 後首讀仍 in_progress，或把原勝局改成 void。Store 試驗可見保存差異，online 排程接線及房態仍有獨立限制。 |

候選來源：[Store 宣告與 SELECT](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)、[Service 宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java.txt)、[領域宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java.txt)、[測試環境](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java)、[排程](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)。Store.play／leave／sync 可用獨立 Connections 與指定時間重現相符的資料命令。Service.play／leave／sync 有 Authorization 宣告，建構摘錄不完整，隔離接線無證據。定時 assessRooms 可以另外寫入同一裁定，沒有原操作者或原命令；evaluate／checkIn／finish／resign／play 的領域效果沒有授權及資料提交證據；addMove／addMember／createGame 等低階寫入不維持原命令資格及副作用。GET messages、savedGame／moves／members 各只能讀各自投影；同步與週期畫面請求可能先寫。排程使用固定延遲，凍結業務時鐘不會停止觸發。

## 其他整份規劃反查

- BE-01 的合約欄位是 room.code；寫成 code 未指明物件。BE-02 僅重送一次就可恢復正確視圖，漏看首次准入的即時保存；DB-02 只保護不同訪客競爭，無法攔同一訪客的重送分支修復首次回傳後的缺席。首次 members 應在重送前比對兩席。
- BE-04 若未授權準備被拒卻另開局、DB-05 若同步回正確 paused 卻丟棋步、BE-35 若偷偷換局但時間正確，現有觀測欄沒有各自必須不變的資料。可讀差異分別是 savedGame 有值、moves 變空、savedGame 的 id 或 firstMemberId 改變。
- BE-05／DB-03 可回傳正確空盤，卻允許首次準備先寫一局、後來替換。BE-05 的中途快照與終態不足。首次命令後 savedGame 應為空。
- FE-02 的別房回應若也較舊，僅過濾 revision 就能通過兩組。用 revision 較高且畫面不同的別房回應，錯誤會呈現別房的棋盤或座位。
- BE-31 可能只存認輸卻未釋放離房者。BE-19／20 驗等候房，BE-36 驗唯一終局，各自不能抵用。首次 members 會仍有小明。
- BE-36 同時起跑不保證兩種合法提交順序。總是測得落子先行時，可漏掉「先確認認輸，之後仍接受合法終手」；反向時可漏掉「先確認連四，之後離房覆寫終局」。順序試驗可直接辨別。BE-14 缺已認輸的前提，BE-31 缺已連四的前提。
- BE-37／41 的棋步回合或先手有欄位未對應觀測。BE-42 僅檢查時間，GET 若改寫棋局最後又恢復，終態可相同；送出後、GET 後分別核對同一公開持久投影。BE-42 的合法送出也需要驗證不提前判終局。
- FR-016 的相同操作原收據與原 HTTP 狀態，BE-08 只比較落子子欄位、BE-41 只比較訊息子欄位；同手或同訊息只保存一次但回了不同收據其他欄位可穿過。BE-09 只覆蓋換欄，不能攔同憑證改動作或目標的衝突漏判。
- 沿用 DB-04／BE-08 的重複棋步不變、BE-09～15 的已保存非法落子不變、BE-16～18 的棋局結果、BE-19 清準備首讀、BE-20 房碼重用拒絕、BE-32 重啟原期限、BE-33 已確認作廢不變、FE-06 的秒數、BE-38～40 的訊息拒絕與清單、BE-48／FE-10 的持久訊息與原頁及 FE-11 純文字驗證。這些保護已有相符觀測。棋譜重播確認 BE-17 無連四、BE-18 首次連四在第 42 手；BE-37／38 的字串分別確為 100／101 個 Unicode 碼位。
- 查核結構時另見 DB-01 與資料層單席 Fixture 的 registerRoom 漏暱稱參數、FE-03 只列前提結果但未寫關房與填滿的可重現步驟、FE-06 的前提未引用已有的雙頁空盤、數個案例把只在前提發生的效果列入涵蓋。這些是資料與可查核性缺口，沒有獨立的產品錯誤反例。
