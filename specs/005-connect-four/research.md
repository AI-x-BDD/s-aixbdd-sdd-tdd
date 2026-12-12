# 技術研究與決策紀錄 (Research): 四子棋 MVP

**Feature Branch**: `005-connect-four`

**Date**: 2026-12-13

**Spec**: [spec.md](./spec.md)

## 1. 後端執行環境與分層

- **Decision**: 使用 OpenJDK 25、Spring Boot 3.5.16、Maven 3.9，在 `connect-four/backend` 建立 Spring MVC 應用程式。
- **Rationale**:
  - 本機已執行 `java -version` 與 `mvn -v`，辨識到 OpenJDK 25.0.4 與 Maven 3.9.11。[Spring Boot 系統需求](https://docs.spring.io/spring-boot/3.5/system-requirements.html)列出 3.5.16 相容 Java 25，Maven 最低為 3.6.3。其 [Maven Central POM](https://repo.maven.apache.org/maven2/org/springframework/boot/spring-boot-starter-parent/3.5.16/spring-boot-starter-parent-3.5.16.pom) 已回應 HTTP 200。
  - `controller` 處理 HTTP。`service` 管理對局及一個請求內的落子順序。Spring 無關的 `domain` 判定重力、回合、輸贏與機器人選欄（FR-002、FR-004、FR-005）。
- **Alternatives considered**:
  - Spring Boot 4：兩種模式都只需基本 Spring MVC 與 HTTP 測試，3.5 已符合 Java 版本限制。
  - Gradle：本機已有 Maven，工作流指定 Maven。

---

## 2. 單頁前端

- **Decision**: 使用 Vue 3、Composition API、`<script setup>`、JavaScript 與 Vite 7，在 `connect-four/frontend` 建立單頁前端，以頁面本地狀態切換選單與對局。
- **Rationale**:
  - 模式選單與對局共用一個頁面。Vue 保留當前對局的顯示狀態，依後端快照更新棋盤、玩家卡與結果，並負責預覽和動畫（FR-006～FR-010）。[Vue script setup](https://vuejs.org/api/sfc-script-setup.html)
  - `node -v` 與 `npm -v` 顯示 Node 26.8.2 與 npm 11.19.1。Vite 7 的 Node 版本門檻見官方指南。[Vite 7 指南](https://v7.vite.dev/guide/)
- **Alternatives considered**:
  - TypeScript：介面資料已由 OpenAPI 列管。首版範圍只維護少量元件與一個對局 API client。
  - Pinia：單個根元件及其子元件可透過 props 與事件傳遞狀態。
  - Vue Router：選單、對局與結果可在同一 URL 內切換。重新開頁須從選單開始（FR-010）。

---

## 3. 對局狀態與生命週期

- **Decision**: 在後端單一程序的記憶體內，以不透明的對局 ID 保存棋盤和回合。每個對局序列化處理落子。前端只把當前 ID 放在頁面記憶體。重新開局建立新 ID。
- **Rationale**:
  - 兩種模式都以同一份後端狀態判定規則（FR-001～FR-005）。落子請求攜帶預期手數。過時請求拒絕落子，避免重送更新新回合。
  - 從開局或最後一次合法落子起算 30 分鐘的閒置期限，清理無法可靠通知後端的關頁殘留。重新開頁顯示選單。對局逾期時，前端顯示提示並返回選單（FR-010）。
- **Alternatives considered**:
  - 關頁時必須送出刪除通知：瀏覽器關頁或程序中斷時，無法依賴請求一定送達。
  - 資料庫或 Redis：目標限定後端記憶體，沒有歷史查詢需求。

---

## 4. HTTP 介面與本機連接埠

- **Decision**: 使用 REST/JSON 建立、查詢對局與落子。前端每確認一手送出一次 HTTP 請求。機器人模式在同一回應依順序回傳本次玩家和機器人落點，再附最後的狀態快照。
- **Rationale**:
  - 同機雙人與機器人皆不需跨裝置同步。每次動作皆有完整快照，前端可依落點順序播放並呈現權威結果（FR-001～FR-009）。
  - 開發前端 5191、後端 8191。E2E 前端 5192、後端 8192。以 `lsof -nP -iTCP:<port> -sTCP:LISTEN` 逐一檢查，四個埠當時皆無 listener。啟動前重查，以 `127.0.0.1` 綁定。
  - Vite 設 `strictPort: true`。前端請求相對路徑 `/api`，開發代理到 `http://127.0.0.1:8191`，E2E 代理到 `http://127.0.0.1:8192`。瀏覽器與 Vite 同源，無須設定 CORS。[Vite server options](https://v7.vite.dev/config/server-options)
- **Alternatives considered**:
  - WebSocket：機器人回手在一次 HTTP 回應內完成。雙人模式沒有伺服器主動通知其他裝置的需求。
  - 瀏覽器跨埠直連後端：增加 CORS 設定，Vite proxy 即可支援兩套環境。

---

## 5. 測試、覆蓋率與 Setup 驗證

- **Decision**: JUnit 5 直接測規則與機器人。Spring Boot Test 使用 `RANDOM_PORT` 測真實 HTTP。前端只用 Playwright Chromium E2E 經 Vite proxy 連真實後端。以 JaCoCo 0.8.14 量後端覆蓋率。
- **Rationale**:
  - 純 Java 測試可直接給定棋盤。HTTP 測試檢查實際狀態碼、回應與資料一致性。[Spring Boot 真實 HTTP 測試](https://docs.spring.io/spring-boot/3.5/reference/testing/spring-boot-applications.html#testing.spring-boot-applications.with-running-server)
  - Playwright `webServer` 啟動 E2E 的兩個程序，不重用已在執行的服務。`baseURL` 為 `http://127.0.0.1:5192`。Setup 先驗證瀏覽器經 Vite 取得真實後端的煙霧回應，再開始功能測試。就緒探針為 GET /api/health，預期為 200 和 JSON `{"status":"UP"}`。此路徑用於環境檢查。[Playwright web server](https://playwright.dev/docs/test-webserver)
  - JaCoCo 0.8.14 支援 Java 25。Maven 設定在測試時啟用 agent，`verify` 產生 `target/site/jacoco/index.html`。[JaCoCo 版本紀錄](https://www.jacoco.org/jacoco/trunk/doc/changes.html)
  - 後端在 `connect-four/backend` 執行 `mvn test`，覆蓋率執行 `mvn clean verify`。
  - 前端在 `connect-four/frontend` 執行 `npm ci`（首次建立鎖檔用 `npm install`）、`npm run build`、`npx playwright install chromium`、`npx playwright test`。
  - 本階段查證選型與環境。Maven 依賴解析及測試、npm 安裝及建置、Chromium 安裝及煙霧測試留給 Step 6 Setup。
- **Alternatives considered**:
  - MockMvc 作為唯一 API 測試：無法驗證已啟動的 HTTP 伺服器。
  - Vitest 與前端覆蓋率：規則由後端單獨測試，瀏覽器流程由 E2E 驗證。
