# 四子棋線上雙人對戰｜選案前情境與公開候選

來源以下用專案相對路徑。S 指 `specs/001-connect-four-online/spec.md`，A 指同目錄 `contracts/openapi.yaml`，D 指 `data/data-model.dbml`，U 指 `ui/plan.md`，R 指 `research.md`，P 指 `plan.md`。HTTP 路由以下簡寫 `R0=/api/online/rooms`、`R1=R0/{roomId}`。所有介面均待建。

## 語意核對

- S FR-005 拒絕非法落子時棋步不變。遇 FR-010 的獨立期限事件，A info 與 moves 明定回應前須保存裁定，結果有明文例外。落子、離開、傳訊均不能續期，POST sync 才能。5 秒及 30 秒含等於。5 秒暫停時下一手欄位可保留，兩種表示都須鎖盤。
- A leave 區分仍具資格的進行／暫停成員、到期操作者及已裁定房。先依 FR-010 評估，已裁定後合法離開不改結果。以有效身分重播原操作收據與完成當前期限裁定可並存，收據與當前結果分開比對。
- S US2-4、FR-010 與 A sync：一人過期、另一人暫離未逾期屬等待。未逾期者以 sync 返回可成為勝方，過期者僅可讀等待／裁定。兩者結果、保存時點可決定。排程接線與可控性屬取證能力。
- S FR-013 與 A SendMessage 按 Unicode 碼位計算。錯誤原因逐一固定其他條件，省略同時多項輸入不合法的優先順序。沒有阻礙必要斷言的未決業務決定。

## 前提與候選

各情境使用獨立房。小明 M、小華 H 為原席位，小美 G 與小安 J 為獨立訪客。先手固定 M。時間 T 為 2026-12-13T00:00:00Z。除特記外，相對 T 的兩席確認時間為 0，棋局有 M 第 1 手下欄 1，輪 H；若要 M 當前，使用 H 第 2 手下欄 2 的前提。房、棋局與席位取建立回應，收據依操作 ID 保存比對。

