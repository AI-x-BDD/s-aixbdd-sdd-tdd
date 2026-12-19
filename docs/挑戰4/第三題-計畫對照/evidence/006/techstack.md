# 技術堆疊 (Tech Stack): 四子棋線上雙人對戰

**Feature Branch**: `006-connect-four-online-pvp`
**Date**: 2026-12-13
**Spec**: [spec.md](./spec.md)
**Research**: [research.md](./research.md)

## 技術堆疊總覽

| 分層 | 角色 | 採用技術 | 決策來源 |
| --- | --- | --- | --- |
| 後端 | HTTP 服務與遊戲規則 | OpenJDK 25、Spring Boot 3.5.16、REST JSON | research §1、§2 |
| 後端 | 建置 | Maven 3.9 | research §1、§5 |
| 前端 | 操作畫面與建置 | Vue 3、Vite 7、Node.js 26 | research §1 |
| 資料層 | 線上資料持久化與遷移 | MySQL 8.4 InnoDB、Spring JDBC、MySQL Connector/J、Flyway | research §3 |
| 開發與測試 | 資料庫執行環境 | Docker Compose | research §5 |
| 開發與測試 | 後端規則、整合與覆蓋率 | JUnit 5、Spring Boot Test、Testcontainers MySQL、JaCoCo | research §5 |
| 開發與測試 | 前端狀態與雙頁驗收 | Node.js 內建測試執行器、Playwright Chromium | research §5 |

## 本次開發不引入的技術

本次沒有整類不引入的技術。
