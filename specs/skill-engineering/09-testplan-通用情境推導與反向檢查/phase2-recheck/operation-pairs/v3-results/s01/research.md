# 技術研究與決策紀錄 (Research): 四子棋線上雙人對戰

**Feature Branch**: `001-connect-four-online-pvp`
**Date**: 2026-12-14
**Spec**: [spec.md](./spec.md)

## 1. 分層與原有玩法

- **Decision**: 以 OpenJDK 25、Spring Boot 3.5.16、Maven 3.9 建置 Java 後端，棋盤與機器人置於不依賴 Spring 的 domain。Vue 3 使用 Composition API 與 script setup，以 Vite 7、Node.js 26 建置模式選單與三種模式。
- **Rationale**:
  - `reference/constraints.md` 指定版本及 Java／Vue 分目錄。`reference/connect-four/backend/pom.xml` 與 `reference/connect-four/frontend/package.json` 可確認宣告。隔離根僅有參考檔，須從骨架開始。參考檔沒有可執行的舊玩法原始碼與測試，既有模式按已知四子棋規則和可見玩法重建，FR-017 的完整既有細節待原使用者驗證。
  - FR-001、FR-005、FR-006、FR-017、FR-018 分別落在模式入口、共用純棋盤規則、原玩法與視覺層。技能排除於線上。
- **Alternatives considered**:
  - **單一前端應用**：未能實現權威裁定、資料持久化及跨頁狀態。

## 2. 狀態同步與房間操作

- **Decision**: 採 REST JSON。房內 authenticated sync 以最長 500 ms 為前景間隔且單飛，更新在線時間並回傳完整快照。狀態變更提高房間 revision，前端只採用不舊於當前 revision 的同房快照。瀏覽器 sessionStorage 保存原頁訪客憑證，請求使用 HTTP Bearer 及 operationId。
- **Rationale**:
  - FR-001～FR-005、FR-009、FR-011～FR-014、FR-016、NFR-001、SC-001、SC-002、SC-003、SC-004、SC-005。接受落子後通常最多等待下一次 500 ms 輪詢，加上運輸、處理與繪製。本機門檻仍需量測 2 秒。
  - `OnlineRoomService.java.txt` 只提供 `RoomSnapshot.revision`、`CommandResponse`、`sync`、`play` 等宣告。`OnlineRoomController.java.txt` 沒有公開契約。快照輪詢、聊天欄位、新路由、認證與版本比對均屬規劃。
  - 同時落子與輪詢以 revision 及交易結果協調。逾期先裁定，確認在線才續命。遊戲對局結束後的同步允許合格的房間成員查閱結果，不能讓逾期者改判或延展期限。
- **Alternatives considered**:
  - **WebSocket**：新增通道、連線恢復與憑證驗證成本，前景本機 2 秒可先用短輪詢量測。

## 3. 一致性與重啟

- **Decision**: 採 MySQL 8.4 InnoDB、Spring JDBC、MySQL Connector/J、Flyway。建立房間、席位、在線時間、對局、落子、訊息與操作回執。房間級交易鎖保護席位、開局、revision、順序及單一終局。時序由注入 Clock 統一，應用程式使用 UTC。
- **Rationale**:
  - FR-002～FR-016、SC-003、SC-004、SC-005。以同房鎖保護並發 join、ready、play、leave、sync、chat 與 scheduler。建房使用全域身分與操作識別唯一約束。回執以身分與操作識別去重，重送相同內容回傳已確認的接受或拒絕回執，成功快照可另更新。內容改變時拒絕，不再次執行操作。
  - `OnlineRoomStore.java.txt` 呈現 `members` 和 `moves` 的部分查詢及交易框架。它不能證明現有鎖、完整資料庫檔、資料夾配置或任何 HTTP 行為。取樣內容將用於欄位風格參考。
  - `OnlinePresenceScheduler.java` 宣告 `online` profile 下每 1 秒呼叫 `assessRooms`，是否啟用未查證。正式設計由交易內先結算臨界時間，再判斷當次要求。測試使用每個案例獨立的控制時鐘，關閉背景排程或顯式執行其單次 tick。正常 profile 啟用排程。排程與重啟延遲時依到期事件時點裁定。某玩家到期當時對手仍在線且應得勝時，後續延誤不改成兩人均逾期。
  - FR-010 的第一位到期且對手還能重連時先等待。若對手及時回來，對手勝。若對手也到期，作廢。重啟以資料庫時刻重算 5 秒和 30 秒，不重新開始計時。
- **Alternatives considered**:
  - **Redis**：另增基礎設施和跨儲存協調。MySQL 已列為指定持久化層。

## 4. 建置、資料隔離與驗收

- **Decision**: 使用 Docker Compose、JUnit 5、Spring Boot Test、Testcontainers MySQL、JaCoCo、Node.js 內建測試執行器及 Playwright Chromium。開發服務使用 8193、5193。測試服務使用 8194、5194 及獨立 MySQL 資料。應用端以不同設定檔讀取各自連線。
- **Rationale**:
  - `reference/constraints.md` 指定工具與連接埠。隔離根尚無建置檔。當前機器已確認 Maven 3.9.11 使用 Java 25.0.4、Node.js 26.8.2、Docker Engine 29.10.1 及 Compose 5.8.1。8193、5193 已占用，不停用既有服務。8194、5194 在起始查核未見監聽。
  - 單元測試驗證棋盤規則，真 MySQL 與 HTTP 驗證競爭、重送、重連及回復。雙頁 Chromium 驗證 NFR-001 與 SC-001、SC-002、SC-004、SC-005，並核對 FR-017 的已知玩法。
  - 計畫命令：`mvn clean verify`、`npm ci`、`npm run build`、`node --test`、`npx playwright test`。進入實作才會建立依賴及實際跑產品測試。
- **Alternatives considered**:
  - **H2**：替代資料庫無法驗證指定 MySQL 的鎖與約束行為。