| 來源及保護結果 | 具體前提／操作與斷言 | 執行候選、觀測、競爭寫入及初步取捨 |
| --- | --- | --- |
| S FR-001/002/011/016、A create/join、D D1 | M 建房、小華與小美搶一空席；恰一成功，已滿拒絕。重播相同加入只得原席，拿房碼的 G 不能拿對局舊席；空房舊碼失效；未知有效格式碼同因不存在 | F1 表單、POST R0 或 R0/join、Service.create/join、Store.registerRoom/joinRoom；Store.createRoom/addMember 可產生席位但略過收據／邀請規則。members 首讀，sync 可續期且不作首讀。準備、離開、其他有效加入可改狀態。選 HTTP 競爭與 UI 錯誤；未知／關閉共拒絕但閉房另需觀測。 |
| S FR-003/016、A ready、D D1/D2 | M 先準備只改其旗標；兩人同時或第二人重播，只一局、空盤、兩邊同先手；重播在已有一手後原收據不變且不清盤 | F1、POST R1/ready、Service.ready、Store.ready；Store.createGame 只建棋局。members、savedGame 首讀；sync／排程可能於較後時點改狀態。選 HTTP 加持久化讀取、保留雙頁。 |
| S FR-007/016、A leave、D D1 | 等候 M 準備後 H 離開，M 清準備；G 補位，重送 H 原離開不能清除 G；最後一人離開後舊碼拒絕 | F1/F3、POST R1/leave、Service.leave、Store.leave。members 只能讀有效席位；以補位前首讀查旗標，再 join 查房碼。加入、準備及第二次離開可移動觀測結果。 |
| S FR-004/005/016、SC-003、A moves | M 欄 1 由底落，H 接手。M 同一手雙送只寫一次；H 錯角色於 M 回合；當前 M 錯手／錯局；第 3 欄六枚交錯後再投；欄 0/8；七手終局後重送原手或另送新手 | F2、POST R1/moves、Service.play、Store.play、Domain.play；addMove 可寫棋步但無完整資格與裁定證據。moves/savedGame 查持久化。合法下一手或逾時可另寫，錯誤首讀前禁止。選 HTTP 雙送與拒絕、Domain 不取代交易。 |
| S FR-006/015/016、A GameSnapshot、D D2 | 直向 1,2,1,2,1,2,1；橫向 1,7,2,7,3,7,4；兩斜、滿盤無連四、滿盤連四各取可達序列。最後一步保存結果及勝方，終局後離開／續局不可改判 | 同落子候選。Domain.play 可反映棋規、snapshot 可讀但無交易證據；Domain.finish 直接給結果，不能證明棋規。savedGame 首讀；同步、離開、排程若時序相合會寫裁定。選公開 HTTP、雙頁直連四。 |
| S FR-004、NFR-001/SC-002、U §§3–5 | 先交付真實新 revision 再交付舊 revision，立即比對盤、手數、輪次；另一房的回應同樣不可套用。雙前景正常同步從來源確認至對手新手與回合 ≤2 秒 | F2、POST sync 帶快照、moves 回應也可帶快照；R §2 前端狀態可單測但無命名匯出。讀畫面可取證；後續 sync 可修回正常。選 F2 控制回應交付；正常延遲獨立保留，不用人工等待製造順序。 |
| S FR-017/018、U §§2–4 | 同機下一手輪替、人機下一個合法回應；線上背景 #0B1630、棋子 #F76472/#FFD15C、系統 sans-serif | 只在 F1/F2 使用者操作及瀏覽器可觀測樣式；伺服器棋規無法驗證原模式接線及 CSS。 |
| S FR-008/010/016、A leave/moves | 0 秒合法離開判對手勝；在 t=5 的暫停中，仍有資格的離線席也能主動認輸；終局後離開及重送不改結果 | F3、HTTP leave、Service.leave、Store.leave、Domain.resign；Domain.finish 只給結論。第一讀 savedGame/members，sync／排程可先裁定逾時。以未到期房隔離逾時效果，另比較到期離開。 |
| S FR-009/010、A moves/sync、D D2/D3 | M 未同步，H 在 t=4 確認。t=4.999999 可下；獨立副本 t=5 由當前 H 合法下欄 2，應暫停拒絕，盤手不變。未到期兩席原身分返回可恢復 | F2/F3、HTTP moves/sync、Service.play/sync、Store.play/sync、Domain.evaluate/checkIn。Domain 無授權/提交。sync 可先造成暫停或恢復，排程可先暫停；members/moves 只讀，savedGame 可見棋局結果但無房暫停狀態。 |
| S FR-010/011、A sync、D D3 | t=29.999999 M 可回原席；正好 t=30 或 t=31 M 不續期。對手 H 依獨立前提曾在 28 秒確認（在線）或 10 秒確認（仍暫離），或一直未確認（雙到期）。對手暫離時，M 返回僅讀等待，H t=31 sync 得 timeout，或 t=40 雙到期 void。未過期重啟保留原座位／盤輪，已過期重啟讀裁定 | F3、HTTP sync、Service.sync、Store.sync(Clock)、Domain.checkIn；純 evaluate 無續期，只做評估；HTTP/Store play、leave、POST messages 與 assessRooms 能評估裁定但不能返回。members/savedGame 首讀；同步觀測會寫，HTTP 啟動可啟排程；選獨立 Store 與 HTTP/旅程。 |
| S FR-010/016、A info/moves/leave，D D2/D3 | t=30 M 當前且自己到期，H t=28 在線；M 正確下一手與合法離開均拒，先保存 timeout/H，M 保持在線時間 0，盤不變。倒轉為 H 當前且仍在線、M 逾期：H moves 不能搶下一手，H leave 只離席，均保留 timeout/H。兩席同時到期：合法原身分因到期拒絕，保存 void。另一席未到期但暫離：M 拒絕、等待且不續期；H 以非同步合法請求可依其操作資格處理，但不可補記在線。各角色／時點獨立房 | F2/F3 可能鎖住輸入，不能要求瀏覽器觸發被禁的合法格式命令。HTTP moves/leave、Service.play/leave、Store.play/leave 執行各自操作。POST sync、Store.sync、assessRooms、排程及同房其他受期限命令可另寫結果；Domain.evaluate/play/resign 可分別演算，無完整交易。以 Store 同房交易候選直接提交並首讀 savedGame/members/moves，另保留 HTTP。 |
| S FR-010、P B3、A info、R §§3–4 | 獨立到期評估在 5 秒切暫離；30 秒 H 在線則 timeout/H；雙到期 void；H 尚暫離則等待。重跑評估不覆蓋已裁定，讀資料失敗回滾後按原時間重算 | Store.assessRooms 是可直接呼叫的評估；排程類別非公開且由 Spring 驅動。Service 的方法只在排程呼叫中可見，未證實為可獨立測試的公開 seam。同步或其他命令可另行評估；savedGame/members 唯讀。交易失敗注入能力不足須揭露。 |
| S FR-012/013/014/015/016、A messages、D D4 | M 送「先手」，H 送「換你」；兩方以順序讀同文與發訊者，盤與輪次不變。G 有房碼仍不可讀寫；純空白、99/100/101 個非 BMP 碼位；M 送 `<b>將軍</b>`；同操作雙送只一筆，改內文同 ID 衝突；重整／重啟後讀回；終局原會員仍可讀 | F4、HTTP GET/POST messages；現有宣告無聊天專用 Store/Service 公開命令，sync 能讀快照但會更新在線，不作首讀。GET messages 只讀訊息，不讀裁定；savedGame/members/moves 可獨立取證。只有其他發送能新增訊息。 |
| S FR-010/016、A info/messages | 同上到期 M、仍在線 H、雙到期、單逾期另一席暫離；M 發「到期」拒絕且不存訊息、不續期；H 在線時送「仍在線」可發、保存 timeout/H 且不續期；同一前提若 H 未到期但暫離，送訊不使 H 返回、不提前裁定。合法成員在未逾期暫停也不能藉傳訊續期 | F4 逾期禁用，HTTP POST messages 為唯一有證據可觸發傳訊的邊界。GET messages 只讀訊息，savedGame/members 可取證；sync、moves、leave、排程可先裁定。保留 HTTP，裁定歸因待反查。一樣的限制適用對局中非逾期 moves/leave 的在線時間觀測。 |

相同動作先後只在同房的資格、時點可達時比較。兩件事同時發出可檢查唯一性，不能用來斷言處理先後。跨房狀態與操作 ID 冲突另驗證，不混用不同憑證的 ID。故障未有可控公開來源時，只保留可證明的原子結果並在後續記錄缺口。
