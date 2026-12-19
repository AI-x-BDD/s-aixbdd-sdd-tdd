# 第一次改版計畫的任務交接節錄

- [ ] T134 [US2] /tdd 紅燈 BE-39：在 `connect-four/backend/src/test/java/tw/connectfour/OnlineRoomHttpIT.java` 以受控時鐘分兩組驗證 T0+4.999 秒先完成連四與 T0+30 秒送相同末手。比較落子回覆與兩席同步的結果、勝方和手數，確認缺少逾時與終局邊界行為時測試失敗（FR-006、FR-010、FR-016、US2-6）
  - **Must Read**
    - `testplan.md` → BE-39 — Why：前置條件、輸入、觀測及缺少行為時的失敗證據
    - `testplan.md` → Fixture「連四前棋局」 — Why：建立本案例的獨立先決房間及局面
    - `testplan.md` → 環境「時間」 — Why：固定及推進該案例時鐘
    - `testplan.md` → 測試組「後端與 MySQL」 — Why：執行此組自動化測試

- [ ] T135 [US2] /tdd 綠燈 BE-39：在 `connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomRepository.java` 落實 `POST /api/online/rooms/{roomId}/moves`（`playOnlineMove`）、`POST /api/online/rooms/{roomId}/sync`（`syncOnlineRoom`）。落子與報到共用同房鎖內的逾時裁定。T0+4.999 秒合法第七手提交 `connect_four`，到期同步仍保留。T0+30 秒進入的落子先在房間交易內提交 `timeout`，保留六枚原棋並拒絕第七手。拒絕回應不得回滾已正式確定的逾時結果，兩席同步仍為六手及同一勝方（FR-006、FR-010、FR-016、US2-6）
  - **Must Read**
    - `testplan.md` → BE-39 — Why：最小通過行為、必須不變的狀態及意圖驗證
    - `testplan.md` → Fixture「連四前棋局」 — Why：建立本案例的獨立先決房間及局面
    - `testplan.md` → 環境「時間」 — Why：固定及推進該案例時鐘
    - `testplan.md` → 環境「資料庫」 — Why：以同一房的真 MySQL 比對落子與終局提交結果
    - `contracts/openapi.yaml` → `playOnlineMove`、`syncOnlineRoom` — Why：對應操作的請求、狀態碼、收據及快照語意
    - `data/data-model.dbml` → `Table online_games`、`Table online_moves` — Why：每房一局、同手唯一、原棋盤及終局資料
    - `data/data-model.dbml` → `Table online_room_presence` — Why：兩席的原報到時間及逾時裁定
    - `data/data-model.dbml` → `online_rooms.status` — Why：在同房鎖內保存終局且不倒退
    - `data/data-model.dbml` → `online_room_presence.last_seen_at` — Why：落子前依原最後在線時間判斷能否裁定
    - `data/data-model.dbml` → `online_games.result` — Why：同一棋局只保留首個結局
    - `data/data-model.dbml` → `online_games.winner_member_id` — Why：首個結果與勝方一同保存
    - `data/data-model.dbml` → `online_games.ended_at` — Why：結束時間與結果一同提交
    - `research.md` → §3 — Why：在房間鎖內驗證及儲存，並維持收據和業務結果一致
    - `research.md` → §4 — Why：原報到時間、裁定順序、重啟及排程使用相同交易
    - `testplan.md` → 測試組「後端與 MySQL」 — Why：執行此組自動化測試

- [ ] T136 [US2] /tdd 重構 BE-39：在 `connect-four/backend/src/test/java/tw/connectfour/OnlineRoomHttpIT.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java`、`connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceService.java`、`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomRepository.java` 整理兩組時鐘邊界測試及同房交易內的終局判定，保留第七手有無寫入、勝方與兩席讀回斷言，並讓完整測試保持通過（FR-006、FR-010、FR-016、US2-6）
  - **Must Read**
    - `testplan.md` → BE-39 — Why：重構前後要保留的斷言及行為
    - `testplan.md` → 測試組「後端與 MySQL」 — Why：執行此組自動化測試

