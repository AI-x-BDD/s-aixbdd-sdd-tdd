# 技術堆疊 (Tech Stack): 大氣的封面與進場過場 (Grand Entrance Effects)

**Feature Branch**: `004-grand-entrance-effects`  
**Date**: 2026-12-12  
**Spec**: [spec.md](./spec.md)  
**Research**: [research.md](./research.md)

## 技術堆疊總覽

| 分層 | 角色 | 採用技術 | 決策來源 |
| ---- | ---- | -------- | -------- |
| 前端 | 畫面、互動與過場動畫 | React 19 | research §1、§2 |
| 前端 | 開發伺服器與打包 | Vite | research §1 |
| 後端 | HTTP API | FastAPI | research §1 |
| 資料儲存 | 對戰資料 | MySQL 8.4 | research §1 |
| 品質與測試 | 端對端測試 | Playwright | research §4 |
| 品質與測試 | 靜態分析 | oxlint | research §4 |

## 本次開發不引入的技術

| 技術類別 | 代表技術 | 決策來源 |
| -------- | -------- | -------- |
| 動畫套件 | Motion | research §3 |
