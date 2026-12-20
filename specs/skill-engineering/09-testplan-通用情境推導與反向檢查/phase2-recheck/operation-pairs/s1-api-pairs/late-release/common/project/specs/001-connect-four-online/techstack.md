# 技術堆疊 (Tech Stack): 四子棋線上雙人對戰

**Feature Branch**: `001-connect-four-online`
**Date**: 2026-12-14
**Spec**: [spec.md](./spec.md)
**Research**: [research.md](./research.md)

## 技術堆疊總覽

| 分層 | 角色 | 採用技術 | 決策來源 |
| ---- | ---- | -------- | -------- |
| 後端 | HTTP、規則與建置 | OpenJDK 25、Spring Boot 3.5.16、Maven 3.9、REST JSON | research.md §1–2 |
| 前端 | 桌遊畫面、同步與建置 | Vue 3、Vite 7、Node.js 26 | research.md §1–2 |
| 資料層 | 鎖、交易、持久化與遷移 | MySQL 8.4 InnoDB、Spring JDBC、Connector/J、Flyway | research.md §3 |
| 執行 | 開發資料庫服務 | Docker Compose | research.md §4 |
| 自動測試 | 公開入口、資料隔離與覆蓋 | JUnit 5、Spring Boot Test、Testcontainers MySQL、JaCoCo、Node test runner、Playwright Chromium | research.md §4 |

## 本次開發不引入的技術

| 技術類別 | 代表技術 | 決策來源 |
| -------- | -------- | -------- |
| 持續連線推播 | WebSocket、SSE | research.md §2 |
| 記憶體資料庫 | H2 | research.md §4 |
