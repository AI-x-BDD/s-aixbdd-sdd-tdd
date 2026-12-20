# 四子棋測試公開邊界候選

路徑相對專案根。規格與合約位於 `specs/001-connect-four-online/`（以下稱功能目錄）；能力來自該目錄 `research.md` §2–4 及 `reference/connect-four/backend/src/` 中的實際宣告及 SELECT 摘錄。所有整合入口待開發，宣告不代表接線已驗證。

## 基線、輸入與首讀

A 小明、B 小華、C 小美，分別持原憑證；每列建新房。期限列以 A 在 t=0 最後在線為基準，B 依列設定最後在線，所有時間採 UTC。單手局由 A 在 t=0 下第 1 手欄 1；輪到 B。需要測 A 本人的落子時另用空盤，輪到 A；對手不先被輪次或無權阻擋。拒絕後先讀 `savedGame`、`moves`、`members` 或唯讀 GET 訊息（按涉及效果），再查會寫入的同步。棋步、在席成員與期限取值和操作前基線比較。後續同步只能證明最終可見結果。無背景的候選是以同容器連線直接建構 Store，不啟動 online context；HTTP context 本身無已知停排程能力。目標輸出、觀測與其他寫入者分列，下面的預選仍待反查。

| 可達情境與預期 | 執行候選 | 首讀、其他改寫途徑與預選 | 依據 |
|---|---|---|---|
| 建房首次／回應遺失重送，原房、席、收據；換摘要拒絕 | F1 建房、POST rooms、Service.create、Store.registerRoom；createRoom 是無收據的建置路徑 | members 取席；另一建房可寫，唯一操作鍵；保留 HTTP、Store 原子收據，F1 旅程 | FR-001/016、D1 |
| 加入空席、兩原訪客爭最後席、已滿、新身份使用已關房碼；重送回原席；跨房同鍵異請求只能一方寫入 | F1、POST join、Service.join、Store.joinRoom；addMember 只分配、缺完整憑證／收據 | members 可讀兩房；補位、離房、其他加入可改寫，隔離外部請求；優先 HTTP，保留 D1 | FR-002/007/011/016、D1 |
| 雙方準備首次／重疊／重送，只開一局；第一人仍在等，兩種先手來源 | F1、POST ready、Service.ready、Store.ready；createGame 略過準備 | members、savedGame；其他 ready 可補開；控制兩個準備請求，保留 HTTP／Store | FR-003/016、D1–D2 |
| 初手重力及輪替；同一手同鍵並發／回應遺失、異鍵同手競爭；錯玩家、錯手數或局、滿欄 6、欄 0/8、終局；右／左斜、橫、直、42 手和局及滿盤連四 | F2、POST moves、Service.play、Store.play、OnlineRoom.play；addMove 缺規則與收據；finish 可另寫記憶體結果 | savedGame/moves；後續落子或認輸、同步、排程可另裁定；普通案例時間固定，規則向量走領域；HTTP 驗授權與收據 | FR-004–006/016、SC-003、D2 |
| 新版本先到，舊版本晚到；異房同樣不能改盤 | F2 輸入同房快照及異房快照，POST sync/moves 產生輸入 | DOM 棋盤、行棋提示和手數；其他同步禁止插入首讀，HTTP 只能產生資料 | FR-004、UI §3.4、§5 |
| 等候離開且重送，清準備、補位，最後離開房碼失效 | F1、POST leave、Service.leave、Store.leave | members；新人加入會改席，先查席再補位；保留 HTTP 收據與 UI | FR-007/016、D1 |
| 在線或暫離但未過期主動認輸，重送，終局後離開不改勝方 | F3、POST leave、Service.leave、Store.leave、OnlineRoom.resign/finish（記憶體效果） | savedGame 首讀；排程／同步／落子可能獨立裁定；固定在期限前、首讀不寫 | FR-008/016、D2 |
| t=4.999999、5、5.000001；另一席仍在線，合法輪次的在線方在 5 秒不得落子，原席同步可返回 | F3、POST sync、Service.sync、Store.sync；POST moves、Service.play、Store.play；OnlineRoom.evaluate/checkIn/away；Store.assessRooms 與 scheduler 可另判 | 自己的 sync 回應可續期，該席不能拿自己的 sync 當唯讀；members/savedGame；規劃候選為 HTTP 配無背景 Store | FR-009/010、D3 |
| t=29.999999／30／30.000001，原 A 同步，B 仍在線；界線前續期、到期後唯讀並判 B 勝 | F3、POST sync、Service.sync、Store.sync、OnlineRoom.checkIn/evaluate/expired；Store.assessRooms 可另判 | savedGame/members；評估者與對手同步會補判，預選無背景 Store 配 HTTP | FR-010/011、D2/D3 |
| t=30 B 最後在線 t=10；A 或 B 分別先送 sync。A 返回只讀且等候；B 返回勝。若 B 不回到 t=40，首次處理作廢 | F3、POST sync、Service.sync、Store.sync、OnlineRoom.checkIn/evaluate；Store.assessRooms 可另判 | 兩時點首讀 savedGame/members；A 重送不能續期；B 同步和排程是另寫來源 | FR-010、D2/D3 |
| t=30 B 在線：A（已逾）與 B（未逾）的 /moves 各以自己的有效盤、手數、輪次；A 拒絕權限，B 拒絕已終局，先保存 B 勝 | F2、POST moves、Service.play、Store.play；OnlineRoom.play/evaluate 各只部分效果 | savedGame/moves/members；sync、leave、messages、排程可補判。無背景 Store 預選，原 HTTP 保留 | FR-005/010、B2、D2/D3 |
| t=30 B 暫離而有資格，逐一由逾期 A／未逾 B 嘗試落子；等待且盤與期限不動。雙方到期的落子拒絕並作廢 | 同上；純領域不能覆蓋個別權限與保存 | 同上；等候無已知唯讀房間狀態，讀到未終局只能證明部分效果 | FR-009/010、B2 |
| t=30 B 在線：A /leave 拒絕且保存 B 逾時勝；B /leave 不得把已到期的對手改成認輸勝方。B 暫離仍具資格時，B 離開判認輸；A 離開拒絕且等候。雙方到期離開拒絕且作廢 | F3、POST leave、Service.leave、Store.leave；OnlineRoom.resign/evaluate 各只部分效果 | savedGame/members；sync、play、chat、排程可補寫；配無背景 Store、HTTP | FR-008/010、B3、D2/D3 |
| t=30 B 在線：A POST messages 拒絕且保存 B 勝，B 合法訊息照常保存、B 勝；B 暫離仍具資格：A 拒絕、B 發送不構成返回且維持等待；雙方逾期發訊息拒絕且作廢 | F4、POST messages；參考中沒有宣告公開聊天寫入服務／Store；GET messages 只讀；Store.assessRooms 只可另行裁定 | GET、savedGame、members；排程及其他期限操作能補判，HTTP 原案保留，沒有同操作的可隔離較小入口證據 | FR-010/012/016、B4、D3/D4 |
| t=5 前有效落子、離開、聊天均不續期；t=5 後有資格離開可認輸、聊天不回線，落子暫停拒絕 | 前列目標入口；OnlineRoom.checkIn 正是可另行續期的不同操作；GET messages 也不能續期 | members 首讀；sync 是唯一合法更新，隨後改寫會掩蓋 | FR-008–010、B2/B3/B4、D3 |
| 回到同頁／重啟續局；走過 t=30 時房碼或過期本人不得接管 | F3、POST sync、Service.sync、Store.sync；POST join、Service.join、Store.joinRoom 只證明拒絕接管 | 重啟前後 savedGame/members，GET messages 於 US3；重啟、排程、同期請求可能獨立裁定；同 MySQL 新服務 | FR-010/011/015、SC-004 |
| 終局先保存，後到同步、落子、離開、聊天或排程不得覆寫；合法末手和離開重疊 | B2/B3/B4 的 HTTP、各已知服務／Store、Store.assessRooms；OnlineRoom.play/resign/finish 覆蓋記憶體效果 | savedGame/moves；驗證各已確定順序，以及同時提交的合法結果集合；不從同時起跑推定提交序 | FR-006/008/010/016、D2 |
| 期限評估交易出錯，回滾後下次重判；落子與收據部分失敗、跨房收據鍵衝突 | Store.assessRooms/sync/play/leave/registerRoom/joinRoom；HTTP、相關 Service；無公開故障點 | savedGame/members/moves；下一次正常操作可能掩蓋部分提交。可測自然鍵衝突；無證據安排精確中斷 | plan B3、D1/D2/D3 |
| 同房雙方聊天，1/99/100 碼位成功、101／純空白拒絕、原樣文字；房外讀寫拒絕且零訊息；回應遺失重送原序號，不同操作各自排序，終局及重啟保存 | F4、POST/GET messages、sync 的快照；僅 GET 是獨立唯讀候選，沒有可確認的聊天 Store 公開方法 | GET 首讀，savedGame/members 對盤與期限；後續傳訊能改順序，暫停其他寫者；HTML 顯示靠 F4 | FR-012–016、SC-004/005、D4 |
| 兩前景頁實測 2 秒，同機／人機入口與紅黃外觀 | F1/F2/F3/F4 畫面；B3 回應只提供起算點及輸入 | 用同一單調計時觀測成功確認與對手畫面；不從 API 成功推定前端狀態 | FR-017/018、NFR-001、SC-002 |
