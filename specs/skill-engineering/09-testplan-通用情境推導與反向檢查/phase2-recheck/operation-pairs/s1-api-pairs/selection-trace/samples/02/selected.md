# 首次選案｜四子棋線上雙人對戰

依 candidates.md 的 A、P、H 情境。開發順序 US1（建房及行棋）→ US2（使用 US1 棋局）→ US3（使用 US1 房間及 US2 恢復），各故事依資料、後端、旅程、前端排列。HTTP 和 Store 由 Maven 驗證，畫面由 Playwright Chromium 驗證。沒有另立未證實的前端匯出介面。

| 案例 | 保留情境與邊界 |
| --- | --- |
| US1 DB-01、DB-02、DB-03 | A01、A03、A05：Store.createRoom/members、createGame/savedGame、addMove/moves，先驗資料與讀取邊界。 |
| US1 BE-01～BE-05 | A01–A03：HTTP 建房/加入、空席競爭及准入邊界、準備和先手；收據另見 BE-11。 |
| US1 BE-06～BE-11 | A05–A08：合法落子，拒絕落子，連四方向與末手優先、滿盤和局，同手競爭、重送及收據衝突。HTTP、Room.play/snapshot、Store 首讀。 |
| US1 BE-12、BE-13 | A04：等候離開釋位、清準備、補位及關房碼；HTTP、Store.members。 |
| US1 AJ-01、FE-01～FE-03 | A01、A05、A07、A09：雙頁七手直連四、確認後 2 秒門檻、舊版遲到、既有模式、線上外觀。 |
| US2 DB-04、DB-05 | P1、P3、P5、P6、P9：無 HTTP 背景的 Store.assessRooms，分案驗暫離、唯一裁定及保留時間；第一讀取用 members/savedGame。 |
| US2 DB-06～DB-08 | P2–P8：Store.sync、play、leave 分別保留原身分和時間效果；資料首讀用 members/savedGame/moves。 |
| US2 BE-14～BE-19 | P1–P8：HTTP 暫停、恢復、終局、到期落子拒絕、到期離房拒絕及續期資格；以原玩家原輪/Bearer 驗證。 |
| US2 AJ-02 | P1–P3、P6：雙頁一手後，獨立房間分別驗重整返回、重啟返回、單方逾時及雙方逾時。 |
| US3 BE-20～BE-26 | H01/H02、P3–P8：HTTP 訊息、同房順序、會籍、長度、收據、到期及時間不續期。GET 唯讀，Store 只觀察棋局和在線時間。 |
| US3 AJ-03、FE-04 | H01/H02：雙頁交換、原頁重整、房外隔離、純文字呈現。 |

資料採小明紅、小華黃、小美房外；以建立回應引用識別與房碼。主時間 2026-12-13T00:00:00Z，固定小明先手（這一路徑）；資料 ready 的次一組以小華先手。期限用微秒界線與不同原角色。單方逾時另區分對手在線／仍離線，已成立終局與待裁定分開處理。HTTP 和雙頁保留，資料層案例在獨立資料庫連線下直接驗可控制的儲存效果。來源為 spec FR-001～018、NFR-001、SC-001～005、各故事情境，OpenAPI 對應操作、DBML D1～D4、UI §§2–5、research §§2–4 及 candidates.md 所列參考宣告。
