# 技術堆疊 (Tech Stack): 1A2B 對戰技能 (Battle Skills)

**Feature Branch**: `003-battle-skills`  
**Date**: 2026-12-11  
**Spec**: [spec.md](./spec.md)  
**Research**: [research.md](./research.md)

## 技術堆疊總覽

| 分層 | 角色 | 採用技術 | 決策來源 |
| ---- | ---- | -------- | -------- |
| 前端 | 畫面、互動與技能動畫 | React 19 | research §1、§5 |
| 前端 | 開發伺服器與打包 | Vite | research §1 |
| 後端 | 執行環境 | Python 3.11 以上 | research §1 |
| 後端 | HTTP API | FastAPI、Uvicorn | research §1 |
| 資料儲存 | 對戰與技能紀錄 | MySQL 8.4、SQLAlchemy、PyMySQL | research §1、§3 |
| 資料儲存 | 本機資料庫啟動 | Docker Compose | research §1 |
| 品質與測試 | 後端測試 | pytest、httpx | research §6 |
| 品質與測試 | 端對端測試 | Playwright | research §6 |
| 品質與測試 | 靜態分析 | oxlint | research §6 |

## 本次開發不引入的技術

| 技術類別 | 代表技術 | 決策來源 |
| -------- | -------- | -------- |
| 動畫套件 | Motion | research §5 |
| 即時通訊套件 | Socket.IO | research §4 |
| 資料庫遷移工具 | Alembic | research §3 |
