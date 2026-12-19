
## 線上模式測試環境與可用介面

- OnlineTestEnvironment 使用獨立 MySQL 8.4 容器。connect() 取得同一測試資料庫的新 JDBC 連線。startHttp() 以 online profile 和動態連接埠啟動 HTTP，注入固定先手來源（回傳 0）和 UTC 時鐘。環境初始時刻為 2026-12-13T00:00:00Z，advance(Duration) 改變該時鐘。
- HTTP 服務內的 Spring 排程以 fixedDelay = 1000 毫秒運行。測試環境未提供獨立的排程暫停開關。OnlineRoomStore 可直接使用連線來源，公開操作包含 registerRoom、joinRoom、ready、play、sync、leave 和 assessRooms(Clock)。
- OnlineRoomStore 的公開讀取介面使用 UUID。members(roomId) 讀取成員識別、暱稱、席位、準備及最後在線時間。moves(gameId) 讀取棋局識別、手數與欄。savedGame(roomId) 回傳 Optional<SavedGame>，內容含 id、firstMemberId、moves、result、winner。這三個讀取操作不提交業務狀態異動。
