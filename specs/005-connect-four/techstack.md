# 技術堆疊 (Tech Stack): 四子棋 MVP

**Feature Branch**: `005-connect-four`

**Date**: 2026-12-13

**Spec**: [spec.md](./spec.md)

**Research**: [research.md](./research.md)

## 技術堆疊總覽

| 分層 | 角色 | 採用技術 | 決策來源 |
| ---- | ---- | -------- | -------- |
| 前端 | 單頁框架 | Vue 3、Composition API、JavaScript | research §2 |
| 前端 | 建置與開發代理 | Vite 7、npm | research §2、§4 |
| 後端 | 執行環境 | OpenJDK 25 | research §1 |
| 後端 | HTTP 框架 | Spring Boot 3.5.16、Spring MVC | research §1 |
| 後端 | 建置 | Maven 3.9 | research §1 |
| 後端 | 對局狀態 | Java 程序記憶體 | research §3 |
| 前後端連線 | 應用程式介面 | REST/JSON、Vite `/api` proxy | research §4 |
| 品質與測試 | Java 領域測試 | JUnit 5，`mvn test` | research §5 |
| 品質與測試 | HTTP 整合測試 | Spring Boot Test `RANDOM_PORT`，`mvn test` | research §5 |
| 品質與測試 | 瀏覽器 E2E | Playwright Chromium，`npx playwright install chromium`、`npx playwright test` | research §5 |
| 品質與測試 | 後端覆蓋率 | JaCoCo 0.8.14，`mvn clean verify` | research §5 |

## 本次開發不引入的技術

| 技術類別 | 代表技術 | 決策來源 |
| -------- | -------- | -------- |
| JavaScript 型別系統 | TypeScript | research §2 |
| 全域狀態套件 | Pinia | research §2 |
| 前端路由 | Vue Router | research §2 |
| 持久儲存 | PostgreSQL、Redis | research §3 |
| 即時傳輸 | WebSocket | research §4 |
| 前端單元測試 | Vitest | research §5 |
